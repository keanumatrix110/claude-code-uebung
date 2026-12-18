"""Self-made music bed and sound effects for video 01 (no external samples). Writes music.wav and sfx.wav (48 kHz)."""
import numpy as np, wave, sys, os
SR = 48000
DUR = 38.9
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(5)
t_all = np.arange(int(DUR * SR)) / SR


def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lowpass_fast(x, cutoff, passes=2):
    from numpy.fft import rfft, irfft, rfftfreq
    X = rfft(x)
    f = rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** (2 * passes))
    return irfft(X, len(x))


def bandpass_fast(x, lo, hi):
    from numpy.fft import rfft, irfft, rfftfreq
    X = rfft(x)
    f = rfftfreq(len(x), 1 / SR)
    X *= ((f > lo) & (f < hi)).astype(float)
    return irfft(X, len(x))


music = np.zeros_like(t_all)
# pad: Am - F - C - G (4.8 s each), then lift to C major at the festival
prog = [(0, [57, 60, 64]), (4.8, [53, 57, 60]), (9.6, [48, 55, 64]), (14.4, [55, 59, 62]),
        (19.2, [57, 60, 64]), (24.0, [53, 57, 60]), (28.8, [48, 55, 64]), (31.6, [52, 55, 59]),
        (35.0, [48, 55, 64]), (37.0, [53, 57, 65])]
for i, (st, chord) in enumerate(prog):
    en = prog[i + 1][0] if i + 1 < len(prog) else DUR
    n = int((en - st + 0.6) * SR)
    tt = np.arange(n) / SR
    seg = np.zeros(n)
    for m in chord + [chord[0] - 12]:
        f = note(m)
        for k, amp in ((1, 1.0), (2, 0.25), (3, 0.08)):
            seg += amp * np.sin(2 * np.pi * f * k * tt + rng.uniform(0, 6.28)) * (1 + 0.003 * np.sin(2 * np.pi * 0.3 * tt))
    seg *= env(n, 0.8, 0.8) * 0.06
    s0 = int(st * SR)
    e0 = min(len(music), s0 + n)
    music[s0:e0] += seg[: e0 - s0]
# soft plucked arpeggio, 90 bpm eighths, from 1 s
step = 60 / 90 / 2
tpos = 1.0
k = 0
while tpos < DUR - 0.5:
    chord = [c for s, c in prog if s <= tpos][-1]
    m = chord[k % 3] + 12
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    pl = np.sin(2 * np.pi * note(m) * tt) * np.exp(-tt * 5.5) * 0.035
    s0 = int(tpos * SR)
    e0 = min(len(music), s0 + n)
    music[s0:e0] += pl[: e0 - s0]
    tpos += step
    k += 1
music = lowpass_fast(music, 2500)
# simple room: a few decaying echoes
rev = np.zeros_like(music)
for d, g in ((0.031, 0.35), (0.067, 0.25), (0.113, 0.18), (0.173, 0.12), (0.241, 0.08)):
    s = int(d * SR)
    rev[s:] += music[:-s] * g
music = music + rev
# drop-out at "und erstickt" (33.80 .. 34.95), fade at the end
g = np.ones_like(music)
a, b = int(33.65 * SR), int(33.85 * SR)
g[a:b] = np.linspace(1, 0, b - a)
g[b:int(34.95 * SR)] = 0
c = int(34.95 * SR)
g[c:c + int(0.5 * SR)] = np.linspace(0, 1, int(0.5 * SR))
fe = int(38.3 * SR)
g[fe:] = np.linspace(1, 0.03, len(g) - fe)
g[:int(0.15 * SR)] *= np.linspace(0, 1, int(0.15 * SR))
music *= g

sfx = np.zeros_like(t_all)
# SFX 1: dull axe thud on "trifft" (9.72 s)
n = int(0.6 * SR)
tt = np.arange(n) / SR
thud = (np.sin(2 * np.pi * 62 * tt) * np.exp(-tt * 9) * 0.9
        + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 25) * 0.4
        + lowpass_fast(rng.normal(0, 1, n), 1200) * np.exp(-tt * 40) * 0.8)
s0 = int(9.72 * SR)
sfx[s0:s0 + n] += thud * 0.5
# SFX 2: soft applause in the tent (29.10 .. 30.40)
st, en = 29.1, 30.4
n = int((en - st) * SR)
claps = np.zeros(n)
for _ in range(260):
    p = rng.integers(0, n - 2000)
    ln = rng.integers(300, 900)
    burst = rng.normal(0, 1, ln) * np.exp(-np.arange(ln) / (ln / 5))
    claps[p:p + ln] += burst * rng.uniform(0.3, 1.0)
claps = bandpass_fast(claps, 700, 6000) * env(n, 0.25, 0.5) * 0.06
s0 = int(st * SR)
sfx[s0:s0 + n] += claps


def write(name, x):
    x = np.clip(x, -1, 1)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


write("music.wav", music)
write("sfx.wav", sfx)
print("ok", len(music) / SR)
