#!/bin/bash
# usage: render.sh preview|final OUT
U=/root/.claude/uploads/bd66d9fb-fa92-50c6-b6c9-e546d4744e68; S=/tmp/claude-0/s/654944413013/scratchpad
G1=$(bash $S/grade/chain.sh 1.0); G2=$(bash $S/grade/chain.sh 1.05)
if [ "$1" = preview ]; then POST=",scale=540:960"; ENC="-c:v libx264 -preset veryfast -crf 26"; else POST=""; ENC="-c:v libx264 -preset slow -crf 17 -profile:v high"; fi
ffmpeg -v error -stats -y -i $U/59d8ce5f-1211-1.mp4 -i $U/977c18fb-12111-1.mp4 -filter_complex "\
[0:v]trim=1.40:40.50,setpts=PTS-STARTPTS,$G1[v1];\
[1:v]trim=0:21.45,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,$G2[v2];\
[0:a]atrim=1.40:40.50,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=39.08:d=0.02[a1];\
[1:a]atrim=0:21.45,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[a2];\
[v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a];\
[v]ass=$S/cap/captions.ass$POST,format=yuv420p[vo]" -map "[vo]" -map "[a]" $ENC -r 30 \
 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$2"
