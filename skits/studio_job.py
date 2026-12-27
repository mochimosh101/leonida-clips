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
SPREAD = 1.0                # R15 rigs are wider than our cast: spread them out so they don't overlap
HOLD_ALIAS = {"clock": "phone"}   # take 13: the clock prop read as a flat pale disc; checking the time on a phone reads


def _cam(beat):
    fw, floor, cx = beat.get("cam", (9.4, 0.86, 0.0))
    w = fw * K
    dist = (w / 2) / (math.tan(math.radians(FOV / 2)) * ASPECT)
    # take 13: a customer alone in the shop got Barry's high counter camera and sat at the bottom of the frame
    shop = beat.get("scene") == "shop" and "barry" in beat.get("cast", {})
    if len(beat.get("cast", {})) > 1:   # take 13: two-shots still filled the width; faces ran into the side UI
        dist *= 0.85  # takes 19-22: wider left two people small with clutter at the edges
    # shop: Barry stands behind the counter, so the camera looks over it from higher up (first Studio test hid him)
    if shop:   # take 6: Barry was small in the top third over empty counter; frame his head mid-screen, under captions
        return cx, dict(dist=round(dist * 1.2, 2), height=7.0, x=0.0, look_y=6.3, push=beat.get("push", 0.35))
    close = fw < 7.5                 # close-ups: aim lower so the head isn't pushed to the bottom of the frame
    return cx, dict(dist=round(dist * 1.35, 2), height=4.0,
                    x=0.0, look_y=round(4.2 + (0.88 - floor) * 6 - (0.7 if close else 0), 2), push=beat.get("push", 0.35))


HEAD_TOP = 5.7       # top of an R15 head above the stage floor (rig pivot at y 3)
CAPTION_FLOOR = 0.33 # SOE look (12-23): captions sit a quarter down over the sky, so heads start a third down. Was 0.24: head tops a quarter down: take 14 at 0.15 left two-shots in the top third over empty floor


SIDE_SAFE = 0.8   # faces stay inside the middle 80% of the half-width (the like/comment column is on the right)


def _side_safe(cam, chars):
    """Pull back until the outermost face is clear of the side UI at the end of the push (takes 22-25)."""
    if len(chars) < 2:
        return
    half = math.tan(math.radians(FOV / 2)) * ASPECT
    reach = max(abs(c["x"]) for c in chars) + 1.0
    need = reach / (SIDE_SAFE * half) / (1 - (cam.get("push") or 0) * 0.25)
    cam["dist"] = round(max(cam["dist"], need), 2)


def _headroom(cam, chars, scene):
    """Aim so the highest head top sits just under the caption band (takes 12-15: captions on faces in close-ups;
    take 21: heads far below the captions left an empty band)."""
    if not chars:
        return
    alpha = math.atan((0.5 - CAPTION_FLOOR) * 2 * math.tan(math.radians(FOV / 2)))
    d_min = cam["dist"] * (1 - (cam.get("push") or 0) * 0.25)   # the push dolly ends closest
    need = -1e9   # take 21: also aim LOWER when heads sit far below the captions (empty band, top-heavy frames)
    for c in chars:
        top = HEAD_TOP + (2.4 if scene == "shop" and c["id"] == "barry" else 0)
        dep = max(3.0, d_min - c["z"])
        th = math.atan((top - cam["height"]) / dep)
        need = max(need, cam["height"] + d_min * math.tan(th - alpha))
    cam["look_y"] = round(need, 2)


BUSY = {"walk_in", "walk_out", "run", "jump", "fall", "spin", "dance", "point", "show"}


