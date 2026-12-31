import numpy as np, json
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
a=np.fromfile("/tmp/claude-0/s/654944413013/scratchpad/raw2/a.raw",dtype=np.float32)
segs,info=m.transcribe(a,word_timestamps=True,language="hi",initial_prompt="Hinglish conversation about AI, developers, startup, business.")
W=[];out=[]
for s in segs:
    out.append(f"[{s.start:5.1f}-{s.end:5.1f}] {s.text}")
    W+= [{"w":w.word.strip(),"s":round(w.start,2),"e":round(w.end,2)} for w in s.words]
json.dump(W,open("/tmp/claude-0/s/654944413013/scratchpad/raw2/words.json","w"),ensure_ascii=False)
print("\n".join(out))
