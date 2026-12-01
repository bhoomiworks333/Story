#!/usr/bin/env python3
"""BMR 2026 Ahmedabad reel: 9:16, ~30 s, voice from the selfie clip, word-timed captions.

Usage: python3 render.py <uploads_dir> <images_dir> <out_dir>
Music is left out on purpose; add a licensed track in the Instagram app (~10-15% volume).
"""
import json, os, subprocess, sys
import numpy as np

UP, IMG, OUT = (os.path.abspath(a) for a in sys.argv[1:4])
WORK = os.path.join(OUT, "work"); os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 30
SR = 48000

SELFIE = f"{UP}/b750f5ea-12013.mp4"
PILLARS = f"{UP}/6263616b-12015.mp4"     # sponsor pillars 0-8, booth crowd 9-16, aisles 17-26
NETWORK = f"{UP}/6400476d-12014.mp4"     # Prashant talking with a visitor
LOBBY = f"{UP}/c90c5cf7-12016.mp4"        # chandelier lobby pan
HALL = f"{UP}/f7164938-12012.mp4"         # hall, booths, aisles
BANNER = f"{UP}/f0f4cf75-12011.mp4"       # BMR banner 0-4.5
BOOTH = f"{UP}/180c28b1-1201.mp4"         # booth conversation (0-5.5 usable)
PHOTO_REG = f"{IMG}/2.jpg"
PHOTO_BOOTH = f"{IMG}/1.jpg"

# ---- voice: (src_start, src_end) in the selfie clip, verified by re-transcription
VOICE = [(55.55, 57.25),  # No system at all.            (cold open)
         (3.64, 4.48),    # We are at the
         (7.92, 9.95),    # Metal Recycling Exhibition.
         (15.38, 18.60),  # Until now it was happening in Dubai only,
         (24.10, 28.65),  # first time it was organized in India, in Ahmedabad.
         (35.30, 42.60),  # There are many traders, recycling plants, machine..., equipment..., yards.
         (49.15, 57.30)]  # all of them, does not have a system ... no system at all.
GAP = 0.12

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)

# map source time -> output time per voice segment
offsets, t = [], 0.0
for s, e in VOICE:
    offsets.append(t); t += (e - s) + GAP
VOICE_END = t - GAP
END_CARD = 2.0
TOTAL = round(VOICE_END + END_CARD, 3)

def src_to_out(seg, src_t):
    return offsets[seg] + (src_t - VOICE[seg][0])

# ---- visual edit list: (out_start, out_end, kind, file, src_in, opts)
def o(seg, src_t): return round(src_to_out(seg, src_t), 3)
EDL = [
    (0, o(1, 3.64), "sync", SELFIE, None, {"zoom": 1.08}),
    (o(1, 3.64), o(2, 7.92), "photo", PHOTO_REG, None, {"z0": 1.12, "z1": 1.12, "tilt": True}),
    (o(2, 7.92), o(3, 15.38), "clip", PILLARS, 2.0, {}),
    (o(3, 15.38), o(3, 17.6), "sync", SELFIE, None, {}),
    (o(3, 17.6), o(4, 24.10), "clip", LOBBY, 1.0, {}),
    (o(4, 24.10), o(4, 26.2), "clip", BANNER, 2.0, {}),
    (o(4, 26.2), o(5, 35.30), "clip", PILLARS, 9.5, {}),
    (o(5, 35.30), o(5, 37.30), "clip", HALL, 13.3, {}),      # many traders
    (o(5, 37.30), o(5, 38.80), "clip", PILLARS, 17.5, {}),   # recycling plants
    (o(5, 38.80), o(5, 40.20), "clip", PILLARS, 24.0, {}),   # machine manufacturers
    (o(5, 40.20), o(5, 41.90), "clip", PILLARS, 21.4, {}),   # equipment manufacturers
    (o(5, 41.90), o(6, 49.15), "clip", HALL, 21.0, {}),      # yards
    (o(6, 49.15), o(6, 52.3), "clip", NETWORK, 0.5, {}),     # all of them, does not have
    (o(6, 52.3), o(6, 55.6), "clip", BOOTH, 0.3, {}),        # a system to manage their operations
    (o(6, 55.6), VOICE_END, "sync", SELFIE, None, {"zoom": 1.15}),  # no system at all
    (VOICE_END, TOTAL, "photo", PHOTO_BOOTH, None, {"z0": 1.06, "z1": 1.0, "dim": True}),
]

def out_to_selfie_src(t):
    for i, (s, e) in enumerate(VOICE):
        if offsets[i] - 1e-6 <= t < offsets[i] + (e - s) + GAP:
            return s + (t - offsets[i])
    raise ValueError(t)

cover = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"

def render_shot(i, shot):
    a, b, kind, f, sin, opt = shot
    dur = round(b - a, 3); out = f"{WORK}/shot{i:02d}.mp4"
    nframes = max(1, round(dur * FPS))
    if kind == "photo":
        z0, z1 = opt["z0"], opt["z1"]
        vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
              f"zoompan=z='{z0}+({z1}-{z0})*on/{nframes}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={nframes}:s={W}x{H}:fps={FPS}")
        if opt.get("tilt"):  # pan from chandeliers down to the REGISTRATION sign
            vf = (f"scale=1800:-2:flags=lanczos,crop={W}:{H}:(iw-{W})/2:'(ih-{H})*min(1,t/{dur})',fps={FPS}")
        if opt.get("dim"): vf += ",eq=brightness=-0.12:saturation=0.9"
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", f, "-vf", vf, "-frames:v", str(nframes),
             "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", out])
    else:
        start = out_to_selfie_src(a) if kind == "sync" else sin
        z = opt.get("zoom", 1.0)
        vf = cover
        if z != 1.0: vf = f"scale={int(W*z)}:{int(H*z)}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        if f == SELFIE: vf += ",unsharp=5:5:0.6"
        vf += f",fps={FPS}"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-i", f, "-vf", vf, "-an",
             "-frames:v", str(nframes), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
             "-pix_fmt", "yuv420p", out])
    return out

