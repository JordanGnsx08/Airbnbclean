"""Original score, synthesised from scratch: 145 BPM trap/drill drums, sparse piano, cold pads."""
import sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; BEAT = 60 / 145; BARS = 85; N = int(SR * BARS * 4 * BEAT); TAIL = SR * 2
R = np.random.default_rng(145)
bus = {k: np.zeros((N + TAIL, 2)) for k in ('drums', 'bass', 'piano', 'pad', 'fx')}
def t_(d): return np.arange(int(d * SR)) / SR
def filt(x, f, kind='low', o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x, axis=0)
def put(b, x, beat, g=1., pan=0.):
    i = int(beat * BEAT * SR)
    if i < 0 or i >= N: return
    if x.ndim == 1: x = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414
    m = min(len(x), N + TAIL - i); bus[b][i:i + m] += x[:m] * g
def hz(n): return 440 * 2 ** ((n - 69) / 12)
# ---- drums
def kick():
    t = t_(.42); f = 44 + 130 * np.exp(-t * 34); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5); x[:200] += R.standard_normal(200) * .3 * np.linspace(1, 0, 200); return np.tanh(x * 1.9)
def snare(d=.24):
    t = t_(d); n = filt(R.standard_normal(len(t)), [1100, 9000], 'band') * np.exp(-t * 17); return np.tanh(1.5 * (n + .5 * np.sin(2 * np.pi * (185 + 50 * np.exp(-t * 60)) * t) * np.exp(-t * 24)))
def clap():
    t = t_(.3); e = sum(np.where(t > d, np.exp(-(t - d) * k), 0) for d, k in ((0, 180), (.011, 180), (.023, 20))); return filt(R.standard_normal(len(t)), [900, 5200], 'band') * e * .8
def hat(d=.045, op=False): t = t_(.26 if op else .09); return filt(R.standard_normal(len(t)), 7600, 'high') * np.exp(-t / (d * 2.2 if op else d * .5))
def rim(): t = t_(.06); return (np.sin(2 * np.pi * 1700 * t) + .6 * np.sin(2 * np.pi * 2550 * t)) * np.exp(-t * 90)
KICK, SN, CL, HH, OH, RIM = kick(), snare(), clap(), hat(), hat(.05, True), rim()
KT = []
def K(b, g=1.): put('drums', KICK, b, .95 * g); KT.append(b)
def S(b, g=1.): put('drums', SN, b, .5 * g); put('drums', CL, b, .5 * g)
def H(b, g=1., pan=.15): put('drums', HH, b, .30 * g, pan)
def s808(b, note, beats, g=1., to=None):
    d = beats * BEAT; t = t_(d); f = np.full(len(t), hz(note))
    if to is not None: k = int(len(t) * .55); f[k:] = hz(note) * (hz(to) / hz(note)) ** np.clip(np.linspace(0, 2.2, len(t) - k), 0, 1)
    e = np.minimum(1, t * 300) * np.exp(-t * 1.1) * np.minimum(1, (d - t) * 60); put('bass', np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2.1) * e, b, .50 * g)
# ---- pitched
def piano(note, d=3.4, v=1.):
    t = t_(d); f = hz(note); x = np.zeros(len(t))
    for h in range(1, 11):
        fh = f * h * np.sqrt(1 + .0005 * h * h)
        if fh > 9000: break
        for dt in (-.35, .3): x += np.sin(2 * np.pi * (fh + dt * h * .4) * t + h) * np.exp(-t * (.9 + h * .55 * (f / 260) ** .4)) / h ** (1.55 - .25 * v)
    n = filt(R.standard_normal(1200), 1800) * np.linspace(1, 0, 1200) ** 2 * .5; x[:1200] += n; return x * np.minimum(1, t * 700) * .22 * v
def pad(notes, beats, bright=900):
    d = beats * BEAT + .9; t = t_(d); o = np.zeros((len(t), 2))
    for n in notes:
        for k in range(5):
            f = hz(n) * (1 + (k - 2) * .0032); ph = R.random(); saw = 2 * ((f * t + ph) % 1) - 1; p = (k - 2) / 2.4; o[:, 0] += saw * (1 - p) * .5; o[:, 1] += saw * (1 + p) * .5
    air = filt(R.standard_normal((len(t), 2)), [2500, 6000], 'band') * .25; o = filt(o, bright, o=2) + air
    return o * (np.minimum(1, t / .7) * np.minimum(1, (d - t) / .85))[:, None] * .045
