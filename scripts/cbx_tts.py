"""Speak with Chatterbox (free, open-source, runs on CPU). Called by autoclip/voice.py and splitfacts
from its own Python env, so its pinned packages don't clash with the bot's.

usage: cbx_tts.py --out out.wav --text "..." [--ref ref.wav] [--exaggeration 0.65] [--cfg 0.4] [--seed 7]
       cbx_tts.py --lines lines.json --out-dir dir [--ref ref.wav] ...   # one wav per line (0.wav, 1.wav, ...)

Without --ref it uses Chatterbox's own built-in voice, which comes from a real human recording
(sounds more natural than copying a Microsoft Edge voice).
"""
import argparse
import json
import os

import torch
import torchaudio
from chatterbox.tts import ChatterboxTTS

ap = argparse.ArgumentParser()
ap.add_argument("--ref")
ap.add_argument("--out")
ap.add_argument("--text")
ap.add_argument("--lines")
ap.add_argument("--out-dir")
ap.add_argument("--exaggeration", type=float, default=0.65)
ap.add_argument("--cfg", type=float, default=0.4)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()

m = ChatterboxTTS.from_pretrained(device="cpu")
kw = {"audio_prompt_path": a.ref} if a.ref else {}


def say(text: str, out: str) -> None:
    torch.manual_seed(a.seed)
    wav = m.generate(text, exaggeration=a.exaggeration, cfg_weight=a.cfg, **kw)
    torchaudio.save(out, wav, m.sr)


if a.lines:
    os.makedirs(a.out_dir, exist_ok=True)
    for i, line in enumerate(json.load(open(a.lines))):
        say(line, os.path.join(a.out_dir, f"{i}.wav"))
else:
    say(a.text, a.out)
