"""Puppet rig for the two characters + the recurring motifs."""
import math
import numpy as np, skia
from engine import *

HER = (1.0, 0.0, 0.0)     # carries warmth
HIM = (0.0, 1.0, 0.0)     # carries cold
STYLE = 1                 # 1: long hair & dress / scarf & long coat   2: bob & short coat / hoodie

def rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c])
def V(x, y): return np.array([x, y], float)
def limbdir(deg):
    """0 = hanging down, 90 = straight ahead (+x), 180 = up"""
    a = math.radians(deg); return V(math.sin(a), math.cos(a))
def ik(a, target, l1, l2, bend=1):
    d = np.asarray(target, float) - a; D = min(np.hypot(*d), (l1 + l2) * .999); D = max(D, abs(l1 - l2) + 1)
    base = math.atan2(d[1], d[0]); k = clamp((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1)
    q = base + bend * math.acos(k)
    j = a + l1 * V(math.cos(q), math.sin(q))
    return j, a + D * V(math.cos(base), math.sin(base))

POSES = {
 'stand':  dict(lean=0, head=0, armF=(10, 14), armB=(-8, 10), legF=(5, 3), legB=(-6, 3)),
 'wait':   dict(lean=2, head=8, armF=(18, 40), armB=(-4, 12), legF=(7, 6), legB=(-7, 3)),
 'reach':  dict(lean=7, head=-4, armF=(84, 8), armB=(-24, 18), legF=(20, 14), legB=(-20, 6)),
 'offer':  dict(lean=5, head=6, armF=(58, 38), armB=(48, 44), legF=(13, 8), legB=(-13, 4)),
 'recoil': dict(lean=-17, head=10, armF=(86, 4), armB=(-48, 34), legF=(32, 5), legB=(-16, 38)),
 'lunge':  dict(lean=17, head=-8, armF=(98, 4), armB=(-62, 12), legF=(54, 58), legB=(-40, 6)),
 'spin':   dict(lean=-4, head=-14, armF=(168, 14), armB=(-78, 18), legF=(3, 0), legB=(-10, 62)),
 'arch':   dict(lean=-27, head=-22, armF=(134, 22), armB=(-118, 14), legF=(26, 20), legB=(-14, 34)),
 'guard':  dict(lean=8, head=4, armF=(74, 78), armB=(38, 84), legF=(26, 30), legB=(-26, 14)),
 'sweep':  dict(lean=22, head=-14, armF=(66, 0), armB=(-104, 6), legF=(16, 24), legB=(-66, 4)),
 'bow':    dict(lean=34, head=16, armF=(30, 14), armB=(-60, 30), legF=(12, 6), legB=(-22, 6)),
 'pull':   dict(lean=-23, head=12, armF=(94, 6), armB=(82, 30), legF=(40, 4), legB=(6, 42)),
 'embrace':dict(lean=5, head=9, armF=(80, 42), armB=(64, 52), legF=(8, 6), legB=(-10, 4)),
 'sit':    dict(lean=3, head=6, armF=(38, 62), armB=(24, 66), legF=(84, 84), legB=(80, 82)),
 'back':   dict(lean=-3, head=-6, armF=(12, 16), armB=(-26, 8), legF=(8, 4), legB=(-4, 3)),
 'run':    dict(lean=15, head=-6, armF=(52, 76), armB=(-50, 70), legF=(52, 60), legB=(-34, 52)),
}
def mix(p, q, k):
    p = POSES[p] if isinstance(p, str) else p; q = POSES[q] if isinstance(q, str) else q
    o = {}
    for key in set(p) | set(q):
        a, b = p.get(key, q.get(key)), q.get(key, p.get(key))
        o[key] = tuple(lerp(u, v, k) for u, v in zip(a, b)) if isinstance(a, tuple) else lerp(a, b, k)
    return o
def keyed(b, keys, ease=lambda x: back_out(x, 1.1), hold=.62):
    """pose from [(beat, pose)...]: arrive ON each beat, then settle"""
    if b <= keys[0][0]: return mix(keys[0][1], keys[0][1], 0)
    for (b0, p), (b1, q) in zip(keys, keys[1:]):
        if b < b1:
            k = (b - b0) / (b1 - b0); s = 1 - hold
            return mix(p, q, smooth(k, s * .55, 1.0))
    return mix(keys[-1][1], keys[-1][1], 0)
def walk(ph, stride=1.0, lean=4):
    """ph in steps; one foot lands on every integer"""
    a = math.sin(math.pi * ph); c = math.cos(math.pi * ph)
    kF = 8 + 42 * max(0, a) ** 1.2 ; kB = 8 + 42 * max(0, -a) ** 1.2
    return dict(lean=lean, head=0, armF=(-20 * c * stride + 4, 18), armB=(20 * c * stride, 18),
                legF=(24 * c * stride + 10 * max(0, a), kF), legB=(-24 * c * stride + 10 * max(0, -a), kB))

# face in profile, looking right; unit = one head height
FACE = [(.02, -.50), (.22, -.465), (.345, -.36), (.395, -.24), (.402, -.13), (.380, -.062), (.408, .000), (.446, .055),
        (.472, .092), (.452, .124), (.408, .142), (.412, .165), (.446, .192), (.448, .212), (.412, .232), (.438, .254),
        (.436, .280), (.396, .304), (.392, .335), (.402, .372), (.378, .418), (.310, .440), (.200, .405), (.105, .345)]
NECKF = [(.075, .44), (.070, .60), (.085, .78)]
NECKB = [(-.235, .78), (-.225, .55), (-.265, .32)]
SKULL = [(-.385, .16), (-.460, -.06), (-.430, -.28), (-.300, -.44), (-.130, -.505)]
def head_path(neck=True):
    return curve(FACE + (NECKF + NECKB if neck else [(.02, .30), (-.2, .30)]) + SKULL, True, .92)
def hair_cap(kind, w=0, t=0):
    if STYLE == 2 and kind == 'her':                     # chin-length bob with a fringe
        return curve([(.385, -.20), (.36, -.40), (.22, -.53), (.0, -.585), (-.26, -.55), (-.47, -.38), (-.555, -.08), (-.575, .20), (-.56, .43),
                      (-.38, .475), (-.17, .45), (-.03, .43), (-.045, .22), (-.02, .02), (.04, -.13), (.16, -.185), (.28, -.175)], True)
    if STYLE == 2:                                        # loose, longish waves
        return curve([(.40, -.20), (.47, -.30), (.44, -.46), (.30, -.585), (.08, -.65), (-.18, -.63), (-.42, -.52), (-.56, -.28), (-.54, .00), (-.48, .18), (-.43, .31),
                      (-.31, .31), (-.21, .24), (-.165, .12), (-.13, .01), (-.075, .09), (-.05, -.06), (.05, -.17), (.18, -.215), (.30, -.14)], True)
    if kind == 'her':
        return curve([(.36, -.33), (.24, -.50), (.02, -.575), (-.24, -.54), (-.44, -.38), (-.525, -.10), (-.50, .20), (-.40, .42),
                      (-.24, .40), (-.13, .16), (-.06, -.04), (.08, -.20), (.24, -.27)], True)
    return curve([(.405, -.26), (.46, -.40), (.36, -.53), (.14, -.60), (-.12, -.60), (-.36, -.50), (-.50, -.28), (-.505, -.02),
                  (-.42, .20), (-.30, .30), (-.235, .14), (-.15, .02), (-.085, .06), (-.08, -.10), (.02, -.21), (.20, -.27)], True)

def occlude(L, path, k=.85, glow=.6):
    """whatever was inked or glowing behind this shape is hidden by it"""
    for c, a in ((L.ink, k), (L.glow, glow)):
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, a)); p.setBlendMode(skia.BlendMode.kDstOut); c.drawPath(path, p)
def _arm(L, x, y, s, flip, arm, hand, C, dens, dk, her, tF, eF, wF, ink):
    """close-up: only an arm reaching into frame, with a finer hand"""
    L.save(); L.translate(x, y); L.scale(s * flip, s); d = wF - eF; d = d / np.hypot(*d); n = V(-d[1], d[0]); z = 1.0 if her else 1.15
    q = lambda u, v: wF + (d * u + n * v) * z
    fingers = [ribbon([q(18, o), q(36, o * 1.25 + c), q(54 - abs(i - 1) * 4, o * 1.3 + c * 2.2)], [5.2, 4.6, 2.6], 6) for i, (o, c) in enumerate([(-7, -1.0), (0, .6), (7, 2.2)])]
    fingers.append(ribbon([q(6, 9), q(20, 18), q(33, 21)], [5.5, 4.6, 2.8], 6))
    palm = curve([q(-10, -9), q(8, -12), q(24, -11), q(26, 10), q(10, 13), q(-10, 9)], True); U = skia.Path(palm)
    for p in fingers: U = skia.Op(U, p, skia.PathOp.kUnion_PathOp) or U
    c0, c1 = map(float, eF), map(float, wF); sl = arm; w = 2.6 / s
    occlude(L, sl); occlude(L, U)
    L.form.drawPath(sl, grad(tuple(c0), tuple(c1), (*(C[:2] * .85 * dens), dk), (*(C[:2] * (.45 if her else .85) * dens), dk)))
    L.form.drawPath(U, fill(*(C[:2] * .42 * dens), dk * .3))
    L.ink.drawPath(sl, pen(w, .8 * ink)); L.ink.drawPath(U, pen(w, .9 * ink))
    if not her: L.ink.drawPath(curve([q(-12, -13), q(-7, 0), q(-12, 13)]), pen(w, .7))
    J = dict(handF=L.pt(*tF), wrist=L.pt(*wF)); L.restore(); return J
