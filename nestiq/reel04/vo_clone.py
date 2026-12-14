# Voiceover for reel 04 in reel 03's voice.
# Chatterbox Multilingual (MIT licence) zero-shot clone, Hindi, reference = clean narration cut from reel 03.
# For each line it makes N takes and keeps the best: right words (Whisper transcript vs the script),
# closest to the reel-03 voice (speaker embedding), and no long mumbles.
#   python3 vo_clone.py REF.wav [N] [line_index ...]
import sys, json, os, re, difflib, numpy as np, torch, torchaudio as ta, librosa
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
REF = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 3; ONLY = [int(a) for a in sys.argv[3:]]
EXAG, CFG = 0.6, 0.3
SEED0 = int(os.environ.get('SEED0', 100))          # cfg 0.3 = faster delivery, closer to reel 03's pace
tts = ChatterboxMultilingualTTS.from_pretrained(device='cpu'); asr = WhisperModel('small', device='cpu', compute_type='int8')
def emb(x16):
    e = tts.ve.embeds_from_wavs([x16], sample_rate=16000)[0]; return e / np.linalg.norm(e)
r, _ = librosa.load(REF, sr=16000); REFE = emb(r)
norm = lambda s: re.sub(r'[\s\.\,\?\!।\-…]+', '', s)
lines = json.load(open('lines.json')); os.makedirs('vo', exist_ok=True); report = {}
for i, ln in enumerate(lines):
    if ONLY and i not in ONLY: continue
    best = None
    for k in range(N):
        torch.manual_seed(SEED0 + 17 * k + i)
        wav = tts.generate(ln['vo'], language_id='hi', audio_prompt_path=REF, exaggeration=EXAG, cfg_weight=CFG)
        x = wav.squeeze(0).numpy(); x16 = librosa.resample(x, orig_sr=tts.sr, target_sr=16000)
        txt = ' '.join(s.text for s in asr.transcribe(x16, language='hi')[0])
        words = difflib.SequenceMatcher(None, norm(txt), norm(ln['vo'])).ratio()
        sim = float(emb(x16) @ REFE)
        iv = librosa.effects.split(x16, top_db=35); longest_gap = max([(b[0] - a[1]) / 16000 for a, b in zip(iv, iv[1:])] + [0])
        speech = sum(b - a for a, b in iv) / 16000
        expect = 0.085 * len(norm(ln['vo']))          # reel-03 pace, seconds of speech per script character
        over = speech / expect
        score = words + 0.6 * sim - 0.5 * max(0, longest_gap - 0.6) - 2.0 * max(0, over - 1.4)
        print(i, k, f'words {words:.2f} voice {sim:.3f} gap {longest_gap:.2f} len x{over:.2f} score {score:.3f} | {txt.strip()}', flush=True)
        if best is None or score > best[0]: best = (score, wav, words, sim, txt.strip(), over)
    ta.save(f'vo/line_{i:02d}.wav', best[1], tts.sr)
    report[ln['id']] = {'words': round(best[2], 3), 'voice': round(best[3], 3), 'length_vs_expected': round(best[5], 2), 'heard': best[4]}
    print('KEEP', i, report[ln['id']], flush=True)
old = json.load(open('vo/report.json')) if os.path.exists('vo/report.json') else {}
old.update(report); json.dump(old, open('vo/report.json', 'w'), ensure_ascii=False, indent=1)
