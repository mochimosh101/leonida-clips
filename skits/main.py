"""Barry's Shop: an animated Roblox-style skit series for the Spawn Point channel.

Each episode is a 25-45 second cartoon with a recurring cast (Barry the NPC shopkeeper, kevin2013 the noob,
xX_SLAYER_Xx the tryhard, MiaTradez the trader), drawn entirely by code (skits/draw.py), voiced by free
Microsoft Edge voices with lip sync and gestures (skits/anim.py), and written by Claude in numbered batches
so the series has running jokes and "Part N" episodes.

  python -m skits.main --dry-run           # make the next episode into out/ without uploading
  python -m skits.main --dry-run --count 2
"""
from autoclip.usage import log_usage
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import yaml
from PIL import Image
from pydantic import BaseModel, Field

from . import anim, draw
from autoclip.caching import cached_system

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = anim.FPS
CAST_IDS = list(draw.CAST)
EXPRS = ["neutral", "happy", "angry", "sad", "shocked", "smug"]
ACTIONS = ["", "jump", "fall", "shake", "dance", "wave", "facepalm", "spin", "walk_in", "walk_out", "punch", "fight",
           "hit", "knockback", "throw", "sword", "magic", "push", "eat", "think", "nod", "look_phone",
           "show", "pickup", "open", "carry", "ouch", "fix", "hide", "block", "strut"]
SCENES = ["shop", "obby", "spawn", "trade"]
PROPS = ["phone", "egg", "clock", "sword", "book", "cup", "key", "coin", "letter", "gift", "flashlight", "trophy", "wand", "map", "ball", "pizza", "cake", "cake_slice", "photo", "burger", "balloon", "camera", "money", "jar", "flower", "cookie", "bag", "bottle", "bucket", "rock", "fish", "teddy", "potion"]
LAST_RENDER: dict = {}


class Line(BaseModel):
    who: str = Field(description="barry | kevin | slayer | mia")
    text: str = Field(description="What they say, 3 to 16 words, spoken English")
    expr: str = Field(description="neutral | happy | angry | sad | shocked | smug")
    action: str = Field(default="", description="'' or jump | fall | shake | dance | wave | facepalm | spin | "
                                                "walk_in (enters now) | walk_out (leaves after the line)")
    hold: str = Field(default="", description="object this speaker holds from this line on ('' keeps what they had; "
                                              "'none' empties the hand). One of the PROPS list")


class Episode(BaseModel):
    title: str = Field(description="YouTube title, under 60 chars, ends with 'Roblox' or a Roblox game word, no 'Part'")
    hook: str = Field(description="3 to 6 word banner for the first 2.5 seconds, teases the conflict")
    scene: str = Field(description="shop | obby | spawn | trade")
    start_cast: list[str] = Field(description="1 or 2 characters on stage at the start")
    lines: list[Line] = Field(description="6 to 10 lines")
    description: str
    tags: list[str]


class Batch(BaseModel):
    episodes: list[Episode]


SYSTEM = """You write "Barry's Shop", an animated Roblox-style comedy skit series for YouTube Shorts (channel:
Spawn Point). Every episode is 25 to 45 seconds, 6 to 10 lines, one location, one clear joke with a punchline.

Cast (always in character):
- barry: Barry the NPC. Blocky shopkeeper NPC who has stood at spawn since 2006. British, polite, bone-dry,
  quietly exasperated, knows ancient Roblox history. The straight man. Catchphrase sometimes: "I'm an NPC.
  I've seen things."
- kevin: kevin2013, the eternal noob with the default look. Sweet, overconfident, falls for every scam, thinks
  he's a pro. Says "bro" a lot. Not a little kid: a clueless teen.
- slayer: xX_SLAYER_Xx, the sweaty tryhard. Takes every obby like the world championship, rage-quits, brags
  about his win streak, secretly bad at simple things.
- mia: MiaTradez, the smooth trader. Always pitching a "totally fair" trade or a "limited" item. Charming, sly.

Comedy rules:
- Mix the topics so people who don't play Roblox still get the joke (Mochi 2026-12-06). In each batch, about
  HALF the episodes are universal comedy where Roblox is only the look: everyday life (job interviews, first day
  at work or school, customer service, roommates, a broken vending machine, returns without a receipt, a fake
  doctor's note), fantasy (a dragon wants a refund, a wizard's spell goes wrong, a knight on a quest for one
  sandwich), roleplay and fiction (Barry as a detective, a waiter, a game-show host, a substitute teacher, a
  heist, a time traveller, aliens visit the shop). These must make sense with ZERO gaming knowledge.
  The other half are Roblox player life: obbies and lava, laggy servers, "free robux" scams, trading, tycoons,
  pet trading, roleplay towns, tryhards vs noobs, admin commands, rare items, update day, AFK grinding, the
  default avatar, "it's not a scam I promise".
- The scene must still be one of: shop (Barry's counter, works for any store/office/restaurant/desk setting),
  spawn (a town square, works for streets, parks, outdoor scenes), obby (floating sky islands, works for
  adventure, fantasy and danger), trade (a market stall).
- STRUCTURE (research 2026-12-07, /mnt/project-files/roblox-channel/reports/Roblox story pacing and emotion.md):
  build every episode on ONE "game", the single unusual thing you can state in one sentence ("a customer pays for
  everything with compliments"). Line 1 shows the game in the first 2 seconds. Then heighten it three times, each
  bigger and more specific than the last, with a reaction after each. One line explains the weird behaviour with a
  real feeling (the heart: "my grandma said compliments were worth more than money"), which makes it land
  emotionally. Near the end, a fake-out or reversal (the straight man starts playing the game too, or the scam
  works). The last line is a button: a surprise punchline that tops everything, ideally looping back to line 1.
- Every line is a joke, a reaction or a heighten: no setup filler, never explain a joke, never describe what the
  audience can see. Short lines (under 12 words). Barry reacts dryly to chaos; his deadpan is the punchline engine.
- Specific beats generic: "a 2006 receipt for one brick" beats "an old receipt". Avoid stock AI tropes and names
  (lighthouses, Elias, "little did they know", a moral at the end, everyone learning a lesson).
- Keep facts consistent inside an episode (the same year, number or name every time it comes up).
- Use actions to make it visual: jump, fall (falls into lava/off the map), shake, dance, wave, facepalm, spin,
  walk_in (a character enters on this line), walk_out (leaves after it), and real animated moves: punch, fight
  (a hook), hit (gets hit), knockback (sent flying), throw, sword, magic (a spell), push, eat, think
  (folds arms), nod, look_phone, show, pickup. Max 3 characters on stage. Mochi
  (2026-12-14): skits felt like "not much going on", so give at least every other line a physical action, and make
  each heighten something the viewer SEES happen (a fall, a spin, a prop shoved at the camera), not only hears.
- SHOW THE SUBJECT (Mochi 2026-12-08: "they don't even show the subject like a cake or photo"). If the joke is
  about an object, someone HOLDS it on screen from their first line about it: set "hold" on that line. Props:
  phone, egg, clock, sword, book, cup, key, coin, letter, gift, flashlight, trophy, wand, map, ball, pizza, cake, cake_slice (a plate with one slice left, for a half-eaten cake), photo, burger, balloon, camera, money. Pick the episode's object from this list (write the cake joke, not a vase joke), and
  hand it over by giving it to the other character's next line.
- Running gags across episodes (callbacks to earlier parts) make it a series. Keep continuity with the
  episode list given.
- Clean humour for teens and adults: no swearing, no slurs, nothing sexual, no bullying a real person, no real
  usernames, brands or games other than generic Roblox stuff. Never write as if for small children (no baby talk).
- title: like a viewer would search ("The noob tried to scam Barry 💀 Roblox"). No "Part" (we add it).
- title: for universal episodes, describe the situation plainly ("Customer tries to return a half-eaten cake 💀").
- tags: 6 to 10 (include "roblox skit", "roblox animation"; for universal episodes add plain tags like
  "funny skit", "comedy animation")."""


