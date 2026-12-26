# GetXTRA marketing kit

Templates and content that make each GetXTRA product's Reels, carousel posts, YouTube Shorts and long videos, in the
look of the instagram-carousel skill. GitHub Actions renders them (edge-tts voice, Playwright frames, ffmpeg) and
uploads each product's pack as an artifact. Nothing here is product code: only marketing words, the products' public
listing screenshots and logo marks. Fonts: Poppins (Google Fonts) and Hind (SIL OFL, `kit/stage/fonts`).

- `kit/content/<product>.py`: the words of one product (rules in `kit/content/BRIEF.md`, check with `kit/check_content.py`)
- `kit/mk.py`: stages, voice specs and texts from a content file
- `kit/pack.py`: the rendered files laid out as the store's Marketing reads them
