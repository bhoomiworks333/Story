# Voice + the real machine sound (low, under everything) + a light beat + sfx on the cuts and chips.
import numpy as np, soundfile as sf, re, json
from scipy.signal import lfilter
SR = 48000; END = 24.6; N = int(END * SR); rng = np.random.default_rng(3)
src = open('timeline.js').read()
SEGS = json.loads(re.search(r'const SEGS = (\[.*?\]);', src, re.S).group(1).replace("'", '"'))
def mono(p):
    a, sr = sf.read(p); a = a if a.ndim == 1 else a.mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a
voice = np.pad(mono('voice.wav'), (0, N))[:N]; mach = mono('src/machine.wav'); mach = np.tile(mach, 3)[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += sig[:j - i] * g
def lp(x, k): return lfilter([k], [1, k - 1], x)
def hp(x, k): return x - lp(x, k)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def env(n, a, r): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def tone(f, d, a=.002, r=.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def kick(): x = np.arange(int(.35 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-x / .03)) / SR) * np.exp(-x / .14)
def hat(): n = hp(noise(.04), .05); return n * env(len(n), .0005, .01)
def clap(): n = hp(noise(.18), .3); return n * env(len(n), .001, .05)
def bass(f, d=.3): x = np.arange(int(d * SR)) / SR; return lp(np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x), .5) * np.minimum(1, x / .005) * np.exp(-x / .25)
def whoosh(d): n = noise(d); x = np.linspace(0, 1, len(n)); return lp(n, .12) * np.sin(np.pi * x) ** 2
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
def chime(): return sum(a * tone(1046 * h, 1.0, .002, .4 / h) for h, a in [(1, .6), (2, .25), (3, .1)])
BEAT = 60 / 98; ROOTS = [55, 55, 43.65, 49]
for b in range(int(END / BEAT)):
    t = b * BEAT; f = ROOTS[(b // 4) % 4]
    put(mus, t, kick(), .8 if b % 2 == 0 else .5)
    if b % 2 == 1: put(mus, t, clap(), .35)
    put(mus, t + BEAT / 2, hat(), .35); put(mus, t, hat(), .15)
    put(mus, t, bass(f), .5); put(mus, t + BEAT * .75, bass(f * 2, .15), .25)
for t in [2.6, 3.85, 5.2, 10.25, 11.35, 14.6, 18.6]: put(sfx, t - .2, whoosh(.4), .5)
for t in [3.9, SEGS[4][0], SEGS[6][0], SEGS[10][0], SEGS[11][0], SEGS[12][0] + .3, SEGS[14][0], SEGS[15][0]]: put(sfx, t, pop(1000), .5)
for k in range(8): put(sfx, 6.3 + k * .3, tone(1800 + 120 * k, .08, .001, .03), .25)       # each cut line lighting up
put(sfx, SEGS[9][0] + .3, chime(), .35); put(sfx, SEGS[12][0] + .3, chime(), .3)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .4 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
m = hp(mach, .02); m /= np.abs(m).max()
mix = v * .9 + mus / np.abs(mus).max() * .16 * duck * fade + m * .14 * fade + sfx / np.abs(sfx).max() * .28
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
