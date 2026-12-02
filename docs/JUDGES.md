# GapCaster: a two-minute guide for judges

GapCaster drafts audio description for a finished film on local, open models: it finds the silences between lines of dialogue, writes a line for each and fits the spoken line to its silence. A describer approves, edits or rejects every line before export. Stage II ran it on the organizer's ASUS UGen host with two Intel Arc Pro B70 cards.

| Five numbers (tag `stage2-rc1`, 25–26 Nov 2026; median and range) | Row and runs | Stage I promise |
|---|---|---|
| **18.5 (16.9–18.8) s** of processing per content minute, one card | row 3, 5 runs | ≤ 60 s, met in 5 of 5 |
| **27.0 GB** peak card memory (25,726.6 MiB), one card | row 3, 5 runs | ≤ 30 GB, met in 5 of 5 |
| **0.199 (0.132–0.236) s** of narration over the official subtitles per content minute, one card | row 3, 5 runs | ≤ 0.25 s, met in 5 of 5 |
| **20.6 (20.5–20.7) s** per content minute on the held-out film, *Elephants Dream*; every placed line fit; one card | row 5, 3 runs | a film not used in development |
| **676 of 676** film jobs done in 24 hours, **128 content hours a day**, two cards | row 13, one run, n = 676 film jobs | the overnight queue |

