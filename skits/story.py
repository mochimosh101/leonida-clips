"""Narrated "In THIS town..." Roblox story Short with Barry (Mochi 2026-12-06, after a viral TikTok story format:
a narrator tells a strange town rule over Roblox scenes, with big word-by-word captions and a "Part 2?" hook).

Original story, our own 3D scenes (no Roblox Studio footage), narrator + Barry voices (Edge TTS), eerie music.

    python -m skits.story --out out/story.mp4            # render
    python -m skits.story --out out/story.mp4 --review   # render + median-of-3 visual review
"""
import argparse
import json
from collections import Counter
import math
import os
import re
import subprocess
import contextlib
import glob
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
WORLDS = {"spawn": "town", "obby": "sky", "bedroom": "bedroom", "classroom": "classroom", "home": "home",
          "forest": "forest", "castle": "castle"}   # scene -> big Kenney-kit world (skits/web/worlds.js); others keep their own set
ESTABLISH = 0.9              # seconds of fly-in over the world at the start of a story
EXTRAS = 5                   # background townsfolk strolling behind the cast (world scenes only)
CINE = True                  # cinematic post: AO, bloom, depth blur, grade (scene.js cinePipeline)
AVATARS = "v2"               # modern Roblox-style cast (skits/web/avatars.js), Mochi 2026-12-06
STUDIO_CHARS = True   # Roblox Studio R15 cast (assets/studio) in our own sets; Mochi picked this look 2026-12-06
NARR_PITCH = 1.36     # narrator pitch factor (1.0 = Edge's own voice)
PAD = 0.08            # breath after each line. Was 0.45: Mochi's 2026-12-07 "too slow"; the viral reference talks at ~270 wpm
# with no dead air (research_notes/Roblox story pacing and emotion/mochi_reference_ironman.md)

VOICES = {
    "narr": {"edge_voice": "en-US-BrianMultilingualNeural", "edge_rate": "+22%", "edge_pitch": "+0Hz",
             "fallback_voices": ["en-US-GuyNeural", "en-US-ChristopherNeural"]},
    "barry": {"edge_voice": "en-GB-RyanNeural", "edge_rate": "+14%", "edge_pitch": "+0Hz",
              "fallback_voices": ["en-GB-ThomasNeural"]},
    # characters speak their own lines (the reference is ~40% dialogue)
    "kevin": {"edge_voice": "en-US-AndrewMultilingualNeural", "edge_rate": "+24%", "edge_pitch": "+6Hz",     # same voices as the skits
              "fallback_voices": ["en-US-GuyNeural"]},
    "mia": {"edge_voice": "en-US-AvaMultilingualNeural", "edge_rate": "+22%", "edge_pitch": "+0Hz",
            "fallback_voices": ["en-US-AvaNeural", "en-US-JennyNeural"]},
    "slayer": {"edge_voice": "en-US-ChristopherNeural", "edge_rate": "+22%", "edge_pitch": "-2Hz",
               "fallback_voices": ["en-US-EricNeural"]},
}
# Mood per beat bends the line's speed/pitch/volume (free Edge TTS can't do SSML emotion styles; research report).
MOODS = {"": (0, 0, 0), "calm": (-4, 0, 0), "tense": (4, -2, 0), "sad": (-8, -6, -10), "excited": (10, 6, 10),
         "funny": (6, 3, 0), "shocked": (8, 8, 10), "whisper": (-6, -4, -30), "angry": (6, -4, 15), "hopeful": (-2, 3, 0)}
SPEAKER_COLORS = {"barry": (120, 200, 255), "kevin": (140, 255, 140), "mia": (255, 150, 220), "slayer": (255, 120, 90)}


def _voice_for(b):
    v = dict(VOICES[b.get("voice", "narr") if b.get("voice", "narr") in VOICES else "narr"])
    dr, dp, dv = MOODS.get(b.get("mood", ""), (0, 0, 0))
    v["edge_rate"] = f"{int(v['edge_rate'].rstrip('%')) + dr:+d}%"
    v["edge_pitch"] = f"{int(v['edge_pitch'].rstrip('Hz')) + dp:+d}Hz"
    v["edge_volume"] = f"{dv:+d}%"
    return v

SHOP = (9.4, 0.80, 0.6)
STORY = dict(
    title="PART 1",
    beats=[
        dict(say="In this town, every new player has to buy one thing from Barry's shop before sunset.",
             scene="spawn", cam=(9.4, 0.86, -8.3), push=0.5,
             cast={"kevin": dict(x=-7.1, expr="happy", arms=12, turn=-12),
                   "mia": dict(x=-10.0, z=-1.6, expr="neutral", turn=20)}),
        dict(say="Kevin thought that was a dumb rule. So he skipped it.",
             scene="spawn", cam=(7.6, 0.92, -8.0), push=0.4,
             cast={"kevin": dict(x=-8.0, expr="smug", arms=4, action="shake", act_at=1.6)}),
        dict(say="He spent the whole day on the obby instead.",
             scene="obby", cam=(9.6, 0.86, 0.0),
             cast={"kevin": dict(x=1.4, expr="happy", arms=10, turn=-14, action="shake", act_at=1.4),
                   "slayer": dict(x=-1.7, expr="angry", arms=6, turn=18)}),
        dict(say="Then the sun went down.",
             scene="spawn", cam=(8.2, 0.90, -8.3), night=True, push=0.6,
             cast={"kevin": dict(x=-8.3, expr="neutral", arms=0)}),
        dict(say="And every player in town slowly turned to look at him.",
             scene="spawn", cam=(9.4, 0.86, -8.3), night=True, push=0.6,
             cast={"kevin": dict(x=-8.3, z=0.2, expr="shocked", arms=0, from_t=1.6, expr0="neutral"),
                   "mia": dict(x=-10.9, z=-2.2, expr="neutral", turn=-30, turn_to=(26, 0.9)),
                   "slayer": dict(x=-5.7, z=-2.2, expr="neutral", turn=30, turn_to=(-26, 1.3))}),
        dict(say="He sprinted to the shop. Barry was already waiting at the counter.",
             scene="shop", cam=SHOP, night=True,
             cast={"barry": dict(x=-1.6, z=-5.0, expr="neutral", arms=0, turn=16),
                   "kevin": dict(x=2.5, z=-0.9, expr="shocked", action="walk_in", act_at=0.1, turn=-22)}),
        dict(say="Kevin asked what happens if you don't buy anything.",
             scene="shop", cam=(5.4, 1.02, 2.4), night=True, push=0.5,
             cast={"kevin": dict(x=2.4, z=-0.9, expr="sad", arms=0, turn=-24)}),
        dict(say="Nobody knows, Kevin. Nobody has ever been that cheap.", voice="barry",
             scene="shop", cam=(5.6, 1.10, -1.0), night=True, push=0.6,
             cast={"barry": dict(x=-1.0, z=-5.0, expr="smug", arms=0, turn=10)}),
        dict(say="So Kevin bought a rock. For one robux.",
             scene="shop", cam=(10.2, 0.80, 0.4), night=True, push=0.9,
             cast={"barry": dict(x=-1.6, z=-5.0, expr="happy", arms=10, turn=16),
                   "kevin": dict(x=2.4, z=-0.9, expr="happy", arms=0, turn=-22, nod=12, nod_at=1.2)}),
        dict(say="Barry still won't tell anyone what the rock does.",
             scene="shop", cam=(5.6, 1.10, -1.0), night=True, push=1.4, end=True,
             cast={"barry": dict(x=-1.0, z=-5.0, expr="smug", arms=0, turn=-14, turn_to=(14, 1.2))}),
    ],
)

SHOP_CU = (5.6, 1.10, -1.0)
STORY2 = dict(
    title="PART 2",
    next="PART 3?",
    beats=[
        dict(say="Kevin still had the rock Barry sold him for one robux.",
             scene="shop", cam=SHOP, alt=(5.2, 1.0, 3.0),
             cast={"barry": dict(x=-1.6, z=-5.0, expr="smug", arms=0, turn=16),
                   "kevin": dict(x=2.5, z=-0.9, expr="happy", arms=8, turn=-22)}),
        dict(say="Everyone in town wanted to know what it does.",
             scene="spawn", cam=(10.0, 0.86, -8.3), push=0.6,
             cast={"kevin": dict(x=-8.3, z=0.2, expr="smug", arms=6),
                   "mia": dict(x=-10.7, z=-2.2, expr="shocked", arms=0, turn=26),
                   "slayer": dict(x=-6.0, z=-2.2, expr="shocked", arms=0, turn=-26)}),
        dict(say="Mia offered him a thousand robux for it. Kevin said no.",
             scene="trade", cam=(9.4, 0.86, 0.0), alt=(5.4, 0.98, 2.9),
             cast={"mia": dict(x=-1.9, expr="happy", arms=20, turn=18),
                   "kevin": dict(x=1.9, expr="smug", arms=0, turn=-18, action="shake", act_at=2.0)}),
        dict(say="Slayer tried to steal it on the obby. He fell straight into the lava.",
             scene="obby", cam=(9.6, 0.86, 0.0), alt=(7.0, 0.92, -1.6),
             cast={"slayer": dict(x=-1.8, expr="angry", arms=10, turn=18, action="fall", act_at=2.6),
                   "kevin": dict(x=1.8, expr="happy", arms=8, turn=-14)}),
        dict(say="That night, the rock started glowing.",
             scene="spawn", cam=(8.2, 0.90, -8.3), night=True, push=0.7, glow=True,
             cast={"kevin": dict(x=-8.3, expr="shocked", arms=0)}),
        dict(say="And every player in town started walking toward him.",
             scene="spawn", cam=(10.0, 0.86, -8.3), night=True, push=0.6,
             cast={"kevin": dict(x=-8.3, z=0.2, expr="shocked", arms=0),
                   "mia": dict(x=-10.9, z=-2.2, expr="neutral", turn=28, action="walk_in", act_at=0.2),
                   "slayer": dict(x=-5.7, z=-2.2, expr="neutral", turn=-28, action="walk_in", act_at=0.5)}),
        dict(say="Kevin ran back to the shop and asked Barry what was happening.",
             scene="shop", cam=SHOP, night=True, alt=(5.2, 1.0, 3.0),
             cast={"barry": dict(x=-1.6, z=-5.0, expr="neutral", arms=0, turn=16),
                   "kevin": dict(x=2.5, z=-0.9, expr="shocked", action="walk_in", act_at=0.1, turn=-22)}),
        dict(say="Ah. You activated the rock. Nobody ever activates the rock.", voice="barry",
             scene="shop", cam=SHOP_CU, night=True, push=0.6,
             cast={"barry": dict(x=-1.0, z=-5.0, expr="shocked", arms=0, turn=10, from_t=1.4, expr0="neutral")}),
        dict(say="Kevin asked what it does now.",
             scene="shop", cam=(5.4, 1.02, 2.4), night=True, push=0.5,
             cast={"kevin": dict(x=2.4, z=-0.9, expr="sad", arms=0, turn=-24)}),
        dict(say="It makes you the new shopkeeper, Kevin. I'm finally going on holiday.", voice="barry",
             scene="shop", cam=SHOP_CU, night=True, push=0.6,
             cast={"barry": dict(x=-1.0, z=-5.0, expr="happy", arms=20, turn=10)}),
        dict(say="Barry walked out the door, and nobody has seen him since.",
             scene="shop", cam=(5.4, 1.02, 2.4), night=True, push=0.6,
             cast={"kevin": dict(x=2.4, z=-0.9, expr="shocked", arms=0, turn=-30, turn_to=(-8, 1.4))}),
        dict(say="Would you have taken the rock? Tell me in the comments.",
             scene="shop", cam=(6.0, 0.98, 2.4), night=True, push=0.9, end=True,
             cast={"kevin": dict(x=2.4, z=-0.9, expr="shocked", arms=0, turn=-10)}),
    ],
)
STORIES = {1: STORY, 2: STORY2}


