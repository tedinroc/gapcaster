"""scripts/pcap_check.py (offline check) and scripts/energy.py (energy per phase) on synthetic inputs."""
import datetime as dt
import importlib.util
import json
import struct
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ipv4(src, dst, proto, payload):
    total = 20 + len(payload)
    hdr = struct.pack(">BBHHHBBH4s4s", 0x45, 0, total, 0, 0, 64, proto, 0, bytes(src), bytes(dst))
    return hdr + payload


def _udp(sport, dport, data):
    return struct.pack(">HHHH", sport, dport, 8 + len(data), 0) + data


def _dns_query(name, qtype=1):
    q = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\x00"
    return struct.pack(">HHHHHH", 0x1234, 0x0100, 1, 0, 0, 0) + q + struct.pack(">HH", qtype, 1)


def _pcap(path, frames, linktype=1):
    with open(path, "wb") as f:
        f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, linktype))
        for i, fr in enumerate(frames):
            f.write(struct.pack("<IIII", 1000 + i, 0, len(fr), len(fr)))
            f.write(fr)


def _eth(ip):
    return b"\x00" * 12 + b"\x08\x00" + ip


def test_pcap_check_counts_non_local_packets_and_decodes_dns(tmp_path):
    pc = _load("pcap_check")
    sub = (172, 18, 0, 2)
    frames = [
        _eth(_ipv4(sub, (172, 18, 0, 3), 6, b"\x00" * 20)),                                   # inside the network
        _eth(_ipv4((127, 0, 0, 1), (127, 0, 0, 11), 17, _udp(40000, 43210, _dns_query("huggingface.co")))),
        _eth(_ipv4(sub, (8, 8, 8, 8), 6, b"\x00" * 20)),                                      # leaves the network
        _eth(_ipv4(sub, (224, 0, 0, 251), 17, _udp(5353, 5353, b""))),                       # multicast is local
    ]
    p = tmp_path / "a.pcap"
    _pcap(p, frames)
    r = pc.check(str(p), pc.ipaddress.ip_network("172.18.0.0/16"))
    assert r["packets"] == 4
    assert r["packets_to_non_local_destinations"] == 1
    assert list(r["non_local_examples"]) == ["172.18.0.2 -> 8.8.8.8 proto 6"]
    assert r["dns_queries"] == {"huggingface.co (type 1)": 1}


def test_pcap_check_reads_linux_cooked_v2(tmp_path):
    pc = _load("pcap_check")
    ip = _ipv4((10, 0, 0, 2), (1, 1, 1, 1), 17, _udp(5000, 53, _dns_query("pypi.org", 28)))
    sll2 = struct.pack(">HHIHBB8s", 0x0800, 0, 2, 1, 4, 6, b"\x00" * 8)
    p = tmp_path / "b.pcap"
    _pcap(p, [sll2 + ip], linktype=276)
    r = pc.check(str(p), pc.ipaddress.ip_network("10.0.0.0/24"))
    assert r["packets_to_non_local_destinations"] == 1
    assert r["dns_queries"] == {"pypi.org (type 28)": 1}


def _tcp(sport, dport, data):
    return struct.pack(">HHIIBBHHH", sport, dport, 0, 0, 5 << 4, 0x18, 1024, 0, 0) + data


def test_pcap_check_decodes_dns_over_tcp_to_the_embedded_resolver(tmp_path):
    pc = _load("pcap_check")
    q = _dns_query("huggingface.co")
    frames = [
        _eth(_ipv4((127, 0, 0, 1), (127, 0, 0, 11), 6, _tcp(40001, 41234, struct.pack(">H", len(q)) + q))),
        _eth(_ipv4((127, 0, 0, 1), (127, 0, 0, 11), 6, _tcp(40001, 41234, b""))),       # an ACK: no payload
        _eth(_ipv4((127, 0, 0, 1), (127, 0, 0, 11), 17, _udp(40002, 43210, b"\x01\x02"))),  # too short to decode
    ]
    p = tmp_path / "t.pcap"
    _pcap(p, frames)
    r = pc.check(str(p), pc.ipaddress.ip_network("172.18.0.0/16"))
    assert r["dns_queries"] == {"huggingface.co (type 1)": 1}
    assert r["dns_packets_unparsed"] == 1
    assert r["packets_to_non_local_destinations"] == 0


