"""Add the giveaway block to the descriptions of Spawn Point Shorts already posted (Mochi 2026-12-06:
"why isn't our giveaway in the shorts yet?"). Only touches uploads from the last N days whose description
doesn't already mention the giveaway. Reversible: the old description is printed before each change.
usage: PYTHONPATH=. python scripts/giveaway_backfill.py [--days 10] [--dry]
"""
import argparse
import datetime as dt

import yaml

from autoclip.outro import description_block
from autoclip.comments import _client   # requests all granted scopes (incl. force-ssl), not just upload

ap = argparse.ArgumentParser()
ap.add_argument("--days", type=int, default=10)
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
cfg = yaml.safe_load(open("config.roblox.yaml"))
block = description_block(cfg)
if not block:
    raise SystemExit("giveaway not active; nothing to add")
yt = _client()
uploads = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)
ids, tok = [], None
while True:
    r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=tok).execute()
    for it in r["items"]:
        pub = dt.datetime.fromisoformat(it["contentDetails"].get("videoPublishedAt", "1970-01-01T00:00:00Z").replace("Z", "+00:00"))
        if pub >= since:
            ids.append(it["contentDetails"]["videoId"])
    tok = r.get("nextPageToken")
    if not tok or len(ids) >= 200:
        break
done = 0
for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()["items"]:
        sn = v["snippet"]
        if v["status"].get("privacyStatus") != "public" or "GIVEAWAY" in sn.get("description", ""):
            continue
        print(f"--- {v['id']} {sn['title']}\nold description:\n{sn.get('description', '')}\n")
        if a.dry:
            continue
        body = {"id": v["id"], "snippet": {"title": sn["title"], "categoryId": sn["categoryId"],
                "description": (sn.get("description", "").rstrip() + block)[:4900], "tags": sn.get("tags", [])}}
        if sn.get("defaultLanguage"):
            body["snippet"]["defaultLanguage"] = sn["defaultLanguage"]
        try:
            yt.videos().update(part="snippet", body=body).execute()
            done += 1
            print(f"updated {v['id']}")
        except Exception as e:  # noqa: BLE001 - report and continue (no failure emails)
            print(f"::warning::could not update {v['id']}: {str(e)[:200]}")
print(f"giveaway block added to {done} of {len(ids)} recent uploads")
