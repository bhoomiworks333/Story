# Voice + soft pluck bed (12 dB under) + light sfx on the beats. Writes mix-pre.wav; loudnorm afterwards.
import numpy as np, soundfile as sf, json, re
SR = 48000; src = open('timeline.js').read()
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1)); N = int(END * SR); rng = np.random.default_rng(7)
def W(l, w): return next(x['s'] for x in WORDS if x['l'] == l and re.sub(r'[,.?]', '', x['w']).lower() == w)
voice, sr = sf.read('voice.wav'); voice = voice if voice.ndim == 1 else voice.mean(1); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += sig[:j - i] * g
def env(n, a=.003, r=.1): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def tone(f, d, a=.002, r=.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, k):
    from scipy.signal import lfilter; return lfilter([k], [1, k - 1], x)
def pluck(f, d=.6): return sum(a * tone(f * h, d, .002, .18 / h) for h, a in [(1, 1), (2, .4), (3, .15)])
# bed: 92 bpm, soft plucked arpeggio over 4 chords, light shaker
beat = 60 / 92; CH = [[261.6, 329.6, 392, 493.9], [220, 261.6, 329.6, 392], [174.6, 220, 261.6, 329.6], [196, 246.9, 293.7, 392]]
t = 0; k = 0
while t < END:
    c = CH[(k // 8) % 4]; put(mus, t, pluck(c[k % 4] * (2 if k % 8 >= 4 else 1) / 2), .35)
    if k % 2 == 0: put(mus, t, tone(c[0] / 4, .5, .004, .25), .5)
    put(mus, t + beat / 4, lp(noise(.05), .6) * env(int(.05 * SR), .001, .012), .12)
    t += beat / 2; k += 1
def whoosh(d): n = noise(d); x = np.linspace(0, 1, len(n)); return lp(n, .12) * np.sin(np.pi * x) ** 2
def pop(f=900): s = tone(f, .12, .001, .03); s[:int(.02 * SR)] += .3 * noise(.02) * env(int(.02 * SR), .0005, .004); return s
def thud(): s = tone(80, .3, .002, .09); s[:int(.08 * SR)] += lp(noise(.08), .3) * env(int(.08 * SR), .001, .02); return s
def chime(): return sum(a * tone(1046 * h, 1.2, .002, .45 / h) for h, a in [(1, .6), (2, .25), (3, .1)])
# scene 1: laser hiss on the cut, whoosh as the parts lift, pop on "tukda"
put(sfx, W(0, 'job'), lp(noise(W(0, 'baad') + .2 - W(0, 'job')), .5) * .25)
put(sfx, W(0, 'baad'), whoosh(.6), .6); put(sfx, W(0, 'tukda'), pop(700), .8)
put(sfx, W(1, 'side') + .4, thud(), .9); put(sfx, W(1, 'socha'), pop(1200), .5)
put(sfx, W(2, 'job') - .25, whoosh(.4), .4)
for i in range(4): put(sfx, W(2, 'kisi') + .18 * i, pop(600 + 120 * i), .7)
put(sfx, W(3, 'nayi') - .1, thud(), .8)
put(sfx, LINES[4][0] - .2, whoosh(.5), .5)
put(sfx, W(4, 'bacha') - .35, whoosh(.6), .4); put(sfx, W(4, 'save'), chime(), .5)
put(sfx, W(5, 'wahi') - .3, whoosh(.6), .45)
for i in range(15): put(sfx, W(5, 'use') + .15 + .06 * i, tone(2400 + rng.random() * 500, .03, .0005, .006), .3)
put(sfx, W(6, 'tukde'), chime(), .4); put(sfx, W(6, 'baad'), thud(), .7)
put(sfx, LINES[7][0] - .2, whoosh(.5), .4)
v = voice / np.abs(voice).max()
duck = np.convolve((np.abs(v) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .35 * np.clip(duck * 3, 0, 1)
fade = np.ones(N); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
mix = v * .9 + mus / np.abs(mus).max() * .2 * duck * fade + sfx / np.abs(sfx).max() * .3
mix /= np.abs(mix).max() / .89
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
