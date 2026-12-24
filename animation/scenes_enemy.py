"""Storyboard of "The best enemy". Same engine as the first film, new pair of characters (STYLE 2)."""
import figures, engine
figures.STYLE = 2
engine.UNION = ([0, 17, 21, 23, 25, 27, 29, 33], [.04, .06, .08, .20, .50, .80, 1, 1])      # violet belongs to the ending
from figures import *
from figures import keyed as K
from scenes import (PAL_W, PAL_C, PAL_V, cloud, warm_cold, motes, rays, through, step_ease, clock, lamp, glassware, piece, board_xy, dusk, splash, cast, seam_ink)
ICE = (.55, .90, 1.0); HONEY = (1.0, .74, .30); NAME = 'ELIAS'
POSES['push'] = dict(lean=16, head=-4, armF=(84, 6), armB=(80, 10), legF=(38, 36), legB=(-36, 6))
POSES['shoved'] = dict(lean=-24, head=14, armF=(70, 10), armB=(48, 14), legF=(36, 4), legB=(-20, 44))
POSES['haul'] = dict(lean=-18, head=4, armF=(78, 30), armB=(66, 46), legF=(34, 6), legB=(-6, 40))
POSES['drawn'] = dict(lean=18, head=-10, armF=(94, 2), armB=(-40, 20), legF=(30, 20), legB=(-34, 10))
POSES['gone'] = dict(lean=9, head=12, armF=(6, 14), armB=(-34, 4), legF=(24, 12), legB=(-26, 8))
def P(name, **k): return dict(mix(name, name, 0) if isinstance(name, str) else name, **k)
def sit(**k): return P('sit', **k)
def turn(u, a, b, d=.32):
    """head turning from one side to the other: value for turnhead, never edge-on"""
    q = lerp(1, -1, smooth(u, a, a + d)) * b; return q if abs(q) > .55 else math.copysign(.55, q or 1)

# ================================================================= props
def briar(L, pts, w, n=8, k=1.0, c=(0, .8, .1), seed=0, sc=1.0):
    """thorny stem drawn up to fraction k"""
    C = spline(pts, 16); m = max(6, int(k * (len(C) - 1))); C = C[:m + 1]; T = np.gradient(C, axis=0); g = rng(40 + seed)
    U = ribbon(C[::max(1, m // 10)], [w, w * .92, w * .8, w * .55], 6)
    for j in range(n):
        q = (j + .6) / n
        if q > k * .97: break
        i = min(int(q * (len(spline(pts, 16)) - 1)), len(C) - 2); t = T[i] / (np.hypot(*T[i]) + 1e-9); s = 1 if j % 2 else -1; nn = np.array([-t[1], t[0]]) * s
        ln = w * g.uniform(3.2, 4.8) * sc * smooth(k - q, 0, .16); h = ln * .30; p = C[i]
        if ln < 3: continue
        th = curve([p - t * h * 1.3 + nn * w * .3, p + nn * ln * .3 - t * h * .55, p + nn * ln * .7 - t * h * .75, p + nn * ln - t * h * 1.5, p + nn * ln * .72 - t * h * .05, p + nn * ln * .3 + t * h * .55, p + t * h * 1.3 + nn * w * .3], True, .8)
        U = skia.Op(U, th, skia.PathOp.kUnion_PathOp) or U
    occlude(L, U); L.form.drawPath(U, fill(*c)); L.ink.drawPath(U, pen(2.1, .9)); return C
def coin(L, cx, cy, r, th, axis='h', dim=1.0, tilt=0, vio=0., thick=.15, blank=0.):
    """two faces, heart and thorn. axis 'h': tumbles head over heels, 'v': spins upright. th = pi/2 is edge-on"""
    c = math.cos(th); s = math.sin(th); a = max(abs(c), .012); heart = c >= 0; f, I = L.form, L.ink; T = thick * r
    L.save(); L.translate(cx, cy); L.rotate(tilt); 
    if axis == 'h': L.rotate(90)
    hx = r * a; e = T * abs(s) / 2; sd = 1 if (s >= 0) == heart else -1
    U = skia.Path(); U.addOval(skia.Rect.MakeLTRB(-hx - e, -r, hx - e, r)); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(-hx + e, -r, hx + e, r)); bnd = skia.Path(); bnd.addRect(skia.Rect.MakeLTRB(-e, -r, e, r))
    for z in (q, bnd): U = skia.Op(U, z, skia.PathOp.kUnion_PathOp) or U
    occlude(L, U, 1, .9)
    f.drawPath(U, grad((0, -r), (0, r), (.60 * dim, .16 * dim, .05), (.16 * dim, .60 * dim, .05)) if not vio else grad((0, -r), (0, r), (dim, dim, 0), (.7 * dim, .7 * dim, 0)))
    I.drawPath(U, pen(2.4, .9 * dim))
    for i in range(-15, 16):                                # milled rim
        y = r * math.sin(i / 15 * 1.45); x = hx * math.sqrt(max(0, 1 - (y / r) ** 2)); I.drawLine(-sd * x - e, y, -sd * x + e, y, pen(1.6, .55 * dim * abs(s)))
    L.translate(sd * e, 0)
    if axis == 'h': L.rotate(-90); L.scale(1, a)
    else: L.scale(a, 1)
    if a > .03:
        C = np.array((1, vio) if heart else (vio, 1)) * dim; w = 2.2 / max(a, .4)
        f.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(-r * .3, -r * .3), r * 1.5, [col(*(C * .62)).toColor(), col(*(C * .30), .10).toColor()])))
        I.drawCircle(0, 0, r, pen(w, .9 * dim)); I.drawCircle(0, 0, r * .90, pen(w * .7, .7 * dim)); I.drawCircle(0, 0, r * .865, pen(w * .5, .4 * dim))
        for i in range(40): q = i * math.pi / 20; I.drawLine(r * .91 * math.cos(q), r * .91 * math.sin(q), r * .985 * math.cos(q), r * .985 * math.sin(q), pen(w * .6, .45 * dim))
        if blank > .97: pass
        elif heart:
            p = heart_path(0, r * .03, r * .52); f.drawPath(p, fill(*(np.array((1, vio)) * dim), .0, 1 - blank)); I.drawPath(p, pen(w, .95 * dim)); I.drawPath(heart_path(-r * .01, r * .01, r * .42), pen(w * .6, .4 * dim))
        else: briar(L, [(-r * .42, r * .56), (-r * .22, r * .18), (r * .04, -r * .10), (r * .20, -r * .36), (r * .40, -r * .60)], r * .055, 6, 1, (vio * dim, dim, .02), 3)
    L.restore()
def rain(L, seed, n, a=.5, up=False, lit=0, sl=.10, box=(-200, -200, 1280, 2120), vmul=1.0):
    g = rng(seed); h = box[3] - box[1]
    for i in range(n):
        z = g.uniform(.4, 1.2); v = 1900 * z * vmul; y = (g.uniform(0, h) + (-1 if up else 1) * v * L.t) % h + box[1]; ln = 70 * z; x = g.uniform(box[0], box[2]) - y * sl
        L.ink.drawLine(x, y, x - ln * sl, y + ln, pen(1.2 + 1.5 * z, a * z * .85))
        if lit: L.glow.drawLine(x, y, x - ln * sl, y + ln, light(.75, .92, 1, lit * z, 0, 1.4 + 1.4 * z))
def lantern(L, x, y, r, lit, c=(1, 0, 0), g=PAL_W, ph=0, amp=5, wire=600):
    L.save(); L.rotate(amp * pendulum(L.b, 4, ph), x, y - wire); f, I = L.form, L.ink
    I.drawLine(x, y - wire, x, y - r * 1.12, pen(1.8, .6)); C = np.array(c[:2])
    p = curve([(x - r * .42, y - r), (x + r * .42, y - r), (x + r * .92, y - r * .45), (x + r * .92, y + r * .45), (x + r * .42, y + r), (x - r * .42, y + r), (x - r * .92, y + r * .45), (x - r * .92, y - r * .45)], True, .9)
    if lit > 0: L.halo(x, y, r * (3.4 + .8 * pulse(L.b)) * (.5 + .5 * lit), g, .70 * lit)
    occlude(L, p, 1, .0); f.drawPath(p, fill(*(C * (.20 + .80 * lit)), .12 * (1 - lit))); I.drawPath(p, pen(2, .9))
    for k in (-.55, 0, .55): I.drawPath(curve([(x + k * r * .5, y - r), (x + k * r * 1.1, y), (x + k * r * .5, y + r)]), pen(1.3, .5))
    for k in (-.5, 0, .5): I.drawPath(curve([(x - r * .85, y + k * r), (x, y + k * r + r * .10), (x + r * .85, y + k * r)]), pen(1, .35))
    for s in (-1, 1): q = skia.Rect.MakeXYWH(x - r * .42, y + s * r - r * .09, r * .84, r * .18); f.drawRect(q, fill(.3, .3, .3)); I.drawRect(q, pen(1.6, .8))
    I.drawPath(curve([(x, y + r * 1.1), (x + 4 * math.sin(L.t * 3), y + r * 1.5), (x + 7 * math.sin(L.t * 3 - 1), y + r * 1.95)]), pen(3, .8))
    if lit > 0: L.glow.drawCircle(x, y, r * .5, light(1, .93, .75, .8 * lit, r * .35))
    L.restore()
def stall(L, x0, x1, top, base, c, seed, sd):
    """market stall with a scalloped awning"""
    f, I = L.form, L.ink; w = x1 - x0; g = rng(seed); C = np.array(c)
    for x in (x0 + 12, x1 - 12): I.drawLine(x, top + 60, x, base, pen(5, .7))
    f.drawRect(skia.Rect.MakeLTRB(x0 + 10, top + 90, x1 - 10, base - 150), fill(*(C * .16), .05))
    L.halo((x0 + x1) / 2, top + 190, w * .55, PAL_W if c[0] else PAL_C, .30 + .12 * pulse(L.b))
    n = 6
    for i in range(n):
        a, b = x0 + w * i / n, x0 + w * (i + 1) / n; k = 24 * sd
        p = curve([(a + k, top - 70), (b + k, top - 70), (b, top + 52), ((a + b) / 2, top + 88), (a, top + 52)], True, .35); f.drawPath(p, fill(*(C * (.92 if i % 2 else .38)), .02)); I.drawPath(p, pen(1.8, .8))
    q = skia.Rect.MakeLTRB(x0, base - 160, x1, base); occlude(L, poly([(x0, base - 160), (x1, base - 160), (x1, base), (x0, base)])); f.drawRect(q, fill(*(C * .34), .14)); I.drawRect(q, pen(2, .85))
    for i in range(4): I.drawLine(x0, base - 120 + 32 * i, x1, base - 120 + 32 * i, pen(1.1, .4))
    for i in range(11):                                     # fruit
        x = x0 + 22 + (w - 44) * i / 10; r = g.uniform(15, 22); y = base - 160 - r * .7; v = g.random(); f.drawCircle(x, y, r, fill(.9 * v, .9 * (1 - v), .03)); I.drawCircle(x, y, r, pen(1.6, .8))
