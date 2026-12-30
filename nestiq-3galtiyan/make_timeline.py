# Writes timeline.js. Without vo11/ it estimates word times (placeholder); with the real voice, align.py replaces it.
import json
LINES = ["Teen galtiyan, jo poori plate barbaad kar deti hain.",
 "Ek. Drawing pe likha inch, par bani millimetre mein. Part, pachchees guna bada.",
 "Do. Bend line, machine ne kaat di. Ek part, do tukde.",
 "Teen. DXF mein, line thodi si khuli. Part, plate se nikla hi nahi.",
 "NestIQ, teeno pakad leta hai. Cut se pehle.",
 "Inch aur millimetre ki galti, khud theek. Bend line, kabhi nahi katti. Chhota gap, khud jud jaata hai.",
 "Aur report mein likha milta hai, kya theek kiya.",
 "Pehla job free. Comment karo, NEST."]
PAUSE = [.5, .6, .6, .6, .5, .4, .5, 0]
t = .2; W = []; LT = []
for l, (line, p) in enumerate(zip(LINES, PAUSE)):
    a = t
    for w in line.split():
        d = .2 + .055 * len(w.strip('.,'))
        W.append({'w': w, 's': round(t, 3), 'e': round(t + d, 3), 'l': l}); t += d + (.18 if w.endswith(('.', ',')) else .04)
    LT.append([round(a, 3), round(t, 3)]); t += p
open('timeline.js', 'w').write('const LINES = ' + json.dumps([[*x, s] for x, s in zip(LT, LINES)]) + ';\nconst WORDS = ' + json.dumps(W) + f';\nconst END = {round(t + 1.6, 2)};\n')
print(round(t + 1.6, 2))
