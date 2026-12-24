"""The film, section by section.  Every shot is f(g, b, n, gb):
b = beats since the cut, n = length in beats, gb = beat in the whole film."""
from rig import *
from lyrics import CHANT, imprint

def T_(gb): return gb * BEAT
def melt(gb): return clamp((gb / 340) ** 1.15)
def half(b): return pulse(b, 2, 4)            # verses breathe on 1 and 3
FULL = rect(-400, -400, 1880, 2720)

def icicles(g, x0, x1, y, lo, hi, seed, n=16, cool=.75, t=0):
    for i in range(n):
        x = lerp(x0, x1, (i + .5 * rnd(seed, i)) / n); w = lerp(16, 38, rnd(seed, i, 1)); L = lerp(lo, hi, rnd(seed, i, 2) ** 2)
        p = P((x - w / 2, y - 4), (x + w / 2, y - 4), (x + w * .12, y + L * .6), (x, y + L), (x - w * .16, y + L * .5))
        g.fill(p, 0, cool, 0, g.st(LIN, 86, 7), grad=('lin', (x - w / 2, y), (x + w / 2, y), [1, .55, .1]))
        g.line(p, 2, .9, .5)
def frost(g, x, y, r, seed, t=0, tone=.95, cool=.45, w=3):
    """fern-like frost growing from a corner"""
    for i in range(7):
        a = seed + i * .23 + .1 * nz(i, 3); L = r * (.55 + .45 * rnd(seed, i))
        g.poly([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], w, tone, cool)
        for k in range(2, 8):
            q = k / 8; px, py = x + math.cos(a) * L * q, y + math.sin(a) * L * q; l2 = L * .24 * (1.1 - q)
            for sg in (-1, 1): g.poly([(px, py), (px + math.cos(a + sg * .8) * l2, py + math.sin(a + sg * .8) * l2)], w * .7, tone, cool)
def peaks(g, y, amp, n, seed, tone, cool=.5, x0=-200, x1=1280, grow=1., base=700, per=11, lit=.95, ember=0.):
    """woodcut mountain range: every peak has a lit and a dark flank"""
    for i in range(n):
        w = (x1 - x0) / n * 1.7; x = lerp(x0, x1, (i + .5) / n) + (rnd(seed, i) - .5) * w * .4; h = amp * (.55 + .6 * rnd(seed, i, 1)) * grow
        top = (x + (rnd(seed, i, 2) - .5) * w * .2, y - h); L, R = (x - w * .62, y + 30), (x + w * .62, y + 30)
        jl = [(lerp(L[0], top[0], q) + (rnd(seed, i, q, 3) - .5) * w * .1, lerp(L[1], top[1], q)) for q in (.3, .55, .8)]
        jr = [(lerp(top[0], R[0], q) + (rnd(seed, i, q, 4) - .5) * w * .1, lerp(top[1], R[1], q)) for q in (.2, .45, .7)]
        rid = [(top[0] + (rnd(seed, i, q, 6) - .5) * w * .26, lerp(top[1], y + 30, q)) for q in (.3, .6, 1)]
        g.fill(P(L, *jl, top, *jr, R, (R[0], y + base), (L[0], y + base)), 0, cool, 0, g.st(LIN, 62, per), grad=('lin', (0, y - h), (0, y + base * .5), [tone * .5, tone * .15]))
        g.fill(P(L, *jl, top, *rid), 0, cool, ember, g.st(LIN, -58, per), grad=('lin', top, L, [lit, lit * .5]))
        g.poly([L, *jl, top, *jr, R], 3.4, 1, cool * .6, ember)
def flag_ground(g, y, tone=.7, cool=.6, ang=3, per=13, h=1400, fade=.15):
    g.fill(rect(-900, y, 2900, h), 0, cool, 0, g.st(LIN, ang, per, rough=.7, ln=140), grad=('lin', (0, y), (0, y + 700), [tone, fade]))
def glitch(g, b, gb, amt=1., hits=(0,)):
    v = max([math.exp(-7 * (b - h)) if b >= h else 0 for h in hits]); g.fx['glitch'] = amt * v; g.fx['gseed'] = int(gb * 8)

# =============================================================== A  icy bedroom
def moon_window(g, t, y=-760):
    w = rect(200, y - 520, 680, 1000)
    g.fill(rect(160, y - 560, 760, 1080), .0, .6, 0, g.st(LIN, 90, 10), grad=('lin', (160, 0), (920, 0), [.7, .1]))
    g.line(rect(160, y - 560, 760, 1080), 4, 1, .4)
    g.fill(w, 0, .75, 0, g.st(LIN, 0, 12, rough=.4, ln=200), grad=('lin', (0, y - 520), (0, y + 480), [.25, .8]))
    g.fill(circ(600, y - 230, 130), 1, .05, 0); g.fill(circ(650, y - 262, 26), .1, .3); g.fill(circ(560, y - 190, 17), .1, .3)
    g.light(circ(600, y - 230, 420), cool=.5, grad=('rad', (600, y - 230), 420, [.5, .5, 0], [0, .3, 1]))
    g.save(); g.clip(w); peaks(g, y + 430, 210, 5, 3, .4); snow(g, 50, t, 1, 90, 5, .2, y0=y - 520, y1=y + 480); g.restore()
    for x in (540,): g.fill(rect(x - 11, y - 520, 22, 1000), 0); 
    g.fill(rect(200, y - 40, 680, 22), 0); g.line(w, 5, .9, .4)
    frost(g, 206, y + 474, 330, -1.45); frost(g, 874, y - 514, 300, 1.75); frost(g, 874, y + 474, 230, -3.05); frost(g, 206, y - 514, 210, .2)
def bedroom(g, t, gb, smoke_a=0.):
    g.fill(rect(-300, -2200, 1700, 3500), .13, .85, 0, g.st(LIN, 90, 15, rough=.8, ln=240))
    for i in range(8): g.poly([(-60 + i * 172, -2200), (-60 + i * 172, 1290)], 3, .45, .8)
    moon_window(g, t); icicles(g, 160, 920, -238, 50, 260, 4, 20)
    beam = P((230, -200), (850, -200), (1130, 1500), (-20, 1500))
    g.light(beam, cool=.8, grad=('lin', (540, -250), (540, 1500), [.42, .20]))
    # floor of ice
    g.fill(rect(-300, 1290, 1700, 900), 0, .8, 0, g.st(LIN, 2, 14, rough=.8, ln=170), grad=('lin', (0, 1290), (0, 1900), [.55, .1]))
    for i in range(6):
        x = 80 + i * 190; g.poly([(x, 1300), (x + 50 - 40 * rnd(i), 1460), (x - 40 + 90 * rnd(i, 2), 1640), (x + 10, 1920)], 3, .8, .6)
    # bed
    for x in (90, 990): g.body(rect(x - 14, 820 if x < 500 else 930, 28, 640), rw=18, rim=.9); g.body(circ(x, 806 if x < 500 else 916, 26), rw=14)
    for i in range(5): g.body(rect(90, 880 + i * 54, 12, 12), rw=6) if False else None
    g.body(smooth([(84, 1180), (300, 1156), (560, 1168), (820, 1150), (1000, 1172), (1006, 1290), (980, 1372), (540, 1384), (96, 1372), (76, 1280)], k=.7), .22, 1.0, -.3, -1, 60, .55, 0, 12, 11)
    for i in range(9): g.line(smooth([(130 + i * 100, 1190), (150 + i * 96, 1260), (120 + i * 102, 1360)], False), 3, .75, .5)
    icicles(g, 100, 990, 1374, 30, 130, 9, 22)
    g.body(smooth([(112, 1160), (130, 1080), (240, 1060), (330, 1090), (336, 1160), (220, 1182)]), .3, 1, -.4, -1, 40, .4, 0, 24, 10)
def A1(g, b, n, gb):
    t = T_(gb); q = ease(b / n * 1.06)
    g.cam(540, lerp(-900, 960, q), 1 + .04 * q + .006 * half(b))
    bedroom(g, t, gb)
    a = ss(5, 8, b)
    if a > 0: plume(g, 700, 1010, 620, 150, t, .9 * a, 3)
    with g.at(470, 1170, 1.16): seated(g, t, melt(gb), lx=-.2, ly=-1)
    snow(g, 26, t, 5, 60, 4)
def A2(g, b, n, gb):
    t = T_(gb); u = b / n
    g.cam(540, 960 - 30 * u, 1 + .05 * u + .008 * half(b), -.6 + u)
    g.fill(FULL, 0, .9, 0, g.st(RAYS, 0, 130, rough=.8, ln=140, o=(540, 1300)), grad=('rad', (540, 1200), 1300, [.0, .12, .42], [0, .4, 1]))
    frost(g, -30, -30, 520, .3); frost(g, 1110, -30, 460, 1.7); icicles(g, -20, 1100, -10, 60, 300, 6, 20)
    a = ss(0, 2.5, b)
    plume(g, 285, 1500, 1150, 190, t, .9, 1, 8, 2); plume(g, 800, 1500, 1200, 190, t, .9, 2, 8, 2)
    w = smooth([(140, 800), (300, 700), (540, 760), (790, 690), (950, 800), (820, 900), (540, 860), (260, 900)])
    g.smoke(w, .75 * a, 16)
    # inside the smoke: a parent and child, hand in hand
    adult(g, 455, 770, 1.12, a); kid(g, 640, 772, 1.15, .5, ss(1, 4, b))
    g.smoke_line(smooth([(560, 600), (585, 640), (610, 640)], False), 16, a)
    g.fx.update(smoke_warp=7, erode=.16, rise=t * 60)
    with g.at(540, 2230, 1.62):
        hero(g, t, melt(gb), arms=(((-150, -330), (-128, -432)), ((150, -330), (128, -432))), beat=half(b), head=-1)
def A3(g, b, n, gb):
    t = T_(gb); u = b / n
    g.cam(540, 960 + 20 * u, 1.0 + .06 * u)
    g.fill(FULL, 0, .9, 0, g.st(RING, 0, 17, rough=.6, o=(540, 760)), grad=('rad', (540, 760), 1250, [0, .06, .3], [0, .55, 1]))
    g.fx.update(smoke_warp=6, erode=.14, rise=t * 55, bloom=.7)
    g.smoke(smooth([(-60, 1420), (200, 1340), (500, 1390), (800, 1320), (1140, 1400), (1140, 1560), (700, 1640), (300, 1600), (-60, 1650)]), .85, 22)
    # the tree and the swing
    g.smoke(ribbon([(180, 1420), (205, 1150), (180, 900), (230, 640)], [110, 74, 62, 40]), 1, 4)
    g.smoke(ribbon([(215, 700), (420, 560), (640, 545), (860, 590)], [50, 40, 30, 12]), 1, 4)
    for x, y, r in ((190, 480, 190), (400, 420, 170), (620, 430, 140), (60, 620, 130), (800, 500, 100)): g.smoke(circ(x, y, r, r * .72), .72, 26)
    a = 24 * math.sin(b * math.pi / 2)
    with g.at(600, 548, 1, a):
        g.smoke_line(P((-46, 0), (-46, 590), close=False), 8, 1, 1); g.smoke_line(P((46, 0), (46, 590), close=False), 8, 1, 1)
        g.smoke(rect(-70, 585, 140, 16), 1, 1); kid(g, 0, 640, 1.35, .9, 1)
    adult(g, 905, 1400, 1.35, .95, True, -1)
    embers(g, 26, t, seed=4)
def A4(g, b, n, gb):
    t = T_(gb); u = b / n; tug = math.sin(b * math.pi / 2) * 34 + 14 * nz(b * 3, 2)
    g.cam(540 + tug * .25, 960, 1 + .06 * u + .012 * half(b), tug * .03)
    g.fill(FULL, 0, .9, 0, g.st(LIN, 90, 14, rough=.8, ln=200), grad=('lin', (0, 0), (1080, 0), [.30, .04, .04, .30]))
    g.light(rect(-300, -300, 760, 2500), ember=1, grad=('lin', (-100, 960), (480, 960), [.45, 0]))
    with g.at(540 + tug * .4, 2360, 2.95): hero(g, t, melt(gb), icev=False, legs=False, rim=.8, rw=1) if False else hero(g, t, melt(gb), icev=False, legs=False, rim=.8)
    k = half(b)
    ice(g, 540 + tug, 985, 215, melt(gb), .16 * u, t, beat=k)
    # love: open, warm.  hatred: clenched, cold.
    pl = lerp(-420, 0, eout(b / 1.5)); 
    with g.at(150 + pl + tug * .9, 1120, 1.55, -12 + 3 * math.sin(t * 2)): hand(g, .16 + .05 * k, .7, .9, 1., .2, -1, 0, 1, base=.10, per=8)
    ph = lerp(420, 0, eout((b - 1) / 1.2))
    with g.at(950 + ph + tug * .9, 850, -1.55, 0, 1.55):
        g.rot(8); hand(g, .72 + .12 * k, 1.5, 1.2, 1.2, .2, -1, .1, 0, base=.0, per=7)
    embers(g, 14, t, 0, 540, 600, 1500, 3)
