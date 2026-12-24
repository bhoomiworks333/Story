# Voice + a soft festive bed (plucks + sleigh bells, about 12 dB under) + sfx on the beats. Writes mix-pre.wav; loudnorm afterwards.
import numpy as np, soundfile as sf, json, re
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(11)
def W(l, w): return next(x['s'] for x in WORDS if x['l'] == l and re.sub(r'[^a-z0-9₹%]', '', x['w'].lower()).startswith(w))
voice, _ = sf.read('voice.wav'); voice = voice if voice.ndim == 1 else voice.mean(1); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += sig[:j - i] * g
def env(n, a=.003, r=.1): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def tone(f, d, a=.002, r=.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def hp(x):
    from scipy.signal import lfilter; return x - lfilter([.08], [1, -.92], x)
def lp(x, k):
    from scipy.signal import lfilter; return lfilter([k], [1, k - 1], x)
def bell(f, d=1.2): return sum(a * tone(f * h, d, .002, .5 / h) for h, a in [(1, 1), (2.76, .35), (5.4, .12)])
def sleigh(): s = hp(noise(.12)) * env(int(.12 * SR), .001, .03); return s
# bed: 100 bpm, I-vi-IV-V with a bell melody fragment, sleigh bells on the off-beats
beat = .6; CH = [[261.6, 329.6, 392], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]
MEL = [659.3, 587.3, 523.3, 587.3, 659.3, 659.3, 659.3, 0]
t = 0; k = 0
while t < END:
    c = CH[(k // 8) % 4]
    if k % 8 == 0: put(mus, t, sum(tone(f, 4 * beat, .05, 1.2) for f in c) / 3, .5); put(mus, t, tone(c[0] / 2, 2 * beat, .01, .5), .6)
    if k % 2 == 0 and MEL[(k // 2) % 8]: put(mus, t, bell(MEL[(k // 2) % 8]), .18)
    put(mus, t + beat / 2, sleigh(), .25)
    t += beat / 2; k += 1
def whoosh(d): n = noise(d); x = np.linspace(0, 1, len(n)); return lp(n, .12) * np.sin(np.pi * x) ** 2
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
def thud(): s = tone(80, .3, .002, .09); s[:int(.08 * SR)] += lp(noise(.08), .3) * env(int(.08 * SR), .001, .02); return s
def sparkle():
    s = np.zeros(int(1.0 * SR))
    for i in range(9): f = 1500 + 1800 * rng.random(); seg = tone(f, .3, .001, .08); a = int(i * .07 * SR); s[a:a + len(seg)] += seg[:len(s) - a]
    return s
def tick(): return tone(3200, .02, .0005, .004)
put(sfx, 0, lp(noise(END), .02) * .5)                                     # low factory hum under everything
put(sfx, W(1, 'scrap') - .15, whoosh(.5), .5); put(sfx, W(1, 'scrap'), pop(700), .8)
for l in (2, 3, 4): put(sfx, LINES[l][0], pop(600 + 150 * l), .7)
put(sfx, W(5, 'dher'), sparkle(), .6)
put(sfx, LINES[6][0] - .25, whoosh(.5), .4); put(sfx, W(6, '7'), pop(500), .7)
r0, r1 = W(6, 'matlab') + .2, W(6, '₹') + .9
for i in range(22): put(sfx, r0 + (r1 - r0) * (i / 22) ** .6, tick(), .5)
put(sfx, LINES[7][0] - .2, whoosh(.5), .4)
for i in range(8): put(sfx, W(7, 'gift') + i * .09, tone(140, .06, .001, .02), .35)   # gift rattle
put(sfx, W(8, 'nestiq') - .15, thud(), .7); put(sfx, W(8, 'nestiq'), sparkle(), .7)
put(sfx, LINES[9][0] - .25, whoosh(.6), .4); put(sfx, W(10, 'chhote') - .1, whoosh(.6), .35)
put(sfx, LINES[11][0] - .25, whoosh(.5), .4); put(sfx, W(11, 'chhota'), np.sin(2 * np.pi * np.cumsum(np.linspace(900, 300, int(.6 * SR))) / SR) * env(int(.6 * SR), .01, .3), .3)
put(sfx, W(11, 'bada'), bell(784, 1.4), .5)
put(sfx, LINES[12][0] - .2, whoosh(.5), .4); put(sfx, W(12, 'comment'), pop(1100), .6)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .35 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
mix = v * .9 + mus / np.abs(mus).max() * .22 * duck * fade + sfx / np.abs(sfx).max() * .3 * fade
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
