"""Wordless "feels" Short: a then-vs-now tearjerker with Barry (Mochi 2026-12-05, after a viral wordless
Roblox animation about an old dog: "Can we also try this with Barry?").

No dialogue: shots, soft piano made by code, small tags over the characters ("kevin2013 · 13 years later"),
a cool faded grade for NOW and a warm glow for the 2013 flashback, and one closing line.

    python -m skits.feels --out out/feels.mp4            # render
    python -m skits.feels --out out/feels.mp4 --review   # render + 9/10 visual review
"""
import argparse
import json
import math
import os
import subprocess
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30

# Each shot: (start, end, era, scene, cam, cast). cam = (frame_w, floor_frac, cam_x).
# cast = {id: dict(x, size, expr, action, act_at, arms, turn, z)}; times inside a shot are relative to its start.
STORY = dict(
    title="My First Customer",
    end_line="Thanks for everything, Barry",
    shots=[
        dict(t=(0.0, 3.6), era="now", scene="shop", cam=(5.8, 1.15, -0.6), push=0.9,
             cast={"barry": dict(x=-0.6, z=-5.0, expr="sad", arms=0, turn_to=(-26, 0.9))},
             tags={"barry": "Barry · still here"}),
        dict(t=(3.6, 6.8), era="now", scene="shop", cam=(9.4, 0.80, 0.6),
             cast={"barry": dict(x=-1.6, z=-5.0, expr="sad", arms=0, turn=18),
                   "kevin": dict(x=2.95, z=-0.9, size=1.3, expr="sad", action="walk_in", act_at=0.1, turn=-22)},
             tags={"kevin": "kevin2013", "barry": "Barry"}, tags_at=1.9, card="13 years later"),
        dict(t=(6.8, 10.0), era="then", scene="shop", cam=(9.4, 0.80, 0.4),
             cast={"barry": dict(x=-1.6, z=-5.0, expr="happy", arms=14),
                   "kevin": dict(x=2.1, z=-2.0, size=0.8, expr="happy", action="jump", act_at=0.4, turn=-20)},
             tags={"kevin": "kevin2013 · day 1", "barry": "Barry"}),
        dict(t=(10.0, 13.0), era="then", scene="spawn", cam=(9.6, 0.86, -8.3),
             cast={"kevin": dict(x=-6.6, size=0.8, expr="happy", action="jump", act_at=1.4),
                   "barry": dict(x=-10.5, z=-1.4, expr="happy", arms=6, turn=20)},
             tags={"kevin": "kevin2013 · first jump", "barry": "Barry"}),
        dict(t=(13.0, 16.4), era="then", scene="spawn", cam=(8.6, 0.86, 8.3),
             cast={"kevin": dict(x=10.3, size=0.8, expr="happy", action="jump", act_at=0.5, arms=30),
                   "barry": dict(x=6.7, expr="happy", arms=16)},
             tags={"kevin": "kevin2013 · win!", "barry": "Barry"}),
        dict(t=(16.4, 19.4), era="now", scene="shop", cam=(4.8, 1.24, -1.0), push=0.4,
             cast={"barry": dict(x=-1.0, z=-5.0, expr="sad", arms=0, turn=-28)},
             tags={"barry": "Barry · remembers"}),
        dict(t=(19.4, 23.6), era="now", scene="shop", cam=(10.2, 0.86, 0.0), push=1.0,
             cast={"barry": dict(x=-2.2, z=-0.6, expr="happy", arms=0, turn=8, turn_to=(18, 1.6), nod=12, nod_at=1.9),
                   "kevin": dict(x=2.3, z=-0.6, size=1.12, expr="happy", arms=0, turn=-8, turn_to=(-18, 1.6), nod=12, nod_at=2.1)},
             tags={}, end=True),
    ],
)
ERA_TAG = {"now": "2026", "then": "2013"}
CAP_Y = 400          # closing line: just above the two heads, not up on the busy shelves



def _shot_at(t):
    for s in STORY["shots"]:
        if s["t"][0] <= t < s["t"][1]:
            return s
    return STORY["shots"][-1]


