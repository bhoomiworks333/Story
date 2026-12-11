import subprocess,json,re
S="/tmp/claude-0/s/654944413013/scratchpad"; U="/root/.claude/uploads/bd66d9fb-fa92-50c6-b6c9-e546d4744e68"
PEAK={"whoosh_short":.361,"whoosh_mid":.658,"pop":0,"tick":0,"hit_short":.022,"riser":1.751}
EV=[(1.00,"whoosh_mid",.38),(3.12,"whoosh_short",.30),(6.56,"whoosh_short",.28),(9.28,"whoosh_mid",.35),(11.24,"hit_short",.40),(13.30,"pop",.35),(14.20,"pop",.35),
    (15.88,"whoosh_short",.28),(17.26,"tick",.40),(47.74,"whoosh_short",.30),(54.90,"riser",.28),(54.90,"hit_short",.40)]
inp=["-i",f"{U}/59d8ce5f-1211-1.mp4","-i",f"{U}/977c18fb-12111-1.mp4"]
fc=["[0:a]atrim=0:40.50,asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02,afade=t=out:st=40.48:d=0.02[a1]",
    "[1:a]atrim=0:21.45,asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02[a2]","[a1][a2]concat=n=2:v=0:a=1[voice]"]
labs=["[voice]"]
for i,(t,n,v) in enumerate(EV):
    inp+=["-i",f"{S}/sfx/{n}.wav"]; ms=int(max(0,t-PEAK[n])*1000)
    fc.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{i}]"); labs.append(f"[s{i}]")
fc.append("".join(labs)+f"amix=inputs={len(labs)}:normalize=0:duration=first[mix]")
base=["ffmpeg","-v","info","-y",*inp]
r=subprocess.run(base+["-filter_complex",";".join(fc)+";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]","-map","[o]","-f","null","-"],capture_output=True,text=True)
m=json.loads(re.findall(r"\{[^{}]*\}",r.stderr)[-1]); print("measured",m["input_i"],m["input_tp"])
ln=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(base[:2]+["error","-y",*inp,"-filter_complex",";".join(fc)+f";[mix]{ln},aresample=48000[o]","-map","[o]","-c:a","pcm_s16le",f"{S}/mix.wav"],check=True)
