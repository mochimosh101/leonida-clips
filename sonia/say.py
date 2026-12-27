"""Sonia speaks on camera (audio: her own clip voice only, no music bed) (Dec 2026 v2, after Mochi: "looks fake/over-exaggerated, I don't hear her talk").

Each episode is said by Sonia in 3 grok.com clips (made on Mochi's Grok plan in Brave on the VM, same as Rica):
  a = hook + beat 1      b = beat 2 + beat 3      c = fact + ending
Every clip has her own voice with real lip sync, calm natural motion. The render uses ONLY the clip's audio
(no TTS on top) and Whisper for caption timing. A clip whose words don't match the script is retaken.

Clip files: Downloads/rica-<name>.mp4 -> uploader -> ricotrader/clips/<name>.mp4 on the Rica branch,
read here through raw.githubusercontent.com. state/sonia-jobs.json lists the clips still needed, with prompts.
"""
import difflib
import os
import random
import re
import subprocess
import unicodedata

import requests

CLIP_BRANCH = "claude/project-thread-c75y3q"
RAW = "https://raw.githubusercontent.com/mochimosh101/leonida-clips/" + CLIP_BRANCH + "/ricotrader/clips/"
BASE_POST = "70455cdb-4ac6-44f6-92cf-1792bb79bf83"   # grok.com post of Sonia v3 look (Dec 1 evening: new face, sports crop top, pink hoodie, small fine-line flower tattoo)
# Outfit test (Mochi, Dec 5: "a variation of clothings, stick to that style if it wins the views").
# Same face, same room; only the clothes change. Each outfit has its own grok.com base post and its own silent
# clips in sonia/clips/<dir>/. An outfit is used only once both exist. New episodes rotate through the ready
# outfits (least used first); the Monday review compares views per outfit and sets "weight" to favour the winner.
OUTFITS = {
    "rosa": {"base_post": BASE_POST, "dir": "", "weight": 1,
             "look": "a white sports crop top and an open pink hoodie"},
    "negro": {"base_post": "41948e1f-25ea-4af7-abbd-eff10f8d5b96", "dir": "negro", "weight": 1,
              "look": "a fitted black off-the-shoulder long-sleeve top"},
    "denim": {"base_post": "f84f436d-bce6-4c16-a4e7-b21ec8c1b67b", "dir": "denim", "weight": 1,
              "look": "a white ribbed tank top with an open light-blue denim jacket"},
    # crema (cream sweater) dropped Dec 5 to save grok usage; add back if the test needs a third look.
}
SPLIT = False            # set by sonia.main from config "layout: split"
CLIPS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips")
W, H, FPS = 1080, 1920, 30
MAX_WORDS = 9           # quiet style: one short line per spoken clip

# calm, natural openings so no two clips start the same way (Rica lesson: never the same pose/smile)
OPENERS = [
    "She glances down at her desk for a second, then looks up into the camera",
    "She tucks a strand of hair behind her ear, then looks into the camera",
    "She leans back slightly in her chair, then leans in a little toward the camera",
    "She looks off to the side as if remembering something, then turns to the camera",
    "She sets her phone down on the desk, then looks into the camera",
    "She takes a small breath and gives a slight knowing nod, then looks into the camera",
]


def _norm(s: str) -> list[str]:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.findall(r"[a-z0-9]+", s)


def slug(text: str) -> str:
    return "-".join(_norm(text))[:40].strip("-")


def parts(ep) -> list[tuple[str, str, int]]:
    """Quiet style (Mochi, Dec 1: "talk barely like Rica, keep the mystery"): she only says the hook (a)
    and the last line (c). The beats and the fact are on-screen text over pictures and silent reactions."""
    return [("a", ep.hook.strip(), 0), ("c", ep.ending.strip(), 0)]


def outfit_of(ep_dict: dict) -> str:
    o = ep_dict.get("outfit", "rosa")
    return o if o in OUTFITS else "rosa"


def idle_clips(outfit: str) -> list[str]:
    d = os.path.join(CLIPS_DIR, OUTFITS[outfit]["dir"])
    return [os.path.join(d, f) for f in IDLE if os.path.exists(os.path.join(d, f))]


def outfit_ready(outfit: str) -> bool:
    return bool(OUTFITS[outfit]["base_post"]) and len(idle_clips(outfit)) >= 2


