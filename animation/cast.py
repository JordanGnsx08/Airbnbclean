"""Recurring characters and props."""
from engine import *


def sink(D, cx, cy, w, water=0., trem=0., glow=0., crack=0., drip=None, tap=True, swirl=0., key='sink'):
    """The white porcelain heart: fat rim, hollow basin, drain, little tap in the notch."""
    D.key(key)
    r = D.rnd(key + 'tr', True)
    if trem:
        cx += r.normal(0, trem)
        cy += r.normal(0, trem)
    if glow > 0:
        D.glow(cx, cy, w * (1.0 + 1.0 * glow), GOLD, .95 * glow)
    k = clamp(w * D.scale / 260, .30, 1.6)       # line weight follows the size of the drawing
    u = D.u()
    out = heart(cx, cy, w)
    small = w * D.scale < 110
    if small:      # keep it blunt and readable when tiny: white rim, blue-grey hollow, a dot
        D.fill(out, PORC, sp=6, w=8, knock=0, under=PORC, pencil=0, amp=.8)
        inn = heart(cx, cy + w * .02, w * .60)
        D.fill(inn, mix((206, 216, 226), GOLD, .75 * glow), sp=6, w=7, knock=.2, pencil=.0, amp=.7)
        if water > 0:
            D.fill(heart(cx, cy + w * .02 + w * .1 * (1 - water), w * .6 * (.6 + .4 * water)), BLUED, sp=6, w=7, pencil=0, amp=.7)
        D.line(out, INK, 4.6, closed=True, passes=2, amp=.9)
        D.line(inn, GREYD, 2.6, closed=True, passes=1, amp=.7)
        D.fill(ell(cx, cy + w * .13, w * .045), INK, amp=.2, sp=5, w=6, pencil=0)
        return
    D.fill(out, PORC, sp=12, w=16, knock=0, under=PORC, pencil=.05, angle=-50, shade=(50, .16))
    inn = heart(cx, cy + w * .035, w * .70)
    base = mix((222, 229, 235), GOLDL, .8 * glow)
    D.fill(inn, base, sp=11, w=13, knock=.3, pencil=.12, angle=-48, shade=(-120, .42))
    drain = (cx, cy + w * .20)
    if water > 0:
        P = to_path([inn])
        D.c.save()
        D.c.clipPath(P, skia.ClipOp.kIntersect, True)
        top = cy + w * (.40 - .78 * water)
        x = np.linspace(cx - w * .5, cx + w * .5, 26)
        ph = D.frame * .9
        y = top + np.sin(np.linspace(0, 9, 26) + ph) * w * .012 * (1 + trem * .4)
        body = np.vstack([np.column_stack([x, y]), [[cx + w * .5, cy + w * .6], [cx - w * .5, cy + w * .6]]])
        D.fill(dense(body, True), mix(BLUE, BLUED, .45), sp=10, w=13, angle=8)
        D.line(np.column_stack([x, y]), PORC, 7, passes=1, alpha=.9)
        D.c.restore()
    # drain
    al = 1 - .65 * clamp(water * 1.5)
    D.fill(ell(*drain, w * .060, w * .052), GREYD, amp=.6, sp=6, w=7, alpha=al, pencil=0)
    D.line(ell(*drain, w * .062, w * .054), INK, 5 * k, closed=True, alpha=.85 * al)
    D.dash([(drain[0] - w * .03, drain[1], drain[0] + w * .03, drain[1]), (drain[0], drain[1] - w * .028, drain[0], drain[1] + w * .028)], INK, 4 * k, al)
    D.line(inn, GREYD, 5 * k, closed=True, alpha=.8)
    D.line(out, INK, 9 * k, closed=True)
    # shine on the rim
    D.line(heart(cx, cy, w * .86)[int(.60 * len(out)):int(.70 * len(out))], PORC, 13 * k, passes=1, alpha=.9, grain='soft')
    if crack:
        r2 = D.rnd('crk')
        pts = [(cx + w * .12, cy - w * .44)]
        for i in range(int(6 * crack) + 1):
            pts.append((pts[-1][0] + w * r2.uniform(-.09, .06), pts[-1][1] + w * .07))
        D.line(dense(pts), INK, 4 * k, amp=.5)
    if tap:
        tx, ty = cx, cy - w * .30
        t = w * .055
        D.shape(rrect(tx - t * 1.5, ty - t * .7, tx + t * 1.5, ty + t * .5, t * .5), PORC, INK, 6 * k, sp=6, w=8, knock=0, pencil=.1)
        neck = spline([(tx, ty - t * .3), (tx, ty - t * 2.7), (tx + t * .3, ty - t * 3.5), (tx + t * 1.3, ty - t * 3.7), (tx + t * 2.0, ty - t * 2.9), (tx + t * 2.05, ty - t * 2.0)])
        neck[:, 0] -= t * .9
        D.limb(neck, t * .95, PORC, INK, 6 * k, knock=0, pencil=.1, sp=6, w=8)
        for s in (-1, 1):
            D.shape(ell(tx + s * t * 2.5, ty - t * .3, t * .75, t * .5), PORC, INK, 5 * k, sp=6, w=7, knock=0, pencil=.1)
        if drip is not None and drip < 1.3:
            y0 = ty - t * 1.6
            if drip < 1:
                y = y0 + (drain[1] - y0) * drip ** 2
                r = t * (.45 + .25 * min(1, drip * 4))
                D.shape(spline([(tx + t * 1.1, y - r * 1.7), (tx + t * 1.1 + r, y + r * .2), (tx + t * 1.1, y + r), (tx + t * 1.1 - r, y + r * .2)], True), BLUE, BLUED, 5, sp=6, w=7, amp=.5)
            else:
                q = (drip - 1) / .3
                D.line(ell(drain[0] + t * .6, drain[1], w * (.06 + .11 * q), w * (.03 + .06 * q)), BLUED, 5, closed=True, passes=1, alpha=.8 * (1 - q))


