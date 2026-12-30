"""Sonia "¿Y si...?" Shorts (Spanish): an AI host reacts to one wild "what if", three quick beats, a real fact.

Layout (Dec 2026, from our Shorts research):
  hook   - Sonia full screen, mid-reaction, big premise banner (first ~2 s decide the swipe)
  beats  - a photo-real picture of the scenario fills the screen (slow pan), Sonia reacts in a box
  fact   - Sonia full screen with a "DATO REAL" chip: the true fact behind the premise
  ending - Sonia waves / smirks, the line points back to the opening so the Short loops

Sonia's face and moves come from a fixed library of grok.com clips (sonia/clips/, made once on Mochi's
Grok plan); the voice is a free Microsoft Edge voice; scripts are written by Claude in batches and queued in
state/sonia.json; scenario pictures come from the free Pollinations image service (checked by Claude
before use, with a text card as fallback). Every finished Short is checked frame by frame before upload.

  python -m sonia.main --dry-run          # make the next Short into out/ without uploading
  python -m sonia.main --dry-run --count 2  # make two previews
"""
from autoclip.usage import log_usage
import argparse
import asyncio
import base64
import datetime as dt
import json
import os
import random
import re
import subprocess
import sys
import tempfile

import requests
import yaml
from pydantic import BaseModel, Field
from autoclip.caching import cached_system

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, "sonia", "clips")
W, H, FPS = 1080, 1920, 30
MOODS = ["shock", "think", "mindblown", "smirk", "yikes", "listen", "talk"]

# Good stretches of each grok.com clip (seconds), from frame-by-frame review on 2026-12-01.
CLIP_WINDOWS = {
    "shock":     [("react-shock.mp4", 3.4, 10.0)],
    "think":     [("react-think.mp4", 1.5, 10.0)],
    "mindblown": [("react-mindblown.mp4", 1.0, 10.0)],
    "smirk":     [("react-smirk.mp4", 0.8, 10.0)],
    "yikes":     [("react-yikes.mp4", 1.5, 10.0)],
    "listen":    [("idle-listen.mp4", 0.0, 10.0)],
    "talk":      [("talk-a.mp4", 0.0, 10.0)],
    "wave":      [("outro-wave.mp4", 0.0, 10.0)],
    "hook":      [("react-shock.mp4", 3.4, 10.0), ("react-mindblown.mp4", 3.0, 10.0),
                  ("react-smirk.mp4", 0.8, 10.0), ("react-yikes.mp4", 1.8, 10.0)],
}
CLIP_LEN = 10.0

PINK = "&H00A34FFF"   # Sonia's brand pink (#FF4FA3) in ASS BGR
WHITE = "&H00FFFFFF"


# ---------- scripts ----------

class Beat(BaseModel):
    line: str = Field(description="On-screen text over this picture (Sonia stays silent): 5 to 9 words, Spanish, punchy")
    image_prompt: str = Field(description="English prompt for ONE photo-real picture of this moment of the "
                                          "scenario, vertical, no text or letters in the picture, no real "
                                          "people's faces, nothing gory or sexual. Keep it simple: one clear subject; avoid close-up hands, signs, screens, maps, books and clock faces (AI pictures garble them)")
    mood: str = Field(description="Sonia's reaction while this plays: shock, think, mindblown, smirk, yikes, listen")


class Episode(BaseModel):
    series: str = Field(description="Sub-series: Espacio, Cuerpo humano, Planeta Tierra, Animales, Historia, Tecnología, Cotidiano")
    premise: str = Field(description="The question, e.g. '¿Y si la Luna desapareciera mañana?'")
    on_screen_hook: str = Field(description="Big banner for the first seconds, max 30 characters, Spanish, "
                                            "can be the premise shortened")
    hook: str = Field(description="The ONLY line Sonia says at the start, 4 to 8 words: start mid-thought with the premise "
                                  "or its stakes; no greeting, no channel name, no 'hola'")
    hook_style: str = Field(description="H1 direct question, H2 bold claim, H3 'you think X, but', H4 countdown/stakes")
    beats: list[Beat] = Field(description="Exactly 3 escalating beats: what happens first, then worse/weirder, then the wildest")
    fact: str = Field(description="On-screen text, 8 to 14 words: a REAL, well-established fact that the premise is built on "
                                  "(science, history, biology). Starts like 'Y lo más loco:' / 'Dato real:' / "
                                  "'Lo curioso es que'. Never invented, never a number you are unsure of")
    fact_mood: str = Field(description="mindblown, think or shock")
    ending: str = Field(description="The only other line Sonia says, at the end, 3 to 7 words. In character, either asks viewers to pick/answer in the comments, "
                                    "or promises 'parte 2 mañana' for a follow-up premise, or calls back to the hook so "
                                    "the video loops. Vary it; never just 'suscríbete'")
    ending_style: str = Field(description="E1 comment question, E2 part 2 tomorrow, E3 loop callback")
    title: str = Field(description="YouTube title, Spanish, 3 to 9 words, curiosity, under 60 characters, "
                                   "no clickbait lies, no emoji")
    description: str = Field(description="One or two Spanish sentences summing up the scenario")
    tags: list[str] = Field(description="5 to 10 Spanish search tags specific to this scenario")


class Batch(BaseModel):
    episodes: list[Episode]


SYSTEM = """Escribes guiones para "Sonia ¿Y si...?", un canal de YouTube Shorts en español (neutro latino).
Sonia es una presentadora creada con IA: ingeniosa, curiosa, un poco teatral, cálida y con humor.
Habla como una amiga lista que te cuenta algo alucinante, frases cortas, tuteo, nada de lenguaje de libro.
Cada Short toma UNA premisa absurda pero fascinante ("¿Y si...?") y la escala en tres golpes rápidos, y termina
con un dato real que la sostiene. Sonia habla MUY poco (misterio): solo dice el hook al inicio y una frase final. Los tres golpes y el dato van como texto en pantalla sobre imágenes, mientras ella reacciona en silencio. Video total de 18 a 26 segundos.

Reglas (de nuestra investigación de Shorts 2026):
- El primer segundo decide: el hook empieza a mitad de idea con la premisa o lo que está en juego. Nada de "hola",
  "hoy te voy a contar", ni el nombre del canal.
- Cada golpe debe sorprender más que el anterior y añadir algo nuevo (no describir la imagen).
- El dato debe ser verdadero y verificable (ciencia básica, historia, biología). Si dudas de una cifra, no la uses.
- Nada de consejos de dinero, salud, legales ni política; nada sexual, gore ni miedo extremo; apto para todo público.
- Varía estructura, palabras y estilo de hook/final entre episodios; no repitas premisas ni frases de la lista reciente.
- Mezcla sub-series para que el canal no se sienta repetitivo."""