def figure(L, kind, x, y, h, flip=1, pose='stand', tone=None, dens=1.0, t=None, wind=None, handF=None, handB=None,
           dy=0, arm_only=False, ink=1.0, vio=0.0, ground=True, shadow=.35, flat=False, extra=None, turnhead=1, lit=0):
    """Paint one character. h = height in px. Hand targets are in canvas coordinates.
    Returns device-space joints {handF, handB, head, chest, foot}."""
    t = L.t if t is None else t
    P = mix(pose, pose, 0) if not isinstance(pose, dict) else dict(pose)
    s = h / 1000.0; her = kind == 'her'
    C = np.array(tone if tone is not None else (HER if her else HIM), float)
    if vio and tone is None: C = np.maximum(C, vio * C[::-1][[1, 0, 2]] if False else np.array([max(C[0], vio * C[1]), max(C[1], vio * C[0]), 0]))
    dk = 0 if tone is not None else (.05 if her else .10)
    wind = (16 * math.sin(t * 2.1 + (0 if her else 1.3)) + 14) if wind is None else wind
    T1, T2 = (236, 232); A1, A2 = (152, 172)
    pel = V(0, 0); lean = P['lean']
    chest = pel + rot((0, -300), lean); neck = chest + rot((4, -52), lean * 1.1)
    sh = pel + rot((6, -286), lean)
    hipF, hipB = pel + V(10, 6), pel + V(-12, 6)
    def leg(hp, a): k = hp + T1 * limbdir(a[0]); return k, k + T2 * limbdir(a[0] - a[1])
    kF, aF = leg(hipF, P['legF']); kB, aB = leg(hipB, P['legB'])
    drop = max(aF[1], aB[1]) + 20 if ground else 488
    off = V(0, -drop - dy / s)
    pts = dict(pel=pel, chest=chest, neck=neck, sh=sh, hipF=hipF, hipB=hipB, kF=kF, aF=aF, kB=kB, aB=aB)
    pts = {k: v + off for k, v in pts.items()}
    pel, chest, neck, sh, hipF, hipB, kF, aF, kB, aB = [pts[k] for k in ('pel', 'chest', 'neck', 'sh', 'hipF', 'hipB', 'kF', 'aF', 'kB', 'aB')]
    def arm(a, tgt, o):
        s0 = sh + rot((o, 0), lean)
        if tgt is not None:
            q = V((tgt[0] - x) / (s * flip), (tgt[1] - y) / s)
            e, w = ik(s0, q, A1, A2, 1)
        else:
            e = s0 + A1 * limbdir(a[0] + lean * -.4); w = e + A2 * limbdir(a[0] + a[1] + lean * -.4)
        return s0, e, w
    sF, eF, wF = arm(P['armF'], handF, -4 if her else -6); sB, eB, wB = arm(P['armB'], handB, 14)
    def limb(p, ws, n=8): return ribbon(p, ws, n)
    HS = 138.0; hc = neck + rot((10, -80), lean * .5 + P['head'])
    hrot = lean * .35 + P['head']
    M = skia.Matrix(); M.setRotate(hrot); M.postScale(HS, HS) if False else None
    M = skia.Matrix().setScale(HS * turnhead, HS); M.postRotate(hrot); M.postTranslate(*map(float, hc))
    head = head_path(); head.transform(M); cap = hair_cap(kind); cap.transform(M)
    # torso
    b = 1.0 if her else 1.13
    def tp(px, py): return pel + rot((px, py), lean)
    torso = curve([neck + V(-16, -22), tp(-52 * b, -306), tp(-70 * b, -262), tp(-50 * b, -170 if her else -160), tp(-58 * b, -40), tp(-60 * b, 18),
                   tp(56 * b, 18), tp(50 * b, -50), tp(44 * b, -165), tp(66 * b, -232), tp(50 * b, -302), neck + V(20, -22)], True)
    legW = [36, 27, 24, 15, 12] if her else [42, 34, 30, 23, 21]
    def legp(hp, k, a): return limb([hp, lerp(hp, k, .55), k, lerp(k, a, .45) + V(-7, 0), a], legW)
    def foot(a, k):
        d = (a - k); fa = math.degrees(math.atan2(d[1], d[0])) - 90; fa = clamp(fa * .55, -14, 40)
        q = [(-15, -14), (14, -16), (40, 6), (66, 14), (64, 21), (-14, 21)] if not her else [(-12, -14), (11, -14), (34, 6), (56, 17), (54, 21), (6, 15), (-9, 15), (-12, 21), (-15, 20)]
        return poly([a + rot(v, fa) for v in q])
    lF, lB = legp(hipF, kF, aF), legp(hipB, kB, aB); fF, fB = foot(aF, kF), foot(aB, kB)
    aw = [23, 18, 14, 9.5] if her else [28, 23, 18, 12]
    def armp(p): return limb([p[0], lerp(p[0], p[1], .6), p[1], p[2]], aw)
    def hand(e, w):
        d = w - e; d = d / (np.hypot(*d) + 1e-6); n_ = V(-d[1], d[0]); z = 1.0 if her else 1.15
        q = [(-8, -9), (14, -12), (34, -9), (52, -3), (50, 4), (30, 9), (20, 16), (8, 12), (-8, 9)]
        return curve([w + (d * u + n_ * v_) * z for u, v_ in q], True), w + d * 40 * z
    aFp, aBp = armp((sF, eF, wF)), armp((sB, eB, wB)); hF, tF = hand(eF, wF); hB, tB = hand(eB, wB)
    # garment
    sway = lambda i: 9 * math.sin(t * 2.7 + i * 1.7)
    if her:
        lk = .38 if STYLE == 1 else -.02; sh1, sh2 = lerp(kF, aF, lk), lerp(kB, aB, lk); fr, bk = (sh1, sh2) if sh1[0] > sh2[0] else (sh2, sh1)
        hy = max(fr[1], bk[1]); hf = V(fr[0] + 48, lerp(fr[1], hy, .4) + 6); hb = V(bk[0] - 60 - wind, lerp(bk[1], hy, .4) - abs(wind) * .15)
        hem = [lerp(hf, hb, u) + V(sway(i), 14 * math.sin(i * 2.2 + t * 2) + 12 * math.sin(math.pi * u)) for i, u in enumerate(np.linspace(0, 1, 7))]
        gar = curve([tp(44, -165), tp(56, -40), lerp(tp(60, 0), hf, .5) + V(12, 0)] + hem +
                    [lerp(tp(-62, 0), hb, .5) + V(-14 - wind * .25, 0), tp(-60, -40), tp(-48, -168)], True)
    else:
        lk = .98 if STYLE == 1 else .34; q1, q2 = lerp(hipF, kF, lk), lerp(hipB, kB, lk); fr, bk = (q1, q2) if q1[0] > q2[0] else (q2, q1)
        ws = wind if STYLE == 1 else wind * .15
        hf = fr + V(50, 0); hb = bk + V(-62 - ws * 1.1, 6 - abs(ws) * .3)
        mid = lerp(hf, hb, .5) + V(0, -34)
        gar = curve([tp(52, -170), tp(62, -30), lerp(tp(62, 0), hf, .6) + V(8, 0), hf + V(sway(0) * .4, 8), hf + V(-26, 16), mid,
                     hb + V(30, 14), hb + V(sway(2), 4), lerp(tp(-68, 0), hb, .55) + V(-10, 0), tp(-66, -40), tp(-56, -170)], True)
    # long hair
    hairs = []
    if her and STYLE == 1:
        tw = 1 if turnhead > 0 else -1; r0 = hc + rot((-34 * tw, 10), hrot); wh = wind if tw > 0 else -14 - wind * .15
        for i, (o, ln, w0) in enumerate([(-10, 235, 26), (8, 262, 24), (22, 205, 20)]):
            p = [r0 + rot((o * .6, -20), hrot)]
            for j in range(1, 5):
                u = j / 4
                p.append(r0 + V(-14 * u * tw - o * .5 - wh * 2.4 * u ** 1.4 + 9 * math.sin(t * 2.4 - j * 1.1 + i), ln * u * (1 - min(.45, abs(wh) / 260) * u)))
            hairs.append(ribbon(p, [w0, w0 * 1.15, w0 * .9, w0 * .55, 2], 7))
    scarf = None
    if STYLE == 2 and not her:                            # the hood, thrown back
        scarf = curve([neck + V(24, 0), neck + V(-8, -22), neck + V(-52, -34), neck + V(-88, 2), neck + V(-80, 52), neck + V(-34, 66), neck + V(18, 34)], True)
    elif STYLE == 1 and not her:
        n0 = neck + V(-14, 6)
        scarf = ribbon([n0] + [n0 + V(-8 - 5 * j - wind * .30 * j ** 1.25 + 5 * math.sin(t * 3 - j), 36 * j * (1 - min(.4, abs(wind) / 150)) + 5 * math.sin(t * 2.6 - j * 1.2)) for j in range(1, 5)], [15, 15, 17, 19, 17], 6)
    if arm_only:
        return _arm(L, x, y, s, flip, aFp, hF, C, dens, dk, her, tF, eF, wF, ink)
    # ---- paint
    L.save(); L.translate(x, y); L.scale(s * flip, s)
    top, bot = float(hc[1] - 70), 0.0
    def tonefill(a0, a1, dark=0., al=1.):
        a0 *= dens; a1 *= dens
        q = grad((0, top), (30, bot), (*(C[:2] * a0), C[2] * a0 + dark), (*(C[:2] * a1), C[2] * a1 + dark)); q.setAlphaf(al); return q
    if flat: skin = cloth = legs = hairp = tonefill(.95, .75)
    else:
        skin = tonefill(.36 + .4 * L.night, .40 + .4 * L.night, dk * .2); cloth = tonefill(.98, .74, dk); legs = tonefill(.62, .66, dk + (.06 if not her else 0)); hairp = tonefill(.95, .85, dk + .20)
        if her: legs = tonefill(.42, .50, .02 if STYLE == 1 else .30)
    if shadow:
        L.blob(10, 8, 250, 30, *(C[:2] * .5), .16, shadow * .9, c=L.form, hard=.0)
    f = L.form
    f.drawPath(aBp, cloth if not her else skin); f.drawPath(hB, skin)
    for p in hairs[:2]: f.drawPath(p, hairp)
    f.drawPath(lB, legs); f.drawPath(fB, hairp); f.drawPath(lF, legs); f.drawPath(fF, hairp)
    if scarf: f.drawPath(scarf, tonefill(.62, .5, .02))
    f.drawPath(head, skin)
    f.drawPath(torso, cloth); f.drawPath(gar, cloth)
    for p in hairs[2:]: f.drawPath(p, hairp)
    if STYLE == 2 and her: f.drawPath(ribbon([tp(-57, -128), tp(0, -118), tp(50, -128)], [11, 13, 11], 6), tonefill(.55, .5, dk + .30))   # belt
    f.drawPath(cap, hairp)
    f.drawPath(aFp, cloth if not her else tonefill(.50 + .3 * L.night, .46 + .3 * L.night, dk * .3)); f.drawPath(hF, skin)
    if scarf and STYLE == 1:
        f.drawPath(ribbon([neck + V(-24, 4), neck + V(0, 14), neck + V(26, 2)], [13, 16, 12], 6), tonefill(.66, .5, .02))
    # wet hem: pigment runs into the paper
    for i in range(3): L.blob(float(lerp(hb, hf, .2 + .3 * i)[0]), float(hb[1]) + 26 + 16 * (i % 2), 58, 60, *(C[:2] * .55 * dens), 0, .45, c=L.wash)
    # ---- ink
    if True:
        U = skia.Path(torso)
        for q in ([gar, lB, lF, fF, fB, head, cap, aBp, hB] + hairs[:3] + ([scarf] if scarf else [])):
            r_ = skia.Op(U, q, skia.PathOp.kUnion_PathOp); U = r_ if r_ is not None else U
        occlude(L, U, .85 if shadow or not flat else .75); occlude(L, aFp, .85)
        w = 2.1 / s * (.8 + .2 * min(1, h / 900)); I = L.ink; o = 2.5 / s
        I.save(); I.translate(o, -o * .6)
        arm_u = skia.Op(aFp, hF, skia.PathOp.kUnion_PathOp) or aFp
        I.save(); I.clipPath(arm_u, skia.ClipOp.kDifference, True); I.drawPath(U, pen(w, .9 * ink))
        for a in (gar,): I.drawPath(a, pen(w * .7, .4 * ink))
        I.drawPath(cap, pen(w * .7, .5 * ink))
        for k in range(1, 4 if her else 3):                                  # folds
            u = k / (4 if her else 3)
            a_, b_ = lerp(tp(-40, -120), tp(36, -120), u), lerp(hb, hf, u)
            I.drawPath(curve([lerp(a_, b_, .25), lerp(a_, b_, .6) + V(sway(k), 0), lerp(a_, b_, .93)]), pen(w * .6, .38 * ink))
        if not her:
            I.drawPath(curve([neck + V(14, 6), tp(30, -230), tp(18, -140)]), pen(w * .6, .5 * ink))
        I.restore()
        I.drawPath(arm_u, pen(w * .9, .85 * ink))
        if h > 420:
            I.save(); I.concat(M)
            hw = w / HS
            I.drawPath(curve([(.24, -.035), (.29, -.015), (.345, -.035)]), pen(hw * .9, .8 * ink))
            I.drawPath(curve([(.22, -.13), (.30, -.165), (.37, -.145)]), pen(hw * .7, .6 * ink))
            I.drawPath(curve([(.33, .228), (.38, .236), (.42, .232)]), pen(hw * .7, .6 * ink))
            I.restore()
        I.restore()
    if extra: extra(tF, tB, hc)
    J = {k: L.pt(*v) for k, v in dict(handF=tF, handB=tB, head=hc, chest=chest, foot=aF, neck=neck, pel=pel, heart=chest + V(14, 60)).items()}
    L.restore()
    return J

