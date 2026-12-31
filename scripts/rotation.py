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
import subprocess
import sys
from zoneinfo import ZoneInfo

ORDER = ["story", "clip", "skit"]
GAP = 2.5            # hours between any two Shorts (about 5-6 a day)
STORY_GAP = 4.0      # hours between two Barry stories of any style (2026-12-29: two posted a minute apart, one got 2 views)
SKIP_AFTER = 5.0     # hours after which a stuck format's turn passes to the next one
DAY = (7, 22)        # local posting hours
STORY_DAY = (11, 17) # Barry stories: public stories and skits since Nov, median views: 11-17 h 930 (16 videos, none
                     # under 60), 17-23 h 225 (15), 6-11 h 136 (10, four under 60). Checked 2026-12-31.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(path, key=None):
    try:
        d = json.load(open(os.path.join(ROOT, path)))
    except FileNotFoundError:
        return []
    return d.get(key, []) if key else d


def _latest(path, key=None):
    """This run's record plus what other runs put on main since this one started."""
    mine = _load(path, key)
    try:
        d = json.loads(subprocess.run(["git", "show", "FETCH_HEAD:" + path], cwd=ROOT, capture_output=True, check=True).stdout)
    except (subprocess.CalledProcessError, OSError, ValueError):
        return mine
    return mine + [p for p in (d.get(key, []) if key else d) if p not in mine]


def posts():
    try:
        subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "main"], cwd=ROOT, capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        pass
    out = []
    for p in _latest("state/posted-roblox.json"):
        if p.get("posted_at") and not p.get("dry_run"):
            out.append(("clip", p["posted_at"]))
    for p in _latest("state/roblox-skits.json", "posted"):
        if p.get("posted_at"):
            out.append(("skit", p["posted_at"]))
    for p in _latest("state/roblox-stories.json", "posted"):
        if p.get("posted_at"):
            out.append(("story", p["posted_at"]))
    for p in _latest("state/grok-stories.json", "posted"):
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
    if fmt == "story" and not STORY_DAY[0] <= local.hour < STORY_DAY[1]:
        return False, f"stories go out {STORY_DAY[0]}:00-{STORY_DAY[1]}:00 PT, when they do best ({local:%H:%M} PT)"
    ps = posts()
    if not ps:
        return True, "no Shorts yet"
    last_fmt, last_t = ps[-1]
    gap = (now - last_t).total_seconds() / 3600
    due = ORDER[(ORDER.index(last_fmt) + 1) % len(ORDER)]
    after = ORDER[(ORDER.index(due) + 1) % len(ORDER)]
    if gap < GAP:
        return False, f"last Short ({last_fmt}) {gap:.1f} h ago; next one due at {GAP} h ({due})"
    stories = [t for f, t in ps if f == "story"]
    if fmt == "story" and stories and (now - stories[-1]).total_seconds() / 3600 < STORY_GAP:
        return False, f"last Barry story {(now - stories[-1]).total_seconds() / 3600:.1f} h ago; stories stay {STORY_GAP} h apart"
    if fmt == due:
        return True, f"{fmt}'s turn (last Short was a {last_fmt}, {gap:.1f} h ago)"
    if fmt == after and gap >= SKIP_AFTER:
        return True, f"{due} hasn't posted in {gap:.1f} h; {fmt} goes instead"
    if gap >= SKIP_AFTER + GAP:
        return True, f"rotation stalled {gap:.1f} h; any format may post"
    return False, f"it's {due}'s turn (last Short was a {last_fmt}, {gap:.1f} h ago)"


def wait_for_gap(fmt, max_wait_h=4.5, poll_s=600):
    """Called right before an upload, because a render can take an hour after its turn was granted and another
    format may have posted meanwhile. Waits (re-reading main) until the Short and story gaps are clear.
    Returns False if they aren't clear within max_wait_h: the caller keeps the episode for a later slot."""
    import time
    fmt = "story" if fmt == "grok" else fmt
    deadline = time.time() + max_wait_h * 3600
    while True:
        now = dt.datetime.now(dt.timezone.utc)
        ps = posts()
        last = (now - ps[-1][1]).total_seconds() / 3600 if ps else 99
        st = [t for f, t in ps if f == "story"]
        last_story = (now - st[-1]).total_seconds() / 3600 if st else 99
        need = max(GAP - last, (STORY_GAP - last_story) if fmt == "story" else 0)
        if need <= 0:
            return True
        if time.time() + need * 3600 > deadline:
            print(f"rotation: another Short posted {last:.1f} h ago; not posting within {max_wait_h} h, keeping it")
            return False
        print(f"rotation: another Short posted {last:.1f} h ago; waiting {need * 60:.0f} min before uploading")
        time.sleep(min(poll_s, need * 3600 + 5))


if __name__ == "__main__":
    ok, why = decide(sys.argv[1])
    print(f"rotation: {why}")
    sys.exit(0 if ok else 1)
