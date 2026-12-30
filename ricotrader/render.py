"""Render an animated Rico Neon trading Short (1080x1920) from an episode JSON.

Episode JSON:
{
  "date": "2026-11-20",
  "voice": "en-US-BrianMultilingualNeural",
  "scenes": [
    {"say": "words Rico speaks", "mood": "hype|pain|calm|deep",
     "visual": {"type": "stat|trade|compare|line|lesson|quote|outro", ...}}
  ]
}
Everything on screen is drawn here with code (flat cartoon), so no AI image model is involved.

Usage: python -m ricotrader.render episode.json out.mp4
"""
import asyncio
import json
import math
import os
import re
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
PINK = (255, 20, 180)
CYAN = (0, 229, 255)
YELLOW = (255, 214, 64)
GREEN = (40, 230, 120)
RED = (255, 64, 88)
WHITE = (255, 255, 255)
NIGHT_TOP = (14, 6, 36)
NIGHT_MID = (54, 14, 84)
SKIN = (222, 170, 126)
SKIN_D = (190, 136, 96)
HAIR = (22, 14, 26)
SHIRT = (0, 168, 160)
MOOD_COLOR = {"hype": GREEN, "pain": RED, "calm": CYAN, "deep": (170, 110, 255)}
COLORS = {"green": GREEN, "red": RED, "cyan": CYAN, "pink": PINK, "yellow": YELLOW, "white": WHITE}

FONT_DIRS = ["/usr/share/fonts", os.path.expanduser("~/.fonts"), "assets/fonts"]
_font_cache = {}


def _find_font(names):
    for d in FONT_DIRS:
        for root, _, files in os.walk(d):
            for n in names:
                if n in files:
                    return os.path.join(root, n)
    raise FileNotFoundError(f"none of {names} installed")


def font(kind, size):
    key = (kind, size)
    if key not in _font_cache:
        names = {
            "black": ["InterDisplay-Black.otf", "Inter-Black.otf", "Montserrat-Black.ttf", "DejaVuSans-Bold.ttf"],
            "bold": ["InterDisplay-ExtraBold.otf", "Inter-ExtraBold.otf", "Montserrat-ExtraBold.ttf", "DejaVuSans-Bold.ttf"],
            "medium": ["InterDisplay-Medium.otf", "Inter-Medium.otf", "Montserrat-Medium.ttf", "DejaVuSans.ttf"],
            "serif": ["LiberationSerif-BoldItalic.ttf", "DejaVuSerif-BoldItalic.ttf", "DejaVuSerif-Bold.ttf"],
        }[kind]
        _font_cache[key] = ImageFont.truetype(_find_font(names), size)
    return _font_cache[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# ---------------------------------------------------------------- voice

async def _tts(text, voice, path, rate="+6%", pitch="+0Hz"):
    if os.environ.get("RICO_FAKE_TTS"):  # offline preview: buzzing tone + evenly timed words
        ws = text.split()
        dur = 0.32 * len(ws)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        f"aevalsrc=0.3*sin(2*PI*180*t)*abs(sin(2*PI*3*t)):s=24000:d={dur}", path], check=True)
        return [{"t": i * 0.32, "d": 0.3, "w": w} for i, w in enumerate(ws)]
    import edge_tts
    words = []
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    with open(path, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"t": chunk["offset"] / 1e7, "d": chunk["duration"] / 1e7, "w": chunk["text"]})
    return words


_CBX_REF = {}
CBX_REF_LINE = ("Hey guys, welcome back to the stream. So today was a wild one in the market, and honestly I have a "
                "lot to tell you, so grab a coffee and let's go through every single trade together.")


def _cbx_line(text, voice, out_mp3):
    """Mochi 2026-12-01: the Edge voice sounded robotic. Chatterbox (free, open-source) copies the Edge voice's
    sound but speaks with natural emotion. Returns the mp3 path, or None to keep the Edge take."""
    py = os.environ.get("CHATTERBOX_PYTHON")
    if not py or not os.path.exists(py) or os.environ.get("RICO_FAKE_TTS"):
        return None
    if voice not in _CBX_REF:
        d = os.path.dirname(out_mp3)
        ref_mp3, ref_wav = os.path.join(d, "cbx-ref.mp3"), os.path.join(d, "cbx-ref.wav")
        asyncio.run(_tts(CBX_REF_LINE, voice, ref_mp3, "+0%", "+0Hz"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ref_mp3, "-ar", "24000", "-ac", "1", ref_wav], check=True)
        _CBX_REF[voice] = ref_wav
    script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "cbx_tts.py")
    expected = max(1, len(text.split())) / 2.6
    for seed in (7, 21):
        wav = out_mp3 + ".wav"
        try:
            subprocess.run([py, script, "--ref", _CBX_REF[voice], "--out", wav, "--text", text,
                            "--exaggeration", "0.55", "--cfg", "0.45", "--seed", str(seed)], check=True, timeout=600)
            dur = probe_duration(wav)
        except Exception as e:  # noqa: BLE001
            print(f"chatterbox failed ({e}); keeping the Edge voice for this line")
            return None
        if 0.55 * expected <= dur <= 2.2 * expected + 1.5:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-b:a", "160k", out_mp3], check=True)
            return out_mp3
        print(f"chatterbox gave {dur:.1f}s for ~{expected:.1f}s of text (seed {seed}); retrying")
    return None


def _cbx_ref(voice, work):
    """A natural Chatterbox reading of the reference line in this voice (used as the target for conversion)."""
    key = ("nat", voice)
    if key in _CBX_REF:
        return _CBX_REF[key]
    out = _cbx_line(CBX_REF_LINE, voice, os.path.join(work, "cbx-nat-ref.mp3"))
    if not out:
        return None
    wav = os.path.join(work, "cbx-nat-ref.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-ar", "24000", "-ac", "1", wav], check=True)
    _CBX_REF[key] = wav
    return wav


