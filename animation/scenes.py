"""The storyboard. Every scene is f(L, u): u = beats since the cut (may run slightly <0 or >len in transitions)."""
from figures import *
from figures import keyed as K
PAL_W = (1, .80, .62); PAL_C = (.55, .88, 1); PAL_V = (.85, .62, 1)

def cloud(L, seed, n, box, r=0, b=0, d=0, a=.5, size=(160, 420)):
    g = rng(seed)
    for i in range(n):
        x, y = g.uniform(box[0], box[2]), g.uniform(box[1], box[3]); s = g.uniform(*size)
        L.blob(x + 18 * math.sin(L.t * .5 + i), y + 14 * math.cos(L.t * .4 + i * 2), s, s * g.uniform(.6, 1.1), r, b, d, a * g.uniform(.5, 1), hard=.25)
def warm_cold(L, r=.45, b=.45, split=540, soft=1.0):
    """warm wash on the left, cold on the right; they fuse where they meet"""
    cloud(L, 1, 9, (-200, -100, split - 40, 2000), r=r, a=.75, size=(260, 480))
    cloud(L, 2, 9, (split + 40, -100, 1280, 2000), b=b, a=.75, size=(260, 480))
def motes(L, seed, n, box, c=PAL_W, a=.7, size=5, up=26):
    g = rng(seed)
    for i in range(n):
        x = g.uniform(box[0], box[2]) + 26 * math.sin(L.t * g.uniform(.5, 1.3) + i); h = box[3] - box[1]
        y = box[3] - ((g.uniform(0, h) + L.t * up * g.uniform(.5, 1.6)) % h)
        k = .5 + .5 * math.sin(L.t * g.uniform(1, 3) + i); r_ = size * g.uniform(.5, 1.5)
        L.glow.drawCircle(x, y, r_ * 2.4, light(*c, a * .5 * k, r_ * 1.6)); L.glow.drawCircle(x, y, r_ * .7, light(1, 1, .95, a * k))
def rays(L, x, y, r0, r1, n, c, a, ph=0):
    for i in range(n):
        q = 2 * math.pi * i / n + ph; ln = r1 * (.75 + .25 * math.sin(i * 2.3 + L.t))
        p = poly([(x + r0 * math.cos(q - .03), y + r0 * math.sin(q - .03)), (x + ln * math.cos(q), y + ln * math.sin(q)), (x + r0 * math.cos(q + .03), y + r0 * math.sin(q + .03))])
        L.glow.drawPath(p, light(*c, a, 8))
def through(*pts): return resample(spline(pts, 16))
def step_ease(u, k=.45):
    """move that lands on every beat"""
    i = math.floor(u); return i + smooth(u - i, 1 - k, 1)

# ================================================================= INTRO
def intro(L, u):
    L.night = 1; L.throb = 1.6; i = int(clamp(math.floor(u + 1e-4), 0, 11)); f = u - i
    lub = math.exp(-7 * max(0, f)) + .55 * math.exp(-9 * max(0, f - .27)) * (f > .27)
    vis = smooth(u, 0.0, .25) if i == 0 else 1
    dim = (.55 + .45 * math.exp(-1.6 * f)) * vis
    L.camera(1.6 * pendulum(L.b, 8), 1.0 + .012 * u, 540, 960)
    cx, cy = 540, 800; r = (175 + 11 * i) * (1 + .13 * lub)
    if i % 2 == 0:
        L.blob(cx, cy, 620, 620, r=.42 * dim, a=.9, hard=.05)
        p = heart_path(cx, cy, r)
        L.form.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(cx - r * .3, cy - r * .4), r * 1.7, [col(1 * dim).toColor(), col(.72 * dim, 0, .05).toColor(), col(.5 * dim, 0, .2).toColor()], [0, .5, 1])))
        L.ink.drawPath(p, pen(2.4, .9 * dim))
        for s, o in ((.86, .35), (.70, .22)): L.ink.drawPath(heart_path(cx - 6, cy - 4, r * s), pen(1.4, o * dim))
        L.halo(cx, cy, r * 2.2, PAL_W, .20 * lub * vis)
        L.splat(40 + i, 16, cx, cy + 40, 210, r=.8 * dim, size=9)
    else:
        L.blob(cx, cy, 620, 620, b=.40 * dim, a=.9, hard=.05)
        sc = r / 190; g = rng(5 + i); fl = 1 if i % 4 == 1 else -1
        q = lambda x, y: (cx + fl * x * sc, cy + y * sc)
        st = [q(-250, 330), q(-120, 120), q(-20, -40), q(120, -190), q(190, -380)]
        C = spline(st, 14); T = np.gradient(C, axis=0)
        rb = ribbon(st, [19 * sc, 17 * sc, 15 * sc, 12 * sc, 5 * sc], 14); U = skia.Path(rb)
        for j, (k, sd, ln) in enumerate([(5, -1, 78), (12, 1, 104), (20, -1, 122), (28, 1, 190), (36, -1, 112), (43, 1, 92), (50, -1, 64)]):
            c0 = C[k]; tt = T[k] / np.hypot(*T[k]); nn = np.array([-tt[1], tt[0]]) * sd * fl; ln *= sc * (1 + .12 * lub); w_ = ln * .30
            th = curve([c0 - tt * w_ * 1.3 + nn * 6 * sc, c0 + nn * ln * .30 - tt * w_ * .55, c0 + nn * ln * .70 - tt * w_ * .75, c0 + nn * ln - tt * w_ * 1.5, c0 + nn * ln * .72 - tt * w_ * .05, c0 + nn * ln * .30 + tt * w_ * .55, c0 + tt * w_ * 1.3 + nn * 6 * sc], True, .8)
            U = skia.Op(U, th, skia.PathOp.kUnion_PathOp) or U; L.ink.drawPath(curve([c0 + nn * ln * .18, c0 + nn * ln * .55 - tt * w_ * .4, c0 + nn * ln * .92 - tt * w_ * 1.3]), pen(1.2, .4 * dim))
        L.form.drawPath(U, grad(q(-250, 330), q(190, -380), (0, .7 * dim, .12), (0, 1 * dim, 0))); L.ink.drawPath(U, pen(2.3, .95 * dim))
        L.halo(cx, cy, r * 2.2, PAL_C, .16 * lub); L.splat(60 + i, 14, cx, cy, 230, b=.8 * dim, size=8)
    app = smooth(u, .6, 5)
    ja = figure(L, 'her', 175, 1700, 360, 1, 'wait', dens=app * (.45 + .55 * dim * (i % 2 == 0)), ink=app * .7, shadow=0)
    jb = figure(L, 'him', 905, 1700, 380, -1, 'wait', dens=app * (.45 + .55 * dim * (i % 2 == 1)), ink=app * .7, shadow=0)
    # the thread is also the trace of the heartbeat
    sp = lub * 150 * vis
    mid = [(cx - 150, cy + 6), (cx - 70, cy), (cx - 40, cy - sp * .35), (cx - 16, cy + sp * .5), (cx + 12, cy - sp * 1.5), (cx + 40, cy + sp * .75), (cx + 64, cy), (cx + 150, cy + 4)]
    a, b = ja['handF'], jb['handF']
    left = spline([a, (a[0] + 60, 1330), (170, 960), L.pt(*mid[0])], 10); right = spline([L.pt(*mid[-1]), (910, 960), (b[0] - 60, 1330), b], 10)
    L.thread = resample(np.vstack([left, [L.pt(*m) for m in mid[1:-1]], right]), 110); L.thread_w = .9

# ================================================================= VERSE 1
def street(L, light_k=0, glowc=PAL_W):
    L.band(-300, -300, 1380, 900, (.10, .16, 0), (.16, .05, 0))
    L.blob(540, 900, 330, 480, r=.22, a=.6)
    g = rng(11)
    for sd in (-1, 1):
        for j in range(4):
            x0 = 540 + sd * (150 + j * 165); w = 190; top = 560 - j * 210 + g.uniform(-40, 40); c = (.46 + .1 * j, 0, .10) if sd < 0 else (0, .44 + .1 * j, .12)
            r_ = skia.Rect.MakeLTRB(min(x0, x0 + sd * w), top, max(x0, x0 + sd * w), 1130 + 14 * j)
            L.form.drawRect(r_, grad((0, top), (0, 1130), c, (c[0] * .25, c[1] * .25, .02))); L.ink.drawRect(r_, pen(1.7, .55))
            for wy in np.arange(top + 60, 1010, 92):
                for wx in (.2, .58):
                    q = skia.Rect.MakeXYWH(min(x0, x0 + sd * w) + w * wx, float(wy), 36, 52); on = g.random() < .3
                    L.form.drawRect(q, fill(.55 if on else 0, 0, 0 if on else .10, .8)); L.ink.drawRect(q, pen(1.1, .45))
    # ground + crossing: stripes are bare paper left between washes
    L.form.drawRect(skia.Rect.MakeLTRB(-400, 1130, 1500, 2300), grad((0, 1130), (0, 1950), (.05, .07, .14), (.10, .16, .40)))
    L.ink.drawLine(-400, 1130, 1500, 1130, pen(1.6, .5))
    for k in range(-5, 6):
        a, b = 540 + k * 176 - 48, 540 + k * 176 + 48; e, f_ = 540 + k * 268 - 76, 540 + k * 268 + 76
        p = poly([(a, 1330), (b, 1330), (f_, 1790), (e, 1790)]); L.form.drawPath(p, fill(.03, .02, 0, .94)); L.ink.drawPath(p, pen(1.4, .4))
def signal(L, x, ln, ph, r, b):
    """a street signal hung on a wire: a small pendulum"""
    L.save(); L.rotate(7 * pendulum(L.b, 4, ph), x, -200)
    L.ink.drawLine(x, -200, x, ln, pen(2, .8)); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 34, ln, 68, 150), 20, 20)
    L.form.drawRRect(q, fill(0, .12, .75)); L.ink.drawRRect(q, pen(2, .8))
    pu = pulse(L.b)
    L.form.drawCircle(x, ln + 42, 22, fill(r, b, 0)); L.glow.drawCircle(x, ln + 42, 26, light(*(PAL_W if r else PAL_C), .35 + .5 * pu, 16))
    L.form.drawCircle(x, ln + 106, 22, fill(0, .1, .5)); L.restore()
