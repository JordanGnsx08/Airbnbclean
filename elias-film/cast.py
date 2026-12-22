"""Characters and props: Elias, the heart-house, silhouettes, vultures, angels..."""
from brush import *

HOOD, HOOD_D, HOOD_L = (41, 44, 55), (27, 29, 38), (62, 67, 82)
SKIN = (226, 220, 208)
RIM = (150, 160, 186)


def rimink(c, pts, w=4, a=.55, col=RIM, **k):
    ink(c, pts, w, col, a, **{**dict(t0=.35, t1=.45, smooth=True), **k})


def eye(c, x, y, r, blink=0., col=INK):
    if blink > .6:
        ink(c, [(x - r * 1.1, y), (x, y + r * .35), (x + r * 1.1, y)], r * .55, col, 1, .1, .1, .3)
    else:
        fill(c, blob(x, y, r, r * 1.22 * (1 - blink * .8), k=.05), col, 1, .2, tex=0, step=2)


# ------------------------------------------------------------------ Elias --
def head_side(c, blink=0., gold=0., line=INK, sd=300):
    """3/4 profile looking right. origin = base of neck, ~280 units tall"""
    reseed(sd)
    # inside of hood
    shape(c, [(20, 10), (-60, -40), (-70, -170), (10, -240), (85, -215), (92, -120), (70, -20)], HOOD_D, 0, seed=sd)
    # face
    f = shape(c, [(22, -28), (10, -120), (30, -196), (84, -206), (108, -170), (113, -138), (126, -116), (112, -98),
                  (110, -66), (92, -30), (58, -14)], SKIN, 4.5, line, sd + 2, 3)
    with clip(c, f):
        fill(c, cr([(0, -10), (6, -120), (24, -200), (52, -200), (38, -120), (52, -30), (70, 0)], True), (160, 160, 168), .75, 2, sd + 3)
        if gold:
            fill(c, cr([(-10, 0), (10, -80), (30, -60), (60, -34), (100, -40), (90, 0)], True), GOLD, .5 * gold, 2, sd + 4)
    eye(c, 66, -120, 7.6, blink); eye(c, 101, -121, 6.6, blink)
    # hair
    for i, (a, b, m) in enumerate([((40, -214), (46, -150), (30, -180)), ((56, -216), (74, -158), (70, -190)), ((72, -216), (97, -160), (96, -192)), ((84, -212), (112, -172), (110, -196))]):
        ink(c, cr([a, m, b]), 21 - i * 2, CHAR0, 1, .02, .75, .6)
    # hood
    h = cr([(74, 8), (40, -20), (22, -80), (26, -160), (62, -214), (98, -226), (78, -262), (6, -284), (-78, -258), (-132, -186),
            (-142, -96), (-122, -20), (-60, 34), (20, 34)], True, 10)
    fill(c, h, HOOD, 1, 1.5, sd + 6)
    with clip(c, h):
        fill(c, cr([(-150, -200), (-90, -190), (-84, -90), (-60, 0), (0, 40), (-140, 60)], True), HOOD_D, .7, 3, sd + 7)
        if gold:
            dry(c, [(-128, -10), (-60, 26), (30, 30)], 34, GOLD, .5 * gold, 6, sd + 8, smooth=True)
    outline(c, h, 7, line, 1, 4, sd + 9)
    ink(c, [(-40, -262), (-78, -190), (-66, -110)], 4.5, line, .8, smooth=True)
    ink(c, [(-100, -30), (-58, -34), (-20, -4)], 5, line, .8, smooth=True)
    rimink(c, [(-100, -236), (-30, -272), (40, -272), (84, -240)], 5, .5)


def strings(c, x, y, sway=0., L=130, dx=34, w=5):
    for i, k in enumerate((0, 1)):
        x0 = x + k * dx
        p = [(x0, y), (x0 + 4 + sway * .4, y + L * .5), (x0 + sway + 3 * k, y + L * (1 - .14 * k))]
        ink(c, cr(p), w, PAPER2, 1, .02, .02, .6, .15)
        ink(c, [p[-1], (p[-1][0] + 1, p[-1][1] + 7), (p[-1][0] + 1, p[-1][1] + 15)], w * 1.6, PAPER2, 1, .05, .05, .2)


