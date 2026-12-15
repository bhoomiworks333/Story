import json, subprocess, wave, sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/tmp/claude-0/s/557435884751/scratchpad"
U = "/root/.claude/uploads/e3593d77-9dc5-5d43-963b-d55226b7767b"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/reel.mp4"
PREVIEW = os.environ.get("PREVIEW")  # e.g. "0:12" seconds range
W, H, FPS = 1080, 1920, 30
SR = 48000

VID = {
    "S19": f"{U}/ef6e8766-1215_19-1.mp4", "S110": f"{U}/c92a2a12-1215_110-1.mp4",
    "S111b": f"{U}/4cab908f-1215_111-2.mp4", "S111a": f"{U}/07bd296b-1215_111-1.mp4", "S112": f"{U}/6861968d-1215_112-1.mp4",
    "n": f"{U}/7ec7d1ac-n.mp4", "h15": f"{U}/3d3aca18-1215_15-1.mp4",
    "h16": f"{U}/809742ad-1215_16-1.mp4", "h17": f"{U}/077fe5ef-1215_17-1.mp4",
    "h18": f"{U}/8d34f60e-1215_18-1.mp4", "st": f"{U}/cbdacc95-st.mp4",
}
PRE = {"n": "crop=404:720:352:0,"}  # phone footage boxed in landscape
WORDS = {"S19": "tr/L_1215_19-1.json", "n": "tr/E_n.json", "S110": "tr/1215_110-1.json",
         "S112": "tr/L_1215_112-1.json", "st": "tr/st4.json", "h17": "tr/E_h17.json", "h18": "tr/E_h18b.json"}
FIX = {"skydive": "Skydive", "metallic": "Metallica", "freeform": "Freeform", "kind": "time",
       "life.": "life", "real": "real-life", "life": "", "Antarctic": "AlfaStack", "OK,": "Okay,",  "Hey,": "Hey,"}

def load_wav(p):
    w = wave.open(p); return np.frombuffer(w.readframes(10**9), np.int16).astype(np.float32) / 32768
KEYS = ["S19", "S110", "S112", "n", "st", "h15", "h16", "h17", "h18"]
AUD = {k: load_wav(f"{S}/orig/{k}.wav") for k in KEYS}   # original audio, levelled
DET = {k: load_wav(f"{S}/enh/{k}.wav") for k in KEYS}    # cleaned copy, only to find pauses
AUD["n"] = DET["n"]   # drawing part: cleaned, removes the loud Metallica

def words(key):
    d = json.load(open(f"{S}/{WORDS[key]}"))
    out = []
    for s in d["segs"]:
        for a, b, t in s["w"]:
            t = t.strip()
            t = FIX.get(t, t)
            if t: out.append([a, b, t])
    if key == "S19":  # whisper dropped "Jarvis" after "real life"
        i = [k for k, w in enumerate(out) if w[0] > 43.9 and w[2] == "real-life"]
        for k, w in enumerate(out):
            if abs(w[0] - 43.98) < .01:
                w[2] = "Jarvis."; w[1] = 45.1
            if abs(w[0] - 43.62) < .01:
                w[2] = "real-life"
    return out
WORDCACHE = {k: words(k) for k in WORDS}

# ---------------------------------------------------------------- edit list
# audio: (key, a, b). vis: list of (dur or None, spec). spec kinds:
#  face(src, t0)                 broll from t0 at 1x
#  facesync(src, off)            src time = audio time + off
#  screen(src, timing, A, box0, box1)   timing=("sync",off) | ("fit",t0,t1) | ("free",t0,rate)
#  split(screen..., face...)
def face(src, t0, z=(1.0, 1.06)): return dict(k="face", src=src, tm=("free", t0, 1.0), z=z)
def facesync(src, off, z=(1.0, 1.06)): return dict(k="face", src=src, tm=("sync", off), z=z)
def screen(src, tm, A, b0, b1=None): return dict(k="screen", src=src, tm=tm, A=A, b0=b0, b1=b1 or b0)

