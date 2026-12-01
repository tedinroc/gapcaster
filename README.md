# GapCaster

**Offline audio description that fits the silences.**

GapCaster drafts an audio-description (AD) track for a finished video. It finds the silences between lines of dialogue, writes narration sized for each one, speaks it, measures it, and speeds it up slightly or rewrites it until it fits. Every line comes with the evidence behind it, and a human describer approves the result. Everything runs locally on open models.

**Finalist — ASUS UGen AI League 2026** · Creator AI · Battlefield Thunderstorm · Global Online track.

![GapCaster review page: narration timing, evidence and human approval](docs/review_top.png)

The Stage I prototype ran on a laptop; Stage II runs on the organizer-provided **ASUS UGen Intel Arc Pro B70 (32 GB)** host, which has two cards. Built by Ted Chen with AI coding assistance (Claude, Anthropic).

## For judges

GapCaster drafts an audio-description track for a finished film on local, open models: it maps the silences between lines of dialogue, writes a line for each, voices it, measures it and speeds it up or rewrites it until it fits, checks it against the shots on screen, and gives the draft to a human describer to approve.

- **One Arc Pro B70, full *Tears of Steel*** (734.2 s = 12.24 content minutes; the development film, so in-sample): three runs on 13 Nov (Taipei time) with no model server on card 1, one of the conditions our [evaluation protocol](docs/eval-protocol.md) sets for the one-card promise of the Stage I proposal (page 11). **16.9–17.8 s of processing per content minute, median 17.7** (promise ≤ 60 s; per job with the model server resident: the server's 65–69 s start-up and the planted-error test are not counted, loading Whisper and Kokoro is) · **card memory peaks of 24,890, 25,644 and 25,644 MiB** in those same three runs (read afterwards from the round's memory log) (25,644 MiB = 26.9 GB; promise ≤ 30 GB) · **narration over the official subtitles 1.67–3.48 s = 0.14–0.28 s per content minute** (promise ≤ 0.25 s, which is 3.06 s for this film): **one of the three runs (3.48 s) missed the promise**, and so did two of the three runs written serially in the same round, so **3 of the 6 one-card runs were over** · every placed line fit its silence.
- Setup of those runs (round 15 in the [B70 results](docs/RESULTS-B70.md)): vLLM v0.33.0 serving Qwen3.8-27B INT4 on card 0, Whisper INT8 on the same card, Kokoro on the Xeon (4 pipelines × 8 threads, each driven by a fixed thread); 32 requests at once for shot facts and verification, at most 16 runs of silences written at once; the job was confined to card 0 with `ZE_AFFINITY_MASK` (checked in round 7 and not repeated for these runs) and ran on that card's CPU socket, and card 1 stayed at 44 MiB. Three runs, not yet the five-run medians our protocol asks for headline numbers. The build was not a commit; its code equals commit 29030f3 apart from comments and one later fix in `media.py` that selects the same streams for this film. Writing is sampled, so the subtitle overlap changes from run to run; we report the range and do not tune anything on this film to lower it. The same build writing serially took 20.5–20.9 s per content minute. In rounds 16 and 17, on commits and in a fresh container per film (as the tag runs are; the tag also keeps the GPU compiler cache, as round 17's warm runs did), five one-card Station runs on the host network took 17.6–19.6 s per content minute (the two offline films, 18.5 and 18.6 s, fall inside that range; the 19.6 s run overlapped a download of a held-out file on the same host, whose effect was not measured); part of the difference is the GPU compiler cache that a fresh container starts without, and the rest is not explained yet. Parallel writing stays the default because every condition of [section 7.3](docs/eval-protocol.md#73-adoption-conditions) holds: in all six runs every placed line fit and the overlap with detected dialogue was 0.0 s; parallel writing dropped 3, 4 and 3 repeats against 4, 4 and 3; and no parallel run's catch rate fell below the range of the serial runs. That last condition was reworded after this round was seen, because its first wording would have rejected parallel writing for catching more planted errors; section 7.3 gives the old and new wording.
- **End to end, one card:** from starting the model server to the finished film, **287 s** (server 65 s, film 218.5 s, and about 3.5 s outside both: starting the server container, the health-check poll, starting the job and writing its outputs; one run, no planted-error test).
- **Model-only baseline, one card** (`--fit off`, one run): the model's lines placed as written overran their silences 6 times (1.45 s in all) and overlapped detected dialogue by 0.23 s. GapCaster's two Station runs in the same round: 0 overruns and 0.0 s. The baseline also overlapped the subtitles by 3.18 s, which lies inside GapCaster's own range in round 15 (1.67–3.48 s), so we do not claim GapCaster does better on subtitle overlap.
- **Two cards**, as two Stations (one per card and CPU socket; the cards have no bridge). Every line below uses both cards:
  - Two full films at once, one per Station: both done in **265 s** wall clock (round 10).
  - One film with its calls spread over both servers (Rush): **13.1 and 13.6 s** per content minute, **1.36–1.41 times** as fast as one Station at 16 requests at once in the same round (1.31–1.36 times one at 32; round 14).
  - A queue of 4 full films with card 1's model server stopped 120 s in: **4 finished, 0 failed**, 6.02 content minutes per wall-clock minute including the interruption; 17 calls moved to card 0's server (round 14).
  - Bilingual, English and Traditional Chinese from one reading of the film: both done in **248 and 253 s** (round 16, two runs). **R = 1.46** against an English-only Rush of the same commit and flags (168 and 176 s; 1.45–1.48 depending on which clock is used). That is above the 1.15 our protocol sets for saying "about the time of one language", so we do not say it. (Round 15's R ≈ 1.29 used an English-only Rush from another build whose time included the planted-error test.)
  - One model split across both cards (TP=2): 278 s for two films (round 11), in a different session and build from the 265 s above.
- **Offline:** with a prepared app image (spaCy's English model and the Chinese phonemizer packages built in) and the models in a local folder, a full film finished on an internal Docker network with no route out, and 3 of 3 outside requests from the job container failed. The first attempt, without that image, failed after 62 s: Kokoro's English phonemizer tried to download a spaCy model mid-run. `gapcaster prepare` now fetches it beforehand, and a run checks for it before loading Kokoro. **The packet capture caught a leak we had missed** (round 16): the GapCaster container looked up `www.google-analytics.com` 8 times, because `import openvino` sends a usage event unless the user has opted out. No packet to a non-local destination was captured (DNS forwarded by Docker's daemon from the host's namespace would not appear in these captures), but on a networked machine the lookups would have gone out. GapCaster now declines OpenVINO's usage telemetry before it imports OpenVINO, the way OpenVINO documents, and switches off Hugging Face Hub telemetry. **With that fix (round 17): 0 packets to non-local destinations and 0 external DNS queries** from the GapCaster and vLLM containers during a full film, captured on the network bridge and inside both containers' network namespaces (one exploratory run).
- **Energy** (round 16, the first measurement; both cards and both CPU packages, not the whole machine): one Station on card 0 used **2.41 and 2.58 Wh per content minute** (the 2.58 run overlapped a download of a held-out file on the same host) (0.83 and 0.88 net of the idle draw with the model loaded); card 0 alone 0.92 and 0.98 Wh. Rush on two cards: 2.12 and 2.21 Wh per content minute. Idle with nothing loaded: 228 W.
- **Reliability:** vLLM on Intel XPU can silently start answering every request with `!!!…` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)). On vLLM v0.26 it hit 7 of 8 full films. In the 2 films where GapCaster's content canary and [`scripts/vllm-watchdog.sh`](scripts/vllm-watchdog.sh) were tested against it, they recovered all 3 whole-server failures (one film broke twice), and both films finished with all 80 planted-error verdicts. That test used an earlier revision of the canary and watchdog; the current revision and the `--llm-restart-cmd` restart path are covered by unit tests only. On v0.33.0: 0 of 5 films.
- **Not measured yet:** the Elephants Dream held-out runs and the Sintel run; the 24-hour two-Station run; decoding on the cards' media engines; the trials with describers and with blind and low-vision listeners; five-run medians; and the current canary revision and the `--llm-restart-cmd` path on a breaking server.
- **More:** [B70 results](docs/RESULTS-B70.md) · [architecture](docs/ARCHITECTURE.md) · [evaluation protocol](docs/eval-protocol.md) · [held-out protocol](docs/heldout-protocol.md) · [reproduce on a B70](#reproduce-on-a-b70) · [Stage II details](#stage-ii-the-arc-pro-b70-host).

## Results (Stage I, laptop prototype)

Measured on an Apple M5 Max laptop for the Stage I submission; the B70 measurements are in [For judges](#for-judges), [Stage II](#stage-ii-the-arc-pro-b70-host) and [`docs/RESULTS-B70.md`](docs/RESULTS-B70.md). Demo content: *Tears of Steel* (Blender Foundation, CC BY 3.0). This film was also the development film: the prompts, filters and thresholds were tuned on it, so every number below is in-sample, and so are the B70 numbers; a held-out film is a Stage II measurement that has not been run yet. The numbers below were produced by the code at tag [`stage1-results`](https://github.com/tedinroc/gapcaster/tree/stage1-results); later commits fix issues found in an audit (see Known limitations) and have not been re-measured on the laptop (the B70 runs use them).

| Tears of Steel | 0:00–2:20 | Full film |
|---|---:|---:|
| Programme analysed | 140 s | 734 s |
| Shots · dialogue spans · usable silences | 25 · 9 · 9 | 130 · 63 · 44 |
| **Lines that fit their silence⁴** | **17/17** | **70/71** |
| …first draft · speed ladder · length rewrite · style rewrite | 15 · 2 · 0 · 0 | 60 · 2 · 5 · 3 |
| **Narration over official subtitle cues¹** | **0.4 s** | **5.8 s** |
| Narration over detected speech (internal check) | 0.0 s | 0.0 s |
| **AI-assisted frame check: accurate · minor · wrong²** | **13 · 4 · 0** | — |
| Verifier: obvious planted errors flagged³ | 17/17 | 40/40 |
| Verifier: in-film word/character swaps flagged³ | 15/17 | 34/40 |
| Verifier flags on unmodified lines⁵ | 1/17 | 5/40 |
| Processing per content minute | 125 s | 137 s |
| Peak model memory | 33 GB | 34 GB |

¹ The film's official subtitles are an independent reference. Cues are rounded to whole or half seconds and stay on screen after a line ends, so part of the overlap sits at cue tails; in the full film about 1.4 s falls in cues where neither detector heard speech (short shouts under loud music), and one shout of about 0.8 s was only partly detected.
² Each excerpt line was compared with the frame at its midpoint by the AI assistant, one frame per line: [`eval/spotcheck_tears_of_steel_0-140.csv`](eval/spotcheck_tears_of_steel_0-140.csv). Human describer review is part of Stage II and has not taken place yet.
³ Obvious: an absurd detail appended to a finished line, or a character swapped. In-film: a noun, verb or character borrowed from another shot of the same film, or the line written for a neighbouring silence. The substitutes never appear in the shot facts, so these are still easier than real perception errors. The verifier checks each line against the facts of the shots on screen while it plays; perception errors already in those facts are left to the cast sheet and the human reviewer. The full-film rows cover the first 40 placed lines.
⁴ Every spoken line fits its silence. The one unplaced line in the full film read an on-screen quote containing "we", and the first-person rule wrongly held it back (a false positive since fixed: on-screen text read verbatim is now exempt).
⁵ The verifier's own flags on lines nobody corrupted. They are not all false alarms: the excerpt's single flag (AD015) is a real minor error in the frame check.

Sample outputs from the 140-second run are in [`samples/tears-of-steel-0-140`](samples/tears-of-steel-0-140): the description script ([`ad_script.txt`](samples/tears-of-steel-0-140/ad_script.txt)), a WebVTT `kind="descriptions"` track, SRT, the full JSON script with provenance, the review page ([`review.html`](samples/tears-of-steel-0-140/review.html), full screenshot [`docs/review.png`](docs/review.png)) and the mixed clip. The full film's script is in [`samples/tears-of-steel-full`](samples/tears-of-steel-full).

## How it works

```mermaid
flowchart LR
  V[Finished video] --> S[Shot detection<br/>PySceneDetect]
  V --> A[Whisper large-v3-turbo<br/>word timestamps]
  V --> D[Silero VAD]
  A --> G[Dialogue map<br/>and usable silences]
  D --> G
  S --> F[Vision-language model<br/>shot facts as JSON]
  C[Cast sheet<br/>from the describer] --> F
  G --> W[Writer<br/>narration per silence]
  F --> W
  W --> L{Gap-fit loop<br/>speak, measure, rewrite}
  L --> Q[Style gate<br/>and verifier]
  Q --> M[Mixer<br/>soundtrack ducked under the voice]
  M --> O[AD track, WebVTT, SRT,<br/>JSON script, review page]
  O --> H[Describer approves]
```

1. **Map the silences.** Two independent detectors: Whisper word timestamps (low-confidence shouts are kept; only known Whisper artefacts such as repetition loops are dropped) and Silero VAD. A moment counts as dialogue if either hears speech; pauses under 0.6 s stay inside a span. A silence is usable from 0.25 s after a line ends to 0.30 s before the next starts. Long silences are split at shot cuts, and a silence can stay empty when nothing new is on screen, as AD guidelines advise.
2. **Read every shot.** A vision-language model returns JSON facts for each shot: who, where, action, on-screen text, the key visual fact and a confidence score. A short cast sheet written by the describer keeps names consistent; each entry can carry a `named_from` time, and before it the person is described by look.
3. **Write to budget.** Narration for each window, with a word budget of ⌊window × 2.6 words/s⌋ (3 to 18 words). Unread story text (title cards, headlines), including text from the shot that just cut away, is queued for the writer, and a draft that ignores it gets one forced rewrite. A pattern list keeps studio cards, credits and web addresses out of the narration.
4. **Gap-fit loop.** Kokoro TTS speaks the line and the trimmed audio gives its real duration. If it overflows, the line is tried at 1.08× and 1.15× speed, then the writer is told the exact overflow and asked for a shorter line (up to three rounds).
5. **Style gate.** Deterministic rules from professional AD practice block camera language ("we see"), speculation ("seems", "maybe") and first person, and flag inner-state words, evaluative words and similes. On-screen text read verbatim is exempt. Lines that repeat the last two are dropped.
6. **Verify, review, mix.** A verifier checks each line against the facts of the shots on screen while it plays and flags unsupported claims (no verdict is also flagged). ffmpeg mixes the narration in, with the soundtrack ducked under the voice. On the review page the describer approves, edits or rejects each line; `gapcaster export <run_dir> --approved approved.json` re-mixes only approved lines and re-times edited ones.

A real case from the 140-second run (`AD008`, silence of 2.75 s, budget 7 words): *A headline: Roboticist creates killer robots.* is 2.78 s at normal speed, so it is tried at 1.08× and fits at 2.64 s.

And the style gate at work in the full film (`AD001`): *A caption: Blender Foundation Presents.* is blocked (credits) and redrafted as *White text on black background.* (1.66 s, fits).

## Quick start

Requirements: an Apple Silicon Mac with at least 48 GB of unified memory (64 GB recommended; peak use is about 34 GB), about 35 GB of free disk (the first run downloads about 31 GB of models), Python 3.11–3.13, [uv](https://docs.astral.sh/uv/) and `ffmpeg` on PATH. You can inspect the sample outputs without any models: open `samples/tears-of-steel-0-140/review.html`.

```bash
git clone https://github.com/tedinroc/gapcaster.git
cd gapcaster
uv venv --python 3.11 && source .venv/bin/activate
uv pip install -e ".[mac]"

# the demo film and its official subtitles (subtitles are used only for evaluation)
curl -LO https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov
curl -LO https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt

gapcaster run tears_of_steel_720p.mov --out runs/demo --cast configs/cast_tears_of_steel.yaml \
  --start 0 --end 140 --ref-srt TOS-en.srt --inject 20
open runs/demo/review.html
# after reviewing, download approved.json from the page, then:
gapcaster export runs/demo --approved approved.json
```

Each stage can switch runtime. On an Intel Arc Pro B70 the measured setup is vLLM for the vision-language model, OpenVINO Whisper on the card and PyTorch Kokoro on the Xeon; the full commands are in [Reproduce on a B70](#reproduce-on-a-b70).

On Linux, OpenCV (pulled in by PySceneDetect) needs `libgl1`.

With `--backend openai` and `--concurrency` above 1, silences that cannot affect each other are written at the same time (`--serial-write` writes them one by one; the in-process MLX backend always writes them one by one). With `--tts kokoro --tts-device cpu --tts-workers N`, and when writing runs in parallel (above), Kokoro runs as N pipelines on the CPU that share one copy of the weights, each driven by its own thread, so lines are voiced and timed in parallel (the default is one pipeline; with serial writing, `--fit off` or the MLX backend, `--tts-workers` has no effect). On the Intel path (PyTorch Kokoro, OpenVINO Whisper) and for mlx-whisper, models are read from the local Hugging Face cache, and the Hub is contacted only to download a file that is missing; mlx-vlm and mlx-audio use their own loaders.

The OpenAI client checks every reply. vLLM on Intel XPU can silently start answering with a run of `!` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)). GapCaster resends such a reply. If the server answers every request that way, GapCaster waits for it to be restarted, either by [`scripts/vllm-watchdog.sh`](scripts/vllm-watchdog.sh) on the Docker host or by its own `--llm-restart-cmd` (for example `docker restart <container>` when GapCaster runs on that host), and then carries on. The watchdog path has rescued real failures on the B70 with an earlier revision; the `--llm-restart-cmd` path has unit tests but no run on hardware yet. Rejected replies and recoveries are counted in `script.json`: under `metrics.llm` for the draft, and under `metrics.llm_with_injected_test` including the injected-error test.

| Stage | `mlx` (Stage I laptop) | Portable runtime | Status of the portable runtime |
|---|---|---|---|
| Vision-language model | mlx-vlm, in-process | any OpenAI-compatible server (`--backend openai`, `--concurrency`; several servers as a comma-separated `--base-url`) | runs on the B70: vLLM v0.33.0 with Qwen3.8-27B INT4 behind the headline results (also measured: vLLM v0.26 and Intel llm-scaler-vllm 1.5); also run against a local stand-in on a laptop |
| Speech recognition | mlx-whisper | OpenVINO GenAI WhisperPipeline (`--asr openvino`, CPU or GPU) | runs on the B70 card (`--asr-device GPU`) in every B70 result; on a laptop CPU: dialogue map IoU 0.835 against MLX (both include the shared VAD spans; speech-recognition-only IoU 0.77) |
| Text-to-speech | mlx-audio Kokoro | PyTorch Kokoro (`--tts kokoro`, CPU or XPU) | on the B70 host it runs on the Xeon (`--tts-device cpu --tts-workers 4 --tts-threads 8`): one line took 1.29 s on the card and 0.24 s on 16 CPU threads; on a laptop CPU: line durations within 33 ms of MLX |

The whole portable path has also run end to end on a laptop: `--backend openai --concurrency 4` against the local stand-in server in `eval/local_server.py` (it serves one request at a time; it checks the code path, not throughput), with `--asr openvino --tts kokoro`, on a 50-second window (7/7 lines fit; [`samples/portable-path-e2e-metrics.json`](samples/portable-path-e2e-metrics.json)). Set `GAPCASTER_VLM` to use a model folder that is already on disk.

Tests and checks:

```bash
uv pip install -e ".[dev]" && pytest -q                 # unit tests; no models needed (tests that need
                                                          # kokoro, mlx-audio or huggingface_hub are skipped)
uv pip install -e ".[mac,intel]"                         # Apple Silicon, both runtimes
python eval/parity.py runs/demo                          # MLX vs OpenVINO/PyTorch speech path
```

## Reproduce on a B70

These are the commands behind the B70 numbers, with local paths left out, written for the current code. The headline one-card runs (round 15) used a build with the fixed-thread TTS pool and the 16-run writing cap; the earlier rounds used earlier builds, as the [B70 results](docs/RESULTS-B70.md) say round by round. The host: Ubuntu 26.04 with Docker and two Arc Pro B70 on two sockets of 86-core Xeon 6787P with SMT. Socket 0 is CPUs 0–85 and 172–257 (NUMA nodes 0–1, card 0); socket 1 is CPUs 86–171 and 258–343 (NUMA nodes 2–3, card 1). Each model server gets 16 cores of its card's socket; each GapCaster job gets the rest of that socket except those cores' SMT siblings. Take your own lists from `lscpu` and `numactl -H`. Fetch the film and its subtitles as in Quick start.

**1. GapCaster and the models, once (online).** We ran GapCaster in a container with ffmpeg, espeak-ng and Intel's oneAPI runtime, started with `--net=host --privileged --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path` (without `--privileged`, `numactl --membind` in step 4 also needs `--cap-add SYS_NICE`, because Docker's default seccomp profile refuses it). It must be on the host network, because the model servers below listen on `localhost` only. The tag runs of `scripts/tag-runs.sh` set this up differently: a Station's containers get only card 0's device nodes (eval-protocol section 3.6; which evidence the tag runs use is recorded in the dated amendment pushed with the tag).

```bash
uv pip install torch --index-url https://download.pytorch.org/whl/xpu
uv pip install -e ".[intel,zh]"           # zh: only for Traditional Chinese narration
source /opt/intel/oneapi/setvars.sh       # without it the card is not visible to OpenVINO and PyTorch
gapcaster prepare --lang zh-TW            # Kokoro (English and Chinese voices), spaCy's English model and
                                          # OpenVINO Whisper INT8, fetched once
hf download RedHatAI/Qwen3.8-27B-INT4 --revision e45c27e8f463817db788d141a73a3c235a0a7c0c \
    --local-dir models/Qwen3.8-27B-INT4    # the revision our runs used
```

Offline evidence so far (rounds 12 and 13 in the [B70 results](docs/RESULTS-B70.md)): the first run on an internal Docker network failed after 62 s, because Kokoro's English phonemizer tried to download spaCy's model mid-run; `gapcaster prepare` was added for that, and a run now checks for the model before it loads Kokoro. With an image that already held the same files (built by a Dockerfile, so the `prepare` command itself was not part of the check), a full film then finished on the internal network with no route out. Rounds 16 and 17 added the packet capture: it caught OpenVINO's usage telemetry (round 16), and with GapCaster now declining it, a full film made 0 external DNS queries and sent 0 packets to non-local destinations (round 17). An earlier round (R6) ran with the Hub unreachable, but it could not see this download, because its container already had the model.

**2. One model server per card**: vLLM v0.33.0, Qwen3.8-27B INT4, one card each (TP=1), prefix caching off so every run is measured cold. Ready in 65–69 s (v0.33.0; R4 in the B70 results). Under `--cpuset-cpus` the server only starts with `CCL_WORKER_COUNT=1` and `CCL_WORKER_AFFINITY` set to a core inside the cpuset (oneCCL otherwise pins its worker outside it).

```bash
serve() { # card, port, server cores, NUMA nodes, one of those cores for oneCCL
  docker run -d --name gc-vllm-$1 --privileged --ipc=host --net=host --shm-size=20g \
    --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path -v "$PWD/models:/models" \
    --cpuset-cpus "$3" --cpuset-mems "$4" -e CCL_WORKER_COUNT=1 -e CCL_WORKER_AFFINITY="$5" \
    -e ZE_AFFINITY_MASK=$1 -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 -e VLLM_WORKER_MULTIPROC_METHOD=spawn \
    -e VLLM_ALLOW_LONG_MAX_MODEL_LEN=1 -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 \
    -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 \
    --entrypoint bash vllm/vllm-openai-xpu:v0.33.0 -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1
      exec vllm serve /models/Qwen3.8-27B-INT4 --served-model-name qwen --tensor-parallel-size 1 \
        --gpu-memory-utilization 0.80 --max-model-len 8192 --block-size 64 --enforce-eager \
        --no-enable-prefix-caching --trust-remote-code --host localhost --port $2 \
        --limit-mm-per-prompt '{\"image\":{\"count\":2,\"width\":768,\"height\":432}}'"
}
serve 0 8000 0-15 0,1 15        # card 0 on socket 0
serve 1 8001 86-101 2,3 101     # card 1 on socket 1 (leave it stopped for the one-card figure)
```

**3. A watchdog per server, on the Docker host.** It probes its server every 10 s and restarts the container after two `!!!…` answers in a row (on v0.26 a restart took about a minute). GapCaster rejects such replies itself, waits up to `--llm-recover-timeout` for the server and resends. Stop the watchdog before you `docker stop` a server on purpose (use `docker stop`, not `kill -9`). Add `DOCKER="sudo -n docker"` if Docker needs sudo.

```bash
CONTAINER=gc-vllm-0 URL=http://localhost:8000/v1 setsid bash scripts/vllm-watchdog.sh > watchdog-0.log 2>&1 &
CONTAINER=gc-vllm-1 URL=http://localhost:8001/v1 setsid bash scripts/vllm-watchdog.sh > watchdog-1.log 2>&1 &
```

**4. One Station: one film on card 0** (as in the headline runs of round 15: card 1's server not started, 32 requests at once for shot facts and verification, writing capped at 16 by default with `--write-workers`). The job sees only card 0 and runs on socket 0's remaining cores. `--inject 40` adds the planted-error test after the draft; its time is not counted in the seconds per content minute. We logged card memory with `xpu-smi dump --device 0 --metrics 18` (one line a second; the memory field of `xpu-smi stats` is cut off).

```bash
ZE_AFFINITY_MASK=0 ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 numactl --physcpubind=16-85,188-257 --membind=0,1 \
  gapcaster run tears_of_steel_720p.mov --out runs/station0 \
    --cast configs/cast_tears_of_steel.yaml --ref-srt TOS-en.srt --inject 40 \
    --backend openai --base-url http://localhost:8000/v1 --model qwen --concurrency 32 \
    --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8 \
    --llm-recover-timeout 900
```

**5. Two cards.** The flags shared by every run, and each Station's card and cores:

```bash
RUN=(--model qwen --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8
     --llm-recover-timeout 900)
S0=(env ZE_AFFINITY_MASK=0 ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 numactl --physcpubind=16-85,188-257 --membind=0,1)
S1=(env ZE_AFFINITY_MASK=1 ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 numactl --physcpubind=102-171,274-343 --membind=2,3)
TOS=(tears_of_steel_720p.mov --cast configs/cast_tears_of_steel.yaml --ref-srt TOS-en.srt --inject 40)

# Two Stations side by side, one film each (how the two-Station numbers were measured)
"${S0[@]}" gapcaster run "${TOS[@]}" --out runs/duo-0 --backend openai --base-url http://localhost:8000/v1 --concurrency 16 "${RUN[@]}" &
"${S1[@]}" gapcaster run "${TOS[@]}" --out runs/duo-1 --backend openai --base-url http://localhost:8001/v1 --concurrency 16 "${RUN[@]}" &
wait

# Rush: one film, its calls spread over both servers (each call goes to the server with fewer in flight)
"${S0[@]}" gapcaster run "${TOS[@]}" --out runs/rush --backend openai \
  --base-url http://localhost:8000/v1,http://localhost:8001/v1 --concurrency 32 "${RUN[@]}"

# The same as a queue: each Station takes the next film; a Station's calls go to its own server and move to
# the other only while its own is broken or offline; the last film, with the other Station idle, runs in Rush
gapcaster enqueue q tears_of_steel_720p.mov --out runs/q/tos-a -- --cast configs/cast_tears_of_steel.yaml --ref-srt TOS-en.srt
gapcaster enqueue q tears_of_steel_720p.mov --out runs/q/tos-b -- --cast configs/cast_tears_of_steel.yaml --ref-srt TOS-en.srt
gapcaster queue q --station '0|http://localhost:8000/v1|16-85,188-257|0,1' \
                  --station '1|http://localhost:8001/v1|102-171,274-343|2,3' --concurrency 16 -- "${RUN[@]}"

# Bilingual: English and Traditional Chinese from one reading of the film (two jobs in the queue) ...
gapcaster enqueue q tears_of_steel_720p.mov --out runs/q/tos-bi --bilingual -- --cast configs/cast_tears_of_steel.yaml
# ... or by hand: the Chinese run waits for the English run's facts.json, then only writes, voices, verifies and mixes
"${S0[@]}" gapcaster run tears_of_steel_720p.mov --out runs/bi/en --cast configs/cast_tears_of_steel.yaml \
  --backend openai --base-url http://localhost:8000/v1 --concurrency 16 "${RUN[@]}" &
"${S1[@]}" gapcaster run tears_of_steel_720p.mov --out runs/bi/zh-TW --lang zh-TW --reuse runs/bi/en \
  --cast configs/cast_tears_of_steel.yaml --backend openai --base-url http://localhost:8001/v1 --concurrency 16 "${RUN[@]}" &
wait

# Model-only baseline: each line placed as the model wrote it (no fitting, no gates, no rewrites)
"${S0[@]}" gapcaster run "${TOS[@]}" --out runs/baseline --fit off --backend openai \
  --base-url http://localhost:8000/v1 --concurrency 16 "${RUN[@]}"
```

What has been run this way: the side-by-side Stations and Rush are how the two-card numbers were measured. The TP=2 comparison used one server over both cards: the serve command above with `ZE_AFFINITY_MASK=0,1`, `--tensor-parallel-size 2` and no cpuset (the FP8 rows with the FP8 checkpoint), and the jobs at `--concurrency 16` or `32`. The round-11 Rush runs wrote up to 32 runs of silences at once; the round-14 Rush runs used the current cap of 16 (`--write-workers`), and TP=2 has not been run with it. `gapcaster queue` ran once with 4 films and card 1's server stopped mid-queue (round 14, without `--inject`). The Bilingual queue ran in round 15 and twice in round 16, the baseline once (round 14), and Traditional Chinese narration ran in those Bilingual jobs and in the trial drafts (rounds 15 and 16). A `--reuse` run must use the same dialogue-map and model settings as the run it reuses (it stops with a message if not); the cast sheet's `name_zh` is the name said in Chinese.

Every run folder holds `script.json` (all metrics; stage timings under `metrics.stages`, canary counts under `metrics.llm`), `review.html`, the quality certificate `certificate.json` and `certificate.html` (lines placed and fitting, lines flagged and left to the describer, this film's planted-error catch rates when `--inject` ran, replies rejected and server recoveries, the configuration), `facts.json` (written by a run that reads the film itself; a `--reuse` run takes it from that run and writes none) and the tracks listed under Outputs. Set `GAPCASTER_CHECKPOINT`, `GAPCASTER_IMAGE` and `GAPCASTER_COMMIT` before a run to record them in its certificate. A queue folder holds `queue_summary.json` (films done and failed, content minutes per wall-clock minute), `queue_log.jsonl`, a heartbeat per card in `status/` and each film's log in `logs/`.

## Outputs

| File | What it is |
|---|---|
| `clip_with_ad.mp4` | Programme with the description mixed in |
| `ad_track.wav` | Description voice only, time-aligned |
| `ad.vtt` | WebVTT text track, `Kind: descriptions` |
| `ad.srt`, `ad_script.txt` | Script with timings |
| `script.json` | Everything: shots and their facts, dialogue map, silences, every draft, timings, flags, metrics |
| `review.html` | Review page: evidence per line; Approve, Edit, Reject; download `approved.json` and an approved WebVTT |
| `approved/` | After `gapcaster export`: the re-mixed programme and tracks with only approved lines |
| `certificate.json`, `certificate.html` | Quality certificate for the draft: lines placed and fitting, flagged and left to the describer; planted-error catch rates when `--inject` ran; model-server health; configuration. Relative paths only |
| `facts.json` | Shots, shot facts and dialogue map, written by a run that reads the film itself; a second run of the same film in another language reuses them (`--reuse`) |

## Known limitations

- The writer sees every shot in its silence, but a short line may finish before a later shot appears; in the full film 10 of 70 lines were written partly from such shots, and these account for about half the verifier's flags. Writing a line from only the shots on screen while it plays is planned for Stage II and not done yet.
- The text gate forces one rewrite; a later shortening for time can still drop the text (two cases in the full film).
- End-credit rolls slipped through the credits pattern in the full-film run; the pattern has since been extended.
- Traditional Chinese narration (`--lang zh-TW`, Kokoro-82M-v1.1-zh) has run on the B70 only as trial drafts (rounds 15 and 16) and in three Bilingual jobs (rounds 15 and 16); it has not been heard by Taiwanese describers and listeners yet. The injected-error test is English only.
- On *Spring*, a film with no dialogue, the dialogue map found 35.1 s of "speech" (sounds taken for speech) and left 20 silences (round 15). Clip B for the listener trials (Spring 189.17–272.29 s) contains 5.5 s of this misdetected "speech" in round 15's whole-film map; processed alone (the trial draft, round 16), the map finds 7.3 s, all from speech recognition.
- On the full development film, the narration over the official subtitles changes from run to run: 1.67–3.48 s in the six one-card runs of round 15, three of them over the Stage I promise of 3.06 s.
- The dialogue map depends on how the audio is encoded. When the B70 build copied the film's MP3 audio instead of re-encoding it to AAC, it heard about 10 s less speech. On one card, the narration over the official subtitles rose from about 2.4 s to 5.7–6.3 s. In the two-Station runs on two cards it was 4.8 and 4.9 s. GapCaster now always re-encodes the audio to AAC (the decoded 16 kHz audio is bit-identical to before); films with other encodings, such as the held-out film, are not measured yet.
- The Stage I timings were measured on a laptop that was also running other jobs. The B70 numbers come from one to six runs per setting; the five-run medians of the evaluation protocol are still to do.

## Stage II: the Arc Pro B70 host

The pipeline steps are the same; the models moved to the card, the voice to the Xeon, and several stages now run side by side. Everything here was measured on the organizer-provided host: two Arc Pro B70 (32 GB) on two CPU sockets (card 0 on NUMA node 0, card 1 on NUMA node 2), two Xeon 6787P, 251 GiB of memory. The film is *Tears of Steel*, the development film, so every number is in-sample. Run-by-run numbers are in [`docs/RESULTS-B70.md`](docs/RESULTS-B70.md); what runs where is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

| Component | Stage I (laptop) | Stage II (B70 host), as measured | Licence |
|---|---|---|---|
| Vision-language model | Qwen3.8-27B, 8-bit MLX, in-process | Qwen3.8-27B INT4 (RedHatAI W4A16 checkpoint) on vLLM v0.33.0, one server per card (TP=1), `--gpu-memory-utilization 0.80`, prefix caching off. Fallback, also clean on 3 full films: Intel llm-scaler-vllm 1.5 at utilisation 0.75. The Qwen3-VL-8B fallback of the Stage I plan was not needed | Apache-2.0 |
| Speech recognition | Whisper large-v3-turbo (MLX) | Whisper large-v3-turbo INT8 (OpenVINO GenAI, word timestamps) on the card | MIT |
| Voice activity detection | Silero VAD | Silero VAD on the Xeon | MIT |
| Text-to-speech | Kokoro-82M (mlx-audio) | Kokoro-82M (PyTorch) on the Xeon: 4 pipelines × 8 threads sharing one copy of the weights, each driven by its own fixed thread since round 14 (rounds 8 to 13 called the pipelines from the writing threads) | Apache-2.0 |
| Shot detection | PySceneDetect | PySceneDetect on the Xeon, beside the dialogue map; keyframes grabbed 16 at a time | BSD-3-Clause |
| Media | ffmpeg | ffmpeg on the Xeon. When the whole file is used and it is constant-frame-rate H.264 (4:2:0) in MP4, MOV or MKV, with timestamps starting at zero, one video stream and at most one audio stream, the video stream is copied (`media.cut_args`); anything else is re-encoded. The audio is always re-encoded to AAC. Decoding on the card's media engines is not measured yet | external tool |

Why these choices (measured on the B70):

- **vLLM v0.33.0.** vLLM v0.26 fell into the silent `!!!…` failure in 7 of 8 full films; v0.33.0 in 0 of 5 and llm-scaler-vllm 1.5 in 0 of 3. v0.33.0 was also a little faster (34.6–35.5 against 36.4–38.0 s per content minute, three films each, at utilisation 0.80 against 0.75) and is ready in 65–69 s.
- **One card holds it.** vLLM counts the card as 30.3 GiB and reserves 0.80 of it; its KV pool is 4.28 GiB (9.7 concurrent requests of 8,192 tokens). Whisper INT8 runs beside it. An FP8 KV cache was dropped (tested on v0.26): the pool did not grow, it ran about 40% slower and it produced one bad reply.
- **Kokoro on the Xeon.** One line took 1.29 s on the card and 0.24 s on 16 CPU threads; 4 pipelines × 8 threads voice 8.6 lines a second, against 0.78 on the card. Writing and fitting a full film went from 134–151 s to 36–39 s.

How the one-card number moved (full film, card 0; card 1 had no model server, except in the fifth row, where its server was loaded but idle):

| One card, full film | Runs | Seconds per content minute | Card peak (MiB) | Over official subtitles |
|---|---:|---:|---:|---:|
| Stage I code, vLLM v0.26, Kokoro on the card (card 1 untouched, 44 MiB) | 1 | 38.4 | 26,930 | 2.4 s |
| vLLM v0.33.0 and the content canary; lines written one silence at a time | 5 | 34.6–36.5 | 26,326–26,566 | 2.24–2.68 s |
| + independent runs of silences written in parallel | 3 | 33.5–34.5 | not reported | 2.38–2.55 s |
| + Kokoro on the Xeon, 4 pipelines × 8 threads | 3 | 25.2–25.5 | 24,912–25,151 | not reported |
| + video stream copied, keyframes 16 at a time, shots beside the dialogue map, mix beside the verifier | 2 | 17.8–18.3 | 24,890–25,588 | 1.97–2.09 s |
| + each voice pipeline on a fixed thread, writing capped at 16, 32 requests at once (round 15) | 3 | 16.9–17.8 | 24,890–25,644 | 1.67–3.48 s |

Stage I promise for one card: ≤ 60 s per content minute; ≤ 30 GB, which is 28,610 MiB (we hold ourselves to 28,300 MiB, with speed and memory taken from the same run); and ≤ 0.25 s over the official subtitles per content minute, which is ≤ 3.06 s for this film. In the last row, one of the three runs (3.48 s) is over that subtitle promise; with the three serial runs of the same round, 3 of 6 were over. The Stage I estimate for the card was ≈ 28.5 GB.

Two cards (every row uses both cards):

| Two cards | Runs | Result |
|---|---:|---|
| Two Stations, one full film each at the same time (the round-10 build of the fifth one-card row above) | 1 | both films done in 265 s; 17.9 and 18.9 s per content minute; card peaks 25,726 and 24,890 MiB |
| The same with an earlier build (Kokoro on the cards) | 2 | both films done in 433–437 s; about 2.0–2.07 times the throughput of one Station alone, depending on which Station alone is the baseline |
| Rush: one film, calls spread over both servers, concurrency 32 (round 11 build) | 2 | 15.9–17.0 s per content minute |
| Rush with each voice pipeline on a fixed thread and writing capped at 16 (round 14) | 2 | 13.1 and 13.6 s per content minute |
| Queue: 4 full films through `gapcaster queue`, card 1's server stopped 120 s in (round 14) | 1 | 4 finished, 0 failed; 488 s; 6.02 content minutes per wall-clock minute |
| Bilingual: English and Traditional Chinese of the full film through the queue (round 15) | 1 | both done in 245 s; R ≈ 1.29 against another build's Rush |
| Bilingual, against an English-only Rush of the same commit and flags (round 16) | 2 | both done in 248 and 253 s; R = 1.46 |
| TP=2: one INT4 model across both cards, one film, concurrency 16 / 32 | 1 + 1 | 18.4 / 17.1 s per content minute |
| TP=2 INT4, two films at once | 1 | both films done in 278 s |
| TP=2 FP8 (the checkpoint of the 6 Nov smoke test), concurrency 16 / 32 | 1 + 1 | 21.2 / 21.2 s per content minute |

In the session of the round-11 Rush and TP=2 rows, one Station on card 0 did the film at 18.4 s per content minute with the same code. That Rush was only 1.08–1.16 times as fast: its writing stage slowed when 32 runs of silences were written at once (we suspected PyTorch CPU thread teams competing). The TTS pool now drives each pipeline from its own fixed thread, and writing is capped at 16 runs. In round 14, with both changes, one Station did the film at 18.5 s per content minute at 16 requests at once. Rush in that round was 1.36–1.41 times as fast. TP=2 has not been run again with these changes. For two films at once, two Stations were slightly faster than TP=2 (265 s against 278 s, one run each, in different sessions and builds). With two Stations, a broken server stops only its own Station's model; in a queue, that Station's calls move to the other card's server, which round 14 tried once with a server stopped mid-queue (0 films failed).

Deployment modes:

- **Station:** one card does one film at a time. The single-card promise is judged here.
- **Studio:** two Stations, one per card and socket. `gapcaster queue` hands each Station the next film (claimed by an atomic rename, so no film is taken twice); the last film, with the other Station idle, runs in **Rush**. **Bilingual** is two jobs: English, then Traditional Chinese reusing the English run's shots, shot facts and dialogue map.
- **Describer seats** on SR-IOV virtual GPUs were a Stage I idea; SR-IOV was not enabled on the provided host, so seats were not built or measured.

Measured so far: processing time per content minute, peak memory per card, quality per run (fit, subtitle overlap, planted errors caught), two-card throughput, Rush and TP=2 against one Station, the canary's rescues (with an earlier revision of the canary and watchdog), the queue with a server stopped mid-queue, Bilingual, Traditional Chinese trial drafts, the model-only baseline, the wrong-socket control, one end-to-end time, energy per content minute, and a full film on an internal network with packet capture. Not measured yet: see [For judges](#for-judges).

## Project layout

```
gapcaster/      pipeline: media, scenes, gapmap (Whisper MLX/OpenVINO + VAD), llm (MLX + OpenAI
                backends, content canary, router over several servers), tts (MLX/PyTorch, CPU
                pipeline pool), prompts, styleguard, inject, pipeline, export, review, approve,
                studio (queue of films over Stations), certificate, prepare, hub (cache-only
                model loading), zh (Traditional Chinese), cli
eval/           parity check for the portable speech path; local OpenAI-compatible test server;
                AI-assisted frame check
configs/        cast sheet for the demo film
docs/           screenshots; B70 results, architecture, evaluation and held-out protocols
samples/        outputs of the 140-second demo run; full-film script and metrics;
                portable-path metrics
scripts/        vllm-watchdog.sh: restarts a vLLM container that answers '!!!…'
tests/          unit tests (pytest)
```

## Credits and licences

- Code: MIT, © 2026 Ted Chen. Developed with AI coding assistance (Claude, Anthropic).
- Demo footage and frames: *Tears of Steel* © Blender Foundation | mango.blender.org, licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). `samples/tears-of-steel-0-140/clip_with_ad.mp4` is an excerpt (0:00–2:20) with GapCaster's synthetic description track mixed in; it is a modified work and is not endorsed by the Blender Foundation. Score by Joram Letwory (www.tearsofsteel.org), heard as part of the CC BY 3.0 film; the separately released soundtrack files are CC BY-ND 3.0 and are not used. Official subtitles are used only for evaluation.
- Models: Qwen3.8-27B (Apache-2.0; on the B70, the RedHatAI INT4 W4A16 quantization), Whisper large-v3-turbo (MIT), Silero VAD (MIT), Kokoro-82M and Kokoro-82M-v1.1-zh (Apache-2.0). Voices are synthetic stock voices; no voice cloning. vLLM runs as a separate server and is not part of this repo.
- Libraries include MLX, mlx-vlm, mlx-audio, OpenVINO GenAI, PyTorch (BSD-3-Clause), PySceneDetect and spaCy. Kokoro's English G2P falls back to espeak-ng (GPL-3.0) for out-of-vocabulary words; the library comes in the espeakng-loader wheel that misaki[en] installs, is loaded at runtime, and is not redistributed by this repo. ffmpeg is called as a subprocess.
