/* PropKit: shared building blocks for Props v2 (HTML/CSS/GSAP, rendered by render.js, frame-exact via tl.seek).
 * A prop page defines window.PROP = { dur, params, build(tl, P, U) }. In the browser preview (open the html directly
 * or in HyperFrames Studio) PropKit.preview() plays it in real time; render.js calls PropKit.mount() + seek(t).
 *
 * U (utilities passed to build):
 *   U.cam                       {x, y, r, z, flash}: the camera; comp.py applies it to footage + prop (whole picture)
 *   U.shake(tl, at, o)          decaying camera shake (stamp slam / heavy landing)      o: {amp, rot, dur, zoom}
 *   U.flash(tl, at, a, dur)     white impact flash on the camera
 *   U.slap(tl, holder, at, o)   a physical object thrown onto the screen: falls accelerating, contacts (squash, the
 *                               shadow snaps tight), settles with a micro-bounce and a paper flap. o: {x, y, rot, scale, dur, shake}
 *   U.paper(el, o)              paper grain + fibres + crumple lighting + fold creases + sheen overlay on a .paper
 *   U.stamp(parent, o)          rubber stamp (SVG, rough uneven edge, speckle, ink bleed) -> {el, bleed}; U.slam(tl, st, at, o)
 *   U.scribble(tl, path, at, d) pen stroke drawn on (path needs pathLength=1)
 *   U.write(tl, el, at, d)      handwriting reveal (left -> right wipe)
 *   U.coffee(parent, o)         coffee ring stain
 *   U.highlight(parent, o)      highlighter swipe -> el; animate scaleX
 *   U.barcode(parent, o)        barcode from a seed string
 *   U.guilloche(parent, o)      security-paper line pattern
 *   U.speedLines(parent, o)     radial speed lines that flicker per frame (deterministic)
 *   U.burst(parent, o)          comic starburst polygon
 *   U.svg(tag, attrs, parent)   create an SVG node
 *   U.onFrame(fn)               per-frame hook fn(t, f) (procedural flicker, pinned tracks)
 *   U.pin(el, track)            follow a footage track [[a, b, tx, ty], ...] per frame (similarity transform)
 *   U.fit(el, maxW)             shrink font-size until the text fits maxW
 *   U.rnd(seed)                 seeded PRNG
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  let uid = 0;
  const frameHooks = [];
  const cam = { x: 0, y: 0, r: 0, z: 1, flash: 0 };
  let master = null, fps = 30;

  function rnd(seed) {
    let s = (typeof seed === 'string' ? [...seed].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7) : seed) >>> 0;
    return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function svg(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  }
  function div(cls, parent, css) {
    const e = document.createElement('div'); if (cls) e.className = cls;
    if (css) Object.assign(e.style, css); if (parent) parent.appendChild(e); return e;
  }

  // ---------------------------------------------------------------- camera
  function shake(tl, at, o = {}) {
    const amp = o.amp ?? 26, rot = o.rot ?? 1.1, dur = o.dur ?? 0.42, zoom = o.zoom ?? 0.035, R = rnd(o.seed ?? Math.floor(at * 1000));
    const n = Math.max(3, Math.round(dur * 30));
    tl.set(cam, { z: 1 + zoom }, at);
    tl.to(cam, { z: 1, duration: dur * 0.9, ease: 'power2.out' }, at);
    for (let i = 0; i < n; i++) {
      const k = Math.pow(1 - i / n, 1.6), sgn = i % 2 ? -1 : 1;
      tl.set(cam, { x: sgn * amp * k * (0.6 + 0.4 * R()), y: (R() - 0.5) * 2 * amp * 0.8 * k, r: (R() - 0.5) * 2 * rot * k }, at + i / 30);
    }
    tl.set(cam, { x: 0, y: 0, r: 0 }, at + n / 30);
  }
  function flash(tl, at, a = 0.55, dur = 0.12) {
    tl.set(cam, { flash: a }, at);
    tl.to(cam, { flash: 0, duration: dur, ease: 'power2.out' }, at + 1 / 30);
  }

  // ---------------------------------------------------------------- physical landing
  function slap(tl, holder, at, o = {}) {
    const paper = holder.querySelector('.paper');
    const dur = o.dur ?? 0.22, rot = o.rot ?? -4, scale = o.scale ?? 1;
    const from = { x: o.fromX ?? 380, y: o.fromY ?? -520, rotation: rot + (o.spin ?? 16), scale: scale * (o.fromScale ?? 1.32) };
    tl.set(holder, { autoAlpha: 1 }, at);
    tl.fromTo(holder, { ...from, '--lift': 1 }, { x: 0, y: 0, rotation: rot, scale: scale * 0.975, '--lift': 0, duration: dur, ease: 'power3.in' }, at);
    const c = at + dur;
    // contact: squash then settle with a micro-bounce (the shadow lifts a hair and lands again)
    tl.to(holder, { scale: scale, duration: 0.30, ease: 'elastic.out(1.15, 0.42)' }, c);
    tl.to(holder, { rotation: rot + (o.settle ?? 1.6), duration: 0.09, ease: 'power2.out' }, c);
    tl.to(holder, { rotation: rot, duration: 0.42, ease: 'elastic.out(1, 0.5)' }, c + 0.09);
    tl.to(holder, { '--lift': 0.10, duration: 0.07, ease: 'power2.out' }, c);
    tl.to(holder, { '--lift': 0, duration: 0.12, ease: 'power2.in' }, c + 0.07);
    if (paper) {   // the sheet flaps: it was bent by the air, it slaps flat and wobbles once
      tl.fromTo(paper, { transformPerspective: o.persp ?? 1500, rotationX: o.flapFrom ?? 26, rotationY: o.twistFrom ?? -10 },
        { rotationX: o.tiltX ?? 0, rotationY: o.tiltY ?? 0, duration: 0.62, ease: 'elastic.out(1.1, 0.38)' }, c - 0.06);
    }
    if (o.shake !== false) shake(tl, c, { amp: o.shakeAmp ?? 9, rot: 0.35, dur: 0.22, zoom: 0.012, seed: 11 });
    return c;
  }

  // ---------------------------------------------------------------- paper
  function paper(el, o = {}) {
    const w = o.w ?? el.offsetWidth, h = o.h ?? el.offsetHeight, id = 'pp' + (++uid), R = rnd(o.seed ?? uid * 97);
    const s = svg('svg', { class: 'tex', width: w, height: h, viewBox: `0 0 ${w} ${h}` });
    const d = svg('defs', {}, s);
    // grain
    const fg = svg('filter', { id: id + 'g', x: 0, y: 0, width: w, height: h, filterUnits: 'userSpaceOnUse' }, d);
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: o.grainFreq ?? 0.85, numOctaves: 2, seed: (o.seed ?? 3) + 1 }, fg);
    svg('feColorMatrix', { type: 'matrix', values: `0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 ${o.grain ?? 0.55} 0` }, fg);
    svg('rect', { width: w, height: h, filter: `url(#${id}g)`, fill: '#000', opacity: o.grainOpacity ?? 0.20 }, s);
    // crumple: low-frequency height field lit from the top-left
    if ((o.crumple ?? 0.6) > 0) {
      const fc = svg('filter', { id: id + 'c', x: 0, y: 0, width: w, height: h, filterUnits: 'userSpaceOnUse', 'color-interpolation-filters': 'sRGB' }, d);
      svg('feTurbulence', { type: 'fractalNoise', baseFrequency: o.crumpleFreq ?? '0.0065 0.009', numOctaves: 4, seed: o.seed ?? 3, result: 'n' }, fc);
      const L = svg('feDiffuseLighting', { in: 'n', surfaceScale: o.crumpleDepth ?? 5.5, diffuseConstant: 1.08, 'lighting-color': '#fff', result: 'l' }, fc);
      svg('feDistantLight', { azimuth: 235, elevation: o.lightElev ?? 52 }, L);
      svg('feColorMatrix', { in: 'l', type: 'matrix', values: '1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 0 1' }, fc);
      svg('rect', { width: w, height: h, filter: `url(#${id}c)`, opacity: o.crumple ?? 0.6 }, s);
    }
    // fibres: short curved strands, very faint (you only see them when you pause)
    const nF = o.fibres ?? Math.round(w * h / 9000);
    const gF = svg('g', { stroke: o.fibreColor ?? '#6b5a3a', 'stroke-width': 0.9, fill: 'none', opacity: 0.16 }, s);
    for (let i = 0; i < nF; i++) {
      const x = R() * w, y = R() * h, a = R() * 6.28, l = 8 + R() * 22, b = (R() - 0.5) * 10;
      svg('path', { d: `M${x} ${y} q${Math.cos(a) * l / 2 + b} ${Math.sin(a) * l / 2 - b} ${Math.cos(a) * l} ${Math.sin(a) * l}` }, gF);
    }
    // fold creases: a dark valley + a light ridge, and one facet a touch darker (it sits at a different angle to the light)
    for (const f of o.folds || []) {
      const [x1, y1, x2, y2] = f;
      const nx = -(y2 - y1), ny = x2 - x1, nl = Math.hypot(nx, ny) || 1, ox = nx / nl, oy = ny / nl;
      // the darker facet: the half-plane on one side of the crease, clipped to a sane size
      const ex = (x2 - x1) * 3, ey = (y2 - y1) * 3, F = 3000;
      svg('polygon', { points: `${x1 - ex} ${y1 - ey} ${x2 + ex} ${y2 + ey} ${x2 + ex + ox * F} ${y2 + ey + oy * F} ${x1 - ex + ox * F} ${y1 - ey + oy * F}`,
        fill: '#000', 'fill-opacity': f[4] ?? 0.05 }, s);
      svg('line', { x1, y1, x2, y2, stroke: '#000', 'stroke-width': 3.2, opacity: 0.16, filter: '' }, s);
      const hl = svg('line', { x1: x1 + ox * 2.2, y1: y1 + oy * 2.2, x2: x2 + ox * 2.2, y2: y2 + oy * 2.2, stroke: '#fff', 'stroke-width': 1.6, opacity: 0.9 }, s);
      hl.style.mixBlendMode = 'screen';
    }
    // edge darkening (paper edges catch dirt / shade)
    const gid = id + 'v';
    const rg = svg('radialGradient', { id: gid, cx: '50%', cy: '45%', r: '75%' }, d);
    svg('stop', { offset: '60%', 'stop-color': '#fff' }, rg); svg('stop', { offset: '100%', 'stop-color': o.edge ?? '#d9d0bb' }, rg);
    svg('rect', { width: w, height: h, fill: `url(#${gid})` }, s);
    el.appendChild(s);
    if (o.sheen !== false) div('sheen', el);
    return s;
  }

  // ---------------------------------------------------------------- rubber stamp
  function stamp(parent, o = {}) {
    const w = o.w ?? 520, h = o.h ?? 190, id = 'st' + (++uid), col = o.color ?? 'var(--stamp-red)';
    const wrap = div('abs ink stamp', parent, { left: (o.x ?? 0) + 'px', top: (o.y ?? 0) + 'px', width: w + 'px', height: h + 'px',
      transform: `rotate(${o.rot ?? -12}deg)`, opacity: 0, color: col });
    const s = svg('svg', { width: w + 40, height: h + 40, viewBox: `-20 -20 ${w + 40} ${h + 40}`, style: 'position:absolute;left:-20px;top:-20px;overflow:visible' }, wrap);
    const d = svg('defs', {}, s);
    const f = svg('filter', { id, x: -20, y: -20, width: w + 40, height: h + 40, filterUnits: 'userSpaceOnUse' }, d);
    const sd = o.seed ?? uid * 13;
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: o.edgeFreq ?? 0.045, numOctaves: 2, seed: sd, result: 't1' }, f);
    svg('feDisplacementMap', { in: 'SourceGraphic', in2: 't1', scale: o.rough ?? 7, xChannelSelector: 'R', yChannelSelector: 'G', result: 'd' }, f);
    const bleed = svg('feGaussianBlur', { in: 'd', stdDeviation: o.bleed0 ?? 0.5, result: 'bl' }, f);
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: o.speckFreq ?? 0.16, numOctaves: 2, seed: sd + 1, result: 't2' }, f);
    const k = o.speckle ?? 1;   // 0 = solid ink, 1 = normal wear, 2 = very worn
    svg('feColorMatrix', { in: 't2', type: 'matrix', values: `0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -14 0 0 0 ${14 * (0.66 - 0.06 * k) + 1}`, result: 'sp' }, f);
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: 0.011, numOctaves: 2, seed: sd + 2, result: 't3' }, f);
    svg('feColorMatrix', { in: 't3', type: 'matrix', values: `0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  ${2.4 * (o.patchy ?? 1)} 0 0 0 ${0.05 + (1 - (o.patchy ?? 1)) * 0.9}`, result: 'pt' }, f);
    svg('feComposite', { in: 'bl', in2: 'sp', operator: 'in', result: 'i1' }, f);
    svg('feComposite', { in: 'i1', in2: 'pt', operator: 'in' }, f);
    const g = svg('g', { filter: `url(#${id})`, fill: 'currentColor', stroke: 'currentColor' }, s);
    g.style.color = col;
    const bw = o.border ?? 11;
    if (bw) {
      svg('rect', { x: bw / 2, y: bw / 2, width: w - bw, height: h - bw, rx: o.radius ?? 14, fill: 'none', 'stroke-width': bw }, g);
      if (o.double !== false) svg('rect', { x: bw + 9, y: bw + 9, width: w - 2 * bw - 18, height: h - 2 * bw - 18, rx: Math.max(2, (o.radius ?? 14) - 8), fill: 'none', 'stroke-width': Math.max(3, bw * 0.38) }, g);
    }
    const lines = o.lines || [{ t: o.text ?? 'DENIED', size: h * 0.55 }];
    const tot = lines.reduce((a, L) => a + L.size * (L.lh ?? 0.98), 0);
    let y = h / 2 - tot / 2;
    for (const L of lines) {
      y += L.size * (L.lh ?? 0.98);
      const t = svg('text', { x: w / 2, y: y - L.size * 0.13, 'text-anchor': 'middle', 'font-family': L.font ?? o.font ?? 'Anton', 'font-size': L.size,
        'letter-spacing': L.ls ?? 2, stroke: 'none', 'font-weight': L.weight ?? 400 }, g);
      t.textContent = L.t;
      if (L.w) t.setAttribute('textLength', L.w), t.setAttribute('lengthAdjust', 'spacingAndGlyphs');
    }
    // the stamp block's shadow (only while it comes down)
    const sh = div('abs', parent, { left: (o.x ?? 0) - 20 + 'px', top: (o.y ?? 0) - 20 + 'px', width: w + 40 + 'px', height: h + 40 + 'px', background: 'rgba(0,0,0,.55)',
      borderRadius: '24px', filter: 'blur(26px)', opacity: 0, transform: `rotate(${o.rot ?? -12}deg)` });
    return { el: wrap, bleed, shadow: sh, rot: o.rot ?? -12, opacity: o.opacity ?? 0.9 };
  }
  // the stamp comes down (its block shadow grows and darkens), SLAMS (ink appears, the camera shakes, ink bleeds a bit)
  function slam(tl, st, at, o = {}) {
    tl.fromTo(st.shadow, { opacity: 0, scale: 1.7 }, { opacity: 0.55, scale: 1.04, duration: 0.14, ease: 'power3.in' }, at - 0.14);
    tl.set(st.shadow, { opacity: 0 }, at);
    tl.fromTo(st.el, { opacity: st.opacity, scale: o.from ?? 1.16, rotation: st.rot + (o.twist ?? 3) },
      { scale: 1, rotation: st.rot, duration: 0.10, ease: 'power2.out' }, at);
    tl.set(st.el, { opacity: 0 }, 0); tl.set(st.el, { opacity: st.opacity }, at);
    tl.fromTo(st.bleed, { attr: { stdDeviation: 0.35 } }, { attr: { stdDeviation: o.bleed ?? 1.25 }, duration: 0.6, ease: 'power2.out' }, at);
    if (o.paper) {   // the paper takes the hit
      tl.to(o.paper, { scale: 0.975, duration: 0.04, ease: 'power2.out' }, at);
      tl.to(o.paper, { scale: 1, duration: 0.35, ease: 'elastic.out(1.2, 0.4)' }, at + 0.04);
    }
    if (o.shake !== false) shake(tl, at, { amp: o.amp ?? 30, rot: o.rotAmp ?? 1.4, dur: o.dur ?? 0.45, zoom: o.zoom ?? 0.045, seed: o.seed ?? 5 });
    if (o.flash) flash(tl, at, o.flash, 0.10);
  }

  // ---------------------------------------------------------------- pen / marker
  function scribble(tl, path, at, d = 0.4, ease = 'power1.inOut') {
    path.setAttribute('pathLength', 1); path.style.strokeDasharray = '1 1';
    tl.fromTo(path, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease }, at);
  }
  function write(tl, el, at, d = 0.5) {
    tl.fromTo(el, { clipPath: 'inset(-30% 100% -30% -5%)' }, { clipPath: 'inset(-30% -5% -30% -5%)', duration: d, ease: 'power1.inOut' }, at);
  }
  function coffee(parent, o = {}) {
    const r = o.r ?? 110, id = 'cf' + (++uid), sz = r * 2 + 60;
    const s = svg('svg', { width: sz, height: sz, viewBox: `0 0 ${sz} ${sz}`, class: 'abs ink', style: `left:${(o.x ?? 0) - sz / 2}px;top:${(o.y ?? 0) - sz / 2}px;opacity:${o.opacity ?? 0.85}` }, parent);
    const d = svg('defs', {}, s);
    const f = svg('filter', { id, x: 0, y: 0, width: sz, height: sz, filterUnits: 'userSpaceOnUse' }, d);
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: 0.03, numOctaves: 3, seed: o.seed ?? 4, result: 't' }, f);
    svg('feDisplacementMap', { in: 'SourceGraphic', in2: 't', scale: 14, xChannelSelector: 'R', yChannelSelector: 'G', result: 'd' }, f);
    svg('feGaussianBlur', { in: 'd', stdDeviation: 1.1 }, f);
    const rg = svg('radialGradient', { id: id + 'r' }, d);
    svg('stop', { offset: '70%', 'stop-color': 'rgba(150,95,40,0.10)' }, rg); svg('stop', { offset: '97%', 'stop-color': 'rgba(130,78,30,0.22)' }, rg);
    svg('stop', { offset: '100%', 'stop-color': 'rgba(130,78,30,0)' }, rg);
    const g = svg('g', { filter: `url(#${id})` }, s);
    svg('circle', { cx: sz / 2, cy: sz / 2, r: r, fill: `url(#${id}r)` }, g);
    svg('circle', { cx: sz / 2, cy: sz / 2, r: r, fill: 'none', stroke: 'rgba(115,66,22,0.55)', 'stroke-width': 5 }, g);
    svg('path', { d: `M${sz / 2 - r * 0.96} ${sz / 2 + 18} a${r * 0.98} ${r * 0.98} 0 0 0 ${r * 1.5} ${r * 0.74}`, fill: 'none', stroke: 'rgba(115,66,22,0.35)', 'stroke-width': 3 }, g);
    return s;
  }
  function highlight(parent, o = {}) {
    const id = 'hl' + (++uid), w = o.w ?? 300, h = o.h ?? 50;
    const s = svg('svg', { width: w + 20, height: h + 20, viewBox: `-10 -10 ${w + 20} ${h + 20}`, class: 'abs ink', style: `left:${(o.x ?? 0) - 10}px;top:${(o.y ?? 0) - 10}px;transform-origin:10px 50%;transform:rotate(${o.rot ?? -1}deg)` }, parent);
    const f = svg('filter', { id, x: -10, y: -10, width: w + 20, height: h + 20, filterUnits: 'userSpaceOnUse' }, svg('defs', {}, s));
    svg('feTurbulence', { type: 'fractalNoise', baseFrequency: '0.02 0.18', numOctaves: 2, seed: 7, result: 't' }, f);
    svg('feDisplacementMap', { in: 'SourceGraphic', in2: 't', scale: 9, xChannelSelector: 'R', yChannelSelector: 'G' }, f);
    svg('rect', { x: 0, y: 0, width: w, height: h, rx: 6, fill: o.color ?? 'rgba(255,226,0,0.92)', filter: `url(#${id})` }, s);
    return s;
  }
  function barcode(parent, o = {}) {
    const w = o.w ?? 300, h = o.h ?? 80, R = rnd(o.seed ?? 'COACH');
    const s = svg('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: 'abs', style: `left:${o.x ?? 0}px;top:${o.y ?? 0}px` }, parent);
    let x = 0;
    while (x < w) {
      const bw = [1.6, 1.6, 3.2, 4.8][Math.floor(R() * 4)], gap = [1.6, 3.2, 1.6, 4.8][Math.floor(R() * 4)];
      if (x + bw > w) break;
      svg('rect', { x, y: 0, width: bw, height: h, fill: o.color ?? '#111' }, s); x += bw + gap;
    }
    return s;
  }
  function guilloche(parent, o = {}) {
    const w = o.w, h = o.h;
    const s = svg('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: 'abs', style: `left:0;top:0;opacity:${o.opacity ?? 0.5}` }, parent);
    for (let k = 0; k < (o.n ?? 26); k++) {
      let d = '';
      for (let x = 0; x <= w; x += 6) {
        const y = k * (h / (o.n ?? 26)) + Math.sin(x / (o.period ?? 38) + k * 0.7) * (o.amp ?? 16) + Math.sin(x / 9.5 + k) * 3;
        d += (x ? 'L' : 'M') + x + ' ' + y.toFixed(1);
      }
      svg('path', { d, fill: 'none', stroke: o.color ?? '#7fb79a', 'stroke-width': 0.9 }, s);
    }
    return s;
  }

  // ---------------------------------------------------------------- barrier tape (glossy plastic, repeated text)
  function tape(parent, o = {}) {
    const x1 = o.x1, y1 = o.y1, x2 = o.x2, y2 = o.y2, h = o.h ?? 104, len = Math.hypot(x2 - x1, y2 - y1), ang = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;
    const el = div('abs', parent, { left: x1 + 'px', top: (y1 - h / 2) + 'px', width: len + 'px', height: h + 'px', transformOrigin: '0 50%',
      transform: `rotate(${ang}deg)`, background: o.color ?? '#f6d10a', overflow: 'hidden', whiteSpace: 'nowrap',
      boxShadow: o.shadow ?? '0 14px 18px rgba(0,0,0,.45)' });
    const txt = div('', el, { position: 'absolute', left: (o.offset ?? -40) + 'px', top: '50%', transform: 'translateY(-50%)',
      font: o.font ?? `400 ${Math.round(h * 0.56)}px/1 Anton`, letterSpacing: '.06em', color: o.ink ?? '#111' });
    txt.textContent = Array(14).fill(o.text ?? 'POLICE LINE  ·  DO NOT CROSS  ·  ').join('');
    // plastic: sheen band + stretch wrinkles + darker edges
    div('', el, { position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,.28) 0, rgba(255,255,255,.0) 14%, rgba(255,255,255,.38) 30%, rgba(255,255,255,0) 46%, rgba(0,0,0,0) 80%, rgba(0,0,0,.30) 100%)' });
    div('', el, { position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: o.wrinkle ?? 0.55,
      background: 'repeating-linear-gradient(97deg, rgba(0,0,0,0) 0 37px, rgba(0,0,0,.10) 44px, rgba(255,255,255,0) 52px, rgba(0,0,0,0) 91px), repeating-linear-gradient(84deg, rgba(0,0,0,0) 0 120px, rgba(0,0,0,.08) 131px, rgba(0,0,0,0) 150px)' });
    el.dataset.ang = ang;
    return el;
  }
  // the tape is pulled across the frame and snaps taut (overshoot wobble)
  function pullTape(tl, el, at, d = 0.16) {
    const ang = +el.dataset.ang;
    tl.fromTo(el, { scaleX: 0, rotation: ang + 4 }, { scaleX: 1, rotation: ang, duration: d, ease: 'power3.out' }, at);
    tl.to(el, { y: 10, duration: 0.07, ease: 'power2.out' }, at + d).to(el, { y: 0, duration: 0.4, ease: 'elastic.out(1.4, 0.3)' }, at + d + 0.07);
  }

  // ---------------------------------------------------------------- LOUD kit
  function speedLines(parent, o = {}) {
    const w = o.w ?? 1080, h = o.h ?? 1920, cx = o.cx ?? w / 2, cy = o.cy ?? h / 2, n = o.n ?? 70;
    const s = svg('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: 'abs', style: `left:${o.x ?? 0}px;top:${o.y ?? 0}px;opacity:0` }, parent);
    const g = svg('g', { fill: o.color ?? '#fff' }, s);
    const lines = [];
    for (let i = 0; i < n; i++) lines.push(svg('polygon', {}, g));
    const R0 = o.r0 ?? 300, R1 = o.r1 ?? 1600;
    onFrame((t, f) => {
      const R = rnd(1000 + Math.floor(f / (o.every ?? 2)));
      lines.forEach((p) => {
        const a = R() * 6.2832, wd = (o.width ?? 0.012) * (0.4 + R()), r0 = R0 * (0.85 + R() * 0.5);
        p.setAttribute('points', `${cx + Math.cos(a) * r0} ${cy + Math.sin(a) * r0} ${cx + Math.cos(a - wd) * R1} ${cy + Math.sin(a - wd) * R1} ${cx + Math.cos(a + wd) * R1} ${cy + Math.sin(a + wd) * R1}`);
      });
    });
    return s;
  }
  function burst(parent, o = {}) {
    const w = o.w ?? 600, h = o.h ?? 600, n = o.n ?? 18, R = rnd(o.seed ?? 9);
    const s = svg('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: 'abs', style: `left:${o.x ?? 0}px;top:${o.y ?? 0}px;overflow:visible` }, parent);
    let pts = '';
    for (let i = 0; i < n * 2; i++) {
      const a = (i / (n * 2)) * 6.2832 + (o.phase ?? 0), r = i % 2 ? (o.inner ?? 0.62) * (0.9 + R() * 0.2) : 1 * (0.88 + R() * 0.24);
      pts += `${w / 2 + Math.cos(a) * r * w / 2},${h / 2 + Math.sin(a) * r * h / 2} `;
    }
    svg('polygon', { points: pts, fill: o.fill ?? '#ffd400', stroke: o.stroke ?? '#000', 'stroke-width': o.sw ?? 10, 'stroke-linejoin': 'round' }, s);
    return s;
  }
  // a 2-frame sakuga "impact frame": the element goes black/white for 2 frames
  function impact(tl, el, at, frames = 2) {
    tl.set(el, { filter: 'invert(1) grayscale(1) contrast(3)' }, at);
    tl.set(el, { filter: 'none' }, at + frames / 30);
  }

  function onFrame(fn) { frameHooks.push(fn); }
  function pin(el, track, f0 = 0) {
    el.style.transformOrigin = '0 0';
    onFrame((t, f) => { const k = track[Math.max(0, Math.min(track.length - 1, f - f0))]; if (k) el.style.transform = `matrix(${k[0]},${k[1]},${-k[1]},${k[0]},${k[2]},${k[3]})`; });
  }
  function fit(el, maxW, minPx = 10) {
    let fs = parseFloat(getComputedStyle(el).fontSize);
    while (el.scrollWidth > maxW && fs > minPx) { fs -= 1; el.style.fontSize = fs + 'px'; }
  }

  const U = { cam, shake, flash, slap, paper, stamp, slam, scribble, write, coffee, highlight, barcode, guilloche, speedLines, burst, impact, tape, pullTape,
    svg, div, onFrame, pin, fit, rnd };

  function applyParams(P) {
    document.querySelectorAll('[data-p]').forEach((e) => { const k = e.dataset.p; if (P[k] !== undefined) e.textContent = P[k]; });
  }
  function mergeParams(over) {
    const P = { ...(window.PROP.params || {}) };
    for (const [k, v] of Object.entries(over || {})) P[k] = (typeof P[k] === 'number' && v !== '' && !isNaN(+v)) ? +v : v;
    return P;
  }
  async function mount(over) {
    const P = mergeParams(over);
    applyParams(P);
    await document.fonts.ready;
    await Promise.all([...document.images].map((im) => im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; })));
    master = gsap.timeline({ paused: true });
    const events = {};
    U.event = (name, t) => { events[name] = +t.toFixed(3); };
    window.PROP.build(master, P, U);
    master.set({}, {}, window.PROP.dur ?? 4);   // pin the timeline length
    // images created inside build() (kit PNGs) must be loaded before the first frame is captured
    await Promise.all([...document.images].map((im) => im.complete ? (im.decode ? im.decode().catch(() => 0) : 0) : new Promise((r) => { im.onload = im.onerror = r; })));
    seek(0);
    return { dur: window.PROP.dur ?? master.duration(), params: P, events };
  }
  function seek(t) {
    master.seek(t, true);
    const f = Math.round(t * fps);
    for (const fn of frameHooks) fn(t, f);
    return { ...cam };
  }
  // real-time preview when the page is opened by hand (no render.js): camera applied to the body
  async function preview() {
    const q = Object.fromEntries(new URLSearchParams(location.search));
    const info = await mount(q);
    document.body.style.background = q.bg || '#4b5a6e';
    const t0 = performance.now();
    const loop = () => {
      const t = ((performance.now() - t0) / 1000) % (info.dur + 0.8);
      const c = seek(Math.min(t, info.dur));
      document.body.style.transform = `translate(${c.x}px,${c.y}px) rotate(${c.r}deg) scale(${c.z})`;
      requestAnimationFrame(loop);
    };
    loop();
  }
  window.PropKit = { mount, seek, preview, U };
  window.addEventListener('load', () => { if (!navigator.webdriver) preview(); });
})();
