import numpy as np,wave,sys,itertools
def env(f):
    w=wave.open(f);a=np.frombuffer(w.readframes(10**9),np.int16).astype(np.float32)
    # onset envelope at 100Hz
    hop=160;n=len(a)//hop;e=np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1)+1e-6)
    e=np.log(e);d=np.maximum(0,np.diff(e,prepend=e[0]));return (d-d.mean())/(d.std()+1e-9)
D=sys.argv[1]
heads=['n','1215_15-1','1215_16-1','1215_17-1','1215_18-1']
screens=['1215_19-1','1215_110-1','1215_111-1','1215_111-2','1215_112-1']
E={k:env(f"{D}/{k}.wav") for k in heads+screens}
for h in heads:
    for s in screens:
        a,b=E[h],E[s];n=1<<int(np.ceil(np.log2(len(a)+len(b))))
        c=np.fft.irfft(np.fft.rfft(b,n)*np.conj(np.fft.rfft(a,n)),n)
        c=np.concatenate([c[-(len(a)-1):],c[:len(b)]])
        lags=np.arange(-(len(a)-1),len(b))
        ov=np.minimum(len(b),lags+len(a))-np.maximum(0,lags)
        c=np.where(ov>500,c/np.maximum(ov,1),0)
        i=c.argmax();z=(c[i]-c.mean())/c.std()
        print(f"{h:10s} in {s:11s} lag={lags[i]/100:7.2f}s  peak={c[i]:.3f} z={z:.1f}")
