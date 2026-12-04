"""Angel Reyes "Form Check" Shorts: one common form mistake and its fix, shown and said by Angel (AI coach).

Taken over from the Grok "Media Assembler" bot on 2026-12-03 (it burned Grok tokens re-reading 18k characters
of instructions every day and a second Grok automation spammed reposts). Lean version:

  episode = 2 grok.com clips of Angel in one gym setting (made on Mochi's Grok plan in Brave on VM 141):
    a  "mistake": she does the move the common wrong way, stops, says the hook       (her own voice)
    b  "fix":     she does it right, slowly, says the cue + a light CTA               (her own voice)
  layout  hook banner in the upper safe band while (a) plays, "THE FIX" chip + fix text during (b),
          word-by-word captions low-middle, all inside the Shorts safe area (x 100-900, y 220-1380).
  checks  every clip must say its line (Whisper), the finished Short's audio must decode and be heard,
          then the visual reviewer (autoclip.visual_qa) must score it 9/10 or more.
  reject  the episode's clips are marked for a re-take (new grok.com clips get made) and the next ready
          episode is tried in the same run, so a slot only goes empty if nothing ready passes.

Clip files: Downloads/rica-<name>.mp4 on VM 141 -> uploader -> ricotrader/clips/<name>.mp4 on the clips branch
(same route as Sonia). state/angel-jobs.json lists the clips still needed, with the image and video prompts.

  python -m angel.main --jobs           # top up the episode queue and write state/angel-jobs.json
  python -m angel.main --dry-run        # make the next Short into out/ without uploading
"""
import argparse
import datetime as dt
import difflib
import json
import os
import random
import re
import subprocess
import sys
import tempfile

import requests
import yaml
from pydantic import BaseModel, Field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CLIP_BRANCH = "claude/project-thread-c75y3q"
RAW = "https://raw.githubusercontent.com/mochimosh101/leonida-clips/" + CLIP_BRANCH + "/ricotrader/clips/"
PINK = "&H00B469FF"     # Angel's brand pink (#FF69B4) in ASS BGR
WHITE = "&H00FFFFFF"
# Layout (2026-12-04, three reviewer rounds): full-bleed put her head in the top UI zone under the banner; a small
# framed window looked cheap. The clip now fills 85% of the width, shifted down so her head clears the top band,
# over a blurred copy of itself (thin blurred strips at the sides and top). Text: banner above her head, short
# caption phrases just above YouTube's bottom title block.
FG_SCALE = 0.85             # of the full 1080x1920 frame
FG_Y = 260

# Locked look (kept from the old series so the channel stays recognisable; outfit made plainer on purpose:
# full-length leggings, no "short shorts", nothing that reads as suggestive).
LOOK = ("a friendly yoga and mobility coach, woman in her late 20s, light ash-blonde hair in a high messy bun, light freckles, "
        "golden-brown eyes, natural skin with a light healthy glow, fitted pink ribbed sports top and full-length "
        "black yoga leggings, bare feet or plain white sneakers")
SCENES = [
    "a bright modern gym with wooden floors and big windows, morning light",
    "a calm yoga studio with plants, mats rolled along the wall, soft daylight",
    "a home living-room corner with a yoga mat, a sofa and warm lamp light",
    "an outdoor wooden deck with trees behind, soft golden-hour light",
    "a clean gym stretching area with a mirror wall",
    "a rooftop terrace with a city skyline, overcast soft light",
    "a minimalist white studio with a large window and a single plant",
    "a park lawn on a yoga mat, trees and a path in the background, morning",
]
CAMERAS = ["full-body front view", "full-body side view", "three-quarter view from slightly low",
           "full-body front view, slightly further back", "three-quarter view from the side"]


# ---------- scripts ----------

