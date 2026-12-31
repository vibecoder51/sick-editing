// scenes.js: one capture scene per sakuga-vfx V2 control (30 web components) + raw FX primitives, for capture_v2.js.
// sakuga-vfx by Justin Finkelman, MIT License (c) 2026, https://github.com/finktheartist/sakuga-vfx. Nothing of theirs is copied
// here: these are trigger scripts (which method to call on which frame) and our own basketball labels.
//
// Scene fields: comp (folder name = file name), body(P) HTML, frames, view [vw, vh, scale], params (defaults, --set overrides),
// shadowCss (hide demo chrome inside the control), setup (js once after load), actions:
//   {f, js} | {f0, f1, js}  (js gets el, P, S = SakugaFX, f, u = 0..1 in range, $ = shadowRoot.querySelector)
//   {f, mouse:'down'|'up'|'click'|'move', sel, fx, fy} | {f0, f1, drag:[sel, fx0, fx1, fy0, fy1]} | {f, key} | {f, type}
// what: one line for --list. Labels are English basketball copy (Kai: English only).
'use strict';

// Recolour presets. pal = canvas FX palette (SakugaFX.P), vars = control CSS variables (--sk-*).
const T = (fill, shade, shadeDeep, line, accent, ink, extra = {}) => ({
  pal: { fill, shade, shadeDeep, line, accent, ink },
  vars: { '--sk-card': fill, '--sk-ink': ink, '--sk-soft': shade, '--sk-pri': shadeDeep, '--sk-acc': accent, '--sk-fill': accent, '--sk-dim': extra.dim || ink, '--sk-track': extra.track || shade, ...(extra.vars || {}) },
});
const THEMES = {
  paper: { pal: {}, vars: {} },                                                                 // their original lavender / pink
  court: T('#ffffff', '#ffc98a', '#ff9a3c', '#d9480f', '#ff2d55', '#16110f', { dim: '#7a5a48', track: '#ecd9c6' }),   // basketball orange
  fire:  T('#fffbea', '#ffe06b', '#ffb020', '#d9480f', '#ff3b1f', '#1a0d08', { dim: '#8a4b20', track: '#f3dca0' }),
  ice:   T('#ffffff', '#bfe9ff', '#7cc8ff', '#1f6fd1', '#00c2ff', '#0b1a33', { dim: '#4d6a8a', track: '#cfe3f3' }),
  gold:  T('#fffdf2', '#ffe9a6', '#f7c948', '#b7791f', '#ff8a00', '#1d1405', { dim: '#8a6a2a', track: '#efe0b6' }),
  toxic: T('#fbfff7', '#c8ffb0', '#7ae05a', '#2f9e44', '#00e676', '#0d1a0b', { dim: '#4f7a44', track: '#d6efc9' }),
  ink:   T('#ffffff', '#cfd2dc', '#9da2b3', '#181822', '#ff2d55', '#111118', { dim: '#666875', track: '#d9dbe3' }),   // manga B/W + red
};

const HIDE = (s) => `${s} { display:none !important; }`;
const slot = (html) => `<div class="slot">${html}</div>`;

