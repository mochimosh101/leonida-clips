"""Split-screen "did you know" GTA 6 fact Shorts.

Layout (Mochi's reference TikTok, 2026-11-24): top half = GTA 6 gameplay (today's Twitch clips, game sound
kept very quiet), bottom half = a second streamer's GTA 6 gameplay (driving/free roam), a voice reads one
surprising fact, and each spoken word pops up big in the middle of the screen.

Dec 2026 "feel less AI" pass (a viewer said nothing here is human): Chatterbox voice from a real human
recording instead of Edge, real gameplay instead of the code-drawn parkour (still the fallback), and
scripts written like a person talking instead of a "Did you know" template.

Facts are researched with web search in batches (GTA 6 came out after the model's training, so nothing
is guessed) and queued in state/facts.json; each run posts the next one.

  python -m splitfacts.main --dry-run         # make the Short into out/ without uploading
"""
from autoclip.usage import log_usage
import argparse
import asyncio
import datetime as dt
import json
import os
import random
import re
import subprocess
import sys
import tempfile

import yaml
from pydantic import BaseModel, Field

from autoclip import edit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, HALF = 1080, 1920, 960


class Fact(BaseModel):
    hook: str = Field(description="Spoken first line, max 12 words. Sounds like a real person starting to tell a "
                                  "friend something, NOT a template: vary it every time and almost never start "
                                  "with 'Did you know'")
    narration: str = Field(description="The rest of what the voice says: 45 to 70 words of plain spoken English, "
                                       "contractions, a little personality, ends on its own natural closing line")
    title: str = Field(description="YouTube title, max 70 characters, curiosity style, includes 'GTA 6'")
    banner: str = Field(description="Short white-box text shown at the top for the first seconds, max 28 characters")
    footage: str = Field(description="What gameplay would fit, e.g. 'driving in Vice City', 'police chase'")
    source_url: str = Field(description="The page this fact came from")


class FactBatch(BaseModel):
    facts: list[Fact]


class Script(BaseModel):
    hook: str
    narration: str


RESEARCH_PROMPT = """GTA 6 (Grand Theft Auto VI) is out now. Search the web (news sites, guides, Reddit, X posts
covered by news) for {n} surprising, real, verifiable GTA 6 details for a GTA 6 facts Shorts channel:
hidden details, realistic systems, easter eggs, map facts, wildlife, NPC behaviour, physics, records,
behind-the-scenes development facts. Only things you found in a source and that are about GTA 6 itself.
No story spoilers (missions, endings, character deaths), no glitches/exploits, nothing sexual.
Skip anything already used: {done}.
For each: the fact, a one-line why-it's-cool, what gameplay would show it, and the source URL."""

# Mochi 2026-12-05: a viewer called the channel "all AI". The script is the biggest tell, so it has to sound
# like a real GTA player talking, not a "Did you know" template.
STYLE = """How it must sound: a real GTA 6 player telling a friend something they just found out. Write it the
way people actually talk out loud:
- Every hook starts differently. Mix it up: a plain statement ("So the cops in GTA 6 remember your car."),
  a reaction ("Okay, this one actually surprised me."), a question, a "people keep missing this" line. Use
  "Did you know" at most once in the whole batch.
- Short and long sentences mixed, contractions, the odd "honestly", "like", "basically" or "which is wild",
  a tiny aside in the middle. One small opinion is good ("kind of genius", "slightly creepy").
- Say numbers the way a person would ("about two thousand", not "2,000+").
- Do not use these words: insane, mind-blowing, crazy detail, next level, game changer, unbelievable,
  little-known, secret detail, here's the thing, buckle up, let that sink in, level of detail.
- No greeting, no channel name, no emoji, no hashtags, no "subscribe" or "follow".
- End on a natural closing thought or a casual question to the viewer, never a slogan."""

FORMAT_PROMPT = """Turn these researched GTA 6 facts into voiceover scripts for a GTA 6 facts Shorts channel.
Put the most surprising part early. Keep only facts that name a source URL.

""" + STYLE + """

Research notes:
{notes}"""

REWRITE_PROMPT = """Rewrite this GTA 6 fact voiceover so it sounds like a real person talking, keeping every fact
exactly as it is (don't add new claims). Hook max 12 words, narration 45 to 70 words.

""" + STYLE + """

Hook: {hook}
Narration: {narration}
Source: {source}"""