def revoice(wav_in, work, voice="en-US-AvaMultilingualNeural"):
    """Mochi 2026-12-01: Rica's voice from the Grok clips sounded robotic. Convert it to the natural voice,
    keeping the timing so lip-sync holds. Returns the new wav path, or wav_in if conversion isn't available."""
    py = os.environ.get("CHATTERBOX_PYTHON")
    if not py or not os.path.exists(py) or os.environ.get("RICA_REVOICE", "1") == "0":
        return wav_in
    ref = _cbx_ref(voice, work)
    if not ref:
        return wav_in
    script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "cbx_vc.py")
    out = wav_in.replace(".wav", ".vc.wav")
    try:
        subprocess.run([py, script, "--src", wav_in, "--ref", ref, "--out", out], check=True, timeout=600)
        if abs(probe_duration(out) - probe_duration(wav_in)) > 0.6:
            print("voice conversion changed the length; keeping the clip's own voice")
            return wav_in
        fixed = wav_in.replace(".wav", ".nat.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-ar", "48000", "-ac", "1",
                        "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", fixed], check=True)
        return fixed
    except Exception as e:  # noqa: BLE001
        print(f"voice conversion failed ({e}); keeping the clip's own voice")
        return wav_in


def speak_line(text, voice, mp3, rate="+0%", pitch="+0Hz"):
    """Edge first (also the fallback), then the natural Chatterbox take with Whisper word timings."""
    ws = asyncio.run(_tts(text, voice, mp3, rate, pitch))
    nat = _cbx_line(text, voice, mp3 + ".cbx.mp3")
    if nat:
        s0, e0 = _speech_span(nat)
        os.replace(nat, mp3)
        return _clip_words(mp3, text, s0, e0)
    return ws


def fill_sound(work, voice="en-US-JennyNeural", speak=True):
    """Our own order-filled alert: a quick two-note chime, then a short 'Order filled.' in an app-alert voice."""
    chime = os.path.join(work, "chime.wav")
    expr = ("0.55*sin(2*PI*1318.5*t)*exp(-28*t)*lt(t,0.12)"
            "+0.6*sin(2*PI*1760*(t-0.1))*exp(-9*(t-0.1))*gte(t,0.1)"
            "+0.18*sin(2*PI*3520*(t-0.1))*exp(-14*(t-0.1))*gte(t,0.1)")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "aevalsrc=" + expr.replace(",", "\\,") + ":s=48000:d=0.7",
                    "-ac", "1", chime], check=True)
    if os.environ.get("RICO_FAKE_TTS") or not speak:
        return chime
    said = os.path.join(work, "filled.mp3")
    asyncio.run(_tts("Order filled.", voice, said, "+0%", "+0Hz"))
    out = os.path.join(work, "fill_sfx.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", chime, "-i", said, "-filter_complex",
                    "[1:a]adelay=330|330,aresample=48000,volume=0.8[v];[0:a][v]amix=inputs=2:normalize=0[o]",
                    "-map", "[o]", "-ac", "1", out], check=True)
    return out


def add_music(wav, parts, total, work, below_voice_db=14.0):
    """Mix Rica's own music (ricotrader/score.py) under the finished voice track: its loudest moments sit
    `below_voice_db` under her voice peak, and about 10 dB lower again while she speaks. `parts` is
    [(start, length, she_speaks), ...]. If anything fails the voice track is returned unchanged."""
    try:
        from ricotrader import score
        bed = score.make(os.path.join(work, "score.wav"), total, parts)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "volumedetect", "-f", "null", "-"],
                           capture_output=True, text=True)
        peaks = re.findall(r"max_volume:\s*(-?[\d.]+)", r.stderr)
        gain = (float(peaks[-1]) if peaks else -3.0) - float(below_voice_db)
        out = os.path.join(work, "voice-music.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-i", bed, "-filter_complex",
                        f"[1:a]aresample=48000,volume={gain:.1f}dB[m];[0:a]aresample=48000[v];"
                        "[v][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[o]",
                        "-map", "[o]", "-ac", "1", out], check=True)
        print(f"music: mixed in at {gain:.1f} dB")
        return out
    except Exception as e:  # noqa: BLE001 - music is a bonus; never lose a Short over it
        print(f"music could not be added ({type(e).__name__}: {str(e)[:200]}); going on without it")
        return wav


def mix_sfx(wav, sfx, times, work, duck=0.45):
    """Lay the alert over the voice track at each time; the voice dips while it plays."""
    if not times:
        return wav
    out = os.path.join(work, "voice_sfx.wav")
    inputs = ["-i", wav] + sum([["-i", sfx] for _ in times], [])
    # smooth dip (fade 0.12 s in/out) so the voice never jumps in level
    env = "*".join(f"(1-{1 - duck}*clip(min((t-{t0 - 0.12:.2f})/0.12,({t0 + 1.4:.2f}-t)/0.12),0,1))" for t0 in times)
    filt = [f"[0:a]aresample=48000,volume='{env}':eval=frame:precision=float[v]"]
    for k, t0 in enumerate(times):
        filt.append(f"[{k + 1}:a]adelay={int(t0 * 1000)}|{int(t0 * 1000)}[s{k}]")
    filt.append("[v]" + "".join(f"[s{k}]" for k in range(len(times))) +
                f"amix=inputs={len(times) + 1}:normalize=0:duration=first[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[o]", "-ac", "1", out], check=True)
    return out


def probe_duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", path])
    return float(out.strip())


def build_audio(scenes, voice, work):
    """Speak every scene, join with short pauses. Returns (wav path, per-scene timing, word list)."""
    parts, timeline, words, t = [], [], [], 0.35
    # delivery per mood, so the host doesn't read every line in the same flat tone
    # (rate, pitch, pause after). Pitch stays small: big pitch shifts make the neural voice glitch.
    # Any rate/pitch change makes the neural voice warble, so delivery stays natural and only the pauses vary.
    style = {"hype": ("+0%", "+0Hz", 0.15), "pain": ("+0%", "+0Hz", 0.45), "calm": ("+0%", "+0Hz", 0.3),
             "deep": ("+0%", "+0Hz", 0.6)}
    for i, sc in enumerate(scenes):
        mp3 = os.path.join(work, f"s{i}.mp3")
        rate, pitch, gap = style.get(sc.get("mood", "calm"), style["calm"])
        rate, pitch, gap = sc.get("rate", rate), sc.get("pitch", pitch), sc.get("pause", gap)
        ws = speak_line(sc["say"], voice, mp3, rate, pitch)
        dur = probe_duration(mp3)
        timeline.append((t, t + dur))
        words += [{**w, "t": w["t"] + t, "scene": i} for w in ws]
        parts.append((mp3, t))
        t += dur + gap
    total = t + 0.6
    wav = os.path.join(work, "voice.wav")
    inputs, filt = [], []
    for k, (mp3, start) in enumerate(parts):
        inputs += ["-i", mp3]
        filt.append(f"[{k}:a]aresample=48000,afade=t=in:d=0.015,areverse,afade=t=in:d=0.04,areverse,"
                    f"adelay={int(start * 1000)}|{int(start * 1000)}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[out]", "-t", f"{total:.2f}", "-ac", "1", wav], check=True)
    return wav, timeline, words, total


