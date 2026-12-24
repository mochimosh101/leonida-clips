"""Barry's stories made with Grok Imagine (Mochi 2026-12-23: Grok makes 4-6 Barry stories a week).

Claude writes a story as 9-11 shots. A browser session on the clipping VM makes one picture and one 6 s clip per shot
in grok.com (state/grok-jobs.json says what to make) and the VM uploads the files to the branch grok/clips. This
module checks every clip, asks for a redo of the bad ones, cuts the story with Barry's voice and our captions, runs
the same reviewer and pass mark as the other stories, and posts it on the story turn.

    python -m skits.grok_story CLIPS_DIR [--dry-run]

One call moves the current story as far as it can go: write -> clips -> cut -> ready -> posted. The state is in
state/grok-stories.json; the finished cut waits as CLIPS_DIR/ready-<id>.mp4. Grok never writes text or speaks.
"""
import argparse
import asyncio
import base64
import datetime as dt
import glob
import json
import os
import re
import subprocess
import tempfile
import traceback
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from autoclip.caching import cached_system

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state", "grok-stories.json")
JOBS = os.path.join(ROOT, "state", "grok-jobs.json")
W, H, FPS, ZOOM = 1080, 1920, 30, 1.55
CAP_Y = {"top": 430, "low": 1180}      # both clear of YouTube's own buttons and title
MAX_SPEED = 2.1
LEAD_IN = set("a an the my his her our their this that on in of to at with and so but or for from is was into than one".split())
MAX_CUTS = 3                  # free re-edits in one run before a person or a Grok session looks
BASE_PICTURE = "37c45987-2862-4d78-aeca-2d7edb6d9242"   # Barry in his street on grok.com: every new picture is an edit of it
MAX_REDOS_PER_SHOT = 2
MAX_REDOS_PER_STORY = 10     # Grok's weekly limit is shared by every story; past this the story is dropped

STYLE = ("Same art style and lighting as this picture: a toy-like 3D video game world. Every person has a smooth "
         "rounded-cube head, a box body and thick soft arms; every hand is one solid smooth rounded block, closed like a "
         "soft fist, the same width as the arm. Clean plastic materials, bright colours, vertical 9:16. "
         "No text, letters, numbers, signs or logos anywhere.")   # naming claws or LEGO, even to forbid them, drew them
QUIET = ("Nobody talks and every mouth stays closed. No music, no text. The camera holds still. The whole action is "
         "finished by second four.")

SYSTEM = """You write "In this town..." story Shorts for Spawn Point, narrated by Barry, a dry, kind British
shopkeeper in a toy-like blocky video game world. Each shot becomes one still picture and one silent 6-second video
clip made by an AI video generator, with Barry's voice laid over it.

STORY
- One absurd town rule, said in the first line in 12 words or fewer. The price of breaking it is clear by line 3.
- 9 to 11 shots, one sentence each, 6 to 14 words, 95 to 130 words in total. Plain words that a text-to-speech voice
  reads well: no digits, symbols, quotation marks or emojis.
- Every shot is a new event you can SEE: a new place, person or escalation, joined by "but" and "so". Never restate
  the rule. Three quick vignettes prove it, then Barry (or someone he cares about) gets caught by it, it gets worse,
  a clever loophole in the rule turns it round, and the last line flips the opening or lands a joke that pays off an
  early detail. Complete story, no "part two". No morals, no narrator naming feelings.
- Deadpan and specific beats random. Jokes work for people who have never played the game.
- Suitable for teens: no gore, weapons, romance, real people or brands. Do not resemble the earlier titles listed.

PICTURES. Each picture is an edit of one base picture: Barry standing outside his small green shop on a sunny street.
- `picture` describes the frame BEFORE the gag happens: who is there, what they wear, the place, the framing. Name
  the subject once and clearly. At most three people matter; the main one is large, centred, seen from the front or
  three-quarter, with clear space above the head for a caption.
- Barry always looks the same: green bowler hat with a yellow band, brown handlebar moustache, white shirt, green
  apron. When he is NOT in the shot, say "Replace Barry with ..." and describe a clearly different person (age, hair,
  clothes, colours). Nobody else wears a green bowler, a green apron or a brown handlebar moustache.
- If a person returns in a later shot, set `same_as` to the first shot they were in, so the picture is edited from that
  one, and repeat their description.
CLIPS. `clip` is one simple physical action with one clear cause and result that a viewer gets with no sound: something
grows, falls, floats, bursts, tips over, slides away. Say exactly what moves, how, and what stays still. For something that
  grows, name its shape, material and final size, and say it "grows larger in one smooth motion and keeps exactly the
  same shape and colour, always one single object". Never compare it to a balloon (a real balloon appears, or the wrong
  thing inflates) and never say it grows in jumps (copies appear). Say where it lands: in clear space in front of or
  beside the person, never behind them. Only one thing grows, so say the people stay exactly the same size. Never ask for talking, writing, hand gestures
with fingers, complicated handling of objects, crowds acting separately or a scene change.
- `must_show` is the one thing a viewer has to see for the line to make sense."""


