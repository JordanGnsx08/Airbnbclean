"""Linocut engine.

Shots draw flat *material* (how much light, how cold, how much ember) plus a
*hatch id* per pixel.  A numba pass then carves that material into gouge marks,
prints it with two blocks per colour, and adds paper, ink and film grain.
"""
import math
import numpy as np
import skia
from numba import njit
from scipy.ndimage import gaussian_filter

W, H = 1080, 1920
FPS = 24
BPM = 145.0
BEAT = 60.0 / BPM
BARS = 85
FRAMES = int(round(BARS * 4 * BEAT * FPS))

# ------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def ss(a, b, x):
    t = clamp((x - a) / (b - a)) if a != b else float(x >= a)
    return t * t * (3 - 2 * t)
def ease(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def eout(t, p=3): return 1 - (1 - clamp(t)) ** p
def ein(t, p=3): return clamp(t) ** p
def pulse(b, per=1.0, k=5.0, off=0.0):
    """1 on the hit, decaying until the next one (per in beats)."""
    return math.exp(-k * (((b - off) % per) / per) * min(per, 2))
def rnd(*a):
    """deterministic 0..1"""
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v * 977) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    h = (h * 2654435761) & 0xffffffff
    h ^= h >> 16
    return (h & 0xffffff) / 0xffffff
def nz(x, s=0):
    """smooth 1d noise -1..1"""
    i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f)
    return (rnd(i, s, 7) * (1 - f) + rnd(i + 1, s, 7) * f) * 2 - 1

