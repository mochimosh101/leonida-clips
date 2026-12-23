"""Barry's YouTube banner, 2560x1440; text and face sit in YouTube's 1546x423 all-devices safe area.
usage: banner.py render.png out.png [proof.png]    (render.png is barry_studio.py's transparent output)"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 2560, 1440; SX, SY, SW, SH = 507, 508, 1546, 424; S = 2
F = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"
cx, cy = 830, 700
bg = Image.new("RGB", (W*S, H*S), (255,140,0)); d = ImageDraw.Draw(bg); n = 22
for i in range(n):
    a0 = 2*math.pi*i/n+.06; a1 = a0+math.pi/n; L = 9000
    d.polygon([(cx*S,cy*S),(cx*S+L*math.cos(a0),cy*S+L*math.sin(a0)),(cx*S+L*math.cos(a1),cy*S+L*math.sin(a1))], fill=(255,178,10))
bg = bg.resize((W,H), Image.LANCZOS)
def soft(box, v, blur):
    m = Image.new("L", (W//4,H//4), 0); ImageDraw.Draw(m).ellipse([p//4 for p in box], fill=v); return m.filter(ImageFilter.GaussianBlur(blur//4)).resize((W,H))
bg.paste((255,238,110), (0,0), soft((cx-520,cy-480,cx+520,cy+480), 235, 200))
bg.paste((225,70,0), (0,0), soft((-500,-250,W+500,H+250), 255, 260).point(lambda v: int((255-v)*.75)))
bg = bg.convert("RGBA")
def grow(m, px): return m.filter(ImageFilter.GaussianBlur(px*.6)).point(lambda x: min(255, max(0,(x-22)*9)))
def sticker(im, px, sh, white=(255,255,255), dark=(110,20,0)):
    al = im.split()[3]; o = grow(al, px); s = Image.new("L", im.size, 0); s.paste(o, (0, sh))
    s = s.filter(ImageFilter.GaussianBlur(sh)).point(lambda x: int(x*.5))
    bg.paste(dark, (0,0), s); bg.paste(white, (0,0), o); bg.alpha_composite(im)
# Barry
a = Image.open(sys.argv[1]).convert("RGBA"); k = .41; b = a.resize((int(a.width*k),)*2, Image.LANCZOS)
top = b.getbbox()[1]; lay = Image.new("RGBA", (W,H)); lay.paste(b, (500, 522-top)); sticker(lay, 10, 10)
# shop counter hides where the portrait ends (only TVs see this part)
d = ImageDraw.Draw(bg); y0 = 1040
d.rectangle((0,y0,W,H), fill=(150,88,44))
for x in range(-60, W, 236):
    d.rounded_rectangle((x,y0+96,x+212,H+40), 18, fill=(172,104,54), outline=(118,64,30), width=6)
d.rectangle((0,y0,W,y0+62), fill=(214,140,76)); d.rectangle((0,y0,W,y0+12), fill=(240,174,104)); d.rectangle((0,y0+62,W,y0+80), fill=(112,60,28))
# title
def text(t, x, y, size, fill, stroke, w):
    f = ImageFont.truetype(F, size); im = Image.new("RGBA", (W,H)); q = ImageDraw.Draw(im)
    q.text((x,y), t, font=f, fill=stroke, stroke_width=w, stroke_fill=stroke, anchor="ls"); q.text((x,y), t, font=f, fill=fill, anchor="ls")
    s = Image.new("L", (W,H), 0); s.paste(im.split()[3], (0,10)); bg.paste((90,20,0), (0,0), s.filter(ImageFilter.GaussianBlur(4)))
    bg.alpha_composite(im); return q.textbbox((x,y), t, font=f, stroke_width=w, anchor="ls")
G = (12,96,48)
print(text("SPAWN POINT", 1100, 735, 122, (255,255,255), G, 13))
f2 = ImageFont.truetype(F, 47); t = "Roblox stories, skits & clips"; w = f2.getlength(t)
d = ImageDraw.Draw(bg); d.rounded_rectangle((1102,786,1102+w+56,866), 20, fill=(255,214,24), outline=G, width=7)
d.text((1130,827), t, font=f2, fill=(28,22,18), anchor="lm")
def star(x, y, r):
    im = Image.new("L", (r*8,)*2, 0); p = []
    for i in range(8):
        rr = r*4 if i%2==0 else r*.95; an = math.pi*i/4-math.pi/2; p.append((r*4+rr*math.cos(an), r*4+rr*math.sin(an)))
    ImageDraw.Draw(im).polygon(p, fill=255); bg.paste((255,255,255), (x-r,y-r), im.resize((r*2,)*2, Image.LANCZOS))
for x,y,r in [(560,600,28),(1120,585,20),(1950,575,26),(300,650,34),(2260,830,38),(400,300,40),(1500,260,34),(2150,330,44)]: star(x,y,r)
bg = bg.convert("RGB"); bg.save(sys.argv[2])
if len(sys.argv) > 3:
    P = Image.new("RGB", (1280, 1240), (24,24,28)); P.paste(bg.resize((1280,720), Image.LANCZOS), (0,0))
    P.paste(bg.crop((0,SY,W,SY+SH)).resize((1280,212), Image.LANCZOS), (0,745))
    P.paste(bg.crop((SX,SY,SX+SW,SY+SH)).resize((800,219), Image.LANCZOS), (240,985)); P.save(sys.argv[3])
