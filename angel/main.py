"""Angel Reyes "Form Check" Shorts: one common form mistake and its fix, shown and said by Angel (AI coach).

Taken over from the Grok "Media Assembler" bot on 2026-12-03 (it burned Grok tokens re-reading 18k characters
of instructions every day and a second Grok automation spammed reposts). Lean version:

  episode = one curated topic (TOPICS: a mistake a still picture can show unmistakably) and 2 grok.com clips,
          each made from its own picture in one setting (Mochi's Grok plan in Brave on VM 141):
    a  "mistake": picture of the wrong pose, she holds it and says the hook          (her own voice)
    b  "fix":     picture of the right pose, she holds it and says the cue + CTA     (her own voice)
  layout  the clip as a rounded card inside the Shorts safe area, one text panel above her head: the hook
          during (a), "THE FIX" + fix text during (b). No captions over her body.
  checks  every clip must say its line (Whisper), the finished Short's audio must decode and be heard,
          then the visual reviewer (autoclip.visual_qa) must score it 9/10 or more.
  reject  the episode's clips are marked for a re-take (new grok.com clips get made) and the next ready
          episode is tried in the same run, so a slot only goes empty if nothing ready passes.

Clip files: Downloads/rica-<name>.mp4 on VM 141 -> uploader -> ricotrader/clips/<name>.mp4 on the clips branch
(same route as Sonia). state/angel-jobs.json lists the clips still needed, with the image and video prompts.

  python -m angel.main --jobs           # top up the episode queue and write state/angel-jobs.json
  python -m angel.main --dry-run        # make the next Short into out/ without uploading
"""
from autoclip.usage import log_usage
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
from autoclip.caching import cached_system

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CLIP_BRANCH = "claude/project-thread-c75y3q"
RAW = "https://raw.githubusercontent.com/mochimosh101/leonida-clips/" + CLIP_BRANCH + "/ricotrader/clips/"
PINK = "&H00B469FF"     # Angel's brand pink (#FF69B4) in ASS BGR
WHITE = "&H00FFFFFF"
# Layout (2026-12-04, four reviewer rounds): full-bleed put her head under the top UI and her feet under the title
# block; 85% still hid her feet and the captions crossed her hips. Now the clip is a 776 px wide rounded card,
# placed so a standing full-body shot (head ~20%, feet ~85% of the frame) lands inside y 430-1350,
# over a blurred copy of itself. One text panel only, in the empty space above her head; no captions over her body.
PANEL_Y = 236

# Locked look (kept from the old series so the channel stays recognisable; outfit made plainer on purpose:
# full-length leggings, no "short shorts", nothing that reads as suggestive).
LOOK = ("a friendly yoga and mobility coach, woman in her late 20s, light ash-blonde hair in a high messy bun, light freckles, "
        "golden-brown eyes, natural skin with a light healthy glow, a loose-fitting pink crew-neck long-sleeve athletic top "
        "and full-length black yoga leggings, plain white sneakers")
SCENES = [
    "a bright modern gym with wooden floors and big windows, morning light",
    "a calm yoga studio with plants, mats rolled along the wall, soft daylight",
    "a home living-room corner with a yoga mat, a sofa and warm lamp light",
    "an outdoor wooden deck with trees behind, soft golden-hour light",
    "a rooftop terrace with a city skyline, overcast soft light",
    "a minimalist white studio with a large window and a single plant",
    "a park lawn on a yoga mat, trees and a path in the background, morning",
]
CAMERAS = ["full-body front view", "full-body side view", "three-quarter view from slightly low",
           "full-body front view, slightly further back", "three-quarter view from the side"]


