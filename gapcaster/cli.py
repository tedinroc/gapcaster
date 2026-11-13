import argparse
import json
import sys

from .config import ZH_NEEDS_KOKORO, Settings
from .zh import ZH_VOICES, is_zh


def build_parser():
    ap = argparse.ArgumentParser(prog="gapcaster", description="Draft an audio-description track that fits the silences between dialogue.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="process a video")
    r.add_argument("video")
    r.add_argument("--out", required=True)
    r.add_argument("--start", type=float, default=0.0)
    r.add_argument("--end", type=float, default=None)
    r.add_argument("--cast", help="YAML cast sheet: [{name, look}] (zh-TW: an optional name_zh per entry is the name said)")
    r.add_argument("--ref-srt", help="reference subtitles, used only for evaluation")
    r.add_argument("--lang", default="en", choices=["en", "zh-TW"],
                   help="narration language: en (English) or zh-TW (Traditional Chinese, Taiwan usage; "
                        "needs pip install -e '.[zh]' and the kokoro TTS runtime)")
    r.add_argument("--dialogue-lang", default="en",
                   help="language spoken in the film, for speech recognition: a Whisper code such as en, zh, ja, "
                        "or auto to detect it (default: en)")
    r.add_argument("--voice", default=None,
                   help=f"Kokoro voice (default: af_heart for en; {ZH_VOICES['female']} (female) for zh-TW, "
                        f"{ZH_VOICES['male']} is the male voice)")
    r.add_argument("--backend", default="mlx", choices=["mlx", "openai"])
    r.add_argument("--base-url", default="http://127.0.0.1:8000/v1",
                   help="model server; several, comma-separated (one per card), for Rush or a Station with fallback")
    r.add_argument("--route", default="spread", choices=["spread", "pin"],
                   help="with several servers: spread calls over all (Rush) or use the first and the others only "
                        "while it is broken or offline (a Station in a queue)")
    r.add_argument("--model", default="qwen", help="model name on the OpenAI-compatible server (vLLM --served-model-name)")
    r.add_argument("--concurrency", type=int, default=8, help="parallel requests to the server (shot facts, writing, verifier)")
    r.add_argument("--write-workers", type=int, default=16, help="at most this many runs of silences written at once")
    r.add_argument("--fit", default="on", choices=["on", "off"],
                   help="off: model-only baseline for comparison (each line placed as the model wrote it, not fitted, "
                        "no repeat/style/text gates)")
    r.add_argument("--serial-write", action="store_true",
                   help="write the lines one silence at a time, as before (default: independent runs of silences in parallel)")
    r.add_argument("--llm-restart-cmd", default="",
                   help="shell command that restarts the model server when it answers every request with '!!!…' "
                        "(e.g. 'docker restart gc-vllm-0'; it must work from where GapCaster runs). Without it, "
                        "GapCaster waits for a restart by scripts/vllm-watchdog.sh on the Docker host")
    r.add_argument("--llm-recover-timeout", type=float, default=600.0,
                   help="seconds to wait for a broken or unreachable model server to come back before stopping "
                        "the run (a server that stops answering is noticed after the 300 s request timeout)")
    r.add_argument("--asr", default="mlx", choices=["mlx", "openvino"], help="speech recognition runtime")
    r.add_argument("--asr-device", default="CPU", help="OpenVINO device for ASR: CPU or GPU")
    r.add_argument("--tts", default=None, choices=["mlx", "kokoro"],
                   help="TTS runtime: mlx-audio or PyTorch Kokoro (CPU / XPU) (default: mlx for en, kokoro for zh-TW, "
                        "the only runtime for Chinese)")
    r.add_argument("--tts-device", default="", choices=["", "cpu", "xpu"], help="Kokoro device (default: xpu when available)")
    r.add_argument("--tts-workers", type=int, default=1,
                   help="Kokoro on cpu: pipelines (sharing one model) synthesising at once while lines are written in parallel")
    r.add_argument("--tts-threads", type=int, default=0, help="Kokoro on cpu: PyTorch threads per pipeline (default: PyTorch's)")
    r.add_argument("--reuse", default=None, metavar="RUN_DIR",
                   help="Bilingual: take the clip, shots, keyframes, dialogue map and shot facts from another run of the "
                        "same film (its facts.json; waits for it) and only write, voice and mix, e.g. in another language")
    r.add_argument("--inject", type=int, default=0, help="run the injected-error test on N lines (English narration only)")
    v = sub.add_parser("review", help="build the review page for a run")
    v.add_argument("run_dir")
    v.add_argument("--pilot", action="store_true",
                   help="build the describer-trial page review_pilot.html (marks, session and per-line timers, "
                        "added/deleted lines, pilot_log.json download) instead of review.html")
    v.add_argument("--ui", default=None, choices=["zh-TW", "en"], help="trial page language (default zh-TW)")
    v.add_argument("--clip-id", default=None, help="trial clip id written into pilot_log.json (default: the source file name)")
    v.add_argument("--round", type=int, default=None, choices=[1, 2], help="trial round, prefilled on the page")
    v.add_argument("--window", default=None, help="trial: only the lines starting within START-END seconds, e.g. 0-41.5")
    v.add_argument("--subs", default=None, metavar="PATH.vtt",
                   help="trial: WebVTT subtitles timed from the clip's start; copied next to the page as clip.zh-TW.vtt "
                        "and added to its videos as a default Traditional Chinese subtitle track")
    q = sub.add_parser("queue", help="Studio: Stations (one per card) working through a queue of films",
                       epilog="Arguments after -- are added to every `gapcaster run`, e.g. -- --asr openvino --tts kokoro")
    q.add_argument("dir", help="queue folder: films wait in DIR/pending (see `gapcaster enqueue`)")
    q.add_argument("--station", action="append", required=True,
                   help="CARD|URL[|CPUS[|MEMS]] for each Station, e.g. 1|http://127.0.0.1:8001/v1|102-171,274-343|2,3")
    q.add_argument("--concurrency", type=int, default=16, help="model requests per Station (Rush: times the Stations)")
    q.add_argument("--no-rush", action="store_true", help="never spread the last film over every server")
    q.add_argument("--heartbeat", type=float, default=60.0, help="seconds between status files")
    e = sub.add_parser("enqueue", help="add a film to a queue folder",
                       epilog="Arguments after -- are added to this film's `gapcaster run`, e.g. -- --cast cast.yaml")
    e.add_argument("dir")
    e.add_argument("video")
    e.add_argument("--out", required=True)
    e.add_argument("--name", default=None, help="job name (default: the --out folder name)")
    e.add_argument("--bilingual", action="store_true",
                   help="two jobs: English into OUT/en and Traditional Chinese into OUT/zh-TW, the second reusing the "
                        "first's reading of the film (two idle Stations write both languages at once)")
    p = sub.add_parser("prepare", help="download every model a run needs, once (later runs need no network)")
    p.add_argument("--lang", default="en", choices=["en", "zh-TW"], help="also fetch the Chinese voice for zh-TW")
    p.add_argument("--voice", action="append", default=[], help="extra Kokoro voices to fetch")
    p.add_argument("--ov-whisper", default=None, help="OpenVINO Whisper repo id or folder (default: the run default)")
    x = sub.add_parser("export", help="re-mix a run from the describer's approved.json")
    x.add_argument("run_dir")
    x.add_argument("--approved", required=True)
    x.add_argument("--tts", default=None, choices=["mlx", "kokoro"], help="TTS runtime for edited lines (default: the run's own)")
    return ap


def run_settings(a, ap=None) -> Settings:
    """Settings for `gapcaster run`. Combinations that cannot work stop here, before anything loads."""
    def fail(msg):
        if ap is not None:
            ap.error(msg)
        raise ValueError(msg)
    zh = is_zh(a.lang)
    tts = a.tts or ("kokoro" if zh else "mlx")
    if zh and tts != "kokoro":
        fail(ZH_NEEDS_KOKORO)
    if zh and a.voice and not a.voice.startswith(("zf_", "zm_")):
        fail(f"--voice {a.voice} is not a Chinese voice: use {ZH_VOICES['female']} (female), "
             f"{ZH_VOICES['male']} (male) or another zf_/zm_ voice of Kokoro-82M-v1.1-zh")
    if zh and a.inject:
        fail("--inject builds English corruptions: run the injected-error test with --lang en")
    voice = {"tts_voice": a.voice} if a.voice else {}     # default: Settings picks the language's voice
    return Settings(lang=a.lang, dialogue_lang=a.dialogue_lang, llm_backend=a.backend, llm_base_url=a.base_url,
                    llm_model_name=a.model, concurrency=a.concurrency, write_parallel=not a.serial_write,
                    write_workers=a.write_workers, llm_route=a.route, fit=a.fit == "on",
                    asr_backend=a.asr, asr_device=a.asr_device, tts_backend=tts, tts_device=a.tts_device,
                    tts_workers=a.tts_workers, tts_threads=a.tts_threads,
                    llm_restart_cmd=a.llm_restart_cmd, llm_recover_timeout=a.llm_recover_timeout, **voice)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    run_args = []
    if argv[:1] in (["queue"], ["enqueue"]) and "--" in argv:     # the rest goes to `gapcaster run`
        i = argv.index("--")
        argv, run_args = argv[:i], argv[i + 1:]
    ap = build_parser()
    a = ap.parse_args(argv)
    a.run_args = run_args
    from .privacy import decline_telemetry
    decline_telemetry(log=lambda m: print(m, file=sys.stderr))   # before anything imports openvino
    if a.cmd == "run":
        s = run_settings(a, ap)
        from .pipeline import run
        from .llm import LLMServerError
        from .review import build
        try:
            doc = run(a.video, a.out, a.start, a.end, a.cast, a.ref_srt, s, inject=a.inject, reuse=a.reuse)
        except Exception as e:
            if getattr(e, "draft_written", False):   # it failed in the optional injected-error test
                build(a.out)
            if isinstance(e, LLMServerError):
                sys.exit(f"gapcaster: {e}")
            raise
        build(a.out)
        from .certificate import build as certify
        certify(a.out)
        print(json.dumps({k: v for k, v in doc["metrics"].items() if k != "injected_error_test"}, indent=1))
    elif a.cmd == "prepare":
        from .prepare import prepare
        print(json.dumps(prepare(a.lang, a.voice, a.ov_whisper), indent=1, default=str))
    elif a.cmd in ("queue", "enqueue"):
        from .studio import Queue, Station, enqueue
        extra = a.run_args
        if a.cmd == "enqueue" and a.bilingual:
            from pathlib import Path
            name = a.name or Path(a.out).name
            en, zh_out = str(Path(a.out) / "en"), str(Path(a.out) / "zh-TW")
            zh_args = [x for i, x in enumerate(extra) if x != "--inject" and (i == 0 or extra[i - 1] != "--inject")]
            print(enqueue(a.dir, a.video, en, extra + ["--lang", "en"], f"{name}.1-en"))
            print(enqueue(a.dir, a.video, zh_out, zh_args + ["--lang", "zh-TW", "--reuse", en], f"{name}.2-zh-TW"))
        elif a.cmd == "enqueue":
            print(enqueue(a.dir, a.video, a.out, extra, a.name))
        else:
            q = Queue(a.dir, [Station.parse(x) for x in a.station], concurrency=a.concurrency, rush=not a.no_rush,
                      extra=extra, heartbeat=a.heartbeat)
            print(json.dumps({k: v for k, v in q.run().items() if k != "films"}, indent=1))
    elif a.cmd == "export":
        from .approve import apply
        print(json.dumps(apply(a.run_dir, a.approved, tts_backend=a.tts), indent=1))
    else:
        from .review import build
        try:
            print(build(a.run_dir, pilot=a.pilot, ui=a.ui, clip_id=a.clip_id, round_no=a.round, window=a.window,
                        subs=a.subs))
        except ValueError as e:
            sys.exit(f"gapcaster: {e}")


if __name__ == "__main__":
    main()
