# GapCaster on the B70 host: architecture

This page describes GapCaster as it is built and measured on the organizer's ASUS UGen Intel Arc Pro B70 host, bare metal through Intel Cloud, for Stage II of the ASUS UGen AI League 2026: what runs where, which stages run side by side, how the two cards work together, and why they are two Stations rather than one model split across both cards.

Every number names where it comes from. A *row* is a row of the runs on the frozen tag `stage2-rc1` (for example, row 3); these are the results. A *round* is development or rehearsal history (for example, R10), never pooled with the tag. Both are in [RESULTS-B70.md](RESULTS-B70.md). The human trial is not part of the tag either: it ran online after the tag was made, in two rounds (25–29 November and 2–3 December 2026), and its results are in [RESULTS-B70.md](RESULTS-B70.md#the-human-trial). Where the tag measured the same thing as a round, the tag row is used here. Most numbers come from *Tears of Steel* (734.2 s, 12.24 content minutes), the development film, so they are in-sample. The tag also ran *Elephants Dream* (the held-out film), *Sintel* (a second film not used in development) and, in the 24-hour run, *Spring*. Anything that is built but has not run on the B70 says so.

![Hardware architecture of GapCaster on two Arc Pro B70 cards: one Station per card and CPU socket, the Studio queue, the Router and content canary, the stage timeline of one film, and the TP=2 control. Everything in the diagram is also written out in the text below.](architecture.svg)

## The host

| | Socket 0 | Socket 1 |
|---|---|---|
| CPU | Xeon 6787P | Xeon 6787P |
| NUMA nodes | 0 and 1 | 2 and 3 |
| Card | card 0: Arc Pro B70, 32 GB, on NUMA node 0 | card 1: Arc Pro B70, 32 GB, on NUMA node 2 |
| Card link | PCIe Gen5 x16 (32 GT/s) | PCIe Gen5 x16 (32 GT/s) |
| Model server | port 8000 | port 8001 |

The host has 251 GiB of memory and runs Ubuntu 26.04.1 (Smoke). vLLM counts each card as 30.3 GiB (X0). The two cards hang off different sockets, so anything that passed between them would cross from one socket to the other. GapCaster passes no model state between them.

## One card is a Station

A Station is one card and the CPU socket it hangs off, with everything one film needs.

| Part | Runs on | As built |
|---|---|---|
| Vision-language model server | card N | vLLM v0.33.0 (`vllm/vllm-openai-xpu:v0.33.0`) serving Qwen3.8-27B INT4 (the RedHatAI W4A16 checkpoint) as `qwen`: tensor-parallel size 1, `--gpu-memory-utilization 0.80 --max-model-len 8192 --block-size 64 --enforce-eager --no-enable-prefix-caching`, at most 2 images of 768×432 per request. Its container is pinned to 16 cores of the card's NUMA node and to its socket's memory (`--cpuset-cpus 0-15 --cpuset-mems 0,1` for card 0; `86-101` and `2,3` for card 1), with `CCL_WORKER_COUNT=1` and `CCL_WORKER_AFFINITY` on a core inside that set. Without those two variables oneCCL does not start under `--cpuset-cpus`, even at TP=1 (X2). |
| Speech recognition | card N | OpenVINO GenAI WhisperPipeline, whisper-large-v3-turbo INT8, word timestamps (`--asr openvino --asr-device GPU`) |
| Speech detection | Xeon | Silero VAD |
| Shot cuts and keyframes | Xeon | PySceneDetect; ffmpeg grabs up to 16 keyframes at a time |
| Voice | Xeon | Kokoro-82M on PyTorch CPU: 4 pipelines × 8 threads that share one copy of the weights (`--tts-device cpu --tts-workers 4 --tts-threads 8`, `tts.TTSPool`) |
| Media | Xeon | ffmpeg: cutting, AAC audio, the final mix with the soundtrack ducked under the voice |
| Orchestration | Xeon | one `gapcaster run` process per film |
| Health | host and job | the content canary in GapCaster's model client (`llm.py`); one `scripts/vllm-watchdog.sh` per server on the Docker host |

The GapCaster job is held to its card and socket from outside:

- `ZE_AFFINITY_MASK=N` with `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1`: OpenVINO and PyTorch inside the job see only card N (checked for both, R7). On the tag, every Station run's device check saw one XPU in PyTorch and one GPU in OpenVINO.
- **Device nodes, the tag's one-card evidence** (eval-protocol Amendment 4). In the Station rows, card 0's model server and each job container get only card 0's two device nodes (`--device`), without `--privileged`. The job container also gets the capability `CAP_SYS_NICE`: without `--privileged`, Docker's default seccomp profile refuses the memory-policy calls of `numactl --membind` unless that capability is added (found in R20). `/sys` still lists both cards, so this evidence covers device nodes only. Card 1's server, the TP=2 server and the job containers of the two-card rows keep `--privileged` with all of `/dev/dri`.
- `numactl --physcpubind=… --membind=…`: the job gets its socket's cores, except the 16 given to the model server and their SMT siblings, and its socket's NUMA memory. The exact core lists are in the README's [Reproduce on a B70](../README.md#reproduce-on-a-b70).

One Station measured against the Stage I promise for one card, as our evaluation protocol defines it: card 0 working and no model server on card 1 (tag row 3: five runs of the full film, `--inject 40`).

| | row3-a5 | row3-a6 | row3-a7 | row3-a8 | row3-a9 | Median (range) | Stage I promise, one card |
|---|---:|---:|---:|---:|---:|---|---|
| Processing per content minute | 16.9 s | 18.5 s | 18.8 s | 18.8 s | 17.5 s | 18.5 (16.9–18.8) s | ≤ 60 s |
| Card 0 peak | 25,656.4 MiB | 25,726.6 MiB | 25,726.6 MiB | 25,726.6 MiB | 25,726.6 MiB | 25,726.6 (25,656.4–25,726.6) MiB | ≤ 30 GB = 28,610 MiB |
| Narration over the official subtitles | 2.43 s | 2.89 s | 1.62 s | 1.91 s | 2.46 s | 2.43 (1.62–2.89) s | ≤ 3.06 s for this film |
| …per content minute | 0.199 s | 0.236 s | 0.132 s | 0.156 s | 0.201 s | 0.199 (0.132–0.236) s | ≤ 0.25 s |
| Lines placed, all fitting | 66 | 66 | 66 | 65 | 68 | 66 (65–68) | |

- **Memory.** Card 0 stayed under 30 GB = 28,610 MiB and under our own line of 28,300 MiB in 5 of 5 runs. Speed and memory come from the same runs. Card 1 stayed at 44.1 MiB, with no server on it.
- **Subtitles.** The promise was met in 5 of 5 runs. Writing is sampled, so the lines change from run to run, and nothing is tuned on this film to bring the overlap down, because it is the development film. In development the same promise was missed in 3 of 6 one-card runs (R15). On *Sintel* (row 6, one run, exploratory) it was not met: 1.379 s per content minute.
- **What the speed covers.** Per job, with the model server resident: a fresh GapCaster process loads Whisper and Kokoro inside the run, while vLLM is already serving, so its start-up (healthy after 72 s in row 0) is not counted; the injected-error test after the draft is not counted either. Five runs, as the evaluation protocol asks for headline numbers.
- **Energy.** 2.812 (2.585–2.855) Wh per content minute for both cards and both CPU packages, test included; card 0 alone 1.083 (1.010–1.097).
- **End to end** (row 0, one run, exploratory). From starting card 0's model server to the job's exit: 301.8 s. The server was healthy after 72 s, the job started 75.3 s after the server's start, and the job ran 226.5 s (18.4 s per content minute for the film). The Intel GPU compiler cache was kept on the host (4.7 MB) and mounted; whether the job read it is not in the records.
- **Build.** The tag `stage2-rc1` (commit 32c5e5e) in the image `gapcaster-app:2`: 32 requests at once for shot facts and verification, at most 16 runs of silences written at once, and the fixed-thread voice pool.

Why the Station is built this way, each choice from a development measurement:

- **vLLM v0.33.0.** The earlier upstream image, v0.26.0, fell into a silent failure (every reply a run of `!`) on 7 of 8 full-film runs; v0.33.0 on 0 of 5 (Full-1 to R5; Fisher's exact test p ≈ 0.005). Intel llm-scaler-vllm 1.5 at utilisation 0.75 had 0 of 3 and is the fallback (R3). v0.33.0 was also faster: 34.6–35.5 s per content minute against 36.4–38.0 for llm-scaler, three films each, at utilisation 0.80 against 0.75 (R3, R4). It is ready in 65–69 s and its KV pool is 4.28 GiB, 9.67 concurrent requests of 8,192 tokens (R4). On the tag, no film job's server broke (rows 0–13: 0 canary rejections).
- **Kokoro on the Xeon, as a pool.** One line took 1.29 s on the card and 0.24 s on 16 CPU threads; 4 pipelines × 8 threads voiced 8.6 lines a second against 0.78 on the card (TTS bench). Writing and fitting a full film went from 134 s (parallel, Kokoro on the card) and 151 s (serial) to 36–39 s, and the film from about 35 to 25.3 s per content minute (R8). It also lowered card 0's peak from 26,326–26,566 MiB (the v0.33.0 runs of R4–R5) to 24,912–25,151 MiB (R8).
- **Each pipeline has its own thread.** One CPU pipeline behind a lock, called from many writing threads, was slower than the card (184.4 s for writing and fitting, R8); the suspected cause is PyTorch building a CPU thread team per calling thread. The pool now drives each pipeline from one fixed thread, and writing is capped at 16 runs of silences at once (`--write-workers`). On a Station at 16 requests at once, writing took 37.2 s with both changes against 34.1 s without (R14, R11).
- **Video copied, audio re-encoded.** Re-encoding the whole film took 41.5 s and copying it 0.5 s (CPU profile). Copying the MP3 audio as well changed what the dialogue map heard and more than doubled the narration over the subtitles (R9), so the audio is always re-encoded to AAC 192k; its decoded 16 kHz audio is bit-identical to before (checked with the R9 fix). The copy is used only for a whole, constant-frame-rate, 4:2:0 H.264 file in mov, mp4 or Matroska with one video stream and at most one audio stream, starting at time zero; anything else is re-encoded as before. *Elephants Dream* is a DivX AVI, so it is re-encoded: its prepare stage took 57.01–58.69 s on the tag (row 5) against 25.5–30.31 s for *Tears of Steel* (row 3).
- **Pinned to the card's own socket.** Pinning did not slow a Station: 34.2 s per content minute pinned (R7) against 33.5–34.5 unpinned (R6). The wrong-socket control did not show a difference either: 17.6 and 18.0 s per content minute on the card's own socket, 18.1 and 18.2 on the other socket, 18.2 unpinned, within 3% (R12). Binding is kept to keep each Station on its own socket; no speed-up from it is claimed. The protocol does not repeat this comparison on the tag.

## One film: the stages and what runs side by side

Seconds are from tag row 3, run 2 (row3-a6, the median run by speed: 18.5 s per content minute): Station 0 on the full film, no model server on card 1, 32 requests at once for shot facts and verification, writing capped at 16.

| # | Stage | Runs on | Runs | Row 3 run 2 seconds | What it does |
|---|---|---|---|---:|---|
| 1 | prepare | Xeon | main thread | 29.4 | ffmpeg writes the clip (video copied or re-encoded as above, audio to AAC 192k, which takes most of these seconds on one thread) and a 16 kHz mono WAV |
| 2 | shots and keyframes | Xeon | **beside 3 and 4**, on a daemon thread (`pipeline.Beside`) | 32.9 | PySceneDetect finds the cuts; ffmpeg grabs one keyframe per shot, two for shots over 5 s, 16 at a time |
| 3 | dialogue map | card and Xeon | main thread | 18.2 | Whisper word timestamps on the card, Silero VAD on the CPU, merged into dialogue spans and usable silences |
| 4 | load models | Xeon | main thread | 13.3 | the model client (one server, or a Router over several) and the Kokoro pool |
| 5 | shot facts | card | main thread, 32 requests at once | 92.8 | one vision-language request per shot (130 for this film) with its keyframes; JSON facts, also saved to `facts.json` |
| 6 | write and fit | card and Xeon | main thread, up to 16 runs of silences at once | 44.6 | silences that cannot affect each other are written at the same time; each line is voiced by the Kokoro pool, measured, tried at 1.08× and 1.15×, or rewritten shorter |
| 7 | verify | card | main thread, 32 requests at once, **beside 8** | 12.8 | each kept line, placed or not, against the facts of the shots on screen while it plays (or would play) |
| 8 | mix | Xeon | **beside 7**, on a daemon thread | 24.4 | the description track and the programme with the soundtrack ducked under it, AAC 192k |

Stage 2 does not need the dialogue map or the models, and stage 8 needs the placed lines but not the verdicts, so each runs beside the others. After the mix come the optional injected-error test (not counted in the time), `script.json`, the WebVTT and SRT tracks, the review page and the quality certificate.

The largest stage is reading the shots: 92.7–94.0 s over the five runs of row 3. Writing and fitting varied the most, 33.1–49.1 s. Earlier builds spent most of their time elsewhere: writing and fitting took 148 s on average in R4, and the CPU stages (prepare, shots, mix) took 129 s, about 41% of the processing time, in R8.

## Keeping the model server honest

vLLM on Intel XPU can silently start answering with a run of `!` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)): HTTP 200, no error in the server log. We saw it two ways on this host: a single reply goes bad (3 in about 26,000 synthetic requests on v0.26.0, Soak 1–2), or the whole server goes bad until it is restarted (7 of 8 full films on v0.26.0, Full-1 to R5). Twice the Stage I code then finished a film with exit code 0 and no lines at all (R3).