def elias_bust_side(c, headrot=0., breath=0., blink=0., sway=0., gold=0., arm=None, sd=320):
    """large bust, facing right; body bleeds off the bottom"""
    reseed(sd)
    b = breath
    body = cr([(-70, 0), (-150, 50 - b * 3), (-226, 150 - b * 4), (-262, 330), (-270, 700), (190, 700), (176, 330), (150 + b * 3, 190), (112 + b * 2, 90), (66, 14)], True, 12)
    fill(c, body, HOOD, 1, 2, sd + 1)
    with clip(c, body):
        fill(c, cr([(-290, 120), (-150, 90), (-172, 320), (-150, 720), (-300, 720)], True), HOOD_D, .8, 4, sd + 2)
        dry(c, [(60, 120), (110, 260), (120, 460)], 60, HOOD_L, .5, 7, sd + 3, smooth=True)
        if gold: glow(c, -230, 260, 300, gold * .8, seed=3)
    outline(c, body, 8, INK, 1, 5, sd + 4)
    ink(c, [(-96, 150), (-60, 270), (-70, 430), (-52, 700)], 7, smooth=True)
    ink(c, [(-60, 270), (-20, 300), (0, 350)], 5, a=.8, smooth=True)
    ink(c, [(40, 330), (90, 350), (150, 330)], 4.5, a=.7, smooth=True)
    rimink(c, [(-80, 8), (-146, 58), (-212, 150)], 5, .5)
    strings(c, 52, 24, sway)
    with at(c, 0, 14, 1, headrot):
        head_side(c, blink, gold)
    if arm:
        # hand reaching out: arm = target
        sh = (-70, 210); el = ik(sh, arm, 210, 230, 1)
        sl = limb([sh, el, (arm[0] - 34, arm[1] + 6)], [116, 92, 66])
        palm = [(arm[0] - 44, arm[1] - 14), (arm[0] + 10, arm[1] - 4), (arm[0] + 58, arm[1] - 16), (arm[0] + 74, arm[1] - 8), (arm[0] + 40, arm[1] + 18), (arm[0] - 10, arm[1] + 28), (arm[0] - 46, arm[1] + 20)]
        shape(c, palm, SKIN, 4.5, INK, sd + 60)
        ink(c, [(arm[0] + 4, arm[1] - 2), (arm[0] + 20, arm[1] - 22), (arm[0] + 34, arm[1] - 28)], 13, SKIN, 1, .02, .3)
        fill(c, sl, HOOD, 1, 1.5, sd + 61); outline(c, sl, 7, INK, 1, 3, sd + 62)
        rimink(c, [(sh[0] + 40, sh[1] - 40), (el[0] + 20, el[1] - 44), (arm[0] - 60, arm[1] - 34)], 4, .45)


def bust_front_paths(look=0., breath=0.):
    b = breath * 5
    body = cr([(-104, 30), (-190, 74 - b), (-300, 130 - b), (-352, 260), (-372, 620), (372, 620), (352, 260), (300, 130 - b), (190, 74 - b), (104, 30)], True, 12)
    hood = cr([(0, 78), (-92, 50), (-150, -30), (-168, -130), (-130, -236), (-52, -290), (0, -300), (52, -290), (130, -236), (168, -130), (150, -30), (92, 50)], True, 10)
    face = cr([(0, 14 - look * 12), (-58, -12 - look * 14), (-92, -80 - look * 16), (-88, -160 - look * 14), (-48, -212), (0, -222), (48, -212), (88, -160 - look * 14), (92, -80 - look * 16), (58, -12 - look * 14)], True, 10)
    return body, hood, face


