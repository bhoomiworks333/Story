# Sound design + music bed, synthesised and locked to timeline.js, mixed under the voice.
# Output: mix.wav (48 kHz stereo). One static gain on the voice; music sits about 14 dB under it.
import json, re, numpy as np, soundfile as sf
SR = 48000
src = open('timeline.js').read()
LINES = json.loads(re.search(r'LINES = (\{.*?\});', src).group(1)); END = float(re.search(r'END = ([0-9.]+)', src).group(1))
Ls = lambda c: LINES[c][0]; Le = lambda c: LINES[c][1]
N = int(END * SR); t_all = np.arange(N) / SR
rng = np.random.default_rng(4)
sfx = np.zeros(N); mus = np.zeros(N)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); sig = sig[:max(0, N - i)]; buf[i:i + len(sig)] += sig * g
def env(n, a=0.003, r=0.08):
    x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def lp(x, k):            # one-pole low-pass, k in 0..1 (smaller = darker)
    k = np.broadcast_to(np.asarray(k, float), x.shape); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += k[i] * (x[i] - acc); y[i] = acc
    return y
def tone(f, d, a=0.002, r=0.1):
    x = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * x) * env(len(x), a, r)
def click(): return (noise(0.02) * env(int(0.02 * SR), 0.0005, 0.004)) * 0.9 + tone(2400, 0.02, 0.0005, 0.005) * 0.4
def tick(): return tone(3200, 0.03, 0.0005, 0.006) * 0.7 + noise(0.03) * env(int(0.03 * SR), 0.0005, 0.003) * 0.3
def pop(f=520): x = np.arange(int(0.18 * SR)) / SR; return np.sin(2 * np.pi * (f + 500 * np.exp(-x * 40)) * x) * env(len(x), 0.001, 0.05)
def whoosh(d, up=True):
    n = noise(d); x = np.linspace(0, 1, len(n)); e = np.sin(np.pi * x) ** 2
    return lp(n, 0.08 + 0.25 * (x if up else 1 - x)) * e * 2.2
def chime(f=880): return sum(a * tone(f * k, 1.2, 0.002, 0.5 / k) for k, a in [(1, .6), (2, .25), (3, .12)])

# 1. laser hum + sizzle under the hook
d = 2.0; x = np.arange(int(d * SR)) / SR
hum = (np.sin(2 * np.pi * 120 * x) * .25 + lp(noise(d), .3) * .5) * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .2)
crack = noise(d) * (rng.random(len(x)) > 0.996) * 1.0
put(sfx, 0.0, hum * .35 + crack * .25)
# 2. counter ticks (decelerating), pop on "?"
c0, c1 = Ls('01') + 0.75, Ls('01') + 2.4; tt = c0
while tt < c1:
    put(sfx, tt, tick(), .35); p = (tt - c0) / (c1 - c0); tt += 0.035 + 0.12 * p ** 2
put(sfx, Ls('01') + 3.0, pop(380), .6)
# 3. mouse clicks: grab + drop for each drag, key press on rotate
for a in [0.15, 1.15, 2.15]:
    put(sfx, 6.4 + a + 0.3, click(), .7); put(sfx, 6.4 + a + 0.8, click(), .55)
put(sfx, 6.4 + 2.15 + 0.85, click(), .8)
# 4. clock ticking, accelerating
tt = 9.85
while tt < 12.5:
    put(sfx, tt, tick(), .5); p = (tt - 9.85) / 2.7; tt += 0.28 * (1 - p) + 0.035