def face(D, *a, **k):
    """Expression stays readable even when everything else gets scratchy."""
    T, D.T = D.T, min(D.T, .3)
    _face(D, *a, **k)
    D.T = T


def _face(D, cx, cy, r, eyes='dot', mouth='flat', look=(0, 0), lw=5., ink=INK, brow=0., key='face'):
    D.key(key)
    ex, ey = r * .36, r * .10
    lx, ly = look[0] * r * .12, look[1] * r * .12
    if eyes == 'dot' and D.frame % 41 in (0, 1):
        eyes = 'blink'
    for s in (-1, 1):
        x, y = cx + s * ex + lx, cy + ey + ly
        if eyes == 'closed':
            D.line(spline([(x - r * .15, y - r * .02), (x, y + r * .08), (x + r * .15, y - r * .02)]), ink, lw, amp=.5)
        elif eyes == 'blink':
            D.line(dense([(x - r * .12, y), (x + r * .12, y)]), ink, lw, amp=.4)
        elif eyes == 'wide':
            D.shape(ell(cx + s * ex, y, r * .185, r * .21), PORC, ink, lw * .7, knock=0, sp=6, w=7, pencil=0, amp=.5)
            D.fill(ell(x + lx * .5, y + ly * .5, r * .075), ink, sp=4, w=6, knock=0, amp=.3, pencil=0)
        else:
            D.fill(ell(x, y, r * .092, r * .115), ink, sp=4, w=6, knock=0, amp=.4, pencil=0)
        if brow:
            bx, by = cx + s * ex + lx, cy - r * .20 + ly
            D.line(dense([(bx - s * r * .14, by - brow * r * .12), (bx + s * r * .14, by + brow * r * .06)]), ink, lw * .8, amp=.4)
    mx, my = cx + lx * 1.2, cy + r * .50 + ly
    if mouth == 'smile':
        D.line(spline([(mx - r * .22, my - r * .05), (mx, my + r * .08), (mx + r * .22, my - r * .05)]), ink, lw, amp=.5)
    elif mouth == 'sad':
        D.line(spline([(mx - r * .17, my + r * .07), (mx, my - r * .03), (mx + r * .17, my + r * .07)]), ink, lw, amp=.5)
    elif mouth == 'flat':
        D.line(dense([(mx - r * .15, my), (mx + r * .15, my + r * .02)], step=4), ink, lw * 1.15, amp=.5)
    elif mouth == 'o':
        D.shape(ell(mx, my + r * .02, r * .09, r * .11), INK, ink, lw * .7, sp=4, w=6, amp=.4)
    elif mouth == 'wave':
        x = np.linspace(-1, 1, 18)
        D.line(np.column_stack([mx + x * r * .2, my + np.sin(x * 7) * r * .035]), ink, lw, amp=.4)


