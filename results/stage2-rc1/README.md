# stage2-rc1: the tag runs

This folder holds the records of the pre-registered tag runs of GapCaster for Stage II of the ASUS UGen AI League 2026. Every machine number that the project reports for the tag comes from a file in this folder or in its release archive. Two checks made after the runs, an exploratory look at row 6's subtitle overlap and an exploratory triage of the frame check, are here too and are labelled as such. Some film text is withheld from these files; every number is kept (see [Withheld text](#withheld-text)).

- **Tag:** `stage2-rc1`, commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`. The tag was never moved.
- **Images:** app `gapcaster-app:2` `sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4`; model server `vllm/vllm-openai-xpu:v0.33.0` `sha256:be3a9aea234be64ffc2816ac561c597e0f0b1f44a61a7f4912780e4d77450086`.
- **Checkpoint:** `RedHatAI/Qwen3.8-27B-INT4@e45c27e8f463817db788d141a73a3c235a0a7c0c`.
- **Machine:** one host with two Intel Arc Pro B70 cards, lent by the organiser.
- **When (UTC):** rows 0–12 on 25 Nov 2026, 01:07:55–03:43:27. Row 13 from 25 Nov 06:04:50 to 26 Nov 06:13:34.
- **How:** `scripts/tag-runs.sh` at the tag, with `REHEARSAL=0`, called twice: `rows 0 1 2 3 4 5 6 7 8 9 10 11 12`, then `rows 13`.
- **Rules:** [`docs/eval-protocol.md`](../../docs/eval-protocol.md) (EP) and [`docs/heldout-protocol.md`](../../docs/heldout-protocol.md) (HP) as they stand at the tag, plus Amendments 4 and 5 in EP.
- **Final:** the machine numbers were locked at 12:00 on 30 Nov 2026 (Taipei). Nothing was re-run.

Labels used below:

- **One card** or **two cards** is given with every number. A one-card number and a two-card number are never put in the same sentence (EP 3.4), except the Studio form that EP 3.7 requires (row 10).
- **Exploratory:** the single runs that EP 3.3 lists (rows 0, 4, 6 and 12, and the baseline of row 5).
- **Row 13** is one run of 24 hours, made of 169 queue batches (676 film jobs). Its n is given with each number.
- **Held out** means Elephants Dream only (row 5). Sintel (row 6) is a second film not used in development.
- **Test included** marks a number that includes the injected-error test.

## Where things are

| Path | What it is |
|---|---|
| `attempts.tsv` | The harness's log of every attempt: a start line (command, environment, time) and an end line (exit, wall time, class). Void lines would be here too; there are none. |
| `attempts/<run>/` | One folder per attempt, for example `attempts/row3-a5/` is attempt 5, the first run of row 3. In the logged commands this folder is `runs/<run>/`; it is renamed here because the repository's `.gitignore` ignores folders named `runs/`. |
| `summary.txt` | The harness's running summary of both calls. |
| `phases.tsv`, `card0.csv`, `card1.csv`, `rapl.csv` | Phase marks and the raw power and memory logs (cards every 1 s, CPU packages every 2 s). |
| `energy.json`, `energy.txt` | Energy per phase, written by `scripts/energy.py` from the four files above. |
| `tag-round-*.json` | The settings the tag fixed, one file per call. |
| `row13-plan.json`, `row13-end.json` | Row 13's planned start and end (written before it started) and its end record. |
| `heldout/` | First-read records (ffprobe, SHA-256) of Elephants Dream and Sintel. |
| `stage2-rc1-row13-guard.log` | Every media file the row-13 disk guard deleted (EP Amendment 5). |
| `stage2-rc1-operator.log` | The operator's notes during the round, written at the time. Self-reported. |
| `void-check/` | The void check: its script, its reference (the tagged script's dry run) and its result. |
| `reading/` | The two readings of these records, with the source file and protocol line of every number. |
| `release-row13-extra.sha256` | SHA-256 of every file in the release archive (see below). |
| `withheld/` | The text cut of 1 Dec 2026: the script that made it, and the SHA-256 of every original it changed, in this folder, in the release archive and in two repository files outside this folder (see [Withheld text](#withheld-text)). |
| `recorded-2026-12-01/` | The records of the two takes the video shows (1 Dec 2026): demonstrations on the tag, not tag rows. Its own README describes them; no number in this README comes from them. |
| `exploratory/sintel-offset-check.txt` | An exploratory check of row 6's subtitle overlap, made after the run. Not the pre-registered result. |
| `frame-check-triage/wrong-triage-judgements.json` | The exploratory, AI-judged triage of the lines the frame check marked wrong (see [Frame check: exploratory triage](#frame-check-exploratory-triage)). |
| `SHA256SUMS` | SHA-256 of every other file in this folder. |

What a run folder holds (rows 0–12): `script.json` (the draft and its `metrics`), `facts.json`, `certificate.json`, `certificate.html`, `ad.srt`, `ad.vtt`, `ad_script.txt`, and the harness's records: `tag-run.json` (command, exit, times, device check, card memory), `tag-exit`, `tag-process-start`, `tag-process-end`, `tag-memory.json`, `tag-device-check.json`, `tag-server-*.txt`, `tag-docker.log`, and `tag-prefix-*.json` with the raw `/metrics` read (`tag-prefix-*.metrics`) before and after the run. Queue rows (9, 10, 13) add `q/queue_summary.json`, `q/queue_log.jsonl`, `q/done/`, `q/status/` and one folder per film under `films/`. The four runs of the frame check add `frame-check/` (prompts, replies and marks; no frames). In *Sintel*'s run, in the *Tears of Steel* runs and in *Elephants Dream*'s runs, some text in these files is replaced by `[withheld]` (see [Withheld text](#withheld-text)).

## Rows and folders

| Row | What (EP 3.3) | Cards | Folders (attempt numbers) | Counted runs | Label |
|---|---|---|---|---|---|
| 0 | Station, end to end: server started cold, then one full Tears of Steel film, no test | one | `row0-a1` (1) | 1 | exploratory |
| 1 | Station, model server loaded and idle, 600 s | one | no folder; phase `row1-idle` in `energy.json` | – | |
| 2 | Station, the excerpt (Tears of Steel 0–140 s), `--inject 20` | one | `row2-a2` to `row2-a4` (2–4) | 3 | |
| 3 | Station, full Tears of Steel, `--inject 40`: the headline Station row | one | `row3-a5` to `row3-a9` (5–9) | 5 | |
| 4 | Station, model-only baseline (`--fit off`), excerpt and full film | one | `row4-excerpt-a10`, `row4-full-a11` (10, 11) | 1 + 1 | exploratory |
| 5 | Station, Elephants Dream ×3 (held out), then its model-only baseline | one | `row5-ed-a12` to `row5-ed-a14`, `row5-baseline-a15` (12–15) | 3 + 1 | baseline exploratory |
| 6 | Station, Sintel ×1 (a second film not used in development) | one | `row6-a16` (16) | 1 | exploratory |
| 7 | Both model servers loaded and idle, 600 s | two | no folder; phase `row7-idle` in `energy.json` | – | |
| 8 | Rush on the full film, with `--inject 40` ×3 and without ×3 | two | `row8-inject-a17` to `a19`, `row8-noinject-a20` to `a22` (17–22) | 3 + 3 | |
| 9 | Bilingual (`enqueue --bilingual`), full film ×3 | two | `row9-a23` to `row9-a25` (23–25) | 3 | |
| 10 | Queue of 4 full films ×3; one Station's server stopped mid-queue in one of them | two | `row10-a26` to `row10-a28` (26–28) | 3 | |
| 11 | TP=2 (one model over both cards), full film, `--inject 40` | two | `row11-a29` to `row11-a31` (29–31) | 3 | comparison row |
| 12 | Offline check with packet capture, full film | one | `row12-a32` (32) | 1 | exploratory |
| 13 | Both Stations for 24 hours: batches of Tears of Steel, Spring, Elephants Dream and Sintel | two | `row13-a33` to `row13-a201` (33–201) | one run: 169 batches, 676 film jobs | |

All 201 attempts exited 0 and are counted. None is void.

## Headline numbers, row by row

Conventions (from the readings, which follow EP 2 and 3):

- **Speed** is `metrics.seconds_per_content_minute` in `script.json`: processing seconds per minute of film, per job, with the model server already running, without the injected-error test (EP 2.1).
- **Wall** is the start-to-exit time of the `gapcaster` process, from `tag-process-start` and `tag-process-end` (EP 3.7). It is not the `docker run` time in `attempts.tsv`.
- **Card memory** is the largest 1 s sample during the attempt (`tag-memory.json`, from `card0.csv` and `card1.csv`; EP 3.5).
- **Subtitles** is `metrics.ad_overlap_with_reference_subtitles_s`: seconds of narration over the official subtitle cues. Per content minute, it is divided by `clip_seconds / 60` (EP 2.4, section 4).
- **Verifier** counts are in `certificate.json` (`verifier_on_planted_errors`). A set check adds the caught and planted cases of a row's runs and allows at most m(N) misses (EP section 4).
- **Energy** is Wh per content minute for both cards and both CPU packages, from `energy.json` (`Wh_per_content_minute`); DRAM is apart. One phase is one process from start to exit (EP 3.8).
- **Median (range)** is over the row's counted runs.

### Row 0: Station, end to end (one card; exploratory; 1 run)

| Number | Value | File | Rule |
|---|---|---|---|
| End to end | 301.8 s | `attempts/row0-a1/tag-end-to-end.json` | model server's start to the job's exit (EP 3.3, row 0) |
| Speed | 18.4 s per content minute | `attempts/row0-a1/script.json` | as above |
| Card 0 peak | 24,888.4 MiB | `attempts/row0-a1/tag-memory.json` | as above |
| Subtitles | 3.02 s, 0.247 s per content minute: promise met | `attempts/row0-a1/script.json` | at most 0.25 s per content minute (EP 1) |
| Shot facts | 129 of 130 parsed: gate **not passed** | `attempts/row0-a1/script.json` (`shots[].facts.parse_error`) | every shot parses (EP section 4) |
| Frame check | 70 lines: 17 accurate, 17 minor, 36 wrong: "no new errors" **not passed** | `attempts/row0-a1/frame-check/marks.csv` | EP section 4 and Amendment 3 |

### Row 1: Station idle (one card; 600 s)

- 305.9 W for both cards and both CPU packages (`energy.json`, phase `row1-idle`, `mean_W`). Card 1's server was stopped.

### Row 2: the excerpt (one card; 3 runs, `--inject 20`)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed | 29.0 (28.7–30.1) s per content minute | `attempts/row2-a*/script.json` | median (range) |
| Card 0 peak | 25,658.5 (25,658.3–25,658.6) MiB | `attempts/row2-a*/tag-memory.json` | |
| Subtitles | 0.40 (0.40–0.59) s; the excerpt gate (at most 0.4 s) met in 2 of 3, **not passed** in `row2-a3` (0.59 s) | `attempts/row2-a*/script.json` | EP section 4 |
| Verifier, as a set | hard 44 of 49 caught (needs at least 41): passed; attribute 19 of 19: passed; easy 49 of 49 | `attempts/row2-a*/certificate.json` | EP section 4 set check |
| Energy | 4.355 (4.319–4.495) Wh per content minute, test included | `energy.json` | EP 3.8 |
| Frame check (`row2-a2`) | 16 lines: 7 accurate, 5 minor, 4 wrong: **not passed** | `attempts/row2-a2/frame-check/marks.csv` | EP section 4, Amendment 3 |

### Row 3: the headline Station row (one card; 5 runs, `--inject 40`)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed | **18.5 (16.9–18.8) s per content minute**; at most 60 s met in 5 of 5 | `attempts/row3-a*/script.json` | Stage I promise, judged on this row only (EP 3.4) |
| Card 0 peak | **25,726.6 (25,656.4–25,726.6) MiB**; at most 28,610 MiB (30 GB) and the internal line of 28,300 MiB met in 5 of 5 | `attempts/row3-a*/tag-memory.json` | EP 3.4, 3.5; same runs as the speed |
| Card 1 peak | 44.1 MiB in all 5 (its idle level) | `attempts/row3-a*/tag-memory.json` | one-card evidence (EP 3.6) |
| Subtitles | 2.43 (1.62–2.89) s; **0.199 (0.132–0.236) s per content minute**; at most 0.25 met in 5 of 5 | `attempts/row3-a*/script.json` | EP 1, section 4 |
| Verifier, per run | easy 40 of 40 in 5 of 5; hard 37 (33–38) of 40; attribute 15 (13–17) caught of 15 (13–18) planted | `attempts/row3-a*/certificate.json` | EP section 4 |
| Verifier, as a set | hard 181 of 200 caught (needs at least 174): passed; attribute 75 of 77: passed | same | EP section 4 set check |
| Energy | 2.812 (2.585–2.855) Wh per content minute, test included; card 0 alone 1.083 (1.010–1.097) | `energy.json` | EP 3.8 |
| Wall | 261.51 (241.01–266.70) s, test included | `attempts/row3-a*/tag-process-*` | EP 3.7 |
| Station rate | 3.224 content minutes per wall minute | `script.json` (`stages.injected_error_test`) and `tag-process-*` | film minutes over the median wall minus the test (EP 3.7) |
| Shot facts | parsed in every shot in 4 of 5; **not passed** in `row3-a9` (S072, S118) | `attempts/row3-a9/script.json` | EP section 4 |
| Frame check (`row3-a5`, also reported) | 66 lines: 16 accurate, 16 minor, 34 wrong: **not passed** | `attempts/row3-a5/frame-check/marks.csv` | Amendment 3 |

One-card evidence (EP 3.6, Amendment 4): each job container had only card 0's two device nodes and no `--privileged` (the logged command in `attempts.tsv`); the device check saw one card (`tag-device-check.json`); card 0's server ran without `--privileged` with the same two nodes (`tag-server-gc-vllm-0.txt`).

### Row 4: model-only baseline (one card; exploratory; 1 + 1 runs)

| Number | Value | File | Rule |
|---|---|---|---|
| Excerpt (`row4-excerpt-a10`) | 18 lines placed, 3 over their silence by 0.93 s in all; subtitles 0.59 s | `script.json` (`overflow_lines`, `overflow_seconds`) | reported against the gates, not gated (EP section 6) |
| Full film (`row4-full-a11`) | 70 lines placed, 3 over their silence by 1.06 s; 0.05 s over detected dialogue; subtitles 2.41 s | same | same |

Rows 2 and 3 placed no line over its silence. On subtitle overlap the baseline is inside row 3's range, so no gain on subtitles is claimed.

### Row 5: Elephants Dream, held out (one card; 3 runs, `--inject 40`; baseline exploratory)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed | 20.6 (20.5–20.7) s per content minute | `attempts/row5-ed-a*/script.json` | HP section 5. The prepare stage re-encodes this film's video and audio. Tears of Steel also runs the prepare stage, which re-encodes its audio; only its video stream is copied |
| Card 0 peak | 25,776.9 (25,776.4–25,776.9) MiB | `attempts/row5-ed-a*/tag-memory.json` | |
| Fit and timing | every placed line fit; 0.0 s over detected dialogue in all 3 (an internal consistency check; the film has no official subtitles) | `script.json` | HP section 5 |
| Verifier, as a set | hard 103 of 120 caught (needs at least 103): passed, with no margin; attribute 61 of 66: passed | `attempts/row5-ed-a*/certificate.json` | EP section 4 |
| Verifier, per run | `row5-ed-a14`: hard 32 of 40, **not passed** (at most 7 misses) | `attempts/row5-ed-a14/certificate.json` | EP section 4 |
| Shot facts | `row5-ed-a13`: 104 of 105, **not passed** | `attempts/row5-ed-a13/script.json` | EP section 4 |
| Frame check (`row5-ed-a12`) | 60 lines: 15 accurate, 16 minor, 29 wrong: **not passed** | `attempts/row5-ed-a12/frame-check/marks.csv` | Amendment 3 |
| Energy | 3.036 (3.025–3.077) Wh per content minute, test included | `energy.json` | EP 3.8 |
| Baseline (`row5-baseline-a15`) | 59 lines placed, 5 over their silence by 0.57 s; hard 31 of 40 (would not pass if gated) | `attempts/row5-baseline-a15/` | HP section 5 |

Input check: `heldout/elephants-dream-first-read.json` and `-sha256.json` (the SHA-256 matches `heldout/MANIFEST.json` in the repository).

### Row 6: Sintel (one card; exploratory; 1 run)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed | 18.5 s per content minute | `attempts/row6-a16/script.json` | |
| Subtitles | 20.41 s over 26 cues, **1.379 s per content minute: the 0.25 s promise is not met** | `attempts/row6-a16/script.json` | HP section 6; that `sintel_en.srt` lines up with this encode is assumed, not checked |
| Shot facts | 148 of 149 parsed (the last shot): **not passed** | same | EP section 4 |
| Verifier | easy 40 of 40, hard 35 of 40, attribute 18 of 19 (one run: no set check) | `attempts/row6-a16/certificate.json` | EP 3.3 |

Input check: `heldout/sintel-first-read.json` (length 888.032 s, within 1 s of 888.035 s) and `heldout/sintel-sha256.json`.

An exploratory check after the run, not the pre-registered result: 15 of the 26 official cues could be matched by text to speech that Whisper found, and they start a median 1.25 s after it. Shifted by that median, the overlap would be 9.10 s, or 0.615 s per content minute, still over 0.25 s. So the offset explains about half ([`exploratory/sintel-offset-check.txt`](exploratory/sintel-offset-check.txt)). The subtitle file itself is not published.

### Row 7: both servers idle (two cards; 600 s)

- 358.5 W for both cards and both CPU packages (`energy.json`, phase `row7-idle`).

### Row 8: Rush (two cards; 3 runs with the test, 3 without)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed with the test | 14.1 (13.5–14.4) s per content minute | `attempts/row8-inject-a*/script.json` | |
| Wall with the test | 198.63 (189.44–200.65) s | `attempts/row8-inject-a*/tag-process-*` | |
| Rush-to-Station ratio | 0.760: between 0.67 and 0.85, so Rush is reported at its measured ratio, not as a lead mode | row 8 (with the test) and row 3 walls | EP 3.7: median wall of row 8 with the test over row 3's |
| Speed without the test | 13.7 (13.4–14.0) s per content minute; wall 169.49 (165.67–173.33) s | `attempts/row8-noinject-a*/` | |
| Verifier, as a set | hard 113 of 120 (needs at least 103): passed; attribute 41 of 44: passed | `attempts/row8-inject-a*/certificate.json` | EP section 4 |
| Subtitles | promise met in 5 of 6; **not met** in `row8-noinject-a21` (3.23 s, 0.264 s per content minute) | `script.json` | EP section 4 |
| Shot facts | **not passed** in `row8-inject-a17`, `row8-inject-a18`, `row8-noinject-a21` | `script.json` | EP section 4 |
| Energy | 2.507 (2.412–2.540) Wh per content minute, test included; without the test 2.157 (2.108–2.197) | `energy.json` | EP 3.8 |

### Row 9: Bilingual (two cards; 3 queues, no test)

| Number | Value | File | Rule |
|---|---|---|---|
| Queue wall | 248.0 (247.6–252.2) s; both languages done in every queue, 0 failed | `attempts/row9-a*/q/queue_summary.json` | |
| R | 1.463: above 1.15, so "about the time of one language" is not used | rows 9 and 8 | EP 3.7: median `wall_seconds` of row 9 over the median wall of row 8 without the test |
| Bilingual-to-Station ratio | 1.095 | rows 9 and 0 | EP 3.7: against row 0's job wall |
| Shot facts | **not passed** in 4 of 6 jobs (`row9-a24`, `row9-a25`, both languages; the Chinese job reuses the English job's facts) | `films/tos/*/script.json` | EP section 4 |
| Energy | 3.078 (3.069–3.139) Wh per content minute of the film, for two languages | `energy.json` | EP 3.8 |

The Traditional Chinese jobs' text is published (`films/tos/zh-TW/`). Their audio is not (see "What is not here").

### Row 10: queue of 4 films (two cards; 3 queues, no test)

| Number | Value | File | Rule |
|---|---|---|---|
| Queue rate | 6.38 (5.89–6.44) content minutes per wall minute | `attempts/row10-a*/q/queue_summary.json` | `content_minutes_per_wall_minute` |
| Films | 12 of 12 done, 0 failed | same | |
| Server stopped mid-queue (`row10-a28`) | card 1's model server stopped with `docker stop` at 03:19:15Z and started again; 75 of its film's 293 model calls were answered by the other Station's server (17 of them moved there after an error); 0 jobs failed | `attempts/row10-a28/tag-offline-event.txt`, `q/queue_summary.json`, `films/f2/script.json` (`metrics.llm`: `servers`, `moved_to_another_server`) | EP 3.7 |
| Card peaks | card 0 at most 25,727.7 MiB; card 1 at most 26,062.8 MiB; both below 28,300 MiB | `attempts/row10-a*/tag-memory.json` | EP 3.4, 3.5 |
| Scaling efficiency | 0.989 | row 10's rate over twice row 3's Station rate | EP 3.7. Studio numbers are written as Studio = 2 × Station × measured scaling efficiency |
| Shot facts | **not passed** in 3 of 12 jobs (`row10-a27/f4`, `row10-a28/f1`, `row10-a28/f3`) | `films/f*/script.json` | EP section 4 |
| Energy | 1.602 (1.593–1.694) Wh per content minute | `energy.json` | EP 3.8 |

### Row 11: TP=2 (two cards; 3 runs, `--inject 40`)

| Number | Value | File | Rule |
|---|---|---|---|
| Speed | 15.1 (14.8–15.9) s per content minute; wall 212.71 (209.51–222.62) s, test included | `attempts/row11-a*/` | EP 3.7, same code and concurrency as rows 3 and 8 |
| Card 0 peak | at most 27,384.6 MiB (the highest sample of rows 0–13; a two-card configuration) | `tag-memory.json` | |
| Verifier, as a set | hard 110 of 120: passed; attribute 43 of 46: passed | `certificate.json` | EP section 4 |
| Shot facts | **not passed** in `row11-a30` and `row11-a31` | `script.json` | |
| Energy | 2.708 (2.675–2.790) Wh per content minute, test included; no net figure (no TP=2 idle row) | `energy.json` | EP 3.8 |

### Row 12: offline check (one card; exploratory; 1 run)

| Number | Value | File | Rule |
|---|---|---|---|
| Packets | **0 packets to non-local destinations and 0 external DNS queries were observed from the GapCaster and vLLM containers during `row12-a32`.** Three captures: 4,412, 4,495 and 5,540 packets. The only name asked for was the server's container name, `gc-vllm-off`. | `attempts/row12-a32/tag-offline-capture.json` | EP 3.9, `scripts/pcap_check.py`. The claim is for this run only |
| Reachability probe | 3 of 3 outside requests blocked | `attempts/row12-a32/tag-reach-probe.txt` | EP 3.9 |
| Speed | 17.4 s per content minute; subtitles 2.10 s (0.172 per content minute) | `script.json` | |
| Energy | 2.453 Wh per content minute | `energy.json` | the harness wrote no net figure for this row |

"Offline" in this folder refers to row 12 only. The other rows ran on the host network.

### Row 13: 24 hours on both Stations (two cards; one run: 169 batches, 676 film jobs)

| Number | Value | File | Rule |
|---|---|---|---|
| Sustained rate | **5.337 content minutes per wall minute = 128.09 content hours per day** (7,717.95 content minutes in 1,446.08 wall minutes) | `attempts/row13-a*/q/queue_summary.json`, `tag-process-*` | first queue start (`row13-a33`) to last queue end (`row13-a201`), gaps included; reading section 1 |
| Energy | **1.815 Wh per content minute** (net of the idle draw: 0.704) | `energy.json` | the 169 queue phases pooled; reading section 2 |
| Films | 676 of 676 done, 0 failed; each of the four films ran 169 times | `q/queue_summary.json` | EP 3.7 |
| Model server | 0 canary rejections, 0 server recoveries, 0 server restarts | `films/*/certificate.json`; `script.json` in the release archive | EP 3.7 |
| Card peaks | card 0 25,804.9 MiB and card 1 25,755.5 MiB, both below 28,300 MiB in every batch | `tag-memory.json` | EP 3.4, 3.5 |
| Prefix cache | hits 0 and queries 0 in all 676 reads (required 0) | `tag-prefix-*.json` | EP 3.2 |
| OpenVINO cache | the GPU compiler cache was kept and mounted in 169 of 169 batches, 4.7M before and after; OpenVINO's own model cache is not configured by the tagged code; whether any cache entry was read is not in the records | `row13-plan.json`, `row13-end.json`, `attempts.tsv` | reading section 6 |
| Drift, first to last hour | queue rate +1.13%; energy −0.84% | `q/queue_summary.json`, `energy.json` | reading section 8 (7 batches each) |
| Shot facts | **not passed in 219 of 676 jobs** (Tears of Steel 47, Spring 29, Elephants Dream 28, Sintel 115; one shot each) | `films/*/script.json` in the release archive | EP section 4 |
| Subtitles (Tears of Steel) | promise met in 162 of 169 jobs, **not met in 7** (`row13-a50`, `a83`, `a95`, `a103`, `a140`, `a162`, `a182`) | `films/tos/certificate.json` | EP section 4 |
| Subtitles (Sintel) | not measured: the tagged queue gives Sintel no subtitle file | – | |

The protocol left some definitions open for row 13 (the window of the sustained rate, how to pool 169 energy phases, what "drift" compares). The reading states each choice and gives the alternatives. Row 13's Elephants Dream and Sintel drafts measure throughput, not held-out quality, and are never held-out output (HP section 7).

### Gates not passed, in one list

- Shot facts (every shot's facts must parse): rows 0–12, not passed in 16 film runs (`row0-a1`, `row3-a9`, `row5-ed-a13`, `row6-a16`, `row8-inject-a17`, `row8-inject-a18`, `row8-noinject-a21`, both jobs of `row9-a24` and of `row9-a25`, `row10-a27/f4`, `row10-a28/f1`, `row10-a28/f3`, `row11-a30`, `row11-a31`); 11 of these 16 include Tears of Steel's end-credits shot (S128). Row 13: 219 of 676 jobs, one shot each.
- Excerpt subtitles: `row2-a3` (0.59 s; at most 0.4 s).
- Verifier hard set, per run: `row5-ed-a14` (32 of 40).
- Frame check, "no new errors": not passed in all three runs that EP section 4 names (`row2-a2`, `row0-a1`, `row5-ed-a12`) and in `row3-a5`. Every other run is "not checked" (EP section 4).
- Full-film subtitle promise: `row6-a16` (Sintel, one card); `row8-noinject-a21` and 7 Tears of Steel jobs of row 13 (two cards).
- Every set check passed (rows 2, 3, 5, 8 with the test, 11).

### Frame check: exploratory triage

Exploratory, AI-judged and made after the marks. It was not pre-registered, and it changes no mark.

- **Which runs.** EP section 4 names "the first counted full Tears of Steel Station run". On 25 Nov the operator first read this as the first run of row 3 and checked `row3-a5`. The literal reading is `row0-a1`, which was then checked the same way and is the run used for the gate. Both are reported.
- **Method.** After the marks were final, two AI judges (`claude-opus-5-5`, the model family of the frame check) looked again at each line marked wrong. Each had the midpoint frame and a contact sheet of frames across the line's playback and across the shots it was written from. The contact sheets are film frames and are not published.
- **Judgements:** [`frame-check-triage/wrong-triage-judgements.json`](frame-check-triage/wrong-triage-judgements.json), 206 entries (103 lines, two judges each). The reasons of withheld lines, and reasons that describe violence, are blanked.

| Run | Marked wrong | Timing: on screen during the line, not at its midpoint | Timing: on screen just before or after the line | Partly wrong | Not visible | Judges differ |
|---|---:|---:|---:|---:|---:|---:|
| `row2-a2` | 4 | 3 | 1 | 0 | 0 | 0 |
| `row0-a1` | 36 | 16 | 10 | 3 | 2 | 5 |
| `row5-ed-a12` | 29 | 16 | 8 | 3 | 1 | 1 |
| `row3-a5` | 34 | 13 | 10 | 5 | 3 | 3 |

In every run, most lines marked wrong point at timing. Lines whose content the picture never shows (partly wrong or not visible) are a minority. The pre-registered result is the marks, and the gate was not passed in any run.

## Void check

- `attempts.tsv` has 201 start lines and 201 end lines. Every end line is `counted` with exit 0. There is no void line.
- The void check compared each start line's command with the command the tagged script writes for that row (its dry run, same host settings). Result: 201 the same, 0 differ (`void-check/void-check.txt`).
- The check was made before any run folder was opened (operator log, self-reported). The `attempts.tsv` here has SHA-256 `0c21d9317e9e99c8a5f2e468a5eff6cb8b0be36bdde28e8ef233b19bb26eed68`, the hash the operator log records at that check.
- To repeat it from this folder: `python3 void-check/void_check.py attempts.tsv void-check/dryrun-rows0-13.txt`. The output equals `void-check/void-check.txt`.
- `void-check/dryrun-rows0-13.txt` holds the two dry-run blocks of the reference file (lines 1–192 and 203–226). Host notes printed after them (disk use, package updates, system timers) are left out.

## The readings

`reading/` holds byte-identical copies of the two readings of these records:

- `results-rows-0-12.md` and `.json`: rows 0–12. The frame-check section at its end was added after the reading and answers its "pending" cells.
- `results-row-13.md` and `.json`: row 13.

Each was made by two independent readers whose values were reconciled against the raw files, with AI assistance (Claude); every number in the `.json` names its source file and the protocol line that defines it. Paths inside them use the author's layout: `stage2/runs/b70-records/stage2-rc1` (`RND`) is this folder, `runs/` is `attempts/` here, `~/runs/stage2-rc1-row13-guard.log` and `~/runs/stage2-rc1-operator.log` are at the top of this folder, and `records/2026-11-26-row13-end/void-check-invocation2.txt` is `void-check/void-check.txt`. Other files they cite under `records/` or `~/runs/` are the author's working notes and are not published.

## What is not here, and why

| Not published | Count in the copy of the round | Why |
|---|---|---|
| Media: `clip.mp4` copies of the input films | 4 files, 1,022 MB | Film pictures. This project publishes Tears of Steel pictures only from 0 to 82.08 s, without 74.08–79.38 s (a weapon is on screen; see [Withheld text](#withheld-text)), and no Sintel picture. |
| Frame images of the frame check (`frame-check/*.png`) | 212 files, 177 MB | Same reason. The marks, prompts and replies are published. |
| Packet captures of row 12 (`*.pcap`) | 3 files, 28 MB | They hold the private addresses of the internal Docker network. Their summary, `tag-offline-capture.json`, is published. |
| Raw model-server logs (`vllm-*.log`) | 6 files, 24 MB | Kept private. One of them shows the internal Docker network's address. |
| Watchdog logs (`watchdog-*.log`) | 3 files | Kept private. |
| Job logs (`gapcaster.log`, and per film `q/logs/*.log`) | 201 + 694 files, 6.3 MB | Kept private. They were not passed through the clean-up that wrote the other records. |
| `HELDOUT-RUNS.md`, `.lock`, `.stop-loggers` | 3 files | A note written after the copy, and two empty marker files. |

Never copied from the host, so not here either: the mixed films (`clip_with_ad.mp4`), the narration tracks and line audio (`*.wav`), `frames/` folders, `review.html` and posters. Row 13's media were deleted on the host during the run (EP Amendment 5; `stage2-rc1-row13-guard.log` lists all 54,076 files).

Departures from the protocol's publication text, stated plainly:

- HP section 5 lists `review.html` among a run's outputs, and EP Amendment 5 says the release archive holds the mixed films and narration tracks of rows 0–12. Neither is published. They show film pictures (Tears of Steel after 82.08 s, Sintel), and row 9's Chinese track uses a Chinese synthetic voice, which is not published in this repository or its release (the trial site's recordings are the dated exception under Related).
- HP sections 5 and 6 say Elephants Dream's result files are published in full and Sintel's like them. They are published, but Sintel's text is withheld, and so are the text of Tears of Steel after 82.08 s and any line or shot fact that describes violence, in Elephants Dream as in the other films ([Withheld text](#withheld-text), 1 Dec 2026).
- HP section 4 says every attempt is published with its logs. The job, server and watchdog logs are kept private. The harness's own records of every attempt (command, exit code, start and end times, device check, card memory, prefix-cache counters) are published.

## Withheld text

A departure from the protocol's publication text, decided on 1 December 2026, after the runs. The contest's rules say a submission must not contain violent content, and this repository is part of the submission. *Sintel* has violent scenes, *Tears of Steel* has weapons on screen after 82.08 s and in one shot before it (shot S015 of the 0–82.08 s excerpt, 74.08–79.38 s, where a man aims a rifle), and some lines and shot facts written for the other films describe violence. So that text is withheld from the published files, and that shot's picture from the published sample. Every number is kept.

- **Sintel** (`row6-a16`, and row 13's Sintel jobs in the release archive): every narration line, shot fact, dialogue transcript and planted-error text.
- **Tears of Steel after 82.08 s** (every Tears of Steel run of rows 0–12, and row 13's Tears of Steel jobs): the same text for anything after 82.08 s of the film. That is a shot or a dialogue span that ends after 82.083334 s, and a narration line that ends after it or was written from such a shot. For those lines, the frame check's line text and replies (rows 0, 2 and 3) and the triage's reasons are withheld too. The text of every planted error (the corrupted line and what it added) is withheld, because a planted error can borrow from anywhere in the film.
- **Text that describes violence, in the films whose text is published** (*Elephants Dream*, *Spring*, and *Tears of Steel* before 82.08 s): a narration line, an earlier draft, a shot's facts, a dialogue span, a planted error's text, a frame-check reason or reply, a triage reason or a cast-sheet entry that describes hitting, striking, attacking, lunging, weapons, blood or injury, fighting or threatening. A line that does is withheld whole, with its drafts, flags, subtitle cues, frame check and triage reasons; a shot that does has all five of its fact fields withheld. The candidates were found by a keyword pass, and each one was read; the patterns `VIOLENT` and `NOT_VIOLENT` in `cut_text.py` reproduce that reading.
  - In this folder: *Elephants Dream*, 10 narration lines and the facts of 39 shots over row 5's four runs (`row5-ed-a12` to `a14`, `row5-baseline-a15`), the frame check's reasons and replies for 4 of `row5-ed-a12`'s lines (and the line text of 2 of them), and 6 triage reasons; *Tears of Steel* before 82.08 s, the frame check's reason and reply for one line in `row0-a1` and one in `row3-a5` (a weapon in the picture before 82.08 s), and one triage reason.
  - In the release archive: *Elephants Dream*, 408 lines and the facts of 1,562 shots over its 169 jobs; *Spring*, 30 lines and the facts of 85 shots in 71 of its 169 jobs; *Tears of Steel* before 82.08 s, the facts of 4 shots.
  - The cast sheet that every *Tears of Steel* `script.json` copies (from `configs/cast_tears_of_steel.yaml`) has one entry, a character label whose description names a weapon. In every published copy its name, Chinese name and description are withheld: 39 in this folder, 1 in `recorded-2026-12-01/`, 1 in [`samples/tears-of-steel-0-82/`](../../samples/tears-of-steel-0-82/) and 169 in the release archive. No number uses the cast sheet.
- **Picture of the shot at 74.08–79.38 s, in the sample** ([`samples/tears-of-steel-0-82/`](../../samples/tears-of-steel-0-82/), and the same clip on the trial site's English demo page): in `clip_with_ad.mp4` the picture of frames 1778–1904 (74.083–79.375 s, all of shot S015) is replaced by black, with the sound unchanged; in `review.html` AD008's frame thumbnail is replaced by a black tile that reads "picture withheld (weapon on screen)". AD008's text and S015's shot facts do not mention the weapon and are kept. The video made for the submission shows no frame of that span either.
- **Three files outside this folder** carry the same text cut: [`eval/spotcheck_tears_of_steel_0-140.csv`](../../eval/spotcheck_tears_of_steel_0-140.csv), the Stage I spot check of the 0–140 s excerpt (the notes of its rows AD008–AD017, whose lines end after 82.08 s or were written from a shot that does; every verdict is kept, so its count of 13 accurate, 4 minor and 0 wrong still holds), [`samples/tears-of-steel-full-metrics.json`](../../samples/tears-of-steel-full-metrics.json), the metrics of a Stage I full-film run (the text of its 80 planted errors, and the original line of the 64 on lines after 82.08 s; every number is kept), and [`samples/tears-of-steel-0-82/script.json`](../../samples/tears-of-steel-0-82/script.json), the sample's draft (the cast-sheet entry above; cut by `cut_text.py` run on a copy of it, and then byte for byte the same as `recorded-2026-12-01/20261201T034253Z-station/script.json`).
- **How.** Each withheld string is replaced by `[withheld]`. Ids, times, durations, statuses, marks, parse errors, the presence of flags, counts and metrics are unchanged. Every number in this README still comes out the same from the files (checked on 1 Dec 2026, after the last cut, against the uncut originals). The cut was made by [`withheld/cut_text.py`](withheld/cut_text.py), run as `python3 withheld/cut_text.py .` in this folder (it cuts `recorded-2026-12-01/` too) and on the release archive's files; a second run changes nothing. Run on the originals, it gives every published file of this folder and of the archive byte for byte (checked on 1 Dec 2026).
- **Originals.** The originals of this folder's files and of the archive's are kept privately and are not published. [`withheld/withheld.sha256`](withheld/withheld.sha256) gives the SHA-256 of the 235 originals the cut changed in this folder, and [`withheld/withheld-row13-archive.sha256`](withheld/withheld-row13-archive.sha256) of the 2,764 it changed in the release archive. [`withheld/withheld-repo-files.sha256`](withheld/withheld-repo-files.sha256) gives those of the three files outside this folder; the earlier versions of the first two remain in the repository's history.
- **Not cut.** Text that describes neither *Tears of Steel* after 82.08 s nor violence, including the frame check's text about lines before 82.08 s that do not describe violence. The tag's own inputs (`configs/cast_tears_of_steel.yaml`, `gapcaster/prompts.py`, `gapcaster/inject.py`) and the pre-registered protocol text that lists them are unchanged; their weapon wording is the cast sheet the runs used. The unit tests' example sentences on branch `stage2` were replaced with neutral ones on 1 Dec 2026; no run uses them.

## Release archive (row 13's per-film files)

To keep this folder small, row 13's per-film files are in one archive instead:

- **File:** `stage2-rc1-row13-extra.tar.gz`, 23,790,638 bytes, SHA-256 `23a155380c0aeee494336b39301d75c2dd0e16c8cf440baac6fc996a6a1fb5b7`. Its files carry the text cut above. The archive before the cut is kept privately and is not published.
- **Where:** the GitHub release [stage2-rc1](https://github.com/tedinroc/gapcaster/releases/tag/stage2-rc1), published on 4 December 2026 on the existing tag (the tag does not move): https://github.com/tedinroc/gapcaster/releases/download/stage2-rc1/stage2-rc1-row13-extra.tar.gz
- **What:** 4,732 files, 162.4 MB unpacked: for each of the 676 film jobs, `script.json`, `facts.json`, `certificate.html`, `ad.srt`, `ad.vtt` and `ad_script.txt`; and the 676 raw `/metrics` reads (`tag-prefix-*.metrics`). Their parsed values (`tag-prefix-*.json`) and every film's `certificate.json` are in this folder.
- **Use:** unpack it at the root of the repository. It adds files under `results/stage2-rc1/attempts/row13-*/` and replaces nothing. Then, in this folder, `shasum -a 256 -c release-row13-extra.sha256`.

## Checking the files

- Every file of this folder except `SHA256SUMS` itself: `shasum -a 256 -c SHA256SUMS` (or `sha256sum -c SHA256SUMS`).
- Energy: copy `card0.csv`, `card1.csv`, `rapl.csv` and `phases.tsv` to an empty folder and run `scripts/energy.py` from the tag on it (`git show stage2-rc1:scripts/energy.py > energy.py; python3 energy.py <folder>`). It writes an `energy.json` byte-identical to the one here (checked on 1 Dec 2026). Do not run it on this folder: it overwrites `energy.json`.
- Size: about 4,900 files, about 36 MB. Every file was scanned before publication (last on 1 Dec 2026, after the last text cut) for personal names and handles, absolute home-folder paths, private network addresses, host and instance names, and machine IDs, and for any image, audio or video file. No hit was found, and no image, audio or video file is present. The release archive's files were scanned the same way, with the same result.

## Related

- **Sample:** a described sample of Tears of Steel 0–82.08 s (the picture of 74.08–79.38 s replaced by black: a weapon is on screen), recorded on the B70 on 1 Dec 2026 with `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08` on the tag, without `--inject`: [`samples/tears-of-steel-0-82/`](../../samples/tears-of-steel-0-82/). It is the video's Station take (start 03:42:53 UTC, folder `20261201T034253Z-station`), the third of three Station runs made that day with this command (the first two were a warm-up and an earlier take whose recording was cut off); the author chose it. It is a demonstration, not a row of the tag table. No number in this README comes from it. The takes' records are in [`recorded-2026-12-01/`](recorded-2026-12-01/).
- **Video:** https://youtu.be/dTEe5pAoWVw
- **Human trial:** it ran online in two rounds, 25–29 Nov and 12:00 on 2 Dec to 16:00 on 3 Dec 2026 (Taipei); both have ended. This folder holds no trial data, and this README gives no trial result. The anonymised trial report is [`docs/pilot-report-2026-12.md`](../../docs/pilot-report-2026-12.md); the results are under [Trials](../../README.md#trials) in the main README.
- **Trial site:** <https://tedinroc.github.io/gapcaster-trial/> stays online after the trial. A dated departure (owner's decision, 1 Dec 2026): EP Amendment 1 (section 8.4) said the two described recordings and the describers' review pages, which use a Chinese synthetic voice, would be removed from the public trial page by 12:00 on 30 Nov 2026. They were not removed and stay online, as trial material.

Contact: Ted Chen (tedinroc), tedinroc@gmail.com.
