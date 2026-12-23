// Elias and the cast. Local units: Elias stands ~420 tall, origin at feet.
let HOOD = '#2c303c', HOODd = '#1d202a', HOODl = '#3d4252'; const SKIN = '#ddd3c1', SKINd = '#9ea0ab', JEAN = '#1a2138', HAIR = '#111219', INK = '#07080d', RIM = '#c9ccd3';

// head in profile facing right, origin = base of neck; ~100 tall
function headSide(o = {}) {
  const sm = o.sm, w = o.w || 3.2, det = o.detail;
  // face
  shape([[-8, 4], [16, 2], [20, -8, 1], [30, -11], [33, -18], [31.5, -23, 1], [34.5, -27], [33.5, -31, 1], [42, -36], [41, -40], [34, -50], [33.5, -56], [34, -68], [22, -82], [-10, -80], [-24, -40]], { fill: SKIN, ink: INK, w: w * .75, seed: 201, boil: .7, inner: () => { shape([[-30, 10], [20, 6], [22, -8], [17, -22], [12, -48], [18, -70], [30, -84], [-30, -90]], { fill: SKINd, seed: 202, tex: .3, edge: 0, boil: .6 }); } });
  // eye, brow, mouth
  if (o.closed) line([[23, -45], [27, -42.6], [31, -44]], w * .6, INK, 203, { boil: .3 });
  else { shape(circ(28.2, -44.5 - (o.look || 0), 1.7, 3.1, 7), { fill: INK, seed: 204, boil: .25, tex: 0, edge: 0, mis: 0 }); line([[23.5, -47.5], [27.5, -49.3], [32.4, -47]], w * .5, INK, 205, { boil: .3 }); }
  line([[21, -55], [27, -58], [33, -56]], w * .8, HAIR, 206, { boil: .4 });
  line([[26, -23.2], [31, -23.4]], w * .5, INK, 207, { boil: .3 });
  // fringe
  for (let i = 0; i < 6; i++) shape([[8 + i * 4, -86, 1], [18 + i * 3.4, -80 + i], [24 + i * 2.4, -62 + (i % 3) * 5 + (o.wind || 0) * n1(F * .1 + i, 3) * 3, 1], [16 + i * 2.6, -72], [2 + i * 3, -80, 1]], { fill: HAIR, seed: 210 + i, tex: .2, boil: .8, edge: 0 });
  // hood
  shape([[22, 6, 1], [10, -14], [9, -42], [16, -66], [31, -80], [25, -94], [-4, -102], [-34, -92], [-52, -62], [-50, -30], [-42, -4], [-30, 12, 1]], { fill: HOOD, ink: INK, w, seed: 220 });
  shape([[20, 4, 1], [10, -14], [9, -42], [16, -66], [31, -80], [22, -76], [6, -62], [-1, -40], [2, -14], [10, 6, 1]], { fill: HOODd, seed: 221, tex: .4 });
  line([[-44, -70], [-49, -48], [-45, -20]], w * .6, HOODl, 222); line([[-26, -88], [-16, -70], [-18, -44], [-8, -20]], w * .55, INK, 223); line([[-38, -40], [-30, -22], [-14, -8]], w * .5, INK, 224);
  if (o.rim) line([[-46, -78], [-24, -99], [2, -104], [24, -97]], w * .8, o.rim, 225);
}
// front head, origin base of neck
function headFront(o = {}) {
  const w = o.w || 3;
  shape([[-52, 10, 1], [-54, -30], [-44, -76], [-18, -100], [0, -104], [18, -100], [44, -76], [54, -30], [52, 10, 1]], { fill: HOOD, ink: INK, w, seed: 230 });
  shape([[-34, 4], [-39, -34], [-30, -72], [0, -88], [30, -72], [39, -34], [34, 4], [0, 14]], { fill: HOODd, seed: 231, tex: .3 });
  shape([[-26, -40], [-24, -66], [0, -76], [24, -66], [26, -40], [20, -14], [6, -1], [-6, -1], [-20, -14]], { fill: SKIN, ink: INK, w: w * .6, seed: 232, boil: .6, inner: () => { shape([[-30, -80], [32, -80], [30, -58], [10, -56], [-6, -52], [-10, -30], [-14, 0], [-34, 0]], { fill: SKINd, tex: .3, seed: 233, edge: 0, boil: .5 }); } });
  const lx = o.lx || 0, ly = o.ly || 0;
  for (const s of [-1, 1]) {
    if (o.closed) line([[s * 15, -38], [s * 10, -35.5], [s * 5.5, -38]], w * .65, INK, 235 + s, { boil: .3 });
    else { shape(circ(s * 10.5 + lx, -38 + ly, 1.7, 3, 7), { fill: INK, seed: 237 + s, boil: .25, tex: 0, edge: 0 }); line([[s * 15.5, -41], [s * 10.5, -43], [s * 5.5, -41]], w * .5, INK, 239 + s, { boil: .3 }); }
    line([[s * 16, -49], [s * 6, -48.5]], w * .8, HAIR, 242 + s, { boil: .3 });
  }
  line([[1.5, -36], [3.5, -26], [-.5, -24.5]], w * .5, INK, 245, { boil: .3 }); if (o.sing) shape(circ(0, -13.5, 4, 2 + 4.5 * o.sing, 8), { fill: INK, seed: 246, boil: .3, tex: 0, edge: 0 }); else line([[-5, -13.5], [0, -13], [5, -14]], w * .6, INK, 246, { boil: .3 });
  for (let i = 0; i < 6; i++) { const x = -20 + i * 8; const ty = q => -82 + Math.pow(Math.abs(q) / 28, 2) * 20; shape([[x - 6, ty(x - 6), 1], [x + 8, ty(x + 8), 1], [x + 7, -62], [x + 2 + (i % 2) * 5, -51 - (i % 3) * 4, 1], [x - 2, -66]], { fill: HAIR, seed: 250 + i, tex: .2, boil: .7, edge: 0 }); }
  if (o.rim) line([[-46, -78], [-20, -102], [6, -107], [30, -96]], w * .8, o.rim, 258);
}
function shoe(x, y, rot) { at(x, y, 1, rot, () => { shape([[-14, -16], [6, -17], [16, -8], [32, -5], [35, 3, 1], [-16, 3, 1]], { fill: P.char1, ink: INK, w: 2.6, seed: 261 }); line([[-16, 3], [10, 4.5], [36, 3]], 5, P.off2, 262, { taper: .02 }); }); }
// walking / standing profile. ph = walk phase (radians); walk=0 stands
function eliasSide(o = {}) {
  const ph = o.ph || 0, wk = o.walk ?? 1, lean = (o.lean ?? .06), kneel = o.kneel || 0, bob = -Math.abs(Math.cos(ph)) * 7 * wk;
  const hip = [0, -196 + bob + 4 * wk + kneel * 96], TH = 98, SH = 96;
  const leg = (a) => { const t = Math.sin(a) * .46 * wk, k = (Math.max(0, Math.cos(a + .25)) * .95 + .08) * wk; const kn = [hip[0] + Math.sin(t) * TH, hip[1] + Math.cos(t) * TH], an = [kn[0] + Math.sin(t - k) * SH, kn[1] + Math.cos(t - k) * SH]; return [hip, kn, an, t - k]; };
  const drawLeg = (a, back, c) => { let [h, k, an, r] = leg(a); if (kneel) { if (back) { k = [lerp(k[0], -6, kneel), lerp(k[1], -8, kneel)]; an = [lerp(an[0], -92, kneel), lerp(an[1], -10, kneel)]; r = 1.2 * kneel; } else { k = [lerp(k[0], 78, kneel), lerp(k[1], -98, kneel)]; an = [lerp(an[0], 68, kneel), lerp(an[1], -8, kneel)]; r = 0; } } shoe(an[0], an[1] + 6, -r * .9); limb([[h[0], h[1] - 12], [lerp(h[0], k[0], .5), lerp(h[1], k[1], .5)], k, [lerp(k[0], an[0], .55), lerp(k[1], an[1], .55)], [an[0], an[1] + 2]], [27, 26, 21, 19, 18], { fill: c, ink: INK, w: 3.4, seed: back ? 271 : 272, sq: 1 }); };
  const arm = (a, back) => { const sh = [2, -142], t = o.arm ? o.arm[0] : -Math.sin(a) * .42 * wk + .05, e = o.arm ? o.arm[1] : .35 + .2 * wk; const el = [sh[0] + Math.sin(t) * 66, sh[1] + Math.cos(t) * 66], ha = [el[0] + Math.sin(t + e) * 62, el[1] + Math.cos(t + e) * 62]; { shape(circ(ha[0] + Math.sin(t + e) * 10, ha[1] + Math.cos(t + e) * 10, 10, 9, 8), { fill: SKIN, ink: INK, w: 2.2, seed: 281 }); limb([[sh[0], sh[1] - 8], [lerp(sh[0], el[0], .5), lerp(sh[1], el[1], .5)], el, ha], [21, 20, 18, 15], { fill: back === true ? HOODd : HOOD, ink: INK, w: 3.2, seed: back === true ? 282 : 283, sq: 1 }); } };
  drawLeg(ph + Math.PI, true, mix(JEAN, P.night0, .45));
  at(hip[0], hip[1], 1, lean, () => { if (!o.arm) arm(ph + Math.PI, true); });
  drawLeg(ph, false, JEAN);
  at(hip[0], hip[1], 1, lean, () => {
    if (o.behind) o.behind();
    shape([[-31, 14, 1], [-37, -30], [-42, -90], [-34, -140], [-14, -162], [18, -160], [34, -128], [36, -70], [34, -20], [33, 14, 1]], { fill: HOOD, ink: INK, w: 3.6, seed: 290 });
    line([[-31, 6], [0, 9], [33, 6]], 2.4, INK, 291); line([[30, -52], [12, -58], [2, -24], [22, -14]], 2.2, INK, 292); line([[-34, -100], [-24, -80], [-30, -54]], 2, INK, 293);
    if (o.rim) line([[-41, -30], [-46, -90], [-38, -138]], 2.6, o.rim, 294);
    at(8, -154, .95, (o.head ?? 0) - lean * .5, () => (o.bare ? headBare : headSide)({ ...o, w: 3.2 }), o.flip ? -1 : 1);
    if (o.pack) o.pack(); arm(ph, o.arm ? false : 1);
  });
}
// seen from behind, standing. fill/outline controllable for the blackout
function eliasBack(o = {}) {
  const sil = o.sil, f = c => sil ? sil : c, ink = o.ink || INK, w = o.w || 3.4, wd = o.wind || 0, br = Math.sin(F / FPS * 1.6) * 1.6;
  for (const s of [-1, 1]) { limb([[s * 17, -196], [s * 21, -110], [s * 22, -8]], [25, 22, 19], { fill: f(JEAN), ink, w, seed: 300 + s, sq: 1 }); shape([[s * 22 - 18, -12, 1], [s * 22 + 18, -12, 1], [s * 22 + 21, 4, 1], [s * 22 - 21, 4, 1]], { fill: f(P.char1), ink, w: w * .8, seed: 303 + s }); if (!sil) line([[s * 22 - 21, 4], [s * 22 + 21, 4]], 4, P.off2, 305 + s, { taper: .02 }); }
  shape([[-50, -176, 1], [-58, -240 - br], [-60, -300 - br], [-38, -334 - br], [0, -342 - br], [38, -334 - br], [60, -300 - br], [58, -240 - br], [50, -176, 1]], { fill: f(HOOD), ink, w, seed: 310 });
  for (const s of [-1, 1]) limb([[s * 50, -318 - br], [s * 66, -262 - br], [s * 64, -200], [s * 52, -176]], [17, 19, 16, 13], { fill: f(HOOD), ink, w, seed: 312 + s });
  if (!sil) { line([[-50, -184], [0, -180], [50, -184]], 2.6, INK, 315); line([[-20, -290], [-8, -250], [-16, -214]], 2.2, INK, 316); line([[30, -280], [22, -240]], 2.2, INK, 317); }
  at(0, -338 - br, 1, (o.head || 0), () => {
    shape([[-46, 26], [-52, -14], [-44, -58], [-20, -84], [4, -88], [26, -80], [46, -54], [52, -14], [44, 26], [0, 40]], { fill: f(HOOD), ink, w, seed: 320 });
    if (!sil) { line([[2, -84], [5, -40], [0, 8]], 2.4, INK, 321); line([[-34, 14], [0, 30], [34, 14]], 2.4, INK, 322); }
    if (o.rim) line([[-50, -36], [-40, -66], [-14, -88], [16, -88]], 3.4, o.rim, 323);
  });
  if (o.rim) { line([[-40, -330], [-64, -300], [-72, -262], [-70, -214]], 3.2, o.rim, 324); line([[-44, -170], [-46, -110], [-43, -30]], 2.4, o.rim, 325); }
}
// little house-heart ~200 wide, origin centre. lit 0..1
function heartHouse(o = {}) {
  const lit = o.lit ?? 1, w = o.w || 4, b = 1 + .035 * (o.beat || 0), g = mix('#6a5a3a', P.gold, lit);
  at(0, 0, b, 0, () => {
    // chimney
    shape([[38, -98, 1], [60, -98, 1], [60, -52, 1], [38, -62, 1]], { fill: P.char3, ink: INK, w: w * .8, seed: 401 }); shape([[34, -106, 1], [64, -106, 1], [64, -96, 1], [34, -96, 1]], { fill: P.char4, ink: INK, w: w * .7, seed: 402 });
    // heart body
    shape([[0, -46, 1], [-18, -72], [-50, -80], [-82, -58], [-88, -20], [-66, 24], [-30, 62], [0, 92, 1], [30, 62], [66, 24], [88, -20], [82, -58], [50, -80], [18, -72]], { fill: g, ink: INK, w: w * 1.2, seed: 403, tex: .4 });
    // roof tiles follow the lobes
    shape([[-96, -34, 1], [-88, -62], [-54, -90], [-18, -82], [0, -54, 1], [18, -82], [54, -90], [88, -62], [96, -34, 1], [70, -52], [46, -58], [20, -46], [0, -22, 1], [-20, -46], [-46, -58], [-70, -52]], { fill: '#39405a', ink: INK, w, seed: 404 });
    for (let i = 0; i < 5; i++) for (const s of [-1, 1]) line([[s * (20 + i * 14), -72 - Math.sin(i / 4 * 3) * 12 + 2], [s * (22 + i * 13), -54 - Math.sin(i / 4 * 3) * 6 + 2]], w * .5, INK, 405 + i * 2 + s);
    // one window only, so the facade never reads as a face
    shape(rect(24, -28, 34, 34), { fill: mix('#4c4636', P.goldL, lit), ink: INK, w: w * .8, seed: 420, tex: .2 }); line([[41, -28], [41, 6]], w * .55, INK, 423); line([[24, -11], [58, -11]], w * .55, INK, 426); line([[19, 10], [63, 10]], w * .9, INK, 427, { taper: .05 });
    for (const [x, y] of [[-58, -20], [-44, -8], [-60, 4], [-34, 30], [36, 34]]) line([[x, y], [x + 13, y]], w * .45, '#8a5f16', 428 + x);
    // door, ajar
    shape([[-15, 60, 1], [-15, 20], [0, 6], [15, 20], [15, 60, 1], [0, 74]], { fill: mix('#3b3426', '#fff0c0', lit), ink: INK, w: w * .8, seed: 430, tex: .2 });
    shape([[-15, 60, 1], [-15, 20], [-8, 10], [-3, 26, 1], [-3, 74, 1]], { fill: '#5a4320', ink: INK, w: w * .7, seed: 431 });
  });
}
// ---- smoky terrace silhouettes. origin = waist, ~300 tall bust
const HEADS = [
  [[-40, -210], [-46, -250], [-36, -288], [0, -304], [36, -290], [46, -250], [38, -212], [0, -196]],                          // shaved
  [[-42, -210], [-48, -250], [-50, -284], [-20, -310], [30, -308], [50, -286], [76, -282], [72, -274], [46, -268], [40, -212], [0, -196]], // cap
  [[-52, -200], [-58, -250], [-44, -300], [0, -322], [44, -300], [58, -250], [52, -200], [0, -188]],                          // hood
  [[-42, -210], [-50, -250], [-58, -292], [-24, -326], [24, -326], [58, -292], [50, -250], [40, -212], [0, -196]],              // hair
];
function smokeMan(o = {}) { // k head type, mouth 0..1, arms [[elbow],[hand]] pairs
  const c = o.fill || P.char2, sd = 500 + (o.k || 0) * 20 + (o.id || 0) * 50, b = (o.bounce || 0) * 10, m = o.mouth || 0, t = F / FPS;
  for (let i = 0; i < 5; i++) wash(n1(t * .7 + i, sd) * 40 + (i - 2) * 48, -40 + b + i % 2 * 40, 130, c, .75, i + sd, i + t * .4);
  if (o.backArm) limb([[o.backArm[0][0], o.backArm[0][1] + b], [o.backArm[1][0], o.backArm[1][1] + b], o.backArm[2]], [30, 27, 19], { fill: c, ink: o.ink || INK, w: 4, seed: sd + 8 });
  shape([[-96, 60, 1], [-112, -60 + b], [-104, -140 + b], [-60, -176 + b], [-30, -196 + b], [30, -196 + b], [60, -176 + b], [104, -140 + b], [112, -60 + b], [96, 60, 1]], { fill: c, ink: o.ink || INK, w: 4.5, seed: sd, boil: 2.4 });
  at(0, b, 1, (o.tilt || 0), () => { shape(HEADS[(o.k || 0) % 4], { fill: c, ink: o.ink || INK, w: 4.5, seed: sd + 1, boil: 2.4 }); for (let i = 0; i < 5; i++) wash(n1(t * .9 + i, sd + 3) * 22 + (i - 2) * 16, -300 - i % 3 * 26, 46 - i % 3 * 8, c, .6, i + sd, i + t); const mx = o.mx || 0; if (m > .02) { shape([[mx - 13, -228], [mx, -231 - m * 3], [mx + 13, -228], [mx + 9, -223 + m * 14], [mx, -220 + m * 18], [mx - 9, -223 + m * 14]], { fill: P.night0, seed: sd + 2, tex: 0, edge: 0 }); for (let i = 0; i < 3; i++) wash(mx + 26 + i * 24, -222 - i * 16 - m * 10, 14 + i * 13, P.off2, .34 * m, i + sd, i + t * 2); } else line([[mx - 13, -226], [mx, -225], [mx + 13, -227]], 3.4, P.night0, sd + 2); });
  if (o.rim) { line([[-104, -80 + b], [-106, -136 + b], [-62, -178 + b], [-44, -190 + b]], 3.4, o.rim, sd + 5); at(0, b, 1, o.tilt || 0, () => line(HEADS[(o.k || 0) % 4].slice(0, 4).map(p => [p[0] - 2, p[1] - 1]), 3.4, o.rim, sd + 6)); }
  if (o.arm) { limb([[o.arm[0][0], o.arm[0][1] + b], [o.arm[1][0], o.arm[1][1] + b], o.arm[2]], [31, 28, 19], { fill: mix(c, P.char3, .35), ink: o.ink || INK, w: 4.5, seed: sd + 9 }); const h = o.arm[2]; shape(circ(h[0], h[1], 24, 20, 9), { fill: mix(c, P.char4, .3), ink: o.ink || INK, w: 3.6, seed: sd + 10 }); }
}
// ---- vulture, perched, facing right. origin at feet, ~560 tall. jaw 0..1, wing 0..1 spread
const VUL = [[-70, 0, 1], [-150, 60, 1], [-140, -40], [-150, -180], [-120, -320], [-40, -420], [40, -430], [78, -470], [104, -530], [160, -556], [212, -536], [262, -500], [272, -452, 1], [236, -470], [196, -468], [160, -462], [140, -400], [130, -330], [120, -200], [80, -80], [50, 0, 1]];
function vulture(o = {}) {
  const jaw = o.jaw || 0, c = o.fill || P.char0, ink = o.ink || P.char3, wg = o.wing || 0, sd = 600 + (o.id || 0) * 40;
  if (wg > 0) for (const s of o.sides || [-1, 1]) { const w = [[s * 40, -400, 1], [s * lerp(120, 330, wg), lerp(-400, -640, wg)], [s * lerp(170, 640, wg), lerp(-300, -600, wg)]]; const tips = 7; for (let i = 0; i < tips; i++) { const u = i / (tips - 1), a = lerp(-.25, 1.35, u), L = lerp(180, 430 - u * 130, wg), bx = s * lerp(150, 430 - u * 330, wg), by = lerp(-280, -540 + u * 240, wg); w.push([bx + s * Math.cos(a) * L * .55 + s * 20, by + Math.sin(a) * L + 30, 1], [bx + s * Math.cos(a + .1) * L * .22, by + Math.sin(a + .1) * L * .45 + 40]); } w.push([s * 30, -120, 1]); shape(w, { fill: mix(c, P.night2, .25), ink, w: 5, seed: sd + 10 + s }); for (let i = 0; i < 5; i++)line([[s * lerp(90, 420 - i * 60, wg), lerp(-330, -560 + i * 40, wg)], [s * lerp(120, 480 - i * 70, wg), lerp(-220, -400 + i * 40, wg)]], 3.5, ink, sd + 14 + i); }
  // lower jaw
  if (jaw > 0) at(178, -474, 1, jaw * .55, () => shape([[-10, -6, 1], [40, 2], [74, 20, 1], [34, 20], [-6, 14]], { fill: P.char4, ink, w: 3.4, seed: sd + 1 }));
  shape(VUL, { fill: c, ink, w: 5, seed: sd, boil: 2 });
  shape([[84, -420, 1], [92, -486], [122, -528], [166, -550], [206, -534], [200, -474], [166, -460], [146, -408, 1]], { fill: '#565c6e', ink, w: 3.6, seed: sd + 7 }); for (let i = 0; i < 3; i++) line([[96 + i * 6, -470 + i * 16], [118 + i * 6, -462 + i * 17], [142 + i * 3, -466 + i * 18]], 3, ink, sd + 40 + i);
  shape([[190, -536], [226, -528], [264, -500], [273, -450, 1], [238, -472], [192, -474]], { fill: P.char4, ink, w: 3.6, seed: sd + 2 });
  // ruff
  for (let i = 0; i < 8; i++) { const a = -2.6 + i * .38; shape([[70 + Math.cos(a) * 50, -410 + Math.sin(a) * 34, 1], [86 + Math.cos(a) * 92, -400 + Math.sin(a) * 66, 1], [70 + Math.cos(a + .4) * 50, -410 + Math.sin(a + .4) * 34, 1]], { fill: P.char4, ink, w: 2.6, seed: sd + 20 + i, tex: .4 }); }
  shape(circ(176, -512, 9, 9, 8), { fill: P.off, seed: sd + 3, tex: 0, edge: 0 }); shape(circ(179, -511, 3.5, 4, 6), { fill: P.char0, seed: sd + 4, tex: 0, edge: 0 }); line([[158, -528], [184, -524], [196, -514]], 5, ink, sd + 5);
  for (let i = 0; i < 6; i++) line([[-110 + i * 20, -300 + i * 20], [-120 + i * 22, -190 + i * 22], [-104 + i * 20, -110 + i * 16]], 4, mix(c, P.char4, .6), sd + 30 + i);
}
function angel(o = {}) { // tiny, golden, singing. ~100 tall, origin centre
  const f = Math.sin((o.t || 0) * 9 + (o.id || 0)) * .22, g = o.c || P.gold, w = 2.4, sd = 700 + (o.id || 0) * 20;
  for (const s of [-1, 1]) at(s * 6, -14, 1, s * f, () => shape([[0, 0, 1], [s * 26, -34], [s * 54, -40], [s * 48, -22, 1], [s * 46, -14], [s * 38, -4, 1], [s * 34, 4], [s * 24, 10, 1], [s * 10, 14]], { fill: P.goldL, ink: '#6b4710', w, seed: sd + s, tex: .3 }));
  shape([[0, -22], [12, -12], [24, 44, 1], [10, 48], [0, 44], [-10, 48], [-24, 44, 1], [-12, -12]], { fill: g, ink: '#6b4710', w, seed: sd + 3, tex: .35 });
  shape(circ(0, -34, 13, 14, 9), { fill: '#ffe9b0', ink: '#6b4710', w, seed: sd + 4, tex: .2 }); line([[-7, -36], [-3, -35]], 1.6, '#4a300a', sd + 5, { boil: .3 }); line([[3, -35], [7, -36]], 1.6, '#4a300a', sd + 6, { boil: .3 }); shape(circ(0, -28, 3, 1.6 + 3.4 * (o.sing ?? 1), 7), { fill: '#4a300a', seed: sd + 7, tex: 0, edge: 0, boil: .3 });
  const h = circ(0, -56, 14, 4.5, 12); brush(curve(boil(h.concat([h[0]]), sd + 8, .6)), 3, P.goldL, sd + 8, { taper: .05 });
}
function feather(o = {}) { const L = [], R = []; for (let i = 0; i <= 8; i++) { const u = i / 8, y = -62 + u * 96, w = 17 * Math.pow(Math.sin(Math.PI * clamp(u * .86 + .1)), .7), bx = 14 * Math.sin(u * 2.4) - 8, n = i % 3 == 2 ? .55 : 1; L.push([bx - w * n, y - (n < 1 ? 6 : 0), n < 1 ? 1 : 0]); R.push([bx + w * .72 * (i % 4 == 2 ? .5 : 1), y, i % 4 == 2 ? 1 : 0]); } const ink = o.ink || '#6b4710', cx = y => 14 * Math.sin((y + 62) / 96 * 2.4) - 8; shape(L.concat(R.reverse()), { fill: o.c || P.gold, ink, w: 1.8, seed: 760 + (o.id || 0), tex: .3 }); line([[cx(-56), -56], [cx(-20), -20], [cx(20), 20], [cx(34) - 3, 66]], 2.4, ink, 780 + (o.id || 0)); for (let i = 0; i < 6; i++) { const y = -40 + i * 12; line([[cx(y), y + 6], [cx(y) - 12, y - 4]], 1.1, ink, 790 + i); line([[cx(y), y + 6], [cx(y) + 9, y - 3]], 1.1, ink, 796 + i); } }

