"""Collect YouTube stats for every channel and write social.json for the homelab dashboard's Social card.

Runs in .github/workflows/social-stats.yml every 2 hours. Each channel signs in with its own refresh token
(env YT_<KEY>_REFRESH, plus client id/secret). Daily totals are kept in history.json so 7-day and
28-day numbers can be worked out (the tokens have no Analytics scope). Upload health comes from the
latest run of each channel's workflow (env RUNS_JSON, from the GitHub API)."""
import datetime as dt
import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

CHANNELS = [  # key, secret suffix, workflow name
    ("en", "", "Auto-clip GTA 6 Shorts"),
    ("es", "_ES", "Auto-clip GTA 6 Shorts (Spanish)"),
    ("facts", "_FACTS", "Split-screen facts Shorts"),
    ("sonia", "_SONIA", "Sonia ¿Y si...? Shorts"),
    ("trade", "_TRADE", "Rico trading Shorts"),
    ("roblox", "_ROBLOX", "Auto-clip Roblox Shorts (Spawn Point)"),
]
OUT, HIST = sys.argv[1], sys.argv[2]
now = dt.datetime.now(dt.timezone.utc)
today = now.date().isoformat()


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def client(sfx):
    tok = os.environ.get(f"YOUTUBE_REFRESH_TOKEN{sfx}")
    if not tok:
        return None
    creds = Credentials(None, refresh_token=tok, token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ.get(f"YOUTUBE_CLIENT_ID{sfx}") or os.environ["YOUTUBE_CLIENT_ID"],
                        client_secret=os.environ.get(f"YOUTUBE_CLIENT_SECRET{sfx}") or os.environ["YOUTUBE_CLIENT_SECRET"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def run_status(runs, name):
    r = next((x for x in runs if x.get("name") == name and x.get("status") == "completed"), None)
    if not r:
        return None, "no runs yet"
    ok = r.get("conclusion") in ("success", "skipped")
    return ok, f"last run {r.get('conclusion')} {r.get('updated_at', '')[:16].replace('T', ' ')} UTC"


def main():
    hist = json.load(open(HIST)) if os.path.exists(HIST) else {}
    runs = json.loads(os.environ.get("RUNS_JSON") or "[]")
    accounts = []
    for key, sfx, wf in CHANNELS:
        ok, note = run_status(runs, wf)
        acc = {"platform": "youtube", "key": key, "name": None, "handle": None, "url": None, "followers": None,
               "followers_7d": None, "views_total": None, "views_7d": None, "views_28d_series": None,
               "posts_7d": None, "last_post": None, "top_post_7d": None, "upload_ok": ok, "upload_note": note,
               "status": "pending_setup"}
        try:
            yt = client(sfx)
            if yt is None:
                acc["upload_note"] = "channel not connected"
                accounts.append(acc)
                continue
            ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
            st, sn = ch["statistics"], ch["snippet"]
            handle = sn.get("customUrl")
            acc.update(name=sn["title"], handle=handle, status="live",
                       url=f"https://youtube.com/{handle}" if handle else f"https://youtube.com/channel/{ch['id']}",
                       followers=int(st.get("subscriberCount", 0)), views_total=int(st.get("viewCount", 0)))
            upl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
            items = yt.playlistItems().list(part="contentDetails", playlistId=upl, maxResults=50).execute().get("items", [])
            ids = [i["contentDetails"]["videoId"] for i in items]
            vids = yt.videos().list(part="snippet,statistics,status", id=",".join(ids)).execute().get("items", []) if ids else []
            rows = [{"title": v["snippet"]["title"], "url": f"https://youtube.com/shorts/{v['id']}",
                     "at": v["snippet"]["publishedAt"], "views": int(v["statistics"].get("viewCount", 0)),
                     "public": v["status"].get("privacyStatus") == "public"} for v in vids]
            rows.sort(key=lambda r: r["at"], reverse=True)
            week = [r for r in rows if now - ts(r["at"]) <= dt.timedelta(days=7)]
            acc["posts_7d"] = len(week)
            if rows:
                acc["last_post"] = {k: rows[0][k] for k in ("title", "url", "at", "views")}
            if week:
                top = max(week, key=lambda r: r["views"])
                acc["top_post_7d"] = {k: top[k] for k in ("title", "url", "views")}
            if rows and not any(r["public"] for r in rows[:10]):
                acc["status"] = "private_until_audit"
            h = hist.setdefault(key, {})
            h[today] = [acc["views_total"], acc["followers"]]
            for d in sorted(h)[:-60]:
                del h[d]
            days = [(now.date() - dt.timedelta(days=i)).isoformat() for i in range(28, -1, -1)]
            vals = [h.get(d, [None, None]) for d in days]
            series = [None if a[0] is None or b[0] is None else max(0, b[0] - a[0]) for a, b in zip(vals, vals[1:])]
            acc["views_28d_series"] = series if any(x is not None for x in series) else None
            wk = (now.date() - dt.timedelta(days=7)).isoformat()
            past = h.get(wk) or h.get(min(h))
            if past and min(h) < today:
                acc["views_7d"] = acc["views_total"] - past[0]
                acc["followers_7d"] = acc["followers"] - past[1]
        except Exception as e:  # never fail the whole card for one channel
            acc["upload_note"] = f"stats error: {str(e)[:120]}"
        accounts.append(acc)
    json.dump(hist, open(HIST, "w"), indent=1)
    json.dump({"checked": now.isoformat(timespec="seconds"), "accounts": accounts}, open(OUT, "w"), indent=1)
    print(json.dumps([(a["key"], a["status"], a["followers"], a["views_total"]) for a in accounts]))


if __name__ == "__main__":
    main()