def crossing_wide(L, u):
    L.camera(2.4 * pendulum(L.b, 8), 1.0 + .035 * u, 540, 1010 + 14 * u)
    street(L); signal(L, 300, 250, 0, .9, 0); signal(L, 800, 150, .2, 0, .9)
    for i, (x, h, v) in enumerate([(-40, 330, 26), (300, 300, 18), (700, 300, -20), (980, 330, -28), (1130, 320, -14)]):
        figure(L, 'him' if i % 2 else 'her', x + v * u, 1255, h, 1 if v > 0 else -1, walk(u + i * .37), tone=(.05, .07, .22), flat=True, ink=.45, shadow=.2, wind=5)
    k = u - .08 * math.sin(2 * math.pi * u)
    mx = 540; lk = smooth(u, 1.0, 4.2)
    L.halo(mx, 1330, 130 + 330 * lk * (1 + .12 * pulse(L.b)), (1, .86, .66), .25 + .6 * lk)
    ja = figure(L, 'her', 95 + 66 * k, 1610, 660, 1, walk(u + .5, 1.0), shadow=.5); jb = figure(L, 'him', 985 - 66 * k, 1610, 700, -1, walk(u, 1.0), shadow=.5)
    L.thread = hang(ja['handF'], jb['handF'], 170 - 26 * u, 16, L.t)
def crossing_close(L, u):
    L.camera(-2.6 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 900)
    warm_cold(L, .72, .72); L.blob(300, 900, 520, 1500, r=.5, d=.05, a=.6); L.blob(800, 900, 520, 1500, b=.5, d=.05, a=.6)
    k = smooth(u, -.3, 1.6); pu = pulse(L.b); br = math.sin(L.t * 2) * 5; cy = 800; bl = smooth(u, .4, 2.2); ho = 66 - 30 * k
    L.halo(540, cy, 260 + 560 * bl * (1 + .14 * pu), (1, .84, .62), 1)
    rays(L, 540, cy, 40, 560 * bl * (1 + .2 * pu), 14, (1, .85, .65), .5 * bl, L.t * .25)
    for i in range(24):                                    # light opens like petals
        o = i % 3; a = 360 * i / 24 + 9 * u; ln = (330 - 85 * o) * bl * (1 + .10 * pu)
        p, tip = petal(540, cy, a, max(ln, 1), max(ln * .42, 1)); L.form.drawPath(p, fill(.34 - .09 * o, 0, 0, .55 * bl)); L.glow.drawPath(p, light(1, .86, .66, .22 * bl, 3)); L.ink.drawPath(p, pen(1.6, .5 * bl)); L.ink.drawLine(540, cy, *map(float, tip), pen(1, .25 * bl))
    ja = figure(L, 'her', 175 + 22 * k, 1790 + br, 1420, 1, mix('stand', 'reach', k), handF=(540 - ho - 57, cy + 6), wind=20 + 34 * k + 20 * pu)
    jb = figure(L, 'him', 925 - 22 * k, 1790 - br, 1480, -1, mix('stand', 'reach', k), handF=(540 + ho + 66, cy), wind=16 + 30 * k + 20 * pu)
    L.halo(540, cy, 60 + 150 * bl * (1 + .2 * pu), (1, .98, .9), 1)
    motes(L, 5, 34, (120, 300, 960, 1500), PAL_W, .9 * bl, 6)
    L.thread = hang(ja['handF'], jb['handF'], 34, 6, L.t)

def gift_scene(L, u, side=True):
    wl = smooth(u, 4.9, 7.7); bl = ease_out((u - 1.7) / 2.5) if u > 1.7 else 0
    L.camera(2.6 * pendulum(L.b, 8, .25), 1.0 + .02 * abs(u - 4), 540, 960)
    cloud(L, 7, 10, (-100, 0, 1180, 1500), r=.42 * (1 - wl * .85), a=.7, size=(260, 480))
    cloud(L, 8, 10, (-100, 0, 1180, 1500), b=.50 * wl, a=.8, size=(260, 480))
    L.band(-300, 1560, 1380, 2300, (.12 * (1 - wl), .12 * wl, .06), (.36 * (1 - wl), .40 * wl, .12))
    by = 1640; bs = 128 * (back_out(clamp((u + .4) / .6), 2.2) if u < .3 else 1) * (1 + .03 * pulse(L.b)); op = back_out(clamp((u - 1.35) / .6), 1.8)
    base = (540, by - bs * 1.3)
    k = smooth(u, .8, 1.8); q = smooth(u, 4.9, 6.4)
    pa = mix(mix('offer', 'reach', k * .4), 'wait', q); pb = mix(mix('stand', 'offer', k), 'back', q)
    if side:
        ja = figure(L, 'her', 165 - 14 * q, 1690, 640, 1, pa); jb = figure(L, 'him', 925 + 30 * q, 1690, 680, -1, pb)
    # box
    f, I = L.form, L.ink
    if u > 1.2: L.halo(540, base[1], 330 * op, PAL_W, .75 * (1 - wl))
    if bl > 0: flower(L, 540, 640, 205 * (1 + .03 * pulse(L.b)), bl, wl, base=(540, base[1] + 30), cw=(1, 0), cc=(.05, .9))
    bx = skia.Rect.MakeLTRB(540 - bs, by - bs * 1.3, 540 + bs, by + bs * .45)
    f.drawRect(bx, grad((540 - bs, 0), (540 + bs, 0), (.9, .0, .02), (.75, 0, .16))); I.drawRect(bx, pen(2.2, .9))
    I.drawLine(540 + bs * .35, by - bs * 1.3, 540 + bs * .35, by + bs * .45, pen(1.3, .4))
    L.save(); L.translate(540 + bs * 1.1 * op, by - bs * 1.3 + 40 * op); L.rotate(68 * op)
    lid = skia.Rect.MakeLTRB(-bs * 1.12 - bs * 1.1 * op * .9, -bs * .36, bs * 1.12 - bs * 1.1 * op * .9, 4); f.drawRect(lid, fill(1, .06, .06)); I.drawRect(lid, pen(2.2, .9)); L.restore()
    loose_petals(L, 9, 15, 690, 930, 260, (u - 5.2) * BEAT * 1.15, c=(.55, .05, .30), size=74, vy=360)
    motes(L, 6, 20, (200, 300, 880, 1300), PAL_W, .7 * bl * (1 - wl), 5)
    if side:                                                # the thread is the ribbon
        a, b = ja['handF'], jb['handF']; c = L.pt(540, by - bs * 1.3); d = L.pt(540, by - bs * .4); o = bs * .62 * (1 - op)
        L.thread = resample(spline([a, L.pt(540 - bs * 1.3, by - bs * .1), L.pt(540 - bs, by - bs * .45), d, (c[0], c[1] - 6), (c[0] - o, c[1] - o * .9), (c[0] - o * 1.1, c[1] - 4), (c[0], c[1] - 8), (c[0] + o, c[1] - o * .9), (c[0] + o * 1.1, c[1] - 4), (c[0], c[1]), d, L.pt(540 + bs, by - bs * .45), L.pt(540 + bs * 1.3, by - bs * .1), b], 8), 130)

def calendar(L, u):
    L.camera(2.8 * pendulum(L.b, 4, .0), 1.0 + .02 * u, 540, 940)
    warm_cold(L, .34, .38)
    lift = sum(smooth(u, i - .3, i + .12) for i in (1, 2, 3)) / 3
    ja = figure(L, 'her', 120, 1800, 520, 1, mix('wait', 'reach', .3 * lift), shadow=.4); jb = figure(L, 'him', 960, 1800, 560, -1, mix('stand', 'recoil', .35 * lift), shadow=.4)
    L.save(); L.rotate(2.2 * pendulum(L.b, 4, .25), 540, 200)
    f, I = L.form, L.ink; x0, y0, x1, y1 = 200, 330, 880, 1400
    for o in (22, 11):
        r_ = skia.Rect.MakeLTRB(x0 + o * .4, y0 + o * .4, x1 + o * .5, y1 + o); f.drawRect(r_, fill(.06, .10, .06)); I.drawRect(r_, pen(1.4, .6))
    pg = curve([(x0, y0), ((x0 + x1) / 2, y0), (x1, y0), (x1, (y0 + y1) / 2), (x1 - 190 * lift, y1 - 60 * lift), (x1 - 330 * lift - 30, y1 - 4), ((x0 + x1) / 2 - 60, y1), (x0, y1), (x0, (y0 + y1) / 2)], True, .25)
    f.drawPath(pg, fill(.04, .03, 0)); I.drawPath(pg, pen(2.4, .9))
    # picture on the page: the day itself, two people and a light
    pic = skia.Rect.MakeLTRB(x0 + 40, y0 + 80, x1 - 40, y0 + 470); f.save(); f.clipRect(pic)
    f.drawRect(pic, grad((x0, 0), (x1, 0), (.75, 0, 0), (0, .75, 0))); L.blob(540, 640, 150, 150, 0, 0, 0, 1, c=f, hard=.2); f.restore(); I.drawRect(pic, pen(1.8, .8))
    figure(L, 'her', 420, 785, 250, 1, 'reach', ink=.6, shadow=0); figure(L, 'him', 660, 785, 262, -1, 'reach', ink=.6, shadow=0)
    g = rng(4)
    for j in range(5):
        for i in range(7):
            cx, cy = x0 + 74 + i * 89, y0 + 545 + j * 108
            if cx > x1 - 330 * lift - 20 + (y1 - cy) * 1.1 * lift and lift > .05 and cy > y1 - 330: continue
            q = skia.Rect.MakeXYWH(cx - 34, cy - 38, 68, 78); w_ = g.random()
            f.drawRect(q, fill(.42 * w_, .42 * (1 - w_), 0, .8)); I.drawRect(q, pen(1.2, .55))
            if (i, j) == (3, 2): f.drawPath(heart_path(cx, cy, 22 * (1 + .25 * pulse(L.b))), fill(.95, 0, .05)); I.drawCircle(cx, cy, 40, pen(2.2, .9))
            elif j * 7 + i < 17: I.drawLine(cx - 22, cy + 24, cx + 22, cy - 24, pen(1.5, .5))
    if lift > .02:                                          # curling corner
        cu = curve([(x1, (y0 + y1) / 2 + 200), (x1 - 190 * lift, y1 - 60 * lift), (x1 - 330 * lift - 30, y1 - 4), (x1 - 330 * lift, y1 - 330 * lift), (x1 - 130 * lift, y1 - 400 * lift)], True, .8)
        f.drawPath(cu, grad((x1 - 300, y1), (x1, y1 - 400), (.10, .12, .10), (.30, .34, .12))); I.drawPath(cu, pen(2, .85))
    for i in range(9):
        cx = x0 + 60 + i * 70; I.drawCircle(cx, y0 + 22, 9, pen(1.8, .8)); I.drawPath(curve([(cx, y0 + 22), (cx - 12, y0 - 14), (cx + 6, y0 - 30), (cx + 10, y0 + 6)]), pen(2.4, .85))
    hook = L.pt(540, 190); lft, rgt = L.pt(x0 + 60, y0 - 26), L.pt(x1 - 60, y0 - 26)
    L.restore()
    a, b = ja['handF'], jb['handF']
    L.thread = resample(np.vstack([spline([a, (70, 1050), (110, 560), lft], 10), [hook], [rgt], spline([rgt, (980, 560), (1020, 1050), b], 10)]), 120)