CH = {'Fm': (29, [53, 56, 60, 67]), 'Db': (25, [49, 56, 60, 65]), 'Bbm': (34, [46, 53, 58, 61]), 'Cm': (24, [48, 55, 58, 63]), 'Ab': (32, [51, 56, 60, 63]), 'Eb': (27, [51, 55, 58, 65]), 'DbM': (25, [53, 56, 60, 63])}
PROG = ['Fm', 'Db', 'Bbm', 'Cm']
def chord(bar): return (['DbM', 'Ab', 'Eb', 'Ab'][min(3, (bar - 77) // 2)]) if bar >= 77 else PROG[(bar // 2) % 4]
MEL = {'Fm': [72, 68, 67], 'Db': [68, 65, 60], 'Bbm': [70, 65, 61], 'Cm': [67, 63, 60], 'DbM': [72, 68, 65], 'Ab': [75, 72, 68], 'Eb': [70, 67, 70]}
# ---- effects
def noise_sweep(beats, f0, f1, up=True):
    d = beats * BEAT; n = int(d * SR); x = R.standard_normal((n, 2)); o = np.zeros((n, 2)); B = 24
    for i in range(B):
        a, b = n * i // B, n * (i + 1) // B; f = f0 * (f1 / f0) ** (i / B); o[a:b] = filt(x[max(0, a - 2000):b], [f * .6, min(f * 1.6, 20000)], 'band')[-(b - a):]
    e = np.linspace(0, 1, n) ** 2; return o * (e if up else e[::-1])[:, None]
def crack(n=26, d=.5):
    x = np.zeros((int(SR * (d + .3)), 2))
    for _ in range(n):
        i = int(R.random() ** 2.2 * d * SR); L = int(SR * .05); t = np.arange(L) / SR; f = R.uniform(1400, 7500); c = (np.sin(2 * np.pi * f * t) + R.standard_normal(L) * .8) * np.exp(-t * R.uniform(90, 400)); p = R.random(); x[i:i + L, 0] += c * p; x[i:i + L, 1] += c * (1 - p)
    return x * .5
def boom(d=2.6): t = t_(d); return np.tanh(np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 9)) / SR) * 1.8) * np.exp(-t * 1.7) + filt(R.standard_normal(len(t)), 300) * np.exp(-t * 5) * .8
def drip(f=1500): t = t_(.16); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.minimum(1, t * 16))) / SR) * np.exp(-t * 34)
def heart(b, g=1.): 
    for o, v in ((0, 1), (.55, .7)): t = t_(.28); put('drums', np.sin(2 * np.pi * np.cumsum(46 + 34 * np.exp(-t * 30)) / SR) * np.exp(-t * 15), b + o, .8 * g * v)
def wind(b0, b1, g):
    n = int((b1 - b0) * BEAT * SR); t = np.arange(n) / SR; x = filt(R.standard_normal((n, 2)), [260, 1100], 'band'); lf = .55 + .45 * np.sin(2 * np.pi * .13 * t + 1) * np.sin(2 * np.pi * .071 * t); put('fx', x * (lf * np.minimum(1, t) * np.minimum(1, t[::-1]))[:, None], b0, g)

# =================================================== arrangement
GAIN = lambda bar: dict(A=.9, B=1., C=1., D=.9)['A']
for bar in range(0, 85, 2):
    r, ns = CH[chord(bar)]; g = 1.
    if 8 <= bar < 16: g = .75
    if 24 <= bar < 26: g = .6
    if bar >= 77: g = 1.25
    n = min(2, 85 - bar); put('pad', pad(ns, n * 4, 700 if bar < 8 else 1500 if 56 <= bar < 68 else 1000 if bar < 77 else 1700), bar * 4, g); put('pad', pad([ns[0] - 12], n * 4, 400), bar * 4, .8 * g)
for bar in range(85):                                        # sparse piano
    c = chord(bar); m = MEL[c]; r, ns = CH[c]; b = bar * 4; quiet = 24 <= bar < 26
    if quiet: continue
    if bar in range(8, 16) or bar in range(56, 68):
        if bar % 2 == 0: put('piano', piano(m[0], 2), b, .55, -.2); put('piano', piano(m[1], 2), b + 1.5, .45, .2); put('piano', piano(m[2], 2), b + 3, .45, 0)
        if bar >= 62: put('piano', piano(m[bar % 3] + 12, 1.6), b + 2, .4, .3)
        continue
    if bar % 2 == 0:
        put('piano', piano(ns[0] - 12, 5), b, .9, -.15); put('piano', piano(m[0], 4), b, .9, .1); put('piano', piano(m[1], 4), b + 2.5, .7, .2)
    else:
        put('piano', piano(m[2], 4), b + 1, .75, .05)
        if bar >= 72: put('piano', piano(m[0] + 12, 4, .7), b + 2.5, .4, .3)