def hair(D, cx, cy, r, key='hair'):
    D.key(key)
    cap = spline([(cx - r * 1.03, cy - r * .02), (cx - r * .98, cy - r * .55), (cx - r * .5, cy - r * 1.03), (cx + r * .1, cy - r * 1.14),
                  (cx + r * .66, cy - r * .92), (cx + r * 1.02, cy - r * .42), (cx + r * 1.03, cy - r * .02), (cx + r * .74, cy - r * .42),
                  (cx + r * .46, cy - r * .36), (cx + r * .2, cy - r * .52), (cx - r * .12, cy - r * .36), (cx - r * .42, cy - r * .50), (cx - r * .76, cy - r * .32)], True, 6)
    D.fill(cap, (112, 104, 98), sp=7, w=8, angle=-70, pencil=.6, knock=.35)
    D.line(cap, INK, 5, closed=True, alpha=.7)
    for i, (a, L) in enumerate(((-108, .36), (-92, .46), (-76, .34))):
        x0, y0 = cx + math.cos(math.radians(a)) * r * 1.05, cy + math.sin(math.radians(a)) * r * 1.05
        D.line(curve((x0, y0), (x0 + math.cos(math.radians(a + 14)) * r * L, y0 + math.sin(math.radians(a + 14)) * r * L), r * .08), INK, 5.5, passes=2, amp=.8)


def stripes(D, body, y0, y1, n, x0, x1, c0=BLUEM, c1=MUST, **kw):
    """Two-house sweater: his mother's blue, his father's mustard."""
    D.fill(body, c0, **kw)
    D.c.save()
    D.c.clipPath(to_path([body]), skia.ClipOp.kIntersect, True)
    h = (y1 - y0) / (2 * n)
    for i in range(n):
        y = y0 + h * (2 * i + 1)
        D.fill(rect(x0 - 20, y, x1 + 20, y + h), c1, angle=6, **kw)
    D.c.restore()


def backpack(D, x, y, w, rot=0, col=BLUED, key='pack', straps=True, sag=0.):
    """Tiny backpack, centred on x,y; w wide."""
    D.push(x, y, 1, rot)
    D.key(key)
    h = w * 1.12
    if straps:
        for s in (-1, 1):
            D.limb(spline([(s * w * .28, -h * .42), (s * w * (.72 + sag), -h * .05), (s * w * .36, h * .44)]), w * .10, MUST, sp=7, w=8, lw=4.5)
    D.line(spline([(-w * .13, -h * .48), (-w * .1, -h * .66), (w * .1, -h * .66), (w * .13, -h * .48)]), INK, 8)
    D.shape(rrect(-w / 2, -h / 2, w / 2, h / 2, w * .24), col, angle=-60, shade=(60, .3))
    D.shape(rrect(-w * .52, -h * .52, w * .52, -h * .06, w * .2), mix(col, BLUE, .55), angle=-35)
    D.shape(rrect(-w * .34, h * .08, w * .34, h * .40, w * .08), MUST, sp=8, w=10)
    D.shape(rrect(-w * .07, -h * .14, w * .07, h * .04, w * .03), PORC, sp=6, w=7, knock=0)
    D.pop()


