"""Code-drawn art for the Roblox channel "Spawn Point": Barry the NPC (a blocky shopkeeper), the channel
avatar and the banner. No AI imagery, so the YouTube AI label stays off.

  python channel-art/roblox_art.py   ->  assets/barry.png, channel-art/roblox/avatar.png, channel-art/roblox/banner.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "channel-art", "roblox")
SKIN, SKIN_D = (247, 205, 160), (214, 168, 122)
APRON, APRON_D = (46, 125, 220), (30, 92, 170)
SHIRT = (238, 238, 238)
INK = (32, 28, 30)
ACCENT = (255, 196, 0)
BG1, BG2 = (20, 24, 38), (44, 54, 92)


def font(size):
    for f in ("~/.fonts/Montserrat-Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        f = os.path.expanduser(f)
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def block(d, box, fill, shade, r=0):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, r, fill=fill, outline=INK, width=max(4, (x1 - x0) // 40))
    h = (y1 - y0) // 6
    d.rectangle((x0 + 6, y1 - h, x1 - 6, y1 - 6), fill=shade)


def barry(size=512) -> Image.Image:
    """Head and shoulders of Barry, cut from the same 3D-toy figure the videos use (skits/draw.py)."""
    import sys
    sys.path.insert(0, ROOT)
    from skits import draw
    full = draw.character("barry", "smug", 0, arm_l=6, arm_r=6, look=0.3)
    crop = full.crop((40, 60, 600, 620))
    return crop.resize((size, size), Image.LANCZOS)


def gradient(w, h):
    g = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(BG1, BG2)))
    # faint baseplate studs
    for y in range(0, h, 80):
        for x in range(40 if (y // 80) % 2 else 0, w, 80):
            d.ellipse((x + 28, y + 28, x + 52, y + 52), outline=(58, 66, 104), width=2)
    return g


def main():
    os.makedirs(OUT, exist_ok=True)
    b = barry(512)
    b.save(os.path.join(ROOT, "assets", "barry.png"))

    av = gradient(800, 800).convert("RGBA")
    av.alpha_composite(barry(700), (50, 100))
    av.convert("RGB").save(os.path.join(OUT, "avatar.png"))

    bn = gradient(2560, 1440).convert("RGBA")
    bn.alpha_composite(barry(520), (720, 470))                                    # inside the 1546x423 safe area
    d = ImageDraw.Draw(bn)
    d.text((1300, 640), "SPAWN POINT", font=font(130), fill=(255, 255, 255), anchor="lm")
    d.text((1306, 770), "Roblox moments and Barry's Shop skits", font=font(46), fill=ACCENT, anchor="lm")
    bn.convert("RGB").save(os.path.join(OUT, "banner.png"))
    print("saved assets/barry.png and channel-art/roblox/avatar.png, banner.png")


if __name__ == "__main__":
    main()
