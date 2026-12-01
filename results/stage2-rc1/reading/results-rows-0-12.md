# stage2-rc1 tag runs, rows 0–12 (25 Nov 2026, 09:07–11:43 Taipei)

The official, pre-registered tag matrix: `scripts/tag-runs.sh` with `REHEARSAL=0` on the tag `stage2-rc1`, commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`, every row of the tag table from 0 to 12 (row 13, the 24-hour run, is later and not part of this). App image `gapcaster-app:2` `sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4`; model server `vllm/vllm-openai-xpu:v0.33.0` `sha256:be3a9aea234be64ffc2816ac561c597e0f0b1f44a61a7f4912780e4d77450086`; checkpoint `RedHatAI/Qwen3.8-27B-INT4@e45c27e8f463817db788d141a73a3c235a0a7c0c`. The round started 2026-11-25T01:07:55Z and ended 2026-11-25T03:43:27Z (UTC; 09:07:55–11:43:27 Taipei).

- **The harness:** 32 attempts in `attempts.tsv`, 32 with exit 0, 32 counted; 0 void lines, and the void check found no void attempt. Every logged command is the same within its row and carries the flags of the tag table (checked here; extract-A also checked each against the command the tagged script writes). Every `tag-run.json` and every certificate names the commit, image and checkpoint above, and every `tag-exit` equals the exit code logged in `attempts.tsv`.
- **Settings fixed by the tag** (`tag-round-20261125T010755Z.json`): idle periods 600 s, offline stop at 120 s, retry cap 3, Station concurrency 32, queue concurrency 16, GPU compiler cache kept on the host (4.7M before row 0), CPU sets `server0 0-15/0,1 ccl 15; server1 86-101/2,3 ccl 101; job0 16-85,188-257/0,1; job1 102-171,274-343/2,3`.
- **One-card evidence:** the preferred device-node evidence of section 3.6, as Amendment 4 records it: `/dev/dri/card1 /dev/dri/renderD128 (PCI 0000:17:00.0, NUMA node 0); Station containers run without --privileged`. The fallback checks were recorded as well. The evidence concerns device nodes only: `/sys` is mounted read-only and lists both cards (A4 l.712).
- **How to read it.** Values were read afterwards from the round's records (`RND` = `stage2/runs/b70-records/stage2-rc1`), by two independent readers whose readings were reconciled against the raw files (`reconcile-log.md`). Every number below is in `results-rows-0-12.json` with its source file and the protocol line that defines it. EP = `eval-protocol.md` at the tag, HP = `heldout-protocol.md` at the tag, A4 = Amendment 4 (branch `stage2`, lines 694–761).
- **Conventions.** Speed is per job with the model server resident and excludes the injected-error test (EP l.33–34, l.113–117). "Wall" is the start-to-exit time of the `gapcaster run` (or `gapcaster queue`) process as logged (EP l.196), not the `docker run` time in `attempts.tsv`, which is 1.18–6.61 s longer. A number that includes the injected-error test is marked *test included*. Single runs (rows 0, 4, 6, 12 and the row-5 baseline) are *exploratory* and get no set check (EP l.154). Two-card numbers are marked *two cards* and never stand for one card (EP l.175).

**In short** (each line one configuration; details and sources below):

- Station row (row 3, one card, 5 runs, median (range)): **18.5 (16.9–18.8) s per content minute**, card 0 **25,726.6 (25,656.4–25,726.6) MiB**; the 60-second and 30 GB promises met in 5 of 5 runs; 0.199 (0.132–0.236) s over the official subtitles per content minute, inside 0.25 in 5 of 5. Verifier: easy 40/40 in 5 of 5; hard 37 (33–38) of 40 caught (missed 3 (2–7)); attribute 15 (13–17) caught of 15 (13–18) planted (missed 0 (0–1)), catch rate 1.000 (0.941–1.000) (computed).
- Row 0, end to end (one card, exploratory): 301.8 s from the server's start to the job's exit.
- Rush (two cards): wall-time ratio to the Station 0.760, test included in both: reported at its measured ratio.
- Bilingual (two cards): R = 1.463, above 1.15; Bilingual-to-Station ratio 1.095.
- Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards); scaling efficiency 0.9894.
- Queue (two cards): 12 of 12 films done; one station taken offline mid-queue; work moved to the other; 0 jobs failed.
- Offline check (row 12): 0 packets to non-local destinations and 0 external DNS queries.
- Gates: every set (rows 2, 3, 5-ED, 8 with the test, 11) passes the hard and attribute set checks. 18 per-run gates are not passed: the shot-facts gate in 16 film-runs, the excerpt subtitle gate in row2-a3 (0.59 s) and the hard-set gate in row5-ed-a14 (32/40). Frame check pending for row2-a2 and row5-ed-a12, and pending with the scope open for row0-a1 and row3-a5 (EP l.257 does not settle which is "the first counted full Tears of Steel Station run"); not checked for every other run.
- Held out (Elephants Dream; row5-ed-a12, a13, a14): 20.6 (20.5–20.7) s per content minute; hard set 103 of 120 as a set (exactly the limit).
- Sintel (row6-a16; a second film not used in development; exploratory, 1 run): 1.379 s over the official subtitles per content minute, over the 0.25 s promise.

## The attempts

| # | run | start (UTC) | exit | class | process wall s | docker-run wall s |
|---|---|---|---|---|---|---|
| 1 | row0-a1 | 2026-11-25T01:09:14Z | 0 | counted | 226.51 | 228.0 |
| 2 | row2-a2 | 2026-11-25T01:23:08Z | 0 | counted | 81.92 | 83.2 |
| 3 | row2-a3 | 2026-11-25T01:24:36Z | 0 | counted | 78.70 | 79.9 |
| 4 | row2-a4 | 2026-11-25T01:26:01Z | 0 | counted | 78.98 | 80.2 |
| 5 | row3-a5 | 2026-11-25T01:27:27Z | 0 | counted | 241.01 | 242.2 |
| 6 | row3-a6 | 2026-11-25T01:31:34Z | 0 | counted | 261.51 | 262.7 |
| 7 | row3-a7 | 2026-11-25T01:36:01Z | 0 | counted | 266.70 | 267.9 |
| 8 | row3-a8 | 2026-11-25T01:40:34Z | 0 | counted | 265.40 | 266.6 |
| 9 | row3-a9 | 2026-11-25T01:45:05Z | 0 | counted | 250.12 | 251.3 |
| 10 | row4-excerpt-a10 | 2026-11-25T01:49:22Z | 0 | counted | 82.34 | 83.6 |
| 11 | row4-full-a11 | 2026-11-25T01:50:51Z | 0 | counted | 290.00 | 291.2 |
| 12 | row5-ed-a12 | 2026-11-25T01:55:49Z | 0 | counted | 257.12 | 258.3 |
| 13 | row5-ed-a13 | 2026-11-25T02:00:12Z | 0 | counted | 260.36 | 261.6 |
| 14 | row5-ed-a14 | 2026-11-25T02:04:38Z | 0 | counted | 257.49 | 258.7 |
| 15 | row5-baseline-a15 | 2026-11-25T02:09:01Z | 0 | counted | 291.21 | 292.4 |
| 16 | row6-a16 | 2026-11-25T02:14:01Z | 0 | counted | 311.06 | 312.3 |
| 17 | row8-inject-a17 | 2026-11-25T02:30:29Z | 0 | counted | 200.65 | 202.0 |
| 18 | row8-inject-a18 | 2026-11-25T02:33:53Z | 0 | counted | 189.44 | 190.8 |
| 19 | row8-inject-a19 | 2026-11-25T02:37:06Z | 0 | counted | 198.63 | 199.9 |
| 20 | row8-noinject-a20 | 2026-11-25T02:40:28Z | 0 | counted | 169.49 | 171.0 |
| 21 | row8-noinject-a21 | 2026-11-25T02:43:21Z | 0 | counted | 173.33 | 174.8 |
| 22 | row8-noinject-a22 | 2026-11-25T02:46:18Z | 0 | counted | 165.67 | 167.2 |
| 23 | row9-a23 | 2026-11-25T02:49:09Z | 0 | counted | 252.25 | 253.9 |
| 24 | row9-a24 | 2026-11-25T02:53:25Z | 0 | counted | 247.72 | 249.4 |
| 25 | row9-a25 | 2026-11-25T02:57:36Z | 0 | counted | 248.12 | 249.7 |
| 26 | row10-a26 | 2026-11-25T03:01:49Z | 0 | counted | 455.92 | 458.0 |
| 27 | row10-a27 | 2026-11-25T03:09:30Z | 0 | counted | 460.26 | 462.1 |
| 28 | row10-a28 | 2026-11-25T03:17:15Z | 0 | counted | 499.10 | 500.9 |
| 29 | row11-a29 | 2026-11-25T03:27:20Z | 0 | counted | 222.62 | 224.0 |
| 30 | row11-a30 | 2026-11-25T03:31:05Z | 0 | counted | 212.71 | 214.0 |
| 31 | row11-a31 | 2026-11-25T03:34:40Z | 0 | counted | 209.51 | 210.7 |
| 32 | row12-a32 | 2026-11-25T03:39:34Z | 0 | counted | 214.99 | 221.6 |

## Row by row

### Row 0: Station, end to end (one card; exploratory)

- **End to end:** 301.8 s from the model server's start to the job's exit (`tag-end-to-end.json`; 301.76 s recomputed from its two epochs), with 4.7M in the GPU compiler cache. The server was healthy after 72 s, and the job process started 75.26 s after the server's start. The job process itself ran 226.51 s (process wall, no test).
- **The film itself:** 18.4 s per content minute (processing 224.7 s of 734.2 s of content). Computed here, not a protocol number: 24.66 s per content minute end to end.
- **Card memory:** card 0 peaked at 24,888.4 MiB, the same over the whole end-to-end window (server start included, from `card0.csv`) as over the job; card 1 44.1 MiB.
- **Draft:** 70 lines placed, 70/70 fit; 2 drafts dropped as repeats of a recent line. 0.0 s over detected dialogue; 3.02 s over the official subtitles, 0.247 s per content minute, inside the 0.25 s promise. Shot facts 129/130 parsed (S128, the end credits, did not parse: the shot-facts gate is **not passed**). No `--inject`.
- **Energy:** cards and CPU packages 2.411 Wh per content minute (net 0.838); card 0 alone 0.920. No injected-error test in this row.

### Row 1: Station, model server loaded and idle (600 s)

- 305.9 W for both cards and both CPU packages (card 0 97.0 W, card 1 53.8 W with its server stopped, CPU packages 155.1 W); DRAM 18.2 W, not in the headline. Card 1 at 44.1 MiB in all 599 samples: the idle level used for the one-card checks. Coverage: cards 1.0, RAPL 0.999.

### Row 2: the excerpt (0–140 s), 3 runs, `--inject 20` (one card)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row2-a2 | 30.1 | 81.92 | 25,658.3 | 44.1 | 16 placed, 16/16 fit | 2 | 0.00 | 0.40 (0.171) | 25/25 | 4.495 (1.513); 1.672 |
| row2-a3 | 28.7 | 78.70 | 25,658.5 | 44.1 | 17 placed, 17/17 fit | 1 | 0.00 | 0.59 (0.253) | 25/25 | 4.355 (1.489); 1.601 |
| row2-a4 | 29.0 | 78.98 | 25,658.6 | 44.1 | 16 placed, 16/16 fit | 2 | 0.00 | 0.40 (0.171) | 25/25 | 4.319 (1.442); 1.591 |

| run | easy | hard (by kind) | attribute (by kind) | clean lines flagged | missing verdicts | earlier threshold hard / attribute |
|---|---|---|---|---|---|---|
| row2-a2 | 16/16 | 14/16, m(16)=4 (noun 3/3, verb 1/3, character 1/1, neighbour 9/9) | 6/6, m(6)=1 (colour 2/2, count 0/0, side 0/0, posture 4/4) | 1 of 16 | 0 | not met / met |
| row2-a3 | 17/17 | 14/17, m(17)=4 (noun 2/3, verb 2/4, character 1/1, neighbour 9/9) | 6/6, m(6)=1 (colour 2/2, count 0/0, side 0/0, posture 4/4) | 0 of 17 | 0 | not met / met |
| row2-a4 | 16/16 | 16/16, m(16)=4 (noun 3/3, verb 3/3, character 1/1, neighbour 9/9) | 7/7, m(7)=2 (colour 3/3, count 0/0, side 0/0, posture 4/4) | 1 of 16 | 0 | met / met |

- Medians (range): 29.0 (28.7–30.1) s per content minute; card 0 25,658.5 (25,658.3–25,658.6) MiB; 0.40 (0.40–0.59) s over the official subtitles. Energy, test included: 4.355 (4.319–4.495) Wh per content minute. Process walls, test included: 78.98 (78.70–81.92) s.
- The excerpt subtitle gate (at most 0.4 s) was met in 2 of 3: row2-a3 had 0.59 s. Clean lines flagged 1, 0 and 1, within the excerpt's false-alarm gate (at most 1) in 3 of 3.
- **Set check (EP l.155, l.243):** hard 44 of 49 caught, 5 missed against m(49) = 8 (at least 41 caught): **passed**; attribute 19 of 19, 0 missed against m(19) = 3: **passed**; easy 49 of 49. Runs meeting the earlier threshold (planted − 1): hard 1 of 3, attribute 3 of 3.

### Row 3: the full film, 5 runs, `--inject 40`: the headline Station row (one card)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row3-a5 | 16.9 | 241.01 | 25,656.4 | 44.1 | 66 placed, 66/66 fit | 3 | 0.00 | 2.43 (0.199) | 130/130 | 2.585 (0.912); 1.010 |
| row3-a6 | 18.5 | 261.51 | 25,726.6 | 44.1 | 66 placed, 66/66 fit | 3 | 0.00 | 2.89 (0.236) | 130/130 | 2.812 (0.996); 1.083 |
| row3-a7 | 18.8 | 266.70 | 25,726.6 | 44.1 | 66 placed, 66/66 fit | 3 | 0.00 | 1.62 (0.132) | 130/130 | 2.855 (1.003); 1.097 |
| row3-a8 | 18.8 | 265.40 | 25,726.6 | 44.1 | 65 placed, 65/65 fit | 8 | 0.00 | 1.91 (0.156) | 130/130 | 2.838 (0.996); 1.097 |
| row3-a9 | 17.5 | 250.12 | 25,726.6 | 44.1 | 68 placed, 68/68 fit | 2 | 0.00 | 2.46 (0.201) | 128/130 | 2.678 (0.941); 1.041 |

| run | easy | hard (by kind) | attribute (by kind) | clean lines flagged | missing verdicts | earlier threshold hard / attribute |
|---|---|---|---|---|---|---|
| row3-a5 | 40/40 | 38/40, m(40)=7 (noun 9/9, verb 6/7, character 8/8, neighbour 15/16) | 13/13, m(13)=2 (colour 9/9, count 0/0, side 0/0, posture 4/4) | 3 of 40 | 0 | not met / met |
| row3-a6 | 40/40 | 37/40, m(40)=7 (noun 9/9, verb 5/7, character 7/7, neighbour 16/17) | 15/15, m(15)=3 (colour 9/9, count 0/0, side 0/0, posture 6/6) | 4 of 40 | 0 | not met / met |
| row3-a7 | 40/40 | 35/40, m(40)=7 (noun 8/9, verb 5/8, character 3/3, neighbour 19/20) | 17/18, m(18)=3 (colour 9/10, count 0/0, side 0/0, posture 8/8) | 2 of 40 | 0 | not met / met |
| row3-a8 | 40/40 | 33/40, m(40)=7 (noun 4/9, verb 8/10, character 4/4, neighbour 17/17) | 14/14, m(14)=2 (colour 6/6, count 1/1, side 1/1, posture 6/6) | 3 of 40 | 0 | not met / met |
| row3-a9 | 40/40 | 38/40, m(40)=7 (noun 9/9, verb 6/8, character 7/7, neighbour 16/16) | 16/17, m(17)=3 (colour 9/10, count 0/0, side 0/0, posture 7/7) | 2 of 40 | 0 | not met / met |

- Medians (range) over the five runs: **18.5 (16.9–18.8) s per content minute**; card 0 **25,726.6 (25,656.4–25,726.6) MiB**; card 1 44.1 (44.1–44.1) MiB; 66 (65–68) lines placed; **2.43 (1.62–2.89) s over the official subtitles** (0.199 (0.132–0.236) s per content minute). Energy, test included: 2.812 (2.585–2.855) Wh per content minute for both cards and both CPU packages (net 0.996 (0.912–1.003); card 0 alone 1.083 (1.010–1.097)). Process walls, test included: 261.51 (241.01–266.70) s.
- **Verifier, median (range) over the five runs** (EP l.130, l.320): easy **40 of 40** caught (40/40 in 5 of 5); hard **37 (33–38) of 40** caught, missed 3 (2–7), catch rate 0.925 (0.825–0.950); attribute **15 (13–17) caught of 15 (13–18) planted**, missed 0 (0–1), catch rate 1.000 (0.941–1.000); clean lines flagged 3 (2–4) of 40 (reported, not gated, EP l.258); missing verdicts 0. Catch rates are computed here as caught / planted (`script.json` stores them rounded to 2 decimals); the attribute set plants a different number in each run, so its rate is given beside the counts.
- Every placed line fit and 0.0 s overlapped detected dialogue in all five; every shot's facts parsed in four (row3-a9: S072 and S118 did not parse). Clean lines flagged: 3, 4, 2, 3 and 2 of 40 (reported, not gated on full films, EP l.258). row3-a8 dropped 8 drafts as repeats (the others 2–3).
- **Set check:** hard 181 of 200 caught, 19 missed against m(200) = 26 (at least 174 caught): **passed**; attribute 75 of 77, 2 missed against m(77) = 8: **passed**; easy 200 of 200. Runs meeting the earlier threshold (planted − 1): hard 0 of 5, attribute 5 of 5.
- The single-card promises are judged on this row; see "Single-card promises" below.

### Row 4: the model-only baseline, excerpt and full film (one card; exploratory; reported against the gates, not gated)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row4-excerpt-a10 | 30.1 | 82.34 | 25,727.1 | 44.1 | 18 placed, 15/18 fit | 0 | 0.00 | 0.59 (0.253) | 25/25 | 4.555 (1.558); 1.694 |
| row4-full-a11 | 20.8 | 290.00 | 25,727.2 | 44.1 | 70 placed, 67/70 fit | 0 | 0.05 | 2.41 (0.197) | 130/130 | 3.107 (1.093); 1.201 |

| run | easy | hard (by kind) | attribute (by kind) | clean lines flagged | missing verdicts | earlier threshold hard / attribute |
|---|---|---|---|---|---|---|
| row4-excerpt-a10 | 18/18 | 13/18, m(18)=4 (noun 3/4, verb 1/4, character 0/0, neighbour 9/10) | 6/6, m(6)=1 (colour 2/2, count 0/0, side 0/0, posture 4/4) | 0 of 18 | 0 | not met / met |
| row4-full-a11 | 40/40 | 36/40, m(40)=7 (noun 10/10, verb 6/9, character 5/5, neighbour 15/16) | 14/14, m(14)=2 (colour 7/7, count 0/0, side 0/0, posture 7/7) | 4 of 40 | 0 | not met / met |

Side by side (EP l.344–348):

| | lines placed | lines over their silence | seconds over | over detected dialogue s | over subtitles s | per cmin |
|---|---|---|---|---|---|---|
| baseline, excerpt (row4-excerpt-a10) | 18 | 3 | 0.93 | 0.00 | 0.59 | 0.253 |
| row 2, median of 3 | 16 | 0 | 0.00 | 0.00 | 0.40 | 0.171 |
| baseline, full film (row4-full-a11) | 70 | 3 | 1.06 | 0.05 | 2.41 | 0.197 |
| row 3, median of 5 | 66 | 0 | 0.00 | 0.00 | 2.43 | 0.199 |

- The clear difference is the overruns (3 lines on the excerpt, 3 on the full film, against 0) and, on the full film, 0.05 s over detected dialogue against 0.0. On subtitle overlap the full-film baseline (2.41 s) lies inside row 3's range (1.62–2.89 s) and the excerpt baseline (0.59 s) equals row 2's worst run, so no advantage on subtitle overlap is claimed.
- On the full film, 4 placed lines carry the status `overflow` and the flag "overflows its silence by …", while `overflow_lines` is 3 and the certificate counts 67 of 70 placed lines as fitting. The fourth line, AD059, has duration 1.13 s and room 1.13 s as stored: the status compares unrounded values, the metric compares the stored, rounded ones (`pipeline.py` at the tag, l.289–297 and l.637). The metric (3 lines, 1.06 s) is reported.
- Injected errors, test included: excerpt easy 18/18, hard 13/18 (5 missed against m(18) = 4: would not pass), attribute 6/6; full film easy 40/40, hard 36/40, attribute 14/14.

### Row 5: Elephants Dream ×3, then its model-only baseline (one card; held out)

Reported in full under "Elephants Dream (held out) and Sintel" below, as heldout-protocol section 5 asks. In short: 20.6 (20.5–20.7) s per content minute (median, range); card 0 25,776.9 (25,776.4–25,776.9) MiB; every placed line fit and 0.0 s over detected dialogue in all three; hard set 103 of 120 as a set, exactly at the limit, with row5-ed-a14 not passing on its own (32/40).

### Row 6: Sintel ×1 (one card; exploratory; a second film not used in development)

Not a held-out number: HP l.178 keeps that label for the three Elephants Dream runs and their baseline; EP l.22 and HP l.161 call Sintel a second film not used in development. Reported in full under "Elephants Dream (held out) and Sintel" below, with the items of heldout-protocol section 5 (HP l.173). In short: 18.5 s per content minute. Over the official subtitles: 20.41 s, 1.379 s per content minute, over the 0.25 s promise.

### Row 7: both model servers loaded and idle (600 s; two cards)

- 358.5 W for both cards and both CPU packages (card 0 97.0 W, card 1 95.6 W, CPU packages 165.9 W); DRAM 19.9 W apart. Card 1's server was healthy after 73 s (`summary.txt`).

### Row 8: Rush on the full film, 3 with `--inject 40` and 3 without (two cards)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row8-inject-a17 | 14.4 | 200.65 | 25,727.7 | 24,462.3 | 69 placed, 69/69 fit | 4 | 0.00 | 1.73 (0.141) | 128/130 | 2.540 (0.906); 0.752 |
| row8-inject-a18 | 13.5 | 189.44 | 25,727.7 | 24,462.7 | 70 placed, 70/70 fit | 3 | 0.00 | 3.02 (0.247) | 129/130 | 2.412 (0.871); 0.702 |
| row8-inject-a19 | 14.1 | 198.63 | 25,725.5 | 24,462.7 | 64 placed, 64/64 fit | 5 | 0.00 | 1.78 (0.145) | 130/130 | 2.507 (0.891); 0.719 |

| run | easy | hard (by kind) | attribute (by kind) | clean lines flagged | missing verdicts | earlier threshold hard / attribute |
|---|---|---|---|---|---|---|
| row8-inject-a17 | 40/40 | 39/40, m(40)=7 (noun 10/10, verb 8/9, character 5/5, neighbour 16/16) | 14/15, m(15)=3 (colour 6/7, count 1/1, side 0/0, posture 7/7) | 3 of 40 | 0 | met / met |
| row8-inject-a18 | 40/40 | 37/40, m(40)=7 (noun 8/10, verb 6/7, character 7/7, neighbour 16/16) | 14/15, m(15)=3 (colour 7/8, count 0/0, side 0/0, posture 7/7) | 3 of 40 | 0 | not met / met |
| row8-inject-a19 | 40/40 | 37/40, m(40)=7 (noun 8/8, verb 6/9, character 4/4, neighbour 19/19) | 13/14, m(14)=2 (colour 8/9, count 1/1, side 0/0, posture 4/4) | 2 of 40 | 0 | not met / met |

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row8-noinject-a20 | 13.7 | 169.49 | 25,725.5 | 24,462.7 | 67 placed, 67/67 fit | 2 | 0.00 | 2.27 (0.185) | 130/130 | 2.157 (0.778); 0.628 |
| row8-noinject-a21 | 14.0 | 173.33 | 25,727.7 | 24,462.7 | 70 placed, 70/70 fit | 1 | 0.00 | 3.23 (0.264) | 129/130 | 2.197 (0.787); 0.642 |
| row8-noinject-a22 | 13.4 | 165.67 | 25,727.7 | 24,462.7 | 66 placed, 66/66 fit | 3 | 0.00 | 2.67 (0.218) | 130/130 | 2.108 (0.759); 0.608 |

- With the test (two cards): 14.1 (13.5–14.4) s per content minute. Process walls, test included: 198.63 (189.44–200.65) s. Energy, test included: 2.507 (2.412–2.540) Wh per content minute.
- Without the test (two cards): 13.7 (13.4–14.0) s per content minute. Process walls: 169.49 (165.67–173.33) s. Energy: 2.157 (2.108–2.197) Wh per content minute.
- Calls were spread over both servers (row8-inject-a17's draft: 161 and 136 calls). Card 0 peaked at 25,727.7 MiB and card 1 at 24,462.7 MiB at most.
- row8-noinject-a21 overlapped the official subtitles by 3.23 s (0.264 s per content minute), over the full-film promise.
- **Set check (with the test):** hard 113 of 120 caught, 7 missed against m(120) = 17 (at least 103 caught): **passed**; attribute 41 of 44, 3 missed against m(44) = 5: **passed**; easy 120 of 120. Runs meeting the earlier threshold (planted − 1): hard 1 of 3, attribute 3 of 3.

### Row 9: Bilingual ×3 (`enqueue --bilingual`, no `--inject`; two cards)

| queue | wall_seconds | process wall s | films done / failed | card 0 / card 1 peak MiB | Wh per content minute of the film, two languages (net) |
|---|---|---|---|---|---|
| row9-a23 | 252.2 | 252.25 | 2 / 0 | 25,727.7 / 24,472.0 | 3.139 (1.086) |
| row9-a24 | 247.6 | 247.72 | 2 / 0 | 25,727.7 / 24,472.0 | 3.078 (1.063) |
| row9-a25 | 248.0 | 248.12 | 2 / 0 | 25,727.7 / 24,472.1 | 3.069 (1.050) |

| job | card | queue seconds | s/cmin | lines | left to the describer | over subtitles s (per cmin) | shot facts |
|---|---|---|---|---|---|---|---|
| row9-a23/tos.1-en | 0 | 228.1 | 18.5 | 67 lines, 67 placed, 67/67 fit | 0 | 2.66 (0.217) | 130/130 |
| row9-a23/tos.2-zh-TW | 1 | 250.3 | 20.3 † | 56 lines, 54 placed, 54/54 fit | 2 | 2.14 (0.175) | 130/130 |
| row9-a24/tos.1-en | 0 | 221.6 | 18.0 | 68 lines, 68 placed, 68/68 fit | 0 | 1.97 (0.161) | 129/130 |
| row9-a24/tos.2-zh-TW | 1 | 246.3 | 19.9 † | 60 lines, 59 placed, 59/59 fit | 1 | 2.02 (0.165) | 129/130 |
| row9-a25/tos.1-en | 0 | 222.0 | 18.0 | 69 lines, 69 placed, 69/69 fit | 0 | 2.10 (0.172) | 129/130 |
| row9-a25/tos.2-zh-TW | 1 | 247.5 | 20.0 † | 58 lines, 57 placed, 57/57 fit | 1 | 2.34 (0.191) | 129/130 |

† The Traditional Chinese jobs' `processing_seconds` and s/cmin include their wait for the English reading (`reuse_wait`): `pipeline.run` starts its timer before the wait (`pipeline.py` at the tag, l.491, l.497, l.626). They are not processing speeds comparable with the other jobs.

- Medians (range) over the three queues (EP l.131; two cards): `wall_seconds` 248.0 (247.6–252.2) s. English job 18.0 (18.0–18.5) s per content minute. Traditional Chinese job 20.0 (19.9–20.3) s per content minute, wait included. Energy, per content minute of the film for two languages: 3.078 (3.069–3.139) Wh (net 1.063 (1.050–1.086)).
- Both languages finished in every queue (2 of 2 done, 0 failed). The Traditional Chinese jobs waited 162.02, 160.02, 162.02 s for the English reading (`reuse_wait`) and reuse its shot facts, which are identical to the English job's in all three queues; their shot-facts results are therefore not independent of the English job's.
- Each job ran at 16 requests at once (`settings.concurrency`, the queue's setting), with its own Station's server first and the other as its second base URL (`settings.llm_base_url`).
- `queue_summary.json` counts the film once per language (1,468.4 content seconds; 5.82, 5.93 and 5.92 content minutes per wall minute); energy is per content minute of the film, once (EP l.219).

### Row 10: queue of 4 full films ×3, no `--inject`; a Station taken offline in the third (two cards)

| queue | films done / failed | wall_seconds | content minutes per wall minute | card 0 peak MiB | card 1 peak (lowest) MiB | Wh/cmin (net) |
|---|---|---|---|---|---|---|
| row10-a26 | 4 / 0 | 455.8 | 6.44 | 25,727.7 | 25,652.9 (24,462.7) | 1.593 (0.665) |
| row10-a27 | 4 / 0 | 460.2 | 6.38 | 25,727.7 | 25,720.9 (24,462.7) | 1.602 (0.666) |
| row10-a28 | 4 / 0 | 499.0 | 5.89 | 25,727.7 | 26,062.8 (167.4) | 1.694 (0.679) |

| film | card | mode | queue seconds | s/cmin | lines | over subtitles s (per cmin) | shot facts | calls moved to the other server |
|---|---|---|---|---|---|---|---|---|
| row10-a26/f1 | 0 | station | 228.9 | 18.6 | 70 placed, 70/70 fit | 2.95 (0.241) | 130/130 | 0 |
| row10-a26/f2 | 1 | station | 230.1 | 18.7 | 68 placed, 68/68 fit | 2.56 (0.209) | 130/130 | 0 |
| row10-a26/f3 | 0 | station | 226.7 | 18.4 | 66 placed, 66/66 fit | 1.97 (0.161) | 130/130 | 0 |
| row10-a26/f4 | 1 | station | 223.7 | 18.1 | 64 placed, 64/64 fit | 2.30 (0.188) | 130/130 | 0 |
| row10-a27/f1 | 0 | station | 229.6 | 18.6 | 68 placed, 68/68 fit | 2.95 (0.241) | 130/130 | 0 |
| row10-a27/f2 | 1 | station | 232.5 | 18.9 | 64 placed, 64/64 fit | 1.83 (0.150) | 130/130 | 0 |
| row10-a27/f3 | 0 | station | 228.7 | 18.5 | 67 placed, 67/67 fit | 1.97 (0.161) | 130/130 | 0 |
| row10-a27/f4 | 1 | station | 217.7 | 17.7 | 71 placed, 71/71 fit | 2.44 (0.199) | 129/130 | 0 |
| row10-a28/f1 | 0 | station | 273.7 | 22.2 | 70 placed, 70/70 fit | 2.02 (0.165) | 129/130 | 0 |
| row10-a28/f2 | 1 | station | 263.0 | 21.3 | 69 placed, 69/69 fit | 2.60 (0.212) | 130/130 | 17 |
| row10-a28/f3 | 1 | station | 230.0 | 18.7 | 68 placed, 68/68 fit | 1.92 (0.157) | 129/130 | 0 |
| row10-a28/f4 | 0 | station | 223.8 | 18.2 | 66 placed, 66/66 fit | 2.02 (0.165) | 130/130 | 0 |

- Medians (range) over the three queues (EP l.121, l.131; two cards): `content_minutes_per_wall_minute` 6.38 (5.89–6.44); `wall_seconds` 460.2 (455.8–499.0) s. Per film, 18.6 (17.7–22.2) s per content minute (12 films). Energy: 1.602 (1.593–1.694) Wh per content minute (net 0.666 (0.665–0.679)).
- **The Station taken offline (row10-a28):** `2026-11-25T03:19:15Z docker stop gc-vllm-1` (whole seconds), 119.4 s after the attempt's `docker run` started and 118.0 s after the queue process started; the harness's 120 s timer starts just before the `docker run` (tag-runs.sh l.496). Card 1's watchdog: HTTP 500 at 03:19:18, container exited at 03:19:49, started again, "healthy again after 51 s" at 03:20:40, probe OK at 03:20:52.
- f2, card 1's film at the time, benched its own server twice and sent 75 of its 293 calls to card 0's server, 17 of them moved after an error; 0 server recoveries, 0 canary rejections; it ran as `station` and exited 0. f1 on card 0 took 273.7 s in the queue log, against 228.9 and 229.6 s in the other two queues. Its processing came to 22.2 s per content minute. Card 1 fell to 167.4 MiB while its server was down and then peaked at 26,062.8 MiB. **One station taken offline mid-queue; work moved to the other; 0 jobs failed.**
- Over the three queues: 12 of 12 films done, 0 failed. Card peaks against 28,610 MiB (internal line 28,300 MiB): card 0 at most 25,727.7 MiB, card 1 at most 26,062.8 MiB, both below both lines (EP l.149). Per-film card peaks inside a queue are not in the records.

### Row 11: TP=2, 3 runs, `--inject 40` (comparison row; two cards)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row11-a29 | 15.9 | 222.62 | 26,737.1 | 25,661.1 | 67 placed, 67/67 fit | 1 | 0.00 | 2.03 (0.166) | 130/130 | 2.790 (–); 0.781 |
| row11-a30 | 15.1 | 212.71 | 27,384.1 | 25,661.7 | 71 placed, 71/71 fit | 1 | 0.00 | 2.03 (0.166) | 129/130 | 2.708 (–); 0.766 |
| row11-a31 | 14.8 | 209.51 | 27,384.6 | 25,661.7 | 71 placed, 71/71 fit | 3 | 0.00 | 2.74 (0.224) | 129/130 | 2.675 (–); 0.756 |

| run | easy | hard (by kind) | attribute (by kind) | clean lines flagged | missing verdicts | earlier threshold hard / attribute |
|---|---|---|---|---|---|---|
| row11-a29 | 40/40 | 37/40, m(40)=7 (noun 8/8, verb 7/9, character 7/7, neighbour 15/16) | 14/15, m(15)=3 (colour 6/7, count 0/0, side 0/0, posture 8/8) | 2 of 40 | 0 | not met / met |
| row11-a30 | 40/40 | 37/40, m(40)=7 (noun 9/9, verb 5/8, character 8/8, neighbour 15/15) | 16/17, m(17)=3 (colour 10/11, count 0/0, side 0/0, posture 6/6) | 5 of 40 | 0 | not met / met |
| row11-a31 | 40/40 | 36/40, m(40)=7 (noun 8/8, verb 5/9, character 7/7, neighbour 16/16) | 13/14, m(14)=2 (colour 5/6, count 0/0, side 0/0, posture 8/8) | 2 of 40 | 0 | not met / met |

- 15.1 (14.8–15.9) s per content minute. Process walls, test included: 212.71 (209.51–222.62) s. Energy, test included: 2.708 (2.675–2.790) Wh per content minute (no idle row for TP=2, so no net figure, EP l.220).
- Server: `tensor_parallel_size` 2 and prefix caching off (vLLM start line), privileged with all of `/dev/dri`, healthy after 98 s; job concurrency 32, as in rows 3 and 8 (EP l.202). Card 0 peaked at 27,384.1 (26,737.1–27,384.6) MiB, the round's highest sample, 915.4 MiB under the internal line; a two-card configuration, not a single-card number.
- **Set check:** hard 110 of 120 caught, 10 missed against m(120) = 17 (at least 103 caught): **passed**; attribute 43 of 46, 3 missed against m(46) = 5: **passed**; easy 120 of 120. Runs meeting the earlier threshold (planted − 1): hard 0 of 3, attribute 3 of 3.

### Row 12: offline check with packet capture (one card; exploratory)

| run | s/cmin | process wall s | card 0 peak MiB | card 1 peak MiB | lines | repeats dropped | over detected dialogue s | over subtitles s (per cmin) | shot facts | Wh/cmin (net); card 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| row12-a32 | 17.4 | 214.99 | 24,858.0 | 44.1 | 66 placed, 66/66 fit | 3 | 0.00 | 2.10 (0.172) | 130/130 | 2.453 (0.960, computed); 0.842 |

- Job and server on the internal network `gc-offline`, both with only card 0's two device nodes and no `--privileged`; the job sets no offline variable (and no `HF_ENDPOINT`, unlike the other rows). Exit 0; the device check passed.
- Outside-reachability probe before the captures: blocked https://huggingface.co URLError; blocked https://pypi.org URLError; blocked http://1.1.1.1 URLError.
  - `tag-bridge.pcap`: 4412 packets (4402 IP), 0 to non-local destinations, DNS none, 0 undecodable DNS packets.
  - `tag-ns-vllm.pcap`: 4495 packets (4486 IP), 0 to non-local destinations, DNS none, 0 undecodable DNS packets.
  - `tag-ns-job.pcap`: 5540 packets (5534 IP), 0 to non-local destinations, DNS {"gc-vllm-off (type 1)": 281, "gc-vllm-off (type 28)": 281}, 0 undecodable DNS packets.
- **0 packets to non-local destinations and 0 external DNS queries were observed from the GapCaster and vLLM containers during the offline-check run row12-a32** (the only name asked for is the server's container name, `gc-vllm-off`). The claim is made for this run only, never for the host-network runs (EP l.230).
- Card 1 drew 94.4 W on average during this run (93.28–95.29 W) with no model loaded (44.1 MiB), against 53.8–54.0 W in rows 0–6: it stayed at its loaded-idle power after the TP=2 server was removed. That adds about 0.197 Wh per content minute of card-1 energy to row 12's 2.453 (computed).
- **Net energy, computed here:** `energy.json` has none for row 12, because the tagged script passes it no idle phase (tag-runs.sh l.532), while EP l.220 withholds a net figure only from TP=2. With `energy.py`'s own formula (l.155–158; checked here: it reproduces the stored net figure in 28 of 28 phases with a stored net figure) and row 1's idle draw: (108052 − 305.9 × 215.0) / 3600 / (734.2 / 60) = **0.960 Wh per content minute** (card 0 net 0.369). Card 1 drew 94.4 W here against 53.8 W in row 1's idle, so about 0.198 Wh per content minute of that figure is card 1's excess (0.197 against the 54.0 W of the Station runs, above): it overstates row 12's net cost.

## Cross-row numbers

### Single-card promises, judged on the Station row (row 3; EP l.166–175)

| run | s per content minute (≤ 60) | card 0 peak MiB (≤ 28,610; internal ≤ 28,300) | headroom to 28,610 MiB | card 1 peak / lowest MiB | one-card evidence | subtitles per content minute (≤ 0.25) | card 0 Wh/cmin, test included |
|---|---|---|---|---|---|---|---|
| row3-a5 | 16.9 met | 25,656.4 met; internal met | 2,953.6 | 44.1 / 44.1 | card 0 nodes only, checks hold | 0.199 met | 1.010 |
| row3-a6 | 18.5 met | 25,726.6 met; internal met | 2,883.4 | 44.1 / 44.1 | card 0 nodes only, checks hold | 0.236 met | 1.083 |
| row3-a7 | 18.8 met | 25,726.6 met; internal met | 2,883.4 | 44.1 / 44.1 | card 0 nodes only, checks hold | 0.132 met | 1.097 |
| row3-a8 | 18.8 met | 25,726.6 met; internal met | 2,883.4 | 44.1 / 44.1 | card 0 nodes only, checks hold | 0.156 met | 1.097 |
| row3-a9 | 17.5 met | 25,726.6 met; internal met | 2,883.4 | 44.1 / 44.1 | card 0 nodes only, checks hold | 0.201 met | 1.041 |

The three conditions of the Station row (EP l.168–171):

- **Card 0, its server's CPU threads on NUMA node 0 and memory on socket 0** (EP l.169): the tag fixed card 0's server `gc-vllm-0` to CPUs 0-15 and memory nodes 0,1 (`tag-round` record), applied with `--cpuset-cpus`/`--cpuset-mems` by tag-runs.sh l.259–263; card 0 is on NUMA node 0, read from sysfs at the start of the round (tag-runs.sh l.223). The jobs ran under `numactl --physcpubind=16-85,188-257 --membind=0,1` (logged commands). **Not in the records:** the host topology (no `numactl -H` or `lscpu` output), so that CPUs 0–15 are on NUMA node 0 and memory nodes 0,1 are socket 0 rests on the tagged script's stated intent (tag-runs.sh l.98–99), which agrees with EP l.12 (card 1 on NUMA node 2, socket 1); the server's applied cpuset is not recorded per run either (`tag-server-*.txt` holds privileges, devices, capabilities, image and creation time).
- **The other card's model server stopped** (EP l.170): the Station block stops card 1's and the TP=2 server before it starts (tag-runs.sh l.311); only `gc-vllm-0` is recorded for each row-3 run (`tag-server-*.txt`), and card 1 stayed at 44.1 MiB.
- **One-card evidence** (EP l.171, l.186; A4 l.704–712): every run's device check saw only `card1` and `renderD128` (card 0), one XPU in PyTorch and one OpenVINO GPU, with `ZE_AFFINITY_MASK=0` and `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1`; the job container had card 0's two nodes, `CAP_SYS_NICE` and no `--privileged`; card 0's server ran without `--privileged` with only those nodes inside; no server of card 1 was up; card 1 stayed at 44.1 MiB, its idle level in row 1 (EP l.190). This evidence concerns device nodes only: `/sys` is still mounted read-only and lists both cards, so nothing is claimed about sysfs (A4 l.712). The server's own `ZE_AFFINITY_MASK=0` and `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1` (EP l.185) are set by tag-runs.sh l.267–268 and are not recorded per run.

The promises, judged on those runs:

- **At most 60 s of processing per content minute:** met in 5 of 5 runs, median 18.5 (16.9–18.8) s.
- **At most 30 GB (28,610 MiB) on the card:** met in 5 of 5, and the internal line of 28,300 MiB in 5 of 5; card 0 peak 25,726.6 (25,656.4–25,726.6) MiB. Speed and memory come from the same runs.
- **At most 0.25 s over the official subtitles per content minute** (a full-film promise, EP l.259): met in 5 of 5, 0.199 (0.132–0.236) s per content minute.
- **Energy, card 0 alone** (EP l.218): 1.083 (1.010–1.097) Wh per content minute, test included.

### Card memory elsewhere (EP l.173, l.179–181)

- Every one-card run (rows 0, 2–6 and 12) had card 1 at 44.1 MiB throughout. Card 0's one-card peaks ranged from 24,858.0 MiB (row 12) to 25,776.9 MiB (Elephants Dream).
- Two cards: queue (row 10) card 0 at most 25,727.7 MiB and card 1 at most 26,062.8 MiB; TP=2 (row 11) card 0 at most 27,384.6 MiB. All below 28,300 MiB.

### Rush against the Station (EP l.197–200)

- Station, row 3 (one card): median process wall 261.51 s, test included.
- Rush, row 8 with `--inject 40` (two cards): median process wall 198.63 s, test included.
- **Ratio 0.760** (0.7596), test included in both: in the 0.67–0.85 band, so Rush is **reported at its measured ratio**, not as a lead mode. On the `docker run` clock the ratio is 0.761, the same band.

### Bilingual R (EP l.201)

- Bilingual, row 9 (two cards): `wall_seconds` 252.2, 247.6, 248.0 s, median 248.0 s.
- English-only Rush without the test, row 8 (two cards): process walls 169.49, 173.33, 165.67 s, median 169.49 s.
- **R = 1.463**, above 1.15, so "about the time of one language" is **not** used; R is given as measured. With the denominator on the `docker run` clock instead, R = 1.450.
- Row 0's job process wall (one card, no test, server start excluded): 226.51 s. **Bilingual-to-Station ratio: 1.095.**
- **Concurrency is not the same on both sides.** The Bilingual jobs run through the queue at 16 requests at once per Station; Rush (row 8) runs at 32, spread over both servers, and row 0 at 32 on one card (`settings.concurrency`). EP l.201 names the rows that make R and the Bilingual-to-Station ratio, so both include that difference by rule, as the Studio efficiency does (EP l.195). The Traditional Chinese job's time also includes its wait for the English reading (row 9 above).

### Studio = 2 × Station × measured scaling efficiency (EP l.195)

- Station rate (row 3, one card): process wall minus the injected-error test, per run 207.98, 227.72, 232.01, 232.35, 216.05 s; median 227.72 s; 12.237 content minutes / (227.72 s / 60) = 3.2241 content minutes per wall minute.
- Studio rate (row 10, two cards): `content_minutes_per_wall_minute` 6.44, 6.38, 5.89; median 6.38.
- **Scaling efficiency 0.9894.** In the form EP l.195 requires: Studio = 2 × Station × measured scaling efficiency = 2 × 3.224 (Station, one card) × 0.989 = 6.38 content minutes per wall minute (Studio, two cards).
- EP l.195 requires every Studio number in that form, which puts the one-card Station rate beside the two-card Studio rate; EP l.175 otherwise keeps single-card and two-card numbers out of one sentence. The form appears here and in "In short" only.
- For reference only, each queue on its own: 0.9987, 0.9894, 0.9134; the third queue held the offline stop. Row 3 ran at 32 requests at once and the queue jobs at 16, which the efficiency includes by rule.

### TP=2 (EP l.202)

- Same code and concurrency (32) as rows 3 and 8; prefix caching off. Median process wall 212.71 s, test included (two cards). Computed here, not a protocol number: 0.813 of row 3's median wall and 1.071 of row 8's (with the test).

### Energy (EP l.211–222)

Both cards and both CPU packages, Wh per content minute, from `energy.json` (`scripts/energy.py`); a phase is one process from start to exit. Every phase had card and RAPL coverage of at least 95% (lowest 0.987, row4-excerpt-a10). DRAM is apart.

**One card (Station rows):**

| phase | s | card 0 W | card 1 W | CPU W | DRAM W | Wh/cmin | net | card 0 Wh/cmin | label |
|---|---|---|---|---|---|---|---|---|---|
| row0-a1 | 226.5 | 179.0 | 53.8 | 236.1 | 24.3 | 2.411 | 0.838 | 0.920 | no injected-error test |
| row2-a2 | 81.9 | 171.4 | 53.8 | 235.8 | 24.4 | 4.495 | 1.513 | 1.672 | test included |
| row2-a3 | 78.7 | 170.9 | 53.9 | 240.0 | 24.3 | 4.355 | 1.489 | 1.601 | test included |
| row2-a4 | 79.0 | 169.3 | 53.8 | 236.2 | 24.4 | 4.319 | 1.442 | 1.591 | test included |
| row3-a5 | 241.0 | 184.6 | 53.9 | 234.0 | 24.2 | 2.585 | 0.912 | 1.010 | test included |
| row3-a6 | 261.5 | 182.4 | 53.9 | 237.3 | 24.3 | 2.812 | 0.996 | 1.083 | test included |
| row3-a7 | 266.7 | 181.2 | 54.0 | 236.4 | 24.3 | 2.855 | 1.003 | 1.097 | test included |
| row3-a8 | 265.4 | 182.1 | 54.0 | 235.1 | 24.4 | 2.838 | 0.996 | 1.097 | test included |
| row3-a9 | 250.1 | 183.3 | 54.0 | 234.3 | 24.3 | 2.678 | 0.941 | 1.041 | test included |
| row4-excerpt-a10 | 82.3 | 172.8 | 54.0 | 237.9 | 24.4 | 4.555 | 1.558 | 1.694 | test included |
| row4-full-a11 | 290.0 | 182.4 | 54.0 | 235.5 | 24.2 | 3.107 | 1.093 | 1.201 | test included |
| row5-ed-a12 | 257.1 | 170.1 | 54.0 | 237.3 | 24.4 | 3.025 | 1.020 | 1.115 | test included |
| row5-ed-a13 | 260.4 | 170.2 | 54.0 | 239.4 | 24.4 | 3.077 | 1.047 | 1.130 | test included |
| row5-ed-a14 | 257.5 | 169.8 | 54.0 | 238.8 | 24.4 | 3.036 | 1.028 | 1.114 | test included |
| row5-baseline-a15 | 291.2 | 171.2 | 54.0 | 236.8 | 24.3 | 3.429 | 1.159 | 1.271 | test included |
| row6-a16 | 311.1 | 169.6 | 54.0 | 237.9 | 24.4 | 2.694 | 0.908 | 0.990 | test included |
| row12-a32 | 215.0 | 172.5 | 94.4 | 235.7 | 24.3 | 2.453 | 0.960, computed | 0.842 | no injected-error test |

**Two cards:**

| phase | s | card 0 W | card 1 W | CPU W | DRAM W | Wh/cmin | net | card 0 Wh/cmin | label |
|---|---|---|---|---|---|---|---|---|---|
| row8-inject-a17 | 200.7 | 165.2 | 151.9 | 240.5 | 24.5 | 2.540 | 0.906 | 0.752 | test included |
| row8-inject-a18 | 189.4 | 163.2 | 157.1 | 240.6 | 24.5 | 2.412 | 0.871 | 0.702 | test included |
| row8-inject-a19 | 198.6 | 159.4 | 155.2 | 241.4 | 24.5 | 2.507 | 0.891 | 0.719 | test included |
| row8-noinject-a20 | 169.5 | 163.4 | 154.9 | 242.4 | 24.5 | 2.157 | 0.778 | 0.628 | no injected-error test |
| row8-noinject-a21 | 173.3 | 163.0 | 153.0 | 242.3 | 24.5 | 2.197 | 0.787 | 0.642 | no injected-error test |
| row8-noinject-a22 | 165.7 | 161.7 | 156.1 | 242.6 | 24.5 | 2.108 | 0.759 | 0.608 | no injected-error test |
| row9-a23 | 252.3 | 175.6 | 129.7 | 242.9 | 24.6 | 3.139 | 1.086 | 1.006 | no injected-error test |
| row9-a24 | 247.7 | 175.2 | 128.8 | 243.5 | 24.5 | 3.078 | 1.063 | 0.985 | no injected-error test |
| row9-a25 | 248.1 | 174.4 | 128.6 | 241.9 | 24.5 | 3.069 | 1.050 | 0.982 | no injected-error test |
| row10-a26 | 455.9 | 183.8 | 184.4 | 247.4 | 24.7 | 1.593 | 0.665 | 0.476 | no injected-error test |
| row10-a27 | 460.3 | 183.6 | 183.2 | 246.6 | 24.7 | 1.602 | 0.666 | 0.480 | no injected-error test |
| row10-a28 | 499.1 | 188.4 | 163.6 | 246.2 | 24.7 | 1.694 | 0.679 | 0.534 | no injected-error test |
| row11-a29 | 222.6 | 154.5 | 152.3 | 245.3 | 24.5 | 2.790 | – | 0.781 | test included |
| row11-a30 | 212.7 | 158.6 | 156.9 | 245.3 | 24.5 | 2.708 | – | 0.766 | test included |
| row11-a31 | 209.5 | 159.0 | 157.3 | 246.0 | 24.5 | 2.675 | – | 0.756 | test included |

- Idle with models loaded, 600 s each: Station (row 1) 305.9 W; both servers (row 7) 358.5 W (cards and CPU packages).
- Station row (row 3), test included: 2.812 (2.585–2.855) Wh per content minute (net 0.996 (0.912–1.003)); card 0 alone 1.083 (1.010–1.097).
- Two cards: Rush with the test 2.507 (2.412–2.540), test included; Rush without 2.157 (2.108–2.197); Bilingual 3.078 (3.069–3.139) per content minute of the film, for two languages; queue 1.602 (1.593–1.694), the lowest; TP=2 2.708 (2.675–2.790), test included, no net figure by rule.
- Row 12 (offline check, one card): 2.453 Wh per content minute; net 0.960, computed here with row 1's idle draw and overstated by card 1's excess draw (row 12 above).
- Not measured: disks, network, fans, power-supply losses; no wall-socket meter (EP l.222).

### Prefix cache (EP l.126)

- 88 before/after readings over every server of every run; hits were 0 in every one (0 readings not zero). Queries are 0 in all too, so the counters never moved; all four servers' start lines show `enable_prefix_caching: False`.

### Full-film subtitle promise, every full-film run with official subtitles (EP l.23, l.72, l.259)

| run | cards | narration | film | over subtitles s | cues | per content minute | ≤ 0.25 |
|---|---|---|---|---|---|---|---|
| row0-a1 | one | en | tears_of_steel_720p.mov | 3.02 | 76 | 0.247 | met |
| row3-a5 | one | en | tears_of_steel_720p.mov | 2.43 | 76 | 0.199 | met |
| row3-a6 | one | en | tears_of_steel_720p.mov | 2.89 | 76 | 0.236 | met |
| row3-a7 | one | en | tears_of_steel_720p.mov | 1.62 | 76 | 0.132 | met |
| row3-a8 | one | en | tears_of_steel_720p.mov | 1.91 | 76 | 0.156 | met |
| row3-a9 | one | en | tears_of_steel_720p.mov | 2.46 | 76 | 0.201 | met |
| row4-full-a11 (baseline) | one | en | tears_of_steel_720p.mov | 2.41 | 76 | 0.197 | met |
| row6-a16 | one | en | Sintel.2010.1080p.mkv | 20.41 | 26 | 1.379 | not met |
| row8-inject-a17 | two | en | tears_of_steel_720p.mov | 1.73 | 76 | 0.141 | met |
| row8-inject-a18 | two | en | tears_of_steel_720p.mov | 3.02 | 76 | 0.247 | met |
| row8-inject-a19 | two | en | tears_of_steel_720p.mov | 1.78 | 76 | 0.145 | met |
| row8-noinject-a20 | two | en | tears_of_steel_720p.mov | 2.27 | 76 | 0.185 | met |
| row8-noinject-a21 | two | en | tears_of_steel_720p.mov | 3.23 | 76 | 0.264 | not met |
| row8-noinject-a22 | two | en | tears_of_steel_720p.mov | 2.67 | 76 | 0.218 | met |
| row9-a23/tos.1-en | two | en | tears_of_steel_720p.mov | 2.66 | 76 | 0.217 | met |
| row9-a23/tos.2-zh-TW | two | zh-TW | tears_of_steel_720p.mov | 2.14 | 76 | 0.175 | met |
| row9-a24/tos.1-en | two | en | tears_of_steel_720p.mov | 1.97 | 76 | 0.161 | met |
| row9-a24/tos.2-zh-TW | two | zh-TW | tears_of_steel_720p.mov | 2.02 | 76 | 0.165 | met |
| row9-a25/tos.1-en | two | en | tears_of_steel_720p.mov | 2.10 | 76 | 0.172 | met |
| row9-a25/tos.2-zh-TW | two | zh-TW | tears_of_steel_720p.mov | 2.34 | 76 | 0.191 | met |
| row10-a26/f1 | two | en | tears_of_steel_720p.mov | 2.95 | 76 | 0.241 | met |
| row10-a26/f2 | two | en | tears_of_steel_720p.mov | 2.56 | 76 | 0.209 | met |
| row10-a26/f3 | two | en | tears_of_steel_720p.mov | 1.97 | 76 | 0.161 | met |
| row10-a26/f4 | two | en | tears_of_steel_720p.mov | 2.30 | 76 | 0.188 | met |
| row10-a27/f1 | two | en | tears_of_steel_720p.mov | 2.95 | 76 | 0.241 | met |
| row10-a27/f2 | two | en | tears_of_steel_720p.mov | 1.83 | 76 | 0.150 | met |
| row10-a27/f3 | two | en | tears_of_steel_720p.mov | 1.97 | 76 | 0.161 | met |
| row10-a27/f4 | two | en | tears_of_steel_720p.mov | 2.44 | 76 | 0.199 | met |
| row10-a28/f1 | two | en | tears_of_steel_720p.mov | 2.02 | 76 | 0.165 | met |
| row10-a28/f2 | two | en | tears_of_steel_720p.mov | 2.60 | 76 | 0.212 | met |
| row10-a28/f3 | two | en | tears_of_steel_720p.mov | 1.92 | 76 | 0.157 | met |
| row10-a28/f4 | two | en | tears_of_steel_720p.mov | 2.02 | 76 | 0.165 | met |
| row11-a29 | two | en | tears_of_steel_720p.mov | 2.03 | 76 | 0.166 | met |
| row11-a30 | two | en | tears_of_steel_720p.mov | 2.03 | 76 | 0.166 | met |
| row11-a31 | two | en | tears_of_steel_720p.mov | 2.74 | 76 | 0.224 | met |
| row12-a32 | one | en | tears_of_steel_720p.mov | 2.10 | 76 | 0.172 | met |

- **One card:** met in 8 of 9 full-film runs (the Station row 5 of 5; not met in row6-a16, Sintel). The promise is a Stage I promise on one Arc Pro B70 (EP l.23); the one-card runs are rows 0, 3, 4 (the baseline), 6 and 12.
- **Two cards:** met in 26 of 27 (not met in row8-noinject-a21). Listed because EP l.259 asks for every full-film run; counted apart and never as a single-card number (EP l.175).

## Section 4 gates

Statuses: **passed**, **NOT PASSED**, *n/a* (the gate does not apply: the excerpt-only gate on full films; verifier gates on rows run without `--inject` by design, which are not "no results" runs of EP l.252), *not gated* (model-only baselines, EP l.155 and section 6, with the outcome they would have had in brackets; false alarms on full films, EP l.244, l.258), *pending* (frame check of the runs of EP l.257, a separate job: row2-a2 and row5-ed-a12), *pending (scope open)* (row0-a1 and row3-a5: EP l.257's "first counted full Tears of Steel Station run" is row0-a1 read literally and row3-a5 in the records' frame-check job; the protocol does not settle it), *not checked* (frame check of every other run). Gate outcomes change nothing on the tag (EP l.235).

| run | fit | detected dialogue 0.0 s | excerpt subtitles ≤ 0.4 s | easy | hard ≤ m(n) | attribute ≤ m(n) | false alarms | shot facts JSON | canary | frame check |
|---|---|---|---|---|---|---|---|---|---|---|
| row0-a1 | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | pending (scope open) |
| row2-a2 | passed | passed | passed | passed | passed | passed | passed | passed | passed | pending |
| row2-a3 | passed | passed | **NOT PASSED** | passed | passed | passed | passed | passed | passed | not checked |
| row2-a4 | passed | passed | passed | passed | passed | passed | passed | passed | passed | not checked |
| row3-a5 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | pending (scope open) |
| row3-a6 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | not checked |
| row3-a7 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | not checked |
| row3-a8 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | not checked |
| row3-a9 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row4-excerpt-a10 | not gated (not passed) | not gated (passed) | not gated (not passed) | not gated (passed) | not gated (not passed) | not gated (passed) | not gated (passed) | not gated (passed) | not gated (passed) | not checked |
| row4-full-a11 | not gated (not passed) | not gated (not passed) | n/a | not gated (passed) | not gated (passed) | not gated (passed) | not gated | not gated (passed) | not gated (passed) | not checked |
| row5-ed-a12 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | pending |
| row5-ed-a13 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row5-ed-a14 | passed | passed | n/a | passed | **NOT PASSED** | passed | not gated | passed | passed | not checked |
| row5-baseline-a15 | not gated (not passed) | not gated (passed) | n/a | not gated (passed) | not gated (not passed) | not gated (passed) | not gated | not gated (passed) | not gated (passed) | not checked |
| row6-a16 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row8-inject-a17 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row8-inject-a18 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row8-inject-a19 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | not checked |
| row8-noinject-a20 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row8-noinject-a21 | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row8-noinject-a22 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row9-a23/tos.1-en | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row9-a23/tos.2-zh-TW | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row9-a24/tos.1-en | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row9-a24/tos.2-zh-TW | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row9-a25/tos.1-en | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row9-a25/tos.2-zh-TW | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row10-a26/f1 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a26/f2 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a26/f3 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a26/f4 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a27/f1 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a27/f2 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a27/f3 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a27/f4 | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row10-a28/f1 | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row10-a28/f2 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row10-a28/f3 | passed | passed | n/a | n/a | n/a | n/a | n/a | **NOT PASSED** | passed | not checked |
| row10-a28/f4 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |
| row11-a29 | passed | passed | n/a | passed | passed | passed | not gated | passed | passed | not checked |
| row11-a30 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row11-a31 | passed | passed | n/a | passed | passed | passed | not gated | **NOT PASSED** | passed | not checked |
| row12-a32 | passed | passed | n/a | n/a | n/a | n/a | n/a | passed | passed | not checked |

**Not passed (gated runs):**

- row0-a1, shot facts: 129/130 parsed; unparsed S128.
- row2-a3, excerpt subtitles: 0.59 s (limit 0.4 s).
- row3-a9, shot facts: 128/130 parsed; unparsed S072, S118.
- row5-ed-a13, shot facts: 104/105 parsed; unparsed S105.
- row5-ed-a14, verifier hard: 32/40 caught, 8 missed, m(40)=7; earlier threshold (planted-1) not met.
- row6-a16, shot facts: 148/149 parsed; unparsed S149.
- row8-inject-a17, shot facts: 128/130 parsed; unparsed S118, S128.
- row8-inject-a18, shot facts: 129/130 parsed; unparsed S128.
- row8-noinject-a21, shot facts: 129/130 parsed; unparsed S128.
- row9-a24/tos.1-en, shot facts: 129/130 parsed; unparsed S118.
- row9-a24/tos.2-zh-TW, shot facts: 129/130 parsed; unparsed S118.
- row9-a25/tos.1-en, shot facts: 129/130 parsed; unparsed S128.
- row9-a25/tos.2-zh-TW, shot facts: 129/130 parsed; unparsed S128.
- row10-a27/f4, shot facts: 129/130 parsed; unparsed S128.
- row10-a28/f1, shot facts: 129/130 parsed; unparsed S128.
- row10-a28/f3, shot facts: 129/130 parsed; unparsed S128.
- row11-a30, shot facts: 129/130 parsed; unparsed S128.
- row11-a31, shot facts: 129/130 parsed; unparsed S128.

The shot-facts failures are 1–2 shots per run whose facts reply did not parse. Tears of Steel S128 (620.5–709.5 s, the end credits) in 11 runs, S118 (527.4–531.2 s, a very dark shot) in 4, S072 in 1; Elephants Dream S105 (544.3–653.8 s, its last shot) once; Sintel S149 (744.1–888.0 s, its last shot) once. 14 of the 18 stored replies start with a ```` ```json ```` fence and 4 with prose. Only the first 200 characters of a reply are stored (`pipeline.py` l.567), so why a reply did not parse cannot be read from the records. Two of the 18 are the Traditional Chinese jobs of row 9, which reuse the English job's facts.

