# stage2-rc1 tag row 13: the 24-hour run on both Stations (25–26 Nov 2026)

Row 13 of the pre-registered tag table (EP l.152): both Stations for 24 hours (EP l.205–207), run as invocation 2 of `scripts/tag-runs.sh` (`REHEARSAL=0`) on the tag `stage2-rc1`, commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`. App image `gapcaster-app:2` `sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4`; model server `vllm/vllm-openai-xpu:v0.33.0` `sha256:be3a9aea234be64ffc2816ac561c597e0f0b1f44a61a7f4912780e4d77450086`; checkpoint `RedHatAI/Qwen3.8-27B-INT4@e45c27e8f463817db788d141a73a3c235a0a7c0c` (`tag-round-20261125T060450Z.json`; every one of the 169 `tag-run.json` names the same commit and image ids). Invocation 2 started 2026-11-25T06:04:50Z and ended 2026-11-26T06:13:34Z (UTC; 14:04:50 Taipei to 14:13:34 the next day). Each batch is one `gapcaster queue` of Tears of Steel, Spring, Elephants Dream and Sintel on both Stations, 16 requests at once per Station (TR l.118, l.477–483, l.540–546).

- **Planned:** 2026-11-25T06:07:16.999Z to 2026-11-26T06:07:16.999Z, 24 h (`row13-plan.json`, written before the first batch, EP l.161; TR l.555–562). Not shortened, so the "at least 8 hours" label of EP l.205 does not apply.
- **Actual:** the first batch's `docker run` started 2026-11-25T06:07:17.763Z (0.764 s after the planned start; its queue process 06:07:19.047Z). The last batch, row13-a201, started 2026-11-26T06:04:39Z, 157.7 s before the planned end, and ran to completion as TR l.560 allows: its queue process ended 2026-11-26T06:13:23.910Z, 366.9 s after the planned end (`docker run` end 06:13:24.445Z). `row13-end.json`: 169 batches, ended 06:13:25Z.
- **The harness:** 169 batches, attempts 33–201 (slots 1–169), all exit 0 and all `counted` (`attempts.tsv`, `tag-exit`, `tag-run.json`). 0 void lines; the void check found 201 start lines the same as the tagged script's dry run, 0 differ (`records/2026-11-26-row13-end/void-check-invocation2.txt`; `attempts.tsv` sha256 `0c21d931…eed68`, byte-identical to the copy in that folder). **Not stopped early:** no `row13-STOP` file, no STOPPED, "stopped early" or "infrastructure failures in a row" line in `summary.txt` after the rows-13 header (only the header, `== row 13: both Stations for 24 h`, the two "healthy after 72 s" lines, 169 batch lines, the energy table and `== end`), and the operator log's end entry (2026-11-26T06:18:45Z) says the same.
- **How to read it.** Two independent readers (`extract-A/`, `extract-B/`) read every record; a third computation from the raw files (`reconcile-scripts/verify_row13.py`, importing the tagged `energy.py` and `tag_helpers.py`) settled every disagreement (`reconcile-log.md`). Three adversarial verifiers then checked the reading; every finding was checked against the raw files (`reconcile-scripts/verify_findings.py`) and its outcome is in `reconcile-log.md`, "Verification". Every number below is in `results-row-13.json` with its source file and the protocol line that defines it. Paths are relative to the round folder (`~/runs/stage2-rc1` on the host) unless they start with `~/runs/` (beside it) or `records/` (`stage2/records/`). EP = `eval-protocol.md` at the tag, HP = `heldout-protocol.md` at the tag, A4/A5 = Amendments 4 and 5 (branch `stage2`, commit `bad79f1`, l.694–761 and l.763–779), TR = `tag-runs.sh`, TH = `tag_helpers.py`, EN = `energy.py`, ST = `gapcaster/studio.py`, GM = `gapcaster/gapmap.py`, all at the tag.
- **Labels.** Every row-13 rate and energy figure is a **two-card** number (both Stations at once) and never stands for one card (EP l.175). Per-card memory peaks are each card's peak inside the two-card run. Per-film speeds are per job, on one Station, inside the two-card queue; they are never the Station row and never share a sentence with a two-card number. EP l.195 asks for every Studio number in the form 2 × Station × measured scaling efficiency; row 13's rate cannot be written that way (no Station rate for Spring or for the four-film mix, section 12), so it is given as a two-card rate only. **Exploratory or not is a reading, not settled by the protocol:** EP l.130–132 (5 runs for the headline, 3 for each other configuration on a full film, "Anything else: 1 run, labelled exploratory") does not fit a single 24-hour run, and EP l.154's list of single runs (rows 0, 4, 6, 12 and the row-5 baseline) leaves out the rows whose Runs cell is a duration (1, 7, 13). We read row 13 as the pre-registered 24-hour run whose reported quantities are fixed by EP l.207, not as exploratory; a literal reading of l.132 (one run, so exploratory) would label every row-13 number exploratory. Ted chose the first reading on 26 Nov: row 13 is reported as one run with n stated. Its Elephants Dream and Sintel drafts measure throughput, not held-out quality, and are never shown or reported as held-out output (HP l.177–178).

**In short:**

- **Sustained throughput (two cards):** **5.337 content minutes per wall minute = 128.09 content hours per day**, from the first queue start to the last queue end (7,717.95 content minutes in 1,446.08 wall minutes). Over the planned 24 hours only: 5.328 (films finished inside it) or 5.3385 (the two straddling films prorated).
- **Energy (two cards; both cards and both CPU packages, EP l.211):** **1.815 Wh per content minute**, the 169 queue phases pooled (EP l.216's phase; the 661.5 s of gaps between batches excluded); net of the two-server idle draw 0.704. Over the same window as the sustained rate, gaps included: 1.825 (net 0.705). Coverage at least 99.6% in every phase.
- **Failures and restarts:** 676 of 676 film jobs done, 0 failed; 0 infrastructure ends; 0 canary rejections, 0 server recoveries, 0 server restarts, 0 calls moved between servers; no watchdog restart; neither model-server container was re-created or restarted; no operator action recorded during the run.
- **Section 4 gates per film job (EP l.235) and the full-film subtitle promise (EP l.259), two-card queue jobs:** shot facts NOT PASSED in 219 of 676 jobs; fit, detected dialogue and content canary passed in 676; the 0.25 s per content minute subtitle promise not met in 7 of 169 Tears of Steel jobs (met in 162); Sintel's overlap not measured (no `--ref-srt` in the tagged queue).
- **Card memory in the two-card run (EP l.152):** card 0 peaked at **25,804.9 MiB**.
- Card 1 peaked at **25,755.5 MiB**. Both cards stayed below the internal line of 28,300 MiB and below 28,610 MiB in every batch.
- **Prefix cache:** hits 0 and queries 0 in all 676 before/after readings (required 0).
- **OpenVINO cache (EP l.207 does not define it; both caches answered):** the cache the protocol keeps, the Intel GPU compiler cache that OpenVINO's GPU plugin compiles Whisper's kernels into (EP l.120), was **used as configured**: kept on the host and mounted in 169 of 169 batches, 4.7M at the round's start, before row 13 and after it. OpenVINO's own model cache (`CACHE_DIR`) is not configured by the tagged code, so it was **not used**. Whether any cache entry was read is **not in the records**.
- **Films:** each of the four films ran 169 times, 169 done each.
- **Drift, first to last hour (two cards):** pooled queue rate 5.3240 → 5.3842 (+1.13%); energy 1.8307 → 1.8154 Wh per content minute (−0.84%); card peaks +0.6 MiB each. The difference is about 1.5 standard errors of batch-to-batch scatter. The known possible confounds (fresh servers and apt-daily, scheduled 06:10:54Z, both in row13-a33; apt-daily-upgrade, 06:19:28Z, in row13-a34) sit in the first hour; a 26-Nov apt-daily-upgrade inside the last hour is not excluded by the records; the watcher's polls, the disk guard and an unidentified `/metrics` reader ran in both hours.
- **Disk guard (A5):** deleted 54,076 media files (652.53 GiB), only `*.mp4`/`*.wav` under each ended attempt's `films/`, all after its end line and its `tag-run.json`; the watcher's 98 polls (about every 15 min) saw 448–458 G free (`df -BG`), and between polls the records show only that free space stayed at or above 60 GiB (the guard wrote no `row13-STOP`, A5 l.772); no reported quantity needs a deleted file.

## 1. Sustained throughput (EP l.207, l.121; two cards)

**What the protocol leaves open.** EP l.207 asks for "sustained content minutes per wall minute (also as content hours per day)" without naming the window, and neither EP nor TR says how the batch that started before the planned end and finished after it (row13-a201) is counted. TR l.560 only starts batches before the planned end and never cuts one.

**Definition used: (b).** Content minutes (`clip_seconds / 60` of the films done, EP l.11, l.99) of all 676 films of the 169 counted batches, divided by the wall minutes from the first queue process start (row13-a33 `tag-process-start`) to the last queue process end (row13-a201 `tag-process-end`), the 168 inter-batch gaps included; content hours per day = rate × 24. Why: it needs no cut at the planned end and no assumption about how a film progresses; every one of the 169 batches is a counted attempt (HP l.121); it uses the queue-process clock that EP l.159 and l.216 name; and it counts the same content as the energy headline, which pools all 169 phases. The content is the same but the time is not: the energy headline leaves out the 661.54 s of gaps between batches, which this window includes (energy over this same window: 1.8248 Wh per content minute, section 2).

| window (two cards) | content minutes | wall minutes | content min per wall min | content hours per day |
|---|---|---|---|---|
| **(b) first queue process start → last queue process end, all 169 batches** | 7,717.95 | 1,446.081 | **5.3371** | **128.09** |
| (b′) the same on the `docker run` clock (`tag-run.json`) | 7,717.95 | 1,446.111 | 5.3370 | 128.09 |
| planned start → last queue process end | 7,717.95 | 1,446.115 | 5.3370 | 128.09 |
| (a) planned 24 h, films finished inside it (672 films = 168 whole batches) | 7,672.28 | 1,440.000 | 5.3280 | 127.87 |
| (a′) planned 24 h, a201's two running films prorated by the share of their run before the end | 7,687.49 | 1,440.000 | 5.3385 | 128.12 |
| not used: all 169 batches over exactly 24 h (counts content finished after the end, not its time) | 7,717.95 | 1,440.000 | 5.3597 | 128.63 |
| the 169 queues' own walls summed (gaps left out) | 7,717.95 | 1,434.830 | 5.3790 | 129.10 |

- (a) counts 157.7 s of row13-a201's work inside the window in the wall time but none of its content, so it is biased low; (a′) corrects that by assuming even progress within a film. (a), (a′) and (b) differ by at most 0.2%.
- **Per batch (two cards):** `queue_summary.json`'s `content_minutes_per_wall_minute` median **5.39** (5.15–5.53), 129.36 content hours per day at the median; unrounded (`content_seconds / wall_seconds`) median 5.3865 (5.1496–5.5333), mean 5.380, SD 0.0741, n = 169. The reported field differs from the rounded recomputation only in row13-a156 and row13-a169 (by 0.01; ST l.165–170 divides by the unrounded wall).
- **Walls:** queue `wall_seconds` 508.7 s median (495.2–532.1); queue process 508.80 s (495.29–532.23); `docker run` 510.6 s (497.1–534.1), 1.81 s (1.71–1.91) longer than the process (both from the exact `tag-run.json` and `tag-process-*` times). The fastest batch was row13-a109 (495.2 s).
- **The slowest batches (two cards; queue wall, then card 1's path = its Sintel plus Tears of Steel queue seconds):** row13-a63 532.1 s (card 1 530.8 s), a178 528.3 (526.3), a117 527.9 (526.5), a135 524.7 (522.7), a170 524.7 (524.4); medians 508.7 and 508.0 s. The queue wall follows card 1's path (correlation 0.997 over the 169 batches; with card 0's path 0.152). row13-a63 is 23.4 s above the median queue wall: 5.85 times the median absolute deviation of 4.0 s, or 3.95 times it scaled by 1.4826, so no outlier label is used. No infrastructure counter, watchdog or log line marks it. 3 of the 5 had a watcher poll inside, 2 (a63, a178) did not; none falls at a host-timer time listed in the records.
- **Per job, inside those queues:** row13-a63's Sintel job took 299.4 s and its Tears of Steel job 231.4 s (medians 286.8 and 220.6 s). Their writing stage (`stages.write_fit_verify`) took 52.03 and 48.86 s (medians 40.57 and 38.23 s), 22.09 s more than the medians in all; card 1's path was 22.8 s above its median, so the extra writing work accounts for about 22 s of it. They also made more model calls (378 and 302; medians 369 and 290); Sintel rewrote 7 chains with context (median 4), and Tears of Steel made 10 rewrites (median 6) and 9 style or text-gate rewrites (median 4). In all five slowest batches Sintel made 372–382 model calls and Tears of Steel 299–303. Over all 169 batches, a job's queue seconds correlate with its model calls at 0.69 (Sintel) and 0.71 (Tears of Steel). (`q/queue_log.jsonl`, `films/<film>/script.json`; `reconcile-scripts/verify_findings.py`.)
- **Gaps between batches:** process end to next process start 3.939 s median (3.791–4.069), 661.54 s in all; `docker run` end to next start 2.132 s (1.994–2.239), 357.82 s in all. The `docker run` gap rose slightly over the day (least-squares +0.0034 s per hour; mean 2.083 s over the first 20 gaps, 2.167 s over the last 20), about 0.08 s in 24 h. Its cause is not in the records.
- **Inside a batch:** the queue takes pending jobs in file-name order (ST l.69: `ed`, `sintel`, `spring`, `tos`), so in every batch card 0 ran Elephants Dream then Spring (1,117.9 content seconds) and card 1 ran Sintel then Tears of Steel (1,622.2 content seconds). Card 0 was busy 408.5 s median per batch (394.3–424.1) and card 1 508.0 s (493.3–530.8). Card 0 therefore sat idle at the end of every batch for 100.1 s median (82.0–126.0), 19.8% of all queue wall time (pooled). No job ran as Rush (ST l.77 never applied).

## 2. Energy (EP l.207, l.211–222; two cards)

Each batch is one phase: its queue process from start to exit (EP l.216; TR l.376–379), with the queue's content seconds (TR l.374); the tagged `energy.py` integrated every phase into `energy.json` at the end of invocation 2.

**What the protocol leaves open.** EP l.215 says Wh per content minute is computed by `scripts/energy.py`, and that script gives per-phase figures only (EN l.116–160). EP does not say how the 169 phases of a 24-hour run become one figure: the phases pooled, the median phase, or the whole window. **Definition used:** the 169 phases pooled, Σ joules / 3600 / Σ content minutes (7,717.95), because EP l.216 defines the phase as the queue process; this leaves out the 661.54 s of gaps between batches, which the sustained rate's window (section 1) includes. The median phase (1.813) is in the table, and the whole window of the sustained rate, gaps included (1.8248, net 0.7053), under "Other windows". Net subtracts, per phase, row 7's "both servers loaded, idle" mean power (358.5 W, invocation 1) times the phase length (EP l.220; EN l.155–158).

| Wh per content minute (two-card run) | pooled over 169 phases | per batch, median (range) |
|---|---|---|
| **both cards + both CPU packages (headline)** | **1.8145** | 1.813 (1.769–1.883) |
| net of the two-server idle draw | 0.7036 | 0.703 (0.686–0.726) |
| card 0's joules over all content (a share of the two-card total) | 0.4856 | 0.485 (0.474–0.501) |
| card 1's joules over all content (a share; computed from `card1_J`) | 0.5494 | 0.549 (0.534–0.574) |
| both CPU packages' joules over all content (computed) | 0.7796 | 0.779 (0.759–0.811) |
| card 0's share, net of its idle draw (97.0 W) | 0.1850 | – |
| card 1's share, net of its idle draw (95.6 W; computed) | 0.2532 | – |
| DRAM, both domains (apart, not in the headline, EP l.214) | 0.0771 | – |
| headline + DRAM | 1.8917 | 1.890 (1.844–1.964) |

- The per-card rows are shares of the two-card total, each divided by the content of both cards; they are not single-card figures.
- **Totals:** 86,104.0 s of phases in `energy.json` (86,103.32 s from the exact marks), 50,416,285 J for the cards and CPU packages = 14.005 kWh; mean 585.5 W (card 0 156.7 W, card 1 177.3 W, CPU packages 251.6 W; DRAM 24.9 W apart).
- **Coverage:** card 0 100% and card 1 100% in every phase, RAPL at least 99.6% (lowest 0.996); no phase has a warning, so no energy is missing (EP l.217; EN l.23). Recomputing row13-a33, a117 and a201 from `card0.csv`, `card1.csv` and `rapl.csv` with the tagged functions gives the same joules to the joule.
- **Other windows (two cards), integrated with EN's functions:** the whole stretch from the first queue start to the last queue end, gaps included (86,764.9 s, 50,701,754 J; the same window as the sustained rate (b)): 1.8248 Wh per content minute (net 0.7053). The planned 24 hours (50,481,631 J): 1.8277 against the films finished inside, 1.8241 against the prorated content. The 168 gaps between phases took 661.54 s at a mean 431.5 W (285,469 J). EP l.216 defines the phase as the queue process, so the pooled phase figure is the headline.
- **Net caveat:** the idle draw is row 7's, measured in invocation 1 on the servers then running. Both servers were started again for row 13 (containers created 06:04:50Z and 06:06:04Z); their idle draw was not measured again.
- **Not measured:** disks, network, fans and power-supply losses (EP l.222); the share of the disk guard's reads and deletions (A5 l.775) and of the watcher's polls.

## 3. Failures and restarts (EP l.207; HP l.113–123)

- **Film jobs:** 676 run, 676 done, 0 failed; 0 non-zero exits in `queue_log.jsonl`/`queue_summary.json`.
- **Attempts:** 169 of 169 exit 0 and `counted` (reason `exit 0`); 0 infrastructure-class ends (the four causes of HP l.113–117); 0 not counted.
- **GapCaster's model-server counters** (`metrics.llm` of all 676 `script.json`; no job ran with `--inject`, so there is no `llm_with_injected_test`, EP l.80–83): degenerate replies rejected by the canary 0, retried 0, resent after an error 0, gave up 0, server recoveries 0, server restarts 0, restart failures 0, recovery seconds 0, calls moved to another server 0, calls to the other Station's server 0, benched servers 0. The certificates agree (canary rejections 0, server recoveries 0). Model calls in all: 195,096 (card 0's films 83,457, card 1's films 111,639).
- **Watchdogs:** each log has one line in invocation 2, its start with "first probe: OK" (gc-vllm-0 2026-11-25T06:06:05Z, gc-vllm-1 06:07:18Z); no probe error, no "container is exited", no start, no "healthy again" (card 1's 03:19Z events belong to row 10).
- **Model servers:** one server start in each log (`vllm-gc-vllm-0-20261126T061326Z.log`, `vllm-gc-vllm-1-20261126T061327Z.log`), 0 lines with ERROR, Traceback or Exception, every HTTP response 200 (117,983 and 146,077 responses: 91,735 and 119,849 chat completions, 26,247 and 26,227 `GET /metrics`, 1 `GET /health` each). After every batch, `tag-server-*.txt` shows one creation time per server (gc-vllm-0 2026-11-25T06:04:50.871863035Z, not privileged, card 0's nodes `card1 renderD128` only, as A4 l.704–707 requires; gc-vllm-1 2026-11-25T06:06:04.138622055Z, privileged, all nodes, A4 l.708): neither server container was re-created during row 13. A creation time cannot show a restart, since the watchdog restarts with `docker restart` or `docker start` (`scripts/vllm-watchdog.sh` at the tag l.75–76, l.109, l.116), which keep it. **Not restarted** rests on the single server start in each saved server log (one `non-default args` line and one `Application startup complete` each), the watchdog logs (one line each in invocation 2, no start or restart) and `server_restarts` 0 in all 676 `script.json`. Each batch's job container is new by design (`docker run --rm`).
- **Operator actions (HP l.119):** the operator log has no entry between the launch (l.22, 2026-11-25T06:04:49Z) and the end check (l.23, 2026-11-26T06:18:45Z): no manual action, docker or otherwise, is recorded during row 13. The only other recorded access to the host is the Mac watcher's read-only ssh polls (`records/2026-11-25-tag-launch/watch2.sh` l.10–15: `ps`, `grep`, `tail`, `cat attempts.tsv`, `df`), which touch no container. The operator log is self-reported.
- **Requests add up with the watchdog:** gc-vllm-0 served 91,735 chat completions against 83,457 calls by the jobs that used it, gc-vllm-1 119,849 against 111,639. The excesses (8,278 and 8,210) come to one request per 10.49 s and 10.57 s from each watchdog's start to its server's log save, which fits the watchdog's probe every 10 s (TR l.288); the probe count itself is not in the records.
- **Film logs:** no traceback, `LLMServerError`, recovery, bench or "moved to" line; no run of 12 or more `!`.

## 4. Card memory peaks (EP l.152, l.173, l.179–181; the two-card run)

- **Card 0: 25,804.9 MiB** (max of the 169 `tag-memory.json`; first in row13-a56, reached in 89 batches). Raw maximum in `card0.csv`: 25,804.90234375 MiB at 2026/11/25 16:41:53.772 (in row13-a107) and again at 2026/11/26 00:32:44.103.
- **Card 1: 25,755.5 MiB** (first in row13-a54, reached in 125 batches). Raw maximum in `card1.csv`: 25,755.51171875 MiB at 2026/11/25 21:12:02.323 and 2026/11/25 23:54:27.552.
- **Against the lines:** card 0 is 2,495.1 MiB under the internal line of 28,300 MiB and 2,805.1 MiB under 28,610 MiB.
- Card 1 is 2,544.5 MiB under 28,300 MiB and 2,854.5 MiB under 28,610 MiB. Both cards stayed below both lines in every batch. The 30 GB promise itself is judged on the Station row (EP l.168–173), not here.
- **Reconciled:** each `tag-memory.json` is the largest 1 s sample between its `docker run`'s start and end (TR l.367; TH l.113–131); recomputing all 169 with the tagged function gives the same files. Over the whole run window (a33's `docker run` start to a201's end) the card logs hold 86,698 and 86,694 samples, longest gap 1.005 and 1.002 s, and the same peaks. The 357 and 364 samples that fall between batches reach at most 24,565.5 and 24,565.3 MiB, so no peak falls in a gap.
- **Per batch:** card 0 peak median 25,804.9 MiB (25,645.8–25,804.9); card 1 25,755.5 (25,685.8–25,755.5).
- **The servers' own level steps up early, then stays flat** (each batch's lowest sample, the servers alone between jobs): card 0 / card 1 23,700.5 / 23,700.4 MiB in a33 (before the servers' first requests); 24,496.8–24,496.9 / 24,496.7 in a34–a35; 24,564.9 / 24,564.7–24,565.3 in a36–a55; 24,565.5 / 24,565.3 in every batch from a56 to a201. The batch peaks reached their final values in a54 (card 1) and a56 (card 0) and did not move after; the least-squares trend over all batches (+0.453 and +0.293 MiB per hour) comes from that early rise.
- **Per film (derived here from the 1 s logs inside each job's queue start and end; the harness records whole-batch peaks only):** Elephants Dream on card 0 25,804.9 MiB median (24,929.8–25,804.9); Spring on card 0 25,714.0 (25,640.4–25,714.5); Sintel on card 1 25,727.6 (24,862.7–25,727.6); Tears of Steel on card 1 25,755.5 (25,685.8–25,755.5). Card 0's peak comes with Elephants Dream and card 1's with Tears of Steel.

## 5. Prefix cache (EP l.126, l.207)

- 676 readings (169 batches × 2 servers × before and after, TR l.347, l.362): `hits` 0 and `queries` 0 in every `tag-prefix-*.json`; re-parsing the 676 raw `.metrics` files with TH l.134–151 gives the same values. Both servers' start lines show `'enable_prefix_caching': False` (TR l.258 `--no-enable-prefix-caching`). **Prefix-cache hits: 0 (required 0).**
- vLLM's multimodal processor cache ("MM cache hit rate" in the 10 s stats lines) is a different cache, not the prefix cache; the same lines appear in invocation 1's server log.

## 6. OpenVINO cache (EP l.207, l.120)

**What the protocol leaves open.** EP l.207 asks "whether the OpenVINO cache was used" without defining it. The cache the protocol keeps is the Intel GPU compiler cache (EP l.120; TR l.48–49), into which OpenVINO's GPU plugin compiles Whisper's kernels; OpenVINO's own model cache (`CACHE_DIR`) is a different cache. Both are answered:

1. **The GPU compiler cache (EP l.120): used as configured.** Kept on the host and mounted in 169 of 169 batches; 4.7M at the round's start, before row 13 and after it.
2. **OpenVINO's model cache (`CACHE_DIR`): not configured at the tag, so not used.**
3. **Whether any cache entry was read: not recorded** (not in the records).

- **The GPU compiler cache (`neo_compiler_cache`, EP l.120) was kept and mounted:** `row13-plan.json` `keep_gpu_cache` 1; every one of the 169 logged commands (`attempts.tsv`) mounts `~/runs/gpu-compiler-cache` at `/root/.cache/neo_compiler_cache` (TR l.249). Its size (`du -sh`) was 4.7M at the round's start (invocation 1's header `tag-round-20261125T010755Z.json`, and row 0's `gpu_cache_size_before` in `runs/row0-a1/tag-run.json`), 4.7M in invocation 2's header (`tag-round-20261125T060450Z.json`), 4.7M before row 13 (`row13-plan.json`) and 4.7M after it (`row13-end.json`). TR l.48–49: without it every fresh container compiles Whisper's GPU kernels again.
- **OpenVINO's own model cache (`CACHE_DIR`) is not set by the tagged code:** GM l.49 builds `og.WhisperPipeline(local(model), device, word_timestamps=True)`, no `gapcaster/*.py` at the tag sets a cache directory (`git grep`), and the logged environment (TR l.246–247) holds no OpenVINO cache variable.
- **Whether the cache was read in each job: not in the records.** No log line or counter records a cache hit, and an unchanged `du -sh` size cannot show reads.
- Indirect signs only (not proof): the first batch's dialogue map (OpenVINO Whisper) was within 0.4 s of the day's median for every film (row13-a33 against the median of 169: Elephants Dream 18.15 vs 17.75 s, Sintel 18.61 vs 18.96 s, Spring 11.89 vs 11.93 s, Tears of Steel 18.28 vs 18.37 s), which fits a cache already warm from rows 0–12. Model loading (`stages.load_models`) took about 7.7 s for the second film on each card (Spring 7.69 s median, 7.40–8.08; Tears of Steel 7.85, 7.36–8.84) and was bimodal for the first (Elephants Dream 12.60, 7.54–13.51, under 9 s in 10 batches; Sintel 12.44, 7.68–13.57, under 9 s in 7); its cause is not in the records.

## 7. How many times each film ran (EP l.206)

| film | ran | done | failed | card | mode | clip seconds | content minutes done |
|---|---|---|---|---|---|---|---|
| Tears of Steel | 169 | 169 | 0 | 1 (all 169) | station (all 169) | 734.2 | 2,068.00 |
| Spring | 169 | 169 | 0 | 0 (all 169) | station (all 169) | 464.1 | 1,307.22 |
| Elephants Dream | 169 | 169 | 0 | 0 (all 169) | station (all 169) | 653.8 | 1,841.54 |
| Sintel | 169 | 169 | 0 | 1 (all 169) | station (all 169) | 888.0 | 2,501.20 |
| **all** | **676** | **676** | **0** | | | 2,740.1 per batch | **7,717.95** |

Source: `runs/row13-aN/q/queue_summary.json` `films[]` and `q/queue_log.jsonl`. The films loop because the unique CC BY content is about 45 minutes (EP l.206). Elephants Dream and Sintel were looped only after rows 5 and 6 had finished (operator log: `tag_helpers heldout-done exit 0` before invocation 2; TR l.549–551; HP l.177).

## 8. Drift between the first and the last hour (EP l.207; two cards)

**What the protocol leaves open.** EP l.207 does not say what the drift compares, where the hours start or which statistic is used.

**Definition used (primary).** The batches whose `docker run` started in the first 60 minutes of the planned window, [planned start, +3600 s) — row13-a33 to a39, 7 batches — against those that started in its last 60 minutes, [planned end − 3600 s, planned end) — row13-a195 to a201, 7 batches. Each batch is one queue of the same four films on the same cards, so both groups hold the same work; row13-a201, which straddles the planned end, started inside the last hour and belongs to it. Rates are pooled (Σ content / Σ queue `wall_seconds`); the difference is last minus first, with its percentage of first, computed from unrounded values.

| quantity (two cards; per-film rows: per job inside the queue) | first hour (a33–a39) | last hour (a195–a201) | last − first | % |
|---|---|---|---|---|
| **queue rate, pooled (content min per wall min)** | **5.3240** | **5.3842** | **+0.0602** | **+1.13** |
| queue rate, mean of batches | 5.3244 | 5.3856 | +0.0612 | +1.15 |
| queue rate, median batch (as reported, 2 decimals) | 5.34 | 5.43 | +0.09 | +1.69 |
| queue `wall_seconds`, mean | 514.67 | 508.91 | −5.76 | −1.12 |
| Elephants Dream s per content minute, mean (card 0) | 21.29 | 21.04 | −0.24 | −1.14 |
| Sintel s per content minute, mean (card 1) | 19.46 | 19.40 | −0.06 | −0.29 |
| Spring s per content minute, mean (card 0) | 22.66 | 22.81 | +0.16 | +0.69 |
| Tears of Steel s per content minute, mean (card 1) | 18.13 | 17.76 | −0.37 | −2.05 |
| card 0 peak, max of batches (MiB) | 25,804.3 | 25,804.9 | +0.6 | 0.00 |
| card 1 peak, max of batches (MiB) | 25,754.9 | 25,755.5 | +0.6 | 0.00 |
| **Wh per content minute, cards + CPU packages, pooled** | **1.8307** | **1.8154** | **−0.0154** | **−0.84** |
| the same, net of idle | 0.7083 | 0.7054 | −0.0028 | −0.40 |
| mean power, cards + CPU packages (W) | 584.71 | 586.36 | +1.64 | +0.28 |

Medians of the per-film s per content minute (in `results-row-13.json`) move the same way except Elephants Dream (21.1 → 21.1) and Spring (22.8 → 22.7).

**Alternatives (two cards):**
- Batches wholly inside the first 60 minutes after the first batch's start and wholly inside the last 60 minutes before the last batch's end (a33–a38, 6, against a195–a201, 7): pooled rate 5.3353 → 5.3842 (+0.92%); energy 1.8274 → 1.8154 Wh per content minute (−0.66%).
- The primary without row13-a33 (the first batch on freshly started servers): 5.3264 → 5.3842 (+1.08%); energy 1.8309 → 1.8154 (−0.85%).
- Time-sliced, gaps included (each film's content spread evenly over its own run; content inside a 60-minute window per wall minute): first hour of the planned window 5.3036, last hour 5.3771 (+1.39%); the last 60 minutes before the last queue end 5.3366 (+0.62% against the first hour).
- Content of films finished per hour (the most literal "per hour"): 27 films, 307.44 content minutes in the first 60 minutes after the first queue start (5.124) against 29 films, 331.92 in the last 60 minutes before the last queue end (5.532), +7.96%. It moves in whole films (7.7–14.8 content minutes each); the first window holds the queue's start-up (no film finished in its first 245.2 s) and the last ends on a completion, so it mostly measures those edges.
- Least-squares trend over all 169 batches (against `docker run` start time): queue rate +0.00095 per hour (+0.0228 over 24 h, +0.42% of the mean 5.380); queue wall −0.0887 s per hour; Wh per content minute −0.00019 per hour (−0.0046 over 24 h).

**Size.** The per-batch queue rate has an SD of 0.0741 over the 169 batches. Treating batches as independent, the standard error of the difference between two 7-batch means is 0.0741 × √(2/7) = 0.0396, so the primary difference (+0.0602) is about 1.5 standard errors (computed here). Grouped by the hour of the planned window in which they started (24 groups: 23 of 7 batches and one of 8, hour 6), the first hour's pooled rate (5.3240) is the lowest of the 24; hours 2–23 range 5.3386–5.4349, and the last hour (5.3842) lies inside that range.

**Possible confounds (not measured; not over-claimed):**
1. **The first batch on fresh servers.** row13-a33 was the first batch on both newly started servers (containers created 06:04:50Z and 06:06:04Z). Its Elephants Dream job took 245.2 s in the queue against a day's median of 230.7 s, the longest Elephants Dream job of the day, and its Elephants Dream and Sintel shot-facts stages took 99.0 and 109.61 s against medians of 87.61 and 99.96 s. Its card peaks (25,645.8 / 25,685.8 MiB) are the lowest of the day. apt-daily (item 3) was scheduled inside the same batch, so the two cannot be told apart.
2. **The host's apt-daily-upgrade.** Its scheduled time, 2026-11-25T06:19:28Z, is in the pre-launch systemd timer listings (`records/2026-11-25-tag-launch/b70-needs-check.txt` l.10, taken about 01:05Z by its LEFT column; `b70-row13-prep.txt` l.122, about 03:53Z; `dryrun-rows0-13.txt` l.321), and the operator log predicted "next apt-daily-upgrade ~06:19Z" (`~/runs/stage2-rc1-operator.log` l.20). That it fired then and installed nothing comes from the operator's after-run check, which is not in the copied records. That time falls inside row13-a34 (`docker run` 06:15:57–06:24:30Z), in the first hour: a34's queue rate was 5.3664, the 67th slowest of 169 (queue wall 510.6 s against the median 508.7 s). Its CPU or disk use is not in the records.
3. **The host's apt-daily.** The same listings schedule `apt-daily.timer` for 2026-11-25T06:10:54Z (`b70-needs-check.txt` l.9, `b70-row13-prep.txt` l.121, `dryrun-rows0-13.txt` l.320), inside row13-a33 (`docker run` 06:07:17.763Z, end line 06:15:55Z). Whether it ran then, and its load, are not in the records.
4. **The Mac's read-only watcher.** `records/2026-11-25-tag-launch/watch2.log` has 98 ssh polls (about every 15 minutes: pid, `summary.txt` greps, `attempts.tsv`, `df`); 95 fell inside a batch (one each in 95 batches), 4 of them in first-hour batches and 4 in last-hour batches. Median queue rate of batches with a poll 5.3854, without 5.3875.
5. **The disk guard** deleted about 4.1 GB of media 2–61 s after each batch's end line, inside the following batch, in both hours alike (section 11).
6. **An unidentified `/metrics` reader** fetched each server's `/metrics` about every 3.3 s all day (26,247 and 26,227 GETs in row 13's server logs, against the harness's 338 reads per server; 2,498 in invocation 1's gc-vllm-0 log, so not specific to row 13). No tagged script does this; the operator log lists `grafana`, `intel-xpu-prometheus`, `node-exporter` and `xpumd` containers up for 2 weeks.
7. **Host timers whose runs during row 13 are not in the records.** apt-daily ran at 2026-11-24T19:36:44Z and was next due 10 h 34 min later (`b70-needs-check.txt` l.9), so it runs more than once a day; whether and when it ran again after 06:10:54Z is not recorded. `update-notifier-download.timer` ran at 2026-11-24T02:24:51Z and was next due exactly 24 h later (l.8); if it kept that period, its next run (about 2026-11-26T02:24:51Z) fell inside row13-a175 (02:22:48–02:31:06Z). apt-daily-upgrade ran at 2026-11-24T06:04:53Z and was due at 06:19:28Z on 25 Nov, and the launch notes say it runs daily at about 06:00–07:00 UTC (`records/2026-11-25-tag-launch/PLAN.md.launch-notes.diff` l.34); a 26-Nov run before 06:13:24Z would fall in row13-a200 (05:56:02–06:04:37Z) or row13-a201 (06:04:39–06:13:24Z), both in the last-hour group. Whether it fired then is not in the records.

Items 1–3 sit in the first hour; items 4–6 ran in both hours; item 7 could touch the last hour.

## 9. Per-run gates and the full-film subtitle promise (EP l.235, l.259; two-card queue jobs)

Required, not exploratory: on the tag "gate outcomes are reported as passed or not passed", "The gates are checked per run" and "A failed gate is reported, not hidden" (EP l.235); the full-film subtitle promise "is reported for every full-film run that has official subtitles" (EP l.259). EP l.207 does not list them for row 13, but l.235 and l.259 cover every run. These are queue jobs at 16 requests at once without `--inject`, inside the two-card queue: counted apart from one-card runs and never as single-card numbers (EP l.175). EP l.168 confines only the 60 s and 30 GB promises to the Station row.

**A tension the protocol does not resolve.** HP l.177 says the Elephants Dream and Sintel loops of the 24-hour run "measure throughput, not held-out quality", while EP l.235 asks for the gates on every run. Their gate outcomes are reported here because l.235 requires them; they are not held-out quality, and their drafts are never held-out output (HP l.177–178).

- **Section 4 gates per film job** (as the rows 0–12 reading did for row 10's queue jobs, `records/2026-11-25-tag-results/results-rows-0-12.md` l.455–466), over the 676 film jobs: fit passed in 676; detected dialogue 0.0 s passed in 676; content canary (`llm`, no test ran) passed in 676; **shot facts parse as JSON ("every shot on any other film", EP l.245) passed in 457 and NOT PASSED in 219** (Tears of Steel 47, Spring 29, Elephants Dream 28, Sintel 115; 219 parse failures in 80,782 shots, exactly one in each failing job). The excerpt subtitle gate is n/a (full films); the verifier gates are n/a (no `--inject`); the frame check is not checked (EP l.257 names three runs, none in row 13).
- **The full-film subtitle promise (at most 0.25 s per content minute, EP l.23, l.259; 3.06 s on Tears of Steel's 734.2 s), two cards (queue jobs, 16 at once):** met in 162 of 169 Tears of Steel jobs, **not met in 7**: row13-a50 3.31 s, a83 3.23, a95 3.36, a103 3.27, a140 3.07, a162 3.22, a182 3.41. Over all 169 (`--ref-srt TOS-en.srt`, 76 cues, EP l.71–72): 2.14 s median (1.73–3.41), 0.1749 s per content minute (0.1414–0.2787); the most frequent values were 1.97 s (35 jobs) and 2.02 s (21).
- **The other films:** Sintel has official subtitles (HP l.167), but the tagged row-13 queue passes no `--ref-srt` for Sintel (TR l.541–543), so its overlap was not measured: **not in the records** for its 169 jobs. Elephants Dream has no official subtitle file (HP l.11), so the promise does not apply. Spring has no dialogue (EP l.20) and no `--ref-srt`.

## 10. Quality across row 13's film jobs (exploratory; not a row-13 quantity of EP l.207)

Queue jobs without `--inject`, 16 requests at once, inside the two-card queue. Values per film over its 169 jobs, median (range). Elephants Dream and Sintel drafts here are throughput runs, never held-out output (HP l.177–178). The required gates and the subtitle promise are in section 9.

| per job (exploratory) | Tears of Steel | Spring | Elephants Dream | Sintel |
|---|---|---|---|---|
| s per content minute | 17.9 (17.1–19.0) | 22.7 (21.8–23.8) | 21.0 (20.0–22.3) | 19.3 (18.4–20.1) |
| queue seconds | 220.6 (210.4–234.0) | 177.7 (170.4–185.7) | 230.7 (219.8–245.2) | 286.8 (273.5–299.8) |
| lines placed | 68 (60–72) | 75 (73–76) | 61 (56–62) | 101 (97–105) |
| every placed line fits | 169 of 169 jobs | 169 of 169 | 169 of 169 | 169 of 169 |
| left to the describer, sum (jobs with any) | 5 (5) | 76 (74) | 9 (9) | 2 (2) |
| overlap with detected dialogue | 0.0 s in all 169 | 0.0 s in all 169 | 0.0 s in all 169 | 0.0 s in all 169 |
| flagged lines | 6 (1–12) | 8 (3–13) | 7 (2–13) | 12 (4–21) |
| flagged unsupported | 4 (1–10) | 4 (1–8) | 5 (2–9) | 6 (2–13) |
| repeats dropped | 3 (0–8) | 1 (0–2) | 1 (0–4) | 2 (0–8) |
| shots | 130 | 94 | 105 | 149 |
| jobs with a shot-facts parse error (exactly 1 each) | 47 | 29 | 28 | 115 |
| model calls | 290 (279–304) | 254 (246–263) | 239 (229–249) | 369 (360–383) |

- Lines: 51,464 kept, 51,372 placed (the same count as the `lines/ADnnn.wav` files the guard deleted). The 92 not placed are 91 held by the style gate and 1 overflow (row13-a96/sintel). The film logs' only two `[overflow]` entries are row13-a121/tos (rewritten and placed as a fitting line) and row13-a96/sintel (left to the describer).

## 11. Disk guard (Amendment 5, A5 l.763–779)

- **What ran:** `scripts/row13-disk-guard.sh` (sha256 `b02f2c24…2cc9`, equal to A5 l.769, to the guard log's start line and to the file at `bad79f1`), started 2026-11-25T06:04:49Z beside invocation 2 (operator log), outside the tag's checkout.
- **What it deleted:** 54,076 files, 700,652,960,888 bytes (652.53 GiB), in all 169 attempts (a33–a201, none without a deletion): per attempt 320 files median (311–327) and 4,145,910,577 bytes (4,143,995,378–4,147,553,835), about 3.86 GiB against A5 l.767's estimate of "about 4.0 GiB". By kind: `clip.mp4`, `clip_with_ad.mp4`, `ad_track.wav` and `clip16k.wav` 676 each, and 51,372 `lines/ADnnn.wav`. Every path is `runs/row13-a<N>/films/<film>/…(.mp4|.wav)` with N its own attempt (0 exceptions); nothing outside `films/` and no other row. Each attempt's `pruned:` line equals the sum of its `deleted` lines (0 mismatches). No failed deletion.
- **When:** no deletion before its attempt's `attempts.tsv` end line (0) and none before the second of its `tag-run.json`'s file time (0; the copy kept the file times), as A5 l.771 requires. The first deletion of each attempt came 33 s median (2–61 s, the guard's 60 s cycle) after the end line. The last attempt's media went at 06:14:03–06:14:11Z, after `row13-end.json` (06:13:25Z).
- **Free space:** 458G before invocation 2 (operator log l.20); the watcher's `df -BG` saw 448–458 G over its 98 polls (lowest first at 2026-11-26T04:46:51Z); the guard's last line: "row13-end.json present: final pass done, free 451 GiB; exit". The guard logs free space only at its exit; it wrote no `row13-STOP` (A5 l.772), so its checks every 60 s never found less than 60 GiB free. The lowest free space between the watcher's polls is not in the records (each batch writes about 3.86 GiB of media before the guard deletes it).
- **Did any reported quantity need a deleted file? No.** Films done and failed and throughput come from `queue_summary.json`, `queue_log.jsonl`, `tag-process-*` and `tag-run.json`; card memory from `card0.csv`/`card1.csv` and `tag-memory.json`; energy from `energy.json`, `phases.tsv` (whose content seconds the harness read from `queue_summary.json` before writing `tag-run.json`, TR l.367–385) and the power logs; prefix counters from `tag-prefix-*`; quality from `script.json` and `certificate.json`. All exist in the copy; the copy holds no `.mp4` or `.wav` under any row-13 `films/` (A5 l.775). `script.json` still names its deleted line audio, but no number reads it.

## 12. Against row 10 and the R18 rehearsal (labelled)

**Row 10 of this tag (two cards; `records/2026-11-25-tag-results/results-rows-0-12.md` l.208–210, l.227, l.230).** Not like for like: each row-10 queue is four copies of Tears of Steel, and in row10-a28 a Station was taken offline mid-queue.

| | row 10 (three queues, two cards) | row 13 (169 batches, two cards) |
|---|---|---|
| queue rate, content min per wall min | 6.44, 6.38, 5.89 (median 6.38) | 5.39 median (5.15–5.53); 5.337 sustained |
| queue `wall_seconds` | 455.8, 460.2, 499.0 | 508.7 median (495.2–532.1) |
| Wh per content minute (net) | 1.593 (0.665), 1.602 (0.666), 1.694 (0.679) | 1.813 median (1.769–1.883); 1.815 pooled (net 0.704) |
| card 0 peak, MiB | at most 25,727.7 | 25,804.9 |
| card 1 peak, MiB | at most 26,062.8 (row10-a28, after its server restart) | 25,755.5 |

- Row 13's median batch rate is 0.845 of row 10's median (5.39 / 6.38). The records show two differences, each of which would tend to lower it: row 13's film mix (three of its four films need more processing per content minute than Tears of Steel), and its unequal load (card 0 idle for 100.1 s median at the end of every batch, 19.8% of queue wall time; row 10's four equal films have no such tail). Neither is isolated by any run, so no share of the difference is attributed to either.
- Per job, Tears of Steel took 17.9 s per content minute median (17.1–19.0) in row 13's queue jobs.
- Row 10's 12 queue jobs (all Tears of Steel) took 18.6 s median (17.7–22.2).
- Row 13's card 0 peak is 77.2 MiB above row 10's; its card 1 peak is 307.3 MiB below row 10's, whose maximum came after the offline Station's server restarted.
- **The Studio form (EP l.195)** needs a Station rate "with the same films, code and flags"; no tag row gives one for row 13's four-film mix (Spring never ran as a Station row; rows 5 and 6 ran Elephants Dream and Sintel with `--inject 40` at 32 requests at once). Row 13's rate is therefore given as a two-card number only, not in that form.

**R18 rehearsal (22 Nov, commit `bc33d33`, `REHEARSAL=1`; exploratory, not pooled, EP l.133).** RESULTS-B70.md l.594 says its row 13 was "shortened to 9 minutes" with development films only (TR l.542), and gives no row-13 number, so there is nothing to compare for row 13 itself. For reference only, R18's two-card queue row (row 10, l.603) recorded walls of 456.6, 453.9 and 498.4 s, card peaks of at most 25,730 and 26,094 MiB, and 1.57–1.68 Wh per content minute.

## 13. Open, or not in the records

- **Whether the GPU compiler cache (or any OpenVINO cache) was read** in each job: no hit counter or log line; only the mount and the size (4.7M before and after).
- **The idle draw of row 13's restarted servers:** the net figure uses row 7's (invocation 1).
- **The apt-daily-upgrade run of 25 Nov:** its scheduled time (06:19:28Z) is in the pre-launch timer listings (`records/2026-11-25-tag-launch/b70-needs-check.txt` l.10, `b70-row13-prep.txt` l.122, `dryrun-rows0-13.txt` l.321); that it fired then and installed nothing comes from the operator's after-run check, which is not in the copied records; no host CPU, disk or apt log for that minute.
- **Other host timers during row 13:** whether apt-daily ran at its scheduled 06:10:54Z (inside row13-a33) and again later, whether `update-notifier-download` ran about 2026-11-26T02:24:51Z (inside row13-a175), and whether the 26-Nov apt-daily-upgrade fired before row 13 ended (it would fall in row13-a200 or a201, in the last-hour group) (section 8, item 7).
- **The load added by the watcher's polls and by the disk guard,** and the free space between the watcher's polls (about 15 minutes apart; the guard logs free space only at its exit).
- **Sintel's overlap with its official subtitles in row 13:** the tagged queue passes no `--ref-srt` for Sintel (TR l.541–543), so the EP l.259 promise could not be reported for its 169 jobs.
- **Which process read `/metrics` every 3.3 s,** and its load.
- **The watchdog's probe count** (inferred only from the servers' request counts).
- **Per-film card peaks recorded by the harness:** `tag-memory.json` covers each batch as a whole; the per-film peaks above are derived here.
- **A Station-row rate for Spring or for the four-film mix,** which the EP l.195 form would need.
- **R18's shortened row-13 batches:** RESULTS-B70.md reports no number for them, so none is compared.
- **Excluded from the copy:** `frames/`, `review.html`, posters and all media (row 13's media were deleted on the host under A5).
- **Protocol definitions left open and settled here by stated choice:** the window of the sustained rate (section 1), the treatment of the straddling batch row13-a201 (section 1), how the 169 energy phases are combined into one row-13 figure (section 2), what EP l.207 means by "the OpenVINO cache" (section 6), what "drift between the first and the last hour" compares (section 8), and whether row 13 is labelled exploratory (EP l.130–132 against l.154; Labels, at the top).

## Per batch (all 169; two cards per batch)

Columns: start is the `attempts.tsv` start line; process wall from `tag-process-start`/`-end`; queue wall and cmin/wmin (as reported) from `q/queue_summary.json`; s/cmin and placed per film from `films/<film>/script.json` (per job inside the queue), "(yes)" when every placed line fit in all four films; ToS over subtitles from Tears of Steel's `script.json`; peaks from `tag-memory.json`; Wh per content minute (cards and CPU packages; net in brackets) from `energy.json`; guard files from `~/runs/stage2-rc1-row13-guard.log`. In every row: exit 0, counted, 4 films done and 0 failed, content 2,740.1 s, prefix hits and queries 0 in all four reads, and 0 canary rejections, server recoveries, server restarts and calls moved.

| # | start (UTC) | process wall s | queue wall s | cmin/wmin | s/cmin ED · Sintel · Spring · ToS | placed ED/Sin/Spr/ToS (all fit) | ToS over subtitles s | card 0 / card 1 peak MiB | Wh/cmin (net) | guard files |
|---|---|---|---|---|---|---|---|---|---|---|
| a33 | 11-25 06:07:17 | 516.19 | 516.1 | 5.31 | 22.3 · 19.9 · 22.9 · 17.8 | 61/102/75/66 (yes) | 1.97 | 25,645.8 / 25,685.8 | 1.830 (0.704) | 320 |
| a34 | 11-25 06:15:57 | 510.64 | 510.6 | 5.37 | 21.1 · 19.5 · 22.4 · 17.7 | 61/102/75/68 (yes) | 2.02 | 25,725.9 / 25,686.9 | 1.818 (0.705) | 322 |
| a35 | 11-25 06:24:32 | 521.29 | 521.2 | 5.26 | 21.0 · 19.7 · 22.6 · 18.3 | 61/101/75/66 (yes) | 2.86 | 25,726.0 / 25,686.9 | 1.850 (0.714) | 319 |
| a36 | 11-25 06:33:17 | 512.75 | 512.7 | 5.34 | 21.0 · 19.1 · 22.8 · 18.3 | 61/101/76/65 (yes) | 2.87 | 25,797.6 / 25,754.9 | 1.829 (0.711) | 319 |
| a37 | 11-25 06:41:54 | 512.57 | 512.5 | 5.35 | 21.3 · 19.0 · 22.9 · 18.5 | 62/102/74/69 (yes) | 2.74 | 25,795.6 / 25,754.9 | 1.826 (0.708) | 323 |
| a38 | 11-25 06:50:30 | 508.46 | 508.4 | 5.39 | 20.9 · 19.4 · 22.1 · 17.8 | 58/104/76/67 (yes) | 1.78 | 25,804.3 / 25,754.9 | 1.811 (0.702) | 321 |
| a39 | 11-25 06:59:02 | 521.29 | 521.2 | 5.26 | 21.4 · 19.6 · 22.9 · 18.5 | 61/97/74/67 (yes) | 1.97 | 25,804.3 / 25,754.9 | 1.851 (0.714) | 315 |
| a40 | 11-25 07:07:48 | 507.10 | 507.0 | 5.40 | 21.3 · 19.6 · 22.9 · 17.4 | 61/103/75/71 (yes) | 3.02 | 25,804.3 / 25,754.9 | 1.809 (0.703) | 326 |
| a41 | 11-25 07:16:19 | 516.43 | 516.4 | 5.31 | 21.3 · 19.2 · 23.6 · 18.6 | 58/100/75/68 (yes) | 2.39 | 25,804.3 / 25,754.9 | 1.838 (0.712) | 317 |
| a42 | 11-25 07:24:59 | 508.44 | 508.4 | 5.39 | 20.6 · 19.0 · 23.1 · 18.3 | 61/102/75/65 (yes) | 2.40 | 25,797.7 / 25,754.9 | 1.810 (0.701) | 319 |
| a43 | 11-25 07:33:31 | 514.45 | 514.4 | 5.33 | 21.3 · 19.5 · 22.8 · 18.1 | 59/101/76/68 (yes) | 2.42 | 25,804.3 / 25,754.9 | 1.829 (0.707) | 320 |
| a44 | 11-25 07:42:10 | 514.40 | 514.3 | 5.33 | 20.7 · 19.6 · 22.1 · 18.1 | 59/100/75/69 (yes) | 2.16 | 25,804.3 / 25,754.9 | 1.833 (0.712) | 319 |
| a45 | 11-25 07:50:48 | 509.29 | 509.2 | 5.38 | 20.8 · 19.2 · 22.6 · 18.0 | 61/100/74/66 (yes) | 2.03 | 25,804.3 / 25,754.9 | 1.813 (0.702) | 317 |
| a46 | 11-25 07:59:21 | 511.42 | 511.3 | 5.36 | 21.1 · 19.9 · 22.7 · 17.3 | 61/101/74/68 (yes) | 3.02 | 25,794.8 / 25,752.7 | 1.822 (0.707) | 320 |
| a47 | 11-25 08:07:57 | 514.75 | 514.7 | 5.32 | 21.0 · 19.1 · 22.8 · 18.6 | 60/99/73/67 (yes) | 1.83 | 25,804.3 / 25,754.9 | 1.831 (0.709) | 315 |
| a48 | 11-25 08:16:35 | 513.98 | 513.9 | 5.33 | 20.5 · 19.4 · 23.1 · 18.2 | 61/102/76/72 (yes) | 2.10 | 25,804.3 / 25,754.9 | 1.824 (0.703) | 327 |
| a49 | 11-25 08:25:13 | 512.68 | 512.6 | 5.35 | 21.5 · 19.5 · 22.9 · 18.0 | 60/101/76/66 (yes) | 1.83 | 25,804.3 / 25,754.9 | 1.827 (0.709) | 319 |
| a50 | 11-25 08:33:50 | 509.05 | 509.0 | 5.38 | 21.0 · 19.6 · 22.3 · 17.5 | 62/101/76/64 (yes) | 3.31 | 25,795.6 / 25,754.9 | 1.812 (0.702) | 319 |
| a51 | 11-25 08:42:23 | 503.45 | 503.4 | 5.44 | 21.3 · 19.1 · 22.2 · 17.6 | 59/103/75/65 (yes) | 2.31 | 25,797.7 / 25,754.9 | 1.793 (0.696) | 318 |
| a52 | 11-25 08:50:50 | 519.58 | 519.5 | 5.27 | 21.1 · 19.7 · 22.7 · 18.2 | 59/104/75/65 (yes) | 2.73 | 25,795.6 / 25,754.9 | 1.844 (0.711) | 319 |
| a53 | 11-25 08:59:33 | 501.21 | 501.1 | 5.47 | 21.0 · 19.3 · 22.3 · 17.3 | 61/102/75/70 (yes) | 1.97 | 25,795.6 / 25,748.8 | 1.783 (0.690) | 324 |
| a54 | 11-25 09:07:58 | 501.68 | 501.6 | 5.46 | 21.0 · 19.0 · 23.2 · 17.8 | 58/100/76/68 (yes) | 2.28 | 25,797.7 / 25,755.5 | 1.793 (0.699) | 318 |
| a55 | 11-25 09:16:24 | 511.81 | 511.7 | 5.35 | 21.3 · 19.4 · 23.1 · 17.9 | 57/102/75/66 (yes) | 2.34 | 25,804.3 / 25,755.5 | 1.822 (0.706) | 316 |
| a56 | 11-25 09:25:00 | 496.19 | 496.1 | 5.52 | 21.1 · 19.2 · 22.3 · 17.1 | 60/100/74/67 (yes) | 2.97 | 25,804.9 / 25,753.3 | 1.771 (0.689) | 317 |
| a57 | 11-25 09:33:20 | 508.79 | 508.7 | 5.39 | 20.8 · 19.3 · 21.8 · 17.8 | 62/100/76/69 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.804 (0.694) | 323 |
| a58 | 11-25 09:41:53 | 517.71 | 517.6 | 5.29 | 21.1 · 19.7 · 23.0 · 18.0 | 57/102/73/66 (yes) | 2.18 | 25,796.2 / 25,755.5 | 1.842 (0.714) | 314 |
| a59 | 11-25 09:50:34 | 510.76 | 510.7 | 5.37 | 20.5 · 19.1 · 22.5 · 18.3 | 60/101/74/65 (yes) | 2.10 | 25,804.9 / 25,749.4 | 1.813 (0.699) | 316 |
| a60 | 11-25 09:59:09 | 504.07 | 504.0 | 5.44 | 20.7 · 18.7 · 23.3 · 18.2 | 60/102/74/65 (yes) | 2.41 | 25,804.9 / 25,755.5 | 1.800 (0.700) | 317 |
| a61 | 11-25 10:07:37 | 519.20 | 519.1 | 5.28 | 20.9 · 19.6 · 22.5 · 18.3 | 62/99/75/72 (yes) | 2.32 | 25,804.9 / 25,755.5 | 1.845 (0.713) | 324 |
| a62 | 11-25 10:16:20 | 505.69 | 505.6 | 5.42 | 21.2 · 19.5 · 22.9 · 17.5 | 59/100/75/65 (yes) | 1.97 | 25,804.9 / 25,753.3 | 1.801 (0.699) | 315 |
| a63 | 11-25 10:24:49 | 532.23 | 532.1 | 5.15 | 21.0 · 20.1 · 22.5 · 18.8 | 60/100/74/69 (yes) | 2.85 | 25,804.9 / 25,755.5 | 1.883 (0.723) | 319 |
| a64 | 11-25 10:33:46 | 499.58 | 499.5 | 5.49 | 21.4 · 19.0 · 23.2 · 17.5 | 61/102/74/68 (yes) | 2.02 | 25,796.2 / 25,755.5 | 1.793 (0.704) | 321 |
| a65 | 11-25 10:42:09 | 516.27 | 516.2 | 5.31 | 21.1 · 19.9 · 22.3 · 17.8 | 60/102/76/65 (yes) | 1.92 | 25,798.3 / 25,755.5 | 1.836 (0.711) | 319 |
| a66 | 11-25 10:50:49 | 505.77 | 505.7 | 5.42 | 20.8 · 19.4 · 22.7 · 17.6 | 61/104/76/67 (yes) | 2.35 | 25,804.9 / 25,755.5 | 1.801 (0.698) | 324 |
| a67 | 11-25 10:59:19 | 499.87 | 499.8 | 5.48 | 21.0 · 19.3 · 23.0 · 17.3 | 60/100/74/69 (yes) | 2.28 | 25,804.9 / 25,755.5 | 1.788 (0.698) | 319 |
| a68 | 11-25 11:07:43 | 508.83 | 508.8 | 5.39 | 21.2 · 19.0 · 23.0 · 18.3 | 60/103/76/70 (yes) | 2.14 | 25,798.2 / 25,755.5 | 1.812 (0.703) | 325 |
| a69 | 11-25 11:16:15 | 505.12 | 505.0 | 5.43 | 21.6 · 19.4 · 22.6 · 17.5 | 61/102/75/67 (yes) | 2.23 | 25,804.9 / 25,755.5 | 1.799 (0.698) | 321 |
| a70 | 11-25 11:24:44 | 508.04 | 508.0 | 5.39 | 20.8 · 19.2 · 23.7 · 17.9 | 61/101/76/65 (yes) | 3.02 | 25,804.9 / 25,755.5 | 1.813 (0.706) | 319 |
| a71 | 11-25 11:33:16 | 508.80 | 508.7 | 5.39 | 20.8 · 19.0 · 23.2 · 18.3 | 59/101/74/64 (yes) | 1.78 | 25,804.9 / 25,755.5 | 1.813 (0.703) | 314 |
| a72 | 11-25 11:41:49 | 497.96 | 497.9 | 5.50 | 21.0 · 18.8 · 22.5 · 17.6 | 60/102/73/65 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.774 (0.688) | 316 |
| a73 | 11-25 11:50:11 | 506.61 | 506.5 | 5.41 | 20.9 · 19.0 · 23.3 · 18.0 | 60/100/75/70 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.806 (0.701) | 321 |
| a74 | 11-25 11:58:41 | 505.71 | 505.6 | 5.42 | 21.0 · 19.2 · 22.5 · 17.6 | 58/103/75/66 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.800 (0.697) | 318 |
| a75 | 11-25 12:07:11 | 521.09 | 521.0 | 5.26 | 21.1 · 19.8 · 23.2 · 18.4 | 61/103/75/70 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.853 (0.717) | 325 |
| a76 | 11-25 12:15:56 | 510.96 | 510.9 | 5.36 | 21.2 · 19.6 · 22.9 · 17.8 | 61/101/76/69 (yes) | 2.30 | 25,804.9 / 25,755.5 | 1.821 (0.706) | 323 |
| a77 | 11-25 12:24:31 | 502.07 | 502.0 | 5.46 | 21.2 · 18.9 · 22.2 · 17.9 | 61/102/74/68 (yes) | 1.97 | 25,796.9 / 25,749.4 | 1.790 (0.695) | 321 |
| a78 | 11-25 12:32:57 | 512.80 | 512.7 | 5.34 | 20.9 · 18.9 · 22.2 · 18.6 | 59/101/73/70 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.822 (0.704) | 319 |
| a79 | 11-25 12:41:34 | 512.18 | 512.1 | 5.35 | 20.8 · 19.0 · 22.0 · 18.5 | 58/100/76/61 (yes) | 1.73 | 25,802.2 / 25,755.5 | 1.815 (0.698) | 311 |
| a80 | 11-25 12:50:10 | 508.72 | 508.6 | 5.39 | 21.4 · 18.9 · 22.7 · 18.3 | 60/104/76/67 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.810 (0.701) | 323 |
| a81 | 11-25 12:58:42 | 503.77 | 503.7 | 5.44 | 21.1 · 19.3 · 22.3 · 17.5 | 60/104/76/67 (yes) | 2.49 | 25,804.9 / 25,755.5 | 1.800 (0.701) | 323 |
| a82 | 11-25 13:07:10 | 504.16 | 504.1 | 5.44 | 21.1 · 19.1 · 22.5 · 17.6 | 58/100/76/64 (yes) | 1.97 | 25,796.2 / 25,755.5 | 1.792 (0.693) | 314 |
| a83 | 11-25 13:15:38 | 506.52 | 506.4 | 5.41 | 21.1 · 19.4 · 23.6 · 17.6 | 57/103/75/68 (yes) | 3.23 | 25,804.9 / 25,755.5 | 1.808 (0.703) | 319 |
| a84 | 11-25 13:24:09 | 505.58 | 505.5 | 5.42 | 21.0 · 19.2 · 23.1 · 17.8 | 61/103/74/68 (yes) | 2.67 | 25,804.9 / 25,755.5 | 1.808 (0.706) | 322 |
| a85 | 11-25 13:32:38 | 507.36 | 507.3 | 5.40 | 20.5 · 19.8 · 22.6 · 17.2 | 62/100/73/70 (yes) | 2.02 | 25,794.6 / 25,755.5 | 1.804 (0.697) | 321 |
| a86 | 11-25 13:41:10 | 508.85 | 508.8 | 5.39 | 21.2 · 19.2 · 23.3 · 18.0 | 58/101/74/67 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.815 (0.705) | 316 |
| a87 | 11-25 13:49:42 | 508.75 | 508.7 | 5.39 | 20.8 · 19.5 · 23.1 · 17.6 | 61/102/74/69 (yes) | 2.36 | 25,798.2 / 25,755.5 | 1.814 (0.705) | 322 |
| a88 | 11-25 13:58:15 | 499.76 | 499.7 | 5.48 | 20.8 · 18.9 · 22.2 · 17.6 | 61/100/74/68 (yes) | 2.83 | 25,796.2 / 25,755.5 | 1.780 (0.690) | 319 |
| a89 | 11-25 14:06:39 | 510.79 | 510.7 | 5.37 | 20.7 · 19.6 · 23.0 · 17.6 | 62/102/76/67 (yes) | 2.32 | 25,796.2 / 25,755.5 | 1.816 (0.702) | 323 |
| a90 | 11-25 14:15:13 | 519.73 | 519.6 | 5.27 | 21.0 · 19.7 · 22.1 · 18.2 | 60/102/76/65 (yes) | 2.22 | 25,804.9 / 25,749.4 | 1.843 (0.710) | 319 |
| a91 | 11-25 14:23:57 | 506.68 | 506.6 | 5.41 | 20.8 · 19.2 · 23.6 · 17.8 | 60/101/74/67 (yes) | 1.98 | 25,804.9 / 25,755.5 | 1.805 (0.700) | 318 |
| a92 | 11-25 14:32:28 | 511.04 | 511.0 | 5.36 | 20.5 · 19.0 · 23.3 · 18.4 | 61/103/76/68 (yes) | 2.86 | 25,804.9 / 25,755.5 | 1.817 (0.702) | 324 |
| a93 | 11-25 14:41:03 | 506.68 | 506.6 | 5.41 | 21.1 · 19.0 · 22.6 · 18.1 | 61/103/74/67 (yes) | 2.41 | 25,804.9 / 25,755.5 | 1.803 (0.698) | 321 |
| a94 | 11-25 14:49:33 | 507.22 | 507.1 | 5.40 | 21.1 · 19.0 · 23.0 · 18.2 | 61/100/74/69 (yes) | 3.03 | 25,804.9 / 25,755.5 | 1.805 (0.699) | 320 |
| a95 | 11-25 14:58:04 | 505.07 | 505.0 | 5.43 | 21.1 · 19.1 · 22.9 · 17.7 | 60/100/73/69 (yes) | 3.36 | 25,802.2 / 25,755.5 | 1.802 (0.701) | 318 |
| a96 | 11-25 15:06:34 | 508.30 | 508.2 | 5.39 | 20.9 · 19.0 · 22.6 · 18.2 | 61/101/74/65 (yes) | 2.41 | 25,794.6 / 25,755.5 | 1.806 (0.698) | 317 |
| a97 | 11-25 15:15:06 | 508.61 | 508.5 | 5.39 | 21.2 · 19.0 · 23.6 · 18.2 | 60/104/75/65 (yes) | 2.39 | 25,794.6 / 25,755.5 | 1.815 (0.706) | 320 |
| a98 | 11-25 15:23:38 | 510.10 | 510.0 | 5.37 | 20.7 · 19.3 · 22.9 · 17.9 | 62/102/76/68 (yes) | 2.13 | 25,796.2 / 25,755.5 | 1.814 (0.702) | 324 |
| a99 | 11-25 15:32:12 | 505.48 | 505.4 | 5.42 | 21.1 · 19.1 · 22.8 · 17.9 | 60/102/74/65 (yes) | 2.72 | 25,804.9 / 25,755.5 | 1.800 (0.698) | 317 |
| a100 | 11-25 15:40:42 | 505.76 | 505.7 | 5.42 | 20.6 · 18.9 · 22.2 · 18.2 | 61/103/75/71 (yes) | 2.18 | 25,804.9 / 25,755.5 | 1.801 (0.698) | 326 |
| a101 | 11-25 15:49:12 | 500.19 | 500.1 | 5.48 | 21.1 · 19.1 · 23.1 · 17.4 | 60/105/74/65 (yes) | 2.74 | 25,794.3 / 25,755.5 | 1.786 (0.695) | 320 |
| a102 | 11-25 15:57:36 | 517.19 | 517.1 | 5.30 | 21.0 · 19.4 · 22.0 · 18.4 | 61/101/74/67 (yes) | 1.97 | 25,794.3 / 25,755.5 | 1.838 (0.710) | 319 |
| a103 | 11-25 16:06:17 | 500.31 | 500.2 | 5.48 | 20.7 · 19.2 · 23.2 · 17.3 | 59/101/73/66 (yes) | 3.27 | 25,794.6 / 25,755.5 | 1.784 (0.693) | 315 |
| a104 | 11-25 16:14:41 | 510.63 | 510.5 | 5.37 | 20.8 · 19.3 · 22.6 · 18.1 | 61/103/75/65 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.819 (0.705) | 320 |
| a105 | 11-25 16:23:15 | 522.31 | 522.2 | 5.25 | 20.8 · 19.8 · 22.5 · 18.5 | 61/100/75/67 (yes) | 1.97 | 25,798.3 / 25,755.5 | 1.854 (0.715) | 319 |
| a106 | 11-25 16:32:02 | 516.85 | 516.8 | 5.30 | 20.9 · 19.8 · 22.6 · 17.9 | 60/104/76/66 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.837 (0.710) | 322 |
| a107 | 11-25 16:40:42 | 517.60 | 517.5 | 5.29 | 21.1 · 19.2 · 22.7 · 18.7 | 61/101/73/67 (yes) | 2.45 | 25,804.9 / 25,753.3 | 1.843 (0.715) | 318 |
| a108 | 11-25 16:49:24 | 503.63 | 503.6 | 5.44 | 20.6 · 18.9 · 22.5 · 18.0 | 62/100/76/67 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.801 (0.703) | 321 |
| a109 | 11-25 16:57:51 | 495.29 | 495.2 | 5.53 | 21.1 · 18.7 · 22.2 · 17.4 | 60/104/74/68 (yes) | 2.02 | 25,798.2 / 25,755.5 | 1.769 (0.689) | 322 |
| a110 | 11-25 17:06:11 | 519.09 | 519.0 | 5.28 | 21.0 · 19.3 · 22.4 · 18.7 | 60/101/73/68 (yes) | 1.97 | 25,798.2 / 25,755.5 | 1.840 (0.708) | 318 |
| a111 | 11-25 17:14:54 | 501.91 | 501.8 | 5.46 | 21.1 · 19.3 · 22.7 · 17.4 | 59/102/75/69 (yes) | 2.03 | 25,804.9 / 25,749.4 | 1.793 (0.698) | 321 |
| a112 | 11-25 17:23:20 | 518.89 | 518.8 | 5.28 | 21.0 · 19.3 · 23.1 · 18.7 | 61/100/74/69 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.847 (0.715) | 320 |
| a113 | 11-25 17:32:02 | 512.55 | 512.5 | 5.35 | 21.2 · 19.4 · 23.0 · 18.2 | 61/100/74/67 (yes) | 1.97 | 25,798.3 / 25,755.5 | 1.828 (0.710) | 318 |
| a114 | 11-25 17:40:39 | 509.54 | 509.5 | 5.38 | 20.7 · 19.3 · 22.3 · 18.0 | 61/102/75/66 (yes) | 1.97 | 25,802.2 / 25,755.5 | 1.815 (0.704) | 320 |
| a115 | 11-25 17:49:12 | 511.77 | 511.7 | 5.35 | 20.9 · 19.2 · 23.5 · 18.3 | 61/101/74/63 (yes) | 1.83 | 25,798.3 / 25,755.5 | 1.825 (0.709) | 315 |
| a116 | 11-25 17:57:48 | 510.64 | 510.6 | 5.37 | 21.6 · 19.8 · 23.5 · 17.5 | 60/103/76/71 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.822 (0.709) | 326 |
| a117 | 11-25 18:06:23 | 527.99 | 527.9 | 5.19 | 21.1 · 20.0 · 23.1 · 18.6 | 61/102/73/67 (yes) | 2.32 | 25,804.9 / 25,755.5 | 1.877 (0.726) | 319 |
| a118 | 11-25 18:15:15 | 517.26 | 517.2 | 5.30 | 21.5 · 19.2 · 22.1 · 18.6 | 61/103/76/66 (yes) | 2.92 | 25,794.2 / 25,755.5 | 1.838 (0.710) | 322 |
| a119 | 11-25 18:23:56 | 516.17 | 516.1 | 5.31 | 21.2 · 19.5 · 22.7 · 18.2 | 61/103/74/65 (yes) | 2.79 | 25,804.9 / 25,755.5 | 1.835 (0.710) | 319 |
| a120 | 11-25 18:32:36 | 505.58 | 505.5 | 5.42 | 20.8 · 19.1 · 22.9 · 17.8 | 60/104/75/69 (yes) | 2.55 | 25,804.9 / 25,755.5 | 1.799 (0.696) | 324 |
| a121 | 11-25 18:41:05 | 517.19 | 517.1 | 5.30 | 20.6 · 19.6 · 22.4 · 18.2 | 59/101/76/68 (yes) | 2.79 | 25,798.3 / 25,755.5 | 1.833 (0.705) | 320 |
| a122 | 11-25 18:49:47 | 509.00 | 508.9 | 5.38 | 20.7 · 19.4 · 22.5 · 17.7 | 59/101/74/66 (yes) | 2.36 | 25,804.9 / 25,755.5 | 1.807 (0.697) | 316 |
| a123 | 11-25 18:58:19 | 507.12 | 507.0 | 5.40 | 20.5 · 19.5 · 23.1 · 17.5 | 62/99/74/69 (yes) | 2.18 | 25,794.3 / 25,749.4 | 1.805 (0.699) | 320 |
| a124 | 11-25 19:06:51 | 507.42 | 507.4 | 5.40 | 21.0 · 19.5 · 22.2 · 17.5 | 61/100/75/70 (yes) | 2.34 | 25,804.9 / 25,755.5 | 1.800 (0.693) | 322 |
| a125 | 11-25 19:15:22 | 508.48 | 508.4 | 5.39 | 21.3 · 19.4 · 23.4 · 17.7 | 61/101/75/70 (yes) | 2.02 | 25,796.9 / 25,755.5 | 1.813 (0.704) | 323 |
| a126 | 11-25 19:23:54 | 506.05 | 506.0 | 5.42 | 21.0 · 19.2 · 23.0 · 17.8 | 58/98/74/68 (yes) | 2.40 | 25,794.3 / 25,755.5 | 1.802 (0.699) | 314 |
| a127 | 11-25 19:32:24 | 507.28 | 507.2 | 5.40 | 20.6 · 19.2 · 22.7 · 17.8 | 62/102/75/68 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.800 (0.694) | 323 |
| a128 | 11-25 19:40:56 | 498.10 | 498.0 | 5.50 | 20.8 · 19.0 · 22.2 · 17.3 | 61/103/75/67 (yes) | 2.02 | 25,798.3 / 25,749.5 | 1.777 (0.691) | 322 |
| a129 | 11-25 19:49:18 | 519.40 | 519.3 | 5.28 | 21.3 · 19.6 · 23.3 · 18.3 | 61/103/73/67 (yes) | 2.73 | 25,804.9 / 25,755.5 | 1.847 (0.714) | 320 |
| a130 | 11-25 19:58:01 | 496.98 | 496.9 | 5.51 | 20.4 · 18.9 · 22.6 · 17.4 | 61/103/74/66 (yes) | 2.14 | 25,804.9 / 25,754.1 | 1.770 (0.686) | 320 |
| a131 | 11-25 20:06:22 | 515.98 | 515.9 | 5.31 | 21.6 · 19.6 · 23.2 · 18.0 | 57/100/74/69 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.838 (0.712) | 316 |
| a132 | 11-25 20:15:02 | 514.54 | 514.5 | 5.33 | 21.2 · 19.6 · 22.5 · 17.9 | 61/101/74/65 (yes) | 2.24 | 25,794.8 / 25,755.5 | 1.828 (0.706) | 317 |
| a133 | 11-25 20:23:40 | 501.70 | 501.6 | 5.46 | 21.2 · 19.2 · 22.4 · 17.4 | 61/101/75/70 (yes) | 2.64 | 25,794.6 / 25,755.5 | 1.788 (0.694) | 323 |
| a134 | 11-25 20:32:06 | 506.64 | 506.6 | 5.41 | 21.0 · 19.3 · 22.2 · 17.7 | 61/101/75/70 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.806 (0.701) | 323 |
| a135 | 11-25 20:40:37 | 524.78 | 524.7 | 5.22 | 20.7 · 19.6 · 22.7 · 18.7 | 62/100/75/69 (yes) | 2.14 | 25,802.2 / 25,755.5 | 1.860 (0.715) | 322 |
| a136 | 11-25 20:49:25 | 517.11 | 517.0 | 5.30 | 20.6 · 19.3 · 23.2 · 18.6 | 58/101/74/66 (yes) | 2.04 | 25,804.9 / 25,755.5 | 1.839 (0.712) | 315 |
| a137 | 11-25 20:58:06 | 508.45 | 508.4 | 5.39 | 21.2 · 19.0 · 23.2 · 18.1 | 61/100/74/66 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.816 (0.708) | 317 |
| a138 | 11-25 21:06:39 | 496.91 | 496.8 | 5.52 | 20.9 · 19.1 · 22.4 · 17.2 | 60/102/75/70 (yes) | 2.82 | 25,804.9 / 25,755.5 | 1.776 (0.692) | 323 |
| a139 | 11-25 21:15:00 | 508.01 | 507.9 | 5.39 | 21.1 · 19.2 · 23.0 · 18.0 | 59/104/75/70 (yes) | 1.97 | 25,798.3 / 25,755.5 | 1.812 (0.704) | 324 |
| a140 | 11-25 21:23:32 | 504.47 | 504.4 | 5.43 | 21.2 · 18.7 · 22.5 · 18.2 | 60/101/75/66 (yes) | 3.07 | 25,804.9 / 25,755.5 | 1.797 (0.697) | 318 |
| a141 | 11-25 21:32:00 | 505.83 | 505.7 | 5.42 | 20.9 · 18.9 · 22.8 · 18.1 | 61/101/75/69 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.806 (0.703) | 322 |
| a142 | 11-25 21:40:30 | 513.59 | 513.5 | 5.34 | 21.4 · 19.4 · 23.2 · 18.3 | 60/100/74/70 (yes) | 2.94 | 25,804.9 / 25,755.5 | 1.827 (0.707) | 320 |
| a143 | 11-25 21:49:07 | 521.10 | 521.0 | 5.26 | 21.0 · 19.7 · 22.8 · 18.3 | 61/100/74/70 (yes) | 2.26 | 25,794.3 / 25,755.5 | 1.852 (0.716) | 321 |
| a144 | 11-25 21:57:52 | 498.11 | 498.0 | 5.50 | 21.1 · 18.8 · 23.6 · 17.6 | 62/101/76/70 (yes) | 2.11 | 25,798.2 / 25,755.5 | 1.787 (0.701) | 325 |
| a145 | 11-25 22:06:14 | 509.94 | 509.9 | 5.37 | 21.1 · 19.5 · 23.6 · 17.8 | 59/102/74/68 (yes) | 2.31 | 25,804.9 / 25,754.3 | 1.824 (0.712) | 319 |
| a146 | 11-25 22:14:48 | 508.79 | 508.7 | 5.39 | 20.7 · 19.3 · 23.3 · 17.8 | 62/100/74/66 (yes) | 2.28 | 25,804.9 / 25,753.3 | 1.811 (0.701) | 318 |
| a147 | 11-25 22:23:21 | 510.39 | 510.3 | 5.37 | 21.3 · 18.9 · 22.1 · 18.4 | 60/100/75/66 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.813 (0.700) | 317 |
| a148 | 11-25 22:31:55 | 513.98 | 513.9 | 5.33 | 21.0 · 19.2 · 23.4 · 18.4 | 60/104/74/69 (yes) | 2.10 | 25,796.2 / 25,755.5 | 1.831 (0.710) | 323 |
| a149 | 11-25 22:40:33 | 500.43 | 500.3 | 5.48 | 20.7 · 19.1 · 23.5 · 17.6 | 59/103/75/71 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.792 (0.701) | 324 |
| a150 | 11-25 22:48:58 | 510.79 | 510.7 | 5.37 | 21.4 · 19.3 · 23.5 · 18.0 | 60/99/75/65 (yes) | 1.73 | 25,804.9 / 25,755.5 | 1.819 (0.705) | 315 |
| a151 | 11-25 22:57:32 | 509.88 | 509.8 | 5.37 | 21.1 · 19.6 · 23.1 · 17.5 | 62/102/75/68 (yes) | 2.18 | 25,804.9 / 25,755.5 | 1.816 (0.704) | 323 |
| a152 | 11-25 23:06:06 | 516.55 | 516.5 | 5.31 | 21.0 · 19.2 · 22.6 · 18.5 | 60/102/75/68 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.838 (0.712) | 321 |
| a153 | 11-25 23:14:47 | 505.51 | 505.4 | 5.42 | 20.9 · 19.4 · 23.2 · 17.6 | 61/101/74/70 (yes) | 1.97 | 25,804.9 / 25,753.3 | 1.807 (0.705) | 322 |
| a154 | 11-25 23:23:16 | 509.13 | 509.1 | 5.38 | 21.2 · 19.5 · 23.1 · 17.7 | 61/101/74/65 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.813 (0.703) | 317 |
| a155 | 11-25 23:31:49 | 505.45 | 505.4 | 5.42 | 21.2 · 19.5 · 22.3 · 17.3 | 60/101/74/66 (yes) | 2.97 | 25,798.2 / 25,753.3 | 1.799 (0.696) | 317 |
| a156 | 11-25 23:40:19 | 505.15 | 505.1 | 5.43 | 20.8 · 19.2 · 22.6 · 17.7 | 60/101/76/71 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.800 (0.698) | 324 |
| a157 | 11-25 23:48:48 | 522.90 | 522.8 | 5.24 | 21.4 · 20.1 · 22.0 · 17.9 | 59/102/76/64 (yes) | 1.78 | 25,802.2 / 25,755.5 | 1.856 (0.715) | 317 |
| a158 | 11-25 23:57:35 | 508.20 | 508.1 | 5.39 | 20.3 · 19.3 · 22.9 · 17.9 | 61/98/75/68 (yes) | 3.02 | 25,796.9 / 25,755.5 | 1.806 (0.698) | 318 |
| a159 | 11-26 00:06:07 | 506.57 | 506.5 | 5.41 | 20.9 · 19.1 · 22.9 · 17.9 | 61/102/74/69 (yes) | 1.97 | 25,804.9 / 25,749.4 | 1.807 (0.703) | 322 |
| a160 | 11-26 00:14:38 | 499.29 | 499.2 | 5.49 | 20.9 · 19.1 · 22.8 · 17.4 | 58/104/76/66 (yes) | 2.25 | 25,794.6 / 25,755.5 | 1.782 (0.693) | 320 |
| a161 | 11-26 00:23:01 | 508.66 | 508.6 | 5.39 | 20.9 · 19.0 · 22.4 · 18.3 | 61/102/76/60 (yes) | 1.73 | 25,804.9 / 25,749.4 | 1.808 (0.699) | 315 |
| a162 | 11-26 00:31:33 | 505.37 | 505.3 | 5.42 | 20.8 · 19.3 · 22.4 · 17.6 | 59/101/76/71 (yes) | 3.22 | 25,804.9 / 25,755.5 | 1.801 (0.699) | 323 |
| a163 | 11-26 00:40:03 | 498.76 | 498.7 | 5.49 | 21.1 · 19.2 · 23.1 · 17.3 | 59/102/74/67 (yes) | 2.30 | 25,804.9 / 25,755.5 | 1.782 (0.694) | 318 |
| a164 | 11-26 00:48:25 | 510.77 | 510.7 | 5.37 | 21.3 · 19.1 · 23.2 · 18.3 | 60/104/74/69 (yes) | 2.02 | 25,798.2 / 25,755.5 | 1.822 (0.708) | 323 |
| a165 | 11-26 00:57:00 | 511.05 | 511.0 | 5.36 | 21.0 · 19.2 · 22.0 · 18.2 | 61/101/74/67 (yes) | 3.02 | 25,797.5 / 25,755.5 | 1.817 (0.702) | 319 |
| a166 | 11-26 01:05:35 | 511.69 | 511.6 | 5.36 | 21.3 · 19.2 · 23.8 · 18.2 | 61/101/74/66 (yes) | 1.97 | 25,794.3 / 25,755.5 | 1.823 (0.707) | 318 |
| a167 | 11-26 01:14:11 | 502.47 | 502.4 | 5.45 | 20.3 · 19.2 · 22.9 · 17.5 | 61/103/75/70 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.795 (0.699) | 325 |
| a168 | 11-26 01:22:37 | 504.51 | 504.5 | 5.43 | 20.9 · 19.0 · 23.5 · 17.9 | 62/103/75/68 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.801 (0.701) | 324 |
| a169 | 11-26 01:31:06 | 509.85 | 509.8 | 5.38 | 20.8 · 19.5 · 22.2 · 17.7 | 61/102/75/67 (yes) | 2.75 | 25,804.9 / 25,755.5 | 1.815 (0.704) | 321 |
| a170 | 11-26 01:39:40 | 524.81 | 524.7 | 5.22 | 21.2 · 20.0 · 23.8 · 18.4 | 61/103/76/68 (yes) | 2.00 | 25,804.9 / 25,755.5 | 1.871 (0.726) | 324 |
| a171 | 11-26 01:48:28 | 513.81 | 513.7 | 5.33 | 20.9 · 19.9 · 23.1 · 17.6 | 61/101/76/67 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.829 (0.709) | 321 |
| a172 | 11-26 01:57:06 | 514.48 | 514.4 | 5.33 | 20.0 · 19.1 · 22.3 · 18.6 | 60/101/75/68 (yes) | 2.91 | 25,804.9 / 25,749.5 | 1.828 (0.706) | 320 |
| a173 | 11-26 02:05:45 | 512.58 | 512.5 | 5.35 | 21.0 · 19.1 · 22.8 · 18.4 | 61/103/75/68 (yes) | 2.28 | 25,796.2 / 25,755.5 | 1.826 (0.708) | 323 |
| a174 | 11-26 02:14:21 | 502.47 | 502.4 | 5.45 | 21.0 · 19.2 · 22.5 · 17.5 | 59/100/76/66 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.793 (0.697) | 317 |
| a175 | 11-26 02:22:48 | 496.50 | 496.4 | 5.52 | 20.6 · 18.4 · 22.3 · 17.9 | 62/101/75/64 (yes) | 2.09 | 25,796.2 / 25,755.5 | 1.777 (0.695) | 318 |
| a176 | 11-26 02:31:08 | 518.66 | 518.6 | 5.28 | 21.2 · 20.0 · 22.7 · 17.8 | 61/103/75/68 (yes) | 2.30 | 25,804.9 / 25,755.5 | 1.847 (0.716) | 323 |
| a177 | 11-26 02:39:51 | 504.72 | 504.7 | 5.43 | 20.8 · 19.3 · 22.1 · 17.6 | 62/102/75/68 (yes) | 1.97 | 25,796.2 / 25,753.3 | 1.790 (0.689) | 323 |
| a178 | 11-26 02:48:19 | 528.40 | 528.3 | 5.19 | 20.9 · 19.6 · 23.6 · 19.0 | 60/100/75/66 (yes) | 2.76 | 25,802.2 / 25,755.5 | 1.877 (0.725) | 317 |
| a179 | 11-26 02:57:12 | 512.34 | 512.3 | 5.35 | 21.1 · 19.3 · 22.9 · 18.1 | 59/101/75/68 (yes) | 2.24 | 25,796.9 / 25,755.5 | 1.824 (0.707) | 319 |
| a180 | 11-26 03:05:48 | 511.18 | 511.1 | 5.36 | 21.1 · 19.7 · 22.2 · 17.5 | 58/101/74/67 (yes) | 2.64 | 25,804.9 / 25,755.5 | 1.811 (0.697) | 316 |
| a181 | 11-26 03:14:23 | 510.72 | 510.6 | 5.37 | 21.5 · 19.4 · 22.6 · 18.0 | 60/102/75/68 (yes) | 2.37 | 25,794.6 / 25,753.3 | 1.817 (0.704) | 321 |
| a182 | 11-26 03:22:58 | 504.39 | 504.3 | 5.43 | 20.8 · 19.1 · 23.2 · 17.8 | 60/102/74/65 (yes) | 3.41 | 25,804.9 / 25,755.5 | 1.803 (0.703) | 317 |
| a183 | 11-26 03:31:26 | 504.26 | 504.2 | 5.43 | 21.2 · 19.4 · 22.2 · 17.4 | 59/103/74/68 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.798 (0.698) | 320 |
| a184 | 11-26 03:39:55 | 510.61 | 510.5 | 5.37 | 21.5 · 19.1 · 22.1 · 18.1 | 62/102/74/71 (yes) | 2.32 | 25,796.2 / 25,755.5 | 1.819 (0.705) | 325 |
| a185 | 11-26 03:48:29 | 506.21 | 506.1 | 5.41 | 21.7 · 19.2 · 22.7 · 17.7 | 61/105/76/67 (yes) | 2.11 | 25,794.3 / 25,755.5 | 1.802 (0.698) | 325 |
| a186 | 11-26 03:56:59 | 497.45 | 497.4 | 5.51 | 21.2 · 19.0 · 23.2 · 17.4 | 61/103/76/69 (yes) | 2.92 | 25,804.9 / 25,755.5 | 1.782 (0.697) | 325 |
| a187 | 11-26 04:05:21 | 496.20 | 496.1 | 5.52 | 20.6 · 18.4 · 22.6 · 18.1 | 60/104/75/64 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.774 (0.692) | 319 |
| a188 | 11-26 04:13:41 | 518.81 | 518.7 | 5.28 | 21.2 · 20.1 · 23.8 · 17.7 | 57/103/74/72 (yes) | 2.91 | 25,804.9 / 25,753.3 | 1.852 (0.721) | 322 |
| a189 | 11-26 04:22:24 | 503.22 | 503.1 | 5.45 | 21.0 · 19.0 · 22.6 · 17.8 | 57/102/75/68 (yes) | 2.39 | 25,798.3 / 25,755.5 | 1.798 (0.700) | 318 |
| a190 | 11-26 04:30:51 | 508.17 | 508.1 | 5.39 | 20.5 · 19.4 · 22.4 · 17.7 | 62/102/74/67 (yes) | 1.78 | 25,798.3 / 25,755.5 | 1.807 (0.699) | 321 |
| a191 | 11-26 04:39:23 | 512.84 | 512.8 | 5.34 | 20.7 · 19.3 · 22.6 · 18.3 | 62/102/75/70 (yes) | 1.97 | 25,804.9 / 25,755.5 | 1.827 (0.709) | 325 |
| a192 | 11-26 04:48:00 | 513.96 | 513.9 | 5.33 | 21.0 · 19.5 · 22.1 · 18.1 | 60/99/74/63 (yes) | 1.78 | 25,804.9 / 25,755.5 | 1.824 (0.703) | 312 |
| a193 | 11-26 04:56:38 | 510.06 | 510.0 | 5.37 | 21.0 · 19.1 · 22.5 · 18.2 | 59/101/74/72 (yes) | 2.62 | 25,798.2 / 25,755.5 | 1.817 (0.705) | 322 |
| a194 | 11-26 05:05:12 | 499.62 | 499.5 | 5.49 | 21.1 · 18.9 · 23.5 · 17.6 | 56/104/76/66 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.790 (0.700) | 318 |
| a195 | 11-26 05:13:35 | 501.25 | 501.2 | 5.47 | 21.0 · 19.1 · 23.4 · 17.6 | 60/103/75/69 (yes) | 2.13 | 25,794.8 / 25,755.5 | 1.797 (0.704) | 323 |
| a196 | 11-26 05:22:00 | 503.11 | 503.0 | 5.45 | 21.1 · 19.1 · 22.7 · 17.6 | 62/101/75/70 (yes) | 2.28 | 25,804.9 / 25,749.4 | 1.792 (0.695) | 324 |
| a197 | 11-26 05:30:28 | 505.05 | 505.0 | 5.43 | 20.9 · 19.1 · 22.7 · 17.8 | 58/100/75/68 (yes) | 1.97 | 25,796.2 / 25,753.3 | 1.806 (0.705) | 317 |
| a198 | 11-26 05:38:57 | 500.58 | 500.5 | 5.47 | 20.8 · 19.1 · 22.5 · 17.4 | 59/102/76/68 (yes) | 2.97 | 25,804.9 / 25,749.4 | 1.785 (0.694) | 321 |
| a199 | 11-26 05:47:21 | 517.27 | 517.2 | 5.30 | 21.2 · 20.1 · 23.1 · 17.6 | 61/101/75/67 (yes) | 2.02 | 25,804.9 / 25,755.5 | 1.844 (0.716) | 320 |
| a200 | 11-26 05:56:02 | 512.43 | 512.3 | 5.35 | 21.2 · 19.5 · 22.1 · 17.9 | 59/100/74/68 (yes) | 2.83 | 25,804.9 / 25,755.5 | 1.824 (0.707) | 317 |
| a201 | 11-26 06:04:39 | 523.31 | 523.2 | 5.24 | 21.1 · 19.8 · 23.2 · 18.4 | 61/101/75/64 (yes) | 2.04 | 25,804.9 / 25,755.5 | 1.859 (0.718) | 317 |
