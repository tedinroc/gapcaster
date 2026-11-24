#!/usr/bin/env python3
"""Small helpers for scripts/tag-runs.sh (docs/eval-protocol.md section 3.3). Standard library only.

  next-attempt ROUND                  next global attempt number (after every attempt started or with a folder)
  counted ROUND KEY                   number of counted attempts of one row key (void attempts left out)
  infra-in-a-row ROUND KEY            infrastructure failures since that key's last counted attempt
  void ROUND N REASON                 append a void line for attempt N (an operator error; heldout-protocol 4)
  heldout-done ROUND CAP              exit 0 when rows 5 and 6 are finished: ED x3 and its baseline, and Sintel, or
                                      each stopped by the retry cap (heldout-protocol 7)
  peaks ROUND START END               card memory peaks (MiB) between two epochs, from card0.csv / card1.csv
  prefix FILE                         vLLM /metrics text -> {"hits": .., "queries": ..} (prefix cache counters)
  classify EXIT LOG SERVER_RUNNING    counted | infrastructure, with a reason (heldout-protocol section 4)
  sha256 MANIFEST HELDOUT_DIR FILM    check a held-out input against heldout/MANIFEST.json (exit 1 on mismatch)
  first-read MANIFEST FILM PROBE OUT  compare an ffprobe JSON with the manifest's expected values, write OUT
  record OUT k=v ... k@=FILE          write a JSON record; k@=FILE embeds FILE (JSON if it parses, else text)
Run inside the app container (with /app the checkout):
  device-check                        protocol 3.6: the visible device nodes, torch.xpu.device_count() and
                                      OpenVINO's devices, as JSON
  reach-probe                         protocol 3.9: three outside requests that must fail, one line each
"""
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

TS = "%Y/%m/%d %H:%M:%S.%f"        # xpu-smi dump --date (UTC on the host)
SINTEL_LAST_CUE_S = 629.80          # heldout-protocol section 6: last cue of sintel_en.srt at 10:29.80


def _attempts(round_dir):
    p = Path(round_dir) / "attempts.tsv"
    if not p.exists():
        return []
    return [line.rstrip("\n").split("\t") for line in p.read_text().splitlines() if line and not line.startswith("#")]


def next_attempt(round_dir):
    """1 + the highest attempt number used so far: in a start line, or in a run folder (a folder is made just before
    its start line, so a stop in between must not make the next attempt collide with it)."""
    used = [0]
    for r in _attempts(round_dir):
        if len(r) > 3 and r[3] == "start" and r[0].isdigit():
            used.append(int(r[0]))
    runs = Path(round_dir) / "runs"
    if runs.is_dir():
        for d in runs.iterdir():
            m = re.search(r"-a(\d+)$", d.name)
            if m:
                used.append(int(m.group(1)))
    return 1 + max(used)


def _voided(round_dir):
    return {r[0] for r in _attempts(round_dir) if len(r) > 3 and r[3] == "void"}


def _ends(round_dir, key):
    # end lines: attempt, key, slot, "end", utc, exit, wall, class, reason (void attempts left out)
    void = _voided(round_dir)
    return [r for r in _attempts(round_dir) if len(r) > 3 and r[1] == key and r[3] == "end" and r[0] not in void]


def counted(round_dir, key):
    """Counted attempts of a row. It fails closed: every ended attempt counts unless its class is exactly
    "infrastructure", and an attempt with a start line and no end line (interrupted: the script or the host stopped)
    counts as a failed run (heldout-protocol section 4), so a re-invocation can never add a run beyond the protocol's
    number. Only a void line (an operator error, recorded with `tag-runs.sh void`) takes an attempt out."""
    rows = _attempts(round_dir)
    void = _voided(round_dir)
    ended = {r[0] for r in rows if len(r) > 3 and r[1] == key and r[3] == "end"}
    started = {r[0] for r in rows if len(r) > 3 and r[1] == key and r[3] == "start"}
    n_ended = sum(1 for r in _ends(round_dir, key) if (r[7] if len(r) > 7 else "") != "infrastructure")
    return n_ended + len(started - ended - void)


