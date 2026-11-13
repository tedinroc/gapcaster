# Held-out protocol: Elephants Dream

GapCaster is evaluated on one film that its development never touched. That film is run on frozen settings, and every result is published, whatever it shows. This file sets the rules. It is pushed to GitHub before the film is first read. The pre-registered text is this file at the last commit of the first push of branch `stage2`. GitHub's record of that push (the repository's activity log) names that commit and when it was pushed; its SHA is also written in the `stage2-rc1` tag annotation and in the first dated line under Amendments of eval-protocol.md. Commits 29030f3 and 40d9796, pushed in the same push, hold earlier drafts. Commit dates are set by the author and are not relied on. How each number is computed is defined in [eval-protocol.md](eval-protocol.md). The files and their hashes are listed in [`heldout/MANIFEST.json`](../heldout/MANIFEST.json).

## 1. The film

- **Elephants Dream** (2006), by the Blender Foundation and the Netherlands Media Art Institute. It is licensed [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/). The licence statement is the official post at `orange.blender.org/blog/creative-commons-license-2/`, written here as plain text because, from the end of the sourcing work on 12 November 2026 (after the five fetches listed in section 2.3), no orange.blender.org page is opened before the tag.
- Attribution: *(c) copyright 2006, Blender Foundation / Netherlands Media Art Institute / www.elephantsdream.org*. A full screening keeps the complete end credits.
- **Dialogue and length.** The film has English dialogue. Third-party file metadata gives its length as 653.79 s, about 10.9 content minutes. That figure was not measured here.
- **Input file.** `ED_1024.avi` from download.blender.org. A copy with the same size in bytes, on the official archive.org mirror, is downloaded only to cross-check the hash. The music-and-effects track `ED-ME-5.1-DVD.ac3` on the same server is not used. Its licence is unconfirmed (CC BY 2.5 or CC BY-NC-ND 2.5; the reasons for both are in the manifest), and on 13 November 2026, before the tag, it was decided not to use it (eval-protocol section 9). It had been downloaded and hashed with the other files that day; it was deleted the same day without being read.
- **No official subtitle file.** The film's official subtitles exist only on the 2006 DVD. Without them, the independent "narration over official subtitle cues" measure cannot be computed for this film.
- **What "held out" means.**
  - Elephants Dream is held out from GapCaster's development: the prompts, filters and thresholds were tuned on Tears of Steel.
  - It is not held out from the models. The film has been public since 2006 and is likely in their training data, so results are never described as unseen by the model.

## 2. Before the tag

The settings freeze at the git tag **`stage2-rc1`**. This protocol names the tag, not a date. If the freeze moves, the protocol does not change.

The freeze covers:

- all code, prompts, style rules and thresholds;
- the injected-error word lists;
- the model checkpoint, the server image and the server flags;
- the GapCaster flags and the commands for the runs below.

The tag is pushed to GitHub before the first read. It is never moved, deleted or re-created; a later freeze gets a new name. Its commit SHA is given in a dated amendment before the first read. Every run records the commit it ran (from `git rev-parse HEAD` in a clean checkout) and the image digest, and `scripts/tag-runs.sh` refuses to start if either differs from the tag's (eval-protocol section 3.3).

### 2.1 What may be done with the Elephants Dream files

Until the tag exists, no program reads the content of any Elephants Dream file. Only these actions are allowed:

- downloading with `curl -o` straight to a file, with no other program in the pipe;
- reading the file size with `stat`;
- computing SHA-256 with `sha256sum` (Linux) or `shasum -a 256` (macOS), to fill in `heldout/MANIFEST.json`;
- computing MD5 with `md5sum` (Linux) or `md5 -r` (macOS) of the Sintel video, to compare it with the publisher's MD5 (section 6);
- computing MD5 and SHA-1 (`sha1sum`, or `shasum -a 1` on macOS) of `ED_1024.avi`, to compare them with the values archive.org publishes for the mirror's `ed_1024.avi` (section 2.4; added on 13 November 2026);
- moving or copying files without parsing them, then hashing them again.

These are not allowed before the tag:

- ffprobe, ffmpeg, `file`, mediainfo, exiftool, Whisper, or any `gapcaster` command;
- playing or previewing a file, or making thumbnails. On macOS this includes Finder previews and Quick Look; the folder name ends in `.noindex` so that Spotlight does not index it;
- extracting or listening to any audio, including the music-and-effects track;
- transcribing the dialogue.

### 2.2 Where the files are kept

The files are stored outside this repository, in a folder that tests and file globs do not reach.

### 2.3 What is not opened

This is the rule from 12 November 2026 on. Nobody preparing the held-out data opens:

