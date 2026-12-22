# Sound design + music bed for the scrap-bin reel, locked to timeline.js words, mixed under the voice.
# Output: mix.wav (48 kHz stereo, about -14 LUFS after loudnorm in the render step).
import json, re, numpy as np, soundfile as sf
SR = 48000
src = open('timeline.js').read()
LINES = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
WORDS = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1))
END = float(re.search(r'END = ([0-9.]+)', src).group(1))
LS = lambda l: LINES[l][0]; LE = lambda l: LINES[l][1]
def W(l, p):
    for w in WORDS:
        if w['l'] == l and re.sub(r'[^a-z0-9₹%]', '', w['w'].lower()).startswith(p): return w['s']
    return LS(l)
N = int(END * SR); rng = np.random.default_rng(7)
sfx = np.zeros(N); mus = np.zeros(N)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); sig = sig[:max(0, N - i)]; buf[i:i + len(sig)] += sig * g
def env(n, a=0.003, r=0.08): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, k):
    if np.ndim(k) == 0:
        from scipy.signal import lfilter; return lfilter([k], [1, k - 1], x)
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k[i] * (x[i] - acc); y[i] = acc
    return y
def tone(f, d, a=0.002, r=0.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def tick(): return tone(3200, 0.03, 0.0005, 0.006) * 0.7 + noise(0.03) * env(int(0.03 * SR), 0.0005, 0.003) * 0.3
def coin(): return tone(2093, .12, .001, .05) * .6 + tone(3136, .12, .001, .04) * .4
def pop(f=520): x = np.arange(int(0.18 * SR)) / SR; return np.sin(2 * np.pi * (f + 500 * np.exp(-x * 40)) * x) * env(len(x), 0.001, 0.05)
def whoosh(d):
    n = noise(d); x = np.linspace(0, 1, len(n)); return lp(n, 0.08 + 0.25 * x) * np.sin(np.pi * x) ** 2 * 2.2
def clank(f=310):   # metal into a steel skip
    d = .9; x = np.arange(int(d * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * (4 + 3 * k)) for k, a in [(1, .6), (2.76, .4), (5.4, .25), (8.9, .15)])
    return s + noise(d) * env(len(x), .0005, .012) * .8
def chime(f=880): return sum(a * tone(f * k, 1.2, 0.002, 0.5 / k) for k, a in [(1, .6), (2, .25), (3, .12)])

# 1. factory bed under the opening shots: laser hum + spark crackle, fades as the cards take over
d = 27.4; x = np.arange(int(d * SR)) / SR
hum = np.sin(2 * np.pi * 100 * x) * .15 + lp(noise(d), .12) * .5 + noise(d) * (rng.random(len(x)) > 0.997) * .5
put(sfx, 0, hum * np.minimum(1, x / .3) * np.clip((d - x) / 1.0, 0, 1), .22)
# 0. hook: whoosh as the camera snaps to the bin on "Yeh", pop on "Scrap bin"
put(sfx, W(0, 'yeh') - .35, whoosh(.45), .5); put(sfx, W(0, 'scrap'), pop(420), .55)
# 2. pop on the sheets chip, alarm-ish blip on 7%
put(sfx, LS(1) + .1, pop(500), .5); put(sfx, W(1, '7'), tone(880, .25, .002, .1) + tone(660, .25, .002, .1), .4)
# 3. rupee counter ticks, coin on landing
rT = W(1, '₹'); tt = rT
while tt < rT + 1.2: put(sfx, tt, tick(), .3); tt += 0.04 + 0.1 * ((tt - rT) / 1.2) ** 2
put(sfx, rT + 1.2, coin(), .6)
# 4. frames snap on "rectangle", gaps whoosh to the bin and clank
for i in range(6): put(sfx, W(2, 'rectangle') + i * .06, tick(), .35)
put(sfx, W(2, 'bin'), whoosh(.6), .5); put(sfx, W(2, 'bin') + .6, clank(280), .55)
# 5. slug pops on "hole", arcs into the bin
put(sfx, W(3, 'hole'), pop(420), .5); put(sfx, W(3, 'bin') - .55, whoosh(.7), .45); put(sfx, W(3, 'bin') + .2, clank(360), .6)
# 6. cart rattle to the kabaadi
a, b = LS(4), LE(4) + .4; tt = a + .2
while tt < b: put(sfx, tt, lp(noise(.05), .4) * env(int(.05 * SR), .001, .015), .25 * (1 - (tt - a) / (b - a)) + .1); tt += 0.09 + rng.random() * .05
put(sfx, W(4, 'poore'), pop(560), .45); put(sfx, W(4, 'bechte'), pop(300), .5)
# 7. logo: whoosh + chime
nT = W(5, 'nestiq'); put(sfx, nT - .45, whoosh(.5), .5); put(sfx, nT, chime(1046), .3)
# 8. cards: soft whooshes in, pop on "sirf ek sheet", pops on the two cards
put(sfx, LS(6) - .3, whoosh(.45), .4); put(sfx, LS(7) - .3, whoosh(.45), .4)
put(sfx, W(7, 'sirf'), pop(700), .5); put(sfx, W(7, 'sirf') + .05, chime(1318), .22)
put(sfx, LS(8), whoosh(.4), .35); put(sfx, W(8, 'nestiq'), pop(650), .45)
put(sfx, LS(9) - .2, whoosh(.45), .4); put(sfx, W(9, 'nest'), chime(1568), .28)

# music: same lo-fi bed style as the bandaa reel, all the way through
bpm = 88; beat = 60 / bpm
def chord(fs, d):
    x = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * 2 * f * x) for f in fs) / len(fs)
    return s * np.minimum(1, x / .05) * np.exp(-x * .9) * (1 + .15 * np.sin(2 * np.pi * 5 * x))
P = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
k = 0; tt = 0.0
while tt < END - .05:
    put(mus, tt, chord(P[k % 4], beat * 4)[: int((END - tt) * SR)], .5)
    for j in range(4):
        bt = tt + j * beat
        if bt >= END: break
        if j % 2 == 0: put(mus, bt, tone(55, .25, .002, .09) * 1.2)
        put(mus, bt + beat / 2, noise(.04) * env(int(.04 * SR), .0005, .008) * .25)
    tt += beat * 4; k += 1
fe = int(1.0 * SR); mus[-fe:] *= np.linspace(1, 0, fe)

voice, sr = sf.read('voice.wav')
if voice.ndim > 1: voice = voice.mean(1)
assert sr == SR
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
act = np.convolve(np.abs(voice) > 0.02, np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.45 * np.clip(act * 3, 0, 1)
m = mus / (np.abs(mus).max() + 1e-9) * 0.11 * duck
s = sfx / (np.abs(sfx).max() + 1e-9) * 0.40 * (1 - 0.3 * np.clip(act * 3, 0, 1))
mix = voice / (np.abs(voice).max() + 1e-9) * 0.8 + m + s
mix = np.tanh(mix * 1.2) / 1.2; mix *= 0.89 / np.abs(mix).max()
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
