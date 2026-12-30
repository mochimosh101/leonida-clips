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


# ---------------------------------------------------------------------------------------------------------------
# Jointed acting for the v2 cast (elbows, knees, waist, head). Mochi 2026-12-09: "the other one is better, just
# needs better rigging and animation". Layers: idle life (breathing, weight shift, small looks) -> talking
# gestures on each word -> listening (head and chest toward the speaker) -> emotion pose -> held prop -> action.
JOINT_KEYS = ("arm_l", "arm_r", "out_l", "out_r", "elbow_l", "elbow_r", "leg_l", "leg_r", "knee_l", "knee_r",
              "lean", "twist", "sway", "nod", "head_yaw", "head_tilt", "bob")
BIG_ACTIONS = {"jump", "fall", "dance", "spin", "walk_in", "walk_out", "run", "sneak", "cheer", "wave"}


def _ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _pulse(age: float, length: float) -> float:
    return math.sin(age / length * math.pi) if 0 <= age <= length else 0.0


def joints(t: float, seed: int, *, word_idx: int | None = None, word_age: float = 99.0, talking: bool = False,
           expr: str = "neutral", action: str = "", action_t: float = 0.0, hold: str = "",
           listen_side: float = 0.0, expr_t: float = 9.0) -> dict:
    """Full jointed pose at time t. word_idx/word_age: the word this character is saying now (talking=True),
    listen_side: -1/1 when someone to the left/right is talking. expr_t: seconds since the expression started."""
    br = math.sin(t * 2.1 + seed)
    p = dict(arm_l=3 + br * 1.5, arm_r=3 - br * 1.5, out_l=6, out_r=6, elbow_l=14 + br * 2, elbow_r=14 - br * 2,
             leg_l=0.0, leg_r=0.0, knee_l=0.0, knee_r=0.0,
             lean=2 + br * 0.6, twist=math.sin(t * 0.7 + seed) * 4, sway=math.sin(t * 0.5 + seed) * 2,
             nod=br * 1.2, head_yaw=math.sin(t * 0.45 + seed * 1.3) * 6, head_tilt=math.sin(t * 0.9 + seed) * 2.5,
             bob=0.0)
    shift = math.sin(t * 0.5 + seed * 0.7)                       # weight from one leg to the other
    p["knee_l"], p["knee_r"] = max(0.0, shift) * 7, max(0.0, -shift) * 7

    # talking: a gesture per word, varied by the word, with a nod and a lean into the line
    if talking and word_idx is not None:
        g = _pulse(word_age, 0.5)
        kind = (word_idx * 7 + seed) % 6
        if kind == 0:
            p.update(arm_r=32 + 22 * g, elbow_r=72 + 18 * g, out_r=10)
        elif kind == 1:
            p.update(arm_l=26 + 14 * g, arm_r=26 + 14 * g, elbow_l=62, elbow_r=62, out_l=22 + 12 * g, out_r=22 + 12 * g)
        elif kind == 2:
            p.update(arm_l=34 + 22 * g, elbow_l=76 + 14 * g, out_l=10)
        elif kind == 3:
            p.update(arm_r=70 + 8 * g, elbow_r=12, out_r=8)                 # point at the listener
        elif kind == 4:
            p.update(arm_r=24, elbow_r=112, out_r=-30)                      # hand to chest
        else:
            p.update(arm_l=18 + 10 * g, elbow_l=88, arm_r=40 + 20 * g, elbow_r=55, out_r=18)
        p["nod"] += -7 * _pulse(word_age, 0.28)
        p["lean"] += 5 + 3 * g
        p["head_tilt"] += (5 if word_idx % 2 else -5) * g
    elif listen_side:
        p["head_yaw"] = 20 * listen_side + math.sin(t * 0.6 + seed) * 3
        p["twist"] = 9 * listen_side
        p["nod"] += 5 * max(0.0, math.sin(t * 2.4 + seed)) ** 6           # the odd little nod

    # emotions
    if expr == "sad":
        p.update(lean=12, nod=p["nod"] + 18, head_tilt=p["head_tilt"] + 4)
        if not talking:
            p.update(arm_l=2, arm_r=2, elbow_l=6, elbow_r=6, out_l=3, out_r=3)
    elif expr == "angry":
        p["lean"] += 7
        p["nod"] -= 4
        if not talking:
            p.update(arm_l=22, arm_r=22, elbow_l=96, elbow_r=96, out_l=20, out_r=20)   # fists up
    elif expr == "shocked":
        k = 1 - 0.45 * _ease((expr_t - 0.4) / 0.8)                                 # big recoil that settles
        r = _ease(expr_t / 0.15)
        if not talking:
            p.update(arm_l=105 * k * r, arm_r=105 * k * r, elbow_l=65, elbow_r=65, out_l=30, out_r=30)
        p["lean"] = -10 * k
        p["nod"] -= 8 * k
    elif expr == "happy":
        p["head_tilt"] += math.sin(t * 3 + seed) * 4
        if talking:
            p["bob"] = abs(math.sin(t * 6.5)) * 0.06
    elif expr == "smug":
        p.update(head_tilt=p["head_tilt"] + 8, lean=p["lean"] - 4)
        if not talking:                                                             # arms folded
            p.update(arm_l=36, arm_r=40, elbow_l=104, elbow_r=100, out_l=-26, out_r=-30)

    # a held prop sits in front of the chest; "show" holds it out to the camera, off to the side of the face
    if hold:
        if action == "show":
            p.update(arm_r=58 + math.sin(t * 2.5) * 3, elbow_r=32, out_r=22)
        else:
            p.update(arm_r=26, elbow_r=78, out_r=6)

    a, u = action, action_t
    if a and u >= 0:
        if a == "facepalm":
            p.update(arm_r=135, elbow_r=60, out_r=-6, nod=14, head_tilt=-4)   # hand on the forehead, not through the face (12-29 plan check)
        elif a == "think":
            p.update(arm_r=40, elbow_r=125, out_r=-18, head_tilt=10 + math.sin(t * 2) * 3, head_yaw=-12, arm_l=22, elbow_l=95)
        elif a == "cry":
            p.update(arm_l=18, arm_r=24, elbow_l=44, elbow_r=56, out_l=-6, out_r=-6, nod=18, lean=10,   # slumped sob: head down, arms hang forward (hands-to-face read as flexing and clipped the head, 12-24)
                     head_tilt=math.sin(t * 9) * 3, bob=math.sin(t * 18) * 0.02)
        elif a == "throw":                 # wind up over the shoulder, then the arm snaps forward and stays out
            k = _ease(min(1.0, max(0.0, (u - 0.25) / 0.15)))
            p.update(arm_r=150 - 70 * k, elbow_r=60 - 56 * k, out_r=14, lean=-5 + 11 * k, head_yaw=-8 * k)
        elif a in ("scared", "hide"):      # hide: the crouch squashed hands into knees (sample 4); cower instead
            p.update(arm_l=70, arm_r=70, elbow_l=104, elbow_r=104, out_l=24, out_r=24, knee_l=16, knee_r=16, lean=-6,
                     sway=math.sin(t * 40) * 1.5)
        elif a == "look_phone":
            p.update(arm_r=44, elbow_r=88, out_r=4, nod=26)
        elif a == "check_time":
            p.update(arm_l=52, elbow_l=92, out_l=4, nod=22, head_yaw=-14)
        elif a == "point":
            p.update(arm_r=86, elbow_r=4, out_r=8, lean=p["lean"] + 4)
        elif a == "bow":
            p.update(lean=40 * _pulse(u, 1.4), nod=12 * _pulse(u, 1.4), arm_l=4, arm_r=4)
        elif a == "wave":
            p.update(arm_r=150, out_r=28, elbow_r=22 + math.sin(t * 13) * 22)
        elif a == "cheer":
            p.update(arm_l=160, arm_r=160, out_l=24, out_r=24, elbow_l=18, elbow_r=18,
                     bob=abs(math.sin(t * 7)) * 0.35, knee_l=abs(math.cos(t * 7)) * 14, knee_r=abs(math.cos(t * 7)) * 14)
        elif a == "dance":
            ph = t * 6
            p.update(arm_l=70 + math.sin(ph) * 50, arm_r=70 - math.sin(ph) * 50, elbow_l=70, elbow_r=70, out_l=30, out_r=30,
                     knee_l=max(0, math.sin(ph)) * 28, knee_r=max(0, -math.sin(ph)) * 28, twist=math.sin(ph) * 16,
                     head_tilt=math.sin(ph) * 9, bob=abs(math.sin(ph)) * 0.2)
        elif a == "jump" and u < 1.1:
            if u < 0.18:                                   # anticipation: crouch
                c = _ease(u / 0.18); p.update(knee_l=42 * c, knee_r=42 * c, lean=10 * c, arm_l=-20 * c, arm_r=-20 * c)
            elif u < 0.8:                                  # in the air: stretch, arms up
                p.update(arm_l=150, arm_r=150, elbow_l=20, elbow_r=20, out_l=20, out_r=20, knee_l=12, knee_r=24, lean=-4)
            else:                                          # land and settle
                c = 1 - _ease((u - 0.8) / 0.3); p.update(knee_l=34 * c, knee_r=34 * c, lean=8 * c)
        elif a in ("walk_in", "walk_out", "run", "sneak"):
            fast = a == "run"
            ph = t * (17 if fast else 10)
            amp = 40 if fast else 26
            p.update(leg_l=math.sin(ph) * amp, leg_r=-math.sin(ph) * amp,
                     knee_l=max(0.0, -math.sin(ph + 0.6)) * (60 if fast else 38), knee_r=max(0.0, math.sin(ph + 0.6)) * (60 if fast else 38),
                     arm_l=-math.sin(ph) * amp * 0.9 + 6, arm_r=math.sin(ph) * amp * 0.9 + 6, out_l=6, out_r=6,
                     elbow_l=(70 if fast else 25), elbow_r=(70 if fast else 25), lean=(14 if fast else 4),
                     bob=abs(math.sin(ph)) * (0.18 if fast else 0.09), nod=0)
            if a == "sneak":
                p.update(knee_l=p["knee_l"] + 25, knee_r=p["knee_r"] + 25, lean=18, arm_l=30, arm_r=30, elbow_l=80, elbow_r=80)
            if hold:
                p.update(arm_r=26, elbow_r=78)
        elif a == "fall":
            p.update(arm_l=160, arm_r=160, elbow_l=20, elbow_r=20, out_l=40, out_r=40)
    return p


