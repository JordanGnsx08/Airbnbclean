// The twelve shots. Each fn(t) gets local seconds (may run slightly past its end for dissolves).
const breathe = (t, a = .012) => 1 + a * (1 - Math.cos(t * TAU / 4)) / 2;
function cam(x, y, z, fn, r = 0) { const o = S; C.save(); C.translate(W / 2, H / 2); C.rotate(r); C.scale(z, z); C.translate(-x, -y); S = z; fn(); S = o; C.restore(); }
const put = (img, x = 0, y = 0) => C.drawImage(img, x, y);
const beat = (t, bps = 2) => { const u = (t * bps) % 1; return Math.exp(-u * 4.2); };
function block(x, y, w, h, c, sd, o = {}) { shape(rect(x, y, w, h), { fill: c, ink: o.ink ?? INK, w: o.w || 3.5, seed: sd, boil: 1 }); const q = rnd(sd); const cw = o.cw || 58, ch = o.ch || 74, nx = Math.floor((w - 24) / cw), ny = Math.floor((h - 40) / ch), mx = (w - nx * cw) / 2; for (let j = 0; j < ny; j++)for (let i = 0; i < nx; i++) { const wx = x + mx + i * cw + cw * .22, wy = y + 30 + j * ch, k = q(); shape(rect(wx, wy, cw * .56, ch * .5), { fill: k < .1 && o.lit ? P.off2 : mix(c, P.night0, .45), ink: INK, w: 2, seed: sd + j * 31 + i, tex: .3, edge: 0 }); if (o.sills) line([[wx - 4, wy + ch * .54], [wx + cw * .6, wy + ch * .54]], 3, mix(c, P.char5, .35), sd + i + j); } }

// 1 ------------------------------------------------ clear sky, the drop that never falls
function shot1(t) {
  const z = 1.0 + .07 * ss(0, 5, t), px = t * 9;
  put(layer('s1sky', W + 200, H + 100, () => { paintBands(0, 0, W + 200, H + 100, P.night1, '#4a5f92', 3, 16, .02, .12); }), -60 - px * .15, -40);
  cam(W / 2 + 26 * ss(0, 5, t), H / 2 - 6 * t, z * breathe(t), () => {
    put(layer('s1far', 2300, 420, () => { const q = rnd(4); let x = -20, i = 0; while (x < 2300) { const w = 120 + q() * 170, h = 90 + q() * 190; block(x, 420 - h, w, h + 20, mix('#26355f', P.night2, q() * .5), 900 + i * 40, { ink: '#141d3a', cw: 40, ch: 46, w: 3 }); x += w - 4; i++; } }), -140 - px * .5, 730);
    // roof edge, upper right (near plane)
    C.save(); C.translate(-px * 1.4 + 20, Math.sin(t * .8) * 2);
    shape([[1210, 348, 1], [2100, 20, 1], [2100, 560, 1], [1300, 470, 1]], { fill: P.char1, seed: 20 });
    shape([[1168, 330, 1], [2060, -130, 1], [2140, -40, 1], [1230, 388, 1]], { fill: P.char2, ink: INK, w: 6, seed: 21 });
    for (let i = 0; i < 11; i++) { const x = 1215 + i * 84, y = 352 - i * 43.2; line([[x - 28, y - 30], [x + 2, y - 8], [x + 34, y + 22]], 5, INK, 24 + i); }
    shape([[1130, 352], [1150, 330, 1], [2100, 40, 1], [2110, 92, 1], [1176, 402, 1], [1142, 392]], { fill: P.char3, ink: INK, w: 6, seed: 22 }); line([[1156, 344], [1500, 238], [2090, 56]], 5, P.char5, 23);
    // wall below
    line([[1330, 476], [1326, 700], [1334, 1100]], 6, INK, 40); shape([[1332, 440, 1], [2100, 200, 1], [2100, 1200, 1], [1334, 1200, 1]], { fill: P.char1, ink: INK, w: 6, seed: 41, tex: .8 });
    shape([[1560, 620, 1], [1800, 580, 1], [1800, 930, 1], [1560, 930, 1]], { fill: P.night1, ink: INK, w: 5, seed: 42 }); line([[1680, 602], [1680, 930]], 5, INK, 43); line([[1560, 770], [1800, 756]], 5, INK, 44); shape([[1540, 930, 1], [1824, 930, 1], [1824, 952, 1], [1540, 952, 1]], { fill: P.char3, ink: INK, w: 4, seed: 45 });
    // the drop
    const g = ss(.5, 2.5, t), ev = ss(2.9, 4.1, t), dx = 1150, dy = 398, r = 26 * g * (1 - ev), wob = Math.sin(t * 9) * .05 * g;
    if (r > 1) { const st = 1 + .75 * g + wob; at(dx, dy, 1, 0, () => { shape([[0, -6, 1], [r * .55, r * .75], [r * .92, r * 1.45 * st * .8], [r * .55, r * 2.05 * st * .85], [0, r * 2.2 * st * .87], [-r * .55, r * 2.05 * st * .85], [-r * .92, r * 1.45 * st * .8], [-r * .55, r * .75]], { fill: mix('#7f93bf', P.off, .25), ink: INK, w: 3.6, seed: 46, boil: .8 }); line([[-r * .5, r * 1.0], [-r * .62, r * 1.5], [-r * .34, r * 1.95]], 5 * g, P.off, 47, { boil: .5 }); }); }
    if (ev > 0) { for (let i = 0; i < 7; i++) { const u = clamp(ev * 1.5 - i * .09); const x = dx + n1(i * 3 + t * .8, 5) * 34 * u + (i - 3) * 9, y = dy + 30 - u * (110 + 34 * i * .6); wash(x, y, 22 + 46 * u, P.off2, .42 * Math.sin(Math.PI * clamp(u)), i, i + t); } alpha(Math.sin(Math.PI * ev), () => { for (let k = 0; k < 3; k++) { const pts = []; for (let i = 0; i < 9; i++) pts.push([dx + (k - 1) * 18 + Math.sin(i * .9 + t * 3 + k) * (5 + i * 2.2), dy + 26 - i * 16 * ev - 40 * ev]); line(pts, 3.4, P.off, 48 + k, { taper: .4 }); } }); }
    C.restore();
    // Elias, near plane
    at(500 - px * 1.9, 960 + Math.sin(t * 1.57) * 3, 4.6, 0, () => bustSide({ head: lerp(-.18, -.43, ss(.2, 1.8, t)), w: 1.5 * 1.3, look: 1.2, rim: '#8fa0c8', rimF: '#6f82b4', wind: 1 }));
  });
  vignette(.5);
}

// 2 ------------------------------------------------ the house-heart, gate open, nobody
function shot2(t) {
  const br = Math.sin(t * TAU / 4 - 1) * .5 + .5, hb = Math.max(0, Math.pow(Math.sin(t * Math.PI * 1.0), 8)) + .6 * Math.max(0, Math.pow(Math.sin(t * Math.PI - .55), 8));
  C.fillStyle = HOOD; C.fillRect(0, 0, W, H);
  cam(W / 2, H / 2 + 6 - br * 6, 1.02 + .02 * br + .02 * t, () => {
    shape([[-80, -60, 1], [2000, -60, 1], [2000, 1150, 1], [-80, 1150, 1]], { fill: HOOD, seed: 50, tex: .9, rot: 78 });
    shape([[560, -80, 1], [620, 40], [780, 150], [960, 180], [1140, 150], [1300, 40], [1360, -80, 1]], { fill: HOODd, ink: INK, w: 13, seed: 51 }); line([[500, -40], [580, 90], [770, 215], [960, 246], [1150, 215], [1340, 90], [1420, -40]], 7, HOODl, 52);
    for (const [i, pts] of [[[150, -40], [230, 260], [170, 620], [260, 1120]], [[1780, -40], [1690, 280], [1760, 640], [1660, 1120]], [[350, 700], [420, 860], [390, 1100]], [[1560, 720], [1500, 900], [1550, 1100]], [[60, 500], [140, 700], [90, 960]]].entries()) { line(pts, 14, INK, 53 + i, { taper: .35 }); line(pts.map(p => [p[0] + 18, p[1]]), 6, HOODl, 58 + i, { taper: .4 }); }
    // torn window in the chest
    const hole = []; for (let i = 0; i < 38; i++) { const a = i / 38 * TAU, r = 1 + (h2(i, 4) - .5) * .11; hole.push([960 + Math.cos(a) * 590 * r, 645 + Math.sin(a) * 372 * r, i % 3 == 0 ? 1 : 0]); }
    const rim = hole.map((p, i) => [960 + (p[0] - 960) * (1.045 + .035 * h2(i, 8)), 645 + (p[1] - 645) * (1.06 + .05 * h2(i, 9)), p[2]]);
    shape(rim.map(p => [p[0] + 10, p[1] + 14, p[2]]), { fill: '#0c0d13', seed: 62, tex: 0, edge: 0 }); shape(rim, { fill: P.off2, ink: INK, w: 5, seed: 63, boil: .8 });
    const hp = toPath(curve(hole, true), true);
    C.save(); C.clip(hp);
    put(layer('s2in', 1400, 900, () => {
      paintBands(0, 0, 1400, 900, P.night0, P.night2, 9, 10, .08);
      shape([[-20, 560], [300, 520], [700, 500], [1100, 520], [1420, 560], [1420, 920, 1], [-20, 920, 1]], { fill: '#1b2136', ink: INK, w: 6, seed: 64, tex: .9 });
      const q = rnd(12); for (let k = 0; k < 9; k++) { const y = 570 + k * k * 3.4 + k * 14; for (const s of [-1, 1]) { const x0 = 700 + s * (90 + k * 14), x1 = 700 + s * (560); line([[x0, y], [(x0 + x1) / 2, y + 8 + q() * 6], [x1, y + 6]], 5, k % 2 ? '#0d1120' : '#2b3352', 66 + k * 2 + s, { taper: .3 }); } }
      shape([[676, 545, 1], [724, 545, 1], [764, 660], [850, 900, 1], [520, 900, 1], [640, 660]], { fill: '#39405a', ink: INK, w: 4, seed: 90 });
    }), 260, 250);
    const gl = .8 + .2 * hb; glow(960, 610, 520, .75 * gl);
    at(960, 610, 2.05, 0, () => heartHouse({ lit: .92 + .08 * hb, beat: hb, w: 3.2 }));
    // light on the path
    C.save(); C.globalCompositeOperation = 'screen'; C.globalAlpha = .28 * gl; C.fillStyle = P.gold; C.fill(toPath(curve([[934, 770, 1], [986, 770, 1], [1050, 900], [1110, 1060, 1], [810, 1060, 1], [900, 900]], true), true)); C.restore();
    // fence posts without wire, snapped curls on the soil
    const posts = [[520, 850, 100], [625, 872, 108], [740, 892, 116], [1180, 892, 116], [1295, 872, 108], [1400, 850, 100]];
    posts.forEach(([x, y, h], i) => { const l = (h2(i, 3) - .5) * 26; shape([[x - 8, y, 1], [x - 8 + l, y - h, 1], [x + l, y - h - 10, 1], [x + 8 + l, y - h, 1], [x + 8, y, 1]], { fill: P.char4, ink: INK, w: 4.5, seed: 91 + i }); line([[x + l - 9, y - h * .7], [x + l + 9, y - h * .72]], 3.5, P.off2, 98 + i, { taper: .1 }); });
    for (let i = 0; i < 4; i++) { const x = [560, 665, 1220, 1330][i], y = [872, 896, 900, 878][i], pts = []; for (let k = 0; k < 16; k++) pts.push([x + k * 5 + Math.cos(k * .95) * 13, y + Math.sin(k * .95) * 9 + Math.sin(k * .3) * 5]); line(pts, 2.8, P.char5, 104 + i, { boil: .5 }); }
    // open gate, swinging
    const sw = Math.sin(t * 1.7) * .10; for (const s of [-1, 1]) { const gx = 960 + s * 138, gy = 905; shape([[gx - 11, gy, 1], [gx - 11, gy - 150, 1], [gx, gy - 164, 1], [gx + 11, gy - 150, 1], [gx + 11, gy, 1]], { fill: P.char4, ink: INK, w: 5, seed: 110 + s }); const wd = s * (54 + 30 * sw * s), sk = 34 + 40 * sw * s; for (let b = 0; b < 4; b++) { const u = b / 3; line([[gx + wd * u, gy - 8 + sk * u], [gx + wd * u, gy - 126 + sk * u * 1.1]], 7, P.char5, 112 + b + s * 5, { taper: .05 }); } for (const v of [22, 104]) line([[gx, gy - v], [gx + wd, gy - v + sk]], 7, P.char5, 120 + v + s, { taper: .05 }); }
    // one dry stem
    line([[680, 830], [688, 780], [678 + Math.sin(t * 2) * 3, 742], [660, 728]], 4.5, P.char5, 130); shape([[660, 730, 1], [646, 736], [644, 756, 1], [658, 748]], { fill: P.char4, ink: INK, w: 2, seed: 131 });
    C.restore();
    // hoodie strings hang over
    for (const s of [-1, 1]) { const x = 960 + s * 250, sway = Math.sin(t * 1.5 + s) * 5; line([[x - s * 14, 132], [x, 190], [x + sway * .5, 300], [x + sway, 372]], 13, P.off2, 135 + s, { taper: .06 }); line([[x + sway, 368], [x + sway, 402]], 17, P.off, 138 + s, { taper: .05 }); }
  });
  vignette(.6, W / 2, H * .58);
}