def _film_shot(b, cam, chars, run, dialog, first=False):
    """Shot grammar instead of one camera per scene (Mochi 2026-12-08: "make studio better", not AI slop).

    - a new scene opens on a wide establishing shot that pushes in (narration only);
    - in a two-person exchange every second line cuts to a single on the speaker (shot / reverse shot), unless the
      other person is doing something we need to see;
    - mood picks the angle: low and pushing in for shock, anger and tension; high and still for sad or whispered lines.
    """
    mood = b.get("mood", "")
    # take 24: "cut-ins for key beats" - whoever shows, checks or reads their prop gets a close insert of it
    holder = next((c for c in chars if c.get("hold") and (c.get("action") in ("look_phone", "check_time")
                                                         or (c.get("action") == "show" and b.get("fx")))), None)
    if holder and b["t"][0] >= 0.5:
        chars[:] = [holder]
        holder["x"] = 0.0
        cam["dist"] = round(min(cam["dist"], 22.0) * 0.5, 2)
        cam["push"] = 0.6
        return
    if b["t"][0] < 0.5:   # take 18: the hook frame must be a bright medium shot of the hero, not a wide
        cam["dist"] = round(cam["dist"] * 0.8, 2)
        cam["push"] = 0.5
        return
    if first and not b.get("voice") and b["scene"] != "shop":   # only the first time the story visits a place
        cam["dist"] = round(cam["dist"] * (1.3 if len(chars) < 2 else 1.2), 2)
        cam["height"] = round(cam["height"] + 1.5, 2)
        cam["push"] = 0.7
        return
    if dialog and dialog % 2 == 0 and len(chars) == 2:
        speaker = next((c for c in chars if c["id"] == b.get("voice")), None)
        other = next((c for c in chars if c is not speaker), None)
        if speaker and other and other.get("action", "") not in BUSY:
            chars[:] = [speaker]
            speaker["x"] = 0.0
            cam["dist"] = round(cam["dist"] * 0.7, 2)   # take 18: 0.55 read as an abrupt extreme close-up
            cam["push"] = 0.4
    elif not b.get("voice") and len(chars) == 2 and run:   # take 17: narrated stretches in one place looked static
        k = run % 4
        if k in (1, 3):
            keep, drop = (chars[0], chars[1]) if k == 1 else (chars[1], chars[0])
            if drop.get("action", "") not in BUSY:
                chars[:] = [keep]
                keep["x"] = 0.0
                cam["dist"] = round(cam["dist"] * 0.7, 2)
        elif k == 2:
            cam["height"] = 3.2
            cam["push"] = 0.6
    if len(chars) == 1 and b["scene"] != "shop":
        if mood in ("shocked", "angry", "tense"):
            cam["height"] = 3.0   # take 18: lower distorted feet toward the lens
            cam["push"] = max(cam.get("push") or 0, 0.8)
        elif mood in ("sad", "whisper"):
            cam["height"] = round(cam["height"] + 2.5, 2)
            cam["push"] = 0.2


MIN_GAP = 3.4   # gift take: R15 bodies with held props bunched up and a held card clipped into a neighbour's head


def _min_gap(chars):
    """Push neighbours apart (left to right) so no two people standing at a similar depth are closer than MIN_GAP."""
    order = sorted(chars, key=lambda c: c["x"])
    for a, b in zip(order, order[1:]):
        if abs(a["z"] - b["z"]) < 2.5 and b["x"] - a["x"] < MIN_GAP:
            shift = MIN_GAP - (b["x"] - a["x"])
            for c in order[order.index(b):]:
                c["x"] = round(c["x"] + shift, 2)