def assign_outfits(data: dict, n: int) -> None:
    """Give each of the next n episodes that has no clips yet an outfit: the ready outfit used least so far
    (posted + queued), scaled by its weight."""
    ready = [o for o in OUTFITS if outfit_ready(o)]
    if len(ready) < 2:
        return                            # nothing to test yet; episodes stay in the original look
    for e in data["queue"][:n]:
        if "outfit" in e:
            continue
        if exists(clip_name(e, "a")) or exists(clip_name(e, "c")):
            e["outfit"] = "rosa"          # clips already made in the original look
            continue
        used = {o: 0 for o in ready}
        for x in data.get("posted", []) + data["queue"]:
            if x.get("outfit") in used:
                used[x["outfit"]] += 1
        e["outfit"] = min(ready, key=lambda o: (used[o] / max(0.1, OUTFITS[o]["weight"]), o != "rosa"))


def clip_name(ep_dict: dict, k: str) -> str:
    takes = ep_dict.get("takes", {}).get(k, 0)
    o = outfit_of(ep_dict)
    return f"sonia-q2-{'' if o == 'rosa' else o + '-'}{slug(ep_dict['premise'])}-{k}" + (f"-r{takes}" if takes else "")


def prompt_for(line: str, k: str, seed: str) -> str:
    rnd = random.Random(seed + k)
    opener = rnd.choice(OPENERS)
    tone = {"a": "low and intriguing, like a secret, a little playful",
            "c": "calm and confident, a slight smile at the end"}[k]
    return (f"Static webcam shot, camera never moves. {opener} and after about two seconds says one short line, {tone}. "
            "Small natural head movements, normal blinking, no exaggerated faces, no big gestures; after the line "
            "she stays quiet with a small natural expression. "
            f"She speaks Spanish with a Mexican accent. She says exactly: \"{line}\" No music, just her voice.")


def jobs(data: dict, n: int = 4) -> list[dict]:
    """Clips still missing for the next n queued episodes (what the daily grok session makes)."""
    from sonia.main import Episode
    out = []
    assign_outfits(data, n)
    for e in data["queue"][:n]:
        if e.get("stuck"):
            continue                       # failed its retake too: needs a simpler line, not more grok clips
        ep = Episode(**{k: v for k, v in e.items() if k in Episode.model_fields})
        for k, line, _ in parts(ep):
            name = clip_name(e, k)
            if not exists(name):
                out.append({"premise": e["premise"], "part": k, "name": name, "download_as": f"rica-{name}.mp4",
                            "line": line, "outfit": outfit_of(e),
                            "base_post": OUTFITS[outfit_of(e)]["base_post"], "prompt": prompt_for(line, k, e["premise"])})
    return out


def exists(name: str) -> bool:
    try:
        return requests.head(RAW + name + ".mp4", timeout=20, allow_redirects=True).status_code == 200
    except requests.RequestException:
        return False


def fetch(name: str, work: str) -> str | None:
    out = os.path.join(work, name + ".mp4")
    try:
        r = requests.get(RAW + name + ".mp4", timeout=120)
    except requests.RequestException:
        return None
    if r.status_code != 200 or len(r.content) < 100_000:
        return None
    with open(out, "wb") as f:
        f.write(r.content)
    return out


_MODEL = None


def transcribe(path: str) -> list[tuple[float, float, str]]:
    global _MODEL
    from faster_whisper import WhisperModel
    if _MODEL is None:
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _MODEL.transcribe(path, language="es", word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]


_UNITS = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis " \
         "diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco " \
         "veintiseis veintisiete veintiocho veintinueve".split()
_TENS = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta",
         90: "noventa", 100: "cien", 1000: "mil"}


