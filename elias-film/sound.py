"""Original score + foley, fully synthesised.  python3 sound.py out.wav
Grid: 120 bpm felt in half time (bar = 2 s) so every cut of shots 5-8 lands on a kick or snare."""
import sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt
from scipy.io import wavfile

SR = 48000; T = 61.0; N = int(SR * T)
rng = np.random.default_rng(7)
t = np.arange(N) / SR
dry_, wet_, sub_ = (np.zeros((N, 2)) for _ in range(3))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(bus, x, at, g=1., pan=0.):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n <= 0: return
    a = (pan + 1) * np.pi / 4
    bus[i:i + n, 0] += x[:n] * g * np.cos(a) * 1.41; bus[i:i + n, 1] += x[:n] * g * np.sin(a) * 1.41


def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a, r, p=1.):
    x = tt(d); return np.clip(x / a, 0, 1) ** p * np.clip((d - x) / r, 0, 1) ** p
def curve(pts): p = np.array(pts, float); return np.interp(t, p[:, 0], p[:, 1])


# ------------------------------------------------------------------- music --
CH = [[38, 57, 60, 65, 64], [34, 57, 58, 62, 65], [31, 55, 58, 62, 69], [33, 55, 57, 62, 64]]      # Dm9 Bbmaj7 Gm9 A7sus4
def chord(i): return CH[i % 4]


def pad(m, d, bright=900):
    x = tt(d); y = 0
    for det in (-.07, .0, .06):
        f = hz(m + det); ph = rng.uniform(0, 6.28)
        for h in range(1, 7): y = y + np.sin(2 * np.pi * f * h * x + ph * h) / h ** 1.5 * (1 if f * h < 5000 else 0)
    y *= 1 + .12 * np.sin(2 * np.pi * .23 * x + rng.uniform(0, 6))
    return filt(y, 'low', bright) * env(d, 1.6, 2.0, 1.4)


for i in range(15):
    at = i * 4.
    dark = 420 if at in (24,) else 900 if at < 24 or at >= 44 else 650
    g = .011 if at != 24 else .007
    for k, m in enumerate(chord(i)[1:]): put(wet_, pad(m, 5.6, dark), at - .4, g, (-.6, .5, -.2, .3)[k])
    put(dry_, pad(chord(i)[0] + 12, 5.6, 260), at - .4, g * 1.2)


def piano(m, d=3.4, v=1.):
    x = tt(d); f = hz(m); y = 0
    wow = 2 * np.pi * f * (x + .00045 * np.sin(2 * np.pi * .7 * x + rng.uniform(0, 6)))
    for h in range(1, 9): y = y + np.sin(wow * h * (1 + .0004 * h * h)) * np.exp(-x * (1.1 + .75 * h) * (f / 260) ** .4) / h ** 1.55 * (.6 + .4 * v)
    y += filt(noise(d), 'low', 500) * np.exp(-x * 60) * .35                    # felt
    return filt(y, 'low', 4200) * np.minimum(1, x / .004) * v


MOTIF = [(0., 69, .9), (1., 65, .6), (1.5, 64, .7), (3., 62, .55)], [(0., 70, .8), (1., 65, .6), (2.5, 62, .6), (3., 60, .5)], [(0., 69, .8), (1.5, 67, .6), (2., 62, .7)], [(0., 64, .9), (1., 62, .5), (2.5, 57, .7)]
for i in range(15):
    at = i * 4.
    v = 1. if at < 20 else .0 if at in (24,) else .55 if at < 44 else 1.
    if 32 < at < 40: v = .25
    for o, m, g in MOTIF[i % 4]:
        if v and at + o < 57.5:
            q = piano(m, 3.6, g); put(wet_, q, at + o + .012 * rng.uniform(), .10 * v, .25 * rng.uniform(-1, 1)); put(dry_, q, at + o, .05 * v)
            if at >= 46 and g > .7: put(wet_, piano(m + 12, 3.6, g * .6), at + o + .02, .05)
put(wet_, sum(piano(m, 4.5, .8) for m in (50, 57, 62, 65)), 56.5, .055)