def umbrella(L, x, y, r, c, a=1):
    f, I = L.form, L.ink; p = curve([(x - r, y), (x - r * .78, y - r * .48), (x, y - r * .78), (x + r * .78, y - r * .48), (x + r, y), (x + r * .66, y - r * .10), (x + r * .33, y), (x, y - r * .10), (x - r * .33, y), (x - r * .66, y - r * .10)], True, .8)
    occlude(L, p); I.drawLine(x, y - r * .8, x, y + r * 1.1, pen(3, .7 * a)); f.drawPath(p, fill(*c)); I.drawPath(p, pen(1.8, .8 * a))
    for k in (-.33, .33): I.drawPath(curve([(x, y - r * .78), (x + k * r * .8, y - r * .45), (x + k * r, y)]), pen(1.1, .45 * a))
def wet_ground(L, y, k=1.0):
    L.form.drawRect(skia.Rect.MakeLTRB(-500, y, 1600, 2600), grad((0, y), (0, 2000), (.05, .12, .10), (.02, .05, .15))); L.ink.drawLine(-500, y, 1600, y, pen(1.4, .35)); g = rng(5)
    for i in range(26):                                     # lights smeared on the wet stones
        x = g.uniform(-60, 1140); yy = y + 30 + 560 * g.random() ** 1.3; w = g.uniform(40, 150); v = g.random(); q = 8 * math.sin(L.t * 2.5 + i)
        L.wash.drawOval(skia.Rect.MakeXYWH(x + q, yy, w, 12), fill(.75 * k if v > .45 else 0, 0 if v > .45 else .75 * k, 0, .7)); L.form.drawOval(skia.Rect.MakeXYWH(x + q, yy, w, 7), fill(.55 * k if v > .45 else 0, 0 if v > .45 else .55 * k, 0, .55))
    for i in range(16):                                     # ripples
        x, yy = g.uniform(0, 1080), y + 60 + g.uniform(0, 620); q = (L.b * 1.0 + g.random()) % 1; r = 8 + 44 * q; L.ink.drawOval(skia.Rect.MakeXYWH(x - r, yy - r * .28, 2 * r, r * .56), pen(1.4, .6 * (1 - q)))

# ================================================================= INTRO : the coin that never lands
def intro(L, u):
    L.night = 1; L.throb = 1.7; i = math.floor(u + 1e-4); f = clamp(u - i); app = smooth(u, 0, .35)
    L.camera(2.2 * pendulum(L.b, 8), 1.0 + .010 * u, 540, 960)
    th = math.pi * (i + smooth(f, .42, 1.0)); heart = i % 2 == 0; r = 205 + 9 * u
    hop = 4 * f * (1 - f); cy = 905 - 300 * hop - 30                       # tossed by the thread on every beat, never caught
    k = (.55 + .45 * math.exp(-2.2 * f)) * app
    L.blob(540, cy, 640, 640, r=.44 * k * (math.cos(th) > 0), b=.44 * k * (math.cos(th) <= 0), a=.95, hard=.04); L.halo(540, cy, r * 2.3, PAL_W if math.cos(th) > 0 else PAL_C, .26 * math.exp(-5 * f) * app)
    coin(L, 540, cy, r, th, 'h', dim=app, tilt=7 * math.sin(L.b * 1.3))
    dip = 95 * math.exp(-7 * f) * math.cos(f * 14) * app
    ja = figure(L, 'her', -470, 3170 + 5 * math.sin(L.t), 2500, 1, 'reach', handF=(150, 1330), arm_only=True, shadow=0, dens=.35 + .65 * app); jb = figure(L, 'him', 1560, 3230, 2560, -1, 'reach', handF=(930, 1330), arm_only=True, shadow=0, dens=.35 + .65 * app)
    a, b = np.array(ja['handF']), np.array(jb['handF']); q = np.linspace(0, 1, 80)[:, None]; X = a * (1 - q) + b * q; X[:, 1] += (dip + 16) * np.sin(np.pi * q[:, 0]) ** 1.5; L.thread = X; L.jolt = 1.3
    motes(L, 3, 22, (0, 200, 1080, 1700), (.9, .85, 1), .35 * app, 3, 12)

# ================================================================= VERSE 1
def market(L, lit, up=False, far=1.0):
    L.band(-300, -300, 1380, 1300, (.02, .26, .10), (.18, .06, .02)); cloud(L, 21, 6, (0, 300, 1080, 1000), r=.35, a=.6); cloud(L, 22, 5, (0, -100, 1080, 400), b=.35, a=.6)
    g = rng(31); f, I = L.form, L.ink
    for i in range(7): x = -60 + i * 180; h = g.uniform(330, 640); r_ = skia.Rect.MakeXYWH(x, 1080 - h, 170, h); f.drawRect(r_, fill(.03, .10, .10)); I.drawRect(r_, pen(1.3, .35))
    for i in range(24):
        x, y = g.uniform(-40, 1100), g.uniform(560, 960); v = g.random(); f.drawRect(skia.Rect.MakeXYWH(x, y, 20, 28), fill(.75 if v > .3 else .1, .1 if v > .3 else .7, 0, .8))
    stall(L, -120, 270, 760, 1330, (1, 0), 3, 1); stall(L, 810, 1200, 730, 1330, (0, 1), 4, -1); stall(L, 330, 520, 900, 1230, (0, 1), 5, 1); stall(L, 570, 760, 900, 1230, (1, 0), 6, -1)
    I.drawPath(curve([(-200, 330), (180, 450), (540, 490), (900, 440), (1280, 320)]), pen(2, .6))
    for i, x in enumerate((60, 300, 780, 1020)): lantern(L, x, 505 + 26 * math.sin(i * 1.7) - (abs(x - 540) / 540) ** 2 * 60, 44, .55 + .25 * lit, (1, 0) if i % 2 else (0, 1), PAL_W if i % 2 else PAL_C, i * .17, 7, 90)
    wet_ground(L, 1300)
def crowd(L, u, y=1390):
    for i, (x, h, v) in enumerate([(40, 470, 34), (330, 430, 26), (560, 440, -22), (760, 450, -34), (1010, 480, -30)]):
        X = x + v * u; c = (.30, .05) if i % 2 else (.05, .30); figure(L, 'her' if i % 2 else 'him', X, y, h, 1 if v > 0 else -1, walk(u + i * .4, .8), tone=(*(np.array(c) * .8), .10), flat=True, ink=.5, shadow=.2, wind=3); umbrella(L, X + (12 if v > 0 else -12), y - h * .97, h * .33, (c[0] * 2.2, c[1] * 2.2, .05))
def market_wide(L, u):
    L.night = 1; L.camera(2.6 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 1000 + 10 * u); market(L, 0); crowd(L, u); k = u - .08 * math.sin(2 * math.pi * u)
    ja = figure(L, 'her', 40 + 74 * k, 1730, 740, 1, walk(u + .5, 1), shadow=.4, wind=8); jb = figure(L, 'him', 1040 - 74 * k, 1740, 790, -1, P(walk(u, 1), head=12), shadow=.4, wind=6)
    rain(L, 7, 190, 1.0, lit=.10); L.thread = hang(ja['handF'], jb['handF'], 190 - 26 * u, 18, L.t)
def market_meet(L, u, up=False):
    L.night = 1; L.camera(-2.6 * pendulum(L.b, 8), 1.0 + .025 * abs(u), 540, 960); lit = smooth(u, .75, 1.35); pu = pulse(L.b); market(L, lit)
    L.form.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fill(.0, .05, .30, .42)); k = smooth(u, -.2, 1.0)
    lantern(L, 540, 560, 118, lit, (1, 0), PAL_W, .1, 4, 700); L.halo(540, 640, 760, PAL_W, .34 * lit * (1 + .3 * pu)); rays(L, 540, 560, 130, 560, 16, PAL_W, .16 * lit, L.t * .2)
    ja = figure(L, 'her', 60 + 170 * k, 1880, 1330, 1, mix(walk(u, .7), 'offer', k), wind=10, dens=.62 + .38 * lit); jb = figure(L, 'him', 1030 - 160 * k, 1900, 1420, -1, mix(walk(u + .5, .7), 'wait', k), wind=8, dens=.62 + .38 * lit)
    rain(L, 8, 170, .9, up, .10); motes(L, 23, 22, (250, 500, 830, 1500), PAL_W, .8 * lit, 5); L.thread = hang(ja['handF'], jb['handF'], 90, 10, L.t)
