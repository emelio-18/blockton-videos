import numpy as np
SR=48000; rng=np.random.default_rng(3)
import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
def bp(x, lo=None, hi=None, o=2):
    if lo and hi:
        s = butter(o, [lo, hi], 'band', fs=SR, output='sos')
    elif lo:
        s = butter(o, lo, 'high', fs=SR, output='sos')
    else:
        s = butter(o, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
T = lambda d: np.arange(int(d * SR)) / SR
def put(b, x, t, g=1, pan=0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    x = x[:N - i]
    b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.2
    b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def pluck(m, d=1.1, br=0.5):
    f = mf(m)
    p = SR / f
    n = int(d * SR)
    L = int(p)
    ex = bp(rng.uniform(-1, 1, L * 4), hi=2500 + 5000 * br)[-L:]
    y = np.zeros(n)
    buf = ex.copy()
    k = 0
    out = []
    while k < n:
        out.append(buf.copy())
        buf = 0.996 * (0.5 * buf + 0.5 * np.roll(buf, 1))
        k += L
    y = np.concatenate(out)[:n]
    r = f / (SR / L)
    idx = np.arange(0, n - 1, r)
    y = np.interp(idx, np.arange(n), y)
    t = np.arange(len(y)) / SR
    y *= np.exp(-t * 2.2)
    return y / np.abs(y).max()
def flute(m, d, vib=1):
    t = T(d)
    f = mf(m) * (1 + 0.006 * vib * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph) + 0.03 * bp(rng.normal(size=len(t)), 1500, 6000)
    e = np.clip(t / 0.06, 0, 1) * np.clip((d - t) / 0.12, 0, 1)
    return y * e * 0.6
def pad(ms, d):
    t = T(d)
    y = sum((np.sin(2 * np.pi * mf(m) * k * t + m + k) / k ** 1.7 for m in ms for k in (1, 2, 3)))
    return bp(y, hi=1400) * np.clip(t / 0.5, 0, 1) * np.clip((d - t) / 0.5, 0, 1) / len(ms)
def drum(f0=70, d=0.7, n=0.25):
    t = T(d)
    return np.sin(2 * np.pi * (f0 * t + f0 * 0.9 * (1 - np.exp(-t * 24)) / 24 * 1.6)) * np.exp(-t * 6.5) + n * bp(rng.normal(size=len(t)), 200, 1800) * np.exp(-t * 38)
def wood(f=1100):
    t = T(0.12)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.6 * t)) * np.exp(-t * 55)
def shk():
    t = T(0.09)
    return bp(rng.normal(size=len(t)), 6000) * np.exp(-t * 45)
def gong(d=3.2):
    t = T(d)
    y = sum((a * np.sin(2 * np.pi * f * (1 + 0.004 * np.exp(-t * 2)) * t + f) * np.exp(-t * r) for f, a, r in ((98, 1, 1.0), (147, 0.7, 1.2), (211, 0.6, 1.5), (287, 0.5, 1.9), (402, 0.45, 2.6), (561, 0.3, 3.4), (823, 0.25, 4.6))))
    return y * np.clip(t / 0.01, 0, 1) / 3
def whoosh(d=0.4, a=400, b=4000):
    t = T(d)
    x = rng.normal(size=len(t))
    u = t / d
    lo = bp(x, a, a * 2.6)
    hi = bp(x, b * 0.5, b)
    return (lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 1.6
def popn(f=520, d=0.13):
    t = T(d)
    return np.sin(2 * np.pi * (f * t + f * 3.2 * t * t)) * np.exp(-t * 24) * np.clip(t / 0.002, 0, 1)
def bell(f=1320, d=0.6):
    t = T(d)
    return sum((np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * r) for k, a, r in ((1, 1, 6), (2.01, 0.5, 9), (3.02, 0.25, 14)))) * 0.6
def buzz(d=0.34):
    t = T(d)
    f = 150 * np.exp(-t * 1.2)
    ph = np.cumsum(f) / SR
    return bp(np.sign(np.sin(2 * np.pi * ph)), 90, 1500) * np.exp(-t * 5)
def rumble(d):
    x = bp(rng.normal(size=int(d * SR)), 28, 130, 3)
    return x / np.abs(x).max()
def quack(p=1):
    t = T(0.2)
    f = (360 + 120 * np.sin(np.pi * t / 0.2)) * p
    ph = np.cumsum(f) / SR
    return bp(2 * (ph % 1) - 1, 500, 2600) * np.sin(np.pi * t / 0.2) ** 0.5
def swind(d, lo=250, hi=1400):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = rng.normal(size=n)
    a = bp(x, lo, lo * 2.4)
    b = bp(x, hi * 0.6, hi)
    m = 0.5 + 0.5 * np.sin(2 * np.pi * 0.55 * t + 1) * np.sin(2 * np.pi * 0.23 * t)
    return (a * (1 - m) + b * m * 0.8) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.8 * t))
def stomp(f=70):
    t = T(0.28)
    return np.sin(2 * np.pi * (f * t + f * (1 - np.exp(-t * 30)) / 30 * 1.5)) * np.exp(-t * 15) + 0.5 * bp(rng.normal(size=len(t)), 300, 2600) * np.exp(-t * 40)
def floorpop(i=0):
    x = np.zeros(int(0.34 * SR))
    a = wood(620 * 2 ** (i / 12))
    b = stomp(95)
    c = popn(330 * 2 ** (i / 12), 0.16)
    x[:len(b)] += b * 0.8
    x[:len(a)] += a * 0.6
    x[:len(c)] += c * 0.5
    return x