# drums -----------------------------------------------------------------------
def kick():
    x = tt(.42); return np.sin(2 * np.pi * (46 * x + 9.5 * (1 - np.exp(-x * 26)))) * np.exp(-x * 9) + filt(noise(.42), 'low', 2400) * np.exp(-x * 260) * .3
def snare():
    x = tt(.36); return np.tanh(1.4 * (filt(filt(noise(.36), 'high', 900), 'low', 5200) * np.exp(-x * 17) * .55 + np.sin(2 * np.pi * 176 * x) * np.exp(-x * 26) * .55))
def hat(d=.05): return filt(noise(.16), 'high', 7200) * np.exp(-tt(.16) / d * 1.6)
def bass(m, d):
    x = tt(d); f = hz(m); y = np.sin(2 * np.pi * (f * x + .5 * (1 - np.exp(-x * 30)))); return np.tanh(3.2 * y + .5) * np.exp(-x * 1.2) * env(d, .006, .08)


duck = np.ones(N)
def beat(a, b, full=1., hats=1.):
    for bar in np.arange(np.floor(a / 2) * 2, b, 2.):
        c = chord(int(bar // 4))[0]
        for o, g in ((0., 1.), (.75, .55), (1.5 if int(bar / 2) % 2 else 1.75, .7)):
            if a <= bar + o < b:
                put(dry_, kick(), bar + o, .40 * g * full)
                i = int((bar + o) * SR); n = min(N - i, int(.3 * SR)); duck[i:i + n] = np.minimum(duck[i:i + n], 1 - .5 * g * np.exp(-tt(.3)[:n] * 11))
        if a <= bar + 1 < b: put(dry_, snare(), bar + 1, .36 * full); put(wet_, snare(), bar + 1, .15 * full)
        for o, d in ((0., .7), (.75, .7), (1.5, .45)):
            if a <= bar + o < b: put(sub_, bass(c - (0 if c < 36 else 0) + (0 if c > 32 else 0), d), bar + o, .15 * full)
        for k in range(8):
            o = k * .25 + (.03 if k % 2 else 0)
            if a <= bar + o < b: put(dry_, hat(.03 if k % 4 else .06), bar + o, .10 * hats * (1 if k % 2 == 0 else .55) * rng.uniform(.8, 1.1), .25)
        if int(bar / 2) % 2:
            for k in range(6):
                if a <= bar + 1.5 + k / 12 < b: put(dry_, hat(.02), bar + 1.5 + k / 12, .07 * hats * (.5 + k / 10), -.3)


put(dry_, snare(), 21., .20); put(wet_, snare(), 21., .16)
beat(22, 24.5, .72, .8)
beat(27, 40, 1., 1.)
beat(40, 45.9, .55, .5)
put(dry_, kick(), 46., .4); put(wet_, snare(), 27., .06)

# ------------------------------------------------------------------- foley --
def heart(at, g):
    for o, k in ((.08, 1.), (.32, .65)):
        x = tt(.3); put(dry_, np.sin(2 * np.pi * (44 * x + 1.6 * (1 - np.exp(-x * 30)))) * np.exp(-x * 13) * np.minimum(1, x / .008), at + o, g * k)


for k in range(5): heart(5 + k, .26 + .03 * k)
for k in range(7): heart(10 + 1.5 * k, .11)
for k in range(2): heart(25 + k, .36)
for k in range(7): heart(46 + k, .13)
for k in range(6): heart(53 + k, .12 * (1 - k / 8))

# brush strokes tearing the clouds apart
for k in range(16):
    d = rng.uniform(.3, .7); x = tt(d); s = filt(filt(noise(d), 'high', 700), 'low', rng.uniform(2200, 5200)) * np.sin(np.pi * x / d) ** 2 * (1 + .5 * np.sin(2 * np.pi * rng.uniform(18, 34) * x))
    put(wet_, s, 1.3 + k * .17 + rng.uniform(0, .1), .028, rng.uniform(-.8, .8))
# the chest opens
x = tt(1.4); put(wet_, filt(noise(1.4), 'low', 700) * np.sin(np.pi * x / 1.4) ** 2, 5.8, .10)
# wire: each mesh lets go with a tiny ping
for k in range(74):
    f = rng.uniform(1500, 5200); x = tt(.5); p = sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x * (14 + 9 * j)) for j, r in enumerate((1, 1.47, 2.09, 2.9)))
    put(wet_, p, 6.8 + 2.35 * (k / 74) ** .95 + rng.uniform(0, .05), .016 * rng.uniform(.4, 1.2), .75 - 1.5 * k / 74)
