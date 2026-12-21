# 12 s seamless loop: lo-fi bed (4 bars at 80 bpm, tails wrapped round to the start) + soft sfx on the nest and the stamp.
import numpy as np, soundfile as sf
SR = 48000; DUR = 12.0; N = int(DUR * SR); rng = np.random.default_rng(3)
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t, sig, g=1.0):              # circular: anything past the end wraps to the start, so the loop has no seam
    i = int(t * SR) % N
    idx = (i + np.arange(len(sig))) % N; np.add.at(buf, idx, sig * g)
def env(n, a=.003, r=.08): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def tone(f, d, a=.002, r=.1): x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def lp(x, k):
    from scipy.signal import lfilter; return lfilter([k], [1, k - 1], x)
beat = DUR / 16
def chord(fs, d):
    x = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * 2 * f * x) for f in fs) / len(fs)
    return s * np.minimum(1, x / .05) * np.exp(-x * .7) * (1 + .12 * np.sin(2 * np.pi * 4 * x))
P = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
for bar in range(4):
    t0 = bar * 4 * beat; put(mus, t0, chord(P[bar], 4 * beat + 1.5), .5)
    for j in range(4):
        bt = t0 + j * beat
        if j % 2 == 0: put(mus, bt, tone(55, .3, .002, .1) * 1.3)
        put(mus, bt + beat / 2, noise(.04) * env(int(.04 * SR), .0005, .008) * .3)
        if j in (1, 3): put(mus, bt, lp(noise(.12), .5) * env(int(.12 * SR), .001, .04) * .6)
# nest: rising shimmer while the parts move (2.0-6.7), soft click per part landing
d = 4.7; x = np.arange(int(d * SR)) / SR
put(sfx, 2.0, np.sin(2 * np.pi * np.cumsum(400 + 500 * (x / d) ** 1.5) / SR) * .12 * np.sin(np.pi * x / d) + lp(noise(d), .1) * .25 * (x / d), .8)
for k in range(32): put(sfx, 2.1 + 4.4 * (k / 32) ** .8 + rng.random() * .05, tone(2600 + rng.random() * 600, .03, .0005, .006), .25)
# zoom into the holes: soft whoosh in and out
def whoosh(d):
    n = noise(d); xx = np.linspace(0, 1, len(n)); return lp(n, .15) * np.sin(np.pi * xx) ** 2
put(sfx, 6.85, whoosh(.6), .5); put(sfx, 8.7, whoosh(.5), .35)
# stamp thunk + chime on "NOT NEEDED"
put(sfx, 9.2, tone(85, .35, .002, .12), .9); put(sfx, 9.2, noise(.05) * env(int(.05 * SR), .0005, .01), .55)
put(sfx, 9.25, sum(a * tone(1046 * k, 1.2, .002, .5 / k) for k, a in [(1, .6), (2, .25), (3, .12)]), .35)
mix = mus / np.abs(mus).max() * .55 + sfx / np.abs(sfx).max() * .45
mix = np.tanh(mix * 1.3) / 1.3; mix *= .89 / np.abs(mix).max()
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
