"""Shots 6-10: chorus, vultures, angels, the walk, the candle."""
from cast import *
from shots_a import street_sky, dust

# ================================================== 6-7. terrace at night ===
SX = V((610, 843, 1077, 1310), (300, 575, 850, 1125))           # the four of them
SY, SS = 800, V(1.16, 1.38)
Q = SS / 1.38
TINT = ((74, 80, 98), (92, 97, 112), (66, 72, 92), (84, 90, 106))
EX, EY, ES = V((960, 1270, 1.12), (1590, 648, .72))      # tall frame: he sits in front, back turned to them


def terrace_bg(c):
    painted_sky(c, [(0, NIGHT0), (.4, NIGHT1), (.75, NIGHT2), (1, NIGHT3)], -260, W + 260, *ext(260), 16, 260, 6)
    r = np.random.default_rng(15); x = -260
    while x < W + 260:
        w = r.uniform(80, 190); h = r.uniform(60, 260)
        p = A([(x, 760), (x, 610 - h), (x + w, 610 - h), (x + w, 760)])
        fill(c, p, mix(NIGHT1, NIGHT2, r.uniform()), 1, 2, int(x) + 400)
        for i in range(int(w * h / 3800)):
            a, b = x + r.uniform(12, w - 18), 610 - h + r.uniform(16, h + 40)
            fill(c, A([(a, b), (a + 8, b), (a + 8, b + 12), (a, b + 12)]), PAPER2, r.uniform(.15, .6), .5, i + 1, .5, 4)
        x += w + 3


def terrace_rail(c):
    for y, w in ((560, 16), (584, 6), (770, 12)):
        ink(c, [(-260, y), (600, y + 2), (W + 260, y - 1)], w, INK, 1, .01, .01, seed=y)
    for i in range(48):
        x = -240 + i * 50
        ink(c, [(x, 566), (x + 2, 670), (x, 772)], 7, INK, 1, .02, .02, seed=i + 60)
    for x in (-60, 640, 1340, 2040):
        shape(c, [(x - 16, 780), (x - 15, 100), (x + 15, 100), (x + 16, 780)], CHAR1, 7, INK, x + 300, closed_smooth=False)


def string_lights(c, u):
    for k, (x0, x1) in enumerate(((-60, 640), (640, 1340), (1340, 2040))):
        f = lambda t: (lerp(x0, x1, t), 116 + 4 * 108 * t * (1 - t) + 3 * math.sin(u * 1.3 + k + t * 3))
        ink(c, [f(i / 12) for i in range(13)], 4, INK, 1, .01, .01, smooth=True, seed=90 + k)
        for i in range(1, 9):
            x, y = f(i / 9)
            glow(c, x, y + 14, 60, .32, (205, 210, 222), 2, seed=k * 10 + i)
            fill(c, blob(x, y + 14, 8, 10, seed=k * 10 + i, n=6), PAPER, .95, .3, tex=0, step=3)


def table(c, sh=None):
    top = A([(40, 806), (1880, 800), (2060, 922), (-140, 930)])
    fill(c, A([(-140, 926), (2060, 918), (2060, BOT), (-140, BOT)]), (128, 134, 150), 1, 2, 5, 1.3, 26)
    fill(c, top, (176, 178, 184), 1, 2, 6, 1.3, 20)
    for i in range(13):
        x = -100 + i * 175
        dry(c, [(x, 934), (x + 14, 1010), (x - 10 + 20 * (i % 2), 1200)], 54, CHAR3, .30, 8, 40 + i, smooth=True)
        ink(c, [(x + 60, 932), (x + 66, 1000), (x + 52, 1110)], 5, INK, .5, .1, .7, smooth=True, seed=60 + i)
    if sh:
        with clip(c, top): sh()
    outline(c, top, 7, INK, 1, 5, 7)
    r = np.random.default_rng(4)
    for i, x in enumerate((180, 430, 520, 720, 990, 1040, 1260)):               # glasses, bottles
        y = 862 + r.uniform(-16, 20)
        if i % 3 == 1:
            shape(c, [(x - 19, y), (x - 19, y - 78), (x - 8, y - 104), (x - 7, y - 140), (x + 7, y - 140), (x + 8, y - 104), (x + 19, y - 78), (x + 19, y)], (34, 42, 66), 5, INK, 80 + i, closed_smooth=False)
            rimink(c, [(x - 11, y - 14), (x - 11, y - 70)], 3, .6)
        else:
            shape(c, [(x - 17, y - 46), (x + 17, y - 46), (x + 13, y), (x - 13, y)], (104, 114, 140), 4.5, INK, 80 + i, closed_smooth=False)
            ink(c, [(x - 13, y - 28), (x + 13, y - 28)], 3, INK, .7)
    # the untouched glass in front of Elias
    x, y = V(1290, 1440), 868
    shape(c, [(x - 17, y - 46), (x + 17, y - 46), (x + 13, y), (x - 13, y)], (150, 156, 170), 4.5, INK, 99, closed_smooth=False)


def slap(ph):
    """hand height over one second, impact at ph=0"""
    ph %= 1
    if ph < .32: return 0.
    if ph < .82: return ss(ph, .32, .82)
    return 1 - ((ph - .82) / .18) ** 2


CHANT = (.95, .25, .65, .15, .9, .7, .3, .1)


def chant(u, i):
    x = (u + .02) * 4 + (i % 2) * .0
    k = int(math.floor(x)); f = x - k
    return lerp(CHANT[(k + i * 2) % 8], CHANT[(k + 1 + i * 2) % 8], ss(f, .4, 1)) if i != 9 else 0


ARMS = ((0, 1, 0.), (2, 1, .5), (1, 2, .5), (3, 2, 0.))      # who, on whom, beat offset