FULL = (0.5, 0.5, 1.0)
SY = 880                  # split line: screen above, him below
SA = 1080 / SY
def sp(top, bot, **kw): return dict(k="split", y=SY, top=top, bot=bot, **kw)
def scr(src, tm, b0, b1=None): return screen(src, tm, SA, b0, b1)
EDL = [
    dict(a=("st", 6.0, 8.3), vis=[(None, facesync("st", 0, (1.0, 1.0)))]),
    dict(a=("st", 9.9, 16.05), vis=[(None, facesync("st", 0, (1.0, 1.08)))]),
    dict(a=("st", 16.05, 21.05), vis=[(None, facesync("st", 0, (1.08, 1.15)))], title="hook"),
    dict(a=("st", 21.05, 22.6), vis=[(None, facesync("st", 0, (1.12, 1.0)))]),
    # split: screen on top, him below
    dict(a=("st", 33.2, 34.60), vis=[(None, sp(scr("S19", ("sync", 25.53), (0.5, 0.5, 0.75)), facesync("st", 0, (1.0, 1.04))))]),
    dict(a=("S19", 60.13, 65.85), vis=[(None, sp(scr("S19", ("sync", 0), (0.5, 0.5, 0.75), (0.56, 0.5, 0.58)), face("h17", 8.0)))]),
    dict(a=("n", 23.25, 32.55), trim=True, vis=[
        (3.6, sp(scr("S110", ("free", 29.0, 0.7), (0.5, 0.45, 0.8), (0.45, 0.4, 0.6)), facesync("n", 0, (1.0, 1.03)))),
        (None, sp(scr("S110", ("free", 38.6, 1.45), (0.5, 0.5, 0.75), (0.5, 0.48, 0.55)), facesync("n", 0, (1.03, 1.06))))]),
    dict(a=("n", 40.25, 45.95), vis=[(None, sp(scr("S110", ("fit", 55.5, 72.5), (0.515, 0.5, 0.55)), facesync("n", 0, (1.0, 1.08))))], tag="It drew him. Live."),
    dict(a=("S112", 15.66, 22.15), trim=True, vis=[(None, sp(scr("S112", ("sync", 0), (0.55, 0.5, 0.8), (0.6, 0.5, 0.6)), face("h17", 26.0)))]),
    dict(a=("S112", 29.00, 34.98), trim=True, vis=[(None, sp(scr("S112", ("free", 30.4, 1.0), (0.58, 0.78, 0.45), (0.575, 0.8, 0.38)), face("h16", 2.0)))]),
    dict(a=("S112", 36.50, 39.25), vis=[(None, sp(scr("S112", ("free", 31.5, 1.0), (0.575, 0.8, 0.38), (0.575, 0.8, 0.45)), face("h18", 11.0)))]),
]
TAIL = 4.2

# ---------------------------------------------------------------- audio trim
def speech_spans(key, a, b, trim):
    if not trim: return [(a, b)]
    x = DET[key][int(a * SR):int(b * SR)]
    hop = int(.02 * SR); n = len(x) // hop
    e = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
    thr = max(np.percentile(e, 90) - 22, -48)
    m = e > thr
    pad = 8  # 160ms
    mm = m.copy()
    for k in range(1, pad + 1): mm[k:] |= m[:-k]; mm[:-k] |= m[k:]
    spans = []; i = 0
    while i < n:
        if mm[i]:
            j = i
            while j < n and mm[j]: j += 1
            spans.append([a + i * .02, a + j * .02]); i = j
        else: i += 1
    merged = []
    for s in spans:
        if merged and s[0] - merged[-1][1] < 0.55: merged[-1][1] = s[1]
        else: merged.append(s)
    return [tuple(s) for s in merged if s[1] - s[0] > 0.1]

segs = []; T = 0.0
for e in EDL:
    if e["a"] is None:
        sp = []; dur = e["dur"]
    else:
        sp = speech_spans(*e["a"], e.get("trim", False))
        dur = sum(b - a for a, b in sp)
    segs.append(dict(e, spans=sp, t0=T, dur=dur)); T += dur
TOTAL = T + TAIL
print(f"total {TOTAL:.1f}s", file=sys.stderr)
for s in segs: print(f"  {s['t0']:6.2f} {s['dur']:5.2f} {s['a']}", file=sys.stderr)

def out_to_src(seg, t):  # output time inside seg -> audio source time
    acc = 0
    for a, b in seg["spans"]:
        if t < acc + (b - a): return a + (t - acc)
        acc += b - a
    return seg["spans"][-1][1]