class Shot(BaseModel):
    say: str
    picture: str
    clip: str
    must_show: str
    same_as: int = Field(0, description="number of the earlier shot this picture is edited from, 0 for the base picture")


class Story(BaseModel):
    title: str = Field(description='starts with "In THIS town," and states the rule, under 70 characters, one emoji at most')
    description: str
    tags: list[str]
    shots: list[Shot]


class ClipCheck(BaseModel):
    ok: bool
    problem: str = Field("", description="what a viewer would notice, with the time; empty if ok")
    redo: Literal["none", "clip", "picture"] = Field("none", description="clip: the first frame is fine and only the "
                                                     "movement went wrong; picture: the first frame itself is wrong")
    better_picture: str = Field("", description="full replacement picture description, only when redo is picture")
    better_clip: str = Field("", description="full replacement clip description, when redo is clip or picture")
    use_from: float = Field(0.2, description="second where the usable stretch starts: as late as possible while the "
                          "cause (the drop, the jump) is still seen, so the result lands while the line is being said")
    use_to: float = Field(6.0, description="second where the usable stretch ends, after the gag has landed")
    face_x: float = Field(0.5, description="centre of the main face in the first frame, 0 left to 1 right")
    face_y: float = Field(0.35, description="centre of the main face in the first frame, 0 top to 1 bottom")
    close_up: bool = Field(False, description="true only if opening on a tight crop (the 65% of the frame around that "
                           "face) still shows the object the line is about; then the cut goes wide for the gag")
    caption: Literal["top", "low"] = Field("top", description="where a two-line caption never covers a face or hat in "
                                           "the usable stretch: top is 17-28% down the frame, low is 56-67% down")


class Fix(BaseModel):
    shot: int
    how: Literal["edit", "clip", "picture"] = Field(description="edit: the clip holds what is needed but the cut shows the "
                                                    "wrong part or crops it, free to change; clip or picture: it must be "
                                                    "made again, which costs money")
    use_from: float = Field(0.2, description="edit only: new start of the stretch, in seconds of the clip")
    use_to: float = Field(6.0, description="edit only: new end of the stretch")
    close_up: bool = Field(False, description="edit only: open on a tight crop of the face")
    caption: Literal["top", "low"] = Field("top", description="edit only: where the captions sit")
    better_picture: str = ""
    better_clip: str = ""


class Fixes(BaseModel):
    fixes: list[Fix] = Field(description="only the shots that caused the hold, worst first, four at most")


def load_state() -> dict:
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"current": None, "posted": [], "rejected": []}


def save_state(s: dict) -> None:
    json.dump(s, open(STATE, "w"), indent=1, ensure_ascii=False)
    json.dump(jobs(s), open(JOBS, "w"), indent=1, ensure_ascii=False)


def valid(st: Story) -> str:
    """Why a draft can't be used, or an empty string."""
    if not 8 <= len(st.shots) <= 12:
        return f"{len(st.shots)} shots"
    long = [i for i, s in enumerate(st.shots, 1) if not 3 <= len(s.say.split()) <= 17]
    if long:
        return f"line length in shots {long}"
    if any(s.same_as < 0 or s.same_as >= i for i, s in enumerate(st.shots, 1)):
        return "same_as points forward"
    return ""