def smokers(c, u, K=(0, 0, 0, 0), open_=(0, 0, 0, 0), sing=1.):
    """the four silhouettes; K morphs man -> vulture"""
    hit = [0.] * 4
    for a, b, o in ARMS:
        ph = (u - o) % 1
        hit[b] += math.exp(-ph * 7) * (1 - K[b]) * (1 - K[a])
    pos = []
    for i in range(4):
        sway = 8 * math.sin(u * math.pi * 2 + i * 1.3) * (1 - K[i])
        pos.append((SX[i] + sway, SY + 9 * hit[i] - 5 * abs(math.sin(u * math.pi * 2))))
    reach = []
    for n, (a, b, o) in enumerate(ARMS):                      # arms, behind the neighbour's back
        al = 1 - ss(max(K[a], K[b]), .0, .5); ph = (u - o) % 1; h = slap(ph); d = 1 if b > a else -1
        sh = (pos[a][0] + d * 96 * Q, pos[a][1] - 190 * Q); tip = (pos[b][0] + d * 132 * Q, pos[b][1] - 250 * Q)
        hand = (tip[0] + d * 10 * h, tip[1] - 118 * Q * h); el = ik(sh, (hand[0], hand[1] + 10), 190, 190, -d if h > .2 else -d)
        reach.append((al, d, hand, tip, ph, sh, el))
        if al > .01:
            with group(c, al):
                arm = limb([sh, (lerp(sh[0], hand[0], .6), lerp(sh[1], hand[1], .35) + 20), (hand[0] - d * 8, hand[1] + 8)], [80 * Q, 70 * Q, 48 * Q])
                fill(c, arm, mix(TINT[a], INK, .12), 1, 1.5, 790 + n); outline(c, arm, 5, INK, .9, 4, 795 + n)
    for i in (0, 3, 1, 2):
        x, y = pos[i]; k = K[i]; flip = 1 if i < 3 else 1
        col = mix(TINT[i], (44, 47, 60), k)
        # smoke leaves them continuously
        wisps(c, x, y - 420 * Q, u + i * 3.1, 9, 170, 270, mix(col, HAZE, .3), .62, 700 + i)
        with at(c, x, y, SS):
            fl = math.cos((u - i * .04) * 2 * math.pi)          # down-stroke lands on the beat
            wing(c, -70, -215, -1, open_[i], fl, mix(col, INK, .25), 720 + i * 60, .80)
            wing(c, 26, -215, 1, open_[i], fl, mix(col, INK, .25), 1500 + i * 60, .80)
            p = morph(k, 1, math.sin(u * 3 + i))
            tr = 4 * k * (1 - k)
            with eroded(c, .20 * (1 - k) + .05 + .30 * tr, 'smoke', .62, 90 * i, -u * 70 % 1024, 2.2):
                fill(c, p, col, 1, 2 + 6 * tr, 740 + i, 1, 7)
                with clip(c, p):
                    dry(c, [(-90, -40), (-70, -160), (-10, -330)], 90, mix(col, HAZE, .35), .35, 9, 750 + i, smooth=True)
                    dry(c, [(90, 20), (80, -100), (50, -220)], 70, INK, .35, 8, 755 + i, smooth=True)
            outline(c, p, 5, INK, lerp(.5, .9, k), 7, 760 + i, 2.5 + 5 * tr, .035)
            for q in range(3):
                sx = (-1, 1, 1)[q] * (112, 118, 60)[q]
                ink(c, [(sx, (-120, -40, -300)[q]), (sx * 1.12 + 6 * math.sin(u * 3 + q), (-170, -100, -350)[q]), (sx * 1.02 + 14 * math.sin(u * 3 + q), (-230, -165, -410)[q])], 13, mix(col, HAZE, .3), .5 * (1 - k), .3, .7, smooth=True, seed=770 + q + i * 5)
            vulture_marks(c, k)
            if k < .45:
                mouth(c, 6 * (1 if i < 2 else -1), -272, chant(u, i) * sing, 18, PAPER, 1 - k * 2.2)
        if 0 < k < 1:
            wisps(c, x, y - 120, u * 2 + i, 9, 300 * Q, 420 * Q, mix(col, HAZE, .2), .7 * tr, 780 + i)
    for n, (a, b, o) in enumerate(ARMS):                      # hands, in front of the shoulders
        al, d, hand, tip, ph, sh, el = reach[n]
        if al <= .01: continue
        with group(c, al), at(c, hand[0] * (1 - Q), hand[1] * (1 - Q), Q):
            col = mix(TINT[a], HAZE, .16)
            # open palm resting on the shoulder, fingers pointing away
            hd = cr([(hand[0] - d * 34, hand[1] + 4), (hand[0] - d * 26, hand[1] + 19), (hand[0] + d * 6, hand[1] + 24), (hand[0] + d * 34, hand[1] + 24),
                     (hand[0] + d * 46, hand[1] + 14), (hand[0] + d * 36, hand[1] - 1), (hand[0] + d * 6, hand[1] - 13), (hand[0] - d * 22, hand[1] - 13)], True, 6)
            fill(c, hd, col, 1, 1, 800 + n); outline(c, hd, 4.5, INK, .8, 3, 805 + n)
            for q in (0, 1, 2):
                ink(c, [(hand[0] + d * 14, hand[1] + 1 + q * 7), (hand[0] + d * (38 + 3 * q), hand[1] + 5 + q * 6)], 3.2, INK, .75, .4, .05)
        if ph < .26:                                          # impact strokes
            e = ph / .26
            for q in range(6):
                an = -math.pi * (.08 + .84 * q / 5)
                r0, r1 = 46 + 46 * e, 74 + 74 * e
                ink(c, [(tip[0] + r0 * math.cos(an), tip[1] + r0 * math.sin(an)), (tip[0] + r1 * math.cos(an), tip[1] + r1 * math.sin(an))], 8 * (1 - e) + 2, PAPER2, .9 * (1 - e) * al, .1, .5, seed=810 + q)


def terrace(c, u, fx, fy, z, K=(0,) * 4, op=(0,) * 4, over=None, sh=None, blink=0., sing=1.):
    x, y = fx - W / 2, fy - H / 2
    with cam(c, x, y, z, .35): drawbg(c, 'ter_bg', terrace_bg, m=260)
    with cam(c, x, y, z, .75): drawbg(c, 'ter_rail', terrace_rail, m=260); string_lights(c, u)
    with cam(c, x, y, z, 1.):
        smokers(c, u, K, op, sing)
        if VERT: table(c, sh)
        with at(c, EX, EY, ES):
            elias_front(c, look=-.35, breath=math.sin(u * 2), blink=blink, sway=3 * math.sin(u))
        if not VERT: table(c, sh)
        if over: over()


