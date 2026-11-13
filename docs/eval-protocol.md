# Evaluation protocol

This file sets out, in advance, how GapCaster is measured in Stage II of the ASUS UGen AI League 2026: what every reported number means and which code computes it, the gates a configuration must pass, the measurement conventions, the injected-error test, the model-only baseline, the writing modes, and how the human trials are analysed.

It was written before the held-out film (Elephants Dream) was first read, and it is pushed to GitHub before that read. The push time on GitHub is the public record. The held-out rules are in [heldout-protocol.md](heldout-protocol.md); the held-out files are listed in [`heldout/MANIFEST.json`](../heldout/MANIFEST.json).

Changes after the first push are made in new commits and listed under [Amendments](#amendments). Held-out results are judged against this file as it stands at the git tag `stage2-rc1`.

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
  - *Sintel* is run once, and only its numbers are reported.
- **Stage I promises** (proposal page 11), all on one Arc Pro B70: at most 60 s of processing per content minute; at most 30 GB of card memory; on a full film, narration over official subtitle cues of at most 0.25 s per content minute.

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
- **End-to-end.** One full film, including the model server's start and every model load. At least one end-to-end number is published.
- **Queue.** At least 4 films, reported as content minutes divided by wall minutes.
- One sentence never mixes conventions.

### 3.2 Prefix caching off

Every vLLM server runs with `--no-enable-prefix-caching`. Each result row records the server's prefix-cache hit and query counters from `/metrics`. Hits must be 0.

### 3.3 Number of runs

- Headline numbers: 5 runs, reported as the median and the range.
- Each configuration on a full film: 3 runs, reported as the median and the range.
- Anything else: 1 run, labelled exploratory.
- Every result names the commit or tag it came from. Numbers from different code versions are not pooled.

### 3.4 "On one Arc Pro B70"

- The 60-second and 30 GB promises are judged only on the **Station row**:
  - card 0, with its server's CPU threads on NUMA node 0 and memory on socket 0;
  - the other card's model server stopped;
  - evidence that the run used card 0 only (section 3.6).
- The speed and the card memory for that row come from the same run.
- A Station uses one card and one CPU socket. Kokoro, shot detection and ffmpeg run on the socket's cores.
- Two-card numbers (Rush, Queue, Bilingual, TP=2) are never reported as single-card numbers. A single-card speed never shares a sentence with a two-card number.

### 3.5 Card memory

- Each card is sampled once per second for the whole run with `xpu-smi dump --device N --metrics 18`, one process per card. The peak is the largest sample.
- 30 GB is read as decimal: 30 GB = 28,610 MiB. The internal line is a peak of at most 28,300 MiB, measured with every model the run uses loaded: vLLM, OpenVINO Whisper on the card, and Kokoro if it runs on the card.
- The other card is sampled as well, and its peak is reported.

### 3.6 Evidence that a Station used one card

- The Station's server and GapCaster both run with `ZE_AFFINITY_MASK=0` and `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1`.
- Preferred evidence: the containers can see only card 0's device nodes (`--device`, without `--privileged`).
- If the host does not allow that, these three checks are recorded instead:
  - `torch.xpu.device_count() == 1` inside the GapCaster container;
  - OpenVINO lists one GPU;
  - the other card's memory stays at its idle level throughout the run.

### 3.7 Two cards (Studio)

- **How Studio numbers are written.** Every Studio number is written as *Studio = 2 × Station × measured scaling efficiency*. Scaling efficiency is the Studio's content minutes per wall minute divided by twice the Station's, with the same films, code and flags.
- **Rush.** Rush and Station are compared on wall time for the same film with the same code. The full film decides; the excerpt is for reference only.
  - Rush at most 0.67 × Station time: Rush is presented as a lead mode.
  - 0.67–0.85 ×: Rush is reported at its measured ratio.
  - Above 0.85 ×: Rush is not called faster, and only throughput is claimed for two cards.
- **Bilingual.** R is the wall time of a Bilingual job on two cards divided by the wall time of an English-only Rush on two cards, with the same film, code and flags. The Bilingual-to-Station ratio is given as well. The phrase "about the time of one language" is used only if R ≤ 1.15. Otherwise R is given as measured.
- **TP=2 comparison.** Every TP=2 row uses the same code and the same concurrency as the Station and Rush rows it is compared with, and every row has prefix caching off.
- **A Station taken offline mid-queue.** One Station's server is stopped with `docker stop` partway through a queue and started again later. The result is reported as *one station taken offline mid-queue; work moved to the other; N jobs failed*. This is a graceful stop and is not described as a fault.
- **NUMA binding.** A Station is run bound to its own socket, bound to the other socket, and unbound, 3 runs each. A speed-up from binding is claimed only if it is measured. A small difference is reported as "measured, difference Y%".
- **24-hour run.** Both Stations run for 24 hours. If time runs short, at least 8 hours, labelled as such.
  - The unique CC BY content is about 45 minutes, so the films loop. The results list how many times each film ran.
  - Reported: sustained content minutes per wall minute (also as content hours per day), whole-machine Wh per content minute, failures and restarts, the drift between the first and the last hour, prefix-cache hits (must be 0), and whether the OpenVINO cache was used.

### 3.8 Energy

- **Headline: the whole machine.** Both cards are measured by the difference of xpu-smi's cumulative energy counter (`energy_consumed_j` from `xpu-smi stats -j`), with sampled power as a backup. Both CPU packages are measured with RAPL. The result is reported as Wh per content minute.
- **Secondary: net energy.** The "models loaded, idle" draw, measured for 10 minutes for each configuration, is subtracted.
- In single-card mode the other card still draws power, so whole-machine Wh is the fair comparison.
- No wall-socket meter is used. Upper bounds computed from rated power are not published.

### 3.9 Offline check

- The vLLM and GapCaster containers sit on an internal Docker network (`docker network create --internal`). Both set `VLLM_NO_USAGE_STATS=1`, `DO_NOT_TRACK=1`, `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`.
- Packets are captured read-only with tcpdump in two places: on the bridge interface, and inside each container's network namespace through `nsenter -n`. The second capture is needed because Docker's embedded DNS resolver is visible only inside the container. Every packet to a non-local destination and every external DNS query is recorded. The host firewall is not changed.
- The claim *0 packets to non-local destinations and 0 external DNS queries were observed from the GapCaster and vLLM containers during runs* is made only after this capture.
- On the B70 path (OpenVINO Whisper, PyTorch Kokoro), models are read from the local Hugging Face cache (`gapcaster/hub.py`). `gapcaster prepare` fetches everything once beforehand (`gapcaster/prepare.py`), including spaCy's English model, which Kokoro's English phonemizer would otherwise download mid-run. A run checks for that model before it loads Kokoro and stops with a message if it is missing (`prepare.require_spacy`). The model server reads its checkpoint from a local folder.

## 4. Quality gates

A configuration (a server, a flag or a code change) is adopted only if its runs pass every gate below. The gates are checked per run, and a failed gate is reported, not hidden.

| Gate | Threshold | Checked with |
|---|---|---|
| Fit | every placed line fits | `placed_and_fitting == placed` (`overflow_lines == 0`) |
| Detected dialogue | 0.0 s | `ad_overlap_with_detected_dialogue_s` |
| Official subtitles, 140-second excerpt | ≤0.4 s | `ad_overlap_with_reference_subtitles_s` with the official `TOS-en.srt` |
| Verifier, easy set | every case caught | `injected_error_test.easy` |
| Verifier, hard set and attribute set | **pending: decided by the owner before this file is pushed** (see "Pending decision" below) | `injected_error_test.hard`, `injected_error_test.attribute` |
| Verifier, false alarms | ≤1 | `injected_error_test.false_alarms_on_clean_lines` |
| Shot facts parse as JSON | 25/25 on the excerpt; every shot on any other film | shots in `script.json` without `facts.parse_error` |
| Content canary | 0 rejected replies and 0 server recoveries | `llm_with_injected_test` (`llm` when the test did not run) |
| Frame check | no new errors | see the notes below |

Notes:

- A missing verdict counts as not caught: a case is caught only by a parsable `"supported": false` verdict. `verdict_missing` is reported beside the catches.
- **Frame check.** One frame is taken at each line's midpoint, and each line is marked accurate, minor or wrong, as in the Stage I check of the excerpt (`eval/spotcheck_tears_of_steel_0-140.csv`: 13 accurate, 4 minor, 0 wrong). "No new errors" means no line is marked wrong. This check is AI-assisted. The human judgement of accuracy comes from the describers' marks in the trials (section 8).
- **Full-film subtitle promise.** The promise of at most 0.25 s per content minute (section 2.4) is a promise check, not one of the gates above. It is reported for every full-film run that has official subtitles.

**Pending decision: the threshold for the hard and attribute sets.** This draft does not choose. The owner chooses one of the two options below before this file is pushed, and therefore before Elephants Dream is first read; this paragraph is then replaced by the chosen rule. Whichever is chosen, every run reports its catches for each set (section 5.5), so a reader can check either threshold.

- **Option A: keep the threshold of the plan.** The hard set and the attribute set must each catch at least planted − 1 cases. Stated with it: in the exploratory runs on Tears of Steel, the hard set did not meet this in most runs (section 10: 15/17, 15/17 and 13/16 on the excerpt with an earlier server image; from 33/40 to 40/40 on the full film with the current one, and 34/40 to 39/40 in the 11 full-film runs of R14 and R15), while the attribute set met it in 10 of those 11 runs (counted here; 12/14 was the exception). Under this option the tag runs may be reported as not passing this gate.
- **Option B: pre-register a lower threshold.** A lower threshold for the hard and attribute sets is written here before the push and not changed afterwards. Stated with it: the threshold was chosen after seeing the exploratory, in-sample Tears of Steel runs in section 10, and the plan's threshold (at least planted − 1) was not met in most of them.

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

**Runs:** once each on the excerpt, on the full Tears of Steel film and on Elephants Dream.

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
- verifier catch rates are not below the run-to-run spread of the serial runs.

The last condition read "within the run-to-run spread" until R15, where two parallel runs caught more hard-set cases (37/40 and 39/40) than any serial run (34–35/40). It was changed to "not below" before this file was first pushed, so that a higher catch rate does not count as a failure.

If parallel chains fails, the default goes back to serial.

The plan also describes "lookahead" and "speculative" writing modes. They are not implemented. If they are added, the same conditions apply to them.

## 8. Human trials

The design and the analysis are fixed before any results come in.

### 8.1 Participants

- Taiwanese audio describers: target 6, over two rounds.
- Blind or low-vision listeners, by their own description: target 12, over two rounds.
- Sighted people with blindfolds are never used in place of blind listeners.
- The Stage I minimums are n ≥ 3 describers and n ≥ 5 listeners.
- The trials are run as product usability trials. Nothing is recorded on video or audio.

### 8.2 Clips and narration

- **Clip A**: Tears of Steel 0:00–1:22. It has English dialogue and the official Traditional Chinese subtitles, and it comes from the development film.
- **Clip B**: Spring, about 80–90 s, with no dialogue. This is the listeners' main clip.
- The narration is in Traditional Chinese.

### 8.3 Describers

- Each clip is cut into two halves with similar dialogue density.
- One half is written from scratch. The describer may use their own tools, and the start and finish times are recorded.
- The other half is edited from the GapCaster draft on the trial review page (`gapcaster review --pilot`). The page writes `pilot_log.json` with marks (correct, minor error, wrong), session and per-line timers, edits, deletions and added lines.
- Which half gets which task, and which task comes first, is counterbalanced across describers.
- Each describer then gives three ratings on a 1–5 scale.

### 8.4 Listeners

- Each clip is played first without description, then with it.
  - Round 1 uses the raw draft.
  - Round 2 uses both the raw draft and the version approved by round-1 describers, in random order. The analysis says which approved version was used.
- For each clip, the listener gives five ratings on a 1–5 scale and answers one comprehension question:
  - **Ratings:** understanding; whether the description talked over dialogue or important sounds; voice clarity; overall; whether they would watch again. Content and voice are rated separately.
  - **Comprehension question:** asks only about what is on screen.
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
- **Targets (Stage I):**
  - Describers: the median, over describers, of editing time divided by from-scratch time is at most 0.5 (n ≥ 3).
  - Listeners: the median overall rating is at least 4 of 5 (n ≥ 5).
- **Freeze:** trial numbers used in the video are frozen at 12:00 Taipei time on 30 November 2026, and those in the slides and README at 12:00 on 2 December 2026.

### 8.6 Honesty rules

- The actual n is always reported, with per-person values under a code.
- No significance tests are run, and the word "validated" is not used.
- n is never estimated. If an n falls short, the result is reported with its actual n and the target is marked not met.
- Quotes are never invented. A quote is published only with the person's written consent, sentence by sentence.

## 9. Conditional parts: not used unless their own checks pass

Each part below is used only if it passes its own check. When one is used, results are shown with it and without it, side by side, so it never replaces a number after the fact.

- **Frame-based verifier ("pixel self-check", `--verify-frames`).** The verifier would look at frames at 25%, 50% and 75% of the time a line actually plays.
  - It is measured with the injected-error test, all three sets.
  - It is adopted only if it catches more errors and false alarms do not rise.
  - Not implemented at the time of writing.
- **AST ear.** An Audio Spectrogram Transformer, run with OpenVINO on the card in flag mode only, would listen for a voice under each line. Its aim is the full-film subtitle promise.
  - Its threshold θ is chosen on the Tears of Steel excerpt only, labelled in-sample, and fixed before the tag. It is then checked on the held-out film.
  - It is adopted only if it lowers overlap with official subtitles without dropping more lines.
  - Its weights are BSD-3-Clause, and it is built only if that licence is accepted for the project.
  - Not implemented.
- **Speech mask.** A dialogue map that also uses a film's own music-and-effects track, which has no dialogue.
  - Tears of Steel's official music-and-effects file (`TOS_MUSIC+FX_NO_DIALOGUE.aif`) has no clear CC BY licence: the `copyright.txt` published with the Tears of Steel downloads does not say whether it falls under the CC BY-ND 3.0 of the separately released soundtrack. It is therefore not used, and the CC BY-ND soundtrack is never used.
  - The only candidate is Elephants Dream's `ED-ME-5.1-DVD.ac3`, and its licence is **unconfirmed: CC BY 2.5 or CC BY-NC-ND 2.5** (the reasons for both are in [`heldout/MANIFEST.json`](../heldout/MANIFEST.json)). If it is used, it is used for internal analysis only, to derive a dialogue map: it is not redistributed and never mixed into any output.
  - Whether Elephants Dream gets a speech mask at all is the owner's decision, taken before the tag and written here. Until then this part is not used.
  - Its method can be developed only without reading Elephants Dream, and it must be fixed before the tag.
  - On the tag, the track is first checked for any voice. If the owner has decided against it, the method is not ready, or the track carries a voice, Elephants Dream is reported without a speech mask.
  - Not implemented.
- **Decoding on the card's media engines.** It is used only if it runs in the production app container, its shot list differs from the CPU path by at most 1 frame, and it lowers CPU time. Otherwise decoding is reported as running on the Xeon.
- **Not done at all:** a second model from another vendor as a reviewer, and any comparison with a third-party text description of Elephants Dream.

## 10. Status when this file was written (after round R15)

Everything below is on Tears of Steel, and therefore in-sample, except the Spring drafts in the Traditional Chinese row. "Exploratory" means fewer runs than section 3.3 requires. The 5-run and 3-run sets are made on the `stage2-rc1` tag. Round labels (R4, R10, R15, …) refer to [RESULTS-B70.md](RESULTS-B70.md). The rounds up to R3 ran the Stage I code (commit 9f0dd71). From R4 on, every B70 round ran a build that is not a commit or tag; none of these numbers is pooled with the tag runs (section 3.3).

The exploratory rounds do not yet follow several rules of this file, which apply to the tag runs:

- Section 2: there is no `results/` folder yet. Published numbers link to [RESULTS-B70.md](RESULTS-B70.md), which copies the notes written after each round.
- Section 2.7: the R15 runs did not set `GAPCASTER_CHECKPOINT`, `GAPCASTER_IMAGE` and `GAPCASTER_COMMIT`.
- Section 3.2: no round after X0 recorded the servers' prefix-cache counters.
- Section 3.3: the five v0.33.0 films of R4 and R5, which ran two revisions of the canary, are reported together in one row (README; RESULTS-B70.md, R6).
- Section 3.7: Studio numbers are given as measured wall clocks, speeds and ratios, not in the form *Studio = 2 × Station × measured scaling efficiency*.

| Item | Status |
|---|---|
| Station server | Upstream vLLM XPU image v0.33.0 with RedHatAI/Qwen3.8-27B-INT4 on one card. Intel llm-scaler-vllm 1.5 is the fallback. The tag fixes the final choice. |
| Station speed and card memory (one card) | Three full-film runs that meet section 3.4 (R15): card 0 only, no model server on card 1, parallel writing, 32 requests at once, writing capped at 16, per job with the model server resident. 16.9, 17.7 and 17.8 s per content minute (median 17.7); card 0 peak 25,644 MiB over the six one-card runs of that round (per-run peaks are not in the round notes). Exploratory: three runs, not the five of a headline number, and not on the tag. Earlier one-card rows (R10, R14) had card 1's server loaded but idle and do not meet section 3.4. |
| Full-film subtitle promise (section 2.4) | Not met in every run: 3 of the 6 one-card runs of R15 were over 3.06 s (3.48, 3.23 and 3.12 s; range 1.67–3.48 s, 0.14–0.28 s per content minute). One of the three over it used parallel writing, the default. |
| End to end (section 3.1) | One run (R15): 287 s from starting the model server to the finished film (server 65 s, film 218.5 s), about 23.4 s per content minute; card 0 only, no injected-error test. |
| Evidence that a Station used one card | The fallback checks of section 3.6, not the preferred device-node check: the containers were given all of `/dev/dri`, and the model servers ran with `--privileged`. Card 1 stayed at 44 MiB with no server on it while card 0 worked (R15; also X2). `ZE_AFFINITY_MASK` confined both OpenVINO and PyTorch to the chosen card (R7; not checked again since). |
| Rush | Exploratory, two cards, two runs (R14), with the fixed-thread voice pool and the writing cap: 13.1 and 13.6 s per content minute. In the same round, one Station took 18.5 s at 16 requests at once and 17.8 s at 32 (card 1's server loaded but idle). On processing time, Rush takes 0.71–0.76 of the Station's time (computed here), which falls in section 3.7's 0.67–0.85 band: Rush is reported at its measured ratio and not as a lead mode. Wall times were not compared. The earlier build of R11 gave 15.9 and 17.0 s. |
| TP=2 comparison | Exploratory, two cards, one run per row (R11), with the R11 build. Not run again with the fixed-thread voice pool and the writing cap. |
| Two Stations, each running one full film at the same time | Exploratory paired runs on two cards, started side by side by a benchmark script (R7, R9, R10). |
| Queue (`gapcaster queue`, at least 4 films) | One run on two cards (R14): 4 full films, 0 failed, 488 s, 6.02 content minutes per wall-clock minute including the interruption below. The queued films ran without the injected-error test. |
| One Station taken offline mid-queue | In the same run (R14): card 1's server was stopped with `docker stop` 120 s in, and its watchdog started it again 50 s later. One station taken offline mid-queue; work moved to the other; 0 jobs failed. The film on card 1 moved 17 calls to card 0's server. |
| The fixed-thread Kokoro pool and the cap of 16 chains written at once (`--write-workers`) | Measured on one Station and in Rush (R14) and in the one-card runs of R15. On a Station on one card at 16 requests at once, writing took 37.2 s (34.1 s before, R11). In Rush on two cards, writing took 24.1 and 33.6 s (60.1 and 66.9 s before, R11). Not measured on TP=2. |
| Bilingual R | Exploratory, one run on two cards (R15): both languages done in 245 s, 0 failed. R ≈ 1.29 against an English-only Rush of about 190 s from R14, above 1.15, so "about the time of one language" is not used. The denominator comes from a different build, and its wall clocks include the injected-error test, which the Bilingual jobs did not run; a same-build, same-flags R is not measured yet. One Station did the English film alone in about 218 s (R15, one card). The round notes give the Bilingual-to-Station ratio as 1.12. |
| NUMA binding comparison | Exploratory (R12): job on the card's socket 17.6 and 18.0 s per content minute, on the other socket 18.1 and 18.2, unpinned 18.2. Measured, difference within 3%; no speed-up from binding is claimed. 2, 2 and 1 runs, not 3 each. |
| 24-hour run | Not measured yet. |
| Energy | Not measured yet. |
| Offline check | The first run on an internal Docker network failed after 62 s (R12): Kokoro's English phonemizer tried to download spaCy's `en_core_web_sm` mid-run. With an image that already held it, the full film finished with exit code 0, GapCaster set no offline flag, and 3 of 3 outside test requests from the job container failed (R13). That run used the R12 code, so the `gapcaster prepare` command itself was not part of it. **The packet capture is not done yet**, so the claim of section 3.9 is not made. |
| Content canary on hardware | On one card, on an older vLLM v0.26 image, an earlier revision of the canary and the host watchdog recovered all 3 whole-server failures in 2 of 2 runs (one run failed twice): 0 calls given up, and all 80 injected-test verdicts obtained in both runs (R4). A later revision ran once on v0.26 when the server did not break and rejected nothing (R5). The rescue path of the current revision and the `--llm-restart-cmd` restart path are covered by unit tests only. The current server image (v0.33.0) showed no failure in the 5 full-film runs made to test it (R4, R5). |
| Writing modes | 3 parallel and 3 serial runs of the same build on one card (R15): median 17.7 against 20.6 s per content minute. Section 7.3's conditions, from the round notes and the six runs' `script.json`: every placed line fit; overlap with detected dialogue 0.0 s in all six runs; repeats dropped 3, 4 and 3 against 4, 4 and 3 (median 3 against 4); lines placed 66, 66 and 66 against 66, 63 and 68; easy set 40/40 in all six; hard set 35–39/40 against 34–35/40, so no parallel run was below the serial spread; attribute set 12/13, 14/15 and 14/14 against 17/17, 12/13 and 17/18, none below the serial spread. Every condition holds, so parallel chains stays the default. |
| Attribute set of the injected-error test | 11 full-film runs (R14, R15): 12 to 17 caught of 13 to 18 planted. The side kind was planted 0 times in R14. |
| Model-only baseline | One run on the full film, one card (R14): 6 lines over their silences, 1.45 s in all; 0.23 s over detected dialogue (from its `script.json`); 3.18 s over the subtitles, over the 3.06 s promise. The two GapCaster Station runs of that round: 0 lines over and 0.0 s over detected dialogue; 2.45 and 1.99 s over the subtitles. The clear difference is the overruns and the overlap with detected dialogue. The baseline's 3.18 s over the subtitles lies inside GapCaster's own range in the six one-card runs of R15 (1.67–3.48 s), so GapCaster is not claimed to do better on subtitle overlap. Not yet run on the excerpt or on Elephants Dream. |
| Elephants Dream (held-out) | Not measured yet: the first read happens on the tag. |
| Sintel | Not measured yet. |
| Traditional Chinese drafts on the B70 | Exploratory trial drafts (R15): clip A (Tears of Steel 0–82.08 s), 8 of 8 lines placed and fitting, 1 flagged by the verifier; Spring, the whole film (464 s), 63 of 63 lines placed. The style-gate and Simplified-character checks of section 2.9 are not recorded for these drafts. On Spring, which has no dialogue, the dialogue map found 35.1 s of "speech". |
| Human trials | Not measured yet (not started). |
| AST ear, frame-based verifier, speech mask | Not implemented. |
| Decoding on the media engines | Not measured yet. |

**Gate status in the exploratory runs.**

- The easy set was caught in full in every run whose notes record it and in which the model server stayed healthy or was recovered by the canary. The notes of R6, R9 and R12, and of R11's TP=2 FP8 run at 32 requests at once, do not record the easy set. Earlier v0.26 runs without the canary lost verdicts when the server broke; their injected-test totals are invalid and are not used.
- The hard-set threshold of the plan (at least planted − 1; see "Pending decision" in section 4) was not met in most runs:
  - on the excerpt, with an earlier server image: 15/17, 15/17 and 13/16;
  - on the full film, with the current server image: from 33/40 to 40/40; in the 11 runs of R14 and R15, from 34/40 to 39/40, and at least 39/40 in 2 of them (counted here).
- The attribute set met the same threshold in 10 of its 11 runs (R14, R15; counted here).
- The current configuration has not been run on the 140-second excerpt.
- On the tag runs, the gates are applied as written at the tag and reported as passed or not passed.

## Amendments

None yet.
