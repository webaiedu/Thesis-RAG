#!/usr/bin/env bash
# Autostart for the temperature guard (3 Dec 2026): installs a systemd service so benchmark/temp_guard.sh runs at every
# boot without a manual "sudo ... start". Same guard, same settings; only HOW it is started changes.
#
#   sudo bash benchmark/temp_guard_autostart.sh install     write + enable the service, hand over from a manual guard
#   sudo bash benchmark/temp_guard_autostart.sh remove      disable + delete the service (guard stops, clocks reset)
#        bash benchmark/temp_guard_autostart.sh status      service state + guard status (no sudo needed)
#
# The service runs the guard loop itself ("temp_guard.sh run") in the foreground, so:
#  - "bash benchmark/temp_guard.sh status" still shows it (RUNNING, pid, log lines);
#  - "sudo bash benchmark/temp_guard.sh stop" still stops it (SIGTERM is a clean exit: systemd does not restart it);
#    "sudo systemctl start ainsutro-temp-guard" starts it again;
#  - if the loop crashes, systemd restarts it after 30 s; at shutdown GPU clocks are reset (nvidia-smi -rgc);
#  - it waits up to 2 min at boot until nvidia-smi answers (driver ready).
# The unit stores this PC's folder path (PC B's folder has a space: it is quoted). Run "install" again after moving
# the folder. Writes /etc/systemd/system/ainsutro-temp-guard.service only; nothing else on the system changes.
set -u
UNIT=ainsutro-temp-guard
UNIT_FILE=/etc/systemd/system/$UNIT.service
GUARD=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)/temp_guard.sh
need_root() { [ "$(id -u)" = 0 ] || { echo "needs sudo: sudo bash $(readlink -f "$0") $1"; exit 1; }; }

case "${1:-}" in
  install)
    need_root install
    [ -f "$GUARD" ] || { echo "not found: $GUARD"; exit 1; }
    cat > "$UNIT_FILE" <<EOF
[Unit]
Description=AinSutro GPU temperature guard (benchmark/temp_guard.sh)
After=nvidia-persistenced.service

[Service]
Type=simple
ExecStartPre=/bin/sh -c 'for i in \$(seq 60); do nvidia-smi >/dev/null 2>&1 && exit 0; sleep 2; done; exit 1'
ExecStart=/bin/bash "$GUARD" run
ExecStopPost=-/usr/bin/nvidia-smi -rgc
Restart=on-failure
RestartSec=30

[Install]
WantedBy=multi-user.target
EOF
    systemctl daemon-reload
    systemctl enable "$UNIT" >/dev/null 2>&1 && echo "service enabled: starts at every boot"
    # hand over: stop a manually started guard (clocks reset for a moment), then let systemd run it
    bash "$GUARD" stop >/dev/null 2>&1
    systemctl start "$UNIT"; sleep 4
    systemctl is-active --quiet "$UNIT" && echo "service running" || { echo "service FAILED"; systemctl status "$UNIT" --no-pager | tail -15; exit 1; }
    bash "$GUARD" status
    ;;
  remove)
    need_root remove
    systemctl disable --now "$UNIT" 2>/dev/null; rm -f "$UNIT_FILE"; systemctl daemon-reload
    echo "service removed (start the guard by hand again: sudo bash $GUARD start)"
    ;;
  status)
    e=$(systemctl is-enabled "$UNIT" 2>/dev/null); [ -f "$UNIT_FILE" ] || e=not-installed
    echo "service: $e / $(systemctl is-active "$UNIT" 2>/dev/null)"
    bash "$GUARD" status
    ;;
  *) echo "usage: sudo bash $0 install|remove   |   bash $0 status"; exit 1 ;;
esac