def shot6(c, u):
    bl = 1 if (1.9 < u < 2.05 or 6.45 < u < 6.6) else 0
    if u < 3 - 1e-6:   terrace(c, u, V(960, 960 + 14 * u), V(735, 540), 1.0 + .012 * u, blink=bl)
    elif u < 5 - 1e-6: terrace(c, u, V(945, 712) + 14 * (u - 3), V(600, 530), V(1.62, 1.85) + .03 * (u - 3))
    elif u < 5.5 - 1e-6: terrace(c, u, SX[1] + V(0, 10), V(540, 455), V(2.7, 3.5))
    elif u < 6 - 1e-6: terrace(c, u, SX[2] - V(0, 10), V(540, 455), V(2.7, 3.5))
    else:              terrace(c, u, V(960, 1400 + 30 * (u - 6)), V(960, 600), V(1.42, 1.72) + .05 * (u - 6), blink=bl)


# -------------------------------------------------- 7b. shadows on the table
_wl = [(-.13, .30), (-.20, .46), (-.42, .46), (-.62, .50), (-.86, .56), (-1.08, .58), (-.98, .66), (-1.16, .76), (-1.0, .79), (-1.12, .93), (-.94, .89), (-.99, 1.03), (-.76, .92), (-.44, .80), (-.18, .70)]
VSH = [(-.07, -.3)] + _wl + [(-.07, .74), (-.07, .88), (-.02, .97), (.08, 1.0), (.17, .95), (.27, .84), (.15, .87), (.10, .82), (.12, .72)] + [(.04 - x, v) for x, v in _wl[::-1]] + [(.11, -.3)]


def shmap(a, v):
    """table plane, then up the wall over Elias"""
    if v < 1:
        s = v / (v + (1 - v) * .30) if v > 0 else v * 3
        return 960 + a * lerp(1300, 300, s), lerp(1190, 620, s)
    w = v - 1
    return 960 + a * (300 + 520 * w), 620 - 640 * w


def vshadow(c, off, g, flap, sc, sd, a=.62):
    p = []
    for x, v in VSH:
        v2 = v + flap * .10 * min(1, abs(x)) ** 1.3 * (abs(x) > .2)
        p.append((x * sc + off * (1 - .55 * clamp(v2 * g)), v2 * g))
    q, _, _ = resample(cr(p, True, 5), .02, True)
    fill(c, A([shmap(*z) for z in q]), (9, 12, 26), a, 5, sd, .3, 12)


def dining_bg(c):
    painted_sky(c, [(0, NIGHT1), (.45, NIGHT2), (1, NIGHT3)], -260, W + 260, *ext(260), 26, 240, 7)
    r = np.random.default_rng(5)
    for i in range(9):
        x = -200 + i * 290
        ink(c, [(x, -260), (x + 4, 300), (x, 700)], 6, INK, .45, .02, .02, seed=i + 1)
    fill(c, A([(-260, 700), (W + 260, 700), (W + 260, BOT), (-260, BOT)]), (27, 35, 60), 1, 2, 12)


def long_table(c):
    t = A(V([(660, 620), (1260, 620), (3216, 1735), (-1296, 1735)], [(660, 620), (1260, 620), (2260, 1190), (-340, 1190)]))
    fill(c, t, (190, 190, 192), 1, 2, 5, 1.4, 24)
    with clip(c, t):
        for i in range(16):
            y = 625 + V(980, 565) * (i / 16) ** 1.8
            dry(c, [(100, y), (960, y + 6), (1820, y)], 10 + i * 3, NIGHT4 if i % 2 else PAPER, .11, 8, 70 + i, smooth=True)
    outline(c, t, 8, INK, 1, 6, 7)


def shot7(c, u):
    if u < 3 - 1e-6:
        K = [ss(u, .15 + .3 * j, 1.05 + .3 * j) for j in (0, 1, 2, 3)]
        op = [ss(u, 1.0 + .28 * j, 1.8 + .28 * j) for j in (0, 1, 2, 3)]

        def over():                                          # tall frame: they fall down the cloth and onto him
            for j in range(4):
                g = ss(u, 1.0 + .2 * j, 2.95)
                if g <= 0: continue
                fl = math.cos(u * 2 * math.pi - j * .4)
                p, _, _ = resample(cr([(x, v + fl * .09 * abs(x) ** 1.3 * (abs(x) > .2)) for x, v in VSH], True, 5), .02, True)
                k = np.clip(p[:, 1], -.3, 1.1)
                q = np.stack([SX[j] + (960 - SX[j]) * .55 * k * g + p[:, 0] * lerp(170, 330, g) * (.55 + .45 * k), 806 + (p[:, 1] + .02) * 800 * g], 1)
                q[:, 1] = np.maximum(q[:, 1], 806)
                fill(c, q, (9, 12, 26), .42 * ss(g, 0, .3), 4, 30 + j, .3, 14)

        def sh():
            if VERT: return
            for j in range(4):                               # shadows slide over the cloth toward him
                g = ss(u, .9 + .2 * j, 3.0)
                x0 = SX[j]; x1 = lerp(x0 + 60, 1500 + 90 * j, g)
                fill(c, A([(x0 - 130, 800), (x0 + 130, 800), (x1 + 120, 880), (x1 + 260, 868), (x1 + 180, 902), (x1 + 300, 922), (x1, 930), (x0 - 60, 930)]), (14, 18, 38), .5 * ss(g, 0, .3), 4, 30 + j, .3)
        terrace(c, u, V(960, 960 + 20 * u), V(735, 540), 1.03 + .02 * u, K, op, sh=sh, over=over if VERT else None, sing=1 - ss(u, 0, .6))
    else:
        v = u - 3; g = ss(v, -.5, 2.7)
        z = 1.0 + .10 * ss(v, 0, 3)
        fl = math.cos(v * 2 * math.pi)
        with cam(c, 0, 0, z, .4): drawbg(c, 'din_bg', dining_bg, m=260)
        with cam(c, 0, 0, z, 1, cy=480):
            with at(c, 960, 452, .80):
                elias_front(c, look=lerp(-.3, .25, ss(v, .4, 2)), breath=math.sin(v * 2.6), blink=1 if 1.2 < v < 1.36 else 0)
            drawbg(c, 'din_tb', long_table, m=400)
            for x, s in ((960, 1),):
                shape(c, [(x + 90, 640), (x + 112, 640), (x + 109, 672), (x + 93, 672)], (120, 128, 150), 4, INK, 14, closed_smooth=False)
            vshadow(c, -.55, lerp(.25, 1.0, ss(v, -.6, 2.6)), fl, .46, 41, .5)
            vshadow(c, .58, lerp(.20, .97, ss(v, -.3, 2.8)), math.cos((v - .06) * 2 * math.pi), .46, 42, .5)
            vshadow(c, .0, lerp(.30, 1.92, ss(v, -.5, 2.5)), fl, lerp(V(.66, .8), V(.70, 1.15), ss(v, .6, 2.4)), 43, .74)
            d = ss(v, 1.4, 2.8)                              # his two dots stay
            if d > 0:
                with at(c, 960, 452, .80):
                    ey = -88 - lerp(-.3, .25, ss(v, .4, 2)) * 22
                    if not 1.2 < v < 1.36:
                        eye(c, -36, ey, 8.2, 0, mix(INK, PAPER, d)); eye(c, 36, ey, 8.2, 0, mix(INK, PAPER, d))
        # the birds themselves frame us, black against the cloth
        with cam(c, 0, 0, z, 1.8):
            for s, x in ((1, V(500, 90)), (-1, V(1420, 1830))):
                with at(c, x, V(1420, 1130), V(1.45, 1.9), sx=V(1.45, 1.9) * s):
                    wing(c, 40, -230, 1, .72, fl, (17, 20, 32), 900 + s * 100, .7)
                    wing(c, -60, -230, -1, .72, fl, (17, 20, 32), 1200 + s * 100, .7)
                    p = morph(1, 1, math.sin(v * 3)); fill(c, p, (20, 23, 35), 1, 2, 950 + s); outline(c, p, 5, INK, 1, 5, 952 + s)
                    rimink(c, [(-10, -262), (24, -236), (50, -252), (56, -290), (50, -326), (74, -352), (110, -346)], 4, .55, seed=960 + s)
                    vulture_marks(c, 1)