def shiver(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    g = (np.sin(2 * np.pi * 11 * t) > 0.6).astype(float)
    return bp(rng.normal(size=n), 2500, 6000) * np.convolve(g, np.ones(200) / 200, 'same')
B = 60 / 116
pent = [62, 64, 66, 69, 71, 74, 76, 78, 81]
A1 = [0, 2, 4, 6, 4, 5, 4, 2, 1, 3, 5, 6, 5, 4, 2, 3]
A2 = [4, 5, 6, 8, 6, 5, 4, 2, 4, 6, 7, 8, 7, 6, 5, 4]
def clink(f=2400, d=0.18):
    t = T(d)
    return sum((np.sin(2 * np.pi * f * k * t + k) * a * np.exp(-t * r) for k, a, r in ((1, 1, 28), (1.47, 0.7, 34), (2.09, 0.5, 40), (2.76, 0.35, 50)))) * 0.5
def jingle(d, rate=30, g=1.0):
    x = np.zeros(int((d + 0.2) * SR))
    n = int(d * rate)
    for i in range(n):
        c = clink(rng.uniform(1900, 4200))
        j = int(rng.uniform(0, d) * SR)
        x[j:j + len(c)] += c * rng.uniform(0.3, 1)
    return x * g
def vowel(f0a, f0b, F, d, br=0.15, curve=1.0):
    t = T(d)
    f0 = f0a + (f0b - f0a) * (t / d) ** curve
    ph = np.cumsum(f0) / SR
    src = 2 * (ph % 1) - 1 + br * rng.normal(size=len(t))
    y = sum((bp(src, f * 0.85, f * 1.15) * g for f, g in F))
    return y / np.abs(y).max()
def gasp(f0a=260, f0b=430, d=0.42):
    v = vowel(f0a, f0b, ((800, 1), (1200, 0.7), (2700, 0.25)), d, 0.5)
    n = bp(rng.normal(size=len(v)), 900, 4000) * 0.5
    t = T(d)
    e = np.clip(t / (d * 0.75), 0, 1) ** 1.5 * np.clip((d - t) / 0.05, 0, 1)
    return (v * 0.8 + n) * e
def choo(d=0.62):
    ts = bp(rng.normal(size=int(0.11 * SR)), 2500, 9000)
    ts *= np.sin(np.pi * np.linspace(0, 1, len(ts))) ** 0.5
    v = vowel(520, 230, ((320, 1), (850, 0.6), (2250, 0.2)), d, 0.35, 0.6)
    t = T(d)
    v *= np.exp(-t * 3.2) * np.clip(t / 0.02, 0, 1)
    sp = bp(rng.normal(size=len(t)), 1200, 7000) * np.exp(-t * 5)
    x = np.zeros(int((d + 0.12) * SR))
    x[:len(ts)] += ts * 1.2
    o = int(0.07 * SR)
    x[o:o + len(v)] += v * 1.1 + sp * 0.6
    return x / np.abs(x).max()
def squeak(a=900, b=1500, d=0.16):
    t = T(d)
    f = a + (b - a) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
def slide(a, b, d):
    t = T(d)
    f = a * (b / a) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5
def cheer(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum((bp(rng.normal(size=n), f * 0.9, f * 1.1) * (0.6 + 0.4 * np.sin(2 * np.pi * (3 + i * 0.7) * t + i)) for i, f in enumerate((500, 760, 1100, 1500, 2200))))
    return x * np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
def splat(d=0.3, g=1):
    t = T(d)
    x = bp(rng.normal(size=len(t)), 150, 2400) * np.exp(-t * 16) + 0.6 * bp(rng.normal(size=len(t)), 2000, 7000) * np.exp(-t * 30) + 0.5 * np.sin(2 * np.pi * (110 * t)) * np.exp(-t * 25)
    return x / np.abs(x).max() * g
def crunch(d=0.45):
    t = T(d)
    g = (rng.random(len(t)) < 0.004).astype(float)
    x = np.convolve(g, np.ones(60) / 60, 'same') * bp(rng.normal(size=len(t)), 900, 6000) * 8
    return x * np.exp(-t * 6)
def laugh(f0, n=4, gap=0.17):
    x = np.zeros(int((n * gap + 0.3) * SR))
    for i in range(n):
        v = vowel(f0 * (1 - 0.04 * i), f0 * (0.92 - 0.04 * i), ((750, 1), (1200, 0.6), (2600, 0.2)), 0.13, 0.35)
        e = np.sin(np.pi * np.linspace(0, 1, len(v)))
        j = int(i * gap * SR)
        hh = bp(rng.normal(size=int(0.04 * SR)), 1500, 5000) * 0.3
        x[j:j + len(hh)] += hh
        x[j + len(hh):j + len(hh) + len(v)] += v * e
    return x / np.abs(x).max()
def creak(d=0.6):
    t = T(d)
    f = 70 + 40 * np.sin(2 * np.pi * 1.3 * t)
    ph = np.cumsum(f) / SR
    return bp(np.sign(np.sin(2 * np.pi * ph)) * (1 + 0.5 * rng.normal(size=len(t))), 300, 2500) * np.sin(np.pi * t / d) * 0.5
def verb(x, d=1.6, g=0.2, hi=5000):
    n = int(d * SR)
    ir = np.stack([bp(rng.normal(size=n), 250, hi) * np.exp(-np.arange(n) / SR * 5.2 / d) for _ in (0, 1)], 1)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)