# ---------- real animation clips (Quaternius UAL 1+2, CC0, assets/anims; played by skits/web/mocap.js) ----------
# Mochi 2026-12-15: "the animation looks bad and actions are non existent". Each action plays a real clip; a
# one-shot clip settles back into idle with a short crossfade. Actions with no clip keep the jointed poses above.
CLIP_LEN = {
    "Idle_Loop": 2.5, "Idle_Talking_Loop": 2.93, "Walk_Loop": 1.33, "Jog_Fwd_Loop": 0.93, "Sprint_Loop": 0.67,
    "Jump_Start": 1.33, "Jump_Loop": 2.5, "Jump_Land": 1.27, "Death01": 2.4, "Dance_Loop": 1.0, "Hit_Chest": 0.33,
    "Hit_Head": 0.43, "Hit_Knockback": 0.83, "Punch_Cross": 1.0, "Punch_Jab": 0.87, "Roll": 1.47, "Interact": 2.0,
    "PickUp_Table": 0.83, "Crouch_Fwd_Loop": 2.0, "Crouch_Idle_Loop": 2.93, "Sitting_Idle_Loop": 1.67,
    "Sitting_Talking_Loop": 2.93, "Push_Loop": 2.67, "Spell_Simple_Shoot": 0.5, "Sword_Regular_Combo": 3.0,
    "Idle_FoldArms_Loop": 2.5, "Idle_No_Loop": 2.5, "Yes": 2.5, "Idle_TalkingPhone_Loop": 2.93, "OverhandThrow": 1.33,
    "ClimbUp_1m": 0.67, "Slide_Loop": 2.0, "Consume": 1.33, "TreeChopping_Loop": 0.97, "Melee_Hook": 0.47,
    "Zombie_Walk_Fwd_Loop": 1.33, "Zombie_Scratch": 1.8, "NinjaJump_Start": 0.97, "NinjaJump_Land": 1.27,
    "Idle_Rail_Call": 2.5, "Chest_Open": 1.37, "Walk_Carry_Loop": 2.0, "Farm_Watering": 3.8, "Farm_PlantSeed": 2.77,
    "Farm_Harvest": 2.5, "Hit_Head": 0.43, "Fixing_Kneeling": 5.2, "LayToIdle": 1.53, "Swim_Fwd_Loop": 1.33,
    "Crouch_Idle_Loop": 2.93, "Sword_Block": 1.23, "Sitting_Talking_Loop": 2.93, "Walk_Formal_Loop": 1.33,
}
# action -> clip (speed); "jump" is a three-part sequence handled in clip_for
ACTION_CLIPS = {
    "walk_in": ("Sprint_Loop", 1.0), "walk_out": ("Sprint_Loop", 1.0), "run": ("Jog_Fwd_Loop", 1.0),
    "sneak": ("Walk_Loop", 0.6),   # 12-24 sample 4: the crouch walk folded the body; a slow careful walk
    "dance": ("Dance_Loop", 1.0), "fall": ("Death01", 1.3),
    "spin": ("Idle_Loop", 1.0),   # 12-24 stills: the mocap roll was a pile of limbs; a spin is now the idle turning on the spot "think": ("Idle_FoldArms_Loop", 1.0), "nod": ("Yes", 1.0), "shake": ("Idle_No_Loop", 1.0),
    "look_phone": ("Idle_TalkingPhone_Loop", 1.0),   # show: jointed (the mocap reach put the prop through Barry's head, sample 4)
   
    # new actions the writers can use now that they look right
    "punch": ("Punch_Cross", 1.0), "hit": ("Hit_Chest", 0.6), "knockback": ("Hit_Knockback", 0.8),
    # 12-24 stills: sitting on nothing read as a squat in mid-air, the slide and climb as a dive into the floor; old
    # episodes that still use them get a crouch, a run and a jump instead (writers no longer offer them)
    "sit": ("Idle_Loop", 1.0),   # throw is jointed now: the mocap throw folded into a headstand (sample 4)
    "slide": ("Jog_Fwd_Loop", 1.0), "sword": ("Sword_Regular_Combo", 1.0), "chop": ("TreeChopping_Loop", 1.0),
    "push": ("Push_Loop", 1.0), "eat": ("Consume", 1.0), "zombie": ("Zombie_Walk_Fwd_Loop", 1.0),
    "magic": ("Spell_Simple_Shoot", 0.7), "pickup": ("PickUp_Table", 1.0), "fight": ("Punch_Cross", 1.2),   # Melee_Hook folded the body over (stage check 12-24)
    # more emotes (Mochi 2026-12-24: "better rigging and holding of items and emotes")
    "open": ("Chest_Open", 1.0), "carry": ("Walk_Carry_Loop", 1.0),
    "plant": ("Farm_PlantSeed", 1.0),
    "ouch": ("Hit_Head", 0.6), "fix": ("Fixing_Kneeling", 1.0), "get_up": ("LayToIdle", 1.0),
    "block": ("Sword_Block", 1.0), "strut": ("Walk_Formal_Loop", 1.0),
}
# first-reaction clips for a new expression (the face shows the emotion; the body sells it)
EXPR_CLIPS = {"shocked": ("Hit_Chest", 0.5), "smug": ("Idle_FoldArms_Loop", 1.0), "angry": ("Idle_No_Loop", 1.0)}
FADE = 0.3


