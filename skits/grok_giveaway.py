"""Barry's giveaway winner Short: Grok clips, with the wheel, names and claim steps drawn here so they are exact.

python -m skits.grok_giveaway <clips dir> <out.mp4>           cut and review
python -m skits.grok_giveaway <clips dir> <out.mp4> --post    upload that same file
"""
from __future__ import annotations

import asyncio
import glob
import json
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from skits import grok_story as g

W, H, FPS, SR = 1080, 1920, 30, 48000
ID = "2612241700"
WINNER = "@Addyot1"
OUT = ["@Imfindingu", "@ALIBattlebrick", "@Pup_plays", "@SmoresTheRabbit"]      # knocked out in this order
FIVE = ["@Addyot1", "@Pup_plays", "@ALIBattlebrick", "@SmoresTheRabbit", "@Imfindingu"]     # order around the wheel
COLOURS = {"@Addyot1": (255, 176, 32), "@Pup_plays": (66, 170, 255), "@ALIBattlebrick": (236, 76, 92),
           "@SmoresTheRabbit": (166, 104, 240), "@Imfindingu": (62, 196, 112)}
CX, CY, R = 500, 640, 368
EMAIL = "spawnpointbarry@outlook.com"

# scene, then lines: who, words, clip from, clip to, zoom, x, y, caption height, extra hold
SCENES = [
    (1, [("barry", "Five of you made my giveaway final.", 1.6, 4.0, 1.0, .5, .45, 400, .0),
         ("barry", "One of you wins a Roblox gift card!", 4.0, 6.0, 1.45, .22, .5, 430, .1)]),
    (2, [("barry", "I drew the names at random.", .2, 2.4, 1.0, .5, .45, 400, .0),
         ("kevin", "I'm in there four hundred times!", 2.3, 4.6, 1.7, .86, .5, 400, .0),
         ("barry", "On one video, Kevin. That counts once.", 4.7, 6.0, 1.0, .5, .45, 400, .15)]),
    (4, []),
    (3, [("barry", "We have a winner! Well done!", 2.0, 5.5, 1.0, .5, .45, 0, 1.6)]),
    (5, [("barry", "Winner, reply to my pinned comment, with the code in it.", .5, 3.0, 1.0, .5, .45, 1235, .1),
         ("barry", "Then email me, within seven days.", 3.0, 4.7, 1.0, .5, .45, 1235, .1),
         ("barry", "Under eighteen? Use a parent's email.", 4.7, 6.0, 1.0, .5, .45, 1235, .3)]),
    (6, [("barry", "I never ask for passwords, or payment.", .0, 1.1, 1.0, .5, .45, 400, .1),
         ("barry", "Anyone who does is a fake Barry.", 1.2, 6.0, 1.0, .5, .45, 400, 1.0)]),
]


def font(size: int):
    return ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-ExtraBold.ttf"), size)


def fit(text: str, width: int, size: int):
    while font(size).getlength(text) > width:
        size -= 2
    return font(size)


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def wheel(shares: dict[str, float], gone: str = "", labels: bool = True) -> Image.Image:
    """The wheel at rotation 0: the first slice starts at 3 o'clock and names read from the hub to the rim."""
    s, r = 2, R
    im = Image.new("RGBA", (2 * r * s + 40 * s, 2 * r * s + 40 * s), (0, 0, 0, 0))
    c, d = im.width // 2, ImageDraw.Draw(im)
    d.ellipse([c - r * s - 16 * s, c - r * s - 16 * s, c + r * s + 16 * s, c + r * s + 16 * s], fill=(146, 98, 10, 255))
    d.ellipse([c - r * s - 12 * s, c - r * s - 12 * s, c + r * s + 12 * s, c + r * s + 12 * s], fill=(255, 205, 64, 255))
    a, total = 0.0, sum(shares.values())
    spans = []
    for name in FIVE:
        w = 360 * shares.get(name, 0) / total
        if w > 0.05:
            spans.append((name, a, w))
        a += w
    box = [c - (r - 14) * s, c - (r - 14) * s, c + (r - 14) * s, c + (r - 14) * s]
    for name, a, w in spans:
        col = (92, 96, 110) if name == gone else COLOURS[name]
        if w > 359:
            d.ellipse(box, fill=(*col, 255))
        else:
            d.pieslice(box, a, a + w, fill=(*col, 255), outline=(255, 255, 255, 255), width=5 * s)
    for name, a, w in spans:
        if w < 20 or not labels:
            continue
        f = fit(name, 250 * s, 50 * s)
        t = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(t).text((c + (r - 34) * s, c), name, font=f, anchor="rm", fill=(255, 255, 255, 255),
                               stroke_width=5 * s, stroke_fill=(20, 22, 40, 255))
        im.alpha_composite(t.rotate(-(a + w / 2), resample=Image.BICUBIC, center=(c, c)))
    d = ImageDraw.Draw(im)
    for k in range(20):                                  # studs on the rim
        x, y = c + math.cos(k * math.pi / 10) * (r - 1) * s, c + math.sin(k * math.pi / 10) * (r - 1) * s
        d.ellipse([x - 8 * s, y - 8 * s, x + 8 * s, y + 8 * s], fill=(255, 250, 225, 255), outline=(170, 118, 20, 255), width=2 * s)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)


