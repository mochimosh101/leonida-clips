"""Code-drawn blocky cartoon world for the Roblox skit series ("Barry's Shop").

Everything is drawn by code with Pillow: the cast, the sets and the speech bubbles. No game assets, logos or
AI imagery are used, so every frame is ours and the YouTube AI label stays off.
"""
import math
import os
import subprocess
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
INK = (28, 26, 30)
FLOOR_Y = 1640            # feet line on most sets
SLOTS = [250, 540, 830]   # x positions on stage


@lru_cache(maxsize=None)
def font(size: int, weight: str = "ExtraBold"):
    cands = [os.path.expanduser(f"~/.fonts/Montserrat-{weight}.ttf"),
             f"/usr/share/fonts/truetype/montserrat/Montserrat-{weight}.ttf",
             f"/usr/share/fonts/opentype/montserrat/Montserrat-{weight}.otf"]
    try:
        cands.append(subprocess.run(["fc-match", "-f", "%{file}", f"Montserrat:style={weight}"],
                                    capture_output=True, text=True, timeout=5).stdout.strip())
    except Exception:  # noqa: BLE001
        pass
    cands.append("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    for f in cands:
        if f and os.path.exists(f) and ("ontserrat" in f or "DejaVu" in f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


# ---------- the cast ----------
# skin, shirt, pants, hair, extra
CAST = {
    "barry": dict(name="Barry_the_NPC", skin=(247, 205, 160), shirt=(238, 238, 238), pants=(70, 70, 82),
                  hair=(110, 78, 50), apron=(46, 125, 220), glasses=True, moustache=True),
    "kevin": dict(name="kevin2013", skin=(245, 205, 48), shirt=(30, 110, 220), pants=(70, 170, 60),
                  hair=None, bald=True),
    "slayer": dict(name="xX_SLAYER_Xx", skin=(214, 160, 120), shirt=(26, 26, 32), pants=(26, 26, 32),
                   hair=(20, 20, 24), shades=True, hood=(40, 40, 50)),
    "mia": dict(name="MiaTradez", skin=(240, 196, 170), shirt=(255, 120, 180), pants=(90, 60, 140),
                hair=(255, 90, 160), long_hair=True),
}
NAME_COLORS = {"barry": (46, 125, 220), "kevin": (245, 180, 0), "slayer": (220, 40, 40), "mia": (255, 90, 160)}


def _box(d, xy, fill, w=6, r=10):
    d.rounded_rectangle(xy, r, fill=fill, outline=INK, width=w)


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def _grad_rect(w: int, h: int, color, r: int, top=1.12, bottom=0.86) -> Image.Image:
    """Rounded rectangle with a soft top-lit vertical gradient (plastic toy look)."""
    g = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        gd.line((0, y, w, y), fill=_shade(color, top + (bottom - top) * t) + (255,))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    g.putalpha(m)
    return g


def cuboid(im: Image.Image, x0, y0, x1, y1, color, depth=0.22, r=14, ink=6, shine=True):
    """A 3D block seen slightly from the right and above: lit front, darker side, bright top."""
    d = ImageDraw.Draw(im)
    w, h = int(x1 - x0), int(y1 - y0)
    dx = int(w * depth)
    dy = int(dx * 0.55)
    side = [(x1 - r * 0.3, y0 + r * 0.3), (x1 + dx, y0 - dy + r * 0.3), (x1 + dx, y1 - dy - r * 0.3), (x1 - r * 0.3, y1 - r * 0.3)]
    top = [(x0 + r * 0.3, y0 + 1), (x0 + dx + r * 0.3, y0 - dy), (x1 + dx - r * 0.2, y0 - dy), (x1 - r * 0.2, y0 + 1)]
    d.polygon(side, fill=_shade(color, 0.68), outline=INK, width=ink)
    d.polygon(top, fill=_shade(color, 1.25), outline=INK, width=ink)
    im.alpha_composite(_grad_rect(w, h, color, r), (int(x0), int(y0)))
    d.rounded_rectangle((x0, y0, x1, y1), r, outline=INK, width=ink)
    if shine:
        d.rounded_rectangle((x0 + w * 0.1, y0 + h * 0.07, x0 + w * 0.38, y0 + h * 0.07 + max(8, h * 0.05)),
                            6, fill=_shade(color, 1.35))


def _face(d, cx, cy, s, expr, mouth, c, blink=False, look=0.0):
    """Eyes, brows and mouth on a head centred at (cx, cy), head size s. mouth: 0 closed .. 3 wide open."""
    ex = s * 0.2
    ey = cy - s * 0.05
    if c.get("shades"):
        d.rounded_rectangle((cx - s * 0.38, ey - s * 0.11, cx + s * 0.38, ey + s * 0.11), 12, fill=INK)
        d.polygon([(cx - s * 0.3, ey - s * 0.07), (cx - s * 0.18, ey - s * 0.07), (cx - s * 0.26, ey + s * 0.05)],
                  fill=(110, 110, 140))
        if expr == "angry":
            d.line((cx - s * 0.36, ey - s * 0.2, cx - s * 0.08, ey - s * 0.12), fill=INK, width=9)
            d.line((cx + s * 0.36, ey - s * 0.2, cx + s * 0.08, ey - s * 0.12), fill=INK, width=9)
    else:
        er = s * 0.085 * (1.35 if expr == "shocked" else 1.0)
        for sx in (-1, 1):
            x = cx + sx * ex
            if blink or expr == "happy":
                if expr == "happy":
                    d.arc((x - er * 1.2, ey - er * 0.6, x + er * 1.2, ey + er * 1.6), 200, 340, fill=INK, width=8)
                else:
                    d.line((x - er, ey, x + er, ey), fill=INK, width=8)
            else:
                d.ellipse((x - er, ey - er * 1.15, x + er, ey + er * 1.15), fill="white", outline=INK, width=5)
                pr = er * (0.45 if expr == "shocked" else 0.62)
                px = x + look * er * 0.35
                d.ellipse((px - pr, ey - pr, px + pr, ey + pr), fill=(40, 34, 40))
                d.ellipse((px - pr * 0.15 - pr * 0.45, ey - pr * 0.75, px - pr * 0.15, ey - pr * 0.3), fill="white")
                if expr in ("smug",):   # heavy lids
                    d.rectangle((x - er - 2, ey - er * 1.2, x + er + 2, ey - er * 0.2), fill=c["skin"])
                    d.line((x - er, ey - er * 0.2, x + er, ey - er * 0.2), fill=INK, width=6)
                if expr == "sad":
                    d.ellipse((x + sx * er * 0.2 - 7, ey + er * 1.2, x + sx * er * 0.2 + 7, ey + er * 1.2 + 22), fill=(110, 180, 255))
            by = ey - s * 0.19
            tilt = {"angry": (14, -10), "sad": (-10, 10), "shocked": (-16, -16), "smug": ((-8, -8) if sx < 0 else (4, 4))}.get(expr, (0, 0))
            d.line((x - sx * s * 0.11, by + tilt[0] * 0.6, x + sx * s * 0.07, by + tilt[1] * 0.6),
                   fill=c.get("hair") or INK, width=10)
        if c.get("glasses"):
            for sx in (-1, 1):
                x = cx + sx * ex
                d.rounded_rectangle((x - s * 0.13, ey - s * 0.11, x + s * 0.13, ey + s * 0.11), 6, outline=INK, width=6)
            d.line((cx - ex + s * 0.13, ey, cx + ex - s * 0.13, ey), fill=INK, width=6)
    # cheeks
    for sx in (-1, 1):
        d.ellipse((cx + sx * s * 0.3 - 16, cy + s * 0.1 - 8, cx + sx * s * 0.3 + 16, cy + s * 0.1 + 8),
                  fill=_shade(c["skin"], 0.9))
    my = cy + s * 0.24
    if c.get("moustache"):
        d.polygon([(cx - s * 0.25, my - s * 0.08), (cx, my - s * 0.13), (cx + s * 0.25, my - s * 0.08),
                   (cx + s * 0.19, my - s * 0.01), (cx, my - s * 0.05), (cx - s * 0.19, my - s * 0.01)],
                  fill=c["hair"], outline=INK)
    mw = s * 0.15
    if mouth > 0:
        h = s * (0.04 + 0.045 * mouth)
        w2 = mw * (0.75 + 0.1 * mouth)
        d.rounded_rectangle((cx - w2, my - h * 0.25, cx + w2, my + h), int(min(h, w2) * 0.6), fill=(110, 26, 40),
                            outline=INK, width=5)
        if mouth >= 2:
            d.rectangle((cx - w2 * 0.6, my - h * 0.25 + 4, cx + w2 * 0.6, my - h * 0.25 + 12), fill="white")
            d.ellipse((cx - w2 * 0.45, my + h * 0.4, cx + w2 * 0.45, my + h * 0.95), fill=(230, 90, 110))
    elif expr in ("happy", "smug"):
        if expr == "smug":
            d.arc((cx - mw, my - s * 0.1, cx + mw * 1.2, my + s * 0.06), 20, 120, fill=INK, width=8)
        else:
            d.chord((cx - mw, my - s * 0.08, cx + mw, my + s * 0.1), 0, 180, fill=(110, 26, 40), outline=INK, width=6)
    elif expr in ("sad", "angry"):
        d.arc((cx - mw, my, cx + mw, my + s * 0.14), 200, 340, fill=INK, width=8)
    elif expr == "shocked":
        d.ellipse((cx - mw * 0.45, my - 6, cx + mw * 0.45, my + s * 0.13), fill=(110, 26, 40), outline=INK, width=5)
    else:
        d.line((cx - mw * 0.7, my + 4, cx + mw * 0.7, my + 2), fill=INK, width=8)


def _limb(color, color2, w, h, split=0.68):
    """An arm or leg as a 3D block (shirt/skin or pants/shoe) on a square layer whose centre is the pivot,
    so it can rotate any amount without being clipped."""
    n = 2 * h + 2 * w
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    x0, y0 = n // 2 - w // 2, n // 2 - 12
    cuboid(im, x0, y0, x0 + w, y0 + int(h * split), color, r=10, ink=5, shine=False)
    cuboid(im, x0, y0 + int(h * split) - 6, x0 + w, y0 + h, color2, r=10, ink=5, shine=False)
    return im, (n // 2, n // 2)


@lru_cache(maxsize=512)
def _limb_rot(color, color2, w, h, split, ang):
    li, piv = _limb(color, color2, w, h, split)
    return li.rotate(ang, center=piv, resample=Image.BICUBIC), piv


@lru_cache(maxsize=16)
def _torso(cid: str) -> Image.Image:
    c = CAST[cid]
    im = Image.new("RGBA", (320, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, ty0, ty1 = 140, 50, 270
    cuboid(im, cx - 94, ty0, cx + 94, ty1, c["shirt"], r=16)
    if c.get("apron"):
        cuboid(im, cx - 66, ty0 + 34, cx + 66, ty1 - 6, c["apron"], depth=0.0, r=10, ink=5)
        d.rounded_rectangle((cx + 12, ty0 + 62, cx + 54, ty0 + 88), 6, fill=(255, 196, 0), outline=INK, width=4)
        d.text((cx + 33, ty0 + 75), "B", font=font(22), fill=INK, anchor="mm")
    if c.get("hood"):
        d.polygon([(cx - 56, ty0 + 6), (cx + 56, ty0 + 6), (cx, ty0 + 74)], fill=_shade(c["hood"], 1.3), outline=INK)
        d.line((cx - 20, ty0 + 40, cx - 24, ty0 + 120), fill=(200, 200, 210), width=5)
        d.line((cx + 20, ty0 + 40, cx + 24, ty0 + 120), fill=(200, 200, 210), width=5)
    if cid == "kevin":
        d.rounded_rectangle((cx - 40, ty0 + 60, cx + 40, ty0 + 110), 8, fill=(255, 255, 255), outline=INK, width=4)
        d.text((cx, ty0 + 85), ":)", font=font(30), fill=INK, anchor="mm")
    if cid == "mia":
        d.text((cx, ty0 + 90), "$", font=font(70), fill=(255, 230, 120), anchor="mm", stroke_width=4, stroke_fill=INK)
    return im


@lru_cache(maxsize=1024)
def _head(cid, expr, mouth, blink, look, tilt):
    c = CAST[cid]
    s = 220
    hl = Image.new("RGBA", (s + 160, s + 160), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hx, hy = 70, 80
    hcx = hx + s // 2
    cuboid(hl, hcx - 36, hy + s - 20, hcx + 36, hy + s + 26, c["skin"], r=6, ink=5, shine=False)   # neck
    if c.get("long_hair"):
        cuboid(hl, hx - 22, hy + 10, hx + s + 22, hy + s + 46, c["hair"], r=30)
    cuboid(hl, hx, hy, hx + s, hy + s, c["skin"], r=46, depth=0.16)
    if c.get("hair") and not c.get("hood"):
        hd.rounded_rectangle((hx - 4, hy - 10, hx + s + 4, hy + 52), 26, fill=c["hair"], outline=INK, width=6)
        hd.polygon([(hx + 20, hy + 50), (hx + 70, hy + 50), (hx + 40, hy + 76)], fill=c["hair"], outline=INK)
        hd.rounded_rectangle((hx + s * 0.15, hy - 2, hx + s * 0.45, hy + 12), 6, fill=_shade(c["hair"], 1.4))
    if c.get("long_hair"):
        hd.rounded_rectangle((hx - 6, hy - 12, hx + s + 6, hy + 56), 28, fill=c["hair"], outline=INK, width=6)
        hd.ellipse((hx + s - 30, hy - 30, hx + s + 20, hy + 20), fill=(255, 230, 120), outline=INK, width=5)  # bow
    if c.get("hood"):
        hd.arc((hx - 22, hy - 26, hx + s + 22, hy + s + 34), 175, 365, fill=c["hood"], width=34)
        hd.arc((hx - 22, hy - 26, hx + s + 22, hy + s + 34), 175, 365, fill=INK, width=5)
    if c.get("bald"):
        hd.ellipse((hx + 26, hy + 14, hx + 74, hy + 40), fill=_shade(c["skin"], 1.3))
    _face(hd, hcx, hy + s / 2 + 10, s, expr, mouth, c, blink=blink, look=look)
    if tilt:
        hl = hl.rotate(tilt, center=(hcx, hy + s), resample=Image.BICUBIC)
    return hl, hcx, hy, s


def character(cid: str, expr: str = "neutral", mouth: int = 0, arm_l: float = 0, arm_r: float = 0,
              leg: float = 0, head_tilt: float = 0, head_dy: float = 0, blink: bool = False, look: float = 0.0,
              scale: float = 1.0, mouth_open: bool | None = None) -> Image.Image:
    """One blocky 3D-toy character on a transparent layer, feet at the bottom centre.

    Arms/legs swing in degrees (positive arm = raised forward/out), head tilts in degrees.
    Parts are cached by (rounded) pose, so whole videos render quickly."""
    if mouth_open is not None:
        mouth = 2 if mouth_open else 0
    q = lambda v, k: int(round(v / k) * k)
    c = CAST[cid]
    lw, lh = 640, 820
    im = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = lw // 2 - 10
    d.ellipse((cx - 130, lh - 34, cx + 150, lh - 4), fill=(0, 0, 0, 70))
    legc2 = _shade(c["pants"], 0.55)
    for sx, ang in ((-1, leg), (1, -leg)):
        li, piv = _limb_rot(c["pants"], legc2, 82, 210, 0.8, q(ang, 3))
        im.alpha_composite(li, (cx + sx * 44 - piv[0], lh - 226 - piv[1]))
    ty0 = lh - 236 - 220
    li, piv = _limb_rot(c["shirt"], c["skin"], 74, 220, 0.68, q(-arm_l, 3))
    im.alpha_composite(li, (cx - 132 - piv[0], ty0 + 6 - piv[1]))
    im.alpha_composite(_torso(cid), (cx - 140, ty0 - 50))
    li, piv = _limb_rot(c["shirt"], c["skin"], 74, 220, 0.68, q(arm_r, 3))
    im.alpha_composite(li, (cx + 132 - piv[0], ty0 + 6 - piv[1]))
    hl, hcx, hy, s = _head(cid, expr, int(mouth), bool(blink), round(look, 1), q(head_tilt, 2))
    im.alpha_composite(hl, (cx - hcx, int(ty0 - s - 14 - hy + head_dy)))
    if scale != 1.0:
        im = im.resize((int(lw * scale), int(lh * scale)), Image.BILINEAR)
    return im


def name_tag(img: Image.Image, cid: str, x: int, y_top: int):
    d = ImageDraw.Draw(img)
    f = font(34, "Bold") if font(34, "Bold") else font(34)
    t = CAST[cid]["name"]
    w = d.textlength(t, font=f)
    d.text((x - w / 2 + 2, y_top + 2), t, font=f, fill=(0, 0, 0))
    d.text((x - w / 2, y_top), t, font=f, fill=(255, 255, 255))


# ---------- sets ----------

def _sky(d, top, bottom):
    for y in range(0, H, 6):
        t = y / H
        d.rectangle((0, y, W, y + 6), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))


def _baseplate(d, y0, color=(92, 168, 72)):
    d.rectangle((0, y0, W, H), fill=color)
    dark = tuple(max(0, c - 22) for c in color)
    for yy in range(y0 + 20, H, 70):
        for xx in range(20 + ((yy // 70) % 2) * 35, W, 70):
            d.ellipse((xx, yy, xx + 34, yy + 20), outline=dark, width=4)


@lru_cache(maxsize=None)
def backdrop(scene: str) -> Image.Image:
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    if scene == "shop":
        d.rectangle((0, 0, W, H), fill=(196, 150, 102))
        for y in range(0, FLOOR_Y, 90):            # plank wall
            d.line((0, y, W, y), fill=(160, 118, 76), width=6)
        for i, x in enumerate(range(80, W - 80, 240)):    # shelves with goods
            d.rectangle((x, 300, x + 200, 320), fill=(120, 84, 50), outline=INK, width=4)
            d.rectangle((x, 520, x + 200, 540), fill=(120, 84, 50), outline=INK, width=4)
            for j in range(3):
                col = [(230, 60, 60), (60, 160, 230), (250, 200, 40), (120, 200, 80)][(i + j) % 4]
                d.rounded_rectangle((x + 14 + j * 62, 230, x + 60 + j * 62, 300), 8, fill=col, outline=INK, width=4)
                d.ellipse((x + 18 + j * 62, 460, x + 58 + j * 62, 520), fill=col[::-1], outline=INK, width=4)
        d.rounded_rectangle((300, 90, 780, 190), 16, fill=(46, 125, 220), outline=INK, width=8)
        t = "BARRY'S SHOP"
        d.text((540, 140), t, font=font(64), fill="white", anchor="mm")
        _box(d, (40, FLOOR_Y - 330, 1040, FLOOR_Y - 230), (150, 100, 60), w=8, r=6)   # counter behind the cast
        d.rectangle((40, FLOOR_Y - 330, 1040, FLOOR_Y - 300), fill=(176, 124, 80), outline=INK, width=6)
        d.rectangle((0, FLOOR_Y - 230, W, H), fill=(140, 98, 60))
        for x in range(0, W, 120):
            d.line((x, FLOOR_Y - 230, x, H), fill=(118, 80, 48), width=5)
    elif scene == "obby":
        _sky(d, (110, 180, 255), (200, 230, 255))
        for cx, cy in ((180, 250), (760, 180), (900, 420)):
            d.ellipse((cx - 110, cy - 40, cx + 110, cy + 40), fill="white")
            d.ellipse((cx - 60, cy - 80, cx + 70, cy + 20), fill="white")
        d.rectangle((0, 1760, W, H), fill=(255, 90, 20))   # lava
        for x in range(0, W, 90):
            d.ellipse((x, 1740, x + 70, 1785), fill=(255, 170, 40))
        for x0, x1, col in ((20, 520, (240, 70, 70)), (580, 1060, (70, 160, 240))):
            _box(d, (x0, FLOOR_Y, x1, FLOOR_Y + 70), col, w=8, r=6)
        _box(d, (460, 1180, 620, 1230), (250, 200, 40), w=6, r=6)
        _box(d, (380, 880, 540, 930), (120, 200, 80), w=6, r=6)
    elif scene == "spawn":
        _sky(d, (120, 190, 255), (210, 235, 255))
        _baseplate(d, FLOOR_Y - 10)
        _box(d, (380, FLOOR_Y - 30, 700, FLOOR_Y + 10), (150, 150, 160), w=6, r=6)
        for i in range(8):
            d.rectangle((390 + i * 38, FLOOR_Y - 24, 410 + i * 38, FLOOR_Y + 4), fill=(80, 80, 90) if i % 2 else (230, 230, 235))
        for x, h in ((70, 380), (930, 520)):
            _box(d, (x - 50, FLOOR_Y - h, x + 50, FLOOR_Y), (170, 120, 80), w=6, r=4)
            d.ellipse((x - 140, FLOOR_Y - h - 170, x + 140, FLOOR_Y - h + 60), fill=(70, 160, 60), outline=INK, width=6)
    elif scene == "trade":
        _sky(d, (255, 190, 140), (255, 230, 200))
        _baseplate(d, FLOOR_Y - 10, (200, 200, 205))
        for x, col in ((40, (230, 70, 70)), (720, (70, 140, 230))):
            _box(d, (x, 700, x + 320, 1020), (190, 140, 90), w=6, r=4)
            for i in range(5):
                d.rectangle((x + i * 64, 640, x + i * 64 + 64, 700), fill=col if i % 2 else (245, 245, 245), outline=INK, width=4)
        d.rounded_rectangle((330, 120, 750, 220), 16, fill=(255, 196, 0), outline=INK, width=8)
        d.text((540, 170), "TRADING PLAZA", font=font(54), fill=INK, anchor="mm")
    else:  # void / default
        _sky(d, (40, 44, 70), (90, 100, 150))
        _baseplate(d, FLOOR_Y - 10, (110, 110, 130))
    return im


def foreground(scene: str, img: Image.Image):
    """Things drawn in front of the cast (none for now: the counter hid the characters)."""
    if False:
        d = ImageDraw.Draw(img)
        _box(d, (600, 1290, 1080, FLOOR_Y + 40), (150, 100, 60), w=8, r=6)
        d.rectangle((600, 1290, 1080, 1330), fill=(176, 124, 80), outline=INK, width=6)


# ---------- bubbles, banners ----------

def wrap(text: str, f, max_w: int, d) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bubble(img: Image.Image, text: str, x: int, y_bottom: int, spoken: int, color=(46, 125, 220)):
    """Speech bubble ending above (x, y_bottom); the first `spoken` words are already said (highlighted)."""
    d = ImageDraw.Draw(img)
    f = font(54)
    lines = wrap(text.upper(), f, 760, d)
    lh = 70
    bw = max(d.textlength(l, font=f) for l in lines) + 70
    bh = lh * len(lines) + 46
    bx = min(max(x - bw / 2, 30), W - 30 - bw)
    by = y_bottom - bh - 40
    d.polygon([(x - 26, by + bh - 6), (x + 26, by + bh - 6), (x, by + bh + 40)], fill="white", outline=INK)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 30, fill="white", outline=INK, width=7)
    d.rectangle((x - 22, by + bh - 10, x + 22, by + bh), fill="white")
    k = 0
    for i, l in enumerate(lines):
        lx = bx + (bw - d.textlength(l, font=f)) / 2
        for w in l.split():
            col = color if k < spoken else INK
            d.text((lx, by + 26 + i * lh), w, font=f, fill=col)
            lx += d.textlength(w + " ", font=f)
            k += 1


def banner(img: Image.Image, text: str, part: int | None, alpha: float = 1.0):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(76)
    lines = wrap(text.upper(), f, 900, d)
    y = 150
    for l in lines:
        w = d.textlength(l, font=f)
        d.rounded_rectangle((540 - w / 2 - 28, y - 10, 540 + w / 2 + 28, y + 88), 14, fill=(46, 125, 220))
        d.text((540 - w / 2, y), l, font=f, fill="white")
        y += 104
    if part:
        t = f"PART {part}"
        fp = font(44)
        w = d.textlength(t, font=fp)
        d.rounded_rectangle((540 - w / 2 - 22, 70, 540 + w / 2 + 22, 132), 12, fill=(255, 196, 0), outline=INK, width=5)
        d.text((540 - w / 2, 76), t, font=fp, fill=INK)
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(layer, (0, 0), layer)


def pop_text(img: Image.Image, text: str, x: int, y: int, t: float):
    """Comic word (BONK!, WHOOSH) that pops in and fades."""
    if t < 0 or t > 0.9:
        return
    s = min(1.0, t / 0.12)
    f = font(int(90 * (0.6 + 0.4 * s)))
    d = ImageDraw.Draw(img)
    d.text((x, y - t * 60), text, font=f, fill=(255, 196, 0), anchor="mm", stroke_width=8, stroke_fill=INK)