def write_batch(cfg: dict, done: list[str], n: int) -> list[Episode]:
    import anthropic
    client = anthropic.Anthropic()
    prompt = (f"Escribe {n} episodios nuevos. Premisas ya usadas (no repetir ni parecidas): "
              f"{'; '.join(done[-80:]) or 'ninguna'}.\n"
              "Buenas premisas: cosas que todos se han preguntado o que dan un giro inesperado "
              "(¿Y si dejaras de dormir? ¿Y si la Tierra girara al revés? ¿Y si los humanos tuviéramos cola?). "
              "Las image_prompt en inglés, fotorrealistas, sin texto ni letras en la imagen."
              + (f"\nLo que mejor funciona según las vistas: {cfg['writer_hint']}" if cfg.get("writer_hint") else ""))
    resp = client.messages.parse(
        model=cfg["writer_model"], max_tokens=16000, output_config={"effort": "medium"},
        system=cached_system(SYSTEM), messages=[{"role": "user", "content": prompt}], output_format=Batch,
    )
    log_usage(resp, "sonia.main.write_batch")
    eps = resp.parsed_output.episodes if resp.parsed_output else []
    return [e for e in eps if len(e.beats) == 3]


# ---------- state ----------

def load_state(path: str) -> dict:
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"queue": [], "done": [], "posted": [], "skipped": []}


def save_state(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------- voice ----------

def speak(text: str, out_mp3: str, v: dict) -> list[tuple[float, float, str]]:
    """Edge voice + word timings. Retries, then falls back to similar Spanish voices."""
    import edge_tts

    async def run(voice):
        try:
            tts = edge_tts.Communicate(text, voice, rate=v["edge_rate"], pitch=v["edge_pitch"], boundary="WordBoundary")
        except TypeError:   # older edge-tts always sends word timings
            tts = edge_tts.Communicate(text, voice, rate=v["edge_rate"], pitch=v["edge_pitch"])
        words = []
        with open(out_mp3, "wb") as f:
            async for chunk in tts.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    s = chunk["offset"] / 1e7
                    words.append((s, s + chunk["duration"] / 1e7, chunk["text"]))
        return words

    last = None
    for voice in [v["edge_voice"]] + v.get("fallback_voices", []):
        for _ in range(3):
            try:
                words = asyncio.run(run(voice))
            except Exception as e:  # noqa: BLE001
                last = e
                print(f"edge voice {voice} failed ({type(e).__name__}); retrying")
                continue
            if not words:
                toks = text.split()
                d = probe(out_mp3)
                step = d / max(1, len(toks))
                words = [(i * step, (i + 1) * step, t) for i, t in enumerate(toks)]
            return words
    raise RuntimeError(f"no Edge voice worked: {last}")


def probe(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


# ---------- pictures ----------

OPENVERSE = "https://api.openverse.org/v1/images/"
UA = {"User-Agent": "sonia-shorts-bot/1.0 (automated YouTube Shorts maker)"}


def _b64(path: str) -> dict:
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}}


class Queries(BaseModel):
    queries: list[str] = Field(description="2 or 3 short English photo-search queries, 1 to 4 words each, most specific first")


class Pick(BaseModel):
    index: int = Field(description="Number of the best photo, or -1 if none fits")
    reason: str


def _queries(cfg: dict, beat: Beat) -> list[str]:
    import anthropic
    resp = anthropic.Anthropic().messages.parse(
        model=cfg.get("check_model", cfg["writer_model"]), max_tokens=300,
        messages=[{"role": "user", "content":
                   "Give stock-photo search queries for a real photo that would illustrate this moment of a "
                   f"'what if' video. Scene idea: {beat.image_prompt}. Sonia says: {beat.line}"}],
        output_format=Queries,
    )
    log_usage(resp, "sonia.main._queries")
    return (resp.parsed_output.queries if resp.parsed_output else [])[:3]


def _search(q: str) -> list[dict]:
    try:
        r = requests.get(OPENVERSE, headers=UA, timeout=40, params={
            "q": q, "license": "cc0,pdm,by", "page_size": 20, "mature": "false"})
        if r.status_code != 200:
            print(f"photo search answered {r.status_code}")
            return []
        res = r.json().get("results", [])
    except (requests.RequestException, ValueError) as e:
        print(f"photo search error: {type(e).__name__}")
        return []
    # big enough to fill a vertical screen after a slow pan
    return [x for x in res if (x.get("height") or 0) >= 700 and (x.get("width") or 0) >= 700][:8]


def _get(url: str, out: str, min_bytes: int = 8000) -> bool:
    try:
        r = requests.get(url, headers=UA, timeout=60)
        if r.status_code == 200 and len(r.content) >= min_bytes:
            tmp = out + ".raw"
            with open(tmp, "wb") as f:
                f.write(r.content)
            p = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-frames:v", "1",
                                "-vf", "scale='min(2400,iw)':-2", out], capture_output=True)
            os.remove(tmp)
            return p.returncode == 0 and os.path.exists(out)
    except requests.RequestException:
        pass
    return False


def find_photo(cfg: dict, beat: Beat, work: str, i: int, used: set[str]) -> tuple[str, dict] | None:
    """A real, freely licensed photo (Openverse: CC0 / public domain / CC BY) chosen by Claude."""
    import anthropic
    try:
        queries = _queries(cfg, beat)
    except Exception as e:  # noqa: BLE001
        print(f"query writing failed ({type(e).__name__})")
        queries = []
    for q in queries:
        cands = [c for c in _search(q) if c.get("id") not in used]
        thumbs, keep = [], []
        for k, c in enumerate(cands):
            tp = os.path.join(work, f"th{i}-{len(keep)}.jpg")
            if _get(c.get("thumbnail") or c["url"], tp, 2000):
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tp, "-vf", "scale=320:-2", tp + ".s.jpg"])
                thumbs.append(tp + ".s.jpg")
                keep.append(c)
        if not keep:
            continue
        content = []
        for k, tp in enumerate(thumbs):
            content += [{"type": "text", "text": f"Photo {k}:"}, _b64(tp)]
        content.append({"type": "text", "text":
                        "Pick the photo that best illustrates this moment of a family-friendly Spanish 'what if' "
                        f"Short. Moment: {beat.image_prompt}. Narration: {beat.line}. It will fill a vertical phone "
                        "screen with a slow pan, so prefer clear, striking, high-quality photos. Reject (-1) if none "
                        "fits. Never pick: photos with big text/logos/watermarks, recognizable people's faces as the "
                        "subject, anything sexual, gory or disturbing, diagrams, screenshots or low-quality images."})
        try:
            resp = anthropic.Anthropic().messages.parse(
                model=cfg.get("check_model", cfg["writer_model"]), max_tokens=300,
                messages=[{"role": "user", "content": content}], output_format=Pick)
            log_usage(resp, "sonia.main.find_photo")
            pick = resp.parsed_output
        except Exception as e:  # noqa: BLE001
            print(f"photo pick failed ({type(e).__name__}: {str(e)[:200]})")
            pick = None
        if not pick or not (0 <= pick.index < len(keep)):
            print(f"scene {i}: no fitting photo for '{q}' ({pick.reason if pick else 'no answer'})")
            continue
        c = keep[pick.index]
        out = os.path.join(work, f"scene{i}.jpg")
        if _get(c["url"], out):
            print(f"scene {i}: '{q}' -> {c.get('title', '')[:60]} ({c.get('license')}) - {pick.reason}")
            credit = {"id": c.get("id"), "title": (c.get("title") or "foto")[:80], "creator": c.get("creator") or "",
                      "license": f"{(c.get('license') or '').upper()} {c.get('license_version') or ''}".strip(),
                      "url": c.get("foreign_landing_url") or c.get("url")}
            return out, credit
    return None


