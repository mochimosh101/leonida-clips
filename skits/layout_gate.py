"""Free layout gate for the automatic skits and stories, which nobody watches before they post (2026-12-30).

The code gate (autoclip/code_qa.py) can't see a caption over a face or an arm through a head. The staging tools can,
from the renderer's own scene data: skits/skit_check.py and skits/plan_check.py render one still per shot and flag
text over a face, a face under YouTube's buttons, clashing bodies, a speaker who is not in the shot and a narrator line
about someone who is not shown. This turns their flags into a hold, like the paid reviewer's used to be.

Two limits keep a slot from going empty (Mochi: a rejection must never leave the slot empty):
  - an episode is held only when two or more of its shots are flagged
  - at most `layout_gate_max` episodes (default 2) are held in one run; after that the flags are only printed

Config: layout_gate: block (default) | warn | off. A check that can't run never blocks.
"""
SOFT = ("solo, dead centre",)        # a matter of taste, never a reason to hold
_held = 0


def problems(kind: str, run, cfg: dict) -> list[str]:
    """`run()` returns skit_check's or plan_check's report: [{"shot": n, "t": s, "flags": [...]}, ...]."""
    global _held
    mode = str(cfg.get("layout_gate", "block")).lower()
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
    if mode != "block" or len(bad) < 2:
        return []
    if _held >= int(cfg.get("layout_gate_max", 2)):
        print(f"layout check: already held {_held} this run, so this {kind} is not held for it")
        return []
    _held += 1
    return [f"layout check: {len(bad)} of {len(report)} shots flagged"] + out
