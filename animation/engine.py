"""Watercolour engine: timing, pigment simulation, thread, transitions.

Scenes paint *pigment densities*, not colours: channel 0 = rose-gold (love),
1 = teal-blue (hate), 2 = neutral ink wash. Where rose and blue overlap the
compositor turns the shared part into violet.
"""
import math, os
import numpy as np, cv2, skia
from numba import njit

cv2.setNumThreads(1)
W, H, FPS, BPM = 1080, 1920, 24, 88.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
BARS = 33
NFRAMES = 2160
S = 2  # wash / glow layers are painted at 1/S resolution

# ---------------------------------------------------------------- maths
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def smooth(x, a=0.0, b=1.0):
    k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def back_out(x, s=1.6):
    x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def pulse(b, k=4.5):
    """1 on the beat, decays until the next one."""
    f = b - math.floor(b + 1e-6)
    return math.exp(-k * max(f, 0))
def pendulum(b, period=4.0, ph=0.0): return math.sin(2 * math.pi * (b / period + ph))

# ---------------------------------------------------------------- noise bank
def _noise(h, w, beta, seed, lo=0):
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None] * h; fx = np.fft.rfftfreq(w)[None] * w * (h / w)
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1
    amp = f ** (-beta / 2); amp[f < lo] = 0; amp[0, 0] = 0
    ph = rng.uniform(0, 2 * np.pi, amp.shape)
    n = np.fft.irfft2(amp * np.exp(1j * ph), (h, w))
    return (n / n.std()).astype(np.float32)

_CACHE = os.path.join(os.environ.get('WC_CACHE', '/tmp'), 'wc_noise_v4.npz')
def _bank():
    if os.path.exists(_CACHE):
        z = np.load(_CACHE); return {k: z[k] for k in z.files}
    h, w = H // S, W // S
    b = {}
    b['wx'] = _noise(h, w, 3.3, 1, 2); b['wy'] = _noise(h, w, 3.3, 2, 2)
    b['fx'] = np.stack([cv2.resize(_noise(h, w, 3.4, 10 + i, 9), (W, H)) for i in range(4)])
    b['fy'] = np.stack([cv2.resize(_noise(h, w, 3.4, 20 + i, 9), (W, H)) for i in range(4)])
    b['cloud'] = cv2.resize(_noise(h, w, 3.0, 5, 2), (W, H))
    b['cloud2'] = cv2.resize(_noise(h, w, 2.6, 6, 3), (W, H))
    g = _noise(H, W, 0.9, 7, 60); p = _noise(H, W, 1.6, 8, 120)
    b['paper'] = np.clip(0.55 * g + 0.75 * p, -3, 3)
    b['line'] = cv2.resize(_noise(h, w, 1.8, 9, 14), (W, H))
    np.savez(_CACHE, **b); return b
N = _bank()
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
HX, HY = np.meshgrid(np.arange(W // S, dtype=np.float32), np.arange(H // S, dtype=np.float32))
_vx = (GX - W / 2) / (W / 2); _vy = (GY - H / 2) / (H / 2)
VIG = np.clip((_vx ** 2 * 0.75 + _vy ** 2 * 0.95), 0, 2).astype(np.float32)

CLSM = cv2.GaussianBlur(N['cloud'], (0, 0), 14)

# ---------------------------------------------------------------- drawing helpers
def col(r=0., b=0., d=0., a=1.):
    return skia.Color4f(clamp(r), clamp(b), clamp(d), clamp(a))
def fill(r=0., b=0., d=0., a=1., blur=0):
    p = skia.Paint(AntiAlias=True, Color4f=col(r, b, d, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def pen(w=2.2, a=.9, blur=0):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   Color4f=skia.Color4f(1, 1, 1, clamp(a)), StrokeCap=skia.Paint.kRound_Cap,
                   StrokeJoin=skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def stroke(w, r=0., b=0., d=0., a=1., blur=0):
    p = pen(w, 1, blur); p.setColor4f(col(r, b, d, a)); return p
def light(r, g, b, a=1., blur=0, w=0):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(r, g, b, clamp(a)))
    if w:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def grad(p0, p1, c0, c1):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)],
        [col(*c0).toColor(), col(*c1).toColor()]))
    return p
