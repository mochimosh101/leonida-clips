"""Re-voice one clip's audio with Chatterbox voice conversion (free, CPU). Keeps the timing of the source
(so Rica's lip-sync still matches) but swaps the voice for the natural-sounding reference.

usage: cbx_vc.py --src clip.wav --ref ref.wav --out out.wav
"""
import argparse

import torchaudio
from chatterbox.vc import ChatterboxVC

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--ref", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
m = ChatterboxVC.from_pretrained(device="cpu")
wav = m.generate(a.src, target_voice_path=a.ref)
torchaudio.save(a.out, wav, m.sr)
