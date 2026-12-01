# The two recorded takes (1 Dec 2026)

This folder holds the records of the two takes the video shows running on the organiser's host (two Intel Arc Pro B70 cards): a **Station take** and a **Studio take**, both made with `scripts/demo.sh` on the tag `stage2-rc1` on 1 Dec 2026.

**These are demo runs on the tag, not tag rows.** They are not in `attempts.tsv`, and no number in [`../README.md`](../README.md) comes from them. Numbers taken from these files are labelled *this run* and are never put on the same card as a tag-row number. The Studio take stops card 1's model server on purpose (a graceful `docker stop`) to show the queue carrying on.

## How the takes were made

- **Code.** A clean, detached checkout of the tag `stage2-rc1` on the host. Before the takes the driver printed `DESCRIBE=stage2-rc1 DIRTY=0` there: `git describe --exact-match --tags HEAD` gave the tag, and `git status --porcelain` listed 0 changed files (`take/take.cast`, 1.0 s, off camera). Both takes' `demo.json` record commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`, tag `stage2-rc1` and app image `gapcaster-app:2` `sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4`.
- **Who and how.** Claude (the AI assistant used in this project) recorded the takes with the driver [`take/pty_take.py`](take/pty_take.py). The driver ran on the B70 host itself, started detached, so a dropped SSH connection could not cut a take. It opens `bash --norc --noprofile -i` in a 104×30 terminal with `PS1='$ '` and `DOCKER='sudo -n docker'`, and follows the step list [`take/steps-b70.json`](take/steps-b70.json). A `send` step is sent at once, off camera. A `type` step is typed by the driver, one key at a time at 11 keys per second (a space takes 1.6 times as long), with a 0.6 s pause before Enter. **No person typed the commands.**
- **The recording.** [`take/take.cast`](take/take.cast) is an asciicast v2 file: every byte the shell printed and every key the driver sent, with its time in seconds from the driver's start. Events are `[t, "o", text]` (output), `[t, "i", text]` (input) and `[t, "m", label]` (markers: `env-start`/`env-end`, `station-take-start`/`station-take-end`, `studio-take-start`/`studio-take-end`). The terminal in the video is drawn from this file, between the markers. [`take/take.cast.driver.log`](take/take.cast.driver.log) is the driver's own log of each step.
- **Clock.** Every time in these files comes from the host's clock. The cast's header `timestamp` (1796096553) is the driver's start in whole epoch seconds. Matching the 18 console lines that appear both in the cast and in a `console-timed.log` puts cast time 0 at epoch 1796096553.010, 03:42:33.010 UTC (all 18 agree within 1 ms).

### What ran, in order (1 Dec 2026, UTC)

