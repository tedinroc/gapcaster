#!/bin/bash
# GapCaster on a host with Intel Arc Pro B70 cards, from a clone of this repository: a reference deploy path.
#
#   deploy/b70/up.sh [FILM [gapcaster run options]]   check the host, get the images and models, start card 0's
#                                                     model server and run one Station job on FILM
#   deploy/b70/up.sh stop                             remove the containers this script started
#
# FILM is a file name in MEDIA_DIR (default tears_of_steel_720p.mov): letters, digits, '.', '_' and '-' only. With no
# run options the job reads seconds 0-30 of the film (--start 0 --end 30). Steps, each skipped when already done:
#   1. checks: Docker, xpu-smi, the B70 cards (CARDS_REQUIRED, default 2) and their device nodes, python3
#   2. pulls the model server's image, vllm/vllm-openai-xpu:v0.33.0, as scripts/tag-runs.sh pins it
#   3. builds the app image APP_IMAGE (default gapcaster-app:recipe) from deploy/b70/Dockerfile
#   4. fetches into MODELS_DIR: Qwen3.8-27B INT4 at the tag's revision, OpenVINO Whisper INT8, and Kokoro's weights
#      and voice (`gapcaster prepare`)
#   5. starts card 0's model server as scripts/demo.sh does (card 0's two device nodes only, no --privileged)
#   6. runs one Station job on card 0 and prints where its output is
# The model server stays up for the next job (`up.sh stop` removes it). The rebuilt image is not the tag's image,
# so these runs are not tag runs: see deploy/b70/README.md.
#
# Settings (environment variables; the defaults follow scripts/demo.sh):
#   DOCKER ("docker"; e.g. "sudo -n docker")  XPU_SMI (xpu-smi)  MODELS_DIR (~/models)  MEDIA_DIR (~/media)
#   RUNS_DIR (~/runs; each job writes RUNS_DIR/up/<UTC time>-station/)  GPU_CACHE_DIR ($RUNS_DIR/gpu-compiler-cache)
#   APP_IMAGE (gapcaster-app:recipe)  REBUILD (0; 1 builds again)  PORT (8000)  CARDS_REQUIRED (2)
#   SRV_CPUS SRV_MEMS SRV_CCL JOB_CPUS JOB_MEMS: card 0's CPU and memory sets. On a host laid out like the contest's
#   (344 logical CPUs, 4 NUMA nodes) the defaults are those of scripts/tag-runs.sh; elsewhere nothing is pinned
#   unless you set them (take your lists from lscpu and numactl -H).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
CODE=$(cd "$HERE/../.." && pwd)
DOCKER=${DOCKER:-docker}
XPU_SMI=${XPU_SMI:-xpu-smi}
MODELS_DIR=${MODELS_DIR:-$HOME/models}
MEDIA_DIR=${MEDIA_DIR:-$HOME/media}
RUNS_DIR=${RUNS_DIR:-$HOME/runs}
GPU_CACHE_DIR=${GPU_CACHE_DIR:-$RUNS_DIR/gpu-compiler-cache}
APP_IMAGE=${APP_IMAGE:-gapcaster-app:recipe}
REBUILD=${REBUILD:-0}
PORT=${PORT:-8000}
CARDS_REQUIRED=${CARDS_REQUIRED:-2}

# Pinned as in scripts/tag-runs.sh and scripts/demo.sh.
VLLM_IMAGE=vllm/vllm-openai-xpu:v0.33.0
EXPECT_VLLM_IMAGE_ID=sha256:be3a9aea234be64ffc2816ac561c597e0f0b1f44a61a7f4912780e4d77450086
TAG_APP_IMAGE_ID=sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4   # gapcaster-app:2, not rebuilt here
MODEL=Qwen3.8-27B-INT4
CKPT_REPO=RedHatAI/Qwen3.8-27B-INT4
CKPT_REVISION=e45c27e8f463817db788d141a73a3c235a0a7c0c
WHISPER_DIR=whisper-large-v3-turbo-int8-ov
WHISPER_REPO=OpenVINO/whisper-large-v3-turbo-int8-ov
WHISPER_REVISION=b568445dd5dc8c695bde596f8acbb4694fd6ba64   # the revision in the contest host's models folder
UTIL=0.80
CAP='{"image":{"count":2,"width":768,"height":432}}'
STATION_CONC=32
FLAGS="--backend openai --model qwen --write-workers 16 --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8 --llm-recover-timeout 900"
SERVE='sleep 5; source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; exec vllm serve "/models/$MODEL" --served-model-name qwen --tensor-parallel-size "$TP" --gpu-memory-utilization "$UTIL" --max-model-len 8192 --block-size 64 --enforce-eager --host "$HOST" --port "$PORT" --no-enable-prefix-caching --trust-remote-code --limit-mm-per-prompt "$LIMIT_JSON"'
SRV=gc-up-vllm-0
JOB=gc-up-job

