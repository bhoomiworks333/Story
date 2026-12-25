# Word times for timeline.js from Whisper, run on each spoken line (vo11/w16_XX.json) of the ElevenLabs file.
import json
LINES = ["Har saal ka New Year resolution.", "Gym jaana.", "Aur har saal ki tarah, January ke baad, band.", "Par factory ke resolutions, alag hote hain.",
 "Ek.", "Operator ghanton tak, parts arrange nahi karega.", "Do.", "Holes ke andar ka metal, bin mein nahi jaayega.", "Teen.",
 "Customer ko quote, kal nahi, aaj jaayega.", "Aur yeh resolutions, January ke baad bhi chalenge.", "Kyunki NestIQ mein, pehla layout, kuch seconds mein.",
 "Har part, asli shape pe.", "Aur saath mein, sheets aur material ka poora report.", "Is saal, ek resolution aisa, jo tootega nahi.",
 "Pehla job free.", "Comment karo, NEST."]
N = {2: {'tarah,': 2}, 5: {'nahi': 2}, 11: {'NestIQ': 2}, 13: {'sheets': 2}}
SPLIT = {0: {3: 3}, 1: {0: 2}, 3: {0: 2}, 13: {6: 2}}      # Whisper word index -> how many script words it holds
ST = json.load(open('vo11/starts.json')); W = []; L = []
for li, line in enumerate(LINES):
    d = json.load(open(f'vo11/w16_{li:02d}.json')); ww = [(w['start'], w['end']) for s in d['segments'] for w in s['words']]
    for k, n in sorted(SPLIT.get(li, {}).items(), reverse=True):
        a, b = ww[k]; ww[k:k + 1] = [(a + (b - a) * j / n, a + (b - a) * (j + 1) / n) for j in range(n)]
    rw = line.split(); ns = [N.get(li, {}).get(w, 1) for w in rw]; assert len(ww) == sum(ns), (li, len(ww), sum(ns))
    k = 0
    for w, n in zip(rw, ns):
        s = ww[k][0] + ST[li]; e = max(ww[k + n - 1][1] + ST[li], s + .12); k += n
        W.append({'w': w, 's': round(s, 3), 'e': round(e, 3), 'l': li})
    L.append([W[-len(rw)]['s'], W[-1]['e']])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(L) + ';\nconst WORDS = ' + json.dumps(W, ensure_ascii=False) + ';\nconst END = 43.4;\n')
print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in W))