# ---------- topics ----------
# Curated (2026-12-04): Grok video can't reliably ACT OUT a subtle mistake (four lunge/knee takes looked the same as
# the fix). Each topic is a pose a still picture can show unmistakably, from the angle that shows it best. Each clip
# starts from its own picture (a = wrong pose, b = right pose), so the contrast is baked in before the video starts.
# No bent-over side views (the reviewer called them suggestive): upright poses, front or three-quarter front.
TOPICS = [
    {"key": "squat-heels-up", "move": "Bodyweight squat", "body_area": "ankles", "camera": "three-quarter front view",
     "wrong": "in a half squat with both heels lifted high off the floor, balancing on her toes, knees pushed far forward past her toes, chest dropping forward",
     "right": "in a half squat with both heels flat on the floor, hips sitting back like onto a chair, chest up, arms reaching forward"},
    {"key": "posture-tech-neck", "closeup": True, "guide": "ear-shoulder", "sub": "CHIN TUCKED · CHEST OPEN", "move": "Standing posture", "body_area": "neck", "camera": "side view",
     "wrong": "standing slouched with rounded shoulders, upper back hunched and her head and chin jutting far forward in front of her shoulders",
     "right": "standing tall with her ears stacked over her shoulders, chin gently tucked, chest open, shoulders relaxed down"},
    {"key": "overhead-rib-flare", "move": "Overhead reach", "body_area": "core", "camera": "side view",
     "wrong": "standing with both arms straight overhead and her lower back strongly arched, ribs flared and belly pushed forward",
     "right": "standing with both arms straight overhead, ribs down, belly braced, body in one straight vertical line"},
    {"key": "lunge-lean", "move": "Forward lunge", "body_area": "knees", "camera": "three-quarter front view",
     "wrong": "in a deep forward lunge with her torso collapsed far forward over the front thigh and her front heel lifted off the floor",
     "right": "in a forward lunge with her torso upright, front shin vertical, front foot flat, back knee hovering just above the floor"},
    {"key": "chair-knees-forward", "move": "Chair pose", "body_area": "knees", "camera": "three-quarter front view",
     "wrong": "in chair pose with her knees pushed far forward past her toes, heels lifted, lower back arched, arms overhead",
     "right": "in chair pose with her hips sitting far back, weight in her heels, knees behind her toes, arms reaching up in line with her torso"},
    {"key": "quad-stretch-knee-out", "move": "Standing quad stretch", "body_area": "hips", "camera": "front view",
     "wrong": "standing on one leg holding her other foot behind her, with the bent knee flared far out to the side and her hips twisted",
     "right": "standing on one leg holding her other foot behind her, both knees side by side pointing straight down, hips square, standing tall"},
        {"key": "arms-up-shrug", "move": "Shoulder overhead reach", "body_area": "shoulders", "camera": "front view",
     "wrong": "standing with both arms overhead and her shoulders shrugged high up to her ears, neck disappearing",
     "right": "standing with both arms overhead, shoulders pulled down away from her ears, long neck"},
    {"key": "hip-flexor-arch", "move": "Kneeling hip flexor stretch", "body_area": "hips", "camera": "side view",
     "wrong": "in a kneeling lunge stretch with her lower back strongly arched, belly pushed forward and chest leaning back",
     "right": "in a kneeling lunge stretch with her torso tall and upright, tailbone tucked, ribs down, hands on her front knee"},
    {"key": "squat-knees-cave", "move": "Wide squat", "body_area": "knees", "camera": "front view",
     "wrong": "in a wide squat with both knees collapsed inward toward each other, knock-kneed, feet rolling in",
     "right": "in a wide squat with both knees pushed out in line with her toes, toes turned out, chest tall"},
    {"key": "tree-hip-out", "move": "Tree pose", "body_area": "hips", "camera": "front view",
     "wrong": "in tree pose with her foot pressed against the side of her knee and her standing hip jutting far out to the side, body leaning",
     "right": "in tree pose with her foot on her inner thigh, hips level, body tall and centered, hands at her chest"},
    {"key": "side-lunge-cave", "move": "Side lunge", "body_area": "knees", "camera": "front view",
     "wrong": "in a side lunge with the bent knee caving inward past her foot and her chest collapsed down toward the floor",
     "right": "in a side lunge with the bent knee right over her toes, hips sitting back, chest up, other leg straight"},
    {"key": "calf-raise-roll", "move": "Calf raise", "body_area": "ankles", "camera": "front view",
     "wrong": "up on her toes with both ankles rolled outward, weight on the outer edge of her feet, wobbling",
     "right": "up on her toes with both ankles straight, weight over her big toes, heels lifted evenly"},
    {"key": "standing-side-bend", "move": "Standing side bend", "body_area": "upper back", "camera": "front view",
     "wrong": "in a standing side bend with one arm overhead, her hips pushed far out to one side and her torso twisting forward",
     "right": "in a standing side bend with one arm overhead, hips centered over her feet, chest facing forward, a clean long curve"},
]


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
    on_screen_hook: str = Field(description="Big banner text while she shows the mistake: MAX 20 characters, a visible-fault "
                                            "question or claim, e.g. 'KNEES CAVING IN?'")
    hook: str = Field(description="What she SAYS in clip a, 5 to 9 words, calm and slightly teasing, curiosity plus a form "
                                  "cue, starts mid-thought (no hello, no channel name). e.g. 'Knees caving on wide squats? Watch this.'")
    fix_text: str = Field(description="On-screen fix text during clip b, 2 to 5 words, MAX 22 characters, e.g. 'Push knees out'")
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
- You get the topics (move, the wrong pose and the right pose). Write one episode per topic, in the same order,
  and copy move, body_area, camera, mistake (= the wrong pose) and fix (= the right pose) from it. The hook,
  banner, fix text and cue must describe exactly that mistake and that fix.
- Safe, mainstream fitness advice only. No medical claims, no injury diagnosis, no weight loss promises.
- Lines must be easy to say out loud: short common words, no tongue twisters, no run of words starting with the
  same sound, no Roman numerals or digits (write "Warrior Two"). The voice model garbles tricky phrasing.
