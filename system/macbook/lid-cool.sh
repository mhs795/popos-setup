#!/bin/sh
# Lid shut: the display blocks the hinge vent, so cap the CPU to keep heat down.
# Lid open: wake the screen first, then lift the caps.
P=/sys/devices/system/cpu/intel_pstate
if grep -q closed /proc/acpi/button/lid/*/state; then
    echo 1   > $P/no_turbo       # no turbo boost (3.1 GHz -> 2.7 GHz base)
    echo 40  > $P/max_perf_pct   # cap at 40% of max clock (~1.2 GHz)
else
    # Wake first so the screen starts coming up straight away.
    # Persistent daemon if running, otherwise the old one-shot script.
    if systemctl is-active --quiet lid-wake.service; then
        systemctl kill -s USR1 lid-wake.service
    else
        /usr/local/bin/lid-wake.py
    fi
    echo 0   > $P/no_turbo       # turbo back on
    echo 100 > $P/max_perf_pct   # no cap
fi
