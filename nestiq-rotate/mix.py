# Music-only score for the rotation reel, locked to the animation (100 bpm: beat .6 s, 8th .3 s, 16th .15 s).
# Phase A: muted plucks on each straight drop, a playful "bonk" on "2 sheets". Build while the parts lift.
# Phase B: the beat drops; every landing plays the next note of a marimba melody; a bright chord on "1 sheet".
import numpy as np, soundfile as sf
from scipy.signal import lfilter, fftconvolve
SR = 48000
A0, AD, AH, UP, B0, BD, BF, ENDT, END = .3, .15, 3.6, 4.5, 5.4, .3, .6, 13.8, 17.4
DONE = B0 + 19 * BD + BF; BEAT = .6; N = int(END * SR); rng = np.random.default_rng(21)
L = np.zeros(N); R = np.zeros(N)
def put(t, sig, g=1., pan=0.):
    i = int(round(t * SR)); j = min(N, i + len(sig))
    if 0 <= i < N: L[i:j] += sig[:j - i] * g * (1 - pan) ** .5; R[i:j] += sig[:j - i] * g * (1 + pan) ** .5
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a=.003, d=.3, s=0., r=None):
    x = np.arange(n) / SR; e = np.minimum(1, x / a) * (s + (1 - s) * np.exp(-x / d)); return e
def lp(x, k): return lfilter([k], [1, k - 1], x)
def hp(x, k=.1): return x - lp(x, k)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def marimba(m, d=.9, bright=1.):
    f = hz(m); x = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * f * x) * np.exp(-x / .35) + .35 * bright * np.sin(2 * np.pi * 4 * f * x) * np.exp(-x / .05) + .15 * np.sin(2 * np.pi * 10 * f * x) * np.exp(-x / .012)
    return s * np.minimum(1, x / .002)
def muted(m, d=.25): f = hz(m); x = np.arange(int(d * SR)) / SR; return lp(np.sign(np.sin(2 * np.pi * f * x)) * .4 + np.sin(2 * np.pi * f * x), .25) * np.exp(-x / .06) * np.minimum(1, x / .002)
def epiano(ms, d, g=1.):
    x = np.arange(int(d * SR)) / SR; s = np.zeros(len(x))
    for m in ms: f = hz(m); s += (np.sin(2 * np.pi * f * x + .8 * np.sin(2 * np.pi * f * x) * np.exp(-x / .4)) ) * np.exp(-x / 1.4)
    return s / len(ms) * (1 + .15 * np.sin(2 * np.pi * 5 * x)) * np.minimum(1, x / .01) * np.minimum(1, (d - x) / .15) * g
def pad(ms, d):
    x = np.arange(int(d * SR)) / SR; s = sum(np.sin(2 * np.pi * hz(m) * x) + .3 * np.sin(2 * np.pi * hz(m) * 1.003 * x) for m in ms) / len(ms)
    return lp(s, .3) * np.minimum(1, x / .6) * np.minimum(1, (d - x) / .6)
