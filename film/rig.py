"""Characters and props: the hooded silhouette, the ice, hands, mother, crowd, smoke."""
from engine import *

# ------------------------------------------------------------------ ice
def ice(g, x, y, s, melt=0., crack=0., t=0., core=0., cavity=True, rot=0., seed=1, drips=True, beat=0., pain=0.):
    """Block of ice. melt 0..1 shrinks and rounds it; core = ember alive inside; crack 0..1."""
    with g.at(x, y, 1, rot):
        if cavity:
            c = smooth([(-s * .98, -s * .9), (0, -s * 1.12), (s * .98, -s * .9), (s * 1.06, s * .1), (s * .72, s * 1.0), (0, s * 1.2), (-s * .72, s * 1.0), (-s * 1.06, s * .1)])
            g.fill(c, 0, 0, 0, g.st(RAYS, 0, 90, rough=.5, ln=30), grad=('rad', (0, 0), s * 1.25, [.0, .0, .34], [0, .55, 1]), cool=.8) if False else \
            g.fill(c, 0, .9, 0, g.st(RAYS, 0, 90, rough=.5, ln=30), grad=('rad', (0, 0), s * 1.25, [.0, .0, .42], [0, .55, 1]))
            g.line(c, max(1.6, s * .035), .9, .5)
            g.light(circ(0, 0, s * 1.5), cool=.9, grad=('rad', (0, 0), s * 1.5, [.30 * (1 - melt * .5) + .2 * beat, 0]))
        k = 1 - .52 * melt; q = s * .74 * k
        j = lambda i, a=.12: (rnd(seed, i) - .5) * 2 * a * q * (1 - melt * .7)
        top = [(-q * .92 + j(1), -q * .52 + j(2)), (-q * .06 + j(3), -q * .98 + j(4)), (q * .95 + j(5), -q * .56 + j(6)), (q * .10 + j(7), -q * .16 + j(8))]
        lo = [(-q * .84 + j(9), q * .55 + j(10)), (q * .06 + j(11), q * 1.02 + j(12)), (q * .88 + j(13), q * .50 + j(14))]
        sq = 1 + .12 * melt
        fix = lambda p: (p[0] * sq, p[1] / sq)
        top = [fix(p) for p in top]; lo = [fix(p) for p in lo]
        outl = [top[0], top[1], top[2], lo[2], lo[1], lo[0]]
        blob = smooth(outl, k=1.0 + .1 * melt) if melt > .3 else P(*outl)
        per = max(5, s * .085)
        g.save(); g.clip(blob)
        g.fill(blob, .4, .9, 0, g.st(LIN, -90 + 60, per))
        g.fill(P(top[0], top[1], top[2], top[3]), 0, .8, 0, g.st(LIN, -90 + 20, per), grad=('lin', top[0], top[2], [1., .78]))
        g.fill(P(top[0], top[3], lo[1], lo[0]), 0, .9, 0, g.st(LIN, -90 + 78, per), grad=('lin', top[0], lo[1], [.74, .30]))
        g.fill(P(top[3], top[2], lo[2], lo[1]), 0, .95, 0, g.st(LIN, -90 + -52, per), grad=('lin', top[3], lo[2], [.46, .12]))
        w = max(1.5, s * .028)
        for a, b in ((top[0], top[3]), (top[3], top[2]), (top[3], lo[1])): g.poly([a, b], w * (1 - .6 * melt), 1, .3)
        for i in range(4):   # trapped facets
            a = (lerp(-q * .6, q * .5, rnd(seed, i, 3)), lerp(-q * .2, q * .7, rnd(seed, i, 4)))
            g.poly([a, (a[0] + q * .22, a[1] - q * .3), (a[0] + q * .1, a[1] + q * .16)], w * .6, .9, .6)
        if core > 0:
            g.light(circ(0, q * .1, q * 1.3), ember=1, grad=('rad', (0, q * .1), q * 1.3, [core, core * .55, 0], [0, .4, 1]))
        if pain > 0:
            g.light(circ(0, 0, q * 1.6), ember=1, grad=('rad', (0, 0), q * 1.6, [pain, pain * .4, 0], [0, .45, 1]))
        if crack > 0:
            for i in range(7):
                if i / 7 > crack: break
                a = i * .9 + rnd(seed, i, 8) * .8; L = q * 1.5 * min(1, (crack - i / 7) * 5)
                p = [(j(20), j(21))]
                for m in range(1, 6):
                    r = L * m / 5; aa = a + (rnd(seed, i, m, 5) - .5) * .7
                    p.append((math.cos(aa) * r, math.sin(aa) * r))
                g.poly(p, s * .07, 0, 0); g.poly(p, s * .022, 1, .2, core * .9 if core else 0)
        g.restore()
        g.line(blob, max(2, s * .04), 1, .35)
        if drips:
            for i, dx in enumerate((-.45, .1, .5)):
                ph = (t * .32 + i * .37) % 1; yy = q * (.62 + (.35 if i == 1 else 0))
                r = s * .045 * (.6 + melt)
                g.fill(circ(dx * q, yy + ein(ph, 2) * s * 1.1, r * .8, r * 1.35), .95 * (1 - ph ** 4), .7)
                g.poly([(dx * q, yy - r), (dx * q, yy + r * 2 * (1 - ph))], r, .95, .7)