def clock(L, u, sp, c=(.10, .22, .62)):
    """a clock with no numerals, running backwards"""
    cx, cy, r = 540, 900, 470; I = L.ink
    for q, w, a in ((r, 3, .8), (r - 16, 1.4, .6), (r * .62, 1.2, .35)): I.drawCircle(cx, cy, q, pen(w, a))
    for i in range(60):
        a = i * math.pi / 30; q = r - (52 if i % 5 == 0 else 30); I.drawLine(cx + q * math.cos(a), cy + q * math.sin(a), cx + (r - 18) * math.cos(a), cy + (r - 18) * math.sin(a), pen(3 if i % 5 == 0 else 1.2, .7))
    for ln, w, k in ((r * .82, 10, 1), (r * .54, 15, 1 / 12)):
        for tr in range(6):
            a = -sp * k + tr * .10 * (1 if k == 1 else .2); p = ribbon([(cx - 40 * math.cos(a), cy - 40 * math.sin(a)), (cx + ln * .5 * math.cos(a), cy + ln * .5 * math.sin(a)), (cx + ln * math.cos(a), cy + ln * math.sin(a))], [w * .6, w, 1.5], 6)
            L.form.drawPath(p, fill(*c, .85 if tr == 0 else .22 * (1 - tr / 6)))
            if tr == 0: I.drawPath(p, pen(2, .9))
    for i in range(3):                                      # whirl of wet brush marks
        a0 = -sp * .5 + i * 2.1; pts = [(cx + (r + 60 + 26 * i) * math.cos(a0 + j * .28), cy + (r + 60 + 26 * i) * math.sin(a0 + j * .28)) for j in range(6)]
        L.form.drawPath(ribbon(pts, [15, 13, 10, 7, 4, 1], 8), fill(.55 if i % 2 else 0, 0 if i % 2 else .6, 0, .55))
def rewind_a(L, u):
    gift_scene(L, lerp(7.6, 2.2, smooth(u, -.2, 2.1))); L.warp = 46; clock(L, u, 5.5 * u + 1.2 * math.sin(math.pi * u))
def rewind_b(L, u):
    crossing_wide(L, lerp(4.6, -.6, smooth(u, -.2, 2.1))); L.warp = 46; clock(L, u, 11 + 5.5 * u)

def lamp(L, x, ln, ph, r=70, warm=True, amp=6):
    L.save(); L.rotate(amp * pendulum(L.b, 4, ph), x, -260)
    L.ink.drawLine(x, -300, x, ln, pen(2, .85)); p = curve([(x - 14, ln), (x + 14, ln), (x + r * .55, ln + r * .35), (x + r, ln + r * .85), (x, ln + r * .95), (x - r, ln + r * .85), (x - r * .55, ln + r * .35)], True)
    L.halo(x, ln + r, 330, PAL_W if warm else PAL_C, .55 + .35 * pulse(L.b))
    L.form.drawPath(p, fill(.75 if warm else 0, 0 if warm else .75, .15)); L.ink.drawPath(p, pen(2.2, .9))
    L.glow.drawCircle(x, ln + r, r * .34, light(1, .95, .8, .95, 8)); L.restore()
def glassware(L, x, y, s, kind, c=(.3, .1, .05)):
    f, I = L.form, L.ink
    if kind == 0:
        p = curve([(x - .26 * s, y - s), (x + .26 * s, y - s), (x + .24 * s, y - .62 * s), (x + .04 * s, y - .45 * s), (x + .04 * s, y - .06 * s), (x + .2 * s, y), (x - .2 * s, y), (x - .04 * s, y - .06 * s), (x - .04 * s, y - .45 * s), (x - .24 * s, y - .62 * s)], True, .6)
        f.drawPath(p, fill(.08, .10, .02, .8)); f.drawOval(skia.Rect.MakeXYWH(x - .22 * s, y - .86 * s, .44 * s, .34 * s), fill(*c)); I.drawPath(p, pen(1.7, .8))
    elif kind == 1:
        p = curve([(x - .1 * s, y - 1.7 * s), (x + .1 * s, y - 1.7 * s), (x + .1 * s, y - 1.15 * s), (x + .27 * s, y - .85 * s), (x + .27 * s, y), (x - .27 * s, y), (x - .27 * s, y - .85 * s), (x - .1 * s, y - 1.15 * s)], True, .7)
        f.drawPath(p, fill(.05, .45, .35)); I.drawPath(p, pen(1.8, .8))
    else:
        q = skia.Rect.MakeXYWH(x - .7 * s, y - .16 * s, 1.4 * s, .32 * s); f.drawOval(q, fill(.03, .05, .03)); I.drawOval(q, pen(1.7, .75)); q.inset(.2 * s, .06 * s); I.drawOval(q, pen(1.1, .45))
def table_wide(L, u):
    L.camera(2.2 * pendulum(L.b, 8), 1.02 + .03 * u, 540, 980)
    L.hband(-300, -300, 1380, 1300, (.42, 0, .10), (0, .46, .12)); cloud(L, 14, 7, (-100, 100, 500, 1100), r=.35, d=.05, a=.7); cloud(L, 15, 7, (600, 100, 1180, 1100), b=.38, d=.05, a=.7)
    for x, y, w, h in ((90, 330, 150, 200), (800, 300, 190, 150)):
        q = skia.Rect.MakeXYWH(x, y, w, h); L.form.drawRect(q, fill(.12, .16, .08)); L.ink.drawRect(q, pen(2, .6)); q.inset(16, 16); L.ink.drawRect(q, pen(1.1, .4))
    g = rng(21)
    for i, x in enumerate((-30, 135, 540, 945, 1110)):
        lean = 7 * math.sin(L.b * math.pi / 2 + i * 1.9); fl = 1 if (i * 7 + int(u / 2)) % 2 else -1
        figure(L, 'her' if i in (1, 3) else 'him', x, 1660 + (i % 2) * 24, 860 + 26 * (i % 3), fl, dict(POSES['guard'], lean=lean, head=8 * math.sin(L.b * math.pi + i), armF=(50 + 14 * math.sin(L.b * math.pi + i), 70)), tone=(.10, .12, .30), flat=True, ink=.6, shadow=0, wind=4)
    gl = smooth(u, 1.2, 2); sh = 4 * math.sin(L.b * math.pi)
    ja = figure(L, 'her', 335, 1665, 850, 1 if gl > .5 else -1, dict(POSES['wait'], lean=4 - 5 * gl, head=12 - 8 * gl, armB=(14, 34)), shadow=0, handF=(455 if gl > .5 else 225, 1235), wind=8)
    jb = figure(L, 'him', 745, 1665, 890, -1 if u > 3 else 1, dict(POSES['wait'], lean=3, head=10, armB=(14, 34)), shadow=0, handF=(620 if u > 3 else 860, 1238), wind=8)
    t_ = poly([(-260, 1240), (1340, 1240), (1500, 1470), (-420, 1470)]); occlude(L, poly([(-400, 1240), (1500, 1240), (1500, 2500), (-400, 2500)]), 1, 1); L.form.drawPath(t_, grad((0, 1240), (0, 1470), (.16, .10, .10), (.40, .18, .22))); L.ink.drawPath(t_, pen(2.2, .85))
    L.form.drawRect(skia.Rect.MakeLTRB(-420, 1470, 1500, 2500), grad((0, 1470), (0, 2000), (.16, .12, .16), (.30, .28, .34)))
    for i, x in enumerate(range(-380, 1500, 74)):            # folds of the cloth
        q = 14 * math.sin(i * 1.7 + L.t * .8); L.ink.drawPath(curve([(x, 1474), (x + q * .4, 1620), (x + q, 1800), (x + q * 1.6, 2100)]), pen(1.5, .45))
        if i % 2: L.form.drawPath(ribbon([(x + 30, 1480), (x + 34 + q * .5, 1660), (x + 30 + q, 2100)], [4, 22, 34], 8), fill(.14, .12, .30, .5))
    j = 5 * pulse(L.b)
    for i, (x, y, s, k) in enumerate([(60, 1300, 74, 0), (205, 1370, 90, 2), (300, 1300, 80, 0), (420, 1390, 96, 2), (545, 1310, 82, 1), (610, 1400, 84, 0), (760, 1380, 96, 2), (850, 1300, 78, 0), (965, 1360, 88, 1), (1040, 1400, 80, 0)]):
        glassware(L, x, y - j * (i % 3 == 0), s, k, (.65, .05, .05) if i % 2 else (.05, .6, .05))
    lamp(L, 235, 330, 0, 78); lamp(L, 850, 250, .12, 78, False); lamp(L, 540, 130, .06, 96)
    for sd, x in ((1, 40), (-1, 1040)):                      # people nearer than us, backs turned
        figure(L, 'him', x, 2420, 1150, sd, dict(POSES['stand'], lean=4 * math.sin(L.b * math.pi / 2)), tone=(.06, .12, .55), flat=True, ink=.6, shadow=0, wind=0)
    a, b = ja['handF'], jb['handF']; L.thread = hang(a, b, 92, 7, L.t)
