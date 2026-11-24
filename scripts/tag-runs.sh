#!/bin/bash
# The tag runs of docs/eval-protocol.md section 3.3 (and docs/heldout-protocol.md sections 3-4), on one host with
# two Arc Pro B70 cards. Run it from a clean checkout of the tag:
#
#   scripts/tag-runs.sh --dry-run all          # print every command; runs nothing, reads no held-out file
#   scripts/tag-runs.sh rows 0 1 2 3           # some rows, always in the protocol's order
#   scripts/tag-runs.sh all                    # rows 0-13 (row 13 is the 24-hour run)
#   scripts/tag-runs.sh void N REASON          # record attempt N as void (an operator error; heldout-protocol 4)
#
# Rows (protocol 3.3): 0 Station end to end from a cold server | 1 Station idle 10 min | 2 excerpt x3 --inject 20 |
# 3 full film x5 --inject 40 (headline) | 4 model-only baseline, excerpt + full film | 5 Elephants Dream x3 + its
# baseline | 6 Sintel x1 | 7 both servers idle 10 min | 8 Rush x3 with --inject 40, x3 without | 9 Bilingual x3 |
# 10 queue of 4 films x3 (a Station taken offline in the third) | 11 TP=2 x3 | 12 offline check with packet capture |
# 13 both Stations for 24 hours.
#
# What it guarantees (protocol 3.3):
#  - it refuses to start unless the checkout is clean (`git status --porcelain` empty) and HEAD is exactly the tag
#    ($TAG), and unless the app and vLLM images are the ones written below; GAPCASTER_COMMIT comes from
#    `git rev-parse HEAD`. REHEARSAL=1 allows another commit (the round is labelled "rehearsal"), but never the
#    held-out rows 5 and 6, and the 24-hour run then loops only the development films.
#  - every attempt is written to the append-only attempts.tsv BEFORE it starts (attempt number, row, its full
#    command line and environment, UTC start), and again when it ends (exit code, wall seconds, counted or
#    infrastructure, and why). Paths in the log are written with $HOME as ~ and the checkout as <checkout>, so the
#    log can be published as it is. Every attempt gets a folder of its own; nothing is ever deleted or overwritten.
#  - a row runs only the counted runs it still lacks, so the held-out rows can never get more counted runs than the
#    protocol allows (heldout-protocol 4). An infrastructure failure (the job's container did not start, the model
#    server's container stopped, the disk filled, or LLMServerError) is not counted and is attempted again; after
#    $MAX_INFRA_RETRIES infrastructure failures in a row, that key stops (on the tag the cap is fixed at 3). Anything
#    else, including exit 137 (out of memory) and an attempt left without an end line, counts as a failed run.
#    Whether an attempt is void because its logged command differs from this script is decided by a person from
#    attempts.tsv, before its run folder is opened, and recorded with `tag-runs.sh void N REASON` (an appended void
#    line); the row then repeats that attempt. On the tag the settings that decide the commands are fixed and
#    recorded, one round folder is used, and a second invocation or a left-over job container is refused.
#  - before and after every run: each model server's prefix-cache counters from /metrics (protocol 3.2). For every
#    Station run: the device checks of protocol 3.6 in a container with the job's ZE_* variables, and the other
#    card's memory over the run.
#  - protocol 3.6, the preferred evidence (tried on 24 Nov): every Station container (card 0's model server, each
#    Station job, the device check and row 12) is given only card 0's two device nodes, without --privileged, and
#    without /dev/dri/by-path; a job container gets CAP_SYS_NICE, which numactl --membind needs. Card 0 is the
#    first render node in PCI order, as ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 and xpu-smi number the cards. Card 0's server
#    is set up this way in every row, the two-card rows included. Containers given all of /dev/dri (card 1's server,
#    the TP=2 server, and the job containers of Rush, row 11 and the queues) keep --privileged, as in R18. After every run, each model server's
#    container settings and visible device nodes are recorded (tag-server-NAME.txt).
#  - it refuses to start while a demo container (scripts/demo.sh) exists, and it never starts a model server on a
#    port that something else already answers on.
#  - for the whole invocation: card power and memory (xpu-smi, 1 s) and RAPL (2 s); every run, queue and idle period
#    is a phase in phases.tsv; scripts/energy.py runs at the end (protocol 3.8).
#  - the Intel GPU compiler cache is kept on the host between runs (KEEP_GPU_CACHE=1), as on any installed machine;
#    without it every fresh container compiles Whisper's GPU kernels again (R16).
#  - the 24-hour run starts only after rows 5 and 6 have finished (heldout-protocol 7), writes its planned start
#    and end before it starts, and stops early only if the file $ROUND_DIR/row13-STOP exists, whose first line is
#    the reason (recorded with its time).
#
# Host-specific settings (environment variables; the defaults are those of the contest's B70 host):
#   RUNS_DIR (~/runs) ROUND_DIR ($RUNS_DIR/<tag>) MODELS_DIR (~/models) MEDIA_DIR (~/media) HELDOUT_DIR (~/heldout)
#   DOCKER ("docker"; e.g. "sudo -n docker") SUDO ("sudo -n": RAPL, tcpdump, nsenter) XPU_SMI (xpu-smi)
#   KEEP_GPU_CACHE (1) GPU_CACHE_DIR ($RUNS_DIR/gpu-compiler-cache) IDLE_SECONDS (600) OFFLINE_AT (120) HOURS (24)
#   MAX_INFRA_RETRIES (3) and the CPU sets below.
# Expected files: MEDIA_DIR/tears_of_steel_720p.mov, TOS-en.srt, spring_commons.webm; MODELS_DIR/<MODEL> and
# MODELS_DIR/whisper-large-v3-turbo-int8-ov (gapcaster prepare); HELDOUT_DIR as in heldout/MANIFEST.json.
set -u

usage(){ sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
DRY=0; ROWS=(); VOID_N=""; VOID_REASON=""
if [ "${1:-}" = void ]; then
  [ $# -ge 3 ] || { echo "usage: tag-runs.sh void ATTEMPT REASON..." >&2; exit 2; }
  VOID_N=$2; shift 2; VOID_REASON="$*"; set --
fi
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    all) ROWS=(0 1 2 3 4 5 6 7 8 9 10 11 12 13) ;;
    rows) ;;
    [0-9]|1[0-3]) ROWS+=("$1") ;;
    -h|--help) usage ;;
    *) echo "unknown argument: $1" >&2; usage ;;
  esac
  shift
