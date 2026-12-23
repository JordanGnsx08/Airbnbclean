"""Crayon / oil-pastel drawing engine on top of skia (CPU).

Everything is drawn with the same three ingredients:
  * wobbly paths re-drawn every few frames ("boil"),
  * hatching strokes instead of flat fills,
  * a paper-tooth texture that eats into every stroke.
`D.T` (tension, 0..1) makes all of it scratchier.
"""
import math, zlib
import numpy as np
import skia
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 12

# ---- palette -------------------------------------------------------------
PAPER = (243, 239, 231)
PORC = (253, 252, 249)
GREY = (199, 197, 193)
GREYD = (138, 138, 140)
INK = (62, 63, 72)
BLUE = (164, 199, 226)
BLUED = (96, 138, 178)
BLUEN = (58, 78, 108)
BLUEM = (122, 166, 204)
MUST = (214, 165, 52)
MUSTD = (160, 116, 34)
RED = (200, 42, 36)
GOLD = (255, 214, 120)
GOLDL = (255, 238, 188)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def ss(t, a=0., b=1.):
    x = seg(t, a, b)
    return x * x * (3 - 2 * x)


def back(x, k=1.7):
    x = clamp(x) - 1
    return x * x * ((k + 1) * x + k) + 1


def bump(t, a, b):
    """0 -> 1 -> 0 between a and b."""
    return math.sin(math.pi * seg(t, a, b))


# ---- paper tooth ----------------------------------------------------------
def _height(n, seed):
    r = np.random.default_rng(seed)
    a = (gaussian_filter(r.standard_normal((n, n)), .9, mode='wrap') * 1.7
         + gaussian_filter(r.standard_normal((n, n)), 2.0, mode='wrap') * 3.4
         + gaussian_filter(r.standard_normal((n, n)), (1.2, 7), mode='wrap') * 2.4)
    rank = np.argsort(np.argsort(a.ravel())).reshape(n, n) / (n * n)
    return rank.astype(np.float32)


_N = 1024
_h = _height(_N, 5)


def _grain(lo, hi, floor, top=1.):
    x = np.clip((_h - lo) / (hi - lo), 0, 1)
    x = x * x * (3 - 2 * x)
    return skia.Image.fromarray(((floor + (top - floor) * x) * 255).astype(np.uint8).copy(),
                                colorType=skia.kAlpha_8_ColorType)


GRAIN = dict(waxline=_grain(.08, .42, .12), soft=_grain(0, .7, .45), pastel=_grain(.12, .52, .08),
             pencil=_grain(.25, .6, .0), rough=_grain(.45, .75, .0), solid=_grain(0, .25, .72))

_gy, _gx = np.gradient(gaussian_filter(_h, .8, mode='wrap'))
_pt = np.clip(1 - .05 * (1 - _h) + (_gx + _gy) * .13, .86, 1)
_rgba = np.dstack([_pt * 255, _pt * 254, _pt * 251, np.full_like(_pt, 255)]).astype(np.uint8).copy()
PAPER_TEX = skia.Image.fromarray(_rgba, colorType=skia.kRGBA_8888_ColorType)


def _vig():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    d = np.hypot((x / (W / 4) - .5) * 1.0, (y / (H / 4) - .5) * 1.0) / .7071
    v = np.clip((d - .45) / .6, 0, 1) ** 1.6
    a = (v * 255).astype(np.uint8)
    return skia.Image.fromarray(a.copy(), colorType=skia.kAlpha_8_ColorType)


VIG = _vig()
_LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
_NEAR = skia.SamplingOptions()


# ---- shapes: every shape is an (N,2) array -----------------------------------
def dense(pts, closed=False, step=9.):
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    d = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-6:
        return p[:1].repeat(2, 0)
    n = max(4, int(s[-1] / step) + 1)
    u = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.column_stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])])


def ell(cx, cy, rx, ry=None, rot=0., a0=0., a1=360.):
    ry = rx if ry is None else ry
    full = abs(a1 - a0) >= 360
    n = max(14, int((rx + ry) * abs(a1 - a0) / 360 * 3.2 / 8))
    a = np.radians(np.linspace(a0, a1, n, endpoint=not full))
    x, y = np.cos(a) * rx, np.sin(a) * ry
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.column_stack([cx + x * c - y * s, cy + x * s + y * c])


