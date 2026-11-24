#!/bin/bash
# One command for a Station or a Studio on a host with two Arc Pro B70 cards (the video's on-camera takes use it):
#
#   scripts/demo.sh station FILM [gapcaster run options]      one Station (card 0 and its CPU socket), one film
#   scripts/demo.sh studio [--offline-at S] FILM [FILM...]     two Stations (one per card) work through a queue;
#                                                              --offline-at stops card 1's server S seconds in
#                                                              (docker stop; its watchdog starts it again)
#   scripts/demo.sh stop                                       stop the demo's model servers
#
# FILM is a file name in MEDIA_DIR (default ~/media): letters, digits, '.', '_' and '-' only. The images, the
# vllm serve command (SERVE), the run flags, the concurrency and the CPU and memory sets are those of
# scripts/tag-runs.sh, and tests/test_tag_runs.py checks that they match; the docker options are copied by hand.
# A Station's containers see only card 0's device nodes, as in the tag runs, and a Station demo first removes card
# 1's demo server. A model server already running from an earlier demo is reused; each gets the tag runs' watchdog.
# Each demo writes RUNS_DIR/demo/<UTC time>-<mode>/: the run's output, its console log, the cards' memory and
# power once a second (card0.csv, card1.csv) and demo.json. These runs are not tag runs: the published results
# come from scripts/tag-runs.sh. It refuses to start while a tag run's container is running; run
# `scripts/demo.sh stop` before starting tag runs, which need ports 8000 and 8001.
set -u
CODE=$(cd "$(dirname "$0")/.." && pwd)
RUNS_DIR=${RUNS_DIR:-$HOME/runs}
MODELS_DIR=${MODELS_DIR:-$HOME/models}
MEDIA_DIR=${MEDIA_DIR:-$HOME/media}
DOCKER=${DOCKER:-docker}
XPU_SMI=${XPU_SMI:-xpu-smi}
GPU_CACHE_DIR=${GPU_CACHE_DIR:-$RUNS_DIR/gpu-compiler-cache}

# The same as scripts/tag-runs.sh.
SRV0_CPUS=${SRV0_CPUS:-0-15}; SRV0_MEMS=${SRV0_MEMS:-0,1}; SRV0_CCL=${SRV0_CCL:-15}
SRV1_CPUS=${SRV1_CPUS:-86-101}; SRV1_MEMS=${SRV1_MEMS:-2,3}; SRV1_CCL=${SRV1_CCL:-101}
JOB0_CPUS=${JOB0_CPUS:-16-85,188-257}; JOB0_MEMS=${JOB0_MEMS:-0,1}
JOB1_CPUS=${JOB1_CPUS:-102-171,274-343}; JOB1_MEMS=${JOB1_MEMS:-2,3}
APP_IMAGE=gapcaster-app:2
VLLM_IMAGE=vllm/vllm-openai-xpu:v0.33.0
EXPECT_APP_IMAGE_ID_TAG=sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4
MODEL=Qwen3.8-27B-INT4
CKPT_REPO=RedHatAI/Qwen3.8-27B-INT4
CKPT_REVISION=e45c27e8f463817db788d141a73a3c235a0a7c0c
WHISPER_DIR=whisper-large-v3-turbo-int8-ov
UTIL=0.80
CAP='{"image":{"count":2,"width":768,"height":432}}'
STATION_CONC=32
QUEUE_CONC=16
FLAGS="--backend openai --model qwen --write-workers 16 --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8 --llm-recover-timeout 900"
QFLAGS="--model qwen --asr openvino --asr-device GPU --tts kokoro --tts-device cpu --tts-workers 4 --tts-threads 8 --write-workers 16 --llm-recover-timeout 900"
SERVE='sleep 5; source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; exec vllm serve "/models/$MODEL" --served-model-name qwen --tensor-parallel-size "$TP" --gpu-memory-utilization "$UTIL" --max-model-len 8192 --block-size 64 --enforce-eager --host "$HOST" --port "$PORT" --no-enable-prefix-caching --trust-remote-code --limit-mm-per-prompt "$LIMIT_JSON"'
U0=http://127.0.0.1:8000/v1; U1=http://127.0.0.1:8001/v1

