// Hand-drawn 2D engine: ink brush, gouache, paper grain, smoke washes.
const VERT = location.search.includes('vertical'); // 9:16 cut, see shots_v.js
const W = VERT ? 1080 : 1920, H = VERT ? 1920 : 1080, FPS = 12;
const P = {
  night0: '#070b18', night1: '#0d1530', night2: '#152145', night3: '#20305c', night4: '#33467a',
  char0: '#0f1014', char1: '#1b1c22', char2: '#2a2c34', char3: '#40434d', char4: '#646873', char5: '#8d919b',
  off: '#ece4d3', off2: '#cfc8ba', silver: '#c9ccd3', gold: '#eeb23c', gold2: '#c98a1e', goldL: '#ffdc86',
};
let C, F = 0, BOIL = 0, S = 1;
let GHOST = 0; // 0 solid .. 1 paper-thin ink
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lin = (a, b, x) => clamp((x - a) / (b - a));
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeIn = t => Math.pow(clamp(t), 3);
const backOut = t => { t = clamp(t); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
function rnd(seed) { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function h2(x, y, s = 0) { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
function n1(x, s = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h2(i, 7, s), h2(i + 1, 7, s), u) * 2 - 1; }
function n2(x, y, s = 0, per = 0) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const m = a => per ? ((a % per) + per) % per : a;
  return lerp(lerp(h2(m(i), m(j), s), h2(m(i + 1), m(j), s), u), lerp(h2(m(i), m(j + 1), s), h2(m(i + 1), m(j + 1), s), u), v);
}
function fbm(x, y, s, oct = 4, per = 0) { let a = .5, r = 0, k = 0; for (let o = 0; o < oct; o++) { r += a * n2(x, y, s + o, per); k += a; x *= 2; y *= 2; per *= 2; a *= .5; } return r / k; }
function hex(c) { return [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)]; }
function mix(a, b, t) { const A = hex(a), B = hex(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(t))).toString(16).padStart(2, '0')).join(''); }
function rgba(c, a) { const h = hex(c); return `rgba(${h[0]},${h[1]},${h[2]},${a})`; }
function mk(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function on(ctx, fn) { const o = C; C = ctx; try { fn(); } finally { C = o; } }

// ---------- textures
const T = {};
function texTile(n, fn) { const c = mk(n, n), x = c.getContext('2d'), d = x.createImageData(n, n); for (let j = 0; j < n; j++)for (let i = 0; i < n; i++) { const r = fn(i, j), k = (j * n + i) * 4; d.data[k] = r[0]; d.data[k + 1] = r[1]; d.data[k + 2] = r[2]; d.data[k + 3] = r[3]; } x.putImageData(d, 0, 0); return c; }
function initTextures() {
  const N = 1024;
  // gouache: broad directional brush streaks + mottling, light & dark in one tile
  T.gou = texTile(N, (i, j) => {
    const m = fbm(i / 128, j / 128, 11, 4, 8), st = fbm(i / 128, j / 8, 23, 3, 0 || 8) * .5 + n2(i / 256, j / 4, 31, 0) * .5;
    let v = (m - .5) * 1.5 + (st - .5) * .9; const a = clamp(Math.abs(v) * 1.1) * 120;
    return v > 0 ? [225, 224, 226, a * .55] : [4, 6, 14, a];
  });
  // paper: fibres + tooth
  const base = new Float32Array(N * N); for (let j = 0; j < N; j++)for (let i = 0; i < N; i++) base[j * N + i] = h2(i, j, 5) * .62 + n2(i / 2, j / 2, 6, 512) * .34 + fbm(i / 16, j / 16, 8, 3, 64) * .55;
  const at = (i, j) => base[((j + N) % N) * N + ((i + N) % N)];
  T.paper = texTile(N, (i, j) => { const e = (at(i, j) - at(i + 1, j + 1)) * .9 + (at(i, j) - at(i + 2, j + 2)) * .5 + (fbm(i / 64, j / 64, 9, 3, 16) - .5) * .5; const a = clamp(Math.abs(e)) * 255; return e > 0 ? [236, 228, 211, a * .30] : [0, 0, 6, a * .62]; });
  const fx = T.paper.getContext('2d'), r = rnd(77); for (let k = 0; k < 260; k++) { const x = r() * N, y = r() * N, a = r() * TAU, l = 14 + r() * 50; fx.strokeStyle = r() < .6 ? 'rgba(236,228,211,.10)' : 'rgba(0,0,0,.16)'; fx.lineWidth = .8 + r(); fx.beginPath(); fx.moveTo(x, y); fx.quadraticCurveTo(x + Math.cos(a) * l * .5 + r() * 14, y + Math.sin(a) * l * .5 + r() * 14, x + Math.cos(a) * l, y + Math.sin(a) * l); fx.stroke(); }
  // ink-wash blobs (alpha masks)
  T.wash = []; for (let k = 0; k < 10; k++) {
    const n = 256; T.wash.push(texTile(n, (i, j) => {
      const x = (i - n / 2) / (n / 2), y = (j - n / 2) / (n / 2), an = Math.atan2(y, x);
      const d = Math.hypot(x, y) + (fbm(x * 2.2 + 9, y * 2.2 + 9, 40 + k, 4) - .5) * .75;
      const body = 1 - ss(.55, .72, d), soft = 1 - ss(.1, .9, d), rim = Math.exp(-Math.pow((d - .57) / .05, 2));
      const mot = fbm(x * 4 + 20, y * 4 + 20, 60 + k, 4); const edge = 1 - ss(.86, 1, Math.hypot(x, y));
      return [255, 255, 255, 255 * clamp((body * (.28 + mot * .5) + rim * .16 + soft * .2) * edge)];
    }));
  }
  // splat sprites
  T.splat = []; for (let k = 0; k < 4; k++) { const c = mk(700, 700); on(c.getContext('2d'), () => { C.fillStyle = '#fff'; splatPath(350, 350, 120, 90 + k); }); T.splat.push(c); }
}
function splatPath(cx, cy, r, seed) {
  const q = rnd(seed), pts = []; const n = 34; for (let i = 0; i < n; i++) { const a = i / n * TAU, spike = q() < .36; pts.push([cx + Math.cos(a) * r * (spike ? 1.35 + q() * .95 : .8 + q() * .25), cy + Math.sin(a) * r * (spike ? 1.35 + q() * .95 : .8 + q() * .25)]); }
  C.fill(toPath(curve(pts, true, 6), true));
  for (let i = 0; i < 70; i++) { const a = q() * TAU, d = r * (1.2 + Math.pow(q(), 1.5) * 1.6), s = r * .13 * Math.pow(q(), 2) + 2; C.save(); C.translate(cx + Math.cos(a) * d, cy + Math.sin(a) * d); C.rotate(a); C.beginPath(); C.ellipse(0, 0, s * (1.2 + q() * 2.4), s, 0, 0, TAU); C.fill(); C.restore(); }
}
const tintC = {};
function tinted(src, key, color) { const k = key + color; if (!tintC[k]) { const c = mk(src.width, src.height), x = c.getContext('2d'); x.drawImage(src, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = color; x.fillRect(0, 0, c.width, c.height); tintC[k] = c; } return tintC[k]; }
function wash(x, y, r, color, a, k = 0, rot = 0, sy = 1) { if (a <= .003 || r <= .5) return; k = ((k % 10) + 10) % 10; C.save(); C.globalAlpha *= clamp(a); C.translate(x, y); C.rotate(rot); C.scale(1, sy); C.drawImage(tinted(T.wash[k], 'w' + k, color), -r, -r, 2 * r, 2 * r); C.restore(); }
function splat(x, y, r, color, a = 1, k = 0, rot = 0) { C.save(); C.globalAlpha *= a; C.translate(x, y); C.rotate(rot); const s = r / 120 * 350; C.drawImage(tinted(T.splat[k % 4], 's' + k % 4, color), -s, -s, 2 * s, 2 * s); C.restore(); }

// ---------- curves   point = [x,y,corner?]
function curve(pts, closed = false, step = 7) {
  const n = pts.length, out = []; if (n < 2) return pts.slice(); const g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]; const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2), L = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), m = Math.max(2, Math.ceil(L * S / step));
    const c1 = p1[2] ? 0 : .5, c2 = p2[2] ? 0 : .5; let t1x = (p2[0] - p0[0]) * c1, t1y = (p2[1] - p0[1]) * c1, t2x = (p3[0] - p1[0]) * c2, t2y = (p3[1] - p1[1]) * c2;
    const l1 = Math.hypot(t1x, t1y), l2 = Math.hypot(t2x, t2y), mx = L * 1.25; if (l1 > mx) { t1x *= mx / l1; t1y *= mx / l1; } if (l2 > mx) { t2x *= mx / l2; t2y *= mx / l2; }
    for (let k = 0; k < m; k++) { const t = k / m, t2 = t * t, t3 = t2 * t, a = 2 * t3 - 3 * t2 + 1, b = t3 - 2 * t2 + t, c = -2 * t3 + 3 * t2, d = t3 - t2; out.push([a * p1[0] + b * t1x + c * p2[0] + d * t2x, a * p1[1] + b * t1y + c * p2[1] + d * t2y]); }
  }
  if (!closed) out.push([pts[n - 1][0], pts[n - 1][1]]); return out;
}
function toPath(d, closed) { const p = new Path2D(); d.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); if (closed) p.closePath(); return p; }
function boil(pts, seed, amp = 1.3) { const a = amp / S; return pts.map((p, i) => [p[0] + (h2(i, BOIL, seed) - .5) * 2 * a, p[1] + (h2(i, BOIL, seed + 99) - .5) * 2 * a, p[2]]); }
// variable-width brush stroke along dense points
function brush(d, w, color, seed = 1, o = {}) {
  const n = d.length; if (n < 2) return; const closed = o.closed, tp = o.taper ?? .22, sd = seed * 13 + BOIL * 3; let L = [0]; for (let i = 1; i < n; i++)L.push(L[i - 1] + Math.hypot(d[i][0] - d[i - 1][0], d[i][1] - d[i - 1][1])); const T0 = L[n - 1] || 1;
  const l = [], r = [];
  for (let i = 0; i < n; i++) {
    const a = d[Math.max(0, i - 1)], b = d[Math.min(n - 1, i + 1)]; let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const m = Math.hypot(nx, ny) || 1; nx /= m; ny /= m; const u = L[i] / T0;
    let k = .62 + .5 * (n1(L[i] * S / 55, seed) * .5 + .5) + .16 * n1(L[i] * S / 9, sd); k *= .8 + .4 * Math.abs(nx * .6 + ny * .8);
    const e = tp ? Math.min(ss(0, tp, u) * .85 + .15, ss(0, tp * 1.3, 1 - u) * .92 + .08) : 1; const hw = w * .5 * k * e; l.push([d[i][0] + nx * hw, d[i][1] + ny * hw]); r.push([d[i][0] - nx * hw, d[i][1] - ny * hw]);
  }
  C.fillStyle = color; C.fill(toPath(l.concat(r.reverse()), true));
  if (w * S > 7 && o.dry !== 0) { // dry bristles trailing at the edges
    const q = rnd(seed * 31 + BOIL), nb = Math.min(9, Math.round(w * S / 4)); C.strokeStyle = color; C.lineWidth = 1.1 / S;
    for (let b = 0; b < nb; b++) { const s0 = Math.floor(q() * n * .8), s1 = Math.min(n - 1, s0 + Math.floor(n * (.08 + q() * .25))), of = (q() < .5 ? -1 : 1) * w * (.5 + q() * .22); C.beginPath(); for (let i = s0; i <= s1; i++) { const a = d[Math.max(0, i - 1)], c = d[Math.min(n - 1, i + 1)], nx = -(c[1] - a[1]), ny = c[0] - a[0], m = Math.hypot(nx, ny) || 1; C.lineTo(d[i][0] + nx / m * of, d[i][1] + ny / m * of); } C.stroke(); }
  }
}
function line(pts, w = 4, color = P.char0, seed = 1, o = {}) { if (GHOST) { w *= 1 - .55 * GHOST; color = mix(color[0] == '#' ? color : P.off2, P.off2, GHOST); } brush(curve(boil(pts, seed, o.boil ?? 1.2), false, o.step), w, color, seed, o); }
let gouP = null;
function texFill(path, a = .6, rot = 0) { if (!gouP) gouP = C.createPattern(T.gou, 'repeat'); const m = new DOMMatrix(); m.rotateSelf(rot); m.scaleSelf(1 / S); gouP.setTransform(m); C.save(); C.globalAlpha *= a; C.fillStyle = gouP; C.fill(path); C.restore(); }
// gouache flat fill + ink contour, slightly misregistered
function shape(pts, o = {}) {
  const seed = o.seed || 1, d = curve(o.boil === 0 ? pts : boil(pts, seed, o.boil ?? 1.3), true, o.step), path = toPath(d, true);
  if (o.fill && GHOST < 1) { C.save(); C.globalAlpha *= 1 - GHOST; if (o.mis !== 0) C.translate(1.8 / S, -1.2 / S); C.fillStyle = o.fill; C.fill(path); if (o.tex !== 0) texFill(path, o.tex ?? .55, o.rot ?? 12); if (o.edge !== 0) { C.clip(path); C.strokeStyle = 'rgba(3,5,12,.20)'; C.lineWidth = 9 / S; C.stroke(path); } if (o.inner) { if (o.edge === 0) C.clip(path); o.inner(); } C.restore(); }
  if (o.ink) { const n = d.length, off = Math.floor(h2(seed, 3) * n), e = d.slice(off).concat(d.slice(0, off + Math.min(6, n - off))); brush(e, (o.w || 4) * (1 - .55 * GHOST), GHOST ? mix(o.ink, P.off2, GHOST) : o.ink, seed, { taper: .06, dry: o.dry }); }
  return path;
}
function limb(j, w, o = {}) { // tapered tube through joints
  const l = [], r = [], n = j.length; for (let i = 0; i < n; i++) { const a = j[Math.max(0, i - 1)], b = j[Math.min(n - 1, i + 1)]; let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const m = Math.hypot(nx, ny) || 1; l.push([j[i][0] + nx / m * w[i], j[i][1] + ny / m * w[i], o.sq && (i == n - 1)]); r.push([j[i][0] - nx / m * w[i], j[i][1] - ny / m * w[i], o.sq && (i == n - 1)]); } return shape(l.concat(r.reverse()), o);
}
const circ = (x, y, rx, ry = rx, n = 10, a0 = 0) => Array.from({ length: n }, (_, i) => [x + Math.cos(a0 + i / n * TAU) * rx, y + Math.sin(a0 + i / n * TAU) * ry]);
const rect = (x, y, w, h) => [[x, y, 1], [x + w, y, 1], [x + w, y + h, 1], [x, y + h, 1]];
function at(x, y, s, rot, fn, sx = 1) { const o = S; C.save(); C.translate(x, y); if (rot) C.rotate(rot); C.scale(s * sx, s); S = S * s; fn(); S = o; C.restore(); }
function alpha(a, fn) { if (a <= .003) return; C.save(); C.globalAlpha *= clamp(a); fn(); C.restore(); }
// group rendered on its own sheet, then composited (true group opacity / masks)
const sheets = []; let sheetD = 0;
function sheet(fn, a = 1, after, op) { const i = sheetD++; const c = sheets[i] || (sheets[i] = mk(W, H)); const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, W, H); x.setTransform(C.getTransform()); on(x, () => { fn(); if (after) after(); }); C.save(); C.setTransform(1, 0, 0, 1, 0, 0); if (op) C.globalCompositeOperation = op; C.globalAlpha = a; C.drawImage(c, 0, 0); C.restore(); sheetD--; }