def verse(bar, hats=1., bass=True, k=1.):                    # half-time: snare on 3
    b = bar * 4; r = CH[chord(bar)][0]; K(b, k); K(b + (2.75 if bar % 2 else 1.5), .8 * k); S(b + 2, k)
    if bar % 4 == 3: K(b + 3.5, .7 * k)
    if hats:
        for i in range(8): H(b + i * .5, hats * (1 if i % 2 == 0 else .6))
        for i in range(3): H(b + (3.5 if bar % 2 else 1.5) + i / 6, hats * (.5 + .15 * i), -.25)
        put('drums', RIM, b + 3.25, .10 * hats, .4)
    if bass:
        s808(b, r + 12 if r < 28 else r, 1.45, 1); s808(b + (2.75 if bar % 2 else 1.5), r + 12 if r < 28 else r, 1.2, .9, (r + 12 if r < 28 else r) + (5 if bar % 2 else 0))
def chorus(bar, lvl=1.):                                     # double-time: snare on 2 and 4
    b = bar * 4; r = CH[chord(bar)][0]; r = r + 12 if r < 28 else r
    for x in (0, .75, 2, 2.75) + ((3.5,) if bar % 2 else ()): K(b + x, lvl)
    for x in (1, 3): S(b + x, lvl)
    for i in range(16): H(b + i * .25, lvl * (1 if i % 4 == 0 else .72 if i % 2 == 0 else .45), .2 * (-1) ** i)
    for i in range(6): H(b + 3.5 + i / 12, lvl * (.3 + .1 * i), -.3)
    put('drums', OH, b + 1.5, .22 * lvl, .3); put('drums', OH, b + 3.5, .18 * lvl, -.3); s808(b, r, .72, 1); s808(b + .75, r, 1.2, .9); s808(b + 2, r + 3, .72, .9); s808(b + 2.75, r, 1.2, 1, r + (12 if bar % 2 else 7))
def stut(b, n=4, step=.125, f=900):                          # glitch stutters
    t = t_(step * BEAT * .8); x = np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 20) * .4 + filt(R.standard_normal(len(t)), 3000, 'high') * .5
    for i in range(n): put('fx', x * (1 - i / n * .6), b + i * step, .16, .5 * (-1) ** i)
wind(0, 34, .10); wind(66 + 0, 100, .06); wind(24 * 4, 26 * 4, .55); wind(47 * 4, 49 * 4, .12); wind(68 * 4, 77 * 4, .22)
for bar in range(2, 8): verse(bar, 0 if bar < 4 else .8, bar >= 4, .55 if bar < 4 else .9)
put('fx', noise_sweep(4, 400, 7000), 28, .35); put('fx', crack(40), 31.5, .8); put('fx', boom(), 32, .75)
for bar in range(8, 16): chorus(bar)
for b in (32, 40, 41.5, 44, 46, 48, 51.5, 54.5, 56, 58.5, 60): stut(b)
put('fx', noise_sweep(3, 6000, 400, False), 64, .35)
for bar in range(16, 22): heart(bar * 4, .9); heart(bar * 4 + 2, .8)
for i in range(8): put('fx', crack(8 + i * 3, .16), 72 + i, .35 + .05 * i); 
put('fx', noise_sweep(4, 500, 8000), 84, .3); put('fx', crack(44), 87.5, .8); put('fx', boom(), 88, .7)
for bar in range(22, 24): chorus(bar, .85)
put('fx', noise_sweep(8, 5200, 160, True), 96, .55)          # the fall
t = t_(8 * BEAT); put('fx', np.sin(2 * np.pi * np.cumsum(420 * (60 / 420) ** (t / t[-1])) / SR) * np.linspace(.2, 1, len(t)) * .12, 96)
for i in range(2): put('drums', KICK, 96 + 4 * i, .6)
put('fx', boom(3.4), 104, 1.25); put('fx', crack(50, .6), 104, .8)     # "touché le FOND"
for b in (106, 108, 110): heart(b, .7)
for bar in range(28, 32): verse(bar, .45, bar >= 29, .7)
for bar in range(32, 40): verse(bar, .7 if bar >= 34 else .5, True, .85)
for bar in range(40, 44): verse(bar, .55, bar % 2 == 0, .8)
for i in range(9): put('fx', drip(1100 + 420 * R.random()), 172 + i * .5 + (0 if i % 2 else .25), .16, R.uniform(-.5, .5))
put('fx', noise_sweep(6.6, 300, 3000), 176, .3); put('fx', drip(700), 182.6, .5); put('fx', boom(1.6), 182.6, .5)
for bar in (46, 47): verse(bar, .6)
for b in range(184, 192, 1): put('fx', crack(16, .3), b, .5 if b % 2 == 0 else .25)
for b in (184, 186, 188, 190): put('fx', boom(1.4), b, .4)
for bar in range(48, 53): verse(bar, 1.)
for bar in range(54, 56): heart(bar * 4, 1); heart(bar * 4 + 2, .8)
put('fx', noise_sweep(3.4, 900, 9500), 212, .28); put('fx', noise_sweep(8, 300, 9000), 216, .35)
for bar in range(56, 68): chorus(bar, .72 + .028 * (bar - 56))
for i, b in enumerate(range(224, 272, 8)): put('fx', boom(2), b, .5 + .07 * i); put('fx', crack(20 + 5 * i), b, .4)
for bar in range(62, 68):
    for x in (0, 2): stut(bar * 4 + x, 4 if bar < 66 else 6)
