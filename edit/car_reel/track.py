import subprocess, numpy as np, json, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
R="/tmp/claude-0/s/654944413013/scratchpad/raw2/"
det=vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(base_options=mpt.BaseOptions(model_asset_path="/tmp/claude-0/s/654944413013/scratchpad/models/face.tflite"),min_detection_confidence=0.3))
W,H=960,540
p=subprocess.Popen(["ffmpeg","-v","error","-i",R+"IMG_4783.MOV","-t","42.4","-vf","fps=10,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=rgb24,scale=960:540","-f","rawvideo","-"],stdout=subprocess.PIPE)
out=[];i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.frombuffer(b,np.uint8).reshape(H,W,3).copy())
    fs=[(d.bounding_box.origin_x,d.bounding_box.origin_y,d.bounding_box.width,d.bounding_box.height,d.categories[0].score) for d in det.detect(img).detections]
    spk=[f for f in fs if f[0]+f[2]/2>W*0.55]
    best=max(spk,key=lambda f:f[2]*f[3]) if spk else None
    out.append({"t":round(i/10,2),"f":best,"n":len(fs)}); i+=1
json.dump(out,open(R+"faces.json","w"))
hit=sum(1 for o in out if o["f"]); print(len(out),"frames, speaker face found in",hit)
xs=[o["f"][0]+o["f"][2]/2 for o in out if o["f"]]; ws=[o["f"][2] for o in out if o["f"]]
print("center x range %.0f-%.0f (of 960), face width %.0f-%.0f"%(min(xs),max(xs),min(ws),max(ws)))