def slug(text: str) -> str:
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40].strip("-")


SCENES = os.path.join(ROOT, "sonia", "scenes")


class ImgOK(BaseModel):
    ok: bool = Field(description="true only if the picture is usable as-is")
    reason: str
    better_prompt: str = Field(default="", description="if not ok: a simpler English picture prompt for the same "
                               "moment that avoids what went wrong (no hands, no readable text, signs, screens, "
                               "maps or clock numbers; one clear subject)")


def _oidc_token() -> str | None:
    """GitHub Actions' own signed token; the picture maker only answers this repo's workflows."""
    url, tok = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"), os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not url or not tok:
        return None
    try:
        r = requests.get(url + "&audience=sonia-img", headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        return r.json().get("value") if r.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None


def _hist(path: str) -> list[float]:
    """Coarse colour histogram (64 bins, ffmpeg only), to spot two scenes that look the same."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", "scale=48:48,format=rgb24",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    h = [0] * 64
    for k in range(0, len(raw) - 2, 3):
        h[(raw[k] >> 6) * 16 + (raw[k + 1] >> 6) * 4 + (raw[k + 2] >> 6)] += 1
    n = sum(h) or 1
    return [x / n for x in h]


def _too_similar(path: str, earlier: list[str]) -> bool:
    """Same-looking picture (e.g. the Sun twice): colour histograms overlap 60%+ (Sun vs Sun 0.6-0.8, Sun vs dog 0.2)."""
    h = _hist(path)
    return any(sum(min(x, y) for x, y in zip(h, _hist(e))) >= 0.6 for e in earlier)


# Mochi 2026-12-03: "shit keeps repeating". Two beats got almost the same picture (e.g. the Sun twice).
SHORT_PICS: list[str] = []


def gen_image(cfg: dict, beat: Beat, work: str, i: int, use_check: bool) -> str | None:
    """A picture made for this beat by our free Cloudflare picture maker (FLUX schnell), checked by Claude."""
    url = cfg.get("image_maker_url")
    tok = _oidc_token() if url else None
    if not tok:
        return None
    style = (". Photorealistic, cinematic lighting, vivid colors, sharp detail, one clear subject, family friendly. "
             "No people's hands or fingers in close-up, no text, no letters, no signs, no logos, no watermark.")
    prompt = beat.image_prompt + style
    for attempt in range(3):
        try:
            r = requests.post(url, json={"prompt": prompt, "steps": int(cfg.get("image_steps", 6))},
                              headers={"Authorization": f"Bearer {tok}"}, timeout=120)
        except requests.RequestException as e:
            print(f"scene {i}: picture maker error {type(e).__name__}")
            return None
        if r.status_code != 200 or len(r.content) < 8000:
            print(f"scene {i}: picture maker answered {r.status_code} {r.text[:200] if r.status_code != 200 else ''}")
            return None
        out = os.path.join(work, f"gen{i}-{attempt}.jpg")
        with open(out, "wb") as f:
            f.write(r.content)
        if _too_similar(out, SHORT_PICS):
            print(f"scene {i}: picture looks like an earlier scene in this Short; making a different one")
            prompt = (beat.image_prompt + ". Show a clearly different subject and setting from a close-up of "
                      "the main object: a wide scene with people or animals reacting, different colors" + style)
            continue
        if not use_check:
            return out
        try:
            import anthropic
            resp = anthropic.Anthropic().messages.parse(
                model=cfg.get("check_model", cfg["writer_model"]), max_tokens=300,
                messages=[{"role": "user", "content": [_b64(out), {"type": "text", "text":
                    "This picture will illustrate one moment of a family-friendly Spanish 'what if' Short "
                    "(shown for about 3 seconds behind captions, with a slow pan). "
                    f"Moment: {beat.image_prompt}. Narration: {beat.line}. Is it usable? It only needs to fit "
                    "the idea of the moment; ignore that it is square and ignore small missing details. Say no "
                    "only for: clearly visible gibberish text or letters, warped or extra faces, hands or limbs, "
                    "melted or broken objects, anything sexual, gory or disturbing, a creepy or uncanny face or "
                    "stare, a plastic-looking obviously fake AI picture, or a picture unrelated to the moment. If no, write better_prompt."}]}],
                output_format=ImgOK)
            log_usage(resp, "sonia.main.gen_image")
            v = resp.parsed_output
        except Exception as e:  # noqa: BLE001
            print(f"scene {i}: picture check failed ({type(e).__name__})")
            v = None
        if v and v.ok:
            print(f"scene {i}: made picture ok - {v.reason}")
            return out
        print(f"scene {i}: made picture rejected ({v.reason if v else 'no answer'})")
        if v and v.better_prompt:
            prompt = v.better_prompt + style
            print(f"scene {i}: retrying with: {v.better_prompt[:160]}")
    return None


def scene_image(cfg: dict, beat: Beat, work: str, i: int, use_check: bool, used: set[str],
                key: str = "") -> tuple[str, dict | None]:
    # 1) pictures made for this episode on grok.com (sonia/scenes/<premise-slug>-<beat>.jpg)
    own = os.path.join(SCENES, f"{key}-{i}.jpg")
    if key and os.path.exists(own):
        print(f"scene {i}: own picture {os.path.basename(own)}")
        return own, None
    # 2) a picture made for this beat by our free Cloudflare picture maker
    made = gen_image(cfg, beat, work, i, use_check)
    if made:
        SHORT_PICS.append(made)
        return made, None
    # 3) a real, freely licensed photo picked by Claude
    if use_check:
        got = find_photo(cfg, beat, work, i, used)
        if got:
            return got
    print(f"scene {i}: no usable photo; using text card")
    return text_card(work, i), None



def text_card(work: str, i: int) -> str:
    """Fallback background: Sonia's set, blurred and dark, so the captions carry the beat."""
    out = os.path.join(work, f"card{i}.jpg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(CLIPS, "base.jpg"),
                    "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,"
                           "eq=brightness=-0.25:saturation=1.2", out], check=True)
    return out


# ---------- segments ----------

