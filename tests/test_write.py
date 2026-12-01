"""Parallel writing (independent chains of silences) must give the same lines as the serial loop."""
import re
import threading
import time

import numpy as np
import pytest

from gapcaster.config import Settings
from gapcaster.pipeline import Writer, chains, needs_context, text_owners, write_lines


class FakeModel:
    """Replies depend only on what is visible (never on the recent lines), so serial and parallel
    writing must agree line for line. Tracks how many requests are in flight."""

    def __init__(self, delay=0.005):
        self.delay, self.lock, self.inflight, self.peak, self.calls = delay, threading.Lock(), 0, 0, 0

    def chat(self, prompt, images=None, max_tokens=200, temperature=0.4):
        with self.lock:
            self.inflight += 1
            self.calls += 1
            self.peak = max(self.peak, self.inflight)
        try:
            time.sleep(self.delay)
            return self._reply(prompt)
        finally:
            with self.lock:
                self.inflight -= 1

    def _reply(self, prompt):
        if prompt.startswith("You write ONE"):
            key = re.search(r"key=([^\n]*)", prompt).group(1)
            if key == "nothing":
                return "SKIP"
            text = re.search(r'not read yet[^:]*: "([^"]+)"', prompt)
            return (f"A sign: {text.group(1)}. " if text else "") + key
        line = re.search(r"Line: (.*)$", prompt, re.S).group(1).strip()
        if prompt.startswith("Shorten"):
            target = int(re.search(r"at most (\d+) words", prompt).group(1))
            return " ".join(line.split()[:target])
        return line


class FakeTTS:
    """0.4 s per word; fails if two threads synthesise at once (the real model is not shared safely)."""
    sr = 100

    def __init__(self):
        self.busy, self.calls, self.audio_seconds = False, 0, 0.0

    def synth(self, text, speed=1.0):
        assert not self.busy, "TTS called from two threads at once"
        self.busy = True
        try:
            time.sleep(0.001)
            d = 0.4 * len(text.split()) / speed
            self.calls += 1
            self.audio_seconds += d
            return np.zeros(int(d * self.sr), dtype=np.float32), d
        finally:
            self.busy = False


def shot(i, t0, t1, key, text=""):
    return {"id": f"S{i:03d}", "start": t0, "end": t1,
            "facts": {"who": "Celia", "where": "a lab", "action": key, "text": text, "key": key, "confidence": 0.9}}


def film():
    """Fourteen slots: two long silences split at cuts (dependent runs), separate silences, a pair
    closer than `breath`, repeats inside and across chains, on-screen text shown twice, a SKIP."""
    shots = [
        shot(1, 0.0, 6.0, "Celia opens the door"),
        shot(2, 6.0, 9.0, "Celia walks in", "EXIT"),
        shot(3, 9.0, 14.0, "Celia walks in"),                    # repeat inside a chain
        shot(4, 14.0, 20.0, "A robot raises its arm", "ERROR"),
        shot(5, 20.0, 26.0, "A robot raises its arm"),          # repeat of the line just before the next chain
        shot(6, 26.0, 32.0, "Thom sits at a desk", "ERROR"),    # text already read in an earlier chain
        shot(7, 32.0, 40.0, "nothing"),
        shot(8, 40.0, 48.0, "Rain falls on the dome"),
        shot(9, 48.0, 56.0, "A long sentence about many many small things happening at once on the deck"),
        shot(10, 56.0, 62.0, "Celia smiles"),
        shot(11, 43.0, 46.0, "Thunder shakes the glass"),
    ]
    slots = [
        {"start": 0.5, "end": 6.0, "shots": ["S001"], "prev": []},
        {"start": 6.0, "end": 9.0, "shots": ["S002"], "prev": ["S001"]},        # same silence, split at a cut
        {"start": 9.0, "end": 12.0, "shots": ["S003"], "prev": []},
        {"start": 15.0, "end": 19.5, "shots": ["S004"], "prev": []},            # new silence, own chain
        {"start": 20.5, "end": 24.0, "shots": ["S005"], "prev": []},            # chain of its own; repeats S004's line
        {"start": 24.4, "end": 25.9, "shots": ["S005"], "prev": []},            # < breath after the slot before: same chain
        {"start": 27.0, "end": 31.0, "shots": ["S006"], "prev": []},
        {"start": 33.0, "end": 39.0, "shots": ["S007"], "prev": []},            # SKIP
        {"start": 41.0, "end": 43.2, "shots": ["S008"], "prev": []},
        {"start": 43.2, "end": 45.0, "shots": ["S011"], "prev": []},            # pushed to 43.8 by the line before; shortened
        {"start": 49.0, "end": 53.0, "shots": ["S009"], "prev": []},            # needs shortening
        {"start": 53.0, "end": 55.0, "shots": ["S009"], "prev": []},            # pushed to 53.4; repeat
        {"start": 57.0, "end": 61.0, "shots": ["S010"], "prev": []},
        {"start": 61.0, "end": 62.0, "shots": [], "prev": []},                  # nothing on screen
    ]
    return shots, slots


