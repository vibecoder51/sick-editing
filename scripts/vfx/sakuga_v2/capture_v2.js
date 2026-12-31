#!/usr/bin/env node
// capture_v2.js: deterministic frame capture of the 31 sakuga-vfx V2 controls (and raw FX primitives) in headless Chromium.
//
// Third-party code credited: sakuga-vfx by Justin Finkelman, MIT License (c) 2026, https://github.com/finktheartist/sakuga-vfx
// Their files are NOT copied into our repo. We load them from a local clone (SAKUGA_DIR, default: scratchpad clone) and keep
// their LICENSE there. If we ever vendor a file, copy their LICENSE next to it.
//
// Reuses the virtual-time engine of ../capture.js (the VIRTUAL_TIME template is read from that file, so both stay in sync):
// rAF / performance.now / Date / timers / Web Animations run on a virtual clock, Math.random is seeded.
//
// What is new here (V2):
//   * KATAKANA OFF + LOGGED: every word in SakugaFX.words is replaced by a getter that returns nothing (so sfx() draws nothing)
//     and logs {f, word} into meta.json "sfx". Python (sfx_words.py) puts our English lettering on those frames instead.
//   * RECOLOUR: --set theme=NAME (see THEMES) and/or --set pal.fill=#hex (canvas FX palette SakugaFX.P) and
//     --set var.sk-acc=#hex (control CSS variables --sk-*).
//   * NETWORK: every request is routed. Only http://vfx.local/ is served from disk; everything else is aborted and logged.
//
// Usage:
//   node capture_v2.js --scene NAME --out DIR [--frames N] [--fps 30] [--seed 7] [--bg transparent|black]
//                      [--vw 360 --vh 640 --scale 3] [--set key=value ...]
//   node capture_v2.js --list
// Output: DIR/f0000.png ... (RGBA) + DIR/meta.json {scene, fps, frames, size, anchor:[x,y] device px of the control centre,
//         box:[x,y,w,h] device px of the control, sfx:[{f, word}], blocked, logs}
'use strict';
const fs = require('fs');
const path = require('path');
let playwright;
try { playwright = require('playwright'); } catch { playwright = require('/opt/node-tools/node_modules/playwright'); }
const { SCENES, THEMES } = require('./scenes.js');

const SAKUGA_DIR = process.env.SAKUGA_DIR || '/path/to/work/sk2/repo';

// ------------------------------------------------------------------------------------------------ args
const argv = process.argv.slice(2);
const opt = { fps: 30, seed: 7, bg: 'transparent', vw: 360, vh: 640, scale: 3, set: {} };
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--list') opt.list = true;
  else if (a === '--set') { const [k, ...v] = argv[++i].split('='); opt.set[k] = v.join('='); }
  else if (a.startsWith('--')) { const k = a.slice(2); opt[k] = isNaN(+argv[i + 1]) ? argv[i + 1] : +argv[i + 1]; i++; }
}
if (opt.list) { for (const [k, s] of Object.entries(SCENES)) console.log(k.padEnd(18), (s.comp || '').padEnd(14), `${s.frames} f`, ' ', s.what || ''); process.exit(0); }
const scene = SCENES[opt.scene];
if (!scene) { console.error('unknown --scene; use --list'); process.exit(2); }
const P = { ...(scene.params || {}) };
for (const [k, v] of Object.entries(opt.set)) P[k] = v;
const NF = argv.includes('--frames') ? opt.frames : scene.frames;
if (scene.view) for (const [k, v] of [['vw', scene.view[0]], ['vh', scene.view[1]], ['scale', scene.view[2]]]) if (!argv.includes('--' + k)) opt[k] = v;
const OUT = opt.out || path.join(__dirname, 'cache', opt.scene);
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) if (/^f\d{4}\.png$/.test(f)) fs.unlinkSync(path.join(OUT, f));

// palette: theme first, then explicit pal.* / var.* overrides
const theme = THEMES[P.theme || 'paper'] || THEMES.paper;
const PAL = { ...theme.pal }, VARS = { ...theme.vars };
for (const [k, v] of Object.entries(P)) { if (k.startsWith('pal.')) PAL[k.slice(4)] = v; if (k.startsWith('var.')) VARS['--' + k.slice(4)] = v; }

// ------------------------------------------------------------------------------------------------ virtual time (from ../capture.js)
const capSrc = fs.readFileSync(path.join(__dirname, '..', 'capture.js'), 'utf8');
const m = capSrc.match(/const VIRTUAL_TIME = (\(seed, uncap\) => `[\s\S]*?\}\)\(\);`);/);
if (!m) { console.error('could not find VIRTUAL_TIME in ../capture.js'); process.exit(3); }
const VIRTUAL_TIME = eval(m[1]);   // our own file, not third-party code