def infra_in_a_row(round_dir, key):
    n = 0
    for r in _ends(round_dir, key):
        n = n + 1 if len(r) > 7 and r[7] == "infrastructure" else 0
    return n


def void(round_dir, attempt, reason):
    """Append a void line for one attempt (heldout-protocol 4: an operator error, decided from the logged command
    before the attempt's run folder is opened). The log stays append-only; nothing is deleted."""
    reason = " ".join(str(reason).split())
    if not reason:
        raise SystemExit("void: a reason is required")
    rows = _attempts(round_dir)
    start = [r for r in rows if len(r) > 3 and r[0] == str(attempt) and r[3] == "start"]
    if not start:
        raise SystemExit(f"void: no attempt {attempt} in the attempts log")
    if str(attempt) in _voided(round_dir):
        raise SystemExit(f"void: attempt {attempt} is already void")
    key, slot = start[0][1], start[0][2]
    utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(Path(round_dir) / "attempts.tsv", "a") as fh:
        fh.write(f"{attempt}\t{key}\t{slot}\tvoid\t{utc}\t{reason}\n")
    print(f"attempt {attempt} ({key}) recorded as void: {reason}")
    return 0


def heldout_done(round_dir, cap):
    """Rows 5 and 6 are finished (heldout-protocol 7): Elephants Dream has 3 counted runs and its baseline 1, and
    Sintel 1, or each of those keys stopped at the retry cap."""
    cap = int(cap)
    need = {"row5-ed": 3, "row5-baseline": 1, "row6": 1}
    return all(counted(round_dir, k) >= n or infra_in_a_row(round_dir, k) >= cap for k, n in need.items())


def peaks(round_dir, start, end):
    out = {}
    t0 = dt.datetime.fromtimestamp(float(start), dt.timezone.utc).strftime(TS)[:-3]
    t1 = dt.datetime.fromtimestamp(float(end), dt.timezone.utc).strftime(TS)[:-3]
    for card in ("card0", "card1"):
        vals = []
        p = Path(round_dir) / f"{card}.csv"
        if p.exists():
            for line in p.read_text().splitlines():
                parts = [x.strip() for x in line.split(",")]
                if len(parts) >= 4 and parts[0][:1].isdigit() and t0 <= parts[0] <= t1:   # fixed-width UTC stamps
                    try:
                        vals.append(float(parts[3]))
                    except ValueError:
                        pass
        out[card] = {"peak_mib": round(max(vals), 1) if vals else None, "min_mib": round(min(vals), 1) if vals else None,
                     "samples": len(vals)}
    out["window"] = {"start_epoch": float(start), "end_epoch": float(end), "seconds": round(float(end) - float(start), 1)}
    return out


def prefix(text):
    hits = queries = 0.0
    seen = []
    for line in text.splitlines():
        if line.startswith("#") or "prefix_cache" not in line:
            continue
        name = line.split("{")[0].split(" ")[0]
        try:
            val = float(line.rsplit(" ", 1)[1])
        except (IndexError, ValueError):
            continue
        seen.append(name)
        # only the counters themselves: a `_created` sample holds a timestamp, not a count
        if name.endswith("prefix_cache_hits_total"):
            hits += val
        elif name.endswith("prefix_cache_queries_total"):
            queries += val
    return {"hits": hits, "queries": queries, "metrics": sorted(set(seen))}


# Only GapCaster's own LLMServerError (gapcaster/llm.py) marks a model-server failure: the CLI exits with
# "gapcaster: <message>", or a traceback names the class. A looser match could turn a counted failure of a
# held-out run into an attempt that is repeated.
SERVER_FAILURE = re.compile(r"^gapcaster: (model server broken again|model server answers '!!!|the restart command failed|model server still broken or unreachable|every model server stayed broken or unreachable)"
                            r"|^\S*LLMServerError: ", re.M)