def elias_front(c, look=0., breath=0., blink=0., sway=0., sd=360, eyes=INK, shade=.0):
    reseed(sd)
    body, hood, face = bust_front_paths(look, breath)
    fill(c, body, HOOD, 1, 2, sd)
    with clip(c, body):
        fill(c, cr([(-400, 200), (-250, 150), (-262, 640), (-400, 640)], True), HOOD_D, .8, 3, sd + 1)
        dry(c, [(180, 130), (250, 260), (262, 560)], 70, HOOD_L, .45, 7, sd + 2, smooth=True)
    outline(c, body, 8, INK, 1, 5, sd + 3)
    ink(c, [(-236, 270), (-218, 400), (-236, 620)], 7, smooth=True); ink(c, [(236, 270), (218, 400), (236, 620)], 7, smooth=True)
    fill(c, hood, HOOD, 1, 1.5, sd + 4)
    with clip(c, hood):
        fill(c, cr([(-180, -180), (-110, -240), (-120, -80), (-90, 60), (-180, 60)], True), HOOD_D, .8, 3, sd + 5)
    outline(c, hood, 8, INK, 1, 4, sd + 6)
    big = (face - (0, -100)) * 1.14 + (0, -100)
    fill(c, big, HOOD_D, 1, 1, sd + 7); outline(c, big, 5, INK, 1, 3, sd + 8)
    fill(c, face, SKIN, 1, 1, sd + 9)
    with clip(c, face):
        fill(c, cr([(-110, -240), (-50, -220), (-62, -100), (-20, 30), (-110, 40)], True), (158, 158, 168), .75, 2, sd + 10)
        for i, (a, m, b) in enumerate([((-70, -226), (-66, -190), (-40, -150)), ((-36, -232), (-22, -190), (-6, -142)), ((0, -232), (26, -190), (34, -150)), ((36, -232), (62, -194), (66, -154)), ((66, -220), (86, -190), (86, -146))]):
            ink(c, cr([a, m, b]), 30, CHAR0, 1, .02, .75, .6)
        if shade:
            fill(c, face, NIGHT0, shade, 0, sd + 11)
    outline(c, face, 4.5, INK, 1, 3, sd + 12)
    ey = -88 - look * 22
    eye(c, -36, ey, 8.4, blink, eyes); eye(c, 36, ey, 8.4, blink, eyes)
    rimink(c, [(60, -286), (134, -232), (164, -130), (150, -40)], 5, .5)
    rimink(c, [(200, 82), (300, 136), (344, 250)], 5, .5)
    strings(c, -26, 70, sway, 150, 52, 6)
    return body, hood, face


def elias_back(c, breath=0., rim=0., sd=400, wind=0.):
    """standing, seen from behind. feet at y=0, ~520 tall"""
    reseed(sd)
    b = breath * 2
    legs = [cr([(-62, -190), (-66, -90), (-60, -12), (-14, -12), (-10, -90), (-4, -185)], True), cr([(62, -190), (66, -90), (60, -12), (14, -12), (10, -90), (4, -185)], True)]
    for i, l in enumerate(legs):
        fill(c, l, CHAR0, 1, 1.2, sd + i); outline(c, l, 5, INK, 1, 3, sd + 3 + i)
        s = -1 if i == 0 else 1
        shape(c, [(s * 8, -16), (s * 66, -16), (s * 78, 2), (s * 8, 4)], (120, 124, 136), 4, INK, sd + 6 + i)
    body = cr([(-40, -400 - b), (-86, -376 - b), (-106, -300), (-108, -210), (-92, -164), (0, -156), (92, -164), (108, -210), (106, -300), (86, -376 - b), (40, -400 - b)], True, 10)
    fill(c, body, HOOD, 1, 1.4, sd + 10); outline(c, body, 6, INK, 1, 4, sd + 11)
    ink(c, [(-72, -320), (-66, -250), (-78, -190)], 5, smooth=True); ink(c, [(72, -320), (66, -250), (78, -190)], 5, smooth=True)
    ink(c, [(-90, -182), (0, -174), (90, -182)], 4, a=.8, smooth=True)
    hood = cr([(0, -378), (-52, -392), (-66, -440), (-52, -496), (0, -520), (52, -496), (66, -440), (52, -392)], True, 10)
    fill(c, hood, HOOD, 1, 1.2, sd + 12); outline(c, hood, 6, INK, 1, 3, sd + 13)
    ink(c, [(-34, -400), (0, -388), (34, -400)], 4, smooth=True); ink(c, [(4, -512), (10, -470), (2, -430)], 3.5, a=.7, smooth=True)
    if rim:
        for s in (-1, 1):
            rimink(c, [(s * 26, -516), (s * 60, -474), (s * 64, -420)], 4.5, rim)
            rimink(c, [(s * 70, -388), (s * 104, -310), (s * 108, -200)], 4.5, rim)
            rimink(c, [(s * 64, -150), (s * 66, -70), (s * 62, -14)], 4, rim)
    return body, hood, legs


def leg(c, hip, foot, w, col, sd, l=101, line=INK):
    kn = ik(hip, foot, l, l, -1)
    p = limb([hip, kn, foot], [w * 1.15, w, w * .82])
    fill(c, p, col, 1, 1, sd); outline(c, p, 5, line, 1, 3, sd + 1)


