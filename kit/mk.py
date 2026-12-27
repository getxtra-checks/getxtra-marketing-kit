#!/usr/bin/env python3
"""The skill-look set of one product (owner, 26 Dec 2026): from kit/content/<product>.py it writes
  stage/<f>-v2-<id>.html  (sr.tpl.html for Reels and Shorts, lv.tpl.html for the long videos)
  specs/<f>-v2-<id>.json  (the voice, edge-tts hi-IN-MadhurNeural, for tts.py)
  RUN                     (the 8 account carousels already accepted + every video)
  texts/<f>/...           (captions, Short texts, YouTube metadata without chapters; pack.py adds the chapters)
Usage: python mk.py school_erp"""
import importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "content"))
C = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "school_erp")
for d in ("stage", "specs", "texts", "groups"):
    os.makedirs(os.path.join(HERE, d), exist_ok=True)
F = C.FOLDER
# round 2 (owner, 27 Dec 2026: "ha sabhi ke liye bana do"): reel-09..16 and post-09..16, the same accounts in the same order
FIRST = getattr(C, "FIRST", 1)
TAG = "" if FIRST == 1 else f"-r{(FIRST - 1) // 8 + 1}"
SR = open(os.path.join(HERE, "sr.tpl.html"), encoding="utf-8").read()
LV = open(os.path.join(HERE, "lv.tpl.html"), encoding="utf-8").read()
CAROUSELS = ["ig-getxtra.store", "ig-getxtrascripts", "ig-kamleshchopra7611", "fb-code-primex", "fb-getxtra-store", "fb-getxtra-store-updatess",
             "fb-kamlesh-chopra", "fb-bhakti-bhavna"]
plain = lambda h: re.sub(r"<[^>]+>", "", h or "").strip()


def stage(tpl, sid, spec):
    html = tpl.replace("__SPEC__", json.dumps(spec, ensure_ascii=False))
    open(os.path.join(HERE, "stage", sid + ".html"), "w", encoding="utf-8").write(html)