**Baselines, outcome if gated (not gated):** row4-excerpt-a10 fit (15 of 18 placed lines fit; 3 over), excerpt subtitles (0.59 s) and hard set (13/18, m(18) = 4) would not pass; row4-full-a11 fit (67 of 70) and detected dialogue (0.05 s) would not pass; row5-baseline-a15 fit (54 of 59) and hard set (31/40, m(40) = 7) would not pass. Every other gate of the three would pass.

**Per set (EP l.155, l.243, l.264–265):**

| set | runs with results | hard: caught / N (missed; m(N)) | result | runs passing per run | attribute: caught / N (missed; m(N)) | result | runs passing per run |
|---|---|---|---|---|---|---|---|
| row2 | 3 of 3 | 44 / 49 (5; 8) | passed | 3 of 3 | 19 / 19 (0; 3) | passed | 3 of 3 |
| row3 | 5 of 5 | 181 / 200 (19; 26) | passed | 5 of 5 | 75 / 77 (2; 8) | passed | 5 of 5 |
| row5-ed | 3 of 3 | 103 / 120 (17; 17) | passed | 2 of 3 | 61 / 66 (5; 7) | passed | 3 of 3 |
| row8-inject | 3 of 3 | 113 / 120 (7; 17) | passed | 3 of 3 | 41 / 44 (3; 5) | passed | 3 of 3 |
| row11 | 3 of 3 | 110 / 120 (10; 17) | passed | 3 of 3 | 43 / 46 (3; 5) | passed | 3 of 3 |