def _turn(c, u):
    """Optional slow head-and-body turn mid-shot, e.g. Barry glancing at the door: turn_to=(degrees, at)."""
    base = c.get("turn", 0.0)
    if "turn_to" not in c:
        return base
    to, at = c["turn_to"]
    k = min(1.0, max(0.0, (u - at) / 0.8))
    k = k * k * (3 - 2 * k)
    return round(base + (to - base) * k, 1)


def states(total):
    from skits import anim
    from skits.draw import SAFE_CX
    out = []
    sm = {}
    for i in range(int(total * FPS)):
        t = i / FPS
        s = _shot_at(t)
        u = t - s["t"][0]
        fw, fl, cx = s["cam"]
        fw = fw - s.get("push", 1.5 if s.get("end") else 0.35) * u / (s["t"][1] - s["t"][0])   # slow push-in (stronger on the last shot)
        pxu = 1080 / fw
        chars = []
        for cid, c in s["cast"].items():
            action = c.get("action", "")
            at = u - c.get("act_at", 0.0)
            if action and at < 0:
                action = ""
            expr = c["expr"] if u >= c.get("from_t", 0.0) else c.get("expr0", c["expr"])
            p = anim.pose(t, hash(cid) % 7, False, 0.0, 0, action, at, expr)
            key = (cid, s["t"][0])
            prev = sm.get(key)
            arms = c.get("arms")
            if arms is not None and not action:
                p["arm_l"] = p["arm_r"] = arms + 3 * math.sin(t * 2.0)
            if prev and not action:
                for k in ("arm_l", "arm_r", "head_tilt"):
                    p[k] = prev[k] + (p[k] - prev[k]) * 0.3
            sm[key] = p
            size = c.get("size", 1.0)
            chars.append(dict(id=cid, x_st=round(c["x"] + p["dx"] / 90.0, 3), z=c.get("z", 0.0), size=size,
                              dy_px=round(p["dy"] * pxu / 90.0 * size, 1), rot=round(p["rot"], 1),
                              squash=round(p["squash"], 3), arm_l=round(p["arm_l"], 1), arm_r=round(p["arm_r"], 1),
                              leg=round(p["leg"], 1), head_tilt=round(p["head_tilt"], 1),
                              head_dy=round(p["head_dy"], 1), expr=expr, mouth=0,
                              blink=bool(anim.blink(t, hash(cid) % 7)), look=0.0, turn=_turn(c, u), nod=round(c.get("nod", 0) * max(0.0, math.sin(max(0.0, u - c.get("nod_at", 99)) * 5.0)) if u >= c.get("nod_at", 99) and u - c.get("nod_at", 99) < 0.63 else 0, 2)))
        out.append(dict(scene=s["scene"], hide_sign=True, hide_props=True, frame_w=round(fw, 3), floor_frac=fl,
                        cam_x_st=round(cx + (540 - SAFE_CX) / pxu + 0.03 * math.sin(t * 0.6), 3), sway_y=round(0.03 * math.sin(t * 0.8), 3),
                        chars=chars))
    return out


# ---------- music: soft piano, made by code ----------

def _note(f, dur, sr):
    t = np.linspace(0, dur, int(sr * dur), False)
    env = np.exp(-t * 2.2) * np.minimum(1.0, t / 0.006)
    a = sum(np.sin(2 * np.pi * f * h * t) * w for h, w in ((1, 1.0), (2, 0.42), (3, 0.16), (4, 0.07)))
    return a * env


