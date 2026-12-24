"""Giveaway end card made from Grok clips of Barry, with only the wording added here (Mochi 2026-12-24).

Built once, looked at, then committed; the Shorts just append the finished file (giveaway outro `file:`).

  python -m autoclip.giveaway_card --key giveaway_newyear --out card.mp4      # --silent: no voice, for layout checks
"""
import argparse
import os
import subprocess
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, LEAD = 1080, 1920, 30, 0.2
YELLOW, WHITE, INK = (255, 220, 50), (255, 255, 255), (17, 17, 17)


def _pop(t: float, t0: float) -> float:
    """0 before t0, a quick overshoot, then 1."""
    if t < t0:
        return 0.0
    x = min(1.0, (t - t0) / 0.26)
    return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


def _label(text: str, size: int, colour) -> "Image":
    from PIL import Image, ImageDraw
    from skits import draw
    f, sw = draw.font(size), max(6, size // 9)
    w = int(f.getlength(text)) + 4 * sw
    im = Image.new("RGBA", (w, int(size * 1.5)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2 + sw * 0.5, im.height / 2 + sw * 0.6), text, font=f, fill=INK, anchor="mm", stroke_width=sw, stroke_fill=INK)
    d.text((w / 2, im.height / 2), text, font=f, fill=colour, anchor="mm", stroke_width=sw, stroke_fill=INK)
    return im


def _paste(fr, im, cx: float, cy: float, k: float) -> None:
    if k <= 0.05:
        return
    if abs(k - 1) > 0.004:
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))
    fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def _frames(clip: str, n: int):
    """n frames of a clip filling the whole Short; the last one holds if the clip is shorter."""
    from PIL import Image
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:"
                          f"flags=lanczos,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        raw = p.stdout.read(W * H * 3)
        if len(raw) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), raw)
        yield last.copy()
    p.kill()


def build(g: dict, voice: dict, out: str, silent: bool = False) -> str:
    from skits import draw
    from skits.main import music, sfx
    c = g["card"]
    with tempfile.TemporaryDirectory() as work:
        mp3 = os.path.join(work, "v.mp3")
        if silent:
            toks = c["line"].split()
            words, vlen = [(i * 0.31, i * 0.31 + 0.3, w) for i, w in enumerate(toks)], 0.31 * len(toks)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc", "-t", str(vlen), mp3], check=True)
        else:
            from skits.main import probe, speak
            words = speak(c["line"], mp3, {**voice, "edge_rate": c.get("rate", voice["edge_rate"])})
            vlen = probe(mp3)

        def at(cue: str) -> float:
            return LEAD + next(w[0] for w in words if cue.lower() in w[2].lower())

        cut = at(c["cut_at"]) - 0.05
        total = LEAD + vlen + c.get("hold", 0.9)
        n, n1 = int(total * FPS), int(cut * FPS)
        cx = draw.SAFE_CX
        title = [_label(t, s, YELLOW if i else WHITE) for i, (t, s) in enumerate(c["title"])]
        rows = [(_label(t, s, YELLOW if col == "yellow" else WHITE), y, cut - 0.12 if cue == "cut" else at(cue))
                for t, s, col, y, cue in c["lines"]]
        for im in title + [r[0] for r in rows]:
            assert im.width <= draw.SAFE_X1 - draw.SAFE_X0, f"text is {im.width}px wide, over the phone-safe width"
        sil = os.path.join(work, "s.mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", sil],
                               stdin=subprocess.PIPE)
        for i, fr in enumerate(_frames(os.path.join(ROOT, c["clips"][0]), n1)):
            for k, im in enumerate(title):
                _paste(fr, im, cx, 330 + 150 * k, _pop(i / FPS, 0.05 + 0.18 * k))
            enc.stdin.write(fr.tobytes())
        for i, fr in enumerate(_frames(os.path.join(ROOT, c["clips"][1]), n - n1)):
            for im, y, t0 in rows:
                _paste(fr, im, cx, y, _pop((n1 + i) / FPS, t0))
            enc.stdin.write(fr.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("card encode failed")
        pop, bed = sfx("pop", os.path.join(work, "p.wav")), os.path.join(work, "m.wav")
        music(bed, total, 3)
        hits = sorted({0.05, cut, *[r[2] for r in rows]})
        cmd, flt = ["ffmpeg", "-y", "-v", "error", "-i", sil, "-i", mp3, "-i", bed], \
            [f"[1:a]adelay={int(LEAD * 1000)}:all=1,volume=1.6[v]", f"[2:a]volume=0.25,afade=t=out:st={total - 0.5:.2f}:d=0.5[m]"]
        for k, h in enumerate(hits):
            cmd += ["-i", pop]
            flt.append(f"[{3 + k}:a]adelay={int(h * 1000)}:all=1,volume=0.7[p{k}]")
        flt.append("[v][m]" + "".join(f"[p{k}]" for k in range(len(hits))) + f"amix=inputs={2 + len(hits)}:normalize=0:duration=longest,"
                   "alimiter=limit=0.9,apad,aformat=sample_rates=44100:channel_layouts=stereo[a]")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(cmd + ["-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]", "-t", f"{n / FPS:.3f}", "-c:v", "copy",
                              "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    print(f"card: {n / FPS:.1f}s, second scene from {cut:.1f}s -> {out}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.roblox.yaml")
    ap.add_argument("--key", default="giveaway_newyear")
    ap.add_argument("--out", required=True)
    ap.add_argument("--silent", action="store_true")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(ROOT, a.config)))
    build(cfg[a.key], (cfg.get("skit_voices") or {})["barry"], a.out, a.silent)
