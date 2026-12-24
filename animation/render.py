"""Render a film.  FILM=red_thread|best_enemy python render.py out.mp4 [--audio audio.wav] [--jobs 4]
   python render.py --stills dir beat beat ...   (contact frames for checking)"""
import sys, os, subprocess, argparse, math
from multiprocessing import Pool
import numpy as np, cv2
import engine as E
from engine import *
import importlib
SHOTS = importlib.import_module({'red_thread': 'scenes', 'best_enemy': 'scenes_enemy'}[os.environ.get('FILM', 'red_thread')]).SHOTS

STARTS = [s[0] * 4.0 for s in SHOTS] + [BARS * 4.0]
def run(i, t, dev=True):
    L = E.Layers(t); SHOTS[i][1](L, L.b - STARTS[i])
    return L, (E.develop(L) if dev else None)
def window(kind, ln):
    return (-.5 * ln, .5 * ln) if kind.startswith(('swing', 'shake', 'coin')) else (-.2 * ln, .8 * ln)
def frame(n):
    t = n / FPS; b = t / BEAT + 1e-6
    i = max(k for k in range(len(SHOTS)) if STARTS[k] <= b)
    tr = None
    for j in (i, i + 1):
        if 0 < j < len(SHOTS) and SHOTS[j][2] != 'cut':
            a, z = window(SHOTS[j][2], SHOTS[j][3]); k = (b - STARTS[j] - a) / (z - a)
            if 0 <= k < 1: tr = (j, k)
    if tr:
        j, k = tr; A, ia = run(j - 1, t); B, ib = run(j, t); kd = SHOTS[j][2]
        if kd == 'swing': img = tr_swing(ia, ib, k, 1)
        elif kd == 'swing-': img = tr_swing(ia, ib, k, -1)
        elif kd == 'coin': img = tr_coin(ia, ib, k)
        elif kd == 'tear': img = tr_tear(ia, ib, k)
        elif kd == 'shake': img = tr_shake(ia, ib, k)
        else: img = tr_bleed(ia, ib, k, {'bleed': (.42, .20, .55), 'bleed_light': (.95, .55, .45), 'bleed_cold': (.08, .38, .50)}[kd])
        L = A if k < .5 else B; night = lerp(A.night, B.night, k); L.fade = 0
    else:
        L, img = run(i, t); night = L.night
    # the thread never cuts: across every edit it glides from one shape to the next
    P, ta, tw = L.thread, L.thread_a, L.thread_w; jolt = L.jolt
    for j in (i, i + 1):
        if 0 < j < len(SHOTS):
            q = (b - STARTS[j] + .22) / .60
            if 0 <= q < 1:
                A = run(j - 1, t, False)[0]; B = run(j, t, False)[0]; k = smooth(q); m = max(len(A.thread), len(B.thread))
                P = lerp(resample(A.thread, m), resample(B.thread, m), k); ta = lerp(A.thread_a, B.thread_a, k); tw = lerp(A.thread_w, B.thread_w, k); jolt = lerp(A.jolt, B.jolt, k) + 1.2 * math.sin(math.pi * q)
    P = vibrate(P, b, 9 * jolt)
    if L.fade > 0: img = (img * (1 - L.fade)).astype(np.uint8)
    return E.draw_thread(img, P, b, night, ta, tw)

def work(n): return n, cv2.cvtColor(frame(n), cv2.COLOR_RGB2BGR).tobytes()
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--audio'); ap.add_argument('--jobs', type=int, default=os.cpu_count()); ap.add_argument('--crf', default='20')
    ap.add_argument('--stills', nargs='*', type=float); a = ap.parse_args()
    if a.stills:
        os.makedirs(a.out, exist_ok=True)
        with Pool(a.jobs) as p:
            for b, im in zip(a.stills, p.imap(frame, [round(b * BEAT * FPS) for b in a.stills])): cv2.imwrite(f'{a.out}/b{b:06.2f}.jpg', im[..., ::-1], [1, 92])
        return
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if a.audio: cmd += ['-i', a.audio, '-c:a', 'aac', '-b:a', '256k']
    cmd += ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'fast', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-frames:v', str(NFRAMES), a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(a.jobs) as p:
        for n, buf in p.imap(work, range(NFRAMES), chunksize=2):
            ff.stdin.write(buf)
            if n % 120 == 0: print(f'{n}/{NFRAMES}', flush=True)
    ff.stdin.close(); sys.exit(ff.wait())
if __name__ == '__main__': main()