def music(out, total):
    sr = 44100
    n = int(sr * (total + 2))
    mix = np.zeros(n)
    beat = 60 / 72
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)                                     # noqa: E731
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]                # Am F C G
    melody = [76, 74, 72, 74, 72, 71, 69, 67, 69, 72, 71, 69, 67, 69, 71, 72]
    bar = 0
    t = 0.0
    while t < total:
        ch = prog[bar % 4]
        s = int(t * sr)
        bass = _note(hz(ch[0] - 12), 3.2, sr) * 0.5
        mix[s:s + bass.size] += bass[: n - s]
        for k, m in enumerate((ch[0], ch[1], ch[2], ch[1] + 12)):                   # gentle arpeggio
            ss = int((t + k * beat) * sr)
            if ss < n:
                a = _note(hz(m), 2.4, sr) * 0.22
                mix[ss:ss + a.size] += a[: n - ss]
        for k in range(2):
            ss = int((t + k * 2 * beat) * sr)
            m = melody[(bar * 2 + k) % len(melody)]
            if ss < n and t > 3.0:
                a = _note(hz(m), 2.8, sr) * 0.30
                mix[ss:ss + a.size] += a[: n - ss]
        t += 4 * beat
        bar += 1
    for d, g in ((0.11, 0.35), (0.23, 0.25), (0.37, 0.18)):                         # small room
        k = int(d * sr)
        mix[k:] += mix[:-k] * g
    mix = mix[: int(sr * total)]
    fade = int(sr * 1.5)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.55
    pcm = (mix * 32767).astype(np.int16)
    import wave
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out


# ---------- overlays ----------

def _grade(arr, era, t, s):
    """NOW: cool and faded; THEN: warm, bright and glowing at the edges."""
    a = arr.astype(np.float32)
    if era == "now":
        g = a.mean(axis=2, keepdims=True)
        a = a * 0.45 + g * 0.55
        a = (a - 128) * 1.06 + 128
        a = a * np.array([0.86, 0.96, 1.12]) + np.array([0, 4, 14])
        a = a * 0.88 + 26                                   # lift shadows so dark clothes keep their shape
    else:
        a = a * np.array([1.08, 1.02, 0.88]) + np.array([16, 8, -4])
    return np.clip(a, 0, 255).astype(np.uint8)


_VIG = {}


def _vignette(era):
    if era not in _VIG:
        from PIL import Image, ImageDraw, ImageFilter
        m = Image.new("L", (1080, 1920), 0)
        ImageDraw.Draw(m).ellipse((-260, -200, 1340, 2120), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(160))
        col = (255, 214, 150, 0) if era == "then" else (14, 18, 30, 0)
        lay = Image.new("RGBA", (1080, 1920), col)
        inv = m.point(lambda v: int((255 - v) * (0.75 if era == "then" else 0.6)))
        lay.putalpha(inv)
        _VIG[era] = lay
    return _VIG[era]


def _soft(img, box, r=18):
    """Blur the set behind an overlay so busy shelves never compete with the text."""
    from PIL import ImageFilter
    x0, y0, x1, y1 = [int(v) for v in box]
    img.paste(img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(r)), (x0, y0))


def _calm_top(img, band, k=1.0, feather=120, dark=60):
    """Blur and slightly darken the top of the frame down to `band`, feathered, so overlay text sits on a calm wall."""
    from PIL import Image, ImageFilter
    band = int(band)
    bl = img.crop((0, 0, img.width, band)).filter(ImageFilter.GaussianBlur(14))
    m = Image.new("L", (img.width, band), int(255 * k))
    for yy in range(max(0, band - feather), band):
        m.paste(int(255 * k * (band - yy) / feather), (0, yy, img.width, yy + 1))
    img.paste(bl, (0, 0), m)
    dk = Image.new("RGBA", (img.width, band), (12, 10, 18, 0)); dk.putalpha(m.point(lambda v: int(v * dark / 255)))
    img.alpha_composite(dk, (0, 0))


def _tag(img, d, text, x, y, draw, alpha):
    f = draw.font(44)
    w = d.textlength(text, font=f)
    x0 = max(draw.SAFE_X0 + 12, min(draw.SAFE_X1 - 12 - w - 28, x - w / 2 - 14))
    from PIL import Image, ImageDraw
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x0, y, x0 + w + 28, y + 62), 30, fill=(20, 18, 24, int(225 * alpha)), outline=(255, 255, 255, int(200 * alpha)), width=3)
    ld.text((x0 + 14, y + 6), text, font=f, fill=(255, 255, 255, int(255 * alpha)))
    img.alpha_composite(lay)


def _dust(img, t):
    from PIL import ImageDraw
    import random
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(3)
    for _ in range(22):
        x0, y0, sp = r.uniform(80, 1000), r.uniform(150, 1500), r.uniform(8, 22)
        x = x0 + 30 * math.sin(t * 0.4 + x0)
        y = (y0 - t * sp) % 1500 + 150
        rr = r.uniform(2, 5)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 230, 45))


