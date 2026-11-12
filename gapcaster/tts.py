"""Text-to-speech with real duration measurement. Kokoro-82M (Apache-2.0) through one of two runtimes:
- "mlx": mlx-audio on Apple Silicon (Stage I laptop)
- "kokoro": the reference PyTorch package, on CPU or an Intel GPU via PyTorch XPU (Stage II)
"""
import numpy as np

from .hub import local


class TTS:
    def __init__(self, model: str, voice: str, lang: str = "en", backend: str = "mlx", device: str | None = None,
                 threads: int = 0):
        self.voice, self.backend = voice, backend
        self.lang_code = {"en": "a", "zh": "z"}.get(lang, "a")
        if backend == "kokoro":
            import torch
            from kokoro import KModel, KPipeline
            device = device or ("xpu" if hasattr(torch, "xpu") and torch.xpu.is_available() else "cpu")
            if device == "cpu" and threads:
                torch.set_num_threads(threads)   # per pipeline; process-wide setting, applies to the twins too
            # weights, config and voice come from the local cache (hub.local): no update check on the Hub
            repo = "hexgrad/Kokoro-82M"
            kmodel = KModel(repo_id=repo, config=local(repo, "config.json"),
                            model=local(repo, KModel.MODEL_NAMES[repo])).to(device).eval()
            self.pipe = KPipeline(lang_code=self.lang_code, repo_id=repo, model=kmodel)
            self.voice = local(repo, f"voices/{voice}.pt")
            self.device, self.repo = device, repo
            self.sr = 24000
        else:
            from mlx_audio.tts.utils import load_model
            # the repo id, not a cache path: mlx-audio takes the model type from the repo name and
            # caches only some files of the repo (so hub.local would not see a complete snapshot)
            self.model = load_model(model)
            self.sr = self.model.sample_rate
        self.calls = 0
        self.audio_seconds = 0.0
        self.synth("Ready.")  # warm the phonemizer so timings below are steady-state

    def _generate(self, text, speed):
        if self.backend == "kokoro":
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
        from kokoro import KPipeline
        t = object.__new__(TTS)
        t.backend, t.lang_code, t.voice, t.device, t.repo, t.sr = self.backend, self.lang_code, self.voice, self.device, self.repo, self.sr
        t.pipe = KPipeline(lang_code=self.lang_code, repo_id=self.repo, model=self.pipe.model)
        t.calls, t.audio_seconds = 0, 0.0
        t._generate("Ready.", 1.0)   # warm its phonemizer (not counted)
        return t


class TTSPool:
    """Several TTS instances behind one synth(): each call takes a free one. Counters are the sum."""

    def __init__(self, tts: TTS, size: int):
        import queue
        self.members = [tts] + [tts.twin() for _ in range(size - 1)]
        self.free = queue.Queue()
        for m in self.members:
            self.free.put(m)
        self.sr, self.backend = tts.sr, tts.backend

    def synth(self, text: str, speed: float = 1.0):
        t = self.free.get()
        try:
            return t.synth(text, speed)
        finally:
            self.free.put(t)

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