def A5(g, b, n, gb):
    t = T_(gb); u = b / n; k = pulse(b, 1, 5); q = 10 * k
    g.cam(540 + q * nz(b * 9, 1), 960 + q * nz(b * 9, 2), 1.02 + .10 * u + .02 * k, 2 * nz(b * 4, 5) * k)
    g.fill(FULL, 0, .95, 0, g.st(RAYS, 0, 110, rough=.7, ln=100, o=(540, 960)), grad=('rad', (540, 960), 1150, [0, 0, .65], [0, .35, 1]))
    tug = 26 * math.sin(b * math.pi)
    ice(g, 540 + tug, 960, 400, melt(gb), .3 + .25 * u, t, cavity=False, beat=k)
    with g.at(40 + tug, 1300, 2.3, -30): hand(g, .30, .5, .8, 1, .4, -1, 0, 1, base=.12, per=6)
    with g.at(1040 + tug, 650, -2.3, 0, 2.3): g.rot(-28); hand(g, .85, 1.3, 1.1, 1.2, .3, -1, .1, 0, per=5)
    embers(g, 16, t, 0, 640, 500, 1700, 8, 120)

# =============================================================== B  the party
def beams(g, t, b, n=6, y=-40, a=.4, seed=0, cx=540):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 190; th = math.radians(90 + 32 * math.sin(b * math.pi / 4 * (1 if i % 2 else -1) + i * 1.3 + seed))
        dx, dy = math.cos(th), math.sin(th); L = 1900; w = 210
        g.light(P((x - 10, y), (x + 10, y), (x + dx * L + dy * w, y + dy * L - dx * w), (x + dx * L - dy * w, y + dy * L + dx * w)), cool=.75 if i % 2 else .3,
                grad=('lin', (x, y), (x + dx * L, y + dy * L), [a, a * .5, 0]))
def ball(g, x, y, r, t):
    g.poly([(x, -300), (x, y - r)], 5, .8, .5); c = circ(x, y, r); g.fill(c, 0); g.save(); g.clip(c)
    for i in range(-5, 6):
        yy = y + r * math.sin(i / 5.5 * 1.57); rr = r * math.cos(i / 5.5 * 1.57); h = r * .26 * math.cos(i / 5.5 * 1.4) + 4
        for k in range(9):
            a = (k / 9 * math.pi + t * .7) % math.pi; xx = x - math.cos(a) * rr; w = r * .30 * math.sin(a)
            v = .25 + .75 * rnd(i + 9, k, int(t * 4.8) % 5); g.fill(rect(xx - w / 2, yy - h / 2, w * .86, h * .84), v, .6 if v < .8 else .1)
    g.restore(); g.line(c, 4, 1, .4)
def crowd(g, gb, y, s, n, seed, tone, blur=70, cool=.75, t=0, x0=-60, x1=1140, gap=None, ghosts=4, lit=0.):
    st = g.st(LIN, 62, 11 if s > .9 else 8, rough=.5, ln=80)
    for i in range(n):
        x = lerp(x0, x1, (i + .5) / n) + 40 * (rnd(seed, i) - .5)
        if gap and abs(x - 540) < gap: continue
        d = 1 if rnd(seed, i, 6) > .5 else -1
        sway = math.sin(gb * 1.57 + i); vel = math.cos(gb * 1.57 + i)
        dancer(g, x + blur * sway * d, y, s, t, seed * 31 + i, tone, cool, st, 1, gb, lit * (.7 + .3 * rnd(seed, i, 7)), echo=d * (vel * .7 + .45) * blur * .42 / s)
def still(g, x, y, s, t, gb, **k):
    """the only sharp thing in the room"""
    k.setdefault('rim', 1.15); k.setdefault('lx', -.5); k.setdefault('ly', -1)
    with g.at(x, y, s): hero(g, 0, melt(gb), breathe=0, beat=pulse(gb, 1, 5), **k)
def B1(g, b, n, gb):
    t = T_(gb); k = pulse(b, 1, 5)
    g.cam(540, 960 + 12 * k, 1.0 + .05 * b / n + .018 * k)
    g.fill(FULL, 0, .85, 0, g.st(LIN, 90, 13, rough=.6, ln=200), grad=('lin', (0, -100), (0, 1500), [.10, .30]))
    beams(g, t, b, 6, -40, .55); ball(g, 540, 300, 135, t)
    crowd(g, gb, 1520, .84, 7, 1, .06, 44, .8, lit=.62); crowd(g, gb, 1800, 1.14, 6, 2, .04, 62, .7, gap=170, lit=.85)
    still(g, 540, 1700, 1.12, t, gb)
    crowd(g, gb, 2330, 1.55, 6, 3, .02, 90, .6, gap=360, lit=1.)
    glitch(g, b, gb, .8, (0, 3.5, 4))
def B2(g, b, n, gb):
    t = T_(gb); k = pulse(b, 1, 5)
    g.cam(540, 960, 1.0 + .04 * b / n + .02 * k, 1.5)
    g.fill(FULL, 0, .8, 0, g.st(RAYS, b * .2, 60, rough=.5, ln=200, o=(540, 760)), grad=('rad', (540, 760), 1300, [.95, .7, .25], [0, .3, 1]))
    crowd(g, gb, 1720, 1.25, 7, 11, .06, 50, .8, gap=130)
    still(g, 540, 2560, 2.45, t, gb, legs=False)
    for i in range(3):   # someone passing in front of the lens
        x = lerp(-700, 1800, ((b * .5 + i * .37) % 1))
        if abs(x + 120 - 540) < 520: continue
        for j in range(5): g.fill(circ(x + j * 60, 1700, 260, 520), .22, .8, 0, g.st(LIN, 0, 15, ln=300), alpha=.22)
    glitch(g, b, gb, 1., (0, 1.5, 3))
def B3(g, b, n, gb):
    t = T_(gb); k = pulse(b, 1, 5); g.cam(540, 960, 1.02 + .03 * k)
    g.fill(FULL, 0)
    hy = 700                                           # floor of light tiles
    for r in range(9):
        z0, z1 = 1 / (1 - r * .098), 1 / (1 - (r + 1) * .098); y0 = 2000 - (2000 - hy) * (1 - 1 / z0) * 1.13; y1 = 2000 - (2000 - hy) * (1 - 1 / z1) * 1.13
        for c in range(-5, 5):
            on = rnd(r, c, int(b * 2)) > .55; w0 = 270 / z0; w1 = 270 / z1
            g.fill(P((540 + c * w0 + 5, y0), (540 + (c + 1) * w0 - 5, y0), (540 + (c + 1) * w1 - 4, y1 + 4), (540 + c * w1 + 4, y1 + 4)), .8 if on else .16, .85 if (r + c) % 2 else .4, 0, g.st(LIN, 0, 12 - r * .8, ln=160))
    st = g.st(LIN, 0, 13, rough=.6, ln=300)
    for i in range(9):
        x = -40 + i * 145; 
        if abs(x - 540) < 170: continue
        ph = gb * .5 + rnd(i, 4); lift = abs(math.sin(ph * math.pi)) * 90; sw = 60 * math.sin(gb * 1.57 + i)
        for j in range(5):
            o = (j - 2) * 30; g.fill(union(limb([(x + o + sw, -100), (x + o + sw * .6, 700), (x + o, 1250 - lift + i % 3 * 90)], [170, 130, 84]), smooth([(x + o - 50, 1290 - lift + i % 3 * 90), (x + o - 40, 1220 - lift + i % 3 * 90), (x + o + 90, 1250 - lift + i % 3 * 90), (x + o + 120, 1295 - lift + i % 3 * 90)])), .34, .85, 0, st, alpha=.3)
    still(g, 540, 1560, 3.1, t, gb, lx=-1, ly=-.2)
    glitch(g, b, gb, 1., (0, 2, 2.5))
def B4(g, b, n, gb):
    t = T_(gb); k = pulse(b, 1, 5); g.cam(540, 960 - 20 * b / n, 1.02 + .07 * b / n + .018 * k)
    g.fill(FULL, 0, .7, 0, g.st(RAYS, -b * .1, 84, rough=.5, ln=200, o=(540, 820)), grad=('rad', (540, 820), 1350, [1, .95, .5, .1], [0, .16, .5, 1]))
    crowd(g, gb, 1540, .92, 7, 21, .10, 36, .8); crowd(g, gb, 1880, 1.3, 6, 22, .03, 56, .8, lit=.5, gap=130)
    still(g, 540, 1930, 1.5, t, gb, back=True, lx=0, ly=-1)
    crowd(g, gb, 2560, 1.9, 5, 23, .02, 100, .6, gap=400, lit=.95)
    glitch(g, b, gb, 1., (0, 3.5, 4, 6.5))
def B5(g, b, n, gb):
    t = T_(gb); k = pulse(b, .5, 3); g.cam(540, 960, 1.0 + .03 * k)
    g.fill(FULL, .1, .9, 0, g.st(LIN, 90, 13, ln=200)); beams(g, t, b, 4, -40, .6, 3)
    for sx in (0, 1):
        for r in range(4):
            x = 20 if not sx else 760; y = 20 + r * 400
            g.body(rect(x, y, 300, 384, 10), 0, 1, 1 if not sx else -1, -.4, 40, .6)
            for cy, rr in ((y + 110, 70), (y + 262, 104)):
                q = rr * (1 + .10 * pulse(b + r * .5, 1, 4)); c = circ(x + 150, cy, q)
                g.fill(c, 0, .7, 0, g.st(RING, 0, 10, o=(x + 150, cy)), grad=('rad', (x + 150, cy), q, [.9, .15, .6, .9], [0, .3, .7, 1])); g.line(c, 4, 1, .3)
    crowd(g, gb, 1660, .9, 5, 31, .05, 50, .8, x0=250, x1=830, gap=100, lit=.75)
    still(g, 540, 1640, .98, t, gb); crowd(g, gb, 2260, 1.4, 6, 33, .02, 80, .6, gap=330, lit=1.)
    glitch(g, b, gb, 1.1, (0, 1, 2.5, 3))
def B6(g, b, n, gb):
    t = T_(gb); k = pulse(b, 1, 5); g.cam(540, 960, 1 + .12 * b / n + .02 * k)
    with g.at(540, 2620, 3.5): hero(g, 0, melt(gb), icev=False, legs=False, breathe=0, rim=1, lx=-1, ly=-.6)
    for i in range(4):
        r = ((b + i) % 4) / 4 * 1250; g.light(cut(circ(540, 990, r + 60), circ(540, 990, max(1, r))), cool=.8, tone=1, alpha=.45 * (1 - r / 1250))
    ice(g, 540, 990, 260, melt(gb), .2 + .1 * b / n, t, beat=k)
    st = g.st(LIN, 0, 16, ln=300)
    for i in range(5):
        x = lerp(-800, 1900, (b * .45 + i * .23) % 1); sg = 1 if i % 2 else -1; x = x if sg > 0 else 1080 - x
        for j in range(5): g.fill(limb([(x + j * 46, 2100), (x + j * 46 + 40, 1500), (x + j * 46 - 30, 1000 + 200 * rnd(i))], [180, 150, 90]), .3, .85, 0, st, alpha=.2)
    glitch(g, b, gb, .9, (0, 1.5))

# =============================================================== C  the mother
def ember_room(g, x, y, r, a=.9, n=70, rot=0.):
    g.fill(FULL, 0, .9, 0, g.st(RAYS, rot, n, rough=.55, ln=160, o=(x, y)), grad=('rad', (x, y), 1700, [0, 0, .20], [0, .5, 1]))
    g.light(circ(x, y, r), ember=1, grad=('rad', (x, y), r, [a, a * .7, a * .22, 0], [0, .3, .65, 1]))
def C1(g, b, n, gb):
    t = T_(gb); u = b / n
    g.cam(540, 960 + 24 * u, 1.05 - .05 * u + .006 * half(b))
    ember_room(g, 560, 700, 1050, .85, 84, t * .02)
    arch = smooth([(300, 1240), (300, 560), (350, 330), (560, 210), (770, 330), (820, 560), (820, 1240)], False, .8); arch.close()
    g.fill(arch, 0, 0, 1, g.st(RAYS, t * .02, 110, rough=.4, ln=120, o=(560, 760)), grad=('rad', (560, 760), 640, [.30, .5, .85]))
    g.line(arch, 6, 1, 0, 1)
    sc = lerp(.98, .90, ease(u))
    with g.at(556, 1230, sc * .98): g.fill(xf(mother_path(t, 1), 0, 0, 0, 1.05), 0, 0, 1, ids=False, alpha=.0); g.line(mother_path(t, .6 + .4 * math.sin(t)), 40, 0); mother(g, t, 1.05, .6 + .4 * math.sin(t))
    plume(g, 330, 1250, 600, 80, t, .55, 5, 10, 2); plume(g, 800, 1250, 660, 80, t, .55, 6, 10, 2); g.fx.update(rise=t * 60, erode=.5)
    g.fill(rect(-300, 1236, 1700, 1100), 0, .85, 0, g.st(LIN, 0, 14, rough=.8, ln=180), grad=('lin', (0, 1240), (0, 1900), [.28, .10]))
    g.light(P((300, 1240), (820, 1240), (1000, 1900), (90, 1900)), ember=1, grad=('lin', (0, 1240), (0, 1860), [.75, 0]))
    for i in range(5): g.poly([(100 + i * 220, 1250), (60 + i * 240, 1480), (110 + i * 230 + 60 * rnd(i), 1900)], 3, .7, .7)
    r = ease(b / 3)
    with g.at(300 + 26 * u, 1700, .86): side(g, 0, stand=True, melt=melt(gb), lx=1, ly=-.6, hand_at=(lerp(60, 236, r), lerp(-330, -640, r)), t=t, curl=.05)
    embers(g, 26, t, 150, 950, 100, 1500, 6)
