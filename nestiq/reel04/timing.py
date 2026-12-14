# Trims each vo/line_XX.wav and lays the lines on the video clock -> timing.json + timing.js.
# Run after vo.py (Kokoro) or vo_clone.py (reel-03 voice).
import json, os, numpy as np, soundfile as sf
VO = os.environ.get('VO_DIR', 'vo')          # vo = cloned voice, vo11 = ElevenLabs take
LEAD_IN, GAP = 0.3, 0.22                    # reel 03 leaves short gaps between lines
HOLD = {'turn': 0.2, 'repack': 0.35, 'cta': 1.8}
lines = json.load(open('lines.json')); t, timing = LEAD_IN, []
for i, ln in enumerate(lines):
    a, sr = sf.read(f'{VO}/line_{i:02d}.wav')
    if a.ndim > 1: a = a.mean(1)
    # speech map in 20 ms frames; drop stray blips at the end, shorten long pauses inside the line
    h = int(.02 * sr); e = np.array([np.sqrt((a[j:j + h] ** 2).mean()) for j in range(0, len(a) - h, h)])
    on = e > 0.08 * e.max()
    runs, j = [], 0
    while j < len(on):
        if on[j]:
            k = j
            while k < len(on) and on[k]: k += 1
            runs.append([j, k]); j = k
        else: j += 1
    merged = [runs[0]]
    for r in runs[1:]:
        if r[0] - merged[-1][1] <= 3: merged[-1][1] = r[1]
        else: merged.append(r)
    while len(merged) > 1 and (merged[-1][1] - merged[-1][0]) < 20 and (merged[-1][0] - merged[-2][1]) > 20:
        merged.pop()                                  # < 0.4 s of sound after a > 0.4 s gap = blip, not speech
    out = []
    for n, (s0, s1) in enumerate(merged):
        if n: out.append(np.zeros(int(min((s0 - merged[n - 1][1]) * h, .3 * sr))))
        out.append(a[max(0, s0 * h - int(.02 * sr)): s1 * h + int(.04 * sr)])
    a = np.concatenate(out)
    sf.write(f'{VO}/trim_{i:02d}.wav', a, sr)
    d = len(a) / sr; timing.append({'id': ln['id'], 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + GAP + HOLD.get(ln['id'], 0)
json.dump({'lines': timing, 'duration': round(t, 3), 'sr': sr, 'vo_dir': VO}, open('timing.json', 'w'), indent=1)
open('timing.js', 'w').write('window.TIMING=' + json.dumps({'lines': timing, 'duration': round(t, 3)}) + ';\n'
                             'window.LINES=' + json.dumps(lines, ensure_ascii=False) + ';\n')
print(round(t, 2), [(x['id'], round(x['end'] - x['start'], 2)) for x in timing])
