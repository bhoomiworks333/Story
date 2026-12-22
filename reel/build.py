"""Beat-cut 'POV: You are a founder' reel.

Each shot: 1 beat in colour, then on the beat a punch-in + black and white with its caption, then a whip to the next.
A shot that is missing from shots/ is drawn as an instruction card, so the reel always builds.
Usage: python3 reel/build.py [output.mp4]
"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / 'reel.json').read_text())
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'output/founder_pov_reel.mp4'
TMP_WAV = OUT.with_suffix('.beat.wav')
W, H, FPS = 1080, 1920, 30
BEAT = 60 / CFG['bpm']
PUNCH = 1.3          # zoom on the beat
SW, SH = 1404, 2496  # clips are decoded at PUNCH size, so the punch-in stays sharp
WHIP = 4             # frames
CAP_LEAD = 4         # caption lands this many frames before the punch
HOOK_BEATS, SHOT_BEATS, LAST_BEATS, END_BEATS = 4, 2, 4, 7
VIDEO, PHOTO = {'.mp4', '.mov', '.m4v', '.webm'}, {'.jpg', '.jpeg', '.png', '.webp'}


def font(size):
    return ImageFont.truetype(str(HERE / 'fonts/Inter-Black.otf'), size)


def find(shot):
    hits = [p for p in sorted((HERE / 'shots').iterdir())
            if p.stem == shot['id'] and p.suffix.lower() in VIDEO | PHOTO]
    return hits[0] if hits else None


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=color_transfer:format=duration', '-of', 'json', str(path)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    return float(d['format'].get('duration', 0)), d['streams'][0].get('color_transfer', '')


def load(path, shot, n):
    """n frames, cropped to 9:16 around the focus point."""
    if path.suffix.lower() in PHOTO:
        from PIL import ImageOps
        im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        im = ImageOps.fit(im, (SW, SH), Image.LANCZOS, centering=tuple(shot['focus']))
        return [np.asarray(im)] * n
    dur, transfer = probe(path)
    need = n / FPS
    start = shot.get('start', max(0, (dur - need) / 2))   # default: middle of the clip
    vf = []
    if transfer in ('arib-std-b67', 'smpte2084'):         # iPhone / Samsung HDR looks washed out otherwise
        vf.append('zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
                  'zscale=t=bt709:m=bt709:r=tv,format=yuv420p')
    fx, fy = shot['focus']
    vf.append(f'fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=lanczos,'
              f"crop={SW}:{SH}:'(iw-ow)*{fx}':'(ih-oh)*{fy}'")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(path), '-vf', ','.join(vf),
                          '-frames:v', str(n), '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    fr = list(np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3))
    if not fr:
        raise SystemExit(f'{path.name}: no frames at start={start}; clip is {dur:.1f}s')
    if len(fr) < n:
        print(f'WARNING {path.name}: too short, holding its last frame for {n - len(fr)} frames')
    return fr + [fr[-1]] * (n - len(fr))


def wrap(d, text, f, width):
    lines = ['']
    for w in text.split():
        t = (lines[-1] + ' ' + w).strip()
        if d.textlength(t, font=f) <= width: lines[-1] = t
        else: lines.append(w)
    return lines


def card(shot, i, n):
    """Placeholder: where he stands in frame, how big, and what to film."""
    bg = [(196, 106, 74), (60, 120, 130), (88, 78, 150), (190, 140, 50)][i % 4]
    im = Image.new('RGB', (SW, SH), bg); d = ImageDraw.Draw(im)
    for k in range(1, 3):
        d.line([(SW * k / 3, 0), (SW * k / 3, SH)], fill=tuple(c + 18 for c in bg), width=3)
        d.line([(0, SH * k / 3), (SW, SH * k / 3)], fill=tuple(c + 18 for c in bg), width=3)
    r = 230 * shot['size']; cx, cy = shot['focus'][0] * SW, shot['focus'][1] * SH
    body = tuple(int(c * .55) for c in bg)
    d.rounded_rectangle([cx - 2 * r, cy + 1.15 * r, cx + 2 * r, cy + 6 * r], radius=int(r), fill=body)
    d.ellipse([cx - r, cy - 1.2 * r, cx + r, cy + r], fill=body)
    f = font(58); y = SH * .66
    d.text((SW / 2, y - 90), f'SHOT {i}  ·  TO FILM', font=font(46), fill=(255, 255, 255), anchor='mm')
    for ln in wrap(d, shot['do'], f, SW * .68):
        d.text((SW / 2, y), ln, font=f, fill=(255, 255, 255), anchor='mm'); y += 76
    return [np.asarray(im)] * n


def view(src, z, focus):
    """z = 1 shows the full shot, z = PUNCH is 1:1 pixels."""
    w, h = SW / z, SH / z
    x, y = (SW - w) * focus[0], (SH - h) * focus[1]
    return Image.fromarray(src).resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))


def caption_layer(text):
    size = 92
    while font(size).getlength(text) > W * .84: size -= 2
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.text((W / 2 + 4, 394), text, font=font(size), fill=(0, 0, 0, 170), anchor='mm')
    d.text((W / 2, 388), text, font=font(size), fill=CFG['accent'], anchor='mm')
    return im


def whip(a, b, p):
    """b pushes a out to the left, with horizontal motion blur."""
    e = p * p * (3 - 2 * p); off = int(W * e)
    both = np.concatenate([a, b], 1)
    k = 161
    pad = np.pad(both[::2].astype(np.float32), ((0, 0), (k // 2 + 1, k // 2), (0, 0)), 'edge')
    c = np.cumsum(pad, 1, dtype=np.float64)
    blur = ((c[:, k:] - c[:, :-k]) / k)
    return np.repeat(blur[:, off:off + W], 2, 0).astype(np.uint8)


def logo(w):
    s = 4 * w / 260
    im = Image.new('RGBA', (int(260 * s), int(280 * s))); d = ImageDraw.Draw(im); col = '#996EFF'
    def path(pts, close=False, fill=False):
        q = [(x * s, y * s) for x, y in pts]
        if fill: d.polygon(q, fill=col)
        d.line(q + (q[:2] if close else []), fill=col, width=int(10 * s), joint='curve')
    path([(20, 60), (130, 12), (240, 60), (130, 108)], True, True)
    path([(20, 60), (20, 85), (130, 133), (240, 85), (240, 60)])
    for dy in (0, 65):
        path([(20, 125 + dy), (130, 173 + dy), (240, 125 + dy), (240, 150 + dy), (130, 198 + dy), (20, 150 + dy)], True)
    for x, y, x2, y2 in [(252, 106, 240, 124), (8, 166, 20, 150), (252, 172, 240, 190), (8, 232, 20, 215)]:
        path([(x, y), (x2, y2)])
        d.ellipse([(x - 8) * s, (y - 8) * s, (x + 8) * s, (y + 8) * s], fill=col)
    return im.resize((w, int(w * 280 / 260)), Image.LANCZOS)


def end_frames(n):
    base = Image.new('RGB', (W, H), '#221E47')
    text = base.copy(); d = ImageDraw.Draw(text)
    for i, ln in enumerate(CFG['end']):
        d.text((W / 2, 760 + i * 108), ln, font=font(84), fill='#FBF4E4', anchor='mm')
    full = text.copy(); d = ImageDraw.Draw(full); ic = logo(120)
    word = font(80); tw = 120 + 28 + d.textlength('Alfastack', font=word); x = int((W - tw) / 2)
    full.paste(ic, (x, 1160), ic)
    d.text((x + 148, 1160 + ic.height / 2), 'Alfastack', font=word, fill='#C0C0C0', anchor='lm')
    t2 = int(2.5 * BEAT * FPS)
    for f in range(n):
        im = Image.blend(base, text, min(1, f / 6)) if f < t2 else Image.blend(text, full, min(1, (f - t2) / 6))
        yield np.asarray(im)


def beat_track(path, cuts, total):
    """Plain synth placeholder: kick on the beat, hat off it, noise sweep into each cut."""
    sr = 48000; x = np.zeros(int(total * sr) + sr); rng = np.random.default_rng(1)
    def add(t, s):
        i = max(0, int(t * sr)); x[i:i + len(s)] += s[:max(0, len(x) - i)]
    t = np.arange(int(.28 * sr)) / sr
    kick = .8 * np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13)
    th = np.arange(int(.05 * sr)) / sr
    hat = .12 * np.diff(rng.standard_normal(len(th) + 1)) * np.exp(-th * 90)
    tw = np.arange(int(.16 * sr)) / sr
    sweep = .10 * np.convolve(rng.standard_normal(len(tw)), np.ones(12) / 3, 'same') * np.sin(np.pi * tw / .16) ** 2
    k = 0
    while k * BEAT < cuts[-1] - .01:
        add(k * BEAT, kick); add((k + .5) * BEAT, hat); k += 1
    for c in cuts: add(c - .08, sweep)
    add(cuts[-1], kick)
    x = x[:int(total * sr)]; x *= .7 / np.abs(x).max()
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())


def main():
    shots = CFG['shots']; beats = [HOOK_BEATS] + [SHOT_BEATS] * (len(shots) - 2) + [LAST_BEATS]
    edge = np.cumsum([0] + beats + [END_BEATS]) * BEAT
    fr = [round(t * FPS) for t in edge]                   # frames come from the running total, so no drift
    beat_track(TMP_WAV, list(edge[1:-1]), fr[-1] / FPS)
    music = CFG['music'] and HERE / CFG['music']
    if music and not music.exists(): raise SystemExit(f'music file not found: {music}')
    aud = ['-ss', str(CFG['music_start']), '-i', str(music)] if music else ['-i', str(TMP_WAV)]
    total = fr[-1] / FPS
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
        '-r', str(FPS), '-i', '-', *aud, '-map', '0:v', '-map', '1:a',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-af', f'apad,afade=t=out:st={total - 0.6:.3f}:d=0.6,loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-t', str(total),
        '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-colorspace', 'bt709', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(OUT)], stdin=subprocess.PIPE)
    prev, missing = None, []
    def emit(frames):
        nonlocal prev
        last = prev
        for i, f in enumerate(frames):
            prev = f
            enc.stdin.write((whip(last, f, (i + 1) / (WHIP + 1)) if last is not None and i < WHIP else f).tobytes())
    for i, s in enumerate(shots):
        n = fr[i + 1] - fr[i]; p = find(s)
        if not p: missing.append(s['id'])
        src = load(p, s, n) if p else card(s, i, n)
        cap = caption_layer(s['caption']); hit = round((edge[i] + BEAT) * FPS) - fr[i]
        def frames():
            for f in range(n):
                if i == 0:                                # hook: colour throughout, title from frame 0, slow push
                    im = view(src[f], 1 + .08 * f / n, s['focus'])
                elif f < hit:
                    im = view(src[f], 1 + .02 * f / hit, s['focus'])
                else:
                    z = PUNCH - .1 * np.exp(-(f - hit) / 1.5)
                    im = view(src[f], z, s['focus']).convert('L').convert('RGB')
                if i == 0 or f >= hit - CAP_LEAD: im.paste(cap, (0, 0), cap)
                yield np.asarray(im)
        emit(frames())
    emit(end_frames(fr[-1] - fr[-2]))
    enc.stdin.close()
    if enc.wait(): raise SystemExit('ffmpeg failed')
    TMP_WAV.unlink()
    print(f'{OUT}  {total:.1f}s  real shots {len(shots) - len(missing)}/{len(shots)}')
    if missing: print('still to film:', ', '.join(missing))


main()
