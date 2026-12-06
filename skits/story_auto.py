"""Daily "In THIS town..." story series for Spawn Point (Mochi 2026-12-06: "start making stories").

Claude writes original 2-part town-rule stories with Barry and the cast; each beat picks one of a few camera setups
that are already known to frame well. Every episode is rendered by skits.story, reviewed (median of 3 >= 8, the skit
bar Mochi chose) and posted. A rejected episode is set aside and the next one is made, until one passes.

    python -m skits.story_auto [--dry-run]
"""
import argparse
import datetime as dt
import json
import os
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from skits import story

ROOT = story.ROOT
STATE = os.path.join(ROOT, "state", "roblox-stories.json")

# Camera setups: scene, camera (frame_w, floor_frac, cam_x), optional alternate camera for a cut, and slots
# (x, z, turn) filled in order by the beat's characters. Positions come from reviewed Part 1 / Part 2 shots.
SETUPS = {
    "shop_counter": dict(scene="shop", cam=(9.4, 0.80, 0.6), alt=(5.2, 1.0, 3.0),
                         slots=[(-1.6, -5.0, 16), (2.5, -0.9, -22)], barry_first=True),
    "shop_barry_closeup": dict(scene="shop", cam=(5.6, 1.10, -1.0), push=0.6, slots=[(-1.0, -5.0, 10)], barry_first=True),
    "shop_customer_closeup": dict(scene="shop", cam=(5.4, 1.02, 2.4), push=0.5, slots=[(2.4, -0.9, -24)]),
    "street_solo": dict(scene="spawn", cam=(8.2, 0.90, -8.3), push=0.6, slots=[(-8.3, 0.0, 0)]),
    "street_two": dict(scene="spawn", cam=(9.4, 0.86, -8.3), push=0.5, slots=[(-7.1, 0.0, -12), (-10.0, -1.6, 20)]),
    "street_crowd": dict(scene="spawn", cam=(10.0, 0.86, -8.3), push=0.6,
                         slots=[(-8.3, 0.2, 0), (-10.7, -2.2, 26), (-6.0, -2.2, -26)]),
    "obby_two": dict(scene="obby", cam=(9.6, 0.86, 0.0), alt=(7.0, 0.92, -1.6), slots=[(1.8, 0.0, -14), (-1.8, 0.0, 18)]),
    "market_two": dict(scene="trade", cam=(9.4, 0.86, 0.0), slots=[(1.9, 0.0, -18), (-1.9, 0.0, 18)]),
}
CAST = ["barry", "kevin", "mia", "slayer"]
EXPR = ["neutral", "happy", "sad", "shocked", "angry", "smug"]
ACTIONS = ["", "shake", "walk_in", "nod"]

SYSTEM = """You write "In THIS town...", a narrated Roblox-style story series for YouTube Shorts on the channel
Spawn Point. Format (the most-viewed narrated Roblox format in late 2026): a calm narrator states one strange town
rule in the very first line, the story escalates, twists, and ends on a question for the comments.

Recurring cast (keep them consistent; this is a series, not a template):
- barry: Barry the NPC, the town's blocky shopkeeper since 2006. British, bone-dry, secretly knows every rule's
  real reason. He gets one or two short spoken lines per episode (voice "barry"); everything else is narration.
- kevin: kevin2013, the sweet overconfident noob who always breaks the rule.
- mia: MiaTradez, smooth trader who tries to profit from every situation.
- slayer: xX_SLAYER_Xx, sweaty tryhard who takes every rule as a challenge and fails.
Running gags you may reuse: the one-robux rock, Barry's lava insurance, Barry "going on holiday" and coming back.

Rules:
- Write a 2-part story. Part 1 ends on a cliffhanger; part 2 pays it off and ends on a comment question.
- Each part 10 to 13 beats, 140 to 175 words total (about 60 to 75 seconds). One or two sentences per beat.
- The title of part 1 starts with "In THIS town," and states the rule (under 70 characters, one emoji max at the end).
- The first beat of part 1 says the rule out loud, word for word like the title.
- Original stories only: never copy a real creator's story, never mention real YouTubers, no gore, no real
  violence, no romance, nothing mean about real people. Spooky-funny, safe for teens.
- For each beat choose a setup and fill its characters in order:
  shop_counter [barry, customer], shop_barry_closeup [barry], shop_customer_closeup [one character],
  street_solo [one], street_two [main, other], street_crowd [main, left, right], obby_two [main, other],
  market_two [main, other]. Don't use the same setup three beats in a row. night=true after the story turns dark.
"""


class Beat(BaseModel):
    say: str
    voice: Literal["narrator", "barry"] = "narrator"
    setup: Literal[tuple(SETUPS)]  # type: ignore[valid-type]
    chars: list[Literal[tuple(CAST)]]  # type: ignore[valid-type]
    exprs: list[Literal[tuple(EXPR)]] = Field(default_factory=list)  # type: ignore[valid-type]
    action: Literal[tuple(ACTIONS)] = ""  # type: ignore[valid-type]
    night: bool = False


class Part(BaseModel):
    title: str
    description: str
    beats: list[Beat]


class Story(BaseModel):
    parts: list[Part]
    tags: list[str]


class Batch(BaseModel):
    stories: list[Story]