def shoe(c, foot, ang, col, sd):
    with at(c, foot[0], foot[1], 1, ang):
        shape(c, [(-20, -10), (16, -12), (46, 6), (48, 18), (-22, 18)], col, 4, INK, sd)


def elias_walk(c, ph, gold=0., lean=6, blink=0., sway=0., sd=440, house=None):
    """side walk cycle, ph in cycles. ground at y=0, ~520 tall. house: callback drawn on his back"""
    reseed(sd)

    def foot(p):
        p %= 1
        if p < .58:                                 # planted, slides back
            k = p / .58
            return (lerp(74, -78, k), -18.), lerp(-6, 0, min(1, k * 5)) if k < .75 else (k - .75) * 80
        k = (p - .58) / .42
        return (lerp(-78, 74, ss(k)), -18 - 44 * math.sin(k * math.pi)), lerp(20, -12, k)
    bob = -5 * math.cos(ph * 4 * math.pi)
    hip = (0, -212 + bob)
    f1, a1 = foot(ph); f2, a2 = foot(ph + .5)
    leg(c, (hip[0] + 6, hip[1]), f2, 58, (18, 20, 27), sd + 1); shoe(c, f2, a2, CHAR3, sd + 4)
    leg(c, (hip[0] - 4, hip[1]), f1, 62, CHAR0, sd + 7); shoe(c, f1, a1, GREY, sd + 10)
    with at(c, 0, hip[1], 1, lean):
        if house: house()
        body = cr([(-34, -176), (-74, -150), (-86, -70), (-74, 18), (-60, 32), (56, 32), (70, 16), (68, -60), (56, -140), (26, -178)], True, 10)
        fill(c, body, HOOD, 1, 1.4, sd + 12)
        with clip(c, body):
            fill(c, cr([(-100, -160), (-50, -140), (-44, 40), (-100, 40)], True), HOOD_D, .8 * (1 - gold), 2, sd + 13)
            if gold:
                dry(c, [(-70, -160), (-78, -60), (-62, 30)], 44, GOLD, .62 * gold, 7, sd + 14, smooth=True)
        outline(c, body, 6, INK, 1, 4, sd + 15)
        ink(c, [(-70, 14), (0, 22), (66, 12)], 4, a=.8, smooth=True)
        # strap of the house, held with both hands
        ink(c, [(-60, -168), (-6, -164), (34, -128), (30, -84)], 12, (112, 106, 100), 1, .02, .02, smooth=True)
        sh = (-14, -132); hand = (42, -92 + 2 * math.sin(ph * 4 * math.pi)); el = ik(sh, hand, 74, 70, 1)
        shape(c, [(hand[0] - 6, hand[1] - 16), (hand[0] + 16, hand[1] - 14), (hand[0] + 18, hand[1] + 10), (hand[0] - 4, hand[1] + 14)], SKIN, 3.5, INK, sd + 20)
        sl = limb([sh, el, (hand[0] - 6, hand[1] + 6)], [58, 50, 36])
        fill(c, sl, HOOD, 1, 1, sd + 21); outline(c, sl, 5, INK, 1, 3, sd + 22)
        strings(c, 30, -172, sway, 58, 14, 3.4)
        with at(c, 2, -172, .50, 6 - lean * .5):
            head_side(c, blink, gold)


