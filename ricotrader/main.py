"""Post the next Rico trading Short.

Episodes (JSON, see render.py) are written into ricotrader/queue/ from Mochi's real Desk Trader data.
This picks the oldest queued episode, renders it, uploads it to the Rico trading channel and moves
the JSON to ricotrader/posted/ with the video id.

  python -m ricotrader.main             # render + upload next episode
  python -m ricotrader.main --dry-run   # render only (out/rico-*.mp4)
  python -m ricotrader.main --episode ricotrader/episodes/sample-win-rate.json --dry-run
"""
import argparse
import glob
import json
import os
import shutil

from ricotrader.render import render
from ricotrader.stream import render_stream

DISCLAIMER = ("These are my real trades, shown for education and entertainment only. "
              "Not financial advice. Trading options and shares can lose money. Do your own research.")

YT = {"category_id": "27", "privacy_status": "public", "made_for_kids": False}  # 27 = Education


def describe(ep):
    lines = [ep.get("description", ep["title"]), "", DISCLAIMER, "",
             "Rica is an AI host. The trades and numbers are real results from my own trading account.",
             "", "#trading #daytrading #options #stockmarket #shorts"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--episode")
    a = ap.parse_args()
    path = a.episode or (sorted(glob.glob("ricotrader/queue/*.json")) or [None])[0]
    if not path:
        print("Queue is empty, nothing to post.")
        return
    ep = json.load(open(path))
    os.makedirs("out", exist_ok=True)
    mp4 = os.path.join("out", "rico-" + os.path.basename(path).replace(".json", ".mp4"))
    # Mochi 2026-12-03: a rejected Short must be re-made until the reviewer passes it (9/10), not skipped.
    # Each retry renders a cleaner variant: chart-only screen strip (no cut-off app text), cards under the
    # screen, then no pop-up toasts / reaction punch-ins.
    import copy as _copy
    variants = [{}, {"scr_h": 520, "cards_below": True}, {"scr_h": 520, "cards_below": True, "_calm": True}]
    if (ep.get("screen") or {}).get("scr_h"):     # episode already sets a chart-only strip: a shorter one shows app text
        variants = [{}, {"_calm": True}, {"_calm": True}]
    errs = []
    for vi, var in enumerate(variants if ep.get("layout") == "stream" else [{}]):
        e2 = _copy.deepcopy(ep)
        for sc in e2.get("scenes", []):    # phone clips are banned (Grok draws the screen backwards): use an idle one
            c = sc.get("clip", "")
            if "phone" in os.path.basename(c).lower():
                alt = next((x for x in ("idle-listen.mp4", "idle-coffee.mp4", "idle-smirk.mp4")
                            if os.path.exists(os.path.join(os.path.dirname(c), x))), None)
                if alt:
                    sc["clip"] = os.path.join(os.path.dirname(c), alt)
        if var and e2.get("screen"):
            e2["screen"].update({k: v for k, v in var.items() if not k.startswith("_")})
        if var.get("_calm"):
            e2["toasts"], e2["reactions"] = False, False
        (render_stream if e2.get("layout") == "stream" else render)(e2, mp4)
        print("rendered", mp4, f"(version {vi + 1})")
        if e2.get("layout") != "stream":
            break
        from ricotrader.qa import check
        errs, notes = check(e2, mp4)
        print("\n".join(notes))
        if not errs:
            ep = e2
            break
        print(f"version {vi + 1} rejected: " + "; ".join(errs)[:400])
    if ep.get("layout") == "stream":
        if errs:                                  # never post a video that could look glitched or wrong
            # A QA hold is the safety check doing its job, not a broken run: report it and end green, so
            # GitHub doesn't email Mochi "All jobs have failed" (Mochi 2026-12-02 hates those emails).
            print("QA FAILED, not uploading:\n- " + "\n- ".join(errs))
            print("::warning title=Rico QA hold::Short held back by the quality check; see the log for why")
            return
    if a.dry_run:
        return
    from autoclip.youtube import upload
    tags = ep.get("tags", []) + ["trading", "day trading", "options trading", "trading lessons", "stock market"]
    vid = upload(mp4, ep["title"], describe(ep), tags, YT, synthetic_label=False)
    print(f"uploaded https://youtube.com/shorts/{vid}")
    ep["video_id"] = vid
    for old in ep.get("replaces", []):             # a fixed re-make: hide the old glitchy upload only now that the new one is up
        try:
            from autoclip.youtube import _client
            _client().videos().update(part="status", body={"id": old, "status": {
                "privacyStatus": "private", "selfDeclaredMadeForKids": False}}).execute()
            print("set private:", old)
        except Exception as e:
            print("could not set private", old, e)
    dest = os.path.join("ricotrader/posted", os.path.basename(path))
    json.dump(ep, open(dest, "w"), indent=2)
    if path.startswith("ricotrader/queue/"):
        os.remove(path)


if __name__ == "__main__":
    main()