def table_close(L, u):
    L.camera(-1.8 * pendulum(L.b, 8), 1.0 + .025 * u, 540, 930)
    warm_cold(L, .44, .46)
    for i, x in enumerate((-60, 540, 1140)):
        figure(L, 'her' if i == 1 else 'him', x, 2120, 1330, 1 if i < 1 else -1, dict(POSES['guard'], lean=6 * math.sin(L.b * math.pi / 2 + i * 2)), tone=(.10, .12, .20), flat=True, ink=.4, shadow=0, wind=4, dens=.8)
    s = sum(smooth(u, i - .32, i + .05) for i in (1, 2, 3)) / 3
    ja = figure(L, 'her', 205, 2330, 1720, 1, dict(POSES['wait'], armB=(6, 26), lean=2, head=lerp(16, 4, smooth(u, 1.6, 2.1))), shadow=0, handF=(330 + 88 * s, 1448), wind=14)
    jb = figure(L, 'him', 885, 2360, 1800, -1, dict(POSES['wait'], armB=(6, 26), lean=1, head=lerp(14, 2, smooth(u, 2.6, 3.1))), shadow=0, handF=(752 - 88 * s, 1452), wind=10)
    occlude(L, poly([(-300, 1500), (1400, 1500), (1400, 2400), (-300, 2400)]), 1, 1); L.form.drawRect(skia.Rect.MakeLTRB(-300, 1500, 1400, 2300), grad((0, 1500), (0, 1950), (.18, .14, .10), (.42, .30, .26))); L.ink.drawLine(-300, 1500, 1400, 1500, pen(2.4, .85))
    g = rng(2)
    for i in range(7): y = 1550 + i * 62; L.ink.drawPath(curve([(-200, y), (300, y + g.uniform(-16, 16)), (800, y + g.uniform(-16, 16)), (1300, y)]), pen(1.2, .3))
    glassware(L, 110, 1640, 170, 0, (.7, 0, .05)); glassware(L, 975, 1650, 170, 0, (0, .7, .05)); glassware(L, 540, 1760, 190, 2)
    lamp(L, 540, 70, .1, 110)
    L.thread = hang(ja['handF'], jb['handF'], 78 - 24 * s, 10, L.t)

# ================================================================= PRE-CHORUS 1 : chess
PIECES = {
 'pawn':  [(.30, 0), (.31, .05), (.24, .09), (.25, .13), (.14, .22), (.10, .42), (.17, .47), (.10, .50), (.17, .58), (.19, .67), (.14, .76), (0, .80)],
 'queen': [(.30, 0), (.31, .05), (.25, .08), (.26, .12), (.15, .20), (.095, .45), (.10, .62), (.18, .66), (.11, .69), (.14, .80), (.215, .90), (.12, .885), (.06, .94), (.045, .985), (0, 1.0)],
 'king':  [(.30, 0), (.32, .05), (.26, .08), (.27, .12), (.17, .20), (.12, .45), (.125, .62), (.20, .66), (.13, .69), (.17, .82), (.19, .87), (.08, .90), (.032, .92), (.026, 1.12), (0, 1.13)],
 'bishop':[(.29, 0), (.30, .05), (.23, .09), (.24, .13), (.13, .22), (.085, .50), (.17, .55), (.09, .58), (.15, .68), (.14, .78), (.05, .88), (.04, .92), (0, .94)],
 'rook':  [(.29, 0), (.31, .05), (.25, .09), (.25, .13), (.17, .20), (.145, .52), (.21, .56), (.21, .74), (.14, .74), (.14, .70), (0, .70)]}
def piece(L, kind, x, y, h, c, lean=0, dens=1, ink=1):
    pr = PIECES[kind]; s = h
    L.save(); L.translate(x, y); L.rotate(lean); f, I = L.form, L.ink
    L.blob(0, 0, .46 * s, .09 * s, *(np.array(c[:2]) * .5), .2, .6, c=f, hard=.2)
    pts = [(r * s, -z * s) for r, z in pr] + [(-r * s, -z * s) for r, z in pr[::-1][1:]]; p = curve(pts, True, .62)
    C = np.array(c[:2]) * dens
    f.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(-.3 * s, 0), skia.Point(.3 * s, 0)],
        [col(*(C * .95), .10).toColor(), col(*(C * .55), .02).toColor(), col(*(C * .85), .05).toColor(), col(*C, .24).toColor()], [0, .32, .62, 1])))
    occlude(L, p); I.drawPath(p, pen(max(1.5, h * .0032), .9 * ink))
    for r, z in pr:
        if r > .2 and z > .03: I.drawPath(curve([(-r * s, -z * s), (0, -z * s + r * s * .16), (r * s, -z * s)]), pen(max(1.1, h * .002), .5 * ink))
    if kind == 'king': I.drawLine(-.065 * s, -1.045 * s, .065 * s, -1.045 * s, pen(max(2, h * .008), .9 * ink)); f.drawLine(-.065 * s, -1.045 * s, .065 * s, -1.045 * s, stroke(.028 * s, *C, .15))
    top = L.pt(0, -.68 * s); L.restore(); return top
def board_xy(i, j):
    """board coords (0..8, 0=near) -> screen, with perspective"""
    z = 1 / (1 + j * .155); return 540 + (i - 4) * 236 * z, 700 + 1130 * z, z