def rewrite(cfg: dict, fact: "Fact") -> "Fact":
    """Facts queued before the Dec 2026 style change get their wording redone (facts stay the same)."""
    import anthropic
    try:
        s = anthropic.Anthropic().messages.parse(
            model=cfg["writer_model"], max_tokens=3000, output_config={"effort": "low"},
            messages=[{"role": "user", "content": REWRITE_PROMPT.format(
                hook=fact.hook, narration=fact.narration, source=fact.source_url)}],
            output_format=Script,
        ).parsed_output
        log_usage(s, "splitfacts.main.rewrite")
    except anthropic.APIError as e:
        print(f"script rewrite failed ({e}); keeping the old wording")
        return fact
    return fact.model_copy(update={"hook": s.hook, "narration": s.narration}) if s else fact


# ---------- facts queue ----------

def load_state(path: str) -> dict:
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"queue": [], "done": [], "posted": []}


def save_state(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def research(cfg: dict, done: list[str]) -> list[Fact]:
    import anthropic
    client = anthropic.Anthropic()
    model = cfg["writer_model"]
    messages = [{"role": "user", "content": RESEARCH_PROMPT.format(
        n=cfg.get("facts_per_batch", 10), done="; ".join(done[-40:]) or "none")}]
    tools = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 8}]
    resp = client.messages.create(model=model, max_tokens=16000, output_config={"effort": "medium"},
                                  messages=messages, tools=tools)
    log_usage(resp, "splitfacts.main.research")
    for _ in range(5):  # long searches pause; send them back to continue
        if resp.stop_reason != "pause_turn":
            break
        messages = messages[:1] + [{"role": "assistant", "content": resp.content}]
        resp = client.messages.create(model=model, max_tokens=16000, output_config={"effort": "medium"},
                                      messages=messages, tools=tools)
        log_usage(resp, "splitfacts.main.research")
    notes = "\n".join(b.text for b in resp.content if b.type == "text").strip()
    if not notes:
        return []
    batch = client.messages.parse(
        model=model, max_tokens=8000, output_config={"effort": "low"},
        messages=[{"role": "user", "content": FORMAT_PROMPT.format(notes=notes)}],
        output_format=FactBatch,
    ).parsed_output
    log_usage(batch, "splitfacts.main.research")
    return [f for f in (batch.facts if batch else []) if f.source_url.startswith("http")]


# ---------- voice with word timings ----------

def speak(text: str, out_mp3: str, v: dict) -> list[tuple[float, float, str]]:
    """The narration plus the time each word is spoken. Chatterbox (a free open-source voice built from a
    real human recording) first; the Edge voice if Chatterbox isn't installed or its audio looks wrong."""
    if v.get("engine") == "chatterbox":
        words = _speak_chatterbox(text, out_mp3, v)
        if words:
            return words
    return _speak_edge(text, out_mp3, v)


def _say_form(text: str) -> str:
    """How the voice should read it (captions come from what it actually said)."""
    text = re.sub(r"\bGTA ?(6|VI)\b", "G T A six", text)
    return text.replace("&", " and ")


