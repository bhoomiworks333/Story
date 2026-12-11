import json,re
S="/tmp/claude-0/s/654944413013/scratchpad"
R1="""ho|sakta|hai|jald hi/|Hugging|+ Face|se|AI|model|download|karna/|anonymous|na|rahe./|Agar|aap|developer|ho,/|toh|ye|news|aapke|liye|hai./|America|mein|ek|naya|bill aaya|hai,/|TRACE|Act./|Agar|ye|pass|hua,/|toh|Qwen|ya|DeepSeek|download|karne|se|pehle/|aapko|dena|padega/|apna|naam,|country,|company,/|aur|verified|phone|number./|Aur|sirf|Qwen|nahi./|Inpe|+|bana|har|fine|+-tuned,/|har|quantized|model|bhi/|isme|aa|sakta|hai./|Aur|Hugging|+ Face|pe/|naye|fine|+-tuned|models|mein|se/|69|+%|Qwen|pe|hi|bane|hain./|Aapka|har|download|record|hoga./|Date,|time,/|aur|aapka|IP|address|bhi./|Aur|ye|data/|US|government|ko/|warrant|ya|court|order|pe|mil|sakta|hai./|Model|upload|kiya?/|Toh|government|ID|dena|padega./""".split("|")
R2="""Aur|bill|mein|kahin|nahi|likha|hai/|ki|ye|sirf|American|users|ke|liye|hai./|Matlab|hum|Indian|developers|bhi/|isme|aa|sakte|hain./|Abhi|ye|sirf|bill|hai,/|law|nahi|bana|hai./|Par|direction|clear|hai./|Open|source|free|rahega…/|par|anonymous|nahi./|So,|simple|question/|for|all|the|developers|out|there:/|Ye|safety|ke|liye|sahi|hai…/|ya|open|source|ka|end?/|Comments|mein|bataiye./""".split("|")
cuts=[(1,1.40,40.50,0.0),(2,0.0,21.45,40.50-1.40)]
words=[]
for (ci,a,b,off),R in zip(cuts,[R1,R2]):
    W=json.load(open(f"{S}/tx/L{ci}.json"))["words"]
    if ci==1: W=W[:124]
    assert len(W)==len(R),(ci,len(W),len(R))
    for w,r in zip(W,R):
        s,e=w["s"]-a+off,w["e"]-a+off
        br=r.endswith("/"); r=r.rstrip("/")
        if r.startswith("+"): words[-1]["t"]+=r[1:]; words[-1]["e"]=e; words[-1]["b"]=br; continue
        words.append({"t":r,"s":max(s,off),"e":e,"b":br})
# fix final word of clip1 using isolated pass timing
# group: max 3 words / 18 chars, break after punctuation
phr=[];g=[]
for w in words:
    g.append(w)
    if w["b"]: phr.append(g); g=[]
if g: phr.append(g)
import math
groups=[]
for ph in phr:
    n=max(math.ceil(len(ph)/3), math.ceil(len(" ".join(x["t"] for x in ph))/16))
    n=min(n,len(ph)); base,extra=divmod(len(ph),n); i=0
    for k in range(n):
        m=base+(1 if k<extra else 0); groups.append(ph[i:i+m]); i+=m
# merge 1-word phrase groups into previous group if short
out=[]
for gr in groups:
    if len(gr)==1 and out and len(out[-1])<=2 and len(" ".join(x["t"] for x in out[-1]+gr))<=20 and not re.search(r"[.?]$",out[-1][-1]["t"]): out[-1]=out[-1]+gr
    else: out.append(gr)
groups=out
def ts(t): h=int(t//3600);m=int(t%3600//60);s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,430,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
YEL="&H004DD8FF&"
ev=[]; total=40.50-1.40+21.45
for i,g in enumerate(groups):
    gend=min(groups[i+1][0]["s"] if i+1<len(groups) else total, g[-1]["e"]+0.6)
    for j,w in enumerate(g):
        s=w["s"]; e=g[j+1]["s"] if j+1<len(g) else gend
        txt=" ".join((("{\\c"+YEL+"}"+x["t"]+"{\\c&H00FFFFFF&}") if k==j else x["t"]) for k,x in enumerate(g))
        ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{txt}")
open(f"{S}/cap/captions.ass","w").write(hdr+"\n".join(ev)+"\n")
open(f"{S}/cap/captions.txt","w").write("\n".join(f"{g[0]['s']:6.2f}  "+" ".join(x['t'] for x in g) for g in groups))
print(len(words),"words",len(groups),"groups, total",round(total,2),"s")
