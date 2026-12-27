# Writing one product's content file (kit/content/<module>.py)

Owner's rules (GetXTRA marketing, 26 Dec 2026). Breaking one is a failed file.

1. **Facts only from the product's own README.md, how-install.md and CHANGELOG.md** (given to you as paths). No number,
   feature, price, integration or claim that is not written there. If unsure, leave it out.
2. Every item has its **own concept**: no two Reels with the same angle, no two posts with the same slides, no copied lines.
3. On screen: short English, with a Hindi line (Devanagari) where it helps (tagline, pill, hq). Voice (`say`): natural
   Hindi in Devanagari; English tech words written in Devanagari the way they are spoken (e.g. "पी एच पी", "व्हाट्सऐप",
   "डैशबोर्ड"). The voice is edge-tts hi-IN-MadhurNeural.
4. Reels and Shorts: **no handle, no product name card, no logo, no label/watermark** (the template has none; do not
   write the account name in a scene). The last scene is the shared CTA (`CTA_IG` for Reels, `CTA_YT` for Shorts).
5. Captions (RULE 23): no store address, no demo link, no price, no emoji. End with the CTA line the generator adds.
   At most 4 hashtags in `TAGS` (the first is the product's own, e.g. #ChatBox, and #GetXtra is one of them).
6. Length: a Reel 6–8 scenes, ~25–40 s; each `say` at most ~16 words. A Short 4–5 scenes. On-screen text short:
   Reel/Short heading ≤ 8 words, body ≤ 12 words, checklist items ≤ 5 words, cards `[title ≤ 3 words, line ≤ 5 words]`.
7. Long videos (16:9, real screens allowed here):
   - `video` (features): 16–22 chapters. Chapter 1 `type="title"`, last `type="end"`, the rest are screens with
     `shot=` one of the product's **listing screenshots** (the file name without `.webp`, from the list given to you;
     each used at most twice), `heading` ≤ 4 words, 2–3 `points` ≤ 7 words each, `say` 1–3 sentences, `min` 8–13 seconds.
     A phone screenshot (`*phone*`) gets `phone=True`. `no="01"` … numbering.
   - `video-install` (how to install): 9–13 chapters from how-install.md, in its order. Steps without a screenshot are
     `type="title"` chapters (label = the step, heading = what to do, tagline = the detail); only the sign-in and the
     dashboard screenshots may be used, at the end ("Ready", "First day"). Keep the real paths/commands from the guide.
8. Posts: 8 carousels, one per account (order fixed below), each 7 slides: `hero`, 4–5 of `point`/`checklist`/`cards`,
   and a final `cta`. Slide types:
   - hero: `label`, `heading` (≤ 8 words), `tagline` (Hindi)
   - point: `label` ("01 · Topic"), `heading` (≤ 7 words), `body` (≤ 22 words), optional `pill` (Hindi, ≤ 5 words)
   - checklist: `label`, `heading`, `items` (3–4, ≤ 6 words each)
   - cards: `label`, `heading`, `items` = 3 `[title, line]`
   - cta: `heading` (HTML allowed: one `<span class='hl'>word</span>`), `q`, `hq` (Hindi), `save` = "Comment GETXTRA",
     `small` = "लिंक बायो में है · Save & share"
   Each post: `account`, `feature` (≤ 8 words), `caption` (2–4 lines: an English hook, a Hindi line, one sentence, "Swipe →"), `slides`.

Account order and the look of each (the same for Reels: reel-01 is for the first account, and so on):

| # | account key | style | sub (under the name on carousels) |
|---|---|---|---|
| 1 | ig-getxtra.store | editorial | a 2–4 word subtitle of the product |
| 2 | ig-getxtrascripts | bold | GetXTRA Scripts |
| 3 | ig-kamleshchopra7611 | tweet | Kamlesh Chopra |
| 4 | fb-code-primex | bold | Code Primex |
| 5 | fb-getxtra-store | showcase | Getxtra store |
| 6 | fb-getxtra-store-updatess | editorial | Store Updates |
| 7 | fb-kamlesh-chopra | tweet | Kamlesh Chopra |
| 8 | fb-bhakti-bhavna | editorial | a Hindi word for the product's world |

Angles that suit each account (pick concepts accordingly, all different): 1 the everyday problem solved; 2 for developers
(stack, hosting, install, security); 3 first person, one user's day; 4 myth vs fact; 5 every part of it as cards;
6 what is new in this version (from CHANGELOG); 7 the product in numbers (numbers from the README only); 8 calm, trust,
for the people the product serves.

Reel scene types: `hero` (label, heading, tagline), `point` (label, heading, body), `checklist` (label, heading, items),
`numbers` (label, big, unit, body: `big` is the number text, e.g. "24/7" only if the README says it), `compare` (was, now:
a myth and the fact), `cards` (label, heading, items [[title, line] × 3]). Every scene has a unique `id` within its item.

Copy the structure of `kit/content/school_erp.py` exactly (names: FOLDER, NAME, ACCENT, ACCENT_BRIGHT, MARK, CTA_IG,
CTA_YT, TAGS, REELS, SHORTS, LONGS with `youtube=dict(...)`, POSTS, and SUBTITLE). `MARK` is "brand/<folder>/mark.svg".
Then run `python3 kit/check_content.py <module>` until it prints OK.

Also set `SUBTITLE_HI` (a 1–3 word Hindi subtitle, used on the भक्ति भावना carousel). `CTA_IG` and `CTA_YT` are copied
from school_erp.py with only the Hindi `hq` line made to fit the product (keep "GETXTRA" and "link in bio").
`MARK` file is already in place at kit/stage/brand/<folder>/mark.svg. The listing screenshots are kit/listing/<folder>/*.webp.

## Round 2 (owner, 27 Dec 2026: new Reels and Posts for after February) — kit/content/<module>_r2.py

- File `kit/content/<module>_r2.py`. Start with `from <module> import FOLDER, NAME, SUBTITLE, SUBTITLE_HI, MARK, ACCENT, ACCENT_BRIGHT, CTA_IG, TAGS`
  (School ERP has no round-1 module: write those constants yourself and set `ROUND1 = None`), then `FIRST = 9`.
- `REELS`: 8, ids `reel-09` … `reel-16`, the same account order and styles as round 1 (reel-09 = account 1 editorial … reel-16 =
  account 8 editorial). `POSTS`: 8, accounts in the same order (they become post-09 … post-16). No SHORTS, no LONGS.
- Every hook, feature and slide heading is NEW: read the round-1 file and do not repeat its concepts, hooks, features or
  headings (check_content.py refuses a repeat). Same facts rule: only the README / how-install / CHANGELOG.
- Round-2 angles per account (all different from round 1): 1 before/after of one daily task; 2 one module explained for a
  developer (files, settings, how it is extended); 3 a first-person "5 things I check every morning"; 4 the questions buyers
  ask, answered; 5 a tour of one screen at a time; 6 tips and shortcuts most users miss; 7 a checklist "before you choose
  software for X"; 8 calm, people-first: how it helps staff and families (Hindi-first).
- Check with `python3 kit/check_content.py <module>_r2` until it prints OK.