# ------------------------------------------------------------------ paths
def P(*pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def smooth(pts, close=True, k=1.0):
    """Catmull-Rom through points."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    g = (lambda i: pts[i % n]) if close else (lambda i: pts[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (c[0] - a[0]) / 6 * k, b[1] + (c[1] - a[1]) / 6 * k,
                  c[0] - (d[0] - b[0]) / 6 * k, c[1] - (d[1] - b[1]) / 6 * k, c[0], c[1])
    if close: p.close()
    return p
def circ(x, y, r, ry=None):
    p = skia.Path(); ry = r if ry is None else ry
    p.addOval(skia.Rect.MakeLTRB(x - r, y - ry, x + r, y + ry)); return p
def rect(x, y, w, h, r=0):
    p = skia.Path(); R = skia.Rect.MakeXYWH(x, y, w, h)
    if r: p.addRoundRect(R, r, r)
    else: p.addRect(R)
    return p
def union(*ps):
    a = ps[0]
    for b in ps[1:]:
        r = skia.Op(a, b, skia.kUnion_PathOp)
        a = r if r is not None else a
    return a
def cut(a, b): return skia.Op(a, b, skia.kDifference_PathOp) or a
def sect(a, b): return skia.Op(a, b, skia.kIntersect_PathOp) or a
def seg(a, b, wa, wb):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L; ra, rb = wa / 2, wb / 2
    q = P((a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb),
          (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra))
    return union(q, circ(a[0], a[1], ra), circ(b[0], b[1], rb))
def limb(pts, ws):
    return union(*[seg(pts[i], pts[i + 1], ws[i], ws[i + 1]) for i in range(len(pts) - 1)])
def ribbon(pts, ws):
    """tapered smooth strip along pts."""
    L, R = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        L.append((p[0] - dy / d * ws[i] / 2, p[1] + dx / d * ws[i] / 2))
        R.append((p[0] + dy / d * ws[i] / 2, p[1] - dx / d * ws[i] / 2))
    return smooth(L + R[::-1])
def xf(path, x=0, y=0, rot=0, sx=1, sy=None):
    m = skia.Matrix(); m.setTranslate(x, y); m.preRotate(rot); m.preScale(sx, sx if sy is None else sy)
    q = skia.Path(); path.transform(m, q); return q

# ------------------------------------------------------------------ canvas
LIN, RING, RAYS, WAVE, SOLID = 0, 1, 2, 3, 4
MAXST = 126     # 126 = lyrics, 127 = cracks

class G:
    def __init__(s, scale=1.0):
        s.S = scale; s.w, s.h = int(W * scale), int(H * scale)
        s.surf = [skia.Surface(s.w, s.h) for _ in range(3)]
        s.mat, s.idc, s.smk = [q.getCanvas() for q in s.surf]
        s.cs = (s.mat, s.idc, s.smk)
    # -- frame state
    def begin(s):
        for c in s.cs: c.restoreToCount(1); c.resetMatrix(); c.clear(0xff000000)
        s.z = s.pz = 1.0; s.styles = []; s.keys = {}
        s.fx = dict(disp=1.7, smoke_warp=26., erode=.55, rise=0., glitch=0., gseed=0, bloom=.5, vig=.55, plate=0., flash=0.)
        for c in s.cs: c.scale(s.S, s.S)
        s.solid = s.st(SOLID)
    def st(s, typ=LIN, ang=0, per=11, warp=0, rough=.35, ln=90, o=(0, 0)):
        """register a hatch; anchored to the current transform so marks travel with the object."""
        m = s.mat.getTotalMatrix(); p = m.mapXY(*o)
        rot = math.degrees(math.atan2(m.getSkewY(), m.getScaleX()))
        n = per if typ == RAYS else max(4.5 * s.S, per * s.S * s.z)
        a = math.radians(ang + rot + (90 if typ == LIN else 0))   # LIN: ang = direction of the cut
        row = (typ, math.cos(a), math.sin(a), n, p.x(), p.y(), warp * s.S * s.z, rough, ln * s.S * s.z)
        key = tuple(round(v, 1 if i in (4, 5) else 3) for i, v in enumerate(row))
        if key in s.keys: return s.keys[key]
        if len(s.styles) >= MAXST: return MAXST - 1
        s.styles.append(row); s.keys[key] = len(s.styles) - 1
        return len(s.styles) - 1
    # -- transforms
    def save(s): [c.save() for c in s.cs]
    def restore(s): [c.restore() for c in s.cs]
    def tr(s, x, y): [c.translate(x, y) for c in s.cs]
    def sc(s, x, y=None): [c.scale(x, x if y is None else y) for c in s.cs]
    def rot(s, a): [c.rotate(a) for c in s.cs]
    def clip(s, p, inv=False):
        op = skia.ClipOp.kDifference if inv else skia.ClipOp.kIntersect
        s.mat.clipPath(p, op, True); s.idc.clipPath(p, op, False); s.smk.clipPath(p, op, True)
    def cam(s, x=540, y=960, z=1.0, r=0):
        """centre the world point x,y on screen."""
        s.tr(540, 960); s.rot(r); s.sc(z); s.tr(-x, -y); s.z = z * s.pz
    def punch(s, x, y, z):
        """hard punch-in on a screen point, applied outside the shot's own camera."""
        s.tr(540, 960); s.sc(z); s.tr(-x, -y); s.pz = s.z = 1 + (z - 1) * .5
    class _At:
        def __init__(a, s, x, y, sc, rot, sy): a.s, a.v = s, (x, y, sc, rot, sy)
        def __enter__(a):
            x, y, sc, rot, sy = a.v; a.s.save(); a.s.tr(x, y); a.s.rot(rot); a.s.sc(sc, sy)
        def __exit__(a, *e): a.s.restore()
    def at(s, x=0, y=0, sc=1, rot=0, sy=None): return G._At(s, x, y, sc, rot, sy)
    # -- paint
    @staticmethod
    def col(t, cool, ember, a=1.0):
        t = clamp(t)
        return skia.Color4f(t, t * clamp(cool), t * clamp(ember), a).toColor()
    def paint(s, tone, cool, ember, alpha=1, grad=None, plus=False, blur=0):
        p = skia.Paint(AntiAlias=True)
        if grad is None: p.setColor(s.col(tone, cool, ember, alpha))
        else:
            kind, a, b, ts = grad[:4]
            pos = grad[4] if len(grad) > 4 else [i / (len(ts) - 1) for i in range(len(ts))]
            cs = [s.col(1, cool, ember, clamp(t) * alpha) if plus else s.col(t, cool, ember, alpha) for t in ts]
            if kind == 'lin': sh = skia.GradientShader.MakeLinear([skia.Point(*a), skia.Point(*b)], cs, pos)
            else: sh = skia.GradientShader.MakeRadial(skia.Point(*a), b, cs, pos)
            p.setShader(sh)
        if plus: p.setBlendMode(skia.BlendMode.kPlus)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def _id(s, path, st, stroke=0, cap=True):
        p = skia.Paint(AntiAlias=False, Color=skia.Color(st, st, st))
        if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
        s.idc.drawPath(path, p)
    def fill(s, path, tone=0., cool=.5, ember=0., st=None, alpha=1, grad=None, ids=True):
        s.mat.drawPath(path, s.paint(tone, cool, ember, alpha, grad))
        if ids: s._id(path, s.solid if st is None else st)
    def light(s, path, tone=1., cool=.5, ember=0., grad=None, blur=0, alpha=1):
        """additive light, keeps the hatch underneath."""
        s.mat.drawPath(path, s.paint(tone, cool, ember, alpha, grad, True, blur))
    def line(s, path, w=3, tone=1., cool=.3, ember=0., grad=None, trim=None, ids=True, alpha=1):
        p = s.paint(tone, cool, ember, alpha, grad)
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        q = None
        if trim is not None:
            a, b = max(0, trim[0]), min(1, trim[1])
            if b <= a: return
            if a > 0 or b < 1: p.setPathEffect(skia.TrimPathEffect.Make(a, b))
        s.mat.drawPath(path, p)
        if ids:
            q = skia.Paint(AntiAlias=False, Color=skia.Color(s.solid, s.solid, s.solid))
            q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w + 1.5); q.setStrokeCap(skia.Paint.kRound_Cap)
            if trim is not None and (trim[0] > 0 or trim[1] < 1): q.setPathEffect(skia.TrimPathEffect.Make(max(0, trim[0]), min(1, trim[1])))
            s.idc.drawPath(path, q)
    def poly(s, pts, w=3, tone=1., cool=.3, ember=0., **k): s.line(P(*pts, close=False), w, tone, cool, ember, **k)
    def body(s, path, base=0.0, rim=.8, lx=-1, ly=-.4, rw=60, cool=.5, ember=0., ang=35, per=9, out=3.2, st=None, outt=1.0, back=.05):
        """black shape, carved light falling off from the lit edge, plus a cut contour."""
        st = s.st(LIN, ang - 90, per, rough=.3, ln=60) if st is None else st
        s.fill(path, base, cool, ember, st)
        b = path.computeTightBounds(); cx, cy = b.centerX(), b.centerY()
        L = math.hypot(lx, ly) or 1; r = max(b.width(), b.height()) / 2; ux, uy = lx / L * r, ly / L * r
        g = ('lin', (cx + ux, cy + uy), (cx - ux, cy - uy), [rim * 1.15, rim * .72, back], [0, .42, 1])
        s.save(); s.clip(path)
        p = s.paint(1, cool, ember, 1, g, True, rw * .3)
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(rw); s.mat.drawPath(path, p)
        s.restore()
        if out: s.line(path, out, cool=cool * .7, ember=ember, grad=('lin', (cx + ux, cy + uy), (cx - ux, cy - uy), [outt, outt * .85, outt * .5]))
    def smoke(s, path, a=1., blur=8, grad=None, erase=False):
        p = skia.Paint(AntiAlias=True, Color=skia.Color4f(a, a, a, 1).toColor())
        if grad:
            kind, q, r, ts = grad[:4]; pos = grad[4] if len(grad) > 4 else [i / (len(ts) - 1) for i in range(len(ts))]
            cs = [skia.Color4f(1, 1, 1, clamp(t) * a).toColor() for t in ts]
            p.setShader(skia.GradientShader.MakeLinear([skia.Point(*q), skia.Point(*r)], cs, pos) if kind == 'lin'
                        else skia.GradientShader.MakeRadial(skia.Point(*q), r, cs, pos))
        else: p.setColor(skia.Color4f(1, 1, 1, clamp(a)).toColor())
        if erase: p.setColor(skia.Color4f(0, 0, 0, clamp(a)).toColor())
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.smk.drawPath(path, p)
    def smoke_line(s, path, w, a=1., blur=4, trim=None):
        p = skia.Paint(AntiAlias=True, Color=skia.Color4f(1, 1, 1, clamp(a)).toColor())
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap)
        if trim and trim[1] > trim[0]: p.setPathEffect(skia.TrimPathEffect.Make(max(0, trim[0]), min(1, trim[1])))
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.smk.drawPath(path, p)
    def result(s):
        m = s.surf[0].toarray(colorType=skia.kRGBA_8888_ColorType)
        i = s.surf[1].toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].copy()
        k = s.surf[2].toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].copy()
        st = np.zeros((256, 9), np.float32); st[:, 0] = SOLID
        if s.styles: st[:len(s.styles)] = np.array(s.styles, np.float32)
        return m[..., :3].copy(), i, k, st, dict(s.fx)