def _num_words(tokens: list[str]) -> list[str]:
    """Whisper writes numbers as digits ("24") while the script spells them ("veinticuatro"); without this a
    perfect take scored low and was regenerated on grok.com for nothing (Mochi, Dec 5: don't waste grok)."""
    out = []
    for t in tokens:
        if t.isdigit():
            n = int(t)
            if n < 30:
                out.append(_UNITS[n])
            elif n in _TENS:
                out.append(_TENS[n])
            elif n < 100:
                out += [_TENS[n // 10 * 10], "y", _UNITS[n % 10]]
            else:
                out.append(t)
        else:
            out.append(t)
    return out


def check(path: str, line: str) -> tuple[bool, float, list]:
    """Does the clip say the script? (ratio of matching words, Whisper words)."""
    words = transcribe(path)
    heard = _num_words(_norm(" ".join(w for _, _, w in words)))
    want = _num_words(_norm(line))
    ratio = difflib.SequenceMatcher(None, heard, want).ratio() if heard and want else 0.0
    return ratio >= 0.6, ratio, words


def times_for(script: str, heard: list, t0: float, t1: float) -> list[tuple[float, float, str]]:
    """Script words with times: Whisper's when the counts line up, else spread over the speech."""
    toks = script.split()
    inside = [w for w in heard if w[0] >= t0 - 0.05 and w[1] <= t1 + 0.3]
    if inside and abs(len(inside) - len(toks)) <= 1:
        return [(inside[min(i, len(inside) - 1)][0], inside[min(i, len(inside) - 1)][1], t) for i, t in enumerate(toks)]
    a = inside[0][0] if inside else t0
    b = inside[-1][1] if inside else t1
    step = (b - a) / max(1, len(toks))
    return [(a + i * step, a + (i + 1) * step, t) for i, t in enumerate(toks)]


def split_point(heard: list, n_first: int, total: int, t0: float, t1: float) -> float:
    if heard and abs(len(heard) - total) <= 2 and 0 < n_first < len(heard):
        return (heard[n_first - 1][1] + heard[n_first][0]) / 2
    return t0 + (t1 - t0) * n_first / max(1, total)


# ---------- segments (with the clip's own audio) ----------

_ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k"]


def seg_full(clip: str, ss: float, d: float, out: str, push: float = 1.0, vol: float = 1.0) -> None:
    vf = (f"scale={int(W * push)}:{int(H * push)}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
          "tpad=stop_mode=clone:stop_duration=2")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ss:.3f}", "-i", clip, "-t", f"{d:.3f}",
                    "-vf", vf, "-af", f"volume={vol},apad", "-t", f"{d:.3f}", *_ENC, out], check=True)


def seg_pip(img: str, clip: str, ss: float, d: float, out: str, vol: float = 1.0) -> None:
    big_w, big_h = int(W * 1.14), int(H * 1.14)
    direction = random.choice(["lr", "rl", "tb", "bt"])
    x, y = {"lr": (f"(iw-ow)*t/{d:.3f}", "(ih-oh)/2"), "rl": (f"(iw-ow)*(1-t/{d:.3f})", "(ih-oh)/2"),
            "tb": ("(iw-ow)/2", f"(ih-oh)*t/{d:.3f}"), "bt": ("(iw-ow)/2", f"(ih-oh)*(1-t/{d:.3f})")}[direction]
    pw, ph = 400, 712      # Sonia talking in a box, bottom-left, clear of the Shorts buttons
    px, py = 40, H - ph - 340
    if SPLIT:              # split layout keeps only rows 120..1080: smaller box, top-right, inside that band
        pw, ph = 300, 534
        px, py = W - pw - 40, 300
    fc = (f"[0:v]scale={big_w}:{big_h}:force_original_aspect_ratio=increase,setsar=1,fps={FPS},"
          f"crop={W}:{H}:x='{x}':y='{y}'[bg];"
          f"[1:v]scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},"
          f"tpad=stop_mode=clone:stop_duration=2,pad={pw + 12}:{ph + 12}:6:6:color=0xFF4FA3,setsar=1,fps={FPS}[pip];"
          f"[bg][pip]overlay={px - 6}:{py - 6}:shortest=0[v];[1:a]volume={vol},apad[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", img,
                    "-ss", f"{ss:.3f}", "-i", clip, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-t", f"{d:.3f}", *_ENC, out], check=True)


IDLE = ["idle-phone.mp4", "idle-coffee.mp4", "idle-listen.mp4", "idle-smirk.mp4"]


def make_bed(path: str, dur: float) -> str:
    """Soft ambient pad (made here, no licensing): a slow minor-7 chord, gently pulsing, low in the mix."""
    notes = [220.0, 261.63, 329.63, 392.0, 110.0]
    expr = "+".join(f"0.18*sin(2*PI*{f}*t)" for f in notes)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"aevalsrc='({expr})*(0.75+0.25*sin(2*PI*0.25*t))':s=48000:d={dur + 1:.2f}",
                    "-af", f"lowpass=f=1200,aecho=0.8:0.7:60|120:0.3|0.2,afade=t=in:d=1,"
                           f"afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2,volume=0.5",
                    "-ac", "2", path], check=True)
    return path