def chess_wide(L, u):
    L.camera(2.4 * pendulum(L.b, 8, .1), 1.0 + .03 * u, 540, 960)
    L.band(-300, -300, 1380, 700, (0, .55, .16), (0, .10, .02)); L.band(-300, 500, 1380, 1400, (.04, 0, 0), (.50, 0, .02)); cloud(L, 31, 7, (-100, 600, 1180, 1200), r=.40, a=.6); cloud(L, 32, 7, (-100, -100, 1200, 480), b=.45, a=.6)
    for j in range(8):
        for i in range(8):
            q = [board_xy(*p)[:2] for p in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; p = poly(q)
            L.form.drawPath(p, fill(.22 + .10 * (i < 4), .26 + .10 * (i > 3), .26, .95) if (i + j) % 2 else fill(.05, .04, 0, .92)); L.ink.drawPath(p, pen(1.4, .5))
    e = [board_xy(0, 0)[:2], board_xy(8, 0)[:2]]; p = poly([e[0], e[1], (e[1][0], e[1][1] + 70), (e[0][0], e[0][1] + 70)]); L.form.drawPath(p, fill(.15, .25, .45)); L.ink.drawPath(p, pen(2, .8))
    v = step_ease(u + .0); hop = lambda q: abs(math.sin(math.pi * smooth(q - math.floor(q), .55, 1))) 
    path = [(7.5, .6), (6.5, 1.5), (5.5, 2.4), (4.6, 3.1), (4.35, 3.2)]
    n = int(clamp(math.floor(v), 0, 3)); w = clamp(v - n); rx, ry = lerp(path[n][0], path[n + 1][0], w), lerp(path[n][1], path[n + 1][1], w)
    items = [('rook', .5, 7.5), ('bishop', 1.5, 7.5), ('pawn', .5, 6.5), ('pawn', 2.5, 7.4), ('pawn', 6.5, 7.5), ('bishop', 5.5, 7.5), ('rook', 7.5, 7.5), ('pawn', 7.5, 6.5), ('pawn', 1.5, 6.6)]
    D = [(y, k, x, y, (.72, 0, 0), 1.0, 0) for k, x, y in items] + [(3.3, 'queen', 3.45, 3.3, (1, 0, 0), 1.32, 0), (ry, 'king', rx, ry, (0, 1, .03), 1.42, 70 * hop(u))]
    ends = {}
    for _, k, i, j, c, sc, up in sorted(D, key=lambda q: -q[0]):
        X, Y, z = board_xy(i, j); ends[k] = piece(L, k, X, Y - up, 330 * sc * z, c, 2.2 * math.sin(L.b * math.pi / 2 + i) * (k != 'king') - (6 * hop(u) if k == 'king' else 0))
    L.thread = hang(ends['queen'], ends['king'], 60, 12, L.t)
def chess_close(L, u):
    L.camera(-2.4 * pendulum(L.b, 8, .1), 1.0 + .028 * u, 540, 960); warm_cold(L, .52, .55, 560)
    ap = smooth(u, .55, 1.0) + smooth(u, 1.55, 2.0); hp = math.sin(math.pi * smooth(u, .5, 1.0)) + math.sin(math.pi * smooth(u, 1.5, 2.0))
    ln = 5 * back_out(clamp((u - 2.6) / .45)); x = lerp(960, 735, ap / 2)
    # shadows on the wall remember who they are
    figure(L, 'her', 250, 1430, 1240, 1, mix('stand', 'reach', .5 * ap / 2), tone=(.36, .04, .08), flat=True, ink=.18, shadow=0, dens=.9); figure(L, 'him', x + 130, 1430, 1290, -1, mix('stand', 'reach', .6 * ap / 2), tone=(.03, .38, .09), flat=True, ink=.18, shadow=0, dens=.9)
    f = L.form
    f.drawRect(skia.Rect.MakeLTRB(-300, 1430, 1400, 2300), fill(.05, .04, 0, .95))
    for j, (ya, yb) in enumerate([(1430, 1500), (1500, 1610), (1610, 1790), (1790, 2150)]):
        for i in range(-3, 7):
            if (i + j) % 2: continue
            sa, sb = [(y - 1150) / 1.6 for y in (ya, yb)]; p = poly([(540 + (i - 1.5) * sa, ya), (540 + (i - .5) * sa, ya), (540 + (i - .5) * sb, yb), (540 + (i - 1.5) * sb, yb)])
            f.drawPath(p, fill(.32 if i < 2 else .16, .16 if i < 2 else .36, .28)); L.ink.drawPath(p, pen(1.6, .5))
    for i, (k, px) in enumerate([('pawn', 40), ('rook', 130), ('bishop', 980), ('pawn', 1060)]): piece(L, k, px, 1455, 150, (.6, 0, .02), dens=.8, ink=.7)
    a = piece(L, 'queen', 335, 1660, 900, (1, 0, 0), -1.5 * ln + 1.2 * math.sin(L.b * math.pi / 2)); b = piece(L, 'king', x, 1690 - 110 * hp, 960, (0, 1, .03), -ln)
    L.halo((335 + x) / 2, 1060, 260, PAL_V, .35 * ap / 2 + .3 * pulse(L.b) * ap / 2)
    L.thread = hang(a, b, 120 - 40 * ap / 2, 12, L.t)

# ================================================================= CHORUS
def halves(L, ang, y=960, gap=9):
    """clip paths for a tilted top / bottom split"""
    d = 900 * math.tan(math.radians(ang))
    return (poly([(-360, -900), (1440, -900), (1440, y + d - gap), (-360, y - d - gap)]), poly([(-360, y - d + gap), (1440, y + d + gap), (1440, 2900), (-360, 2900)]), d)
def seam_ink(L, d, y=960):
    for o in (-9, 9): L.ink.drawPath(curve([(-360, y - d + o), (200, y - d * .38 + o * 1.2), (800, y + d * .29 + o * .8), (1440, y + d + o)]), pen(1.8, .7))
def split_dance(L, u):
    """playing-card mirror: she stands on the line, he hangs from it"""
    top, bot, d = halves(L, 5 * pendulum(L.b, 4)); z = 1.03 + .02 * pulse(L.b)
    KH = [(-1, 'stand'), (0, 'reach'), (1, 'recoil'), (2, 'lunge'), (3, 'spin'), (4, 'pull'), (5, 'recoil')]; KM = [(-1, 'stand'), (0, 'reach'), (1, 'lunge'), (2, 'recoil'), (3, 'sweep'), (4, 'pull'), (5, 'lunge')]
    X = lambda q: np.interp(q, [-1, 0, 1, 2, 3, 4, 5], [500, 430, 330, 520, 420, 300, 400]); v = step_ease(u, .6)
    ang = 5 * pendulum(L.b, 4)
    L.save(); L.clip(top); L.band(-300, -300, 1380, 1000, (.18, 0, 0), (.62, 0, .02)); cloud(L, 41, 8, (-100, 0, 1180, 900), r=.45, a=.7)
    L.rotate(ang, 540, 960)
    ja = figure(L, 'her', float(X(v)), 948, 760, 1, K(u, KH), wind=30 * math.sin(L.b * math.pi / 2) + 20); L.splat(1, 14, 540, 820, 260, r=.7); L.restore()
    L.save(); L.clip(bot); L.band(-300, 930, 1380, 2220, (0, .66, .06), (0, .22, 0)); cloud(L, 42, 8, (-100, 1000, 1180, 1950), b=.5, a=.7)
    L.rotate(180 + ang, 540, 960)
    jb = figure(L, 'him', float(X(v)), 948, 780, 1, K(u, KM), wind=30 * math.sin(L.b * math.pi / 2) + 20); L.splat(2, 14, 540, 820, 260, b=.7); L.restore()
    seam_ink(L, d); L.taut = .5 + .5 * math.sin(math.pi * u); L.thread = hang(ja['handF'], jb['handF'], 0, 70 * (1 - .75 * pulse(L.b, 3)), L.t, waves=1); L.jolt = 1.5
def duet(L, u, her, him, xs, gy=1650, h=(1080, 1130), vio=0., wind=30, orbit=0):
    v = step_ease(u, .6); q = np.arange(len(xs)) - 1
    xa = float(np.interp(v, q, [a for a, b in xs])); xb = float(np.interp(v, q, [b for a, b in xs]))
    kh = [(i - 1, p) for i, p in enumerate(her)]; km = [(i - 1, p) for i, p in enumerate(him)]
    w = wind * math.cos(math.pi * u) + 18
    ja = figure(L, 'her', xa, gy, h[0], 1 if xa <= xb else -1, K(u, kh), wind=w, vio=vio); jb = figure(L, 'him', xb, gy + 26, h[1], -1 if xa <= xb else 1, K(u, km), wind=w, vio=vio)
    return ja, jb
def splash(L, x, y, seed, k, r=0, b=0, size=420, n=11):
    """pigment burst on a beat; k 0..1"""
    g = rng(seed); e = ease_out(k)
    for i in range(n):
        a = g.uniform(0, 2 * math.pi); d = size * e * g.uniform(.3, 1); s = size * .34 * e * g.uniform(.4, 1)
        if s > 2: L.blob(x + d * math.cos(a), y + d * math.sin(a), s, s, r, b, 0, .75 * (1 - .75 * k), hard=.45)
def dance(L, u):
    L.camera(4.0 * pendulum(L.b, 4), 1.0 + .012 * u, 540, 980); warm_cold(L, .50, .52)
    L.band(-300, 1600, 1380, 2300, (.10, .10, .04), (.32, .34, .14))
    i = math.floor(u + 1e-4); f = u - i
    splash(L, 540, 900, 70 + i, clamp(f), r=.6 * (i % 2 == 0), b=.6 * (i % 2 == 1))
    ja, jb = duet(L, u, ['reach', 'pull', 'lunge', 'spin', 'arch', 'lunge'], ['reach', 'pull', 'recoil', 'sweep', 'lunge', 'recoil'], [(300, 780), (190, 900), (330, 830), (420, 700), (330, 780), (250, 800)])
    L.thread = hang(ja['handF'], jb['handF'], 90 * (.5 + .5 * math.cos(math.pi * u)), 26, L.t); L.jolt = 1.8
def split_faces(L, u):
    ang = -5 * pendulum(L.b, 4); top, bot, d = halves(L, ang); s = 46 * pendulum(L.b, 8, .1) + 10 * u; op = smooth(u, .75, 1.05); op2 = smooth(u, 1.75, 2.05)
    L.save(); L.clip(top); L.band(-300, -300, 1380, 1000, (.10, 0, 0), (.42, .04, 0)); cloud(L, 43, 7, (300, 0, 1280, 900), r=.42, a=.7)
    L.scale(1.0); ja = profile(L, 'her', 375 + s, 430, 800, 1, eye=op, wind=34 + 14 * math.sin(L.t * 2), tilt=2 * pendulum(L.b, 4)); L.restore()
    L.save(); L.clip(bot); L.band(-300, 900, 1380, 2300, (.02, .16, 0), (0, .50, .04)); cloud(L, 44, 7, (-200, 1000, 700, 1950), b=.46, a=.7)
    jb = profile(L, 'him', 705 - s, 1500, 800, -1, eye=op2, tilt=-2 * pendulum(L.b, 4)); L.restore(); seam_ink(L, d)
    w = 26 * math.sin(L.t * 2.2); L.thread = through((-60, 690), (150, 850 + w), (400, 965 - w), (640, 955 + w), (900, 1075 - w), (1140, 1300)); L.jolt = 1.8
def coin(L, cx, cy, r, th, vio=0.):
    """two-faced coin turning about its vertical axis"""
    c = math.cos(th); sx = max(abs(c), .035); her = c >= 0; f, I = L.form, L.ink; e = 34 * math.sin(th)
    C = (1, vio, 0) if her else (vio, 1, 0); O = (.4, 1, 0) if her else (1, .4, 0)
    for k in range(9):                                      # milled edge
        o = e * (k / 8 - .5) * 1.0; f.save(); f.translate(cx + o, cy); f.scale(sx, 1); f.drawCircle(0, 0, r, fill(.35, .35, .30)); f.restore()
    I.save(); I.translate(cx - e * .5, cy); I.scale(sx, 1); I.drawCircle(0, 0, r, pen(2.4 / max(sx, .3), .8)); I.restore()
    L.save(); L.translate(cx + e * .5 * (1 if her else 1), cy); L.scale(sx, 1)
    f.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(-r * .3, -r * .35), r * 1.5, [col(*(np.array(C[:2]) * .30)).toColor(), col(*(np.array(C[:2]) * .85), .10).toColor()])))
    w = 2.4 / max(sx, .35)
    for q in (1, .93, .905): I.drawCircle(0, 0, r * q, pen(w * (1 if q == 1 else .6), .85))
    for i in range(48):
        a = i * math.pi / 24; I.drawLine(r * .94 * math.cos(a), r * .94 * math.sin(a), r * .985 * math.cos(a), r * .985 * math.sin(a), pen(w * .6, .5))
    L.save(); q = skia.Path(); q.addCircle(0, 0, r * .90); L.clip(q)
    profile(L, 'her' if her else 'him', -r * .06 * (1 if her else -1), -r * .10, r * 1.02, 1 if her else -1, eye=0 if her else 1, wind=14, vio=vio); L.restore(); L.restore()
def coin_scene(L, u):
    L.camera(3.2 * pendulum(L.b, 4, .25), 1.0, 540, 960); warm_cold(L, .46, .48)
    i = math.floor(u); f = u - i; th = math.pi * (i + smooth(f, .30, 1.0)) if u < 3 else math.pi * (3 + 1.5 * ease_out((u - 3) * 1.1))
    cy = 760 - 36 * math.sin(math.pi * clamp(f)); L.halo(540, cy, 700, PAL_W if math.cos(th) > 0 else PAL_C, .35 + .3 * pulse(L.b))
    coin(L, 540, cy, 385, th)
    ja = figure(L, 'her', 175, 1760, 640, 1, mix('reach', 'pull', .5 + .5 * math.sin(math.pi * u)), wind=22); jb = figure(L, 'him', 905, 1760, 670, -1, mix('reach', 'pull', .5 - .5 * math.sin(math.pi * u)), wind=22)
    a, b = ja['handF'], jb['handF']; c = L.pt(540, cy)
    L.thread = through(a, (a[0] - 60, a[1] - 190), (c[0] - 400, c[1] - 40), (c[0] - 270, c[1] - 340), (c[0], c[1] - 445), (c[0] + 270, c[1] - 340), (c[0] + 400, c[1] - 40), (b[0] + 60, b[1] - 190), b); L.jolt = 1.6