# ------------------------------------------------------------------ noise tiles
N = 1024
def _tile(sig, seed):
    r = np.random.default_rng(seed).standard_normal((N, N))
    a = gaussian_filter(r, sig, mode='wrap'); a -= a.mean(); a /= a.std()
    return a.astype(np.float32)
def make_tiles(S):
    a = _tile(5 * S, 1) * .55 + _tile(22 * S, 2) * .6
    b = _tile(5 * S, 3) * .55 + _tile(22 * S, 4) * .6
    big = _tile(46 * S, 5) + .28 * _tile(14 * S, 6)
    mid = _tile(26 * S, 7) + .3 * _tile(9 * S, 8)
    speck = _tile(max(.6, 1.1 * S), 9)
    grain = _tile(max(.4, .7 * S), 10)
    return np.stack([a, b, big, mid, speck, grain])

@njit(cache=True, fastmath=True)
def _h(k, v):
    x = (k * 374761393 + v * 668265263) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return ((x ^ (x >> 16)) & 0xffff) / 65535.0
@njit(cache=True, fastmath=True)
def _vn(k, v):
    i = int(math.floor(v)); f = v - i; f = f * f * (3 - 2 * f)
    return _h(k, i) * (1 - f) + _h(k, i + 1) * f
@njit(cache=True, fastmath=True)
def _s(x):
    if x < 0: return 0.0
    if x > 1: return 1.0
    return x * x * (3 - 2 * x)