# ---------- voice ----------

def voice_beats(work):
    """TTS every beat; returns the beats with start/end/words filled in (local runs without TTS get estimates)."""
    from skits.main import speak, probe
    t = 0.0
    out = []
    for i, b in enumerate(STORY["beats"]):
        mp3 = os.path.join(work, f"b{i}.mp3")
        try:
            words = speak(b["say"], mp3, _voice_for(b))
            dur = probe(mp3) or (words[-1][1] if words else 2.0)
            if words:     # Edge pads every clip with ~0.5-1 s of silence; that was most of the "slow" (2026-12-07)
                a, z = max(0.0, words[0][0] - 0.03), min(dur, words[-1][1] + 0.12)
                cut = mp3[:-4] + "t.mp3"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ss", f"{a:.3f}", "-to", f"{z:.3f}",
                                "-c:a", "libmp3lame", "-q:a", "2", cut], check=True)
                mp3, dur = cut, (probe(cut) or z - a)
                words = [(w0 - a, w1 - a, w) for w0, w1, w in words]
                if b.get("voice", "narr") == "narr" and NARR_PITCH != 1.0:
                    # the format's "tiny fast voice" is a normal voice pitched up ~1.36x (watch log session 6,
                    # luvellydreamer's measurement of the big channels); keep Edge's speed, raise only the pitch
                    hi = mp3[:-4] + "p.mp3"
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af",
                                    f"asetrate=24000*{NARR_PITCH},aresample=24000,atempo={1 / NARR_PITCH:.4f}",
                                    "-c:a", "libmp3lame", "-q:a", "2", hi], check=True)
                    mp3 = hi
        except Exception as e:  # noqa: BLE001 - local preview without network TTS
            print(f"TTS unavailable ({type(e).__name__}); estimating timings")
            toks = b["say"].split()
            words = [(k * 0.34, (k + 1) * 0.34, w) for k, w in enumerate(toks)]
            dur, mp3 = len(toks) * 0.34, None
        # a beat of silence before Barry speaks lets his deadpan land (Edge TTS can't time a pause itself)
        # pauses only where they land something: before the twist, a sad line or a whisper
        lead = (0.15 if i == 0 else 0.35 if b.get("twist") else 0.3 if b.get("mood") in ("sad", "whisper")
                else 0.12 if b.get("voice", "narr") != "narr" else 0.03)
        end = t + lead + dur + PAD + (0.9 if b.get("end") else 0.0)
        toks = b["say"].split()
        if len(toks) == len(words):                       # Edge drops punctuation: take the script's words
            words = [(a0, a1, tk) for (a0, a1, _), tk in zip(words, toks)]
        out.append({**b, "t": (t, end), "lead": lead, "words": words, "mp3": mp3})
        t = end
    return out


def _turn(c, u):
    base = c.get("turn", 0.0)
    if "turn_to" not in c:
        return base
    to, at = c["turn_to"]
    k = min(1.0, max(0.0, (u - at) / 0.8))
    k = k * k * (3 - 2 * k)
    return round(base + (to - base) * k, 1)


def _beat_at(beats, t):
    for b in beats:
        if b["t"][0] <= t < b["t"][1]:
            return b
    return beats[-1]


def punches(beats):
    """Times (s) of emphasised words, at most one per beat: a word ending in ! or ?, or in CAPS."""
    out = []
    for b in beats:
        for a0, _, w in b["words"]:
            core = re.sub(r"[^A-Za-z]", "", w)
            if w.rstrip('"\'').endswith(("!", "?")) or (len(core) > 2 and core.isupper()):
                out.append(b["t"][0] + b["lead"] + a0)
                break
    return out


CUT = 1.25                   # seconds per shot inside a beat (Mochi 2026-12-14: "not much scenes, not much going on")
WIDE_ACTIONS = {"jump", "fall", "dance", "spin", "walk_in", "walk_out", "run", "sneak", "cheer"}


INSERT_FW, INSERT_FL, INSERT_DX = 5.2, 0.98, 0.8   # prop and the whole face (a half face read as a mis-zoom, 12-15)


def _shot(s, u, bi=0):
    """Camera for this moment of a beat: a dict with frame_w, floor_frac, cam_x and the angle (yaw/lift/roll).

    Every beat is cut into shots of about CUT seconds that cycle like an edited cartoon: the set-up shot, then a
    3/4 close-up on whoever is talking, a reaction close-up on whoever is listening, a low hero angle on a big
    action and a tilted push-in on the twist. Close-ups only hold the character they frame (see `focus`)."""
    fw, fl, cx = s["cam"]
    dur = s["t"][1] - s["t"][0]
    n = max(1, round(dur / CUT))
    si = min(n - 1, int(u / (dur / n)))
    cast = s["cast"]
    ids = list(cast)
    spk = s.get("voice") if s.get("voice") in cast else None
    lead = spk or ids[0]
    others = [c for c in ids if c != lead]
    act = cast[lead].get("action", "")
    side = (1 if cast[lead]["x"] < cx else -1) if len(ids) > 1 else (1 if bi % 2 else -1)
    # a crowd stays straight-on (an angle put Slayer in front of Kevin, preview 2026-12-14 at 34.1 s); a pair swings a little
    if len(ids) <= 2 and fw > 8.0:   # fill the frame: wide two-shots left the top half an empty wall (reviewer 2026-12-15)
        fw = max(8.0, fw * 0.86)
    if fw >= 6.5:                    # lift the cast so heads sit above the caption line (CAP_Y), not behind the words
        fl = min(fl, 0.79)
    wide = dict(fw=fw, fl=fl, cx=cx, yaw=(-8 if bi % 2 else 8) if len(ids) == 2 else 0, lift=0.0, roll=0.0)
    lying = [c for c in ids if cast[c].get("action") in ("fall", "knockback", "sleep")]
    if lying or s.get("fx") == "timestop":   # a time stop shows the whole frozen crowd
        # a body on the floor is about 5 studs long: close-ups cut its head off at the frame edge (12-24 review)
        xs = [cast[c]["x"] for c in ids]
        lo, hi = min(xs) - 1.2, max(xs) + 1.2
        return dict(wide, fw=max(fw, 8.6, (hi - lo) * 1.35), fl=min(fl, 0.84), cx=(lo + hi) / 2, yaw=0)
    if s.get("alt"):
        if si % 2 == 1:     # the alternate camera is a single on whoever stands nearest it: the other one's arm at
            fw, fl, cx = s["alt"]   # the frame edge read as a floating limb (stage check 12-24)
            near = min(ids, key=lambda c: abs(cast[c]["x"] - cx))
            return dict(wide, fw=fw, fl=fl, cx=cx, yaw=0, focus=near)
        return dict(wide, fw=fw, fl=fl, cx=cx, yaw=0)
    if fw < 6.5:                                   # the writer already chose a close-up: vary the angle only
        return dict(wide, fl=min(fl, 0.84), yaw=(14 if si % 2 else -10), lift=(-0.8 if s.get("twist") else 0.0))
    # close-ups keep the face above the caption line (CAP_Y, 67% down): captions crossed chins at fl 1.08 (2026-12-14)
    # ... and on a third of the frame, with the open side toward whoever they talk to (12-24 fresh test: "one character
    # standing still in the centre" in most frames)
    def _third(c):
        rest = [cast[o]["x"] for o in ids if o != c]
        d = (1 if sum(rest) / len(rest) > cast[c]["x"] else -1) if rest else (1 if bi % 2 else -1)
        return cast[c]["x"] + 0.7 * d     # 0.95 pushed a held prop and an arm off the edge (12-24 review)
    cu = lambda c, yaw: dict(fw=6.0, fl=0.84, cx=_third(c), yaw=yaw, lift=-0.3, roll=0.0, focus=c)   # noqa: E731
    menu = [wide]
    if act in WIDE_ACTIONS:                        # keep big moves in frame: a low wide angle instead of close-ups
        # same width and centre as the set-up shot so nobody lands in the side crop (preview at 8.5 s and 25.6 s)
        menu += [dict(wide, fw=fw * (1.06 if len(ids) > 1 else 0.85), yaw=(-6 * side if len(ids) == 2 else 0), lift=-0.6)]
    else:
        menu += [cu(lead, 22 * side)]
        if others:
            menu += [cu(others[0], -22 * side)]
        hold = cast[lead].get("hold", "")
        if hold and hold not in ("balloon",):        # an insert on the prop in the hand (watch log session 5: GibbsonTV's
            menu.insert(2, dict(cu(lead, 16 * side), fw=INSERT_FW, fl=INSERT_FL, lift=-0.4, cx=cast[lead]["x"] + INSERT_DX))   # 14M Short lives on inserts)
        if s.get("twist") or s.get("fx") in ("thunder", "explosion", "glitch", "alarm", "shake", "impact", "timestop"):
            menu += [dict(cu(lead, 8 * side), fw=5.2, roll=6.0 * side, lift=-0.9)]
    if s.get("twist") and si == n - 1:
        return dict(cu(lead, 8 * side), fw=5.2, roll=6.0 * side, lift=-0.9)
    if n == 1:
        return menu[1] if (spk and len(menu) > 1 and dur < 1.6) else wide
    return menu[si % len(menu)]


# moves that keep a held prop in hand; any other move pockets it while it plays (stage check 12-24: punch, fight,
# pickup, eat and the hands-to-face moves put the cup or phone into the face)
HOLD_OK = {"nod", "show", "carry", "walk_in", "walk_out", "run", "sneak", "strut", "point", "shake", "look_phone",
           "check_time", "throw", "jump", "bow", "cheer", "wave", "spin", "zombie", "dance", "sleep", "fall", "knockback"}