def curve(pts, closed=False, tension=1.0):
    """Catmull-Rom spline through pts."""
    pts = [(float(x), float(y)) for x, y in pts]
    n = len(pts); path = skia.Path(); path.moveTo(*pts[0])
    for i in range(n if closed else n - 1):
        if closed: p0, p1, p2, p3 = (pts[(i + k) % n] for k in (-1, 0, 1, 2))
        else: p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        k = tension / 6
        path.cubicTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k,
                     p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, *p2)
    if closed: path.close()
    return path
def poly(pts, closed=True):
    p = skia.Path(); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(*map(float, q))
    if closed: p.close()
    return p
def spline(pts, n=24):
    P = np.asarray(pts, float); m = len(P)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(m - 1):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])
def ribbon(pts, widths, n=10):
    """Tapered brush stroke along a spline; widths = half-widths at each point."""
    C = spline(pts, n); w = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(widths)), widths)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    Nn = np.stack([-T[:, 1], T[:, 0]], 1) * w[:, None]
    e = T[-1] * w[-1] * .8; s0 = -T[0] * w[0] * .8
    return poly(np.vstack([C[:1] + s0, C + Nn, C[-1:] + e, (C - Nn)[::-1]]))
def rng(seed): return np.random.default_rng(seed)

def surface(a):
    info = skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    return skia.Surface.MakeRasterDirect(info, a, a.shape[1] * 4)

# ---------------------------------------------------------------- layers
class Layers:
    """Four painting surfaces sharing one camera."""
    def __init__(s, t):
        s.t = t; s.b = t / BEAT
        s.aW = np.zeros((H // S, W // S, 4), np.uint8); s.aF = np.zeros((H, W, 4), np.uint8)
        s.aI = np.zeros((H, W, 4), np.uint8); s.aG = np.zeros((H // S, W // S, 4), np.uint8)
        s._sf = [surface(a) for a in (s.aW, s.aF, s.aI, s.aG)]
        s.wash, s.form, s.ink, s.glow = [q.getCanvas() for q in s._sf]
        for c in (s.wash, s.glow): c.scale(1 / S, 1 / S)
        s.all = (s.wash, s.form, s.ink, s.glow)
        s.night = 0.0; s.thread = None; s.throb = 1.0; s.fade = 0.0
        s.wet = .55; s.warp = 34.0; s.thread_a = 1.0; s.taut = 0.0; s.inkc = 1.0
        s.paper_tint = (0., 0.); s.thread_w = 1.0; s.jolt = 1.0
    def save(s): [c.save() for c in s.all]
    def restore(s): [c.restore() for c in s.all]
    def translate(s, x, y): [c.translate(x, y) for c in s.all]
    def scale(s, x, y=None): [c.scale(x, x if y is None else y) for c in s.all]
    def rotate(s, d, x=0, y=0): [c.rotate(d, x, y) for c in s.all]
    def clip(s, path): [c.clipPath(path, skia.ClipOp.kIntersect, True) for c in s.all]
    def camera(s, sway=0, zoom=1, x=540, y=960, pivot=(540, -900)):
        """Pendulum camera: swings round a pivot above the frame; looks at x,y."""
        z = zoom * (1 + .010 * pulse(s.b, 5))
        s.rotate(sway, *pivot); s.translate(540, 960); s.scale(z); s.translate(-x, -y)
    def pt(s, x, y):
        p = s.form.getTotalMatrix().mapXY(float(x), float(y)); return (p.x(), p.y())
    # wash helpers
    def blob(s, x, y, rx, ry, r=0, b=0, d=0, a=1, c=None, hard=.35):
        if rx < .5 or ry < .5: return
        c = c or s.wash
        k = col(r, b, d, a); k0 = skia.Color4f(k.fR, k.fG, k.fB, 0)
        c.save(); c.translate(x, y); c.scale(1, ry / rx)
        p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            skia.Point(0, 0), rx, [k.toColor(), k.toColor(), k0.toColor()], [0, hard, 1]))
        c.drawCircle(0, 0, rx, p); c.restore()
    def band(s, x0, y0, x1, y1, c0, c1, c=None):
        """vertical gradient rectangle of pigment"""
        (c or s.wash).drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), grad((0, y0), (0, y1), c0, c1))
    def hband(s, x0, y0, x1, y1, c0, c1, c=None):
        (c or s.wash).drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), grad((x0, 0), (x1, 0), c0, c1))
    def splat(s, seed, n, x, y, spread, r=0, b=0, d=0, a=.7, size=9):
        g = rng(seed)
        for i in range(n):
            q = g.normal(0, 1, 2) * spread; z = size * g.pareto(2.2) * .5 + 1.5
            s.form.drawCircle(x + q[0], y + q[1], min(z, size * 2.6), fill(r, b, d, a * g.uniform(.4, 1)))
    def halo(s, x, y, rad, c=(1, .85, .7), a=.8):
        k = skia.Color4f(*c, clamp(a)); z = skia.Color4f(*c, 0); m = skia.Color4f(*c, clamp(a) * .35)
        s.glow.drawCircle(x, y, rad, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            skia.Point(x, y), rad, [k.toColor(), m.toColor(), z.toColor()], [0, .35, 1])))

