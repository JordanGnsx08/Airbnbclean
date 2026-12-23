"""Synthesised soundtrack: felt piano, muffled (wordless) shouting, rain, paper, one flute note."""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR, DUR = 48000, 70.0
N = int(SR * DUR)
R = np.random.default_rng(1)
F = lambda fr: fr / 12


def bus():
    return np.zeros((N, 2))


def filt(x, kind, f, o=2):
    return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)


def put(b, t, x, g=1., pan=0.):
    i = int(t * SR)
    if i >= N:
        return
    if i < 0:
        x, i = x[-i:], 0
    x = x[:N - i]
    a = (pan + 1) * np.pi / 4
    if x.ndim == 1:
        x = np.column_stack([x * np.cos(a), x * np.sin(a)])
    b[i:i + len(x)] += x * g


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def m(s):
    k = NOTE[s[0]] + (s[1] == 'b') * -1 + (s[1] == '#')
    return 12 * (int(s[-1]) + 1) + k


def piano(note, vel=.5, dur=4.):
    f = hz(m(note))
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    B = 2.5e-4 * (f / 220) ** .8
    tau = 2.6 * (220 / f) ** .55
    for k in range(1, 15):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        a = k ** -1.25 * np.exp(-k * (.42 - .20 * vel)) * abs(np.sin(np.pi * k / 7.6) + .15)
        for d in (-.35, .4):
            x += a * np.sin(2 * np.pi * (fk + d * f / 440) * t + R.uniform(0, 6.28)) * (.75 * np.exp(-t * (1 + .35 * k) / tau * 1.4) + .25 * np.exp(-t / tau / 1.6))
    th = filt(R.standard_normal(int(.07 * SR)), 'low', 420) * np.exp(-np.arange(int(.07 * SR)) / SR / .014)
    x[:len(th)] += th * .5                              # felt hammer
    x *= np.minimum(t / .006, 1) * np.minimum((dur - t) / .4, 1)
    return x * vel * .5


def flute(note, dur):
    f = hz(m(note))
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.clip(t / .45, 0, 1) ** 1.3 * np.clip((dur - t) / 1.1, 0, 1) ** 1.2 * (.72 + .28 * np.sin(np.pi * np.clip(t / dur, 0, 1)))
    vib = np.clip((t - .9) / 1.2, 0, 1) * .0045 * np.sin(2 * np.pi * 4.9 * t)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib - .012 * np.exp(-t / .09))) / SR
    x = np.sin(ph) + .30 * np.sin(2 * ph + .3) + .10 * np.sin(3 * ph) + .035 * np.sin(4 * ph)
    br = filt(R.standard_normal(n), 'band', [f * .9, f * 2.4], 1)
    return (x * (1 + 6 * vib) + br * .16) * env * .30