def overlay(frame, t, anchors, draw):
    from PIL import Image, ImageDraw
    s = _shot_at(t)
    u = t - s["t"][0]
    arr = np.asarray(frame.convert("RGB"))
    g = _grade(arr, s["era"], t, s)
    if s.get("end"):                                       # warmth bleeds back in as the closing line appears
        w = min(1.0, max(0.0, (u - 0.4) / 1.2)) * 0.85
        g = (g.astype(np.float32) * (1 - w) + _grade(arr, "then", t, s).astype(np.float32) * w).astype(np.uint8)
    frame = Image.fromarray(g).convert("RGBA")
    frame.alpha_composite(_vignette("then" if s.get("end") and u > 1.0 else s["era"]))

    d = ImageDraw.Draw(frame)
    # title for the first seconds, then the year stamps in at every era change
    from PIL import Image as _I, ImageDraw as _D
    lay = _I.new("RGBA", frame.size, (0, 0, 0, 0))
    ld = _D.Draw(lay)
    ta = 1.0 if t < 2.6 else 0.0
    if ta > 0:
        _calm_top(frame, draw.SAFE_Y0 + 300)
        f = draw.font(60)
        title = STORY["title"]
        tw = ld.textlength(title, font=f)
        ld.rounded_rectangle((draw.SAFE_CX - tw / 2 - 32, draw.SAFE_Y0 + 44, draw.SAFE_CX + tw / 2 + 32, draw.SAFE_Y0 + 134), 24,
                             fill=(20, 18, 24, int(210 * ta)))
        ld.text((draw.SAFE_CX, draw.SAFE_Y0 + 89), title, font=f, fill=(255, 255, 255, int(255 * ta)), anchor="mm")
    era_start = s["t"][0]
    for x in reversed(STORY["shots"]):
        if x["t"][0] <= s["t"][0] and x["era"] == s["era"]:
            era_start = x["t"][0]
        elif x["t"][0] < s["t"][0]:
            break
    ue = t - era_start
    if t < 3.0:
        ya = ta if t >= 0.2 else 0.0                    # the year badge sits with the title...
    else:                                               # ...and returns for ~2.6 s at every era switch
        ya = min(1.0, max(0.0, (ue - 0.35) / 0.3)) * min(1.0, max(0.0, (3.0 - ue) / 0.3)) if era_start > 0 else 0.0
    if ya > 0:
        yf = draw.font(54)
        yr = ERA_TAG[s["era"]]
        yw = ld.textlength(yr, font=yf)
        y0 = draw.SAFE_Y0 + (158 if t < 3.0 else 50)
        col = (255, 200, 40) if s["era"] == "then" else (150, 196, 255)
        if t >= 3.0:
            _calm_top(frame, y0 + 150, k=ya, feather=90, dark=80)
        frame.alpha_composite(lay)
        lay = _I.new("RGBA", frame.size, (0, 0, 0, 0))
        ld = _D.Draw(lay)
        ld.rounded_rectangle((draw.SAFE_CX - yw / 2 - 26, y0, draw.SAFE_CX + yw / 2 + 26, y0 + 72), 20,
                             fill=(20, 18, 24, int(240 * ya)), outline=col + (int(255 * ya),), width=5)
        ld.text((draw.SAFE_CX, y0 + 36), yr, font=yf, fill=col + (int(255 * ya),), anchor="mm")
    frame.alpha_composite(lay)
    d = ImageDraw.Draw(frame)
    a_in = min(1.0, max(0.0, (u - s.get("tags_at", 0.3)) / 0.4))
    placed = []
    for cid, text in sorted(s.get("tags", {}).items(), key=lambda kv: -len(kv[1])):
        a = anchors.get(cid)
        if a and draw.SAFE_X0 - 40 < a["x"] < draw.SAFE_X1 + 40:
            y = max(draw.SAFE_Y0 + 170, a["top"] - 92)
            w = d.textlength(text, font=draw.font(44)) + 28
            x0 = max(draw.SAFE_X0 + 12, min(draw.SAFE_X1 - 12 - w, a["x"] - w / 2))
            while any(x0 < px1 + 30 and x0 + w > px0 - 30 and abs(y - py) < 90 for px0, px1, py in placed):
                y -= 92                                    # stack instead of touching another tag
            placed.append((x0, x0 + w, y))
            _tag(frame, d, text, a["x"], y, draw, a_in)
    if s.get("card"):                                       # time card, centred, for the first beat of the shot
        ck = 1.0 if u < 1.5 else max(0.0, 1 - (u - 1.5) / 0.3)
        if ck > 0:
            cf = draw.font(84)
            cw = d.textlength(s["card"], font=cf)
            box = (draw.SAFE_CX - cw / 2 - 50, 560, draw.SAFE_CX + cw / 2 + 50, 700)
            _soft(frame, box)
            lay2 = Image.new("RGBA", frame.size, (0, 0, 0, 0))
            l2 = ImageDraw.Draw(lay2)
            l2.rounded_rectangle(box, 34, fill=(20, 18, 24, int(200 * ck)))
            l2.text((draw.SAFE_CX, 630), s["card"], font=cf, fill=(255, 255, 255, int(255 * ck)), anchor="mm")
            frame.alpha_composite(lay2)
    if s.get("end"):
        k = min(1.0, max(0.0, (u - 0.6) / 0.3))
        if k > 0:
            lf = draw.font(70)
            lines = ["Thanks for", "everything, Barry"]
            lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            pw = max(ld.textlength(l, font=lf) for l in lines) + 56
            box = (int(draw.SAFE_CX - pw / 2), draw.SAFE_Y0 + CAP_Y - 60, int(draw.SAFE_CX + pw / 2), draw.SAFE_Y0 + CAP_Y + 152)
            band = int(box[3] + 60)                      # calm the whole shelf wall behind the line, feathered
            from PIL import ImageFilter as _F
            bl = frame.crop((0, 0, frame.width, band)).filter(_F.GaussianBlur(14))
            m = Image.new("L", (frame.width, band), int(255 * k))
            for yy in range(max(0, band - 120), band):
                m.paste(int(255 * k * (band - yy) / 120), (0, yy, frame.width, yy + 1))
            frame.paste(bl, (0, 0), m)
            dk = Image.new("RGBA", (frame.width, band), (12, 10, 18, 0)); dk.putalpha(m.point(lambda v: int(v * 70 / 255)))
            frame.alpha_composite(dk, (0, 0))
            ld.rounded_rectangle(box, 36, fill=(20, 18, 24, int(170 * k)))
            for i, l in enumerate(lines):
                pos = (draw.SAFE_CX, draw.SAFE_Y0 + CAP_Y + i * 92)
                ld.text((pos[0] + 5, pos[1] + 6), l, font=lf, fill=(0, 0, 0, int(150 * k)), anchor="mm",
                        stroke_width=10, stroke_fill=(0, 0, 0, int(150 * k)))
                ld.text(pos, l, font=lf, fill=(255, 214, 60, int(255 * k)),
                        anchor="mm", stroke_width=10, stroke_fill=(20, 18, 24, int(255 * k)))
            frame.alpha_composite(lay)
    # opening: two faint warm memory flickers so the hook isn't a still hold
    for fc in (1.15, 2.3):
        if 0 <= t - fc < 0.18:
            frame.alpha_composite(Image.new("RGBA", frame.size, (255, 200, 120, int(110 * (1 - (t - fc) / 0.18)))))
    # soft warm dip on scene changes inside the 2013 memory
    for b in [x["t"][0] for x in STORY["shots"]]:
        if 0 < b and _shot_at(b - 0.01)["era"] == "then" == _shot_at(b)["era"] and abs(t - b) < 0.3:
            frame.alpha_composite(Image.new("RGBA", frame.size, (255, 214, 150, int(200 * (1 - abs(t - b) / 0.3)))))
    # flash between eras
    for b in [x["t"][0] for x in STORY["shots"]]:
        prev = _shot_at(b - 0.01)
        if prev["era"] != _shot_at(b)["era"] and abs(t - b) < 0.45:
            k = 1 - abs(t - b) / 0.45
            frame.alpha_composite(Image.new("RGBA", frame.size, (255, 248, 230, int(230 * k))))
            yr = ERA_TAG[_shot_at(t)["era"]] if t >= b else ERA_TAG[prev["era"]]
            if t >= b:                                       # the new year stamps in over the flash
                bf = draw.font(int(150 + 30 * k))
                dd = ImageDraw.Draw(frame)
                col = (230, 160, 20) if _shot_at(t)["era"] == "then" else (70, 110, 170)
                dd.text((draw.SAFE_CX, 860), yr, font=bf, fill=col + (int(255 * min(1.0, k * 1.6)),), anchor="mm")
    total = STORY["shots"][-1]["t"][1]
    if t > total - 0.7:                                    # gentle fade to black
        frame.alpha_composite(Image.new("RGBA", frame.size, (0, 0, 0, int(255 * (t - (total - 0.7)) / 0.7))))
    return frame


