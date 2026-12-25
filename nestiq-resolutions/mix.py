# Voice + a light pluck bed (about 12 dB under) + sfx on the beats. Writes mix-pre.wav; loudnorm afterwards.
import numpy as np, soundfile as sf, json, re
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(5)
def W(l, w): return next(x['s'] for x in WORDS if x['l'] == l and re.sub(r'[^a-z0-9₹%]', '', x['w'].lower()).startswith(w))
voice, _ = sf.read('voice.wav'); voice = voice if voice.ndim == 1 else voice.mean(1); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += sig[:j - i] * g
def env(n, a=.003, r=.1): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def tone(f, d, a=.002, r=.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, k):
    from scipy.signal import lfilter; return lfilter([k], [1, k - 1], x)
def pluck(f, d=.6): return sum(a * tone(f * h, d, .002, .2 / h) for h, a in [(1, 1), (2, .4), (3, .15)])
beat = 60 / 96; CH = [[261.6, 329.6, 392, 523.3], [220, 261.6, 329.6, 440], [174.6, 220, 261.6, 349.2], [196, 246.9, 293.7, 392]]
t = 0; k = 0
while t < END:
    c = CH[(k // 8) % 4]; put(mus, t, pluck(c[[0, 2, 1, 3][k % 4]]), .35)
    if k % 4 == 0: put(mus, t, tone(c[0] / 4, .6, .004, .3), .6)
    if k % 4 == 2: put(mus, t, lp(noise(.1), .5) * env(int(.1 * SR), .001, .03), .4)
    put(mus, t + beat / 4, lp(noise(.04), .7) * env(int(.04 * SR), .001, .01), .12)
    t += beat / 2; k += 1
def whoosh(d): n = noise(d); x = np.linspace(0, 1, len(n)); return lp(n, .12) * np.sin(np.pi * x) ** 2
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
def thud(): s = tone(80, .3, .002, .09); s[:int(.08 * SR)] += lp(noise(.08), .3) * env(int(.08 * SR), .001, .02); return s
def chime(): return sum(a * tone(1046 * h, 1.0, .002, .4 / h) for h, a in [(1, .6), (2, .25), (3, .1)])
def scribble(d): n = lp(noise(d), .3); x = np.arange(len(n)) / SR; return n * (.5 + .5 * np.sin(2 * np.pi * 9 * x)) * .6
def tick(): return tone(2800, .02, .0005, .004)
put(sfx, W(1, 'gym'), scribble(.5), .6); put(sfx, W(2, 'band'), scribble(.3), .8)
put(sfx, LINES[3][0] - .2, whoosh(.4), .5)                                            # page flip
for l, line in [(4, 5), (6, 7), (8, 9)]:
    put(sfx, LINES[l][0], pop(700 + 100 * l), .7); put(sfx, LINES[line][1] - .15, chime(), .35)
for i in range(int((W(5, 'nahi') - LINES[4][0]) / .12)): put(sfx, LINES[4][0] + i * .12, tick(), .45)   # the fast clock
put(sfx, W(5, 'nahi'), thud(), .6)
put(sfx, W(7, 'holes'), pop(500), .6); put(sfx, W(7, 'bin'), whoosh(.4), .4); put(sfx, W(7, 'nahi') + .3, thud(), .6)
for w in ('customer', 'kal', 'aaj'): put(sfx, W(9, w) - .1, pop(1300), .5)
for i in range(4): put(sfx, W(10, 'january') + i * .5, tone(600, .08, .001, .03), .4)
put(sfx, LINES[11][0] - .2, whoosh(.5), .5)
r0, r1 = W(11, 'pehla') - .1, W(11, 'seconds') + .2
for i in range(26): put(sfx, r0 + (r1 - r0) * (i / 26) ** .8, tone(2400 + rng.random() * 500, .03, .0005, .006), .3)
put(sfx, LINES[12][0] - .25, whoosh(.5), .35)
for w in ('sheets', 'material', 'poora', 'report'): put(sfx, W(13, w) - .1, pop(900), .35)
put(sfx, W(14, 'tootega'), thud(), .9); put(sfx, W(14, 'tootega') + .05, chime(), .4)
put(sfx, LINES[15][0] - .2, whoosh(.5), .4); put(sfx, W(16, 'comment'), pop(1100), .5)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .35 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
mix = v * .9 + mus / np.abs(mus).max() * .2 * duck * fade + sfx / np.abs(sfx).max() * .3
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
