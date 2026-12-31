"""comp.py frames_dir song out.mp4 : puts the shots together. One place wipes over the last in square blocks, like the world itself"""
import sys,os,json,subprocess,numpy as np
from PIL import Image
import importlib.util
d,song,out=sys.argv[1:4]; C=json.load(open('cut.json')); LAP=C['lap']; H,W=1920,1080; END=C['end']; rng=np.random.default_rng(5); q=60; gy,gx=H//q,W//q
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',song,'-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(END/24),out],stdin=subprocess.PIPE)
def im(nm,f): return np.asarray(Image.open(f'{d}/{nm}_{f:04d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
S=C['shots']
for F in range(END):
    i=max(k for k,s in enumerate(S) if s[1]<=F); nm,a,b,how,src,off=S[i]; x=im(src,F-a+off)
    if how=='wipe' and F-a<LAP:
        t=(F-a+1)/(LAP+1); o=im(S[i-1][4],F-S[i-1][1]+S[i-1][5]); r=np.random.default_rng(i).random((gy,gx)); k=(1-(np.arange(gx)+.5)/gx)[None]*.62+r*.38      # from the right edge to the left
        g=np.clip((t*1.12-k)/.10,0,1); big=np.zeros((H,W),np.float32); edge=np.zeros((H,W),np.float32)
        for y in range(gy):
            for z in range(gx):
                v=g[y,z]
                if v<=0: continue
                h=int(q*v/2+.5); cy,cx=y*q+q//2,z*q+q//2; big[cy-h:cy+h,cx-h:cx+h]=1
                if v<1: edge[cy-h:cy+h,cx-h:cx+h]=.35*(1-v)
        x=o*(1-big[...,None])+x*big[...,None]; x=x+edge[...,None]*np.array([255,205,140],np.float32)
    p.stdin.write(np.clip(x,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
