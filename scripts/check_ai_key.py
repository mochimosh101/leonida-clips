"""Check that the video checker's Anthropic key (ANTHROPIC_API_KEY) still works.

Runs at the start of every workflow that uses the key, and every few hours from
.github/workflows/ai-key-health.yml, so a dead key shows up right away instead of
Shorts quietly piling up behind a checker that can't run.

It asks the free models list endpoint (GET /v1/models), so it costs nothing and
never sends a prompt. It never prints the key.

  python scripts/check_ai_key.py            # warn only, always exits 0
  python scripts/check_ai_key.py --require  # exit 1 when the key is missing or rejected

Result codes, also written to $GITHUB_OUTPUT as key_status=...:
  ok       the key works
  dead     Anthropic rejected it (401/403): it was deleted, disabled or revoked
  missing  the secret is empty
  unknown  network trouble or an Anthropic outage; the key is probably fine
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

URL = "https://api.anthropic.com/v1/models?limit=1"

FIX = (
    "The AI video checker can't run, so Leonida Facts, Rica and Sonia Shorts are held (nothing bad gets posted).\n"
    "Fix (Mochi, about 2 minutes, once): on the VM run `python scripts/set_ai_key.py`. It opens the Anthropic Console; "
    "click Create Key, then Copy. The script tests the new key and saves it straight into the GitHub secret "
    "ANTHROPIC_API_KEY, so nothing has to be pasted anywhere.\n"
    "Anthropic keys don't expire on their own: a key stops working only when it is deleted or disabled in the "
    "Console, or when Anthropic revokes it after finding it somewhere public. Check your email for a message "
    "from Anthropic about the old key."
)


def check(key: str, timeout: float = 20.0) -> tuple[str, str]:
    if not key.strip():
        return "missing", "the ANTHROPIC_API_KEY secret is empty or not passed to this step"
    req = urllib.request.Request(URL, headers={"x-api-key": key.strip(), "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return ("ok", "key accepted") if r.status == 200 else ("unknown", f"HTTP {r.status}")
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode() or "{}").get("error", {}).get("message", "")
        except Exception:  # noqa: BLE001
            msg = ""
        if e.code in (401, 403):
            return "dead", f"Anthropic rejected the key (HTTP {e.code}{': ' + msg if msg else ''})"
        return "unknown", f"HTTP {e.code} {msg}".strip()
    except Exception as e:  # noqa: BLE001  (DNS, timeout, outage)
        return "unknown", f"could not reach Anthropic: {type(e).__name__}"


def _write(var: str, text: str) -> None:
    path = os.environ.get(var)
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--require", action="store_true", help="exit 1 when the key is missing or rejected")
    args = ap.parse_args()

    status, detail = check(os.environ.get("ANTHROPIC_API_KEY", ""))
    _write("GITHUB_OUTPUT", f"key_status={status}\n")
    if status == "ok":
        print("Video checker key: OK")
        return 0
    if status == "unknown":
        print(f"::warning title=Video checker key not verified::{detail}. Carrying on.")
        return 0

    title = "Video checker key is missing" if status == "missing" else "Video checker key stopped working"
    print(f"::error title={title}::{detail}. " + FIX.replace("\n", " "))
    _write("GITHUB_STEP_SUMMARY", f"## ⚠️ {title}\n\n{detail}.\n\n" + FIX.replace("\n", "\n\n") + "\n")
    return 1 if args.require else 0


if __name__ == "__main__":
    sys.exit(main())