SWORD_MOVES = {"sword", "chop", "block", "fight", "punch"}
# moves that leave the arms free, so a held prop gets a real carry pose in the renderer (scene.js carryPose)
CARRY_FREE = {"", "nod", "carry", "walk_in", "walk_out", "run", "sneak", "strut", "shake", "look_phone", "check_time", "bow"}

REACH = {"punch", "fight", "push", "hit", "knockback", "sword", "chop", "point", "show", "throw", "magic", "wave", "cheer", "block"}
LOW_ACTIONS = {"fall", "sleep", "fix", "hide", "plant", "get_up", "slide", "knockback"}


FACE_BAND = (190, 870)   # a face outside this band sits under YouTube's buttons or at the frame edge (12-29: 57% of
                         # story reviews and 51% of skit reviews named a face under the buttons)


def _fit_faces(s, shot, fw, cx):
    """Widen or slide the camera so every face that shows in the frame sits inside FACE_BAND."""
    ids = [shot["focus"]] if shot.get("focus") in s["cast"] else list(s["cast"])
    for _ in range(3):
        pxu = 1080 / fw
        xs = []
        for c in ids:
            x = s["cast"][c]["x"]
            if abs((x - cx) * pxu) < 540 + 160:                       # on screen, even in part
                lies = s["cast"][c].get("action") in ("fall", "knockback", "sleep")
                xs += [x - 2.4, x + 2.4] if lies else [x]           # a body on the floor is about 5 studs long
        if not xs:
            break
        lo, hi = 540 + (min(xs) - cx) * pxu, 540 + (max(xs) - cx) * pxu
        if lo >= FACE_BAND[0] and hi <= FACE_BAND[1]:
            break
        need = (max(xs) - min(xs)) * 1080 / (FACE_BAND[1] - FACE_BAND[0])
        fw = max(fw, min(need, 30.0))
        cx = (min(xs) + max(xs)) / 2 - ((FACE_BAND[0] + FACE_BAND[1]) / 2 - 540) / (1080 / fw)
    return fw, cx


def _spread(chars, gap=3.0):
    """Keep bodies apart: two characters standing closer than about a body width at the same depth overlap into one
    tangled shape (calibration 12-23: "tangled bodies" was the fatal defect in a passed story). Walkers and fallers
    keep their own path."""
    still = [c for c in chars if c.get("clip") not in ("Sprint_Loop", "Jog_Fwd_Loop", "Death01", "Roll")]
    still.sort(key=lambda c: c["x_st"])
    for a, b in zip(still, still[1:]):
        if abs(a.get("z", 0) - b.get("z", 0)) > 2.5:   # 12-24 sample: a 1.6 step in depth still overlapped
            continue
        g = gap + (1.0 if a.get("_reach") or b.get("_reach") else 0.0)   # an arm thrown out reached into the neighbour
        need = g * (a.get("size", 1) + b.get("size", 1)) / 2 - (b["x_st"] - a["x_st"])
        if need > 0:
            a["x_st"] = round(a["x_st"] - need / 2, 3)
            b["x_st"] = round(b["x_st"] + need / 2, 3)


def states(beats, total):
    from skits import anim
    from skits.draw import SAFE_CX
    out, sm = [], {}
    hits = punches(beats)
    for i in range(int(total * FPS)):
        t = i / FPS
        s = _beat_at(beats, t)
        u = t - s["t"][0]
        bi = beats.index(s)
        shot = _shot(s, u, bi)
        fw, fl, cx = shot["fw"], shot["fl"], shot["cx"]
        if shot.get("focus"):     # dry run 12-15: a grown Slayer's head left the top of a close-up; frame the size
            fw *= max(1.0, s["cast"].get(shot["focus"], {}).get("size", 1.0))
        fw = fw - s.get("push", 0.35) * (fw / 9.0) * u / (s["t"][1] - s["t"][0])
        fw = max(fw, 5.0)   # a push into a 4.2-wide twist close-up cut Kevin's head off the final frame (12-24)
        # someone on the floor (a fall, asleep, kneeling, hiding): drop the framing so the body sits mid-frame and
        # reads, instead of a pile of limbs along the bottom edge under an empty wall (12-24 dry run, "ACHOO!")
        if any(c.get("action") in LOW_ACTIONS and u - c.get("act_at", 0.0) >= 0.3 for c in s["cast"].values()):
            fl = min(fl, 0.72)
            xs = [c["x"] for c in s["cast"].values()]
            fw = min(fw, max(7.5, (max(xs) - min(xs) + 2.4) * 1.35))   # 7.5 alone cut a crowd's side faces (plan check 12-24)
        # whip into a new place: the camera lands with a fast slide from the side for the first 0.2 s
        whip = 0.0       # (a whip slide into each new place left a cast member at the frame edge: dropped)
        # zoom punch + a little shake on the emphasised word
        k = max([math.exp(-(t - h) / 0.12) for h in hits if 0 <= t - h < 0.45] or [0.0])
        fw *= 1 - 0.07 * k
        shake = 0.06 * k * math.sin(t * 90)
        fw, cx = _fit_faces(s, shot, fw, cx)
        pxu = 1080 / fw
        talking = s.get("voice", "narr") != "narr" and any(a + s["lead"] <= u < b + s["lead"] for a, b, _ in s["words"])
        chars = []
        for cid, c in s["cast"].items():
            if shot.get("focus") and cid != shot["focus"]:   # 3.4, then 4.6, then 5.8 let an arm or face intrude at the edge (12-15, 12-24, 12-29)
                continue          # a close-up holds only its character: no stray arm at the frame edge
            action = c.get("action", "")
            at = u - c.get("act_at", 0.0)
            if action in ("walk_out", "fall"):   # leave at the end of the beat, not at its start: an exit early in
                at = u - max(c.get("act_at", 0.0), s["t"][1] - s["t"][0] - 1.1)   # a long beat left an empty frame
            if action == "walk_in":   # dry run 12-15 (median 5): Kevin said "OKAY." from off the right edge while running in
                if s.get("voice") == cid:
                    action = ""           # whoever talks is already in place
                else:
                    at += 0.3             # start the entrance part way in, never a whole empty frame
            if action and at < 0:
                action = ""
            tt = t
            if s.get("fx") == "timestop" and cid != _stopper(s) and u > 0.45:   # Mochi's 12-27 reel: the crowd
                tt, at = s["t"][0] + 0.45, at - (u - 0.45)                       # freezes mid-move, only the hero moves
            expr = c["expr"] if u >= c.get("from_t", 0.0) else c.get("expr0", c["expr"])
            if action in ("fall", "knockback", "hit", "ouch") and at >= 0.5:
                expr = "dazed"      # after the hit: a baffled face, not a hurt one (12-24 viewer research)
            p = anim.pose(tt, hash(cid) % 7, False, 0.0, 0, action, at, expr)
            # jointed acting (Mochi 2026-12-09: "needs better rigging and animation"): gestures on each spoken word,
            # listeners turn to the speaker, emotion poses, props held at the chest, real walks and jumps
            me_talk, widx, wage = False, None, 99.0
            if talking and cid == s.get("voice"):
                for wi, (a0, b0, _) in enumerate(s["words"]):
                    if u >= a0 + s["lead"]:
                        widx, wage, me_talk = wi, u - a0 - s["lead"], u < b0 + s["lead"] + 0.15
            spk = s.get("voice") if talking else None
            side = 0.0
            if spk and spk != cid and spk in s["cast"]:
                side = 1.0 if s["cast"][spk]["x"] > c["x"] else -1.0
            et = u - c.get("from_t", 0.0) if "expr0" in c else u
            # hands-to-face moves put the prop through the face or tangled both arms around it (sample 6, 12-24):
            # the prop is pocketed for those moves
            hold = c.get("hold", "")
            if at >= 0 and action and action not in HOLD_OK and not (hold == "sword" and action in SWORD_MOVES):
                hold = ""        # a reach, punch or hands-to-face move put the prop through the face (stage check 12-24)
            jp = anim.joints(tt, hash(cid) % 7, word_idx=widx, word_age=wage, talking=me_talk, expr=expr,
                             action=action, action_t=at, hold=hold, listen_side=side, expr_t=et)
            key = (cid, s["t"][0])
            prev = sm.get(key)
            if prev and action not in anim.BIG_ACTIONS:
                for k in anim.JOINT_KEYS:
                    jp[k] = prev[k] + (jp[k] - prev[k]) * 0.32
            sm[key] = jp
            p["head_tilt"] = jp["head_tilt"]
            tx, tdir = 0.0, 0.0
            if action in anim.TRAVEL:     # travelling moves really go somewhere: the way the character faces, else
                b0 = _turn(c, u)           # toward the middle of the frame
                tdir = (1.0 if b0 > 0 else -1.0) if abs(b0) > 5 else (1.0 if c["x"] <= cx else -1.0)
                tx = anim.travel_dx(action, at) * tdir
                lim = fw * 0.36                    # but stop inside the frame
                tx = max(cx - lim - c["x"], min(cx + lim - c["x"], tx)) if abs(c["x"] - cx) < lim else 0.0
                ahead = [o["x"] for k_, o in s["cast"].items() if k_ != cid and (o["x"] - c["x"]) * tdir > 0]
                if ahead:          # and stop short of whoever stands in the way: a run ended inside Mia (12-27 dry run, 42.7 s)
                    room = max(0.0, min(abs(x - c["x"]) for x in ahead) - 3.4)
                    tx = max(-room, min(room, tx))
            cl = anim.clip_for(tt, sum(map(ord, cid)) % 7, action=action, action_t=at, talking=s.get("voice") == cid,
                               expr=expr, expr_t=et, hold=hold) if AVATARS == "v2" else None
            if cl:
                if action in ("fall", "spin", "dance", "jump"):
                    p["dy"], p["rot"], p["squash"] = (p["dy"] if action == "jump" else 0.0), 0.0, 1.0
                cl["turn"] = anim.clip_turn(action, at, _turn(c, u), tdir if action in anim.TRAVEL else 0.0)
            size = c.get("size", 1.0)
            lie = 0.0
            if action == "sleep":   # tips over onto its side over 0.4 s and stays down
                lie = 88.0 * min(1.0, max(0.0, at) / 0.4)
            elif action in ("fall", "knockback"):  # topples and stays down
                lie = 88.0 * min(1.0, max(0.0, at) / 0.3) ** 2
            na = c.get("nod_at", 99)
            nod = (c.get("nod", 0) * math.sin((u - na) * 5.0) if 0 <= u - na < 0.63 else 0) + jp["nod"]
            mouth = (1 if int(t * 9) % 2 else 2) if (talking and cid == s.get("voice")) else 0
            chars.append(dict(id=cid, x_st=round(c["x"] + tx + p["dx"] / 90.0, 3), z=c.get("z", 0.0), size=size,
                              dy_px=round(p["dy"] * pxu / 90.0 * size, 1), rot=round(p["rot"], 1),
                              squash=round(p["squash"], 3), head_dy=round(p["head_dy"], 1), expr=expr, mouth=mouth,
                              blink=bool(anim.blink(t, hash(cid) % 7)) or (action == "sleep" and at >= 0.4), look=side, turn=_turn(c, u), hold=hold,
                              **{k: round(jp[k], 2) for k in anim.JOINT_KEYS if k != "nod"}, nod=round(nod, 2)))
            chars[-1].update(cl or {})
            if at >= 0 and action in REACH:
                chars[-1]["_reach"] = 1
            if me_talk and not action and widx is not None:
                # word gestures on top of the talking idle: in for each word, eased off between lines
                chars[-1]["layer"] = round(0.85 * min(1.0, wage / 0.12 + 0.3), 2)
            if hold and (action if at >= 0 else "") in CARRY_FREE:
                chars[-1]["carry"] = 1
                if action == "look_phone":
                    chars[-1]["look_phone"] = 1
            if s["scene"] == "shop" and c.get("z", 0.0) <= -4.5:
                # behind the counter Barry stands on a step: his hands hung inside the counter top in every pose
                # (stage check 12-24); 0.85 up puts his resting hands on top of it
                chars[-1]["lift"] = 0.85
            if lie:
                chars[-1]["lie"] = round(lie, 1)
        _spread(chars)
        for c_ in chars:
            c_.pop("_reach", None)
        extra = {}
        world = WORLDS.get(s["scene"])
        if world:
            extra["world"] = world
            if s is beats[0] and u < ESTABLISH:      # opening fly-in: high wide shot easing down to the stage
                k = u / ESTABLISH
                k = k * k * (3 - 2 * k)
                lerp = lambda a, b: [round(x + (y - x) * k, 3) for x, y in zip(a, b)]
                extra["cam_pos"] = lerp([cx + 60, 70, 125], [cx + 6, 9, 34])
                extra["cam_look"] = lerp([0, 6, -30], [cx, 3.2, 0])
        out.append(dict(scene=s["scene"], **extra, night=bool(s.get("night")), sky=s.get("sky", ""), avatars=AVATARS, cine=CINE, t=round(t, 3), extras=(EXTRAS if world == "town" else 0), studio_chars=STUDIO_CHARS, hide_sign=True, hide_props=True, frame_w=round(fw, 3), floor_frac=fl,
                        cam_x_st=round(cx + whip + (540 - SAFE_CX) / pxu + 0.03 * math.sin(t * 0.6), 3),
                        cam_yaw=round(shot.get("yaw", 0.0) + 2.5 * math.sin(t * 0.5), 2),
                        cam_lift=shot.get("lift", 0.0), cam_roll=shot.get("roll", 0.0),
                        sway_y=round(0.03 * math.sin(t * 0.8) + shake, 3), sway_x=round(shake * 0.7, 3), chars=chars))
    return out


