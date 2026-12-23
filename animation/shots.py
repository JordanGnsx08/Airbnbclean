"""The twelve shots. Each takes (D, t, n): t = local frame (may run past 0..n during transitions)."""
from cast import *

BG = (-60, -30, W + 60, H + 30)


def bg(D, col, y0=BG[1], y1=BG[3], angle=-52, key='bg', **kw):
    D.key(key)
    kw.setdefault('sp', 20)
    kw.setdefault('w', 27)
    D.fill(rect(BG[0], y0, BG[2], y1), col, angle=angle, **kw)


# 1 ------------------------------------------------------------------ the sink-heart
def s1(D, t, n):
    D.reveal = ss(t, -3, 13)
    bg(D, mix(BLUE, PORC, .38))
    D.c.save()
    cam(D, lerp(.95, 1.05, ss(t, 0, n)), 540, 960)
    br = math.sin(t * .33) * 5
    D.key('torso')
    body = spline([(410, 380), (250, 440), (120, 560), (70, 800), (50, 1300), (40, 2150), (1040, 2150), (1030, 1300), (1010, 800), (960, 560), (830, 440), (670, 380)], True, 10)
    stripes(D, body, 420, 2150, 4, -40, 1120, sp=18, w=24)
    D.line(body, INK, 11, closed=True)
    D.key('chin')
    head = ell(540, 60, 430, 345 + br * .4)
    D.shape(head, PORC, INK, 11, sp=18, w=22, knock=0, under=PORC, pencil=.04, shade=(80, .10))
    D.line(spline([(462, 246), (540, 282), (618, 246)]), INK, 12)
    D.key('straps')
    for s in (-1, 1):
        D.limb(spline([(540 + s * 270, 400), (540 + s * 345, 800), (540 + s * 372, 1400), (540 + s * 372, 2100)]), 78, MUSTD, sp=12, w=14, lw=9)
    w = 560 * (1 + .012 * math.sin(t * .33) + .02 * bump(t % 20, 0, 6))
    sink(D, 540, 985, w, drip=(t - 17) / 15 if t < 40 else (t - 41) / 15)
    D.c.restore()
    D.reveal = 1


# 2 ------------------------------------------------------------------ two houses, one bag
_P2 = [(-20, 770), (11, 770), (18, 1160), (26, 1160), (32, 770), (39, 770), (44, 1160), (50, 1160), (54, 770), (58, 770), (62, 1160), (90, 1160)]


def keyed(keys, t):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            k = ss(t, a, b)
            return x + (np.array(y) - np.array(x)) * k if isinstance(x, (tuple, list)) else lerp(x, y, k)
    return keys[-1][1]


def s2(D, t, n):
    bg(D, mix(BLUE, PORC, .30), y1=962, key='bgt')
    bg(D, mix(MUST, PAPER, .52), y0=958, angle=-40, key='bgb')
    y, y2 = keyed(_P2, t), keyed(_P2, t - 1)
    v = y - y2
    D.key('line')
    sh = 9 * math.exp(-min([abs(t - k) for k in (14, 29, 41, 52, 60)]) * .5)
    x = np.linspace(-30, W + 30, 120)
    D.line(np.column_stack([x, 960 + np.sin(x * .05 + t * 2.2) * sh]), INK, 13, passes=3)
    lean = clamp((960 - y) / 190, -1, 1)
    D.key('h')
    D.line(spline([(120, 630), (400, 622), (700, 634), (960, 624)]), BLUED, 7)
    house(D, 540, 628, 300, BLUE, BLUED, 'mum', lean=1.6 * max(0, lean) * math.sin(t * .8))
    D.line(spline([(120, 1690), (400, 1698), (700, 1690), (960, 1698)]), MUSTD, 7)
    house(D, 540, 1694, 300, MUST, MUSTD, 'dad', lean=1.6 * max(0, -lean) * math.sin(t * .8))
    my = y if y < 960 else max(850, 960 - (y - 960) * .8)
    fy = y if y > 960 else min(1075, 960 + (960 - y) * .8)
    bagchild(D, 540 + math.sin(t * .9) * 4, y, .80, rot=clamp(v * .05, -9, 9) * (1 if t % 40 < 20 else -1),
             eyes='wide' if abs(v) > 12 else 'dot', mouth='o' if abs(v) > 12 else 'flat', look=(0, clamp(v / 40, -1, 1) if abs(v) > 12 else (.6 if y < 960 else -.6)),
             sq=clamp(-abs(v) / 900, -.12, 0), swing=clamp(-v * .1, -20, 20) + 5 * math.sin(t * .8))
    for s in (-1, 1):
        gm, gf = (118 if y <= 962 else 150), (118 if y >= 958 else 150)
        arm(D, spline([(540 + s * 128, 505), (540 + s * 255, 560 + (my - 770) * .1), (540 + s * 262, my - 70), (540 + s * (gm + 34), my + 22)]), 46, BLUED, 66, -s * 78, 'grip', s, key=f'am{s}')
        arm(D, spline([(540 + s * 128, 1580), (540 + s * 262, 1500), (540 + s * 266, fy + 130), (540 + s * (gf + 34), fy + 40)]), 46, MUST, 66, -s * 78, 'grip', s, key=f'af{s}')


# 3 ------------------------------------------------------------------ grandmother's kitchen
def potato(D, x, y, s, rot=0, eyes='dot', mouth='flat', steam=1., gold=0., look=(0, 0)):
    D.key('steam')
    for i, dx in enumerate((-58, 0, 58)):
        yy = np.linspace(0, 1, 16)
        ph = D.frame * .7 + i * 2
        q = np.column_stack([x + dx * s + np.sin(yy * 7 - ph) * 14 * s, y - 135 * s - yy * 120 * s])
        D.line(q, mix(PORC, GOLD, gold * .8), 13 * s + 2, passes=2, alpha=.85 * steam)
    D.push(x, y, s, rot)
    D.key('potato')
    for sd in (-1, 1):
        D.limb(spline([(sd * 48, 100), (sd * 54, 132), (sd * 56, 152)]), 24, GREY, sp=7, w=8)
        D.shape(ell(sd * 62, 158, 25, 13), BLUEN, sp=6, w=7)
        D.limb(spline([(sd * 122, 0), (sd * 150, 12), (sd * 166, -18)]), 22, BLUEM if sd < 0 else MUST, sp=7, w=8)
        D.shape(ell(sd * 168, -27, 14), PORC, sp=6, w=7, knock=0, pencil=0)
    D.shape(rrect(-150, -20, 150, 70, 34), BLUED, sp=8, w=10)
    b = spline([(-128, 10), (-116, -78), (-50, -128), (40, -126), (112, -84), (132, 4), (112, 82), (38, 120), (-52, 116), (-112, 76)], True)
    D.shape(b, mix(MUST, PAPER, .42), angle=-30, shade=(60, .3), lw=7)
    r = D.rnd('spots')
    for i in range(7):
        a = r.uniform(0, 6.28)
        D.line(ell(math.cos(a) * 98, math.sin(a) * 88, 6, 4, 0, 0, 220), MUSTD, 4, passes=1, amp=.4)
    for a, L in ((-104, 34), (-90, 46), (-76, 32)):
        D.line(curve((8, -124), (8 + math.cos(math.radians(a)) * L, -124 + math.sin(math.radians(a)) * L), 6), INK, 6)
    face(D, 0, -48, 82, eyes, mouth, look, 5.5, key='potf')
    sink(D, 0, 62, 80, key='poth', glow=gold * .35)
    D.pop()


_P3 = [(-20, (270, 1010)), (10, (270, 1010)), (17, (850, 930)), (21, (850, 930)), (28, (265, 850)), (31, (265, 850)), (38, (850, 1000)),
       (41, (850, 1000)), (48, (540, 1010)), (52, (540, 1010)), (63, (540, 1140)), (99, (540, 1140))]
_ARC3 = [(10, 17), (21, 28), (31, 38), (41, 48)]


def grandma(D, x, y, look, la, ra, smile):
    D.key('gma')
    D.shape(spline([(x - 120, y + 160), (x - 190, y + 330), (x - 215, y + 660), (x + 215, y + 660), (x + 190, y + 330), (x + 120, y + 160), (x, y + 125)], True), mix(BLUED, PORC, .35), lw=8, sp=13, w=16)
    D.shape(spline([(x - 78, y + 190), (x - 120, y + 400), (x - 130, y + 660), (x + 130, y + 660), (x + 120, y + 400), (x + 78, y + 190)], True), PORC, lw=6, sp=12, w=15, knock=.1, pencil=.06)
    D.shape(ell(x + 6, y - 150, 58, 50), GREY, lw=7, sp=8, w=9)
    D.scribble(x + 6, y - 150, 44, 36, GREYD, 6, 5)
    D.shape(ell(x, y, 128, 120), PORC, INK, 8, sp=13, w=15, knock=0, under=PORC, pencil=.05, shade=(60, .1))
    cap = spline([(x - 134, y + 20), (x - 128, y - 70), (x - 60, y - 132), (x + 50, y - 134), (x + 126, y - 72), (x + 134, y + 20), (x + 96, y - 40), (x + 30, y - 76), (x - 10, y - 80), (x - 70, y - 60), (x - 104, y - 24)], True, 6)
    D.shape(cap, GREY, lw=6, sp=8, w=9)
    face(D, x, y + 6, 100, 'closed' if smile > .8 else 'dot', 'smile', look, 6, key='gface')
    D.key('glasses')
    for s in (-1, 1):
        D.line(ell(x + s * 40 + look[0] * 8, y + 16 + look[1] * 8, 30, 28), MUSTD, 5, closed=True)
    D.line(dense([(x - 10 + look[0] * 8, y + 14 + look[1] * 8), (x + 10 + look[0] * 8, y + 14 + look[1] * 8)]), MUSTD, 5)


