"""scripts/tag-runs.sh (the tag runs of docs/eval-protocol.md section 3.3) and its helpers.

The harness itself needs two B70 cards; here it is checked for syntax, for a dry run that calls no tool and prints
no private path, and for the bookkeeping that decides which attempts count."""
import getpass
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "tag-runs.sh"
BASH = shutil.which("bash")
needs_bash = pytest.mark.skipif(not BASH, reason="bash not installed")


def _helpers():
    spec = importlib.util.spec_from_file_location("tag_helpers", ROOT / "scripts" / "tag_helpers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@needs_bash
def test_the_script_parses():
    assert subprocess.run([BASH, "-n", str(SCRIPT)], capture_output=True).returncode == 0


@pytest.fixture
def dry(tmp_path):
    """Run --dry-run with a fake HOME and stubs that record any call to docker, git, sudo, xpu-smi or python3."""
    home, stubs, calls = tmp_path / "home", tmp_path / "bin", tmp_path / "calls"
    home.mkdir()
    stubs.mkdir()
    for tool in ("docker", "git", "sudo", "xpu-smi", "python3", "tcpdump", "nsenter"):
        p = stubs / tool
        p.write_text(f"#!/bin/sh\necho \"{tool} $*\" >> {calls}\nexit 99\n")
        p.chmod(0o755)

    def run(*args):
        env = {"HOME": str(home), "PATH": f"{stubs}:/usr/bin:/bin"}
        r = subprocess.run([BASH, str(SCRIPT), "--dry-run", *args], capture_output=True, text=True, env=env, timeout=120)
        return r, (calls.read_text() if calls.exists() else "")
    run.home = home
    return run


@needs_bash
def test_dry_run_of_every_row_runs_nothing_and_prints_nothing_private(dry):
    r, calls = dry("all")
    assert r.returncode == 0, r.stderr
    assert calls == "", calls                         # no tool was called: nothing started, no held-out file read
    out = r.stdout + r.stderr
    for row in range(14):
        assert f"== row {row}:" in out
    assert str(ROOT) not in out and str(Path.home()) not in out
    assert str(dry.home) not in out                   # the fake HOME of this run is written as ~ (bash 3 and bash 5)
    assert "~/runs" in out
    user = getpass.getuser()
    if len(user) > 3:
        assert not re.search(rf"\b{re.escape(user)}\b", out)
    assert "GAPCASTER_COMMIT=" in out and "--no-enable-prefix-caching" in out


@needs_bash
def test_held_out_files_are_mounted_only_where_the_protocol_reads_them(dry):
    r, _ = dry("all")
    row = None
    for line in r.stdout.splitlines():
        m = re.match(r"# == row (\d+):", line)
        if m:
            row = int(m.group(1))
        if "/heldout:ro" in line:                     # any line, whatever its prefix
            assert row in (5, 6, 13), line


@needs_bash
def test_rows_run_in_the_protocols_order_whatever_order_they_are_given_in(dry):
    r, _ = dry("rows", "12", "3", "0")
    heads = [int(m) for m in re.findall(r"# == row (\d+):", r.stdout)]
    assert heads == [0, 3, 12]


@needs_bash
def test_the_planned_number_of_runs_per_row(dry):
    r, _ = dry("rows", "2", "3", "5", "6", "8")
    jobs = re.findall(r"^\+ docker run --rm --name gc-job-(row[0-9]+(?:-[a-z]+)?)-a", r.stdout, re.M)
    count = {k: jobs.count(k) for k in set(jobs)}
    assert count == {"row2": 3, "row3": 5, "row5-ed": 3, "row5-baseline": 1, "row6": 1, "row8-inject": 3, "row8-noinject": 3}


@needs_bash
def test_station_containers_see_only_card_0_and_two_card_containers_see_both(dry):
    """Protocol 3.6, preferred evidence: Station containers get card 0's two device nodes and no --privileged."""
    r, _ = dry("all")
    names, two = set(), set()
    for line in r.stdout.splitlines():
        if line.startswith("+ bash -c "):                 # row 12's job: a docker run inside bash -c (quoted by qargv)
            inner = shlex.split(line[2:])[2]
            line = "+ " + inner.split(" >/dev/null;")[0]
        if not line.startswith("+ docker run"):
            continue
        name = re.search(r"--name (\S+)", line)
        name = name.group(1) if name else ("device-check" if "device-check" in line else "other")
        station = (name in ("gc-vllm-0", "gc-vllm-off", "gc-job-off", "device-check")
                   or re.match(r"gc-job-row(0|2|3|4-excerpt|4-full|5-ed|5-baseline|6)-a", name))
        if station:
            assert "--privileged" not in line and "/dev/dri/by-path" not in line, line
            assert "--device=/dev/dri/cardN --device=/dev/dri/renderDN" in line, line
            if name.startswith("gc-job"):
                assert "--cap-add SYS_NICE" in line, line
            names.add(re.sub(r"-a.*$", "", name))
        elif name.startswith(("gc-vllm-1", "gc-vllm-tp2", "gc-job-row8", "gc-job-row11", "gc-queue-")):
            assert "--privileged --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path" in line, line
            two.add(name.split("-a")[0])
    assert {"gc-vllm-0", "gc-vllm-off", "gc-job-off", "device-check", "gc-job-row3", "gc-job-row5-ed"} <= names, names
    assert {"gc-vllm-1", "gc-vllm-tp2"} <= two, two


def test_the_demo_uses_the_tag_runs_settings():
    """scripts/demo.sh copies the images, server command, run flags and CPU sets of the tag runs."""
    names = ("APP_IMAGE", "VLLM_IMAGE", "EXPECT_APP_IMAGE_ID_TAG", "MODEL", "CKPT_REPO", "CKPT_REVISION", "WHISPER_DIR", "UTIL", "CAP",
             "STATION_CONC", "QUEUE_CONC", "FLAGS", "QFLAGS", "SERVE", "SRV0_CPUS", "SRV1_CPUS", "JOB0_CPUS", "JOB1_CPUS")

    def settings(path):
        text = path.read_text()
        found = {}
        for n in names:
            m = re.search(rf"^(?:{n}=.*?$)|(?:\b{n}=\$\{{{n}:-[^}}]*\}})", text, re.M)
            assert m, (path.name, n)
            found[n] = m.group(0)
        return found
    demo, tag = (ROOT / "scripts" / "demo.sh").read_text(), SCRIPT.read_text()
    assert settings(ROOT / "scripts" / "demo.sh") == settings(SCRIPT)
    # the model server's environment and shared memory, and Tears of Steel's options
    # (TP, HOST, PORT, the card mask and the CCL core are passed in, so only the fixed values are compared)
    def env(text, fn):
        body = text[text.index(fn):text.index("\n}", text.index(fn))]
        return {x.rstrip(")") for x in re.findall(r'(-e "?[A-Z_]+=[^ \\]*|--shm-size=\S+)', body)
                if not re.search(r"(TP|HOST|PORT|ZE_AFFINITY_MASK|CCL_WORKER_AFFINITY)=", x)}
    assert env(demo, "server(){") == env(tag, "launch(){")
    tos = re.search(r'^TOS="(\S+) (.*)"$', tag, re.M).group(2)
    assert f'tears_of_steel*) echo "{tos}"' in demo
    assert demo.count("--cap-add SYS_NICE") == 1 and "--membind=$JOB0_MEMS" in demo


def _attempts(tmp_path, lines):
    (tmp_path / "attempts.tsv").write_text("# header\n" + "".join("\t".join(map(str, x)) + "\n" for x in lines))
    return tmp_path


def test_an_interrupted_attempt_counts_so_no_row_gets_an_extra_run(tmp_path):
    h = _helpers()
    d = _attempts(tmp_path, [
        (1, "row5-ed", 1, "start", "t", "argv", "env"), (1, "row5-ed", 1, "end", "t", 0, 200, "counted", "exit 0"),
        (2, "row5-ed", 2, "start", "t", "argv", "env"), (2, "row5-ed", 2, "end", "t", 1, 50, "infrastructure", "x"),
        (3, "row5-ed", 2, "start", "t", "argv", "env"),                                     # no end line: interrupted
        (4, "row3", 1, "start", "t", "argv", "env"), (4, "row3", 1, "end", "t", 0, 220, "counted", "exit 0")])
    assert h.counted(d, "row5-ed") == 2
    assert h.counted(d, "row3") == 1
    assert h.next_attempt(d) == 5
    assert h.infra_in_a_row(d, "row5-ed") == 1


def test_only_gapcasters_own_server_error_is_an_infrastructure_failure(tmp_path):
    h = _helpers()
    log = tmp_path / "log"
    log.write_text("waiting for the model server to come back\nValueError: something else\n")
    assert h.classify(1, log, "1")[0] == "counted"
    log.write_text("x\ngapcaster: every model server stayed broken or unreachable for 900 s\n")
    assert h.classify(1, log, "1")[0] == "infrastructure"
    assert h.classify(137, tmp_path / "none", "1")[0] == "counted"          # out of memory: a failed run
    assert h.classify(1, tmp_path / "none", "0")[0] == "infrastructure"     # the server's container stopped
    assert h.classify(125, tmp_path / "none", "1")[0] == "infrastructure"   # the job's container never started
    assert h.classify(0, log, "0") == ("counted", "exit 0")


def test_prefix_cache_counters_are_read_from_vllm_metrics():
    h = _helpers()
    text = ("# HELP vllm:prefix_cache_hits_total x\nvllm:prefix_cache_hits_total{engine=\"0\",model_name=\"qwen\"} 0.0\n"
            "vllm:prefix_cache_queries_total{engine=\"0\",model_name=\"qwen\"} 123456.0\nvllm:num_requests_running 0.0\n")
    assert h.prefix(text) == {"hits": 0.0, "queries": 123456.0,
                              "metrics": ["vllm:prefix_cache_hits_total", "vllm:prefix_cache_queries_total"]}


def test_memory_peaks_are_cut_to_the_run(tmp_path):
    h = _helpers()
    rows = ["Timestamp, DeviceId, power.draw (W), memory.used (MiB)",
            "2026/11/13 02:50:17.510, 0, 53.23, 42.0", "2026/11/13 02:50:18.510, 0, 180.0, 25644.5",
            "2026/11/13 02:50:30.510, 0, 180.0, 27000.0"]
    (tmp_path / "card0.csv").write_text("\n".join(rows) + "\n")
    (tmp_path / "card1.csv").write_text("\n".join(r.replace(", 0, ", ", 1, ") for r in rows[:2]) + "\n")
    import datetime as dt
    t0 = dt.datetime(2026, 11, 13, 2, 50, 17, tzinfo=dt.timezone.utc).timestamp()
    p = h.peaks(tmp_path, t0, t0 + 5)
    assert p["card0"]["peak_mib"] == 25644.5 and p["card0"]["samples"] == 2
    assert p["card1"]["peak_mib"] == 42.0


def test_first_read_flags_a_sintel_timing_mismatch(tmp_path):
    h = _helpers()
    manifest = tmp_path / "MANIFEST.json"
    manifest.write_text(json.dumps({"films": [{"id": "sintel", "files": [
        {"role": "input", "local_path": "Sintel-demo/Sintel.2010.1080p.mkv", "bytes": 1,
         "expected_from_metadata": {"duration_s": 888.035}}]}]}))
    probe = tmp_path / "probe.json"
    for dur, mismatch in (("888.0", False), ("880.0", True)):
        probe.write_text(json.dumps({"format": {"format_name": "matroska,webm", "duration": dur, "start_time": "0"},
                                     "streams": [{"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 818}]}))
        out = tmp_path / "rec.json"
        h.first_read(manifest, "sintel", probe, out)
        assert json.loads(out.read_text())["timing_mismatch"] is mismatch


def test_record_embeds_files(tmp_path):
    h = _helpers()
    (tmp_path / "m.json").write_text('{"card0": {"peak_mib": 1.0}}')
    (tmp_path / "t.txt").write_text("1794538774.5\n")
    h.record(tmp_path / "r.json", ["exit=0", f"memory@={tmp_path / 'm.json'}", f"start@={tmp_path / 't.txt'}",
                                   f"missing@={tmp_path / 'nope'}"])
    r = json.loads((tmp_path / "r.json").read_text())
    assert r == {"exit": "0", "memory": {"card0": {"peak_mib": 1.0}}, "start": 1794538774.5, "missing": None}
    assert os.path.exists(tmp_path / "r.json")


def test_a_void_takes_an_attempt_out_and_the_row_repeats_it(tmp_path):
    h = _helpers()
    d = _attempts(tmp_path, [
        (1, "row5-ed", 1, "start", "t", "argv", "env"), (1, "row5-ed", 1, "end", "t", 0, 200, "counted", "exit 0"),
        (2, "row5-ed", 2, "start", "t", "argv --wrong", "env"), (2, "row5-ed", 2, "end", "t", 0, 210, "counted", "exit 0")])
    assert h.counted(d, "row5-ed") == 2
    h.void(d, 2, "logged command has --wrong, not the tagged script's flags")
    assert h.counted(d, "row5-ed") == 1                   # the row now repeats it
    last = (d / "attempts.tsv").read_text().splitlines()[-1].split("\t")
    assert last[:4] == ["2", "row5-ed", "2", "void"] and "--wrong" in last[5]
    with pytest.raises(SystemExit):
        h.void(d, 2, "again")                              # already void
    with pytest.raises(SystemExit):
        h.void(d, 9, "no such attempt")
    with pytest.raises(SystemExit):
        h.void(d, 1, "   ")                                # a reason is required


@needs_bash
def test_the_void_subcommand_appends_a_void_line(tmp_path):
    round_dir = tmp_path / "round"
    round_dir.mkdir()
    _attempts(round_dir, [(1, "row3", 1, "start", "t", "argv", "env"), (1, "row3", 1, "end", "t", 0, 200, "counted", "x")])
    env = {"HOME": str(tmp_path / "home"), "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "ROUND_DIR": str(round_dir)}
    r = subprocess.run([BASH, str(SCRIPT), "void", "1", "wrong", "path"], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stderr
    assert _helpers().counted(round_dir, "row3") == 0
    assert (round_dir / "attempts.tsv").read_text().splitlines()[-1].split("\t")[3] == "void"


def test_counting_fails_closed(tmp_path):
    h = _helpers()
    d = _attempts(tmp_path, [
        (1, "row6", 1, "start", "t", "a", "e"), (1, "row6", 1, "end", "t", "", 5, "", ""),     # unreadable class
        (2, "row6", 2, "start", "t", "a", "e"), (2, "row6", 2, "end", "t", 1, 5, "infrastructure", "x")])
    assert h.counted(d, "row6") == 1
    assert h.infra_in_a_row(d, "row6") == 1
    assert h.classify("", tmp_path / "none", "1")[0] == "counted"           # an unreadable exit code counts
    assert h.classify("garbage", tmp_path / "none", "1")[0] == "counted"


def test_the_24_hour_run_waits_for_every_held_out_run(tmp_path):
    h = _helpers()
    lines = [(i, "row5-ed", i, "start", "t", "a", "e") for i in (1, 2)] + \
            [(i, "row5-ed", i, "end", "t", 0, 9, "counted", "x") for i in (1, 2)] + \
            [(3, "row6", 1, "start", "t", "a", "e"), (3, "row6", 1, "end", "t", 0, 9, "counted", "x"),
             (4, "row5-baseline", 1, "start", "t", "a", "e"), (4, "row5-baseline", 1, "end", "t", 0, 9, "counted", "x")]
    d = _attempts(tmp_path, lines)
    assert not h.heldout_done(d, 3)                       # only 2 counted Elephants Dream runs
    lines += [(5 + i, "row5-ed", 3, "start", "t", "a", "e") for i in range(3)] + \
             [(5 + i, "row5-ed", 3, "end", "t", 1, 9, "infrastructure", "x") for i in range(3)]
    d = _attempts(tmp_path, lines)
    assert h.heldout_done(d, 3)                           # the third stopped at the retry cap: finished


def test_only_the_prefix_cache_counters_themselves_are_summed():
    h = _helpers()
    text = ("vllm:prefix_cache_hits_total{engine=\"0\"} 0.0\nvllm:prefix_cache_hits_created{engine=\"0\"} 1794538774.0\n"
            "vllm:prefix_cache_queries_total{engine=\"0\"} 10.0\n")
    assert h.prefix(text)["hits"] == 0.0 and h.prefix(text)["queries"] == 10.0


def test_the_next_attempt_number_skips_a_folder_left_without_a_start_line(tmp_path):
    h = _helpers()
    d = _attempts(tmp_path, [(1, "row3", 1, "start", "t", "a", "e")])
    (d / "runs" / "row3-a2").mkdir(parents=True)          # made, then the script stopped before its start line
    assert h.next_attempt(d) == 3