def poly(*pts):
    return dense(pts, True)


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def rrect(x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        t = np.radians(np.linspace(a, a + 90, 7))
        out.append(np.column_stack([cx + np.cos(t) * r, cy + np.sin(t) * r]))
    return dense(np.vstack(out), True)


def spline(pts, closed=False, k=10):
    """Catmull-Rom through points."""
    p = np.asarray(pts, float)
    n = len(p)
    if closed:
        q = np.vstack([p[-1:], p, p[:2]])
        m = n
    else:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        m = n - 1
    t = np.linspace(0, 1, k, endpoint=False)[:, None]
    out = []
    for i in range(m):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1:])
    return np.vstack(out)


def heart(cx, cy, w, h=None):
    """Heart outline, w wide. Slightly fat, like a basin."""
    h = w * .95 if h is None else h
    pts = [(0, -.30), (.13, -.44), (.30, -.50), (.45, -.40), (.50, -.20), (.45, .03), (.30, .25), (.14, .42), (0, .52)]
    left = [(-x, y) for x, y in pts[1:-1]][::-1]
    a = np.array(pts)
    l = np.array(left)
    s = np.vstack([spline(a), spline(np.vstack([a[-1:], l, a[:1]]))[1:-1]])
    return dense(s * [w, h] + [cx, cy], True, max(3, w / 40))


def ribbon_poly(pts, w):
    p = np.asarray(pts, float)
    d = np.gradient(p, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6)
    w = np.broadcast_to(np.asarray(w, float), len(p))[:, None] / 2
    return np.vstack([p + n * w, (p - n * w)[::-1]])