LEG = 104
# ------------------------------------------------------------------ the silhouette, facing us
def hood_shape(w=1.0):
    return smooth([(-66 * w, -462), (-88 * w, -530), (-74 * w, -598), (-34 * w, -646), (4 * w, -660), (42 * w, -642), (77 * w, -594), (88 * w, -528), (66 * w, -462), (0, -440)])

def hero(g, t=0., melt=0., arms=None, lean=0., legs=True, back=False, rim=1., lx=-1, ly=-.5, detail=1, crack=0., core=0., pain=0., beat=0.,
         breathe=1., icev=True, step=None, walk=0., outc=1., ember=0., head=0, crouch=0.):
    """feet at 0,0 – about 660 units tall.  arms: ((elbow),(wrist)) for left,right."""
    br = 3 * math.sin(t * 1.6) * breathe
    la, ra = arms or (((-128, -318), (-120, -214)), ((128, -318), (120, -214)))
    per = 9 if detail else 11
    g.save(); g.tr(0, -LEG + crouch)
    if legs:
        s1 = math.sin(walk * math.pi) if step is not None else 0
        up = lambda s: max(0, s) * 34
        L = limb([(-44, -236), (-50 - 4 * s1, -78 - up(s1) * .6), (-50, LEG - 18 - up(s1))], [78, 60, 44])
        R = limb([(44, -236), (50 - 4 * s1, -78 - up(-s1) * .6), (50, LEG - 18 - up(-s1))], [78, 60, 44])
        if crouch > 4:
            fy = LEG - 18 - crouch
            for q in (0, 1):
                sx = q * 2 - 1; kn, an = ik((sx * 44, -236), (sx * (50 + crouch * .22), fy), 160, 162, sx)
                kn = (kn[0] * .72 + sx * 50 * .28, kn[1]); pth = limb([(sx * 44, -236), kn, an], [80, 64, 44])
                if q: R = pth
                else: L = pth
        for p, x, u in ((L, -54 - crouch * .22, up(s1) - LEG + crouch), (R, 54 + crouch * .22, up(-s1) - LEG + crouch)):
            f = smooth([(x - 34, -2 - u), (x - 32, -26 - u), (x, -42 - u), (x + 32, -26 - u), (x + 34, -2 - u), (x, 4 - u)], k=.8)
            g.body(union(p, f), rim=rim * .7, lx=lx, ly=ly, rw=26, ang=82, per=per, out=3, outt=outc, ember=ember)
    # arms behind torso edge
    armp = []
    for (e, w), sx in ((la, -1), (ra, 1)):
        a = limb([(sx * 88, -404 + br), e, w], [70, 58, 46]); 
        dx, dy = w[0] - e[0], w[1] - e[1]; d = math.hypot(dx, dy) or 1
        hnd = smooth([(w[0] - dy / d * 17, w[1] + dx / d * 17), (w[0] - dy / d * 21 + dx / d * 28, w[1] + dx / d * 21 + dy / d * 28),
                      (w[0] + dx / d * 58, w[1] + dy / d * 58), (w[0] + dy / d * 21 + dx / d * 28, w[1] - dx / d * 21 + dy / d * 28), (w[0] + dy / d * 17, w[1] - dx / d * 17)])
        armp.append((a, hnd, e, w, (dx / d, dy / d)))
    torso = smooth([(-52, -470 + br), (-104, -434 + br), (-116, -380), (-100, -290), (-97, -214), (-60, -204), (0, -201), (60, -204), (97, -214), (100, -290), (116, -380), (104, -434 + br), (52, -470 + br)], k=.9)
    def arm(i):
        a, h, e, w, (ux, uy) = armp[i]
        g.body(h, rim=rim, lx=lx, ly=ly, rw=14, per=6, out=2.6, outt=outc, ember=ember)
        g.body(a, rim=rim, lx=lx, ly=ly, rw=30, ang=(20 if i == 0 else -20) + 0, per=per, out=3, outt=outc, ember=ember)
        n = (-uy, ux)
        for k in (4, 13): g.poly([(w[0] - ux * k + n[0] * 21, w[1] - uy * k + n[1] * 21), (w[0] - ux * k - n[0] * 21, w[1] - uy * k - n[1] * 21)], 2.2, .8, .4)
        g.poly([(e[0] + n[0] * 20, e[1] + n[1] * 20), (e[0] + n[0] * 2, e[1] + n[1] * 2 + 6), (e[0] - n[0] * 8, e[1] - n[1] * 8 + 2)], 2.2, .8, .4)
    front = [i for i in (0, 1) if abs(armp[i][3][0]) < 90 or armp[i][3][1] < -400]
    for i in (0, 1):
        if i not in front: arm(i)
    g.body(torso, rim=rim, lx=lx, ly=ly, rw=70, ang=74, per=per, outt=outc, ember=ember)
    if detail:
        g.line(smooth([(-97, -232), (-50, -223), (0, -220), (50, -223), (97, -232)], False), 2.4, .85, .4)
        for i in range(17):
            x = -88 + i * 11; g.poly([(x, -226 + abs(x) * -.05), (x, -208 - abs(x) * .05)], 1.8, .6, .5)
        if not back:
            g.line(P((-54, -238), (-66, -272), (-40, -302), (40, -302), (66, -272), (54, -238), close=False), 2.4, .7, .5)
        for sx in (-1, 1):    # folds
            g.line(smooth([(sx * 90, -392), (sx * 74, -350), (sx * 80, -310)], False), 2.2, .6, .5)
            g.line(smooth([(sx * 84, -290), (sx * 60, -262), (sx * 66, -246)], False), 2, .5, .5)
    if icev and not back:
        ice(g, 0, -362 + br * .6, 44, melt, crack, t, core, beat=beat, pain=pain)
    if back:
        g.line(smooth([(-3, -430), (4, -360), (-2, -300), (0, -236)], False), 2.2, .55, .5)
    # hood
    with g.at(0, br + head * 6 - 446, .84, lean):
        g.tr(0, 446)
        hd = hood_shape()
        g.body(hd, rim=rim, lx=lx, ly=ly, rw=44, ang=58 if not back else 96, per=per, outt=outc, ember=ember)
        if back:
            g.line(smooth([(0, -656), (6, -590), (2, -520), (0, -452)], False), 2.4, .8, .4)
            for sx in (-1, 1): g.line(smooth([(sx * 58, -470), (sx * 40, -500), (sx * 14, -512)], False), 2.2, .7, .4)
            g.line(smooth([(-74, -468), (0, -432), (74, -468)], False), 3, .9, .4)
        else:
            f = smooth([(-46, -486), (-56, -542), (-40, -600), (0, -622), (40, -600), (56, -542), (46, -486), (0, -460)])
            g.fill(f, 0, .6, 0, g.st(RING, 0, 9, o=(0, -540)), grad=('rad', (0, -540), 90, [0, 0, .28], [0, .62, 1]))
            g.line(f, 3, 1, .35, grad=('lin', (-50, -560), (50, -520), [1, .6]))
            for i in range(9):          # stitches of the hood hem
                a = -2.7 + i * .29
                c, s_ = math.cos(a), math.sin(a); g.poly([(c * 60, -546 + s_ * 78), (c * 66, -546 + s_ * 86)], 1.8, .7, .5)
            for sx in (-1, 1):          # drawstrings
                sw = 3 * math.sin(t * 1.3 + sx)
                g.line(smooth([(sx * 24, -456), (sx * 27 + sw * .3, -436), (sx * 25 + sw, -416)], False), 3, .95, .3)
    for i in front: arm(i)
    g.restore()