# ---------------------------------------------------------------- pigment compositor
ROSE = np.array([[.835, .400, .400], [.900, .600, .360]], np.float32)   # rose <-> gold
BLUE = np.array([[.050, .330, .450], [.110, .480, .540]], np.float32)   # deep teal <-> teal
VIOL = np.array([[.400, .190, .540], [.520, .270, .560]], np.float32)
DARK = np.array([.170, .150, .230], np.float32)
PAPER = np.array([.975, .955, .925], np.float32)
NIGHT = np.array([.040, .033, .062], np.float32)
KR, KB, KV, KD = [-np.log(c) for c in (ROSE, BLUE, VIOL, DARK)]
LR = np.array([[1.0, .50, .47], [1.0, .72, .42]], np.float32)
LB = np.array([[.05, .52, .66], [.16, .76, .82]], np.float32)
LV = np.array([[.58, .30, .92], [.78, .44, .92]], np.float32)

@njit(cache=True, fastmath=True)
def _comp(Wd, We, F, Fb, Fe, I, G, paper, cloud, cloud2, line, vig, night, strength, inkc, vamt,
          KR, KB, KV, KD, LR, LB, LV, PAPER, NIGHT, out):
    h, w = F.shape[0], F.shape[1]; i255 = 1 / 255.
    for y in range(h):
        for x in range(w):
            cl = cloud[y, x]; c2 = cloud2[y, x]; pg = paper[y, x]
            wetm = min(1., max(0., .5 + .8 * c2))
            fa = F[y, x, 3] * i255; fba = Fb[y, x, 3] * i255
            occ = 1 - .93 * fa
            tide = 1 + .22 * math.exp(-((cl - .35) * 9) ** 2) + .16 * math.exp(-((c2 + .5) * 10) ** 2)
            d0 = d1 = d2 = 0.
            var = (.86 + .20 * cl) ; var = min(1.35, max(.45, var))
            varf = min(1.3, max(.6, .97 + .15 * c2 + .07 * cl))
            for k in range(3):
                ws = Wd[y, x, k] * i255; e = ws - We[y, x, k] * i255
                if e < 0: e *= .3
                v = (ws + .8 * e) * var * tide * occ
                f = F[y, x, k] * i255; fb = Fb[y, x, k] * i255
                e = f - Fe[y, x, k] * i255
                if e < 0: e = 0
                soft = fb * wetm * .55 * (1 - fa)
                f = (f * (1 - .18 * wetm) + soft + .55 * e) * varf
                v = max(0., (v + f)) * strength * (1 - .085 * pg)
                if k == 0: d0 = v
                elif k == 1: d1 = v
                else: d2 = v
            m = min(d0, d1); r = d0 - m; b = d1 - m; mm = 1.55 * m
            gd = min(1., max(0., .42 + .42 * cl + .2 * c2)); td = min(1., max(0., .4 + .4 * c2 - .2 * cl))
            ia = I[y, x, 3] * i255 * min(1., max(.28, .80 + .32 * line[y, x])) * inkc
            ga = G[y, x, 3] * i255
            lift = 1 - .85 * ga * (1 - night)
            vg = vig[y, x]
            for k in range(3):
                kr = KR[0, k] * (1 - gd) + KR[1, k] * gd
                kb = KB[0, k] * (1 - td) + KB[1, k] * td
                kv = KV[0, k] * (1 - gd) + KV[1, k] * gd
                day = PAPER[k] * (1 + .018 * pg) * math.exp(-(r * kr + b * kb + mm * kv + d2 * KD[k]) * lift)
                day *= 1 - vamt * .10 * vg * vg
                ink = .13 if k < 2 else .21
                day = day * (1 - ia * .88) + ink * ia * .88
                if night > 0:
                    lr = LR[0, k] * (1 - gd) + LR[1, k] * gd
                    lb = LB[0, k] * (1 - td) + LB[1, k] * td
                    lv = LV[0, k] * (1 - gd) + LV[1, k] * gd
                    q = (1 - (1 - lr * (1 - math.exp(-1.7 * r))) * (1 - lb * (1 - math.exp(-1.7 * b)))
                         * (1 - lv * (1 - math.exp(-1.5 * mm))))
                    nt = NIGHT[k] * (1 + .25 * cl + .10 * pg)
                    nt = nt + (q * (1 + .03 * pg)) * math.exp(-1.6 * d2)
                    nt *= 1 - vamt * .32 * min(1.3, vg)
                    lc = .97 if k == 0 else (.90 if k == 1 else .88)
                    nt = nt + (lc - nt) * ia * .62
                    day = day * (1 - night) + nt * night
                g = G[y, x, k] * i255
                day = 1 - (1 - min(1., day)) * (1 - g * (.55 + .4 * night))
                out[y, x, k] = min(1., max(0., day)) * 255 + .5