def hub() -> Image.Image:
    """The still parts: gloss, hub and the pointer on the right."""
    s = 2
    im = Image.new("RGBA", (W * s, 1200 * s), (0, 0, 0, 0))
    gl = Image.new("L", im.size, 0)
    ImageDraw.Draw(gl).ellipse([(CX - R + 40) * s, (CY - R + 20) * s, (CX + R - 40) * s, (CY - 20) * s], fill=46)
    im.paste((255, 255, 255, 255), (0, 0), gl.filter(ImageFilter.GaussianBlur(26)))
    im.putalpha(gl.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im)
    for r, col in ((74, (146, 98, 10)), (69, (255, 205, 64)), (52, (30, 120, 60)), (46, (46, 160, 84))):
        d.ellipse([(CX - r) * s, (CY - r) * s, (CX + r) * s, (CY + r) * s], fill=(*col, 255))
    d.rounded_rectangle([(CX - 34) * s, (CY + 4) * s, (CX + 34) * s, (CY + 16) * s], 6 * s, fill=(20, 84, 42, 255))        # Barry's hat
    d.pieslice([(CX - 24) * s, (CY - 28) * s, (CX + 24) * s, (CY + 32) * s], 180, 360, fill=(20, 84, 42, 255))
    d.rectangle([(CX - 24) * s, (CY - 6) * s, (CX + 24) * s, (CY + 3) * s], fill=(255, 205, 64, 255))
    x = CX + R - 34
    for grow, col in ((9, (255, 255, 255)), (0, (226, 40, 52))):
        d.polygon([((x - grow * 2) * s, CY * s), ((x + 92 + grow) * s, (CY - 46 - grow) * s), ((x + 92 + grow) * s, (CY + 46 + grow) * s)],
                  fill=(*col, 255))
    return im.resize((W, 1200), Image.LANCZOS)


def paste(im: Image.Image, top: Image.Image, cx: float, cy: float, scale: float = 1.0) -> None:
    if abs(scale - 1) > 0.005:
        top = top.resize((max(1, int(top.width * scale)), max(1, int(top.height * scale))), Image.BILINEAR)
    im.paste(top, (int(cx - top.width / 2), int(cy - top.height / 2)), top)


