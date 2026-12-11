G=${1:-1.0}
R=$(python3 -c "print(round(0.90*1.08*$G,4))"); Gg=$(python3 -c "print(round(1.0*1.08*$G,4))"); B=$(python3 -c "print(round(1.16*1.08*$G,4))")
echo "format=gbrp,colorchannelmixer=rr=$R:gg=$Gg:bb=$B,curves=all='0/0 0.25/0.225 0.5/0.5 0.75/0.77 0.9/0.89 1/0.955',colorbalance=bs=0.012:rh=0.015:gh=0.006,vibrance=intensity=0.10,unsharp=5:5:0.35:5:5:0,format=yuv420p"
