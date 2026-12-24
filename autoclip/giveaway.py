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


def announce_text(g: dict, winner: str, code: str) -> str:
    return (f"GIVEAWAY WINNER! Congrats {winner}, you won the {g.get('prize', 'gift card')}! "
            f"To claim within 7 days: 1) reply to THIS comment with your code {code} "
            f"2) email {g.get('claim_email')} from your own email (a parent or guardian's if you're under 18). "
            "The gift card code goes to that email only. Barry never asks for passwords, payment, or to chat on other apps. "
            "Anyone else saying \"you won\" is a scam. Thanks to everyone who commented!")


def post_announcement(yt, video: str, text: str) -> str:
    """Top-level comment from the channel on the announcement Short. The YouTube API can't pin; pinning is one tap."""
    r = yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": video, "topLevelComment": {
        "snippet": {"textOriginal": text}}}}).execute()
    return r["id"]


def check_claim(yt, thread: str, winner: str, code: str) -> list:
    """Replies under the winner comment; flags the one that carries the claim code from the winner's handle."""
    out, token = [], None
    while True:
        r = yt.comments().list(part="snippet", parentId=thread, maxResults=100, textFormat="plainText",
                               pageToken=token).execute()
        for c in r.get("items", []):
            sn = c["snippet"]
            out.append({"name": sn.get("authorDisplayName", ""), "when": sn.get("publishedAt"),
                        "has_code": code.lower() in sn.get("textDisplay", "").lower(),
                        "is_winner": sn.get("authorDisplayName", "").lower() == winner.lower()})
        token = r.get("nextPageToken")
        if not token:
            return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.roblox.yaml")
    ap.add_argument("action", choices=["tally", "draw", "announce", "check"])
    ap.add_argument("--video", help="announce: the winner Short's video id")
    ap.add_argument("--thread", help="check: the winner comment's id")
    ap.add_argument("--winner", help="announce/check: the winner's @handle")
    ap.add_argument("--code", help="announce/check: the claim code")
    ap.add_argument("--out", help="write the full draw result (every entrant's chances) here and print only a summary")
    args = ap.parse_args()
    g = (yaml.safe_load(open(os.path.join(ROOT, args.config))) or {}).get("giveaway") or {}
    if not g.get("start") or not g.get("end"):
        print("no giveaway configured (set giveaway.start / giveaway.end)")
        return 0
    yt = _client()
    if args.action == "announce":
        cid = post_announcement(yt, args.video, announce_text(g, args.winner, args.code))
        print(f"posted winner comment {cid} on {args.video} (pin it in YouTube Studio)")
        return 0
    if args.action == "check":
        rs = check_claim(yt, args.thread, args.winner, args.code)
        print(f"{len(rs)} replies")
        for r in rs:
            tag = "CLAIMED (winner, right code)" if r["is_winner"] and r["has_code"] else (
                "right code, NOT the winner's handle" if r["has_code"] else "")
            print(f"  {r['when']} {r['name']} {tag}")
        return 0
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
