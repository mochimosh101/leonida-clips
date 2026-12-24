"""Comment giveaway for a channel (first use: Spawn Point / Barry, Mochi 2026-12-04).

Rewards regular viewers without breaking YouTube's rules: entry is by commenting, never by subscribing or liking
(YouTube treats "sub to enter" as incentivised engagement). Mochi wants loyal viewers, not drive-bys, so by default
an entrant must comment on at least `min_videos` different Shorts during the window, and new or spammy accounts
are skipped. Each different Short commented on is one chance in the draw (up to `max_tickets`); one prize per person.

  python -m autoclip.giveaway --config config.roblox.yaml tally    # who qualifies so far (read-only)
  python -m autoclip.giveaway --config config.roblox.yaml draw     # pick winner + backups (read-only, prints)

Read-only on YouTube: it never posts, replies or messages anyone. Announcing the winner and sending the gift
card stay manual until Mochi approves. The draw is reproducible: the seed is a hash of the sorted entrant list
plus the draw date, printed with the result.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import random
import re

import yaml

from autoclip.comments import _client

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"https?://|www\.|\.com\b|discord\.gg|t\.me/", re.I)


def _ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def tally(yt, g: dict) -> tuple[dict, list]:
    start, end = _ts(g["start"]), _ts(g["end"])
    my_id = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    people, token = {}, None
    while True:
        resp = yt.commentThreads().list(part="snippet", allThreadsRelatedToChannelId=my_id, maxResults=100,
                                        order="time", textFormat="plainText", pageToken=token).execute()
        oldest = None
        for it in resp.get("items", []):
            top = it["snippet"]["topLevelComment"]["snippet"]
            when = _ts(top["publishedAt"])
            oldest = when
            author = (top.get("authorChannelId") or {}).get("value")
            if not author or author == my_id or not (start <= when <= end):
                continue
            if LINK.search(top.get("textDisplay", "")):
                continue
            p = people.setdefault(author, {"name": top.get("authorDisplayName", ""), "videos": set(), "comments": 0})
            p["videos"].add(it["snippet"].get("videoId"))
            p["comments"] += 1
        token = resp.get("nextPageToken")
        if not token or (oldest and oldest < start):
            break
    # account-age check, in batches of 50
    ids = [a for a, p in people.items() if len(p["videos"]) >= g.get("min_videos", 3)]
    min_age = dt.timedelta(days=g.get("min_account_age_days", 30))
    ok, skipped = {}, []
    for i in range(0, len(ids), 50):
        for ch in yt.channels().list(part="snippet", id=",".join(ids[i:i + 50])).execute().get("items", []):
            if start - _ts(ch["snippet"]["publishedAt"]) >= min_age:
                ok[ch["id"]] = people[ch["id"]]
            else:
                skipped.append(people[ch["id"]]["name"] + " (new account)")
    return ok, skipped


def tickets(p: dict, g: dict) -> int:
    """Mochi 2026-12-06: more chances for commenting on more Shorts. One chance per different Short (repeat comments
    on the same Short count once), capped at max_tickets."""
    return min(len(p["videos"]), int(g.get("max_tickets", 10)))


def weighted_picks(ok: dict, g: dict, seed: str) -> list:
    """Winner + backups, weighted by tickets, without replacement (one prize per person)."""
    rng, pool, picks = random.Random(seed), sorted(ok), []
    while pool and len(picks) < 1 + g.get("backups", 2):
        w = [tickets(ok[a], g) for a in pool]
        a = rng.choices(pool, weights=w, k=1)[0]
        picks.append(a)
        pool.remove(a)
    return picks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.roblox.yaml")
    ap.add_argument("action", choices=["tally", "draw"])
    ap.add_argument("--out", help="write the full draw result (every entrant's chances) here and print only a summary")
    args = ap.parse_args()
    g = (yaml.safe_load(open(os.path.join(ROOT, args.config))) or {}).get("giveaway") or {}
    if not g.get("start") or not g.get("end"):
        print("no giveaway configured (set giveaway.start / giveaway.end)")
        return 0
    yt = _client()
    ok, skipped = tally(yt, g)
    print(f"{len(ok)} qualified entrants (>= {g.get('min_videos', 3)} Shorts commented); {len(skipped)} skipped")
    for s in skipped:
        print("  skipped:", s)
    if args.action == "tally":
        for a, p in sorted(ok.items(), key=lambda kv: -len(kv[1]["videos"])):
            print(f"  {p['name']}: {len(p['videos'])} Shorts, {p['comments']} comments, {tickets(p, g)} chances")
        return 0
    if not ok:
        print("nobody qualified")
        return 0
    seed_src = ",".join(sorted(ok)) + "|" + dt.date.today().isoformat()
    seed = hashlib.sha256(seed_src.encode()).hexdigest()
    picks = weighted_picks(ok, g, seed)
    result = {"seed": seed, "entrants": len(ok), "tickets": {ok[a]["name"]: tickets(ok[a], g) for a in sorted(ok)},
              "winner": {"channel": picks[0], "name": ok[picks[0]]["name"]},
              "backups": [{"channel": c, "name": ok[c]["name"]} for c in picks[1:]]}
    result["drawn_on"] = dt.date.today().isoformat()
    result["seed_source"] = "sha256(sorted qualified channel ids joined by ',' + '|' + drawn_on)"
    if args.out:
        with open(args.out, "w") as f:
            json.dump(result, f, indent=2)
        print(f"total chances {sum(result['tickets'].values())}; seed {seed}")
        print(f"winner: {result['winner']['name']} ({result['tickets'][result['winner']['name']]} chances)")
        for i, b in enumerate(result["backups"], 1):
            print(f"backup {i}: {b['name']} ({result['tickets'][b['name']]} chances)")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