**Watch and try:** the [video](VIDEO_URL_TBD) (link added on 3 December) · the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) (review page and described clip, *Tears of Steel* 0–82 s, recorded on the B70; nothing to install) · [Reproduce on a B70](../README.md#reproduce-on-a-b70).

**What did not pass** ([details](#what-did-not-pass)):

- **AI frame check:** 36 of 70 lines marked wrong against one midpoint frame (row 0, one run, exploratory). An AI-judged triage made afterwards (exploratory): 16 on screen while the line plays, 10 just before or after it, 3 partly wrong, 2 not visible, 5 where the judges differ. The Stage I check used another method.
- **Shot facts parse as JSON:** in 16 of 41 gated film runs of rows 0–12, one or two shots' facts were lost.
- **Excerpt subtitle gate** (at most 0.4 s): 0.59 s in 1 of 3 runs (row 2).
- **Subtitle promise on *Sintel*:** 1.379 s per content minute (row 6, one run, exploratory).
- **Subtitle promise on two cards:** met in 162 of the 169 *Tears of Steel* jobs of row 13 (one run, n = 676 film jobs), not in the other 7. Over it in 1 of 27 runs of rows 8–11.
- **Planted errors on *Elephants Dream*:** one of 3 runs caught 32 of 40, one below its limit (row 5).

**Not reported yet: the human trial.** Round 1 ran online 25–29 November 2026; round 2 runs from 12:00 on 2 December to 09:00 on 3 December, Taipei time ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026)). The results pool both rounds and are added with the actual n by 18:00 on 3 December; the analysis is pre-registered in [eval-protocol section 8](eval-protocol.md#8-human-trials).

## Where everything is

Every B70 number in this guide comes from the runs on the git tag `stage2-rc1` (25–26 November 2026), made by one script (row 13 also ran beside the disk guard of Amendment 5), under rules written in advance; definitions the rules left open are stated in the results.

1. **The video:** [Watch the demo on YouTube](VIDEO_URL_TBD). The link is added on 3 December 2026, after the README and slide text freeze at 12:00 on 2 December. Two changes to that text are planned after the freeze: the video link ([Amendment 6](eval-protocol.md#amendment-6-after-the-tag-1-december-2026)) and the trial numbers ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 7).
2. **Real output, without installing anything:** the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/), with the describer's review page and the described clip, both recorded on the B70: the first 82.08 seconds of *Tears of Steel*, drafted on 1 December 2026 by the video's Station take. The files are in [samples/tears-of-steel-0-82/](../samples/tears-of-steel-0-82/), with the sample's own numbers in [its README](../samples/tears-of-steel-0-82/README.md). On github.com, `review.html` shows as source code.
   - The video's two takes ran, on the tag and without `--inject`: `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08` (the Station take and the sample: start 03:42:53 UTC, the third of three Station runs made that day; the author chose it) and `scripts/demo.sh studio --offline-at 60 spring_commons.webm spring_commons.webm` (the Studio take). Their records: [results/stage2-rc1/recorded-2026-12-01/](../results/stage2-rc1/recorded-2026-12-01/). They are demonstrations, not counted tag runs.
3. **The results in one screen:** [For judges](../README.md#for-judges) in the README.
4. **The table below:** each Stage I promise, how we checked it, and the result.
5. **Every number with its source file:** [results/stage2-rc1/README.md](../results/stage2-rc1/README.md), row by row.
6. **The rules, set in advance:** the [evaluation protocol](eval-protocol.md) (with its dated amendments) and the [held-out protocol](heldout-protocol.md).

## Stage I promises, checked on the tag

The first four rows and the last three are the Stage II targets on page 11 of the Stage I proposal. The other four rows are other Stage I commitments, with their page. "Row" is a row of the protocol's tag table (section 3.3). One-card and two-card numbers are never in the same sentence (section 3.4), except the Studio form that section 3.7 requires (row 10). Numbers are medians with the range in brackets. n is the number of runs; row 13 is one run, and its n is the number of film jobs in it.

| Stage I promise | How we checked it on the tag | Result | File |
|---|---|---|---|
| At most 60 s of processing per content minute, on one Arc Pro B70 | Row 3: full *Tears of Steel*, 5 runs on one Station (card 0 and its CPU socket). Card 1's model server was stopped. The containers saw only card 0's device nodes (Amendment 4). Speed is per job, with the model server running, without the planted-error test | **18.5 (16.9–18.8) s. Met in 5 of 5.** In-sample: this is the development film | [results](../results/stage2-rc1/README.md) |
| At most 30 GB of card memory (overnight-queue mode) | Row 3, from the same runs as the speed (section 3.4). Each card sampled once a second with xpu-smi | **25,726.6 (25,656.4–25,726.6) MiB, 27.0 GB. Met in 5 of 5.** Card 1 stayed at 44.1 MiB | [results](../results/stage2-rc1/README.md) |
| Every spoken line fits its silence | The fit gate, checked in every run | Passed in every gated run of rows 0–12 and in all 676 film jobs of row 13. Only the model-only baselines (rows 4 and 5, not gated) had lines over their silences | [results](../results/stage2-rc1/README.md) |
| At most 0.25 s of narration over official subtitle cues per content minute, on a full film | Row 3, against the official *Tears of Steel* subtitles; also every other full-film run that has official subtitles | **0.199 (0.132–0.236) s on row 3. Met in 5 of 5.** Not met on *Sintel* (row 6, one card): 1.379 s per content minute. On two cards it was over in 1 of 27 runs of rows 8–11, and in 7 of 169 *Tears of Steel* jobs of row 13 | [results](../results/stage2-rc1/README.md) |
| Results on a film not used in development (p.15) | *Elephants Dream*, held out and first read on the tag: row 5, 3 runs and a model-only baseline. *Sintel*, a second film not used in development: row 6, 1 run, exploratory | *Elephants Dream*: 20.6 (20.5–20.7) s per content minute. Every placed line fit. The plausible planted errors passed as a set with no margin (103 of 120, exactly the limit); one run did not pass on its own. *Sintel*: the subtitle promise was not met | [results](../results/stage2-rc1/README.md) |
| Offline: pre-air and confidential footage never leaves the studio (p.12) | Row 12: the job and the model server on an internal Docker network, packets captured on the bridge and inside both containers. 1 run, exploratory | **0 packets to non-local destinations and 0 external DNS queries.** The full film finished, 66 of 66 lines fitting. Only this run is called offline | [results](../results/stage2-rc1/README.md) |
| Studio tier: two cards, English and zh-TW tracks in parallel (p.7) | Rows 8–11: Rush (one film over both servers); Queue (three queues of 4 films); Bilingual; and TP=2 as a comparison. In Queue's third queue only, one station's model server stopped mid-queue (the protocol calls this "taken offline") | All two-card numbers, except the one-card Station rate inside the Studio form. Rush took 0.760 of the Station's wall time, so it is reported at that ratio, not as a lead mode. Queue: 12 of 12 films done, 0 failed. Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards). Bilingual R = 1.463, so we do not say "about the time of one language"; R compares Bilingual jobs at 16 requests at once per Station with Rush at 32 spread over both servers, as the protocol defines it. TP=2 was not faster than Rush | [results](../results/stage2-rc1/README.md) |
| Overnight queue (p.7) | Row 13: both Stations for 24 hours, 169 queues of four films. One run, n = 676 film jobs | All two-card numbers. **676 of 676 jobs done**, 0 failed, 0 server restarts. **128 content hours a day** (5.337 content minutes per wall minute). Card peaks 25,804.9 and 25,755.5 MiB | [results](../results/stage2-rc1/README.md) |
| Energy per content minute, measured with xpu-smi (no target) | Row 3: card power from xpu-smi each second, CPU packages from RAPL, integrated by `scripts/energy.py`. The planted-error test is included | **Card 0 alone: 1.083 (1.010–1.097) Wh per content minute.** Both cards and both CPU packages: 2.812 (2.585–2.855) | [results](../results/stage2-rc1/README.md) |
| Describers: the median describer edits the draft in at most half the time they take to write from scratch (n ≥ 3 describers) | The online trial, round 1 (25–29 November 2026) and round 2 (2–3 December), pooled and analysed as in protocol section 8.5: for each describer, editing time divided by from-scratch time; the target is on the median over describers | Not reported yet. Its analysis is pre-registered in eval-protocol section 8; results are added with the actual n by 18:00 on 3 December | [README, Trials](../README.md#trials) |
| The median blind or low-vision listener rates the draft at least 4 of 5 overall (n ≥ 5 listeners) | The same trial: for each listener who answered blind or low vision, the mean overall rating of the draft; the target is on the median over those listeners | Not reported yet: from the same trial, added with the actual n by 18:00 on 3 December | [README, Trials](../README.md#trials) |

## What did not pass

The protocol reports failed gates; it does not hide them (section 4).

- **AI frame check** ([Amendment 3](eval-protocol.md#amendment-3-everything-on-the-trial-site-consent-given-once-there-and-how-the-frame-check-is-run)): not passed in any of the three runs it covers. An AI model marks each line accurate, minor or wrong against one still frame, taken at the middle of the line. Lines marked wrong: 4 of 16 on the excerpt (row 2), 36 of 70 on the full film (row 0, one run, exploratory) and 29 of 60 on *Elephants Dream* (row 5). Row 3's first run, also checked, had 34 of 66.
  - **What the wrong marks are.** Exploratory: an AI-judged triage made after the fact, not pre-registered; it changes no mark. Two AI judges looked again at each line marked wrong, with frames from across the line's whole playback. Of row 0's 36, 16 describe something on screen while the line plays, just not at its middle frame (a limit of checking one frame); 10 describe the picture just before or after the line (real timing errors for the describer to fix); 3 are partly wrong; 2 describe something not visible; and for 5 the two judges differ. Both judges called it timing (the first two groups) for 4 of row 2's 4, 26 of row 0's 36, 24 of row 5's 29 and 23 of the 34 of row 3's first run ([judgements](../results/stage2-rc1/frame-check-triage/wrong-triage-judgements.json); [summary](../results/stage2-rc1/README.md#frame-check-exploratory-triage)).
  - **Why the Stage I README showed 13 accurate, 4 minor, 0 wrong on the 0–140 s excerpt, and the tag 7, 5 and 4 on the same excerpt's 16 lines (row 2).** The two checks used different methods, on different builds, so they are not like for like. In Stage I, the AI assistant marked the 17 lines during development, looking at one midpoint frame per line, not under a prompt written in advance; its notes use context beyond that frame (AD003, marked accurate: a title card "shown during the previous line of dialogue; read in the next silence", in [the Stage I marks](../eval/spotcheck_tears_of_steel_0-140.csv)). That build was the Stage I laptop code with Qwen3.8-27B in 8-bit MLX. The tag's check follows the prompt written in advance in [eval-protocol section 4](eval-protocol.md#4-quality-gates): one independent call per line, given only that line's frame and text; a line is accurate only if what it says can be seen in that frame or fits it, and wrong if anything in it does not match; when unsure, the more severe mark. That build was the tag, with Qwen3.8-27B INT4 on vLLM on the B70.
  - **What stands between a wrong line and a viewer.** The draft is for a describer. On the review page the describer approves, edits or rejects every line, and `gapcaster export` keeps only the approved and edited lines; unreviewed lines are dropped.
- **Shot facts parse as JSON:** not passed in 16 of 41 gated film runs of rows 0–12 and in 219 of 676 film jobs of row 13. Each lost the facts of one or two shots; in rows 0–12 most often a film's end credits or last shot.
- **Excerpt subtitle gate** (at most 0.4 s): 0.59 s in 1 of 3 runs (row 2).
- **Plausible planted errors, per run:** 1 of 3 *Elephants Dream* runs caught 32 of 40, one below the limit (row 5).
- **Subtitle promise:** not met on *Sintel* (row 6). On two cards: 1 of 27 runs of rows 8–11 and 7 of 169 *Tears of Steel* jobs of row 13.
- **The earlier hard-set threshold** (at most one plausible planted error missed per run) was met in 0 of 5 Station runs (row 3). The protocol replaced it on 13 November 2026, before *Elephants Dream* was read, and every run still reports it (section 4).

## How to reproduce

- **Without installing anything:** the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) (review page and described clip, recorded on the B70).
- **On a host with two Arc Pro B70 cards:** the README's [Reproduce on a B70](../README.md#reproduce-on-a-b70) gives the files, folders and commands. From a fresh clone, [`deploy/b70/up.sh`](../deploy/b70/README.md) builds a reference app image, fetches the models and runs one short Station job on card 0; the image is not the tag's, so its runs are not tag runs. Check out the tag `stage2-rc1`. `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08` drafts the 0–82 s sample on one Station, with the tag runs' settings. `scripts/tag-runs.sh --dry-run all` prints every command of rows 0–13. The tag ran `scripts/tag-runs.sh rows 0 1 2 3 4 5 6 7 8 9 10 11 12`, then `scripts/tag-runs.sh rows 13`. The tag's Station containers get only card 0's device nodes, without `--privileged`, plus `CAP_SYS_NICE` for `numactl --membind` (Amendment 4).
- **Limits:** `tag-runs.sh` and `demo.sh` run only the image named `gapcaster-app:2`, the tag's app image, which is not in the repository, so on a fresh host both stop; use `deploy/b70/up.sh` there. With another image under that name, `tag-runs.sh` refuses it on the tag and accepts it only in a labelled rehearsal off the tag (`REHEARSAL=1` with `EXPECT_APP_IMAGE_ID`), without rows 5 and 6 (*Elephants Dream* and *Sintel*); `demo.sh` warns, but runs.
- **Without a B70:** `uv pip install -e ".[dev]" && pytest -q` runs the unit tests with no models. On an Apple Silicon Mac, the README's [Quick start](../README.md#quick-start) drafts the first 82 seconds of *Tears of Steel*.

## What is not measured, or not built

- The human trial's results. Round 1 ran online 25–29 November 2026, and round 2 runs from 12:00 on 2 December to 09:00 on 3 December (Amendment 7); the analysis is pre-registered in eval-protocol section 8, and results are added with the actual n by 18:00 on 3 December.
- Power outside the cards and the CPU packages: disks, network, fans, power-supply losses. No wall-socket meter was used.
- Decoding on the cards' media engines; decoding ran on the Xeon.
- *Sintel*'s subtitle overlap in the 24-hour run (its queue passed no subtitle file). *Elephants Dream* has no official subtitles, so its timing check is internal only.
- The canary's rescue on a breaking server: no server broke on the tag, so the current canary and the `--llm-restart-cmd` path have unit tests only.
- How the verifier does on real perception errors; the planted errors are easier to catch.
- A Station rate for the 24-hour run's mix of films, which the protocol's Studio form would need.
- **Not built, a Stage I commitment:** describer seats on SR-IOV virtual GPUs (proposal p.7). SR-IOV was not enabled on the host, so the seats were not built or measured.

## Commercial case

Commercial potential and feasibility are 35% of the score. Every machine number here is measured and names its row; *computed* marks plain arithmetic on a measured number, and *estimate* marks anything that also rests on an assumption or a price. The proposal's prices are hypotheses still to be tested with studios (p.13), and no studio or buyer has agreed to a pilot yet. The rates are for drafts, before a describer reviews them.

**Who buys, and why on premises.**

- Audio-description studios and describer agencies, starting in Taiwan, for more finished minutes per describer; then broadcasters and streaming services, for back catalogues and pre-air content; then universities and public bodies with accessibility duties (proposal p.13). They buy a drafting tool: a describer still reviews and approves every line.
- Pre-air and confidential films often cannot leave the building, so they cannot be uploaded to a cloud vendor. A Station keeps the film, the models and the drafts on the studio's own machine. Row 12 (one run, exploratory) drafted a full film on an internal network with no route out: 0 packets to non-local destinations and 0 external DNS queries.
- The pipeline is MIT-licensed. What is sold is a supported Station image (tested model updates, Traditional Chinese packs, support) as a subscription at US$1,200–2,000 a year (a hypothesis), preloaded on ASUS B70 systems and installed through system integrators (planned).

**What a Station costs to run, from measured numbers.**

- **Machine time, one card.** One Station takes 18.5 s of processing per content minute (row 3, median of 5 runs), so about 18.5 minutes per content hour (computed). Its rate is 3.224 content minutes per wall minute (row 3). Run back to back, that would be about 77 content hours a day (estimate: one card alone was not run for 24 hours).
- **Machine time, two cards.** Both Stations of one host drafted 128 content hours a day for 24 hours (row 13, one run, n = 676 film jobs).
- **Energy, two cards.** The 24-hour run used 1.815 Wh per content minute for both cards and both CPU packages (row 13), which is 0.109 kWh per content hour (computed). At an assumed US$0.20 per kWh (an assumption, not a measured or quoted price), that is about US$0.02 of electricity per content hour (estimate).
- **Energy, one card.** A Station run used 2.812 Wh per content minute for both cards and both CPU packages, with the planted-error test and the idle second card and socket included (row 3), which is 0.169 kWh per content hour (computed). At the same assumed price, that is about US$0.03 per content hour (estimate).
- The rest of the machine (memory, disks, fans, power-supply losses) was not measured, so the true electricity cost is higher than these figures.

**Against cloud AI description.** Cloud machine audio description is priced at US$0.90–1.25 per minute, that is US$54–75 per content hour: the [University of Michigan's machine AD rate](https://teamdynamix.umich.edu/TDClient/30/Portal/KB/ArticleDet?ID=13962) and [3Play Media's public AI tier](https://www.3playmedia.com/Pricing-List/), as cited in the proposal (p.13). Those services also need the film to be uploaded.

**What these figures leave out.**

- The hardware. The measured Station is one B70 and one socket of a two-socket Xeon 6787P server. The Stage I price hypothesis for a Station workstation is about US$4,500 (proposal p.13); at that price, the hardware costs as much as 60–83 content hours of cloud AI description (estimate: the price is a hypothesis, not a quote). A cheaper workstation CPU was not measured, so no speed is claimed for one.
- The subscription and the describer's review time. Review is the open cost, and the trial measures it (the describer row of the table above); its results are added with the actual n by 18:00 on 3 December.
- The Stage I business case assumed that one card drafts about 24 content hours a day at the 60 s target (proposal p.13). One card did better than that target on the tag: 18.5 s of processing per content minute (row 3).

## Departures from the protocol

These were decided after the protocol was written, and they are stated here so a judge does not have to find them; Amendments [6](eval-protocol.md#amendment-6-after-the-tag-1-december-2026) and [7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026) of the protocol record them. The publication departures are listed in [results/stage2-rc1/README.md](../results/stage2-rc1/README.md#what-is-not-here-and-why).

- **The trial site stays online** ([tedinroc.github.io/gapcaster-trial](https://tedinroc.github.io/gapcaster-trial/)), by the owner's decision of 1 December 2026, as the place where the trial runs. Its trial pages play the drafts in a Chinese synthetic voice: its two described recordings and the describers' review pages, which Amendment 1 said would be removed by 12:00 on 30 November. The trial inbox closed at the end of round 1 and accepts answers again only inside round 2's window. To try GapCaster, use the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/), not the trial pages. See [Trials](../README.md#trials).
- **Film text withheld** (1 December 2026). Some film text in the published result files is withheld: all of *Sintel*'s, *Tears of Steel*'s after 82.08 s, every planted error's, and any line, shot fact, check or cast entry that describes violence or a weapon; in the 0–82 s sample, one shot's picture (74.08–79.38 s) is black. Every time, mark and number is kept ([Withheld text](../results/stage2-rc1/README.md#withheld-text)). Heldout-protocol sections 5 and 6 said *Elephants Dream*'s result files would be published in full and *Sintel*'s like them.
- **Not published:** the review pages (`review.html`, heldout-protocol section 5); the mixed films and narration tracks of rows 0–12, which Amendment 5 said the release archive would hold; and the job, model-server and watchdog logs, which heldout-protocol section 4 said would be published with every attempt.
- **A second trial round** ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026)), from 12:00 on 2 December to 09:00 on 3 December 2026, Taipei time, with the same material and rules, adds participants. Round 1's data and rules are unchanged. The results pool both rounds; each round's n is always given, and its own medians when it has at least 3 counted participants in a role.
- **After the text freeze** (12:00 on 2 December 2026, protocol section 8.5), two changes are planned: the video link, added on 3 December ([Amendment 6](eval-protocol.md#amendment-6-after-the-tag-1-december-2026)), and the trial numbers, added by 18:00 on 3 December ([Amendment 7](eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 7).

## Links

- [README](../README.md) · [video](VIDEO_URL_TBD) · [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) · [0–82 s sample files](../samples/tears-of-steel-0-82/) · [records of the video's takes](../results/stage2-rc1/recorded-2026-12-01/)
- [Tag results, rows 0–13](../results/stage2-rc1/README.md) · [B70 results, round by round and the tag](RESULTS-B70.md#tag-results-stage2-rc1)
- [Evaluation protocol](eval-protocol.md) · [held-out protocol](heldout-protocol.md) · [held-out manifest](../heldout/MANIFEST.json)
- [Architecture](ARCHITECTURE.md) · [architecture diagram](architecture.svg)
- [`scripts/tag-runs.sh`](../scripts/tag-runs.sh) · [`scripts/demo.sh`](../scripts/demo.sh) · [`scripts/energy.py`](../scripts/energy.py) · [`scripts/pcap_check.py`](../scripts/pcap_check.py) · [`scripts/frame_check.py`](../scripts/frame_check.py)
