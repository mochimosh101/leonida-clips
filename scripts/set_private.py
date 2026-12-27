"""Set YouTube videos to private (reversible). usage: python scripts/set_private.py ID [ID ...]
Uses the channel's YOUTUBE_* env. Reports per video; exits 0 even on failure (Mochi dislikes failure emails)."""
import sys

from autoclip.youtube import _client

yt = _client()
for vid in sys.argv[1:]:
    try:
        yt.videos().update(part="status", body={"id": vid, "status": {
            "privacyStatus": "private", "selfDeclaredMadeForKids": False}}).execute()
        print(f"set private: {vid}")
    except Exception as e:  # noqa: BLE001
        print(f"::warning::could not set {vid} private: {str(e)[:200]}")
