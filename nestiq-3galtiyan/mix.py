# Voice + light beat + real machine sound (low) + sfx: a buzzer on each mistake, a check chime on each fix.
import numpy as np, soundfile as sf, re, json
from scipy.signal import lfilter
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(9)
def Wt(l, p, k=0):
    m = [w['s'] for w in WORDS if w['l'] == l and re.sub(r'[^a-z0-9]', '', w['w'].lower()).startswith(p)]; return m[min(k, len(m) - 1)]
def mono(p):
    a, sr = sf.read(p); a = a if a.ndim == 1 else a.mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a
voice = np.pad(mono('voice.wav'), (0, N))[:N]; mach = np.tile(mono('../nestiq-client/src/machine.wav'), 3)[:N]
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
def buzz(): x = np.arange(int(.35 * SR)) / SR; s = np.sign(np.sin(2 * np.pi * 110 * x)) * .5 + np.sign(np.sin(2 * np.pi * 116 * x)) * .5; return lp(s, .3) * np.minimum(1, x / .005) * np.minimum(1, (.35 - x) / .05)
def chime(f=1046): return sum(a * tone(f * h, .9, .002, .35 / h) for h, a in [(1, .6), (2, .25), (3, .1)])
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
BEAT = 60 / 100; ROOTS = [55, 55, 43.65, 49]
for b in range(int(END / BEAT)):
    t = b * BEAT; f = ROOTS[(b // 4) % 4]; bad = LINES[1][0] <= t < LINES[4][0]
    put(mus, t, kick(), .8 if b % 2 == 0 else .45)
    if b % 2 == 1: put(mus, t, clap(), .35)
    put(mus, t + BEAT / 2, hat(), .35); put(mus, t, bass(f * (.944 if bad else 1)), .5)
for l in (1, 2, 3, 4, 6, 7): put(sfx, LINES[l][0] - .3, whoosh(.45), .5)
for l in (1, 2, 3): put(sfx, LINES[l][0], pop(700 + 150 * l), .5)
H = LINES[1][0] - .25
for t in (.45, H * .31 + .55, H * .64 + .75): put(sfx, t, buzz(), .45)
for t in (0, H * .31, H * .64): put(sfx, t, pop(900), .4)
for t in (Wt(1, 'pachchees') + .6, Wt(2, 'ek') + .3, Wt(3, 'nikla') + .1): put(sfx, t, buzz(), .55)
x = np.arange(int(.7 * SR)) / SR; put(sfx, Wt(2, 'kaat') - .2, hp(noise(.7), .2) * (.4 + .6 * np.sin(np.pi * x / .7)) * .5, .6)   # torch hiss along the bend line
for i in range(3): put(sfx, Wt(4, 'pakad') + i * .18, tone(1500 + 200 * i, .1, .001, .04), .4)
for i, (l, p) in enumerate([(5, 'inch'), (5, 'bend'), (5, 'chhota')]): put(sfx, Wt(l, p), chime(1046 * (1.12 ** i)), .45)
for i in range(3): put(sfx, Wt(6, 'report') + i * .35, pop(1200), .35)
put(sfx, Wt(7, 'comment'), pop(1100), .5)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .4 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.3 * SR):] = np.linspace(1, 0, int(1.3 * SR))
m = hp(mach, .02); m /= np.abs(m).max(); mg = np.ones(N) * .05; mg[:int(LINES[1][0] * SR)] = .16
mix = v * .9 + mus / np.abs(mus).max() * .16 * duck * fade + m * mg * fade + sfx / np.abs(sfx).max() * .3
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