Two layers guard against it:

1. **The content canary** (`llm.OpenAIBackend`) checks every reply. Twelve `!` in a row, or a reply cut off at `max_tokens` that ends in four or more, is rejected and sent again. If the resend is bad too, a 24-token greedy probe tells a one-off from a broken server. A call that keeps coming back bad from a healthy server is given up after four replies and counted. For a broken server, GapCaster runs `--llm-restart-cmd` if one is given (a path covered by unit tests only), otherwise waits for the watchdog, then resends. One thread handles a recovery and the others wait for it. If the server cannot be brought back (after 5 recoveries in one run, or when the recovery timeout runs out, 600 s by default), the run stops with an error instead of handing over an empty draft. Rejections and recoveries are counted in `script.json` and in the quality certificate.
2. **The host watchdog** (`scripts/vllm-watchdog.sh`, one per server) sends the same probe every 10 s and runs `docker restart` after two bad answers in a row. A probe that cannot connect is never a reason to restart.

Measured with an earlier revision of the canary and the watchdog (the one after their first review round) on v0.26.0, which was expected to fail (R4): the two films had 3 whole-server failures between them, and all 3 were recovered. In the first film the server broke 485 s in; the watchdog restarted it and it was back after 61 s; GapCaster rejected 32 replies, waited 60.5 s, resent 16 requests that then came back clean, gave up on none, and got all 80 injected-error verdicts. In the second film it broke twice (64 rejected replies, 2 recoveries in 125.7 s, 32 requests resent, none given up, all 80 verdicts). A later revision ran once on v0.26.0 in R5, where the server did not break: it rejected nothing, so it showed no false triggers on a clean film. On the tag (v0.33.0), the current revision rejected no reply and made no recovery in any of the 720 film jobs of rows 0–13 (44 in rows 0–12, 676 in row 13), so it showed no false trigger there either. Its rescue path, and the `--llm-restart-cmd` path, are covered by unit tests only and have not met a breaking server on the B70. A real `ERROR!!!` that a printer prints in the film, read out by the model (three `!`), correctly passed (R4).