def write(parallel, concurrency=8):
    shots, slots = film()
    by_id = {sh["id"]: sh for sh in shots}
    s = Settings(concurrency=concurrency)
    model, tts = FakeModel(), FakeTTS()
    w = Writer(model, tts, by_id, [], [], 0.0, s, tts_lock=threading.Lock() if parallel else None)
    items, repeats, info = write_lines(w, slots, s, parallel)
    return items, repeats, info, model, tts


def as_plain(items):
    return [(rec, None if audio is None else len(audio)) for rec, audio in items]


def test_chains_split_where_no_line_can_push_the_next():
    _, slots = film()
    groups = chains(slots, breath=0.8)
    starts = [[sl["start"] for sl in g] for g in groups]
    assert starts == [[0.5, 6.0, 9.0], [15.0], [20.5, 24.4], [27.0], [33.0], [41.0, 43.2], [49.0, 53.0], [57.0, 61.0]]


def test_parallel_writing_matches_the_serial_loop():
    serial, rep_s, info_s, _, _ = write(parallel=False)
    par, rep_p, info_p, model, _ = write(parallel=True)
    assert as_plain(par) == as_plain(serial)
    assert rep_p == rep_s
    assert info_s == {"write_mode": "serial"}
    assert info_p["write_chains"] == 8
    # the chain at 20.5 s opens with a repeat of the line at 15.0 s: it is written again with that line
    assert info_p["write_chains_rewritten_with_context"] == 1
    assert model.peak > 1


def test_serial_loop_behaviour_is_kept():
    items, repeats, _, model, _ = write(parallel=False)
    texts = [rec["text"] for rec, _ in items]
    assert texts == ["Celia opens the door", "A sign: EXIT. Celia walks in", "A sign: ERROR. A robot raises its arm",
                     "Thom sits at a desk", "Rain falls on the dome", "Thunder shakes",
                     "A long sentence about many many small things", "Celia smiles"]   # 8 words: 15 * 4.0 / 6.000…01 * 0.9 floors to 8
    assert repeats == 4            # S003 inside a chain, S005 twice across chains, S009 after its shortened line
    pushed = items[5][0]
    assert pushed["start"] == 43.8 and pushed["status"] == "fit" and len(pushed["attempts"]) == 2
    assert all(audio is not None for _, audio in items)
    assert model.peak == 1


def test_tts_is_never_shared_between_threads():
    for _ in range(3):
        write(parallel=True, concurrency=16)


def test_a_line_never_outlasts_its_slot():
    items, *_ = write(parallel=True)
    for rec, audio in items:
        if audio is not None:
            assert rec["start"] + rec["duration"] <= rec["window_end"] + 1e-6


