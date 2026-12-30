"""Pre-upload visual reviewer: looks at frames of a finished Short the way a viewer would see it on a phone and
blocks the upload if anything looks broken or cheap (Mochi 2026-12-03: "are you even looking at them before
posting them?").

Checks, on ~8 frames spread over the video:
  - text cut off, running past its box, or touching the screen edge
  - text or faces hidden behind YouTube's own UI (top bar, right-hand buttons, bottom title block)
  - characters cut off by the frame while they matter, overlapping bubbles / labels, glitches, black frames
  - overall polish (score 1-10)

    from autoclip.visual_qa import review
    ok, report = review("out/skit.mp4", kind="animated skit", context="hook text")
"""
from autoclip.usage import log_usage
import base64
import io
import os
import subprocess
import sys

from pydantic import BaseModel, Field
from autoclip.caching import cache_last

MIN_SCORE = 9   # Mochi 2026-12-03: "can it not be 10/10 or at least 9/10?"


class Verdict(BaseModel):
    problems: list[str] = Field(description="Every concrete visual problem found, each with the frame time. Empty if none.")
    score: int = Field(description="Overall visual quality 1-10 for a YouTube Short (10 = looks professional)")
    missing_for_9: list[str] = Field(default_factory=list, description="If the score is under 9: the specific, "
                                     "concrete changes that would raise it to 9-10 (not generic advice). Empty if 9+.")
    fatal: list[str] = Field(default_factory=list, description="Every FATAL defect (see the FATAL list), each with "
                             "its frame time. Any one fails the video outright, whatever else is good. Empty if none.")
    publish: bool = Field(description="true only if there are no blocking problems")