# ======================================================== 8. faint angels ===
ANG = V(((690, 40, .66), (826, -70, .78), (985, -20, .9), (1140, -95, .74), (1262, 20, .62)), ((1130, 262, .62), (1290, 172, .74), (1462, 214, .84), (1642, 158, .70), (1770, 268, .58)))
AX, AY = V((985, 0), (1450, 215))
FY = V(60, 250)


def s8_sky(c):
    painted_sky(c, [(0, NIGHT0), (.4, NIGHT1), (.72, NIGHT2), (.92, NIGHT3), (1, NIGHT3)], -260, W + 260, *V((-640, 1640), (-260, H + 260)), 36, 280, 6)
    r = np.random.default_rng(12)
    for i in range(V(130, 60)):
        fill(c, blob(r.uniform(-100, W + 100), r.uniform(V(-600, -60), 700), r.uniform(1, 2.8), seed=i), PAPER, r.uniform(.2, .6), .2, tex=0, step=2)


def s8_ground(c):
    fill(c, cr([(-300, 960), (200, 930), (700, 948), (1300, 912), (1800, 940), (2300, 920), (2300, BOT), (-300, BOT)], True), (25, 32, 54), 1, 2, 3)
    ink(c, [(-300, 962), (200, 932), (700, 950), (1300, 914), (1800, 942), (2300, 922)], 8, INK, 1, .01, .01, smooth=True)
    r = np.random.default_rng(3)
    for i in range(70):
        x = r.uniform(-200, W + 200); y = 950 + r.uniform(0, V(420, 150)); s = .6 + (y - 950) / V(260, 120)
        for q in (-1, 0, 1):
            ink(c, [(x + q * 5, y), (x + q * 9, y - 16 * s), (x + q * 18, y - 30 * s)], 5 * s, mix(NIGHT2, INK, r.uniform(0, .7)), 1, .02, .7, smooth=True)


def angels(c, u, a, k=1.):
    glow(c, AX, AY + 5, 520, .30 * a, seed=20, sq=.5)
    for i, (x, y, s) in enumerate(ANG):
        aa = a * (.72 + .18 * math.sin(u * 1.6 + i * 2))
        with at(c, x, y + 9 * math.sin(u * 1.5 + i * 1.7) + 50 * s, s * k):
            with group(c, aa):
                angel(c, u + i * .37, 1, 600 + i * 40, .5 + .5 * math.sin(u * 4 + i * 1.3))
    # the song: rings that thin out long before they arrive
    for i in range(5):
        p = ((u * .28 + i / 5) % 1); r = 130 + 520 * p
        ink(c, [(AX + 1.25 * r * math.cos(q), AY + r * .9 * math.sin(q)) for q in np.linspace(V(1.25, 1.75), V(2.1, 2.75), 12)], 4.5 * (1 - p) + 1, GOLD, .50 * a * (1 - p) ** 1.7 * ss(p, 0, .1), .3, .3, seed=30 + i)


def feathers(c, u, n, y1, y2, x0=V(800, 900), x1=V(1420, 1800), sc=.5, sp=70, sd=5):
    r = np.random.default_rng(sd)
    for i in range(n):
        ph = r.uniform(0, 1); x = r.uniform(x0, x1); s = sc * r.uniform(.7, 1.2); v = sp * r.uniform(.8, 1.3); w = r.uniform(0, 6.28)
        y = FY + ((u * v / (y2 - FY + 50) + ph) % 1) * (y2 - FY)
        g = ss(y, y1, y2 - 30)
        if g > .97: continue
        feather(c, x - (y - FY) * V(.28, .55) + 46 * math.sin(u * 1.6 + w), y + 8 * math.cos(u * 3.2 + w), s, 60 * math.cos(u * 1.6 + w) + 70, .9 * (1 - g * .6), mix(GOLD, (150, 150, 158), ss(g, .3, 1)) if g > .3 else GOLD, g, i + 1)


