"""Spawn Point posting rotation (Mochi 2026-12-06: alternate skits, story series and clips).

Order: story -> clip -> skit -> story ... One Short at a time, at least GAP hours apart, 7 AM-10 PM Pacific.
A format only posts on its turn; if the due format hasn't managed to post within SKIP_AFTER hours of the last
Short (no clip available, reviewer kept rejecting), the next format may go so the channel never stalls.
Barry's Grok stories ("grok") share the story turn: a finished one posts first and the regular story waits.
usage: python scripts/rotation.py clip|skit|story|grok   -> exit 0 = post now, 1 = not this format's turn yet
"""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

ORDER = ["story", "clip", "skit"]
GAP = 2.5            # hours between any two Shorts (about 5-6 a day)
SKIP_AFTER = 5.0     # hours after which a stuck format's turn passes to the next one
DAY = (7, 22)        # local posting hours
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(path, key=None):
    try:
        d = json.load(open(os.path.join(ROOT, path)))
    except FileNotFoundError:
        return []
    return d.get(key, []) if key else d


def posts():
    out = []
    for p in _load("state/posted-roblox.json"):
        if p.get("posted_at") and not p.get("dry_run"):
            out.append(("clip", p["posted_at"]))
    for p in _load("state/roblox-skits.json", "posted"):
        if p.get("posted_at"):
            out.append(("skit", p["posted_at"]))
    for p in _load("state/roblox-stories.json", "posted"):
        if p.get("posted_at"):
            out.append(("story", p["posted_at"]))
    for p in _load("state/grok-stories.json", "posted"):
        out.append(("story", p["posted_at"]))
    ts = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return sorted(((f, ts(t)) for f, t in out), key=lambda x: x[1])


def grok_ready():
    """A Grok story is cut, reviewed, watched and allowed to post."""
    cur = _load("state/grok-stories.json", "current") or {}
    try:
        on = "grok_story_post: true" in open(os.path.join(ROOT, "config.roblox.yaml")).read()
    except FileNotFoundError:
        on = False
    return on and cur.get("status") == "ready" and bool(cur.get("watched"))


def decide(fmt, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    if fmt == "grok":
        fmt = "story"
    elif fmt == "story" and grok_ready():
        return False, "a finished Grok story takes this story turn"
    local = now.astimezone(ZoneInfo("America/Los_Angeles"))
    if not DAY[0] <= local.hour < DAY[1]:
        return False, f"outside posting hours ({local:%H:%M} PT)"
    ps = posts()
    if not ps:
        return True, "no Shorts yet"
    last_fmt, last_t = ps[-1]
    gap = (now - last_t).total_seconds() / 3600
    due = ORDER[(ORDER.index(last_fmt) + 1) % len(ORDER)]
    after = ORDER[(ORDER.index(due) + 1) % len(ORDER)]
    if gap < GAP:
        return False, f"last Short ({last_fmt}) {gap:.1f} h ago; next one due at {GAP} h ({due})"
    if fmt == due:
        return True, f"{fmt}'s turn (last Short was a {last_fmt}, {gap:.1f} h ago)"
    if fmt == after and gap >= SKIP_AFTER:
        return True, f"{due} hasn't posted in {gap:.1f} h; {fmt} goes instead"
    if gap >= SKIP_AFTER + GAP:
        return True, f"rotation stalled {gap:.1f} h; any format may post"
    return False, f"it's {due}'s turn (last Short was a {last_fmt}, {gap:.1f} h ago)"


if __name__ == "__main__":
    ok, why = decide(sys.argv[1])
    print(f"rotation: {why}")
    sys.exit(0 if ok else 1)