// 3 / 12 ------------------------------------------- the street going dark
const WIN = (() => { const r = [], q = rnd(33); const B = [[-60, 170, 430], [380, 60, 380], [770, 220, 470], [1250, 100, 360], [1620, 200, 420]]; B.forEach(([x, y, w], b) => { const nx = Math.floor((w - 40) / 92), mx = (w - nx * 92) / 2, ny = Math.floor((790 - y - 60) / 116); for (let j = 0; j < ny; j++)for (let i = 0; i < nx; i++) r.push({ x: x + mx + i * 92 + 20, y: y + 50 + j * 116, lit: q() < .62, o: q(), b }); }); const L = r.filter(w => w.lit).sort((a, b) => a.o - b.o); L.forEach((w, i) => w.k = i / (L.length - 1)); return { r, B, L }; })();
function street(t, t0, t1, o = {}) {
  const px = o.px || 0; const off = w => lerp(t0, t1, 1 - Math.pow(1 - w.k, .8)); const on1 = w => w.lit ? (t < off(w) ? 1 : (t < off(w) + .17 ? .35 : 0)) : 0; const left = WIN.L.reduce((a, w) => a + on1(w), 0) / WIN.L.length;
  put(layer('stSky', W + 200, H, () => paintBands(0, 0, W + 200, H, P.night0, P.night3, 14, 12, .08)), -60 - px * .1, 0);
  C.save(); C.translate(-px * .4, 0);
  put(layer('stB', 2200, H, () => {
    C.translate(100, 0); WIN.B.forEach(([x, y, w], b) => {
      const c = [P.night2, P.char2, '#1d2849', P.char3, P.night2][b]; shape([[x, y, 1], [x + w, y, 1], [x + w, 800, 1], [x, 800, 1]], { fill: c, ink: INK, w: 6, seed: 140 + b, tex: .8, rot: 85 }); shape([[x - 12, y - 16, 1], [x + w + 12, y - 16, 1], [x + w + 12, y + 8, 1], [x - 12, y + 8, 1]], { fill: mix(c, P.char5, .25), ink: INK, w: 5, seed: 150 + b });
      line([[x + w * .7, y - 16], [x + w * .7, y - 90]], 5, INK, 155 + b); line([[x + w * .7 - 26, y - 78], [x + w * .7 + 26, y - 74]], 4, INK, 160 + b); shape(rect(x + w * .45 - 36, 690, 72, 112), { fill: P.char0, ink: INK, w: 5, seed: 165 + b });
    });
  }), -100, 0);
  WIN.r.forEach((w, i) => { const l = on1(w); shape(rect(w.x, w.y, 50, 70), { fill: mix('#0c1122', P.off, l * (.72 + .28 * w.o)), ink: INK, w: 3.6, seed: 170 + i, boil: .8, tex: l ? .35 : .3, edge: 0 }); line([[w.x + 25, w.y], [w.x + 25, w.y + 70]], 3, INK, 270 + i, { boil: .5 }); line([[w.x - 5, w.y + 75], [w.x + 56, w.y + 75]], 5, mix(P.char3, P.off2, l * .5), 370 + i, { taper: .05, boil: .5 }); if (l > .5) glow(w.x + 25, w.y + 35, 90, .22, P.off2); });
  C.restore();
  // pavement, wet with the light that is left
  put(layer('stG', W + 300, 320, () => { paintBands(0, 0, W + 300, 320, P.char1, P.night0, 15, 6, .1); line([[0, 34], [1000, 30], [2220, 36]], 9, P.char4, 16, { taper: .02 }); for (let i = 0; i < 9; i++) line([[i * 260 + 60, 46], [i * 300 - 100, 320]], 3.5, INK, 17 + i); }), -80 - px, 790);
  WIN.L.forEach((w, i) => { if (w.y > 450 && on1(w) > .5) alpha(.2, () => { for (let k = 0; k < 4; k++) { const y = 846 + k * 26, hw = 26 - k * 3; line([[w.x + 25 - px * .4 - hw, y], [w.x + 25 - px * .4 + hw, y + 2]], 9 - k, P.off2, 500 + i * 5 + k, { taper: .4 }); } }); });
  // street lamp
  const lp = left > .32 ? 1 : 0; C.save(); C.translate(-px * 1.1, 0); line([[1500, 1000], [1504, 560], [1500, 360]], 13, P.char0, 540, { taper: .02 }); line([[1500, 366], [1470, 322], [1410, 318]], 10, P.char0, 541, { taper: .05 }); shape([[1376, 314, 1], [1430, 306, 1], [1436, 330, 1], [1380, 340, 1]], { fill: lp ? P.off : P.char2, ink: INK, w: 4, seed: 542 }); if (lp) { glow(1408, 334, 260, .5, P.off2); C.save(); C.globalCompositeOperation = 'screen'; C.globalAlpha = .07; C.fillStyle = P.off; C.fill(toPath([[1382, 340], [1434, 334], [1620, 1010], [1180, 1010]], true)); C.restore(); } C.restore();
  fade((1 - left) * .80); return left;
}
function shot3(t) {
  cam(W / 2, H / 2 + 5 * t, (1.02 + .012 * t) * breathe(t), () => {
    const left = street(t, .35, 3.7, { px: t * 10 }); const k = 1 - left;
    at(800 - t * 14, 1034, 1.5, 0, () => { if (k < .9) eliasBack({ rim: mix('#7c86a6', P.char3, k), head: -.03 }); alpha(ss(.55, 1, k), () => eliasBack({ sil: '#05070e', ink: mix(P.char4, P.off, ss(.8, 1, k)), w: 3.6, head: -.03 })); });
  });
  fade(ss(3.6, 4.4, t) * .12); vignette(.55);
}

