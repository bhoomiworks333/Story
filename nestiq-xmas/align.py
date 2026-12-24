# Word times for timeline.js from Whisper, run on each spoken line (vo11/w16_XX.json) of the ElevenLabs file.
import json
LINES = ["Is Christmas, har factory mein ek tree hai.", "Scrap ka.", "Saal bhar ke bache hue tukde.", "Holes ke andar ka metal.",
 "Parts ke beech ki jagah.", "Sab, ek dher mein.", "Do sau sheets mahine wali shop mein, sirf 7% better yield, matlab, saal ke, ₹10,50,000.",
 "Yeh gift, Santa nahi laayega.", "NestIQ laayega.", "Har part, uske asli shape pe.", "Aur chhote parts, bade parts ke holes ke andar.",
 "Agle saal, chhota tree. Bada profit.", "Pehla job free. Comment karo, NEST."]
N = {4: {'jagah.': 2}, 6: {'7%': 2, '₹10,50,000.': 5}, 8: {'NestIQ': 2}}
SPLIT = {1: [0], 2: [1], 6: [0]}                       # one Whisper word that holds two script words
ST = json.load(open('vo11/starts.json')); W = []; L = []
for li, line in enumerate(LINES):
    d = json.load(open(f'vo11/w16_{li:02d}.json')); ww = [(w['start'], w['end']) for s in d['segments'] for w in s['words']]
    for k in sorted(SPLIT.get(li, []), reverse=True): a, b = ww[k]; m = (a + b) / 2; ww[k:k + 1] = [(a, m), (m, b)]
    rw = line.split(); ns = [N.get(li, {}).get(w, 1) for w in rw]; assert len(ww) == sum(ns), (li, len(ww), sum(ns))
    k = 0
    for w, n in zip(rw, ns):
        s = ww[k][0] + ST[li]; e = max(ww[k + n - 1][1] + ST[li], s + .12); k += n
        W.append({'w': w, 's': round(s, 3), 'e': round(e, 3), 'l': li})
    L.append([W[-len(rw)]['s'], W[-1]['e']])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(L) + ';\nconst WORDS = ' + json.dumps(W, ensure_ascii=False) + ';\nconst END = 37.4;\n')
print(L); print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in W))
