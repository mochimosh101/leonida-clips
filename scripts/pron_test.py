"""Speak candidate spellings with each cast voice and transcribe them (pronunciation tuning, temporary)."""
import asyncio, edge_tts
from faster_whisper import WhisperModel
VOICES = ["en-US-GuyNeural", "en-GB-RyanNeural", "en-US-AndrewNeural", "en-US-ChristopherNeural", "en-US-AvaNeural"]
SPELL = ["Robux", "Robucks", "Roebucks", "Row-bucks", "Ro-bucks", "Robe-ucks", "Roh bucks", "ROH-bux"]
m = WhisperModel("base.en", device="cpu", compute_type="int8")
async def say(t, v, f): await edge_tts.Communicate(t, v).save(f)
for v in VOICES:
    for s in SPELL:
        f = "/tmp/p.mp3"
        asyncio.run(say(f"I paid five hundred {s} for this sword.", v, f))
        segs, _ = m.transcribe(f, language="en", beam_size=3)
        print(f"PRON {v:26s} {s:12s} -> {' '.join(x.text.strip() for x in segs)}")
