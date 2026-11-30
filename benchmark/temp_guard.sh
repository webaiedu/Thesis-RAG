#!/usr/bin/env bash
# Temperature guard for the DGX Spark (GB10), 30 Nov 2026 (v2). Same script on PC A and PC B.
#
#   sudo bash benchmark/temp_guard.sh start     start in the background (does nothing if already running)
#   sudo bash benchmark/temp_guard.sh stop      stop it; GPU clocks go back to default
#   sudo bash benchmark/temp_guard.sh restart   stop + start (use after a git pull that changed this file)
#        bash benchmark/temp_guard.sh status    running or not, and the last log lines (no sudo needed)
#
# Goal: keep the GPU at about 75 °C or below WITHOUT stopping or changing any job. The only control on the GB10 is
# the GPU clock ceiling (nvidia-smi -lgc; its power limit is N/A). A lower ceiling makes work a little slower and
# never changes results. The ceiling never goes below FLOOR, so runs always continue.
#
# How it avoids bouncing (v1 swung 63-76 °C because it raised the clock again after one cool reading):
#  - it acts on the average of the last 30 s (3 readings), not on one reading;
#  - the ceiling starts at TOP (2400 MHz). Uncapped, the GB10 runs at only ~2,430-2,470 MHz under load (power-
#    limited), so this costs ~1-3% and removes the 3,003 MHz step that made the GPU jump 68 -> 76 °C in a minute;
#  - small 100 MHz steps (2400, 2300, ... 1500);
#  - down one step when the average is >= HIGH (74), at most every 60 s (the temperature needs that long to react);
#    two steps at once if >= HIGH + 4;
#  - up one step only after the average has stayed <= LOW (70) for HOLD (5 min), never above TOP;
#  - if it has to step down again within 10 min of a step up, that higher step is "too hot": it stays at or below
#    the current step for BACKOFF (30 min, doubling to at most 4 h each time it happens again).
#    So it settles at the fastest step that stays cool, instead of swinging.
# Log: eval/runs/logs/temp-guard-<host>-<date>.log (a line a minute + every change).
# Settings by env: HIGH=74 LOW=70 HOLD=300 BACKOFF=1800 TOP=2400 FLOOR=1500 SENSOR=gpu|board (board = hottest zone)
# Note: answer/target generation on the GB10 is limited mostly by memory bandwidth, so a lower GPU clock slows it
# far less than the clock ratio (30 Nov, PC A: no measurable change in targets/min at a 2,100-2,400 MHz ceiling).
# TEST=1 runs the controller against a simulated GPU (no root, no real clock change; see the end of this file).
set -u
HIGH=${HIGH:-74}; LOW=${LOW:-70}; HOLD=${HOLD:-300}; BACKOFF=${BACKOFF:-1800}; TOP=${TOP:-2400}; FLOOR=${FLOOR:-1500}
SENSOR=${SENSOR:-gpu}; TEST=${TEST:-0}
SELF=$(readlink -f "$0")
ROOT=$(cd "$(dirname "$SELF")/.." && pwd)
if [ "$TEST" = 1 ]; then
  RUN_DIR=${TEST_DIR:-/tmp}; LOG="$RUN_DIR/temp-guard-test.log"
else
  RUN_DIR=/run; LOG="$ROOT/eval/runs/logs/temp-guard-$(hostname)-$(date +%d%b).log"
fi
PIDF="$RUN_DIR/temp_guard.pid"; LOCK="$RUN_DIR/temp_guard.lock"

# ---------------------------------------------------------------- GPU access (replaced by the simulator in TEST)
gpu_read()  { nvidia-smi --query-gpu=temperature.gpu,clocks.sm,utilization.gpu --format=csv,noheader,nounits | head -1 | tr -d ','; }
gpu_max()   { nvidia-smi --query-gpu=clocks.max.sm --format=csv,noheader,nounits | head -1 | tr -d ' '; }
set_cap()   { nvidia-smi -lgc 0,"$1" >/dev/null 2>&1; }
reset_cap() { nvidia-smi -rgc >/dev/null 2>&1; }
clock_now() { date +%s; }
pause()     { sleep 10; }
board_temp() { local m=0 t z; for z in /sys/class/thermal/thermal_zone*/temp; do t=$(( $(cat "$z") / 1000 )); [ "$t" -gt "$m" ] && m=$t; done; echo "$m"; }
log() { mkdir -p "$(dirname "$LOG")"; echo "$(date '+%d %b %H:%M:%S') $*" >> "$LOG"; }

