"""Score of "The best enemy", synthesised from scratch: slow groove, warm bass, soft pulse. 88 BPM, 33 bars, 90 s. A minor, ending on an open fifth."""
import sys
from synth import *

Am, F, C, G, Dm, E7, Em, Bdim, Asus = (33, [60, 64, 67, 71]), (29, [57, 60, 64, 67]), (36, [55, 59, 64, 67]), (31, [59, 62, 67, 69]), (38, [57, 60, 65, 69]), (28, [56, 62, 64, 68]), (40, [55, 59, 62, 67]), (35, [57, 62, 65, 69]), (33, [59, 64, 69, 71])
CH = [Am] * 3 + [Am, F, C, E7, Dm, Dm, Bdim, Am] + [Dm, E7] + [F, G, Em, Am] + [Dm, Am, Bdim, E7] + [F, E7] + [Am, F, C, G, Dm, E7, F, C] + [F, Asus]
SEC = lambda b: next(n for s, n in ((31, 'out'), (23, 'fin'), (21, 'pre2'), (17, 'v2'), (13, 'cho'), (11, 'pre1'), (3, 'v1'), (0, 'intro')) if b >= s)

def ting(m, d=2.2, v=1.):
    """struck coin: inharmonic, bright, a little shimmer"""
    t = T(d); f = hz(m); return v * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-k * t) for a, r, k in ((1, 1, 3.0), (.8, 1.007, 3.2), (.6, 2.31, 5), (.45, 3.87, 8), (.3, 5.12, 12))) * np.minimum(1, t * 900)
def voice(m, d, m0=None):
    """wordless 'ah': harmonics shaped by three formants"""
    t = T(d); g = (m0 - m if m0 else -1.5) * np.exp(-t * 12); f = hz(m + g + .28 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - .2) * 3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; f0 = hz(m); x = 0
    for h in range(1, 22): q = h * f0; x = x + np.sin(h * ph) / h ** .7 * sum(a * np.exp(-((q - c) / w) ** 2) for a, c, w in ((1, 780, 170), (.55, 1200, 200), (.22, 2700, 350)))
    return (x + .02 * noise(d, 800, 4000)[:len(t)]) * env(len(t), min(.10, d * .3), min(.35, d * .4))
def rain(t0, d, g, up=False):
    n = int(d * SR); x = noise(d, 1500, 7000)[:n] * .5; k = rng.integers(0, n - 400, int(d * 55)); c = np.exp(-np.arange(400) / 45)
    for i in k: x[i:i + 400] += c * rng.uniform(.5, 2.2) * np.sin(np.arange(400) * rng.uniform(.12, .35))
    x = x * env(n, .5, .5); put(x[::-1] if up else x, t0, g, -.2, .25); put(np.roll(x, 9000), t0, g * .8, .3, .25)

for bar in range(33):
    s = SEC(bar); t0 = bar * BAR; root, ch = CH[bar]; root += 12 if root < 31 else 0; full = s in ('cho', 'fin'); cold = bar == 9
    for q in range(4):
        t = t0 + q * BEAT; last = bar == 32
        g = {'intro': .85, 'v1': .42, 'pre1': .5, 'cho': .5, 'v2': .55, 'pre2': .85, 'fin': .5, 'out': .75}[s] * (1 - .16 * q if last else 1)
        put(thump(), t, g, 0, .08); put(thump(80, 40, .26, 14), t + .27 * BEAT, g * .5, 0, .08)
        if s not in ('intro', 'out'): i = int(t * SR); n = int(.42 * SR); duck[i:i + n] *= 1 - .30 * np.exp(-np.linspace(0, 5, n))
        if cold: continue
        if q in (1, 3) and s in ('cho', 'fin', 'v1'): x = noise(.18, 700, 5200) * np.exp(-T(.18) * 23); put(x, t + .008, .13 if full else .06, -.1, .55)
        if full or s in ('v1', 'pre2'):                            # swung shaker
            for e, g_ in ((0, .4), (.36, .55), (.66, 1)): x = noise(.09, 5000, 12000) * np.exp(-T(.09) * 45); put(x, t + e * BEAT, g_ * (.05 if full else .03), .4 * (-1) ** q, .15)
        if s == 'pre2':                                            # an army of footsteps
            for e in (0, .33, .5, .83): put(thump(130, 60, .16, 24), t + e * BEAT, (.14 + .15 * ((bar - 21) * 4 + q) / 8) * (1.4 if e == 0 else .8), rng.uniform(-.6, .6), .45)
    P = pad(ch, BAR + .5, {'intro': 340, 'v1': 420 if cold else 760, 'pre1': 600, 'cho': 1300, 'v2': 950, 'pre2': 850, 'fin': 1700, 'out': 800}[s]); i = int(max(0, t0 - .1) * SR)
    g = {'intro': .09 + .05 * bar, 'v1': .18, 'pre1': .16, 'cho': .23, 'v2': .24, 'pre2': .22, 'fin': .29, 'out': .25}[s]; dry[i:i + len(P)] += P * g; wet[i:i + len(P)] += P * g * .5
    if s == 'intro': put(bass(33, BAR), t0, .10 + .07 * bar, 0, .05)
    elif cold: put(bass(root, 3.6 * BEAT), t0, .20, 0, .1)
    elif s in ('v1', 'cho', 'fin'):
        for e, d, m in ((0, .9, 0), (1, .3, 12), (1.66, .7, 0), (2.5, .45, 7), (3, .6, 0), (3.66, .3, 10 if root in (33, 38, 40) else 7)): put(bass(root + m, d * BEAT), t0 + e * BEAT, .40 if full else .32, 0, .04)
    elif s in ('pre1', 'pre2'):
        for q in range(4): put(bass(root + (0, 0, 7, 12)[q], .6 * BEAT), t0 + q * BEAT, .33, 0, .04)
    else: put(bass(root, 3.6 * BEAT), t0, .30, 0, .06)
    if s in ('v1', 'cho', 'fin', 'v2', 'out') and not cold:        # electric piano: two soft chords and a falling answer
        for e, v in ((0, 1), (1.66, .7)):
            if s == 'out' and e: continue
            for j, m in enumerate(ch): put(keys(m, 2.2, .5 + .3 * v), t0 + e * BEAT + j * .014, .062 * v, -.3 + .2 * j, .45)
        for k, j in enumerate((3, 2, 1) if s != 'out' else ()): put(keys(ch[j] + (12 if s in ('fin', 'v2') else 0), 1.3, .7), t0 + (2.5 + k * .5) * BEAT, .085, .45 - .3 * k, .55)

