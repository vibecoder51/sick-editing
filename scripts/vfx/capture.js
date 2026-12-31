#!/usr/bin/env node
// capture.js: deterministic frame capture of third-party web VFX (aura-clash-ui, sakuga-vfx) in headless Chromium.
//
// Third-party code credited (both MIT, (c) 2026 Justin Finkelman, https://finktheartist.tech):
//   aura-clash-ui  https://github.com/finktheartist/aura-clash-ui   (WebGL2 auras, Canvas2D sakuga engine, SVG katakana SFX)
//   sakuga-vfx     https://github.com/finktheartist/sakuga-vfx     (Canvas2D puffs / bursts / shards, traced manga lettering)
// Their files are NOT copied here: we load them from a local clone (AURA_DIR / SAKUGA_DIR) and keep their LICENSE there.
//
// How it is deterministic:
//   * VIRTUAL TIME (init script, runs before any page code): requestAnimationFrame, performance.now, Date.now, new Date(),
//     setTimeout/setInterval are replaced by a virtual clock. Each captured frame calls __vt.step(1000/fps): due timers
//     fire in order, then every rAF callback runs once with the new time. Web Animations (element.animate, CSS animations
//     and transitions, also inside shadow roots) are paused and their currentTime is set from the virtual clock, and
//     finished ones get .finish() so their onfinish clean-up runs.
//   * Math.random is a seeded PRNG (--seed), so the same command gives the same frames.
//   * NETWORK: every request is routed. Only the fake local origin http://vfx.local/ is served (from disk); everything
//     else is aborted and logged ("BLOCKED ..."). Sound files are answered 404 and AuraClash is muted.
//
// Usage:
//   node capture.js --scene NAME --out DIR [--frames N] [--pre N] [--fps 30] [--seed 7] [--bg transparent|black]
//                   [--vw 540 --vh 960 --scale 2] [--set key=value ...]
//   node capture.js --list
// Output: DIR/f0000.png ... (RGBA when --bg transparent; viewport vw x vh CSS px at --scale => device px),
//         DIR/meta.json {scene, fps, frames, size, events:[{f, name}], blocked:[urls]}
// Scenes are defined below (SCENES). Each scene: lib, module, body HTML, theme, optional css (page) and shadowCss (injected
// into the component's shadow root to hide UI chrome), and actions [{f, js} | {f0, f1, js} | {f, mouse:'down'|'up', sel}].
// Action js runs in the page with: el (the scene element), f (frame), u (0..1 within f0..f1), S (SakugaFX), A (AuraClash), P (params).
'use strict';
const fs = require('fs');
const path = require('path');
let playwright;
try { playwright = require('playwright'); } catch { playwright = require('/opt/node-tools/node_modules/playwright'); }

const SCRATCH = '/path/to/work/vfx';
const AURA_DIR = process.env.AURA_DIR || `${SCRATCH}/src_aura/repo`;
const SAKUGA_DIR = process.env.SAKUGA_DIR || `${SCRATCH}/src_sakuga/repo`;

// ------------------------------------------------------------------------------------------------ args
const argv = process.argv.slice(2);
const opt = { frames: 30, pre: 6, fps: 30, seed: 7, bg: 'transparent', vw: 540, vh: 960, scale: 2, set: {} };
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--list') opt.list = true;
  else if (a === '--set') { const [k, ...v] = argv[++i].split('='); opt.set[k] = v.join('='); }
  else if (a.startsWith('--')) { const k = a.slice(2); opt[k] = isNaN(+argv[i + 1]) ? argv[i + 1] : +argv[i + 1]; i++; }
}