# ---------------------------------------------------------------- process control
guard_pids() {   # every running guard loop: bash processes running this file (never sudo, never ourselves)
  local p cmd
  for p in $(pgrep -f 'temp_guard\.sh' 2>/dev/null); do
    [ "$p" = "$$" ] && continue
    cmd=$( { tr '\0' ' ' < /proc/"$p"/cmdline; } 2>/dev/null ) || continue
    case "$cmd" in
      *bash*temp_guard.sh\ run*|*bash*temp_guard.sh\ ) echo "$p" ;;   # v2 loop ("run") or a v1 guard (no argument)
    esac
  done
}
need_root() { [ "$(id -u)" = 0 ] || [ "$TEST" = 1 ] || { echo "needs sudo: sudo bash $SELF $1"; exit 1; }; }

do_status() {
  local p; p=$(guard_pids)
  if [ -n "$p" ]; then echo "temp guard: RUNNING (pid $(echo $p))"; else echo "temp guard: NOT running"; fi
  [ -f "$LOG" ] && tail -3 "$LOG"
  nvidia-smi --query-gpu=temperature.gpu,clocks.sm,utilization.gpu --format=csv,noheader 2>/dev/null | sed 's/^/now: /'
}

do_stop() {
  need_root stop
  local p n=0; p=$(guard_pids)
  if [ -z "$p" ]; then echo "temp guard: not running"; reset_cap; return 0; fi
  kill $p 2>/dev/null
  while [ -n "$(guard_pids)" ] && [ $n -lt 30 ]; do sleep 0.5; n=$((n + 1)); done
  [ -n "$(guard_pids)" ] && kill -9 $(guard_pids) 2>/dev/null
  reset_cap; rm -f "$PIDF"
  echo "temp guard: stopped; GPU clocks back to default"
}

do_start() {
  need_root start
  local p; p=$(guard_pids)
  if [ -n "$p" ]; then echo "temp guard: already running (pid $(echo $p)); nothing to do"; return 0; fi
  setsid bash "$SELF" run </dev/null >/dev/null 2>&1 &
  sleep 3
  if [ -n "$(guard_pids)" ]; then echo "temp guard: started"; tail -2 "$LOG"; else echo "temp guard: FAILED to start"; tail -5 "$LOG"; exit 1; fi
}