def voice(sid, scenes, rate, lead, gap, tail):
    spec = {"id": sid, "voice": {"name": "hi-IN-MadhurNeural", "rate": rate}, "lead": lead, "gap": gap, "tail": tail,
            "scenes": [{k: v for k, v in dict(id=s["id"], say=s.get("say", ""), min=s.get("min", 0)).items() if v != 0} for s in scenes]}
    json.dump(spec, open(os.path.join(HERE, "specs", sid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def text(path, body):
    full = os.path.join(HERE, "texts", F, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(body.strip() + "\n")


SC = open(os.path.join(HERE, "sc.tpl.html"), encoding="utf-8").read()
MARK = getattr(C, "MARK", "brand/mark.svg")
HANDLES = {"ig-getxtra.store": "@getxtra.store", "ig-getxtrascripts": "@getxtrascripts", "ig-kamleshchopra7611": "@kamleshchopra7611",
           "fb-code-primex": "Code Primex", "fb-getxtra-store": "Getxtra store", "fb-getxtra-store-updatess": "Getxtra Updates",
           "fb-kamlesh-chopra": "Kamlesh Chopra", "fb-bhakti-bhavna": "भक्ति भावना"}
SUBS = {"ig-getxtrascripts": "GetXTRA Scripts", "ig-kamleshchopra7611": "Kamlesh Chopra", "fb-code-primex": "Code Primex", "fb-getxtra-store": "Getxtra store",
        "fb-getxtra-store-updatess": "Store Updates", "fb-kamlesh-chopra": "Kamlesh Chopra"}
STYLES = dict(zip(CAROUSELS, ["editorial", "bold", "tweet", "bold", "showcase", "editorial", "tweet", "editorial"]))
for p in getattr(C, "POSTS", []):
    acc = p["account"]
    sub = SUBS.get(acc) or (C.SUBTITLE if acc == "ig-getxtra.store" else getattr(C, "SUBTITLE_HI", C.SUBTITLE))
    stage(SC, f"{F}-sc{TAG}-{acc}", dict(style=STYLES[acc], accent=C.ACCENT, handle=HANDLES[acc], name=C.NAME, sub=sub, mark=MARK, slides=p["slides"]))
run = [f"{F}-sc{TAG}-{c}" for c in CAROUSELS]
for it in C.REELS + getattr(C, "SHORTS", []):
    sid = f"{F}-v2-{it['id']}"
    stage(SR, sid, dict(style=it["style"], accent=C.ACCENT, accentBright=C.ACCENT_BRIGHT, mark=MARK, scenes=it["scenes"]))
    voice(sid, it["scenes"], "+12%", 0.15, 0.2, 0.8)
    run.append(sid)
for it in getattr(C, "LONGS", []):
    sid = f"{F}-v2-{it['id']}"
    scenes = [dict(s, type=s.get("type", "screen")) for s in it["scenes"]]
    stage(LV, sid, dict(accent=C.ACCENT, name=C.NAME, mark=MARK, scenes=scenes))
    voice(sid, scenes, "+5%", 0.35, 0.6, 1.5)
    run.append(sid)
open(os.path.join(HERE, "RUN"), "w").write("\n".join(run) + "\n")
reels = [f"{F}-v2-{it['id']}" for it in C.REELS]
groups = {"carousels": run[:8], "reels-a": reels[:4], "reels-b": reels[4:] + [f"{F}-v2-{it['id']}" for it in getattr(C, "SHORTS", [])]}
for it in getattr(C, "LONGS", []):
    groups[it["id"]] = [f"{F}-v2-{it['id']}"]
os.makedirs(os.path.join(HERE, "groups"), exist_ok=True)
json.dump(groups, open(os.path.join(HERE, "groups", F + ".json"), "w"), indent=1)
json.dump(groups, open(os.path.join(HERE, "groups.json"), "w"), indent=1)

# ---- words: a Reel caption is its own hook, two of its own lines and the CTA; at most 4 hashtags (RULE 23)
for it in C.REELS:
    sc = it["scenes"]
    hook = plain(sc[0]["heading"])
    sub = sc[0].get("tagline") or sc[0].get("say", "")
    lines = [plain(s.get("heading") or s.get("now") or f"{s.get('big')} {s.get('unit')}") for s in sc[1:-1]][:3]
    cap = f"{hook}\n{sub}\n\n" + "\n".join("• " + l for l in lines if l) + f"\n\nComment GETXTRA and get the link. Link in bio.\n\n{C.TAGS}"
    text(f"{it['id']}-caption.txt", cap)
for it in getattr(C, "SHORTS", []):
    sc = it["scenes"]
    desc = plain(sc[0]["heading"]) + "\n\n" + "\n".join("• " + plain(s.get("heading", "")).rstrip(".") + (": " + ", ".join(s["items"]) if s.get("items") and isinstance(s["items"][0], str) else "") for s in sc[1:-1]) \
        + "\n\nComment GETXTRA. Link in bio.\n#shorts " + " ".join(C.TAGS.split()[:2]) + (" #GetXtra" if "#GetXtra" not in C.TAGS.split()[:2] else "")
    text(f"{it['id']}.txt", f"TITLE: {it['title']}\nDESCRIPTION:\n{desc}")
POST_CAPTIONS = getattr(C, "POST_CAPTIONS", None) or [p["caption"] for p in C.POSTS]
POST_FEATURES = getattr(C, "POST_FEATURES", None) or [p["feature"] for p in C.POSTS]
for i, cap in enumerate(POST_CAPTIONS, FIRST):
    text(f"post-{i:02d}-caption.txt", cap + f"\n\nComment GETXTRA and get the link. Link in bio.\n\n{C.TAGS}")
json.dump({"longs": [dict(id=it["id"], file=it["file"], title=it["title"], feature=it["feature"], scenes=[dict(id=s["id"], name=plain(s.get("heading", "")), no=s.get("no", "")) for s in it["scenes"]],
                          youtube=it.get("youtube", {})) for it in getattr(C, "LONGS", [])],
           "reels": [dict(id=it["id"], feature=it["feature"]) for it in C.REELS], "shorts": [dict(id=it["id"], feature=it["feature"]) for it in getattr(C, "SHORTS", [])],
           "posts": [dict(id=f"post-{i:02d}", carousel=TAG.lstrip("-") + ("-" if TAG else "") + c, feature=POST_FEATURES[i - FIRST]) for i, c in enumerate(CAROUSELS, FIRST)], "first": FIRST},
          open(os.path.join(HERE, "texts", F, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(run), "items in RUN")
