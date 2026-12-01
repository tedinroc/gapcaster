"""run() end to end on a generated clip, with the models replaced by fakes: the stages that now run
side by side (shots beside the dialogue map, mix beside the verifier) and the clip cutting."""
import json
import shutil
import subprocess

import numpy as np
import pytest

from gapcaster import media, pipeline
from gapcaster.config import Settings

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def make_clip(path, seconds=8, vcodec="libx264", acodec="aac"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size=320x180:rate=24:duration={seconds}",
                    "-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}", "-c:v", vcodec, "-pix_fmt", "yuv420p",
                    "-c:a", acodec, "-shortest", str(path)], check=True)
    return path


class Stats:
    calls = 0

    def as_dict(self):
        return {"calls": self.calls}


class FakeModel:
    def __init__(self):
        self.stats = Stats()

    def chat(self, prompt, images=None, max_tokens=200, temperature=0.4):
        self.stats.calls += 1
        if prompt.startswith("You are helping"):
            return json.dumps({"who": "Celia", "where": "a lab", "action": "Celia walks", "text": "",
                               "key": "Celia walks past a test pattern", "confidence": 0.9})
        if prompt.startswith("Check an audio"):
            return '{"supported": true, "unsupported": []}'
        if prompt.startswith("You write ONE"):
            return "Celia walks past a test pattern."
        return prompt.rsplit("Line: ", 1)[-1]


class FakeTTS:
    def __init__(self, *a, **k):
        self.sr, self.calls, self.audio_seconds, self.backend = 24000, 0, 0.0, "fake"

    def synth(self, text, speed=1.0):
        d = 0.3 * len(text.split()) / speed
        self.calls += 1
        self.audio_seconds += d
        return np.full(int(d * self.sr), 0.1, dtype=np.float32), d


def test_run_end_to_end_with_fakes(tmp_path, monkeypatch):
    clip = make_clip(tmp_path / "in.mp4")
    words = [{"w": w, "start": t, "end": t + 0.3, "p": 1.0} for w, t in [("hello", 0.2), ("there", 0.6), ("bye", 6.6)]]
    monkeypatch.setattr(pipeline.gapmap, "transcribe", lambda *a, **k: (words, "hello there bye"))
    monkeypatch.setattr(pipeline.gapmap, "vad_speech", lambda *a, **k: [])
    monkeypatch.setattr(pipeline.llm, "make", lambda s: FakeModel())
    monkeypatch.setattr(pipeline, "TTS", FakeTTS)
    doc = pipeline.run(clip, tmp_path / "out", settings=Settings(concurrency=4), log=lambda *a: None)
    out = tmp_path / "out"
    m = doc["metrics"]
    assert (out / "script.json").exists() and (out / "clip_with_ad.mp4").exists() and (out / "ad_track.wav").exists()
    assert m["lines_placed"] >= 1 and all(r["verify"].get("supported") is True for r in doc["lines"])
    assert {"shots", "dialogue_map", "load_models", "verify", "mix"} <= set(m["stages"])
    assert all((out / f).exists() for sh in doc["shots"] for f in sh["frames"])
    assert abs(media.duration(out / "clip_with_ad.mp4") - 8) < 0.2


def test_whole_h264_file_is_copied(tmp_path):
    src = make_clip(tmp_path / "in.mp4")
    info = media.probe(src)
    args = media.cut_args(src, tmp_path / "c.mp4", 0.0, info["duration"], info)
    assert args[args.index("-c:v") + 1] == "copy" and "libx264" not in args
    assert args[args.index("-c:a") + 1] == "aac"           # the audio is always re-encoded the same way
    media.cut(src, tmp_path / "c.mp4", 0.0, info["duration"])
    assert abs(media.duration(tmp_path / "c.mp4") - info["duration"]) < 0.05