# ---------------------------------------------------------------- the controller
run_loop() {
  need_root run
  exec 9>"$LOCK"
  flock -n 9 || { log "another guard holds $LOCK; exiting"; exit 0; }
  echo $$ > "$PIDF"
  local MAX; MAX=$(gpu_max)
  [ "$TOP" -gt "$MAX" ] && TOP=$MAX
  local CAPS=("$TOP") c
  for ((c = TOP - 100; c >= FLOOR; c -= 100)); do CAPS+=("$c"); done
  local last=$(( ${#CAPS[@]} - 1 ))
  local level=0 top=0 block_until=0 backoff=$BACKOFF
  local last_down=-100000 last_up=-100000 cool_since=0 last_line=-100000 floor_warned=0
  local h1="" h2="" h3="" gt clk util bt t avg now new
  trap 'reset_cap; log "exit: GPU clocks reset to default"; rm -f "$PIDF"; exit 0' INT TERM
  if ! set_cap "$TOP"; then                             # also applies the starting ceiling (level 0 = TOP)
    log "WARNING: this GPU refused 'nvidia-smi -lgc': the guard can only LOG temperatures, not cool"; local can=0
  else local can=1; fi                                  # the ceiling now stays at TOP (level 0)
  log "start v2: TOP=${TOP} HIGH=${HIGH} LOW=${LOW} HOLD=${HOLD}s BACKOFF=${BACKOFF}s sensor=$SENSOR steps=${CAPS[*]} MHz, can_cap=$can"
  while true; do
    read -r gt clk util <<<"$(gpu_read)"
    bt=$(board_temp); t=$gt; [ "$SENSOR" = board ] && t=$bt
    now=$(clock_now)
    h1=$h2; h2=$h3; h3=$t
    avg=$(( (${h1:-$t} + ${h2:-$t} + h3 + 1) / 3 ))
    if [ "$avg" -le "$LOW" ]; then [ "$cool_since" = 0 ] && cool_since=$now; else cool_since=0; fi
    [ "$block_until" -gt 0 ] && [ "$now" -ge "$block_until" ] && { top=0; block_until=0; log "block over: may go back up to ${CAPS[0]} MHz step by step"; }
    if [ "$can" = 1 ]; then
      if [ "$avg" -ge "$HIGH" ] && [ "$level" -lt "$last" ] && [ $((now - last_down)) -ge 60 ]; then
        new=$((level + 1)); [ "$avg" -ge $((HIGH + 4)) ] && [ "$new" -lt "$last" ] && new=$((new + 1))
        if [ $((now - last_up)) -lt 600 ]; then            # stepped up less than 10 min ago and hot again
          top=$new; block_until=$((now + backoff))
          log "too hot after the last step up: stay at or below ${CAPS[$new]} MHz for $((backoff / 60)) min"
          backoff=$(( backoff * 2 > 14400 ? 14400 : backoff * 2 ))
        fi
        level=$new; set_cap "${CAPS[$level]}"; last_down=$now; cool_since=0
        log "HOT avg ${avg}C (now ${t}C): ceiling -> ${CAPS[$level]} MHz"
      elif [ "$cool_since" -gt 0 ] && [ $((now - cool_since)) -ge "$HOLD" ] && [ $((now - last_down)) -ge "$HOLD" ] \
           && [ "$level" -gt "$top" ]; then
        level=$((level - 1))
        set_cap "${CAPS[$level]}"
        last_up=$now; cool_since=$now
        log "cool avg ${avg}C for $((HOLD / 60)) min: ceiling -> ${CAPS[$level]} MHz"
      fi
      if [ "$level" = "$last" ] && [ "$avg" -ge "$HIGH" ] && [ "$floor_warned" = 0 ]; then
        floor_warned=1; log "WARNING: ${avg}C even at the floor ${CAPS[$last]} MHz; check the fan and air flow (jobs keep running)"
      fi
    fi
    if [ $((now - last_line)) -ge 60 ]; then
      log "gpu ${gt}C (avg ${avg}C) board-max ${bt}C clock ${clk}MHz util ${util}% ceiling ${CAPS[$level]}MHz"
      last_line=$now
    fi
    pause
  done
}

# ---------------------------------------------------------------- TEST=1: simulated GPU (for checking the controller)
if [ "$TEST" = 1 ]; then
  SIM_T=${SIM_T:-76}; SIM_CAP=3003; SIM_NOW=0; SIM_END=${SIM_END:-14400}; RANDOM=7
  # equilibrium (x10 °C): 77.0 uncapped at ~2,431 MHz, SIM_SLOPE tenths of °C per 100 MHz less, + SIM_HOT
  sim_eq() { local eff=$(( SIM_CAP - 40 < 2431 ? SIM_CAP - 40 : 2431 )); echo $(( 770 + ${SIM_HOT:-0} - (2431 - eff) * ${SIM_SLOPE:-15} / 100 )); }
  SIM_T10=$((SIM_T * 10))
  gpu_read()  { echo "$(( (SIM_T10 + 5) / 10 )) $(( SIM_CAP < 2431 ? SIM_CAP - 40 : 2431 )) 95"; }
  gpu_max()   { echo 3003; }
  set_cap()   { SIM_CAP=$1; return 0; }
  reset_cap() { SIM_CAP=3003; }
  clock_now() { echo "$SIM_NOW"; }
  board_temp() { echo $(( (SIM_T10 + 5) / 10 + 6 )); }
  log() { echo "t=$((SIM_NOW / 60))m $*" >> "$LOG"; }
  pause() {     # 10 s: temperature moves 25% toward the equilibrium of the current ceiling, +-0.6 °C noise
    local eq; eq=$(sim_eq)
    SIM_T10=$(( SIM_T10 + (eq - SIM_T10) / 4 + (RANDOM % 13) - 6 ))
    echo "$SIM_NOW $SIM_T10 $SIM_CAP" >> "$RUN_DIR/temp-guard-test.trace"
    SIM_NOW=$((SIM_NOW + 10)); [ "$SIM_NOW" -ge "$SIM_END" ] && exit 0
  }
fi

case "${1:-}" in
  start) do_start ;;
  stop) do_stop ;;
  restart) do_stop; do_start ;;
  status) do_status ;;
  run) run_loop ;;
  "") echo "usage: sudo bash $SELF start|stop|restart|status"; exit 1 ;;
  *) echo "unknown command '$1' (start|stop|restart|status)"; exit 1 ;;
esac