def _speech_span(path):
    """(start, end) of speech in a clip's audio, from ffmpeg silencedetect."""
    dur = probe_duration(path)
    out = subprocess.run(["ffmpeg", "-i", path, "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    s0 = ends[0] if starts and starts[0] < 0.05 and ends else 0.0
    e0 = starts[-1] if starts and (len(ends) < len(starts) or ends[-1] >= dur - 0.05) else dur
    return s0, max(s0 + 0.5, e0)


def _script_words(ws, text, norm, difflib):
    """Captions show the script's words (never an extra word Whisper heard, like a doubled 'GREEN.'),
    timed by the Whisper words they line up with; unmatched script words are spread between neighbours."""
    heard, hidx = [], []
    for i, w in enumerate(ws):
        for tok in norm(w["w"]):
            heard.append(tok); hidx.append(i)
    toks = text.split()
    want, widx = [], []
    for j, w in enumerate(toks):
        for tok in norm(w):
            want.append(tok); widx.append(j)
    times = [None] * len(toks)
    for a, b, n in difflib.SequenceMatcher(None, heard, want, autojunk=False).get_matching_blocks():
        for k in range(n):
            j, w = widx[b + k], ws[hidx[a + k]]
            if times[j] is None:
                times[j] = (w["t"], w["d"])
    known = [j for j, x in enumerate(times) if x]
    if not known:
        return ws
    for j in range(len(toks)):
        if times[j] is None:
            prev = max([k for k in known if k < j], default=None)
            nxt = min([k for k in known if k > j], default=None)
            if prev is not None and nxt is not None:
                t0 = times[prev][0] + times[prev][1]
                t = t0 + (times[nxt][0] - t0) * (j - prev) / (nxt - prev)
            elif prev is not None:
                t = times[prev][0] + times[prev][1] + 0.3 * (j - prev - 1)
            else:
                t = max(0.0, times[nxt][0] - 0.3 * (nxt - j))
            times[j] = (t, 0.25)
    return [{"t": t, "d": d, "w": w} for (t, d), w in zip(times, toks)]


def _clip_words(path, text, s0, e0):
    """Word timings for captions: Whisper on the clip's own audio when available, else spread evenly."""
    try:
        from faster_whisper import WhisperModel
        global _WHISPER
        _WHISPER = globals().get("_WHISPER") or WhisperModel("base.en", device="cpu", compute_type="int8")
        import numpy as np                       # decode with ffmpeg ourselves (PyAV versions break faster-whisper's loader)
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
        audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        segs, _ = _WHISPER.transcribe(audio, word_timestamps=True, initial_prompt=text)
        ws = [{"t": w.start, "d": max(0.1, w.end - w.start), "w": w.word.strip()} for sg in segs for w in sg.words]
        for i in range(len(ws) - 1, 0, -1):      # whisper splits "thirty-six" into "thirty" + "-six": join them back
            if ws[i]["w"].startswith("-") or ws[i - 1]["w"].endswith("-"):
                a, b = ws[i - 1], ws.pop(i)
                a["w"] = a["w"].rstrip("-") + "-" + b["w"].lstrip("-")
                a["d"] = max(0.1, b["t"] + b["d"] - a["t"])
        import difflib
        norm = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower().replace("-", " ")).split()
        heard, want = norm(" ".join(w["w"] for w in ws)), norm(text)
        ratio = difflib.SequenceMatcher(None, heard, want).ratio()
        if ws and ratio >= 0.75 and all(s0 - 0.5 <= w["t"] <= e0 + 0.5 for w in ws):
            return _script_words(ws, text, norm, difflib)
        print(f"whisper text didn't match the line ({ratio:.2f}) for {path}: spreading the line over the speech")
    except Exception as e:                       # noqa: BLE001  (no whisper locally: fall back)
        print("whisper unavailable:", e)
    toks = text.split()
    step = (e0 - s0) / max(1, len(toks))
    return [{"t": s0 + i * step, "d": step * 0.9, "w": w} for i, w in enumerate(toks)]


def _tiny_frames(path, fps=10):
    """Small grey frames of a clip, to find the moment her pose is closest to the shared start pose."""
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=48:27,format=gray",
                                   "-f", "rawvideo", "-"])
    n = 48 * 27
    return [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)], fps


def _best_cut(path, lo, hi, cf=0.0):
    """Time in [lo, hi] (seconds from clip_from) whose frame is closest to the clip's first frame.
    Every Grok clip starts from the same base photo, so cutting there makes the next clip's start match: no pose jump."""
    try:
        fr, fps = _tiny_frames(path)
        ref = fr[0]
        best, bt = None, hi
        for k in range(int((cf + lo) * fps), min(len(fr), int((cf + hi) * fps) + 1)):
            d = sum(abs(x - y) for x, y in zip(fr[k], ref))
            if best is None or d < best:
                best, bt = d, k / fps - cf
        return max(lo, min(hi, bt))
    except Exception as e:
        print("best_cut failed:", e)
        return hi


def _face_frames(path, fps=10):
    """Grey frames of just her head/face area (centre of the webcam), so expression and hand changes count."""
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-vf",
                                   f"fps={fps},crop=iw*0.4:ih*0.75:iw*0.3:0,scale=64:80,format=gray", "-f", "rawvideo", "-"])
    n = 64 * 80
    return [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)], fps


