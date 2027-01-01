import json, numpy as np, subprocess, re, math
R="/tmp/claude-0/s/654944413013/scratchpad/raw2/"; A="/tmp/claude-0/s/654944413013/scratchpad/anim/"; SFX="/tmp/claude-0/s/654944413013/scratchpad/sfx/"
SEG=[(3.70,9.24),(10.40,14.40),(17.51,25.36),(27.44,42.40)]
ZOOM=[False,True,False,True]
OUT0=np.cumsum([0]+[b-a for a,b in SEG]); TOTAL=round(float(OUT0[-1]),3)
PAN=[("p0",0.00,2.90),("p1",6.00,3.10),("p2",11.56,4.50),("p3",16.60,7.10)]
SPLIT=[(s,s+d) for _,s,d in PAN]
def insplit(t): return any(a<=t<b for a,b in SPLIT)
def o2s(t):
    for i,(a,b) in enumerate(SEG):
        if t<OUT0[i+1] or i==3: return i, a+(t-OUT0[i])
# ---- face path, smoothed within each segment
F=json.load(open(R+"faces.json")); ft=np.array([o["t"] for o in F])
fx=np.array([(o["f"][0]+o["f"][2]/2)*4 for o in F]); fy=np.array([(o["f"][1]+o["f"][3]/2)*4 for o in F])
k=np.exp(-0.5*(np.arange(-15,16)/7.0)**2); k/=k.sum()
def smooth(v):
    p=np.pad(v,15,mode="edge"); return np.convolve(p,k,mode="valid")
SM=[]
for a,b in SEG:
    m=(ft>=a-0.05)&(ft<=b+0.05); SM.append((ft[m],smooth(fx[m]),smooth(fy[m])))
ev=lambda v,lo,hi:int(round(min(max(v,lo),hi)/2)*2)
cmds=[]; n=int(round(TOTAL*30))
for i in range(n):
    t=i/30; si,s=o2s(t); tt,xx,yy=SM[si]; cx=np.interp(s,tt,xx)-90; cy=np.interp(s,tt,yy)
    ax=ev(cx-608,0,3840-1216)
    bw,bh=1126,2000; bx=ev(cx-bw/2,0,3840-bw); by=ev(cy-bh*0.40,0,2160-bh)
    hx=ev(cx+90-810,0,3840-1620); hy=ev(cy-1440*0.64,0,2160-1440)
    cmds.append(f"{t:.4f} crop@a x {ax}, crop@b x {bx}, crop@b y {by}, crop@h x {hx}, crop@h y {hy};")
open(R+"crop_v4.cmd","w").write("\n".join(cmds)+"\n")
first=cmds[0]
# ---- captions
W=json.load(open(R+"words.json")); exec(open(R+"cap.py").read().split("assert")[0].split("W=json.load")[1].join(["W=json.load",""]) if False else "")
src=open(R+"cap.py").read(); RO=re.search(r'RO="""(.*?)"""',src,re.S).group(1).split("|")
W=W[:len(RO)]
words=[]
for w,r in zip(W,RO):
    br=r.endswith("/"); r=r.rstrip("/")
    if r.startswith("+"): words[-1]["e"]=w["e"]; words[-1]["b"]=br; continue
    words.append({"t":r,"s":w["s"],"e":w["e"],"b":br})
kept=[]
for w in words:
    for i,(a,b) in enumerate(SEG):
        if (a-0.15 if i>0 else a-0.01)<=w["s"]<b and w["e"]>a+0.05:
            kept.append(dict(w,s=max(0,w["s"]-a+OUT0[i]),e=min(b,w["e"])-a+OUT0[i])); break
kept[0]["t"]=kept[0]["t"].capitalize()
for w in kept:
    if w["t"]=="uska" and w is kept[[x["t"] for x in kept].index("uska")]: pass
phr=[];g=[]
for w in kept:
    g.append(w)
    if w["b"]: phr.append(g); g=[]
if g: phr.append(g)
groups=[]
for ph in phr:
    if len(ph)>8: h=(len(ph)+1)//2; groups+=[ph[:h],ph[h:]]
    else: groups.append(ph)
def lines(g):
    t=[x["t"] for x in g]
    if len(" ".join(t))<=18: return [list(range(len(t)))]
    b=min(range(1,len(t)),key=lambda k:abs(len(" ".join(t[:k]))-len(" ".join(t[k:])))); return [list(range(b)),list(range(b,len(t)))]
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
YEL="&H004DD8FF&"; E=[]
for i,g in enumerate(groups):
    gend=min(groups[i+1][0]["s"] if i+1<len(groups) else TOTAL, g[-1]["e"]+0.6)
    for j,w in enumerate(g):
        s=0.0 if (i==0 and j==0) else w["s"]; e=g[j+1]["s"] if j+1<len(g) else gend
        y=960 if insplit(s) else 1500
        txt="\\N".join(" ".join((("{\\c"+YEL+"}"+g[k]["t"]+"{\\c&H00FFFFFF&}") if k==j else g[k]["t"]) for k in ln) for ln in lines(g))
        E.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{y})}}{txt}")
full=[]; prev=0
for a,b in SPLIT:
    if a-prev>=2: full.append((prev,a))
    prev=b
