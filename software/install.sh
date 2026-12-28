#!/bin/bash
# Copies the boat's code to the Pi and sets it up. Run it on your computer:
#
#   ./install.sh USER@ADDRESS        for example: ./install.sh pi@raspberrypi.local
#
# Run it again after changing the code. Works on macOS and Linux (use WSL on Windows).
PI="$1"
[ -n "$PI" ] || { echo "Usage: ./install.sh USER@ADDRESS"; exit 1; }
cd "$(dirname "$0")" || exit 1
SOCKET="$(mktemp -d /tmp/boat.XXXXXX)/s"
trap 'ssh -S "$SOCKET" -O exit "$PI" 2>/dev/null; rm -rf "$(dirname "$SOCKET")"' EXIT

echo "Type the Pi's password if asked. Nothing shows as you type."
ssh -fNT -M -S "$SOCKET" -o ConnectTimeout=10 "$PI" || {
  echo "Could not reach the Pi, or the password was wrong."; exit 1; }

# A private key, so only you can drive the boat. Never share or commit this file
[ -s pi/key ] || (umask 077; openssl rand -hex 16 > pi/key)

COPYFILE_DISABLE=1 tar --no-xattrs -C pi -cf - server.py motor_guard.py index.html setup.sh key |
  ssh -T -S "$SOCKET" "$PI" 'mkdir -p ~/boat && tar -xf - -C ~/boat' || exit 1
echo "Copied. Setting up the Pi. It may ask for the password once more."
ssh -t -S "$SOCKET" "$PI" 'sudo bash ~/boat/setup.sh' || exit 1

NAME="$(ssh -T -S "$SOCKET" "$PI" hostname | tr -d '\r\n').local"
if [ "$(uname)" = Darwin ]; then
  bash make-icon.sh "$NAME" "$(cat pi/key)" "$HOME/Desktop/Boat.app" || exit 1
  echo "Done. Use the Boat icon on your Desktop from now on."
  open "$HOME/Desktop/Boat.app"
else
  echo "Done. Open this address once to pair your browser. Keep it private:"
  echo "  http://$NAME:8000/#$(cat pi/key)"
fi
