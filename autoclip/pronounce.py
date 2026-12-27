"""Pronunciation fixes + a listening check for TTS lines (Mochi 2026-12-06: "robux is read robix ... fix that").

Edge TTS ignores SSML phonemes, so tricky words are respelled before they're spoken, one token for one token, so
word timings still line up with the script. Captions keep the real spelling (unspell() maps them back).

check() transcribes the clip with faster-whisper and reports any watched term that came out wrong. speak() wrappers
retry with the next respelling and, if every spelling fails, the caller can hold the video (the pre-post review
treats a misread as a defect).
"""
import os
import re

# term (lowercase, as written) -> respellings to try in order. Keep each a single token.
RESPELL = {
    "robux": ["Roebucks", "Robux", "Robucks"],   # CI test 2026-12-06: "Roebucks" reads ROH-bucks in all 5 cast voices;
                                                 # plain "Robux"/"Robucks" came out "Robex"/"robots"/"roe books"
    "roblox": ["Roblox", "Robloks"],
    "obby": ["obby", "obbie"],
    "obbies": ["obbies"],
    "noob": ["noob", "newb"],
    "noobs": ["noobs", "newbs"],
    "brainrot": ["brain-rot", "brainrot"],
    "ngl": ["honestly"],
    "kevin2013": ["Kevin2013"],
    "xx_slayer_xx": ["Slayer"],
    "miatradez": ["Mia-Trades"],
}
# what a listener may write down when the word was said right (regex on the lowercased transcript; whisper often
# splits a correct ROH-bucks into "row bucks" / "roll bucks" / "roe bucks")
HEARD_OK = {
    "robux": r"\brob(ux|ucks)\b|\broebucks?\b|\bro(w|e|ll|h)?[ -]?bucks?\b",
    "roblox": r"\brob(lox|loks|locks)\b",
}
_TOKEN = re.compile(r"^(\W*)(.*?)(\W*)$")


def _split(tok):
    m = _TOKEN.match(tok)
    return m.group(1), m.group(2), m.group(3)


def respell(text: str, attempt: int = 0) -> str:
    out = []
    for tok in text.split():
        pre, core, post = _split(tok)
        opts = RESPELL.get(core.lower())
        if opts:
            core = opts[min(attempt, len(opts) - 1)]
        out.append(pre + core + post)
    return " ".join(out)


def unspell(word: str) -> str:
    """Map a respelled word (from TTS word timings) back to its real spelling for captions."""
    pre, core, post = _split(word)
    low = core.lower()
    for term, opts in RESPELL.items():
        if low in (o.lower() for o in opts):
            real = {"xx_slayer_xx": "xX_SLAYER_Xx", "miatradez": "MiaTradez", "kevin2013": "kevin2013",
                    "npc": "NPC", "npcs": "NPCs", "afk": "AFK", "ngl": "ngl"}.get(term, term.capitalize() if core[:1].isupper() else term)
            return pre + real + post
    return word


def watched(text: str) -> list[str]:
    return [t for t in (_split(w)[1].lower() for w in text.split()) if t in HEARD_OK]


_MODEL = None
LAST_HEARD = ""   # transcript from the latest check(), for logs


def check(audio_path: str, text: str) -> list[str]:
    """Return watched terms that the listener didn't hear correctly. [] if fine or no listener available."""
    terms = watched(text)
    if not terms or os.environ.get("PRONOUNCE_CHECK", "1") == "0":
        return []
    global _MODEL
    try:
        if _MODEL is None:
            from faster_whisper import WhisperModel
            _MODEL = WhisperModel(os.environ.get("PRONOUNCE_MODEL", "base.en"), device="cpu", compute_type="int8")
        segs, _ = _MODEL.transcribe(audio_path, language="en", beam_size=3)   # no prompt: it would bias the check
        global LAST_HEARD
        LAST_HEARD = " ".join(s.text.strip() for s in segs)
        heard = re.sub(r"[^a-z ]", " ", LAST_HEARD.lower())
    except Exception as e:  # noqa: BLE001 - no listener: don't block posting on tooling
        print(f"pronunciation check skipped: {e}")
        return []
    return [t for t in terms if not re.search(HEARD_OK[t], heard)]