// 4 ------------------------------------------------ terrace chorus, cut on the beat
function terraceBG(px, key = 'tr') {
  put(layer(key, W + 300, H, () => {
    paintBands(0, 0, W + 300, H, P.night0, '#26386a', 21, 12, .08); const q = rnd(8); let x = -30, i = 0; while (x < W + 300) { const w = 110 + q() * 190, h = 170 + q() * 330; block(x, 760 - h, w, h + 60, mix(P.night1, P.char2, q()), 2000 + i * 50, { lit: 1, cw: 44, ch: 54, w: 4 }); x += w + q() * 16; i++; }
    shape(rect(-40, 760, W + 400, 400), { fill: P.char1, ink: INK, w: 7, seed: 22, tex: .8 });
  }), -100 - px * .4, 0);
  C.save(); C.translate(-px * .7, 0); for (let i = 0; i < 24; i++) line([[i * 92 - 40, 640], [i * 92 - 40, 850]], 7, P.char0, 560 + i, { taper: .02 }); line([[-60, 640], [900, 636], [2200, 642]], 16, P.char0, 590, { taper: .01 }); line([[-60, 630], [900, 626], [2200, 632]], 4, P.char4, 591, { taper: .01 });
  // string of pale bulbs
  const f = x => 120 + 70 * Math.sin(x / 1920 * Math.PI * 2.6 + .4) ** 2; const pts = []; for (let x = -60; x < 2200; x += 90) pts.push([x, f(x)]); line(pts, 4, P.char0, 592, { taper: .01 }); for (let x = 20; x < 2150; x += 150) { shape(circ(x, f(x) + 17, 10, 13, 8), { fill: P.off, ink: INK, w: 3, seed: 593 + x, tex: .1 }); glow(x, f(x) + 17, 90, .3, P.off2); } C.restore();
}
const MAN = ['#6b7183', '#4d5a7c', '#7d8291', '#58617a', '#434f72'];
function shot4(t) {
  const b = beat(t), m = i => clamp(beat(t + (i % 2) * .04) * 1.25) * (.7 + .3 * h2(i, Math.floor(t * 2))), z = 1 + .022 * b;
  const smk = (a, n = 26) => smoke((u, id) => [W * h2(id, 1) + u * 160, H * (1.02 - u * 1.0), 130 + 170 * u], t, { a, n, speed: .22, colors: [P.char4, P.char3, P.night4] });
  if (t < 1.5) cam(W / 2 + t * 24, H / 2, z, () => { // wide
    terraceBG(t * 40); [[330, .92, 0], [660, 1.0, 1], [980, .96, 2], [1290, 1.03, 3], [1600, .92, 0]].forEach(([x, s, k], i) => at(x, 860, s * 1.0, Math.sin(t * 6.28 + i) * .02, () => smokeMan({ id: i, k, fill: MAN[i], mouth: m(i), bounce: -b * (i % 2 ? 1.4 : .8), rim: P.off2, tilt: Math.sin(t * 6.28 + i * 2) * .07, arm: i == 1 ? [[96, -130], [210, -110], [300, -150]] : i == 3 ? [[-96, -130], [-200, -190], [-250, -300 - b * 30]] : null })));
    shape([[300, 900, 1], [1640, 890, 1], [1760, 1100, 1], [160, 1100, 1]], { fill: P.char2, ink: INK, w: 7, seed: 25 }); for (const [i, x] of [560, 840, 1100, 1390].entries()) { shape([[x - 24, 880 - (i % 2) * 14, 1], [x + 24, 880 - (i % 2) * 14, 1], [x + 18, 962, 1], [x - 18, 962, 1]], { fill: i % 2 ? P.night4 : P.char4, ink: INK, w: 5, seed: 26 + i }); line([[x - 14, 890], [x - 11, 944]], 4, P.off2, 32 + i); }
    smk(.55); at(1560 - t * 50, 1330, 2.5, 0, () => eliasBack({ rim: P.char5, head: .06 })); });
  else if (t < 2.5) { const u = t - 1.5, hit = u < .5 ? ss(.12, .0, Math.abs(u - .0)) : 0; const down = u < .5 ? easeIn(u / .5) : 1; cam(W / 2, H / 2 - 10, 1.0 + .05 * (u >= .5 ? beat(t) : 0), () => { // shoulder slap
      terraceBG(260); at(575, 1080, 2.1, .03 + (u >= .5 ? .05 * beat(t) : 0), () => smokeMan({ id: 5, k: 2, fill: MAN[1], mouth: m(0), rim: P.off2, mx: 12 })); const hx = lerp(-150, -236, down), hy = lerp(-330, -170, down); at(1310, 1080, 2.1, -.05, () => smokeMan({ id: 6, k: 1, fill: MAN[0], mouth: m(1), rim: P.off2, mx: -12, arm: [[-92, -130], [lerp(-160, -190, down), lerp(-250, -130, down)], [hx, hy]] }));
      if (u >= .5) { const k = beat(t); for (let i = 0; i < 9; i++) { const a = -2.9 + i * .33; line([[814 + Math.cos(a) * 90, 710 + Math.sin(a) * 70], [814 + Math.cos(a) * (120 + 90 * (1 - k)), 710 + Math.sin(a) * (100 + 90 * (1 - k))]], 13 * k, P.off2, 600 + i); } } smk(.5); }); }
  else if (t < 3.5) cam(W / 2, H / 2, z * 1.02, () => { // three mouths
    terraceBG(420); for (const [i, x, k, s] of [[0, 380, 0, 2.9], [2, 1560, 3, 2.9], [1, 965, 1, 3.35]]) at(x, 1420, s, Math.sin(t * 6.28 + i * 2) * .035, () => smokeMan({ id: 8 + i, k, fill: MAN[i], mouth: m(i), bounce: -b, rim: P.off2 })); smk(.55, 20); });
  else if (t < 4) { const u = (t - 3.5) / .5, k = easeOut(u * 2.2); cam(W / 2, H / 2, 1 + .06 * (1 - u), () => { // hands clasp
      terraceBG(90); const L = lerp(420, 0, k); C.save(); C.translate(-L, 0); limb([[-100, 960], [380, 800], [760, 610]], [170, 140, 96], { fill: MAN[0], ink: INK, w: 10, seed: 610 }); shape([[720, 520], [860, 440], [1010, 450], [1050, 540], [1010, 660], [880, 720], [760, 700]], { fill: P.char3, ink: INK, w: 9, seed: 611 }); C.restore(); C.save(); C.translate(L, 0); limb([[2040, 1000], [1560, 830], [1170, 630]], [170, 140, 96], { fill: MAN[1], ink: INK, w: 10, seed: 612 }); shape([[1200, 700], [1060, 720], [930, 640], [900, 540], [960, 450], [1090, 440], [1210, 520]], { fill: '#39425f', ink: INK, w: 9, seed: 613 }); for (let i = 0; i < 4; i++) shape([[930 + i * 12, 480 + i * 48], [850 + i * 10, 470 + i * 50], [826 + i * 12, 500 + i * 48], [860 + i * 12, 524 + i * 46], [950 + i * 10, 524 + i * 46]], { fill: '#39425f', ink: INK, w: 7, seed: 614 + i }); C.restore();
      if (k > .8) for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + .2; line([[970 + Math.cos(a) * 260, 580 + Math.sin(a) * 230], [970 + Math.cos(a) * (320 + 160 * u), 580 + Math.sin(a) * (290 + 130 * u)]], 16 * (1.1 - u), P.off2, 620 + i); } smk(.4, 16); }); }
  else if (t < 4.5) cam(W / 2, H / 2, 1 + .05 * b, () => { terraceBG(300); at(960, 2160, 7.2, 0, () => smokeMan({ id: 12, k: 0, fill: MAN[0], mouth: m(0), rim: P.off2 })); smk(.5, 14); });
  else cam(W / 2, H / 2 - (t - 4.5) * 14, z * (1.03 + .06 * (t - 4.5)), () => { // arms over shoulders
    terraceBG(500); [[250, 1.35, 3], [600, 1.45, 0], [970, 1.5, 1], [1340, 1.45, 2], [1690, 1.35, 0]].forEach(([x, s, k], i) => at(x + Math.sin(t * 6.28) * 14, 1080, s, Math.sin(t * 6.28) * .03, () => smokeMan({ id: 14 + i, k, fill: MAN[i], mouth: m(i), bounce: -b * 1.3, rim: P.off2, tilt: Math.sin(t * 6.28) * .06, arm: i < 4 ? [[92, -128], [180, -158], [262, -130]] : null }))); smk(.6, 30); curtain(ss(5.2, 6.05, t), t, undefined, 3); });
  vignette(.5);
}