class Episode(BaseModel):
    move: str = Field(description="The exercise or stretch, plain name, e.g. 'Sumo squat', 'Downward dog'")
    body_area: str = Field(description="Main body area: hips, hamstrings, knees, lower back, shoulders, neck, core, ankles, glutes, chest, wrists, upper back")
    mistake: str = Field(description="The common visible mistake, for the video prompt, in plain physical terms "
                                     "(e.g. 'knees cave inward as she lowers'). Must be clearly visible on camera")
    camera: str = Field(default="", description="Camera angle that makes THIS mistake obvious: 'front view' for knees caving / "
                                    "hips shifting / shoulders uneven, 'side view' for back rounding / arching / knee "
                                    "past toes / head forward")
    fix: str = Field(description="The correct form, for the video prompt, in plain physical terms "
                                 "(e.g. 'knees track out over her toes, chest tall')")
    on_screen_hook: str = Field(description="Big banner text while she shows the mistake: max 26 characters, a visible-fault "
                                            "question or claim, e.g. 'KNEES CAVING IN?'")
    hook: str = Field(description="What she SAYS in clip a, 5 to 9 words, calm and slightly teasing, curiosity plus a form "
                                  "cue, starts mid-thought (no hello, no channel name). e.g. 'Knees caving on wide squats? Watch this.'")
    fix_text: str = Field(description="On-screen fix text during clip b, 3 to 6 words, e.g. 'Push knees out over toes'")
    cue: str = Field(description="What she SAYS in clip b: one coaching cue then a light CTA, 10 to 16 words total. "
                                 "The CTA is usually 'Try this and tell me how your <body area> feels.' (got the only "
                                 "comments) or 'Save this for later.'")
    title: str = Field(description="YouTube title start, 3 to 7 words, plain curiosity, no emoji, under 55 characters "
                                   "(' | Form Check' is added after it)")
    description: str = Field(description="One or two plain sentences on the mistake and the fix")
    tags: list[str] = Field(description="4 to 8 search tags for this move and body area")


class Batch(BaseModel):
    episodes: list[Episode]


SYSTEM = """You write YouTube Shorts for "Angel's Form Check", hosted by Angel Reyes, an AI-generated yoga and
mobility coach: calm, confident, warm, a little teasing, never preachy. Each Short (15-22 s) shows ONE common form
mistake on a simple move and the one-line fix. Angel speaks only two short lines: the hook (while showing the
mistake) and the cue + call to action (while showing it right).

What worked on this channel (Nov 2026 stats): a visible-fault question plus a one-line fix ("Knees caving on wide
squats? Push them out." 727 views, 3% likes; "Don't dump into your back." 1,024 views). The CTA "Try this and tell
me how your ___ feels." got the only comments. Repeats, vague hooks and captions that didn't match the hook flopped.

Rules:
- Pick moves an AI video can show clearly in a VERTICAL frame: she must stay upright (standing or kneeling) so her
  whole body fills the tall frame: squats, lunges, hip hinges, standing or kneeling stretches, standing yoga poses
  (warrior, chair, tree, triangle), wall moves, shoulder and neck mobility. No lying-down or all-fours moves (she
  ends up tiny and sideways), no equipment beyond a mat, no jumps, inversions, flips or hand close-ups.
- The mistake must be big and obvious from ONE fixed full-body camera angle (pick it in `camera`), exaggerated
  enough that a viewer sees it instantly, and the fix must look clearly different from the same angle.
- Safe, mainstream fitness advice only. No medical claims, no injury diagnosis, no weight loss promises.
- Plain, friendly wording. No innuendo, no comments about bodies or looks, nothing suggestive.
- Rotate body areas; never repeat a move or a hook from the recent list."""


def write_batch(cfg: dict, done: list[str], n: int) -> list[Episode]:
    import anthropic
    prompt = (f"Write {n} new episodes, all different moves and at least 5 different body areas. "
              f"Moves already used (don't repeat or near-repeat): {'; '.join(done[-80:]) or 'none'}.")
    resp = anthropic.Anthropic().messages.parse(
        model=cfg["writer_model"], max_tokens=12000, output_config={"effort": "medium"},
        system=SYSTEM, messages=[{"role": "user", "content": prompt}], output_format=Batch)
    eps = resp.parsed_output.episodes if resp.parsed_output else []
    return [e for e in eps if len(e.on_screen_hook) <= 30 and 3 <= len(e.hook.split()) <= 11
            and len(e.cue.split()) <= 18]


# ---------- state ----------

def load_state(path: str) -> dict:
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"queue": [], "done": [], "posted": [], "rejected": [], "next_id": 1}


def save_state(path: str, data: dict) -> None:
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def ep_of(e: dict) -> Episode:
    return Episode(**{k: v for k, v in e.items() if k in Episode.model_fields})


