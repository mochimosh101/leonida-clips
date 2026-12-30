"""Stream layout: Rica's webcam on top (1/4 of the screen), her Desk Trader screen below (3/4).

Episode JSON is the same as render.py plus optional:
  "layout": "stream",
  "cam_video": "path/to/rica-cam.mp4",   # realistic talking-head clip (AI host); placeholder if missing
  "tiles": [{"label": "TODAY", "value": 43.37, "fmt": "money"}, ...],
  "log": [{"time": "07:11", "sym": "QQQ 669P", "pnl": 244}, ...]
"""
import math
import os
import subprocess

from PIL import Image, ImageDraw

from ricotrader import render as R
from ricotrader.render import (CYAN, FPS, GREEN, H, PINK, RED, W, WHITE, YELLOW, font, glow_rect, money, vgrad)

CAM_H = 480                     # 1080x480 = exactly 1/4 of 1080x1920
APP_BG = (11, 13, 22)
APP_PANEL = (20, 23, 36)
APP_LINE = (40, 44, 64)
MUTED = (140, 146, 170)


def cam_frames(path, n, work):
    """Decode the webcam clip to 1080x480 frames (scaled + center-cropped), looping if short."""
    if not path or not os.path.exists(path):
        return None
    raw = os.path.join(work, "cam.rgb")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", path, "-frames:v", str(n),
                    "-vf", f"fps={FPS},scale={W}:-2:force_original_aspect_ratio=increase,crop={W}:{CAM_H}",
                    "-f", "rawvideo", "-pix_fmt", "rgb24", raw], check=True)
    return raw


DEFAULT_CLIPS = {
    "calm": "ricotrader/clips/talk-calm.mp4",
    "deep": "ricotrader/clips/talk-calm.mp4",
    "hype": "ricotrader/clips/talk-hype.mp4",
    "pain": "ricotrader/clips/pain.mp4",                                               # wince, facepalm, laughs it off
    "ugh": {"file": "ricotrader/clips/walkaway-grok.mp4", "from": 25.6, "to": 29.0},   # hands-on-head shock (reactions)
    "watch": "ricotrader/clips/watch.mp4",
    "wow": {"file": "ricotrader/clips/walkaway-grok.mp4", "from": 3.0, "to": 6.6},   # the big cheer
}


class MoodCam:
    """Realistic Rica: plays the real webcam clip that matches the mood, ping-ponged so it never jumps.
    A reaction face (e.g. 'wow' on a fill) cuts to its own clip from the start, like a live reaction."""

    def __init__(self, cfg, work):
        self.clips, self.dir = {}, os.path.join(work, "moodcam")
        cache = {}
        for mood, c in cfg.items():
            c = {"file": c} if isinstance(c, str) else c
            if not os.path.exists(c["file"]):
                continue
            key = (c["file"], c.get("from", 0), c.get("to"))
            if key not in cache:
                out = os.path.join(self.dir, str(len(cache)))
                os.makedirs(out, exist_ok=True)
                args = ["ffmpeg", "-y", "-v", "error", "-ss", str(c.get("from", 0)), "-i", c["file"]]
                if c.get("to"):
                    args += ["-t", str(c["to"] - c.get("from", 0))]
                sh = int(W * 9 / 16) // 2 * 2
                args += ["-vf", f"fps={FPS},scale={W}:{sh}:flags=lanczos,crop={W}:{CAM_H}:0:0,"
                         "unsharp=5:5:0.5", "-q:v", "2", os.path.join(out, "%05d.jpg")]
                subprocess.run(args, check=True)
                cache[key] = (out, len(os.listdir(out)))
            self.clips[mood] = cache[key]
        self.ok = bool(self.clips) and "calm" in self.clips

    def say_frame(self, key, path, since):
        """Frame from a scene's own speaking clip, in sync with its audio (holds the last frame after)."""
        if key not in self.clips:
            out = os.path.join(self.dir, f"say{key}")
            os.makedirs(out, exist_ok=True)
            sh = int(W * 9 / 16) // 2 * 2
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                            f"fps={FPS},scale={W}:{sh}:flags=lanczos,crop={W}:{CAM_H}:0:0,"
                            "unsharp=5:5:0.5", "-q:v", "2", os.path.join(out, "%05d.jpg")], check=True)
            self.clips[key] = (out, len(os.listdir(out)))
        out, n = self.clips[key]
        i = min(n - 1, max(0, int(since * FPS)))
        return Image.open(os.path.join(out, f"{i + 1:05d}.jpg")).convert("RGBA")

    def frame(self, mood, since, once=False):
        out, n = self.clips.get(mood) or self.clips["calm"]
        k = int(since * FPS)
        if once:
            i = min(k, n - 1)
        else:
            i = k % max(1, 2 * n - 2)
            i = i if i < n else 2 * n - 2 - i
        return Image.open(os.path.join(out, f"{i + 1:05d}.jpg")).convert("RGBA")


SKIN_F = (236, 186, 150)
SKIN_FD = (206, 150, 116)
HAIR_F = (40, 22, 36)
HOODIE = (112, 52, 176)
RICA_W, RICA_H, SS = 600, 480, 2
_rica_cache = {}
_room = []