def seed_scene(L, u):
    """a seed passes from hand to hand and starts to grow"""
    L.camera(2.4 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 960); warm_cold(L, .55, .55); cloud(L, 24, 5, (250, 300, 830, 1200), r=.35, a=.5)
    dr = ease_in((u - .45) / .55); g = ease_out((u - 1.55) / 2.3) if u > 1.55 else 0; pu = pulse(L.b); up = 40 * smooth(u, .8, 1.4)
    ja = figure(L, 'her', -560, 3150 - up, 3000, 1, 'reach', handF=(330, 800 - up), arm_only=True, shadow=0); jb = figure(L, 'him', 1650, 3830, 3100, -1, 'reach', handF=(735, 1330 - 14 * pu * (u > .9)), arm_only=True, shadow=0)
    sx, sy = lerp(505, 595, dr), lerp(860 - up, 1262, dr); L.halo(sx, sy, 150 + 60 * pu, HONEY, .8)
    if g > 0:
        st = [(595, 1262), (560, 1120), (625, 960), (560, 780), (600, 560)]; C = briar(L, st, 17, 9, g, (.10, .75, .12), 1, 1.0); hx, hy = map(float, C[-1])
        for j, q in enumerate((.35, .6)):
            if g > q + .1: p = C[int(q / g * (len(C) - 1))]; lf, tp = petal(float(p[0]), float(p[1]), (60, -62)[j], 130 * smooth(g, q + .1, q + .4), 62, .3); L.form.drawPath(lf, fill(.1, .7, .12)); L.ink.drawPath(lf, pen(1.8, .8)); L.ink.drawLine(float(p[0]), float(p[1]), *map(float, tp), pen(1.2, .5))
        for a in (-26, 0, 26): p, _ = petal(hx, hy, a, 120 * g, 52 * g + 4); L.form.drawPath(p, fill(.95, 0, .03)); L.ink.drawPath(p, pen(2, .85))
    p = curve([(sx, sy - 30), (sx + 21, sy + 6), (sx, sy + 24), (sx - 21, sy + 6)], True); L.form.drawPath(p, fill(1, .10, .18)); L.ink.drawPath(p, pen(2.4, .95)); L.ink.drawPath(curve([(sx, sy - 26), (sx + 6, sy), (sx, sy + 20)]), pen(1.4, .6))
    wa, wb = ja['wrist'], jb['wrist']; L.thread = through((wa[0] - 330, wa[1] - 40), (wa[0] - 40, wa[1] + 60), (wa[0] + 40, wa[1] + 250), (560, 1430), (wb[0] - 60, wb[1] + 150), (wb[0] + 60, wb[1] - 70), (wb[0] + 350, wb[1] + 60))
def flower_scene(L, u):
    """the best blessing, the worst curse"""
    L.camera(-2.6 * pendulum(L.b, 8), 1.0 + .02 * u, 540, 960); th = smooth(u, 1.8, 3.4); pu = pulse(L.b); cloud(L, 25, 10, (-100, 0, 1180, 1700), r=.52, a=.75, size=(260, 470)); cloud(L, 26, 10, (-100, 900, 1180, 2000), b=.62 * th, a=.8, size=(240, 470)); L.band(-300, 1700, 1380, 2300, (.20, .04 + .1 * th, .04), (.36, .20 * th, .10))
    bl = .35 + .65 * ease_out((u + .2) / 1.5); hx, hy = 560, 470
    ja = figure(L, 'her', 905 + 16 * th, 1790, 1180, -1, mix('offer', 'wait', th), wind=12); jb = figure(L, 'him', 215 - 18 * th, 1800, 1260, 1, mix('offer', 'recoil', .55 * th), wind=10, handF=(470 - 10 * th, 1130))
    st = [(500, 1330), (565, 1130), (500, 930), (600, 740), (hx, hy + 40)]; C = briar(L, st, 21, 11, 1, (.10, .80, .14), 2, .25 + .95 * th)
    # the briar takes a turn round his wrist
    briar(L, [(520, 1210), (430, 1190), (380, 1120), (430, 1075), (500, 1130), (450, 1200), (360, 1230), (300, 1170)], 11, 9, clamp(th * 1.05 + .02), (.05, .85, .12), 4, 1.0) if th > .12 else None
    L.halo(hx, hy, 420, PAL_W, .35 * (1 - .6 * th)); flower(L, hx, hy, 270 * (1 + .035 * pu), bl, 0, stem=False, cw=(1, .0), petals=(6, 8, 11)); loose_petals(L, 27, 8, 600, 640, 500, (u - 1.6) * BEAT, c=(.9, 0, .04), size=40, vy=230)
    a, b = ja['handF'], jb['handF']; L.thread = through(a, (a[0] - 90, a[1] + 210), (600, 1420), L.pt(520, 1290), L.pt(455, 1235), b); L.jolt = 1.4
def wish(L, u):
    """he faces the calendar and wishes the day undone"""
    L.camera(2.4 * pendulum(L.b, 8), 1.0 + .03 * u, 560, 940); L.band(-300, -300, 1380, 2300, (0, .46, .06), (.02, .24, .08)); cloud(L, 28, 7, (400, 200, 1180, 1200), b=.40, a=.6); L.blob(700, 800, 420, 560, r=.30, a=.5)
    f, I = L.form, L.ink; x0, y0, x1, y1 = 470, 330, 1010, 1190; lf = smooth(u, 2.1, 2.9) * .8 + .2 * smooth(u, 2.9, 3.6); L.save(); L.rotate(1.6 * pendulum(L.b, 4, .2), 740, 200)
    I.drawLine(740, 210, x0 + 60, y0, pen(2, .8)); I.drawLine(740, 210, x1 - 60, y0, pen(2, .8)); I.drawCircle(740, 206, 8, pen(4, .9))
    for o in (20, 10, 0):
        cut = 250 * lf if o == 0 else 0; pg = poly([(x0 + o, y0 + o), (x1 + o, y0 + o), (x1 + o, y1 + o - cut), (x1 + o - cut * .9, y1 + o), (x0 + o, y1 + o)]); occlude(L, pg); f.drawPath(pg, fill(.03, .03, .05 if o else .0)); I.drawPath(pg, pen(2.2 if o == 0 else 1.3, .9 if o == 0 else .5))
    f.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 120), fill(.05, .75, .08)); I.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 120), pen(2, .85))
    for i in range(7): cx = x0 + 50 + i * 73; I.drawPath(curve([(cx, y0 + 24), (cx - 11, y0 - 16), (cx + 6, y0 - 32), (cx + 10, y0 + 8)]), pen(2.4, .9))
    g = rng(9); n = 0
    for j in range(6):
        for i in range(6):
            cx, cy = x0 + 58 + i * 85, y0 + 182 + j * 118; n += 1
            if lf > .02 and (cx - (x1 - 250 * lf)) + (cy - (y1 - 250 * lf)) > 230 * (1 - .3 * lf) - 40: continue
            q = skia.Rect.MakeXYWH(cx - 32, cy - 42, 64, 84); f.drawRect(q, fill(0, .18 + .25 * g.random(), .02, .8)); I.drawRect(q, pen(1.2, .55))
            if n == 21: L.halo(cx, cy, 120, PAL_W, .5 + .4 * pulse(L.b)); f.drawRect(q, fill(1, 0, .02)); I.drawRect(q, pen(2.2, .9)); I.drawOval(skia.Rect.MakeXYWH(cx - 52, cy - 60, 104, 120), pen(3, .9))   # the day he wants undone
            elif n < 21: I.drawLine(cx - 20, cy + 26, cx + 20, cy - 26, pen(1.6, .55)); I.drawLine(cx - 20, cy - 26, cx + 20, cy + 26, pen(1.6, .55))
    if lf > .03:
        z = 250 * lf; cu = curve([(x1, y1 - z), (x1 - z * .55, y1 - z * .75), (x1 - z * 1.05, y1 - z * 1.05), (x1 - z * .8, y1 - z * .5), (x1 - z * .9, y1)], True, .5); f.drawPath(cu, fill(.03, .16, .22)); I.drawPath(cu, pen(2.2, .9))
    corner = (x1 - 200 * lf, y1 - 190 * lf); L.restore(); k = smooth(u, .8, 2.0)
    jb = figure(L, 'him', 235, 2060, 1500, 1, P(mix('stand', 'reach', k), head=lerp(-8, 6, k), lean=3 + 7 * k), handF=(lerp(470, corner[0] - 90, k), lerp(1500, corner[1] - 10, k)), wind=8, shadow=0)
    b = jb['handB']; L.thread = through((-60, 1500), (40, 1650), b, (320, 1800), (620, 1700), (860, 1800), (1140, 1650))
def rewind(L, u):
    v = lerp(4.2, -1.2, smooth(u, -.3, 4.2)); market_meet(L, v, True); L.warp = 48; clock(L, u, 7 * u + .9 * math.sin(math.pi * u), (.55, .75, 0)); L.jolt = 1.5
def apartment(L, u):
    """the day undone: an empty, colder room"""
    L.camera(2.0 * pendulum(L.b, 8), 1.0 + .035 * u, 540, 980); f, I = L.form, L.ink; L.band(-300, -300, 1380, 2300, (.02, .72, .22), (0, .50, .16)); bx = (190, 470, 790, 1290)
    fl = poly([(bx[0], bx[3]), (bx[2], bx[3]), (1500, 2100), (-500, 2100)]); f.drawPath(fl, grad((0, bx[3]), (0, 1950), (0, .50, .22), (0, .74, .34))); f.drawRect(skia.Rect.MakeLTRB(*bx), fill(0, .46, .08, .9)); I.drawRect(skia.Rect.MakeLTRB(*bx), pen(2, .8))
    for a, b in (((bx[0], bx[1]), (-300, -80)), ((bx[2], bx[1]), (1380, -80)), ((bx[0], bx[3]), (-300, 1960)), ((bx[2], bx[3]), (1380, 1960))): I.drawLine(*a, *b, pen(2, .7))
    for i in range(1, 8): x = lerp(bx[0], bx[2], i / 8); X = 540 + (x - 540) * 3.2; I.drawLine(x, bx[3], X, 2060, pen(1.2, .35))
    w = skia.Rect.MakeLTRB(330, 600, 600, 960); f.drawRect(w, fill(0, .95, .42)); L.save(); L.clip(poly([(330, 600), (600, 600), (600, 960), (330, 960)])); rain(L, 9, 70, .1, lit=.55, box=(300, 560, 760, 1000), vmul=.5); L.glow.drawRect(w, light(.5, .8, .95, .26 + .1 * pulse(L.b))); L.restore(); I.drawRect(w, pen(4, .9)); I.drawLine(465, 600, 465, 960, pen(3, .85)); I.drawLine(330, 770, 600, 770, pen(3, .85))
    pl = poly([(330, 1300), (600, 1300), (760, 1560), (380, 1560)]); L.glow.drawPath(pl, light(.45, .75, .85, .22, 16))                       # window light on the floor
    d = poly([(892, 640), (1050, 545), (1050, 1770), (892, 1500)]); f.drawPath(d, fill(.02, .55, .34)); I.drawPath(d, pen(2.4, .85)); s = poly([(868, 652), (894, 640), (894, 1502), (868, 1470)]); pu = pulse(L.b); f.drawPath(s, fill(1, 0, 0)); L.glow.drawPath(s, light(1, .85, .6, .9, 7)); L.glow.drawPath(poly([(868, 1470), (894, 1502), (760, 1800), (620, 1740)]), light(1, .74, .45, .40 + .25 * pu, 22))
    q = skia.Rect.MakeLTRB(650, 640, 745, 765); I.drawRect(q, pen(1.4, .45)); I.drawLine(698, 622, 698, 640, pen(3, .6))                       # a pale rectangle where a picture hung
    L.save(); L.rotate(5 * pendulum(L.b, 4), 540, -500); I.drawLine(540, -500, 540, 330, pen(2.2, .85)); f.drawCircle(540, 360, 30, fill(0, .25, .05)); I.drawCircle(540, 360, 30, pen(2, .85)); L.halo(540, 360, 260, PAL_C, .35 + .35 * pu); L.restore()
    def chair(x, y, h, sd): 
        for X in (0, 1): I.drawLine(x + sd * (-60 + 120 * X) * h, y - 170 * h, x + sd * (-66 + 134 * X) * h, y, pen(5, .85))
        I.drawLine(x - sd * 62 * h, y - 170 * h, x - sd * 82 * h, y - 400 * h, pen(5, .85)); p = poly([(x - 76 * h, y - 182 * h), (x + 76 * h, y - 182 * h), (x + 76 * h, y - 160 * h), (x - 76 * h, y - 160 * h)]); f.drawPath(p, fill(.02, .55, .5)); I.drawPath(p, pen(2, .85)); I.drawLine(x - sd * 66 * h, y - 300 * h, x - sd * 80 * h, y - 390 * h, pen(16, .5))
    chair(300, 1560, 1.0, 1); chair(650, 1575, .95, -1); bow = smooth(u, .8, 1.6)
    jb = figure(L, 'him', 268, 1570, 720, 1, sit(lean=4 + 14 * bow, head=10 + 20 * bow, armF=(40, 34), armB=(30, 40)), wind=0, shadow=.4)
    e = L.pt(884, 1486); b = jb['handF']; L.thread = through((L.pt(884, 1380)), e, L.pt(760, 1680 + 10 * math.sin(L.t * 2)), L.pt(570, 1740), (b[0] + 70, b[1] + 190), b)
