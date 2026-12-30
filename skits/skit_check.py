"""Skit check: one still per shot of a skit, with its name tags and speech bubble, before a full render (12-30).

The skit reviewer kept failing the same faults (a face under YouTube's buttons, an arm through a head, the same
two-shot for the whole skit, a bubble over a face). This runs a queued or rejected skit through the real staging
(main._cast_plan -> main._skit_states -> skits/render3d.mjs -> main._skit_overlay) with estimated word timings and
no voice, renders the middle of every shot, and lists what it can check from the renderer's anchors:

    python -m skits.skit_check --rejected 0     # the newest rejected skit
    python -m skits.skit_check --index 0        # the first queued skit
Writes work/skit_check.jpg (a contact sheet) and work/skit_check.json (the flags).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from skits import draw, main, plan_check

WPS = 3.0
STATE = os.path.join(main.ROOT, "state", "roblox-skits.json")


def timeline_for(ep) -> tuple[list[dict], float]:
    """main.render's timeline without the voice: words at WPS, a silent mouth envelope."""
    t, out = 0.6, []
    for i, ln in enumerate(ep["lines"]):
        words = ln["text"].split()
        d = max(1.2, len(words) / WPS + 0.2)
        start = t + (0.5 if ln["action"] == "walk_in" else 0)
        out.append(dict(start=start, dur=d, words=[(k / WPS, (k + 0.8) / WPS, w) for k, w in enumerate(words)],
                        env=np.zeros(int(d * main.FPS) + 2), mp3="", idx=i, last=i == len(ep["lines"]) - 1, **ln))
        t = start + d + (0.55 if ln["action"] in ("fall", "jump", "walk_out") else 0.12)
    return out, t + 0.8


def shots(states) -> list[int]:
    """The middle frame of every shot: a shot ends where the camera jumps."""
    cuts = [0] + [i for i in range(1, len(states))
                  if abs(states[i]["frame_w"] - states[i - 1]["frame_w"]) > 0.5
                  or abs(states[i]["cam_x_st"] - states[i - 1]["cam_x_st"]) > 0.8] + [len(states)]
    return [(a + b) // 2 for a, b in zip(cuts, cuts[1:]) if b - a >= 6]


def run(ep, work="work"):
    work = os.path.abspath(work)
    os.makedirs(work, exist_ok=True)
    timeline, total = timeline_for(ep)
    order, present_at, _, _ = main._cast_plan(ep, timeline)
    seeds = {c: i * 5 + 1 for i, c in enumerate(main.CAST_IDS)}
    states, meta = main._skit_states(ep, timeline, total, present_at, order, seeds)
    frames = shots(states)
    jl, anc, mp4 = (os.path.join(work, "skit_check" + e) for e in (".jsonl", ".anchors.json", ".mp4"))
    with open(jl, "w") as f:
        f.write(json.dumps(dict(fps=main.FPS, anchors=anc, ffmpeg_out=["-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
                                                                        "-pix_fmt", "yuv420p", "-y", mp4])) + "\n")
        for fr in frames:
            f.write(json.dumps(states[fr], separators=(",", ":")) + "\n")
    subprocess.run(["node", "skits/render3d.mjs", jl], check=True, stdout=subprocess.DEVNULL, cwd=main.ROOT)
    an = json.load(open(anc))
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    W, H, tw, th, cols = draw.W, draw.H, 270, 480, 8
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 46)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    f = draw.font(22)
    report, angles = [], []
    for n, (fr, a) in enumerate(zip(frames, an)):
        img = Image.frombytes("RGB", (W, H), raw[n * W * H * 3:(n + 1) * W * H * 3])
        full = [dict()] * fr + [a or {}]
        ov = main._skit_overlay(img.convert("RGBA"), fr, meta, full, timeline, ep, 1, {}, []).convert("RGB")
        flags = []
        for cid, v in (a or {}).items():
            if cid.startswith("_"):
                continue
            if 0 < v["x"] < W and not plan_check.SAFE[0] < v.get("fx", v["x"]) < plan_check.SAFE[1]:
                flags.append(f"{cid} face at x {v.get('fx', v['x'])}")
        flags += [f"text over {c}'s face ({p}%)" for c, p in plan_check.text_on_faces(img, ov, a or {})]
        flags += list((a or {}).get("_clash", []))
        cur = meta[fr][0]
        if cur is not None and cur["who"] not in (a or {}):
            flags.append(f"{cur['who']} speaks but is not in the shot")
        st = states[fr]
        angles.append((round(st["frame_w"]), round(st.get("cam_yaw", 0) / 6), len(st["chars"])))
        x0, y0 = (n % cols) * tw, (n // cols) * (th + 46)
        sheet.paste(ov.resize((tw, th)), (x0, y0))
        d.text((x0 + 6, y0 + th + 6), f"{n} {fr / main.FPS:.1f}s {(cur or {}).get('who', '')}", font=f, fill=(220, 220, 230))
        if flags:
            d.rectangle([x0, y0, x0 + tw - 1, y0 + th - 1], outline=(255, 60, 60), width=4)
        report.append(dict(shot=n, t=round(fr / main.FPS, 1), flags=flags))
    same = sum(1 for x, y in zip(angles, angles[1:]) if x == y)
    sheet.save(os.path.join(work, "skit_check.jpg"), quality=85)
    json.dump(dict(shots=report, repeated_angles=same), open(os.path.join(work, "skit_check.json"), "w"), indent=1)
    bad = [r for r in report if r["flags"]]
    print(f"{ep['title']}: {len(report)} shots, {len(bad)} flagged, {same} cuts to the same framing")
    for r in bad:
        print(f"  shot {r['shot']} {r['t']}s: " + "; ".join(r["flags"]))
    return report


def cli() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", type=int, default=0)
    ap.add_argument("--rejected", type=int, default=None, help="the Nth newest rejected skit (0 = newest)")
    a = ap.parse_args()
    st = json.load(open(STATE))
    run(st["rejected"][-1 - a.rejected] if a.rejected is not None else st["queue"][a.index])
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
