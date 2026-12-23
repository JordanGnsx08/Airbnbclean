"""python3 render.py out.mp4 [audio.wav]        full render
   python3 render.py --still f1,f2,... out.png [scale]   contact sheet"""
import subprocess, sys
from multiprocessing import Pool
from shots import *
from engine import _h

START = np.cumsum([0] + [n for _, n in SHOTS]).tolist()
TOTAL = START[-1]
# conflict curve: drives scratchiness and darkness
TK = [(0, 0), (60, .02), (75, .14), (125, .24), (140, .04), (200, 0), (212, .28), (276, .40), (300, .52), (356, .64), (366, .92), (425, 1.), (440, .82), (510, .74),
      (520, .66), (560, .34), (588, .28), (600, .46), (655, .64), (666, .94), (690, .86), (732, .66), (740, .62), (776, .50), (792, .16), (804, .06), (840, .02)]
SCROLL = {1: 1, 2: 1, 4: -1, 8: 1, 10: 1, 11: 1}      # shot index -> +1 camera goes down, -1 up
TEAR = (5, 9)
BLEED = (3,)
GAP = 92


def tension(f):
    return float(np.interp(f, [a for a, _ in TK], [b for _, b in TK]))


def scene(canvas, i, f, off=0.):
    T = tension(f)
    D = Drawer(canvas, f, T, 3 if T < .5 else 2 if T < .9 else 1)
    D.gy = off
    canvas.save()
    canvas.translate(0, off)
    canvas.clipRect(skia.Rect(0, -40, W, H + 40))
    fn, n = SHOTS[i]
    fn(D, f - START[i], n)
    canvas.restore()
    return D


def surf():
    s = skia.Surface(W, H)
    s.getCanvas().clear(rgba(PAPER))
    return s


def tear_line():
    r = np.random.default_rng(77)
    y = np.linspace(-60, H + 60, 60)
    x = W * .60 - (y / H) * W * .20 + gaussian_filter(r.normal(0, 1, 60), 3) * 95
    p = dense(np.column_stack([x, y]), step=11)
    m = len(p)                               # torn fibre: broad bites plus fine fuzz, never regular
    p[:, 0] += gaussian_filter(r.normal(0, 1, m), 2.2) * 26 + np.abs(gaussian_filter(r.normal(0, 1, m), .7)) * 13
    return p


def bleed_mask(p):
    r = np.random.default_rng(5)
    h, w = H // 4, W // 4
    a = sum(gaussian_filter(r.standard_normal((h, w)), (s * 2.2, s)) * s * k for s, k in ((34, 1.0), (13, .55), (5, .3)))
    a = (a - a.min()) / (a.max() - a.min())
    a = gaussian_filter(a, 2)
    v = .62 * np.linspace(0, 1, h)[:, None] + .38 * a
    v = np.kron(v, np.ones((4, 4))) + .10 * (np.tile(_h, (2, 2))[:H, :W] - .5)
    e = p * 1.28 - .14
    m = np.clip((e - v) / .05 + .5, 0, 1)
    ring = np.exp(-((e - v) / .035) ** 2)
    return m[..., None], ring[..., None]


def frame(f):
    s = surf()
    c = s.getCanvas()
    i = max(k for k in range(len(SHOTS)) if START[k] <= f)
    T = tension(f)
    done = False
    for j in (i, i + 1):
        if not 1 <= j < len(SHOTS):
            continue
        d = f - START[j]
        if j in SCROLL and -5 <= d < 6:
            k = ss(d + .5, -5, 6)
            sg = SCROLL[j]
            scene(c, j - 1, f, -sg * k * (H + GAP))
            D = scene(c, j, f, sg * (1 - k) * (H + GAP))
            done = True
        elif j in TEAR and -3 <= d < 7:
            a = surf()
            scene(a.getCanvas(), j - 1, f)
            img = a.makeImageSnapshot()
            D = scene(c, j, f)
            L = tear_line()
            rip = seg(d, -3, 0)
            mv = seg(d, -.5, 7) ** 1.7
            for sd in (-1, 1):
                pts = np.vstack([L, [[W * (sd > 0) + sd * 80, H + 60], [W * (sd > 0) + sd * 80, -60]]])
                c.save()
                c.translate(sd * mv * 900, mv * 120)
                c.rotate(sd * mv * 13, W * (sd > 0), H)
                P = to_path([pts])
                if d >= 0:
                    fz = np.zeros_like(pts)
                    fz[:len(L), 0] = -sd * (20 + 26 * np.abs(gaussian_filter(np.random.default_rng(3 + sd).normal(0, 1, len(L)), 2.5)) * 1.6)
                    e = to_path([pts + fz])
                    c.drawPath(e, skia.Paint(Color=rgba((20, 20, 30), .30), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
                    c.drawPath(e, skia.Paint(Color=rgba(PORC), AntiAlias=True))
                c.save()
                c.clipPath(P, skia.ClipOp.kIntersect, True)
                c.drawImage(img, 0, 0)
                c.restore()
                c.restore()
            if d < 0:
                m = max(3, int(len(L) * rip))
                D.key('rip')
                D.line(dense(L[:m]), PORC, 26, passes=2, alpha=1, amp=2)
                D.line(dense(L[:m]), INK, 7, passes=1, amp=2)
            done = True
        elif j in BLEED and -7 <= d < 8:
            a, b = surf(), surf()
            scene(a.getCanvas(), j - 1, f)
            D = scene(b.getCanvas(), j, f)
            m, ring = bleed_mask(ss(d + .5, -7, 8) * .5 + seg(d + .5, -7, 8) * .5)
            A, B = (q.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) for q in (a, b))
            o = A * (1 - m) + B * m
            o[..., :3] = o[..., :3] * (1 - .5 * ring) + np.array(BLUED) * .5 * ring
            o[..., 3] = 255
            c.drawImage(skia.Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType), 0, 0)
            D = Drawer(c, f, T, 3)
            done = True
        if done:
            break
    if not done:
        D = scene(c, i, f)
    left = TOTAL - 1 - f
    dark = 1 - seg(left, 0, 11) if left < 11 else 0
    finish(D, T, ss(dark))
    if 0 < left < 11:          # the little light is the last thing to go
        D.glow(540, 1135, 210, GOLD, .75 * math.sin(math.pi / 2 * seg(left, 0, 8)) * ss(dark))
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


def main():
    if sys.argv[1] == '--still':
        from PIL import Image
        fr = [int(x) for x in sys.argv[2].split(',')]
        k = float(sys.argv[4]) if len(sys.argv) > 4 else .3
        with Pool(4) as p:
            ims = [Image.fromarray(np.ascontiguousarray(x)).resize((int(W * k), int(H * k)), Image.LANCZOS) for x in p.map(frame, fr, 1)]
        cols = min(len(ims), 6 if k < .4 else 4)
        rows = -(-len(ims) // cols)
        o = Image.new('RGB', (cols * (ims[0].width + 8), rows * (ims[0].height + 8)), 'black')
        for i, im in enumerate(ims):
            o.paste(im, ((i % cols) * (im.width + 8), (i // cols) * (im.height + 8)))
        o.save(sys.argv[3])
        return
    out, audio = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if audio:
        cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            '-vf', 'scale=out_color_matrix=bt709', '-t', f'{TOTAL / FPS}', '-movflags', '+faststart', out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i, x in enumerate(p.imap(frame, range(TOTAL), 2)):
            ff.stdin.write(np.ascontiguousarray(x).tobytes())
            if i % 60 == 0:
                print(i, '/', TOTAL, flush=True)
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == '__main__':
    main()