for bar in range(64, 68): [put('drums', SN, bar * 4 + i * (.5 if bar < 66 else .25), .10 + .10 * i / 16) for i in range(8 if bar < 66 else 16)]
put('fx', noise_sweep(16, 300, 10000), 256, .5); put('fx', crack(60, .9), 271.5, 1); put('fx', boom(4), 272, 1.1)
for bar in range(68, 77): heart(bar * 4, .85); heart(bar * 4 + 2, .6)
for bar in range(70, 77): put('drums', RIM, bar * 4 + 2, .16)
for i in range(40): put('fx', piano(84 + [0, 3, 7, 8, 12][i % 5], 1.4, .8), 296 + i * .28 + .1 * R.random(), .10, R.uniform(-.8, .8))
for bar in range(79, 85): heart(bar * 4, .5)
for bar in range(81, 85): put('drums', RIM, bar * 4 + 2, .12)
for i in range(26): put('fx', piano(80 + [0, 4, 7, 11, 12][i % 5], 1.6, .8), 316 + i * .3, .07, R.uniform(-.8, .8))
put('fx', noise_sweep(11, 500, 7000), 328, .16)
for i, b in enumerate((328, 329, 330, 331, 335, 336, 337)):      # J.O.S
    put('piano', piano(68, 2.4), b, .55, -.1); put('piano', piano(75 if i % 2 else 72, 2.4), b, .5, .1); put('piano', piano(44, 3), b, .5); put('drums', KICK, b, .28)
for n, o in ((56, 0), (63, 0), (68, .02), (72, .04), (75, .06)): put('piano', piano(n, 4), 337 + o, .6, 0)
# =================================================== mix
def verb(x, d, pre=.02):
    n = int(d * SR); t = np.arange(n) / SR; ir = R.standard_normal((n, 2)) * np.exp(-t * 6.2 / d)[:, None]; ir = filt(filt(ir, 5200), 220, 'high'); ir /= np.sqrt((ir ** 2).sum(0)); y = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); return np.roll(y, int(pre * SR), 0)
duck = np.ones(N + TAIL); e = 1 - .55 * np.exp(-np.arange(int(.3 * SR)) / SR * 11)
for b in KT: i = int(b * BEAT * SR); duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[:len(duck[i:i + len(e)])])
d = duck[:, None]
stems = dict(drums=bus['drums'] * .85, bass=bus['bass'] * .72 * np.sqrt(d), pad=(bus['pad'] * 1.0 + verb(bus['pad'], 3.5) * .45) * d, piano=bus['piano'] * .62 + verb(bus['piano'], 3.2) * .30)
for k, v in stems.items(): print(k, [round(float(20 * np.log10(np.sqrt((v[int(a * 4 * BEAT * SR):int(b * 4 * BEAT * SR)] ** 2).mean()) + 1e-6)), 1) for a, b in ((0, 4), (8, 16), (16, 22), (26, 29), (32, 40), (56, 68), (68, 77), (77, 85))])
mix = sum(stems.values()) + bus['fx'] * .75 + verb(bus['fx'], 2.6) * .35 + verb(bus['drums'], .9) * .10
mix = filt(mix, 26, 'high'); L = np.percentile(np.abs(mix), 99.8); mix = np.tanh(mix / L * .9) * .92
end = int(339 * BEAT * SR); f = int(.012 * SR); mix[end - f:end] *= np.linspace(1, 0, f)[:, None]; mix[end:] = 0      # black = silence
mix = mix[:N]; print('peak', np.abs(mix).max(), 'rms', np.sqrt((mix ** 2).mean()))
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype('<i2').tobytes()); w.close()
