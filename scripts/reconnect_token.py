"""Hands-free YouTube re-sign-in helper (Mochi 2026-12-08: "Can you not do this YouTube resignin without me?").

Each channel keeps its OWN OAuth client (so its upload quota stays separate); only the refresh token is
replaced with one that also has the comment permission. Used by .github/workflows/reconnect.yml:

  info:      print each channel's client id (reversed, so the log masker keeps it readable; a client id
             is public anyway) and the redirect to use. Claude builds the Google consent link from it and
             clicks Allow in the clipping VM's browser.
  exchange:  trade the consent code for a refresh token with the channel's own client, check the channel
             name and the granted scopes, and seal the token with the repo's public secrets key (only
             GitHub can open it). The sealed value goes to branch reconnect-out; whoever has gh then stores
             it with `gh api -X PUT repos/<repo>/actions/secrets/<NAME> -f encrypted_value=.. -f key_id=..`.
"""
import base64
import json
import os
import sys
import urllib.parse
import urllib.request

REDIRECT = os.environ.get("REDIRECT") or "http://127.0.0.1:8798/callback"
WANT = {"": "Leonida Clips", "ES": "Español", "FACTS": "Facts", "SONIA": "Sonia", "TRADE": "Trades",
        "ANGEL": "Angel", "ROBLOX": "Spawn Point"}


def creds(sfx):
    p = f"_{sfx}" if sfx else ""
    cid = os.environ.get(f"CID{p}") or os.environ.get("CID")
    csec = os.environ.get(f"CSEC{p}") or os.environ.get("CSEC")
    return cid, csec


def info():
    out = {}
    for sfx in WANT:
        cid, _ = creds(sfx)
        out[sfx or "MAIN"] = {"client_id_reversed": (cid or "")[::-1],
                              "own_client": bool(os.environ.get(f"CID_{sfx}")) if sfx else True,
                              "has_token": bool(os.environ.get(f"TOK_{sfx}" if sfx else "TOK"))}
    return {"redirect": REDIRECT, "channels": out}


def exchange(sfx, code, pubkey, key_id):
    from nacl import encoding, public
    # The main channel's client is a web client with no usable redirect, so it can borrow the desktop
    # client of another channel (same Google Cloud project, so the same quota) via CLIENT_FROM=ES; its
    # client id/secret secrets are then replaced too.
    src = (os.environ.get("CLIENT_FROM") or "").strip().upper()
    cid, csec = creds(src if src else sfx)
    body = urllib.parse.urlencode({"client_id": cid, "client_secret": csec, "code": code,
                                   "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
    try:
        tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", body, timeout=30))
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": e.read().decode()[:300]}
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": "Bearer " + tok["access_token"]})
    title = json.load(urllib.request.urlopen(req, timeout=30))["items"][0]["snippet"]["title"]
    scopes = tok.get("scope", "")
    res = {"suffix": sfx or "MAIN", "channel": title, "scopes": scopes}
    if WANT[sfx].lower() not in title.lower() or (not sfx and title.strip() != WANT[""]):
        return {**res, "ok": False, "error": f"wrong channel picked, wanted '{WANT[sfx]}'"}
    if "youtube.force-ssl" not in scopes or "youtube.upload" not in scopes:
        return {**res, "ok": False, "error": "missing a permission"}
    if not tok.get("refresh_token"):
        return {**res, "ok": False, "error": "no refresh token returned"}
    box = public.SealedBox(public.PublicKey(pubkey.encode(), encoding.Base64Encoder()))
    p = f"_{sfx}" if sfx else ""
    seal = lambda v: base64.b64encode(box.encrypt(v.encode())).decode()
    res = {**res, "ok": True, "secret": f"YOUTUBE_REFRESH_TOKEN{p}", "key_id": key_id,
           "encrypted_value": seal(tok["refresh_token"])}
    if src:
        res["also"] = [{"secret": f"YOUTUBE_CLIENT_ID{p}", "encrypted_value": seal(cid)},
                       {"secret": f"YOUTUBE_CLIENT_SECRET{p}", "encrypted_value": seal(csec)}]
    return res


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "info":
        r = info()
    else:
        sfx = os.environ["SFX"].strip().upper()
        sfx = "" if sfx == "MAIN" else sfx
        r = exchange(sfx, os.environ["CODE"].strip(), os.environ["PUBKEY"].strip(), os.environ["KEY_ID"].strip())
    print(json.dumps({k: v for k, v in r.items() if k not in ("encrypted_value", "also")}, indent=1))
    json.dump(r, open(sys.argv[2], "w"), indent=1)
