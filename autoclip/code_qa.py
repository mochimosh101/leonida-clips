"""Free pre-upload gate: checks a finished Short with ffmpeg only, no Claude call.

Mochi 2026-12-30: "cut some reviewing and have it just code base so it's free". In the week before, the paid reviewer
ran 927 Opus reviews with frames and the credit ran out. This gate replaces it on every channel. The paid reviewer is
still in the code (autoclip/visual_qa.py and the channel modules); set VIDEO_REVIEW=ai in a workflow to bring it back.

What it checks, on the finished file:
  - picture size: upright 9:16, at least 720 wide
  - length: not shorter than 6 s, not longer than YouTube's 3 minutes for a Short
  - black frames (a fade at the very start or end is fine)
  - a frozen picture for 12 seconds or more (6 seconds is noted, not failed)
  - sound: there is an audio track, it is not silent, not far too quiet, not clipped, has no dead gap of 6 s, and is
    not nearly silent (under -38 dB) for 8 s in a row (over 60% of the video in total is noted)
  - captions in time, when the caller passes the script: every line lies inside the video, lines are in order,
    and there is sound while each line is said

What code can't see: whether a face is covered by text, bodies passing through each other, a wrong character, an
action that is told but not shown, dull staging. The renderers' own layout checks (skits/stage_check.py,
skits/plan_check.py, the layout_issues of a render) cover part of that from the scene data. The rest needs eyes: the
thread that makes a video looks at its frames before it posts.

    from autoclip.code_qa import review
    ok, report = review("out/story.mp4", script=[{"t0": 0.4, "t1": 2.1, "text": "In this town..."}])

    python -m autoclip.code_qa out/story.mp4        # prints PASS or BLOCK and the report, exit code 0 or 1

The report has the same shape as the paid reviewer's ("score 10/10; no problems found", "score 3/10; FATAL: ..."),
so the callers' pass rules work unchanged: 10 is clean, 9 is clean with notes, 3 is a fail.
"""
import json
import os
import re
import subprocess
import sys

MAX_SHORT_S = 180.0
MIN_S = 6.0               # 2026-12-30: two Shorts of 4 and 5 seconds went out on another channel; that is too thin to post
FREEZE_NOTE_S = 6.0
FREEZE_FAIL_S = 12.0
SILENCE_FAIL_S = 6.0      # dead silence (under -45 dB) this long in a row
QUIET_DB = -38.0          # "nearly silent": a voice at normal level sits near -17 dB
QUIET_FAIL_S = 8.0        # nearly silent this long in a row
QUIET_NOTE_SHARE = 0.60   # nearly silent for this share of the whole video is noted, not failed: speech alone has many pauses
WIN_S = 0.25


def paid_review_on() -> bool:
    """True only when a workflow sets VIDEO_REVIEW=ai. The default is the free code gate."""
    return os.environ.get("VIDEO_REVIEW", "code").strip().lower() == "ai"


def _probe(path: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                         capture_output=True, text=True, timeout=120).stdout
    return json.loads(out or "{}")