def job(beats, speed=1 / 3):
    out = []
    prev, run, dialog, seen, visits = None, 0, 0, set(), {}
    for b in beats:
        cx, cam = _cam(b)
        # vary the angle when a scene repeats (take 6: "identical framing, repetitive"): orbit left/right of centre
        run = visits.get(b["scene"], -1) + 1   # take 17: count every visit, not only back-to-back beats
        visits[b["scene"]] = run
        prev = b["scene"]
        # variety by distance and height only: a sideways orbit pushed people to the frame edges and behind each other
        cam["dist"] = round(cam["dist"] * (1.0, 0.86, 1.1, 0.92, 1.04)[run % 5], 2)
        cam["height"] = round(cam["height"] + (0.0, 0.5, -0.4, 0.8, 0.2)[run % 5], 2)
        dialog = dialog + 1 if b.get("voice") and len(b["cast"]) == 2 else dialog   # alternates across the story
        shop = b["scene"] == "shop"
        chars = []
        for cid, c in b["cast"].items():
            if SOE_DAY and cid not in CAST:   # take 202612230921: townie extras fell back to Kevin's rig (three Kevins)
                if any(k in CAST for k in b["cast"]) or chars:
                    continue
                cid = ("mia", "slayer", "kevin")[len(out) % 3]   # a townsfolk-only montage beat: one of our cast stands in
            z = min(2.5, (c.get("z", 0.0) + 0.9) * 1.34) if shop else c.get("z", 0.0) * K   # customers not right at the lens
            if shop and "barry" not in b["cast"]:   # take 14: a lone customer at z 2.5 filled the frame under the captions
                z = 0.0
            lead = b.get("lead", 0.0)
            words = [[round(a + lead, 3), round(w1 + lead, 3)] for a, w1, _ in b.get("words", [])] if b.get("voice") == cid else []
            chars.append(dict(id=cid, x=round((c["x"] - cx) * K * SPREAD, 2), z=round(z, 2), turn=180 + c.get("turn", 0),
                              action=c.get("action") or ("nod" if c.get("nod") else ""), expr=c.get("expr", "neutral"), hold=("" if SOE_DAY else HOLD_ALIAS.get(c.get("hold", ""), c.get("hold", ""))), words=words))   # SOE takes 3-5: held props floated at the belly
        seen_before = set(seen)
        _film_shot(b, cam, chars, run, dialog, first=b["scene"] not in seen)
        seen.add(b["scene"])
        if len(chars) == 2 and abs(chars[0]["z"] - chars[1]["z"]) < 2.5 and b["scene"] != "shop":
            # takes 13-15: side by side, two R15 bodies 3.4 studs apart forced a 24-stud wide shot over empty floor;
            # stage them in depth instead (the listener a step behind and closer to centre), like an over-the-shoulder
            spk = next((c for c in chars if c["words"]), chars[0])
            other = chars[1] if chars[0] is spk else chars[0]
            left, right = sorted(chars, key=lambda c: c["x"])
            # take 16: x +-1.25 with a 2.8 step overlapped them on camera (arm through a side, box into a hand)
            left["x"], right["x"] = -1.9, 1.9
            other["z"] = round(min(other["z"], spk["z"]) - 2.0, 2)
            if other["action"] in ("cheer", "jump", "dance"):   # take 17: both "crouched oddly" in the handoff two-shot
                other["action"] = ""
        if SOE_DAY and len(chars) == 2 and b["scene"] in seen_before and b["t"][0] >= 0.5:
            # take 202612231041: two-shots overlapped (an arm through a neighbour) or crowded the frame edge. SOE reels
            # cut between singles, so after the first look at a place a two-shot becomes a single on the speaker.
            keep = next((c for c in chars if c["words"]), None) or next((c for c in chars if c["id"] == "barry"), chars[0])
            chars[:] = [keep]
            keep["x"], keep["z"] = 0.0, (keep["z"] if b["scene"] == "shop" and keep["id"] == "barry" else 0.0)
        _min_gap(chars)
        if chars:   # centre the group under the captions
            mx = sum(c["x"] for c in chars) / len(chars)
            for c in chars:
                c["x"] = round(c["x"] - mx, 2)
            if len(chars) == 1 and chars[0]["hold"]:   # take 19: the held prop (right hand = screen left) poked off the left edge
                chars[0]["x"] = 0.7
        # gift takes 6-9: "characters small in frame, empty road/floor below": cap the distance so a single fills
        # about half the frame height (FOV 40: frame height = 0.73 x dist; a 5.7-stud avatar at 15 is ~52%)
        cam["dist"] = round(min(cam["dist"], (15.0, 15.0, 15.5, 21.0)[min(3, len(chars))]), 2)
        if b["scene"] == "shop" and len(chars) == 1:   # take 14: Barry small behind a big empty counter
            cam["dist"] = round(min(cam["dist"], 10.5), 2)   # take 22: a third of the frame was empty wall above Barry
            cam["height"] = round(min(cam["height"], 4.8), 2)   # take 20: a 6.6 high angle put half his face in shadow
        _side_safe(cam, chars)
        _headroom(cam, chars, b["scene"])
        first = dict(t0=round(b["t"][0], 3), t1=round(b["t"][1], 3), scene=b["scene"], night=bool(b.get("night")) and b["t"][0] >= 0.5 and not SOE_DAY,   # the hook frame is never in the dark
                     fx=("flicker" if b["t"][0] < 0.5 and b.get("fx") in ("blackout", "spotlight") else b.get("fx", "")),   # bright hook lead=round(b.get("lead", 0.0), 3),
                     cam=cam, chars=chars)
        out.extend(_split_shot(first, b))
    return dict(look="soe", light=LIGHT, speed=speed, fov=FOV, total=round(beats[-1]["t"][1], 3), beats=out)


