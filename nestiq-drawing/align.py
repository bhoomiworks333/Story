# Word times from Whisper's word stamps on the real voice (hand-matched to the script), lines from the silences.
import json
L = [
 [("Drawing", 0.00), ("aayi.", .56), ("Sau", 1.18), ("parts,", 1.80), ("har", 2.64), ("ek", 2.90), ("ki", 3.06), ("alag", 3.26), ("quantity.", 3.60), (None, 4.16)],
 [("Operator,", 4.60), ("ek", 5.16), ("ek", 5.78), ("karke", 5.94), ("type", 6.24), ("karta", 6.58), ("hai.", 6.90), ("QTY", 7.48), ("aath.", 8.38), ("Assi", 9.40), ("NOS.", 9.86), ("Chhe", 11.42), ("MM.", 11.72), (None, 12.60)],
 [("Ek", 13.06), ("number", 13.28), ("galat,", 13.56), ("aur", 14.24), ("order", 14.40), ("chhota", 14.75), ("pad", 15.12), ("gaya.", 15.24), ("Machine,", 16.02), ("phir", 16.72), ("se", 16.92), ("chalao.", 17.02), (None, 17.31)],
 [("NestIQ,", 17.91), ("drawing", 19.34), ("khud", 19.68), ("padhta", 19.98), ("hai.", 20.38), ("Part", 21.09), ("number,", 21.32), ("quantity,", 21.94), ("thickness.", 22.78), (None, 23.33)],
 [("THK,", 23.73), ("QTY,", 24.58), ("NOS,", 25.64), ("sab", 26.58), ("samajhta", 26.78), ("hai.", 27.26), ("Aur", 27.82), ("har", 27.98), ("label,", 28.24), ("sahi", 28.58), ("part", 29.14), ("pe.", 29.46), (None, 29.66)],
 [("Aapka", 30.08), ("operator,", 30.40), ("type", 30.96), ("nahi,", 31.52), ("cutting", 32.16), ("karega.", 32.50), (None, 32.93)],
 [("Pehla", 33.33), ("job", 33.62), ("free.", 33.96), ("Comment", 34.85), ("karo,", 35.14), ("NEST.", 35.80), (None, 36.40)]]
W, LINES = [], []
for l, ws in enumerate(L):
    for (w, s), (_, n) in zip(ws, ws[1:]): W.append({'w': w, 's': s, 'e': round(min(n, s + .7), 3), 'l': l})
    LINES.append([ws[0][1], ws[-1][1]])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(LINES) + ';\nconst WORDS = ' + json.dumps(W) + ';\nconst END = 38.0;\n')
