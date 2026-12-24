"""Turn a frame-by-frame Studio capture into a finished test Short (voice, sound, SOE captions), then review it.

The R6 test scene (studio/scene_sneeze_test.lua) is captured on VM 141 as JPEG frames at 30 fps on branch
previews/r6-test, folder scene1/. This crops each frame to 9:16, scales it to 1080x1920, adds the narration with
Edge voices, a sneeze and a thud, and the SOE-style captions, writes scene1.mp4 and runs the story reviewer on it.
Usage: python scripts/scene_assemble.py [branch] [folder]
"""
import glob
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skits import draw, story  # noqa: E402
from skits.main import speak  # noqa: E402

FPS, W, H = 30, 1080, 1920
LINES = [   # (start s, voice, text): the narration written into the Luau scene
    (0.0, "narr", "In THIS town, every time you sneeze, something GIANT falls from the sky."),
    (3.6, "narr", "Kevin sneezed."),
    (4.6, "narr", "A rubber duck the size of a bus."),
    (7.4, "narr", "Everyone thought it was hilarious..."),
    (9.0, "narr", "until Barry worked out who has hay fever."),
    (11.0, "barry", "Kevin... achoo!"),
]
NARRATION = " ".join(t for _, _, t in LINES)


def run(*a, **k):
    return subprocess.run(list(a), check=True, **k)


def frames(branch, folder, out):
    run("git", "fetch", "-q", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
    run("bash", "-c", f"git archive origin/{branch} {folder} | tar -x -C {out}")
    fs = sorted(glob.glob(os.path.join(out, folder, "*.jp*g")) + glob.glob(os.path.join(out, folder, "*.png")))
    if not fs:
        sys.exit(f"no frames in {branch}:{folder}")
    return fs


def crop(im):
    """9:16 from the top 93.5% of the capture: VM 141's Windows is unactivated and its "Activate Windows" mark sits in the
    bottom-right corner (take 2 stills), so the bottom strip is always cut."""
    w, h = im.size
    ch = round(h * 0.935)
    cw = min(w, round(ch * 9 / 16))
    x0 = (w - cw) // 2
    return im.crop((x0, 0, x0 + cw, ch)).resize((W, H), Image.LANCZOS)


def voices(tmp, total):
    sr = 44100
    mix = np.zeros(int((total + 8) * sr), np.float32)   # trimmed to the picture by -shortest
    words, free = [], 0.0
    for i, (t0, who, text) in enumerate(LINES):
        t0 = max(t0, free)      # never talk over the line before; the picture was timed to the planned starts
        mp3 = os.path.join(tmp, f"l{i}.mp3")
        v = story._voice_for({"voice": who, "mood": "excited" if i in (0, 2) else ("funny" if i >= 4 else "")})
        ws = speak(text, mp3, v)
        wav = mp3[:-4] + ".wav"
        run("ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(sr), wav)
        with wave.open(wav) as f:
            a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
        s = int(t0 * sr)
        mix[s:s + len(a)] += a[:len(mix) - s]
        words += [(t0 + a0, t0 + b0, w, who) for a0, b0, w in ws]
        free = t0 + len(a) / sr + 0.08
        print(f"line {i} at {t0:.1f}s lasts {len(a) / sr:.2f}s")
    rng = np.random.default_rng(3)

    def add(t, sig):
        s = int(t * sr)
        mix[s:s + len(sig)] += sig[:len(mix) - s]
    for t in (3.3, 11.7):        # sneeze: a breathy burst
        n = int(0.35 * sr)
        env = np.exp(-np.linspace(0, 6, n)) * np.minimum(1, np.linspace(0, 12, n))
        add(t, (rng.standard_normal(n) * env * 0.35).astype(np.float32))
    for t, k in ((5.6, 1.0), (12.5, 0.4)):   # duck landing: a low thud with a squeak
        n = int(0.6 * sr)
        x = np.linspace(0, 0.6, n)
        thud = np.sin(2 * np.pi * (70 - 40 * x) * x) * np.exp(-x * 7) * 0.8
        squeak = np.sin(2 * np.pi * (900 + 500 * np.sin(x * 20)) * x) * np.exp(-x * 9) * 0.25
        add(t, ((thud + squeak) * k).astype(np.float32))
    mix = (mix / max(1.0, np.abs(mix).max() / 0.95) * 32767).astype(np.int16)
    out = os.path.join(tmp, "mix.wav")
    with wave.open(out, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(mix.tobytes())
    return out, words


def captions(words):
    """2-word chunks, SOE style: plain white, a quarter down the frame, soft dark glow behind."""
    chunks = []
    for c in story._chunks([(a, b, w) for a, b, w, _ in words], 2):
        chunks.append((c[0][0], c[-1][1] + 0.12, " ".join(w for _, _, w in c).upper()))
    return chunks


def main(branch="previews/r6-test", folder="scene1"):
    tmp = tempfile.mkdtemp()
    fs = frames(branch, folder, tmp)
    total = len(fs) / FPS
    print(f"{len(fs)} frames, {total:.1f}s, source {Image.open(fs[0]).size}")
    wav, words = voices(tmp, total)
    chunks = captions(words)
    f = draw.font(story.SOE_CAP_PX)
    out = os.path.join(os.getcwd(), "scene1.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    for i, p in enumerate(fs):
        t = i / FPS
        im = crop(Image.open(p).convert("RGB")).convert("RGBA")
        cap = next((c for c in chunks if c[0] <= t < c[1]), None)
        if cap:
            story._soe_glow(im, [cap[2]], f, story.SOE_CAP_Y, 92, W // 2)
            ImageDraw.Draw(im).text((W // 2, story.SOE_CAP_Y), cap[2], font=f, anchor="mm", fill="white",
                                    stroke_width=6, stroke_fill=(20, 20, 20))
        enc.stdin.write(np.asarray(im.convert("RGB")).tobytes())
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg failed")
    print("wrote", out)
    if os.environ.get("ANTHROPIC_API_KEY"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import qa_calibrate
        med, scores, fatal, rs = qa_calibrate.runs(out, "A Roblox 'In this town' story Short starring Barry the shopkeeper "
                                                   f'NPC. Its narration: "{NARRATION}"', None,
                                                   "\nJudge it the way a viewer would: broken characters, pictures that "
                                                   "don't match the story, and dull repetitive shots count as much as "
                                                   "clipping or text.")
        print(f"\n===== REVIEW scene1 =====\nmedian {med} over {scores}, fatal in {fatal}/3 (SOE reels scored 7, 7, 7)")
        for _, r in rs:
            print(r[:1800])


if __name__ == "__main__":
    main(*sys.argv[1:])