if TOTAL-prev>=2: full.append((prev,TOTAL))
for a,b in full: E.append(f"Dialogue: 0,{ts(a+0.1)},{ts(b-0.05)},Tag,,0,0,0,,{{\\pos(540,250)\\fad(200,150)}}🚗 Car conversation")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,4,5,60,60,0,1
Style: Tag,Inter SemiBold,40,&H00FFFFFF,&H00FFFFFF,&H80000000,&H80000000,0,0,0,0,100,100,0,0,3,14,0,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(R+"captions_v4.ass","w").write(hdr+"\n".join(E)+"\n")
print("TOTAL",TOTAL,"cards:"," | ".join(" ".join(x["t"] for x in g) for g in groups))
print("full-frame label windows",full)
# ---- audio: segments with 12ms fades, SFX, loudnorm 2-pass
PEAK={"whoosh_short":.361,"pop":0,"hit_short":.022}
SX=[(0.0,"whoosh_short",.0),(6.00,"whoosh_short",.22),(11.56,"whoosh_short",.22),(12.01,"pop",.25),(12.81,"pop",.25),(14.21,"pop",.25),(16.62,"hit_short",.30),(20.45,"whoosh_short",.20)]
SX=[x for x in SX if x[2]>0]
inp=["-i",R+"IMG_4783.MOV"]; fc=[]
for i,(a,b) in enumerate(SEG):
    fc.append(f"[0:1]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.012:.3f}:d=0.012[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(4))+"concat=n=4:v=0:a=1,aresample=48000,aformat=channel_layouts=stereo[voice]")
labs=["[voice]"]
for j,(t,nm,v) in enumerate(SX):
    inp+=["-i",SFX+nm+".wav"]; ms=int(max(0,t-PEAK[nm])*1000)
    fc.append(f"[{j+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[x{j}]"); labs.append(f"[x{j}]")
fc.append("".join(labs)+f"amix=inputs={len(labs)}:normalize=0:duration=first,afade=t=out:st={TOTAL-0.15:.2f}:d=0.15[mix]")
base=["ffmpeg","-v","info","-y",*inp]
r=subprocess.run(base+["-filter_complex",";".join(fc)+";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]","-map","[o]","-f","null","-"],capture_output=True,text=True)
m=json.loads(re.findall(r"\{[^{}]*\}",r.stderr)[-1])
ln=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc)+f";[mix]{ln},aresample=48000[o]","-map","[o]","-c:a","pcm_s16le",R+"mix_v4.wav"],check=True)
# ---- video
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=gbrp"
LOOK="curves=all='0/0 0.25/0.23 0.5/0.5 0.75/0.765 1/0.985',colorbalance=rh=0.012:gh=0.004,vibrance=intensity=0.08,colorbalance=rm=-0.05:bm=0.035:rh=-0.025:bh=0.012,huesaturation=saturation=-0.22:colors=r+y:strength=1"
sel="+".join(f"between(t,{a},{b-0.001})" for a,b in SEG)
ax0,bx0,by0,hx0,hy0=[int(v) for v in re.findall(r" (\d+)",first.split(" ",1)[1])]
vin=["-i",R+"IMG_4783.MOV","-i",R+"mix_v4.wav"]
vf=[f"[0:v]fps=30,select='{sel}',setpts=N/(30*TB),{TM},{LOOK},split=3[ga][gb][gh]",
    f"[ga]sendcmd=f={R}crop_v4.cmd,crop@a=1216:2160:{ax0}:0,scale=1080:1920:flags=lanczos[fa]",
    f"[gb]crop@b=1126:2000:{bx0}:{by0},scale=1080:1920:flags=lanczos[fb]",
    f"[gh]crop@h=1620:1440:{hx0}:{hy0},scale=1080:960:flags=lanczos[fh]"]
zw="+".join(f"between(t,{OUT0[i]},{OUT0[i+1]})" for i in range(4) if ZOOM[i])
vf.append(f"[fa][fb]overlay=0:0:enable='{zw}'[z]")
sw="+".join(f"between(t,{a},{b})" for a,b in SPLIT)
vf.append(f"[z][fh]overlay=0:960:enable='{sw}'[c0]")
last="c0"
for i,(p,s,d) in enumerate(PAN):
    vin+=["-framerate","30","-i",A+p+"/f%04d.png"]
    vf.append(f"[{i+2}:v]setpts=PTS+{s}/TB[pp{i}]"); vf.append(f"[{last}][pp{i}]overlay=0:0:eof_action=pass:enable='between(t,{s},{s+d})'[c{i+1}]"); last=f"c{i+1}"
vf.append(f"[{last}]ass={R}captions_v4.ass,format=yuv420p[v]")
cmd=["ffmpeg","-v","error","-y",*vin,"-filter_complex",";".join(vf),"-map","[v]","-map","1:a","-t",str(TOTAL),"-c:v","libx264","-preset","slow","-crf","17","-profile:v","high",
 "-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart","/home/user/Story/final/car_ai_regulation_reel_v4.mp4"]
open(R+"v4_cmd.txt","w").write(" ".join(cmd))
subprocess.run(cmd,check=True)