# ---------- music: low, slightly eerie music box made by code ----------

def _note(f, dur, sr, decay=2.6):
    t = np.linspace(0, dur, int(sr * dur), False)
    env = np.exp(-t * decay) * np.minimum(1.0, t / 0.004)
    return sum(np.sin(2 * np.pi * f * h * t) * w for h, w in ((1, 1.0), (2, 0.3), (3.01, 0.12))) * env


def music(total, sr=44100):
    n = int(sr * (total + 2))
    mix = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)                                  # noqa: E731
    box = [81, 76, 72, 76, 79, 76, 72, 71, 81, 77, 74, 77, 80, 76, 71, 68]       # A minor music box, a wrong note
    step = 0.42
    k, t = 0, 0.0
    while t < total:
        s = int(t * sr)
        a = _note(hz(box[k % len(box)]), 1.6, sr) * 0.18
        mix[s:s + a.size] += a[: n - s]
        if k % 8 == 0:
            d = _note(hz(45 if (k // 8) % 2 == 0 else 41), 4.0, sr, decay=0.8) * 0.35  # A / F drone
            mix[s:s + d.size] += d[: n - s]
        t += step
        k += 1
    for d, g in ((0.19, 0.35), (0.41, 0.22)):
        q = int(d * sr)
        mix[q:] += mix[:-q] * g
    mix = mix[: int(sr * total)]
    return mix / (np.abs(mix).max() + 1e-9) * 0.16


def _stopper(s):
    """Who stops time in a timestop beat: the speaker if on screen, else whoever holds the clock, else the first."""
    cast = s.get("cast", {})
    if s.get("voice") in cast:
        return s["voice"]
    return next((k for k, c in cast.items() if c.get("hold") == "clock"), next(iter(cast), ""))


def fx_sound(fx, sr, rng):
    """Short synthesized sound for a story fx (no downloaded samples)."""
    def env(n, a=0.01, d=4.0):
        tt = np.arange(n) / sr
        return np.minimum(1, tt / a) * np.exp(-tt * d), tt
    def lp(x, k):
        return np.convolve(x, np.ones(k) / k, mode="same")
    if fx in ("thunder", "explosion", "impact"):
        n = int(2.2 * sr); e, tt = env(n, 0.005, 1.6)
        x = lp(rng.standard_normal(n), 60) * e * 6 + np.sin(2 * np.pi * (40 - 10 * tt) * tt) * e * 0.6
        if fx == "impact":                                   # a rising whoosh into the boom
            w = int(0.25 * sr); ww = lp(rng.standard_normal(w), 8) * np.linspace(0, 0.5, w)
            x = np.concatenate([ww, x[: n - w]])
        return x * (0.5 if fx == "thunder" else 0.7)
    if fx == "timestop":                                     # a deep bell, then a clock ticking slower and slower
        n = int(3.0 * sr); tt = np.arange(n) / sr
        bell = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((98, 0.5), (196, 0.3), (293, 0.2), (523, 0.12))) * np.exp(-tt * 1.4)
        tick = np.zeros(n)
        for k, at in enumerate((0.5, 1.0, 1.6, 2.4)):
            i = int(at * sr); m = int(0.04 * sr)
            tick[i:i + m] += lp(rng.standard_normal(m), 2)[: len(tick[i:i + m])] * np.exp(-np.arange(m)[: len(tick[i:i + m])] / (0.006 * sr)) * 0.5
        return (bell * 0.5 + tick) * np.minimum(1, tt / 0.01)
    if fx == "rain":
        n = int(3.0 * sr); x = lp(rng.standard_normal(n), 3) * 0.05
        return x * np.minimum(1, np.arange(n) / (0.4 * sr)) * np.minimum(1, (n - np.arange(n)) / (0.6 * sr))
    if fx in ("door_slam", "shake"):
        n = int(0.6 * sr); e, tt = env(n, 0.002, 9)
        return (lp(rng.standard_normal(n), 25) * 4 + np.sin(2 * np.pi * 70 * tt)) * e * 0.45
    if fx == "phone_ring":
        tt = np.arange(int(1.6 * sr)) / sr
        on = ((tt % 0.4) < 0.3).astype(float) * ((tt % 0.05) < 0.025)
        return (np.sin(2 * np.pi * 1400 * tt) + np.sin(2 * np.pi * 1800 * tt)) * on * 0.08
    if fx == "alarm":
        tt = np.arange(int(2.0 * sr)) / sr
        return np.sin(2 * np.pi * (700 + 300 * (tt % 0.5 < 0.25)) * tt) * 0.07
    if fx in ("flicker", "blackout", "glitch"):
        n = int(1.2 * sr); tt = np.arange(n) / sr
        buzz = np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.04 * (rng.random(n // 2000 + 1).repeat(2000)[:n] > 0.4)
        clicks = np.zeros(n); clicks[(rng.random(8) * n).astype(int)] = 0.6
        x = buzz + lp(clicks, 8)
        if fx == "blackout":
            x[int(0.3 * sr):] *= np.exp(-np.arange(n - int(0.3 * sr)) / sr * 8)
        return x
    if fx == "sparkle":
        tt = np.arange(int(1.2 * sr)) / sr
        return sum(np.sin(2 * np.pi * f * tt) * np.exp(-(tt - i * 0.12).clip(0) * 6) * (tt >= i * 0.12)
                   for i, f in enumerate((1568, 2093, 2637, 3136, 2637))) * 0.04
    if fx == "smoke":
        n = int(1.5 * sr); return lp(rng.standard_normal(n), 30) * np.sin(np.pi * np.arange(n) / n) * 0.5
    if fx == "spotlight":
        n = int(0.5 * sr); e, tt = env(n, 0.002, 12); return np.sin(2 * np.pi * 90 * tt) * e * 0.5
    return np.zeros(1)


def soundtrack(beats, total, work):
    import wave
    sr = 44100
    mix = music(total, sr)
    rng = np.random.default_rng(7)
    for h in punches(beats):                        # soft whoosh under each zoom punch
        n = int(0.32 * sr)
        tt = np.linspace(0, 1, n)
        noise = rng.standard_normal(n)
        sweep = np.convolve(noise, np.ones(12) / 12, mode="same") * np.sin(np.pi * tt) ** 2
        s0 = max(0, int((h - 0.18) * sr))
        e0 = min(mix.size, s0 + n)
        mix[s0:e0] += sweep[: e0 - s0] * 0.10
    for b in beats:                                 # twist: music ducks in the pause, then one low boom on the line
        if not b.get("twist"):
            continue
        t0 = b["t"][0]
        d0, d1 = int(t0 * sr), min(mix.size, int((t0 + b["lead"] + 0.9) * sr))
        mix[d0:d1] *= 0.25
        n = int(0.9 * sr)
        tt = np.arange(n) / sr
        boom = np.sin(2 * np.pi * (52 - 18 * tt) * tt) * np.exp(-tt * 4.5) * 0.55
        s0 = int((t0 + b["lead"]) * sr)
        e0 = min(mix.size, s0 + n)
        mix[s0:e0] += boom[: e0 - s0]
    for b in beats:                                 # fx sounds: what the story says happens, you hear (Mochi 2026-12-07)
        fx = b.get("fx", "")
        if not fx:
            continue
        s0 = int((b["t"][0] + 0.05) * sr)
        snd = fx_sound(fx, sr, rng)
        pk = float(np.abs(snd).max()) or 1.0
        snd = snd / pk * min(pk, 0.35)              # under the voice, never over it
        e0 = min(mix.size, s0 + snd.size)
        if e0 > s0:
            mix[s0:e0] += snd[: e0 - s0]
    for b in beats:
        if not b["mp3"]:
            continue
        wav = os.path.join(work, os.path.basename(b["mp3"]) + ".wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", b["mp3"], "-ac", "1", "-ar", str(sr), wav], check=True)
        with wave.open(wav) as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
        s = int((b["t"][0] + b["lead"]) * sr)
        e = min(mix.size, s + v.size)
        mix[s:e] += v[: e - s] * 0.95
    fade = int(sr * 0.8)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.clip(mix, -1, 1)
    out = os.path.join(work, "a.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out


# ---------- overlays ----------

def _grade(arr, night):
    a = arr.astype(np.float32)
    if night:
        g = a.mean(axis=2, keepdims=True)
        a = (a * 0.8 + g * 0.2)
        a = (a - 110) * 1.12 + 110
        a = a * np.array([0.8, 0.84, 0.98]) + np.array([2, 4, 14])   # 12-24: the 3D scene now lights night itself (moon key, navy sky); the old 0.56 grade on top went murky. 0.4 made a whole night story muddy (fresh test)   # 12-24 sample 5: the old grade still read as day
    else:
        a = (a - 128) * 1.05 + 130
    return np.clip(a, 0, 255).astype(np.uint8)


_VIG = {}


def _vignette(night):
    if night not in _VIG:
        from PIL import Image, ImageDraw, ImageFilter
        m = Image.new("L", (1080, 1920), 0)
        ImageDraw.Draw(m).ellipse((-240, -160, 1320, 2080), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(170))
        lay = Image.new("RGBA", (1080, 1920), (4, 6, 16, 0))
        lay.putalpha(m.point(lambda v: int((255 - v) * (0.85 if night else 0.45))))
        _VIG[night] = lay
    return _VIG[night]


def _chunks(words, n=2):
    """Group word timings into short caption chunks (break early after punctuation)."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or re.search(r"[.,!?]$", w[2]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


# Studio look (Mochi 2026-12-23, SOE Stories reference): 2-3 word chunks in plain white, small, a quarter down the
# frame over the sky, never over faces. "bold" keeps the one-big-word-mid-frame look of the three.js stories.
CAP_STYLE = os.environ.get("STORY_CAP_STYLE", "bold")
SOE_CAP_Y, SOE_CAP_PX = 470, 78
ANCHORS: list = []   # per frame: {char id: {x, top, feet}} in output pixels, from the 3D render
_CAPY: dict = {}


def _cap_y(t, s, beats):
    """Where this shot's caption goes: the usual line (CAP_Y) unless a body is behind it there, then just under the
    highest head, else just under the lowest feet (12-24 dry runs: "captions frequently cover character bodies").
    One choice per shot, so the words don't jump around inside a shot."""
    bi = beats.index(s)
    sh = _shot(s, t - s["t"][0], bi)
    key = (bi, round(sh["cx"], 2), round(sh["fw"], 2), sh.get("focus"), sh.get("yaw"), sh.get("lift"))
    if key in _CAPY:
        return _CAPY[key]
    i = int(round(t * FPS))
    y = CAP_Y
    span = [j for j in range(i, i + int(CUT * FPS) + 1, 6) if 0 <= j < len(ANCHORS) and ANCHORS[j]]
    if span:
        from skits.draw import SAFE_CX
        boxes = []
        for k_, a in ((k, v) for j in span for k, v in ANCHORS[j].items()):   # every body over the shot
            if k_.startswith("_"):
                continue   # head top to feet; works for someone lying down too (fx = feet x)
            fx = a.get("fx", a["x"])
            L = math.hypot(a["feet"] - a["top"], fx - a["x"])
            if L > 40:
                pad = 0.3 * L
                lying = abs(fx - a["x"]) > pad      # a standing body leans a few px; only a real tilt gets the extra room
                boxes.append((min(a["x"], fx) - pad, min(a["top"], a["feet"]) - (pad if lying else 0),
                              max(a["x"], fx) + pad, max(a["top"], a["feet"]) + (pad * 0.3 if lying else 0)))
        def hits(yy):
            return [b for b in boxes if b[0] < SAFE_CX + 240 and b[2] > SAFE_CX - 240 and b[1] < yy + 60 and b[3] > yy - 60]
        if hits(CAP_Y):
            below = max(b[3] for b in boxes) + 85
            above = min(b[1] for b in boxes) - 85
            # stay inside the safe area (draw.SAFE_Y0..SAFE_Y1): YouTube's buttons and title cover the rest, and the
            # speaker label sits 104 px over the words
            if above >= 380 and not hits(above):
                y = above
            elif below <= 1370 and not hits(below):
                y = below
            else:   # nothing is clear over the whole shot (a jump, a walk): the line that covers the fewest bodies
                y = min([yy for yy in (above, below, 420, 1370, CAP_Y) if 380 <= yy <= 1370] or [CAP_Y],
                        key=lambda yy: (len(hits(yy)), abs(yy - CAP_Y)))
    _CAPY[key] = y
    return y


CAP_Y = 1290   # Mochi's reference (@onyxhim): one bold word at a time over the middle of the picture, not up top



# ---------- on-screen effects (watch log 2026-12-15: the hits SHOW the rule: +$1 coins, glitter, lightning) ----------
def _fx_layer(fx, u, seed, W=1080, H=1920, anchors=None, hero="", cap_y=None):
    """RGBA layer for a beat's fx at u seconds into the beat (None when nothing to draw). Drawn by code, no assets."""
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(seed)
    cx, cy = 540, 860
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    if fx in ("thunder", "explosion", "lightning"):
        k = max(0.0, 1 - u / 0.12) if u < 0.12 else (0.5 if 0.3 <= u < 0.36 else 0)   # a white pop, not a washed-out frame (12-15)
        col = (255, 255, 255) if fx != "explosion" else (255, 170, 60)
        if k > 0:
            d.rectangle((0, 0, W, H), fill=col + (int(150 * k),))
        if fx in ("thunder", "lightning") and u < 0.5:          # a jagged bolt
            x, y, pts = (rng.uniform(80, 260) if rng.uniform(0, 1) < 0.5 else rng.uniform(820, 1000)), 0, []   # beside the cast, never
            while y < 760:                                                                          # through a face
                pts.append((x, y)); x += rng.uniform(-70, 70); y += rng.uniform(50, 110)
            d.line(pts, fill=(255, 255, 210, 255), width=14); d.line(pts, fill=(255, 255, 255, 255), width=5)
        if fx == "explosion":
            for i in range(26):
                a = rng.uniform(0, 6.283); v = rng.uniform(250, 900); r = rng.uniform(10, 34) * max(0.2, 1 - u)
                x, y = cx + math.cos(a) * v * u, cy + math.sin(a) * v * u + 300 * u * u
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, int(rng.uniform(90, 200)), 40, int(255 * max(0, 1 - u / 1.4))))
    elif fx == "impact":   # Mochi's 12-27 reference: one flick, a streak of light, a shockwave and a flash
        k = max(0.0, 1 - u / 0.1)
        if k > 0:
            d.rectangle((0, 0, W, H), fill=(255, 250, 235, int(170 * k)))
        if u < 0.55:                                         # streak across the sky above the heads
            a = min(1.0, u / 0.12)
            y0, y1 = rng.uniform(180, 320), rng.uniform(420, 560)
            x1 = -60 + (W + 120) * a
            fade = max(0.0, 1 - max(0.0, u - 0.15) / 0.4)
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(gl).line([(-60, y0), (x1, y0 + (y1 - y0) * a)], fill=(255, 210, 140, int(255 * fade)), width=70)
            L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
            for w, al in ((28, 200), (10, 255)):
                d.line([(-60, y0), (x1, y0 + (y1 - y0) * a)], fill=(255, 250, 230, int(al * fade)), width=w)
        if 0.08 <= u < 1.3:                                  # ground shockwave ring and dust
            v = (u - 0.08) / 1.22
            rx, ry = 120 + 900 * v, 30 + 210 * v
            al = int(255 * (1 - v) ** 0.7)
            d.ellipse((cx - rx, 1560 - ry, cx + rx, 1560 + ry), outline=(255, 236, 200, al), width=int(30 * (1 - v)) + 4)
            for i in range(18):
                ang = rng.uniform(3.3, 6.1); sp = rng.uniform(300, 700); r = rng.uniform(16, 40) * (1 - v * 0.6)
                x, y = cx + math.cos(ang) * sp * v * 1.6, 1560 + math.sin(ang) * sp * v * 0.5
                d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 190, 160, int(170 * (1 - v))))
    elif fx == "timestop":   # Mochi's 12-27 Instagram reel: night-blue hit, a huge glowing clock, frozen crowd, arcs, gold sparks
        from skits import draw as _d
        k = min(1.0, u / 0.25)
        if u < 0.12:
            d.rectangle((0, 0, W, H), fill=(200, 225, 255, int(190 * (1 - u / 0.12))))
        d.rectangle((0, 0, W, H), fill=(12, 26, 80, int(130 * k)))           # day turns night blue
        an = {c: v for c, v in (anchors or {}).items() if not c.startswith("_")}
        bot = min([v["top"] - 50 for v in an.values()] or [700])
        gaps = [(40, bot)]                                                    # above every head, never over a face,
        if cap_y and cap_y < bot + 200:                                       # and clear of the speaker's name and caption
            gaps = [(40, cap_y - 140), (cap_y + 70, bot)]
        lo, hi = max(gaps, key=lambda g: g[1] - g[0])
        R0 = max(130.0, min(330.0, (hi - lo) / 2))
        gx, gy, R = 540, max(lo + R0, hi - R0), R0 * (0.6 + 0.4 * k)
        hx = (an.get(hero) or {}).get("x")
        frozen = sorted([v for c, v in an.items() if c != hero], key=lambda v: v["x"]) or [dict(x=300, top=1000, feet=1500)]
        gl = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))                # glow at quarter size
        g = ImageDraw.Draw(gl)
        g.ellipse(((gx - R - 40) / 4, (gy - R - 40) / 4, (gx + R + 40) / 4, (gy + R + 40) / 4), outline=(90, 160, 255, int(200 * k)), width=14)
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)).resize((W, H)))
        for rr, col, w in ((R, (70, 130, 255), 26), (R - 34, (230, 200, 120), 6), (R * 0.42, (230, 200, 120), 5)):
            d.ellipse((gx - rr, gy - rr, gx + rr, gy + rr), outline=col + (int(235 * k),), width=w)
        spin = u * 0.5                                                       # the ring of numerals turns
        f = _d.font(int(R * 0.13) + 8)
        for i, num in enumerate(["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]):
            a = spin + i * math.pi / 6 - math.pi / 2
            x, y = gx + math.cos(a) * (R - R * 0.2), gy + math.sin(a) * (R - R * 0.2)
            d.text((x, y), num, fill=(235, 245, 255, int(255 * k)), anchor="mm", font=f, stroke_width=4, stroke_fill=(40, 90, 220, int(200 * k)))
        for j in range(3):                                                    # gears turning inside
            r0 = R * (0.22 + 0.08 * j); ox, oy = gx + (j - 1) * R * 0.28, gy + (j % 2) * R * 0.18 - R * 0.05
            for tth in range(12):
                a = (-1) ** j * u * (1.2 - 0.3 * j) + tth * math.pi / 6
                d.line([(ox + math.cos(a) * r0 * 0.8, oy + math.sin(a) * r0 * 0.8), (ox + math.cos(a) * r0 * 1.12, oy + math.sin(a) * r0 * 1.12)],
                       fill=(225, 190, 110, int(220 * k)), width=10)
            d.ellipse((ox - r0 * 0.8, oy - r0 * 0.8, ox + r0 * 0.8, oy + r0 * 0.8), outline=(225, 190, 110, int(220 * k)), width=6)
        for ln, a in ((R * 0.55, -math.pi / 2 + 0.2), (R * 0.75, -math.pi / 2 + 2.1)):   # stopped hands
            d.line([(gx, gy), (gx + math.cos(a) * ln, gy + math.sin(a) * ln)], fill=(245, 225, 160, int(255 * k)), width=12)
        if u > 0.7:                                                           # blue arcs crackle between the frozen people
            for i, v in enumerate(frozen):
                w = frozen[i + 1] if i + 1 < len(frozen) else v
                if hx is not None and min(v["x"], w["x"]) < hx < max(v["x"], w["x"]):
                    w = v                                                     # never across the hero's face
                if (int(u * 12) + i) % 3 == 0:
                    continue
                y = v["top"] + (v["feet"] - v["top"]) * 0.45
                x2, y2 = (w["x"], w["top"] + (w["feet"] - w["top"]) * 0.45) if w is not v else (v["x"] + (-150 if hx is not None and hx > v["x"] else 150), y - 160)
                pts = [(v["x"], y)]
                for st in range(1, 7):
                    pts.append((v["x"] + (x2 - v["x"]) * st / 6 + rng.uniform(-30, 30), y + (y2 - y) * st / 6 + rng.uniform(-50, 50) * math.sin(u * 37 + st)))
                d.line(pts, fill=(120, 190, 255, 220), width=12); d.line(pts, fill=(240, 250, 255, 255), width=4)
        if u > 1.6:                                                           # then they burst into gold sparks
            vv = u - 1.6
            for i in range(48):
                b = frozen[i % len(frozen)]
                a = rng.uniform(0, 6.283); sp = rng.uniform(200, 650); r = rng.uniform(6, 16) * max(0.2, 1 - vv / 1.4)
                x0, y0 = b["x"] + rng.uniform(-60, 60), b["top"] + (b["feet"] - b["top"]) * rng.uniform(0.1, 0.8)
                x, y = x0 + math.cos(a) * sp * vv, y0 + math.sin(a) * sp * vv - 200 * vv
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, int(rng.uniform(180, 230)), 80, int(255 * max(0, 1 - vv / 1.4))))
    elif fx in ("sparkle", "confetti", "glitter", "stars"):
        n = 60 if fx in ("confetti", "glitter") else 12      # sparkles: a few twinkles around the cast, not a sky
        for i in range(n):                                    # full of them ("generic filler", montage run 12-15)
            x0, y0 = ((rng.uniform(60, 330) if i % 2 else rng.uniform(750, 1020)), rng.uniform(150, 500)) if n == 60 else (rng.uniform(260, 820), rng.uniform(640, 1150))
            ph = rng.uniform(0, 1.5)
            if fx in ("confetti", "glitter"):
                y = y0 + 200 * ((u + ph) % 2.0);       # confetti stays at the sides, above the caption band (12-15)
                x = x0 + 30 * math.sin((u + ph) * 5)
                c = [(255, 90, 200), (255, 220, 60), (90, 200, 255), (140, 255, 140)][i % 4]
                w = 14; d.rectangle((x, y, x + w, y + w * 0.6), fill=c + (230,))
            else:
                tw = abs(math.sin((u + ph) * 6)); r = 6 + 18 * tw
                d.polygon([(x0, y0 - r), (x0 + r * 0.3, y0), (x0, y0 + r), (x0 - r * 0.3, y0)], fill=(255, 248, 200, int(255 * tw)))
                d.polygon([(x0 - r, y0), (x0, y0 - r * 0.3), (x0 + r, y0), (x0, y0 + r * 0.3)], fill=(255, 248, 200, int(255 * tw)))
    elif fx == "coins":                                        # "+$1" pop-ups rising with gold coins
        f = None
        try:
            from skits import draw as _d
            f = _d.font(64)
        except Exception:
            pass
        faces = [(v["x"], v["top"], max(40.0, abs(v["feet"] - v["top"]) * 0.3)) for c_, v in (anchors or {}).items()
                 if not c_.startswith("_") and "top" in v]
        def clear(x, y):     # 12-29: coin pop-ups covered a face in most story reviews; they rise between faces
            return all(abs(x + 45 - fx) > h * 0.55 + 150 or not (ft - 60 < y < ft + h + 60) for fx, ft, h in faces)
        for i in range(7):
            ph = i * 0.33
            a = (u - ph) % 2.3
            if a > 1.4:
                continue
            x = 260 + (i * 157) % 560; y = 1050 - 380 * a
            if not clear(x, y):
                alt = [xx for xx in range(170, 800, 30) if clear(xx, y)]
                if not alt:
                    continue
                x = min(alt, key=lambda xx: abs(xx - x))
            al = int(255 * min(1, a / 0.12) * max(0, 1 - (a - 1.0) / 0.4))
            d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(255, 200, 40, al), outline=(190, 120, 10, al), width=6)
            d.text((x, y), "$", fill=(170, 100, 0, al), anchor="mm", font=f)
            d.text((x + 90, y - 10), "+$1", fill=(255, 230, 80, al), anchor="mm", font=f, stroke_width=8, stroke_fill=(60, 40, 0, al))
    elif fx == "speedlines" or fx == "shake":
        if u < 0.8:
            al = int(200 * (1 - u / 0.8))
            faces = [(v["x"], v["top"], max(40.0, abs(v["feet"] - v["top"]) * 0.3)) for c_, v in (anchors or {}).items()
                     if not c_.startswith("_") and "top" in v]
            for i in range(40):
                a = rng.uniform(0, 6.283); r0 = rng.uniform(380, 520)
                if any(abs(cx + math.cos(a) * r - fx) < h + 40 and ft - 40 < cy + math.sin(a) * r < ft + h * 1.6
                       for r in range(int(r0), 1500, 40) for fx, ft, h in faces):
                    continue                # a streak across a face read as text over it (12-30 opener check)
                d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * 1500, cy + math.sin(a) * 1500)],
                       fill=(255, 255, 255, al), width=int(rng.uniform(4, 12)))
    elif fx == "hearts":
        for i in range(10):
            ph = i * 0.21; a = (u - ph) % 1.8
            x = 300 + (i * 131) % 480 + 25 * math.sin(a * 4); y = 1100 - 420 * a; r = 26
            al = int(255 * max(0, 1 - a / 1.8))
            d.ellipse((x - r, y - r, x, y), fill=(255, 70, 120, al)); d.ellipse((x, y - r, x + r, y), fill=(255, 70, 120, al))
            d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=(255, 70, 120, al))
    elif fx == "rain":
        for i in range(140):
            x = rng.uniform(0, W); y = (rng.uniform(0, H) + u * 2400) % H
            d.line([(x, y), (x - 8, y + 46)], fill=(190, 210, 255, 120), width=3)
    elif fx == "smoke":
        for i in range(10):
            # puffs along the floor at the sides: a big haze in the middle read as a render glitch (sample 6, 26.9 s)
            r = 50 + 40 * u + i * 5; x = (rng.uniform(40, 300) if i % 2 else rng.uniform(780, 1040)); y = 1560 - 90 * u - rng.uniform(0, 160)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 205, int(90 * max(0, 1 - u / 3))))
        L = L.filter(ImageFilter.GaussianBlur(18))
    elif fx == "ice":
        # try 4 (12-15): a blurred edge gradient read as "pink haze, a smeared transition frame". Crisp icicles grow
        # down from the top edge and a thin frost line hugs the sides: clearly drawn, never over the middle
        k = min(1.0, u / 0.5)
        for i in range(14):
            x = 20 + i * 78 + rng.uniform(-15, 15); w = rng.uniform(30, 52); h = rng.uniform(70, 190) * k
            d.polygon([(x - w / 2, 0), (x + w / 2, 0), (x, h)], fill=(225, 244, 255, 235), outline=(150, 200, 235, 255))
        d.rectangle((0, 0, W, 26), fill=(235, 248, 255, 240))
        for sx in (0, W - 18):
            d.rectangle((sx, 0, sx + 18, H), fill=(225, 244, 255, int(170 * k)))
    elif fx == "fire":       # montage runs 12-15: drawn flames read as "stray orange bokeh blobs" twice; a warm
        for k in range(24):  # flickering glow rising from the bottom edge reads as firelight instead
            y0 = H - 40 * k
            al = int(120 * (1 - k / 24) ** 2 * (0.85 + 0.15 * math.sin(u * 13 + k)))
            d.rectangle((0, y0 - 40, W, y0), fill=(255, 120, 30, al))
    elif fx == "alarm":
        if int(u * 4) % 2 == 0:
            d.rectangle((0, 0, W, H), fill=(255, 30, 30, 70))
    elif fx in ("flicker", "glitch"):
        if (int(u * 14) * 7919 + seed) % 5 < 2:
            d.rectangle((0, 0, W, H), fill=(0, 0, 0, 150))
    elif fx == "blackout":
        if u > 0.3:
            d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(200 * min(1, (u - 0.3) / 0.4))))
    elif fx == "spotlight":
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 160))
        d.ellipse((cx - 330, cy - 520, cx + 330, cy + 620), fill=(0, 0, 0, 0))
        L = L.filter(ImageFilter.GaussianBlur(40))
    else:
        return None
    return L

