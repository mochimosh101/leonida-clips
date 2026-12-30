"""render.py <ep> still t1,t2,... out.jpg | render.py <ep> frames K M outdir [fps]"""
import sys,threading,http.server,functools,base64,io,os
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.abspath(__file__)); ep,mode=sys.argv[1:3]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":400,"height":400}); pg.on("pageerror",lambda e:print("ERR",e)); pg.on("console",lambda m:print("LOG",m.text))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/page.html?ep={ep}"); pg.wait_for_function("window.ready",timeout=60000)
    g=lambda t,q=.93:base64.b64decode(pg.evaluate("([t,q])=>{draw(t);return cv.toDataURL('image/jpeg',q).split(',')[1]}",[t,q]))
    if mode=="still":
        from PIL import Image,ImageDraw
        ts=[float(x) for x in sys.argv[3].split(",")]; cols=int(os.environ.get("COLS","5")); w=int(os.environ.get("TW","360")); h=w*16//9
        sheet=Image.new("RGB",(cols*w,-(-len(ts)//cols)*h))
        for i,t in enumerate(ts):
            im=Image.open(io.BytesIO(g(t))).resize((w,h)); ImageDraw.Draw(im).text((8,8),f"{t:.2f}",fill=(255,255,0)); sheet.paste(im,(i%cols*w,i//cols*h))
        sheet.save(sys.argv[4],quality=88)
    else:
        K,M,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; fps=int(sys.argv[6]) if len(sys.argv)>6 else 30; os.makedirs(out,exist_ok=True)
        n=int(pg.evaluate("DUR")*fps)
        for f in range(K,n,M): open(f"{out}/{f:05d}.jpg","wb").write(g(f/fps,.95))
    b.close()