def headphones(D, cx, cy, r, on=1., key='phones'):
    """on: 0 = held above the head, 1 = on."""
    D.key(key)
    y = cy - (1 - on) * r * 1.15
    band = ell(cx, y - r * .02, r * 1.16, r * 1.24, 0, 180, 360)
    D.limb(band, r * .20, BLUED, sp=7, w=9)
    for s in (-1, 1):
        D.shape(ell(cx + s * r * 1.08, y + r * .10, r * .30, r * .44), MUST, angle=-60, sp=8, w=10)
        D.shape(ell(cx + s * r * 1.20, y + r * .10, r * .17, r * .28), mix(MUST, PAPER, .5), angle=-60, sp=7, w=8, lw=4.5)


def hand(D, x, y, s, ang=0., kind='open', flip=1, color=PORC, line=INK, key='hand', shadow=.18):
    """A plain cartoon hand; fingers point to -y at ang=0. s = palm width."""
    D.push(x, y, 1, ang, None)
    D.c.scale(flip, 1)
    D.key(key)
    caps = []
    if kind == 'open':
        for dx, L, a in ((-.40, .78, -14), (-.14, .95, -4), (.13, .92, 5), (.38, .72, 15)):
            caps.append(((dx * s, -.30 * s), L * s, a, .25 * s))
        caps.append(((.42 * s, .18 * s), .66 * s, 58, .27 * s))
    elif kind == 'cup':
        for dx, L, a in ((-.40, .55, -34), (-.14, .66, -14), (.13, .66, 8), (.38, .55, 24)):
            caps.append(((dx * s, -.28 * s), L * s, a, .27 * s))
        caps.append(((.42 * s, .15 * s), .62 * s, 62, .28 * s))
    elif kind == 'grip':
        for dx, L, a in ((-.38, .40, -6), (-.13, .48, -2), (.13, .47, 3), (.37, .38, 8)):
            caps.append(((dx * s, -.30 * s), L * s, a, .28 * s))
        caps.append(((.36 * s, .05 * s), .55 * s, 40, .28 * s))
    elif kind == 'point':
        caps.append(((-.22 * s, -.30 * s), 1.05 * s, -2, .27 * s))
        for dx, L in ((.05, .22), (.26, .20), (.42, .16)):
            caps.append(((dx * s, -.30 * s), L * s, 4, .27 * s))
        caps.append(((-.40 * s, .05 * s), .5 * s, -40, .27 * s))
    polys = []
    for (px, py), L, a, w in caps:
        ra = math.radians(a - 90)
        q = np.array([(px, py), (px + math.cos(ra) * L, py + math.sin(ra) * L)])
        e = np.array([math.cos(ra), math.sin(ra)]) * w / 2
        n = np.array([-e[1], e[0]])
        t = np.radians(np.linspace(-90, 90, 8))
        tip = [q[1] - e + e * math.cos(k) + n * math.sin(k) for k in t]
        polys.append(dense(np.vstack([[q[0] - n], tip, [q[0] + n]]), True, 6))
    palm = rrect(-.54 * s, -.44 * s, .54 * s, .50 * s, .36 * s)
    for p in polys + [palm]:
        D.line(p, line, 11, closed=True, passes=2, amp=.8)
    for p in polys + [palm]:
        D.fill(p, color, sp=8, w=11, knock=.1, under=PORC, pencil=0, amp=.6)
    for (px, py), L, a, w in caps[:4]:
        pass
    D.fill(ell(.05 * s, .10 * s, .30 * s, .24 * s), mix(color, GREYD, .25), sp=9, w=8, knock=None, wash=.1, pencil=shadow, alpha=.5, amp=2)
    D.pop()