def profile(L, kind, x, y, hh, flip=1, vio=0, wind=20, eye=0.0, dens=1.0, tilt=0, ink=1.0, bust=True, lit=None, tone=None):
    """Large face in profile. hh = head height px. eye: 0 closed, 1 open."""
    t = L.t; her = kind == 'her'; C = np.array(HER if her else HIM, float)
    C = np.array([max(C[0], vio * C[1]), max(C[1], vio * C[0]), 0])
    dk = .02 if her else .08
    if tone is not None: C = np.array(tone, float); dk = float(C[2])
    L.save(); L.translate(x, y); L.rotate(tilt * flip); L.scale(hh * flip, hh)
    f, I = L.form, L.ink; w = 3.0 / hh
    hp = head_path()
    sg = grad((.5, 0), (-.5, .2), (*(C[:2] * .30 * dens), dk * .3), (*(C[:2] * .62 * dens), dk))
    if bust:
        B = curve([(.06, .55), (.10, .80), (.36, .98), (.66, 1.25), (.80, 1.8), (-.95, 1.8), (-.90, 1.25), (-.62, 1.0), (-.30, .84), (-.22, .55)], True, .9)
        f.drawPath(B, grad((0, .6), (0, 1.75), (*(C[:2] * .45 * dens), dk), (*(C[:2] * .95 * dens), dk + .04)))
    f.drawPath(hp, sg)
    f.save(); f.clipPath(hp, skia.ClipOp.kIntersect, True)
    L.blob(.27, .10, .13, .10, *(C[:2] * .55 * dens), 0, .8, c=f, hard=.0)           # cheek
    L.blob(.0, .52, .22, .16, *(C[:2] * .7 * dens), dk, .8, c=f, hard=.1)            # under-jaw shade
    L.blob(.31, -.04, .10, .05, *(C[:2] * .6 * dens), .03, .7, c=f, hard=.0)
    f.restore()
    hc_ = (*(C[:2] * .95 * dens), dk + .22)
    strands = []
    if her and STYLE == 1:
        for i in range(8):
            o = i / 7; x0 = -.12 - .33 * o; y0 = -.05 + .22 * o
            p = [(x0 + .06, y0 - .2), (x0, y0)]
            for j in range(1, 6):
                u = j / 5
                p.append((x0 - .10 * u - wind / 100 * u ** 1.5 * (.7 + .5 * o) + .045 * math.sin(t * 1.9 - j * 1.0 + i * .8), y0 + (1.35 - .35 * o) * u * (1 - min(.5, abs(wind) / 160) * u)))
            r = ribbon(p, [.07, .10, .115, .10, .075, .045, .006], 8); strands.append(r)
            f.drawPath(r, fill(*hc_[:2], hc_[2] * (.75 + .25 * (i % 2)), 1))
            if i % 1 == 0: I.drawPath(curve([(a - .02, b_) for a, b_ in p[1:]]), pen(w * .55, .45 * ink))
    cap = hair_cap(kind); f.drawPath(cap, fill(*hc_))
    if STYLE == 2:                                        # combed strokes inside the hair
        f.save(); f.clipPath(cap, skia.ClipOp.kIntersect, True)
        for i in range(9):
            q = i / 8; r = ribbon([(.30 - .75 * q, -.50 + .10 * q), (-.02 - .42 * q, -.34 + .16 * q), (-.12 - .36 * q, .02 + .05 * q), (-.10 - .38 * q, .46)], [.004, .022, .026, .008], 8)
            f.drawPath(r, fill(*(C[:2] * (.88 if i % 2 else 1) * dens), dk + (.17 if i % 2 else .29)))
        f.restore()
    if not her:
        for i in range(9):
            a = -2.75 + i * .27; p0 = (.0 + .42 * math.cos(a), -.10 + .44 * math.sin(a))
            r = ribbon([p0, (p0[0] + .10 + .02 * math.sin(t * 2 + i), p0[1] - .10), (p0[0] + .20 + .03 * math.sin(t * 2.2 + i), p0[1] - .075)], [.055, .04, .004], 6)
            f.drawPath(r, fill(*hc_)); I.drawPath(r, pen(w * .5, .35 * ink))
        f.drawPath(curve([(-.26, .56), (-.62, .50), (-.86, .72), (-.84, 1.05), (-.40, 1.12), (.02, 1.0), (.16, .80)], True) if STYLE == 2 else curve([(-.30, .62), (-.05, .74), (.16, .60), (.24, .74), (.10, .95), (-.2, .98), (-.40, .82)], True), fill(*(C[:2] * .75 * dens), dk))
    # ink
    for q_ in [hp, cap] + strands + ([B] if bust else []): occlude(L, q_, .35 if q_ is hp or (bust and q_ is B) else 0, .55)
    I.save(); I.translate(.006, -.004)
    I.save()
    for q_ in [cap] + strands: I.clipPath(q_, skia.ClipOp.kDifference, True)     # hair hides ear, neck and hairline
    I.drawPath(curve([(-.10, -.505)] + FACE[1:] + NECKF[:2]), pen(w, .95 * ink))
    I.drawPath(curve([(-.045, .02), (-.085, -.02), (-.075, -.085), (-.02, -.10), (.02, -.05), (-.005, .02), (-.02, .075), (-.05, .06)]), pen(w * .7, .7 * ink))
    I.restore()
    I.drawPath(cap, pen(w * .7, .6 * ink))
    if bust: I.drawPath(curve([(.085, .72), (.12, .82), (.36, .98), (.66, 1.25), (.78, 1.7)]), pen(w * .9, .85 * ink))
    I.drawPath(curve([(.20, -.155), (.275, -.195), (.365, -.17)]), pen(w * 1.5, .75 * ink))
    if eye > .05:
        I.drawPath(curve([(.225, -.045), (.275, -.045 - .055 * eye), (.345, -.05)]), pen(w * 1.2, .95 * ink))
        I.drawPath(curve([(.24, -.03), (.29, -.012), (.34, -.03)]), pen(w * .6, .6 * ink))
        I.drawCircle(.312, -.05, .021 * eye, fill(1, 1, 1, .9 * ink))
    else:
        I.drawPath(curve([(.215, -.055), (.265, -.022), (.345, -.040)]), pen(w * 1.2, .95 * ink))
    for k in range(4):
        q = (.262 + .026 * k, (-.026 - .004 * k) if eye <= .05 else -.085 + .006 * k); d = .02 if eye <= .05 else -.022
        I.drawLine(*q, q[0] + .018, q[1] + d, pen(w * .6, .8 * ink))
    I.drawPath(curve([(.325, .230), (.38, .236), (.42, .232)]), pen(w * .8, .85 * ink))
    I.drawPath(curve([(.40, .118), (.42, .098), (.445, .112)]), pen(w * .6, .6 * ink))
    I.drawPath(curve([(-.04, .30), (.05, .37), (.20, .418)]), pen(w * .5, .4 * ink))
    I.restore()
    J = dict(lips=L.pt(.44, .235), brow=L.pt(.40, -.18), chest=L.pt(.1, 1.3), eye=L.pt(.3, -.04), neck=L.pt(.0, .75), nape=L.pt(-.25, .62))
    L.restore(); return J