# ------------------------------------------------------------------ side view with IK legs
def ik(a, b, l1, l2, bend=1):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(math.hypot(dx, dy), l1 + l2 - .5); d = max(d, abs(l1 - l2) + 1)
    A = math.atan2(dy, dx); c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    th = A - bend * math.acos(c); k = (a[0] + math.cos(th) * l1, a[1] + math.sin(th) * l1)
    return k, (a[0] + math.cos(A) * d, a[1] + math.sin(A) * d)
def foot(ph, run):
    """ankle path relative to hip x, 0 = ground"""
    ph %= 1; st = .36 if run else .6; r = 165 if run else 92
    if ph < st: q = ph / st; return lerp(r, -r, q), 0, lerp(-8, 14, q)
    q = (ph - st) / (1 - st); lift = 120 if run else 34
    return lerp(-r, r, ease(q)), -math.sin(q * math.pi) ** .9 * lift * (1.15 - .4 * q), lerp(52 if run else 30, -12, q)
def side(g, ph=0., run=False, rim=1., lx=-1, ly=-.6, hero_=True, melt=0., detail=1, tone=0., cool=.5, reach=0., slump=0., pain=0., t=0, out=3, core=0., ember=0., rw=1., stand=False, hand_at=None, curl=.1):
    """profile facing +x, feet at y=0. 1 cycle = two steps"""
    lean = 17 if run else 5 + slump * 9
    bob = 0 if stand else (-abs(math.sin(ph * 2 * math.pi)) * (22 if run else 8)) + (8 if run else 0) + slump * 6
    hip = (0, (-351 if stand else -338) + bob); L1 = L2 = 166
    a = math.radians(lean); sh = (hip[0] + math.sin(a) * 180, hip[1] - math.cos(a) * 180)
    B = lambda p, r, rr, an, o=out: g.body(p, tone, r, lx, ly, rr * rw, cool, ember, an, 9, o) if detail else (g.fill(p, tone, cool, ember, g.st(LIN, -90 + 0, 9, rough=.6, ln=140)), o and g.line(p, o, .75, cool, ember))
    def leg(o, dim):
        fx, fy, fr = foot(ph + o, run)
        if stand: fx, fy, fr = (26 if o else -22), 0, 0
        k, an = ik(hip, (hip[0] + fx + (10 if run else 0), fy - 22), L1, L2, 1)
        p = limb([hip, k, an], [88, 64, 44])
        f = xf(smooth([(-18, 16), (-22, -12), (8, -20), (44, 0), (58, 14), (20, 20)], k=.8), an[0], an[1], fr)
        B(union(p, f), rim * dim, 26, 80)
    def armf(o, dim):
        s = math.sin((ph + o) * 2 * math.pi); u = math.radians(90 - lean * .4 + s * (52 if run else 24) - reach * 80); 
        e = (sh[0] + math.cos(u) * 104, sh[1] + 22 + math.sin(u) * 104); u2 = u - math.radians(88 if run else 16 + 10 * s)
        w = (e[0] + math.cos(u2) * 92, e[1] + math.sin(u2) * 92)
        if hand_at and o:
            e, w = ik((sh[0], sh[1] + 22), hand_at, 112, 108, -1); an_ = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
            B(xf(hand_path(curl, .7)[0], w[0], w[1], an_, .46), rim * dim, 14, 20)
            B(limb([(sh[0], sh[1] + 22), e, w], [66, 54, 42]), rim * dim, 24, 20); return
        if stand: u = math.radians(94); e = (sh[0] - 6, sh[1] + 126); w = (sh[0] + 8, sh[1] + 216); u2 = u
        B(union(limb([(sh[0], sh[1] + 22), e, w], [66, 54, 40]), circ(w[0] + math.cos(u2) * 18, w[1] + math.sin(u2) * 18, 21)), rim * dim, 24, 20)
    armf(0, .4); leg(.5, .45)
    nx, ny = math.cos(a), math.sin(a)
    q = lambda along, across: (hip[0] + math.sin(a) * along + nx * across, hip[1] - math.cos(a) * along + ny * across)
    torso = smooth([q(-28, -50), q(60, -62), q(140, -70), q(196, -48), q(214, 0), q(190, 44), q(130, 62), q(50, 54), q(-28, 48)])
    hd = smooth([q(168, -58), q(222, -84), q(282, -80), q(326, -46), q(338, 2), q(318, 42), q(284, 62), q(236, 58), q(196, 50), q(170, 10)])
    leg(0, 1)
    B(torso, rim, 60, 74)
    if detail:
        g.poly([q(-10, -52), q(-12, 50)], 2.2, .8, .4)
    if hero_ and melt < 1.01:
        c = q(134, 36)
        ice(g, c[0], c[1], 30, melt, 0, t, core, pain=pain, drips=True)
    with g.at(*q(190, 0), .84, slump * 16):
        x0, y0 = q(190, 0); g.tr(-x0, -y0)
        B(hd, rim, 40, 60)
        if detail:
            f = smooth([q(316, 40), q(292, 64), q(236, 60), q(206, 46), q(230, 26), q(286, 24)])
            g.fill(f, 0, .5); g.line(f, 2.6, .85, .35)
    armf(.5, 1)