def arm(D, pts, w, sleeve, hs, ang=None, kind='grip', flip=1, key='arm', cuff=True, skin=PORC, behind=False):
    """Noodle arm: sleeve along pts, hand at the end."""
    p = np.asarray(pts, float)
    e = p[-1] - p[-5]
    a = math.degrees(math.atan2(e[1], e[0])) + 90 if ang is None else ang
    hx, hy = p[-1] + e / (np.hypot(*e) + 1e-6) * hs * .42
    hand(D, hx, hy, hs, a, kind, flip, skin, key=key + 'h')
    D.key(key)
    D.limb(p, w, sleeve, sp=11, w=13)
    if cuff:
        D.limb(p[-4:], w * 1.18, mix(sleeve, PAPER, .55), sp=8, w=9)


def child(D, x, y, s=1., eyes='dot', mouth='flat', look=(0, 0), la=None, ra=None, legs='stand', tilt=0, heartkw=None,
          pack=True, phones=None, brow=0., bob=0., lean=0., key='kid', heartw=74, step=0., hbend=(18, -18)):
    """Origin between the feet. About 400 units tall."""
    D.push(x, y, s, lean)
    D.key(key + 'legs')
    hip = -96
    if legs == 'stand':
        for sd in (-1, 1):
            f = sd * step * 12
            D.limb(np.array([(sd * 24, hip - 6), (sd * 25, hip / 2 - 6), (sd * 26, -14 + min(0, f))]), 25, GREY, sp=7, w=8)
            D.shape(ell(sd * 34, -9 + min(0, f), 27, 13), BLUEN, sp=6, w=7)
    elif legs == 'sit':          # sitting on an edge / the ground, feet to the viewer
        hip = -40                # cross-legged, the way children sit on the floor
        for sd in (-1, 1):
            D.shape(ell(sd * 50, -2, 27, 14, sd * 8), BLUEN, sp=6, w=7)
            D.limb(spline([(-sd * 26, hip + 6), (-sd * 78, -26), (-sd * 60, -8), (sd * 30, -4)]), 27, GREY, sp=7, w=8)
    elif legs == 'dangle':       # on the giant chair
        hip = -60
        for sd in (-1, 1):
            sw = math.sin(D.frame * .5 + sd) * step * 4
            D.limb(np.array([(sd * 22, hip), (sd * 23, hip / 2), (sd * 24 + sw, 0)]), 24, GREY, sp=7, w=8)
            D.shape(ell(sd * 30 + sw, 6, 25, 12), BLUEN, sp=6, w=7)
    top = hip - 122
    cy = top - 72 + bob
    if pack:
        backpack(D, 20, hip - 64, 164, 5, mix(BLUED, INK, .12), key=key + 'bp', straps=False)
    D.key(key + 'body')
    body = spline([(-40, top + 4), (0, top - 5), (40, top + 4), (56, hip - 40), (60, hip + 6), (0, hip + 13), (-60, hip + 6), (-56, hip - 40)], True, 8)
    stripes(D, body, top - 4, hip + 14, 3, -62, 62, sp=8, w=10)
    D.line(body, INK, 6, closed=True)
    if pack:
        for sd in (-1, 1):
            D.limb(spline([(sd * 30, top + 2), (sd * 44, top + 40), (sd * 50, top + 92)]), 11, MUSTD, sp=6, w=7, lw=4)
    hk = dict(heartkw or {})
    hw = hk.pop('w', heartw)
    big = hw > 110
    if not big:
        sink(D, 0, top + 66, hw, key=key + 'heart', **hk)
    D.key(key + 'arms')
    for sd, tgt, bd in ((-1, la, hbend[0]), (1, ra, hbend[1])):
        tgt = (sd * 70, hip + 10) if tgt is None else tgt
        c = curve((sd * 46, top + 22), tgt, bd)
        D.shape(ell(tgt[0], tgt[1], 16, 16), PORC, INK, 5, sp=6, w=8, knock=0, pencil=0)
        D.limb(c, 25, BLUEM if sd < 0 else MUST, sp=7, w=8)
    D.push(0, top, 1, tilt)
    D.key(key + 'head')
    hy = cy - top
    r = 88
    D.shape(ell(0, hy, r * 1.03, r * .97), PORC, INK, 7, sp=12, w=14, knock=.0, under=PORC, pencil=.05, shade=(60, .10))
    for sd in (-1, 1):
        D.shape(ell(sd * r * 1.02, hy + r * .12, r * .13, r * .18), PORC, INK, 5, sp=6, w=7, knock=0, pencil=0)
    hair(D, 0, hy, r, key + 'hair')
    face(D, 0, hy, r, eyes, mouth, look, 5.5, key=key + 'face', brow=brow)
    if phones is not None:
        headphones(D, 0, hy, r, phones)
    D.pop()
    if big:
        sink(D, 0, top + 72 + (hw - 110) * .38, hw, key=key + 'heart', **hk)
    D.pop()
    return top