_NK = -np.log(np.array([[.60, .50, .52], [.70, .58, .55]], np.float32)); _NL = np.array([[.62, .50, .56], [.66, .56, .58]], np.float32)
UNION = ([0, 13, 17, 19.4, 20.5, 21.2, 23, 25, 27, 29, 33], [.12, .16, .25, .45, .75, .45, .55, .75, .92, 1, 1])
def union(bar):
    """how far the two pigments agree to become violet: muddy at first, luminous at the climax"""
    return float(np.interp(bar, *UNION))
def develop(L):
    """Turn painted densities into a finished watercolour frame (uint8 RGB)."""
    for q in L._sf: q.flushAndSubmit() if hasattr(q, 'flushAndSubmit') else None
    t = L.t; step = int(t * FPS / 3 + 1e-6)          # line boil "on threes"
    i0 = step % 4
    # washes: strong warp, slow creep like water still moving in the paper
    sx, sy = int(6 * math.sin(t * .7)), int(t * 5) % (H // S)
    wx = np.roll(N['wx'], (sy, sx), (0, 1)) if sy or sx else N['wx']
    wy = np.roll(N['wy'], (-sy, sx), (0, 1))
    A = L.warp / S * 1.0
    Wd = cv2.remap(L.aW, HX + A * wx, HY + A * wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    Wd = cv2.GaussianBlur(Wd, (0, 0), 1.6)
    We = cv2.resize(cv2.GaussianBlur(Wd, (0, 0), 9), (W, H), interpolation=cv2.INTER_LINEAR)
    Wd = cv2.resize(Wd, (W, H), interpolation=cv2.INTER_LINEAR)
    fx = N['fx'][0] * 2.2 + N['fx'][i0] * .5; fy = N['fy'][0] * 2.2 + N['fy'][i0] * .5
    F = cv2.remap(L.aF, GX + fx, GY + fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    F = cv2.GaussianBlur(F, (0, 0), .9)
    sm = cv2.resize(F, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    Fe = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2.0), (W, H), interpolation=cv2.INTER_LINEAR)
    Fb = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2 + 9 * L.wet), (W, H), interpolation=cv2.INTER_LINEAR)
    I = cv2.remap(L.aI, GX + fx * .75, GY + fy * .75, cv2.INTER_LINEAR)
    G = cv2.resize(L.aG, (W, H), interpolation=cv2.INTER_LINEAR)
    out = np.empty((H, W, 3), np.uint8)
    q = union(t / BAR); kv = (_NK * (1 - q) + KV * q).astype(np.float32); lv = (_NL * (1 - q) + LV * q).astype(np.float32)
    strength = 1.0 + .30 * L.throb * pulse(L.b, 4.2)
    _comp(Wd, We, F, Fb, Fe, I, G, N['paper'], N['cloud'], N['cloud2'], N['line'], VIG, float(L.night),
          float(strength), float(L.inkc), 1.0, KR, KB, kv, KD, LR, LB, lv, PAPER, NIGHT, out)
    return out

