import numpy as np,wave
sr=44100;bpm=118;beat=60/bpm;dur=100
n=int(sr*dur);L=np.zeros(n);R=np.zeros(n)
t=lambda d:np.arange(int(sr*d))/sr
def add(buf,x,at):
    i=int(at*sr)
    if i>=n: return
    j=min(n,i+len(x));buf[i:j]+=x[:j-i]
# chords Am F C G (midi)
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
f=lambda m:440*2**((m-69)/12)
bar=4*beat
nb=int(dur/bar)+1
rng=np.random.default_rng(1)
for b in range(nb):
    ch=prog[b%4];t0=b*bar
    # pad
    tt=t(bar);env=np.minimum(1,tt/0.3)*np.minimum(1,(bar-tt)/0.3)
    pad=sum(np.sin(2*np.pi*f(m)*tt)+0.5*np.sin(2*np.pi*f(m)*1.003*tt+1) for m in ch)*env*0.04
    add(L,pad,t0);add(R,np.roll(pad,200),t0)
    for k in range(8):
        at=t0+k*beat/2
        # pluck arp
        m=ch[k%3]+12+(12 if k in(3,7) else 0)
        tt=t(0.35);p=np.sin(2*np.pi*f(m)*tt)*np.exp(-tt*9)*0.07
        add(L,p*(0.6 if k%2 else 1),at);add(R,p*(1 if k%2 else 0.6),at)
        # bass on 8ths
        if b>=2:
            tt=t(beat/2*0.9);bs=np.tanh(2*np.sin(2*np.pi*f(ch[0]-24)*tt))*np.exp(-tt*4)*0.10
            add(L,bs,at);add(R,bs,at)
        # hats
        if b>=1:
            tt=t(0.05);h=rng.standard_normal(len(tt))*np.exp(-tt*80)*(0.025 if k%2 else 0.012)
            h=np.diff(h,prepend=0);add(L,h,at);add(R,h,at)
    if b>=2:
        for k in range(4):
            at=t0+k*beat;tt=t(0.4)
            kick=np.sin(2*np.pi*(45+90*np.exp(-tt*30))*tt)*np.exp(-tt*7)*0.35
            add(L,kick,at);add(R,kick,at)
            if k in(1,3):
                tt=t(0.2);sn=rng.standard_normal(len(tt))*np.exp(-tt*25)*0.07
                add(L,sn,at);add(R,sn,at)
fade=np.ones(n);fl=int(3*sr);fade[-fl:]=np.linspace(1,0,fl)
st=np.stack([L,R],1)*fade[:,None];st/=np.abs(st).max()*1.1
w=wave.open(f"{__import__('sys').argv[1]}","w");w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr)
w.writeframes((st*32767).astype(np.int16).tobytes())
