"""Free choice of background gameplay for the facts and tips Shorts: plain code, no Claude call.

Until Dec 30, 2026 Claude picked a clip from the titles and looked at frames for the facts' bottom half. When the API
credit ran out every pick fell back to "the most viewed clip" and the parkour. This does the same job with ffmpeg:

  1. title: words shared with what the script wants to show ("police chase" also matches "cops", "wanted", ...)
  2. picture: small copies of the candidates are measured in the part of the frame that ends up on screen
     (bright enough, moving, no cutscene bars, no big still overlay or menu, no facecam in the middle)
  3. views only break ties, so the list's order still counts a little
  4. the winner's frames go through the free nudity detector (censor.py); a hit moves on to the next clip

Checked on Dec 30, 2026 against 36 earlier picks and that day's 15 most viewed clips: bright driving and street clips
scored 0.8 to 1.0; night scenes, menus, facecam-only and strip club clips 0 to 0.4.

    python -m autoclip.footage clip.mp4 [top|bottom|full]     # print one file's measurements
"""
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

# Part of a 16:9 clip that stays visible: (width share, height share), centred.
VIEWS = {"full": (1.0, 1.0),       # tips: the whole frame, 1080x608
         "top": (0.633, 1.0),      # facts, top half: cropped to 1080x960
         "bottom": (0.487, 0.769)}  # facts, bottom half: same, zoomed in 1.3x
SW, SH, FPS = 160, 90, 2

GROUPS = [
    "drive driving car cars truck road highway race racing speed drift cruise cruising traffic vehicle garage",
    "police cop cops chase wanted stars arrest arrested busted heat swat pursuit escape getaway",
    "crash crashes wreck flip flipped explode explosion explodes boom ramp stunt",
    "shoot shooting shootout gun guns gunfight sniper kill headshot ammo weapon fight fighting punch combat",
    "rob robbery robbing heist bank store steal stealing stolen atm loot money cash safe",
    "boat boats jetski ocean sea swim diving dive island beach water keys shark",
    "plane planes helicopter heli fly flying jet parachute skydive airport",
    "bike motorcycle motorbike bicycle atv quad scooter",
    "alligator gator croc crocodile animal animals dog cat bird snake wildlife hunt hunting swamp bigfoot",
    "npc npcs people crowd pedestrian street walking city town vice downtown",
    "storm rain hurricane weather lightning",
]
_STEM = {w: i for i, g in enumerate(GROUPS) for w in g.split()}
_SMALL = set("the a an of in on to and or with for from at by is it his her gta six vi 6 open world gameplay footage "
             "only never story cutscene down through while what was i me my you your this that if so not no one do does did how "
             "why who when just get got has have are can like out up into them they".split())


def _words(s: str) -> set[str]:
    return set(re.findall(r"[a-z]+", s.lower())) - _SMALL


def title_score(title: str, want: str) -> float:
    """0 to 1: how well a clip's title fits the wanted footage. Most titles say nothing, that is 0, not bad."""
    t, w = _words(title), _words(want)
    same = len(t & w)
    themes = {_STEM[x] for x in t if x in _STEM} & {_STEM[x] for x in w if x in _STEM}
    return min(1.0, 0.3 * same + 0.4 * len(themes))


def _frames(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={SW}:{SH}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, timeout=300).stdout
    n = len(raw) // (SW * SH)
    return np.frombuffer(raw[:n * SW * SH], np.uint8).reshape(n, SH, SW).astype(np.float32)


def measure(path: str, view: str = "full") -> dict | None:
    """What the visible part of the clip looks like, or None if the file can't be read."""
    f = _frames(path)
    if len(f) < 8:
        return None
    # cutscene bars: the top and bottom strip black in most frames while the middle is not
    strip = np.concatenate([f[:, :6], f[:, -6:]], axis=1).max(axis=(1, 2))
    bars = float(((strip < 24) & (f[:, 20:-20].mean(axis=(1, 2)) > 20)).mean())
    ws, hs = VIEWS[view]
    dx, dy = int(SW * (1 - ws) / 2), int(SH * (1 - hs) / 2)
    v = f[:, dy:SH - dy, dx:SW - dx]
    diff = np.abs(np.diff(v, axis=0))
    step = diff.mean(axis=(1, 2))
    return {"light": float(v.mean()), "dark": float((v.mean(axis=(1, 2)) < 40).mean()),
            "motion": float(np.median(step)), "still": float((step < 3).mean()),
            "overlay": float((np.percentile(diff, 75, axis=0) < 2.5).mean()), "bars": bars}


def picture_score(m: dict | None) -> float:
    """0 to 1: bright, moving, uncluttered gameplay scores high."""
    if m is None:
        return 0.0
    s = 0.45 * min(1.0, m["motion"] / 22) + 0.35 * min(1.0, max(0.0, m["light"] - 30) / 60) + 0.20
    s -= 0.5 * m["dark"] + 0.4 * m["still"] + 0.8 * max(0.0, m["overlay"] - 0.08) + 0.6 * m["bars"]
    return max(0.0, min(1.0, s))


def _small_copy(clip, out: str) -> str:
    # Twitch also offers upright "portrait" copies with the facecam on top; only the wide ones show the gameplay
    subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f",
                    "worst[format_id!*=portrait][height>=360]/worst[format_id!*=portrait]", "-o", out, clip.url],
                   check=True, timeout=180)
    return out


def rank(clips: list, want: str, view: str, work: str, look_at: int = 15) -> list[tuple]:
    """[(score, clip, measurements)], best first. A clip that can't be fetched or read is left out."""
    def look(c):
        path = os.path.join(work, f"small-{c.id}.mp4")
        try:
            if not os.path.exists(path):
                _small_copy(c, path)
            return measure(path, view)
        except Exception as e:  # noqa: BLE001 - one bad clip must not cost the slot
            print(f"footage: couldn't look at {c.id} ({type(e).__name__})")
            return None

    clips, out = clips[:look_at], []
    with ThreadPoolExecutor(4) as ex:
        looks = list(ex.map(look, clips))
    for i, (c, m) in enumerate(zip(clips, looks)):
        if m is None:
            continue
        t, p = title_score(c.title, want), picture_score(m)
        out.append((round(p + 0.50 * t + 0.05 * (1 - i / max(1, len(clips))), 3), c, {**m, "title": t, "picture": p}))
    return sorted(out, key=lambda x: -x[0])


def exposed(path: str) -> bool:
    """True if the free detector sees exposed body parts in a frame. If it can't run, the picture score decides."""
    try:
        import cv2
        from . import censor
        cap = cv2.VideoCapture(path)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        for k in range(12):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + 0.5) / 12))
            ok, frame = cap.read()
            if ok and censor._detect(frame):
                return True
    except Exception as e:  # noqa: BLE001
        print(f"footage: nudity check couldn't run ({type(e).__name__})")
    return False


def pick(clips: list, want: str, view: str, work: str, min_picture: float = 0.0):
    """The best clip, or None if nothing reaches min_picture (or nothing could be read)."""
    for s, c, m in rank(clips, want, view, work):
        if m["picture"] >= min_picture:
            if exposed(os.path.join(work, f"small-{c.id}.mp4")):
                print(f"footage: skipping {c.title} (exposed body parts)")
                continue
            print(f"footage ({view}): {c.title} by {c.broadcaster_name} (score {s}, picture {m['picture']:.2f}, "
                  f"title {m['title']:.1f})")
            return c
    return None


if __name__ == "__main__":
    m = measure(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "full")
    print(m, picture_score(m))