def her_table(L, u):
    """better badly accompanied than alone"""
    L.camera(-2.0 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 1040); f, I = L.form, L.ink; L.band(-300, -300, 1380, 1560, (.10, .02, .02), (.46, 0, .04)); cloud(L, 61, 8, (-50, 200, 760, 1300), r=.50, a=.7); cloud(L, 62, 5, (800, 0, 1200, 1300), b=.46, a=.75); L.band(-300, 1640, 1380, 2300, (.36, .02, .16), (.20, .16, .22))
    w = skia.Rect.MakeLTRB(700, 330, 960, 760); f.drawRect(w, fill(0, .85, .30)); L.save(); L.clip(poly([(700, 330), (960, 330), (960, 760), (700, 760)])); rain(L, 10, 70, .1, lit=.55, box=(660, 280, 1100, 800), vmul=.5); L.restore(); I.drawRect(w, pen(3.4, .9)); I.drawLine(830, 330, 830, 760, pen(2.6, .8)); I.drawLine(700, 545, 960, 545, pen(2.6, .8))
    lamp(L, 540, 300, .1, 150, True, 4); L.halo(540, 900, 620, PAL_W, .34 + .16 * pulse(L.b)); I.drawLine(-300, 1640, 1380, 1640, pen(1.6, .5))
    for sd, x in ((1, 170), (-1, 920)):
        for X in (-66, 74): I.drawLine(x + sd * X, 1600, x + sd * X * 1.1, 1860, pen(6, .85))
        I.drawLine(x - sd * 78, 1600, x - sd * 104, 1190, pen(6, .85)); p = poly([(x - 95, 1585), (x + 95, 1585), (x + 95, 1615), (x - 95, 1615)]); f.drawPath(p, fill(.4, .1, .45)); I.drawPath(p, pen(2, .9))
    gl = smooth(u, 1.85, 2.15); cup = smooth(u, 2.75, 3.1); br = 3 * math.sin(L.t * 1.7)
    ja = figure(L, 'her', 155, 1868, 1130, 1, sit(lean=2, head=6 - 4 * gl, armB=(20, 60)), turnhead=turn(u, 1.8, -1), handF=(395, 1386 + br), wind=0, shadow=.3); jb = figure(L, 'him', 935, 1872, 1190, -1, sit(lean=5, head=lerp(24, 12, cup), armB=(20, 60)), turnhead=1, handF=(lerp(745, 660, cup), 1382 - br), wind=0, shadow=.3)
    t = poly([(290, 1430), (800, 1430), (826, 1462), (264, 1462)]); occlude(L, t, 1, .5); f.drawPath(t, fill(.42, .06, .32)); I.drawPath(t, pen(2.4, .9)); lg = poly([(520, 1462), (570, 1462), (562, 1800), (640, 1860), (450, 1860), (528, 1800)]); occlude(L, lg, 1, .3); f.drawPath(lg, fill(.40, .08, .36)); I.drawPath(lg, pen(2.2, .85))
    def tea(x, c, s=1):
        p = curve([(x - 34, 1376), (x + 34, 1376), (x + 26, 1418), (x + 12, 1430), (x - 12, 1430), (x - 26, 1418)], True, .5); occlude(L, p, 1, 0); f.drawPath(p, fill(*c)); I.drawPath(p, pen(2, .9)); I.drawOval(skia.Rect.MakeXYWH(x + s * 34 - 12, 1386, 24, 26), pen(2.4, .85))
        for i in range(2): I.drawPath(curve([(x - 8 + 16 * i + 9 * math.sin(L.t * 2 + j * 1.1 + i), 1366 - j * 26) for j in range(5)]), pen(1.6, .38))
    tea(455, (.9, .02, .04), -1); tea(lerp(680, 600, cup), (.02, .9, .04), 1)
    a, b = ja['pel'], jb['pel']; L.thread = through(a, L.pt(330, 1690), L.pt(540, 1770 + 8 * math.sin(L.t * 2)), L.pt(740, 1690), b); L.jolt = .8

# ================================================================= PRE-CHORUS 1
def board(L, near=0):
    for j in range(8):
        for i in range(8):
            p = poly([board_xy(*q)[:2] for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]); L.form.drawPath(p, fill(.10, .34, .30, .95) if (i + j) % 2 else fill(.05, .03, 0, .92)); L.ink.drawPath(p, pen(1.4, .5))
    a, b = board_xy(0, 0)[:2], board_xy(8, 0)[:2]; p = poly([a, b, (b[0], b[1] + 70), (a[0], a[1] + 70)]); L.form.drawPath(p, fill(.08, .35, .45)); L.ink.drawPath(p, pen(2, .8))
def chess_wide(L, u):
    L.camera(2.4 * pendulum(L.b, 8, .1), 1.0 + .035 * u, 540, 980); L.band(-300, -300, 1380, 1300, (0, .62, .12), (.04, .16, .02)); cloud(L, 33, 6, (-100, 200, 1180, 700), b=.45, a=.6); L.blob(540, 1050, 500, 260, r=.35, a=.6); board(L)
    v = sum(smooth(u, i - .42, i + .02) for i in (1, 2, 3)) / 3; rx, ry = lerp(4.5, 4.45, v), lerp(7.3, 2.5, v); ends = {}
    x0, y0, z0 = board_xy(4.5, 7.3); x1, y1, z1 = board_xy(rx, ry)                                                               # she slides: a wet rose trail stays behind
    if v > .01: p = poly([(x0 - 24 * z0, y0), (x0 + 24 * z0, y0), (x1 + 60 * z1, y1), (x1 - 60 * z1, y1)]); L.form.drawPath(p, fill(.75, 0, 0, .55))
    items = [('pawn', .45, 6.4), ('rook', .45, 7.5), ('bishop', .5, 5.2), ('pawn', 7.55, 6.4), ('rook', 7.55, 7.5), ('bishop', 7.5, 5.2), ('pawn', .45, 3.8), ('pawn', 7.55, 3.8)]
    D = [(y, k, x, y, (0, .75), 1.0) for k, x, y in items] + [(2.4, 'king', 3.42, 2.4, (0, 1), 1.42), (ry, 'queen', rx, ry, (1, 0), 1.36)]
    for _, k, i, j, c, sc in sorted(D, key=lambda q: -q[0]):
        X, Y, z = board_xy(i, j); ends[k] = piece(L, k, X, Y, 330 * sc * z, c, 0 if k in ('king', 'queen') else 2.5 * math.sin(L.b * math.pi / 2 + i))
    L.thread = hang(ends['queen'], ends['king'], 60, 12, L.t)
def chess_close(L, u):
    L.camera(-2.4 * pendulum(L.b, 8, .1), 1.0 + .03 * u, 540, 960); warm_cold(L, .55, .58, 560); ap = (smooth(u, .55, 1.02) + smooth(u, 1.55, 2.02)) / 2; ln = 6 * back_out(clamp((u - 2.6) / .45)); x = lerp(60, 330, ap); f = L.form
    figure(L, 'her', x - 60, 1430, 1240, 1, mix('stand', 'reach', .7 * ap), tone=(.40, .02, .07), flat=True, ink=.18, shadow=0, dens=.9); figure(L, 'him', 860, 1430, 1300, -1, 'stand', tone=(.02, .42, .08), flat=True, ink=.18, shadow=0, dens=.9)
    f.drawRect(skia.Rect.MakeLTRB(-300, 1430, 1400, 2300), fill(.05, .03, 0, .95))
    for j, (ya, yb) in enumerate([(1430, 1500), (1500, 1610), (1610, 1790), (1790, 2150)]):
        for i in range(-3, 7):
            if (i + j) % 2: continue
            sa, sb = [(y - 1150) / 1.6 for y in (ya, yb)]; p = poly([(540 + (i - 1.5) * sa, ya), (540 + (i - .5) * sa, ya), (540 + (i - .5) * sb, yb), (540 + (i - 1.5) * sb, yb)]); f.drawPath(p, fill(.10, .36, .28)); L.ink.drawPath(p, pen(1.6, .5))
    for i, (k, px) in enumerate([('pawn', 30), ('rook', 110), ('bishop', 975), ('pawn', 1060)]): piece(L, k, px, 1455, 140, (0, .6), dens=.8, ink=.7)
    p = poly([(-300, 1640), (x, 1610), (x, 1700), (-300, 1740)]); f.drawPath(p, fill(.75, 0, 0, .5))
    b = piece(L, 'king', 745, 1690, 960, (0, 1), 1.5 * ln * .4 + 1.2 * math.sin(L.b * math.pi / 2)); a = piece(L, 'queen', x, 1675, 920, (1, 0), ln)
    L.halo(540, 1060, 260, PAL_W, .30 * ap + .3 * pulse(L.b) * ap); L.thread = hang(a, b, 130 - 40 * ap, 12, L.t)