# ------------------------------------------------------------- heart-house --
def house(c, lit=1., beat=0., wall=(118, 124, 142), sd=500, door=True, smoke=0., t=0., a=1.):
    """ground centre at (0,0); walls 200 wide, ~290 tall"""
    reseed(sd)
    w = mix(mix(wall, NIGHT1, .55), wall, lit)
    roof = mix(NIGHT0, CHAR1, .5 + .5 * lit)
    # chimney
    shape(c, [(48, -262), (82, -262), (82, -180), (48, -200)], mix(w, CHAR1, .5), 5, INK, sd + 1, closed_smooth=False)
    shape(c, [(42, -274), (88, -274), (88, -258), (42, -258)], roof, 4, INK, sd + 2, closed_smooth=False)
    walls = A([(-100, 0), (-98, -142), (0, -236), (98, -142), (100, 0)])
    fill(c, walls, w, 1, 1.2, sd + 3)
    with clip(c, walls):
        fill(c, A([(-104, 4), (-104, -150), (-40, -190), (-52, 4)]), mix(w, NIGHT1, .5), .7, 3, sd + 4)
        for i, y in enumerate((-26, -58, -92, -126, -160)):
            ink(c, [(-100 + 8 * i, y), (-10, y + 2), (60 + 6 * i, y - 1)], 2.4, mix(w, INK, .55), .7)
        if lit:
            glow(c, 34, -80, 120, lit * .8, seed=5)
    outline(c, walls, 6, INK, 1, 5, sd + 5)
    # roof: soft double slope
    r = cr([(0, -252)], True) if False else np.vstack([cr([(-132, -122), (-74, -188), (0, -262)], n=8), cr([(0, -262), (74, -188), (132, -122)], n=8), [(122, -108)], cr([(122, -108), (66, -168), (0, -226)], n=8), cr([(0, -226), (-66, -168), (-122, -108)], n=8)])
    fill(c, r, roof, 1, 1.2, sd + 6); outline(c, r, 6, INK, 1, 5, sd + 7)
    # gold
    k = lit * (1 + .10 * beat)
    core = mix(NIGHT0, mix(GOLD, GOLD_HI, .35 + .4 * beat), min(1, lit))
    win = A([(8, -108), (64, -108), (64, -50), (8, -50)])
    fill(c, win, core, 1, 1, sd + 8, .6)
    if lit > .05:
        fill(c, blob(36, -80, 20, 20, seed=sd), GOLD_HI, .55 * lit, 1, sd + 9, 0)
    outline(c, win, 5, INK, 1, 4, sd + 10)
    line(c, (36, -108), (36, -50), 4); line(c, (8, -80), (64, -80), 4)
    fill(c, blob(0, -168, 15, seed=sd + 1), core, 1, .6, sd + 11, .5); outline(c, blob(0, -168, 15, seed=sd + 1), 4, INK, 1, 2, sd + 12)
    if door:
        d = A([(-62, 0), (-62, -76), (-42, -92), (-22, -76), (-22, 0)])
        fill(c, d, mix(CHAR1, GOLD_LO, .25 * lit), 1, 1, sd + 13); outline(c, d, 5, INK, 1, 3, sd + 14)
        eye(c, -30, -40, 3, 0, PAPER2)
        if lit > .05:
            ink(c, [(-60, 1), (-40, 2), (-22, 1)], 5, GOLD, .9 * lit)
    if smoke:
        for i in range(2):
            pp = [(66 + 10 * math.sin(t * 1.1 + j * .9 + i) * j * .5 + j * 5, -284 - j * 26) for j in range(6)]
            ink(c, pp, 10 - 4 * i, HAZE, .38 * smoke, .2, .7, smooth=True, seed=sd + 40 + i)
    if lit > .02:
        glow(c, 36, -80, 250 * (1 + .06 * beat), .62 * k, seed=6)


def heartbeat(t, per=1.0):
    """lub-dub in [0,1]"""
    x = (t % per) / per
    return math.exp(-((x - .08) / .06) ** 2) + .6 * math.exp(-((x - .32) / .07) ** 2)


# ------------------------------------------------- smoky people / vultures --
# both outlines run clockwise from the lower-left table edge with comparable landmarks
MAN = [(-118, 40), (-126, -60), (-118, -140), (-84, -186), (-40, -204), (-30, -224), (-50, -256), (-54, -300), (-34, -340), (0, -352),
       (34, -340), (54, -300), (50, -256), (30, -224), (40, -204), (84, -186), (118, -140), (126, -60), (118, 40)]
VULT = [(-70, 40), (-104, -40), (-132, -140), (-122, -224), (-72, -272), (-14, -262), (22, -236), (52, -252), (58, -290), (50, -326),
        (74, -354), (110, -348), (128, -326), (164, -312), (172, -272), (146, -290), (112, -296), (92, -272), (96, -226), (62, -180), (74, -80), (58, 40)]
MAN = MAN[:12] + [(53, -285), (52, -270)] + MAN[12:13] + [(38, -238)] + MAN[13:]


def morph(k, flip=1, breathe=0.):
    a, b = A(MAN), A(VULT) * (flip, 1)
    if flip < 0:
        b = b[::-1]
    p = a * (1 - k) + b * k
    p[:, 1] -= breathe * 4 * (p[:, 1] < -100)
    return cr(p, True, 8)