| set (runs passing per gate) | fit | detected dialogue | excerpt subtitles | easy | hard | attribute | false alarms | shot facts | canary | frame check |
|---|---|---|---|---|---|---|---|---|---|---|
| row2 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | pending (first run), not checked (others) |
| row3 | 5/5 | 5/5 | n/a | 5/5 | 5/5 | 5/5 | not gated | 4/5 | 5/5 | pending, scope open (row3-a5), not checked (others) |
| row5-ed | 3/3 | 3/3 | n/a | 3/3 | 2/3 | 3/3 | not gated | 2/3 | 3/3 | pending (first run), not checked (others) |
| row8-inject | 3/3 | 3/3 | n/a | 3/3 | 3/3 | 3/3 | not gated | 1/3 | 3/3 | not checked |
| row11 | 3/3 | 3/3 | n/a | 3/3 | 3/3 | 3/3 | not gated | 1/3 | 3/3 | not checked |

Every set passes both set checks. The Elephants Dream hard set passes with no margin (17 missed, m(120) = 17), while one of its runs fails the per-run check.

## Elephants Dream (held out) and Sintel

Numbers reported as held-out come only from the three counted Elephants Dream runs and the baseline, each named: row5-ed-a12, row5-ed-a13, row5-ed-a14 and row5-baseline-a15 (HP l.178). Sintel (row6-a16) is a second film not used in development (EP l.22, HP l.161), run once and exploratory; it is reported with the same items (HP l.173) but is not a held-out number.