def _clip(name, ct):
    return dict(clip=name, clip_t=round(ct, 3))


def _then_idle(name, ct, idle, t):
    """Play a one-shot, then crossfade into the idle loop."""
    n = CLIP_LEN.get(name, 1.0)
    if ct <= n or "Loop" in name or name == "Death01":
        return _clip(name, ct)
    k = min(1.0, (ct - n) / FADE)
    return dict(clip=name, clip_t=round(n - 1e-3, 3), clip2=idle, clip2_t=round(t, 3), mix=round(k, 3))


# Moves that go somewhere (Mochi 12-24: "they're just running standing or skating standing"): the run, sneak, strut,
# zombie walk and carry used to loop on the spot. Now each travels for a set time at a speed that matches its steps
# (story.py moves the body), then stops, turns back to the front and settles into idle.
#   action: (units per second, seconds of travel, clip, clip speed)
TRAVEL = {"run": (3.4, 0.9, "Jog_Fwd_Loop", 0.85), "sneak": (1.2, 1.6, "Walk_Loop", 0.6),
          "strut": (1.7, 1.4, "Walk_Formal_Loop", 1.0), "zombie": (1.2, 1.6, "Zombie_Walk_Fwd_Loop", 0.9),
          "carry": (1.6, 1.4, "Walk_Carry_Loop", 1.0)}