# ================================================================= CHORUS
def sides(ang, x=540, gap=8):
    """left / right halves; the dividing line hangs like a pendulum rod"""
    d = 1500 * math.tan(math.radians(ang)); T_, B_ = x - d * .3, x + d
    return poly([(-900, -500), (T_ - gap, -500), (B_ - gap, 2500), (-900, 2500)]), poly([(T_ + gap, -500), (1980, -500), (1980, 2500), (B_ + gap, 2500)]), T_, B_
def side_seam(L, T_, B_):
    for o in (-8, 8): L.ink.drawPath(curve([(T_ + o, -500), (lerp(T_, B_, .35) + o * 1.3, 550), (lerp(T_, B_, .7) + o * .7, 1600), (B_ + o, 2500)]), pen(1.8, .7))
def split_walls(L, ang, r=.5, b=.55, f0=1690):
    l, r_, T_, B_ = sides(ang)
    L.save(); L.clip(l); L.band(-400, -300, 1480, 2300, (.16 * r / .5, 0, 0), (.62 * r / .5, 0, .03)); cloud(L, 41, 8, (-100, 0, 640, 1700), r=r, a=.7); L.band(-400, f0, 1480, 2400, (.55, 0, .12), (.80, 0, .2)); L.restore()
    L.save(); L.clip(r_); L.band(-400, -300, 1480, 2300, (0, .30 * b / .5, 0), (0, .66 * b / .5, .05)); cloud(L, 42, 8, (440, 0, 1180, 1700), b=b, a=.7); L.band(-400, f0, 1480, 2400, (0, .66, .14), (0, .9, .22)); L.restore(); side_seam(L, T_, B_)
def chorus_push(L, u):
    """she pushes him away..."""
    L.camera(1.6 * pendulum(L.b, 4), 1.0, 540, 960); split_walls(L, 6 * pendulum(L.b, 4)); v = step_ease(u, .55); q = np.arange(-1, 6)
    xa = float(np.interp(v, q, [250, 250, 390, 330, 420, 250, 250])); xb = float(np.interp(v, q, [660, 640, 790, 810, 880, 850, 850])); w = 20 + 34 * math.sin(math.pi * u)
    ja = figure(L, 'her', xa, 1700, 1080, 1, K(u, [(-1, 'wait'), (0, 'guard'), (1, 'push'), (2, 'guard'), (3, 'push'), (4, 'haul'), (5, 'haul')]), wind=w); jb = figure(L, 'him', xb, 1722, 1150, -1, K(u, [(-1, 'wait'), (0, 'reach'), (1, 'shoved'), (2, 'recoil'), (3, 'shoved'), (4, 'drawn'), (5, 'drawn')]), wind=-w)
    f = clamp(u - math.floor(u)); hit = math.floor(u) in (1, 3)
    if hit: splash(L, 600, 900, 43, f, r=.8, size=380)
    L.thread = hang(ja['heart'], jb['heart'], 150 - 50 * hit, 26, L.t); L.jolt = 1.9
def chorus_pull(L, u):
    """...then hauls him back along the thread"""
    L.camera(-3.4 * pendulum(L.b, 4), 1.0 + .015 * u, 540, 960); split_walls(L, -7 * pendulum(L.b, 4)); v = step_ease(u, .6); q = np.arange(-1, 6)
    xa = float(np.interp(v, q, [230, 220, 230, 270, 420, 330, 300])); xb = float(np.interp(v, q, [900, 900, 780, 660, 650, 780, 780])); w = 24 + 30 * math.cos(math.pi * u)
    ja = figure(L, 'her', xa, 1700, 1080, 1, K(u, [(-1, 'haul'), (0, 'reach'), (1, 'haul'), (2, 'haul'), (3, 'spin'), (4, 'arch'), (5, 'arch')]), wind=w); jb = figure(L, 'him', xb, 1722, 1150, -1, K(u, [(-1, 'recoil'), (0, 'recoil'), (1, 'drawn'), (2, 'drawn'), (3, 'sweep'), (4, 'lunge'), (5, 'lunge')]), wind=w)
    f = clamp(u - math.floor(u)); splash(L, 540, 860, 50 + math.floor(u), f, r=.6 * (math.floor(u) % 2), b=.6 * (1 - math.floor(u) % 2), size=360); ta = .5 + .5 * math.cos(math.pi * (u - 1)); L.thread = hang(ja['handF'], jb['handF'], 70 * (1 - ta), 24 * (1 - ta), L.t); L.jolt = 2.2
def voice(L, u):
    """a ribbon of sound leaves her mouth; he turns away from it"""
    ang = -5 * pendulum(L.b, 4); d = 900 * math.tan(math.radians(ang)); s = 24 * pendulum(L.b, 8); fl = -turn(u, 1.7, 1, .4); f, I = L.form, L.ink
    top = poly([(-360, -900), (1440, -900), (1440, 960 + d - 9), (-360, 960 - d - 9)]); bot = poly([(-360, 960 - d + 9), (1440, 960 + d + 9), (1440, 2900), (-360, 2900)])
    L.save(); L.clip(top); L.band(-300, -300, 1380, 1000, (0, .60, .06), (0, .26, 0)); cloud(L, 44, 7, (0, 0, 1180, 900), b=.5, a=.7); jb = profile(L, 'him', 760 + s, 420, 640, fl, eye=smooth(u, .2, .5) * (1 - smooth(u, 2.9, 3.2)), tilt=3 + 5 * smooth(u, 1.7, 2.2)); L.restore()
    L.save(); L.clip(bot); L.band(-300, 930, 1380, 2300, (.20, 0, 0), (.64, 0, .03)); cloud(L, 43, 7, (0, 1000, 1180, 1950), r=.48, a=.7); ja = profile(L, 'her', 300 - s, 1420, 660, 1, eye=.0, tilt=-10); L.restore(); seam_ink(L, d)
    x0, y0 = ja['lips']; g = ease_out((u + .15) / 1.7); pu = pulse(L.b, 3); bend = smooth(u, 1.7, 2.6); m = 60; q = np.linspace(0, 1, m) * g
    B = spline([(x0 + 8, y0), (x0 + 190, y0 + 40), (920, 1290), (890, 1060), (640 - 60 * bend, 900), (470 - 160 * bend, 640 + 40 * bend), (430 - 260 * bend, 330 + 60 * bend), (380 - 420 * bend, 40)], 12); Q = np.linspace(0, 1, len(B)); X = np.stack([np.interp(q, Q, B[:, i]) for i in (0, 1)], 1); T = np.gradient(X, axis=0) + 1e-6; T /= np.hypot(*T.T)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1); amp = (14 + 120 * q) * (.55 + .85 * pu)
    env = np.sin(q * 34 - L.t * 11) * .7 + np.sin(q * 71 - L.t * 17) * .3
    e1, e2 = X + Nn * (env * amp + 10 + 26 * q)[:, None], X + Nn * (env * amp - 10 - 26 * q)[:, None]; p = poly(np.vstack([e1, e2[::-1]])); occlude(L, p, .8, .5); f.drawPath(p, fill(.95, 0, .02, .82)); L.glow.drawPath(p, light(1, .8, .5, .16 + .2 * pu, 14))
    for o in (-1, -.5, 0, .5, 1): I.drawPath(curve((X + Nn * (env * amp + o * (10 + 26 * q))[:, None])[::2]), pen(1.8 if abs(o) == 1 else 1.1, .85 if abs(o) == 1 else .5))
    L.halo(x0, y0, 130, PAL_W, .5 + .3 * pu); w = 24 * math.sin(L.t * 2.2); L.thread = through((-60, 1830), (150, 1800 - w), (430, 1650), (930, 1560 + w), (1010, 1130), (930, 900 - w), (1140, 700)); L.jolt = 1.8
def chorus_tug(L, u):
    L.camera(3.6 * pendulum(L.b, 4), 1.0 + .01 * u, 540, 960); split_walls(L, 7 * pendulum(L.b, 4, .1)); v = step_ease(u, .6); q = np.arange(-1, 6)
    xa = float(np.interp(v, q, [300, 280, 420, 250, 330, 390, 390])); xb = float(np.interp(v, q, [800, 800, 680, 850, 760, 700, 700])); w = 40 * math.cos(math.pi * u)
    ja = figure(L, 'her', xa, 1700, 1080, 1, K(u, [(-1, 'arch'), (0, 'pull'), (1, 'lunge'), (2, 'recoil'), (3, 'guard'), (4, 'push'), (5, 'push')]), wind=w); jb = figure(L, 'him', xb, 1722, 1150, -1, K(u, [(-1, 'lunge'), (0, 'pull'), (1, 'arch'), (2, 'lunge'), (3, 'spin'), (4, 'guard'), (5, 'guard')]), wind=w)
    i = math.floor(u); splash(L, 540, 880, 60 + i, clamp(u - i), r=.6 * (1 - i % 2), b=.6 * (i % 2), size=400); L.thread = hang(ja['handF'], jb['handF'], 30, 14, L.t); L.jolt = 2.4