// gouache glow: soft light + stepped rough discs
function glow(x, y, r, a = 1, color = P.gold) {
  if (a <= .003) return; C.save(); C.globalCompositeOperation = 'screen'; const g = C.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(color, .62 * a)); g.addColorStop(.25, rgba(color, .30 * a)); g.addColorStop(.6, rgba(color, .09 * a)); g.addColorStop(1, rgba(color, 0)); C.fillStyle = g; C.fillRect(x - r, y - r, 2 * r, 2 * r);
  const o = S; for (let i = 0; i < 3; i++) { const rr = r * (.2 + i * .15); C.fillStyle = rgba(color, a * (.10 - .025 * i)); C.fill(toPath(curve(circ(x, y, rr, rr, 14, i).map((p, k) => [p[0] + n1(k * 1.7, i + BOIL) * rr * .07, p[1] + n1(k * 1.7 + 50, i + BOIL) * rr * .07]), true, 10), true)); } S = o; C.restore();
}
// painted sky: rows of wide gouache strokes
function paintBands(x, y, w, h, top, bot, seed, rows = 14, amp = .10, tex = .55) {
  const q = rnd(seed); C.fillStyle = top; C.fillRect(x, y, w, h / 2); C.fillStyle = bot; C.fillRect(x, y + h / 2, w, h / 2);
  const g = C.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, top); g.addColorStop(1, bot); C.fillStyle = g; C.fillRect(x, y, w, h);
  for (let i = 0; i < rows * 5; i++) { const v = q(), yy = y + v * h, c = mix(top, bot, clamp(v + (q() - .5) * amp * 4)), l = w * (.2 + q() * .5), xx = x + q() * w - l * .3, hh = h / rows * (.5 + q()); C.globalAlpha = .28; const d = curve([[xx, yy], [xx + l * .5, yy + (q() - .5) * hh * .8], [xx + l, yy + (q() - .5) * hh * .6]], false, 14); brush(d, hh, mix(c, q() < .5 ? P.night4 : P.night0, q() * amp), seed + i, { taper: .08 }); }
  C.globalAlpha = 1; const p = new Path2D(); p.rect(x, y, w, h); texFill(p, tex, 0);
}
// cached static layer
const cache = {}; let cacheKeys = [];
function layer(key, w, h, fn) { if (!cache[key]) { const c = mk(w, h); const oB = BOIL, oS = S; BOIL = 0; S = 1; const g = gouP; gouP = null; on(c.getContext('2d'), fn); gouP = g; BOIL = oB; S = oS; cache[key] = c; cacheKeys.push(key); if (cacheKeys.length > 14) { const k = cacheKeys.shift(); delete cache[k]; } } return cache[key]; }
// ---------- smoke
// rising/drifting puffs along path fn(u)->[x,y,r]; continuous emission
function smoke(fn, t, o = {}) { const n = o.n || 26, sp = o.speed || .18, cols = o.colors || [P.char3, P.char4, P.night3]; for (let i = 0; i < n; i++) { const u = ((i / n + t * sp) % 1 + 1) % 1, id = i * 7 + (o.seed || 0); if (o.head != null && u > o.head) continue; const p = fn(u, id), r = p[2] * (.7 + .6 * h2(id, 1)), a = (o.a ?? .5) * Math.sin(Math.PI * Math.pow(u, .7)); wash(p[0] + n1(u * 3 + id, id) * r * .7, p[1] + n1(u * 3 + id + 40, id) * r * .7, r, cols[id % cols.length], a, id, h2(id, 2) * 6 + t * (h2(id, 3) - .5) * 1.2, .7 + .4 * h2(id, 4)); } }
// silky brushed ribbons
function ribbon(fn, t, o = {}) { const n = o.n || 6, w = o.w || 30, col = o.color || P.char5, u0 = o.u0 || 0, u1 = o.u1 ?? 1; if (u1 - u0 < .01) return; for (let k = 0; k < n; k++) { const pts = [], m = o.m || 26, ph = k * 1.3; for (let i = 0; i <= m; i++) { const u = lerp(u0, u1, i / m), p = fn(u), q = fn(u + .01), dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, sp = (k / (n - 1 || 1) - .5) * 2, off = w * (o.spread ? o.spread(u) : 1) * (sp * .7 * Math.sin(u * 7 + ph * .4 - t * 1.6) + .35 * Math.sin(u * 13 + ph - t * 2.4)); pts.push([p[0] - dy / l * off, p[1] + dx / l * off]); } alpha((o.a ?? .6) * (.55 + .45 * h2(k, 5)), () => brush(curve(pts, false, 9), (o.lw || 5) * (.4 + 1.1 * h2(k, 9)), k % 3 == 0 && o.color2 ? o.color2 : col, 50 + k, { taper: .3, dry: 0 })); } }
// full-frame smoke curtain, k:0..1 density
function curtain(k, t, cols = [P.char2, P.char1, P.char3, P.night2], seed = 0) { if (k <= 0) return; for (let i = 0; i < 46; i++) { const u = h2(i, 1, seed), v = h2(i, 2, seed), s = ss(h2(i, 3, seed) * .6, h2(i, 3, seed) * .6 + .4, k), r = (240 + 260 * h2(i, 4, seed)) * (.5 + .7 * s); wash(u * W * 1.1 - 90 + Math.sin(t + i) * 50, v * H * 1.2 - 60 - t * 40 + (1 - s) * 300, r, cols[i % cols.length], s * 1.0, i, i + t * .3); } }
// ---------- finishing
function vignette(a = .6, cx = W / 2, cy = H / 2) { const g = C.createRadialGradient(cx, cy, Math.min(W, H) * .35, cx, cy, Math.max(W, H) * .72); g.addColorStop(0, 'rgba(4,6,14,0)'); g.addColorStop(1, `rgba(4,6,14,${a})`); C.fillStyle = g; C.fillRect(0, 0, W, H); }
function paper(a = 1) { C.save(); C.setTransform(1, 0, 0, 1, 0, 0); const p = C.createPattern(T.paper, 'repeat'); C.globalAlpha = .56 * a; C.fillStyle = p; C.fillRect(0, 0, W, H); const o = [[0, 0], [331, 517], [709, 203], [118, 829]][BOIL % 4]; C.globalAlpha = .26 * a; C.translate(-o[0], -o[1]); C.fillRect(0, 0, W + 1024, H + 1024); C.restore(); }
function fade(a, c = '#04060c') { if (a > 0) { C.save(); C.globalAlpha = clamp(a); C.fillStyle = c; C.fillRect(0, 0, W, H); C.restore(); } }
