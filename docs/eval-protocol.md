# Evaluation protocol

This file sets out, in advance, how GapCaster is measured in Stage II of the ASUS UGen AI League 2026: what every reported number means and which code computes it, the gates a configuration must pass, the measurement conventions, the injected-error test, the model-only baseline, the writing modes, and how the human trials are analysed.

It was written before the held-out film (Elephants Dream) was first read, and it is pushed to GitHub before that read. The pre-registered text is this file at the last commit of the first push of branch `stage2`. GitHub's record of that push (the repository's activity log) names that commit and when it was pushed; its SHA is also written in the `stage2-rc1` tag annotation and in the first dated line under Amendments. Commits 29030f3 and 40d9796, pushed in the same push, hold earlier drafts. Commit dates are set by the author, so they are not relied on. The held-out rules are in [heldout-protocol.md](heldout-protocol.md); the held-out files are listed in [`heldout/MANIFEST.json`](../heldout/MANIFEST.json).

Changes after the first push are made in new commits and listed under [Amendments](#amendments). Each entry gives its date, its reason, the latest round whose results had been seen when it was made, and whether Elephants Dream had been read. Held-out results are judged against this file as it stands at the git tag `stage2-rc1`.

## 1. Terms

- **Content minute**: one minute of the programme being described. A run's content minutes are `clip_seconds / 60`, where `clip_seconds` is the duration of the processed clip as measured by ffprobe.
- **Station**: one Arc Pro B70 with its own model server (vLLM, the whole model on that card, no tensor parallelism) plus the cores and memory of the CPU socket the card is attached to. Card 0 is on NUMA node 0 (socket 0) and card 1 is on NUMA node 2 (socket 1). On a Station, the vision-language model and OpenVINO Whisper run on the card. Kokoro TTS, shot detection and ffmpeg run on that socket's Xeon cores.
- **Studio**: two Stations, one per card, in one of three modes:
  - **Rush**: one film, with its model calls spread over both servers (`--base-url A,B --route spread`).
  - **Queue**: `gapcaster queue`. Each Station takes the next film. When one film is left and the other Station is idle, that film runs as Rush.
  - **Bilingual**: `gapcaster enqueue --bilingual`. The English job runs on one Station. The Traditional Chinese job runs on the other and reuses the English job's reading of the film (`--reuse`).
- **TP=2 comparison**: one model split over both cards (tensor parallel 2). It is a comparison row, not a product mode.
- **Films**:
  - *Tears of Steel* is the development film. Prompts, filters and thresholds were tuned on it, so every Tears of Steel number is in-sample. "The excerpt" means its first 140 seconds (`--start 0 --end 140`).
  - *Spring* (no dialogue) is used in the human trials.
  - *Elephants Dream* is the held-out film.
  - *Sintel* is a second film not used in development. It is run once on the tag. Its result files are published like Elephants Dream's, but no Sintel frame or audio appears in the video or the slides.
- **Stage I promises** (proposal page 11), all on one Arc Pro B70: at most 60 s of processing per content minute; at most 30 GB of card memory (page 11: peak card memory in overnight-queue mode); on a full film, narration over official subtitle cues of at most 0.25 s per content minute.

## 2. What a run reports

Every `gapcaster run` writes `script.json`. Its `metrics` object is computed at the end of `pipeline.run` (`gapcaster/pipeline.py`). The CLI then builds `certificate.json` and `certificate.html` from `script.json` plus three environment variables (section 2.7; `gapcaster/certificate.py`). A Studio queue also writes `queue_summary.json` and `queue_log.jsonl` (`gapcaster/studio.py`). Every published number links to the result file it comes from.

### 2.1 Speed

| Number | Key in `metrics` | How it is computed |
|---|---|---|
| Processing time | `processing_seconds` | Wall-clock time inside `pipeline.run`, from just after the settings check, the output folders and the cast sheet to the end of the verifier and the mix. It **includes** cutting the clip, shot detection and keyframes, the dialogue map (loading and running Whisper and Silero VAD), loading Kokoro, shot facts, writing and fitting, verifying and mixing. It **excludes** the model server's start-up, the injected-error test, writing `script.json` and the exports, the review page and the certificate. |
| Processing per content minute | `seconds_per_content_minute` | `processing_seconds / (clip_seconds / 60)`. The 60-second promise is judged on this number. |
| Stage times | `stages` | Wall time per stage (`pipeline.Timer`). Shot detection runs beside the dialogue map and model loading, and the mix runs beside the verifier (`stages_overlapped`), so the stage times add up to more than `processing_seconds`. |
| Model calls | `llm.calls`, `llm.seconds`, `llm.prompt_tokens`, `llm.gen_tokens` | Counted by the client (`llm.Stats`). |
| Speech synthesis | `tts.calls`, `tts.audio_seconds`, `tts.device`, `tts.workers` | Every synthesis, including tries on the speed ladder and one warm-up synthesis when Kokoro loads (`tts.TTS`; the extra pipelines of a pool warm up without being counted). `workers` is the number of Kokoro pipelines in the pool. |

### 2.2 Dialogue map and silences

Keys: `shots`, `dialogue_spans`, `speech_seconds_asr`, `speech_seconds_vad`, `speech_seconds_merged`, `gaps`, `usable_gap_seconds`, `slots`.

- A moment counts as dialogue if Whisper (word timestamps) or Silero VAD hears speech. Pauses shorter than 0.6 s stay inside a span (`gapmap.merge`).
- A silence is usable from 0.25 s after dialogue ends to 0.30 s before the next dialogue starts, and only if it is at least 1.1 s long (`gapmap.gaps`). At the edges of the clip the margins are 0.3 s from the start and 0.2 s before the end.
- Silences longer than 7.0 s are split at shot cuts (`pipeline.build_slots`).
- Every input's audio is re-encoded to AAC at 192 kbit/s before the dialogue map is made (`media.AUDIO`). The dialogue map is sensitive to the audio encoding. On the Tears of Steel MP3 track, decoding the MP3 directly found 68 ASR spans (VAD 57), 178.3 s of speech and 43 silences; the AAC round trip found 73 ASR spans (VAD 59), 188.8 s and 39 silences. The thresholds were tuned on the AAC round trip.

### 2.3 Lines and fit

| Number | Key | How it is computed |
|---|---|---|
| Lines | `lines` | Every line the writer kept, placed or not. |
| Placed | `lines_placed` | Lines with audio in the AD track. |
| Placed lines that fit | certificate `draft.placed_and_fitting`; `overflow_lines`, `overflow_seconds` | A line fits when its synthesised audio, trimmed of leading and trailing near-silence (`tts.trim`), is no longer than the room left in its silence. That room is the silence's end minus the later of the silence's start and the previous placed line's end plus 0.8 s. With `--fit on`, a line is placed only if it fits, so `overflow_lines` is 0 by construction. It can be non-zero only in the model-only baseline (section 6). |
| First-try fit | `first_try_fit` | Lines whose first draft fit at 1.0× speed. |
| Rescued | `rescued_by_speed`, `rescued_by_rewrite` | Lines that fit at 1.08× or 1.15× speed, and lines that fit after a shortening rewrite (at most 3 rewrites). |
| Left to the describer | certificate `draft.left_to_the_describer` | Lines kept but not placed: still too long after the loop, or held by the style gate. |
| Repeats dropped | `skipped_repeats` | Drafts dropped because they repeat one of the last two placed lines: content-word Jaccard of at least 0.5, or character bigrams for Chinese (`styleguard.is_repeat`). |
| Attempts | `mean_attempts`, `rewrites`, `style_or_text_gate_rewrites` | Taken from each line's `attempts` list. |
| Writing mode | `write_mode`, `write_chains`, `write_chains_rewritten_with_context` | See section 7. |
| Flags | `flagged_lines`, `unsupported_flags` | `flagged_lines` counts lines with any flag. `unsupported_flags` counts lines the verifier found unsupported. |
| Narration and coverage | `ad_seconds`, `shots_covered` | Total seconds of placed narration, and the number of shots that at least one placed line describes. |

Line counts are always written in this form: *16 lines placed, 16/16 fit; 2 drafts dropped as repeats of a recent line.*

### 2.4 Timing against dialogue

| Number | Key | How it is computed |
|---|---|---|
| Overlap with detected dialogue | `ad_overlap_with_detected_dialogue_s` | The sum, over placed lines and merged dialogue spans, of the seconds where a line's audio overlaps a span. The silences are built from these same spans, so this is an internal consistency check, not an independent measure. |
| Overlap with reference subtitles | `ad_overlap_with_reference_subtitles_s`, `reference_dialogue_cues` | Only with `--ref-srt`, which is used for evaluation and nothing else. It is the sum, over placed lines and the subtitle cues inside the clip window, of the overlapping seconds. Official subtitles are an independent reference. However, cue times are rounded and cues stay on screen after a line ends, so part of any overlap falls on cue tails. |
| The same, per content minute | none (computed from the two keys) | `ad_overlap_with_reference_subtitles_s / (clip_seconds / 60)`. The Stage I promise is at most 0.25 s per content minute on a full film. For Tears of Steel (734.2 s), that means at most 3.06 s. |

### 2.5 Verifier

Each kept line, placed or not, goes back to the same model with a separate prompt (`prompts.VERIFY`, temperature 0; a Traditional Chinese line uses `prompts.VERIFY_ZH`). The model checks the line against the facts of the shots on screen while the line plays (for a line that was not placed, while it would have played), plus any on-screen text the line was asked to read. A `"supported": false` verdict flags the line as unsupported. A reply that cannot be parsed flags it as "verifier: no verdict". Section 5 describes the test that measures this verifier.

### 2.6 Model server and content canary

- `metrics.llm` covers the drafting run. `metrics.llm_with_injected_test` covers the whole run, including the injected-error test.
- Both hold the client's counters (`llm.Stats`): `degenerate_replies` (replies rejected by the canary), `retried_ok`, `resent_after_error`, `gave_up`, `server_recoveries`, `server_restarts`, `restart_failures` and `recovery_seconds`.
- The canary (`llm.degenerate`) rejects a reply that contains 12 or more `!` in a row. It also rejects a reply that was cut off by `max_tokens` and ends in `!!!!`. This is the silent failure of vLLM on Intel XPU reported in vllm-project/vllm#53480.
- With several servers (`llm.Router`), the counters also include `servers` (calls per server and the number of times each was benched) and `moved_to_another_server`.

### 2.7 Quality certificate

`certificate.json` and `certificate.html` (`gapcaster/certificate.py`) ship with every draft. They are built from `script.json` plus three environment variables read when the certificate is written (last item below), and they use relative paths. They contain:

- The film and the processed window.
- The draft counts: lines, placed, placed and fitting, left to the describer, flagged, flagged unsupported, repeats dropped, and the fit mode.
- Overlap with detected dialogue, and with reference subtitles ("not measured" without `--ref-srt`).
- Processing time.
- Injected-error catches for each set and kind ("not run" without `--inject`).
- Canary rejections, server recoveries and the number of servers. These come from `metrics.llm`, so they cover the drafting run only. Canary events during the injected-error test are in `metrics.llm_with_injected_test`.
- The configuration: narration and dialogue language, model, backend, concurrency, write mode, speech recognition and voice runtime. The checkpoint, container image and code commit come from `GAPCASTER_CHECKPOINT`, `GAPCASTER_IMAGE` and `GAPCASTER_COMMIT` and read "not recorded" when unset. **All three are set for every run published under `results/`.**

### 2.8 Studio queue

- `queue_summary.json` (`studio.Queue.run`) holds films done and failed, wall seconds, content seconds of the films that finished, and `content_minutes_per_wall_minute` (content seconds divided by wall seconds).
- `queue_log.jsonl` holds one record per film: card, mode (`station` or `rush`), start, end, exit code and clip seconds.

### 2.9 Traditional Chinese narration

- A zh-TW run reports the same metrics.
- The writing budget is ⌊room × 4.0⌋ characters, clamped to 4–40. The rate of 4.0 characters per second is an assumption, not a measurement. Whether a line fits is still decided by its measured Kokoro duration.
- The injected-error test builds English corruptions only, so the verifier's catch rate on Chinese lines is not measured.
- Checks for the trial drafts: every placed line fits, 0 style-gate violations, and 0 characters that only Simplified script writes (`zh.simplified_only`).

## 3. Measurement conventions

### 3.1 What a speed number covers

- **Per job, model server resident.** This is the default for speed. It means:
  - a fresh `gapcaster run` process;
  - Whisper and Kokoro are loaded inside that run;
  - the model server (vLLM) is already up and serving;
  - the injected-error test is excluded.
- **Station resident.** Whisper and Kokoro are already loaded as well. If this is reported, it is reported under that name only.
- **End-to-end.** One full film, including the model server's start and every model load. At least one end-to-end number is published: row 0 of the tag runs (section 3.3).
- **The GPU compiler cache.** In the tag runs, the Intel GPU compiler cache of each GapCaster container (`~/.cache/neo_compiler_cache`) is kept on the host between runs, as on an installed machine; it is not part of the model server. Row 0's model server starts cold, but the job's compiler cache is already warm from earlier runs (rehearsals included); its size is recorded before row 0.
- **Queue.** At least 4 films, reported as content minutes divided by wall minutes.
- One sentence never mixes conventions.

### 3.2 Prefix caching off

Every vLLM server runs with `--no-enable-prefix-caching`. The server's prefix-cache hit and query counters are read from `/metrics` before and after each run and saved with the run. Hits must stay 0.

### 3.3 Number of runs

- **Headline numbers** are the Station row on the full Tears of Steel film (speed, card memory, subtitle overlap and the verifier): 5 runs, reported as the median and the range.
- Each other configuration on a full film, and the excerpt: 3 runs, reported as the median and the range.
- Anything else: 1 run, labelled exploratory.
- Every result names the commit or tag it came from. Numbers from different code versions are not pooled.

**The tag runs.** These are the runs made on `stage2-rc1`, in this order. The Station block runs on card 0 with card 1's model server stopped; the two-card block runs both servers.

| # | Runs | What |
|---|---|---|
| 0 | 1 | Station, end to end: the model server started cold, then one full Tears of Steel film without `--inject`, timed from the server's start to the job's exit |
| 1 | 10 min | Station: model server loaded and idle (energy, section 3.8) |
| 2 | 3 | Station: the excerpt (Tears of Steel 0–140 s), `--inject 20` |
| 3 | 5 | Station: the full Tears of Steel film, `--inject 40` (the headline Station row) |
| 4 | 1 + 1 | Station: the model-only baseline (`--fit off`, `--inject` as above) on the excerpt and on the full film |
| 5 | 3 + 1 | Station: Elephants Dream, then its model-only baseline ([heldout-protocol.md](heldout-protocol.md) section 3.2) |
| 6 | 1 | Station: Sintel (heldout-protocol section 6) |
| 7 | 10 min | Two cards: both model servers loaded and idle (energy) |
| 8 | 3 + 3 | Rush on the full film: with `--inject 40`, and without it (the denominator of the Bilingual R) |
| 9 | 3 | Bilingual (`enqueue --bilingual`, no `--inject`) on the full film |
| 10 | 3 | Queue of 4 full films, no `--inject`; in one of the three, a Station is taken offline mid-queue (section 3.7). Each card's memory peak is reported against 28,610 MiB (internal line 28,300 MiB) |
| 11 | 3 | TP=2: one configuration (the INT4 checkpoint at the Station's concurrency), full film, `--inject 40` |
| 12 | 1 | Offline check with packet capture (section 3.9), full film |
| 13 | 24 h | Both Stations (section 3.7). Each card's memory peak is reported against 28,610 MiB (internal line 28,300 MiB) |

- **Single runs.** The single runs of the table (rows 0, 4, 6 and 12, and the baseline in row 5) fall under "anything else": 1 run, labelled exploratory. The set checks of section 4 do not apply to them.
- **What a set is.** For the set checks of section 4, a set is the counted runs of one row that ran with `--inject`: row 2, row 3, the three Elephants Dream runs of row 5, the with-test runs of row 8, and row 11. Model-only baseline runs are reported against the gates but are not gated (section 6).
- The exact commands, environment variables and telemetry of every row are in `scripts/tag-runs.sh`. A first version is in the pre-registration commit; it is rehearsed on the B70 (with `REHEARSAL=1`, which refuses the held-out rows) and may change until the tag, and the tagged version is the one used. It must:
  - log each attempt's command line, environment and start time before the attempt starts;
  - set `GAPCASTER_COMMIT` from `git rev-parse HEAD`, refuse to start if `git status --porcelain` is not empty, write the image digest from `docker inspect` into every run folder, and refuse to start if the commit or the image differs from the tag's;
  - log each `gapcaster run` process's start and exit (its start-to-exit wall time) and each queue's start and exit;
  - read the servers' prefix-cache counters before and after each run (section 3.2) and make the device checks of section 3.6;
  - write the planned start and end of the 24-hour run (row 13) before it starts.
- On the tag, the script fixes the settings that decide the commands (the round folder, the retry cap, the GPU compiler cache, the idle time) and records them, with the CPU sets and the queue's stop time, in the round's record, so a logged command can be checked against the command the tagged script writes. An attempt whose logged command differs from that is void. A void is recorded with `scripts/tag-runs.sh void N REASON`, which appends a void line (attempt, row, time, reason) to the attempts log before the attempt's run folder is opened; the script then repeats the attempt. The end line already shows the attempt's exit code, so a void may rest only on the logged command, which any reader can check in the published log. Reruns otherwise follow heldout-protocol section 4.
- The tag `stage2-rc1` is never moved, deleted or re-created. A later freeze gets a new name. Its commit SHA is given in a dated amendment before Elephants Dream is first read.
- The NUMA binding comparison of section 3.7 is not repeated on the tag: the exploratory result of R12 stands (section 10).

### 3.4 "On one Arc Pro B70"

- The 60-second and 30 GB promises are judged only on the **Station row**:
  - card 0, with its server's CPU threads on NUMA node 0 and memory on socket 0;
  - the other card's model server stopped;
  - evidence that the run used card 0 only (section 3.6).
- The speed and the card memory for that row come from the same run.
- Page 11 stated the 30 GB promise for overnight-queue mode. A queue runs each film as one job on one Station, so the promise is judged on the Station row, and each card's peak is also reported for the queue (row 10) and the 24-hour run (row 13).
- A Station uses one card and one CPU socket. Kokoro, shot detection and ffmpeg run on the socket's cores.
- Two-card numbers (Rush, Queue, Bilingual, TP=2) are never reported as single-card numbers. A single-card speed never shares a sentence with a two-card number.

### 3.5 Card memory

- Each card is sampled once per second for the whole run with `xpu-smi dump --device N --metrics 18`, one process per card. The peak is the largest sample.
- 30 GB is read as decimal: 30 GB = 28,610 MiB. The internal line is a peak of at most 28,300 MiB, measured with every model the run uses loaded: vLLM, OpenVINO Whisper on the card, and Kokoro if it runs on the card.
- The other card is sampled as well, and its peak is reported.

### 3.6 Evidence that a Station used one card

- The Station's server and GapCaster both run with `ZE_AFFINITY_MASK=0` and `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1`.
- Preferred evidence: the containers can see only card 0's device nodes (`--device`, without `--privileged`).
- If the host does not allow that, these three checks are recorded for every Station run instead:
  - `torch.xpu.device_count() == 1` inside the GapCaster container, with the run's environment;
  - OpenVINO lists one GPU, in the same container and environment;
  - the other card's memory stays at its idle level throughout the run.
- The preferred evidence is tried once before the tag. Which kind of evidence the tag runs use is recorded with them.

### 3.7 Two cards (Studio)

- **How Studio numbers are written.** Every Studio number is written as *Studio = 2 × Station × measured scaling efficiency*. Scaling efficiency is the Studio's content minutes per wall minute divided by twice the Station's, with the same films, code and flags. The Studio's rate is `queue_summary.json`'s `content_minutes_per_wall_minute` (row 10). The Station's rate is the full film's content minutes over the median start-to-exit wall time of row 3's runs minus each run's injected-error test (`stages.injected_error_test`), since the queue runs without the test. Row 3 runs at 32 requests at once, while the queue runs each Station's job at 16 (as in R14–R16), so the measured efficiency includes that difference.
- **Wall time.** A run's wall time is the start-to-exit time of its `gapcaster run` process, as logged by `scripts/tag-runs.sh`. Medians over a row's counted runs are compared.
- **Rush.** Rush and Station are compared on wall time for the same film with the same code: row 8's runs with `--inject 40` against row 3's runs, with the injected-error test included in both. The full film decides; the excerpt is for reference only.
  - Rush at most 0.67 × Station time: Rush is presented as a lead mode.
  - 0.67–0.85 ×: Rush is reported at its measured ratio.
  - Above 0.85 ×: Rush is not called faster, and only throughput is claimed for two cards.
- **Bilingual.** R is the wall time of a Bilingual job on two cards divided by the wall time of an English-only Rush on two cards, with the same film, code and flags: the median `wall_seconds` of row 9's queue summaries over the median wall time of row 8's runs without `--inject`. The Bilingual-to-Station ratio is given as well, against row 0's job wall time (the end-to-end run without the test, its server start excluded). The phrase "about the time of one language" is used only if R ≤ 1.15. Otherwise R is given as measured.
- **TP=2 comparison.** Every TP=2 row uses the same code and the same concurrency as the Station and Rush rows it is compared with, and every row has prefix caching off.
- **A Station taken offline mid-queue.** One Station's server is stopped with `docker stop` partway through a queue and started again later. The result is reported as *one station taken offline mid-queue; work moved to the other; N jobs failed*. This is a graceful stop and is not described as a fault.
- **NUMA binding.** A Station was run bound to its own socket, bound to the other socket, and unbound (R12, exploratory: 2, 2 and 1 runs). A speed-up from binding is claimed only if it is measured; a small difference is reported as "measured, difference Y%". The comparison is not repeated on the tag.
- **24-hour run.** Both Stations run for 24 hours. If time runs short, at least 8 hours, labelled as such. The planned start and end are written down before the run. It is stopped early only for an infrastructure or schedule reason, recorded with its time before drift and failures are computed.
  - The unique CC BY content is about 45 minutes, so the films loop. The results list how many times each film ran.
  - Reported: sustained content minutes per wall minute (also as content hours per day), Wh per content minute for both cards and both CPU packages (section 3.8), failures and restarts, the drift between the first and the last hour, prefix-cache hits (must be 0), and whether the OpenVINO cache was used.

### 3.8 Energy

- **Headline: both cards and both CPU packages.** This is not the whole machine (see the last bullet).
  - Each card's power draw (`power.draw`, card domain, which xpu-smi computes from the card's own energy counter) is sampled once per second with `xpu-smi dump --device N --metrics 1,18 --interval 1 --date` and integrated over the phase.
  - xpu-smi's cumulative counter (`energy.consumed`) reads N/A on this host, and `energy_consumed_j` from `xpu-smi stats -j` covers only that command's own short sampling window, so neither is used.
  - Both CPU packages are read from RAPL every 2 seconds, with counter wrap corrected. The two DRAM domains are reported beside them and are not added to the headline.
  - The result is reported as Wh per content minute, computed by `scripts/energy.py` from the logs and the marked start and end of each phase.
  - A phase is one `gapcaster run` process from start to exit, or one queue from start to exit. In a run with `--inject` the injected-error test is inside the phase, and the figure is labelled "test included".
  - If the card samples or the RAPL readings cover less than 95% of a phase, its energy is reported as missing, not as a smaller number (`scripts/energy.py` does this).
  - For the Station row, card 0's own Wh per content minute is reported as well. It answers the Stage I promise of energy per content minute measured with xpu-smi.
  - A Bilingual job (row 9) is reported per content minute of the film, for two languages: its content is the film's length once, not once per language.
- **Secondary: net energy.** The "models loaded, idle" draw, measured for 10 minutes for the Station (row 1) and for both servers (row 7), is subtracted. TP=2 has no idle row, so it gets no net figure.
- In single-card mode the other card still draws power, so the figure for both cards and both CPU packages is the fair comparison between modes.
- Not measured: disks, network, fans, power-supply losses and everything else outside the cards and the CPU packages. No wall-socket meter is used. Upper bounds computed from rated power are not published.

### 3.9 Offline check

- The vLLM and GapCaster containers sit on an internal Docker network (`docker network create --internal`). The vLLM container sets `VLLM_NO_USAGE_STATS=1`, `DO_NOT_TRACK=1`, `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`. The GapCaster container sets none of them, so the capture tests GapCaster's own behaviour (as in R13 and R16).
- Packets are captured read-only with tcpdump in two places: on the bridge interface, and inside each container's network namespace through `nsenter -n`. The second capture is needed because Docker's embedded DNS resolver is visible only inside the container. Every packet to a non-local destination and every external DNS query is recorded. The host firewall is not changed.
- The outside-reachability probe (three requests that must fail) runs in a separate container before the captures start, so its own attempts are not counted. The GapCaster job container waits 5 seconds before it starts work, and the vLLM container starts its server 5 seconds after the container starts (`sleep 5` at its entry point), so the capture inside each is already running.
- The captures are analysed with `scripts/pcap_check.py`. A packet counts as non-local if its destination is not loopback, not the internal network's subnet, not link-local, multicast or broadcast. Every DNS query is listed by name, over UDP or TCP: any packet on port 53, and any packet to or from Docker's embedded resolver (127.0.0.11) on any port, because Docker redirects that port. DNS packets whose question cannot be decoded are counted. A capture with a link type the script cannot decode, or with no IP packet, is an error, not a clean result.
- The claim *0 packets to non-local destinations and 0 external DNS queries were observed from the GapCaster and vLLM containers during the offline-check runs* is made only after this capture, and only for the runs captured on the internal network, which are listed with the results. It is never attached to the runs on the host network.
- On the B70 path (OpenVINO Whisper, PyTorch Kokoro), models are read from the local Hugging Face cache (`gapcaster/hub.py`). `gapcaster prepare` fetches everything once beforehand (`gapcaster/prepare.py`), including spaCy's English model, which Kokoro's English phonemizer would otherwise download mid-run. A run checks for that model before it loads Kokoro and stops with a message if it is missing (`prepare.require_spacy`). The model server reads its checkpoint from a local folder.

## 4. Quality gates

From the first push until the tag, a change to the configuration (a server, a flag or a code change) is adopted only if its runs pass every gate below. The defaults at the first push had not yet been run against the gates listed at the end of section 10; those gates are first applied in the rehearsal or on the tag, and change nothing there. On `stage2-rc1`, gate outcomes are reported as passed or not passed and never change a default, a flag, the tag or the run order: every row of section 3.3, Elephants Dream included, runs on the tag whatever earlier rows show. The gates are checked per run. The hard-set and attribute-set gates are also checked over each set of runs as defined in section 3.3 (the counted runs of one row that ran with `--inject`). A failed gate is reported, not hidden.

| Gate | Threshold | Checked with |
|---|---|---|
| Fit | every placed line fits | `placed_and_fitting == placed` (`overflow_lines == 0`) |
| Detected dialogue | 0.0 s | `ad_overlap_with_detected_dialogue_s` |
| Official subtitles, 140-second excerpt | ≤0.4 s | `ad_overlap_with_reference_subtitles_s` with the official `TOS-en.srt` |
| Verifier, easy set | every case caught | `injected_error_test.easy` |
| Verifier, hard set and attribute set | in each set, at most m(n) cases missed in a run, where n is the number planted in that set in that run. Each set of runs planned in section 3.3 also misses at most m(N) in all, where N is the number planted over those runs. m is defined below the notes. A set with nothing planted is reported as "none planted" and is not gated | `injected_error_test.hard`, `injected_error_test.attribute` |
| Verifier, false alarms | ≤1 on the 140-second excerpt; on full films reported, not gated (see the notes) | `injected_error_test.false_alarms_on_clean_lines` |
| Shot facts parse as JSON | 25/25 on the excerpt; every shot on any other film | shots in `script.json` without `facts.parse_error` |
| Content canary | 0 rejected replies and 0 server recoveries | `llm_with_injected_test` (`llm` when the test did not run) |
| Frame check | no new errors | see the notes below |

Notes:

- A missing verdict counts as not caught: a case is caught only by a parsable `"supported": false` verdict. `verdict_missing` is reported beside the catches.
- A counted run without injected-error results (for example a run that failed before the test) is reported as "no results" and fails the per-run verifier gates. The set check is then reported as not passed, with the number of runs that have results (n of N), and m is also given over the runs that have results.
- **Frame check.** As in the Stage I check of the excerpt (`eval/spotcheck_tears_of_steel_0-140.csv`: 13 accurate, 4 minor, 0 wrong), each placed line is marked accurate, minor or wrong against one frame. "No new errors" means no line is marked wrong. This check is AI-assisted. The human judgement of accuracy comes from the describers' marks in the trials (section 8).
  - **Frame.** `ffmpeg -ss <mid> -i clip.mp4 -frames:v 1 <line id>.png`, where `<mid>` is the line's start plus half its duration, from the run's own `clip.mp4`.
  - **Marker.** Claude (Anthropic, model `claude-opus-5-5`), given the frame and this prompt, one line at a time: *This is one line of audio description and one frame from the moment it plays (at {mid} s; the line plays from {start} s to {end} s). Line: "{text}". Judge only whether what the line says matches the picture, not its style. Mark it accurate if everything it says can be seen in this frame or fits it, and nothing misleads; minor if it is mostly right but one detail is imprecise (a colour, count or position, an inconsistent name, too vague); wrong if at least one thing does not match the picture or would mislead (something not on screen, the wrong character or gender, who did what reversed, a guess about thoughts or what happens next stated as fact). If you are unsure between two marks, choose the more severe. Reply with the mark, then one sentence giving the reason.* One call per line, at temperature 0. The first reply that starts with a valid mark is final; an unparsable reply is retried at most twice; every call, retries included, is logged and published.
  - **Published:** every mark, with the line ID, the frame time and the reason.
  - **Scope.** On the tag it covers every placed line of three runs: the first excerpt run, the first counted full Tears of Steel Station run and the first counted Elephants Dream run. For every other run this gate is reported as "not checked". The draft of this file in commit 29030f3 applied it to every run; on 13 November 2026, before the tag, it was narrowed to these three runs, because marking every placed line of every tag run (more than a thousand lines) does not fit the time available.
- **False alarms on full films.** On a full film, the number of clean pool lines the verifier flags as unsupported is reported but not gated. That count mixes real errors in the draft with false alarms (section 5.5), and telling them apart takes a person. In the exploratory full-film runs on the current server image it was 1 to 7 of 40 in every run of R4–R15 (read afterwards from the runs' `script.json`; [RESULTS-B70.md](RESULTS-B70.md) lists them), and 5 of 40 in the Stage I full film, so a limit of 1 would fail almost every full-film run without saying which kind of flag it caught. This was decided on 13 November 2026, after those runs were seen and before Elephants Dream was first read. On the excerpt the limit of 1 stays: the Stage I and X2 excerpt runs had 1, 0, 0 and 1.
- **Full-film subtitle promise.** The promise of at most 0.25 s per content minute (section 2.4) is a promise check, not one of the gates above. It is reported for every full-film run that has official subtitles.

**Threshold for the hard and attribute sets.**

- m(n) is the smallest number of misses that a run with the reference miss rate goes above with a probability of at most 5% (binomial, n cases). The reference miss rates are the pooled rates of the 11 full-film Tears of Steel runs of R14 and R15, the only rounds that had run all three sets when this rule was chosen (R17, run after it, is listed in section 10): hard set, 41 missed of 440 planted (9.3%); attribute set, 9 missed of 157 (5.7%). Those 11 runs include the model-only baseline and the two Rush runs. Without the baseline the hard-set rate is 35/400, which gives the same m(40) = 7 but set limits of 104/120 and 176/200.
- Hard set, m(n): 1 for n = 1–4; 2 for 5–9; 3 for 10–15; 4 for 16–22; 5 for 23–29; 6 for 30–36; 7 for 37–44; 8 for 45–52; 9 for 53–60; 10 for 61–68; 11 for 69–76; 12 for 77–84; 13 for 85–93; 14 for 94–101; 15 for 102–110; 16 for 111–118; 17 for 119–127; 18 for 128–136; 19 for 137–145; 20 for 146–154; 21 for 155–162; 22 for 163–171; 23 for 172–180; 24 for 181–189; 25 for 190–199; 26 for 200. A run with 40 hard cases passes with at least 33 caught. Three such runs pass as a set with at least 103 caught of 120, and five with at least 174 of 200.
- Attribute set, m(n): 1 for n = 1–6; 2 for 7–14; 3 for 15–24; 4 for 25–35; 5 for 36–46; 6 for 47–58; 7 for 59–70; 8 for 71–83; 9 for 84–96; 10 for 97–109; 11 for 110–122; 12 for 123–136; 13 for 137–149; 14 for 150–163; 15 for 164–177; 16 for 178–191; 17 for 192–200.
- The thresholds are applied to the numbers actually planted. On Elephants Dream these may be lower than on Tears of Steel: the pool is the first 40 placed lines, and an attribute case needs a colour, count, side or posture word. Elephants Dream has no cast sheet, so a hard case that reaches the character kind and finds none of its six names and labels moves on to the neighbour kind (section 5.2). In the runs whose counts by kind are recorded (the B70 smoke test, X2, and the Stage I excerpt and full film), the neighbour kind was caught in 60 of 62 cases and the character kind in 9 of 9 (counted here), so the change of mix is not expected to make the set much easier or harder. `by_kind` shows the mix.
- **Disclosure.** This rule was chosen on 13 November 2026, after the exploratory, in-sample Tears of Steel runs of section 10 had been seen and before Elephants Dream was first read. It is not changed afterwards. It replaces the threshold written before the Stage II runs, under which each set catches at least planted − 1.
  - The hard set met that earlier threshold in 2 of the 11 runs of R14 and R15. It met it in 5 of the 52 full-film runs with the current checkpoint and server image (R4–R15, including Rush, TP=2 INT4, the offline run and the model-only baseline; FP8 rows excluded). Their hard-set results come from the round notes and, for R9 and R12, whose notes do not record them, from the runs' `script.json`, read afterwards; [RESULTS-B70.md](RESULTS-B70.md) lists all 52. The attribute set met it in 10 of 11. Counted here.
  - At the reference miss rate, a run with 40 hard cases meets the earlier threshold with a probability of about 10%, and three such runs all meet it with a probability of about 0.1% (computed here). That threshold would therefore fail the held-out runs even if the verifier worked exactly as on Tears of Steel.
  - The new rule is met by every run of R14 and R15 in both sets, by all 52 hard-set results of R4–R15 (from 33/40 to 40/40) and by the three excerpt runs of X2. It is also met by each three-run set of one configuration in R4, R6, R8 and R15; the closest was R15's serial runs, 104 caught of 120 against at least 103 (computed here).
  - Every run still reports its catches for each set (section 5.5) and whether it meets the earlier threshold, so a reader can apply either.
- **What it can detect** (binomial, computed here). At the reference rate, one run with 40 hard cases fails with a probability of about 3%. If the miss rate doubles, it fails with a probability of about 48%; if it triples, about 91%. Three such runs taken as a set fail with a probability of about 3%, 88% and nearly 100%. With both checks, a three-run configuration like those in development fails the hard gate somewhere (in one run or as a set) about 9% of the time, and a five-run set about 15%. The attribute set plants about 13–18 cases a run on Tears of Steel, so it shows only large drops: three runs of 15 cases fail as a set with a probability of about 41% when the miss rate doubles. Over the 52 hard-set results of R4–R15, the misses vary from run to run no more than binomial sampling predicts (variance 3.09, against 3.54 at their pooled miss rate of 9.8%), so a difference of one or two cases between runs is noise.
- This gate checks for a drop against development. It does not show that the verifier catches real errors: the planted errors are easier to catch than real perception errors (section 5, Limits).

## 5. Injected-error test

The test runs with `--inject N` (`gapcaster/inject.py`) and works on English narration only. It is not counted in the processing time.

- **Runs.** N is 20 on the 140-second excerpt, which is more than its placed lines, so every line is used. N is 40 on full films, which uses the first 40 placed lines.
- **Pool.** The first N placed lines, in film order.
- **Facts.** Each case is checked against the facts the verifier used for the original line: the shots on screen while it plays (`verify_shots`), plus any on-screen text it was asked to read.
- **Cases per line.** Pool line *i* (counting from 0) gets one easy case, at most one hard case and at most one attribute case.
- **Checking.** Each corrupted line gets one verifier call (`prompts.VERIFY`, temperature 0, at most 120 tokens), at the run's concurrency. A case is caught when the reply is a parsable `"supported": false`.

### 5.1 Easy set (`inject.easy`)

- If *i* mod 3 = 1 and the line contains one of the `SWAPS` strings, the first pair in list order whose left side appears in the line is swapped, once.
- Otherwise `ADDS[i mod 5]` is appended to the line.
- `ADDS`: ", holding a red umbrella"; " as rain falls"; " in a crowded train station"; ". A sign reads EXIT"; " beside a white horse".
- `SWAPS`: Thom → Celia; Celia → Thom; the sniper → the old man; the old man → the sniper; The sniper → The old man; The old man → The sniper; " man" → " woman"; " woman" → " man".
- Matching is by substring, so " man" also matches inside a longer word (" many" becomes " womany"); such a case is trivially caught. The code is left as it is, so that the easy set stays comparable with earlier runs.

### 5.2 Hard set (`inject.hard`): plausible in-film errors

The kinds are tried in a fixed rotation that starts at *i* mod 4: noun, verb, character, neighbour. The first kind that applies is used.

- **noun, verb.** The target is the first noun (or verb) in the line, as tagged by spaCy `en_core_web_sm`, that is alphabetic, longer than 3 letters, not in a short list of abstract words, and has a candidate replacement. The replacement is a word with the same fine-grained tag taken from the `action` and `key` facts of *other* shots. It is never a word that appears in this line's facts. The pick is `same[(7·i) mod len(same)]`.
- **character.** The first six `SWAPS` pairs (names and cast labels).
- **neighbour.** The text of another placed line: two after, two before, three after or three before, taking the first that exists and differs from the line. This is a timing error.

### 5.3 Attribute set (`inject.attribute`)

One colour, count, side or posture word is changed in an otherwise unchanged line. The kinds are tried in a fixed rotation that starts at *i* mod 4: colour, count, side, posture. The new word must not appear in this line's facts.

- **colour.** `COLOURS` = red, blue, green, yellow, white, black, orange, purple, grey, brown, pink, silver. The colour is the first entry of this list that the line contains as a whole word, in any case. It is replaced by `COLOURS[(index + k + i) mod 12]` for k = 1, 2, …, 11, taking the first that differs from it and is not in the facts. If no replacement qualifies, the next colour the line contains is tried.
- **count** (`ATTRIBUTE_SWAPS["count"]`): one → two, two → three, three → two, four → two, five → three, both → neither.
- **side**: left → right, right → left.
- **posture**: sits → stands, sit → stand, sitting → standing, seated → standing, stands → sits, stand → sit, standing → sitting, kneels → stands, kneeling → standing, lies → sits, lying → sitting, crouches → stands, crouching → standing.
- For count, side and posture, the first entry (in the order above) whose word is in the line and whose replacement is not in the facts is used.
- Only the first occurrence is changed, and a capital first letter is kept.

### 5.4 Fixed lists, no seed

- Every choice depends only on the line, its index and the facts, so the same draft always gives the same cases. There is no random seed.
- The lists above are not changed for the held-out film.
- The names in `SWAPS` come from the Tears of Steel cast, and Elephants Dream runs without a cast sheet, so the character kind may apply less often on Elephants Dream. The six pairs it uses also include labels that a description by appearance can produce ("the old man", "the sniper"), so how often it applies cannot be known before the tag. `by_kind` reports the actual mix.

### 5.5 What is reported (`metrics.injected_error_test`)

- For each set: cases planted, cases caught and the catch rate.
- `by_kind` for the hard and attribute sets.
- `false_alarms_on_clean_lines`: pool lines the verifier flagged as unsupported before any corruption. Some of these flag real errors rather than false alarms.
- `verdict_missing`.
- Every case, with the original line, the corrupted line and whether it was caught.

The three sets are reported side by side. The attribute set is kept separate so that the easy and hard numbers stay comparable with earlier runs.

**Limits.** The substitute words never appear in the shot facts, so these errors are easier to catch than real perception errors. The verifier checks lines against facts written by the same model, so an error already in the facts is not caught by this test.

## 6. Model-only baseline (`--fit off`)

The baseline (`pipeline.Writer.run` and `pipeline.make_writer`) shows what the model writes without the fit loop.

**What stays the same as a normal run:** the shot facts, the dialogue map, the silences, the writing prompt and the verifier.

**What changes:**

- For each silence, the model's first line is placed as written, at 1.0× speed, at the start of the silence, or 0.8 s after the previous line if that ends later. It is placed even if it is too long.
- A silence left with less than 1.1 s is skipped, as in a normal run.
- There is no repeat filter, text gate, style gate, speed ladder or rewrite.
- An overflowing line is flagged "overflows its silence by X s" and has the status `overflow`.
- Writing is always serial, because an overflowing line can push into the next silence.

**Reported** side by side with GapCaster runs of the same film:

- lines placed, `overflow_lines` and `overflow_seconds`;
- `ad_overlap_with_detected_dialogue_s`;
- `ad_overlap_with_reference_subtitles_s` and the same per content minute, where official subtitles exist.

**Runs:** once each on the tag: on the excerpt, on the full Tears of Steel film and on Elephants Dream (section 3.3).

## 7. Writing modes

There are two writing modes (`pipeline.write_lines`):

- **Serial** (`--serial-write`) is one loop over all silences in film order (`Writer.run`):
  - each prompt sees the last three placed lines;
  - a line can push the next line's start;
  - on-screen text is read once, in the first silence that offers it;
  - a draft that repeats one of the last two placed lines is dropped.
- **Parallel chains** is the default whenever all three hold: the model is an OpenAI-compatible server, `--concurrency` is above 1, and `--fit` is on.
  - The silences are split into chains (`pipeline.chains`).
  - The chains are written at the same time: at most `--write-workers` (default 16) and at most `--concurrency` of them at once.
  - Lines inside a chain are written serially, and the chains are then joined in film order.
- The model-only baseline and the in-process MLX backend always write serially.

### 7.1 Why chains can be written independently

1. **Timing.** With `--fit on`, a line is placed only if it ends inside its silence, so the previous line never ends after that silence does. Take a silence that starts at least `breath` (0.8 s) after every earlier silence has ended. Nothing written before it can push its start, so it always starts at its own start, and it opens a new chain. Within a chain, lines are written serially as before.
2. **On-screen text.** Each piece of on-screen text is read once, in the first silence that offers it. `text_owners` gives each piece to the first chain that offers it in a silence that has shots and is at least 1.1 s long. For the first silence of a chain this matches the serial loop exactly. It can differ in one case: a later silence pushed below 1.1 s by the line before it. There, the serial loop would hand the text to a later chain.
3. **Repeats.** The serial loop drops a draft that repeats one of the last two placed lines, including lines of the previous chain. After joining, `needs_context` checks each chain's first drafts against the lines placed just before it. It looks only up to the chain's first two placed lines, because the repeat filter looks at the last two only. If the serial loop would have dropped one of those drafts, the whole chain is written again, serially, with those lines as context. The count is reported in `write_chains_rewritten_with_context`.

### 7.2 What is not the same

- In a chain that was not rewritten, the first prompts show "(none)" as the recent lines instead of the previous chain's last three lines, so the wording can differ.
- `tests/test_write.py::test_parallel_writing_matches_the_serial_loop` shows identical output only with a stand-in model whose replies do not depend on the recent lines.
- With the real model, writing is sampled (temperature 0.4, top-p 0.8), so two serial runs differ too.
- The equivalence argument therefore covers timing, text ownership and repeat filtering, not identical text. Whether quality holds is measured.

### 7.3 Adoption conditions

Each mode gets 3 runs on the same code, and medians are compared. Parallel chains stays the default only if all of these hold:

- every placed line fits, and the overlap with detected dialogue is 0.0 s;
- skipped repeats are at most the serial count + 1, and lines placed are at least the serial count − 1;
- for each injected-error set (easy, hard and attribute), the median catch rate of the parallel runs is at least the lowest catch rate of the serial runs. A catch rate is caught ÷ planted, because the number planted can differ from run to run, and a missing verdict counts as not caught (section 4). A tie passes.

Until round R15, the last condition read "within the run-to-run spread of the serial runs". In R15, two parallel runs caught more hard-set cases (37/40 and 39/40) than any serial run (34–35/40). Read literally, that wording would have rejected parallel chains for catching more errors, and the default would have gone back to serial writing (median 20.6 instead of 17.7 s per content minute). The other conditions only guard against a loss. So, after R15 was seen and before this file was first pushed, the condition was changed to "not below" and made exact as above. The median is used because this section compares medians. R15 also meets the stricter reading, in which every parallel run, not only the median, is at least the lowest serial run:

- hard set: lowest parallel run 35/40, against a lowest serial run of 34/40;
- attribute set: 12/13 against 12/13;
- easy set: 40/40 in all six runs.

With 3 runs a mode, this comparison is weak. The figures below were simulated here at the in-sample miss rates of section 4:

- two modes with the same catch rates pass the catch-rate condition about 73% of the time;
- under the earlier wording, they would have passed about 55% of the time when read by medians, and about 14% when every parallel run must lie inside the serial range;
- a mode whose miss rate is twice as high still passes about 13% of the time.

The comparison is therefore not repeated on the tag. Like every configuration, the tag's parallel runs are checked by the verifier gates of section 4, run by run and as a set, and are reported as passed or not passed.

If parallel chains fails, the default goes back to serial. This applies only to decisions before the tag; on the tag, gate outcomes change nothing (section 4).

Two further writing modes, "lookahead" and "speculative", were considered and not built. If they are added, the same conditions apply to them.

## 8. Human trials

The design and the analysis are fixed before any results come in.

### 8.1 Participants

- Taiwanese audio describers: target 6, over two rounds.
- Blind or low-vision listeners, by their own description: target 12, over two rounds.
- Sighted people with blindfolds are never used in place of blind listeners.
- The Stage I minimums are n ≥ 3 describers and n ≥ 5 listeners.
- The trials are run as product usability trials. They are not academic research and have had no ethics-committee (IRB) review. Nothing is recorded on video or audio.
- Every participant is 18 or older and gives written consent (by email or LINE, or by a text message after a phone call). Pay is a flat fee: NT$2,000 per describer and NT$800 per listener, paid in full on withdrawal.

### 8.2 Clips and narration

- **Clip A**: Tears of Steel 0:00–1:22. It has English dialogue and the official Traditional Chinese subtitles, and it comes from the development film.
- **Clip B**: Spring, 189.17–272.29 s (83.1 s) of the Wikimedia Commons copy (CC BY 4.0), with no dialogue. This is the listeners' main clip, and it is played first.
  - It was chosen on 13 November 2026 from the R15 Spring drafts: the 80–90 s window with the most draft lines and the least misdetected "speech" (5.5 s; Spring has none), with both ends on shot boundaries. That rule favours the draft, so it is stated here.
- The narration is in Traditional Chinese.
- **The raw drafts** are the R16 runs on commit 29030f3, on a Station on card 0 (no server on card 1), 16 requests at once (`--concurrency` 16, not the 32 of the tag's Station rows), parallel writing and the default voice `zf_001`, as recorded in each draft's `certificate.json`:
  - clip A: `gapcaster run tears_of_steel_720p.mov --cast configs/cast_tears_of_steel.yaml --ref-srt TOS-en.srt --start 0 --end 82.08 --lang zh-TW --dialogue-lang en`;
  - clip B: `gapcaster run spring_commons.webm --start 189.17 --end 272.29 --lang zh-TW --dialogue-lang en`.
  - The first complete run of each is used, without regenerating; its text is never written again. If the owner picks another voice by 12:00 on 16 November, only the R16 text is voiced again with that voice (no new writing): a line that no longer fits its silence is left to the describer and reported, and both versions are published. Round 2 reuses round 1's drafts.
- No clip-specific pronunciation or wording fix is made to the drafts during the trial. Pronunciation problems heard before round 1 are recorded for after the trial.

### 8.3 Describers

- Each clip is cut into two halves at the shot boundary nearest its middle that cuts no subtitle cue and no narration line: clip A at 42.083 s and clip B at 46.25 s, counted from the start of the clip. Clip A's dialogue is mostly in its first half; the counterbalancing below balances that. A rule based on dialogue density, considered first on 13 November, would have cut clip A at 25 s, leaving halves of 25 and 57 s, so it was dropped before any describer saw the clips.
- Each half's review page lists only that half's lines, and its narrated video plays only that half's narration (the other half's narration is silenced and its line audio left out), so a describer who edits one half first does not hear the draft of the half they later write from scratch.
- One half is written from scratch. The describer may use their own tools, and the start and finish times are recorded.
- The other half is edited from the GapCaster draft on the trial review page (`gapcaster review --pilot`). The page writes `pilot_log.json` with marks, session and per-line timers, edits, deletions and added lines.
- The marks judge factual accuracy against the picture only, not style:
  - **correct:** everything the line says can be seen at that moment, and nothing misleads (a line reworded only for style is still marked correct);
  - **minor error:** mostly right, but one detail is imprecise without misleading the listener (a colour, count or position; an inconsistent name for the same character; too vague);
  - **wrong:** at least one thing does not match the picture or would mislead (something not on screen, the wrong character or gender, who did what reversed, a guess about thoughts or what happens next stated as fact).
  - Something the draft leaves out is added as a new line, not marked on another line. When unsure, the describer picks the more severe mark.
- Which half gets which task, and which task comes first, is counterbalanced across describers.
- Each describer then gives three ratings on a 1–5 scale.

### 8.4 Listeners

- Each clip is played first without description, then with it.
  - Round 1 uses the raw draft.
  - Round 2 uses both the raw draft and the version approved by round-1 describers, in random order. The approved version takes each half from the first round-1 describer, in code order, who edited that half and allowed its reuse; the analysis names the code behind each half.
- Round 1 runs 18–24 November; round 2 runs 25–29 November (listeners 26–29 November).
- For each described version, the listener gives six ratings on a 1–5 scale: understanding; content; voice clarity; not talking over dialogue or important sounds; overall; whether they would watch again. Content and voice are rated separately. The version without description gets the understanding rating only.
- Each clip has one comprehension question, asked after the described version, about something only the picture shows. The questions are on the public trial page. Their answer keys and the judging rule were written on 13 November 2026 and are fixed by the SHA-256 of the key file, `680be9401b9cbdaf0a9894b9133d446b0656940dd8a8fc05273896b744bed6c4`; the key file is published with the analysis.
- Recruitment asks whether the listener understands English dialogue. The answer does not affect taking part, and clip A is analysed separately for the two groups.

### 8.5 Analysis

- **Per describer:**
  - minutes per content minute, from scratch versus editing;
  - the share of draft lines kept, edited and deleted, and the number of lines added;
  - the character edit distance from the draft to the final text;
  - the correctness marks;
  - the three ratings.
- **Per listener:** every rating and every comprehension answer.
- **Presentation:** medians, plus a dot plot with one dot per person, each dot labelled with its round. The main numbers pool both rounds, and round 2 is also listed on its own.
- The describers' correctness marks replace Stage I's AI-assisted frame check as the human check of accuracy.
- **Targets (Stage I), defined exactly:**
  - Describers: for each describer, editing time per content minute divided by from-scratch time per content minute, each pooled over both clips (the sum of the active seconds on the review page or the writing page, over the sum of the halves' content minutes). Target: the median over describers is at most 0.5 (n ≥ 3).
  - Listeners: for each listener, the mean of the overall ratings given to the raw draft, over clips A and B. Target: the median over listeners is at least 4 of 5 (n ≥ 5).
- **Fixed in advance:**
  - Describers who wrote with their own tools and timed themselves are marked as such, and the describer target is reported both with and without them.
  - A from-scratch script is never checked for fit, so the time comparison is conservative toward GapCaster.
  - The described version is always heard after the plain one, so a rise in understanding includes the effect of hearing the clip twice. "Would watch again" reflects interest in audio description in general and is not used to compare versions. The draft is compared with the approved version only in round 2's randomised data.
  - Round 2's approved version is made from round-1 describers' edited halves, and the code behind each half is reported.
  - How each listener listened (call, in person, or the web page) is reported as counts only.
  - Codes starting with T are tests and are excluded. Enrolled, completed and withdrawn are reported; a withdrawal is reported as a count only, because its answers are deleted.
  - Groups smaller than 3 are never shown on their own.
- **Freeze:** every trial number is frozen at 12:00 Taipei time on 30 November 2026, so the video, the slides and the README use the same n. The slides' and README's text is frozen at 12:00 on 2 December 2026.

### 8.6 Honesty rules

- The actual n is always reported, with per-person values under a code.
- No significance tests are run, and the word "validated" is not used.
- n is never estimated. If an n falls short, the result is reported with its actual n and the target is marked not met.
- Quotes are never invented. A quote is published only with the person's written consent, sentence by sentence.

## 9. Conditional parts: not used unless their own checks pass

Each part below is used only if it passes its own check. When one is used, results are shown with it and without it, side by side, so it never replaces a number after the fact.

- **Frame-based verifier ("pixel self-check", `--verify-frames`).** The verifier would look at frames at 25%, 50% and 75% of the time a line actually plays. **Not built for Stage II.**
- **AST ear.** An Audio Spectrogram Transformer, run with OpenVINO on the card in flag mode only, would listen for a voice under each line, aiming at the full-film subtitle promise. **Not built for Stage II.**
- If either is built before the tag, its adoption rule is added here as a dated amendment before the tag. After the tag it can be reported only as a later commit, never as a held-out result.
- **Speech mask: not used.** A speech mask would be a dialogue map that also uses a film's own music-and-effects track, which has no dialogue.
  - Tears of Steel's official music-and-effects file (`TOS_MUSIC+FX_NO_DIALOGUE.aif`) has no clear CC BY licence: the `copyright.txt` published with the Tears of Steel downloads does not say whether it falls under the CC BY-ND 3.0 of the separately released soundtrack. It is therefore not used, and the CC BY-ND soundtrack is never used.
  - The only candidate for Elephants Dream was `ED-ME-5.1-DVD.ac3`. On 13 November 2026, before the tag, it was decided not to use it, for four reasons:
    - its licence is unconfirmed: CC BY 2.5 or CC BY-NC-ND 2.5 (the reasons for both are in [`heldout/MANIFEST.json`](../heldout/MANIFEST.json));
    - no official source says it holds no dialogue;
    - its timing against `ED_1024.avi` is not documented;
    - with no usable music-and-effects track for Tears of Steel, a method fixed before the tag could not have been tried on any film before its first use on the held-out film, so its error would be unknown.
  - The file had been downloaded and hashed on 13 November 2026 with the other held-out files, as heldout-protocol section 2.1 allows. It was deleted the same day without being read by any program; its hash stays in the manifest as the record.
  - No speech-mask method is implemented. Elephants Dream is therefore reported without a speech mask. Its only timing measure is the overlap with detected dialogue, which is an internal consistency check, not an independent one (section 2.4). The independent check against official subtitles, on a film not used in development, comes from Sintel (heldout-protocol section 6).
- **Decoding on the card's media engines.** It is used only if it runs in the production app container, its shot list differs from the CPU path by at most 1 frame, and it lowers CPU time. Otherwise decoding is reported as running on the Xeon.
- **Not done at all:** a second model from another vendor as a reviewer, and any comparison with a third-party text description of Elephants Dream.

## 10. Status at the first push (after round R17)

Everything below is on Tears of Steel, and therefore in-sample, except the Spring drafts in the Traditional Chinese row. "Exploratory" means fewer runs than section 3.3 requires. The 5-run and 3-run sets are made on the `stage2-rc1` tag. Round labels (R4, R10, R15, …) refer to [RESULTS-B70.md](RESULTS-B70.md).

- The rounds up to R3 ran the Stage I code (commit 9f0dd71). From R4 to R15, every B70 round ran a build that was not a commit or tag.
- R15's code equals commit 29030f3 apart from comments and one later change in `media.py`: the video copy now selects streams by their absolute index, a fix for files with cover art. For Tears of Steel (video stream 0, audio stream 1) it selects the same streams.
- Rounds R16 and R17 (13 November 2026) ran commits 29030f3 and 40d9796, in a fresh `gapcaster-app:2` container per film, with `GAPCASTER_COMMIT`, `GAPCASTER_IMAGE` and `GAPCASTER_CHECKPOINT` set. R16 is the first round to use the methods of sections 3.8 (energy) and 3.9 (packet capture), and a same-build Bilingual R. Both ran before this file was first pushed, and the rows below include their results. The methods of sections 3.8 and 3.9 were written while R16 ran: the energy method after finding that xpu-smi's cumulative counter reads N/A on this host, and the capture details from R16's harness.
- None of these numbers is pooled with the tag runs (section 3.3).

The exploratory rounds do not yet follow several rules of this file, which apply to the tag runs:

- Section 2: there is no `results/` folder yet. Published numbers link to [RESULTS-B70.md](RESULTS-B70.md), which copies the notes written after each round.
- Section 2.7: the R15 runs did not set `GAPCASTER_CHECKPOINT`, `GAPCASTER_IMAGE` and `GAPCASTER_COMMIT` (R16 and R17 set them).
- Section 3.2: no round after X0 recorded the servers' prefix-cache counters (R16 and R17 do not either).
- Section 3.3: the five v0.33.0 films of R4 and R5, which ran two revisions of the canary, are reported together in one row (README; RESULTS-B70.md, R6). R4–R15 ran builds that were not commits.
- Section 3.6: the device checks inside the GapCaster container (`torch.xpu.device_count()`, OpenVINO's device list) were made in R7 only. R15's evidence that a Station used one card is the other card's memory trace.
- Section 3.7: Studio numbers are given as measured wall clocks, speeds and ratios, not in the form *Studio = 2 × Station × measured scaling efficiency*. R16's walls and energy phases are the harness's `docker run` times, container start and stop included, not the process times of sections 3.7 and 3.8.

| Item | Status |
|---|---|
| Station server | Upstream vLLM XPU image v0.33.0 with RedHatAI/Qwen3.8-27B-INT4 on one card. Intel llm-scaler-vllm 1.5 is the fallback. The tag fixes the final choice. |
| Station speed and card memory (one card) | Three full-film runs that meet section 3.4 (R15): card 0 only, no model server on card 1, parallel writing, 32 requests at once, writing capped at 16, per job with the model server resident. 16.9, 17.7 and 17.8 s per content minute (median 17.7). Card 0 peaked at 24,890, 25,644 and 25,644 MiB in those same three runs, from the round's once-a-second memory log, cut afterwards at each job log's creation and last-write times (these values are not in the round notes); card 1 stayed at 44 MiB. Speed and memory therefore come from the same run, as section 3.4 requires; the device checks of section 3.6 were not repeated (above). The round's highest card-0 sample, 25,732 MiB, came later, during the Bilingual queue on two cards. Exploratory: three runs, not the five of a headline number, and not on the tag. **On commits, in a fresh container per film (as the tag runs are; the tag also keeps the GPU compiler cache, as R17's warm runs did): five one-card Station runs on the host network took 19.6, 18.2, 18.3, 18.2 and 17.6 s per content minute (R16, R17); the two offline films, 18.5 and 18.6 s, fall inside that range.** R16's station-a, the 19.6 s run, overlapped a 90 s download and hash of a 1.17 GB held-out file on the same host (03:15:35–03:17:09 UTC); its effect was not measured. R16 and R17 point to the GPU compiler cache, which a fresh container starts without: keeping it on the host (R17) shortened the dialogue map and shot detection by about 2 s each, but model loading stayed at about 13 s against 7.8 s in R14's long-lived container (R14's station-c16, from that round's harness summary, read afterwards), which is not explained yet. Earlier one-card rows (R10, R14) had card 1's server loaded but idle and do not meet section 3.4. |
| Full-film subtitle promise (section 2.4) | Not met in every run: 3 of the 6 one-card runs of R15 were over 3.06 s (3.48, 3.23 and 3.12 s; range 1.67–3.48 s, 0.14–0.28 s per content minute). One of the three over it used parallel writing, the default. |
| End to end (section 3.1) | One run (R15): 287 s from starting the model server to the finished film (server 65 s, film 218.5 s, and about 3.5 s outside both: starting the server container, the health-check poll, starting the job and writing its outputs), about 23.4 s per content minute; card 0 only, no injected-error test. Card 0 peaked at 24,890 MiB over that whole window, server start included. |
| Evidence that a Station used one card | The fallback checks of section 3.6, not the preferred device-node check: the containers were given all of `/dev/dri`, and the model servers ran with `--privileged`. Card 1 stayed at 44 MiB with no server on it while card 0 worked (R15; also X2). `ZE_AFFINITY_MASK` confined both OpenVINO and PyTorch to the chosen card (R7; not checked again since). |
| Rush | Exploratory, two cards, two runs (R14), with the fixed-thread voice pool and the writing cap: 13.1 and 13.6 s per content minute. In the same round, one Station took 18.5 s at 16 requests at once and 17.8 s at 32 (card 1's server loaded but idle). On processing time, Rush takes 0.71–0.76 of the Station's time (computed here), which falls in section 3.7's 0.67–0.85 band: Rush is reported at its measured ratio and not as a lead mode. Wall times were not compared. The earlier build of R11 gave 15.9 and 17.0 s. **R16, same commit and flags, no injected-error test:** Rush 176 and 168 s against one Station's 243 and 226 s (fresh containers, card 1's server stopped for the Station runs): 0.73 of the Station's wall time (computed here), in the 0.67–0.85 band. |
| TP=2 comparison | Exploratory, two cards, one run per row (R11), with the R11 build. Not run again with the fixed-thread voice pool and the writing cap. |
| Two Stations, each running one full film at the same time | Exploratory paired runs on two cards, started side by side by a benchmark script (R7, R9, R10). |
| Queue (`gapcaster queue`, at least 4 films) | One run on two cards (R14): 4 full films, 0 failed, 488 s, 6.02 content minutes per wall-clock minute including the interruption below. The queued films ran without the injected-error test. |
| One Station taken offline mid-queue | In the same run (R14): card 1's server was stopped with `docker stop` 120 s in, and its watchdog started it again 50 s later. One station taken offline mid-queue; work moved to the other; 0 jobs failed. The film on card 1 moved 17 calls to card 0's server. |
| The fixed-thread Kokoro pool and the cap of 16 chains written at once (`--write-workers`) | Measured on one Station and in Rush (R14) and in the one-card runs of R15. On a Station on one card at 16 requests at once, writing took 37.2 s (34.1 s before, R11). In Rush on two cards, writing took 24.1 and 33.6 s (60.1 and 66.9 s before, R11). Not measured on TP=2. |
| Bilingual R | Exploratory, one run on two cards (R15): both languages done in 245 s, 0 failed. R ≈ 1.29 against an English-only Rush of about 190 s from R14, above 1.15, so "about the time of one language" is not used. The denominator comes from a different build, and its wall clocks include the injected-error test, which the Bilingual jobs did not run; a same-build, same-flags R is measured first in R16. One Station did the English film alone in about 218 s (R15, one card). The round notes give the Bilingual-to-Station ratio as 1.12. **R16, same commit and flags, no injected-error test, two runs:** Bilingual 249 and 254 s against an English-only Rush of 176 and 168 s, both the harness's `docker run` wall clocks: **R = 1.46** (medians, computed here; 1.45–1.48 depending on the clock: with the queues' own `wall_seconds`, 247.7 and 252.7 s, it is 1.45), above 1.15. Bilingual-to-Station ratio 1.07 (against R16's Station runs of 243 and 226 s). |
| NUMA binding comparison | Exploratory (R12): job on the card's socket 17.6 and 18.0 s per content minute, on the other socket 18.1 and 18.2, unpinned 18.2. Measured, difference within 3%; no speed-up from binding is claimed. 2, 2 and 1 runs, not 3 each. This result stands; the comparison is not repeated on the tag (section 3.3). |
| 24-hour run | Not measured yet. |
| Energy | R16, with `scripts/energy.py` (every run phase had full card coverage and at least 97% RAPL coverage, read afterwards from `energy.json`; the phases are `docker run` times, container start and stop included). Both cards and both CPU packages, Wh per content minute (net of the matching idle draw): one Station on card 0, 2.58 (0.88) and 2.41 (0.83); card 0 alone 0.98 and 0.92 (the 2.58 run overlapped a 90 s download and hash of a held-out file on the same host; its effect was not measured); Rush on two cards, 2.21 (0.76) and 2.12 (0.75); Bilingual, 3.09 (1.05) and 3.15 (1.06) per content minute of the film, for two languages. Idle: 228 W with no model loaded, 307 W with card 0's server loaded, 361 W with both. DRAM 12–24 W, reported apart. Exploratory: two runs each, fresh containers, no 24-hour run yet. |
| Offline check | The first run on an internal Docker network failed after 62 s (R12): Kokoro's English phonemizer tried to download spaCy's `en_core_web_sm` mid-run. With an image that already held it, the full film finished with exit code 0, GapCaster set no offline flag, and 3 of 3 outside test requests from the job container failed (R13). That run used the R12 code, so the `gapcaster prepare` command itself was not part of it. **R16, the first capture:** 0 packets to non-local destinations, but the GapCaster container made 8 external DNS queries for `www.google-analytics.com`: `import openvino` sends a usage event unless the user has opted out. Commit 40d9796 declines OpenVINO's usage telemetry before it imports OpenVINO (`gapcaster/privacy.py`). **R17, with that fix:** 0 packets to non-local destinations and 0 external DNS queries from the GapCaster and vLLM containers during the run (bridge 4,689 packets, server namespace 4,752, job namespace 5,907; the only names asked for were the server's container name). One exploratory full film, exit code 0; the claim of section 3.9 is made for this run only. |
| Content canary on hardware | On one card, on an older vLLM v0.26 image, an earlier revision of the canary and the host watchdog recovered all 3 whole-server failures in 2 of 2 runs (one run failed twice): 0 calls given up, and all 80 injected-test verdicts obtained in both runs (R4). A later revision ran once on v0.26 when the server did not break and rejected nothing (R5). The rescue path of the current revision and the `--llm-restart-cmd` restart path are covered by unit tests only. The current server image (v0.33.0) showed no failure in the 5 full-film runs made to test it (R4, R5). |
| Writing modes | 3 parallel and 3 serial runs of the same build on one card (R15): median 17.7 against 20.6 s per content minute. Section 7.3's conditions, from the round notes and the six runs' `script.json`: every placed line fit; overlap with detected dialogue 0.0 s in all six runs; repeats dropped 3, 4 and 3 against 4, 4 and 3 (median 3 against 4); lines placed 66, 66 and 66 against 66, 63 and 68; easy set 40/40 in all six; hard set 35–39/40 against 34–35/40, so no parallel run was below the serial spread; attribute set 12/13, 14/15 and 14/14 against 17/17, 12/13 and 17/18, none below the serial spread. Every condition holds, so parallel chains stays the default. The catch-rate condition was reworded after this round was seen; section 7.3 gives the old and new wording, and why. |
| Attribute set of the injected-error test | 11 full-film runs (R14, R15): 12 to 17 caught of 13 to 18 planted. The side kind was planted 0 times in R14. R17's station-warm-b, run after the rule of section 4 was chosen: 15 of 17 (easy 40/40, hard 37/40; read afterwards from its `script.json`). |
| Model-only baseline | One run on the full film, one card (R14): 6 lines over their silences, 1.45 s in all; 0.23 s over detected dialogue (from its `script.json`); 3.18 s over the subtitles, over the 3.06 s promise. The two GapCaster Station runs of that round: 0 lines over and 0.0 s over detected dialogue; 2.45 and 1.99 s over the subtitles. The clear difference is the overruns and the overlap with detected dialogue. The baseline's 3.18 s over the subtitles lies inside GapCaster's own range in the six one-card runs of R15 (1.67–3.48 s), so GapCaster is not claimed to do better on subtitle overlap. Not yet run on the excerpt or on Elephants Dream. |
| Elephants Dream (held-out) | Not measured yet: the first read happens on the tag. |
| Sintel | Not measured yet. |
| Traditional Chinese drafts on the B70 | Exploratory trial drafts (R15): clip A (Tears of Steel 0–82.08 s), 8 of 8 lines placed and fitting, 1 flagged by the verifier; Spring, the whole film (464 s), 63 of 63 lines placed. The style-gate and Simplified-character checks of section 2.9 are not recorded for these drafts. On Spring, which has no dialogue, the dialogue map found 35.1 s of "speech". **R16, the trial drafts of section 8.2** (commit 29030f3): clip A, 7 of 7 lines placed and fitting, 1 flagged, 0.35 s over the official subtitles; clip B (Spring 189.17–272.29 s), 13 of 13, 2 flagged, 7.3 s of misdetected "speech". Neither contains a character that only Simplified script writes (checked afterwards); the style gate rewrote 2 lines in clip A. |
| Human trials | Not measured yet (not started). |
| AST ear, frame-based verifier | Not built for Stage II (section 9). |
| Speech mask | Not used (section 9). |
| Decoding on the media engines | Not measured yet. |

**Gate status in the exploratory runs.** Counted here from the round notes and the runs' `script.json` files.

- **Fit and detected dialogue:** every placed line fit, and the overlap with detected dialogue was 0.0 s, in every GapCaster run whose notes record them (not in the model-only baseline, which has no fit loop; section 6).
- **Easy set:** caught in full in every run whose notes or `script.json` record it and in which the model server stayed healthy or was recovered by the canary. The notes of R6, R9 and R12, and of R11's TP=2 FP8 run at 32 requests at once, do not record it; it was read afterwards from those runs' `script.json`: 40/40 in every one ([RESULTS-B70.md](RESULTS-B70.md) lists them). Earlier v0.26 runs without the canary lost verdicts when the server broke; their injected-test totals are invalid and are not used.
- **Hard and attribute sets, against the rule of section 4, which was chosen after these runs were seen:**
  - every hard-set result of the full-film runs with the current server image met it (52 runs, R4–R15, from 33/40 to 40/40; R9's and R12's read afterwards from their `script.json`), and so did the three excerpt runs of X2 (15/17, 15/17 and 13/16, with an earlier server image);
  - every attribute-set result met it (11 runs, R14 and R15, 12 to 17 caught of 13 to 18 planted);
  - R17's station-warm-b, run after the rule was chosen (commit 40d9796), met it in both sets: hard 37/40, attribute 15/17;
  - each three-run set of one configuration met it as a set. The closest was R15's serial runs on the hard set: 104 caught of 120, against at least 103.
- **Against the threshold written before the Stage II runs** (at least planted − 1), the hard set met it in 5 of the 52 full-film runs of R4–R15, in 2 of the 11 runs of R14 and R15, and in none of the three excerpt runs. The attribute set met it in 10 of its 11 runs (12/14 was the exception). R17's station-warm-b met it in neither set, so with it the counts are 5 of 53 (hard) and 10 of 12 (attribute).
- **False alarms on clean lines:** 1 to 7 of 40 in every full-film run of R4–R15 on the current server image (read afterwards from `script.json`), and 5 of 40 in the Stage I full film; on the excerpt, 1 of 17 (Stage I) and 0, 0 and 1 in X2. On full films this count is reported and not gated (section 4).
- **Official subtitles on the excerpt (≤0.4 s):** 0.4, 0.59 and 0.4 s in the three X2 runs, with the Stage I code and an earlier server image; the second was over the line. The current configuration has not been run on the excerpt.
- **Shot facts parse as JSON:** every shot parsed in the X2 runs (from their `script.json`); later round notes do not record it.
- **Content canary:** see the "Content canary on hardware" row above.
- **Frame check:** not made on the B70; the only frame check so far is the Stage I check of the excerpt.
- The defaults to be tagged were adopted before the excerpt, frame-check and JSON-parse gates had been run on the B70 with the current configuration.
- On the tag runs, the gates are applied as written at the tag and reported as passed or not passed; the outcomes change nothing (section 4).

## Amendments

**23 November 2026, Taipei time: the pre-registration commit.** The last commit of the first push of branch `stage2` is `bc33d33f60239e22faba0bfae5e1562325a04e12`. The pre-registered text of this file, and of [heldout-protocol.md](heldout-protocol.md), is their text at that commit. When it was pushed is in GitHub's activity log (see the top of this file); commit dates are set by the author, so no time is given here. This file was not changed between that commit and Amendment 1. This line records a fact and changes nothing.

### Amendment 1: the human trials run as one round, 25–29 November 2026

Dated 23 November 2026, Taipei time.

**Reason.** Section 8.4 planned two rounds, 18–24 November and 25–29 November. Neither started. When this amendment was written, no participant had taken part and no trial data existed (n = 0), so no trial result could shape it. The trials now run as one round, in the second window.

**When it was made.** The latest B70 round whose results had been seen was R19 (22 November 2026; [RESULTS-B70.md](RESULTS-B70.md)). Elephants Dream had not been read.

**What it changes.** The text of section 8 stays as pre-registered. Where the two differ, this amendment applies.

- **8.1 Participants.** The targets are 6 describers and 12 listeners in one round, not over two rounds. At most 7 describers and 14 listeners are enrolled; later volunteers are put on a waiting list. The Stage I minimums (n ≥ 3 describers, n ≥ 5 listeners), written consent and the flat pay are unchanged.
- **8.2 Clips and narration.** No other voice was picked by 12:00 on 16 November, so the drafts are heard in the voice they were made with, `zf_001`, and nothing is voiced again. "Round 2 reuses round 1's drafts" no longer applies. "Before round 1" in the last bullet now means before the trial.
- **8.3 Describers.** With the three ratings at the end, each describer also answers the exposure question below, once for each clip.
- **8.4 Listeners.**
  - There is one round. Listeners hear the raw draft only: the R16 draft of each clip, mixed into the clip, as in `media/A_ad.mp3` and `media/B_ad.mp3` on the public trial page. No describer-approved version is made for the listeners, and no describer's edited text is voiced for them. The text on round 2 and on the approved version no longer applies.
  - The trial runs from 00:00 on 25 November to 22:00 on 29 November 2026, Taipei time, for describers and listeners. This replaces the dates of both rounds. Trial links still carry a round number; it is always 1. On the four describer review pages, the round field was hidden and fixed to 1 on 23 November; nothing else on them was changed.
  - Before each clip is first played, the listener answers the exposure question below for that clip.
  - The two described recordings and the describers' review pages use a Chinese synthetic voice and are trial material only, until the terms of that voice's training data are checked. They are removed from the public trial page after 22:00 on 29 November and before 12:00 on 30 November.
- **New: the exposure question.** Every participant is asked, for each clip, whether before this trial they had already heard an audio description of that clip, or seen or reviewed an audio description script of it. The answers are no, yes and not sure (沒有, 有, 不確定). The question names no film, project or site other than the clip it asks about.
  - A yes excludes that person's data for that clip from the analysis of section 8.5. Only the number of such exclusions is reported.
  - Not sure is included. The number of not-sure answers is reported.
  - An unanswered exposure question is treated like not sure: that clip is included, and the number of unanswered exposure questions is reported.
  - A person's values for the targets are computed over the clips that remain. A describer's three ratings are not given per clip, so they stay in while at least one clip remains. A person with both clips excluded is left out of the analysis and of its n.
  - The answer does not affect taking part or pay.
- **8.5 Analysis.**
  - The dots of the dot plot carry no round label, and nothing is pooled across rounds.
  - Listeners hear no approved version, so the draft is not compared with one, and nothing is claimed about how the draft compares with a describer-approved version. Under "Fixed in advance", the sentence "The draft is compared with the approved version only in round 2's randomised data." and the bullet "Round 2's approved version is made from round-1 describers' edited halves, and the code behind each half is reported." no longer apply. The rest of the bullet with that sentence stays: the described version is always heard after the plain one, so a rise in understanding includes the effect of hearing the clip twice, and "would watch again" is not used to compare versions.
  - Beside enrolled, completed and withdrawn, the report gives the number of clips excluded under the exposure rule, the number of not-sure answers and the number of unanswered exposure questions.

**What stays the same.** Everything else in section 8: the clips and their order (clip B first; each clip without description, then with it), the R16 drafts, the split points, the counterbalancing, the marks, the six listener ratings and the three describer ratings, the comprehension questions and the SHA-256 of their key file, the English-dialogue question, the targets and how they are computed (over the clips that remain, as above), the freeze of every trial number at 12:00 on 30 November 2026 and of the slides' and README's text at 12:00 on 2 December, and the honesty rules of section 8.6. Sections 1–7, 9 and 10, and [heldout-protocol.md](heldout-protocol.md), are not changed.

### Amendment 2: an open route, a vision-status question, and answers sent by the trial pages

Dated 23 November 2026, Taipei time.

**Reason.** On 23 November invitations went to five Taiwanese organisations, offering paid places to the people they refer. With little time left before the trial, the trial site is also opened to the public, so that anyone can take part on their own, unpaid. Sighted people may also use the listener page; their results are kept apart. So that results do not depend only on participants emailing them, the trial pages now send answers to a small server when the participant presses 送出 (send). When this amendment was written, the trial had not started, no participant had taken part and no trial data existed (n = 0), so no trial result could shape it.

**When it was made.** The latest B70 round whose results had been seen was R19 (22 November 2026; [RESULTS-B70.md](RESULTS-B70.md)). Elephants Dream had not been read.

**What it changes.** Section 8 and Amendment 1 stay as written. Where they differ from this amendment, this amendment applies.

1. **Two routes.**
   - **Invited route (unchanged).** People referred by the invited organisations take part under a code the owner gives them: a describer's code starts with W01, W02 and so on, and a listener's with L01, L02 and so on, followed by a hyphen and five random characters (item 4). Their written consent, the flat pay of section 8.1 and the caps of Amendment 1 (at most 7 describers and 14 listeners) are unchanged.
   - **Open route (new).** Anyone 18 or older may take part on their own from the trial site's public entry page, and its link may be posted anywhere. Open participants are not paid and are not asked for a name or contact details. The page gives each one a code: `OL-` and five characters for a listener, `OW-` and five characters for a describer, drawn with the browser's cryptographic random number generator from `23456789ABCDEFGHJKMNPQRSTUVWXYZ`. The open route has no cap.
   - Only codes the owner issued are paid.
   - A submission's route is set by its code, not by anything else in it. Codes the owner issued are invited; `OL-` and `OW-` codes are open; codes starting with T are tests and are excluded (section 8.5). A submission under any other code is not used, and the number of such submissions is reported.
   - Listener data are taken only from listener codes (L and `OL-`), and describer data only from describer codes (W and `OW-`). A submission of the other role's kind is not used, and the number of such submissions is reported.
2. **Consent on the open route.** For the open route only, the written consent of section 8.1 is replaced by boxes the participant must tick on the entry page: 18 or older; has read the consent form (version v3, linked in full from the page); agrees to take part; understands that the open route is unpaid; will not write a name or contact details in any answer. The page sends the consent record (its version, the ticked items and the time) with the code's first submission, or on its own. An open code's data are used only if a consent record of version v3 with every required box ticked was received for that code inside the trial window. A consent record carried in a fallback result (item 4) counts as received when that result is. Otherwise its submissions are not used, and their number is reported. The ticked boxes are as declared and are not checked.
3. **Answers sent by the pages.**
   - The listener page, the writing page, the four describer review pages and the describers' final questions each have a 送出 button. Pressing it sends that page's answers to the trial inbox, a small server on the owner's Cloudflare account. Nothing is sent before it is pressed. The inbox stores each submission with the time it received it (server time). It stores no IP address, user agent, cookie or other request header, and every stored submission deletes itself by 00:00 on 1 March 2027, Taipei time. Cloudflare itself processes the requests under its own policy.
   - Copying the result, downloading it, and emailing it to the owner remain as the fallback.
   - The describers' final questions (the three ratings, the exposure question for each clip, and the experience question of item 6) become a form that is sent the same way, instead of a reply copied into an email.
   - On the four describer review pages, a 送出 button was added on 23 November that sends the same log the page already downloads. Their draft lines, media, marks, timers and download are unchanged.
   - The inbox refuses submissions before the trial window opens and after it closes, except under T codes. It is also set to refuse new submissions after about 300 in one UTC day, and it fails when the storage service's own daily write limit for the owner's account is reached; these are brakes against flooding, not limits on participants, and the first can be exceeded during bursts. A refused participant is shown the fallback.
4. **Which submissions count.**
   - Only submissions received inside the trial window of Amendment 1 (00:00 on 25 November to 22:00 on 29 November 2026, Taipei time) count. For a submission to the inbox, the time received is the inbox's server time. A result that reaches the owner by the fallback, by email or LINE, counts under the same rules, at the time the owner's mailbox or LINE received it; the number of such results is reported. A submission the inbox refused was not received.
   - For each code, the last submission received inside the window counts, separately for each kind: the listener result; the describer's final questions; and, for each clip half, the writing-page result and the review-page log, told apart by the clip and half recorded in them. Earlier submissions of the same kind and half are not used.
   - **Invited codes.** The inbox accepts any well-formed code from anyone. So each invited code is the person's number followed by a hyphen and five characters the owner draws with a cryptographic random number generator from the alphabet of item 1 (for example `W01-K7QXM`), and it is given only to that person, inside their personal links. For an invited person, the submissions used are: those under their full code; a submission under another code (for example the number alone) whose receipt number (收件編號) that person gave the owner before 12:00 on 30 November 2026, when every trial number is frozen, or that the owner sent himself during a call with that person; and a fallback result that reached the owner from that person by email or LINE. The rule above (the last one received inside the window, for each kind and half) is applied among these only. Other submissions under a code that starts with an invited number are not used, and their number is reported.
5. **Listeners: vision status.**
   - Every listener, invited or open, first answers a vision-status question, once, before clip B is first played: 全盲 (blind), 低視能 (low vision), 看得見 (sighted) or 不想說 (prefer not to say). On a call, the owner asks it and enters the answer. The answer is a line of the result code and a field of the sent result. It does not affect taking part, or pay on the invited route.
   - Only listeners who answer 全盲 or 低視能 are listeners in the analysis of section 8.5 and in the listener target. In section 8.1, "Blind or low-vision listeners, by their own description" now means this answer.
   - Results of listeners who answer 看得見 are reported as a separate group. They are never pooled with the blind and low-vision results and never presented as blind or low-vision results. If fewer than 3 listeners answer 看得見, only their number is reported. Section 8.1's rule that sighted people with blindfolds are never used in place of blind listeners stands: the sighted group is reported beside the blind and low-vision results, never in their place.
   - 不想說 takes the listener out of the listener analysis; the number of such listeners is reported.
   - An unanswered vision-status question is treated as 不想說, except for an invited listener, for whom the self-description given at recruitment (section 8.1) is used.
   - Vision status is published only as the number of each answer, by route. Which of 全盲 and 低視能 a code answered is never shown; a code's place in the sighted group shows that it answered 看得見.
6. **Describers.**
   - The final questions add one question for every describer: 你寫過口述影像，或受過口述影像訓練嗎？ ("Have you written audio description, or been trained in it?"), answered 有 (yes) or 沒有 (no).
   - Open describers who answer 有 are describers in the analysis of section 8.5 and in the describer target. Results of open describers who answer 沒有 are reported as a separate group, never pooled with the describer results; if there are fewer than 3, only their number is reported. An open describer who does not answer it is left out of the describer analysis, and the number of such describers is reported.
   - Invited describers were recruited as describers (section 8.1). They stay in the describer analysis whatever they answer, and their answers are reported as counts.
   - The counterbalancing of section 8.3 uses the four rows below. Invited describers keep the row given by booking order, that is, by the number after the W in their code: W01 and W05 row 1, W02 and W06 row 2, W03 and W07 row 3, W04 row 4. Each open describer is instead given one row by the page, each row with probability 1/4, independently for each code: the row is computed from the code's five random characters (read as a base-31 number, modulo 4, plus 1), and the entry page redraws the few codes that would make the rows unequal, so the same code gets the same row on every device; the page lists the four tasks in that row's order. The rows are therefore not balanced in number among open describers; the number of open describers in each row is reported. The table is the one the trial site's describer instructions already used; this is the first time it is written into this file.

| Row | Clip A | Clip B | Done first | Order of the four tasks |
|---|---|---|---|---|
| 1 | first half from scratch, second half edited | first half edited, second half from scratch | from scratch | A first half from scratch; B second half from scratch; A second half edited; B first half edited |
| 2 | first half edited, second half from scratch | first half from scratch, second half edited | editing | A first half edited; B second half edited; A second half from scratch; B first half from scratch |
| 3 | first half from scratch, second half edited | first half edited, second half from scratch | editing | A second half edited; B first half edited; A first half from scratch; B second half from scratch |
| 4 | first half edited, second half from scratch | first half from scratch, second half edited | from scratch | A second half from scratch; B first half from scratch; A first half edited; B second half edited |

7. **When a participant is counted.** In section 8.5, "completed" now means counted as defined here, on both routes.
   - **Listener.** A listener code is counted when its counted listener result has the overall rating (整體, 1–5) of the described version answered for at least one clip that remains under the exposure rule of Amendment 1. Its value for the listener target is the mean of the overall ratings of the described versions over the clips that remain and have one. Its other answers, for every clip that remains, are used as given; unanswered items stay unanswered. A listener code that is not counted is reported as started but not counted.
   - **Describer.** A half-task is one clip half, either written from scratch (the writing-page result) or edited (the review-page log). A describer is counted per half-task submitted: each counted half-task of a clip that remains under the exposure rule enters that describer's measures of section 8.5 (minutes per content minute for both kinds; for an edited half, also the shares kept, edited and deleted, the lines added, the edit distance and the marks). A half whose recorded active time is zero is left out of the time measures. A describer code with at least one such half-task is counted.
   - The describer's time ratio for the target is computed only when they have at least one counted edited half and at least one counted from-scratch half, each side pooled over its counted halves as in section 8.5. A describer without both is reported with their per-half measures but is not in the target's n.
   - The three ratings are used when the describer is counted. A describer whose final questions were not received has unanswered exposure questions, which Amendment 1 treats like not sure.
8. **Reporting.**
   - The targets of section 8.5 and the Stage I minimums are computed over the counted participants of both routes together: blind and low-vision listeners, invited or open; invited describers, and open describers who answered 有.
   - Counts are given by route: enrolled, counted and withdrawn, and the number left out under each rule of this amendment and of Amendment 1. On the open route, enrolled means an open code with a consent record received inside the window. The entry page sends a code nowhere until its first submission, so the number of open participants who sent nothing is unknown and is not reported.
   - Each route's own medians are also shown, but only for a route with at least 3 counted participants in that role.
   - An open participant withdraws by giving the owner their code. That code's data are deleted, and it is reported as a withdrawal, as a count only (section 8.5).
9. **Limitations, stated with the results.**
   - The same person may take part more than once under different open codes, or under an invited code and an open code. The inbox keeps no IP address or other identifier, so this cannot be ruled out or checked.
   - On the open route, age, vision status and describer experience are as declared and are not checked, and a submission cannot be shown to come from a person who took part as described.
   - Open participants choose themselves from a public link, unlike the invited route; this is one reason each route is also shown on its own when it has at least 3.
   - No counted submission is removed because of its answers. Data are left out only by the rules of section 8, Amendment 1 and this amendment.

**What stays the same.** Everything else in section 8 and Amendment 1: the clips and their order (clip B first; each clip without description, then with it), the R16 drafts in the voice `zf_001`, the split points, the marks, the six listener ratings and the three describer ratings, the comprehension questions and the SHA-256 of their key file, the English-dialogue question, the exposure question and its rule, the targets and how they are computed, the trial window, the removal of the two described recordings and the review pages after the trial, the rule that groups smaller than 3 are never shown on their own, the freeze of every trial number at 12:00 on 30 November 2026 and of the slides' and README's text at 12:00 on 2 December, and the honesty rules of section 8.6. Sections 1–7, 9 and 10, and [heldout-protocol.md](heldout-protocol.md), are not changed.

### Amendment 3: everything on the trial site, consent given once there, and how the frame check is run

Dated 23 November 2026, Taipei time. Written before the trial window opens and before the tag `stage2-rc1`; it is pushed before 25 November 00:00, and the tag includes it.

**Reason.** Three practical problems, found on 23 November. First, invited participants were asked to give consent by e-mailing or messaging a reply text (section 8.1), while open participants tick boxes on the entry page, and a participant who changed device was asked to tick again. To make consent one step, given once, for everyone, consent is now given on the trial site and sent to the inbox at that moment. Second, phone calls, in-person sessions and written replies made the trial depend on the owner's time; the owner decided that every step happens on the trial site. Third, the frame check of section 4 names model `claude-opus-5-5` at temperature 0, but that model does not accept a temperature (a request that sends one is refused), so the method cannot be run as written. When this amendment was written, the trial window had not opened, no participant had taken part and no trial data existed (n = 0), and no frame check had been run.

**When it was made.** The latest B70 round whose results had been seen was R19 (22 November 2026; [RESULTS-B70.md](RESULTS-B70.md)). Elephants Dream had not been read.

**Changes.**

1. **Consent, both routes.** The written consent of section 8.1 and the ticked boxes of Amendment 2, item 2, are given once, online, on version v4 of the consent form:
   - Invited route: the personal link opens the consent page with the person's code. The person ticks: 18 or older; has read the consent form v4; agrees to take part; will not write a name or contact details in any answer. A describer also answers options A, A-1 and B of the form's section 7. Pressing 同意並送出 (agree and send) sends this consent record to the trial inbox as a submission of kind `consent`.
   - Open route: pressing 同意並送出 on the entry page makes the code and sends the consent record (the five items of Amendment 2, item 2, and a describer's options) at once, in the same way.
   - A describer who chooses A and A-1 (sign with their legal name if the organiser requires) types the legal name on that page and ticks the licence statement of section 7. The name is sent only in that one `consent` submission. When the inbox is exported, names are written to a separate private file and replaced in the exported record, so they never reach the coded data or the analysis.
   - No page asks for consent again, on any device. A page whose device has no consent record for the code only shows a note. The record this device holds goes with later submissions from it; a record already at the inbox counts on its own.
   - There is no other way to give consent: no reply by e-mail, LINE or text message, and no oral consent. If the page cannot send, the person presses 同意並送出 again later. A consent reply to version v3 already sent by e-mail or LINE before this amendment still counts.
   - **What is used.** A code's submissions are used only if a consent record for that code was received, by the end of the window (22:00 on 29 November 2026, Taipei time), by one of these routes: a `consent` submission, a record carried by another submission, or a reply to version v3 sent before this amendment. A record received before the window opened counts; the window rule of Amendment 2, item 4, still applies to every other submission. A record counts when it is of version v4 with every required box ticked, or is a reply to version v3 already sent by e-mail or LINE; this replaces the requirement of Amendment 2, item 2, that the record be of version v3, and in the five items listed there "version v3" becomes "version v4". Submissions under a code with no consent record are not used, and their number is reported. Because the entry page now sends the record at once, the number of open codes that consented but sent nothing else is known, and it is reported (replacing the sentence in Amendment 2, item 8, that this number is unknown).
   - **Section 7 options.** A describer may change options A, A-1 and B, or withdraw, until 12:00 on 30 November 2026, Taipei time, by pressing 同意並送出 again with their code or by telling the owner. The options in force are those of the latest `consent` submission or message received by then; a record carried by any other submission never changes them. A describer's text goes into the entry only if the record in force has A and A-1 and the legal name and licence statement reached the owner (a `consent` submission carrying them, or a reply to version v3 that carried them).
2. **Everything on the trial site.** The phone and LINE calls (the owner reading the questions and entering the answers) and the in-person sessions in Taipei of section 8 and Amendments 1 and 2 are withdrawn: every listener uses the listening page and every describer the describer pages, themselves. The last listener question asks which device was used (computer, phone or tablet, other) instead of how the clips were heard. No participant's words are quoted: the per-sentence written permission to quote of section 8 is withdrawn, and free-text answers are never published. A limitation is stated with the results: listeners who cannot use a web page with a screen reader could not take part.
3. **Frame check (section 4).** "At temperature 0" is withdrawn; sampling is not controlled, and this is stated with the results. The rest of the method stands: model `claude-opus-5-5`, the frame command and the prompt of section 4 unchanged, one independent call per placed line (no line sees another line's frame or mark), at most two retries for an unparsable reply, and every call, retries included, published. The calls are made from Claude Code: each line is one subagent of a workflow, given only that line's frame and prompt. The prompt and the reply of every call are saved word for word to `frame-check.jsonl` in the run's folder. `scripts/frame_check.py`, in the tag, extracts the frames and writes one prompt per line. The scope (three runs) and the deadline are unchanged.

**What stays the same.** Everything else in sections 4 and 8 and in Amendments 1 and 2, including the trial window, the freeze of every trial number at 12:00 on 30 November 2026 and of the slides' and README's text at 12:00 on 2 December, the other rules on which submissions are used, and the honesty rules of section 8.6. Where Amendments 1 and 2 differ from this amendment, this amendment applies. [heldout-protocol.md](heldout-protocol.md) is not changed.

### Amendment 4: the tag, and the single-card evidence the tag runs use

Dated 24 November 2026, Taipei time. Written after the tag `stage2-rc1` was made and before Elephants Dream was first read. It is pushed together with the tag, before any tag run.

**The tag.** `stage2-rc1` is an annotated tag on commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`. Its annotation names the pre-registration commit `bc33d33f60239e22faba0bfae5e1562325a04e12`. The tagged commit includes Amendments 1–3. This amendment is the dated amendment that section 2 of [heldout-protocol.md](heldout-protocol.md) asks for. It is not part of the tag, and it changes no setting that the tag freezes.

**Reason.** Section 3.6 prefers, as evidence that a Station used one card, containers that can see only card 0's device nodes. It says the preferred evidence "is tried once before the tag" and that the kind of evidence the tag runs use is recorded with them. This amendment records what was tried, how the choice was made (including a departure from "once"), and what the tag runs use.

**What the tag runs use.**

- **Station containers** get only card 0's two device nodes, without `--privileged` and without `/dev/dri/by-path`. These are card 0's model server, each Station job, the device check, and row 12's server and job.
  - Card 0 is the first render node in PCI order, which is how `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1` and xpu-smi number the cards. `scripts/tag-runs.sh` checks before it starts that xpu-smi's device 0 has that PCI address, and records the two nodes. On the contest host they are `/dev/dri/card1` and `/dev/dri/renderD128` (PCI 0000:17:00.0, NUMA node 0).
  - A Station job container also gets the capability `CAP_SYS_NICE`. Once `--privileged` is gone, Docker's default seccomp profile refuses the memory-policy calls that `numactl --membind` makes unless that capability is added.
- **Card 0's server is set up this way in every row**, the two-card rows 7–10 and 13 included. In R18 it ran with `--privileged`.
- **The containers given all of `/dev/dri` keep `--privileged`, as in R18.** These are card 1's server, the TP=2 server, and the job containers of Rush, row 11 and the queues. So the job containers of those rows are privileged, while Station job containers are not. The mixed setup (card 0's server without `--privileged`, beside privileged Rush job containers and card 1's privileged server) was rehearsed in R20, row 8.
- **The device check** runs for every Station run in a separate, short-lived container, with the job's image, card 0's two nodes and the job's `ZE_*` variables. It runs just before the job; in row 0 it runs just before card 0's model server is started cold, so that it stays outside the end-to-end time. It records the device nodes that container can see, `torch.xpu.device_count()` and OpenVINO's GPUs, as the fallback evidence of section 3.6 did. Card 1's memory over the run is recorded as before.
- **The servers' setup.** After every run, Docker's settings for each model server the run used are recorded: `--privileged` or not, the device nodes, added capabilities, image and creation time. The device nodes visible inside each server are recorded too (`tag-server-NAME.txt`).
- **The job containers' devices** are shown by their own logged commands (`attempts.tsv`): `--device` for card 0's two nodes, `--cap-add SYS_NICE`, and no `--privileged`.
- **What the evidence covers.** These containers have no device node of card 1. `/sys` is still mounted read-only and lists both cards, so the evidence concerns device nodes, not sysfs.

**Three safeguards in the tagged harness.** They were added on 24 November after an independent review (commit bb5cd0b), and committed while the second rehearsal below was still running; neither rehearsed commit had them.

- `scripts/tag-runs.sh` refuses to start while a container or a watchdog of `scripts/demo.sh` exists. That is the filming script, which is also in the tag.
- It never starts a model server on a port that something else already answers on. Its health check would otherwise accept that other server.
- It starts card 0's server again if a running one lacks the setup above.

None of these changes the command of any run. The tag's `scripts/tag-runs.sh` differs from bb5cd0b's only in comments. On bb5cd0b, on 24 November (R20):

- A process already answering on port 8000 was refused.
- A demo container was refused.
- Rows 1, 2 and 7 then ran normally, and card 0's server was reused without a restart.

Two branches were not exercised: the refusal of a live demo watchdog, and the restart of a card 0 server that lacks the setup.

**How it was tried (RESULTS-B70.md, round R20, 24 November).**

1. **Probe, about 11:46.** A container given only card 0's two nodes, without `--privileged`, saw one XPU in PyTorch and one GPU in OpenVINO, with and without `/dev/dri/by-path` mounted. Card 0's model server started the same way and answered.
2. **First rehearsal, commit 269516f.** Every Station job exited with code 1 as soon as `numactl --membind` ran, before GapCaster started.
   - This was a capability that `--privileged` had been providing. It was not about which devices were visible: the device checks in those runs passed.
   - Row 8 (Rush) ran 6 of 6 against card 0's server started without `--privileged`.
3. **Second rehearsal, commit 5275240.** The only change was `CAP_SYS_NICE` for Station job containers. Result: all four conditions below held.
   - 10 of 10 runs ended with exit code 0 and were counted.
   - Every device check saw only card 0's two nodes.
   - Card 1 stayed at 44.1 MiB.
   - Row 12's capture showed no packet to a non-local destination.

**The departure from "once".** Section 3.6 asks for one try. So did the rule in the author's working plan of 23 November, which is not published and whose date is the author's own. It said, in translation: "On the morning of 24 November, try the `--device` version once, only as a trial. Switch only if a `REHEARSAL=1` run of rows 0–3 and 12 all passes before 20:00. Otherwise the tag runs with `--privileged` and the three checks, as rehearsed in R18. Record which was used, and why, in Amendment 4."

A strict reading would have kept `--privileged` after the first rehearsal failed. Instead, the missing capability was added and the rows were rehearsed again. This departure is stated here, for three reasons:

- The failure was a missing capability, not a failure of the device-node evidence.
- The choice changes no setting that affects the measurements: the code, image, checkpoint and flags are those of R18, and so are the speeds and quality in R20.
- The preferred evidence is strictly stronger than the fallback, and the fallback's checks are still recorded.

**When the criterion was written.** "All pass" was written out at 12:43 on 24 November, while the second rehearsal was in row 3. By then the harness log lines of rows 0 and 2 and of row 3's first two runs had been seen (exit code, whether counted, wall time): all exit 0 and counted. No device check, card 1 memory, subtitle, verifier, energy or capture result of that rehearsal had been read. The preferred evidence is used only if every one of these holds:

- every attempt of rows 0, 2, 3 and 12 ends with exit code 0 and is counted;
- every Station run's device check shows one XPU, one OpenVINO GPU and only card 0's two nodes;
- card 1 stays at its idle memory level through every Station run;
- row 12's capture shows no packet to a non-local destination and no external DNS query.

The plan's row 1 (an idle period) has no pass or fail; it completed.

**How section 4 applies.** Section 4 adopts a configuration change "only if its runs pass every gate". This change alters only which devices and capabilities the containers have. Section 3.6, which pre-registered trying it, decided the evidence; section 4's gates are reported. Of section 4's gates, the second rehearsal missed one: the excerpt subtitle gate in 1 of 3 runs (0.59 s against 0.4 s), exactly as R18 did with `--privileged`. The frame check cannot be run in a rehearsal and is reported as not checked. Every other gate held. All values are in R20 beside R18's. This is the author's reading of section 4 for this change.

**When it was made.** The latest B70 round whose results had been seen was R20 (24 November 2026). Elephants Dream had not been read.

**What stays the same.** Everything else. Sections 1–10, Amendments 1–3 and [heldout-protocol.md](heldout-protocol.md) are not changed.

### Amendment 5: disk space for the 24-hour run (row 13)

Dated 25 November 2026, Taipei time. Written after rows 0–12 ran on the tag `stage2-rc1` (25 November, 01:07–03:43 UTC; 32 attempts, all counted, none void) and before row 13 started. It is not part of the tag and changes no setting that the tag freezes, no command of any run, and no rule for what row 13 reports.

**Reason.** Row 13 runs, for 24 hours, batches that are each one queue of Tears of Steel, Spring, Elephants Dream and Sintel on both Stations. Measured on rows 5, 6 and 10 of this round, one batch writes about 4.0 GiB, of which 99% is media: each film's copy of the input (`clip.mp4`), the mixed film (`clip_with_ad.mp4`) and audio files (`*.wav`). At about 500 s a batch, 24 hours would write about 680 GiB. The host's only filesystem had 458 GiB free after rows 0–12. A full disk would make Docker, the model servers and the logs fail together, and the 24-hour result would end as infrastructure failures.

**What is done.** A small operator script, [`scripts/row13-disk-guard.sh`](../scripts/row13-disk-guard.sh) (sha256 `b02f2c24da667177f4546c349e926492742832387a58430891118ee4d36e2cc9`), added with this amendment and not part of the tag, runs on the host beside row 13, outside the tag's checkout. It never runs Docker or touches a model server.

- After a row-13 attempt's `end` line is in `attempts.tsv` and the harness has written that attempt's `tag-run.json` (its last write to the folder), the script deletes the media files (`*.mp4`, `*.wav`) under that attempt's `films/`. Every deleted file is logged with its time, path and size in `stage2-rc1-row13-guard.log`, which is published with the round. Every record stays: `script.json`, the certificates, the subtitles and scripts, `frames/`, the queue folder and its summaries, the logs, card memory and energy.
- If free space falls below 60 GiB, it writes `row13-STOP`, the early-stop file of section 3.7, with an infrastructure reason as its first line. It writes it at most once.
- Nothing of rows 0–12 is deleted. The outputs of rows 5 and 6 (Elephants Dream, Sintel) are kept in full.

**Effect on what is reported.** None of row 13's reported quantities (films done and failed, throughput, drift, card memory peaks against 28,610 MiB, energy) reads a deleted file. The mixed films and narration tracks of row 13's batches are not kept and are not published; the release archive holds those of the other rows. The script's own disk reads and deletions run during the measured period; their share of the energy was not measured.

**Tested** on 25 November on the host, in a throwaway folder, before use (twice: an earlier copy that differed only in its comment header, and this file): it deleted only the media of ended row-13 attempts whose `tag-run.json` existed, left rows other than 13, unfinished attempts and all records untouched, and wrote the stop file once. A dry pass against the real round, before row 13, changed nothing.

**What stays the same.** Everything else. Sections 1–10, Amendments 1–4 and [heldout-protocol.md](heldout-protocol.md) are not changed.

### Amendment 6: after the tag (1 December 2026)

Dated 1 December 2026, Taipei time. Written after every row of the tag `stage2-rc1` had run and its results had been read, and after the trial had ended. It records seven things decided or done after the runs: what stays online, what is published and what is not, the video's takes, a run that was not made, and the text freeze. It is not part of the tag. It changes no setting that the tag freezes, no number of any run, no rule for which trial submissions are used, and nothing in the analysis of section 8.5.

**When it was made.** The latest round whose results had been seen was the tag round, rows 0–13 (rows 0–12 on 25 November, row 13 from 25 to 26 November; [`results/stage2-rc1/README.md`](../results/stage2-rc1/README.md)). Its numbers were locked at 12:00 on 30 November 2026. Elephants Dream had been read, on the tag, on 25 November. The trial window had closed at 22:00 on 29 November, and every trial number was frozen at 12:00 on 30 November (section 8.5).

**Changes.**

1. **The trial site stays online after the trial.**
   - Amendment 1 (under section 8.4) said that the two described recordings and the four describer review pages, which use a Chinese synthetic voice (`zf_001`), would be removed from the public trial page after 22:00 on 29 November and before 12:00 on 30 November. Amendment 2 repeats this in its list of what stays the same. They were not removed in that window. On 1 December 2026 the owner decided to keep them online after the trial, with the rest of the [trial site](https://tedinroc.github.io/gapcaster-trial/), so that people who did not take part can still hear and see them. This departs from Amendments 1 and 2.
   - Amendment 1 called them trial material only, until the terms of that voice's training data were checked. Those terms have still not been checked.
   - On 1 December the site's home page and listening page were changed to say that the trial has ended, that these pages stay online, and that answers are no longer received.
   - **What stays the same.** The trial inbox closed at 22:00 on 29 November and stays closed: it refuses new submissions (codes starting with T aside, which are tests and are excluded), so nothing sent from the site now is used. Every trial number stays as frozen at 12:00 on 30 November. Nothing about which submissions are used, or about the analysis, changes.
2. **Some film text is withheld from the published results.**
   - **What.** In the published files, this text is replaced by `[withheld]`:
     - (a) *Sintel*: all narration, shot-fact, dialogue and planted-error text;
     - (b) *Tears of Steel*: that text for anything after 82.08 s of the film, those lines' frame-check text and replies and the triage's reasons for them, and the text of every planted error, because a planted error can borrow from anywhere in the film;
     - (c) *Elephants Dream*, *Spring*, and *Tears of Steel* before 82.08 s: any narration line (whole, with its drafts and checks), shot fact, dialogue span, frame-check reply or reason, triage reason or cast-sheet entry that describes violence or a weapon (the patterns `VIOLENT` and `NOT_VIOLENT` in `cut_text.py`);
     - (d) outside the results folder: the notes of the Stage I spot check's rows AD008–AD017 ([`eval/spotcheck_tears_of_steel_0-140.csv`](../eval/spotcheck_tears_of_steel_0-140.csv); their lines end after 82.08 s or were written from a shot that does), the planted-error text of [`samples/tears-of-steel-full-metrics.json`](../samples/tears-of-steel-full-metrics.json), and the cast-sheet entry in [`samples/tears-of-steel-0-82/script.json`](../samples/tears-of-steel-0-82/script.json);
     - **Picture:** in `samples/tears-of-steel-0-82/` and on the English demo page, frames 1778–1904 (74.083–79.375 s, shot S015) are black in `clip_with_ad.mp4`, and AD008's thumbnail in `review.html` is a black tile; the sound, the line text and every number are unchanged.

     The exact rules are in the results README, under [Withheld text](../results/stage2-rc1/README.md#withheld-text).
   - **Why.** The contest's rule 9(1)3 says a submission must not contain violent content, and the GitHub repository is part of the submission. *Sintel* has violent scenes, *Tears of Steel* has weapons on screen after 82.08 s and in one shot before it (74.08–79.38 s, whose picture is withheld from the published 0–82.08 s sample), and some lines and shot facts written for *Elephants Dream*, *Spring* and *Tears of Steel* before 82.08 s describe violence or a weapon.
   - **How.** Only strings are replaced. Ids, times, durations, statuses, marks, the presence of flags, counts and every metric are untouched, so every number reported for the tag can still be computed from the published files. In the tag's result files and their release archive, the cut is made by [`results/stage2-rc1/withheld/cut_text.py`](../results/stage2-rc1/withheld/cut_text.py), and the SHA-256 of every original file it changed is published beside it. Those originals are kept privately, are not published, and can be shown to the organiser.
   - This departs from the publication text of sections 5 and 6 of [heldout-protocol.md](heldout-protocol.md) (Elephants Dream's result files published in full, and Sintel's like them) and of Amendment 3, item 3 (every frame-check call published word for word).
   - **What stays the same.** Every number, and which runs are reported. The spot check's verdicts stay, so section 4's count of it (13 accurate, 4 minor, 0 wrong) still holds; that file's earlier text remains in the repository's history, as the samples of item 7 do.
3. **What is not published.**
   - **`review.html` of the tag runs, and the mixed films and narration tracks of rows 0–12.** Heldout-protocol section 5 lists `review.html` among a run's outputs, and Amendment 5 says the release archive holds the mixed films and narration tracks of the rows other than 13. Neither is published, nor are the runs' frame folders and posters. Why: among them they show pictures of *Tears of Steel* after 82.08 s and of *Sintel*, and row 9's Chinese track is in a Chinese synthetic voice. They were not copied from the host.
   - **Raw model-server logs and watchdog logs.** Heldout-protocol section 4 says every attempt is published with its logs. These logs are kept private. Why: one model-server log shows addresses on the host's internal Docker network; the other server logs and the watchdog logs were kept private with it. The job logs are kept private too, because they were not passed through the clean-up that wrote the other records, and so are row 12's packet captures, which hold the internal network's addresses (their summary is published).
   - **What stays the same.** The harness's own record of every attempt (command, exit code, start and end times, device check, card memory, prefix-cache counters) is published, and so are each run's `script.json`, certificates and scripts, with the text cut of item 2. The full list, with sizes, is in [`results/stage2-rc1/README.md`](../results/stage2-rc1/README.md).
4. **The video's B70 takes.**
   - The video shows two takes on the organiser's host, a Station take and a Studio take. They were recorded on 1 December 2026, 11:42–11:51 Taipei time (03:42–03:51 UTC), with `scripts/demo.sh` on a clean, detached checkout of the tag `stage2-rc1`. A recording script running on the host itself typed the commands (no person typed them) and recorded the terminal; it ran on the host so that a dropped SSH connection could not cut a take. The records are in [`results/stage2-rc1/recorded-2026-12-01/`](../results/stage2-rc1/recorded-2026-12-01/).
   - They are demonstrations, not tag rows. They are not in `attempts.tsv`, no tag number comes from them, and numbers taken from them are labelled *this run*.
   - Two earlier attempts that morning are listed there too: one stopped at setup, and one lost its SSH connection (its demo finished, but its recording is incomplete). So are the warm-up runs, made off camera. None of these is used in the video.
   - **What stays the same.** The takes used the tag's code and its `scripts/demo.sh` unchanged, and they change no tag number.
5. **No workstation-class CPU run.** Drafts of the slides named an exploratory run on a workstation-class CPU. It was not made: the measuring window closed at 12:00 on 30 November 2026, when the tag's numbers were locked (the takes of item 4 are demonstrations, not measurements). The only CPU measured for a Station is one socket of the host's Xeon 6787P, and the slides say that a workstation-class CPU was not measured. **What stays the same.** This file never required that run, and nothing is reported for it.
6. **The text freeze stays.** Section 8.5 freezes the slides' and README's text at 12:00 on 2 December 2026, Taipei time, and that stands. The one change to that text planned after the freeze is the link to the video, added on 3 December 2026, because the video goes online after the freeze. **What stays the same.** The rest of that text, and the freeze of every trial number at 12:00 on 30 November.
7. **Stage I samples removed from the branch.** `samples/tears-of-steel-0-140/` (the Stage I excerpt, 0–140 s: its draft, mixed film, line audio, poster and review page) and `samples/tears-of-steel-full/` (the Stage I full-film draft, text only) were removed from branch `stage2` on 1 December 2026. Why: the excerpt shows the film's pictures after 82.08 s, and both hold narration text about the film after 82.08 s (item 2). They remain in the repository's history and in the tags, which are not moved (pre-registration). The sample on the branch is now `samples/tears-of-steel-0-82/`, the Station take of item 4, with the picture of 74.08–79.38 s withheld (item 2). **What stays the same.** The Stage I results and their tag, and section 4's reference to the Stage I spot check (item 2).

**What stays the same.** Everything else. Sections 1–10, Amendments 1–5 and [heldout-protocol.md](heldout-protocol.md) are not changed; where their text differs on the points above, this amendment records what was done instead.

### Amendment 7: a second trial round (2–3 December 2026)

Dated 2 December 2026, Taipei time. Written before round 2 opened and before any round-2 data existed. It is not part of the tag. It changes no setting that the tag freezes, no number of any run, and nothing about round 1: its window, data, counts, rules and freeze stay as they were.

**Reason.** The trial of Amendment 1 (25–29 November 2026) is now called round 1. It ended at 22:00 on 29 November, and its data were locked at 12:00 on 30 November. Its counted participants fell short of the targets for participants (section 8.1 and Amendment 1: 6 describers and 12 listeners). Round 1's n has not yet been reported; it will be reported as it is (section 8.6). A second round, with the same material and the same rules, adds participants. That shortfall in numbers is the only reason for it.

**When it was made.** The latest round whose results had been seen was the tag round, rows 0–13 ([`results/stage2-rc1/README.md`](../results/stage2-rc1/README.md)). Elephants Dream had been read, on the tag, on 25 November. Round 1's data had been locked, and how many participants were counted in each role was known. The owner knew those counts. The assistant that drafted this amendment had seen no round-1 data. Round 2 had not opened, and no round-2 data existed. The decision to run round 2, and to pool it with round 1, rests only on round 1's counts. It does not depend on any round-1 result value (a time, a share, a mark, a rating or an answer).

**Changes.** Section 8 and Amendments 1–6 stay as written; their text is not edited. Where they differ from this amendment, this amendment applies, for round 2 and for the report that pools the two rounds. Round 1's rules and data are not changed.

1. **Round 2's window and data lock.**
   - Round 2 runs from 12:00 on 2 December to 09:00 on 3 December 2026, Taipei time (+08:00), for describers and listeners. In the form the trial inbox uses, the window is `2026-12-02T12:00:00+08:00` to `2026-12-03T09:00:00+08:00`, the start included and the end excluded.
   - Round 2's data are locked at 09:00 on 3 December 2026, Taipei time, when its window closes. Nothing received later is used, by any route, the fallback included.
   - The trial inbox accepts submissions again inside round 2's window only, under the rules of Amendment 2, item 3. Outside it, the inbox refuses them, codes starting with T aside. This departs from Amendment 6, item 1, which said the inbox stays closed. The trial site's pages give round 2's window in place of the note, recorded in Amendment 6, item 1, that answers are no longer received.
   - Round 1 is unchanged: its window (00:00 on 25 November to 22:00 on 29 November 2026), its data lock at 12:00 on 30 November 2026, and every rule applied to it.
2. **Same material, same rules.**
   - Round 2 uses what round 1 used, as section 8 and Amendments 1–3 set it out: the clips and their order, the R16 drafts, the questions, the marks, the ratings, the exposure question, the rules for which submissions count and when a participant is counted, and the analysis. Where one of those rules names round 1's dates, round 2 uses the dates of this amendment.
   - **The trial site was redesigned for round 2, before round 2 opened** (site version v6, published on 2 December 2026 before 12:00 Taipei time): its layout, a join page in three steps, and an English interface. The Chinese wording of every question and answer option, and the consent's Chinese text, are unchanged. The English interface is a translation; the Chinese text governs. Each submission from the redesigned pages records `payload.ui_lang` (`zh-TW` or `en`) and `payload.site_version` (`v6`). The analysis does not use them: a submission counts, and is analysed, in the same way whichever interface it came from. The number of used submissions in each interface language is reported, by round.
   - Listeners hear the raw draft only, as in Amendment 1. So this round 2 is not the round 2 of section 8.4: no describer-approved version is made, and the draft is not compared with one.
   - The trial site keeps the Chinese synthetic-voice drafts (voice `zf_001`) as the trial material, as Amendment 6, item 1, records. The terms of that voice's training data have still not been checked.
3. **Which round a submission and a code belong to.**
   - A submission's round is set by when it was received (Amendment 2, item 4): inside round 1's window, round 1; inside round 2's window, round 2. The round number a link or a submission carries is not used for this. (Amendment 1 fixed it to 1 on the four describer review pages.)
   - Each code belongs to one round. Invited codes issued for round 1 belong to round 1. Each invited code for round 2 has a number not issued in round 1, and it is given only to a person who did not take part in round 1. An open code belongs to the round in whose window the first submission under it, a consent record included, was received.
   - A code's submissions received in the other round's window are not used, and their number is reported. So a round-1 code cannot add to or replace its round-1 data in round 2.
   - Inside a round, "the last submission received inside the window" (Amendment 2, item 4) means inside that round's window.
4. **The invited route in round 2.**
   - At most 7 describers and 14 listeners are enrolled on the invited route in round 2, beside those of round 1. Later volunteers are put on a waiting list. The open route has no cap, as in round 1.
   - An invited describer's counterbalancing row continues the pattern of Amendment 2, item 6, by the number after the W: that number minus 1, modulo 4, plus 1 (so W08 gets row 4 and W09 row 1). An open describer's row comes from the code, as before.
5. **Consent and change of mind in round 2.**
   - Consent is given once, on the trial site, as in Amendment 3, item 1. For a round-2 code, the consent record must be received by 09:00 on 3 December 2026, in place of 22:00 on 29 November. It counts when it is of version v4 or v5 (v5 is the version the trial site shows in round 2), with every required box ticked.
   - **Change of mind.** For round-2 participants, the consent's change-of-mind deadline is 09:00 on 3 December 2026, Taipei time, in place of 12:00 on 30 November. Until then, a round-2 participant may withdraw, and a round-2 describer may change options A, A-1 and B, in the ways of Amendment 3, item 1. A round-2 describer's options in force are those of the latest `consent` submission or message received by then.
   - An invited round-2 person's receipt number (收件編號; Amendment 2, item 4) counts when it reached the owner before 09:00 on 3 December 2026.
   - For round-1 codes, every deadline stays as it was: consent records by 22:00 on 29 November, and changes of mind and receipt numbers before 12:00 on 30 November 2026.
6. **Reporting.**
   - As section 8.5 first planned, the main numbers pool both rounds. The targets of section 8.5 and the Stage I minimums are computed over the counted participants of rounds 1 and 2 together, and of both routes together (Amendment 2, item 8).
   - Each round's n and counts are always given. Each round's own medians are also shown, but only for a role in which that round has at least 3 counted participants.
   - Round 1's results are still reported on their own in this way, as frozen at 12:00 on 30 November 2026.
   - Nothing is dropped or chosen by result. Both rounds are always reported. The pooled numbers stay the main numbers whether they are higher or lower than either round's own. No person, round or route is left out except by the rules of section 8, Amendments 1–3 and this amendment.
   - Each dot of the dot plot is again labelled with its round, as in section 8.5. In Amendment 1 (under 8.5), "The dots of the dot plot carry no round label, and nothing is pooled across rounds." no longer applies.
   - Counts are given by round and by route: enrolled, counted and withdrawn, and the number left out under each rule, including the submissions not used under item 3.
   - Withdrawals and exclusions work as before. A withdrawal's answers are deleted, and it is reported as a count only. Codes starting with T are tests and are excluded.
   - **Freeze.** Round 1's numbers stay as frozen at 12:00 on 30 November 2026, as Amendment 6, item 1, says. Round 2's numbers and the pooled numbers are frozen at round 2's data lock, 09:00 on 3 December 2026. The video, the slides and the README use the same n.
7. **The slides, the README and the video after the text freeze.**
   - The freeze of the slides' and README's text at 12:00 on 2 December 2026 (section 8.5; Amendment 6, item 6) stands.
   - After it, the trial numbers, and only they, may be added to the slides, the README and the video, by 18:00 on 3 December 2026, Taipei time. They are the numbers of item 6: n and the counts, the medians, the per-person values, and whether each target is met, with the labels they need. No other text changes.
   - Amendment 6, item 6, named the link to the video as the one change planned after the freeze. This amendment adds the trial numbers as a second. The video link stays the other planned change. Amendment 6's text is not edited.
8. **Limitations, stated with the results.**
   - Round 2 runs for 21 hours; round 1 ran for almost five days. The two rounds' participants may differ in who they are and how they heard of the trial. This is one reason each round's own medians are shown when it has at least 3.
   - Round 2's participants used the redesigned site, and some may have used its English interface, which is a translation; the clips and the narration are the same in both interfaces.
   - The same person may take part in both rounds under different open codes. The inbox keeps no IP address or other identifier, so this cannot be ruled out or checked (Amendment 2, item 9). The trial site asks round-1 participants not to take part again. The exposure question asks about audio description met before taking part in this trial, so such a person may answer no for a clip they met only in round 1, and their round-2 data for it are then used.
   - The drafts are public on the trial site and stayed online after round 1 (Amendment 6, item 1). A round-2 participant may have heard or seen them before taking part. The exposure question asks about this, and a yes excludes that clip.
   - A round-2 participant can change their mind only until the window closes, so one who takes part near its end has little time to do so.

**What stays the same.** Everything else in section 8 and Amendments 1–3, for both rounds: the clips and their order (clip B first; each clip without description, then with it), the R16 drafts in the voice `zf_001`, the split points, the marks, the six listener ratings and the three describer ratings, the Chinese wording of every question, the comprehension questions and the SHA-256 of their key file, the English-dialogue question, the exposure, vision-status and experience questions and their rules, the two routes and the flat pay for invited codes only, the targets and how they are computed, the rule that groups smaller than 3 are never shown on their own, and the honesty rules of section 8.6. Sections 1–7, 9 and 10, Amendments 4 and 5, and [heldout-protocol.md](heldout-protocol.md) are not changed. Amendment 6 is not edited; this amendment departs from its items 1 and 6 only as items 1, 6 and 7 say.

### Amendment 8: round 2 extended to 15:00 on 3 December (3 December 2026)

Dated 3 December 2026, Taipei time. Written during round 2, after the decision it records had been made and put in place, and before round 2 was exported. It is not part of the tag. It changes no setting that the tag freezes, no number of any run, and nothing about round 1: its window, data, counts, rules and freeze stay as they were.

**Reason.** Round 2 was to close at 09:00 on 3 December 2026 (Amendment 7, item 1). At 08:05 that morning, one round-2 describer had consented and had not yet sent any writing. A describer needs about 2 hours, so that person could not finish by 09:00. Two listeners had consented and had not yet sent their answers, and submissions were still coming in: 12 round-2 submissions had arrived between 07:00 and 08:00. Round 2 is extended by six hours, to 15:00 on 3 December, so that people who had started could finish; until then the round stays open to new participants on the same terms. Like round 2 itself (Amendment 7), the extension rests on counts only, here raw counts of codes and records, not on any answer.

**When it was made.** The owner decided the extension at 08:06 on 3 December 2026, Taipei time, during round 2 and before its window closed. The latest round whose results had been seen was still the tag round, rows 0–13, as in Amendment 7. Elephants Dream had been read, on the tag, on 25 November. Round 1's data had been locked since 12:00 on 30 November. The decision used only head counts, taken from the names of the records the trial inbox stores: each name gives a record's kind, its code and the time it was received. The inbox's two daily counters, which hold only the number of submissions accepted in a UTC day, were also read. The assistant that took the counts read no record's content. Round 2 had not been exported. The owner had read no round-2 answer either. At 08:05, round 2 had 24 codes that were not tests: 6 describers, of whom 5 had sent their final page (the describers' final questions) and 1 had consented and had not yet sent any writing; and 18 listeners, of whom 16 had sent their answers and 2 had only consented. 12 round-2 submissions had arrived between 07:00 and 08:00. These are raw counts of codes and records, taken before any rule of section 8 or of the amendments was applied; they are not the counted participants of Amendment 2, item 7. The decision does not depend on any result value of either round (a time, a share, a mark, a rating or an answer).

**Changes.** Section 8 and Amendments 1–7 stay as written; their text is not edited. Where they differ from this amendment, this amendment applies, for round 2 and for the report that pools the two rounds. Round 1's rules and data are not changed.

1. **Round 2's window and data lock (Amendment 7, item 1).**
   - Round 2 runs from 12:00 on 2 December to 15:00 on 3 December 2026, Taipei time (+08:00), for describers and listeners. In the form the trial inbox uses, the window is `2026-12-02T12:00:00+08:00` to `2026-12-03T15:00:00+08:00`, the start included and the end excluded. Only the end changes: 15:00 on 3 December replaces 09:00.
   - Round 2's data are locked at 15:00 on 3 December 2026, Taipei time, when its window closes, in place of 09:00. Nothing received later is used, by any route, the fallback included.
   - Wherever Amendment 7 refers to round 2's window or its dates, it now means this window. A submission received at or after 09:00 and before 15:00 on 3 December is inside it, and is used under the same rules as any other round-2 submission.
2. **The other round-2 deadlines (Amendment 7, items 5 and 6).** Each of these is now 15:00 on 3 December 2026, Taipei time, in place of 09:00 (round-1 codes keep every deadline they had):
   - the time by which a round-2 code's consent record must be received (item 5);
   - the round-2 change-of-mind deadline, until which a round-2 participant may withdraw and a round-2 describer may change options A, A-1 and B (item 5);
   - the time before which an invited round-2 person's receipt number (收件編號) must reach the owner (item 5);
   - the freeze of round 2's numbers and of the pooled numbers, at round 2's data lock (item 6, under "Freeze").
3. **The consent form stays v5 (Amendment 7, item 5).** Its text is not changed. On 3 December a dated note was added at the top of the consent form on the trial site, in Chinese, and in the page's English note. The note says that every "9:00 a.m. on 3 December" for round 2 in the form now reads 3:00 p.m. that day: the end of the round; the deadlines to withdraw, to ask for deletion and for a describer to change their mind; and the time round 2's numbers are locked. It also asks describers to start by 12:30 p.m. (中午 12 點半) on 3 December, in place of the form's request to start on 2 December. It changes nothing else. A round-2 consent record counts, as before, when it is of version v4 or v5 with every required box ticked; it must be received by 15:00 on 3 December (item 2).
4. **The trial site and the inbox.**
   - The trial inbox was redeployed with the new end at 08:17 on 3 December 2026, Taipei time.
   - The trial site's pages now give 3:00 p.m. (下午 3 點) on 3 December as round 2's end, and ask describers to start by 12:30 p.m. (中午 12 點半) that day. The home page says the round was extended on 3 December from 9:00 a.m. This change (commit `afb1b5f` of the trial site) was pushed at 08:19 and served from 08:20.
   - The site's files are cached for up to 10 minutes, so a browser could show the old 09:00 text until about 08:31. Before 09:00, the old and the new versions accept the same submissions, so nobody was turned away by the change. A page opened before about 08:31 and not reloaded keeps the old end: after 09:00 its join and consent steps say round 2 has ended, issue no code and send no consent record, because they compare the device's clock with the end in the page's own script. The listening, writing, review and final-question pages do not check the time themselves, so answers sent from such a page are still received until 15:00.
   - No question, answer option or field that a page sends changed, and `payload.site_version` stays `v6` (Amendment 7, item 2).
5. **Export.** Round 2 is exported from the trial inbox no earlier than 15:05 on 3 December 2026, after its window has closed.
6. **Reporting: what came in during the extension (Amendment 7, item 6).** The report adds the number of used round-2 submissions received during the extension (at or after 09:00 and before 15:00 on 3 December 2026), by kind and by route, and the number of counted listeners and of counted describers with at least one used submission in it. These counts describe the extension. No result is split by them: what came in during the extension is analysed with the rest of round 2, and round 2 is pooled with round 1, as Amendment 7, item 6, says.
7. **The text freeze and the trial numbers (Amendment 7, item 7).**
   - The freeze of the slides' and README's text at 12:00 on 2 December 2026 (section 8.5) stands.
   - The only text change this amendment brings to the slides, the README, the docs and the video is round 2's end time (which is also its data lock), wherever they state it: 15:00 on 3 December in place of 09:00, with a reference to this amendment. This is a third change after the freeze, beside the two that Amendment 6, item 6, and Amendment 7, item 7, plan (the video link and the trial numbers). Where the slides, the README or the docs list the changes after the freeze, or the amendments that record a departure, they also name this amendment.
   - The trial numbers may still be added only until 18:00 on 3 December 2026, Taipei time. Amendment 7, item 7, is unchanged on this.
8. **Limitations, stated with the results (Amendment 7, item 8).**
   - In Amendment 7, item 8, "Round 2 runs for 21 hours" now reads 27 hours (12:00 on 2 December to 15:00 on 3 December). The rest of that bullet stands.
   - The extension was decided during round 2, from head counts, not from answers. A change made while a round is running is made knowing how far it has got; here that knowledge came only from the names of the inbox's stored records (kind, code, time received) and its daily counters, as under "When it was made", and from no record's content.
   - The messages sent to partner organisations on 2 December gave 09:00 on 3 December as the end. Some people who heard of the trial through them may not have known of the extension.

**What stays the same.** Everything else in section 8 and Amendments 1–3 and 7, for both rounds: round 2's start at 12:00 on 2 December, its material and rules, the two routes and the caps of Amendment 7, item 4, which submissions are used and when a participant is counted, the consent's text (version v5), the analysis, the pooling of the two rounds and each round's own medians when it has at least 3, the rule that groups smaller than 3 are never shown on their own, the deadline of 18:00 on 3 December for adding the trial numbers, and the honesty rules of section 8.6. Round 1's window, data, data lock and rules are not changed. Sections 1–7, 9 and 10, Amendments 4 and 5 and [heldout-protocol.md](heldout-protocol.md) are not changed. Amendment 6 is not edited; this amendment adds to the changes after the freeze that its item 6 plans only as item 7 above says. Amendment 7 is not edited; this amendment departs from its items 1, 5, 6, 7 and 8 only as items 1–3 and 6–8 above say.

### Amendment 9: round 2 extended to 16:00 on 3 December (3 December 2026)

Dated 3 December 2026, Taipei time. Written during round 2. It was drafted before the decision it records, so that it could be put in place quickly, and completed after that decision had been made and put in place, before round 2's final export. It is not part of the tag. It changes no setting that the tag freezes, no number of any run, and nothing about round 1: its window, data, counts, rules and freeze stay as they were.

**Reason.** Round 2 was to close at 15:00 on 3 December 2026 (Amendment 8, item 1). At about 11:45 that day, a counts-only check (under "When it was made") showed round 2's counted participants. Listeners: 11 counted, of 18 with a used result; 4 were in the sighted group and 3 preferred not to say. Describers: 2 counted, of 6 with used submissions; 4 answered that they had no experience. 2 open describers had consented and had sent nothing else. The inbox holds no round-1 record, so the check counted round 2 only. Round 1's counted n, which the owner has known since its lock, was not part of it, and the rule below was applied to round 2's counts alone. Round 2 alone had 2 counted describers, fewer than the 3 it needs for its own describer medians to be shown (Amendment 7, item 6). The owner invited more people after that check, then set a rule for a second extension, before the time at which it was to be applied:
- At about 12:47: extend round 2 to 16:00 if its counted describers are still fewer than 3 at 13:30.
- At about 13:12, the owner changed it: do not extend only if, by 13:30, round 2's counted describers have reached the number needed. The owner's words were taken to mean the describer participant target of 6 (section 8.1 and Amendment 1). What the counts were at that time was not recorded.
- At 13:30, the rule was applied to the last counts before then, those of 13:27 (under "When it was made"). Round 2 had 3 counted describers, fewer than 6, so round 2 was extended. 3 is the number the Stage I minimum for describers asks for, and the n the describer time ratio needs. So under the first rule, of 12:47, round 2 would not have been extended.

A describer needs about 2 hours, maybe 2.5, as the trial site says. By the receive times in the names of the inbox's records, the round-2 describers who had finished by about 11:45 took 25 to 124 minutes from their consent to their final page. Round 2 is extended by one hour, to 16:00 on 3 December, to give people invited late more time; until then the round stays open to new participants on the same terms. Describers are asked to start by 2:00 p.m. (item 4), which leaves them 2 hours, not 2.5. One who starts at 2:00 p.m. and needs as long as the slowest so far would not finish by 16:00. But 16:00 is the latest end that still leaves time to add the trial numbers by 18:00 on 3 December (Amendment 7, item 7), so round 2 is not extended again (item 1).

**When it was made.** The extension was decided at 13:30 on 3 December 2026, Taipei time, during round 2 and before its window closed, by the rule under "Reason": the owner set it at about 12:47 and changed it at about 13:12, and it was applied at 13:30. The latest round whose results had been seen was still the tag round, rows 0–13, as in Amendments 7 and 8. Round 1's data had been locked since 12:00 on 30 November. Unlike Amendment 8, this decision used counted head counts: how many participants the rules of section 8 and the amendments count, as `analyze.py` applies them. These depend on the answers to the vision-status and experience questions (Amendment 2, items 5 and 6) and to the exposure question (Amendment 1). They also depend on whether a participant sent the answers and halves that being counted needs (Amendment 2, item 7). They were read through a counts-only check, `stage2/pilot/count_eligible.py`, which runs `analyze.py`'s own analysis in memory, and a live watcher, `stage2/pilot/watch_eligible.sh`, which runs that check every few minutes. Both print only head counts. The watcher's line also gives the clock time and the number of records on the server. The full check also lists `analyze.py`'s input warnings, which are about records and codes, not answers. For them, the owner exported the inbox, from about 11:30, into a separate interim folder, not the one used for round 2's final export (item 5), and ran the tools. The assistant read only their printed counts and, as for Amendment 8, the names of the inbox's records (kind, code, time received). The tools print no result value, and the assistant read none: no time measure, share, mark, rating, comprehension answer, median, per-person value or whether an outcome target is met. The only times read were the receive times in the names of the inbox's records. The describers' 25 to 124 minutes (under "Reason") were taken from them: wall-clock time between two records, not the active time the analysis measures. The decision does not depend on any result value of either round. Repeated counts can show one person's answers to the eligibility questions, and whether that person sent what being counted needs (whether that person is counted), never an outcome. At the decision, the counts were those the watcher printed at 13:27, for round 2 on the open route. Listeners: 11 counted, against a participant target of 12; 5 were in the sighted group and 3 preferred not to say. Describers: 3 counted, against a participant target of 6 and a Stage I minimum of 3; 6 answered that they had no experience, and 2 had not yet answered the experience question. The describer time ratio's n was 3, with 3 needed, and also 3 without describers who used their own tools. 1 listener and 3 describers had consented and had sent nothing else. The server held 132 records. Two codes in the inbox, `W97` and `L98`, are not issued codes: neither is an open code nor an invited number issued for round 2. Who sent them is not known. Their submissions are not used and are not counted, and their number is reported (Amendment 2, item 1: a submission under any other code is not used, and the number of such submissions is reported). `L98` sent one consent record, at 03:18, so it was one of the 2 listeners that Amendment 8 counted at 08:05 as having only consented.

**Changes.** Section 8 and Amendments 1–8 stay as written; their text is not edited. Where they differ from this amendment, this amendment applies, for round 2 and for the report that pools the two rounds. Round 1's rules and data are not changed.

1. **Round 2's window and data lock (Amendment 8, item 1).**
   - Round 2 runs from 12:00 on 2 December to 16:00 on 3 December 2026, Taipei time (+08:00), for describers and listeners. In the form the trial inbox uses, the window is `2026-12-02T12:00:00+08:00` to `2026-12-03T16:00:00+08:00`, the start included and the end excluded. Only the end changes: 16:00 on 3 December replaces 15:00.
   - Round 2's data are locked at 16:00 on 3 December 2026, Taipei time, when its window closes, in place of 15:00. Nothing received later is used, by any route, the fallback included.
   - Wherever Amendments 7 and 8 refer to round 2's window or its dates, they now mean this window. A submission received at or after 15:00 and before 16:00 on 3 December is inside it, and is used under the same rules as any other round-2 submission.
   - Round 2 is not extended again. 16:00 is the latest end that still leaves time to add the trial numbers by 18:00 on 3 December (Amendment 7, item 7).
2. **The other round-2 deadlines (Amendment 8, item 2).** Each of these is now 16:00 on 3 December 2026, Taipei time, in place of 15:00 (round-1 codes keep every deadline they had):
   - the time by which a round-2 code's consent record must be received (Amendment 7, item 5);
   - the round-2 change-of-mind deadline, until which a round-2 participant may withdraw and a round-2 describer may change options A, A-1 and B (Amendment 7, item 5);
   - the time before which an invited round-2 person's receipt number (收件編號) must reach the owner (Amendment 7, item 5);
   - the freeze of round 2's numbers and of the pooled numbers, at round 2's data lock (Amendment 7, item 6, under "Freeze").
3. **The consent form stays v5 (Amendment 8, item 3).** Its text is not changed. The dated note at the top of the consent form on the trial site, in Chinese and in the page's English note, now says that round 2 was extended twice, first to 3:00 p.m. (下午 3 點) and then to 4:00 p.m. (下午 4 點) on 3 December. It gives 4:00 p.m. where it gave 3:00 p.m.: the end of the round; the deadlines to withdraw, to ask for deletion and for a describer to change their mind; and the time round 2's numbers are locked. It asks describers to start by 2:00 p.m. (下午 2 點) on 3 December, in place of 12:30 p.m. (中午 12 點半). It changes nothing else. A round-2 consent record counts, as before, when it is of version v4 or v5 with every required box ticked; it must be received by 16:00 on 3 December (item 2).
4. **The trial site and the inbox.**
   - The trial inbox was redeployed with the new end at 13:31 on 3 December 2026, Taipei time.
   - The trial site's pages now give 4:00 p.m. (下午 4 點) on 3 December as round 2's end, and ask describers to start by 2:00 p.m. (下午 2 點) that day. That is not 1:30 p.m., as first drafted, because 1:30 p.m. had passed when the change went live. The pages still say a describer needs about 2 hours, maybe 2.5; from 2:00 p.m. to 4:00 p.m. there are 2 hours. The home page says the round was extended on 3 December from 9:00 a.m. to 3:00 p.m., then to 4:00 p.m. This change (commit `b873181` of the trial site) was pushed at 13:31 and served from 13:32.
   - As in Amendment 8, item 4, the site's files are cached for up to 10 minutes, so a browser could show the old 15:00 text until about 13:43. Before 15:00, the old and the new versions accept the same submissions, so nobody was turned away by the change. A page opened before about 13:43 and not reloaded keeps the old end: after 15:00 its join and consent steps say round 2 has ended, issue no code and send no consent record. The listening, writing, review and final-question pages do not check the time themselves, so answers sent from such a page are still received until 16:00.
   - No question, answer option or field that a page sends changed, and `payload.site_version` stays `v6` (Amendment 7, item 2).
5. **Export (Amendment 8, item 5).**
   - Round 2's export from the trial inbox starts no earlier than 16:05 on 3 December 2026, after its window has closed, in place of 15:05. It is run twice: the second run checks that nothing was left to download.
   - The interim exports made from about 11:30 for the counts-only check (under "When it was made") are not this export, and no number in the report is taken from them. They are deleted after the final export. A withdrawal's data are deleted from them too (Amendment 7, item 6).
6. **Reporting: what came in during this extension (Amendment 7, item 6; Amendment 8, item 6).** The report adds the number of used round-2 submissions received during this extension (at or after 15:00 and before 16:00 on 3 December 2026), by kind and by route, and the number of counted listeners and of counted describers with at least one used submission in it. These counts describe this extension. No result is split by them: what came in during it is analysed with the rest of round 2, and round 2 is pooled with round 1, as Amendment 7, item 6, says. Amendment 8's own counts, for 09:00 to 15:00, are reported as they are, beside these.
7. **The text freeze and the trial numbers (Amendment 7, item 7; Amendment 8, item 7).**
   - The freeze of the slides' and README's text at 12:00 on 2 December 2026 (section 8.5) stands.
   - The only text change this amendment brings to the slides, the README, the docs and the video is round 2's end time (which is also its data lock), wherever they state it: 16:00 on 3 December in place of 15:00, with a reference to this amendment. It updates the change after the freeze that Amendment 8, item 7, records (round 2's end time) and adds no other. Where the slides, the README or the docs list the changes after the freeze, or the amendments that record a departure, they also name this amendment.
   - The trial numbers may still be added only after round 2's data lock, now 16:00, and by 18:00 on 3 December 2026, Taipei time. Amendment 7, item 7, is unchanged on this.
8. **Limitations, stated with the results (Amendment 7, item 8; Amendment 8, item 8).**
   - In Amendment 7, item 8, "Round 2 runs for 21 hours", which Amendment 8 made 27 hours, now reads 28 hours (12:00 on 2 December to 16:00 on 3 December). The rest of that bullet stands.
   - This extension was decided during round 2, by a rule on counted head counts, which depend on participants' answers to the vision-status, experience and exposure questions; Amendment 8's rested only on the names of the inbox's records. The rule was set at about 12:47 and changed at about 13:12, while the counts were being watched, and applied at 13:30. A change made while a round is running is made knowing how far it has got; here that knowledge included how many participants were counted and why the others were not, but no result value, as under "When it was made".
   - The messages and pages seen before this amendment gave 09:00 or 15:00 on 3 December as the end. Some people may not have known of this extension.

**What stays the same.** Everything else in section 8 and Amendments 1–3, 7 and 8, for both rounds: round 2's start at 12:00 on 2 December, its material and rules, the two routes and the caps of Amendment 7, item 4, which submissions are used and when a participant is counted, the consent's text (version v5), the analysis, the pooling of the two rounds and each round's own medians when it has at least 3, the counts of Amendment 8's extension (09:00 to 15:00), the rule that groups smaller than 3 are never shown on their own, the deadline of 18:00 on 3 December for adding the trial numbers, and the honesty rules of section 8.6. Round 1's window, data, data lock and rules are not changed. Sections 1–7, 9 and 10, Amendments 4 and 5 and [heldout-protocol.md](heldout-protocol.md) are not changed. Amendment 6 is not edited. Amendments 7 and 8 are not edited; this amendment departs from them only as items 1–3 and 5–8 above say.

### Amendment 10: data-quality disclosure after round 2's data lock (3 December 2026)

Dated 3 December 2026, Taipei time. Written after round 2's data lock (16:00) and after the trial results were first published: branch `stage2` was pushed at about 17:20 that day (commits `447399a` and `d7ecf50`). It is not part of the tag. **It is mainly a disclosure.** It changes no number computed under section 8 and Amendments 1–9, and nothing about round 1. The few points where it departs from earlier rules are listed at its end. Every trial number stands as computed by `analyze.py` and frozen at 16:00 on 3 December (Amendment 9, item 2).

**Reason.** A check of the trial report's per-person tables found answer rows that are identical across codes, and describer times that cannot reflect the task. The protocol has no rule for either:
- "No counted submission is removed because of its answers" (Amendment 2, item 9).
- "Nothing is dropped or chosen by result" (Amendment 7, item 6).
- Repeats under different open codes "cannot be ruled out or checked" (Amendment 2, item 9).

This amendment does four things:
- It records what was found.
- It shows an exploratory side by side next to the pre-registered results, never in their place (in the manner of section 9).
- It corrects text in the README, the judges' guide and the slides that relied on records now in question, and records the clarity edits made the same evening (item 5).
- It resolves the open question of publishing full participant codes.

**When it was made, and from what.**
- **When.** The check started shortly before the push and finished after it. The latest round whose results had been seen was still the tag round, rows 0–13, as in Amendments 7–9. Elephants Dream had been read, on the tag, on 25 November. Every trial result (round 1, round 2 and the pooled analysis) had been seen by then. The criteria of the side by side (item 4) were set after the results, and the facts of item 1, had been seen.
- **Sources.**
  - The public trial report's per-person tables.
  - The names of the trial inbox's stored records (kind, code, time received), as in Amendments 8 and 9.
  - The trial site's code, including a local test that sent nothing.
- **What was not read.** No record's content beyond what the report publishes was read for it.
- **Why after 18:00.** The text changes of item 5 are made after 18:00 on 3 December 2026. That limit is this protocol's own (Amendment 7, item 7). The contest's final deadline is 17:00 on 4 December 2026, Taipei time.

**Changes.** Section 8 and Amendments 1–9 stay as written; their text is not edited.

1. **What was found.**
   - **Identical listener rows.** 9 of the 18 counted listeners (11 blind or low vision, 7 sighted) fall into 3 sets of rows identical in all 16 answers the report shows per listener: one set of 5 codes (4 blind or low vision, 1 sighted) and two sets of 2 (sighted).
     - In the set of 5, clip B's comprehension question is unanswered and clip A's is answered.
     - One more blind or low-vision row agrees with the set of 5 on every answer it gives and leaves four ratings blank. It is not identical, so it is not in a set.
   - **Listening times.** Playing both clips plain and then described takes about 330 s. Checked for all 18 counted listener codes: for 6 of them (4 of the 11 blind or low-vision listeners, 2 of the 7 sighted), the listening result was received less than 330 s after the code's first consent record, between 6 s and about 4 minutes; 4 of these 6 are in the sets. This does not show by itself that the audio was not played: answers can be given before a code exists, and a consent record can arrive late.
   - **Identical describer records.** Two describers' edited-half measures are identical in every share, lines added, edit distance and mark count: one counted describer, and one open describer who answered that they had no experience. Their times and ratings differ.
   - **Describer times outside the task.**
     - One counted describer's from-scratch half recorded about 95 minutes for 42 s of film. It is the half with a timed stretch over 60 minutes that the report counts. It gives that describer's ratio of 0.04; without it the ratio is 0.25.
     - One open describer who answered that they had no experience recorded under 10 s on three halves. For each half, the last record received in the window is used (Amendment 2).
2. **What the trial site allows.** No cause has been established.
   - A listening result can be sent with a code alone, and the page does not record whether any recording was played.
   - When one browser tab is pointed at a new code, the listening page reloads without clearing its form. In Firefox the browser can restore the previous answers under the new code. The rows found differ from what this alone produces.
   - The review pages keep progress per browser and clip half, not per code, and 換另一個人 does not clear it.
   - The inbox keeps no identifier (Amendment 2, item 9).
3. **The pre-registered results stand.**
   - The targets are judged only on the analysis of section 8.5 and Amendments 1–9: listeners 3.50 of 5 (n = 11), not met; describers 1.02 (n = 5), not met.
   - Every other value in the trial report also stands as computed.
   - Under item 1, nothing is removed, merged or relabelled as fraud.
   - A participant who gives Ted their own code can still ask for deletion, as the consent form says. A deletion is reported as a withdrawal, as a count only (Amendment 2).
4. **An exploratory side by side, not pre-registered.**
   - It is added to the trial report under "Data quality (Amendment 10)". Its criteria are applied to every code:
     - **(a)** where listening results are identical across codes in every answer the report shows, one row of each set is kept, in the group most of the set belongs to; where a describer's edited halves, taken together, match another code's in every share, lines added, edit distance and mark count the report shows (their times may differ), a counted describer's are kept and the other code's edited halves are left out of the time measures (its ratings stay);
     - **(b)** a half with under 10 s of active time, or with a single timed stretch over 60 minutes, is left out of the time measures.
   - Groups smaller than 3 are not shown.
   - **Results.**
     - Under (a), the blind and low-vision listeners' mean overall rating has a median of 4.00 (n = 8). This is not a result against the target, which stays not met at 3.50 (n = 11).
     - Their rated understanding (1 to 5) still rises with the draft: clip B 1 → 4, clip A 2.5 → 4 (n = 8). The described version is always heard second, so the rise includes the effect of hearing the clip twice (section 8.5).
     - The describers' median stays 1.02 (n = 5) under (a) and under (a) with (b).
     - Cuts of whole describers, which are not among the criteria, move it either way: 1.19 (n = 3) without the two counted describers in question, and 0.69 (n = 4) without the one with the least total time.
5. **Text corrections.** In the README, `docs/RESULTS-B70.md`, `docs/JUDGES.md` and the slides (the clarity edits also name the other files they touch):
   - **Reworded.** The line "2 of 5 experienced describers edited in 4 % and 36 % of their from-scratch time" (the slides: "4–36 %") no longer leads. It now gives all five counted describers' ratios beside the two under 0.5, and notes that both of those records are among those of item 1. Naming only the two lowest of five would be choosing by result (Amendment 7, item 6), so all five are shown.
   - **Reworded.** "Understood more" now reads "rated their understanding higher". The understanding item is a rating from 1 to 5 (section 8.4), and the comprehension answers have not been judged.
   - **Added.** Each listener rise now also gives its value with identical submissions counted once, beside the published value: in the README, `docs/RESULTS-B70.md` and `docs/JUDGES.md`, and on the slides in the trial slide's headline. The slides' summary tiles show clip B's rise, which is the same counted once (1 → 4, n = 8), and clip A's (3 → 4), whose counted-once value (2.5 → 4) is in the trial slide's headline; they point to the trial slide.
   - **Added.** A short data-quality note (on the slides, on the trial slide), pointing to the side by side in the trial report (item 4).
   - **Added.** Beside the newcomers' would-use median, the counted describers' median on the same question (3 of 5, n = 5), in the README, `docs/RESULTS-B70.md`, `docs/JUDGES.md` and on the trial slide.
   - **Clarified.** The slides' summary tiles name the clip their rise is for (clip B, chosen by a rule that favours the draft, section 8.2). The promises slide shows the trial targets' status (not met). The cost slide gives the describers' median edit ratio (1.02, n = 5; target not met).
   - **Named.** Where the README and the docs list the changes after the text freeze, they name this amendment.
   - **Clarity edits, the same evening.** Wording that adds no trial value not already in the README's What worked list or the trial report: the title slide names the intended buyers (describers at studios and broadcasters whose films cannot be uploaded); the workflow slide adds that a voice artist can take the delivered files; the one-card slide adds row 3's power medians over each whole run, planted-error test included (card 0 182.4 W, both CPU packages 235.1 W), and row 1's idle power (card 0, 97.0 W), from `results/stage2-rc1/energy.txt`; the trial slide says "Analysis plan fixed in advance" in place of "Analysis plan and answer keys fixed in advance", adds the listeners' content and voice-clarity medians (4 of 5 on both clips) under their dot plot, says each round's n once where one round holds everyone, and its dot plots' key names only the rounds that have dots; the describer dot plot's axis reaches 2.5, so the 2.14 ratio is drawn at its value rather than at the 1.5 edge; the price slide says its cloud scenario is for buyers who can upload; the go-to-market slide's buyer cell says "where the trial's invitations went" in place of "where the trial recruited"; the promises appendix adds the Stage I commitment to test prices with studios (proposal p.13: not done; a paid pilot is sought for February) and marks the low end of the describer range as a record in question; the plan appendix quotes the Stage I pilot plan ("Pilots via Taiwan AD associations"), marks it changed, and says that everyone counted came through the open link. The judges' guide puts the trial's results as bullets ahead of the list of what did not pass, which is unchanged, and adds a table of measured B70 values with their rows. The README adds a short summary under Start here, with the listener rise's counted-once value. The README and the judges' guide add the comprehension answers, not judged, to what is not measured. The tag results' README updates its trial line, and `SHA256SUMS` that file's hash. The English demo page adds a note on line 1 of its transcript. The YouTube description and the bhuntr project summary quote the listener values of the README's What worked list, with n, the clip-B rule and the heard-second caveat, and point to the trial report for the targets and data quality. A second pass the same evening, after a mock judges' panel, adds wording, and values already in the tag results, the README or the references; it adds no trial value not already in the README or the trial report. The hardware is named "ASUS UGen Intel Arc Pro B70" on slides 1 and 7, on A2, A4 and A11, and in `docs/ARCHITECTURE.md`. Slide 1's number cards say "median of 5 runs on frozen code", "two cards, 24 hours, one run" and "one offline run (exploratory)". Slide 2 says the 2–3 months run from script to mix, and adds that only about 7% of requested YouDescribe videos have been described (Northeastern University, 2025). The listener tiles on slides 3, 6 and 20 add the counted-once value (1 → 4, n = 8, exploratory), as on slide 15. Slides 4 and 9 also give the subtitle overlap per content minute (0.132–0.236 s; 0.199 s). Slide 5 adds that row 3 caught 40 of 40 easy planted errors in every run. Slide 7 lists the Intel stack first (vLLM XPU v0.33.0 with one card per server, Whisper INT8 on OpenVINO GenAI, oneCCL pinned to the socket, power from xpu-smi and RAPL), then the measured choices, with vllm#53480 (7 of 8 full films on v0.26, 0 of 5 on v0.33.0) and llm-scaler-vllm 1.5 as fallback (0 of 3), and last what is next and not measured: media-engine decode for 4K, HEVC and AV1, and graph mode (the servers ran `--enforce-eager`). Slide 10 leads with the two-card scaling in the form of section 3.7 (2 × 3.224 × 0.989 = 6.38, row 10 against row 3), with Rush and Bilingual on one line. Slide 12's energy tile adds 0.704 Wh net of idle and 0.109 kWh a content hour (computed). Slide 13 adds the verifier on the held-out film (easy planted errors 40 of 40 in every run; hard 103 of 120 over 3 runs, the set's limit of 103; row 5). Slide 14 adds the AD guidance the drafts are built to (ACB, DCMP). Slide 16's GapCaster cost cell gives about US$0.03 of electricity a content hour (an estimate from row 3 at an assumed US$0.20/kWh), and its manual turnaround says "script to mix". Slide 17 says the measured Station is one B70 and one Xeon 6787P socket, and that where a film cannot be uploaded the alternative is description by hand, where any saving is in describer time, which a February pilot, none agreed yet, would measure. Slide 18 gives the share of Taiwan's first public AD subsidy left unclaimed (about 80%, Business Today, 2019), states Stage I's planned 24 content hours a day per card, one card's estimated 77 and two cards' measured 128 in separate sentences, and asks for the seeded unit to size the Station's CPU. A11's last row says "clarity edits across the deck". Slides 7, 14, 17, 18 and 20 and A2 were shortened or re-spaced to fit. The README adds a B70 table at the top of Models and hardware (with vllm#53480, and graph mode as not tested) and moves its note on changes after the text freeze to a closing section, with a link where the note stood; the judges' guide adds a "More detail" heading after its summary; the README, the judges' guide and `docs/RESULTS-B70.md` say "with clarity edits" in place of "with a few clarity edits". The English demo page adds "Close your eyes, press play, and listen to 1:08–1:22." above the player, and its transcript note adds that line 9 reads the headline without saying it is one. The YouTube description adds who GapCaster is for and the one-card peak of 27.0 GB; the bhuntr summaries add who it is for, and the 150-word one the hardware's name.
   - **Departure.** The "What worked" lists published at about 17:20 went beyond "the trial numbers … with the labels they need" (Amendment 7, item 7). The changes of this item are made after 18:00. Both depart from Amendment 7, item 7, and from Amendments 8 and 9, item 7, and this amendment records them.
   - **The video** carries no trial numbers (its segment 8 uses the variant without trial data). After 18:00 its pauses were shortened, from 7 min 55 s to 6 min 57.5 s (version 3.2): the narration, pictures, recorded takes and numbers are the same; only the still ends of some shots were cut, and the original score was re-fitted to the shorter cut.
6. **Labels in place of codes.**
   - The trial report's per-person values are listed under labels in place of the participants' open codes: V01–V11, S01–S07, D01–D05 and N01–N08. No value changes.
   - Section 8.6 asks for per-person values "under a code"; the consent form promises results under anonymous codes. Listing the values under labels departs from that wording of section 8.6; every per-person value is still shown, one row per participant.
   - An open code is what a person gives Ted to ask for deletion, and anyone who knows a code may ask (consent form, section 5), so codes are no longer listed.
   - The version first published on 3 December listed the full codes in the same order. It remains in the repository's history.
7. **Limitations, stated with the results** (added to the list of Amendment 2, item 9): "Some open submissions are identical across codes, and some describer halves have recorded times outside the task. They are counted as the rules say, and an exploratory side by side is shown next to the results (Amendment 10)."
8. **The video link.** Amendment 6, item 6, plans the link for 3 December. It may be added up to the contest's deadline, 17:00 on 4 December 2026, Taipei time; where the text says it is added on 3 December, that date is corrected to the day it is actually added.

**What stays the same.** Everything else, for both rounds:
- the targets and how they are computed;
- every number of the trial report;
- the freeze of round 1's numbers (12:00 on 30 November) and of round 2's and the pooled numbers (16:00 on 3 December);
- the rule that no counted submission is removed because of its answers;
- the rule that groups smaller than 3 are never shown on their own;
- the honesty rules of section 8.6, except that per-person values are listed under labels (item 6).

Sections 1–7, 9 and 10, Amendments 1–9 and [heldout-protocol.md](heldout-protocol.md) are not edited. This amendment departs from Amendment 7, item 7, and from Amendments 8 and 9, item 7, as item 5 says; from Amendment 6, item 6 (the video link added on 3 December), as item 8 says; and from section 8.6's "per-person values under a code", as item 6 says. Item 7 adds to the limitations of Amendment 2, item 9. It departs from nothing else.

### Amendment 11: corrections after a final check (4 December 2026)

Dated 4 December 2026, Taipei time. Written after a final check of the submission on the night of 3–4 December: six separate AI-assisted reviews (Claude) of the public repository's links, a judge's reading path, numbers across documents, rules and licences, the trial site, and a fresh clone; each finding was then re-checked in a second AI-assisted pass, and this amendment's own text was reviewed the same way before it was pushed. It is not part of the tag. **It changes no number and no result.** Every tag number, every trial number, the targets and their status (not met), and the data-quality disclosure of Amendment 10 stay as they are. It corrects wording and links that were wrong or hard to follow, records two publications, and names Spring's source.

**When it was made.** The latest round whose results had been seen was still the tag round, rows 0–13, as in Amendments 7–10. Elephants Dream had been read, on the tag, on 25 November. Every trial result (round 1, round 2 and the pooled analysis), and the data-quality findings of Amendment 10, had been seen.

**Changes.** Sections 1–10, Amendments 1–10 and [heldout-protocol.md](heldout-protocol.md) stay as written; their text is not edited.

1. **Links under Start here.** The README's Start-here row adds links to the hardware architecture (`docs/ARCHITECTURE.md`, with its diagram) and to "Models and hardware". The contest asks the repository to include both; both were already in it, one click further in. The row's link to `docs/JUDGES.md` is now labelled "Judges' guide", so that it no longer has the same name as the README's own "For judges" section.
2. **Reproduction commands.**
   - The judges' guide's command for the unit tests without a B70 now creates and activates the virtual environment first (`uv venv --python 3.11 --allow-existing && source .venv/bin/activate`), as the README's Quick start does; `--allow-existing` keeps a virtual environment that is already there. Without the first step, `uv pip install` in a fresh clone either stops (no virtual environment found) or installs into another virtual environment: one already active, or one whose Python comes first on PATH.
   - The README's step 4 and the judges' guide now say that `deploy/b70/up.sh` is run from branch `stage2`: the tag `stage2-rc1`, which step 3 checks out, has no `deploy/` folder.
   - The README's unit-test comment now names the `[zh]` extra (opencc) among the reasons tests are skipped, and the judges' guide's line gives the same list. With `.[dev]` alone, on a Mac with ffmpeg and Node.js on PATH, 209 tests passed and 394 were skipped; without ffmpeg or Node.js, the tests that need them are skipped too.
3. **The judges' guide's name.** "A two-minute guide" becomes "a guide for judges": in the guide's title, in the README (its pointer to the guide, and its project layout) and on the English demo page. The guide's short version is the part above "More detail".
4. **Three slide details** (deck version 3.5, 4 December; no number changes):
   - the go-to-market slide (18): the one-card machine time ("about 77 a day", an estimate) now names the rate it is computed from, row 3's measured rate (3.224 content minutes per wall minute, as in the judges' guide and the appendix); it had named the 18.5 s figure, from which the same estimate rounds to 78;
   - the review-page slide (14) glosses the trial site's button 送出 as "Send";
   - the summary slide (20) points to the judges' questions (A10) and to how the numbers are measured (A1).

   The appendix also names this amendment where it lists the changes after the freeze (A11). Its links to the protocol (A8, and reference 35 on A15) say "Amendments 1–11"; reference 35, whose link is the pre-registered commit, now says that the latest text is linked on A8. The version mark on every page reads "deck v3.5 · 4 Dec 2026".
5. **Named, and the trial's tense.**
   - Where the README, the judges' guide and `docs/RESULTS-B70.md` list the changes after the text freeze, they now count five and name this amendment; the judges' guide's section on departures names it too.
   - Round 2 closed at 16:00 on 3 December. The README's Trials section says the trial "ran" on the trial site and that anyone 18 or older "could" take part; the judges' guide and `docs/RESULTS-B70.md` call the trial site the place where the trial "ran", and the judges' guide says the trial inbox accepted answers again only inside round 2's window, which closed at 16:00 on 3 December.
6. **Published, with no change to any number.**
   - Row 13's release archive, `stage2-rc1-row13-extra.tar.gz` (23,790,638 bytes, SHA-256 `23a155380c0aeee494336b39301d75c2dd0e16c8cf440baac6fc996a6a1fb5b7`), is published as the GitHub release `stage2-rc1` on the existing tag; the tag does not move. Its link replaces `RELEASE_URL_TBD` in `results/stage2-rc1/README.md` (commit `7694347`, 4 December, 00:51).
   - The trial site (repository `tedinroc/gapcaster-trial`, commits `05b9386` and `85d6535`, 4 December). Its front page says that the trial ended at 16:00 on 3 December 2026 and links the trial report and the English demo page; its round-2 notice is in the past tense, without the link to the join page. The English demo page adds one hint under the review-page button (press Save, or Approve, on a line before using the download buttons) and calls the judges' guide "A guide for judges". The trial's other pages, the questions and the recordings are unchanged.
7. **Spring's source.** The README names Spring's input as "the Wikimedia Commons copy". That file is `File:Spring - Blender Open Movie.webm` (https://upload.wikimedia.org/wikipedia/commons/a/a5/Spring_-_Blender_Open_Movie.webm; 81,781,205 bytes; SHA-1 `1019c65769c155771bc178a10372e958ce4ee1fc`, as Commons lists it; 464.141 s). Its length agrees with the tag's records for Spring (464.13 s decoded, 464.1 s of content). The copy on the host was not checksummed again for this amendment.

**What stays the same.** Every measured or reported result number in the README, the judges' guide, `docs/RESULTS-B70.md`, the trial report and the slides; the targets and their status; the data-quality disclosure (Amendment 10); the video and its link; the tag and its results.

**Departure.** These changes are text, not trial numbers, made on 4 December, after the text freeze (section 8.5) and after 18:00 on 3 December. They depart from section 8.5's freeze, from Amendment 6, item 6 (which planned the video link as the one change after the freeze), and from Amendment 7, item 7 (and Amendments 8 and 9, item 7), which allowed no other text change; this amendment records them. It departs from nothing else.

### Amendment 12: corrections after the final verification (4 December 2026)

Dated 4 December 2026, Taipei time. Written after a last check of the live submission later on the night of 3–4 December, once Amendment 11 was pushed: nine separate AI-assisted reviews (Claude) of the contest rules, the slides, a judge's path through the repository, the numbers across documents, a fresh clone, the trial site, the video's public text, privacy and media, and a judge's reading of the slides; each finding was then re-checked in two more AI-assisted passes. A draft of this amendment was reviewed the same way before it was published. It is not part of the tag. **It changes no result number.**

**When it was made.** The latest round whose results had been seen was still the tag round, rows 0–13, as in Amendments 7–11. Elephants Dream had been read, on the tag, on 25 November. Every trial result (round 1, round 2 and the pooled analysis), and the data-quality findings of Amendment 10, had been seen.

**Changes.** Sections 1–10, Amendments 1–11 and [heldout-protocol.md](heldout-protocol.md) stay as written; their text is not edited.

1. **The weapon shot on the trial site.** Amendment 6, item 2, withheld the picture of shot S015 (74.083–79.375 s, a weapon on screen) in the published sample and on the English demo page, and `results/stage2-rc1/README.md` says this project publishes no *Tears of Steel* picture from that span. The trial site's clip A pages still showed it: the four review videos (`review/A-1/` and `review/A-2/`, `clip.mp4` and `clip_with_ad.mp4`), the second half of clip A on the writing page (`media/write/A_h2.mp4`) and line AD006's thumbnail on `review/A-2/`. In those five videos the shot's picture is now black (frames 1778–1904; frames 768–894 in `A_h2.mp4`, which starts at 42.083 s), as in the sample. AD006's thumbnail is now the demo page's "picture withheld" tile, with the alt text 畫面不公開（畫面中有武器）, "picture withheld (weapon on screen)". Both changes are trial-site commit `de92fc9` (repository `tedinroc/gapcaster-trial`). Each file's sound is copied unchanged, and its frame count and length are the same. No line, question, answer or audio recording changes. The trial ran with the clips as they were; this change comes after it ended. The earlier files stay in that repository's history (commit `85d6535` and before, which Amendment 11 cites), as the Stage I samples stay in this one (Amendment 6, item 7); neither history is rewritten.
2. **Two slide details** (deck version 3.6, 4 December; no result number changes):
   - the differentiation slide (16) gave cloud AI audio description's turnaround as "Not published". The slide's own sources publish it: 3Play Media lists its AI tier as "Immediate" and U-M lists machine-generated description at 12 hours (references 3 and 4, the pages the slide's cloud prices come from). The cell now reads "Immediate to 12 h after upload (3Play, U-M)";
   - the price slide's (17) chart title read "US$4,500 workstation at the measured speed (not measured)". It now reads "a US$4,500 workstation (hypothesis) at the Station's measured speed": the price is a hypothesis, and the speed is the one measured on the Station.

   The appendix marks the final package done and names this amendment where it lists the changes after the freeze (A11). Its links to the protocol (A8, and reference 35 on A15) say "Amendments 1–12", and the version mark on every page reads "deck v3.6 · 4 Dec 2026".
3. **Wording in the README, the judges' guide, `docs/RESULTS-B70.md` and `docs/ARCHITECTURE.md`.**
   - The README's Trials section now says that round 2 "added" participants, that its data "were locked when it closed", and that the trial site is where both rounds "ran". Amendment 11, item 5, put two of the section's sentences in the past tense (the trial "ran"; anyone "could" take part); these three sentences, in two places, were missed. `docs/RESULTS-B70.md` is now in the past tense too. In The human trial, the trial "ran" online only, round 2 "added" participants and its data "were locked when it closed", and the inbox "accepted" answers again only inside round 2's window and "refused" them outside it. In the list of what was open after R20, round 2 "ran" 2–3 December. The dated notes of 1 December, in the README and `docs/RESULTS-B70.md`, keep that date's tense. In the judges' guide, the second round "added" participants and the trial "measured" review time.
   - `docs/ARCHITECTURE.md` listed the trial under "Not measured yet", as run on 25–29 November, with its results "reported separately (placeholder …)". The trial is no longer in that list; the page's opening now says the trial is not part of the tag, ran after the tag was made in two rounds, and has its results in `docs/RESULTS-B70.md`.
   - Where the README and `docs/RESULTS-B70.md` give the counted-once rise for clip B (1 → 4, n = 8), they now add that clip B was chosen by a rule that favours the draft, as they do wherever clip B's rise is given.
   - The judges' guide's data-quality note now gives the describers' n beside their counted-once median (1.02, n = 5), as the README and `docs/RESULTS-B70.md` do.
   - Where the README, the judges' guide and `docs/RESULTS-B70.md` list the changes after the text freeze, they now count six and name this amendment, with its time: later in the early hours of 4 December, after Amendment 11. The judges' guide's section on departures names it too.
4. **The release notes.** The notes of the GitHub release `stage2-rc1` now say to unpack the archive at the root of a clone of the default branch, because the tag's own tree has no `results/` folder. The archive, its checksum and the tag do not change.

**What stays the same.** Every measured or reported result number in the README, the judges' guide, `docs/RESULTS-B70.md`, the trial report and the slides; the targets and their status (not met); the data-quality disclosure (Amendment 10); the video and its link; the tag, its results and the release archive; the trial's questions, answers and audio.

**Departure.** These changes are text and pictures, not trial numbers, made on 4 December, after the text freeze (section 8.5) and after 18:00 on 3 December. They depart from section 8.5's freeze, from Amendment 6, item 6 (which planned the video link as the one change after the freeze), and from Amendment 7, item 7 (and Amendments 8 and 9, item 7), which allowed no other text change; this amendment records them. It departs from nothing else.