INK = (8., 10., 15.); BONE = (238., 230., 212.); BLUE = (84., 152., 188.); PALE = (176., 216., 230.)
EMB1 = (206., 78., 22.); EMB2 = (255., 158., 66.)

@njit(cache=True, fastmath=True, nogil=True)
def carve(mat, ids, smk, st, T, S, boil, disp, swarp, erode, rise, shifts, plate, out, glow):
    h, w = ids.shape; N = T.shape[1]
    ox = (boil * 317) % N; oy = (boil * 541) % N
    ri = int(rise)
    for y in range(h):
        sh = shifts[y]
        for x in range(w):
            na = T[0, (y + oy) % N, (x + ox) % N]; nb = T[1, (y + oy) % N, (x + ox) % N]
            fx = x + na * disp + sh; fy = y + nb * disp
            if fx < 0: fx = 0.0
            if fy < 0: fy = 0.0
            if fx > w - 1.01: fx = w - 1.01
            if fy > h - 1.01: fy = h - 1.01
            ix = int(fx); iy = int(fy); u0 = fx - ix; v0 = fy - iy
            a00 = (1 - u0) * (1 - v0); a10 = u0 * (1 - v0); a01 = (1 - u0) * v0; a11 = u0 * v0
            c0 = (mat[iy, ix, 0] * a00 + mat[iy, ix + 1, 0] * a10 + mat[iy + 1, ix, 0] * a01 + mat[iy + 1, ix + 1, 0] * a11) / 255.0
            c1 = (mat[iy, ix, 1] * a00 + mat[iy, ix + 1, 1] * a10 + mat[iy + 1, ix, 1] * a01 + mat[iy + 1, ix + 1, 1] * a11) / 255.0
            c2 = (mat[iy, ix, 2] * a00 + mat[iy, ix + 1, 2] * a10 + mat[iy + 1, ix, 2] * a01 + mat[iy + 1, ix + 1, 2] * a11) / 255.0
            s = st[ids[int(fy + .5), int(fx + .5)]]
            typ = int(s[0]); cov = 0.0; hi = 0.0
            if c0 > .012:
                cool = min(1.0, c1 / c0); emb = min(1.0, c2 / c0)
                if typ == 4:
                    sp = T[4, (y + oy) % N, (x * 1 + ox) % N]
                    tt = c0 + sp * .05
                    cov = _s((tt - .30) / .22); hi = _s((tt - .62) / .2)
                else:
                    rx = fx - s[4]; ry = fy - s[5]; per = s[3]; pxp = per
                    if typ == 0:
                        u = rx * s[1] + ry * s[2]; v = -rx * s[2] + ry * s[1]
                        if s[6] != 0: u += s[6] * T[2, int(ry * .5) % N, int(rx * .5) % N]
                        q = u / per
                    elif typ == 1:
                        r = math.sqrt(rx * rx + ry * ry)
                        q = (r + s[6] * T[2, int(ry) % N, int(rx) % N]) / per; v = math.atan2(ry, rx) * (120.0 * S + r * .4)
                    elif typ == 2:
                        r = math.sqrt(rx * rx + ry * ry) + 1e-3
                        q = (math.atan2(ry, rx) + s[1] + 0.02 * s[6] * T[2, int(ry * .4) % N, int(rx * .4) % N]) / 6.2831853 * per; v = r
                        pxp = 6.2831853 * r / per
                        if pxp < 2: pxp = 2.0
                    else:
                        q = (rx * s[1] + ry * s[2] + s[6] * T[2, int(ry * .8) % N, int(rx * .8) % N]) / per; v = rx * .8
                    k = int(math.floor(q)); tri = abs(q - k - .5) * 2
                    b = _vn(k, v / s[8]) - .5 + .45 * (_vn(k + 9973, v / s[8] * 3.7) - .5)
                    tt = c0 + b * s[7] * (1 - .5 * c0) * min(1.0, c0 * 5)
                    e = pxp * .5
                    cov = (tt * 1.12 - .02 - tri) * e + .5
                    hi = ((tt - .46) * 1.9 - tri) * e + .5
                    cov = 0.0 if cov < 0 else (1.0 if cov > 1 else cov)
                    hi = 0.0 if hi < 0 else (1.0 if hi > 1 else hi)
                    if hi > cov: hi = cov
            else: cool = 0.0; emb = 0.0
            if plate > 0 and sh != 0: cool = cool + (1 - cool) * plate; hi *= (1 - plate)
            kc = min(1.0, cool * 1.7); kh = max(0.0, (cool - .55) * 2.2); 
            if kh > 1: kh = 1.0
            ke = _s((emb - .15) / .6)
            r0 = 238 + (84 - 238) * kc; g0 = 230 + (152 - 230) * kc; b0 = 212 + (188 - 212) * kc
            r1 = 238 + (176 - 238) * kh; g1 = 230 + (216 - 230) * kh; b1 = 212 + (230 - 212) * kh
            r0 += (206 - r0) * ke; g0 += (78 - g0) * ke; b0 += (22 - b0) * ke
            r1 += (255 - r1) * ke; g1 += (158 - g1) * ke; b1 += (66 - b1) * ke
            sp = T[4, (y + 3 * oy) % N, (x + 2 * ox) % N]; bg = T[2, y % N, x % N]
            ik = 1.0 + .22 * bg
            R = 8 * ik; Gg = 10 * ik; B = 15 * ik
            if sp > 2.7: R += 34; Gg += 38; B += 42                # missed ink
            if sp < -2.35: cov *= .25; hi *= .25                    # ink spat in the carved wood
            pap = 1.0 + .035 * T[3, (y * 2) % N, (x * 2) % N] + .02 * sp
            r0 += (r1 - r0) * hi; g0 += (g1 - g0) * hi; b0 += (b1 - b0) * hi
            R += (r0 * pap - R) * cov; Gg += (g0 * pap - Gg) * cov; B += (b0 * pap - B) * cov
            gl = cov * ke * (.5 + .5 * hi)
            # ---- ember smoke
            sx = int(x + swarp * T[3, (y + ri) % N, x % N] + .35 * swarp * T[2, (y * 2 + 2 * ri) % N, (x * 2) % N])
            sy = int(y + .7 * swarp * T[3, (y + ri + 311) % N, (x + 503) % N])
            if sx >= 0 and sy >= 0 and sx < w and sy < h:
                a = smk[sy, sx] / 255.0
                if a > .01:
                    n = T[2, (y + ri) % N, x % N]
                    a2 = a - erode * _s(.5 - n * .42) * (1.15 - a)
                    if a2 > 0:
                        dk = _s(a2 * 7) * .9
                        q = n * 5.2 + T[3, (y + ri) % N, x % N] * 1.3 + (y + ri) / (74.0 * S)
                        k = math.floor(q); tri = abs(q - k - .5) * 2
                        cv = _s((a2 * 1.12 - .02 - tri) * 3.2 + .5); hv = _s(((a2 - .5) * 1.7 - tri) * 3.2 + .5)
                        R += (8 - R) * dk; Gg += (10 - Gg) * dk; B += (15 - B) * dk
                        er = 206 + 49 * hv; eg = 78 + 80 * hv; eb = 22 + 44 * hv
                        R += (er * pap - R) * cv; Gg += (eg * pap - Gg) * cv; B += (eb * pap - B) * cv
                        gl = max(gl * (1 - dk), cv * (.5 + .5 * hv))
            out[y, x, 0] = R; out[y, x, 1] = Gg; out[y, x, 2] = B; glow[y, x] = gl