// ------------------------------------------------------------------------------------------------ scenes
// Hide the controls' own UI (status line, preset chips) everywhere.
const BASE_SHADOW = '.line, .meter-chips, .chips, .sr { display:none !important; }';
// Kai 2026-12-10: no Japanese lettering on our videos. Their katakana SFX (.sfx-pop SVGs) are hidden unless --set jp=1;
// we draw English basketball onomatopoeia with lettering.py and composite it in Python.
const HIDE_JP = '.sfx-pop { display:none !important; }';
const SCENES = {
  // (a) aura-clash button: hold (pressure rings) then release -> 2-frame B/W impact burst, ki flare, debris, ドゴォン!
  'aura-impact': {
    lib: 'aura', module: 'button/button.js', theme: 'dark', element: 'solar', frames: 32, view: [360, 640, 3],
    body: '<div class="slot" style="top:46%"><aura-button label=" "></aura-button></div>',
    shadowCss: '.unleash { opacity:0 !important; }',   // the button itself is UI chrome: hidden, its effects stay
    hideFlame: true,                                      // the idle ki flame around the button = chrome, hidden
    actions: [
      { f: 0, mouse: 'down', sel: '.unleash' },
      { f: 8, mouse: 'up', sel: '.unleash' },
    ],
    events: [{ f: 8, name: 'release (impact frame 1)' }],
  },
  // (b) aura-clash meter: LV.1 -> LV.2 -> LV.3 MAX. P.t1/P.t2/P.t3 = frames where each level is reached.
  'aura-meter': {
    lib: 'aura', module: 'meter/meter.js', theme: 'dark', element: 'solar', frames: 120,
    params: { t1: 10, t2: 45, t3: 80 },
    body: '<div class="slot" style="top:60%;width:440px"><aura-meter value="0" label="power"></aura-meter></div>',
    shadowCss: '.meter .num { display:none !important; }',   // their 1/2/3 segment numerals would fight our 0/1/2 step count
    actions: [
      // fill smoothly from the previous level to just past the next threshold
      { f0: 0, f1: 'P.t1', js: 'el.set(0.05 + u * 0.30)' },
      { f0: 'P.t1', f1: 'P.t2', js: 'el.set(0.35 + u * 0.33)' },
      { f0: 'P.t2', f1: 'P.t3', js: 'el.set(0.68 + u * 0.32)' },
    ],
  },
  // (c) aura-clash notification: dim + eye-glint cut-in strip slams across, the message lands burning
  'aura-cutin': {
    lib: 'aura', module: 'toast/toast.js', theme: 'dark', element: 'solar', frames: 60,
    params: { text: 'WHERE DID HE LEARN THAT?' },
    body: '<div class="slot" style="top:45%;width:520px"><aura-toast heading="SUPER MOVE"></aura-toast></div>',
    // the grey panel, its dim layer and the notification's ! / x icons are UI chrome: hidden. card=0 hides the message card too.
    shadowCss: '.nm-send, .send, button.chip, .nm .dim, .toast .x, .toast .ico { display:none !important; } .nm, .ac-body.dark .nm { background:transparent !important; border-color:transparent !important; box-shadow:none !important; overflow:visible !important; }',
    setup: 'if (+P.card === 0) el.shadowRoot.querySelector(".toast-slot").style.visibility = "hidden"',
    actions: [{ f: 2, js: 'el.arrive(P.text)' }],
  },
  // (d) aura-clash checkbox list: parry -> guard crush (crystal) -> 3x chain ALL CLEAR banner
  'aura-combo': {
    lib: 'aura', module: 'checkbox/checkbox.js', theme: 'dark', element: 'solar', frames: 90,
    params: { items: 'STEP 1  HESI|STEP 2  CROSS|STEP 3  GONE', tags: 'NICE!|ANKLES!|3-HIT COMBO', pill: '3-HIT COMBO  ·  ANKLES BROKEN', r0: 4, r1: 28, r2: 52 },
    body: '<div class="slot" style="top:50%;width:480px"><aura-checkbox items=""></aura-checkbox></div>',
    // their copy (PARRY! / GUARD CRUSH! / 3x CHAIN / ALL CLEAR) is relabelled in basketball English
    setup: `el._rows.forEach((r, i) => { r.querySelector('.word').textContent = P.items.split('|')[i]; r.querySelector('.parry-tag').textContent = P.tags.split('|')[i]; });
            el.shadowRoot.querySelector('.all-clear-pill').textContent = P.pill;`,
    actions: [
      { f: 'P.r0', js: 'el.setRow(0, true)' },
      { f: 'P.r1', js: 'el.setRow(1, true)' },
      { f: 'P.r2', js: 'el.setRow(2, true)' },
    ],
  },
  // (e) crystal shatter alone: the guard-crush row (row 2) of the checkbox, list chrome hidden
  'aura-shatter': {
    lib: 'aura', module: 'checkbox/checkbox.js', theme: 'dark', element: 'solar', frames: 36, view: [270, 480, 4],
    body: '<div class="slot" style="top:50%;left:calc(50% + 90px);width:300px"><aura-checkbox items="|"></aura-checkbox></div>',
    shadowCss: '.parry-row .word, .parry-row .box, .all-clear-pill, .parry-tag { opacity:0 !important; } .parry-row, .ac-body.dark .parry-row { background:transparent !important; border-color:transparent !important; box-shadow:none !important; } .parry-row::before, .parry-row::after { display:none !important; }',
    actions: [{ f: 2, js: 'el.setRow(1, true)' }],
  },
  // (f) sakuga-vfx: the button's release recipe called directly (no button): burst + shards + 4 puffs + donuts (+ ドン! with jp=1).
  //     Coordinates are CSS px in the viewport; P.x, P.y = centre, P.k = scale of the whole recipe.
  'sakuga-don': {
    lib: 'sakuga', module: 'button/button.js', frames: 40,
    params: { x: 270, y: 520, k: 2.0 },
    body: '',
    actions: [{ f: 1, js: `
      const {burst, shards, puff, sfx, ticks, donut, later, rnd} = S, x = +P.x, y = +P.y, k = +P.k, w = 150 * k;
      burst(x, y, { r: 98 * k, spikes: 17, life: 0.48 });
      shards(x, y, { n: 11, speed: 260 * k, size: 9 * k, life: 0.95, arc: 6.28, grav: 300 * k });
      for (const [dx, dy] of [[-1, -0.5], [1, -1], [-1, 0.9], [1, 1]])
        puff(x + dx * (w / 2 + 6), y + dy * 26 * k, { size: rnd(12, 16) * k, n: 5, vx: dx * 46 * k, vy: (dy * 30 - 6) * k, life: rnd(0.75, 1.05) });
      if (P.jp) sfx('don', x + 10 * k, y - 84 * k, { size: 176 * k, rot: -0.12, life: 1.05 });   // katakana only with --set jp=1
      ticks(x - 96 * k, y - 70 * k, { dir: -2.4, n: 2, r: 4 * k, len: 22 * k, life: 0.45 });
      ticks(x + 110 * k, y - 60 * k, { dir: -0.7, n: 2, r: 4 * k, len: 22 * k, life: 0.45 });
      later(200, () => { donut(x + 6 * k, y - 44 * k, { r: 30 * k, vx: 22 * k, vy: -52 * k, life: 1.25 });
        later(90, () => donut(x + 54 * k, y - 50 * k, { r: 18 * k, vx: 34 * k, vy: -40 * k, life: 1.1 })); });` }],
  },
  // sakuga: one of their katakana words only (don | gogo | kachi | pon | shu | zuza); reference only, not for our videos
  'sakuga-word': {
    lib: 'sakuga', module: 'button/button.js', frames: 32,
    params: { word: 'don', x: 270, y: 480, size: 380 },
    body: '',
    actions: [{ f: 1, js: 'S.sfx(P.word, +P.x, +P.y, { size: +P.size, rot: -0.12, life: 1.05 })' }],
  },
};