def _sentences(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    out = []
    for p in parts:  # tiny fragments sound clipped on their own; glue them to the next sentence
        if out and len(out[-1].split()) < 4:
            out[-1] = f"{out[-1]} {p}"
        else:
            out.append(p)
    return out


def _whisper_words(path: str) -> list[tuple[float, float, str]]:
    from autoclip import captions
    _, words = captions.transcribe(path, model_size="small", language="en")
    out = []
    for w in words:
        t = w.text.strip().strip('"\'').rstrip(".,!?;:")
        if t:
            out.append((w.start, w.end, t))
    return out


def _speak_chatterbox(text: str, out_mp3: str, v: dict) -> list[tuple[float, float, str]] | None:
    py = os.environ.get("CHATTERBOX_PYTHON")
    if not py or not os.path.exists(py):
        print("chatterbox env missing; using the Edge voice")
        return None
    work = tempfile.mkdtemp(prefix="cbx-")
    lines = [_say_form(s) for s in _sentences(text)]
    with open(os.path.join(work, "lines.json"), "w") as f:
        json.dump(lines, f)
    script = os.path.join(ROOT, "scripts", "cbx_tts.py")
    try:
        subprocess.run([py, script, "--lines", os.path.join(work, "lines.json"), "--out-dir", work,
                        "--exaggeration", str(v.get("chatterbox_exaggeration", 0.5)),
                        "--cfg", str(v.get("chatterbox_cfg", 0.45)), "--seed", str(v.get("chatterbox_seed", 11))]
                       + (["--ref", v["chatterbox_ref"]] if v.get("chatterbox_ref") else []),
                       check=True, timeout=1500,
                       env={**os.environ, "HF_HOME": os.environ.get("CHATTERBOX_HF_HOME", os.path.expanduser("~/.cache/cbx-hf"))})
    except Exception as e:  # noqa: BLE001
        print(f"chatterbox failed ({e}); using the Edge voice")
        return None
    # Each sentence is checked on its own (the model now and then cuts a line short or rambles), then the
    # sentences are joined with slightly uneven pauses, like a person taking a breath.
    rng = random.Random(len(text))
    concat = []
    for i, line in enumerate(lines):
        wav = os.path.join(work, f"{i}.wav")
        if not os.path.exists(wav):
            print(f"chatterbox made no audio for line {i}; using the Edge voice")
            return None
        d, expected = edit.probe_duration(wav), len(line.split()) / 2.7
        if not (0.5 * expected <= d <= 2.3 * expected + 1.2):
            print(f"chatterbox line {i} is {d:.1f}s for ~{expected:.1f}s of words; using the Edge voice")
            return None
        concat.append(f"file '{wav}'")
        gap = os.path.join(work, f"gap{i}.wav")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", f"{rng.uniform(0.12, 0.34):.2f}", gap], check=True)
        concat.append(f"file '{gap}'")
    with open(os.path.join(work, "list.txt"), "w") as f:
        f.write("\n".join(concat[:-1]) + "\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(work, "list.txt"), "-ar", "24000", "-ac", "1",
                    "-af", "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9", "-b:a", "160k", out_mp3], check=True)
    words = _whisper_words(out_mp3)
    if len(words) < 0.6 * len(text.split()):
        print("couldn't time the chatterbox words; using the Edge voice")
        return None
    print("voice: chatterbox")
    return words


def _speak_edge(text: str, out_mp3: str, v: dict) -> list[tuple[float, float, str]]:
    """Edge voice + the exact time each word is spoken (for the one-word captions).

    Edge's service sometimes answers with no audio; try again, then fall back to similar voices.
    If no word timings come back, spread the words evenly over the audio.
    """
    import edge_tts

    async def run(voice, boundary):
        kw = {"boundary": "WordBoundary"} if boundary else {}
        tts = edge_tts.Communicate(text, voice, rate=v["edge_rate"], pitch=v["edge_pitch"], **kw)
        words = []
        with open(out_mp3, "wb") as f:
            async for chunk in tts.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    s = chunk["offset"] / 1e7
                    words.append((s, s + chunk["duration"] / 1e7, chunk["text"]))
        return words

    last = None
    for voice in [v["edge_voice"]] + v.get("fallback_voices", ["en-US-AndrewNeural", "en-US-BrianNeural"]):
        for boundary in (True, True, False):
            try:
                words = asyncio.run(run(voice, boundary))
            except TypeError:       # older edge-tts has no boundary option (it always sends words)
                continue
            except Exception as e:  # noqa: BLE001  (NoAudioReceived, network hiccups)
                last = e
                print(f"edge voice {voice} failed ({type(e).__name__}); retrying")
                continue
            if not words:
                toks = text.split()
                d = edit.probe_duration(out_mp3)
                step = d / max(1, len(toks))
                words = [(i * step, (i + 1) * step, t.strip(".,!?")) for i, t in enumerate(toks)]
            print(f"voice: {voice}")
            return words
    raise RuntimeError(f"no Edge voice worked: {last}")


# ---------- captions ----------

def _ts(t: float) -> str:
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _esc(s: str) -> str:
    return s.replace("\\", "").replace("{", "(").replace("}", ")")


def _ascii(s: str) -> str:
    """Drop emoji: the caption font has no emoji glyphs and would draw empty boxes."""
    return "".join(ch for ch in s if ord(ch) < 0x2000).strip()


