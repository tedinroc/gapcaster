#!/usr/bin/env bash
# row13-disk-guard.sh — runs on the contest host beside tag row 13 of stage2-rc1 (`scripts/tag-runs.sh rows 13`).
# An operator step described in docs/eval-protocol.md, Amendment 5. Not part of the tag `stage2-rc1`.
#
# What it does, every INTERVAL seconds, until row 13 has finished:
#  1. For every row-13 attempt N whose `end` line is in attempts.tsv AND whose run folder already has tag-run.json
#     (the tagged script writes that after the end line, after its last read of the folder), delete the media files
#     (*.mp4, *.wav) under runs/row13-aN/films/. Every deleted file is logged (UTC time, attempt, path, bytes).
#     Nothing else is deleted: records, script.json, logs, frames/, q/ and every file outside films/ stay.
#  2. If free space on the round's filesystem is below MIN_FREE_GIB and row13-STOP does not exist, write
#     row13-STOP (the protocol's early-stop file; its first line is the reason) with an infrastructure reason.
#  It never runs docker, never touches a model server, a row other than 13, or an attempt that has not ended.
#  It exits after a final pass once row13-end.json exists, or after MAX_HOURS.
#
# Usage on the host (same login as the tag runs; keep this file outside the tag's checkout, which must stay clean):
#   setsid nohup bash row13-disk-guard.sh > ~/runs/stage2-rc1-row13-guard.out 2>&1 < /dev/null &
#   DRY=1 bash row13-disk-guard.sh        # one pass: prints what it would delete / write, changes nothing
set -u
ROUND=${ROUND:-$HOME/runs/stage2-rc1}
LOG=${LOG:-$HOME/runs/stage2-rc1-row13-guard.log}
MIN_FREE_GIB=${MIN_FREE_GIB:-60}
INTERVAL=${INTERVAL:-60}
MAX_HOURS=${MAX_HOURS:-30}
SUDO=${SUDO:-sudo -n}          # the media files are written by root inside the containers
DRY=${DRY:-0}
STATE=${STATE:-$HOME/runs/stage2-rc1-row13-guard.state}

utc(){ date -u +%FT%TZ; }
log(){ local m; m="$(utc) $*"; m=${m//$HOME/\~}; if [ "$DRY" = 1 ]; then echo "DRY $m"; else echo "$m" >> "$LOG"; fi; }

[ -d "$ROUND/runs" ] && [ -f "$ROUND/attempts.tsv" ] || { echo "no round at $ROUND" >&2; exit 2; }
[ "$DRY" = 1 ] || mkdir -p "$STATE"

ended_row13(){   # attempt numbers of row 13 with an end line
  awk -F'\t' '$1 ~ /^[0-9]+$/ && $2 == "row13" && $4 == "end" { print $1 }' "$ROUND/attempts.tsv"
}

prune_attempt(){ # $1 attempt number
  local n="$1" dir="$ROUND/runs/row13-a$1" f bytes count=0 total=0
  [ -f "$STATE/a$n.done" ] && return 0
  [ -f "$dir/tag-run.json" ] || return 0            # the tagged script has not finished with this folder yet
  if [ -d "$dir/films" ]; then
    while IFS= read -r -d '' f; do
      bytes=$(stat -c %s -- "$f" 2>/dev/null || echo "?")
      if [ "$DRY" = 1 ]; then log "would delete a$n ${f#"$ROUND"/} $bytes"
      elif $SUDO rm -f -- "$f"; then log "deleted a$n ${f#"$ROUND"/} $bytes"; count=$((count + 1)); [ "$bytes" = "?" ] || total=$((total + bytes))
      else log "FAILED to delete a$n ${f#"$ROUND"/}"; return 1; fi
    done < <(find "$dir/films" -type f \( -name '*.mp4' -o -name '*.wav' \) -print0 | sort -z)
  fi
  [ "$DRY" = 1 ] && return 0
  log "a$n pruned: $count files, $total bytes"
  : > "$STATE/a$n.done"
}

free_gib(){ df -B1 --output=avail "$ROUND" | tail -1 | awk '{ printf "%d", $1 / 1073741824 }'; }

check_space(){
  local g; g=$(free_gib)
  if [ "$g" -lt "$MIN_FREE_GIB" ] && [ ! -e "$ROUND/row13-STOP" ]; then
    local reason="infrastructure: free space on the round's filesystem fell below $MIN_FREE_GIB GiB ($g GiB at $(utc)); written by the owner-approved disk guard"
    if [ "$DRY" = 1 ]; then log "would write row13-STOP: $reason"
    else printf '%s\n' "$reason" > "$ROUND/row13-STOP"; log "wrote row13-STOP: $reason"; fi
  fi
}

pass(){ local n; for n in $(ended_row13); do prune_attempt "$n"; done; check_space; }

if [ "$DRY" = 1 ]; then pass; echo "DRY free $(free_gib) GiB"; exit 0; fi

log "start: round ${ROUND//$HOME/\~}, min free $MIN_FREE_GIB GiB, interval $INTERVAL s, sha256 $(sha256sum "$0" | cut -c1-64)"
deadline=$(( $(date +%s) + MAX_HOURS * 3600 ))
while :; do
  pass
  if [ -f "$ROUND/row13-end.json" ]; then pass; log "row13-end.json present: final pass done, free $(free_gib) GiB; exit"; exit 0; fi
  [ "$(date +%s)" -ge "$deadline" ] && { log "MAX_HOURS reached; exit"; exit 0; }
  sleep "$INTERVAL"
done