def test_needs_context_looks_at_the_first_two_placed_lines_only():
    def item(text, placed=True):
        rec = {"text": text, "attempts": [{"text": text}]}
        return rec, (np.zeros(1) if placed else None)
    before = ["A robot raises its arm"]
    assert needs_context([item("A robot raises its arm")], before)
    assert needs_context([item("Rain falls", placed=False), item("A robot raises its arm")], before)
    assert not needs_context([item("Rain falls"), item("Snow falls"), item("A robot raises its arm")], before)
    assert not needs_context([item("A robot raises its arm")], [])


def test_on_screen_text_belongs_to_the_first_chain_that_shows_it():
    shots, slots = film()
    by_id = {sh["id"]: sh for sh in shots}
    groups = chains(slots, 0.8)
    owned = text_owners(groups, by_id, Settings().min_slot)
    assert owned[0] == {"exit"} and owned[1] == {"error"} and owned[3] == set()


# --- models come from the local cache --------------------------------------------------------------

@pytest.fixture
def hub_calls(monkeypatch):
    huggingface_hub = pytest.importorskip("huggingface_hub")   # not in the [dev] extra
    from gapcaster.hub import _missing
    calls, cached = [], set()

    def fake(repo, filename=None, **kw):
        calls.append((repo, filename, kw.get("local_files_only", False)))
        if kw.get("local_files_only") and (repo, filename) not in cached:
            raise _missing()("not cached")
        return f"/cache/{repo}/{filename or ''}"
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", lambda repo, filename, **kw: fake(repo, filename, **kw))
    monkeypatch.setattr(huggingface_hub, "snapshot_download", lambda repo, **kw: fake(repo, None, **kw))
    return calls, cached


def test_cached_model_never_contacts_the_hub(hub_calls):
    from gapcaster.hub import local
    calls, cached = hub_calls
    cached.update({("hexgrad/Kokoro-82M", "config.json"), ("OpenVINO/whisper", None)})
    assert local("hexgrad/Kokoro-82M", "config.json").endswith("config.json")
    assert local("OpenVINO/whisper")
    assert calls == [("hexgrad/Kokoro-82M", "config.json", True), ("OpenVINO/whisper", None, True)]


def test_missing_model_is_downloaded_once(hub_calls):
    from gapcaster.hub import local
    calls, _ = hub_calls
    said = []
    local("hexgrad/Kokoro-82M", "voices/af_heart.pt", log=said.append)
    assert calls == [("hexgrad/Kokoro-82M", "voices/af_heart.pt", True), ("hexgrad/Kokoro-82M", "voices/af_heart.pt", False)]
    assert "downloading it once" in said[0]


def test_local_folder_is_used_as_is(hub_calls, tmp_path):
    from gapcaster.hub import local
    calls, _ = hub_calls
    assert local(str(tmp_path)) == str(tmp_path)
    assert local(str(tmp_path), "config.json") == str(tmp_path / "config.json")
    assert calls == []


# --- review fixes -----------------------------------------------------------------------------------

def test_run_wires_a_tts_lock_only_for_parallel_writing():
    from gapcaster import llm
    from gapcaster.pipeline import make_writer

    class InProcess(llm.MLXBackend):
        def __init__(self):     # no model load
            pass
    shots, _ = film()
    by_id = {sh["id"]: sh for sh in shots}
    for model, s, want in [(FakeModel(), Settings(concurrency=8), True),
                           (FakeModel(), Settings(concurrency=1), False),
                           (FakeModel(), Settings(concurrency=8, write_parallel=False), False),
                           (InProcess(), Settings(concurrency=8), False)]:
        w, parallel = make_writer(model, FakeTTS(), by_id, [], [], 0.0, s)
        assert parallel is want and (w.tts_lock is not None) is want


