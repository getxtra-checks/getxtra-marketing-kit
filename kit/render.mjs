#!/usr/bin/env node
// Renders one item of the kit. Video: stage/<id>.html frame by frame (window.REEL.render(t)) with its voice timeline
// (window.TL, made by tts.py) into PNG frames. Slides: window.REEL.slide(i) for each slide into JPG files.
// A layout check runs on every item: text ([data-safe]) must stay inside the safe zone of its format.
// Usage: node render.mjs <id> <shots_dir> <out_dir>
import { chromium } from "playwright";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [id, shots, out] = process.argv.slice(2);
let FPS = Number(process.env.FPS || 30);
const tlPath = join(out, "timeline.json");
const TL = existsSync(tlPath) ? JSON.parse(await readFile(tlPath, "utf8")) : null;
await mkdir(out, { recursive: true });
const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
const probe = await browser.newPage();
await probe.goto(pathToFileURL(resolve(`stage/${id}.html`)).href + "?probe=1", { waitUntil: "load" });
const size = await probe.evaluate(() => window.REEL.SIZE || [1080, 1920]);
const SCALE = await probe.evaluate(() => window.REEL.SCALE || 1);
await probe.close();
const [W, H] = size;
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE });
page.on("pageerror", (e) => console.error("PAGEERROR", id, e.message));
page.on("console", (m) => { if (m.type() === "error") console.error("CONSOLE", id, m.text()); });
await page.addInitScript((tl) => { window.TL = tl; }, TL);
await page.goto(pathToFileURL(resolve(`stage/${id}.html`)).href + "?shots=" + encodeURIComponent(pathToFileURL(resolve(shots)).href), { waitUntil: "load" });
await page.evaluate(() => window.REEL.ready());
const settle = () => page.evaluate(() => Promise.all([...document.images].filter((im) => im.src && !im.complete).map((im) => im.decode().catch(() => {}))));

// safe zone: 9:16 = Instagram / Shorts buttons and caption; other formats = a plain margin
const OWN = await page.evaluate(() => window.REEL.ZONE || null);
const ZONE = OWN ? OWN : W <= 700 ? { top: 6, bottom: H - 6, left: 6, right: W - 6 } : (H > W * 1.5 ? { top: 120, bottom: 1536, left: 64, right: W - 128 } : { top: 48, bottom: H - 48, left: 48, right: W - 48 });
const checkAt = async (t, label) => page.evaluate(({ Z, label }) => {
  const out = [];
  for (const el of document.querySelectorAll("[data-safe]")) {
    if (!el.offsetParent && getComputedStyle(el).position !== "fixed") continue;
    if (getComputedStyle(el).display === "none" || parseFloat(getComputedStyle(el).opacity) === 0) continue;
    let hidden = false;
    for (let p = el; p; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.visibility === "hidden" || parseFloat(cs.opacity) === 0 || cs.display === "none") { hidden = true; break; } }
    if (hidden || !el.textContent.trim()) continue;
    const range = document.createRange(); range.selectNodeContents(el);
    let r = range.getBoundingClientRect();
    if (r.width === 0) continue;
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      if (getComputedStyle(p).overflow === "hidden") { const c = p.getBoundingClientRect();
        r = { top: Math.max(r.top, c.top), bottom: Math.min(r.bottom, c.bottom), left: Math.max(r.left, c.left), right: Math.min(r.right, c.right) };
        if (r.bottom - r.top < 2 || r.right - r.left < 2) { hidden = true; break; } }
    }
    if (hidden) continue;
    // content of another slide of a panorama is off the screen: not part of this picture
    if (r.right <= 0 || r.left >= window.innerWidth) continue;
    // a text's line box is taller than its letters: allow 18% of the font size above and below
    const fs = parseFloat(getComputedStyle(el).fontSize) * 0.18;
    if (r.top + fs < Z.top || r.bottom - fs > Z.bottom || r.left < Z.left - 1 || r.right > Z.right + 1)
      out.push(`${label} "${el.textContent.trim().slice(0, 34)}" at ${Math.round(r.left)},${Math.round(r.top)}-${Math.round(r.right)},${Math.round(r.bottom)}`);
  }
  return out;
}, { Z: ZONE, label });

const issues = [];
const kind = await page.evaluate(() => window.REEL.KIND || "video");
FPS = await page.evaluate((f) => window.REEL.FPS || f, FPS);
await writeFile(join(out, "fps.txt"), String(FPS));
if (kind === "slides") {
  const n = await page.evaluate(() => window.REEL.SLIDES);
  for (let i = 0; i < n; i++) {
    await page.evaluate((i) => window.REEL.slide(i), i); await settle();
    await page.screenshot({ path: join(out, `slide-${i + 1}.jpg`), type: "jpeg", quality: 92 });
    issues.push(...(await checkAt(0, `slide ${i + 1}`)));
  }
} else {
  const DURATION = await page.evaluate(() => window.REEL.DURATION);
  const SFX = await page.evaluate(() => window.REEL.SFX || []);
  await writeFile(join(out, "sfx.json"), JSON.stringify({ duration: DURATION, events: SFX }));
  await mkdir(join(out, "frames"), { recursive: true });
  const n = Math.round(DURATION * FPS);
  for (let i = 0; i < n; i++) {
    const t = i / FPS;
    await page.evaluate((t) => window.REEL.render(t), t); await settle();
    await page.screenshot({ path: join(out, "frames", String(i).padStart(5, "0") + ".jpg"), type: "jpeg", quality: 93 });
    if (i % Math.round(FPS / 4) === 0) issues.push(...(await checkAt(t, t.toFixed(2) + "s")));
    if (i % 300 === 0) console.log(`frame ${i}/${n}`);
  }
  const stills = await page.evaluate(() => window.REEL.STILLS || []);
  for (const [name, t] of [["cover", 0], ...stills]) {
    await page.evaluate((t) => window.REEL.render(t), t); await settle();
    await page.screenshot({ path: join(out, name + ".jpg"), type: "jpeg", quality: 90 });
  }
}
await writeFile(join(out, "qa.json"), JSON.stringify({ issues }, null, 1));
await browser.close();
console.log(issues.length ? "LAYOUT ISSUES:\n" + issues.slice(0, 40).join("\n") : `layout check ok (${id})`);
if (issues.length) process.exit(1);
