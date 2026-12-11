import subprocess,sys
S="/tmp/claude-0/s/654944413013/scratchpad"; U="/root/.claude/uploads/bd66d9fb-fa92-50c6-b6c9-e546d4744e68"
mode,out=sys.argv[1],sys.argv[2]
G1=subprocess.run(["bash",f"{S}/grade/chain.sh","1.0"],capture_output=True,text=True).stdout.strip()
G2=subprocess.run(["bash",f"{S}/grade/chain.sh","1.05"],capture_output=True,text=True).stdout.strip()
CARDS=[("A_hf_model",1.72,5.10,1,1),("K_tweet_kyc",5.16,7.80,1,1),("B_headline",7.88,9.80,1,1),("C_tweet_trace",9.84,11.80,1,1),
("D_qwen",11.90,12.80,1,1),("E_deepseek",12.80,14.40,1,1),("F_congress",14.48,15.86,1,0),("F_congress_hl",15.86,18.60,0,1),
("H_release",39.10,45.70,1,1),("G_tracker",46.34,49.10,1,1)]
inp=["-i",f"{U}/59d8ce5f-1211-1.mp4","-i",f"{U}/977c18fb-12111-1.mp4"]
fc=[f"[0:v]trim=1.40:40.50,setpts=PTS-STARTPTS,{G1}[v1]",
f"[1:v]trim=0:21.45,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,{G2}[v2]",
"[0:a]atrim=1.40:40.50,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=39.08:d=0.02[a1]",
"[1:a]atrim=0:21.45,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[a2]",
"[v1][a1][v2][a2]concat=n=2:v=1:a=1[b0][a]"]
last="b0"
for i,(n,s,e,fi,fo) in enumerate(CARDS):
    d=e-s; inp+=["-loop","1","-framerate","30","-t",f"{d:.2f}","-i",f"{S}/broll/{n}.png"]
    f=f"[{i+2}:v]format=rgba"+(",fade=t=in:st=0:d=0.15:alpha=1" if fi else "")+(f",fade=t=out:st={d-0.12:.2f}:d=0.12:alpha=1" if fo else "")+f",setpts=PTS+{s}/TB[c{i}]"
    ydrop=f"-30*max(0\\,1-(t-{s})/0.18)" if fi else ""
    fc+= [f, f"[{last}][c{i}]overlay=x=(W-w)/2:y=90{ydrop}:eof_action=pass:enable='between(t,{s},{e})'[b{i+1}]"]
    last=f"b{i+1}"
post=",scale=540:960" if mode=="preview" else ""
fc.append(f"[{last}]ass={S}/cap/captions.ass{post},format=yuv420p[vo]")
enc=["-c:v","libx264","-preset","veryfast","-crf","26"] if mode=="preview" else ["-c:v","libx264","-preset","slow","-crf","17","-profile:v","high"]
cmd=["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[vo]","-map","[a]",*enc,"-r","30",
"-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart",out]
subprocess.run(cmd,check=True)
