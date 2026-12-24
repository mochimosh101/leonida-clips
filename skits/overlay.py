"""Animated host overlay for clip Shorts: the cartoon host (e.g. Barry) stays on screen, watches the clip,
and moves his mouth, head and hands in time with each of his voice lines.

    make_overlay("barry", [(0.2, "hook.mp3", "smug"), (31.0, "verdict.mp3", "happy")], 45.0, "host.mov")
"""
import subprocess

import numpy as np
from PIL import Image

from . import anim, draw

FPS = anim.FPS


def make_overlay(cid: str, lines: list[tuple[float, str, str]], dur: float, out: str, scale: float = 0.62,
                 seed: int = 3, idle_expr: str = "neutral", style: str = "3d") -> str:
    envs = [(start, anim.envelope(mp3), expr) for start, mp3, expr in lines]
    if style == "3d":
        try:
            return _overlay_3d(cid, envs, dur, out, scale, seed, idle_expr)
        except Exception as e:  # noqa: BLE001
            print(f"3D host overlay failed ({e}); using the 2D look")
    w, h = int(640 * scale), int(820 * scale)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS),
         "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    n = int(dur * FPS) + 1
    for i in range(n):
        t = i / FPS
        p, expr, mouth, speaking = _state(envs, t, seed, idle_expr)
        look = 0.0 if speaking else -0.9     # glances up-left at the gameplay when not talking
        img = draw.character(cid, expr, mouth, arm_l=p["arm_l"], arm_r=p["arm_r"], head_tilt=p["head_tilt"],
                             head_dy=p["head_dy"], blink=anim.blink(t, seed), look=look, scale=scale)
        if p["dy"]:
            canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            canvas.alpha_composite(img, (0, int(p["dy"] * scale)))
            img = canvas
        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("overlay encode failed")
    return out


def _state(envs, t, seed, idle_expr):
    """Pose, expression and mouth of the host at time t (speaking lines in envs, idle look in between)."""
    speaking, env_v, mouth, beat, expr = False, 0.0, 0, 0, idle_expr
    done = [e for start, env, e in envs if t > start + len(env) / FPS]
    if done and done[-1] != "shocked":
        expr = done[-1]          # keeps the look of his last line (a smug hook stays smug while he watches)
    for start, env, e in envs:
        k = int((t - start) * FPS)
        if 0 <= k < len(env) + 6:
            speaking, expr = True, e
            env_v = float(env[k]) if k < len(env) else 0.0
            mouth = anim.mouth_level(env, k)
            beat = int((t - start) / 0.55)   # change gesture about every half second
            break
    p = anim.pose(t, seed, speaking, env_v, beat, expr=expr)
    p["env_v"] = env_v
    p["beat"] = beat
    return p, expr, mouth, speaking


def _overlay_3d(cid, envs, dur, out, scale, seed, idle_expr):
    """Same host as the skits, rendered in 3D (skits/render3d.mjs) on a transparent background."""
    import json
    import os
    import tempfile
    w, h = int(640 * scale) // 2 * 2, int(820 * scale) // 2 * 2
    n = int(dur * FPS) + 1
    sm, turn = None, 0.0
    root = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory() as work:
        jl = os.path.join(work, "host.jsonl")
        with open(jl, "w") as f:
            f.write(json.dumps(dict(fps=FPS, transparent=True, size=[w, h],
                                    ffmpeg_out=["-c:v", "qtrle", "-pix_fmt", "argb", out])) + "\n")
            for i in range(n):
                t = i / FPS
                p, expr, mouth, speaking = _state(envs, t, seed, idle_expr)
                # Mochi 2026-12-10: "Barry still has a long neck": the clip host used the old toy; it now uses the
                # same v2 cast as the stories (short neck, elbows, knees) with the jointed acting
                wi = p.get("beat", 0)
                jp = anim.joints(t, seed, word_idx=(wi if speaking else None), word_age=(t % 0.55),
                                 talking=speaking, expr=expr)
                sm = dict(jp) if sm is None else {k: sm[k] + (jp[k] - sm[k]) * 0.3 for k in anim.JOINT_KEYS}
                turn += ((0.0 if speaking else -16.0) - turn) * 0.12
                ch = dict(id=cid, x_px=540, dy_px=round(p["dy"] * 0.6, 1), head_dy=round(p["head_dy"], 1),
                          expr=expr, mouth=int(mouth), blink=bool(anim.blink(t, seed)),
                          look=0.0 if speaking else -0.9, turn=round(turn, 1),
                          **{k: round(sm[k], 2) for k in anim.JOINT_KEYS if k != "nod"},
                          nod=round(sm["nod"] - p["env_v"] * 4, 2))
                f.write(json.dumps(dict(scene="none", transparent=True, avatars="v2", frame_w=6.4, floor_frac=0.965,
                                        cam_y=3.4, chars=[ch]), separators=(",", ":")) + "\n")
        subprocess.run(["node", os.path.join(root, "render3d.mjs"), jl], check=True, timeout=1800)
    return out