# ---------- grok.com clip jobs ----------

def _norm(s: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", s.lower())


def slug(text: str) -> str:
    return "-".join(_norm(text.replace("'", "")))[:32].strip("-")


def clip_name(e: dict, k: str) -> str:
    take = e.get("take", 0)
    return f"angel-{e['id']:03d}-{slug(e['move'])}-{k}" + (f"-r{take}" if take else "")


def setting(e: dict) -> tuple[str, str]:
    rnd = random.Random(f"{e['id']}-{e.get('take', 0)}")
    cam = e.get("camera") or rnd.choice(CAMERAS)
    return rnd.choice(SCENES), f"full-body {cam}" if "full-body" not in cam else cam


def image_prompt(e: dict) -> str:
    # Grok Imagine (Quality mode) frames close-ups unless the shot distance is spelled out first (tested 2026-12-04).
    scene, cam = setting(e)
    return (f"Full-length photorealistic vertical 9:16 photo taken from about three meters away, camera at chest "
            f"height, {cam}. {LOOK[0].upper() + LOOK[1:]}, stands centered on a yoga mat in {scene}, in the starting "
            f"position of a {e['move'].lower()}, face toward the camera with a relaxed natural smile. Her whole body "
            "from head to feet fills the middle of the frame, centered with space on both sides and empty wall in "
            "the top quarter above her head. Natural documentary fitness photo, realistic proportions, realistic "
            "hands and feet, no props, no text, no logos.")


def video_prompt(e: dict, k: str) -> str:
    ep = ep_of(e)
    _, cam = setting(e)
    if k == "a":
        action = (f"She does ONE slow {ep.move.lower()} the common WRONG way, clearly exaggerated so the mistake is "
                  f"obvious at a glance: {ep.mistake}. She holds the wrong position for two seconds, then comes back up, "
                  f"looks into the camera and says, calm and a little teasing: \"{ep.hook}\"")
    else:
        action = (f"She does ONE slow, controlled {ep.move.lower()} with perfect form, clearly different from the "
                  f"common mistake: {ep.fix}. She holds the correct position for two seconds, then comes back up, looks "
                  f"into the camera and says, calm and confident with a small smile: \"{ep.cue}\"")
    return (f"Static camera, {cam}, she stays centered and her whole body stays in frame the entire time, hair stays light ash-blonde the whole time. {action} Natural realistic human "
            "motion and anatomy, steady breathing, no sudden moves, no camera cuts. She speaks clear American "
            "English in a warm, relaxed voice. No music, just her voice and very quiet room sound.")


def _exists(name: str) -> bool:
    try:
        return requests.head(RAW + name + ".mp4", timeout=20, allow_redirects=True).status_code == 200
    except requests.RequestException:
        return False


def _fetch(name: str, work: str) -> str | None:
    try:
        r = requests.get(RAW + name + ".mp4", timeout=120)
    except requests.RequestException:
        return None
    if r.status_code != 200 or len(r.content) < 100_000:
        return None
    out = os.path.join(work, name + ".mp4")
    with open(out, "wb") as f:
        f.write(r.content)
    return out


def write_jobs(cfg: dict, data: dict) -> list[dict]:
    """state/angel-jobs.json: the episodes whose grok.com clips still have to be made (one picture, two videos)."""
    jobs = []
    for e in data["queue"][:cfg.get("clips_ahead", 3)]:
        need = [k for k in ("a", "b") if not _exists(clip_name(e, k))]
        if not need:
            continue
        jobs.append({
            "episode_id": e["id"], "move": e["move"],
            "image_prompt": image_prompt(e),
            "note": "Make ONE picture from image_prompt, then make each clip below from that same picture "
                    "(image to video). Re-roll a clip if her face changes, limbs warp, or she doesn't say the line.",
            "clips": [{"part": k, "name": clip_name(e, k), "download_as": f"rica-{clip_name(e, k)}.mp4",
                       "line": ep_of(e).hook if k == "a" else ep_of(e).cue, "prompt": video_prompt(e, k)}
                      for k in need],
        })
    with open(os.path.join(ROOT, "state", "angel-jobs.json"), "w") as f:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "jobs": jobs},
                  f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{sum(len(j['clips']) for j in jobs)} Angel clips still to make (state/angel-jobs.json)")
    return jobs


