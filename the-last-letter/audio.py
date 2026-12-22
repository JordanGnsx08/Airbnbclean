"""Score and foley for The Last Letter, synthesised from scratch. python3 audio.py out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
from scipy.io import wavfile
MASTER = 1.45; SR = 48000; D = 55.0; N = int(SR * D); R = np.random.default_rng(7)
dry = np.zeros((N + SR * 4, 2)); wet = np.zeros_like(dry)
STEM = {}
def add(x, t, g=1., pan=0., rv=.25):
    nm = sys._getframe(1).f_code.co_name; STEM.setdefault(nm, np.zeros(N + SR * 4)); j = int(max(t, 0) * SR); xx = x[:len(dry) - j] * g; STEM[nm][j:j + len(xx)] += xx
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(dry) - i]; a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)], 1) * g
    dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * rv
T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def res(x, f, q):  # two-pole resonator
    w = 2 * np.pi * f / SR; r = np.exp(-w / (2 * q)); return lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], x)
def hann(n, a, b): e = np.ones(n); a = max(1, int(a * SR)); b = max(1, int(b * SR)); a = min(a, n); b = min(b, n); e[:a] *= .5 - .5 * np.cos(np.pi * np.arange(a) / a); e[-b:] *= .5 + .5 * np.cos(np.pi * np.arange(b) / b); return e
# ---- felt piano: soft hammer, slightly detuned strings, inharmonic partials, key thump
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
def piano(n, t, v=.5, d=4.5):
    f = hz(n); t += R.normal(0, .012); x = T(d); y = np.zeros(len(x)); B = .0004 * (f / 260) ** .8
    for k in range(1, 13):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 6000: break
        a = np.exp(-(k - 1) * (.95 - .35 * v)) * (1 if k != 2 else .8) / (1 + (fk / 2300) ** 2); dec = (3.4 * (220 / f) ** .45) / (1 + .42 * (k - 1))
        for dt in (-.35, .3): y += a * np.sin(2 * np.pi * (fk + dt * k ** .5) * x + R.uniform(0, 6.28)) * (.75 * np.exp(-x / (dec * .35)) + .4 * np.exp(-x / dec))
    y *= (1 - np.exp(-x / (.006 + .006 * (1 - v)))); y *= hann(len(x), .001, 1.2)
    th = lp(R.normal(0, 1, int(.09 * SR)), 260) * np.exp(-T(.09) / .02); y[:len(th)] += th * .55; ft = bp(R.normal(0, 1, int(.05 * SR)), 900, 2600) * np.exp(-T(.05) / .012); y[:len(ft)] += ft * .06
    add(y, t, .115 * v, np.clip((np.log2(f / 260)) * .22, -.45, .45), .55)
def phrase(t, notes, v, step=.75):
    for i, n in enumerate(notes.split()):
        if n != '-': piano(n, t + i * step, v * (1 - .06 * (i % 2)) + R.normal(0, .015))
def low(t, notes, v=.42):
    for i, n in enumerate(notes.split()): piano(n, t + i * .035, v * (1 - .12 * i), 6)
low(1.5, 'D3 A3'); phrase(1.5, 'F#4 E4 D4', .5); low(4.5, 'B2 F#3'); phrase(4.5, 'A4 F#4 E4', .5)
low(7.5, 'G2 D3'); phrase(7.5, 'D5 B4 A4', .48); low(10.5, 'A2 E3', .36); phrase(10.5, 'E4 A4', .4); piano('D5', 12.3, .34); piano('F#5', 12.62, .3)
low(14.25, 'E3 B3', .4); phrase(14.25, 'G4 F#4 D4 A4', .46)
for t, b, m in [(18, 'D3 A3 D4 A3', 'F#4 E4 D4 A4'), (21, 'G2 D3 B3 D3', 'B4 A4 G4 -'), (24, 'B2 F#3 D4 F#3', 'D4 E4 F#4 -')]: phrase(t, b, .33); phrase(t, m, .52)
phrase(27, 'E3 B3', .28, 1.5); phrase(26.25, 'B5 - F#5 - E5', .3); phrase(29.25, 'G2 D3', .34); phrase(29.25, 'B4 A4', .46); phrase(30.75, 'A2 E3', .34); phrase(30.75, 'E4 - A4', .44)  # stops with his feet, unresolved
piano('B2', 37.0, .36, 6); piano('F#3', 37.05, .22, 6); piano('G2', 38.75, .3, 6)
low(47.7, 'D3 A3', .36); phrase(47.7, 'F#4 E4 D4', .42, .8); low(50.1, 'G2 D3 B3', .42); phrase(50.1, 'D5 B4 A4', .5, .8); low(52.4, 'D2 A2 D3 F#3 A3', .6)
for i, n in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5']): piano(n, 52.45 + i * .11, .5 - .04 * i, 6)
# ---- the one held string note: opens with the envelope (39.72), carries the drawing, lets go into the piano
d = 11.2; x = T(d); f = 440. * (1 + .0035 * np.sin(2 * np.pi * np.cumsum(np.full(len(x), 1 / SR)) * 5.1) * np.clip((x - 1.4) / 2, 0, 1) + .0009 * lp(R.normal(0, 1, len(x)), 6) * 30); ph = 2 * np.pi * np.cumsum(f) / SR
s = sum(np.sin(k * ph + k) / k ** 1.25 * (1 if k < 9 else .6) for k in range(1, 22)); s = .55 * s + 1.1 * res(s, 470, 6) * .3 + res(s, 1050, 7) * .5 + res(s, 2700, 6) * .25 + bp(R.normal(0, 1, len(x)), 1800, 5200) * .035
s = lp(s, 4200) * np.interp(x, [0, 1.6, 3.6, 5.2, 7.2, 9.0, d], [0, .35, .8, 1, .8, .4, 0]) ; add(s, 39.72, .034, .12, .8)
s2 = sum(np.sin(k * ph / 2 + 2 * k) / k ** 1.5 for k in range(1, 16)); add(lp(s2, 1500) * np.interp(x, [0, 3, 6, 9, d], [0, 0, .5, .35, 0]), 39.72, .022, -.2, .8)
# ---- wind in grass
n = N; w = R.normal(0, 1, (n, 2)); t = np.arange(n) / SR
gust = .5 + .28 * np.sin(t * 1.25 * .5) + .18 * np.sin(t * 1.1 + 1) + .12 * np.sin(t * 2.3 + 2); win = np.interp(t, [23.8, 25.4, 28, 29.4], [0, 1, 1, 0]); lev = np.interp(t, [0, 1.5, 14, 14.4, 17.9, 18.2, 33, 33.3, 36, 37.5, 41.5, 42.2, 45.6, 47, 55], [0, 1, 1, .55, .55, 1, 1, .7, .8, .95, .8, .35, .35, .8, .7])
for c in (0, 1):
    body = bp(w[:, c], 180, 900); hiss = bp(w[:, 1 - c], 2600, 7600); sh = lp(np.abs(R.normal(0, 1, n)), 9); sh /= sh.mean(); dry[:n, c] += lev * (body * .034 * (gust + .2) + hiss * .021 * gust * sh * (1 - .7 * win))
    cen = R.normal(0, 1, n); how = sum(res(cen, f0, 28) * (.5 + .5 * np.sin(t * r + p)) for f0, r, p in [(390, .9, 0), (520, .7, 2 + c), (705, 1.2, 4)]); dry[:n, c] += win * how * .05
# ---- his joints: stick-slip creak through a tin body
def creak(t, d=.3, f0=95, f1=150, g=1., pan=0., rv=.3, tone=1.):
    x = T(d); u = x / d; f = f0 + (f1 - f0) * u ** 1.3 + 9 * lp(R.normal(0, 1, len(x)), 18) * 20; p = np.cumsum(f) / SR; e = np.diff(np.floor(p + .0), prepend=0) * (1 + .5 * R.normal(0, 1, len(x))); y = sum(a * res(e, fr * tone, q) for fr, q, a in [(610, 14, 1.), (1130, 20, .9), (1790, 24, .55), (2900, 22, .4)]); y *= np.sin(np.pi * np.clip(u, 0, 1)) ** .7; add(y / (np.abs(y).max() + 1e-9), t, .19 * g, pan, rv)
def thud(t, g=1., pan=0., rv=.2, f=74): x = T(.22); add((np.sin(2 * np.pi * (f * x + 14 * (1 - np.exp(-x * 40)) / 40)) * np.exp(-x / .05) + lp(R.normal(0, 1, len(x)), 500) * np.exp(-x / .02) * .7) * hann(len(x), .002, .05), t, .2 * g, pan, rv)
def clank(t, fs, d=.25, g=1., pan=0., rv=.35): x = T(d * 5); add(sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x / (d / (1 + .3 * i))) / (1 + .4 * i) for i, f in enumerate(fs)) * (1 - np.exp(-x / .0007)) * hann(len(x), .0005, .1), t, .065 * g, pan, rv)
def noise(t, d, lo, hi, g=1., pan=0., rv=.2, atk=.01, rel=None, grain=0):
    y = bp(R.normal(0, 1, int(d * SR)), lo, hi) * hann(int(d * SR), atk, rel or d * .7)
    if grain: q = (R.random(len(y)) < grain / SR).astype(float); q = lfilter([1], [1, -np.exp(-1 / (.004 * SR))], q); y *= np.minimum(q, 1.6)
    add(y, t, .1 * g, pan, rv)
def step(t, foot, g=1., pan=0., rv=.2, kind='path', chain=False):
    hi = foot == 'N'; creak(t - .33, .24, 88 if hi else 70, 140 if hi else 100, .75 * g, pan, rv, 1 if hi else .82); creak(t + .05, .13, 150 if hi else 120, 105 if hi else 84, .35 * g, pan, rv, 1.1 if hi else .9)
    if kind == 'snow': noise(t - .02, .3, 700, 4800, 1.5 * g, pan, rv, .04, .2, 420); thud(t + .02, .5 * g, pan, rv, 60)
    else:
        thud(t, .8 * g, pan, rv); noise(t, .1, 500, 3500, .5 * g, pan, rv, .004); clank(t + .006, [430, 1010, 1730] if hi else [370, 890, 1540], .045, .55 * g, pan, rv)
        if kind == 'leaves': noise(t - .1, .3, 2200, 9000, 1.3 * g, pan, rv, .05, .2, 260)
        if kind == 'wet': noise(t, .2, 300, 1900, 1.2 * g, pan, rv, .02, .15); noise(t + .1, .06, 900, 2600, .6 * g, pan, rv, .02)
    if chain:
        for i in range(5): clank(t - .42 + i * .062, [2300, 3900, 5200], .012, .32 * g, pan, .15)
for i in range(10): g = .10 + .03 * i; step(.375 + .75 * i, 'NF'[i % 2], g, .05, 1.1)
for t0, f, p in [(0, 'N', -.6), (.75, 'F', -.5), (1.5, 'N', -.35), (2.1, 'F', -.2), (2.62, 'N', -.15), (5.62, 'F', 0), (6.35, 'N', .1)]: step(7.5 + t0, f, .95, p)
for i in range(5): step(14.25 + .375 + .75 * i, 'NF'[i % 2], .4, 0, .3)
S4 = [.75, 1.5, 2.25, 3.0, 3.72, 4.2, 6.0, 6.75, 7.5, 8.2, 10.0, 10.75, 11.5, 12.25]
for i, q in enumerate(S4): step(18 + q, 'NF'[i % 2], .9 if q != 4.2 else .5, -.1, .2, 'path' if q < 2.8 else 'leaves' if q < 6.5 else 'snow' if q < 10.5 else 'wet', q > 5.9)
for q, f, p in [(.6, 'F', -.45), (1.35, 'N', -.35), (1.98, 'F', -.3)]: step(30.75 + q, f, .85, p, .2, 'path', True)
def squeak(t, d, f0, f1, g=1., pan=0.): x = T(d); f = np.interp(x / d, [0, .5, 1], [f0, f1, f0 * .92]) * (1 + .02 * np.sin(x * 190)); p = 2 * np.pi * np.cumsum(f) / SR; add((np.sin(p) + .5 * np.sin(2.01 * p) + .25 * np.sin(3.02 * p)) * (.6 + .4 * np.sin(x * 260)) * hann(len(x), .03, .08) , t, .036 * g, pan, .45)
MB = [310, 742, 1290, 2110]; B2 = [196, 455, 830, 1420]
squeak(9.86, .26, 1150, 1720, 1, .2); clank(10.12, MB, .09, 1.1, .2); squeak(10.5, .22, 1600, 1080, .8, .2); clank(10.74, MB, .12, 1.7, .2); thud(10.74, .4, .2)
noise(11.0, .2, 400, 2400, .8, -.05); noise(11.58, .12, 300, 1800, .8, -.05); thud(11.74, .3, -.05, .1, 110); thud(11.99, .3, -.05, .1, 110); clank(12.26, [1450, 3120, 4700], .03, .8, 0); creak(12.3, .3, 120, 75, .9); creak(12.72, .26, 80, 125, .7)
noise(14.3, .35, 1500, 7000, .5, 0, .2, .1, .2, 300)
for a, b in [(15.0, .7), (16.6, .55)]: noise(a, b, 1200, 5200, .22, .2, .2, .2, .3)
clank(21.7, [820, 1710, 2730, 4100], .16, 1.5, -.1); creak(21.78, .5, 160, 60, 1.1); creak(22.15, .4, 70, 120, 1.0)  # belt goes
for i in range(26): clank(22.5 + i * .035 + R.uniform(0, .015), [1900 + R.uniform(-300, 600), 3300, 5100], .014, .55, .0, .2)
for i in range(3): clank(23.12 + i * .16, [980, 2260, 3900], .03, .8, 0)
creak(23.6, .35, 75, 130, 1.)
clank(25.55, [660, 1480, 2590], .2, 1.3, -.1); noise(26.0, .16, 200, 1200, 1.1, -.2, .2, .02); creak(26.2, .4, 70, 110, .9)
LID = [905, 2115, 3480, 5010]; clank(26.72, LID, .35, .9, .1); clank(27.34, [v * .93 for v in LID], .22, 1.7, 0); thud(27.34, .35); clank(27.52, [v * .93 for v in LID], .1, .7, 0)
for i in range(26): t0 = 28.4 + R.uniform(0, 2.4); f = R.uniform(900, 2100); x = T(.09); add(np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x / .018) * hann(len(x), .002, .02), t0, .02 * R.uniform(.3, 1), R.uniform(-.8, .8), .6)
clank(33.62, MB, .03, .8, -.1); squeak(33.72, .38, 760, 1180, 1.6, 0); clank(34.12, B2, .2, 1.6, 0); thud(34.12, .6)
for i in range(7): noise(34.13 + i * .042, .045, 700, 3600, .9, .1, .3, .012, .025)
def chirp(t, notes, g=1., pan=0., rv=.6):  # [(start,dur,f0,f1)]
    for a, dd, f0, f1 in notes: x = T(dd); f = f0 + (f1 - f0) * (x / dd) + 160 * np.sin(2 * np.pi * 38 * x); p = 2 * np.pi * np.cumsum(f) / SR; add((np.sin(p) + .12 * np.sin(2 * p)) * hann(len(x), .012, dd * .5), t + a, .05 * g, pan, rv)
for i in range(3): chirp(34.86 + i * .155, [(0, .07, 3300, 4300), (.05, .05, 4300, 3500)], 1.5, .05, .25)
def song(t, g, pan, k):
    q = np.random.default_rng(k); a = 0; out = []
    for _ in range(q.integers(4, 9)): dd = q.uniform(.05, .16); f = q.uniform(2700, 5200); out.append((a, dd, f, f * q.uniform(.75, 1.3))); a += dd + q.uniform(.02, .11)
    chirp(t, out, g, pan, 1.0)
for i, (t0, g, p) in enumerate([(.9, .5, -.6), (3.4, .4, .7), (5.6, .55, -.3), (6.7, .35, .5), (8.3, .5, .7), (9.6, .3, -.8), (11.3, .4, .5), (13.4, .5, -.6), (16.2, .2, -.7), (18.4, .55, .6), (19.7, .45, -.6), (28.9, .4, .6), (29.9, .55, -.5), (31.1, .5, .6), (32.6, .4, -.7), (49.6, .3, .7), (50.7, .45, .55), (51.5, .4, -.6), (52.1, .6, .6), (52.9, .5, .3), (53.4, .45, -.4)]): song(t0, g, p, 40 + i)
chirp(37.25, [(0, .07, 3500, 3000)], .8, .4, .4); chirp(39.0, [(0, .06, 3100, 3700)], .7, .4, .4)
# ---- lamp: a small filament hum that fails, then comes back warmer than before
x = np.arange(n) / SR; L = np.interp(x, [35.9, 36.1, 36.7, 37.5, 38.15, 39.2, 40.1, 42, 45.7, 45.9, 48.4, 49.55, 50.65, 52.1, 54.6], [0, 1, 1, .55, .15, .1, .3, .45, .5, .25, .15, .5, 1.0, 1.7, 1.7]); fl = np.where((x > 36.8) & (x < 38.6), .8 + .2 * np.sin(x * 38) * np.sin(x * 9.7), 1)
hum = (np.sin(2 * np.pi * 146.8 * x) + .5 * np.sin(2 * np.pi * 293.7 * x + 1) + .22 * np.sin(2 * np.pi * 440.3 * x + 2)) * (1 + .1 * np.sin(x * 7)) * L * fl * .0085; dry[:n] += hum[:, None]; wet[:n] += hum[:, None] * .4
for t0 in (36.85, 37.12, 37.4, 37.95): clank(t0, [3100, 5300], .006, .5, 0, .2)
creak(36.75, .8, 120, 52, .9, -.1); creak(37.9, .5, 66, 48, .6, -.1); creak(39.0, .5, 60, 100, .7, 0)
noise(38.9, .3, 1500, 7000, .5, .1, .2, .1, .2, 260); noise(39.72, .46, 1200, 7600, .75, .1, .25, .05, .2, 800); noise(40.8, .85, 1500, 6500, .75, .1, .25, .2, .3, 500); noise(42.02, .3, 900, 7000, 1.2, 0, .25, .03, .2, 420); noise(42.38, .3, 900, 7000, 1.0, 0, .25, .03, .2, 380)
creak(46.1, .75, 100, 55, 1.1, -.2); creak(46.95, .5, 60, 88, .9, -.2); thud(47.52, 1.1, -.2); clank(47.53, [430, 1010, 1730], .07, .9, -.2); creak(47.7, .35, 110, 60, .6, -.2); creak(50.3, .6, 58, 96, .35, -.2, .5)
# ---- room and master
m = int(2.4 * SR); ir = R.normal(0, 1, (m, 2)) * np.exp(-np.arange(m) / SR / .52)[:, None]; ir = np.stack([lp(ir[:, c], 3600) for c in (0, 1)], 1); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
out = dry[:N] + np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .8
out *= (np.interp(np.arange(N) / SR, [0, .6, 53.6, 54.95, 55], [0, 1, 1, 0, 0]))[:, None]; out = np.stack([sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), out[:, c]) for c in (0, 1)], 1)
out = np.tanh(out * float(MASTER) * 1.1) / 1.1; wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16))
if len(sys.argv) > 2:
    for a in range(0, 55, 5): q = out[a * SR:(a + 5) * SR]; print(f'{a:2d}-{a+5:2d}s rms {20*np.log10(np.sqrt((q**2).mean())+1e-9):6.1f} dB  peak {np.abs(q).max():.2f}')
    for k, v in STEM.items():
        e = np.sqrt(np.convolve(v[::16] ** 2, np.ones(600) / 600, 'same')); print(f'{k:10s} loudest 0.2s {20*np.log10(e.max()+1e-9):6.1f}   median active {20*np.log10(np.median(e[e>1e-4])+1e-9):6.1f}')
