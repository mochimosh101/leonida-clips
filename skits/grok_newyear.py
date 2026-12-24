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
    (1, "kevin", "Barry, what does this string do?", .1, 2.2, 1.0, .5, .45, 320, 0, ""),
    (1, "barry", "Kevin. Do not light that!", 2.0, 3.6, 1.45, .45, .42, 350, 0, ""),
    (1, "kevin", "Too late!", 3.7, 6.0, 1.0, .5, .45, 1300, .8, "launch"),
    (2, "barry", "While I'm up here. New Year giveaway!", .2, 2.7, 1.0, .5, .45, 1290, .3, "title"),
    (2, "barry", "Comment on three different videos of mine.", 2.6, 4.2, 1.0, .5, .45, 1290, .1, "step0"),
    (2, "barry", "You could win a Roblox gift card.", 4.0, 5.9, 1.0, .5, .45, 1290, .2, "step1"),
    (3, "mia", "Do likes count?", .2, 1.6, 1.5, .75, .58, 480, .05, ""),
    (2, "barry", "No. But my favorite comments get bonus chances.", .6, 3.4, 1.55, .5, .52, 330, .1, ""),
    (3, "kevin", "When does it end?", .8, 2.0, 1.5, .25, .58, 480, .05, ""),
    (2, "barry", "January first. Somebody fetch a ladder!", 3.0, 5.9, 1.0, .5, .45, 1290, .1, "step2"),
    (3, "mia", "He's coming down!", 1.1, 3.6, 1.0, .5, .45, 480, .35, "crash"),
    (3, "barry", "I said ladder, Kevin.", 3.9, 5.9, 1.25, .5, .66, 480, .9, ""),
]
ROWS = [("COMMENT on 3 different Shorts", "from now until January 1"), ("WIN a $15 Roblox gift card", "random draw on January 2"),
        ("FREE, AGES 13+", "full rules in the description")]


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="ny-")
    silent, snd, voices, script, starts, count = f"{work}/v.mp4", v.Sound(), [], [], [], 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    fr = {n: v.frames_of(clips, n) for n in (1, 2, 3)}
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
            script.append(dict(t0=t0 + p + .25, t1=t0 + q - .2, text=text, who=who))
        if n != last:
            starts.append(t0)
        last = n
        if extra == "title":
            snd.fanfare(t0 + end * .5)
        if extra.startswith("step"):
            snd.pop(t0 + .05, .45)
        if extra in ("launch", "crash"):                     # rocket whoosh, or the thud into the snow
            m = np.arange(int(v.SR * 1.4)) / v.SR
            hiss = np.convolve(snd.rng.standard_normal(m.size), np.ones(24) / 24, mode="same")
            if extra == "launch":
                snd.add(t0 + .15, hiss * np.minimum(1, m / .15) * np.exp(-m * 1.7) * 1.5)
            else:
                hit = t0 + dur * .62
                snd.add(hit, (hiss * 1.6 + np.sin(2 * np.pi * (45 + 70 * np.exp(-m * 20)) * m) * .7) * np.exp(-m * 9))
        card = v.steps_card(ROWS, int(extra[-1])) if extra.startswith("step") else None
        for i in range(round(dur * FPS)):
            t = i / FPS
            at, flash = a + (b - a) * min(1, t / dur), 0.0
            if extra == "crash":                              # the fall itself is too quick to show: cut from the sky to the thud
                p = t / dur
                at = 1.1 + 1.0 * p / .62 if p < .62 else 3.02 + 1.0 * (p - .62) / .38
                flash = max(0.0, 1 - (p - .62) * dur / .12) if p >= .62 else 0.0
            im = v.shot(fr[n], at, z * (1 + .03 * t / dur), x, y)
            if flash:
                im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), .8 * flash)
            if extra == "title" and t > end * .5:
                p = t - end * .5
                v.paste(im, big[0], W / 2, 330, v.back(p / .2))
                if p > .15:
                    v.paste(im, big[1], W / 2, 500, v.back((p - .15) / .2))
            if card:
                v.paste(im, card, W / 2, 485)
            if extra == "step1" and t > .3:
                v.paste(im, prize, 805, 800, v.back((t - .3) / .2) * .68)
            for p, q, pic in caps:
                if p <= t < q:
                    v.paste(im, pic, W / 2, cy, 1 + .12 * max(0, 1 - (t - p) / .1))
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
           "cloud while the others shout up from the street, then he falls head first into a pile of snow. A line may play over the person "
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