# ---------- state ----------

def load_state(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"queue": [], "posted": [], "next_part": 1}


def save_state(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def write_batch(cfg, state) -> list[dict]:
    import anthropic
    done = [f"Part {p['part']}: {p['title']} | {p['hook']}" for p in state["posted"][-30:]]
    queued = [f"(queued) {e['title']}" for e in state["queue"]]
    notes = cfg.get("skit_notes", "")
    resp = anthropic.Anthropic().messages.parse(
        model=cfg["writer_model"], max_tokens=16000, output_config={"effort": "medium"}, system=cached_system(SYSTEM),
        messages=[{"role": "user", "content":
                   f"Write {cfg.get('skits_per_batch', 6)} new episodes. Vary the scene and who stars.\n"
                   f"Episodes so far:\n" + ("\n".join(done + queued) or "(none: this batch starts the series, "
                   "so episode 1 should introduce Barry's shop and kevin)") + (f"\n\nWhat's working:\n{notes}" if notes else "")}],
        output_format=Batch)
    log_usage(resp, "skits.main.write_batch")
    out = []
    for e in (resp.parsed_output.episodes if resp.parsed_output else []):
        d = e.model_dump()
        d["scene"] = d["scene"] if d["scene"] in SCENES else "spawn"
        d["start_cast"] = [c for c in d["start_cast"] if c in CAST_IDS][:2] or ["barry"]
        d["lines"] = [l for l in d["lines"] if l["who"] in CAST_IDS and l["text"].strip()]
        for l in d["lines"]:
            l["expr"] = l["expr"] if l["expr"] in EXPRS else "neutral"
            l["action"] = l["action"] if l["action"] in ACTIONS else ""
            l["hold"] = l.get("hold", "") if l.get("hold", "") in PROPS + ["none"] else ""
        if 4 <= len(d["lines"]) <= 12:
            out.append(d)
    return out


# ---------- voices ----------

def speak(text, out_mp3, v):
    """speak_raw with Roblox words respelled so Edge says them right, checked by ear (autoclip.pronounce)."""
    from autoclip import pronounce
    words = []
    for attempt in range(3):
        words = speak_raw(pronounce.respell(text, attempt), out_mp3, v)
        bad = pronounce.check(out_mp3, text)
        if not bad:
            break
        print(f"pronunciation: {bad} misheard in {text!r} (try {attempt + 1}); heard {pronounce.LAST_HEARD!r}; respelling")
    return [(a, b, pronounce.unspell(w)) for a, b, w in words]


def speak_raw(text, out_mp3, v):
    """Edge voice + the time each word is spoken. Retries, then similar voices; even spacing if no timings."""
    import asyncio
    import edge_tts

    async def run(voice):
        tts = edge_tts.Communicate(text, voice, rate=v["edge_rate"], pitch=v["edge_pitch"], volume=v.get("edge_volume", "+0%"),
                                   boundary="WordBoundary")
        words = []
        with open(out_mp3, "wb") as f:
            async for chunk in tts.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    st = chunk["offset"] / 1e7
                    words.append((st, st + chunk["duration"] / 1e7, chunk["text"]))
        return words

    last = None
    for voice in [v["edge_voice"]] + v.get("fallback_voices", []) + ["en-US-AndrewNeural"]:
        for _ in range(2):
            try:
                words = asyncio.run(run(voice))
            except Exception as e:  # noqa: BLE001
                last = e
                continue
            if not words:
                toks = text.split()
                step = probe(out_mp3) / max(1, len(toks))
                words = [(i * step, (i + 1) * step, t) for i, t in enumerate(toks)]
            return words
    raise RuntimeError(f"no Edge voice worked: {last}")


def probe(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip() or 0)


def sfx(kind: str, out: str):
    """Tiny synth sound effects made by code (no samples): boing, whoosh, pop, bonk."""
    sr = 44100
    if kind == "boing":
        t = np.linspace(0, 0.35, int(sr * 0.35), False)
        a = np.sin(2 * np.pi * (220 + 500 * t) * t) * np.exp(-t * 7)
    elif kind == "whoosh":
        t = np.linspace(0, 0.8, int(sr * 0.8), False)
        a = np.random.default_rng(1).normal(0, 1, t.size) * np.sin(np.pi * t / 0.8) * 0.35
        a = np.convolve(a, np.ones(40) / 40, "same") * 3 + np.sin(2 * np.pi * (600 - 500 * t) * t) * 0.3 * (1 - t / 0.8)
    elif kind == "bonk":
        t = np.linspace(0, 0.25, int(sr * 0.25), False)
        a = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 18) + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 30) * 0.4
    else:  # pop
        t = np.linspace(0, 0.1, int(sr * 0.1), False)
        a = np.sin(2 * np.pi * (900 - 3000 * t) * t) * np.exp(-t * 40)
    pcm = (np.clip(a, -1, 1) * 0.5 * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", out],
                   input=pcm, check=True)
    return out


