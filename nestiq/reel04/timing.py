# Trims each vo/line_XX.wav and lays the lines on the video clock -> timing.json + timing.js.
# Run after vo.py (Kokoro) or vo_clone.py (reel-03 voice).
import json, numpy as np, soundfile as sf
LEAD_IN, GAP = 0.3, 0.22                    # reel 03 leaves short gaps between lines
HOLD = {'turn': 0.2, 'repack': 0.35, 'cta': 1.8}
lines = json.load(open('lines.json')); t, timing = LEAD_IN, []
for i, ln in enumerate(lines):
    a, sr = sf.read(f'vo/line_{i:02d}.wav')
    if a.ndim > 1: a = a.mean(1)
    nz = np.nonzero(np.abs(a) > 0.02 * np.abs(a).max())[0]
    a = a[max(0, nz[0] - int(.02 * sr)): nz[-1] + int(.08 * sr)]
    sf.write(f'vo/trim_{i:02d}.wav', a, sr)
    d = len(a) / sr; timing.append({'id': ln['id'], 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + GAP + HOLD.get(ln['id'], 0)
json.dump({'lines': timing, 'duration': round(t, 3), 'sr': sr}, open('timing.json', 'w'), indent=1)
open('timing.js', 'w').write('window.TIMING=' + json.dumps({'lines': timing, 'duration': round(t, 3)}) + ';\n'
                             'window.LINES=' + json.dumps(lines, ensure_ascii=False) + ';\n')
print(round(t, 2), [(x['id'], round(x['end'] - x['start'], 2)) for x in timing])
