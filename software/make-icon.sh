#!/bin/bash
# make-icon.sh ADDRESS KEY FILE.app: builds the icon that finds the boat and opens its page
osacompile -o "$3" \
  -e "set boat to \"http://$1:8000/\"" \
  -e 'repeat 45 times' \
  -e 'try' \
  -e 'do shell script "/usr/bin/curl -s -m 2 -o /dev/null " & quoted form of boat' \
  -e "open location boat & \"#$2\"" \
  -e 'return' \
  -e 'end try' \
  -e 'delay 1' \
  -e 'end repeat' \
  -e 'display dialog "Could not find the boat. Check that the Pi is on and on the same Wi-Fi as this Mac, then try again." buttons {"OK"} default button 1 with title "Boat"'
