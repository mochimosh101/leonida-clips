"""Upload a finished Short with the YouTube Data API (OAuth refresh token stored as a secret)."""
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _client():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(path: str, title: str, description: str, tags: list[str], yt: dict,
           age_restricted: bool = False, synthetic_label: bool = False) -> str:
    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:4900],
            "tags": tags[:30],
            "categoryId": yt["category_id"],
        },
        "status": {
            "privacyStatus": yt["privacy_status"],
            "selfDeclaredMadeForKids": yt["made_for_kids"],
            "containsSyntheticMedia": synthetic_label,  # from config synthetic_label
        },
    }
    if age_restricted:
        # Ask YouTube to mark it 18+. If the API refuses this field, upload without it.
        try:
            resp = _send(path, "snippet,status,contentDetails",
                         {**body, "contentDetails": {"contentRating": {"ytRating": "ytAgeRestricted"}}})
            rating = resp.get("contentDetails", {}).get("contentRating", {}).get("ytRating")
            print(f"18+ requested for {resp['id']}: YouTube reports ytRating={rating}")
            _instagram(path, title, tags)
            return resp["id"]
        except HttpError as e:
            print(f"18+ field refused ({e.status_code}); uploading without it")
    vid = _send(path, "snippet,status", body)["id"]
    _instagram(path, title, tags)
    return vid


def _instagram(path: str, title: str, tags: list[str]) -> None:
    """Also post it as an Instagram Reel when the workflow passes IG_TOKEN and IG_USER_ID (never fails the run)."""
    try:
        from . import instagram
        instagram.crosspost(path, title, tags)
    except Exception as e:  # noqa: BLE001
        print(f"::warning::Instagram cross-post skipped: {type(e).__name__}")


class UploadLimitReached(Exception):
    """YouTube's per-channel daily upload cap (not the API quota). Resets on a rolling ~24h window."""


def _send(path: str, part: str, body: dict) -> dict:
    req = _client().videos().insert(
        part=part, body=body,
        media_body=MediaFileUpload(path, mimetype="video/mp4", resumable=True),
    )
    resp = None
    try:
        while resp is None:
            _, resp = req.next_chunk()
    except HttpError as e:
        if "uploadLimitExceeded" in str(e):
            raise UploadLimitReached(str(e)) from None
        raise
    return resp