def test_pcap_check_names_files_by_base_name_and_flags_untrustworthy_captures(tmp_path, capsys):
    pc = _load("pcap_check")
    good = tmp_path / "good.pcap"
    _pcap(good, [_eth(_ipv4((172, 18, 0, 2), (172, 18, 0, 3), 6, b"\x00" * 20))])
    r = pc.check(str(good), pc.ipaddress.ip_network("172.18.0.0/16"))
    assert r["file"] == "good.pcap" and "error" not in r
    unknown = tmp_path / "unknown.pcap"
    _pcap(unknown, [b"\x00" * 40], linktype=147)                     # a link type the script cannot decode
    assert "error" in pc.check(str(unknown), pc.ipaddress.ip_network("172.18.0.0/16"))
    empty = tmp_path / "empty.pcap"
    _pcap(empty, [])
    assert pc.check(str(empty), pc.ipaddress.ip_network("172.18.0.0/16"))["error"] == "no IP packet in the capture"
    ng = tmp_path / "ng.pcap"
    ng.write_bytes(struct.pack("<I", 0x0A0D0D0A) + b"\x00" * 40)
    rc = pc.main(["172.18.0.0/16", str(good), str(ng)])
    out = json.loads(capsys.readouterr().out)
    assert rc == 1
    assert out[0]["file"] == "good.pcap" and "error" not in out[0]
    assert out[1]["file"] == "ng.pcap" and "pcapng" in out[1]["error"]
    assert str(tmp_path) not in json.dumps(out)
    assert pc.main(["172.18.0.0/16", str(good)]) == 0


def _energy_round(tmp_path, card_gap=None):
    """A synthetic round in the formats the round scripts write (lines as xpu-smi dump --date prints them)."""
    t0 = dt.datetime(2026, 11, 13, 3, 0, 0, tzinfo=dt.timezone.utc)
    for card, dev, watts in (("card0", 0, 100.0), ("card1", 1, 50.0)):
        rows = ["Timestamp, DeviceId, power.draw (W), memory.used (MiB)"]
        for s in range(0, 61):
            if card_gap and card == "card0" and card_gap[0] <= s < card_gap[1]:
                continue
            ts = (t0 + dt.timedelta(seconds=s, milliseconds=510)).strftime("%Y/%m/%d %H:%M:%S.%f")[:-3]
            rows.append(f"{ts}, {dev}, {watts:.2f}, 42.08984375")
        (tmp_path / f"{card}.csv").write_text("\n".join(rows) + "\n")
    e0 = t0.timestamp() + 0.51
    wrap = 1_000_000_000
    rapl = ["#max,%d,%d,%d,%d" % (wrap, wrap, wrap, wrap)]
    for s in range(0, 61, 2):                     # package 0: 200 W, wraps once; package 1: 100 W; DRAM 10 W each
        rapl.append(f"{e0 + s},{(900_000_000 + 200_000_000 * s) % wrap},{100_000_000 * s},{10_000_000 * s},{10_000_000 * s}")
    (tmp_path / "rapl.csv").write_text("\n".join(rapl) + "\n")
    (tmp_path / "phases.tsv").write_text(
        f"idle\tstart\t{e0 + 0}\t\t\nidle\tend\t{e0 + 20}\t\t\n"
        f"film\tstart\t{e0 + 20}\t\t\nfilm\tend\t{e0 + 60}\t120\tidle\n")


def test_energy_integrates_card_power_and_rapl_with_wrap(tmp_path):
    en = _load("energy")
    _energy_round(tmp_path)
    assert (tmp_path / "card0.csv").read_text().splitlines()[1] == "2026/11/13 03:00:00.510, 0, 100.00, 42.08984375"
    en.main(tmp_path)
    r = json.loads((tmp_path / "energy.json").read_text())
    f = r["film"]
    assert abs(f["card0_W"] - 100) < 0.5 and abs(f["card1_W"] - 50) < 0.5
    assert abs(f["cpu_W"] - 300) < 1 and abs(f["dram_W"] - 20) < 1
    assert abs(f["Wh_per_content_minute"] - 450 * 40 / 3600 / 2) < 0.01     # 450 W for 40 s, 2 content minutes
    assert abs(f["card0_Wh_per_content_minute"] - 100 * 40 / 3600 / 2) < 0.01
    assert abs(f["net_Wh_per_content_minute"]) < 0.01                       # same draw as the idle phase
    assert abs(f["card0_net_Wh_per_content_minute"]) < 0.01
    assert "warning" not in f and min(f["coverage"].values()) >= 0.95


def test_energy_reports_missing_instead_of_a_smaller_number_when_samples_are_missing(tmp_path):
    en = _load("energy")
    _energy_round(tmp_path, card_gap=(30, 45))     # card 0 log has a 15 s hole inside the film phase
    en.main(tmp_path)
    f = json.loads((tmp_path / "energy.json").read_text())["film"]
    assert "warning" in f and f["coverage"]["card0"] < 0.95
    assert f["Wh_per_content_minute"] is None and f["card0_Wh_per_content_minute"] is None
    assert f["net_Wh_per_content_minute"] is None


def test_energy_rejects_a_card_log_with_no_parsable_sample(tmp_path):
    en = _load("energy")
    _energy_round(tmp_path)
    (tmp_path / "card1.csv").write_text("Timestamp, DeviceId, power.draw (W)\n02:50:17.510, 1, 53.23, 42.0\n")
    try:
        en.main(tmp_path)
    except ValueError as e:
        assert "card1.csv" in str(e) and "02:50:17.510" in str(e)
    else:
        raise AssertionError("a card log without --date timestamps must not be read as zero energy")