def shot8(c, u):
    if u < 3 - 1e-6:
        z = 1 + .04 * u / 3; y = -14 * u
        with cam(c, 0, y, z, .2):
            drawbg(c, 's8_sky', s8_sky, m=260)
        with cam(c, 0, y, z, .45):
            angels(c, u, .86); feathers(c, u + 3, 13, 480, 800)
        with cam(c, 0, y, z, 1):
            drawbg(c, 's8_gr', s8_ground, m=260)
            with at(c, V(900, 470), 985, V(.52, .46)): elias_back(c, math.sin(u * 2), .5)
    else:
        v = u - 3; z = 1 + .04 * v / 3
        with cam(c, 0, -20, z, .2): drawbg(c, 's8_sky', s8_sky, m=260)
        with cam(c, V(560, 60), V(-260, -30), z, .4):
            angels(c, u, .62 * (1 - ss(v, 1.2, 2.9)), .72)
            with group(c, 1 - ss(v, 1.7, 2.8)): feathers(c, u + 9, 7, 380, 640, sc=.42, sd=8)
        with cam(c, 0, 0, z, 1):
            up = ss(v, 0, 1.0)
            with at(c, 560, 740, 1.3):
                elias_bust_side(c, headrot=lerp(-31, -7, ss(v, .7, 2.6)), breath=math.sin(v * 2), blink=1 if 2.4 < v < 2.56 else 0, sway=5 * math.sin(v * 1.5), arm=(lerp(240, 318, up), lerp(330, 118 + 5 * math.sin(v * 1.8), up)))
            k = clamp(v / 2.45); y = lerp(90, 800, k ** .9); g = ss(k, .50, 1.)
            if k < 1:
                x = 1010 + 95 * math.sin(v * 2.3 + 2.4) * (1 - .6 * k)
                feather(c, x, y, 1.5, 75 * math.cos(v * 2.3 + 2.4) + 20, 1 - .3 * g, mix(GOLD, (170, 168, 168), g), g, 9)
                if g > .1:
                    for i in range(9):
                        q = (v * 1.1 + i / 9) % 1
                        dust(c, x + 20 * math.sin(i * 2.1), y - 40 + 9 * i, q, 50 + i, 1, mix(GOLD, GREY, .6), 40)


# ============================================ 9. carrying the house ========
def s9_far(c):
    r = np.random.default_rng(31)
    fill(c, cr([(-300, 850), (100, 760), (520, 800), (900, 730), (1300, 790), (1700, 735), (2300, 800), (2700, 760), (3200, BOT), (-300, BOT)], True), (15, 21, 42), 1, 2, 3)