say(){ printf '\033[1m%s\033[0m\n' "$*"; }
tilde(){ local t='~'; if [ -n "$HOME" ] && [ "$HOME" != / ]; then printf '%s' "${1//"$HOME"/$t}"; else printf '%s' "$1"; fi; }
die(){ echo "demo: $(tilde "$*")" >&2; exit 1; }
qargv(){ local out="" a; for a in "$@"; do out="$out$(printf '%q' "$a") "; done; printf '%s' "${out% }"; }
# each console line as it arrives, also written with its host time (epoch seconds) to console-timed.log, so the
# video's overlays can be placed on the take's timeline
stamp(){ python3 -u -c 'import sys, time
f = open(sys.argv[1], "a")
for line in sys.stdin:
    f.write(f"{time.time():.3f} {line}"); f.flush(); sys.stdout.write(line); sys.stdout.flush()' "$1"; }
utc(){ date -u +%FT%TZ; }
usage(){ sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
running(){ [ "$($DOCKER inspect -f '{{.State.Running}}' "$1" 2>/dev/null)" = true ]; }
healthy(){ $DOCKER exec "$1" python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$2/health', timeout=3)" >/dev/null 2>&1; }

MODE=${1:-}; shift || true
case "$MODE" in
  stop) for c in gc-demo-job gc-demo-queue gc-demo-vllm-0 gc-demo-vllm-1; do
          [ -f "$RUNS_DIR/demo/.watchdog-$c.pid" ] && { kill "$(cat "$RUNS_DIR/demo/.watchdog-$c.pid")" 2>/dev/null; rm -f "$RUNS_DIR/demo/.watchdog-$c.pid"; }
          $DOCKER inspect "$c" >/dev/null 2>&1 && $DOCKER rm -f "$c" >/dev/null 2>&1 && echo "stopped $c"
        done; exit 0 ;;
  station|studio) ;;
  *) usage ;;
