"""Runs the motors. Separate from the server so motors stop even if it dies.

Reads lines of "left right" (percent). Stops the motors if no line arrives for
TIMEOUT seconds, or as soon as the server goes away.
"""
import os
import select
import signal
import subprocess
import sys
import time

LEFT, RIGHT = 19, 24  # GPIO numbers: physical pins 35 and 18
LEFT_DIRECTION = -1    # 1 or -1. Change the sign if a motor pushes the wrong way
RIGHT_DIRECTION = -1
HARD_MAX = 100        # percent. Nothing can go past this
TIMEOUT = 0.7         # seconds without a command before stopping
TICK = 0.05
RAMP = 2              # biggest speed-up per tick
SIM = "--sim" in sys.argv

# Only the server closing our input should end us, so we always get to stop
for sig in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
    signal.signal(sig, signal.SIG_IGN)


def send(left, right):
    if SIM:
        return
    subprocess.run(
        ["pigs", "s", str(LEFT), str(int(1500 + left * 5 * LEFT_DIRECTION)),
         "s", str(RIGHT), str(int(1500 + right * 5 * RIGHT_DIRECTION))],
        check=True, timeout=1, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def next_speed(current, target):
    """Speed up gradually, but slow down or stop right away."""
    if target == 0 or current * target < 0:
        return 0
    if abs(target) <= abs(current):
        return target
    step = min(RAMP, abs(target) - abs(current))
    return current + step if target > 0 else current - step


def clamp(value):
    return max(-HARD_MAX, min(HARD_MAX, value))


def report(text):
    try:
        print(text, flush=True)
    except OSError:
        pass


def main():
    speed, target = [0, 0], [0, 0]
    last_command = last_sent = 0
    buffer, running, healthy = b"", True, None
    while running:
        ready, _, _ = select.select([0], [], [], TICK)
        if ready:
            data = os.read(0, 4096)
            if not data:
                running = False
            *lines, buffer = (buffer + data).split(b"\n")
            if lines:
                try:
                    left, right = map(float, lines[-1].split())
                    target = [clamp(left), clamp(right)]
                    last_command = time.monotonic()
                except ValueError:
                    target = [0, 0]
        now = time.monotonic()
        if not running or now - last_command > TIMEOUT:
            target = [0, 0]
        if now - last_sent < TICK and any(target):
            continue
        new = [next_speed(s, t) for s, t in zip(speed, target)]
        if new != speed or now - last_sent > 0.5 or not running:
            try:
                send(*new)
                ok = True
            except (OSError, subprocess.SubprocessError):
                ok = False
            last_sent = now
            if new != speed or ok != healthy:
                report(f"{'ok' if ok else 'error'} {new[0]:.0f} {new[1]:.0f}")
            speed, healthy = new, ok
    for _ in range(3):  # make sure the final stop gets through
        try:
            send(0, 0)
            break
        except (OSError, subprocess.SubprocessError):
            time.sleep(0.1)


main()
