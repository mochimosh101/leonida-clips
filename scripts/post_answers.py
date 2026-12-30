"""Post comment replies that a scheduled Claude run wrote (the free route, no paid API calls).

Mochi 2026-12-30: "all channels needs to be able to like and heart and reply to the comments". The paid
API writer is off, so the watcher (comments.yml) only lists waiting comments in state/comments-queue-<key>.json.
A scheduled Claude run in the project reads those lists, writes the replies, and dispatches comments-answer.yml
with them as JSON:

  [{"ch": "roblox", "id": "<comment id>", "text": "reply"}, {"ch": "facts", "id": "...", "skip": "spam"}]

Only comments that are in the channel's queue are touched; parent thread and held-for-review come from the queue,
never from the input. Every answer or skip is logged in state/comments-answers.json so nothing gets two replies.
Channel sign-ins: env TOK_<SUFFIX>/CID_<SUFFIX>/CSEC_<SUFFIX>, mapped by KEYS="roblox:ROBLOX en: es:ES ...".
"""
import datetime as dt
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"https?://|www\.|\.com\b|discord\.gg|t\.me/", re.I)
LOG = os.path.join(ROOT, "state", "comments-answers.json")


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def client(sfx):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    tok = os.environ.get(f"TOK_{sfx}")
    if not tok:
        return None
    creds = Credentials(token=None, refresh_token=tok,
                        client_id=os.environ.get(f"CID_{sfx}") or os.environ["CID_"],
                        client_secret=os.environ.get(f"CSEC_{sfx}") or os.environ["CSEC_"],
                        token_uri="https://oauth2.googleapis.com/token")
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def main() -> int:
    from googleapiclient.errors import HttpError
    answers = json.loads(os.environ.get("ANSWERS") or "[]")
    keys = dict(x.split(":", 1) for x in os.environ.get("KEYS", "").split())
    log = load(LOG, {})
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    yts, queues = {}, {}
    posted = skipped = 0
    for a in answers:
        ch, cid = a.get("ch", ""), a.get("id", "")
        if cid in log:
            print(f"{ch} {cid}: already done")
            continue
        if ch not in queues:
            queues[ch] = {c["id"]: c for c in load(os.path.join(ROOT, "state", f"comments-queue-{ch}.json"), [])}
        item = queues[ch].get(cid)
        if not item:
            print(f"{ch} {cid}: not in the waiting list; ignored")
            continue
        if a.get("skip") or not (a.get("text") or "").strip():
            log[cid] = {"ch": ch, "at": today, "skip": (a.get("skip") or "no text")[:80]}
            skipped += 1
            print(f"{ch} skip {cid}: {log[cid]['skip']}")
            continue
        txt = a["text"].strip()
        if LINK.search(txt) or len(txt) > 280:
            print(f"{ch} {cid}: reply has a link or is too long; not posted")
            continue
        if ch not in yts:
            yts[ch] = client(keys.get(ch, "-")) if ch in keys else None
        yt = yts[ch]
        if yt is None:
            print(f"{ch}: channel has no sign-in here; not posted")
            continue
        try:
            if item.get("held"):
                yt.comments().setModerationStatus(id=cid, moderationStatus="published").execute()
            yt.comments().insert(part="snippet", body={"snippet": {"parentId": item["parent"],
                                                                    "textOriginal": txt}}).execute()
        except HttpError as e:
            print(f"{ch} {cid}: YouTube said {e.status_code}; will be retried next run")
            continue
        log[cid] = {"ch": ch, "at": today, "text": txt}
        posted += 1
        print(f"{ch} reply {cid}: {item['text'][:60]!r} -> {txt!r}")
    # keep the log small: 60 days is twice the oldest comment the watcher looks at
    cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=60)).strftime("%Y-%m-%d")
    log = {k: v for k, v in log.items() if v.get("at", today) >= cut}
    json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
    print(f"{posted} replies posted, {skipped} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
