#!/usr/bin/env python3
"""Voice for one video: edge-tts hi-IN-MadhurNeural (free, the Marketing v3 voice), one clip per scene.
Usage: python tts.py <spec.json> <out_dir>
spec: {"id", "voice": {"name", "rate"}, "lead", "gap", "tail", "scenes": [{"id", "say", "min"?}]}
Writes <out>/voice.wav (48 kHz mono) and <out>/timeline.json {"total", "scenes": [{"id", "start", "dur", "voice_at", "voice_dur"}]}.
A scene lasts lead + its speech + gap (at least "min" seconds); the last one gets the tail as well."""
import asyncio, json, os, random, subprocess, sys, wave

import edge_tts

spec = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
os.makedirs(f"{out}/aud", exist_ok=True)
v = spec.get("voice", {})
VOICE, RATE = v.get("name", "hi-IN-MadhurNeural"), v.get("rate", "+8%")
LEAD, GAP, TAIL = spec.get("lead", 0.25), spec.get("gap", 0.3), spec.get("tail", 1.2)
SR = 48000


async def speak(text, path):
    # the free service drops requests when many runners ask at once (close code 1006): wait longer each time
    for attempt in range(9):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
            if os.path.getsize(path) > 0:
                await asyncio.sleep(0.6)
                return
        except Exception as e:
            print("tts retry", attempt + 1, str(e)[:90])
        await asyncio.sleep(min(90, 4 * 2 ** attempt) + random.uniform(0, 4))
    raise SystemExit(f"edge-tts failed for: {text[:40]}")


def to_wav(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", str(SR), dst], check=True)
    with wave.open(dst) as w:
        return w.getnframes() / SR


clips, t = [], 0.0
for i, s in enumerate(spec["scenes"]):
    say = s.get("say", "").strip()
    dur_voice = 0.0
    if say:
        mp3, wav = f"{out}/aud/{i:02d}.mp3", f"{out}/aud/{i:02d}.wav"
        asyncio.run(speak(say, mp3))
        dur_voice = to_wav(mp3, wav)
        clips.append((t + LEAD, wav))
    dur = max(s.get("min", 0.0), LEAD + dur_voice + GAP)
    if i == len(spec["scenes"]) - 1:
        dur += TAIL
    s_out = {"id": s["id"], "start": round(t, 3), "dur": round(dur, 3), "voice_at": round(t + LEAD, 3), "voice_dur": round(dur_voice, 3)}
    spec["scenes"][i]["_tl"] = s_out
    t += dur

total = round(t, 3)
buf = bytearray(int(total * SR) * 2)
for at, wav in clips:
    with wave.open(wav) as w:
        data = w.readframes(w.getnframes())
    o = int(at * SR) * 2
    buf[o:o + len(data)] = data[: max(0, len(buf) - o)]
with wave.open(f"{out}/voice.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(buf))
json.dump({"total": total, "scenes": [s["_tl"] for s in spec["scenes"]]}, open(f"{out}/timeline.json", "w"), indent=1)
print(spec["id"], "total", total, "s,", len(clips), "clips")
