#!/usr/bin/env python3
"""Checks one kit/content/<module>.py against BRIEF.md before anything is rendered. Prints OK or the problems.
Usage: python3 kit/check_content.py <module>"""
import importlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "content"))
mod = sys.argv[1]
C = importlib.import_module(mod)
P = []
ACCOUNTS = ["ig-getxtra.store", "ig-getxtrascripts", "ig-kamleshchopra7611", "fb-code-primex", "fb-getxtra-store", "fb-getxtra-store-updatess",
            "fb-kamlesh-chopra", "fb-bhakti-bhavna"]
STYLES = ["editorial", "bold", "tweet", "bold", "showcase", "editorial", "tweet", "editorial"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF]")
words = lambda s: len(re.sub(r"<[^>]+>", "", str(s or "")).split())
plain = lambda s: re.sub(r"<[^>]+>", "", str(s or ""))
shots_dir = os.path.join(HERE, "listing", C.FOLDER)
SHOTS = {os.path.splitext(f)[0] for f in os.listdir(shots_dir) if f.endswith((".webp", ".png", ".jpg"))} if os.path.isdir(shots_dir) else set()


def need(cond, msg):
    if not cond:
        P.append(msg)


def text_ok(where, *vals):
    for v in vals:
        if v and EMOJI.search(str(v)):
            P.append(f"{where}: emoji in {str(v)[:40]!r}")


FIRST = getattr(C, "FIRST", 1)  # round 2: reel-09..16, post-09..16, no Shorts or long videos
for k in ["FOLDER", "NAME", "ACCENT", "ACCENT_BRIGHT", "MARK", "CTA_IG", "TAGS", "REELS", "POSTS", "SUBTITLE"] + (["CTA_YT", "SHORTS", "LONGS"] if FIRST == 1 else []):
    need(hasattr(C, k), f"missing {k}")
if P:
    print("\n".join(P)); sys.exit(1)
need(re.fullmatch(r"#[0-9a-fA-F]{6}", C.ACCENT or "") is not None, "ACCENT is not #rrggbb")
need(C.MARK in (f"brand/{C.FOLDER}/mark.svg", f"brand/{C.FOLDER}/mark.png"), "MARK must be brand/<folder>/mark.svg (or .png)")
need(os.path.isfile(os.path.join(HERE, "stage", C.MARK)), f"stage/{C.MARK} is missing")
need(len(C.TAGS.split()) <= 4 and "#GetXtra" in C.TAGS, "TAGS: at most 4, with #GetXtra")
SCENE = {"hero": ["heading"], "point": ["heading"], "checklist": ["heading", "items"], "numbers": ["big", "unit"], "compare": ["was", "now"], "cards": ["heading", "items"], "cta": ["heading"]}


def scenes(where, sc, n0, n1, cta):
    need(n0 <= len(sc) <= n1, f"{where}: {len(sc)} scenes (want {n0}-{n1})")
    ids = [s.get("id") for s in sc]
    need(len(ids) == len(set(ids)) and all(ids), f"{where}: scene ids missing or repeated")
    need(sc[-1] is cta, f"{where}: last scene must be the shared CTA")
    for s in sc[:-1]:
        t = s.get("type")
        need(t in SCENE, f"{where}/{s.get('id')}: unknown type {t}")
        for f in SCENE.get(t, []):
            need(s.get(f), f"{where}/{s.get('id')}: {t} needs {f}")
        need(s.get("say"), f"{where}/{s.get('id')}: no say")
        need(words(s.get("say")) <= 22, f"{where}/{s.get('id')}: say too long ({words(s.get('say'))} words)")
        need(words(s.get("heading")) <= 10, f"{where}/{s.get('id')}: heading too long")
        need(words(s.get("body")) <= 14, f"{where}/{s.get('id')}: body too long")
        for it in s.get("items") or []:
            if isinstance(it, (list, tuple)):
                need(len(it) == 2 and words(it[0]) <= 4 and words(it[1]) <= 6, f"{where}/{s.get('id')}: card item {it}")
            else:
                need(words(it) <= 6, f"{where}/{s.get('id')}: item too long {it!r}")
        text_ok(f"{where}/{s.get('id')}", s.get("heading"), s.get("body"), s.get("tagline"), s.get("say"), s.get("label"))


need(len(C.REELS) == 8, f"{len(C.REELS)} Reels (want 8)")
for i, r in enumerate(C.REELS):
    need(r.get("id") == f"reel-{i + FIRST:02d}", f"reel {i}: id must be reel-{i + FIRST:02d}")
    need(r.get("style") == STYLES[i], f"{r.get('id')}: style must be {STYLES[i]} (account {ACCOUNTS[i]})")
    need(r.get("feature") and words(r["feature"]) <= 9, f"{r.get('id')}: feature")
    scenes(r.get("id"), r.get("scenes", []), 6, 9, C.CTA_IG)
need(FIRST > 1 or len(C.SHORTS) == 2, "want 2 Shorts")
for i, s in enumerate(getattr(C, "SHORTS", [])):
    need(s.get("id") == f"short-{i + 1:02d}", f"short {i}: id")
    need(s.get("style") in ("editorial", "bold", "tweet", "showcase"), f"{s.get('id')}: style")
    need(s.get("title") and len(s["title"]) <= 100 and "#shorts" in s["title"], f"{s.get('id')}: title ≤100 chars with #shorts")
    scenes(s.get("id"), s.get("scenes", []), 4, 6, C.CTA_YT)