- plot summaries, or encyclopedia articles about the film (they also embed the film);
- the Wikimedia Commons file pages and TimedText pages of the film;
- the archive.org item page. Sizes come only from its metadata `files` field or from HTTP HEAD requests;
- every page of orange.blender.org, the film's official site, including the licence statement, the download page, the score announcement and the two subtitle posts that this file and the manifest cite. Each has a header image of the two lead characters, and the download page opens with a plot summary. Their URLs are copied as citations only;
- the streams and the media gallery on the official site;
- `poster.pdf` and `3DW80cover.zip` in download.blender.org/ED/, which are neither downloaded nor opened;
- any community subtitle track or description track;
- any third-party text description of Elephants Dream. These are not downloaded and not used for any comparison.

**What was looked at, for the record (up to 12 November 2026).** This is what the project's own sourcing notes record as looked at:

- five pages of the official site, fetched on 12 November 2026: the licence statement, the download page, the post that lists the score files released under CC BY-NC-ND 2.5 (the score announcement), and two posts about the DVD subtitles, "A Call for Subtitles" (31 January 2006) and "An embarrassing mistake" (10 May 2006);
- the header image of all five pages, which shows the two lead characters;
- the opening of the download page, which is a plot summary. The record does not say how much of it was read, so it is assumed to have been read;
- the comments under the score announcement (one of them, dated 17 May 2006 and signed Jan, is summarised in the manifest) and under the second subtitle post;
- the readme files of the master copies on media.xiph.org (`readme.txt` and `ED-CM-readme.txt`) and its `SHA256SUMS` file;
- server directory listings and HTTP HEAD responses, for sizes;
- the `files` field of the archive.org metadata, for the resolution, length, MD5 and SHA-1 of the mirror's same-size copy. The metadata's `description` field was not read. The licence label of the archive.org item (CC BY 3.0 US) was also seen; the record does not say which field or page showed it;
- the film's English Wikipedia article. An earlier draft of the sourcing notes cited it; its opening section is a plot summary and it embeds the film. The record does not say how much of it was read, so it is assumed to have been opened. The notes now cite official sources only;
- the title list of the community text tracks (about 100) attached to the film's Wikimedia Commons file that the article embeds. An AI review agent saw the titles only; no track was opened.

### 2.4 Integrity check

- The sizes must match `heldout/MANIFEST.json`.
- `ED_1024.avi` and the mirror's `ed_1024.avi` must have the same SHA-256.
- If they do not, both are downloaded again. If they still differ, both are compared with the MD5 and SHA-1 that archive.org publishes for `ed_1024.avi`. `ED_1024.avi` is used if it matches them; otherwise the mirror's copy is used if it matches them, and this is reported. The process stops only if neither matches.
- **Result (13 November 2026).** Every size matched. `ED_1024.avi` and `ed_1024.avi` have the same SHA-256, and the MD5 and SHA-1 of `ED_1024.avi` equal archive.org's published values. The input is `ED_1024.avi`. The mirror copy stays only as the record of this check.

The hashes are filled in and pushed before the tag. The files do not change after that.

### 2.5 No cast sheet

There is no cast sheet for Elephants Dream, because writing one means watching the film. The writer describes people by their appearance. The injected-error lists stay as frozen at the tag. Their character names come from the Tears of Steel cast, so the character kind may apply less often; `by_kind` reports the actual mix (eval-protocol section 5.4).

## 3. On the tag

### 3.1 Before the first run

- **Code and environment.** A checkout of `stage2-rc1`, with the same container image, checkpoint and server flags as the tag's Station configuration. `GAPCASTER_COMMIT`, `GAPCASTER_IMAGE` and `GAPCASTER_CHECKPOINT` are set, and the host watchdog runs as in every Station run.
- **First read.** ffprobe of the input. The container, the video and audio codecs, the length and the resolution are recorded and compared with the expected values in the manifest. Any difference is reported. The audio codec matters because the dialogue map is sensitive to audio encoding (eval-protocol section 2.2).
- **Music-and-effects track.** Not used (section 1); Elephants Dream is reported without a speech mask.

### 3.2 Runs, in this order

1. **Three full runs of Elephants Dream**, all published. They use:
   - the Station configuration: card 0, with card 1's server stopped;
   - English narration;
   - `--inject 40`;
   - no `--cast` and no `--ref-srt`;
   - otherwise the same flags as the tag's full-film Tears of Steel Station runs.
2. **The model-only baseline, once:** `--fit off`, with the same configuration.
3. **Sintel, once** (section 6).