def build_ass(path: str, words, banner: str, dur: float, lead: float) -> str:
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        "Style: Word,Montserrat Black,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1",
        "Style: Hot,Montserrat Black,118,&H0000E5FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1",
        "Style: Banner,Montserrat ExtraBold,64,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,18,0,8,80,80,150,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 0,{_ts(0)},{_ts(min(dur, 3.2))},Banner,,0,0,0,,{{\\fad(0,250)}}{_esc(_ascii(banner))}",
    ]
    pop = r"{\pos(540,500)\fscx125\fscy125\t(0,90,\fscx100\fscy100)}"  # middle of the top half, above streamers' own subtitles
    for i, (s, e, w) in enumerate(words):
        nxt = words[i + 1][0] if i + 1 < len(words) else e + 0.4
        end = max(e, nxt)
        style = "Hot" if (any(ch.isdigit() for ch in w) or w.isupper() and len(w) > 1) else "Word"
        size = "" if len(w) <= 9 else f"\\fs{max(60, int(118 * 9 / len(w)))}"  # long tokens like "3.79 BILLION" shrink to fit
        lines.append(f"Dialogue: 1,{_ts(s + lead)},{_ts(end + lead)},{style},,0,0,0,,{pop[:-1]}{size}}}{_esc(w.upper())}")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path


# ---------- render ----------

def _has_audio(path: str) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def render(top_src: str, bottom_src: str, voice_mp3: str, ass_path: str, out: str, dur: float, lead: float,
           top_start: float = 0.0, bottom_start: float = 0.0, game_volume: float = 0.0) -> str:
    """Top + bottom stacked, captions on top. game_volume > 0 keeps the top clip's own game sound very quiet
    under the voice, so it doesn't feel like a silent slideshow with a voice over it."""
    ass = ass_path.replace("\\", "/").replace(":", "\\:")
    ms = int(lead * 1000)
    v = (f"[0:v]scale={W}:{HALF}:force_original_aspect_ratio=increase,crop={W}:{HALF},setsar=1,fps=30[top];"
         # zoomed in a bit so a streamer's facecam or chat in the corner is cropped off
         f"[1:v]scale={int(W * 1.3)}:{int(HALF * 1.3)}:force_original_aspect_ratio=increase,crop={W}:{HALF},setsar=1,fps=30[bot];"
         f"[top][bot]vstack=inputs=2[st];"
         f"[st]drawbox=x=0:y={HALF - 3}:w={W}:h=6:color=black@0.9:t=fill[base];"
         f"[base]ass='{ass}'[vout]")
    a = f"[2:a]adelay={ms}|{ms},volume=1.5,apad=whole_dur={dur:.2f}[vo]"
    if game_volume > 0 and _has_audio(top_src):
        a += (f";[0:a]highpass=f=120,lowpass=f=9000,volume={game_volume:.2f},aformat=channel_layouts=stereo[bed];"
              f"[vo]aformat=channel_layouts=stereo[vo2];[vo2][bed]amix=inputs=2:duration=first:normalize=0[aout]")
    else:
        a += ";[vo]anull[aout]"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-stream_loop", "-1", "-ss", f"{top_start:.2f}", "-i", top_src,
         "-stream_loop", "-1", "-ss", f"{bottom_start:.2f}", "-i", bottom_src, "-i", voice_mp3,
         "-filter_complex", v + ";" + a, "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.2f}",
         "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out],
        check=True,
    )
    return out


# Most videos just end on the script's own closing line, like a person would. Sometimes a casual nudge.
ENDINGS = ["", "", "", "Anyway, I'll keep digging for more of these.", "Be honest, did you know that one?"]


def _start(src: str, dur: float) -> float:
    n = edit.probe_duration(src)
    return random.uniform(0, n - dur) if n > dur else 0.0


def make(cfg: dict, fact: Fact, top_src: str, work: str, out_path: str, seed: int | None = None,
         bottom_src: str | None = None) -> dict:
    ending = random.choice(cfg.get("endings", ENDINGS))
    said = " ".join(x for x in (fact.hook, fact.narration, ending) if x)
    mp3 = os.path.join(work, "voice.mp3")
    words = speak(said, mp3, cfg["voice"])
    lead = 0.25
    dur = min(58.0, edit.probe_duration(mp3) + lead + 0.6)
    if not bottom_src:
        from . import parkour  # only needed for the fallback (pulls in numba)
    bottom = bottom_src or parkour.make(os.path.join(work, "parkour.mp4"), seconds=dur + 0.5, seed=seed)
    ass = build_ass(os.path.join(work, "words.ass"), words, fact.banner, dur, lead)
    render(top_src, bottom, mp3, ass, out_path, dur, lead, _start(top_src, dur),
           _start(bottom, dur) if bottom_src else 0.0, float(cfg.get("game_volume", 0.0)))
    return {"duration": round(dur, 1), "ending": ending, "spoken": said,
            "bottom": "gameplay" if bottom_src else "parkour"}


