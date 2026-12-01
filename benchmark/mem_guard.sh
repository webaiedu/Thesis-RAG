#!/usr/bin/env bash
# Memory guard for the DGX Spark (GB10), 1 Dec 2026. Same script on PC A and PC B. No sudo needed.
#
#   bash benchmark/mem_guard.sh start     start in the background (does nothing if already running)
#   bash benchmark/mem_guard.sh stop      stop it
#   bash benchmark/mem_guard.sh status    running or not, and the last log lines
#   bash benchmark/mem_guard.sh autostart on|off   start it at every boot (user crontab @reboot), or not
#
# Why: on 1 Dec PC B froze at 100% memory and had to be power-cycled. On the Spark the GPU and Linux share the same
# 128 GB, the GPU memory of a process does not show in its normal memory figure (RSS), and the system can lock up before
# the kernel's out-of-memory killer acts. This guard acts earlier, on the share of memory in use (100 - MemAvailable):
#   >= STOP_PCT (85): every running finetune/train.py gets its STOP file (it finishes the step, saves a checkpoint and
#                     exits; the same command resumes later). Nothing else is touched.
#   >= TERM_PCT (92): SIGTERM to every GPU process (training, LM Studio's model server, ...): a clean stop.
#   >= KILL_PCT (96): SIGKILL to every GPU process, at once: the PC must not freeze.
# Each level acts once per episode; an episode ends when use falls below STOP_PCT - 5.
# Normal use stays below 85%: 80B 4-bit training measured ~80% on its longest examples (1 Dec), 30B bf16 load 55%,
# 80B in LM Studio ~55%. Settings by env: STOP_PCT TERM_PCT KILL_PCT INTERVAL=5. DRY=1 logs actions without doing them.
# Log: eval/runs/logs/mem-guard-<host>-<date>.log (a line a minute + every action).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STOP_PCT=${STOP_PCT:-85}; TERM_PCT=${TERM_PCT:-92}; KILL_PCT=${KILL_PCT:-96}; INTERVAL=${INTERVAL:-5}; DRY=${DRY:-0}
PIDFILE="$HOME/.cache/mem_guard.pid"
LOG="$ROOT/eval/runs/logs/mem-guard-$(hostname)-$(date +%d%b).log"

used_pct() { awk '/MemTotal/{t=$2} /MemAvailable/{a=$2} END{printf "%d %d", 100 - a * 100 / t, a / 1048576}' /proc/meminfo; }
say() { mkdir -p "$(dirname "$LOG")"; echo "$(date '+%F %T') $*" >> "$LOG"; }
gpu_pids() { nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr -d ' ' | grep -E '^[0-9]+$'; }
train_pids() { pgrep -f "finetune/train.py" | while read -r p; do [ "$(ps -o comm= -p "$p" 2>/dev/null)" = python ] && echo "$p"; done; }
describe() { for p in "$@"; do printf '%s %s; ' "$p" "$(ps -o args= -p "$p" 2>/dev/null | cut -c1-70)"; done; }
dry() { [ "$DRY" = 1 ] && echo ' [dry run]'; }

stop_file_for() {   # the out dir of a train.py process, from its --config
  local cfg; cfg=$(tr '\0' '\n' < "/proc/$1/cmdline" 2>/dev/null | grep -A1 -- '--config' | tail -1)
  [ -n "$cfg" ] || return 1
  (cd "$ROOT" && python3 -c "import json,sys; c=json.load(open(sys.argv[1])); print(c.get('out') or 'finetune/out/' + c['name'])" "$cfg" 2>/dev/null)
}

