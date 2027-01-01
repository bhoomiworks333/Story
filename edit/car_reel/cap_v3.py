import json,re,math
R="/tmp/claude-0/s/654944413013/scratchpad/raw2/"
W=json.load(open(R+"words.json"))
end=[i for i,w in enumerate(W) if w["w"].startswith("people")][0]; W=W[:end+1]
RO="""The|third|thing|that|he|mentioned|was|how|to|regulate|it./|Agar|aap|regulate|nahi|karenge|us|innovation|ko,|AI|ko,/|then|it|may|impact/|or|get|into|wrong|hands,/|jahan|pe|uska|bad|usage|ho|sakta|hai./|And|it|will|obviously,/|again|we|will|get|into|that|thing/|ki|bhai,|uska|galat|use|+|hoke|+/|it|is|causing|wars,|ya|global|tension,/|ya|you|know,|global|politics|mein/|it|is|causing|things,/|cyber|attacks./|You|know,|whatever|scene|we|are|literally/|hum|khud|dekh|rahe|hain|ki/|thode|dino|pehle,|like/|hamari|ERP|server,/|Frappe|ke|server|pe|bhi/|cyber|attack|hua|tha./|So|this|will,/|if|not|regulated|properly,/|theek|hai,/|toh|cheezein|nahi|implement/|sahi|se|ho|payegi,/|and|it|will|cause|suffering/|to|the|people./""".split("|")
assert len(RO)==len(W),(len(RO),len(W))
words=[]
for w,r in zip(W,RO):
    br=r.endswith("/"); r=r.rstrip("/")
    if r.startswith("+"): words[-1]["e"]=w["e"]; words[-1]["b"]=br; continue
    words.append({"t":r,"s":w["s"],"e":w["e"],"b":br})
words=[dict(w,s=max(0.0,round(w["s"]-3.70,3)),e=round(w["e"]-3.70,3)) for w in words if w["s"]>=3.69]
phr=[];g=[]
for w in words:
    g.append(w)
    if w["b"]: phr.append(g); g=[]
if g: phr.append(g)
groups=[]
for ph in phr:
    if len(ph)>8:
        h=(len(ph)+1)//2; groups+= [ph[:h],ph[h:]]
    else: groups.append(ph)
def lines(g):
    t=[x["t"] for x in g]; L=len(" ".join(t))
    if L<=18: return [list(range(len(t)))]
    best=min(range(1,len(t)),key=lambda k:abs(len(" ".join(t[:k]))-len(" ".join(t[k:]))))
    return [list(range(best)),list(range(best,len(t)))]
TOTAL=38.7
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,4,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
YEL="&H004DD8FF&"; ev=[]
for i,g in enumerate(groups):
    gend=min(groups[i+1][0]["s"] if i+1<len(groups) else TOTAL, g[-1]["e"]+0.6)
    for j,w in enumerate(g):
        e=g[j+1]["s"] if j+1<len(g) else gend
        txt="\\N".join(" ".join((("{\\c"+YEL+"}"+g[k]["t"]+"{\\c&H00FFFFFF&}") if k==j else g[k]["t"]) for k in ln) for ln in lines(g))
        ev.append(f"Dialogue: 0,{ts(w['s'])},{ts(e)},Cap,,0,0,0,,{{\\pos(540,1500)}}{txt}")
open(R+"captions_v3.ass","w").write(hdr+"\n".join(ev)+"\n")
print(len(words),"words",len(groups),"cards;", " | ".join(" ".join(x["t"] for x in g) for g in groups))