def rica(mouth, mood, blink):
    """Cartoon Rica (head and shoulders), drawn at 2x and scaled down. Cached per pose."""
    key = (mouth, mood, blink)
    if key in _rica_cache:
        return _rica_cache[key]
    im = Image.new("RGBA", (RICA_W * SS, RICA_H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def E(x0, y0, x1, y1, **kw):
        d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], **kw)

    def Rr(x0, y0, x1, y1, r=0, **kw):
        d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, **kw)

    def P(pts, **kw):
        d.polygon([(x * SS, y * SS) for x, y in pts], **kw)

    def L(pts, w, **kw):
        d.line([(x * SS, y * SS) for x, y in pts], width=int(w * SS), joint="curve", **kw)

    def A(box, a0, a1, w, **kw):
        d.arc([v * SS for v in box], a0, a1, width=int(w * SS), **kw)

    # long hair behind
    E(150, 50, 450, 330, fill=HAIR_F)
    Rr(150, 180, 450, 470, r=60, fill=HAIR_F)
    # hoodie + strings
    Rr(80, 360, 520, 620, r=120, fill=HOODIE)
    P([(230, 360), (300, 430), (370, 360)], fill=(86, 36, 140))
    L([(272, 392), (266, 470)], 5, fill=WHITE)
    L([(328, 392), (334, 470)], 5, fill=WHITE)
    # neck + head
    Rr(262, 290, 338, 380, r=26, fill=SKIN_FD)
    E(205, 80, 395, 330, fill=SKIN_F)
    # hair over the shoulders, front
    P([(160, 220), (205, 200), (225, 470), (150, 470)], fill=HAIR_F)
    P([(440, 220), (395, 200), (375, 470), (450, 470)], fill=HAIR_F)
    # bangs, swept
    P([(200, 175), (215, 95), (300, 62), (395, 100), (402, 175), (360, 120), (300, 140), (250, 125)], fill=HAIR_F)
    L([(250, 90), (300, 72), (350, 84)], 6, fill=(255, 80, 180))  # pink streak
    L([(410, 190), (430, 300), (425, 400)], 6, fill=(255, 80, 180))
    # headset
    A((185, 30, 415, 260), 190, 350, 14, fill=(30, 30, 44))
    for x0 in (178, 386):
        E(x0, 175, x0 + 40, 250, fill=(30, 30, 44))
        E(x0 + 6, 182, x0 + 34, 243, outline=CYAN, width=4 * SS)
    L([(200, 245), (225, 300), (262, 312)], 6, fill=(30, 30, 44))
    E(256, 304, 274, 322, fill=(30, 30, 44))
    # eyebrows (mood)
    br = {"hype": (-10, -12), "pain": (-9, 5), "calm": (0, 0), "deep": (-3, 3), "wow": (-18, -20), "ugh": (-12, 8)}[mood]
    L([(242, 176 + br[1]), (282, 170 + br[0])], 6, fill=HAIR_F)
    L([(318, 170 + br[0]), (358, 176 + br[1])], 6, fill=HAIR_F)
    # eyes
    for cx in (262, 338):
        if mood == "wow" and not blink:           # squeezed happy eyes  ^ ^
            A((cx - 22, 192, cx + 22, 232), 200, 340, 7, fill=HAIR_F)
        elif blink:
            A((cx - 22, 190, cx + 22, 214), 10, 170, 5, fill=HAIR_F)
        else:
            E(cx - 22, 188, cx + 22, 222, fill=WHITE)
            E(cx - 12, 192, cx + 12, 218, fill=(90, 50, 30))
            E(cx - 6, 198, cx + 6, 212, fill=(20, 10, 10))
            E(cx + 2, 196, cx + 8, 202, fill=WHITE)
            A((cx - 24, 184, cx + 24, 222), 195, 345, 6, fill=HAIR_F)  # lashes
            L([(cx + 18, 190), (cx + 28, 182)], 4, fill=HAIR_F)
            if mood == "ugh":                      # heavy, half-closed lids
                Rr(cx - 26, 182, cx + 26, 204, r=8, fill=SKIN_F)
                L([(cx - 24, 204), (cx + 24, 204)], 5, fill=HAIR_F)
    # blush + nose
    E(228, 236, 262, 252, fill=(246, 150, 150))
    E(338, 236, 372, 252, fill=(246, 150, 150))
    L([(300, 220), (294, 250), (304, 253)], 4, fill=SKIN_FD)
    # mouth
    my, lip = 282, (210, 60, 100)
    if mouth <= 0:
        if mood == "wow":
            P([(266, my - 6), (334, my - 6), (322, my + 22), (300, my + 30), (278, my + 22)], fill=(110, 24, 50))
            Rr(272, my - 6, 328, my + 2, r=3, fill=WHITE)
        elif mood == "ugh":
            L([(276, my + 10), (300, my + 4), (324, my + 12)], 6, fill=lip)
        elif mood == "hype":
            A((270, my - 22, 330, my + 10), 20, 160, 6, fill=lip)
        elif mood == "pain":
            A((274, my - 2, 326, my + 22), 200, 340, 6, fill=lip)
        else:
            A((278, my - 10, 322, my + 6), 30, 150, 6, fill=lip)
    else:
        h = 6 + mouth * 6
        w = 22 + mouth * 1.5
        E(300 - w, my - h / 2, 300 + w, my + h / 2, fill=(110, 24, 50), outline=lip, width=4 * SS)
        Rr(300 - w + 7, my - h / 2 + 3, 300 + w - 7, my - h / 2 + 9, r=3, fill=WHITE)
    out = im.resize((RICA_W, RICA_H), Image.LANCZOS)
    _rica_cache[key] = out
    return out


