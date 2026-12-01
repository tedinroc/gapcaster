# Tears of Steel 0–82 s, drafted on the B70

GapCaster's draft audio description of the first 82.08 seconds of *Tears of Steel*, made on the organiser's host (two Intel Arc Pro B70 cards) on 1 Dec 2026 with `scripts/demo.sh` on the tag `stage2-rc1`. It is the Station take shown in the video.

**It is a demo run, not a tag row.** No number in [`results/stage2-rc1/README.md`](../../results/stage2-rc1/README.md) comes from it, and its numbers below are this run's only.

- **Command:** `scripts/demo.sh station tears_of_steel_720p.mov --start 0 --end 82.08`, run in a clean checkout of the tag `stage2-rc1` (commit `32c5e5e47f4291a59aac31be0d79dc576dcfe611`, no changed files). Card 0's model server was already running.
- **When:** 1 Dec 2026, 03:42:53–03:43:44 UTC (`demo.json`). Exit 0.
- **Where:** one Station, card 0 and its CPU socket. The job's container was given only card 0's two device nodes (`demo.json`, `station_devices`).
- **The take's records** (console with host times, card power and memory every second, the terminal recording, and how it was recorded): [`results/stage2-rc1/recorded-2026-12-01/`](../../results/stage2-rc1/recorded-2026-12-01/).
- **Withheld here:** the picture of one shot and one cast-sheet entry, because a weapon is in them (see [Withheld](#withheld)). The sound, the description lines and every number are unchanged.

## Open it

Open `review.html` in a browser from this folder. It is the describer's review page: every line with its frame (AD008's frame is withheld, see below), its evidence (the shot facts), its timing and its audio, with Approve, Edit and Reject. The page uses only files in this folder (`clip_with_ad.mp4`, `poster.jpg`, `lines/`); the frame thumbnails are inside the page. Nothing is loaded from the network. "Download approved.json" and "Download approved .vtt" are made in the browser.

## Files

| File | What it is |
|---|---|
| `review.html` | The review page (see above). |
| `clip_with_ad.mp4` | The 82.08 s excerpt with the description lines mixed in (1280×534, 24 fps). The picture of 74.08–79.38 s is black (see [Withheld](#withheld)). |
| `lines/AD001.wav` … `AD009.wav` | Each description line as voiced. |
| `ad_script.txt`, `ad.srt`, `ad.vtt` | The lines with their start times, as a script and as subtitle files. |
| `script.json` | The whole draft: source and settings, shots and their facts, the speech map, gaps, slots, lines with every attempt, and `metrics`. One cast-sheet entry is withheld (see [Withheld](#withheld)). |
| `metrics.json` | `script.json`'s `metrics`, on its own. |
| `certificate.json`, `certificate.html` | The run's quality certificate. |
| `demo.json` | What `scripts/demo.sh` recorded: mode, commit, tag, app image, start and end (UTC), exit code, the Station's device nodes, the film. |
| `poster.jpg` | The poster frame of the review page's player. |

## This run's numbers

| Number | Value | File, field |
|---|---|---|
| Film | 82.1 s (0–82.083 s of `tears_of_steel_720p.mov`) | `script.json`, `source`; `metrics.clip_seconds` |
| Shots | 16; shot facts parsed in all 16 | `metrics.shots`; `shots[].facts` |
| Speech map | 4 dialogue spans, 5 gaps, 42.2 s usable | `metrics.dialogue_spans`, `gaps`, `usable_gap_seconds` |
| Lines | 9 placed, 9 fit their silence, 0 over their gap; 7 fit on the first draft | `metrics.lines_placed`, `fit_after_loop`, `overflow_lines`, `first_try_fit` |
| Rewrites | 2: AD001's first draft was turned down by the style check (credits); AD009's first draft ran 3.4 s for a 2.5 s gap | `lines[].attempts` |
| Flagged by the verifier | 0 | `metrics.flagged_lines` |
| Description | 27.1 s of narration | `metrics.ad_seconds` |
| Over detected speech | 0.0 s | `metrics.ad_overlap_with_detected_dialogue_s` |
| Over the official subtitle cues | 0.35 s | `metrics.ad_overlap_with_reference_subtitles_s` |
| Processing | 47.7 s for the job, with the model server already running; 34.8 s per content minute | `metrics.processing_seconds`, `seconds_per_content_minute` |
| Model | 36 calls; 0 degenerate replies, 0 server recoveries | `metrics.llm` |
| Voice | 13 calls, 37.5 s of audio, on the CPU (4 workers) | `metrics.tts` |
| Planted-error test | not run (a demo run) | `certificate.json`, `verifier_on_planted_errors` |

On a clip this short, the fixed costs of each job (preparing the clip, loading the speech and voice models) weigh more than on a full film, so the seconds per content minute here are not comparable with a full-film run.

## Withheld

The contest's rules say a submission must not contain violent content, and this repository is part of the submission. Shot S015 (74.083–79.375 s) shows a man crouched at a balustrade aiming a rifle, so its picture is not published here. No other shot of the excerpt shows a weapon (every shot was looked at, 1 Dec 2026).

- **`clip_with_ad.mp4`:** the picture of frames 1778–1904 (74.083–79.375 s, all of shot S015) is replaced by black. The sound, including line AD008 over that shot, is unchanged (its audio stream is copied from the take's file packet for packet). Every other frame is the take's picture, encoded again once (x264, CRF 14) to make this cut; nothing else was changed. The take's own file is kept privately.
- **`review.html`:** AD008's frame thumbnail is replaced by a black tile that reads "picture withheld (weapon on screen)". Its line text, evidence, timing and audio are unchanged. AD008's text and its shot facts describe the person on the bed and do not mention the weapon, so they are published.
- **`script.json`:** the cast sheet it copies (from `configs/cast_tears_of_steel.yaml`) has one entry, a character label whose description names a weapon. Its name, Chinese name and description are `[withheld]`, by the same cut as the tag's files ([`results/stage2-rc1/withheld/cut_text.py`](../../results/stage2-rc1/withheld/cut_text.py); [Withheld text](../../results/stage2-rc1/README.md#withheld-text)). No number uses the cast sheet. This file is now byte for byte the same as `results/stage2-rc1/recorded-2026-12-01/20261201T034253Z-station/script.json`. The SHA-256 of the original is in [`withheld-repo-files.sha256`](../../results/stage2-rc1/withheld/withheld-repo-files.sha256).

## Film and voice

*Tears of Steel* © Blender Foundation | mango.blender.org, licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). `clip_with_ad.mp4` is a modified excerpt: its first 82.08 seconds, with GapCaster's synthetic English description mixed in and the picture of 74.08–79.38 s replaced by black. It is not endorsed by the Blender Foundation. The description voice is synthetic (Kokoro, voice `af_heart`). The film's official subtitles were used only to measure overlap and are not in this folder.