def text_card(text: str, size: int, fill, width: int = 960) -> Image.Image:
    f = fit(text, width, size)
    im = Image.new("RGBA", (W, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, size), text, font=f, anchor="mm", fill=(0, 0, 0, 170), stroke_width=20, stroke_fill=(0, 0, 0, 170))
    im = im.filter(ImageFilter.GaussianBlur(9))
    ImageDraw.Draw(im).text((W // 2, size), text, font=f, anchor="mm", fill=(*fill, 255), stroke_width=11, stroke_fill=(16, 18, 34, 255))
    return im


def gift_card() -> Image.Image:
    """The prize, drawn plainly: no logo."""
    s, w, h = 2, 430, 262
    im = Image.new("RGBA", ((w + 60) * s, (h + 60) * s), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([34 * s, 42 * s, (w + 34) * s, (h + 42) * s], 30 * s, fill=(0, 0, 0, 130))
    im = im.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30 * s, 30 * s, (w + 30) * s, (h + 30) * s], 30 * s, fill=(22, 112, 58, 255), outline=(255, 205, 64, 255), width=9 * s)
    d.text(((w / 2 + 30) * s, 118 * s), "$15", font=font(118 * s), anchor="mm", fill="white")
    d.text(((w / 2 + 30) * s, 222 * s), "ROBLOX GIFT CARD", font=fit("ROBLOX GIFT CARD", 370 * s, 44 * s), anchor="mm", fill=(255, 214, 64))
    return im.resize((w + 60, h + 60), Image.LANCZOS).rotate(4, resample=Image.BICUBIC, expand=True)


def steps_card(rows: list[tuple[str, str]], lit: int) -> Image.Image:
    """The claim steps, one row lit at a time."""
    im = Image.new("RGBA", (W, 470), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(rows):
        if i > lit:
            break
        y, on = 10 + i * 152, i == lit
        d.rounded_rectangle([120, y, W - 120, y + 138], 30, fill=(255, 255, 255, 250), outline=(255, 190, 30, 255) if on else (190, 195, 205, 255),
                            width=9 if on else 5)
        d.ellipse([142, y + 29, 222, y + 109], fill=(30, 140, 70, 255))
        d.text((182, y + 69), "123"[i] if i < 2 else "!", font=font(52), anchor="mm", fill="white")
        d.text((244, y + 44), a, font=fit(a, 690, 40), anchor="lm", fill=(20, 24, 40))
        d.text((244, y + 95), b, font=fit(b, 690, 40), anchor="lm", fill=(24, 120, 60))
    return im


def frames_of(clips: str, n: int) -> np.ndarray:
    p = sorted(glob.glob(f"{clips}/barrygrok-{ID}-{n:02d}-t*.mp4"))[-1]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={FPS},scale=720:1280:force_original_aspect_ratio=increase:"
                          "flags=lanczos,crop=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)


def shot(fr: np.ndarray, t: float, z: float = 1.0, x: float = .5, y: float = .45) -> Image.Image:
    f = Image.fromarray(fr[max(0, min(len(fr) - 1, int(t * FPS)))])
    w, h = 720 / z, 1280 / z
    l, u = min(max(720 * x - w / 2, 0), 720 - w), min(max(1280 * y - h / 2, 0), 1280 - h)
    return f.resize((W, H), Image.BICUBIC, box=(l, u, l + w, u + h)).filter(ImageFilter.UnsharpMask(2, 45, 2))


class Sound:
    def __init__(self) -> None:
        self.at: list[tuple[float, np.ndarray]] = []
        self.rng = np.random.default_rng(3)

    def add(self, t: float, x: np.ndarray) -> None:
        self.at.append((t, x))

    def note(self, t: float, midi: float, dur: float, gain: float, decay: float = 6, slide: float = 0) -> None:
        n = np.arange(int(SR * dur)) / SR
        f = 440 * 2 ** ((midi + slide * n / dur - 69) / 12)
        ph = 2 * np.pi * np.cumsum(f) / SR
        self.add(t, (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.exp(-n * decay) * np.minimum(1, n / .005) * gain)

    def tick(self, t: float, gain: float = .22) -> None:
        n = np.arange(int(SR * .035)) / SR
        self.add(t, (np.sin(2 * np.pi * 1900 * n) + .6 * self.rng.standard_normal(n.size)) * np.exp(-n * 190) * gain)

    def pop(self, t: float, gain: float = .35) -> None:
        n = np.arange(int(SR * .16)) / SR
        self.add(t, np.sin(2 * np.pi * (520 * np.exp(-n * 16) + 90) * n) * np.exp(-n * 22) * gain)

    def fanfare(self, t: float) -> None:
        for k, m in enumerate((60, 64, 67, 72)):
            self.note(t + k * .09, m, .5, .13, 4)
        for m in (60, 64, 67, 72, 76):
            self.note(t + .38, m, 1.6, .10, 1.9)

    def render(self, total: float) -> np.ndarray:
        out = np.zeros(int(SR * (total + 3)))
        for t, x in self.at:
            i = max(0, int(t * SR))
            out[i:i + x.size] += x[: out.size - i]
        return out[: int(SR * total)]


def ease(p: float) -> float:
    return 1 - (1 - min(1, max(0, p))) ** 3


def back(p: float) -> float:
    """Pop in with a small overshoot."""
    p = min(1, max(0, p)) - 1
    return 1 + 2.7 * p ** 3 + 1.7 * p ** 2


def say(who: str, words: str, path: str) -> tuple[list, float]:
    from autoclip import pronounce
    w = asyncio.run(g._say(pronounce.respell(words), g.VOICES[who], path))
    return w, w[-1][0] + w[-1][1]


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="give-")
    silent, snd, voices, script, starts = f"{work}/v.mp4", Sound(), [], [], []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    count = 0

    def emit(im: Image.Image) -> None:
        nonlocal count
        enc.stdin.write(im.convert("RGB").tobytes())
        count += 1

    def speak(who: str, words: str, t: float, dur: float | None = None) -> tuple[list, float]:
        """Queue a spoken line at t; returns its captions as (from, to, picture) and its length."""
        k = len(voices)
        mp3 = f"{work}/{k}.mp3"
        ws, end = say(who, words, mp3)
        voices.append((mp3, t))
        caps = []
        for j, (a, b, text) in enumerate(g.chunks(words, ws, max(dur or 0, end + .12))):
            g.caption(text, f"{work}/{k}-{j}.png", g.VOICES[who]["colour"])
            caps.append((t + a, t + b, Image.open(f"{work}/{k}-{j}.png").copy()))
        for a, b, text in g.clauses(words, ws, max(dur or 0, end + .12)):
            script.append(dict(t0=t + a + .25, t1=t + b - .2, text=text, who=who))
        return caps, end

    def captions(im: Image.Image, caps: list, t: float, y: int) -> None:
        for a, b, pic in caps:
            if a <= t < b:
                paste(im, pic, W / 2, y, 1 + .12 * max(0, 1 - (t - a) / .1))

    def the_wheel(fr: np.ndarray) -> None:
        still, big_out = hub(), {n: text_card(n, 96, (255, 255, 255), 600) for n in OUT}
        stamp = text_card("OUT!", 150, (255, 84, 84))
        plate = Image.new("RGBA", (2 * R - 30, 350), (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle([0, 0, plate.width - 1, 349], 46, fill=(16, 18, 34, 226), outline=(255, 84, 84, 255), width=9)
        shares, angle, blur = dict.fromkeys(FIVE, 1.0), 40.0, 0.0
        base = wheel(shares)

        def draw(t: float, scale: float = 1.0, caps=(), extra=None, bump: float = 0, zoom: float = 1.0) -> None:
            loop = 2 * (len(fr) / FPS - .3)
            s = (count / FPS) % loop
            im = shot(fr, s if s < loop / 2 else loop - s)
            paste(im, wheel_shadow, CX + 6, CY + 16, scale)
            disc = base.rotate(-angle, resample=Image.BICUBIC)
            if blur > 5:                                          # smear it while it is fast
                for k in (1, 2):
                    disc = Image.blend(disc, base.rotate(-angle + blur * k / 3, resample=Image.BICUBIC), 1 / (k + 1))
            paste(im, disc, CX, CY + bump, scale)
            if scale > .97:
                im.paste(still, (0, int(bump)), still)
            if extra:
                extra(im)
            captions(im, caps, t, 1052)
            if zoom > 1.004:
                w, h = W / zoom, H / zoom
                l, u = (W - w) * .62, (H - h) * .3
                im = im.resize((W, H), Image.BILINEAR, box=(l, u, l + w, u + h))
            emit(im)

        def react(clip: np.ndarray, who: str, words: str, a: float, b: float, z: float, x: float, y: float) -> None:
            """Cut to a close-up for a line."""
            caps, end = speak(who, words, count / FPS)
            n = round((end + .25) * FPS)
            for i in range(n):
                im = shot(clip, a + (b - a) * i / n, z * (1 + .05 * i / n), x, y)
                captions(im, caps, count / FPS, 430)
                emit(im)
        sh = Image.new("RGBA", (2 * R + 120, 2 * R + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([40, 40, 2 * R + 80, 2 * R + 80], fill=(0, 0, 0, 150))
        wheel_shadow = sh.filter(ImageFilter.GaussianBlur(20))

        t0 = count / FPS
        caps, end = speak("barry", "Here are the final five!", t0 + .1)
        snd.pop(t0 + .05, .5)
        for i in range(int((end + .3) * FPS)):
            draw(count / FPS, back(i / FPS / .4), caps)
        kevin, pair = frames_of(clips, 7), frames_of(clips, 8)
        react(pair, "barry", "If it lands on you, you're out!", .2, 2.2, 1.5, .27, .52)
        talk = {2: (kevin, "kevin", "I can't look!", 2.9, 5.2, 1.5, .5, .53), 3: (pair, "barry", "Final two. Don't blink!", 1.2, 3.4, 1.12, .5, .6)}
        for k, gone in enumerate(OUT):
            if k in talk:
                react(*talk[k])
            spin = (1.9, 1.7, 1.7, 3.3)[k]
            a, total, mid = 0.0, sum(shares.values()), 0.0
            for name in FIVE:
                w = 360 * shares.get(name, 0) / total
                if name == gone:
                    mid = a + w * (.5 if k < 3 else .93)        # the last spin nearly stops on the winner's side
                    half = w
                a += w
            goal = -mid % 360
            start = angle % 360
            turn = (goal - start) % 360 + 360 * (3, 3, 3, 4)[k]
            prev, last = start, int(start // 36)
            for i in range(int(spin * FPS)):
                angle = start + turn * ease((i + 1) / (spin * FPS)) if k < 3 else start + turn * (1 - (1 - (i + 1) / (spin * FPS)) ** 3.6)
                if int(angle // 36) != last:
                    last = int(angle // 36)
                    snd.tick(count / FPS)
                speed = angle - prev
                prev = angle
                blur = speed
                draw(count / FPS, zoom=1.16 if k == 1 else 1 + (.06 if k < 3 else .16) * (i / (spin * FPS)) ** 2, bump=(2 if i % 2 else -2) if speed > 12 else 0)
            blur, view = 0.0, (1.06, 1.16, 1.06, 1.16)[k]
            t0 = count / FPS                                      # landed
            base = wheel(shares, gone, False)
            snd.pop(t0, .55)
            snd.note(t0 + .02, 58, .4, .16, 5, -7)
            hold = 1.15

            def landed(im: Image.Image, t0=t0, gone=gone) -> None:
                p = count / FPS - t0
                paste(im, plate, CX, CY, back(p / .16))
                paste(im, big_out[gone], CX, CY - 72, back(p / .16))
                if p > .12:
                    paste(im, stamp, CX, CY + 76, back((p - .12) / .16))
            for i in range(int(hold * FPS)):
                draw(count / FPS, zoom=view, extra=landed, bump=8 * math.exp(-i / 2.5) * (-1) ** i)
            left = [n for n in FIVE if n in shares and n != gone]
            a0, old = angle, dict(shares)
            for i in range(9):                                    # the others grow into the gap
                p = ease((i + 1) / 9)
                shares = {n: (1.0 if n in left else max(1e-4, 1 - p)) for n in old}
                base = wheel(shares, gone)
                angle = a0 + 5 * p
                draw(count / FPS, zoom=view)
            shares = dict.fromkeys(left, 1.0)
            base = wheel(shares)
        react(pair, "mia", "No way!", 3.9, 5.8, 1.08, .5, .6)

    for n, lines in SCENES:
        fr = frames_of(clips, n)
        starts.append(count / FPS)
        if n == 4:
            the_wheel(fr)
            continue
        name = text_card(WINNER, 150, (255, 255, 255), 740) if n == 3 else None
        wins = text_card("WINS!", 120, (255, 214, 64)) if n == 3 else None
        if n == 3:
            snd.fanfare(count / FPS)
        prize = gift_card()
        if n in (1,):
            snd.fanfare(count / FPS + .75)
        rows = [("REPLY to the pinned comment", "with the code that is in it"), ("EMAIL within 7 days", EMAIL),
                ("UNDER 18?", "Use a parent's or guardian's email")]
        for k, (who, words, a, b, z, x, y, cy, hold) in enumerate(lines):
            t0 = count / FPS
            caps, end = speak(who, words, t0, 0)
            dur = end + .12 + hold
            if caps:
                caps[-1] = (caps[-1][0], t0 + dur, caps[-1][2])
            card = steps_card(rows, k) if n == 5 else None
            if card:
                snd.pop(t0, .4)
            for i in range(round(dur * FPS)):
                t = i / FPS
                im = shot(fr, a + (b - a) * min(1, t / dur), z * (1 + .025 * t / dur), x, y)
                if name:
                    p = t / .28
                    paste(im, name, W / 2, 470, back(p) * (1 + .025 * math.sin(t * 7)))
                    if t > .3:
                        paste(im, wins, W / 2, 650, back((t - .3) / .2))
                if n == 1 and k == 1 and t > .5:
                    paste(im, prize, 740, 690, back((t - .5) / .2))
                if card:
                    paste(im, card, W / 2, 250 + 235, 1)
                if cy:
                    captions(im, caps, count / FPS, cy)
                emit(im)
    enc.stdin.close()
    enc.wait()
    total = count / FPS
    g.bed(total, starts, f"{work}/bed.wav")
    fx = snd.render(total)
    with wave.open(f"{work}/fx.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(fx, -1, 1) * 32767).astype("<i2").tobytes())
    args, fc = ["-i", silent, "-i", f"{work}/bed.wav", "-i", f"{work}/fx.wav"], []
    for k, (mp3, t) in enumerate(voices):
        args += ["-i", mp3]
        fc.append(f"[{k + 3}:a]aresample=48000,volume=1.6,adelay={int(t * 1000)}:all=1[s{k}]")
    fc.append("".join(f"[s{k}]" for k in range(len(voices))) + f"amix={len(voices)}:normalize=0,apad,atrim=0:{total:.3f},asplit[n][nk]")
    fc.append("[1:a]volume=1.5[bed];[bed][nk]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[bd]")
    fc.append("[n][bd][2:a]amix=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
    print(f"{total:.1f} s")
    return script


def check(path: str, script: list[dict], about: str = "") -> float:
    import re
    import statistics
    from autoclip.visual_qa import review
    ctx = ("Giveaway winner announcement Short in the look of a real Roblox game: classic blocky avatars with flat printed faces that never "
           "move, also when they speak. Barry hosts (green bowler, brown moustache, green apron); Kevin has a pink lampshade hat; Mia has "
           "purple hair. Five real entrants' YouTube handles are on a prize wheel. The name the red pointer on the right lands on is OUT, and "
           f"the last one left, {WINNER}, wins. Then the claim steps, then a purple impostor whose fake moustache falls off. Names on a "
           "spinning wheel are at any angle and blurred while it turns; that is expected. The line over the winner's title card has no caption on purpose, "
           "because the title says it. Check that the winner's name, the claim steps and "
           "the email address are easy to read.")
    runs = []
    for _ in range(3):
        _, r = review(path, kind="Roblox-style 3D giveaway Short with captions", context=about or ctx, script=script, frames=28, fatal=True)
        m = re.search(r"score (\d+)/10", r)
        runs.append((int(m.group(1)) if m else 0, r))
    med = statistics.median(s for s, _ in runs)
    if sum("FATAL:" in r for _, r in runs) >= 2:
        med = min(med, 3)
    print(f"QA reviewer: median {med}/10 over {[s for s, _ in runs]}\n" + "\n".join(r for _, r in runs))
    return med


DESCRIPTION = f"""Congratulations {WINNER}! You won the $15 Roblox gift card in Barry's December 4-22 giveaway.

HOW TO CLAIM (within 7 days):
1. Reply to the pinned comment on this Short with the code that is in it, from your own YouTube account.
2. Email {EMAIL} from your own email. If you're under 18, use a parent's or guardian's email.
The gift card code is only ever sent to that email. If it isn't claimed in time, the next name drawn wins.

All five finalists qualified under the rules. The winner was drawn at random before this video was made; the wheel shows the result.
Barry never asks for passwords, payment or your address, and never messages you on other apps. Anyone else who says you won is a scam.
Full rules: https://github.com/mochimosh101/leonida-clips/blob/main/docs/giveaway-rules-roblox.md

Not sponsored, endorsed or run by YouTube or Roblox Corporation.
#Roblox #RobloxGiveaway #Shorts"""


def main() -> int:
    clips, out = sys.argv[1:3]
    if "--post" in sys.argv:
        import yaml
        from autoclip import youtube
        cfg = yaml.safe_load(open(os.path.join(g.ROOT, "config.roblox.yaml")))
        vid = youtube.upload(out, "Final 5... who won the December 4-22 giveaway? 🎁 #roblox #shorts", DESCRIPTION,
                             ["Spawn Point", "Barry", "roblox giveaway", "roblox gift card", "roblox animation", "winner"] + cfg["youtube"]["base_tags"],
                             cfg["youtube"], synthetic_label=False)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        json.dump({"youtube_id": vid}, open(os.path.join(os.path.dirname(out), "giveaway-posted.json"), "w"))
        return 0
    script = build(clips, out)
    check(out, script)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