def voice(dur, f0, seed):
    """Angry babble with vowel-like formants but no words."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(dur * SR) + SR)
    t = 0.
    while t < dur:
        if r.random() < .16:
            t += r.uniform(.2, .55)
            continue
        L = r.uniform(.12, .30)
        n = int(L * SR)
        u = np.arange(n) / SR
        f = f0 * r.uniform(.85, 1.45) * (1 + r.uniform(-.25, .12) * u / L)
        ph = np.cumsum(f * (1 + .015 * np.sin(2 * np.pi * 27 * u))) / SR
        g = 2 * (ph % 1) - 1 + .12 * r.standard_normal(n)
        F1, F2 = r.uniform(380, 820), r.uniform(900, 1900)
        y = filt(g, 'band', [F1 * .85, F1 * 1.18], 1) + .5 * filt(g, 'band', [F2 * .9, F2 * 1.12], 1)
        y *= np.sin(np.pi * np.clip(u / L, 0, 1)) ** .55 * r.uniform(.6, 1)
        i = int(t * SR)
        out[i:i + n] += y
        t += L * r.uniform(.8, 1.25)
    return out


def rip(L, seed, bright=1.):
    r = np.random.default_rng(seed)
    n = int(L * SR)
    u = np.linspace(0, 1, n)
    g = np.repeat(r.random(n // 150 + 1) ** 3, 150)[:n]
    x = filt(r.standard_normal(n) * (g * 1.6 + .15), 'band', [900, 7000 * bright], 1)
    return x * np.clip(u / .06, 0, 1) * (1 - u) ** .8


def whoosh(L, lo, hi, seed):
    r = np.random.default_rng(seed)
    n = int(L * SR)
    u = np.linspace(0, 1, n)
    return filt(r.standard_normal(n), 'band', [lo, hi], 1) * np.sin(np.pi * u) ** 2


def plink(f, L=.5):
    t = np.arange(int(L * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-t / .018))) / SR) * np.exp(-t / .07) * np.clip(t / .002, 0, 1)


def thump(f=62, L=.4):
    t = np.arange(int(L * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .03))) / SR) * np.exp(-t / .10) * np.clip(t / .004, 0, 1)


def env(pts):
    t = np.arange(N) / SR
    return np.interp(t, [a for a, _ in pts], [b for _, b in pts])[:, None]


P, FX, SH, RN, FL = bus(), bus(), bus(), bus(), bus()


def pn(t, notes, v=.4, d=4., pan=0.):
    for i, x in enumerate(notes.split()):
        put(P, t + i * .012, piano(x, v, d), 1, pan + (m(x) - 62) / 60)


# 1  heart: the motif (C A F ... ) -------------------------------------------------
for t, s, v in ((.35, 'F3', .30), (.9, 'C5', .40), (1.5, 'A4', .34), (2.1, 'F4', .32), (2.7, 'Bb3', .28), (3.1, 'D5', .40), (3.8, 'C5', .36), (4.4, 'A4', .30)):
    pn(t, s, v)
for k in range(9):          # pencil drawing itself in
    put(FX, .04 + k * .115, whoosh(.13, 1800, 6000, k), .10, R.uniform(-.4, .4))
for fr in (32, 56):
    put(FX, F(fr), plink(1150), .16)
    put(FX, F(fr) + .09, plink(1560), .05)
# 2  back and forth: high for one house, low for the other ----------------------------
for fr, s in ((62, 'D4 A4'), (75, 'F4 D5'), (86, 'Bb2 F3'), (90, 'D4 A4'), (103, 'F4 D5'), (111, 'Bb2 F3'), (118, 'F4 E5'), (125, 'A2 E3')):
    pn(F(fr), s, .40, 3)
for fr in (74, 89, 101, 111, 120):
    put(FX, F(fr) - .15, whoosh(.42, 500, 2600, fr), .16, R.uniform(-.3, .3))
# 3  grandmother -----------------------------------------------------------------
for fr, s in ((142, 'C5'), (153, 'E5'), (163, 'D5'), (173, 'F5')):
    pn(F(fr), s, .34, 1.6)
    put(FX, F(fr), whoosh(.45, 600, 2400, fr), .13)
    put(FX, F(fr + 7), thump(150, .15), .14)
for t, s, v in ((11.2, 'F3 C4 A4', .34), (12.7, 'D3 A3 F4', .30), (14.2, 'Bb2 F3 D4', .32), (15.0, 'C5', .34), (15.5, 'A4', .32), (16.0, 'F3 C4 A4 F5', .38), (16.7, 'C5', .26)):
    pn(t, s, v, 5)
# 4  questions: rising, never resolved ----------------------------------------------
for t, s, v in ((17.3, 'D3 A3', .30), (18.0, 'E4', .30), (18.4, 'A4', .34), (19.5, 'G4', .30), (19.9, 'C#5', .34), (20.6, 'Bb2 F3', .28), (21.2, 'E4', .28), (21.6, 'Bb4', .32), (22.4, 'E5', .28)):
    pn(t, s, v, 5)
# 5  judge ------------------------------------------------------------------------
pn(23.1, 'D2 D3', .48, 5)
pn(24.6, 'Bb3', .30, 3, -.6)
pn(26.0, 'C#4', .30, 3, .6)
pn(26.1, 'A1 A2', .42, 5)
for k in range(9):
    if 23.5 + k * .5 < 27.4:
        put(FX, 23.5 + k * .5, plink(1900 if k % 2 else 1500, .1), .035)
for fr in (322,):
    put(FX, F(fr), thump(170, .2), .4, .3)
    put(FX, F(fr) + .16, thump(165, .2), .26, .3)
pn(28.4, 'A4', .16, 4)          # frozen: almost nothing
# 6  shouting ---------------------------------------------------------------------
put(SH, 29.7, voice(5.0, 125, 3), 1., .55)
put(SH, 29.9, voice(4.8, 235, 4), .9, -.55)
for fr in (357, 368, 377, 386, 395, 403, 410):
    put(FX, F(fr), rip(.55, fr), .34, R.uniform(-.5, .5))
for i, t in enumerate(np.concatenate([np.arange(30.3, 32.6, .82), np.arange(32.7, 34.8, .56)])):
    put(FX, t, thump(58), .42 + .03 * i)
    put(FX, t + .19, thump(52), .26)
for t, s, v in ((30.1, 'D2 Eb3', .45), (31.6, 'D2 A2', .40), (32.8, 'Bb1 F2', .42), (33.8, 'A1 E2 Bb2', .45), (33.1, 'A4', .26), (34.0, 'G4', .26)):
    pn(t, s, v, 5)
n = int(5.2 * SR)
w = filt(R.standard_normal(n), 'band', [250, 1700], 1) * (.6 + .4 * np.repeat(R.random(n // 2400 + 1), 2400)[:n]) * np.interp(np.arange(n) / SR, [0, 1.2, 2.6, 5.2], [0, .8, 1, 0])
put(FX, 33.2, filt(w, 'low', 1900), .32)
for k in range(26):
    put(FX, R.uniform(33.6, 37.5), plink(R.uniform(300, 760), .3), .05, R.uniform(-.6, .6))
# 7  climbing in the rain ------------------------------------------------------------
for i, s in enumerate('D3 A3 D4 E4 F4 A4 Bb4 D5'.split()):
    pn(36.5 + i * .72, s, .28 + .012 * i, 4.5)
pn(39.4, 'Bb2', .28, 5)
pn(41.6, 'G2 D3', .28, 5)
rn = np.column_stack([filt(R.standard_normal(N), 'band', [700, 6500], 1) for _ in 'LR']) * .30
rn += np.column_stack([filt(np.where(R.random(N) < 9e-4, R.uniform(-1, 1, N) * 22, 0), 'band', [900, 4200], 1) for _ in 'LR'])
RN += rn * env([(0, 0), (35.6, 0), (37.4, .85), (43.0, 1.), (49.0, .7), (49.6, 0), (70, 0)])
put(SH, 38.5, voice(6.2, 125, 13), .42, .5)
put(SH, 39.0, voice(5.6, 235, 14), .38, -.5)
# 8  headphones on -------------------------------------------------------------------
put(FX, F(534), thump(95, .3), .40)
for t, s, v in ((44.6, 'F2 C3 A3', .36), (45.2, 'C5', .34), (45.7, 'A4', .32), (46.2, 'F4', .32), (46.7, 'Bb2 F3 D4', .36), (47.2, 'D5', .36), (47.8, 'C5', .34), (48.2, 'F3 A3 C4', .32), (48.5, 'A4', .28)):
    pn(t, s, v, 5)
t_ = np.arange(int(5.4 * SR)) / SR
pad = sum(np.sin(2 * np.pi * hz(m(s)) * t_ * (1 + d) + i) for i, s in enumerate(('F3', 'C4', 'A4')) for d in (0, .0015)) * np.sin(np.pi * t_ / 5.4) ** 1.2 * (1 + .12 * np.sin(2 * np.pi * .9 * t_))
put(P, 44.3, pad, .022)
for k in range(21):
    put(FX, F(516 + 32 + 32 * (.25 + .75 * ((k + .5) / 21) ** .8)), thump(320 + 40 * (k % 3), .07), .10, R.uniform(-.4, .4))
# 9  three houses, one tune three ways, then sneaking ---------------------------------------
for t, s, v in ((49.2, 'C5 F3', .34), (49.55, 'A4', .30), (49.9, 'F4', .30), (50.6, 'D5 D3', .34), (50.95, 'Bb4', .30), (51.3, 'G4', .30), (52.1, 'C#5 A2', .34), (52.4, 'Bb4', .30), (52.7, 'E4', .30)):
    pn(t, s, v, 2.4)
for i, s in enumerate('D3 F3 E3 G#2 A2 C#3'.split()):
    pn(53.0 + i * .33, s, .30, .55)
for i in range(7):
    put(FX, 49.0 + F(5) * i, whoosh(.09, 1500, 5000, i), .10)
# 10 one flute note against the noise ---------------------------------------------------
put(FX, F(657), rip(.7, 5), .42)
put(SH, 54.9, voice(5.6, 120, 23), .85, .6)
put(SH, 55.1, voice(5.2, 240, 24), .75, -.6)
for k in range(17):
    t = 55 + k * .34
    put(FX, t, whoosh(.38, 700, 4200, 60 + k), .13 * (1 - k / 26), R.uniform(-.8, .8))
pn(55.1, 'D2 A2', .36, 6)
pn(58.0, 'Bb1 F2', .30, 6)
put(FL, F(660 + 9), flute('A5', 5.6), .62, .08)
# 11 thrown, thrown, caught ---------------------------------------------------------------
for fr, p in ((736, .4), (750, -.4), (764, .2)):
    put(FX, F(fr), whoosh(.8, 300, 2200, fr), .34, p)
    put(FX, F(fr), thump(110, .15), .18, p)
pn(61.4, 'D3 F3', .30, 3)
pn(62.6, 'E3 G3', .30, 3)
pn(63.6, 'E3 Bb3', .28, 2)
put(FX, F(779), thump(80, .35), .36)
for t, s, v in ((65.0, 'F2 C3 A3 F4', .42), (65.6, 'C5', .36), (66.1, 'A4', .34), (66.6, 'F4', .32), (67.1, 'Bb2 F3 D4', .34), (67.5, 'D5', .34), (67.95, 'C5', .34), (68.35, 'F3 C4 A4', .34), (68.8, 'F5', .26)):
    pn(t, s, v, 5)
put(FX, F(804 + 12), thump(120, .2), .16, .3)
for fr, sd in ((60, 1), (132, 2), (276, 3), (588, 4), (732, 5), (804, 6)):   # paper roll sliding
    put(FX, F(fr) - .5, whoosh(1.0, 250, 1500, 200 + sd), .16)

# space: a small room, further away for the shouting ------------------------------------------


def room(L, tau, lp, seed):
    r = np.random.default_rng(seed)
    n = int(L * SR)
    ir = filt(r.standard_normal((n, 2)), 'low', lp) * np.exp(-np.arange(n) / SR / tau)[:, None]
    ir[:int(.012 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0))


def wet(x, ir):
    return np.column_stack([fftconvolve(x[:, i], ir[:, i])[:N] for i in (0, 1)])


big, wall = room(2.4, .55, 3800, 5), room(1.6, .35, 900, 6)
SH = filt(SH, 'low', 430, 2)                     # through the wall
SH = SH * .55 + wet(SH, wall) * .5
muff = env([(0, 0), (44.2, 0), (44.6, 1), (48.7, 1), (49.1, 0), (70, 0)])
for name in ('SH', 'RN'):                        # headphones: the world goes dull
    x = globals()[name]
    globals()[name] = x * (1 - muff) + filt(x, 'low', 260, 2) * muff * .55
P = P * .8 + wet(P, big) * .34
FL = FL * .7 + wet(FL, big) * .55
FX = FX * .8 + wet(FX, big) * .16
print('rms', {k: round(float(np.abs(v).max()), 3) for k, v in dict(P=P, FX=FX, SH=SH, RN=RN, FL=FL).items()})
mix_ = P * 1.0 + FX * 1.25 + SH * .62 + RN * .15 + FL * .85
mix_ = filt(mix_, 'high', 32)
mix_ *= env([(0, 1), (68.8, 1), (69.95, 0), (70, 0)])
mix_ = np.tanh(mix_ / np.abs(mix_).max() * 1.5) * .84
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix_, -1, 1) * 32767).astype('<i2').tobytes())
if '-v' in sys.argv:
    T_ = [0, 5, 11, 17, 23, 30, 36, 43, 49, 55, 61, 67, 70]
    for i in range(12):
        s = slice(int(T_[i] * SR), int(T_[i + 1] * SR))
        db = lambda x, g: round(20 * np.log10(np.sqrt((x[s] ** 2).mean()) * g + 1e-6))
        print(i + 1, 'piano', db(P, 1), 'fx', db(FX, 1.25), 'shout', db(SH, .62), 'rain', db(RN, .15), 'flute', db(FL, .85), '| mix', db(mix_, 1))