// ------------------------------------------------------------------------------------------------ page
const varCss = Object.entries(VARS).map(([k, v]) => `${k}:${v} !important;`).join('');
const PAGE = (sc, bg) => `<!doctype html><html><head><meta charset="utf-8">
<!-- Effects: sakuga-vfx by Justin Finkelman, MIT License (see LICENSE in the clone). -->
<style>
  html, body { margin:0; width:100vw; height:100vh; overflow:hidden; background:${bg === 'black' ? '#000' : 'transparent'}; }
  :root { ${varCss} }
  .slot { position:absolute; left:50%; top:50%; transform:translate(-50%, -50%); }
  ${sc.css || ''}
</style>
${(sc.comps || [sc.comp]).filter(Boolean).map((c) => `<script src="/sakuga/${c}/${c}.js"></script>`).join('\n')}
</head><body>${typeof sc.body === 'function' ? sc.body(P) : (sc.body || '')}</body></html>`;

(async () => {
  const t0 = Date.now();
  const browser = await playwright.chromium.launch();
  const context = await browser.newContext({ viewport: { width: opt.vw, height: opt.vh }, deviceScaleFactor: opt.scale });
  const blocked = [], logs = [];
  await context.route('**/*', async (route) => {
    const url = route.request().url();
    if (!url.startsWith('http://vfx.local/')) { blocked.push(url); return route.abort(); }
    const p = decodeURIComponent(new URL(url).pathname);
    if (p === '/' || p === '/index.html') return route.fulfill({ status: 200, contentType: 'text/html', body: PAGE(scene, opt.bg) });
    const file = p.startsWith('/sakuga/') && path.join(SAKUGA_DIR, p.replace(/^\/sakuga\//, ''));
    if (!file || !file.startsWith(SAKUGA_DIR) || !fs.existsSync(file)) return route.fulfill({ status: 404, body: '' });
    const ct = file.endsWith('.js') ? 'text/javascript' : file.endsWith('.webp') ? 'image/webp' : 'application/octet-stream';
    return route.fulfill({ status: 200, contentType: ct, body: fs.readFileSync(file) });
  });
  const page = await context.newPage();
  page.on('console', (mm) => { if (mm.type() === 'error' || mm.type() === 'warning') logs.push(`${mm.type()}: ${mm.text()}`); });
  page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
  await page.addInitScript(VIRTUAL_TIME(opt.seed, opt.scale > 2));
  await page.goto('http://vfx.local/');
  await page.waitForFunction(() => window.SakugaFX && window.SakugaFX.version >= 2);
  // katakana off + logged; palette
  await page.evaluate(({ PAL, jp }) => {
    const S = window.SakugaFX;
    window.__sfxLog = []; window.__frame = -1;
    if (!jp) for (const name of Object.keys(S.words)) {
      Object.defineProperty(S.words, name, { configurable: true, enumerable: true,
        get() { window.__sfxLog.push({ f: window.__frame, word: name }); return undefined; } });
    }
    for (const [k, v] of Object.entries(PAL)) {
      if (k === 'sfx') continue;
      if (k in S.P) S.P[k] = v;
    }
  }, { PAL, jp: !!+P.jp });
  const cdp = await context.newCDPSession(page);
  if (opt.bg !== 'black') await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  const HOST = scene.fx ? 'body' : (scene.host || 'body > .slot > *');
  if (!scene.fx) await page.waitForFunction((h) => { const e = document.querySelector(h); return e && e.shadowRoot && e.shadowRoot.childNodes.length; }, HOST);
  // chrome hiding inside the component's shadow root
  if (scene.shadowCss && !scene.fx) await page.evaluate(({ css, HOST }) => {
    const host = document.querySelector(HOST);
    const sh = new CSSStyleSheet(); sh.replaceSync(css);
    host.shadowRoot.adoptedStyleSheets = [...host.shadowRoot.adoptedStyleSheets, sh];
  }, { css: scene.shadowCss, HOST });
  const ev = (js, extra = {}) => page.evaluate(({ js, P, extra, HOST }) => {
    const el = document.querySelector(HOST);
    const fn = new Function('el', 'P', 'S', 'f', 'u', '$', js);
    return fn(el, P, window.SakugaFX, extra.f, extra.u, (s) => el.shadowRoot && el.shadowRoot.querySelector(s));
  }, { js, P, extra, HOST });
  const dt = 1000 / opt.fps;
  for (let i = 0; i < (scene.pre ?? 8); i++) await page.evaluate((d) => window.__vt.step(d), dt);   // settle layout
  if (scene.setup) await ev(scene.setup);
  for (let i = 0; i < 2; i++) await page.evaluate((d) => window.__vt.step(d), dt);
  const box = await page.evaluate((h) => { const b = document.querySelector(h).getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }, HOST);
  const ptAt = (sel, fx = 0.5, fy = 0.5) => page.evaluate(({ sel, fx, fy, HOST }) => {
    const host = document.querySelector(HOST); const e = sel ? host.shadowRoot.querySelector(sel) : host;
    const b = e.getBoundingClientRect(); return { x: b.x + b.width * fx, y: b.y + b.height * fy };
  }, { sel, fx, fy, HOST });
  const tStart = Date.now();
  const resolveF = (v) => (typeof v === 'string' ? +P[v.replace(/^P\./, '')] : v);
  for (let f = 0; f < NF; f++) {
    await page.evaluate((f) => { window.__frame = f; }, f);
    for (const a of scene.actions || []) {
      if (a.f !== undefined && resolveF(a.f) !== f) continue;
      if (a.f0 !== undefined) { const f0 = resolveF(a.f0), f1 = resolveF(a.f1); if (f < f0 || f >= f1) continue;
        if (a.js) await ev(a.js, { f, u: (f - f0 + 1) / (f1 - f0) });
        if (a.typeStr) { const s = String(P[a.typeStr]), n = s.length, i0 = Math.floor((f - f0) * n / (f1 - f0)), i1 = Math.floor((f - f0 + 1) * n / (f1 - f0));
          if (i1 > i0) await page.keyboard.type(s.slice(i0, i1)); }
        if (a.drag) { const [s, fx0, fx1, fy0, fy1] = a.drag; const u = (f - f0 + 1) / (f1 - f0);
          const p0 = await ptAt(s, fx0, fy0), p1 = await ptAt(s, fx1, fy1);
          if (f === f0) { await page.mouse.move(p0.x, p0.y); await page.mouse.down(); }
          await page.mouse.move(p0.x + (p1.x - p0.x) * u, p0.y + (p1.y - p0.y) * u);
          if (f === f1 - 1) await page.mouse.up(); }
        continue; }
      if (a.mouse) { const r = await ptAt(a.sel, a.fx ?? 0.5, a.fy ?? 0.5); await page.mouse.move(r.x, r.y);
        if (a.mouse === 'down') await page.mouse.down(); else if (a.mouse === 'up') await page.mouse.up();
        else if (a.mouse === 'click') { await page.mouse.down(); await page.mouse.up(); } }
      if (a.key) await page.keyboard.press(a.key);
      if (a.type) await page.keyboard.type(String(a.type).startsWith('P.') ? String(P[a.type.slice(2)]) : a.type);
      if (a.js) await ev(a.js, { f });
    }
    await page.evaluate((d) => window.__vt.step(d), dt);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', fromSurface: true, clip: { x: 0, y: 0, width: opt.vw, height: opt.vh, scale: opt.scale } });
    fs.writeFileSync(path.join(OUT, `f${String(f).padStart(4, '0')}.png`), Buffer.from(data, 'base64'));
  }
  const sfx = await page.evaluate(() => window.__sfxLog);
  const capS = (Date.now() - tStart) / 1000, k = opt.scale;
  const meta = { scene: opt.scene, comp: scene.comp, params: P, theme: P.theme || 'paper', fps: opt.fps, frames: NF, seed: opt.seed, bg: opt.bg,
    size: [opt.vw * k, opt.vh * k], box: box.map((v) => Math.round(v * k)), anchor: [Math.round((box[0] + box[2] / 2) * k), Math.round((box[1] + box[3] / 2) * k)],
    sfx: sfx.filter((s) => s.f >= 0), blocked, logs: logs.slice(0, 40), capture_s: capS, s_per_frame: +(capS / NF).toFixed(3),
    total_s: (Date.now() - t0) / 1000, credit: 'sakuga-vfx (c) 2026 Justin Finkelman, MIT' };
  fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify(meta, null, 1));
  console.log(`${opt.scene}: ${NF} f -> ${OUT} (${meta.s_per_frame} s/f) sfx=${meta.sfx.map((s) => s.word + '@' + s.f).join(',')}` +
    (blocked.length ? `\nBLOCKED ${blocked.length}: ${[...new Set(blocked)].slice(0, 5).join(' ')}` : '') + (logs.length ? '\n' + logs.slice(0, 6).join('\n') : ''));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