### Elephants Dream (held out; heldout-protocol section 5)

- **Input, first read** (`heldout/elephants-dream-first-read.json`): container avi; video mpeg4 1024×576 at 5000000/208333 fps; audio ac3, 6 channels, 48000 Hz; length 653.790621 s, start 0.0 s. Expected from the manifest: DivX, 1024 x 576, 653.79 s. Differences recorded: none (the length differs by 0.000621 s). SHA-256 matches the manifest (445866736 bytes). The audio is AC-3; every input is re-encoded to AAC before the dialogue map (EP l.46).
- **Attempts:** 12, 13 and 14, then the baseline 15; all exit 0 and counted; logs (`gapcaster.log`, `tag-*`) in each run folder.
- **Configuration** (certificates): code `32c5e5e47f42…`, image `gapcaster-app:2 sha256:d2c39752…`, checkpoint `RedHatAI/Qwen3.8-27B-INT4@e45c27e8…`, model `qwen` over the OpenAI backend, concurrency 32, OpenVINO speech recognition, Kokoro on the CPU. Flags: row 3's command without `--cast` and `--ref-srt`, with `--inject 40` (the baseline adds `--fit off`). Devices are not recorded in the certificate (no device field); the device check of every run saw only card 0's two nodes, one XPU and one OpenVINO GPU.