def wing(c, x, y, side, open_, flap, col, sd, scale=1., line=INK):
    """feathered wing from the shoulder. open_ 0..1, flap -1..1"""
    if open_ < .03:
        return
    L = 330 * open_ * scale
    up = lerp(40, -190, .5 + .5 * flap) * open_ * scale
    el = (x + side * L * .42, y + up * .9 - 40 * open_)
    tip = (x + side * L * .92, y + up * 1.05)
    nf = 9
    for i in range(nf):                              # flight feathers, tip to body
        k = i / (nf - 1)
        root = lp(tip, el, k / .45) if k < .45 else lp(el, (x, y + 10 * scale), (k - .45) / .55)
        ln = lerp(190, 125, k) * (.35 + .65 * open_) * scale
        an = lerp(-18 - 22 * flap, 84, k ** .8)
        d = (side * math.cos(math.radians(an)), math.sin(math.radians(an)))
        n = (-d[1], d[0]); w = lerp(17, 34, k) * scale
        f = [(root[0] + d[0] * ln * u + n[0] * w * v, root[1] + d[1] * ln * u + n[1] * w * v) for u, v in
             ((-.08, -.7), (.5, -.8), (.9, -.5), (1.02, 0), (.9, .5), (.5, .8), (-.08, .7))]
        shape(c, f, mix(col, INK, .25 * (i % 2)), 4 if line is not None else 0, line, sd + i * 3, 3, n=5)
    lead = limb([(x - side * 14, y + 26 * scale), el, tip], [84 * scale, 56 * scale, 20 * scale], 8)
    fill(c, lead, col, 1, 1.5, sd + 40)
    if line is not None:
        outline(c, lead, 5, line, .9, 3, sd + 41)
        for i in range(5):
            q = lp((x, y), el, .15 + i * .18)
            ink(c, [(q[0] - 8, q[1] + 6), (q[0], q[1] + 20 * scale), (q[0] + 8, q[1] + 6)], 3.2, line, .7, smooth=True, seed=sd * 9 + i)


def vulture_marks(c, k, flip=1, eye_a=1.):
    """collar, beak and eye that appear as the morph completes"""
    if k < .5: return
    a = ss(k, .5, 1)
    with at(c, 0, 0, 1, sx=flip):
        ink(c, [(20, -236), (48, -214), (78, -212), (100, -232)], 24, PAPER2, .8 * a, .2, .2, smooth=True, rough=.5)
        for i in range(6):
            ink(c, [(24 + i * 14, -226 + 8 * math.sin(i * .6)), (18 + i * 16, -196 + 9 * math.sin(i * .6))], 9, PAPER2, .75 * a, .05, .8)
        ink(c, [(126, -326), (134, -306), (116, -297)], 4, INK, a, smooth=True)
        fill(c, cr([(130, -324), (164, -311), (171, -274), (146, -291), (124, -299)], True, 6), PAPER2, .85 * a, .6, 77, step=4)
        if k > .82: eye(c, 104, -326, 6, 0, PAPER); eye(c, 105, -326, 2.6, 0, INK)
        for i in range(5):
            ink(c, [(-100 + i * 34, -190 + (i % 2) * 30), (-92 + i * 34, -165 + (i % 2) * 30), (-78 + i * 34, -186 + (i % 2) * 30)], 4, INK, .55 * a, smooth=True)


def wisps(c, x, y, t, n=5, w=90, h=150, col=CHAR3, a=.5, sd=1):
    """smoke rising in dry ink"""
    r = np.random.default_rng(sd)
    for i in range(n):
        ph = r.uniform(0, 6.28); x0 = x + r.uniform(-.5, .5) * w; sp = r.uniform(.5, 1.)
        life = (t * sp * .45 + r.uniform()) % 1
        pp = [(x0 + (10 + 26 * j / 5) * math.sin(ph + t * 1.6 + j * .9), y - h * (life * .7 + j / 5 * .55)) for j in range(6)]
        ink(c, pp, r.uniform(8, 20) * (1 - life * .5), col, a * math.sin(life * math.pi), .4, .7, smooth=True, seed=sd * 40 + i)


def mouth(c, x, y, o, w=17, col=PAPER, a=1.):
    """singing mouth, o = openness"""
    if o < .12:
        ink(c, [(x - w, y), (x, y + 3), (x + w, y)], 4, col, a, .1, .1, .3)
    else:
        fill(c, blob(x, y, w * (1.05 - .35 * o), 3 + 19 * o, k=.05), col, a, .5, tex=.5, step=3)


