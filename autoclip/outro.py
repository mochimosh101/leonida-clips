"""Giveaway end card appended to every Short while a giveaway is running (Mochi 2026-12-04: "in every video from
now till Dec 22 put the clip on the end of the video that we're doing a giveaway").

The card is Barry in his 3D shop telling viewers about the giveaway, with the details on screen. It's rendered
once per giveaway text (cached in assets/), then appended with ffmpeg. Everything sits inside the phone safe
area so the visual reviewer passes it like the rest of the Short.

    from autoclip.outro import maybe_append
    path = maybe_append(path, cfg)          # no-op when no giveaway is running
    python -m autoclip.outro --config config.roblox.yaml   # build the card only (preview)
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import subprocess
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


KEYS = ("giveaway_newyear", "giveaway")     # config sections, first running one wins


def active(cfg: dict) -> dict | None:
    return next((g for g in (_active(cfg.get(k) or {}) for k in KEYS) if g), None)


def _active(g: dict) -> dict | None:
    if g.get("enabled") is False:
        return None
    o = g.get("outro") or {}
    if not (o.get("line") or o.get("file")) or not g.get("start") or not g.get("end"):
        return None
    now = dt.datetime.now(dt.timezone.utc)
    start = _ts(o.get("from") or g["start"])
    return g if start <= now <= _ts(g["end"]) else None


def _pop(t, t0, dur=0.28):
    """0 before t0, overshoots to ~1.08 then settles at 1."""
    if t < t0:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return 1 + 0.08 * math.sin(x * math.pi) if x >= 1 else x * 1.08


def _card(d, im, cx, cy, s, draw, shine=-1.0, tilt=-6.0):
    """A generic gift card (no logos): tilted rounded card with $15 and a ribbon."""
    from PIL import Image, ImageDraw
    w, h = int(420 * s), int(260 * s)
    if s < 0.15:
        return
    c = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((24, 28, w + 24, h + 28), int(30 * s), fill=(0, 0, 0, 90))          # shadow
    cd.rounded_rectangle((14, 14, w + 14, h + 14), int(30 * s), fill=(36, 40, 52), outline=(17, 17, 17), width=max(2, int(7 * s)))
    cd.rounded_rectangle((14 + int(18 * s), 14 + int(18 * s), w + 14 - int(18 * s), h + 14 - int(18 * s)), int(20 * s),
                         fill=(52, 58, 76))
    rx = 14 + int(w * 0.72)
    cd.rectangle((rx, 14 + max(2, int(7 * s)), rx + int(34 * s), h + 14 - max(2, int(7 * s))), fill=(232, 52, 60))
    f = draw.font(max(8, int(118 * s)))
    cd.text((14 + int(w * 0.36), 14 + int(h * 0.44)), "$15", font=f, fill=(255, 214, 40), anchor="mm",
            stroke_width=max(1, int(6 * s)), stroke_fill=(17, 17, 17))
    f2 = draw.font(max(8, int(46 * s)))
    cd.text((14 + int(w * 0.36), 14 + int(h * 0.80)), "GIFT CARD", font=f2, fill=(255, 255, 255), anchor="mm")
    if 0 <= shine < 0.6:                       # a glint sweeps across the card now and then
        band = Image.new("RGBA", c.size, (0, 0, 0, 0))
        bx = int(-80 + (w + 160) * shine / 0.6)
        ImageDraw.Draw(band).polygon([(bx, 0), (bx + 50, 0), (bx - 30, c.height), (bx - 80, c.height)], fill=(255, 255, 255, 90))
        m = Image.new("L", c.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((14, 14, w + 14, h + 14), int(30 * s), fill=255)
        c.paste(Image.alpha_composite(c, band), (0, 0), m)
    c = c.rotate(tilt, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))


def _confetti(frame, t, cx=540, cy=540):
    """A confetti burst that shoots sideways out from behind the gift card (never up into the title or down
    into the details), then drifts down and fades by ~1.6 s."""
    import random
    from PIL import Image, ImageDraw
    rnd = random.Random(7)
    cols = [(255, 214, 40), (232, 52, 60), (46, 125, 220), (80, 200, 120), (255, 255, 255)]
    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fade = max(0.0, min(1.0, (1.1 - t) / 0.4))
    for i in range(56):
        side = 1 if i % 2 else -1
        ang = rnd.uniform(-0.75, 0.6)
        sp = rnd.uniform(300, 1100)
        dist = sp * (1 - math.exp(-3.2 * t)) / 3.2
        x = cx + side * (150 + dist * math.cos(ang))
        y = cy + dist * math.sin(ang) + 90 * t * t
        if not (178 < x < 822):
            continue
        a = t * 9 + i
        w, h = (24 * abs(math.cos(a)) + 6) * fade, 16 * fade      # pieces shrink away (no see-through smudges)
        if h < 2:
            continue
        c = cols[i % len(cols)]
        d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=c + (255,), outline=(17, 17, 17, 220))
    frame.alpha_composite(layer)


_BOARD = {}


def _bunting(frame, t):
    """Party flags strung along the counter front (fills the empty counter and keeps a little motion)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(frame)
    cols = [(232, 52, 60), (255, 214, 40), (46, 125, 220), (80, 200, 120), (255, 140, 30)]
    for row, (y0, sag, n) in enumerate(((1665, 60, 9), (1775, 50, 8))):
        pts = []
        for i in range(n + 1):
            x = 20 + i * (1040 / n)
            u = i / n
            pts.append((x, y0 + sag * 4 * u * (1 - u) + 6 * math.sin(t * 2.2 + row)))
        d.line(pts, fill=(250, 240, 220), width=5, joint="curve")
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[i + 1]
            for j in (0.25, 0.75):
                x, y = xa + (xb - xa) * j, ya + (yb - ya) * j
                sw = 8 * math.sin(t * 3.1 + i * 1.3 + j * 4 + row)
                d.polygon([(x - 26, y), (x + 26, y), (x + sw, y + 62)], fill=cols[(i * 2 + int(j * 2) + row) % len(cols)],
                          outline=(17, 17, 17), width=3)