def auto_start(path, s0=None, dur=None):
    """Where a clip should start so the cut never opens on the shared base photo (Rica's default smile).
    Every Grok clip begins from the same still, so frame 0 always looks the same: start once she is already moving
    (pose clearly away from frame 0), but before her first word for speaking clips."""
    try:
        fr, fps = _face_frames(path)
    except Exception as e:
        print("auto_start failed:", e); return 0.0
    ref = fr[0]
    d = [sum(abs(x - y) for x, y in zip(f, ref)) / len(f) for f in fr]
    hi = (s0 - 0.12) if s0 is not None else len(fr) / fps - (dur or 6) - 0.2
    ks = [k for k in range(int(1.0 * fps), int(hi * fps) + 1) if k < len(d)]
    if not ks:
        return max(0.0, hi)
    top = max(d[k] for k in ks)          # the pose furthest from the base photo, earliest one if several are close
    return max(ks, key=lambda k: (d[k], -k)) / fps


START_MIN_DIFF = 12      # face-area grey difference from the base photo that reads as "a different pose"


def start_diff(path, cf):
    """How far the frame at clip_from is from the base photo (frame 0). Used by QA."""
    fr, fps = _face_frames(path)
    k = min(len(fr) - 1, int(round(cf * fps)))
    return sum(abs(x - y) for x, y in zip(fr[k], fr[0])) / len(fr[0]), fr[k]


def resolve_starts(scenes):
    """Fill in clip_from for every scene clip (auto unless a number is given)."""
    for sc in scenes:
        if not sc.get("clip") or isinstance(sc.get("clip_from"), (int, float)):
            continue
        s0 = None if sc.get("quiet") else _speech_span(sc["clip"])[0]
        sc["clip_from"] = round(auto_start(sc["clip"], s0, float(sc.get("dur", 6))), 2)


