"""Shots 1-5: sky, chest, street, leaf, lights out."""
from cast import *

# ====================================================== 1. clouds -> ink ===
CLOUDS = []
_r = np.random.default_rng(4)
for _i, (_x, _y, _s, _d) in enumerate([(200, 170, 1.5, .25), (760, 90, 1.7, .25), (1340, 150, 1.6, .25), (1820, 260, 1.5, .25), (470, 350, 1.4, .4), (1080, 330, 1.7, .4),
                                       (1600, 470, 1.6, .4), (90, 560, 1.5, .55), (900, 540, 1.3, .55), (1330, 640, 1.5, .55), (1850, 700, 1.4, .55)] + V([(520, -430, 1.7, .25), (1080, -470, 1.6, .25), (820, -280, 1.7, .25), (300, -250, 1.6, .25), (1290, -230, 1.6, .25), (560, -90, 1.6, .25), (1080, -70, 1.6, .25)], [])):
    # scalloped cumulus: overlapping puffs on a flat belly
    a = np.linspace(0, 2 * np.pi, 150, endpoint=False)
    puffs = [(px, -22 - 62 * math.sin((px + 215) / 430 * math.pi) * _r.uniform(.55, 1.15), _r.uniform(56, 84)) for px in np.linspace(-190, 190, 6) + _r.uniform(-14, 14, 6)] + [(-190, 18, 58), (-110, 26, 66), (-30, 28, 68), (50, 28, 68), (120, 26, 66), (190, 18, 58)]
    out = []
    for th in a:
        d = np.array([math.cos(th), math.sin(th)]); best = 0
        for qx, qy, qr in puffs:
            m = d[0] * qx + d[1] * qy; e = qr * qr - (qx * qx + qy * qy - m * m)
            if e > 0: best = max(best, m + math.sqrt(e))
        out.append(d * best)
    out = np.array(out); out[:, 1] = np.where(out[:, 1] > 52, 52 + (out[:, 1] - 52) * .35, out[:, 1])
    CLOUDS.append(dict(x=_x, y=_y, s=_s, d=_d, pts=out,
                       t0=1.35 + .16 * abs(_x - 1050) / 100 * .55 + _r.uniform(0, .35), sd=_i + 10))


def cloud_body(c, k):
    g = lerp(0, 1, k['d'] / .55)
    base = mix((118, 124, 138), (160, 164, 172), g)
    p = k['pts']
    fill(c, p, base, 1, 2, k['sd'], 1.6)
    with clip(c, p):
        fill(c, p * (1.05, .9) + (0, 62), mix(base, CHAR2, .45), .8, 5, k['sd'] + 1)
        for j in range(4):
            y = -62 + j * 28
            dry(c, [(-190 + j * 24, y + 16), (-30, y - 14), (150 - j * 10, y + 10)], 40, PAPER2, .5 - .09 * j, 8, k['sd'] * 9 + j, smooth=True)
    return p


def shot1(c, u):
    z = 1.0 + .035 * ss(u, 0, 5); py = lerp(26, -26, ss(u, .3, 4.6))
    with cam(c, 0, py, z, .1):
        drawbg(c, 's1sky', lambda c: painted_sky(c, [(0, NIGHT1), (.32, NIGHT2), (.62, NIGHT3), (.85, NIGHT4), (1, (150, 158, 178))], -160, W + 160, *ext(160), 1, 300, 7))
        r = np.random.default_rng(8)
        for i in range(V(130, 46)):
            x, y, s = r.uniform(0, W), r.uniform(V(-460, 0), 640), r.uniform(1.6, 4.4)
            tw = ss(u, 2.7 + r.uniform(0, 1.4), 4.6) * (.72 + .28 * math.sin(u * 3 + i))
            if tw > .02: fill(c, blob(x, y, s, seed=i), PAPER, tw, .3, tex=0, step=2)
    # overcast veil
    v = ss(u, 1.1, 3.4)
    if v < 1:
        with cam(c, 0, py, z, .18), eroded(c, v, 'streak', 2.2, u * 30):
            drawbg(c, 's1veil', lambda c: painted_sky(c, [(0, (92, 97, 112)), (.5, (128, 133, 146)), (1, (166, 168, 172))], -160, W + 160, *ext(160), 3, 260, 9))
    for k in CLOUDS:
        p = ss(u, k['t0'], k['t0'] + 1.5)
        dr = 16 * u + 70 * p
        with cam(c, 0, py, z, k['d']), at(c, k['x'] + dr * (.5 + k['d']), k['y'] - 20 * p, k['s']):
            pp = k['pts']
            if p < .8:
                G.count = k['sd'] * 300
                with eroded(c, ss(p, .0, .8), 'streak', 1.2, k['sd'] * 60, k['sd'] * 91, 5):
                    cloud_body(c, k)
            if p < .02:
                outline(c, pp, 6.5, INK, .8, 6, k['sd'])
            elif p < 1:
                # contour comes loose as separate brush strokes
                pp, uu, L = resample(pp, 8, True)
                pp = np.vstack([pp, pp]); n = len(uu); q = 7
                for j in range(q):
                    w = ss(p, .06 * j, .45 + .08 * j)
                    s = pp[int(n * j / q):int(n * (j + 1.15) / q)]
                    m = s.mean(0)
                    rr = np.random.default_rng(k['sd'] * 20 + j)
                    s = rot(s - m, w * rr.uniform(-26, 26)) * (1 + .5 * w, 1 - .72 * w) + m + (w * rr.uniform(20, 150), w * rr.uniform(-60, 20) + 10 * w * math.sin(u * 2 + j))
                    al = (1 - ss(p, .52 + .05 * j, .98))
                    dry(c, s, lerp(7, 24, w), mix(INK, NIGHT1, .3), .85 * al, 2 + int(5 * w), k['sd'] * 90 + j, u0=.35 * ss(p, .6, 1), u1=1 - .3 * ss(p, .6, 1))
    look = ss(u, .5, 2.2)
    with cam(c, 0, py, z, 1.0):
        br = math.sin(u * 2 * math.pi / 3.4)
        with at(c, 640, 800 - 4 * br, 1.32):
            elias_bust_side(c, headrot=lerp(6, -27, look), breath=br, blink=1 if 2.35 < u < 2.52 else 0, sway=6 * math.sin(u * 1.7))