@njit(cache=True, fastmath=True, nogil=True)
def shrink(a, k):
    h, w = a.shape[0] // k, a.shape[1] // k; o = np.zeros((h, w), np.float32)
    for y in range(h):
        for x in range(w):
            t = 0.0
            for j in range(k):
                for i in range(k): t += a[y * k + j, x * k + i]
            o[y, x] = t / (k * k)
    return o

@njit(cache=True, fastmath=True, nogil=True)
def finish(img, gl, k, bloom, vig, T, gx, gy, gain, out):
    h, w = img.shape[:2]; gh, gw = gl.shape; N = T.shape[1]
    for y in range(h):
        v = min(max(y / k - .5, 0), gh - 1.001); iv = int(v); fv = v - iv
        ny = (y / h - .5) * 2
        for x in range(w):
            u = min(max(x / k - .5, 0), gw - 1.001); iu = int(u); fu = u - iu
            g = (gl[iv, iu] * (1 - fu) + gl[iv, iu + 1] * fu) * (1 - fv) + (gl[iv + 1, iu] * (1 - fu) + gl[iv + 1, iu + 1] * fu) * fv
            nx = (x / w - .5) * 2
            d = nx * nx * .55 + ny * ny * .62
            vg = 1 - vig * max(0.0, d - .28)
            gr = T[5, (y + gy) % N, (x + gx) % N] * 5.5
            a = img[y, x, 0] * vg + g * bloom * 235; b = img[y, x, 1] * vg + g * bloom * 92; c = img[y, x, 2] * vg + g * bloom * 26
            l = (a + b + c) / 765.0; gr *= .55 + .6 * l
            a = (a + gr) * gain; b = (b + gr) * gain; c = (c + gr) * gain
            out[y, x, 0] = 0 if a < 0 else (255 if a > 255 else int(a))
            out[y, x, 1] = 0 if b < 0 else (255 if b > 255 else int(b))
            out[y, x, 2] = 0 if c < 0 else (255 if c > 255 else int(c))