# ---------- one run ----------

def pick_clip(cfg: dict, used: set[str]):
    """Gameplay clips for the top half. Story cutscenes are left out (spoilers get taken down by Rockstar)."""
    from autoclip import twitch
    from autoclip.main import ADULT_WORDS, SPOILER_WORDS
    allc = [c for c in twitch.top_clips(cfg)
            if c.duration >= 12 and not SPOILER_WORDS.search(c.title) and not ADULT_WORDS.search(c.title)]
    clips = [c for c in allc if twitch.eligible(c, cfg, used)] or allc
    return clips[:15]


def choose_clip(cfg: dict, fact: Fact, clips: list):
    from types import SimpleNamespace
    from autoclip import listicle
    import anthropic
    hint = SimpleNamespace(caption=fact.hook, footage=fact.footage + " (open-world gameplay only, never a story cutscene)")
    return clips[listicle._pick_footage(anthropic.Anthropic(), cfg["writer_model"], hint, clips)]


class BottomPick(BaseModel):
    index: int = Field(description="Number of the best clip, or -1 if none of them is usable")
    reason: str


def _thumbs(path: str) -> list[str]:
    import base64
    n = edit.probe_duration(path)
    out = []
    for f in (0.2, 0.5, 0.8):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{n * f:.2f}", "-i", path, "-frames:v", "1",
                              "-vf", "scale=480:-2", "-f", "image2", "-c:v", "mjpeg", "-q:v", "5", "-"],
                             capture_output=True).stdout
        if raw:
            out.append(base64.b64encode(raw).decode())
    return out