# =========================================== 2. the chest opens, fence falls
CX, CY = 1010, 560          # where the heart is
CELL, COLS, ROWS = 48, V(15, 21), 5
FX0, FY0 = -COLS * CELL / 2, -30


def dust(c, x, y, k, seed, n=4, col=PAPER2, drift=60):
    r = np.random.default_rng(seed)
    for i in range(n):
        vx, vy, s = r.uniform(-20, drift), r.uniform(-40, 30), r.uniform(1.4, 3.6)
        a = (1 - k) * .9
        if a > .03:
            fill(c, blob(x + r.uniform(-14, 14) + vx * k, y + r.uniform(-14, 14) + vy * k + 90 * k * k, s * (1 - .5 * k), seed=seed + i, n=5), col, a, 0, tex=0, step=2)


def garden(c, u):
    """inside the chest; origin = opening centre, ground at y=+150"""
    beat = heartbeat(u)
    fill(c, A([(-760, -760), (760, -760), (760, 760), (-760, 760)]), NIGHT3, 1, 0, 5, 1.4, 40)
    if VERT: dry(c, [(-600, -360), (0, -385), (600, -350)], 150, mix(NIGHT4, NIGHT3, .4), .5, 14, 20, smooth=True)
    dry(c, [(-600, -210), (0, -240), (600, -200)], 150, NIGHT4, .5, 14, 21, smooth=True)
    dry(c, [(-600, -70), (0, -90), (600, -60)], 140, HAZE, .32, 14, 22, smooth=True)
    fill(c, cr([(-700, 60), (-420, -10), (-160, 40), (120, 0), (420, 36), (700, -20), (740, 800), (-740, 800)], True), NIGHT2, 1, 2, 6)
    fill(c, cr([(-740, 92), (-300, 70), (0, 78), (300, 68), (740, 96), (760, 820), (-760, 820)], True), (30, 40, 62), 1, 2, 7)
    with at(c, 0, 84, .62):
        house(c, 1, beat, smoke=1, t=u, sd=510)
    for i in range(3):
        with eroded(c, .36, 'streak', .7, 50 * i, 20, 3):
            fill(c, A([(-10 - 8 * i, 90), (54 + 8 * i, 90), (120 + 40 * i, 210 + 34 * i), (-40 - 26 * i, 210 + 34 * i)]), GOLD, .30 - .06 * i, 3, 23 + i, 0)
    r = np.random.default_rng(3)
    for i in range(V(110, 64)):                               # grass and little pale flowers
        x = r.uniform(-430, 430); y = 96 + r.uniform(0, 1) ** 1.3 * V(320, 180); s = lerp(.55, V(1.7, 1.4), (y - 96) / V(320, 180))
        mc = mix(NIGHT4, NIGHT3, r.uniform())
        if abs(x) < 80 and y < 150: continue
        sw = 5 * math.sin(u * 1.9 + x * .01)
        if i % 4 == 0:
            ink(c, [(x, y), (x + sw * .4, y - 20 * s), (x + sw, y - 40 * s)], 3.4 * s, NIGHT4, 1, .02, .3, smooth=True, seed=i + 1)
            for q in range(5):
                an = q * 1.257 + .3
                fill(c, blob(x + sw + 7 * s * math.cos(an), y - 42 * s + 6 * s * math.sin(an), 5 * s, 4 * s, seed=i * 9 + q, n=6), PAPER, .95, 0, tex=0, step=3)
            fill(c, blob(x + sw, y - 42 * s, 3 * s, seed=i, n=6), CHAR2, 1, 0, tex=0, step=2)
        else:
            for q in (-1, 0, 1):
                ink(c, [(x + q * 4, y), (x + q * 7 + sw * .4, y - 14 * s), (x + q * 13 + sw, y - 27 * s)], 4 * s, mc, .95, .02, .7, smooth=True, seed=i * 5 + q + 400)


