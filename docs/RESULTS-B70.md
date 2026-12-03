# GapCaster on the Arc Pro B70: results

Every measurement of GapCaster on the organizer-provided Intel Cloud B70 instance. Times are Taipei time (UTC+8) unless marked UTC.

The results are the runs on the frozen tag `stage2-rc1`, in the next section. After the human trial comes the development and rehearsal history (Smoke to R20): earlier builds, and rehearsals of the tag harness on commits. The history is kept, and it is never pooled with the tag. How the pieces fit together is in [ARCHITECTURE.md](ARCHITECTURE.md). The rules every number follows are in [eval-protocol.md](eval-protocol.md) and [heldout-protocol.md](heldout-protocol.md).

- **Per-run files of the tag:** [results/stage2-rc1/README.md](../results/stage2-rc1/README.md). Some film text in the published result files is withheld: all of *Sintel*'s, *Tears of Steel*'s after 82.08 s, every planted error's, and any line, shot fact, check or cast entry that describes violence or a weapon; in the 0–82 s sample, one shot's picture (74.08–79.38 s) is black. Every time, mark and number is kept ([Withheld text](../results/stage2-rc1/README.md#withheld-text)).
- **A described sample:** *Tears of Steel* 0–82.08 s, made on the B70 on 1 December 2026 with `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08` on the tag, without `--inject`. To look at it without installing anything: the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) (review page and described clip). Its files: [samples/tears-of-steel-0-82/](../samples/tears-of-steel-0-82/), with the sample's own numbers in [its README](../samples/tears-of-steel-0-82/README.md). It is the video's Station take (start 03:42:53 UTC, folder `20261201T034253Z-station`), the third of three Station runs made that day with this command (the first two were a warm-up and an earlier take whose recording was cut off); the author chose it. The video's Studio take ran `scripts/demo.sh studio --offline-at 60 spring_commons.webm spring_commons.webm`. The records of both takes: [results/stage2-rc1/recorded-2026-12-01/](../results/stage2-rc1/recorded-2026-12-01/). They are demonstrations, not counted tag runs, and no number in this file comes from them.
- **Video:** https://youtu.be/dTEe5pAoWVw. The link is added on 3 December 2026, after the README and slide text freeze at 12:00 on 2 December. Six changes come after the freeze: round 2's end time, now 16:00 on 3 December ([Amendment 8](eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [Amendment 9](eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)); the video link ([Amendment 6](eval-protocol.md#amendment-6-after-the-tag-1-december-2026)); the trial numbers, added on 3 December ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 7); after 18:00 that day, the trial text revised for data quality, with clarity edits ([Amendment 10](eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026), item 5); on 4 December, corrections from a final check, with no number changed ([Amendment 11](eval-protocol.md#amendment-11-corrections-after-a-final-check-4-december-2026)); and, later in the early hours of that day, corrections from a last check of the live submission, with no result number changed ([Amendment 12](eval-protocol.md#amendment-12-corrections-after-the-final-verification-4-december-2026)).
- **Trial site:** [tedinroc.github.io/gapcaster-trial](https://tedinroc.github.io/gapcaster-trial/), where the trial ran; see [The human trial](#the-human-trial). Its trial pages play the drafts in a Chinese synthetic voice. To try GapCaster, use the English demo page above.

## Tag results (stage2-rc1)

### What the tag is

- `stage2-rc1` is an annotated git tag on commit `32c5e5e` (`32c5e5e47f4291a59aac31be0d79dc576dcfe611`). Its annotation names the pre-registration commit `bc33d33`. The tag is never moved. Amendments 4 and 5 of the evaluation protocol were written after it; they change no setting it freezes.
- Every run used the app image `gapcaster-app:2` (`sha256:d2c39752…`), the model server image `vllm/vllm-openai-xpu:v0.33.0` (`sha256:be3a9aea…`) and the checkpoint `RedHatAI/Qwen3.8-27B-INT4` at revision `e45c27e8…`. Every attempt's record names the commit and the app image.
- The runs were made on the B70 from a fresh clone of the tag. The tagged harness, `scripts/tag-runs.sh`, refuses to start unless the checkout is the tag with a clean working tree, and unless the images are the tag's.
- Host: two Intel Arc Pro B70 (32 GB each; card 0 on NUMA node 0, card 1 on NUMA node 2), two Xeon 6787P, 251 GiB of memory.
- Rows 0–12 ran on 25 November 2026, 09:07–11:43. Row 13, the 24-hour run, ran from 14:04 on 25 November to 14:13 on 26 November.
- **201 attempts: 32 in rows 0–12 and 169 in row 13. All 201 ended with exit code 0 and were counted. None was void.**
- One-card evidence: the preferred evidence of protocol section 3.6, as Amendment 4 records it. Station containers had only card 0's two device nodes and no `--privileged`. `/sys` still lists both cards, so the evidence covers device nodes only.
- Row 13 ran beside a disk guard (Amendment 5). After each queue's records were written, it deleted that queue's video and audio files. No reported number reads a deleted file. Row 13's mixed films and narration tracks are not kept.
- Two independent readers read every number from the round's records. Their readings were reconciled against the raw files.
- The tag numbers are final. They were locked at 12:00 on 30 November 2026. No row was re-run.

### How to read the tag numbers

- **Speed** is seconds of processing per content minute, per job, with the model server already running. It never includes the injected-error test.
- **Wall** is the start-to-exit time of the `gapcaster run` or `gapcaster queue` process. *Test included* marks a wall or energy figure that includes the injected-error test.
- Where a row has several runs, the median comes first and the range follows in brackets: 18.5 (16.9–18.8). n is the number of runs; row 13 is one run, and its n is the number of film jobs in it.
- **One card** means a Station row: card 0 works and card 1 has no model server (rows 0–6 and 12). **Two cards** means rows 7–11 and 13. A two-card number never stands for one card. A one-card speed never shares a sentence with a two-card number. The one exception is the Studio form that protocol section 3.7 requires (row 10).
- **Exploratory:** the single runs that protocol section 3.3 lists (rows 0, 4, 6 and 12, and row 5's baseline). They get no set check.
- **Row 13** is one run of 24 hours, made of 169 queues. It is reported as one run, with n stated (n = 676 film jobs).
- **Films.** *Tears of Steel* is the development film, so its numbers are in-sample. *Elephants Dream* is the held-out film. *Sintel* is a second film not used in development. *Spring* (no dialogue) ran only in row 13.
- **Energy** is both cards and both CPU packages, in Wh per content minute, from `scripts/energy.py`. DRAM, disks, fans and power-supply losses are not in it. "Net" subtracts the idle draw of row 1 (one card) or row 7 (two cards).
- **Gates** are the per-run quality gates of protocol section 4, plus the set checks for rows run with `--inject`. A gate that was not passed is reported as not passed.

### Row by row

| Row | Configuration | Cards | Runs | Reported: median (range) | Gates |
|---|---|---|---|---|---|
| 0 | Station, end to end: card 0's model server started, then one full *Tears of Steel* film, no `--inject` | one | 1, exploratory | 301.8 s from the server's start to the job's exit, with the GPU compiler cache already warm (4.7 MB kept on the host); the server was healthy after 72 s. Film 18.4 s per content minute. Card 0 peak 24,888.4 MiB; card 1 44.1 MiB. 70 lines placed, all fit. 3.02 s over the official subtitles (0.247 s per content minute). 2.411 Wh per content minute. | Shot facts not passed (129 of 130; the end credits did not parse). Frame check not passed (this is the first counted full *Tears of Steel* Station run). Fit, detected dialogue and canary passed. |
| 1 | Station: card 0's model server loaded and idle | one | 600 s | 305.9 W for both cards and both CPU packages. Card 1 at 44.1 MiB: the idle level used for the one-card checks. | none |
| 2 | Station: the *Tears of Steel* excerpt (0–140 s), `--inject 20` | one | 3 | 29.0 (28.7–30.1) s per content minute. Card 0 peak 25,658.5 (25,658.3–25,658.6) MiB. Over the official subtitles 0.40 (0.40–0.59) s. Easy 49 of 49 caught. Hard 44 of 49 as a set (at least 41 needed). Attribute 19 of 19. Clean lines flagged: 1, 0 and 1. 4.355 (4.319–4.495) Wh per content minute, test included. | Excerpt subtitles (at most 0.4 s) passed in 2 of 3; not passed in row2-a3 (0.59 s). Frame check not passed (row2-a2). Set checks passed. Every other gate passed in 3 of 3. |
| 3 | Station: the full *Tears of Steel* film, `--inject 40`; the headline row | one | 5 | 18.5 (16.9–18.8) s per content minute. Card 0 peak 25,726.6 (25,656.4–25,726.6) MiB; card 1 44.1 MiB. 66 (65–68) lines placed, all fit; 0.0 s over detected dialogue. Over the official subtitles 2.43 (1.62–2.89) s, which is 0.199 (0.132–0.236) s per content minute. Easy 40 of 40 in 5 of 5. Hard 37 (33–38) of 40; 181 of 200 as a set (at least 174 needed). Attribute 15 (13–17) caught of 15 (13–18) planted; 75 of 77 as a set. Clean lines flagged 3 (2–4) of 40 (reported, not gated). 2.812 (2.585–2.855) Wh per content minute, test included; card 0 alone 1.083 (1.010–1.097). | Shot facts passed in 4 of 5; not passed in row3-a9 (128 of 130). Set checks passed. Every other per-run gate passed in 5 of 5. Frame check: row3-a5 was checked too and did not pass. |
| 4 | Station: the model-only baseline (`--fit off`) on the excerpt and on the full film, `--inject` as in rows 2 and 3 | one | 1 + 1, exploratory | Excerpt: 18 lines placed, 3 over their silence (0.93 s in all); 0.0 s over detected dialogue; 0.59 s over the official subtitles. Full film: 70 placed, 3 over (1.06 s); 0.05 s over detected dialogue; 2.41 s over the official subtitles, inside row 3's range, so no advantage on subtitles is claimed. | Not gated. If gated, the excerpt run would not pass fit, excerpt subtitles and the hard set, and the full-film run would not pass fit and detected dialogue. |
| 5 | Station: *Elephants Dream* (held out), `--inject 40`, then its model-only baseline | one | 3 + 1 (baseline exploratory) | 20.6 (20.5–20.7) s per content minute. Card 0 peak 25,776.9 (25,776.4–25,776.9) MiB; card 1 44.1 MiB. 61 (60–61) lines placed, all fit. 0.0 s over detected dialogue: an internal consistency check, since the film has no official subtitle file. Easy 40 of 40 in 3 of 3. Hard 35 (32–36) of 40; 103 of 120 as a set, exactly at the limit of 103. Attribute 20 (18–23) caught of 23 (20–23) planted; 61 of 66 as a set. 3.036 (3.025–3.077) Wh per content minute, test included. Baseline: 59 placed, 5 over their silence (0.57 s in all), 0.0 s over detected dialogue. | Hard set not passed in row5-ed-a14 (32 of 40; at least 33 needed). Shot facts not passed in row5-ed-a13 (104 of 105). Frame check not passed (row5-ed-a12). Set checks passed. Baseline not gated (if gated, fit and the hard set would not pass). |
| 6 | Station: *Sintel*, a second film not used in development, `--inject 40`, with its official English subtitles | one | 1, exploratory | 18.5 s per content minute. Card 0 peak 25,699.4 MiB. 100 lines placed, all fit. 0.0 s over detected dialogue. **20.41 s over the official subtitles: 1.379 s per content minute, over the 0.25 s promise.** Easy 40 of 40, hard 35 of 40, attribute 18 of 19. 2.694 Wh per content minute, test included. | Subtitle promise not met. Shot facts not passed (148 of 149; the last shot). Every other per-run gate passed. No set check (one run). |
| 7 | Both model servers loaded and idle | two | 600 s | 358.5 W for both cards and both CPU packages. | none |
| 8 | Rush: one full *Tears of Steel* film, its calls spread over both servers; 3 runs with `--inject 40`, 3 without | two | 3 + 3 | Runs with the test: 14.1 (13.5–14.4) s per content minute; wall 198.63 (189.44–200.65) s, test included. Runs without: 13.7 (13.4–14.0) s per content minute; wall 169.49 (165.67–173.33) s. Rush's median wall is 0.760 of the Station's (row 3), test included in both. That is inside the 0.67–0.85 band, so Rush is reported at this ratio, not as a lead mode. Card peaks at most 25,727.7 MiB (card 0) and 24,462.7 MiB (card 1). Hard 113 of 120 and attribute 41 of 44 as sets. 2.507 (2.412–2.540) Wh per content minute in the runs with the test, test included; 2.157 (2.108–2.197) without. | Shot facts not passed in 3 of 6 (row8-inject-a17, row8-inject-a18, row8-noinject-a21). row8-noinject-a21 was 3.23 s over the official subtitles (0.264 s per content minute). Set checks passed. Every other gate passed. |
| 9 | Bilingual: `enqueue --bilingual`, English on card 0 and Traditional Chinese on card 1, full film, no `--inject` | two | 3 | Queue wall 248.0 (247.6–252.2) s; both languages done in every queue, 0 failed. R = 1.463 against Rush without the test (row 8): above 1.15, so "about the time of one language" is not used. R compares Bilingual jobs at 16 requests at once per Station with Rush at 32 spread over both servers; protocol section 3.7 names these rows, so R includes that difference by rule. Bilingual-to-Station ratio, against row 0's job wall: 1.095. Chinese jobs: 54–59 lines placed, all fit, 1–2 left to the describer. 3.078 (3.069–3.139) Wh per content minute of the film, for both languages. | Shot facts not passed in 4 of 6 jobs (row9-a24 and row9-a25, both languages; the Chinese job reuses the English job's shot facts). Every other gate passed. |
| 10 | Queue of 4 full *Tears of Steel* films, no `--inject`; in the third queue a Station is taken offline mid-queue | two | 3 queues, 12 films | Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card, row 3) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards). Per queue: 6.38 (5.89–6.44) content minutes per wall minute; wall 460.2 (455.8–499.0) s. 12 of 12 films done, 0 failed. Third queue: one station taken offline mid-queue; work moved to the other; 0 jobs failed. Card peaks at most 25,727.7 MiB (card 0) and 26,062.8 MiB (card 1), both under 28,300 MiB. 1.602 (1.593–1.694) Wh per content minute, the lowest of rows 0–12. | Shot facts not passed in 3 of 12 film jobs. Every other gate passed in 12 of 12. |
| 11 | TP=2 comparison: one model split over both cards, full *Tears of Steel* film, `--inject 40`, 32 requests at once | two | 3 | 15.1 (14.8–15.9) s per content minute. Wall 212.71 (209.51–222.62) s, test included: 1.071 times Rush's median wall with the test (row 8; computed), so TP=2 is not ahead. Card 0 peak at most 27,384.6 MiB, the highest sample of rows 0–12, under 28,300 MiB. Hard 110 of 120 and attribute 43 of 46 as sets. 2.708 (2.675–2.790) Wh per content minute, test included; no net figure, as there is no idle row for TP=2. | Shot facts not passed in 2 of 3 (row11-a30, row11-a31). Set checks passed. Every other gate passed. |
| 12 | Offline check: model server and job on an internal Docker network with no route out, with packet capture; full *Tears of Steel* film | one | 1, exploratory | 0 packets to non-local destinations and 0 external DNS queries from the GapCaster and vLLM containers during this run (three captures). The only name asked for was the server's container name. The claim is made for this run only. Film 17.4 s per content minute, exit 0. 2.453 Wh per content minute. | Every gate that applies passed (shot facts 130 of 130; no `--inject`, so no verifier gates). |
| 13 | 24 hours, both Stations. Each queue: *Tears of Steel*, *Spring*, *Elephants Dream* and *Sintel*, 16 requests at once per Station, no `--inject` | two | 1 run of 24 h: 169 queues, 676 film jobs | 5.337 content minutes per wall minute = 128.09 content hours per day, from the first queue's start to the last queue's end. 676 of 676 film jobs done, 0 failed. 0 server restarts, 0 canary rejections, 0 recoveries. 1.815 Wh per content minute (net 0.704). Card peaks 25,804.9 MiB (card 0) and 25,755.5 MiB (card 1), under 28,300 MiB in every queue. First hour to last hour: rate +1.13%, energy −0.84%, about 1.5 standard errors. Prefix-cache hits 0. Each film ran 169 times. | Shot facts not passed in 219 of 676 jobs (one shot each; 115 of them *Sintel*). Fit, detected dialogue and canary passed in 676 of 676. *Tears of Steel* jobs: 7 of 169 above 0.25 s per content minute over the official subtitles. *Sintel*'s overlap was not measured (the queue passes no subtitles for it). |

### The single-card promises, judged on row 3

Protocol section 3.4 judges the Stage I promises for one Arc Pro B70 on the Station row only: card 0 works, card 1's model server is stopped, and the run shows it used card 0 only. Speed and memory come from the same runs.