def test_windows_and_other_codecs_are_re_encoded(tmp_path):
    src = make_clip(tmp_path / "in.mp4")
    info = media.probe(src)
    assert "libx264" in media.cut_args(src, "c.mp4", 2.0, info["duration"], info)       # starts later
    assert "libx264" in media.cut_args(src, "c.mp4", 0.0, 5.0, info)                    # ends early
    hevc = dict(info, video=dict(info["video"], codec="hevc"))                           # not every browser plays it
    assert "libx264" in media.cut_args(src, "c.mp4", 0.0, info["duration"], hevc)
    late = dict(info, start=1.4)                                                          # timestamps not from zero
    assert "libx264" in media.cut_args(src, "c.mp4", 0.0, info["duration"], late)
    silent = {k: v for k, v in info.items() if k != "audio"}                             # no audio: copy is fine
    assert "copy" in media.cut_args(src, "c.mp4", 0.0, info["duration"], silent)
    mp3 = dict(info, audio=dict(info["audio"], codec="mp3"))                             # video copied, audio to AAC
    a = media.cut_args(src, "c.mp4", 0.0, info["duration"], mp3)
    assert a[a.index("-c:v") + 1] == "copy" and a[a.index("-c:a") + 1] == "aac"
    media.cut(src, tmp_path / "w.mp4", 2.0, 6.0)
    assert abs(media.duration(tmp_path / "w.mp4") - 4.0) < 0.1


# --- review fixes (11/12) ---------------------------------------------------------------------------

def test_variable_frame_rate_is_re_encoded(tmp_path):
    """A slideshow-like file keeps sparse frames when copied, and shot detection counts frames."""
    src = tmp_path / "vfr.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=25:duration=8",
                    "-vf", r"select='lt(n\,25)+gt(n\,150)+eq(n\,80)'", "-fps_mode", "vfr", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(src)], check=True)
    info = media.probe(src)
    assert info["video"]["avg_fps"] < 0.9 * info["video"]["fps"]
    assert "libx264" in media.cut_args(src, "c.mp4", 0.0, info["duration"], info)


def test_copy_only_for_plain_files(tmp_path):
    src = make_clip(tmp_path / "in.mp4")
    info = media.probe(src)
    full = info["duration"]
    assert info["n_video"] == 1 and info["n_audio"] == 1 and info["video"]["pix_fmt"] == "yuv420p"
    for bad in [dict(info, format="avi"),                                                 # no presentation timestamps
                dict(info, video=dict(info["video"], pix_fmt="yuv444p")),                 # not every browser plays it
                dict(info, n_audio=2),                                                    # which audio track: as before
                dict(info, n_video=2)]:
        assert "libx264" in media.cut_args(src, "c.mp4", 0.0, full, bad)


def test_cover_art_is_not_a_second_video_stream(tmp_path):
    src = make_clip(tmp_path / "in.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=64x64", "-frames:v", "1",
                    str(tmp_path / "cover.png")], check=True)
    out = tmp_path / "art.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", str(tmp_path / "cover.png"), "-map", "0", "-map", "1",
                    "-c", "copy", "-c:v:1", "png", "-disposition:v:1", "attached_pic", str(out)], check=True)
    info = media.probe(out)
    assert info["n_video"] == 1 and info["video"]["codec"] == "h264"


def streams(path):
    return json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=index,codec_type,codec_name,width,height"
         ":stream_disposition=attached_pic", "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout)["streams"]


def cover_art_first(src, dst):
    """The same MP4 with its cover art read as stream 0. ffmpeg writes cover art into moov/udta after the
    tracks, so on reading it is always the last stream; moving udta in front of the tracks makes it the
    first. Only the order of moov's children changes, so no sample offset moves."""
    import struct
    data = bytearray(src.read_bytes())

    def children(start, end):
        while start < end:
            size, kind = struct.unpack(">I4s", data[start:start + 8])
            assert size >= 8                                               # no 64-bit sizes in a small file
            yield start, size, kind
            start += size
    for off, size, kind in list(children(0, len(data))):
        if kind == b"moov":
            kids = [(k, bytes(data[o:o + s])) for o, s, k in children(off + 8, off + size)]
            data[off + 8:off + size] = (b"".join(b for k, b in kids if k != b"trak")
                                        + b"".join(b for k, b in kids if k == b"trak"))
    dst.write_bytes(data)
    return dst