def fence(c, u):
    """chain-link, cells let go one by one from the right"""
    r = np.random.default_rng(12)
    T0, T1 = 1.75, 3.85
    for j in range(ROWS):
        for i in range(COLS):
            o = (1 - i / (COLS - 1)) * .80 + (j / ROWS) * .10 + r.uniform(0, .10)
            sp = r.uniform(-1, 1)
            k = clamp((u - (T0 + o * (T1 - T0))) / .75)
            x, y = FX0 + (i + .5) * CELL, FY0 + (j + .5) * CELL
            h = CELL / 2
            if k >= 1: continue
            sd = i * 31 + j * 7 + 50
            segs = (((-h, 0), (0, -h), (h, 0)), ((-h, 0), (0, h), (h, 0)))
            if k <= 0:
                for q, s in enumerate(segs):
                    ink(c, [(x + a, y + b) for a, b in s], 4.2, PAPER2, .92, .02, .02, .6, .2, seed=sd + q)
            else:
                e = ss(k)
                for q, s in enumerate(segs):           # wire springs open, curls, drops
                    p = cr(s, n=6)
                    tt = np.linspace(0, 1, len(p))
                    curl = np.stack([np.cos(tt * 7 * (1 if q else -1)) * 13 * (1 - tt * .5), np.sin(tt * 7) * 13 * (1 - tt * .5)], 1)
                    p = p * (1 - e) + curl * e
                    p = rot(p, sp * 140 * k) + (x + sp * 26 * k + 16 * k, y - 16 * math.sin(k * 3.1) + 95 * k * k)
                    ink(c, p, 4.2 * (1 - .6 * k), PAPER2, .92 * (1 - ss(k, .45, .95)), .05, .3, .6, seed=sd + q)
                if k > .2: dust(c, x + sp * 26 * k + 16 * k, y + 70 * k * k, (k - .2) / .8, sd)
    # rails and posts crumble last
    k = ss(u, 3.0, 4.15)
    if k < 1:
        with eroded(c, k, 'blot', .5, 100, 40, 5):
            for i in range(0, 5):
                x = FX0 + i * COLS * CELL / 4
                fall = ss(u, 2.0 + (4 - i) * .38, 3.0 + (4 - i) * .38)
                with at(c, x, FY0 + ROWS * CELL + 14, 1, fall * (13 if i % 2 else -9)):
                    shape(c, [(-6, 6), (-6, -ROWS * CELL - 26), (6, -ROWS * CELL - 26), (6, 6)], GREY, 4, INK, 70 + i, closed_smooth=False)
        for i in range(14):
            q = clamp((u - 3.05 - i * .05) / .9)
            if 0 < q < 1: dust(c, FX0 + (i * 3.1 % 13) / 13 * COLS * CELL, FY0 + (i * 53 % 200), q, 900 + i, 4, GREY)


def shot2(c, u):
    beat = heartbeat(u); br = math.sin(u * 2 * math.pi / 3.2)
    push = ss(u, 3.95, 5.15)
    z = 1.24 * (1 + .05 * ss(u, 0, 4)) * math.exp(push ** 1.5 * math.log(3.1 / 1.24))
    hx, hy = CX, CY + 26                      # house on screen
    c.save()
    c.translate(lerp(CX, W / 2, ss(u, 0, 5)), lerp(hy + 10, 526, ss(u, 3.6, 5)))
    c.scale(z, z); c.translate(-hx, -hy)
    reseed(200)
    # hoodie fills the frame
    cloth = A([(-300, -900), (W + 300, -900), (W + 300, BOT), (-300, BOT)])
    fill(c, cloth, HOOD, 1, 0, 201, 1.5, 60)
    for i, (p, w) in enumerate([([(120, -100), (60, 300), (110, 700), (60, 1200)], 190), ([(1800, -100), (1870, 400), (1800, 900), (1850, 1200)], 210), ([(500, 60), (470, 460), (560, 900)], 110)]):
        dry(c, p, w, HOOD_D, .85, 14, 210 + i, smooth=True)
    dry(c, [(1500, -40), (1590, 300), (1560, 760)], 150, HOOD_L, .45, 12, 214, smooth=True)
    b = 5 * br
    for i, p in enumerate([[(300, -60), (330, 250), (270, 560), (320, 1140)], [(1660, -60), (1620, 260), (1680, 560), (1630, 1140)], [(330, 250), (440, 330), (520, 350)], [(1622, 260), (1540, 350), (1470, 370)],
                           [(560, V(2900, 1000)), (780, V(2900, 940)), (1200, V(2900, 940)), (1420, V(2900, 1000))], [(560, V(2900, 1000)), (510, V(2990, 1090)), (480, V(3100, 1200))], [(1420, V(2900, 1000)), (1470, V(2990, 1090)), (1500, V(3100, 1200))]]):
        ink(c, [(x, y + b * .5) for x, y in p], 11, INK, .95, smooth=True, seed=220 + i)
    if VERT:                                             # the tall frame sees more of him
        for i, p in enumerate([[(600, 180), (570, 520), (590, 900), (560, 1300), (590, 1700)], [(1390, 170), (1430, 540), (1400, 900), (1440, 1300), (1400, 1700)],
                               [(640, 1180), (800, 1140), (1180, 1140), (1350, 1180)], [(640, 1180), (600, 1300), (570, 1500)], [(1350, 1180), (1390, 1300), (1420, 1500)],
                               [(620, -40), (700, -200), (760, -420)], [(1300, -40), (1230, -200), (1170, -420)]]):
            ink(c, [(x, y + b * .5) for x, y in p], 11, INK, .95, smooth=True, seed=228 + i)
    # collar + drawstrings
    ink(c, [(520, -40), (760, 46 + b), (960, 74 + b), (1160, 46 + b), (1400, -40)], 16, INK, smooth=True)
    ink(c, [(560, -60), (780, 16 + b), (960, 40 + b), (1140, 16 + b), (1360, -60)], 7, RIM, .4, smooth=True)
    # the opening
    o = ss(u, .85, 2.0)
    pul = 1 + .018 * beat
    if o > 0:
        rx, ry = lerp(5, V(326, 500), ss(o, .18, 1)) * pul, lerp(40, V(452, 330), ss(o, 0, .75)) * pul
        a = np.linspace(0, 2 * np.pi, 26, endpoint=False)
        rr = np.random.default_rng(9).uniform(-1, 1, 26)

        def edge(k):
            return cr(np.stack([CX + (rx * k) * np.cos(a) * (1 + .035 * rr), CY + (ry * k) * np.sin(a) * (1 + .05 * rr) * (1 + V(.0, .12) * np.cos(2 * a))], 1), True, 6)
        fill(c, edge(1.0) + (6, 10), INK, .5, 2, 231, 0)
        fill(c, edge(1.035), PAPER2, 1, 3, 232)                    # torn paper rim
        e = edge(.985)
        with clip(c, e):
            with at(c, CX, CY, 1):
                garden(c, u); fence(c, u)
        outline(c, e, 7, INK, 1, 6, 233)
        outline(c, edge(1.04), 5, INK, 1, 7, 234)
        for i in range(12):
            q = i / 12 * 6.283 + .2
            p0 = (CX + rx * 1.07 * math.cos(q), CY + ry * 1.08 * math.sin(q))
            ink(c, [p0, (CX + (rx * 1.07 + 46) * math.cos(q + .04), CY + (ry * 1.08 + 40) * math.sin(q + .04))], 6, INK, .8 * o, .05, .7, seed=240 + i)
    else:
        glow(c, CX, CY, 130 * (.6 + .4 * beat), .55 * ss(u, .1, .7) * (.35 + .65 * beat), seed=8)
        ink(c, [(CX - 4, CY - 70), (CX + 4, CY), (CX - 2, CY + 74)], 7, INK, ss(u, .35, .8), smooth=True)
    if 0 < o < .5: glow(c, CX, CY, 200, .5 * (1 - o * 2), seed=8)
    for s, x in ((-1, 850), (1, 1090)):
        sw = 7 * math.sin(u * 1.6 + s)
        ink(c, [(x, V(48, 60) + b), (x + s * V(60, 75) * o + sw * .4, V(110, 150) + b), (x + sw + s * V(200, 235) * o, V(220, 300) - V(95, 70) * o + b)], 15, PAPER2, 1, .02, .02, .8, .15, smooth=True, seed=260 + s)
    c.restore()


