# Word times for timeline.js from Whisper, run on each spoken line (vo11/w16_XX.json) of the ElevenLabs file.
import json
LINES = ["Har job ke baad, sheet ka ek tukda bach jaata hai.",
 "Aap usse side mein rakh dete ho. Socha, kabhi kaam aayega.",
 "Par agla job aaya, toh kisi ko yaad hi nahi, kaunsa tukda, kitna bada hai.",
 "Toh phir, nayi sheet.",
 "NestIQ mein, har project ka bacha hua tukda, uske size ke saath save hota hai.",
 "Aur agle project mein, aap wahi tukde use kar sakte ho.",
 "Pehle bache hue tukde. Nayi sheet, baad mein.",
 "Pehla job free. Comment karo, NEST."]
KEY = {'tukda', 'tukde', 'kabhi', 'kaam', 'yaad', 'nahi,', 'nayi', 'NestIQ', 'save', 'size', 'wahi', 'Pehle', 'baad', 'free.', 'NEST.'}
N = {4: {'NestIQ': 2}}; SPLIT = {4: [6]}            # Whisper hears "Nest IQ" as two words and "bacha hua" as one
ST = json.load(open('vo11/starts.json')); W = []; L = []
for li, line in enumerate(LINES):
    d = json.load(open(f'vo11/w16_{li:02d}.json')); ww = [(w['start'], w['end']) for s in d['segments'] for w in s['words']]
    for k in sorted(SPLIT.get(li, []), reverse=True): a, b = ww[k]; m = (a + b) / 2; ww[k:k + 1] = [(a, m), (m, b)]
    rw = line.split(); ns = [N.get(li, {}).get(w, 1) for w in rw]; assert len(ww) == sum(ns), (li, len(ww), sum(ns))
    k = 0
    for w, n in zip(rw, ns):
        s = ww[k][0] + ST[li]; e = max(ww[k + n - 1][1] + ST[li], s + .12); k += n
        W.append({'w': w, 's': round(s, 3), 'e': round(e, 3), 'k': 1 if w.strip('.,?') in {x.strip('.,') for x in KEY} or w in KEY else 0, 'l': li})
    L.append([W[-len(rw)]['s'], W[-1]['e']])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(L) + ';\nconst WORDS = ' + json.dumps(W, ensure_ascii=False) + ';\nconst END = 33.2;\n')
print(L); print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in W))