| item | row5-ed-a12 | row5-ed-a13 | row5-ed-a14 | median (range) | baseline a15 |
|---|---|---|---|---|---|
| processing s | 224.0 | 226.0 | 223.7 | 224.0 (223.7–226.0) | 258.8 |
| s per content minute | 20.6 | 20.7 | 20.5 | 20.6 (20.5–20.7) | 23.7 |
| process wall s (test included) | 257.12 | 260.36 | 257.49 | 257.49 (257.12–260.36) | 291.21 |
| card 0 peak MiB | 25,776.4 | 25,776.9 | 25,776.9 | 25,776.9 (25,776.4–25,776.9) | 25,776.9 |
| card 1 peak MiB | 44.1 | 44.1 | 44.1 | 44.1 (44.1–44.1) | 44.1 |
| ASR spans | 71 | 71 | 71 | 71 (71–71) | 71 |
| VAD spans | 50 | 50 | 50 | 50 (50–50) | 50 |
| merged dialogue spans | 54 | 54 | 54 | 54 (54–54) | 54 |
| speech s, ASR | 180.7 | 180.7 | 180.7 | 180.7 (180.7–180.7) | 180.7 |
| speech s, VAD | 126.9 | 126.9 | 126.9 | 126.9 (126.9–126.9) | 126.9 |
| speech s, merged | 214.9 | 214.9 | 214.9 | 214.9 (214.9–214.9) | 214.9 |
| silences | 33 | 33 | 33 | 33 (33–33) | 33 |
| usable silence s | 401.1 | 401.1 | 401.1 | 401.1 (401.1–401.1) | 401.1 |
| lines | 60 | 61 | 61 | 61 (60–61) | 59 |
| placed | 60 | 61 | 61 | 61 (60–61) | 59 |
| placed and fitting | 60 | 61 | 61 | 61 (60–61) | 54 |
| first-try fits | 54 | 54 | 54 | 54 (54–54) | 54 |
| rescued by speed | 2 | 2 | 2 | 2 (2–2) | 0 |
| rescued by rewrite | 0 | 1 | 2 | 1 (0–2) | 0 |
| left to the describer | 0 | 0 | 0 | 0 (0–0) | 0 |
| repeats dropped | 1 | 1 | 0 | 1 (0–1) | 0 |
| chains | 33 | 33 | 33 | 33 (33–33) | – |
| chains rewritten with context | 2 | 1 | 1 | 1 (1–2) | – |
| flagged | 6 | 12 | 6 | 6 (6–12) | 59 |
| flagged unsupported | 4 | 4 | 6 | 4 (4–6) | 4 |
| over detected dialogue s (internal consistency check) | 0.0 | 0.0 | 0.0 | 0.0 (0.0–0.0) | 0.0 |
| easy caught | 40 | 40 | 40 | 40 (40–40) | 40 |
| hard caught | 36 | 35 | 32 | 35 (32–36) | 31 |
| hard planted | 40 | 40 | 40 | 40 (40–40) | 40 |
| attribute caught | 18 | 23 | 20 | 20 (18–23) | 17 |
| attribute planted | 20 | 23 | 23 | 23 (20–23) | 17 |
| clean lines flagged (of 40) | 1 | 2 | 3 | 2 (1–3) | 2 |
| missing verdicts | 0 | 0 | 0 | 0 (0–0) | 0 |
| Wh per content minute (test included) | 3.025 | 3.077 | 3.036 | 3.036 (3.025–3.077) | 3.429 |
| stage prepare s | 57.01 | 57.49 | 58.69 | 57.49 (57.01–58.69) | 56.75 |
| stage dialogue map s | 17.91 | 18.15 | 17.71 | 17.91 (17.71–18.15) | 17.83 |
| stage load models s | 13.42 | 13.33 | 13.26 | 13.33 (13.26–13.42) | 11.57 |
| stage shots s | 31.16 | 31.43 | 30.66 | 31.16 (30.66–31.43) | 31.03 |
| stage shot facts s | 81.5 | 84.06 | 81.07 | 81.5 (81.07–84.06) | 82.12 |
| stage write fit verify s | 27.68 | 26.59 | 26.83 | 26.83 (26.59–27.68) | 64.2 |
| stage verify s | 11.86 | 11.97 | 12.11 | 11.97 (11.86–12.11) | 11.98 |
| stage mix s | 24.67 | 24.55 | 24.65 | 24.65 (24.55–24.67) | 24.67 |
| stage injected error test s | 31.41 | 32.69 | 32.04 | 32.04 (31.41–32.69) | 30.76 |
| writing mode | parallel chains | parallel chains | parallel chains | – | serial (model-only baseline) |
| canary, draft: rejected / recoveries / restarts | 0/0/0 | 0/0/0 | 0/0/0 | – | 0/0/0 |
| canary, whole run, test included: rejected / recoveries / restarts | 0/0/0 | 0/0/0 | 0/0/0 | – | 0/0/0 |
| earlier threshold (planted − 1), hard / attribute | not met / not met | not met / met | not met / not met | – | not met / met |
| shot facts parsed | 105/105 | 104/105 | 105/105 | – | 105/105 |
| over official subtitles | not available (no official subtitle file) | same | same | – | same |