esac
OFFLINE_AT=""
[ "$MODE" = studio ] && [ "${1:-}" = --offline-at ] && { OFFLINE_AT=${2:-}; shift 2; }
[ -z "$OFFLINE_AT" ] || [[ "$OFFLINE_AT" =~ ^[0-9]+$ ]] || die "--offline-at takes whole seconds"
[ $# -ge 1 ] || usage
[ -z "$($DOCKER ps -q --filter name=gc-vllm- --filter name=gc-job- --filter name=gc-queue- 2>/dev/null)" ] \
  || die "a tag run's container is running; demos wait until the cards are free"
[ -z "$($DOCKER ps -aq --filter name=gc-demo-job --filter name=gc-demo-queue 2>/dev/null)" ] \
  || die "a demo job or queue is still there (Ctrl-C does not stop it): scripts/demo.sh stop"
if [ "$MODE" = station ]; then      # a Station uses card 0 only: remove card 1's demo server (watchdog first)
  pf="$RUNS_DIR/demo/.watchdog-gc-demo-vllm-1.pid"
  [ -f "$pf" ] && { kill "$(cat "$pf")" 2>/dev/null; rm -f "$pf"; }
  $DOCKER inspect gc-demo-vllm-1 >/dev/null 2>&1 && $DOCKER rm -f gc-demo-vllm-1 >/dev/null 2>&1 \
    && say "card 1: demo model server removed (a Station uses card 0 only)"
fi

# card 0's two device nodes, as in scripts/tag-runs.sh
C0R=$(ls -1 /dev/dri/by-path/ 2>/dev/null | grep -E '^pci-[0-9a-f:.]+-render$' | sort | head -1)
[ -n "$C0R" ] || die "no render node in /dev/dri/by-path"
C0_PCI=${C0R#pci-}; C0_PCI=${C0_PCI%-render}
CARD0=(--device="$(readlink -f "/dev/dri/by-path/pci-$C0_PCI-card")" --device="$(readlink -f "/dev/dri/by-path/$C0R")")
ALL_CARDS=(--privileged --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path)

COMMIT=$(git -C "$CODE" rev-parse HEAD 2>/dev/null || echo unknown)
DIRTY=$([ -n "$(git -C "$CODE" status --porcelain 2>/dev/null)" ] && echo " (with uncommitted changes)")
TAG_FOUND=$(git -C "$CODE" describe --exact-match --tags HEAD 2>/dev/null || echo "none")
APP_IMAGE_ID=$($DOCKER image inspect -f '{{.Id}}' "$APP_IMAGE" 2>/dev/null) || die "no image $APP_IMAGE"
[ "$APP_IMAGE_ID" = "$EXPECT_APP_IMAGE_ID_TAG" ] || say "warning: $APP_IMAGE is $APP_IMAGE_ID, not the tag's image"
OUT=$RUNS_DIR/demo/$(date -u +%Y%m%dT%H%M%SZ)-$MODE
mkdir -p "$OUT" "$GPU_CACHE_DIR"
MOUNTS=(-v "$MEDIA_DIR:/media:ro" -v "$MODELS_DIR:/models" -v "$OUT:/out" -v "$CODE:/app:ro" -v "$GPU_CACHE_DIR:/root/.cache/neo_compiler_cache")
ENVS=(-e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 -e HF_HOME=/models/.hf -e "GAPCASTER_OV_WHISPER=/models/$WHISPER_DIR"
      -e "GAPCASTER_COMMIT=$COMMIT$DIRTY" -e "GAPCASTER_IMAGE=$APP_IMAGE $APP_IMAGE_ID" -e "GAPCASTER_CHECKPOINT=$CKPT_REPO@$CKPT_REVISION"
      -e HF_ENDPOINT=http://127.0.0.1:9 -e PYTHONWARNINGS=ignore -e PYTHONUNBUFFERED=1)

server(){ # $1 name, $2 card (0|1), $3 port, $4 cpus, $5 mems, $6 ccl
  if running "$1" && healthy "$1" "$3"; then say "card $2: model server already running"; return 0; fi
  local dev=("${ALL_CARDS[@]}"); [ "$2" = 0 ] && dev=("${CARD0[@]}")
  $DOCKER rm -f "$1" >/dev/null 2>&1
  $DOCKER run -d --name "$1" --net=host "${dev[@]}" --ipc=host --shm-size=20g --cpuset-cpus "$4" --cpuset-mems "$5" \
    -e CCL_WORKER_COUNT=1 -e "CCL_WORKER_AFFINITY=$6" -v "$MODELS_DIR:/models" -e "ZE_AFFINITY_MASK=$2" -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 \
    -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e VLLM_ALLOW_LONG_MAX_MODEL_LEN=1 \
    -e VLLM_HOST_IP=127.0.0.1 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e "LIMIT_JSON=$CAP" -e "UTIL=$UTIL" -e "PORT=$3" \
    -e HOST=127.0.0.1 -e "MODEL=$MODEL" -e TP=1 --entrypoint bash "$VLLM_IMAGE" -c "$SERVE" >/dev/null || die "card $2: the model server did not start"
  say "card $2: starting the model server (Qwen3.8-27B INT4)"
  local t0; t0=$(date +%s)
  until healthy "$1" "$3"; do
    running "$1" || die "card $2: the model server stopped while starting (docker logs $1)"
    [ $(( $(date +%s) - t0 )) -gt 1200 ] && die "card $2: the model server was not ready after 1200 s"
    sleep 3
  done
  say "card $2: ready after $(( $(date +%s) - t0 )) s"
}
watchdog(){ # $1 name, $2 port: the tag runs' watchdog, which also starts a stopped server again
  local pf="$RUNS_DIR/demo/.watchdog-$1.pid"
  [ -f "$pf" ] && kill -0 "$(cat "$pf")" 2>/dev/null && return 0
  DOCKER="$DOCKER" CONTAINER="$1" URL="http://127.0.0.1:$2/v1" INTERVAL=10 setsid bash "$CODE/scripts/vllm-watchdog.sh" \
    >> "$RUNS_DIR/demo/watchdog-$1.log" 2>&1 < /dev/null &
  echo $! > "$pf"
}
extra(){ # the tag's options for a film: Tears of Steel gets its cast sheet and official subtitles
  case "$1" in tears_of_steel*) echo "--cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt";; esac
}
if [ "$MODE" = station ]; then FILMS=("$1"); else FILMS=("$@"); fi
for f in "${FILMS[@]}"; do
  [[ $f =~ ^[A-Za-z0-9._-]+$ ]] || die "film names may contain only letters, digits, . _ -: $f"
  [ -f "$MEDIA_DIR/$f" ] || die "no $f in $MEDIA_DIR"
  [ ! -L "$MEDIA_DIR/$f" ] || die "$f is a link; the container sees only MEDIA_DIR itself, so put the file there"
  case "$f" in tears_of_steel*)
    [ -f "$MEDIA_DIR/TOS-en.srt" ] && [ ! -L "$MEDIA_DIR/TOS-en.srt" ] \
      || die "TOS-en.srt (Tears of Steel's official subtitles) must be a file in $MEDIA_DIR, not a link";;
  esac
done

$XPU_SMI dump --device 0 --metrics 1,18 --interval 1 --date > "$OUT/card0.csv" 2>/dev/null & L0=$!
$XPU_SMI dump --device 1 --metrics 1,18 --interval 1 --date > "$OUT/card1.csv" 2>/dev/null & L1=$!
OFF=""
trap 'kill $L0 $L1 ${OFF:-} 2>/dev/null' EXIT
T0=$(utc)

if [ "$MODE" = station ]; then
  FILM=$1; shift
  say "Station: card 0 + CPU socket 0 · $FILM · commit ${COMMIT:0:7}$DIRTY · tag $TAG_FOUND"
  server gc-demo-vllm-0 0 8000 "$SRV0_CPUS" "$SRV0_MEMS" "$SRV0_CCL"
  watchdog gc-demo-vllm-0 8000
  # shellcheck disable=SC2046
  $DOCKER run --rm --name gc-demo-job --net=host --ipc=host "${CARD0[@]}" --cap-add SYS_NICE "${MOUNTS[@]}" "${ENVS[@]}" \
    -e ZE_AFFINITY_MASK=0 --entrypoint bash "$APP_IMAGE" -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; numactl --physcpubind=$JOB0_CPUS --membind=$JOB0_MEMS python3 -m gapcaster.cli run $(qargv "/media/$FILM") $(extra "$FILM") --out /out --base-url $U0 --concurrency $STATION_CONC $FLAGS $(qargv "$@") 2>&1 | tee /out/console.log; exit \${PIPESTATUS[0]}" \
    | stamp "$OUT/console-timed.log" | grep --line-buffered -v -E '^\{|^\}|^ +"|^ +\}|^ +\]|^\s*$'
  EC=${PIPESTATUS[0]}
  python3 - "$OUT/script.json" <<'PY' || true