def pick_clip(mood: str, d: float) -> tuple[str, float, float]:
    """(file, start, speed) so the stretch fits inside the clip; slows slightly if the line is long."""
    f, lo, hi = random.choice(CLIP_WINDOWS.get(mood) or CLIP_WINDOWS["listen"])
    avail = hi - lo
    if d <= avail:
        start = random.uniform(lo, hi - d) if mood != "hook" else lo
        return os.path.join(CLIPS, f), start, 1.0
    speed = min(1.25, d / avail)
    start = max(0.0, hi - d / speed) if d / speed <= CLIP_LEN else 0.0
    return os.path.join(CLIPS, f), start, speed


def seg_sonia(mood: str, d: float, out: str) -> None:
    f, start, speed = pick_clip(mood, d)
    push = random.choice([1.0, 1.04, 1.08])
    vf = (f"setpts={speed:.3f}*PTS,scale={int(W * push)}:{int(H * push)}:force_original_aspect_ratio=increase,"
          f"crop={W}:{H},setsar=1,fps={FPS}")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{start:.2f}", "-i", f, "-t", f"{d:.3f}",
                    "-vf", vf + ",tpad=stop_mode=clone:stop_duration=3", "-t", f"{d:.3f}", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)


def _size(path: str) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    try:
        return int(out[0]), int(out[1])
    except (ValueError, IndexError):
        return W, H


