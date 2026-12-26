#!/usr/bin/env python3
"""Sound effects only (no voice, no music): the owner adds a trending track in the Instagram / YouTube app.
Reads out/sfx.json ({duration, events: [[t, kind]]}) and writes out/sfx.wav (48 kHz mono). Stdlib only."""
import json, math, random, struct, sys, wave

out = sys.argv[1]
spec = json.load(open(f"{out}/sfx.json"))
SR = 48000
buf = [0.0] * int(SR * (spec["duration"] + 0.5))
random.seed(7)


def add(t0, length, fn, gain):
    s = int(t0 * SR)
    for i in range(int(length * SR)):
        if s + i < len(buf):
            buf[s + i] += gain * fn(i / SR)


def env(t, a, d):
    return min(1.0, t / a) * math.exp(-t / d)


SOUNDS = {
    # message bubble: short rising blip
    "pop": (0.12, lambda t: env(t, 0.004, 0.03) * math.sin(2 * math.pi * (620 + 2600 * t) * t), 0.45),
    # notification: two soft bell partials
    "ding": (0.9, lambda t: env(t, 0.003, 0.25) * (math.sin(2 * math.pi * 1318 * t) + 0.5 * math.sin(2 * math.pi * 1976 * t)), 0.35),
    # stamp: low thump
    "thud": (0.3, lambda t: env(t, 0.002, 0.07) * math.sin(2 * math.pi * (110 - 60 * t) * t), 0.8),
    # transition: filtered noise sweep
    "whoosh": (0.35, None, 0.22),
    "tick": (0.05, lambda t: env(t, 0.001, 0.008) * math.sin(2 * math.pi * 2400 * t), 0.35),
    "click": (0.08, lambda t: env(t, 0.001, 0.015) * math.sin(2 * math.pi * 900 * t), 0.6),
}

for t0, kind in spec["events"]:
    length, fn, gain = SOUNDS[kind]
    if kind == "whoosh":
        y, n = 0.0, int(length * SR)
        s = int(t0 * SR)
        for i in range(n):
            x = i / n
            a = 0.02 + 0.25 * math.sin(math.pi * x)  # one-pole low-pass, opens then closes
            y += a * (random.uniform(-1, 1) - y)
            if s + i < len(buf):
                buf[s + i] += gain * 3 * y * math.sin(math.pi * x)
    else:
        add(t0, length, fn, gain)

peak = max(1e-9, max(abs(v) for v in buf))
k = 0.7 / peak
with wave.open(f"{out}/sfx.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v * k)) * 32767)) for v in buf))
print("sfx.wav", len(buf) / SR, "s")
