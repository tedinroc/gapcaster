"""Text-to-speech with real duration measurement. Kokoro-82M (Apache-2.0) through one of two runtimes:
- "mlx": mlx-audio on Apple Silicon (Stage I laptop)
- "kokoro": the reference PyTorch package, on CPU or an Intel GPU via PyTorch XPU (Stage II)

Traditional Chinese (lang zh-TW) uses Kokoro-82M-v1.1-zh (Apache-2.0) through the "kokoro" runtime only,
with misaki's Chinese G2P (version 1.1: jieba, pypinyin, cn2an), which never calls espeak-ng.
"""
import numpy as np

from .hub import local
from .zh import ZH_REPO, ZH_VOICES, is_zh

EN_REPO = "hexgrad/Kokoro-82M"


class TTS:
    def __init__(self, model: str, voice: str, lang: str = "en", backend: str = "mlx", device: str | None = None,
                 threads: int = 0):
        self.voice, self.backend = voice, backend
        self.zh = is_zh(lang)
        self.lang_code = "z" if self.zh else "a"
        if self.zh:
            from .config import ZH_NEEDS_KOKORO
            if backend != "kokoro":
                raise ValueError(ZH_NEEDS_KOKORO)
            if not str(voice).startswith(("zf_", "zm_")):
                raise ValueError(f"{voice!r} is not a Chinese voice of {ZH_REPO}: use {ZH_VOICES['female']} (female, "
                                 f"default), {ZH_VOICES['male']} (male) or another zf_/zm_ voice")
        if backend == "kokoro":
            import torch
            from kokoro import KModel

            from .prepare import require_spacy
            require_spacy()     # misaki's English G2P would download it mid-run (Chinese lines use it for Latin words too)
            device = device or ("xpu" if hasattr(torch, "xpu") and torch.xpu.is_available() else "cpu")
            if device == "cpu" and threads:
                torch.set_num_threads(threads)   # per pipeline; process-wide setting, applies to the twins too
            # weights, config and voice come from the local cache (hub.local): no update check on the Hub
            repo = ZH_REPO if self.zh else EN_REPO
            self.device, self.repo = device, repo
            kmodel = KModel(repo_id=repo, config=local(repo, "config.json"),
                            model=local(repo, KModel.MODEL_NAMES[repo])).to(device).eval()
            self.pipe = self._pipeline(kmodel)
            self.voice = local(repo, f"voices/{voice}.pt")
            self.sr = 24000
        else:
            from mlx_audio.tts.utils import load_model
            # the repo id, not a cache path: mlx-audio takes the model type from the repo name and
            # caches only some files of the repo (so hub.local would not see a complete snapshot)
            self.model = load_model(model)
            self.sr = self.model.sample_rate
        self.calls = 0
        self.audio_seconds = 0.0
        self.synth(self._warm_text())  # warm the phonemizer so timings below are steady-state

    def _warm_text(self):
        return "準備完成。" if self.zh else "Ready."

    def _pipeline(self, kmodel):
        """A KPipeline on an already loaded model. Chinese: misaki's ZHG2P version 1.1 (chosen by
        KPipeline from the v1.1-zh repo id) with an English callable for Latin words in a line;
        KPipeline only builds the espeak-ng fallback for English pipelines (lang a/b)."""
        from kokoro import KPipeline
        if not self.zh:
            return KPipeline(lang_code=self.lang_code, repo_id=self.repo, model=kmodel)
        from .zh import english_phonemes
        return KPipeline(lang_code="z", repo_id=self.repo, model=kmodel, en_callable=english_phonemes())

    def _generate(self, text, speed):
        if self.backend == "kokoro":
            if self.zh:
                from .zh import rush_speed, to_g2p
                # Simplified characters only for the G2P (see zh.to_g2p); the text itself stays Traditional
                text, speed = to_g2p(text), rush_speed(speed)
            return [np.asarray(r.audio, dtype=np.float32) for r in self.pipe(text, voice=self.voice, speed=speed)]
        return [np.array(r.audio, dtype=np.float32) for r in
                self.model.generate(text=text, voice=self.voice, speed=speed, lang_code=self.lang_code)]

    def synth(self, text: str, speed: float = 1.0):
        chunks = self._generate(text, speed)
        audio = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
        audio = trim(audio, self.sr)
        self.calls += 1
        self.audio_seconds += len(audio) / self.sr
        return audio, len(audio) / self.sr

    def twin(self):
        """Another Kokoro pipeline on the same model weights (shared, read-only) with its own phonemizer,
        so two threads can synthesise at once. CPU only: one XPU model is driven by one thread at a time."""
        assert self.backend == "kokoro" and self.device == "cpu", "twins are for the PyTorch CPU runtime"
        t = object.__new__(TTS)
        t.backend, t.lang_code, t.voice, t.device, t.repo, t.sr = self.backend, self.lang_code, self.voice, self.device, self.repo, self.sr
        t.zh = self.zh
        t.pipe = t._pipeline(self.pipe.model)
        t.calls, t.audio_seconds = 0, 0.0
        t._generate(t._warm_text(), 1.0)   # warm its phonemizer (not counted)
        return t


class TTSPool:
    """TTS pipelines behind one synth(), each driven by its own thread for its whole life. PyTorch's CPU
    thread team belongs to the calling thread, so calling one pipeline from many writer threads builds
    many teams that spin and compete (measured on the B70: one CPU pipeline behind a lock, called from 16
    writer threads, took 184 s for a film's lines; 32 writer threads also slowed the pool). Callers queue
    their text; the pool's own threads synthesise it. Counters are the sum over the pipelines."""

    def __init__(self, tts: TTS, size: int = 1):
        import queue
        import threading
        self.members = [tts] + [tts.twin() for _ in range(size - 1)]
        self.jobs = queue.Queue()
        self.sr, self.backend = tts.sr, tts.backend
        self.threads = [threading.Thread(target=self._serve, args=(m,), daemon=True, name=f"tts-{i}")
                        for i, m in enumerate(self.members)]
        for t in self.threads:
            t.start()

    def _serve(self, member):
        while True:
            item = self.jobs.get()
            if item is None:
                return
            fut, text, speed = item
            if not fut.set_running_or_notify_cancel():
                continue
            try:
                fut.set_result(member.synth(text, speed))
            except BaseException as e:  # noqa: BLE001 - handed back to the caller
                fut.set_exception(e)

    def synth(self, text: str, speed: float = 1.0):
        from concurrent.futures import Future
        fut = Future()
        self.jobs.put((fut, text, speed))
        return fut.result()

    def close(self):
        for _ in self.threads:
            self.jobs.put(None)

    @property
    def calls(self):
        return sum(m.calls for m in self.members)

    @property
    def audio_seconds(self):
        return sum(m.audio_seconds for m in self.members)


def trim(a, sr, thresh: float = 0.01):
    """Cut leading/trailing near-silence so the measured duration is the spoken duration."""
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        return a
    pad = int(0.03 * sr)
    return a[max(0, idx[0] - pad): min(len(a), idx[-1] + pad)]