# 5. idle machine: dull hum that dies away, then true silence from "बस खड़ी" end to the wipe
d = Le('04c') - 12.55; x = np.arange(int(d * SR)) / SR
put(sfx, 12.55, (np.sin(2 * np.pi * 50 * x) * .2 + lp(noise(d), .05) * .4) * np.minimum(1, x / .1) * np.maximum(0, 1 - x / d) ** 0.5, .5)
# 6. wipe whoosh + logo chime
put(sfx, 16.9, whoosh(0.5), .55); put(sfx, 17.25, chime(1046), .25)
# 7. list flying past, then the Run click
tt = 18.55
while tt < 21.5: put(sfx, tt, tick(), .12); tt += 0.05
put(sfx, Ls('06') + 3.55, click(), .9); put(sfx, Ls('06') + 3.56, pop(700), .35)
# 8. fast-forward riser, freeze thunk on 1:08
fz = Ls('07') + 2.62; d = fz - (Ls('07') + 0.1); x = np.arange(int(d * SR)) / SR
riser = np.sin(2 * np.pi * np.cumsum(300 + 900 * (x / d) ** 2) / SR) * .18 + lp(noise(d), .2) * (x / d) * .5
put(sfx, Ls('07') + 0.1, riser * np.minimum(1, x / .1), .5)
put(sfx, fz, tone(90, 0.35, 0.002, 0.12), .8); put(sfx, fz, noise(0.05) * env(int(0.05 * SR), 0.0005, 0.01), .5)
# 9. file whoosh, then LOUD cutting (the contrast with the silence earlier)
put(sfx, 26.65, whoosh(0.7), .6)
d = END - 27.5; x = np.arange(int(d * SR)) / SR
cutsnd = lp(noise(d), .55) * .7 + np.sin(2 * np.pi * 180 * x + 3 * np.sin(2 * np.pi * 7 * x)) * .15
cutsnd += noise(d) * (rng.random(len(x)) > 0.985) * .8          # spatter crackle
lvl = np.where(x < 1.35, 1.0, np.maximum(0.18, 1 - (x - 1.35) / 0.6) )   # loud for the cut, then a floor bed
lvl = np.where(x > (32.9 - 27.5), lvl * np.maximum(0, 1 - (x - (32.9 - 27.5)) / 0.4), lvl)
cut = np.zeros(N); put(cut, 27.5, (lp(noise(d), .55) * .7 + np.sin(2 * np.pi * 180 * x + 3 * np.sin(2 * np.pi * 7 * x)) * .15) * lvl * np.minimum(1, x / .02))
put(sfx, 27.5, noise(d) * (rng.random(len(x)) > 0.985) * lvl, .3)
# 10. footsteps while he walks
tt = Ls('09') + 1.0
while tt < Ls('09') + 2.6: put(sfx, tt, lp(noise(0.06), .15) * env(int(0.06 * SR), 0.001, 0.02) * 3, .5); tt += 0.22
# 11. pops on the offer and CTA
put(sfx, Ls('10'), pop(600), .45); put(sfx, Ls('10') + 1.94, chime(1318), .3)

# music bed: soft lo-fi chords + light beat. Out during the idle machine, back after the wipe.
bpm = 84; beat = 60 / bpm
def chord(fs, d):
    x = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * 2 * f * x) for f in fs) / len(fs)
    return s * np.minimum(1, x / .05) * np.exp(-x * .9) * (1 + .15 * np.sin(2 * np.pi * 5 * x))
prog1 = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 196, 246.9]]   # Am F G Em
prog2 = [[261.6, 329.6, 392], [196, 246.9, 293.7], [220, 261.6, 329.6], [174.6, 220, 261.6]]  # C G Am F
def bed(a, b, P):
    k = 0; tt = a
    while tt < b - 0.05:
        put(mus, tt, chord(P[k % 4], beat * 4)[: int((b - tt) * SR)], .5)
        for j in range(4):
            bt = tt + j * beat
            if bt >= b: break
            if j % 2 == 0: put(mus, bt, tone(55, .25, .002, .09) * 1.2)
            put(mus, bt + beat / 2, noise(.04) * env(int(.04 * SR), .0005, .008) * .25)
        tt += beat * 4; k += 1
bed(0.0, 12.55, prog1); bed(16.9, END, prog2)
fade = np.ones(N); fe = int(1.0 * SR); fade[-fe:] = np.linspace(1, 0, fe); mus *= fade

voice, sr = sf.read('voice.wav'); assert sr == SR
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
# duck music and sfx a little under speech
act = np.convolve(np.abs(voice) > 0.02, np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
duck = 1 - 0.45 * np.clip(act * 3, 0, 1)
v = voice * 1.0; m = mus / (np.abs(mus).max() + 1e-9) * 0.11 * duck; s = sfx / (np.abs(sfx).max() + 1e-9) * 0.42 * (1 - 0.3 * np.clip(act * 3, 0, 1))
w = cut[int(27.5 * SR):int(28.8 * SR)]; cut *= 0.30 / np.sqrt((w ** 2).mean())   # dense and loud: the cut hits hard
mix = v + m + s + cut * (1 - 0.35 * np.clip(act * 3, 0, 1))
mix = np.tanh(mix * 1.2) / 1.2
mix *= 0.89 / np.abs(mix).max()
sf.write('mix-pre.wav', np.stack([mix, mix], 1), SR)
