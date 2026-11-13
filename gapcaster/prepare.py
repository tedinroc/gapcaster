"""Fetch every model and data file a run needs, once, so later runs need no network at all.

`gapcaster prepare` downloads the Kokoro voices and weights (English, and Traditional Chinese with
--lang zh-TW), the OpenVINO Whisper model (unless it is already a local folder) and spaCy's small English
model, which Kokoro's English phonemizer (misaki) would otherwise download from GitHub on its first run.
A run checks for the spaCy model before it loads Kokoro and stops with a clear message if it is missing
(see spacy_ready), instead of reaching for the network halfway through a film. It also switches off the usage
telemetry of OpenVINO and the Hugging Face Hub for this user (privacy.py), as every command does.
"""
SPACY_MODEL = "en_core_web_sm"


def spacy_ready() -> bool:
    try:
        import spacy
    except ImportError:
        return True             # no spaCy, no misaki English G2P: nothing to download
    return spacy.util.is_package(SPACY_MODEL)


def require_spacy():
    if not spacy_ready():
        raise RuntimeError(f"spaCy model {SPACY_MODEL} is not installed; Kokoro's English phonemizer would try to "
                           f"download it from GitHub mid-run. Run `gapcaster prepare` once (it needs the network).")


def prepare(lang: str = "en", voices=(), ov_whisper: str | None = None, log=print) -> dict:
    from kokoro import KModel

    from .config import Settings
    from .hub import local
    from .privacy import decline_telemetry
    from .zh import ZH_REPO, ZH_VOICES, is_zh
    done = {"telemetry": decline_telemetry(log=log)}
    repos = [("hexgrad/Kokoro-82M", ["af_heart", *[v for v in voices if not v.startswith(("zf_", "zm_"))]])]
    if is_zh(lang):
        repos.append((ZH_REPO, [ZH_VOICES["female"], ZH_VOICES["male"], *[v for v in voices if v.startswith(("zf_", "zm_"))]]))
    for repo, vs in repos:
        files = ["config.json", KModel.MODEL_NAMES[repo]] + [f"voices/{v}.pt" for v in dict.fromkeys(vs)]
        for f in files:
            local(repo, f, log=log)
        done[repo] = files
    if not spacy_ready():
        import spacy.cli
        log(f"downloading spaCy model {SPACY_MODEL}")
        spacy.cli.download(SPACY_MODEL)
    done["spacy"] = SPACY_MODEL
    whisper = ov_whisper or Settings().asr_ov_model
    try:
        done["whisper"] = local(whisper, log=log)
    except Exception as e:  # noqa: BLE001 - OpenVINO Whisper is optional (Mac runs use mlx-whisper)
        log(f"OpenVINO Whisper {whisper} not fetched: {e}")
    return done
