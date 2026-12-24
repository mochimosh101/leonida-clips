"""Cut the Barry Grok test: four Grok clips, Barry's narration, our captions. python previews/grok/edit.py CLIPS_DIR OUT.mp4"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, CAP_Y = 1080, 1920, 30, 430
ZOOM = 1.55
FONT = ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-ExtraBold.ttf"), 84)
# clip start (s), playback speed, length on screen (s), close-up (until s, centre x, top y as shares of the picture)
# before the cut to the wide shot, caption chunks as (words in the chunk, text)
BEATS = [
    dict(start=0.3, speed=1.4, dur=3.5, close=(1.88, .5, .145), caps=[(3, "In this TOWN,"), (4, "every time you LIE,"), (3, "your hat GROWS.")]),
    dict(start=0.0, speed=1.3, dur=4.4, close=(2.38, .53, .25), caps=[(3, "The mayor said"), (4, "he LOVES his job."), (3, "We all live"), (3, "UNDER IT now.")]),
    dict(start=0.6, speed=1.0, dur=4.1, caps=[(4, "I told one customer"), (2, "this sandwich"), (2, "was FRESH.")]),
    dict(start=0.3, speed=1.0, dur=3.75, close=(1.8, .54, .205), caps=[(3, "Then Grandma said:"), (2, "\u201cNo, dear.\u201d"), (3, "\u201cI'm not MAD.\u201d")]),
]


def caption(text, path):
    words, lines = text.split(), [""]
    for w in words:
        if FONT.getlength((lines[-1] + " " + w).strip()) > 760:
            lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    y0 = 130 - 48 * (len(lines) - 1)
    for blur in (True, False):
        d = ImageDraw.Draw(im)
        for i, line in enumerate(lines):
            d.text((W // 2, y0 + 96 * i), line, font=FONT, anchor="mm", fill=(0, 0, 0, 170) if blur else (255, 255, 255, 255),
                   stroke_width=14 if blur else 8, stroke_fill=(0, 0, 0, 170 if blur else 255))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(9))
    im.save(path)


args, fc, t, n = [], [], 0.0, 0
script = []
for i, b in enumerate(BEATS, 1):
    args += ["-i", f"{CLIPS}/{i}.mp4", "-i", f"{HERE}/n{i}.mp3"]
caps = []
for i, b in enumerate(BEATS, 1):
    ws = json.load(open(f"{HERE}/n{i}.json"))
    k = 0
    for j, (cnt, text) in enumerate(b["caps"]):
        a = ws[k][0]
        k += cnt
        z = ws[k][0] if k < len(ws) else ws[-1][0] + ws[-1][1] + 0.9
        p = f"/tmp/cap{i}{j}.png"
        caption(text, p)
        caps.append((p, t + a, t + min(z, b["dur"])))
    assert k == len(ws), (i, k, len(ws))
    v, s = 2 * (i - 1), 2 * (i - 1) + 1
    fc.append(f"[{v}:v]trim={b['start']}:{b['start'] + b['dur'] * b['speed']},setpts=(PTS-STARTPTS)/{b['speed']},fps={FPS},"
              f"tpad=stop_mode=clone:stop_duration=1,trim=0:{b['dur']}[r{i}]")
    wide = f"scale={W}:-2:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5,setsar=1"
    if "close" in b:
        cut, cx, top = b["close"]
        fc.append(f"[r{i}]split[p{i}][q{i}]")
        fc.append(f"[p{i}]trim=0:{cut},setpts=PTS-STARTPTS,crop=iw/{ZOOM}:iw/{ZOOM}*16/9:iw*{cx}-ow/2:ih*{top},"
                  f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,setsar=1[pp{i}]")
        fc.append(f"[q{i}]trim={cut}:{b['dur']},setpts=PTS-STARTPTS,{wide}[qq{i}]")
        fc.append(f"[pp{i}][qq{i}]concat=n=2[v{i}]")
    else:
        fc.append(f"[r{i}]{wide}[v{i}]")
    fc.append(f"[{v}:a]atrim={b['start']}:{b['start'] + b['dur'] * b['speed']},asetpts=PTS-STARTPTS,atempo={b['speed']},"
              f"aresample=48000,volume=0.55,afade=t=out:st={b['dur'] - 0.12:.2f}:d=0.12,apad,atrim=0:{b['dur']}[fx{i}]")
    fc.append(f"[{s}:a]aresample=48000,volume=1.6,apad,atrim=0:{b['dur']}[n{i}]")
    script.append(dict(t0=t, t1=t + ws[-1][0] + ws[-1][1], text=" ".join(w[2] for w in ws)))
    t += b["dur"]
N = len(BEATS)
fc.append("".join(f"[v{i}]" for i in range(1, N + 1)) + f"concat=n={N}[v]")
fc.append("".join(f"[fx{i}]" for i in range(1, N + 1)) + f"concat=n={N}:v=0:a=1[fx]")
fc.append("".join(f"[n{i}]" for i in range(1, N + 1)) + f"concat=n={N}:v=0:a=1,asplit[n][nk]")
fc.append("[fx][nk]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[fxd]")
fc.append("[n][fxd]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
last = "v"
for c, (p, a, z) in enumerate(caps):
    args += ["-i", p]
    fc.append(f"[{last}][{2 * N + c}:v]overlay=0:{CAP_Y - 130}:enable='gte(t,{a:.3f})*lt(t,{z:.3f})'[o{c}]")
    last = f"o{c}"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", OUT], check=True)
json.dump(script, open(os.path.splitext(OUT)[0] + ".script.json", "w"), indent=1)