// 5 ------------------------------------------------ shadows into vultures
let MORPH = null;
function resample(pts, n) { const d = curve(pts, true, 4); d.push(d[0]); const L = [0]; for (let i = 1; i < d.length; i++)L.push(L[i - 1] + Math.hypot(d[i][0] - d[i - 1][0], d[i][1] - d[i - 1][1])); const out = []; let j = 0; for (let i = 0; i < n; i++) { const s = L[L.length - 1] * i / n; while (L[j + 1] < s) j++; const u = (s - L[j]) / (L[j + 1] - L[j] || 1); out.push([lerp(d[j][0], d[j + 1][0], u), lerp(d[j][1], d[j + 1][1], u)]); } return out; }
const MANOUT = [[-96, 0, 1], [-112, -100], [-104, -180], [-60, -216], [-34, -236], [-46, -290], [-36, -328], [0, -344], [36, -330], [46, -290], [34, -236], [60, -216], [104, -180], [112, -100], [96, 0, 1]];
function shadowBird(k, x, y, s, sx, c, id) { if (!MORPH) { MORPH = [resample(MANOUT, 130), resample(VUL, 130)]; } const e = ss(0, 1, k); at(x, y, s, 0, () => { const p = MORPH[0].map((a, i) => [lerp(a[0], MORPH[1][i][0], e) + n1(i * .3 + F * .15, id) * 16 * Math.sin(Math.PI * k), lerp(a[1], MORPH[1][i][1], e) + n1(i * .3 + 60 + F * .15, id) * 16 * Math.sin(Math.PI * k)]); shape(p, { fill: c, ink: INK, w: 6, seed: 640 + id, step: 12, boil: 1.5, tex: .4 }); if (k > .75) alpha((k - .75) * 4, () => shape(circ(176, -512, 10, 9, 8), { fill: P.off, seed: 650 + id, tex: 0, edge: 0 })); }, sx); }
const s5bg = () => put(layer('s5c', W, H, () => paintBands(0, 0, W, H, P.night1, P.night3, 36, 12, .08)));
function shot5(t) {
  const b = beat(t);
  if (t < 1.5) { const k = ss(.15, 1.3, t); cam(W / 2, H / 2 - 40 * k, 1 + .03 * k + .015 * b, () => {
      put(layer('s5wall', W + 100, H + 100, () => { paintBands(0, 0, W + 100, H + 100, P.night3, P.night4, 31, 12, .1); const q = rnd(5); for (let i = 0; i < 26; i++) { const x = q() * W, y = q() * 800; line([[x, y], [x + 60 + q() * 50, y + 2]], 4, P.night2, 660 + i); line([[x, y], [x, y + 28]], 3.4, P.night2, 690 + i); } }), -40, -90);
      [[430, 1, 1], [960, 1.18, 1], [1490, 1, -1]].forEach(([x, q, sx], i) => shadowBird(clamp(k * 1.3 - i * .12), x + (sx > 0 ? -60 : 60) * k, 890, lerp(.95, 1.36, k) * q, sx, mix(P.night1, P.char0, k), i));
      shape(rect(-60, 872, W + 200, 300), { fill: P.char1, ink: INK, w: 7, seed: 32, tex: .8 });
      [[430, .62, 0], [960, .68, 1], [1490, .62, 2]].forEach(([x, s, kk], i) => at(x, 1010, s * 1.05, 0, () => smokeMan({ id: 20 + i, k: kk, fill: MAN[i], mouth: clamp(b * 1.2), bounce: -b, rim: P.off2 }))); curtain(1 - ss(0, .75, t), t + 6, undefined, 3); }); }
  else if (t < 2) cam(W / 2, H / 2, 1 + .06 * b, () => { put(layer('s5b', W, H, () => paintBands(0, 0, W, H, P.night2, P.night4, 35, 10, .1))); at(560, 2080, 3.2, -.03, () => vulture({ id: 1, jaw: .35 + b * .8 })); }, -.02);
  else if (t < 3) { const u = t - 2; cam(W / 2, H / 2, 1.02 + .02 * b, () => { // tiny angels between the birds
      s5bg(); glow(960, 560, 380, .55); [[850, 590, .9], [960, 520, 1.12], [1070, 596, .9]].forEach(([x, y, s], i) => at(x, y + Math.sin(t * 4 + i) * 9, s, Math.sin(t * 3 + i) * .06, () => angel({ t, id: i, sing: .5 + .5 * Math.sin(t * 9 + i * 2) }))); for (let i = 0; i < 3; i++) alpha(.5 - i * .14, () => line(circ(960, 520, 150 + i * 46 + u * 26, 120 + i * 40 + u * 22, 14, -2.6).slice(0, 6), 4, P.goldL, 700 + i));
      const c = u * 110; at(60 + c, 1200, 1.95, .05, () => vulture({ id: 2, jaw: .2 + b * .9, wing: .5 + .15 * b, sides: [-1] })); at(1860 - c, 1200, 1.95, -.05, () => vulture({ id: 3, jaw: .2 + beat(t + .06) * .9, wing: .5 + .15 * b, sides: [-1] }), -1); }); }
  else if (t < 3.5) { const u = (t - 3) * 2; cam(W / 2, H / 2, 1.02 + .05 * b, () => { // drowned out
      s5bg(); const g = 1 - ss(.3, .95, u); glow(960, 540, 330, .6 * g); alpha(g, () => at(960, 540, 1.5 - .4 * u, Math.sin(t * 20) * .08, () => angel({ t: t * 1.5, id: 1, sing: 1 }))); const k = easeOut(u * 1.9); for (const s of [-1, 1]) for (let i = 0; i < 7; i++) { const y = -60 + i * 190, L = lerp(1150, 560 - Math.abs(i - 3) * 40 - 300 * ss(.4, 1, u) , k) ; const x0 = 960 + s * 1100, x1 = 960 + s * (L - 330); shape([[x0, y - 90, 1], [lerp(x0, x1, .6), y - 74], [x1, y + 44, 1], [lerp(x0, x1, .55), y + 92], [x0, y + 120, 1]], { fill: i % 2 ? P.char0 : P.char1, ink: P.char3, w: 6, seed: 710 + i + s * 9 }); line([[x0, y + 10], [x1 + s * 60, y + 40]], 6, P.char3, 730 + i + s * 9); } }); }
  else { const u = t - 3.5; cam(W / 2, H / 2 + u * 12, 1.03, () => { // feathers that never land
      put(layer('s5e', W, H + 60, () => { paintBands(0, 0, W, H + 60, P.night0, P.night2, 38, 12, .08); shape([[-20, 900], [500, 880], [1100, 896], [1960, 876], [1960, 1200, 1], [-20, 1200, 1]], { fill: P.char0, ink: INK, w: 8, seed: 39, tex: .8 }); line([[-20, 900], [500, 880], [1100, 896], [1960, 876]], 5, P.char3, 40); }));
      [[620, 60, .0], [830, -60, .2], [1010, 130, .1], [1200, 10, .3], [1390, -20, .05], [960, -190, .35], [1110, -230, .15]].forEach(([x, y, d], i) => { const v = clamp((u + .35 - d) / 1.7), yy = y + 760 * v, a = ss(860, 560, yy); const xx = x + Math.sin(v * 7 + i) * 80; glow(xx, yy, 120, .42 * a); alpha(a, () => at(xx, yy, 1.35, Math.sin(v * 7 + i + 1.4) * .9, () => feather({ id: i, c: mix(P.char5, P.gold, a) }))); }); wash(200, 200, 420, P.char0, .7, 2, 1); wash(1760, 160, 460, P.char0, .7, 4, 2); }); fade(ss(4.6, 5, t) * .6); }
  vignette(.55);
}

// 6 ------------------------------------------------ carrying the heart-house, the eye, the wake
function eye(x, y, s, open, lx, ly, a = 1) {
  alpha(a, () => at(x, y, s, 0, () => {
    const o = open, up = [[-470, 20, 1], [-300, -130 * o], [-20, -215 * o], [260, -150 * o], [480, -10, 1]], lo = [[250, 130 * o], [0, 178 * o], [-270, 120 * o]]; const all = up.concat(lo);
    if (o > .06) shape(all, { fill: '#aeb3c0', seed: 740, tex: .7, boil: 1.2, inner: () => { wash(-300, -30, 260, P.night3, .8, 1); wash(330, 0, 260, P.night3, .8, 3); shape(circ(lx, ly, 172, 172, 14), { fill: P.night3, ink: INK, w: 11, seed: 741 }); for (let i = 0; i < 26; i++) { const an = i / 26 * TAU; line([[lx + Math.cos(an) * 84, ly + Math.sin(an) * 84], [lx + Math.cos(an) * (130 + 28 * h2(i, 4)), ly + Math.sin(an) * (130 + 28 * h2(i, 4))]], 6, i % 2 ? P.char5 : P.night4, 742 + i); } shape(circ(lx, ly, 78, 78, 12), { fill: '#04050a', seed: 770, tex: 0 }); shape(circ(lx - 40, ly - 50, 22, 28, 9), { fill: P.off, seed: 771, tex: 0, edge: 0 }); C.save(); C.translate(0, -70); C.fillStyle = 'rgba(4,6,14,.5)'; C.fill(toPath(curve([[-480, 40, 1], [-300, -80 * o], [-20, -140 * o], [260, -90 * o], [490, 20, 1], [490, -300, 1], [-490, -300, 1]], true), true)); C.restore(); } });
    line(up, 24, '#05060c', 772, { taper: .3 }); line([[-470, 20], [-270, 120 * o], [0, 178 * o], [250, 130 * o], [480, -10]], 12, '#05060c', 773, { taper: .3 }); line(up.map(p => [p[0] * .96, p[1] - 58 - 10 * o]), 9, P.char4, 774, { taper: .4 }); for (let i = 0; i < 9; i++) { const u = i / 8, px = lerp(-380, 400, u), py = -205 * o * Math.sin(Math.PI * (u * .9 + .05)) + 4; line([[px, py], [px + (u - .5) * 80, py - 46 - 26 * Math.sin(u * 3.1)]], 9, '#05060c', 780 + i, { taper: .5 }); }
  }));
}
const pack = (g, beatv) => () => { line([[8, -150], [-20, -120], [-46, -96]], 5, P.char5, 790); line([[-18, -52], [-46, -40]], 5, P.char5, 791); at(-112, -92, .86, -.10, () => heartHouse({ lit: g, beat: beatv, w: 4 })); };
function controller(x, y, s) {
  at(x, y, s, 0, () => {
    wash(0, 40, 260, P.char0, .9, 5, 0, .35);
    line([[-40, -74], [-60, -130], [-150, -140], [-230, -96], [-300, -110]], 7, INK, 791); shape(rect(-318, -122, 24, 18), { fill: P.char5, ink: INK, w: 3, seed: 792 });
    at(-14, 4, 1, -.10, () => { shape([[-14, -76, 1], [-70, -84], [-130, -66], [-168, 0], [-186, 66], [-160, 92], [-126, 78], [-84, 26], [-34, 20, 1], [-6, 4, 1], [-26, -14, 1], [0, -40, 1]], { fill: P.char4, ink: INK, w: 6, seed: 793 }); shape([[-122, -44, 1], [-108, -44, 1], [-108, -30, 1], [-94, -30, 1], [-94, -16, 1], [-108, -16, 1], [-108, -2, 1], [-122, -2, 1], [-122, -16, 1], [-136, -16, 1], [-136, -30, 1], [-122, -30, 1]], { fill: P.char1, ink: INK, w: 3.4, seed: 794 }); shape(circ(-62, 0, 21, 17), { fill: P.char1, ink: INK, w: 4, seed: 795 }); shape(circ(-62, -5, 14, 10), { fill: P.char3, ink: INK, w: 3, seed: 796 }); });
    at(34, 14, 1, .20, () => { shape([[0, -76, 1], [60, -84], [120, -66], [158, 0], [176, 66], [150, 92], [116, 78], [74, 26], [30, 20, 1], [4, 14, 1], [18, -12, 1], [-6, -34, 1]], { fill: P.char4, ink: INK, w: 6, seed: 797 }); for (const [i, p] of [[104, -48], [124, -24], [84, -24], [104, 0]].entries()) shape(circ(p[0], p[1], 9.5, 8.5, 8), { fill: i == 0 ? P.off2 : P.char2, ink: INK, w: 3, seed: 798 + i }); });
    line([[10, -70], [22, -40], [2, -14], [16, 20]], 4, P.off2, 803); for (let i = 0; i < 5; i++) shape([[-30 + i * 22, 44 + (i % 2) * 14, 1], [-18 + i * 22, 38 + (i % 2) * 14, 1], [-14 + i * 22, 52 + (i % 2) * 12, 1]], { fill: P.char5, ink: INK, w: 2.4, seed: 804 + i });
  });
}
function flower(x, y, s, r) { at(x, y, s, r, () => { line([[0, 0], [-6, 60], [4, 130], [0, 176]], 6, '#55607f', 811); shape([[0, 96, 1], [28, 72], [46, 78, 1], [26, 100]], { fill: '#55607f', ink: INK, w: 3, seed: 812 }); for (let i = 0; i < 7; i++) { const a = i / 7 * TAU - .4; shape([[0, 0, 1], [Math.cos(a - .32) * 32, Math.sin(a - .32) * 28], [Math.cos(a) * 46, Math.sin(a) * 40], [Math.cos(a + .32) * 32, Math.sin(a + .32) * 28]], { fill: P.off, ink: INK, w: 3, seed: 813 + i, tex: .4 }); } shape(circ(0, 0, 11, 10, 8), { fill: P.char4, ink: INK, w: 3, seed: 821 }); }); }
const s6bg = () => put(layer('s6', W, H, () => paintBands(0, 0, W, H, '#05070f', P.night1, 41, 12, .07)));
// where the kneeling hand is, so the flower really is held
function kneelHand(x, y, s, lean, arm) { const [t, e] = arm, px = 2 + Math.sin(t) * 66 + Math.sin(t + e) * 72, py = -142 + Math.cos(t) * 66 + Math.cos(t + e) * 72; return [x + s * (px * Math.cos(lean) - py * Math.sin(lean)), y + s * (-100 + px * Math.sin(lean) + py * Math.cos(lean))]; }
function shot6(t) {
  const hb = Math.pow(Math.max(0, Math.sin(t * Math.PI)), 8);
  if (t < 2.25) { const ex = lerp(-150, 170, ss(.2, 2.2, t)); const op = ss(.25, .8, t) * (1 - Math.exp(-Math.pow((t - 1.55) / .09, 2)));
    s6bg();
    cam(W / 2 + t * 10, H / 2, 1.02, () => eye(1000, 370, 1.35, Math.max(op, .02), ex, 40 * ss(.6, 1.4, t), ss(.05, .5, t) * .92));
    C.save(); C.translate(-t * 60, 0); shape([[-100, 880], [600, 858], [1300, 880], [2300, 860], [2300, 1200, 1], [-100, 1200, 1]], { fill: P.char1, ink: INK, w: 8, seed: 42, tex: .9 }); for (let i = 0; i < 12; i++) line([[i * 200 - 60, 930 + (i % 3) * 46], [i * 200 + 70, 926 + (i % 3) * 46]], 6, P.char3, 43 + i); C.restore();
    const x = lerp(520, 1050, t / 2.25); glow(x - 190, 610, 470, .85 + .12 * hb); wash(x, 966, 230, P.char0, .9, 3, 0, .2); at(x, 968, 1.42, 0, () => eliasSide({ ph: t * 5.4, lean: .26, head: .18, pack: pack(1, hb) })); }
  else { const u = t - 2.25, lay = ss(.1, 1.15, u), fl = ss(1.35, 1.6, u);
    s6bg(); cam(W / 2 + 10 * u, H / 2 + 4 * u, 1.02 + .02 * u, () => {
      eye(1400, 260, .86, .62, -60, 60, .5);
      shape([[-100, 850], [600, 836], [1300, 850], [2100, 836], [2100, 1200, 1], [-100, 1200, 1]], { fill: P.char1, ink: INK, w: 8, seed: 42, tex: .9 }); for (let i = 0; i < 10; i++) line([[i * 210 - 20, 900 + (i % 3) * 52], [i * 210 + 120, 896 + (i % 3) * 52]], 7, P.char3, 43 + i);
      glow(420, 520, 560, .85 + .12 * hb); if (fl) glow(1545, 690, 330, .5 * fl * (.9 + .1 * n1(t * 7, 3)), P.off);
      controller(1090, 895, 1.28);
      // candle
      shape([[1512, 790, 1], [1524, 778], [1566, 776], [1578, 790, 1], [1582, 940, 1], [1508, 940, 1]], { fill: P.off2, ink: INK, w: 5.5, seed: 830 }); line([[1520, 790], [1522, 834], [1516, 858]], 7, P.off, 831); shape(circ(1545, 942, 66, 14, 12), { fill: P.char3, ink: INK, w: 5, seed: 832 }); line([[1545, 782], [1547, 762]], 5, INK, 833);
      if (fl) { const w = n1(t * 5, 9) * 6; shape([[1546, 766, 1], [1528, 742], [1534, 712], [1546 + w, 676 + 14 * (1 - fl), 1], [1560, 714], [1564, 744]], { fill: P.off, ink: P.char5, w: 3.5, seed: 834, tex: .15, edge: 0 }); shape([[1546, 762, 1], [1538, 744], [1546 + w * .4, 718, 1], [1555, 744]], { fill: P.silver, seed: 835, tex: 0, edge: 0 }); }
      const pose = l => ({ lean: .26 + .20 * l, arm: [lerp(1.25, .98, l), lerp(.30, .16, l)] }), back = ss(1.25, 2.0, u), p1 = pose(lay), p2 = pose(lay - .55 * back);
      const h = kneelHand(560, 985, 2, p1.lean, p1.arm), rr = lerp(.15, 1.22, lay), gx = -4, gy = 150, k = 1.15, drop = ss(1.15, 1.45, u); // held, then let go onto the pad
      flower(lerp(h[0] - k * (gx * Math.cos(rr) - gy * Math.sin(rr)), 1168, drop), lerp(h[1] - k * (gx * Math.sin(rr) + gy * Math.cos(rr)), 812, drop), k, lerp(rr, 1.42, drop));
      at(560, 985, 2.0, 0, () => eliasSide({ walk: 0, kneel: 1, lean: p2.lean, head: .30, closed: u > 1.7, arm: [p2.arm[0] - .35 * back, p2.arm[1] + .2 * back], pack: pack(1, hb) }));
    }); }
  vignette(.6);
}