def test_a_failing_chain_stops_the_others():
    """A long chain runs first; a short one fails at once. The failure must surface at once and stop
    the rest (an ordered map would wait for the long chain while the other workers kept going)."""
    class Boom(FakeModel):
        def _reply(self, prompt):
            if "key=boom" in prompt:
                raise RuntimeError("server said no")
            return super()._reply(prompt)
    long_run = [shot(i, 2.0 * i, 2.0 * i + 2, f"Robot {chr(65 + i)} rolls forward") for i in range(20)]
    singles = [shot(100 + j, 100.0 + 10 * j, 108.0 + 10 * j, "boom" if j == 1 else f"Celia waves at window {chr(65 + j)}")
               for j in range(30)]
    slots = ([{"start": 2.0 * i, "end": 2.0 * i + 2, "shots": [f"S{i:03d}"], "prev": []} for i in range(20)]
             + [{"start": 101.0 + 10 * j, "end": 107.0 + 10 * j, "shots": [f"S{100 + j:03d}"], "prev": []} for j in range(30)])
    by_id = {sh["id"]: sh for sh in long_run + singles}
    s = Settings(concurrency=4)
    assert len(chains(slots, s.breath)) == 31
    model = Boom(delay=0.05)
    w = Writer(model, FakeTTS(), by_id, [], [], 0.0, s, tts_lock=threading.Lock())
    with pytest.raises(RuntimeError, match="server said no"):
        write_lines(w, slots, s, parallel=True)
    time.sleep(0.5)                      # chains already running finish their current slot
    assert model.calls < 12              # about 50 if the long chain and the queue had run on


def test_progress_is_logged_while_writing():
    shots, slots = film()
    said = []
    w = Writer(FakeModel(), FakeTTS(), {sh["id"]: sh for sh in shots}, [], [], 0.0, Settings(), log=said.append)
    items, _, _ = write_lines(w, slots, Settings(), parallel=False)
    assert len(said) == len(items) and "[fit] Celia opens the door" in said[0]


def test_mlx_tts_still_gets_the_repo_id(monkeypatch):
    import types
    utils = pytest.importorskip("mlx_audio.tts.utils")   # [mac] extra
    from gapcaster.tts import TTS
    seen = []

    class M:
        sample_rate = 24000

        def generate(self, **kw):
            yield types.SimpleNamespace(audio=np.ones(2400, dtype=np.float32))
    monkeypatch.setattr(utils, "load_model", lambda path: seen.append(path) or M())
    TTS("mlx-community/Kokoro-82M-bf16", "af_heart", backend="mlx")
    assert seen == ["mlx-community/Kokoro-82M-bf16"]     # mlx-audio reads the model type from the repo name


# --- a pool of TTS pipelines (Kokoro on the CPU) ---------------------------------------------------

class TwinTTS(FakeTTS):
    """Stands in for Kokoro on the CPU: each instance is single-threaded, twins can run side by side."""
    backend, device = "kokoro", "cpu"
    active, peak, guard = 0, 0, threading.Lock()

    def twin(self):
        return TwinTTS()

    def synth(self, text, speed=1.0):
        with TwinTTS.guard:
            TwinTTS.active += 1
            TwinTTS.peak = max(TwinTTS.peak, TwinTTS.active)
        try:
            time.sleep(0.01)
            return super().synth(text, speed)
        finally:
            with TwinTTS.guard:
                TwinTTS.active -= 1


def test_kokoro_on_cpu_gets_a_pool_and_matches_serial():
    from gapcaster.pipeline import make_writer
    from gapcaster.tts import TTSPool
    shots, slots = film()
    by_id = {sh["id"]: sh for sh in shots}
    TwinTTS.peak = 0
    s = Settings(concurrency=8, tts_workers=3)
    w, parallel = make_writer(FakeModel(), TwinTTS(), by_id, [], [], 0.0, s)
    assert parallel and isinstance(w.tts, TTSPool) and len(w.tts.members) == 3 and w.tts_lock is None
    items, repeats, _ = write_lines(w, slots, s, True)
    serial, rep_s, *_ = write(parallel=False)
    assert as_plain(items) == as_plain(serial) and repeats == rep_s
    assert 1 < TwinTTS.peak <= 3                               # several lines at once, never more than the pool
    assert w.tts.calls == sum(m.calls for m in w.tts.members) > 0