# ------------------------------------------------------------------ seated, profile, knees up (faces +x)
def seated(g, t=0, melt=.8, rim=.85, lx=1, ly=-.5, core=0., head=0., arm=0., pain=0.):
    br = 2.5 * math.sin(t * 1.5)
    g.body(limb([(0, -46), (118, -176), (150, -20)], [92, 66, 46]), rim=rim * .5, lx=lx, ly=ly, rw=28, ang=60)
    g.body(smooth([(128, -4), (132, -34), (160, -40), (206, -16), (214, 0)], k=.8), rim=rim * .6, lx=lx, ly=ly, rw=14, per=7)
    torso = smooth([(-52, -4), (-74, -90), (-62, -180 + br), (-20, -232 + br), (34, -214 + br), (52, -150), (46, -70), (40, -4)])
    g.body(torso, rim=rim, lx=lx, ly=ly, rw=56, ang=70)
    ice(g, 24, -146 + br, 28, melt, 0, t, core, pain=pain)
    with g.at(4, -216 + br, .86, 20 + head):
        hd = smooth([(-54, 26), (-78, -34), (-66, -92), (-22, -126), (26, -118), (58, -84), (66, -40), (52, 10), (0, 34)])
        g.body(hd, rim=rim, lx=lx, ly=ly, rw=40, ang=60)
        f = smooth([(44, -90), (66, -46), (52, 6), (28, -4), (22, -50), (28, -82)]); g.fill(f, 0, .5); g.line(f, 2.6, .9, .35)
    g.body(limb([(0, -46), (136, -190), (176, -22)], [96, 68, 48]), rim=rim * .9, lx=lx, ly=ly, rw=34, ang=60)
    g.body(smooth([(154, -4), (156, -36), (186, -42), (236, -16), (244, 0)], k=.8), rim=rim * .8, lx=lx, ly=ly, rw=14, per=7)
    e = (lerp(64, 100, arm), lerp(-126, -190, arm) + br); w = (lerp(150, 214, arm), lerp(-172, -236, arm))
    g.body(union(limb([(-6, -196 + br), e, w], [66, 54, 42]), circ(w[0] + 18, w[1] + 4, 20)), rim=rim, lx=lx, ly=ly, rw=26, ang=20)