def C2(g, b, n, gb):
    t = T_(gb); u = b / n
    g.cam(540, 960, 1 + .06 * u + .008 * half(b), -2)
    ember_room(g, 1000, 620, 1250, .95, 90, 0)
    away = 230 * ease((b - 3) / 5); near = 46 * eout(b / 3)
    with g.at(1010 + away, 640 - away * .4, -1.75, 0, 1.75):
        g.rot(-22 - 6 * u); g.line(hand_path(.12, .8)[0], 34, 0); hand(g, .12, .8, 1, 1.15, .5, -1, 0, 1, base=.12, per=8)
    d = ss(3, 8, b); g.fx.update(rise=t * 60, erode=.62 - .3 * d, smoke_warp=30)
    plume(g, 700 + away, 640, 700, 200, t, d * .8, 9, 12, 3)
    q = 3 * math.sin(t * 22) * ss(3, 6, b)
    with g.at(74 + near + q, 1300 - near * .6, 1.75, -34): hand(g, .06 + .10 * d, 1, 1, 1.1, 1, -.6, .6, 0, per=9)
    embers(g, 24, t, 300, 1080, 200, 1500, 2, 90)
def C3(g, b, n, gb):
    t = T_(gb); u = b / n; st_ = math.floor(b) + eout((b % 1) * 4)   # one more crack on every beat
    k = pulse(b, 1, 6); g.cam(540 + 9 * k * nz(b * 9), 960, .98 + .16 * u + .014 * k, 1.5 * nz(b * 2, 3) * k)
    g.fill(FULL, 0, .9, 0, g.st(RAYS, 0, 100, rough=.6, ln=160, o=(540, 980)), grad=('rad', (540, 980), 1300, [.2, .2, .55]))
    with g.at(540, 2650, 3.6): hero(g, t, melt(gb), icev=False, legs=False, rim=.8, lx=1)
    body_light(g, 540, 2650, 3.6, circ(540, 980, 900), ember=1, grad=('rad', (540, 980), 900, [.55 * u, .2 * u, 0]))
    ice(g, 540, 980, 330, melt(gb), clamp(st_ / 8), t, core=.55 * u, beat=k)
    for i in range(10):
        if b > i * .8:
            q = b - i * .8; a = i * 2.4; r = 230 + 260 * eout(q / 3); x, y = 540 + math.cos(a) * r, 980 + math.sin(a) * r * .8 + 60 * q * q
            with g.at(x, y, 1, q * 60): g.fill(P((-18, -10), (12, -20), (20, 12), (-6, 18)), .9, .7); 

# =============================================================== D  race, fall, ground
def runner(g, x, y, s, ph, seed=0, **k):
    with g.at(x, y, s): side(g, ph, True, rim=.55, lx=-1, ly=-.7, hero_=False, melt=2, **k)
def D1(g, b, n, gb):
    t = T_(gb); u = b / n; sx = b * 520
    g.cam(540, 960, 1.04 + .015 * pulse(b, 1, 5), -1.5)
    g.fill(FULL, 0, .55, 0, g.st(LIN, 0, 14, rough=.6, ln=380), grad=('lin', (0, 200), (0, 1300), [.10, .55, .98], [0, .55, 1]))
    for l, (sp, y, a) in enumerate(((.12, 1080, 120), (.3, 1190, 150))):
        with g.at(-(sx * sp) % 900 - 900, 0): 
            for r in range(3): peaks(g, y, a, 4, 4 + l, .3, .6, r * 900, r * 900 + 900, base=300) if r * 900 - (sx * sp) % 900 < 2200 else None
    g.fill(rect(-400, 1290, 1900, 1100), 0, .7, 0, g.st(LIN, 0, 15, rough=.8, ln=420), grad=('lin', (0, 1290), (0, 1950), [.12, .62]))
    for i in range(4): g.poly([(-400, 1330 + i * i * 48 + i * 30), (1500, 1330 + i * i * 48 + i * 30)], 3 + i * 2, .9, .2)
    for i, (x, y, s, v) in enumerate(((640, 1370, .72, 60), (800, 1400, .8, 95), (420, 1440, .92, 85), (720, 1500, 1.04, 72), (520, 1590, 1.18, 90))):
        runner(g, x + v * b * .9 - 40, y, s, gb / 2.0 + rnd(i, 3), i)
    with g.at(300 - 14 * b, 1680, 1.32): side(g, gb / 2.6, True, melt=melt(gb), lx=1, ly=-.6, t=t, slump=.6)
    for i in range(16):
        y = 500 + 1300 * rnd(i, 1); x = 1400 - ((sx * 1.6 + 2600 * rnd(i, 2)) % 2600); g.poly([(x, y), (x + 260 + 200 * rnd(i, 3), y)], 3, .9, .4)
def D2(g, b, n, gb):
    t = T_(gb); sx = b * 900; g.cam(540, 960, 1.02 + .03 * pulse(b, 1, 5), 3)
    g.fill(FULL, 0, .6, 0, g.st(LIN, 0, 16, rough=.6, ln=420), grad=('lin', (0, 0), (0, 1500), [.15, .95]))
    g.fill(rect(-400, 1480, 1900, 900), 0, .7, 0, g.st(LIN, 0, 17, rough=.8, ln=420), grad=('lin', (0, 1480), (0, 1950), [.6, .1]))
    for i in range(3):
        with g.at(420 + i * 330 + b * (150 + 40 * i), 1500 + i * 30, 3.0): side(g, gb / 2 + i * .31, True, rim=.5, hero_=False, melt=2)
    with g.at(360 - 40 * b, 1650, 4.0): side(g, gb / 2.6, True, rim=1.1, lx=1, ly=-.6, melt=2)
    for i in range(22):
        ph = (b * .7 + rnd(i, 8)) % 1; g.fill(P((0, 0), (16, -8), (20, 10)), .9, .6) if False else g.fill(circ(300 - ph * 420 + 300 * rnd(i, 1), 1690 - 380 * ph * rnd(i, 2) + 300 * ph * ph, 9 * (1 - ph)), 1, .4)