if (opt.list) { for (const [k, s] of Object.entries(SCENES)) console.log(k.padEnd(14), s.lib, s.module, `${s.frames} f`); process.exit(0); }
const scene = SCENES[opt.scene];
if (!scene) { console.error('unknown --scene; use --list'); process.exit(2); }
const P = { ...(scene.params || {}) };
for (const [k, v] of Object.entries(opt.set)) P[k] = isNaN(+v) || v === '' ? v : +v;
const NF = argv.includes('--frames') ? opt.frames : scene.frames;
if (scene.view) for (const [k, v] of [['vw', scene.view[0]], ['vh', scene.view[1]], ['scale', scene.view[2]]]) if (!argv.includes('--' + k)) opt[k] = v;
const OUT = opt.out || `${SCRATCH}/cap/${opt.scene}`;
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) if (/^f\d{4}\.png$/.test(f)) fs.unlinkSync(path.join(OUT, f));

// ------------------------------------------------------------------------------------------------ virtual time (page side)
const VIRTUAL_TIME = (seed, uncap) => `(() => {
  if (${uncap ? 1 : 0}) {   // lift the libraries' canvas DPR caps Math.min(2|2.5, devicePixelRatio): only 2-arg calls with a = 2 or 2.5 and b > a
    const m = Math.min; Math.min = function (a, b) { if (arguments.length === 2 && (a === 2 || a === 2.5) && b > a && b === window.devicePixelRatio) return b; return m.apply(Math, arguments); };
  }
  let vt = 0; const T0 = 1000, D0 = 1767225600000;            // performance.now starts at 1 s, Date at 2026-01-01
  let s = ${seed} >>> 0;                                        // mulberry32
  Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  performance.now = () => T0 + vt;
  const RealDate = Date;
  class VDate extends RealDate { constructor(...a) { if (a.length) super(...a); else super(D0 + vt); } static now() { return D0 + vt; } }
  window.Date = VDate;
  const timers = new Map(); let tid = 1;
  const addT = (f, ms, a, iv) => { const id = tid++; timers.set(id, { at: vt + Math.max(0, +ms || 0), f, a, iv: iv ? Math.max(1, +ms || 0) : 0, seq: id }); return id; };
  window.setTimeout = (f, ms, ...a) => addT(f, ms, a, false);
  window.setInterval = (f, ms, ...a) => addT(f, ms, a, true);
  window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
  let rafs = new Map(), rid = 1;
  window.requestAnimationFrame = (f) => { const id = rid++; rafs.set(id, f); return id; };
  window.cancelAnimationFrame = (id) => { rafs.delete(id); };
  // Web Animations: pause on creation, drive currentTime from the virtual clock
  const anims = new Map();
  const realAnimate = Element.prototype.animate;
  Element.prototype.animate = function (...a) { const an = realAnimate.apply(this, a); try { an.pause(); an.currentTime = 0; } catch {} anims.set(an, vt); return an; };
  const allAnims = () => {
    const out = new Set(document.getAnimations());
    const walk = (root) => { for (const e of root.querySelectorAll('*')) if (e.shadowRoot) { for (const an of e.shadowRoot.getAnimations()) out.add(an); walk(e.shadowRoot); } };
    walk(document); return out;
  };
  function driveAnims() {
    for (const an of allAnims()) {
      if (an.playState === 'finished' || an.playState === 'idle') { if (an.playState === 'idle') anims.delete(an); continue; }
      if (!anims.has(an)) { anims.set(an, vt); try { an.pause(); an.currentTime = 0; } catch {} }
      const t = (vt - anims.get(an)) * (an.playbackRate || 1);
      const end = an.effect ? an.effect.getComputedTiming().endTime : 0;
      if (Number.isFinite(end) && t >= end) { try { an.finish(); } catch {} anims.delete(an); }
      else { try { an.currentTime = t; } catch {} }
    }
  }
  function runTimers(until) {
    for (let guard = 0; guard < 10000; guard++) {
      let best = null;
      for (const [id, q] of timers) if (q.at <= until && (!best || q.at < best[1].at || (q.at === best[1].at && q.seq < best[1].seq))) best = [id, q];
      if (!best) break;
      const [id, q] = best; vt = Math.max(vt, q.at);
      if (q.iv) { q.at += q.iv; q.seq = tid++; } else timers.delete(id);
      try { typeof q.f === 'function' ? q.f(...q.a) : (0, eval)(q.f); } catch (e) { console.error('timer error', e && e.stack || e); }
    }
  }
  window.__vt = {
    get now() { return vt; },
    step(dt) {
      const target = vt + dt;
      runTimers(target); vt = target;
      const cbs = rafs; rafs = new Map();
      for (const f of cbs.values()) { try { f(T0 + vt); } catch (e) { console.error('raf error', e && e.stack || e); } }
      driveAnims();
      return vt;
    },
  };
})();`;