# ------------------------------------------------------------- motifs
def heart_path(x, y, r):
    q = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        q.append((x + r * .0625 * 16 * math.sin(a) ** 3, y - r * .0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    return curve(q, True)
def petal(x, y, ang, ln, wd, curl=0.0):
    pts = [(0, 0), (wd * .55, -ln * .30), (wd * .62, -ln * .66), (wd * .25, -ln * .95), (0, -ln * (1.0 - .06)), (-wd * .22, -ln * .97),
           (-wd * .60, -ln * .68), (-wd * .52, -ln * .30)]
    pts = [(px + curl * ln * .5 * (py / ln) ** 2, py * (1 - .25 * abs(curl))) for px, py in pts]
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    return curve([(x + px * c - py * s, y + px * s + py * c) for px, py in pts], True), (x + math.sin(a) * ln * .8, y - math.cos(a) * ln * .8)
def flower(L, x, y, size, bloom, wilt, base=None, cw=(1, 0), cc=(0, 1), stem=True, spin=0, petals=(5, 7, 9), leaves=True):
    """bloom 0..1 opens, wilt 0..1 droops, drains toward cold and sheds"""
    t = L.t; f, I = L.form, L.ink
    base = base or (x, y + size * 3)
    hx = x + wilt * size * 1.05; hy = y + wilt * size * 1.35
    if stem:
        g = max(bloom, .02); top = (lerp(base[0], hx, smooth(g, 0, .5)), lerp(base[1], hy, smooth(g, 0, .5)))
        m1 = (base[0] + size * .12 * math.sin(t), lerp(base[1], y, .45 * smooth(g, 0, .5)))
        m2 = (x + wilt * size * .35 - size * .1, lerp(base[1], y - wilt * size * .10, .92 * smooth(g, 0, .5)))
        st = [base, m1, m2, top]
        f.drawPath(ribbon(st, [size * .055, size * .045, size * .038, size * .03], 14), fill(.25 * (1 - wilt), .62, .22))
        C = spline(st, 14); I.drawPath(curve(C[::3] + np.array([size * .05, 0])), pen(2, .8))
        if leaves and g > .25:
            for u, sg in ((.35, 1), (.55, -1)):
                p = C[int(u * (len(C) - 1))]; k = smooth(g, .25, .7)
                lf, _ = petal(p[0], p[1], sg * (52 + 70 * wilt), size * .85 * k, size * .38 * k, .3 * sg)
                f.drawPath(lf, fill(.18 * (1 - wilt), .55 - .1 * wilt, .15 + .2 * wilt)); I.drawPath(lf, pen(1.8, .7))
                I.drawLine(float(p[0]), float(p[1]), *map(float, _), pen(1.4, .5))
        hx, hy = top
    k = smooth(bloom, .35, 1.0)
    if k <= 0: return (hx, hy)
    g = rng(3); tilt = wilt * 125
    f.save(); I.save()
    for c in (f, I): c.translate(hx, hy); c.rotate(tilt + spin); c.scale(1, 1 - .22 * wilt)
    for ring, n in enumerate(petals[::-1]):
        rr = ring / max(1, len(petals) - 1)                                  # 0 outer, 1 inner
        op = smooth(k, .12 * (1 - rr), .75 + .25 * (1 - rr)); ln = size * lerp(1.12, .52, rr) * (.35 + .65 * op); 
        for i in range(n):
            fallen = wilt > .25 + .7 * g.random() and rr < .8
            if fallen: continue
            a = (360 * i / n + 21 * ring + g.uniform(-5, 5)); a = ((a + 180) % 360) - 180
            a = a * (.18 + .82 * op) * (1 - .35 * wilt) + 4 * math.sin(t * 1.6 + i)
            p, tip = petal(0, 0, a, ln * (1 - .18 * wilt), ln * lerp(.62, .72, rr) * (.4 + .6 * op) * (1 - .45 * wilt), .25 * math.sin(i * 2.1) + .6 * wilt)
            v = .55 + .40 * rr + g.uniform(-.1, .1); w_ = clamp(wilt * 1.25)
            wa, wb = (1 - w_) ** 1.8, w_ ** 1.8; r_ = v * (cw[0] * wa + cc[0] * wb); b_ = v * (cw[1] * wa + cc[1] * wb); dk_ = .30 * math.sin(math.pi * w_)
            q = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(0, 0), max(ln, 1.),
                 [col(min(1, r_ * 1.5), min(1, b_ * 1.5), .12 + .16 * w_).toColor(), col(r_ * .8, b_ * .8, .10 * w_ + dk_).toColor(), col(r_, b_, .02 + .12 * w_ + dk_).toColor()], [0, .55, 1]))
            f.drawPath(p, q); I.save(); I.drawPath(p, pen(1.9, .72)); 
            I.drawPath(curve([(0, 0), (tip[0] * .5 + 3, tip[1] * .5), tip]), pen(1.1, .32)); I.restore()
    for i in range(9):
        a = i * 40 + 10; q = (math.cos(a) * size * .09 * k, math.sin(a) * size * .09 * k)
        f.drawCircle(*q, size * .035, fill(.7, .2 * wilt, .35))
        I.drawCircle(*q, size * .035, pen(1.2, .7))
    f.restore(); I.restore()
    return (hx, hy)
