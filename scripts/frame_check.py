#!/usr/bin/env python3
"""Frame check of eval-protocol.md section 4, as amended by Amendment 3.

Two steps, run on the Mac on a run folder copied back from the B70:

    python3 scripts/frame_check.py prepare <run-dir> <out-dir>
        For every placed line of <run-dir>/script.json (status "fit"), grabs one frame from the
        run's own clip.mp4 at the line's midpoint with the protocol's ffmpeg command, and writes
        <out-dir>/<line id>.png and <out-dir>/prompts.jsonl (one prompt per line, the protocol's
        wording unchanged).

    python3 scripts/frame_check.py collect <out-dir> <replies.json>
        <replies.json> is a list of {"id", "attempt", "reply"}: every reply of every call, retries
        included, in the order they were made (each call is one independent subagent given only that
        line's frame and prompt). Writes <out-dir>/frame-check.jsonl (prompt and reply word for word,
        with the parsed mark) and <out-dir>/marks.csv (the final mark and reason per line), and
        prints the counts. The first reply that starts with a valid mark is final; at most three
        calls per line (two retries); a line with no valid mark after that is reported "unparsable".

No network, no model call here: the calls are made by the workflow (Amendment 3).
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

# eval-protocol.md section 4, "Marker": the prompt, word for word.
PROMPT = (
    'This is one line of audio description and one frame from the moment it plays (at {mid} s; '
    'the line plays from {start} s to {end} s). Line: "{text}". Judge only whether what the line says '
    'matches the picture, not its style. Mark it accurate if everything it says can be seen in this '
    'frame or fits it, and nothing misleads; minor if it is mostly right but one detail is imprecise '
    '(a colour, count or position, an inconsistent name, too vague); wrong if at least one thing does '
    'not match the picture or would mislead (something not on screen, the wrong character or gender, '
    'who did what reversed, a guess about thoughts or what happens next stated as fact). If you are '
    'unsure between two marks, choose the more severe. Reply with the mark, then one sentence giving '
    'the reason.'
)
MARKS = ("accurate", "minor", "wrong")
MAX_CALLS = 3


def num(x: float) -> str:
    """Seconds as written in the prompt and passed to ffmpeg: up to 3 decimals, no trailing zeros."""
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return s if s else "0"


def placed_lines(run: Path):
    doc = json.loads((run / "script.json").read_text(encoding="utf-8"))
    for ln in doc.get("lines", []):
        if ln.get("status") != "fit":
            continue
        start = float(ln["start"])
        dur = float(ln["duration"])
        yield {"id": ln["id"], "start": num(start), "end": num(start + dur),
               "mid": num(start + dur / 2), "text": ln["text"]}


def prepare(run: Path, out: Path) -> int:
    clip = run / "clip.mp4"
    if not clip.is_file():
        sys.exit(f"no clip.mp4 in {run}")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for ln in placed_lines(run):
        frame = out / f"{ln['id']}.png"
        # The protocol's command: ffmpeg -ss <mid> -i clip.mp4 -frames:v 1 <line id>.png
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", ln["mid"], "-i", str(clip),
                        "-frames:v", "1", str(frame)], check=True)
        prompt = PROMPT.format(mid=ln["mid"], start=ln["start"], end=ln["end"], text=ln["text"])
        rows.append({**ln, "frame": frame.name, "prompt": prompt})
    with (out / "prompts.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} placed lines; frames and prompts in {out}")
    return len(rows)


def parse_mark(reply: str):
    m = re.match(r"\s*\**\s*(accurate|minor|wrong)\b", reply or "", re.I)
    return m.group(1).lower() if m else None


def collect(out: Path, replies_path: Path) -> dict:
    prompts = {}
    for line in (out / "prompts.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        prompts[r["id"]] = r
    replies = json.loads(replies_path.read_text(encoding="utf-8"))
    final, calls = {}, {}
    with (out / "frame-check.jsonl").open("w", encoding="utf-8") as f:
        for rep in replies:
            lid = rep["id"]
            if lid not in prompts:
                sys.exit(f"reply for unknown line {lid}")
            calls[lid] = calls.get(lid, 0) + 1
            if calls[lid] > MAX_CALLS:
                sys.exit(f"line {lid}: more than {MAX_CALLS} calls")
            mark = parse_mark(rep["reply"])
            used = mark is not None and lid not in final
            if used:
                final[lid] = {"mark": mark, "reason": rep["reply"].strip()}
            f.write(json.dumps({"id": lid, "attempt": rep.get("attempt", calls[lid]),
                                "prompt": prompts[lid]["prompt"], "frame": prompts[lid]["frame"],
                                "reply": rep["reply"], "mark": mark, "final": used},
                               ensure_ascii=False) + "\n")
    counts = {k: 0 for k in MARKS + ("unparsable", "not_called")}
    with (out / "marks.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "mid_s", "text", "mark", "reason"])
        for lid, p in prompts.items():
            if lid in final:
                mark, reason = final[lid]["mark"], final[lid]["reason"]
            elif calls.get(lid):
                mark, reason = "unparsable", ""
            else:
                mark, reason = "not_called", ""
            counts[mark] += 1
            w.writerow([lid, p["mid"], p["text"], mark, reason])
    print(json.dumps(counts))
    return counts


def main(argv):
    if len(argv) == 4 and argv[1] == "prepare":
        prepare(Path(argv[2]), Path(argv[3]))
    elif len(argv) == 4 and argv[1] == "collect":
        collect(Path(argv[2]), Path(argv[3]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