def _graphics(frame, s, u, draw, wide=True, cap_y=None, title_y=None, anchors=None):
    """Cheap 2D graphics that carry a beat (watch log session 2: the 111M/65M "HUSS" videos and the letter/blocks hits):
    a location or time sign banner up top ("LUNCH", "DAY 7") and a big popping number or short label over the scene
    ("100", "-40", "12M VIEWS")."""
    from PIL import Image, ImageDraw
    sign, count = (s.get("sign") or "").strip().upper(), (s.get("count") or "").strip().upper()
    # montage run 12-15 (median 6): "3 DAYS" popped over the "DAYS." caption, and the sign sat on top of in-scene text
    # for the whole beat. Counters are numbers only ("100", "-40", "$1,000", "12M"); words belong to the caption. The
    # sign is a place tag that flashes in for the first 1.6 s and then gets out of the way.
    if not re.fullmatch(r"[+\-]?[$]?[\d,.]+[KMB%]?", count):
        count = ""
    if sign and u > 1.6:
        sign = ""
    if sign and set(re.findall(r"[A-Z0-9']+", sign)) & set(re.findall(r"[A-Z0-9']+", (s.get("say") or "").upper())):
        sign = ""         # dry run 12-15: "TOMORROW" sign over the "TOMORROW," caption read as clutter
    if not wide:          # try 3 (12-15): "12" stamped on Kevin's forehead in a close-up; numbers float over wide shots only
        count = ""
    if not sign and not count:
        return
    d = ImageDraw.Draw(frame)
    if sign:
        k = min(1.0, u / 0.18) * min(1.0, max(0.0, (1.6 - u) / 0.2))   # slides in, fades out by 1.6 s
        f = draw.font(64)
        w = d.textlength(sign, font=f) + 70
        y = 300 - 80 * (1 - min(1.0, u / 0.18))
        L = Image.new("RGBA", (int(w) + 40, 140), (0, 0, 0, 0))
        dl = ImageDraw.Draw(L)
        dl.rounded_rectangle((20, 20, w + 20, 120), 18, fill=(214, 40, 48, 255), outline=(255, 255, 255, 255), width=6)
        dl.text(((w + 40) / 2, 70), sign, font=f, anchor="mm", fill=(255, 255, 255), stroke_width=4, stroke_fill=(90, 10, 14))
        L = L.rotate(-4, expand=True, resample=Image.BICUBIC)
        if k < 1:
            L.putalpha(L.getchannel("A").point(lambda v: int(v * k)))
        frame.alpha_composite(L, (int(draw.SAFE_CX - L.width / 2), int(y - L.height / 2)))
    if count:
        a = u - 0.25
        if a > 0:
            pop = 1.0 + 0.45 * max(0.0, 1 - a / 0.16)            # pops big, settles
            f = draw.font(int((150 if len(count) <= 5 else 104) * pop))
            neg = count.startswith("-")
            col = (255, 80, 80) if neg else (255, 222, 60)
            hh = f.size * 0.6
            faces = [(v["x"], v["top"], max(40.0, abs(v["feet"] - v["top"]) * 0.3)) for c_, v in (anchors or {}).items()
                     if not c_.startswith("_") and "top" in v]
            half = d.textlength(count, font=f) / 2
            def ok(y):     # 12-29: the "100" sat on the PART 1 title and coins on faces; a count keeps clear of both
                if cap_y is not None and abs(y - cap_y) < hh + 70:
                    return False
                if title_y is not None and abs(y - title_y) < hh + 60:
                    return False
                return all(abs(draw.SAFE_CX - fx) > half + h * 0.55 or not (ft - hh < y < ft + h + hh) for fx, ft, h in faces)
            ys = [y for y in (470, 330, 620, 250, 780) if ok(y)]
            if not ys:
                return
            d.text((draw.SAFE_CX, ys[0]), count, font=f, anchor="mm", fill=col, stroke_width=14, stroke_fill=(20, 14, 10))