# --------------------------------------------------------- angels, feathers --
def angel(c, t, a=1., sd=600, sing=0.):
    """tiny golden angel, ~150 units"""
    reseed(sd)
    fl = math.sin(t * 5 + sd)
    for s in (-1, 1):
        wp = cr([(s * 8, -70), (s * 50, -112 - 22 * fl), (s * 98, -104 - 34 * fl), (s * 88, -70 - 14 * fl), (s * 62, -54 - 6 * fl), (s * 36, -40), (s * 10, -40)], True, 6)
        fill(c, wp, GOLD_HI, .72 * a, .8, sd + s + 2, .5, 5); outline(c, wp, 3, GOLD_LO, .8 * a, 3, sd + s + 4)
        for i in (0, 1):
            ink(c, [(s * 20, -62 + i * 8), (s * (54 - i * 8), -74 + i * 8 - 12 * fl), (s * (82 - i * 14), -80 + i * 16 - 18 * fl)], 2.4, GOLD_LO, .7 * a, smooth=True)
    robe = cr([(0, -92), (-16, -78), (-24, -30), (-32 + 3 * fl, 22), (-8, 16), (8, 24), (30 + 3 * fl, 20), (24, -30), (16, -78)], True, 6)
    fill(c, robe, GOLD, a, .8, sd + 9, .7, 5); outline(c, robe, 3.2, GOLD_LO, a, 3, sd + 10)
    fill(c, blob(0, -108, 16, 18, seed=sd), GOLD_HI, a, .5, sd + 11, .4, 4); outline(c, blob(0, -108, 16, 18, seed=sd), 2.8, GOLD_LO, a, 2, sd + 12)
    eye(c, -5, -112, 1.8, 0, INK); eye(c, 6, -112, 1.8, 0, INK)
    fill(c, blob(0, -101, 3.2, 1 + 4.5 * sing, seed=sd + 1), INK, a, .1, tex=0, step=2)
    ink(c, [(20 * math.cos(q), -138 + 6 * math.sin(q)) for q in np.linspace(0, 6.4, 14)], 3, GOLD_HI, a, .05, .05, .4)


def feather(c, x, y, s, r, a=1., col=GOLD, gone=0., sd=1):
    """gone: tip-to-quill dissolve"""
    with at(c, x, y, s, r):
        def body():
            p = cr([(0, 50), (-13, 20), (-17, -20), (-6, -56), (4, -64), (13, -40), (16, 0), (9, 30)], True, 6)
            fill(c, p, col, a, .8, sd, .6, 5)
            outline(c, p, 2.6, GOLD_LO if col == GOLD else CHAR3, a * .9, 3, sd)
            ink(c, [(0, 74), (0, 20), (2, -46)], 3.2, GOLD_HI if col == GOLD else PAPER, a, .05, .5, .4, smooth=True)
            for i in range(3):
                ink(c, [(1, 18 - i * 20), (-12, 6 - i * 20)], 2, GOLD_LO if col == GOLD else CHAR3, a * .7)
        if gone > 0:
            with eroded(c, gone, 'blot', .22, sd * 50, sd * 90, 5):
                body()
        else:
            body()


def leaf(c, x, y, s, r, flip, sd=700):
    """curled dry leaf; flip in [-1,1] is the tumble"""
    reseed(sd)
    with at(c, x, y, s, r):
        k = flip if abs(flip) > .14 else math.copysign(.14, flip or 1)
        p = cr(A([(0, 66), (-26, 46), (-46, 14), (-30, -8), (-38, -36), (-14, -40), (0, -76), (16, -42), (40, -34), (30, -6), (44, 16), (24, 46)]) * (k, 1), True, 6)
        fill(c, p, PAPER2 if flip > 0 else GREY, 1, 1, sd, 1, 5)
        with clip(c, p):
            dry(c, [(-30 * k, 50), (-20 * k, 0), (-20 * k, -50)], 30 * abs(k) + 3, CHAR3, .5, 5, sd + 1)
        outline(c, p, 5, INK, 1, 4, sd + 2)
        ink(c, [(4, 104), (0, 60), (0, -56)], 4.5, INK, 1, .05, .5, .5, smooth=True)
        for i, y0 in enumerate((34, 8, -18)):
            for sg in (-1, 1):
                ink(c, [(0, y0), (sg * 26 * k, y0 - 18)], 2.8, INK, .85)
