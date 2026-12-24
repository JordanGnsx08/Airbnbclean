"""Instruments and mix bus shared by both scores."""
import wave, numpy as np
SR = 48000; BEAT = 60 / 88; BAR = 4 * BEAT; LEN = 90.0; N = int(SR * LEN)
rng = np.random.default_rng(1)
dry = np.zeros((N + SR * 6, 2)); wet = np.zeros_like(dry); duck = np.ones(N + SR * 6)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(x, t, g=1., pan=0., send=.2):
    i = int(max(t, 0) * SR); x = x[:len(dry) - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); s = np.stack([x * l, x * r], 1) * g
    dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * send
def T(d): return np.arange(int(d * SR)) / SR
def lp(x, f):
    F = np.fft.rfft(x, len(x) + 4096); w = np.fft.rfftfreq(len(x) + 4096, 1 / SR); return np.fft.irfft(F / (1 + (w / f) ** 4) ** .5)[:len(x)]
def hp(x, f): return x - lp(x, f)
def env(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2; return e
def thump(f0=95, f1=44, d=.32, k=11): t = T(d); return np.sin(2 * np.pi * (f1 * t + (f0 - f1) / 38 * (1 - np.exp(-38 * t)))) * np.exp(-k * t) * np.minimum(1, t * 500)
def bass(m, d):
    t = T(d); f = hz(m); x = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t + .3) * np.exp(-3 * t) + .10 * np.sin(6 * np.pi * f * t) * np.exp(-6 * t)
    return np.tanh(1.3 * x) * env(len(t), .012, min(.12, d * .4)) * (.65 + .35 * np.exp(-2.5 * t))
def pad(notes, d, bright=900):
    t = T(d); x = np.zeros((len(t), 2))
    for m in notes:
        for k, c in enumerate((-.07, .0, .08)):
            f = hz(m + c); ph = rng.uniform(0, 6.28); s = sum(np.sin(2 * np.pi * f * h * t + ph * h) / h ** 1.35 for h in range(1, 8)); p = (-.6, 0, .6)[k]
            x[:, 0] += s * (1 - p) / 2; x[:, 1] += s * (1 + p) / 2
    e = env(len(t), min(.7, d * .3), min(.9, d * .35))[:, None]
    return np.stack([lp(x[:, 0], bright), lp(x[:, 1], bright)], 1) * e / len(notes)
def keys(m, d=1.6, v=1.):
    t = T(d); f = hz(m); mod = np.sin(2 * np.pi * f * t) * (1.1 * v * np.exp(-3.5 * t) + .12) + .25 * v * np.sin(2 * np.pi * 14 * f * t) * np.exp(-16 * t)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-2.0 * t) * np.minimum(1, t * 250) * env(len(t), .002, .15) * (1 + .12 * np.sin(2 * np.pi * 4.6 * t))
def pluck(m, d=1.4, damp=.996, seed=0):
    """Karplus-Strong string: the thread"""
    p = int(SR / hz(m)); r = np.random.default_rng(seed); b = lp(r.uniform(-1, 1, p + 64), 4200)[:p]; n = int(d * SR); o = np.empty(n)
    for i in range(0, n, p):
        k = min(p, n - i); o[i:i + k] = b[:k]; b = damp * .5 * (b + np.roll(b, 1))
    return o / (abs(o).max() + 1e-9) * env(n, .001, .2)
def bow(m, d, m0=None):
    """soft cello-like voice with a small slide in"""
    t = T(d); g = (m0 - m if m0 else 0) * np.exp(-t * 16); vib = .16 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .25) * 2.5, 0, 1); f = hz(m + g + vib); ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(sum(np.sin(h * ph) / h ** 1.15 for h in range(1, 10)), 1900) * env(len(t), min(.12, d * .3), min(.28, d * .4))
def noise(d, lo, hi): return lp(hp(rng.normal(0, 1, int(d * SR)), lo), hi)
def bell(m, d=2.6): t = T(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-k * t) for a, r, k in ((1, 1, 2.2), (.5, 2.76, 4), (.25, 5.4, 7))) * np.minimum(1, t * 400)
def sweep(d, up=True, lo=300, hi=5000): x = noise(d, lo, hi); e = np.linspace(0, 1, len(x)) ** 2.4; return x * (e if up else e[::-1])

def master(path, gain, drive=.62):
    """gain: loudness of each of the 33 bars"""
    L_ = int(3.2 * SR); tt = np.arange(L_) / SR; out = dry * duck[:, None]
    for c in (0, 1):                                               # hall
        ir = lp(np.random.default_rng(100 + c).normal(0, 1, L_), 4200) * np.exp(-2.3 * tt) * np.minimum(1, tt * 60); ir /= np.sqrt((ir ** 2).sum()); n = len(wet) + L_
        out[:, c] += hp(np.fft.irfft(np.fft.rfft(wet[:, c], n) * np.fft.rfft(ir, n), n)[:len(wet)], 140) * .55
    out = out[:N]
    out -= .40 * np.stack([lp(out[:, c], 130) for c in (0, 1)], 1)          # keep the bass warm, not heavy
    g = np.repeat(gain, int(BAR * SR) + 1)[:N]; k = int(.25 * SR); g = np.convolve(np.pad(g, k, 'edge'), np.ones(k) / k, 'same')[k:-k]
    out *= g[:, None]; out = np.tanh(out / np.percentile(abs(out), 99.9) * drive); t = np.arange(N) / SR
    fade = np.clip((90 - t) / 1.5, 0, 1) ** 1.2; out *= fade[:, None] * .89 / abs(out).max()
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
