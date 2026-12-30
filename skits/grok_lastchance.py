"""Barry's "last chance" Short for the New Year giveaway: two Grok clips, with the title and the prize card drawn here.

python -m skits.grok_lastchance <clips dir> <out.mp4>            cut and review
python -m skits.grok_lastchance <clips dir> <out.mp4> --post     upload that same file
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

from skits import grok_giveaway as v
from skits import grok_story as g

FPS, W, H = v.FPS, v.W, v.H
v.ID = "2612291830"
TITLE = "A giant clock nearly flattened Barry! LAST CHANCE for his giveaway ⏰ #roblox #shorts"
WATCHED = "5bf8007be5f150d0ea6303bba3ad381ff89926ceeabe4871a8f828b864c71dd3"   # the cut whose frames were looked at: nothing else may be posted
HIT = 1.2            # second of clip 1 where the clock lands
# clip, words, from, to, zoom, x, y, captions, extra hold
LINES = [(1, "Stop! My New Year giveaway closes January first!", .45, 5.4, 1.0, .5, .45, True, .35),
         (2, "Comment on three different Shorts, and you could win a fifteen dollar Roblox gift card.", .1, 6.6, 1.0, .5, .45, False, .1),
         (2, "Rules are in the description.", 6.6, 9.9, 1.0, .5, .45, True, 1.9)]


def plate(text: str, size: int, fill) -> Image.Image:
    f = v.fit(text, 760, size)
    w, h = int(f.getlength(text)) + 76, size + 46
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w * 2 - 5, h * 2 - 5], h, fill=(16, 18, 34, 225), outline=(255, 205, 64, 255), width=8)
    d.text((w, h), text, font=v.font(f.size * 2), anchor="mm", fill=fill)
    return im.resize((w, h), Image.LANCZOS)


def build(clips: str, out: str) -> list[dict]:
    work = tempfile.mkdtemp(prefix="last-")
    silent, snd, voices, script, starts, count = f"{work}/v.mp4", v.Sound(), [], [], [], 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    fr = {n: v.frames_of(clips, n) for n in (1, 2)}
    big = v.text_card("LAST CHANCE!", 150, (255, 214, 64), 820)
    prize = v.gift_card()
    how, when = plate("Comment on 3 different Shorts", 54, (255, 255, 255)), plate("Closes Jan 1, 11:59 PM PT", 54, (255, 214, 64))
    pops: dict[str, float] = {}
    for k, (n, words, a, b, z, x, y, show, hold) in enumerate(LINES):
        t0, mp3 = count / FPS, f"{work}/{k}.mp3"
        ws, end = v.say("barry", words, mp3)
        dur = end + .12 + hold
        voices.append((mp3, t0))
        caps = []
        for j, (p, q, text) in enumerate(g.chunks(words, ws, dur) if show else ()):
            g.caption(text, f"{work}/{k}-{j}.png", g.VOICES["barry"]["colour"])
            caps.append((p, q, Image.open(f"{work}/{k}-{j}.png").copy()))
        script += [dict(t0=t0 + p + .3, t1=t0 + q - .3, text=text, who="barry") for p, q, text in g.clauses(words, ws, dur)]
        land = (HIT - a) / (b - a) * dur if n == 1 else -1
        if n == 1:
            starts.append(t0)
            m = np.arange(int(v.SR * 1.6)) / v.SR
            hiss = np.convolve(snd.rng.standard_normal(m.size), np.ones(24) / 24, mode="same")
            snd.add(t0 + land, (hiss * 1.5 + np.sin(2 * np.pi * (42 + 80 * np.exp(-m * 18)) * m) * .8) * np.exp(-m * 6))
            for r in range(9):
                snd.tick(t0 + land + .75 + r * .4, .16)
        if k == 1:
            starts.append(t0)
            snd.fanfare(t0)
            at = lambda word: next(w[0] for w in ws if w[2].lower().startswith(word))  # noqa: E731
            pops = {"how": t0 + at("comment") + .1, "prize": t0 + at("win"), "when": t0 + at("gift")}
            for s in pops.values():
                snd.pop(s, .4)
            for s in (.9, 2.6, 4.1, 5.5, 6.7, 7.6):                                             # far-off fireworks
                m = np.arange(int(v.SR * .9)) / v.SR
                snd.add(t0 + s, np.convolve(snd.rng.standard_normal(m.size), np.ones(60) / 60, mode="same") * np.exp(-m * 5) * .9)
        if k == 2:
            snd.fanfare(t0 + end + .25)
        for i in range(round(dur * FPS)):
            t, now = i / FPS, count / FPS
            im = v.shot(fr[n], a + (b - a) * min(1, t / dur), z * (1 + .02 * t / dur), x, y)
            if n == 1 and t >= land:
                j = 26 * np.exp(-(t - land) * 7)
                dx, dy = j * np.sin(t * 95), j * np.cos(t * 83)
                im = im.resize((W, H), Image.BILINEAR, box=(28 + dx, 50 + dy, W - 28 + dx, H - 50 + dy)) if j > 1 else im
                v.paste(im, big, W / 2, 345, v.back((t - land) / .2) * (1 + .02 * np.sin(t * 7)))
            for name, pic, cy in (("prize", prize, 400), ("how", how, 612), ("when", when, 722)) if n == 2 else ():
                if now >= pops[name]:
                    v.paste(im, pic, W / 2, cy, v.back((now - pops[name]) / .22) * (1 + (.015 * np.sin(now * 5) if name == "prize" else 0)))
            for p, q, pic in caps:
                if p <= t < q:
                    v.paste(im, pic, W / 2, 1290, .92 + .12 * max(0, 1 - (t - p) / .1))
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


CONTEXT = ("A 14-second last-chance reminder for a New Year giveaway in the look of a real Roblox game: classic blocky avatars with flat printed "
           "faces that never move, also when they speak. A giant golden clock crashes into the road beside Barry (green bowler, brown moustache, "
           "green apron), then he and his friends stand under fireworks while the prize, how to enter and the closing time are shown. The line "
           "about how to enter has no caption on purpose, because the card on screen says it. Check that the card is easy to read.")


def main() -> int:
    clips, out = sys.argv[1:3]
    if "--post" in sys.argv:
        if hashlib.sha256(open(out, "rb").read()).hexdigest() != WATCHED:
            raise SystemExit("not the file that was watched; nothing posted")
        import yaml
        from autoclip import youtube
        cfg = yaml.safe_load(open(os.path.join(g.ROOT, "config.roblox.yaml")))
        desc = ("Time is running out, and Barry nearly was too.\n\n" + cfg["giveaway_newyear"]["description"].strip()
                + "\n\n#Roblox #RobloxGiveaway #Shorts")
        vid = youtube.upload(out, TITLE, desc, ["Spawn Point", "Barry", "roblox giveaway", "roblox gift card", "new year", "roblox animation"]
                             + cfg["youtube"]["base_tags"], cfg["youtube"], synthetic_label=False)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        json.dump({"youtube_id": vid}, open(os.path.join(os.path.dirname(out), "lastchance-posted.json"), "w"))
        return 0
    v.check(out, build(clips, out), CONTEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