| Time | What | Used in the video |
|---|---|---|
| 03:31:13–03:32:49 | **Attempt 1**, driven over SSH from a Mac by an earlier version of the driver. It stopped at setup: the driver's check of the setup output did not match within 90 s. No demo ran. | no |
| 03:34:04 | **Attempt 2**, the same way. Setup passed. | |
| 03:34:12–03:36:25 | Station **warm-up**, off camera: `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08`. It started card 0's model server and kept it running. Exit 0. | no |
| 03:36:45–03:37:37 | Attempt 2's Station take. The demo finished (exit 0), but the SSH connection stalled and dropped (03:39:28), so its terminal recording is incomplete. | no |
| 03:42:33 | **The recording used**: the driver starts on the host. Setup off camera. | |
| 03:42:36–03:42:43 | `xpu-smi discovery \| grep "Device Name"`, typed: the host's two B70 cards (markers `env-start`, `env-end`). | if used |
| 03:42:45–03:43:48 | **Station take** (markers `station-take-start`, `station-take-end`): `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08`, typed. Card 0's server was already running. Demo 03:42:53–03:43:44, exit 0. | yes |
| 03:43:48–03:47:29 | Studio **warm-up**, off camera (sent at once, not typed, between the two takes' markers): `scripts/demo.sh studio spring_commons.webm`. It started card 1's model server, ran one film, exit 0. | no |
| 03:47:31–03:51:29 | **Studio take** (markers `studio-take-start`, `studio-take-end`): `scripts/demo.sh studio --offline-at 60 spring_commons.webm spring_commons.webm`, typed. Both servers were already running. Demo 03:47:40–03:51:25, exit 0. | yes |
| 03:51:30–03:51:31 | `scripts/demo.sh stop`, off camera: both demo servers stopped. | no |

The warm-up runs and attempt 2's Station take are not used in the video, and their records are not in this folder. Their output folders were `20261201T033412Z-station`, `20261201T033645Z-station` and `20261201T034348Z-studio`.

## Files

| Path | What it is |
|---|---|
| `20261201T034253Z-station/` | The Station take. The folder name is the one `demo.sh` printed at the end of the take (`output: ~/runs/demo/20261201T034253Z-station`). |
| `20261201T034740Z-studio/` | The Studio take, named the same way. |
| `…/demo.json` | `demo.sh`'s record: mode, commit, tag, app image, start and end (UTC, whole seconds), exit code, the Station's device nodes, the films. In the Studio take `station_devices` still lists card 0's two nodes: `demo.sh` writes that field the same way in both modes, and the Studio's queue container was given both cards. |
| `…/console.log` | The job's console, as written inside its container. |
| `…/console-timed.log` | The same console as `demo.sh` received it, each line prefixed with the host's epoch time. `demo.sh`'s own lines (its header, "model server already running", `done: …`, `output: …`) are not in it; they are in `take/take.cast`. |
| `…/card0.csv`, `…/card1.csv` | `xpu-smi dump`, once a second: time (UTC), card, power (W), memory used (MiB). Card 0 is the Station's card in the Station take. |
| `20261201T034253Z-station/script.json` | The Station take's draft with its `metrics`. One entry of the cast sheet it copies (a character label whose description names a weapon) is withheld, as in the tag's files ([Withheld text](../README.md#withheld-text)). The sample [`samples/tears-of-steel-0-82/`](../../../samples/tears-of-steel-0-82/) holds the same file, byte for byte, with the take's media and review page (there, the picture of 74.08–79.38 s is withheld for the same reason). |
| `20261201T034740Z-studio/q/queue_summary.json` | The queue's summary: films done and failed, wall seconds, content seconds, and each film's card, start, end and exit. |
| `20261201T034740Z-studio/offline-event.txt` | The moment `--offline-at 60` stopped card 1's model server (`docker stop`). |
| `20261201T034740Z-studio/watchdog-card1.log` | The lines of the host's watchdog log for card 1's demo server that fall inside the Studio take (03:47:40–03:51:25): 5 lines, unchanged. The watchdog log for card 0's server has no line inside either take. |
| `20261201T034740Z-studio/films/<n>-spring_commons/script.json` | Each film's draft and `metrics`. Its `metrics.llm` shows where film 2's model calls went while card 1's server was stopped. |
| `20261201T034740Z-studio/q/logs/<n>-spring_commons.log` | Each film's console (no host times). Film 2's has the router's lines for card 1's server. |
| `take/take.cast`, `take/take.cast.driver.log` | The recording and the driver's log (see above). |
| `take/steps-b70.json`, `take/pty_take.py` | The step list and the driver. |
| `SHA256SUMS` | SHA-256 of every other file in this folder except this README. |

Not here: images, audio and video. The Station take's described clip, its line audio and its review page are in `samples/tears-of-steel-0-82/`. The Studio take's renders of *Spring* are not published.

## The takes' own numbers (this run)

### Station take

| Number | Value | File, field |
|---|---|---|
| Film | 82.1 s (*Tears of Steel* 0–82.083 s) | `script.json`, `metrics.clip_seconds` |
| Lines | 9 placed, all fit, 0 over their gap | `script.json`, `metrics.lines_placed`, `overflow_lines` |
| Processing | 47.7 s (the job alone, with the model server already running) | `script.json`, `metrics.processing_seconds` |
| Run | 03:42:53–03:43:44 UTC, exit 0 | `demo.json` |
| Real time on screen | 51.4 s from Enter to the `done` line (cast 19.670 s to 71.082 s); typing the command took 7.2 s | `take/take.cast` |
| Card 0 | up to 253.8 W; memory 24,333.8–25,515.9 MiB (the model server was already loaded) | `card0.csv` |
| Card 1 | idle: 44.1 MiB, 52.7–54.1 W (no server on card 1) | `card1.csv` |

### Studio take

| Number | Value | File, field |
|---|---|---|
| Queue | 2 films (*Spring*, 464.1 s each), one per card, each as a Station | `q/queue_summary.json`, `films[]` |
| Result | 2 done, 0 failed | `q/queue_summary.json`, `films_done`, `films_failed` |
| Wall | 222.8 s for 928.2 s of film: 4.17 content minutes per wall minute, two cards, with card 1's server stopped for part of it | `q/queue_summary.json` |
| Lines | film 1: 75 placed, film 2: 76 placed; 0 over their gap | `films/<n>-spring_commons/script.json`, `metrics` |
| Card 1's server stopped | 03:48:40 UTC, 60 s after the start, by `docker stop` | `offline-event.txt`; `demo.json` `start_utc` |
| Watchdog | probe failed 03:48:46; saw the container exited and started it 03:49:07; healthy again 03:49:58 | `watchdog-card1.log` |
| Back after | 78 s (healthy again 03:49:58 minus stopped 03:48:40). The watchdog's own "after 51 s" counts from its restart. | `watchdog-card1.log`, `offline-event.txt` |
| Film 2's model calls | 181 to card 1's server, 76 to card 0's; 17 calls moved to the other server; card 1's server benched twice for 30 s, then back in rotation | `films/2-spring_commons/script.json`, `metrics.llm`; `q/logs/2-spring_commons.log` |
| Card 1 memory | from 25,581 MiB to under 200 MiB within 4 s of the stop; back above 24,000 MiB at 03:49:55 | `card1.csv` |
| Run | 03:47:40–03:51:25 UTC, exit 0 | `demo.json` |
| Real time on screen | 225.7 s from Enter to the `done` line (cast 306.789 s to 532.466 s); typing the command took 8.0 s | `take/take.cast` |

For a caption "shown at N× · real clock", N is the real seconds of the shown span divided by its seconds on screen; typing is shown at 1×.

## Video shots and their files

Shot numbers are those of the video script.

| Shot | What it shows | File (field) |
|---|---|---|
| 1.3 | The line in the gap after the countdown: AD002 at 11.35 s, a 7.07 s slot, a 3.97 s line | `samples/tears-of-steel-0-82/script.json` (`lines[]` AD002, `slots[]`); `lines/AD002.wav`; `clip_with_ad.mp4` |
| 3.4 | The line at 79.38 s: first draft 3.41 s for a 2.51 s gap, rewritten to "Roboticist creates killer robots", 1.94 s at 1.0× | `samples/tears-of-steel-0-82/script.json` (`lines[]` AD009, `attempts`); `lines/AD009.wav` |
| 3.6, 8 (review demonstration), 9.4 | The describer's review page | `samples/tears-of-steel-0-82/review.html` |
| 4.2 | The command typed and Enter | `take/take.cast`, from marker `station-take-start` |
| 4.3 | Card 0 at work, card 1 idle | `20261201T034253Z-station/card0.csv`, `card1.csv` |
| 4.3–4.4 | The `[fit]` lines printing, and each line dropping into its gap on the film timeline | `20261201T034253Z-station/console-timed.log` (when), `script.json` (`dialogue[]`, `lines[]`: where); `take/take.cast` |
| 4.5 | The `done` line; 82 s of film, processed in 47.7 s, 9 lines placed, all fit | `take/take.cast` (71.082 s); `20261201T034253Z-station/script.json` (`metrics.processing_seconds`, `lines_placed`, `overflow_lines`) |
| 5.2 | The Studio command; both cards climb; the two `[studio] card 0` / `card 1` lines | `take/take.cast`, from marker `studio-take-start`; `20261201T034740Z-studio/card0.csv`, `card1.csv`, `console-timed.log` |
| 5.6 | Card 1's server stopped at 60 s, its model calls going to card 0, the watchdog bringing it back after 78 s; 2 films done, 0 failed | `20261201T034740Z-studio/offline-event.txt`, `watchdog-card1.log`, `card1.csv`, `films/2-spring_commons/script.json` (`metrics.llm`), `q/queue_summary.json`; `take/take.cast` (367.851 s: "card 1: model server taken offline (docker stop)") |

Not from these takes: shot 7.2 (*Elephants Dream*) is from tag row 5, counted run 1 ([`../attempts/row5-ed-a12/`](../attempts/row5-ed-a12/)), and every result card that is not labelled *this run* is from the tag rows in [`../README.md`](../README.md).

## Notes

- The driver's last step, `scripts/demo.sh stop; echo STOP-OK`, waited for the text `STOP-OK` and found it in its own echoed command line, so it sent `exit` at once. The shell ran the stop first (both servers stopped, `STOP-OK` printed at 538.1 s) and then exited. Both takes had already ended.
- Paths in these files: `~/gapcaster-rc1` and `~/runs/demo/…` are in the host account's home, which `demo.sh` and the step list write as `~`; `/root/intel/…` in the console is inside the app container; `127.0.0.1` in `script.json` is the model servers on the same host. The final recording ran bash without a login profile, so it carries no login banner and no terminal escape sequences with host details.
- Every file was scanned before publication for personal names and handles, home-folder paths, private network addresses, host, instance and machine names or IDs, and image, audio or video files. Nothing was found, and no file was changed for it. Every file here is a byte-for-byte copy of the host's file except two: `watchdog-card1.log`, which is the 5 lines of the take's window cut from the host's log unchanged, and the Station take's `script.json`, in which one cast-sheet entry is withheld (1 Dec 2026; the original's SHA-256 is in [`../withheld/withheld.sha256`](../withheld/withheld.sha256)).

Check the files with `shasum -a 256 -c SHA256SUMS` (or `sha256sum -c SHA256SUMS`) in this folder. It covers every file but this README, so that edits to the README do not break it; the README is covered by the results folder's own `SHA256SUMS`.

Contact: Ted Chen (tedinroc), tedinroc@gmail.com.