## Two cards: two Stations, the Router and the Studio queue

The second card is a second Station: the same image, checkpoint and flags, on its own socket, with its own watchdog. Between the cards there are no tensors and no oneCCL traffic, only GapCaster's HTTP requests to the two model servers.

Measured on two cards, on the tag (every number here uses both cards):

- **Rush: one film, its calls spread over both servers** (row 8; 32 requests at once in all, writing capped at 16, fixed-thread voice pool): 14.1 (13.5–14.4) s per content minute in the three runs with the injected-error test, 13.7 (13.4–14.0) in the three without. Rush's median wall is 0.760 of the Station's (row 3), test included in both: inside the protocol's 0.67–0.85 band, so Rush is reported at that ratio and is not a lead mode. In one run's draft the Router sent 161 and 136 calls to the two servers.
- **Queue, with one Station taken offline mid-queue** (row 10; `gapcaster queue`, three queues of 4 full films, route `pin`, 16 requests at once per Station): Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card, row 3) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards). 12 of 12 films finished, 0 failed. In the third queue, card 1's server was stopped with `docker stop` 118 s after the queue started; its watchdog started it again, and it was healthy again after 51 s. The film on card 1 benched its own server twice and sent 75 of its 293 calls to card 0's server, 17 of them moved after an error. In the protocol's words: one station taken offline mid-queue; work moved to the other; 0 jobs failed.
- **Bilingual** (row 9; `gapcaster enqueue --bilingual`, three queues): English on card 0 and Traditional Chinese on card 1, which reused the English job's `facts.json` after waiting about 160–162 s for it. Both languages finished in every queue, in 248.0 (247.6–252.2) s. Against an English-only Rush without the test (row 8), R = 1.463. R compares the Bilingual jobs, at 16 requests at once per Station, with Rush at 32 spread over both servers; the protocol names these rows, so R includes that difference by rule. R is above the 1.15 our protocol requires before we say "about the time of one language", so we do not say it. In development, R15's 1.29 crossed builds and is superseded; like for like, R16 gave 1.46.
- **24 hours on both Stations** (row 13, one run, n = 676 film jobs; 169 queues of *Tears of Steel*, *Spring*, *Elephants Dream* and *Sintel*): 5.337 content minutes per wall minute, 128.09 content hours a day; 676 of 676 film jobs done, 0 failed, 0 server restarts; 1.815 Wh per content minute. This rate is for a four-film mix, so it cannot be written in the Studio form: no tag row gives a Station rate for that mix.
- **History: two Stations, one full film each, at the same time.** With Kokoro still on the cards, both films were done in 437 s (duo-a) and 433 s (duo-b), about 2.07 times the throughput of Station 0 alone for duo-a (R7). With the R10 build, both films were done in 265 s on two cards (R10). The tag did not repeat this exact setup; its queue rows replace it.

