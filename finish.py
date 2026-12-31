"""finish.py <frames dir> <out.mp4>: lens glow, soft corners, fine grain, then sound"""
import sys,glob,subprocess,numpy as np
from PIL import Image,ImageFilter
F=sorted(glob.glob(sys.argv[1]+"/**/f*.png",recursive=True)); ff=glob.glob("/root/homelab/light-people/venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg*")[0]; W,H=1080,1920
y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2))/1.414; V=(1-.42*np.clip(r-.35,0,1)**1.6)[...,None]; G=[np.random.default_rng(i).normal(0,1,(H,W,1)).astype(np.float32)*.0085 for i in range(6)]
p=subprocess.Popen([ff,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i",(sys.argv[3] if len(sys.argv)>3 else "mix.wav"),"-vf","format=yuv420p","-c:v","libx264","-preset","medium","-threads","2","-rc-lookahead","15","-crf","16","-c:a","aac","-b:a","192k","-af","loudnorm=I=-15:TP=-1.5","-ar","48000","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
for i,f in enumerate(F):
    im=Image.open(f).convert("RGB"); s=im.resize((270,480),Image.BILINEAR); a=np.asarray(s,np.float32)/255; hi=np.clip(a-.72,0,1)/.28*a; g=Image.fromarray((np.clip(hi,0,1)*255).astype(np.uint8)); b=sum(np.asarray(g.filter(ImageFilter.GaussianBlur(q)).resize((W,H),Image.BICUBIC),np.float32)/255*k for q,k in((3,.22),(12,.20)))
    a=np.asarray(im.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,45,2)),np.float32)/255; a=1-(1-a)*(1-np.clip(b,0,1)); a=a*V+G[i%6]; p.stdin.write((np.clip(a,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(len(F),"frames",p.returncode)
