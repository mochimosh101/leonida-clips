"""Barry's New Year giveaway winner Short: clips from the giant hedgehog story, with the name and the card drawn here.

python -m skits.grok_winner <clips dir> <out.mp4>            cut and check
python -m skits.grok_winner <clips dir> <out.mp4> --post     upload that same file
"""
from __future__ import annotations

import asyncio
import glob
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from skits import grok_story as g
from skits.story_score import score

W, H, FPS = 1080, 1920, 30
STORY, WINNER = "2701020900", "@Imfindingu"
WATCHED = "ca29a718fa6ba6bfb2e1bf2023434d000ab3981c7b40977d5d365b9a76c5b82c"         # sha256 of the cut whose frames were looked at: nothing else may be posted
TITLE = "The WINNER of Barry's New Year giveaway is... 🎉 #roblox #shorts"
GOLD, WHITE = (255, 214, 64), (255, 255, 255)
# clip, words, from, to, back and forth, zoom, x, y, captions, hold
LINES = [("01-t1", "We have a winner for my New Year giveaway!", .8, 3.7, False, 1.0, .5, .45, True, .1),
         ("01-t1", "Congratulations! You win a fifteen dollar Roblox gift card!", 2.25, 3.7, True, 1.0, .5, .45, False, .7),
         ("10-t2", "Find my comment under this Short for how to claim!", 4.75, 5.95, False, 1.0, .5, .45, False, .1),
         ("05-t2", "You have seven days!", 3.4, 4.7, False, 1.15, .4, .5, False, .5),
         ("03-t1", "And thank you to everyone who commented!", 4.9, 5.95, True, 1.0, .5, .45, True, 1.0)]


def font(size: int):
    return ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-ExtraBold.ttf"), size)


def fit(text: str, width: int, size: int):
    while font(size).getlength(text) > width:
        size -= 2
    return font(size)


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


def shot(fr: np.ndarray, t: float, z: float = 1.0, x: float = .5, y: float = .45) -> Image.Image:
    f = Image.fromarray(fr[max(0, min(len(fr) - 1, int(t * FPS)))])
    w, h = 720 / z, 1280 / z
    l, u = min(max(720 * x - w / 2, 0), 720 - w), min(max(1280 * y - h / 2, 0), 1280 - h)
    return f.resize((W, H), Image.BICUBIC, box=(l, u, l + w, u + h)).filter(ImageFilter.UnsharpMask(2, 45, 2))


def back(p: float) -> float:
    """Pop in with a small overshoot."""
    p = min(1, max(0, p)) - 1
    return 1 + 2.7 * p ** 3 + 1.7 * p ** 2


def plate(text: str, size: int, fill) -> Image.Image:
    f = fit(text, 760, size)
    w, h = int(f.getlength(text)) + 76, size + 46
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w * 2 - 5, h * 2 - 5], h, fill=(16, 18, 34, 230), outline=(255, 205, 64, 255), width=8)
    d.text((w, h), text, font=font(f.size * 2), anchor="mm", fill=fill)
    return im.resize((w, h), Image.LANCZOS)