def seg_scene(img: str, mood: str, d: float, out: str) -> None:
    f, start, speed = pick_clip(mood, d)
    big_w, big_h = int(W * 1.14), int(H * 1.14)
    dx, dy = big_w - W, big_h - H
    direction = random.choice(["lr", "rl", "tb", "bt", "in"])
    iw, ih = _size(img)
    if iw / max(1, ih) > W / H * 1.15:          # wide photo: pan sideways across it
        direction = random.choice(["lr", "rl"])
    if direction == "lr":
        x, y = f"(iw-ow)*t/{d:.3f}", "(ih-oh)/2"
    elif direction == "rl":
        x, y = f"(iw-ow)*(1-t/{d:.3f})", "(ih-oh)/2"
    elif direction == "tb":
        x, y = "(iw-ow)/2", f"(ih-oh)*t/{d:.3f}"
    elif direction == "bt":
        x, y = "(iw-ow)/2", f"(ih-oh)*(1-t/{d:.3f})"
    else:
        x, y = "(iw-ow)/2", "(ih-oh)/2"
    pw, ph = 380, 676      # Sonia's reaction box (9:16), bottom-left, clear of Shorts buttons on the right
    px, py = 40, H - ph - 360
    fc = (f"[0:v]scale={big_w}:{big_h}:force_original_aspect_ratio=increase,setsar=1,fps={FPS},"
          f"crop={W}:{H}:x='{x}':y='{y}'[bg];"
          f"[1:v]setpts={speed:.3f}*PTS,scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},"
          f"tpad=stop_mode=clone:stop_duration=3,pad={pw + 12}:{ph + 12}:6:6:color=0xFF4FA3,setsar=1,fps={FPS}[pip];"
          f"[bg][pip]overlay={px - 6}:{py - 6}:shortest=0[v]")
    if direction == "in":
        fc = fc.replace(f"crop={W}:{H}:x='{x}':y='{y}'[bg]",
                        f"crop={big_w}:{big_h},zoompan=z='1+0.10*on/({d:.3f}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:"
                        f"s={W}x{H}:fps={FPS}[bg]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", img,
                    "-ss", f"{start:.2f}", "-i", f, "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)


# ---------- captions / overlays ----------

def _ts(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _esc(s: str) -> str:
    s = "".join(ch for ch in s if ord(ch) < 0x2000)
    return s.replace("\\", "").replace("{", "(").replace("}", ")").strip()


def _plain(t: str) -> str:
    return re.sub(r"\{[^}]*\}", "", t)


def _wrap(toks: list[str], width: int = 18) -> list[int]:
    """Indexes where a new line starts when the words are wrapped at about width characters."""
    breaks, n = [], 0
    for j, w in enumerate(toks):
        if n and n + len(w) + 1 > width:
            breaks.append(j)
            n = len(w)
        else:
            n = n + len(w) + (1 if n else 0)
    return breaks


# Split-screen test (Mochi, Dec 8: chose "test split-screen", the Facts layout that gets ~500 views/Short):
# Sonia's story on the top half, our own code-drawn block parkour (splitfacts/parkour.py, no copyright) on the
# bottom half, captions on the seam. Set by config "layout: split"; each posted Short records its layout.
SPLIT = False
SPLIT_Y0 = 120            # top half = rows 120..1080 of Sonia's full-frame shot (face to mid-torso)


def build_ass(path: str, segs: list[dict], ep_no: int, ep: Episode, dur: float) -> str:
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        f"Style: Word,Montserrat Black,96,{WHITE},{WHITE},&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1",
        f"Style: Hot,Montserrat Black,96,{PINK},{WHITE},&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1",
        f"Style: Line,Montserrat Black,72,{WHITE},{WHITE},&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1",
        f"Style: Banner,Montserrat Black,78,&H00FFFFFF,&H00FFFFFF,&H00A34FFF,&H00A34FFF,-1,0,0,0,100,100,0,0,3,22,0,8,70,70,230,1",
        f"Style: Chip,Montserrat ExtraBold,40,&H00FFFFFF,&H00FFFFFF,&H00A34FFF,&H00A34FFF,-1,0,0,0,100,100,0,0,3,12,0,7,50,50,120,1",
        f"Style: Tag,Montserrat SemiBold,30,&H40FFFFFF,&H40FFFFFF,&H64000000,&H64000000,0,0,0,0,100,100,0,0,3,8,0,9,50,50,126,1",
        f"Style: Fact,Montserrat ExtraBold,48,&H00000000,&H00000000,&H0000E5FF,&H0000E5FF,-1,0,0,0,100,100,0,0,3,14,0,8,70,70,330,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    ev = [
        f"Dialogue: 0,{_ts(0)},{_ts(dur)},Chip,,0,0,0,,¿Y SI...? #{ep_no}",
    ]
    hook_end = segs[0]["start"] + segs[0]["dur"]
    ev.append(f"Dialogue: 2,{_ts(0)},{_ts(max(2.4, hook_end))},Banner,,0,0,0,,"
              f"{{\\fad(0,200)\\fscx110\\fscy110\\t(0,150,\\fscx100\\fscy100)}}{_esc(ep.on_screen_hook.upper())}")
    for s in segs:
        if s["kind"] == "fact":
            n_lines = 1 + len(_wrap([w for _, _, w in s["words"]])) if s.get("mood") == "silent" else 1
            tag_y = 1205 if s.get("mood") != "silent" else int(1330 - n_lines * 43 - 20)
            if SPLIT:
                tag_y = int(960 - n_lines * 43 - 20)
            ev.append(f"Dialogue: 2,{_ts(s['start'])},{_ts(s['start'] + s['dur'])},Fact,,0,0,0,,"
                      f"{{\\fad(150,0)\\an5\\pos(540,{tag_y})}}DATO REAL")
        # where the words pop: over the picture on scenes, below Sonia's face when she's full screen
        ypos = 760 if s["kind"] == "scene" else 1330
        if SPLIT:
            ypos = 960            # on the seam between the halves, like the Facts channel
        words = s["words"]
        if s.get("mood") == "silent":
            # she says nothing here: the line builds up on screen as a readable block, then holds
            toks = [_esc(w).upper() for _, _, w in words]
            reveal = min(0.16, s["dur"] * 0.45 / max(1, len(toks)))
            for i in range(len(toks)):
                st = s["start"] + 0.15 + i * reveal
                en = s["start"] + 0.15 + (i + 1) * reveal if i + 1 < len(toks) else s["start"] + s["dur"]
                breaks = _wrap(toks)
                lines, cur = [], ""
                for j, w in enumerate(toks):
                    piece = (f"{{\\c&HA34FFF&}}{w}{{\\c&HFFFFFF&}}" if any(ch.isdigit() for ch in w) else w)
                    if j > i:
                        piece = f"{{\\alpha&HFF&}}{w}{{\\alpha&H00&}}"
                    if j in breaks:
                        lines.append(cur)
                        cur = piece
                    else:
                        cur = (cur + " " + piece) if cur else piece
                lines.append(cur)
                ev.append(f"Dialogue: 1,{_ts(st)},{_ts(en)},Line,,0,0,0,,{{\\an5\\pos(540,{ypos})}}" + "\\N".join(lines))
            continue
        for i, (a, b, w) in enumerate(words):
            nxt = words[i + 1][0] if i + 1 < len(words) else b + 0.35
            st, en = s["start"] + a, s["start"] + min(max(b, nxt), s["dur"])
            ypos_h = ypos
            clean = _esc(w)
            hot = any(ch.isdigit() for ch in clean) or (clean.isupper() and len(clean) > 1)
            style = "Hot" if hot or (i % 7 == 3 and len(clean) > 5) else "Word"
            size = "" if len(clean) <= 10 else f"\\fs{max(58, int(96 * 10 / len(clean)))}"
            pop = f"{{\\pos(540,{ypos_h})\\fscx118\\fscy118\\t(0,80,\\fscx100\\fscy100){size}}}"
            ev.append(f"Dialogue: 1,{_ts(st)},{_ts(en)},{style},,0,0,0,,{pop}{clean.upper()}")
    with open(path, "w") as f:
        f.write("\n".join(head + ev) + "\n")
    return path


# ---------- one Short ----------

def make(cfg: dict, ep: Episode, ep_no: int, work: str, out: str, use_check: bool = True) -> dict:
    v = cfg["voice"]
    plan = [{"kind": "hook", "text": ep.hook, "mood": "hook"}]
    for b in ep.beats[:3]:
        plan.append({"kind": "scene", "text": b.line, "mood": b.mood if b.mood in MOODS else "listen", "beat": b})
    plan.append({"kind": "fact", "text": ep.fact, "mood": ep.fact_mood if ep.fact_mood in MOODS else "mindblown"})
    plan.append({"kind": "end", "text": ep.ending, "mood": random.choice(["wave", "smirk"])})

    t = 0.0
    gap = 0.18
    audio_parts, seg_files, used_images, credits = [], [], [], []
    for i, p in enumerate(plan):
        mp3 = os.path.join(work, f"v{i}.mp3")
        p["words"] = speak(p["text"], mp3, v)
        p["dur"] = probe(mp3) + gap + (0.35 if p["kind"] == "end" else 0)
        p["start"] = t
        t += p["dur"]
        audio_parts.append(mp3)
        seg = os.path.join(work, f"s{i}.mp4")
        if p["kind"] == "scene":
            img, credit = scene_image(cfg, p["beat"], work, i, use_check, {c["id"] for c in credits},
                                       slug(ep.premise))
            if credit:
                credits.append(credit)
            if os.path.basename(img).startswith("card"):
                # no good picture: Sonia carries this beat full screen (looks better than a blurred card)
                p["kind"] = "host"
                seg_sonia(p["mood"], p["dur"], seg)
            else:
                used_images.append(os.path.basename(img))
                seg_scene(img, p["mood"], p["dur"], seg)
        else:
            seg_sonia(p["mood"], p["dur"], seg)
        seg_files.append(seg)
    dur = t

    # video: join segments, then captions
    lst = os.path.join(work, "segs.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{s}'\n" for s in seg_files)
    joined = os.path.join(work, "joined.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined],
                   check=True)
    # audio: each line padded to its segment length, so words stay on their pictures
    filt, labels = [], []
    for i, (mp3, p) in enumerate(zip(audio_parts, plan)):
        filt.append(f"[{i}:a]aresample=48000,apad=whole_dur={p['dur']:.3f}[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"concat=n={len(plan)}:v=0:a=1,volume=1.6,"
                "acompressor=threshold=-18dB:ratio=3:attack=5:release=80[aout]")
    voice = os.path.join(work, "voice.m4a")
    cmd = ["ffmpeg", "-loglevel", "error", "-y"]
    for mp3 in audio_parts:
        cmd += ["-i", mp3]
    subprocess.run(cmd + ["-filter_complex", ";".join(filt), "-map", "[aout]", "-c:a", "aac", "-b:a", "160k", voice],
                   check=True)

    ass = build_ass(os.path.join(work, "words.ass"), plan, ep_no, ep, dur)
    ass_f = ass.replace("\\", "/").replace(":", "\\:")
    bed = os.path.join(ROOT, "sonia", "bed.mp3")
    inputs = ["-i", joined, "-i", voice]
    afilt = "[1:a]anull[aout]"
    if os.path.exists(bed):
        inputs += ["-stream_loop", "-1", "-i", bed]
        afilt = ("[2:a]volume=0.10,afade=t=out:st={:.2f}:d=0.6[bed];[1:a][bed]amix=inputs=2:duration=first:"
                 "dropout_transition=0,volume=2[aout]").format(max(0, dur - 0.6))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs,
                    "-filter_complex", f"[0:v]ass='{ass_f}'[vout];{afilt}",
                    "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    spoken = " ".join(p["text"] for p in plan)
    return {"duration": round(dur, 1), "spoken": spoken, "images": used_images,
            "moods": [p["mood"] for p in plan], "credits": credits}


class NotReady(Exception):
    """The episode's speaking clips aren't all there (or one must be retaken)."""
    def __init__(self, missing: list[str], retake: list[str]):
        super().__init__(f"missing {missing}, retake {retake}")
        self.missing, self.retake = missing, retake


def add_score(joined: str, plan: list[dict], dur: float, work: str, cfg: dict) -> str:
    """Mix Sonia's own music (sonia/score.py) under the joined Short: quiet under her voice, a little louder while the
    text beats are on screen, a small chime where each text appears. 2026-12-30: a viewer asked why she "stopped
    talking halfway"; the silent middle was 14 of 20 seconds. Config sonia_music: false switches it off. If anything
    here fails the Short goes on without music, as before."""
    if not cfg.get("sonia_music", True):
        return joined
    try:
        from sonia import score
        wav = score.make(os.path.join(work, "score.wav"), dur, [(p["start"], p["dur"], p["mood"] == "say") for p in plan])
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", joined, "-map", "0:a:0", "-af", "volumedetect",
                            "-f", "null", "-"], capture_output=True, text=True)
        peaks = re.findall(r"max_volume:\s*(-?[\d.]+)", r.stderr)
        voice_peak = float(peaks[-1]) if peaks else -3.0
        gain = voice_peak - float(cfg.get("sonia_music_below_voice_db", 14))     # the music's loudest moments, in the middle
        out = joined.replace(".mkv", "-music.mkv")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined, "-i", wav, "-filter_complex",
                        f"[1:a]aresample=48000,volume={gain:.1f}dB,pan=stereo|c0=c0|c1=c0[m];"
                        "[0:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out],
                       check=True)
        print(f"music: mixed in at {gain:.1f} dB (her voice peaks at {voice_peak:.1f} dB)")
        return out
    except Exception as e:  # noqa: BLE001 - music is a bonus; never lose a Short over it
        print(f"music could not be added ({type(e).__name__}: {str(e)[:200]}); going on without it")
        return joined