def build_audio_clips(scenes, work):
    """Voice from each scene's own lip-synced video clip (Rica actually saying the line).
    Each clip plays from its start; the scene ends shortly after her speech ends."""
    parts, timeline, words, t = [], [], [], 0.35
    gaps = {"hype": 0.15, "pain": 0.35, "calm": 0.25, "deep": 0.45}
    for i, sc in enumerate(scenes):
        if sc.get("quiet"):            # Rica idle on screen (phone, leaning back): no voice, chart plays out
            cf = float(sc.get("clip_from", 0))
            full = probe_duration(sc["clip"]) - cf
            want = min(float(sc.get("dur", 6)), full)
            dur = want
            wav_i = os.path.join(work, f"c{i}.wav")      # her room sound / soft music from the idle clip, quieter
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{cf:.3f}", "-i", sc["clip"], "-vn", "-t", f"{dur:.3f}", "-ac", "1", "-ar", "48000",
                            "-af", "afade=t=in:d=0.3,afade=t=out:st=%.3f:d=0.4" % max(0, dur - 0.4), wav_i], check=True)
            parts.append((wav_i, t))
            timeline.append((t, t + dur))
            t += dur + sc.get("pause", 0.1)
            continue
        s0, e0 = _speech_span(sc["clip"])
        cf = float(sc.get("clip_from", 0))
        cdur = probe_duration(sc["clip"])
        end = min(cdur, e0 + 0.35, float(sc.get("clip_to", cdur))) - cf          # scene length, counted from clip_from (clip_to trims a bad tail)
        wav_i = os.path.join(work, f"c{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{cf:.3f}", "-i", sc["clip"], "-vn", "-t", f"{end:.3f}", "-ac", "1",
                        "-ar", "48000", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=out:st=%.3f:d=0.12" % max(0, end - 0.12), wav_i], check=True)
        wav_i = revoice(wav_i, work)
        timeline.append((t, t + end))
        words += [{**w, "t": w["t"] - cf + t, "scene": i} for w in _clip_words(sc["clip"], sc["say"], s0, e0)]
        parts.append((wav_i, t))
        t += end + sc.get("pause", gaps.get(sc.get("mood", "calm"), 0.25))
    total = t + 0.6
    wav = os.path.join(work, "voice.wav")
    inputs, filt = [], []
    for k, (w, start) in enumerate(parts):
        inputs += ["-i", w]
        filt.append(f"[{k}:a]adelay={int(start * 1000)}|{int(start * 1000)}[a{k}]")
    filt.append("".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[out]", "-t", f"{total:.2f}", "-ac", "1", wav], check=True)
    return wav, timeline, words, total


def loudness_per_frame(wav, n_frames):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"])
    import array
    a = array.array("h", raw)
    per = 16000 // FPS
    out = []
    for f in range(n_frames):
        seg = a[f * per:(f + 1) * per]
        out.append(math.sqrt(sum(x * x for x in seg) / len(seg)) / 32768 if seg else 0)
    peak = max(out) or 1
    return [min(1.0, v / (peak * 0.55)) for v in out]


# ---------------------------------------------------------------- Rico (flat cartoon, drawn at 2x then scaled)

RICO_W, RICO_H, S = 700, 640, 2
_rico_cache = {}


def rico(mouth, mood):
    """mouth: 0..5 openness level. Cached per (mouth, mood)."""
    key = (mouth, mood)
    if key in _rico_cache:
        return _rico_cache[key]
    im = Image.new("RGBA", (RICO_W * S, RICO_H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def E(x0, y0, x1, y1, **kw):
        d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], **kw)

    def R(x0, y0, x1, y1, r=0, **kw):
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, **kw)

    def P(pts, **kw):
        d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def L(pts, w, **kw):
        d.line([(x * S, y * S) for x, y in pts], width=int(w * S), joint="curve", **kw)

    cx = 350
    # shirt / shoulders
    R(110, 470, 590, 700, r=110, fill=SHIRT)
    rnd = random.Random(7)
    for _ in range(26):  # hibiscus print
        x, y = rnd.randint(130, 570), rnd.randint(490, 640)
        if abs(x - cx) < 60 and y < 560:
            continue
        c = rnd.choice([PINK, YELLOW, (255, 255, 255)])
        for a in range(5):
            ang = a * 2 * math.pi / 5
            E(x + 9 * math.cos(ang) - 7, y + 9 * math.sin(ang) - 7, x + 9 * math.cos(ang) + 7, y + 9 * math.sin(ang) + 7, fill=c)
        E(x - 4, y - 4, x + 4, y + 4, fill=YELLOW if c != YELLOW else PINK)
    # neck + open collar
    R(300, 420, 400, 510, r=30, fill=SKIN_D)
    P([(cx - 70, 470), (cx, 560), (cx + 70, 470)], fill=SKIN)
    P([(cx - 70, 470), (cx - 20, 540), (cx - 100, 520)], fill=(0, 132, 126))
    P([(cx + 70, 470), (cx + 20, 540), (cx + 100, 520)], fill=(0, 132, 126))
    L([(cx - 55, 482), (cx - 20, 525), (cx, 535), (cx + 20, 525), (cx + 55, 482)], 6, fill=(255, 200, 60))  # gold chain
    # ears
    E(205, 270, 245, 350, fill=SKIN_D)
    E(455, 270, 495, 350, fill=SKIN_D)
    # head
    E(220, 140, 480, 460, fill=SKIN)
    E(255, 380, 445, 470, fill=SKIN)  # jaw
    # hair: pompadour
    E(208, 85, 492, 245, fill=HAIR)
    E(230, 60, 440, 170, fill=HAIR)
    E(380, 70, 470, 150, fill=HAIR)
    P([(214, 200), (240, 300), (250, 200)], fill=HAIR)  # sideburns
    P([(486, 200), (460, 300), (450, 200)], fill=HAIR)
    L([(270, 105), (330, 82), (400, 90)], 5, fill=(70, 50, 80))  # shine
    # eyebrows (mood)
    brow = {"hype": (-14, -14), "pain": (10, -10), "calm": (0, 0), "deep": (6, 2)}[mood]
    # brow[0]: inner end offset, brow[1]: outer end offset (negative = up)
    L([(262, 262 + brow[1]), (330, 255 + brow[0])], 13, fill=HAIR)
    L([(370, 255 + brow[0]), (438, 262 + brow[1])], 13, fill=HAIR)
    # sunglasses
    for x0 in (252, 362):
        R(x0, 272, x0 + 88, 334, r=24, fill=PINK)
        R(x0 + 7, 279, x0 + 81, 327, r=19, fill=(36, 10, 60))
        L([(x0 + 18, 318), (x0 + 50, 286)], 6, fill=CYAN)
    R(336, 290, 366, 300, r=4, fill=PINK)
    # nose
    L([(350, 330), (338, 372), (356, 376)], 6, fill=SKIN_D)
    # mouth
    my = 410
    if mouth <= 0:
        if mood == "hype":
            d.arc([305 * S, (my - 30) * S, 395 * S, (my + 18) * S], 20, 160, fill=(120, 40, 50), width=7 * S)
        elif mood == "pain":
            d.arc([310 * S, (my + 2) * S, 390 * S, (my + 40) * S], 200, 340, fill=(120, 40, 50), width=7 * S)
        else:
            L([(318, my), (382, my)], 7, fill=(120, 40, 50))
    else:
        h = 8 + mouth * 9
        wdt = 34 + mouth * 2
        E(cx - wdt, my - h / 2, cx + wdt, my + h / 2, fill=(90, 20, 40))
        R(cx - wdt + 8, my - h / 2 + 1, cx + wdt - 8, my - h / 2 + 9, r=3, fill=WHITE)
        if mouth >= 3:
            E(cx - 18, my + h / 2 - 14, cx + 18, my + h / 2 - 2, fill=(220, 90, 110))
    # goatee
    E(334, 448, 366, 470, fill=HAIR)
    out = im.resize((RICO_W, RICO_H), Image.LANCZOS)
    _rico_cache[key] = out
    return out


# ---------------------------------------------------------------- static layers

def vgrad(w, h, stops):
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / (h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                px[0, y] = mix(c0, c1, (t - p0) / (p1 - p0 or 1))
                break
    return col.resize((w, h))


_glow_cache = {}


def glow_rect(base, box, color, r=28, width=5, blur=16, fill=None):
    """Neon rounded box. The blurred layer is built once per (box, color) and pasted as a crop."""
    key = (box, color, r, width, blur, fill)
    if key not in _glow_cache:
        m = blur * 3
        w, h = box[2] - box[0] + 2 * m, box[3] - box[1] + 2 * m
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        inner = (m, m, w - m, h - m)
        ImageDraw.Draw(layer).rounded_rectangle(inner, radius=r, outline=color + (255,), width=width + 6)
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
        top = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        top.alpha_composite(layer)
        top.alpha_composite(layer)
        dd = ImageDraw.Draw(top)
        if fill:
            dd.rounded_rectangle(inner, radius=r, fill=fill + (255,))
        dd.rounded_rectangle(inner, radius=r, outline=color + (255,), width=width)
        _glow_cache[key] = (top, (box[0] - m, box[1] - m))
    top, pos = _glow_cache[key]
    base.alpha_composite(top, pos)


def make_background():
    bg = vgrad(W, H, [(0, NIGHT_TOP), (0.42, NIGHT_MID), (0.52, (110, 24, 110)), (0.53, (20, 8, 40)), (1, (8, 4, 20))]).convert("RGBA")
    d = ImageDraw.Draw(bg)
    # window skyline behind the wall screen
    rnd = random.Random(3)
    x = 0
    while x < W:
        bw, bh = rnd.randint(50, 120), rnd.randint(120, 380)
        d.rectangle([x, 960 - bh, x + bw, 960], fill=(30, 10, 54))
        for wy in range(960 - bh + 14, 950, 26):
            for wx in range(x + 10, x + bw - 10, 22):
                if rnd.random() < 0.35:
                    d.rectangle([wx, wy, wx + 8, wy + 12], fill=rnd.choice([(255, 120, 200), (90, 220, 255), (255, 210, 120)]))
        x += bw + rnd.randint(4, 20)
    # floor grid under the desk
    for i in range(14):
        y = 1010 + int((i / 13) ** 1.8 * 910)
        d.line([0, y, W, y], fill=(80, 20, 110), width=2)
    for i in range(-10, 21):
        d.line([W / 2 + i * 30, 1010, W / 2 + i * 220, H], fill=(80, 20, 110), width=2)
    return bg


def make_desk():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 905, W, 1000], fill=(34, 14, 58))
    d.rectangle([0, 897, W, 910], fill=PINK)
    # keyboard + mug
    d.rounded_rectangle([330, 918, 750, 962], radius=10, fill=(20, 8, 36))
    for k in range(12):
        d.rectangle([345 + k * 33, 928, 370 + k * 33, 950], fill=(60, 30, 90))
    d.rounded_rectangle([830, 850, 905, 935], radius=12, fill=WHITE)
    d.arc([890, 870, 935, 915], 270, 90, fill=WHITE, width=10)
    d.text((867, 892), "RICO", font=font("black", 18), fill=PINK, anchor="mm")
    return lay