def test_kokoro_always_gets_a_pool_with_its_own_threads():
    """XPU: one pipeline on its own thread; CPU with one worker: the same; serial writing: nothing shared."""
    from gapcaster.pipeline import make_writer
    from gapcaster.tts import TTSPool
    shots, _ = film()
    by_id = {sh["id"]: sh for sh in shots}
    xpu = TwinTTS()
    xpu.device = "xpu"
    for tts, s, size in [(xpu, Settings(concurrency=8, tts_workers=4), 1),
                         (TwinTTS(), Settings(concurrency=8, tts_workers=1), 1),
                         (TwinTTS(), Settings(concurrency=8, tts_workers=3), 3)]:
        w, _ = make_writer(FakeModel(), tts, by_id, [], [], 0.0, s)
        assert isinstance(w.tts, TTSPool) and len(w.tts.members) == size and w.tts_lock is None
        w.tts.close()
    w, _ = make_writer(FakeModel(), TwinTTS(), by_id, [], [], 0.0, Settings(concurrency=1, tts_workers=4))
    assert not isinstance(w.tts, TTSPool)


def test_synthesis_runs_only_on_the_pools_own_threads():
    import threading as th
    from gapcaster.tts import TTSPool
    seen = set()

    class Where(TwinTTS):
        def twin(self):
            return Where()

        def synth(self, text, speed=1.0):
            seen.add(th.current_thread().name)
            return super().synth(text, speed)
    pool = TTSPool(Where(), 3)
    callers = [th.Thread(target=lambda: [pool.synth("Celia walks in") for _ in range(5)]) for _ in range(12)]
    for c in callers:
        c.start()
    for c in callers:
        c.join()
    pool.close()
    assert seen and seen <= {"tts-0", "tts-1", "tts-2"}
    assert pool.calls == 60


def test_a_pool_hands_back_the_synthesis_error():
    from gapcaster.tts import TTSPool

    class Broken(TwinTTS):
        def synth(self, text, speed=1.0):
            raise RuntimeError("no voice")
    pool = TTSPool(Broken(), 1)
    with pytest.raises(RuntimeError, match="no voice"):
        pool.synth("x")
    pool.close()


def test_writing_never_runs_more_chains_than_write_workers():
    shots, slots = film()
    by_id = {sh["id"]: sh for sh in shots}
    s = Settings(concurrency=32, write_workers=2)
    model = FakeModel(delay=0.02)
    w = Writer(model, FakeTTS(), by_id, [], [], 0.0, s, tts_lock=threading.Lock())
    write_lines(w, slots, s, True)
    assert model.peak <= 2


def test_model_only_baseline_places_every_line_as_written():
    shots, slots = film()
    by_id = {sh["id"]: sh for sh in shots}
    s = Settings(concurrency=8, fit=False)
    model = FakeModel()
    w = Writer(model, FakeTTS(), by_id, [], [], 0.0, s)
    items, repeats, info = write_lines(w, slots, s, parallel=False)
    texts = [r["text"] for r, _ in items]
    assert repeats == 0 and texts.count("Celia walks in") == 1           # no repeat filter
    long = next(r for r, a in items if r["text"].startswith("A long sentence"))
    assert long["status"] == "overflow" and long["duration"] > long["avail"] and len(long["attempts"]) == 1
    assert all(a is not None for _, a in items)                          # placed even when too long
    from gapcaster.pipeline import make_writer
    assert make_writer(FakeModel(), TwinTTS(), by_id, [], [], 0.0, s)[1] is False   # never parallel
