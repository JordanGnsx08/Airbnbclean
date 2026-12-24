"""python render.py OUT.mp4 [--scale 1] [--from BAR --to BAR] [--audio x.wav]
python render.py --stills sheet.png --bars 0.5,2.5,...  [--scale .4]"""
import sys, argparse, subprocess, time
from multiprocessing import Pool
import engine as E
from shots import *

_g = _T = _C = None
_nolyr = '--no-lyrics' in sys.argv
def init(S):
    global _g, _T, _C
    _g = G(S); _T = make_tiles(S); _C = make_cells(S)
def shot_at(i, gb):
    s = TL[i]; b0 = s[0] * 4; n = TL[i + 1][0] * 4 - b0; _g.begin(); q = [v for v in PUNCH.get(s[1], ()) if gb - b0 >= v[0]]
    if q: _g.punch(*q[-1][1:])
    s[1](_g, gb - b0, n, gb); return _g.result()
def frame(f):
    gb = (f + .5) / FPS / BEAT; i = max(k for k in range(len(TL) - 1) if TL[k][0] * 4 <= gb); mix = None
    for k in range(1, len(TL) - 1):
        s = TL[k]
        if s[2] and s[0] * 4 - s[3] <= gb < s[0] * 4 + s[4]: mix = (k, s[2], (gb - s[0] * 4 + s[3]) / (s[3] + s[4]))
        # keep the cut itself exactly on the beat
    if mix:
        k, kind, p = mix; res = merge(shot_at(k - 1, gb), shot_at(k, gb), kind, p, _T, _g.S, _C)
    else: res = shot_at(i, gb)
    if not _nolyr: res = imprint(res, gb, _g.S)
    if res[4].get('black'): return np.zeros((_g.h, _g.w, 3), np.uint8)
    return develop(f, res, _T, _g.S)
def fb(f): return f, frame(f).tobytes()

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('out', nargs='?'); a.add_argument('--scale', type=float, default=1.); a.add_argument('--from', dest='a', type=float, default=0); a.add_argument('--to', dest='b', type=float, default=85)
    a.add_argument('--no-lyrics', action='store_true'); a.add_argument('--audio'); a.add_argument('--stills'); a.add_argument('--bars'); a.add_argument('--cols', type=int, default=6); a.add_argument('--crf', default='17'); a.add_argument('--preset', default='medium'); a.add_argument('--jobs', type=int, default=4); o = a.parse_args()
    if o.stills:
        from PIL import Image
        fs = [int(float(x) * 4 * BEAT * FPS) for x in o.bars.split(',')]
        with Pool(o.jobs, init, (o.scale,)) as p: ims = p.map(frame, fs, chunksize=1)
        while len(ims) % o.cols: ims.append(np.zeros_like(ims[0]))
        Image.fromarray(np.vstack([np.hstack(ims[i:i + o.cols]) for i in range(0, len(ims), o.cols)])).save(o.stills); sys.exit()
    f0, f1 = round(o.a * 4 * BEAT * FPS), min(FRAMES, round(o.b * 4 * BEAT * FPS)); w, h = int(W * o.scale), int(H * o.scale)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-']
    if o.audio: cmd += ['-ss', str(f0 / FPS), '-i', o.audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', o.preset, '-crf', o.crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE); t = time.time()
    with Pool(o.jobs, init, (o.scale,)) as p:
        for f, d in p.imap(fb, range(f0, f1), chunksize=4):
            ff.stdin.write(d)
            if f % 120 == 0: print(f, f1, round(time.time() - t), flush=True)
    ff.stdin.close(); ff.wait()
