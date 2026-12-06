#!/usr/bin/python3 -I
# Persistent virtual keyboard for "wake on lid open".
# Created ONCE at boot so COSMIC already knows about it.
# When this process receives SIGUSR1 (sent by lid-cool.sh on lid open) it
# taps Shift several times over ~10 seconds (resume from suspend takes ~4 s here). The first tap often lands while
# the machine is still resuming from suspend and the compositor ignores it,
# so we keep tapping until it has surely come back. Extra taps on an
# already-awake screen do nothing.
import fcntl, os, signal, struct, time

EV_SYN, EV_KEY, KEY_LEFTSHIFT = 0, 1, 42
UI_SET_EVBIT, UI_SET_KEYBIT = 0x40045564, 0x40045565
UI_DEV_CREATE = 0x5501

# Seconds after the lid opens at which to tap Shift.
TAP_TIMES = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.5, 10.0)

fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
fcntl.ioctl(fd, UI_SET_KEYBIT, KEY_LEFTSHIFT)
# Device description: name, bus/vendor/product/version, unused axis tables.
os.write(fd, struct.pack("80sHHHHi", b"lid-wake", 3, 1, 1, 1, 0) + bytes(4 * 64 * 4))
fcntl.ioctl(fd, UI_DEV_CREATE)

def emit(etype, code, value):
    os.write(fd, struct.pack("llHHi", 0, 0, etype, code, value))

def tap():
    # Press then release Shift.
    for value in (1, 0):
        emit(EV_KEY, KEY_LEFTSHIFT, value)
        emit(EV_SYN, 0, 0)
        time.sleep(0.03)

requested = False
def on_signal(*_):
    # Just note the request; the main loop does the work.
    global requested
    requested = True

signal.signal(signal.SIGUSR1, on_signal)
while True:
    signal.pause()                      # sleep until a signal arrives
    while requested:
        requested = False
        start = time.monotonic()
        for t in TAP_TIMES:
            delay = start + t - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            tap()