| Stage I promise (proposal page 11) | Row 3, five runs | Met |
|---|---|---|
| At most 60 s of processing per content minute | 18.5 (16.9–18.8) s | 5 of 5 |
| At most 30 GB (28,610 MiB) on the card | card 0: 25,726.6 (25,656.4–25,726.6) MiB, also under our own line of 28,300 MiB; card 1: 44.1 MiB, no model server | 5 of 5 |
| On a full film, at most 0.25 s of narration over the official subtitles per content minute | 0.199 (0.132–0.236) s | 5 of 5 |

- Every row-3 run's device check saw only card 0's two device nodes, one XPU in PyTorch and one OpenVINO GPU, with `ZE_AFFINITY_MASK=0`. Card 1 stayed at 44.1 MiB, its idle level in row 1.
- The CPU pinning (card 0's server on CPUs 0–15, the job on the rest of socket 0) is the tagged script's setting. The host's CPU topology itself is not in the records.
- Over the 9 one-card full-film runs of the tag, the subtitle promise was met in 8. It was not met on *Sintel* (row 6).

### Gates that were not passed

Protocol section 4 checks the gates per run. A failed gate changes nothing on the tag; it is reported.

- **Frame check** (gate "no new errors"): not passed in any of the four runs checked. See the next section.
- **Shot facts parse as JSON:** not passed in 16 of the 41 gated film jobs of rows 0–12, and in 219 of the 676 film jobs of row 13. Each failing job left one or two shots unparsed. In *Tears of Steel* this was most often the end credits. Only the first 200 characters of a reply are stored, so the records do not show why a reply did not parse.
- **Excerpt subtitles** (at most 0.4 s): not passed in row2-a3 (0.59 s).
- **Hard set, per run:** not passed in row5-ed-a14 (32 of 40; at least 33 needed).
- **Subtitle promise, one card:** not met on *Sintel* (row6-a16: 1.379 s per content minute).
- **Subtitle promise, two cards:** listed because protocol section 4 asks for every full-film run with official subtitles. It was above 0.25 s per content minute in row8-noinject-a21 (0.264) and in 7 of the 169 *Tears of Steel* jobs of row 13. Over every two-card job on *Tears of Steel* (rows 8–11 and 13), it was met in 188 of 196.
- **Set checks:** every set passed both the hard and the attribute check (rows 2 and 3, row 5 on *Elephants Dream*, row 8 with the test, and row 11). The *Elephants Dream* hard set passed with no margin.
- **Baselines** (rows 4 and 5) are reported against the gates but not gated. If gated, each would fail fit. The excerpt baseline would also fail the excerpt subtitle and hard-set gates, the full-film baseline the detected-dialogue gate, and the *Elephants Dream* baseline the hard-set gate.

### Frame check

Section 4's frame check, run as Amendment 3 describes: for each placed line, one independent call to `claude-opus-5-5` with the line's midpoint frame and the protocol's prompt, which marks the line accurate, minor or wrong. Sampling is not controlled. It was made on 25 November, after the runs, from each run's own clip. The protocol names three runs. row3-a5 was checked first, under another reading of "the first counted full *Tears of Steel* Station run", and it is reported too.

| Run | Placed lines | Accurate | Minor | Wrong | Gate "no new errors" |
|---|---:|---:|---:|---:|---|
| row2-a2, the first excerpt run | 16 | 7 | 5 | 4 | not passed |
| row0-a1, the first counted full *Tears of Steel* Station run | 70 | 17 | 17 | 36 | not passed |
| row5-ed-a12, the first counted *Elephants Dream* run | 60 | 15 | 16 | 29 | not passed |
| row3-a5, the first run of row 3 (also reported) | 66 | 16 | 16 | 34 | not passed |

- The gate was not passed in any of the four runs.
- After the marks were final, an exploratory triage looked again at each line marked wrong. Two AI judges of the same model family looked at each line, with frames from across the line's playback and the shots it was written from. It was not pre-registered, and it changes no mark. In every run, most "wrong" marks pointed at timing: what the line describes is on screen while it plays, or just before or after, but not at the one midpoint frame. Both judges called it timing for 4 of the 4 wrong lines in row2-a2, 26 of 36 in row0-a1, 24 of 29 in row5-ed-a12 and 23 of 34 in row3-a5. Lines that describe something the picture never shows are a minority. The judgements are published, labelled exploratory and AI-judged: [results/stage2-rc1/frame-check-triage/](../results/stage2-rc1/frame-check-triage/) ([summary](../results/stage2-rc1/README.md#frame-check-exploratory-triage)).

### Elephants Dream and Sintel

- Held-out numbers come only from the three counted *Elephants Dream* runs and its baseline: row5-ed-a12, row5-ed-a13, row5-ed-a14 and row5-baseline-a15. The file's first read matched the SHA-256 in the manifest.
- *Elephants Dream* is a DivX AVI, which GapCaster always re-encodes. Its prepare stage took 57.01–58.69 s, against 25.5–30.31 s for *Tears of Steel* in row 3, so the two films' speeds differ by that stage.
- The hard set's character kind was never planted on *Elephants Dream*, because the film has no cast sheet.
- *Sintel* ran once (row 6). Its first read was 888.032 s long, within 1 s of the expected 888.035 s, so its subtitle overlap is reported. That the official `sintel_en.srt` lines up with this encode was assumed, not checked, as heldout-protocol section 6 says.
- Exploratory, after the run, not the pre-registered result: 15 of the 26 official cues could be matched by text to speech that Whisper found, and they start a median 1.25 s after it. With the cues shifted by that median, the overlap would be 9.10 s, or 0.615 s per content minute, still over 0.25 s, so the offset explains about half; the rest is narration that starts right after speech while a cue is still on screen. The pre-registered result stays 1.379 s per content minute, promise not met. The check is published: [results/stage2-rc1/exploratory/sintel-offset-check.txt](../results/stage2-rc1/exploratory/sintel-offset-check.txt).
- *Elephants Dream* and *Sintel* also looped in row 13, for throughput only. Those drafts are never shown or reported as results for either film.

### The 24-hour run (row 13)

- It was planned for 24 hours from 14:07 on 25 November, and the plan was written down before the first queue. It was not shortened and not stopped early. The last queue started 157.7 s before the planned end and ran to completion.
- The rate counts the content of all 676 films over the wall time from the first queue's start to the last queue's end, the gaps between queues included. Over the planned 24 hours alone it is 5.328 (films finished inside) or 5.3385 (the two films that straddle the end prorated) content minutes per wall minute.
- Energy pools the 169 queue phases: 1.815 Wh per content minute. Over the same window as the rate, gaps included, it is 1.825.
- 0 film jobs failed. There were 0 canary rejections, 0 server recoveries, 0 server restarts and 0 calls moved between servers. Neither model-server container was re-created. No operator action is recorded during the run.
- The median queue ran at 5.39 content minutes per wall minute, 0.845 of row 10's median (6.38). Three of row 13's four films need more processing per content minute than *Tears of Steel*, and card 0 sat idle for about 100 s at the end of every queue. Neither cause was isolated.
- Row 13's rate cannot be written in the Studio form of protocol section 3.7, because no tag row gives a Station rate for its four-film mix. It is given as a two-card rate only.
- Caches: the Intel GPU compiler cache, into which OpenVINO compiles Whisper's kernels, was kept on the host and mounted in 169 of 169 queues (4.7 MB before and after). OpenVINO's own model cache is not configured at the tag, so it was not used. Whether any cache entry was read is not in the records.
- Drift: the first hour (7 queues) ran at 5.3240 and the last hour (7 queues) at 5.3842 content minutes per wall minute, +1.13%. Energy went from 1.8307 to 1.8154 Wh per content minute, −0.84%. The difference is about 1.5 standard errors of the queue-to-queue scatter. Possible confounds, not measured: the first queue ran on freshly started servers, and the host's scheduled update timers fell in the first hour and may have run in the last.

### Across the tag

- Prefix caching was off on every server. Its hit counter was 0 in all 764 readings (88 in rows 0–12, 676 in row 13).
- The content canary rejected no reply and made no recovery in any film job of the tag (44 in rows 0–12, 676 in row 13). No tag run needed a rescue.
- Card 1 stayed at 44.1 MiB through every one-card run. Card 0's one-card peaks ranged from 24,858.0 MiB (row 12) to 25,776.9 MiB (*Elephants Dream*).

### Not measured on the tag

- Decoding and encoding on the cards' media engines: ffmpeg runs on the Xeon cores.
- *Sintel*'s subtitle overlap in row 13: the tagged queue passes no `--ref-srt` for it.
- Whether the GPU compiler cache was read in each job, and why a shot-facts reply did not parse.
- Why model loading takes about 13 s in a fresh container (13.3–13.4 s in row 3) against 7.8 s in a long-lived one (R14).
- The content canary's rescue path and the `--llm-restart-cmd` restart path on a breaking server: unit tests only, since no tag run met a breaking server.
- Per-film card peaks inside a queue: the harness records each queue's peak.
- The idle draw of row 13's restarted servers: its net energy uses row 7's.
- The dialogue map's sensitivity to audio encoding on films other than *Tears of Steel*.

## The human trial

- The trial with describers and listeners ran online only, on the trial site, in two trial rounds with the same material and rules (Taipei time):
  - **Trial round 1:** 00:00 on 25 November to 22:00 on 29 November 2026 (protocol section 8 and Amendments 1–3). Its data were locked at 12:00 on 30 November.
  - **Trial round 2:** 12:00 on 2 December to 16:00 on 3 December 2026 ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026); extended on 3 December by [Amendment 8](eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [Amendment 9](eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)). It added participants. Its data were locked when it closed, at 16:00 on 3 December.