# ---------- audio helpers ----------

_MODEL = None


def transcribe(path: str) -> list[tuple[float, float, str]]:
    global _MODEL
    from faster_whisper import WhisperModel
    if _MODEL is None:
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _MODEL.transcribe(path, language="en", word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]


def says(path: str, line: str) -> tuple[bool, float, list]:
    words = transcribe(path)
    heard, want = _norm(" ".join(w for _, _, w in words)), _norm(line)
    ratio = difflib.SequenceMatcher(None, heard, want).ratio() if heard and want else 0.0
    return ratio >= 0.7, ratio, words


def probe(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def has_audio(path: str) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return bool(out)


def times_for(script: str, heard: list, t0: float, t1: float) -> list[tuple[float, float, str]]:
    toks = script.split()
    inside = [w for w in heard if w[0] >= t0 - 0.05 and w[1] <= t1 + 0.3]
    if inside and abs(len(inside) - len(toks)) <= 1:
        return [(inside[min(i, len(inside) - 1)][0], inside[min(i, len(inside) - 1)][1], t) for i, t in enumerate(toks)]
    a = inside[0][0] if inside else t0
    b = inside[-1][1] if inside else t1
    step = (b - a) / max(1, len(toks))
    return [(a + i * step, a + (i + 1) * step, t) for i, t in enumerate(toks)]


def loudnorm_linear(src: str) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        return "loudnorm=I=-14:TP=-1.5:LRA=11"
    j = json.loads(m.group(0))
    return (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
            f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")


def audio_check(path: str, spoken: list[str]) -> list[str]:
    """Block a Short whose sound is broken: track must decode for the whole video, not be silent or clipped,
    and Angel's lines must be heard (Whisper vs the script)."""
    import numpy as np
    errs = []
    vdur = probe(path)
    r = subprocess.run(["ffmpeg", "-v", "warning", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-f", "s16le", "-"], capture_output=True)
    audio = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    if r.returncode != 0 or not len(audio):
        return ["audio track missing or won't decode"]
    if abs(len(audio) / 16000 - vdur) > 0.4:
        errs.append("audio and video lengths differ (broken audio timestamps)")
    if float(np.sqrt((audio ** 2).mean())) < 0.01:
        errs.append("audio is nearly silent")
    if float((np.abs(audio) > 0.98).mean()) > 0.002:
        errs.append("audio clips/distorts")
    tmp = path + ".check.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", tmp], check=True)
    heard = set(_norm(" ".join(w for _, _, w in transcribe(tmp))))
    os.remove(tmp)
    want = set(_norm(" ".join(spoken)))
    hit = len(want & heard) / max(1, len(want))
    print(f"audio check: heard {hit:.0%} of Angel's words")
    if hit < 0.7:
        errs.append(f"only {hit:.0%} of Angel's spoken words can be heard clearly")
    return errs


# ---------- render ----------

class NotReady(Exception):
    def __init__(self, missing: list[str], retake: list[str]):
        super().__init__(f"missing {missing}, retake {retake}")
        self.missing, self.retake = missing, retake


def _ts(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _esc(s: str) -> str:
    s = "".join(ch for ch in s if ord(ch) < 0x2000)
    return s.replace("\\", "").replace("{", "(").replace("}", ")").strip()


def _wrap_lines(text: str, width: int) -> str:
    """Wrap into as few lines as fit `width` characters, with the words spread evenly (no one-word orphan)."""
    words = text.split()
    n_lines = max(1, -(-len(text) // width))
    while True:
        target = len(text) / n_lines
        lines, cur = [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > target + 3 and len(lines) < n_lines - 1:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        if max(len(x) for x in lines) <= width or n_lines >= len(words):
            return "\\N".join(lines)
        n_lines += 1


def build_ass(path: str, segs: list[dict], ep_no: int, ep: Episode, dur: float) -> str:
    # Safe area for 1080x1920 (matches autoclip.visual_qa's red zones): x 100-900 (right rail x>900 from y 940),
    # y 220-1380. Hook/fix banner sits high (y 250+), captions low (y 1320, below her face in standing moves).
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        f"Style: Word,Montserrat Black,62,{WHITE},{WHITE},&H50101010,&H50101010,-1,0,0,0,100,100,0,0,3,14,0,5,0,0,0,1",
        f"Style: Banner,Montserrat Black,66,{WHITE},{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        f"Style: Fix,Montserrat Black,58,{WHITE},{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    a, b = segs
    # Two clean overlays only (Mochi hates clutter): the hook during the mistake, the fix during the fix.
    # Both sit in the top band (y 250+) in a dark box so they stay readable over any background; the
    # generated picture leaves space above her head for them.
    def panel(t0: float, t1: float, text: str, style: str, size: int, accent: str = "") -> list[str]:
        """One even-width dark panel (drawn shape) with centered text on top: no ragged per-line boxes."""
        n = text.count("\\N") + 1
        h = int(n * size * 1.18 + 34)
        box = (f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an7\\pos(140,226)\\bord0\\shad0"
               f"\\1c&H141414&\\1a&H38&\\p1}}m 0 0 l 800 0 l 800 {h} l 0 {h}{{\\p0}}")
        bar = (f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an7\\pos(140,226)\\bord0\\shad0"
               f"\\1c{accent or '&HB469FF&'}\\p1}}m 0 0 l 10 0 l 10 {h} l 0 {h}{{\\p0}}")
        txt = (f"Dialogue: 2,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an8\\pos(545,{226 + 17})\\fad(120,0)}}{text}")
        return [box, bar, txt]

    ev = panel(0, a["dur"], _wrap_lines(_esc(ep.on_screen_hook.upper()), 20), "Banner", 66)
    ev += panel(b["start"], dur, "{\\c&H50E070&}THE FIX{\\c&HFFFFFF&}\\N" + _wrap_lines(_esc(ep.fix_text.upper()), 22),
                "Fix", 58, accent="&H50E070&")
    for s in segs:
        words = s["words"]
        # short phrases (max 3 words / 16 characters) read better than single flashing words
        groups, cur = [], []
        for x, y, w in words:
            if cur and (len(cur) == 3 or cur[-1][2].rstrip()[-1:] in ".?!,"
                        or len(" ".join(c[2] for c in cur + [(x, y, w)])) > 16):
                groups.append(cur)
                cur = []
            cur.append((x, y, w))
        if cur:
            groups.append(cur)
        merged = []
        for g in groups:      # fold a lone trailing word ("TOE.", "LATER.") into the phrase before it
            if merged and len(g) == 1 and len(merged[-1]) < 4 and \
                    len(" ".join(c[2] for c in merged[-1] + g)) <= 22:
                merged[-1] = merged[-1] + g
            else:
                merged.append(g)
        groups = merged
        for gi, g in enumerate(groups):
            nxt = groups[gi + 1][0][0] if gi + 1 < len(groups) else g[-1][1] + 0.5
            st, en = s["start"] + g[0][0], s["start"] + min(max(g[-1][1], nxt), s["dur"])
            txt = " ".join(_esc(w).upper() for _, _, w in g)
            ev.append(f"Dialogue: 1,{_ts(st)},{_ts(en)},Word,,0,0,0,,"
                      f"{{\\pos(540,1300)\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    with open(path, "w") as f:
        f.write("\n".join(head + ev) + "\n")
    return path


def make(cfg: dict, e: dict, ep_no: int, work: str, out: str) -> dict:
    ep = ep_of(e)
    got, missing, retake = {}, [], []
    for k, line in (("a", ep.hook), ("b", ep.cue)):
        path = _fetch(clip_name(e, k), work)
        if not path:
            missing.append(k)
            continue
        if not has_audio(path):
            print(f"clip {k}: no sound -> retake")
            retake.append(k)
            continue
        ok, ratio, heard = says(path, line)
        print(f"clip {k}: {clip_name(e, k)} says the line {ratio:.0%}" + ("" if ok else " -> retake"))
        if not ok:
            retake.append(k)
            continue
        got[k] = (path, line, heard)
    if missing or retake:
        raise NotReady(missing, retake)

    segs, t = [], 0.0
    for k in ("a", "b"):
        path, line, heard = got[k]
        clen = probe(path)
        speech0 = heard[0][0] if heard else 0.0
        speech1 = heard[-1][1] if heard else clen
        if k == "a":
            # keep the demonstration before the line (that's the mistake), end just after she finishes speaking
            t0 = max(0.0, min(speech0 - 3.5, clen - 9.0))
            t1 = min(clen, speech1 + 0.6)
        else:
            t0 = max(0.0, min(speech0 - 4.0, clen - 10.0))
            t1 = min(clen, speech1 + 0.9)
        words = [(x - t0, y - t0, w) for x, y, w in times_for(line, heard, t0, t1)]
        segs.append({"clip": path, "ss": t0, "dur": t1 - t0, "start": t, "words": words, "text": line})
        t += t1 - t0
    dur = t

    files = []
    for i, s in enumerate(segs):
        seg = os.path.join(work, f"s{i}.mkv")
        fw, fh = int(W * FG_SCALE) // 2 * 2, int(H * FG_SCALE) // 2 * 2
        fc = (f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,"
              "eq=brightness=-0.10:saturation=0.9,setsar=1[bg];"
              f"[b]scale={fw}:{fh}:force_original_aspect_ratio=increase:flags=lanczos,crop={fw}:{fh},"
              "unsharp=5:5:0.4,setsar=1[fg];"
              f"[bg][fg]overlay=(W-w)/2:{FG_Y}:shortest=1[v]")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s['ss']:.3f}", "-i", s["clip"],
                        "-t", f"{s['dur']:.3f}", "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                        "-af", "apad", "-t", f"{s['dur']:.3f}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", seg], check=True)
        files.append(seg)
    joined = os.path.join(work, "joined.mkv")
    # concat FILTER (not -c copy): keeps one continuous audio track (Sonia's garbled-sound lesson, Dec 3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", files[0], "-i", files[1], "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", joined], check=True)
    ass = build_ass(os.path.join(work, "words.ass"), segs, ep_no, ep, dur).replace("\\", "/").replace(":", "\\:")
    afilt = "highpass=f=70," + loudnorm_linear(joined)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined,
                    "-filter_complex", f"[0:v]ass='{ass}'[vout];[0:a]{afilt}[aout]",
                    "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart",
                    out], check=True)
    return {"duration": round(dur, 1), "said": [s["text"] for s in segs]}


REVIEW_RULES = (
    "This is a fitness form-tip Short hosted by Angel, an AI-generated coach (blonde messy bun, pink sports top, "
    "black leggings). Also block it if:\n"
    "- her face, hands, feet or limbs warp, melt, merge, duplicate or bend impossibly in any frame\n"
    "- her face or outfit clearly changes between the first and second half\n"
    "- the move shown doesn't match the topic, or the 'fix' half doesn't look like better form than the first half\n"
    "- the camera framing is suggestive or lingers on her body instead of showing the whole movement\n"
    "- the top panel or the captions overlap each other or cover her face\n"
    "Score 9-10 only if it looks like a real, polished fitness creator's Short."
)


def review(cfg: dict, path: str, e: dict) -> tuple[bool, str]:
    from autoclip.visual_qa import review as vqa
    ep = ep_of(e)
    ctx = (f"Topic: {ep.move}. First half shows the common mistake ({ep.mistake}) with the banner "
           f"'{ep.on_screen_hook}'; second half shows the fix ({ep.fix}) with the text '{ep.fix_text}'.")
    rep = ""
    for _ in range(2):
        ok, rep = vqa(path, kind="live-action fitness tip with an AI-generated presenter", context=ctx,
                      model=cfg.get("review_model", "claude-opus-5-5"), extra_rules=REVIEW_RULES,
                      min_score=int(cfg.get("min_score", 9)))
        if not rep.startswith(("reviewer error", "reviewer gave no verdict")):
            return ok, rep
    return False, rep


def describe(ep: Episode, ep_no: int) -> str:
    tags = " ".join("#" + "".join(ch for ch in t.title() if ch.isalnum()) for t in ep.tags[:3])
    return (f"{ep.on_screen_hook.capitalize()} {ep.description}\n\n"
            f"Form Check #{ep_no}: one common mistake and the fix, every day.\n"
            "Angel is an AI-generated coach. General fitness tips, not medical advice; move within a pain-free range.\n\n"
            f"#FormCheck #Mobility #Shorts {tags}")


# ---------- run ----------

def top_up(cfg: dict, data: dict, state_path: str) -> None:
    if len(data["queue"]) >= cfg.get("clips_ahead", 3) + 1:
        return
    used = data["done"] + [e["move"] for e in data["queue"]] + [e["move"] for e in data["rejected"]]
    eps = write_batch(cfg, used, cfg.get("episodes_per_batch", 8))
    for ep in eps:
        data["queue"].append({"id": data["next_id"], **ep.model_dump()})
        data["next_id"] += 1
        print(f"  + [{ep.body_area}] {ep.move}: {ep.hook}")
    save_state(state_path, data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.angel.yaml")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--jobs", action="store_true", help="only top up the queue and list the clips to make")
    ap.add_argument("--no-check", action="store_true", help="dry runs only: skip the reviewer")
    a = ap.parse_args()
    with open(os.path.join(ROOT, a.config)) as f:
        cfg = yaml.safe_load(f)
    state_path = os.path.join(ROOT, cfg["state_file"])
    data = load_state(state_path)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    upload = not a.dry_run
    if a.jobs:
        top_up(cfg, data, state_path)
        write_jobs(cfg, data)
        return 0
    if upload and not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        print("Angel's channel is not connected yet (secret YOUTUBE_REFRESH_TOKEN_ANGEL missing); skipping")
        return 0

    ep_no = cfg.get("start_episode", 14) + len(data["posted"])
    posted = False
    # Try every ready episode in the look-ahead window until one passes all checks (Mochi's rule: a rejection
    # means re-make and re-review, never an empty slot when something good is ready).
    for idx in range(min(len(data["queue"]), cfg.get("clips_ahead", 3))):
        e = data["queue"][idx]
        work = tempfile.mkdtemp(prefix="angel-")
        out = os.path.join(ROOT, "out", f"angel-{e['id']:03d}-t{e.get('take', 0)}.mp4")
        try:
            info = make(cfg, e, ep_no, work, out)
        except NotReady as nr:
            print(f"not ready: #{e['id']} {e['move']} ({nr})")
            if nr.retake:
                e["take"] = e.get("take", 0) + 1     # new clip names -> the clip maker re-makes them
            continue
        print(f"made {out} ({info['duration']}s): {e['move']}")
        problems = audio_check(out, info["said"])
        if problems:
            ok, rep = False, "audio: " + "; ".join(problems)
        elif a.no_check and a.dry_run:
            ok, rep = True, "review skipped (dry run)"
        else:
            ok, rep = review(cfg, out, e)
        print(("PASS " if ok else "REJECT ") + rep)
        if not ok:
            e.setdefault("qa", []).append({"take": e.get("take", 0), "report": rep[:600],
                                           "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
            os.replace(out, out.replace(".mp4", "-rejected.mp4"))
            if len(e["qa"]) >= cfg.get("max_qa_fails", 3):
                print(f"retiring #{e['id']} {e['move']} after {len(e['qa'])} rejections")
                data["rejected"].append(e)
                data["queue"][idx] = None
            else:
                e["take"] = e.get("take", 0) + 1     # re-make both clips with a fresh setting, review again later
            continue
        if not upload:
            print("dry run: not uploading")
            posted = True
            break
        from autoclip import youtube
        ep = ep_of(e)
        title = f"{ep.title.strip()[:55]} | Form Check"
        try:
            vid = youtube.upload(out, title, describe(ep, ep_no), cfg["youtube"]["base_tags"] + ep.tags,
                                 cfg["youtube"], synthetic_label=cfg.get("synthetic_label", True))
        except youtube.UploadLimitReached:
            print("YouTube daily upload limit reached; this episode waits for the next slot")
            break
        print(f"uploaded https://youtube.com/shorts/{vid}")
        data["queue"][idx] = None
        data["done"].append(e["move"])
        data["posted"].append({"video_id": vid, "episode": ep_no, "id": e["id"], "title": title, "move": e["move"],
                               "body_area": e["body_area"], "hook": e["hook"], "take": e.get("take", 0),
                               "review": rep[:300], "duration": info["duration"],
                               "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        posted = True
        break
    data["queue"] = [e for e in data["queue"] if e]
    save_state(state_path, data)
    top_up(cfg, data, state_path)
    write_jobs(cfg, data)
    if not posted:
        print("::warning::no Angel Short passed this slot; fresh clips are listed in state/angel-jobs.json "
              "and the next slot tries again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