# ------------------------------------------------------------------ transitions (in material space)
def make_cells(S, n=170, seed=5):
    """shattered-ice cells, denser near the middle."""
    from scipy.spatial import cKDTree
    h, w = int(H * S), int(W * S); r = np.random.default_rng(seed)
    a = r.uniform(0, 2 * np.pi, n); d = r.uniform(0, 1, n) ** .75
    pts = np.stack([w / 2 + np.cos(a) * d * w * .85, h / 2 + np.sin(a) * d * h * .68], 1)
    yy, xx = np.mgrid[0:h, 0:w]
    dd, ii = cKDTree(pts).query(np.stack([xx.ravel(), yy.ravel()], 1), k=2, workers=1)
    edge = (dd[:, 1] - dd[:, 0]).reshape(h, w).astype(np.float32) / S
    rad = (np.hypot(pts[:, 0] - w / 2, (pts[:, 1] - h / 2) * .62) / (w * .75)).astype(np.float32)
    return ii[:, 0].reshape(h, w).astype(np.int32), edge, rad, r.uniform(0, 1, n).astype(np.float32)

@njit(cache=True, nogil=True)
def t_crack(ma, ia, ka, mb, ib, kb, cell, edge, rad, rn, pc, pd, S, solid, om, oi, ok):
    h, w = ia.shape
    for y in range(h):
        for x in range(w):
            c = cell[y, x]
            dr = (pd - (rad[c] * .55 + rn[c] * .35)) * 3.5      # this shard's drop 0..1
            if dr > 0:
                sy = int(y - dr * dr * 900 * S)
                # shard falls: look up where it came from
                if sy >= 0 and sy < h and cell[sy, x] == c and dr < 1 and edge[sy, x] > 4 + 10 * dr:
                    om[y, x] = ma[sy, x]; oi[y, x] = ia[sy, x]; ok[y, x] = ka[sy, x]
                else:
                    om[y, x] = mb[y, x]; oi[y, x] = ib[y, x] + 128; ok[y, x] = kb[y, x]
            else:
                om[y, x] = ma[y, x]; oi[y, x] = ia[y, x]; ok[y, x] = ka[y, x]
                reach = (pc * 1.5 - rad[c]) * 5
                if reach > 0 and edge[y, x] < min(5.5, 1.5 + reach * 3):
                    om[y, x, 0] = 250; om[y, x, 1] = 120; om[y, x, 2] = 0; oi[y, x] = solid; ok[y, x] = 0