def shot9(c, u):
    beat = heartbeat(u, 1.); X = u * 255
    c.clear(rgba((8, 11, 24)))
    with cam(c, 0, 0, 1 + .02 * u / 7, .2):
        drawbg(c, 's9_sky', lambda c: painted_sky(c, [(0, (8, 11, 24)), (.5, (13, 19, 40)), (1, (22, 31, 60))], -260, W + 260, *ext(260), 46, 240, 5), m=260)
    # ------------- the eye
    o = ss(u, 1.45, 2.9)
    if 4.98 < u < 5.3: o *= abs(math.cos((u - 4.98) / .32 * math.pi)) ** .8
    a = ss(u, 1.2, 2.2)
    ex, ey = V(985, 1290) - .02 * X, V(56, 372)
    if a > 0:
        w, h = 560, 232 * o
        up = cr([(-w, 34), (-w * .55, 20 - h * .82), (0, 10 - h * 1.12), (w * .55, 26 - h * .80), (w * 1.04, 66)], n=14)
        dn = cr([(w * 1.04, 66), (w * .5, 52 + h * .62), (0, 44 + h * .86), (-w * .52, 40 + h * .60), (-w, 34)], n=14)
        with at(c, ex, ey, V(.80, 1)), group(c, a):
            for i in range(26):                              # dark built from hatching around it
                q = i / 26 * 6.283
                p0 = (w * 1.12 * math.cos(q), 40 + (h + 60) * 1.15 * math.sin(q)); p1 = (w * 1.40 * math.cos(q + .10), 40 + (h + 60) * 1.75 * math.sin(q + .10))
                dry(c, [p0, lp(p0, p1, .5), p1], 40, NIGHT3, .42, 5, 100 + i)
            if h > 6:
                s = np.vstack([up, dn])
                fill(c, s, (134, 142, 162), 1, 2, 4, 1.5)
                with clip(c, s):
                    lx = lerp(40, V(-10, -170), ss(u, 2.4, 3.4)) + 26 * math.sin(u * 1.1); ly = lerp(78, V(135, 78), ss(u, 2.4, 3.4))
                    ir = blob(lx, ly, 178, 178, .02, 6, 14)
                    fill(c, ir, NIGHT2, 1, 1, 7); 
                    r = np.random.default_rng(3)
                    for i in range(54):
                        q = i / 54 * 6.283; r0, r1 = r.uniform(74, 100), r.uniform(130, 172)
                        ink(c, [(lx + r0 * math.cos(q), ly + r0 * math.sin(q)), (lx + r1 * math.cos(q), ly + r1 * math.sin(q))], 7, NIGHT4 if i % 3 else HAZE, .8, .1, .6, seed=200 + i)
                    outline(c, ir, 11, INK, 1, 4, 8)
                    fill(c, blob(lx, ly, 76, 76, .03, 9, 12), (5, 6, 14), 1, 1, 9, .3)
                    # his light, reflected
                    fill(c, blob(lx - 22, ly + 26, 9, 11, seed=10), GOLD, .95, .4, tex=0, step=3)
                    glow(c, lx - 22, ly + 26, 60, .5 * (1 + .3 * beat), seed=22)
                    fill(c, np.vstack([up + (0, -6), (up + (0, 60))[::-1]]), (10, 14, 32), .55, 3, 11, .3)
                    for i in range(7):
                        yy = 40 + i * 8
                        ink(c, [(-w * .98, 34 + i * 3), (-w * .80, 30 + i * 13), (-w * .60, 34 + i * 17)], 3, NIGHT2, .7, seed=300 + i)
            ink(c, up, 26, INK, 1, .2, .2); ink(c, dn, 12, INK, 1, .2, .3)
            for i, kk in enumerate((.72, 1.0)):
                ink(c, up * (1.0, 1) + (0, -34 - 30 * i - 14 * o), 8 - 2 * i, HAZE, .5 - .15 * i, .3, .3)
            for i in range(11):
                q = up[int((i + 1) / 12 * (len(up) - 1))]; dx = (q[0] / w)
                ink(c, [tuple(q), (q[0] + 26 * dx, q[1] - 26), (q[0] + 66 * dx, q[1] - 44 + 10 * abs(dx))], 11, INK, 1, .02, .85, smooth=True, seed=320 + i)
    # ------------- hills, posts, ground slide by
    c.save(); c.translate(-(X * .12) % 700 - 700, 0); drawbg(c, 's9_far', s9_far, m=700); c.restore()
    r = np.random.default_rng(6)
    for i in range(16):                                      # crooked fence posts left behind
        x = (i * 340 - X * .62) % 5440 - 400
        if -100 < x < W + 100:
            with at(c, x, 868, 1, [-8, 5, 14, -3][i % 4]): shape(c, [(-7, 6), (-6, -120), (6, -122), (7, 6)], (30, 36, 58), 5, INK, 400 + i, closed_smooth=False)
    fill(c, A([(-60, 858), (700, 850), (W + 60, 856), (W + 60, BOT), (-60, BOT)]), (24, 31, 53), 1, 1.5, 12, 1.4, 24)
    ink(c, [(-60, 858), (700, 850), (W + 60, 856)], 7, INK, 1, .01, .01)
    gx, gy = V(1030, 640), 968
    for i, (rx, ry, al) in enumerate(((560, 98, .16), (400, 70, .20), (250, 44, .24))):
        with eroded(c, .30, 'streak', 1.2, -X % 1024 + i * 90, 40 * i, 3):
            fill(c, blob(gx - 110, gy, rx * (1 + .03 * beat), ry, .04, 13 + i), GOLD, al * 1.5, 2, 14 + i, 0, 14)
    for i in range(V(84, 40)):
        y = 880 + (i * 53 % V(520, 200)); d = .7 + (y - 880) / 300; x = (i * 211.7 - X * d) % (W + 500) - 250; L = 60 + i * 37 % 160
        if i % 4: dry(c, [(x, y), (x + L / 2, y + 3), (x + L, y)], 13, mix(NIGHT0, NIGHT3, (i % 5) / 4), .5, 4, 420 + i)
        else:
            for q in (-1, 0, 1): ink(c, [(x + q * 5, y), (x + q * 8 - 4, y - 16), (x + q * 15 - 9, y - 30)], 5, NIGHT3, .9, .02, .7, smooth=True, seed=440 + i * 3 + q)
    # ------------- Elias
    ph = u + .27                                             # a step on every beat
    fill(c, blob(gx + 10, gy + 12, 120, 13, seed=50), INK, .6, 1, 51, 0)

    def pack():
        sw = 3.2 * math.sin(ph * 4 * math.pi + .8)
        wood = (112, 106, 100)
        with at(c, -146, 16, .74, -5 + sw):
            for xx in (-84, 88): ink(c, [(xx, 12), (xx + 2, -140)], 10, wood, 1, .02, .02)
            house(c, 1, beat, smoke=1, t=u, sd=540)
            ink(c, [(-116, 10), (0, 12), (124, 8)], 17, wood, 1, .02, .02); ink(c, [(-116, 19), (0, 21), (124, 17)], 4, INK, 1, .02, .02)
            for y0 in (-36, -128): ink(c, [(-102, y0), (0, y0 + 7), (112, y0 - 4), (190, y0 - 34)], 8, wood, 1, .02, .02, smooth=True)
    with at(c, gx, gy, 1.22):
        elias_walk(c, ph, .75, 8, 1 if 3.9 < u < 4.05 else 0, 4 * math.sin(ph * 4 * math.pi), house=pack)
    glow(c, gx - 190, gy - 330, 620, .42 * (1 + .08 * beat), seed=24)


# =============================================== 10. flower and candle =====
def s10_bg(c):
    painted_sky(c, [(0, (9, 12, 26)), (.6, (17, 25, 50)), (1, (28, 39, 72))], -260, W + 260, *ext(260), 56, 240, 5)
    fill(c, cr([(-300, 800), (300, 770), (1000, 790), (1700, 764), (2300, 790), (2300, BOT), (-300, BOT)], True), (24, 31, 52), 1, 2, 3)
    ink(c, [(-300, 802), (300, 772), (1000, 792), (1700, 766), (2300, 792)], 7, INK, 1, .01, .01, smooth=True)
    r = np.random.default_rng(2)
    for i in range(60):
        x, y = r.uniform(-250, W + 100), r.uniform(820, V(1560, 1180)); L = r.uniform(80, 340)
        dry(c, [(x, y), (x + L / 2, y + 4), (x + L, y)], r.uniform(12, 34), mix(NIGHT0, NIGHT3, r.uniform()), .4, 6, 300 + i)
    for i in range(V(60, 26)):
        x, y = r.uniform(-200, W + 200), r.uniform(800, V(1500, 1080))
        if 700 < x < 1420 and 850 < y < V(1040, 9999): continue
        for q in (-1, 0, 1): ink(c, [(x + q * 5, y), (x + q * 9, y - 18), (x + q * 18, y - 34)], 5.5, NIGHT3, .9, .02, .7, smooth=True)
    # flat stone
    fill(c, cr([(880, 940), (1000, 908), (1240, 900), (1420, 922), (1450, 965), (1300, 1000), (1010, 1004), (880, 980)], True), CHAR2, 1, 2, 9)
    outline(c, cr([(880, 940), (1000, 908), (1240, 900), (1420, 922), (1450, 965), (1300, 1000), (1010, 1004), (880, 980)], True), 6, INK, 1, 5, 10)