// 7 ------------------------------------------------ the companion thins into ink; the list
function shot7(t) {
  const stop = ss(3.1, 3.9, t), adv = t - Math.max(0, t - 3.1) * stop * .0, w = 1 - stop, ph = 5.0 * (t < 3.1 ? t : 3.1 + (1 - Math.exp(-(t - 3.1) * 2.2)) / 2.2), cx = ph / 5 * 150;
  put(layer('s7', W + 200, H, () => { paintBands(0, 0, W + 200, H, P.night1, '#3a4c7d', 51, 13, .08); }), -30 - cx * .05, 0);
  // queue of faceless shadows with the long list
  C.save(); C.translate(-cx * .35, 0); shape([[-200, 742], [900, 730], [2500, 744], [2500, 900, 1], [-200, 900, 1]], { fill: P.night2, ink: INK, w: 5, seed: 52 });
  const lx = i => 60 + i * 158, sway = i => Math.sin(t * 1.4 + i * 1.1) * 5;
  for (let i = -1; i < 14; i++) { const x = lx(i), h = 1 + .16 * (h2(i + 5, 6) - .5), c = mix('#121a35', P.char1, h2(i + 5, 2)); at(x + sway(i), 752, 1.06 * h, 0, () => { shape([[-44, 10, 1], [-46, -120], [-52, -210], [-30, -252], [-16, -262], [16, -262], [30, -252], [52, -210], [46, -120], [44, 10, 1]], { fill: c, ink: INK, w: 4, seed: 840 + i }); shape([[-26, -262], [-31, -300], [-22, -334], [0, -344], [22, -334], [31, -300], [26, -262], [0, -252]], { fill: c, ink: INK, w: 4, seed: 860 + i }); }); }
  const top = [], bot = []; for (let x = -160; x < 2400; x += 60) { const y = 572 + Math.sin(x * .0199 + 1) * 13 + Math.sin(x * .007 + t * 1.6) * 9; top.push([x, y]); bot.push([x, y + 92]); }
  shape(top.concat(bot.slice().reverse()), { fill: P.off2, ink: INK, w: 4.5, seed: 880, boil: 1 }); for (let k = 0; k < 46; k++) { const x = -120 + k * 54, y = 572 + Math.sin(x * .0199 + 1) * 13 + Math.sin(x * .007 + t * 1.6) * 9; for (let r = 0; r < 4; r++) if (h2(k, r) > .12) line([[x, y + 20 + r * 17], [x + 20 + 16 * h2(k, r, 2), y + 20 + r * 17]], 4, P.char3, 890 + k * 4 + r, { boil: .5 }); }
  for (let i = -1; i < 14; i++) for (const s of [-1, 1]) shape(circ(lx(i) + sway(i) + s * 34, 578 + Math.sin(lx(i) * .0199 + 1) * 13, 12, 15, 8), { fill: '#121a35', ink: INK, w: 3.4, seed: 1100 + i * 2 + s }); C.restore();
  for (let i = 0; i < 7; i++) wash(i * 330 + n1(t * .3 + i, 7) * 60 - cx * .3, 780, 260, P.night3, .5, i, i, .4);
  // ground
  put(layer('s7g', 2900, 330, () => { paintBands(0, 0, 2900, 330, P.char2, P.char0, 53, 6, .1); line([[0, 10], [1400, 6], [2900, 12]], 8, P.char4, 54, { taper: .01 }); for (let i = 0; i < 18; i++) line([[i * 170, 60 + (i % 4) * 55], [i * 170 + 110, 56 + (i % 4) * 55]], 6, P.char3, 55 + i); }), -cx * 1.0 - 40, 820);
  // friend
  const g = ss(1.0, 3.2, t), gone = ss(3.0, 4.6, t), fxp = 700; wash(1130, 1010, 210, P.char0, .85, 2, 0, .2); wash(fxp, 1000, 200, P.char0, .8 * (1 - g), 4, 0, .2);
  const h0 = [HOOD, HOODd, HOODl]; [HOOD, HOODd, HOODl] = [P.char5, P.char4, P.off2]; GHOST = g * .97;
  sheet(() => at(fxp - gone * 26, 1000, 1.5, 0, () => eliasSide({ ph: ph + .7, walk: Math.max(w, .001), bare: 1, lean: .04 })), (1 - gone) * (1 - .25 * g), () => { if (gone > 0) { C.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 40; i++) { const k = h2(i, 1), s = ss(k * .7, k * .7 + .3, gone); wash(fxp - 160 + 320 * h2(i, 2), 330 + 690 * h2(i, 3), 170 * s, '#ffffff', 1, i, i); } } });
  GHOST = 0;[HOOD, HOODd, HOODl] = h0;
  if (g > .3) for (let i = 0; i < 26; i++) { const st = 1.5 + 2.4 * h2(i, 11), v = (t - st) / 1.7; if (v < 0 || v > 1) continue; const x = fxp - 90 + 180 * h2(i, 12) - v * 260 - 40 * Math.sin(v * 5 + i), y = 420 + 520 * h2(i, 13) - v * 150; alpha((1 - v) * .8, () => at(x, y, .7 + h2(i, 14), v * 5 + i, () => shape([[-14, -8, 1], [10, -12, 1], [15, 7, 1], [-9, 11, 1]], { fill: P.off2, ink: P.char4, w: 1.6, seed: 1200 + i }))); }
  at(1130, 1010, 1.55, 0, () => eliasSide({ ph, walk: Math.max(w, .001), lean: .07 + .05 * stop, flip: t > 3.45, head: t > 3.45 ? .06 : .08 + .1 * ss(1.8, 3, t), rim: P.night4 }));
  vignette(.5 + .3 * stop, 1130, 620); fade(ss(4.5, 5, t) * .8);
}