def loose_petals(L, seed, n, x, y, spread, t, c=(.7, 0, .02), size=34, vy=170, up=False, a=1):
    g = rng(seed)
    for i in range(n):
        t0 = g.uniform(0, 1.0); q = max(0., t - t0 * .9); px = x + g.uniform(-1, 1) * spread * .5 + math.sin(q * 2 + i) * 60 + g.uniform(-90, 90) * q
        py = y + g.uniform(-.4, .4) * spread * .5 + (vy * q * g.uniform(.7, 1.3)) * (-1 if up else 1)
        if t < t0 * .9: continue
        p, _ = petal(px, py, g.uniform(0, 360) + 90 * q * g.uniform(-1, 1), size * g.uniform(.7, 1.2), size * .6 * abs(math.cos(q * 2.2 + i)) + 4, .3)
        L.form.drawPath(p, fill(*c, a)); L.ink.drawPath(p, pen(1.4, .6 * a))
_FONT = None
def letter_path(ch, s):
    """outline of one letter, centred on 0,0, cap height = s"""
    global _FONT
    if _FONT is None:
        import os
        _FONT = skia.Typeface.MakeFromFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'cormorant-garamond-latin-600-italic.woff')); assert _FONT, 'font not found'
    ft = skia.Font(_FONT, s / .63); p = ft.getPath(ft.unicharToGlyph(ord(ch))); b = p.getBounds()
    p.offset(-b.centerX(), -b.centerY()); return p
