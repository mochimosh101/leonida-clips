"""Calibrate the story reviewer (Mochi 2026-12-23: a Studio take the reviewer scored 7 "looks like 1/10").

Runs skits.story.review_median-style reviews (3 runs, 16 frames, fatal defects) on:
  - our Studio takes (preview mp4 on previews/story-v2 + beats.json from the job on studio/jobs), which should fail
  - a passed current-style story, for comparison
  - SOE Stories reels rebuilt from the 2 fps study frames on previews/soe-refs-2026-12-23, which should score well
Study frames stay in the runner; nothing is uploaded or kept.

    python scripts/qa_calibrate.py
"""
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import tarfile
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoclip.visual_qa import review  # noqa: E402
from skits import story  # noqa: E402
from skits.main import STYLE_NOTE  # noqa: E402

TMP = tempfile.mkdtemp()
TAKES = {"studio take 8": "202612231120", "studio take 7": "202612231041", "studio take 4": "202612230843"}
SOE = ["tiktok-7719774596118924557", "tiktok-7720378973624077581", "tiktok-7721241123250801933"]


def git(*a, raw=False):
    out = subprocess.run(["git", *a], capture_output=True, check=True).stdout
    return out if raw else out.decode().strip()


def runs(path, context, script, extra):
    rs = []
    for _ in range(3):
        _ok, r = review(path, kind="narrated Roblox-style story Short with word-by-word captions", context=context,
                        extra_rules=STYLE_NOTE + extra, script=script, frames=16)
        m = re.search(r"score (\d+)/10", r)
        rs.append((int(m.group(1)) if m else 0, r))
    med = statistics.median(s for s, _ in rs)
    fatal = sum("FATAL:" in r for _, r in rs)
    if fatal >= 2:
        med = min(med, 3)
    return med, [s for s, _ in rs], fatal, rs


def ours(label, jid):
    sha = git("log", "--format=%H", "-1", "--grep", f"Studio story preview {jid}", "origin/previews/story-v2")
    name = [n for n in git("show", "--name-only", "--format=", sha).split("\n") if n.endswith(".mp4")][0]
    mp4 = os.path.join(TMP, f"{jid}.mp4")
    open(mp4, "wb").write(git("show", f"{sha}:{name}", raw=True))
    tgz = os.path.join(TMP, f"{jid}.tgz")
    open(tgz, "wb").write(git("show", f"origin/studio/jobs:{jid}.tgz", raw=True))
    with tarfile.open(tgz) as t:
        beats = json.load(t.extractfile("./beats.json"))
    script = [dict(t0=b["t"][0], t1=b["t"][1], who=b.get("voice") or "narrator", text=b.get("say", ""))
              for b in beats if b.get("t") and b.get("say")]
    story.STORY.clear()
    story.STORY.update(beats=beats)
    return mp4, script


def soe(ref):
    d = os.path.join(TMP, ref)
    os.makedirs(d, exist_ok=True)
    files = [f for f in git("ls-tree", "--name-only", f"origin/previews/soe-refs-2026-12-23:refs/{ref}").split("\n")]
    for f in files:
        if f.startswith("a_") or f == "meta.json":
            open(os.path.join(d, f), "wb").write(git("show", f"origin/previews/soe-refs-2026-12-23:refs/{ref}/{f}", raw=True))
    meta = json.load(open(os.path.join(d, "meta.json")))
    mp4 = os.path.join(TMP, f"{ref}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "2", "-i", os.path.join(d, "a_%03d.jpg"),
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
                    "-pix_fmt", "yuv420p", mp4], check=True)
    return mp4, meta


def main():
    cast = ("The regular cast: Barry the shopkeeper NPC (green bowler hat, brown handlebar moustache, green apron, "
            "yellow '!' above his head); kevin2013 (classic yellow noob, red 'R' cap); MiaTradez (blonde girl, teal "
            "hoodie); Slayer (orange hair, black hoodie, headphones). Anyone else the narration talks about is a "
            "different person and must not be shown as one of these four.")
    extra = ("\nJudge it the way a viewer would: broken characters, pictures that don't match the story, and dull "
             "repetitive shots count as much as clipping or text.")
    results = []
    for label, jid in TAKES.items():
        try:
            mp4, script = ours(label, jid)
        except Exception as e:  # noqa: BLE001
            print(f"{label}: skipped ({e})"); continue
        results.append((label, *runs(mp4, "'In THIS town...' story series. " + cast, script, extra)))
    passed = os.path.join(TMP, "current-style.mp4")
    try:
        open(passed, "wb").write(git("show", "origin/previews/story-v2:previews/story-202612152150-0-p1.mp4", raw=True))
        results.append(("current style (passed 8 on 12-15)", *runs(passed, "'In THIS town...' story series. " + cast, None, extra)))
    except Exception as e:  # noqa: BLE001
        print(f"current style: skipped ({e})")
    for ref in SOE:
        mp4, meta = soe(ref)
        ctx = (f"A popular 'In this town' Roblox story reel ({meta.get('views')} views), shown at 2 frames a second. "
               f"Its narration: \"{meta.get('subtitles', '')[:900]}\"")
        results.append((f"SOE {ref} ({meta.get('views')} views)", *runs(mp4, ctx, None, extra)))
    print("\n===== CALIBRATION =====")
    for label, med, scores, fatal, rs in results:
        print(f"{label}: median {med} over {scores}, fatal in {fatal}/3")
    for label, med, scores, fatal, rs in results:
        print(f"\n--- {label} ---")
        for _, r in rs:
            print(r[:1800])


if __name__ == "__main__":
    main()
