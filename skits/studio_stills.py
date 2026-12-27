"""Quick framing check for the Studio look: turn a Studio job into a short "stills" job (each beat held ~1.5 s, no
talking) so VM 141 records every shot in a couple of minutes. record.py uploads <id>-stills.mp4 and starts no finish run.

    python -m skits.studio_stills <job.json> <out-stills.json>
"""
import json
import sys

HOLD = 1.5


def stills(j):
    beats, t = [], 0.0
    for b in j["beats"]:
        nb = dict(b, t0=round(t, 3), t1=round(t + HOLD, 3))
        nb["chars"] = [dict(c, words=[], action=c.get("action", "") if c.get("action") not in ("walk_in", "walk_out") else "")
                       for c in b["chars"]]
        beats.append(nb)
        t += HOLD
    return dict(j, beats=beats, total=round(t, 3), dry_run=True)


if __name__ == "__main__":
    out = stills(json.load(open(sys.argv[1])))
    json.dump(out, open(sys.argv[2], "w"))
    print(f"stills job: {len(out['beats'])} shots, {out['total']:.0f} s")