# ------------------------------------------------------------------ big hand, fingers toward +x, wrist at origin
def hand_path(curl=0., spread=1., thumb=1., grip=0.):
    pal = smooth([(-10, -40), (40, -50), (98, -54), (134, -46), (142, 0), (132, 46), (80, 54), (20, 44), (-10, 38)])
    parts = [pal]; fing = []
    for i, (by, L, w, sp) in enumerate(((-36, 104, 29, -9), (-12, 120, 30, -2), (13, 112, 29, 5), (36, 88, 25, 13))):
        a = math.radians(sp * spread); p = (124 - abs(i - 1.3) * 5, by); pts = [p]; ws = [w * 1.05]
        for f, k in ((.44, .5), (.31, .9), (.25, 1.0)):
            a += math.radians(curl * (32 + i * 5) * k); r = L * f * (1 - .25 * grip)
            p = (p[0] + math.cos(a) * r, p[1] + math.sin(a) * r); pts.append(p); ws.append(w * (1 - .1 * len(ws)))
        fing.append(pts); parts.append(limb(pts, ws))
    a = math.radians(-46 * thumb + curl * 34); p = (34, -34); pts = [p]; ws = [44]
    for r, k in ((52, 0), (44, 16), (34, 12)):
        a += math.radians(k * (1 + curl)); p = (p[0] + math.cos(a) * r, p[1] + math.sin(a) * r); pts.append(p); ws.append((40, 32, 25)[len(ws) - 1])
    parts.append(limb(pts, ws)); fing.append(pts)
    return union(*parts), fing, pts