# voice track
voice = np.zeros(int(TOTAL * SR) + SR, np.float32)
for s in segs:
    if s["a"] is None: continue
    key = s["a"][0]; pos = int(s["t0"] * SR)
    for a, b in s["spans"]:
        c = AUD[key][int(a * SR):int(b * SR)].copy()
        f = min(len(c) // 2, int(.012 * SR)); r = np.linspace(0, 1, f)
        c[:f] *= r; c[-f:] *= r[::-1]
        voice[pos:pos + len(c)] += c; pos += len(c)

# captions: words mapped into output time
caps = []; SEEN = set()
for s in segs:
    if s["a"] is None: continue
    key = s["a"][0]; acc = 0
    for a, b in s["spans"]:
        for w in WORDCACHE[key]:
            ws_, we_ = w[0], max(w[1], w[0] + 0.15)
            if ws_ < b - 0.05 and we_ > a + 0.05 and (key, id(s), w[0]) not in SEEN:
                SEEN.add((key, id(s), w[0]))
                caps.append([s["t0"] + acc + max(0, ws_ - a), s["t0"] + acc + min(b, w[1]) - a, w[2]])
        acc += b - a
caps.sort()
caps[-1][2] = caps[-1][2].rstrip(",") + ("" if caps[-1][2][-1:] in ".?!" else ".")
# group into chunks of <=3 words / 18 chars, break on punctuation
groups = []; cur = []
for w in caps:
    if cur and (len(cur) >= 3 or len(" ".join(x[2] for x in cur + [w])) > 18 or w[0] - cur[-1][1] > 0.6):
        groups.append(cur); cur = []
    cur.append(w)
    if w[2][-1] in ".,?!": groups.append(cur); cur = []
if cur: groups.append(cur)
for i, g in enumerate(groups):
    end = g[-1][1] + 0.5
    if i + 1 < len(groups):
        nxt = groups[i + 1][0][0]
        end = nxt if nxt - g[-1][1] < 1.2 else min(end, nxt)
    for w in g: w[1] = max(w[1], w[0] + 0.12)
    g.append(end)

# ---------------------------------------------------------------- video readers
BLUR = {"S111a": [(25.6, 60.0, (0.33, 0.28, 0.82, 0.74))], "S112": [(18.5, 23.5, (0.36, 0.1, 0.78, 0.97))]}  # saved emails on sign-in
class Reader:
    def __init__(self, src, t0, w=None, h=None):
        self.t0 = t0; self.src = src
        info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height", "-of", "csv=p=0", VID[src]], capture_output=True, text=True).stdout
        sw, sh = map(int, info.strip().split(","))
        if src == "n": sw, sh = 404, 720
        sc = ""
        if sh > 1920: sc = "scale=1080:1920,"; sw, sh = 1080, 1920
        self.w, self.h = sw, sh
        vf = f"{PRE.get(src, '')}{sc}fps={FPS}"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.3f}", "-i", VID[src], "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.idx = -1; self.frame = None
    def get(self, t):
        want = int(round((t - self.t0) * FPS))
        while self.idx < want:
            buf = self.p.stdout.read(self.w * self.h * 3)
            if len(buf) < self.w * self.h * 3: break
            self.frame = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3); self.idx += 1
        st = max(0, self.t0) + self.idx / FPS
        for b0, b1, (x0, y0, x1, y1) in BLUR.get(self.src, []):
            if b0 <= st <= b1 and self.frame is not None:
                f = self.frame.copy(); H_, W_ = f.shape[:2]
                xa, xb, ya, yb = int(x0 * W_), int(x1 * W_), int(y0 * H_), int(y1 * H_)
                f[ya:yb, xa:xb] = cv2.GaussianBlur(cv2.resize(f[ya:yb, xa:xb], (16, 8)), (0, 0), 2).repeat(1, 0).repeat(1, 1) if False else cv2.resize(cv2.resize(f[ya:yb, xa:xb], (12, 6), interpolation=cv2.INTER_AREA), (xb - xa, yb - ya), interpolation=cv2.INTER_CUBIC)
                return f
        return self.frame
    def close(self):
        self.p.stdout.close(); self.p.kill()

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def sharpen(img, amt=0.6):
    bl = cv2.GaussianBlur(img, (0, 0), 1.6)
    return cv2.addWeighted(img, 1 + amt, bl, -amt, 0)

