"""Plan check: look at a queued story's shots before rendering the whole video (12-24).

Each full dry run takes about an hour and kept turning up new staging faults (a face cut by the frame edge, a lying
body with its head out of frame, a narrator line about Grandma over a shot of Kevin). This runs the real episode
through the real story path (story_auto.to_beats -> story.states) with estimated word timings, renders one still per
shot, and lists what it can check from the renderer's anchors and the script:

    python -m skits.plan_check                 # the first story in state/roblox-stories.json
    python -m skits.plan_check --index 24
Writes work/plan_check.jpg (a contact sheet with each shot's words) and work/plan_check.json (the flags).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess

from PIL import Image, ImageDraw

from skits import draw, story, story_auto

WPS = 3.4               # narration speed after the +24% rate (words per second), close enough for staging
SAFE = (140, 940)       # a face centre outside this band sits in the Shorts side UI


def timed(ep) -> tuple[list[dict], float]:
    beats = story_auto.to_beats(ep)
    t = 0.0
    for b in beats:
        words = b["say"].split()
        d = max(1.4, len(words) / WPS + 0.3)
        b.update(t=(t, t + d), lead=0.0, words=[(i / WPS, (i + 0.8) / WPS, w) for i, w in enumerate(words)])
        t += d
    return beats, t


def shot_frames(beats, states) -> list[tuple[int, int]]:
    """(beat index, frame) for the middle of every shot: a shot ends where the camera jumps."""
    out, start = [], 0
    def key(s):
        return (s.get("scene"), s.get("world"), round(s.get("frame_w", 0), 1), s.get("cam_yaw") and round(s["cam_yaw"] / 6))
    for i in range(1, len(states) + 1):
        if i == len(states) or key(states[i]) != key(states[i - 1]) and abs(states[i]["frame_w"] - states[i - 1]["frame_w"]) > 0.4:
            mid = (start + i) // 2
            tm = mid / story.FPS
            bi = next((k for k, b in enumerate(beats) if b["t"][0] <= tm < b["t"][1]), len(beats) - 1)
            out.append((bi, mid))
            start = i
    return out


def face_boxes(a: dict) -> dict:
    """Each face on screen as a pixel box, from the renderer's anchors (head top and feet).

    Only the eyes and mouth: the anchor's top is the top of the hat or hair, and a caption sitting on a cap or a
    fringe read as "text over Kevin's face (85%)" in 3 of 4 checked flags (12-30 gate test)."""
    out = {}
    for cid, v in a.items():
        if cid.startswith("_") or "top" not in v:
            continue
        h = max(40.0, abs(v["feet"] - v["top"]) * 0.3)      # a blocky head (with its hat) is about 30% of the height
        x = v["x"]                                           # (fx is the feet)
        out[cid] = (x - h * 0.36, v["top"] + h * 0.42, x + h * 0.36, v["top"] + h * 0.98)
    return out


def text_on_faces(base, over, a: dict, limit=6) -> list[tuple[str, int]]:
    """Faces that the drawn captions, tags or pop-ups cover: percent of the face box whose pixels changed sharply."""
    import numpy as np
    b, o = np.asarray(base.convert("RGB"), dtype=np.int16), np.asarray(over.convert("RGB"), dtype=np.int16)
    # only pixels that turned into caption ink: white or yellow letters. The overlay also grades, darkens and glows
    # the whole frame (night, twist, spotlight), and a plain pixel diff called that "text over Kevin's face (85%)"
    # on shots with no text near any face (12-30 gate test, 6 of 6 checked text flags)
    white = (o >= 225).all(axis=2)
    yellow = (o[..., 0] >= 225) & (o[..., 1] >= 170) & (o[..., 2] <= 110)
    diff = (np.abs(b - o).max(axis=2) > 90) & (white | yellow)
    out = []
    for cid, (x0, y0, x1, y1) in face_boxes(a).items():
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(1080, int(x1)), min(1920, int(y1))
        if x1 - x0 < 10 or y1 - y0 < 10:
            continue
        p = int(100 * diff[y0:y1, x0:x1].mean())
        if p >= limit:
            out.append((cid, p))
    return out


def name_flags(b, on_screen) -> list[str]:
    """The narration names someone the shot doesn't show."""
    flags, say = [], b["say"].lower()
    names = {"barry": "barry", "kevin": "kevin", "mia": "mia", "slayer": "slayer"}
    for word, cid in names.items():
        if re.search(rf"\b{word}\b", say) and cid not in on_screen and b.get("voice") != cid:
            flags.append(f"says '{word}' but {cid} is not in the shot")
    for word in ("grandma", "grandpa", "mayor", "mom", "dad", "teacher", "mailman", "monster", "dragon", "giant"):
        if re.search(rf"\b{word}s?\b", say) and not any(c.startswith("townie") for c in on_screen):
            flags.append(f"says '{word}' but nobody new is in the shot")
    return flags