def _sparkles(frame, t, cx, cy):
    """Little four-point stars that twinkle around the gift card."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(frame)
    for i, (dx, dy, ph) in enumerate(((-292, -30, 0.0), (292, -50, 0.9), (296, 50, 1.7), (-296, 60, 2.4))):
        k = 0.7 + 0.3 * math.sin(t * 3.0 + ph)
        r, x, y = 34 * k, cx + dx, cy + dy
        d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
                   (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)],
                  fill=(255, 245, 190), outline=(17, 17, 17), width=2)


def _side_bubble(frame, t, a, draw, text=("COMMENT", "TO ENTER!")):
    """Barry's little speech bubble beside his head, tail pointing at his mouth (pops in after the intro)."""
    from PIL import ImageDraw
    k = _pop(t, 1.0, 0.25)
    if k < 0.15 or not a:
        return
    d = ImageDraw.Draw(frame)
    sz = int(40 * k * (1 + 0.06 * max(0.0, math.sin(t * 4.0))))
    f = draw.font(sz)
    w = max(d.textlength(l, font=f) for l in text) + 72
    h = len(text) * int(sz * 1.25) + 30
    x1 = a["x"] - 195                               # left of Barry's head (the right side is YouTube's buttons)
    x0 = max(draw.SAFE_X0 + 34, x1 - w)
    x1 = x0 + w
    y0 = max(990, a["top"] - 55) + 4 * math.sin(t * 3.0)   # always clear of the giveaway board
    mx, my = a["x"] - 105, a["top"] + 205           # just off Barry's cheek, by his mouth
    d.polygon([(x1 - 4, y0 + h - 46), (x1 - 4, y0 + h - 14), (mx, my)], fill="white", outline=(17, 17, 17))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 24, fill="white", outline=(17, 17, 17), width=5)
    d.rectangle((x1 - 8, y0 + h - 44, x1, y0 + h - 16), fill="white")
    for i, l in enumerate(text):
        d.text((x0 + w / 2, y0 + 15 + int(sz * 1.25) * (i + 0.5)), l, font=f, fill=(46, 125, 220) if i == 0 else (17, 17, 17), anchor="mm")


