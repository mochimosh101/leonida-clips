"""Sonia speaks on camera (Dec 2026 v2, after Mochi: "looks fake/over-exaggerated, I don't hear her talk").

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
BASE_POST = "93c32645-4226-462e-8574-fd7be2932655"   # grok.com post of Sonia's look (sports crop top, pink hoodie)
W, H, FPS = 1080, 1920, 30
MAX_WORDS = 21          # what she can say in a 10 s clip after a ~2 s natural start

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
    """(key, full line, words in the first half) for the 3 clips."""
    b = ep.beats
    out = []
    for k, first, second in (("a", ep.hook, b[0].line), ("b", b[1].line, b[2].line), ("c", ep.fact, ep.ending)):
        out.append((k, f"{first.strip()} {second.strip()}", len(first.split())))
    return out


def clip_name(ep_dict: dict, k: str) -> str:
    takes = ep_dict.get("takes", {}).get(k, 0)
    return f"sonia-say-{slug(ep_dict['premise'])}-{k}" + (f"-r{takes}" if takes else "")


def prompt_for(line: str, k: str, seed: str) -> str:
    rnd = random.Random(seed + k)
    opener = rnd.choice(OPENERS)
    tone = {"a": "curious and a little playful, like she is about to tell a friend something wild",
            "b": "animated but natural, telling the story, small hand gestures",
            "c": "calm and confident, a slight smile at the end"}[k]
    return (f"Static webcam shot, camera never moves. {opener} and talks naturally like a relaxed streamer, {tone}. "
            "Small natural head movements, normal blinking, no exaggerated faces, no big gestures. "
            f"She speaks Spanish with a Mexican accent. She says exactly: \"{line}\" No music, just her voice.")


def jobs(data: dict, n: int = 4) -> list[dict]:
    """Clips still missing for the next n queued episodes (what the daily grok session makes)."""
    from sonia.main import Episode
    out = []
    for e in data["queue"][:n]:
        ep = Episode(**{k: v for k, v in e.items() if k in Episode.model_fields})
        for k, line, _ in parts(ep):
            name = clip_name(e, k)
            if not exists(name):
                out.append({"premise": e["premise"], "part": k, "name": name, "download_as": f"rica-{name}.mp4",
                            "line": line, "base_post": BASE_POST, "prompt": prompt_for(line, k, e["premise"])})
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


def check(path: str, line: str) -> tuple[bool, float, list]:
    """Does the clip say the script? (ratio of matching words, Whisper words)."""
    words = transcribe(path)
    heard = _norm(" ".join(w for _, _, w in words))
    want = _norm(line)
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


def seg_full(clip: str, ss: float, d: float, out: str, push: float = 1.0) -> None:
    vf = (f"scale={int(W * push)}:{int(H * push)}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
          "tpad=stop_mode=clone:stop_duration=2")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ss:.3f}", "-i", clip, "-t", f"{d:.3f}",
                    "-vf", vf, "-af", "apad", "-t", f"{d:.3f}", *_ENC, out], check=True)


def seg_pip(img: str, clip: str, ss: float, d: float, out: str) -> None:
    big_w, big_h = int(W * 1.14), int(H * 1.14)
    direction = random.choice(["lr", "rl", "tb", "bt"])
    x, y = {"lr": (f"(iw-ow)*t/{d:.3f}", "(ih-oh)/2"), "rl": (f"(iw-ow)*(1-t/{d:.3f})", "(ih-oh)/2"),
            "tb": ("(iw-ow)/2", f"(ih-oh)*t/{d:.3f}"), "bt": ("(iw-ow)/2", f"(ih-oh)*(1-t/{d:.3f})")}[direction]
    pw, ph = 400, 712      # Sonia talking in a box, bottom-left, clear of the Shorts buttons
    px, py = 40, H - ph - 340
    fc = (f"[0:v]scale={big_w}:{big_h}:force_original_aspect_ratio=increase,setsar=1,fps={FPS},"
          f"crop={W}:{H}:x='{x}':y='{y}'[bg];"
          f"[1:v]scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},"
          f"tpad=stop_mode=clone:stop_duration=2,pad={pw + 12}:{ph + 12}:6:6:color=0xFF4FA3,setsar=1,fps={FPS}[pip];"
          f"[bg][pip]overlay={px - 6}:{py - 6}:shortest=0[v];[1:a]apad[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", img,
                    "-ss", f"{ss:.3f}", "-i", clip, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-t", f"{d:.3f}", *_ENC, out], check=True)