def write_story(cfg: dict, state: dict) -> dict | None:
    import anthropic
    client = anthropic.Anthropic()
    other = json.load(open(os.path.join(ROOT, "state", "roblox-stories.json")))
    seen = [p["title"] for p in state["posted"] + state["rejected"] + other["posted"][-60:]]
    note = ""
    for _ in range(3):
        r = client.messages.parse(
            model=cfg.get("writer_model", "claude-opus-5-5"), max_tokens=20000, output_config={"effort": "high"},
            system=cached_system(SYSTEM), output_format=Story,
            messages=[{"role": "user", "content": "Think of five different town rules, pick the one with the funniest "
                       "pictures and the cleverest loophole, and write that story. Earlier titles:\n"
                       + ("\n".join(seen) or "(none)") + note}])
        st = r.parsed_output
        why = valid(st) if st else "no story returned"
        if not why:
            sid = dt.datetime.now(dt.timezone.utc).strftime("%y%m%d%H%M")
            shots = [{**s.model_dump(), "take": 1, "redo": "picture", "picture_post": "", "check": None} for s in st.shots]
            return {"id": sid, "status": "clips", "title": st.title, "description": st.description, "tags": st.tags,
                    "shots": shots, "redos": 0}
        print(f"draft not usable: {why}")
        note = f"\n\nYour last draft was not usable ({why}). Follow the limits exactly."
    return None


def clip_key(story: dict, n: int) -> str:
    return f"barrygrok-{story['id']}-{n:02d}-t{story['shots'][n - 1]['take']}"


def jobs(state: dict) -> dict:
    """What the grok.com session still has to make, in order."""
    out, cur = [], state.get("current")
    if cur and cur["status"] == "clips":
        for n, s in enumerate(cur["shots"], 1):
            if s["check"]:
                continue
            j = {"shot": n, "save_as": clip_key(cur, n) + "-<picture post id>.mp4",
                 "clip_prompt": f"{s['clip'].strip()} {QUIET}"}
            if s["redo"] == "clip" and s["picture_post"]:
                j["use_picture"] = s["picture_post"]
            else:
                src = s["same_as"]
                j["edit_from"] = (cur["shots"][src - 1]["picture_post"] or f"the picture made for shot {src}") if src else BASE_PICTURE
                j["picture_prompt"] = f"{s['picture'].strip()} {STYLE}"
            out.append(j)
    return {"story": cur["id"] if cur else "", "title": cur["title"] if cur else "", "jobs": out}


def find_clip(clips: str, story: dict, n: int) -> str:
    got = sorted(glob.glob(os.path.join(clips, clip_key(story, n) + "*.mp4")))
    return got[-1] if got else ""


def duration(path: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def _still(path: str, t: float, width: int = 432) -> dict:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2",
                          "-f", "image2", "-c:v", "mjpeg", "-q:v", "3", "-"], capture_output=True, check=True).stdout
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(raw).decode()}}


def check_clip(cfg: dict, path: str, shot: dict) -> ClipCheck:
    """Claude looks at one clip before it goes in the cut, so a redo only costs that clip."""
    import anthropic
    d = duration(path)
    content = []
    for k in range(8):
        t = 0.05 + (d - 0.2) * k / 7
        content += [{"type": "text", "text": f"{t:.1f}s"}, _still(path, t)]
    content.append({"type": "text", "text": (
        f"Frames from a {d:.1f} s silent clip for an animated story. The narrator says over it: \"{shot['say']}\"\n"
        f"Picture asked for: {shot['picture']}\nAction asked for: {shot['clip']}\nThe viewer must see: {shot['must_show']}\n"
        "Decide if it can go in a polished Short. It must be made again if: what the viewer must see is missing or "
        "unreadable; the wrong person is shown, or Barry (green bowler with yellow band, brown handlebar moustache, "
        "green apron) looks different or appears where he shouldn't; someone has studs or a cylinder head like a brick-toy "
        "minifigure (simple curved hands are the intended look); a body or object is broken, doubled, merged or melting; there is readable or garbled "
        "text; someone is clearly talking (a mouth open in surprise is fine). Do not reject for small imperfections nobody would notice at full speed, and "
        "first see whether a shorter stretch avoids the problem: use_from and use_to must keep the gag and leave at "
        "least 3 seconds. If it must be redone, write a simpler and more exact prompt than the one that failed.")})
    r = anthropic.Anthropic().messages.parse(
        model=cfg.get("review_model", "claude-opus-5-5"), max_tokens=4000, output_config={"effort": "medium"},
        messages=[{"role": "user", "content": content}], output_format=ClipCheck)
    if r.parsed_output is None:
        raise RuntimeError("the clip check returned nothing")
    return r.parsed_output