def _backboard(k, t, draw):
    """Rounded blue gradient board with slowly turning light rays (cached base, rays redrawn)."""
    from PIL import Image, ImageDraw, ImageFilter
    x0, y0, x1, y1 = 150, 262, 850, 934
    w, h = x1 - x0, y1 - y0
    if "base" not in _BOARD:
        grad = Image.new("RGBA", (w, h))
        gd = ImageDraw.Draw(grad)
        for yy in range(h):
            f = yy / h
            gd.line((0, yy, w, yy), fill=(int(40 - 18 * f), int(92 - 50 * f), int(200 - 90 * f), 255))
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=255)
        _BOARD["base"], _BOARD["mask"] = grad, m
    board = _BOARD["base"].copy()
    rays = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    cxr, cyr = w / 2, 250
    for i in range(12):
        a0 = t * 0.25 + i * math.pi / 6
        pts = [(cxr, cyr)] + [(cxr + 1200 * math.cos(a0 + da), cyr + 1200 * math.sin(a0 + da)) for da in (0, 0.18)]
        rd.polygon(pts, fill=(255, 255, 255, 22))
    board.alpha_composite(rays.filter(ImageFilter.GaussianBlur(3)))
    out = Image.new("RGBA", (draw.W, draw.H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 90))
    out.paste(sh, (x0 + 10, y0 + 14), _BOARD["mask"])
    out.paste(board, (x0, y0), _BOARD["mask"])
    od = ImageDraw.Draw(out)
    od.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), 44, outline=(17, 17, 17), width=7)
    if k != 1:
        cxp, cyp = (x0 + x1) / 2, (y0 + y1) / 2
        sm = out.crop((x0 - 4, y0 - 4, x1 + 16, y1 + 20))
        sm = sm.resize((max(1, int(sm.width * k)), max(1, int(sm.height * k))))
        out = Image.new("RGBA", (draw.W, draw.H), (0, 0, 0, 0))
        out.alpha_composite(sm, (int(cxp - sm.width / 2), int(cyp - sm.height / 2)))
    return out