# ================================================================= VERSE 2 : his name
def letter(L, ch, x, y, s, ang, m, a=1.0):
    """one luminous letter; m: 0 honey ... 1 ice"""
    p = letter_path(ch, s); g = rng(ord(ch)); b = p.getBounds(); c = tuple(lerp(h, i, m) for h, i in zip(HONEY, ICE)); G, F, I = L.glow, L.form, L.ink; pu = pulse(L.b)
    for q in (G, F, I): q.save(); q.translate(x, y); q.rotate(ang); q.scale(1 + .05 * pu, 1 + .05 * pu)
    if m < .98:                                             # honey drips
        for i in range(5):
            X = lerp(b.fLeft + .1 * s, b.fRight - .12 * s, (i + .5) / 5); ln = s * (.16 + .30 * g.random()) * (1 - m) * (.75 + .25 * math.sin(L.t * 1.6 + i)); r = ribbon([(X, b.fBottom - .04 * s), (X + 2, b.fBottom + ln * .5), (X, b.fBottom + ln)], [.030 * s, .015 * s, .032 * s], 6)
            G.drawPath(r, light(*HONEY, .75 * a * (1 - m))); F.drawPath(r, fill(1 * a, 0, 0, a)); I.drawPath(r, pen(1.3, .5 * a * (1 - m)))
    if m > .02:                                             # ice needles
        for i in range(16):
            q = g.uniform(0, 2 * math.pi); X, Y = b.centerX() + b.width() * .44 * math.cos(q), b.centerY() + b.height() * .46 * math.sin(q); ln = s * g.uniform(.10, .27) * m; w = ln * .13; dx, dy = math.cos(q + .3), math.sin(q + .3)
            t = poly([(X - dy * w, Y + dx * w), (X + dx * ln, Y + dy * ln), (X + dy * w, Y - dx * w), (X - dx * ln * .2, Y - dy * ln * .2)]); G.drawPath(t, light(*ICE, .55 * a * m)); I.drawPath(t, pen(1.2, .7 * a * m))
    G.drawPath(p, light(*c, .55 * a, s * .16)); G.drawPath(p, light(*c, .55 * a, s * .05)); F.drawPath(p, fill((1 - m) * a, m * a, 0, a)); G.drawPath(p, light(*(lerp(v, 1, .55) for v in c), .85 * a)); I.drawPath(p, pen(1.6, .8 * a))
    for q in (G, F, I): q.restore()
def space(L, seed=50, r=.25, b=.25):
    L.night = 1; cloud(L, seed, 6, (-100, 900, 1180, 2000), r=r, a=.8, size=(240, 520)); cloud(L, seed + 1, 6, (-100, -100, 1200, 900), b=b, a=.8, size=(240, 520)); motes(L, seed, 36, (-50, 0, 1130, 1920), (.9, .85, 1), .5, 3, 9)
def beat_mode(b, i=0):
    """ice <-> honey, swapping on every beat"""
    n = math.floor(b + 1e-4); f = clamp(b - n); a, c = (n - 1 + i) % 2, (n + i) % 2; return lerp(a, c, smooth(f, 0, .16))
def name_pov(L, u):
    """through her eyes: her own two hands, and his name"""
    L.camera(3.4 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 960); space(L); up = smooth(u, .3, 3.2); fl = 14 * math.sin(L.t * 1.2)
    jb = figure(L, 'him', 540, 1130 + fl, 400, 1, 'back', dens=.55, ink=.5, shadow=0, wind=10)
    for i, ch in enumerate(NAME):
        x = 165 + i * 178; y = 540 + 120 * math.sin(i * 1.25 + .6) + 26 * math.sin(L.t * .9 + i * 1.3); letter(L, ch, x, y, 180, 9 * math.sin(L.t * .7 + i * 2), .5 + .5 * math.sin(L.b * math.pi / 2 + i * 1.1) * .4, smooth(u, -.3 + i * .22, .3 + i * .22))
    ja = figure(L, 'her', 210, 4640, 2900, 1, 'reach', handF=(400 + 20 * up, 1690 - 190 * up + fl), arm_only=True, shadow=0); jc = figure(L, 'her', 870, 4640, 2900, -1, 'reach', handF=(690 - 20 * up, 1720 - 190 * up - fl), arm_only=True, shadow=0)
    a, b, c = ja['wrist'], jb['handF'], jc['wrist']; L.thread = through((a[0] - 190, 1990), (a[0] - 60, a[1] + 110), (a[0] + 60, a[1] + 40), (540, 1380 + 20 * math.sin(L.t * 2)), (620, 1200), b)
def splinter(L, u):
    L.camera(-3 * pendulum(L.b, 8), 1.0 + .035 * u, 540, 940); space(L, 54, .30, .30); ch = smooth(u, .5, 1.95); hit = clamp((u - 2) / 1.6); pr = u >= 2; m = 1 - .85 * smooth(u, 2.0, 2.5) if pr else 1; k = math.exp(-5 * max(0, u - 2)) if pr else 0
    L.save(); L.translate(14 * k * math.sin(L.t * 70), 0); lx, ly = 640, lerp(470, 560, ch); letter(L, NAME[-1], lx, ly, 460, 6 * math.sin(L.t * .8), m)
    tip = (565, 1075); ox, oy = (lx - 40, ly + 215); q = ease_out(ch); T_ = (lerp(ox, tip[0], q), lerp(oy, tip[1], q)); p = poly([(ox - 34, oy - 30), T_, (ox + 30, oy - 20)]); L.glow.drawPath(p, light(*ICE, .55, 14)); L.glow.drawPath(p, light(*(lerp(a, b, m) for a, b in zip(HONEY, ICE)), .85)); L.form.drawPath(p, fill(1 - m, m, 0)); L.ink.drawPath(p, pen(1.8, .9))
    dy = 46 * back_out(hit * 2.5) * (1 if pr else 0) * math.exp(-1.0 * max(0, u - 2)); ja = figure(L, 'her', -390, 3560, 3000, 1, 'reach', handF=(395, 1165 + dy), arm_only=True, shadow=0); f = ja['handF']
    if pr:
        for z in range(3):
            r = 620 * ease_out((u - 2 - z * .22) / 1.7)
            if r > 4: L.glow.drawCircle(*tip, r, light(*(ICE if z % 2 else HONEY), .6 * (1 - clamp((u - 2 - z * .22) / 1.7)), 5, 5))
        L.halo(*tip, 300, HONEY, .8 * k + .3); splash(L, tip[0], tip[1], 71, hit, r=.8, size=520, n=8); splash(L, tip[0], tip[1], 72, hit, b=.8, size=520, n=8)
    L.restore(); w = ja['wrist']; L.thread = through((w[0] - 470, w[1] + 420), (w[0] - 120, w[1] + 90), (w[0] + 6, w[1] - 70), (w[0] + 60, w[1] + 110), (760, 1420), (930, 1290), (1140, 1370)); L.jolt = 1.6
def ice_honey(L, u):
    L.camera(4 * pendulum(L.b, 4), 1.0 + .02 * u, 540, 960); L.night = 1; m = beat_mode(L.b); L.warp = 60; cloud(L, 57, 12, (-100, -100, 1180, 2020), r=.50 * (1 - m), b=.52 * m, a=.85, size=(280, 520)); motes(L, 58, 40, (0, 0, 1080, 1920), ICE if m > .5 else HONEY, .7, 5, 30 if m > .5 else -20)
    pos = [(300, 260), (720, 590), (330, 930), (740, 1270), (340, 1620)]
    for i, (ch, (x, y)) in enumerate(zip(NAME, pos)): letter(L, ch, x + 16 * math.sin(L.t + i), y + 14 * math.sin(L.t * .8 + i * 2), 330, 8 * math.sin(L.t * .7 + i * 1.7), beat_mode(L.b, i))
    L.thread = through((-60, 420), (430, 400 + 20 * math.sin(L.t * 2)), (560, 740), (480, 1090), (590, 1420), (500, 1790), (1140, 1840)); L.jolt = 1.8
def cannot_tell(L, u):
    L.camera(-3 * pendulum(L.b, 8), 1.0 + .03 * u, 520, 900); space(L, 60, .2, .2); m = beat_mode(L.b); op = smooth(u, .9, 1.15) * (1 - smooth(u, 2.9, 3.2)); k = smooth(u, 0, 4)
    ja = profile(L, 'her', 290, 900, 790, 1, eye=op, tilt=-3, dens=1.15); G = L.glow
    L.halo(760, 760, 760, ICE if m > .5 else HONEY, .55); G.save(); G.translate(290, 900); G.scale(790, 790); hp = head_path(); G.clipPath(hp, skia.ClipOp.kIntersect, True); G.drawRect(skia.Rect.MakeLTRB(.02, -.6, .6, .9), light(*(ICE if m > .5 else HONEY), .34, .12)); G.restore()
    for i, ch in enumerate(NAME): q = (i / 5 + u * .10) % 1; letter(L, ch, 865 - 60 * math.sin(q * 6.28), 1700 - 1500 * q, 150, 12 * math.sin(L.t + i), beat_mode(L.b, i), math.sin(math.pi * q) ** .5)
    n = ja['neck']; L.thread = through((-60, 1560), (n[0] - 130, n[1] - 10), (n[0] + 60, n[1] + 60), (700, 1500 + 20 * math.sin(L.t * 2)), (930, 1330), (1140, 1400))

# ================================================================= PRE-CHORUS 2
def dont_look(L, u):
    """he tells her not to look back; she looks"""
    L.camera(2.4 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 1000); dusk(L, 1120); tn = turn(u, 2.05, 1, .35); lk = smooth(u, 2.05, 2.5)
    for i, t0 in enumerate((0, 2.4, 2.75, 3.1, 3.4)):
        q = smooth(u, t0, t0 + .45) if i else 1
        if q > 0: cast(L, 395, 1720, 940, .85 + .26 * i * (1 if i % 2 else -.5) * q, .92, ['stand', 'reach', 'run', 'guard', 'lunge'][i], (.26, .10, .55), .95, 1, 'her')
    ja = figure(L, 'her', 400, 1720, 1060, 1, mix('wait', 'back', lk), turnhead=tn, wind=14, shadow=.3); no = 7 * math.sin(L.b * math.pi * 2) * (1 - smooth(u, 1.7, 2.2))
    jb = figure(L, 'him', 810, 1740, 1140, -1, P(mix('wait', 'reach', .8 - .5 * lk), head=4 + no), handF=(lerp(575, 520, smooth(u, .3, 1)) , 945 + 1.5 * no), wind=12, shadow=.3)
    L.thread = hang(ja['handF'], jb['handB'], 170, 18, L.t)