# ---- audio
def load(f, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", f] + \
          (["-t", str(t)] if t else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()

def build_audio():
    sel = load(SELFIE)
    n = int(TOTAL * SR); voice = np.zeros(n, np.float32)
    fade = int(0.025 * SR)
    for i, (s, e) in enumerate(VOICE):
        x = sel[int(s * SR):int(e * SR)].copy()
        x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        st = int(offsets[i] * SR); voice[st:st + len(x)] += x
    # room tone under everything so the cuts don't drop to digital silence
    amb = load(PILLARS, 0, TOTAL + 0.5)[:n]
    amb = np.pad(amb, (0, n - len(amb)))
    amb *= 0.18 / (np.sqrt(np.mean(amb ** 2)) + 1e-9) * np.sqrt(np.mean(voice[voice != 0] ** 2)) * 0.6
    fo = int(1.5 * SR); amb[-fo:] *= np.linspace(1, 0, fo)
    mix = voice + amb
    raw = f"{WORK}/mix.raw"; mix.astype(np.float32).tofile(raw)
    wav = f"{WORK}/voice.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
         "-af", "highpass=f=90,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
                "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "2", wav])
    return wav

# ---- captions (ASS)
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_ass():
    words = json.load(open(os.path.join(os.path.dirname(__file__), "words.json")))
    cap = []  # (out_start, out_end, text)
    for i, (s, e) in enumerate(VOICE):
        ws = [w for w in words if s - 0.05 <= w["s"] < e - 0.05]
        for w in ws:
            cap.append([src_to_out(i, max(w["s"], s)), src_to_out(i, min(w["e"], e)), w["w"]])
    # group into chunks of <=3 words / <=18 chars, break on punctuation
    chunks, cur = [], []
    for c in cap:
        cur.append(c)
        txt = " ".join(x[2] for x in cur)
        if len(txt) >= 14 or c[2][-1] in ",." or (len(cur) >= 3 and not txt.lower().startswith("no system")):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    hot_always = {"dubai", "india", "ahmedabad"}
    lines = []
    for k, ch in enumerate(chunks):
        a = ch[0][0]; b = chunks[k + 1][0][0] if k + 1 < len(chunks) else ch[-1][1] + 0.3
        b = min(b, ch[-1][1] + 0.6)
        # karaoke-style: each word pops white -> accent as it is spoken
        parts = []
        for w in ch:
            word = w[2].rstrip(",.").upper()
            punch = (w[0] < offsets[1] or w[0] >= src_to_out(6, 55.6))  # 'no system at all'
            colour = "&H0030B4FF&" if punch or w[2].lower().rstrip(",.") in hot_always else "&H00FFFFFF&"
            delay = int((w[0] - a) * 1000)
            parts.append(f"{{\\alpha&HFF&\\t({delay},{delay+60},\\alpha&H00&)\\c{colour}}}{word}")
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(40,60)}}" + " ".join(parts))

    def card(a, b, text, style="Hook", fade=(120, 120)):
        lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},{style},,0,0,0,,{{\\fad({fade[0]},{fade[1]})}}{text}")

    card(0, offsets[1] - 0.05, "WHAT I SAW AT\\N{\\c&H0030B4FF&}BMR 2026", "Hook", (0, 120))
    card(offsets[2], offsets[3], "BMR INTERNATIONAL CONFERENCE", "Tag")
    card(src_to_out(3, 15.38), offsets[4], "UNTIL NOW: DUBAI ONLY", "Tag")
    card(offsets[4] + 1.6, offsets[5], "FIRST TIME IN INDIA  ·  AHMEDABAD", "Tag")
    card(VOICE_END + 0.1, TOTAL, "BMR 2026\\N{\\fs54\\b0}14th International Conference\\N{\\fs54\\b0}Ahmedabad  ·  30 Nov – 1 Dec", "End", (250, 0))

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,3,2,80,80,560,1
Style: Hook,Inter Display,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,8,4,8,70,70,300,1
Style: Tag,Inter Display,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H50000000,1,0,0,0,100,100,2,0,3,18,0,8,90,90,300,1
Style: End,Inter Display,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,3,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    p = f"{WORK}/captions.ass"; open(p, "w").write(head + "\n".join(lines) + "\n"); return p

if __name__ == "__main__":
    print(f"voice {VOICE_END:.2f}s, total {TOTAL:.2f}s, {len(EDL)} shots")
    shots = [render_shot(i, s) for i, s in enumerate(EDL)]
    lst = f"{WORK}/list.txt"; open(lst, "w").write("".join(f"file '{s}'\n" for s in shots))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{WORK}/video.mp4"])
    wav = build_audio(); ass = build_ass()
    final = os.path.join(OUT, "bmr2026_ahmedabad_reel.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{WORK}/video.mp4", "-i", wav,
         "-vf", f"ass={ass},format=yuv420p", "-t", str(TOTAL),
         "-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "slow", "-r", str(FPS),
         "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    print("wrote", final)
