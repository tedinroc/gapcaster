# Deploy on Intel Arc Pro B70: a reference path

`deploy/b70/up.sh` takes a Linux host with Arc Pro B70 cards from a fresh clone to one finished Station job. It checks the host, pulls the model server's image, builds GapCaster's app image from [`Dockerfile`](Dockerfile), fetches the models, starts card 0's model server and runs one short job. It was run on the contest's B70 host on 2 Dec 2026 ([below](#verified-on-2-dec-2026)).

## This is not the tag's image

Every B70 number in the main README's [For judges](../../README.md#for-judges) section was made by [`scripts/tag-runs.sh`](../../scripts/tag-runs.sh) on the app image `gapcaster-app:2` (ID `sha256:d2c39752…`). That image is not distributed with this repository, and a rebuild from this recipe does not get its image ID. Both `scripts/tag-runs.sh` and [`scripts/demo.sh`](../../scripts/demo.sh) run only the image named `gapcaster-app:2`, so on a fresh host, where no image has that name, both stop (`no image gapcaster-app:2`); `up.sh` never gives its build that name. With another image under that name, `scripts/tag-runs.sh` refuses it on the tag (a run with `REHEARSAL=1` can accept another, labelled as a rehearsal), and `scripts/demo.sh` runs but prints a warning. **So the tag results are reproduced only with the original image. This recipe is a reference path to a working deployment, not a way to recreate the tag's evidence.**

How the rebuilt image relates to the tag's:

- **Same base layers.** The tag's image was built on `vllm/vllm-openai-xpu:v0.26.0`. The Dockerfile pins that image by digest (`sha256:e2ab5095…`, the tag image's parent).
- **Same steps.** The tag's image had two layers on that base: espeak-ng and `pip install -e ".[intel]"`, then spaCy's English model and the Traditional Chinese phonemizer's packages. The Dockerfile repeats both. The second step is the tag image's own command, with the constraints below added.
- **Package versions may differ.** The tag's image did not record its package versions. [`constraints.txt`](constraints.txt) pins every package the recipe adds, at the version pip chose on 2 Dec 2026. Where the tag image's recipe names a version (misaki 0.9.4, opencc 1.4.2, spaCy 3.8.18, en_core_web_sm 3.8.0), the versions are the same. They differ at least for OpenVINO GenAI: 2026.5.0.0 came out on 30 Nov 2026, after the tag's image was built.
- **The model server, the checkpoint and the settings are the tag's.** `up.sh` uses `vllm/vllm-openai-xpu:v0.33.0` and reports whether its image ID is the tag's (`sha256:be3a9aea…`). It uses the checkpoint `RedHatAI/Qwen3.8-27B-INT4` at revision `e45c27e8f463817db788d141a73a3c235a0a7c0c`, and the server command, run flags, concurrency and card 0's CPU sets of `scripts/demo.sh`. OpenVINO Whisper is pinned to the revision in the contest host's models folder. Kokoro-82M comes from `gapcaster prepare`, which takes that repository's current revision.

## Quick start

```bash
git clone -b stage2 https://github.com/tedinroc/gapcaster.git && cd gapcaster
mkdir -p ~/media && (cd ~/media \
  && curl -LO https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov \
  && curl -LO https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt)

export DOCKER="sudo -n docker"     # only if your user cannot run docker directly
deploy/b70/up.sh                     # Tears of Steel, seconds 0-30
deploy/b70/up.sh my_film.mp4 --start 0 --end 120     # another film in ~/media, with gapcaster run options
deploy/b70/up.sh stop                # remove the model server (and a job container, if one is left)
```

Each job writes `review.html`, `script.json`, `certificate.html`, the narration track and the mixed video to `~/runs/up/<UTC time>-station/` (set `RUNS_DIR` to change it), and `up.json` records the images, checkpoint and commit it used. The model server stays up between jobs.

**What it needs.** Arc Pro B70 cards with their driver, `xpu-smi`, Docker with BuildKit, `bash` and `python3` on the host. The first run needs the network for Docker Hub, the Ubuntu and Intel apt repositories, PyPI, GitHub (spaCy's English model) and Hugging Face. On the test host, `docker images` listed `vllm/vllm-openai-xpu:v0.26.0` at 37.4 GB, the built app image at 40.3 GB (most of it the base's layers) and `vllm/vllm-openai-xpu:v0.33.0` at 21.2 GB. On the same host the checkpoint folder takes 19 GB and OpenVINO Whisper 790 MB.

## What `up.sh` does

| Step | What | Skipped when |
|---|---|---|
| 1. Checks | Docker answers; `xpu-smi discovery` lists the B70 cards (`CARDS_REQUIRED`, default 2); card 0's two device nodes exist (card 0 is the B70 with the lowest PCI address, as `ZE_ENABLE_PCI_ID_DEVICE_ORDER=1` and `xpu-smi` number them); the film is a plain file in `MEDIA_DIR`; no tag-run or demo container is running | never |
| 2. Model server image | pulls `vllm/vllm-openai-xpu:v0.33.0` and compares its ID with the tag's | the image is there |
| 3. App image | builds `APP_IMAGE` (default `gapcaster-app:recipe`) from `Dockerfile` and `constraints.txt`, using a context of only `pyproject.toml`, `README.md`, `LICENSE` and `gapcaster/`. It refuses the names `gapcaster-app:1` and `gapcaster-app:2`, so a rebuild never takes the tag image's name | the image is there (`REBUILD=1` builds again) |
| 4. Models | downloads the checkpoint at the tag's revision and OpenVINO Whisper at its pinned revision into `MODELS_DIR`, and Kokoro-82M's weights and voice into `MODELS_DIR/.hf` with `gapcaster prepare` | each is there (for the checkpoint and Whisper, it prints the revision recorded in the folder) |
| 5. Model server | starts Qwen3.8-27B INT4 on card 0 with the server command of `scripts/demo.sh`: card 0's two device nodes only, without `--privileged`, models read-only, port `PORT` (8000) on 127.0.0.1 | it is already running and healthy |
| 6. Station job | `gapcaster run` on card 0 with the tag's Station flags (`--concurrency 32`, OpenVINO Whisper on the card, Kokoro on the CPU), `--cap-add SYS_NICE` for `numactl --membind`; Tears of Steel gets its cast sheet and, if `TOS-en.srt` is in `MEDIA_DIR`, its subtitles for comparison | never |

On a host laid out like the contest's (344 logical CPUs, 4 NUMA nodes), the server and the job get the CPU and memory sets of `scripts/tag-runs.sh` for card 0. Anywhere else nothing is pinned unless you set `SRV_CPUS`, `SRV_MEMS`, `SRV_CCL`, `JOB_CPUS` and `JOB_MEMS`. The header of `up.sh` lists every setting.

`up.sh` does not start `scripts/vllm-watchdog.sh`. For long jobs, start it as in step 3 of the main README's [By hand](../../README.md#by-hand-the-commands-of-the-development-rounds) section, with one change: those commands watch `CONTAINER=gc-vllm-0`, and `up.sh` names its model server `gc-up-vllm-0` (on 127.0.0.1, port `PORT`). From the clone:

```bash
CONTAINER=gc-up-vllm-0 URL=http://127.0.0.1:8000/v1 setsid bash scripts/vllm-watchdog.sh > watchdog-up.log 2>&1 &
```

Change the port in `URL` if you set `PORT`. The watchdog uses `DOCKER` as `up.sh` does (export it, as in the quick start, if Docker needs sudo). Stop the watchdog before `deploy/b70/up.sh stop`, as that section says for any server stopped on purpose.

Run `deploy/b70/up.sh stop` before `scripts/demo.sh` or `scripts/tag-runs.sh`, which need port 8000 and card 0 (and the tag's app image, above).

## Verified on 2 Dec 2026

Where and how: the contest's B70 host (two Arc Pro B70, Docker 29.8.1), from a copy of commit `12e20f3` plus `deploy/b70/` in a new folder, with `DOCKER="sudo -n docker"` and the image name `gapcaster-app:recipe-test`. The GPU compiler cache was a new, empty folder.

**Every figure in this section is from a deploy test of a 30 s excerpt (seconds 0–30 of *Tears of Steel*), one run each, exploratory. They are not tag rows, and they are not comparable with the per-content-minute rates of the tag:** on a 30 s excerpt the fixed costs of each job, such as loading Whisper and Kokoro, weigh far more. The build times and the model server's start are single measurements on this host. The job's figures are GapCaster's own (`script.json`): the job alone, without the model server's start, including loading Whisper and Kokoro.

| Deploy test of 2 Dec (30 s excerpt, one run each, exploratory; not a tag row) | Command | `up.sh` exit | App image build | Model server ready after | 30 s of film processed in | Lines placed, over their gap |
|---|---|---|---|---|---|---|
| Run 1 | `up.sh tears_of_steel_720p.mov --start 0 --end 30`, with the Dockerfile before `constraints.txt` existed | 0 | 134 s | 75 s | 35.6 s | 3, 0 |
| Run 2 | `up.sh` (no arguments: the image already built, the model server reused) | 0 | skipped | reused | 30.6 s | 3, 0 |
| Run 3 | `REBUILD=1 up.sh tears_of_steel_720p.mov --start 0 --end 30`, with the files as published here | 0 | 124 s | 75 s | 32.6 s | 3, 0 |

- `constraints.txt` was written from the versions pip installed in run 1. Run 3 installed exactly those versions, and the two images' package lists are identical. Run 3's build reused run 1's apt layer from Docker's build cache.
- In both builds pip prints an `ERROR` about two packages of the base image's vLLM install (`xgrammar` wants `triton`, `nixl` wants `nixl-cu13`). The app image does not run vLLM, and the build carries on.
- `docker inspect` of the model server: card 0's two device nodes only (`/dev/dri/card1`, `/dev/dri/renderD128`), not privileged, CPU set 0-15, models mounted read-only.
- `up.sh stop` exited 0 after runs 2 and 3 and removed the model server. The other containers on the host were left as they were.

Not exercised, because everything was already on the host: the pulls of both vLLM images (the v0.33.0 image's ID matched the tag's) and the downloads of step 4 (the checkpoint folder records revision `e45c27e8`, the Whisper folder `b568445d`, and Kokoro-82M was in `MODELS_DIR/.hf`). Also not run: a host with another CPU layout (nothing pinned), `CARDS_REQUIRED=1`, and a full-length film. `up.sh` runs one Station on card 0; the two-card modes are in `scripts/demo.sh` and `scripts/tag-runs.sh`.

The console output of all three runs and of `up.sh stop` is in [`verified-2026-12-02.log`](verified-2026-12-02.log), with only the terminal colour codes removed.