// 8 ------------------------------------------------ microphone and record, the only gold
function shot8(t) {
  const on = t < .12 ? 0 : t < .2 ? .7 : t < .3 ? .35 : ss(.3, .7, t) * .2 + .8, pul = .9 + .1 * Math.sin(t * TAU), g = on * pul;
  cam(W / 2 + 18 * t, H / 2 + 6 * t, 1.0 + .022 * t, () => {
    put(layer('s8', W + 160, H + 80, () => {
      paintBands(0, 0, W + 160, H + 80, '#0a0d18', '#161a29', 61, 12, .07); shape([[-20, 860, 1], [2100, 860, 1], [2100, 1200, 1], [-20, 1200, 1]], { fill: P.char1, ink: INK, w: 8, seed: 62, tex: .9 }); for (let i = 0; i < 8; i++) line([[i * 280, 866], [i * 330 - 160, 1180]], 4.5, INK, 63 + i);
      line([[210, 0], [214, 860]], 7, INK, 71); line([[-10, 40], [210, 0]], 6, INK, 72);
      shape(rect(330, 130, 250, 300), { fill: P.night1, ink: INK, w: 9, seed: 73 }); line([[455, 130], [455, 430]], 8, INK, 74); line([[330, 280], [580, 280]], 8, INK, 75); shape(rect(312, 430, 286, 22), { fill: P.char3, ink: INK, w: 6, seed: 76 });
      // crates of sleeves
      shape(rect(250, 720, 250, 190), { fill: P.char2, ink: INK, w: 7, seed: 77 }); for (let i = 0; i < 10; i++) shape(rect(262 + i * 22, 690 + (i % 3) * 9, 17, 90), { fill: [P.char4, P.night3, P.char3][i % 3], ink: INK, w: 3, seed: 78 + i }); line([[250, 780], [500, 780]], 5, INK, 89);
    }), -80, -40);
    glow(1420, 640, 980, .55 * g); glow(1010, 470, 520, .45 * g);
    // light pool on wall
    // table + turntable
    shape([[1120, 800, 1], [1830, 800, 1], [1880, 856, 1], [1080, 856, 1]], { fill: mix(P.char3, '#7a5a22', .35 * on), ink: INK, w: 7, seed: 100 }); for (const x of [1130, 1810]) shape(rect(x, 856, 26, 230), { fill: P.char2, ink: INK, w: 6, seed: 101 + x });
    shape([[1190, 740, 1], [1770, 740, 1], [1790, 806, 1], [1170, 806, 1]], { fill: P.char2, ink: INK, w: 7, seed: 104 }); shape([[1230, 640, 1], [1730, 640, 1], [1770, 742, 1], [1190, 742, 1]], { fill: P.char3, ink: INK, w: 7, seed: 105 });
    const rx = 1440, ry = 690; shape(circ(rx, ry + 5, 196, 45, 20), { fill: '#08090d', ink: INK, w: 5, seed: 106, boil: .7 }); for (let i = 0; i < 5; i++) { const q = circ(rx, ry, 180 - i * 25, 41 - i * 5.8, 24); line(q.concat([q[0]]), 2.4, '#2a2620', 107 + i, { taper: 0, boil: .5 }); }
    for (const s of [0, Math.PI]) for (let r = 0; r < 4; r++) { const a = s + t * 3.5, rr = 176 - r * 28, pts = []; for (let k = 0; k <= 6; k++) pts.push([rx + Math.cos(a + k * .1) * rr, ry + Math.sin(a + k * .1) * rr * .23]); alpha(on, () => line(pts, 7 - r, r % 2 ? P.gold : P.goldL, 113 + r, { taper: .45 })); }
    shape(circ(rx, ry, 58, 14, 14), { fill: mix('#3a3020', P.gold, on), ink: INK, w: 3.4, seed: 118, tex: .3 }); shape(circ(rx + Math.cos(t * 3.5) * 32, ry + Math.sin(t * 3.5) * 7.5, 7, 3, 7), { fill: '#6b4710', seed: 120, tex: 0, edge: 0 }); shape(circ(rx, ry - 1, 5, 3, 7), { fill: INK, seed: 119, tex: 0, edge: 0 });
    shape(circ(1690, 660, 22, 13, 10), { fill: P.char5, ink: INK, w: 4, seed: 121 }); line([[1690, 652], [1660, 640 + Math.sin(t * 5) * 1.5], [1560, 676 + Math.sin(t * 5) * 1.5]], 8, P.char5, 122, { taper: .05 }); shape(rect(1540, 670, 30, 13), { fill: P.off2, ink: INK, w: 3, seed: 123 });
    // golden music, brushed
    ribbon(u => [lerp(rx, 520, u) + Math.sin(u * 5 + t) * 40, ry - 60 - Math.sin(u * 2.6) * 380 + Math.sin(u * 8 - t * 2) * 34], t, { n: 9, w: 62, color: P.gold, color2: P.goldL, a: .95 * on, lw: 11, u0: 0, u1: ss(.4, 2.6, t), spread: u => .25 + u * 1.3 }); for (let i = 0; i < 16; i++) { const v = (h2(i, 3) + t * .16) % 1; alpha(Math.sin(v * Math.PI) * on, () => at(rx - 700 * v * (.6 + .6 * h2(i, 5)), ry - 40 - 480 * v + Math.sin(v * 9 + i) * 50, .6 + .7 * h2(i, 6), i, () => shape(circ(0, 0, 7, 5, 6), { fill: P.goldL, seed: 1300 + i, tex: 0, edge: 0 }))); }
    // Elias
    at(700, 640, 2.35, 0, () => bustSide({ head: -.04 + Math.sin(t * TAU / 2) * .03, closed: 1, w: 2.8, rimF: on > .5 ? P.gold : 0, rim: 0, arm: [[-34, 46], [0, 156], [116, 124]], mid: () => { glow(30, 84, 60, .8 * g); at(30, 84, .16, 0, () => heartHouse({ lit: on, w: 7, beat: beat(t, 1) })); } }));
    hand(700 + 122 * 2.35, 640 + 121 * 2.35, 1.1, 2.1);
    // microphone
    const mx = 968, my = 562; line([[1010, 1080], [1008, 800], [1004, 660]], 13, P.char0, 124, { taper: .02 }); line([[1006, 670], [1000, 626], [984, 596]], 10, P.char3, 125, { taper: .02 }); at(mx, my, 1.2, -.9, () => { shape([[-18, 28, 1], [18, 28, 1], [12, 82, 1], [-12, 82, 1]], { fill: P.char2, ink: INK, w: 4.5, seed: 126 }); shape(circ(0, 0, 31, 34, 12), { fill: mix('#5b4a24', P.gold, on), ink: INK, w: 5, seed: 127, tex: .3 }); for (let i = -2; i <= 2; i++) { line([[i * 11 - 3, -28 + Math.abs(i) * 7], [i * 11 + 3, 28 - Math.abs(i) * 6]], 2.4, '#5a3c0c', 128 + i); line([[-28 + Math.abs(i) * 6, i * 11], [28 - Math.abs(i) * 6, i * 11]], 2.4, '#5a3c0c', 134 + i); } shape(rect(-30, 26, 60, 9), { fill: P.goldL, ink: INK, w: 3, seed: 140 }); }); glow(mx, my, 190, .45 * g);
  });
  vignette(.75, 1080, 600);
}