def music(out: str, dur: float, seed: int = 0):
    """A quiet, bouncy chiptune loop made by code (no samples), so the skits aren't silent between lines."""
    sr = 44100
    rng = np.random.default_rng(seed)
    bpm = 112
    beat = 60 / bpm
    scale = [0, 2, 4, 7, 9, 12, 14, 16]
    root = 261.63 * 2 ** (rng.integers(-3, 3) / 12)
    prog = [0, 5, 3, 4]  # I vi IV V roots (scale indices)
    n = int(sr * dur)
    a = np.zeros(n, np.float32)
    steps = int(dur / (beat / 2)) + 1
    for k in range(steps):
        t0 = k * beat / 2
        i0 = int(t0 * sr)
        bar = int(t0 / (beat * 4)) % 4
        L = int(sr * beat / 2 * 0.9)
        tt = np.arange(L) / sr
        env = np.exp(-tt * 6)
        deg = prog[bar] + [0, 2, 4, 2, 5, 4, 2, 0][k % 8] if k % 2 == 0 or rng.random() < 0.6 else None
        if deg is not None:
            f = root * 2 ** (scale[deg % 8] / 12) * (2 if deg >= 8 else 1)
            note = np.sign(np.sin(2 * np.pi * f * tt)) * 0.06 * env
            a[i0:i0 + L] += note[: max(0, min(L, n - i0))]
        if k % 2 == 0:  # bass on the beat
            fb = root / 2 * 2 ** (scale[prog[bar] % 8] / 12)
            bass = (2 * ((fb * tt) % 1) - 1) * 0.07 * np.exp(-tt * 3)
            a[i0:i0 + L] += bass[: max(0, min(L, n - i0))]
    pcm = (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                    "-af", "lowpass=f=3500", out], input=pcm, check=True)
    return out


# ---------- render ----------

def _cast_plan(ep, timeline):
    """Who is on stage when: enter on walk_in, leave after walk_out / fall. Returns (order, present_at, on_stage, leave)."""
    # who is on stage when: enter on walk_in, leave after walk_out / fall
    on_stage = {c: (0.0 if c in ep["start_cast"] else None) for c in CAST_IDS}
    leave = {c: None for c in CAST_IDS}
    for ln in timeline:
        if ln["action"] == "walk_in" and on_stage[ln["who"]] is None:
            on_stage[ln["who"]] = ln["start"] - 0.5
        if on_stage[ln["who"]] is None:
            on_stage[ln["who"]] = ln["start"] - 0.5
            ln["action"] = ln["action"] or "walk_in"
        if ln["action"] in ("walk_out", "fall"):
            leave[ln["who"]] = ln["start"] + ln["dur"] + (0.0 if ln["action"] == "walk_out" else 0.0)
    order = [c for c in CAST_IDS if on_stage[c] is not None]
    order.sort(key=lambda c: (on_stage[c], CAST_IDS.index(c)))
    def present_at(tt):
        return [c for c in order if on_stage[c] <= tt and (leave[c] is None or tt <= leave[c] + 1.2)]

    return order, present_at, on_stage, leave