def run(index=0, work="work", rejected=None, text=False):
    work = os.path.abspath(work)
    os.makedirs(work, exist_ok=True)
    st = json.load(open(story_auto.STATE))
    ep = st["rejected"][-1 - rejected] if rejected is not None else st["queue"][index]   # the queue can be empty
    beats, total = timed(ep)
    states = story.states(beats, total)
    shots = shot_frames(beats, states)
    jl, anc, mp4 = (os.path.join(work, "plan_check" + e) for e in (".jsonl", ".anchors.json", ".mp4"))
    with open(jl, "w") as f:
        f.write(json.dumps(dict(fps=story.FPS, anchors=anc, ffmpeg_out=["-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
                                                                         "-pix_fmt", "yuv420p", "-y", mp4])) + "\n")
        for _, fr in shots:
            f.write(json.dumps(states[fr], separators=(",", ":")) + "\n")
    subprocess.run(["node", "skits/render3d.mjs", jl], check=True, stdout=subprocess.DEVNULL)
    an = json.load(open(anc))
    frames = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            capture_output=True, check=True).stdout
    W, H = 1080, 1920
    tw, th = 270, 480
    cols = 8
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 70)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    f = draw.font(22)
    report = []
    for n, ((bi, fr), a) in enumerate(zip(shots, an)):
        opener = "cam_pos" in states[fr]   # the fly-in: a high, moving wide shot where tiny townsfolk sit anywhere
        img = Image.frombytes("RGB", (W, H), frames[n * W * H * 3:(n + 1) * W * H * 3])
        cover = []
        if text:                     # captions, PART label, tags and fx as they will be drawn over this frame
            story.ANCHORS.clear(); story.ANCHORS.extend([{}] * fr + [a or {}]); story._CAPY.clear()
            ov = story.overlay(img.convert("RGBA"), fr / story.FPS, beats, draw).convert("RGB")
            cover = text_on_faces(img, ov, a or {})
            img = ov
        img = img.resize((tw, th))
        x0, y0 = (n % cols) * tw, (n // cols) * (th + 70)
        sheet.paste(img, (x0, y0))
        b = beats[bi]
        s = states[fr]
        on = [c["id"] for c in s.get("chars", [])]
        flags = []
        for cid, v in (a or {}).items():
            if cid.startswith("_"):
                continue
            if not opener and not SAFE[0] < v.get("fx", v["x"]) < SAFE[1]:
                flags.append(f"{cid} face at x {v.get('fx', v['x'])}")
        for c in s.get("chars", []):
            if c.get("lie") and c["id"] in (a or {}) and not 200 < a[c["id"]]["x"] < 880:
                flags.append(f"{c['id']} lying near the edge")
        if len([c for c in on if c in (a or {})]) == 1 and abs((a or {}).get(on[0], {}).get("x", 540) - 540) < 60:
            flags.append("solo, dead centre")
        flags += name_flags(b, on)
        flags += [f"text over {c}'s face ({p}%)" for c, p in cover]
        flags += [c for c in (a or {}).get("_clash", []) if not c.endswith("-in-set")]   # a hand resting on a counter or wall
        tm = fr / story.FPS
        words = " ".join(w for (w0, w1, w) in b["words"] if b["t"][0] + w0 <= tm + 0.6 and b["t"][0] + w1 >= tm - 0.6)
        d.text((x0 + 6, y0 + th + 4), f"{n} b{bi} {b.get('setup', '')[:14]}", font=f, fill=(180, 180, 190))
        d.text((x0 + 6, y0 + th + 30), words[:30], font=f, fill=(255, 255, 255))
        if flags:
            d.rectangle([x0, y0, x0 + tw - 1, y0 + th - 1], outline=(255, 60, 60), width=4)
        report.append(dict(shot=n, beat=bi, t=round(tm, 1), setup=b.get("setup"), chars=on, say=b["say"], flags=flags))
    sheet.save(os.path.join(work, "plan_check.jpg"), quality=85)
    json.dump(report, open(os.path.join(work, "plan_check.json"), "w"), indent=1, ensure_ascii=False)
    bad = [r for r in report if r["flags"]]
    print(f"{ep['title']}: {len(report)} shots, {len(bad)} flagged")
    for r in bad:
        print(f"  shot {r['shot']} beat {r['beat']} {r['setup']}: " + "; ".join(r["flags"]))
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", type=int, default=0)
    ap.add_argument("--rejected", type=int, default=None, help="check the Nth newest rejected story instead (0 = newest)")
    ap.add_argument("--text", action="store_true", help="draw the captions, tags and fx on the stills too")
    a = ap.parse_args()
    run(a.index, rejected=a.rejected, text=a.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