def hand(g, curl=0., spread=1., thumb=1., rim=.9, lx=-.3, ly=-1, cool=.5, ember=0., sleeve=True, base=0., slen=520, per=9, st=None, grip=0., sleeve_ember=None):
    se = ember if sleeve_ember is None else sleeve_ember
    if sleeve:
        s = smooth([(8, -54), (-10, -62), (-110, -78), (-slen * .6, -98), (-slen, -108), (-slen, 118), (-slen * .6, 96), (-110, 72), (-10, 58), (8, 50)], k=.8)
        g.body(s, base, rim, lx, ly, 70, cool, se, 100, per + 2, 4)
        for i in range(8): g.poly([(-30, -52 + i * 15), (2, -46 + i * 13)], 2.6, .75, cool, se)
        g.line(smooth([(-34, -66), (-40, 0), (-34, 64)], False), 3, .9, cool * .8, se)
        for k in (-150, -260, -390):
            g.line(smooth([(k, -82), (k + 26, -30), (k + 4, 18)], False), 3, .7, cool, se)
    p, fing, th = hand_path(curl, spread, thumb, grip)
    g.body(p, base, rim, lx, ly, 46, cool, ember, 22, per, 4, st=st)
    for f in fing[:4]:
        for q in (1, 2):
            a, b = f[q], f[q - 1]; dx, dy = a[0] - b[0], a[1] - b[1]; d = math.hypot(dx, dy) or 1
            g.line(smooth([(a[0] - dy / d * 8, a[1] + dx / d * 8), (a[0] + dx / d * 3, a[1] + dy / d * 3), (a[0] + dy / d * 8, a[1] - dx / d * 8)], False), 2.4, .8, cool, ember)
    g.line(smooth([(40, -18), (84, -8), (112, 24)], False), 2.4, .6, cool, ember)
    return fing

