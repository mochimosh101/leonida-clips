"""Music that follows a story's scenes. Everything is synthesized here, so there is nothing to license.

Each line of a story can name a mood (`music` on the shot, one word or one per line). A mood starts on its own first beat
at the cut, ends dead when the next one starts, and every `hit` in the edit lands a boom on the picture's big moment."""
import wave

import numpy as np

SR = 48000
MOODS = ("sneak", "town", "dread", "boss", "calm", "silence", "drain", "phase2")
LEVEL = {"sneak": 0.10, "town": 0.17, "dread": 0.20, "boss": 0.24, "calm": 0.14, "silence": 0.0, "drain": 0.24, "phase2": 0.30}
RNG = np.random.default_rng(7)


def _t(dur: float):
    return np.arange(int(SR * dur)) / SR


def _f(midi: float) -> float:
    return 440 * 2 ** ((midi - 69) / 12)


def _add(mix, at: float, x) -> None:
    i = int(at * SR)
    if 0 <= i < mix.size:
        mix[i:i + x.size] += x[: mix.size - i]


def pluck(midi, dur=0.45, gain=1.0, ring=11.0):
    t = _t(dur)
    w = 2 * np.pi * _f(midi) * t
    return (np.sin(w) + 0.45 * np.sin(2 * w) + 0.18 * np.sin(3 * w)) * np.exp(-t * ring) * np.minimum(1, t / 0.004) * gain


def bell(midi, dur=0.9, gain=1.0):
    t = _t(dur)
    w = 2 * np.pi * _f(midi) * t
    return (np.sin(w) * np.exp(-t * 5) + 0.35 * np.sin(3.93 * w) * np.exp(-t * 14)) * np.minimum(1, t / 0.002) * gain


def saw(midi, dur, gain=1.0, bright=9, attack=0.01, release=0.05, detune=0.06):
    """Three slightly detuned saws with the top partials rolled off: brass and strings, depending on attack and brightness."""
    t, out = _t(dur), 0
    for d in (-detune, 0, detune):
        w = 2 * np.pi * _f(midi + d) * t + RNG.uniform(0, 6)
        out = out + sum(np.sin(k * w) / k * np.exp(-k / bright) for k in range(1, 13) if k * _f(midi) < 12000)
    return out / 3 * np.minimum(1, t / attack) * np.minimum(1, np.maximum(0, (dur - t)) / release) * gain


def drum(low=48.0, gain=1.0, dur=0.5, drop=70.0, ring=9.0, skin=0.25):
    t = _t(dur)
    body = np.sin(2 * np.pi * (low * t + drop / 28 * (1 - np.exp(-28 * t)))) * np.exp(-t * ring)
    return (body + skin * RNG.standard_normal(t.size) * np.exp(-t * 90)) * gain


def noise(dur, gain=1.0, ring=30.0, smooth=1):
    t = _t(dur)
    n = RNG.standard_normal(t.size)
    n = np.diff(n, prepend=0) if smooth == 1 else np.convolve(n, np.ones(smooth) / smooth, mode="same") * smooth ** 0.5
    return n * np.exp(-t * ring) * gain


def boom(gain=1.0):
    x = drum(34, 1.0, 1.6, 110, 2.6, 0.5)
    x = x + 0.35 * noise(1.6, 1, 4.5, 24)[: x.size]
    return np.tanh(1.5 * x / np.abs(x).max()) * gain


def _sneak(d, beat=60 / 116 / 2):
    m = np.zeros(int(SR * d))
    bass = [45, None, 52, None, 45, None, 51, 52, 43, None, 50, None, 41, None, 40, None]
    top = [None, 69, None, 72, None, 71, 69, None, None, 67, None, 71, None, 69, 68, None]
    for k in range(int(d / beat) + 1):
        for note, g, n in ((bass[k % 16], 0.55, 0.45), (top[k % 16], 0.2, 0.3)):
            if note:
                _add(m, k * beat, pluck(note, n, g))
        if k % 2:
            _add(m, k * beat, noise(0.03, 0.05, 160))
    return m


def _town(d, beat=60 / 120 / 2):
    """Sunny market morning: bouncing bass, off-beat chords and a music box tune in C."""
    m = np.zeros(int(SR * d))
    roots, chords = (48, 45, 41, 43), ((64, 67, 72), (64, 69, 72), (65, 69, 72), (62, 67, 71))
    tune = [79, None, 76, 79, 84, None, 83, 79, 81, None, 76, 81, 84, None, 81, None, 77, None, 81, 84, 86, None, 84, 81, 83, 79, 74, 79, 83, None, 86, None]
    for k in range(int(d / beat) + 1):
        b = k // 8 % 4
        if k % 4 == 0:
            _add(m, k * beat, pluck(roots[b] - (5 if k % 8 else 0), 0.5, 0.6, 8))
        if k % 2:
            for n in chords[b]:
                _add(m, k * beat, pluck(n, 0.2, 0.13, 18))
            _add(m, k * beat, noise(0.04, 0.05, 120))
        if tune[k % 32]:
            _add(m, k * beat, bell(tune[k % 32], 0.9, 0.3))
    return m


