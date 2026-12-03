# GapCaster

**Audio description drafted on your own machine, sized to the silences.**

GapCaster drafts an audio-description (AD) track for a finished video. It finds the silences between lines of dialogue, writes narration sized for each one, speaks it, measures it, and speeds it up slightly or rewrites it until it fits. Every line comes with the evidence behind it, and a human describer approves the result. Everything runs locally on open models.

**Finalist — ASUS UGen AI League 2026** · Creator AI · Battlefield Thunderstorm · Global Online track.

**Start here:** [Watch the demo](#watch-the-demo) · [Try the review page (English demo page)](https://tedinroc.github.io/gapcaster-trial/demo/) · [0–82 s sample files, recorded on the B70](samples/tears-of-steel-0-82/) · [Judges' guide](docs/JUDGES.md) · [Commercial case](docs/JUDGES.md#commercial-case) · [Tag results](results/stage2-rc1/README.md) · [B70 results](docs/RESULTS-B70.md#tag-results-stage2-rc1) · [Reproduce on a B70](#reproduce-on-a-b70) · [Architecture diagram](docs/ARCHITECTURE.md) · [Models and hardware](#models-and-hardware)

**At a glance:** One Arc Pro B70 card drafts at 18.5 s of processing per content minute (median of 5 runs; Stage I promise at most 60 s, met in 5 of 5). Two cards finished 676 of 676 film jobs in 24 hours. With the raw draft, blind and low-vision listeners' rated understanding of a no-dialogue clip rose from a median 1 to 4 of 5 (n = 11; with identical submissions counted once, exploratory, also 1 to 4, n = 8; the clip was chosen by a rule that favours the draft, and the described version was heard second; see Data quality under [Trials](#trials)). Details: [For judges](#for-judges).

![GapCaster review page of the 0–82 s B70 sample (this run): timing, evidence and describer approval](docs/review_top.png)

*The review page of the 0–82 s sample, made on the B70 on 1 December 2026 with `scripts/demo.sh` on the tag: a demonstration, not a tag row, so its numbers are this run's (on an 82 s clip the fixed costs of each job weigh more, so its 35 s per content minute is not comparable with a full film). The tag numbers are in [For judges](#for-judges).*

The Stage I prototype ran on a laptop; Stage II runs on the organizer-provided **ASUS UGen Intel Arc Pro B70 (32 GB)** host, which has two cards. Built by Ted Chen with AI coding assistance (Claude, Anthropic).

## Watch the demo

**[Watch the demo video on YouTube](https://youtu.be/dTEe5pAoWVw)**. The video shows GapCaster at work on the organizer's Arc Pro B70 host, on one card and on two, and the results of the tag runs.

Changes to this text after the 2 December text freeze are listed at the end, in [Changes after the text freeze](#changes-after-the-text-freeze).

**Try it without installing anything:** the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) has the describer's review page and the described clip, both recorded on the B70: the first 82.08 seconds of *Tears of Steel*, drafted on 1 December 2026 by the video's Station take (one shot's picture, 74.08–79.38 s, is replaced by black because a weapon is on screen; the sound is unchanged). Its files are in [samples/tears-of-steel-0-82/](samples/tears-of-steel-0-82/), and the sample's own numbers are in [its README](samples/tears-of-steel-0-82/README.md). On github.com, `review.html` shows as source code; to open it from the repository, download that folder and open `review.html` in a browser.

The video's two takes ran these commands, on the tag `stage2-rc1`, without `--inject`:

- **Station take:** `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08` (start 03:42:53 UTC, folder `20261201T034253Z-station`; the 0–82 s sample). It was the third of three Station runs made that day with this command; the first two were a warm-up and an earlier take whose recording was cut off, and the author chose this one.
- **Studio take:** `scripts/demo.sh studio --offline-at 60 spring_commons.webm spring_commons.webm` (two Stations, one *Spring* film each; card 1's model server is stopped 60 s in).

Their records are in [results/stage2-rc1/recorded-2026-12-01/](results/stage2-rc1/recorded-2026-12-01/). They are demonstrations, not counted tag runs, and no number in this README comes from them.

## For judges

Every number in this section comes from the runs on the git tag `stage2-rc1` (commit [`32c5e5e`](https://github.com/tedinroc/gapcaster/commit/32c5e5e47f4291a59aac31be0d79dc576dcfe611)). They were made with [`scripts/tag-runs.sh`](scripts/tag-runs.sh) on the organizer's B70 host on 25–26 November 2026 (Taipei time); row 13 also ran beside the disk guard of [Amendment 5](docs/eval-protocol.md#amendment-5-disk-space-for-the-24-hour-run-row-13). The rows (0–13) were fixed in advance in the [evaluation protocol](docs/eval-protocol.md) (section 3.3). Where the protocol left a definition open (row 13's rate window, how its energy is pooled, what its drift compares, its label, and which run the frame check covers), the choice was made after the runs; [results/stage2-rc1/README.md](results/stage2-rc1/README.md) and its readings state each choice and its alternatives. That file also gives each row's numbers, with the file each one comes from.

- Numbers are medians with the range in brackets. n is the number of runs; row 13 is one run, and its n is the number of film jobs in it.
- Speed is processing time per content minute for one job, with the model server already running and without the planted-error test (protocol section 3.1).
- One-card and two-card numbers are never in the same sentence (section 3.4), except the Studio form that section 3.7 requires (row 10).
- A guide for judges is in [docs/JUDGES.md](docs/JUDGES.md) (its short version is the part above "More detail"), with the [commercial case](docs/JUDGES.md#commercial-case) and the departures from the protocol.
- Some film text in the published result files is withheld: all of *Sintel*'s, *Tears of Steel*'s after 82.08 s, every planted error's, and any line, shot fact, check or cast entry that describes violence or a weapon; in the 0–82 s sample, one shot's picture (74.08–79.38 s) is black. Every time, mark and number is kept ([Withheld text](results/stage2-rc1/README.md#withheld-text)).

**One card.** A Station is one Arc Pro B70 with its own CPU socket. Card 1's model server was stopped, and the containers could see only card 0's device nodes ([Amendment 4](docs/eval-protocol.md#amendment-4-the-tag-and-the-single-card-evidence-the-tag-runs-use)).

- **Full *Tears of Steel*, the headline row ([row 3](results/stage2-rc1/README.md), n = 5).** It is the development film, so these numbers are in-sample.
  - Speed: **18.5 (16.9–18.8) s of processing per content minute**. The Stage I promise of at most 60 s was met in 5 of 5 runs.
  - Card memory peak: **25,726.6 (25,656.4–25,726.6) MiB**, which is 27.0 GB. The promise of at most 30 GB (28,610 MiB) was met in 5 of 5. Card 1 stayed at 44.1 MiB.
  - Narration over the official subtitles: **0.199 (0.132–0.236) s per content minute**. The promise of at most 0.25 s was met in 5 of 5.
  - Every placed line fit its silence (65–68 lines a run), with 0.0 s over detected dialogue.
  - The verifier caught 40 of 40 obvious planted errors in every run. It caught 37 (33–38) of 40 plausible in-film errors, 181 of 200 as a set (the limit is 174).
  - Energy, test included: 2.812 (2.585–2.855) Wh per content minute for both cards and both CPU packages. Card 0 alone used 1.083 (1.010–1.097).
- **The held-out film, *Elephants Dream* ([row 5](results/stage2-rc1/README.md), n = 3).** It was not used in development and was first read on the tag ([held-out protocol](docs/heldout-protocol.md)).
  - 20.6 (20.5–20.7) s per content minute. Card 0 peaked at 25,776.9 (25,776.4–25,776.9) MiB.
  - Every placed line fit (60, 61 and 61 lines), with 0.0 s over detected dialogue. That is an internal check only: the film has no official subtitles.
  - The plausible planted errors passed as a set with no margin: 103 of 120 caught, exactly the limit. One run (32 of 40) did not pass on its own.
  - Its model-only baseline (1 run, exploratory) placed 59 lines, 5 of them over their silences.
- **A second film not used in development, *Sintel* ([row 6](results/stage2-rc1/README.md), n = 1, exploratory).** 18.5 s per content minute. All 100 placed lines fit, with 0.0 s over detected dialogue. Narration over the official subtitles was 1.379 s per content minute, so **the 0.25 s promise was not met**. Exploratory, after the run, not the pre-registered result: 15 of the 26 official cues could be matched by text to speech that Whisper found, and they start a median 1.25 s after it. With the cues shifted by that median, the overlap would be 0.615 s per content minute, still over 0.25 s, so the offset explains about half; the rest is narration that starts right after speech while a cue is still on screen ([offset check](results/stage2-rc1/exploratory/sintel-offset-check.txt)).
- **End to end ([row 0](results/stage2-rc1/README.md), n = 1, exploratory).** 301.8 s from starting the model server to the finished full film, with the GPU compiler cache already warm (4.7 MB, kept on the host from earlier runs). The server answered after 72 s.
- **Model-only baseline ([row 4](results/stage2-rc1/README.md), n = 1 on the full film, exploratory).** The model's lines were placed as written, with no fitting and no gates. 3 lines ran over their silences (1.06 s in all), and 0.05 s overlapped detected dialogue; the Station row had 0 lines and 0.0 s. The baseline's subtitle overlap (2.41 s) lies inside row 3's range, so we claim no advantage on subtitle overlap.
- **Offline ([row 12](results/stage2-rc1/README.md), n = 1, exploratory).** The job and the model server ran on an internal Docker network with no route out; 3 of 3 outside requests failed. A full film finished with 66 of 66 lines fitting. The packet captures saw 0 packets to non-local destinations and 0 external DNS queries from the GapCaster and vLLM containers. We call only this run offline; the other rows ran on the host network.

**Two cards.** Two Stations, one per card and CPU socket. Every number in this list uses both cards.

- **Rush ([row 8](results/stage2-rc1/README.md), n = 3 with the planted-error test and 3 without).** One film, with its model calls spread over both servers: 13.7 (13.4–14.0) s per content minute in the runs without the test. With the test included in both, its wall time was 0.760 of the Station row's. That is inside the protocol's 0.67–0.85 band, so Rush is reported at this ratio and is not presented as a lead mode.
- **Queue ([row 10](results/stage2-rc1/README.md), n = 3 queues of 4 full films).** 12 of 12 films done, 0 failed. In the third queue only, one station's model server stopped mid-queue (the protocol calls this "taken offline"): card 1's server was stopped on purpose about 120 s in; work moved to the other; 0 jobs failed. The protocol asks for every Studio number in this form (section 3.7): Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards; range 5.89–6.44).
- **Bilingual ([row 9](results/stage2-rc1/README.md), n = 3).** English and Traditional Chinese from one reading of the film were both done in 248.0 (247.6–252.2) s. R = 1.463 against an English-only Rush (row 8, without the test). R compares the Bilingual jobs, run at 16 requests at once per Station, with Rush at 32 spread over both servers; the protocol names these two rows, so R includes that difference by rule. R is above the 1.15 the protocol sets for "about the time of one language", so we do not say it.
- **TP=2, one model split over both cards ([row 11](results/stage2-rc1/README.md), n = 3; a comparison, not a product mode).** 15.1 (14.8–15.9) s per content minute. Its median wall time with the test, 212.71 s, was 1.07 times Rush's (198.63 s, row 8), so TP=2 was not faster than Rush.
- **24 hours ([row 13](results/stage2-rc1/README.md), one run of 169 queues, n = 676 film jobs).** Both Stations worked through queues of *Tears of Steel*, *Spring*, *Elephants Dream* and *Sintel* for 24 hours (25–26 November).
  - **676 of 676 film jobs done**, 0 failed, 0 server restarts.
  - Sustained rate: **5.337 content minutes per wall minute, 128 content hours a day**.
  - Energy: **1.815 Wh per content minute** for both cards and both CPU packages.
  - Card memory peaks: 25,804.9 MiB (card 0) and 25,755.5 MiB (card 1), below 28,300 MiB in every queue.
  - From the first hour to the last, the rate changed by +1.13% and the energy by −0.84%. The rate difference is about 1.5 standard errors of the queue-to-queue scatter.
  - In this run, *Elephants Dream* and *Sintel* count toward throughput only; their drafts are not results for either film. The rate is not written in the Studio form, because no Station row ran this mix of films.

**Reliability, rows 0–13 ([results](results/stage2-rc1/README.md)).** 201 of 201 attempts exited 0 and were counted; none was void. GapCaster's content canary rejected 0 model replies and recorded 0 server recoveries. The only model server taken down during a run was the planned stop in row 10's third queue. Prefix-cache hits were 0 in every reading (88 in rows 0–12, 676 in row 13).

**Gates not passed.** The protocol reports these; it does not hide them (section 4). Details are in [results/stage2-rc1/README.md](results/stage2-rc1/README.md).

- **AI frame check** ([Amendment 3](docs/eval-protocol.md#amendment-3-everything-on-the-trial-site-consent-given-once-there-and-how-the-frame-check-is-run)): not passed in any of the three runs the protocol names. An AI model marks each line accurate, minor or wrong against one still frame, taken at the middle of the line. Lines marked wrong: 4 of 16 on the excerpt (row 2), 36 of 70 on the full film (row 0, one run, exploratory) and 29 of 60 on *Elephants Dream* (row 5). Row 3's first run, also checked, had 34 of 66.
  - *What the wrong marks are.* Exploratory: an AI-judged triage made after the fact, not pre-registered; it changes no mark. Two AI judges looked again at each line marked wrong, with frames from across the line's whole playback. Of row 0's 36, 16 describe something on screen while the line plays, just not at its middle frame (a limit of checking one frame); 10 describe the picture just before or after the line (real timing errors for the describer to fix); 3 are partly wrong; 2 describe something not visible; and for 5 the two judges differ. Both judges called it timing (the first two groups) for 4 of row 2's 4, 26 of row 0's 36, 24 of row 5's 29 and 23 of the 34 of row 3's first run ([judgements](results/stage2-rc1/frame-check-triage/wrong-triage-judgements.json); [summary](results/stage2-rc1/README.md#frame-check-exploratory-triage)).
  - *Why the Stage I results below show 13 accurate, 4 minor, 0 wrong on the 0–140 s excerpt, and the tag 7, 5 and 4 on the same excerpt's 16 lines (row 2).* The two checks used different methods, on different builds, so they are not like for like. In Stage I, the AI assistant marked the 17 lines during development, looking at one midpoint frame per line, not under a prompt written in advance; its notes use context beyond that frame (AD003, marked accurate: a title card "shown during the previous line of dialogue; read in the next silence", in [the Stage I marks](eval/spotcheck_tears_of_steel_0-140.csv)). That build was the Stage I laptop code with Qwen3.8-27B in 8-bit MLX. The tag's check follows the prompt written in advance in [eval-protocol section 4](docs/eval-protocol.md#4-quality-gates): one independent call per line, given only that line's frame and text; a line is accurate only if what it says can be seen in that frame or fits it, and wrong if anything in it does not match; when unsure, the more severe mark. That build was the tag, with Qwen3.8-27B INT4 on vLLM on the B70.
  - *What stands between a wrong line and a viewer.* The draft is for a describer. On the review page the describer approves, edits or rejects every line, and `gapcaster export` keeps only the approved and edited lines; unreviewed lines are dropped.
- **Shot facts parse as JSON:** not passed in 16 of 41 gated film runs of rows 0–12 (in rows 0–12 most often a film's end credits or last shot). Not passed in 219 of 676 film jobs of row 13. Each failing run or job lost the facts of one or two shots.
- **Excerpt subtitle gate** (at most 0.4 s on the excerpt): 0.59 s in 1 of 3 runs (row 2).
- **Plausible planted errors, per run:** 1 of 3 *Elephants Dream* runs (32 of 40; row 5).
- **Subtitle promise** (0.25 s per content minute): not met on *Sintel* (row 6, one card), as above.
- **Subtitle promise on two cards:** over it in 1 of 27 full-film runs of rows 8–11, and in 7 of 169 *Tears of Steel* jobs of row 13.
- **Describer edit-time target** (median at most 0.5, n ≥ 3; the human trial): not met, 1.02 (n = 5) ([Trials](#trials)).
- **Listener rating target** (median at least 4 of 5, n ≥ 5; the human trial): not met, 3.50 of 5 (n = 11) ([Trials](#trials)).

**Not measured, or not built.**

- Power outside the cards and the CPU packages (disks, network, fans, power-supply losses). No wall-socket meter was used.
- Decoding on the cards' media engines. Decoding ran on the Xeon.
- *Sintel*'s subtitle overlap in the 24-hour run: its queue passed no subtitle file. *Elephants Dream* has no official subtitles, so its timing check is internal only.
- The canary's rescue on a breaking server. No server broke on the tag, so the current canary and the `--llm-restart-cmd` path have unit tests only. An earlier revision rescued real failures in development ([earlier rounds](#earlier-rounds-superseded-by-the-tag-results)).
- How the verifier does on real perception errors. The planted errors are easier to catch.
- A Station rate for the 24-hour run's mix of films, which the Studio form would need.
- Describer seats on SR-IOV virtual GPUs, a Stage I commitment (proposal p.7): SR-IOV was not enabled on the host, so they were not built.
- The listeners' comprehension answers (section 8, judged by meaning against fixed keys): not judged, so understanding is reported only as a 1–5 rating.

## Trials

The human trial ran online on the trial site, [tedinroc.github.io/gapcaster-trial](https://tedinroc.github.io/gapcaster-trial/), in two rounds with the same clips, questions and rules (Taipei time):

- **Round 1:** 00:00 on 25 November to 22:00 on 29 November 2026 ([Amendments 1–3](docs/eval-protocol.md#amendment-1-the-human-trials-run-as-one-round-2529-november-2026)). Its data were locked at 12:00 on 30 November.
- **Round 2:** 12:00 on 2 December to 16:00 on 3 December 2026 ([Amendment 7](docs/eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026); extended on 3 December by [Amendment 8](docs/eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [Amendment 9](docs/eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)). It added participants. Its data were locked when it closed, at 16:00 on 3 December.

Invitations went to five Taiwanese organisations, for describers and listeners they referred (the invited route). Anyone 18 or older, sighted people included, could also take part in either round, unpaid, through the open route on the trial site. The listener analysis counts only listeners who answered blind or low vision; listeners who answered sighted are counted as a separate group and never pooled with them. The describer analysis counts invited describers, and open describers who said they had written audio description or been trained in it ([Amendment 2](docs/eval-protocol.md#amendment-2-an-open-route-a-vision-status-question-and-answers-sent-by-the-trial-pages)).

- Every step is on the trial site: consent, listening, writing and editing. There are no calls or in-person sessions, and nothing is recorded on video or audio.
- Listeners hear two clips, each first without and then with the GapCaster draft in Traditional Chinese: *Spring* 189.17–272.29 s, then *Tears of Steel* 0:00–1:22.
- Describers write one half of each clip from scratch and edit the GapCaster draft for the other half.
- The analysis follows [eval-protocol section 8.5](docs/eval-protocol.md#85-analysis) as amended. The Stage I targets are medians over participants: the median over describers of each describer's editing time divided by their from-scratch time is at most 0.5 (n ≥ 3 describers), and the median over blind and low-vision listeners of each listener's overall rating of the draft is at least 4 of 5 (n ≥ 5 listeners). The actual n is always reported, and no significance tests are run.
- The main numbers pool both rounds. Each round's n and counts are always given, and each round's own medians are shown for a role in which that round has at least 3 counted participants ([Amendment 7](docs/eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 6).
- Limitation: listeners who cannot use a web page with a screen reader cannot take part.

**Results** (pooled over both rounds and both routes, as frozen at round 2's data lock, 16:00 on 3 December 2026; each round on its own as well, round 1 as frozen at 12:00 on 30 November; [Amendment 7](docs/eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 6, and Amendments [8](docs/eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [9](docs/eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)).

**What worked** (the same trial and its pre-registered questions; every value is in [the trial report](docs/pilot-report-2026-12.md), and each still holds when identical submissions are counted once, see Data quality below):

- **Blind and low-vision listeners rated their understanding higher with the raw draft:** their understanding of *Spring* (clip B, no dialogue, chosen by a rule that favours the draft, [section 8.2](docs/eval-protocol.md#82-clips-and-narration)), rated 1 to 5, rose from a median 1 to 4, and of *Tears of Steel* 0:00–1:22 (clip A) from 3 to 4 (n = 11; with identical submissions counted once, exploratory, 1 to 4 and 2.5 to 4, n = 8). They heard each clip plain first, then with the draft, so the rise includes hearing it twice.
- **They rated the draft's content and its voice's clarity 4 of 5 on both clips** (medians; content n = 11 and 10, voice clarity n = 10 and 11, for clips B and A; counted once, exploratory, n = 7–8).
- **They would watch more films with audio description like this: 4 of 5 on both clips** (n = 11 and 10; counted once, exploratory, n = 8 and 7; "would watch again" in the trial report). The protocol reads this as interest in audio description in general, not as a rating of this draft.
- **Newcomers would use it:** 8 open describers who answered that they had no audio-description experience (a separate group, never pooled into the targets) gave a median 4 of 5 (n = 8; also 4 under the exploratory side by side in the trial report). On the same question, the 5 counted describers, who have written or been trained in audio description, gave a median 3 of 5 (n = 5).
- **Two of the five counted describers edited the draft in under half the time they took to write from scratch:** time ratios 0.04 and 0.36 (each of the five: 0.04, 0.36, 1.02, 1.19 and 2.14; median 1.02, n = 5). Both records are among those in question under Data quality (Amendment 10); without its from-scratch half recorded at about 95 minutes, the first is 0.25.

**The pre-registered targets** (eval-protocol section 8.5):

- **Describers' edit time.** The median over describers of each describer's editing time divided by their from-scratch time, per content minute, was **1.02** (n = 5 describers with both an edited and a from-scratch half timed; the target is at most 0.5 with n ≥ 3). No describer was marked as writing with their own tools and timing themselves. Counted: 5 describers, 0 invited and 5 open; 0 in round 1 and 5 in round 2. Round 1: no one counted; round 2 on its own: 1.02 (n = 5).
- **Blind and low-vision listeners' overall rating.** The median over listeners of each listener's mean overall rating of the raw draft was **3.50 of 5** (n = 11; the target is at least 4 with n ≥ 5). Counted: 11 listeners, 0 invited and 11 open; 0 in round 1 and 11 in round 2. Round 1: no one counted; round 2 on its own: 3.50 of 5 (n = 11).
- **The describers' accuracy marks** on the draft lines of their edited halves: 22 correct, 14 minor error, 19 wrong and 0 unmarked, of 55 lines.
- **Separate groups, never pooled into the targets** (counts only): 7 listeners who answered sighted (7 counted), and 8 open describers who answered that they had not written or been trained in audio description (8 counted).
- No clip was left out under the exposure rule ([Amendment 1](docs/eval-protocol.md#amendment-1-the-human-trials-run-as-one-round-2529-november-2026)).
- Per-person values, under a label in place of each code ([Amendment 10](docs/eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026)), and every count by round and route: [the trial report](docs/pilot-report-2026-12.md).

**Data quality** (from a check on 3 December 2026, after the data lock, that began shortly before these results were first published, at about 17:20, and finished after; [Amendment 10](docs/eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026); details and an exploratory side by side in [the trial report](docs/pilot-report-2026-12.md#data-quality-amendment-10)):

- **Identical submissions.** 9 of the 18 counted listeners' answer rows fall into 3 sets, each identical in all 16 answers the report shows per listener: one set of 5 (4 blind or low vision, 1 sighted) and two sets of 2 (sighted). Two describers' edited halves have identical measures (shares kept, edited and deleted, lines added, edit distance and mark counts); their times and ratings differ (one counted describer, one newcomer).
- **Times.** Checked for every counted listener: 6 of the 18 listening results, 4 of them from blind or low-vision listeners, arrived less than 330 s (the length of the four recordings) after their code's first consent record; the page lets answers be given before a code exists, and a consent record can arrive late, so this alone does not show that the audio was skipped. One counted describer's from-scratch half recorded about 95 minutes for 42 s of film (that describer's ratio is 0.04 with it, 0.25 without); one newcomer recorded under 10 s on three halves.
- **The trial site** did not stop one browser from sending answers under several codes, did not check that the audio was played, and kept review progress per browser rather than per code. How these records arose has not been established.
- **Nothing is removed.** The pre-registered results above stand as computed: listeners 3.50 (n = 11) and describers 1.02 (n = 5), both not met. With each set of identical submissions counted once (exploratory, not pre-registered; the rule was set after the results were seen), the listeners' rated understanding still rises (heard second, so it includes hearing each clip twice), clip B (chosen by a rule that favours the draft) 1 → 4 and clip A 2.5 → 4 (n = 8); their mean overall rating has a median of 4.00 (n = 8), which is not a result against the target; and the describer median stays 1.02 (n = 5).

**Dated note, 1 December 2026: the trial site stays online.** Amendment 1 said that the two described recordings and the describers' review pages would be removed from the public trial site after 22:00 on 29 November and before 12:00 on 30 November. The reason given was that they use a Chinese synthetic voice (Kokoro `zf_001`) and were trial material only, until the terms of that voice's training data were checked. On 1 December 2026 the owner decided to keep the whole trial site online, those recordings and pages included. This departs from Amendment 1, and from Amendment 2, which repeats it; [Amendment 6](docs/eval-protocol.md#amendment-6-after-the-tag-1-december-2026) records it. The trial inbox closed at the end of round 1. It accepts answers again only inside round 2's window, and refuses them outside it ([Amendment 7](docs/eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026)).

The trial site is where both rounds ran. Its trial pages play the drafts in a Chinese synthetic voice. To try GapCaster, use the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/) instead.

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

A real case from the Stage I laptop run (`AD008`, at 1:19; silence of 2.75 s, budget 7 words): *A headline: Roboticist creates killer robots.* is 2.78 s at normal speed, so it is tried at 1.08× and fits at 2.64 s.

And the style gate at work in the Stage I full-film run (`AD001`): *A caption: Blender Foundation Presents.* is blocked (credits) and redrafted as *White text on black background.* (1.66 s, fits).

## Models and hardware

**The B70 integration at a glance** (tag `stage2-rc1`, except the voice and model-server rows, from development rounds; every tag value is in [results/stage2-rc1](results/stage2-rc1/README.md)):

| On the B70 | Measured | Source |
|---|---|---|
| One card holds the pipeline | Qwen3.8-27B INT4 vision model, its KV cache and Whisper on one 32 GB card; peak 27.0 GB (25,726.6 MiB) | row 3, 5 runs |
| A Station is a card and its socket | the model server on 16 cores of the card's own socket, the job on the rest of that socket | [Architecture](docs/ARCHITECTURE.md) |
| Voice on the Xeon | a line in 0.24 s on 16 CPU threads, against 1.29 s on the card; 4 pipelines × 8 threads voice 8.6 lines a second | TTS bench, a development round, exploratory ([below](#earlier-rounds-superseded-by-the-tag-results)) |
| Power while drafting | card 0 182.4 W, both CPU packages 235.1 W (medians over each whole run, planted-error test included); card 0 at idle, 97.0 W | row 3, 5 runs; row 1 ([energy.txt](results/stage2-rc1/energy.txt)) |
| Two cards | two Stations: 2 × 3.224 × 0.989 scaling = 6.38 content minutes per wall minute (computed, protocol 3.7); one model split across both cards (TP=2) was no faster than Rush for one film | rows 3, 8, 10, 11 |
| The model server | vLLM v0.33.0: vLLM on Intel XPU can silently answer with a run of `!` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)); it hit 7 of 8 full films on v0.26 and 0 of 5 on v0.33.0. A content canary checks every reply and a watchdog watches each server | development rounds Full-1 to R5 ([below](#earlier-rounds-superseded-by-the-tag-results)) |
| Not used | the cards' media engines (decoding ran on the Xeon); describer seats on SR-IOV (not built); graph mode, not tested: the model servers ran with `--enforce-eager` | [judges' guide](docs/JUDGES.md#what-is-not-measured-or-not-built); `--enforce-eager` in [scripts/tag-runs.sh](scripts/tag-runs.sh) |

The pipeline steps are the same on the laptop and on the B70. On the B70 the models run on the card, the voice runs on the Xeon, and several stages run side by side. The organizer-provided host has two Arc Pro B70 (32 GB) on two CPU sockets (card 0 on NUMA node 0, card 1 on NUMA node 2), two Xeon 6787P and 251 GiB of memory. What runs where is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and its [diagram](docs/architecture.svg).

| Component | Stage I (laptop) | Stage II (B70 host), as in the tag runs | Licence |
|---|---|---|---|
| Vision-language model | Qwen3.8-27B, 8-bit MLX, in-process | Qwen3.8-27B INT4 (RedHatAI W4A16 checkpoint, revision `e45c27e8`) on vLLM v0.33.0, one server per card (TP=1), `--gpu-memory-utilization 0.80`, prefix caching off. In development, Intel llm-scaler-vllm 1.5 also ran 3 full films cleanly (R3). The Qwen3-VL-8B fallback of the Stage I plan was not needed | Apache-2.0 |
| Speech recognition | Whisper large-v3-turbo (MLX) | Whisper large-v3-turbo INT8 (OpenVINO GenAI, word timestamps) on the card | MIT |
| Voice activity detection | Silero VAD | Silero VAD on the Xeon | MIT |
| Text-to-speech | Kokoro-82M (mlx-audio) | Kokoro-82M (PyTorch) on the Xeon: 4 pipelines × 8 threads sharing one copy of the weights, each driven by its own fixed thread | Apache-2.0 |
| Shot detection | PySceneDetect | PySceneDetect on the Xeon, beside the dialogue map; keyframes grabbed 16 at a time | BSD-3-Clause |
| Media | ffmpeg | ffmpeg on the Xeon. When the whole file is used and it is constant-frame-rate H.264 (4:2:0) in MP4, MOV or MKV, with timestamps starting at zero, one video stream and at most one audio stream, the video stream is copied (`media.cut_args`); anything else is re-encoded. The audio is always re-encoded to AAC. Decoding on the card's media engines is not measured | external tool |

Deployment modes:

- **Station:** one card does one film at a time. The single-card promises are judged here.
- **Studio:** two Stations, one per card and socket. `gapcaster queue` hands each Station the next film (claimed by an atomic rename, so no film is taken twice); the last film, with the other Station idle, runs in **Rush**, with its calls spread over both servers. **Bilingual** is two jobs: English, then Traditional Chinese reusing the English run's shots, shot facts and dialogue map.
- **TP=2:** one model split over both cards. A comparison row, not a product mode.
- **Describer seats** on SR-IOV virtual GPUs were a Stage I commitment (proposal p.7); SR-IOV was not enabled on the provided host, so seats were not built or measured.

## Reproduce on a B70

Every B70 number in [For judges](#for-judges) was made by [`scripts/tag-runs.sh`](scripts/tag-runs.sh) from a clean checkout of the tag `stage2-rc1`. [`scripts/demo.sh`](scripts/demo.sh) runs one Station or a two-card Studio with the same images and settings; the video's B70 takes and the 0–82 s sample were made with it ([records of the takes](results/stage2-rc1/recorded-2026-12-01/)). Without a B70, use the [Quick start](#quick-start) on an Apple Silicon Mac.

**On a fresh host, start with [deploy/b70/](deploy/b70/README.md).** `scripts/demo.sh` and `scripts/tag-runs.sh` (steps 4–6 below) run only the image named `gapcaster-app:2`, the tag's app image, which was never published, so on a fresh host they stop (step 2). A fresh host uses `deploy/b70/up.sh` instead: it checks the host, pulls the model server's image, builds a reference app image, `gapcaster-app:recipe`, from [`deploy/b70/Dockerfile`](deploy/b70/Dockerfile), fetches the models, starts card 0's model server and runs one short Station job. The sequence:

```bash
git clone -b stage2 https://github.com/tedinroc/gapcaster.git && cd gapcaster
mkdir -p ~/media && (cd ~/media \
  && curl -LO https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov \
  && curl -LO https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt)
export DOCKER="sudo -n docker"   # only if your user cannot run docker directly
deploy/b70/up.sh                 # Tears of Steel, seconds 0-30, on card 0; prints its output folder
deploy/b70/up.sh stop            # when done: removes the model server
```

Open `review.html` in the folder it prints. The rebuilt image is not the tag's, so these runs are not tag runs; its [README](deploy/b70/README.md) says how the two images relate and how the path was checked. The steps below are those of the scripts that made the tag's numbers and the video's takes, on a host that has the tag's app image.

**1. The host.**

- Linux with Docker and two Arc Pro B70 cards (32 GB each), one per CPU socket. The contest host ran Ubuntu 26.04 on two Xeon 6787P with 251 GiB of memory. A Station uses card 0 only; the Studio demo and the tag's two-card rows use both.
- `xpu-smi` and `numactl` on the host. The tag runs also read RAPL and capture packets through `sudo -n` (`SUDO`); add `DOCKER="sudo -n docker"` if Docker needs sudo.
- The scripts' CPU and memory sets are the contest host's: card 0 on socket 0 (NUMA nodes 0–1), card 1 on socket 1 (NUMA nodes 2–3). On another host, set `SRV0_CPUS`, `SRV0_MEMS`, `SRV0_CCL`, `JOB0_CPUS`, `JOB0_MEMS` and the same for card 1 from `lscpu` and `numactl -H`; the top of each script lists them.

**2. Two images.**

- The model server: `docker pull vllm/vllm-openai-xpu:v0.33.0` (the tag's image ID is `sha256:be3a9aea…`).
- The app. `scripts/demo.sh` and `scripts/tag-runs.sh` run only the image named `gapcaster-app:2` and compare its ID with the tag's (`sha256:d2c39752…`). The tag's image was never published, so **on a fresh host both scripts stop** (`no image gapcaster-app:2`). With an image other than the tag's under that name, `demo.sh` warns and runs, and `tag-runs.sh` runs only as a labelled rehearsal (below). **On a fresh host, use `deploy/b70/up.sh` (the sequence above) instead.** It builds [`deploy/b70/Dockerfile`](deploy/b70/Dockerfile), a reference recipe from the same base image and the same two build steps (Python with GapCaster's dependencies, spaCy's English model, ffmpeg, espeak-ng and Intel's oneAPI runtime), as `gapcaster-app:recipe`, and runs it itself; it refuses the name `gapcaster-app:2`. The scripts mount the checkout read-only at `/app` and run `python3 -m gapcaster.cli` from it.

**3. Models and films, once (online).** The folders the scripts expect, with their defaults (`MODELS_DIR`, `MEDIA_DIR`, `HELDOUT_DIR` and `RUNS_DIR` move them):

```
~/models/Qwen3.8-27B-INT4/                 the checkpoint of every tag run
~/models/whisper-large-v3-turbo-int8-ov/   OpenVINO Whisper INT8
~/models/.hf/                              the Hugging Face cache inside the containers (HF_HOME): Kokoro
~/media/                                   tears_of_steel_720p.mov, TOS-en.srt, spring_commons.webm
~/heldout/                                 Elephants Dream (the held-out film) and Sintel (a second film not used in
                                           development), as in heldout/MANIFEST.json: tag rows 5, 6 and 13 only
~/runs/                                    every output
```

One way to fill them by hand (`deploy/b70/up.sh` fetches the models itself):

```bash
git clone https://github.com/tedinroc/gapcaster.git && cd gapcaster
git checkout stage2-rc1            # the code of every tag run
hf download RedHatAI/Qwen3.8-27B-INT4 --revision e45c27e8f463817db788d141a73a3c235a0a7c0c \
    --local-dir ~/models/Qwen3.8-27B-INT4
hf download OpenVINO/whisper-large-v3-turbo-int8-ov --local-dir ~/models/whisper-large-v3-turbo-int8-ov
HF_HOME=~/models/.hf hf download hexgrad/Kokoro-82M
HF_HOME=~/models/.hf hf download hexgrad/Kokoro-82M-v1.1-zh    # Traditional Chinese (tag row 9) only
mkdir -p ~/media ~/runs
curl -L -o ~/media/tears_of_steel_720p.mov https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov
curl -L -o ~/media/TOS-en.srt https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt
# Spring (CC BY 4.0): the Wikimedia Commons copy, saved as ~/media/spring_commons.webm (the Studio demo and tag row 13)
```

**4. One Station: one film on card 0.** From the checkout, on a host with the tag's app image (step 2):

```bash
scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08
```

It starts card 0's model server (Qwen3.8-27B INT4 on vLLM v0.33.0, with its watchdog) if it is not running, then drafts the first 82.08 s of *Tears of Steel* with the tag runs' flags, the cast sheet and the official subtitles, without the planted-error test. Its container sees only card 0's device nodes, as in the tag. The output is in `~/runs/demo/<UTC time>-station/`: `review.html` (the review page: approve, edit or reject each line), `certificate.html` (the quality certificate), `clip_with_ad.mp4` (the described clip) and `demo.json` (commit, tag and image). This is the command of the 0–82 s sample in [samples/tears-of-steel-0-82/](samples/tears-of-steel-0-82/).

On a fresh host this stops (`no image gapcaster-app:2`). There, from branch `stage2` (the tag has no `deploy/` folder; run `git checkout stage2` first), `deploy/b70/up.sh tears_of_steel_720p.mov --start 0 --end 82.08` drafts the same span on card 0 with the same Station flags, on the reference image; its output is in `~/runs/up/<UTC time>-station/`, and it is not a tag run.

**5. Two cards.** This also needs the tag's app image; `deploy/b70/up.sh` has no two-card mode.

```bash
scripts/demo.sh studio --offline-at 60 spring_commons.webm spring_commons.webm
#   two Stations, one Spring film each; card 1's model server is stopped 60 s in, and the queue carries on
scripts/demo.sh stop    # stop the demo's servers before tag runs
```

Each demo also writes its console log and both cards' memory and power, once a second. Demo runs are not tag runs; the published numbers come from `scripts/tag-runs.sh`. `demo.sh` uses the tag runs' images, server command, run flags, concurrency, CPU and memory sets, and device setup (`tests/test_tag_runs.py` checks that they match).

**6. The tag runs.** The tag's rows were run as two invocations: rows 0–12, then row 13 after they had been read.

```bash
git checkout stage2-rc1            # the script refuses a dirty checkout or any other commit
scripts/tag-runs.sh --dry-run all  # prints every command of rows 0-13; runs nothing, reads no Elephants Dream or Sintel file
HELDOUT_DIR=/path/to/films scripts/tag-runs.sh rows 0 1 2 3 4 5 6 7 8 9 10 11 12
HELDOUT_DIR=/path/to/films scripts/tag-runs.sh rows 13       # the 24-hour run
```

- **What it records.** Each attempt's command line, environment and start time go into `attempts.tsv` before the attempt starts, and its exit when it ends. It samples both cards' memory and power every second (`xpu-smi`) and the CPU packages every 2 s (RAPL). It reads the model servers' prefix-cache counters before and after every run and makes the device checks of protocol section 3.6. `scripts/energy.py` runs at the end.
- **What it needs.** The images `gapcaster-app:2` (ID `sha256:d2c39752…`) and `vllm/vllm-openai-xpu:v0.33.0` (ID `sha256:be3a9aea…`). The checkpoint `RedHatAI/Qwen3.8-27B-INT4` at revision `e45c27e8f463817db788d141a73a3c235a0a7c0c` and OpenVINO Whisper in `MODELS_DIR`. *Tears of Steel*, `TOS-en.srt` and *Spring* in `MEDIA_DIR`. The *Elephants Dream* and *Sintel* files listed in [`heldout/MANIFEST.json`](heldout/MANIFEST.json) in `HELDOUT_DIR` (the script's name for that folder; only *Elephants Dream* is the held-out film, and *Sintel* is a second film not used in development). The header of the script lists every setting.
- **Other hosts.** On the tag, the script refuses any other image. The app image is not in this repository, so another host can run the script only as a labelled rehearsal: `REHEARSAL=1` accepts another commit and, with `EXPECT_APP_IMAGE_ID` and `EXPECT_VLLM_IMAGE_ID`, other images, and it refuses rows 5 and 6 (*Elephants Dream* and *Sintel*).
- **One card, device nodes only ([Amendment 4](docs/eval-protocol.md#amendment-4-the-tag-and-the-single-card-evidence-the-tag-runs-use)).** Card 0's model server and every Station container (each Station job, the device check, and row 12's server and job) get only card 0's two device nodes, without `--privileged`. On the contest host these are `/dev/dri/card1` and `/dev/dri/renderD128` (PCI 0000:17:00.0, NUMA node 0). Each Station job container also gets `--cap-add SYS_NICE`: without `--privileged`, Docker's default seccomp profile refuses the memory-policy calls of `numactl --membind` unless that capability is added. The containers that use both cards (card 1's server, the TP=2 server, and the job containers of Rush, TP=2 and the queues) keep `--privileged` with all of `/dev/dri`. `/sys` still lists both cards, so this evidence concerns device nodes, not sysfs.
- **Disk space for row 13 ([Amendment 5](docs/eval-protocol.md#amendment-5-disk-space-for-the-24-hour-run-row-13)).** [`scripts/row13-disk-guard.sh`](scripts/row13-disk-guard.sh) ran beside row 13, outside the tag's checkout. It deleted each ended queue's media files (`*.mp4`, `*.wav`) and kept every record. It is not part of the tag.

The records of the video's takes are in [results/stage2-rc1/recorded-2026-12-01/](results/stage2-rc1/recorded-2026-12-01/), and the 0–82 s sample's own numbers in [samples/tears-of-steel-0-82/README.md](samples/tears-of-steel-0-82/README.md). The commands of the development rounds, by hand without the scripts, are in [By hand](#by-hand-the-commands-of-the-development-rounds), after the Mac quick start.

## Quick start

Requirements: an Apple Silicon Mac with at least 48 GB of unified memory (64 GB recommended; peak use is about 34 GB), about 35 GB of free disk (the first run downloads about 31 GB of models), Python 3.11–3.13, [uv](https://docs.astral.sh/uv/) and `ffmpeg` on PATH. To see real output without any models, open the [English demo page](https://tedinroc.github.io/gapcaster-trial/demo/), or open `samples/tears-of-steel-0-82/review.html` from a clone of this repository in a browser.

```bash
git clone -b stage2 https://github.com/tedinroc/gapcaster.git
cd gapcaster
uv venv --python 3.11 && source .venv/bin/activate
uv pip install -e ".[mac]"

# the demo film and its official subtitles (subtitles are used only for evaluation)
curl -LO https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov
curl -LO https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt

gapcaster run tears_of_steel_720p.mov --out runs/demo --cast configs/cast_tears_of_steel.yaml \
  --start 0 --end 82.08 --ref-srt TOS-en.srt --inject 20
open runs/demo/review.html
# after reviewing, download approved.json from the page, then:
gapcaster export runs/demo --approved approved.json
```

Each stage can switch runtime. On an Intel Arc Pro B70 the measured setup is vLLM for the vision-language model, OpenVINO Whisper on the card and PyTorch Kokoro on the Xeon; see [Reproduce on a B70](#reproduce-on-a-b70).

On Linux, OpenCV (pulled in by PySceneDetect) needs `libgl1`.

With `--backend openai` and `--concurrency` above 1, silences that cannot affect each other are written at the same time (`--serial-write` writes them one by one; the in-process MLX backend always writes them one by one). With `--tts kokoro --tts-device cpu --tts-workers N`, and when writing runs in parallel (above), Kokoro runs as N pipelines on the CPU that share one copy of the weights, each driven by its own thread, so lines are voiced and timed in parallel (the default is one pipeline; with serial writing, `--fit off` or the MLX backend, `--tts-workers` has no effect). On the Intel path (PyTorch Kokoro, OpenVINO Whisper) and for mlx-whisper, models are read from the local Hugging Face cache, and the Hub is contacted only to download a file that is missing; mlx-vlm and mlx-audio use their own loaders.

The OpenAI client checks every reply. vLLM on Intel XPU can silently start answering with a run of `!` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)). GapCaster resends such a reply. If the server answers every request that way, GapCaster waits for it to be restarted, either by [`scripts/vllm-watchdog.sh`](scripts/vllm-watchdog.sh) on the Docker host or by its own `--llm-restart-cmd` (for example `docker restart <container>` when GapCaster runs on that host), and then carries on. The watchdog path rescued real failures on the B70 with an earlier revision in development; the `--llm-restart-cmd` path has unit tests but no run on hardware yet, and no server broke during the tag runs. Rejected replies and recoveries are counted in `script.json`: under `metrics.llm` for the draft, and under `metrics.llm_with_injected_test` including the injected-error test.

| Stage | `mlx` (Stage I laptop) | Portable runtime | Status of the portable runtime |
|---|---|---|---|
| Vision-language model | mlx-vlm, in-process | any OpenAI-compatible server (`--backend openai`, `--concurrency`; several servers as a comma-separated `--base-url`) | runs on the B70: vLLM v0.33.0 with Qwen3.8-27B INT4 in every tag run (also tried in development: vLLM v0.26 and Intel llm-scaler-vllm 1.5); also run against a local stand-in on a laptop |
| Speech recognition | mlx-whisper | OpenVINO GenAI WhisperPipeline (`--asr openvino`, CPU or GPU) | runs on the B70 card (`--asr-device GPU`) in every tag run; on a laptop CPU: dialogue map IoU 0.835 against MLX (both include the shared VAD spans; speech-recognition-only IoU 0.77) |
| Text-to-speech | mlx-audio Kokoro | PyTorch Kokoro (`--tts kokoro`, CPU or XPU) | on the B70 host it runs on the Xeon (`--tts-device cpu --tts-workers 4 --tts-threads 8`) in every tag run; on a laptop CPU: line durations within 33 ms of MLX |

The whole portable path has also run end to end on a laptop: `--backend openai --concurrency 4` against the local stand-in server in `eval/local_server.py` (it serves one request at a time; it checks the code path, not throughput), with `--asr openvino --tts kokoro`, on a 50-second window (7/7 lines fit; [`samples/portable-path-e2e-metrics.json`](samples/portable-path-e2e-metrics.json)). Set `GAPCASTER_VLM` to use a model folder that is already on disk.

Tests and checks:

```bash
uv pip install -e ".[dev]" && pytest -q                 # unit tests; no models needed (tests that need
                                                          # the [zh] extra (opencc), kokoro, mlx-audio or
                                                          # huggingface_hub are skipped)
uv pip install -e ".[mac,intel]"                         # Apple Silicon, both runtimes
python eval/parity.py runs/demo                          # MLX vs OpenVINO/PyTorch speech path
```

## By hand: the commands of the development rounds

These are the commands behind the development rounds of the [B70 results](docs/RESULTS-B70.md) (Smoke, X0, X2, Full-1, Soak 1–2 and R3–R17; R18–R20 rehearsed `scripts/tag-runs.sh` instead), run by hand on the B70 without the scripts of [Reproduce on a B70](#reproduce-on-a-b70), with local paths left out, written for the current code. The host: Ubuntu 26.04 with Docker and two Arc Pro B70 on two sockets of 86-core Xeon 6787P with SMT. Socket 0 is CPUs 0–85 and 172–257 (NUMA nodes 0–1, card 0); socket 1 is CPUs 86–171 and 258–343 (NUMA nodes 2–3, card 1). Each model server gets 16 cores of its card's socket; each GapCaster job gets the rest of that socket except those cores' SMT siblings. Take your own lists from `lscpu` and `numactl -H`. Fetch the film and its subtitles as in Quick start.

**1. GapCaster and the models, once (online).** In the development rounds we ran GapCaster in a container with ffmpeg, espeak-ng and Intel's oneAPI runtime, started with `--net=host --privileged --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path`. Without `--privileged`, `numactl --membind` in step 4 also needs `--cap-add SYS_NICE`, because Docker's default seccomp profile refuses it. It must be on the host network, because the model servers below listen on `localhost` only. The tag runs give a Station's containers only card 0's device nodes instead (above).

```bash
uv pip install torch --index-url https://download.pytorch.org/whl/xpu
uv pip install -e ".[intel,zh]"           # zh: only for Traditional Chinese narration
source /opt/intel/oneapi/setvars.sh       # without it the card is not visible to OpenVINO and PyTorch
gapcaster prepare --lang zh-TW            # Kokoro (English and Chinese voices), spaCy's English model and
                                          # OpenVINO Whisper INT8, fetched once
hf download RedHatAI/Qwen3.8-27B-INT4 --revision e45c27e8f463817db788d141a73a3c235a0a7c0c \
    --local-dir models/Qwen3.8-27B-INT4    # the revision of every tag run
```

**2. One model server per card**: vLLM v0.33.0, Qwen3.8-27B INT4, one card each (TP=1), prefix caching off so every run is measured cold. Card 0's server answered 72 s after it started in the tag's row 0. Under `--cpuset-cpus` the server only starts with `CCL_WORKER_COUNT=1` and `CCL_WORKER_AFFINITY` set to a core inside the cpuset (oneCCL otherwise pins its worker outside it).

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

**4. One Station: one film on card 0.** These are the settings of the tag's Station row: card 1's server not started, 32 requests at once for shot facts and verification, and writing capped at 16 runs of silences at once (`--write-workers`, 16 by default). The job sees only card 0 and runs on socket 0's remaining cores. `--inject 40` adds the planted-error test after the draft; its time is not counted in the seconds per content minute. We logged card memory with `xpu-smi dump --device 0 --metrics 18` (one line a second; the memory field of `xpu-smi stats` is cut off).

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

# Two Stations side by side, one film each
"${S0[@]}" gapcaster run "${TOS[@]}" --out runs/duo-0 --backend openai --base-url http://localhost:8000/v1 --concurrency 16 "${RUN[@]}" &
"${S1[@]}" gapcaster run "${TOS[@]}" --out runs/duo-1 --backend openai --base-url http://localhost:8001/v1 --concurrency 16 "${RUN[@]}" &
wait

# Rush: one film, its calls spread over both servers (each call goes to the server with fewer in flight)
"${S0[@]}" gapcaster run "${TOS[@]}" --out runs/rush --backend openai \
  --base-url http://localhost:8000/v1,http://localhost:8001/v1 --concurrency 32 "${RUN[@]}"

# The same as a queue: each Station takes the next film; a Station's calls go to its own server and move to
# the other only while its own is broken or stopped; the last film, with the other Station idle, runs in Rush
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

What has been run this way in development: the side-by-side Stations (R7, R10) and Rush (R11, R14). The TP=2 comparison of R11 used one server over both cards: the serve command above with `ZE_AFFINITY_MASK=0,1`, `--tensor-parallel-size 2` and no cpuset (the FP8 rows with the FP8 checkpoint), and the jobs at `--concurrency 16` or `32`. The R11 Rush runs wrote up to 32 runs of silences at once; from R14 on, writing was capped at 16 (`--write-workers`), and on the tag TP=2 ran with that cap (row 11). `gapcaster queue` ran in R14 with 4 films, without `--inject`, and card 1's server was stopped mid-queue. On the tag it ran in row 10, three queues of 4 films, where card 1's server was stopped mid-queue in the third queue only, and in row 13, 24 hours of queues, where no server was stopped. The Bilingual queue ran in R15 and twice in R16, and three times on the tag (row 9). The baseline ran in R14 and on the tag (rows 4 and 5). Traditional Chinese narration ran in those Bilingual jobs and in the trial drafts (R15 and R16). A `--reuse` run must use the same dialogue-map and model settings as the run it reuses (it stops with a message if not); the cast sheet's `name_zh` is the name said in Chinese.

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

- **Timing within a line.** The writer sees every shot in its silence, but a short line may finish before a later shot appears. In the Stage I full film, 10 of 70 lines were written partly from such shots, and these account for about half the verifier's flags. The tag's frame check points the same way: in an exploratory, AI-judged triage, most lines marked wrong describe what is on screen during the line or just before or after it, not at its midpoint. Of row 0's 36 lines marked wrong, 16 describe something on screen while the line plays (a limit of checking one frame) and 10 the picture just before or after the line: real timing errors for the describer to fix. Writing a line only from the shots on screen while it plays is not done yet.
- **Shot facts.** In 16 of 41 gated film runs of rows 0–12 and 219 of 676 film jobs of row 13, the facts reply for one or two shots did not parse as JSON; in rows 0–12 these were most often a film's end credits or last shot. Only the first 200 characters of each reply are stored, so why they did not parse is not known.
- **Subtitle overlap changes from run to run,** because writing is sampled. On one card, the Station row stayed within the promise in 5 of 5 runs (1.62–2.89 s on *Tears of Steel*, where the promise is 3.06 s). On two cards, 7 of 169 *Tears of Steel* jobs in the 24-hour run were over it, by up to 0.35 s. On *Sintel* the overlap was 1.379 s per content minute (row 6). Exploratory, after the run, not the pre-registered result: 15 of the 26 official cues could be matched by text to speech that Whisper found, and they start a median 1.25 s after it. With the cues shifted by that median, the overlap would be 0.615 s per content minute, still over 0.25 s, so the offset explains about half; the rest is narration that starts right after speech while a cue is still on screen ([offset check](results/stage2-rc1/exploratory/sintel-offset-check.txt)).
- **The dialogue map depends on how the audio is encoded.** When a development build copied the film's MP3 audio instead of re-encoding it to AAC, it heard about 10 s less speech, and the narration over the official subtitles rose above the promise (R9). GapCaster now always re-encodes the audio to AAC. *Elephants Dream* (AC-3 audio) has no official subtitles, so its timing could be checked only against the dialogue map itself.
- **Films without dialogue.** On *Spring*, a film with no dialogue, the dialogue map found 35.1 s of "speech" (sounds taken for speech) and left 20 silences (R15). Clip B of the trial (*Spring* 189.17–272.29 s) contains 5.5 s of this misdetected "speech" in R15's whole-film map; processed alone (the trial draft, R16), the map finds 7.3 s, all from speech recognition.
- **Traditional Chinese** narration (`--lang zh-TW`, Kokoro-82M-v1.1-zh, voice `zf_001`) ran on the B70 in the Bilingual jobs (row 9 on the tag) and in the trial drafts (R16). The trial's results are in [Trials](#trials). The injected-error test is English only.
- **The verifier** is tested with planted errors that are easier to catch than real perception errors: the substitutes never appear in the shot facts. Its catch rates do not show how often it catches real errors; that is the describers' job in the trial.
- **Text gate and credits.** The text gate forces one rewrite; a later shortening for time can still drop the text (two cases in the Stage I full film). End-credit rolls slipped through the credits pattern in the Stage I full-film run; the pattern has since been extended.
- **Number of runs.** Rows 0, 4, 6 and 12 and row 5's baseline are single runs, labelled exploratory. The 24-hour run is one run, reported with its n (676 film jobs).

## Project layout

```
gapcaster/      pipeline: media, scenes, gapmap (Whisper MLX/OpenVINO + VAD), llm (MLX + OpenAI
                backends, content canary, router over several servers), tts (MLX/PyTorch, CPU
                pipeline pool), prompts, styleguard, inject, pipeline, export, review (review page
                and the describer-trial page), approve, studio (queue of films over Stations),
                certificate, prepare, hub (cache-only model loading), privacy (switches off library
                telemetry), config (settings), zh (Traditional Chinese), cli
configs/        cast_tears_of_steel.yaml: the cast sheet for the demo film
docs/           JUDGES.md (the judges' guide); RESULTS-B70.md (round by round, and the tag);
                ARCHITECTURE.md and architecture.svg; eval-protocol.md and heldout-protocol.md
                (set in advance, with their dated amendments); screenshots
eval/           parity check for the portable speech path; local OpenAI-compatible test server;
                Stage I AI-assisted frame check
heldout/        MANIFEST.json: Elephants Dream (the held-out film) and Sintel (a second film not used in
                development), their sources, sizes and hashes
results/        stage2-rc1/: the records of the tag runs (rows 0-13) and how to read them
samples/        tears-of-steel-0-82/: the 0-82 s sample recorded on the B70 (1 Dec, scripts/demo.sh on
                the tag); metrics of the Stage I full-film run and of the portable-path check
scripts/        tag-runs.sh          the tag runs of eval-protocol section 3.3: every published B70 number
                tag_helpers.py       helpers for tag-runs.sh: attempt log, device check, memory peaks,
                                     prefix-cache counters, checks of the Elephants Dream
                                     and Sintel inputs
                demo.sh              one Station or a two-card Studio, with the tag runs' settings (the video)
                energy.py            Wh per content minute from the xpu-smi and RAPL logs (section 3.8)
                pcap_check.py        reads the offline check's packet captures (section 3.9)
                frame_check.py       frames and prompts for the AI-assisted frame check (Amendment 3)
                vllm-watchdog.sh     restarts a vLLM container that answers '!!!…'
                row13-disk-guard.sh  deletes ended row-13 queues' media during the 24-hour run
                                     (Amendment 5; not part of the tag)
tests/          unit tests (pytest)
```

## Earlier rounds, superseded by the tag results

The rest of this section is kept as the record of how GapCaster got here. The tag results in [For judges](#for-judges) supersede it. These runs were exploratory: 1 to 6 runs per setting, on builds before the tag, and they are not pooled with the tag runs (protocol section 3.3). Round by round, they are in [`docs/RESULTS-B70.md`](docs/RESULTS-B70.md).

### Stage II development rounds on the B70 (before the tag)

As written before the tag (R-numbers are the rounds of the B70 results):

- **One Arc Pro B70, full *Tears of Steel*** (734.2 s = 12.24 content minutes; the development film, so in-sample): three runs on 13 Nov (Taipei time) with no model server on card 1, one of the conditions our [evaluation protocol](docs/eval-protocol.md) sets for the one-card promise of the Stage I proposal (page 11). **16.9–17.8 s of processing per content minute, median 17.7** (promise ≤ 60 s; per job with the model server resident: the server's 65–69 s start-up and the planted-error test are not counted, loading Whisper and Kokoro is) · **card memory peaks of 24,890, 25,644 and 25,644 MiB** in those same three runs (read afterwards from the round's memory log) (25,644 MiB = 26.9 GB; promise ≤ 30 GB) · **narration over the official subtitles 1.67–3.48 s = 0.14–0.28 s per content minute** (promise ≤ 0.25 s, which is 3.06 s for this film): **one of the three runs (3.48 s) missed the promise**, and so did two of the three runs written serially in the same round, so **3 of the 6 one-card runs were over** · every placed line fit its silence.
- Setup of those runs (round 15 in the [B70 results](docs/RESULTS-B70.md)): vLLM v0.33.0 serving Qwen3.8-27B INT4 on card 0, Whisper INT8 on the same card, Kokoro on the Xeon (4 pipelines × 8 threads, each driven by a fixed thread); 32 requests at once for shot facts and verification, at most 16 runs of silences written at once; the job was confined to card 0 with `ZE_AFFINITY_MASK` (checked in round 7 and not repeated for these runs) and ran on that card's CPU socket, and card 1 stayed at 44 MiB. Three runs, not yet the five-run medians our protocol asks for headline numbers. The build was not a commit; its code equals commit 29030f3 apart from comments and one later fix in `media.py` that selects the same streams for this film. Writing is sampled, so the subtitle overlap changes from run to run; we report the range and do not tune anything on this film to lower it. The same build writing serially took 20.5–20.9 s per content minute. In rounds 16 and 17, on commits and in a fresh container per film (as the tag runs are; the tag also keeps the GPU compiler cache, as round 17's warm runs did), five one-card Station runs on the host network took 17.6–19.6 s per content minute (the two films of the no-route-out network check, 18.5 and 18.6 s, fall inside that range; the 19.6 s run overlapped the download of the *Sintel* film file to the same host, whose effect was not measured); part of the difference is the GPU compiler cache that a fresh container starts without, and the rest is not explained yet. Parallel writing stays the default because every condition of [section 7.3](docs/eval-protocol.md#73-adoption-conditions) holds: in all six runs every placed line fit and the overlap with detected dialogue was 0.0 s; parallel writing dropped 3, 4 and 3 repeats against 4, 4 and 3; and no parallel run's catch rate fell below the range of the serial runs. That last condition was reworded after this round was seen, because its first wording would have rejected parallel writing for catching more planted errors; section 7.3 gives the old and new wording.
- **End to end, one card:** from starting the model server to the finished film, **287 s** (server 65 s, film 218.5 s, and about 3.5 s outside both: starting the server container, the health-check poll, starting the job and writing its outputs; one run, no planted-error test).
- **Model-only baseline, one card** (`--fit off`, one run): the model's lines placed as written overran their silences 6 times (1.45 s in all) and overlapped detected dialogue by 0.23 s. GapCaster's two Station runs in the same round: 0 overruns and 0.0 s. The baseline also overlapped the subtitles by 3.18 s, which lies inside GapCaster's own range in round 15 (1.67–3.48 s), so we do not claim GapCaster does better on subtitle overlap.
- **Two cards**, as two Stations (one per card and CPU socket; the cards have no bridge). Every line below uses both cards:
  - Two full films at once, one per Station: both done in **265 s** wall clock (round 10).
  - One film with its calls spread over both servers (Rush): **13.1 and 13.6 s** per content minute, **1.36–1.41 times** as fast as one Station at 16 requests at once in the same round (1.31–1.36 times one at 32; round 14).
  - A queue of 4 full films with card 1's model server stopped 120 s in: **4 finished, 0 failed**, 6.02 content minutes per wall-clock minute including the interruption; 17 calls moved to card 0's server (round 14).
  - Bilingual, English and Traditional Chinese from one reading of the film: both done in **248 and 253 s** (round 16, two runs). **R = 1.46** against an English-only Rush of the same commit and flags (168 and 176 s; 1.45–1.48 depending on which clock is used). That is above the 1.15 our protocol sets for saying "about the time of one language", so we do not say it. (Round 15's R ≈ 1.29 used an English-only Rush from another build whose time included the planted-error test.)
  - One model split across both cards (TP=2): 278 s for two films (round 11), in a different session and build from the 265 s above.
- **No route out (the network check of protocol section 3.9, in development):** with a prepared app image (spaCy's English model and the Chinese phonemizer packages built in) and the models in a local folder, a full film finished on an internal Docker network with no route out, and 3 of 3 outside requests from the job container failed. The first attempt, without that image, failed after 62 s: Kokoro's English phonemizer tried to download a spaCy model mid-run. `gapcaster prepare` now fetches it beforehand, and a run checks for it before loading Kokoro. **The packet capture caught a leak we had missed** (round 16): the GapCaster container looked up `www.google-analytics.com` 8 times, because `import openvino` sends a usage event unless the user has opted out. No packet to a non-local destination was captured (DNS forwarded by Docker's daemon from the host's namespace would not appear in these captures), but on a networked machine the lookups would have gone out. GapCaster now declines OpenVINO's usage telemetry before it imports OpenVINO, the way OpenVINO documents, and switches off Hugging Face Hub telemetry. **With that fix (round 17): 0 packets to non-local destinations and 0 external DNS queries** from the GapCaster and vLLM containers during a full film, captured on the network bridge and inside both containers' network namespaces (one exploratory run). An earlier round (R6) ran with the Hub unreachable, but it could not see the spaCy download, because its container already had the model.
- **Energy** (round 16, the first measurement; both cards and both CPU packages, not the whole machine): one Station on card 0 used **2.41 and 2.58 Wh per content minute** (the 2.58 run overlapped the download of the *Sintel* film file to the same host) (0.83 and 0.88 net of the idle draw with the model loaded); card 0 alone 0.92 and 0.98 Wh. Rush on two cards: 2.12 and 2.21 Wh per content minute. Idle with nothing loaded: 228 W.
- **Reliability:** vLLM on Intel XPU can silently start answering every request with `!!!…` ([vllm-project/vllm#53480](https://github.com/vllm-project/vllm/issues/53480)). On vLLM v0.26 it hit 7 of 8 full films. In the 2 films where GapCaster's content canary and [`scripts/vllm-watchdog.sh`](scripts/vllm-watchdog.sh) were tested against it, they recovered all 3 whole-server failures (one film broke twice), and both films finished with all 80 planted-error verdicts. That test used an earlier revision of the canary and watchdog; the current revision and the `--llm-restart-cmd` restart path are covered by unit tests only. On v0.33.0: 0 of 5 films.
- At that point (after R17), the *Elephants Dream* (held-out) runs, the *Sintel* run, the 24-hour run, the trials and five-run medians were still to come; the tag runs and the trial (round 1, 25–29 November; round 2, 2–3 December) covered them.

Why these choices (measured on the B70 in development):

- **vLLM v0.33.0.** vLLM v0.26 fell into the silent `!!!…` failure in 7 of 8 full films; v0.33.0 in 0 of 5 and llm-scaler-vllm 1.5 in 0 of 3. v0.33.0 was also a little faster (34.6–35.5 against 36.4–38.0 s per content minute, three films each, at utilisation 0.80 against 0.75) and was ready in 65–69 s (R4).
- **One card holds it.** vLLM counts the card as 30.3 GiB and reserves 0.80 of it; its KV pool is 4.28 GiB (9.7 concurrent requests of 8,192 tokens). Whisper INT8 runs beside it. An FP8 KV cache was dropped (tested on v0.26): the pool did not grow, it ran about 40% slower and it produced one bad reply.
- **Kokoro on the Xeon.** One line took 1.29 s on the card and 0.24 s on 16 CPU threads; 4 pipelines × 8 threads voice 8.6 lines a second, against 0.78 on the card. Writing and fitting a full film went from 134–151 s to 36–39 s.

How the one-card number moved in development (full film, card 0; card 1 had no model server, except in the fifth row, where its server was loaded but idle):

| One card, full film | Runs | Seconds per content minute | Card peak (MiB) | Over official subtitles |
|---|---:|---:|---:|---:|
| Stage I code, vLLM v0.26, Kokoro on the card (card 1 untouched, 44 MiB) | 1 | 38.4 | 26,930 | 2.4 s |
| vLLM v0.33.0 and the content canary; lines written one silence at a time | 5 | 34.6–36.5 | 26,326–26,566 | 2.24–2.68 s |
| + independent runs of silences written in parallel | 3 | 33.5–34.5 | not reported | 2.38–2.55 s |
| + Kokoro on the Xeon, 4 pipelines × 8 threads | 3 | 25.2–25.5 | 24,912–25,151 | not reported |
| + video stream copied, keyframes 16 at a time, shots beside the dialogue map, mix beside the verifier | 2 | 17.8–18.3 | 24,890–25,588 | 1.97–2.09 s |
| + each voice pipeline on a fixed thread, writing capped at 16, 32 requests at once (round 15) | 3 | 16.9–17.8 | 24,890–25,644 | 1.67–3.48 s |

Stage I promise for one card: ≤ 60 s per content minute; ≤ 30 GB, which is 28,610 MiB (we hold ourselves to 28,300 MiB, with speed and memory taken from the same run); and ≤ 0.25 s over the official subtitles per content minute, which is ≤ 3.06 s for this film. In the last row, one of the three runs (3.48 s) is over that subtitle promise; with the three serial runs of the same round, 3 of 6 were over. The Stage I estimate for the card was ≈ 28.5 GB.

Two cards in development (every row uses both cards):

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

In the session of the round-11 Rush and TP=2 rows, one Station on card 0 did the film at 18.4 s per content minute with the same code. That Rush was only 1.08–1.16 times as fast: its writing stage slowed when 32 runs of silences were written at once (we suspected PyTorch CPU thread teams competing). The TTS pool now drives each pipeline from its own fixed thread, and writing is capped at 16 runs. In round 14, with both changes, one Station did the film at 18.5 s per content minute at 16 requests at once. Rush in that round was 1.36–1.41 times as fast. For two films at once, two Stations were slightly faster than TP=2 (265 s against 278 s, one run each, in different sessions and builds). With two Stations, a broken server stops only its own Station's model; in a queue, that Station's calls move to the other card's server, which round 14 tried once with a server stopped mid-queue (0 films failed).

### Stage I results (laptop prototype)

Measured on an Apple M5 Max laptop for the Stage I submission. Demo content: *Tears of Steel* (Blender Foundation, CC BY 3.0). This film was also the development film: the prompts, filters and thresholds were tuned on it, so every number below is in-sample (the held-out film was first run on the tag; see [For judges](#for-judges)). The numbers below were produced by the code at the git tag `stage1-results`; later commits fix issues found in an audit (see Known limitations) and have not been re-measured on the laptop (the B70 runs use them).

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
² Each excerpt line was compared with the frame at its midpoint by the AI assistant during development, one frame per line, not under a prompt written in advance: [`eval/spotcheck_tears_of_steel_0-140.csv`](eval/spotcheck_tears_of_steel_0-140.csv). The tag's AI frame check used a prompt written in advance that judges each line against that one frame only, one independent call per line, on the B70 build, and did not pass (7 accurate, 5 minor, 4 wrong on this excerpt's 16 lines, row 2); the two are not like for like ([why they differ](#for-judges), under "Gates not passed"). Human describer review was the Stage II trial ([Trials](#trials)).
³ Obvious: an absurd detail appended to a finished line, or a character swapped. In-film: a noun, verb or character borrowed from another shot of the same film, or the line written for a neighbouring silence. The substitutes never appear in the shot facts, so these are still easier than real perception errors. The verifier checks each line against the facts of the shots on screen while it plays; perception errors already in those facts are left to the cast sheet and the human reviewer. The full-film rows cover the first 40 placed lines.
⁴ Every spoken line fits its silence. The one unplaced line in the full film read an on-screen quote containing "we", and the first-person rule wrongly held it back (a false positive since fixed: on-screen text read verbatim is now exempt).
⁵ The verifier's own flags on lines nobody corrupted. They are not all false alarms: the excerpt's single flag (AD015) is a real minor error in the frame check.

The Stage I sample outputs are replaced in this README by the [0–82 s sample recorded on the B70](samples/tears-of-steel-0-82/). They were removed from this branch on 1 December 2026 ([Amendment 6](docs/eval-protocol.md#amendment-6-after-the-tag-1-december-2026)). The Stage I code stays at the git tag `stage1-results`.

## Credits and licences

- Code: MIT, © 2026 Ted Chen. Built with AI coding assistance (Claude).
- *Tears of Steel* © Blender Foundation | mango.blender.org, licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The development film; the sample linked from this README uses only its first 82 seconds. Excerpts in `samples/` with GapCaster's synthetic description track mixed in are modified works and are not endorsed by the Blender Foundation. Score by Joram Letwory (www.tearsofsteel.org), heard as part of the CC BY 3.0 film; the separately released soundtrack files are CC BY-ND 3.0 and are not used. Official subtitles are used only for evaluation.
- *Spring* © Blender Foundation | cloud.blender.org/spring, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (the Wikimedia Commons copy). Clip B of the trial and one of the films of the 24-hour run.
- *Elephants Dream* (2006), by the Blender Foundation and the Netherlands Media Art Institute, licensed [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/): (c) copyright 2006, Blender Foundation / Netherlands Media Art Institute / www.elephantsdream.org. The held-out film.
- *Sintel* © copyright Blender Foundation | durian.blender.org, licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). A second film not used in development. Its result files are published with every number, time and mark, but the narration, shot-fact and dialogue text in them is withheld ([Withheld text](results/stage2-rc1/README.md#withheld-text)). No Sintel frame or audio appears in the video, the slides or this repository.
- Models: Qwen3.8-27B (Apache-2.0; on the B70, the RedHatAI INT4 W4A16 quantization), Whisper large-v3-turbo (MIT), Silero VAD (MIT), Kokoro-82M and Kokoro-82M-v1.1-zh (Apache-2.0). Voices are synthetic stock voices; no voice cloning. vLLM runs as a separate server and is not part of this repo.
- Libraries include MLX, mlx-vlm, mlx-audio, OpenVINO GenAI, PyTorch (BSD-3-Clause), PySceneDetect and spaCy. Kokoro's English G2P falls back to espeak-ng (GPL-3.0) for out-of-vocabulary words; the library comes in the espeakng-loader wheel that misaki[en] installs, is loaded at runtime, and is not redistributed by this repo. ffmpeg is called as a subprocess.

## Changes after the text freeze

The video link is added on 3 December 2026, after the README and slide text freeze at 12:00 on 2 December (protocol section 8.5). Six changes to this text come after the freeze: round 2's end time, now 16:00 on 3 December ([Amendment 8](docs/eval-protocol.md#amendment-8-round-2-extended-to-1500-on-3-december-3-december-2026) and [Amendment 9](docs/eval-protocol.md#amendment-9-round-2-extended-to-1600-on-3-december-3-december-2026)); the video link ([Amendment 6](docs/eval-protocol.md#amendment-6-after-the-tag-1-december-2026)); the trial numbers, added on 3 December ([Amendment 7](docs/eval-protocol.md#amendment-7-a-second-trial-round-23-december-2026), item 7); after 18:00 that day, the trial text revised for data quality, with clarity edits ([Amendment 10](docs/eval-protocol.md#amendment-10-data-quality-disclosure-after-round-2s-data-lock-3-december-2026), item 5); on 4 December, corrections from a final check, with no number changed: two links under Start here, a reproduction command and a test comment, the judges' guide's name, the trial's tense, and three slide details ([Amendment 11](docs/eval-protocol.md#amendment-11-corrections-after-a-final-check-4-december-2026)); and, later in the early hours of that day, corrections from a last check of the live submission, again with no result number changed: the trial's tense in two more places here and in the judges' guide, the B70 results and the architecture notes, the clip-B rule beside the counted-once rise, and two slide details ([Amendment 12](docs/eval-protocol.md#amendment-12-corrections-after-the-final-verification-4-december-2026)).