// 9 ------------------------------------------------ the "shot": ink splash, paper confetti, smoke
function confetti(t, seed, n, ox, oy, o = {}) { for (let i = 0; i < n; i++) { const a = h2(i, 1, seed) * TAU, v = (300 + 900 * h2(i, 2, seed)) * (o.v ?? 1), dr = 1 - Math.exp(-t * 2.2), x = ox + Math.cos(a) * v * dr * .75 + Math.sin(t * 3 + i) * 16, y = oy + Math.sin(a) * v * dr * .5 - 120 * dr + (h2(i, 5, seed) * 120 + 210) * t * t * .55, s = .7 + 1.6 * h2(i, 3, seed), fl = Math.cos(t * (3 + 5 * h2(i, 4, seed)) + i); at(x, y, s, a + t * 2 * (h2(i, 6, seed) - .5), () => { C.scale(1, .25 + .75 * Math.abs(fl)); shape([[-19, -12, 1], [-2, -17, 1], [17, -10, 1], [13, 9, 1], [-4, 15, 1], [-18, 7, 1]], { fill: fl > 0 ? P.off : P.char5, ink: INK, w: 2.4, seed: 1400 + i, tex: .5 }); line([[-12, -7], [1, 2], [10, -5]], 1.6, P.char4, 1500 + i); }); } }
function crumple(x, y, r, k) { at(x, y, r / 100, k, () => { const q = rnd(66), pts = []; for (let i = 0; i < 15; i++) { const a = i / 15 * TAU, d = 82 + q() * 34; pts.push([Math.cos(a) * d, Math.sin(a) * d, 1]); } shape(pts, { fill: P.off2, ink: INK, w: 4, seed: 1600 }); for (let i = 0; i < 15; i++) { const j = (i * 7 + 4) % 15; line([[pts[i][0] * .95, pts[i][1] * .95], [q() * 60 - 30, q() * 60 - 30], [pts[j][0] * .5, pts[j][1] * .5]], 2.6, i % 2 ? P.char4 : P.char5, 1601 + i); } for (let i = 0; i < 5; i++) { const a = q() * TAU; shape([[0, 0, 1], [Math.cos(a) * 60, Math.sin(a) * 60, 1], [Math.cos(a + .7) * 66, Math.sin(a + .7) * 66, 1]], { fill: i % 2 ? P.off : P.char5, seed: 1620 + i, edge: 0 }); } }); }
function shot9(t) {
  if (t < 2.25) { const h = 1.0, imp = t - h; const bg = () => put(layer('s9', W + 100, H, () => { paintBands(0, 0, W + 100, H, P.night2, P.night4, 81, 11, .1); shape(rect(-10, 900, W + 200, 300), { fill: P.char1, ink: INK, w: 8, seed: 82, tex: .9 }); }), -50, 0);
    const sh = imp > 0 ? Math.exp(-imp * 6) * 26 : 0; cam(W / 2 + n1(F * 3, 1) * sh, H / 2 + n1(F * 3, 2) * sh, 1.02 + .05 * ss(0, h, t), () => {
      bg(); if (imp >= 0 && imp < .09) { C.fillStyle = P.off; C.fillRect(-100, -100, W + 200, H + 200); }
      if (imp < .2) { const m = .55 + .45 * Math.abs(Math.sin(t * 15)); at(960, 1010 + (imp > 0 ? 30 : 0), 2.3, imp > 0 ? .1 : Math.sin(t * 17) * .025, () => smokeMan({ id: 30, k: 1, fill: '#5a617a', mouth: m * 1.25, bounce: -m * .6, rim: P.off2, arm: [[98, -130], [190, -190], [210, -300 - m * 20]] }));
        if (imp < 0) for (let i = 0; i < 11; i++) { const a = -2.95 + i * .27 + (i > 5 ? .25 : -.05), r0 = 330 + 30 * m, r1 = r0 + 90 + 140 * m * h2(i, Math.floor(t * 6)); const px = 960 + Math.cos(a) * r0 * 1.15, py = 480 + Math.sin(a) * r0 * .9, qx = 960 + Math.cos(a) * r1 * 1.15, qy = 480 + Math.sin(a) * r1 * .9; line([[px, py, 1], [lerp(px, qx, .4) + 16, lerp(py, qy, .4) - 12, 1], [lerp(px, qx, .55) - 16, lerp(py, qy, .55) + 12, 1], [qx, qy, 1]], 12, P.off2, 1640 + i); } }
      if (imp >= 0) { const s = backOut(imp / .22), a = 1 - ss(.75, 1.3, imp) * .55; splat(930, 560, 330 * s, P.char0, a, 0, .4); splat(1240, 420, 150 * s, P.char0, a, 1, 2); splat(650, 760, 130 * s, P.char0, a, 2, 1); if (imp > .1) for (let i = 0; i < 7; i++) { const x = 740 + i * 75 + 20 * h2(i, 8), L = (90 + 240 * h2(i, 9)) * ss(.1, 1.2, imp); alpha(a, () => brush(curve([[x, 700], [x + 4, 700 + L * .5], [x, 700 + L]]), 15, P.char0, 1660 + i, { taper: .1 })); } }
      if (imp >= .08) { // folds into a paper ball, then bursts
        const k = ss(.08, .55, imp), c = P.off; if (imp < .75) { const r = lerp(360, 130, k); crumple(960, lerp(620, 760, k), r, k * 1.2); } if (imp > .3) confetti(imp - .3, 5, 85, 960, 730); }
      if (imp >= .34) alpha(1, () => confetti(imp - .3, 9, 26, 960, 720, { v: 1.3 })); }); vignette(.5); }
  else { const u = t - 2.25, tilt = ss(1.75, 2.75, u); // Elias and the thread of smoke
    put(layer('s9b', W, H + 800, () => paintBands(0, 0, W, H + 800, P.night0, P.night3, 85, 18, .07)), 0, -800 + 760 * tilt);
    cam(W / 2, H / 2 - 700 * tilt, 1.03 + .01 * u, () => {
      C.save(); C.translate(-u * 10, 0); put(layer('s9f', 2100, 460, () => { const q = rnd(44); let x = -10, i = 0; while (x < 2100) { const w = 150 + q() * 150, h = 160 + q() * 260; block(x, 460 - h, w, h + 20, mix(P.night2, P.char2, q()), 2600 + i * 50, { cw: 46, ch: 54 }); x += w; i++; } }), -40, 660); C.restore();
      confetti(u + 1.2, 12, 34, 1100, 120, { v: 1.2 });
      const lit = ss(.55, .75, u), sp = u > .3 && u < .75 ? 1 : 0, bx = 640, by = 740, s = 3.5; at(bx, by, s, 0, () => bustSide({ head: .10 - .2 * ss(.8, 1.6, u), w: 2.2, closed: u > .9 && u < 1.7, rim: P.night4, rimF: P.night4 }));
      // cigarette follows the mouth
      const hr = .10 - .2 * ss(.8, 1.6, u), mp = [bx + s * (33 * Math.cos(hr) + 24 * Math.sin(hr)), by + s * (33 * Math.sin(hr) - 24 * Math.cos(hr))], dir = hr + .06, tip = [mp[0] + Math.cos(dir) * 118, mp[1] + Math.sin(dir) * 118];
      line([[mp[0] - 10, mp[1]], [lerp(mp[0], tip[0], .5), lerp(mp[1], tip[1], .5)], tip], 19, INK, 1700, { taper: 0, dry: 0 }); line([[mp[0] - 6, mp[1]], [lerp(mp[0], tip[0], .5), lerp(mp[1], tip[1], .5)], [tip[0] - 3, tip[1]]], 13, P.off, 1701, { taper: 0, dry: 0 }); if (lit) { shape(circ(tip[0], tip[1], 9, 9, 8), { fill: P.off, ink: P.char4, w: 3, seed: 1702, tex: 0 }); glow(tip[0], tip[1], 100, .55 + .2 * Math.sin(t * 8), P.off); }
      // lighter hand
      const lh = ss(0, .3, u) * (1 - ss(.85, 1.25, u)), hy = lerp(1260, tip[1] + 118, lh); if (lh > 0) { limb([[980, hy + 420], [1000, hy + 180], [tip[0] + 8, hy + 40]], [100, 84, 62], { fill: HOOD, ink: INK, w: 8, seed: 1703 }); hand(tip[0] + 8, hy + 12, -.2, 4.0); shape(rect(tip[0] - 4, hy - 64, 32, 56), { fill: P.char5, ink: INK, w: 5, seed: 1704 }); if (sp) { const fy = hy - 66, fw = n1(t * 9, 3) * 5; shape([[tip[0] + 12, fy, 1], [tip[0], fy - 18], [tip[0] + 10 + fw, fy - 56, 1], [tip[0] + 25, fy - 18]], { fill: P.off, ink: P.char5, w: 3, seed: 1705, tex: 0, edge: 0 }); glow(tip[0] + 10, fy - 30, 240, .6, P.off); } }
      if (lit) { const k = ss(.65, 2.3, u), path = v => [tip[0] + Math.sin(v * 7.5 - t * .9) * (20 + 130 * v) + (960 - tip[0]) * ss(.3, 1, v), tip[1] - 10 - v * 1500]; ribbon(path, t, { n: 8, w: 46, color: P.char5, color2: P.off2, a: .9, lw: 8, u1: k, spread: v => .12 + v * 2.0, m: 44 }); smoke((v, id) => { const p = path(v); return [p[0], p[1], 24 + 150 * v]; }, t, { n: 30, a: .55, speed: .1, head: k, colors: [P.char5, P.char4, P.off2] }); }
    }); vignette(.5); }
}

// 10 ----------------------------------------------- carried to the moon
function moon(x, y, r, t) {
  glow(x, y, r * 2.1, .5, P.silver); const im = layer('moon', 1000, 1000, () => { shape(circ(500, 500, 460, 460, 22), { fill: P.silver, ink: '#6d7384', w: 9, seed: 91, tex: .8, inner: () => { const q = rnd(19); for (let i = 0; i < 24; i++) wash(130 + q() * 740, 130 + q() * 740, 60 + q() * 170, q() < .7 ? '#8f96a8' : P.off, .55, i, i); for (let i = 0; i < 13; i++) { const cx = 170 + q() * 660, cy = 170 + q() * 660, cr = 16 + q() * 48; shape(circ(cx, cy, cr, cr * .9, 10), { fill: '#a3a9b8', seed: 92 + i }); line(circ(cx, cy, cr, cr * .9, 10, 2.4).slice(0, 6), 5, '#6d7384', 110 + i); line(circ(cx, cy, cr * 1.1, cr, 10, -.6).slice(0, 5), 4, P.off, 130 + i); } wash(840, 700, 420, '#5c6479', .8, 3); wash(760, 860, 380, '#5c6479', .7, 5); } }); }); C.drawImage(im, x - r * 1.087, y - r * 1.087, r * 2.174, r * 2.174); }
function shot10(t) {
  const k = ss(-.5, 4.2, t), cy = k * 1500; const sky = layer('s10', W, H + 500, () => { paintBands(0, 0, W, H + 500, '#060914', P.night3, 95, 18, .06); const q = rnd(3); for (let i = 0; i < 110; i++) { const x = q() * W, y = q() * 1250, r = 1.5 + q() * 3; shape(circ(x, y, r, r, 6), { fill: q() < .5 ? P.off2 : P.char5, seed: i, tex: 0, edge: 0 }); } }); put(sky, 0, -480 + k * 470);
  const mx = 1130, my = lerp(-560, 440, k), mr = 400; moon(mx, my, mr, t);
  const city = (key, n, col, f, h0, sd, cw) => { put(layer(key, W + 100, 900, () => { const q = rnd(sd); let x = -30, i = 0; while (x < W + 100) { const w = 170 + q() * 180, h = h0 + q() * 280; block(x, 900 - h, w, h + 20, mix(col, P.char4, q() * .35), 3000 + sd * 100 + i * 60, { cw, ch: cw * 1.25, sills: cw > 50, w: 4.5 }); x += w + q() * 14; i++; } }), -50, 180 + cy * f); };
  city('c1', 9, P.night3, .42, 330, 4, 42); city('c2', 7, P.char3, .62, 210, 5, 60);
  const ex = lerp(960, 900, k) + Math.sin(t * 1.1) * 26, ey = lerp(760, 640, k) + Math.sin(t * 1.6) * 12;
  const path = v => { const d = 1 - v; return [ex - 20 + Math.sin(d * 6 + t * 1.2) * 190 * Math.pow(d, .8) + 60 * d, ey + 30 + d * 900]; };
  smoke((v, id) => { const p = path(v); return [p[0], p[1], 150 - 60 * v]; }, t, { n: 60, a: .95, speed: .3, colors: [P.char5, P.char4, P.char3, P.off2] }); ribbon(path, t * 1.4, { n: 9, w: 70, color: P.off2, color2: P.char5, a: .9, lw: 20, m: 40, spread: v => 1.5 - .8 * v });
  // crest under his feet
  at(ex, ey, 1.02, .10 + Math.sin(t * 1.3) * .04, () => eliasBack({ rim: P.silver, head: -.05 }));
  for (let i = 0; i < 9; i++) wash(ex - 170 + i * 42 + Math.sin(t * 1.5 + i) * 14, ey + 26 + Math.abs(i - 4) * 7, 84, i % 2 ? P.char5 : P.off2, .75, i, i + t * .5, .7); for (const s of [-1, 1]) { const pts = []; for (let i = 0; i < 18; i++) { const a = i * .42, r = 74 * (1 - i / 21); pts.push([ex + s * (150 + Math.cos(a) * r), ey + 18 - Math.sin(a) * r * .8 + 10]); } line(pts, 11, P.off, 1720 + s, { taper: .4 }); }
  vignette(.5); fade(ss(4.55, 5, t) * .5, P.silver);
}