def crop_box(fr, A, box):
    fh, fw = fr.shape[:2]
    cx, cy, wn = box
    bw = wn * fw; bh = bw / A
    if bh > fh: bh = fh; bw = bh * A
    x0 = min(max(cx * fw - bw / 2, 0), fw - bw); y0 = min(max(cy * fh - bh / 2, 0), fh - bh)
    M = np.float32([[1, 0, -x0], [0, 1, -y0]])
    return fr, (x0, y0, bw, bh)

def render_crop(fr, x0, y0, bw, bh, ow, oh):
    sx = ow / bw; sy = oh / bh
    M = np.float32([[sx, 0, -x0 * sx], [0, sy, -y0 * sy]])
    out = cv2.warpAffine(fr, M, (ow, oh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    return sharpen(out, 0.7 if sx > 1.5 else 0.35)

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return np.asarray(m, np.float32)[..., None] / 255

MASKS = {}
def paste_panel(canvas, panel, x, y, r=36):
    h, w = panel.shape[:2]
    key = (w, h)
    if key not in MASKS:
        MASKS[key] = rounded_mask(w, h, r)
        sh = Image.new("L", (w + 120, h + 120), 0)
        ImageDraw.Draw(sh).rounded_rectangle([60, 70, w + 60, h + 70], r, fill=150)
        MASKS[key, "s"] = np.asarray(sh.filter(ImageFilter.GaussianBlur(28)), np.float32)[..., None] / 255
    s = MASKS[key, "s"]
    ys, xs = y - 60, x - 60
    sy0, sx0 = max(0, -ys), max(0, -xs)
    sy1 = min(s.shape[0], H - ys); sx1 = min(s.shape[1], W - xs)
    reg = canvas[ys + sy0:ys + sy1, xs + sx0:xs + sx1]
    reg[:] = reg * (1 - s[sy0:sy1, sx0:sx1])
    m = MASKS[key]
    reg2 = canvas[y:y + h, x:x + w]
    reg2[:] = reg2 * (1 - m) + panel.astype(np.float32) * m

def bg_from(fr):
    small = cv2.resize(fr, (54, 96), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 3)
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    return big * 0.42 + np.array([18, 10, 6], np.float32)

class VisState:
    def __init__(self): self.readers = {}
    def reader(self, key, src, t0):
        if key not in self.readers: self.readers[key] = Reader(src, t0)
        return self.readers[key]
    def close(self):
        for r in self.readers.values(): r.close()
        self.readers = {}

def src_time(spec, seg, tl, tv0, vdur):
    tm = spec["tm"]
    if tm[0] == "sync": return out_to_src(seg, tl) + tm[1]
    if tm[0] == "free": return tm[1] + (tl - tv0) * tm[2]
    if tm[0] == "fit": return tm[1] + (tm[2] - tm[1]) * min(1, (tl - tv0) / max(vdur, 1e-3))

def start_time(spec, seg, tv0):
    tm = spec["tm"]
    if tm[0] == "sync": return out_to_src(seg, tv0) + tm[1] - 0.05
    return tm[1] - 0.05

def draw_face(spec, fr, p, ow=W, oh=H):
    z = spec["z"][0] + (spec["z"][1] - spec["z"][0]) * ease(p)
    fh, fw = fr.shape[:2]
    A = ow / oh
    bh = fh / z; bw = bh * A
    if bw > fw: bw = fw / z; bh = bw / A
    x0 = (fw - bw) / 2; y0 = (fh - bh) * 0.05
    return render_crop(fr, x0, y0, bw, bh, ow, oh)

def draw_screen_panel(spec, fr, p, maxw=1020, maxh=1080):
    b0, b1 = spec["b0"], spec["b1"]; e = ease(p)
    box = tuple(b0[i] + (b1[i] - b0[i]) * e for i in range(3))
    _, (x0, y0, bw, bh) = crop_box(fr, spec["A"], box)
    pw = maxw; ph = int(round(pw / spec["A"]))
    if ph > maxh: ph = maxh; pw = int(round(ph * spec["A"]))
    return render_crop(fr, x0, y0, bw, bh, pw, ph)

# ---------------------------------------------------------------- laptop mockup
MAC_SW, MAC_SH = 940, 610
def _make_laptop():
    bz = 22; lw, lh = MAC_SW + 2 * bz, MAC_SH + 2 * bz + 14
    bw_ = lw + 120; bh_ = 34
    im = Image.new("RGBA", (bw_ + 60, lh + bh_ + 60), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([60, 50, 60 + lw, 50 + lh + bh_], 30, fill=170)
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(24)))
    im.alpha_composite(shadow, (-30, 10))
    d = ImageDraw.Draw(im); ox = 30 + 60
    d.rounded_rectangle([ox, 0, ox + lw, lh], 30, fill=(22, 22, 25, 255), outline=(90, 90, 96, 255), width=3)
    d.rounded_rectangle([ox + lw // 2 - 70, 2, ox + lw // 2 + 70, 22], 10, fill=(10, 10, 12, 255))
    by = lh
    d.polygon([(30, by + 6), (30 + bw_, by + 6), (30 + bw_ - 22, by + bh_), (52, by + bh_)], fill=(150, 152, 158, 255))
    d.rectangle([30, by, 30 + bw_, by + 8], fill=(205, 207, 212, 255))
    d.rounded_rectangle([30 + bw_ // 2 - 90, by, 30 + bw_ // 2 + 90, by + 9], 5, fill=(165, 167, 172, 255))
    return im, (ox + bz, bz + 14)
LAPTOP, LAP_OFF = _make_laptop()
SCR_MASK = Image.fromarray((rounded_mask(MAC_SW, MAC_SH, 8)[..., 0] * 255).astype(np.uint8))
def laptop_with(panel_bgr):
    im = LAPTOP.copy()
    scr = Image.fromarray(np.ascontiguousarray(panel_bgr[:, :, ::-1])).convert("RGBA")
    if scr.size != (MAC_SW, MAC_SH): scr = scr.resize((MAC_SW, MAC_SH), Image.LANCZOS)
    im.paste(scr, LAP_OFF, SCR_MASK)
    return im

# ---------------------------------------------------------------- text
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FXB = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
FONT_CAP = ImageFont.truetype(FB, 78)
FONT_TAG = ImageFont.truetype(FXB, 46)
FONT_HOOK = ImageFont.truetype(FB, 64)
FONT_SKY = ImageFont.truetype(FB, 190)
FONT_SMALL = ImageFont.truetype(FXB, 40)

def text_layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

CAP_Y = [1390]
def draw_caption(d, t):
    for g in groups:
        end = g[-1]
        ws = g[:-1]
        if ws[0][0] <= t < end:
            txt = [w[2] for w in ws]
            sizes = [d.textlength(x + " ", font=FONT_CAP) for x in txt]
            total = sum(sizes) - d.textlength(" ", font=FONT_CAP)
            x = (W - total) / 2; y = CAP_Y[0]
            pop = ease((t - ws[0][0]) / 0.12)
            for w, sz in zip(ws, sizes):
                active = w[0] <= t
                cur = max([q for q in ws if q[0] <= t], key=lambda q: q[0], default=None)
                col = (255, 214, 64) if w is cur else (255, 255, 255)
                if not active: col = (255, 255, 255, 130)
                d.text((x, y + (1 - pop) * 14), w[2], font=FONT_CAP, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
                x += sz
            return

def draw_center(d, txt, font, y, fill=(255, 255, 255), stroke=8, sf=(0, 0, 0), alpha=255):
    w = d.textlength(txt, font=font)
    f = fill[:3] + (alpha,); s = sf[:3] + (alpha,)
    d.text(((W - w) / 2, y), txt, font=font, fill=f, stroke_width=stroke, stroke_fill=s)

def hook_overlay(layer, tl):
    d = ImageDraw.Draw(layer)
    # SKYDIVE slam on the word (42.58 src -> 0.96 out)
    ts = 1.09
    if tl >= ts:
        p = ease((tl - ts) / 0.22)
        sc = 1.35 - 0.35 * p
        f = ImageFont.truetype(FB, int(190 * sc))
        glow = text_layer(); gd = ImageDraw.Draw(glow)
        w = gd.textlength("SKYDIVE", font=f)
        y = 430 - 95 * sc
        gd.text(((W - w) / 2, y), "SKYDIVE", font=f, fill=(90, 200, 255, int(255 * p)))
        glow = glow.filter(ImageFilter.GaussianBlur(26))
        layer.alpha_composite(glow); layer.alpha_composite(glow)
        d = ImageDraw.Draw(layer)
        d.text(((W - w) / 2, y), "SKYDIVE", font=f, fill=(255, 255, 255, int(255 * p)), stroke_width=3, stroke_fill=(120, 210, 255, int(255 * p)))
        draw_center(d, "INTRODUCING", FONT_SMALL, y - 60, (210, 240, 255), 0, alpha=int(255 * p))
        if False:
            q = 0
            draw_center(d, "real-life JARVIS", FONT_HOOK, 575 + (1 - q) * 20, (255, 214, 64), 9, alpha=int(255 * q))

FONT_COLD = ImageFont.truetype(FB, 104)
def walkin_overlay(layer, tl):
    d = ImageDraw.Draw(layer)
    draw_center(d, "REAL-LIFE JARVIS", FONT_COLD, 260, (255, 255, 255), 12)
    q = ease((tl - 0.25) / 0.2)
    draw_center(d, "IS HERE", FONT_COLD, 380 + (1 - q) * 20, (255, 214, 64), 12, alpha=int(255 * q))
def cold_overlay(layer, which, tl, dur):
    d = ImageDraw.Draw(layer)
    if which == 1:
        draw_center(d, "IT WATCHED ME", FONT_COLD, 860, (255, 255, 255), 12)
        if tl > 0.55:
            q = ease((tl - 0.55) / 0.15)
            draw_center(d, "& DREW ME", FONT_COLD, 975 + (1 - q) * 25, (255, 214, 64), 12, alpha=int(255 * q))
    else:
        draw_center(d, "& CLEANED THIS", FONT_COLD, 230, (255, 255, 255), 12)
        draw_center(d, "IN 1 SECOND", FONT_COLD, 345, (255, 214, 64), 12)

def tag_overlay(d, txt, tl, dur):
    a = int(255 * min(ease(tl / 0.25), ease((dur - tl) / 0.25)))
    w = d.textlength(txt, font=FONT_TAG)
    x = (W - w) / 2; y = 120
    d.rounded_rectangle([x - 30, y - 16, x + w + 30, y + 66], 40, fill=(255, 214, 64, a))
    d.text((x, y), txt, font=FONT_TAG, fill=(10, 10, 10, a))

FONT_CTA = ImageFont.truetype(FB, 92)
FONT_CMT = ImageFont.truetype(FXB, 50)
FONT_CMTN = ImageFont.truetype(FB, 36)
IDEAS = ["Book my flight to Goa", "Reply to all my emails", "Order my dinner"]
_ctabg = {}
def cta_frame(last, tt):
    if "bg" not in _ctabg:
        b = cv2.GaussianBlur(last, (0, 0), 28).astype(np.float32) * 0.38
        _ctabg["bg"] = b
    p = ease(tt / 0.35)
    base = last.astype(np.float32) * (1 - p) + _ctabg["bg"] * p
    layer = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = text_layer(); d = ImageDraw.Draw(ov)
    q = ease((tt - 0.15) / 0.3)
    draw_center(d, "What should it", FONT_CTA, 560 + (1 - q) * 30, (255, 255, 255), 0, alpha=int(255 * q))
    draw_center(d, "do next?", FONT_CTA, 665 + (1 - q) * 30, (255, 214, 64), 0, alpha=int(255 * q))
    # comment card
    c = ease((tt - 0.45) / 0.3)
    if c > 0:
        a = int(255 * c); y0 = 860 + (1 - c) * 60
        x0, x1 = 90, W - 90
        d.rounded_rectangle([x0, y0, x1, y0 + 190], 38, fill=(255, 255, 255, a))
        d.ellipse([x0 + 34, y0 + 40, x0 + 134, y0 + 140], fill=(153, 110, 255, a))
        d.text((x0 + 160, y0 + 34), "you", font=FONT_CMTN, fill=(120, 120, 130, a))
        k = min(len(IDEAS) - 1, int(max(0, tt - 0.75) / 1.15)); lt = max(0, tt - 0.75) - k * 1.15
        txt = IDEAS[k]; n = int(min(1, lt / 0.6) * len(txt))
        shown = txt[:n] + ("|" if int(tt * 3) % 2 == 0 or n < len(txt) else "")
        d.text((x0 + 160, y0 + 86), shown, font=FONT_CMT, fill=(20, 20, 25, a))
        # heart pops when typed
        if n == len(txt):
            hp = ease((lt - 0.6) / 0.15); r = 26 * hp; cx, cy = x1 - 70, y0 + 112
            if r > 1:
                d.ellipse([cx - r, cy - r * 0.9, cx, cy + r * 0.1], fill=(255, 60, 90, a))
                d.ellipse([cx, cy - r * 0.9, cx + r, cy + r * 0.1], fill=(255, 60, 90, a))
                d.polygon([(cx - r, cy - r * 0.3), (cx + r, cy - r * 0.3), (cx, cy + r)], fill=(255, 60, 90, a))
    # bottom line + bouncing arrow
    b = ease((tt - 0.9) / 0.3)
    if b > 0:
        draw_center(d, "COMMENT BELOW", FONT_TAG, 1170, (255, 255, 255), 0, alpha=int(255 * b))
        ay = 1260 + 14 * abs(np.sin(tt * 5)); ax = W / 2
        d.polygon([(ax - 34, ay), (ax + 34, ay), (ax, ay + 38)], fill=(255, 214, 64, int(255 * b)))
    layer.alpha_composite(ov)
    return np.asarray(layer.convert("RGB"))

# ---------------------------------------------------------------- render loop
nfr = int(TOTAL * FPS)
f0, f1 = 0, nfr
if PREVIEW:
    a, b = map(float, PREVIEW.split(":")); f0, f1 = int(a * FPS), min(nfr, int(b * FPS))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        f"{S}/video_only.mp4"], stdin=subprocess.PIPE)

vs = VisState(); cur_seg = None; last = None
for fi in range(f0, f1):
    t = fi / FPS
    seg = None
    for s in segs:
        if s["t0"] <= t < s["t0"] + s["dur"]: seg = s
    if seg is None:  # tail: hold last frame, fade
        img = cta_frame(last, t - T)
        enc.stdin.write(np.ascontiguousarray(img).tobytes()); continue
    tl = t - seg["t0"]
    # pick visual
    acc = 0; vi = None
    for j, (d_, spec) in enumerate(seg["vis"]):
        dd = d_ if d_ is not None else seg["dur"] - acc
        if tl < acc + dd or j == len(seg["vis"]) - 1: vi = (j, spec, acc, dd); break
        acc += dd
    j, spec, tv0, vdur = vi
    key = (id(seg), j)
    if cur_seg != key:
        vs.close(); cur_seg = key
    p = (tl - tv0) / max(vdur, 1e-3)
    CAP_Y[0] = 1390
    if spec["k"] == "face":
        r = vs.reader("f", spec["src"], start_time(spec, seg, tv0))
        fr = r.get(src_time(spec, seg, tl, tv0, vdur))
        canvas = draw_face(spec, fr, p).astype(np.float32)
    elif spec["k"] == "screen" and spec.get("mac"):
        r = vs.reader("s", spec["src"], start_time(spec, seg, tv0))
        fr = r.get(src_time(spec, seg, tl, tv0, vdur))
        canvas = bg_from(fr)
        z0, z1 = spec["mac"]; z = z0 + (z1 - z0) * ease(p)
        lap = laptop_with(draw_screen_panel(spec, fr, p, MAC_SW, MAC_SH))
        lw, lh = int(lap.width * z), int(lap.height * z)
        lap = lap.resize((lw, lh), Image.LANCZOS)
        base = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)[:, :, ::-1]).convert("RGBA")
        base.alpha_composite(lap, ((W - lw) // 2, int(800 - lh * 0.45)))
        canvas = np.asarray(base.convert("RGB"))[:, :, ::-1].astype(np.float32)
    elif spec["k"] == "screen":
        r = vs.reader("s", spec["src"], start_time(spec, seg, tv0))
        fr = r.get(src_time(spec, seg, tl, tv0, vdur))
        canvas = bg_from(fr)
        panel = draw_screen_panel(spec, fr, p)
        ph, pw = panel.shape[:2]
        paste_panel(canvas, panel, (W - pw) // 2, int(810 - ph / 2))
    else:  # split
        top, bot = spec["top"], spec["bot"]
        rt = vs.reader("s", top["src"], start_time(top, seg, tv0))
        rb = vs.reader("f", bot["src"], start_time(bot, seg, tv0))
        frt = rt.get(src_time(top, seg, tl, tv0, vdur)); frb = rb.get(src_time(bot, seg, tl, tv0, vdur))
        sy = spec.get("y", 1010)
        canvas = np.zeros((H, W, 3), np.float32)
        canvas[:] = bg_from(frb if bot["k"] == "screen" else frt)
        ptop = draw_face(top, frt, p, W, sy) if top["k"] == "face" else draw_screen_panel(top, frt, p, W, sy)
        canvas[0:ptop.shape[0], 0:ptop.shape[1]] = ptop
        pb = draw_face(bot, frb, p, W, H - sy) if bot["k"] == "face" else draw_screen_panel(bot, frb, p, W, H - sy)
        canvas[sy:sy + pb.shape[0], :pb.shape[1]] = pb
        canvas[sy - 5:sy + 5, :] = (255, 255, 255)
        CAP_Y[0] = sy - 50
    # quick white flash on cuts between segments
    since = t - seg["t0"]
    img = np.clip(canvas, 0, 255).astype(np.uint8)[:, :, ::-1]
    layer = Image.fromarray(img).convert("RGBA")
    ov = text_layer(); d = ImageDraw.Draw(ov)
    if seg.get("title") == "hook": hook_overlay(ov, tl); d = ImageDraw.Draw(ov)
    if seg.get("title") == "walkin": walkin_overlay(ov, tl); d = ImageDraw.Draw(ov)
    if seg.get("cold"): cold_overlay(ov, seg["cold"], tl, seg["dur"]); d = ImageDraw.Draw(ov)
    if seg.get("tag"): tag_overlay(d, seg["tag"], tl, seg["dur"])
    draw_caption(d, t)
    layer.alpha_composite(ov)
    out = np.asarray(layer.convert("RGB"))
    if since < 0.1 and seg is not segs[0]:  # punch-in on cut
        k = 1 + 0.04 * (1 - since / 0.1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, k)
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    last = out
    enc.stdin.write(np.ascontiguousarray(out).tobytes())
    if fi % 150 == 0: print(f"frame {fi}/{f1}", file=sys.stderr, flush=True)
vs.close(); enc.stdin.close(); enc.wait()

# ---------------------------------------------------------------- audio mix
COLD_END = sum(s["dur"] for s in segs if s.get("cold"))
rng = np.random.default_rng(3)
sfx = np.zeros((int(TOTAL * SR) + SR, 2), np.float32)
def whoosh(at, d=0.45):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    f = np.linspace(0.02, 0.35, n)  # rising one-pole lowpass
    y = np.zeros(n, np.float32); acc = 0
    for i in range(n): acc += f[i] * (x[i] - acc); y[i] = acc
    y *= env * 0.9; i0 = max(0, int(at * SR) - n // 2)
    sfx[i0:i0 + n, 0] += y; sfx[i0:i0 + n, 1] += np.roll(y, 300)
def boom(at):
    tt = np.arange(int(0.9 * SR)) / SR
    y = (np.sin(2 * np.pi * (38 + 70 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 4.5) * 0.9).astype(np.float32)
    i0 = int(at * SR); sfx[i0:i0 + len(y)] += y[:, None]
boom(0.0)
hk = [s for s in segs if s.get("title") == "hook"][0]
boom(hk["t0"] + 1.09)
w = wave.open(f"{S}/sfx.wav", "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
a0, a1 = f0 / FPS, f1 / FPS
v = voice[int(a0 * SR):int(a1 * SR)]
w = wave.open(f"{S}/voice.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
dur = a1 - a0
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/video_only.mp4", "-i", f"{S}/voice.wav",
                "-ss", f"{a0:.3f}", "-i", f"{S}/music.wav", "-ss", f"{a0:.3f}", "-i", f"{S}/sfx.wav", "-filter_complex",
                f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit=2[v][sc];"
                f"[2:a]volume=0.10,afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5,aresample=48000,aformat=channel_layouts=stereo[m0];[m0][sc]sidechaincompress=threshold=0.015:ratio=12:attack=40:release=450[m];"
                f"[3:a]volume=0.55,aresample=48000[x];[v][m][x]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.8:level=disabled[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}",
                "-movflags", "+faststart", OUT], check=True)
print("wrote", OUT, file=sys.stderr)