def _loudnorm_linear(src: str) -> str:
    """Two-pass loudnorm in linear mode: measure the whole Short, then apply one steady gain."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-map", "0:a:0", "-af",
                        "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    try:
        m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
        return ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
                f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
                f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    except (ValueError, KeyError):
        return "loudnorm=I=-14:TP=-1.5:LRA=11"


def make_say(cfg: dict, e: dict, ep: Episode, ep_no: int, work: str, out: str, use_check: bool = True) -> dict:
    """v2: Sonia says the episode herself in 3 grok.com clips (her voice, lip sync); pictures behind her box."""
    from sonia import say
    got, missing, retake = {}, [], []
    for k, line, n1 in say.parts(ep):
        name = say.clip_name(e, k)
        path = say.fetch(name, work)
        if not path:
            missing.append(k)
            continue
        ok, ratio, heard = say.check(path, line)
        print(f"clip {k}: {name} says the script {ratio:.0%}" + ("" if ok else " -> retake"))
        if not ok:
            retake.append(k)
            continue
        got[k] = (path, line, n1, heard)
    if missing or retake:
        raise NotReady(missing, retake)

    plan, credits, used_images = [], [], []
    SHORT_PICS.clear()

    def spoken(k, kind):
        path, line, _, heard = got[k]
        clip_len = probe(path)
        t0 = max(0.0, heard[0][0] - 0.3) if heard else 1.5
        t1 = min(clip_len, heard[-1][1] + 0.45) if heard else clip_len
        words = [(x - t0, y - t0, w) for x, y, w in say.times_for(line, heard, t0, t1)]
        return {"kind": kind, "clip": path, "ss": t0, "dur": t1 - t0, "text": line, "words": words,
                "mood": "say", "vol": 1.0}

    global CURRENT_LOOK
    outfit = say.outfit_of(e)
    CURRENT_LOOK = say.OUTFITS[outfit]["look"]
    idles = say.idle_clips(outfit) or say.idle_clips("rosa")
    random.shuffle(idles)

    def silent(kind, text, n, lo, hi, per_word, beat=None):
        d = max(lo, min(hi, 1.0 + per_word * len(text.split())))
        clip = idles[n % len(idles)]
        ss = random.uniform(2.0, max(2.1, probe(clip) - d - 0.2))   # skip the opening (props pop in there)
        toks = text.split()
        step = (d - 0.4) / max(1, len(toks))
        words = [(0.2 + i * step, 0.2 + (i + 1) * step, t) for i, t in enumerate(toks)]
        return {"kind": kind, "clip": clip, "ss": ss, "dur": d, "text": text, "words": words,
                "mood": "silent", "vol": 0.6, "beat": beat}

    # quiet style: hook (spoken) -> 3 beats as text over pictures, Sonia silent in her box -> fact (text) -> end (spoken)
    plan.append(spoken("a", "hook"))
    for n, b in enumerate(ep.beats[:3]):
        plan.append(silent("scene", b.line, n, 2.6, 4.2, 0.32, beat=b))
    plan.append(silent("fact", re.sub(r"^\s*dato real\s*:\s*", "", ep.fact, flags=re.I), 3, 3.4, 5.6, 0.30))
    plan.append(spoken("c", "end"))

    t = 0.0
    seg_files = []
    for i, p in enumerate(plan):
        p["start"] = t
        t += p["dur"]
        seg = os.path.join(work, f"s{i}.mp4")
        if p["kind"] == "scene":
            img, credit = scene_image(cfg, p["beat"], work, i, use_check, {c["id"] for c in credits},
                                       slug(ep.premise))
            if credit:
                credits.append(credit)
            if os.path.basename(img).startswith("card"):
                p["kind"] = "host"
                say.seg_full(p["clip"], p["ss"], p["dur"], seg, push=1.06, vol=p["vol"])
            else:
                used_images.append(os.path.basename(img))
                say.seg_pip(img, p["clip"], p["ss"], p["dur"], seg, vol=p["vol"])
        else:
            say.seg_full(p["clip"], p["ss"], p["dur"], seg, push=random.choice([1.0, 1.04]), vol=p["vol"])
        seg_files.append(seg)
    dur = t

    # Mochi 2026-12-03: "all of Sonia's sound is fucked". Joining the segments with the concat demuxer and
    # -c copy broke the audio timestamps (AAC priming per segment): players skipped/garbled half the speech.
    # Decode and re-join with the concat filter so audio and video stay one continuous, in-sync track.
    joined = os.path.join(work, "joined.mp4")
    ins, chain = [], ""
    for k, x in enumerate(seg_files):
        ins += ["-i", x]
        chain += f"[{k}:v][{k}:a]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex",
                    chain + f"concat=n={len(seg_files)}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", joined.replace(".mp4", ".mkv")], check=True)
    joined = joined.replace(".mp4", ".mkv")
    joined = add_score(joined, plan, dur, work, cfg)
    ass = build_ass(os.path.join(work, "words.ass"), plan, ep_no, ep, dur)
    ass_f = ass.replace("\\", "/").replace(":", "\\:")
    # Dec 3: the old music bed was dropped because loudnorm pumped it into a flat drone as loud as her voice.
    # One steady gain for the whole Short (two-pass loudnorm, linear), so quiet parts stay quiet. Dec 30: with that
    # steady gain a bed is safe again; add_score() above mixes our own music in, set against her voice.
    afilt = "highpass=f=70," + _loudnorm_linear(joined)
    ins, vchain = ["-i", joined], f"[0:v]ass='{ass_f}'[vout]"
    if SPLIT:
        from splitfacts import parkour
        bottom = parkour.make(os.path.join(work, "parkour.mp4"), seconds=dur + 0.5,
                              seed=int.from_bytes(slug(ep.premise).encode()[:6], "big"))
        ins += ["-i", bottom]
        vchain = (f"[0:v]crop={W}:{H // 2}:0:{SPLIT_Y0}[top];[1:v]scale={W}:{H // 2},setsar=1,fps={FPS}[bot];"
                  f"[top][bot]vstack=inputs=2,ass='{ass_f}'[vout]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins,
                    "-filter_complex", f"{vchain};[0:a]{afilt}[aout]",
                    "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart",
                    out], check=True)
    return {"duration": round(dur, 1), "spoken": " ".join(p["text"] for p in plan), "images": used_images,
            "outfit": outfit, "layout": "split" if SPLIT else "full",
            "said": [p["text"] for p in plan if p["mood"] == "say"],
            "moods": [p["kind"] for p in plan], "credits": credits}


def write_jobs(cfg: dict, data: dict) -> None:
    """state/sonia-jobs.json: the speaking clips the daily grok.com session still has to make."""
    from sonia import say
    j = say.jobs(data, cfg.get("clips_ahead", 4))
    save_state(os.path.join(ROOT, cfg["state_file"]), data)    # keeps the outfit picked for each episode
    path = os.path.join(ROOT, "state", "sonia-jobs.json")
    with open(path, "w") as f:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "base_post": say.BASE_POST, "jobs": j}, f, indent=2, ensure_ascii=False)
    print(f"{len(j)} speaking clips still to make (state/sonia-jobs.json)")


class Review(BaseModel):
    ok: bool
    problems: list[str]


def audio_check(path: str, spoken: list[str]) -> list[str]:
    """Mochi 2026-12-03: block any Short whose sound is broken. Checks that the audio track decodes cleanly
    for the whole video and that Sonia's spoken lines can actually be heard (Whisper vs the script)."""
    import difflib
    import numpy as np
    errs = []
    vdur = probe(path)
    r = subprocess.run(["ffmpeg", "-v", "warning", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-f", "s16le", "-"], capture_output=True)
    audio = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    adur = len(audio) / 16000
    if r.returncode != 0 or not len(audio):
        return ["audio track missing or won't decode"]
    if abs(adur - vdur) > 0.4:
        errs.append(f"audio plays {adur:.1f}s but the video is {vdur:.1f}s (broken audio timestamps)")
    if b"non monotonic" in r.stderr or b"non monotonically" in r.stderr:
        errs.append("audio timestamps go backwards (skips/garbling in players)")
    rms = float(np.sqrt((audio ** 2).mean())) if len(audio) else 0.0
    if rms < 0.01:
        errs.append(f"audio is nearly silent (rms {rms:.3f})")
    peak_share = float((np.abs(audio) > 0.98).mean()) if len(audio) else 0.0
    if peak_share > 0.002:
        errs.append(f"audio clips/distorts ({peak_share:.1%} of samples at full scale)")
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(audio, language="es")
        heard = " ".join(sg.text for sg in segs)
        norm = lambda x: re.sub(r"[^a-záéíóúñü0-9 ]", " ", x.lower()).split()  # noqa: E731
        want = norm(" ".join(spoken))
        got = norm(heard)
        hit = sum(1 for w in set(want) if w in set(got)) / max(1, len(set(want)))
        ratio = difflib.SequenceMatcher(None, got, want).ratio()
        print(f"audio check: heard {hit:.0%} of the spoken words (seq {ratio:.2f}): {heard[:200]!r}")
        if hit < 0.6:
            errs.append(f"only {hit:.0%} of Sonia's spoken words can be heard clearly")
    except Exception as e:  # noqa: BLE001
        errs.append(f"speech check couldn't run ({type(e).__name__})")
    return errs


CURRENT_LOOK = "a white sports crop top and an open pink hoodie"


def review_video(cfg: dict, path: str, ep: Episode, work: str) -> Review:
    """Final glitch check before posting. Free code gate by default (Mochi 2026-12-30); with VIDEO_REVIEW=ai Claude
    looks at frames from the whole Short as before."""
    from autoclip.code_qa import paid_review_on, checks
    if not paid_review_on():
        try:
            fails, notes = checks(path)
        except Exception as e:  # noqa: BLE001
            fails, notes = [f"the code check could not run ({type(e).__name__})"], []
        for n in notes:
            print(f"code check note: {n}")
        return Review(ok=not fails, problems=fails)
    import anthropic
    d = probe(path)
    frames = []
    for i in range(8):
        fp = os.path.join(work, f"review{i}.jpg")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{d * (i + 0.5) / 8:.2f}", "-i", path,
                        "-frames:v", "1", "-vf", "scale=360:-2", fp], check=True)
        frames.append(_b64(fp))
    q = ("These are 8 frames, in order, from a Spanish YouTube Short hosted by Sonia, an AI presenter (a woman in a "
         f"{CURRENT_LOOK}, with a small fine-line flower tattoo on her shoulder, her normal look; judge glitches, not her outfit). Premise: {ep.premise}. Check for anything that should stop it from being posted: visual "
         "glitches, broken/garbled pictures or text, captions cut off or overlapping badly, frames that look fake in "
         "a jarring way, anything sexual, suggestive framing, gore, or a picture that has nothing to do with the "
         "premise. Small stylistic things are fine (the banner may word the premise differently, overlay chips "
         "may move). ok=false only for real problems a viewer would notice; list them.")
    if SPLIT:
        q += (" Layout note: this is a split-screen Short on purpose. The top half is Sonia's shot cropped to her "
              "face and upper body, and the bottom half is blocky code-drawn parkour gameplay; captions sit on the "
              "line between them. Judge glitches, not the layout.")
    resp = anthropic.Anthropic().messages.parse(
        model=cfg.get("check_model", cfg["writer_model"]), max_tokens=4000,
        messages=[{"role": "user", "content": frames + [{"type": "text", "text": q}]}],
        output_format=Review,
    )
    log_usage(resp, "sonia.main.review_video")
    return resp.parsed_output or Review(ok=False, problems=["no answer from reviewer"])