SHOT_MAX = 1.6    # SOE Stories (12-23): median cut every 1.4 s over 15 reels. Was 2.4:
SHOT_LEN = 1.3
# SOE Stories are always bright daylight. Take 202612230808: night beats washed the frame lavender (reviewer 6/10).
SOE_DAY = True
CAST = ("barry", "kevin", "mia", "slayer")   # rigs in workspace.Avatars; any other id plays as Kevin
# Studio lighting for the SOE look, read by player_client.lua (no paste needed to retune). 12-23 play test: brightness 3,
# exposure 0 washed out whites and skin in a spawn close-up.
LIGHT = dict(brightness=1.8, exposure=-0.7, spawn_exposure=-0.5, ambient=100, outdoor=135)   # take 202612230535: spawn read right at -0.5, every other set blew out at -0.3
_OLD_SHOT_MAX = 2.4    # Mochi's reference (@onyxhim, 611k plays): a cut every ~1.6 s, no shot over ~4 s, tight close-ups
ONE_SHOT_FX = {"thunder", "shake", "flash", "boom", "explosion", "glitch"}


def _split_shot(shot, b):
    """SOE Stories look (Mochi 2026-12-23): a new angle every ~1.3 s. A line longer than SHOT_MAX is cut into pieces
    that rotate through a close-up on the speaker (or the lead), a reaction close-up on the listener in a two-shot,
    a low hero angle and a high angle, so the picture keeps changing like the reference."""
    t0, t1 = shot["t0"], shot["t1"]
    if t1 - t0 <= SHOT_MAX or t0 < 0.5 or not shot["chars"]:
        return [shot]
    n = max(2, min(4, int(round((t1 - t0) / SHOT_LEN))))
    cuts = [round(t0 + (t1 - t0) * k / n, 3) for k in range(n + 1)]
    out = [dict(shot, t1=cuts[1])]
    chars = shot["chars"]
    speaker = next((c for c in chars if c["words"]), None)
    keep_z_scene = b["scene"] == "shop"
    for k in range(1, n):
        dt = cuts[k] - t0
        kind = ["close", "react", "low", "high"][(k - 1 + int(t0 * 10)) % 4]
        if kind == "react" and not (len(chars) == 2 and speaker and not b.get("twist")):
            kind = "close"
        if kind == "react":
            pick = next(c for c in chars if c is not speaker)
        else:
            pick = speaker or chars[0]
        keep_z = keep_z_scene and pick["id"] == "barry"   # take 17: Barry stays behind his counter
        c2 = dict(pick, x=(0.7 if pick.get("hold") else 0.0),   # take 202612231001: singles at x +-1.0 cut faces at the frame edge in close-ups (4/10) z=(pick["z"] if keep_z else 0.0), action="",
                  words=[[round(max(0.0, w0 - dt), 3), round(w1 - dt, 3)] for w0, w1 in pick["words"] if w1 > dt])
        cam = dict(shot["cam"])
        cam["x"], cam["push"] = 0.0, 0.25
        if kind in ("close", "react"):     # SOE close-ups: head and chest fill the frame
            cam["dist"], cam["height"] = (10.5 if keep_z else 9.0), 4.6
        elif kind == "low":                # hero angle from knee height, looking up
            cam["dist"], cam["height"] = 11.0, 1.6
        else:                              # high angle looking down on them
            cam["dist"], cam["height"] = 13.0, 9.5
        if pick.get("hold") and kind != "high":
            cam["dist"] = max(cam["dist"], 11.0)
        _headroom(cam, [c2], b["scene"])
        out.append(dict(shot, t0=cuts[k], t1=cuts[k + 1], cam=cam, chars=[c2],
                        fx=("" if shot["fx"] in ONE_SHOT_FX else shot["fx"])))
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    j = job(json.load(open(src)))
    json.dump(j, open(dst, "w"))
    print(f"studio job: {len(j['beats'])} beats, {j['total']:.1f} s -> {dst}")
