from PIL import Image, ImageDraw
import numpy as np
exec(open("/tmp/claude-0/s/654944413013/scratchpad/broll/cards.py").read().split("for n,(f,x,y,w,h)")[0])
im=Image.open(D+"5.jpg").convert("RGB"); a=np.asarray(im.convert("L")).astype(int)
def gaps(y0,y1,x0,x1):
    col=(a[y0:y1,x0:x1]<120).any(0); g=[];run=0
    for i,c in enumerate(col):
        if not c: run+=1
        else:
            if run>=4: g.append(x0+i-run//2)
            run=0
    return g
# find text row bands in title area
rows=(a[180:235,30:1100]<120).any(1); print("".join("#" if r else "." for r in rows))
words=[]
for (y0,y1) in [(185,209),(208,232)]:
    col=(a[y0+2:y1-2,28:1100]<120).any(0); xs=np.where(col)[0]
    st=xs[0]; prev=xs[0]
    for x in xs[1:]:
        if x-prev>=7: words.append(im.crop((28+st-1,y0,28+prev+2,y1))); st=x
        prev=x
    words.append(im.crop((28+st-1,y0,28+prev+2,y1)))
SP=7; lines=[[]]; w=0; idx=[]
for wd in words:
    if lines[-1] and w+SP+wd.width>520: lines.append([]); w=0
    idx.append((len(lines)-1,len(lines[-1]))); lines[-1].append(wd); w+=wd.width+(SP if w else 0)
segs=[]
for ln in lines:
    L=Image.new("RGB",(sum(x.width for x in ln)+SP*(len(ln)-1),24),(233,234,236)); xx=0
    for x in ln: L.paste(x,(xx,0)); xx+=x.width+SP
    segs.append(L)
print(len(words),[s.size for s in segs])
logo=im.crop((25,15,300,48)); la=np.asarray(logo).copy(); la[(la.min(2)>215)]=(233,234,236); logo=Image.fromarray(la)
sc=1.85
parts=[logo.resize((int(logo.width*1.5),int(logo.height*1.5)),Image.LANCZOS)]+[s.resize((int(s.width*sc),int(s.height*sc)),Image.LANCZOS) for s in segs]
W=max(p.width for p in parts)+80; H=sum(p.height for p in parts)+40*2+14*len(parts)+20
bg=Image.new("RGB",(W,H),(233,234,236)); y=40
for i,p in enumerate(parts):
    bg.paste(p,(40,y)); y+=p.height+(30 if i==0 else 8)
bg=bg.crop((0,0,W,y+40))
print(card(bg,"F_congress"))
# highlight words 10,11 (registration information)
ys=[40]; 
for i,p_ in enumerate(parts): ys.append(ys[-1]+p_.height+(30 if i==0 else 8))
def box(k):
    li,wi=idx[k]; ln=lines[li]; x=sum(q.width+SP for q in ln[:wi]); return (40+x*sc, ys[li+1], 40+(x+ln[wi].width)*sc, ys[li+1]+24*sc)
b0,b1=box(10),box(11)
hl=np.asarray(bg).astype(float); x0,y0,x1,y1=[int(v) for v in (b0[0]-6,b0[1]+2,b1[2]+6,b1[3]-2)]
hl[y0:y1,x0:x1]*=np.array([255,216,77])/255; Image.fromarray(hl.astype("uint8")).save(O+"F_hl_src.png")
print(card(Image.fromarray(hl.astype("uint8")),"F_congress_hl"))
