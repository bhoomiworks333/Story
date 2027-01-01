# Word times read off Whisper's word stamps on the real voice, snapped to silence edges; matched to the script by hand.
import json
L = [
 [("Yeh", 0.00), ("saare", .26), ("parts,", .64), ("is", 1.08), ("ek", 1.30), ("sheet", 1.66), ("mein", 1.96), ("aayenge?", 2.14), ("Haan", 2.94), ("ya", 3.26), ("na?", 3.45), ("Comment", 4.20), ("mein", 4.48), ("likho.", 4.62), (None, 4.90)],
 [("Teen.", 5.55), ("Do.", 6.35), ("Ek.", 7.28), (None, 7.65)],
 [("Pehle,", 8.22), ("haath", 8.56), ("se", 9.14), ("lagake", 9.32), ("dekhte", 9.66), ("hain.", 10.00), ("Ek", 10.53), ("ek", 10.72), ("part,", 10.88), ("seedha.", 11.39), (None, 11.79)],
 [("Nahi", 12.30), ("aaye.", 12.62), ("Chaar", 13.32), ("parts,", 13.60), ("bahar.", 14.30), (None, 14.67)],
 [("Ab", 15.19), ("wahi", 15.36), ("parts,", 15.62), ("NestIQ", 16.26), ("mein.", 16.94), ("Asli", 17.52), ("shape", 17.90), ("pe,", 18.18), ("holes", 18.54), ("ke", 19.02), ("andar", 19.16), ("bhi.", 19.46), (None, 19.65)],
 [("Sab", 20.05), ("aa", 20.40), ("gaye.", 20.55), ("Ek", 21.17), ("sheet.", 21.40), (None, 21.76)],
 [("Aapka", 22.21), ("jawab", 22.50), ("kya", 22.80), ("tha?", 23.00), ("Aur", 23.61), ("NestIQ", 23.78), ("try", 24.34), ("karna", 24.58), ("hai,", 24.92), ("toh", 25.38), ("comment", 25.46), ("karo,", 25.88), ("NEST.", 26.16), (None, 26.9)]]
W, LINES = [], []
for l, ws in enumerate(L):
    for (w, s), (_, n) in zip(ws, ws[1:]): W.append({'w': w, 's': s, 'e': round(min(n, s + .7), 3), 'l': l})
    LINES.append([ws[0][1], ws[-1][1]])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(LINES) + ';\nconst WORDS = ' + json.dumps(W) + ';\nconst END = 28.3;\n')
