"""Story beats -> a Roblox Studio player job (studio/player_client.lua). Mochi 2026-12-07 picked the Studio look.

    python -m skits.studio_job <workdir>/beats.json out/job.json

The job is in Studio units relative to each scene's stage (see STAGES in player_client.lua). Positions come from the
same tested camera setups the three.js renderer uses, so a story can render either way.
"""
import json
import math
import sys

FOV = 40.0                  # vertical field of view of the Studio camera
ASPECT = 9 / 16             # the recording is cropped to portrait
K = 0.85                    # our renderer's studs -> Roblox studs (R15 is a bit shorter than our cast)
SPREAD = 1.15               # R15 rigs are wider than our cast: spread them out so they don't overlap
HOLD_ALIAS = {"clock": "phone"}   # take 13: the clock prop read as a flat pale disc; checking the time on a phone reads


def _cam(beat):
    fw, floor, cx = beat.get("cam", (9.4, 0.86, 0.0))
    w = fw * K
    dist = (w / 2) / (math.tan(math.radians(FOV / 2)) * ASPECT)
    # take 13: a customer alone in the shop got Barry's high counter camera and sat at the bottom of the frame
    shop = beat.get("scene") == "shop" and "barry" in beat.get("cast", {})
    if len(beat.get("cast", {})) > 1:   # take 13: two-shots still filled the width; faces ran into the side UI
        dist *= 1.25
    # shop: Barry stands behind the counter, so the camera looks over it from higher up (first Studio test hid him)
    if shop:   # take 6: Barry was small in the top third over empty counter; frame his head mid-screen, under captions
        return cx, dict(dist=round(dist * 1.2, 2), height=7.0, x=0.0, look_y=6.3, push=beat.get("push", 0.35))
    close = fw < 7.5                 # close-ups: aim lower so the head isn't pushed to the bottom of the frame
    return cx, dict(dist=round(dist * 1.35, 2), height=4.0,
                    x=0.0, look_y=round(4.2 + (0.88 - floor) * 6 - (0.7 if close else 0), 2), push=beat.get("push", 0.35))


HEAD_TOP = 5.7       # top of an R15 head above the stage floor (rig pivot at y 3)
CAPTION_FLOOR = 0.39 # captions (name label + words) end about 37% down the portrait frame


def _headroom(cam, chars, scene):
    """Aim higher until every head top sits below the caption band (takes 12-15: captions on faces in close-ups)."""
    if not chars:
        return
    alpha = math.atan((0.5 - CAPTION_FLOOR) * 2 * math.tan(math.radians(FOV / 2)))
    d_min = cam["dist"] * (1 - (cam.get("push") or 0) * 0.25)   # the push dolly ends closest
    need = cam["look_y"]
    for c in chars:
        top = HEAD_TOP + (2.4 if scene == "shop" and c["id"] == "barry" else 0)
        dep = max(3.0, d_min - c["z"])
        th = math.atan((top - cam["height"]) / dep)
        need = max(need, cam["height"] + d_min * math.tan(th - alpha))
    cam["look_y"] = round(need, 2)


def job(beats, speed=1 / 3):
    out = []
    prev, run = None, 0
    for b in beats:
        cx, cam = _cam(b)
        # vary the angle when a scene repeats (take 6: "identical framing, repetitive"): orbit left/right of centre
        run = run + 1 if b["scene"] == prev else 0
        prev = b["scene"]
        # variety by distance and height only: a sideways orbit pushed people to the frame edges and behind each other
        cam["dist"] = round(cam["dist"] * (1.0, 0.86, 1.1, 0.92, 1.04)[run % 5], 2)
        cam["height"] = round(cam["height"] + (0.0, 0.5, -0.4, 0.8, 0.2)[run % 5], 2)
        shop = b["scene"] == "shop"
        chars = []
        for cid, c in b["cast"].items():
            z = min(2.5, (c.get("z", 0.0) + 0.9) * 1.34) if shop else c.get("z", 0.0) * K   # customers not right at the lens
            if shop and "barry" not in b["cast"]:   # take 14: a lone customer at z 2.5 filled the frame under the captions
                z = 0.0
            lead = b.get("lead", 0.0)
            words = [[round(a + lead, 3), round(w1 + lead, 3)] for a, w1, _ in b.get("words", [])] if b.get("voice") == cid else []
            chars.append(dict(id=cid, x=round((c["x"] - cx) * K * SPREAD, 2), z=round(z, 2), turn=180 + c.get("turn", 0),
                              action=c.get("action", ""), hold=HOLD_ALIAS.get(c.get("hold", ""), c.get("hold", "")), words=words))
        if chars:   # centre the group under the captions
            mx = sum(c["x"] for c in chars) / len(chars)
            for c in chars:
                c["x"] = round(c["x"] - mx, 2)
        _headroom(cam, chars, b["scene"])
        out.append(dict(t0=round(b["t"][0], 3), t1=round(b["t"][1], 3), scene=b["scene"], night=bool(b.get("night")),
                        fx=b.get("fx", ""), lead=round(b.get("lead", 0.0), 3),
                        cam=cam, chars=chars))
    return dict(speed=speed, fov=FOV, total=round(beats[-1]["t"][1], 3), beats=out)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    j = job(json.load(open(src)))
    json.dump(j, open(dst, "w"))
    print(f"studio job: {len(j['beats'])} beats, {j['total']:.1f} s -> {dst}")