def own_army(L, u):
    """an army of her past selves; the face it wears is her own"""
    sh = 8 * pulse(L.b, 6) * math.sin(L.t * 60); L.camera(3 * pendulum(L.b, 4), 1.0 + .03 * u, 540 + sh, 960); L.band(-300, -300, 1380, 900, (0, .74, .26), (.10, .10, .04)); L.band(-300, 700, 1380, 2300, (.55, 0, .05), (.10, .34, .30)); cloud(L, 66, 8, (-200, 100, 700, 900), b=.35, d=.18, a=.7); L.halo(930, 700, 520, (1, .80, .52), .8)
    g = rng(17); poses = ['run', 'lunge', 'reach', 'run', 'guard', 'run']
    for row in range(5):
        y = 700 + row * 105; h = 300 + row * 85; n = 8 - row // 2; adv = u * (16 + 8 * row); ap = smooth(u, -.7 + .16 * (4 - row), .1 + .16 * (4 - row))
        for i in range(n):
            x = -240 + i * (860 / n) + g.uniform(-22, 22) + adv; ph = g.random(); p = mix(poses[(i * 5 + row * 3) % 6], 'run', .5 + .5 * math.sin(math.pi * (u + ph * 2)))
            if x < 760: figure(L, 'her', x, y - 14 * abs(math.sin(math.pi * (u + ph))), h, 1, p, tone=(.42 - .05 * row, .08, .20 + .07 * row), flat=True, ink=.55, shadow=.2, dens=ap, wind=20)
    c = smooth(u, .3, 3.2); profile(L, 'her', lerp(20, 130, c), 1230, 900, 1, eye=1, tone=(.42, .10, .42), tilt=4, wind=20)               # the shadow, up close
    ja = profile(L, 'her', 930 - 10 * c, 1230, 900, -1, eye=smooth(u, .8, 1.05) * 1.0, tilt=lerp(8, 0, c)); loose_petals(L, 67, 14, 400, 900, 1000, u * BEAT + 1, c=(.6, .1, .12), size=30, vy=110)
    L.halo(545, 1250, 200, PAL_W, .25 + .35 * pulse(L.b)); a = ja['neck']; w = 16 * math.sin(L.t * 3); L.thread = through((1140, a[1] - 60), (a[0] + 60, a[1] + 20 + w), (a[0] - 130, a[1] + 40), (560, 1720 - w), (300, 1800), (-60, 1700)); L.jolt = 1.9

# ================================================================= FINAL CHORUS
def looking_glass(L, u, who, v0):
    """one stands before a mirror and finds the other in it"""
    her = who == 'her'; oth = 'him' if her else 'her'; sg = 1 if her else -1; L.camera(sg * 3 * pendulum(L.b, 4), 1.0 + .025 * u, 540, 960); v = v0 + .05 * u; f, I = L.form, L.ink; X = lambda x: x if her else 1080 - x
    c = ((.50, .06) if her else (.06, .52)); L.band(-300, -300, 1380, 1700, (c[0] * .4, c[1] * .4, 0), (*c, .02)); cloud(L, 81 + her, 9, (-100, 0, 1180, 1500), r=c[0], b=c[1], a=.7); L.band(-300, 1700, 1380, 2300, (c[0], c[1], .16), (c[0] * 1.3, c[1] * 1.3, .24)); cx, cy, rx, ry = X(745), 930, 268, 640
    ov = lambda k: (lambda p: (p.addOval(skia.Rect.MakeLTRB(cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k)), p)[1])(skia.Path())
    pu = pulse(L.b); th = smooth(u, 1.6, 2.0); P0 = K(u, [(-1, 'stand'), (0, 'wait'), (1, 'wait'), (2, 'reach'), (3, 'reach'), (4, 'reach'), (5, 'reach')])
    hx, hy = X(lerp(400, 520, th)), lerp(1180, 860, th); o = ov(1.07); occlude(L, o); f.drawPath(o, fill(.35, .30, .42)); I.drawPath(o, pen(2.6, .95)); o = ov(1); I.drawPath(o, pen(2, .9)); f.drawPath(o, fill(c[1] * .75, c[0] * .75, .02)); L.save(); L.clip(o); L.blob(cx, cy - 200, 300, 420, .05, .05, 0, .6, c=f)
    jb = figure(L, oth, X(925), 1720, 1190, -sg, P0, handF=(X(1080 - lerp(400, 506, th)) - 0, hy) if False else (hx + sg * 64, hy), vio=v, shadow=0, wind=12)
    r = 420 * ease_out((u - 2) / 1.8) if u > 2 else 0
    for z in range(3):
        if r * (1 - z * .25) > 4: I.drawCircle(hx + sg * 40, hy, r * (1 - z * .25), pen(2, .6 * (1 - clamp((u - 2) / 1.8))))
    if u > 2: L.blob(hx + sg * 40, hy, max(r * .8, 1), max(r * .8, 1), .7, .7, 0, .55 * (1 - .6 * clamp((u - 2) / 2)), c=f)
    L.glow.drawPath(poly([(cx - 230, cy - 200), (cx - 60, cy - 640), (cx + 10, cy - 640), (cx - 210, cy - 30)]), light(1, 1, 1, .16, 10)); L.restore()
    ja = figure(L, who, X(255), 1790, 1240, sg, P0, handF=(hx - sg * 62, hy), vio=v, shadow=.4, wind=12); L.halo(hx, hy, 170 + 80 * pu, PAL_V, .75 * th); a, b = ja['handF'], jb['handF']
    p = [ja['handB'], L.pt(X(250), 1520), L.pt(X(400), 1560 + 10 * math.sin(L.t * 2)), L.pt(X(500), 1380), a, b]; q = through(*(p if her else p[::-1])); L.thread = q; L.jolt = 1.5
def glass_her(L, u): looking_glass(L, u, 'her', .06)
def glass_him(L, u): looking_glass(L, u, 'him', .22)
def symmetry(L, u):
    """mirror dance above its own reflection; the two pigments start to run together"""
    L.camera(3.4 * pendulum(L.b, 4), 1.0 + .010 * u, 540, 1000); m = smooth(u, 0, 8); L.warp = 52; warm_cold(L, .62, .62); L.blob(540, 900, 260 + 460 * m, 1100, .55, .55, 0, .25 + .65 * m); i = math.floor(u + 1e-4); splash(L, 540, 850, 90 + i, clamp(u - i), r=.6, b=.6, size=520)
    ks = ['wait', 'reach', 'recoil', 'spin', 'arch', 'reach', 'bow', 'reach', 'embrace', 'embrace']; ds = [300, 250, 330, 230, 300, 210, 270, 190, 150, 150]; w = step_ease(u, .6); d = float(np.interp(w, np.arange(10) - 1, ds)); gy = 1480; out = []
    kk = [(j - 1, p) for j, p in enumerate(ks)]; wd = 18 + 30 * math.cos(math.pi * u); v = .30 + .45 * m
    for r in (1, 0):
        L.save()
        if r: L.translate(0, gy); L.scale(1, -.62); L.translate(0, -gy)
        out.append((figure(L, 'her', 540 - d, gy, 1080, 1, K(u, kk), vio=v, wind=wd, dens=.5 if r else 1, ink=.45 if r else 1, shadow=0), figure(L, 'him', 540 + d, gy, 1130, -1, K(u, kk), vio=v, wind=wd, dens=.5 if r else 1, ink=.45 if r else 1, shadow=0))); L.restore()
        if r:
            for j in range(9): y = gy + 20 + j * j * 6; L.ink.drawPath(curve([(60 + 90 * math.sin(j * 2 + L.t), y), (430, y + 6 * math.sin(L.t * 2 + j)), (980 + 60 * math.sin(j + L.t), y)]), pen(1.6, .45))
    a, b = out[1][0]['heart'], out[1][1]['heart']; L.thread = hang(a, b, 26 + 40 * abs(math.sin(math.pi * u / 2)), 12, L.t); L.jolt = 2.0
def overlay(L, u):
    """two profiles slide through each other until they share one violet face"""
    L.camera(2.6 * pendulum(L.b, 4), 1.0 + .02 * u, 540, 900); L.warp = 54; warm_cold(L, .5, .5); L.blob(540, 850, 420, 900, .45, .45, 0, .7); c = (smooth(u, .55, 1) + smooth(u, 1.55, 2) + smooth(u, 2.55, 3.0)) / 3; d = lerp(420, 215, c)
    ja = profile(L, 'her', 540 - d, 800, 860, 1, eye=1 - smooth(u, 2.0, 2.3), tilt=2); pl = skia.Paint(); pl.setBlendMode(skia.BlendMode.kPlus); L.form.saveLayer(None, pl); f0 = L.form; jb = profile(L, 'him', 540 + d, 795, 870, -1, eye=1 - smooth(u, 2.0, 2.3), tilt=2); f0.restore()
    L.halo(540, 800, 340, PAL_V, .18 + .30 * pulse(L.b)); motes(L, 71, 26, (200, 200, 880, 1500), PAL_V, .8, 5); a, b = ja['neck'], jb['neck']; w = 14 * math.sin(L.t * 3); L.thread = through((-60, a[1] - 60), (a[0] - 60, a[1] + 40), (a[0] + 120, a[1] + 110 + w), (540, 1590), (b[0] - 120, b[1] + 110 - w), (b[0] + 60, b[1] + 40), (1140, b[1] - 60)); L.jolt = 1.6