def classify(exit_code, log_path, server_running):
    """heldout-protocol section 4. Exit 0 counts. An infrastructure failure does not count and is attempted again:
    the job's container could not start, the model server's container is not running, the disk filled, or the model
    server stayed broken past GapCaster's recovery limits (LLMServerError). A GapCaster process killed (137: out of
    memory, or stopped by the operator) and any other error count as failed runs."""
    try:
        ec = int(str(exit_code).strip())
    except ValueError:
        return "counted", f"exit code unreadable ({exit_code!r}): a failed run"
    if ec == 0:
        return "counted", "exit 0"
    tail = ""
    p = Path(log_path)
    if p.exists():
        tail = "\n".join(p.read_text(errors="replace").splitlines()[-60:])
    if ec in (125, 126, 127) and not tail:
        return "infrastructure", f"the job's container did not start (docker exit {ec})"
    if server_running != "1":
        return "infrastructure", "the model server's container was not running at the end of the attempt"
    if "No space left on device" in tail:
        return "infrastructure", "the disk filled"
    if SERVER_FAILURE.search(tail):
        return "infrastructure", "the model server stayed broken past GapCaster's recovery limits"
    if ec == 137:
        return "counted", "the GapCaster process was killed (exit 137: out of memory or stopped): a failed run"
    return "counted", f"exit {ec}: an error in the run, counted as a failed run"


def _film(manifest, film):
    m = json.loads(Path(manifest).read_text())
    for f in m["films"]:
        if f["id"] == film:
            inp = [x for x in f["files"] if x.get("role") == "input"]
            if len(inp) != 1:
                raise SystemExit(f"manifest: {film} has {len(inp)} input files")
            return f, inp[0]
    raise SystemExit(f"manifest: no film {film}")


def sha256(manifest, heldout_dir, film):
    _, x = _film(manifest, film)
    p = Path(heldout_dir) / x["local_path"]
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    ok = p.stat().st_size == x["bytes"] and h.hexdigest() == x["sha256"]
    print(json.dumps({"file": x["local_path"], "bytes": p.stat().st_size, "sha256": h.hexdigest(),
                      "manifest_sha256": x["sha256"], "matches": ok}))
    return 0 if ok else 1


def first_read(manifest, film, probe_path, out):
    """heldout-protocol 3.1 (Elephants Dream) and 6 (Sintel): record the container, codecs, resolution, start time and
    length, and compare them with the manifest's expected values. Differences are reported, never acted on."""
    _, x = _film(manifest, film)
    exp = x.get("expected_from_metadata") or {}
    pr = json.loads(Path(probe_path).read_text())
    fmt = pr.get("format", {})
    streams = pr.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video" and not (s.get("disposition") or {}).get("attached_pic")]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    dur = float(fmt.get("duration") or 0)
    rec = {"film": film, "file": x["local_path"], "container": fmt.get("format_name"), "duration_s": dur,
           "start_time_s": float(fmt.get("start_time") or 0),
           "video": [{"codec": s.get("codec_name"), "width": s.get("width"), "height": s.get("height"),
                      "avg_frame_rate": s.get("avg_frame_rate")} for s in video],
           "audio": [{"codec": s.get("codec_name"), "channels": s.get("channels"), "sample_rate": s.get("sample_rate")}
                     for s in audio],
           "expected": exp, "differences": []}
    if exp.get("duration_s") is not None and abs(dur - float(exp["duration_s"])) > 0.5:
        rec["differences"].append(f"length {dur:.3f} s against the expected {exp['duration_s']} s")
    m = re.search(r"(\d+)\s*x\s*(\d+)", str(exp.get("video", "")))
    if m and video and (video[0].get("width"), video[0].get("height")) != (int(m.group(1)), int(m.group(2))):
        rec["differences"].append(f"resolution {video[0].get('width')} x {video[0].get('height')} against the expected "
                                  f"{m.group(1)} x {m.group(2)}")
    if film == "sintel":
        mismatch = abs(dur - float(exp.get("duration_s", dur))) > 1.0 or SINTEL_LAST_CUE_S > dur
        rec["timing_mismatch"] = mismatch
        rec["timing_rule"] = ("heldout-protocol section 6: if the length differs from 888.035 s by more than 1 s, or the "
                              "last cue (10:29.80) lies outside the film, the overlap with the subtitles is reported as "
                              "'not available (timing mismatch)'")
    Path(out).write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec[k] for k in ("film", "duration_s", "differences")} | (
        {"timing_mismatch": rec["timing_mismatch"]} if "timing_mismatch" in rec else {})))
    return 0