def bagchild(D, x, y, s=1., rot=0., eyes='dot', mouth='flat', look=(0, 0), sq=0., swing=0., heartkw=None, key='bag'):
    """The child as a backpack. Origin = centre; about 260 wide."""
    D.push(x, y, 1, rot, s * (1 + sq), s * (1 - sq))
    D.key(key)
    for sd in (-1, 1):   # dangling legs and arms
        D.limb(spline([(sd * 45, 120), (sd * 48 + swing * .5, 160), (sd * 50 + swing, 198)]), 25, GREY, sp=7, w=8)
        D.shape(ell(sd * 57 + swing, 206, 27, 14), BLUEN, sp=6, w=7)
        D.limb(spline([(sd * 118, 10), (sd * 146, 50), (sd * 142 + swing * .6, 92)]), 24, BLUEM if sd < 0 else MUST, sp=7, w=8)
        D.shape(ell(sd * 142 + swing * .6, 100, 15), PORC, sp=6, w=7, knock=0, pencil=0)
    D.limb(spline([(-34, -138), (-28, -178), (28, -178), (34, -138)]), 17, MUST, sp=6, w=7)
    D.shape(rrect(-125, -140, 125, 135, 62), BLUED, angle=-60, shade=(60, .3))
    D.shape(rrect(-131, -146, 131, 14, 58), PORC, sp=12, w=14, knock=0, under=PORC, pencil=.05)
    # hair falling over the flap
    cap = spline([(-131, -62), (-124, -120), (-60, -156), (30, -158), (112, -130), (131, -62), (92, -100), (58, -92), (24, -112), (-14, -92), (-50, -108), (-92, -88)], True, 6)
    D.fill(cap, (112, 104, 98), sp=7, w=8, angle=-70, pencil=.6, knock=.35)
    D.line(cap, INK, 5, closed=True, alpha=.7)
    face(D, 0, -62, 92, eyes, mouth, look, 5.5, key=key + 'f')
    D.key(key + 'pocket')
    D.shape(rrect(-86, 30, 86, 122, 22), MUST, sp=9, w=11)
    sink(D, 0, 76, 78, key=key + 'h', **(heartkw or {}))
    D.pop()