def ask_redo(cur: dict, n: int, redo: str, picture: str, clip: str, why: str) -> bool:
    """Queue shot n to be made again. False when the story has used up its redos."""
    s = cur["shots"][n - 1]
    if s["take"] > MAX_REDOS_PER_SHOT or cur["redos"] >= MAX_REDOS_PER_STORY:
        return False
    if redo == "picture" and picture.strip():
        s["picture"] = picture.strip()
    if clip.strip():
        s["clip"] = clip.strip()
    s.update(take=s["take"] + 1, redo=redo, check=None, why=why[:300])
    cur["redos"] += 1
    cur["status"] = "clips"
    return True


async def _say(text: str, voice: dict, path: str) -> list:
    import edge_tts
    c = edge_tts.Communicate(text, voice["edge_voice"], rate=voice.get("edge_rate", "+14%"), boundary="WordBoundary")
    words = []
    with open(path, "wb") as f:
        async for x in c.stream():
            if x["type"] == "audio":
                f.write(x["data"])
            elif x["type"] == "WordBoundary":
                words.append([x["offset"] / 1e7, x["duration"] / 1e7, x["text"]])
    return words


def chunks(say: str, words: list, dur: float) -> list[tuple[float, float, str]]:
    """Captions of one to three words, timed to the voice. The last one stays until the shot ends."""
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())  # noqa: E731
    toks, starts, k = say.split(), [], 0
    for tok in toks:                       # the voice drops punctuation and may split a token in two
        starts.append(words[min(k, len(words) - 1)][0])
        want, got = norm(tok), ""
        while k < len(words) and len(got) < len(want):
            got += norm(words[k][2])
            k += 1
    groups, cur = [], []
    for i, tok in enumerate(toks):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?;:]$", tok) or len(" ".join(toks[j] for j in cur)) >= 15:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for g, nxt in zip(groups, groups[1:]):     # "NOW HAS A" reads badly alone: small words lead the next caption
        while len(g) > 1 and toks[g[-1]].lower() in LEAD_IN:
            nxt.insert(0, g.pop())
    out = []
    for g, nxt in zip(groups, groups[1:] + [None]):
        out.append((starts[g[0]] if out else 0.0, starts[nxt[0]] if nxt else dur, " ".join(toks[j] for j in g).upper()))
    return out


def clauses(say: str, words: list, dur: float) -> list[tuple[float, float, str]]:
    """The line cut at its commas and full stops, timed to the voice, so the reviewer compares a frame with the words
    being said at that moment and not with something the line only says a second later. It widens each by 0.3 s."""
    out, first = [], 0.0
    parts = [p for p in re.split(r"(?<=[.,!?;:])\s+", say) if p]
    timed = chunks(say, words, dur)
    done = 0
    for p in parts:
        n = len(p.split())
        seen = 0
        for x, y, text in timed:
            seen += len(text.split())
            if seen == done + n:
                out.append((first, y, p))
                first = y
                break
        done += n
    return out


def caption(text: str, path: str) -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    font = ImageFont.truetype(os.path.expanduser("~/.fonts/Montserrat-ExtraBold.ttf"), 84)
    lines = [""]
    for w in text.split():
        if lines[-1] and font.getlength(lines[-1] + " " + w) > 740:
            lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    y0 = 150 - 48 * (len(lines) - 1)
    for blur in (True, False):
        d = ImageDraw.Draw(im)
        for i, line in enumerate(lines):
            d.text((W // 2, y0 + 96 * i), line, font=font, anchor="mm", fill=(0, 0, 0, 170) if blur else (255, 255, 255, 255),
                   stroke_width=14 if blur else 8, stroke_fill=(0, 0, 0, 170 if blur else 255))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(9))
    im.save(path)


