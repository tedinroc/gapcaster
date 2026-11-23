"""scripts/frame_check.py: the prompt is the protocol's, frames come from the run's clip, marks parse."""
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("frame_check", ROOT / "scripts" / "frame_check.py")
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)


def test_prompt_matches_protocol_word_for_word():
    text = (ROOT / "docs" / "eval-protocol.md").read_text(encoding="utf-8")
    m = re.search(r"one line at a time: \*(This is one line.*?giving the reason\.)\*", text)
    assert m, "protocol prompt not found"
    assert fc.PROMPT == m.group(1)


def test_num_format():
    assert fc.num(1.5) == "1.5"
    assert fc.num(2.0) == "2"
    assert fc.num(0.3333) == "0.333"
    assert fc.num(0) == "0"


def test_parse_mark():
    assert fc.parse_mark("accurate. The frame shows it.") == "accurate"
    assert fc.parse_mark("**Minor** — the colour is off.") == "minor"
    assert fc.parse_mark("Wrong: nobody is there.") == "wrong"
    assert fc.parse_mark("I think it is accurate") is None
    assert fc.parse_mark("") is None


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_prepare_and_collect(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=4:size=64x48:rate=10",
                    str(run / "clip.mp4")], check=True)
    doc = {"lines": [
        {"id": "AD001", "start": 0.3, "duration": 1.4, "text": "A test pattern.", "status": "fit"},
        {"id": "AD002", "start": 2.0, "duration": 1.0, "text": "Dropped line.", "status": "overflow"},
        {"id": "AD003", "start": 2.5, "duration": 1.0, "text": "Colour bars \"move\".", "status": "fit"},
    ]}
    (run / "script.json").write_text(json.dumps(doc), encoding="utf-8")
    out = tmp_path / "fc"
    assert fc.prepare(run, out) == 2
    rows = [json.loads(x) for x in (out / "prompts.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["id"] for r in rows] == ["AD001", "AD003"]
    assert rows[0]["mid"] == "1" and rows[0]["start"] == "0.3" and rows[0]["end"] == "1.7"
    assert "(at 1 s; the line plays from 0.3 s to 1.7 s)" in rows[0]["prompt"]
    assert (out / "AD001.png").stat().st_size > 0
    replies = [
        {"id": "AD001", "attempt": 1, "reply": "Not sure."},
        {"id": "AD001", "attempt": 2, "reply": "Accurate. It is a test pattern."},
        {"id": "AD003", "attempt": 1, "reply": "x"},
        {"id": "AD003", "attempt": 2, "reply": "y"},
        {"id": "AD003", "attempt": 3, "reply": "z"},
    ]
    rp = tmp_path / "replies.json"
    rp.write_text(json.dumps(replies), encoding="utf-8")
    counts = fc.collect(out, rp)
    assert counts["accurate"] == 1 and counts["unparsable"] == 1
    log = [json.loads(x) for x in (out / "frame-check.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(log) == 5 and sum(1 for x in log if x["final"]) == 1
    rp.write_text(json.dumps(replies + [{"id": "AD003", "attempt": 4, "reply": "minor"}]), encoding="utf-8")
    with pytest.raises(SystemExit):
        fc.collect(out, rp)