def house(D, x, y, w, col, roof, key='house', door=True, lit=0., lean=0., win=2):
    """Origin bottom centre."""
    D.push(x, y, 1, lean)
    D.key(key)
    h = w * .72
    D.shape(poly((-w * .5, 0), (-w * .48, -h), (w * .48, -h), (w * .5, 0)), mix(col, PAPER, .35), lw=8, sp=13, w=16)
    D.shape(poly((w * .22, -h * 1.12), (w * .22, -h * 1.62), (w * .34, -h * 1.62), (w * .34, -h * 1.1)), GREY, lw=6)
    D.shape(poly((-w * .60, -h * .98), (0, -h * 1.72), (w * .60, -h * .98)), roof, lw=8, sp=13, w=16, angle=-20)
    xs = (-.29, .29) if win == 2 else (0,)
    for i, k in enumerate(xs):
        a, b = w * (k - .11), w * (k + .11)
        D.shape(rect(a, -h * .82, b, -h * .50), mix(PORC, GOLDL, lit), lw=6, sp=8, w=10, knock=.1)
        D.line(dense([((a + b) / 2, -h * .82), ((a + b) / 2, -h * .50)]), INK, 5)
        D.line(dense([(a, -h * .66), (b, -h * .66)]), INK, 5)
    if door:
        D.shape(poly((-w * .10, 0), (-w * .10, -h * .42), (w * .10, -h * .42), (w * .10, 0)), roof, lw=6, sp=9, w=10, angle=-85)
        D.fill(ell(w * .06, -h * .2, w * .016), INK, sp=4, w=5)
    D.pop()


def paper_sheet(D, x, y, w, rot=0, key='sheet', seal=True, col=PORC, crumple=0., sk=1.):
    """A legal document: wavy scribbles, no readable words, a seal."""
    D.push(x, y, 1, rot, 1, sk)
    D.key(key)
    h = w * 1.36
    D.shape(poly((-w / 2, -h / 2), (w * .28, -h / 2), (w / 2, -h / 2 + w * .22), (w / 2, h / 2), (-w / 2, h / 2)), col, lw=6, sp=12, w=15, knock=0, under=PORC, pencil=.06)
    D.line(dense([(w * .28, -h / 2), (w * .28, -h / 2 + w * .22), (w / 2, -h / 2 + w * .22)]), GREYD, 4, passes=1)
    r = D.rnd(key + 'l')
    for i in range(6):
        yy = -h * .30 + i * h * .105
        L = r.uniform(.5, .74) * w
        xx = np.linspace(0, L, int(L / 5) + 4)
        D.line(np.column_stack([-w * .38 + xx, yy + np.sin(xx / w * r.uniform(50, 80)) * w * .016]), GREYD, 4.2, passes=1, amp=.8)
    if seal:
        D.line(ell(w * .22, h * .36, w * .10), BLUED, 5, closed=True)
        D.line(ell(w * .22, h * .36, w * .055), BLUED, 4, closed=True, passes=1)
    D.pop()


def note(D, x, y, s, kind=0, rot=0., a=1., glow=.8, key='note'):
    """Golden music note."""
    D.push(x, y, 1, rot)
    D.key(key)
    D.glow(0, -s * .3, s * 1.5, GOLD, glow * a)
    c = (238, 184, 70)
    ln = (150, 104, 30)
    if kind == 0:
        D.line(dense([(s * .24, 0), (s * .24, -s)]), ln, 9 * s / 80 + 2, alpha=a)
        D.line(spline([(s * .24, -s), (s * .5, -s * .75), (s * .5, -s * .45)]), ln, 9 * s / 80 + 2, alpha=a)
        D.shape(ell(0, 0, s * .28, s * .20, -20), c, ln, 5, alpha=a, lalpha=a, sp=6, w=8, knock=.25)
    else:
        for dx in (0, s * .7):
            D.line(dense([(dx + s * .22, 0 - dx * .12), (dx + s * .22, -s - dx * .12)]), ln, 8 * s / 80 + 2, alpha=a)
        D.line(dense([(s * .2, -s), (s * .94, -s * 1.09)]), ln, 17 * s / 80 + 2, alpha=a)
        for dx in (0, s * .7):
            D.shape(ell(dx, -dx * .12, s * .26, s * .19, -20), c, ln, 5, alpha=a, lalpha=a, sp=6, w=8, knock=.25)
    D.pop()
