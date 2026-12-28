#!/bin/bash
# Runs once on the Pi (with sudo) so the boat starts whenever the Pi turns on.
set -e
OWNER="$SUDO_USER"
FOLDER="$(cd "$(dirname "$0")" && pwd)"
PIGPIOD="$(command -v pigpiod || true)"
[ -n "$OWNER" ] || { echo "Run this with sudo"; exit 1; }
[ -n "$PIGPIOD" ] || PIGPIOD=/usr/local/bin/pigpiod
[ -x "$PIGPIOD" ] || { echo "pigpiod is not installed"; exit 1; }

cat > /etc/systemd/system/boat-signal.service <<UNIT
[Unit]
Description=Boat motor signals

[Service]
ExecStart=$PIGPIOD -g -l
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
UNIT

cat > /etc/systemd/system/boat.service <<UNIT
[Unit]
Description=Boat control page
Wants=boat-signal.service
After=boat-signal.service
StartLimitIntervalSec=0

[Service]
User=$OWNER
WorkingDirectory=$FOLDER
Environment=PATH=/usr/local/bin:/usr/bin:/bin
ExecStart=/usr/bin/python3 $FOLDER/server.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
UNIT

rm -f /etc/cron.d/pigpiod        # the older way of starting the motor signal
systemctl daemon-reload
systemctl stop boat boat-signal 2>/dev/null || true
pkill -x pigpiod 2>/dev/null || true
sleep 2
systemctl enable --quiet boat-signal boat
systemctl start boat-signal boat

for _ in $(seq 20); do
  if curl -s -o /dev/null http://127.0.0.1:8000/; then
    if ! pigs t > /dev/null 2>&1; then
      sleep 1
      continue
    fi
    echo "The boat is running, and will start by itself from now on."
    exit 0
  fi
  sleep 1
done
echo "Something did not start. Paste this:"
pigs t || true
systemctl status boat-signal --no-pager | tail -8 || true
journalctl -u boat -n 15 --no-pager
exit 1