need(FIRST > 1 or [L.get("id") for L in C.LONGS] == ["video", "video-install"], "LONGS must be [video, video-install]")
for L in getattr(C, "LONGS", []):
    sc = L.get("scenes", [])
    need(L.get("file") in (C.FOLDER, C.FOLDER + "-install"), f"{L.get('id')}: file")
    need(L.get("title") and len(L["title"]) <= 100, f"{L.get('id')}: title ≤100 chars")
    y = L.get("youtube") or {}
    need(all(y.get(k) for k in ("description", "tags", "thumbnail", "pinned")), f"{L.get('id')}: youtube needs description, tags, thumbnail, pinned")
    lo, hi = (16, 24) if L["id"] == "video" else (9, 14)
    need(lo <= len(sc) <= hi, f"{L['id']}: {len(sc)} chapters (want {lo}-{hi})")
    need(sc and sc[0].get("type") == "title" and sc[-1].get("type") == "end", f"{L['id']}: first title, last end")
    ids = [s.get("id") for s in sc]
    need(len(ids) == len(set(ids)) and all(ids), f"{L['id']}: chapter ids")
    used = {}
    for s in sc:
        need(s.get("say") and s.get("heading"), f"{L['id']}/{s.get('id')}: say and heading")
        text_ok(f"{L['id']}/{s.get('id')}", s.get("heading"), s.get("say"), s.get("tagline"), *(s.get("points") or []))
        if s.get("type") in (None, "screen"):
            sh = s.get("shot")
            need(sh in SHOTS, f"{L['id']}/{s.get('id')}: shot {sh!r} is not a listing screenshot")
            used[sh] = used.get(sh, 0) + 1
            need(2 <= len(s.get("points") or []) <= 3, f"{L['id']}/{s.get('id')}: 2-3 points")
            if L["id"] == "video-install":
                need(re.search(r"sign-in|login|dashboard", str(sh)) is not None, f"video-install/{s.get('id')}: only sign-in or dashboard screens")
    need(all(n <= 2 for n in used.values()), f"{L['id']}: a screenshot used more than twice")
need(len(C.POSTS) == 8, f"{len(C.POSTS)} posts (want 8)")
for i, p in enumerate(C.POSTS):
    w = f"post-{i + FIRST:02d}"
    need(p.get("account") == ACCOUNTS[i], f"{w}: account must be {ACCOUNTS[i]}")
    need(p.get("feature") and p.get("caption"), f"{w}: feature and caption")
    sl = p.get("slides", [])
    need(len(sl) == 7 and sl[0].get("type") == "hero" and sl[-1].get("type") == "cta", f"{w}: 7 slides, hero first, cta last")
    for j, s in enumerate(sl):
        need(s.get("type") in ("hero", "point", "checklist", "cards", "cta"), f"{w}/slide {j + 1}: type")
        need(words(s.get("heading")) <= 9, f"{w}/slide {j + 1}: heading too long")
        need(words(s.get("body")) <= 24, f"{w}/slide {j + 1}: body too long")
        if s.get("type") == "cta":
            need(all(s.get(k) for k in ("heading", "q", "hq", "save", "small")), f"{w}: cta needs heading, q, hq, save, small")
        if s.get("type") == "cards":
            need(words(s.get("heading")) <= 5, f"{w}/slide {j + 1}: a cards heading has at most 5 words (3 cards must fit)")
        if s.get("type") in ("checklist", "cards"):
            need(3 <= len(s.get("items") or []) <= 4, f"{w}/slide {j + 1}: 3-4 items")
        text_ok(f"{w}/slide {j + 1}", s.get("heading"), s.get("body"), s.get("tagline"), s.get("pill"))
    text_ok(w, p.get("caption"))
    need("http" not in p.get("caption", "") and "getxtra.in" not in p.get("caption", "").lower(), f"{w}: no address in the caption")
heads = [plain(s.get("heading")) for p in C.POSTS for s in p.get("slides", []) if s.get("type") != "cta"]
need(len(heads) == len(set(heads)), "posts: two slides have the same heading (each post needs its own slides)")
hooks = [plain(r["scenes"][0].get("heading")) for r in C.REELS]
need(len(hooks) == len(set(hooks)), "Reels: two hooks are the same")
R1NAME = getattr(C, "ROUND1", mod.replace("_r2", ""))
if FIRST > 1 and R1NAME:
    # round 2: no hook, feature or slide heading may repeat the first round's (kit/content/<module>.py)
    R1 = importlib.import_module(R1NAME)
    old = {plain(r["scenes"][0].get("heading")).lower() for r in R1.REELS} | {str(r.get("feature", "")).lower() for r in R1.REELS} \
        | {plain(s.get("heading")).lower() for p in R1.POSTS for s in p.get("slides", []) if s.get("type") != "cta"} | {str(p.get("feature", "")).lower() for p in R1.POSTS}
    for r in C.REELS:
        need(plain(r["scenes"][0].get("heading")).lower() not in old and str(r.get("feature", "")).lower() not in old, f"{r['id']}: hook or feature repeats the first round")
    for i, p in enumerate(C.POSTS):
        same = [plain(s.get("heading")) for s in p.get("slides", []) if s.get("type") != "cta" and plain(s.get("heading")).lower() in old]
        need(not same and str(p.get("feature", "")).lower() not in old, f"post-{i + FIRST:02d}: repeats the first round {same[:2]}")
print("\n".join(P) if P else f"OK {mod}: 8 Reels" + (", 2 Shorts, 2 long videos" if FIRST == 1 else f" (reel-{FIRST:02d}..)") + ", 8 posts")
sys.exit(1 if P else 0)