def _overlay(frame, t, g, words, draw):
    from PIL import Image, ImageDraw, ImageFilter
    d = ImageDraw.Draw(frame)
    # the whole shelf wall above Barry's head goes soft and a little darker, so no prop competes with the board
    zone = (0, 0, draw.W, 1015)
    soft = frame.crop(zone).filter(ImageFilter.GaussianBlur(14))
    soft = Image.blend(soft, Image.new("RGBA", soft.size, (40, 26, 16, 255)), 0.30)
    if "feather" not in _BOARD:
        fm = Image.new("L", soft.size, 255)
        fd = ImageDraw.Draw(fm)
        for yy in range(soft.height - 70, soft.height):
            fd.line((0, yy, soft.width, yy), fill=int(255 * (soft.height - yy) / 70))
        _BOARD["feather"] = fm
    frame.paste(soft, zone[:2], _BOARD["feather"])
    _bunting(frame, t)
    # a clean branded panel behind all the text (pops in first), so busy shelves never compete with it
    kb = _pop(t, 0.0, 0.22)
    if kb > 0.05:
        frame.alpha_composite(_backboard(kb, t, draw))
    d = ImageDraw.Draw(frame)
    o = g["outro"]
    cx = draw.SAFE_CX
    # soft glow behind the card
    kc = _pop(t, 0.05, 0.2)
    if kc > 0.15:
        glow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((cx - 260 * kc, 528 - 150 * kc, cx + 260 * kc, 528 + 150 * kc), fill=(255, 230, 120, 120))
        frame.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    # title with a drop shadow
    k = _pop(t, 0.0)
    if k > 0.15:
        k = k * (1 + 0.025 * math.sin(t * 3.2)) if t > 0.4 else k
        f = draw.font(int(o.get("title_size", 92) * k))
        title = o.get("title", "GIVEAWAY!")
        # letters ride a little wave that runs across the word, so the title is always visibly alive
        sw = int(12 * k)
        widths = [d.textlength(ch, font=f) for ch in title]
        x = cx - sum(widths) / 2
        for i, (ch, w) in enumerate(zip(title, widths)):
            yo = -14 * max(0.0, math.sin(t * 5.0 - i * 0.55)) if t > 0.4 else 0
            d.text((x + w / 2 + 5, 344 + yo), ch, font=f, fill=(17, 17, 17), anchor="mm", stroke_width=sw, stroke_fill=(17, 17, 17))
            d.text((x + w / 2, 339 + yo), ch, font=f, fill=(255, 214, 40), anchor="mm", stroke_width=sw, stroke_fill=(17, 17, 17))
            x += w
    # the card spins in big at the start, then bobs gently (never up against the title)
    ke = min(1.0, max(0.0, (t - 0.1) / 0.8))
    ease = 1 - (1 - ke) ** 3
    spin = -6 - 34 * (1 - ease)
    scale = 0.80 * ease * (1 + 0.10 * math.sin(ease * math.pi)) if ke < 1 else 0.80
    beats = [2.2] + [at for _, at in o.get("lines_at", [])] + [o.get("end_beat", 6.2)]
    scale *= 1 + 0.03 * math.sin(t * 4.1) + 0.12 * max([0.0] + [1 - abs(t - b) / 0.25 for b in beats])
    _card(d, frame, cx, 530 + 3 * math.sin(t * 2.4), scale, draw,
          shine=(t - 0.9) % 2.6, tilt=spin + (3 * math.sin(t * 1.9) if ke >= 1 else 0))
    if ke >= 1:
        _sparkles(frame, t, cx, 540)
    an = o.get("anchors") or []
    fi = min(len(an) - 1, int(round(t * 30)))
    if o.get("bubble", True) and fi >= 0:
        _side_bubble(frame, t, an[fi].get("barry"), draw)
    # one panel holds the details; each line fades in as Barry says it
    lines = o["lines_at"]
    if not lines:
        return
    kp = 1.0 if t >= 0.12 else 0.0     # the details arrive with the board, never as an empty box
    if kp < 0.15:
        return
    sizes = [46, 44, 38][:len(lines)] + [40] * max(0, len(lines) - 3)
    colors = [(46, 125, 220), (30, 30, 36), (17, 17, 17)]
    fonts = [draw.font(sz) for sz in sizes]
    widths = [d.textlength(txt, font=fo) for (txt, _), fo in zip(lines, fonts)]
    pw = max(widths) + 150
    # the panel grows as each line arrives, so it never shows empty space
    ph = 30 + sum(int(sz * 1.45) for sz in sizes)
    top = 670
    panel = Image.new("RGBA", (int(pw) + 20, int(ph) + 20), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((8, 12, pw + 8, ph + 12), 30, fill=(0, 0, 0, 70))
    pd.rounded_rectangle((0, 0, pw, ph), 30, fill=(255, 255, 255, 238), outline=(17, 17, 17), width=6)
    if kp != 1:
        panel = panel.resize((max(1, int(panel.width * kp)), max(1, int(panel.height * kp))))
    frame.alpha_composite(panel, (int(cx - panel.width / 2 + 4), int(top + (ph - panel.height) / 2)))
    if kp < 0.95:
        return
    y = top + 15
    for li, ((txt, at), fo, sz, col) in enumerate(zip(lines, fonts, sizes, colors + [colors[-1]] * 9)):
        a = 1.0
        if li == 0:     # the call to action gently pulses (and bumps when Barry says it)
            puls = 1 + 0.05 * math.sin(t * 4.2) + 0.10 * max(0.0, 1 - abs(t - at) / 0.25)
            fo = draw.font(int(sz * puls))
        y += int(sz * 1.45) // 2
        if a > 0:
            c = tuple(int(255 + (cc - 255) * a) for cc in col)
            d.text((cx, y), txt, font=fo, fill=c, anchor="mm")
        y += int(sz * 1.45) - int(sz * 1.45) // 2


def build(cfg: dict, out: str, g: dict | None = None) -> str:
    from skits import anim, draw
    from skits.main import speak
    g = g or active(cfg) or cfg["giveaway"]
    o = dict(g["outro"])
    v = dict((cfg.get("skit_voices") or {}).get("barry") or {}, **({"edge_rate": o["rate"]} if o.get("rate") else {})) or {"edge_voice": "en-GB-RyanNeural", "edge_rate": "+4%", "edge_pitch": "+0Hz"}
    with tempfile.TemporaryDirectory() as work:
        mp3 = os.path.join(work, "line.mp3")
        reuse = os.environ.get("OUTRO_VOICE")     # local re-renders: reuse a saved voice line (dir with line.mp3 + meta.json)
        if reuse:
            import shutil
            shutil.copy(os.path.join(reuse, "line.mp3"), mp3)
            words = [tuple(w) for w in json.load(open(os.path.join(reuse, "meta.json")))["words"]]
        else:
            words = speak(o["line"], mp3, v)
        lead = 0.25
        voice_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                         capture_output=True, text=True).stdout.strip() or 5)
        total = lead + voice_len + 0.5
        # when each on-screen line pops: at the first spoken word that matches its cue word
        lines_at = []
        for txt, cue in o["lines"]:
            at = next((w[0] for w in words if cue.lower() in w[2].lower()), None)
            lines_at.append((txt, lead + (at if at is not None else 0.8 + 0.9 * len(lines_at))))
        o["lines_at"] = lines_at
        o["end_beat"] = total - 0.9          # one last card bounce just before the end
        g = {**g, "outro": o}
        env = anim.envelope(mp3)
        n = int(total * anim.FPS)
        jl = os.path.join(work, "s.jsonl")
        scene = os.path.join(work, "scene.mp4")
        frame_w, floor = o.get("frame_w", 9.4), o.get("floor_frac", 0.80)
        pxu = draw.W / frame_w
        with open(jl, "w") as f:
            anchors_path = os.path.join(work, "anchors.json")
            f.write(json.dumps(dict(fps=anim.FPS, anchors=anchors_path, ffmpeg_out=["-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                                                              "-pix_fmt", "yuv420p", scene])) + "\n")
            sm = None
            for i in range(n):
                t = i / anim.FPS
                k = int((t - lead) * anim.FPS)
                speaking = 0 <= k < len(env)
                env_v = float(env[k]) if speaking else 0.0
                beat = sum(1 for w in words if w[0] <= t - lead)
                action, at = "", 0.0
                p = anim.pose(t, 3, speaking, env_v, beat, action, at, "happy")
                keys = ("arm_l", "arm_r", "head_tilt", "head_dy", "leg")
                sm = {kk: p[kk] for kk in keys} if sm is None else {kk: sm[kk] + (p[kk] - sm[kk]) * 0.3 for kk in keys}
                if True:
                    sm["arm_l"], sm["arm_r"] = min(sm["arm_l"], 7), min(sm["arm_r"], 7)
                wv = o.get("wave")          # Barry waves for a moment: [start, end] seconds
                if wv and wv[0] <= t <= wv[1]:
                    up = min(1.0, (t - wv[0]) / 0.25, (wv[1] - t) / 0.25)
                    sm["arm_l"] = sm["arm_l"] + (o.get("wave_angle", 160) + 14 * math.sin((t - wv[0]) * 10) - sm["arm_l"]) * up
                fw = frame_w - 0.5 * min(1.0, t / total)          # slow push-in so the card isn't static
                pxu = draw.W / fw
                f.write(json.dumps(dict(scene=o.get("scene", "spawn"), hide_sign=bool(o.get("hide_sign")), gifts=bool(o.get("gifts")), frame_w=round(fw, 3), floor_frac=floor,
                                        cam_x_st=round(o.get("stage_x", 0.0) - o.get("cam_dx", 0.0) + (540 - draw.SAFE_CX) / pxu + 0.03 * math.sin(t * 0.7), 3),
                                        sway_y=round(0.03 * math.sin(t * 0.9 + 1), 3),
                                        chars=[dict(id="barry", x_st=o.get("stage_x", 0.0), z=o.get("stage_z", 0.0), dy_px=round(p["dy"] * pxu / 90.0 - o.get("lift", 0.0) * pxu, 1), rot=0,
                                                    squash=1.0, arm_l=round(sm["arm_l"], 1), arm_r=round(sm["arm_r"], 1),
                                                    leg=round(sm["leg"], 1), head_tilt=round(sm["head_tilt"], 1),
                                                    head_dy=round(sm["head_dy"], 1), expr="happy",
                                                    mouth=int(anim.mouth_level(env, k)) if speaking else 0,
                                                    blink=bool(anim.blink(t, 3)), look=0.0, turn=0.0,
                                                    nod=round(-env_v * 4, 1), wave=bool(o.get("wave") and o["wave"][0] <= t <= o["wave"][1]))]), separators=(",", ":")) + "\n")
        subprocess.run(["node", os.path.join(ROOT, "skits", "render3d.mjs"), jl], check=True, timeout=1800)
        keep = os.environ.get("OUTRO_KEEP")
        if keep:
            import shutil
            os.makedirs(keep, exist_ok=True)
            shutil.copy(scene, keep)
            shutil.copy(mp3, keep)
            json.dump({"words": words, "lines_at": lines_at, "lead": lead}, open(os.path.join(keep, "meta.json"), "w"))
        try:
            g["outro"]["anchors"] = json.load(open(anchors_path))
        except (OSError, ValueError):
            g["outro"]["anchors"] = []
        if keep:
            shutil.copy(anchors_path, keep)
        compose(scene, mp3, words, lead, g, out)
    return out


def compose(scene, mp3, words, lead, g, out):
    """Draw the giveaway text over the rendered 3D scene and add Barry's voice."""
    from skits import anim, draw
    with tempfile.TemporaryDirectory() as work:
        from PIL import Image
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", scene, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        silent = os.path.join(work, "v.mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{draw.W}x{draw.H}",
                                "-r", str(anim.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
        size = draw.W * draw.H * 3
        for i in range(100000):
            raw = dec.stdout.read(size)
            if len(raw) < size:
                break
            fr = Image.frombytes("RGB", (draw.W, draw.H), raw).convert("RGBA")
            _overlay(fr, i / anim.FPS, g, words, draw)
            enc.stdin.write(fr.convert("RGB").tobytes())
        enc.stdin.close()
        dec.wait()
        if enc.wait() != 0:
            raise RuntimeError("outro encode failed")
        from skits.main import sfx
        pop = sfx("pop", os.path.join(work, "pop.wav"))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", mp3, "-i", pop,
                        "-filter_complex", f"[1:a]adelay={int(lead*1000)}:all=1,volume=1.6[v];[2:a]volume=0.8[p];"
                        "[v][p]amix=inputs=2:normalize=0,apad,aformat=sample_rates=44100:channel_layouts=stereo[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", out],
                       check=True)
    return out


def card_path(cfg: dict, g: dict | None = None) -> str:
    o = (g or active(cfg) or cfg["giveaway"])["outro"]
    key = hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:10]
    return os.path.join(ROOT, "assets", f"giveaway-outro-{key}.mp4")


def maybe_append(video: str, cfg: dict) -> str:
    """Return a path to the video with the giveaway card on the end, or the original if none is running.
    Never raises: a failed card means the Short posts without it."""
    g = active(cfg)
    if not g:
        return video
    ready = g["outro"].get("file")          # a finished card made ahead of time (autoclip/giveaway_card.py)
    if ready and not os.path.exists(os.path.join(ROOT, ready)):
        print("::notice title=Giveaway card not ready::posting without it")
        return video
    try:
        card = os.path.join(ROOT, ready) if ready else card_path(cfg, g)
        if not os.path.exists(card):
            build(cfg, card, g)
        out = video[:-4] + "-gw.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", card, "-filter_complex",
                        "[0:v]scale=1080:1920,fps=30,setsar=1,format=yuv420p[v0];[1:v]scale=1080:1920,fps=30,setsar=1,format=yuv420p[v1];"
                        "[0:a]aformat=sample_rates=44100:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=44100:channel_layouts=stereo[a1];"
                        "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
        return out
    except Exception as e:  # noqa: BLE001
        print(f"::warning title=Giveaway card skipped::{e}")
        return video


def description_block(cfg: dict) -> str:
    g = active(cfg)
    return ("\n\n" + g["description"].strip()) if g and g.get("description") else ""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.roblox.yaml")
    ap.add_argument("--out", default="")
    ap.add_argument("--key", default="", help="preview this giveaway section even if it isn't running")
    a = ap.parse_args()
    c = yaml.safe_load(open(os.path.join(ROOT, a.config)))
    gw = c[a.key] if a.key else None
    print(build(c, a.out or card_path(c, gw), gw))
