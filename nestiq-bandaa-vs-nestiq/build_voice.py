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
 ('00', 0.00, 'Sheet metal का काम है?'),
 ('01', 0.00, 'तो सोचो,'), ('01', 0.80, '<b>1110</b> pieces की nesting,'), ('01', 3.03, 'कितनी देर में होगी?'),
 ('02', 0.00, 'एक बंदा,'), ('02', 0.83, '<b>CAD</b> खोलेगा,'), ('02', 1.84, 'एक-एक part घुमाएगा.'),
 ('03', 0.00, 'घंटे निकल जाएंगे.'), ('03', 1.50, 'शायद दिन भी.'),
 ('04a', 0.00, 'और तब तक,'), ('04b', 0.00, 'machine,'), ('04c', 0.00, 'बस खड़ी.'),
 ('05', 0.00, 'अब ये देखो,'),
 ('06', 0.00, '<b>103</b> part types,'), ('06', 1.64, '<b>1110</b> pieces,'), ('06', 3.12, '<b>NestIQ</b> में.'),
 ('07', 0.00, '<b>True shape</b> पे nesting,'), ('07', 1.42, 'सिर्फ़ एक मिनट,'), ('07', 2.49, 'आठ second में.'),
 ('08', 0.00, 'File तैयार,'), ('08', 0.95, 'सीधा machine पे.'),
 ('09', 0.00, 'और आपका बंदा,'), ('09', 1.12, 'अब nesting नहीं,'), ('09', 2.27, '<b>production</b> सँभालेगा.'),
 ('10', 0.00, 'हर महीने <b>15 nests free</b>.'), ('10', 1.94, 'Comment में लिखो <b>NEST</b>.'),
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