def controller(c, sd=1000):
    """miniature pad, snapped in two. ~330 wide, origin at centre"""
    reseed(sd)
    body, dark = (150, 155, 168), (52, 57, 72)
    crack = [(6, -74), (-10, -46), (14, -22), (-12, 4), (10, 26), (-2, 44)]
    ink(c, [(20, -70), (60, -118), (130, -112), (170, -140), (250, -118), (262, -96)], 6, INK, 1, .02, .05, smooth=True)   # cut cable
    ink(c, [(262, -96), (270, -84)], 3, PAPER2, 1); ink(c, [(262, -96), (278, -94)], 3, PAPER2, 1)
    with at(c, -16, 4, 1, -7):
        L = np.vstack([A(crack), cr([(-40, 46), (-78, 50), (-104, 92), (-146, 100), (-168, 62), (-158, -10), (-130, -62), (-70, -76)], n=6)])
        fill(c, L, body, 1, 1, sd + 1); outline(c, L, 6, INK, 1, 5, sd + 2)
        fill(c, A([(-118, -36), (-98, -36), (-98, -16), (-78, -16), (-78, 4), (-98, 4), (-98, 24), (-118, 24), (-118, 4), (-138, 4), (-138, -16), (-118, -16)]), dark, 1, .6, sd + 3, 1, 5)
        fill(c, blob(-52, 22, 22, 19, seed=3), dark, 1, .5, sd + 4); outline(c, blob(-52, 22, 22, 19, seed=3), 4, INK, 1, 2, sd + 5)
        ink(c, [(-120, -58), (-86, -48), (-100, -40)], 3, INK, .8)
    with at(c, 20, 0, 1, 9):
        R = np.vstack([A(crack)[::-1], cr([(70, -76), (130, -62), (158, -10), (168, 62), (146, 100), (104, 92), (78, 50), (40, 46)], n=6)])
        fill(c, R, mix(body, CHAR2, .15), 1, 1, sd + 6); outline(c, R, 6, INK, 1, 5, sd + 7)
        for x, y, on in ((108, -40, 1), (134, -14, 1), (82, -14, 0), (108, 12, 1)):
            b = blob(x, y, 11.5, 11, seed=int(x)); fill(c, b, dark if on else (24, 27, 38), 1, .4, sd + 8, 1, 4); outline(c, b, 3, INK, 1, 2, sd + 9)
        h = blob(50, 24, 22, 19, seed=4); fill(c, h, (20, 22, 32), 1, .5, sd + 10); outline(c, h, 4, INK, 1, 2, sd + 11)
    for i in range(3):                                       # wires across the break
        ink(c, [(-18, -20 + i * 18), (0, -34 + i * 20), (10, -8 + i * 12), (22, -18 + i * 18)], 3, PAPER2 if i % 2 else INK, .95, .02, .02, smooth=True)
    ink(c, [(196, 74), (204, 66), (198, 58), (208, 52), (202, 44)], 3.4, INK, 1, smooth=True)          # the stick that came off
    s = blob(200, 88, 23, 15, seed=5); fill(c, s, dark, 1, .5, sd + 13); outline(c, s, 4, INK, 1, 2, sd + 14)


def flower(c, x, y, r, s=1., sd=1100):
    reseed(sd)
    with at(c, x, y, s, r):
        ink(c, [(0, 0), (6, 44), (0, 96)], 6, NIGHT4, 1, .02, .1, smooth=True)
        shape(c, [(3, 50), (22, 34), (40, 36), (26, 54)], NIGHT4, 3, INK, sd)
        for i in range(6):
            q = i * 1.047 + .2
            p = rot([(0, -4), (-11, -18), (-9, -34), (0, -39), (9, -34), (11, -18)], math.degrees(q))
            shape(c, p * (1, .82), PAPER, 3.2, INK, sd + i + 1, 2, n=5)
        fill(c, blob(0, 0, 8, 7, seed=2), CHAR3, 1, .3, sd + 9); outline(c, blob(0, 0, 8, 7, seed=2), 2.6, INK, 1, 2, sd + 10)


def flame(c, x, y, u, a=1., s=1.):
    if a <= .01: return
    fl = math.sin(u * 11) * .5 + math.sin(u * 17 + 1) * .3
    glow(c, x, y - 12, 330 * s, .85 * a * (1 + .05 * fl), seed=25)
    p = cr([(0, 8), (-12, -6), (-9, -26), (2 + 4 * fl, -54 - 5 * fl), (10, -26), (12, -6)], True, 6) * s + (x, y)
    fill(c, p, GOLD, a, .6, 26, .4, 4)
    fill(c, cr([(0, 4), (-6, -6), (-4, -18), (1 + 2 * fl, -32), (5, -18), (6, -6)], True, 6) * s + (x, y), GOLD_HI, a, .4, 27, 0, 3)


def kneel(c, target, headrot, breath, blink, gold, held=None, sd=1200):
    """origin as the bust; ground at y ~ 545"""
    reseed(sd)
    far = limb([(-40, 420), (140, 470), (150, 528)], [120, 110, 90]); fill(c, far, (18, 20, 27), 1, 1, sd + 1); outline(c, far, 6, INK, 1, 3, sd + 2)
    c.save(); c.clipRect(skia.Rect(-420, -420, 520, 452), True)
    elias_bust_side(c, headrot, breath, blink, 4 * breath, gold, sd=sd + 5)
    c.restore()
    reseed(sd + 9)
    # shin and shoe folded under, thigh forward
    shape(c, [(-330, 500), (-262, 486), (-214, 506), (-200, 548), (-326, 552), (-352, 530)], GREY, 5, INK, sd + 10)
    shin = limb([(170, 512), (0, 520), (-230, 516)], [66, 70, 58]); fill(c, shin, CHAR0, 1, 1, sd + 11); outline(c, shin, 6, INK, 1, 3, sd + 12)
    th = limb([(-130, 452), (20, 446), (176, 490)], [132, 128, 100]); fill(c, th, CHAR0, 1, 1, sd + 13); outline(c, th, 7, INK, 1, 3, sd + 14)
    ink(c, [(-262, 440), (-100, 462), (60, 440), (184, 430)], 26, HOOD, 1, .05, .05, smooth=True)
    ink(c, [(-268, 452), (-100, 476), (60, 454), (188, 440)], 7, INK, 1, .05, .05, smooth=True)
    rimink(c, [(-60, 396), (60, 396), (170, 440)], 4, .35)
    sh = (-60, 210); arm = target
    el = ik(sh, arm, 236, 262, 1)
    if held: held()
    d = np.array([arm[0] - el[0], arm[1] - el[1]]); d = d / (np.hypot(*d) + 1e-6); ang = math.degrees(math.atan2(d[1], d[0]))
    with at(c, arm[0], arm[1], 1, ang):
        shape(c, [(-46, -18), (0, -20), (30, -14), (44, -2), (34, 12), (4, 20), (-46, 18)], SKIN, 4.5, INK, sd + 20)
        ink(c, [(20, -12), (40, -4)], 3, INK, .7); ink(c, [(22, 2), (42, 4)], 3, INK, .7)
    sl = limb([sh, el, (arm[0] - d[0] * 40, arm[1] - d[1] * 40)], [122, 98, 62])
    fill(c, sl, HOOD, 1, 1.5, sd + 21); outline(c, sl, 7, INK, 1, 3, sd + 22)
    if gold: ink(c, [(sh[0] - 50, sh[1] + 30), lp(sh, el, .5), (el[0], el[1] + 40)], 9, GOLD, .0)
    rimink(c, [(sh[0] + 40, sh[1] - 34), lp((sh[0] + 48, sh[1] - 40), (el[0] + 34, el[1] - 38), .6), (el[0] + 34, el[1] - 34)], 4, .4)