The exact commands are in `scripts/tag-runs.sh` at the tag (eval-protocol section 3.3).

## 4. Reruns

- **Every attempt is published**, with its attempt number, exit code and logs.
- **Infrastructure failures.** An attempt that ends because of an infrastructure failure does not count, and another attempt is made. `scripts/tag-runs.sh` decides this automatically, from what it records, and only these four causes are infrastructure failures:
  - the job's container never starts (docker exit 125–127 with an empty log);
  - a model server's container is not running at the end of the attempt;
  - the disk fills ("No space left on device");
  - GapCaster raises `LLMServerError` (the model server stayed broken past GapCaster's recovery limits).

  Every other end is a failed run, and counts: a GapCaster process killed for running out of memory or stopped by the operator; a host or driver failure that leaves the server container running, which the script cannot tell apart; and a host crash or reboot, which leaves an attempt with a start line and no end line. Any manual docker action on a model server's container during a counted run (other than row 10's scripted stop) makes that attempt a failed run. The infrastructure failure's logs are published beside the runs, with the reason.
- **Operator errors (void attempts).** `scripts/tag-runs.sh` logs each attempt's command line, environment and start time before the attempt starts, and on the tag it fixes and records the settings that decide those commands. An attempt whose logged command differs from the command the tagged script writes for that row (a wrong flag, path or environment variable) is void. A void is recorded with `scripts/tag-runs.sh void N REASON`, which appends a void line (attempt, row, time, reason) to the attempts log, before the attempt's run folder is opened; the script then repeats the attempt. The end line already shows the exit code, so a void may rest only on the logged command, which anyone can check in the published log. A void attempt is published with its reason.
- **Which runs count.** Every other attempt counts as one of the three runs and is never repeated, whatever its numbers. That includes a run that exits 0 and a run that fails with an error in GapCaster's own code.
- **Errors in GapCaster's own code.** An error raised by GapCaster's own code on this film is a result, not an infrastructure failure, and it is published as a failed run. Any fix goes into a later commit. Runs of that commit are labelled with it and reported beside the tag runs, never instead of them.
- **Canary events in a completed run.** Canary rejections and server recoveries inside a run that completes are reported with that run. They are not a reason to rerun it.
- **Missing traces.** If a telemetry trace (card memory or energy) is missing for a counted run, that number is reported as missing for that run.
- **Not enough time.** If fewer than three counted runs exist when the machine is returned, the runs made are reported with their actual n, and the shortfall is stated.
- **Classification is automatic.** The classification above is made by the script when the attempt ends. No attempt is reclassified after its outputs are seen; the only later entry is a void line for an operator error.
- **Retry cap.** After three infrastructure failures in a row in one row of the run table (in rows 4 and 8, in each part of the row), that row stops and keeps its actual n. On the tag the cap is fixed at three and recorded.
- **Interrupted attempts.** An attempt that has a start line and no end line in the attempts log counts as a failed run, so re-starting the script cannot add a fourth counted Elephants Dream run. On the tag the script uses one fixed round folder and refuses to start if another attempts log on the host already holds an Elephants Dream or Sintel attempt.
- **The published log.** The attempts log writes paths relative to the home folder (`~`) and the checkout, so it can be published as is; a void is decided by comparing logs written that way. The model servers run with `VLLM_HOST_IP=127.0.0.1`, so their logs show no host address; if a published server log still shows one, it is replaced by a fixed placeholder and nothing else is changed.

## 5. What is reported for each run

Each run is reported on its own, and the median and range of the three runs are reported as well. The files go under `results/stage2-rc1/`; large media go in a release archive.

- **Attempts:** the attempt number, the exit code and the logs.
- **Input:** the first-read record (container, codecs, length, resolution).
- **Speed:** `processing_seconds`, `seconds_per_content_minute` and the stage times. The convention is per job, model server resident. `ED_1024.avi` is an AVI file, which the copy path does not take (`media.COPY_FORMATS`), so its prepare stage re-encodes the video, which Tears of Steel skips. The two films' speeds differ by that stage.
- **Card memory:** the peak for each card, sampled once per second.
- **Dialogue map:** ASR spans, VAD spans, seconds of speech (ASR, VAD, merged), silences, and usable seconds of silence.
- **Draft:**
  - lines; lines placed; placed lines that fit;
  - first-try fits; lines rescued by speed or by a rewrite;
  - lines left to the describer; repeats dropped;
  - the writing mode and its chain counts;
  - flagged lines and lines flagged unsupported.
- **Timing:**
  - overlap with detected dialogue;
  - overlap with official subtitles is reported as "not available (no official subtitle file)";
  - there is no speech mask (section 1), so overlap with detected dialogue is the only timing measure; it is labelled as an internal consistency check, not an independent reference.
