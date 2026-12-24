"""Barry's New Year giveaway announcement: five Grok clips, with the title and entry steps drawn here.

python -m skits.grok_newyear <clips dir> <out.mp4>            cut and review
python -m skits.grok_newyear <clips dir> <out.mp4> --post     upload that same file
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image

from skits import grok_giveaway as v
from skits import grok_story as g

FPS, W, H = v.FPS, v.W, v.H
TITLE = "Barry, don't touch that string! NEW YEAR GIVEAWAY 🎆 #roblox #shorts"
# clip, who, words, from, to, zoom, x, y, caption height, extra hold, what is drawn on top
LINES = [
    (1, "kevin", "Barry, what's this string?", .1, 2.2, 1.0, .5, .45, 320, 0, ""),
    (1, "barry", "Kevin. Do not light that!", 2.0, 3.4, 1.9, .47, .29, 420, 0, ""),
    (1, "kevin", "Too late!", 3.4, 4.45, 1.05, .53, .48, 1290, .5, "launch"),
    (2, "barry", "Well, while I'm up here.", .2, 1.6, 1.0, .5, .45, 1290, .0, ""),
    (2, "barry", "New Year giveaway!", 1.6, 3.4, 1.38, .5, .59, 0, .5, "title"),
    (5, "barry", "Comment on three different Shorts of mine.", .0, 1.6, 1.0, .5, .45, 640, .1, "step0"),
    (6, "barry", "You could win a Roblox gift card.", .3, 1.9, 1.35, .46, .49, 1290, .25, "prize"),
    (5, "mia", "Do likes count?", .95, 1.7, 1.62, .8, .6, 480, .1, ""),
    (2, "barry", "No.", .6, 1.4, 1.95, .5, .54, 1290, .15, ""),
    (5, "barry", "But my favorite comments?", .6, 1.7, 1.75, .24, .6, 480, 0, ""),
    (2, "barry", "Bonus chances!", 2.2, 3.4, 1.6, .5, .55, 1290, .2, ""),
    (5, "kevin", "When's it end?", .1, .9, 1.0, .5, .45, 860, .2, "step2"),
    (5, "barry", "January first!", .9, 1.7, 1.0, .5, .45, 860, .5, "step2"),
    (6, "barry", "Somebody fetch a ladder!", 4.6, 5.9, 1.35, .5, .51, 1290, .1, ""),
    (4, "barry", "Too late, Kevin!", .4, 4.2, 1.0, .5, .45, 330, .3, "fall"),
    (5, "mia", "Happy New Year!", 2.25, 3.6, 1.0, .5, .45, 480, .15, "crash"),
    (5, "barry", "I said ladder.", 3.4, 5.9, 1.0, .5, .45, 480, 1.0, ""),
]
ROWS = [("COMMENT on 3 different Shorts", "from now until January 1"), ("WIN a $15 Roblox gift card", "random draw on January 2"),
        ("FREE, AGES 13+", "full rules in the description")]


def tan_arms(im: Image.Image, wide: bool) -> Image.Image:
    """The bits of his arms in the snow came out yellow like Kevin's: cover them with snow."""
    a = np.asarray(im).copy()
    lo = a[int(H * .62):]
    r, gr, b = (lo[..., k].astype(np.int16) for k in range(3))
    xs = np.zeros(r.shape, bool)
    xs[:, int(W * (.18 if wide else .33)):int(W * (.85 if wide else .68))] = True
    m = Image.fromarray((xs & (r > 110) & (b * 2 < r)).astype(np.uint8) * 255).filter(v.ImageFilter.GaussianBlur(2))
    k = (np.asarray(m).astype(np.float32) / 255)[..., None]
    lo[:] = lo * (1 - k) + (r[..., None] * np.array([.93, .95, 1.0], np.float32)) * k
    return Image.fromarray(a)


