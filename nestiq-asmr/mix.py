# Calm score, no voice: a soft pad (4 chords over the 21 s loop), a soft note as each part finishes, a quiet torch hiss while cutting, a shimmer when the parts fill.
import numpy as np, soundfile as sf
from scipy.signal import lfilter
SR = 48000; END = 21.0; N = int(END * SR); rng = np.random.default_rng(3)
T0, DT = .5, .88; FILL = T0 + 16 * DT + .3; LIFT = FILL + .8
def lp(x, k): return lfilter([k], [1, k - 1], x)
def hp(x, k): return x - lp(x, k)
x = np.arange(N) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
pad = np.zeros(N)
CH = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59]]   # Cmaj7, Am7, Fmaj7, G
seg = END / 4
for i, ch in enumerate(CH):
    a, b = i * seg, (i + 1) * seg + .6
    m = (x >= a - .6) & (x < b); tt = x[m] - a
    env = np.minimum(1, (tt + .6) / 1.4) * np.minimum(1, (b - x[m]) / 1.2)
    for n in ch:
        f = hz(n + 12)
        pad[m] += env * (np.sin(2 * np.pi * f * x[m]) + .35 * np.sin(2 * np.pi * f * 2.003 * x[m]) + .5 * np.sin(2 * np.pi * f * .5 * x[m])) * .25
pad = lp(pad, .08) * (1 + .08 * np.sin(2 * np.pi * .25 * x))
sfx = np.zeros(N)
def put(t, sig, gn=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: sfx[i:j] += sig[:j - i] * gn
def pluck(f, d=1.6):
    tt = np.arange(int(d * SR)) / SR; e = np.minimum(1, tt / .004) * np.exp(-tt / .45)
    return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt) + .1 * np.sin(2 * np.pi * 3 * f * tt)) * e
PENT = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98, 100, 103, 105, 108]
for i in range(16): put(T0 + (i + 1) * DT - .08, pluck(hz(PENT[i] - 12)), .35)
hiss = hp(rng.uniform(-1, 1, N), .3) * .5 + lp(rng.uniform(-1, 1, N), .04) * .6
cut = ((x >= T0) & (x < T0 + 16 * DT)).astype(float) * (.7 + .3 * np.sin(2 * np.pi * 7 * x))
cut = np.convolve(cut, np.ones(2400) / 2400, 'same')
sfx += hiss * cut * .05
for k, n in enumerate([84, 88, 91, 96]): put(FILL + k * .12, pluck(hz(n), 2.5), .25)
put(LIFT + .5, pluck(hz(72), 3.0), .3); put(LIFT + .5, pluck(hz(79), 3.0), .2)
mix = pad / np.abs(pad).max() * .5 + sfx / max(1e-9, np.abs(sfx).max()) * .5
ramp = int(.15 * SR); mix[:ramp] *= np.linspace(0, 1, ramp); mix[-ramp:] *= np.linspace(1, 0, ramp)
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
