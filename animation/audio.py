"""Score of "The red thread", synthesised from scratch: slow groove, warm bass, soft pulse. 88 BPM, 33 bars, 90 s."""
import sys
from synth import *

# bar -> (bass, chord)
Dm, Bb, F, C, Gm, A7, Am, Eb, A9 = (38, [57, 60, 64, 65]), (34, [58, 62, 65, 69]), (41, [57, 60, 64, 65]), (36, [55, 60, 64, 67]), (43, [58, 62, 65, 69]), (33, [57, 61, 64, 67]), (33, [55, 60, 64, 67]), (39, [58, 62, 65, 67]), (33, [58, 61, 64, 67])
CH = [Dm] * 3 + [Dm, Bb, F, C, Dm, Bb, Gm, A7] + [Gm, A7] + [Bb, C, Am, Dm] + [Gm, F, Eb, A7] + [Gm, A9] + [Bb, C, Dm, F, Bb, C, A9, Bb] + [Gm, (38, [57, 62, 64, 66, 69])]
SEC = lambda b: next(n for s, n in ((31, 'out'), (23, 'fin'), (21, 'pre2'), (17, 'v2'), (13, 'cho'), (11, 'pre1'), (3, 'v1'), (0, 'intro')) if b >= s)

for bar in range(33):
    s = SEC(bar); t0 = bar * BAR; root, ch = CH[bar]; full = s in ('cho', 'fin')
    for q in range(4):                                             # heartbeat: lub on the beat, dub just after
        t = t0 + q * BEAT; last = bar == 32
        g = {'intro': .95, 'v1': .42, 'pre1': .5, 'cho': .5, 'v2': .55, 'pre2': .8, 'fin': .5, 'out': .8}[s] * (1 - .16 * q if last else 1)
        put(thump(), t, g, 0, .08); put(thump(80, 40, .26, 14), t + .27 * BEAT, g * .55, 0, .08)
        if s not in ('intro', 'out'):
            i = int(t * SR); n = int(.42 * SR); duck[i:i + n] *= 1 - .30 * np.exp(-np.linspace(0, 5, n))
        if s in ('cho', 'fin', 'v1', 'pre2', 'pre1'): put(thump(120, 48, .22, 16), t, .38 if full else .2, 0, .03)
        if q in (1, 3) and s in ('cho', 'fin', 'v1'):              # brushed backbeat
            x = noise(.16, 900, 6500) * np.exp(-T(.16) * 26); put(x, t, .13 if full else .06, .1, .5)
        if s not in ('intro', 'out', 'v2'):
            for e, g_ in ((0, .5), (.5, 1), (.77, .5)): x = noise(.07, 6000, 13000) * np.exp(-T(.07) * 60); put(x, t + e * BEAT, g_ * (.05 if full else .032), .35 * (-1) ** q, .15)
        if s == 'pre2':
            for e in (0, .25, .5, .75): put(thump(150, 70, .14, 26), t + e * BEAT, (.16 + .10 * ((bar - 21) * 4 + q) / 8) * (1.4 if e == 0 else .8), (-.4, .4)[int(e * 4) % 2], .35)
    P = pad(ch, BAR + .5, {'intro': 380, 'v1': 750, 'pre1': 650, 'cho': 1300, 'v2': 900, 'pre2': 900, 'fin': 1700, 'out': 800}[s]); i = int(max(0, t0 - .1) * SR)
    g = {'intro': .10 + .05 * bar, 'v1': .17, 'pre1': .17, 'cho': .24, 'v2': .23, 'pre2': .22, 'fin': .28, 'out': .24}[s]; dry[i:i + len(P)] += P * g; wet[i:i + len(P)] += P * g * .5
    if s == 'intro': put(bass(root - 12 + 12, BAR), t0, .12 + .06 * bar, 0, .05)
    elif s in ('v1', 'cho', 'fin'):                                # warm syncopated bass
        for e, d, m in ((0, 1.3, 0), (1.5, .45, 0), (2, .9, 7 if bar % 2 else 0), (3.25, .3, 10 if root in (38, 33) else 12), (3.5, .45, 0)): put(bass(root + m, d * BEAT), t0 + e * BEAT, .40 if full else .33, 0, .04)
    elif s in ('pre1', 'pre2'):
        for q in range(4): put(bass(root + (12 if q == 3 else 0), .7 * BEAT), t0 + q * BEAT, .33, 0, .04)
    elif s in ('v2', 'out'): put(bass(root, 3.6 * BEAT), t0, .30, 0, .06)
    if s in ('v1', 'cho', 'fin', 'v2'):                            # electric piano, broken chords
        pat = [0, 2, 1, 3, 2, 1, 3, 2] if bar % 2 else [0, 1, 2, 3, 1, 2, 3, 1]
        for k, j in enumerate(pat):
            if s == 'v2' and k % 2: continue
            put(keys(ch[j % len(ch)] + (12 if s in ('fin', 'v2') and k % 4 == 3 else 0), 1.5, .6 + .4 * (k % 4 == 0)), t0 + k * BEAT / 2 + (.012 if k % 2 else 0), .105 + .03 * (k % 4 == 0), .5 * np.sin(k * 1.7), .45)
    if s == 'pre1':                                                # chess: one wooden step per beat
        for q in range(4): x = noise(.05, 700, 2600) * np.exp(-T(.05) * 90); put(x, t0 + q * BEAT, .30, .3 - .15 * q, .5); put(pluck(ch[q % 4], .7, .985, q), t0 + q * BEAT, .13, .3, .4)