# ------------------------------------------------------------------ mother (ember smoke/light body)
def mother_path(t=0, arm=1.):
    sw = 8 * math.sin(t * .9)
    head = smooth([(-10, -742), (-44, -716), (-50, -668), (-30, -628), (4, -616), (36, -634), (48, -676), (38, -722)])
    bun = smooth([(-20, -738), (-58, -762), (-84, -730), (-74, -690), (-44, -684)])
    dress = smooth([(-14, -632), (-64, -590), (-104, -520), (-96, -430), (-74, -370), (-96, -250), (-132, -120), (-158 + sw, 10), (-60, 34), (40, 24), (150 + sw, 14),
                    (128, -120), (96, -250), (74, -370), (90, -440), (88, -530), (52, -592), (16, -630)])
    a1 = limb([(72, -560), (150, -470), (232 + sw * .5, -430 - 40 * arm)], [58, 44, 32])
    h = xf(hand_path(.12, .8)[0], 232 + sw * .5, -430 - 40 * arm, -24, .3)
    a2 = limb([(-78, -556), (-118, -450), (-30, -398)], [58, 46, 34])
    return union(head, bun, dress, a1, h, a2)
def mother(g, t=0, a=1., arm=1., per=10):
    p = mother_path(t, arm)
    g.fill(p, 0, 0, 1, g.st(LIN, -90 + 84, per, warp=5, rough=.35, ln=120), grad=('lin', (0, -760), (0, 40), [.95 * a, .9 * a, .62 * a, .2 * a], [0, .35, .7, 1]))
    g.line(smooth([(-92, -500), (-20, -430), (70, -470)], False), 4, 0); g.line(smooth([(-70, -372), (0, -352), (72, -372)], False), 4, 0)
    for x in (-60, -10, 44): g.line(smooth([(x * .5, -340), (x, -200), (x * 1.6, -20)], False), 3.4, 0)
    g.line(smooth([(-46, -690), (-10, -706), (30, -690)], False), 3, 0)

# ------------------------------------------------------------------ smoke
def plume(g, x, y, h, w, t, a=1., seed=0, blur=9, strands=3, sway=1.):
    for s in range(strands):
        pts, ws = [], []
        for i in range(11):
            u = i / 10
            pts.append((x + (nz(u * 2.4 - t * .55 + s * 9, seed) * w * (.15 + u) + (s - strands / 2 + .5) * w * .35 * u) * sway, y - h * u))
            ws.append((10 + w * .55 * math.sin(u * math.pi) ** .8 * (.5 + .5 * rnd(s, seed, 2))) * (1 - .25 * u))
        g.smoke(ribbon(pts, ws), a, blur, grad=('lin', (x, y), (x, y - h), [1, .95, .75, 0], [0, .3, .7, 1]))

def kid(g, x, y, s, arm=0, a=1., kite=None, blur=2.5):
    """little smoke figure"""
    with g.at(x, y, s):
        p = union(circ(0, -196, 34), smooth([(-34, -160), (0, -172), (34, -160), (46, -60), (0, -50), (-46, -60)]),
                  limb([(-16, -62), (-20, 0)], [28, 20]), limb([(16, -62), (22, 0)], [28, 20]),
                  limb([(28, -144), (62, -150 - 40 * arm), (82, -160 - 90 * arm)], [24, 20, 16]), limb([(-28, -144), (-56, -104), (-52, -66)], [24, 20, 16]))
        g.smoke(p, a, blur / s * .6)
def adult(g, x, y, s, a=1., skirt=True, flip=1, blur=2.5):
    with g.at(x, y, s * flip, 0, s):
        b = smooth([(-26, -330), (-58, -300), (-60, -220), (-46, -180), (-84 if skirt else -44, -40), (-80 if skirt else -40, -10), (80 if skirt else 40, -10), (84 if skirt else 44, -40), (46, -180), (60, -220), (58, -300), (26, -330)])
        p = union(circ(0, -372, 42, 48), circ(-44, -400, 24) if skirt else circ(0, -380, 40), b, limb([(-20, -20), (-22, 0)], [22, 20]), limb([(20, -20), (22, 0)], [22, 20]),
                  limb([(48, -290), (84, -220), (96, -160)], [32, 26, 20]))
        g.smoke(p, a, blur / s * .6)
