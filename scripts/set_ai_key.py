"""Replace the video checker's Anthropic key with no pasting.

Run on the VM (or any computer where GitHub is signed in):
  pip install requests pynacl
  python scripts/set_ai_key.py

What it does:
  1. Opens the Anthropic Console's API keys page in the browser.
  2. Waits for a new key on the clipboard: click "Create Key", name it (e.g. leonida-clips-github),
     then click "Copy". That's the only part a person has to do.
  3. Tests the key against Anthropic's free models list (no prompt, no cost).
  4. Saves it straight into the GitHub secret ANTHROPIC_API_KEY, using the GitHub CLI (gh) if it
     is signed in, otherwise the GitHub login Git already saved.
  5. Clears the clipboard.
The key is never printed, logged or written to disk.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_ai_key import check  # noqa: E402
from connect_channel import git_saved_token, set_secret_api, set_secret_gh  # noqa: E402

CONSOLE = "https://console.anthropic.com/settings/keys"
SECRET = "ANTHROPIC_API_KEY"
WAIT_S = 600


def read_clipboard() -> str:
    if sys.platform == "win32":
        r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
                           capture_output=True, text=True)
        return (r.stdout or "").strip()
    try:
        import tkinter
        root = tkinter.Tk()
        root.withdraw()
        try:
            return root.clipboard_get().strip()
        finally:
            root.destroy()
    except Exception:  # noqa: BLE001
        return ""


def clear_clipboard() -> None:
    if sys.platform == "win32":
        subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ' '"], capture_output=True)


def main() -> int:
    before = read_clipboard()
    print("Opening the Anthropic Console. Click 'Create Key', give it a name, then click 'Copy'.")
    webbrowser.open(CONSOLE)
    print(f"Waiting up to {WAIT_S // 60} minutes for the new key on the clipboard...")
    key = ""
    end = time.time() + WAIT_S
    while time.time() < end:
        clip = read_clipboard()
        if clip.startswith("sk-ant-") and clip != before and " " not in clip:
            key = clip
            break
        time.sleep(1.5)
    if not key:
        print("No new key showed up on the clipboard. Run this again when ready.")
        return 1

    status, detail = check(key)
    if status != "ok":
        clear_clipboard()
        print(f"That key didn't work ({detail}). Nothing was saved.")
        return 1

    ok = set_secret_gh(SECRET, key)
    if not ok:
        token = git_saved_token()
        ok = bool(token) and set_secret_api(SECRET, key, token)
    clear_clipboard()
    if not ok:
        print("The key works, but saving it to GitHub failed. Sign in with 'gh auth login' and run again.")
        return 1
    print(f"Saved. {SECRET} is updated and tested; held Shorts go out on their next scheduled run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
