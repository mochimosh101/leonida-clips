"""Free layout gate for the automatic skits and stories, which nobody watches before they post (2026-12-30).

The code gate (autoclip/code_qa.py) can't see a caption over a face or an arm through a head. The staging tools can,
from the renderer's own scene data: skits/skit_check.py and skits/plan_check.py render one still per shot and flag
text over a face, a face under YouTube's buttons, clashing bodies, a speaker who is not in the shot and a narrator line
about someone who is not shown. This turns their flags into a hold, like the paid reviewer's used to be.

Set per kind, because the two checks are not equally reliable yet. Tested 2026-12-30 with the real renderer on the six
newest rejected skits and stories: the skit flags were right (1 of 6 held, correctly), the story flags held all 6 and
only 2 of 8 flags checked by eye were real (captions just above a head, tiny townsfolk at the frame edge, a hand on
the counter). So skits block and stories only warn until plan_check is better; then stories switch to block.

    layout_gate_skit: block        # block | warn | off
    layout_gate_skit_min: 2        # flagged shots needed to hold
    layout_gate_story: warn
    layout_gate_story_min: 4

Two limits keep a slot from going empty (Mochi: a rejection must never leave the slot empty): the minimum number of
flagged shots above, and at most `layout_gate_max` episodes (default 2) held in one run; after that the flags are
only printed. A check that can't run never blocks.
"""
SOFT = ("solo, dead centre",)        # a matter of taste, never a reason to hold
MODE = {"skit": "block", "story": "warn"}
MIN_SHOTS = {"skit": 2, "story": 4}
_held = 0


def problems(kind: str, run, cfg: dict) -> list[str]:
    """`run()` returns skit_check's or plan_check's report: [{"shot": n, "t": s, "flags": [...]}, ...]."""
    global _held
    mode = str(cfg.get(f"layout_gate_{kind}", MODE.get(kind, "warn"))).lower()
    need = int(cfg.get(f"layout_gate_{kind}_min", MIN_SHOTS.get(kind, 2)))
    if mode == "off":
        return []
    try:
        report = run() or []
    except Exception as e:  # noqa: BLE001 - the staging check is a bonus; a crash in it must not stop a post
        print(f"layout check could not run ({type(e).__name__}: {str(e)[:200]}); not blocking")
        return []
    bad = [(r.get("t", "?"), [f for f in r.get("flags", []) if f not in SOFT]) for r in report]
    bad = [(t, f) for t, f in bad if f]
    if not bad:
        print(f"layout check: {len(report)} shots, nothing flagged")
        return []
    out = [f"{t}s: {'; '.join(f[:3])}" for t, f in bad][:6]
    print(f"layout check: {len(bad)} of {len(report)} shots flagged: " + " | ".join(out))
    if mode != "block" or len(bad) < need:
        return []
    if _held >= int(cfg.get("layout_gate_max", 2)):
        print(f"layout check: already held {_held} this run, so this {kind} is not held for it")
        return []
    _held += 1
    return [f"layout check: {len(bad)} of {len(report)} shots flagged"] + out
