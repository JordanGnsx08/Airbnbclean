// 9:16 cut. Same timing and helpers as shots.js, every frame recomposed for 1080x1920.
if (VERT) {
  // world point (cx,cy) lands on (tx,ty) at zoom z: reuses groups drawn in the 16:9 coordinates
  const fit = (cx, cy, z, tx, ty, fn) => at(tx - cx * z, ty - cy * z, z, 0, fn);
  const sky = (key, a, b, sd, o = {}) => put(layer(key, W + 200, H + (o.h || 100), () => paintBands(0, 0, W + 200, H + (o.h || 100), a, b, sd, o.rows || 20, o.amp || .08, o.tex ?? .55)), -60 - (o.px || 0), o.y ?? -40);

  function skyline(key, w, h, base, sd, lo, hi, cw, tint) { return layer(key, w, h, () => { const q = rnd(sd); let x = -30, i = 0; while (x < w) { const bw = cw * 2.6 + q() * cw * 3, bh = lo + q() * (hi - lo); block(x, h - bh, bw, bh + 20, tint(q()), base + i * 50, { cw, ch: cw * 1.2, w: 4 }); x += bw - 2; i++; } }); }

  // 1
  function v1(t) {
    const z = 1 + .06 * ss(0, 5, t), px = t * 7;
    sky('v1', P.night1, '#4a5f92', 3, { px: px * .15, amp: .02, tex: .12, rows: 26 });
    cam(W / 2 + 14 * ss(0, 5, t), H / 2 - 8 * t, z * breathe(t), () => {
      put(skyline('v1c', 1500, 460, 900, 4, 110, 330, 42, k => mix('#26355f', P.night2, k * .5)), -160 - px * .5, 1530);
      C.save(); C.translate(-430 - px * 1.3, 150 + Math.sin(t * .8) * 2);
      shape([[1332, 440, 1], [2100, 200, 1], [2100, 1900, 1], [1334, 1900, 1]], { fill: P.char1, ink: INK, w: 6, seed: 41, tex: .8 }); shape([[1210, 348, 1], [2100, 20, 1], [2100, 380, 1], [1300, 470, 1]], { fill: P.char1, seed: 20 });
      shape([[1168, 330, 1], [2060, -130, 1], [2140, -40, 1], [1230, 388, 1]], { fill: P.char2, ink: INK, w: 6, seed: 21 }); for (let i = 0; i < 8; i++) { const x = 1215 + i * 84, y = 352 - i * 43.2; line([[x - 28, y - 30], [x + 2, y - 8], [x + 34, y + 22]], 5, INK, 24 + i); }
      shape([[1130, 352], [1150, 330, 1], [2100, 40, 1], [2110, 92, 1], [1176, 402, 1], [1142, 392]], { fill: P.char3, ink: INK, w: 6, seed: 22 }); line([[1156, 344], [1500, 238], [2090, 56]], 5, P.char5, 23);
      const g = ss(.5, 2.5, t), ev = ss(2.9, 4.1, t), dx = 1150, dy = 398, r = 30 * g * (1 - ev), st = 1 + .75 * g + Math.sin(t * 9) * .05 * g;
      if (r > 1) at(dx, dy, 1, 0, () => { shape([[0, -6, 1], [r * .55, r * .75], [r * .92, r * 1.16 * st], [r * .55, r * 1.75 * st], [0, r * 1.92 * st], [-r * .55, r * 1.75 * st], [-r * .92, r * 1.16 * st], [-r * .55, r * .75]], { fill: mix('#7f93bf', P.off, .25), ink: INK, w: 3.8, seed: 46, boil: .8 }); line([[-r * .5, r], [-r * .62, r * 1.5], [-r * .34, r * 1.95]], 5.5 * g, P.off, 47, { boil: .5 }); });
      if (ev > 0) { for (let i = 0; i < 7; i++) { const u = clamp(ev * 1.5 - i * .09); wash(dx + n1(i * 3 + t * .8, 5) * 40 * u + (i - 3) * 9, dy + 30 - u * (130 + 24 * i), 26 + 52 * u, P.off2, .42 * Math.sin(Math.PI * clamp(u)), i, i + t); } alpha(Math.sin(Math.PI * ev), () => { for (let k = 0; k < 3; k++) { const pts = []; for (let i = 0; i < 9; i++) pts.push([dx + (k - 1) * 18 + Math.sin(i * .9 + t * 3 + k) * (5 + i * 2.2), dy + 26 - i * 18 * ev - 40 * ev]); line(pts, 3.8, P.off, 48 + k, { taper: .4 }); } }); }
      C.restore();
      at(400 - px * 1.6, 1640 + Math.sin(t * 1.57) * 3, 5.2, 0, () => bustSide({ head: lerp(-.18, -.50, ss(.2, 1.8, t)), w: 1.9, look: 1.3, rim: '#8fa0c8', rimF: '#6f82b4', wind: 1 }));
    }); vignette(.45);
  }

  // chain-link mesh between x0..x1, y0..y1; k 0..1 weaves it from both sides to the middle
  function chainLink(x0, x1, y0, y1, k, t) {
    if (k <= 0) return; const cx = (x0 + x1) / 2, half = (x1 - x0) / 2, open = half * (1 - k), d = 50, h = y1 - y0, sway = Math.sin(t * 1.7) * 2;
    const post = x => { shape([[x - 9, y1 + 26, 1], [x - 8, y0 - 26, 1], [x, y0 - 36], [x + 8, y0 - 26, 1], [x + 9, y1 + 26, 1]], { fill: P.char5, ink: INK, w: 4.5, seed: 2100 + Math.round(x) }); };
    for (const side of [-1, 1]) {
      const a = side < 0 ? x0 : cx + open, b = side < 0 ? cx - open : x1; if (b - a < 4) continue;
      C.save(); C.beginPath(); C.rect(a, y0 - 4, b - a, h + 8); C.clip();
      for (const dir of [1, -1]) for (let i = -Math.ceil(h / d) - 1; i < (x1 - x0) / d + 1; i++) { // each wire zigzags over its neighbour
        const pts = []; for (let j = 0; j <= 6; j++) { const u = j / 6, y = y0 + u * h; pts.push([x0 + i * d + (dir > 0 ? u * h : (1 - u) * h) + sway * Math.sin(u * 3.1), y]); }
        line(pts.map(p => [p[0] + 2.5, p[1] + 2.5]), 4.6, INK, 2200 + i, { taper: 0, dry: 0, boil: .7 }); line(pts, 3.6, dir > 0 ? P.silver : P.char5, 2300 + i + dir * 60, { taper: 0, dry: 0, boil: .7 });
      }
      C.restore();
      line([[a, y0], [(a + b) / 2, y0 + 2], [b, y0]], 9, INK, 2500 + side, { taper: 0, dry: 0 }); line([[a, y0 - 1], [(a + b) / 2, y0 + 1], [b, y0 - 1]], 5.5, P.silver, 2502 + side, { taper: 0, dry: 0 }); line([[a, y1], [b, y1]], 7, INK, 2504 + side, { taper: 0, dry: 0 }); line([[a, y1 - 1], [b, y1 - 1]], 4, P.char5, 2506 + side, { taper: 0, dry: 0 });
      if (k < 1) for (let i = 0; i < 6; i++) { const y = y0 + (i + .5) * h / 6, e = side < 0 ? b : a; line([[e, y], [e - side * 14, y - 12 + 8 * Math.sin(t * 12 + i)], [e - side * 26, y + 4], [e - side * 20, y + 14]], 3.2, P.silver, 2510 + i, { taper: .3, dry: 0 }); } // loose wire ends
    }
    for (const u of [.03, .27, .73, .97]) { const x = lerp(x0, x1, u); if (Math.abs(x - cx) >= open - 2) post(x); }
  }

  // 2: moving in on the heart, the mesh closes in front of the house
  function v2(t) {
    const br = Math.sin(t * TAU / 4 - 1) * .5 + .5, hb = Math.max(0, Math.pow(Math.sin(t * Math.PI), 8)) + .6 * Math.max(0, Math.pow(Math.sin(t * Math.PI - .55), 8)), push = ss(0, 3.9, t), cx = 540, cy = 1000;
    C.fillStyle = HOOD; C.fillRect(0, 0, W, H);
    cam(W / 2, lerp(H / 2, 1010, push) - br * 5, lerp(1.0, 1.62, push) + .015 * br, () => {
      shape([[-80, -60, 1], [1160, -60, 1], [1160, 2000, 1], [-80, 2000, 1]], { fill: HOOD, seed: 50, tex: .9, rot: 78 });
      shape([[190, -80, 1], [240, 60], [370, 180], [540, 214], [710, 180], [840, 60], [890, -80, 1]], { fill: HOODd, ink: INK, w: 13, seed: 51 }); line([[130, -40], [200, 110], [360, 244], [540, 280], [720, 244], [880, 110], [950, -40]], 7, HOODl, 52);
      for (const [i, pts] of [[[40, 200], [80, 620], [30, 1100], [90, 1900]], [[1040, 220], [1000, 640], [1050, 1120], [990, 1900]], [[300, 1700], [340, 1800], [320, 1960]], [[790, 1700], [750, 1810], [780, 1960]]].entries()) { line(pts, 14, INK, 53 + i, { taper: .35 }); line(pts.map(p => [p[0] + 18, p[1]]), 6, HOODl, 58 + i, { taper: .4 }); }
      const hole = []; for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, r = 1 + (h2(i, 4) - .5) * .11; hole.push([cx + Math.cos(a) * 440 * r, cy + Math.sin(a) * 610 * r, i % 3 == 0 ? 1 : 0]); }
      const rim = hole.map((p, i) => [cx + (p[0] - cx) * (1.055 + .045 * h2(i, 8)), cy + (p[1] - cy) * (1.04 + .035 * h2(i, 9)), p[2]]);
      shape(rim.map(p => [p[0] + 10, p[1] + 14, p[2]]), { fill: '#0c0d13', seed: 62, tex: 0, edge: 0 }); shape(rim, { fill: P.off2, ink: INK, w: 5, seed: 63, boil: .8 });
      C.save(); C.clip(toPath(curve(hole, true), true));
      put(layer('v2in', 1100, 1400, () => {
        paintBands(0, 0, 1100, 1400, P.night0, P.night3, 9, 14, .08); shape([[-20, 850], [280, 820], [560, 806], [840, 820], [1120, 850], [1120, 1420, 1], [-20, 1420, 1]], { fill: '#1b2136', ink: INK, w: 6, seed: 64, tex: .9 });
        for (let k = 0; k < 9; k++) { const y = 880 + k * k * 3.4 + k * 20; for (const s of [-1, 1]) line([[550 + s * (90 + k * 16), y], [550 + s * 330, y + 10], [550 + s * 560, y + 6]], 5, k % 2 ? '#0d1120' : '#2b3352', 66 + k * 2 + s, { taper: .3 }); }
        shape([[522, 850, 1], [578, 850, 1], [620, 990], [740, 1420, 1], [360, 1420, 1], [480, 990]], { fill: '#39405a', ink: INK, w: 4, seed: 90 });
      }), -10, 320);
      const gl = .82 + .18 * hb; glow(cx, 980, 560, .8 * gl); at(cx, 980, 2.35, 0, () => heartHouse({ lit: .92 + .08 * hb, beat: hb, w: 3.2 }));
      C.save(); C.globalCompositeOperation = 'screen'; C.globalAlpha = .28 * gl; C.fillStyle = P.gold; C.fill(toPath(curve([[512, 1176, 1], [568, 1176, 1], [640, 1380], [720, 1640, 1], [360, 1640, 1], [440, 1380]], true), true)); C.restore();
      line([[250, 1330], [258, 1270], [246, 1226], [226, 1210]], 4.5, P.char5, 130); shape([[226, 1212, 1], [212, 1218], [210, 1240, 1], [224, 1230]], { fill: P.char4, ink: INK, w: 2, seed: 131 });
      chainLink(60, 1020, 850, 1290, ss(.55, 2.45, t), t);
      C.restore();
      for (const s of [-1, 1]) { const x = cx + s * 215, sway = Math.sin(t * 1.5 + s) * 5; line([[x - s * 14, 190], [x, 250], [x + sway * .5, 370], [x + sway, 452]], 13, P.off2, 135 + s, { taper: .06 }); line([[x + sway, 448], [x + sway, 486]], 17, P.off, 138 + s, { taper: .05 }); }
    }); vignette(.5, W / 2, H * .52);
  }

  // 3 / 12 street
  const G = 1430, VW = (() => { const r = [], q = rnd(35), B = [[-70, 400, 400], [330, 190, 400], [730, 350, 440]]; B.forEach(([x, y, w], b) => { const nx = Math.floor((w - 40) / 100), mx = (w - nx * 100) / 2, ny = Math.floor((G - 120 - y - 50) / 128); for (let j = 0; j < ny; j++)for (let i = 0; i < nx; i++) r.push({ x: x + mx + i * 100 + 22, y: y + 50 + j * 128, lit: q() < .62, o: q(), b }); }); const L = r.filter(w => w.lit).sort((a, b) => a.o - b.o); L.forEach((w, i) => w.k = i / (L.length - 1)); return { r, B, L }; })();
  function vstreet(t, t0, t1, px) {
    const on1 = w => { if (!w.lit) return 0; const off = lerp(t0, t1, 1 - Math.pow(1 - w.k, .8)); return t < off ? 1 : t < off + .17 ? .35 : 0; }, left = VW.L.reduce((a, w) => a + on1(w), 0) / VW.L.length;
    sky('vst', P.night0, P.night3, 14, { px: px * .1 }); C.save(); C.translate(-px * .4, 0);
    put(layer('vstB', 1400, H, () => { C.translate(100, 0); VW.B.forEach(([x, y, w], b) => { const c = [P.night2, P.char3, '#1d2849'][b]; shape([[x, y, 1], [x + w, y, 1], [x + w, G, 1], [x, G, 1]], { fill: c, ink: INK, w: 6, seed: 140 + b, tex: .8, rot: 85 }); shape([[x - 12, y - 18, 1], [x + w + 12, y - 18, 1], [x + w + 12, y + 9, 1], [x - 12, y + 9, 1]], { fill: mix(c, P.char5, .25), ink: INK, w: 5, seed: 150 + b }); line([[x + w * .7, y - 16], [x + w * .7, y - 110]], 5, INK, 155 + b); line([[x + w * .7 - 28, y - 96], [x + w * .7 + 28, y - 90]], 4, INK, 160 + b); shape(rect(x + w * .3 - 40, G - 126, 80, 126), { fill: P.char0, ink: INK, w: 5, seed: 165 + b }); }); }), -100, 0);
    VW.r.forEach((w, i) => { const l = on1(w); shape(rect(w.x, w.y, 56, 78), { fill: mix('#0c1122', P.off, l * (.72 + .28 * w.o)), ink: INK, w: 3.6, seed: 170 + i, boil: .8, tex: l ? .35 : .3, edge: 0 }); line([[w.x + 28, w.y], [w.x + 28, w.y + 78]], 3, INK, 270 + i, { boil: .5 }); line([[w.x - 5, w.y + 83], [w.x + 62, w.y + 83]], 5, mix(P.char3, P.off2, l * .5), 370 + i, { taper: .05, boil: .5 }); if (l > .5) glow(w.x + 28, w.y + 39, 100, .22, P.off2); }); C.restore();
    put(layer('vstG', W + 300, 540, () => { paintBands(0, 0, W + 300, 540, P.char1, P.night0, 15, 8, .1); line([[0, 34], [600, 30], [1380, 36]], 9, P.char4, 16, { taper: .02 }); for (let i = 0; i < 7; i++) line([[i * 240 + 40, 46], [i * 310 - 220, 540]], 3.5, INK, 17 + i); }), -80 - px, G - 10);
    VW.L.forEach((w, i) => { if (w.y > 900 && on1(w) > .5) alpha(.2, () => { for (let k = 0; k < 5; k++) { const y = G + 60 + k * 32, hw = 30 - k * 3; line([[w.x + 28 - px * .4 - hw, y], [w.x + 28 - px * .4 + hw, y + 2]], 10 - k, P.off2, 500 + i * 6 + k, { taper: .4 }); } }); });
    const lp = left > .32; C.save(); C.translate(-px * 1.1, 0); line([[960, 1720], [964, 1100], [960, 760]], 15, P.char0, 540, { taper: .02 }); line([[960, 766], [930, 716], [862, 712]], 11, P.char0, 541, { taper: .05 }); shape([[824, 706, 1], [886, 697, 1], [892, 725, 1], [828, 736, 1]], { fill: lp ? P.off : P.char2, ink: INK, w: 4, seed: 542 }); if (lp) { glow(860, 728, 300, .5, P.off2); C.save(); C.globalCompositeOperation = 'screen'; C.globalAlpha = .07; C.fillStyle = P.off; C.fill(toPath([[828, 736], [890, 728], [1120, 1730], [560, 1730]], true)); C.restore(); } C.restore();
    fade((1 - left) * .80); return left;
  }
  function v3(t) {
    cam(W / 2, H / 2 + 4 * t, (1.02 + .012 * t) * breathe(t), () => { const k = 1 - vstreet(t, .35, 3.7, t * 9); at(500 - t * 12, 1720, 1.95, 0, () => { if (k < .9) eliasBack({ rim: mix('#7c86a6', P.char3, k), head: -.03 }); alpha(ss(.55, 1, k), () => eliasBack({ sil: '#05070e', ink: mix(P.char4, P.off, ss(.8, 1, k)), w: 3.6, head: -.03 })); }); });
    fade(ss(3.6, 4.4, t) * .12); vignette(.45);
  }

  // 4
  function vterrace(px) {
    put(layer('vtr', W + 500, H, () => { paintBands(0, 0, W + 500, H, P.night0, '#26386a', 21, 20, .08); const q = rnd(8); let x = -30, i = 0; while (x < W + 500) { const w = 130 + q() * 190, h = 260 + q() * 460; block(x, 1240 - h, w, h + 60, mix(P.night1, P.char2, q()), 2000 + i * 50, { lit: 1, cw: 48, ch: 60, w: 4 }); x += w + q() * 14; i++; } shape(rect(-40, 1240, W + 600, 800), { fill: P.char1, ink: INK, w: 7, seed: 22, tex: .8 }); }), -60 - px * .4, 0);
    C.save(); C.translate(-px * .7, 0); for (let i = 0; i < 18; i++) line([[i * 92 - 40, 1096], [i * 92 - 40, 1330]], 7, P.char0, 560 + i, { taper: .02 }); line([[-60, 1096], [700, 1092], [1700, 1098]], 17, P.char0, 590, { taper: .01 }); line([[-60, 1086], [700, 1082], [1700, 1088]], 4, P.char4, 591, { taper: .01 });
    for (const [y0, a, sd] of [[250, 90, 0], [430, 70, 40]]) { const f = x => y0 + a * Math.sin(x / 1080 * Math.PI * 1.7 + .4 + sd) ** 2, pts = []; for (let x = -60; x < 1700; x += 90) pts.push([x, f(x)]); line(pts, 4, P.char0, 592 + sd, { taper: .01 }); for (let x = 20 + sd; x < 1660; x += 150) { shape(circ(x, f(x) + 18, 11, 14, 8), { fill: P.off, ink: INK, w: 3, seed: 593 + x + sd, tex: .1 }); glow(x, f(x) + 18, 95, .3, P.off2); } } C.restore();
  }
  function vtable(y) { shape([[-40, y, 1], [1120, y - 10, 1], [1180, 2000, 1], [-100, 2000, 1]], { fill: P.char2, ink: INK, w: 7, seed: 25, tex: .8 }); for (const [i, x] of [150, 420, 700, 950].entries()) { const yy = y + 20 + (i % 2) * 34; shape([[x - 32, yy - 60, 1], [x + 32, yy - 60, 1], [x + 24, yy + 50, 1], [x - 24, yy + 50, 1]], { fill: i % 2 ? P.night4 : P.char4, ink: INK, w: 5, seed: 26 + i }); line([[x - 19, yy - 46], [x - 15, yy + 26]], 5, P.off2, 32 + i); } }
  function v4(t) {
    const b = beat(t), m = i => clamp(beat(t + (i % 2) * .04) * 1.25) * (.7 + .3 * h2(i, Math.floor(t * 2))), z = 1 + .022 * b, R = P.off2, sw = Math.sin(t * TAU);
    const smk = (a, n = 26) => smoke((u, id) => [W * h2(id, 1) + u * 120, H * (1.0 - u * .95), 140 + 190 * u], t, { a, n, speed: .2, colors: [P.char4, P.char3, P.night4] });
    if (t < 1.5) cam(W / 2 + t * 14, H / 2, z, () => { vterrace(t * 30); [[170, 1.25, 0], [540, 1.35, 1], [900, 1.25, 3]].forEach(([x, s, k], i) => at(x, 1400, s, sw * .02, () => smokeMan({ id: i, k, fill: MAN[i], mouth: m(i), bounce: -b * (i % 2 ? 1.4 : .8), rim: R, tilt: Math.sin(t * TAU + i * 2) * .07, arm: i == 1 ? [[-96, -130], [-180, -190], [-190, -310 - b * 30]] : i == 0 ? [[96, -130], [170, -110], [226, -150]] : null }))); vtable(1440); smk(.5); at(800 - t * 30, 2500, 2.9, 0, () => eliasBack({ rim: P.char5, head: .06 })); });
    else if (t < 2.5) { const u = t - 1.5, down = u < .5 ? easeIn(u / .5) : 1, k = u >= .5 ? beat(t) : 0; cam(W / 2, H / 2, 1 + .05 * k, () => {
      vterrace(180); fit(942, 800, .92, 540, 1190, () => { at(575, 1080, 2.1, .03 + .05 * k, () => smokeMan({ id: 5, k: 2, fill: MAN[1], mouth: m(0), rim: R, mx: 12 })); at(1310, 1080, 2.1, -.05, () => smokeMan({ id: 6, k: 1, fill: MAN[0], mouth: m(1), rim: R, mx: -12, arm: [[-92, -130], [lerp(-160, -190, down), lerp(-250, -130, down)], [lerp(-150, -236, down), lerp(-330, -170, down)]] })); if (k > 0) for (let i = 0; i < 9; i++) { const a = -2.9 + i * .33; line([[814 + Math.cos(a) * 90, 710 + Math.sin(a) * 70], [814 + Math.cos(a) * (120 + 90 * (1 - k)), 710 + Math.sin(a) * (100 + 90 * (1 - k))]], 13 * k, R, 600 + i); } }); vtable(1520); smk(.45); }); }
    else if (t < 3.5) cam(W / 2, H / 2, z * 1.02, () => { vterrace(260); for (const [i, x, y, k, s] of [[0, 310, 1530, 0, 3.1], [2, 800, 1690, 3, 3.0], [1, 330, 2280, 1, 3.6]]) at(x, y, s, Math.sin(t * TAU + i * 2) * .035, () => smokeMan({ id: 8 + i, k, fill: MAN[i], mouth: m(i), bounce: -b, rim: R })); smk(.45, 20); });
    else if (t < 4) { const u = (t - 3.5) / .5, L = lerp(420, 0, easeOut(u * 2.2)); cam(W / 2, H / 2, 1 + .06 * (1 - u), () => { vterrace(90); fit(970, 590, .98, 540, 960, () => {
      C.save(); C.translate(-L, 0); limb([[200, 1240], [500, 880], [780, 620]], [170, 140, 96], { fill: MAN[0], ink: INK, w: 10, seed: 610 }); shape([[720, 520], [860, 440], [1010, 450], [1050, 540], [1010, 660], [880, 720], [760, 700]], { fill: P.char4, ink: INK, w: 9, seed: 611 }); C.restore(); C.save(); C.translate(L, 0); limb([[1740, 1240], [1450, 890], [1160, 640]], [170, 140, 96], { fill: MAN[1], ink: INK, w: 10, seed: 612 }); shape([[1200, 700], [1060, 720], [930, 640], [900, 540], [960, 450], [1090, 440], [1210, 520]], { fill: MAN[1], ink: INK, w: 9, seed: 613 }); for (let i = 0; i < 4; i++) shape([[930 + i * 12, 480 + i * 48], [850 + i * 10, 470 + i * 50], [826 + i * 12, 500 + i * 48], [860 + i * 12, 524 + i * 46], [950 + i * 10, 524 + i * 46]], { fill: MAN[1], ink: INK, w: 7, seed: 614 + i }); C.restore();
      if (L < 90) for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + .2; line([[970 + Math.cos(a) * 270, 580 + Math.sin(a) * 270], [970 + Math.cos(a) * (330 + 150 * u), 580 + Math.sin(a) * (340 + 170 * u)]], 16 * (1.1 - u), R, 620 + i); } }); smk(.4, 16); }); }
    else if (t < 4.5) cam(W / 2, H / 2, 1 + .05 * b, () => { vterrace(300); at(540, 2640, 7.6, 0, () => smokeMan({ id: 12, k: 0, fill: MAN[0], mouth: m(0), rim: R })); smk(.45, 14); });
    else cam(W / 2, H / 2 - (t - 4.5) * 14, z * (1.03 + .05 * (t - 4.5)), () => { vterrace(330); [[300, 1230, 1.35, 3, 0], [780, 1230, 1.35, 2, 1], [150, 1560, 1.7, 0, 2], [545, 1580, 1.8, 1, 3], [940, 1560, 1.7, 3, 4]].forEach(([x, y, s, k, i]) => at(x + sw * 14, y, s, sw * .03, () => smokeMan({ id: 14 + i, k, fill: MAN[i], mouth: m(i), bounce: -b * 1.3, rim: R, tilt: sw * .06, arm: i == 2 || i == 3 ? [[92, -128], [160, -158], [232, -132]] : null }))); vtable(1640); smk(.55, 30); curtain(ss(5.2, 6.05, t), t, undefined, 3); });
    vignette(.42);
  }

  // 5
  function v5(t) {
    const b = beat(t);
    if (t < 1.5) { const k = ss(.15, 1.3, t); cam(W / 2, H / 2 - 30 * k, 1 + .03 * k + .015 * b, () => {
      put(layer('v5w', W + 200, H + 200, () => { paintBands(0, 0, W + 200, H + 200, P.night3, P.night4, 31, 20, .1); const q = rnd(5); for (let i = 0; i < 34; i++) { const x = q() * W, y = q() * 1600; line([[x, y], [x + 60 + q() * 50, y + 2]], 4, P.night2, 660 + i); line([[x, y], [x, y + 28]], 3.4, P.night2, 700 + i); } }), -100, -120);
      [[480, 1.32, 1], [190, .9, 1], [890, .9, -1]].forEach(([x, q, sx], i) => shadowBird(clamp(k * 1.3 - i * .12), x - sx * 40 * k, 1450, lerp(1.0, 1.42, k) * q, sx, mix(P.night1, i ? P.char0 : '#141a30', k), i)); shape(rect(-120, 1430, W + 260, 700), { fill: P.char1, ink: INK, w: 7, seed: 32, tex: .8 });
      [[190, 1.2, 0], [540, 1.32, 1], [890, 1.2, 2]].forEach(([x, s, kk], i) => at(x, 1890, s, 0, () => smokeMan({ id: 20 + i, k: kk, fill: MAN[i], mouth: clamp(b * 1.2), bounce: -b, rim: P.off2 }))); smoke((u, id) => [W * h2(id, 1), 1800 - 160 * u, 170], t, { a: .8, n: 16, speed: .15, colors: [P.char2, P.char3, P.char1] }); curtain(1 - ss(0, .75, t), t + 6, undefined, 3); }); }
    else if (t < 2) cam(W / 2, H / 2, 1 + .06 * b, () => { sky('v5b', P.night2, P.night4, 35, { amp: .1 }); at(20, 2560, 3.4, -.03, () => vulture({ id: 1, jaw: .35 + b * .8 })); }, -.02);
    else if (t < 3) { const u = t - 2, c = u * 60; cam(W / 2, H / 2, 1.02 + .02 * b, () => { sky('v5c', P.night1, P.night3, 36); glow(540, 830, 360, .55); [[440, 880, .85], [540, 780, 1.15], [642, 886, .85]].forEach(([x, y, s], i) => at(x, y + Math.sin(t * 4 + i) * 9, s, Math.sin(t * 3 + i) * .06, () => angel({ t, id: i, sing: .5 + .5 * Math.sin(t * 9 + i * 2) }))); for (let i = 0; i < 3; i++) alpha(.5 - i * .14, () => line(circ(540, 780, 150 + i * 46 + u * 26, 130 + i * 42 + u * 22, 14, -2.6).slice(0, 6), 4, P.goldL, 700 + i));
      at(-210 + c, 2010, 2.05, .05, () => vulture({ id: 2, jaw: .2 + b * .9 })); at(1290 - c, 2010, 2.05, -.05, () => vulture({ id: 3, jaw: .2 + beat(t + .06) * .9 }), -1); }); }
    else if (t < 3.5) { const u = (t - 3) * 2; cam(W / 2, H / 2, 1.02 + .05 * b, () => { sky('v5c', P.night1, P.night3, 36); const g = 1 - ss(.3, .95, u), k = easeOut(u * 1.9); glow(540, 860, 330, .6 * g); alpha(g, () => at(540, 860, 1.6 - .4 * u, Math.sin(t * 20) * .08, () => angel({ t: t * 1.5, id: 1, sing: 1 }))); for (const s of [-1, 1]) for (let i = 0; i < 11; i++) { const y = -60 + i * 196, L = lerp(930, 560 - Math.abs(i - 4.5) * 22 - 320 * ss(.35, 1, u), k), x0 = 540 + s * 760, x1 = 540 + s * (L - 330); shape([[x0, y - 90, 1], [lerp(x0, x1, .6), y - 74], [x1, y + 44, 1], [lerp(x0, x1, .55), y + 92], [x0, y + 120, 1]], { fill: i % 2 ? P.char0 : P.char1, ink: P.char3, w: 6, seed: 710 + i + s * 12 }); line([[x0, y + 10], [x1 + s * 60, y + 40]], 6, P.char3, 740 + i + s * 12); } }); }
    else { const u = t - 3.5; cam(W / 2, H / 2 + u * 14, 1.03, () => { sky('v5e', P.night0, P.night2, 38); shape([[-60, 1580], [300, 1560], [700, 1576], [1140, 1556], [1140, 2100, 1], [-60, 2100, 1]], { fill: P.char0, ink: INK, w: 8, seed: 39, tex: .8 }); line([[-60, 1580], [300, 1560], [700, 1576], [1140, 1556]], 5, P.char3, 40);
      [[180, 150, 0], [380, -20, .2], [560, 260, .1], [740, 60, .3], [900, 10, .05], [500, -260, .35], [680, -330, .15], [300, 420, .12]].forEach(([x, y, d], i) => { const v = clamp((u + .35 - d) / 1.7), yy = y + 1250 * v, a = ss(1480, 960, yy), xx = x + Math.sin(v * 8 + i) * 80; glow(xx, yy, 140, .42 * a); alpha(a, () => at(xx, yy, 1.65, Math.sin(v * 8 + i + 1.4) * .9, () => feather({ id: i, c: mix(P.char5, P.gold, a) }))); }); }); fade(ss(4.6, 5, t) * .6); }
    vignette(.45);
  }

  // 6
  function v6(t) {
    const hb = Math.pow(Math.max(0, Math.sin(t * Math.PI)), 8); sky('v6', '#05070f', P.night1, 41);
    if (t < 2.25) { const op = ss(.25, .8, t) * (1 - Math.exp(-Math.pow((t - 1.55) / .09, 2))); cam(W / 2, H / 2, 1.02, () => eye(540, 640, 1.06, Math.max(op, .02), lerp(-140, 160, ss(.2, 2.2, t)), 55 * ss(.6, 1.4, t), ss(.05, .5, t) * .92));
      C.save(); C.translate(-t * 60, 0); shape([[-100, 1450], [400, 1428], [900, 1450], [1500, 1430], [1500, 2100, 1], [-100, 2100, 1]], { fill: P.char1, ink: INK, w: 8, seed: 42, tex: .9 }); for (let i = 0; i < 16; i++) line([[i * 110 - 60, 1520 + (i % 5) * 80], [i * 110 + 60, 1516 + (i % 5) * 80]], 6, P.char3, 43 + i); C.restore();
      const x = lerp(400, 720, t / 2.25); glow(x - 230, 1130, 560, .85 + .12 * hb); wash(x, 1552, 260, P.char0, .9, 3, 0, .2); at(x, 1556, 1.72, 0, () => eliasSide({ ph: t * 5.4, lean: .26, head: .18, pack: pack(1, hb) })); }
    else { const u = t - 2.25, lay = ss(.1, 1.15, u), fl = ss(1.35, 1.6, u); cam(W / 2, H / 2 + 5 * u, 1 + .02 * u, () => {
      eye(540, 560, .98, .62, 20, 70, .55); fit(905, 860, .77, 540, 1310, () => {
        shape([[-100, 850], [600, 836], [1300, 850], [2100, 836], [2100, 2000, 1], [-100, 2000, 1]], { fill: P.char1, ink: INK, w: 8, seed: 42, tex: .9 }); for (let i = 0; i < 14; i++) line([[i * 150 - 20, 900 + (i % 5) * 90], [i * 150 + 120, 896 + (i % 5) * 90]], 7, P.char3, 43 + i);
        glow(420, 520, 560, .85 + .12 * hb); if (fl) glow(1470, 690, 330, .5 * fl * (.9 + .1 * n1(t * 7, 3)), P.off); controller(1090, 895, 1.28);
        C.save(); C.translate(-75, 0); shape([[1512, 790, 1], [1524, 778], [1566, 776], [1578, 790, 1], [1582, 940, 1], [1508, 940, 1]], { fill: P.off2, ink: INK, w: 5.5, seed: 830 }); line([[1520, 790], [1522, 834], [1516, 858]], 7, P.off, 831); shape(circ(1545, 942, 66, 14, 12), { fill: P.char3, ink: INK, w: 5, seed: 832 }); line([[1545, 782], [1547, 762]], 5, INK, 833);
        if (fl) { const w = n1(t * 5, 9) * 6; shape([[1546, 766, 1], [1528, 742], [1534, 712], [1546 + w, 676 + 14 * (1 - fl), 1], [1560, 714], [1564, 744]], { fill: P.off, ink: P.char5, w: 3.5, seed: 834, tex: .15, edge: 0 }); shape([[1546, 762, 1], [1538, 744], [1546 + w * .4, 718, 1], [1555, 744]], { fill: P.silver, seed: 835, tex: 0, edge: 0 }); } C.restore();
        const pose = l => ({ lean: .26 + .20 * l, arm: [lerp(1.25, .98, l), lerp(.30, .16, l)] }), back = ss(1.25, 2.0, u), p1 = pose(lay), p2 = pose(lay - .55 * back), h = kneelHand(560, 985, 2, p1.lean, p1.arm), rr = lerp(.15, 1.22, lay), gx = -4, gy = 150, k = 1.15, drop = ss(1.15, 1.45, u);
        flower(lerp(h[0] - k * (gx * Math.cos(rr) - gy * Math.sin(rr)), 1168, drop), lerp(h[1] - k * (gx * Math.sin(rr) + gy * Math.cos(rr)), 812, drop), k, lerp(rr, 1.42, drop));
        at(560, 985, 2.0, 0, () => eliasSide({ walk: 0, kneel: 1, lean: p2.lean, head: .30, closed: u > 1.7, arm: [p2.arm[0] - .35 * back, p2.arm[1] + .2 * back], pack: pack(1, hb) }));
      }); }); }
    vignette(.5);
  }

  // 7
  function v7(t) {
    const stop = ss(3.1, 3.9, t), w = 1 - stop, ph = 5.0 * (t < 3.1 ? t : 3.1 + (1 - Math.exp(-(t - 3.1) * 2.2)) / 2.2), cx = ph / 5 * 150, fxp = 700;
    sky('v7', P.night1, '#3a4c7d', 51, { px: cx * .05 });
    fit(905, 700, 1.24, 540, 1060, () => {
      C.save(); C.translate(-cx * .35, 0); shape([[-200, 742], [900, 730], [2500, 744], [2500, 900, 1], [-200, 900, 1]], { fill: P.night2, ink: INK, w: 5, seed: 52 });
      const lx = i => 60 + i * 158, sway = i => Math.sin(t * 1.4 + i * 1.1) * 5, ly = x => 572 + Math.sin(x * .0199 + 1) * 13 + Math.sin(x * .007 + t * 1.6) * 9;
      for (let i = 1; i < 12; i++) { const c = mix('#121a35', P.char1, h2(i + 5, 2)); at(lx(i) + sway(i), 752, 1.06 * (1 + .16 * (h2(i + 5, 6) - .5)), 0, () => { shape([[-44, 10, 1], [-46, -120], [-52, -210], [-30, -252], [-16, -262], [16, -262], [30, -252], [52, -210], [46, -120], [44, 10, 1]], { fill: c, ink: INK, w: 4, seed: 840 + i }); shape([[-26, -262], [-31, -300], [-22, -334], [0, -344], [22, -334], [31, -300], [26, -262], [0, -252]], { fill: c, ink: INK, w: 4, seed: 860 + i }); }); }
      const top = [], bot = []; for (let x = 100; x < 2000; x += 60) { top.push([x, ly(x)]); bot.push([x, ly(x) + 92]); } shape(top.concat(bot.slice().reverse()), { fill: P.off2, ink: INK, w: 4.5, seed: 880, boil: 1 }); for (let k = 0; k < 34; k++) { const x = 130 + k * 54; for (let r = 0; r < 4; r++) if (h2(k, r) > .12) line([[x, ly(x) + 20 + r * 17], [x + 20 + 16 * h2(k, r, 2), ly(x) + 20 + r * 17]], 4, P.char3, 890 + k * 4 + r, { boil: .5 }); }
      for (let i = 1; i < 12; i++) for (const s of [-1, 1]) shape(circ(lx(i) + sway(i) + s * 34, 578 + Math.sin(lx(i) * .0199 + 1) * 13, 12, 15, 8), { fill: '#121a35', ink: INK, w: 3.4, seed: 1100 + i * 2 + s }); C.restore();
      for (let i = 1; i < 6; i++) wash(i * 330 + n1(t * .3 + i, 7) * 60 - cx * .3, 780, 260, P.night3, .5, i, i, .4);
      put(layer('v7g', 2500, 700, () => { paintBands(0, 0, 2500, 700, P.char2, P.char0, 53, 10, .1); line([[0, 10], [1200, 6], [2500, 12]], 8, P.char4, 54, { taper: .01 }); for (let i = 0; i < 26; i++) line([[i * 100, 60 + (i % 6) * 70], [i * 100 + 110, 56 + (i % 6) * 70]], 6, P.char3, 55 + i); }), 320 - cx, 820);
      const g = ss(1.0, 3.2, t), gone = ss(3.0, 4.6, t); wash(1110, 1010, 210, P.char0, .85, 2, 0, .2); wash(fxp, 1000, 200, P.char0, .8 * (1 - g), 4, 0, .2);
      const h0 = [HOOD, HOODd, HOODl]; [HOOD, HOODd, HOODl] = [P.char5, P.char4, P.off2]; GHOST = g * .97;
      sheet(() => at(fxp - gone * 26, 1000, 1.5, 0, () => eliasSide({ ph: ph + .7, walk: Math.max(w, .001), bare: 1, lean: .04 })), (1 - gone) * (1 - .25 * g), () => { if (gone > 0) { C.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 40; i++) { const k = h2(i, 1); wash(fxp - 160 + 320 * h2(i, 2), 330 + 690 * h2(i, 3), 170 * ss(k * .7, k * .7 + .3, gone), '#ffffff', 1, i, i); } } });
      GHOST = 0;[HOOD, HOODd, HOODl] = h0;
      if (g > .3) for (let i = 0; i < 26; i++) { const v = (t - 1.5 - 2.4 * h2(i, 11)) / 1.7; if (v < 0 || v > 1) continue; alpha((1 - v) * .8, () => at(fxp - 90 + 180 * h2(i, 12) - v * 200 - 40 * Math.sin(v * 5 + i), 420 + 520 * h2(i, 13) - v * 260, .7 + h2(i, 14), v * 5 + i, () => shape([[-14, -8, 1], [10, -12, 1], [15, 7, 1], [-9, 11, 1]], { fill: P.off2, ink: P.char4, w: 1.6, seed: 1200 + i }))); }
      at(1110, 1010, 1.55, 0, () => eliasSide({ ph, walk: Math.max(w, .001), lean: .07 + .05 * stop, flip: t > 3.45, head: t > 3.45 ? .06 : .08 + .1 * ss(1.8, 3, t), rim: P.night4 }));
    }); vignette(.42 + .3 * stop, 640, 1080); fade(ss(4.5, 5, t) * .8);
  }

  // 8: turntable in front, Elias behind it, the music climbs
  function v8(t) {
    const on = t < .12 ? 0 : t < .2 ? .7 : t < .3 ? .35 : ss(.3, .7, t) * .2 + .8, g = on * (.9 + .1 * Math.sin(t * TAU));
    cam(W / 2 + 5 * t, H / 2 + 4 * t, 1 + .02 * t, () => {
      put(layer('v8', W + 160, H + 80, () => { paintBands(0, 0, W + 160, H + 80, '#0a0d18', '#161a29', 61, 20, .07); shape([[-20, 1560, 1], [1300, 1560, 1], [1300, 2100, 1], [-20, 2100, 1]], { fill: P.char1, ink: INK, w: 8, seed: 62, tex: .9 }); line([[1090, 0], [1086, 1560]], 7, INK, 71); shape(rect(200, 260, 280, 360), { fill: P.night1, ink: INK, w: 9, seed: 73 }); line([[340, 260], [340, 620]], 8, INK, 74); line([[200, 440], [480, 440]], 8, INK, 75); shape(rect(180, 620, 320, 24), { fill: P.char3, ink: INK, w: 6, seed: 76 }); }), -80, -40);
      glow(620, 1330, 900, .5 * g); glow(760, 860, 520, .5 * g);
      const rx = 540 - 40 * 1.32 + 12, ry = 1500 - 50 * 1.32;
      at(380, 960, 2.7, 0, () => bustSide({ head: -.04 + Math.sin(t * TAU / 2) * .03, closed: 1, w: 2.8, rimF: on > .5 ? P.gold : 0, arm: [[-34, 46], [0, 150], [116, 112]], mid: () => { glow(30, 84, 60, .8 * g); at(30, 84, .16, 0, () => heartHouse({ lit: on, w: 7, beat: beat(t, 1) })); } }));
      line([[738, 1500], [736, 1200], [730, 960]], 14, P.char0, 124, { taper: .02 }); hand(380 + 122 * 2.7, 960 + 109 * 2.7, 1.1, 2.4); line([[732, 968], [726, 924], [712, 892]], 11, P.char3, 125, { taper: .02 });
      at(694, 858, 1.35, -.9, () => { shape([[-18, 28, 1], [18, 28, 1], [12, 82, 1], [-12, 82, 1]], { fill: P.char2, ink: INK, w: 4.5, seed: 126 }); shape(circ(0, 0, 31, 34, 12), { fill: mix('#5b4a24', P.gold, on), ink: INK, w: 5, seed: 127, tex: .3 }); for (let i = -2; i <= 2; i++) { line([[i * 11 - 3, -28 + Math.abs(i) * 7], [i * 11 + 3, 28 - Math.abs(i) * 6]], 2.4, '#5a3c0c', 128 + i); line([[-28 + Math.abs(i) * 6, i * 11], [28 - Math.abs(i) * 6, i * 11]], 2.4, '#5a3c0c', 134 + i); } shape(rect(-30, 26, 60, 9), { fill: P.goldL, ink: INK, w: 3, seed: 140 }); }); glow(694, 858, 210, .45 * g);
      fit(1480, 740, 1.32, 540, 1500, () => { // table + turntable
        shape([[1020, 800, 1], [1940, 800, 1], [1990, 856, 1], [980, 856, 1]], { fill: mix(P.char3, '#7a5a22', .35 * on), ink: INK, w: 7, seed: 100 }); shape([[1010, 856, 1], [1960, 856, 1], [1960, 1200, 1], [1010, 1200, 1]], { fill: P.char1, ink: INK, w: 6, seed: 101, tex: .8 });
        shape([[1190, 740, 1], [1770, 740, 1], [1790, 806, 1], [1170, 806, 1]], { fill: P.char2, ink: INK, w: 7, seed: 104 }); shape([[1230, 620, 1], [1730, 620, 1], [1770, 742, 1], [1190, 742, 1]], { fill: P.char3, ink: INK, w: 7, seed: 105 });
        const X = 1440, Y = 682; shape(circ(X, Y + 5, 196, 52, 20), { fill: '#08090d', ink: INK, w: 5, seed: 106, boil: .7 }); for (let i = 0; i < 5; i++) { const q = circ(X, Y, 180 - i * 25, 47 - i * 6.5, 24); line(q.concat([q[0]]), 2.4, '#2a2620', 107 + i, { taper: 0, boil: .5 }); }
        for (const s of [0, Math.PI]) for (let r = 0; r < 4; r++) { const a = s + t * 3.5, rr = 176 - r * 28, pts = []; for (let k = 0; k <= 6; k++) pts.push([X + Math.cos(a + k * .1) * rr, Y + Math.sin(a + k * .1) * rr * .26]); alpha(on, () => line(pts, 7 - r, r % 2 ? P.gold : P.goldL, 113 + r, { taper: .45 })); }
        shape(circ(X, Y, 58, 16, 14), { fill: mix('#3a3020', P.gold, on), ink: INK, w: 3.4, seed: 118, tex: .3 }); shape(circ(X + Math.cos(t * 3.5) * 32, Y + Math.sin(t * 3.5) * 8.5, 7, 3, 7), { fill: '#6b4710', seed: 120, tex: 0, edge: 0 }); shape(circ(1690, 652, 22, 13, 10), { fill: P.char5, ink: INK, w: 4, seed: 121 }); line([[1690, 644], [1660, 632 + Math.sin(t * 5) * 1.5], [1560, 668 + Math.sin(t * 5) * 1.5]], 8, P.char5, 122, { taper: .05 }); shape(rect(1540, 662, 30, 13), { fill: P.off2, ink: INK, w: 3, seed: 123 });
      });
      const rise = u => [rx + 60 + 330 * Math.sin(Math.PI * Math.min(u * 1.15, 1)) - 420 * ss(.45, 1, u) + Math.sin(u * 9 - t * 2) * 26, ry - 10 - u * 1190];
      ribbon(rise, t, { n: 10, w: 66, color: P.gold, color2: P.goldL, a: .95 * on, lw: 12, m: 40, u1: ss(.4, 2.6, t), spread: u => .2 + u * 1.5 }); for (let i = 0; i < 20; i++) { const v = (h2(i, 3) + t * .16) % 1, p = rise(v); alpha(Math.sin(v * Math.PI) * on, () => at(p[0] + (h2(i, 5) - .5) * 260 * v + Math.sin(v * 9 + i) * 30, p[1], .7 + .8 * h2(i, 6), i, () => shape(circ(0, 0, 7, 5, 6), { fill: P.goldL, seed: 1300 + i, tex: 0, edge: 0 }))); }
    }); vignette(.6, 580, 1060);
  }

  // 9
  function v9(t) {
    if (t < 2.25) { const h = 1, imp = t - h, sh = imp > 0 ? Math.exp(-imp * 6) * 26 : 0; cam(W / 2 + n1(F * 3, 1) * sh, H / 2 + n1(F * 3, 2) * sh, 1.03 + .05 * ss(0, h, t), () => {
      sky('v9', P.night2, P.night4, 81, { amp: .1 }); shape(rect(-60, 1580, W + 200, 500), { fill: P.char1, ink: INK, w: 8, seed: 82, tex: .9 }); if (imp >= 0 && imp < .09) { C.fillStyle = P.off; C.fillRect(-100, -100, W + 200, H + 200); }
      if (imp < .2) { const m = .55 + .45 * Math.abs(Math.sin(t * 15)); at(490, 1830 + (imp > 0 ? 30 : 0), 2.7, imp > 0 ? .1 : Math.sin(t * 17) * .025, () => smokeMan({ id: 30, k: 1, fill: '#5a617a', mouth: m * 1.25, bounce: -m * .6, rim: P.off2, arm: [[84, -130], [150, -190], [160, -330 - m * 20]] })); if (imp < 0) for (let i = 0; i < 11; i++) { const a = -2.95 + i * .27 + (i > 5 ? .2 : -.05), r0 = 330 + 30 * m, r1 = r0 + 120 + 190 * m * h2(i, Math.floor(t * 6)), px = 490 + Math.cos(a) * r0, py = 1160 + Math.sin(a) * r0 * 1.25, qx = 490 + Math.cos(a) * r1, qy = 1160 + Math.sin(a) * r1 * 1.4; line([[px, py, 1], [lerp(px, qx, .4) + 16, lerp(py, qy, .4) - 12, 1], [lerp(px, qx, .55) - 16, lerp(py, qy, .55) + 12, 1], [qx, qy, 1]], 13, P.off2, 1640 + i); } }
      if (imp >= 0) { const s = backOut(imp / .22), a = 1 - ss(.75, 1.3, imp) * .55; splat(520, 1000, 350 * s, P.char0, a, 0, 1.3); splat(800, 620, 170 * s, P.char0, a, 1, 2); splat(230, 1430, 150 * s, P.char0, a, 2, 1); if (imp > .1) for (let i = 0; i < 7; i++) { const x = 300 + i * 75 + 20 * h2(i, 8), L = (120 + 330 * h2(i, 9)) * ss(.1, 1.2, imp); alpha(a, () => brush(curve([[x, 1160], [x + 4, 1160 + L * .5], [x, 1160 + L]]), 16, P.char0, 1660 + i, { taper: .1 })); } }
      if (imp >= .08) { const k = ss(.08, .55, imp); if (imp < .75) crumple(530, lerp(1140, 1380, k), lerp(380, 145, k), k * 1.2); if (imp > .3) { confetti(imp - .3, 5, 85, 530, 1300, { v: .95 }); confetti(imp - .3, 9, 30, 530, 1280, { v: 1.3 }); } }
    }); vignette(.42); }
    else { const u = t - 2.25, tilt = ss(1.75, 2.75, u); sky('v9b', P.night0, P.night3, 85, { h: 900, y: -860 + 820 * tilt, rows: 28 });
      cam(W / 2, H / 2 - 1250 * tilt, 1.02 + .01 * u, () => {
        put(skyline('v9f', 1500, 700, 2600, 44, 260, 560, 52, k => mix(P.night2, P.char2, k)), -60 - u * 10, 1260); confetti(u + 1.2, 12, 40, 600, 560, { v: 1.1 });
        const lit = ss(.55, .75, u), sp = u > .3 && u < .75, bx = 400, by = 1370, s = 4.4, hr = .10 - .2 * ss(.8, 1.6, u); at(bx, by, s, 0, () => bustSide({ head: hr, w: 2.2, closed: u > .9 && u < 1.7, rim: P.night4, rimF: P.night4 }));
        const mp = [bx + s * (33 * Math.cos(hr) + 24 * Math.sin(hr)), by + s * (33 * Math.sin(hr) - 24 * Math.cos(hr))], dir = hr + .06, tip = [mp[0] + Math.cos(dir) * 146, mp[1] + Math.sin(dir) * 146], mid = [lerp(mp[0], tip[0], .5), lerp(mp[1], tip[1], .5)];
        line([[mp[0] - 10, mp[1]], mid, tip], 23, INK, 1700, { taper: 0, dry: 0 }); line([[mp[0] - 6, mp[1]], mid, [tip[0] - 3, tip[1]]], 16, P.off, 1701, { taper: 0, dry: 0 }); if (lit) { shape(circ(tip[0], tip[1], 11, 11, 8), { fill: P.off, ink: P.char4, w: 3, seed: 1702, tex: 0 }); glow(tip[0], tip[1], 120, .55 + .2 * Math.sin(t * 8), P.off); }
        const lh = ss(0, .3, u) * (1 - ss(.85, 1.25, u)), hy = lerp(2150, tip[1] + 146, lh); if (lh > 0) { limb([[tip[0] + 110, hy + 560], [tip[0] + 90, hy + 220], [tip[0] + 8, hy + 50]], [125, 104, 76], { fill: HOOD, ink: INK, w: 9, seed: 1703 }); hand(tip[0] + 8, hy + 14, -.2, 5.0); shape(rect(tip[0] - 5, hy - 80, 40, 70), { fill: P.char5, ink: INK, w: 5, seed: 1704 }); if (sp) { const fy = hy - 82, fw = n1(t * 9, 3) * 5; shape([[tip[0] + 15, fy, 1], [tip[0], fy - 22], [tip[0] + 12 + fw, fy - 68, 1], [tip[0] + 31, fy - 22]], { fill: P.off, ink: P.char5, w: 3, seed: 1705, tex: 0, edge: 0 }); glow(tip[0] + 12, fy - 36, 280, .6, P.off); } }
        if (lit) { const path = v => [tip[0] + Math.sin(v * 9 - t * .9) * (20 + 170 * v) + (540 - tip[0]) * ss(.2, 1, v), tip[1] - 12 - v * 2400], k = ss(.65, 2.3, u); ribbon(path, t, { n: 8, w: 50, color: P.char5, color2: P.off2, a: .9, lw: 9, u1: k, spread: v => .12 + v * 2.2, m: 56 }); smoke((v, id) => { const p = path(v); return [p[0], p[1], 26 + 180 * v]; }, t, { n: 38, a: .55, speed: .1, head: k, colors: [P.char5, P.char4, P.off2] }); }
      }); vignette(.42); }
  }

  // 10
  function v10(t) {
    const k = ss(-.5, 4.2, t), cy = k * 2100; put(layer('v10', W, H + 600, () => { paintBands(0, 0, W, H + 600, '#060914', P.night3, 95, 28, .06); const q = rnd(3); for (let i = 0; i < 130; i++) { const r = 1.6 + q() * 3.2; shape(circ(q() * W, q() * 2100, r, r, 6), { fill: q() < .5 ? P.off2 : P.char5, seed: i, tex: 0, edge: 0 }); } }), 0, -580 + k * 560);
    moon(600, lerp(-620, 640, k), 430, t);
    put(skyline('v10a', W + 100, 1300, 3000, 4, 620, 1100, 46, q => mix(P.night3, P.char4, q * .35)), -50, 620 + cy * .45); put(skyline('v10b', W + 100, 1300, 3600, 5, 380, 760, 66, q => mix(P.char3, P.char4, q * .5)), -50, 620 + cy * .66);
    const ex = lerp(540, 490, k) + Math.sin(t * 1.1) * 26, ey = lerp(1240, 1120, k) + Math.sin(t * 1.6) * 12, path = v => { const d = 1 - v; return [ex - 10 + Math.sin(d * 7 + t * 1.2) * 210 * Math.pow(d, .8) + 50 * d, ey + 30 + d * 1100]; };
    smoke(v => { const p = path(v); return [p[0], p[1], 175 - 70 * v]; }, t, { n: 70, a: .95, speed: .3, colors: [P.char5, P.char4, P.char3, P.off2] }); ribbon(path, t * 1.4, { n: 9, w: 80, color: P.off2, color2: P.char5, a: .9, lw: 22, m: 44, spread: v => 1.5 - .8 * v });
    at(ex, ey, 1.35, .10 + Math.sin(t * 1.3) * .04, () => eliasBack({ rim: P.silver, head: -.05 }));
    for (let i = 0; i < 9; i++) wash(ex - 210 + i * 52 + Math.sin(t * 1.5 + i) * 14, ey + 30 + Math.abs(i - 4) * 8, 104, i % 2 ? P.char5 : P.off2, .75, i, i + t * .5, .7); for (const s of [-1, 1]) { const pts = []; for (let i = 0; i < 18; i++) { const a = i * .42, r = 92 * (1 - i / 21); pts.push([ex + s * (185 + Math.cos(a) * r), ey + 32 - Math.sin(a) * r * .8]); } line(pts, 13, P.off, 1720 + s, { taper: .4 }); }
    vignette(.42); fade(ss(4.55, 5, t) * .5, P.silver);
  }

  // 11
  function v11(t) {
    const br = Math.sin(t * 1.7), gold = ss(2.5, 3.9, t), X = 500, chest = [X, 860], belly = [X, 1190];
    cam(W / 2, H / 2 + 10 * t, 1.02 + .016 * t, () => {
      sky('v11', P.night1, P.night3, 101);
      put(layer('v11b', W + 200, 800, () => { const q = rnd(31); for (let b = 0; b < 4; b++) { const y0 = [70, 230, 380, 130][b], dir = b % 2 ? 1 : -1, x0 = dir > 0 ? -20 : 1300, pts = [[x0, y0], [x0 + dir * 200, y0 + 70 - 30 * b], [x0 + dir * 380, y0 + 20], [x0 + dir * 560, y0 + 100]]; line(pts, 20, P.night0, 102 + b, { taper: .3 }); const d = curve(pts); for (let i = 0; i < 13; i++) { const p = d[Math.floor(q() * (d.length - 1))], L = 50 + q() * 40; at(p[0], p[1], 1, q() * TAU, () => shape([[0, 0, 1], [L * .5, -L * .26], [L, 0, 1], [L * .5, L * .26]], { fill: q() < .5 ? P.night0 : '#121b3a', seed: 120 + b * 20 + i, tex: .5 })); } } }), -80, 40);
      at(X, 330, 1, 0, () => {
        shape([[-420, 1700, 1], [-430, 900], [-428, 520 - br * 3], [-350, 346 - br * 4], [-160, 226 - br * 4], [160, 226 - br * 4], [350, 346 - br * 4], [428, 520 - br * 3], [430, 900], [420, 1700, 1]], { fill: HOOD, ink: INK, w: 11, seed: 1750, tex: .8, rot: 80 }); for (const s of [-1, 1]) line([[s * 320, 500], [s * 290, 860], [s * 330, 1300], [s * 310, 1640]], 10, INK, 1751 + s); line([[-426, 520], [-402, 420], [-344, 344], [-180, 236]], 8, P.night4, 1753); line([[-270, 1300], [-200, 1080], [200, 1080], [270, 1300]], 8, INK, 1754);
        at(0, 224 - br * 4, 3.3, 0, () => headFront({ closed: t > 1.1, ly: 1, w: 3.2 })); shape([[-190, 250, 1], [-130, 210], [0, 262], [130, 210], [190, 250, 1], [120, 330], [0, 366], [-120, 330]], { fill: HOODd, ink: INK, w: 9, seed: 1755 }); for (const s of [-1, 1]) line([[s * 74, 330], [s * 82, 420], [s * 76, 500 + br * 3]], 11, P.off2, 1756 + s, { taper: .05 });
      });
      alpha(ss(.2, 1.2, t), () => { wash(chest[0], chest[1] + 60, 280, P.night0, .8, 1, .4, 1.1); wash(belly[0], belly[1] - 20, 260, P.night0, .8, 3, 1.2); });
      const inn = v => [lerp(1240, chest[0], v) + Math.sin(v * 7 - t * 1.6) * 40 * (1 - v), lerp(330, chest[1], Math.pow(v, 1.3)) + Math.sin(v * 9 - t * 1.6) * 60 * (1 - v)], k0 = ss(0, 1.3, t), out = 1 - ss(2.4, 3.6, t), v0 = ss(2.0, 3.4, t);
      if (out > 0) { ribbon(inn, t * 1.3, { n: 8, w: 66, color: P.char1, color2: P.char4, a: .95, lw: 20, u0: v0 * .98, u1: k0, spread: v => 1.3 - 1.1 * v, m: 36 }); smoke(v => { const p = inn(v); return [p[0], p[1], 140 - 95 * v]; }, t, { n: 26, a: .8 * out, speed: .32, head: k0, colors: [P.char0, P.char2, P.char3] }); }
      const sw = ss(.9, 1.6, t), sink = ss(1.9, 3.3, t), cx = X, cy = lerp(chest[1] + 40, belly[1], sink), R = lerp(200, 42, ss(2.0, 3.8, t)), col = mix(P.char5, P.gold, gold);
      if (sw > 0) { for (let a = 0; a < 5; a++) { const pts = []; for (let i = 0; i < 24; i++) { const u = i / 23, an = a / 5 * TAU + u * 4.6 + t * 3.4, r = R * (1 - u * .9) * sw * (1 + .1 * Math.sin(a * 3 + t * 2)); pts.push([cx + Math.cos(an) * r, cy + Math.sin(an) * r * .82]); } alpha(1 - .5 * gold, () => line(pts, lerp(15, 6, gold), a % 2 ? col : mix(P.off2, P.goldL, gold), 1760 + a, { taper: .4 })); } for (let i = 0; i < 8; i++) wash(cx + Math.cos(i + t * 2.4) * R * .5, cy + Math.sin(i + t * 2.4) * R * .4, R * .8, i % 2 ? P.char0 : P.char3, .55 * sw * (1 - gold), i, i + t * 2); }
      if (gold > 0) { glow(cx, cy, 360 * gold * (.92 + .08 * Math.sin(t * TAU)), .95 * gold); shape(circ(cx, cy, 37 * gold, 41 * gold, 10), { fill: P.goldL, ink: P.gold2, w: 4, seed: 1770, tex: .2, edge: 0 }); }
      apple(850, 1470, 1.55, t);
    }); fade(1 - ss(0, .5, t), P.silver); vignette(.42);
  }

  // 12
  function v12(t) {
    cam(W / 2, H / 2 + 2 * t, 1.10 - .018 * t, () => {
      vstreet(t, .25, 2.1, 30 + t * 6); const inn = ss(.35, 2.3, t);
      for (const [i, x, y, s] of [[2, 210, 1480, 1.25], [1, 40, 1640, 1.6], [0, 170, 1860, 1.7]]) at(x - 560 * (1 - inn), y, s, .04 * Math.sin(t * 2 + i), () => smokeMan({ id: 40 + i, k: i, fill: '#4a5169', ink: P.char0, rim: P.char5, mouth: clamp(beat(t, 1)) * .9 }));
      for (const [i, x, y, s] of [[1, 1130, 1700, 1.75], [0, 1100, 1960, 1.45]]) at(x + 640 * (1 - inn), y, s, 0, () => vulture({ id: 5 + i, jaw: .1 + .4 * beat(t + i * .5, 1), ink: P.char4 }), -1);
      smoke((u, id) => [(h2(id, 1) < .5 ? h2(id, 2) * 300 : 780 + h2(id, 2) * 300), H * (1.02 - u * .6), 180 + 120 * u], t, { a: .6 * inn, n: 22, speed: .16, colors: [P.char0, P.char2, P.char1] });
      fade(ss(2.7, 4.6, t) * .9); at(560, 1700, 1.8, 0, () => alpha(.25 + .75 * (1 - ss(2.6, 4.2, t)), () => eliasFront({ closed: t > 1.8, rim: 0 }))); fade(ss(3.0, 4.7, t) * .92);
      const g = 1 - ss(3.9, 4.85, t); at(560, 1700 - 232 * 1.8, 1, 0, () => { glow(0, 0, lerp(250, 110, ss(2, 4.8, t)) * (.92 + .08 * Math.sin(t * TAU / 1.3)), .95 * g); alpha(g, () => shape(circ(0, 0, 18, 20, 9), { fill: P.goldL, ink: P.gold2, w: 3, seed: 1770, tex: .1, edge: 0 })); });
    }); vignette(.5); fade(ss(4.5, 4.92, t), '#000000');
  }
  SHOTS.splice(0, 12, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12);
}
