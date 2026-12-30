# Word times from the real voice: phrase edges from silencedetect, words spread by length inside each phrase.
import json
P = [(0, [(0.00, 3.26, "Teen galtiyan, jo poori plate barbaad kar deti hain.")]),
 (1, [(3.94, 4.30, "Ek."), (4.78, 6.23, "Drawing pe likha inch,"), (6.50, 7.79, "par bani millimetre mein."), (8.26, 8.60, "Part,"), (8.93, 9.96, "pachchees guna bada.")]),
 (2, [(10.57, 10.96, "Do."), (11.35, 13.41, "Bend line, machine ne kaat di."), (13.84, 15.26, "Ek part, do tukde.")]),
 (3, [(15.88, 16.28, "Teen."), (16.63, 19.41, "DXF mein, line thodi si khuli."), (19.84, 20.16, "Part,"), (20.44, 21.62, "plate se nikla hi nahi.")]),
 (4, [(22.09, 24.44, "NestIQ, teeno pakad leta hai."), (24.75, 25.46, "Cut se pehle.")]),
 (5, [(25.92, 28.58, "Inch aur millimetre ki galti, khud theek."), (28.94, 30.83, "Bend line, kabhi nahi katti."), (31.23, 33.09, "Chhota gap, khud jud jaata hai.")]),
 (6, [(33.50, 36.10, "Aur report mein likha milta hai, kya theek kiya.")]),
 (7, [(36.53, 37.61, "Pehla job free."), (38.04, 38.63, "Comment karo,"), (38.96, 39.60, "NEST.")])]
W = []; L = []
for l, ph in P:
    for a, b, txt in ph:
        ws = txt.split(); tot = sum(len(w) + 2 for w in ws); t = a
        for w in ws: d = (b - a) * (len(w) + 2) / tot; W.append({'w': w, 's': round(t, 3), 'e': round(t + d, 3), 'l': l}); t += d
    L.append([ph[0][0], ph[-1][1], ' '.join(x[2] for x in ph)])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(L) + ';\nconst WORDS = ' + json.dumps(W) + ';\nconst END = 41.2;\n')