const SCENES = {
  // ───────────── classic 11 ─────────────
  button: { comp: 'button', frames: 40, what: 'squash, 1-frame invert, burst + crystals + 4 clouds',
    params: { text: 'SEND IT' }, body: (P) => slot(`<sakuga-button>${P.text}</sakuga-button>`),
    actions: [{ f: 2, mouse: 'down', sel: '.btn' }, { f: 10, mouse: 'up', sel: '.btn' }] },
  toggle: { comp: 'toggle', frames: 36, what: '43 painted frames: knob smear, slam, splash, flood',
    params: { text: 'Defense' }, body: (P) => slot(`<sakuga-toggle label="${P.text}"></sakuga-toggle>`),
    shadowCss: 'canvas { clip-path: inset(36% 0 0 0); }',   // their katakana is painted INTO the sprite frames: clip the band above the track
    actions: [{ f: 2, mouse: 'click', sel: '.tog' }] },
  slider: { comp: 'slider', frames: 44, what: 'teardrop thumb on a spring, cumulus behind a fast drag, crescent on release',
    params: { text: 'Hype', value: 8 }, body: (P) => slot(`<sakuga-slider value="${P.value}" label="${P.text}" unit="%" style="width:300px"></sakuga-slider>`),
    actions: [{ f0: 3, f1: 15, drag: ['.sld', 0.08, 0.97, 0.5, 0.5] }] },
  checkbox: { comp: 'checkbox', frames: 36, what: 'two crescents swing round, crystals, tick draws itself',
    params: { text: 'Ankles intact' }, body: (P) => slot(`<sakuga-checkbox>${P.text}</sakuga-checkbox>`),
    actions: [{ f: 2, mouse: 'click', sel: '.box' }] },
  radio: { comp: 'radio', frames: 32, what: 'dot springs in, fan of wedges, two puffs',
    params: { a: 'Travel', b: 'Clean' }, body: (P) => slot(`<sakuga-radio label="Verdict"><option value="a" selected>${P.a}</option><option value="b">${P.b}</option></sakuga-radio>`),
    actions: [{ f: 2, mouse: 'click', sel: 'label:nth-child(2) .dot' }] },
  input: { comp: 'input', frames: 48, what: 'every key kicks dust from the caret',
    params: { text: 'clean or nah?' }, body: (P) => slot(`<sakuga-input label="Comment" placeholder="Type your verdict" style="width:300px"></sakuga-input>`),
    actions: [{ f: 1, mouse: 'click', sel: 'input' }, { f0: 4, f1: 30, typeStr: 'text' }] },
  tabs: { comp: 'tabs', frames: 30, what: 'raised tab slides, stretches, lands with wedges + puff',
    params: { a: 'Shoot', b: 'Pass', c: 'Drive' }, body: (P) => slot(`<sakuga-tabs label="Play"><option>${P.a}</option><option>${P.b}</option><option>${P.c}</option></sakuga-tabs>`),
    actions: [{ f: 2, mouse: 'click', sel: 'button:nth-of-type(3)' }] },
  progress: { comp: 'progress', frames: 80, what: 'storm cloud rides the fill, pebbles lift, burst + check at 100%',
    params: { text: 'Ankle damage', done: 'Ankles: gone ✓', f1: 56, to: 1 },   // to < 1 stops there (e.g. 0.87 = "87%")
    body: (P) => slot(`<sakuga-progress label="${P.text}" done-label="${P.done}" style="width:300px"></sakuga-progress>`),
    actions: [{ f0: 2, f1: 'P.f1', js: 'el.set(Math.min(+P.to, +P.to * u * u * (3 - 2 * u)), true)' }] },   // true = no lag: 100% lands ON f1
  rating: { comp: 'rating', frames: 44, what: 'five stars pop in one after another, burst on five',
    params: {}, body: () => slot(`<sakuga-rating label="Rate this crossover"></sakuga-rating>`),
    actions: [{ f: 2, mouse: 'click', sel: 'button:nth-child(5)' }] },
  toast: { comp: 'toast', frames: 110, what: 'streaks in as a smear, lands in dust, wobbles, leaves by shrinking',
    params: { text: 'Ankles not found', s: 2 }, body: (P) => slot(`<sakuga-toast duration="${P.s}"></sakuga-toast>`),
    shadowCss: '.msg { overflow: visible !important; text-overflow: clip !important; white-space: nowrap; }',
    actions: [{ f: 2, js: 'el.show(P.text)' }] },
  tooltip: { comp: 'tooltip', frames: 30, what: 'hint springs out like a speech bubble with puffs',
    params: { text: 'That was a travel.' }, body: (P) => slot(`<sakuga-tooltip text="${P.text}"></sakuga-tooltip>`),
    actions: [{ f: 2, mouse: 'click', sel: '.help' }] },

  // ───────────── V2 19 ─────────────
  dropzone: { comp: 'dropzone', frames: 72, what: 'levitating 3D rocks on hover, crater slam + cubes on drop',
    params: { text: 'Drop the ball here', file: 'COACH EXPRESS' }, body: (P) => slot(`<sakuga-dropzone label="${P.text}"></sakuga-dropzone>`),
    shadowCss: HIDE('.demo-pill') + '.sub{display:none !important}',
    actions: [{ f: 2, js: 'el.setHover(true)' }, { f: 34, js: 'el.setHover(false); el.dropFile(P.file)' }] },
  command: { comp: 'command', frames: 64, what: 'cut-in with focus lines, row slice, starburst on execute',
    params: { a: 'Crossover', b: 'Step-back', c: 'Pump fake' },
    body: () => slot(`<sakuga-command></sakuga-command>`), shadowCss: HIDE('.trig'),
    setup: `el.items = [{id:'a',label:P.a,activeText:'Breaking ankles...'},{id:'b',label:P.b,activeText:'Creating space...'},{id:'c',label:P.c,activeText:'Selling it...'}]; el.filtered = [...el.items]; el.renderRows();`,
    actions: [{ f: 2, js: 'el.cutIn()' }, { f: 18, js: 'el.select(1)' }, { f: 34, js: 'el.execute(1)' }] },
  'agent-status': { comp: 'agent-status', frames: 150, what: 'status pill: thinking aura → lightning → speed lines → sparkle done',
    params: { thinking: 'Defender thinking...', tool: 'Reading the cross', streaming: 'Ankles loading...', done: 'Cooked' },
    // plan = state@frame list (their own runTurn is 0 / 1.55 / 2.8 / 4.2 s); error=1 turns the final check into a red ✕ ERROR
    params: { thinking: 'Defender thinking...', tool: 'Reading the cross', streaming: 'Ankles loading...', done: 'Cooked', plan: '', error: 0 },
    body: () => slot(`<sakuga-agent-status></sakuga-agent-status>`), shadowCss: HIDE('.nav'),
    setup: `el.addEventListener('statechange', (e) => { const l = P[e.detail.state]; if (l) el.txt.textContent = l;
              if (+P.error && e.detail.state === 'done') { el.ic.innerHTML = '<b style="color:#ff2d55;font:900 18px system-ui">✕</b>'; el.txt.style.color = '#ff2d55'; } });`,
    actions: [{ f0: 0, f1: 400, js: `if (!P.plan) { if (f === 2) el.runTurn(); return; }
               for (const it of String(P.plan).split(',')) { const [st, fr] = it.split('@'); if (+fr === f) el.setState(st); }` }] },
  select: { comp: 'select', frames: 60, what: 'katana slice opens the seam, options fan on smears, clap shut + smoke ring',
    params: { text: 'Your verdict', a: 'Travel', b: 'Clean', c: 'Carry' },
    body: (P) => slot(`<sakuga-select placeholder="${P.text}"><option value="a">${P.a}</option><option value="b">${P.b}</option><option value="c">${P.c}</option></sakuga-select>`),
    actions: [{ f: 2, js: 'el.openMenu()' }, { f: 26, js: "el.pick('b', 1)" }] },
  'pull-refresh': { comp: 'pull-refresh', frames: 60, what: 'card stretches like liquid, snaps back with splash plumes',
    body: () => slot(`<sakuga-pull-refresh></sakuga-pull-refresh>`), shadowCss: HIDE('.demo-btn'),
    actions: [{ f: 2, js: 'el.simulatePull()' }] },
  'swipe-deck': { comp: 'swipe-deck', frames: 40, what: 'card flicks off with dry-brush smear fangs + wind ribbons',
    params: { a: 'TRAVEL', b: 'CLEAN', c: 'CARRY', d: 'FLOP' }, body: () => slot(`<sakuga-swipe-deck></sakuga-swipe-deck>`), shadowCss: HIDE('.btns'),
    setup: `const L = [P.a, P.b, P.c, P.d], o = el.paintCard.bind(el); let i = 0; const map = new Map();
            el.paintCard = (e, c) => { if (!map.has(c.num)) map.set(c.num, L[map.size % 4]); o(e, { num: 'Verdict', tag: map.get(c.num), note: 'Swipe your call' }); }; el.paintCards();`,
    actions: [{ f: 4, js: 'el.flick(1)' }] },
  stepper: { comp: 'stepper', frames: 56, what: 'digits launch on afterimage echoes + motion lines',
    params: { value: 1, max: 99, steps: '2,12,22,32' },   // steps = capture frames of each +1 (sync to real footfalls)
    body: (P) => slot(`<sakuga-stepper value="${P.value}" min="0" max="${P.max}"></sakuga-stepper>`), shadowCss: HIDE('.cap'),
    actions: [{ f0: 0, f1: 400, js: "if (String(P.steps).split(',').map(Number).includes(f)) el.step(1)" }] },
  copy: { comp: 'copy', frames: 36, what: 'aim brackets pinch → 2-frame B/W flash starburst + slashes + cubes',
    params: { text: 'Copy this move' }, body: (P) => slot(`<sakuga-copy value="${P.text}"></sakuga-copy>`),
    actions: [{ f: 4, js: 'el.copy()' }] },
  accordion: { comp: 'accordion', frames: 72, what: 'seam crack → cape-whip unfold + twin wind ribbons → clap shut',
    params: { text: 'Scouting report · 3 steps' }, body: (P) => slot(`<sakuga-accordion heading="${P.text}" style="width:300px"></sakuga-accordion>`),
    setup: `const r = el.shadowRoot.querySelectorAll('.row'); const t = [['1. Hesi', '0.2 s'], ['2. Cross', '0.1 s'], ['3. Gone', 'forever']];
            r.forEach((row, i) => { if (t[i]) { row.children[0].textContent = t[i][0]; row.children[1].textContent = t[i][1]; } });`,
    actions: [{ f: 2, js: 'el.open()' }, { f: 44, js: 'el.close()' }] },
  segmented: { comp: 'segmented', frames: 60, what: 'pill dashes on 3 afterimages, skids into place with brake dust',
    params: { options: 'Hesi,Cross,Step,Gone' }, body: (P) => slot(`<sakuga-segmented options="${P.options}"></sakuga-segmented>`),
    actions: [{ f: 2, js: 'el.select(3)' }, { f: 32, js: 'el.select(0)' }] },
  composer: { comp: 'composer', frames: 64, what: 'send orb ignites a vertical cel exhaust beam launch + smoke ring',
    params: { text: 'Shoot it from the logo' }, body: () => slot(`<sakuga-composer placeholder="Ask anything..."></sakuga-composer>`), shadowCss: HIDE('.demo-btn'),
    actions: [{ f: 2, js: 'el.inp.value = P.text; el.onType(); S.later(180, () => el.send(true))' }] },
  otp: { comp: 'otp', frames: 54, what: '4-digit PIN: stamp hits, lightning links, full-row finisher',
    // at = 4 capture frames, one per cell (sync each digit to a real footfall); without it their own 220 ms combo runs
    params: { code: '0007', at: '' }, body: () => slot(`<sakuga-otp></sakuga-otp>`), shadowCss: HIDE('.demo-btn'),
    actions: [{ f0: 0, f1: 400, js: `const code = [...String(P.code)].slice(0, 4);
      if (!P.at) { if (f === 2) el.runDigits(code.join('')); return; }
      String(P.at).split(',').map(Number).forEach((af, i) => { if (af === f) { el.inputs[i].value = code[i]; el.hit(i); } });` }] },
  dialog: { comp: 'dialog', frames: 84, what: 'sky-drop on a smear into a ground-slam smoke crater, zips away as a blade',
    params: { text: 'Call the travel?', body: 'Gather + 2 steps. Count them.' }, body: (P) => slot(`<sakuga-dialog heading="${P.text}"></sakuga-dialog>`),
    shadowCss: HIDE('.trig'),
    setup: `const b = el.shadowRoot.querySelector('.inner p, .inner .msg, .inner .body'); if (b) b.textContent = P.body;
            const c = el.shadowRoot.querySelector('.confirm'); if (c) c.textContent = 'Travel'; const x = el.shadowRoot.querySelector('.cancel'); if (x) x.textContent = 'Clean';`,
    actions: [{ f: 2, js: 'el.open()' }, { f: 56, js: "el.close('confirm')" }] },
  'hold-button': { comp: 'hold-button', frames: 60, what: 'charge: suction lines, levitating rocks, stress cracks → giga shatter',
    params: { text: 'Charging the 0-step', done: 'UNLEASHED' }, body: (P) => slot(`<sakuga-hold-button label="${P.text}" done-label="${P.done}"></sakuga-hold-button>`),
    shadowCss: HIDE('.demo-btn'), actions: [{ f: 2, js: 'el.simulateCharge()' }] },
  'star-rating': { comp: 'star-rating', frames: 50, what: 'wind-charge hover, chained Z-slash, cross-nova gleam on 5',
    params: { n: 5 }, body: () => slot(`<sakuga-star-rating value="0"></sakuga-star-rating>`),
    actions: [{ f: 2, js: '+P.n >= 5 ? el.simulateFiveStar() : el.rate(+P.n, true)' }] },
  'notify-stack': { comp: 'notify-stack', frames: 84, what: 'alerts swoop in on corkscrew contrails; clear-all = missile bursts',
    params: { a: 'Ankles: lost', b: 'Defender: rebooting', c: 'Bucket: delivered', text: 'New highlight' },
    body: () => slot(`<sakuga-notify-stack></sakuga-notify-stack>`), shadowCss: HIDE('.acts'),
    setup: 'el.items = [P.c, P.b]; el.renderStack();',
    actions: [{ f: 2, js: 'el.incoming(P.a)' }, { f: 44, js: 'el.clearAll()' }] },
  popover: { comp: 'popover', frames: 70, what: 'seam smoke → 3D scroll unfurl → rolls shut into a smoke ring',
    params: { text: 'Coach notes', a: 'Gather', b: 'Step 1', c: 'Step 2' }, body: (P) => slot(`<sakuga-popover label="${P.text}"></sakuga-popover>`),
    setup: `el.shadowRoot.querySelectorAll('.item').forEach((b, i) => { b.textContent = [P.a, P.b, P.c][i] || b.textContent; });`,
    actions: [{ f: 2, js: 'el.open()' }, { f: 42, js: 'el.close()' }] },
  sortable: { comp: 'sortable', frames: 50, what: 'row lifts in 3D, target brackets, mecha exhaust lock slam',
    params: { a: '01 · Pump fake', b: '02 · Rip through', c: '03 · And-one' },
    body: () => slot(`<sakuga-sortable></sakuga-sortable>`), shadowCss: HIDE('.foot'),
    setup: 'el.items = [P.a, P.b, P.c]; el.rebuildRows();', actions: [{ f: 2, js: 'el.simulateSwap(0, 1)' }] },
  dial: { comp: 'dial', frames: 96, what: 'tachometer: needle shakes, sparks + lightning, Overdrive burst + redline at MAX',
    body: () => slot(`<sakuga-dial value="0"></sakuga-dial>`), shadowCss: HIDE('.presets'),
    actions: [{ f: 2, js: 'el.simulateOverdrive()' }] },

  // ───────────── raw FX primitives (no control, called through window.SakugaFX) ─────────────
  // x, y in CSS px of the 360x640 view (device px = x3). k = size.
  'fx-beam': { comp: 'button', fx: true, frames: 30, what: 'beamJet: vertical cel exhaust beam + smokeRingWisp (deep three / launch)',
    params: { x: 180, y: 470, k: 1.8 },
    actions: [{ f: 1, js: 'const k=+P.k; S.ignitionFlare(+P.x, +P.y, {r: 74*k}); S.beamJet(+P.x, +P.y, {height: 230*k, width: 40*k, life: 0.62}); S.later(160, () => S.smokeRingWisp(+P.x, +P.y - 60*k, {r: 34*k}));' }] },
  'fx-slam': { comp: 'button', fx: true, frames: 34, what: 'groundSlamSmoke + yutaponCubes + impactRays (dunk landing)',
    params: { x: 180, y: 400, k: 0.95 },
    actions: [{ f: 1, js: 'const k=+P.k, x=+P.x, y=+P.y; S.impactRays(x, y-30*k, {innerR: 60*k, outerR: 200*k}); S.groundSlamSmoke(x, y, {halfW: 130*k, height: 120*k, life: 0.8}); S.yutaponCubes(x, y-10*k, {n: 14, speed: 300*k, size: 16*k, dir: -Math.PI/2, arc: 2.6});' }] },
  'fx-puffs': { comp: 'button', fx: true, frames: 34, what: 'puff + smokePlume + brakeDust (sneaker smoke on a first step)',
    params: { x: 200, y: 400, k: 1.0, dir: 1 },
    actions: [{ f: 1, js: 'const k=+P.k, x=+P.x, y=+P.y, d=+P.dir; S.brakeDust(x, y, {dir: d, scale: 1.3*k}); S.puff(x - d*30*k, y - 6*k, {size: 15*k, n: 6, vx: -d*60*k, vy: -20*k, life: 0.9}); S.smokePlume(x - d*20*k, y - 10*k, {ang: d > 0 ? -2.5 : -0.64, startR: 30*k, len: 110*k, headR: 30*k});' }] },
  'fx-focus': { comp: 'button', fx: true, frames: 20, what: 'focusLines: radial manga speed lines around a centre (spotlight a player)',
    params: { x: 180, y: 320, rx: 120, ry: 170 }, actions: [{ f: 1, js: 'S.focusLines(+P.x, +P.y, {rx: +P.rx, ry: +P.ry, outer: 520, n: 56, life: 0.62})' }] },
  'fx-bolt': { comp: 'button', fx: true, frames: 20, what: 'kutsunaBolt + animeBolt: branching lightning between two points (pass, link)',
    params: { x0: 70, y0: 250, x1: 290, y1: 400 }, actions: [{ f: 1, js: 'S.kutsunaBolt(+P.x0, +P.y0, +P.x1, +P.y1, {width: 14, jag: 30, branches: 3, life: 0.5})' }, { f: 6, js: 'S.animeBolt(+P.x0, +P.y0 + 20, +P.x1, +P.y1 + 20, {width: 16, life: 0.34})' }] },
  'fx-nova': { comp: 'button', fx: true, frames: 22, what: 'starNova + kira: cross-nova gleam (5-star moment, shine on a ring/ball)',
    params: { x: 180, y: 320, k: 1.6 }, actions: [{ f: 1, js: 'const k=+P.k; S.starNova(+P.x, +P.y, {r: 90*k, life: 0.5}); S.kira(+P.x + 70*k, +P.y - 50*k, {r: 14*k}); S.kira(+P.x - 60*k, +P.y + 40*k, {r: 10*k});' }] },
  'fx-zslash': { comp: 'button', fx: true, frames: 18, what: 'zSlash + slash crescents (a crossover cut)',
    params: { x: 180, y: 320, k: 1.5 }, actions: [{ f: 1, js: 'const k=+P.k; S.zSlash(+P.x, +P.y, 200*k, 60*k, {life: 0.36});' }, { f: 4, js: 'const k=+P.k; S.slash(+P.x + 20*k, +P.y + 40*k, {len: 140*k, ang: -0.4, thick: 18*k});' }] },
  'fx-flash': { comp: 'button', fx: true, frames: 18, what: 'impactFlash + inkBurst (contact frame: block, ankle snap)',
    params: { x: 180, y: 320, k: 1.6 }, actions: [{ f: 1, js: 'const k=+P.k; S.impactFlash(+P.x, +P.y, {r: 96*k, life: 0.4}); S.inkBurst(+P.x, +P.y, {r: 140*k, spikes: 18, life: 0.42});' }] },
  'fx-wind': { comp: 'button', fx: true, frames: 22, what: 'capeVortex + windRibbon + windSpear (a spin move, a cape-whip cross)',
    params: { x: 170, y: 320, k: 1.0 }, actions: [{ f: 1, js: 'const k=+P.k; S.capeVortex(+P.x, +P.y, {dir: 1, scale: 1.4*k, life: 0.4}); S.windRibbon(+P.x - 40*k, +P.y - 30*k, {len: 170*k, ang: -0.2, curl: 1, thick: 13*k, life: 0.55}); S.windRibbon(+P.x - 20*k, +P.y + 40*k, {len: 150*k, ang: 0.15, curl: -1, thick: 11*k, life: 0.5}); S.windSpear(+P.x + 40*k, +P.y, {dir: 1, len: 150*k, thick: 9*k});' }] },
  'fx-splash': { comp: 'button', fx: true, frames: 26, what: 'splashCrown + liquidBurst (swish = splash, sweat drop)',
    params: { x: 180, y: 380, k: 1.5 }, actions: [{ f: 1, js: 'const k=+P.k; S.splashCrown(+P.x, +P.y, {w: 140*k, h: 70*k, life: 0.8}); S.liquidBurst(+P.x, +P.y + 10*k, {halfW: 130*k, topH: 60*k, life: 0.8});' }] },
  'fx-contrail': { comp: 'button', fx: true, frames: 30, what: 'itanoContrail: corkscrew missile trail (a lob pass, an alley-oop)',
    params: { x0: 60, y0: 520, x1: 300, y1: 160 },
    actions: [{ f: 1, js: 'const x0=+P.x0,y0=+P.y0,x1=+P.x1,y1=+P.y1; S.itanoContrail((t) => [x0+(x1-x0)*t + Math.sin(t*14)*26*(1-t), y0+(y1-y0)*t - Math.sin(t*Math.PI)*120], {width: 18, life: 0.8, flightFrac: 0.7, cardW: 30, cardH: 30});' }] },
  'fx-backfire': { comp: 'button', fx: true, frames: 24, what: 'dialBackfire + mechaExhaust: twin exhaust blasts (TURBO kick, explosive first step)',
    params: { x: 180, y: 340, k: 1.0 }, actions: [{ f: 1, js: 'const k=+P.k; S.dialBackfire(+P.x, +P.y, 80*k, {big: true, life: 0.5});' }, { f: 8, js: 'const k=+P.k; S.mechaExhaust(+P.x, +P.y + 60*k, 110*k, {life: 0.4});' }] },
};

module.exports = { SCENES, THEMES };