The pieces:

- **Router** (`llm.Router`). Given several `--base-url` servers, it routes each call. `spread` (Rush) sends it to the server with fewer calls in flight. `pin` (a Station in the queue) sends every call to the Station's own server and uses the other only while its own is benched. A server that its canary finds broken, or that cannot be reached, is benched for 30 s and the call moves to another server; after the bench one trial call decides whether it rejoins. If every server is benched, calls wait for the first one to answer cleanly again. Behind a Router, restarts are left to the host watchdogs.
- **Studio queue** (`gapcaster queue`, `studio.py`). Films wait as job files in `pending/`. A free Station claims one with an atomic rename into `running/`, so no film is taken twice, and runs it as its own `gapcaster run` process with `ZE_AFFINITY_MASK` set to its card and `numactl` binding it to its socket. The job file then moves to `done/` or `failed/`; each Station writes a status file every 60 s, and the queue writes a log line per film and a summary of content minutes per wall-clock minute.
- **Queue** gives each Station its own film. **Rush** is chosen when one film is left and every other Station is idle: that film's calls are spread over all servers, at the per-Station concurrency times the number of servers.
- **Bilingual** is two jobs (`gapcaster enqueue --bilingual`). The English job writes `facts.json` (the shots with their keyframe paths and facts, the dialogue map and the silences) as soon as its shot facts are done; only a run that reads the film itself writes this file. The Traditional Chinese job waits for that file, checks that it was made with the same dialogue-map and model settings, takes the English run's clip and keyframes, and then only writes, voices, verifies and mixes: its verifier still makes one model call per line on its card. With two idle Stations, the two languages are written at the same time.

