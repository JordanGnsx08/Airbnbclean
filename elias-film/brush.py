"""Ink-brush + gouache toolkit on top of skia. All geometry is numpy Nx2."""
import math
import os
from contextlib import contextmanager
import numpy as np
import skia
from scipy.ndimage import gaussian_filter

W, H = 1920, 1080                      # world stage the shots are drawn on
VERT = os.environ.get('FORMAT') == 'vertical'
OW, OH = (1080, 1920) if VERT else (W, H)   # output frame
BOT = 2100 if VERT else 1400


def ext(m):
    """vertical extent backgrounds are painted over"""
    return (-640, 1240) if VERT else (-m, H + m)


def V(tall, wide):
    """pick a staging value for the current format"""
    return tall if VERT else wide

# ---- palette: midnight blue / charcoal / off-white, one gold -------------
INK      = (10, 12, 22)
NIGHT0   = (11, 16, 34)
NIGHT1   = (19, 28, 56)
NIGHT2   = (31, 44, 82)
NIGHT3   = (52, 68, 112)
NIGHT4   = (88, 104, 146)
HAZE     = (140, 152, 180)
CHAR0    = (24, 26, 33)
CHAR1    = (38, 41, 50)
CHAR2    = (58, 62, 73)
CHAR3    = (92, 97, 109)
GREY     = (134, 139, 150)
PAPER    = (236, 230, 216)
PAPER2   = (205, 203, 200)
GOLD     = (236, 178, 52)
GOLD_HI  = (255, 219, 128)
GOLD_LO  = (176, 118, 34)


def mix(a, b, t):
    t = min(1, max(0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def rgba(col, a=1.0):
    return skia.Color(*(int(min(255, max(0, v))) for v in col), int(255 * min(1, max(0, a))))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ss(x, a=0.0, b=1.0):
    """smoothstep of x between a and b"""
    if a == b:
        return float(x >= a)
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


# ---- frame state ---------------------------------------------------------
class G:
    boil = 0      # changes every 2 drawings: line boil
    count = 0     # auto seed


def seed_from(s=None):
    if s is None:
        G.count += 1
        s = G.count
    return (int(s) * 7919 + G.boil * 104729 + 17) & 0x7fffffff


def reseed(n):
    G.count = n * 1000


# ---- textures ------------------------------------------------------------
def _noise(rng, n, sy, sx):
    a = gaussian_filter(rng.standard_normal((n, n)).astype(np.float32), (sy, sx), mode='wrap')
    return (a - a.mean()) / (a.std() + 1e-9)


def _uniform(a):
    r = np.empty(a.size, np.float32)
    r[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size, dtype=np.float32)
    return r.reshape(a.shape)


def _alpha_img(alpha, rgb=(255, 255, 255)):
    a = np.empty(alpha.shape + (4,), np.uint8)
    a[..., :3] = rgb
    a[..., 3] = np.clip(alpha * 255, 0, 255)
    return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType)


def _signed_img(v, amt_hi, amt_lo, hi=PAPER, lo=INK):
    a = np.empty(v.shape + (4,), np.uint8)
    pos = v > 0
    for i in range(3):
        a[..., i] = np.where(pos, hi[i], lo[i])
    a[..., 3] = np.clip(np.where(pos, v * amt_hi, -v * amt_lo) * 255, 0, 200)
    return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType)


REP = skia.TileMode.kRepeat
LIN = skia.SamplingOptions(skia.FilterMode.kLinear)


class Tex:
    ready = False


