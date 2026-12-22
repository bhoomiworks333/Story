# Replaces the estimated word times in timeline.js with Whisper's, line by line (vo11/w16_XX.json).
# Per line: how many Whisper words each script word spans (N), and Whisper words to split in two (SPLIT).
import json, re
src = open('timeline.js').read()
W = json.loads(re.search(r'WORDS = (\[.*?\]);', src).group(1)); L = json.loads(re.search(r'LINES = (\[.*?\]);', src).group(1))
ST = json.load(open('vo/starts.json'))
N = {1: {'7%': 2, '₹10,50,000.': 5}, 2: {'Seedha': 2}, 5: {'Isliye': 2, 'humne': 2}, 7: {'66': 2}}
SPLIT = {0: [9], 1: [0], 9: [0]}
out = []
for li in range(10):
    d = json.load(open(f'vo11/w16_{li:02d}.json')); ww = [(w['start'], w['end']) for s in d['segments'] for w in s['words']]
    for k in sorted(SPLIT.get(li, []), reverse=True):
        a, b = ww[k]; m = (a + b) / 2; ww[k:k + 1] = [(a, m), (m, b)]
    rw = [w for w in W if w['l'] == li]; ns = [N.get(li, {}).get(w['w'], 1) for w in rw]
    if len(ww) != sum(ns): print('line', li, 'mismatch', len(ww), sum(ns), '- kept estimates'); out += rw; continue
    k = 0; off = ST[li] + .25
    for w, n in zip(rw, ns):
        s = max(ww[k][0] + off, L[li][0]); e = max(ww[k + n - 1][1] + off, s + .12); k += n
        out.append({**w, 's': round(s, 3), 'e': round(e, 3)})
src = re.sub(r'WORDS = \[.*?\];', 'WORDS = ' + json.dumps(out, ensure_ascii=False) + ';', src, flags=re.S)
open('timeline.js', 'w').write(src)
print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in out))
