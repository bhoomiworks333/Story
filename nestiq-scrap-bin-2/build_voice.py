# Places voice clips (vo/t_XX.wav) on the timeline, writes voice.wav and timeline.js.
# Word times: spread over each line's voiced spans by spoken length (good enough for captions;
# re-run with the ElevenLabs file split into vo/t_XX.wav when it arrives).
import json, re, subprocess, numpy as np, soundfile as sf
SR = 48000
GAP = [0.30] * 10; GAP[5] = 0.70; GAP[1] = 0.45          # longer beat before "Isliye humne banaya NestIQ"
LINES = [
 "Aapki shop ka sabse mehenga dabba kaunsa hai? Yeh. Scrap bin.",
 "Do sau sheets mahine wali shop mein, sirf 7% better yield, matlab, saal ke, ₹10,50,000.",
 "Kyonki haath se layout mein, parts rectangle maan ke lagte hain. Beech ki jagah? Seedha bin mein.",
 "Aur bade part ke hole ke andar ka metal? Woh bhi, bin mein.",
 "Steel aap poore daam pe khareedte ho. Aur bechte ho, kabaadi ko, kilo ke bhaav.",
 "Isliye humne banaya, NestIQ.",
 "Har part, uske asli shape pe. Aur chhote parts, bade parts ke holes ke andar.",
 "Demo job mein, 66 parts. Do sheets ki jagah, sirf ek sheet.",
 "Haath se layout mein, ghante. NestIQ mein, kuch seconds.",
 "Free mein try karo. Comment karo, NEST.",
]
SPOKEN = {'7%': 'saatpercent', '₹10,50,000': 'daslakhpachaashazaarrupaye', '66': 'chhiyaasath', 'NestIQ': 'nestaiqyu', 'NestIQ.': 'nestaiqyu'}
KEY = {'mehenga', 'scrap', 'bin', '₹10,50,000', 'saal', 'poore', 'daam', 'kilo', '7%', 'rectangle', 'hole', 'kabaadi', 'NestIQ', 'asli', 'shape', 'holes', '66', 'ek', 'sheet', 'ghante', 'seconds', 'Free', 'NEST'}
def voiced(path):
    out = subprocess.run(['ffmpeg', '-i', path, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', out)]; se = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
    dur = sf.info(path).duration; spans = []; cur = 0.0
    for a, b in zip(ss, se):
        if a > cur: spans.append([cur, a])
        cur = b
    if cur < dur: spans.append([cur, dur])
    return dur, spans
import os
STARTS = json.load(open('vo/starts.json')) if os.path.exists('vo/starts.json') else None
t = 0.25; words = []; lines = []; out = []
for i, text in enumerate(LINES):
    if STARTS: t = 0.25 + STARTS[i]
    a, sr = sf.read(f'vo/t_{i:02d}.wav'); a = a if a.ndim == 1 else a.mean(1); assert sr == SR
    dur, spans = voiced(f'vo/t_{i:02d}.wav')
    out.append((t, a)); lines.append([round(t, 3), round(t + dur, 3)])
    ws = text.split(); wt = [len(SPOKEN.get(w, re.sub(r'[^\w]', '', w))) + 2 for w in ws]
    tot_v = sum(b - a for a, b in spans); per = tot_v / sum(wt)
    # walk the voiced spans, giving each word its share
    k, pos = 0, spans[0][0]; rem = spans[0][1] - pos
    for w, n in zip(ws, wt):
        need = n * per; s = pos
        while need > rem + 1e-9 and k + 1 < len(spans):
            need -= rem; k += 1; pos = spans[k][0]; rem = spans[k][1] - pos
            if s < spans[k - 1][1] and need > 0 and (n * per - need) < 0.05: s = pos
        pos += need; rem -= need
        words.append({'w': w, 's': round(t + s, 3), 'e': round(t + pos, 3), 'k': re.sub(r'[,.?]$', '', w) in KEY, 'l': i})
    t += dur + (GAP[i + 1] if i + 1 < len(GAP) else 0)
END = round(t + 2.2, 2)
buf = np.zeros(int(END * SR))
for st, a in out:
    i = int(st * SR); f = np.ones(len(a)); k = int(.01 * SR); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k); buf[i:i + len(a)] += a * f
buf *= 0.7 / np.abs(buf).max(); sf.write('voice.wav', buf, SR)
open('timeline.js', 'w').write('// written by build_voice.py\nwindow.LINES = ' + json.dumps(lines) + ';\nwindow.WORDS = ' + json.dumps(words, ensure_ascii=False) + ';\nwindow.END = ' + str(END) + ';\n')
print(json.dumps(lines), END)