def curve(a, b, bend=0.):
    """Quadratic curve from a to b, bent sideways by `bend` px."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = math.hypot(*d) + 1e-6
    m = (a + b) / 2 + np.array([-d[1], d[0]]) / L * bend
    t = np.linspace(0, 1, max(8, int(L / 10)))[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b


def to_path(polys, closed=True):
    P = skia.Path()
    for p in polys:
        P.addPoly([skia.Point(float(x), float(y)) for x, y in p], closed)
    return P


_PAINTS = {}


def _crayon(grain):
    if grain not in _PAINTS:
        p = skia.Paint(AntiAlias=True)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if grain == 'paper':
            p.setBlendMode(skia.BlendMode.kMultiply)
            p.setShader(PAPER_TEX.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, _NEAR, skia.Matrix()))
        elif grain == 'vig':
            p.setShader(VIG.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, _LIN, skia.Matrix.Scale(4, 4)))
        elif grain:
            p.setShader(GRAIN[grain].makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, _NEAR, skia.Matrix()))
        _PAINTS[grain] = p
    return _PAINTS[grain]


def rgba(c, a=1.):
    return skia.Color(*[int(clamp(v, 0, 255)) for v in c], int(clamp(a) * 255))


class Drawer:
    def __init__(self, canvas, frame, T=0., hold=3):
        self.c = canvas
        self.frame = frame
        self.T = T
        self.boil = frame // hold
        self.keys = ['root']
        self.n = 0
        self.gx = self.gy = 0.    # paper scroll offset
        self.reveal = 1.
        self.frozen = None

    # -- keyed randomness: stable part + boiling part
    def key(self, name):
        self.keys.append(name)
        self.n = 0

    def rngs(self):
        self.n += 1
        h = zlib.crc32(f'{self.keys[-1]}/{self.n}'.encode())
        b = self.boil if self.frozen is None else self.frozen
        return np.random.default_rng(h), np.random.default_rng((h, b + 7))

    def rnd(self, name, boil=False):
        h = zlib.crc32(name.encode())
        return np.random.default_rng((h, self.boil) if boil else h)

    # -- transforms
    def push(self, x=0, y=0, s=1., rot=0., sx=None, sy=None):
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.scale(s if sx is None else sx, s if sy is None else sy)

    def pop(self):
        self.c.restore()

    @property
    def scale(self):
        m = self.c.getTotalMatrix()
        return math.sqrt(abs(m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY())) + 1e-6

    def u(self):
        """local units per 'crayon pixel': the crayon shrinks a little on tiny drawings."""
        return self.scale ** -.62

    def draw(self, P, color, alpha=1., grain='pastel', stroke=None):
        """Draw path P (None = whole clip) with a crayon.

        skia-python re-encodes the texture on every setShader (0.15 s), so there is one
        cached paint per grain and the geometry is moved to paper space instead."""
        p = _crayon(grain)
        p.setColor(rgba(color, alpha))
        c = self.c
        m = c.getTotalMatrix()
        ox, oy = self.gx + (self.boil * 37) % 3, self.gy + (self.boil * 53) % 3
        c.save()
        c.resetMatrix()
        c.translate(ox, oy)
        if P is None:
            p.setStyle(skia.Paint.kFill_Style)
            c.drawPaint(p)
        else:
            if stroke is None:
                p.setStyle(skia.Paint.kFill_Style)
            else:
                p.setStyle(skia.Paint.kStroke_Style)
                p.setStrokeWidth(stroke * self.scale if stroke else 1)
            m.postTranslate(-ox, -oy)
            q = skia.Path()
            P.transform(m, q)
            c.drawPath(q, p)
        c.restore()

    def wob(self, pts, amp, rs, rb, closed):
        n = len(pts)
        if n < 3:
            return pts
        L = float(np.hypot(*np.diff(pts, axis=0).T).sum()) / self.u()
        t = np.linspace(0, 1, n, endpoint=not closed) * 2 * math.pi
        out = np.zeros((n, 2))
        for wl, a in ((260, .9), (95, .6), (38, .30 + .35 * self.T)):
            k = max(1, round(L / wl))
            for r, g in ((rs, .55), (rb, .75)):
                ph = r.uniform(0, 6.283, 2)
                kk = k + (r.integers(0, 2) if closed else r.uniform(-.3, .3))
                out[:, 0] += np.sin(t * kk + ph[0]) * a * g
                out[:, 1] += np.sin(t * kk + ph[1]) * a * g
        return pts + out * amp * self.u()

    # -- line: several slightly different ribbons
    def line(self, pts, color=INK, w=6., closed=False, passes=None, alpha=.9, amp=None, grain=None, taper=True):
        pts = np.asarray(pts, float)
        T = self.T
        grain = grain or ('pencil' if T > .5 else 'waxline')
        rs, rb = self.rngs()
        if passes is None:
            passes = 2 + (T > .45) + (T > .8)
        amp = (1.5 + 2.6 * T) if amp is None else amp
        if self.reveal < 1:
            pts = pts[:max(3, int(len(pts) * self.reveal))]
            closed = closed and self.reveal >= 1
        u = self.u()
        for i in range(passes):
            q = pts
            if closed:
                sh = int(rs.integers(0, len(pts)))
                q = np.roll(pts, -sh, 0)
                q = np.vstack([q, q[:max(2, len(q) // 24)]])   # overshoot the join
            q = self.wob(q, amp * (1 + .5 * i), rs, rb, False)
            m = len(q)
            t = np.linspace(0, 1, m)
            ww = w * (1 if i == 0 else .62) * (1 + .22 * np.sin(t * rs.uniform(5, 14) + rs.uniform(0, 6)) + .10 * np.sin(t * m * .5 + rb.uniform(0, 6)))
            if taper:
                ww = ww * np.clip(np.minimum(t, 1 - t) * m / 3 + .35, .35, 1)
            P = to_path([ribbon_poly(q, ww * u)])
            self.draw(P, color, alpha * (1 if i == 0 else .75), grain)

    # -- fill: tinted paper + smear + hatching, clipped to a wobbling copy of the shape
    def fill(self, pts, color, angle=None, sp=11., w=13., alpha=1., wash=.62, knock=.55, amp=None, shade=None,
             under=PAPER, jit=1., pencil=None, holes=None):
        pts = np.asarray(pts, float)
        rs, rb = self.rngs()
        T = self.T
        u = self.u()
        amp = 2.2 + 2.2 * T if amp is None else amp
        q = self.wob(pts, amp, rs, rb, True)
        P = to_path([q])
        c = self.c
        c.save()
        c.clipPath(P, skia.ClipOp.kIntersect, True)
        if knock is not None:
            c.drawPaint(skia.Paint(Color=rgba(mix(color, under, knock), alpha * min(1, self.reveal ** 2))))
        self.draw(None, color, wash * alpha * self.reveal, 'soft')
        lo, hi = q.min(0), q.max(0)
        cen, R = (lo + hi) / 2, float(np.hypot(*(hi - lo))) / 2 + 4 * u
        if angle is None:
            angle = rs.uniform(-60, -25)
        dark = mix(color, INK, .22 + .25 * T)
        light = mix(color, PORC, .45)
        for col, a, d in ((color, .72, 1.), (dark, .30 + .2 * T, 1.7), (light, .5, 1.9)):
            self._hatch(cen, R, angle + rs.uniform(-7, 7) * jit * (1 + 2 * T), sp * d * u, w * u, col, a * alpha, rs, rb, jit)
        pc = (.16 + .34 * T) if pencil is None else pencil
        if pc > 0:
            self._hatch(cen, R, angle + (28 + 40 * T), sp * (1.9 - .7 * T) * u, 2.6 * u, mix(color, INK, .62), pc * alpha, rs, rb, jit * 1.4, 'pencil')
        if shade:   # (direction degrees, strength): darker crayon on one side
            ang, st = shade
            off = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
            self._hatch(cen + off * R * .95, R * .75, angle + 12, sp * .9 * u, w * .9 * u, mix(color, INK, .45), st * alpha, rs, rb, jit, 'pencil')
        c.restore()
        return q

    def _hatch(self, cen, R, angle, sp, w, color, alpha, rs, rb, jit, grain='pastel'):
        n = max(2, int(2 * R / sp))
        if n > 900:
            sp *= n / 900
            n = 900
        a = math.radians(angle)
        d = np.array([math.cos(a), math.sin(a)])
        nrm = np.array([-d[1], d[0]])
        Ls = max(60 * self.u(), min(2 * R, 330 * self.u()))
        m = max(1, int(math.ceil(2 * R / Ls)))
        o = (np.arange(n) + .5) * sp - R
        half = np.sqrt(np.maximum(R * R - o * o, 0)) + sp
        P = skia.Path()
        J = rs.uniform(-1, 1, (n, m, 6))
        B = rb.uniform(-1, 1, (n, m, 4))
        skip = rs.random((n, m)) > self.reveal * 1.02
        for j in range(m):
            s0 = -R + 2 * R * j / m + J[:, j, 0] * Ls * .22
            s1 = -R + 2 * R * (j + 1) / m + J[:, j, 1] * Ls * .22 + Ls * .1
            s0, s1 = np.maximum(s0, -half), np.minimum(s1, half)
            oo = o + J[:, j, 2] * sp * .45 * jit
            k = .22 * sp * jit
            p0 = cen + d * s0[:, None] + nrm * (oo + B[:, j, 0] * k)[:, None]
            p1 = cen + d * s1[:, None] + nrm * (oo + J[:, j, 3] * sp * .7 * jit + B[:, j, 1] * k)[:, None]
            pm = (p0 + p1) / 2 + nrm * (J[:, j, 4] * sp * .8 * jit + B[:, j, 2] * k)[:, None]
            for i in np.nonzero((s1 > s0) & ~skip[:, j])[0]:
                P.moveTo(float(p0[i, 0]), float(p0[i, 1]))
                P.quadTo(float(pm[i, 0]), float(pm[i, 1]), float(p1[i, 0]), float(p1[i, 1]))
        self.draw(P, color, alpha, grain, w)

    # -- convenience
    def shape(self, pts, color, line=INK, lw=6., lalpha=.9, **kw):
        self.fill(pts, color, **kw)
        if line is not None:
            self.line(pts, line, lw, closed=True, alpha=lalpha)

    def limb(self, pts, lw_, color, line=INK, lw=5.5, **kw):
        kw.setdefault('sp', 8)
        kw.setdefault('w', 9)
        self.shape(dense(ribbon_poly(pts, lw_), True, 7), color, line, lw, **kw)

    def scribble(self, cx, cy, rx, ry, color, turns=6, w=5., alpha=.8, rot=0., grain='pencil'):
        """Messy back-and-forth zigzag, the way kids colour hair."""
        rs, rb = self.rngs()
        n = turns * 2
        x = np.linspace(-1, 1, n) + rs.uniform(-.5, .5, n) / n
        y = np.where(np.arange(n) % 2, 1, -1) * rs.uniform(.7, 1.05, n) + rb.uniform(-.06, .06, n)
        y = y * np.sqrt(np.clip(1.05 - x * x, .12, 1))
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        p = np.column_stack([cx + x * rx * c - y * ry * s, cy + x * rx * s + y * ry * c])
        self.line(spline(p, k=6), color, w, passes=1, alpha=alpha, amp=.6, grain=grain)

    def glow(self, x, y, r, color=GOLD, a=.8):
        """Soft pastel halo (the only 'light' in the film)."""
        if a <= 0 or r <= 0:
            return
        cols = [rgba(color, a), rgba(color, a * .45), rgba(color, 0)]
        p = skia.Paint(AntiAlias=True)
        g = skia.GradientShader.MakeRadial(skia.Point(x, y), r, cols, [0, .45, 1])
        p.setShader(g)
        self.c.drawCircle(x, y, r, p)
        # chalky rays of the same light, broken by the paper
        rs, rb = self.rngs()
        P = skia.Path()
        n = 46
        an = np.linspace(0, 6.283, n, endpoint=False) + rs.uniform(-.07, .07, n) + rb.uniform(-.03, .03, n)
        r0, r1 = rs.uniform(.25, .5, n) * r, rs.uniform(.55, .92, n) * r
        for q, i, k in zip(an, r0, r1):
            P.moveTo(x + math.cos(q) * i, y + math.sin(q) * i)
            P.lineTo(x + math.cos(q) * k, y + math.sin(q) * k)
        self.draw(P, mix(color, PORC, .3), a * .45, 'rough', max(3, r * .028))

    def dash(self, pairs, color, w, alpha=.9, grain='pencil'):
        """many independent straight marks [(x0,y0,x1,y1),...] in one go"""
        P = skia.Path()
        for x0, y0, x1, y1 in pairs:
            P.moveTo(float(x0), float(y0))
            P.lineTo(float(x1), float(y1))
        self.draw(P, color, alpha, grain, w * self.u())


def finish(D, T, dark=0., warm=0.):
    """Paper tooth, vignette, grime. Runs once per frame, in screen space."""
    c = D.c
    r = D.rnd('grime', True)
    n = int(150 * max(0, T - .25))
    if n:
        side = r.integers(0, 2, n)
        x = np.where(side, W - np.abs(r.normal(0, 150, n)), np.abs(r.normal(0, 150, n)))
        y = r.uniform(0, H, n)
        L = r.uniform(40, 260, n)
        an = r.normal(1.2, .35, n)
        D.dash(np.column_stack([x, y, x + np.cos(an) * L, y + np.sin(an) * L]), INK, 2.6, .20 + .22 * T, 'rough')
    p = _crayon('vig')
    p.setColor(rgba((30, 32, 44), .10 + .50 * T))
    c.drawPaint(p)
    if T > 0:
        k = 1 - .20 * T
        c.drawPaint(skia.Paint(Color=rgba((255 * k, 255 * (k + .01 * T), 255 * (k + .035 * T))), BlendMode=skia.BlendMode.kMultiply))
    c.save()
    c.translate(D.gx, D.gy)
    c.drawPaint(_crayon('paper'))
    c.restore()
    if dark > 0:
        c.drawPaint(skia.Paint(Color=rgba((8, 8, 12), dark)))


def cam(D, s, cx, cy):
    D.c.translate(W / 2, H / 2)
    D.c.scale(s, s)
    D.c.translate(-cx, -cy)