def glyph(seed, s=1.0):
    """an invented, unreadable luminous letterform: a few calligraphic strokes"""
    g = rng(seed); out = []
    a = g.uniform(-.25, .25)
    k = seed % 5
    base = {0: [[(-.45, .25), (-.2, -.45), (.12, -.5), (.1, 0), (-.25, .1), (-.1, .5), (.45, .35)], [(.3, -.62), (.42, -.5)]],
            1: [[(.42, -.35), (0, -.6), (-.38, -.2), (-.05, .1), (.32, -.12), (.05, -.3), (-.12, .2), (.1, .62)]],
            2: [[(-.1, -.7), (.15, -.2), (-.35, .1), (-.2, .45), (.25, .35), (.3, -.05), (-.05, 0)], [(.35, -.45), (.5, -.3)]],
            3: [[(-.5, 0), (-.25, -.35), (0, 0), (.25, .35), (.5, 0), (.25, -.35), (0, 0), (-.2, .5)], [(0, -.62), (.03, -.5)]],
            4: [[(.1, .7), (-.1, .1), (.3, -.3), (.05, -.62), (-.3, -.35), (.02, -.1), (.42, .12)], [(-.4, .3), (-.2, .42), (-.35, .55)]]}[k]
    for st in base:
        q = [(x + g.uniform(-.06, .06), y + g.uniform(-.06, .06)) for x, y in st]
        q = [((x + a * y) * s, y * s) for x, y in q]
        ws = [.018, .05, .036, .055, .012] if len(q) > 2 else [.04, .04]
        out.append(ribbon(q, [w * s for w in ws], 10))
    return out
def draw_glyph(L, seed, x, y, s, ang=0, c=(1, .82, .6), a=1.0, form=None, core=True):
    G = L.glow; G.save(); G.translate(x, y); G.rotate(ang)
    if form: L.form.save(); L.form.translate(x, y); L.form.rotate(ang)
    if core: L.ink.save(); L.ink.translate(x, y); L.ink.rotate(ang)
    for p in glyph(seed, s):
        G.drawPath(p, light(*c, .55 * a, s * .22)); G.drawPath(p, light(*c, .6 * a, s * .07)); G.drawPath(p, light(1, .97, .92, .95 * a))
        if form: L.form.drawPath(p, fill(*form, a))
        if core: L.ink.drawPath(p, pen(1.2, .7 * a))
    G.restore()
    if form: L.form.restore()
    if core: L.ink.restore()
