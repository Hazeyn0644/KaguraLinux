#!/bin/sh
if [ "$(tty 2>/dev/null)" = "/dev/tty1" ] && [ -d /run/live/medium ] && [ -x /usr/bin/kagura-netsetup-tui ]; then
  exec /usr/bin/kagura-netsetup-tui
fi