def embers(g, n, t, x0=0, x1=1080, y0=0, y1=1920, seed=0, sp=60, a=1.):
    for i in range(n):
        ph = (rnd(i, seed) + t * sp * (.5 + rnd(i, seed, 1)) / (y1 - y0)) % 1
        x = lerp(x0, x1, rnd(i, seed, 2)) + 26 * nz(t * .6 + i, seed); y = lerp(y1, y0, ph); r = 2 + 4 * rnd(i, seed, 3)
        g.fill(circ(x, y, r * (1 - ph * .6)), a, 0, 1)
def snow(g, n, t, seed=0, sp=70, r=3.4, cool=.4, wind=20, y0=-20, y1=1940, x0=-20, x1=1100, a=.95):
    for i in range(n):
        ph = (rnd(i, seed, 9) + t * sp * (.4 + rnd(i, seed, 1)) / (y1 - y0)) % 1
        x = lerp(x0, x1, rnd(i, seed, 2)) + wind * nz(t * .5 + i, seed + 3); rr = r * (.5 + rnd(i, seed, 3))
        g.fill(circ(x, lerp(y0, y1, ph), rr), a, cool)

# ------------------------------------------------------------------ people of the crowd
def dancer(g, x, y, s, t, seed, tone=.3, cool=.7, st=None, alpha=1., beat=0., lit=0., echo=0.):
    r = lambda i: rnd(seed, i); up = r(1) > .35
    j = -abs(math.sin(beat * math.pi * (1 if r(2) > .4 else .5) + r(3))) * 34; sw = math.sin(beat * math.pi * .5 + r(4) * 6) * 26
    with g.at(x + sw * s, y + j * s, s):
        ps = [circ(sw * .4, -560, 48, 56), smooth([(-30, -505), (-92, -470), (-96, -380), (-70, -240), (-80, 60), (80, 60), (70, -240), (96, -380), (92, -470), (30, -505)])]
        for sx in (-1, 1):
            h = up and (sx > 0 or r(5) > .4)
            e = (sx * (126 + 10 * r(6)), -540 - 30 * r(7)) if h else (sx * 128, -350); w = (sx * (96 + 60 * r(8)) + sw, -690 - 60 * r(9) + j) if h else (sx * 104, -250)
            ps.append(limb([(sx * 78, -446), e, w], [52, 42, 30])); ps.append(circ(w[0], w[1] - (14 if h else -10), 22))
        p = union(*ps)
        if echo:      # movement = the contour cut again and again beside itself
            for k in range(4, 0, -1): g.line(xf(p, -echo * k), 3, .62 - .11 * k, cool)
        g.fill(p, tone, cool, 0, st, alpha, grad=('lin', (0, -760), (0, -250), [lit, lit * .6, tone]) if lit else None)
        g.line(p, 3.4, .8, cool)

def bust_path():
    """hood + torso outline in hero() coordinates"""
    a = xf(xf(hood_shape(), 0, 446), 0, -446, 0, .84)
    b = smooth([(-52, -470), (-104, -434), (-116, -380), (-100, -290), (-97, -214), (0, -201), (97, -214), (100, -290), (116, -380), (104, -434), (52, -470)], k=.9)
    return xf(union(a, b), 0, -LEG)
def face_path(): return xf(xf(circ(0, -540, 58, 84), 0, 446), 0, -446 - LEG, 0, .84)
def body_light(g, hx, hy, s, *a, **k):
    """light that never enters the hood: he stays faceless"""
    g.save(); g.clip(xf(face_path(), hx, hy, 0, s), True); g.light(*a, **k); g.restore()