What has run on the B70, on the tag: Rush through the Router (row 8, 6 runs), Bilingual (row 9, 3 queues), `gapcaster queue` with `pin` and its fallback (row 10, 3 queues, one with a Station taken offline) and the 24-hour run (row 13, 169 queues). Before the tag, the side-by-side Stations were two `gapcaster run` jobs started together by a benchmark script (R7, R9, R10), and R14–R18 ran Rush, the queue and Bilingual as development and rehearsal runs.

## TP=2: the control, and why two Stations

TP=2 is one vLLM server split across both cards (`--tensor-parallel-size 2`, `ZE_AFFINITY_MASK=0,1`). We kept it as a measured control. On the tag it is row 11: the same code, image, checkpoint and concurrency (32) as the Station and Rush rows, prefix caching off, the server privileged with all of `/dev/dri`. It was healthy after 98 s.

| On the tag, two cards, full film, runs with `--inject 40` | Runs | Seconds per content minute | Wall, test included | Card 0 peak, at most | Hard set, caught of planted |
|---|---:|---|---|---:|---|
| Rush, both servers through the Router (row 8) | 3 | 14.1 (13.5–14.4) | 198.63 (189.44–200.65) s | 25,727.7 MiB | 113 of 120 |
| TP=2 INT4, one server across both cards (row 11) | 3 | 15.1 (14.8–15.9) | 212.71 (209.51–222.62) s | 27,384.6 MiB | 110 of 120 |