# ================================================================= VERSE 2 : the name
def space(L, r=.22, b=.22, stars=40, seed=50):
    L.night = 1; cloud(L, seed, 6, (-100, 900, 700, 2000), r=r, a=.8, size=(240, 520)); cloud(L, seed + 1, 6, (400, -100, 1200, 1000), b=b, a=.8, size=(240, 520)); motes(L, seed, stars, (-50, 0, 1130, 1920), (.9, .85, 1), .5, 3, 9)
def name_glyphs(L, u, pts, s=1.0, a=1.0, lit=-1):
    for i, (x, y, z) in enumerate(pts):
        c = PAL_W if i % 2 == 0 else PAL_C; k = a * smooth(u, -.4 + i * .16, .3 + i * .16) * (.72 + .28 * pulse(L.b + (0 if i % 2 else .5)))
        draw_glyph(L, 10 + i, x + 26 * math.sin(L.t * .7 + i * 1.3), y + 30 * math.sin(L.t * .55 + i * .9), z * s * (1 + .06 * pulse(L.b)), 16 * math.sin(L.t * .6 + i * 2.2), c, k, core=False)
def letters_wide(L, u):
    L.camera(4.5 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 960); space(L)
    P = [(300, 1090, 130), (470, 860, 150), (680, 1010, 125), (620, 660, 165), (830, 780, 120), (360, 600, 120), (780, 480, 105), (520, 390, 95), (180, 800, 95), (900, 1130, 90), (560, 1240, 100)]
    P = [(540 + (x - 540) * math.cos(.09 * u) - (y - 850) * math.sin(.09 * u), 850 + (x - 540) * math.sin(.09 * u) + (y - 850) * math.cos(.09 * u), z) for x, y, z in P]
    name_glyphs(L, u, P)
    fl = 22 * math.sin(L.t * 1.1)
    L.save(); L.rotate(-14 + 4 * math.sin(L.t), 230, 1500); ja = figure(L, 'her', 230, 1790 + fl, 560, 1, dict(POSES['reach'], armF=(128, 10), legF=(12, 26), legB=(-18, 40)), shadow=0, wind=42, ground=False); L.restore()
    L.save(); L.rotate(168 + 4 * math.sin(L.t * .9), 800, 400); jb = figure(L, 'him', 800, 660 - fl, 560, 1, dict(POSES['reach'], armF=(120, 10), legF=(14, 30), legB=(-16, 36)), shadow=0, wind=42, ground=False); L.restore()
    a, b = ja['handB'], jb['handB']; L.thread = through(a, (90, 1180), (330, 960), (560, 1010), (760, 890), (690, 640), (930, 560), b)
def letters_reach(L, u):
    L.camera(-4 * pendulum(L.b, 8), 1.0 + .035 * u, 540, 900); space(L, .34, .16, 30, 54)
    k = smooth(u, 0, 3.6); P = [(720, 560, 260), (905, 860, 130), (330, 330, 120), (120, 640, 100), (930, 260, 110), (560, 1180, 100), (880, 1330, 90)]
    name_glyphs(L, u + 3, P)
    L.halo(720, 560, 330, PAL_W, .35 + .3 * pulse(L.b))
    ja = figure(L, 'her', 330, 1830, 1300, 1, dict(mix('stand', 'reach', k), head=-14 * k, lean=2 + 8 * k), handF=(lerp(560, 660, k), lerp(1050, 690, k)), shadow=0, wind=36)
    L.thread = through(ja['handB'], (90, 1330), (260, 1500), (700, 1420), (980, 1600), (1130, 1500))
def touch(L, u):
    L.camera(3 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 960); tk = smooth(u, .9, 2.0); af = clamp((u - 2) / 2.2)
    space(L, .16, .16, 30, 57)
    if u > 1.9:
        e = ease_out(af)
        for i in range(9):
            a = i * 2.4; d = 420 * e; L.blob(540 + d * math.cos(a) - 90 * e, 900 + d * math.sin(a) * 1.4, 330 * e, 330 * e, r=.85, a=.75); L.blob(540 + d * math.cos(a + 1.2) + 90 * e, 900 + d * math.sin(a + 1.2) * 1.4, 330 * e, 330 * e, b=.85, a=.75)
        for q in range(3):
            r_ = 900 * ease_out((u - 2 - q * .3) / 2)
            if r_ > 5: L.glow.drawCircle(540, 900, r_, light(1, .9, 1, .5 * (1 - clamp((u - 2 - q * .3) / 2)), 5, 5))
    gx = lerp(190, 40, tk)
    ja = figure(L, 'her', 540 - gx - 830, 2010, 2500, 1, dict(POSES['reach'], lean=0), handF=(540 - gx - 88, 935), shadow=0, arm_only=True, vio=.7 * af); jb = figure(L, 'him', 540 + gx + 860, 2110, 2600, -1, dict(POSES['reach'], lean=0), handF=(540 + gx + 96, 905), arm_only=True, shadow=0, wind=30, vio=.7 * af)
    L.halo(540, 900, 300 + 500 * af, PAL_V if u > 2 else PAL_W, .5 + .4 * pulse(L.b)); 
    draw_glyph(L, 13, 540, 900, 190 * (1 + .5 * af), 6 * math.sin(L.t) + 20 * af, (1, .85, .75), 1 - .85 * af, core=False)
    a, b = ja['handF'], jb['handF']; L.thread = through((a[0] - 560, a[1] + 330), (a[0] - 250, a[1] + 170), a, (540, 985), b, (b[0] + 250, b[1] + 190), (b[0] + 560, b[1] + 330))
def bleed(L, u):
    L.camera(-4 * pendulum(L.b, 8), 1.05 + .02 * u, 540, 960); L.night = 1 - smooth(u, .2, 2.6); L.warp = 74
    e = smooth(u, -.8, 4)
    for i in range(16):                                     # warm falls, cold rises, spiralling into each other
        a = i * .72 + u * .30; d = 90 + i * 46 * (1.25 - .55 * e); s = 210 + 11 * i
        L.blob(540 + d * math.cos(a), 960 + d * math.sin(a) * 1.35, s, s, r=.62, a=.62, hard=.3); L.blob(540 - d * math.cos(a), 960 - d * math.sin(a) * 1.35, s, s, b=.66, a=.62, hard=.3)
    L.splat(8, 26, 540, 960, 380, r=.8); L.splat(9, 26, 540, 960, 380, b=.8)
    k = smooth(u, 0, 3.4); o = 180 - 40 * k
    L.save(); L.rotate(20 * u - 40, 540, 960)
    ja = figure(L, 'her', 540 - o, 1430, 900, 1, mix('reach', 'embrace', k), shadow=0, wind=40, vio=.6 * k); L.restore()
    L.save(); L.rotate(180 + 20 * u - 40, 540, 960); jb = figure(L, 'him', 540 - o, 1430, 930, 1, mix('reach', 'embrace', k), shadow=0, wind=40, vio=.6 * k); L.restore()
    for i in range(7): draw_glyph(L, 10 + i, 540 + 430 * math.cos(i * .9 + u * .2), 960 + 700 * math.sin(i * .9 + u * .2), 110, 40 * u + i * 30, (1, .95, .9), .8 * (1 - smooth(u, 0, 3)), core=False)
    a, b = np.array(ja['handF']), np.array(jb['handF']); L.thread = through(a, a + (b - a) * .3 + (60, 60), a + (b - a) * .7 - (60, 60), b)

# ================================================================= PRE-CHORUS 2 : the army of past moments
def dusk(L, hy=1050):
    L.band(-300, -300, 1380, hy * .55, (0, .74, .26), (.02, .30, .02)); L.band(-300, hy * .5, 1380, hy + 20, (.03, .05, 0), (.85, 0, .03)); cloud(L, 63, 6, (-100, 0, 1180, hy * .5), b=.45, d=.08, a=.6)
    L.blob(900, hy - 40, 460, 330, r=.4, a=.6); L.halo(910, hy - 90, 560, (1, .80, .52), .9)
    L.form.drawRect(skia.Rect.MakeLTRB(-500, hy, 1600, 2500), grad((0, hy), (0, 1950), (.34, .02, .10), (.02, .42, .30))); L.ink.drawLine(-500, hy, 1600, hy, pen(1.8, .6))
def cast(L, x, y, h, skx, sy, pose, tone, a=1, flip=1, kind='her'):
    """a long shadow: the same body laid on the ground"""
    L.save(); L.translate(x, y); m = skia.Matrix(); m.setSkew(skx, 0)
    for c in L.all: c.concat(m); c.scale(1, sy)
    figure(L, kind, 0, 0, h, flip, pose, tone=tone, flat=True, ink=0, shadow=0, dens=a); L.restore()
def look_back(L, u):
    L.camera(2.4 * pendulum(L.b, 8), 1.02 + .02 * u, 560, 960); dusk(L)
    st = u if u < 1.6 else 1.6 + .4 * smooth(u, 1.6, 2.1); x = 620 + 50 * st; p = walk(st, .9); tn = lerp(1, -1, smooth(u, 1.75, 2.1))
    p = mix(p, 'back', smooth(u, 1.6, 2.2))
    n = 1 + sum(u > q for q in (1.95, 2.45, 2.95, 3.2, 3.45, 3.7))
    for i in range(n - 1, -1, -1):
        q = smooth(u, (0, 1.95, 2.45, 2.95, 3.2, 3.45, 3.7)[i] - .02, (0, 1.95, 2.45, 2.95, 3.2, 3.45, 3.7)[i] + .5) if i else 1
        cast(L, x - 8, 1640, 900, .95 + .30 * i * (1 if i % 2 else -1) * q, .95 - .05 * i, p if i == 0 else mix(p, ['reach', 'run', 'guard', 'offer', 'lunge', 'recoil'][i - 1], q), (.10, .30, .62), 1 if i == 0 else .95, kind='her' if i % 2 == 0 else 'him')
    jb = figure(L, 'him', 95, 1140, 220, 1, 'stand', shadow=.4)
    ja = figure(L, 'her', x, 1640, 960, 1, p, turnhead=tn if abs(tn) > .12 else .12, wind=40, shadow=.4)
    L.thread = hang(ja['handB'], jb['handF'], 120, 22, L.t)