def test_the_copy_maps_the_film_not_the_cover_art(tmp_path):
    """probe() skips cover art, so the copy maps the stream probe() chose by its index; "0:v:0" would be the
    cover art in a file whose first video stream is the cover."""
    src = make_clip(tmp_path / "in.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=64x64", "-frames:v", "1",
                    str(tmp_path / "cover.png")], check=True)
    art = tmp_path / "art.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", str(tmp_path / "cover.png"), "-map", "0", "-map", "1",
                    "-c", "copy", "-c:v:1", "png", "-disposition:v:1", "attached_pic", str(art)], check=True)
    first = cover_art_first(art, tmp_path / "first.mp4")
    st = streams(first)
    assert [(s["codec_type"], s["codec_name"]) for s in st] == [("video", "png"), ("video", "h264"), ("audio", "aac")]
    assert st[0]["disposition"]["attached_pic"] == 1                       # the first video stream is the cover

    info = media.probe(first)
    assert info["n_video"] == 1 and info["video"]["codec"] == "h264"
    assert info["video"]["index"] == 1 and info["audio"]["index"] == 2
    args = media.cut_args(first, tmp_path / "c.mp4", 0.0, info["duration"], info)
    assert args[args.index("-c:v") + 1] == "copy"
    assert [args[i + 1] for i, a in enumerate(args) if a == "-map"] == ["0:1", "0:2?"]

    media.cut(first, tmp_path / "c.mp4", 0.0, info["duration"])
    out = streams(tmp_path / "c.mp4")
    assert [(s["codec_name"], s["width"], s["height"]) for s in out if s["codec_type"] == "video"] == [("h264", 320, 180)]
    assert [s["codec_name"] for s in out if s["codec_type"] == "audio"] == ["aac"]


def test_ffmpeg_never_gets_the_terminal(monkeypatch):
    seen = []
    monkeypatch.setattr(media.subprocess, "run", lambda args, **kw: seen.append(kw))
    media.run(["ffmpeg", "-version"])
    assert seen[0]["stdin"] is media.subprocess.DEVNULL


def test_a_failed_run_does_not_wait_for_shot_detection(tmp_path, monkeypatch):
    import time
    clip = make_clip(tmp_path / "in.mp4")
    monkeypatch.setattr(pipeline.scenes, "shots", lambda *a, **k: time.sleep(5) or [])

    def broken(*a, **k):
        raise RuntimeError("no speech model")
    monkeypatch.setattr(pipeline.gapmap, "transcribe", broken)
    t = time.time()
    import threading
    with pytest.raises(RuntimeError, match="no speech model"):
        pipeline.run(clip, tmp_path / "out", settings=Settings(concurrency=4), log=lambda *a: None)
    assert time.time() - t < 3
    # shot detection is still running; it must not keep the process alive (a daemon thread)
    busy = [th for th in threading.enumerate() if th is not threading.main_thread() and th.is_alive()]
    assert busy and all(th.daemon for th in busy if "Thread" in th.name or th.name.startswith("Thread-"))


