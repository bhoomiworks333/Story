# Places the voice clips on the timeline and writes voice.wav + timeline.js (line and caption-fragment times).
import json, numpy as np, soundfile as sf
SR = 48000
# (clip, start) — gaps chosen by hand; 0.9s of silence after "बस खड़ी" before "अब ये देखो"
PLAN = [('00', 0.30), ('01', 2.08), ('02', 6.55), ('03', 9.98),
        ('04a', 12.68), ('04b', 13.95), ('04c', 15.19),
        ('05', 16.98), ('06', 18.25), ('07', 22.98), ('08', 26.65), ('09', 28.97), ('10', 33.05)]
END = 38.4
# caption fragments: (clip, local start seconds from the pauses in each clip, text). <b> = green keyword
FRAG = [
 ('00', 0.00, 'Sheet metal ka kaam hai?'),
 ('01', 0.00, 'Toh socho,'), ('01', 0.80, '<b>1110</b> pieces ki nesting,'), ('01', 3.03, 'kitni der mein hogi?'),
 ('02', 0.00, 'Ek banda,'), ('02', 0.83, '<b>CAD</b> kholega,'), ('02', 1.84, 'ek-ek part ghumayega.'),
 ('03', 0.00, 'Ghante nikal jayenge.'), ('03', 1.50, 'Shayad din bhi.'),
 ('04a', 0.00, 'Aur tab tak,'), ('04b', 0.00, 'machine,'), ('04c', 0.00, 'bas khadi.'),
 ('05', 0.00, 'Ab ye dekho,'),
 ('06', 0.00, '<b>103</b> part types,'), ('06', 1.64, '<b>1110</b> pieces,'), ('06', 3.12, '<b>NestIQ</b> mein.'),
 ('07', 0.00, '<b>True shape</b> pe nesting,'), ('07', 1.42, 'sirf ek minute,'), ('07', 2.49, 'aath second mein.'),
 ('08', 0.00, 'File taiyaar,'), ('08', 0.95, 'seedha machine pe.'),
 ('09', 0.00, 'Aur aapka banda,'), ('09', 1.12, 'ab nesting nahi,'), ('09', 2.27, '<b>production</b> sambhalega.'),
 ('10', 0.00, 'Har mahine <b>15 nests free</b>.'), ('10', 1.94, 'Comment mein likho <b>NEST</b>.'),
]
out = np.zeros(int(END * SR)); lines = {}
for clip, st in PLAN:
    a, sr = sf.read(f'vo/t_vo_{clip}.wav'); assert sr == SR
    if a.ndim > 1: a = a.mean(1)
    n = len(a); f = np.ones(n); k = int(0.01 * SR); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k)
    i = int(st * SR); out[i:i + n] += a * f
    lines[clip] = (st, st + n / SR)
peak = np.abs(out).max(); out *= 0.5 / peak            # one static gain; final loudness is set in the mix
sf.write('voice.wav', out, SR)
caps = []
for k, (clip, ls, txt) in enumerate(FRAG):
    s = lines[clip][0] + ls
    nxt = FRAG[k + 1] if k + 1 < len(FRAG) else None
    e = lines[clip][1] if not nxt or nxt[0] != clip else lines[clip][0] + nxt[1]
    caps.append({'s': round(s, 3), 'e': round(e, 3), 't': txt})
L = {c: [round(a, 3), round(b, 3)] for c, (a, b) in lines.items()}
open('timeline.js', 'w').write('// written by build_voice.py\nwindow.LINES = ' + json.dumps(L) + ';\nwindow.CAPS = ' + json.dumps(caps, ensure_ascii=False, indent=0) + ';\nwindow.END = ' + str(END) + ';\n')
print(json.dumps(L))