function headBare(o = {}) { // the friend: no hood, short hair
  shape([[-20, 10, 1], [-18, -12], [-26, -40], [-18, -70], [10, -82], [30, -72], [33, -54], [34, -48], [41, -38], [34, -32], [34, -26], [31, -22], [33, -16], [28, -9], [14, -6], [14, 10, 1]], { fill: SKIN, ink: INK, w: 3, seed: 801, boil: .7 });
  shape([[30, -62, 1], [34, -78], [20, -94], [-10, -94], [-32, -76], [-34, -46], [-24, -26, 1], [-14, -36], [-10, -52, 1], [4, -64], [16, -70]], { fill: HAIR, ink: INK, w: 2.6, seed: 802 });
  shape(circ(28, -45, 1.7, 3, 7), { fill: INK, seed: 803, boil: .3, tex: 0, edge: 0 }); line([[24, -53], [32, -53]], 2.4, HAIR, 804);
  shape([[-34, 14, 1], [-30, -8], [0, -2], [24, -4], [26, 12, 1]], { fill: HOODd, ink: INK, w: 3, seed: 805 });
}
// waist-up profile, same units as headSide (head ~100). origin neck base
function bustSide(o = {}) {
  const br = Math.sin(F / FPS * 1.8) * 1.2;
  shape([[-70, 260, 1], [-84, 150], [-82, 70 - br], [-62, 18 - br], [-28, -6 - br], [16, -4 - br], [44, 22 - br], [58, 80 - br], [58, 170], [52, 260, 1]], { fill: HOOD, ink: INK, w: 3.4, seed: 811 });
  line([[-50, 60], [-40, 120], [-52, 190]], 2.2, INK, 812); line([[30, 60], [20, 100], [34, 150]], 2, INK, 813); line([[22, 6], [27, 44], [24, 78]], 2.6, P.off2, 814); line([[10, 8], [13, 36], [9, 62]], 2.4, P.off2, 815);
  if (o.rimB) line([[-80, 180], [-90, 110], [-84, 50], [-60, 10]], 3, o.rimB, 816);
  if (o.rimF) line([[61, 180], [62, 90], [48, 22], [30, 2]], 3, o.rimF, 817);
  if (o.mid) o.mid();
  at(0, 0, 1, o.head || 0, () => headSide(o));
  if (o.arm) { const [s, e, h] = o.arm; limb([s, [lerp(s[0], e[0], .5), lerp(s[1], e[1], .5) + 3], e, [lerp(e[0], h[0], .5), lerp(e[1], h[1], .5)], h], [30, 27, 24, 20, 16], { fill: HOOD, ink: INK, w: 3.4, seed: 818, sq: 1 }); line([[s[0] + 8, s[1] + 30], [lerp(s[0], e[0], .7), lerp(s[1], e[1], .7) - 6], [e[0] + 4, e[1] - 12]], 2, INK, 819); }
}
function hand(x, y, rot, s = 1, sx = 1) { at(x, y, s, rot, () => { shape([[-14, 14, 1], [-15, -4], [-8, -16], [6, -18], [14, -10], [13, 4], [10, 15, 1]], { fill: SKIN, ink: INK, w: 2.6, seed: 821 }); shape([[2, -14], [20, -26], [26, -22], [14, -8], [6, -4]], { fill: SKIN, ink: INK, w: 2.2, seed: 822 }); line([[-8, -14], [-2, -4]], 1.6, INK, 823); line([[-1, -17], [5, -7]], 1.6, INK, 824); }, sx); }
function eliasFront(o = {}) { eliasBack({ ...o, noHead: 1 }); at(0, -336, .98, o.head || 0, () => headFront(o)); }
