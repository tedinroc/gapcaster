#!/bin/bash
# Restart a vLLM container that has fallen into the silent '!!!…' failure (vllm-project/vllm#53480
# on Intel XPU): HTTP 200, no server-side error, every reply a run of '!'. Runs on the host next
# to Docker, so the GapCaster container does not need the Docker socket. GapCaster itself rejects
# such replies and waits for the server to come back (see gapcaster/llm.py); this script restarts it.
#
#   scripts/vllm-watchdog.sh                      # defaults below
#   CONTAINER=gc-vllm-1 URL=http://127.0.0.1:8001/v1 DOCKER="sudo -n docker" scripts/vllm-watchdog.sh
#
# A probe is one small greedy request (24 tokens; a broken server answers 24 '!'). Two '!!!'
# probes in a row -> docker restart. A probe that cannot connect or times out is never a reason to
# restart (the server may be starting or busy). A container that has exited is started again only
# if this watchdog has seen it healthy since its own last restart (restarts done by anyone else are
# not tracked); stop the watchdog before stopping the container on purpose. URL must be served by
# CONTAINER: if URL still answers right after the container restarts, the watchdog stops. More than
# MAX_RESTARTS restarts without a healthy stretch of HEALTHY_RESET seconds in between (a crash loop)
# -> the watchdog gives up. Keep STARTUP_LIMIT + a few INTERVALs below GapCaster's
# --llm-recover-timeout (default 600 s).
set -u
URL=${URL:-http://127.0.0.1:8000/v1}
CONTAINER=${CONTAINER:-gc-vllm-0}
MODEL=${MODEL:-qwen}
INTERVAL=${INTERVAL:-10}
STARTUP_LIMIT=${STARTUP_LIMIT:-480}     # seconds to wait for a restarted server before probing as usual
MAX_RESTARTS=${MAX_RESTARTS:-6}         # restarts in a row without a healthy stretch in between
HEALTHY_RESET=${HEALTHY_RESET:-600}     # seconds of clean probes that clear the restart count
DOCKER=${DOCKER:-docker}

say(){ echo "$(date -u +%FT%TZ) [watchdog $CONTAINER] $*"; }

command -v python3 >/dev/null || { say "python3 is required"; exit 1; }
command -v curl >/dev/null || { say "curl is required"; exit 1; }
$DOCKER inspect "$CONTAINER" >/dev/null 2>&1 || { say "cannot inspect container '$CONTAINER' with '$DOCKER'"; exit 1; }

probe(){ # prints OK | BANG | ERR <reason>
  curl -s -m 60 -w '\n%{http_code}' -H 'Content-Type: application/json' "$URL/chat/completions" \
    -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with the single word: ready\"}],\"max_tokens\":24,\"temperature\":0,\"chat_template_kwargs\":{\"enable_thinking\":false}}" \
  | python3 -c '
import json, sys
raw = sys.stdin.read()
body, _, code = raw.rpartition("\n")
try:
    if code.strip() != "200":
        raise ValueError("HTTP " + (code.strip() or "none"))
    c = json.loads(body)["choices"][0]
    t = (c["message"].get("content") or "").strip()
except Exception as e:
    print("ERR", str(e)[:80]); sys.exit()
bang = "!" * 12 in t or (t != "" and t.strip("!") == "") or (c.get("finish_reason") == "length" and t.endswith("!!!!"))
print("BANG" if bang else "OK")'
}

nrestarts=0   # restarts since the server was last healthy for HEALTHY_RESET seconds
allow_restart(){
  if [ "$nrestarts" -ge "$MAX_RESTARTS" ]; then
    say "$MAX_RESTARTS restarts without $HEALTHY_RESET s of health in between; giving up (check the vLLM log)"; exit 1
  fi
  nrestarts=$((nrestarts + 1))
}

wait_ok(){ # 0 healthy, 1 came back broken, 2 still not healthy after STARTUP_LIMIT
  local t0 r b=0; t0=$(date +%s)
  while [ $(( $(date +%s) - t0 )) -lt "$STARTUP_LIMIT" ]; do
    sleep "$INTERVAL"
    r=$(probe)
    case $r in
      OK)   say "healthy again after $(( $(date +%s) - t0 )) s"; return 0 ;;
      BANG) b=$((b + 1)); [ "$b" -ge 2 ] && { say "came back still answering '!!!…'"; return 1; } ;;
      *)    b=0 ;;
    esac
  done
  say "not healthy ${STARTUP_LIMIT} s after the restart"; return 2
}

docker_do(){ # $1 = restart | start ; then make sure URL really went away with the container
  if ! $DOCKER "$1" "$CONTAINER" >/dev/null 2>&1; then say "docker $1 failed"; return; fi
  if [ "$(probe)" = OK ]; then
    say "$URL still answers right after '$1 $CONTAINER': it is not served by this container; stopping"; exit 1
  fi
}

restart(){ # $1 = docker verb (restart | start)
  allow_restart
  say "$1 #$nrestarts"
  docker_do "$1"
  seen_ok=0; ok_since=""
  while :; do
    wait_ok; case $? in
      0) seen_ok=1; return ;;
      1) allow_restart; say "restart #$nrestarts"; docker_do restart ;;
      *) return ;;
    esac
  done
}

first=$(probe)
say "watching $URL every ${INTERVAL}s; first probe: $first"
bangs=0; exited=0; seen_ok=0; last=""; ok_since=""
[ "$first" = OK ] && seen_ok=1
while :; do
  r=$(probe); kind=${r%% *}
  [ "$kind" != "$last" ] && [ -n "$last" ] && say "probe: $r"
  last=$kind
  case $kind in
    OK)   bangs=0; exited=0; seen_ok=1
          now=$(date +%s); [ -z "$ok_since" ] && ok_since=$now
          [ "$nrestarts" -gt 0 ] && [ $((now - ok_since)) -ge "$HEALTHY_RESET" ] && nrestarts=0 ;;
    BANG) bangs=$((bangs + 1)); ok_since=""
          if [ "$bangs" -ge 2 ]; then bangs=0; restart restart; fi ;;
    *)    bangs=0; ok_since=""
          state=$($DOCKER inspect -f '{{.State.Status}}' "$CONTAINER" 2>/dev/null || echo missing)
          if [ "$state" = exited ] || [ "$state" = dead ]; then
            exited=$((exited + 1))
            if [ "$exited" -ge 3 ]; then
              exited=0
              if [ "$seen_ok" = 1 ]; then say "container is $state"; restart start
              else say "container is $state and was not seen healthy since it started; leaving it"; fi
            fi
          else exited=0; fi ;;
  esac
  sleep "$INTERVAL"
done
