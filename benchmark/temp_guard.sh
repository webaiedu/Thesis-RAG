#!/usr/bin/env bash
# Temperature guard for the DGX Spark (GB10), added 30 Nov 2026. Same script on PC A and PC B.
#
# Keeps the GPU at about HIGH °C or below WITHOUT stopping any job: while the GPU is hot it lowers the GPU clock
# ceiling one step (nvidia-smi -lgc), and when it has cooled below LOW it raises it again; at LOW and below with
# no cap left, the GPU runs normally. A lower clock only makes work slower; it never changes results (same
# kernels, same numbers). The ceiling never goes below FLOOR MHz, so runs always continue.
# The GB10 has no settable power limit (nvidia-smi shows N/A), so the clock ceiling is the only control.
#
# Needs root (nvidia-smi -lgc):    sudo -b bash benchmark/temp_guard.sh         (runs in the background)
# Stop (clocks are reset on exit): sudo pkill -f temp_guard.sh
# Log: eval/runs/logs/temp-guard-<host>-<date>.log (one line a minute + every change). Settings by env:
#   HIGH=75 LOW=70 FLOOR=1500 SENSOR=gpu|board   (board = the hottest /sys/class/thermal zone)
set -u
HIGH=${HIGH:-75}; LOW=${LOW:-70}; FLOOR=${FLOOR:-1500}; SENSOR=${SENSOR:-gpu}
cd "$(dirname "$0")/.." || exit 1
LOG="eval/runs/logs/temp-guard-$(hostname)-$(date +%d%b).log"
mkdir -p eval/runs/logs
log() { echo "$(date '+%d %b %H:%M:%S') $*" | tee -a "$LOG"; }

[ "$(id -u)" = 0 ] || { echo "run with sudo: sudo -b bash $0"; exit 1; }
exec 9>/run/temp_guard.lock                      # one guard at a time (pgrep would also match the sudo parent)
flock -n 9 || { echo "temp_guard.sh is already running"; exit 1; }

MAX=$(nvidia-smi --query-gpu=clocks.max.sm --format=csv,noheader,nounits | head -1 | tr -d ' ')
CAPS=("$MAX")                                    # level 0 = no cap
for c in 2400 2100 1800 1500 1200; do [ "$c" -lt "$MAX" ] && [ "$c" -ge "$FLOOR" ] && CAPS+=("$c"); done
level=0; last_change=0; last_line=0

reset() { nvidia-smi -rgc >/dev/null 2>&1; log "exit: GPU clocks reset to default"; }
trap 'reset; exit 0' INT TERM
trap reset EXIT

CAN_CAP=1
if ! nvidia-smi -lgc 0,"$MAX" >/dev/null 2>&1; then
  CAN_CAP=0; log "WARNING: this GPU refused 'nvidia-smi -lgc'; the guard can only LOG temperatures, not cool"
else
  nvidia-smi -rgc >/dev/null 2>&1
fi
log "start: HIGH=${HIGH}C LOW=${LOW}C sensor=$SENSOR caps=${CAPS[*]} MHz (floor $FLOOR), can_cap=$CAN_CAP"

board_temp() { local m=0 t; for z in /sys/class/thermal/thermal_zone*/temp; do t=$(( $(cat "$z") / 1000 )); [ "$t" -gt "$m" ] && m=$t; done; echo "$m"; }

while true; do
  read -r gt clk util <<<"$(nvidia-smi --query-gpu=temperature.gpu,clocks.sm,utilization.gpu --format=csv,noheader,nounits | tr -d ',' )"
  bt=$(board_temp)
  t=$gt; [ "$SENSOR" = board ] && t=$bt
  now=$(date +%s)
  if [ "$CAN_CAP" = 1 ] && [ $((now - last_change)) -ge 60 ]; then   # 60 s between steps so the temperature settles
    if [ "$t" -ge "$HIGH" ] && [ "$level" -lt $((${#CAPS[@]} - 1)) ]; then
      level=$((level + 1)); nvidia-smi -lgc 0,"${CAPS[$level]}" >/dev/null 2>&1
      last_change=$now; log "HOT ${t}C: GPU clock ceiling -> ${CAPS[$level]} MHz"
    elif [ "$t" -le "$LOW" ] && [ "$level" -gt 0 ]; then
      level=$((level - 1))
      if [ "$level" = 0 ]; then nvidia-smi -rgc >/dev/null 2>&1; else nvidia-smi -lgc 0,"${CAPS[$level]}" >/dev/null 2>&1; fi
      last_change=$now; log "cool ${t}C: GPU clock ceiling -> ${CAPS[$level]} MHz"
    fi
  fi
  if [ $((now - last_line)) -ge 60 ]; then
    log "gpu ${gt}C board-max ${bt}C clock ${clk}MHz util ${util}% ceiling ${CAPS[$level]}MHz"
    last_line=$now
  fi
  sleep 10
done