def D3(g, b, n, gb):
    t = T_(gb); b *= 4 / n; f = clamp((b - 1.4) / 2.6); fy = 1500 * f * f
    g.cam(540, 960 + fy * .45, 1.03, 2 * f)
    g.fill(FULL, 0); g.fill(rect(-400, -600, 1900, 4000), 0, .55, 0, g.st(LIN, 0, 15, rough=.6, ln=380), grad=('lin', (0, 100), (0, 1420), [.15, 1]))
    for i, (x, v) in enumerate(((760, 300), (900, 260), (640, 280))): runner(g, x + v * b * .8, 1330 - 10 * i, .62, gb / 2 + i * .3)
    st = g.st(LIN, 74, 14, rough=.7)
    g.fill(P((880, 1330), (1600, 1330), (1600, 3600), (960, 3600), (930, 2300), (980, 1800), (900, 1560)), 0, .6, 0, st, grad=('lin', (880, 0), (1500, 0), [.75, .05]))
    g.poly([(1600, 1330), (880, 1330), (900, 1560), (980, 1800), (930, 2300)], 5, 1, .3)
    g.fill(P((-500, 1500), (420, 1500), (450, 1640), (380, 1900), (430, 2400), (380, 3600), (-500, 3600)), 0, .6, 0, st, grad=('lin', (420, 0), (-200, 0), [.75, .05]))
    g.poly([(-500, 1500), (420, 1500), (450, 1640), (380, 1900), (430, 2400)], 5, 1, .3)
    for i in range(9):   # the edge gives way
        q = max(0, b - 1.2 - .12 * i); 
        with g.at(440 + 34 * (i % 5) - 40, 1530 + 30 * (i // 3) + 260 * q * q, 1, q * 70 * (1 if i % 2 else -1)): g.body(P((-46, -34), (30, -44), (52, 20), (-10, 48), (-50, 16)), .1, 1, rw=20)
    x = lerp(130, 500, clamp(b / 1.6)) + 90 * f
    with g.at(x, 1500 + fy, 1.05):
        g.tr(0, -300); g.rot(70 * ease(f)); g.tr(0, 300)
        side(g, gb / 2.6, True, melt=melt(gb), lx=1, ly=-.6, t=t)
FALLARMS = (((-168, -500), (-150, -620)), ((170, -480), (190, -600)))
def D4(g, b, n, gb):
    t = T_(gb); u = b / n; bar = int(b / n * 3); q = b % (n / 3); v = 760; cy = b * v + 60 * b * b * .3
    zz = (1.0, 1.55, .66)[min(bar, 2)]; dark = 1 - .75 * u
    g.cam(540, 960, zz * (1 + .03 * q / 4 + .015 * pulse(b, 2, 4)), (-3, 4, 0)[min(bar, 2)] * (1 - q / 4))
    g.fill(rect(-1200, -1400, 3500, 4800), 0, .75, 0, g.st(LIN, 90, 17, rough=.8, ln=500), grad=('lin', (0, -300), (0, 1700), [.80 * dark, .12 * dark, .0]))
    for lay, (sp, inset, tn) in enumerate(((.45, 210, .22), (1.0, 60, .75))):   # shaft walls streaming upwards
        off = cy * sp
        for sx in (-1, 1):
            i0 = int((off - 1500) // 260); pts = []
            for i in range(i0, i0 + 20):
                y = i * 260 - off + 200; d = inset + 150 * rnd(i, sx + 2, lay); pts.append((540 + sx * (560 - d), y))
            wall = P((540 + sx * 1900, pts[0][1]), *pts, (540 + sx * 1900, pts[-1][1]))
            with g.at(0, -off % (260 * 64)): st = g.st(LIN, 20 * sx, 15, rough=.7, ln=100)
            g.fill(wall, 0, .7, 0, st, grad=('lin', (540 + sx * 420, 0), (540 + sx * 1000, 0), [tn * (.45 + .55 * dark), .03]))
            g.line(P(*pts, close=False), 4 if lay else 3, .95 if lay else .5, .5)
            if lay:
                for (x, y), i in zip(pts, range(i0, i0 + 20)): g.poly([(x, y), (x + sx * 160, y + 60 - 130 * rnd(i, 5)), (x + sx * 420, y + 30)], 3, .8, .6)
    for i in range(26):
        y = 2400 - ((cy * 1.7 + 4000 * rnd(i, 2)) % 4000); x = 200 + 680 * rnd(i, 1); g.poly([(x, y), (x, y + 200 + 260 * rnd(i, 3))], 3, .8, .5)
    for i in range(10):
        y = 1800 - ((b * 90 * (1 + rnd(i)) + 1900 * rnd(i, 7)) % 1900); 
        with g.at(230 + 640 * rnd(i, 4), y, 1 + rnd(i, 5), b * 40 + i * 50): g.fill(P((-18, -12), (14, -20), (22, 10), (-6, 20)), .9, .75)
    with g.at(540 + 40 * math.sin(b * .6), 940 + 40 * math.sin(b * .8), 1.12, -24 + b * 204 / n):
        g.tr(0, 420); s = .3 * math.sin(b * .9)
        hero(g, t, melt(gb), arms=FALLARMS, step=1, walk=.35 + s, ly=-1, lx=-.4, rim=1.2)
def D5(g, b, n, gb):
    t = T_(gb); im = math.exp(-2.2 * b); g.cam(540 + 26 * im * nz(b * 14), 960 + 26 * im * nz(b * 14, 4), 1.16 - .1 * eout(b / 4))
    g.fill(FULL, 0, .8, 0, g.st(RING, 0, 19, warp=9, rough=.7, o=(540, 900)), grad=('rad', (540, 900), 1250, [.75, .4, .10]))
    for i in range(4):
        q = b - i; 
        if q > 0: r = 260 + 420 * q; g.light(cut(circ(540, 900, r + 90), circ(540, 900, r)), cool=.4, alpha=.6 * max(0, 1 - q / 3))
    for i in range(13):
        a = i / 13 * 6.283 + .3 * rnd(i); L = (320 + 620 * rnd(i, 2)) * eout(b * 2.5); p = [(540, 900)]
        for m in range(1, 7): p.append((540 + math.cos(a + .3 * (rnd(i, m) - .5)) * L * m / 6, 900 + math.sin(a + .3 * (rnd(i, m) - .5)) * L * m / 6))
        g.poly(p, 11, 0); g.poly(p, 3.5, 1, .3)
    with g.at(540, 1230, 2.5 + .25 * im, -90): hand(g, .0, 1.5, 1.1, 1.15, 1, -.3, .5, per=6)
    for i in range(24):
        a = rnd(i) * 6.28; r = 300 + 900 * eout(b / 3) * rnd(i, 1); g.fill(circ(540 + math.cos(a) * r, 900 + math.sin(a) * r, 8 * (1 - b / 5) * rnd(i, 3) + 1), 1, .3)
def pit(g, t, u):
    g.fill(FULL, 0)
    g.fill(rect(-400, -1500, 1900, 3900), 0, .8, 0, g.st(LIN, 90, 16, rough=.8, ln=300), grad=('lin', (0, -600), (0, 1500), [.5, .08]))
    g.light(P((400, -900), (680, -900), (930, 1560), (150, 1560)), cool=.45, grad=('lin', (0, -700), (0, 1560), [.8, .35]))
    for sx in (-1, 1):
        pts = [(540 + sx * (470 - 130 * rnd(i, sx + 3) - i * 6), 1660 - i * 210) for i in range(16)]
        g.fill(P((540 + sx * 1200, 1700), *pts, (540 + sx * 1200, -1700)), 0, .75, 0, g.st(LIN, 16 * sx, 14, rough=.7), grad=('lin', (540 + sx * 330, 0), (540 + sx * 800, 0), [.62, .02]))
        g.line(P(*pts, close=False), 4, 1, .4)
    g.fill(circ(540, 1640, 900, 210), 0, .6, 0, g.st(RING, 0, 16, rough=.7, o=(540, 1640)), grad=('rad', (540, 1640), 620, [.95, .55, .08]))
    g.fill(rect(-400, 1800, 1900, 900), 0)
def D6(g, b, n, gb):
    t = T_(gb); u = b / n; q = ease((b - 10) / 8.5)
    g.cam(540, 960 - 60 * ease((b - 14) / 6), 1.12 - .08 * u + .006 * half(b)); pit(g, t, u)
    lo = ((-150, -330), (-120, -196)); hi = ((-128, -318), (-120, -214)); c = lerp(210, 0, q)
    L = tuple((lerp(a[0], d[0], q), lerp(a[1], d[1], q)) for a, d in zip(lo, hi)); R = tuple((-x, y) for x, y in L)
    g.fill(circ(540, 1652, 190, 34), 0)
    with g.at(540, 1660, 1.18): hero(g, t, melt(gb), arms=(L, R), crouch=c, lean=0, lx=0, ly=-1, rim=1.2, head=3 * (1 - q))
    snow(g, 34, t, 4, 60, 4)

# =============================================================== E  classroom, the Atlas
def map_art(g, t, grow, route, x0=150, y0=420, w=780, h=1000):
    R = rect(x0, y0, w, h); g.fill(R, .93, .12, 0, g.st(LIN, 1, 12, rough=.25, ln=300)); g.save(); g.clip(R)
    X = lambda u: x0 + u * w; Y = lambda v: y0 + v * h
    coast = [(X(-.1), Y(.62)), (X(.05), Y(.52)), (X(.14), Y(.40)), (X(.22), Y(.33)), (X(.27), Y(.24)), (X(.36), Y(.245)), (X(.5), Y(.225)), (X(.66), Y(.195)), (X(.82), Y(.185)), (X(.93), Y(.21)), (X(.96), Y(.29)), (X(1.1), Y(.33))]
    sea = P(*coast, (X(1.1), Y(-.1)), (X(-.1), Y(-.1)))
    g.fill(sea, .52, .95, 0, g.st(LIN, 0, 12, warp=8, rough=.4)); g.line(smooth(coast, False), 7, 0); 
    for k in (18, 38): g.line(smooth([(x - k * .3, y - k) for x, y in coast], False), 3, .9, .6)
    for r, (yy, amp, nn, sd) in enumerate(((.42, 70, 7, 2), (.52, 105, 6, 5), (.65, 150, 5, 9), (.80, 130, 5, 12))):
        a = X(.10 + .03 * r); c = X(1.02); dy = (a - c) * -.12
        for i in range(nn):
            u = (i + .5) / nn; x = lerp(a, c, u); y = Y(yy) - u * 80; hh = amp * (.7 + .6 * rnd(sd, i)) * (.25 + .75 * grow) * (1 + .05 * math.sin(t * 2 + i)); ww = w / nn * .72
            top = (x + 10 * (rnd(sd, i, 2) - .5), y - hh)
            g.fill(P((x - ww, y), top, (x + ww, y)), 0, .7, 0, g.st(LIN, 60, 8), grad=('lin', (x, 0), (x + ww, 0), [.02, .3]))
            g.fill(P((x - ww, y), top, (x - ww * .1, y - hh * .5), (x + ww * .12, y)), .95, .35, 0, g.st(LIN, -56, 8, rough=.5)); g.poly([(x - ww, y), top, (x + ww, y)], 4, 0)
    rt = smooth([(X(.18), Y(.93)), (X(.34), Y(.80)), (X(.30), Y(.66)), (X(.52), Y(.60)), (X(.62), Y(.47)), (X(.80), Y(.37)), (X(.74), Y(.27))], False)
    if route > .01:
        g.line(rt, 18, 0, trim=(0, route)); g.line(rt, 9, 1, 0, 1, trim=(0, route))
        g.light(circ(X(.5), Y(.6), 420), ember=1, grad=('rad', (X(.5), Y(.6)), 420, [.0, 0]))
    g.restore(); g.line(R, 5, 1, .3)
    for y in (y0 - 14, y0 + h + 14): g.body(rect(x0 - 46, y - 17, w + 92, 34, 16), .1, 1, -.2, -1, 18)
def pupil(g, x, y, s, seed, t, tone=0):
    with g.at(x, y, s):
        b = smooth([(-28, -196), (-92, -160), (-112, -60), (-116, 60), (116, 60), (112, -60), (92, -160), (28, -196)]); hd = circ(6 * nz(t * .4 + seed), -262, 56, 66)
        g.body(b, tone, .85, -1, -.5, 44, .6, ang=70, per=10); g.body(hd, tone, .85, -1, -.5, 26, .6, ang=50 if seed % 2 else 110, per=7)
        g.body(rect(-170, 30, 340, 26, 4), .15, 1, -.3, -1, 14, .4); 
        for sx in (-1, 1): g.body(rect(sx * 140 - 7, 56, 14, 180), rw=8)
def E1(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960 - 26 * u, 1 + .05 * u + .006 * half(b))
    g.fill(FULL, .22, .8, 0, g.st(LIN, 90, 15, rough=.7, ln=260)); g.fill(P((-400, 1230), (1500, 1230), (1500, 2400), (-400, 2400)), .16, .7, 0, g.st(LIN, 0, 16, rough=.7, ln=200))
    bd = rect(120, 560, 500, 400); g.fill(bd, .05, .7, 0, g.st(LIN, 8, 14)); g.line(bd, 9, 1, .2)
    g.line(circ(260, 760, 84), 4, .9, .1); g.poly([(260, 760), (344, 760)], 4, .9, .1); g.poly([(400, 860), (480, 650), (570, 860), (400, 860)], 4, .9, .1); g.line(smooth([(150, 900), (250, 880), (330, 910), (420, 890)], False), 3, .8, .1)
    with g.at(706, 520, .30): map_art(g, t, .3 + .7 * ss(4, 8, b), ss(3, 8, b), 0, 0, 900, 1300)
    g.light(circ(840, 710, 420), ember=1, grad=('rad', (840, 710), 420, [.5 * ss(2, 8, b), 0]))
    w = P((-60, 260), (64, 330), (64, 1000), (-60, 1090)); g.fill(w, .95, .15); g.light(P((64, 330), (64, 1000), (900, 1900), (500, 1200)), cool=.3, grad=('lin', (60, 700), (800, 1500), [.5, 0]))
    for x, y, s, sd in ((250, 1190, .56, 1), (500, 1180, .56, 2), (760, 1190, .56, 3), (150, 1330, .78, 4), (500, 1330, .78, 5), (850, 1330, .78, 6)): pupil(g, x, y, s, sd, t)
    g.fill(rect(-400, 1500, 1900, 900), 0, alpha=.55, ids=False)
    with g.at(540, 2170, 1.42): hero(g, t, melt(gb), back=True, legs=False, rim=1.15, lx=.7, ly=-.8, arms=(((-150, -300), (-90, -250)), ((150, -300), (90, -250))), head=1)
    [g.body(rect(300, 1660 + i * 86, 480, 40, 10), .1, 1, -.2, -1, 18, .4) for i in range(3)]; [g.body(rect(x, 1640, 30, 500), rw=12) for x in (286, 764)]
def E2(g, b, n, gb):
    t = T_(gb); u = b / n; gr = eout(b / 5, 2); g.cam(540, 960 - 40 * u, 1.0 + .16 * ease(u) + .01 * half(b), -1.2 + 1.5 * u)
    g.fill(FULL, 0, .9, 0, g.st(RAYS, 0, 100, rough=.6, ln=150, o=(540, 920)), grad=('rad', (540, 920), 1200, [.0, .1, .45], [0, .5, 1]))
    g.light(circ(540, 920, 1000), ember=1, grad=('rad', (540, 920), 1000, [.5 * u, .42 * u, 0], [0, .6, 1]))
    map_art(g, t, gr * 1.35, ease(b / 7)); embers(g, 24, t, 150, 930, 400, 1450, 7, 80, ss(1, 4, b))
def sun(g, x, y, r, a=1., ember=1., n=60, reach=2.6, rot=0):
    g.light(circ(x, y, r * reach), ember=ember, cool=.1, grad=('rad', (x, y), r * reach, [a, a * .6, 0], [0, .4, 1])); g.fill(circ(x, y, r), 1, 0, ember)
def tracks(g, xs, y, s, age, side_=True, tone=0.):
    pass
def E3(g, b, n, gb):
    t = T_(gb); u = b / n; wx = b * 74; g.cam(540, 960, 1.02 + .03 * u + .006 * half(b))
    g.fill(FULL, 0, .7, 0, g.st(RAYS, .1, 96, rough=.5, ln=180, o=(640, 800)), grad=('lin', (0, 0), (0, 1200), [.12, .62])); sun(g, 640, 760, 92, .8, 1)
    with g.at(-wx * .15, 0): peaks(g, 1130, 420, 6, 7, .5, .55, -200, 1500, per=13)
    with g.at(-wx * .4, 0): peaks(g, 1330, 330, 7, 14, .3, .8, -200, 1900, per=12, lit=.8)
    g.fill(rect(-400, 1360, 1900, 1100), 0, .22, 0, g.st(LIN, 4, 15, warp=14, rough=.5, ln=240), grad=('lin', (0, 1360), (0, 1960), [1, .72]))
    x0 = 560; ph = gb / 4
    for i in range(-2, 14):    # footprints: born under the foot, gone two bars later
        px = x0 - 50 - (i + (ph * 2) % 1) * 112; a = clamp(1 - (x0 - px) / 640)
        if a > 0: g.fill(smooth([(px - 34, 1646), (px - 16, 1632), (px + 24, 1634), (px + 38, 1648), (px + 12, 1662), (px - 24, 1660)]), 0, alpha=a ** .8, ids=False) if a < 1 else None
    with g.at(x0, 1640, 1.2): side(g, ph, False, melt=melt(gb), t=t, lx=1, ly=-.8, rim=1.0, slump=.4)
    snow(g, 36, t, 3, 90, 5, .1, 50)
def E4(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960, 1.06 - .04 * u + .006 * half(b))
    g.fill(FULL, 0, .3, 0, g.st(LIN, 3, 16, warp=20, rough=.55, ln=260), grad=('lin', (0, 500), (0, 1900), [.72, 1]))
    g.fill(rect(-400, -400, 1900, 960), 0, .75, 0, g.st(LIN, 0, 13, rough=.5, ln=300), grad=('lin', (0, -100), (0, 560), [.05, .55]))
    peaks(g, 560, 300, 5, 21, .4, .5, base=60); g.fill(rect(-400, 588, 1900, 60), .72, .3, 0, g.st(LIN, 3, 16, warp=20, rough=.55, ln=260))
    hx, hy = 540 + 26 * math.sin(gb * .2), 1130; st = gb / 2
    for i in range(1, 16):
        q = i - (st % 1); d = q * 62 * (1 + q * .10); a = clamp(1.05 - q / 12); s = 1 + d / 900; sd = 1 if (int(st) - i) % 2 else -1
        x = 540 + 26 * math.sin((gb - q * 2) * .2) + sd * 34 * s; y = hy + d
        g.fill(smooth([(x - 14 * s, y - 34 * s), (x + 14 * s, y - 34 * s), (x + 17 * s, y), (x + 11 * s, y + 30 * s), (x - 11 * s, y + 30 * s), (x - 17 * s, y)]), 0, alpha=a, ids=False)
    g.fill(P((hx - 60, hy), (hx + 60, hy), (hx + 330, hy + 180), (hx + 190, hy + 200)), 0, alpha=.45, ids=False)
    with g.at(hx, hy + 14, .86): hero(g, t, melt(gb), back=True, step=1, walk=st, rim=.7, lx=-.5, ly=-1)
    snow(g, 40, t, 6, 80, 6, .1, 40)

# =============================================================== F  the mirror, the ocean
def mirror_frame(g, x, y, w, h):
    o = rect(x - w / 2 - 54, y - h / 2 - 54, w + 108, h + 108, 120); i = rect(x - w / 2, y - h / 2, w, h, 80)
    g.body(cut(o, i), .05, 1.1, -1, -.6, 26, .4, 0, 40, 9)
    for k in range(26):
        a = k / 26 * 6.283; g.fill(circ(x + math.cos(a) * (w / 2 + 27) * (1.0), y + math.sin(a) * (h / 2 + 27), 8), .9, .3) if False else None
    g.line(i, 6, 1, .3); g.line(rect(x - w / 2 - 28, y - h / 2 - 28, w + 56, h + 56, 100), 3, .8, .4); return i
def F1(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(560 - 20 * u, 960, 1 + .06 * u + .006 * half(b))
    g.fill(FULL, .10, .9, 0, g.st(LIN, 90, 15, rough=.7, ln=260)); x, y, w, h = 610, 860, 600, 1120
    gl = rect(x - w / 2, y - h / 2, w, h, 80); g.fill(gl, 0, .7, 0, g.st(LIN, -38, 14, rough=.5, ln=260), grad=('lin', (x - 300, y - 560), (x + 300, y + 560), [.9, .35, .6]))
    g.save(); g.clip(gl)
    with g.at(x + 20, 1700, 1.26): hero(g, t, melt(gb), rim=.95, lx=-.6, ly=-1)
    for k in (0, 60): g.fill(P((x - 300, y - 200 + k), (x + 40 + k, y - 560), (x + 70 + k, y - 560), (x - 300, y - 160 + k)), .95, .2, alpha=.5, ids=False)
    g.restore(); mirror_frame(g, x, y, w, h); frost(g, x - w / 2 + 4, y + h / 2 - 4, 240, -1.5); frost(g, x + w / 2 - 4, y - h / 2 + 6, 220, 1.8)
    with g.at(215 + 12 * u, 2480, 1.95): hero(g, t, melt(gb), back=True, legs=False, rim=1.1, lx=1, ly=-.5)
def F2(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960, 1 + .10 * u + .01 * half(b))
    g.fill(FULL, 0, .7, 0, g.st(LIN, -38, 16, rough=.5, ln=300), grad=('lin', (0, 0), (1080, 1900), [.95, .45, .7]))
    with g.at(540, 2700, 2.62): hero(g, t, melt(gb), legs=False, lx=-.6, ly=-1, rim=1.05)
    p = [(900, -30), (800, 260), (840, 420), (700, 640), (740, 820), (610, 1010)]; g.line(P(*p, close=False), 16, 0, trim=(0, eout(b / 1.5))); g.line(P(*p, close=False), 5, 1, .2, trim=(0, eout(b / 1.5)))
    if b > 2:
        for q in ([(700, 640), (520, 700), (380, 660)], [(840, 420), (980, 500), (1110, 480)]): g.line(P(*q, close=False), 10, 0, trim=(0, eout((b - 2) / 1))); g.line(P(*q, close=False), 4, 1, .2, trim=(0, eout((b - 2) / 1)))
    frost(g, -20, 1940, 520, -1.45); frost(g, 1100, 1940, 460, -3.0)
def F3(g, b, n, gb):
    t = T_(gb); u = b / n; k = half(b); g.cam(540, 960, 1 + .04 * u + .01 * k); g.fill(FULL, 0)
    for sx in (-1, 1):
        g.save(); g.clip(rect(540 if sx > 0 else -400, -400, 940, 2800)); g.tr(540, 0); g.sc(sx, 1)
        g.fill(rect(0, -400, 940, 2800), 0, .8, 0, g.st(LIN, 30, 15, rough=.6, ln=200), grad=('lin', (0, 0), (560, 0), [.55 if sx > 0 else .1, .05]))
        with g.at(262, 2010, 2.06): hero(g, t, melt(gb), icev=False, rim=1, lx=-1, ly=-.6)
        ice(g, 262, 1060, 134, melt(gb), .35, t, beat=k, seed=2); g.restore()
    g.line(P((540, -400), (540, 2400), close=False), 14, 0); g.line(P((540, -400), (540, 2400), close=False), 5, 1, .2)
def drop(g, x, y, s, st=0.):
    p = smooth([(0, -150 - 50 * st), (-22, -80), (-70, 10), (-56, 72), (0, 98), (56, 72), (70, 10), (22, -80)])
    with g.at(x, y, s):
        g.fill(p, 0, .85, 0, g.st(LIN, 60, 9), grad=('lin', (-70, 0), (70, 0), [.95, .45, .12])); g.line(p, 5, 1, .3); g.fill(smooth([(-38, 6), (-24, -40), (-20, 0), (-30, 40)]), 1, 0)
        g.light(circ(8, 30, 70), ember=1, grad=('rad', (8, 30), 70, [.5, 0]))
def waves(g, y, t, rows=9, tone=.8, seed=0, amp=16, dy=50, cool=.8, x0=-100, x1=1180):
    for r in range(rows):
        yy = y + dy * r * (1 + r * .12); s = 1 + r * .22; pts = [(x0 + i * 64 * s, yy + amp * s * math.sin(i * 1.05 + t * (1.4 + .2 * r) + r * 2 + seed)) for i in range(int((x1 - x0) / 64 / s) + 3)]
        g.fill(P(*smooth_pts(pts), (x1 + 300, yy + 900), (x0 - 300, yy + 900)), 0, cool, 0, g.st(LIN, 0, 11 + r, warp=9, rough=.6, ln=150), grad=('lin', (0, yy - amp), (0, yy + dy * 2.4), [tone, .06]))
        g.line(smooth(pts, False), 3 + r * .4, 1, .3)
def smooth_pts(p): return p
def F4(g, b, n, gb):
    t = T_(gb); land = 6.6; g.cam(540, 960, 1.0 + .012 * half(b)); f = b / land; v = 1500 * b + 60 * b * b; sfy = 960 + (land - b) * 1500 if b < land else 960
    g.fill(FULL, 0); g.fill(FULL, 0, .85, 0, g.st(LIN, 90, 17, rough=.8, ln=460), grad=('lin', (0, 0), (1080, 0), [.62, .10, .02, .10, .62], [0, .22, .5, .78, 1]))
    for i in range(20):
        y = 2300 - ((v * .8 + 3000 * rnd(i, 2)) % 3000); x = 1080 * rnd(i, 1); g.poly([(x, y), (x, y + 160 + 300 * rnd(i, 3))], 3, .8, .5) if b < land else None
    for r in range(2):   # chest he fell from, leaving upwards
        y = 700 - v * .55
        if y > -900 and r == 0: ice(g, 540, y - 60, 300, melt(gb), .3, t)
    if sfy < 2300:
        q = max(0, b - land); waves(g, sfy + 170 - 60 * ss(0, 1, q), t, 9, .85)
        g.fill(circ(540, sfy + 330, 420 * eout(q) + 20, 110 * eout(q) + 6), 0, .6, 0, g.st(RING, 0, 20, o=(540, sfy + 330)), grad=('rad', (540, sfy + 330), 420, [.2, .95, .1])) if q > 0 else None
        if q > 0:
            for i in range(15):
                a = math.radians(-160 + i * 10); s = 560 * (.6 + .5 * rnd(i, 5)); x = 540 + math.cos(a) * s * q * .8; y = sfy + 300 + math.sin(a) * s * q * 1.5 + 420 * q * q
                g.fill(circ(x, y, 15 * (1 - q * .5)), 1, .5)
    if b < land: drop(g, 540, 900 + 6 * math.sin(b * 6), 1.5 * eout(b * 2 + .3), .6)
def berg(g, pts, x, y, rot, s=1., seed=1, tone=1.):
    with g.at(x, y, s, rot):
        p = P(*pts); g.fill(p, 0, .75, 0, g.st(LIN, 66, 11), grad=('lin', (-200, 0), (220, 0), [.95 * tone, .3 * tone])); n = len(pts); c = (sum(a[0] for a in pts) / n + 20, sum(a[1] for a in pts) / n)
        for i in range(n):
            q = P(pts[i], pts[(i + 1) % n], c); up = (pts[i][1] + pts[(i + 1) % n][1]) / 2 < c[1]; lf = (pts[i][0] + pts[(i + 1) % n][0]) / 2 < c[0]
            v = (1. if up and lf else .62 if up else .5 if lf else .12) * tone; g.fill(q, v, .25 if v > .9 else .85, 0, g.st(LIN, 30 + i * 47, 11)); g.poly([pts[i], c], 3, .9, .4)
        g.line(p, 5, 1, .2)
def F5(g, b, n, gb):
    t = T_(gb); u = b / n; q = [eout((b - i * 1) / 5, 2) if b > i else 0 for i in range(8)]; k = pulse(b, 2, 5)
    g.cam(540 + 8 * k * nz(b * 8), 980 - 50 * u, 1.02 + .05 * u + .012 * k)
    g.fill(FULL, 0, .55, 0, g.st(LIN, 0, 14, rough=.5, ln=340), grad=('lin', (0, 100), (0, 960), [.08, .9])); g.fill(circ(760, 420, 80), 1, 0)
    berg(g, [(-90, 60), (-50, -90), (10, -150), (80, -60), (110, 60)], 170, 900, -8 * q[2], 1.1, 3); berg(g, [(-90, 60), (-50, -90), (10, -150), (80, -60), (110, 60)], 930 + 30 * q[3], 910 + 30 * q[3], 12 * q[3], -1.0, 4)
    g.fill(rect(-400, 940, 1900, 1500), 0, .95, 0, g.st(LIN, 0, 15, warp=16, rough=.5, ln=240), grad=('lin', (0, 940), (0, 1900), [.42, .03]))
    # the great iceberg: above and below the water, split by the beat
    a1 = [(-250, 0), (-200, -190), (-110, -300), (-40, -470), (0, -380), (20, -200), (-10, 0)]; a2 = [(-10, 0), (20, -200), (0, -380), (90, -330), (170, -210), (250, 0)]
    b1 = [(-250, 0), (-10, 0), (20, 190), (-30, 420), (-60, 620), (-190, 420), (-310, 190)]; b2 = [(-10, 0), (250, 0), (320, 170), (210, 400), (80, 600), (-60, 620), (-30, 420), (20, 190)]
    sp = sum(eout((b - i) * 1.6) for i in range(8) if b > i) / 8      # a little further apart on every beat
    q[0] = sp; d = 190 * sp
    berg(g, b1, 530 - d, 960 + 20 * q[0], -9 * q[0], 1, 5, .72); berg(g, b2, 550 + d, 960 + 50 * q[0], 13 * q[0], 1, 6, .72); berg(g, a1, 530 - d, 960 + 20 * q[0], -9 * q[0]); berg(g, a2, 550 + d, 960 + 50 * q[0], 13 * q[0])
    for i in range(14):
        s = b - (i // 4) * 2 - .1 * (i % 4)
        if s > 0:
            with g.at(540 + (rnd(i, 1) - .5) * 260 + (rnd(i, 2) - .5) * 260 * s, 640 + 90 * (i % 4) - 200 * s + 190 * s * s, .8 + rnd(i, 3), s * 90): g.fill(P((-22, -14), (12, -26), (28, 10), (-6, 24)), .95, .5)
    for r in range(3): 
        yy = 960 + r * 26; g.line(smooth([(-100 + i * 80, yy + (8 + 9 * k) * math.sin(i * 1.1 + t * 2 + r)) for i in range(17)], False), 5 - r, 1, .3)

# =============================================================== G  everything has a price
def tag(g, x, y, s, t, seed=0, L=120, amp=12):
    """blank price tag on a string"""
    a = amp * math.sin(t * 2.2 + seed * 1.7)
    with g.at(x, y, s, a):
        g.poly([(0, 0), (0, L)], 4, 1, .1); p = P((0, L - 26), (52, L + 26), (52, L + 210), (-52, L + 210), (-52, L + 26))
        g.fill(p, .97, .06); g.line(p, 5, 0); g.line(circ(0, L + 14, 11), 5, 0)
        for i in range(9): g.poly([(-36 + i * 9, L + 120), (-36 + i * 9, L + 186)], (2, 5, 3, 6, 2, 4)[(i + seed) % 6], 0)
        g.poly([(-34, L + 66), (34, L + 66)], 8, 0); g.poly([(-34, L + 90), (12, L + 90)], 8, 0)
def tower(g, x, w, top, bot, seed, t, cool=.7, lit=.8):
    g.fill(rect(x, top, w, bot - top), 0, cool, 0, g.st(LIN, 90, 12, rough=.6, ln=240), grad=('lin', (x, 0), (x + w, 0), [lit * .55, .04])); g.line(rect(x, top, w, bot - top), 4, 1, .3)
    nx = max(2, int(w / 62)); cw = w / nx
    for r in range(int((bot - top - 60) / 92)):
        for c in range(nx):
            on = rnd(seed, r, c) > .52; g.fill(rect(x + c * cw + 14, top + 44 + r * 92, cw - 28, 48), .92 if on else .0, .12 if rnd(seed, r, c, 2) > .5 else .8)
            if not on: g.line(rect(x + c * cw + 14, top + 44 + r * 92, cw - 28, 48), 2, .5, .7)
def G1(g, b, n, gb):
    t = T_(gb); u = b / n; q = ease(u); g.cam(540, lerp(960, -900, q), 1.03 + .01 * half(b))
    g.fill(rect(-400, -2400, 1900, 5000), 0, .7, 0, g.st(LIN, 0, 15, rough=.5, ln=300), grad=('lin', (0, -2000), (0, 1500), [.75, .12]))
    for i, (x, w, top) in enumerate(((-40, 230, -500), (250, 190, -150), (640, 200, -330), (860, 280, -720))): tower(g, x, w, top, 1700, 40 + i, t, .85, .5)
    for i, (x, w, top) in enumerate(((-120, 280, 260), (180, 210, 640), (700, 200, 520), (890, 300, 160))): tower(g, x, w, top, 1720, 50 + i, t, .5, 1)
    g.fill(rect(-400, 1640, 1900, 900), 0, .5, 0, g.st(LIN, 0, 15, ln=200), grad=('lin', (0, 1640), (0, 1950), [.7, .1]))
    sun(g, 540, -1150, 170, .5, 0, reach=3.2); tag(g, 540, -1010, 1.5, t, 1)
    for x in (140, 480, 760, 985): pass
    for i, (x, y, s) in enumerate(((60, 270, 1.1), (300, 650, .9), (800, 530, 1), (980, 170, 1.2), (110, -490, 1), (345, -140, .8), (740, -320, .9), (960, -710, 1.1))): tag(g, x, y, s, t, i)
    for i, x in enumerate((250, 850)):    # street lamps and a tree, tagged as well
        g.body(rect(x - 8, 1180, 16, 480), rw=9); g.fill(circ(x, 1160, 38), 1, .05); g.light(circ(x, 1160, 200), cool=.3, grad=('rad', (x, 1160), 200, [.6, 0])); tag(g, x, 1200, .9, t, i + 3)
    with g.at(540, 1700, .98): hero(g, t, melt(gb), lx=0, ly=-1, rim=1.1)
def G2(g, b, n, gb):
    t = T_(gb); u = b / n; k = half(b); g.cam(540, 960, 1.0 + .06 * u + .012 * k)
    g.fill(FULL, 0, .55, 0, g.st(RAYS, t * .05, 72, rough=.5, ln=220, o=(540, 760)), grad=('rad', (540, 760), 1350, [1, .8, .22], [0, .35, 1])); g.fill(circ(540, 760, 330), 0); g.fill(circ(540, 760, 312), 1, .02, 0, g.st(RING, 0, 15, o=(540, 760)), grad=('rad', (540, 760), 312, [1, .9, .55]))
    g.line(circ(540, 760, 312), 7, 1, .1); g.poly([(470, 1050), (540, 1076), (610, 1050)], 7, 0); tag(g, 540, 1066, 2.4, t, 2, 90, 9)
    for i in range(7): x = i * 180; tower(g, x - 40, 150, 1680 + 90 * rnd(i, 3), 2400, 60 + i, t)
def G3(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960, 1.02 + .05 * u + .01 * half(b))
    g.fill(FULL, 0, .9, 0, g.st(LIN, 0, 15, rough=.5, ln=300), grad=('lin', (0, 0), (0, 1500), [.10, .42])); m = cut(circ(620, 520, 230), circ(720, 460, 210)); g.light(circ(560, 540, 600), cool=.6, grad=('rad', (560, 540), 600, [.4, 0])); g.fill(m, 1, .05); tag(g, 455, 660, 1.35, t, 4, 70)
    for i in range(24): x, y = rnd(i, 1) * 1080, rnd(i, 2) * 900; g.poly([(x - 9, y), (x + 9, y)], 3, .9, .3); g.poly([(x, y - 9), (x, y + 9)], 3, .9, .3)
    bd = smooth([(40, 1420), (240, 1390), (560, 1400), (1010, 1390), (1050, 1480), (1040, 1640), (540, 1670), (60, 1650)], k=.6); g.body(bd, .1, 1, -.2, -1, 60, .5, 0, 5, 12)
    g.body(smooth([(90, 1400), (110, 1310), (250, 1290), (380, 1320), (390, 1400), (240, 1424)]), .35, 1.1, -.4, -1, 40, .2)
    br = 6 * math.sin(t * 1.4); g.body(circ(270, 1272, 74, 62), 0, 1.1, 0, -1, 26, .5)
    g.body(smooth([(320, 1390), (350, 1290), (460, 1240 - br), (640, 1262 - br), (860, 1300), (1010, 1330), (1030, 1430), (700, 1460), (400, 1450)]), .05, 1.1, -.2, -1, 70, .7, 0, 24, 12)
    for i in range(6): g.line(smooth([(420 + i * 95, 1262 + i * 9), (400 + i * 100, 1340), (430 + i * 98, 1440)], False), 3, .8, .5)
    g.body(rect(40, 1200, 26, 560), rw=14); g.body(rect(1020, 1300, 26, 460), rw=14); tag(g, 760, 1440, 1.5, t, 6, 60)
def G4(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960 - 40 * u, 1.03 + .04 * u + .01 * half(b))
    g.fill(FULL, 0, .6, 0, g.st(LIN, 90, 16, rough=.6, ln=280), grad=('lin', (0, 0), (0, 1700), [.62, .06])); flag_ground(g, 1560, .8, .4)
    hx, hy = 480, 1322
    for i, (x, y, r) in enumerate(((330, 560, 150), (720, 500, 165), (540, 360, 150))):
        x += 16 * math.sin(t * 1.5 + i); y += 10 * math.sin(t * 1.9 + i * 2); g.line(smooth([(x, y + r), ((x + hx) / 2 + 20, (y + hy) / 2 + 80), (hx, hy)], False), 3.4, 1, .1)
        p = smooth([(x, y - r * 1.1), (x - r * .92, y - r * .25), (x - r * .55, y + r * .72), (x, y + r), (x + r * .55, y + r * .72), (x + r * .92, y - r * .25)])
        g.fill(p, 0, (.15, .85, .5)[i], 0, g.st(RING, 0, 14, o=(x - r * .4, y - r * .5)), grad=('rad', (x - r * .4, y - r * .5), r * 1.7, [1, .7, .15])); g.line(p, 6, 1, .1); g.fill(P((x, y + r - 6), (x - 16, y + r + 22), (x + 16, y + r + 22)), 1, .2); tag(g, x, y + r + 20, 1.15, t, i, 50)
    with g.at(400, 1600, 1.45):
        g.body(union(limb([(-16, -62), (-20, 0)], [32, 24]), limb([(16, -62), (22, 0)], [32, 24])), rw=12, lx=.3, ly=-1); g.body(smooth([(-34, -160), (0, -172), (34, -160), (50, -56), (0, -46), (-50, -56)]), rw=26, lx=.3, ly=-1)
        g.body(limb([(26, -146), (50, -166), (55, -192)], [24, 20, 18]), rw=10, lx=.3, ly=-1); g.body(limb([(-28, -144), (-54, -104), (-50, -66)], [24, 20, 16]), rw=10, lx=.3, ly=-1); g.body(circ(0, -200, 36), rw=18, lx=.5, ly=-1, per=6)
    tag(g, 336, 1370, .8, t, 7, 40)
def G5(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 900, 1.0 + .10 * ease(u) + .006 * half(b), .8 * math.sin(b * .4)); g.fill(FULL, 0); vx, vy = 540, 880; z0 = b * .16
    fr = []
    for i in range(12):
        d = i + 1 - z0 % 1; 
        if d > .12: fr.append((d, i + int(z0)))
    for (d, i) in fr[::-1]:
        s = 1 / (d * .62); w, h0, h1 = 520 * s, 900 * s, 860 * s; s2 = 1 / ((d + 1) * .62); W2, H0, H1 = 520 * s2, 900 * s2, 860 * s2; dk = max(0, 1 - d / 7.5)
        A = [(vx - w, vy - h0), (vx + w, vy - h0), (vx + w, vy + h1), (vx - w, vy + h1)]; B = [(vx - W2, vy - H0), (vx + W2, vy - H0), (vx + W2, vy + H1), (vx - W2, vy + H1)]
        per = max(6, 15 * min(1, s)); lit = .75 * dk ** 1.4
        g.fill(P(A[0], B[0], B[3], A[3]), lit * .8, .85, 0, g.st(LIN, 90, per, rough=.7, ln=200)); g.fill(P(A[1], B[1], B[2], A[2]), lit * .35, .85, 0, g.st(LIN, 90, per, rough=.7, ln=200))
        g.fill(P(A[0], A[1], B[1], B[0]), lit * .25, .9, 0, g.st(LIN, 0, per)); g.fill(P(A[3], A[2], B[2], B[3]), lit, .6, 0, g.st(LIN, 0, per, rough=.7, ln=160))
        for sx in (-1, 1):   # closed doors
            m = lambda q, v: (vx + sx * lerp(w, W2, q), vy + lerp(lerp(-h0 * .45, -H0 * .45, q), lerp(h1, H1, q), v)); dd = P(m(.3, 0), m(.72, 0), m(.72, 1), m(.3, 1)); g.fill(dd, 0); g.line(dd, max(1.5, 4 * s), .9 * dk + .05, .6)
        g.line(P(*B), max(1.5, 5 * s), clamp(dk * 1.1), .5)
    with g.at(540, 1530 - 60 * u, .92 - .10 * u): hero(g, t, melt(gb), back=True, step=1, walk=gb / 2, rim=.9, lx=0, ly=-1)
def G6(g, b, n, gb):
    t = T_(gb); u = b / n; sh = ss(.2, .8, b) * (1 - ss(3, 4, b)); jx = 9 * sh * math.sin(b * 34); g.cam(540 + jx, 960, 1.02 + .05 * u)
    g.fill(FULL, 0, .9, 0, g.st(LIN, 90, 16, rough=.7, ln=260), grad=('lin', (0, 0), (1080, 0), [.4, .02, .02, .4]))
    with g.at(540, 2720, 2.6): hero(g, t, melt(gb), back=True, legs=False, rim=.9, lx=-.8, ly=-.7)
    y = lerp(2050, 380, ease(b / 3.4)); bodyc = smooth([(250, 2300), (240, 1500), (330, 1290), (390, 1180), (310, 900), (390, 640), (540, 560), (690, 640), (770, 900), (690, 1180), (750, 1290), (840, 1500), (830, 2300)])
    g.save(); g.clip(xf(bust_path(), 540, 2720, 0, 2.6)); g.light(rect(-100, y - 260, 1300, 520), cool=.55, grad=('lin', (0, y - 260), (0, y + 260), [0, .85, 0]))
    for i in range(9):   # the shiver
        yy = y - 220 + i * 56; a = 34 * (1 - abs(i - 4) / 5); g.poly([(180 + k * 30, yy + a * (1 if k % 2 else -1) + 24 * math.cos(k * .26 - 3.1)) for k in range(25)], 5, 1, .35)
    for i in range(24):
        yy = lerp(2000, 560, rnd(i, 1)); 
        if yy > y: frost(g, 540 + (rnd(i, 2) - .5) * 400, yy, 50 + 40 * rnd(i, 4), rnd(i, 3) * 6, w=2.4)
    g.restore()

# =============================================================== H  the question, asked six times
def Qpts():   # a hook in the sky; he is the point underneath it
    return [(318, 650), (330, 480), (440, 350), (590, 322), (730, 400), (780, 550), (728, 690), (620, 790), (556, 890), (540, 1040)]
def qat(u):
    p = Qpts(); f = clamp(u) * (len(p) - 1); i = min(int(f), len(p) - 2); f -= i; a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
    return tuple(.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f ** 3) for k in (0, 1))
def hx(gb): return clamp((gb - 224) / 48)     # 0..1 across the section
def shake(g, b, gb, z, r=0):
    i = hx(gb); per = 1 if i < .66 else .5; k = pulse(b, per, 4); a = (4 + 20 * i) * k
    g.cam(540 + a * nz(gb * 9, 1), 960 + a * nz(gb * 9, 2), z * (1 + (.01 + .025 * i) * k), r + 1.6 * i * k * nz(gb * 5, 4))
    glitch(g, b, gb, .25 + .75 * i, (0, 4) if i < .5 else (0, 2, 4, 6) if i < .8 else (0, 1, 2, 3, 4, 5, 6, 7)); return k, i
def crystal(g, x, y, r, a=0., tone=1., cool=.35, w=3):
    for i in range(6):
        th = a + i * math.pi / 3; ex, ey = x + math.cos(th) * r, y + math.sin(th) * r; g.poly([(x, y), (ex, ey)], w, tone, cool)
        if r > 26:
            for q in (.5, .74):
                px, py = lerp(x, ex, q), lerp(y, ey, q)
                for sg in (-1, 1): g.poly([(px, py), (px + math.cos(th + sg * .9) * r * .26, py + math.sin(th + sg * .9) * r * .26)], w * .8, tone, cool)
    if r > 14: g.fill(circ(x, y, r * .15 + 2), tone, cool)
UP = (((-140, -330), (-168, -250)), ((140, -330), (168, -250)))
def asker(g, t, gb, y=1590, s=.80, arms=UP, **k):
    k.setdefault('lx', 0); k.setdefault('ly', -1); k.setdefault('rim', 1.2)
    with g.at(540, y, s): hero(g, t, melt(gb), arms=arms, head=-2, **k)
def H1(g, b, n, gb, close=0):
    t = T_(gb); k, i = shake(g, b, gb, 1.0 + .04 * b / n); g.fill(FULL, 0, .95, 0, g.st(LIN, 0, 15, rough=.6, ln=320), grad=('lin', (0, 0), (0, 1500), [.04, .34])); u = b / n; fall = close * 260 * ein(clamp((b - 3) / 5), 2)
    for j in range(60 + 50 * close): x, y = rnd(j, 1) * 1160 - 40, rnd(j, 2) * 1350; crystal(g, x, y + fall * (1 + rnd(j, 6)), 6 + 14 * rnd(j, 3) ** 3 * (1 + close), j, .85, .6, 2.4)
    m = 11 + 2 * close; seen = min(m, int(b * (2.4 if not close else 4)) + 1); pts = [qat(j / (m - 1)) for j in range(m)]
    pts = [(x + close * (rnd(j, 8) - .5) * fall * 1.2, y + fall * (.3 + rnd(j, 9))) for j, (x, y) in enumerate(pts)]
    if seen > 1 and not (close and b > 3.5): g.poly(pts[:seen], 3, .8, .6)
    for j in range(seen):
        r = (42 + 26 * rnd(j, 4)) * (1 + .3 * close) * (1 + .18 * k); g.light(circ(*pts[j], r * 1.5), cool=.6, grad=('rad', pts[j], r * 1.5, [.30, 0])); crystal(g, *pts[j], r, j * .5 + .1 * t, 1, .2, 4)
    if close:
        for j in range(26):
            y = (rnd(j, 1) * 1900 + b * 260 * (1 + rnd(j, 2))) % 1900; x = rnd(j, 3) * 1080; g.fill(P((x, y - 60), (x + 9, y), (x, y + 34), (x - 9, y)), .95, .6)
    peaks(g, 1560, 130, 7, 33, .2, .8, base=80); g.fill(rect(-400, 1580, 1900, 900), 0, .5, 0, g.st(LIN, 0, 15, rough=.7, ln=200), grad=('lin', (0, 1580), (0, 1960), [.9, .1])); asker(g, t, gb, 1650 + 170 * close, .82 + .5 * close, crack=.5)
def thorns(g, pts, w, grow, seed, tone=1., cool=.3, L=34, every=34):
    p = smooth(pts, False); 
    if grow <= 0: return
    g.line(p, w + 7, 0, trim=(0, grow)); g.line(p, w, tone, cool, trim=(0, grow)); m = skia.PathMeasure(p, False); tot = m.getLength(); d = 12; j = 0
    while d < tot * grow:
        q = m.getPosTan(d); (pos, tan) = q[-2:] if len(q) == 3 else q; sg = 1 if j % 2 else -1; l = L * (.6 + .7 * rnd(seed, j)); nx, ny = -tan.y() * sg, tan.x() * sg
        g.fill(P((pos.x() - tan.x() * 9, pos.y() - tan.y() * 9), (pos.x() + nx * l + tan.x() * l * .5, pos.y() + ny * l + tan.y() * l * .5), (pos.x() + tan.x() * 9, pos.y() + tan.y() * 9)), tone, cool); d += every * (.7 + .6 * rnd(seed, j, 2)); j += 1
def H2(g, b, n, gb, close=0):
    t = T_(gb); k, i = shake(g, b, gb, 1.0 + .05 * b / n); g.fill(FULL, 0, .85, 0, g.st(LIN, 90, 16, rough=.8, ln=260), grad=('lin', (0, 0), (0, 1900), [.30, .06]))
    p = [qat(j / 15) for j in range(16)] + [(540, 1200), (540, 1500), (540, 1960)]; ws = [18 + 70 * (j / 15) ** 1.6 for j in range(16)] + [130, 210, 400]; road = ribbon(p, ws)
    g.fill(road, 0, .3, 0, g.st(LIN, 0, 13, rough=.6), grad=('lin', (0, 320), (0, 1900), [.8, .95])); g.line(road, 6, 0); g.line(smooth(p, False), 5, 0)
    gr = eout(b / 4, 2)
    for sx in (-1, 1):
        e = [(x + sx * (w / 2 + 16) * (1 if j > 6 else (1 if j < 4 else 1)), y + 8 * nz(j, sx + 3)) for j, ((x, y), w) in enumerate(zip(p, ws))]; thorns(g, e[::-1], 9 + 4 * close, gr, 5 + sx, 1, .35, 38 + 20 * close + 8 * k)
        e2 = [(x + sx * (w / 2 + 40) + 26 * math.sin(j * 1.7), y) for j, ((x, y), w) in enumerate(zip(p, ws))]; thorns(g, e2[::-1], 6, gr, 9 + sx, .8, .8, 30)
    for q in range(6 + 8 * close):
        s = rnd(q, 1); sx = 1 if q % 2 else -1; x0 = 540 + sx * 660; y0 = 1900 - 1700 * s; reach = (.5 + .5 * close) * (420 + 60 * k)
        thorns(g, [(x0, y0), (x0 - sx * reach * .4, y0 - 90), (x0 - sx * reach * .7, y0 + 40), (x0 - sx * reach, y0 - 30 - 60 * rnd(q, 2))], 9, ease(b / (5 - 2 * close)), 20 + q, .95, .6, 44)
    asker(g, t, gb, 1650 + 170 * close, .82 + .5 * close, crack=.55)
def skycrack(g, gr, seed, w=16, tone=0., dens=1., edge=True):
    pts = [(qat(j / 22)[0] + (rnd(seed, j) - .5) * 46, qat(j / 22)[1] + (rnd(seed, j, 1) - .5) * 40) for j in range(23)]; m = P(*pts, close=False)
    if edge: g.line(m, w + 9, 1, .0, trim=(0, gr))
    g.line(m, w, tone, .3, trim=(0, gr))
    for j in range(0, 23, 2 if dens < 1.5 else 1):
        if j / 22 > gr: break
        a = math.atan2(pts[j][1] - 600, pts[j][0] - 545) + (rnd(seed, j, 3) - .5); q = [pts[j]]; L = (150 + 420 * rnd(seed, j, 4)) * dens * eout((gr - j / 22) * 3)
        for s in range(1, 5): aa = a + (rnd(seed, j, s, 5) - .5) * 1.1; q.append((q[-1][0] + math.cos(aa) * L / 4, q[-1][1] + math.sin(aa) * L / 4))
        g.poly(q, w * .45, tone, .3)
def H3(g, b, n, gb, close=0):
    t = T_(gb); k, i = shake(g, b, gb, 1.0 + .05 * b / n)
    g.fill(FULL, 0, .55, 0, g.st(RAYS, 0, 100, rough=.45, ln=240, o=(545, 640)), grad=('rad', (545, 640), 1400, [.98, .8, .35])); gr = clamp(b / 5) if not close else 1
    skycrack(g, gr, 3 if not close else 4, 18 + 10 * k + 10 * close, 0, 1 + .8 * close)
    if close:    # the sky comes down
        for j in range(34):
            q = max(0, b - .22 * j); x, y = 1080 * rnd(j, 1), 1200 * rnd(j, 2); s = 60 + 90 * rnd(j, 3)
            with g.at(x + 60 * (rnd(j, 5) - .5) * q, y + 95 * q * q, 1, 45 * q * (rnd(j, 4) - .5)):
                p = [(math.cos(v * 1.25 + rnd(j, v)) * s, math.sin(v * 1.25 + rnd(j, v)) * s) for v in range(5)]
                if q > 0: g.save(); g.tr(-60 * (rnd(j, 5) - .5) * q, -95 * q * q); g.fill(P(*p), 0); g.restore()
                g.fill(P(*p), .85, .45, 0, g.st(LIN, j * 40, 12)); g.line(P(*p), 5, 0)
    g.fill(rect(-400, 1570, 1900, 900), 0); peaks(g, 1580, 90, 8, 44, .0, .5, base=50, lit=.12); g.fill(rect(-400, 1600, 1900, 900), .0); g.line(smooth([(-100, 1600), (300, 1590), (700, 1606), (1200, 1594)], False), 5, 1, .2)
    for j in range(7): x = 90 + j * 150; g.poly([(x, 1610), (x + 30 - 60 * rnd(j), 1740), (x + 70 * (rnd(j, 2) - .5), 1930)], 4, .9, .5)
    asker(g, t, gb, 1650 + 170 * close, .82 + .5 * close, crack=.6)
def H4(g, b, n, gb): H1(g, b, n, gb, 1)
def H5(g, b, n, gb): H2(g, b, n, gb, 1)
def H6(g, b, n, gb): H3(g, b, n, gb, 1)

# =============================================================== I  alone, "if only"
def pain(b): return .35 + .65 * (pulse(b, 2, 4) + .5 * pulse(b, 2, 5, .5))
def I1(g, b, n, gb):
    t = T_(gb); u = b / n; wx = b * 46; g.cam(540, 960, 1.10 - .08 * u)
    g.fill(FULL, 0, .85, 0, g.st(LIN, 0, 15, rough=.6, ln=360), grad=('lin', (0, 0), (0, 1300), [.03, .5])); g.fill(circ(790, 420, 74), .95, .1); g.light(circ(790, 420, 330), cool=.5, grad=('rad', (790, 420), 330, [.5, 0]))
    with g.at(-wx * .2, 0): peaks(g, 1270, 120, 9, 51, .2, .8, -200, 1700, base=60, lit=.6)
    for i in range(5):    # bare poles
        x = 140 + i * 330 - wx * .8; g.body(rect(x - 7, 800, 14, 560), rw=8); g.poly([(x - 60, 850), (x + 60, 850)], 7, .9, .4); g.line(smooth([(x - 50, 850), (x + 115, 910), (x + 280, 850)], False), 2.4, .7, .5)
    g.fill(rect(-400, 1330, 1900, 1100), 0, .4, 0, g.st(LIN, 2, 15, warp=12, rough=.6, ln=280), grad=('lin', (0, 1330), (0, 1960), [.95, .35]))
    g.fill(smooth([(520, 1560), (300, 1590), (40, 1640), (200, 1650), (480, 1600), (560, 1570)]), 0, alpha=.7, ids=False)
    p = pain(b); g.light(circ(556, 1290, 260), ember=1, grad=('rad', (556, 1290), 260, [.45 * p, 0]))
    with g.at(540, 1560, .78): side(g, gb / 4, False, melt=melt(gb), t=t, lx=1, ly=-1, slump=1, pain=p * .7)
    snow(g, 44, t, 9, 80, 5, .1, 60)
def I2(g, b, n, gb):
    t = T_(gb); u = b / n; p = pain(b); st = gb / 2; bob = 16 * abs(math.sin(st * math.pi)); g.cam(540 + 14 * math.sin(st * math.pi), 960 + bob, 1.0 + .06 * u, .8 * math.sin(st * math.pi))
    g.fill(FULL, 0, .8, 0, g.st(LIN, 0, 16, rough=.6, ln=300), grad=('lin', (0, 100), (0, 1900), [.45, .06]))
    with g.at(540, 2380, 2.1): hero(g, t, melt(gb), legs=False, lx=.6, ly=-1, rim=.9, pain=p * .8, head=1)
    body_light(g, 540, 2380, 2.1, circ(540, 1400, 640), ember=1, grad=('rad', (540, 1400), 640, [.55 * p, .18 * p, 0], [0, .4, 1])); snow(g, 40, t, 12, 130, 7, .1, 60)
def frags(g, b, t, cx, cy, form, up, seed=0, n=270, s=1., ember_=1.):
    """'if only': shards of light that almost make a picture"""
    A = xf(union(circ(0, -372, 42, 48), circ(-44, -400, 24), smooth([(-26, -330), (-58, -300), (-60, -220), (-46, -180), (-84, -10), (84, -10), (46, -180), (60, -220), (58, -300), (26, -330)]), limb([(48, -290), (84, -220), (112, -170)], [34, 28, 24])), -80, 0, 0, 1.25)
    K = xf(union(circ(0, -196, 36), smooth([(-34, -160), (0, -172), (34, -160), (46, -50), (-46, -50)]), limb([(-16, -62), (-20, 0)], [30, 24]), limb([(16, -62), (22, 0)], [30, 24]), limb([(-28, -144), (-60, -150), (-90, -160)], [26, 22, 20])), 150, 0, 0, 1.25)
    i = k = 0
    while i < n and k < 6000:
        k += 1; x, y = lerp(-220, 260, rnd(k, seed, 1)), lerp(-540, 0, rnd(k, seed, 2))
        if not (A.contains(x, y) or K.contains(x, y)): continue
        d = .5 * rnd(k, seed, 3); f = ease(clamp(form * 1.5 - d)); q = clamp(up * 1.5 - d); fx, fy = cx + x * s, cy + y * s
        px, py = lerp(540, fx, f) + 60 * nz(t * .5 + k) * (1 - f) + (230 + 90 * rnd(k, 4)) * math.sin(f * math.pi) * (1 if rnd(k, 3) > .5 else -1), lerp(1480, fy, f); px += 150 * q * nz(t * .35 + k, 2) + 10 * nz(t + k, 5); py -= 1300 * ein(q, 2) * (.5 + rnd(k, 6)); a = rnd(k, seed, 7) * 360 + t * 30 * (1 + 3 * q); r = (6 + 9 * rnd(k, seed, 8)) * min(1, form * 6) * (1 - .4 * q); i += 1
        if py < -80 or r < 1: continue
        with g.at(px, py, 1, a): g.fill(P((-r, -r * .5), (r * .7, -r), (r, r * .6), (-r * .3, r)), 1, 0, 0 if rnd(k, 9) > .8 else ember_)
def I3(g, b, n, gb):
    t = T_(gb); u = b / n; g.cam(540, 960 - 70 * ease(u), 1.03 + .006 * half(b))
    g.fill(FULL, 0, .9, 0, g.st(RAYS, 0, 100, rough=.6, ln=220, o=(540, 700)), grad=('rad', (540, 760), 1500, [.0, .08, .4], [0, .4, 1])); fm = ease(b / 6); up = clamp((b - 7) / 5)
    g.light(circ(540, 700, 620), ember=1, grad=('rad', (540, 700), 620, [.20 * fm * (1 - .7 * up), .16 * fm * (1 - .7 * up), 0]))
    with g.at(540, 2180, 1.5): hero(g, t, melt(gb), arms=(((-150, -330), (-160, -230)), ((150, -330), (160, -230))), lx=0, ly=-1, rim=1.05, pain=.45 * pain(b), head=-2)
    frags(g, b, t, 540, 960, fm, up, s=1.12); snow(g, 14, t, 2, 40, 4)
def I4(g, b, n, gb):
    t = T_(gb); u = b / n; q = ease(u); g.cam(540, 960 - 420 * q, 1.05)
    g.fill(rect(-400, -900, 1900, 3300), 0, .9, 0, g.st(LIN, 0, 15, rough=.6, ln=360), grad=('lin', (0, -700), (0, 1300), [.02, .42]))
    for j in range(46): crystal(g, rnd(j, 1) * 1080, -700 + rnd(j, 2) * 1700, 5 + 10 * rnd(j, 3) ** 3, j, .8, .5, 2)
    peaks(g, 1220, 150, 7, 71, .25, .8, base=70); g.fill(rect(-400, 1240, 1900, 1300), 0, .3, 0, g.st(LIN, 1, 15, warp=14, rough=.6, ln=280), grad=('lin', (0, 1240), (0, 1900), [.7, .95]))
    st = gb / 2
    for i in range(1, 12):
        z = i - st % 1; d = z * 58 * (1 + z * .1); s = 1 + d / 800; sd = 1 if (int(st) - i) % 2 else -1; x = 540 + sd * 30 * s; y = 1560 + d; g.fill(circ(x, y, 14 * s, 26 * s), 0, alpha=clamp(1 - z / 9), ids=False)
    with g.at(540, 1570 - 40 * u, .84 - .08 * u): hero(g, t, melt(gb), back=True, step=1, walk=st, lx=0, ly=-1, rim=.9)
    for j in range(46):
        ph = (rnd(j, 5) + b * .045 * (1 + rnd(j, 6))) % 1; y = lerp(1450, -700, ph); x = 540 + (rnd(j, 7) - .5) * (240 + 900 * ph) + 50 * nz(t * .5 + j); r = 6 + 10 * rnd(j, 8)
        with g.at(x, y, 1, t * 40 + j * 30): g.fill(P((-r, -r * .5), (r * .7, -r), (r, r * .6), (-r * .3, r)), 1, 0, 1)
    snow(g, 20, t, 13, 50, 4)

# =============================================================== J  the small room, the door
def room(g, sq=0., tone=1.):
    x0, x1, y0, y1 = 250 + sq, 830 - sq, 420 + sq * .6, 1420; g.fill(FULL, 0)
    g.fill(P((-300, -500), (x0, y0), (x0, y1), (-300, 2300)), 0, .85, 0, g.st(LIN, 90, 16, rough=.7, ln=260), grad=('lin', (-100, 0), (x0, 0), [.05, .34 * tone])); g.fill(P((1380, -500), (x1, y0), (x1, y1), (1380, 2300)), 0, .85, 0, g.st(LIN, 90, 16, rough=.7, ln=260), grad=('lin', (1180, 0), (x1, 0), [.05, .20 * tone]))
    g.fill(P((-300, -500), (1380, -500), (x1, y0), (x0, y0)), .08 * tone, .9, 0, g.st(LIN, 0, 16)); g.fill(P((-300, 2300), (1380, 2300), (x1, y1), (x0, y1)), 0, .6, 0, g.st(LIN, 0, 15, rough=.7, ln=200), grad=('lin', (0, y1), (0, 2000), [.55 * tone, .08]))
    g.fill(rect(x0, y0, x1 - x0, y1 - y0), 0, .85, 0, g.st(LIN, 0, 14, rough=.6, ln=240), grad=('lin', (0, y0), (0, y1), [.10 * tone, .30 * tone]))
    for p in ([(-300, -500), (x0, y0), (x1, y0), (1380, -500)], [(x0, y0), (x0, y1), (-300, 2300)], [(x1, y0), (x1, y1), (1380, 2300)], [(x0, y1), (x1, y1)]): g.poly(p, 4, .95, .5)
def J1(g, b, n, gb):
    t = T_(gb); u = b / n; sq = 46 * ease(u) + 10 * half(b); g.cam(540, lerp(700, 1010, ease(b / 5)), 1.0 + .16 * ease(u)); room(g, sq)
    g.poly([(540, -200), (540, 610)], 3, .8, .4); sw = 3 * math.sin(t * 1.3); g.fill(circ(540 + sw, 630, 20, 26), 1, .1); g.light(circ(540, 630, 620), cool=.5, grad=('rad', (540, 630), 620, [.42, .16, 0]))
    g.fill(circ(530, 1520, 270, 30), 0, alpha=.9, ids=False)
    with g.at(470, 1520, 1.12): seated(g, t, melt(gb), lx=.3, ly=-1, core=.22, head=8)
    snow(g, 12, t, 3, 26, 3.4)
def letters(g, x, y, s, a=1., w=20):
    """J . O . S  – cut by hand, the only text of the film"""
    J = smooth([(26, -60), (26, 24), (4, 56), (-30, 42)], False); O = circ(0, 0, 40, 58); S_ = smooth([(34, -42), (4, -60), (-30, -36), (-4, -4), (32, 24), (6, 58), (-34, 42)], False)
    with g.at(x, y, s):
        for p, dx in ((J, -132), (O, 0), (S_, 134)):
            with g.at(dx, 0): g.line(p, w + 18, 0, alpha=a)
        for ww, em, tn in ((w + 2, 1, .92), (w * .52, .22, 1.)):      # ember edge, white-hot core
            for p, dx in ((J, -132), (O, 0), (S_, 134)):
                with g.at(dx, 0): g.line(p, ww, tn * a, 0, em)
            for dx in (-68, 68): g.fill(circ(dx, 50, ww * .56), tn * a, 0, em)
def door(g, x, y, w, h, line=1., fill=1., t=0., ltr=0.):
    lo = 1 - .40 * ltr
    p = P((x - w / 2, y), (x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), close=False); r = rect(x - w / 2, y - h, w, h)
    if fill > 0:
        g.light(circ(x, y - h * .5, h * 1.25), ember=1, grad=('rad', (x, y - h * .5), h * 1.25, [.85 * fill, .42 * fill, 0], [0, .42, 1]))
        g.fill(r, 0, 0, 1, g.st(RAYS, t * .03, 120, rough=.35, ln=150, o=(x, y - h * .44)), grad=('rad', (x, y - h * .44), h * .72, [1. * fill * lo, .86 * fill * lo, .5 * fill + .3 * ltr]))
        for (a, b0, c, d) in ((.14, .56, .72, .36), ): g.line(rect(x - w * c / 2, y - h * .42, w * c, h * .34, 6), 5, 0, alpha=fill)
        g.line(rect(x - w * .36, y - h * .93, w * .72, h * .40, 6), 5, 0, alpha=fill)
        if ltr: g.fill(rect(x - w * .36, y - h * .93, w * .72, h * .40, 6), 0, 0, 1, g.st(LIN, 0, 11), grad=('rad', (x, y - h * .73), w * .5, [.10, .22]))
        g.fill(circ(x - w * .40, y - h * .46, 11), 0, alpha=fill)
    g.line(p, 22, 0, trim=(0, line)); g.line(p, 10, 1, 0, 1, trim=(0, line))
def J2(g, b, n, gb):
    t = T_(gb); u = b / n; ln = ease(b / 4.2); fl = ss(4, 7.5, b); g.cam(540, 990 - 20 * u, 1.04 + .05 * u); g.fill(FULL, 0)
    g.fill(rect(-400, -400, 1900, 1900), .12, .9, 0, g.st(LIN, 90, 16, rough=.7, ln=280)); g.fill(rect(-400, 1480, 1900, 900), 0, .6, 0, g.st(LIN, 0, 15, rough=.7, ln=200), grad=('lin', (0, 1480), (0, 1960), [.45, .06])); g.poly([(-300, 1480), (1400, 1480)], 4, .9, .5)
    g.light(P((560, 1482), (860, 1482), (1000, 2000), (200, 2000)), ember=1, grad=('lin', (0, 1480), (0, 1960), [.9 * fl, .1 * fl])); door(g, 710, 1480, 330, 800, ln, fl, t)
    g.fill(circ(330, 1566, 260, 28), 0, alpha=.85, ids=False)
    with g.at(270, 1566, 1.12): seated(g, t, melt(gb), lx=1, ly=-.6, core=.3 + .3 * fl, head=lerp(8, -20, ease((b - 2) / 4)), rim=.8 + .5 * fl)
    embers(g, 16, t, 520, 900, 700, 1500, 3, 60, fl)
def J3(g, b, n, gb):
    t = T_(gb); u = b / n; m = lerp(melt(gb), 1.0, u); g.cam(540, 960, 1 + .08 * u + .01 * half(b))
    g.fill(FULL, 0, .9, 0, g.st(RAYS, 0, 100, rough=.6, ln=160, o=(540, 1030)), grad=('rad', (540, 1030), 1300, [.1, .2, .5]))
    with g.at(540, 2700, 3.6): hero(g, t, 1, icev=False, legs=False, rim=.95, lx=1, ly=-.4)
    body_light(g, 540, 2700, 3.6, circ(540, 1030, 1000), ember=1, grad=('rad', (540, 1030), 1000, [.75 * eout(u), .32 * eout(u), 0], [0, .4, 1])); s = 300
    ice(g, 540, 1030, s, .97, .0, t, core=.55 + .45 * u, beat=.3 * half(b))
    yy = 1130 + 900 * ein(clamp((b - 1.4) / 1.8), 2); drop(g, 540, yy, .34 * ss(.2, 1.2, b)); embers(g, 18, t, 260, 820, 500, 1400, 5, 100)
def J4(g, b, n, gb):
    """final shot: he reaches out; black falls on the very last beat"""
    t = T_(gb); u = b / n; r = ease(b / 10.6); g.cam(560, 960 - 20 * u, 1.0 + .10 * ease(u)); g.fill(FULL, 0)
    g.fill(rect(-400, -400, 1900, 1980), .10, .9, 0, g.st(LIN, 90, 16, rough=.7, ln=280)); g.fill(rect(-400, 1560, 1900, 900), 0, .6, 0, g.st(LIN, 0, 15, rough=.7, ln=200), grad=('lin', (0, 1560), (0, 1960), [.40, .06])); g.poly([(-300, 1560), (1400, 1560)], 4, .9, .5)
    g.light(P((440, 1562), (940, 1562), (1140, 2050), (60, 2050)), ember=1, grad=('lin', (0, 1560), (0, 1980), [1., .15])); door(g, 690, 1560, 500, 1040, 1, .94 + .06 * half(b), t, 1.)
    hit = max([math.exp(-3.2 * (gb - c)) for c in CHANT if gb >= c] + [0]); a = .62 + .38 * hit if gb >= CHANT[0] - .3 else 0; gl = .35 + .85 * hit; letters(g, 690, 800, .90 * (1 + .10 * hit), a, 26); g.light(rect(510, 593, 360, 416, 6), ember=1, grad=('rad', (690, 800), 235, [.50 * gl, .30 * gl, 0], [0, .5, 1]))
    g.fill(circ(300, 1650, 170, 24), 0, alpha=.85, ids=False)
    with g.at(270 + 26 * r, 1650, 1.22): side(g, 0, stand=True, melt=1, core=.9, t=t, lx=1, ly=-.6, rim=1.05, hand_at=(lerp(40, 226, r), lerp(-300, -556, r)), curl=lerp(.5, .06, r))
    embers(g, 24, t, 430, 960, 400, 1600, 8, 60)
    g.fx['bloom'] = .6 + .15 * u
    if b >= n - 1: g.fx['black'] = 1

# (start bar, shot, transition INTO it, beats before the cut, beats after) – order follows the lyrics
TL = [
 (0, A1, None), (2, A4, 'smoke', .6, .4), (4, A5, None), (5, A2, 'smoke', .6, .5), (7, A3, 'smoke', .5, .5),
 (8, B1, 'crack', 1, .6), (10, B2, None), (11, B3, None), (12, B4, None), (14, B5, None), (15, B6, None),
 (16, C1, 'smoke', 1, .6), (18, C3, None), (20, C2, 'smoke', .6, .6),
 (22, D1, 'crack', .7, .6), (23, D2, None), (23.5, D3, None), (24, D4, 'fall', .3, .3), (26, D5, None), (27, D6, None),
 (32, E1, 'rise', .75, .5), (34, E2, None), (36, E3, 'smoke', .75, .5), (37.5, E4, None),
 (40, F1, 'rise', .75, .5), (42, F2, None), (43, F3, None), (44, F4, 'fall', .4, .4), (46, F5, 'fall', .5, .4),
 (48, G1, 'rise', .75, .5), (49.5, G3, None), (50.25, G4, None), (51, G2, None), (53, G6, None), (54, G5, None),
 (56, H1, 'rise', .6, .4), (58, H4, None), (60, H3, 'crack', .5, .5), (62, H6, None), (64, H2, 'crack', .5, .5), (66, H5, None),
 (68, I1, 'crack', 1, 1), (70, I2, None), (72, I3, 'smoke', .75, .5), (75, I4, None),
 (77, J1, 'fall', .75, .75), (79, J2, None), (81, J3, 'smoke', .6, .6), (82, J4, 'smoke', .6, .3), (85, None, None)]

# punch-in cuts inside the longer verse shots: shot -> [(beat, x, y, zoom), ...]
PUNCH = {A4: [(4, 540, 1000, 1.25)], B4: [(4, 540, 1000, 1.35)], C1: [(4, 500, 890, 1.28)], C2: [(4, 600, 900, 1.32)], D1: [(2, 330, 1290, 1.42)],
         D6: [(8, 540, 1140, 1.9), (12, 540, 960, 1.0), (16, 540, 1000, 1.35)], E1: [(4, 780, 860, 1.62)], E2: [(4, 560, 1000, 1.3)], E3: [(4, 470, 1440, 1.6)],
         F1: [(4, 600, 1000, 1.4)], F5: [(4, 540, 860, 1.36)], G2: [(4, 540, 900, 1.3)], G5: [(4, 540, 1120, 1.4)], I1: [(4, 540, 1330, 1.7)], I4: [(4, 540, 900, 1.25)]}
