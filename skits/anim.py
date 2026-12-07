"""Make the cartoon cast move with their voice: lip sync from the audio's loudness, head bobs and hand
gestures on the stressed beats, blinks, idle breathing, plus one-shot actions (jump, fall, wave, dance...)."""
import math
import subprocess

import numpy as np

FPS = 30


def envelope(audio_path: str, fps: int = FPS) -> np.ndarray:
    """Loudness of a voice clip per video frame, 0..1."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio_path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = max(1, len(a) // hop)
    rms = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1)) if len(a) >= hop else np.zeros(1)
    peak = np.percentile(rms, 95) if rms.max() > 0 else 1
    return np.clip(rms / max(peak, 1e-4), 0, 1)


def mouth_level(env: np.ndarray, i: int) -> int:
    """0 closed, 1 small, 2 open, 3 wide, from loudness with a little smoothing."""
    if i < 0 or i >= len(env):
        return 0
    v = env[i] * 0.7 + (env[i - 1] if i > 0 else 0) * 0.3
    return 0 if v < 0.12 else 1 if v < 0.35 else 2 if v < 0.7 else 3


def blink(t: float, seed: int) -> bool:
    period = 2.6 + (seed % 7) * 0.25
    return ((t + seed * 0.37) % period) < 0.11


class Pose(dict):
    pass


def pose(t: float, seed: int, speaking: bool, env_v: float, beat: int, action: str = "", action_t: float = 0.0,
         expr: str = "neutral") -> dict:
    """Body pose at time t. beat = index of the word being said (changes the hand gesture)."""
    breathe = math.sin(t * 2.2 + seed) * 2.5
    p = dict(arm_l=4 + breathe, arm_r=4 - breathe, leg=0, head_tilt=math.sin(t * 1.3 + seed) * 2,
             head_dy=breathe * 0.6, dx=0.0, dy=0.0, rot=0.0, squash=1.0, look=0.0)
    if speaking:
        g = beat % 4
        lift = 12 + env_v * 26
        if g == 0:
            p["arm_r"] = 35 + lift
        elif g == 1:
            p["arm_r"], p["arm_l"] = 25 + lift, 20 + lift * 0.6
        elif g == 2:
            p["arm_l"] = 30 + lift
        else:
            p["arm_r"] = 70 + lift * 0.5      # point
        p["head_tilt"] += math.sin(t * 7 + seed) * 3 * env_v + (4 if g % 2 else -4)
        p["head_dy"] += -env_v * 7
        p["dy"] = -env_v * 6
    if expr == "angry":
        p["arm_l"] = p["arm_r"] = max(p["arm_r"], 15) if not speaking else p["arm_r"]
    if expr == "shocked" and not speaking:
        p["arm_l"], p["arm_r"] = 120, 120
    a, u = action, action_t
    if a == "jump" and 0 <= u < 0.8:
        k = u / 0.8
        p["dy"] -= math.sin(k * math.pi) * 260
        p["arm_l"] = p["arm_r"] = 150
        p["leg"] = 18 * math.sin(k * math.pi)
    elif a == "fall" and u >= 0:
        p["dy"] += max(0.0, u - 0.25) ** 2 * 3200
        p["rot"] = min(u * 220, 160)
        p["arm_l"] = p["arm_r"] = 160 + math.sin(u * 30) * 20
    elif a == "shake" and 0 <= u < 0.8:
        p["dx"] = math.sin(u * 60) * 16 * (1 - u / 0.8)
    elif a == "dance":
        p["dy"] -= abs(math.sin(t * 6)) * 40
        p["arm_l"] = 90 + math.sin(t * 6) * 60
        p["arm_r"] = 90 - math.sin(t * 6) * 60
        p["head_tilt"] += math.sin(t * 6) * 10
        p["leg"] = math.sin(t * 6) * 15
    elif a == "wave":
        p["arm_r"] = 150 + math.sin(t * 14) * 20
    elif a == "facepalm":
        p["arm_r"] = 165
        p["head_tilt"] = -8
    elif a == "spin" and 0 <= u < 0.6:
        p["squash"] = abs(math.cos(u / 0.6 * math.pi * 2))
    elif a == "walk_in" and u >= 0:
        k = min(1.0, u / 0.7)
        p["dx"] = (1 - k) * 700
        p["leg"] = math.sin(u * 18) * 22 * (1 - k)
        p["arm_l"] = p["arm_r"] = math.sin(u * 18) * 25 * (1 - k) + 5
    elif a == "walk_out" and u >= 0:
        k = min(1.0, u / 0.7)
        p["dx"] = k * 760
        p["leg"] = math.sin(u * 18) * 22
    # story actions (Mochi 2026-12-07: "everyone's just standing")
    elif a == "cheer":
        p["dy"] -= abs(math.sin(t * 7)) * 60
        p["arm_l"] = p["arm_r"] = 160 + math.sin(t * 14) * 12
    elif a == "cry":
        p["arm_l"] = p["arm_r"] = 140
        p["head_tilt"] = math.sin(t * 9) * 4
        p["head_dy"] += 6
        p["dy"] += math.sin(t * 18) * 3
    elif a == "run":
        p["leg"] = math.sin(t * 22) * 38
        p["arm_l"] = math.sin(t * 22) * 50 + 20
        p["arm_r"] = -math.sin(t * 22) * 50 + 20
        p["dy"] -= abs(math.sin(t * 22)) * 30
        p["rot"] = 6
    elif a == "point":
        p["arm_r"] = 85
    elif a == "show":                      # holds the prop up toward the camera
        p["arm_r"] = 95 + math.sin(t * 3) * 4
    elif a == "look_phone":
        p["arm_r"] = 70
        p["nod"] = 14
    elif a == "check_time":
        p["arm_r"] = 80
        p["nod"] = 10
        p["head_tilt"] = 6
    elif a == "think":
        p["arm_r"] = 130
        p["head_tilt"] = 10 + math.sin(t * 2) * 3
    elif a == "scared":
        p["arm_l"] = p["arm_r"] = 120
        p["dx"] = math.sin(t * 50) * 5
        p["squash"] = 0.96
    elif a == "sneak":
        p["leg"] = math.sin(t * 8) * 14
        p["squash"] = 0.88
        p["arm_l"] = p["arm_r"] = 40
    elif a == "bow":
        p["nod"] = 35
        p["arm_l"] = p["arm_r"] = 5
    return p