# melody: the warm voice, answered by the cold voice in mirror
def line(notes, start, g, pan, f=bow):
    prev = None
    for b, d, m in notes: put(f(m, d * BEAT, prev), start * BAR + b * BEAT, g, pan, .5); prev = m
V1 = [(0, 1.5, 69), (1.5, .5, 67), (2, 2, 65), (4, 1.5, 65), (5.5, .5, 67), (6, 2, 62)]
line(V1, 5, .055, -.25); line([(0, 1.5, 69), (1.5, .5, 72), (2, 2, 69), (4, 1, 67), (5, 1, 65), (6, 2, 64)], 9, .055, -.25)
CH1 = [(0, 1, 74), (1, 1, 72), (2, 1.5, 69), (3.5, .5, 70), (4, 1, 72), (5, 1, 67), (6, 2, 64), (8, 1, 72), (9, 1, 71), (10, 1.5, 67), (11.5, .5, 64), (12, 3.6, 65)]
line(CH1, 13, .075, -.35); line([(b + 1, d, 62 - (m - 69)) for b, d, m in CH1[::2] if b < 14], 13, .045, .45)
FN = [(0, 1, 74), (1, 1, 77), (2, 2, 74), (4, 1, 76), (5, 1, 79), (6, 2, 76), (8, 1.5, 77), (9.5, .5, 76), (10, 2, 74), (12, 1.5, 72), (13.5, .5, 74), (14, 2, 69),
      (16, 1, 74), (17, 1, 77), (18, 2, 81), (20, 1, 79), (21, 1, 76), (22, 2, 72), (24, 3, 76), (27, 1, 79), (28, 4, 81)]
line(FN, 23, .085, -.3); MR = {74: 65, 77: 62, 76: 60, 79: 60, 72: 64, 69: 65, 81: 62}; line([(b, d, MR[m]) for b, d, m in FN if b < 24], 23, .055, .4); line([(24, 3, 61), (27, 1, 64), (28, 4, 65)], 23, .07, .4)
line([(0, 2, 70), (2, 2, 67), (4, 3.6, 66)], 31, .06, -.2); line([(0, 2, 62), (2, 2, 62), (4, 3.6, 62)], 31, .045, .3)
# glowing letters: bells
for k in range(24): put(bell(rng.choice([74, 77, 79, 81, 84, 86]), 2.4), 17 * BAR + k * BEAT * .5 + (.25 * BEAT if k % 3 == 0 else 0), .032 + .012 * (k % 4 == 0), rng.uniform(-.8, .8), 1.2)
put(bell(74, 4) + bell(81, 4) + bell(86, 4), 19.5 * BAR, .075, 0, 1.3)
# the thread is plucked on every cut
for i, b in enumerate([3, 4, 5, 7, 8, 8.5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31]):
    c = CH[int(b)][1]; put(pluck(c[0] - 12, 1.8, .997, i), b * BAR, .20, -.15, .7); put(pluck(c[2], 1.6, .996, i + 50), b * BAR + .03, .13, .2, .7)
for q in range(8): put(pluck(45 if q < 4 else 50, .9, .994, 90 + q), 28 * BAR + q * BEAT, .22, (-.3, .3)[q % 2], .6)
for b, d in ((3, 1.6), (5, .6), (9, .6), (14, .5), (16, .5), (17, 1.4), (23, 2.0), (25, .5), (30, 1.4), (31, .7)): put(sweep(d), b * BAR - d, .055, 0, .7); put(sweep(d * .8, False, 200, 3000), b * BAR, .035, 0, .7)
for b in (8, 21):                                                  # tearing paper
    n = int(.75 * SR); x = noise(.75, 1200, 9000) * np.repeat(rng.uniform(.1, 1, n // 300 + 1) ** 2, 300)[:n] * env(n, .02, .3); put(x, b * BAR - .12, .22, .1, .3)
for k in range(16): x = noise(.02, 2500, 8000) * np.exp(-T(.02) * 200); put(x, 8 * BAR + k * BEAT / 4, .20, (-.3, .3)[k % 2], .3)   # clock running back
r = np.concatenate([keys(m, 1.2) for m in (65, 69, 72)])[::-1]; put(r[-int(BAR * SR):], 8 * BAR, .09, 0, .6)
for b, g in ((13, .5), (23, .8), (25, .5), (29, .7), (30, .9)): put(thump(70, 30, 1.6, 2.6), b * BAR, g * .55, 0, .3)

G = {'intro': .80, 'v1': .78, 'pre1': .74, 'cho': 1.0, 'v2': .80, 'pre2': .86, 'fin': 1.12, 'out': .84}
master(sys.argv[1], [G[SEC(b)] for b in range(33)])
