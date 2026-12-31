"""draw.py sheet out.jpg t,t | draw.py frames outdir   (12 drawings a second, like hand-drawn cartoons)"""
import sys,base64,io,os
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":300,"height":300}); pg.on("pageerror",lambda e:print("ERR",e)); pg.goto("file:///root/homelab/thumb-post/bus/cast.html")
    g=lambda t:Image.open(io.BytesIO(base64.b64decode(pg.evaluate("t=>{draw(t);return cv.toDataURL('image/png').split(',')[1]}",t))))
    if sys.argv[1]=="sheet":
        T=[float(x) for x in sys.argv[3].split(",")]; S=Image.new("RGB",(1800,900*len(T)),(96,84,90))
        for i,t in enumerate(T): im=g(t).resize((1800,900)); S.paste(im,(0,i*900),im)
        S.save(sys.argv[2],quality=88)
    else:
        os.makedirs(sys.argv[2],exist_ok=True)
        for f in range(16*12): g(f/12).quantize(255,method=Image.Quantize.FASTOCTREE).save(f"{sys.argv[2]}/c{f:04d}.png",optimize=True)
    b.close()