// ------------------------------------------------------------------------------------------------ page
const PAGE = (sc, bg) => `<!doctype html><html data-aura-theme="${sc.theme || 'dark'}" data-aura-element="${sc.element || 'arcane'}"><head><meta charset="utf-8">
<!-- Effects: ${sc.lib === 'aura' ? 'aura-clash-ui' : 'sakuga-vfx'} by Justin Finkelman, MIT License (see LICENSE in the clone). -->
<style>
  html, body { margin:0; width:100vw; height:100vh; overflow:hidden; background:${bg === 'black' ? '#000' : 'transparent'}; }
  .slot { position:absolute; left:50%; transform:translate(-50%, -50%); width:360px; }
  ${sc.css || ''}
</style>
<script src="/${sc.lib}/${sc.module}" ${sc.lib === 'aura' ? 'type="module"' : ''}></script>
</head><body>${sc.body}</body></html>`;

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
    if (p.includes('/sounds/')) return route.fulfill({ status: 404, body: '' });     // muted anyway
    const root = p.startsWith('/aura/') ? AURA_DIR : p.startsWith('/sakuga/') ? SAKUGA_DIR : null;
    const file = root && path.join(root, p.replace(/^\/(aura|sakuga)\//, ''));
    if (!file || !file.startsWith(root) || !fs.existsSync(file)) return route.fulfill({ status: 404, body: '' });
    const ct = file.endsWith('.js') || file.endsWith('.mjs') ? 'text/javascript' : file.endsWith('.webp') ? 'image/webp' : 'application/octet-stream';
    return route.fulfill({ status: 200, contentType: ct, body: fs.readFileSync(file) });
  });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') logs.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
  await page.addInitScript(VIRTUAL_TIME(opt.seed, opt.scale > 2));
  await page.goto('http://vfx.local/');
  if (scene.lib === 'aura') {
    await page.waitForFunction(() => window.AuraClash && document.querySelector('body > .slot > *')?.shadowRoot);
    await page.evaluate(() => { window.AuraClash.muted = true; });
  } else {
    await page.waitForFunction(() => window.SakugaFX);
  }
  const cdp = await context.newCDPSession(page);
  if (opt.bg !== 'black') await cdp.send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
  // chrome hiding inside the component's shadow root
  await page.evaluate(({ css, hideFlame }) => {
    const host = document.querySelector('body > .slot > *');
    if (!host || !host.shadowRoot) return;
    const sh = new CSSStyleSheet(); sh.replaceSync(css);
    host.shadowRoot.adoptedStyleSheets = [...host.shadowRoot.adoptedStyleSheets, sh];
    if (hideFlame) (host._auras || []).forEach((a, i) => { if (i !== 1 && a.cv) a.cv.style.visibility = 'hidden'; });   // [0] = idle ki flame, [1] = burst flare
  }, { css: BASE_SHADOW + (P.jp ? '' : HIDE_JP) + (scene.shadowCss || ''), hideFlame: !!scene.hideFlame });
  const ev = (js, extra = {}) => page.evaluate(({ js, P, extra }) => {
    const el = document.querySelector('body > .slot > *');
    const fn = new Function('el', 'P', 'S', 'A', 'f', 'u', js);
    return fn(el, P, window.SakugaFX, window.AuraClash, extra.f, extra.u);
  }, { js, P, extra });
  if (scene.setup) await ev(scene.setup);
  const dt = 1000 / opt.fps;
  const resolveF = (v) => (typeof v === 'string' ? +P[v.replace(/^P\./, '')] : v);
  for (let i = 0; i < opt.pre; i++) await page.evaluate((d) => window.__vt.step(d), dt);   // settle layout, not captured
  const tStart = Date.now();
  for (let f = 0; f < NF; f++) {
    for (const a of scene.actions || []) {
      if (a.mouse && resolveF(a.f) === f) {
        const r = await page.evaluate((sel) => { const b = document.querySelector('body > .slot > *').shadowRoot.querySelector(sel).getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; }, a.sel);
        await page.mouse.move(r.x, r.y);
        if (a.mouse === 'down') await page.mouse.down(); else await page.mouse.up();
      } else if (a.js && a.f !== undefined && resolveF(a.f) === f) await ev(a.js, { f });
      else if (a.js && a.f0 !== undefined) {
        const f0 = resolveF(a.f0), f1 = resolveF(a.f1);
        if (f >= f0 && f < f1) await ev(a.js, { f, u: (f - f0 + 1) / (f1 - f0) });
      }
    }
    await page.evaluate((d) => window.__vt.step(d), dt);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', fromSurface: true, clip: { x: 0, y: 0, width: opt.vw, height: opt.vh, scale: opt.scale } });
    fs.writeFileSync(path.join(OUT, `f${String(f).padStart(4, '0')}.png`), Buffer.from(data, 'base64'));
  }
  const capS = (Date.now() - tStart) / 1000;
  const meta = { scene: opt.scene, params: P, fps: opt.fps, frames: NF, seed: opt.seed, bg: opt.bg,
    size: [opt.vw * opt.scale, opt.vh * opt.scale], events: scene.events || [], blocked, logs: logs.slice(0, 40),
    capture_s: capS, s_per_frame: +(capS / NF).toFixed(3), total_s: (Date.now() - t0) / 1000,
    credit: scene.lib === 'aura' ? 'aura-clash-ui (c) 2026 Justin Finkelman, MIT' : 'sakuga-vfx (c) 2026 Justin Finkelman, MIT' };
  fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify(meta, null, 1));
  console.log(`${opt.scene}: ${NF} frames -> ${OUT}  (${meta.s_per_frame} s/frame, total ${meta.total_s.toFixed(1)} s)` +
    (blocked.length ? `\nBLOCKED ${blocked.length}: ${[...new Set(blocked)].slice(0, 5).join(' ')}` : '') + (logs.length ? '\n' + logs.slice(0, 8).join('\n') : ''));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