def write_batch(cfg, state, n=2) -> list[dict]:
    import anthropic
    done = [p["title"] for p in state["posted"][-40:]]
    resp = anthropic.Anthropic().messages.parse(
        model=cfg.get("writer_model", "claude-opus-5-5"), max_tokens=16000, output_config={"effort": "medium"},
        system=SYSTEM, output_format=Batch,
        messages=[{"role": "user", "content": f"Write {n} new 2-part stories. Episodes already posted:\n"
                   + ("\n".join(done) or "(none yet besides the rock story: the one-robux rock made Kevin the new "
                                         "shopkeeper and Barry left on holiday)")}])
    out = []
    for si, st in enumerate(resp.parsed_output.stories if resp.parsed_output else []):
        sid = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M") + f"-{si}"
        parts = st.parts[:2]
        for pi, p in enumerate(parts):
            if 8 <= len(p.beats) <= 14:
                out.append(dict(story=sid, part=pi + 1, parts=len(parts), title=p.title, description=p.description,
                                tags=st.tags, beats=[b.model_dump() for b in p.beats]))
    return out


def to_beats(ep) -> list[dict]:
    """Turn the writer's beats into skits.story beats with tested camera/cast positions."""
    beats, prev = [], None
    for i, b in enumerate(ep["beats"]):
        su = SETUPS[b["setup"]]
        chars = [c for c in dict.fromkeys(b["chars"]) if c in CAST]
        if su.get("barry_first"):
            chars = ["barry"] + [c for c in chars if c != "barry"]
        chars = chars[: len(su["slots"])] or ["kevin"]
        cast = {}
        for k, cid in enumerate(chars):
            x, z, turn = su["slots"][k]
            expr = (b["exprs"][k] if k < len(b["exprs"]) else "neutral")
            c = dict(x=x, z=z, expr=expr, arms=0, turn=turn)
            if k == 0 and b["action"] in ("shake", "walk_in"):
                c.update(action=b["action"], act_at=0.3)
            if k == 0 and b["action"] == "nod":
                c.update(nod=12, nod_at=1.0)
            cast[cid] = c
        beat = dict(say=b["say"].strip(), scene=su["scene"], cam=su["cam"], cast=cast, night=b["night"])
        if b["voice"] == "barry" and "barry" in cast:
            beat["voice"] = "barry"
        if su.get("alt") and b["setup"] != prev:
            beat["alt"] = su["alt"]
        if su.get("push"):
            beat["push"] = su["push"]
        prev = b["setup"]
        beats.append(beat)
    beats[-1]["end"] = True
    beats[-1]["push"] = 1.0
    return beats


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"queue": [], "posted": [], "rejected": []}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(s, open(STATE, "w"), indent=1, ensure_ascii=False)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--config", default="config.roblox.yaml")
    args = ap.parse_args()
    cfg = yaml.safe_load(open(os.path.join(ROOT, args.config)))
    state = load_state()
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    tries = 0
    while tries < int(cfg.get("story_attempts", 3)):
        tries += 1
        if not state["queue"]:
            state["queue"] = write_batch(cfg, state)
            save_state(state)
            if not state["queue"]:
                print("writer returned no usable stories; skipping")
                return 0
        ep = state["queue"][0]
        story.STORY.clear()
        story.STORY.update(title=f"PART {ep['part']}" if ep["parts"] > 1 else "",
                           next=f"PART {ep['part'] + 1}?" if ep["part"] < ep["parts"] else "",
                           beats=to_beats(ep))
        out = os.path.join(ROOT, "out", f"story-{ep['story']}-p{ep['part']}.mp4")
        story.render(out)
        from autoclip.outro import maybe_append, description_block
        out = maybe_append(out, cfg)       # giveaway end card while one is running (reviewed with the story)
        med, report = story.review_median(out)
        ok = med >= float(cfg.get("skit_pass_median", 8))
        print(f"QA reviewer: {'PASS' if ok else 'BLOCK'} - {report[:1500]}")
        if not ok:
            print("::warning title=Story held by QA::" + report[:800])
            if not args.dry_run:
                drop = [e for e in state["queue"] if e["story"] == ep["story"]]  # a broken part 1 sinks its part 2
                state["queue"] = [e for e in state["queue"] if e["story"] != ep["story"]]
                state["rejected"] += [{**e, "qa": report[:1500]} for e in drop]
                save_state(state)
            continue
        if args.dry_run:
            print(f"dry run: would post {ep['title']}")
            return 0
        from autoclip import youtube
        yt = cfg["youtube"]
        desc = (ep["description"].strip() + "\n\nAnimated by Spawn Point. Not affiliated with Roblox Corporation.\n"
                "#Roblox #RobloxStory #Shorts" + description_block(cfg))
        tags = list(dict.fromkeys(ep["tags"] + ["roblox story", "in this town", "roblox animation"] + yt["base_tags"]))
        title = ep["title"] if "#shorts" in ep["title"].lower() else f"{ep['title']} #roblox #shorts"
        vid = youtube.upload(out, title[:100], desc, tags, yt, synthetic_label=False)
        state["queue"].pop(0)
        state["posted"].append({"title": ep["title"], "story": ep["story"], "part": ep["part"], "youtube_id": vid,
                                "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        save_state(state)
        print(f"uploaded https://youtube.com/shorts/{vid}")
        return 0
    print("::warning title=No story passed today::every attempt was held by QA; trying again next slot")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