def army(L, u):
    sh = 9 * pulse(L.b, 6) * math.sin(L.t * 60); L.camera(3.4 * pendulum(L.b, 4), 1.04 + .03 * u, 560 + sh, 980); dusk(L, 900); cloud(L, 61, 8, (-300, 200, 500, 1000), b=.40, d=.20, a=.75)
    g = rng(77); poses = ['run', 'lunge', 'reach', 'run', 'guard', 'offer']
    for row in range(6):
        y = 1010 + row * 118; h = 330 + row * 105; n = 8 - row // 2; adv = u * (22 + 9 * row)
        for i in range(n):
            x = -260 + i * (820 / n) * (1 + .06 * row) + g.uniform(-24, 24) + adv - row * 16; ap = smooth(u, -.6 + .22 * (5 - row), .2 + .22 * (5 - row))
            if ap <= 0 or x > 330 + 150 * (1 - row / 6) + adv: continue
            k = poses[(i * 5 + row * 3) % 6]; q = mix(k, 'run', .5 + .5 * math.sin(math.pi * (u + i * .37)))
            v = g.uniform(0, 1); tn = (.10 + .20 * v, .46 - .20 * v, .30 + .05 * row)
            J = []
            def lance(tf, tb, hc, i=i):                     # they carry flowers where an army would carry lances
                if i % 3 == 0:
                    e = tf + V(150, -520); L.ink.drawPath(curve([tf + V(-60, 200), tf, e]), pen(5, .75))
                    for z in range(6): p, _ = petal(float(e[0]), float(e[1]), z * 60 + 15, 95, 60); L.form.drawPath(p, fill(.6, .35, .1)); L.ink.drawPath(p, pen(3.4, .6))
            figure(L, 'her' if (i + row) % 2 else 'him', x, y - 16 * abs(math.sin(math.pi * (u + i * .37))), h, 1, q, tone=tn, flat=True, ink=.55, shadow=.25, dens=ap, wind=34, extra=lance)
    jb = figure(L, 'him', 330 + 20 * u, 1660, 860, 1, mix('run', 'reach', .5 + .4 * math.sin(math.pi * u)), wind=46, shadow=.4)
    ja = figure(L, 'her', 800 + 22 * u, 1760, 960, 1, mix('run', walk(u * 2, 1.5, 14), .5 + .5 * math.sin(math.pi * u * 2)), turnhead=-1 if (u % 2) < 1.2 else 1, wind=70, shadow=.45)
    loose_petals(L, 12, 22, 500, 900, 900, u * BEAT + 1.2, c=(.5, .3, .08), size=30, vy=120)
    L.thread = hang(ja['handB'], jb['handF'], 40, 16, L.t); L.jolt = 1.8

# ================================================================= FINAL CHORUS
def mirror_split(L, u):
    """top: the two of them; bottom: their reflection, colours exchanged"""
    hy = 960; v = .16 + .05 * u; ang = 3.5 * pendulum(L.b, 4)
    ks = ['reach', 'spin', 'arch', 'lunge', 'spin', 'reach']; xs = [(300, 780), (330, 750), (270, 810), (380, 700), (330, 750), (400, 680)]
    out = []
    for flip in (0, 1):
        L.save(); L.rotate(ang, 540, hy); L.clip(poly([(-500, -1400), (1600, -1400), (1600, hy - 5), (-500, hy - 5)]) if not flip else poly([(-500, hy + 5), (1600, hy + 5), (1600, 3300), (-500, 3300)]))
        L.translate(0, hy); L.scale(1, -1 if flip else 1); L.translate(0, -hy)
        L.hband(-300, -300, 1380, hy + 20, *(((.62, .10, 0), (.10, .62, 0)) if not flip else ((.10, .66, .05), (.66, .10, .05)))); L.blob(540, 500, 300, 520, .4, .4, 0, .4)
        sq = 6 * math.sin(L.t * 3) * flip
        a = 'her' if not flip else 'him'; b = 'him' if not flip else 'her'; w = step_ease(u, .6)
        xa, xb = [float(np.interp(w, np.arange(6) - 1, [q[k] for q in xs])) for k in (0, 1)]; kk = [(i - 1, p) for i, p in enumerate(ks)]
        out.append((figure(L, a, xa + sq, hy - 12, 800, 1, K(u, kk), vio=v, wind=36), figure(L, b, xb - sq, hy - 12, 800, -1, K(u, kk), vio=v, wind=36)))
        if flip:
            for i in range(9): y = hy - 40 - i * i * 9; L.ink.drawPath(curve([(80 + 60 * math.sin(i * 2 + L.t), y), (430, y + 7 * math.sin(L.t * 2 + i)), (960 + 40 * math.sin(i + L.t), y)]), pen(1.5, .4))
        L.restore()
    a, b = out[0][0]['handF'], out[0][1]['handF']; c, d = out[1][0]['handF'], out[1][1]['handF']
    L.thread = through(a, ((a[0] + b[0]) / 2, a[1] + 60), b, (b[0] + 130, 700), (b[0] + 110, 1200), d, ((c[0] + d[0]) / 2, d[1] - 60), c); L.jolt = 1.6
def twin_flower(L, u):
    L.camera(4 * pendulum(L.b, 4, .25), 1.02 + .02 * u, 540, 960); warm_cold(L, .5, .5); L.blob(540, 960, 520, 820, .5, .5, 0, .7)
    bl = .30 + .70 * ease_out((u + .3) / 2.6); pu = pulse(L.b); ends = []
    for m in (0, 1):
        L.save(); L.rotate(180 * m, 540, 960)
        ends.append(figure(L, 'him' if m else 'her', 225, 640, 520, 1, mix('reach', 'spin', .5 + .5 * math.sin(math.pi * u)), vio=.45, shadow=0, wind=40, ground=False)); L.restore()
    for ring, (n, ln) in enumerate(((14, 560), (12, 440), (10, 320), (7, 200))):
        for i in range(n):
            a = 360 * i / n + ring * 13 + (6 if ring % 2 else -6) * u; k = clamp(bl * 1.25 - ring * .02) * (1 + .05 * pu)
            p, tip = petal(540, 960, a, ln * k, ln * .5 * k, .12 * math.sin(i)); s = math.cos(math.radians(a - 90 - 180)); w = .5 + .5 * s; m = 1 - abs(s)
            R, B = clamp(w + .55 * m), clamp(1 - w + .55 * m)
            L.form.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(540, 960), ln * k, [col(.95, .95, .10).toColor(), col(R * .62, B * .62).toColor(), col(R * .9, B * .9, .02).toColor()], [0, .6, 1]))); L.ink.drawPath(p, pen(2, .7)); L.ink.drawLine(540, 960, *map(float, tip), pen(1.1, .3))
    L.halo(540, 960, 210, PAL_V, .5 + .4 * pu); a, b = ends[0]['handF'], ends[1]['handF']
    sp = [(540 + (70 + 46 * j) * math.cos(j * .9 + u * .5), 960 + (70 + 46 * j) * math.sin(j * .9 + u * .5)) for j in range(5, -1, -1)]
    L.thread = through(a, *[L.pt(*q) for q in sp[2:]], *[L.pt(1080 - x, 1920 - y) for x, y in sp[2:][::-1]], b); L.jolt = 1.4
def spiral_dance(L, u):
    L.camera(4.6 * pendulum(L.b, 4), 1.0 + .012 * u, 540, 960); m = smooth(u, 0, 8); warm_cold(L, .55, .55, 540); L.blob(540, 900, 620, 1000, .55, .55, 0, .35 + .55 * m); L.warp = 48
    L.band(-300, 1620, 1380, 2300, (.10, .10, .04), (.42, .42, .10)); i = math.floor(u + 1e-4); splash(L, 540, 850, 90 + i, clamp(u - i), r=.6, b=.6, size=520)
    H_ = ['reach', 'lunge', 'recoil', 'spin', 'arch', 'pull', 'sweep', 'spin', 'embrace', 'embrace']; M_ = ['reach', 'recoil', 'lunge', 'arch', 'spin', 'pull', 'lunge', 'spin', 'embrace', 'embrace']
    X = [(300, 780), (380, 790), (260, 690), (410, 660), (650, 420), (870, 230), (700, 400), (420, 660), (400, 690), (400, 690)]
    ja, jb = duet(L, u, H_, M_, X, vio=.40 + .35 * m, wind=60); a, b = np.array(ja['handF']), np.array(jb['handF'])
    # the thread winds round them both
    n_ = 90; q_ = np.linspace(0, 1, n_); ta = math.pi if a[0] < b[0] else 0.; an = ta + 5 * math.pi * q_ + u * .15; rr = 330 - 70 * m
    ring = np.stack([540 + rr * np.cos(an), 860 + 520 * np.sin(np.pi * q_) ** 1.0 * q_ ** .3 + 95 * np.sin(an)], 1); w_ = np.clip(np.minimum(q_, 1 - q_) / .22, 0, 1); w_ = (w_ * w_ * (3 - 2 * w_))[:, None]
    L.thread = resample((a[None] * (1 - q_[:, None]) + b[None] * q_[:, None]) * (1 - w_) + ring * w_, 150); L.jolt = 1.2
def two_faces(L, u):
    L.camera(2.6 * pendulum(L.b, 4), 1.0 + .02 * u, 540, 900); L.warp = 50; warm_cold(L, .55, .55); L.blob(540, 800, 420, 900, .6, .6, 0, .75)
    g = lerp(150, 26, (smooth(u, .6, 1) + smooth(u, 1.6, 2) + smooth(u, 2.6, 3)) / 3); v = .45 + .10 * u; o = smooth(u, 1.75, 2.05)
    L.halo(540, 830, 380, PAL_V, .5 + .4 * pulse(L.b)); motes(L, 71, 26, (300, 200, 780, 1500), PAL_V, .8, 5)
    ja = profile(L, 'her', 540 - g / 2 - 400, 700, 850, 1, vio=v, eye=1 - o, wind=44, tilt=3); jb = profile(L, 'him', 540 + g / 2 + 400, 690, 850, -1, vio=v, eye=1 - o, tilt=3)
    a, b = ja['chest'], jb['chest']; L.thread = through((-60, 1330), (a[0], 1400), (400, 1560), (540, 1590 + 14 * math.sin(L.t * 3)), (680, 1560), (b[0], 1400), (1140, 1330)); L.jolt = 1.5
