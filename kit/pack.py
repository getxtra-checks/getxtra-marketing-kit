#!/usr/bin/env python3
"""Lays one product's rendered set out as the store reads it (Marketing pack.json, owner 26 Dec 2026):
  instagram/<f>/pack.json, reel-NN.mp4 + reel-NN-cover.jpg + reel-NN-caption.txt, post-NN-K.jpg + post-NN-caption.txt
  yt-shorts/<f>/short-NN.mp4 + short-NN-cover.jpg + short-NN.txt
  youtube-videos/<f>/<f>.mp4 + thumbnail.png + youtube-metadata.txt (the pack's one YouTube video), and the second long
  video as <f>-02.mp4 + thumbnail-02.png + youtube-metadata-02.txt (pack item video-02, store 1.97.243+)
No Story items: a Story re-shares the account's Reel or post (owner's rule). Chapters come from the voice timelines.
Usage: python pack.py <content_module> <render_out_dir> <pack_dir>"""
import importlib, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "content"))
C = importlib.import_module(sys.argv[1])
OUT, PACK = sys.argv[2], sys.argv[3]
F = C.FOLDER
T = os.path.join(HERE, "texts", F)
items = json.load(open(os.path.join(T, "items.json"), encoding="utf-8"))
ig, ys, yv = (os.path.join(PACK, b, F) for b in ("instagram", "yt-shorts", "youtube-videos"))
for d in (ig, ys, yv):
    os.makedirs(d, exist_ok=True)
need = []


def cp(src, dst):
    if not os.path.isfile(src):
        need.append(src); return
    shutil.copyfile(src, dst)


def mmss(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"


def chapters(rid, scenes):
    tl = json.load(open(os.path.join(OUT, rid, "timeline.json")))["scenes"]
    names = {s["id"]: (s["no"] + " " if s["no"] and not s["no"][0].isdigit() else "") + s["name"] for s in scenes}
    out, last = [], None
    for s in tl:
        if last is None or s["start"] - last >= 10:
            out.append(f"{mmss(s['start'])} {names.get(s['id']) or 'Intro'}"); last = s["start"]
    return "\n".join(out)


def thumb(mp4, png, at):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", mp4, "-frames:v", "1", "-vf", "scale=1280:720", png], check=True)


pack, no = [], 1
# 1: the YouTube video
for k, L in enumerate(items["longs"]):
    rid = f"{F}-v2-{L['id']}"
    mp4 = os.path.join(OUT, rid, rid + ".mp4")
    dst = yv
    name = F if k == 0 else f"{F}-{k + 1:02d}"
    cp(mp4, os.path.join(dst, name + ".mp4"))
    if os.path.isfile(mp4):
        thumb(mp4, os.path.join(dst, "thumbnail.png" if k == 0 else f"thumbnail-{k + 1:02d}.png"), 2.4)
    y = L["youtube"]
    meta = (f"TITLE OPTIONS\n1. {L['title']}\n\nDESCRIPTION\n{y['description']}\n\n{chapters(rid, L['scenes'])}\n\n"
            f"Comment GETXTRA. Link in bio.\n\nTAGS\n{y['tags']}\n\nHASHTAGS\n{C.TAGS}\n\nTHUMBNAIL TEXT\n{y['thumbnail']}\n\nPINNED COMMENT\n{y['pinned']}\n")
    open(os.path.join(dst, "youtube-metadata.txt" if k == 0 else f"youtube-metadata-{k + 1:02d}.txt"), "w", encoding="utf-8").write(meta)
    if k > 0:
        continue  # the second video goes last in pack.json (video-02), after the posts
    pack.append(dict(no=no, key="video", kind="video", feature=L["feature"])); no += 1
# 2..: Shorts, Reels, posts
for s in items["shorts"]:
    rid = f"{F}-v2-{s['id']}"
    cp(os.path.join(OUT, rid, rid + ".mp4"), os.path.join(ys, s["id"] + ".mp4"))
    cp(os.path.join(OUT, rid, "cover.jpg"), os.path.join(ys, s["id"] + "-cover.jpg"))
    cp(os.path.join(T, s["id"] + ".txt"), os.path.join(ys, s["id"] + ".txt"))
    pack.append(dict(no=no, key=s["id"], kind="short", feature=s["feature"])); no += 1
for r in items["reels"]:
    rid = f"{F}-v2-{r['id']}"
    cp(os.path.join(OUT, rid, rid + ".mp4"), os.path.join(ig, r["id"] + ".mp4"))
    cp(os.path.join(OUT, rid, "cover.jpg"), os.path.join(ig, r["id"] + "-cover.jpg"))
    cp(os.path.join(T, r["id"] + "-caption.txt"), os.path.join(ig, r["id"] + "-caption.txt"))
    pack.append(dict(no=no, key=r["id"], kind="reel", feature=r["feature"])); no += 1
for p in items["posts"]:
    src = os.path.join(OUT, f"{F}-sc-{p['carousel']}")
    slides = sorted((f for f in os.listdir(src) if re.match(r"slide-\d+\.jpg$", f)), key=lambda f: int(re.findall(r"\d+", f)[0])) if os.path.isdir(src) else []
    if not slides:
        need.append(src)
    for i, f in enumerate(slides[:10], 1):
        cp(os.path.join(src, f), os.path.join(ig, f"{p['id']}-{i}.jpg"))
    cp(os.path.join(T, p["id"] + "-caption.txt"), os.path.join(ig, p["id"] + "-caption.txt"))
    pack.append(dict(no=no, key=p["id"], kind="post", feature=p["feature"])); no += 1
for k, L in enumerate(items["longs"][1:], 2):
    pack.append(dict(no=no, key=f"video-{k:02d}", kind="video", feature=L["feature"])); no += 1
# round 2 (reel-09.., post-09..): only the new items, added to the product's pack.json on GitHub when it is pushed
json.dump(dict(version=1, folder=F, items=pack), open(os.path.join(ig, "pack.json" if items.get("first", 1) == 1 else "pack-add.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
for b in ("instagram", "yt-shorts", "youtube-videos"):
    n = sum(len(fs) for _, _, fs in os.walk(os.path.join(PACK, b, F)))
    print(f"{b}/{F}: {n} files")
if need:
    print("MISSING:\n" + "\n".join(need)); sys.exit(1)
print(len(pack), "items in pack.json")