def bedroom():
    if _room:
        return _room[0]
    img = vgrad(W, CAM_H, [(0, (40, 16, 62)), (0.75, (70, 26, 92)), (1, (36, 14, 50))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    # window with night city
    d.rectangle([40, 70, 300, 330], fill=(12, 10, 40))
    import random
    rnd = random.Random(5)
    for _ in range(9):
        x, h = rnd.randint(40, 280), rnd.randint(60, 200)
        d.rectangle([x, 330 - h, x + rnd.randint(20, 45), 330], fill=(30, 18, 64))
    for _ in range(40):
        x, y = rnd.randint(48, 292), rnd.randint(200, 325)
        d.rectangle([x, y, x + 4, y + 6], fill=rnd.choice([(255, 200, 120), (120, 220, 255)]))
    d.ellipse([220, 90, 270, 140], fill=(250, 240, 210))
    d.rectangle([40, 70, 300, 330], outline=(90, 60, 120), width=10)
    d.line([170, 70, 170, 330], fill=(90, 60, 120), width=6)
    # bed with pillows (right)
    d.rounded_rectangle([760, 300, 1100, 520], radius=30, fill=(150, 70, 160))
    d.rounded_rectangle([790, 260, 920, 330], radius=30, fill=(230, 210, 240))
    d.rounded_rectangle([930, 270, 1060, 335], radius=30, fill=(255, 150, 200))
    # plant
    d.rectangle([330, 360, 380, 470], fill=(200, 110, 70))
    for k in range(7):
        ang = -1.3 + k * 0.45
        d.ellipse([355 + 70 * math.sin(ang) - 22, 320 - 50 * math.cos(ang) - 12,
                   355 + 70 * math.sin(ang) + 22, 320 - 50 * math.cos(ang) + 12], fill=(60, 170, 110))
    # LED strip + neon sign
    glow_rect(img, (0, 14, W, 22), PINK, r=4, width=6, blur=10)
    sign = Image.new("RGBA", (360, 120), (0, 0, 0, 0))
    ImageDraw.Draw(sign).text((180, 60), "stay green", font=font("serif", 56), fill=GREEN + (255,), anchor="mm")
    from PIL import ImageFilter
    img.alpha_composite(sign.filter(ImageFilter.GaussianBlur(8)), (720, 90))
    img.alpha_composite(sign.filter(ImageFilter.GaussianBlur(8)), (720, 90))
    ImageDraw.Draw(img).text((900, 150), "stay green", font=font("serif", 56), fill=(210, 255, 220), anchor="mm")
    # desk edge with a monitor glow
    d.rectangle([0, 455, W, CAM_H], fill=(24, 12, 34))
    _room.append(img)
    return img


def _blink(t):
    """Irregular blinking (2-5 s apart, sometimes a double blink), like a person, not a metronome."""
    n = int(t / 0.9)
    for k in (n, n - 1):
        h = (k * 2654435761) % 1000 / 1000
        if h < 0.28:
            start = k * 0.9 + h
            if start <= t < start + 0.11 or (h < 0.06 and start + 0.22 <= t < start + 0.32):
                return True
    return False


def cam_placeholder(t, lv, mood="calm", since=9.0):
    """Cartoon webcam: Rica in her bedroom, lip-synced, blinking, and reacting at the start of each line:
    a happy bounce for hype, a slump and head shake for pain, a slow lean in for deep."""
    img = bedroom().copy()
    mouth = 0 if lv < 0.12 else min(5, 1 + int(lv * 5))
    blink = _blink(t)
    bob = math.sin(t * 1.7) * 3 + lv * 7 + math.sin(t * 0.37) * 3
    sway = math.sin(t * 0.9) * 5 + math.sin(t * 2.3) * 2
    e = math.exp(-3.5 * max(0.0, since))
    if mood in ("hype", "wow"):
        bob -= (44 if mood == "wow" else 28) * e * abs(math.sin(since * 11))
    elif mood in ("pain", "ugh"):
        bob += 14 * (1 - e) * math.exp(-0.6 * max(0.0, since))
        sway += 16 * e * math.sin(since * 17)
    elif mood == "deep":
        bob += 8 * min(1.0, since / 1.5)
    img.alpha_composite(rica(mouth, mood, blink), (int(W / 2 - RICA_W / 2 + sway), int(14 + bob)))
    # cyan monitor light on the lower frame
    return img


def cam_overlay(img, real=False):
    d = ImageDraw.Draw(img)
    if real:                                   # realistic AI host: disclose it on screen
        d.text((W - 24, 84), "AI host · real trades", font=font("bold", 22), fill=(235, 235, 240), anchor="rm",
               stroke_width=3, stroke_fill=(0, 0, 0))
    d.ellipse([28, 30, 50, 52], fill=RED)
    d.text((62, 41), "RICA", font=font("black", 34), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.rounded_rectangle([W - 250, 22, W - 24, 62], radius=20, fill=(0, 0, 0))
    d.text((W - 137, 42), "MY REAL TRADES", font=font("bold", 24), fill=CYAN, anchor="mm")
    d.line([0, CAM_H - 2, W, CAM_H - 2], fill=PINK, width=4)


def app_chrome(ep):
    """Static Desk Trader window: top bar, tiles frame, log frame."""
    img = Image.new("RGBA", (W, H), APP_BG + (255,))
    d = ImageDraw.Draw(img)
    y = CAM_H
    d.rectangle([0, y, W, y + 78], fill=(16, 18, 30))
    d.text((34, y + 39), "◆ DESK TRADER", font=font("black", 38), fill=WHITE, anchor="lm")
    date_txt = ep.get("date_label", ep.get("date", ""))
    lx = W - 34 - d.textlength(date_txt, font=font("bold", 28)) - 130
    d.ellipse([lx, y + 30, lx + 18, y + 48], fill=GREEN)
    d.text((lx + 28, y + 39), "LIVE", font=font("bold", 28), fill=GREEN, anchor="lm")
    d.text((W - 34, y + 39), ep.get("date_label", ep.get("date", "")), font=font("bold", 28), fill=MUTED, anchor="rm")
    x = 34
    for i, tab in enumerate(["Dashboard", "Trades", "Review", "Playbooks"]):
        d.text((x, y + 108), tab, font=font("bold", 28), fill=WHITE if i == 0 else MUTED, anchor="lm")
        if i == 0:
            d.rectangle([x, y + 128, x + d.textlength(tab, font=font("bold", 28)), y + 132], fill=CYAN)
        x += d.textlength(tab, font=font("bold", 28)) + 48
    d.line([0, y + 140, W, y + 140], fill=APP_LINE, width=2)
    d.text((W // 2, 1898), "Not financial advice", font=font("medium", 24), fill=(150, 156, 175), anchor="mm")
    return img


def screen_chrome(ep, y_screen_end):
    """Background for the screen-recording layout: dark area under the desktop view + footer."""
    img = Image.new("RGBA", (W, H), APP_BG + (255,))
    d = ImageDraw.Draw(img)
    d.line([0, y_screen_end, W, y_screen_end], fill=APP_LINE, width=3)
    tag = ep["screen"].get("tag", "")
    if tag:
        d.text((W // 2, 1845), tag, font=font("bold", 28), fill=CYAN, anchor="mm")
    d.text((W // 2, 1898), "Not financial advice", font=font("medium", 24), fill=(150, 156, 175), anchor="mm")
    return img


REACT_LEN = 1.8


def reaction_at(sc, t, a, b, fills):
    """Streamer-style reaction for this scene: starts on the order fill if there is one, else at 'at'."""
    rv = sc.get("react")
    if not rv:
        return 0, None
    t0 = fills[0] + 0.15 if fills else a + rv.get("at", 0.0) * (b - a)
    q = (t - t0) / REACT_LEN
    if 0 <= q < 1:
        return q, {**rv, "_t": t0}
    return 0, None


def punch(cam, q, rv):
    """Camera punch-in with a shake, a coloured flash and a big reaction word, like a streamer's webcam."""
    CH = cam.height
    z = 1 + 0.16 * R.ease(q / 0.1) * (1 - R.ease((q - 0.72) / 0.28))
    sh = 14 * math.exp(-5 * q) * math.sin(q * 70)
    cw, chh = W / z, CH / z
    x0 = (W - cw) / 2 + sh
    y0 = (CH - chh) / 2 - sh * 0.4
    cam = cam.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, CH), Image.BILINEAR)
    col = R.COLORS.get(rv.get("color", "green"), GREEN)
    d = ImageDraw.Draw(cam)
    fl = int(255 * max(0.0, 1 - q / 0.35))
    if fl > 0:
        over = Image.new("RGBA", (W, CH), col + (int(fl * 0.28),))
        cam.alpha_composite(over)
    d.rectangle([0, 0, W - 1, CH - 1], outline=col, width=10)
    if rv.get("text"):
        k = R.ease(q / 0.12)
        size = int(96 * (0.5 + 0.5 * k) + 18 * max(0.0, 1 - abs(q - 0.12) / 0.12))
        layer = Image.new("RGBA", (W, CH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((W // 2, CH - 90), rv["text"], font=font("black", size), fill=col,
                                   anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        layer = layer.rotate(-4 if rv.get("color") != "red" else 4, center=(W // 2, CH - 90))
        cam.alpha_composite(layer)
    return cam


def filled_toast(img, y, q):
    """'Order filled' banner that slides down over the screen, like a trading app notification."""
    d = ImageDraw.Draw(img)
    k = R.ease(q / 0.15) * (1 - R.ease((q - 0.8) / 0.2))
    yy = y - 90 * (1 - k)
    d.rounded_rectangle([W / 2 - 250, yy, W / 2 + 250, yy + 76], radius=38, fill=(18, 24, 34), outline=GREEN, width=4)
    d.ellipse([W / 2 - 228, yy + 16, W / 2 - 184, yy + 60], fill=GREEN)
    d.text((W / 2 - 206, yy + 38), "✓", font=font("black", 30), fill=(10, 14, 20), anchor="mm")
    d.text((W / 2 - 165, yy + 38), "ORDER FILLED", font=font("black", 40), fill=WHITE, anchor="lm")


def pop(img, v, p, y):
    """Big number caption (e.g. +$28) that punches in at the start of a scene."""
    if not v:
        return
    p0 = v.get("at", 0.0)                 # optional: punch in later (e.g. when the trade closes / the line is said)
    if p < p0:
        return
    p = (p - p0) / max(0.05, 1 - p0) if p0 else p
    d = ImageDraw.Draw(img)
    k = R.ease(p / 0.12)
    col = R.COLORS.get(v.get("color", ""), WHITE)
    text = v["text"]
    if v.get("count"):                    # live P&L ticking up like the app's position card
        a, b = v["count"]
        val = a + (b - a) * R.ease((p - 0.05) / 0.45)
        val = round(val) or 0
        text = ("+$" if val >= 0 else "-$") + f"{abs(val):.0f}"
    size = int(130 * (0.7 + 0.3 * k) + 14 * max(0.0, 1 - abs(p - 0.1) / 0.1))
    if v.get("still"):                    # no punch-in: the number sits at full size from the first frame
        size = 130
    d.text((W // 2, y), text, font=font("black", size), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    if v.get("sub"):
        d.text((W // 2, y + 95), v["sub"], font=font("bold", 40), fill=(200, 205, 225), anchor="mm",
               stroke_width=3, stroke_fill=(0, 0, 0))


def _pnl_series(v):
    """Dollar P&L path for a scene's live position card, from the app's real option marks."""
    mult = v.get("mult", 100) * v.get("qty", 1)
    sign = -1 if v.get("side") == "credit" else 1
    marks = v.get("marks") or []
    a, b = v.get("range", [0, len(marks) - 1])
    vals = [sign * (m - v["entry"]) * mult for m in marks[a:b + 1]] if marks else list(v.get("path", [0, 0]))
    if v.get("peak") is not None and vals:              # the app's reported best (mfe) for the peak point
        i = max(range(len(vals)), key=lambda j: vals[j] * (1 if v["peak"] >= 0 else -1))
        vals[i] = v["peak"]
    if v.get("final") is not None:
        vals[-1] = v["final"]
    if v.get("start") is not None:
        vals[0] = v["start"]
    return vals


def tally_card(img, v, y0):
    """Hook/ending card: one dot per trade (green win, red loss, grey not shown yet) + a short label."""
    x0, x1, h = W / 2 - 330, W / 2 + 330, 200
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y0 + h], radius=22, fill=(12, 15, 24, 230), outline=(90, 100, 130, 255), width=3)
    d.text((x0 + 24, y0 + 30), v.get("label", "TRADES"), font=font("bold", 24), fill=(200, 205, 225, 255), anchor="lm")
    dots = v.get("dots", [])
    n = max(1, len(dots))
    r = 26 if n <= 8 else 18
    gap = min(90, (x1 - x0 - 80) / n)
    sx = W / 2 - gap * (n - 1) / 2
    for i, c in enumerate(dots):
        col = GREEN if c == "w" else RED if c == "l" else (110, 116, 140)
        cx, cy = sx + i * gap, y0 + 105
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,), outline=(0, 0, 0, 255), width=3)
    if v.get("sub"):
        d.text((W / 2, y0 + 168), v["sub"], font=font("bold", 26), fill=(200, 205, 225, 255), anchor="mm")


def pnl_card(img, v, p, y0):
    """Live position card: the P&L number and its line move with the real price while the trade is open."""
    if not v:
        return
    if v.get("dots") is not None:
        tally_card(img, v, y0)
        return
    vals = _pnl_series(v)
    if len(vals) < 2:
        return
    q = max(0.0, min(1.0, (p - v.get("t0", 0.04)) / max(0.05, v.get("t1", 0.9) - v.get("t0", 0.04))))
    f0 = min(max(0, v.get("from_i", 0)), len(vals) - 1)   # day curves: earlier trades already on the line
    fi = f0 + q * (len(vals) - 1 - f0)
    i0 = int(fi)
    cur = vals[i0] + (vals[min(i0 + 1, len(vals) - 1)] - vals[i0]) * (fi - i0)
    k = 1.0
    x0, x1, h = 30, 560, 320
    if v.get("side") == "right":                  # keep fills on the left of the chart visible
        x0, x1 = W - 560, W - 30
    elif v.get("side") == "center":               # card sits under the screen, centred
        x0, x1 = W / 2 - 330, W / 2 + 330
    y = y0 + (1 - k) * 40
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cents = v.get("cents") or abs(cur) < 10 and abs(round(cur, 2) - round(cur)) >= 0.005   # small days: show +$1.90, not +$2
    cur = (round(cur, 2) if cents else round(cur)) or 0             # never show "-$0"
    col = GREEN if cur >= 0 else RED
    d.rounded_rectangle([x0, y, x1, y + h], radius=22, fill=(12, 15, 24, int(230 * k)), outline=col + (int(255 * k),), width=4)
    d.text((x0 + 24, y + 30), v.get("label", "POSITION"), font=font("bold", 24), fill=(200, 205, 225, int(255 * k)), anchor="lm")
    d.text((x1 - 24, y + 92), v.get("tag", "LIVE P&L"), font=font("bold", 26), fill=col + (int(255 * k),), anchor="rm")
    d.text((x0 + 24, y + 92), ("+$" if cur >= 0 else "-$") + (f"{abs(cur):.2f}" if cents else f"{abs(cur):.0f}"), font=font("black", 84),
           fill=col + (int(255 * k),), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, int(255 * k)))
    # the P&L line so far, with a zero line
    gx0, gx1, gy0, gy1 = x0 + 24, x1 - 24, y + 150, y + h - 22 - (30 if v.get("low") is not None else 0)   # room for the low label
    levels = v.get("levels", [])  # real exit rules: TP / SL in dollars, from the playbook
    trail = v.get("trail", [])    # [[index, dollars], ...] where the trailing stop sat
    allv = vals + [lv["val"] for lv in levels] + [t[1] for t in trail]
    lo, hi = min(min(allv), 0), max(max(allv), 0)
    span = max(1e-6, hi - lo)
    Y = lambda val: gy1 - (val - lo) / span * (gy1 - gy0)
    X = lambda j: gx0 + j / (len(vals) - 1) * (gx1 - gx0)
    zy = Y(0)
    xx = gx0
    while xx < gx1:
        d.line([xx, zy, min(xx + 8, gx1), zy], fill=(120, 126, 150, int(200 * k)), width=2)
        xx += 16
    for lv in levels:
        lc = {"green": GREEN, "red": RED, "yellow": (255, 210, 60)}.get(lv.get("color"), (200, 205, 225))
        ly = Y(lv["val"])
        lf = font("bold", 20)
        end = gx1 - d.textlength(lv["label"], font=lf) - 12
        xx = gx0
        while xx < end:
            d.line([xx, ly, min(xx + 14, end), ly], fill=lc + (int(230 * k),), width=3)
            xx += 22
        d.text((gx1, ly), lv["label"], font=lf, fill=lc + (int(255 * k),), anchor="rm")
    tpts = [(X(j), Y(val)) for j, val in trail if j <= fi]
    if tpts:
        tpts = tpts + [(X(fi), tpts[-1][1])]
        step = [tpts[0]]
        for a, b in zip(tpts, tpts[1:]):
            step += [(b[0], a[1]), b]
        d.line(step, fill=(255, 210, 60, int(255 * k)), width=3)
        d.text((step[-1][0] + 6, step[-1][1] + 14), "trail", font=font("bold", 18), fill=(255, 210, 60, int(255 * k)), anchor="lm")
    pts = [(X(j), Y(vals[j])) for j in range(i0 + 1)] + [(X(fi), Y(cur))]
    if len(pts) > 1:
        d.line(pts, fill=col + (int(255 * k),), width=5, joint="curve")
    cx, cy = pts[-1]
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=col + (int(255 * k),))
    if v.get("peak") is not None and max(vals) == v["peak"]:
        j = vals.index(v["peak"])
        if j <= fi:
            px, py = X(j), Y(v["peak"])
            px = min(max(px, gx0 + 70), gx1 - 70)
            if v["peak"] >= 10:                          # a tiny peak sits right under the big number: no label
                d.text((px, max(py - 16, gy0 + 26)), f"peak +${v['peak']:.0f}", font=font("bold", 22), fill=(235, 238, 245, int(255 * k)), anchor="mb")
    if v.get("low") is not None and min(vals) == v["low"]:   # optional: label the worst point (live dip below the close)
        j = vals.index(v["low"])
        if j <= fi:
            px = min(max(X(j), gx0 + 70), gx1 - 70)
            d.text((px, Y(v["low"]) + 14), f"low -${abs(v['low']):.0f}", font=font("bold", 22), fill=(235, 238, 245, int(255 * k)), anchor="mt")
    img.alpha_composite(lay)


def day_chip(img, ep, scenes, si, p, y):
    """Running total for the day: ticks up or down the moment each trade closes."""
    spec = ep.get("day_pnl")
    if not spec:
        return
    total, prev, when = spec.get("start", 0.0), None, None
    for ev in spec.get("events", []):
        j, at, val = ev
        if j < si or (j == si and p >= at):
            prev, total, when = total, val, (j, at)
    if si < spec.get("from_scene", 0):
        return
    shown = total
    if when and when[0] == si and prev is not None:
        a, b = when[1], when[1] + 0.025          # snap to the new total (a long count-up shows in-between numbers)
        shown = prev + (total - prev) * R.ease((p - a) / max(0.01, b - a))
    d = ImageDraw.Draw(img)
    shown = round(shown) or 0
    col = GREEN if shown >= 0 else RED
    x1 = W - 30
    d.rounded_rectangle([x1 - 330, y, x1, y + 96], radius=20, fill=(12, 15, 24), outline=col, width=4)
    d.text((x1 - 306, y + 28), spec.get("label", "TODAY"), font=font("bold", 24), fill=MUTED, anchor="lm")
    d.text((x1 - 306, y + 66), ("+$" if shown >= 0 else "-$") + f"{abs(shown):.0f}", font=font("black", 50), fill=col, anchor="lm")


def tiles(img, ep, t):
    items = ep.get("tiles", [])
    if not items:
        return
    d = ImageDraw.Draw(img)
    y0, y1 = CAM_H + 160, CAM_H + 300
    n = len(items)
    gw = (W - 60 - 20 * (n - 1)) / n
    for i, it in enumerate(items):
        x0 = 30 + i * (gw + 20)
        d.rounded_rectangle([x0, y0, x0 + gw, y1], radius=18, fill=APP_PANEL)
        d.text((x0 + 22, y0 + 34), it["label"], font=font("bold", 26), fill=MUTED, anchor="lm")
        v = it["value"] * R.ease(t / 1.2)
        fmt = it.get("fmt", "{:,.0f}")
        txt = money(v) if fmt == "money" else fmt.format(v)
        col = R.COLORS.get(it.get("color", ""), GREEN if (fmt == "money" and it["value"] >= 0) else
                           RED if fmt == "money" else WHITE)
        d.text((x0 + 22, y0 + 95), txt, font=font("black", 50), fill=col, anchor="lm")


def trade_log(img, ep, t):
    rows = ep.get("log", [])
    if not rows:
        return
    d = ImageDraw.Draw(img)
    y0 = 1430
    d.text((34, y0), "RECENT TRADES", font=font("bold", 26), fill=MUTED, anchor="lm")
    shift = (t * 18) % (len(rows) * 52)
    sym_x = 34 + max(d.textlength(r["time"], font=font("medium", 28)) for r in rows) + 30
    for k in range(len(rows) * 2):
        r = rows[k % len(rows)]
        y = y0 + 40 + k * 52 - shift
        if y < y0 + 22 or y > 1660:
            continue
        d.text((34, y), r["time"], font=font("medium", 28), fill=MUTED, anchor="lm")
        d.text((sym_x, y), r["sym"], font=font("bold", 28), fill=WHITE, anchor="lm")
        d.text((W - 34, y), money(r["pnl"]), font=font("bold", 28), fill=GREEN if r["pnl"] >= 0 else RED, anchor="rm")
    d.rectangle([0, 1680, W, 1860], fill=APP_BG)


def cursor(img, t, target):
    """A mouse pointer drifting toward the panel the host is talking about."""
    x = target[0] + math.sin(t * 0.9) * 120
    y = target[1] + math.cos(t * 1.3) * 60
    d = ImageDraw.Draw(img)
    pts = [(x, y), (x, y + 44), (x + 12, y + 33), (x + 22, y + 54), (x + 30, y + 50), (x + 20, y + 30), (x + 36, y + 30)]
    d.polygon(pts, fill=WHITE, outline=(0, 0, 0))


def render_stream(ep, out_path, work=None):
    import tempfile
    work = work or tempfile.mkdtemp()
    R.PANEL[:] = [40, CAM_H + 320, W - 40, CAM_H + 770]
    R.CAPTION_Y[0] = 520 + 820
    R.CAPTION_WHOLE[0] = 8          # reviewer: a frame must never show half a line ("GREEN." without "Barely")
    R.QUOTE_Y[0] = 1050
    scenes = ep["scenes"]
    voice = ep.get("voice", "en-US-AvaMultilingualNeural")
    say_clips = all(os.path.exists(sc.get("clip", "")) for sc in scenes)   # Rica really says each line
    if say_clips:
        R.resolve_starts(scenes)           # never open a cut on the shared base photo (same smile every time)
        wav, timeline, words, total = R.build_audio_clips(scenes, work)
    else:
        wav, timeline, words, total = R.build_audio(scenes, voice, work)
    n = int(total * FPS)
    loud = R.loudness_per_frame(wav, n)
    # order-filled alerts: snap each fill to the nearest pause between words, so the alert doesn't talk over her
    fill_times, fill_times_by_scene = [], {}
    for i, sc in enumerate(scenes):
        a_, b_ = timeline[i]
        for f in sc.get("screen", {}).get("fills", []):
            want = a_ + f.get("at", 0.25) * (b_ - a_)
            ws = [w for w in words if w["scene"] == i]
            gaps = [(w1["t"] + w1["d"], w2["t"]) for w1, w2 in zip(ws, ws[1:])] + [(ws[-1]["t"] + ws[-1]["d"], b_)] if ws else []
            best = min(gaps, key=lambda g: abs(g[0] - want) - 0.6 * (g[1] - g[0]), default=(want, want))
            ft = best[0] + (0.05 if ws else 0.0)      # quiet scenes: card, marker and big number land together
            if f.get("at", 0.25) <= 0:
                ft = a_                                 # at 0: on screen from the first frame of the scene
            f["at"] = max(0.0, min(1.0, (ft - a_) / max(0.1, b_ - a_)))
            fill_times.append(ft)
            fill_times_by_scene.setdefault(i, []).append(ft)
    if fill_times and ep.get("fill_sound", True):
        wav = (R.mix_sfx(wav, R.fill_sound(work, speak=False), fill_times, work, duck=0.85) if say_clips
               else R.mix_sfx(wav, R.fill_sound(work), fill_times, work))
    if ep.get("music", True):       # 2026-12-30: our own quiet music, so the pauses between her lines aren't silent
        wav = R.add_music(wav, [(a_, b_ - a_, not scenes[i].get("quiet")) for i, (a_, b_) in enumerate(timeline)],
                          total, work, float(ep.get("music_below_voice_db", 14)))
    screen = None
    if ep.get("screen"):
        from ricotrader.desktop import ScreenCam
        big = ep["screen"].get("big", False)
        SCR_H = 1000 if big else 608     # big: the screen fills most of the Short; numbers become pop captions
        SCR_H = ep["screen"].get("scr_h", SCR_H)   # optional shorter strip: shows only the chart, no cut-off app text
        below = ep["screen"].get("cards_below", False)   # P&L card under the screen instead of over the chart
        screen = ScreenCam(ep, W, SCR_H)
        R.PANEL[:] = [40, CAM_H + SCR_H + 40, W - 40, CAM_H + SCR_H + 490]
        R.CAPTION_Y[0] = CAM_H + SCR_H + 290 if big else CAM_H + SCR_H + 580
        if below:
            R.CAPTION_Y[0] = CAM_H + SCR_H + 650
        chrome = screen_chrome(ep, CAM_H + SCR_H)
    else:
        chrome = app_chrome(ep)
    cam_raw = cam_frames(ep.get("cam_video"), n, work)
    camf = open(cam_raw, "rb") if cam_raw else None
    mcam = None
    if not camf and ep.get("real_rica", True):
        mcam = MoodCam(ep.get("cam_clips", DEFAULT_CLIPS), work)
        mcam = mcam if mcam.ok else None

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path],
        stdin=subprocess.PIPE)
    for fi in range(n):
        t = fi / FPS
        si = 0
        for i, (a, b) in enumerate(timeline):
            if t >= a - 0.35:
                si = i
        a, b = timeline[si]
        p = max(0.0, min(1.0, (t - a) / max(0.1, b - a)))
        sc = scenes[si]
        mood = sc.get("mood", "calm")
        img = chrome.copy()
        lv = loud[fi] if a <= t <= b else 0
        if camf:
            cam = Image.frombytes("RGB", (W, CAM_H), camf.read(W * CAM_H * 3)).convert("RGBA")
        else:
            since = t - a
            for f_ in sc.get("screen", {}).get("fills", []):   # react again the moment the order fills
                ft = a + f_.get("at", 0.25) * (b - a)
                if t >= ft:
                    since = t - ft
            rq, rv = (reaction_at(sc, t, a, b, fill_times_by_scene.get(si, [])) if ep.get("reactions") else (0, None))
            face = rv.get("face", mood) if rv else mood
            if say_clips and mcam:
                cam = mcam.say_frame(si, sc["clip"], t - a + sc.get("clip_from", 0))   # her lips match the line
            elif mcam:
                cam = mcam.frame(face, t - rv["_t"], once=True) if rv else mcam.frame(mood, t - a)
            else:
                cam = cam_placeholder(t, lv, face, since if not rv else (t - rv["_t"]))
            if rv:
                cam = punch(cam, rq, rv)
        img.alpha_composite(cam, (0, 0))
        cam_overlay(img, real=bool(mcam))
        if screen:
            img.alpha_composite(screen.frame(scenes, si, p, t, timeline), (0, CAM_H))
            live = [ft for ft in fill_times if ft <= t < ft + 1.2]
            if live and ep.get("toasts", True):        # only the newest alert, never two stacked; brief so it never looks stale
                filled_toast(img, CAM_H + 26, (t - max(live)) / 1.2)
            ImageDraw.Draw(img).line([0, CAM_H, W, CAM_H], fill=PINK, width=4)
            pnl_card(img, dict(sc["pnl"], side="center") if below and sc.get("pnl") else sc.get("pnl"), p,
                     CAM_H + SCR_H + 24 if below else CAM_H + SCR_H - 350)
            day_chip(img, ep, scenes, si, p, CAM_H - 116 if ep.get("day_pnl", {}).get("in_cam") else CAM_H + 110)
        else:
            tiles(img, ep, t)
            trade_log(img, ep, t)
        vis = sc.get("visual", {})
        typ = vis.get("type")
        if screen and ep["screen"].get("big") and typ != "quote":
            ex = [f_.get("at", 0) for f_ in sc.get("screen", {}).get("fills", []) if f_.get("side") in ("sell", "loss")]
            pa = max(ex) if ex else 0.0                # the result shows when the trade closes, not before
            if p >= pa:
                pop(img, sc.get("pop"), (p - pa) / max(0.05, 1 - pa) if pa else p, CAM_H + SCR_H + (440 if below else 100))
            shown = R.captions(img, [w for w in words if w.get("scene", si) == si], t)
            if sc.get("note") and not shown:
                # quiet scenes: a short on-screen label (not speech) where the captions sit
                ImageDraw.Draw(img).text((W // 2, R.CAPTION_Y[0]), sc["note"].upper(), font=font("black", 56), fill=(225, 228, 238),
                                         anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        elif typ == "quote":
            R.draw_quote(img, vis, p, mood, words, t, si)
        else:
            {"stat": R.draw_stat, "trade": R.draw_trade, "compare": R.draw_compare, "line": R.draw_line,
             "lesson": R.draw_lesson, "outro": R.draw_outro}.get(typ, lambda *x: None)(img, vis, p, mood)
            if not screen:
                cursor(img, t, (760, R.PANEL[1] + 200))
            R.captions(img, [w for w in words if w.get("scene", si) == si], t)
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return out_path