- Plain, friendly wording. No innuendo, no comments about bodies or looks, nothing suggestive.
- Rotate body areas; never repeat a move or a hook from the recent list."""


def write_batch(cfg: dict, topics: list[dict], recent_hooks: list[str]) -> list[tuple[dict, Episode]]:
    import anthropic
    listing = "\n".join(f"{i + 1}. move: {t['move']} | body_area: {t['body_area']} | camera: {t['camera']} | "
                         f"wrong: {t['wrong']} | right: {t['right']}" for i, t in enumerate(topics))
    prompt = (f"Write {len(topics)} episodes, one per topic below, in order.\n{listing}\n\n"
              f"Recent hooks (don't reuse): {'; '.join(recent_hooks[-40:]) or 'none'}.")
    resp = anthropic.Anthropic().messages.parse(
        model=cfg["writer_model"], max_tokens=12000, output_config={"effort": "medium"},
        system=cached_system(SYSTEM), messages=[{"role": "user", "content": prompt}], output_format=Batch)
    log_usage(resp, "angel.main.write_batch")
    eps = resp.parsed_output.episodes if resp.parsed_output else []
    out = []
    for t, e in zip(topics, eps):
        e.move, e.body_area, e.camera, e.mistake, e.fix = t["move"], t["body_area"], t["camera"], t["wrong"], t["right"]
        if len(e.on_screen_hook) <= 22 and len(e.fix_text) <= 24 and 3 <= len(e.hook.split()) <= 11 \
                and len(e.cue.split()) <= 18:
            out.append((t, e))
    return out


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

_NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
        "8": "eight", "9": "nine", "10": "ten", "ii": "two", "iii": "three"}


def _norm(s: str) -> list[str]:
    # Whisper writes "warrior 2" / "Warrior II" for "warrior two": compare numbers as words
    return [_NUM.get(w, w) for w in re.findall(r"[a-z0-9']+", s.lower())]


def slug(text: str) -> str:
    # raw words (not _norm: clip names must not change when the number-word mapping does)
    return "-".join(re.findall(r"[a-z0-9']+", text.replace("'", "").lower()))[:32].strip("-")


def clip_name(e: dict, k: str) -> str:
    # one part can be re-made on its own (e.g. a garbled line) without renaming and re-making the rest
    take = e.get("takes", {}).get(k, e.get("take", 0))
    return f"angel-{e['id']:03d}-{slug(e['move'])}-{k}" + (f"-r{take}" if take else "")


def setting(e: dict) -> tuple[str, str]:
    rnd = random.Random(f"{e['id']}-{e.get('take', 0)}")
    cam = e.get("camera") or rnd.choice(CAMERAS)
    return rnd.choice(SCENES), f"full-body {cam}" if "full-body" not in cam else cam


# Parts of an episode (Dec 4 format, after Grok video kept drifting out of held poses):
#   wrong  (jpg) full-length picture of the mistake            -> shown still, slow push-in, "THE MISTAKE"
#   right  (jpg) edit of the wrong picture: same woman/room, correct form   -> shown still under her cue
#   talk   (jpg, clip maker only) edit of the wrong picture: same woman, medium shot facing the camera
#   a, b   (mp4) talking-head videos made from the talk picture: a says the hook, b says the cue + CTA
# Dec 4: fix-only (Mochi picked it): Grok can't draw a clear "wrong" pose, every before/after scored 4-6/10
PARTS = {"a": "mp4", "b": "mp4", "right": "jpg"}


def image_prompt(e: dict, k: str) -> str:
    """Grok draws textbook poses well but not 'wrong' ones (Warrior II test, Dec 4), so the base picture is the
    CORRECT form and the mistake and the talking shot are edits of it (same woman, room and framing)."""
    if k == "wrong":
        return (f"Keep everything exactly the same: the same woman, face, hair, outfit, room, lighting, camera, "
                f"framing, and her feet stay exactly where they are. Change only what's needed to show this common "
                f"mistake, clearly visible but still obviously the same {e['move']}, just done sloppily: "
                f"{e['mistake']}.")
    closeup = any(t["key"] == e.get("topic") and t.get("closeup") for t in TOPICS)
    if k == "right" and closeup:
        # head/neck topics read better waist-up (full-length posture shots were too small to judge, reviewer Dec 4):
        # made as an edit of the TALK picture, so the order is talk -> right -> wrong
        return ("Keep the same woman, face, hair, outfit, place, lighting, camera distance and framing from the "
                "waist up. Change only her orientation: she turns 90 degrees to stand in exact side profile facing "
                f"the right edge of the picture, looking straight ahead, {e['fix']}, arms by her sides.")
    if k == "talk" and closeup:
        scene, _ = setting(e)
        return (f"Photorealistic vertical 9:16 medium shot from the waist up, camera at chest height about two meters "
                f"away. {LOOK[0].upper() + LOOK[1:]}, standing relaxed in {scene}, arms down, facing the camera with "
                "a friendly natural expression, her head in the upper-middle of the picture with plain background "
                "above her bun. Natural documentary photo, no text, no logos.")
    if k == "talk":
        return ("Keep the same woman, face, hair, outfit, room and lighting. Zoom the camera in: a closer medium shot "
                "framed from her waist up, she stands relaxed with her arms down facing the camera with a friendly "
                "natural expression, her face and shoulders large and sharp, her head in the upper-middle of the "
                "picture with some plain wall above her bun.")
    # Grok Imagine (Quality mode) frames close-ups unless the shot distance is spelled out first (tested 2026-12-04).
    scene, cam = setting(e)
    return (f"Wide full-length photorealistic vertical 9:16 photo taken from about five meters away, camera at hip "
            f"height, {cam}. {LOOK[0].upper() + LOOK[1:]}, on a yoga mat in {scene}, doing a {e['move']} with "
            f"textbook correct form: {e['fix']}. She is small in the frame: her whole body takes up only the middle "
            "half of the picture height and the middle 70% of its width, with plain empty background above her "
            "head and open floor in front of her feet. Modest, natural documentary fitness photo, realistic "
            "proportions, realistic hands and feet, no props, no text, no logos.")


def video_prompt(e: dict, k: str) -> str:
    ep = ep_of(e)
    line, tone = (ep.hook, "calm and a little teasing, like sharing a secret") if k == "a" else \
        (ep.cue, "warm and confident, with a small smile at the end")
    return ("Static camera, medium shot, she stays centered in frame the whole time, hair stays light ash-blonde. "
            "She looks into the camera with small natural head movements and normal blinking, then says, "
            f"{tone}: \"{line}\" Natural realistic face and lip sync, no exaggerated expressions, no big "
            "gestures, no camera cuts. She speaks clear American English in a warm, relaxed voice. No music, just "
            "her voice and very quiet room sound.")


API = "https://api.github.com/repos/mochimosh101/leonida-clips/contents/ricotrader/clips/"


def _get(name: str, head: bool = False, ext: str = "mp4") -> requests.Response | None:
    """raw.githubusercontent.com first; the GitHub API (workflow token) if raw refuses or rate-limits the runner."""
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    tries = [(f"{RAW}{name}.{ext}", {})]
    if tok:
        tries.append((f"{API}{name}.{ext}?ref={CLIP_BRANCH}",
                      {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github.raw"}))
    for url, hdr in tries:
        for _ in range(2):
            try:
                r = (requests.head if head else requests.get)(url, headers=hdr, timeout=120, allow_redirects=True)
            except requests.RequestException:
                continue
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                break
    return None


def _exists(name: str, ext: str = "mp4") -> bool:
    return _get(name, head=True, ext=ext) is not None


def _fetch(name: str, work: str, ext: str = "mp4") -> str | None:
    r = _get(name, ext=ext)
    if r is None or len(r.content) < (100_000 if ext == "mp4" else 20_000):
        return None
    out = os.path.join(work, f"{name}.{ext}")
    with open(out, "wb") as f:
        f.write(r.content)
    return out


def write_jobs(cfg: dict, data: dict) -> list[dict]:
    """state/angel-jobs.json: the episodes whose pictures / talking clips still have to be made on grok.com."""
    jobs = []
    out_path = os.path.join(ROOT, "state", "angel-jobs.json")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # Dec 5 (Mochi: stop wasting Grok): nothing can post until the channel is connected, so don't make new clips.
    if os.environ.get("GITHUB_ACTIONS") and not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        with open(out_path, "w") as f:
            json.dump({"updated": stamp, "hold": "Angel's YouTube channel is not connected yet: make no Grok clips",
                       "jobs": []}, f, indent=2)
        print("holding clip jobs: channel not connected")
        return []
    for e in data["queue"][:cfg.get("clips_ahead", 3)]:
        need = [k for k, ext in PARTS.items() if not _exists(clip_name(e, k), ext)]
        if not need:
            continue
        ep = ep_of(e)
        jobs.append({
            "episode_id": e["id"], "move": e["move"], "need": need,
            "steps": [
                "VM 141 Brave only (deviceId 91e9a14a...). grok.com/imagine, Image mode (Quality, 9:16): make the "
                "RIGHT picture from pictures.right and open the one with the clearest correct form, whole body in "
                "frame, arms and feet well inside the picture edges. Generate at most twice: if no picture fits, "
                "leave it for the next run.",
                "On the RIGHT picture's page type pictures.talk in 'Describe your edit' -> the TALK picture (for "
                "close-up topics follow 'order' instead: TALK first, RIGHT as an edit of it).",
                "Open the TALK picture at /imagine/post/<id>?scope=asset, click the edit box, click the video icon "
                "(720p, 6s for clip a: the hook is short), type clips.a.prompt, Enter, wait ~25 s; then the same from "
                "the TALK picture with clips.b.prompt at 10s.",
                "Save each file as its download_as from a FRESH tab (Brave allows one script download per tab): open "
                "the post URL in a new tab, fetch the <video> src (generated_video.mp4) or the full-size <img> src, "
                "click an <a download> link, close the tab. The VM uploader pushes it to the clips branch in ~1 min.",
                "Re-roll anything where her face changes, limbs warp, the pose is wrong, or she doesn't say the line. "
                "A re-roll can't reuse a name already sent (the VM uploader skips it): leave it for the next take.",
            ],
            "pictures": {k: image_prompt(e, k) for k in ("right", "talk")},
            "order": "talk, then right (edit of talk), then wrong (edit of right)"
                     if any(t["key"] == e.get("topic") and t.get("closeup") for t in TOPICS)
                     else "right, then talk (edit of right)",
            "downloads": {k: f"rica-{clip_name(e, k)}.{PARTS[k]}" for k in need},
            "clips": {k: {"line": ep.hook if k == "a" else ep.cue, "prompt": video_prompt(e, k)}
                      for k in ("a", "b") if k in need},
        })
    with open(out_path, "w") as f:
        json.dump({"updated": stamp, "jobs": jobs},
                  f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"{sum(len(j['need']) for j in jobs)} Angel files still to make (state/angel-jobs.json)")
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
    # share of her line that was heard, in order (SequenceMatcher.ratio() also punished extra words like an
    # "mm" or a breath Whisper wrote down, which failed good clips at 67%, Dec 4)
    m = difflib.SequenceMatcher(None, heard, want, autojunk=False)
    ratio = sum(b.size for b in m.get_matching_blocks()) / len(want) if heard and want else 0.0
    if len(heard) > 1.6 * len(want) + 2:      # she rambled or repeated the line
        ratio = min(ratio, 0.5)
    print(f"  heard: {' '.join(w for _, _, w in words)[:160]!r}")
    return ratio >= 0.75, ratio, words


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

# ---------- framing ----------
# Where is Angel in the clip? MediaPipe pose landmarks on a few frames give her box; the clip is then scaled and
# moved so her whole body lands inside the Shorts safe area under the text panel (head below y 430, feet above
# y 1395, x 105-975): full-bleed when it fits, otherwise a rounded card over a blurred copy. (Dec 4: fixed
# framings kept putting her feet under YouTube's title or her head under the panel.)
SAFE_TOP, SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT = 430, 1395, 105, 975
POSE_MODEL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
_POSE = None


def person_box(clip: str, ss: float, dur: float) -> tuple[float, float, float, float] | None:
    """Her box in 1080x1920 frame pixels (left, top, right, bottom), union over 4 frames, or None."""
    global _POSE
    try:
        import mediapipe as mp
        import numpy as np
        from mediapipe.tasks.python import BaseOptions, vision
        if _POSE is None:
            path = os.path.join(tempfile.gettempdir(), "pose_landmarker_lite.task")
            if not os.path.exists(path):
                with open(path, "wb") as f:
                    f.write(requests.get(POSE_MODEL, timeout=60).content)
            _POSE = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=path), running_mode=vision.RunningMode.IMAGE))
    except Exception as e:  # noqa: BLE001
        print(f"  pose model unavailable ({e}); using the default framing")
        return None
    boxes = []
    for f in (0.15, 0.4, 0.65, 0.9):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss + dur * f:.2f}", "-i", clip, "-frames:v", "1",
                              "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) != W * H * 3:
            continue
        res = _POSE.detect(mp.Image(image_format=mp.ImageFormat.SRGB,
                                    data=np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()))
        if not res.pose_landmarks:
            continue
        p = res.pose_landmarks[0]
        xs, ys = [q.x * W for q in p], [q.y * H for q in p]
        nose = (p[0].x * W, p[0].y * H)
        sh = ((p[11].x + p[12].x) / 2 * W, (p[11].y + p[12].y) / 2 * H)
        head = 1.6 * ((nose[0] - sh[0]) ** 2 + (nose[1] - sh[1]) ** 2) ** 0.5   # top of the bun above her face
        boxes.append((min(xs) - 40, min(ys) - head, max(xs) + 40, max(ys) + 25))
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def placement(clip: str, ss: float, dur: float, shrink: bool = False) -> tuple[float, int, int]:
    """(scale, x, y) for the clip (as a 1080x1920 frame) so her box sits inside the safe area. Always full-bleed
    (a card in one half and full-bleed in the other looked cheap and inconsistent, reviewer Dec 4): the clip may
    shift down to 200 px (top strip hides under YouTube's top bar) or up until 300 px of the bottom shows (under
    the title block); those strips get the blurred copy with a soft edge."""
    box = person_box(clip, ss, dur)
    if not box:
        return 1.0, 0, 0
    l, t, r, b = box
    zmax = max(1.0, min(1.3, (SAFE_BOTTOM - SAFE_TOP) / max(1, b - t), (SAFE_RIGHT - SAFE_LEFT) / max(1, r - l)))
    z = zmax
    while z >= 1.0:
        y_lo = max(SAFE_TOP - z * t, H - 300 - z * H)
        y_hi = min(SAFE_BOTTOM - z * b, 200)
        x_lo, x_hi = max(SAFE_LEFT - z * l, W - z * W), min(SAFE_RIGHT - z * r, 0)
        if y_lo <= y_hi and x_lo <= x_hi:
            x = min(max(W / 2 - z * (l + r) / 2, x_lo), x_hi)
            return z, int(x), int((y_lo + y_hi) / 2)
        z -= 0.02
    if shrink and b > H - 60:
        # a closer shot (she runs off the bottom of the picture): only her head and sides need to be clear
        z = max(0.6, min(1.0, (SAFE_RIGHT - SAFE_LEFT) / max(1, r - l) / 1.05))
        x = (SAFE_LEFT + SAFE_RIGHT) / 2 - z * (l + r) / 2
        if z >= 1.0:                    # full width: never leave a strip of the blurred copy at a side
            x = min(max(x, W - z * W), 0)
        return z, int(x), int(min(200, max(SAFE_TOP + 20 - z * t, H - z * H)))
    if shrink:
        # stills: scale the picture down until all of her (fingertips included) sits inside the safe area; the
        # blurred copy of the same picture fills around it with soft edges (Warrior II hands hit the side zones)
        z = max(0.6, min(1.0, (SAFE_BOTTOM - SAFE_TOP) / max(1, b - t), (SAFE_RIGHT - SAFE_LEFT) / max(1, r - l)) / 1.05)  # room for the 4% push-in
        x = (SAFE_LEFT + SAFE_RIGHT) / 2 - z * (l + r) / 2
        y = (SAFE_TOP + SAFE_BOTTOM) / 2 - z * (t + b) / 2
        return z, int(x), int(y)
    # can't fit everything: keep her head clear of the panel first, let her feet dip toward the title block
    z = 1.0
    y = min(max(SAFE_TOP - t, H - 300 - H), 200)
    return z, 0, int(y)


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


CAP_Y = 1300     # bottom of the caption box: 80 px clear of YouTube's title block (reviewer wanted more margin)


def _rrect(w: float, h: float, r: float) -> str:
    """ASS drawing of a rounded rectangle (premium-looking panels instead of plain boxes, reviewer Dec 4)."""
    k = r * 0.45
    return (f"m {r} 0 l {w - r} 0 b {w - k} 0 {w} {k} {w} {r} l {w} {h - r} b {w} {h - k} {w - k} {h} {w - r} {h} "
            f"l {r} {h} b {k} {h} 0 {h - k} 0 {h - r} l 0 {r} b 0 {k} {k} 0 {r} 0")


def build_ass(path: str, segs: list[dict], ep_no: int, ep: Episode, dur: float, caps: list | None = None,
              sub: str = "") -> str:
    caps = caps or []
    # Safe area for 1080x1920 (matches autoclip.visual_qa's red zones): x 100-980 (right rail x>900 from y 940),
    # y 220-1380. The panel sits at y 236-~380; her head starts around y 430.
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        f"Style: Banner,Montserrat Black,78,{WHITE},{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        f"Style: Fix,Montserrat Black,68,{WHITE},{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        f"Style: Cap,Montserrat Black,66,{WHITE},{WHITE},&H00000000,&H40141414,-1,0,0,0,100,100,0,0,4,14,0,2,0,0,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    # One clean panel at a time (Mochi hates clutter), in the empty space above her head. No word captions:
    # they had to cross her body (reviewer, Dec 4).
    def panel(t0: float, t1: float, text: str, style: str, n_lines: int, line_h: float, accent: str) -> list[str]:
        """One even-width dark panel (drawn shape) with centered text on top: no ragged per-line boxes."""
        h = int(n_lines * line_h + 36)
        pw, px = 800, 140
        box = (f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an7\\pos({px},{PANEL_Y})\\bord0\\shad0"
               f"\\1c&H141414&\\1a&H28&\\p1}}{_rrect(pw, h, 24)}{{\\p0}}")
        bar = (f"Dialogue: 1,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an7\\pos({px},{PANEL_Y})\\bord0\\shad0"
               f"\\1c{accent}\\p1}}{_rrect(10, h - 36, 5)}{{\\p0}}").replace(f"\\pos({px},{PANEL_Y})", f"\\pos({px + 18},{PANEL_Y + 18})")
        txt = (f"Dialogue: 2,{_ts(t0)},{_ts(t1)},{style},,0,0,0,,{{\\an8\\pos({W // 2 + 5},{PANEL_Y + 18})\\fad(120,0)}}{text}")
        return [box, bar, txt]

    talk_a = {"dur": segs[0]["dur"] + segs[1]["dur"]}       # wide + close shot of the hook
    right, _talk_b = segs[2], segs[3]
    hook = _wrap_lines(_esc(ep.on_screen_hook.upper()), 20)
    ev = panel(0, talk_a["dur"], hook, "Banner", hook.count("\\N") + 1, 78 * 1.18, PINK.replace("&H00", "&H") + "&")
    green = "&H50E070&"
    fix = _wrap_lines(_esc(ep.fix_text.upper()), 22)
    cta = next((w0 for w0, _, w in (caps[1] if len(caps) > 1 else []) if w.lower().strip(".,!") == "try"), dur)
    cta = min(max(cta, right["start"] + right["dur"]), dur)
    subl = ("\\N{\\fs40\\c" + green + "}" + _esc(sub.upper())) if sub else ""   # the cue's other points, inside the panel
    ev += panel(right["start"], cta, "{\\fs46\\c" + green + "}THE FIX{\\fs68\\c&HFFFFFF&}\\N" + fix + subl, "Fix",
                1, 46 * 1.25 + (fix.count("\\N") + 1) * 68 * 1.18 + (40 * 1.25 if sub else 0), green)
    if cta < dur - 0.3:     # the closing ask gets its own panel (THE FIX over 'tell me...' didn't match, reviewer)
        ev += panel(cta, dur, "{\\fscx70\\fscy70\\t(0,200,\\fscx108\\fscy108)\\t(200,320,\\fscx100\\fscy100)}TRY IT TODAY",
                    "Banner", 1, 78 * 1.18, PINK.replace("&H00", "&H") + "&")
    # word captions like every talking-head creator: 2-3 words at a time, low on her torso, inside the safe area
    # (bottom of the text at y 1360, above YouTube's title block), the current word in warm yellow (pink vanished on her pink top)
    for words, group_end in zip(caps, (talk_a["dur"], dur)):
        g0 = 0.0 if group_end == talk_a["dur"] else talk_a["dur"]       # no caption gap at the cut
        for i in range(0, len(words), 3):
            chunk = words[i:i + 3]
            c0 = g0 if i == 0 else chunk[0][0]
            last = i + 3 >= len(words)
            c1 = words[i + 3][0] if not last else (group_end + 0.04 if group_end == talk_a["dur"]
                                                    else group_end + 0.04)
            for j, (w0, w1, _) in enumerate(chunk):
                e0 = c0 if j == 0 else w0
                e1 = chunk[j + 1][0] if j + 1 < len(chunk) else c1
                txt = " ".join(("{\\c&H3CDCFF&}" + _esc(w.upper()) + "{\\c&HFFFFFF&}")
                               if k == j else _esc(w.upper()) for k, (_, _, w) in enumerate(chunk))
                ev.append(f"Dialogue: 3,{_ts(e0)},{_ts(e1)},Cap,,0,0,0,,{{\\an2\\pos({W // 2},{CAP_Y})}}{txt}")
    with open(path, "w") as f:
        f.write("\n".join(head + ev) + "\n")
    return path


def draw_guide(img: str, guide: str, good: bool, work: str, name: str, labels: list | None = None) -> str:
    """Alignment lines like real form-check creators draw: a dashed plumb line through the joint the cue is about
    and a red (mistake) or green (fix) line between the landmarks, so a subtle difference reads at a glance
    (posture stills scored 5/10 for 'too subtle', Dec 4). Returns the 1080x1920 picture to use."""
    from PIL import Image, ImageDraw
    pic = Image.open(img).convert("RGB")
    sc = max(W / pic.width, H / pic.height)
    pic = pic.resize((round(pic.width * sc), round(pic.height * sc)), Image.LANCZOS)
    pic = pic.crop(((pic.width - W) // 2, (pic.height - H) // 2, (pic.width - W) // 2 + W, (pic.height - H) // 2 + H))
    out = os.path.join(work, f"{name}-guide.png")
    pic.save(out)
    if guide != "ear-shoulder" or _POSE is None and person_box(still_clip(out, work, name + "-probe", 0.5), 0, 0.5) is None:
        return out
    import mediapipe as mp
    import numpy as np
    res = _POSE.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(pic).copy()))
    if not res.pose_landmarks:
        return out
    p = res.pose_landmarks[0]
    side = 7 if p[7].visibility >= p[8].visibility else 8                # ear nearest the camera
    ear = (p[side].x * W, p[side].y * H)
    sh = (p[side + 4].x * W, p[side + 4].y * H)                           # 7->11, 8->12 (same side shoulder)
    d = ImageDraw.Draw(pic)
    col = (80, 224, 112) if good else (240, 64, 64)
    sh = (sh[0], sh[1] - 0.16 * (sh[1] - ear[1]))   # MediaPipe's shoulder point sits low on the upper arm
    if good:     # the fix: one straight plumb line through ear and shoulder ("ears over shoulders")
        sh = (ear[0], ear[1] + 0.8 * (sh[1] - ear[1]))      # shortened, clear of the captions; plumb line straight down from the ear; no shoulder dot to nitpick (reviewer, Dec 4)
    top = ear[1] - 0.45 * (sh[1] - ear[1])
    y = top
    while y < sh[1] + 0.08 * (sh[1] - ear[1]):                            # dashed plumb line through the shoulder
        d.line((sh[0], y, sh[0], y + 18), fill=(255, 255, 255), width=5)
        y += 34
    d.line((sh[0], sh[1], ear[0], ear[1]), fill=col, width=9)
    for x_, y_ in ((ear,) if good else (ear, sh)):
        d.ellipse((x_ - 15, y_ - 15, x_ + 15, y_ + 15), fill=col, outline=(255, 255, 255), width=4)
    if labels:   # name the cue's points on the picture (reviewer: chin tuck / open chest weren't called out)
        from PIL import ImageFont
        try:
            font = ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-Black.ttf"), 44)
        except OSError:
            font = ImageFont.load_default()
        face = 1 if p[0].x * W > ear[0] else -1                       # which way she faces (nose vs ear)
        gap = sh[1] - ear[1]
        for text, (ax, ay) in zip(labels, ((ear[0] + face * 0.95 * gap, ear[1] + 0.8 * gap),
                                           (sh[0] + face * 0.55 * gap, sh[1] + 0.8 * gap))):
            l, t, r, b = d.textbbox((0, 0), text, font=font)
            tw, th = r - l, b - t
            x = ax if face > 0 else ax - tw - 40
            x = min(max(x, 110), 970 - tw - 40)
            y = min(max(ay - th / 2 - 14, 400), 1250)
            d.rounded_rectangle((x, y, x + tw + 40, y + th + 28), radius=18, fill=(20, 20, 20), outline=col, width=5)
            d.text((x + 20 - l, y + 14 - t), text, font=font, fill=(255, 255, 255))
    pic.save(out)
    return out


def still_clip(img: str, work: str, name: str, dur: float) -> str:
    """A silent 1080x1920 video of a picture, so the framing code treats it like a clip."""
    out = os.path.join(work, f"{name}-still.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", img, "-t", f"{dur + 0.5:.2f}",
                    "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out], check=True)
    return out


def render_seg(s: dict, i: int, work: str) -> str:
    """One segment: clip (or still) placed full-bleed over a blurred copy of itself, with the given audio."""
    from PIL import Image
    seg = os.path.join(work, f"s{i}.mkv")
    z, ox, oy = placement(s["clip"], s["ss"], s["dur"], shrink=bool(s.get("push")))
    fw, fh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
    import numpy as np        # soften every edge that shows on screen (product of ramps: clean corners)
    def ramp(n: int, lo: bool, hi: bool) -> "np.ndarray":
        r = np.ones(n)
        e = np.arange(60) / 60
        if lo:
            r[:60] = np.minimum(r[:60], e)
        if hi:
            r[-60:] = np.minimum(r[-60:], e[::-1])
        return r
    m = np.outer(ramp(fh, oy > 0, oy + fh < H), ramp(fw, ox > 0, ox + fw < W))
    mask = Image.fromarray((m * 255).astype("uint8"), "L")
    mask_png = os.path.join(work, f"mask{i}.png")
    mask.save(mask_png)
    # slow push-ins so nothing feels frozen or template-like (reviewer Dec 4): stills 1.00->1.04 around her,
    # talking shots on her face, and the second talking shot starts tighter so it reads as a new camera angle
    zoom = s.get("zoom") or ((1.0, 1.04) if s.get("push") else None)
    push = ""
    if zoom:
        box = person_box(s["clip"], s["ss"], s["dur"])
        if s.get("push"):
            cx = ox + z * ((box[0] + box[2]) / 2 if box else W / 2)
            cy = oy + z * ((box[1] + box[3]) / 2 if box else H / 2)
        else:                       # her face: a fifth of the way down her box
            cx = ox + z * ((box[0] + box[2]) / 2 if box else W / 2)
            cy = oy + z * ((box[1] + 0.2 * (min(box[3], H) - box[1])) if box else H * 0.35)
        cx, cy = min(max(cx, 0), W), min(max(cy, 0), H)
        D = max(0.5, s["dur"])
        zz = f"({zoom[0]:.3f}+{zoom[1] - zoom[0]:.3f}*t/{D:.2f})"
        push = (f",scale=w='2*trunc({W}*{zz}/2)':h='2*trunc({H}*{zz}/2)':eval=frame:flags=bicubic,"
                f"crop={W}:{H}:x='{cx:.0f}*(iw/{W}-1)':y='{cy:.0f}*(ih/{H}-1)'")
    print(f"  segment {i} ({s['name']}): scale {z:.2f}, at ({ox},{oy})" + (", push-in" if push else ""))
    fc = (f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=2,split[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=34:2,"
          "eq=brightness=-0.16:saturation=0.85,setsar=1[bg];"
          f"[b]scale={fw}:{fh}:flags=lanczos,unsharp=5:5:0.4,setsar=1,format=rgba[fg0];"
          "[1:v]format=gray[m];[fg0][m]alphamerge[fg];"
          f"[bg][fg]overlay={ox}:{oy}:shortest=1{push},setsar=1,format=yuv420p[v]")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{s['ss']:.3f}", "-i", s["clip"], "-loop", "1", "-i", mask_png]
    if s.get("audio"):
        cmd += ["-ss", f"{s['audio_ss']:.3f}", "-i", s["audio"]]
        amap = ["-map", "2:a", "-af", "apad"]
    else:   # silence
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", "2:a"]
    subprocess.run(cmd + ["-t", f"{s['dur']:.3f}", "-filter_complex", fc, "-map", "[v]"] + amap +
                   ["-t", f"{s['dur']:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", seg], check=True)
    return seg


def make(cfg: dict, e: dict, ep_no: int, work: str, out: str) -> dict:
    """Angel says the hook on camera -> still picture of the mistake -> still of the correct form while she starts
    the cue -> back on camera for the rest of the cue. Talking heads and stills because Grok video can't hold a
    pose steadily (Warrior II drifted into a star pose, reviewer Dec 4)."""
    ep = ep_of(e)
    got, pics, missing, retake = {}, {}, [], []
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
    topic = next((t for t in TOPICS if t["key"] == e.get("topic")), {})
    guide = topic.get("guide", "")
    for k in ("right",):
        path = _fetch(clip_name(e, k), work, "jpg")
        if path:
            pics[k] = draw_guide(path, guide, True, work, k, topic.get("labels")) if guide else path
        else:
            missing.append(k)
    if missing or retake:
        raise NotReady(missing, retake)

    def span(k: str) -> tuple[float, float, float]:
        path, _, heard = got[k]
        clen = probe(path)
        return clen, (heard[0][0] if heard else 0.0), (heard[-1][1] if heard else clen)

    clen_a, a0, a1 = span("a")
    clen_b, b0, b1 = span("b")
    ta0, ta1 = max(0.0, a0 - 0.35), min(clen_a, a1 + 0.45)
    tb0, tb1 = max(0.0, b0 - 0.25), min(clen_b, b1 + 0.9)
    right_dur = min(4.0, max(2.5, 0.6 * (b1 - b0)))   # the correct form on screen while she gives the cue
    segs = [
        {"name": "talk a", "clip": got["a"][0], "ss": ta0, "dur": (ta1 - ta0) * 0.55, "audio": got["a"][0],
         "audio_ss": ta0, "zoom": (1.0, 1.06)},
        {"name": "talk a close", "clip": got["a"][0], "ss": ta0 + (ta1 - ta0) * 0.55, "dur": (ta1 - ta0) * 0.45,
         "audio": got["a"][0], "audio_ss": ta0 + (ta1 - ta0) * 0.55, "zoom": (1.16, 1.19)},
        {"name": "right", "clip": still_clip(pics["right"], work, "right", right_dur), "ss": 0.0, "dur": right_dur,
         "push": True, "audio": got["b"][0], "audio_ss": tb0},
        {"name": "talk b", "clip": got["b"][0], "ss": tb0 + right_dur, "dur": tb1 - tb0 - right_dur,
         "audio": got["b"][0], "audio_ss": tb0 + right_dur, "zoom": (1.08, 1.12)},
    ]
    # cut to a tight shot on her face for the closing ask, so the outro isn't one static shot (reviewer, Dec 4)
    t3 = segs[3]
    try_t = next((w0 for w0, _, w in got["b"][2] if w.lower().strip(".,!?") == "try"), None)
    cut = try_t - 0.05 if try_t is not None and t3["ss"] + 0.8 < try_t - 0.05 < tb1 - 0.8 else t3["ss"] + t3["dur"] / 2
    if t3["dur"] >= 1.6:
        segs.append({"name": "talk b close", "clip": t3["clip"], "ss": cut, "dur": t3["ss"] + t3["dur"] - cut,
                     "audio": t3["clip"], "audio_ss": cut, "zoom": (1.2, 1.23)})
        t3["dur"] = cut - t3["ss"]
    t = 0.0
    for s in segs:
        s["start"] = t
        t += s["dur"]
    dur = t
    files = [render_seg(s, i, work) for i, s in enumerate(segs)]
    joined = os.path.join(work, "joined.mkv")
    # concat FILTER (not -c copy): keeps one continuous audio track (Sonia's garbled-sound lesson, Dec 3)
    ins = sum((["-i", f] for f in files), [])
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y"] + ins + ["-filter_complex",
                    "".join(f"[{i}:v][{i}:a]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]",
                    "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", joined], check=True)
    caps = [[(x - ta0, y - ta0, w) for x, y, w in times_for(ep.hook, got["a"][2], ta0, ta1)],
            [(x - tb0 + segs[2]["start"], y - tb0 + segs[2]["start"], w) for x, y, w in times_for(ep.cue, got["b"][2], tb0, tb1)]]
    ass = build_ass(os.path.join(work, "words.ass"), segs, ep_no, ep, dur, caps, topic.get("sub", "")).replace("\\", "/").replace(":", "\\:")
    afilt = "highpass=f=70," + loudnorm_linear(joined)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined,
                    "-filter_complex", f"[0:v]ass='{ass}'[vout];[0:a]{afilt}[aout]",
                    "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart",
                    out], check=True)
    return {"duration": round(dur, 1), "said": [ep.hook, ep.cue]}


REVIEW_RULES = (
    "This is a fitness form-tip Short hosted by Angel, an AI-generated coach (blonde messy bun, pink long-sleeve top, "
    "black leggings). Its format, on purpose: she names a common mistake to camera (the hook); then a STILL photo of "
    "her doing the move with correct form while her voice gives the cue (green 'THE FIX' panel, slow push-in); then "
    "back to her talking to camera. The mistake is only described in words, never shown. The still is intentional, "
    "not a frozen video. Also block it if:\n"
    "- her face, hands, feet or limbs warp, melt, merge, duplicate or bend impossibly in any frame\n"
    "- she looks like a different woman in any part, or her outfit changes\n"
    "- the photo doesn't clearly show correct form of the named move, matching her cue\n"
    "- the camera framing is suggestive or lingers on her body\n"
    "- the top panel covers her face or head\n"
    "Score 9-10 only if it looks like a real, polished fitness creator's Short. If you score it below 9, always "
    "list, as problems, the specific things that keep it from a 9 (even if nothing is broken), so they can be fixed."
)


def review(cfg: dict, path: str, e: dict) -> tuple[bool, str]:
    from autoclip.visual_qa import review as vqa
    ep = ep_of(e)
    ctx = (f"Topic: {ep.move}. Hook banner '{ep.on_screen_hook}' while she says: \"{ep.hook}\". The mistake "
           f"(described, not shown): {ep.mistake}. The photo shows: {ep.fix}, with the text '{ep.fix_text}'. She then says: "
           f"\"{ep.cue}\".")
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
    # least recently used topics first, never one already queued; after all are used they come round again
    queued = {e.get("topic") for e in data["queue"]}
    last = {}
    for i, p in enumerate(data["posted"]):
        last[p.get("topic")] = i
    for e in data["rejected"]:
        last.setdefault(e.get("topic"), -1)
    free = sorted((t for t in TOPICS if t["key"] not in queued), key=lambda t: last.get(t["key"], -2))
    n = min(cfg.get("episodes_per_batch", 8), len(free))
    if not n:
        return
    hooks = [p.get("hook", "") for p in data["posted"]] + [e.get("hook", "") for e in data["rejected"]]
    for t, ep in write_batch(cfg, free[:n], hooks):
        data["queue"].append({"id": data["next_id"], "topic": t["key"], **ep.model_dump()})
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
            for k in nr.retake:      # new name for just that part -> the clip maker re-makes only it
                e.setdefault("takes", {})[k] = max(e.get("takes", {}).get(k, 0), e.get("take", 0)) + 1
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
                e["take"] = max([e.get("take", 0)] + list(e.get("takes", {}).values())) + 1   # re-make all parts
                e.pop("takes", None)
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
                               "body_area": e["body_area"], "hook": e["hook"], "take": e.get("take", 0), "topic": e.get("topic"),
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
