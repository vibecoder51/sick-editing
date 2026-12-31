#!/usr/bin/env node
// render.js: Props v2 — render one HTML/CSS/GSAP prop to transparent RGBA PNG frames (+ optional ProRes 4444).
//
// Each prop is ONE html file in this folder (e.g. boarding_pass_real.html). It loads lib/props.css + lib/props.js +
// vendor/gsap.min.js and defines   window.PROP = { size:[1080,1920], dur: 4.0, params:{...defaults}, build(tl, P, U) }.
// build() fills a PAUSED gsap timeline; we render frame f by tl.seek(f / fps) => deterministic, no real clock involved.
// U.cam = {x, y, r, z, flash} is a "camera" the prop animates (stamp slam shake, impact flash). It is NOT applied here:
// it is written per frame to meta.json and comp.py applies it to footage + prop together (the whole picture shakes).
//
// Safety: the page is served from the fake origin http://prop.local/ (files from this folder, ../fonts, vendor/).
// EVERY other request is aborted and listed in meta.json "blocked". Math.random is seeded. Fonts are local OFL files.
//
// Usage:
//   node render.js --prop boarding_pass_real --out DIR [--fps 30] [--dur S] [--seed 7] [--set key=value ...]
//                  [--params file.json] [--prores out.mov] [--still t1,t2  (PNG stills only)] [--bg '#556']
//                  [--dir DIR  (page folder, e.g. ../props_v3/tip_jar; lib/ and vendor/ still come from this folder)]
// Output: DIR/f0000.png ... (1080x1920 RGBA), DIR/meta.json {prop, fps, frames, params, cam:[[x,y,r,z,flash],...], blocked}
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
let playwright;
try { playwright = require('playwright'); } catch { playwright = require('/opt/node-tools/node_modules/playwright'); }

const HERE = __dirname;
const FONTS = path.join(HERE, '..', 'fonts');
const GSAP = process.env.GSAP_JS || path.join(HERE, 'vendor', 'gsap.min.js');

const argv = process.argv.slice(2);
const opt = { fps: 30, seed: 7, set: {} };
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--set') { const [k, ...v] = argv[++i].split('='); opt.set[k] = v.join('='); }
  else if (a.startsWith('--')) { opt[a.slice(2)] = argv[++i]; }
}
if (!opt.prop) { console.error('need --prop NAME (an html file in ' + HERE + ')'); process.exit(2); }
if (!fs.existsSync(GSAP)) {
  console.error(`GSAP not found at ${GSAP}.\n  Get it once (no install scripts):  cd /tmp && npm pack gsap@3.15.0 && tar xzf gsap-3.15.0.tgz && ` +
    `cp package/dist/gsap.min.js ${path.join(HERE, 'vendor')}/\n  or set GSAP_JS=/path/to/gsap.min.js`);
  process.exit(2);
}
const fps = +opt.fps;
let params = {};
if (opt.params) params = JSON.parse(fs.readFileSync(opt.params, 'utf8'));
for (const [k, v] of Object.entries(opt.set)) params[k] = v;
const PAGE_DIR = opt.dir ? path.resolve(opt.dir) : HERE;
const OUT = opt.out || path.join('/tmp', 'props_v2', opt.prop);
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) if (/^f\d{4}\.png$/.test(f)) fs.unlinkSync(path.join(OUT, f));

const SEED_RANDOM = (seed) => `(() => { let s = ${seed} >>> 0;
  Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  // no wall clock for the prop code: GSAP's own ticker is never used (timeline is paused and seeked)
  const D0 = 1767225600000; Date.now = () => D0; })();`;

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.json': 'application/json' };

(async () => {
  const t0 = Date.now();
  const browser = await playwright.chromium.launch();
  const context = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const blocked = [], logs = [];
  await context.route('**/*', async (route) => {
    const url = route.request().url();
    if (!url.startsWith('http://prop.local/')) { blocked.push(url); return route.abort(); }
    let p = decodeURIComponent(new URL(url).pathname);
    let file;
    if (p === '/vendor/gsap.min.js') file = GSAP;
    else if (p.startsWith('/fonts/')) file = path.join(FONTS, p.slice(7));
    else if (p.startsWith('/assets/') && process.env.PROP_ASSETS) file = path.join(process.env.PROP_ASSETS, p.slice(8));
    else if (PAGE_DIR !== HERE && fs.existsSync(path.join(PAGE_DIR, p)) && path.resolve(path.join(PAGE_DIR, p)).startsWith(PAGE_DIR)) file = path.join(PAGE_DIR, p);
    else file = path.join(HERE, p);
    const root = p.startsWith('/fonts/') ? FONTS : p.startsWith('/assets/') ? process.env.PROP_ASSETS : p === '/vendor/gsap.min.js' ? path.dirname(GSAP)
      : file.startsWith(PAGE_DIR) ? PAGE_DIR : HERE;
    if (!root || !path.resolve(file).startsWith(path.resolve(root)) || !fs.existsSync(file)) return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ status: 200, contentType: MIME[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
  });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') logs.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
  await page.addInitScript(SEED_RANDOM(+opt.seed));
  await page.goto(`http://prop.local/${opt.prop}.html`);
  await page.waitForFunction(() => window.PROP && window.PropKit && window.gsap);
  const info = await page.evaluate(async (params) => window.PropKit.mount(params), params);
  const cdp = await context.newCDPSession(page);
  const bg = opt.bg;
  if (!bg) await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  else await page.evaluate((c) => { document.documentElement.style.background = c; }, bg);
  const dur = opt.dur ? +opt.dur : info.dur;
  const times = opt.still ? opt.still.split(',').map(Number) : null;
  const NF = times ? times.length : Math.round(dur * fps);
  const cam = [];
  const tStart = Date.now();
  for (let f = 0; f < NF; f++) {
    const t = times ? times[f] : f / fps;
    const c = await page.evaluate((t) => window.PropKit.seek(t), t);
    cam.push([+c.x.toFixed(2), +c.y.toFixed(2), +c.r.toFixed(3), +c.z.toFixed(4), +c.flash.toFixed(3)]);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    const name = times ? `still_${t.toFixed(2)}.png` : `f${String(f).padStart(4, '0')}.png`;
    fs.writeFileSync(path.join(OUT, name), Buffer.from(data, 'base64'));
  }
  const capS = (Date.now() - tStart) / 1000;
  const meta = { prop: opt.prop, fps, frames: NF, dur, seed: +opt.seed, params: info.params, events: info.events || {},
    cam, blocked: [...new Set(blocked)], logs: logs.slice(0, 40), s_per_frame: +(capS / NF).toFixed(3), total_s: (Date.now() - t0) / 1000 };
  fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify(meta));
  await browser.close();
  if (opt.prores && !times) {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(OUT, 'f%04d.png'),
      '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', opt.prores], { stdio: 'inherit' });
  }
  console.log(`${opt.prop}: ${NF} frames -> ${OUT} (${meta.s_per_frame} s/frame, total ${meta.total_s.toFixed(1)} s)` +
    (meta.blocked.length ? `\nBLOCKED ${meta.blocked.length}: ${meta.blocked.slice(0, 5).join(' ')}` : '') + (logs.length ? '\n' + logs.slice(0, 8).join('\n') : ''));
})().catch((e) => { console.error(e); process.exit(1); });