def record(out, pairs):
    rec = {}
    for p in pairs:
        if "@=" in p:
            k, f = p.split("@=", 1)
            path = Path(f)
            if path.exists():
                txt = path.read_text(errors="replace")
                try:
                    rec[k] = json.loads(txt)
                except ValueError:
                    rec[k] = txt
            else:
                rec[k] = None
        else:
            k, v = p.split("=", 1)
            rec[k] = v
    Path(out).write_text(json.dumps(rec, indent=1))
    return 0


def device_check():
    """Protocol 3.6 evidence, in a separate short-lived container that tag-runs.sh starts for every Station run with the
    job's image, card 0's two device nodes and the job's ZE_* variables (no network, none of the job's other
    variables, mounts or capabilities): the device nodes that container can see, and what PyTorch and OpenVINO find."""
    import os
    out = {"ZE_AFFINITY_MASK": os.environ.get("ZE_AFFINITY_MASK"),
           "ZE_ENABLE_PCI_ID_DEVICE_ORDER": os.environ.get("ZE_ENABLE_PCI_ID_DEVICE_ORDER")}
    try:
        out["dri_nodes"] = sorted(n for n in os.listdir("/dev/dri") if n.startswith(("card", "renderD")))
    except OSError as e:
        out["dri_nodes_error"] = repr(e)
    try:
        from gapcaster.privacy import decline_telemetry          # before `import openvino` (privacy.py)
        decline_telemetry(log=lambda m: None)
    except Exception as e:  # noqa: BLE001
        out["telemetry_error"] = repr(e)
    try:
        import torch
        out["torch_xpu_device_count"] = torch.xpu.device_count()
    except Exception as e:  # noqa: BLE001
        out["torch_error"] = repr(e)
    try:
        import openvino as ov
        devs = ov.Core().available_devices
        out["openvino_devices"] = devs
        out["openvino_gpus"] = [d for d in devs if d.startswith("GPU")]
    except Exception as e:  # noqa: BLE001
        out["openvino_error"] = repr(e)
    out["one_card"] = out.get("torch_xpu_device_count") == 1 and len(out.get("openvino_gpus", [])) == 1
    if "dri_nodes" in out:            # the preferred evidence: one render node in the container
        out["one_render_node"] = sum(1 for n in out["dri_nodes"] if n.startswith("renderD")) == 1
    print(json.dumps(out))
    return 0


def reach_probe():
    import urllib.request
    for url in ("https://huggingface.co", "https://pypi.org", "http://1.1.1.1"):
        try:
            urllib.request.urlopen(url, timeout=5)
            print("REACHED", url)
        except Exception as e:  # noqa: BLE001
            print("blocked", url, type(e).__name__)
    return 0


def main(argv):
    cmd, a = argv[0], argv[1:]
    if cmd == "device-check":
        return device_check()
    if cmd == "reach-probe":
        return reach_probe()
    if cmd == "next-attempt":
        print(next_attempt(a[0]))
    elif cmd == "counted":
        print(counted(a[0], a[1]))
    elif cmd == "infra-in-a-row":
        print(infra_in_a_row(a[0], a[1]))
    elif cmd == "void":
        return void(a[0], a[1], " ".join(a[2:]))
    elif cmd == "heldout-done":
        return 0 if heldout_done(a[0], a[1]) else 1
    elif cmd == "peaks":
        print(json.dumps(peaks(*a[:3])))
    elif cmd == "prefix":
        print(json.dumps(prefix(Path(a[0]).read_text() if Path(a[0]).exists() else "")))
    elif cmd == "classify":
        c, why = classify(*a[:3])
        print(f"{c}\t{why}")
    elif cmd == "sha256":
        return sha256(*a[:3])
    elif cmd == "first-read":
        return first_read(*a[:4])
    elif cmd == "record":
        return record(a[0], a[1:])
    else:
        raise SystemExit(f"unknown command {cmd}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