def tighten(L, u):
    L.camera(2.2 * pendulum(L.b, 4), 1.0 + .03 * u, 540, 960); L.warp = 60; L.hband(-300, -300, 1380, 2300, (.60, .12, .02), (.12, .62, .06)); cloud(L, 81, 8, (150, 0, 930, 1920), r=.45, b=.45, a=.7); i = math.floor(u + 1e-4); splash(L, 540, 960, 95 + i, clamp(u - i), r=.7, b=.7, size=560)
    tr = 4 * math.sin(L.t * 47) * (.3 + .25 * u); sp = 96 + 24 * step_ease(u, .5); v = .30 + .06 * u; sw = 14 * math.sin(math.pi * u); g = rng(8)
    L.halo(540, 960, 430, (1, .85, .9), .55 + .4 * pulse(L.b)); rays(L, 540, 960, 30, 620, 16, (1, .85, 1), .30 * pulse(L.b, 3), u * .2)
    ja = figure(L, 'her', 540 - sp - 1090, 3290 + sw, 3200, 1, dict(POSES['reach'], lean=-4), handF=(540 - sp - 150, 975 + tr), shadow=0, vio=v, arm_only=True); jb = figure(L, 'him', 540 + sp + 1110, 3380 - sw, 3300, -1, dict(POSES['reach'], lean=-4), handF=(540 + sp + 165, 965 - tr), shadow=0, vio=v, arm_only=True)
    a, b = np.array(ja['handF']), np.array(jb['handF']); wa, wb = np.array(ja['wrist']), np.array(jb['wrist'])
    for q in range(12):                                     # fibres fray, the core holds
        k = g.uniform(.12, .88); p0 = a + (b - a) * k; ln = g.uniform(18, 60) * (.4 + .22 * u); an = g.uniform(-1.2, 1.2) + (math.pi if g.random() < .5 else 0)
        x, y = float(p0[0]), float(p0[1]); L.form.save(); L.form.resetMatrix(); L.form.drawPath(curve([(x, y), (x + ln * .5 * math.cos(an), y + ln * .5 * math.sin(an) - 6), (x + ln * math.cos(an), y + ln * math.sin(an) * 1.4)]), stroke(2.2, 1, 0, .1)); L.form.restore()
    def wrap(w, h, s):                                      # wound three times round each hand
        d = (h - w) / np.hypot(*(h - w)); n = np.array([-d[1], d[0]]) * s; o = []
        for j, (z, k) in enumerate(((-.02, 46), (.10, -50), (.20, 50), (.30, -52), (.40, 50), (.50, -48))): o.append(tuple(w + (h - w) * z + n * k))
        return o
    L.thread = resample(np.vstack([spline([tuple(wa + (-90, 260)), tuple(wa + (-40, 110))] + wrap(wa, a, 1) + [tuple(a)], 8), spline([tuple(b)] + wrap(wb, b, -1)[::-1] + [tuple(wb + (40, 110)), tuple(wb + (90, 260))], 8)]), 170); L.jolt = 2.6; L.thread_w = 1.5
def pull_apart(L, u):
    L.camera(2.0 * pendulum(L.b, 4), 1.0 + .015 * u, 540, 960); L.warp = 60; L.night = .0; L.band(-300, -300, 1380, 2300, (.42, .42, 0), (.62, .62, .05)); warm_cold(L, .36, .36); i = math.floor(u + 1e-4); f = clamp(u - i)
    splash(L, 540, 880, 110 + i, f, r=.8, b=.8, size=640, n=15); L.halo(540, 880, 260 + 420 * pulse(L.b, 3), PAL_V, .8); rays(L, 540, 880, 60, 900, 18, (1, .85, 1), .30 * pulse(L.b, 3), u * .3)
    e = .5 - .5 * math.cos(math.pi * u); ja = figure(L, 'her', 290 - 40 * e, 1640, 1080, 1, dict(mix('pull', 'recoil', .4 * e), armB=(-70 - 14 * e, 16)), vio=.8, wind=-50, handF=(392 - 26 * e, 905)); jb = figure(L, 'him', 805 + 36 * e, 1660, 1130, -1, dict(mix('pull', 'recoil', .4 * e), armB=(-70 - 14 * e, 16)), vio=.8, wind=-50, handF=(698 + 26 * e, 900))
    L.thread = hang(ja['handF'], jb['handF'], 4, 0, L.t); L.jolt = 3.0; L.thread_w = 1.4
def embrace(L, u):
    L.camera(2.4 * pendulum(L.b, 8), 1.0 + .03 * u, 540, 860); L.warp = 60; L.night = smooth(u, 0, 2.2); k = smooth(u, -.4, 1.0)
    L.band(-300, -300, 1380, 2300, (.46 - .32 * L.night, .46 - .32 * L.night, .05), (.40 - .3 * L.night, .40 - .3 * L.night, .05)); cloud(L, 91, 12, (-100, 0, 1180, 1920), r=.5, b=.5, a=.7 - .25 * L.night); splash(L, 540, 800, 130, clamp(u / 2), r=.9, b=.9, size=800, n=18)
    pu = pulse(L.b); L.halo(540, 700, 560 + 80 * pu, PAL_V, .45 + .25 * pu); rays(L, 540, 700, 120, 1000, 20, (1, .8, 1), .12 + .12 * pu, u * .12); motes(L, 92, 60, (0, 0, 1080, 1920), (1, .8, 1), 1, 6, 50)
    d = lerp(330, 178, k); ja = figure(L, 'her', 540 - d, 1720, 1240, 1, mix('reach', 'embrace', k), vio=.95, wind=44, handF=(lerp(480, 640, k), 900)); jb = figure(L, 'him', 540 + d, 1735, 1290, -1, mix('reach', 'embrace', k), vio=.95, wind=44, handF=(lerp(600, 440, k), 960))
    a, b = ja['handF'], jb['handF']; c = L.pt(540, 1180); L.thread = through(a, (c[0] + 215, c[1] - 190), (c[0] + 150, c[1] - 60), (c[0] - 60, c[1] + 10), (c[0] - 235, c[1] + 40), (c[0] - 60, c[1] + 120), (c[0] + 235, c[1] + 90), (c[0] + 60, c[1] - 10), (c[0] - 170, c[1] - 80), (c[0] - 215, c[1] - 170), b)

# ================================================================= OUTRO
def outro(L, u):
    L.camera(1.8 * pendulum(L.b, 8) * (1 - .6 * smooth(u, 4, 8)), 1.08 - .012 * u, 540, 960); L.night = 1; L.warp = 50; dm = 1 - .35 * smooth(u, 0, 5)
    cloud(L, 101, 7, (-100, 500, 500, 1900), r=.42 * dm, b=.20 * dm, a=.8, size=(260, 520)); cloud(L, 102, 7, (580, 500, 1180, 1900), b=.42 * dm, r=.20 * dm, a=.8, size=(260, 520)); L.halo(540, 820, 620, PAL_V, .20 + .14 * pulse(L.b))
    br = 5 * math.sin(L.t * 1.9); hd = lerp(4, 13, smooth(u, 1, 4))
    ja = figure(L, 'her', 462, 1690 + br * .3, 1120, -1, dict(POSES['back'], lean=-4 + br * .1, head=hd - 14, armB=(-34, 6)), vio=.5, wind=-22 + 6 * math.sin(L.t * 1.4), shadow=.4); jb = figure(L, 'him', 622, 1700 - br * .3, 1165, 1, dict(POSES['back'], lean=-4 - br * .1, head=hd - 14, armB=(-34, 6)), vio=.5, wind=-14 + 6 * math.sin(L.t * 1.2), shadow=.4)
    loose_petals(L, 15, 18, 540, 260, 1000, u * BEAT + .6, c=(.55, .45, 0), size=30, vy=210); motes(L, 103, 26, (0, 200, 1080, 1800), PAL_V, .6, 4)
    a, b = ja['handF'], jb['handF']; c, d = ja['handB'], jb['handB']; L.fade = smooth(u, 4.6, 7.0); L.thread_a = lerp(1, .42, smooth(u, 6.6, 8.0))
    L.thread = hang(a, b, 210 + 3 * br, 10 * (1 - smooth(u, 3, 7)), L.t)

# ================================================================= TIMELINE (bars)
SHOTS = [  # start bar, scene, transition into it, length in beats
 (0, intro, None, 0), (3, crossing_wide, 'bleed_light', 1.2), (4, crossing_close, 'cut', 0), (5, gift_scene, 'swing', 1.0), (7, calendar, 'bleed', 1.0),
 (8, rewind_a, 'tear', 1.3), (8.5, rewind_b, 'shake', .5), (9, table_wide, 'swing-', 1.0), (10, table_close, 'cut', 0), (11, chess_wide, 'bleed_cold', 1.0), (12, chess_close, 'cut', 0),
 (13, split_dance, 'shake', .9), (14, dance, 'swing', .8), (15, split_faces, 'cut', 0), (16, coin_scene, 'swing-', .8),
 (17, letters_wide, 'bleed', 1.2), (18, letters_reach, 'cut', 0), (19, touch, 'shake', .6), (20, bleed, 'bleed', 1.0),
 (21, look_back, 'tear', 1.2), (22, army, 'shake', .7),
 (23, mirror_split, 'swing', .8), (24, twin_flower, 'bleed', .9), (25, spiral_dance, 'swing-', .8), (27, two_faces, 'cut', 0), (28, tighten, 'shake', .8), (29, pull_apart, 'cut', 0), (30, embrace, 'bleed', 1.0),
 (31, outro, 'swing', 1.1)]
SECTIONS = [(0, 'intro'), (3, 'verse1'), (11, 'pre1'), (13, 'chorus'), (17, 'verse2'), (21, 'pre2'), (23, 'final'), (31, 'outro')]
