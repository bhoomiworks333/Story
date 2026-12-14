# Voiceover for reel 04: Kokoro TTS, Hindi male voice (hm_psi), the same voice as the AlfaStack film.
# Writes vo/line_XX.wav and timing.json (start/end of every line on the video clock).
# Model files: kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases.
#   python3 vo.py /path/to/kokoro.onnx /path/to/voices.bin
import sys, json, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE, SPEED = 'hm_psi', 1.08
LEAD_IN = 0.35          # silence before the first line (the hook text is on screen from frame 0)
GAP = 0.28              # pause between lines
HOLD = {'turn': 0.25, 'repack': 0.45, 'cta': 1.8}   # extra beat after these lines

lines = json.load(open('lines.json'))
k = Kokoro(sys.argv[1], sys.argv[2])
os.makedirs('vo', exist_ok=True)
t, timing = LEAD_IN, []
for i, ln in enumerate(lines):
    audio, sr = k.create(ln['vo'], voice=VOICE, speed=SPEED, lang='hi')
    # trim the TTS's own leading/trailing silence so the timing is exact
    nz = np.nonzero(np.abs(audio) > 0.01)[0]
    audio = audio[max(0, nz[0] - int(.02 * sr)): nz[-1] + int(.06 * sr)]
    sf.write(f'vo/line_{i:02d}.wav', audio, sr)
    d = len(audio) / sr
    timing.append({'id': ln['id'], 'start': round(t, 3), 'end': round(t + d, 3)})
    t += d + GAP + HOLD.get(ln['id'], 0)
json.dump({'lines': timing, 'duration': round(t, 3), 'sr': sr}, open('timing.json', 'w'), indent=1)
open('timing.js', 'w').write('window.TIMING=' + json.dumps({'lines': timing, 'duration': round(t, 3)}) + ';\n'
                             'window.LINES=' + json.dumps(lines, ensure_ascii=False) + ';\n')
print(round(t, 2), [(x['id'], x['start'], round(x['end'] - x['start'], 2)) for x in timing])