def test_a_failure_beside_the_main_thread_is_raised():
    job = pipeline.Beside(lambda: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        job.result()
    assert pipeline.Beside(lambda: 7).result() == 7


def test_a_missing_spacy_model_stops_before_kokoro_loads(monkeypatch):
    pytest.importorskip("kokoro")   # [intel] or [zh] extra
    from gapcaster import prepare
    monkeypatch.setattr(prepare, "spacy_ready", lambda: False)
    from gapcaster.tts import TTS
    with pytest.raises(RuntimeError, match="gapcaster prepare"):
        TTS("", "af_heart", backend="kokoro", device="cpu")


def fakes(monkeypatch):
    words = [{"w": w, "start": t, "end": t + 0.3, "p": 1.0} for w, t in [("hello", 0.2), ("there", 0.6), ("bye", 6.6)]]
    monkeypatch.setattr(pipeline.gapmap, "transcribe", lambda *a, **k: (words, "hello there bye"))
    monkeypatch.setattr(pipeline.gapmap, "vad_speech", lambda *a, **k: [])
    monkeypatch.setattr(pipeline.llm, "make", lambda s: FakeModel())
    monkeypatch.setattr(pipeline, "TTS", FakeTTS)


def test_a_second_run_reuses_the_first_runs_reading_of_the_film(tmp_path, monkeypatch):
    import threading
    clip = make_clip(tmp_path / "in.mp4")
    fakes(monkeypatch)
    calls = []
    real = pipeline.scenes.shots
    monkeypatch.setattr(pipeline.scenes, "shots", lambda *a, **k: calls.append(1) or real(*a, **k))
    out_b = {}
    # the second run starts first and waits for the first run's facts.json
    t = threading.Thread(target=lambda: out_b.update(doc=pipeline.run(
        clip, tmp_path / "b", settings=Settings(concurrency=4), log=lambda *a: None, reuse=tmp_path / "a")))
    t.start()
    doc_a = pipeline.run(clip, tmp_path / "a", settings=Settings(concurrency=4), log=lambda *a: None)
    t.join(timeout=60)
    doc_b = out_b["doc"]
    assert calls == [1]                                            # the film was read once
    assert doc_b["gaps"] == doc_a["gaps"] and len(doc_b["shots"]) == len(doc_a["shots"])
    assert {"prepare", "shots", "dialogue_map", "shot_facts"}.isdisjoint(doc_b["metrics"]["stages"])
    assert "reuse_wait" in doc_b["metrics"]["stages"]
    assert all(f.startswith("../a/frames/") for sh in doc_b["shots"] for f in sh["frames"])
    assert (tmp_path / "b" / "clip_with_ad.mp4").exists()


def test_reuse_refuses_facts_made_with_other_settings(tmp_path, monkeypatch):
    clip = make_clip(tmp_path / "in.mp4")
    fakes(monkeypatch)
    pipeline.run(clip, tmp_path / "a", settings=Settings(concurrency=4), log=lambda *a: None)
    with pytest.raises(ValueError, match="different settings"):
        pipeline.run(clip, tmp_path / "b", settings=Settings(concurrency=4, min_slot=2.0), log=lambda *a: None,
                     reuse=tmp_path / "a")


def test_enqueue_bilingual_makes_an_english_and_a_chinese_job(tmp_path):
    import json as js
    from gapcaster.cli import main
    main(["enqueue", str(tmp_path / "q"), "/media/a.mov", "--out", str(tmp_path / "out" / "a"), "--bilingual",
          "--", "--cast", "c.yaml", "--inject", "40"])
    jobs = sorted((tmp_path / "q" / "pending").glob("*.json"))
    en, zh = (js.loads(p.read_text()) for p in jobs)
    assert [p.stem for p in jobs] == ["a.1-en", "a.2-zh-TW"]
    assert en["args"] == ["--cast", "c.yaml", "--inject", "40", "--lang", "en"]
    assert zh["args"] == ["--cast", "c.yaml", "--lang", "zh-TW", "--reuse", en["out"]]


def test_certificate_from_a_run(tmp_path, monkeypatch):
    from gapcaster import certificate
    clip = make_clip(tmp_path / "in.mp4")
    fakes(monkeypatch)
    pipeline.run(clip, tmp_path / "a", settings=Settings(concurrency=4), log=lambda *a: None)
    c = certificate.build(tmp_path / "a")
    assert c["draft"]["placed"] >= 1 and c["draft"]["placed_and_fitting"] == c["draft"]["placed"]
    assert c["verifier_on_planted_errors"] == "not run"
    page = (tmp_path / "a" / "certificate.html").read_text()
    assert "Quality certificate" in page and str(tmp_path) not in page
    assert str(tmp_path) not in (tmp_path / "a" / "certificate.json").read_text()
