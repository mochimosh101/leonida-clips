"""Stage check: render every shot setup with every move and list what clips into what (12-24).

Each dry run turned up new clipping (hands in the shop counter, a cup in Barry's face, two kids fused), because
nothing tested a setup with a move before a story used it. This renders short test beats through the real story
path (story_auto.to_beats -> story.states -> skits/render3d.mjs) and reads the renderer's overlap list
(scene.js clashCheck, saved in the anchors under "_clash").

    python -m skits.stage_check                      # every setup x a set of moves, 4 frames each
    python -m skits.stage_check --setups shop_counter --actions facepalm,show --holds cup
Writes work/stage_check.json: {case: [clash, ...]} for the cases that clash.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
from collections import Counter

from skits import story, story_auto

CAST = ["kevin", "mia", "slayer"]
MOVES = ["", "point", "wave", "cheer", "facepalm", "think", "cry", "scared", "shake", "show", "punch", "fight", "hit",
         "knockback", "throw", "sword", "magic", "push", "eat", "chop", "pickup", "jump", "dance", "spin", "walk_in",
         "run", "sneak", "open", "carry", "block", "strut", "hide", "look_phone", "check_time", "bow"]
HOLDS = ["", "cup", "phone", "sword", "book"]
SAMPLES = (0.5, 1.2, 2.0)       # seconds into each 2.4 s test beat


def cases(setups, moves, holds):
    for name in setups:
        su = story_auto.SETUPS[name]
        n = len(su["slots"])
        lead = ["barry"] + CAST if su.get("barry_first") else CAST
        chars = lead[:n]
        for mv, hd in itertools.product(moves, holds):
            if hd and mv in ("sword", "chop") and hd != "sword":
                continue
            yield name, chars, mv, hd


def beat_for(name, chars, mv, hd, speaker):
    n = len(chars)
    return dict(setup=name, chars=chars, say="Test line for the stage check.", voice=speaker,
                exprs=["neutral"] * n, actions=[mv] + ["nod"] * (n - 1),
                holds=[hd] + [""] * (n - 1), action=mv, night=False, mood="calm", fx="")


def run(setups, moves, holds, work="work"):
    work = os.path.abspath(work)
    os.makedirs(work, exist_ok=True)
    lst = list(cases(setups, moves, holds))
    src = [beat_for(nm, ch, mv, hd, ch[1] if len(ch) > 1 else "narrator") for nm, ch, mv, hd in lst]
    ep = dict(beats=src)
    beats = story_auto.to_beats(ep)
    t, D = 0.0, 2.4
    for b in beats:
        b.update(t=(t, t + D), lead=0.0, words=[(0.1, 0.6, "test"), (0.7, 1.4, "line")], push=0.0)
        b.pop("end", None)
        t += D
    states = story.states(beats, t)
    frames, keys = [], []
    for k, b in enumerate(beats):
        for s in SAMPLES:
            frames.append(states[int((b["t"][0] + s) * story.FPS)])
            keys.append(k)
    jl = os.path.join(work, "stage_check.jsonl")
    anc = os.path.join(work, "stage_check.anchors.json")
    with open(jl, "w") as f:
        f.write(json.dumps(dict(fps=story.FPS, anchors=anc, ffmpeg_out=["-c:v", "libx264", "-preset", "ultrafast", "-crf", "30",
                                                                         "-pix_fmt", "yuv420p", "-y", os.path.join(work, "stage_check.mp4")])) + "\n")
        for fr in frames:
            f.write(json.dumps(fr, separators=(",", ":")) + "\n")
    subprocess.run(["node", "skits/render3d.mjs", jl], check=True)
    an = json.load(open(anc))
    report, kinds = {}, Counter()
    for k, a in zip(keys, an):
        edge = [f"{cid}:cut-at-edge" for cid, v in (a or {}).items()
                if not cid.startswith("_") and (40 < v["x"] < 110 or 970 < v["x"] < 1040)]   # head half out of frame
        for c in (a or {}).get("_clash", []) + edge:
            nm, ch, mv, hd = lst[k]
            key = f"{nm} | {mv or 'idle'} | {hd or '-'}"
            report.setdefault(key, set()).add(c)
            kinds[c.split(":", 1)[1].split("-in-")[0] if "-in-" in c else c.split(":", 1)[1]] += 1
    report = {k: sorted(v) for k, v in sorted(report.items())}
    json.dump(report, open(os.path.join(work, "stage_check.json"), "w"), indent=1)
    print(f"{len(lst)} cases, {len(report)} clash")
    for k, v in report.items():
        print(" ", k, "->", ", ".join(v))
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--setups", default=",".join(story_auto.SETUPS))
    ap.add_argument("--actions", default=",".join(MOVES))
    ap.add_argument("--holds", default=",".join(HOLDS))
    a = ap.parse_args()
    run(a.setups.split(","), a.actions.split(","), a.holds.split(","))
    return 0


if __name__ == "__main__":
    sys.exit(main())
