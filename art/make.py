import threading,http.server,functools,base64
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=".")); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.on("pageerror",lambda e:print("ERR",e)); pg.goto(f"http://127.0.0.1:{srv.server_port}/page.html?ep=art"); pg.wait_for_function("window.ready",timeout=60000)
    for k in("avatar","banner"): open(f"art/{k}.png","wb").write(base64.b64decode(pg.evaluate("k=>art(k)",k)))
from PIL import Image
a=Image.open("art/avatar.png").convert("RGB"); a.resize((800,800)).save("art/avatar.png"); c=Image.open("art/banner.png").convert("RGB"); c.save("art/banner.jpg",quality=92)
s=Image.new("RGB",(1200,900)); s.paste(a.resize((420,420)),(0,0)); s.paste(a.resize((98,98)),(450,20)); s.paste(c.resize((800,450)),(0,440)); s.paste(c.crop((507,508,2053,931)).resize((620,170)),(560,200)); s.save("/tmp/art.jpg")