// 11 ----------------------------------------------- dark smoke becomes a small gold light
function apple(x, y, s, t) { at(x, y + Math.sin(t * 1.7) * 14, s, Math.sin(t * 1.1) * .08, () => {
  shape([[0, -62, 1], [26, -84], [68, -78], [96, -36], [88, 24], [56, 78], [22, 92], [0, 82], [-22, 92], [-56, 78], [-88, 24], [-96, -36], [-68, -78], [-26, -84]], { fill: '#b9bcc4', ink: INK, w: 6, seed: 1740, tex: .7, inner: () => { wash(54, 40, 110, P.night3, .8, 2); wash(-10, 86, 90, P.night2, .7, 4); wash(-40, -30, 60, P.off, .9, 6); } });
  line([[-62, -40], [-70, -8], [-60, 24]], 10, P.off, 1741); line([[-24, -64], [0, -54], [26, -66]], 5, INK, 1742); line([[0, -58], [4, -92], [18, -118]], 9, INK, 1743, { taper: .05 }); shape([[8, -96, 1], [36, -128], [84, -122, 1], [54, -92]], { fill: P.night4, ink: INK, w: 4.5, seed: 1744 }); line([[14, -98], [46, -110], [76, -120]], 3, INK, 1745); }); }
function shot11(t) {
  const z = 1.02 + .016 * t, br = Math.sin(t * 1.7), gold = ss(2.5, 3.9, t), chest = [720, 520], belly = [720, 822];
  cam(W / 2 - 6 * t, H / 2 + 8 * t, z, () => {
    put(layer('s11', W + 160, H + 80, () => { paintBands(0, 0, W + 160, H + 80, P.night1, P.night3, 101, 12, .08); const q = rnd(31); for (let b = 0; b < 4; b++) { const y0 = [60, 180, 20, 300][b], dir = b % 2 ? 1 : -1, x0 = dir > 0 ? 1180 : 2100, pts = [[x0, y0], [x0 + dir * 260, y0 + 60 - 30 * b], [x0 + dir * 560, y0 + 20], [x0 + dir * 900, y0 + 100]]; line(pts, 20, P.night0, 102 + b, { taper: .3 }); const d = curve(pts); for (let i = 0; i < 16; i++) { const p = d[Math.floor(q() * (d.length - 1))], a = q() * TAU, L = 46 + q() * 40; at(p[0], p[1], 1, a, () => shape([[0, 0, 1], [L * .5, -L * .26], [L, 0, 1], [L * .5, L * .26]], { fill: q() < .5 ? P.night0 : '#121b3a', seed: 120 + b * 20 + i, tex: .5 })); } } }), -80, -40);
    // torso, front
    const X = 720; at(X, 0, 1, 0, () => {
      shape([[-400, 1200, 1], [-424, 800], [-428, 520 - br * 3], [-350, 346 - br * 4], [-160, 226 - br * 4], [160, 226 - br * 4], [350, 346 - br * 4], [428, 520 - br * 3], [424, 800], [400, 1200, 1]], { fill: HOOD, ink: INK, w: 11, seed: 1750, tex: .8, rot: 80 });
      line([[-330, 480], [-300, 760], [-340, 1120]], 10, INK, 1751); line([[330, 480], [300, 760], [340, 1120]], 10, INK, 1752); line([[-426, 520], [-402, 420], [-344, 344], [-180, 236]], 8, P.night4, 1753); line([[-250, 1120], [-190, 960], [190, 960], [250, 1120]], 8, INK, 1754);
      at(0, 224 - br * 4, 3.0, 0, () => headFront({ closed: t > 1.1, ly: 1, w: 3.2 })); shape([[-190, 250, 1], [-130, 210], [0, 262], [130, 210], [190, 250, 1], [120, 330], [0, 366], [-120, 330]], { fill: HOODd, ink: INK, w: 9, seed: 1755 }); for (const s of [-1, 1]) { line([[s * 74, 330], [s * 82, 420], [s * 76, 500 + br * 3]], 11, P.off2, 1756 + s, { taper: .05 }); }
    });
    // x-ray hollow
    alpha(ss(.2, 1.2, t), () => { wash(chest[0], chest[1] + 60, 270, P.night0, .8, 1, .4, 1.1); wash(belly[0], belly[1] - 20, 250, P.night0, .8, 3, 1.2); });
    // smoke comes in from the right, over the apple, into the chest
    const inn = v => [lerp(2060, chest[0], v), lerp(190, chest[1], ss(0, 1, v)) + Math.sin(v * 9 - t * 1.6) * 60 * (1 - v)], k0 = ss(0, 1.3, t), out = 1 - ss(2.4, 3.6, t), v0 = ss(2.0, 3.4, t);
    if (out > 0) { ribbon(inn, t * 1.3, { n: 8, w: 62, color: P.char1, color2: P.char4, a: .95, lw: 20, u0: v0 * .98, u1: k0, spread: v => 1.3 - 1.1 * v, m: 36 }); smoke((v, id) => { const p = inn(v); return [p[0], p[1], 130 - 90 * v]; }, t, { n: 26, a: .8 * out, speed: .32, head: k0, colors: [P.char0, P.char2, P.char3] }); }
    // swirl, sinking to the stomach
    const sw = ss(.9, 1.6, t), sink = ss(1.9, 3.3, t), cx = lerp(chest[0], belly[0], sink), cy = lerp(chest[1] + 40, belly[1], sink), R = lerp(190, 40, ss(2.0, 3.8, t)); const col = mix(P.char5, P.gold, gold);
    if (sw > 0) { for (let a = 0; a < 5; a++) { const pts = []; for (let i = 0; i < 24; i++) { const u = i / 23, an = a / 5 * TAU + u * 4.6 + t * 3.4, r = R * (1 - u * .9) * sw * (1 + .1 * Math.sin(a * 3 + t * 2)); pts.push([cx + Math.cos(an) * r, cy + Math.sin(an) * r * .82]); } alpha(1 - .5 * gold, () => line(pts, lerp(15, 6, gold), a % 2 ? col : mix(P.off2, P.goldL, gold), 1760 + a, { taper: .4 })); } for (let i = 0; i < 8; i++) wash(cx + Math.cos(i + t * 2.4) * R * .5, cy + Math.sin(i + t * 2.4) * R * .4, R * .8, i % 2 ? P.char0 : P.char3, .55 * sw * (1 - gold), i, i + t * 2); }
    if (gold > 0) { const p = .92 + .08 * Math.sin(t * TAU); glow(cx, cy, 330 * gold * p, .95 * gold); shape(circ(cx, cy, 34 * gold, 38 * gold, 10), { fill: P.goldL, ink: P.gold2, w: 4, seed: 1770, tex: .2, edge: 0 }); }
    apple(1420, 610, 1.75, t);
  });
  fade(1 - ss(0, .5, t), P.silver); vignette(.5);
}

// 12 ----------------------------------------------- lights out, they return, black
function shot12(t) {
  cam(W / 2, H / 2 + 2 * t, 1.12 - .02 * t, () => {
    street(t, .25, 2.1, { px: 40 + t * 6 }); const inn = ss(.35, 2.3, t);
    for (const [i, x, s] of [[0, 190, 1.55], [1, -40, 1.8], [2, 400, 1.15]].slice().reverse()) at(x - 620 * (1 - inn) - i * 10, 1120, s, .04 * Math.sin(t * 2 + i), () => smokeMan({ id: 40 + i, k: i, fill: '#4a5169', ink: P.char0, rim: P.char5, mouth: clamp(beat(t, 1)) * .9 }));
    for (const [i, x, s] of [[0, 1700, 1.25], [1, 1900, 1.6]]) at(x + 700 * (1 - inn), 1130, s, 0, () => vulture({ id: 5 + i, jaw: .1 + .4 * beat(t + i * .5, 1), ink: P.char4 }), -1);
    smoke((u, id) => [(h2(id, 1) < .5 ? h2(id, 2) * 500 : 1420 + h2(id, 2) * 500) , H * (1.05 - u * .8), 170 + 120 * u], t, { a: .6 * inn, n: 22, speed: .16, colors: [P.char0, P.char2, P.char1] });
    fade(ss(2.7, 4.6, t) * .9);
    const e = 1 - ss(3.0, 4.6, t); at(960, 1040, 1.42, 0, () => { alpha(.25 + .75 * (1 - ss(2.6, 4.2, t)), () => eliasFront({ closed: t > 1.8, rim: 0 })); });
    fade(ss(3.0, 4.7, t) * .92);
    const g = 1 - ss(3.9, 4.85, t), p = .92 + .08 * Math.sin(t * TAU / 1.3); at(960, 1040 - 232 * 1.42, 1, 0, () => { glow(0, 0, lerp(210, 90, ss(2, 4.8, t)) * p, .95 * g); alpha(g, () => shape(circ(0, 0, 15, 17, 9), { fill: P.goldL, ink: P.gold2, w: 3, seed: 1770, tex: .1, edge: 0 })); });
  });
  vignette(.6); fade(ss(4.5, 4.92, t), '#000000');
}

// ---------- edit
const CUT = [0, 5, 9, 14, 20, 25, 30, 35, 40, 45, 50, 55, 60], SHOTS = [shot1, shot2, shot3, shot4, shot5, shot6, shot7, shot8, shot9, shot10, shot11, shot12];
const DISS = { 1: .67, 2: .67, 5: .33, 6: .33, 9: .33, 11: .5 }; // dissolve length into shot i, centred on the cut
let cv;
function render(f) {
  F = f; BOIL = Math.floor(f / 2) % 97; const T0 = f / FPS; if (!cv) { cv = document.getElementById('c').getContext('2d'); initTextures(); } C = cv; C.setTransform(1, 0, 0, 1, 0, 0); C.globalAlpha = 1; C.globalCompositeOperation = 'source-over'; S = 1; GHOST = 0; C.fillStyle = '#04060c'; C.fillRect(0, 0, W, H);
  let i = 0; while (i < 11 && T0 >= CUT[i + 1]) i++; let a = i, b = -1, k = 0;
  for (const j in DISS) { const d = DISS[j], c = CUT[j]; if (T0 > c - d / 2 && T0 < c + d / 2) { a = j - 1; b = +j; k = ss(c - d / 2, c + d / 2, T0); } }
  C.save(); SHOTS[a](Math.max(0, T0 - CUT[a])); C.restore(); if (b >= 0) sheet(() => { C.save(); SHOTS[b](Math.max(0, T0 - CUT[b])); C.restore(); }, k);
  paper(ss(60, 59.2, T0)); if (f < 5) fade(1 - f / 5, '#000000'); if (f >= 719) fade(1, '#000000');
}