@njit(cache=True, nogil=True)
def t_smoke(ma, ia, ka, mb, ib, kb, T, p, S, om, oi, ok):
    h, w = ia.shape; N = T.shape[1]; o = int(p * 420 * S)
    for y in range(h):
        for x in range(w):
            f = p * 2.1 - .55 - (1 - y / h) * 1.0 + .17 * T[2, (y + o) % N, x % N]     # front climbs from the floor
            if f > .16: om[y, x] = mb[y, x]; oi[y, x] = ib[y, x] + 128; ok[y, x] = kb[y, x]
            else: om[y, x] = ma[y, x]; oi[y, x] = ia[y, x]; ok[y, x] = ka[y, x]
            if f > -.12 and f < .5:
                a = 1 - abs(f - .12) / (.24 if f < .12 else .38)
                if a > 0:
                    v = a * 255 * 1.15
                    if v > 255: v = 255
                    if v > ok[y, x]: ok[y, x] = int(v)

@njit(cache=True, nogil=True)
def t_scroll(ma, ia, ka, mb, ib, kb, off, om, oi, ok):
    """off>0: camera falls (new image arrives from below); off<0: camera rises."""
    h, w = ia.shape
    for y in range(h):
        s = y + off
        if 0 <= s < h: om[y] = ma[s]; oi[y] = ia[s]; ok[y] = ka[s]
        else:
            s2 = s - h if s >= h else s + h
            s2 = min(max(s2, 0), h - 1)
            om[y] = mb[s2]; oi[y] = ib[s2] + 128; ok[y] = kb[s2]