def travel_dx(action: str, action_t: float) -> float:
    """How far (stage units, before direction) a travelling move has carried the body by action_t."""
    if action not in TRAVEL or action_t < 0:
        return 0.0
    v, dur = TRAVEL[action][:2]
    u = min(action_t, dur)
    ease = max(0.0, u - (dur - 0.2))           # the last 0.2 s slows to a stop instead of freezing mid-stride
    return v * (u - ease * ease / 0.4)


def clip_for(t: float, seed: int, *, action: str = "", action_t: float = 0.0, talking: bool = False,
             expr: str = "neutral", expr_t: float = 9.0, hold: str = "") -> dict | None:
    """Clip state for one character this frame, or None to keep the jointed poses (holding a prop, or an action
    without a clip: wave, cheer, facepalm, cry, point, bow, check_time)."""
    tt = t + seed * 0.37                    # each character's idle runs out of step with the others
    idle = "Idle_Talking_Loop" if talking else "Idle_Loop"
    if action and action_t >= 0:
        if action == "climb":
            action = "jump"
        if action == "knockback":         # the mocap knock-back ended in a pile of limbs: topple like a fall
            return _clip("Idle_Loop", 0.0)
        if action == "jump":
            a, b = CLIP_LEN["Jump_Start"] * 0.5, CLIP_LEN["Jump_Land"]
            ct = action_t * 1.6
            if ct < a:
                return _clip("Jump_Start", ct + CLIP_LEN["Jump_Start"] * 0.5)
            return _then_idle("Jump_Land", ct - a, idle, tt)
        if action == "fall":             # the classic stiff Roblox "oof" topple, flat in one clean piece (the mocap
            return _clip("Idle_Loop", 0.0)   # death fell toward the lens and read as a pile of limbs, 12-24 dry run)
        if action == "sleep":            # lies down and stays down, eyes shut (12-24 sample: "SNORING" over a crumpled sit)
            return _clip("Idle_Loop", 0.0)   # straight relaxed limbs; scene.js lays the whole body down (ch.lie)
        if action in TRAVEL:
            _, dur, name, speed = TRAVEL[action]
            if action_t < dur:
                return _clip(name, action_t * speed)
            k = min(1.0, (action_t - dur) / FADE)
            return dict(clip=name, clip_t=round(dur * speed, 3), clip2=idle, clip2_t=round(tt, 3), mix=round(k, 3))
        if action in ACTION_CLIPS:
            name, speed = ACTION_CLIPS[action]
            return _then_idle(name, action_t * speed, idle, tt)
        return None
    if hold:
        return None
    if expr in EXPR_CLIPS and 0 <= expr_t < 1.6:
        name, speed = EXPR_CLIPS[expr]
        return _then_idle(name, expr_t * speed, idle, tt)
    return _clip(idle, tt)


def clip_turn(action: str, action_t: float, base: float, direction: float = 0.0) -> float:
    """Face the way a clip moves: entrances run in from the right (toward -x), exits run off to the right."""
    if action == "spin" and 0 <= action_t < 0.6:   # two quick turns on the spot, then face front again
        return base + 720.0 * (action_t / 0.6) ** 0.8
    if action == "walk_in" and 0 <= action_t < 0.75:
        return -90.0
    if action == "walk_out" and action_t >= 0:
        return 90.0
    if action in TRAVEL and action_t >= 0:
        dur = TRAVEL[action][1]
        side = 80.0 if (direction or base or 1.0) > 0 else -80.0
        if action_t < dur:
            return side
        k = min(1.0, (action_t - dur) / 0.35)     # turn back to face the camera once there
        return side + (base - side) * k * k * (3 - 2 * k)
    return base