done
[ -n "$VOID_N" ] || [ ${#ROWS[@]} -gt 0 ] || usage

CODE=$(cd "$(dirname "$0")/.." && pwd)
TAG=stage2-rc1
REHEARSAL=${REHEARSAL:-0}
RUNS_DIR=${RUNS_DIR:-$HOME/runs}
MODELS_DIR=${MODELS_DIR:-$HOME/models}
MEDIA_DIR=${MEDIA_DIR:-$HOME/media}
HELDOUT_DIR=${HELDOUT_DIR:-$HOME/heldout}
DOCKER=${DOCKER:-docker}
SUDO=${SUDO:-sudo -n}
XPU_SMI=${XPU_SMI:-xpu-smi}
KEEP_GPU_CACHE=${KEEP_GPU_CACHE:-1}
GPU_CACHE_DIR=${GPU_CACHE_DIR:-$RUNS_DIR/gpu-compiler-cache}
IDLE_SECONDS=${IDLE_SECONDS:-600}
OFFLINE_AT=${OFFLINE_AT:-120}
HOURS=${HOURS:-24}
MAX_INFRA_RETRIES=${MAX_INFRA_RETRIES:-3}
# CPU sets: each model server on 16 cores of its card's socket; each job on the rest of that socket (B70 host:
# card 0 on NUMA node 0 / socket 0, card 1 on NUMA node 2 / socket 1).
SRV0_CPUS=${SRV0_CPUS:-0-15}; SRV0_MEMS=${SRV0_MEMS:-0,1}; SRV0_CCL=${SRV0_CCL:-15}
SRV1_CPUS=${SRV1_CPUS:-86-101}; SRV1_MEMS=${SRV1_MEMS:-2,3}; SRV1_CCL=${SRV1_CCL:-101}
JOB0_CPUS=${JOB0_CPUS:-16-85,188-257}; JOB0_MEMS=${JOB0_MEMS:-0,1}
JOB1_CPUS=${JOB1_CPUS:-102-171,274-343}; JOB1_MEMS=${JOB1_MEMS:-2,3}

# Frozen at the tag (heldout-protocol 2): the images, the checkpoint and the server flags. In a rehearsal the image
# expectations may be overridden from the environment; on the tag they may not.
APP_IMAGE=gapcaster-app:2
VLLM_IMAGE=vllm/vllm-openai-xpu:v0.33.0
EXPECT_APP_IMAGE_ID_TAG=sha256:d2c39752fe72a0cb5c55b060af7657d566f3d93a153078e8e92a68833b0e7ff4
EXPECT_VLLM_IMAGE_ID_TAG=sha256:be3a9aea234be64ffc2816ac561c597e0f0b1f44a61a7f4912780e4d77450086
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
TOS="/media/tears_of_steel_720p.mov --cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt"
TOS_PLAIN=/media/tears_of_steel_720p.mov
ED=/heldout/ED/ED_1024.avi
SINTEL=/heldout/Sintel-demo/Sintel.2010.1080p.mkv
SINTEL_SRT=/heldout/Sintel/sintel_en.srt
SPRING=/media/spring_commons.webm
U0=http://127.0.0.1:8000/v1; U1=http://127.0.0.1:8001/v1
H="python3 $CODE/scripts/tag_helpers.py"

# ---------------------------------------------------------------------------------------------- helpers
# the ~ comes from a variable: bash 5 would tilde-expand a literal ~ in the replacement back into $HOME
san(){ local s="$1" t='~'; s="${s//"$CODE"/<checkout>}"; [ -n "$HOME" ] && [ "$HOME" != / ] && s="${s//"$HOME"/$t}"; printf '%s' "$s"; }
qargv(){ local out="" a; for a in "$@"; do out="$out$(printf '%q' "$a") "; done; printf '%s' "${out% }"; }
utc(){ date -u +%FT%TZ; }
now(){ python3 -c 'import time; print(f"{time.time():.3f}")'; }
say(){ if [ "$DRY" = 1 ]; then echo "# $(san "$*")"; else echo "$(san "$*")" | tee -a "$ROUND_DIR/summary.txt"; fi; }
die(){ echo "tag-runs: $(san "$*")" >&2; [ "$DRY" = 1 ] || echo "STOPPED: $(san "$*")" >> "$ROUND_DIR/summary.txt" 2>/dev/null; exit 1; }
x(){ if [ "$DRY" = 1 ]; then echo "+ $(san "$(qargv "$@")")"; else "$@"; fi; }   # run (or print) one command
D(){ x $DOCKER "$@"; }
xq(){ if [ "$DRY" = 1 ]; then echo "+ $(san "$(qargv "$@")")"; else "$@" >/dev/null 2>&1; fi; }        # quiet
xo(){ local f="$1"; shift; if [ "$DRY" = 1 ]; then echo "+ $(san "$(qargv "$@")") > $(san "$f")"; else "$@" > "$f" 2>&1; fi; }
xbg(){ if [ "$DRY" = 1 ]; then echo "+ $(san "$(qargv "$@")") &"; else "$@" >/dev/null 2>&1 < /dev/null & fi; }   # background
nap(){ [ "$DRY" = 1 ] || sleep "$1"; }
running(){ [ "$DRY" = 1 ] && return 0; [ "$($DOCKER inspect -f '{{.State.Running}}' "$1" 2>/dev/null)" = true ]; }
mark(){ [ "$DRY" = 1 ] && return 0; printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "${4:-}" "${5:-}" >> "$ROUND_DIR/phases.tsv"; }

# ---------------------------------------------------------------------------------------------- void
if [ -n "$VOID_N" ]; then     # an operator error: append a void line; the row then repeats that attempt
  ROUND_DIR=${ROUND_DIR:-$RUNS_DIR/$TAG}
  [ -f "$ROUND_DIR/attempts.tsv" ] || { echo "tag-runs: no attempts log in $(san "$ROUND_DIR")" >&2; exit 1; }
  $H void "$ROUND_DIR" "$VOID_N" "$(san "$VOID_REASON")"; exit $?
fi

# ---------------------------------------------------------------------------------------------- preflight
if [ "$DRY" = 1 ]; then
  COMMIT="<git rev-parse HEAD>"; TAG_FOUND="<git describe --exact-match --tags HEAD>"
  APP_IMAGE_ID="<$APP_IMAGE id>"; VLLM_IMAGE_ID="<$VLLM_IMAGE id>"
  CARD0=(--device=/dev/dri/cardN --device=/dev/dri/renderDN)
  ROUND_DIR=${ROUND_DIR:-$RUNS_DIR/$TAG}
  echo "# dry run: nothing is started, no file is written, no held-out file is read"
  echo "+ git -C <checkout> status --porcelain   # must be empty"
  echo "+ git -C <checkout> rev-parse HEAD; git -C <checkout> describe --exact-match --tags HEAD   # must be $TAG"
  echo "+ $DOCKER image inspect -f {{.Id}} $APP_IMAGE   # must be $EXPECT_APP_IMAGE_ID_TAG"
  echo "+ $DOCKER image inspect -f {{.Id}} $VLLM_IMAGE   # must be $EXPECT_VLLM_IMAGE_ID_TAG"
  echo "+ (card 0's device nodes: the first pci-*-render link in /dev/dri/by-path and its -card link; xpu-smi's device 0 must have the same PCI address)"
else
  [ -z "$(git -C "$CODE" status --porcelain)" ] || die "the checkout is not clean (git status --porcelain)"
  COMMIT=$(git -C "$CODE" rev-parse HEAD)
  TAG_FOUND=$(git -C "$CODE" describe --exact-match --tags HEAD 2>/dev/null || true)
  if [ "$TAG_FOUND" = "$TAG" ] && [ "$(git -C "$CODE" rev-parse "$TAG^{commit}")" = "$COMMIT" ]; then
    REHEARSAL=0
  elif [ "$REHEARSAL" = 1 ]; then
    echo "tag-runs: rehearsal on $COMMIT (not the tag $TAG): rows 5 and 6 are refused" >&2
  else
    die "HEAD ($COMMIT) is not the tag $TAG; set REHEARSAL=1 for a labelled rehearsal"
  fi
  if [ "$REHEARSAL" = 1 ]; then
    EXPECT_APP_IMAGE_ID=${EXPECT_APP_IMAGE_ID:-$EXPECT_APP_IMAGE_ID_TAG}; EXPECT_VLLM_IMAGE_ID=${EXPECT_VLLM_IMAGE_ID:-$EXPECT_VLLM_IMAGE_ID_TAG}
    ROUND_DIR=${ROUND_DIR:-$RUNS_DIR/rehearsal-${COMMIT:0:7}}
  else
    EXPECT_APP_IMAGE_ID=$EXPECT_APP_IMAGE_ID_TAG; EXPECT_VLLM_IMAGE_ID=$EXPECT_VLLM_IMAGE_ID_TAG
    # fixed on the tag, whatever the environment says (heldout-protocol 4; protocol 3.1 and 3.3)
    IDLE_SECONDS=600                  # rows 1 and 7: 10 minutes
    MAX_INFRA_RETRIES=3               # the retry cap
    KEEP_GPU_CACHE=1                  # the GPU compiler cache is kept on the host
    ROUND_DIR=$RUNS_DIR/$TAG          # one round folder, so one attempts log
    other=$(grep -l -E "^[0-9]+	(row5-ed|row5-baseline|row6)	" "$RUNS_DIR"/*/attempts.tsv 2>/dev/null | grep -v -x -F "$ROUND_DIR/attempts.tsv" || true)
    [ -z "$other" ] || die "another attempts log already holds an Elephants Dream or Sintel attempt: $other"
  fi
  APP_IMAGE_ID=$($DOCKER image inspect -f '{{.Id}}' "$APP_IMAGE" 2>/dev/null) || die "no image $APP_IMAGE"
  VLLM_IMAGE_ID=$($DOCKER image inspect -f '{{.Id}}' "$VLLM_IMAGE" 2>/dev/null) || die "no image $VLLM_IMAGE"
  [ "$APP_IMAGE_ID" = "$EXPECT_APP_IMAGE_ID" ] || die "$APP_IMAGE is $APP_IMAGE_ID, not $EXPECT_APP_IMAGE_ID"
  [ "$VLLM_IMAGE_ID" = "$EXPECT_VLLM_IMAGE_ID" ] || die "$VLLM_IMAGE is $VLLM_IMAGE_ID, not $EXPECT_VLLM_IMAGE_ID"
  # protocol 3.6: card 0's two device nodes, given to every Station container instead of --privileged
  C0R=$(ls -1 /dev/dri/by-path/ 2>/dev/null | grep -E '^pci-[0-9a-f:.]+-render$' | sort | head -1)
  [ -n "$C0R" ] || die "no render node in /dev/dri/by-path"
  C0_PCI=${C0R#pci-}; C0_PCI=${C0_PCI%-render}
  C0_RENDER=$(readlink -f "/dev/dri/by-path/$C0R"); C0_CARD=$(readlink -f "/dev/dri/by-path/pci-$C0_PCI-card")
  [ -c "$C0_RENDER" ] && [ -c "$C0_CARD" ] || die "card 0's device nodes were not found ($C0R)"
  XPU0_PCI=$($XPU_SMI discovery -d 0 -j 2>/dev/null | python3 -c 'import json,sys; print(json.load(sys.stdin).get("pci_bdf_address",""))' 2>/dev/null)
  [ "$XPU0_PCI" = "$C0_PCI" ] || die "xpu-smi's device 0 is at ${XPU0_PCI:-?}, not at $C0_PCI (card 0 of ZE_ENABLE_PCI_ID_DEVICE_ORDER)"
  CARD0=(--device="$C0_CARD" --device="$C0_RENDER")
  CKPT_FOUND=$(head -1 "$MODELS_DIR/$MODEL"/.cache/huggingface/download/model.safetensors.metadata 2>/dev/null || true)
  [ -z "$CKPT_FOUND" ] || [ "$CKPT_FOUND" = "$CKPT_REVISION" ] || die "checkpoint revision $CKPT_FOUND, not $CKPT_REVISION"
  case "$ROUND_DIR" in "$CODE"|"$CODE"/*) die "ROUND_DIR must be outside the checkout";; esac
  mkdir -p "$ROUND_DIR/runs" "$ROUND_DIR/heldout"
  # one invocation at a time, and no job or queue container left over from an earlier one
  command -v flock >/dev/null 2>&1 || die "flock (util-linux) is needed"
  exec 9>"$ROUND_DIR/.lock"; flock -n 9 || die "another tag-runs.sh holds $ROUND_DIR"
  [ -z "$($DOCKER ps -q --filter name=gc-job- --filter name=gc-queue- 2>/dev/null)" ] || die "a job or queue container from an earlier invocation is still running"
  [ -z "$($DOCKER ps -aq --filter name=gc-demo- 2>/dev/null)" ] || die "a demo container exists (scripts/demo.sh stop removes it)"
  for w in "$RUNS_DIR"/demo/.watchdog-*.pid; do [ -f "$w" ] && kill -0 "$(cat "$w")" 2>/dev/null && die "a demo watchdog is running (scripts/demo.sh stop ends it)"; done
  [ "$KEEP_GPU_CACHE" = 1 ] && mkdir -p "$GPU_CACHE_DIR"
  touch "$ROUND_DIR/attempts.tsv" "$ROUND_DIR/phases.tsv"
  [ -s "$ROUND_DIR/attempts.tsv" ] || printf '# attempt\trow\tslot\tevent\tutc\tstart: argv | end: exit\tstart: env | end: wall_s\tclass\treason\n' >> "$ROUND_DIR/attempts.tsv"
  $H record "$ROUND_DIR/tag-round-$(date -u +%Y%m%dT%H%M%SZ).json" "commit=$COMMIT" "tag=$TAG_FOUND" "rehearsal=$REHEARSAL" \
    "app_image=$APP_IMAGE" "app_image_id=$APP_IMAGE_ID" "vllm_image=$VLLM_IMAGE" "vllm_image_id=$VLLM_IMAGE_ID" \
    "checkpoint=$CKPT_REPO@$CKPT_REVISION" "checkpoint_found=${CKPT_FOUND:-not recorded in the model folder}" \
    "keep_gpu_cache=$KEEP_GPU_CACHE" "gpu_cache_dir=$(san "$GPU_CACHE_DIR")" "gpu_cache_size=$(du -sh "$GPU_CACHE_DIR" 2>/dev/null | cut -f1)" \
    "runs_dir=$(san "$RUNS_DIR")" "round_dir=$(san "$ROUND_DIR")" "max_infra_retries=$MAX_INFRA_RETRIES" "idle_seconds=$IDLE_SECONDS" \
    "offline_at=$OFFLINE_AT" "hours=$HOURS" "station_concurrency=$STATION_CONC" "queue_concurrency=$QUEUE_CONC" \
    "cpu_sets=server0 $SRV0_CPUS/$SRV0_MEMS ccl $SRV0_CCL; server1 $SRV1_CPUS/$SRV1_MEMS ccl $SRV1_CCL; job0 $JOB0_CPUS/$JOB0_MEMS; job1 $JOB1_CPUS/$JOB1_MEMS" \
    "station_devices=$C0_CARD $C0_RENDER (PCI $C0_PCI, NUMA node $(cat /sys/bus/pci/devices/$C0_PCI/numa_node 2>/dev/null)); Station containers run without --privileged" \
    "rows=${ROWS[*]}" "started_utc=$(utc)"
  say "== tag runs, rows ${ROWS[*]}: commit $COMMIT, tag ${TAG_FOUND:-none}, rehearsal $REHEARSAL, $APP_IMAGE $APP_IMAGE_ID, $VLLM_IMAGE $VLLM_IMAGE_ID, $(utc)"
  # card power and memory, and RAPL, for the whole invocation (appended across invocations)
  $XPU_SMI dump --device 0 --metrics 1,18 --interval 1 --date >> "$ROUND_DIR/card0.csv" 2>/dev/null & L0=$!
  $XPU_SMI dump --device 1 --metrics 1,18 --interval 1 --date >> "$ROUND_DIR/card1.csv" 2>/dev/null & L1=$!
  R=/sys/class/powercap
  rm -f "$ROUND_DIR/.stop-loggers"            # before the RAPL logger starts, or it could stop at once
  ( printf '#max,%s,%s,%s,%s\n' $($SUDO cat $R/intel-rapl:0/max_energy_range_uj $R/intel-rapl:1/max_energy_range_uj $R/intel-rapl:0:0/max_energy_range_uj $R/intel-rapl:1:0/max_energy_range_uj)
    while [ ! -f "$ROUND_DIR/.stop-loggers" ]; do
      printf '%s,%s,%s,%s,%s\n' "$(date +%s.%N)" $($SUDO cat $R/intel-rapl:0/energy_uj $R/intel-rapl:1/energy_uj $R/intel-rapl:0:0/energy_uj $R/intel-rapl:1:0/energy_uj)
      sleep 2
    done ) >> "$ROUND_DIR/rapl.csv" 2>/dev/null &
  finish(){
    for w in "$ROUND_DIR"/.watchdog-*.pid; do [ -f "$w" ] && kill "$(cat "$w")" 2>/dev/null; rm -f "$w"; done
    kill "$L0" "$L1" 2>/dev/null; touch "$ROUND_DIR/.stop-loggers"; sleep 3
    python3 "$CODE/scripts/energy.py" "$ROUND_DIR" > "$ROUND_DIR/energy.txt" 2>&1
    say "energy: $(tail -n +1 "$ROUND_DIR/energy.txt" | tr '\n' '|')"
    say "== end $(utc)"
  }
  trap finish EXIT
fi

ENVS=(-e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 -e HF_HOME=/models/.hf -e "GAPCASTER_OV_WHISPER=/models/$WHISPER_DIR"
      -e "GAPCASTER_COMMIT=$COMMIT" -e "GAPCASTER_IMAGE=$APP_IMAGE $APP_IMAGE_ID" -e "GAPCASTER_CHECKPOINT=$CKPT_REPO@$CKPT_REVISION")
DATA_MOUNTS=(-v "$MEDIA_DIR:/media:ro" -v "$MODELS_DIR:/models" -v "$ROUND_DIR:/round" -v "$CODE:/app:ro")
[ "$KEEP_GPU_CACHE" = 1 ] && DATA_MOUNTS+=(-v "$GPU_CACHE_DIR:/root/.cache/neo_compiler_cache")
ALL_CARDS=(--privileged --device=/dev/dri -v /dev/dri/by-path:/dev/dri/by-path)     # containers that use both cards
MOUNTS=("${ALL_CARDS[@]}" "${DATA_MOUNTS[@]}")
# Station job containers: card 0's nodes only. numactl --membind needs CAP_SYS_NICE: without --privileged, Docker's
# default seccomp profile refuses set_mempolicy and get_mempolicy unless that one capability is added.
ST_MOUNTS=("${CARD0[@]}" --cap-add SYS_NICE "${DATA_MOUNTS[@]}")
HELDOUT_MOUNT=(-v "$HELDOUT_DIR:/heldout:ro")

# ---------------------------------------------------------------------------------------------- model servers
SERVE='sleep 5; source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; exec vllm serve "/models/$MODEL" --served-model-name qwen --tensor-parallel-size "$TP" --gpu-memory-utilization "$UTIL" --max-model-len 8192 --block-size 64 --enforce-eager --host "$HOST" --port "$PORT" --no-enable-prefix-caching --trust-remote-code --limit-mm-per-prompt "$LIMIT_JSON"'
launch(){ # $1 name, $2 mask, $3 port, $4 cpus ("" = unpinned), $5 mems, $6 ccl affinity, $7 network (host|NAME), $8 tp
  local net=(--net=host) host=127.0.0.1 pin=()
  [ "$7" != host ] && { net=(--network "$7"); host=0.0.0.0; }
  [ -n "$4" ] && pin=(--cpuset-cpus "$4" --cpuset-mems "$5" -e CCL_WORKER_COUNT=1 -e "CCL_WORKER_AFFINITY=$6")
  local dev=("${ALL_CARDS[@]}"); [ "$2" = 0 ] && dev=("${CARD0[@]}")      # card 0's server: card 0's nodes only
  [ "$DRY" = 1 ] || $DOCKER rm -f "$1" >/dev/null 2>&1
  if [ "$DRY" = 0 ] && [ "$7" = host ] && (exec 3<>"/dev/tcp/127.0.0.1/$3") 2>/dev/null; then   # a TCP connect, not /health
    say "port $3 is already in use by a process this script did not start"; return 1; fi
  xq $DOCKER run -d --name "$1" "${net[@]}" "${dev[@]}" --ipc=host \
    --shm-size=20g ${pin[@]+"${pin[@]}"} -v "$MODELS_DIR:/models" -e "ZE_AFFINITY_MASK=$2" -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 \
    -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e VLLM_ALLOW_LONG_MAX_MODEL_LEN=1 \
    -e VLLM_HOST_IP=127.0.0.1 \
    -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e "LIMIT_JSON=$CAP" -e "UTIL=$UTIL" -e "PORT=$3" -e "HOST=$host" -e "MODEL=$MODEL" \
    -e "TP=$8" --entrypoint bash "$VLLM_IMAGE" -c "$SERVE"
}
health(){ # $1 name, $2 port
  [ "$DRY" = 1 ] && { echo "+ (wait until $1 answers /health on port $2)"; return 0; }
  local t0; t0=$(date +%s)
  until $DOCKER exec "$1" python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$2/health', timeout=3)" >/dev/null 2>&1; do
    running "$1" || { say "$1 died while starting"; return 1; }
    [ $(( $(date +%s) - t0 )) -gt 1200 ] && { say "$1 not healthy after 1200 s"; return 1; }
    sleep 3
  done
  say "$1 healthy after $(( $(date +%s) - t0 )) s"
}
watchdog(){ # $1 name, $2 port
  if [ "$DRY" = 1 ]; then echo "+ DOCKER=$DOCKER CONTAINER=$1 URL=http://127.0.0.1:$2/v1 INTERVAL=10 setsid bash <checkout>/scripts/vllm-watchdog.sh &"; return; fi
  local pf="$ROUND_DIR/.watchdog-$1.pid"
  [ -f "$pf" ] && kill -0 "$(cat "$pf")" 2>/dev/null && return 0
  DOCKER="$DOCKER" CONTAINER="$1" URL="http://127.0.0.1:$2/v1" INTERVAL=10 setsid bash "$CODE/scripts/vllm-watchdog.sh" >> "$ROUND_DIR/watchdog-$1.log" 2>&1 < /dev/null &
  echo $! > "$pf"
}
unwatch(){ local pf="$ROUND_DIR/.watchdog-$1.pid"; [ -f "$pf" ] && { kill "$(cat "$pf")" 2>/dev/null; rm -f "$pf"; }; return 0; }
stop_server(){ # $1 name: keep its log, then remove it
  [ "$DRY" = 1 ] && { echo "+ $DOCKER logs $1 > <round>/vllm-$1-<utc>.log; $DOCKER rm -f $1"; return; }
  running "$1" || $DOCKER inspect "$1" >/dev/null 2>&1 || return 0
  unwatch "$1"
  $DOCKER logs "$1" > "$ROUND_DIR/vllm-$1-$(date -u +%Y%m%dT%H%M%SZ).log" 2>&1; $DOCKER rm -f "$1" >/dev/null 2>&1
}
server_up(){ # $1 name, $2 card mask, $3 port, $4 cpus, $5 mems, $6 ccl, $7 tp
  if [ "$DRY" = 0 ] && running "$1"; then
    if [ "$2" = 0 ] && [ "$($DOCKER inspect -f '{{.HostConfig.Privileged}} {{range .HostConfig.Devices}}{{.PathOnHost}} {{end}}' "$1" 2>/dev/null)" != "false ${CARD0[0]#--device=} ${CARD0[1]#--device=} " ]; then
      say "$1 is running without card 0's device setup; starting it again"; stop_server "$1"
    else health "$1" "$3" && watchdog "$1" "$3"; return; fi
  fi
  launch "$1" "$2" "$3" "$4" "$5" "$6" host "$7" && health "$1" "$3" && watchdog "$1" "$3"
}
STATE=""
servers(){ # station | two | tp2 | none: bring the model servers to that state
  [ "$STATE" = "$1" ] && [ "$DRY" = 1 ] && return 0
  case "$1" in
    none) stop_server gc-vllm-0; stop_server gc-vllm-1; stop_server gc-vllm-tp2 ;;
    station) stop_server gc-vllm-1; stop_server gc-vllm-tp2; server_up gc-vllm-0 0 8000 "$SRV0_CPUS" "$SRV0_MEMS" "$SRV0_CCL" 1 || die "card 0's server did not start" ;;
    two) stop_server gc-vllm-tp2; server_up gc-vllm-0 0 8000 "$SRV0_CPUS" "$SRV0_MEMS" "$SRV0_CCL" 1 || die "card 0's server did not start"
         server_up gc-vllm-1 1 8001 "$SRV1_CPUS" "$SRV1_MEMS" "$SRV1_CCL" 1 || die "card 1's server did not start" ;;
    tp2) stop_server gc-vllm-0; stop_server gc-vllm-1; server_up gc-vllm-tp2 0,1 8000 "" "" "" 2 || die "the TP=2 server did not start" ;;
  esac
  STATE=$1
  case "$1" in station) ACTIVE="gc-vllm-0:8000";; two) ACTIVE="gc-vllm-0:8000 gc-vllm-1:8001";; tp2) ACTIVE="gc-vllm-tp2:8000";; *) ACTIVE="";; esac
}
prefix_counters(){ # $1 out file prefix, then container:port...
  local p="$1" s; shift
  for s in "$@"; do
    [ "$DRY" = 1 ] && { echo "+ $DOCKER exec ${s%%:*} python3 -c '<read http://127.0.0.1:${s##*:}/metrics>' > <run>/$(basename "$p")-${s%%:*}.txt"; continue; }
    $DOCKER exec "${s%%:*}" python3 -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:${s##*:}/metrics', timeout=10).read().decode())" > "$p-${s%%:*}.metrics" 2>&1
    $H prefix "$p-${s%%:*}.metrics" > "$p-${s%%:*}.json"
  done
}

# ---------------------------------------------------------------------------------------------- one attempt
# run_attempt KEY STATION(1|0) IDLE_PHASE CONTENT(script|queue) -- argv...   (OUT is set by new_attempt first)
new_attempt(){ # $1 key: sets N, NAME, OUT (host) and OUTC (container)
  if [ "$DRY" = 1 ]; then N="<n>"; else N=$($H next-attempt "$ROUND_DIR"); fi
  NAME="$1-a$N"; OUT="$ROUND_DIR/runs/$NAME"; OUTC="/round/runs/$NAME"
  if [ "$DRY" = 0 ]; then [ -e "$OUT" ] && die "$OUT exists: attempts are never overwritten"; mkdir -p "$OUT"; fi
}
LAST_CLASS=""; LAST_T0=""; LAST_T1=""; SKIP_NEW=0; SKIP_DC=0
device_check(){ # $1 attempt folder: protocol 3.6 checks in a container with the job's ZE_* variables
  xo "$1/tag-device-check.json" $DOCKER run --rm --network none "${CARD0[@]}" \
    -v "$CODE:/app:ro" -e ZE_AFFINITY_MASK=0 -e ZE_ENABLE_PCI_ID_DEVICE_ORDER=1 -e PYTHONPATH=/app --entrypoint bash "$APP_IMAGE" \
    -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; python3 /app/scripts/tag_helpers.py device-check"
}
run_attempt(){
  local key="$1" station="$2" idle="$3" content="$4"; shift 5
  local slot; if [ "$DRY" = 1 ]; then slot="<next>"; else slot=$(( $($H counted "$ROUND_DIR" "$key") + 1 )); fi
  local envs; envs=$(printf '%s ' "$@" | grep -o -E -- '-e [A-Z_]+=[^ ]*' | tr '\n' ' ' || true)
  [ "$station" = 1 ] && [ "$SKIP_DC" != 1 ] && device_check "$OUT"
  # shellcheck disable=SC2086
  prefix_counters "$OUT/tag-prefix-before" $ACTIVE
  if [ "$DRY" = 1 ]; then
    echo "attempts.tsv <- $N	$key	$slot	start	<utc>	$(san "$(qargv "$@")")"
    echo "+ $(san "$(qargv "$@")")"
    LAST_CLASS=counted; return 0
  fi
  printf '%s\t%s\t%s\tstart\t%s\t%s\t%s\n' "$N" "$key" "$slot" "$(utc)" "$(san "$(qargv "$@")")" "$(san "$envs")" >> "$ROUND_DIR/attempts.tsv"
  local t0 t1 ec srv=1 s cls why
  t0=$(now); "$@" > "$OUT/tag-docker.log" 2>&1; ec=$?; t1=$(now)
  for s in $ACTIVE; do running "${s%%:*}" || srv=0; done
  [ -f "$OUT/tag-exit" ] && ec=$(cat "$OUT/tag-exit")
  IFS=$'\t' read -r cls why <<< "$($H classify "$ec" "$OUT/gapcaster.log" "$srv")"
  printf '%s\t%s\t%s\tend\t%s\t%s\t%s\t%s\t%s\n' "$N" "$key" "$slot" "$(utc)" "$ec" \
    "$(python3 -c "print(round($t1-$t0,1))")" "$cls" "$why" >> "$ROUND_DIR/attempts.tsv"
  # shellcheck disable=SC2086
  prefix_counters "$OUT/tag-prefix-after" $ACTIVE
  for s in $ACTIVE; do      # protocol 3.6: how each model server of this run was set up, observed after the run
    { $DOCKER inspect -f 'privileged={{.HostConfig.Privileged}} devices={{range .HostConfig.Devices}}{{.PathOnHost}} {{end}}cap_add={{.HostConfig.CapAdd}} image={{.Image}} created={{.Created}}' "${s%%:*}"
      echo "dri_nodes=$($DOCKER exec "${s%%:*}" ls /dev/dri 2>&1 | grep -E '^(card|renderD)' | tr '\n' ' ')"; } > "$OUT/tag-server-${s%%:*}.txt" 2>&1
  done
  $H peaks "$ROUND_DIR" "$t0" "$t1" > "$OUT/tag-memory.json"
  local cs=""
  if [ "$content" = script ] && [ -f "$OUT/script.json" ]; then
    cs=$(python3 -c "import json; print(json.load(open('$OUT/script.json'))['metrics'].get('clip_seconds') or '')" 2>/dev/null)
  elif [ "$content" = film-en ] && [ -f "$OUT/films/tos/en/script.json" ]; then    # Bilingual: the film once
    cs=$(python3 -c "import json; print(json.load(open('$OUT/films/tos/en/script.json'))['metrics'].get('clip_seconds') or '')" 2>/dev/null)
  elif [ "$content" = queue ]; then
    cs=$(python3 -c "import json,glob; print(sum(json.load(open(p)).get('content_seconds') or 0 for p in glob.glob('$OUT/q/queue_summary.json')) or '')" 2>/dev/null)
  fi
  local p0="$t0" p1="$t1"     # a phase is the process from start to exit (protocol 3.8), when the job logged it
  [ -s "$OUT/tag-process-start" ] && p0=$(cat "$OUT/tag-process-start")
  [ -s "$OUT/tag-process-end" ] && p1=$(cat "$OUT/tag-process-end")
  mark "$NAME" start "$p0"; mark "$NAME" end "$p1" "$cs" "$idle"
  LAST_T0=$t0; LAST_T1=$p1
  $H record "$OUT/tag-run.json" "attempt=$N" "row=$key" "slot=$slot" "class=$cls" "reason=$why" "exit=$ec" \
    "start_epoch=$t0" "end_epoch=$t1" "argv=$(san "$(qargv "$@")")" "commit=$COMMIT" "tag=$TAG_FOUND" \
    "app_image_id=$APP_IMAGE_ID" "vllm_image_id=$VLLM_IMAGE_ID" "checkpoint=$CKPT_REPO@$CKPT_REVISION" \
    "keep_gpu_cache=$KEEP_GPU_CACHE" "process_start@=$OUT/tag-process-start" "process_end@=$OUT/tag-process-end" \
    "device_check@=$OUT/tag-device-check.json" "memory@=$OUT/tag-memory.json" ${EXTRA_RECORD[@]+"${EXTRA_RECORD[@]}"}
  say "$NAME ($key run $slot): exit $ec, $cls ($why), wall $(python3 -c "print(round($t1-$t0,1))") s"
  LAST_CLASS=$cls
}
# counted ROWKEY PLANNED BUILDER: attempt until the row has PLANNED counted runs (never more)
counted_runs(){
  local key="$1" planned="$2" builder="$3" have i=0 tries=0
  while :; do
    tries=$((tries + 1))
    [ "$DRY" = 1 ] || [ "$tries" -le $(( planned * (MAX_INFRA_RETRIES + 1) )) ] || die "$key: too many attempts without a counted run"
    if [ "$DRY" = 1 ]; then i=$((i + 1)); [ "$i" -gt "$planned" ] && return 0; have=$((i - 1))
    else
      have=$($H counted "$ROUND_DIR" "$key")
      [ "$have" -ge "$planned" ] && { say "$key: $have of $planned counted runs, nothing to do"; return 0; }
      [ "$($H infra-in-a-row "$ROUND_DIR" "$key")" -ge "$MAX_INFRA_RETRIES" ] && {
        say "$key: $MAX_INFRA_RETRIES infrastructure failures in a row; stopping this row with $have of $planned counted runs"; return 1; }
    fi
    "$builder" "$key" "$((have + 1))"
  done
}
EXTRA_RECORD=()
job(){ # $1 key, $2 station(1|0), $3 idle phase, $4 job cpus, $5 job mems, $6 card mask, $7 base urls, $8 concurrency,
       # $9 "heldout" or "", ${10} film + run flags. SKIP_NEW=1: the caller already made the attempt (row 0)
  [ "$SKIP_NEW" = 1 ] || new_attempt "$1"
  local m=(); [ "$9" = heldout ] && m=("${HELDOUT_MOUNT[@]}")
  local mounts=("${MOUNTS[@]}"); [ "$2" = 1 ] && mounts=("${ST_MOUNTS[@]}")   # a Station job: card 0's nodes only
  run_attempt "$1" "$2" "$3" script -- $DOCKER run --rm --name "gc-job-$NAME" --net=host --ipc=host \
    "${mounts[@]}" ${m[@]+"${m[@]}"} "${ENVS[@]}" -e "ZE_AFFINITY_MASK=$6" -e HF_ENDPOINT=http://127.0.0.1:9 \
    --entrypoint bash "$APP_IMAGE" -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; date +%s.%N > $OUTC/tag-process-start; numactl --physcpubind=$4 --membind=$5 python3 -m gapcaster.cli run ${10} --out $OUTC --base-url $7 --concurrency $8 $FLAGS > $OUTC/gapcaster.log 2>&1; ec=\$?; date +%s.%N > $OUTC/tag-process-end; echo \$ec > $OUTC/tag-exit; exit \$ec"
}
station_job(){ job "$1" 1 row1-idle "$JOB0_CPUS" "$JOB0_MEMS" 0 "$U0" "$STATION_CONC" "$2" "$3"; }
idle(){ # $1 phase, $2 servers state
  servers "$2"
  if [ "$DRY" = 1 ]; then echo "+ (both loggers running) sleep $IDLE_SECONDS   # phase $1"; return; fi
  local t0 t1; t0=$(now); sleep "$IDLE_SECONDS"; t1=$(now); mark "$1" start "$t0"; mark "$1" end "$t1"
  say "$1: $IDLE_SECONDS s idle with servers: $2"
}

# ---------------------------------------------------------------------------------------------- held-out inputs
heldout_ready(){ # $1 film id (elephants-dream | sintel), $2 container path of its input
  [ "$REHEARSAL" = 1 ] && die "rows 5 and 6 run only on the tag $TAG (this is a rehearsal)"
  local rec="$ROUND_DIR/heldout/$1-first-read.json"
  if [ "$DRY" = 1 ]; then
    echo "+ python3 <checkout>/scripts/tag_helpers.py sha256 <checkout>/heldout/MANIFEST.json \$HELDOUT_DIR $1   # must match"
    echo "+ $DOCKER run --rm --network none -v \$HELDOUT_DIR:/heldout:ro --entrypoint ffprobe $APP_IMAGE -v error -show_format -show_streams -of json $2 > <round>/heldout/$1-probe.json   # the first read"
    echo "+ python3 <checkout>/scripts/tag_helpers.py first-read <checkout>/heldout/MANIFEST.json $1 <probe> <round>/heldout/$1-first-read.json"
    return 0
  fi
  [ -f "$rec" ] && return 0           # the first read is made once and never overwritten
  $H sha256 "$CODE/heldout/MANIFEST.json" "$HELDOUT_DIR" "$1" > "$ROUND_DIR/heldout/$1-sha256.json" \
    || die "$1: the input does not match heldout/MANIFEST.json"
  $DOCKER run --rm --network none -v "$HELDOUT_DIR:/heldout:ro" --entrypoint ffprobe "$APP_IMAGE" -v error -show_format \
    -show_streams -of json "$2" > "$ROUND_DIR/heldout/$1-probe.json" 2> "$ROUND_DIR/heldout/$1-probe.err" || die "$1: ffprobe failed"
  $H first-read "$CODE/heldout/MANIFEST.json" "$1" "$ROUND_DIR/heldout/$1-probe.json" "$rec" | while read -r l; do say "first read: $l"; done
}

# ---------------------------------------------------------------------------------------------- the rows
b_row0(){ # cold server, then one full film without --inject; timed from the server's start to the job's exit
  servers none; STATE=""
  new_attempt "$1"
  device_check "$OUT"        # before the clock starts: harness overhead, not part of the end-to-end time
  local cache; cache=$( [ "$DRY" = 1 ] && echo "<du -sh GPU_CACHE_DIR>" || du -sh "$GPU_CACHE_DIR" 2>/dev/null | cut -f1 )
  local ts; ts=$( [ "$DRY" = 1 ] && echo "<server start>" || now )
  servers station
  EXTRA_RECORD=("server_start_epoch=$ts" "convention=end to end: from the model server's start to the job's exit" "gpu_cache_size_before=$cache")
  SKIP_NEW=1; SKIP_DC=1
  station_job "$1" "" "$TOS"
  SKIP_NEW=0; SKIP_DC=0; EXTRA_RECORD=()
  [ "$DRY" = 1 ] || $H record "$OUT/tag-end-to-end.json" "server_start_epoch=$ts" "job_exit_epoch=$LAST_T1" \
    "end_to_end_seconds=$(python3 -c "print(round($LAST_T1 - $ts, 1))")" "gpu_cache_size_before=$cache" \
    "includes=the server's start, its health check, one /metrics read before the job, and the job from start to exit"
  [ "$DRY" = 1 ] || say "row0: end to end $(python3 -c "print(round($LAST_T1 - $ts, 1))") s, from the model server's start to the job's exit (GPU compiler cache before: $cache)"
}
row0(){ say "== row 0: Station end to end"; counted_runs row0 1 b_row0; }
row1(){ say "== row 1: Station idle"; idle row1-idle station; }
b_row2(){ station_job "$1" "" "$TOS --start 0 --end 140 --inject 20"; }
row2(){ say "== row 2: the excerpt x3"; servers station; counted_runs row2 3 b_row2; }
b_row3(){ station_job "$1" "" "$TOS --inject 40"; }
row3(){ say "== row 3: the full film x5 (headline)"; servers station; counted_runs row3 5 b_row3; }
b_row4a(){ station_job "$1" "" "$TOS --start 0 --end 140 --fit off --inject 20"; }
b_row4b(){ station_job "$1" "" "$TOS --fit off --inject 40"; }
row4(){ say "== row 4: model-only baseline"; servers station; counted_runs row4-excerpt 1 b_row4a; counted_runs row4-full 1 b_row4b; }
b_row5(){ station_job "$1" heldout "$ED --inject 40"; }
b_row5b(){ station_job "$1" heldout "$ED --fit off --inject 40"; }
row5(){ say "== row 5: Elephants Dream x3, then its baseline"; heldout_ready elephants-dream "$ED"; servers station
        counted_runs row5-ed 3 b_row5 && counted_runs row5-baseline 1 b_row5b; }
b_row6(){ station_job "$1" heldout "$SINTEL --inject 40 --ref-srt $SINTEL_SRT"; }
row6(){ say "== row 6: Sintel x1"; heldout_ready sintel "$SINTEL"; servers station; counted_runs row6 1 b_row6; }
row7(){ say "== row 7: both servers idle"; idle row7-idle two; }
b_rush(){ job "$1" 0 row7-idle "$JOB0_CPUS" "$JOB0_MEMS" 0 "$U0,$U1" "$STATION_CONC" "" "$TOS $RUSH_EXTRA"; }
row8(){ say "== row 8: Rush"; servers two; RUSH_EXTRA="--inject 40"; counted_runs row8-inject 3 b_rush
        RUSH_EXTRA=""; counted_runs row8-noinject 3 b_rush; }
queue_attempt(){ # $1 key, $2 heldout|"", $3 enqueue commands (in the container, queue dir /round/runs/NAME/q),
                 # $4 content of the phase: queue (all films; default) or film-en (Bilingual: the film once)
  local m=(); [ "$2" = heldout ] && m=("${HELDOUT_MOUNT[@]}")
  run_attempt "$1" 0 row7-idle "${4:-queue}" -- $DOCKER run --rm --name "gc-queue-$NAME" --net=host --ipc=host \
    "${MOUNTS[@]}" ${m[@]+"${m[@]}"} "${ENVS[@]}" -e HF_ENDPOINT=http://127.0.0.1:9 --entrypoint bash "$APP_IMAGE" \
    -c "source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; $3 true || { echo enqueue failed > $OUTC/gapcaster.log; echo 3 > $OUTC/tag-exit; exit 3; }; date +%s.%N > $OUTC/tag-process-start; python3 -m gapcaster.cli queue $OUTC/q --station '0|$U0|$JOB0_CPUS|$JOB0_MEMS' --station '1|$U1|$JOB1_CPUS|$JOB1_MEMS' --concurrency $QUEUE_CONC --heartbeat 30 -- $QFLAGS > $OUTC/gapcaster.log 2>&1; ec=\$?; date +%s.%N > $OUTC/tag-process-end; echo \$ec > $OUTC/tag-exit; exit \$ec"
}
enq(){ # $1 video, $2 out name, $3.. extra flags: one enqueue command for the container
  local v="$1" o="$2"; shift 2
  printf 'python3 -m gapcaster.cli enqueue %s/q %s --out %s/films/%s %s >/dev/null && ' "$OUTC" "$v" "$OUTC" "$o" "${*:+-- $*}"
}
b_row9(){ new_attempt "$1"
  queue_attempt "$1" "" "python3 -m gapcaster.cli enqueue $OUTC/q $TOS_PLAIN --out $OUTC/films/tos --bilingual -- --cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt >/dev/null && " film-en; }
row9(){ say "== row 9: Bilingual x3"; servers two; counted_runs row9 3 b_row9; }
b_row10(){ new_attempt "$1"
  local e="" i; for i in 1 2 3 4; do e="$e$(enq "$TOS_PLAIN" "f$i" --cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt)"; done
  if [ "$2" = 3 ]; then   # protocol 3.7: a Station taken offline mid-queue (graceful docker stop; the watchdog restarts it)
    EXTRA_RECORD=("event=gc-vllm-1 stopped with docker stop $OFFLINE_AT s into the queue; its watchdog starts it again")
    if [ "$DRY" = 1 ]; then echo "+ (after $OFFLINE_AT s) $DOCKER stop gc-vllm-1   # the watchdog starts it again"
    else ( sleep "$OFFLINE_AT"; echo "$(utc) docker stop gc-vllm-1" >> "$OUT/tag-offline-event.txt"; $DOCKER stop gc-vllm-1 >/dev/null 2>&1
           sleep 90; running gc-vllm-1 || { echo "$(utc) not restarted by the watchdog; docker start" >> "$OUT/tag-offline-event.txt"; $DOCKER start gc-vllm-1 >/dev/null; } ) & fi
  fi
  queue_attempt "$1" "" "$e"; EXTRA_RECORD=()
  if [ "$DRY" != 1 ] && [ -f "$OUT/tag-offline-event.txt" ]; then
    say "row10 queue $2: $(tr '\n' ';' < "$OUT/tag-offline-event.txt") $(python3 -c "
import json, sys
s = json.load(open(sys.argv[1]))
print(f\"films done {s.get('films_done')}, failed {s.get('films_failed')}, wall {s.get('wall_seconds')} s\")" "$OUT/q/queue_summary.json" 2>/dev/null)"
  fi
  [ "$DRY" = 1 ] || servers two     # bring card 1's server back to healthy before the next queue
}
row10(){ say "== row 10: queue of 4 films x3"; servers two; counted_runs row10 3 b_row10; }
b_row11(){ job "$1" 0 "" "$JOB0_CPUS" "$JOB0_MEMS" 0 "$U0" "$STATION_CONC" "" "$TOS --inject 40"; }
row11(){ say "== row 11: TP=2 x3"; servers tp2; counted_runs row11 3 b_row11; }
row12(){ # offline check with packet capture (protocol 3.9), one full film
  say "== row 12: offline check with packet capture"; servers none; STATE=""
  local net=gc-offline sub br vp jp
  xq $DOCKER network rm "$net"; xq $DOCKER network create --internal "$net"
  if [ "$DRY" = 1 ]; then sub="<subnet>"; br="br-<id>"
  else sub=$($DOCKER network inspect -f '{{(index .IPAM.Config 0).Subnet}}' "$net"); br=br-$($DOCKER network inspect -f '{{.Id}}' "$net" | cut -c1-12); fi
  new_attempt row12
  xo "$OUT/tag-reach-probe.txt" $DOCKER run --rm --network "$net" -v "$CODE:/app:ro" --entrypoint python3 "$APP_IMAGE" /app/scripts/tag_helpers.py reach-probe
  [ "$DRY" = 1 ] || say "offline: probe before the capture: $(tr '\n' ';' < "$OUT/tag-reach-probe.txt")"
  xbg $SUDO setsid tcpdump -Z root -i "$br" -U -w "$OUT/tag-bridge.pcap"
  nap 2
  launch gc-vllm-off 0 8000 "$SRV0_CPUS" "$SRV0_MEMS" "$SRV0_CCL" "$net" 1
  if [ "$DRY" = 1 ]; then vp="<server pid>"; else vp=$($DOCKER inspect -f '{{.State.Pid}}' gc-vllm-off); fi
  xbg $SUDO setsid nsenter -t "$vp" -n tcpdump -Z root -i any -U -w "$OUT/tag-ns-vllm.pcap"
  health gc-vllm-off 8000 || { stop_server gc-vllm-off; xq $SUDO pkill -INT -f "tcpdump .* -w $OUT/tag-"; xq $DOCKER network rm "$net"; die "the offline server did not start"; }
  ACTIVE="gc-vllm-off:8000"
  # the job container waits 5 s, so the capture inside it is running first; it gets none of the offline flags
  local inner="sleep 5; source /opt/intel/oneapi/setvars.sh --force >/dev/null 2>&1; cd /app; date +%s.%N > $OUTC/tag-process-start; numactl --physcpubind=$JOB0_CPUS --membind=$JOB0_MEMS python3 -m gapcaster.cli run $TOS --out $OUTC --base-url http://gc-vllm-off:8000/v1 --concurrency $STATION_CONC $FLAGS > $OUTC/gapcaster.log 2>&1; ec=\$?; date +%s.%N > $OUTC/tag-process-end; echo \$ec > $OUTC/tag-exit; exit \$ec"
  local start; start=$(qargv $DOCKER run -d --name gc-job-off --network "$net" --ipc=host \
    "${ST_MOUNTS[@]}" "${ENVS[@]}" -e ZE_AFFINITY_MASK=0 --entrypoint bash "$APP_IMAGE" -c "$inner")
  # the job waits 5 s before it works, so the capture inside its namespace is already running; it gets no offline flag
  run_attempt row12 1 "" script -- bash -c "$start >/dev/null; jp=\$($DOCKER inspect -f '{{.State.Pid}}' gc-job-off); $SUDO setsid nsenter -t \$jp -n tcpdump -Z root -i any -U -w $OUT/tag-ns-job.pcap >/dev/null 2>&1 < /dev/null & $DOCKER wait gc-job-off; $DOCKER rm -f gc-job-off >/dev/null 2>&1"
  nap 3; xq $SUDO pkill -INT -f "tcpdump .* -w $OUT/tag-"; nap 3
  stop_server gc-vllm-off; xq $DOCKER network rm "$net"
  if [ "$DRY" = 1 ]; then echo "+ python3 <checkout>/scripts/pcap_check.py <subnet> <run>/tag-bridge.pcap <run>/tag-ns-vllm.pcap <run>/tag-ns-job.pcap > <run>/tag-offline-capture.json"
  else $SUDO python3 "$CODE/scripts/pcap_check.py" "$sub" "$OUT/tag-bridge.pcap" "$OUT/tag-ns-vllm.pcap" "$OUT/tag-ns-job.pcap" > "$OUT/tag-offline-capture.json"
       say "offline capture: exit $? (non-zero means a capture could not be trusted); $(tr -d '\n' < "$OUT/tag-offline-capture.json" | cut -c1-600)"; fi
  ACTIVE=""
}
b_row13(){ new_attempt "$1"
  local e i films=("$TOS_PLAIN|tos|--cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt" "$SPRING|spring|")
  if [ "$REHEARSAL" = 1 ]; then films+=("$TOS_PLAIN|tos2|--cast /app/configs/cast_tears_of_steel.yaml --ref-srt /media/TOS-en.srt" "$SPRING|spring2|")
  else films+=("$ED|ed|" "$SINTEL|sintel|"); fi
  e=""; for i in "${films[@]}"; do IFS='|' read -r v o f <<< "$i"; e="$e$(enq "$v" "$o" $f)"; done
  queue_attempt "$1" "$( [ "$REHEARSAL" = 1 ] && echo "" || echo heldout )" "$e"
}
row13(){ # the 24-hour run: batches of one queue of every unique film, until the planned end
  say "== row 13: both Stations for $HOURS h"
  if [ "$REHEARSAL" = 0 ] && [ "$DRY" = 0 ]; then
    $H heldout-done "$ROUND_DIR" "$MAX_INFRA_RETRIES" || die "row 13 loops the held-out films only after rows 5 and 6 have finished: Elephants Dream x3 and its baseline, and Sintel, or each stopped by the retry cap (heldout-protocol 7)"
  fi
  servers two
  local start end b=0
  if [ "$DRY" = 1 ]; then echo "+ write <round>/row13-plan.json: planned start <now>, planned end <now + $HOURS h>"; b_row13 row13 1; return; fi
  start=$(now); end=$(python3 -c "print($start + $HOURS * 3600)")
  [ -f "$ROUND_DIR/row13-plan.json" ] && die "row13-plan.json exists: the 24-hour run is planned once"
  $H record "$ROUND_DIR/row13-plan.json" "planned_start_epoch=$start" "planned_end_epoch=$end" "hours=$HOURS" \
    "planned_start_utc=$(utc)" "keep_gpu_cache=$KEEP_GPU_CACHE" "gpu_cache_size_before=$(du -sh "$GPU_CACHE_DIR" 2>/dev/null | cut -f1)" \
    "stop_rule=an early stop only for an infrastructure or schedule reason: create $(san "$ROUND_DIR")/row13-STOP with the reason"
  while python3 -c "import sys,time; sys.exit(0 if time.time() < $end else 1)"; do
    if [ -f "$ROUND_DIR/row13-STOP" ]; then say "row 13 stopped early at $(utc): $(head -1 "$ROUND_DIR/row13-STOP")"; break; fi
    b=$((b + 1)); b_row13 row13 "$b"
    [ "$($H infra-in-a-row "$ROUND_DIR" row13)" -ge "$MAX_INFRA_RETRIES" ] && { say "row 13: $MAX_INFRA_RETRIES infrastructure failures in a row; stopping"; break; }
  done
  $H record "$ROUND_DIR/row13-end.json" "batches=$b" "ended_utc=$(utc)" "gpu_cache_size_after=$(du -sh "$GPU_CACHE_DIR" 2>/dev/null | cut -f1)"
}

# ---------------------------------------------------------------------------------------------- main
ACTIVE=""
for r in 0 1 2 3 4 5 6 7 8 9 10 11 12 13; do      # the protocol's order, whatever order the rows were given in
  for want in "${ROWS[@]}"; do [ "$want" = "$r" ] && { "row$r"; break; }; done
done
servers none