- **Verifier:** for the easy, hard and attribute sets, the cases planted and caught, and the counts by kind. Also false alarms on clean lines and missing verdicts.
- **Model server:** the canary counters, for the draft and for the whole run including the test; recoveries and restarts.
- **Configuration:** the code commit (the tag), the image, the checkpoint, the flags, the concurrency and the devices, as recorded in the quality certificate.
- **Outputs:** `script.json`, `certificate.json` and `certificate.html`, `ad.vtt`, `ad.srt`, `ad_script.txt` and `review.html`. The AD track and the mixed film go in the release archive.

**The baseline** is reported side by side with the three runs: lines placed, lines that overflow, seconds of overflow, and overlap with detected dialogue.

## 6. Sintel

- **Sintel** (2010) is by the Blender Foundation and licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The licence statement is at <https://durian.blender.org/sharing/>.
- Attribution: *© copyright Blender Foundation | durian.blender.org*.
- It is a second film not used in development. It is run once, on the tag. Its result files are published like Elephants Dream's (section 5), but no Sintel frame or audio appears in the video or the slides.
- **The input file** is `Sintel.2010.1080p.mkv` from `download.blender.org/demo/movies/` (1,172,428,172 bytes), the file the official download page links to. Another official file with the same name, in `download.blender.org/durian/movies/` (1,180,090,590 bytes), was listed first; on 13 November 2026, before the tag and before either was read, the input was switched to the one the download page links to, so that a reader who follows that page gets the same bytes.
- **Before the tag**, the Sintel video file is handled as in section 2.1: download, size, SHA-256 and MD5. Its MD5 is compared with the official MD5 from the `.md5` file beside it on the server. That comparison is the only check of this file against a checksum from its publisher. If the size or the MD5 differs, the file is downloaded again; if it still differs, it is not used and the Sintel run is reported as not made.
- **Result (13 November 2026).** The size matched, and the MD5 equals the official 377aa3357df96a9ae085169a74d2a3bf. The durian/movies file had been downloaded and hashed the same day; its MD5 equalled its own official value. It was deleted without being read. Both are in the manifest.
- The official subtitle files are the exception to section 2.1: they had already been opened (below).
- **Disclosure.** These Sintel files were opened or read before the tag:
  - the official subtitle files `sintel_en.srt` (English) and `sintel_zh.srt` (Traditional Chinese), `sintel_cn.srt` and `sintel_chs.srt` (Simplified Chinese), opened on 12 November 2026. Recorded from them: the encoding of each file, and the cue count and the first and last cue times of the English file (26 cues, from 1:47.25 to 10:29.80) and of the Traditional Chinese file (the same 26 cues at the same times). Opening a subtitle file shows its text, so the dialogue text is not treated as unseen;
  - the length of the film, 888.035 s, taken from the Wikimedia Commons file page of the 4K file (4096 × 1744). That page has a player; the notes record only the metadata taken from it, and the page is not played before the tag.

  No Sintel video or audio file has been read by any program other than the download, size and hash tools of section 2.1.
- **First read, on the tag.** ffprobe of the input. Its container, codecs, resolution, start time and length are recorded, and the length is compared with 888.035 s (the 4K file's length; this encode's length was never measured). That `sintel_en.srt` lines up with this encode is assumed and not otherwise checked. If the length differs from 888.035 s by more than 1 s, or the last cue (10:29.80) lies outside the film, the overlap with the subtitles is reported as "not available (timing mismatch)", with the measured values.
- **The run** uses the same Station configuration with `--inject 40`, no `--cast`, and `--ref-srt sintel_en.srt`, the official English subtitles (26 cues).
- **Reported:** the same as in section 5, plus the overlap with the official subtitles, in total and per content minute.

## 7. After the held-out runs

- After the three Elephants Dream runs and the baseline, and the Sintel run, both films may be used as content in throughput runs, such as the 24-hour run (a row stopped by the retry cap counts as finished). `scripts/tag-runs.sh` refuses to loop them before that. Those runs measure throughput, not held-out quality.
- Numbers reported as held-out come only from the three counted Elephants Dream runs and the baseline of section 3.2, each named. The same holds for any Elephants Dream narration shown in the video, the slides or the README: it comes only from counted run 1, and a segment shown from it is labelled as chosen by the author after the runs. Drafts of Elephants Dream made later, in the Queue rows or the 24-hour run, are never shown or reported as held-out output.
- No prompt, threshold or word list is changed and then presented as a held-out result.

## Amendments

None yet.