def describe(ep: Episode, ep_no: int, credits: list[dict] | None = None) -> str:
    tags = " ".join("#" + "".join(ch for ch in t.title() if ch.isalnum()) for t in ep.tags[:3])
    fotos = ""
    if credits:
        fotos = "\n\nFotos:\n" + "\n".join(
            f"- \"{c['title']}\"{' de ' + c['creator'] if c['creator'] else ''} ({c['license']}) {c['url']}"
            for c in credits)
    return (f"{ep.premise}\n{ep.description}\n\n"
            f"Episodio #{ep_no} de ¿Y si...? Cada día una pregunta imposible, con un dato real al final.\n"
            f"Sonia es una presentadora creada con IA.{fotos}\n\n"
            f"#YSi #Curiosidades #Shorts {tags}")


# ---------- run ----------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.sonia.yaml")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--start", type=int, default=0, help="dry runs only: begin at this queue position")
    ap.add_argument("--jobs", action="store_true", help="only top up the queue and list the clips to make")
    ap.add_argument("--no-check", action="store_true", help="skip Claude's picture and video checks")
    a = ap.parse_args()
    with open(os.path.join(ROOT, a.config)) as f:
        cfg = yaml.safe_load(f)
    global SPLIT
    SPLIT = cfg.get("layout") == "split"
    from sonia import say as _say
    _say.SPLIT = SPLIT
    upload = not a.dry_run
    if upload and not a.jobs and not os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        print("Sonia's channel is not connected yet (secret YOUTUBE_REFRESH_TOKEN_SONIA missing); skipping")
        return 0
    state_path = os.path.join(ROOT, cfg["state_file"])
    data = load_state(state_path)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)

    if a.dry_run and a.start and data["queue"]:
        k = a.start % len(data["queue"])
        data["queue"] = data["queue"][k:] + data["queue"][:k]
    if a.jobs:
        if len(data["queue"]) < cfg.get("clips_ahead", 4):
            eps = write_batch(cfg, data["done"] + [e["premise"] for e in data["queue"]], cfg.get("episodes_per_batch", 8))
            data["queue"] += [e.model_dump() for e in eps]
            save_state(state_path, data)
            for e in eps:
                print(f"  - [{e.series}] {e.premise}")
        write_jobs(cfg, data)
        return 0
    made = 0
    tries = 0
    while made < a.count and tries < a.count + 2:
        tries += 1
        if not data["queue"]:
            print("writing a new batch of episodes")
            eps = write_batch(cfg, data["done"], cfg.get("episodes_per_batch", 8))
            if not eps:
                print("script batch came back empty; skipping this slot")
                break
            data["queue"] = [e.model_dump() for e in eps]
            save_state(state_path, data)
            for e in eps:
                print(f"  - [{e.series}] {e.premise}")
        ep_no = len(data["posted"]) + 1 + (made if a.dry_run else 0)
        work = tempfile.mkdtemp(prefix="sonia-")
        out = os.path.join(ROOT, "out", f"sonia-{ep_no}.mp4")
        if cfg.get("mode") == "say":
            info = None
            for idx in range(min(len(data["queue"]), cfg.get("clips_ahead", 4))):
                e = data["queue"][idx]
                if e.get("stuck"):
                    continue
                ep = Episode(**{k: v for k, v in e.items() if k in Episode.model_fields})
                try:
                    info = make_say(cfg, e, ep, ep_no, work, out, use_check=not a.no_check)
                except NotReady as nr:
                    print(f"not ready: {ep.premise} ({nr})")
                    for k in nr.retake:
                        if e.get("takes", {}).get(k, 0) >= 1:
                            # Mochi, Dec 5: don't waste grok. One retake per line max; after that the line is
                            # rewritten simpler (daily routine) instead of making clip after clip.
                            e["stuck"] = True
                            print(f"  {ep.premise} part {k} failed its retake too; parked until the line is simplified")
                            continue
                        e.setdefault("takes", {})[k] = e.get("takes", {}).get(k, 0) + 1
                    if nr.retake:
                        save_state(state_path, data)
                    continue
                data["queue"].insert(0, data["queue"].pop(idx))
                break
            if info is None:
                print("no episode has all of Sonia's speaking clips yet; skipping this slot")
                break
        else:
            ep = Episode(**data["queue"][0])
            info = make(cfg, ep, ep_no, work, out, use_check=not a.no_check)
        print(f"made {out} ({info['duration']}s): {ep.premise}")

        aerrs = audio_check(out, info.get("said") or [info.get("spoken", "")])
        if aerrs:
            # A sound problem is the pipeline's fault, not the episode's: hold it (no upload) and keep the episode.
            print("::warning::AUDIO CHECK FAILED, not uploading: " + "; ".join(aerrs))
            os.replace(out, out.replace(".mp4", "-badaudio.mp4"))
            break
        if not a.no_check:
            rv = None
            for _ in range(2):
                try:
                    rv = review_video(cfg, out, ep, work)
                except Exception as e:  # noqa: BLE001
                    print(f"review failed to run ({type(e).__name__}: {str(e)[:200]})")
                    rv = None
                if rv and not (not rv.ok and rv.problems == ["no answer from reviewer"]):
                    break
            if rv is None or rv.problems == ["no answer from reviewer"]:
                # Mochi 2026-12-03: nothing posts without a passing review (fail closed).
                print("::warning::reviewer gave no answer twice; holding this Short (not uploading)")
                os.replace(out, out.replace(".mp4", "-noreview.mp4"))
                break
            print(f"review: {'OK' if rv.ok else 'NOT OK'} {rv.problems}")
            if not rv.ok and not upload:
                print("preview rejected; queue left as is")
                data["queue"].append(data["queue"].pop(0))
                os.replace(out, out.replace(".mp4", "-rejected.mp4"))
                continue
            if not rv.ok:
                data["queue"].pop(0)
                data.setdefault("skipped", []).append({"premise": ep.premise, "problems": rv.problems,
                                                       "at": dt.datetime.now(dt.timezone.utc).isoformat()})
                data["done"].append(ep.premise)
                save_state(state_path, data)
                os.replace(out, out.replace(".mp4", "-rejected.mp4"))
                continue

        if not upload:
            data["queue"].append(data["queue"].pop(0))   # previews don't use up episodes
            made += 1
            continue

        from autoclip import youtube
        title = ep.title if len(ep.title) <= 70 else ep.title[:70]
        tags = cfg["youtube"]["base_tags"] + ep.tags
        try:
            vid = youtube.upload(out, title, describe(ep, ep_no, info['credits']), tags, cfg["youtube"],
                                 synthetic_label=cfg.get("synthetic_label", False))
        except youtube.UploadLimitReached:
            print("YouTube daily upload limit reached; this episode goes in a later slot")
            break
        print(f"uploaded https://youtube.com/shorts/{vid}")
        data["queue"].pop(0)
        data["done"].append(ep.premise)
        data["posted"].append({"video_id": vid, "episode": ep_no, "title": title, "premise": ep.premise,
                               "series": ep.series, "hook_style": ep.hook_style, "ending_style": ep.ending_style,
                               "outfit": info.get("outfit", "rosa"), "layout": info.get("layout", "full"),
                               "duration": info["duration"], "moods": info["moods"], "format": "sonia-say" if cfg.get("mode") == "say" else "sonia-ysi",
                               "photos": [c["id"] for c in info["credits"]],
                               "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        save_state(state_path, data)
        made += 1
    save_state(state_path, data)
    if cfg.get("mode") == "say":
        write_jobs(cfg, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())


