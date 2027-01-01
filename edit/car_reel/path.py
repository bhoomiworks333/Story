import json, numpy as np
R="/tmp/claude-0/s/654944413013/scratchpad/raw2/"
out=json.load(open(R+"faces.json"))
c=np.array([(o["f"][0]+o["f"][2]/2)*4 for o in out])  # 4K px, 10 fps
k=np.exp(-0.5*(np.arange(-15,16)/7.0)**2); k/=k.sum()
cp=np.pad(c,15,mode="edge"); s=np.convolve(cp,k,mode="valid")
CW=1216; s=s-90  # lead room: face sits slightly right, looking left
t30=np.arange(0,42.4,1/30); x=np.interp(t30,np.arange(len(s))/10,s)-CW/2
x=np.clip(x,0,3840-CW); x=(np.round(x/2)*2).astype(int)
with open(R+"crop.cmd","w") as f:
    for t,v in zip(t30,x): f.write(f"{t:.4f} crop x {v};\n")
print("crop x range",x.min(),x.max(),"max step/frame",np.abs(np.diff(x)).max())
json.dump(x.tolist(),open(R+"cropx.json","w"))