def shot10(c, u):
    z = 1.26 + .12 * ss(u, 0, 6.6); beat = heartbeat(u, 1.); LIT = 3.5
    dim = ss(u, 4.9, 6.3); live = 1 - ss(u, 5.75, 6.95)
    KX, KY, KS = 640, 520, .80
    loc = lambda x, y: ((x - KX) / KS, (y - KY) / KS)
    cc = dict(cx=930, cy=880)
    CXX, CYY = 950, 866                                     # candle wick
    FX, FY = 1078, 884                                      # where the flower rests
    with cam(c, 12 * u / 7, 0, z, .45, **cc): drawbg(c, 's10_bg0', lambda c: painted_sky(c, [(0, (9, 12, 26)), (.6, (17, 25, 50)), (1, (28, 39, 72))], -260, W + 260, *ext(260), 56, 240, 5), m=260)
    with cam(c, -60, 34, z, 1, **cc):
        drawbg(c, 's10_bg', s10_bg, m=260, res=1.35)
        lit = ss(u, LIT, LIT + .35)
        for i in range(3):
            with eroded(c, .32, 'streak', 1.1, 60 * i, 30, 3):
                fill(c, blob(V(1180, 330), V(868, 905), 420 - 110 * i, 80 - 20 * i, .05, 30 + i), GOLD, .22 * (1 + .1 * beat), 2, 33 + i, 0, 14)
                if lit: fill(c, blob(1040, 950, 400 - 110 * i, 74 - 18 * i, .05, 36 + i), GOLD, .24 * lit, 2, 39 + i, 0, 14)
        with at(c, V(1215, 270), V(838, 892), V(.92, 1.05)): house(c, 1, beat, smoke=1, t=u, sd=550)
        with at(c, 1160, 925, .86): controller(c)
        # candle
        reseed(1300)
        shape(c, [(CXX - 15, 968), (CXX - 14, CYY + 16), (CXX - 4, CYY + 12), (CXX + 14, CYY + 15), (CXX + 16, 968)], PAPER2, 5, INK, 1301, closed_smooth=False)
        ink(c, [(CXX + 9, CYY + 18), (CXX + 11, CYY + 42), (CXX + 9, CYY + 52)], 6, PAPER, 1, .02, .3)
        ink(c, [(CXX, CYY + 14), (CXX + 1, CYY + 4), (CXX + 2, CYY - 3)], 4, INK, 1)
        # hand choreography
        rest = (KX + 150, KY + 270)
        k1 = ss(u, .35, 1.75)
        if u < 2.1:
            tg = lp(rest, (FX - 26, FY - 34), k1); tg = (tg[0], tg[1] - 60 * math.sin(k1 * math.pi))
        elif u < 2.8: tg = lp((FX - 26, FY - 34), rest, ss(u, 2.1, 2.8))
        elif u < 3.75:
            k = ss(u, 2.85, 3.45); e = (CXX - 62, CYY - 34); tg = lp(rest, e, k)
        else: tg = lp((CXX - 62, CYY - 34), (KX + 118, KY + 346), ss(u, 3.75, 4.6))
        held = None
        fr = lerp(38, 74, k1)
        if u < 1.9:
            ft = lambda: flower(c, tg[0] + 40, tg[1] - 6, lerp(20, 78, k1), 1.05)
        else:
            ft = lambda: flower(c, FX + 14, FY - lerp(40, 6, ss(u, 1.9, 2.1)), 78, 1.05)
        ft()
        ember = 2.85 <= u < 4.6
        with at(c, KX, KY, KS):
            kneel(c, loc(*tg), lerp(10, 17, ss(u, 0, 1.5)) - 4 * ss(u, 4.2, 5.2), math.sin(u * 2), 1 if (2.3 < u < 2.46 or 4.8 < u < 5.05) else 0, V(.30 * lit, .55 + .25 * lit))
        if ember:                                            # a splinter carrying a bit of the house's light
            tip = (tg[0] + 62, tg[1] + 26)
            ink(c, [(tg[0] + 14, tg[1] + 2), lp(tg, tip, .6), tip], 5.5, (120, 104, 84), 1, .02, .1)
            on = 1 - ss(u, 3.9, 4.2)
            if on > .05:
                fill(c, blob(tip[0], tip[1] - 5, 6, 9, seed=5), GOLD_HI, on, .5, tex=0, step=3); glow(c, tip[0], tip[1] - 5, 80, .8 * on, seed=26)
        flame(c, CXX + 2, CYY - 3, u, lit, .6 + .5 * ss(u, LIT, LIT + .5))
        glow(c, V(1240, 330), V(770, 800), 560, .38 * (1 + .08 * beat), seed=27)
        if dim > 0:
            c.drawRect(skia.Rect(-400, -900, W + 400, 2300), skia.Paint(Color=rgba((4, 5, 11), dim * .985)))
            flame(c, CXX + 2, CYY - 3, u, live * dim, 1.1 - .35 * ss(u, 5.4, 6.7))
            ink(c, [(CXX - 12, CYY + 17), (CXX - 4, CYY + 13), (CXX + 14, CYY + 16)], 4, GOLD, .8 * live * dim)