# ---------------------------------------------------------------- per-frame pieces

def wall_screen(img, t, mood):
    """Decorative scrolling candles behind Rico (ambience, not data)."""
    box = (70, 250, 1010, 700)
    col = MOOD_COLOR[mood]
    glow_rect(img, box, col, r=26, width=4, blur=14, fill=(10, 6, 26))
    d = ImageDraw.Draw(img)
    rnd = random.Random(11)
    drift = {"hype": -1.1, "pain": 1.1, "calm": 0, "deep": 0}[mood]
    shift = (t * 40) % 34
    y = 480
    for k in range(32):
        o = y + rnd.uniform(-22, 22)
        y = o + drift * 7 + rnd.uniform(-14, 14)
        y = min(650, max(300, y))
        x = box[0] + 20 + k * 34 - shift
        if x < box[0] + 10 or x > box[2] - 30:
            continue
        up = y < o
        c = mix((10, 6, 26), GREEN if up else RED, 0.45)
        d.line([x + 9, min(o, y) - 16, x + 9, max(o, y) + 16], fill=c, width=3)
        d.rectangle([x, min(o, y), x + 18, max(o, y) + 2], fill=c)


def header(img):
    d = ImageDraw.Draw(img)
    d.text((W // 2, 105), "RICO NEON", font=font("black", 74), fill=WHITE, anchor="mm",
           stroke_width=4, stroke_fill=PINK)
    d.rounded_rectangle([300, 155, 780, 205], radius=25, fill=(0, 0, 0))
    d.text((W // 2, 181), "MY REAL TRADES · NOT ADVICE", font=font("bold", 30), fill=CYAN, anchor="mm")


def captions(img, words, t):
    """Show the current 3-word chunk, active word in yellow."""
    if not words:
        return
    idx = max([i for i, w in enumerate(words) if w["t"] <= t + 0.05] or [-1])
    if idx < 0:
        return
    nxt = words[idx + 1] if idx + 1 < len(words) else None
    hold = 0.9
    if nxt and nxt.get("scene") == words[idx].get("scene"):      # a pause inside one line: keep the caption up until the next word
        hold = max(hold, min(3.0, nxt["t"] - words[idx]["t"] - words[idx]["d"]))
    if t > words[idx]["t"] + words[idx]["d"] + hold:
        return False
    if "c" not in words[0]:
        # chunks that never cross a scene or a sentence/comma break; a clause of up to 5 words stays whole
        # (no orphan "NINE." fragments), longer clauses split into even chunks of about 4
        clauses, cur = [], []
        per_scene = {}
        for w in words:
            per_scene[w.get("scene")] = per_scene.get(w.get("scene"), 0) + 1
        for i, w in enumerate(words):
            whole = CAPTION_WHOLE[0] and per_scene[w.get("scene")] <= CAPTION_WHOLE[0]   # short line: keep it all on screen
            if cur and (w.get("scene") != words[i - 1].get("scene")
                        or (not whole and words[i - 1]["w"].rstrip().endswith((".", ",", "!", "?", ":", ";")))):
                clauses.append(cur); cur = []
            cur.append(w)
        if cur:
            clauses.append(cur)
        cid = 0
        for cl in clauses:
            k = 1 if len(cl) <= 8 else -(-len(cl) // 6)          # whole clause on screen (wide ones wrap to two lines)
            for j, w in enumerate(cl):
                w["c"] = cid + j * k // len(cl)
            cid += k
    chunk = [w for w in words if w["c"] == words[idx]["c"]]
    f = font("black", 88)
    d = ImageDraw.Draw(img)
    texts = [w["w"].upper() for w in chunk]
    widths = [d.textlength(s, font=f) for s in texts]
    space = 26
    total = sum(widths) + space * (len(texts) - 1)
    scale_cap = 1.0 if total < W - 80 else (W - 80) / total
    if scale_cap < 1:
        f = font("black", int(88 * scale_cap))
        widths = [d.textlength(s, font=f) for s in texts]
        total = sum(widths) + space * (len(texts) - 1)
    lines = [list(range(len(chunk)))]
    if sum(len(s) + 1 for s in texts) > 24 and len(chunk) > 1:     # long clause: two balanced lines, never edge to edge
        f = font("black", 62 if CAPTION_WHOLE[0] else 80)       # stream: smaller, so the stack never crowds the sub line
        widths = [d.textlength(s, font=f) for s in texts]
        best = min(range(1, len(chunk)), key=lambda j: abs(sum(widths[:j]) - sum(widths[j:])))
        lines = [list(range(best)), list(range(best, len(chunk)))]
        while max(sum(widths[i] for i in ln) + space * (len(ln) - 1) for ln in lines) > W - 80:
            f = font("black", f.size - 4)
            widths = [d.textlength(s, font=f) for s in texts]
    for li, ln in enumerate(lines):
        lift = 0.3 if CAPTION_WHOLE[0] else 0.25          # stream: keep a two-line caption clear of the footer
        y = CAPTION_Y[0] + (0 if len(lines) == 1 else (li - lift) * (f.size + 14))
        x = (W - (sum(widths[i] for i in ln) + space * (len(ln) - 1))) / 2
        for i in ln:
            active = chunk[i] is words[idx]
            d.text((x, y), texts[i], font=f, fill=YELLOW if active else WHITE, anchor="lm",
                   stroke_width=9, stroke_fill=(0, 0, 0))
            x += widths[i] + space
    return True


PANEL = [60, 1130, 1020, 1580]   # stream layout moves these
CAPTION_Y = [1060]
CAPTION_WHOLE = [0]   # >0: a spoken line of up to this many words is captioned whole (stream layout)
QUOTE_Y = [1180]


def panel_box(img, color):
    box = tuple(PANEL)
    glow_rect(img, box, color, r=34, width=5, blur=18, fill=(12, 6, 28))
    return box


def money(v, cents=True):
    s = f"${abs(v):,.2f}" if cents else f"${abs(v):,.0f}"
    return ("-" if v < 0 else "+") + s


def draw_stat(img, v, p, mood):
    box = panel_box(img, MOOD_COLOR[mood])
    d = ImageDraw.Draw(img)
    items = v["items"]
    n = len(items)
    rowh = (box[3] - box[1] - 60) / n
    for i, it in enumerate(items):
        t0 = i / n * 0.8
        k = ease((p - t0) / 0.25)
        if k <= 0:
            continue
        y = box[1] + 30 + rowh * (i + 0.5)
        col = COLORS.get(it.get("color", "white"), WHITE)
        val = it["value"] * k
        fmt = it.get("fmt", "{:,.0f}")
        txt = money(val, it.get("cents", True)) if fmt == "money" else fmt.format(val)
        size = int(min(150, rowh * 0.62))
        d.text((box[0] + 50, y), it["label"], font=font("bold", 44), fill=(200, 190, 230), anchor="lm")
        d.text((box[2] - 50, y), txt, font=font("black", size), fill=col, anchor="rm",
               stroke_width=3, stroke_fill=(0, 0, 0))


def draw_trade(img, v, p, mood):
    win = v["pnl"] >= 0
    col = GREEN if win else RED
    box = panel_box(img, col)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.text((x0 + 45, y0 + 55), v["date"], font=font("bold", 40), fill=(200, 190, 230), anchor="lm")
    d.text((x1 - 45, y0 + 55), v["symbol"] + " " + v["what"], font=font("black", 50), fill=WHITE, anchor="rm")
    # entry / exit rows
    rows = [(v.get("in_label", "IN"), v["entry"]), (v.get("out_label", "OUT"), v["exit"])]
    for i, (lab, price) in enumerate(rows):
        k = ease((p - 0.08 - i * 0.22) / 0.15)
        if k <= 0:
            continue
        yy = y0 + 135 + i * 88
        d.rounded_rectangle([x0 + 40, yy - 38, x0 + 230, yy + 38], radius=18, fill=(40, 20, 70))
        d.text((x0 + 135, yy), lab, font=font("black", 40), fill=CYAN, anchor="mm")
        d.text((x0 + 260, yy), f"${price:.2f}", font=font("black", 70), fill=WHITE, anchor="lm")
    # P&L counter
    kp = ease((p - 0.5) / 0.3)
    if kp > 0:
        val = v["pnl"] * kp
        d.text((W // 2, y1 - 105), money(val, cents=False), font=font("black", 120), fill=col, anchor="mm",
               stroke_width=4, stroke_fill=(0, 0, 0))
        if "pct" in v and kp >= 1:
            d.text((W // 2, y1 - 38), f"{v['pct']:+.0f}% on this trade", font=font("bold", 38), fill=col, anchor="mm")


def draw_compare(img, v, p, mood):
    box = panel_box(img, MOOD_COLOR[mood])
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.text((W // 2, y0 + 55), v["title"], font=font("bold", 40), fill=(200, 190, 230), anchor="mm")
    mx = max(abs(r["value"]) for r in v["rows"])
    for i, r in enumerate(v["rows"]):
        k = ease((p - i * 0.3) / 0.3)
        if k <= 0:
            continue
        yy = y0 + 150 + i * 130
        col = COLORS[r["color"]]
        d.text((x0 + 45, yy), r["label"], font=font("black", 40), fill=WHITE, anchor="lm")
        bx0, bx1 = x0 + 300, x1 - 280
        bw = (bx1 - bx0) * abs(r["value"]) / mx * k
        d.rounded_rectangle([bx0, yy - 34, bx0 + max(bw, 20), yy + 34], radius=16, fill=col)
        d.text((bx0 + bw + 18, yy), money(r["value"] * k, cents=not float(r["value"]).is_integer()), font=font("black", 50), fill=col, anchor="lm")
    if v.get("note") and p > 0.7:
        d.text((W // 2, y1 - 50), v["note"], font=font("bold", 42), fill=YELLOW, anchor="mm")


def draw_line(img, v, p, mood):
    box = panel_box(img, MOOD_COLOR[mood])
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.text((W // 2, y0 + 50), v["title"], font=font("bold", 40), fill=(200, 190, 230), anchor="mm")
    pts = v["points"]
    allp = pts + v.get("points2", []) + [0]
    lo, hi = min(allp), max(allp)
    pad = (hi - lo) * 0.1 or 1
    lo, hi = lo - pad, hi + pad
    gx0, gx1, gy0, gy1 = x0 + 50, x1 - 50, y0 + 100, y1 - 90

    def Y(val):
        return gy1 - (val - lo) / (hi - lo) * (gy1 - gy0)
    d.line([gx0, Y(0), gx1, Y(0)], fill=(90, 80, 120), width=2)
    n = max(2, int(len(pts) * ease(p / 0.8)))
    xy = [(gx0 + i * (gx1 - gx0) / (len(pts) - 1), Y(pts[i])) for i in range(n)]
    pts2 = v.get("points2")
    if pts2:  # second series (e.g. "my gut") in pink, drawn first so the main line sits on top
        xy2 = [(gx0 + i * (gx1 - gx0) / (len(pts2) - 1), Y(pts2[i])) for i in range(min(n, len(pts2)))]
        for a, b in zip(xy2, xy2[1:]):
            d.line([a, b], fill=PINK, width=7)
        if v.get("label2"):
            d.text((xy2[-1][0] - 10, xy2[-1][1] + 34), v["label2"], font=font("bold", 30), fill=PINK, anchor="rm")
    for a, b in zip(xy, xy[1:]):
        d.line([a, b], fill=GREEN if b[1] <= Y(0) else RED, width=8)
    if v.get("label"):
        d.text((xy[-1][0] - 10, xy[-1][1] - 34), v["label"], font=font("bold", 30), fill=WHITE, anchor="rm")
    last = pts[n - 1]
    d.ellipse([xy[-1][0] - 12, xy[-1][1] - 12, xy[-1][0] + 12, xy[-1][1] + 12], fill=WHITE)
    d.text((W // 2, y1 - 45), money(last), font=font("black", 60), fill=GREEN if last >= 0 else RED, anchor="mm")


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def draw_lesson(img, v, p, mood):
    box = panel_box(img, YELLOW)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([W // 2 - 150, y0 - 32, W // 2 + 150, y0 + 32], radius=30, fill=YELLOW)
    d.text((W // 2, y0), v.get("tag", "LESSON"), font=font("black", 42), fill=(20, 8, 30), anchor="mm")
    lines = v["lines"]
    f = font("black", 60)
    blocks = [wrap(d, ln, f, x1 - x0 - 100) for ln in lines]
    if sum(len(b) for b in blocks) > 4:
        f = font("black", 52)
        blocks = [wrap(d, ln, f, x1 - x0 - 100) for ln in lines]
    n_rows = sum(len(b) for b in blocks)
    gap = 34
    yy = (y0 + y1) / 2 - (n_rows * 70 + gap * (len(blocks) - 1)) / 2 + 25
    for i, sub in enumerate(blocks):
        k = ease((p - i * 0.22) / 0.18)
        for s_ in sub:
            if k > 0:
                d.text((W // 2, yy), s_, font=f, fill=YELLOW if i == len(blocks) - 1 else WHITE, anchor="mt")
            yy += 70
        yy += gap


def draw_quote(img, v, p, mood, words, t, scene_idx):
    shade = Image.new("RGBA", (W, H), (6, 2, 18, int(150 * ease(p / 0.1))))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    f = font("serif", 76)
    lines = wrap(d, "“" + v["text"] + "”", f, W - 160)
    spoken = [w for w in words if w["scene"] == scene_idx and w["t"] <= t]
    n_words_total = len(v["text"].split())
    n_show = len(spoken) if spoken else 0
    if p > 0.95:
        n_show = n_words_total
    shown = 0
    ytop = QUOTE_Y[0] - len(lines) * 45
    for i, ln in enumerate(lines):
        out = []
        for w in ln.split():
            if shown < n_show + 1:
                out.append(w)
            shown += 1
        if out:
            txt = " ".join(out)
            key = ("q", txt)
            if key not in _glow_cache:
                layer = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
                ImageDraw.Draw(layer).text((W // 2, 80), txt, font=f, fill=(190, 120, 255, 255), anchor="mm")
                layer = layer.filter(ImageFilter.GaussianBlur(10))
                ImageDraw.Draw(layer).text((W // 2, 80), txt, font=f, fill=WHITE, anchor="mm")
                _glow_cache[key] = layer
            img.alpha_composite(_glow_cache[key], (0, int(ytop + i * 92 - 80)))
    if p > 0.85 and v.get("by"):
        d.text((W // 2, ytop + len(lines) * 92 + 30), "— " + v["by"], font=font("bold", 40), fill=(200, 180, 240), anchor="mm")


def draw_outro(img, v, p, mood):
    box = panel_box(img, PINK)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    k = ease(p / 0.3)
    d.text((W // 2, y0 + 110), v.get("big", "FOLLOW"), font=font("black", int(130 * (0.6 + 0.4 * k))), fill=PINK,
           anchor="mm", stroke_width=4, stroke_fill=WHITE)
    d.text((W // 2, y0 + 230), v.get("small", "one real trade lesson every day"), font=font("bold", 46), fill=WHITE, anchor="mm")
    d.text((W // 2, y1 - 80), "Real results. Education only.", font=font("medium", 36), fill=(200, 190, 230), anchor="mm")
    d.text((W // 2, y1 - 38), "Not financial advice. Trading can lose money.", font=font("medium", 36), fill=(200, 190, 230), anchor="mm")


# ---------------------------------------------------------------- main render

def render(ep, out_path, work=None):
    work = work or tempfile.mkdtemp()
    scenes = ep["scenes"]
    voice = ep.get("voice", "en-US-BrianMultilingualNeural")
    wav, timeline, words, total = build_audio(scenes, voice, work)
    n = int(total * FPS)
    loud = loudness_per_frame(wav, n)
    bg = make_background()
    desk = make_desk()
    head = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    header(head)

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path],
        stdin=subprocess.PIPE)
    for fi in range(n):
        t = fi / FPS
        si = 0
        for i, (a, b) in enumerate(timeline):
            if t >= a - 0.35:
                si = i
        a, b = timeline[si]
        p = max(0.0, min(1.0, (t - a) / max(0.1, b - a)))
        sc = scenes[si]
        mood = sc.get("mood", "calm")
        img = bg.copy()
        wall_screen(img, t, mood)
        speaking = a <= t <= b
        lv = loud[fi] if speaking else 0
        mouth = 0 if lv < 0.12 else min(5, 1 + int(lv * 5))
        bob = math.sin(t * 2.2) * 6 + (lv * 8 if speaking else 0)
        sway = math.sin(t * 1.3) * 5
        r = rico(mouth, mood)
        img.alpha_composite(r, (int(W / 2 - RICO_W / 2 + sway), int(330 + bob)))
        img.alpha_composite(desk, (0, 840), (0, 840, W, 1000))
        img.alpha_composite(head, (0, 40), (0, 40, W, 220))
        vis = sc.get("visual", {})
        typ = vis.get("type")
        if typ == "quote":
            draw_quote(img, vis, p, mood, words, t, si)
        else:
            {"stat": draw_stat, "trade": draw_trade, "compare": draw_compare, "line": draw_line,
             "lesson": draw_lesson, "outro": draw_outro}.get(typ, lambda *x: None)(img, vis, p, mood)
            captions(img, words, t)
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return out_path


if __name__ == "__main__":
    ep = json.load(open(sys.argv[1]))
    if ep.get("layout") == "stream":
        from ricotrader.stream import render_stream
        render_stream(ep, sys.argv[2])
    else:
        render(ep, sys.argv[2])
    print("wrote", sys.argv[2])
