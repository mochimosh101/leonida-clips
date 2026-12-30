"""Sonia's own background music, made here in code (no samples, no licence, no credit line needed).

Why (2026-12-30): since the Dec 3 sound fix her Shorts had no music, and the "quiet style" has her speak only the hook
and the ending. A viewer asked three times why she "stopped talking halfway through the video": 14 of 20 seconds were
close to silence. This fills the middle so it feels meant: a soft plucked pattern over four chords, quiet under her
voice, a little louder while the text beats are on screen, and a small two-note chime each time a new text appears.

    from sonia import score
    score.make("work/score.wav", total=20.1, parts=[(0.0, 3.2, True), (3.2, 3.6, False), ...])   # (start, length, she speaks)

The file is mono 24 kHz with its loud parts near full scale; the caller sets the level against her voice.
Pure Python on purpose (math, array, wave): the render machines need nothing new.
"""
import array
import math
import wave

SR = 24000
BPM = 84
# Am7, Fmaj7, C, G: (bass, [arpeggio notes]) in Hz
CHORDS = [
    (110.00, [220.00, 261.63, 329.63, 392.00]),
    (87.31, [220.00, 261.63, 329.63, 349.23]),
    (130.81, [196.00, 261.63, 329.63, 392.00]),
    (98.00, [196.00, 246.94, 293.66, 392.00]),
]
UNDER_VOICE = 0.30      # about 10 dB lower while she speaks
CHIME = (659.25, 880.00)


def _add(buf: array.array, t0: float, freq: float, amp: float, tau: float, length: float, attack: float = 0.004,
         second: float = 0.0) -> None:
    """One decaying note: a sine, optionally with a quiet octave on top."""
    i0, n = int(t0 * SR), int(length * SR)
    w = 2 * math.pi * freq / SR
    for k in range(max(0, -i0), min(n, len(buf) - i0)):
        t = k / SR
        env = math.exp(-t / tau) * min(1.0, t / attack)
        buf[i0 + k] += amp * env * (math.sin(w * k) + second * math.sin(2 * w * k))


def make(path: str, total: float, parts: list[tuple[float, float, bool]]) -> str:
    n = int((total + 0.05) * SR)
    buf = array.array("d", bytes(8 * n))
    beat = 60.0 / BPM
    bar = 4 * beat
    t, b = 0.0, 0
    while t < total:
        bass, notes = CHORDS[b % len(CHORDS)]
        _add(buf, t, bass, 0.55, 1.4, min(bar, 2.6), attack=0.02)
        for f in notes[:3]:                                   # a held chord under the plucks, slow to come in
            _add(buf, t, f, 0.06, 2.2, bar + 0.4, attack=0.5)
        order = [0, 1, 2, 3, 2, 1, 2, 3] if b % 2 == 0 else [0, 2, 1, 3, 2, 3, 1, 2]
        for e, k in enumerate(order):                         # eighth notes
            _add(buf, t + e * beat / 2, notes[k] * 2, 0.32 if e % 2 == 0 else 0.24, 0.34, 0.9, second=0.25)
        t += bar
        b += 1
    for start, _length, spoken in parts:                      # a small chime where each text appears
        if not spoken and start > 0.2:
            _add(buf, start + 0.02, CHIME[0], 0.5, 0.16, 0.5, second=0.2)
            _add(buf, start + 0.10, CHIME[1], 0.5, 0.22, 0.7, second=0.2)
    peak = max(1e-9, max(abs(v) for v in buf))
    # level over time: lower under her voice, ramps of 0.35 s, fade in and out at the ends
    marks = [(0.0, UNDER_VOICE)]
    for start, length, spoken in parts:
        marks.append((start, UNDER_VOICE if spoken else 1.0))
    marks.sort()
    out = array.array("h", bytes(2 * n))
    j, level, target, ramp = 0, marks[0][1], marks[0][1], 1.0 / (0.35 * SR)
    for i in range(n):
        ts = i / SR
        while j + 1 < len(marks) and ts >= marks[j + 1][0] - 0.15:
            j += 1
            target = marks[j][1]
        if level < target:
            level = min(target, level + ramp)
        elif level > target:
            level = max(target, level - ramp)
        edge = min(1.0, ts / 0.4, max(0.0, (total - ts) / 0.8))
        out[i] = int(max(-1.0, min(1.0, 0.92 * buf[i] / peak * level * edge)) * 32767)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(out.tobytes())
    return path
