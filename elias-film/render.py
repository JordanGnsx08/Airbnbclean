"""python3 render.py still t1 t2 ...   |   python3 render.py movie out.mp4 [audio.wav]     (env OUT = work dir, CRF)"""
import sys, os, subprocess, multiprocessing as mp
from brush import *
FPS = 12
SIGN = os.environ.get('SIGN') == '1'      # adds a 3 s hand-lettered end card
TOTAL = 63 if SIGN else 60


def view(i, u):
    """tall format: which part of the stage the phone sees (centre x, centre y, scale)"""
    if i == 0: return 740, 350, 1.2
    if i in (1, 2): return 960, 600, 1.15
    if i == 3: return 1250, 560, 1.3
    if i == 4: return (960, 600, 1.15) if u < 3.98 else (960, 590, 1.0)
    if i == 5 or (i == 6 and u < 3 - 1e-6): return 960, 540, 1.1
    if i == 6: return 960, 500, 1.1
    if i == 7: return (960, 540, 1.15) if u < 3 - 1e-6 else (700, 560, 1.15)
    if i == 8: return 985, 545, 1.15
    return 1000, 510, .88


def shots():
    from shots_a import shot1, shot2, shot3, shot4, shot5
    from shots_b import shot6, shot7, shot8, shot9, shot10
    # start, function, cross-dissolve half-length (0 = hard cut on the beat)
    return [(0, shot1, 0), (5, shot2, .34), (10, shot3, .17), (16, shot4, .42), (21, shot5, 0), (27, shot6, 0), (34, shot7, 0),
            (40, shot8, 0), (46, shot9, .25), (53, shot10, .42)]


def draw(f):
    init_textures()
    t = f / FPS
    G.boil = f // 2
    s = skia.Surface(OW, OH); c = s.getCanvas(); c.clear(rgba(INK))
    S = shots()
    for i, (t0, fn, x) in enumerate(S):
        end, xo = (S[i + 1][0], S[i + 1][2]) if i + 1 < len(S) else (60, 0)
        if t < t0 - x - 1e-6 or t >= end + xo - 1e-6: continue
        a = 1 if x == 0 else ss(t, t0 - x, t0 + x)
        G.count = 0
        c.save()
        if VERT:
            vx, vy, vs = view(i, t - t0)
            c.translate(OW / 2, OH / 2); c.scale(vs, vs); c.translate(-vx, -vy)
        if a < 1:
            with group(c, a): fn(c, t - t0)
        else:
            fn(c, t - t0)
        c.restore()
    k = ss(t, 0, .8)                                         # opens from paper-dark
    if k < 1: c.drawPaint(skia.Paint(Color=rgba((8, 10, 20), 1 - k)))
    finish(c, f)
    e = ss(t, 59.0, 59.95)
    if e > 0: c.drawPaint(skia.Paint(Color=rgba((0, 0, 0), e)))
    if SIGN and t >= 60 - 1e-6:
        from lettering import signature
        signature(c, t - 60)
    return s


def chunk(a):
    f0, f1, path = a
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{OW}x{OH}', '-r', '12', '-i', '-',
                          '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(draw(f).toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait()
    return path


def still(t):
    draw(int(round(float(t) * FPS))).makeImageSnapshot().save(f"{os.environ.get('OUT', '.')}/s{float(t):05.2f}.png", skia.kPNG)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        with mp.Pool(4) as p: p.map(still, sys.argv[2:], 1)
    else:
        out, audio = sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
        tmp = os.environ.get('OUT', '.')
        n = 24; N = FPS * TOTAL
        jobs = [(i * N // n, (i + 1) * N // n, f'{tmp}/c{i:02d}.mkv') for i in range(n)]
        with mp.Pool(4) as p:
            for q in p.imap(chunk, jobs, 1): print(q, flush=True)
        open(f'{tmp}/list.txt', 'w').writelines(f"file '{os.path.abspath(j[2])}'\n" for j in jobs)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt'] + (['-i', audio] if audio else [])
        # 12 drawings per second, each held for two frames of a 24 fps file ("on twos")
        cmd += ['-r', '24', '-c:v', 'libx264', '-preset', 'medium', '-crf', os.environ.get('CRF', '21'), '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
        cmd += (['-c:a', 'aac', '-b:a', '256k', '-t', str(TOTAL)] if audio else []) + [out]
        subprocess.check_call(cmd)