def snowfall(im: Image.Image, t: float, size: float) -> Image.Image:
    """It already snows lightly in the shots Grok made with a clear sky, so the deep snow later belongs to the same night."""
    d = v.ImageDraw.Draw(im, "RGBA")
    for k in range(90):
        a, b, c = (k * .618034) % 1, (k * .754878) % 1, (k * .569840) % 1
        r = (2 + 5 * c) * size
        x = (a * W + 30 * np.sin(t * 1.3 + k) + 25 * t) % W
        y = (b * H + t * (150 + 230 * c)) % H
        d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 248, 255, int(110 + 100 * c)))
    return im


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="ny-")
    silent, snd, voices, script, starts, count = f"{work}/v.mp4", v.Sound(), [], [], [], 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    fr = {n: v.frames_of(clips, n) for n in (1, 2, 4, 5, 6)}
    big = [v.text_card("NEW YEAR", 150, (255, 255, 255), 800), v.text_card("GIVEAWAY!", 150, (255, 214, 64), 800)]
    prize = v.gift_card()
    last = 0
    for k, (n, who, words, a, b, z, x, y, cy, hold, extra) in enumerate(LINES):
        t0, mp3 = count / FPS, f"{work}/{k}.mp3"
        ws, end = v.say(who, words, mp3)
        late = .5 if extra == "crash" else 0          # let the snow settle before Mia speaks
        ws, end = [[w[0] + late, *w[1:]] for w in ws], end + late
        dur = end + .12 + hold
        voices.append((mp3, t0 + late))
        caps = []
        for j, (p, q, text) in enumerate(g.chunks(words, ws, dur)):
            g.caption(text, f"{work}/{k}-{j}.png", g.VOICES[who]["colour"])
            caps.append((p, q, Image.open(f"{work}/{k}-{j}.png").copy()))
        for p, q, text in g.clauses(words, ws, dur):
            script.append(dict(t0=t0 + max(p, late) + .3, t1=t0 + q - .3, text=text, who=who))
        if n != last:
            starts.append(t0)
        last = n
        if extra == "title":
            snd.fanfare(t0)
        if extra.startswith("step") and extra != LINES[k - 1][-1]:
            snd.pop(t0 + .05, .45)
        if extra in ("launch", "crash"):                     # rocket whoosh, or the thud into the snow
            m = np.arange(int(v.SR * 1.4)) / v.SR
            hiss = np.convolve(snd.rng.standard_normal(m.size), np.ones(24) / 24, mode="same")
            if extra == "launch":
                snd.add(t0 + .15, hiss * np.minimum(1, m / .15) * np.exp(-m * 1.7) * 1.5)
            else:
                hit = t0
                snd.add(hit, (hiss * 1.6 + np.sin(2 * np.pi * (45 + 70 * np.exp(-m * 20)) * m) * .7) * np.exp(-m * 9))
        card = v.steps_card(ROWS, int(extra[-1])) if extra.startswith("step") else None
        for i in range(round(dur * FPS)):
            t = i / FPS
            at = a + (b - a) * min(1, t / dur)
            flash = max(0.0, 1 - t / .12) if extra == "crash" else 0.0
            im = v.shot(fr[n], at, z * (1 + .03 * t / dur), x, y)
            if n == 5 and at > 2.6:
                im = tan_arms(im, False)
            if n != 5:
                im = snowfall(im, count / FPS, 1 if n == 1 else .8)
            if flash:
                im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), .8 * flash)
            if extra == "title":
                v.paste(im, big[0], W / 2, 310, v.back(t / .2))
                v.paste(im, big[1], W / 2, 465, v.back(t / .2))
            if card:
                v.paste(im, card, W / 2, 485)
            if extra == "prize" and t > .3:
                v.paste(im, prize, 265, 740, v.back((t - .3) / .2) * (.62 + .015 * np.sin(t * 6)))
            for p, q, pic in caps if cy else ():
                if max(p, late) <= t < q:
                    v.paste(im, pic, W / 2 - (170 if extra == "launch" else 0), cy, (.86 if cy > 1200 else 1) + .12 * max(0, 1 - (t - p) / .1))
            enc.stdin.write(im.convert("RGB").tobytes())
            count += 1
    enc.stdin.close()
    enc.wait()
    total = count / FPS
    g.bed(total, starts, f"{work}/bed.wav")
    with wave.open(f"{work}/fx.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(v.SR)
        w.writeframes((np.clip(snd.render(total), -1, 1) * 32767).astype("<i2").tobytes())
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


CONTEXT = ("New Year giveaway announcement as a comedy sketch in the look of a real Roblox game: classic blocky avatars with flat printed faces "
           "that do not talk along; Barry's switches to a panicked one when he falls, on purpose. Green captions are Barry (green bowler, brown moustache, green apron), yellow is Kevin (pink "
           "lampshade hat), pink is Mia (purple hair). Kevin launches Barry on a giant firework, Barry explains the giveaway hanging from a "
           "cloud while the others shout up from the street, then he falls head first into the snow. It snows more and more all night, so the street is deep in snow by the time he explains the rules. The big title says the line itself, so that line has no caption on purpose. A line may play over the person "
           "being spoken to. Check that the entry steps are easy to read.")


def main() -> int:
    clips, out = sys.argv[1:3]
    if "--post" in sys.argv:
        import yaml
        from autoclip import youtube
        cfg = yaml.safe_load(open(os.path.join(g.ROOT, "config.roblox.yaml")))
        desc = ("Kevin lit the string. So here is Barry's New Year giveaway, live from a cloud.\n\n"
                + cfg["giveaway_newyear"]["description"].strip() + "\n\n#Roblox #RobloxGiveaway #Shorts")
        vid = youtube.upload(out, TITLE, desc, ["Spawn Point", "Barry", "roblox giveaway", "roblox gift card", "new year", "roblox animation"]
                             + cfg["youtube"]["base_tags"], cfg["youtube"], synthetic_label=False)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        json.dump({"youtube_id": vid}, open(os.path.join(os.path.dirname(out), "giveaway-posted.json"), "w"))
        return 0
    v.check(out, build(clips, out), CONTEXT)
    return 0


v.ID = "2612241800"
if __name__ == "__main__":
    raise SystemExit(main())