def render(ep: dict, part: int, cfg: dict, work: str, out: str) -> str:
    voices = cfg["skit_voices"]
    lead = 0.6
    t = lead
    timeline = []                      # per line: start, dur, words, env, mp3
    for i, l in enumerate(ep["lines"]):
        mp3 = os.path.join(work, f"l{i}.mp3")
        words = speak(l["text"], mp3, voices[l["who"]])
        d = probe(mp3)
        if words:   # Mochi 2026-12-08: "the pauses are too slow" - Edge pads every line with trailing silence
            d = min(d, words[-1][1] + 0.12)
        start = t + (0.5 if l["action"] == "walk_in" else 0)
        timeline.append(dict(start=start, dur=d, words=words, env=anim.envelope(mp3), mp3=mp3, idx=i,
                             last=i == len(ep["lines"]) - 1, **l))
        t = start + d + (0.55 if l["action"] in ("fall", "jump", "walk_out") else 0.12)
    total = t + 0.8

    order, present_at, on_stage, leave = _cast_plan(ep, timeline)
    floor = draw.FLOOR_Y
    LAYOUT = {1: [540], 2: [310, 770], 3: [220, 540, 860]}
    SCALE = {1: 1.05, 2: 1.0, 3: 0.8}
    pos = {}                         # smoothed x per character
    cur_scale = [None]

    seeds = {c: i * 5 + 1 for i, c in enumerate(CAST_IDS)}
    made = False
    LAST_RENDER.clear()
    LAST_RENDER.update(style="2d", layout_issues=[])
    if cfg.get("skit_style", "3d") == "3d":
        try:
            LAST_RENDER["layout_issues"] = _video_3d(ep, part, timeline, total, present_at, order, seeds, work)
            LAST_RENDER["style"] = "3d"
            made = True
        except Exception as e:  # noqa: BLE001
            print(f"3D render failed ({e}); falling back to the 2D look")
    bg = draw.backdrop(ep["scene"])
    proc = None if made else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{draw.W}x{draw.H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                             "-pix_fmt", "yuv420p", os.path.join(work, "video.mp4")], stdin=subprocess.PIPE)
    n = 0 if made else int(total * FPS)
    for fi in range(n):
        tt = fi / FPS
        frame = bg.copy().convert("RGBA")
        cur = next((ln for ln in timeline if ln["start"] <= tt < ln["start"] + ln["dur"] + 0.15), None)
        here = present_at(tt)
        # stay in a stable left-to-right order; leavers keep their spot until they're gone
        targets = dict(zip(here, LAYOUT[min(3, max(1, len(here)))]))
        want = SCALE[min(3, max(1, len(here)))]
        cur_scale[0] = want if cur_scale[0] is None else cur_scale[0] + (want - cur_scale[0]) * 0.12
        scale = cur_scale[0]
        for c in here:
            pos[c] = targets[c] if c not in pos else pos[c] + (targets[c] - pos[c]) * 0.12
        slots = {c: int(pos[c]) for c in here}
        for c in here:
            mine = [ln for ln in timeline if ln["who"] == c and ln["start"] <= tt + 0.5]
            last = mine[-1] if mine else None
            held = ""
            for ln in mine:   # a prop stays in hand until the character takes another or drops it ("none")
                if ln.get("hold"):
                    held = "" if ln["hold"] == "none" else ln["hold"]
            speaking = cur is not None and cur["who"] == c
            env_v, mouth, beat = 0.0, 0, 0
            if speaking:
                k = int((tt - cur["start"]) * FPS)
                env_v = float(cur["env"][k]) if k < len(cur["env"]) else 0.0
                mouth = anim.mouth_level(cur["env"], k)
                beat = sum(1 for w in cur["words"] if w[0] <= tt - cur["start"])
            expr = last["expr"] if last else "neutral"
            if cur is not None and not speaking and cur["expr"] in ("shocked", "angry") and c == "barry":
                expr = "neutral"
            action, at = "", 0.0
            if last and last["action"]:
                action = last["action"]
                at = tt - (last["start"] - (0.5 if action == "walk_in" else 0))
                if action in ("walk_out", "fall"):
                    at = tt - (last["start"] + last["dur"] - (0.4 if action == "fall" else 0.0))
                    if at < 0:
                        action = ""
            p = anim.pose(tt, seeds[c], speaking, env_v, beat, action, at, expr)
            look = 0.0
            if cur is not None and not speaking:
                look = 1.0 if slots.get(cur["who"], 540) > slots[c] else -1.0
            img = draw.character(c, expr, mouth, arm_l=p["arm_l"], arm_r=p["arm_r"], leg=p["leg"],
                                 head_tilt=p["head_tilt"], head_dy=p["head_dy"], blink=anim.blink(tt, seeds[c]),
                                 look=look, scale=scale)
            if p["squash"] < 0.99:
                img = img.resize((max(8, int(img.width * max(p["squash"], 0.08))), img.height))
            if p["rot"]:
                img = img.rotate(-p["rot"], resample=Image.BILINEAR, expand=True)
            x = int(slots[c] + p["dx"] * (1 if slots[c] >= 540 else -1))   # enter/leave from the nearest side
            y = int(floor + p["dy"])
            if y - img.height < draw.H:
                frame.paste(img, (x - img.width // 2, y - img.height), img)
            if not p["rot"]:
                draw.name_tag(frame, c, x, y - int(820 * scale) + int(40 * scale))
        draw.foreground(ep["scene"], frame)
        if cur is not None:
            spoken = sum(1 for w in cur["words"] if w[0] <= tt - cur["start"])
            hx = slots.get(cur["who"], 540)
            draw.bubble(frame, cur["text"], hx, floor - int(820 * scale) - 10, spoken,
                        color=draw.NAME_COLORS.get(cur["who"], (46, 125, 220)))
        for ln in timeline:     # comic words for big moments
            if ln["action"] == "jump":
                draw.pop_text(frame, "BOING!", slots.get(ln["who"], 540), floor - 900, tt - ln["start"])
            if ln["action"] == "fall":
                draw.pop_text(frame, "NOOO!", slots.get(ln["who"], 540), floor - 700,
                              tt - (ln["start"] + ln["dur"] - 0.3))
        draw.banner(frame, ep["hook"], part, alpha=1.0 if tt < 2.5 else max(0.0, 1 - (tt - 2.5) / 0.4))
        proc.stdin.write(frame.convert("RGB").tobytes())
    if proc is not None:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("video encode failed")

    # audio: lines + sound effects + quiet music
    ins, parts = [], []
    k = 0
    for ln in timeline:
        ins += ["-i", ln["mp3"]]
        ms = int(ln["start"] * 1000)
        parts.append(f"[{k}:a]adelay={ms}|{ms},volume=1.5[a{k}]")
        k += 1
        kind = {"jump": "boing", "fall": "whoosh", "facepalm": "bonk", "shake": "bonk", "spin": "pop", "walk_in": "pop", "punch": "bonk", "fight": "bonk", "hit": "bonk", "knockback": "whoosh", "throw": "whoosh", "slide": "whoosh", "magic": "pop", "sword": "whoosh"}.get(ln["action"])
        if kind:
            ins += ["-i", sfx(kind, os.path.join(work, f"sfx{k}.wav"))]
            at = ln["start"] + (ln["dur"] - 0.3 if ln["action"] == "fall" else 0) - (0.5 if ln["action"] == "walk_in" else 0)
            ms = int(max(0, at) * 1000)
            parts.append(f"[{k}:a]adelay={ms}|{ms}[a{k}]")
            k += 1
    ins += ["-i", music(os.path.join(work, "music.wav"), total, seed=part)]
    parts.append(f"[{k}:a]volume=0.55[a{k}]")
    k += 1
    mix = "".join(f"[a{i}]" for i in range(k))
    fc = ";".join(parts) + f";{mix}amix=inputs={k}:normalize=0:duration=longest[aout]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(work, "video.mp4"), *ins,
                    "-filter_complex", _shift(fc, 1),
                    "-map", "0:v", "-map", "[aout]", "-t", f"{total:.2f}", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    return out


def _frame_line(timeline, tt):
    return next((ln for ln in timeline if ln["start"] <= tt < ln["start"] + ln["dur"] + 0.15), None)


SKIT_CUTS = ["two", "close", "two_r", "close", "two", "close", "low", "close"]
SKIT_BIG = {"jump", "fall", "spin", "dance", "shake", "punch", "fight", "sword", "throw", "magic", "knockback", "run",
            "walk_out", "push", "chop"}


SKIT_GESTURES = {"show", "point", "wave", "facepalm", "think", "cheer", "throw", "check_time", "shake", "punch", "magic",
                 "pickup", "eat", "bow", "open"}


def _skit_states(ep, timeline, total, present_at, order, seeds):
    """Per-frame renderer states for a 3D skit (camera, poses, props) and per-frame (line, cast, rotating) meta."""
    GAP = 5.5                        # studs between neighbours (the third actor ends up just off-frame)
    SAFE_FRAC = (draw.SAFE_X1 - draw.SAFE_X0) / draw.W
    OFFSET_PX = 540 - draw.SAFE_CX    # centre shots in the safe area, not the raw frame
    SMOOTH = ("arm_l", "arm_r", "head_tilt", "head_dy", "leg")
    from skits.story import AVATARS as _AV3D
    sm, turn, jsm = {}, {}, {}
    # fixed left-to-right marks for the whole episode, centred on the set (newcomers stand at the right end)
    slot = {c: (i - (len(order) - 1) / 2) * GAP for i, c in enumerate(order)}
    cam_x, cam_w = None, None
    cam_ang = (0.0, 0.0, 0.0)
    pair, last_pair = [], []
    n = int(total * FPS)
    states, meta = [], []
    for fi in range(n):
        tt = fi / FPS
        cur = _frame_line(timeline, tt)
        here = present_at(tt)
        xs = {c: slot[c] for c in here}
        # pick the shot a beat early so the camera is already on the speaker when they start talking
        nxt = _frame_line(timeline, tt + 0.35) or cur
        if nxt is not None and nxt["who"] in xs:
            who = nxt["who"]
            prev = [ln["who"] for ln in timeline if ln["start"] < nxt["start"] and ln["who"] != who and ln["who"] in xs]
            mate = prev[-1] if prev else None
            if mate is None or abs(xs[mate] - xs[who]) > GAP * 1.5:
                # frame the speaker with the neighbour on the listener's side (or nearest)
                side = (xs[mate] - xs[who]) if mate else 0
                near = [c for c in xs if c != who and abs(xs[c] - xs[who]) <= GAP * 1.5]
                near.sort(key=lambda c: (0 if side == 0 or (xs[c] - xs[who]) * side > 0 else 1, abs(xs[c] - xs[who])))
                mate = near[0] if near else None
            pair = [who] + ([mate] if mate else [])
        pair = [c for c in pair if c in xs] or list(xs)[:2]
        # 12-29 tally: 64% of skit reviews failed "the same static two-shot throughout" (every line carries an action,
        # so the old punch-in never fired). Now every line cuts to the next angle in a cartoon edit cycle, and a long
        # line cuts once more half way: two-shot, the speaker's 3/4 close-up, the two-shot from the other side, a
        # low angle; big moves always get a low wide shot so the whole move stays in frame.
        k = (nxt or {}).get("idx", 0)
        half = 1 if (nxt is not None and nxt["dur"] > 2.6 and tt + 0.35 - nxt["start"] > nxt["dur"] / 2) else 0
        seg = sum(2 if ln["dur"] > 2.6 else 1 for ln in timeline[:k]) + half
        kind = SKIT_CUTS[seg % len(SKIT_CUTS)]
        big_move = (nxt or {}).get("action") in SKIT_BIG
        if big_move:
            kind = "low"
        elif kind == "close" and nxt is not None and nxt["who"] not in xs:
            kind = "two"
        close = kind == "close"
        if close:
            pair = [nxt["who"]]
        lo, hi = min(xs[c] for c in pair), max(xs[c] for c in pair)
        want_w = 6.4 if close else min(13.0, max(8.0, (hi - lo + 4.4) / 0.84)) * (1.12 if kind == "low" else 1.0)
        want_fl = 0.97 if close else 0.80                  # close-ups frame from the knees up, face mid-screen
        want_x = (lo + hi) / 2
        shot_key = (kind, tuple(pair), k, half)
        # cut (not pan) on every new shot, like a cartoon edit: a slow pan between pairs left a half-cut Barry at
        # the frame edge (cake preview, 14.5 s)
        if fi == 0 or shot_key != last_pair:
            cam_x, cam_w, cam_fl = want_x, want_w, want_fl
            if close:
                others = [c for c in xs if c != pair[0]]
                toward = (1 if xs[others[0]] > xs[pair[0]] else -1) if others else (1 if k % 2 else -1)
                cam_ang = (20 * toward, -0.3, 0.0)
            elif kind == "low":
                cam_ang = (6 if k % 2 else -6, -1.3, 0.0)
            elif kind == "two_r":
                cam_ang = (-12 if k % 2 else 12, 0.4, 0.0)
            else:
                cam_ang = ((8 if k % 2 else -8) if len(pair) == 2 else 0.0, 0.0, 0.0)
        else:
            cam_x = cam_x + (want_x - cam_x) * 0.14
            cam_w = cam_w + (want_w - cam_w) * 0.14
            cam_fl = cam_fl + (want_fl - cam_fl) * 0.14
        last_pair = shot_key
        pxu = draw.W / cam_w
        chars, rots = [], {}
        cam_st = cam_x + OFFSET_PX / pxu
        for c in here:
            if close and c not in pair:    # off-frame in a close-up; drop them so no stray arm pokes in at the edge
                continue
            # anyone outside the shot who would only show as a sliver (a body or arm at the frame edge) is left
            # out of the frame entirely; the shot's own pair and the current speaker always stay
            if (c not in pair and not (cur is not None and cur["who"] == c)
                    and abs(slot[c] - cam_st) + 2.8 > cam_w / 2):   # cake preview: Barry was half cut at the edge
                continue
            mine = [ln for ln in timeline if ln["who"] == c and ln["start"] <= tt + 0.5]
            last = mine[-1] if mine else None
            held = ""
            for ln in mine:   # a prop stays in hand until the character takes another or drops it ("none")
                if ln.get("hold"):
                    held = "" if ln["hold"] == "none" else ln["hold"]
            speaking = cur is not None and cur["who"] == c
            env_v, mouth, beat = 0.0, 0, 0
            if speaking:
                kk = int((tt - cur["start"]) * FPS)
                env_v = float(cur["env"][kk]) if kk < len(cur["env"]) else 0.0
                mouth = anim.mouth_level(cur["env"], kk)
                beat = sum(1 for w in cur["words"] if w[0] <= tt - cur["start"])
            expr = last["expr"] if last else "neutral"
            if cur is not None and not speaking and cur["expr"] in ("shocked", "angry") and c == "barry":
                expr = "neutral"
            action, at = "", 0.0
            if last and last["action"]:
                action = last["action"]
                at = tt - (last["start"] - (0.5 if action == "walk_in" else 0))
                if action in ("walk_out", "fall"):
                    at = tt - (last["start"] + last["dur"] - (0.4 if action == "fall" else 0.0))
                    if at < 0:
                        action = ""
                if action in SKIT_GESTURES and tt > last["start"] + last["dur"] + 0.4:
                    action = ""           # a gesture ends with its line: a shown trophy stayed at Mia's face for the
                                          # next two lines (12-30 skit check)
                if action == "walk_in":   # cake previews: a walk-in left the newcomer half cut at the frame edge
                    action = "wave"       # under the buttons; cut to them already in place, waving hello
            from skits.story import CARRY_FREE, SWORD_MOVES
            keep = CARRY_FREE | {"show", "point", "throw", "check_time"} | (SWORD_MOVES if held == "sword" else set())
            if held and action and at >= 0 and action not in keep:
                held = ""   # 12-29 skit reviews: a clock or cake raised into the face by a facepalm or a wave
            p = anim.pose(tt, seeds[c], speaking, env_v, beat, action, at, expr)
            big = action in ("jump", "fall", "dance", "spin") and (action == "dance" or 0 <= at < 1.2)
            s = sm.setdefault(c, {kk: p[kk] for kk in SMOOTH})
            for kk in SMOOTH:
                s[kk] = p[kk] if big else s[kk] + (p[kk] - s[kk]) * 0.3
            if not big:   # big sideways arm raises read as a stiff T-pose on blocky figures
                s["arm_l"], s["arm_r"] = min(s["arm_l"], 70), min(s["arm_r"], 70)
            # jointed acting for the v2 cast (Mochi 2026-12-09: "needs better rigging and animation")
            widx = beat - 1 if speaking and beat > 0 else None
            wage = (tt - cur["start"] - cur["words"][widx][0]) if widx is not None else 99.0
            lside = (1.0 if xs[cur["who"]] > xs[c] else -1.0) if (cur is not None and cur["who"] in xs and cur["who"] != c) else 0.0
            jp = anim.joints(tt, seeds[c], word_idx=widx, word_age=wage, talking=speaking, expr=expr, action=action,
                             action_t=at, hold=held, listen_side=lside, expr_t=(tt - last["start"]) if last else 9.0)
            cl = anim.clip_for(tt, seeds[c], action=action, action_t=at, talking=bool(cur is not None and cur["who"] == c),
                               expr=expr, expr_t=(tt - last["start"]) if last else 9.0, hold=held) if _AV3D == "v2" else None
            js = jsm.setdefault(c, dict(jp))
            for kk in anim.JOINT_KEYS:
                js[kk] = jp[kk] if action in anim.BIG_ACTIONS else js[kk] + (jp[kk] - js[kk]) * 0.32
            look, tw = 0.0, 0.0
            if cur is not None and cur["who"] in xs and cur["who"] != c:
                side = 1.0 if xs[cur["who"]] > xs[c] else -1.0
                look, tw = side, 22 * side
            elif speaking and len(pair) > 1:
                other = pair[1] if pair[0] == c else pair[0]
                tw = 14.0 if xs[other] > xs[c] else -14.0
            turn[c] = turn.get(c, 0.0) + (tw - turn.get(c, 0.0)) * 0.15
            side_out = 1 if xs[c] >= cam_x else -1           # enter/leave on the nearest side of the shot
            wx = xs[c] + p["dx"] / 90.0 * side_out
            rots[c] = bool(p["rot"])
            chars.append(dict(id=c, x_st=round(wx, 3), dy_px=round(p["dy"] * pxu / 90.0, 1), rot=round(p["rot"], 1),
                              squash=round(p["squash"], 3), head_dy=round(s["head_dy"], 1), expr=expr, mouth=int(mouth),
                              blink=bool(anim.blink(tt, seeds[c])), look=look, turn=round(turn[c], 1), hold=held,
                              **{kk: round(js[kk], 2) for kk in anim.JOINT_KEYS if kk != "nod"},
                              nod=round(js["nod"] - env_v * 4, 2)))
            if held and (action if at >= 0 else "") in CARRY_FREE:
                chars[-1]["carry"] = 1    # held at the chest with both arms, as in the stories (talking gestures
                if action == "look_phone":   # waved a cake into Kevin's face, 12-30 skit check)
                    chars[-1]["look_phone"] = 1
            if cl:
                if action in ("fall", "spin", "dance"):
                    chars[-1].update(dy_px=0.0, rot=0.0, squash=1.0)
                cl["turn"] = anim.clip_turn(action, at, turn[c])
                chars[-1].update(cl)
        from skits.story import WORLDS as _WORLDS, STUDIO_CHARS as _SC, AVATARS as _AV, CINE as _CINE
        _w = {"world": _WORLDS[ep["scene"]]} if ep["scene"] in _WORLDS else {}
        states.append(dict(scene=ep["scene"], hide_sign=True, **_w, avatars=_AV, cine=_CINE, studio_chars=_SC, frame_w=round(cam_w, 3), floor_frac=round(cam_fl, 4),
                           cam_x_st=round(cam_st + 0.04 * np.sin(tt * 0.7), 3),
                           cam_yaw=round(cam_ang[0] + 2.0 * np.sin(tt * 0.5), 2), cam_lift=cam_ang[1],
                           sway_y=round(0.04 * np.sin(tt * 0.9 + 1), 3), chars=chars))
        meta.append((cur, here, rots))
    return states, meta


def _video_3d(ep, part, timeline, total, present_at, order, seeds, work):
    """3D look: poses per frame -> three.js renderer in headless Chromium (skits/render3d.mjs) -> speech
    bubbles, name tags and the title banner drawn on top with Pillow.

    Staging works like a cartoon camera: the cast stands well apart on a wide set and each line gets a
    two-shot of the speaker and whoever they're talking to (a single shot when one is on stage), with an
    eased pan between shots. Characters never crowd or clip into each other and stay big on a phone."""
    states, meta = _skit_states(ep, timeline, total, present_at, order, seeds)
    n = len(states)
    jl = os.path.join(work, "states.jsonl")
    scene_mp4 = os.path.join(work, "scene.mp4")
    anchors_path = os.path.join(work, "anchors.json")
    with open(jl, "w") as f:
        f.write(json.dumps(dict(fps=FPS, anchors=anchors_path, ffmpeg_out=[
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", scene_mp4])) + "\n")
        for st in states:
            f.write(json.dumps(st, separators=(",", ":")) + "\n")
    subprocess.run(["node", os.path.join(ROOT, "skits", "render3d.mjs"), jl], check=True, timeout=3600)
    with open(anchors_path) as f:
        anchors = json.load(f)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", scene_mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{draw.W}x{draw.H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                            "-pix_fmt", "yuv420p", os.path.join(work, "video.mp4")], stdin=subprocess.PIPE)
    size = draw.W * draw.H * 3
    layout_issues = []
    bsize = {}
    for fi in range(n):
        raw = dec.stdout.read(size)
        if len(raw) < size:
            break
        frame = Image.frombytes("RGB", (draw.W, draw.H), raw).convert("RGBA")
        frame = _skit_overlay(frame, fi, meta, anchors, timeline, ep, part, bsize, layout_issues)
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    dec.wait()
    if enc.wait() != 0:
        raise RuntimeError("video encode failed")
    return layout_issues


def _skit_overlay(frame, fi, meta, anchors, timeline, ep, part, bsize, layout_issues):
    """Name tags, comic words, the title banner and the speech bubble over one rendered skit frame."""
    boxes = []
    tt = fi / FPS
    cur, here, rots = meta[fi]
    an = anchors[fi] if fi < len(anchors) else {}
    ordered = sorted([c for c in here if c in an], key=lambda c: an[c]["x"])
    for i, c in enumerate(ordered):
        a = an[c]
        if not rots.get(c) and draw.SAFE_X0 - 60 < a["x"] < draw.SAFE_X1 + 60:
            lift = 34 if len(ordered) >= 3 and i % 2 == 1 else 0     # stagger neighbours so tags never touch
            draw.name_tag(frame, c, a["x"], a["top"] - 46 - lift, boxes, size=30 if len(ordered) >= 3 else 34)

    for ln in timeline:
        a = an.get(ln["who"])
        if not a:
            continue
        if cur is not None or any(l2["start"] + l2["dur"] <= tt < l2["start"] + l2["dur"] + 1.6 for l2 in timeline):
            continue                     # a speech bubble is up (or lingering): comic words would collide with it
        if ln["action"] == "jump":
            draw.pop_text(frame, "BOING!", a["x"], a["top"] - 140, tt - ln["start"])
        if ln["action"] == "fall":
            draw.pop_text(frame, "NOOO!", a["x"], a["top"] - 60, tt - (ln["start"] + ln["dur"] - 0.3))
    alpha = 1.0 if tt < 2.5 else max(0.0, 1 - (tt - 2.5) / 0.4)
    draw.banner(frame, ep["hook"], part, alpha=alpha, boxes=boxes)
    min_top = int(boxes[-1][1][3]) + 18 if alpha > 0 and boxes and boxes[-1][0] == "banner" else draw.SAFE_Y0
    if cur is None:   # short pause between lines: keep the last line's bubble up (fully spoken)
        prev = [ln for ln in timeline if ln["start"] + ln["dur"] <= tt < ln["start"] + ln["dur"] + 1.6]
        if prev and prev[-1]["who"] in an and prev[-1]["who"] in here:
            cur = dict(prev[-1], words=[(0.0, 0.0, w[2]) for w in prev[-1]["words"]], start=tt)
    if cur is not None and cur["who"] in an:
        spoken = sum(1 for w in cur["words"] if w[0] <= tt - cur["start"])
        tops = [an[c]["top"] for c in here if c in an and 0 < an[c]["x"] < draw.W] or [an[cur["who"]]["top"]]
        hx = an[cur["who"]]["x"]
        tag_tops = [b[1] for k, b in boxes if k == "name"]
        key = (cur["who"], cur["text"])          # one size per line, so it never jumps when the title fades
        bsize[key] = draw.bubble(frame, cur["text"], hx, min([min(tops) - 74] + [y - 18 for y in tag_tops]), spoken,
                                 color=draw.NAME_COLORS.get(cur["who"], (46, 125, 220)), boxes=boxes,
                                 min_top=min_top, force_size=bsize.get(key))
    for kind, (x0, y0, x1, y1) in boxes:
        if x0 < draw.SAFE_X0 - 2 or x1 > draw.SAFE_X1 + 2 or y0 < draw.SAFE_Y0 - 2 or y1 > draw.SAFE_Y1 + 2:
            layout_issues.append(f"{kind} outside the safe area at {tt:.1f}s")
    return frame


def _shift(fc: str, by: int) -> str:
    """Audio inputs start at index 1 because the video is input 0."""
    import re
    return re.sub(r"\[(\d+):a\]", lambda m: f"[{int(m.group(1)) + by}:a]", fc)


# ---------- run ----------

# Mochi wants 9/10. The reviewer kept giving 8 with "no problems found" because it marks the blocky look itself
# down, so it is told to judge execution against the channel's deliberate style; real flaws still block.
STYLE_NOTE = ("Judge execution, not the art style: blocky Roblox-style toy figures and simple sets are this channel's "
              "deliberate look, so don't mark down for that. Mark down for real flaws a viewer would notice (clipping, "
              "overlaps, cut-off or hard-to-read text, glitches, awkward empty or crowded layouts).")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--config", default="config.roblox.yaml")
    args = ap.parse_args()
    with open(os.path.join(ROOT, args.config)) as f:
        cfg = yaml.safe_load(f)
    path = os.path.join(ROOT, cfg.get("skit_state_file", "state/roblox-skits.json"))
    state = load_state(path)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    # hand-picked trend episodes (skits/priority_episodes.json) jump the queue once, unless already used
    pri = os.path.join(ROOT, "skits", "priority_episodes.json")
    if os.path.exists(pri):
        seen = {e.get("title") for k in ("posted", "queue", "rejected") for e in state.get(k, [])}
        fresh = [e for e in json.load(open(pri)) if e["title"] not in seen and not any(e["title"] in str(p.get("title", "")) for p in state.get("posted", []))]
        state["queue"] = fresh + state.get("queue", [])
    # Mochi 2026-12-03: a rejection must never leave the slot empty. If the reviewer blocks an episode it is set
    # aside and the next one (or a freshly written batch) is made and reviewed, until one passes.
    posted, tries = 0, 0
    max_tries = args.count * int(cfg.get("qa_attempts", 4))
    while posted < args.count and tries < max_tries:
        tries += 1
        if not state["queue"]:
            state["queue"] = write_batch(cfg, state)
            save_state(path, state)  # keep written episodes even if this run fails (don't pay twice)
            if not state["queue"]:
                print("writer returned no usable episodes; skipping")
                return 0
        ep = state["queue"][0]
        part = state.get("next_part", 1)
        out = os.path.join(ROOT, "out", f"skit-part{part}.mp4")
        with tempfile.TemporaryDirectory() as work:
            render(ep, part, cfg, work, out)
        base = ep["title"]
        while len(base) > 52 and " " in base:   # trim whole words so " (Part N)" fits under YouTube's sweet spot
            base = base.rsplit(" ", 1)[0]
        title = f"{base} (Part {part})"
        print(f"made {out} | {title}")
        from autoclip.outro import maybe_append, description_block
        out = maybe_append(out, cfg)       # giveaway end card while one is running (reviewed with the rest)
        # pre-upload check: layout rules + an AI reviewer that looks at the frames like a viewer would
        problems = []
        if LAST_RENDER.get("style") != "3d" and cfg.get("skit_style", "3d") == "3d":
            problems.append("3D renderer failed (2D fallback is not posted)")
        problems += sorted(set(LAST_RENDER.get("layout_issues", [])))[:5]
        if not problems:       # free staging check from the scene data: text over faces, clashing bodies, faces under the UI
            from skits import layout_gate

            def _staging():
                from skits import skit_check
                return skit_check.run(ep, work=os.path.join(ROOT, "work"))
            problems += layout_gate.problems("skit", _staging, cfg)
        from autoclip.visual_qa import review, review_rounds
        # Mochi 2026-12-06: skits pass when 3 independent reviews agree on a median of 8+ (cfg skit_pass_median)
        # and the layout checks found nothing broken; one noisy review can't decide it either way.
        import re, statistics
        runs = review_rounds(lambda: review(out, kind="animated Roblox-style comedy skit with speech bubbles",
                                            context=f"Episode hook: {ep['hook']!r}.",
                                            model=cfg.get("writer_model", "claude-opus-5-5"),
                                            extra_rules=STYLE_NOTE, fatal=True)[1], int(cfg.get("skit_reviews", 3)))
        scores, reports = [sc for sc, _ in runs], [r for _, r in runs]
        med = statistics.median(scores)
        ok = med >= float(cfg.get("skit_pass_median", 8))
        report = f"median {med}/10 over {scores}; " + " || ".join(reports)
        print(f"QA reviewer: {'PASS' if ok else 'BLOCK'} - {report}")
        if not ok:
            problems.append(report)
        if problems:
            print("::warning title=Skit held by QA::" + " | ".join(problems)[:900])
            if not args.dry_run:
                state.setdefault("rejected", []).append({**state["queue"].pop(0), "qa": problems,
                                                         "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
                save_state(path, state)
                continue
        if args.dry_run:
            posted += 1
            state["queue"].append(state["queue"].pop(0)) if args.count > 1 else None
            continue
        if not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
            print("Roblox channel not connected yet; not uploading")
            return 0
        from autoclip import youtube
        yt = cfg["youtube"]
        description = (f"{ep['description']}\n\nBarry's Shop, Part {part}. A new episode most days.\n"
                       "Animated by Spawn Point. Not affiliated with Roblox Corporation.\n#Roblox #RobloxSkit #Shorts"
                       + description_block(cfg))
        tags = list(dict.fromkeys(ep["tags"] + ["roblox skit", "roblox animation", "barry's shop"] + yt["base_tags"]))
        from scripts import rotation
        if not rotation.wait_for_gap("skit", max_wait_h=2.5):   # another Short went out while this one rendered
            return 0
        try:
            vid = youtube.upload(out, title, description, tags, yt, synthetic_label=False)
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ == "UploadLimitReached":
                print("YouTube daily upload limit reached; this episode posts in a later slot")
                return 0
            raise
        state["queue"].pop(0)
        state["posted"].append({"part": part, "title": title, "hook": ep["hook"], "youtube_id": vid,
                                "format": "skit", "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        state["next_part"] = part + 1
        save_state(path, state)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        posted += 1
    if not args.dry_run:
        save_state(path, state)
        if posted < args.count:
            print(f"::warning title=Skit slot unfilled::{tries} episodes tried, none passed the reviewer; the next slot tries again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
