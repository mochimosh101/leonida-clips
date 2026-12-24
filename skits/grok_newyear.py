"""Barry's New Year giveaway announcement: three Grok clips, with the title and entry steps drawn here.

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
    (1, "barry", "Kevin. Do not light that!", 2.0, 3.6, 2.1, .44, .36, 420, 0, ""),
    (1, "kevin", "Too late!", 3.65, 5.1, 1.25, .6, .55, 330, .6, "launch"),
    (2, "barry", "Well, while I'm up here.", .2, 1.6, 1.0, .5, .45, 1290, .0, ""),
    (2, "barry", "New Year giveaway!", 1.6, 3.4, 1.15, .5, .5, 0, .5, "title"),
    (3, "barry", "Comment on three different Shorts of mine.", .0, 1.2, 1.0, .5, .45, 640, .1, "step0"),
    (2, "barry", "You could win a Roblox gift card.", 2.0, 4.2, 1.3, .66, .52, 1290, .25, "prize"),
    (3, "mia", "Do likes count?", 1.0, 1.9, 1.62, .8, .58, 480, .1, ""),
    (2, "barry", "No. But my favorite comments get bonus chances.", .6, 3.4, 1.95, .5, .54, 1290, .1, ""),
    (3, "kevin", "When does it end?", .1, .9, 1.0, .5, .45, 800, .2, "step2"),
    (3, "barry", "January first!", .9, 1.9, 1.0, .5, .45, 800, .5, "step2"),
    (2, "barry", "Somebody fetch a ladder!", .8, 3.2, 1.12, .5, .48, 1290, .1, ""),
    (4, "barry", "Too late, Kevin!", .4, 4.2, 1.0, .5, .45, 330, .3, "fall"),
    (3, "mia", "Happy New Year!", 3.4, 4.6, 1.0, .5, .45, 480, .15, "crash"),
    (3, "barry", "I said ladder.", 4.2, 5.9, 1.0, .5, .5, 480, 1.0, ""),
]
ROWS = [("COMMENT on 3 different Shorts", "from now until January 1"), ("WIN a $15 Roblox gift card", "random draw on January 2"),
        ("FREE, AGES 13+", "full rules in the description")]


def darker_legs(im: Image.Image) -> Image.Image:
    """The legs in the snow came out a brighter green than the trousers he wears everywhere else."""
    a = np.asarray(im).copy()
    box = a[700:1500, 330:760]
    r, gr, b = (box[..., k].astype(np.int16) for k in range(3))
    m = Image.fromarray(((gr > r * 1.7) & (gr > b * 1.6) & (gr > 45)).astype(np.uint8) * 255).filter(v.ImageFilter.GaussianBlur(2))
    k = (np.asarray(m).astype(np.float32) / 255)[..., None]
    a[700:1500, 330:760] = box * (1 - k) + box * np.array([.75, .62, .8], np.float32) * k
    return Image.fromarray(a)


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="ny-")
    silent, snd, voices, script, starts, count = f"{work}/v.mp4", v.Sound(), [], [], [], 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    fr = {n: v.frames_of(clips, n) for n in (1, 2, 3, 4)}
    big = [v.text_card("NEW YEAR", 150, (255, 255, 255), 800), v.text_card("GIVEAWAY!", 150, (255, 214, 64), 800)]
    prize = v.gift_card()
    last = 0
    for k, (n, who, words, a, b, z, x, y, cy, hold, extra) in enumerate(LINES):
        t0, mp3 = count / FPS, f"{work}/{k}.mp3"
        ws, end = v.say(who, words, mp3)
        dur = end + .12 + hold
        voices.append((mp3, t0))
        caps = []
        for j, (p, q, text) in enumerate(g.chunks(words, ws, dur)):
            g.caption(text, f"{work}/{k}-{j}.png", g.VOICES[who]["colour"])
            caps.append((p, q, Image.open(f"{work}/{k}-{j}.png").copy()))
        for p, q, text in g.clauses(words, ws, dur):
            script.append(dict(t0=t0 + p + .4, t1=t0 + max(p + .5, q - .45), text=text, who=who))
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
            if n == 3 and at > 3:
                im = darker_legs(im)
            if flash:
                im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), .8 * flash)
            if extra == "title":
                v.paste(im, big[0], W / 2, 330, v.back(t / .2))
                v.paste(im, big[1], W / 2, 500, v.back(t / .2))
            if card:
                v.paste(im, card, W / 2, 485)
            if extra == "prize" and t > .3:
                v.paste(im, prize, 755, 800, v.back((t - .3) / .2) * (.86 + .03 * np.sin(t * 6)))
            for p, q, pic in caps if cy else ():
                if p <= t < q:
                    v.paste(im, pic, W / 2, cy, (.86 if cy > 1200 else 1) + .12 * max(0, 1 - (t - p) / .1))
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
           "that never move, also when they speak. Green captions are Barry (green bowler, brown moustache, green apron), yellow is Kevin (pink "
           "lampshade hat), pink is Mia (purple hair). Kevin launches Barry on a giant firework, Barry explains the giveaway hanging from a "
           "cloud while the others shout up from the street, then he falls head first into a pile of snow. The big title says the line itself, so that line has no caption on purpose. A line may play over the person "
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
