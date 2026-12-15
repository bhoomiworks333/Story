import sys,json,glob,os
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
out=sys.argv[1]
for f in sys.argv[2:]:
    n=os.path.basename(f)[:-4]
    import numpy as np,wave
    a=np.frombuffer(wave.open(f).readframes(10**9),np.int16).astype(np.float32)/32768
    segs,info=m.transcribe(a,word_timestamps=True,vad_filter=True,language="en")
    res=[]
    for s in segs:
        res.append({"s":s.start,"e":s.end,"t":s.text,"w":[(w.start,w.end,w.word) for w in s.words]})
    json.dump({"lang":info.language,"segs":res},open(f"{out}/{n}.json","w"))
    print(n,info.language,flush=True)
    for s in res: print(f"  [{s['s']:.1f}-{s['e']:.1f}]{s['t']}",flush=True)
