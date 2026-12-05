"""One pre-post gate for every channel (Mochi 2026-12-03): a video posts only if the AI reviewer scores it
9/10 or better AND its sound is clean. If it's rejected, the caller makes a new one and checks again
("what's the point of a reviewer if it's not gonna get posted"), so a rejection never leaves a slot empty.

    from autoclip.gate import check
    ok, report = check(path, kind="GTA 6 clip Short", context="hook ...", spoken="what the voice says", lang="en")
"""
import re
import subprocess

from autoclip.visual_qa import review


def audio_problems(path: str, spoken: str | None = None, lang: str | None = None) -> list[str]:
    """Sound check: decodes for the whole video, sane timestamps, not silent, not clipping, and (if the script
    is known) Whisper can hear most of the words."""
    import numpy as np
    errs = []
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() or 0)
    r = subprocess.run(["ffmpeg", "-v", "warning", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-f", "s16le", "-"], capture_output=True)
    audio = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    if r.returncode != 0 or not len(audio):
        return ["no sound track, or it won't decode"]
    adur = len(audio) / 16000
    if abs(adur - dur) > 0.5:
        errs.append(f"sound plays {adur:.1f}s but the video is {dur:.1f}s (broken audio)")
    if b"non monoton" in r.stderr:
        errs.append("sound timestamps go backwards (skips or garbling in players)")
    rms = float(np.sqrt((audio ** 2).mean()))
    if rms < 0.01:
        errs.append(f"sound is nearly silent (rms {rms:.3f})")
    clip = float((np.abs(audio) > 0.98).mean())
    if clip > 0.002:
        errs.append(f"sound distorts ({clip:.1%} of samples at full volume)")
    if spoken:
        try:
            from faster_whisper import WhisperModel
            m = WhisperModel("small", device="cpu", compute_type="int8")
            segs, _ = m.transcribe(audio, language=lang)
            heard = " ".join(s.text for s in segs)
            norm = lambda x: set(re.sub(r"[^\w ]", " ", x.lower()).split())  # noqa: E731
            want, got = norm(spoken), norm(heard)
            hit = len(want & got) / max(1, len(want))
            print(f"sound check: heard {hit:.0%} of the script's words")
            if hit < 0.6:
                errs.append(f"only {hit:.0%} of the spoken words can be heard clearly")
        except Exception as e:  # noqa: BLE001
            errs.append(f"speech check couldn't run ({type(e).__name__})")
    return errs


def check(path: str, kind: str = "Short", context: str = "", spoken: str | None = None,
          lang: str | None = None, extra_rules: str = "") -> tuple[bool, str]:
    """(ok, report). Fails closed."""
    try:
        a = audio_problems(path, spoken, lang)
    except Exception as e:  # noqa: BLE001
        a = [f"sound check error: {e}"]
    if a:
        return False, "sound: " + "; ".join(a)
    return review(path, kind=kind, context=context, extra_rules=extra_rules)