def kick(): x = np.arange(int(.35 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-x / .03)) / SR) * np.exp(-x / .14)
def clap(): n = hp(noise(.18), .3); e = env(len(n), .001, .05); return n * e * .7
def hat(o=False): n = hp(noise(.12 if o else .04), .05); return n * env(len(n), .0005, .04 if o else .01) * .35
def bass(m, d=.28): f = hz(m); x = np.arange(int(d * SR)) / SR; return lp(np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x), .5) * np.minimum(1, x / .005) * np.exp(-x / .25)
def chime(m, d=1.5): f = hz(m); x = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x / (.6 / k)) for k, a in [(1, .6), (2.01, .3), (3.02, .12)]) * np.minimum(1, x / .002)
# chords (MIDI): Am, F for the straight part; C G Am F C for the rotated part
CH = {'Am': [57, 60, 64], 'F': [53, 57, 60], 'C': [48, 55, 60, 64], 'G': [55, 59, 62], 'Cmaj9': [48, 55, 59, 62, 64]}
ROOT = {'Am': 45, 'F': 41, 'C': 36, 'G': 43}
def chord_at(t):
    if t < UP: return 'Am' if t < 2.4 else 'F'
    k = int((t - B0) // (4 * BEAT)); return ['C', 'G', 'Am', 'F', 'C', 'G'][max(0, min(5, k))]
# --- intro pad + straight part ---
put(0, pad(CH['Am'] + [69], 2.6), .35, -.2); put(2.4, pad(CH['F'] + [65], 2.4), .35, .2)
for i in range(20):                                   # muted plucks, one per straight drop: a plain arpeggio, a little dull
    t = A0 + i * AD; c = CH[chord_at(t)]; put(t, muted(c[i % 3] + 12 + (12 if i % 6 == 5 else 0)), .5, (i % 2 - .5) * .4)
for b in range(int(UP / BEAT)):                       # soft groove
    t = b * BEAT; put(t, kick(), .55 if b % 2 == 0 else .3)
    for h in range(4): put(t + h * BEAT / 4, hat(), .5 if h % 2 else .25, .3)
put(AH, marimba(64, .5, .5), .5); put(AH + .15, marimba(60, .7, .5), .6)   # "bonk": the 2 sheets
put(AH, lp(np.sin(2 * np.pi * np.cumsum(np.linspace(260, 130, int(.4 * SR))) / SR) * np.exp(-np.arange(int(.4 * SR)) / SR / .15), .4), .5)
# --- the lift: riser + snare roll, everything else drops out ---
d = B0 - UP; x = np.arange(int(d * SR)) / SR
put(UP, hp(noise(d), .15) * (x / d) ** 2 * .5, 1.)
put(UP, np.sin(2 * np.pi * np.cumsum(200 + 900 * (x / d) ** 2) / SR) * (x / d) * .15, 1.)
for k in range(10): put(UP + d * (1 - (1 - k / 10) ** 1.6), clap(), .25 + .05 * k)
# --- the rotated part: full beat from B0 ---
for b in range(int((END - B0) / BEAT)):
    t = B0 + b * BEAT; c = chord_at(t + .01); fade = 1 - max(0, t - (END - 2.5)) / 2.5
    put(t, kick(), .9 * fade)
    if b % 2 == 1: put(t, clap(), .5 * fade, -.1)
    for h in range(2): put(t + h * BEAT / 2 + (.02 if h else 0), hat(h == 1 and b % 4 == 3), .55 * fade, .35)
    for h, off in enumerate([0, .3]): put(t + off, bass(ROOT[c] + (12 if h else 0)), .7 * fade)
    if b % 4 == 0: put(t, epiano(CH[c], 4 * BEAT), .45 * fade, -.15)
# the melody: one marimba note per landing (8ths), pentatonic over the chords, higher on each completed pair
MEL = [76, 79, 81, 84, 79, 81, 83, 86, 81, 84, 88, 86, 77, 81, 84, 88, 84, 86, 88, 91]
for j in range(20):
    t = B0 + j * BD + BF; put(t, marimba(MEL[j], 1.0), .55 if j % 2 else .45, ((j % 4) - 1.5) * .25)
    put(t, hp(noise(.02), .2) * env(int(.02 * SR), .0003, .004), .25)              # the click of a part seating
    if j % 2 == 1: put(t + .02, chime(MEL[j] + 12, 1.0), .12, .3)
# "1 sheet": a bright chord and a sparkle run
put(DONE + .3, epiano(CH['Cmaj9'] + [76], 2.4), .7); put(DONE + .3, pad([60, 64, 67, 71, 74], 2.6), .35)
for k, m in enumerate([84, 88, 91, 95, 96, 100]): put(DONE + .3 + k * .05, chime(m, 1.2), .16, (k % 2 - .5) * .6)
# end card: final stab and tail
put(ENDT, chime(84, 1.6), .25); put(END - 1.8, epiano(CH['C'] + [72], 1.8), .5)
# light room reverb
ir = np.exp(-np.arange(int(1.2 * SR)) / SR / .35) * rng.uniform(-1, 1, int(1.2 * SR)); ir /= np.abs(ir).sum() / 6
Lw = L + .22 * fftconvolve(L, ir)[:N]; Rw = R + .22 * fftconvolve(R, ir[::-1] * .98)[:N]
fade = np.ones(N); fade[-int(.6 * SR):] = np.linspace(1, 0, int(.6 * SR))
st = np.stack([Lw, Rw], 1) * fade[:, None]; st = np.tanh(st / np.abs(st).max() * 1.6) / np.tanh(1.6) * .89
sf.write('mix-pre.wav', st, SR)