def _soe_glow(frame, lines, f, y0, step, cx):
    """Soft dark glow behind SOE captions. Studio take 202612230843: the reviewer kept reading the caption against the
    coloured string-light dots on the brick wall behind it."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = frame.size
    top, bot = int(y0 - step), int(y0 + step * len(lines))
    gl = Image.new("RGBA", (W, bot - top), (0, 0, 0, 0))
    g = ImageDraw.Draw(gl)
    for li, line in enumerate(lines):
        g.text((cx, y0 - top + li * step), line, font=f, anchor="mm", fill=(0, 0, 0, 215), stroke_width=26, stroke_fill=(0, 0, 0, 215))
    gl = gl.resize((W // 4, max(1, (bot - top) // 4))).filter(ImageFilter.GaussianBlur(5)).resize((W, bot - top))
    frame.alpha_composite(gl, (0, max(0, top)))


def overlay(frame, t, beats, draw):
    from PIL import Image, ImageDraw
    s = _beat_at(beats, t)
    u = t - s["t"][0]
    frame = Image.fromarray(_grade(np.asarray(frame.convert("RGB")), s.get("night"))).convert("RGBA")
    frame.alpha_composite(_vignette(bool(s.get("night"))))
    if s.get("glow"):                                         # the rock's glow: warm pulsing light at Kevin's hands
        from PIL import ImageFilter
        k = min(1.0, max(0.0, (u - s["lead"] - 0.8) / 0.6)) * (0.8 + 0.2 * math.sin(t * 7))
        gl = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse((draw.SAFE_CX - 150, 1190, draw.SAFE_CX + 150, 1450), fill=(255, 226, 120, int(150 * k)))
        gl = gl.filter(ImageFilter.GaussianBlur(50))
        frame.alpha_composite(gl)
        dr = ImageDraw.Draw(frame)                             # the rock itself, held low in front of him
        dr.polygon([(draw.SAFE_CX - 46, 1330), (draw.SAFE_CX - 30, 1288), (draw.SAFE_CX + 22, 1280), (draw.SAFE_CX + 48, 1312),
                    (draw.SAFE_CX + 30, 1350), (draw.SAFE_CX - 20, 1356)], fill=(255, 236, 150, int(255 * k)),
                   outline=(255, 190, 60, int(255 * k)))
    if s.get("fx"):
        fi_ = int(round(t * FPS))
        fl = _fx_layer(s["fx"], u, beats.index(s) * 101 + 7, anchors=ANCHORS[fi_] if 0 <= fi_ < len(ANCHORS) else None,
                       hero=_stopper(s), cap_y=CAP_Y if CAP_STYLE == "soe" else _cap_y(t, s, beats))
        if fl is not None:
            frame.alpha_composite(fl)
    if not (CAP_STYLE == "soe" and t < 2.8 and STORY.get("title")):   # the sign would sit on the hook title
        cy_ = SOE_CAP_Y if CAP_STYLE == "soe" else _cap_y(t, s, beats)
        ty_ = None
        if t < 2.8 and STORY.get("title"):
            ty_ = SOE_CAP_Y - 200 if CAP_STYLE == "soe" else cy_ - (200 if s.get("voice") in SPEAKER_COLORS else 112)
        fi2 = int(round(t * FPS))
        _graphics(frame, s, u, draw, wide=_shot(s, u, beats.index(s))["fw"] >= 6.5, cap_y=cy_, title_y=ty_,
                  anchors=ANCHORS[fi2] if 0 <= fi2 < len(ANCHORS) else None)
    d = ImageDraw.Draw(frame)
    cy = _cap_y(t, s, beats) if CAP_STYLE != "soe" else CAP_Y
    # hook title for the first seconds
    if t < 2.8 and STORY.get("title"):
        f = draw.font(84)
        a = min(1.0, t / 0.25) * min(1.0, (2.8 - t) / 0.3)
        # take 22: the title floated far above the first caption; sit it right on top of the caption block
        y = cy - (200 if s.get("voice") in SPEAKER_COLORS else 112)
        if CAP_STYLE == "soe":                               # fit the title to the safe width, up to 2 lines
            y = SOE_CAP_Y - 200
            f = draw.font(70)
            words, lines, cur = STORY["title"].split(), [], ""
            for w in words:
                t2 = (cur + " " + w).strip()
                if cur and d.textlength(t2, font=f) > draw.SAFE_X1 - draw.SAFE_X0 - 60:
                    lines.append(cur); cur = w
                else:
                    cur = t2
            lines.append(cur)
            for li, line in enumerate(lines[:3]):
                d.text((draw.SAFE_CX, y - (len(lines[:3]) - 1 - li) * 80), line, font=f, fill=(255, 214, 60, int(255 * a)),
                       anchor="mm", stroke_width=12, stroke_fill=(16, 14, 22, int(255 * a)))
            y = None
        if y is not None:
          d.text((draw.SAFE_CX, y), STORY["title"], font=f, fill=(255, 214, 60, int(255 * a)), anchor="mm",
               stroke_width=12, stroke_fill=(16, 14, 22, int(255 * a)))
    # word-by-word captions: chunk of up to 4 words, the word being spoken pops in yellow
    tw = u - s["lead"]
    total = beats[-1]["t"][1]
    hook = bool(s.get("end") and STORY.get("next", "PART 2?") and t > total - 1.5)
    # gift take 8: the Studio take can cut to the next shot a moment early, which left "SLAYER / TOUGH." over the next
    # character; a beat's caption and speaker label clear 0.1 s before its own cut (0.2 left a caption-less frame)
    end_cut = (s["t"][1] - s["t"][0]) - 0.0   # takes 13-15: any gap got sampled as a caption-less frame
    chs = [] if hook or (u >= end_cut and not s.get("end")) else _chunks(s["words"], n=(3 if CAP_STYLE == "soe" else 1))
    if CAP_STYLE == "soe":
        for ci, ch in enumerate(chs):
            nxt = chs[ci + 1][0][0] - 0.05 if ci + 1 < len(chs) else 99
            if (ch[0][0] - 0.05 <= tw or ci == 0) and tw < nxt:
                f = draw.font(SOE_CAP_PX)
                lines, cur = [], ""
                for w in ch:                                   # wrap to the safe width, at most 2 lines
                    t2 = (cur + " " + w[2]).strip()
                    if cur and d.textlength(t2, font=f) > draw.SAFE_X1 - draw.SAFE_X0 - 120:
                        lines.append(cur); cur = w[2]
                    else:
                        cur = t2
                lines.append(cur)
                _soe_glow(frame, lines[:2], f, SOE_CAP_Y, SOE_CAP_PX + 8, draw.SAFE_CX)
                for li, line in enumerate(lines[:2]):
                    d.text((draw.SAFE_CX, SOE_CAP_Y + li * (SOE_CAP_PX + 8)), line, font=f, anchor="mm",
                           fill=(255, 255, 255), stroke_width=7, stroke_fill=(10, 10, 16))
                break
        chs = []
    for ci, ch in enumerate(chs):
        nxt = chs[ci + 1][0][0] - 0.05 if ci + 1 < len(chs) else 99
        if (ch[0][0] - 0.05 <= tw or ci == 0) and tw < nxt:
            f = draw.font(96)
            txt = [w[2].upper() for w in ch]
            txt = [x.rstrip(".,;:") or x for x in txt]   # a lone 'FROM.' / 'WAY.' read as a broken fragment (12-24 reviewer)
            gap = d.textlength(" ", font=f) + 14   # the 10 px outline eats the space ("JUSTADMIT"); +28 read as a double gap
            widths = [d.textlength(x, font=f) for x in txt]
            total_w = sum(widths) + gap * (len(txt) - 1)
            if total_w > draw.SAFE_X1 - draw.SAFE_X0 - 20:                   # too wide: smaller font
                f = draw.font(int(96 * (draw.SAFE_X1 - draw.SAFE_X0 - 20) / total_w))
                gap = d.textlength(" ", font=f) + 14   # the 10 px outline eats the space ("JUSTADMIT"); +28 read as a double gap
                widths = [d.textlength(x, font=f) for x in txt]
                total_w = sum(widths) + gap * (len(txt) - 1)
            x = draw.SAFE_CX - total_w / 2
            col_talk = (255, 255, 255)   # white words like the reference; the coloured name label above says who talks (blue on Barry's green apron was hard to read)
            for (a0, a1, _), word, w in zip(ch, txt, widths):
                on = a0 <= tw < a1 + 0.08
                pop = 1.0 + (0.12 * max(0.0, 1 - (tw - a0) / 0.12) if on else 0)
                ff = f if pop <= 1.0 else draw.font(int(f.size * pop))
                # take 16: a hoodie drawstring "crossed the caption": a soft drop shadow lifts the word off busy clothes
                sh = Image.new("RGBA", frame.size, (0, 0, 0, 0))
                ImageDraw.Draw(sh).text((x + w / 2 + 5, cy + 8), word, font=ff, anchor="mm",
                                        fill=(0, 0, 0, 150), stroke_width=14, stroke_fill=(0, 0, 0, 150))
                frame.alpha_composite(sh)
                d.text((x + w / 2, cy), word, font=ff, anchor="mm",
                       fill=col_talk if on else (255, 255, 255), stroke_width=12, stroke_fill=(10, 10, 16))
                x += w + gap
            break
    focus = _shot(s, u, beats.index(s)).get("focus")      # a reaction shot shows someone else: no name label over
    if s.get("voice") in SPEAKER_COLORS and u < end_cut and focus in (None, s.get("voice")):   # them (reviewer 12-15)
        f = draw.font(60 if CAP_STYLE != "soe" else 46)       # take 20: 44 px names were hard to read on a phone
        lx = draw.SAFE_CX       # sample 3 (12-24): a centred name in a two-shot read as the other character's
        fi = int(round(t * FPS))
        an = {k: v for k, v in (ANCHORS[fi] if 0 <= fi < len(ANCHORS) and ANCHORS[fi] else {}).items() if not k.startswith("_")}
        if an and (s["voice"] not in an or not 80 < an[s["voice"]]["x"] < 1000):   # speaking off screen: no name
            lx = None                                                                 # over nobody (samples 5-6)
        elif len(an) > 1:                        # lean toward the speaker but stay with the caption line (sample 5)
            lx = draw.SAFE_CX + max(-170, min(170, an[s["voice"]]["x"] - draw.SAFE_CX))
        if lx is not None:
            d.text((lx, (cy - 104) if CAP_STYLE != "soe" else SOE_CAP_Y - 78), {"slayer": "SLAYER"}.get(s["voice"], s["voice"].upper()), font=f, anchor="mm",
                   fill=SPEAKER_COLORS[s["voice"]],
                   stroke_width=8, stroke_fill=(10, 10, 16))
    ti = int(round(t * FPS))
    if 0 <= ti < len(ANCHORS) and ANCHORS[ti]:                # Roblox-style name tags over named townsfolk ("Grandma")
        ft = draw.font(40)
        capy = SOE_CAP_Y if CAP_STYLE == "soe" else _cap_y(t, s, beats)
        for cid, v in ANCHORS[ti].items():
            if cid.startswith("_"):
                continue
            tag = (s.get("cast", {}).get(cid) or {}).get("tag")
            if tag and 150 < v["x"] < 930 and v["top"] > 200:
                ty = v["top"] - 30
                if abs(ty - capy) < 105:            # the caption sits over the heads too: the tag goes just under it
                    ty = capy + 80
                tw_ = d.textlength(tag, font=ft) / 2 + 8
                on_face = any(abs(v["x"] - w["x"]) < tw_ + max(40.0, abs(w["feet"] - w["top"]) * 0.3) * 0.55
                              and w["top"] - 25 < ty < w["top"] + max(40.0, abs(w["feet"] - w["top"]) * 0.3) + 25
                              for k_, w in ANCHORS[ti].items() if not k_.startswith("_") and "top" in w)
                if ty < v["top"] + 40 and not on_face:     # never over a face, its own or another's (12-29)
                    d.text((v["x"], ty), tag, font=ft, anchor="mm", fill=(255, 255, 255), stroke_width=6, stroke_fill=(20, 20, 28))
    if hook:                                                  # Part 2 hook gets its own moment
        a = min(1.0, (t - (total - 1.5)) / 0.25)
        f = draw.font(int(120 + 20 * max(0.0, 1 - (t - (total - 1.5)) / 0.25)))
        d.text((draw.SAFE_CX, SOE_CAP_Y if CAP_STYLE == "soe" else _cap_y(t, s, beats)), STORY.get("next", "PART 2?"), font=f, anchor="mm",   # soe: above the heads, not over a torso
               fill=(255, 214, 60, int(255 * a)), stroke_width=12, stroke_fill=(16, 14, 22, int(255 * a)))
    for b in beats[1:]:                                        # quick dip on every cut into night
        if CAP_STYLE != "soe" and b.get("night") and not _beat_at(beats, b["t"][0] - 0.01).get("night") and 0 <= t - b["t"][0] < 0.5:
            frame.alpha_composite(Image.new("RGBA", frame.size, (0, 0, 0, int(255 * (1 - (t - b["t"][0]) / 0.5)))))
    return frame


def render(out):
    from PIL import Image
    from skits import draw
    # Split render for long stories (roblox-story-split.yml): SKIT_STAGE=prep voices the beats and writes the frame
    # list into SKIT_WORKDIR, then stops; several machines render slices; SKIT_STAGE=finish joins them and goes on.
    stage, wd = os.environ.get("SKIT_STAGE", ""), os.environ.get("SKIT_WORKDIR")
    with (contextlib.nullcontext(wd) if wd else tempfile.TemporaryDirectory()) as work:
        os.makedirs(work, exist_ok=True)
        bj = os.path.join(work, "beats.json")
        if stage == "finish":
            beats = json.load(open(bj))
        else:
            beats = voice_beats(work)
            json.dump(beats, open(bj, "w"))
        total = beats[-1]["t"][1]
        jl = os.path.join(work, "s.jsonl")
        scene = os.path.join(work, "scene.mp4")
        if stage != "finish":
            with open(jl, "w") as f:
                f.write(json.dumps(dict(fps=FPS, anchors=os.path.join(work, "anchors.json"), ffmpeg_out=[
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", scene])) + "\n")
                for st in states(beats, total):
                    f.write(json.dumps(st, separators=(",", ":")) + "\n")
        if stage == "prep":
            print(f"prepared {int(total * FPS)} frames ({total:.0f} s) in {work}")
            raise SystemExit(0)
        if stage == "finish":
            parts = sorted(glob.glob(scene + ".slice*.mp4"))
            lst = os.path.join(work, "slices.txt")
            open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", scene], check=True)
            print(f"joined {len(parts)} render slices")
            os.environ.pop("SKIT_STAGE", None)        # a QA retry renders the next episode the normal way
            os.environ.pop("SKIT_WORKDIR", None)
        else:
            subprocess.run(["node", os.path.join(ROOT, "skits", "render3d.mjs"), jl], check=True, timeout=max(3600, int(total * FPS * 3.2)))   # long stories (Mochi 2026-12-06) render longer
        ANCHORS.clear(); _CAPY.clear()
        try:
            ap = os.path.join(work, "anchors.json")
            if stage == "finish" or not os.path.exists(ap):
                for f in sorted(glob.glob(scene + ".slice*.mp4.anchors.json")):
                    ANCHORS.extend(json.load(open(f)))
            else:
                ANCHORS.extend(json.load(open(ap)))
        except (OSError, ValueError) as e:
            print("caption placement: no anchors", e)
        clash = Counter(c for a in ANCHORS if a for c in a.get("_clash", []))   # scene.js clashCheck (stage check)
        if clash:
            print(f"overlap check: {sum(1 for a in ANCHORS if a and a.get('_clash'))} of {len(ANCHORS)} frames;",
                  ", ".join(f"{k} x{n}" for k, n in clash.most_common(8)))
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", scene, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        silent = os.path.join(work, "v.mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
        size, i = 1080 * 1920 * 3, 0
        while True:
            raw = dec.stdout.read(size)
            if len(raw) < size:
                break
            fr = overlay(Image.frombytes("RGB", (1080, 1920), raw).convert("RGBA"), i / FPS, beats, draw)
            enc.stdin.write(fr.convert("RGB").tobytes())
            i += 1
        enc.stdin.close()
        dec.wait()
        if enc.wait() != 0:
            raise RuntimeError("encode failed")
        wav = soundtrack(beats, total, work)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                       check=True)
    return out


def review_median(path, n=3):
    import statistics
    from autoclip.visual_qa import review
    from skits.main import STYLE_NOTE
    intent = ("\nDELIBERATE CHOICES, not defects: night scenes are intentionally dark blue; captions are big "
              "word-by-word story captions with the spoken word highlighted; a 'BARRY' label marks his own line; "
              "Barry stands behind his counter in the shop. Judge it the way a viewer would: broken characters, "
              "pictures that don't match the story, and dull repetitive shots count as much as clipping or text.")
    script = [dict(t0=b["t"][0], t1=b["t"][1], who=b.get("voice") or "narrator", text=b.get("say", ""))
              for b in STORY.get("beats") or [] if b.get("t") and b.get("say")]
    # 12-23 calibration: describing the Studio Barry (green bowler) made the reviewer call the three.js Barry "off-model".
    # Describe the cast by role only, so it works for both renderers.
    cast = ("The regular cast: Barry the shopkeeper NPC (the man in an apron, usually behind his shop counter), "
            "kevin2013 (a yellow-skinned noob in a red cap), MiaTradez (a girl) and Slayer (a tryhard in a black hoodie). "
            "Anyone else the narration talks about (a grandma, a mayor, a teacher...) is a different person and must "
            "not be shown as one of these four.")
    runs = []
    for _ in range(n):
        _ok, r = review(path, kind="narrated Roblox-style story Short with word-by-word captions",
                        context="'In THIS town...' narrated story series; ends on a next-part hook. " + cast,
                        extra_rules=STYLE_NOTE + intent, script=script, frames=16, fatal=True)
        m = re.search(r"score (\d+)/10", r)
        runs.append((int(m.group(1)) if m else 0, r))
    med = statistics.median(sc for sc, _ in runs)
    if sum("FATAL:" in r for _, r in runs) >= 2:   # two of three reviewers saw a fatal defect: fail outright
        med = min(med, 3)
    return med, f"median score {med}/10 over {[sc for sc, _ in runs]}\n" + "\n".join(r for _, r in runs)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--out", default="out/story.mp4")
    ap.add_argument("--review", action="store_true")
    a = ap.parse_args()
    src = dict(STORIES[a.part])
    STORY.clear()
    STORY.update(src)
    print(render(a.out))
    if a.review:
        med, rep = review_median(a.out)
        verdict = "PASS " if med >= 8 else "BLOCK "
        print(verdict + rep)
        open(a.out[:-4] + "-review.txt", "w").write(verdict + rep)