x = tt(1.6); put(wet_, filt(filt(noise(1.6), 'high', 2500), 'low', 7000) * np.clip(x / .5, 0, 1) * np.exp(-x * 1.7), 7.9, .035)                # dust
x = tt(1.3); put(wet_, filt(noise(1.3), 'band', [160, 900]) * (x / 1.3) ** 3 * np.clip((1.3 - x) / .12, 0, 1), 8.85, .16)                          # through the chest

# wind, shots 3-4 (a breath of it in shot 1 and 10)
g1 = filt(rng.standard_normal(N), 'band', [180, 520]); g2 = filt(rng.standard_normal(N), 'band', [500, 1300]); g3 = filt(rng.standard_normal(N), 'band', [240, 700])
lfo = .55 + .3 * np.sin(2 * np.pi * .19 * t + 1) + .15 * np.sin(2 * np.pi * .43 * t)
lf2 = np.clip(.4 + .4 * np.sin(2 * np.pi * .31 * t + 2.2) + .2 * np.sin(2 * np.pi * .11 * t), 0, 1)
w = curve([(0, .25), (4.5, .15), (6, .03), (9.3, .1), (10.3, 1), (20.6, 1), (21.2, .0), (45.8, 0), (46.5, .35), (52, .3), (56, .2), (59, 0)])
wet_[:, 0] += w * (g1 * lfo * .10 + g2 * lf2 * .045); wet_[:, 1] += w * (g3 * lf2 * .10 + g2 * lfo * .045)
dry_[:, 0] += w * g1 * lfo * .05; dry_[:, 1] += w * g3 * lfo * .05


def creak(d, f0, f1, g_seed):
    """stick-slip: accelerating pulses through wooden/iron resonances"""
    r = np.random.default_rng(g_seed); x = tt(d); rate = np.interp(x, [0, d * .4, d], [f0, f1, f0 * .8]) * (1 + .06 * np.interp(x, np.linspace(0, d, 24), r.uniform(-1, 1, 24)))
    ph = np.cumsum(rate) / SR; p = np.diff(np.floor(ph), prepend=0) * r.uniform(.5, 1, len(x)); y = 0
    for f, q in ((610, 1.), (1130, .8), (1740, .5), (2650, .3)): y = y + filt(p, 'band', [f * .96, f * 1.04], 1) * q
    return y * np.sin(np.pi * x / d) ** .7


for at, d, a, b, g in ((17.5, 1.25, 46, 118, .55), (18.95, 1.0, 88, 52, .32), (20.1, .7, 44, 70, .18)):
    q = creak(d, a, b, int(at * 10)); put(wet_, q, at, g, .1); put(dry_, q, at, g * .5, .1)
# leaf on asphalt
for k in range(15):
    x = tt(.07); put(dry_, filt(noise(.07), 'high', 3000) * np.exp(-x * 60), 18.0 + k * .115 + rng.uniform(0, .05), .022 * rng.uniform(.3, 1), -.3 + k * .05)

# switches: the lights go
for k in range(6):
    x = tt(.05); c = filt(noise(.05), 'band', [1200, 4200]) * np.exp(-x * 190); put(dry_, c, 21.5 + k * .5, .16, (-1) ** k * .5); put(wet_, c, 21.5 + k * .5, .14, (-1) ** k * .5)
