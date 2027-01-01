# Voice + light beat + sfx: ticks on the countdown, a thunk per part landing, a buzzer on "bahar", chimes as NestIQ fits them.
import numpy as np, soundfile as sf, re, json
from scipy.signal import lfilter
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(7)
def Wt(l, p, k=0):
    m = [w['s'] for w in WORDS if w['l'] == l and re.sub(r'[^a-z0-9]', '', w['w'].lower()).startswith(p)]; return m[min(k, len(m) - 1)]
a, sr = sf.read('voice.wav'); a = a if a.ndim == 1 else a.mean(1); voice = np.pad(a, (0, N))[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.):
    i = int(max(0, t) * SR); j = min(N, i + len(sig))
    if i < N: buf[i:j] += sig[:j - i] * g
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
def hiss(d):
    n = hp(noise(d), .25) + .5 * lp(noise(d), .05); x = np.arange(len(n)) / SR; fl = .75 + .25 * np.sin(2 * np.pi * 13 * x) * np.sin(2 * np.pi * 3.1 * x)
    return n * fl * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .08)
BEAT = 60 / 100; ROOTS = [55, 55, 43.65, 49]
for b in range(int(END / BEAT)):
    t = b * BEAT; f = ROOTS[(b // 4) % 4]; bad = LINES[2][0] <= t < LINES[4][0]
    put(mus, t, kick(), .8 if b % 2 == 0 else .45)
    if b % 2 == 1: put(mus, t, clap(), .35)
    put(mus, t + BEAT / 2, hat(), .35); put(mus, t, bass(f * (.944 if bad else 1)), .5)
def thunk(f=180): x = np.arange(int(.18 * SR)) / SR; return (np.sin(2 * np.pi * f * x) * np.exp(-x / .04) + .3 * lp(noise(.18), .2) * np.exp(-x / .02))
put(sfx, 0, pop(900), .4); put(sfx, Wt(0, 'haan'), pop(1000), .4); put(sfx, Wt(0, 'na'), pop(800), .4)
for i, t in enumerate((Wt(1, 'teen'), Wt(1, 'do'), Wt(1, 'ek'))): put(sfx, t, tone(880 if i < 2 else 1320, .25, .002, .08), .6)
manA, manB = Wt(2, 'pehle'), Wt(3, 'nahi') - .35
for i in range(10): put(sfx, manA + i * (manB - manA) / 10 + .33, thunk(160 + 10 * i), .5)
put(sfx, Wt(3, 'nahi'), buzz(), .55); put(sfx, Wt(3, 'chaar') - .1, buzz(), .45)
nqA, lA, hA = Wt(4, 'ab'), Wt(4, 'asli'), Wt(4, 'holes')
put(sfx, nqA - .4, whoosh(.5), .5); put(sfx, nqA - .2, pop(1000), .5)
notes = [523, 587, 659, 784, 880, 988, 1046, 1175, 1318, 1568, 1760, 2093]
ts = [nqA + .9 + i * .15 + .5 for i in range(4)] + [lA - .1 + i * .2 + .5 for i in range(4)] + [hA - .1 + i * .15 + .5 for i in range(4)]
for t, f in zip(ts, notes): put(sfx, t, tone(f, .4, .002, .12), .45)
put(sfx, Wt(5, 'sab'), chime(1046), .6); put(sfx, Wt(5, 'sab') + .05, thunk(120), .6)
put(sfx, LINES[6][0] - .15, pop(1100), .5); put(sfx, LINES[6][0] + 1.35, whoosh(.5), .4); put(sfx, Wt(6, 'comment'), pop(1100), .5)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .4 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.3 * SR):] = np.linspace(1, 0, int(1.3 * SR))
mix = v * .9 + mus / np.abs(mus).max() * .16 * duck * fade + sfx / np.abs(sfx).max() * .3
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