def init_textures():
    if Tex.ready:
        return
    r = np.random.default_rng(11)
    n = 1024
    streak = _noise(r, n, 1.4, 34)
    blotch = _noise(r, n, 46, 60)
    mid = _noise(r, n, 9, 14)
    fine = _noise(r, n, .7, .7)
    Tex.gouache = _signed_img(.55 * streak + .8 * blotch + .28 * mid + .25 * fine, .035, .075)
    # ink: mostly opaque with dry speckle
    k = .75 * _noise(r, n, .8, 5) + .6 * _noise(r, n, 5, 9)
    Tex.ink = _alpha_img(np.clip(1.32 + .33 * k, .25, 1))
    # erosion masks
    Tex.erode_streak = _alpha_img(_uniform(.8 * _noise(r, n, 3, 30) + .9 * _noise(r, n, 24, 60) + .28 * fine))
    Tex.erode_blot = _alpha_img(_uniform(.9 * _noise(r, n, 14, 14) + .5 * _noise(r, n, 4, 4) + .25 * fine))
    Tex.erode_smoke = _alpha_img(_uniform(1. * _noise(r, n, 30, 11) + .35 * _noise(r, n, 5, 3) + .15 * fine))
    # paper: coarse tooth + fibres, and a finer moving grain
    fib = np.maximum(_noise(r, n, .7, 7), _noise(r, n, 7, .7))
    tooth = _noise(r, n, 1.5, 1.5) * .8 + _noise(r, n, .6, .6) * .55 + (fib - fib.mean()) * .35 + .12 * _noise(r, n, 5, 5)
    Tex.paper = _signed_img(tooth, .040, .088)
    Tex.grain = _signed_img(_noise(r, n, .6, .6), .016, .045)
    # vignette
    yy, xx = np.mgrid[0:OH // 4, 0:OW // 4].astype(np.float32)
    d = np.hypot((xx / (OW / 4) - .5) * V(.92, 1.05), (yy / (OH / 4) - .5) * V(1.05, 1.0))
    Tex.vig = _alpha_img(np.clip((d - .36) / .42, 0, 1) ** 1.6 * .62, (6, 8, 18))
    Tex.ready = True


def shader(im, scale=1., ox=0., oy=0., rot=0.):
    m = skia.Matrix()
    m.setRotate(rot)
    m.preScale(scale, scale)
    m.postTranslate(ox, oy)
    return im.makeShader(REP, REP, LIN, m)


# ---- geometry ------------------------------------------------------------
def A(pts):
    return np.asarray(pts, dtype=np.float64).reshape(-1, 2)


def cr(pts, closed=False, n=10):
    """Catmull-Rom through pts."""
    p = A(pts)
    if len(p) < 3 and not closed:
        t = np.linspace(0, 1, n + 1)[:, None]
        return p[0] * (1 - t) + p[-1] * t
    if closed:
        q = np.vstack([p[-1], p, p[0], p[1]])
    else:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = (np.arange(n) / n)[None, :, None]
    p0, p1, p2, p3 = (q[i:len(q) - 3 + i][:, None, :] for i in range(4))
    s = .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
    s = s.reshape(-1, 2)
    return s if closed else np.vstack([s, p[-1]])


def arclen(p):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])


def resample(p, step=9., closed=False):
    p = A(p)
    if closed:
        p = np.vstack([p, p[0]])
    s = arclen(p)
    if s[-1] < 1e-6:
        return p[:1].repeat(3, 0), np.linspace(0, 1, 3), 1e-6
    k = max(4, int(s[-1] / step) + 1)
    u = np.linspace(0, s[-1], k, endpoint=not closed)
    return np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], 1), u / s[-1], s[-1]


def rnoise(rng, x, period=None):
    """smooth 1-D noise in [-1,1] at positions x (knots at integers)"""
    k = int(math.ceil(x[-1] if len(x) else 1)) + 3
    v = rng.uniform(-1, 1, k)
    if period:
        m = max(2, int(round(period)))
        v = v[np.arange(k) % m]
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return v[i] * (1 - f) + v[i + 1] * f


def normals(p, closed=False):
    if closed:
        d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    else:
        d = np.gradient(p, axis=0)
    L = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    return np.stack([-d[:, 1] / L, d[:, 0] / L], 1)


def topath(p, close=True):
    path = skia.Path()
    path.addPoly([skia.Point(float(x), float(y)) for x, y in p], close)
    return path


def rot(p, deg, c=(0, 0)):
    a = math.radians(deg)
    p = A(p) - c
    return np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1) + c


def blob(x, y, rx, ry=None, k=.06, seed=1, n=9):
    """hand-drawn ellipse"""
    ry = rx if ry is None else ry
    r = np.random.default_rng(seed_from(seed))
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + .3
    m = 1 + r.uniform(-k, k, n)
    return cr(np.stack([x + rx * m * np.cos(a), y + ry * m * np.sin(a)], 1), True, 8)