def _scan(path: str, has_audio: bool) -> str:
    """One decode of the whole file with the detectors on; returns ffmpeg's log."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path,
           "-vf", f"blackdetect=d=0.5:pic_th=0.98:pix_th=0.08,freezedetect=n=-60dB:d={FREEZE_NOTE_S}"]
    if has_audio:
        # loudness of every quarter second (RMS, not peaks: room tone has peaks that hide a missing voice)
        cmd += ["-af", "volumedetect,aresample=16000,asetnsamples=n=4000:p=0,astats=metadata=1:reset=1,"
                       "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level"]
    cmd += ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=900).stderr


def _spans(log: str, start: str, end: str) -> list[tuple[float, float]]:
    a = [float(x) for x in re.findall(start + r"[:=]\s*(-?[\d.]+)", log)]
    b = [float(x) for x in re.findall(end + r"[:=]\s*(-?[\d.]+)", log)]
    return list(zip(a, b + [float("inf")] * (len(a) - len(b))))


def _levels(log: str) -> list[float]:
    """RMS level in dB of each quarter second of sound, in order."""
    return [-99.0 if v in ("-inf", "nan") else float(v) for v in re.findall(r"RMS_level=(-?inf|nan|-?[\d.]+)", log)]


def _runs(levels: list[float], below: float, dur: float) -> list[tuple[float, float]]:
    """Stretches where the sound stays under `below` dB, as (start, end) seconds."""
    out, start = [], None
    for i, v in enumerate(levels + [0.0]):
        if v < below and start is None:
            start = i
        elif v >= below and start is not None:
            out.append((start * WIN_S, min(i * WIN_S, dur)))
            start = None
    return out


def checks(path: str, script: list[dict] | None = None, max_len: float = MAX_SHORT_S) -> tuple[list[str], list[str]]:
    """Returns (fails, notes). A fail blocks the video; a note is printed and does not."""
    fails, notes = [], []
    if not os.path.isfile(path) or os.path.getsize(path) < 20_000:
        return [f"the video file is missing or empty ({path})"], notes
    info = _probe(path)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v:
        return ["the file has no picture"], notes
    dur = float(info.get("format", {}).get("duration") or v.get("duration") or 0)
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = str((v.get("tags") or {}).get("rotate", "0"))
    if rot in ("90", "270"):
        w, h = h, w
    if not w or not h or abs(w / h - 9 / 16) > 0.02:
        fails.append(f"the picture is {w}x{h}, not upright 9:16")
    elif w < 720:
        fails.append(f"the picture is only {w}x{h}; a Short needs at least 720x1280")
    if dur < MIN_S:
        fails.append(f"the video is only {dur:.1f} s long")
    elif dur > max_len:
        fails.append(f"the video is {dur:.0f} s long, over the {max_len:.0f} s limit")
    if not a:
        fails.append("the video has no sound track")
    log = _scan(path, bool(a))

    black = [(s, e) for s, e in _spans(log, "black_start", "black_end")
             if not (s < 0.2 and e - s < 1.2) and not (min(e, dur) >= dur - 0.3 and min(e, dur) - s < 2.5)]
    if black:
        total = sum(min(e, dur) - s for s, e in black)
        fails.append(f"black frames for {total:.1f} s (first at {black[0][0]:.1f}s)")

    frozen = _spans(log, "freeze_start", "freeze_end")
    frozen = [(s, min(e, dur)) for s, e in frozen if not (min(e, dur) >= dur - 0.3 and s > dur * 0.8)]
    hard = [(s, e) for s, e in frozen if e - s >= FREEZE_FAIL_S]
    if hard:
        fails.append("the picture is frozen at " + ", ".join(f"{s:.1f}s for {e - s:.1f} s" for s, e in hard[:3]))
    elif frozen:
        notes.append("the picture holds still at " + ", ".join(f"{s:.1f}s for {e - s:.1f} s" for s, e in frozen[:3]))

    silent = []
    if a:
        def last(pat):       # ffmpeg can print an empty first report; the real one comes last
            m = re.findall(pat, log)
            return m[-1] if m else None
        mean, peak = last(r"mean_volume:\s*(-?[\d.]+|-inf)"), last(r"max_volume:\s*(-?[\d.]+|-inf)")
        n, top = last(r"n_samples:\s*(\d+)"), last(r"histogram_0db:\s*(\d+)")
        mean_db = float(mean) if mean and mean != "-inf" else -99.0
        peak_db = float(peak) if peak and peak != "-inf" else -99.0
        if mean_db <= -50 or peak_db <= -30:
            fails.append(f"the sound is silent or nearly silent (average {mean_db:.0f} dB)")
        elif mean_db < -34:
            notes.append(f"the sound is quiet (average {mean_db:.0f} dB)")
        if n and top and int(n) and int(top) / int(n) > 0.01:
            fails.append(f"the sound is clipped ({100 * int(top) / int(n):.0f}% of it at full scale)")
        levels = _levels(log)
        silent = [(s, e) for s, e in _runs(levels, -45.0, dur) if e - s >= 1.5]
        gaps = [(s, e) for s, e in silent if e - s >= SILENCE_FAIL_S and s > 0.5]
        # 2026-12-30: a host who speaks only the first and last 3 seconds, with 14 s of room tone between ("why did you
        # stop talking halfway through the video"). Not dead silence, so it gets its own rule.
        quiet = _runs(levels, QUIET_DB, dur)
        long_q = [(s, e) for s, e in quiet if e - s >= QUIET_FAIL_S]
        share = sum(e - s for s, e in quiet) / dur if dur else 0.0
        if mean_db > -50 and not gaps:
            if long_q:
                fails.append("nearly silent at " + ", ".join(f"{s:.1f}s for {e - s:.1f} s" for s, e in long_q[:3])
                             + " (no voice and no music)")
            elif dur >= 10 and share > QUIET_NOTE_SHARE:
                notes.append(f"nearly silent for {100 * share:.0f}% of the video")
        if gaps and mean_db > -50:
            fails.append("dead silence at " + ", ".join(f"{s:.1f}s for {e - s:.1f} s" for s, e in gaps[:3]))

    prev = -1.0
    for k, line in enumerate(script or [], 1):
        try:
            t0, t1 = float(line["t0"]), float(line["t1"])
        except (KeyError, TypeError, ValueError):
            continue
        said = str(line.get("text", ""))[:40]
        if t1 <= t0:
            fails.append(f"line {k} ({said!r}) ends before it starts")
        elif t1 > dur + 0.4:
            fails.append(f"line {k} ({said!r}) runs to {t1:.1f}s, past the end of the video ({dur:.1f}s)")
        elif t0 < prev - 0.05:
            notes.append(f"line {k} ({said!r}) starts before the line ahead of it")
        elif a and t1 - t0 >= 0.8:
            quiet = sum(max(0.0, min(e, t1) - max(s, t0)) for s, e in silent)
            if quiet >= 0.8 * (t1 - t0):
                fails.append(f"no sound while line {k} ({said!r}) is on screen at {t0:.1f}s")
        prev = max(prev, t0)
    return fails, notes


def review(path: str, script: list[dict] | None = None, min_score: int = 8, max_len: float = MAX_SHORT_S,
           **_ignored) -> tuple[bool, str]:
    """Same call and same answer shape as autoclip.visual_qa.review, without a Claude call."""
    try:
        fails, notes = checks(path, script, max_len)
    except Exception as e:  # noqa: BLE001 - a broken check must hold the video, not post it unchecked
        return False, f"score 0/10; FATAL: the code check could not run ({type(e).__name__}: {str(e)[:200]})"
    if fails:
        return False, "score 3/10; FATAL: " + "; ".join(fails + notes) + " | code check, no AI review"
    score = 9 if notes else 10
    return score >= min(min_score, 10), f"score {score}/10; " + ("; ".join(notes) if notes else "no problems found") + " | code check, no AI review"


if __name__ == "__main__":
    ok, rep = review(sys.argv[1])
    print(("PASS " if ok else "BLOCK ") + rep)
    sys.exit(0 if ok else 1)