def shot_timing(voice_end: float, check: dict, clip_len: float, last: bool) -> tuple[float, float, float, float]:
    """(start in the clip, stretch used, speed, seconds on screen). The gag always finishes before the cut."""
    a = max(0.0, min(check["use_from"], clip_len - 3.0))
    b = min(clip_len - 0.05, max(check["use_to"], a + 2.5))
    dur = voice_end + (0.8 if last else 0.22)
    speed = min(MAX_SPEED, max(0.8, (b - a) / dur))
    if (b - a) / speed > dur + 0.05 and not last:       # still too long at top speed: keep the end, where the gag lands
        a = b - dur * speed
    return a, b - a, speed, dur


def cut(cfg: dict, cur: dict, clips: str, out: str) -> list[dict]:
    """Cut the story: close-up then wide on the gag, captions, Barry's voice over ducked clip sound."""
    voice = {"edge_voice": "en-GB-RyanNeural", "edge_rate": cfg.get("grok_story_rate", "+14%")}
    work = tempfile.mkdtemp(prefix="grokstory-")
    from autoclip import pronounce
    args, fc, caps, script, t = [], [], [], [], 0.0
    total = len(cur["shots"])
    for i, s in enumerate(cur["shots"]):
        n, mp3, src, ck = i + 1, f"{work}/n{i}.mp3", find_clip(clips, cur, i + 1), s["check"]
        words = asyncio.run(_say(pronounce.respell(s["say"]), voice, mp3))
        end = words[-1][0] + words[-1][1]
        a, used, speed, dur = shot_timing(end, ck, duration(src), n == total)
        dur = round(dur * FPS) / FPS
        args += ["-i", src, "-i", mp3]
        v, m = 2 * i, 2 * i + 1
        fc.append(f"[{v}:v]trim={a:.3f}:{a + used:.3f},setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},"
                  f"tpad=stop_mode=clone:stop_duration=3,trim=0:{dur:.4f},setpts=PTS-STARTPTS[r{i}]")
        wide = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5,setsar=1"
        if ck["close_up"] and dur > 2.4:
            c = round(dur * 0.4 * FPS) / FPS
            fc.append(f"[r{i}]split[p{i}][q{i}]")
            fc.append(f"[p{i}]trim=0:{c:.4f},setpts=PTS-STARTPTS,crop=iw/{ZOOM}:ih/{ZOOM}:"
                      f"clip(iw*{ck['face_x']:.3f}-ow/2\\,0\\,iw-ow):clip(ih*{ck['face_y']:.3f}-oh*0.46\\,0\\,ih-oh),{wide}[pp{i}]")
            fc.append(f"[q{i}]trim={c:.4f}:{dur:.4f},setpts=PTS-STARTPTS,{wide}[qq{i}]")
            fc.append(f"[pp{i}][qq{i}]concat=n=2[v{i}]")
        else:
            fc.append(f"[r{i}]{wide}[v{i}]")
        fc.append(f"[{v}:a]atrim={a:.3f}:{a + used:.3f},asetpts=PTS-STARTPTS,atempo={speed:.4f},aresample=48000,volume=0.55,"
                  f"afade=t=out:st={max(0.0, dur - 0.12):.3f}:d=0.12,apad,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS[fx{i}]")
        fc.append(f"[{m}:a]aresample=48000,volume=1.6,apad,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS[n{i}]")
        for j, (x, y, text) in enumerate(chunks(s["say"], words, dur)):
            p = f"{work}/c{i}-{j}.png"
            caption(text, p)
            caps.append((p, t + x, t + y, CAP_Y[ck.get("caption", "top")]))
        script += [dict(t0=t + x + 0.3, t1=t + y - 0.31, text=text, who="Barry") for x, y, text in clauses(s["say"], words, dur)]
        t += dur
    fc.append("".join(f"[v{i}]" for i in range(total)) + f"concat=n={total}[v]")
    fc.append("".join(f"[fx{i}]" for i in range(total)) + f"concat=n={total}:v=0:a=1[fx]")
    fc.append("".join(f"[n{i}]" for i in range(total)) + f"concat=n={total}:v=0:a=1,asplit[n][nk]")
    fc.append("[fx][nk]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[fxd]")
    fc.append("[n][fxd]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    last = "v"
    for c, (p, x, y, cy) in enumerate(caps):
        args += ["-i", p]
        fc.append(f"[{last}][{2 * total + c}:v]overlay=0:{cy - 150}:enable='gte(t,{x:.3f})*lt(t,{y:.3f})'[o{c}]")
        last = f"o{c}"
    graph = f"{work}/graph.txt"
    open(graph, "w").write(";\n".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex_script", graph, "-map", f"[{last}]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", out], check=True)
    return script


def review_cut(path: str, script: list[dict]) -> tuple[float, str]:
    """Median of three reviews, with the same fatal rules as the other stories."""
    import statistics
    from autoclip.visual_qa import review
    ctx = ("'In this town...' story narrated by Barry, a shopkeeper NPC (green bowler with a yellow band, brown "
           "handlebar moustache, green apron). Anyone else the narration talks about must be a clearly different "
           "person. Blocky toy people with simple mitten hands are the intended look.")
    runs = []
    for _ in range(3):
        _, r = review(path, kind="narrated toy-style 3D story Short with captions", context=ctx, script=script,
                      frames=28, fatal=True)
        m = re.search(r"score (\d+)/10", r)
        runs.append((int(m.group(1)) if m else 0, r))
    med = statistics.median(s for s, _ in runs)
    if sum("FATAL:" in r for _, r in runs) >= 2:
        med = min(med, 3)
    return med, f"median {med}/10 over {[s for s, _ in runs]}\n" + "\n".join(r for _, r in runs)


def fixes_for(cfg: dict, cur: dict, clips: str, report: str) -> list[Fix]:
    """Turn a failed review into fixes, looking at the clips: a better cut first, a new clip only if it must be."""
    import anthropic
    content = []
    for n, s in enumerate(cur["shots"], 1):
        path = find_clip(clips, cur, n)
        content.append({"type": "text", "text": f"SHOT {n}: \"{s['say']}\"\ncurrent cut: {json.dumps(s['check'])}\npicture: "
                        f"{s['picture']}\nclip: {s['clip']}\nframes at 0.1, 1.5, 2.9, 4.3 and 5.7 s:"})
        content += [_still(path, t, 240) for t in (0.1, 1.5, 2.9, 4.3, 5.7)]
    content.append({"type": "text", "text": "Reviewers held this Short. Find the shots that caused it and fix each in the "
                    "cheapest way that really solves it. If its clip already shows the action, change the cut (start later "
                    "so the action lands while the line is said, no close-up, captions elsewhere). Ask for a new clip or "
                    "picture only when the frames show the action is missing or wrong, with a full, simple, exact prompt. "
                    "Leave out shots whose only complaints are matters of taste.\n\nREVIEWS\n" + report})
    r = anthropic.Anthropic().messages.parse(
        model=cfg.get("review_model", "claude-opus-5-5"), max_tokens=6000, output_config={"effort": "medium"},
        messages=[{"role": "user", "content": content}], output_format=Fixes)
    return [f for f in (r.parsed_output.fixes if r.parsed_output else []) if 1 <= f.shot <= len(cur["shots"])][:4]


def drop(state: dict, why: str) -> None:
    cur = state["current"]
    print(f"::warning title=Grok story dropped::{cur['title']}: {why[:500]}")
    state["rejected"].append({"id": cur["id"], "title": cur["title"], "why": why[:1500], "shots": cur["shots"]})
    state["current"] = None


def advance(cfg: dict, state: dict, clips: str) -> None:
    """Move the current story on until it needs Grok, or is ready to post."""
    if not state["current"]:
        state["current"] = write_story(cfg, state)
        if state["current"]:
            print(f"wrote {state['current']['title']}")
        return
    cur = state["current"]
    if cur["status"] != "clips":
        return
    for n, s in enumerate(cur["shots"], 1):
        path = "" if s["check"] else find_clip(clips, cur, n)
        if not path:
            continue
        m = re.search(r"-t\d+-([0-9a-f-]{36})\.mp4$", path)
        s["picture_post"] = m.group(1) if m else s["picture_post"]
        ck = check_clip(cfg, path, s)
        print(f"shot {n} take {s['take']}: {'ok' if ck.ok else 'redo ' + ck.redo + ': ' + ck.problem}")
        if ck.ok:
            s["check"] = ck.model_dump(include={"use_from", "use_to", "face_x", "face_y", "close_up", "caption"})
        elif not ask_redo(cur, n, "clip" if ck.redo == "none" else ck.redo, ck.better_picture, ck.better_clip, ck.problem):
            cur["status"], s["why"] = "stuck", ck.problem[:300]      # out of redos: a Grok session decides, eleven clips aren't thrown away
            print(f"::warning title=Grok story stuck::shot {n} kept failing: {ck.problem[:400]}")
            return
        save_state(state)
    left = [n for n, s in enumerate(cur["shots"], 1) if not s["check"]]
    if left:
        print(f"waiting for Grok: shots {left}")
        return
    out = os.path.join(clips, f"ready-{cur['id']}.mp4")
    for _ in range(MAX_CUTS):
        script = cut(cfg, cur, clips, out)
        med, report = review_cut(out, script)
        cur["qa"] = report[:3000]
        print(f"QA reviewer: {report}")
        if med >= float(cfg.get("skit_pass_median", 8)):
            cur["status"] = "ready"
            return
        os.replace(out, os.path.join(clips, f"held-{cur['id']}.mp4"))
        fixes = fixes_for(cfg, cur, clips, report)
        for f in fixes:
            print(f"fix shot {f.shot}: {f.how} {f.use_from}-{f.use_to} {f.caption} {f.better_clip}")
        edits = [f for f in fixes if f.how == "edit"]
        for f in edits:
            cur["shots"][f.shot - 1]["check"].update(f.model_dump(include={"use_from", "use_to", "close_up", "caption"}))
        remade = [ask_redo(cur, f.shot, f.how, f.better_picture, f.better_clip, "final review") for f in fixes if f.how != "edit"]
        if any(remade):
            return
        if not edits:
            break
    cur["status"] = "stuck"        # free cuts didn't settle it: the next Grok session looks at it


def post(cfg: dict, state: dict, clips: str) -> None:
    from autoclip import youtube
    from autoclip.outro import description_block, maybe_append
    cur, yt = state["current"], cfg["youtube"]
    video = maybe_append(os.path.join(clips, f"ready-{cur['id']}.mp4"), cfg)
    desc = (cur["description"].strip() + "\n\nMade by Spawn Point. Not affiliated with Roblox Corporation.\n"
            "#Roblox #RobloxStory #Shorts" + description_block(cfg))
    tags = list(dict.fromkeys(cur["tags"] + ["roblox story", "in this town", "roblox animation"] + yt["base_tags"]))
    vid = youtube.upload(video, f"{cur['title']} #roblox #shorts"[:100], desc, tags, yt, synthetic_label=False)
    state["posted"].append({"id": cur["id"], "title": cur["title"], "youtube_id": vid, "style": "grok",
                            "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    state["current"] = None
    print(f"uploaded https://youtube.com/shorts/{vid}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("clips")
    ap.add_argument("--dry-run", action="store_true", help="never upload")
    ap.add_argument("--config", default="config.roblox.yaml")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(ROOT, a.config)))
    state = load_state()
    try:
        advance(cfg, state, a.clips)
        cur = state["current"]
        if cur and cur["status"] == "ready" and not a.dry_run and cfg.get("grok_story_post", False):
            from scripts import rotation
            ok, why = rotation.decide("grok")
            print(f"rotation: {why}")
            if ok:
                post(cfg, state, a.clips)
    except Exception as e:  # noqa: BLE001 - the next timer run tries again; Mochi wants no failure emails
        traceback.print_exc()
        print(f"::warning title=Grok story step failed::{type(e).__name__}: {str(e)[:500]}")
    finally:
        save_state(state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
