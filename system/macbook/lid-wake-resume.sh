#!/bin/sh
# systemd runs this before and after every suspend. After resume, tell the
# lid-wake daemon to start tapping Shift so the screen comes on by itself.
[ "$1" = "post" ] && systemctl kill -s USR1 lid-wake.service
exit 0
