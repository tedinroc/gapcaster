import os
from dataclasses import dataclass, field


@dataclass
class Settings:
    lang: str = "en"                # narration language: "en" or "zh-TW" (Traditional Chinese, Taiwan usage)
    dialogue_lang: str = "en"       # language spoken in the film, for speech recognition ("auto" detects)
    # Gap map
    merge_pause: float = 0.6        # pauses shorter than this stay inside a dialogue span
    lead: float = 0.25              # silence kept after dialogue ends
    tail: float = 0.30              # silence kept before dialogue resumes
    min_slot: float = 1.1           # shortest window worth narrating
    breath: float = 0.8             # minimum quiet between two AD lines
    max_slot: float = 7.0           # long silences are split at shot boundaries
    # Writing budget
    words_per_sec: float = 2.6      # first-guess speaking rate for the budget
    chars_per_sec: float = 4.0      # zh-TW: characters per second, an ASSUMPTION (docs/eval-protocol.md 2.9), clamped to 4..40
    # Fit loop
    speeds: tuple = (1.0, 1.08, 1.15)
    max_rewrites: int = 3
    # Models
    whisper_model: str = "mlx-community/whisper-large-v3-turbo"
    # Hugging Face repo id or a local folder (set GAPCASTER_VLM to use a copy already on disk)
    vlm_model: str = os.environ.get("GAPCASTER_VLM", "lmstudio-community/Qwen3.8-27B-MLX-8bit")
    tts_model: str = "mlx-community/Kokoro-82M-bf16"
    tts_voice: str = "af_heart"
    llm_backend: str = "mlx"        # "mlx" (in-process, Mac) or "openai" (any OpenAI-compatible server, e.g. vLLM on Arc Pro B70)
    llm_base_url: str = "http://127.0.0.1:8000/v1"
    llm_model_name: str = "qwen"             # must match vLLM --served-model-name
    concurrency: int = 8                     # parallel requests to an OpenAI-compatible server
    write_parallel: bool = True              # write independent runs of silences at the same time (pipeline.chains)
    write_workers: int = 16                  # at most this many runs written at once (more slowed writing on the B70)
    fit: bool = True                         # False: model-only baseline (each line placed as written, not fitted)
    llm_route: str = "spread"                # several --base-url servers: "spread" (Rush) or "pin" (the first; others as fallback)
    llm_restart_cmd: str = ""                # shell command that restarts the server when it answers '!!!…' (see llm.degenerate)
    llm_recover_timeout: float = 600.0       # seconds to wait for a broken or unreachable server to come back
    asr_backend: str = "mlx"                 # "mlx" (mlx-whisper) or "openvino" (OpenVINO GenAI WhisperPipeline)
    asr_ov_model: str = os.environ.get("GAPCASTER_OV_WHISPER", "OpenVINO/whisper-large-v3-turbo-int8-ov")
    asr_device: str = "CPU"                  # OpenVINO device: CPU or GPU (Arc)
    tts_backend: str = "mlx"                 # "mlx" (mlx-audio) or "kokoro" (PyTorch, CPU or Intel XPU)
    tts_device: str = ""                     # kokoro: "" picks xpu when available, else cpu; or "cpu" / "xpu"
    tts_workers: int = 1                     # kokoro on cpu with parallel writing: pipelines synthesising at once
    tts_threads: int = 0                     # kokoro on cpu: PyTorch threads per pipeline (0 = PyTorch default)
    extra: dict = field(default_factory=dict)

    def __post_init__(self):
        from .zh import DEFAULT_VOICE, is_zh
        # zh-TW speaks with Kokoro-82M-v1.1-zh: the English default voice becomes its default Chinese voice
        if is_zh(self.lang) and self.tts_voice == "af_heart":
            self.tts_voice = DEFAULT_VOICE


ZH_NEEDS_KOKORO = ("Traditional Chinese narration (--lang zh-TW) needs the PyTorch Kokoro runtime (--tts kokoro): "
                   "mlx-audio does not run Kokoro-82M-v1.1-zh")


def check(s: Settings):
    """Settings that cannot work together; raised before any model is loaded."""
    from .zh import is_zh
    if is_zh(s.lang) and s.tts_backend != "kokoro":
        raise ValueError(ZH_NEEDS_KOKORO)
    if s.lang != "en" and not is_zh(s.lang):
        raise ValueError(f"unknown narration language {s.lang!r}: use en or zh-TW")