# ---------------------------------------------------------------- the red thread
NT = 72
def resample(pts, n=NT):
    P = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < 1e-6: return np.repeat(P[:1], n, 0)
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])], 1)
def hang(a, b, sag=60, wave=0, t=0, n=NT, waves=2.0):
    """thread between two points: catenary-ish sag + a lazy wave"""
    u = np.linspace(0, 1, n); a = np.array(a, float); b = np.array(b, float)
    P = a[None] * (1 - u[:, None]) + b[None] * u[:, None]
    P[:, 1] += sag * 4 * u * (1 - u)
    if wave:
        d = b - a; L = np.hypot(*d) + 1e-6; wave *= min(1, L / 380); nrm = np.array([-d[1], d[0]]) / L
        P += (wave * np.sin(2 * np.pi * (waves * u - t * .35)) * np.sin(np.pi * u))[:, None] * nrm[None]
    return P
def vibrate(P, b, amp):
    """plucked on every beat: a standing wave that dies away before the next"""
    f = b - math.floor(b + 1e-6); a = amp * math.exp(-4.2 * f) * math.cos(2 * math.pi * f * 5.2)
    a *= min(1, np.hypot(*np.diff(P, axis=0).T).sum() / 420)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    u = np.linspace(0, 1, len(P))
    w = np.sin(np.pi * 3 * u) * .6 + np.sin(np.pi * 7 * u) * .4
    return P + np.stack([-T[:, 1], T[:, 0]], 1) * (w * a)[:, None]
def draw_thread(img, P, b, night, a=1.0, w=1.0):
    """drawn last, over every cut and transition, so it is never broken"""
    rgba = np.empty((H, W, 4), np.uint8); rgba[..., :3] = img; rgba[..., 3] = 255
    sf = surface(rgba); c = sf.getCanvas()
    P = np.nan_to_num(P); path = curve(P[::1])
    pu = pulse(b, 4)
    if night > .02:
        c.drawPath(path, light(1, .16, .16, (.30 + .35 * pu) * night * a, 16, 9 * w))
        c.drawPath(path, light(1, .22, .20, .5 * night * a, 5, 6 * w))
    if night < .98:
        c.save(); c.translate(3, 7)
        c.drawPath(path, light(.25, .05, .12, .20 * (1 - night) * a, 4, 4 * w)); c.restore()
        c.drawPath(path, light(.86, .10, .16, .22 * (1 - night) * a, 7, (9 + 8 * pu) * w))
    k = night
    c.drawPath(path, light(lerp(.80, 1, k), lerp(.05, .20, k), lerp(.12, .22, k), a, 0, (4.2 + 1.5 * pu) * w))
    c.drawPath(path, light(1, lerp(.45, .70, k), lerp(.45, .65, k), .55 * a, 0, 1.2 * w))
    return rgba[..., :3].copy()