def _duration(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def _frame(path: str, t: float):
    from PIL import Image, ImageDraw
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                          "-vf", "scale=540:960", "-f", "image2", "-c:v", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    d = ImageDraw.Draw(im)
    # show the reviewer where YouTube's own buttons and text sit (translucent red), like on a phone
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for box in ((0, 0, 540, 110), (450, 470, 540, 960), (0, 690, 540, 960), (0, 0, 50, 960), (490, 0, 540, 960)):
        od.rectangle(box, fill=(255, 0, 0, 46))
    im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((6, 4), f"t={t:.1f}s", fill=(255, 255, 0))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


FATAL_RULES = (
    "FATAL defects (Mochi 2026-12-23 called a Studio take that scored 7 'a 1/10 ... not even worth rating'). If you see "
    "any of these, list it under fatal and score 3 or lower, however good the rest looks:\n"
    "- a broken body: a hand, arm or leg poking through a torso or another body, an arm bent backwards or behind the "
    "back at an impossible angle, limbs detached or floating, a head or hair floating with no body, two characters "
    "passing through each other\n"
    "- the wrong character: the narration for that moment is about someone who is not the character shown (for example "
    "the line is about Grandma, the mayor or a gym bro but the frame shows one of the regular cast instead), or one "
    "regular cast member visibly plays two different roles\n"
    "- the action is not shown: the narration says something visible is happening right now (a sneeze, an explosion, "
    "a fall, a fight, an object appearing) and nothing in the frame shows it\n"
    "- a caption or label covering a face\n"
    "- the video is mostly the same thing: nearly every frame is one character standing still and facing the camera "
    "in the middle of the frame, with nothing happening\n")


def review(path: str, kind: str = "Short", context: str = "", model: str = "claude-opus-5-5",
           extra_rules: str = "", min_score: int = MIN_SCORE, script: list | None = None,
           frames: int = 9, fatal: bool = False) -> tuple[bool, str]:
    """Return (ok_to_publish, report). Fails closed: any error means don't publish.

    Mochi 2026-12-30: the free code gate (autoclip/code_qa.py) is the default. The paid review below only runs when a
    workflow sets VIDEO_REVIEW=ai."""
    from autoclip.code_qa import paid_review_on, review as code_review
    if not paid_review_on():
        return code_review(path, script=script, min_score=min_score)
    try:
        dur = _duration(path)
        if dur <= 0:
            return False, "could not read the video"
        n = max(3, frames)
        times = [min(1.0, dur * 0.05)] + [dur * k / (n - 1) for k in range(1, n - 1)] + [max(0.0, dur - 0.6)]
        content = []
        for t in times:
            say = ""
            for line in script or []:   # what the narration says at this moment, so wrong-character / not-shown can be judged
                if line["t0"] - 0.3 <= t <= line["t1"] + 0.3:
                    say = f" | narration now ({line.get('who') or 'narrator'}): \"{line['text']}\""
                    break
            content.append({"type": "text", "text": f"Frame at {t:.1f}s{say}"})
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": _frame(path, t)}})
        content.append({"type": "text", "text": (
            f"These are frames from a vertical YouTube Short ({kind}). {context}\n"
            "The translucent red areas mark where YouTube's own UI covers the video on a phone (top bar, sides "
            "cropped on tall phones, like/comment buttons on the right, title and channel name at the bottom). "
            "The red tint is NOT part of the video, and neither is the yellow 't=..s' time label in the top-left "
            "corner or the un-tinted rectangle the red areas leave in the middle; this review tool adds them.\n"
            "You are the last check before this is posted publicly. Be strict, like a picky viewer. Block it if:\n"
            "- any caption, title, speech bubble, sign or name tag is cut off, runs past its box, or touches the edge\n"
            "- any important text or a speaking character's face sits inside a red area\n"
            "- speech bubbles or labels overlap each other or cover faces, or a bubble points at nobody\n"
            "- characters look broken (missing face, limbs detached), or there are glitches or black frames\n"
            "- it looks cheap or amateur overall\n"
            + (FATAL_RULES if fatal else "") +
            "Score honestly: 9-10 means it looks like a polished, professional animated Short with zero visible problems.\n"
            f"{extra_rules}\n"
            "List each concrete problem with its frame time. If you score under 9, say exactly what would make it a 9.  Not problems: background props, hands, arms or feet reaching into the red areas, as long as every face and all text stay clear. Judge the whole video as a viewer would.")})
        import anthropic
        resp = anthropic.Anthropic().messages.parse(
            model=model, max_tokens=4000, output_config={"effort": "medium"},
            messages=[{"role": "user", "content": cache_last(content)}], output_format=Verdict)   # the median-of-3 repeats read the frames from cache
        log_usage(resp, "autoclip.visual_qa.review")
        v = resp.parsed_output
        if v is None:
            return False, "reviewer gave no verdict"
        score = min(v.score, 3) if v.fatal else v.score
        ok = not v.fatal and score >= min_score and (bool(v.publish) or score >= 9)
        report = f"score {score}/10; " + ("FATAL: " + "; ".join(v.fatal) + "; " if v.fatal else "") + \
            ("; ".join(v.problems) if v.problems else "no problems found")
        if score < 9 and v.missing_for_9:
            report += " | to reach 9: " + "; ".join(v.missing_for_9)
        return ok, report
    except Exception as e:  # noqa: BLE001
        return False, f"reviewer error: {e}"


FIRST_REVIEW_GATE = 7   # a first review under this is a clear fail; the other reviews would only confirm it


def review_rounds(one, n: int = 3, gate: int = FIRST_REVIEW_GATE) -> list[tuple[int, str]]:
    """The median-of-n review, without paying n reviews to confirm a clear fail (2026-12-29: 301 of 309 rounds in a
    week had a median under 8, three Opus reviews each). `one()` runs one review and returns its report. The first
    review runs alone; the rest run only when it scores `gate` or more (scores swing, so a first 7 can still end in a
    median of 8), or when it gave no score at all (API error). Callers take the median and apply their pass rule
    exactly as before; with one score the median is that score."""
    import re
    from autoclip.code_qa import paid_review_on
    if not paid_review_on():
        n = 1          # the code gate gives the same answer every time
    runs = []
    for k in range(max(1, n)):
        r = one()
        m = re.search(r"score (\d+)/10", r)
        runs.append((int(m.group(1)) if m else 0, r))
        if k == 0 and m and runs[0][0] < gate and n > 1:
            print(f"first review scored {runs[0][0]}/10 (under {gate}): clear fail, the other {n - 1} reviews are skipped")
            break
    return runs


if __name__ == "__main__":
    ok, rep = review(sys.argv[1], kind=sys.argv[2] if len(sys.argv) > 2 else "Short")
    print(("PASS " if ok else "BLOCK ") + rep)
    sys.exit(0 if ok else 1)