@njit(cache=True, nogil=True)
def vsmear(m, k, r):
    """vertical motion streaks."""
    h, w = k.shape; o = np.empty_like(m); n = 5
    for y in range(h):
        for x in range(w):
            for c in range(3):
                t = 0
                for j in range(n):
                    yy = min(max(y + (j - 2) * r // 2, 0), h - 1); t += m[yy, x, c]
                o[y, x, c] = t // n
    return o

def merge(a, b, kind, p, T, S, cells):
    ma, ia, ka, sa, fa = a; mb, ib, kb, sb, fb = b
    om = np.empty_like(ma); oi = np.empty_like(ia); ok = np.empty_like(ka)
    st = sa.copy(); st[128:] = sb[:128]; fx = dict(fb if p > .5 else fa)
    if kind == 'crack':
        pc = clamp(p / .55); pd = clamp((p - .5) / .5) * 1.25
        st[127] = 0; st[127, 0] = SOLID
        t_crack(ma, ia, ka, mb, ib, kb, *cells, pc, pd, S, 127, om, oi, ok)
    elif kind == 'smoke':
        t_smoke(ma, ia, ka, mb, ib, kb, T, p, S, om, oi, ok)
        fx['smoke_warp'] = 30; fx['erode'] = .3; fx['rise'] = max(fa['rise'], 1) + p * 200
    else:
        q = ease(p); d = 1 if kind == 'fall' else -1; h = ia.shape[0]
        off = int(d * q * h)
        t_scroll(ma, ia, ka, mb, ib, kb, off, om, oi, ok)
        sp = 30 * p * p * (1 - p) * (1 - p)
        r = int(sp * 46 * S)
        if r > 1: om = vsmear(om, ok, r)
    return om, oi, ok, st, fx

def develop(frame, res, T, S):
    """material -> printed RGB frame."""
    m, i, k, st, fx = res; h, w = i.shape
    boil = (frame // 3) % 4
    shifts = np.zeros(h, np.float32); gl = fx['glitch']
    if gl > .02:
        r = np.random.default_rng(fx['gseed'] * 131 + 7)
        for _ in range(int(4 + 9 * gl)):
            y0 = int(r.uniform(0, h)); hh = int(r.uniform(8, 130) * S); shifts[y0:y0 + hh] = r.normal(0, 1) * 150 * S * gl
    out = np.empty((h, w, 3), np.float32); glow = np.empty((h, w), np.float32)
    carve(m, i, k, st, T, S, boil, fx['disp'] * S, fx['smoke_warp'] * S, fx['erode'], fx['rise'] * S, shifts, min(.4, gl * .5), out, glow)
    q = max(2, int(round(8 * S)))
    g = shrink(glow, q); g = gaussian_filter(g, 3.2) * .6 + gaussian_filter(g, 11) * .8
    r = np.random.default_rng(frame + 99); f = np.empty((h, w, 3), np.uint8)
    gain = 1 + .012 * math.sin(frame * 2.3) + .01 * r.standard_normal()
    gain *= fx.get('gain', 1.0)
    finish(out, g.astype(np.float32), q, fx['bloom'], fx['vig'], T, int(r.integers(N)), int(r.integers(N)), gain, f)
    # a few dust hairs
    if r.random() < .22:
        x = int(r.uniform(.05, .95) * w); y = int(r.uniform(0, .8) * h); L = int(r.uniform(20, 160) * S)
        f[y:y + L, x:x + max(1, int(2 * S))] = (f[y:y + L, x:x + max(1, int(2 * S))] * .5 + 90).astype(np.uint8)
    return f
