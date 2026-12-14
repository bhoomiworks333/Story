# Voice + sound effects + soft music for reel 04, placed from timing.json / sfx.json.
import json, numpy as np, soundfile as sf
SR = 48000
tm = json.load(open('timing.json')); fx = json.load(open('sfx.json'))
N = int(SR * fx['dur']) + SR // 2
vo = np.zeros(N); sx = np.zeros(N); rng = np.random.default_rng(4)
def place(buf, t, sig, g=1.0):
    i = max(0, int(t * SR))
    if i >= N: return
    sig = sig[:N - i]; buf[i:i + len(sig)] += sig * g
def resample(x, sr):
    if sr == SR: return x
    return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
for i, l in enumerate(tm['lines']):
    a, sr = sf.read(f"{tm.get('vo_dir', 'vo')}/trim_{i:02d}.wav")
    if a.ndim > 1: a = a.mean(1)
    place(vo, l['start'], resample(a, sr))
tt = lambda d: np.arange(int(SR * d)) / SR
def noise(d, lp):
    x = rng.normal(0, 1, int(SR * d)); y = np.zeros_like(x); a = 0
    for j in range(len(x)): a += lp * (x[j] - a); y[j] = a
    return y / (np.abs(y).max() + 1e-9)
def mixs(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def thump(f0=90, d=.28, k=14):
    t = tt(d); f = f0 * np.exp(-t * 6) + 40; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * k)
S = {
 'stamp':  lambda: mixs(thump(110, .25, 18) * .9, noise(.08, .5) * np.exp(-tt(.08) * 50) * .5),
 'thud':   lambda: thump(70, .5, 7),
 'tap':    lambda: mixs(np.sin(2 * np.pi * 1400 * tt(.05)) * np.exp(-tt(.05) * 90) * .35, noise(.03, .7) * np.exp(-tt(.03) * 150) * .25),
 'tick':   lambda: np.sin(2 * np.pi * 2200 * tt(.04)) * np.exp(-tt(.04) * 120) * .3,
 'pop':    lambda: np.sin(2 * np.pi * np.cumsum(300 + 900 * tt(.12) / .12) / SR) * np.exp(-tt(.12) * 25) * .4,
 'whoosh': lambda: noise(.4, .12) * np.sin(np.pi * tt(.4) / .4) ** 2 * .35,
 'swoosh': lambda: noise(.3, .2) * np.sin(np.pi * tt(.3) / .3) ** 2 * .3,
 'slide':  lambda: noise(.35, .06) * np.sin(np.pi * tt(.35) / .35) * .35,
 'clang':  lambda: sum(np.sin(2 * np.pi * f * tt(.6)) * np.exp(-tt(.6) * d) for f, d in [(310, 9), (740, 12), (1130, 16)]) * .25 + mixs(thump(80, .3, 12) * .6, np.zeros(int(SR*.6))),
 'laser':  lambda: (np.sin(2 * np.pi * 2600 * tt(1.6)) * .15 + noise(1.6, .9) * .08) * np.minimum(1, tt(1.6) / .05) * np.exp(-tt(1.6) * 1.5),
 'type':   lambda: np.concatenate([np.concatenate([np.sin(2 * np.pi * 1800 * tt(.03)) * np.exp(-tt(.03) * 160) * .25, np.zeros(int(SR * .04))]) for _ in range(9)]),
}

# ---------- soft background music (original, synthesised here, no licence needed) ----------
# 96 BPM, Fmaj7 - G - Em7 - Am, warm pad + soft pluck arpeggio + quiet off-beat hats + sub bass.
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
CHORDS = [[53, 57, 60, 64], [55, 59, 62, 67], [52, 55, 59, 62], [57, 60, 64, 69]]   # Fmaj7 G Em7 Am
music = np.zeros(N)
def pad(ms, d):
    t = tt(d); s = sum(np.sin(2 * np.pi * mid(m) * t) + .4 * np.sin(2 * np.pi * mid(m) * 1.004 * t) + .15 * np.sin(4 * np.pi * mid(m) * t) for m in ms)
    return s / len(ms) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .6)
def pluck(m, d=.9):
    t = tt(d); f = mid(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 3 * k)) for k, a in [(1, 1), (2, .35), (3, .15)]) * np.minimum(1, t / .004)
def sub(m, d):
    t = tt(d); return np.sin(2 * np.pi * mid(m - 24) * t) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .1)
def hat():
    x = rng.normal(0, 1, int(SR * .05)); x = np.diff(np.concatenate([[0], x])); return x * np.exp(-tt(.05) * 90)
nbars = int(np.ceil(fx['dur'] / BAR)) + 1
for b in range(nbars):
    t0 = b * BAR; ch = CHORDS[b % 4]
    place(music, t0, pad(ch, BAR + .3), .22)
    place(music, t0, sub(ch[0], BAR - .05), .30)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12]
    for k, m in enumerate(arp):
        place(music, t0 + k * BEAT / 2, pluck(m), .16 if k % 2 == 0 else .10)
    if b > 0:                                   # hats come in after the first bar
        for k in range(4): place(music, t0 + k * BEAT + BEAT / 2, hat(), .05)
T_END = fx['dur']
fade = np.ones(N); tA = np.arange(N) / SR
fade *= np.minimum(1, tA / .4)                                 # soft start
fade *= np.clip((T_END + .2 - tA) / 1.2, 0, 1)                 # fade out on the end card
music *= fade

for e in fx['sfx']: place(sx, e['t'], S[e['type']]())
# duck effects a little under the voice
env = np.convolve(np.abs(vo), np.ones(2400) / 2400, mode='same'); duck = 1 - .4 * np.clip(env / (env.max() * .3 + 1e-9), 0, 1)
# music about 16 dB under the voice, ducked a further ~5 dB while someone is speaking
mduck = 1 - .45 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
mix = vo * 1.0 + sx * .45 * duck + music * .075 * mduck
mix = mix / (np.abs(mix).max() + 1e-9) * .89
sf.write('mix.wav', np.stack([mix, mix], 1), SR)
print('mix', round(len(mix) / SR, 2), 's')
if __name__ == '__main__':
    tl = json.load(open('timing.json'))['lines']; spk = np.zeros(N, bool)
    for l in tl: spk[int(l['start'] * SR):int(l['end'] * SR)] = True
    db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12)
    print(f"voice {db(vo[spk]):.1f} dB | music under voice {db((music * .075 * mduck)[spk]):.1f} dB | music in gaps {db((music * .075 * mduck)[~spk][:int(N*.85)]):.1f} dB | effects peak {20*np.log10(np.abs(sx*.45).max()):.1f} dBFS")
