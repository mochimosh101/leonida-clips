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
                 seed: int = 3, idle_expr: str = "neutral") -> str:
    envs = [(start, anim.envelope(mp3), expr) for start, mp3, expr in lines]
    w, h = int(640 * scale), int(820 * scale)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS),
         "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    n = int(dur * FPS) + 1
    for i in range(n):
        t = i / FPS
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