def choose_bottom(cfg: dict, clips: list, top, work: str):
    """Real GTA 6 gameplay for the bottom half (Mochi 2026-12-05: the code-drawn parkour looked AI-made).
    A different streamer's clip from the top one. Titles say little about what's on screen, so a few
    candidates are downloaded and Claude looks at frames of each: bright, moving gameplay wins; dark scenes,
    big facecams/overlays, menus and cutscenes are out. Returns (clip, local file) or (None, None)."""
    from autoclip import twitch
    import anthropic
    pool = [c for c in clips if c.id != top.id and c.broadcaster_login != top.broadcaster_login]
    pool = ([c for c in pool if c.duration >= 20] or pool)[:4]  # long enough not to loop visibly
    cands = []
    for c in pool:
        try:
            path = twitch.download(c, os.path.join(work, f"b-{c.id}.mp4"))
        except Exception as e:  # noqa: BLE001
            print(f"couldn't download {c.id} ({e})")
            continue
        thumbs = _thumbs(path)
        if thumbs:
            cands.append((c, path, thumbs))
    if not cands:
        return None, None
    content = [{"type": "text", "text":
                "Pick the best background gameplay for the BOTTOM half of a GTA 6 facts Short (shown zoomed in "
                "1.3x, centre-cropped to a wide strip). Want: bright daytime, steady motion like driving, "
                "cruising, running or a chase, the game filling the screen. Not usable: dark/night scenes you "
                "can barely see, a big facecam or streamer overlay/banner covering the middle or bottom, menus, "
                "maps, loading or death screens, cutscenes, anything sexual or gory. Three frames per clip."}]
    for i, (c, _, thumbs) in enumerate(cands):
        content.append({"type": "text", "text": f"Clip {i}: {c.title}"})
        content += [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": t}}
                    for t in thumbs]
    try:
        pick = anthropic.Anthropic().messages.parse(
            model=cfg["writer_model"], max_tokens=3000, output_config={"effort": "low"},
            messages=[{"role": "user", "content": content}], output_format=BottomPick).parsed_output
        log_usage(pick, "splitfacts.main.choose_bottom")
    except anthropic.APIError as e:
        print(f"bottom pick failed ({e}); using parkour")
        return None, None
    if not pick or not 0 <= pick.index < len(cands):
        print(f"no clean bottom gameplay ({pick.reason if pick else 'no answer'}); using parkour")
        return None, None
    print(f"bottom gameplay: {cands[pick.index][0].title} ({pick.reason})")
    return cands[pick.index][0], cands[pick.index][1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.facts.yaml")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--top-video", help="Use this local file for the top half instead of a Twitch clip (testing)")
    ap.add_argument("--classic", action="store_true",
                    help="Old look (Edge voice, parkour, template script) for a before/after comparison; implies --dry-run")
    ap.add_argument("--bottom-video", help="Use this local file for the bottom half (testing)")
    a = ap.parse_args()
    with open(os.path.join(ROOT, a.config)) as f:
        cfg = yaml.safe_load(f)
    if a.classic:
        a.dry_run = True
        cfg.update(bottom="parkour", game_volume=0, endings=["Follow for more GTA 6 facts."])
        cfg["voice"]["engine"] = "edge"
    if not a.dry_run and not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        print("facts channel not connected yet (secret YOUTUBE_REFRESH_TOKEN_FACTS is missing); skipping")
        return 0
    state_path = os.path.join(ROOT, cfg["state_file"])
    data = load_state(state_path)

    if not data["queue"]:
        print("researching a new batch of facts")
        facts = research(cfg, data["done"])
        if not facts:
            print("fact research came back empty; skipping this slot")
            return 0
        data["queue"] = [{**x.model_dump(), "script_v": 2} for x in facts]
        save_state(state_path, data)
        for x in facts:
            print(f"  - {x.title} | {x.source_url}")
    if data["queue"][0].get("script_v", 1) < 2 and not a.classic:
        data["queue"][0] = {**rewrite(cfg, Fact(**data["queue"][0])).model_dump(), "script_v": 2}
        save_state(state_path, data)
    fact = Fact(**data["queue"][0])

    work = tempfile.mkdtemp(prefix="facts-")
    clip = bottom_clip = None
    bottom = a.bottom_video
    if a.top_video:
        top = a.top_video
    else:
        from autoclip import twitch
        used = {p.get(k) for p in data["posted"] for k in ("footage_clip", "bottom_clip")}
        clips = pick_clip(cfg, used)
        if not clips:
            print("no GTA 6 Twitch clips for the top half right now; skipping")
            return 0
        clip = choose_clip(cfg, fact, clips)
        top = twitch.download(clip, os.path.join(work, f"{clip.id}.mp4"))
        if cfg.get("bottom", "gameplay") == "gameplay" and not bottom:
            try:
                bottom_clip, bottom = choose_bottom(cfg, clips, clip, work)
            except Exception as e:  # noqa: BLE001  (fall back to the parkour rather than skip the slot)
                print(f"bottom gameplay failed ({e}); using parkour")
                bottom_clip = bottom = None

    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    n = len(data["posted"]) + 1
    out = os.path.join(ROOT, "out", f"fact-{n}{'-before' if a.classic else ''}.mp4")
    info = make(cfg, fact, top, work, out, seed=random.randrange(10**6), bottom_src=bottom)
    print(f"made {out} ({info['duration']}s): {fact.title}")

    credit = f"\nTop gameplay: {clip.broadcaster_name} on Twitch https://twitch.tv/{clip.broadcaster_login}" if clip else ""
    if bottom_clip:
        credit += f"\nBottom gameplay: {bottom_clip.broadcaster_name} on Twitch https://twitch.tv/{bottom_clip.broadcaster_login}"
    elif not bottom:
        credit += "\nParkour gameplay: made by us."
    description = (f"{fact.hook} {fact.narration}\n{credit}\nSource: {fact.source_url}\n"
                   f"\n#GTA6 #GTAVI #GTA6Facts #Shorts")
    tags = cfg["youtube"]["base_tags"] + [c.broadcaster_name for c in (clip, bottom_clip) if c]
    if a.dry_run:
        print("dry run: not uploading")
        return 0
    if not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        print("facts channel not connected yet (YOUTUBE_REFRESH_TOKEN_FACTS missing); not uploading")
        return 0
    from autoclip import youtube
    try:
        vid = youtube.upload(out, fact.title, description, tags, cfg["youtube"],
                             synthetic_label=cfg.get("synthetic_label", False))
    except youtube.UploadLimitReached:
        print("YouTube daily upload limit reached; this fact will be posted in a later slot")
        return 0
    print(f"uploaded https://youtube.com/shorts/{vid}")
    data["queue"].pop(0)
    data["done"].append(fact.title)
    data["posted"].append({"video_id": vid, "title": fact.title, "hook": fact.hook, "source_url": fact.source_url,
                           "footage_clip": clip.id if clip else None, "streamer": clip.broadcaster_login if clip else None,
                           "bottom_clip": bottom_clip.id if bottom_clip else None, "bottom": info["bottom"],
                           "voice": cfg["voice"].get("engine", "edge"), "script_v": 2,
                           "ending": info["ending"], "duration": info["duration"], "format": "facts",
                           "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    save_state(state_path, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