def render(out):
    from PIL import Image
    from skits import draw
    total = STORY["shots"][-1]["t"][1]
    with tempfile.TemporaryDirectory() as work:
        jl = os.path.join(work, "s.jsonl")
        scene = os.path.join(work, "scene.mp4")
        anchors_path = os.path.join(work, "anchors.json")
        with open(jl, "w") as f:
            f.write(json.dumps(dict(fps=FPS, anchors=anchors_path, ffmpeg_out=[
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", scene])) + "\n")
            for st in states(total):
                f.write(json.dumps(st, separators=(",", ":")) + "\n")
        subprocess.run(["node", os.path.join(ROOT, "skits", "render3d.mjs"), jl], check=True, timeout=3600)
        anchors = json.load(open(anchors_path))
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", scene, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        silent = os.path.join(work, "v.mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
        size = 1080 * 1920 * 3
        i = 0
        while True:
            raw = dec.stdout.read(size)
            if len(raw) < size:
                break
            fr = Image.frombytes("RGB", (1080, 1920), raw).convert("RGBA")
            fr = overlay(fr, i / FPS, anchors[i] if i < len(anchors) else {}, draw)
            enc.stdin.write(fr.convert("RGB").tobytes())
            i += 1
        enc.stdin.close()
        dec.wait()
        if enc.wait() != 0:
            raise RuntimeError("encode failed")
        wav = music(os.path.join(work, "m.wav"), total)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                       check=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/feels.mp4")
    ap.add_argument("--review", action="store_true")
    a = ap.parse_args()
    print(render(a.out))
    if a.review:
        from autoclip.visual_qa import review
        from skits.main import STYLE_NOTE
        import re, statistics
        intent = ("\nDELIBERATE CHOICES, not defects: kevin2013 is a small child in the 2013 flashback and grown-up "
                  "size in 2026 (that is the story); the 2026 grade is intentionally cool and faded and 2013 is warm; "
                  "the 2026 close-ups of lonely Barry intentionally echo each other; Barry stands behind his counter in "
                  "the shop; the ending is the pair side by side under the closing line, then a fade to black. "
                  "Only judge real visual problems: clipping, cropped faces or text, unreadable text, broken characters.")
        runs = []
        for _ in range(3):                                   # median of 3 so one noisy pass can't decide it
            _ok, r = review(a.out, kind="wordless emotional animated Short (no dialogue, music only)",
                            context="Then-vs-now story: Barry the shop NPC and his first customer kevin2013, "
                                    "2026 (cool, faded) and a warm 2013 flashback; ends 'Thanks for everything, Barry'.",
                            extra_rules=STYLE_NOTE + intent)
            m = re.search(r"score (\d+)/10", r)
            runs.append((int(m.group(1)) if m else 0, r))
        med = statistics.median(sc for sc, _ in runs)
        ok = med >= 9
        rep = f"median score {med}/10 over {[sc for sc, _ in runs]}\n" + "\n".join(r for _, r in runs)
        open(a.out[:-4] + "-review.txt", "w").write(("PASS " if ok else "BLOCK ") + rep)
