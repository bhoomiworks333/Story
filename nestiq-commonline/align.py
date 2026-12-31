# Word times read off Whisper's word stamps on the real voice, snapped to silence edges; matched to the script by hand.
import json
L = [
 [("Aapki", 0.00), ("machine,", .42), ("roz", .84), ("ek", 1.50), ("hi", 1.92), ("line,", 2.06), ("do", 2.40), ("baar", 2.70), ("kaat", 3.08), ("rahi", 3.32), ("hai.", 3.58), (None, 3.74)],
 [("Jahan", 4.20), ("do", 4.48), ("parts", 4.74), ("saath", 5.08), ("mein", 5.46), ("lagte", 5.66), ("hain,", 5.94), ("beech", 6.48), ("ki", 6.82), ("line,", 6.98), ("pehle", 7.70), ("ek", 8.00), ("part", 8.30), ("ke", 8.56), ("saath", 8.70), ("kati,", 8.92), ("phir", 9.53), ("doosre", 9.68), ("ke", 10.02), ("saath.", 10.18), (None, 10.44)],
 [("Double", 10.93), ("time.", 11.30), ("Double", 12.05), ("gas.", 12.46), ("Har", 13.28), ("plate", 13.48), ("pe.", 13.80), (None, 14.03)],
 [("NestIQ", 14.44), ("mein,", 15.16), ("common", 15.76), ("line", 16.12), ("cutting.", 16.48), ("Saanjhi", 17.28), ("line,", 17.78), ("sirf", 18.06), ("ek", 18.58), ("baar.", 18.92), (None, 19.22)],
 [("Same", 19.59), ("parts.", 20.04), ("Kam", 20.92), ("cutting.", 21.10), ("Machine", 21.89), ("jaldi", 22.26), ("free.", 22.72), (None, 23.01)],
 [("Pehla", 23.44), ("job", 23.72), ("free.", 23.98), ("Comment", 24.69), ("karo,", 25.00), ("NEST.", 25.28), (None, 26.0)]]
W, LINES = [], []
for l, ws in enumerate(L):
    for (w, s), (_, n) in zip(ws, ws[1:]): W.append({'w': w, 's': s, 'e': round(min(n, s + .7), 3), 'l': l})
    LINES.append([ws[0][1], ws[-1][1]])
open('timeline.js', 'w').write('const LINES = ' + json.dumps(LINES) + ';\nconst WORDS = ' + json.dumps(W) + ';\nconst END = 26.8;\n')
