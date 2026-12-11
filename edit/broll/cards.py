from PIL import Image, ImageDraw, ImageFilter, ImageFont
D="/tmp/claude-0/-home-user-Story/bd66d9fb-fa92-50c6-b6c9-e546d4744e68/images/"
O="/tmp/claude-0/s/654944413013/scratchpad/broll/"
C={ # name: (file, x,y,w,h)
 "A_hf_model":("4.jpg",55,90,1020,225),
 "K_tweet_kyc":("7.jpg",130,185,590,125),
 "B_headline":("1.jpg",15,0,770,470),
 "C_tweet_trace":("7.jpg",130,325,590,210),
 "D_qwen":("3.jpg",60,95,560,100),
 "E_deepseek":("2.jpg",60,95,560,100),
 "F_congress":("5.jpg",15,10,1100,240),
 "I_chart":("6.jpg",205,285,710,200),
 "H_release":("9.jpg",488,293,213,320),
 "G_tracker":("5.jpg",40,295,800,140),
}
def card(img,name,maxw=960,maxh=640,pad=40,r=26):
    s=min(maxw/img.width,maxh/img.height); img=img.resize((round(img.width*s),round(img.height*s)),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",img.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,img.width-1,img.height-1],r,fill=255); img.putalpha(m)
    W,H=img.width+2*pad,img.height+2*pad
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sm=Image.new("L",(W,H),0)
    ImageDraw.Draw(sm).rounded_rectangle([pad,pad+10,pad+img.width,pad+img.height+10],r,fill=150); sm=sm.filter(ImageFilter.GaussianBlur(18))
    sh.putalpha(sm); sh.alpha_composite(img,(pad,pad)); sh.save(O+name+".png"); return sh.size
for n,(f,x,y,w,h) in C.items():
    print(n,card(Image.open(D+f).convert("RGB").crop((x,y,x+w,y+h)),n))
# generated download log card, 4 states
mono=ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",40) if __import__("os").path.exists("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf") else None
import subprocess
fp=lambda q: subprocess.run(["fc-match","-f","%{file}",q],capture_output=True,text=True).stdout
mono=ImageFont.truetype(fp("JetBrains Mono:bold"),38); head=ImageFont.truetype(fp("Inter:extrabold"),40)
rows=[("model","Qwen/Qwen4-35B-A3B"),("date","2026-12-11"),("time","14:32:07 IST"),("ip","203.0.113.42")]
for k in range(1,5):
    im=Image.new("RGB",(880,420),(17,20,28)); d=ImageDraw.Draw(im)
    d.text((44,36),"DOWNLOAD LOG",font=head,fill=(255,216,77)); d.ellipse((800,48,824,72),fill=(235,64,52))
    for i,(a,b) in enumerate(rows[:k]):
        y=120+i*70; d.text((44,y),a,font=mono,fill=(140,150,170)); d.text((250,y),b,font=mono,fill=(240,240,240))
    print("log",k,card(im,f"L_log{k}"))