# ---- marks ---------------------------------------------------------------
def fill(c, pts, col, a=1., jit=1.3, seed=None, tex=1., step=9., blend=None, texscale=1.):
    """gouache shape: wobbly edge + pigment texture"""
    sd = seed_from(seed)
    rng = np.random.default_rng(sd)
    p, u, L = resample(pts, step, True)
    if jit:
        per = max(2, round(L / 42))
        x = u * per
        p = p + normals(p, True) * (rnoise(rng, x, per) * jit)[:, None]
    path = topath(p)
    pt = skia.Paint(AntiAlias=True, Color=rgba(col, a))
    if blend:
        pt.setBlendMode(blend)
    c.drawPath(path, pt)
    if tex:
        so = (sd // 104729 if False else (seed or 3))
        c.drawPath(path, skia.Paint(AntiAlias=True, Alphaf=min(1, a * tex),
                   Shader=shader(Tex.gouache, texscale, (so * 131) % 1024, (so * 277) % 1024)))
    return path


def inkpaint(col, a, sd=0):
    return skia.Paint(AntiAlias=True, Shader=shader(Tex.ink, 1, sd % 911, sd % 677),
                      ColorFilter=skia.ColorFilters.Blend(rgba(col, a), skia.BlendMode.kSrcIn))


def stroke_poly(p, u, L, w, rng, t0, t1, press, rough):
    prof = np.ones_like(u)
    if t0: prof *= np.clip(u / t0, 0, 1) ** .6
    if t1: prof *= np.clip((1 - u) / t1, 0, 1) ** .75
    prof = .10 + .90 * prof
    prof *= 1 + press * rnoise(rng, u * max(2, L / 90))
    k = L / 9.
    hw = w * .5 * prof
    l = hw * (1 + rough * rnoise(rng, u * k)) ; r = hw * (1 + rough * rnoise(rng, u * k))
    nn = normals(p)
    return np.vstack([p + nn * l[:, None], (p - nn * r[:, None])[::-1]])


def ink(c, pts, w=6., col=INK, a=1., t0=.18, t1=.3, jit=1.4, press=.32, rough=.22, seed=None, smooth=False, closed=False):
    """brush line of varying width; pts is a polyline (or knots if smooth)"""
    if a <= .003:
        return
    sd = seed_from(seed)
    rng = np.random.default_rng(sd)
    if smooth:
        pts = cr(pts, closed)
    if closed:
        pts = np.vstack([pts, pts[:max(2, len(pts) // 20)]])
    p, u, L = resample(pts, max(3.5, min(9, w * 1.2)))
    if L < 1:
        return
    if jit:
        x = u * max(1.5, L / 60)
        p = p + np.stack([rnoise(rng, x), rnoise(rng, x)], 1) * jit
    c.drawPath(topath(stroke_poly(p, u, L, w, rng, t0, t1, press, rough)), inkpaint(col, a, sd))


def dry(c, pts, w=40., col=INK, a=1., n=9, seed=None, gap=.35, smooth=False, u0=0., u1=1.):
    """dry-brush stroke made of separate bristles"""
    if a <= .003:
        return
    sd = seed_from(seed)
    rng = np.random.default_rng((seed or sd) * 31 + 5)   # bristle layout is stable
    if smooth:
        pts = cr(pts)
    p, u, L = resample(pts, 10)
    nn = normals(p)
    pt = inkpaint(col, a, sd)
    env = np.sin(np.clip(u, 0, 1) * np.pi) ** .35
    for i in range(n):
        o = (i + .5) / n - .5 + rng.uniform(-.03, .03)
        s = clamp(rng.uniform(0, .22) * gap * 3 * abs(o) * 2 + u0)
        e = clamp(u1 - rng.uniform(0, .5) * gap * 2 * (.3 + abs(o)))
        ww = w / n * rng.uniform(.7, 1.9)
        nz = rnoise(rng, u * max(2, L / 110)) * w * .03
        if e - s < .03:
            continue
        m = (u >= s) & (u <= e)
        if m.sum() < 4:
            continue
        q = p[m] + nn[m] * ((o * w * env[m]) + nz[m])[:, None]
        uu = (u[m] - u[m][0]) / (u[m][-1] - u[m][0] + 1e-9)
        c.drawPath(topath(stroke_poly(q, uu, L * (e - s), ww, rng, .1, .35, .5, .35)), pt)


def outline(c, pts, w=6., col=INK, a=1., parts=3, seed=1, jit=1.4, gap=.015):
    """closed contour drawn as a few overlapping brush strokes"""
    p, u, L = resample(pts, 6, True)
    n = len(p)
    off = (seed * 37) % n
    p = np.roll(p, -off, 0)
    p = np.vstack([p, p])
    for i in range(parts):
        s = int(n * (i / parts + gap)); e = int(n * ((i + 1) / parts + .02))
        if e - s > 3:
            ink(c, p[s:e], w, col, a, .12, .2, jit, seed=seed * 50 + i)


def shape(c, pts, col, w=6., line=INK, seed=1, parts=3, closed_smooth=True, n=10, a=1., tex=1., jit=1.3, la=1.):
    """fill + ink contour, very slightly mis-registered like print"""
    p = cr(pts, True, n) if closed_smooth else A(pts)
    if col is not None:
        fill(c, p + (1.5, 1.), col, a, jit, seed, tex)
    if w:
        outline(c, p, w, line, a * la, parts, seed + 1)
    return p


def line(c, a, b, w=5., col=INK, **k):
    ink(c, [a, lp(a, b, .5), b], w, col, **k)


def limb(knots, widths, n=10):
    """polygon of a sleeve / trouser leg around a smooth spine"""
    s = cr(knots, n=n)
    t = np.linspace(0, len(widths) - 1, len(s))
    w = np.interp(t, np.arange(len(widths)), widths) * .5
    nn = normals(s)
    l = s + nn * w[:, None]; r = s - nn * w[:, None]
    # round caps
    d1 = s[-1] - s[-2]; d1 /= np.hypot(*d1) + 1e-9
    d0 = s[0] - s[1]; d0 /= np.hypot(*d0) + 1e-9
    a = np.linspace(-1, 1, 7)[1:-1] * np.pi / 2
    cap1 = np.array([s[-1] + w[-1] * (d1 * math.cos(q) - nn[-1] * math.sin(q)) for q in a])
    cap0 = np.array([s[0] + w[0] * (d0 * math.cos(q) + nn[0] * math.sin(q)) for q in a])
    return np.vstack([l, cap1, r[::-1], cap0])


def ik(p0, p2, l1, l2, bend=1):
    """two-bone joint position"""
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    d = max(1e-3, min(math.hypot(dx, dy), (l1 + l2) * .999))
    a = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    b = math.atan2(dy, dx) + bend * a
    return (p0[0] + l1 * math.cos(b), p0[1] + l1 * math.sin(b))


# ---- layers & light ------------------------------------------------------
@contextmanager
def at(c, x=0, y=0, s=1., r=0., sx=None):
    c.save()
    c.translate(x, y)
    if r: c.rotate(r)
    c.scale(s if sx is None else sx, s)
    try:
        yield
    finally:
        c.restore()


@contextmanager
def group(c, a=1., blend=None):
    p = skia.Paint(Alphaf=clamp(a))
    if blend: p.setBlendMode(blend)
    c.saveLayer(None, p)
    try:
        yield
    finally:
        c.restore()


def erode_paint(p, tex, scale=1., ox=0, oy=0, soft=7., rot=0.):
    b = 1 - soft * p * (1 + 1 / soft)
    return skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=shader(tex, scale, ox, oy, rot),
                      ColorFilter=skia.ColorFilters.Matrix([1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, soft, b]))


@contextmanager
def eroded(c, p, tex='streak', scale=1., ox=0, oy=0, soft=7., rot=0.):
    """everything drawn inside dissolves (p: 0 intact .. 1 gone) like worn paint"""
    c.saveLayer()
    try:
        yield
    finally:
        if p > .001:
            c.drawPaint(erode_paint(clamp(p), getattr(Tex, 'erode_' + tex), scale, ox, oy, soft, rot))
        c.restore()


@contextmanager
def clip(c, pts):
    c.save()
    c.clipPath(topath(pts), True)
    try:
        yield
    finally:
        c.restore()


def glow(c, x, y, r, a=1., col=GOLD, rings=5, seed=1, sq=1.):
    """gouache light: soft base plus stepped hand-painted rings"""
    if a <= .003:
        return
    cols = [rgba(col, .50 * a), rgba(col, .22 * a), rgba(col, .07 * a), rgba(col, 0)]
    c.save(); c.translate(x, y); c.scale(1, sq)
    c.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kScreen,
                 Shader=skia.GradientShader.MakeRadial(skia.Point(0, 0), r, cols, [0, .28, .62, 1])))
    for i in range(rings):
        k = (i + 1) / rings
        fill(c, blob(0, 0, r * k * .82, seed=seed * 9 + i, k=.05), col, .055 * a, 2, seed * 7 + i, 0, blend=skia.BlendMode.kScreen, step=16)
    c.restore()


def painted_sky(c, stops, x0, x1, y0, y1, seed=1, n=260, var=9, hh=(18, 70), slope=0.):
    """gradient laid down in broad horizontal gouache strokes. stops: [(pos,col)]"""
    pos = [s[0] for s in stops]
    cs = np.array([s[1] for s in stops], float)
    g = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [rgba(s[1]) for s in stops], pos)
    c.drawRect(skia.Rect(x0, y0, x1, y1), skia.Paint(Shader=g))
    rng = np.random.default_rng(seed)
    for i in range(n):
        y = rng.uniform(y0, y1); k = (y - y0) / (y1 - y0) + rng.uniform(-.035, .035)
        col = [np.interp(k, pos, cs[:, j]) + 0 for j in range(3)]
        d = rng.uniform(-var, var); col = [v + d for v in col]
        L = rng.uniform(.18, .6) * (x1 - x0); x = rng.uniform(x0 - L * .5, x1 - L * .3)
        h = rng.uniform(*hh)
        dry(c, [(x, y), (x + L * .5, y + rng.uniform(-8, 8) + slope * L * .5), (x + L, y + slope * L)], h, col, rng.uniform(.25, .7), 8, seed=seed * 1000 + i + 1, smooth=True)
    c.drawRect(skia.Rect(x0, y0, x1, y1), skia.Paint(Shader=shader(Tex.gouache, 1.6)))


# ---- cached painted backgrounds -----------------------------------------
_cache = {}


def bg(key, fn, m=160, res=1.):
    """paint once (backgrounds do not boil), reuse. m = bleed margin."""
    if key not in _cache:
        sb, sc = G.boil, G.count
        G.boil = 0; G.count = (sum(map(ord, key)) % 97) * 5000
        my = max(m, 560) if VERT else m
        s = skia.Surface(int((W + 2 * m) * res), int((H + 2 * my) * res))
        cc = s.getCanvas(); cc.scale(res, res); cc.translate(m, my)
        fn(cc)
        _cache[key] = (s.makeImageSnapshot(), m, my, res)
        G.boil, G.count = sb, sc
    return _cache[key]


def drawbg(c, key, fn, m=160, res=1., a=1.):
    im, m, my, res = bg(key, fn, m, res)
    c.save(); c.translate(-m, -my); c.scale(1 / res, 1 / res)
    c.drawImage(im, 0, 0, LIN, skia.Paint(Alphaf=a))
    c.restore()


@contextmanager
def cam(c, x=0., y=0., z=1., d=1., cx=W / 2, cy=H / 2, r=0.):
    """parallax camera. d = depth factor: 0 = infinitely far, 1 = subject plane, >1 = foreground"""
    c.save()
    c.translate(cx, cy)
    if r: c.rotate(r)
    k = 1 + (z - 1) * d
    c.scale(k, k)
    c.translate(-cx - x * d, -cy - y * d)
    try:
        yield
    finally:
        c.restore()


def finish(c, f, night=1.):
    """paper, grain, vignette over the finished drawing"""
    c.save(); c.scale(4, 4); c.drawImage(Tex.vig, 0, 0, LIN, skia.Paint(Alphaf=.85 * night)); c.restore()
    c.drawPaint(skia.Paint(Shader=shader(Tex.paper, 1.25)))
    o = (f * 389) % 1024
    c.drawPaint(skia.Paint(Shader=shader(Tex.grain, 1.5, o, (f * 211) % 1024)))
