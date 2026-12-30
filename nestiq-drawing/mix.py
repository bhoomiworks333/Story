# Voice + light beat + sfx: key clicks while typing, a buzzer on the typo, a machine whir on the re-run, a scan sweep, ticks as the table fills.
import numpy as np, soundfile as sf, re, json
from scipy.signal import lfilter
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(4)
def Wt(l, p):
    return next(w['s'] for w in WORDS if w['l'] == l and re.sub(r'[^a-z0-9]', '', w['w'].lower()).startswith(p))
a, sr = sf.read('voice.wav'); a = a if a.ndim == 1 else a.mean(1); voice = np.pad(a, (0, N))[:N]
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
def key(): n = hp(noise(.03), .3); return n * env(len(n), .0003, .006) + tone(rng.uniform(1800, 2600), .03, .0003, .004) * .3
def buzz(): x = np.arange(int(.35 * SR)) / SR; s = np.sign(np.sin(2 * np.pi * 110 * x)) * .5 + np.sign(np.sin(2 * np.pi * 116 * x)) * .5; return lp(s, .3) * np.minimum(1, x / .005) * np.minimum(1, (.35 - x) / .05)
def chime(f=1046): return sum(a * tone(f * h, .9, .002, .35 / h) for h, a in [(1, .6), (2, .25), (3, .1)])
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
BEAT = 60 / 100; ROOTS = [55, 55, 43.65, 49]
for b in range(int(END / BEAT)):
    t = b * BEAT; f = ROOTS[(b // 4) % 4]; bad = LINES[2][0] <= t < LINES[3][0]
    put(mus, t, kick(), .8 if b % 2 == 0 else .45)
    if b % 2 == 1: put(mus, t, clap(), .35)
    put(mus, t + BEAT / 2, hat(), .35); put(mus, t, bass(f * (.944 if bad else 1)), .5)
put(sfx, .0, whoosh(.5), .5)
for i in range(5): put(sfx, Wt(0, 'sau') + i * .18, pop(800 + 80 * i), .35)
for start, n in [(Wt(1, 'type'), 8), (Wt(1, 'qty'), 12), (Wt(1, 'assi'), 13), (Wt(1, 'chhe'), 14)]:
    for k in range(n): put(sfx, start + k * .07 + rng.uniform(0, .02), key(), .5)
put(sfx, Wt(2, 'galat') - .2, buzz(), .55); put(sfx, Wt(2, 'order'), buzz(), .45)
x = np.arange(int(1.4 * SR)) / SR; put(sfx, Wt(2, 'machine'), lp(np.sign(np.sin(2 * np.pi * (80 + 40 * x) * x)), .2) * np.sin(np.pi * x / 1.4) * .5, .5)
put(sfx, LINES[3][0] - .25, whoosh(.5), .5); put(sfx, LINES[3][0] + .1, pop(1000), .5)
x = np.arange(int(1.2 * SR)) / SR; put(sfx, Wt(3, 'drawing') - .1, np.sin(2 * np.pi * np.cumsum(400 + 900 * x / 1.2) / SR) * np.sin(np.pi * x / 1.2) * .3, .5)
for w in ('part', 'quantity', 'thickness'): put(sfx, Wt(3, w), pop(1200), .4)
for g in ('thk', 'qty', 'nos'):
    for i in range(5): put(sfx, Wt(4, g) + i * .12, tone(1500 + 60 * i, .06, .001, .02), .35)
for i in range(5): put(sfx, Wt(4, 'har') + i * .3, chime(1046 * (1.06 ** i)), .3)
put(sfx, Wt(5, 'type'), buzz(), .3); put(sfx, Wt(5, 'cutting'), chime(1318), .45)
put(sfx, LINES[6][0] - .2, whoosh(.5), .4); put(sfx, Wt(6, 'comment'), pop(1100), .5)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .4 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.3 * SR):] = np.linspace(1, 0, int(1.3 * SR))
mix = v * .9 + mus / np.abs(mus).max() * .16 * duck * fade + sfx / np.abs(sfx).max() * .3
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