TP=2's median wall is 1.071 times Rush's (computed). Its card 0 peak is the highest sample of rows 0–12, still under 28,300 MiB.

Round 11, in development, ran it first, with the same GapCaster code as the Stations (commit 1670b51 plus the Router), the same vLLM v0.33.0 image and the same vLLM flags apart from tensor-parallel size and CPU pinning (the TP=2 server had no cpuset or oneCCL pinning), prefix caching off, Kokoro on the CPU and the job on socket 0. That build predates the fixed-thread voice pool and the writing cap. The FP8 rows also used another checkpoint, the smoke test's:

| Setup (R11, history) | Cards | Seconds per content minute | Shot facts | Write and fit | Injected errors: easy, hard (missing) | Over the subtitles |
|---|---:|---:|---:|---:|---|---:|
| One Station, card 0, 16 requests at once | 1 | 18.4 | 107.7 s | 34.1 s | 40/40, 38/40 (0) | 1.97 s |
| Rush run a, both servers through the Router, 32 at once | 2 | 17.0 | 57.5 s | 66.9 s | 40/40, 38/40 (0) | 2.30 s |
| Rush run b | 2 | 15.9 | 51.7 s | 60.1 s | 40/40, 36/40 (0) | 2.10 s |
| TP=2 INT4, 16 at once | 2 | 18.4 | 97.0 s | 42.7 s | 40/40, 33/40 (0) | 2.10 s |
| TP=2 INT4, 32 at once | 2 | 17.1 | 62.2 s | 63.4 s | 40/40, 38/40 (0) | 3.02 s |
| TP=2 INT4, two films at once, 16 each | 2 | 18.9 and 20.3 | — | — | 40/40, 38/40 and 40/40, 37/40 | — |
| TP=2 FP8 (the smoke test's checkpoint), 16 at once | 2 | 21.2 | 126.3 s | 50.8 s | 40/40, 37/40 | 2.50 s |
| TP=2 FP8, 32 at once | 2 | 21.2 | 89.4 s | 87.5 s | 35/40 (the only figure recorded) | 2.20 s |

The TP=2 INT4 server reported a KV pool of 12.89 GiB (R11); the round notes do not say whether that figure is per card or for both cards. A Station's server has 4.28 GiB on its one card (R4, R7).

Why two Stations, from our own measurements:

1. **A queue of films, which is how a studio works.** On the tag, two Stations ran three queues of 4 full films with 0 failed (row 10), and 24 hours of four films with 676 of 676 jobs done (row 13). TP=2 never ran a queue on the tag. The only comparison of the two for a queue is from development: two Stations did two full films in 265 s (R10), TP=2 INT4 the same two films in 278 s (R11), about 5% in favour of two Stations, from different sessions and builds.
2. **One film.** On the tag, with the same code and concurrency, TP=2 took 15.1 (14.8–15.9) s per content minute and Rush 14.1 (13.5–14.4), both on two cards in runs with the injected-error test (rows 11 and 8). TP=2 is not ahead. In development the FP8 checkpoint on TP=2 was the slowest setup, at 21.2 (R11).
3. **The unit of the promise.** The single-card promise is judged on one Station, and every two-card number is two Stations: it splits back into Station numbers. TP=2 numbers do not.
4. **Isolation.** Each Station holds a whole model, so one server can be restarted or taken offline while the other card's server keeps answering; in a queue, the stopped Station's calls move to the other card's server (`pin`), which then carries that load as well. On the tag, with card 1's server stopped mid-queue, 17 calls moved to card 0's server after an error and all 4 films of that queue finished (row 10). TP=2 is one server: if it fails, both cards stop. That half is a design argument; we did not stop a TP=2 server mid-film.

Rush on two cards first fell short: 1.08–1.16 times one Station's speed (R11). The one-card Station read the shots in 107.7 s and wrote and fitted in 34.1 s. Rush on two cards halved the shot reading, to 51.7–57.5 s, but took 60.1–66.9 s to write and fit. TP=2 on two cards slowed the same way: 42.7 s of writing and fitting at 16 requests at once, 63.4 s at 32. Rush and TP=2 at 32 were both writing 32 runs of silences at once; we suspected the PyTorch CPU thread teams of the voice pipelines competing. The voice pool now drives each pipeline from a fixed thread, and writing is capped at 16 runs of silences (`--write-workers`). With both changes, Rush wrote in 24.1 and 33.6 s and ran 1.36–1.41 times as fast as one Station (R14), which supports the suspicion without testing it directly. TP=2 then ran with these changes in the R18 rehearsal and on the tag (row 11), and it did not come out ahead of Rush.

Outside context, not our measurement: [vllm-project/vllm#54766](https://github.com/vllm-project/vllm/issues/54766) reports that on two B70 cards on the same socket, TP=2 decoded a single stream at 61% of one card's speed. With the custom all-reduce that the issue proposes and multi-token prediction (MTP) turned on, TP=2 reached 47.3 tok/s, which the author puts about 5.5% ahead of one card; that is not stock TP=2. MTP is off in our servers, and our conclusion rests on rows 8 and 11 of the tag and on round 11.

## Not measured yet (after the tag)

- Decoding on the cards' media engines; today ffmpeg decodes and encodes on the Xeon.
- Why model loading takes about 13 s in a fresh container (13.3–13.4 s in row 3) against 7.8 s in R14's long-lived one (R14's harness summary, read afterwards).
- Whether the GPU compiler cache was read in each job (row 13 shows it kept and mounted, not read).
- The current canary revision and the `--llm-restart-cmd` restart path on a breaking server (unit tests only).
- TP=2 in a queue of films.
- Not built: describer seats on SR-IOV virtual GPUs, a Stage I commitment (proposal p.7). SR-IOV was not enabled on the host.

## Where it lives in the code

| File | Role |
|---|---|
| `gapcaster/pipeline.py` | stage order and timers; `Beside` (stages side by side); `chains` and `write_lines` (parallel writing); `facts.json` for Bilingual |
| `gapcaster/llm.py` | `OpenAIBackend` with the content canary; `Router` (`spread`, `pin`); `make` picks one server or a Router from `--base-url` |
| `gapcaster/studio.py`, `gapcaster/cli.py` | `gapcaster queue` and `gapcaster enqueue` (including `--bilingual`); a Station is `CARD\|URL\|CPUS\|MEMS` |
| `gapcaster/tts.py` | Kokoro on MLX or PyTorch; `TTSPool` (CPU pipelines sharing one model, each on its own thread) |
| `gapcaster/media.py` | the rules for copying or re-encoding, AAC audio, keyframes, the mix; ffmpeg gets no terminal input |
| `gapcaster/gapmap.py` | Whisper (MLX or OpenVINO), Silero VAD, dialogue spans and silences |
| `gapcaster/hub.py`, `gapcaster/prepare.py` | on the B70 path, Whisper and Kokoro come from the local cache (runs with the Hugging Face Hub unreachable worked, R6); `gapcaster prepare` downloads everything once, including the spaCy model that Kokoro's English phonemizer would otherwise fetch mid-run (found in R12), and a run checks for that model before it loads Kokoro. A full film finished on an internal Docker network with an image that held these files (R13; on the tag, row 12) |
| `gapcaster/inject.py` | the injected-error test: easy, hard and attribute sets |
| `gapcaster/privacy.py` | before anything imports OpenVINO, declines OpenVINO's usage telemetry the way OpenVINO documents, and switches off Hugging Face Hub telemetry; R16's packet capture had caught `import openvino` looking up www.google-analytics.com, and with this module R17 and the tag's row 12 observed no external DNS query |
| `gapcaster/certificate.py` | the quality certificate written with every draft |
| `gapcaster/zh.py` | Traditional Chinese (zh-TW) narration |
| `gapcaster/review.py` | the review page and the describer-trial page |
| `scripts/tag-runs.sh` | the tag runs of eval-protocol section 3.3, row by row; it refuses any commit or image other than the tag's and logs every attempt before it starts |
| `scripts/tag_helpers.py` | helpers for `tag-runs.sh`: attempt numbers, counted and void attempts, card memory peaks, prefix-cache counters, the checks of the *Elephants Dream* and *Sintel* inputs, the device check and the outside-reachability probe |
| `scripts/energy.py` | Wh per content minute for each phase, from the card power and RAPL logs (eval-protocol section 3.8) |
| `scripts/pcap_check.py` | the offline check from packet captures (eval-protocol section 3.9) |
| `scripts/frame_check.py` | the frame check of eval-protocol section 4 (Amendment 3): extracts each line's frame and writes its prompt, then collects the marks |
| `scripts/demo.sh` | one command for a Station or a Studio on the host, used for the video's on-camera takes |
| `scripts/row13-disk-guard.sh` | the disk guard that ran beside row 13 (Amendment 5); not part of the tag |
| `scripts/vllm-watchdog.sh` | the host watchdog, one per model server |