def _dread(d, beat=60 / 84):
    """A low drone that swells, a heartbeat drum and high strings creeping up by half steps."""
    m = np.zeros(int(SR * d))
    t = _t(d)[: m.size]
    swell = 0.35 + 0.65 * np.minimum(1, t / max(1.5, d * 0.8))
    for n, g in ((26, 0.5), (38, 0.35), (44, 0.16)):
        x = saw(n, d + 0.01, g, 5, 0.2, 0.05)[: m.size]
        m[: x.size] += x * swell[: x.size]
    for k in range(int(d / beat) + 1):
        _add(m, k * beat, drum(44, 0.9))
        _add(m, (k + 0.28) * beat, drum(40, 0.55))
        x = saw(74 + min(k, 7), beat, 0.11, 7, 0.08, 0.1)
        _add(m, k * beat, x * (1 + 0.5 * np.sin(2 * np.pi * 9 * _t(beat)[: x.size])))
    return m


def _fight(d, bpm, up, big):
    """Boss battle: driving low strings, war drums, brass chords; `big` adds a lead tune, a choir octave and crashes."""
    m, step = np.zeros(int(SR * d)), 60 / bpm / 4
    roots = (38, 38, 34, 36) if not big else (38, 34, 41, 36)
    shape = (0, 0, 12, 0, 7, 0, 12, 10)
    lead = (74, None, 77, None, 81, None, None, 79, 77, None, 74, None, 76, 77, None, None,
            77, None, 82, None, 81, None, None, 77, 79, None, 76, None, 72, None, 76, None)
    for k in range(int(d / step) + 1):
        bar, s, at = k // 16 % 4, k % 16, k * step
        r = roots[bar] + up
        _add(m, at, saw(r + shape[k % 8] * (k % 2 == 0), step * 0.95, 0.42, 8, 0.004, 0.03))
        _add(m, at, saw(r + 24 + shape[(k + 2) % 8], step * 0.8, 0.2, 10, 0.004, 0.03))      # the same run two octaves up, for phone speakers
        if s in ((0, 6, 8, 14) if not big else (0, 3, 6, 8, 11, 14)):
            _add(m, at, drum(46, 1.0))
        if s in (4, 12):
            _add(m, at, drum(95, 0.5, 0.3, 90, 16, 0.9) + noise(0.3, 0.28, 18)[: int(SR * 0.3)])
        if s >= 12 and bar == 3:
            _add(m, at, drum(70 + 8 * (s - 12), 0.6, 0.3, 60, 14))
        if big and k % 2 == 0:
            _add(m, at, noise(0.05, 0.08, 90))
        if s in (0, 10):
            minor = 3 if r - up in (38,) else 4
            for n in (0, 7, 12, 12 + minor, 19):
                _add(m, at, saw(r + 12 + n, step * (8 if s == 0 else 5), 0.2, 10, 0.02, 0.12))
        if big:
            n = lead[k % 32]
            if n:
                _add(m, at, saw(n + up, step * 2.6, 0.26, 12, 0.008, 0.08) + 0.5 * saw(n + up - 12, step * 2.6, 0.26, 6, 0.01, 0.08))
            if k % 32 == 0:
                _add(m, at, noise(1.6, 0.3, 3))
    return m


def _calm(d, beat=60 / 96):
    """After the fight: one soft chord and a few lonely bells."""
    m = np.zeros(int(SR * d))
    for n in (50, 57, 62, 65):
        x = saw(n, d + 0.01, 0.16, 3, 0.4, 0.2)[: m.size]
        m[: x.size] += x
    for k in range(int(d / beat) + 1):
        _add(m, k * beat, bell((74, 77, 81, 79, 77, 72, 74, 69)[k % 8], 1.2, 0.4))
    return m


def _drain(d):
    """The power going out: everything slides down an octave and a half and dies."""
    t = _t(d)
    f = 330 * 2 ** (-3.2 * (t / d) ** 0.8)
    w = 2 * np.pi * np.cumsum(f) / SR
    return sum(np.sin(k * w) / k for k in range(1, 7)) * (1 - t / d) ** 0.7


def section(mood: str, d: float):
    m = {"sneak": _sneak, "town": _town, "dread": _dread, "calm": _calm, "drain": _drain, "silence": lambda d: np.zeros(int(SR * d)),
         "boss": lambda d: _fight(d, 150, 0, False), "phase2": lambda d: _fight(d, 164, 2, True)}[mood](d)
    m = np.tanh(m / (np.percentile(np.abs(m), 99.5) + 1e-9)) * LEVEL[mood]
    n = min(m.size, int(0.02 * SR))
    if n:
        m[-n:] *= np.linspace(1, 0, n)
    return m


def score(total: float, moods: list[tuple[float, str]], starts: list[float], hits: list[float], path: str) -> None:
    """moods: (start time, mood), in order. starts: where a new shot begins. hits: the big moments."""
    mix = np.zeros(int(SR * (total + 2)))
    runs: list[list] = []
    for t, mood in moods:
        if not runs or runs[-1][1] != mood:
            runs.append([t, mood])
    for (t, mood), end in zip(runs, [r[0] for r in runs[1:]] + [total]):
        _add(mix, t, section(mood, end - t))
        if mood in ("boss", "phase2"):
            _add(mix, t, boom(0.35))
    quiet = [(t, e) for (t, mood), e in zip(runs, [r[0] for r in runs[1:]] + [total]) if mood in ("silence", "drain")]
    for t in starts[1:]:
        if not any(a <= t < b for a, b in quiet):
            n = int(0.26 * SR)
            x = np.convolve(RNG.standard_normal(n), np.ones(10) / 10, mode="same") * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
            _add(mix, max(0.0, t - 0.12), x * 0.12)
    for t in hits:
        _add(mix, t, boom(0.5))
    mix = mix[: int(SR * total)]
    n = int(0.35 * SR)
    mix[-n:] *= np.linspace(1, 0, n)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