x = tt(.75); put(dry_, (np.sin(2 * np.pi * 100 * x) + .5 * np.sin(2 * np.pi * 200 * x)) * (rng.uniform(0, 1, 13).repeat(len(x) // 13 + 1)[:len(x)] > .45) * (1 - x / .75), 24.35, .022)
x = tt(1.8); put(wet_, np.sin(2 * np.pi * (70 * x - 14 * x * x)) * np.exp(-x * 2.2), 25.0, .30)


# voices ----------------------------------------------------------------------
def voice(m, d, form, breath=.05, vib=5.2, dep=.18):
    x = tt(d); f = hz(m + dep * np.sin(2 * np.pi * vib * x + rng.uniform(0, 6)) * np.clip(x / .4, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; y = 0
    for h in range(1, 26):
        fh = hz(m) * h
        if fh > 6500: break
        y = y + np.sin(ph * h + h * .3) / h * sum(a * np.exp(-((fh - c) / w) ** 2) for c, w, a in form)
    return y + breath * filt(noise(d), 'band', [500, 2500])


OH = ((430, 170, 1.), (820, 170, .7), (2500, 400, .08)); AH = ((720, 220, 1.), (1180, 220, .7), (2600, 400, .12)); EE = ((560, 200, 1.), (1500, 400, .4), (2900, 500, .15))
VOW = [OH, AH, OH, OH, AH, OH, OH, OH]; AMP = (.95, .25, .65, .15, .9, .7, .3, .1)
choir = np.zeros((N, 2))
for k in range(int((34.6 - 27) * 4)):
    at = 27 + k * .25; a = AMP[k % 8]
    if a < .2: continue
    c = chord(int(at // 4))
    for q, m in enumerate((c[1] - 12, c[2] - 12, c[3] - 12, c[0] + 12)):
        put(choir, voice(m, .27, VOW[k % 8], .12) * env(.27, .03, .10), at + rng.uniform(0, .022), a * .055, (-.6, -.2, .25, .6)[q])
bend = choir.copy()
choir = np.stack([filt(choir[:, i], 'low', 3000) for i in (0, 1)], 1); dry_ += choir * .9; wet_ += choir * .9
# palms on shoulders: dull, friendly thuds
for k in range(15):
    at = 27 + k * .5; x = tt(.16)
    if at < 34.6: put(dry_, filt(noise(.16), 'low', 750) * np.exp(-x * 42) + .5 * np.sin(2 * np.pi * 92 * x) * np.exp(-x * 34), at, .20, (-.35, .1)[k % 2])

# vultures: wingbeats on every downstroke
for k, at in enumerate(np.arange(35, 40, .5)):
    big = 1. if at == int(at) else .45
    if at == int(at) or at > 36:
        for j in range(3 if big == 1 else 1):
            d = .46; x = tt(d); s = filt(noise(d), 'low', 620 + 160 * j) * np.sin(np.pi * np.clip(x / d, 0, 1) ** .55) ** 3 * (1 + .5 * np.sin(2 * np.pi * 27 * x))
            put(dry_, s, at - .11 + j * .035, .26 * big * np.interp(at, [35, 37], [.45, 1]), (-.7, .7, 0)[j]); put(wet_, s, at - .11 + j * .035, .11 * big)
d = 6.; x = tt(d)
for m in (26, 27.1, 38.05, 44.9): put(wet_, filt(sum(np.sin(2 * np.pi * hz(m - .8 * (x / d) ** 2) * h * x) / h for h in range(1, 9)), 'low', 420) * np.clip(x / 4, 0, 1) ** 1.5 * np.clip((d - x) / .10, 0, 1), 34., .040, rng.uniform(-.5, .5))

# angels: high, thin, far; gone before the bar ends
fa = np.zeros((N, 2))
for at, ms in ((40., (77, 81, 84)), (41.5, (79, 82, 86)), (43., (77, 81, 88)), (44.3, (76, 81, 84))):
    for q, m in enumerate(ms): put(fa, voice(m, 2.2, AH, .02, 5.5, .22) * env(2.2, .6, 1.2), at + q * .06, .030, (.1, .5, .8)[q])
fa *= curve([(40, 0), (40.2, 1), (43, .75), (45.2, .12), (46, 0)])[:, None]
wet_ += np.stack([filt(fa[:, i], 'high', 700) for i in (0, 1)], 1) * 2.2
for k in range(12):
    f = hz(rng.choice([86, 89, 93, 96])); x = tt(1.2); put(wet_, np.sin(2 * np.pi * f * x) * np.exp(-x * 5), 40.3 + k * .4 + rng.uniform(0, .2), .010 * (1 - k / 14), rng.uniform(0, .9))

# the walk: a step on each beat, rope and wood on his back
for k in range(14):
    at = 46 + k * .5; x = tt(.2)
    s = filt(noise(.2), 'band', [250, 2100]) * (np.exp(-x * 34) + .4 * np.exp(-((x - .075) / .02) ** 2)); put(dry_, s, at + .02, .085 * (1 if k % 2 else .85), -.15 + .1 * (k % 2))
    if k % 4 == 1: q = creak(.34, 38, 62, 90 + k); put(wet_, q, at + .1, .14, -.35)
d = 4.6; x = tt(d); put(wet_, filt(sum(np.sin(2 * np.pi * hz(m) * x) for m in (25.9, 26, 37.93, 32.9)), 'low', 300) * np.sin(np.pi * x / d) ** 1.5, 47.4, .055)           # the eye opens
# last gesture
x = tt(.3); put(dry_, filt(noise(.3), 'band', [900, 3800]) * np.exp(-((x - .1) / .05) ** 2), 54.85, .022, .1)
x = tt(.9); put(dry_, filt(noise(.9), 'high', 1800) * (np.exp(-x * 7) * np.minimum(1, x / .02)), 56.45, .045, .05)
for k in range(26):
    x = tt(.02); put(dry_, filt(noise(.02), 'high', 1500) * np.exp(-x * 320), 56.8 + rng.uniform(0, 2.2), .045 * rng.uniform(.2, 1), .05)

# vinyl
cr = np.zeros(N); idx = rng.integers(0, N, 620); cr[idx] = rng.uniform(-1, 1, 620) * rng.uniform(.1, 1, 620) ** 3
cr = filt(cr, 'band', [900, 6000]) * 1.1 + filt(rng.standard_normal(N), 'band', [300, 5000]) * .0016
dry_ += (cr * curve([(0, 0), (1, 1), (57, 1), (59.5, 0)]) * .9)[:, None]

# -------------------------------------------------------------------- mix --
d = 3.4; x = tt(d)
ir = np.stack([filt(filt(rng.standard_normal(len(x)), 'low', 6500), 'high', 220) * np.exp(-x * 2.1) * np.clip(x / .012, 0, 1) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve(wet_[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
mix = dry_ + (wet_ * .55 + rev * .85) * (.35 + .65 * duck)[:, None] + sub_ * duck[:, None]
mix = np.stack([sosfiltfilt(butter(2, 28, 'high', fs=SR, output='sos'), mix[:, i]) for i in (0, 1)], 1)
mix *= curve([(0, 0), (.5, 1), (57.4, 1), (59.7, 0), (61, 0)])[:, None]
mix /= np.percentile(np.abs(mix), 99.8); mix = np.tanh(mix * .9); mix *= .70 / np.abs(mix).max()
mix = mix[:60 * SR]
if len(sys.argv) > 2 and sys.argv[2] == 'sign':              # end card: brush on paper, one last chord
    m2 = 3 * SR; tail = np.zeros((m2, 2)); x = np.arange(m2) / SR
    for q, m in enumerate((38, 57, 65, 69)):
        n_ = piano(m, 3., .8); tail[:len(n_)] += n_[:m2, None] * .05 * np.array([1 - .1 * q, .7 + .1 * q])
    for q in range(15):
        at = .10 + q * 1.55 / 15; d = .15 if q < 14 else .42; y = tt(d); s = filt(filt(noise(d), 'high', 900), 'low', 5200) * np.sin(np.pi * y / d) ** 1.5; i = int(at * SR); tail[i:i + len(s)] += s[:, None] * .035
    w2 = np.stack([fftconvolve(tail[:, i], ir[:, i])[:m2] for i in (0, 1)], 1)
    mix = np.vstack([mix, (tail + .5 * w2) * np.clip((2.95 - x) / .8, 0, 1)[:, None]])
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
for a in range(0, len(mix) // SR, 5): print(a, round(20 * np.log10(np.sqrt((mix[a * SR:(a + 5) * SR] ** 2).mean()) + 1e-9), 1), end=' | ')
print()