# ---------------------------------------------------------------- transitions
def _affine(img, M, border=cv2.BORDER_REPLICATE):
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
def _hblur(img, px):
    px = int(abs(px))
    return cv2.blur(cv2.blur(img, (px, 1)), (max(1, px // 2), 1)) if px > 2 else img
def tr_swing(a, b, k, sgn=1):
    """pendulum: whole picture swings out round a pivot overhead, the next swings in"""
    e = smooth(k); piv = (540, -1500); full = 44.0
    A = cv2.getRotationMatrix2D(piv, sgn * full * e, 1); B = cv2.getRotationMatrix2D(piv, sgn * full * (e - 1), 1)
    ang = np.degrees(np.arctan2(GX - piv[0], GY - piv[1])) * sgn     # seam sweeps like the rod
    m = np.clip((full * (e - .5) - ang) * 1.2 + .5, 0, 1)[..., None].astype(np.float32)
    o = _affine(a, A) * (1 - m) + _affine(b, B) * m
    return _hblur(np.clip(o, 0, 255).astype(np.uint8), 130 * (4 * k * (1 - k)) ** 1.5)
def tr_bleed(a, b, k, c=(.42, .20, .55), cx=540, cy=960):
    """pigment bleed: the next image soaks through with a wet coloured rim"""
    d = np.sqrt((GX - cx) ** 2 + ((GY - cy) * .8) ** 2) / 1150
    f = d + .17 * CLSM + .010 * N['fx'][0]
    e = k * 1.75 - .35
    m = np.clip((e - f) / .035 + .5, 0, 1); rim = np.exp(-((f - e) / .07) ** 2) * math.sin(math.pi * clamp(k)) ** .5
    o = a * (1 - m[..., None]) + b * m[..., None]
    o *= 1 - rim[..., None] * (1 - np.array(c, np.float32)) * .85
    return np.clip(o, 0, 255).astype(np.uint8)
def tr_tear(a, b, k):
    """the page rips top to bottom, halves fall away and leave torn paper fibres"""
    n1 = CLSM[:, 500][:, None] * 75 + N['fx'][1][:, 200][:, None] * 11 + N['fx'][2][:, 700][:, None] * 5
    seam = 540 + n1
    front = -200 + 2700 * ease_out(k * 1.5)                      # how far down the rip has run
    gap = np.clip((front - GY) / 1500, 0, 1.3) ** 1.25 * 900 * smooth(k, .08, 1.0)
    fall = 500 * ease_in(k)
    out = b.astype(np.float32); sh = np.zeros((H, W), np.float32)
    for s in (-1, 1):
        mx = GX - s * gap; my = GY - fall
        im = cv2.remap(a, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderValue=(0, 0, 0))
        dist = (mx - seam) * s
        ins = np.clip(dist + .5, 0, 1) * (my > 0) * (mx > -1) * (mx < W + 1)
        fib = np.clip((22 + 7 * N['line'] - dist) / 3, 0, 1) * np.clip(gap / 8, 0, 1)
        im = im * (1 - fib[..., None]) + np.array([246, 240, 230], np.float32) * (1 + .03 * N['paper'][..., None]) * fib[..., None]
        shd = np.clip(1 + dist / 60, 0, 1) * (dist < 0) * np.clip(gap / 60, 0, 1) * .45
        out *= 1 - shd[..., None]; out = out * (1 - ins[..., None]) + im * ins[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)
def tr_shake(a, b, k):
    """thread vibration: the plucked thread shivers through the whole picture"""
    amp = 75 * math.sin(math.pi * clamp(k)) ** 1.5
    dx = amp * np.sin(GY * .012 + k * 26) * np.exp(-((GY - 960) / 900) ** 2)
    src = a if k < .5 else b
    o = cv2.remap(src, (GX + dx).astype(np.float32), GY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return _hblur(o, amp * .55)
def tr_coin(a, b, k):
    """coin flip: the picture turns over about its horizontal axis and shows its other face"""
    e = smooth(k); th = math.pi * e; c = math.cos(th); src = a if c > 0 else b; c = max(abs(c), .012); s = math.sin(th)
    hh = H / 2 * c; tp = 1 - .30 * s * (1 if e < .5 else -1); bt = 2 - tp; z = 1 - .10 * s
    q = np.float32([[540 - 540 * tp * z, 960 - hh * z], [540 + 540 * tp * z, 960 - hh * z], [540 + 540 * bt * z, 960 + hh * z], [540 - 540 * bt * z, 960 + hh * z]])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), q)
    m = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    im = cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * (1 - .35 * s)
    bg = np.array(NIGHT, np.float32) * 255 * (1 + .25 * N['cloud'][..., None])
    rim = np.exp(-((np.abs(GY - 960) - hh * z) / (5 + 12 * s)) ** 2)[..., None] * s * np.array([235, 190, 170], np.float32)   # the milled edge catches light
    o = np.clip(im * m + bg * (1 - m) + rim, 0, 255).astype(np.uint8)
    return cv2.blur(o, (1, int(1 + 26 * s))) if s > .2 else o
