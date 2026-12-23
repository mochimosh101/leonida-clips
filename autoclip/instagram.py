"""Cross-post a finished Short to Instagram as a Reel (Instagram Graph API, resumable upload: no public URL needed).

Runs only when IG_TOKEN and IG_USER_ID are set (per-channel secrets, e.g. IG_TOKEN_ROBLOX). It never raises: a failed
cross-post prints a warning and the YouTube post stands.
"""
import os
import re
import time

import requests

API = "https://{host}/v21.0"


def enabled() -> bool:
    return bool(os.environ.get("IG_TOKEN") and os.environ.get("IG_USER_ID"))


def caption_for(title: str, tags: list[str]) -> str:
    title = re.sub(r"\s*#shorts\b", "", title, flags=re.I).strip()
    seen, hashtags = set(), []
    for t in ["reels", *tags]:
        h = re.sub(r"[^0-9A-Za-z_]", "", t)
        if h and h.lower() not in seen and h.lower() != "shorts":
            seen.add(h.lower()); hashtags.append("#" + h)
    return (title + "\n\n" + " ".join(hashtags[:12]))[:2200]


def post_reel(path: str, caption: str, wait_s: int = 600) -> str:
    """Upload and publish; returns the Instagram media id."""
    token, user = os.environ["IG_TOKEN"], os.environ["IG_USER_ID"]
    api = API.format(host=os.environ.get("IG_GRAPH_HOST", "graph.facebook.com"))
    r = requests.post(f"{api}/{user}/media", timeout=60, data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true", "access_token": token})
    r.raise_for_status()
    box = r.json()
    with open(path, "rb") as f:
        data = f.read()
    r = requests.post(box["uri"], data=data, timeout=600, headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data))})
    r.raise_for_status()
    t_end = time.time() + wait_s
    while True:
        s = requests.get(f"{api}/{box['id']}", timeout=60, params={"fields": "status_code,status", "access_token": token}).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED") or time.time() > t_end:
            raise RuntimeError(f"Instagram did not finish processing: {s.get('status_code')} {s.get('status', '')}")
        time.sleep(10)
    r = requests.post(f"{api}/{user}/media_publish", timeout=60, data={"creation_id": box["id"], "access_token": token})
    r.raise_for_status()
    return r.json()["id"]


def crosspost(path: str, title: str, tags: list[str]) -> str | None:
    if not enabled():
        return None
    try:
        mid = post_reel(path, caption_for(title, tags))
        print(f"Instagram Reel posted: {mid}")
        return mid
    except Exception as e:  # noqa: BLE001  (never fail the run over a cross-post)
        msg = re.sub(r"access_token=[^&\s]+", "access_token=***", str(e))
        print(f"::warning::Instagram cross-post failed: {msg[:300]}")
        return None