say(){ printf '\033[1m%s\033[0m\n' "$*"; }
tilde(){ local t='~'; if [ -n "$HOME" ] && [ "$HOME" != / ]; then printf '%s' "${1//"$HOME"/$t}"; else printf '%s' "$1"; fi; }
die(){ echo "up: $(tilde "$*")" >&2; exit 1; }
qargv(){ local out="" a; for a in "$@"; do out="$out$(printf '%q' "$a") "; done; printf '%s' "${out% }"; }
utc(){ date -u +%FT%TZ; }
running(){ [ "$($DOCKER inspect -f '{{.State.Running}}' "$1" 2>/dev/null)" = true ]; }
healthy(){ $DOCKER exec "$1" python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$2/health', timeout=3)" >/dev/null 2>&1; }
listening(){ (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
rev_of(){ head -1 "$1/.cache/huggingface/download/config.json.metadata" 2>/dev/null; }

case "${1:-}" in
  stop) for c in "$JOB" "$SRV"; do $DOCKER inspect "$c" >/dev/null 2>&1 && $DOCKER rm -f "$c" >/dev/null && echo "removed $c"; done
        exit 0 ;;
  -h|--help) sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
FILM=${1:-tears_of_steel_720p.mov}; shift || true
RUNOPTS=("$@"); [ ${#RUNOPTS[@]} -gt 0 ] || RUNOPTS=(--start 0 --end 30)
case "$APP_IMAGE" in gapcaster-app:1|gapcaster-app:2)
  die "APP_IMAGE=$APP_IMAGE is the name of the tag's image; a rebuild is not that image, so give it another name";; esac

# 1. checks ---------------------------------------------------------------------------------------------------------
say "1/6 checks"
command -v python3 >/dev/null || die "python3 not found on the host"
$DOCKER version --format '{{.Server.Version}}' >/dev/null 2>&1 \
  || die "'$DOCKER' cannot reach a Docker daemon (set DOCKER=\"sudo -n docker\" if Docker needs sudo)"
echo "docker: server $($DOCKER version --format '{{.Server.Version}}')"
command -v "$XPU_SMI" >/dev/null || die "$XPU_SMI not found (Intel XPU Manager / xpu-smi)"
# the B70 cards in PCI order; card 0 is the first, as ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 and xpu-smi number them
B70S=$($XPU_SMI discovery -j 2>/dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin).get("device_list", [])
print(" ".join(sorted(x["pci_bdf_address"] for x in d if "B70" in x.get("device_name", ""))))') \
  || die "$XPU_SMI discovery -j did not answer"
read -r -a B70S <<< "$B70S"
echo "B70 cards: ${#B70S[@]} (${B70S[*]:-none})"
[ ${#B70S[@]} -ge "$CARDS_REQUIRED" ] || die "found ${#B70S[@]} Arc Pro B70 card(s), need $CARDS_REQUIRED (CARDS_REQUIRED=1 for a Station only)"
C0_PCI=${B70S[0]}
for n in card render; do [ -e "/dev/dri/by-path/pci-$C0_PCI-$n" ] || die "no /dev/dri/by-path/pci-$C0_PCI-$n"; done
CARD0=(--device="$(readlink -f "/dev/dri/by-path/pci-$C0_PCI-card")" --device="$(readlink -f "/dev/dri/by-path/pci-$C0_PCI-render")")
echo "card 0: $C0_PCI -> ${CARD0[*]}"
[[ $FILM =~ ^[A-Za-z0-9._-]+$ ]] || die "film names may contain only letters, digits, . _ -: $FILM"
if [ ! -f "$MEDIA_DIR/$FILM" ]; then
  [ "$FILM" = tears_of_steel_720p.mov ] && echo "get the default film and its subtitles with:
  mkdir -p $(tilde "$MEDIA_DIR") && cd $(tilde "$MEDIA_DIR")
  curl -LO https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov
  curl -LO https://download.blender.org/demo/movies/ToS/subtitles/TOS-en.srt" >&2
  die "no $FILM in $MEDIA_DIR"
fi
[ ! -L "$MEDIA_DIR/$FILM" ] || die "$FILM is a link; the container sees only MEDIA_DIR itself, so put the file there"
EXTRA=()
case "$FILM" in tears_of_steel*)   # the tag's options for Tears of Steel: its cast sheet, and its subtitles if present
  EXTRA=(--cast /app/configs/cast_tears_of_steel.yaml)
  [ -f "$MEDIA_DIR/TOS-en.srt" ] && [ ! -L "$MEDIA_DIR/TOS-en.srt" ] && EXTRA+=(--ref-srt /media/TOS-en.srt);;
esac
[ -z "$($DOCKER ps -q --filter name=gc-vllm- --filter name=gc-job- --filter name=gc-queue- --filter name=gc-demo- 2>/dev/null)" ] \
  || die "a tag run or demo container is running; wait until the cards are free"
[ -z "$($DOCKER ps -aq --filter "name=$JOB" 2>/dev/null)" ] || die "a job container $JOB is still there: deploy/b70/up.sh stop"
if [ -d /sys/devices/system/node/node3 ] && [ "$(nproc --all)" -ge 344 ]; then
  SRV_CPUS=${SRV_CPUS:-0-15}; SRV_MEMS=${SRV_MEMS:-0,1}; SRV_CCL=${SRV_CCL:-15}
  JOB_CPUS=${JOB_CPUS:-16-85,188-257}; JOB_MEMS=${JOB_MEMS:-0,1}
else
  SRV_CPUS=${SRV_CPUS:-}; SRV_MEMS=${SRV_MEMS:-}; SRV_CCL=${SRV_CCL:-}; JOB_CPUS=${JOB_CPUS:-}; JOB_MEMS=${JOB_MEMS:-}
fi
SRV_PIN=(); [ -n "$SRV_CPUS" ] && SRV_PIN=(--cpuset-cpus "$SRV_CPUS" --cpuset-mems "$SRV_MEMS" -e "CCL_WORKER_AFFINITY=$SRV_CCL")
JOB_PIN=""; [ -n "$JOB_CPUS" ] && JOB_PIN="numactl --physcpubind=$JOB_CPUS --membind=$JOB_MEMS"
echo "CPU sets: server ${SRV_CPUS:-not pinned} (memory ${SRV_MEMS:--}), job ${JOB_CPUS:-not pinned} (memory ${JOB_MEMS:--})"

# 2. the model server's image ---------------------------------------------------------------------------------------
say "2/6 model server image $VLLM_IMAGE"
$DOCKER image inspect "$VLLM_IMAGE" >/dev/null 2>&1 || $DOCKER pull "$VLLM_IMAGE" || die "could not pull $VLLM_IMAGE"
VLLM_ID=$($DOCKER image inspect -f '{{.Id}}' "$VLLM_IMAGE")
if [ "$VLLM_ID" = "$EXPECT_VLLM_IMAGE_ID" ]; then echo "$VLLM_IMAGE is $VLLM_ID, the tag's"
else echo "note: $VLLM_IMAGE is $VLLM_ID, not the tag's ${EXPECT_VLLM_IMAGE_ID:0:19}…"; fi

# 3. the app image --------------------------------------------------------------------------------------------------
say "3/6 app image $APP_IMAGE"
if [ "$REBUILD" = 1 ] || ! $DOCKER image inspect "$APP_IMAGE" >/dev/null 2>&1; then
  CTX=$(mktemp -d) || die "mktemp failed"
  cp "$CODE/pyproject.toml" "$CODE/README.md" "$CODE/LICENSE" "$HERE/Dockerfile" "$HERE/constraints.txt" "$CTX/" \
    || die "could not stage the build context"
  (cd "$CODE" && tar --exclude=__pycache__ -cf - gapcaster) | tar -xf - -C "$CTX" || die "could not stage the build context"
  T=$(date +%s)
  $DOCKER build --progress=plain -t "$APP_IMAGE" "$CTX"; BEC=$?
  rm -rf "$CTX"
  [ "$BEC" = 0 ] || die "the build of $APP_IMAGE failed (exit $BEC)"
  echo "built $APP_IMAGE in $(( $(date +%s) - T )) s"
else
  echo "$APP_IMAGE is already built (REBUILD=1 builds it again)"
fi
APP_ID=$($DOCKER image inspect -f '{{.Id}}' "$APP_IMAGE") || die "no image $APP_IMAGE"
echo "$APP_IMAGE is $APP_ID; the tag's image (gapcaster-app:2) is ${TAG_APP_IMAGE_ID:0:19}…, so runs on this image are not tag runs"

# 4. models ---------------------------------------------------------------------------------------------------------
say "4/6 models in $(tilde "$MODELS_DIR")"
mkdir -p "$MODELS_DIR" "$RUNS_DIR/up" "$GPU_CACHE_DIR" || die "cannot create MODELS_DIR, RUNS_DIR or GPU_CACHE_DIR"
fetch(){ # repo, revision, folder in MODELS_DIR
  echo "downloading $1 at $2 into $(tilde "$MODELS_DIR/$3")"
  $DOCKER run --rm --net=host -v "$MODELS_DIR:/models" -e HF_HOME=/models/.hf --entrypoint python3 "$APP_IMAGE" -c \
    'import sys; from huggingface_hub import snapshot_download; print(snapshot_download(sys.argv[1], revision=sys.argv[2], local_dir="/models/" + sys.argv[3]))' \
    "$1" "$2" "$3" || die "the download of $1 failed"
}
check_rev(){ # folder, expected revision
  local r; r=$(rev_of "$MODELS_DIR/$1")
  if [ -z "$r" ]; then echo "$1: present (its revision is not recorded in the folder)"
  elif [ "$r" = "$2" ]; then echo "$1: present, revision ${r:0:8}"
  else echo "note: $1 is revision ${r:0:8}, not ${2:0:8}"; fi
}
if [ -f "$MODELS_DIR/$MODEL/config.json" ] && [ -f "$MODELS_DIR/$MODEL/model.safetensors.index.json" ]; then check_rev "$MODEL" "$CKPT_REVISION"
else fetch "$CKPT_REPO" "$CKPT_REVISION" "$MODEL"; fi
if [ -f "$MODELS_DIR/$WHISPER_DIR/openvino_encoder_model.xml" ]; then check_rev "$WHISPER_DIR" "$WHISPER_REVISION"
else fetch "$WHISPER_REPO" "$WHISPER_REVISION" "$WHISPER_DIR"; fi
if ls "$MODELS_DIR"/.hf/hub/models--hexgrad--Kokoro-82M/snapshots/*/voices/af_heart.pt >/dev/null 2>&1 \
   && ls "$MODELS_DIR"/.hf/hub/models--hexgrad--Kokoro-82M/snapshots/*/kokoro-v1_0.pth >/dev/null 2>&1; then
  echo "Kokoro-82M: present ($(cat "$MODELS_DIR/.hf/hub/models--hexgrad--Kokoro-82M/refs/main" 2>/dev/null | cut -c1-8))"
else
  echo "fetching Kokoro-82M (gapcaster prepare)"
  $DOCKER run --rm --net=host -v "$MODELS_DIR:/models" -v "$CODE:/app:ro" -e HF_HOME=/models/.hf --entrypoint bash "$APP_IMAGE" \
    -c "cd /app && python3 -m gapcaster.cli prepare --ov-whisper /models/$WHISPER_DIR" || die "gapcaster prepare failed"
fi

# 5. card 0's model server ------------------------------------------------------------------------------------------
say "5/6 card 0's model server ($MODEL on $VLLM_IMAGE, port $PORT)"
if running "$SRV" && healthy "$SRV" "$PORT"; then
  echo "already running"
else
  $DOCKER rm -f "$SRV" >/dev/null 2>&1
  listening "$PORT" && die "something else already answers on port $PORT (set PORT)"
  T=$(date +%s)
  $DOCKER run -d --name "$SRV" --net=host "${CARD0[@]}" --ipc=host --shm-size=20g "${SRV_PIN[@]}" \
    -e CCL_WORKER_COUNT=1 -v "$MODELS_DIR:/models:ro" -e ZE_AFFINITY_MASK=0 -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 \
    -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e VLLM_ALLOW_LONG_MAX_MODEL_LEN=1 \
    -e VLLM_HOST_IP=127.0.0.1 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e "LIMIT_JSON=$CAP" -e "UTIL=$UTIL" -e "PORT=$PORT" \
    -e HOST=127.0.0.1 -e "MODEL=$MODEL" -e TP=1 --entrypoint bash "$VLLM_IMAGE" -c "$SERVE" >/dev/null \
    || die "the model server did not start"
  until healthy "$SRV" "$PORT"; do
    running "$SRV" || die "the model server stopped while starting ($DOCKER logs $SRV)"
    [ $(( $(date +%s) - T )) -gt 1200 ] && die "the model server was not ready after 1200 s ($DOCKER logs $SRV)"
    sleep 3
  done
  echo "ready after $(( $(date +%s) - T )) s"
fi

# 6. one Station job ------------------------------------------------------------------------------------------------
COMMIT=${GAPCASTER_COMMIT:-$(git -C "$CODE" rev-parse HEAD 2>/dev/null || echo unknown)}
OUT=$RUNS_DIR/up/$(date -u +%Y%m%dT%H%M%SZ)-station
mkdir -p "$OUT" || die "cannot create $OUT"
say "6/6 Station job: $FILM $(qargv "${RUNOPTS[@]}") -> $(tilde "$OUT")"
T0=$(utc)
$DOCKER run --rm --name "$JOB" --net=host --ipc=host "${CARD0[@]}" --cap-add SYS_NICE \
  -v "$MEDIA_DIR:/media:ro" -v "$MODELS_DIR:/models:ro" -v "$OUT:/out" -v "$CODE:/app:ro" \
  -v "$GPU_CACHE_DIR:/root/.cache/neo_compiler_cache" \
  -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 -e ZE_AFFINITY_MASK=0 -e HF_HOME=/models/.hf -e "GAPCASTER_OV_WHISPER=/models/$WHISPER_DIR" \
  -e "GAPCASTER_COMMIT=$COMMIT" -e "GAPCASTER_IMAGE=$APP_IMAGE $APP_ID" -e "GAPCASTER_CHECKPOINT=$CKPT_REPO@$CKPT_REVISION" \
  -e HF_ENDPOINT=http://127.0.0.1:9 -e PYTHONWARNINGS=ignore -e PYTHONUNBUFFERED=1 \
  --entrypoint bash "$APP_IMAGE" -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; $JOB_PIN python3 -m gapcaster.cli run $(qargv "/media/$FILM") $(qargv "${EXTRA[@]}") --out /out --base-url http://127.0.0.1:$PORT/v1 --concurrency $STATION_CONC $FLAGS $(qargv "${RUNOPTS[@]}") 2>&1 | tee /out/console.log; exit \${PIPESTATUS[0]}" \
  | grep --line-buffered -v -E '^\{|^\}|^ +"|^ +\}|^ +\]|^\s*$'
EC=${PIPESTATUS[0]}
python3 - "$OUT/up.json" "$T0" "$(utc)" "$EC" "$FILM" "$(qargv "${RUNOPTS[@]}")" "$APP_IMAGE $APP_ID" "$VLLM_IMAGE $VLLM_ID" \
  "$CKPT_REPO@$CKPT_REVISION" "$COMMIT" <<'PY'
import json, sys
k = ["start_utc", "end_utc", "exit", "film", "run_options", "app_image", "vllm_image", "checkpoint", "commit"]
d = dict(zip(k, sys.argv[2:]))
d["note"] = "deploy/b70/up.sh on a rebuilt app image: a deploy check, not a tag run"
json.dump(d, open(sys.argv[1], "w"), indent=1)
PY
python3 - "$OUT/script.json" <<'PY' || true
import json, os, sys
if not os.path.exists(sys.argv[1]):
    sys.exit("\033[1mthe job failed: see console.log\033[0m")
m = json.load(open(sys.argv[1]))["metrics"]
print(f"\033[1mdone: {m['clip_seconds']:.0f} s of film, processed in {m['processing_seconds']:.0f} s "
      f"(the job alone, not the model server's start) · {m['lines_placed']} lines placed, {m['overflow_lines']} over their gap\033[0m")
PY
echo "exit $EC · output: $(tilde "$OUT") (review.html, script.json, certificate.html, console.log)"
echo "the model server $SRV stays up for the next job; deploy/b70/up.sh stop removes it"
exit "$EC"