import json, os, sys
if not os.path.exists(sys.argv[1]):
    sys.exit("\033[1mthe run failed: see console.log\033[0m")
m = json.load(open(sys.argv[1]))["metrics"]
print(f"\033[1mdone: {m['clip_seconds']:.0f} s of film, processed in {m['processing_seconds']:.0f} s "
      f"(the job alone, not the model server's start) · {m['lines_placed']} lines placed, {m['overflow_lines']} over their gap\033[0m")
PY
else
  say "Studio: two Stations (card 0 + socket 0, card 1 + socket 1) · $# films · commit ${COMMIT:0:7}$DIRTY · tag $TAG_FOUND"
  server gc-demo-vllm-0 0 8000 "$SRV0_CPUS" "$SRV0_MEMS" "$SRV0_CCL"
  server gc-demo-vllm-1 1 8001 "$SRV1_CPUS" "$SRV1_MEMS" "$SRV1_CCL"
  watchdog gc-demo-vllm-0 8000; watchdog gc-demo-vllm-1 8001
  ENQ=""; i=0
  for f in "$@"; do i=$((i + 1)); x=$(extra "$f")
    ENQ="${ENQ}python3 -m gapcaster.cli enqueue /out/q $(qargv "/media/$f") --out $(qargv "/out/films/$i-${f%.*}")${x:+ -- $x} >/dev/null && "; done
  if [ -n "$OFFLINE_AT" ]; then
    ( sleep "$OFFLINE_AT" && { echo "$(utc) docker stop gc-demo-vllm-1" >> "$OUT/offline-event.txt"
      printf '\033[1m%s\033[0m\n' "card 1: model server taken offline (docker stop)"; $DOCKER stop gc-demo-vllm-1 >/dev/null 2>&1; } ) & OFF=$!
  fi
  $DOCKER run --rm --name gc-demo-queue --net=host --ipc=host "${ALL_CARDS[@]}" "${MOUNTS[@]}" "${ENVS[@]}" --entrypoint bash "$APP_IMAGE" \
    -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; $ENQ python3 -m gapcaster.cli queue /out/q --station '0|$U0|$JOB0_CPUS|$JOB0_MEMS' --station '1|$U1|$JOB1_CPUS|$JOB1_MEMS' --concurrency $QUEUE_CONC --heartbeat 30 -- $QFLAGS 2>&1 | tee /out/console.log; exit \${PIPESTATUS[0]}" | stamp "$OUT/console-timed.log" \
    | grep --line-buffered -v -E '^\{|^\}|^ +"|^ +\}|^ +\]|^\s*$'
  EC=${PIPESTATUS[0]}
  [ -n "$OFF" ] && kill "$OFF" 2>/dev/null
  python3 - "$OUT/q/queue_summary.json" <<'PY' || true
import json, os, sys
if not os.path.exists(sys.argv[1]):
    sys.exit("\033[1mthe queue did not finish: see console.log\033[0m")
s = json.load(open(sys.argv[1]))
print(f"\033[1mdone: {s.get('films_done')} films done, {s.get('films_failed')} failed · {s.get('content_seconds', 0) / 60:.1f} min of film "
      f"in {s.get('wall_seconds', 0) / 60:.1f} min on the clock\033[0m")
PY
fi
python3 - "$OUT/demo.json" "$MODE" "$COMMIT$DIRTY" "$TAG_FOUND" "$APP_IMAGE $APP_IMAGE_ID" "$T0" "$(utc)" "$EC" "${CARD0[*]}" "${FILMS[*]}" <<'PY'
import json, sys
k = ["mode", "commit", "tag", "app_image", "start_utc", "end_utc", "exit", "station_devices", "films"]
json.dump(dict(zip(k, sys.argv[2:])), open(sys.argv[1], "w"), indent=1)
PY
echo "output: $(tilde "$OUT")"
exit "$EC"