def s3(D, t, n):
    bg(D, mix(GOLD, PAPER, .42), angle=-48)
    D.glow(250, 520, 560, GOLDL, .9)
    D.key('window')
    D.shape(rect(120, 400, 370, 700), GOLDL, lw=8, sp=12, w=16)
    D.line(dense([(245, 400), (245, 700)]), INK, 7)
    D.line(dense([(120, 545), (370, 545)]), INK, 7)
    for s in (-1, 1):
        D.shape(spline([(245 + s * 150, 380), (245 + s * 40, 385), (245 + s * 90, 520), (245 + s * 150, 690)], True), mix(BLUE, PORC, .3), lw=5, sp=9, w=11)
    D.key('shelf')
    D.shape(rect(730, 640, 1010, 662), MUSTD, lw=6, sp=8, w=10)
    for i, (x, h, c) in enumerate(((775, 86, BLUE), (850, 110, PORC), (930, 74, MUST))):
        D.shape(rrect(x - 30, 638 - h, x + 30, 638, 12), c, lw=6, sp=8, w=10)
        D.shape(rect(x - 24, 638 - h - 18, x + 24, 638 - h), GREY, lw=5, sp=7, w=8)
    # the week on a string: seven little cards, the third one is lit (Wednesday)
    D.key('week')
    x = np.linspace(110, 970, 50)
    D.line(np.column_stack([x, 262 + 26 * np.sin((x - 110) / 860 * math.pi)]), INK, 4.5)
    for i in range(7):
        cx = 170 + i * 123
        cy = 264 + 26 * math.sin((cx - 110) / 860 * math.pi) + 34
        on = i == 2
        if on:
            D.glow(cx, cy, 95, GOLD, .9)
        D.push(cx, cy, 1.18 if on else 1, 3 * math.sin(t * .25 + i))
        D.key(f'w{i}')
        D.shape(rect(-28, -30, 28, 32), GOLD if on else PORC, lw=6 if on else 4.5, sp=8, w=10, pencil=.06)
        if on:
            D.line(ell(0, 2, 15), MUSTD, 6, closed=True)
        D.pop()
    p = np.array(keyed(_P3, t), float)
    for a, b in _ARC3:
        if a < t < b:
            p[1] -= 250 * math.sin(math.pi * (t - a) / (b - a))
    held = not any(a < t < b for a, b in _ARC3) and t < 48
    if held and t > 0:
        p += [math.sin(t * 2.6) * 9, math.cos(t * 3.1) * 7]
    def gran_arms():
        k = ss(t, 38, 47)
        rel = ss(t, 63, 69)
        for s in (-1, 1):
            rest = np.array([540 + s * 170, 1262.])
            grab = p + [s * 122, 48] if t >= 48 else np.array([540 + s * 122, 1058.])
            q = rest + (grab - rest) * k
            q += (np.array([540 + s * 190, 1235.]) - q) * rel
            arm(D, spline([(540 + s * 150, 880), (540 + s * 232, 985), (540 + s * 226, (q[1] + 985) / 2 + 30), (q[0] + s * 26, q[1] + 14)]), 58, mix(BLUED, PORC, .35), 78, -s * lerp(20, 74, k), 'cup', s, key=f'g{s}')
    calm = ss(t, 48, 60)
    lk = (clamp((p[0] - 540) / 300, -1, 1), clamp((p[1] - 700) / 400, -.6, 1))
    grandma(D, 540, 690 + 6 * math.sin(t * .3), lk, None, None, calm)
    # table
    D.key('table')
    D.shape(rect(-50, 1290, W + 50, 2000), PORC, lw=8, sp=18, w=24, pencil=.05, knock=.1)
    for i in range(6):
        D.fill(rect(-60 + i * 210, 1296, 40 + i * 210, 1990), mix(BLUE, PORC, .1), sp=13, w=16, alpha=.75, knock=None)
    for i in range(3):
        D.fill(rect(-60, 1370 + i * 190, W + 60, 1455 + i * 190), mix(BLUE, PORC, .1), sp=13, w=16, alpha=.6, knock=None, angle=4)
    D.shape(ell(540, 1330, 250, 44), PORC, lw=7, sp=10, w=12, knock=0, pencil=.08)
    D.line(ell(540, 1326, 190, 28), BLUED, 5, closed=True, passes=1)
    D.key('bowl')
    D.shape(spline([(830, 1270), (850, 1350), (920, 1375), (990, 1350), (1010, 1270)], True), BLUED, lw=7, sp=9, w=11)
    if t < 41:
        gran_arms()
    if calm > 0:
        D.glow(*p, 330, GOLD, .65 * calm)
    spin = 0
    for a, b in _ARC3:
        if a < t < b:
            spin = (t - a) / (b - a) * 360 * (1 if p[0] > 0 and a != 21 else -1)
    if t > 41:
        spin = spin if spin % 360 else 0
    potato(D, p[0], p[1], .92, spin if spin else 5 * math.sin(t * 1.5) * (1 - calm) * (t > 0),
           'closed' if calm > .7 else 'wide', 'smile' if calm > .6 else 'o', 1 - .45 * calm, calm)
    # passing hands
    def side(key, s, hp, col, t0, t1):
        k = ss(t, t0 - 5, t0) * (1 - ss(t, t1, t1 + 5))
        if k <= 0:
            return
        near = held or (t0 - 2 <= t <= t1 + 1)
        tx, ty = (p[0] + s * 118, p[1] + 128) if near and t0 <= t <= t1 else (hp[0] + s * 118, hp[1] + 128)
        ox = (1 - k) * s * 420
        arm(D, spline([(540 + s * 640 + ox, ty + 150), (540 + s * 520 + ox, ty + 110), (tx + s * 60 + ox, ty + 60), (tx + ox, ty + 18)]), 62, col, 92, -s * 62, 'cup', s, key=key)
    side('pa', -1, (270, 1010), BLUED, -10, 10)
    side('pb', 1, (850, 930), MUST, 17, 21)
    side('pc', -1, (265, 850), GREYD, 28, 31)
    side('pd', 1, (850, 1000), BLUEN, 38, 41)
    if t >= 41:
        gran_arms()


# 4 ------------------------------------------------------------------ question marks
def adult(D, x, y, h, col, kind, turn=1, key='ad', alpha=1., line=None):
    """Distant faceless parent, one flat crayon colour. Origin at the feet."""
    D.push(x, y, h / 420, 0)
    D.key(key)
    ln = line or mix(col, INK, .55)
    if kind == 'm':
        body = [(-34, -300), (-52, -200), (-92, -60), (-60, -52), (-56, 0), (-26, 0), (-22, -50), (22, -50), (26, 0), (56, 0), (60, -52), (92, -60), (52, -200), (34, -300)]
        D.shape(spline([(-62, -330), (-70, -390), (0, -430), (70, -390), (62, -330), (48, -290), (-48, -290)], True), mix(col, INK, .3), ln, 6, sp=9, w=11)
    else:
        body = [(-62, -298), (-72, -150), (-54, -140), (-50, 0), (-10, 0), (0, -120), (10, 0), (50, 0), (54, -140), (72, -150), (62, -298)]
    D.shape(poly(*body), col, ln, 7, sp=10, w=12, angle=-65, alpha=alpha)
    D.shape(ell(turn * 5, -350, 44, 50), mix(col, PAPER, .25), ln, 6, sp=9, w=11)
    for s in (-1, 1):   # crossed-away arm
        D.limb(spline([(s * 50, -282), (s * 84, -210), (s * 74 + turn * 14, -140)]), 24, col, ln, 5)
    D.pop()


def qmark(D, x, y, s, col, a, rot=0, key='q'):
    D.push(x, y, 1, rot)
    D.key(key)
    q = spline([(-s * .30, -s * .52), (-s * .16, -s * .84), (s * .16, -s * .86), (s * .32, -s * .58), (s * .16, -s * .32), (0, -s * .14), (0, s * .10)])
    for c, w, al in ((PORC, s * .34, .95), (col, s * .17, 1)):
        D.line(q, c, w, passes=2, alpha=a * al, grain='pastel', taper=False, amp=.8)
        D.fill(ell(0, s * .40, w * .56), c, sp=5, w=7, alpha=a * al, pencil=0, knock=0, amp=.6)
    D.pop()