# ============================================================ the street ===
F, CAMH, VX, VY = 1000., 2.2, 960., 600.


def P(X, Y, Z): return (VX + F * X / Z, VY - F * (Y - CAMH) / Z)


def street_layout():
    r = np.random.default_rng(21); out = []
    for side in (-1, 1):
        z = 3.2
        while z < 25:
            d = r.uniform(3.2, 5.2)
            out.append(dict(side=side, z0=z, z1=min(z + d, 26.5), h=r.uniform(7.5, 13.5), sd=len(out) + 1)); z += d + .1
    return out


BLD = street_layout()
WINS = []
_r = np.random.default_rng(77)
for _b in BLD:
    nz = 2 if _b['z1'] - _b['z0'] < 4 else 3
    for _f in range(int(_b['h'] // 2.7)):
        for _k in range(nz):
            za = lerp(_b['z0'], _b['z1'], (_k + .24) / nz); zb = lerp(_b['z0'], _b['z1'], (_k + .74) / nz)
            y = 1.1 + _f * 2.6
            X = _b['side'] * 6.2
            WINS.append(dict(q=[P(X, y, za), P(X, y + 1.5, za), P(X, y + 1.5, zb), P(X, y, zb)], z=(za + zb) / 2, lit=_r.uniform() < .36 and za > 4.2, sd=len(WINS) + 1, order=_r.uniform()))


def street_sky(c):
    painted_sky(c, [(0, NIGHT0), (.35, NIGHT1), (.62, NIGHT2), (1, NIGHT3)], -160, W + 160, *ext(160), 6, 260, 6)
    r = np.random.default_rng(2)
    for i in range(V(190, 70)):
        fill(c, blob(r.uniform(300, 1620), r.uniform(V(-560, -60), 420), r.uniform(1.2, 3.2), seed=i), PAPER, r.uniform(.25, .8), .2, tex=0, step=2)


def street_far(c):
    r = np.random.default_rng(5); x = 520
    while x < 1420:
        w = r.uniform(40, 90); h = r.uniform(50, 150)
        fill(c, A([(x, 700), (x, 640 - h), (x + w, 640 - h - r.uniform(-6, 6)), (x + w, 700)]), mix(NIGHT2, NIGHT1, r.uniform()), 1, 1.5, int(x))
        x += w
    fill(c, cr([(420, 664), (700, 648), (960, 652), (1240, 648), (1500, 664), (1500, 760), (420, 760)], True), (34, 44, 72), 1, 2, 31)


def street_ground(c):
    g = [P(-60, 0, 28), P(60, 0, 28), (W + 300, BOT), (-300, BOT)]
    fill(c, A(g), (38, 47, 74), 1, 1, 41, 1.4, 30)
    road = [P(-3.6, 0, 27), P(3.6, 0, 27), P(3.6, 0, V(1.4, 3.0)), P(-3.6, 0, V(1.4, 3.0))]
    fill(c, A(road), (45, 52, 74), 1, 1, 42, 1.4, 20)
    r = np.random.default_rng(6)
    for i in range(80):
        z = 1 / r.uniform(1 / 26, 1 / V(2.4, 3.4)); x = r.uniform(-3.3, 3.3); a, b = P(x, 0, z), P(x + r.uniform(.4, 1.6), 0, z * 1.01)
        dry(c, [a, lp(a, b, .5), b], 110 / z, mix(NIGHT1, NIGHT4, r.uniform()), .28, 5, 4000 + i)
    for s in (-1, 1):
        for X, w, o in ((3.6, 9, .95), (3.85, 5, .7)):
            q = [P(s * X, .0 if X < 3.7 else .12, z) for z in (27, 14, 8, 5, 3, V(2, 2.9))]
            ink(c, q, w, INK, o, .9, 0, seed=int(X * 100) + s, smooth=False)
    for i in range(9):                                       # worn centre dashes
        z0 = 4 + i * 2.6
        q = [P(-.07, 0, z0), P(.07, 0, z0), P(.07, 0, z0 + 1.1), P(-.07, 0, z0 + 1.1)]
        fill(c, A(q), PAPER2, .42, .8, 43 + i, 1, 5)
    for i in range(7):
        x, z = r.uniform(-3, 3), r.uniform(4, 13)
        ink(c, [P(x, 0, z), P(x + .3, 0, z + .5), P(x + .15, 0, z + 1.1), P(x + .6, 0, z + 1.6)], 34 / z, INK, .7, seed=60 + i)


def street_blds(c):
    for b in sorted(BLD, key=lambda b: -b['z0']):
        s = b['side']; X = s * 6.2; hz = ss(b['z0'], 3, 30)
        col = mix((26, 32, 52), (54, 68, 108), hz); col = mix(col, CHAR1, .30 * (b['sd'] % 2))
        front = A([P(X, 0, b['z0']), P(X, b['h'], b['z0']), P(X, b['h'], b['z1']), P(X, 0, b['z1'])])
        fr = A([P(X, 0, b['z0']), P(X, b['h'], b['z0']), P(X + s * 6, b['h'], b['z0']), P(X + s * 6, 0, b['z0'])])
        fill(c, fr, mix(col, INK, .45), 1, 1.5, b['sd'], 1, 20); outline(c, fr, 60 / b['z0'] ** .8 * .3, INK, .9, 4, b['sd'])
        fill(c, front, col, 1, 1.5, b['sd'] + 5, 1.2, 16)
        with clip(c, front):
            r = np.random.default_rng(b['sd'])
            for i in range(6):
                y = r.uniform(0, b['h'])
                dry(c, [P(X, y, b['z0']), P(X, y, (b['z0'] + b['z1']) / 2), P(X, y, b['z1'])], 260 / b['z0'], mix(col, NIGHT4 if i % 2 else INK, .35), .4, 7, b['sd'] * 80 + i)
        outline(c, front, 30 / b['z0'] ** .6, INK, 1, 5, b['sd'] + 9)
        ink(c, [P(X - s * .2, b['h'] - .5, b['z0']), P(X - s * .2, b['h'] - .5, b['z1'])], 24 / b['z0'] ** .6, INK, .9, .02, .1)
    for w in WINS:
        fill(c, A(w['q']), (15, 20, 36), 1, .8, w['sd'], 1, 6); outline(c, A(w['q']), max(2, 20 / w['z'] ** .8), INK, 1, 4, w['sd'])


def lit_windows(c, level):
    """level(w)->0..1 cold off-white lights"""
    for w in WINS:
        if not w['lit']: continue
        a = level(w)
        if a <= .01: continue
        q = A(w['q']); m = q.mean(0); lw = max(1.5, 13 / w['z'] ** .8)
        fill(c, q, mix((150, 156, 170), PAPER, .55), .85 * a, 1, w['sd'], 1, 6)
        ink(c, [lp(q[0], q[3], .5), lp(q[1], q[2], .5)], lw, INK, a); ink(c, [lp(q[0], q[1], .5), lp(q[3], q[2], .5)], lw, INK, a)
        outline(c, q, max(2, 20 / w['z'] ** .8), INK, a, 4, w['sd'])
        glow(c, m[0], m[1], 520 / w['z'], .22 * a, (170, 180, 205), 3, w['sd'])


def gate(c, u, lit, creak=0.):
    """gate wide open in front of the lot (world space)"""
    Z = 21.5
    for s in (-1, 1):
        a = math.radians(112 + creak * s * 5)                 # opened outwards, past square
        hx = s * 3.15; ex, ez = hx - s * 2.5 * math.cos(a), Z - 2.5 * math.sin(a)
        for j in range(6):
            k = j / 5; x, z = lerp(hx, ex, k), lerp(Z, ez, k)
            ink(c, [P(x, .12, z), P(x, 1.7 + .3 * math.sin(k * math.pi), z)], 5, INK, 1, .02, .05, .4, seed=j + 20 * s + 90)
        for y in (.3, 1.5):
            ink(c, [P(hx, y, Z), P(ex, y, ez)], 5.5, INK, 1, .02, .02, .4, seed=int(y * 10) + s + 80)
        x0, y0 = P(hx, 0, Z); x1, y1 = P(hx, 2.5, Z)
        shape(c, [(x0 - 5, y0 + 2), (x1 - 5, y1), (x1 + 5, y1), (x0 + 5, y0 + 2)], mix(CHAR2, GOLD_LO, .3 * lit), 3.6, INK, 95 + s, closed_smooth=False)
    r = np.random.default_rng(14)                             # what is left of the fence
    for i, X in enumerate((-6.1, -5.1, -4.1, 4.2, 5.1, 6.0)):
        a = P(X, 0, Z + .4); L = r.uniform(26, 46)
        ink(c, [a, (a[0] + r.uniform(-16, 16), a[1] - L)], 6.5, CHAR3, 1, .02, .1, seed=110 + i)
    ink(c, [P(-5.2, .8, Z + .4), P(-4.6, .35, Z + .4), P(-4.1, .75, Z + .4)], 2.6, CHAR3, .9, smooth=True)
    ink(c, [P(5.1, .7, Z + .4), P(5.6, .2, Z + .4), P(6.0, .35, Z), P(5.8, .1, Z)], 2.6, CHAR3, .9, smooth=True)


def gold_road(c, lit, beat):
    if lit <= .01: return
    for i, (w0, w1, a) in enumerate(((1.0, 3.0, .15), (.75, 2.0, .16), (.5, 1.2, .18))):
        q = [P(-w0 + .3, 0, 27), P(w0 + .3, 0, 27), P(w1 + .3, 0, 7.5 + i * 2.6), P(.3 - w1, 0, 7.5 + i * 2.6)]
        with eroded(c, .42, 'streak', 1.3, 60 * i, 33 * i, 3):
            fill(c, A(q), GOLD, a * 2.1 * lit * (1 + .15 * beat), 3, 51 + i, 0, 14)


HOUSE_S = 1.12


def street(c, u, x=0., y=0., z=1., lit=1., cold=lambda w: 1., beat=0., creak=0.):
    cc = dict(cx=VX, cy=640)
    with cam(c, x, y, z, .55, **cc): drawbg(c, 'st_sky', street_sky)
    with cam(c, x, y, z, .8, **cc): drawbg(c, 'st_far', street_far, res=1.4)
    with cam(c, x, y, z, 1., **cc):
        drawbg(c, 'st_ground', street_ground, m=300, res=1.4)
        gold_road(c, lit, beat)
        hx, hy = P(0, 0, 27.5)
        glow(c, hx + 20, hy - 60, 460, .5 * lit * (1 + .08 * beat), seed=12)
        with at(c, hx, hy, HOUSE_S): house(c, lit, beat, smoke=lit, t=u, sd=520)
        gate(c, u, lit, creak)
        drawbg(c, 'st_bld', street_blds, m=300, res=1.4)
        lit_windows(c, cold)
        for s in (-1, 1):                                     # gold kiss on the nearest facades
            ink(c, [P(s * 6.15, .2, 26.3), P(s * 6.15, 4, 26.3), P(s * 6.15, 9, 26.3)], 9, GOLD, .5 * lit, .1, .8, seed=130 + s)


def lamp(c, x, y, s, sd):
    ink(c, [(x, y), (x + 3, y - 340 * s), (x + 4, y - 640 * s)], 20 * s, INK, 1, .01, .02, seed=sd)
    ink(c, [(x + 4, y - 630 * s), (x + 30 * s, y - 700 * s), (x + 110 * s, y - 706 * s)], 13 * s, INK, 1, .02, .1, smooth=True, seed=sd + 1)
    shape(c, [(x + 80 * s, y - 716 * s), (x + 150 * s, y - 712 * s), (x + 160 * s, y - 690 * s), (x + 76 * s, y - 690 * s)], CHAR1, 5 * s, INK, sd + 2, closed_smooth=False)


def wind(c, u, a, y0=420, y1=900, n=4, sp=520):
    """soft gusts: thin dry strokes crossing the frame"""
    r = np.random.default_rng(33)
    for i in range(n):
        y = r.uniform(y0, y1); ph = r.uniform(0, 5); L = r.uniform(300, 560)
        x = ((u + ph) * sp * r.uniform(.7, 1.2)) % (W + 1600) - 900
        pp = [(x + j * L / 6, y + 16 * math.sin(j * .9 + u * 1.3 + i)) for j in range(7)]
        ink(c, pp, 5, PAPER2, a, .5, .5, smooth=True, seed=170 + i)


def shot3(c, u):
    out = ss(u, -.35, 3.6)
    z = lerp(1.80, 1., out) + .05 * ss(u, 3.4, 6.4)
    x = lerp(0, 14, ss(u, 1, 6))
    street(c, u, x, 0, z, 1, lambda w: .55 if w['order'] < .55 else 0, heartbeat(u, 1.5))
    with cam(c, x, 0, z, 1.7, cx=VX, cy=640):
        lamp(c, V(590, 330), V(1360, 1130), V(1.35, 1.25), 150)
        with at(c, V(1330, 1650), V(1360, 1130), V(1.35, 1.25), sx=-V(1.35, 1.25)): lamp(c, 0, 0, 1, 156)
    wind(c, u, .35)


# ==================================================== 4. leaf and gate =====
def s4_far(c):
    r = np.random.default_rng(9)
    x = -160
    while x < W + 160:
        w = r.uniform(110, 240); h = r.uniform(140, 380)
        if 1050 < x + w / 2 < 1720: h = r.uniform(30, 90)
        p = A([(x, 830), (x, 740 - h), (x + w, 740 - h + r.uniform(-10, 10)), (x + w, 830)])
        col = mix(NIGHT2, NIGHT1, r.uniform(.2, .9)); fill(c, p, col, 1, 2, int(abs(x)) + 1); outline(c, p, 5, INK, .8, 4, int(abs(x)) + 3)
        for i in range(int(w // 52)):
            for j in range(int(h // 74)):
                q = (x + 18 + i * 52, 740 - h + 26 + j * 74)
                fill(c, A([q, (q[0] + 24, q[1]), (q[0] + 24, q[1] + 38), (q[0], q[1] + 38)]), (17, 23, 42), 1, 1, i * 7 + j + 1, 1, 6)
        x += w + 2


def s4_ground(c):
    fill(c, A([(-200, 762), (W + 200, 756), (W + 200, BOT), (-200, BOT)]), (40, 49, 76), 1, 2, 5, 1.4, 30)
    fill(c, A([(-200, 868), (W + 200, 862), (W + 200, BOT), (-200, BOT)]), (47, 54, 78), 1, 2, 6, 1.4, 30)
    ink(c, [(-200, 868), (500, 872), (1200, 864), (W + 200, 862)], 9, INK, .95, .01, .01)
    ink(c, [(-200, 884), (700, 886), (W + 200, 878)], 4, INK, .6, .01, .01)
    ink(c, [(-200, 764), (900, 760), (W + 200, 758)], 6, INK, .8, .01, .01)
    r = np.random.default_rng(10)
    for i in range(V(90, 46)):
        x, y = r.uniform(-160, W), r.uniform(890, V(1420, 1160)); L = r.uniform(120, 460)
        dry(c, [(x, y), (x + L / 2, y + 3), (x + L, y)], r.uniform(14, 40), mix(NIGHT1, NIGHT4, r.uniform()), .3, 6, 300 + i)
    for i in range(6):
        x = r.uniform(0, W); y = r.uniform(900, 1060)
        ink(c, [(x, y), (x + 30, y + 14), (x + 70, y + 8), (x + 110, y + 26)], 5, INK, .7, seed=i + 1)


LEAFP = cr(V([(720, -260), (860, 60), (1130, 250), (1080, 440), (920, 590), (890, 780), (960, 905), (1130, 930), (1290, 870), (1480, 690), (1800, 500)], [(-180, 300), (180, 420), (430, 610), (640, 560), (840, 700), (960, 900), (1130, 924), (1290, 860), (1500, 640), (1760, 560), (2140, 380)]), n=20)


def shot4(c, u):
    x = lerp(-40, 40, ss(u, 0, 5)); z = 1.02 + .03 * u / 5
    beat = heartbeat(u, 1.5)
    with cam(c, x, 0, z, .15): drawbg(c, 'st_sky', street_sky)
    with cam(c, x, 0, z, .5): drawbg(c, 's4_far', s4_far)
    v = max(0, u - 1.5)
    swing = math.exp(-v * .55) * math.sin(v * 2.5)
    with cam(c, x, 0, z, 1):
        drawbg(c, 's4_ground', s4_ground)
        glow(c, 1400, 640, 560, .5 * (1 + .08 * beat), seed=15)
        with at(c, 1370, 788, 1.35): house(c, 1, beat, smoke=1, t=u, sd=530)
        for i in range(3):                                    # light on the ground
            with eroded(c, .4, 'streak', 1.3, 70 * i, 90, 3):
                fill(c, A([(1330 - i * 14, 792), (1500 + i * 14, 792), (1560 + 70 * i, 1000 + 40 * i), (1180 - 60 * i, 1000 + 40 * i)]), GOLD, .30 - .06 * i, 3, 35 + i, 0, 16)
        # gate leaf: hinge at x=1130, swinging toward us
        hx, by, H0 = 1130, 878, 330
        ang = math.radians(128 + 15 * swing)
        def GP(k, y): return (hx + 300 * k * math.cos(ang), by + 74 * k * math.sin(ang) - y * (1 + .16 * k * math.sin(ang)))
        for j in range(8):                                    # its long shadow
            k = j / 7; a = GP(k, 0)
            ink(c, [a, (a[0] - 90 - 20 * k, a[1] + 90), (a[0] - 210 - 60 * k, a[1] + 230)], 10, INK, .38, .02, .8, seed=j + 60)
        for j in range(8):
            k = j / 7; top = H0 - 60 + 46 * math.sin(k * math.pi * .5 + .5)
            ink(c, [GP(k, 14), GP(k, top * .5), GP(k, top)], 11, INK, 1, .02, .03, .8, seed=j + 70)
            rimink(c, [(GP(k, 20)[0] + 4, GP(k, 20)[1]), (GP(k, top)[0] + 4, GP(k, top)[1])], 3, .7, GOLD, seed=j + 170)
            q = GP(k, top); ink(c, [(q[0], q[1] + 4), (q[0], q[1] - 24)], 14, INK, 1, .02, .9, .3, seed=j + 80)
        for y in (44, 250):
            ink(c, [GP(0, y), GP(.5, y + 2), GP(1, y)], 12, INK, 1, .01, .01, .8, seed=y)
        ink(c, [GP(0, 60), GP(.5, 140), GP(1, 240)], 7, INK, 1, .02, .02, .8)
        for px in (hx + 8, hx + 520):
            shape(c, [(px - 17, by + 8), (px - 15, by - 392), (px + 15, by - 392), (px + 17, by + 8)], CHAR1, 7, INK, px, closed_smooth=False)
            shape(c, [(px - 26, by - 390), (px, by - 424), (px + 26, by - 390)], CHAR2, 6, INK, px + 1, closed_smooth=False)
        rimink(c, [(hx + 20, by), (hx + 19, by - 200), (hx + 18, by - 380)], 5, .7, GOLD)
        ink(c, [(hx + 508, by - 260), (hx + 440, by - 180), (hx + 470, by - 90), (hx + 410, by - 30)], 4.5, CHAR3, 1, smooth=True)   # torn wire
        for i, xx in enumerate((90, 330, 560, 760)):
            with at(c, xx, 880, 1, (-7, 4, -13, 18)[i]):
                shape(c, [(-8, 6), (-7, -210 + 24 * i), (7, -212 + 24 * i), (8, 6)], CHAR2, 5, INK, 90 + i, closed_smooth=False)
        ink(c, [(86, 730), (200, 830), (330, 740), (430, 850), (540, 760)], 4, CHAR3, .9, smooth=True)
        m = abs(math.cos(v * 2.5)) * math.exp(-v * .55) * (v > 0)
        for i in range(3):                                    # creak marks at the hinge
            a = -.9 + i * .5
            ink(c, [(hx + 46 + 22 * math.cos(a), by - 300 + 30 * math.sin(a)), (hx + 46 + 52 * math.cos(a), by - 300 + 60 * math.sin(a))], 5, PAPER2, .8 * m, .1, .5, seed=i + 240)
        # the leaf
        k = clamp(u / 5.1); k = k + .035 * math.sin(k * 14)
        q = clamp(k) * (len(LEAFP) - 1.01); i = int(q); p = lp(LEAFP[i], LEAFP[i + 1], q - i)
        sh = max(0, 1 - (930 - p[1]) / 400)
        if sh > 0: fill(c, blob(p[0] - 30, 962, 46 * sh + 8, 8, seed=3), INK, .45 * sh, 1, 9, 0)
        leaf(c, p[0], p[1], 1.0, 40 + u * 105 + 30 * math.sin(u * 3), math.cos(u * 3.3))
        for i in range(2):
            m = max(0, int(q) - 16 - i * 7); s = LEAFP[m:max(m + 2, int(q) - 5)] + (0, -14 + i * 34)
            if len(s) > 4: ink(c, s, 5, PAPER2, .5 - .15 * i, .8, .2, seed=250 + i)
    wind(c, u + 6, .4, V(-60, 300), 900, V(6, 4))


# ======================================================= 5. lights out =====
def shot5(c, u):
    if u < 3.98:
        groups = [.5, 1., 1.5, 2., 2.5, 3.]

        def cold(w):
            t = groups[int(w['order'] * 5.999)]
            if u < t - .01: return 1.
            if u < t + .07: return .25
            if u < t + .15: return .7                      # flicker
            return 0.
        g = 1.
        if u >= 3.0: g = lerp(1, .55, ss(u, 3., 3.3))
        if u >= 3.4: g = (.25, .5, .16, .34, .1, .05, .0, 0)[min(7, int((u - 3.4) * 12))]
        n = sum(u > t for t in groups)
        z = 1.0 + .06 * u / 4
        street(c, u, 0, 0, z, g, cold, heartbeat(u, 1.) * g)
        dark = lerp(0, .55, n / 6) + (.45 * (1 - g))
        with cam(c, 0, 0, z, 1.25):
            with at(c, V(725, 690), 1050, 1.16):
                b, h, legs = elias_back(c, math.sin(u * 2), .25 + .3 * g)
            c.drawRect(skia.Rect(-300, -900, W + 300, 2200), skia.Paint(Color=rgba((5, 7, 15), dark * .97)))
            glow(c, 965, 600, 300, .35 * g * (n > 2), seed=16)
            with at(c, V(725, 690), 1050, 1.16):
                a = ss(u, 2.0, 3.8)
                for i, p in enumerate(legs): outline(c, p, 4.5, PAPER2, a * .8, 3, 64 + i)
                for i, p in enumerate((b, h)):
                    fill(c, p, (8, 10, 20), a, 1, 66 + i, .3); outline(c, p, 5, PAPER2, a, 4, 60 + i)
    else:
        v = u - 4
        c.clear(rgba((7, 9, 18)))
        for i in range(V(-3, 0), V(8, 5)):
            dry(c, [(-100, 160 + i * 210), (900, 130 + i * 215), (2050, 170 + i * 205)], 200, NIGHT1, .22, 16, 640 + i, smooth=True)
        z = 1 + .05 * v / 2
        blk = (9, 11, 21)
        with cam(c, 0, 0, z):
            br = math.sin(v * 2.4)
            with at(c, 960, 640, 1.5):
                body, hood, face = bust_front_paths(-.1, br)
                fill(c, body, blk, 1, 1, 1, .3)
                outline(c, body, 6, PAPER, .92, 5, 70)
                fill(c, hood, blk, 1, 1, 2, .3)
                outline(c, hood, 6, PAPER, .95, 4, 71); outline(c, face, 4.5, PAPER, .85, 3, 72)
                bl = 1 if 1.0 < v < 1.17 else 0
                eye(c, -36, -88, 8, bl, PAPER); eye(c, 36, -88, 8, bl, PAPER)
                for s in (-1, 1):
                    ink(c, [(s * 26, 80), (s * 27, 150), (s * 25 + 3 * br, 220)], 4, PAPER2, .7, .02, .1, smooth=True)
                    ink(c, [(s * 236, 270), (s * 222, 330), (s * 226, 400)], 5, PAPER2, .5, smooth=True)