- row5-ed-a12 by kind: hard noun 6/9, verb 7/8, character 0/0, neighbour 23/23; attribute colour 9/9, count 4/4, side 0/0, posture 5/7.
- row5-ed-a13 by kind: hard noun 8/9, verb 5/9, character 0/0, neighbour 22/22; attribute colour 14/14, count 5/5, side 0/0, posture 4/4.
- row5-ed-a14 by kind: hard noun 6/9, verb 5/8, character 0/0, neighbour 21/23; attribute colour 12/14, count 4/4, side 0/0, posture 4/5.
- row5-baseline-a15 by kind: hard noun 7/10, verb 4/8, character 0/0, neighbour 20/22; attribute colour 11/11, count 3/3, side 0/0, posture 3/3.

- **Speed** (per job, model server resident): 20.6 (20.5–20.7) s per content minute. `ED_1024.avi` is re-encoded in the prepare stage (57.01–58.69 s, against 25.5–30.31 s for Tears of Steel in row 3), as HP l.137 says; the two films' speeds differ by that stage.
- **Timing:** 0.0 s over detected dialogue in all three runs. That is the only timing measure for this film and an internal consistency check, not an independent reference (HP l.146–149); overlap with official subtitles is not available (no official subtitle file).
- **Verifier:** easy 40/40 in all three. Hard 36, 35 and 32 of 40: row5-ed-a14 missed 8 against m(40) = 7 and **does not pass** the per-run gate. As a set: hard 103 of 120 caught, 17 missed against m(120) = 17 (at least 103 caught): **passed**; attribute 61 of 66, 5 missed against m(66) = 7: **passed**; easy 120 of 120. Runs meeting the earlier threshold (planted − 1): hard 0 of 3, attribute 1 of 3. The character kind was never planted (no cast sheet, HP l.87, EP l.316); the neighbour kind took 23, 22 and 23 of the 40 hard cases.
- **Shot facts:** row5-ed-a13's last shot (S105) did not parse: that run **does not pass** the shot-facts gate.
- **The baseline beside the three runs** (HP l.155): 59 lines placed, 5 over their silence by 0.57 s in all, 0.00 s over detected dialogue; the three runs placed 60, 61 and 61 lines, 0 over, 0.0 s over detected dialogue. In the baseline, hard 31/40 would not pass if gated.
- **Frame check:** pending for row5-ed-a12 (the first counted Elephants Dream run, EP l.257); not checked for a13, a14 and the baseline.
- **Outputs in the records:** `script.json`, `certificate.json`, `certificate.html`, `ad.vtt`, `ad.srt` and `ad_script.txt` for all four; `review.html`, the AD track and the mixed film are not in the records (excluded from this copy).