def line(notes, start, g, pan, f=bow, send=.5):
    prev = None
    for b, d, m in notes: put(f(m, d * BEAT, prev), start * BAR + b * BEAT, g, pan, send); prev = m
# the coin: rings on every flip, never settles... until the last bar
for q in range(12): put(ting(88 if q % 2 == 0 else 83, 1.8), q * BEAT, .030 + .002 * q, (-.25, .25)[q % 2], .9); x = noise(.30, 1500, 7000) * np.sin(np.linspace(0, np.pi, int(.30 * SR))) ** 2 * (.5 + .5 * np.sin(T(.30) * 2 * np.pi * 22)); put(x, q * BEAT + .55 * BEAT, .035, 0, .5)
for q, v in ((1, 1), (2, .7), (3, .45), (4, .8)): put(ting(83 if q < 4 else 81, 3.0), 31 * BAR + q * BEAT, .045 * v, 0, 1.1)
rol = 0.
while rol < BEAT * .95: put(ting(90, .10), 31 * BAR + 3 * BEAT + rol, .014, 0, .5); rol += max(.03, .13 * (1 - rol / BEAT))
for b in (11, 14, 19, 23, 24): put(ting(88, 1.6), b * BAR, .030, .1, .9); put(ting(83, 1.2), b * BAR - BEAT / 2, .018, -.2, .9)
# rain on the market, on the window; backwards when time turns
rain(3 * BAR - .6, 2 * BAR + 1.0, .030); rain(8 * BAR - .1, BAR + .2, .034, True); rain(9 * BAR, BAR + .4, .026); rain(10 * BAR, BAR, .012)
for k, m in enumerate((76, 79, 83, 88)): put(bell(m, 3.2), 4 * BAR + BEAT + k * .045, .040, -.2 + .15 * k, 1.2)                      # lantern
for k, m in enumerate((64, 67, 69, 71, 74, 76, 79, 81)): put(pluck(m, .9, .993, 200 + k), 5 * BAR + (1.6 + k * .28) * BEAT, .10, -.4 + .1 * k, .6)      # the plant climbs
A_ = [(0, 1.66, 76), (1.66, .84, 74), (2.5, 1.5, 71), (4, 1.66, 72), (5.66, .84, 71), (6.5, 1.5, 67)]
line(A_, 3, .050, -.25); line([(0, 1.66, 72), (1.66, .84, 71), (2.5, 1.5, 67), (4, 1.66, 68), (5.66, .84, 71), (6.5, 1.5, 64)], 5, .050, -.25); line([(0, 2, 65), (2, 2, 64), (4, 3.8, 57)], 9, .045, .35)
for q in range(8): x = noise(.05, 600, 2400) * np.exp(-T(.05) * 90); put(x, 11 * BAR + q * BEAT, .30, .4 - .1 * q, .5)               # chess: a slide, then the piece sets down
for q in (1, 2, 3, 5, 6): x = noise(.30, 300, 1500) * env(int(.30 * SR), .08, .05); put(x, 11 * BAR + q * BEAT - .30, .11, .5 - .12 * q, .3)
CH1 = [(0, 1, 72), (1, .66, 76), (1.66, 2.0, 74), (4, 1, 71), (5, .66, 74), (5.66, 2.0, 67)]
line(CH1, 13, .070, -.35); line([(b + 1, d, 69 - (m - 69) - 5) for b, d, m in CH1[::2]], 13, .042, .45)
line([(0, .9, 71), (1, .66, 74), (1.66, 1.3, 79), (3, .9, 78)], 15, .085, -.15, voice, .8); line([(0, 1, 76), (1, 1, 72), (2, 1.9, 69)], 16, .070, -.3)      # the ribbon of sound
# his name: dry high ice, warm low honey, alternating on every beat
for q in range(16):
    c = CH[17 + q // 4][1]
    if q % 2 == 0:
        for k in (0, 1, 2): put(ting(c[(q // 2 + k) % 4] + 24, 1.4), 17 * BAR + (q + k * .16) * BEAT, .020, .5, 1.0)
    else: put(keys(c[(q // 2) % 4], 2.0, .5), 17 * BAR + q * BEAT, .13, -.35, .6); put(bow(c[(q // 2) % 4] - 12, 1.2 * BEAT), 17 * BAR + q * BEAT, .045, -.3, .5)
put(ting(100, 1.5) + ting(99, 1.5), 18.5 * BAR, .050, .1, 1.3); put(voice(64, 1.6 * BEAT, 69), 18.5 * BAR + .05, .045, 0, .9)       # the prick
line([(0, 3, 65), (3, 1, 68), (4, 1.5, 71), (5.5, 1, 70), (6.5, 1.4, 68)], 21, .055, .1); line([(4, 1.5, 71), (5.5, 1, 70), (6.5, 1.4, 68)], 21 + .125, .045, .5); line([(4, 1.5, 71), (5.5, 1, 70), (6.5, 1.2, 68)], 21 + .25, .035, -.6)   # her own voice, pursuing
# final chorus: the two melodies are mirror images, then close in and share one note
FN = [(0, 1, 76), (1, .66, 79), (1.66, 2.2, 76), (4, 1, 72), (5, .66, 76), (5.66, 2.2, 72), (8, 1, 74), (9, .66, 76), (9.66, 2.2, 79), (12, 1.66, 78), (13.66, 2.2, 74)]
MR = [(0, 1, 60), (1, .66, 57), (1.66, 2.2, 60), (4, 1, 65), (5, .66, 60), (5.66, 2.2, 65), (8, 1, 64), (9, .66, 62), (9.66, 2.2, 59), (12, 1.66, 59), (13.66, 2.2, 62)]
line(FN, 23, .080, -.35); line(MR, 23, .070, .4); line([(16, 2, 77), (18, 2, 74), (20, 3.8, 76), (24, 2, 76), (26, 2, 72), (28, 3.9, 71)], 23, .080, -.3); line([(16, 2, 65), (18, 2, 69), (20, 3.8, 68), (24, 2, 69), (26, 2, 72), (28, 3.9, 71)], 23, .070, .3)
line([(8, 4, 67), (12, 4, 71), (16, 4, 69), (24, 4, 72), (28, 3.9, 71)], 23, .040, 0, voice, .9); line([(0, 2, 72), (2, 2, 71), (4, 3.6, 69)], 31, .055, -.2); line([(0, 2, 57), (2, 2, 60), (4, 3.6, 64)], 31, .045, .25)
# the thread is plucked on every cut
for i, b in enumerate([3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31]):
    c = CH[b][1]; put(pluck(c[0] - 12, 1.8, .997, i), b * BAR, .20, -.15, .7); put(pluck(c[2], 1.6, .996, i + 50), b * BAR + .03, .12, .2, .7)
for q in range(4): put(pluck(40 + 2 * q, 1.0, .995, 90 + q), 28 * BAR + q * BEAT, .22, (-.3, .3)[q % 2], .6)
put(pluck(33, 2.4, .998, 99), 29 * BAR + 2 * BEAT, .30, 0, .8); put(thump(70, 30, 1.2, 3), 29 * BAR + 2 * BEAT, .30, 0, .3)       # it holds
for b, d in ((5, .8), (7, .6), (9, .7), (17, 1.4), (23, 1.8), (25, .9), (30, 1.2), (31, .9)): put(sweep(d), b * BAR - d, .050, 0, .7); put(sweep(d * .8, False, 200, 3000), b * BAR, .032, 0, .7)
for b in (8, 22): n = int(.80 * SR); x = noise(.80, 1200, 9000) * np.repeat(rng.uniform(.1, 1, n // 280 + 1) ** 2, 280)[:n] * env(n, .02, .3); put(x, b * BAR - .12, .20, .1, .3)      # tearing paper
for k in range(16): x = noise(.02, 2500, 8000) * np.exp(-T(.02) * 200); put(x, 8 * BAR + k * BEAT / 4, .18, (-.3, .3)[k % 2], .3)     # clock running back
r = sum(keys(m, 2.4) for m in (62, 65, 69, 72))[::-1]; put(r, 8 * BAR + .2, .07, 0, .6)
for b, g in ((13, .5), (17, .4), (23, .8), (25, .5), (30, .8)): put(thump(70, 30, 1.6, 2.6), b * BAR, g * .5, 0, .3)

LV = {'intro': .80, 'v1': .80, 'pre1': .76, 'cho': 1.0, 'v2': .82, 'pre2': .88, 'fin': 1.12, 'out': .84}
if __name__ == '__main__': master(sys.argv[1], [LV[SEC(b)] * (.75 if b == 9 else 1) for b in range(33)])
