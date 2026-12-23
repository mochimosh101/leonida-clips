"""Barry's profile picture: cut the Studio render off its magenta backdrop, add sunburst, outline and sparkles.
usage: compose.py render.png out.png      (a render that already has transparency is used as it is)"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
def cutout(im):
    im = im.convert("RGBA")
    if im.getextrema()[3][0] < 255: return im
    r, g, b, _ = im.split()                                   # magenta key: how far red and blue both exceed green
    m = ImageChops.subtract(ImageChops.darker(r, b), g)
    al = m.point(lambda v: max(0, min(255, int((150-v)*2.6))))
    lim = ImageChops.lighter(g, ImageChops.darker(r, b).point(lambda v: 0))
    edge = al.point(lambda v: 255 if v < 255 else 0).filter(ImageFilter.MaxFilter(5))
    rr = Image.composite(ImageChops.darker(r, lim), r, edge); bb = Image.composite(ImageChops.darker(b, lim), b, edge)
    return Image.merge("RGBA", (rr, g, bb, al))              # edges lose the magenta spill
a = cutout(Image.open(sys.argv[1])); N = a.size[0]; S = 2
c = (int(N*.52), int(N*.44))
PAL = {"orange": ((255,140,0),(255,178,10),(255,238,110),(214,52,0),(110,20,0)), "sky": ((20,140,255),(60,176,255),(190,240,255),(8,60,200),(0,20,90))}
BASE, RAY, GLOW, EDGE, SHADOW = PAL[sys.argv[3] if len(sys.argv) > 3 else "orange"]
def blend(x, y, t): return tuple(int(p+(q-p)*t) for p, q in zip(x, y))
bg = Image.new("RGB", (N*S, N*S), BASE); d = ImageDraw.Draw(bg)
cx, cy = c[0]*S, c[1]*S; L = N*S*2; n = 16
for i in range(n):
    a0 = 2*math.pi*(i/n)+.09; a1 = a0+math.pi/n
    d.polygon([(cx,cy),(cx+L*math.cos(a0),cy+L*math.sin(a0)),(cx+L*math.cos(a1),cy+L*math.sin(a1))], fill=RAY)
bg = bg.resize((N,N), Image.LANCZOS)
q = N//4                                                     # glow and vignette at quarter size
g = Image.new("L", (q,q), 0); ImageDraw.Draw(g).ellipse((q*.14,q*.06,q*.9,q*.82), fill=235)
bg.paste(GLOW, (0,0), g.filter(ImageFilter.GaussianBlur(q*.13)).resize((N,N)))
v = Image.new("L", (q,q), 150); ImageDraw.Draw(v).ellipse((-q*.02,-q*.02,q*1.02,q*1.02), fill=0)
bg.paste(EDGE, (0,0), v.filter(ImageFilter.GaussianBlur(q*.1)).resize((N,N)))
al = a.split()[3]
def grow(m, px): return m.filter(ImageFilter.GaussianBlur(px*.6)).point(lambda x: min(255, max(0,(x-22)*9)))
ow = grow(al, N*.016)
sh = Image.new('L',(N,N),0); sh.paste(ow,(0,int(N*.014))); sh = sh.filter(ImageFilter.GaussianBlur(N*.014)).point(lambda x: int(x*.5))
bg.paste(SHADOW, (0,0), sh); bg.paste((255,255,255), (0,0), ow)
bg = bg.convert("RGBA"); bg.alpha_composite(a)
def star(x, y, r, col=(255,255,255)):
    im = Image.new("L", (int(r*8),)*2, 0); k = r*4; p = []
    for i in range(8):
        rr = r*4 if i%2==0 else r*.95; t = math.pi*i/4-math.pi/2; p.append((k+rr*math.cos(t), k+rr*math.sin(t)))
    ImageDraw.Draw(im).polygon(p, fill=255); im = im.resize((int(r*2),)*2, Image.LANCZOS)
    bg.paste(col, (int(x-r), int(y-r)), im)
for x,y,r in [(.12,.36,.045),(.2,.22,.028),(.875,.4,.034)]: star(x*N,y*N,r*N)
bg = bg.convert("RGB"); bg.save(sys.argv[2])
# proof sheet: circle crops at the sizes the apps use
W = Image.new("RGB", (N+420, N), (24,24,28)); W.paste(bg,(0,0)); y = 20
for s in (320,160,88,48,28):
    t = bg.resize((s,s), Image.LANCZOS); m = Image.new("L",(s*4,s*4),0); ImageDraw.Draw(m).ellipse((0,0,s*4-1,s*4-1),fill=255)
    W.paste(t,(N+40,y),m.resize((s,s),Image.LANCZOS)); y += s+16
W.save("proof.png")