def s4(D, t, n):
    bg(D, mix(BLUE, GREY, .55), y1=905)
    bg(D, mix(GREY, BLUED, .12), y0=890, angle=8, key='bgd')
    D.key('hz')
    D.line(spline([(-30, 896), (300, 886), (700, 900), (1110, 890)]), GREYD, 7)
    away = 26 * ss(t, 0, n)
    pos = {-1: (215 - away, 940), 1: (865 + away, 940)}
    D.key('shadows')
    for s, (x, y) in pos.items():
        D.fill(poly((x - 45, y), (x + 45, y), (x + s * -60 + 60, y + 330), (x + s * -60 - 60, y + 330)), BLUEN, alpha=.33, knock=None, sp=12, w=12)
    sw = 2 * math.sin(t * .2)
    D.push(*pos[-1], 1, sw * .4)
    adult(D, 0, 0, 385, BLUED, 'm', -1, 'mum')
    D.pop()
    D.push(*pos[1], 1, -sw * .4)
    adult(D, 0, 0, 395, MUSTD, 'f', 1, 'dad')
    D.pop()
    D.key('sh')
    D.fill(ell(540, 1520, 150, 26), BLUEN, alpha=.35, knock=None, sp=10, w=11)
    side = 1 if (t // 14) % 2 else -1
    child(D, 540, 1515, 1.22, look=(side * .8, -1), mouth='flat' if t < 45 else 'sad', brow=.4, heartkw={'water': .12}, bob=2 * math.sin(t * .3))
    for i in range(12):
        t0 = -10 + i * 6.5
        a = (t - t0) / 44
        if not 0 < a < 1:
            continue
        s = -1 if i % 2 == 0 else 1
        px, py = pos[s][0], 640
        e = 1 - (1 - min(1, a / .72)) ** 2.0
        k = e * .52                                   # never reaches the parent
        x = lerp(540, px, k) + math.sin(a * 9 + i) * 20
        y = lerp(1000, py, k) - 130 * math.sin(k * math.pi) * .6 + (170 * (a - .72) ** 2 * 9 if a > .72 else 0)
        al = min(1, a * 7) * (1 - ss(a, .74, 1))
        qmark(D, x, y, 60 + 48 * e, BLUED if s < 0 else MUSTD, al, 14 * math.sin(a * 7 + i) + s * 40 * ss(a, .7, 1), key=f'q{i}')


# 5 ------------------------------------------------------------------ the judge
def s5(D, t, n):
    D.c.save()
    k1, k2 = ss(t, 2, 34), ss(t, 48, n)
    cam(D, lerp(lerp(1.16, 1.0, k1), 1.10, k2), 540, lerp(lerp(800, 960, k1), 1030, k2))
    D.key('bg')
    D.fill(rect(-120, -120, W + 120, 1600), mix(GREY, BLUEN, .42), angle=-60, sp=20, w=27)
    D.fill(rect(-120, 1580, W + 120, H + 200), mix(GREYD, BLUEN, .35), angle=6, sp=20, w=27)
    D.line(dense([(-100, 1590), (W + 100, 1586)]), INK, 7)
    turn = keyed([(-20, 0.), (13, 0.), (19, -1.), (28, -1.), (36, 1.), (45, 1.), (53, 0.), (200, 0.)], t)
    # judge
    J = (44, 46, 58)
    pale = mix(GREY, BLUE, .3)
    D.key('judge')
    D.shape(spline([(-20 + 60, 900), (110, 640), (270, 540), (430, 505), (540, 495), (650, 505), (810, 540), (970, 640), (1040, 900)], True), J, J, 12, sp=13, w=18, knock=.15, pencil=.5)
    hx = 540 + turn * 22
    wig = mix(GREY, BLUEN, .12)
    for sd in (-1, 1):          # long curled wig, the way children draw judges
        D.shape(spline([(hx + sd * 40, 250), (hx + sd * 150, 290), (hx + sd * 176, 420), (hx + sd * 172, 570), (hx + sd * 112, 600), (hx + sd * 84, 480)], True), wig, INK, 8, sp=11, w=14, pencil=.35)
        for i in range(4):
            D.line(ell(hx + sd * (134 + 6 * (i % 2)), 350 + i * 66, 27, 23, 0, 20, 330), GREYD, 7, passes=1)
    D.shape(spline([(hx - 100, 380), (hx - 84, 290), (hx, 262), (hx + 84, 290), (hx + 100, 380), (hx + 72, 490), (hx, 526), (hx - 72, 490)], True), mix(BLUEN, INK, .35), INK, 9, sp=11, w=15, knock=.2, pencil=.4)
    D.shape(spline([(hx - 128, 330), (hx - 104, 232), (hx, 196), (hx + 104, 232), (hx + 128, 330), (hx + 60, 302), (hx, 294), (hx - 60, 302)], True), wig, INK, 8, sp=11, w=14, pencil=.35)
    for sd in (-1, 1):
        D.line(dense([(hx + sd * 74 + turn * 14, 350), (hx + sd * 20 + turn * 14, 374)]), pale, 9, passes=2)
        D.line(ell(hx + sd * 44 + turn * 18, 404, 27, 23), pale, 6, closed=True, passes=1)
        D.line(dense([(hx + sd * 44 - 10 + turn * 18, 412), (hx + sd * 44 + 8 + turn * 18, 394)]), PORC, 7, passes=1)
    D.line(spline([(hx - 34 + turn * 14, 476), (hx + turn * 14, 466), (hx + 34 + turn * 14, 476)]), pale, 9)
    D.shape(poly((505, 540), (575, 540), (600, 700), (540, 722), (480, 700)), PORC, J, 7, sp=10, w=12, pencil=.15, knock=.1)
    for i in range(3):
        D.line(dense([(500 - i * 2, 590 + i * 38), (580 + i * 2, 588 + i * 38)]), GREYD, 5, passes=1)
    # desk
    D.key('desk')
    dk = mix(MUSTD, INK, .50)
    D.shape(poly((95, 850), (985, 850), (1060, 930), (20, 930)), mix(dk, MUSTD, .3), lw=10, sp=13, w=17, angle=4)
    D.shape(rect(50, 930, 1030, 1130), dk, lw=10, sp=13, w=17, angle=-80)
    for i in range(3):
        D.line(rect(85 + i * 312, 960, 365 + i * 312, 1100), INK, 6, closed=True)
    for i in range(5):
        D.shape(poly((170 + i * 3, 842 - i * 17), (330 - i * 4, 842 - i * 17), (326 - i * 3, 826 - i * 17), (174 + i * 4, 826 - i * 17)), PORC, lw=4.5, sp=8, w=9, pencil=.1)
    D.push(790, 830, 1, -14 + 4 * bump(t, 44, 50))
    D.limb(np.array([(-10, 0), (60, 4), (130, 8)]), 18, MUSTD, sp=7, w=8)
    D.shape(rrect(-52, -34, 8, 34, 12), mix(MUSTD, INK, .2), sp=8, w=9)
    D.pop()
    # doors, one for each house
    for s, col, x in ((-1, BLUE, 170), (1, MUST, 910)):
        lit = max(0, s * turn)
        D.key(f'door{s}')
        D.shape(rect(x - 112, 1200, x + 112, 1592), mix(col, INK, .5), lw=8, sp=12, w=15)
        D.fill(rect(x - 88, 1226, x + 88, 1590), (34, 36, 46), sp=10, w=13, knock=0)
        o = 40 * lit
        D.shape(poly((x - 88, 1226), (x + 88 - o, 1226 + o * .35), (x + 88 - o, 1590 - o * .1), (x - 88, 1590)) if s > 0 else
                poly((x + 88, 1226), (x - 88 + o, 1226 + o * .35), (x - 88 + o, 1590 - o * .1), (x + 88, 1590)), mix(col, PORC, .2 * lit), lw=7, sp=11, w=14, angle=-82)
        D.fill(ell(x + s * (62 - o), 1420, 11), INK, sp=5, w=6)
    # the pointing sleeve leaves the desk, first one way then the other
    if abs(turn) > .05:
        s = 1 if turn > 0 else -1
        k = abs(turn)
        e = (540 + s * lerp(200, 335, k), lerp(880, 985, k))
        pts = spline([(540 + s * 180, 690), (540 + s * 320, 770), e])
        d = pts[-1] - pts[-6]
        a = math.degrees(math.atan2(d[1], d[0])) + 90
        hand(D, pts[-1][0] + d[0] * .28, pts[-1][1] + d[1] * .28, 78, a, 'point', s, mix(GREY, BLUE, .35), J, key='jh', shadow=0)
        D.key('jarm')
        D.limb(pts, 92, J, pale, 4, sp=12, w=15, knock=.15)
    # chair, far too big
    D.key('chair')
    cc = mix(BLUEN, GREYD, .25)
    D.shape(spline([(372, 1560), (360, 1230), (410, 1172), (540, 1155), (670, 1172), (720, 1230), (708, 1560)], True), cc, lw=9, sp=13, w=16, angle=-80)
    D.shape(rrect(412, 1215, 668, 1500, 40), mix(cc, BLUE, .3), lw=6, sp=11, w=14)
    for s in (-1, 1):
        D.shape(rrect(540 + s * 190 - 26, 1400, 540 + s * 190 + 26, 1760, 18), cc, lw=8, sp=11, w=13, angle=-80)
    D.shape(rrect(345, 1520, 735, 1590, 24), mix(cc, BLUE, .18), lw=9, sp=11, w=14, angle=5)
    froze = t >= 53
    if froze:
        D.frozen = 999         # the drawing itself stops breathing: he freezes
    f = D.frame
    if froze:
        D.frame = 20
    trem = 0 if froze else math.sin(t * 2.4) * 1.6
    child(D, 540 + trem, 1553, .74, eyes='wide' if t > 12 else 'dot', mouth='flat', look=(turn * 1.5, -.9 if t < 14 else -.1), legs='dangle', brow=.5,
          la=(-66, -58), ra=(66, -58), step=0 if froze else 1, heartkw={'water': .2}, hbend=(6, -6), pack=True)
    D.frozen, D.frame = None, f
    D.c.restore()


# 6 ------------------------------------------------------------------ shouting
def shout(D, x, y, R, col, s, t, key):
    """A screaming scribble: spiky mass with an open mouth, s = direction it shouts to."""
    D.key(key)
    r = D.rnd(key, True)
    n = 26
    a = np.linspace(0, 2 * math.pi, n * 2, endpoint=False)
    op = .55 + .45 * abs(math.sin(t * .8 + (s > 0) * 1.3))
    rad = np.where(np.arange(n * 2) % 2, R * r.uniform(.72, .86, n * 2), R * r.uniform(1.0, 1.34, n * 2))
    pts = np.column_stack([x + np.cos(a) * rad, y + np.sin(a) * rad * 1.05])
    D.shape(dense(pts, True), col, mix(col, INK, .55), 9, sp=12, w=17, knock=.12, under=INK, pencil=.6)
    for i in range(4):
        q = r.uniform(-1, 1, (7, 2)) * R * .72 + [x, y]
        D.line(dense(q), mix(col, INK, .4), 7, passes=1, alpha=.7)
    g = .38 * op
    m = [(x + s * R * .02, y)] + [(x + s * R * (.45 + .3 * i / 4), y - R * g * (.4 + .6 * i / 4) + (R * .09 if i % 2 else 0)) for i in range(5)]
    m += [(x + s * R * 1.16, y - R * g * .8), (x + s * R * 1.16, y + R * g * .8)]
    m += [(x + s * R * (.45 + .3 * i / 4), y + R * g * (.4 + .6 * i / 4) - (R * .09 if i % 2 else 0)) for i in range(5)][::-1]
    D.shape(poly(*m), (30, 28, 36), INK, 7, sp=9, w=13, knock=0, pencil=0)
    for j in range(5):     # jagged noise coming out
        an = (j - 2) * .23 + r.normal(0, .05)
        L0, L1 = R * r.uniform(1.15, 1.3), R * r.uniform(1.6, 2.15) * (.7 + .3 * op)
        u = np.linspace(L0, L1, 7)
        z = np.where(np.arange(7) % 2, 1, -1) * R * .07
        D.line(dense(np.column_stack([x + s * (u * math.cos(an)), y + u * math.sin(an) + z])), col, 13, passes=2, alpha=.95)


def half_sheet(D, x, y, w, side, rot, key):
    D.push(x, y, 1, rot)
    D.key(key)
    h = w * 1.36
    r = D.rnd(key[:3] + 'j')
    yy = np.linspace(-h / 2, h / 2, 12)
    xx = np.where(np.arange(12) % 2, 1, -1) * w * .05 + r.normal(0, w * .03, 12)
    p = np.vstack([[[side * w / 2, -h / 2]], np.column_stack([xx, yy]), [[side * w / 2, h / 2]]])
    D.shape(dense(p, True), PORC, lw=6, sp=12, w=15, knock=0, under=PORC, pencil=.08)
    for i in range(6):
        q = np.linspace(.09, .42, 14)
        D.line(np.column_stack([side * w * q, -h * .3 + i * h * .11 + np.sin(q * 90) * 4]), GREYD, 4.2, passes=1)
    D.pop()


_rc = np.random.default_rng(12)
_TEARS = [(8, 540, 560), (17, 400, 700), (26, 690, 640), (35, 520, 520), (43, 420, 640), (50, 650, 620)]
_CONF = []
for (tt, xx, yy) in _TEARS:
    for i in range(26):
        an = _rc.uniform(0, 6.28)
        sp_ = _rc.uniform(8, 38)
        _CONF.append((tt + _rc.uniform(0, 3), xx + _rc.normal(0, 60), yy + _rc.normal(0, 80), math.cos(an) * sp_ * 1.25, math.sin(an) * sp_ - 9,
                      _rc.uniform(-24, 24), _rc.uniform(17, 42), _rc.integers(0, 4), _rc.uniform(0, 6.28)))


def confetti(D, t, front):
    D.key('conf%d' % front)
    for i, (t0, x, y, vx, vy, vr, sz, k, ph) in enumerate(_CONF):
        a = t - t0
        if a < 0 or (i % 3 == 0) != front:
            D.n += 2
            continue
        dr = (1 - .88 ** a) / .12
        px = x + vx * dr + math.sin(a * .45 + ph) * 22
        py = y + vy * dr + .5 * 1.25 * a * a * .55 + 5 * a
        if py > H + 60:
            D.n += 2
            continue
        sq = .35 + .65 * abs(math.cos(a * .5 + ph))
        D.push(px, py, 1, ph * 57 + vr * a)
        D.c.scale(1, sq)
        p = poly((-sz * .5, -sz * .4), (sz * .1, -sz * .55), (sz * .5, -sz * .2), (sz * .4, sz * .45), (-sz * .35, sz * .5))
        D.shape(p, (PORC, PORC, GREY, PAPER)[k], INK, 4, sp=8, w=11, knock=0, pencil=0, amp=1)
        D.pop()


def s6(D, t, n):
    # the overflow pulls the camera down with it: the water never reaches his face
    dn = 2110 * ss(t, 51, 73)
    gy0 = D.gy
    D.gy -= dn
    D.c.save()
    D.c.translate(0, -dn)
    bg(D, mix(GREYD, BLUEN, .45), y1=2150 if dn else BG[3], angle=-65)
    D.key('sides')
    r = D.rnd('sd', True)
    for s, c in ((0, RED), (1, BLUED)):
        for i in range(9):
            y = r.uniform(120, 1500)
            x = W * s
            L = r.uniform(160, 430) * (1 - 2 * s)
            D.line(dense([(x, y), (x + L * .5, y + r.uniform(-60, 60)), (x + L, y + r.uniform(-110, 110))]), c, r.uniform(9, 20), passes=1, alpha=.65, grain='rough')
    j = r.normal(0, 7, 4)
    shout(D, 120 + j[0], 600 + j[1], 250, RED, 1, t, 'red')
    shout(D, 960 + j[2], 600 + j[3], 250, (52, 104, 176), -1, t, 'blue')
    prev = -8
    for i, (tt, x, y) in enumerate(_TEARS):
        if prev <= t < tt:           # pulled from both sides...
            k = seg(t, prev, prev + 4)
            q = math.sin(t * 2.8) * 16
            paper_sheet(D, x + q, lerp(-250, y, back(k)) if i == 0 else y, 230 * (.3 + .7 * k), q * .6, key=f'sh{i}')
        elif tt <= t < tt + 6:       # ...until it rips
            a = t - tt
            for sd in (-1, 1):
                half_sheet(D, x + sd * (14 + a * 42), y - 8 * a + 5 * a * a, 230, sd, sd * a * 11, f'hs{i}{sd}')
        prev = tt + 3
    confetti(D, t, False)
    k = ss(t, 6, 40)
    pulse = .5 + .5 * math.sin(t * lerp(.55, 1.0, k))
    w = lerp(78, 176, k) * (1 + .10 * pulse * (.4 + k)) * (1 + .16 * bump(t, 37, 46))
    D.key('ksh')
    D.fill(ell(540, 1640, 210, 34), INK, alpha=.4, knock=None, sp=10, w=12)
    trem = lerp(.6, 3.2, k)
    child(D, 540 + math.sin(t * 2.7) * 3 * k, 1640, 1.62, eyes='closed' if t > 22 else 'wide', mouth='wave', brow=.8,
          la=(-58, -168), ra=(58, -168), hbend=(46, -46), heartkw={'w': w, 'water': lerp(.1, 1., ss(t, 4, 40)), 'trem': trem, 'tap': True} if w > 110 else {'water': .5, 'w': w, 'trem': trem})
    hx, hy, hw = 540, 1640 - 1.62 * (146 - max(0, w - 110) * .38), w * 1.62
    of = ss(t, 39, 58)
    if of > 0:
        D.key('spill')
        for i, (dx, dy) in enumerate(((-.36, .12), (-.20, .30), (0, .50), (.20, .30), (.36, .12), (-.47, -.12), (.47, -.12))):
            L = of * (560 + 90 * math.sin(i * 2.3)) * (1 if i < 5 else .8)
            L = lerp(L, 720, ss(t, 50, 58))
            x0, y0 = hx + dx * hw, hy + dy * hw - 24
            yy = np.linspace(0, 1, 14)
            q = np.column_stack([x0 + dx * 70 * yy + np.sin(yy * 9 - t * .9 + i) * 7, y0 + yy * L])
            D.limb(q, np.linspace(24, 44 + 26 * of, 14), mix(BLUE, BLUED, .35), BLUED, 5, sp=9, w=11, knock=.3)
    confetti(D, t, True)
    if dn > 0:
        flood(D, 2010, 2010 + H + 300, t)
    D.gy = gy0
    D.c.restore()


def flood(D, y, bottom, t, alpha=1., x0=-60, x1=W + 60):
    D.key('flood')
    x = np.linspace(x0, x1, 60)
    top = np.column_stack([x, y + np.sin(x * .011 + t * .5) * 22 + np.sin(x * .027 - t * .7) * 10])
    D.fill(dense(np.vstack([top, [[x1, bottom], [x0, bottom]]]), True, 14), mix(BLUE, BLUED, .62), sp=19, w=26, angle=6, alpha=alpha)
    D.line(top, PORC, 13, passes=2, alpha=.9)
    for i in range(5):
        yy = y + 120 + i * 150
        if yy < bottom:
            D.line(np.column_stack([x[8 + i * 6:26 + i * 6], yy + np.sin(x[8 + i * 6:26 + i * 6] * .03 + t * .5) * 9]), BLUE, 9, passes=1, alpha=.7 * alpha)


# 7-8 ---------------------------------------------------------------- the child is the building
TOP, BASE = 905, 3230
_rk = np.random.default_rng(4)


def _crack(x, y, L, drift):
    p = [(x, y)]
    while p[-1][1] < y + L:
        p.append((p[-1][0] + _rk.normal(drift, 34), p[-1][1] + _rk.uniform(26, 62)))
    return dense(p)


_CRACKS = [(c, _crack(min(870, max(210, c[-1][0] - 60)) if 0 else float(c[len(c) // 2][0]), float(c[len(c) // 2][1]), 190, 22 * (1 if i % 2 else -1)))
           for i, c in enumerate([_crack(300, 930, 520, 8), _crack(700, 915, 420, 10), _crack(640, 1500, 480, -12), _crack(380, 1700, 560, 6),
                                  _crack(780, 2050, 520, -8), _crack(430, 2420, 430, -5), _crack(620, 2680, 420, 9)])]


def building(D, t, cam_y, crack, phase8=None):
    """World y grows downwards; the view is cam_y .. cam_y+H."""
    vis = lambda a, b: b > cam_y - 60 and a < cam_y + H + 60
    p8 = -99 if phase8 is None else phase8
    hope = ss(p8, 22, 60)
    D.key('sky')
    sky = mix(mix(GREYD, BLUEN, .38), mix(BLUE, GREYD, .35), hope)
    D.fill(rect(-60, max(-60, cam_y - 40), W + 60, min(BASE + 40, cam_y + H + 40)), sky, angle=-68, sp=20, w=27)
    # neighbours, all of them with a roof
    for i, (x, w, y) in enumerate(((60, 250, 2450), (1030, 260, 2180), (-10, 200, 1330), (1075, 190, 1190))):
        if vis(y - 200, BASE):
            D.key(f'nb{i}')
            c = mix(sky, INK, .30)
            D.fill(rect(x - w / 2, y, x + w / 2, min(BASE, cam_y + H + 60)), c, sp=16, w=20, pencil=.2)
            D.shape(poly((x - w * .62, y + 5), (x, y - w * .55), (x + w * .62, y + 5)), mix(c, INK, .25), mix(c, INK, .6), 6, sp=13, w=16)
    if vis(BASE - 40, BASE + 900):
        D.key('ground')
        D.fill(rect(-60, BASE - 20, W + 60, BASE + 700), mix(GREYD, INK, .3), angle=5, sp=19, w=24)
    # headphones come up from behind him, then settle
    raise_ = ss(p8, 0, 9)
    on = ss(p8, 10, 18)
    hr, hy = 200, 660
    ph_y = lerp(lerp(560, -300, raise_), 0, on)
    if 0 <= p8 < 9:
        D.push(540, hy + ph_y, hr / 88)
        headphones(D, 0, 0, 88, 1)
        D.pop()
    # walls
    D.key('walls')
    r = np.random.default_rng(9)
    x = np.linspace(205, 875, 22)
    jag = TOP + np.where(np.arange(22) % 2, 30, -12) + r.normal(0, 16, 22)
    jag[8:14] += 34
    y1 = min(BASE, cam_y + H + 80)
    y0 = max(TOP, cam_y - 80)
    wall = mix(GREY, PAPER, .35)
    if y0 > TOP + 90:
        wp = rect(200, y0, 880, y1)
    else:
        wp = dense(np.vstack([np.column_stack([x, jag]), [[880, y1], [200, y1]]]), True)
    D.fill(wp, wall, angle=-78, sp=17, w=22, pencil=.22, shade=(10, .22))
    # sweater bands become the floors
    for i in range(7):
        a = 1010 + i * 330
        if vis(a, a + 70):
            D.key(f'band{i}')
            D.fill(rect(203, a, 877, a + 62), BLUEM if i % 2 else MUST, angle=5, sp=11, w=14, alpha=.85, amp=4)
    D.key('wl')
    D.line(dense([(200, y0 - (0 if y0 > TOP + 90 else 10)), (200, y1)]), INK, 10)
    D.line(dense([(880, y0), (880, y1)]), INK, 10)
    if y0 <= TOP + 90:
        D.line(dense(np.column_stack([x, jag])), INK, 10)
        for s in (-1, 1):       # backpack straps
            D.limb(spline([(540 + s * 200, TOP + 10), (540 + s * 232, TOP + 260), (540 + s * 238, TOP + 560)]), 48, MUSTD, sp=10, w=12, lw=8)
    # windows: rain falls inside
    rr = D.rnd('winrain', True)
    for i in range(5):
        wy = 1690 + i * 330
        if not vis(wy - 130, wy + 130):
            continue
        for j, wx in enumerate((320, 540, 760)):
            D.key(f'w{i}{j}')
            D.shape(rect(wx - 72, wy - 95, wx + 72, wy + 95), mix(BLUEN, INK, .25), lw=8, sp=11, w=14, knock=.2)
            c = ((BLUEM, MUST) if (i + j) % 2 else (MUST, BLUEM))[0]
            D.fill(spline([(wx - 70, wy - 92), (wx - 8, wy - 92), (wx - 34, wy - 10), (wx - 62, wy + 84)], True), c, sp=8, w=10)
            rx, ry = rr.uniform(wx - 58, wx + 58, 12), rr.uniform(wy - 88, wy + 40, 12)
            D.dash(np.column_stack([rx, ry, rx - 5, ry + 38]), BLUE, 5, .95, 'waxline')
            D.line(spline([(wx - 72, wy + 80), (wx - 20, wy + 72), (wx + 30, wy + 82), (wx + 72, wy + 74)]), BLUE, 9, passes=1)
            D.line(dense([(wx, wy - 95), (wx, wy + 95)]), INK, 6)
            if (i * 3 + j) % 4 == 1:
                L = 60 + 40 * math.sin(t * .2 + i)
                D.line(dense([(wx + 30, wy + 98), (wx + 28, wy + 98 + L)]), BLUED, 8, passes=1)
    if vis(BASE - 260, BASE):
        D.key('door')
        D.shape(rect(475, BASE - 215, 605, BASE), BLUEN, lw=9, sp=11, w=14, angle=-85)
        D.fill(ell(582, BASE - 105, 8), MUST, sp=4, w=6)
    # cracks open as we climb
    D.key('cracks')
    for a, b in _CRACKS:
        for q, w in ((a, 9), (b, 6)):
            if vis(q[0][1], q[-1][1]):
                D.line(q[:max(3, int(len(q) * crack))], INK, w, passes=2)
            else:
                D.n += 1
    if vis(200, 1500):
        sink(D, 540, 1235, 270 * (1 + .015 * math.sin(t * .4)), water=lerp(.62, .28, hope), crack=.8, key='bsink', trem=1.5 * (1 - hope))
    if vis(100, 1500):
        # head
        D.key('neck')
        D.shape(rect(490, 820, 590, 935), PORC, lw=8, sp=11, w=14, knock=0, pencil=.1)
        D.push(540, hy, hr / 88, 0)
        D.key('bh')
        r = 88
        D.shape(ell(0, 0, r * 1.03, r * .97), PORC, INK, 8, sp=12, w=14, knock=0, under=PORC, pencil=.05, shade=(60, .14))
        for sd in (-1, 1):
            D.shape(ell(sd * r * 1.02, r * .12, r * .13, r * .18), PORC, INK, 6, sp=6, w=7, knock=0, pencil=0)
        hair(D, 0, 0, r, 'bhair')
        e = 'closed' if p8 > 17 else 'dot'
        face(D, 0, 0, r, e, 'smile' if p8 > 44 else ('flat' if p8 > 17 else 'sad'), (0, -.9 if p8 < 0 else 0), 7, key='bf', brow=.6 * (1 - hope))
        if p8 >= 9:
            D.push(0, ph_y / (hr / 88))
            headphones(D, 0, 0, r, 1)
            D.pop()
        D.pop()
        # arms: hang down the facade, then hold the headphones, then rest
        rest = ss(p8, 26, 36)
        for s in (-1, 1):
            low = np.array([540 + s * 430, 1430.])
            up = np.array([540 + s * 268, hy + ph_y + 50])
            q = low + (up - low) * ss(p8, -1, 6)
            q = q + (low - q) * rest
            el_ = np.array([540 + s * 440, lerp(1180, 960, ss(p8, -1, 6) * (1 - rest))])
            arm(D, spline([(540 + s * 320, 965), el_, q]), 74, BLUEM if s < 0 else MUST, 92, None if rest > .5 or p8 < 1 else -s * 50, 'grip', s, key=f'ba{s}')


def rain(D, t, cam_y, dome=0., cx=540, cy=720, dens=1.):
    D.key('rain')
    r = np.random.default_rng(3)
    n = int(170 * dens)
    x0, y0, v, L = r.uniform(-80, W + 160, n), r.uniform(0, H + 200, n), r.uniform(62, 96, n), r.uniform(46, 96, n)
    y = (y0 + v * t - cam_y) % (H + 200) - 120 + cam_y
    x = x0 - (y - cam_y) * .10
    if dome > 0:
        dx = x - cx
        ins = np.abs(dx) < dome
        lim = np.where(ins, cy - np.sqrt(np.maximum(dome ** 2 - dx ** 2, 0)), 1e9)
        hit = ins & (y + L > lim)
        spl = hit & (y < lim + 60)
        P = []
        for a, b in zip(x[spl], lim[spl]):
            P += [(a - 6, b - 8, a - 24, b - 28), (a + 6, b - 8, a + 22, b - 30)]
        if P:
            D.dash(P, PORC, 5, .9, 'waxline')
        x, y, L = x[~hit], y[~hit], L[~hit]
    D.dash(np.column_stack([x, y, x - L * .10, y + L]), mix(BLUE, PORC, .25), 5, .85, 'waxline')


def s7(D, t, n):
    k = ss(t, 2, n - 4)
    k = lerp(k, seg(t, 2, n - 4), .45)
    cy = lerp(1920, 0, k)
    D.c.save()
    D.c.translate(0, -cy)
    gy = D.gy
    D.gy = gy - cy
    building(D, t, cy, ss(t, 4, 70))
    rain(D, t, cy)
    wl = lerp(cy - 120, BASE - 130, ss(t, -5, 19)) if t < 19 else BASE - 130
    if wl < cy + H:
        flood(D, wl, cy + H + 60, t, 1.)
    D.gy = gy
    D.c.restore()


def s8(D, t, n):
    building(D, t + 84, 0, 1., t)
    dome = 500 * back(seg(t, 18, 34), 1.2)
    # sound as a shield
    if t > 17:
        D.key('waves')
        warm = ss(t, 34, 60)
        for i in range(5):
            a = ((t - 17) * .055 + i / 5) % 1
            if (t - 17) * .055 + i / 5 < 1 and i > (t - 17) * .055 * 5 + 1:
                continue
            R = 285 + a * 235
            th = np.linspace(math.radians(164), math.radians(376), 90)
            w = R + np.sin(th * 26 + t * .9) * 9 * (1 - a * .5)
            q = np.column_stack([540 + np.cos(th) * w, 720 + np.sin(th) * w])
            al = math.sin(math.pi * min(1, a * 1.05 + .08)) ** .7 * seg(t, 17, 23)
            D.line(q, mix(PORC, GOLD, warm * .85), 13, passes=2, alpha=.95 * al)
    rain(D, t + 84, 0, dome, dens=lerp(1, .8, ss(t, 30, 70)))
    # a partial roof: rafters first, then tiles, never quite finished
    k = seg(t, 32, 64)
    if k > 0:
        D.key('roof')
        A, L, R = np.array([540., 262.]), np.array([75., 590.]), np.array([1005., 590.])
        dr = lambda a, b, u, w=26: D.limb(dense([a, a + (b - a) * max(.03, u)]), w, MUSTD, sp=8, w=10, lw=7)
        dr(L, A, ss(k, 0, .22))
        if k > .12:
            dr(R, A, ss(k, .12, .34) * .74)
        shown = 21 * ss(k, .25, 1)
        cnt = 0
        for sd, row, num in ((-1, 0, 8), (-1, 1, 8), (1, 0, 5)):
            E1 = L if sd < 0 else R
            d = (A - E1) / np.hypot(*(A - E1))
            nrm = np.array([-abs(d[1]) if sd < 0 else abs(d[1]), -abs(d[0])])
            ang = math.degrees(math.atan2(*(d * (1 if sd < 0 else -1))[::-1]))
            for i in range(num):
                D.key(f'tile{sd}{row}{i}')
                age = clamp(shown - cnt)
                cnt += 1
                if age <= 0:
                    continue
                u = (i + (.9 if row else .45)) / 8.4 if sd < 0 else 1 - (i + .45) / 8.4
                q = E1 + (A - E1) * u + nrm * (26 + row * 46) + [0, -(1 - back(age)) * 70]
                D.push(q[0], q[1], 1, ang)
                D.shape(rrect(-36, -30, 36, 26, 15), (BLUED, MUST, BLUEM)[(i + row + (sd > 0)) % 3], lw=7, sp=8, w=10)
                D.pop()


# 9 ------------------------------------------------------------------ the calendar
def silhouette(D, pts, col=BLUEN, key='sil'):
    D.key(key)
    D.shape(pts, col, mix(col, INK, .6), 9, sp=13, w=17, knock=.18, pencil=.45)


def s9(D, t, n):
    bg(D, mix(GREY, BLUED, .30), angle=-60)
    sway = .8 * math.sin(t * .15)
    D.push(580, 300, .84, sway)
    D.c.translate(-540, -300)
    D.key('cal')
    D.fill(rect(196, 330, 936, 1610), INK, alpha=.32, knock=None, sp=13, w=16)
    D.shape(rect(172, 300, 908, 1585), PORC, lw=9, sp=18, w=24, knock=0, pencil=.05, under=PORC)
    D.fill(rect(176, 304, 904, 452), GREY, sp=12, w=16, angle=5)
    for i in range(9):
        x = 225 + i * 79
        D.line(ell(x, 300, 15, 34), INK, 7, closed=True)
    act = 0 if t < 19 else 1 if t < 37 else 2
    order = (0, 1, 0, 1, 2, 1, 0)
    cols = (MUST, BLUEM, GREYD)
    day = int(clamp(t // 5, 0, 6)) if t < 35 else int((t // 5) % 7)
    for i in range(7):
        D.key(f'd{i}')
        x = 240 + i * 100
        up = -8 if i == day else 0
        D.shape(rrect(x - 34, 366 + up, x + 34, 434 + up, 10), cols[order[i]], lw=9 if i == day else 5, sp=8, w=10)
        if i < day:
            D.line(dense([(x - 20, 384), (x + 20, 418)]), INK, 7)
            D.line(dense([(x + 20, 384), (x - 20, 418)]), INK, 7)
    # three homes, three ways of being raised
    for i, (c, rc) in enumerate(((MUST, MUSTD), (BLUE, BLUED), (GREY, GREYD))):
        y0, y1 = 470 + i * 368, 822 + i * 368
        on = i <= act
        D.key(f'row{i}')
        D.shape(rect(196, y0, 884, y1), mix(c, PORC, .25 if i == act else .6), lw=7, sp=15, w=20, angle=-40 - 12 * i)
        house(D, 350, y1 - 26, 210, mix(c, PORC, .1), rc, f'ho{i}', lean=0)
        if on:
            st = (0, 19, 37)[i]
            k = back(seg(t, st - 1, st + 5))
            cy = y1 - 26
            s = .80 * max(.05, k)
            if i == 0:         # stands to attention, buttoned up, a tie
                child(D, 670, cy, s, mouth='flat', la=(-64, -92), ra=(64, -92), key='k0', heartw=70, pack=False, look=(-.6, 0), hbend=(4, -4), bob=0)
                D.push(670, cy, s)
                D.key('tie')
                D.shape(poly((-13, -214), (13, -214), (8, -198), (17, -162), (0, -146), (-17, -162), (-8, -198)), BLUEN, lw=5, sp=6, w=7)
                D.pop()
            elif i == 1:       # wrapped up to the nose
                child(D, 670, cy, s, mouth='none', key='k1', heartw=70, pack=False, look=(0, .3), la=(-78, -120), ra=(78, -120))
                D.push(670, cy, s)
                D.key('scarf')
                D.limb(spline([(-78, -232), (0, -208), (78, -232)]), 48, BLUED, sp=8, w=10)
                D.limb(spline([(46, -214), (74, -150), (68, -92)]), 34, BLUED, sp=8, w=10)
                D.shape(spline([(-94, -322), (-80, -400), (0, -432), (80, -400), (94, -322)], True), BLUED, sp=9, w=11)
                D.shape(ell(0, -436, 24), PORC, sp=7, w=9, knock=0)
                D.pop()
            else:              # barefoot chaos: he jumps
                jp = abs(math.sin(t * .55)) * 44
                child(D, 670, cy - jp, s, mouth='o', eyes='wide', key='k2', heartw=70, pack=False, la=(-112, -268), ra=(112, -268), step=math.sin(t * .8), lean=8 * math.sin(t * .55), hbend=(-10, 10))
    D.pop()
    # shadows of the adults: one listens through the wall, one spies on the other house
    k = back(seg(t, 27, 37), .8)
    if t > 26:
        ox = -460 * (1 - k)
        c = mix(BLUEN, INK, .45)
        ln = mix(c, BLUE, .35)
        silhouette(D, spline([(-90 + ox, 1700), (-90 + ox, 1010), (-20 + ox, 905), (70 + ox, 880), (160 + ox, 930), (205 + ox, 1060), (190 + ox, 1330), (170 + ox, 1700)], True), c, 'lisb')
        D.push(116 + ox, 730, 1, 12 + 2 * math.sin(t * .4))
        D.key('lish')
        D.shape(spline([(-60, 60), (-40, 165), (50, 165), (50, 70)], True), c, None, sp=12, w=16, knock=.18, pencil=.4)
        D.shape(ell(0, 0, 124, 134), c, ln, 7, sp=13, w=17, knock=.18, pencil=.45)
        D.shape(spline([(-110, -30), (-120, -120), (-20, -176), (90, -130), (118, -40), (40, -84), (-50, -80)], True), mix(c, INK, .5), ln, 5, sp=10, w=13)
        D.shape(ell(-46, -118 - 58, 46, 42), mix(c, INK, .5), ln, 5, sp=10, w=13)
        for e in (-72, -14):     # eyes shut, all ears
            D.line(spline([(e - 18, 8), (e, 20), (e + 18, 8)]), ln, 7)
        D.line(dense([(-62, 72), (-22, 70)]), ln, 7)
        D.shape(spline([(100, -34), (134, -58), (164, -30), (158, 26), (124, 58), (100, 34)], True), mix(c, BLUE, .55), INK, 7, sp=8, w=10)
        D.line(spline([(114, -22), (138, -34), (148, -6), (126, 14), (128, 34)]), INK, 5)
        D.pop()
        arm(D, spline([(120 + ox, 985), (60 + ox, 1130), (205 + ox, 1100)]), 58, mix(c, BLUE, .16), 74, 40, 'open', 1, key='lisa', skin=mix(c, BLUE, .5), cuff=False)
        D.key('sw')
        for i in range(3):
            a = (t * .09 + i / 3) % 1
            D.line(ell(330 + 95 * (1 - a), 725, 20 + 22 * (1 - a), 34 + 40 * (1 - a), 0, 125, 235), INK, 7, passes=1, alpha=k * min(1, 4 * a) * (1 - a * .6))
    k = back(seg(t, 37, 48), .7)
    if t > 36:
        oy = 900 * (1 - k)
        c = mix(MUSTD, INK, .58)
        ln = mix(c, MUST, .45)
        D.key('peri')
        D.limb(spline([(690, 1690 + oy), (800, 1690 + oy), (905, 1690 + oy), (931, 1660 + oy), (931, 1560 + oy), (931, 1200 + oy), (931, 850 + oy)]), 50, GREYD, sp=10, w=12, lw=8)
        D.push(931, 838 + oy, 1, 7 * math.sin(t * .35))
        D.shape(rrect(-100, -44, 32, 44, 16), GREYD, lw=8, sp=9, w=11)
        D.shape(ell(-104, 0, 27, 45), PORC, lw=7, sp=8, w=10, knock=0)
        D.fill(ell(-109, 4 + 14 * math.sin(t * .5), 12, 18), INK, sp=5, w=6, knock=0)
        D.pop()
        silhouette(D, spline([(330, 2100 + oy), (350, 1880 + oy), (450, 1810 + oy), (560, 1800 + oy), (660, 1840 + oy), (710, 2100 + oy)], True), c, 'spb')
        D.key('sph')
        D.shape(spline([(480, 1760 + oy), (486, 1850 + oy), (590, 1850 + oy), (590, 1760 + oy)], True), c, None, sp=12, w=15, knock=.18, pencil=.4)
        D.shape(spline([(440, 1690 + oy), (456, 1610 + oy), (540, 1572 + oy), (620, 1600 + oy), (650, 1664 + oy), (690, 1716 + oy), (652, 1732 + oy), (638, 1780 + oy), (560, 1802 + oy), (470, 1776 + oy)], True), c, ln, 7, sp=12, w=15, knock=.18, pencil=.45)
        D.shape(ell(528, 1700 + oy, 22, 32), mix(c, MUST, .4), INK, 6, sp=7, w=9)
        arm(D, spline([(640, 1880 + oy), (740, 1880 + oy), (800, 1770 + oy)]), 56, c, 72, 12, 'grip', 1, key='spa', skin=mix(c, MUST, .45), cuff=False)


# 10 ----------------------------------------------------------------- the flute
_r10 = np.random.default_rng(21)
_FLY = [(_r10.uniform(0, 1500), _r10.uniform(140, 1500), _r10.uniform(24, 52) * _r10.choice([-1, 1]), _r10.uniform(-5, 7), _r10.uniform(-13, 13), _r10.uniform(110, 200), _r10.uniform(0, 360)) for _ in range(13)]


def crumple(D, x, y, r, col, key):
    D.key(key)
    q = np.random.default_rng(zlib.crc32(key.encode()))
    n = 13
    a = np.linspace(0, 6.283, n, endpoint=False) + q.uniform(-.12, .12, n)
    R = r * q.uniform(.78, 1.12, n)
    p = np.column_stack([x + np.cos(a) * R, y + np.sin(a) * R * .85])
    D.shape(dense(p, True), col, lw=6, sp=12, w=15, knock=.08, under=PORC, shade=(70, .35), pencil=.2)
    c = np.array([x + q.uniform(-.2, .2) * r, y + q.uniform(-.2, .2) * r])
    for i in range(0, n, 2):
        m = c + (p[i] - c) * .5 + q.normal(0, r * .1, 2)
        D.line(dense([c, m, p[i] * .96 + c * .04]), GREYD, 4.5, passes=1)


def s10(D, t, n):
    bg(D, mix(GREYD, INK, .45), y1=1215, angle=-70)
    D.key('fx')
    r = D.rnd('war', True)
    calm = ss(t, 14, 66)
    for s, c in ((0, RED), (1, (52, 104, 176))):
        for i in range(7):
            x, y = W * s, r.uniform(150, 1100)
            L = r.uniform(150, 330) * (1 - 2 * s) * (1 - .35 * calm)
            z = np.linspace(0, 1, 6)
            D.line(dense(np.column_stack([x + L * z, y + np.where(np.arange(6) % 2, 1, -1) * 26 + z * r.uniform(-60, 60)])), c, 12, passes=1, alpha=.8, grain='pencil')
    bg(D, mix(GREYD, INK, .22), y0=1200, angle=7, key='gr')
    q = np.random.default_rng(8)
    for i in range(9):
        crumple(D, i * 135 + q.uniform(-30, 30), 1235 + q.uniform(-30, 26), q.uniform(70, 125), mix(PORC, GREYD, .35), f'cb{i}')
    for i, (x, y, rr) in enumerate(((60, 1480, 130), (1010, 1450, 140), (190, 1350, 80), (890, 1330, 86))):
        crumple(D, x, y, rr, mix(PORC, GREY, .4), f'cm{i}')
    C = np.array([540., 1190.])
    R = lerp(90, 455, ss(t, 10, 40))
    if t > 8:
        D.glow(540, 1190, R * 1.15, GOLD, .40 * ss(t, 8, 30))
    for i, (x, y, vx, vy, vr, w, r0) in enumerate(_FLY):
        p = np.array([(x + vx * t) % 1500 - 210, y + vy * t + 50 * math.sin(t * .16 + i)])
        d = p - C
        L = np.hypot(*d) + 1e-6
        lim = R + w * .55
        if L < lim * 1.35:     # bent away by the melody
            L2 = lim + (L / (lim * 1.35)) * lim * .35
            p = C + d / L * L2
        paper_sheet(D, p[0], p[1], w, r0 + vr * t, key=f'fly{i}', seal=i % 2 == 0, sk=.55 + .45 * abs(math.cos(t * .23 + i)))
    D.key('ksh')
    D.fill(ell(540, 1522, 170, 28), INK, alpha=.4, knock=None, sp=10, w=12)
    sway = 2.5 * math.sin(t * .26)
    s = 1.32
    play = t > 7
    k = ss(t, 0, 8)
    fy = lerp(-150, -246, k)
    child(D, 540, 1520, s, eyes='closed' if play else 'dot', mouth='none' if play else 'flat', la=(36, fy + 14), ra=(112, fy + 10), hbend=(46, -30), lean=sway,
          heartkw={'glow': .30 * ss(t, 12, 30), 'water': .1})
    D.push(540, 1520, s, sway)
    D.key('flute')
    D.limb(np.array([(-24., fy + 2), (70, fy - 2), (168, fy - 6)]), 19, MUSTD, INK, 5.5, sp=6, w=8, knock=.2)
    for i in range(4):
        D.fill(ell(62 + i * 22, fy - 3, 4), INK, sp=4, w=5, amp=.3)
    for x in (38, 114):
        D.shape(ell(x, fy + 9, 17, 13), PORC, INK, 5, sp=6, w=8, knock=0, pencil=0, amp=.6)
    D.pop()
    # tiny golden notes take their places around him and stay
    a0 = math.radians(sway)
    E_ = np.array([540 + s * (168 * math.cos(a0) - fy * math.sin(a0)), 1520 + s * (168 * math.sin(a0) + (fy - 6) * math.cos(a0))])
    for i in range(9):
        b = 10 + i * 5.0
        if t < b:
            continue
        a = ss(t, b, b + 15)
        an = math.radians((-20, -160, -62, -118, -90, 2, 180, -40, -140)[i])
        rad = (395, 395, 400, 400, 470, 370, 370, 300, 300)[i]
        tgt = C + [math.cos(an) * rad, math.sin(an) * rad * 1.05]
        p = E_ + (tgt - E_) * a + [0, -90 * math.sin(a * math.pi)]
        p += [math.sin(t * .3 + i) * 9, math.cos(t * .37 + i * 2) * 11]
        note(D, p[0], p[1], lerp(36, 74, a), i % 2, 9 * math.sin(t * .3 + i), key=f'n{i}')


# 11 ----------------------------------------------------------------- the catch
_P11 = [(-20, (800, 430)), (4, (800, 430)), (14, (270, 690)), (18, (262, 712)), (28, (815, 930)), (31, (830, 945))]


def s11(D, t, n):
    warm = ss(t, 44, 60)
    bg(D, mix(mix(GREYD, BLUEN, .30), mix(GOLD, PAPER, .35), warm * .85), angle=-62)
    catch = 47
    hand_y = lerp(2350, 1500, back(seg(t, 35, catch), .9)) + 60 * bump(t, catch, catch + 9)
    if t <= 31:
        p = np.array(keyed(_P11, t), float)
        if 4 < t < 14:
            p[1] -= 150 * math.sin(math.pi * (t - 4) / 10)
        if 18 < t < 28:
            p[1] -= 170 * math.sin(math.pi * (t - 18) / 10)
        rot = -400 * seg(t, 4, 14) + 380 * seg(t, 18, 28)
    else:
        a = seg(t, 31, catch)
        land = np.array([540., 1325.])
        p = np.array([lerp(830, land[0], a ** .8), 945 - 260 * math.sin(math.pi * min(1, a * 1.02)) * (1 - a * .4) + (land[1] - 945) * a ** 2.2])
        rot = -20 + 380 * ss(a, 0, 1)
        if t >= catch:
            p = np.array([540., hand_y - 175])
            rot = 4 * math.sin(t * .3) * (1 - ss(t, 60, 72))
    # throwing arms
    def thrower(s, hp, col, key, t0, t1):
        k = ss(t, t0 - 6, t0 - 1) * (1 - ss(t, t1 + 2, t1 + 9))
        if k <= 0:
            return
        q = np.array(hp, float) + [s * 105 - s * 60 * bump(t, t1 - 2, t1 + 6), 60]
        ox = (1 - k) * s * 520
        arm(D, spline([(540 + s * 660 + ox, q[1] + 220), (540 + s * 520 + ox, q[1] + 170), (q[0] + s * 70 + ox, q[1] + 70), (q[0] + ox, q[1])]), 84, col, 124, -s * 64, 'open', s, key=key)
    # speed marks
    if t < catch:
        q0 = None
        D.key('spd')
        prev = getattr(s11, '_dummy', None)
        v = {True: (-1, .2), False: (1, .3)}[t < 16]
        if 4 < t < 14 or 18 < t < 28:
            D.dash([(p[0] - v[0] * (130 + 20 * i % 60), p[1] - 70 + i * 34, p[0] - v[0] * (260 + (i * 53) % 110), p[1] - 70 + i * 34 - v[1] * 60) for i in range(5)], PORC, 9, .8, 'pencil')
        elif t > 38:
            D.dash([(p[0] - 80 + i * 40, p[1] - 150, p[0] - 80 + i * 40, p[1] - 250 - (i * 47) % 100) for i in range(5)], PORC, 9, .8, 'pencil')
    if warm > 0:
        D.glow(p[0], p[1] + 30, 620, GOLD, .75 * warm)
    if t > 34:
        hx = 540
        hand(D, hx, hand_y - 40, 330, 0, 'cup', 1, PORC, key='you', shadow=.12)
        D.key('wrist')
        D.limb(np.array([(hx, hand_y + 100.), (hx, hand_y + 260), (hx, max(H + 120, hand_y + 500))]), 240, mix(GREY, PORC, .35), lw=9, sp=16, w=20)
    sq = .10 * bump(t, catch, catch + 6)
    D.push(p[0], p[1], 1, 0, 1 + sq, 1 - sq)
    backpack(D, 0, 0, 215, rot, straps=True, sag=.06 * math.sin(t))
    D.pop()
    if t >= catch - 1:          # the heel of the hand cups the bag from below
        D.key('palm')
        y = hand_y - 40
        lip = spline([(384, y - 66), (440, y - 40), (540, y - 26), (640, y - 40), (696, y - 66)])
        D.fill(dense(np.vstack([lip, [[690, y + 90], [540, y + 130], [390, y + 90]]]), True), PORC, sp=10, w=13, knock=0, under=PORC, pencil=.03, amp=.8)
        D.line(lip[4:-4], INK, 8)
    thrower(1, (800, 430), MUST, 'th1', -10, 4)
    thrower(-1, (262, 712), BLUED, 'th2', 13, 18)
    thrower(1, (830, 945), MUST, 'th3', 27, 30)


# 12 ----------------------------------------------------------------- setting it down
def s12(D, t, n):
    bg(D, mix(BLUEN, BLUED, .45), y1=1335, angle=-58)
    bg(D, mix(BLUEN, GREYD, .25), y0=1320, angle=6, key='fl')
    g = ss(t, 11, 21)
    if g:
        D.glow(540, 1130, 560, GOLD, .34 * g)
    D.key('sh')
    D.fill(ell(560, 1392, 330, 34), INK, alpha=.35, knock=None, sp=10, w=12)
    k = ss(t, 3, 12)
    px, py = lerp(700, 812, k), lerp(1090, 1290, k) - 40 * bump(t, 3, 12)
    s = 1.72
    backpack(D, px, py, 176, lerp(-10, 4, k), key='pk', straps=True)
    rel = ss(t, 13, 18)
    hx, hy = (px - 6 - 540) / s, (py - 112 - 1385) / s
    ra = (lerp(hx, 64, rel), lerp(hy, -48, rel))
    child(D, 540, 1385, s, legs='sit', pack=False, eyes='closed' if t > 17 else 'dot', mouth='smile' if t > 14 else 'flat', look=(1.1 * (1 - rel), .7 * (1 - rel)),
          ra=ra, la=(-66, -46), tilt=4 * (1 - rel), heartkw={'glow': .85 * g}, heartw=80, hbend=(16, -20))


SHOTS = [(s1, 60), (s2, 72), (s3, 72), (s4, 72), (s5, 84), (s6, 72), (s7, 84), (s8, 72), (s9, 72), (s10, 72), (s11, 72), (s12, 36)]