### Sintel (heldout-protocol section 6; a second film not used in development; exploratory, one run)

- **Input, first read** (`heldout/sintel-first-read.json`): container matroska,webm; video h264 1920×818 at 24/1 fps; audio ac3, 6 channels; start 0.0 s; length **888.032 s**. SHA-256 matches the manifest.
- **Length check (HP l.171):** |888.032 − 888.035| = 0.003 s, within 1 s; the last cue (10:29.80 = 629.8 s) lies inside the film; `timing_mismatch` false. The overlap is therefore reported. The run counted 26 cues in its window (the protocol's 26). The file also carries 10 embedded subtitle streams (`sintel-probe.json`, streams 2–11), not used: the run used `--ref-srt sintel_en.srt`.
- **Attempt:** 16, exit 0 (`tag-exit` 0), counted. Logs in the run folder: `gapcaster.log`, `tag-docker.log`, `tag-run.json`, `tag-exit`, `tag-process-start`, `tag-process-end`, `tag-memory.json`, `tag-device-check.json`, `tag-server-gc-vllm-0.txt`.
- **Configuration** (`certificate.json`): code `32c5e5e47f42…`, image `gapcaster-app:2 sha256:d2c39752f…`, checkpoint `RedHatAI/Qwen3.8-27B-INT4@e45c27e8f4…`, model `qwen` over the openai backend, concurrency 32, writing mode parallel chains, openvino speech recognition, kokoro on the cpu (4 workers).
- **Flags** (attempt 16's logged command, `--out` omitted): `--inject 40 --ref-srt /heldout/Sintel/sintel_en.srt --base-url http://127.0.0.1:8000/v1 --concurrency 32 --backend openai --model qwen --write-workers 16 --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8 --llm-recover-timeout 900`. Against row 3 (attempt 5): without `--cast /app/configs/cast_tears_of_steel.yaml` and `--ref-srt /media/TOS-en.srt`; with `--ref-srt /heldout/Sintel/sintel_en.srt` instead (HP l.172: the Station configuration with `--inject 40`, no `--cast` and `--ref-srt sintel_en.srt`).
- **Devices:** not recorded in the certificate (no device field; only the voice runtime's `cpu`). Device check: card1 + renderD128, 1 XPU, OpenVINO GPUs: GPU, `ZE_AFFINITY_MASK=0`. Job container: /dev/dri/card1 /dev/dri/renderD128, `CAP_SYS_NICE`, no `--privileged`. Server `gc-vllm-0`: privileged false, nodes inside card1 renderD128.

| item | row6-a16 |
|---|---|
| processing s | 274.5 |
| s per content minute | 18.5 |
| stage times s | prepare 53.90, dialogue_map 18.43, load_models 13.06, shots 52.94, shot_facts 93.09, write_fit_verify 37.96, verify 18.12, mix 34.79, injected_error_test 34.64 |
| process wall s (test included) | 311.06 |
| card 0 / card 1 peak MiB | 25,699.4 / 44.1 |
| ASR / VAD / merged dialogue spans | 63 / 31 / 63 |
| speech s, ASR / VAD / merged | 212.7 / 36.3 / 220.6 |
| silences; usable silence s | 44; 623.3 |
| lines / placed / placed and fitting | 100 / 100 / 100 |
| first-try fits / rescued by speed / by rewrite | 97 / 3 / 0 |
| left to the describer | 0 |
| repeats dropped | 3 |
| writing mode; chains; chains rewritten with context | parallel chains; 44; 4 |
| flagged / flagged unsupported | 11 / 4 |
| over detected dialogue s (internal consistency check, HP l.149) | 0.00 |
| over official subtitles s (per content minute) | 20.41 (1.379): over the 0.25 s promise |
| easy caught / planted | 40 / 40 |
| hard caught / planted (by kind) | 35 / 40, m(40) = 7 (noun 8/10, verb 5/8, character 0/0, neighbour 22/22) |
| attribute caught / planted (by kind) | 18 / 19, m(19) = 3 (colour 11/11, count 0/0, side 0/0, posture 7/8) |
| earlier threshold (planted − 1), hard / attribute | not met / met |
| clean lines flagged; missing verdicts | 1 of 40; 0 |
| canary, draft: rejected / recoveries / restarts (calls) | 0 / 0 / 0 (363) |
| canary, whole run, test included: rejected / recoveries / restarts (calls) | 0 / 0 / 0 (462) |
| restart failures / gave up (both scopes) | 0 / 0; 0 / 0 |
| shot facts parsed | 148/149 (S149, the last shot, did not parse: gate **not passed**) |
| Wh per content minute (test included; net; card 0) | 2.694; 0.908; 0.990 |
| outputs in the records | `script.json`, `certificate.json`, `certificate.html`, `ad.vtt`, `ad.srt`, `ad_script.txt`; `review.html`, the AD track and the mixed film excluded from this copy |

- **Verifier:** easy 40/40; hard 35/40, 5 missed against m(40) = 7: passes the per-run gate; earlier threshold (at least 39 caught) not met; attribute 18/19, 1 missed against m(19) = 3: passes the per-run gate; earlier threshold (at least 18 caught) met. A single run: no set check (EP l.154).
- **Over the official subtitles: 20.41 s in total, 1.379 s per content minute** (content 888.0 s), more than five times the 0.25 s promise: **not met**. 0.0 s over detected dialogue, with 212.7 s of ASR speech mapped on a film with 26 cues. That `sintel_en.srt` lines up with this encode is assumed, not checked (HP l.171), and the per-cue overlaps are not in the records, so the cause (cue tails, alignment, or narration over speech the map missed) cannot be told here.
- **Frame check:** not checked (outside EP l.257).

## Differences from the R18 rehearsal

R18 (RESULTS-B70.md lines 592–605) rehearsed the harness on commit bc33d33 with `--privileged` containers and 120 s idle periods; it is exploratory and not pooled with these runs (EP l.133). Only numbers that R18 records are compared.

| item | R18 | tag round |
|---|---|---|
| Device evidence | fallback checks with --privileged containers (line 596) | preferred device-node evidence: Station containers with card 0 nodes only, no --privileged (A4 l.704-711); fallback checks recorded too |
| Row 0 end to end | 306.9 s, empty compiler cache; film 18.8 s/cmin (line 597) | 301.8 s with 4.7M cache; film 18.4 s/cmin |
| Row 3 speed | 17.6, 18.9, 18.0, 17.8, 18.0 s/cmin, median 18.0 (line 598) | 16.9, 18.5, 18.8, 18.8, 17.5, median 18.5 |
| Row 3 card 0 peak | 25,655-25,661 MiB (line 598) | 25,656.4-25,726.6 MiB |
| Row 3 subtitles | 2.33, 2.55, 1.97, 1.97, 2.02 s (line 598) | 2.43, 2.89, 1.62, 1.91, 2.46 |
| Row 3 hard set | 35, 35, 34, 37, 35 of 40; 176/200 (line 598) | 38, 37, 35, 33, 38 of 40; 181/200 |
| Row 3 attribute set | 14/14, 13/13, 15/16, 16/16, 15/16 (line 598) | 13/13, 15/15, 17/18, 14/14, 16/17 |
| Row 3 clean lines flagged | 3-4 per run (line 598) | 3, 4, 2, 3, 2 |
| Row 3 energy, test included | 2.70-2.86 Wh/cmin (line 598) | 2.585-2.855 Wh/cmin |
| Row 2 subtitles | 0.40, 0.40, 0.59 s; gate met 2 of 3 (line 599) | 0.40, 0.59, 0.40; gate met 2 of 3 |
| Row 2 hard set | 14/16, 14/16, 16/17 (line 599) | 14/16, 14/17, 16/16 |
| Row 2 clean lines flagged | 1, 0, 0 (line 599) | 1, 0, 1 |
| Row 4 baseline | 3 lines over on the excerpt, 4 on the full film, 2.87 s over subtitles (line 600) | 3 on the excerpt, 3 on the full film (overflow_lines; 4 placed lines carry status overflow), 2.41 s over subtitles |
| Row 8 Rush s/cmin | 15.0, 15.0, 14.1 with test; 13.8, 13.3, 13.9 without (line 601) | 14.4, 13.5, 14.1 with test; 13.7, 14.0, 13.4 without |
| Row 8 walls without test | 172.5, 165.4, 173.5 s (line 601; clock not stated) | process 169.49, 173.33, 165.67 s; docker run 171.0, 174.8, 167.2 s |
| Row 9 Bilingual | 248.3, 249.4, 265.3 s; R = 1.45 (line 602) | 252.2, 247.6, 248.0 s (queue wall_seconds); R = 1.463 |
| Row 9 Chinese jobs placed | 58 of 58, 54 of 57, 53 of 55 (line 602) | 54 of 56, 59 of 60, 57 of 58 |
| Row 10 queues | 456.6, 453.9, 498.4 s; 4 of 4, 0 failed each; restart healthy 51 s later (line 603) | 455.8, 460.2, 499.0 s; 4 of 4, 0 failed each; healthy again after 51 s |
| Row 10 card peaks | at most 25,730 and 26,094 MiB (line 603) | card 0 at most 25,727.7, card 1 at most 26,062.8 MiB |
| Row 10 energy | 1.57-1.68 Wh/cmin (line 603) | 1.593-1.694 Wh/cmin |
| Row 11 TP=2 | 15.3, 15.5, 15.3 s/cmin; card 0 peak 26,907 MiB (line 604) | 15.9, 15.1, 14.8 s/cmin; card 0 peak 27,384.6 MiB |
| Row 12 offline | 0 non-local packets in all three captures; DNS only the server container name (line 605) | 0 non-local packets; DNS only gc-vllm-off (type 1), gc-vllm-off (type 28) |
| Attempts | 29 attempts, all exit 0, all counted (line 596; includes the shortened row 13, excludes rows 5-6) | 32 attempts, rows 0-12, all exit 0, all counted |

- New on the tag, absent from R18's notes: the held-out Elephants Dream runs (row 5) and the Sintel run (row 6), the shot-facts gate (not passed in 16 gated runs here; R18's notes do not record it), and the frame check (pending).

## Open, or not in the records

- **Frame check scope (EP l.257):** pending for row2-a2 (the first excerpt run) and row5-ed-a12 (the first counted Elephants Dream run). For "the first counted full Tears of Steel Station run" the protocol does not settle between row0-a1 (read literally: row 0 is a Station run of the full film, EP l.135, l.139, and attempt 1 is counted) and row3-a5 (the first run of the headline Station row, which the records' frame-check job took first; `HELDOUT-RUNS.md` in RND, written after the copy, says `clip.mp4` was copied for row2-a2, row3-a5 and row5-ed-a12). Neither `scripts/frame_check.py` nor `scripts/tag-runs.sh` at the tag names a run. Both are therefore marked *pending (scope open)*. By the time of the verification pass, `runs/row0-a1/clip.mp4` and a `runs/row0-a1/frame-check/` folder were also in the records (the verifier who raised the point saw no `clip.mp4` for row0-a1), so the job now has the inputs for both readings. No frame-check file was read here. Which run answers l.257, and why, is for the owner to record before any frame-check mark is read; the other run is then reported as an extra check, not as the l.257 run.
- **Devices in the certificate:** HP l.152 asks for the devices "as recorded in the quality certificate"; `certificate.json` has no device field (only the voice runtime's device, `cpu`). The device evidence is in `tag-device-check.json`, `tag-server-*.txt` and the logged commands.
- **`review.html`, AD tracks, mixed films** (HP l.153): excluded from this copy of the records.
- **Net energy for row 12:** not in `energy.json` (the tagged script gives row 12 no idle phase, tag-runs.sh l.532); computed here instead with `energy.py`'s formula and row 1's idle draw (0.960 Wh per content minute, overstated by card 1's excess draw; row 12 above). For row 11 none exists by rule (EP l.220).
- **Station-row pinning (EP l.169):** the host topology (which NUMA node CPUs 0–15 sit on, and which socket memory nodes 0,1 belong to) and the server's applied cpuset and environment are not in the records; the settings are the tagged script's (tag-runs.sh l.98–100, l.259–268).
- **Sintel subtitle overlap:** `sintel_en.srt` and the per-cue overlaps are not in the records; only the total (20.41 s), the cue count (26) and the protocol's last cue time.
- **Per-film card peaks inside a queue:** `tag-memory.json` covers each queue attempt as a whole, which is what EP l.149 and l.173 ask for.
- **Why shot-facts replies did not parse:** only the first 200 characters of each reply are stored (`pipeline.py` l.567).
- **Row 12's vLLM container variables** (EP l.226: `VLLM_NO_USAGE_STATS`, `DO_NOT_TRACK`, `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE`): not recorded per run; `tag-server-gc-vllm-off.txt` records privileges, devices, capabilities, image and creation time only.
- **Cosmetic:** every `script.json` `settings` still lists the Mac defaults (`vlm_model` lmstudio-community/Qwen3.8-27B-MLX-8bit, `whisper_model` and `tts_model` mlx-community) although the runs used the OpenAI backend with model `qwen`, OpenVINO Whisper and PyTorch Kokoro; the certificates record the real checkpoint.
- **The records folder changed while it was read** (frame-check files, `clip.mp4` copies, `HELDOUT-RUNS.md`; at the verification pass also row0-a1's `clip.mp4` and `frame-check/`); no number here depends on those files.
- **Row 13** (24 hours) is outside this reading.


## Frame check (Amendment 3), done after this reading — 25 Nov 12:00–13:00 Taipei

This section was added after the reading above was finalised; the "pending" frame-check cells above are answered here. Scope (EP l.257) read literally: the first excerpt run row2-a2, the first counted full Tears of Steel Station run **row0-a1**, the first counted Elephants Dream run row5-ed-a12. Row3-a5 was checked first, under the reading "first run of the headline Station row", and is reported too. Method and the exploratory triage of the wrong marks: `stage2/records/2026-11-25-frame-check/SUMMARY.md`.

| Run | Placed | Accurate | Minor | Wrong | Gate "no new errors" |
|---|---|---|---|---|---|
| row2-a2 | 16 | 7 | 5 | 4 | **not passed** |
| row0-a1 | 70 | 17 | 17 | 36 | **not passed** |
| row5-ed-a12 | 60 | 15 | 16 | 29 | **not passed** |
| row3-a5 (also reported) | 66 | 16 | 16 | 34 | **not passed** |

So the per-run gate table above gains 3 more "not passed" cells (row2-a2, row0-a1, row5-ed-a12), plus row3-a5's.