def frames_of(clips: str, key: str) -> np.ndarray:
    p = glob.glob(f"{clips}/barrygrok-{STORY}-{key}-*.mp4")[0]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={FPS},scale=720:1280:force_original_aspect_ratio=increase:"
                          "flags=lanczos,crop=720:1280", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="win-")
    silent, voices, script, starts, hits, count, rng = f"{work}/v.mp4", [], [], [], [], 0, np.random.default_rng(5)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    name, wins, prize = text_card(WINNER, 150, WHITE, 900), text_card("WINS!", 130, GOLD), gift_card()
    prize = prize.resize((int(prize.width * .8), int(prize.height * .8)), Image.LANCZOS)
    find, under, days = plate("Find my comment", 78, WHITE), plate("under this Short", 78, GOLD), plate("7 days to claim", 84, GOLD)
    paper = [(rng.uniform(0, W), rng.uniform(-900, 0), rng.uniform(260, 620), rng.uniform(0, 6), int(rng.integers(5)), rng.uniform(12, 24))
             for _ in range(110)]
    colours = [(255, 205, 64), (236, 76, 92), (66, 170, 255), (62, 196, 112), (255, 255, 255)]
    for k, (key, words, a, b, swing, z, x, y, show, hold) in enumerate(LINES):
        fr, t0, mp3 = frames_of(clips, key), count / FPS, f"{work}/{k}.mp3"
        ws = asyncio.run(g._say(words, g.VOICES["barry"], mp3))
        end = ws[-1][0] + ws[-1][1]
        dur = end + .12 + hold
        voices.append((mp3, t0))
        starts.append(t0)
        caps = []
        for j, (p, q, text) in enumerate(g.chunks(words, ws, dur) if show else ()):
            g.caption(text, f"{work}/{k}-{j}.png", g.VOICES["barry"]["colour"])
            caps.append((p, q, Image.open(f"{work}/{k}-{j}.png").copy()))
        script += [dict(t0=t0 + p + .3, t1=t0 + q - .3, text=text, who="barry") for p, q, text in g.clauses(words, ws, dur)]
        at = lambda word: next(w[0] for w in ws if w[2].lower().startswith(word))  # noqa: E731,B023
        pops = [(0, name, W / 2, 1370), (.3, wins, W / 2, 1520)] if k == 1 else []
        if k == 1:
            hits.append(t0 + .05)
            pops.append((at("you") + .1, prize, 222, 1010))
        if k == 2:
            pops = [(.1, find, W / 2, 1340), (at("under"), under, W / 2, 1480)]
        if k == 3:
            pops = [(.1, days, W / 2, 1420)]
        for i in range(round(dur * FPS)):
            t = i / FPS
            s = t * .8 % (2 * (b - a)) if swing else 0
            im = shot(fr, a + (min(s, 2 * (b - a) - s) if swing else (b - a) * t / dur), z * (1 + .03 * t / dur), x, y)
            if k:                                          # paper confetti from the big moment on
                d, now = ImageDraw.Draw(im), count / FPS - starts[1]
                for px, py, v, ph, c, r in paper:
                    cy = py + v * now
                    cy = cy if cy < H else (cy - H) % (H + 900) - 900
                    if cy > -30:
                        cx, w = px + 40 * math.sin(now * 2 + ph), r * abs(math.cos(now * 5 + ph)) + 3
                        d.polygon([(cx - w, cy - r * .5), (cx + w, cy - r * .3), (cx + w, cy + r * .5), (cx - w, cy + r * .3)], fill=colours[c])
            for s0, pic, cx, cy in pops:
                if t >= s0:
                    paste(im, pic, cx, cy, back((t - s0) / .22) * (1 + .015 * math.sin(t * 6)))
            for p, q, pic in caps:
                if p <= t < q:
                    paste(im, pic, W / 2, 1300, 1 + .12 * max(0, 1 - (t - p) / .1))
            enc.stdin.write(im.convert("RGB").tobytes())
            count += 1
    enc.stdin.close()
    enc.wait()
    total = count / FPS
    score(total, [(0, "town"), (starts[1], "town")], starts, hits, f"{work}/bed.wav")
    args, fc = ["-i", silent, "-i", f"{work}/bed.wav"], []
    for k, (mp3, t) in enumerate(voices):
        args += ["-i", mp3]
        fc.append(f"[{k + 2}:a]aresample=48000,volume=1.6,adelay={int(t * 1000)}:all=1[s{k}]")
    fc.append("".join(f"[s{k}]" for k in range(len(voices))) + f"amix={len(voices)}:normalize=0,apad,atrim=0:{total:.3f},asplit[n][nk]")
    fc.append("[1:a]volume=1.5[bed];[bed][nk]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[bd]")
    fc.append("[n][bd]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
    print(f"{total:.1f} s")
    return script


DESCRIPTION = f"""Congratulations {WINNER}! You won the $15 Roblox digital gift card in Barry's New Year giveaway (December 24 to January 1).

HOW TO CLAIM: find the comment from @SpawnPointBarry under this Short and follow its steps within 7 days of that comment. If you're under 18, ask a parent or guardian first and use their email.
Barry never asks for passwords, payment or your address, and never messages you on other apps. Anyone else who says you won is a scam.
Thank you to everyone who commented!
Full rules: https://github.com/mochimosh101/leonida-clips/blob/main/docs/giveaway-rules-roblox-newyear.md

Not sponsored, endorsed or run by YouTube or Roblox Corporation.
#Roblox #RobloxGiveaway #Shorts"""


def main() -> int:
    clips, out = sys.argv[1:3]
    if "--post" in sys.argv:
        if hashlib.sha256(open(out, "rb").read()).hexdigest() != WATCHED:
            raise SystemExit("not the file that was watched; nothing posted")
        import yaml
        from autoclip import youtube
        cfg = yaml.safe_load(open(os.path.join(g.ROOT, "config.roblox.yaml")))
        vid = youtube.upload(out, TITLE, DESCRIPTION, ["Spawn Point", "Barry", "roblox giveaway", "roblox gift card", "winner", "roblox animation"]
                             + cfg["youtube"]["base_tags"], cfg["youtube"], synthetic_label=False)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        json.dump({"youtube_id": vid}, open(os.path.join(os.path.dirname(out), "winner-posted.json"), "w"))
        return 0
    script = build(clips, out)
    from autoclip.code_qa import review
    print(review(out, script=script))
    print("sha256", hashlib.sha256(open(out, "rb").read()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
