#!/usr/bin/env bash
# Memory watchdog for train.py on a DGX Spark (1 Dec 2026, after PC B froze with 100% memory during Gemma training).
# On the GB10 the GPU and Linux share the same 128 GB, so a second big process or a large file read (page cache)
# can starve the training run and freeze the whole PC. This watches MemAvailable every 10 s:
#   - below SOFT_GB (default 8):  touch <out>/STOP  -> train.py finishes the step, saves a checkpoint, exits (resumable)
#   - below HARD_GB (default 4):  kill -TERM <pid>  -> the same clean stop, signalled directly
#   - still below HARD_GB 120 s later: kill -KILL <pid> (last resort, so the PC does not freeze; resume from the
#     last checkpoint, at most save_steps=20 steps back)
# Every 60 s it logs available memory and the 5 largest processes, so a crash can be explained afterwards.
# Usage (start right after the training run, with ITS pid):
#   nohup bash finetune/memwatch.sh <train_pid> finetune/out/<name> eval/runs/logs/memwatch-<name>-<date>.log &
# It exits by itself when the training process ends.
set -u
PID=$1; OUT=$2; LOG=${3:-eval/runs/logs/memwatch-$(date +%d%b | tr A-Z a-z).log}
SOFT=${SOFT_GB:-8}; HARD=${HARD_GB:-4}
avail() { awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo; }
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
top5() { ps -eo pid,rss,comm --sort=-rss | awk 'NR>1 && NR<=6 {printf "%s %s %.1fG; ", $1, $3, $2/1048576}'; }
say "memwatch started: pid $PID ($(ps -o comm= -p "$PID" 2>/dev/null)), out $OUT, soft ${SOFT} GB, hard ${HARD} GB, available $(avail) GB"
n=0; hard_since=0
while kill -0 "$PID" 2>/dev/null; do
  a=$(avail)
  if [ $((n % 6)) -eq 0 ]; then say "available ${a} GB | $(top5)"; fi
  if [ "$a" -lt "$SOFT" ] && [ ! -e "$OUT/STOP" ]; then
    touch "$OUT/STOP"; say "LOW MEMORY (${a} GB < ${SOFT}): STOP file written | $(top5)"
  fi
  if [ "$a" -lt "${CRIT_GB:-2}" ]; then   # about to freeze (e.g. while the model is still loading): no waiting
    kill -KILL "$PID"; say "CRITICAL MEMORY (${a} GB < ${CRIT_GB:-2}): SIGKILL sent at once | $(top5)"; break
  fi
  if [ "$a" -lt "$HARD" ]; then
    if [ "$hard_since" -eq 0 ]; then
      hard_since=$(date +%s); kill -TERM "$PID"; say "VERY LOW MEMORY (${a} GB < ${HARD}): SIGTERM sent | $(top5)"
    elif [ $(( $(date +%s) - hard_since )) -ge 120 ]; then
      kill -KILL "$PID"; say "STILL VERY LOW after 120 s: SIGKILL sent (resume from the last checkpoint)"; break
    fi
  fi
  n=$((n + 1)); sleep 10
done
say "memwatch ended (training process $PID gone), available $(avail) GB"