def taut(L, u):
    """the thread stretched the whole height of the frame between two hands: it tightens, it holds"""
    L.camera(1.8 * pendulum(L.b, 4), 1.0 + .02 * u, 540, 960); L.warp = 60; L.band(-300, -300, 1380, 2300, (.06, .74, .06), (.74, .06, .04)); cloud(L, 82, 12, (0, 380, 1080, 1540), r=.55, b=.55, a=.75); i = math.floor(u + 1e-4); splash(L, 540, 960, 95 + i, clamp(u - i), r=.75, b=.75, size=520); g = rng(8)
    sp = 235 + 46 * step_ease(u, .5); tr = 5 * math.sin(L.t * 47) * (.3 + .25 * u); sw = 12 * math.sin(math.pi * u); L.halo(540, 960, 460, PAL_V, .5 + .4 * pulse(L.b)); rays(L, 540, 960, 30, 700, 18, (1, .85, 1), .3 * pulse(L.b, 3), u * .2); L.save(); L.rotate(-90, 540, 960)
    ja = figure(L, 'her', 540 - sp - 1090, 3290 + sw, 3200, 1, P('reach', lean=-4), handF=(540 - sp - 150, 975 + tr), shadow=0, vio=.30, arm_only=True); jb = figure(L, 'him', 540 + sp + 1110, 3380 - sw, 3300, -1, P('reach', lean=-4), handF=(540 + sp + 165, 965 - tr), shadow=0, vio=.30, arm_only=True); L.restore()
    a, b, wa, wb = [np.array(q) for q in (ja['handF'], jb['handF'], ja['wrist'], jb['wrist'])]
    for q in range(16):
        k = g.uniform(.08, .92); p0 = a + (b - a) * k; ln = g.uniform(18, 62) * (.4 + .24 * u); an = g.uniform(-.8, .8) + (math.pi if g.random() < .5 else 0); x, y = map(float, p0); L.form.save(); L.form.resetMatrix(); L.form.drawPath(curve([(x, y), (x + ln * .5 * math.cos(an), y + ln * .5 * math.sin(an) - 6), (x + ln * math.cos(an), y + ln * math.sin(an) * 1.4)]), stroke(2.4, 1, 0, .1)); L.form.restore()
    def wrap(w, h, s): d = (h - w) / np.hypot(*(h - w)); n = np.array([-d[1], d[0]]) * s; return [tuple(w + (h - w) * z + n * k) for z, k in ((-.02, 46), (.10, -50), (.20, 50), (.30, -52), (.40, 50), (.50, -48))]
    L.thread = resample(np.vstack([spline([tuple(wa + (-230, 60)), tuple(wa + (-90, 50))] + wrap(wa, a, 1) + [tuple(a)], 8), spline([tuple(b)] + wrap(wb, b, 1)[::-1] + [tuple(wb + (90, -50)), tuple(wb + (230, -60))], 8)]), 170); L.jolt = 2.8; L.thread_w = 1.5
def cannot_part(L, u):
    """they stop fighting, walk off, and are held"""
    L.camera(2.2 * pendulum(L.b, 4), 1.0 + .02 * u, 540, 960); L.warp = 58; L.band(-300, -300, 1380, 2300, (.34, .34, 0), (.60, .60, .06)); warm_cold(L, .32, .32); L.blob(540, 900, 460, 1000, .4, .4, 0, .6); hold = smooth(u, 1.75, 2.05); pu = pulse(L.b); st = min(u, 2.0)
    d = lerp(110, 268, smooth(u, -.3, 2.0)) - 26 * smooth(u, 2.0, 2.35) - 40 * smooth(u, 3, 4); tn = turn(u, 2.7, 1, .4); p = mix(walk(st, .75, 5), 'gone', hold); p = mix(p, 'back', smooth(u, 2.3, 3.0)); L.halo(540, 960, 260 + 300 * hold * pu, PAL_V, .5 + .3 * hold); splash(L, 540, 960, 120, clamp((u - 2) / 1.3), r=.8, b=.8, size=520, n=12) if u > 2 else None
    ja = figure(L, 'her', 540 - d, 1690, 1120, -1, P(p, armB=(lerp(-20, -66, hold), 2)), vio=.72, turnhead=tn, wind=12); jb = figure(L, 'him', 540 + d, 1700, 1180, 1, P(p, armB=(lerp(-20, -66, hold), 2)), vio=.72, turnhead=tn, wind=12)
    L.thread = hang(ja['handB'], jb['handB'], 120 * (1 - hold) + 30 * smooth(u, 2.6, 3.6), 12 * (1 - hold), L.t); L.jolt = 1 + 2.4 * hold; L.thread_w = 1 + .4 * hold
def palms(L, u):
    """palm to palm, as against a mirror"""
    L.camera(2.2 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 860); L.warp = 60; L.night = smooth(u, .2, 2.4); k = smooth(u, -.4, 1.0); nn = L.night; pu = pulse(L.b); L.band(-300, -300, 1380, 2300, (.46 - .34 * nn, .46 - .34 * nn, .05), (.42 - .32 * nn, .42 - .32 * nn, .05)); cloud(L, 91, 12, (-100, 0, 1180, 1920), r=.5, b=.5, a=.7 - .25 * nn); splash(L, 540, 800, 131, clamp(u / 2), r=.9, b=.9, size=800, n=18)
    d = lerp(360, 255, k); gap = lerp(120, 8, k); hd = 8 * smooth(u, 1.2, 2.4); ja = figure(L, 'her', 540 - d, 1740, 1240, 1, P('stand', lean=3 + hd * .5, head=hd), vio=.95, wind=20, handF=(540 - gap - 46, 800), handB=(540 - gap - 40, 1010)); jb = figure(L, 'him', 540 + d, 1755, 1300, -1, P('stand', lean=3 + hd * .5, head=hd), vio=.95, wind=20, handF=(540 + gap + 46, 800), handB=(540 + gap + 40, 1010))
    L.ink.drawLine(540, -200, 540, 760, pen(1.6, .5 * k)); L.halo(540, 800, 330 + 120 * pu, PAL_V, .55 * k); rays(L, 540, 800, 60, 900, 20, (1, .82, 1), .14 + .14 * pu, u * .12); motes(L, 92, 60, (0, 0, 1080, 1920), (1, .8, 1), 1, 6, 50)
    a, b = ja['handF'], jb['handF']; c = L.pt(540, 1000); w = 10 * math.sin(L.t * 2); L.thread = through(a, (a[0] - 130, a[1] + 50), (c[0] - 70, c[1] - 60), (c[0] + 80, c[1] + 20 + w), (c[0] - 30, c[1] + 210), (c[0] - 120, c[1] + 90), (c[0] + 40, c[1] - 40), (b[0] + 130, b[1] + 40), b)

# ================================================================= OUTRO : the coin lands on its edge
def outro(L, u):
    L.night = 1; L.warp = 50; L.camera(1.8 * pendulum(L.b, 8) * (1 - smooth(u, 3, 6)), 1.06 + .012 * u, 540, 1000 + 12 * u); dm = 1 - .3 * smooth(u, 0, 5); cloud(L, 101, 7, (-100, 500, 500, 1900), r=.42 * dm, b=.22 * dm, a=.8, size=(260, 520)); cloud(L, 102, 7, (580, 500, 1180, 1900), b=.42 * dm, r=.22 * dm, a=.8, size=(260, 520)); L.halo(540, 820, 560, PAL_V, .16 + .14 * pulse(L.b)); br = 5 * math.sin(L.t * 1.9)
    ja = figure(L, 'her', 455, 1500 + br * .3, 1000, -1, P('back', head=-8, armB=(-30, 6)), vio=.55, wind=6, shadow=.3); jb = figure(L, 'him', 628, 1510 - br * .3, 1055, 1, P('back', head=-8, armB=(-30, 6)), vio=.55, wind=6, shadow=.3); L.ink.drawLine(120, 1782, 960, 1782, pen(1.4, .35))
    # falls on beat 1, bounces on 2 and 3, stands on its edge on beat 4
    r = 138; gy = 1782 - r; f = u - math.floor(u); y = gy - (1500 * (1 - ease_in(clamp(u)) ** .8) if u < 1 else {1: 330, 2: 130, 3: 34}.get(int(u), 0) * 4 * f * (1 - f)); th = math.pi * .5 + math.pi * (4 * (1 - ease_out(u / 4.0))) if u < 4 else math.pi * .5; th -= .34 * smooth(u, 3.2, 4.0) - .10 * math.exp(-1.6 * max(0, u - 4)) * math.sin(max(0, u - 4) * 9); wb = 5 * math.exp(-2.2 * max(0, u - 4)) * math.sin((u - 4) * 13) if u > 4 else 0
    L.blob(540, 1788, 60 + 70 * clamp(1 - (gy - y) / 500), 12, .5, .5, 0, .5, c=L.form); L.save(); L.rotate(wb, 540, 1782); coin(L, 540, y, r, th, 'v', vio=.35 + .65 * smooth(u, 2, 4), thick=.20, blank=smooth(u, 3.0, 3.8)); L.restore()
    if u >= 1:
        q = clamp((u - math.floor(min(u, 4))) / 1.2); R = 220 * ease_out(q)
        if R > 3: L.ink.drawOval(skia.Rect.MakeXYWH(540 - R, 1782 - R * .16, 2 * R, R * .32), pen(2, .7 * (1 - q)))
    L.halo(540, y, 240, PAL_V, .35 + .4 * smooth(u, 3.8, 4.1) * (1 - .5 * smooth(u, 4.1, 5))); motes(L, 103, 26, (0, 200, 1080, 1800), PAL_V, .6, 4); L.fade = smooth(u, 5.0, 7.0); L.thread_a = lerp(1, .42, smooth(u, 6.6, 8.0)); a, b = ja['handF'], jb['handF']; L.thread = hang(a, b, 190 + 3 * br, 10 * (1 - smooth(u, 3, 7)), L.t)

# ================================================================= TIMELINE (bars)
SHOTS = [
 (0, intro, None, 0), (3, market_wide, 'coin', .9), (4, market_meet, 'cut', 0), (5, seed_scene, 'bleed_light', 1.0), (6, flower_scene, 'cut', 0), (7, wish, 'bleed_cold', 1.0), (8, rewind, 'tear', 1.3), (9, apartment, 'bleed_cold', 1.0), (10, her_table, 'shake', .8),
 (11, chess_wide, 'coin', .8), (12, chess_close, 'cut', 0), (13, chorus_push, 'shake', .8), (14, chorus_pull, 'coin', .7), (15, voice, 'cut', 0), (16, chorus_tug, 'shake', .7),
 (17, name_pov, 'bleed', 1.2), (18, splinter, 'cut', 0), (19, ice_honey, 'coin', .7), (20, cannot_tell, 'bleed_light', .9), (21, dont_look, 'shake', .7), (22, own_army, 'tear', 1.0),
 (23, glass_her, 'coin', .8), (24, glass_him, 'coin', .7), (25, symmetry, 'bleed', 1.0), (27, overlay, 'cut', 0), (28, taut, 'shake', .8), (29, cannot_part, 'cut', 0), (30, palms, 'bleed', 1.0), (31, outro, 'bleed', 1.1)]