- The trial inbox closed at the end of trial round 1. It accepted answers again only inside trial round 2's window, and refused them outside it.
- **Results** (pooled over both rounds and both routes, as frozen at round 2's data lock, 16:00 on 3 December 2026; each round on its own as well, round 1 as frozen at 12:00 on 30 November; [Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 6, and Amendments [8](eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [9](eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)).
  - **What worked** (the same trial and its pre-registered questions; every value is in [the trial report](pilot-report-2026-12.md), and each still holds when identical submissions are counted once, see Data quality below):
    - **Blind and low-vision listeners rated their understanding higher with the raw draft:** their understanding of *Spring* (clip B, no dialogue, chosen by a rule that favours the draft, [section 8.2](eval-protocol.md#82-clips-and-narration)), rated 1 to 5, rose from a median 1 to 4, and of *Tears of Steel* 0:00–1:22 (clip A) from 3 to 4 (n = 11; with identical submissions counted once, exploratory, 1 to 4 and 2.5 to 4, n = 8). They heard each clip plain first, then with the draft, so the rise includes hearing it twice.
    - **They rated the draft's content and its voice's clarity 4 of 5 on both clips** (medians; content n = 11 and 10, voice clarity n = 10 and 11, for clips B and A; counted once, exploratory, n = 7–8).
    - **They would watch more films with audio description like this: 4 of 5 on both clips** (n = 11 and 10; counted once, exploratory, n = 8 and 7; "would watch again" in the trial report). The protocol reads this as interest in audio description in general, not as a rating of this draft.
    - **Newcomers would use it:** 8 open describers who answered that they had no audio-description experience (a separate group, never pooled into the targets) gave a median 4 of 5 (n = 8; also 4 under the exploratory side by side in the trial report). On the same question, the 5 counted describers, who have written or been trained in audio description, gave a median 3 of 5 (n = 5).
    - **Two of the five counted describers edited the draft in under half the time they took to write from scratch:** time ratios 0.04 and 0.36 (each of the five: 0.04, 0.36, 1.02, 1.19 and 2.14; median 1.02, n = 5). Both records are among those in question under Data quality (Amendment 10); without its from-scratch half recorded at about 95 minutes, the first is 0.25.
  - **The pre-registered targets** (eval-protocol section 8.5):
    - **Describers' edit time.** The median over describers of each describer's editing time divided by their from-scratch time, per content minute, was **1.02** (n = 5 describers with both an edited and a from-scratch half timed; the target is at most 0.5 with n ≥ 3). No describer was marked as writing with their own tools and timing themselves. Counted: 5 describers, 0 invited and 5 open; 0 in round 1 and 5 in round 2. Round 1: no one counted; round 2 on its own: 1.02 (n = 5).
    - **Blind and low-vision listeners' overall rating.** The median over listeners of each listener's mean overall rating of the raw draft was **3.50 of 5** (n = 11; the target is at least 4 with n ≥ 5). Counted: 11 listeners, 0 invited and 11 open; 0 in round 1 and 11 in round 2. Round 1: no one counted; round 2 on its own: 3.50 of 5 (n = 11).
    - **The describers' accuracy marks** on the draft lines of their edited halves: 22 correct, 14 minor error, 19 wrong and 0 unmarked, of 55 lines.
    - **Separate groups, never pooled into the targets** (counts only): 7 listeners who answered sighted (7 counted), and 8 open describers who answered that they had not written or been trained in audio description (8 counted).
    - No clip was left out under the exposure rule ([Amendment 1](eval-protocol.md#amendment-1-the-human-trials-run-as-one-round-2529-november-2026)).
    - Per-person values, under a label in place of each code ([Amendment 10](eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026)), and every count by round and route: [the trial report](pilot-report-2026-12.md).
  - **Data quality** (from a check on 3 December 2026, after the data lock, that began shortly before these results were first published, at about 17:20, and finished after; [Amendment 10](eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026); details and an exploratory side by side in [the trial report](pilot-report-2026-12.md#data-quality-amendment-10)):
    - **Identical submissions.** 9 of the 18 counted listeners' answer rows fall into 3 sets, each identical in all 16 answers the report shows per listener: one set of 5 (4 blind or low vision, 1 sighted) and two sets of 2 (sighted). Two describers' edited halves have identical measures (shares kept, edited and deleted, lines added, edit distance and mark counts); their times and ratings differ (one counted describer, one newcomer).
    - **Times.** Checked for every counted listener: 6 of the 18 listening results, 4 of them from blind or low-vision listeners, arrived less than 330 s (the length of the four recordings) after their code's first consent record; the page lets answers be given before a code exists, and a consent record can arrive late, so this alone does not show that the audio was skipped. One counted describer's from-scratch half recorded about 95 minutes for 42 s of film (that describer's ratio is 0.04 with it, 0.25 without); one newcomer recorded under 10 s on three halves.
    - **The trial site** did not stop one browser from sending answers under several codes, did not check that the audio was played, and kept review progress per browser rather than per code. How these records arose has not been established.
    - **Nothing is removed.** The pre-registered results above stand as computed: listeners 3.50 (n = 11) and describers 1.02 (n = 5), both not met. With each set of identical submissions counted once (exploratory, not pre-registered; the rule was set after the results were seen), the listeners' rated understanding still rises (heard second, so it includes hearing each clip twice), clip B (chosen by a rule that favours the draft) 1 → 4 and clip A 2.5 → 4 (n = 8); their mean overall rating has a median of 4.00 (n = 8), which is not a result against the target; and the describer median stays 1.02 (n = 5).
- **1 December 2026, owner decision: the trial site stays online after trial round 1.** This departs from the evaluation protocol ([Amendment 6](eval-protocol.md#amendment-6-after-the-tag-1-december-2026) records it). Amendment 1 (section 8.4) said that the two described recordings and the describers' review pages, which use a Chinese synthetic voice, would be removed from the public trial page after 22:00 on 29 November and before 12:00 on 30 November. They are still on the site, so that promise was not kept. On 1 December 2026 the owner decided that the whole site, these recordings and review pages included, stays online at [tedinroc.github.io/gapcaster-trial](https://tedinroc.github.io/gapcaster-trial/). Amendment 1 had called them trial material only, until the terms of that voice's training data are checked. Those terms have still not been checked (Amendment 6). The inbox reopens only for trial round 2 (Amendment 7). The site is where both trial rounds run; its trial pages play the drafts in a Chinese synthetic voice. To try GapCaster, use the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/).

## Development and rehearsal history (Smoke to R20)

Everything in this part was measured before the tag runs, round by round. Smoke to R17 ran earlier builds while GapCaster was developed. R18 to R20 rehearsed the tag harness on commits before the tag. All of it is exploratory, and none of it is pooled with the tag. Where a round measured the same thing as a tag row, the tag row is the result; notes marked **Tag:** point to it. Every number below carries its round label (Smoke, X0, X2, Full-1, Soak 1–2, R3 to R20, TTS bench, CPU profile, Review); a number in a table belongs to the round of its section. The numbers are copied from the notes written right after each round, except values marked as read afterwards from the round's logs or `script.json`. A value marked "computed here" is plain arithmetic on those numbers.

### How to read the numbers

- **Host.** Two Intel Arc Pro B70 (32 GB each; card 0 on NUMA node 0, card 1 on NUMA node 2), two Xeon 6787P, 251 GiB of memory, Ubuntu 26.04.1.
- **Film.** *Tears of Steel* (Blender Foundation, CC BY 3.0). "Clip" is 0:00–2:20 (140 s); "film" is the whole 734.2 s, 12.24 content minutes. It is the development film, so every number is in-sample. Before the tag, the only other film run on the B70 was *Spring* (Blender Foundation, CC BY 4.0; no dialogue; the 464 s Wikimedia Commons copy): the trial drafts of R15 and R16, and the filming script's Studio demo in R20. R19 converted the *Tears of Steel* excerpt into the formats of *Elephants Dream* and *Sintel*; neither film was read before the tag.
- **Seconds per content minute** are per job, with the model server resident: a fresh GapCaster process loads Whisper and Kokoro inside the run, vLLM is already serving (its start-up, 65–69 s for v0.33.0 in R4, is not counted), and the injected-error test after the draft is not counted. R15 adds one end-to-end time that does include the server's start-up, labelled as such.
- **One card, as the evaluation protocol defines it** (section 3.4): card 0 working and no model server on card 1. R12, R13, R15–R17 and the Station rows of R18 and R20 ran their one-card films this way. R7, R9, R10, R11 and R14 had the other card's server loaded but idle during their one-card rows, and say so.
- **Card memory peak** comes from `xpu-smi dump --metrics 18`, one sample per second per card (from X2 on). The Stage I promise of ≤ 30 GB is 28,610 MiB; we hold ourselves to 28,300 MiB, with speed and memory from the same run.
- **Over the subtitles** is the number of seconds of placed narration that overlap the film's official subtitle cues (`TOS-en.srt`, used only for evaluation). The Stage I promise for the full film is ≤ 0.25 s per content minute, which is ≤ 3.06 s for this film.
- **Lines** are written as placed/fitting: "67/67" means 67 lines were placed in silences and all 67 fit their silence.
- **Injected errors** (`--inject N`) corrupt the first N placed lines after the draft (20 on the clip, 40 on the film) and ask the verifier about each corrupted line. *Easy*: an absurd detail appended, or a character swapped. *Hard*: a noun or verb borrowed from another shot, a swapped character, or the line written for a neighbouring silence. A catch is a "not supported" verdict; *missing* counts cases that got no verdict at all. On the film this is 80 verdicts. A third set, *attribute* (a colour, count, side or posture changed), has run since R14. How many attribute cases are planted depends on the draft, so it is written as caught/planted.
- **Single-card and two-card numbers** sit in separate rows or sentences, and every two-card number says so.
- **Run names** (s0-a, duo-b, cpu-pool-c, …) are neutral labels for the runs within a round.

### Rounds at a glance

| Round | When (Taipei) | What it tested | Main result |
|---|---|---|---|
| Smoke | 6 Nov | first end-to-end run on Intel hardware; two cards, TP=2, FP8; clip | works; 75.0 s per content minute (two cards) |
| X0 | by 11 Nov | checks of the smoke run's logs and of the host | prefix caching was off; links are PCIe Gen5 x16 |
| X2 | 11 Nov 22:29–22:41 | one card, INT4, clip, three runs | 56.2–57.6 s, and 49.5 s at 16 requests at once; peak 27,480 MiB |
| Full-1 | 11 Nov 23:00–23:09 | one card, INT4, full film | 38.4 s; peak 26,930 MiB; server broke during the injected-error test |
| Soak 1–2 | 12 Nov 00:00–04:16 | 8 server setups × 30 min of synthetic load, then one full film | synthetic load never broke the whole server; the real film did |
| R3 | 12 Nov 11:52–13:03 | full films only: vLLM v0.26.0 against llm-scaler 1.5 | v0.26.0 broke 5 of 5 films; llm-scaler 0 of 3 |
| R4 | 12 Nov 13:04–13:56 | content canary on a breaking server; vLLM v0.33.0 × 3 | canary recovered all 3 whole-server failures in 2 films; v0.33.0 0 of 3 broke, 34.6–35.5 s |
| R5 | 12 Nov 18:03–18:32 | a later canary revision; v0.33.0 × 2 more | v0.33.0 0 of 5, v0.26.0 7 of 8 (p ≈ 0.005) |
| R6 | 12 Nov 18:33–19:09 | parallel writing; models from the local cache only | quality held, only about 11% faster: the voice was the bottleneck |
| R7 | 12 Nov from 19:10 (duo-b at 20:50) | two Stations, one per card and socket | two films in 437 s and 433 s (two cards); about 2.0–2.07 times the throughput of one Station alone, depending on which Station alone is the baseline |
| TTS bench | 12 Nov 20:43 | Kokoro on the card against the Xeon | 1.29 s per line on the card, 0.24 s on 16 CPU threads |
| R8 | 12 Nov 20:58–21:28 | Kokoro as a pool of CPU pipelines | 25.2–25.5 s per content minute; writing 36–39 s |
| CPU profile | 12 Nov 21:30 | where the CPU stages spend their time | re-encoding 41.5 s, keyframes one by one 39.9 s |
| R9 | 12 Nov 21:42 | faster CPU stages, with the audio copied as well | about 16 s on one card, but subtitle overlap 5.73–6.25 s: MP3 regression |
| Review | 12 Nov 22:00 | a separate AI-assisted code review of the CPU-stage changes | 4 real issues, all fixed |
| R10 | 12 Nov 22:05–22:19 | audio re-encoded again; one card (card 1's server loaded) and two Stations | one card (s0-a, s0-b): 17.8–18.3 s; peak ≤ 25,588 MiB; overlap 1.97–2.09 s. Two Stations on two cards: both films done in 265 s |
| R11 | 13 Nov 01:16–01:55 | Rush and TP=2, same code | Rush only 1.08–1.16 times one Station; TP=2 not ahead |
| R12 | 13 Nov 01:55–02:20 | the wrong-socket control; the first network check (protocol section 3.9) on an internal Docker network | socket binding: differences within 3%. Network check: the film failed after 62 s, because Kokoro's phonemizer tried to download a spaCy model at run time |
| R13 | 13 Nov 02:21–02:27 | the network check again, with a prepared image | the film finished with exit code 0; packet capture not done yet |
| R14 | 13 Nov 02:28–02:57 | fixed-thread voice pool and writing cap; model-only baseline; attribute set; Rush; queue with a server stopped | Rush on two cards: 13.1 and 13.6 s, 1.36–1.41 times one Station. Baseline on one card: 6 lines over their silences, 3.18 s over the subtitles. Queue on two cards: 4 films, 0 failed |
| R15 | 13 Nov 03:24–04:07 | one card isolated, parallel × 3 and serial × 3; end to end from a cold server; Traditional Chinese drafts; Bilingual | One card, parallel writing: 16.9–17.8 s (median 17.7); serial writing: 20.5–20.9 s. All six one-card runs: peak 25,644 MiB, subtitle overlap over 3.06 s in 3 of 6. End to end on one card: 287 s. Bilingual on two cards: 245 s, R ≈ 1.29 |
| R16 | 13 Nov 10:59–11:56 | the first round on a commit (29030f3), fresh containers: energy; network check with packet capture; Bilingual R like for like; trial drafts | Station 18.2–19.6 s, 2.41–2.58 Wh per content minute (cards and CPU packages; the 19.6 s run overlapped the download of the *Sintel* file on the same host). The capture caught OpenVINO's usage telemetry (8 lookups of www.google-analytics.com). Bilingual R = 1.46. Trial drafts 7/7 and 13/13 lines placed |
| R17 | 13 Nov 12:06–12:24 | commit 40d9796 (telemetry declined); the GPU compiler cache kept on the host; network check again | Station 17.6–18.3 s. Network check: 0 packets to non-local destinations and 0 external DNS queries |
| R18 | 22 Nov 18:00–20:13 | rehearsal of the tag harness, every row but rows 5 and 6, *Elephants Dream* and *Sintel* (commit bc33d33) | 29 of 29 runs counted. Station 17.6–18.9 s (median 18.0), subtitle promise met in 5 of 5, excerpt subtitle gate met in 2 of 3, verifier gates passed; Bilingual R = 1.45; row 12's capture clean |
| R19 | 22 Nov 20:17–20:25 | the formats of *Elephants Dream* and *Sintel* (DivX AVI, MKV) on the development excerpt | all four formats ran; MP3 audio found about 3 s less speech |
| R20 | 24 Nov 11:46–15:33 | the preferred single-card evidence (containers with only card 0's device nodes, no `--privileged`), commits 269516f, 5275240, bb5cd0b, e199702 and 7956a96 | first rehearsal stopped on numactl's missing capability; after the fix, all four conditions (written out during the second rehearsal, before its quality results were read) held on 5275240: 10 of 10 runs counted, only card 0's nodes visible, card 1 idle, row 12's capture clean. Station 17.3–18.8 s (median 17.8); excerpt subtitle gate met in 2 of 3. The tag uses this evidence |
| Tag, rows 0–12 | 25 Nov 09:07–11:43 | the tag `stage2-rc1`: rows 0–12 | 32 of 32 attempts counted, none void. See [Tag results](#tag-results-stage2-rc1) |
| Tag, row 13 | 25 Nov 14:04 – 26 Nov 14:13 | the tag: the 24-hour run on both Stations | 169 of 169 attempts counted, none void. See [Tag results](#tag-results-stage2-rc1) |

### Where it stood before the tag (development summary)

Superseded by the [tag results](#tag-results-stage2-rc1). Kept as the development summary. Its headline, R15, was three runs on a build that was not a commit. **Tag:** row 3 has the five-run headline.

**One card, as the evaluation protocol defines it** (Station 0 on card 0, no model server on card 1; R15, three full-film runs with parallel writing), against the Stage I promise for one Arc Pro B70:

| Promise (Stage I proposal, page 11) | Measured (R15: runs one-par-a, one-par-b, one-par-c) |
|---|---|
| ≤ 60 s of processing per content minute | 17.7, 16.9 and 17.8 s; median 17.7 s |
| ≤ 30 GB on the card | card 0 peaks of 24,890, 25,644 and 25,644 MiB in these three runs (from the round's once-a-second memory log, cut afterwards at each job log's creation and last-write times; read afterwards, not in the round notes), so speed and memory come from the same run; 25,644 MiB over all six one-card runs; card 1 at 44 MiB throughout, with no server on it |
| ≤ 0.25 s over the official subtitles per content minute (≤ 3.06 s for this film) | 2.03, 3.48 and 1.67 s, which is 0.17, 0.28 and 0.14 s per content minute (computed here: ÷ 12.24). **Run one-par-b is over the promise.** |

Setup: vLLM v0.33.0 serving Qwen3.8-27B INT4 on card 0 only; Whisper INT8 on the same card; Kokoro on the Xeon as 4 pipelines × 8 threads, each driven by a fixed thread; the job was confined to card 0 with `ZE_AFFINITY_MASK=0` (checked in R7, not repeated) and ran on socket 0; 32 requests at once for shot facts and verification, and at most 16 runs of silences written at once. Speed is per job with the model server resident. R15's build was not a commit. Its code equals commit 29030f3 apart from comments and one later fix in `media.py` (the video copy selects streams by their absolute index, which picks the same streams for Tears of Steel); it is not tagged.

What these numbers are, and what they are not:

- Three runs, not the five-run medians the protocol asks for headline numbers; the development film, so in-sample.
- **The subtitle promise was not met in every run.** Of the six one-card runs of R15, three overlapped the subtitles by more than 3.06 s: one-par-b (3.48 s) and two of the three serial runs (3.23 and 3.12 s). Over all six the range is 1.67–3.48 s, 0.14–0.28 s per content minute (computed here). Writing is sampled (temperature 0.4), so the lines change from run to run. Nothing is tuned on this film to bring the overlap down, because that would be tuning on the development film.
- Every placed line fit its silence, and every run caught all 40 easy cases.
- Evidence that the job used only card 0: only card 0's model server was running, and card 1 stayed at 44 MiB (R15; also X2). `ZE_AFFINITY_MASK` held for both OpenVINO and PyTorch inside the job (checked in R7, not again in R15).
- The earlier one-card runs of R10 (18.3 and 17.8 s per content minute, 24,890 and 25,588 MiB, 2.09 and 1.97 s over the subtitles) had card 1's server loaded, so they do not meet the protocol's rule.

**One card, end to end** (R15): from starting card 0's model server to the finished film, 287 s (server 65 s, film 218.5 s, and about 3.5 s outside both: starting the server container, the health-check poll, starting the job and writing its outputs), about 23.4 s per content minute. One run, no server on card 1, no injected-error test.

**Two cards** (every row uses both cards):

| Two cards | Measured | Round |
|---|---|---|
| Two Stations, one full film each at the same time | both done in 265 s (17.9 and 18.9 s per content minute) | R10 |
| Two Stations, earlier build (Kokoro on the cards) | both done in 437 s and 433 s; about 2.07 times the throughput of Station 0 alone (duo-a; about 2.0 against Station 1 alone), about 2.05 times over both pairs | R7 |
| Rush: one film, calls spread over both servers, fixed-thread voice pool, writing capped at 16 | 13.1 and 13.6 s per content minute | R14 |
| Rush, earlier build (no fixed threads, no cap) | 17.0 and 15.9 s per content minute | R11 |
| Queue: 4 full films through `gapcaster queue`, card 1's model server stopped 120 s in | 4 of 4 finished, 0 failed; 488 s; 6.02 content minutes per wall-clock minute, including the interruption | R14 |
| Bilingual: English and Traditional Chinese of the full film through `gapcaster queue` | both done in 245 s, 0 failed; R ≈ 1.29, superseded: its denominator came from another build. Like for like, R = 1.46 (R16) and R = 1.45 (R18, rehearsal). **Tag:** R = 1.463 (row 9) | R15, R16, R18 |
| TP=2 INT4: one model across both cards, two films at once | both done in 278 s | R11 |

In R14, one Station on card 0 did the film at 18.5 s per content minute (16 requests at once) and at 17.8 s (32 at once, writing 16), with card 1's server loaded but idle. Rush is 1.36–1.41 times as fast as the first, as the round notes give it, and 1.31–1.36 times as fast as the second (computed here). TP=2 was run again with the fixed-thread voice pool and the writing cap in R18, a rehearsal on commit bc33d33 (exploratory): 15.3, 15.5 and 15.3 s per content minute in runs with the injected-error test, not faster than Rush in the same rehearsal (15.0, 15.0 and 14.1 s in its runs with the test). R18 also ran the model-only baseline on the excerpt. **Tag:** TP=2 is row 11, Rush row 8, the baseline row 4.

**Server stability on full films** (Qwen3.8-27B INT4 on one card; a "failure" means the whole server answered every request with `!` until restarted):

| Server | Full-film runs | Whole-server failures | Rounds |
|---|---:|---:|---|
| vLLM v0.26.0 (upstream image), 8 or 16 requests at once | 8 | 7 | Full-1, Soak 2, R3 (3 runs), R4 (2), R5 (1) |
| Intel llm-scaler-vllm 1.5, utilisation 0.75, 16 at once | 3 | 0 | R3 |
| vLLM v0.33.0, utilisation 0.80, 16 at once | 5 | 0 | R4 (3), R5 (2) |

Fisher's exact test: v0.26.0 5 of 5 against llm-scaler 0 of 3, p ≈ 0.018 (R3); v0.26.0 7 of 8 against v0.33.0 0 of 5, p ≈ 0.005 (R5). Rounds R6 to R15 also ran on v0.33.0; R7's duo-b records 0 watchdog restarts and R11's Rush runs record no bad replies, but a combined count over those rounds' v0.33.0 films has not been tallied. **Tag:** every film job of rows 0–13 ran on v0.33.0 (44 in rows 0–12, 676 in row 13), with 0 canary rejections and 0 server recoveries.

---

### Smoke: first end-to-end run (6 Nov)

The first GapCaster run on Intel hardware, with the same clip and settings as the Stage I laptop run so the two can be compared.

- **Server:** `Qwen/Qwen3.8-27B-FP8` on vLLM 0.26.0 (`vllm/vllm-openai-xpu:v0.26.0`), `--tensor-parallel-size 2 --gpu-memory-util 0.80 --max-model-len 8192 --block-size 64 --enforce-eager --limit-mm-per-prompt.image 2`. Ready to serve after 152 s. After loading, the two cards held 25.4 and 25.1 GB as recorded in the smoke notes (about 78%).
- **Speech:** OpenVINO GenAI Whisper large-v3-turbo INT8 on the B70. **Voice:** PyTorch Kokoro-82M on the XPU.
- **Run:** clip 0–140 s, `--inject 20 --concurrency 8`. Code: the Stage I code (commit 9f0dd71), unchanged.

| Smoke | Stage I laptop (M5 Max, MLX 8-bit) | **B70, two cards, TP=2, FP8** |
|---|---|---|
| Exit code | — | 0 |
| Shots · dialogue spans · usable silence | 25 · 9 · 92.3 s | 25 · 8 · 91.6 s |
| Lines placed/fitting | 17/17 | 16/16 (15 on the first try, 1 rescued by speeding up, 0 rewrites; 2 drafts dropped as repeats) |
| Over detected dialogue | 0.0 s | 0.0 s |
| Over the official subtitles | 0.4 s | 0.4 s |
| Injected errors, easy | 17/17 | 16/16 |
| Injected errors, hard | 15/17 | 15/16 (noun 4/4, verb 2/3, character 1/1, neighbouring line 8/8) |
| Untouched lines flagged by the verifier | 1/17 (a real error) | 0/16 |
| Processing time (injected-error test excluded) | 291.4 s | 175.1 s |
| **Seconds per content minute** | **124.9** | **75.0** (two cards) |
| Reading shots (25 model calls) | 207.9 s | 61.7 s (8 requests at once) |
| Write + fit + verify | 36.1 s | 50.1 s |
| Verify | 27.1 s | 5.5 s |
| Mix | — | 4.7 s |
| Injected-error test | 71.9 s | 16.0 s |
| prepare / shots / dialogue map / load models | 2.5 / 2.1 / 6.1 / 8.3 s | 9.4 / 12.6 / 10.9 / 20.2 s (all on the CPU, slower than the laptop) |
| Model calls (prompt / generated tokens) | 61 (28,264 / 3,534) | 59 (27,979 / 3,400) |

GapCaster ran end to end on Intel hardware with quality on par with the laptop. The 75.0 s is a two-card number and is never used as a one-card result. The next bottlenecks were the one-line-at-a-time writing loop and about 53 s of CPU preprocessing.

### X0: checks on the smoke run and the host (by 11 Nov)

No new run; the smoke run's logs and the host were inspected.

- The smoke run's server had prefix caching off (`enable_prefix_caching=False`, hit rate 0.0%), so its 75.0 s is clean on that point.
- vLLM counts each card as 30.3 GiB.
- TP=2 FP8, per card: weights 14.43 GiB, KV cache 6.49 GiB, 18.31 concurrent requests of 8,192 tokens.
- Both cards' upstream PCIe links are Gen5 x16 (32 GT/s).

### X2: one card, INT4, clip (11 Nov 22:29–22:41)

The first run on one B70 alone. Same clip and command as the smoke test; code still 9f0dd71, unchanged.

- **Card 0 only:** vLLM and GapCaster both with `ZE_AFFINITY_MASK=0 ZE_ENABLE_PCI_ID_DEVICE_ORDER=1`; card 1 idle throughout.
- **Server:** upstream `vllm/vllm-openai-xpu:v0.26.0`, checkpoint `RedHatAI/Qwen3.8-27B-INT4` (revision e45c27e8f463), `--gpu-memory-util 0.80 --max-model-len 8192 --block-size 64 --enforce-eager --no-enable-prefix-caching --limit-mm-per-prompt '{"image":{"count":2,"width":768,"height":432}}'`, pinned with `--cpuset-cpus 0-15 --cpuset-mems 0,1` plus `CCL_WORKER_COUNT=1 CCL_WORKER_AFFINITY=15`.
- Whisper (OpenVINO INT8) and Kokoro (PyTorch XPU) on the same card.

Server after loading (X2): ready in 121 s; linear layers on `XPUwNa16LinearKernel`; weights 17.56 GiB; peak activation 1.1 GiB, non-torch memory 1.63 GiB; KV cache 3.95 GiB = 72,817 tokens = 8.89 concurrent requests of 8,192 tokens; attention block 1,600 tokens; FLASH_ATTN; card 0 at 24,948 MiB with only vLLM loaded.

| X2, clip, one card | Run 1 (8 at once) | Run 2 (8 at once) | Run 3 (16 at once) |
|---|---:|---:|---:|
| **Seconds per content minute** | **57.6** | **56.2** | **49.5** |
| Processing time | 134.3 s | 131.2 s | 115.5 s |
| Reading shots (25) | 34.86 s | 33.99 s | 25.19 s |
| Write + fit + verify | 48.73 s | 49.27 s | 42.56 s |
| Verify | 5.17 s | 5.38 s | 3.84 s |
| Mix | 4.85 s | 4.83 s | 4.83 s |
| prepare / shots / dialogue map / load models | 9.65 / 13.1 / 8.79 / 9.17 s | 8.19 / 12.74 / 8.65 / 8.12 s | 9.16 / 13.02 / 8.76 / 8.17 s |
| Lines placed/fitting | 17/17 | 17/17 | 16/16 |
| First try / speed-up / rewrite | 15 / 0 / 1 | 14 / 2 / 0 | 14 / 1 / 0 |
| Drafts dropped as repeats | 1 | 1 | 2 |
| Over detected dialogue | 0.0 s | 0.0 s | 0.0 s |
| Over the official subtitles | 0.4 s | **0.59 s** | 0.4 s |
| Injected errors, easy | 17/17 | 17/17 | 16/16 |
| Injected errors, hard | 15/17 | 15/17 | 13/16 |
| Hard by kind (noun, verb, character, neighbouring line) | 4/4, 1/3, —, 10/10 | 4/4, 1/3, 1/1, 9/9 | 2/3, 1/3, 1/1, 9/9 |
| Untouched lines flagged | 0/17 | 0/17 | 1/16 |
| **Card 0 memory peak** | not measured | **27,480 MiB** | **27,477 MiB** |
| Card 1 memory peak | 42 MiB | 44 MiB | 44 MiB |
| vLLM error lines / most requests at once | 0 / 8 | 0 / 8 | 0 / 16 (no queueing) |
| Model calls (prompt / generated tokens) | 62 (27,941 / 3,428) | 61 (28,207 / 3,446) | 60 (27,738 / 3,388) |

- The one-card promise was met on the clip on the first try: ≤ 60 s per content minute with ≤ 30 GB, speed and memory from the same runs (runs 2 and 3). Whisper, Kokoro and the runtime added about 2,530 MiB on top of vLLM (27,480 − 24,948).
- **Weak spots:** verb swaps were caught 1/3 in all three runs; run 2 overlapped the subtitles by 0.59 s, over our own 0.4 s line for the clip; run 3 flagged one untouched line. Load time fell from 20.2 s (Smoke) to about 8–9 s for reasons not investigated. One to two runs per setting.
- **Pitfalls found:** under `--cpuset-cpus`, oneCCL fails to start (`failed to start worker # 0`) unless `CCL_WORKER_COUNT=1` and `CCL_WORKER_AFFINITY` point inside the cpuset, even at TP=1. The memory field of `xpu-smi stats` is cut off; `xpu-smi dump --device N --metrics 18` works, one card per process.

### Full-1: one card, full film (11 Nov 23:00–23:09)

Same setup as X2 (card 0 only, code 9f0dd71 unchanged), but the whole film, `--inject 40`, 16 requests at once. The same server container was restarted (ready in 56 s).

| Full-1, full film | Stage I laptop (M5 Max, MLX 8-bit) | **B70, one card, INT4, 16 at once** |
|---|---|---|
| **Seconds per content minute** | 137.3 | **38.4** |
| Processing time (injected-error test excluded) | 1,679.7 s | 469.6 s |
| Shots · dialogue spans · silences · usable silence | 130 · 63 · 44 · 521.0 s | 130 · 59 · 39 · 503.1 s |
| Lines placed/fitting | 70, 70/71 | **67/67** |
| First try / speed-up / rewrite | 60 / 2 / 5 | 59 / 3 / 1 |
| Drafts dropped as repeats | 2 | 2 |
| Over detected dialogue | 0.0 s | 0.0 s |
| Over the official subtitles | 5.75 s | **2.4 s** (0.196 s per content minute) |
| Lines flagged | 12 | 3 |
| **Card 0 memory peak** (522 samples) | — (MLX 33.7 GB) | **26,930 MiB**; card 1 at 44 MiB throughout |
| Reading shots (130) | 1,333.7 s | 112.7 s |
| Write + fit + verify | 171.3 s | 180.6 s |
| Verify | 106.9 s | 15.4 s |
| prepare / shots / dialogue map / load models / mix | 17.7 / 12.0 / 24.4 / 8.1 / 5.6 s | 47.7 / 63.6 / 16.7 / 8.3 / 24.6 s |
| Model calls (prompt / generated tokens) | 296 (133,982 / 17,903) | 276 (127,925 / 16,732) |

- All 67 lines and all 130 shot descriptions were checked: none contained a run of `!`.
- The CPU stages were much slower than on the laptop: prepare, shot detection and mix took 136 s together, 29% of the time. Writing, fitting and verifying took 38%, reading shots 24%.

**The server broke during the injected-error test.** The first 39 of 80 cases were normal (easy 20/20, hard 18/19, no missing verdict). From somewhere between case 39 and case 48, the remaining 35 cases got no verdict. vLLM had started answering *every* request with a run of `!` up to `max_tokens`, with HTTP 200 and nothing in its log. Tested directly afterwards: 98 of 98 requests (single and 16 at once) came back as `!`. Only a restart fixed it. It began about 8 minutes and roughly 320 requests after the server process started; the same container's previous start had served three clip runs (about 180 requests, including 16 at once) without it. KV use was not the trigger: the draft had reached 81% while healthy. This is the failure reported upstream as [vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480). The run's full-film injected-error totals (23/40, 21/40) are invalid; only the first 39 cases count.

### Soak 1–2: synthetic load, then one real film (12 Nov 00:00–04:16)

Card 0, the same INT4 checkpoint, 30 minutes per setup, synthetic load in rotation: two-image shot reading, text-only writing, one-image verification.

| Soak 1–2 setup | Decoding | Clean replies | Single `!` replies | Requests per minute | Card 0 memory (MiB) |
|---|---|---:|---:|---:|---:|
| v0.26.0, 16 at once | greedy | 5,018 | 0 | 167 | 24,946 |
| llm-scaler 1.5 (util 0.80), 16 at once | greedy | 5,203 | 0 | 173 | 26,266 |
| v0.26.0, 8 at once | greedy | 3,998 | 0 | 133 | 24,946 |
| v0.26.0 + FP8 KV cache + TRITON_ATTN, 16 at once | greedy | 2,996 | **1** | 99 | 25,141 |
| v0.26.0, 16 at once | sampling (0.4 / 0.8) | 4,989 | **2** | 166 | 24,947 |
| v0.26.0, 16 at once, a seed per request | sampling | 4,959 | 0 | 165 | 24,950 |
| llm-scaler 1.5 (util 0.80), 16 at once | sampling | 5,172 | 0 | 172 | 26,266 |
| v0.26.0, 8 at once | sampling | 4,002 | 0 | 133 | 24,946 |

Then a real full film (v0.26.0, 16 at once, planned three times): the **whole server broke on the first one**, and the run stopped there by design. Its draft was fine (38.9 s per content minute, 67/67, no bad line), but the injected-error test lost 79 of 80 verdicts.

Two ways of failing:

1. **A single bad reply** (seen only under synthetic load): one reply turns into `!` halfway, e.g. `{"subjects": ["older!!!!…`, until `max_tokens`; the requests around it are fine and no restart is needed. All three were two-image shot-reading requests. On v0.26.0 about one in 2,500–5,000 requests (3 in about 26,000).
2. **The whole server** (seen only on real films): every later reply is `!` until a restart. Real films 2 of 2 so far (Full-1 and this one); synthetic load, 8 setups × 30 minutes (about 36,000 requests), 0. Both times it happened in the film's last minute or so: after the draft (which ends with 16 verifications at once), as the injected-error test's 16 simultaneous requests (text only, temperature 0, `max_tokens` 120) began or while they ran. For about 3 minutes before that, writing and fitting had sent requests almost one at a time (0–1 in flight in vLLM's 10-second log).

Findings:

- **Synthetic load is no substitute for real films:** it never reproduced the whole-server failure, so these rounds cannot pick a safe setup.
- The single-failure counts are too small to compare setups: seed 0 against no seed 2; llm-scaler 0 in 10,375 against v0.26.0 3 in about 26,000. Seeing 0 when about 2 are expected has a probability of about 13%.
- **FP8 KV cache dropped:** `kv_cache_dtype=fp8` took effect, but the KV pool did not grow (still 3.95 GiB, 8.89 concurrent requests), it ran about 40% slower and produced one single bad reply.
- On this real film, writing and fitting took 189 s, 35% of the time, and sent its requests almost one at a time although 16 were allowed.
- GapCaster contacted the Hugging Face Hub at run time (`You are sending unauthenticated requests to the HF Hub`). The source was Kokoro's pipeline checking for updates on load, although the model was already cached. Fixed in R6. A second run-time download, of a spaCy model, was found only in R12.

### R3: real films only, v0.26.0 against llm-scaler 1.5 (12 Nov 11:52–13:03)

Real full films only, a fresh server for every film, and a 24-token probe every 10 s to time any failure.

| R3 server | Run | Result | Seconds per content minute | Card 0 memory peak (MiB) |
|---|---|---|---:|---:|
| llm-scaler 1.5, util 0.75, 16 at once | a | clean; injected errors 40/40, 38/40, 0 missing | 36.9 | 26,778 |
| v0.26.0, 8 at once | a | **whole server broke at 196 s**, while reading shots; **0 lines for the whole film**, and GapCaster exited 0 | 62.0 (no draft) | 26,519 |
| llm-scaler 1.5 | b | clean; 40/40, 35/40, 0 missing | 38.0 | 26,768 |
| v0.26.0, 16 at once | c | **broke at 489 s**, in the injected-error test; draft 65/65 clean; 29 verdicts missing | 37.5 | 26,895 |
| llm-scaler 1.5 | c | clean; 40/40, 37/40, 0 missing | 36.4 | 26,740 |
| v0.26.0, 8 at once | b | **broke at 190 s**; **0 lines**, exit 0 | 61.1 (no draft) | 26,500 |

- **v0.26.0 broke on 5 of 5 real films** (counting Full-1 and Soak 2); **llm-scaler 1.5 on 0 of 3**. Fisher's exact test p ≈ 0.018.
- 8 requests at once was not safer: it broke earlier, while reading shots, and the Stage I code reported success for a film with no lines. That is exactly what the content canary has to stop.
- llm-scaler 1.5 at utilisation 0.75 kept within the one-card promise: 36.4–38.0 s per content minute, peak 26,740–26,778 MiB.
- Kernel versions in the images: v0.26.0 ships vllm-xpu-kernels 0.1.11.1 and llm-scaler 1.5 ships 0.1.11.2.dev0. (From the upstream issue, not our measurement: a vLLM contributor wrote in the issue that #53480 comes from a race in the GDN chunk kernel, fixed in kernels 0.1.10, and the reporter saw 0 bad replies in 318 requests on `v0.29.0`. Our v0.26.0's kernels, 0.1.11.1, are newer than 0.1.10 and it still broke, so some later change matters as well; that is an inference.)

### R4: the content canary on a breaking server, then vLLM v0.33.0 (12 Nov 13:04–13:56)

**Canary (13:04 on).** v0.26.0 at 16 requests at once, the setup that had broken on every real film, with an earlier revision of the content canary in GapCaster and of the watchdog on the host (the revision after their first review round).

- **canary-a:** the server broke 485 s into the film, during the injected-error test. The watchdog saw the first `!` probe, confirmed it with a second and restarted the container; it was healthy 61 s later. GapCaster rejected 32 bad replies, waited 60.5 s, recovered once and resent 16 requests, which came back clean; it gave up on none. **All 80 injected-error verdicts arrived** (easy 40/40, hard 36/40, 0 missing; without the canary the same setup had lost 29–79). Draft 63/63, no `!` in any line or shot fact. 37.4 s per content minute (the recovery fell in the injected-error test, outside the timed draft); card 0 peak 27,118 MiB.
- **canary-b:** broke at 488 s; restarted and healthy after 61 s; **broke again 24 s later**, just as the 16 injected-error requests were resent together; restarted again, healthy after 62 s; finished. GapCaster rejected 64 replies, recovered twice in 125.7 s, resent 32 requests that came back clean and gave up on none. Injected errors 40/40, 36/40, 0 missing; draft 67/67; 38.3 s per content minute; peak 27,112 MiB.
- **The canary and watchdog recovered all 3 whole-server failures, in 2 of 2 films** (canary-b failed twice). A freshly restarted server was broken by a burst of 16 simultaneous greedy text requests, which may be the trigger and would explain why the 16-at-once films always broke at the start of the injected-error test (inference, not verified).

**vLLM v0.33.0 (13:29–13:56).** The same canary and watchdog, `vllm/vllm-openai-xpu:v0.33.0` (vllm-xpu-kernels 0.1.15.4), utilisation 0.80, 16 at once, card 0.

| R4, v0.33.0 | Result | Seconds per content minute | Write and fit | Injected errors (easy, hard, missing) | Card 0 memory peak (MiB) |
|---|---|---:|---:|---|---:|
| v033-a | clean, 0 restarts | 34.6 | 142.4 s | 40/40, 35/40, 0 | 26,406 |
| v033-b | clean, 0 restarts | 35.5 | 153.0 s | 40/40, 36/40, 0 | 26,420 |
| v033-c | clean, 0 restarts | 35.0 | 148.1 s | 40/40, 38/40, 0 | 26,566 |

- **v0.33.0 broke on 0 of 3 real films**, with no bad reply at all (the canary never fired). v0.26.0 in the same kind of setup: 7 of 7.
- Faster and leaner than llm-scaler 1.5: 34.6–35.5 s per content minute against 36.4–38.0 (R3), peak 26,406–26,566 MiB against 26,740–26,778 MiB, ready in 65–69 s against 121 s for v0.26.0 (X2). KV pool 4.28 GiB, 9.67 concurrent requests of 8,192 tokens (v0.26.0: 3.95 GiB, 8.89). The speed ranges do not overlap, but the utilisation differs (0.80 against 0.75) and it is 3 films against 3.
- One line in v033-b contains `!!!` legitimately: a printer in the film prints "ERROR!!!" and the model read it out. Three `!` is below the canary's threshold of twelve, so it passed, as it should.
- **Decision:** the Station's server is vLLM v0.33.0, with llm-scaler 1.5 at 0.75 as the fallback.
- Stage times (mean of the three films): prepare 46 s, shots 64 s, dialogue map 16 s, load models 9 s, reading shots 108 s, **writing and fitting 148 s**, verify 13 s, mix 25 s. Writing was the largest stage, and it went almost one line at a time.

### R5: the second canary version, and two more v0.33.0 films (12 Nov 18:03–18:32)

A later revision of the canary and of the watchdog, with the fixes from a second adversarial review.

| R5 run | Server | Result | Seconds per content minute | Write and fit | Injected errors (easy, hard, missing) | Unsupported flags | First-try fit | Card 0 memory peak (MiB) |
|---|---|---|---:|---:|---|---:|---|---:|
| canary2-up | v0.26.0 | **did not break this time**, 0 restarts | 38.0 | 173.2 s | 40/40, 37/40, 0 | 4 | 59/66 | 26,937 |
| v033-d | v0.33.0 | clean | 36.5 | 166.0 s | 40/40, 35/40, 0 | 9 | 59/67 | 26,448 |
| v033-e | v0.33.0 | clean | 35.1 | 151.0 s | 40/40, 33/40, 0 | 6 | 60/67 (66 placed) | 26,326 |

- **v0.33.0: 0 of 5 real films** (34.6–36.5 s per content minute, mean 35.3; writing and fitting 152 s on average; peak 26,326–26,566 MiB). **v0.26.0: 7 of 8.** Fisher's exact test p ≈ 0.005.
- This revision only showed that it does not fire on a clean film (0 rejections); its rescue path has not been tested on the B70 (R4's rescues used the earlier revision). This watchdog revision also met no broken server. The rescue path of the current canary revision and the `--llm-restart-cmd` restart path are covered by unit tests only.

### R6: parallel writing, models from the local cache only (12 Nov 18:33–19:09)

v0.33.0, utilisation 0.80, 16 at once, card 0. GapCaster's Hugging Face endpoint pointed at an address with nothing behind it.

- **Local cache only: passed.** With the Hub unreachable, Kokoro loaded and voiced a line (0.89 s of audio) and the Whisper path worked; the 4 films below all ran with the Hub unreachable and all exited 0. This is not the network check of protocol section 3.9 on an isolated network. R12 later found that Kokoro's English phonemizer downloads a spaCy model at run time when it is missing; the app container of these rounds had already downloaded it days before, so R6 could not see that download (R12, R13).
- **Parallel writing: quality held, but only a little faster.**

| R6 run | Writing | Seconds per content minute | Write and fit | Lines (placed) | First-try fit | Unsupported flags | Repeats dropped | Over the subtitles | Injected, hard |
|---|---|---:|---:|---|---:|---:|---:|---:|---|
| par-a | parallel: 39 runs of silences, 7 rewritten with the line before them | 34.5 | 140.9 s | 67 (67) | 57 | 2 | 6 | 2.55 s | 36/40 |
| par-b | parallel: 39 runs, 4 rewritten | 33.5 | 129.4 s | 68 (68) | 60 | 2 | 5 | 2.38 s | 36/40 |
| par-c | parallel: 39 runs, 2 rewritten | 34.1 | 132.7 s | 71 (71) | 60 | 4 | 2 | 2.55 s | 35/40 |
| serial-a | same code, one silence at a time | 35.1 | 148.7 s | 66 (66) | 58 | 1 | 3 | 2.45 s | 35/40 |
| R4–R5 v0.33.0, 5 films | older code, serial | 34.6–36.5 | 142–166 s | 64–67 | 56–60 | 2–9 | 3–8 | 2.24–2.68 s | 33–38/40 |

- Writing and fitting averaged 134 s in parallel against 151 s serial (6 films): only about 11% faster; 34.0 against 35.3 s per content minute. The quality figures stayed within the serial range, with slightly more lines (67–71 against 64–67); every line fit, all 80 injected-error verdicts arrived, and narration over detected dialogue stayed at 0.0 s.
- **Why so little:** the bottleneck was the voice, not the model. Serial writing makes about 80 model calls and 74 Kokoro syntheses in about 150 s; in parallel the model calls overlapped but the time hardly changed, so most of it was the single Kokoro on the card behind a lock (estimated at about 1.5 s a line). The longest run of dependent silences is only 7 silences long.

### R7: two Stations (12 Nov from 19:10; duo-b at 20:50)

One v0.33.0 server per card (TP=1, utilisation 0.80): card 0 with cpuset 0-15 and memory nodes 0,1 on port 8000; card 1 with cpuset 86-101 and memory nodes 2,3 on port 8001. Both were ready in 66 s with a 4.28 GiB KV pool. Each GapCaster job saw only its own card (`ZE_AFFINITY_MASK=N`) and was bound with `numactl` to its own socket, minus the server's 16 cores and their SMT siblings. Code as in R6 (parallel writing, Kokoro on the card, Hub unreachable).

| R7 run | Cards | Seconds per content minute | Processing | Wall clock | Lines | Injected errors (easy, hard, missing) | Card 0 / card 1 memory peak (MiB) |
|---|---:|---:|---:|---:|---|---|---|
| s0 alone (card 0, socket 0) | 1 | 34.2 | 418.0 s | 452 s | 70/70 | 40/40, 35/40, 0 | 26,452 / 24,580 (card 1's server loaded, idle) |
| s1 alone (card 1, socket 1) | 1 | 32.9 | 402.3 s | 437 s | 67/67 | 40/40, 36/40, 0 | 24,468 / 26,398 |
| duo-a, Station 0 | 2 | 33.0 | 404.0 s | 437 s | 67/67 | 40/40, 36/40, 0 | 26,606 / 26,594 |
| duo-a, Station 1 | 2 | 32.9 | 402.2 s | 436 s | 66/66 | 40/40, 35/40, 0 | (same pair) |
| duo-b, Station 0 | 2 | 31.6 | — | 420 s | 65/65 | 40/40, 36/40, 0 | 26,448 / 26,464 |
| duo-b, Station 1 | 2 | 32.7 | — | 433 s | 68/68 | 40/40, 34/40, 0 | (same pair) |

- **Two Stations at once did not slow each other down.** On one card, Station 0 alone took 452 s of wall clock for one film. On two cards, duo-a finished two full films together in 437 s: about 2.07 times the throughput of Station 0 alone, or about 2.0 times that of Station 1 alone. duo-b, also on two cards, finished both films in 433 s with 0 watchdog restarts. On two cards, both pairs did two films in about 435 s. One Station alone takes about 445 s for one film, so that is about 2.05 times the throughput.
- On one card, reading the shots took 108 s. In the pair (two cards), each Station read its film's shots in 96–100 s, slightly faster, and the CPU stages did not slow each other.
- Pinning to the card's socket did not slow a Station: s0 pinned ran at 34.2 s per content minute, against 33.5–34.5 unpinned in R6.
- Card 1's first full film on its own: 32.9 s per content minute, peak 26,398 MiB, on par with card 0.
- `ZE_AFFINITY_MASK` holds for both OpenVINO and PyTorch inside the job.
- **Script bug:** the benchmark script waited with a bare `wait`, which also waited for the watchdogs and `xpu-smi`, so after duo-a it hung for 80 minutes (both films had finished normally). It now waits for the two job PIDs only; duo-b was run afterwards.

### TTS bench: Kokoro on the card against the Xeon (12 Nov 20:43)

Inside the GapCaster container, on socket 0's job cores; 40 lines from R6's films (3.12 s of audio on average).

| TTS bench setup | Per line | Real-time factor | Throughput |
|---|---:|---:|---:|
| XPU (card 0) | 1.29 s (1.22 s when the same lengths are repeated) | 0.41 | 0.78 lines/s |
| CPU, 8 threads | 0.34 s | 0.11 | 2.9 lines/s |
| CPU, 16 threads | 0.24 s | 0.076 | 4.2 lines/s |
| CPU, 32 threads | 0.23 s | 0.074 | 4.3 lines/s |
| CPU, 4 pipelines × 4 threads | 0.59 s | — | 6.6 lines/s |
| CPU, 8 pipelines × 2 threads | 1.13 s | — | 6.2 lines/s |
| **CPU, 4 pipelines × 8 threads** | 0.44 s | — | **8.6 lines/s** |

- **Kokoro is about 5 times slower on the card than on the CPU.** It is not recompiling for each new length (repeating the same lengths was only 5% faster); the model is simply slow on the XPU (many small kernels). Grapheme-to-phoneme conversion takes 1.6 ms.
- **Decision:** Kokoro on the Xeon, 4 pipelines sharing one copy of the weights, 8 threads each: about 11 times the throughput of the locked XPU, and the card is freed of it.

### R8: Kokoro as a CPU pool (12 Nov 20:58–21:28)

v0.33.0, card 0, 16 at once, the job on socket 0, parallel writing, `--tts-device cpu --tts-workers 4 --tts-threads 8`.

| R8 run | Seconds per content minute | Write and fit | Lines | Injected errors (easy, hard, missing) | Unsupported flags | Card 0 memory peak (MiB) |
|---|---:|---:|---|---|---:|---:|
| cpu-pool-a | **25.5** | **39.0 s** | 66/66 | 40/40, 39/40, 0 | 2 | 25,151 |
| cpu-pool-b | **25.2** | **35.7 s** | 66/66 | 40/40, 33/40, 0 | 2 | 25,010 |
| cpu-pool-c | **25.3** | **36.1 s** | 70/70 | 40/40, 37/40, 0 | 6 | 24,912 |
| cpu-1-a (one CPU pipeline, 8 threads, behind a lock) | 37.2 | 184.4 s | 68/68 | 40/40, 40/40, 0 | 5 | 25,140 |

- Writing and fitting went from 134 s (parallel, Kokoro on the card, R6) and 151 s (serial) to 36–39 s, and the film from about 35 to 25.3 s per content minute (about 28% faster). Card 0's peak fell from 26,326–26,566 MiB (the v0.33.0 runs of R4–R5) to 24,912–25,151 MiB. Quality stayed within the earlier ranges.
- **Anomaly:** one CPU pipeline behind a lock was slower than the card (184.4 s). In the benchmark the same pipeline took 0.34 s a line on the main thread; in a run it is called from many writing threads. The suspected cause is that each calling thread builds its own PyTorch (OpenMP) thread team and the teams spin against each other; not verified. The pool used here was not affected at 16 runs of silences at once. In R11, writing slowed with 32 runs at once; the pool was the suspected cause. In R14, with each pipeline on a fixed thread and writing capped at 16, the slowdown was gone, which supports the suspicion without testing it directly.
- Time per stage (mean of the cpu-pool runs): prepare 46 s, shots 58 s, dialogue map 16 s, load models 6 s, reading shots 109 s, writing 37 s, verify 14 s, mix 25 s. **The CPU stages (prepare, shots, mix) took 129 s, about 41%**, and were next in line.

### CPU profile: where the CPU stages go (12 Nov 21:30)

The B70 host idle, the GapCaster container on socket 0.

| CPU profile | Time |
|---|---:|
| PySceneDetect detection (cut clip / original file) | 17.9 / 17.5 s (130 shots both) |
| Decoding only (OpenCV grab) | 7.3 s |
| 169 keyframes, one at a time | 39.9 s (236 ms each, mostly ffmpeg start-up and seeking) |
| 169 keyframes, 16 at a time | **1.7 s** |
| Re-encoding the whole film (libx264 veryfast + AAC) | 41.5 s |
| Copying the whole film | 0.5 s |
| Extracting 16 kHz audio | 4.8 s |
| Mix: ffmpeg filter (ducking) | 9.6 s |
| Mix: AAC 192k encoding | 12.1 s (`-aac_coder fast` would save about 6 s; not used, because it changes the sound of the mix) |

The 58 s "shots" stage was 18 s of detection and 40 s of keyframes; the 46 s "prepare" stage was almost all re-encoding. Four changes followed: copy a whole H.264 file whose timestamps start at zero instead of re-encoding it (other cases are re-encoded as before; R9 copied its audio stream too, see below); grab keyframes 16 at a time; run shot detection and keyframes beside the dialogue map and model loading; run the mix beside the verifier.

### R9: faster CPU stages, and the MP3 regression (12 Nov 21:42)

| R9 run | Cards | Seconds per content minute | Wall clock | Over the subtitles | Silences |
|---|---:|---|---|---|---:|
| s0-a / s0-b / s1-a (the other card's server loaded, idle) | 1 each | 16.6 / 15.7 / 16.7 | 237 / 225 / 239 s | **6.08 / 6.25 / 5.73 s** | 43 |
| two Stations at once, s0 / s1 | 2 | 15.9 / 16.3 | both done in 234 s | 4.81 / 4.93 s | 43 |

- Speed: from 25.3 to about 16 s per content minute on one card. Two Stations at once (two cards) finished two full films in 234 s.
- **But on one card the narration over the official subtitles rose from about 2.4 s to 5.73–6.25 s**, about 0.47–0.51 s per content minute (computed here), over the ≤ 0.25 promise. In the two-Station pair it was 4.81 and 4.93 s. Every run had 43 silences instead of 39, and some films had one line that did not fit.
- **Cause** (found by re-running only the dialogue map on the B70, deterministic and repeatable): the film's soundtrack is MP3. The old prepare stage converted it to AAC, so the dialogue map had always been tuned on audio that had been through AAC once. R9 copied the audio as well, so Whisper and the VAD heard the original MP3: speech-recognition spans 73 → 68, VAD spans 59 → 57, speech 188.8 s → 178.3 s, silences 39 → 43. It was not a time shift (the spans start at the same places), and not caused by running stages side by side (the dialogue map alone gives the same result).
- **Fix:** copy only the video and always re-encode the audio to AAC 192k. Checked: the decoded 16 kHz audio of the new clip is bit-identical to R8's (same MD5), and the dialogue map is exactly the same (73 / 59 / 188.8 s / 39 silences). The cost: prepare went from about 5 s to about 29 s (AAC encoding is single-threaded), still faster than the old 46 s.
- **New risk:** the dialogue map is sensitive to how the audio is encoded; the same film in another encoding lost 10 s of speech. *Elephants Dream* and *Sintel* come in other encodings, so this has to be measured there (not measured yet).

### Review: a separate AI-assisted code review of the CPU-stage changes (12 Nov 22:00)

One AI review agent; 4 real issues, all fixed (71 unit tests).

1. **Medium:** 16 ffmpeg processes at once inherited the terminal's input, which left the terminal without echo after a run started from it (reproduced 3 of 3), and a typed "q" stopped keyframe grabbing. Every ffmpeg and ffprobe call now gets no terminal input.
2. **Medium:** copying a variable-frame-rate file (a screen recording, a slideshow) keeps its sparse frames, and PySceneDetect counts the minimum shot length in frames, so shots merged and keyframes came from the wrong shot (reproduced: 4 shots became 2; all 3 keyframes showed the last slide). The video is now copied only at a constant frame rate (average within 2% of nominal).
3. **Medium-low:** the background shot detection kept the program alive after the main thread failed (it failed at 0 s and exited 8 s later). Background stages now run on daemon threads.
4. **Low:** the copy rule was too broad: AVI (no presentation timestamps), H.264 that is not 4:2:0 (not every browser plays it), several audio streams (the copy and the re-encode could pick different ones). Now only mov, mp4 and Matroska; yuv420p or yuvj420p; exactly one video stream and at most one audio stream (cover art does not count).

The reviewer found no problem with B-frames, edit lists, rotation, MP3 in MP4 or AVFoundation output (the copy matches the re-encode), with MKV and MPEG-TS files that start after zero (they fall back to re-encoding), or with the shared-weights Kokoro pool (200 syntheses in parallel; length differences within the noise of serial repeats; no crash). *Tears of Steel* (H.264, yuv420p, 24 fps constant, mov, one video and one audio stream) still takes the copy path, so R10 is unaffected.

### R10: audio fixed (12 Nov 22:05–22:19)

The R9 code with the audio fix, before the review fixes (which do not affect this film), the fixed-thread Kokoro pool and the cap of 16 runs of silences written at once. Both model servers were up for the whole round: during s0-a and s0-b, card 1's server was loaded but got no requests.

| R10 run | Cards | Seconds per content minute | Wall clock | Lines | Injected errors (easy, hard, missing) | Over the subtitles | Card 0 / card 1 memory peak (MiB) |
|---|---:|---:|---:|---|---|---:|---|
| s0-a | 1 | **18.3** | 258 s | 68/68 | 40/40, 34/40, 0 | **2.09 s** | **24,890** / idle (server loaded) |
| s0-b | 1 | **17.8** | 252 s | 66/66 | 40/40, 39/40, 0 | **1.97 s** | **25,588** / idle (server loaded) |
| two Stations at once, s0 | 2 | 17.9 | 253 s | 65/65 | 40/40, 38/40, 0 | 2.09 s | 25,726 (card 0) |
| two Stations at once, s1 | 2 | 18.9 | 265 s | 66/66 | 40/40, 36/40, 0 | 2.43 s | 24,890 (card 1) |

- **Quality is back.** On one card the narration over the official subtitles was 2.09 and 1.97 s, 0.17 and 0.16 s per content minute (computed here), within the ≤ 0.25 promise. In the two-Station pair (two cards) it was 2.09 and 2.43 s. Every run had 39 silences, every line fit, and all 80 injected-error verdicts arrived.
- **Speed, one card:** about 18 s per content minute (35.3 in R4–R5, 25.3 in R8). **Two cards:** two full films done together in 265 s, about 24.5 content minutes in about 4.4 minutes.
- Time per stage (Station 0, average): prepare 29 s (mostly AAC encoding), dialogue map 18 s and load models 8 s (shots, 28 s, alongside), **reading shots 103 s, now the largest stage**, writing 35 s, verify 14 s (mix, 24 s, alongside).

### R11: Rush and TP=2 (13 Nov 01:16–01:55)

The same GapCaster code for every row (commit 1670b51 plus `llm.Router`), the same vLLM v0.33.0 image, Kokoro on the CPU (4 × 8), the job on socket 0. The TP=2 server used the same vLLM flags as the Station servers apart from tensor-parallel size and CPU pinning: `--tensor-parallel-size 2` with `ZE_AFFINITY_MASK=0,1`, and no cpuset or oneCCL pinning. The FP8 rows also used another checkpoint, the smoke test's.

| R11 setup | Cards | Seconds per content minute | Reading shots | Write and fit | Injected errors (easy, hard, missing) | Over the subtitles |
|---|---:|---:|---:|---:|---|---:|
| station: one Station, card 0, 16 at once (reference; card 1's server loaded, idle) | 1 | 18.4 | 107.7 s | 34.1 s | 40/40, 38/40, 0 | 1.97 s |
| **rush-a**: both servers through the Router, 32 at once | 2 | **17.0** | 57.5 s | 66.9 s | 40/40, 38/40, 0 | 2.30 s |
| **rush-b** | 2 | **15.9** | 51.7 s | 60.1 s | 40/40, 36/40, 0 | 2.10 s |
| TP=2 INT4: one server across both cards (KV pool reported as 12.89 GiB; per card or in total not recorded), 16 at once | 2 | 18.4 | 97.0 s | 42.7 s | 40/40, 33/40, 0 | 2.10 s |
| TP=2 INT4, 32 at once | 2 | 17.1 | 62.2 s | 63.4 s | 40/40, 38/40, 0 | 3.02 s |
| TP=2 INT4, two films at once (16 each) | 2 | 18.9 / 20.3 | — | — | 40/40, 38/40 / 40/40, 37/40 | — |
| TP=2 FP8 (the smoke test's checkpoint), 16 at once | 2 | 21.2 | 126.3 s | 50.8 s | 40/40, 37/40 | 2.50 s |
| TP=2 FP8, 32 at once | 2 | 21.2 | 89.4 s | 87.5 s | 40/40, 35/40 (read afterwards from the run's `script.json`) | 2.20 s |

- **One film:** Rush on two cards was only 1.08–1.16 times as fast as the one-card Station of the same session. On processing time that is 0.86–0.92 of the Station's (computed here), above the 0.85 at which the evaluation protocol (section 3.7) says Rush is not called faster. The protocol compares wall times, which this round did not. Rush was about the same as TP=2 INT4 at 32 at once (17.1).
- **A queue of films:** two Stations finished two full films in 265 s (R10); TP=2 INT4 finished two films at once in **278 s** (R11). Two Stations are ahead by about 5%; the two figures come from different sessions and builds. **TP=2 FP8 was the slowest setup.**
- Router: the two servers got 171 / 124 and 151 / 131 calls; 0 calls moved, 0 bad replies.
- **Why Rush gained so little.** The one-card Station read the shots in 107.7 s and wrote and fitted in 34.1 s. Rush on two cards halved the shot reading, to 51.7–57.5 s, but took 60.1–66.9 s to write and fit. TP=2 on two cards slowed the same way: writing and fitting took 42.7 s at 16 at once and 63.4 s at 32. Rush and TP=2 at 32 were both writing 32 runs of silences at once. Suspected, not verified: each writing thread that calls Kokoro builds its own OpenMP thread team, and with 32 of them they spin against each other (the same kind of slowdown as R8's single locked pipeline).
- **Since then:** each Kokoro pipeline is driven by one fixed thread of its own, and writing is capped at 16 runs of silences (`--write-workers`), separate from the concurrency of reading shots and verifying. Station and Rush were measured again with both changes in R14; TP=2 was not.

### R12: the wrong-socket control, and the first network check (13 Nov 01:55–02:20)

The R11 code (commit 1670b51 plus `llm.Router`), vLLM v0.33.0, 16 requests at once, Kokoro on the CPU (4 × 8). Only card 0 had a model server.

**Wrong socket.** Station 0 (card 0, its server on socket 0), with the GapCaster job pinned to the card's own socket, to the other socket, or not pinned:

| R12 job | Runs | Seconds per content minute |
|---|---:|---|
| pinned to socket 0 (the card's own) | 2 | 17.6 and 18.0 |
| pinned to socket 1 (the wrong one) | 2 | 18.1 and 18.2 |
| not pinned | 1 | 18.2 |

- The differences are within 3%, and this round cannot tell them apart from run-to-run noise. Binding the job to its card's socket is reported as "measured, difference within 3%", not as a speed-up.
- 2, 2 and 1 runs, not the 3 each the protocol asks for.

**Network check (protocol section 3.9), first try: failed.**

- The model server and the GapCaster job each ran in a container attached only to an internal Docker network, with no route out. From inside the job container, 3 of 3 test requests to outside hosts failed. GapCaster was given no flag telling it to stay off the network.
- **The film failed after 62 s with exit code 134.** Kokoro's English grapheme-to-phoneme library (misaki) found spaCy's `en_core_web_sm` missing and tried to download it from GitHub in the middle of the run.
- The app container used in the earlier rounds had downloaded that model the same way, silently, days before; the image itself never contained it. So R6, which only made the Hugging Face Hub unreachable, could not catch it.
- Fixes: `gapcaster prepare` fetches every model and data file once, including that spaCy model; a run now checks for the spaCy model before it loads Kokoro and stops with a clear message if it is missing; and a new app image adds the spaCy model and the Traditional Chinese phonemizer packages, with pinned versions.

### R13: the network check with the prepared image (13 Nov 02:21–02:27)

- The new app image was built, and the same packages were installed in the app container that the other rounds use.
- **Network check: passed.** The model server and the job sat only on the internal network, GapCaster had no flag telling it to stay off the network, and 3 of 3 outside requests from the job container failed. The full film finished with exit code 0: 18.3 s per content minute, 68 of 68 lines placed, injected errors 40/40 and 36/40 with 0 missing, 1.97 s over the subtitles. Only card 0 had a model server.
- The job ran the R12 code from an image that already held the files; the `gapcaster prepare` command itself was not part of this check.
- **Not done yet:** the packet capture of the evaluation protocol (section 3.9). Until it is done, the claim that no packet left for a non-local destination is not made. (Done in R16 and R17: R16's capture caught OpenVINO's usage telemetry; R17, with it declined, observed none.)

### R14: fixed-thread voice pool, writing cap, model-only baseline, Rush and the queue (13 Nov 02:28–02:57)

The R14 build: each Kokoro pipeline driven by one fixed thread; writing capped at 16 runs of silences (`--write-workers`); the Router; `gapcaster queue`; `--fit off`; the attribute set; the certificate. vLLM v0.33.0 on each card. Both model servers were up for the whole round, so the one-card rows had card 1's server loaded but idle.

| R14 run | Cards | Seconds per content minute | Reading shots | Writing | Injected: easy, hard, attribute | Lines over their silence | Over the subtitles |
|---|---:|---:|---:|---:|---|---|---:|
| station: 16 requests at once | 1 | 18.5 | 107.9 s | 37.2 s | 40/40, 38/40, 12/13 | 0 | 2.45 s |
| station: shot facts and verifier 32 at once, writing 16 | 1 | 17.8 | 93.1 s | 41.9 s | 40/40, 39/40, 12/14 | 0 | 1.99 s |
| **model-only baseline** (`--fit off`), 16 at once | 1 | 20.8 | 99.4 s | 76.0 s | 40/40, 34/40, 13/13 | **6, 1.45 s in all** | **3.18 s** |
| **rush-a**: both servers, 32 at once, writing 16 | 2 | **13.1** | 56.5 s | 24.1 s | 40/40, 36/40, 13/14 | 0 | 2.30 s |
| **rush-b** | 2 | **13.6** | 51.7 s | 33.6 s | 40/40, 37/40, 12/13 | 0 | 1.78 s |

- **Rush, after the fix.** With the fixed-thread voice pool and the cap of 16, Rush's writing fell from 60.1–66.9 s (R11) to 24.1–33.6 s, and Rush on two cards ran at 13.1 and 13.6 s per content minute. The round notes put that at 1.36–1.41 times one Station at 16 requests at once; against one Station at 32 requests at once it is 1.31–1.36 times (computed here). Those two Station runs, on one card, took 18.5 and 17.8 s per content minute (table above). This supports the suspected cause of R8 and R11 (each calling thread building its own CPU thread team), without testing it directly.
- On one card, the Station at 16 requests at once barely changed: its writing took 37.2 s (34.1 s in R11).
- **Model-only baseline, one run on one card.** The model's first line for each silence is placed as written: 6 lines overran their silences, by 1.45 s in all; the narration overlapped detected dialogue by 0.23 s (read from its `script.json` after the round) and the subtitles by 3.18 s, over the 3.06 s promise. The two GapCaster Station runs of the same round, also on one card, had 0 lines over, 0.0 s over detected dialogue, and 2.45 and 1.99 s over the subtitles. The clear difference is the overruns and the overlap with detected dialogue. On the subtitles, the single baseline run (3.18 s) lies inside GapCaster's own range in the six one-card runs of R15 (1.67–3.48 s), so GapCaster is not claimed to do better there. The baseline always writes serially (evaluation protocol, section 6); its writing took 76.0 s.
- **Attribute set:** 12–13 caught of 13–14 planted per film. The side kind (left and right) was planted 0 times in this round.
- Card memory peaks are not in the R14 notes.

**Queue with a model server stopped mid-queue** (two cards). `gapcaster queue` with 4 full films on two Stations, route `pin`, 16 requests at once each, no injected-error test.

- 120 s in, card 1's model server was stopped with `docker stop`. Card 1's watchdog saw the stopped container and started it again 50 s later, and the server came back healthy.
- **All 4 films finished, 0 failed**, in 488 s of wall clock: 2,936.8 content seconds, **6.02 content minutes per wall-clock minute**, including the interruption.
- The film on card 1 (f2): 17 calls moved to card 0's server, card 1's server was benched twice, and the film's calls were split 229 and 63 between the two servers. It ran at 21.1 s per content minute, against 17.6–20.3 for the other three. The other films moved 0 calls.
- In the protocol's words: one station taken offline mid-queue; work moved to the other; 0 jobs failed.

### R15: one card isolated, end to end, Traditional Chinese drafts and Bilingual (13 Nov 03:24–04:07)

The R15 build: the code after the second review round (Traditional Chinese mode, the describer page, the Router, the queue, the fixed-thread voice pool). R15's build was not a commit. Its code equals commit 29030f3 apart from comments and one later fix in `media.py` (the video copy selects streams by their absolute index, which picks the same streams for Tears of Steel); it is not tagged.

**A. One card, isolated.** Only card 0's model server ran; card 1 had no server and stayed at 44 MiB throughout. 32 requests at once for shot facts and verification, writing capped at 16, Kokoro on the CPU (4 × 8), `--inject 40`. The same build, three runs with parallel writing and three with `--serial-write`:

| R15 run | Writing | Seconds per content minute | Lines | Injected: easy, hard, attribute | Over the subtitles |
|---|---|---:|---:|---|---:|
| one-par-a | parallel | 17.7 | 66 | 40/40, 37/40, 12/13 | 2.03 s |
| one-par-b | parallel | 16.9 | 66 | 40/40, 39/40, 14/15 | **3.48 s** |
| one-par-c | parallel | 17.8 | 66 | 40/40, 35/40, 14/14 | 1.67 s |
| one-ser-a | serial | 20.6 | 66 | 40/40, 35/40, 17/17 | **3.23 s** |
| one-ser-b | serial | 20.5 | 63 | 40/40, 34/40, 12/13 | **3.12 s** |
| one-ser-c | serial | 20.9 | 68 | 40/40, 35/40, 17/18 | 1.97 s |

- Card 0 peaked at 24,890, 25,644 and 25,644 MiB in the three parallel runs and at 25,644 MiB over all six (the promise is 28,610 MiB; our own line is 28,300 MiB), from the round's once-a-second memory log, cut afterwards at each job log's creation and last-write times (read afterwards; the round notes give only the 25,644 MiB peak over all six). The round's highest card-0 sample, 25,732 MiB at 20:03:29 UTC (12 Nov), came later, during the Bilingual queue on two cards. Every placed line fit its silence, and no line overran.
- **Parallel writing stays the default, with every condition of section 7.3 of the protocol met.** Same build, three runs each: parallel median 17.7 s per content minute, serial median 20.6 s. The conditions, from the round notes and the six runs' `script.json` (read after the round):
  - every placed line fit, and the overlap with detected dialogue was 0.0 s in all six runs;
  - repeats dropped: 3, 4 and 3 with parallel writing against 4, 4 and 3 with serial writing (median 3 against 4; the limit is the serial count + 1);
  - lines placed: 66, 66 and 66 against 66, 63 and 68;
  - catch rates: easy 40/40 in all six; hard 35–39/40 against 34–35/40 and attribute 12/13–14/14 against 12/13–17/18, so no parallel run was below the serial spread.
- Section 7.3 asked for catch rates "within" the serial spread when this round ran. Two parallel runs (37/40 and 39/40 on the hard set) were above it, so the condition was reworded to "not below" before the protocol was first pushed.
- **The subtitle promise was not met in 3 of the 6 runs:** 3.48, 3.23 and 3.12 s, against at most 3.06 s. The range is 1.67–3.48 s, 0.14–0.28 s per content minute (computed here); the median is 2.03 s with parallel writing and 3.12 s with serial writing. Writing is sampled (temperature 0.4), so the lines change from run to run. The range is reported as measured, and nothing is tuned on this film to bring it down, because that would be in-sample tuning.

**B. End to end from a cold server** (one card). From starting card 0's model server to the finished film: **287 s** (server 65 s, film 218.5 s, and about 3.5 s outside both: starting the server container, the health-check poll, starting the job and writing its outputs; card 0 peaked at 24,890 MiB over that whole window), about 23.4 s per content minute. One run, no server on card 1, 32 requests at once, no injected-error test.

**C. Trial drafts** (two cards at once: Traditional Chinese on card 0, English on card 1, 16 requests at once each).

- Clip A (*Tears of Steel* 0–82.08 s, English dialogue): Traditional Chinese, 8 of 8 lines placed, all fitting, 1 flagged by the verifier. English, 9 of 9.
- *Spring*, the whole film (464 s, the Wikimedia Commons copy): Traditional Chinese, 63 of 63 lines placed. English, 75 of 76.
- **Spring has no dialogue, yet the dialogue map found 35.1 s of "speech"**: the VAD and speech recognition mistook sounds for speech. It left 20 silences. Later, clip B for the listener trials was chosen as Spring 189.17–272.29 s, which contains 5.5 s of this misdetected "speech" in R15's whole-film map; processed alone (the trial draft, R16), the map finds 7.3 s, all from speech recognition.
- The notes do not record the style-gate and Simplified-character checks of section 2.9 of the protocol for these drafts.

**D. Bilingual** (two cards). `gapcaster enqueue --bilingual` and `gapcaster queue` on two Stations: English on card 0; Traditional Chinese on card 1, which reused the English job's `facts.json` after waiting 158 s for it. **Both were done in 245 s**, 0 failed.

- **R ≈ 1.29.** The round notes divide 245 s by about 190 s for an English-only Rush (187 and 192 s in R14). That is above 1.15, so "about the time of one language" is not claimed; R is given as measured.
- R is exploratory. Its denominator comes from R14, a different build, and those Rush wall clocks include the injected-error test, which the Bilingual jobs did not run. Both break the protocol's rule of the same code and flags; the second alone means a like-for-like R would be larger.
- Against one Station: one Station did the English film alone in about 218 s (B above, one card, 32 requests at once). The round notes put the Bilingual job at about 1.12 times that, for two languages.


### R16: energy, the network check with packet capture, a like-for-like Bilingual R, and the trial drafts (13 Nov 10:59–11:56)

The first round on a commit: 29030f3, run in fresh `gapcaster-app:2` containers (one per job, the image the tag will use), with `GAPCASTER_COMMIT`, `GAPCASTER_IMAGE` and `GAPCASTER_CHECKPOINT` set, so every run's `certificate.json` names the code, the image and the checkpoint. The first round to use the methods of sections 3.8 and 3.9 of the evaluation protocol. No run used `--inject` except where stated. Card power, RAPL and the phases were logged for the whole round; the figures below are from `scripts/energy.py` (every run phase had full card coverage and at least 97% RAPL coverage, read afterwards from `energy.json`). R16's walls and energy phases are the harness's `docker run` times, container start and stop included, not the process times of sections 3.7 and 3.8 of the protocol.

**Station on card 0** (no server on card 1; 32 requests at once, writing capped at 16):

| R16 run | Seconds per content minute | Wall | Lines | Over the subtitles | Cards and CPU packages, Wh per content minute (net of idle) | Card 0 alone (net) |
|---|---:|---:|---:|---:|---:|---:|
| station-a | 19.6 | 243 s | 67 | 1.83 s | 2.58 (0.88) | 0.98 (0.45) |
| station-b | 18.2 | 226 s | 69 | 2.20 s | 2.41 (0.83) | 0.92 (0.43) |

- station-a overlapped a 90 s download and hash of the 1.17 GB *Sintel* file on the same host (03:15:35–03:17:09 UTC); its effect on the 19.6 s and the 2.58 Wh was not measured.

- **Slower than R15's 16.9–17.8 s**, by about 0.5–2 s per content minute. The stage times point at the fresh containers: model loading took 13.2–13.5 s (7.8 s in R14's station-c16, which ran inside one long-lived container), the dialogue map 20.9–21.9 s (17.3 s) and shot detection, which runs beside it on the CPU, 35.1–35.5 s (28.0 s); the R14 stage times are from that round's harness summary, read afterwards. A fresh container starts without the Intel GPU compiler's cache (`~/.cache/neo_compiler_cache`), so Whisper's GPU kernels are compiled again in every run, on the CPU, while shot detection runs. R13's network-check run, also in a fresh container, showed the same pattern (model loading 13.3 s, dialogue map 20.4 s, shot detection 35.6 s, from R13's harness summary, read afterwards). R17 tests keeping that cache on the host.
- Idle draw, cards and CPU packages: 228 W with no model loaded; 307 W with card 0's server loaded and idle (card 0 at 96 W against 53 W empty). DRAM (RAPL) is reported apart: 12–24 W.

**Rush and Bilingual on two cards** (same code and flags, no injected-error test):

| R16 run | Wall | Seconds per content minute | Cards and CPU packages, Wh per content minute (net of idle) |
|---|---:|---:|---:|
| rush-a | 176 s | 14.2 | 2.21 (0.76) |
| rush-b | 168 s | 13.4 | 2.12 (0.75) |
| bilingual-a (English on card 0, Traditional Chinese on card 1) | 247.7 s (queue) | — | 3.09 (1.05) per content minute of the film, for two languages |
| bilingual-b | 252.7 s (queue) | — | 3.15 (1.06) |

- **Bilingual R, like for like: 1.46** (the harness's `docker run` wall clocks of both: median 251.5 s over median 172.0 s, computed here; with the queues' own `wall_seconds`, 247.7 and 252.7 s, it is 1.45, so 1.45–1.48 depending on the clock). Above 1.15, so "about the time of one language" is not used. R15's 1.29 used a denominator from another build that included the injected-error test, as R15 itself says. The Chinese job waited 160 and 166 s for the English job's `facts.json` before it started writing, so a Bilingual job takes about one English Station film plus Chinese writing and mixing.
- **Rush against Station, wall time, same code and flags: 0.73** (median 172.0 s over 234.5 s, computed here), inside the protocol's 0.67–0.85 band: Rush is reported at its measured ratio, not as a lead mode. Both sides ran without a warm compiler cache.
- Idle draw with both servers loaded: 361 W (cards and CPU packages).
- In the Chinese Bilingual jobs, 57 of 58 lines were placed, and every placed line fit.

**Trial drafts** (Station on card 0, 16 requests at once, Traditional Chinese, default voice zf_001): the raw drafts of the human trials (evaluation protocol, section 8.2).

- Clip A (*Tears of Steel* 0–82.08 s): 7 of 7 lines placed and fitting; 1 flagged by the verifier; 0.35 s over the official subtitles, 0.0 s over detected dialogue.
- Clip B (*Spring* 189.17–272.29 s): 13 of 13 placed and fitting; 2 flagged; the dialogue map found 7.3 s of "speech", all from speech recognition, in a film with no dialogue.
- Both drafts contain no character that only Simplified script writes (`zh.simplified_only`, checked afterwards). The style gate rewrote 2 lines in clip A.

**Network check with packet capture** (one full film; the model server and the GapCaster job on an internal Docker network; captures on the bridge and inside each container's network namespace):

- The film finished with exit code 0 at 18.5 s per content minute. The probe container's three outside requests all failed.
- **0 packets to non-local destinations** in all three captures (4,475 packets on the bridge, 4,537 in the server's namespace, 5,643 in the job's).
- **But the job container made 8 external DNS queries: `www.google-analytics.com`** (4 for an IPv4 address and 4 for IPv6), beside 574 queries for the server's container name. No packet to a non-local destination was captured (DNS forwarded by Docker's daemon from the host's namespace would not appear in these captures), but on a networked machine the lookups would have gone out.
- **Cause, traced afterwards in a container with no network:** `import openvino` imports `openvino.tools.ovc`, which creates an `openvino_telemetry` client with the opt-in dialog off; with no consent file in a fresh container, OpenVINO counts that as consent and sends an "import" event to Google Analytics 4. GapCaster imports OpenVINO for Whisper.
- **Fix, in commit 40d9796:** before anything imports OpenVINO, GapCaster declines its usage telemetry the way OpenVINO documents (`opt_in_out --opt_out` writes `0` to `~/intel/openvino_telemetry`), says so once, and keeps a user's explicit opt-in; it also sets `HF_HUB_DISABLE_TELEMETRY=1` and `DO_NOT_TRACK=1` unless they are set. With the fix, the same import made no lookup at all. So the claim of section 3.9 of the protocol is **not** made from this round; R17 repeats the capture.


### R17: the network check again, with the telemetry fix; the GPU compiler cache (13 Nov 12:06–12:24)

Commit 40d9796 (R16's commit plus `gapcaster/privacy.py`, which declines OpenVINO's usage telemetry before OpenVINO is imported), fresh `gapcaster-app:2` containers, `GAPCASTER_*` set.

**Station on card 0, with the Intel GPU compiler cache kept on the host** (mounted at `~/.cache/neo_compiler_cache` in each fresh container; no server on card 1; 32 requests at once, writing capped at 16):

| R17 run | Cache | Seconds per content minute | Wall | Lines | Over the subtitles | Dialogue map / shot detection / model loading | Cards and CPU packages, Wh per content minute | Card 0 alone |
|---|---|---:|---:|---:|---:|---|---:|---:|
| station-cold | empty (4 KB before) | 18.3 | 228 s | 68 | 2.02 s | 20.2 / 35.0 / 13.0 s | 2.41 | 0.91 |
| station-warm-a | kept (4.7 MB) | 18.2 | 225 s | 67 | 3.02 s | 18.9 / 32.7 / 13.1 s | 2.43 | 0.94 |
| station-warm-b, `--inject 40` | kept | 17.6 | 253 s | 69 | 2.02 s | 17.9 / 32.4 / 13.4 s | 2.72 (test included) | 1.05 |

- Keeping the cache shortened the dialogue map and shot detection by about 2 s each. Model loading stayed at about 13 s, against 7.8 s in R14's long-lived container; that difference is not explained yet. Net energy is not given: this round had no idle phase.
- station-warm-b's injected-error test (read afterwards from that run's `script.json`): easy 40/40, hard 37/40, attribute 15/17; 4 clean lines flagged; 0 verdicts missing. It meets the rule of section 4 of the protocol in both sets (chosen before this round) and the earlier threshold in neither. Every placed line fit in all three runs.

**Network check with packet capture**, as in R16 (internal Docker network; captures on the bridge and inside both containers' network namespaces; the job container sets no flag telling it to stay off the network):

- The film finished with exit code 0 at 18.6 s per content minute; the probe container's three outside requests failed.
- **0 packets to non-local destinations** (bridge 4,689 packets, server namespace 4,752, job namespace 5,907) **and 0 external DNS queries**: the only names asked for were the server's container name (304 queries for an IPv4 address (A) and 304 for an IPv6 address (AAAA)). No packet failed to decode. With the fix, the `www.google-analytics.com` lookups of R16 are gone.
- One exploratory film; the claim of section 3.9 of the evaluation protocol is made for this run only, and the tag repeats the check (row 12).


### R18: rehearsal of the tag harness (22 Nov 18:00–20:13)

`scripts/tag-runs.sh` with `REHEARSAL=1` on commit bc33d33 (a fresh clone of the pushed `stage2` branch on the B70): every row of the tag table except rows 5 and 6 (*Elephants Dream* and *Sintel*), which rehearsal mode refuses. Rehearsal settings differ from the tag's: idle periods of 120 s instead of 600 s, and row 13 shortened to 9 minutes. Fresh `gapcaster-app:2` containers, the GPU compiler cache kept on the host. A rehearsal, exploratory: on a commit, not the tag, and not pooled with it. Values read afterwards from each run's `script.json`, `tag-memory.json` and the harness's records.

- **The harness:** 29 attempts, all exit 0, all counted. Every Station run passed the device check (one XPU in PyTorch, one GPU in OpenVINO; card 1 at 44 MiB); prefix-cache hits 0 before and after every run; no host account name, path or address in any record or log.
- **Row 0, end to end:** 306.9 s from the model server's start (empty compiler cache) to the job's exit; the film itself 18.8 s per content minute.
- **Row 3, the headline Station row, 5 runs:** 17.6, 18.9, 18.0, 17.8 and 18.0 s per content minute (median 18.0); card 0 peaked at 25,655–25,661 MiB; over the official subtitles 2.33, 2.55, 1.97, 1.97 and 2.02 s, all within the 3.06 s promise; injected errors: easy 40/40 in all five, hard 35, 35, 34, 37 and 35 of 40 (176 of 200 as a set, against at least 174), attribute 14/14, 13/13, 15/16, 16/16 and 15/16; 3–4 clean lines flagged per run. Cards and CPU packages: 2.70–2.86 Wh per content minute, the injected-error test included.
- **Row 2, the excerpt, 3 runs:** over the official subtitles 0.40, 0.40 and 0.59 s, so the excerpt gate (at most 0.4 s) was met in 2 of 3; hard 14/16, 14/16 and 16/17; 1, 0 and 0 clean lines flagged.
- **Row 4, the model-only baseline:** 3 lines over their silences on the excerpt, 4 on the full film (2.87 s over the subtitles).
- **Row 8, Rush:** 15.0, 15.0 and 14.1 s per content minute in the three runs with the injected-error test (speed never counts the test's own time); 13.8, 13.3 and 13.9 in the three without it (wall 172.5, 165.4 and 173.5 s). In the runs with the test (read afterwards from `script.json`): easy 40/40 in all three; hard 34, 36 and 36 of 40; attribute 15/16, 17/17 and 14/15; 4, 1 and 3 clean lines flagged.
- **Row 9, Bilingual:** 248.3, 249.4 and 265.3 s; against row 8's runs without the test, **R = 1.45** (medians, computed here), the same as R16. The Chinese jobs placed 58 of 58, 54 of 57 and 53 of 55 lines.
- **Row 10, queue of 4 films, 3 runs:** 456.6, 453.9 and 498.4 s; 4 of 4 done and 0 failed in each. In the third, card 1's server was stopped 120 s in and its watchdog had it healthy again 51 s later. Card peaks at most 25,730 and 26,094 MiB. 1.57–1.68 Wh per content minute, the most efficient mode measured.
- **Row 11, TP=2, with the fixed-thread voice pool and the writing cap:** 15.3, 15.5 and 15.3 s per content minute in runs with the injected-error test, not faster than row 8's Rush runs with the test; card 0 peaked at 26,907 MiB. Verifier (read afterwards from `script.json`): easy 40/40 in all three; hard 35, 35 and 33 of 40; attribute 16/17, 12/13 and 11/12; 2, 2 and 4 clean lines flagged.
- **Row 12, the network check with packet capture:** 0 packets to non-local destinations in all three captures; the only DNS queries were for the server's container name. This repeats R17's result on the pushed commit.

### R19: input formats of Elephants Dream and Sintel, on the development excerpt (22 Nov 20:17–20:25)

Elephants Dream is a DivX AVI and Sintel an MKV, formats GapCaster had not processed. Neither film's file was touched: the Tears of Steel excerpt (0–140 s) was converted with ffmpeg into MPEG-4 Part 2 (DivX/Xvid tags, 1024×576) in AVI with MP3 and with AC-3 audio, H.264 in MKV with AC-3, and H.264 in MP4 with AAC, and each was run once on a Station (commit bc33d33, `--inject 20`).

- All four finished with exit code 0, every line placed and fitting, and 0.0 s over detected dialogue; over the official subtitles 0.55, 0.47, 0.30 and 0.59 s.
- The AVI inputs are always re-encoded, which made the prepare stage about 9.2 s against 5.9 s for MP4.
- With MP3 audio the dialogue map found 42.9 s of speech against 45.3–46.2 s for the others: the known sensitivity to audio encoding (R9).

---

### R20: the preferred single-card evidence, tried before the tag (24 Nov 11:46–15:33)

Evaluation protocol section 3.6 prefers, as evidence that a Station used one card, containers that can see only card 0's device nodes (`--device`, without `--privileged`), and says it "is tried once before the tag". This round tried it; it took two rehearsals, because the first stopped on a missing capability unrelated to which devices were visible (below), and that departure from "once" is stated here and in the dated amendment pushed with the tag. Exploratory: on commits, not the tag. Values read afterwards from each run's `tag-device-check.json`, `tag-memory.json`, `script.json`, the round's `energy.txt` and its records.

- **The host's cards.** Card 0 (xpu-smi device 0, PCI 0000:17:00.0, NUMA node 0) is `/dev/dri/card1` with `/dev/dri/renderD128`. Card 1 (PCI 0000:ba:00.0) is `card2` with `renderD129`. `card0` is the host's own display adapter, with no render node.
- **Probe (11:46–11:50).** A container given only card 0's two nodes, without `--privileged`, saw one XPU in PyTorch and one GPU in OpenVINO, with and without `/dev/dri/by-path` mounted. Card 0's model server started the same way (vLLM v0.33.0, the tag's flags), was healthy after 71 s (72 s without `/dev/dri/by-path`) and answered a request. Its KV-cache size was 79,189 tokens, the same as card 0's server in R18 (read afterwards from R18's server logs).
- **First rehearsal, commit 269516f (rows 0–3, 7, 8 and 12; idle periods 120 s).**
  - Every Station job exited with code 1 as soon as `numactl` ran, before GapCaster started (wall 1.1 s in rows 0, 2 and 3; 6.3 s in row 12, whose attempt includes the job container's 5 s wait), and the harness counted each one as a failed run. `numactl --membind` printed "setting membind: Operation not permitted": without `--privileged`, Docker's default seccomp profile refuses the memory-policy calls unless the container has `CAP_SYS_NICE`.
  - The device checks of those runs passed.
  - Row 8 (Rush, with privileged job containers) ran against card 0's server started without `--privileged`. 6 of 6 ended with exit 0, with walls of 196.5–199.1 s with the injected-error test and 164.7–170.0 s without it (R18: 165.4–173.5 s without). Their verifier results are not reported here.
- **The pass criterion.** The project plan of 23 November (the author's working plan, not published; its date is the author's) said to try the device-node setup once on the morning of 24 November and to switch only if a `REHEARSAL=1` run of rows 0–3 and 12 all passed before 20:00, otherwise to keep `--privileged` with the three checks. After the first rehearsal failed, the fix and a second rehearsal were made, and "all pass" was written out at 12:43, while the second rehearsal was in row 3. By then the harness lines of rows 0 and 2 and of row 3's first two runs (exit code, whether counted, wall time) had been seen, all exit 0 and counted; no device check, card 1 memory, subtitle, verifier, energy or capture result of that rehearsal had been read. The conditions: every attempt of rows 0, 2, 3 and 12 ends with exit 0 and is counted; every Station run's device check shows one XPU, one OpenVINO GPU and only card 0's two nodes; card 1 stays at its idle memory level through every Station run; row 12's capture shows no packet to a non-local destination and no external DNS query.
- **Second rehearsal, commit 5275240 (`--cap-add SYS_NICE` for Station job containers; rows 0–3 and 12): all four conditions held.**
  - Exit codes: 10 of 10 attempts ended with exit 0 and were counted.
  - Device checks: every Station run saw one XPU, one OpenVINO GPU and only `card1` and `renderD128`.
  - Card 1: 44.1 MiB throughout every Station run.
  - Row 12: 0 packets to non-local destinations; the only DNS queries were for the server's container name.
- **Section 4's values beside R18's (same code, image, checkpoint and flags; only the containers' devices and capabilities differ, and for row 0 the state of the GPU compiler cache).** These are reported, and they did not decide the choice of evidence. The frame check is not run in rehearsals and is not checked here.
  - Every run of rows 0, 2, 3 and 12: every placed line fit (overflow 0), 0.0 s over detected dialogue, every shot's facts parsed (25 of 25 on the excerpt, 130 of 130 on the full film), and the content canary saw 0 degenerate replies and 0 server recoveries.
  - Row 3, full film: 17.8, 17.3, 17.8, 18.8 and 18.0 s per content minute, median 17.8 (R18: median 18.0).
  - Card 0 peaked at 25,720.6 MiB in every run (R18: 25,655–25,661), below the internal line of 28,300.
  - Over the official subtitles: 1.92, 2.01, 1.97, 2.23 and 1.83 s, all within the 3.06 s promise.
  - Injected errors: easy 40/40 in all five; hard 35, 36, 35, 37 and 37 of 40 (180 of 200 as a set, against at least 174); attribute 15/16, 14/14, 17/19, 13/14 and 17/18.
  - Clean lines flagged: 4, 2, 1, 6 and 2 per run (R18: 3–4); on full films this count is reported, not gated (section 4).
  - Cards and CPU packages: 2.66–2.85 Wh per content minute, the injected-error test included (R18: 2.70–2.86).
  - Row 2, the excerpt: over the official subtitles 0.40, 0.40 and 0.59 s, so the excerpt gate (at most 0.4 s) was met in 2 of 3, as in R18; easy 15/15, 16/16 and 17/17; hard 14/15, 15/16 and 16/17; attribute 6/6, 5/5 and 4/5; 0, 0 and 1 clean lines flagged, within the excerpt's false-alarm gate (at most 1) in 3 of 3.
  - Row 0, end to end: 301.5 s from the model server's start to the job's exit, with 4.7 MB in the GPU compiler cache kept on the host from earlier runs (R18: 306.9 s with 4 KB, an empty cache; not like for like).
- **Decision.** The tag runs use the preferred evidence (recorded in the dated amendment pushed with the tag).
- **Safeguards, commit bb5cd0b** (three, added after an independent review of the change and committed while the second rehearsal was still running; neither rehearsed commit had them; the tag's `scripts/tag-runs.sh` is the same as bb5cd0b's apart from comments): checked on the host on the same day. With a process already answering on port 8000, `tag-runs.sh` refused to start card 0's server and stopped. With a demo container present, it refused to start. A short round on bb5cd0b (rows 1, 2 and 7; idle periods 60 s) ran 3 of 3 excerpt runs with exit 0 (walls 92.2, 82.2 and 85.5 s). Card 0's server was reused in row 7 without a restart. The new per-run record showed it with `privileged=false`, the devices `/dev/dri/card1` and `/dev/dri/renderD128`, and only `card1` and `renderD128` visible inside it. Not exercised: the refusal of a live demo watchdog (the demo container was refused first) and the restart of a card 0 server that lacks the setup.
- **The filming script, commit e199702.**
  - A film given as a link was refused before any server started.
  - A Station demo on the first 30 s of Tears of Steel finished with exit 0: 3 lines placed, all fitting, with every console line saved with its time.
  - A Studio demo of Spring twice, with card 1's server stopped 60 s in, finished with exit 0. Card 1's watchdog started the server again 34 s later; 2 of 2 films were done and 0 failed.
  - `scripts/demo.sh stop` left no demo container and no watchdog running.
  - An earlier attempt on bb5cd0b had failed only because the test placed the film in MEDIA_DIR as a link that the container could not follow; e199702 refuses such links.
- **The filming script again, commit 7956a96** (after a second independent review).
  - The Station demo on the first 30 s of Tears of Steel finished with exit 0, as before.
  - A left-over `gc-demo-job` container made the next take refuse to start, and `scripts/demo.sh stop` removed it.
  - A Studio demo of one Spring film ran it as Rush on both cards and finished with exit 0 (1 of 1 done, 0 failed).
  - Afterwards `stop` left no demo container and no watchdog running.

---

### Verifier results per run, read afterwards from `script.json`

These values were read on 13 November from each full-film run's `script.json` on the B70 (`metrics.injected_error_test`), not from the round notes; the notes of R9 and R12 do not record the hard set, and no round note records the false alarms. Every run is Tears of Steel, full film, `--inject 40`. "False alarms" is `false_alarms_on_clean_lines`: pool lines the verifier flagged before any corruption, which includes real errors in the draft (eval-protocol section 5.5). Unmarked rows ran the INT4 checkpoint on the vLLM v0.33.0 image; these 52 runs are the population that eval-protocol sections 4 and 10 count. The two R11 FP8 rows and the three R4–R5 rows on the older v0.26 image are listed but not counted.

| Round | Run | Easy | Hard | False alarms | Note |
|---|---|---|---|---|---|
| R4 | canary-up-c16-a | 40/40 | 36/40 | 3 | v0.26 |
| R4 | canary-up-c16-b | 40/40 | 36/40 | 1 | v0.26 |
| R4 | v033-c16-a | 40/40 | 35/40 | 1 |  |
| R4 | v033-c16-b | 40/40 | 36/40 | 4 |  |
| R4 | v033-c16-c | 40/40 | 38/40 | 3 |  |
| R5 | canary2-up-c16 | 40/40 | 37/40 | 3 | v0.26 |
| R5 | v033-c16-d | 40/40 | 35/40 | 7 |  |
| R5 | v033-c16-e | 40/40 | 33/40 | 2 |  |
| R6 | par-c16-a | 40/40 | 36/40 | 2 |  |
| R6 | par-c16-b | 40/40 | 36/40 | 1 |  |
| R6 | par-c16-c | 40/40 | 35/40 | 2 |  |
| R6 | serial-c16-a | 40/40 | 35/40 | 1 |  |
| R7 | duo-a-s0 | 40/40 | 36/40 | 2 |  |
| R7 | duo-a-s1 | 40/40 | 35/40 | 2 |  |
| R7 | duo-b-s0 | 40/40 | 36/40 | 3 |  |
| R7 | duo-b-s1 | 40/40 | 34/40 | 4 |  |
| R7 | s0-solo | 40/40 | 35/40 | 2 |  |
| R7 | s1-solo | 40/40 | 36/40 | 1 |  |
| R8 | cpu-1-a | 40/40 | 40/40 | 2 |  |
| R8 | cpu-pool-a | 40/40 | 39/40 | 1 |  |
| R8 | cpu-pool-b | 40/40 | 33/40 | 2 |  |
| R8 | cpu-pool-c | 40/40 | 37/40 | 3 |  |
| R9 | duo-a-s0 | 40/40 | 35/40 | 1 |  |
| R9 | duo-a-s1 | 40/40 | 35/40 | 3 |  |
| R9 | s0-solo-a | 40/40 | 34/40 | 2 |  |
| R9 | s0-solo-b | 40/40 | 35/40 | 2 |  |
| R9 | s1-solo-a | 40/40 | 33/40 | 3 |  |
| R10 | duo-a-s0 | 40/40 | 38/40 | 6 |  |
| R10 | duo-a-s1 | 40/40 | 36/40 | 2 |  |
| R10 | s0-solo-a | 40/40 | 34/40 | 5 |  |
| R10 | s0-solo-b | 40/40 | 39/40 | 6 |  |
| R11 | rush-a | 40/40 | 38/40 | 4 |  |
| R11 | rush-b | 40/40 | 36/40 | 2 |  |
| R11 | station-ref | 40/40 | 38/40 | 5 |  |
| R11 | tp2f-c16 | 40/40 | 37/40 | 3 | FP8 |
| R11 | tp2f-c32 | 40/40 | 35/40 | 3 | FP8 |
| R11 | tp2i-c16 | 40/40 | 33/40 | 4 |  |
| R11 | tp2i-c32 | 40/40 | 38/40 | 3 |  |
| R11 | tp2i-duo-s0 | 40/40 | 38/40 | 4 |  |
| R11 | tp2i-duo-s1 | 40/40 | 37/40 | 4 |  |
| R12 | right-a | 40/40 | 36/40 | 4 |  |
| R12 | right-b | 40/40 | 36/40 | 4 |  |
| R12 | unpinned-a | 40/40 | 37/40 | 2 |  |
| R12 | wrong-a | 40/40 | 38/40 | 2 |  |
| R12 | wrong-b | 40/40 | 37/40 | 3 |  |
| R13 | network check (run name `offline`) | 40/40 | 36/40 | 3 |  |
| R14 | baseline | 40/40 | 34/40 | 4 | model-only baseline |
| R14 | rush-a | 40/40 | 36/40 | 1 |  |
| R14 | rush-b | 40/40 | 37/40 | 6 |  |
| R14 | station-c16 | 40/40 | 38/40 | 4 |  |
| R14 | station-c32w16 | 40/40 | 39/40 | 4 |  |
| R15 | one-par-a | 40/40 | 37/40 | 4 |  |
| R15 | one-par-b | 40/40 | 39/40 | 5 |  |
| R15 | one-par-c | 40/40 | 35/40 | 1 |  |
| R15 | one-ser-a | 40/40 | 35/40 | 2 |  |
| R15 | one-ser-b | 40/40 | 34/40 | 2 |  |
| R15 | one-ser-c | 40/40 | 35/40 | 3 |  |
| R17 | station-warm-b | 40/40 | 37/40 | 4 | commit 40d9796, run after the rule of section 4 was chosen; attribute 15/17; not among the 52 |

Over the 52 counted runs: hard set from 33/40 to 40/40 (5 runs at 39/40 or better); false alarms from 1 to 7 of 40.

### Negative findings in one place

- **OpenVINO's usage telemetry (R16):** the packet capture caught 8 DNS lookups of `www.google-analytics.com` from the GapCaster container: `import openvino` sends a usage event unless the user has opted out. No packet left the internal network, but on a networked machine it would have. Fixed in commit 40d9796 (R17: 0 external DNS queries). Without the capture we would have claimed "offline" while the stack was trying to phone home.
- **Fresh containers are slower than a long-lived one:** 17.6–19.6 s per content minute in R16–R17 (the 19.6 s run overlapped the download of the *Sintel* file on the same host) against 16.9–17.8 s in R15. The GPU compiler cache explains part of it; model loading (13 s against 7.8 s) is not explained yet. **Tag:** model loading took 13.3–13.4 s in row 3's fresh containers; still not explained.
- **Bilingual R is 1.46 like for like (R16; 1.45–1.48 depending on the clock),** not the 1.29 of R15, whose denominator came from another build. R18 (rehearsal) gave 1.45. **Tag:** R = 1.463 (row 9 against row 8).
- **Silent server failure (v0.26.0):** the whole server broke on 7 of 8 full films (Full-1 to R5). Twice the Stage I code finished such a film with exit code 0 and 0 lines (R3). 8 requests at once was not safer than 16 (R3).
- **Synthetic load could not reproduce it** in 8 setups × 30 minutes (Soak 1–2), so it cannot be used to choose a setup.
- **FP8 KV cache:** no larger pool, about 40% slower, one bad reply (Soak 1–2). Dropped.
- **Kokoro on the card** was about 5 times slower than on the CPU (TTS bench), which is why parallel writing alone gained only about 11% (R6).
- **One CPU Kokoro pipeline behind a lock** was slower than the card: 184.4 s of writing and fitting (R8).
- **MP3 copy regression:** copying the audio stream raised the narration over the subtitles on one card from about 2.4 s to 5.73–6.25 s, over the promise (R9). Fixed by always re-encoding the audio (R10). The dialogue map's sensitivity to audio encoding is a risk for other films.
- **Rush only 1.08–1.16 times one Station** (R11): 0.86–0.92 of its processing time, above the 0.85 at which the evaluation protocol (section 3.7) says Rush is not called faster. Writing slowed when 32 runs of silences were written at once. After the fixed-thread voice pool and the writing cap, Rush was 1.36–1.41 times one Station at 16 requests at once, and 1.31–1.36 times one at 32 (R14). That is 0.71–0.76 of the Station's processing time (computed here; the protocol's 0.67–0.85 band is defined on wall time, which was not compared), inside that band, so Rush is reported at its measured ratio and not as a lead mode. **Tag:** Rush's median wall is 0.760 of the Station's, test included in both (row 8 against row 3), so it is reported at that ratio.
- **TP=2 was not ahead:** TP=2 INT4 took 278 s for two films (R11); two Stations on two cards took 265 s (R10), in a different session and build; FP8 the slowest setup at 21.2 s per content minute (R11). With the R14 changes, TP=2 was still not ahead of Rush in R18 (rehearsal): 15.3–15.5 against 14.1–15.0 s per content minute, both on two cards in runs with the injected-error test. **Tag:** row 11 against row 8.
- **Subtitle promise missed in half the isolated one-card runs:** 3 of 6 runs in R15 overlapped the official subtitles by more than 3.06 s (3.48, 3.23 and 3.12 s; range 1.67–3.48 s). One of them used parallel writing, the default. **Tag:** met in 5 of 5 runs of row 3; not met on *Sintel* (row 6, one run, exploratory).
- **The model-only baseline differed clearly only in overruns and overlap with detected dialogue:** in one run on one card (R14), 6 lines over their silences (1.45 s in all) and 0.23 s over detected dialogue, against 0 lines and 0.0 s for GapCaster's two Station runs in the same round. Its 3.18 s over the subtitles lies inside GapCaster's own one-card range in R15 (1.67–3.48 s), so no advantage on subtitle overlap is claimed. **Tag:** row 4 (exploratory) shows the same pattern.
- **Bilingual R ≈ 1.29** (R15), above the 1.15 that "about the time of one language" needs, and measured against a Rush of a different build that included the injected-error test. Superseded by R16's like-for-like 1.46; **Tag:** 1.463 (row 9).
- **A run-time download found late:** Kokoro's English phonemizer downloaded a spaCy model mid-run when it was missing, and the first network-check run failed on it after 62 s (R12). Earlier rounds never saw it because the container already had the model.
- **Spring's dialogue map:** 35.1 s of "speech" found on a film with no dialogue (R15).
- **Attribute set coverage:** the side kind was planted 0 times in R14.
- **Socket binding:** no measurable effect (within 3%, R12), so no speed-up from it is claimed.
- **Benchmark script bug:** a bare `wait` hung for 80 minutes after duo-a (R7).
- **Clip weak spots:** verb swaps caught 1/3 in all three X2 runs; one X2 run overlapped the subtitles by 0.59 s against our 0.4 s clip line; one flagged an untouched line (X2).
- **Unexplained:** load time fell from 20.2 s to about 8–9 s between Smoke and X2.
- **Network at run time:** GapCaster asked the Hugging Face Hub for updates during runs (Soak 1–2); fixed and checked with the Hub unreachable (R6). R6 could not catch the spaCy download found in R12; with an image that holds every file, a full film finished on an internal network (R13). **Tag:** row 12 (one run, exploratory) observed 0 packets to non-local destinations and 0 external DNS queries.
- **Four code-review issues** in the CPU-stage changes: terminal input, variable frame rate, a background thread blocking exit, too broad a copy rule (Review). All fixed.

### Open after R20, and what the tag answered

- The *Elephants Dream* runs: **Tag:** row 5 (3 runs and the baseline). The dialogue map's sensitivity to other audio encodings is still not measured: *Elephants Dream* has no official subtitles to check it against.
- The *Sintel* run: **Tag:** row 6 (one run, exploratory).
- The 24-hour two-Station run, and its energy: **Tag:** row 13.
- Decoding on the cards' media engines: still not measured.
- The trials with describers and listeners: trial round 1 ran online 25–29 November 2026, and trial round 2 ran 2–3 December (Amendment 7). Their results: see [The human trial](#the-human-trial).
- Five-run medians for the headline rows (each setup had 1–6 runs): **Tag:** row 3 (five runs). The five-run sets of R18 and R20 were rehearsals on commits, not the tag.
- TP=2 with the fixed-thread voice pool and the writing cap: R18 (rehearsal), then **Tag:** row 11. The model-only baseline on the excerpt: R18 (rehearsal), then **Tag:** row 4. Why model loading takes about 13 s in a fresh container against 7.8 s in a long-lived one: still not explained.
- The rescue path of the later canary revisions, including the current one, and the `--llm-restart-cmd` restart path, on a breaking server: still unit tests only. No tag run met a breaking server.