act() {   # level pids...
  local level=$1 d p; shift
  case $level in
    stop) for p in "$@"; do d=$(stop_file_for "$p") || continue
            [ "$DRY" = 1 ] || touch "$ROOT/$d/STOP"; say "  STOP file -> $d (train pid $p)$(dry)"; done ;;
    term) [ $# -gt 0 ] || return 0; [ "$DRY" = 1 ] || kill -TERM "$@" 2>/dev/null; say "  SIGTERM -> $(describe "$@")$(dry)" ;;
    kill) [ $# -gt 0 ] || return 0; [ "$DRY" = 1 ] || kill -KILL "$@" 2>/dev/null; say "  SIGKILL -> $(describe "$@")$(dry)" ;;
  esac
}

loop() {
  say "start: STOP_PCT=$STOP_PCT TERM_PCT=$TERM_PCT KILL_PCT=$KILL_PCT interval ${INTERVAL}s dry=$DRY, now $(used_pct | awk '{print $1"% used, "$2" GB available"}')"
  local n=0 done_stop=0 done_term=0 done_kill=0 pct avail
  while true; do
    read -r pct avail <<< "$(used_pct)"
    [ $((n % (60 / INTERVAL))) -eq 0 ] && say "used ${pct}% (avail ${avail} GB) | gpu: $(describe $(gpu_pids))"
    if [ "$pct" -ge "$KILL_PCT" ] && [ "$done_kill" = 0 ]; then
      say "LEVEL 3: ${pct}% >= ${KILL_PCT}%"; act kill $(gpu_pids) $(train_pids); done_kill=1
    elif [ "$pct" -ge "$TERM_PCT" ] && [ "$done_term" = 0 ]; then
      say "LEVEL 2: ${pct}% >= ${TERM_PCT}%"; act term $(gpu_pids) $(train_pids); done_term=1
    elif [ "$pct" -ge "$STOP_PCT" ] && [ "$done_stop" = 0 ]; then
      say "LEVEL 1: ${pct}% >= ${STOP_PCT}%"; act stop $(train_pids); done_stop=1
    fi
    if [ "$pct" -lt $((STOP_PCT - 5)) ] && [ $((done_stop + done_term + done_kill)) -gt 0 ]; then
      say "back to ${pct}%: episode over"; done_stop=0; done_term=0; done_kill=0
    fi
    n=$((n + 1)); sleep "$INTERVAL"
  done
}

running() { [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; }

case "${1:-status}" in
  start)
    if running; then echo "mem guard: already running (pid $(cat "$PIDFILE"))"; exit 0; fi
    mkdir -p "$(dirname "$PIDFILE")"
    nohup setsid bash "$0" _loop > /dev/null 2>&1 &
    echo $! > "$PIDFILE"; sleep 1
    if running; then echo "mem guard: started (pid $(cat "$PIDFILE")), log $LOG"; else echo "mem guard: FAILED to start"; fi ;;
  stop)
    if running; then kill "$(cat "$PIDFILE")"; rm -f "$PIDFILE"; say "stopped"; echo "mem guard: stopped"; else echo "mem guard: not running"; fi ;;
  status)
    if running; then echo "mem guard: RUNNING (pid $(cat "$PIDFILE"))"; else echo "mem guard: NOT running"; fi
    echo "now: $(used_pct | awk '{print $1"% used, "$2" GB available"}')"
    ls -t "$ROOT"/eval/runs/logs/mem-guard-*.log 2>/dev/null | head -1 | xargs -r tail -3 ;;
  autostart)
    line="@reboot sleep 60 && bash \"$ROOT/benchmark/mem_guard.sh\" start"   # quoted: PC B's folder has a space
    if [ "${2:-}" = on ]; then (crontab -l 2>/dev/null | grep -v 'mem_guard.sh'; echo "$line") | crontab - && echo "autostart on: $line"
    elif [ "${2:-}" = off ]; then crontab -l 2>/dev/null | grep -v 'mem_guard.sh' | crontab - && echo "autostart off"
    else crontab -l 2>/dev/null | grep 'mem_guard.sh' || echo "autostart: off"; fi ;;
  _loop) loop ;;
  *) echo "usage: $0 start|stop|status|autostart on|off"; exit 1 ;;
esac
