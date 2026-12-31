"""Free check (and queueing) of hand-written Shorts scripts, so no paid API call has to write them.

    python scripts/queue_scripts.py batch.json            # only check, change nothing
    python scripts/queue_scripts.py batch.json --write    # check, then add to the state file

The file says what it is with "kind": facts, tips, sonia or angel (see docs/script-files.md).
All or nothing: one bad entry and nothing is written. Standard library only, never calls the Claude API.
"""
import argparse
import ast
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = {"facts": "facts.json", "tips": "series.json", "sonia": "sonia.json", "angel": "angel.json"}
BANNED = ["insane", "insanely", "mind-blowing", "crazy detail", "next level", "game changer", "unbelievable",
          "little-known", "secret detail", "here's the thing", "buckle up", "let that sink in", "level of detail",
          "subscribe"]
RISKY = ["glitch", "exploit", "duplication", "ending", "final mission", "cutscene", "spoiler", "sex", "nude"]
MOODS = {"shock", "think", "mindblown", "smirk", "yikes", "listen"}
SONIA_SERIES = {"Espacio", "Cuerpo humano", "Planeta Tierra", "Animales", "Historia", "Tecnología", "Cotidiano"}
SMALL = set("a an and at are as be by can do dont for from gta has have how i in is it its of on or six the this to "
            "vi you your with 6 y si el la los las un una de del en que se no por para".split())


class Report:
    def __init__(self):
        self.errors, self.notes = [], []

    def need(self, ok, where, msg):
        if not ok:
            self.errors.append(f"{where}: {msg}")

    def note(self, where, msg):
        self.notes.append(f"{where}: {msg}")


def words(s: str) -> int:
    return len(s.split())


def key(s: str) -> set:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("'", "")
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", s)} - SMALL


def closest(s: str, old: list) -> tuple:
    a, best = key(s), (0.0, "")
    for o in old:
        b = key(o)
        if a and b:
            best = max(best, (len(a & b) / len(a | b), o))
    return best


def repeats(r, where, s, old):
    score, o = closest(s, old)
    if score >= 0.6:
        r.need(False, where, f"looks like a repeat of '{o}'")
    elif score >= 0.4:
        r.note(where, f"close to '{o}', read both")


def fields(r, where, d, names) -> bool:
    if not isinstance(d, dict):
        r.need(False, where, "is not an object")
        return False
    bad = [n for n in names if not (isinstance(d.get(n), str) and d[n].strip())]
    r.need(not bad, where, "missing or empty: " + ", ".join(bad))
    return not bad


def tags(r, where, d, lo, hi):
    t = d.get("tags")
    r.need(isinstance(t, list) and lo <= len(t) <= hi and all(isinstance(x, str) and x.strip() for x in t),
           where, f"needs {lo} to {hi} tags")


def language(r, where, *texts):
    s = " ".join(texts)
    for w in BANNED:
        r.need(not re.search(rf"\b{re.escape(w)}\b", s, re.I), where, f"uses '{w}'")
    for w in RISKY:
        if re.search(rf"\b{re.escape(w)}", s, re.I):
            r.note(where, f"mentions '{w}': no spoilers, glitches or anything sexual")
    r.need(not any(ord(c) >= 0x1F000 or 0x2600 <= ord(c) <= 0x27BF for c in s), where, "has an emoji")


def url(r, where, u):
    r.need(bool(re.match(r"https?://[^\s/]+\.[^\s/]+", u)), where, "source_url is not a web address")


# ---------- one function per kind: check, and return the entries as the pipeline wants them ----------

FACT = ["hook", "narration", "title", "banner", "footage", "source_url"]


def facts(r, batch, state):
    out, old = [], state["done"] + [q["title"] for q in state["queue"]]
    for i, f in enumerate(batch.get("facts") or [], 1):
        w = f"fact {i}"
        if not fields(r, w, f, FACT):
            continue
        r.need(words(f["hook"]) <= 12, w, f"hook has {words(f['hook'])} words, 12 at most")
        r.need(not re.match(r"did you know", f["hook"], re.I), w, "hook starts with 'Did you know'")
        r.need(45 <= words(f["narration"]) <= 70, w, f"narration has {words(f['narration'])} words, needs 45 to 70")
        r.need(len(f["title"]) <= 70 and "GTA 6" in f["title"], w, "title: 70 characters at most, with 'GTA 6'")
        r.need(len(f["banner"]) <= 28, w, f"banner has {len(f['banner'])} characters, 28 at most")
        language(r, w, f["hook"], f["narration"], f["title"], f["banner"])
        url(r, w, f["source_url"])
        repeats(r, w, f["title"], old)
        if any(f["source_url"] == p.get("source_url") for p in state["posted"] + state["queue"]):
            r.note(w, "this source page was used before, check it is a different fact")
        old.append(f["title"])
        # script_v 2 = already in the spoken style; without it the pipeline pays for a rewrite
        out.append({**{k: f[k].strip() for k in FACT}, "script_v": 2})
    return out


TIP = ["caption", "narration", "footage", "source_url"]


def tips(r, batch, state):
    cur = state.get("current")
    if cur and cur["next_part"] <= len(cur["tips"]):
        r.need(False, "series", f"'{cur['series_title']}' still has to post part {cur['next_part']} of "
               f"{len(cur['tips'])}; queue the new one after its last part")
    if not fields(r, "series", batch, ["series_title", "item_word", "topic", "title_style"]):
        return []
    t = batch["series_title"]
    r.need(len(t) <= 40, "series", f"title has {len(t)} characters, 40 at most")
    r.need("GTA 6" in t, "series", "title needs 'GTA 6'")
    r.need(batch["title_style"] in ("count", "utility"), "series", "title_style is count or utility")
    # the same words may come back in a title, so only an exact match stops it; the tips are what must be new
    r.need(key(t) not in [key(x) for x in state["done"] + ([cur["series_title"]] if cur else [])],
           "series", "this title was used before")
    lst = batch.get("tips") or []
    m = re.search(r"\b(\d+)\b", t.replace("GTA 6", ""))
    r.need(3 <= len(lst) <= 10, "series", f"has {len(lst)} tips, needs 3 to 10")
    if batch["title_style"] == "count":
        r.need(bool(m) and int(m.group(1)) == len(lst), "series", f"the title's number is not {len(lst)}")
    with open(os.path.join(ROOT, "state", "posted.json")) as f:
        rows = json.load(f)
    rows = rows if isinstance(rows, list) else rows.get("posted", [])
    old = [p["hook"] for p in rows if p.get("format") == "series" and p.get("hook")]
    old += [x["caption"] for x in (cur or {}).get("tips", [])]
    out = []
    for i, d in enumerate(lst, 1):
        w = f"tip {i}"
        if not fields(r, w, d, TIP):
            continue
        r.need(5 <= words(d["caption"]) <= 12, w, f"caption has {words(d['caption'])} words, needs 5 to 12")
        r.need(words(d["narration"]) <= 30, w, f"narration has {words(d['narration'])} words, 30 at most")
        language(r, w, d["caption"], d["narration"])
        url(r, w, d["source_url"])
        repeats(r, w, d["caption"], old)
        old.append(d["caption"])
        out.append({k: d[k].strip() for k in TIP})
    return out


EPISODE = ["series", "premise", "on_screen_hook", "hook", "hook_style", "fact", "fact_mood", "ending", "ending_style",
           "title", "description"]


def sonia(r, batch, state):
    out, old = [], state["done"] + [q["premise"] for q in state["queue"]]
    for i, e in enumerate(batch.get("episodes") or [], 1):
        w = f"episode {i}"
        if not fields(r, w, e, EPISODE):
            continue
        r.need(e["series"] in SONIA_SERIES, w, "series must be one of " + ", ".join(sorted(SONIA_SERIES)))
        r.need(len(e["on_screen_hook"]) <= 30, w, f"on_screen_hook has {len(e['on_screen_hook'])} characters, 30 at most")
        r.need(4 <= words(e["hook"]) <= 8, w, f"hook has {words(e['hook'])} words, needs 4 to 8")
        r.need(3 <= words(e["ending"]) <= 7, w, f"ending has {words(e['ending'])} words, needs 3 to 7")
        r.need(8 <= words(e["fact"]) <= 14, w, f"fact has {words(e['fact'])} words, needs 8 to 14")
        r.need(len(e["title"]) < 60 and 3 <= words(e["title"]) <= 9, w, "title: 3 to 9 words, under 60 characters")
        r.need(e["hook_style"] in ("H1", "H2", "H3", "H4"), w, "hook_style is H1 to H4")
        r.need(e["ending_style"] in ("E1", "E2", "E3"), w, "ending_style is E1 to E3")
        r.need(e["fact_mood"] in ("mindblown", "think", "shock"), w, "fact_mood is mindblown, think or shock")
        tags(r, w, e, 5, 10)
        beats = e.get("beats") if isinstance(e.get("beats"), list) else []
        r.need(len(beats) == 3, w, "needs exactly 3 beats")
        good = []
        for j, b in enumerate(beats, 1):
            bw = f"{w} beat {j}"
            if fields(r, bw, b, ["line", "image_prompt", "mood"]):
                r.need(5 <= words(b["line"]) <= 9, bw, f"line has {words(b['line'])} words, needs 5 to 9")
                r.need(b["mood"] in MOODS, bw, "mood must be one of " + ", ".join(sorted(MOODS)))
                good.append({k: b[k].strip() for k in ("line", "image_prompt", "mood")})
        language(r, w, e["hook"], e["ending"], e["fact"], e["title"], *[b["line"] for b in good])
        repeats(r, w, e["premise"], old)
        old.append(e["premise"])
        if e.get("source_url"):
            url(r, w, e["source_url"])
        else:
            r.note(w, "no source_url, check the fact by hand")
        out.append({**{k: e[k].strip() for k in EPISODE}, "beats": good, "tags": e.get("tags")})
    return out


def angel_topics() -> dict:
    """The curated poses, read from angel/main.py without importing it."""
    with open(os.path.join(ROOT, "angel", "main.py")) as f:
        for n in ast.parse(f.read()).body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TOPICS":
                return {t["key"]: t for t in ast.literal_eval(n.value)}
    raise SystemExit("angel/main.py has no TOPICS list any more")


ANGEL = ["topic", "on_screen_hook", "hook", "fix_text", "cue", "title", "description"]


def angel(r, batch, state):
    topics, out = angel_topics(), []
    queued = {q.get("topic") for q in state["queue"]}
    old = [q.get("hook", "") for k in ("queue", "posted", "rejected") for q in state.get(k, [])]
    nid = state.get("next_id", 1)
    for i, e in enumerate(batch.get("episodes") or [], 1):
        w = f"episode {i}"
        if not fields(r, w, e, ANGEL):
            continue
        t = topics.get(e["topic"])
        r.need(t is not None, w, f"unknown topic '{e['topic']}'")
        r.need(e["topic"] not in queued, w, f"'{e['topic']}' is already queued")
        queued.add(e["topic"])
        r.need(len(e["on_screen_hook"]) <= 20, w, "on_screen_hook: 20 characters at most")
        r.need(len(e["fix_text"]) <= 22, w, "fix_text: 22 characters at most")
        r.need(5 <= words(e["hook"]) <= 9, w, f"hook has {words(e['hook'])} words, needs 5 to 9")
        r.need(10 <= words(e["cue"]) <= 16, w, f"cue has {words(e['cue'])} words, needs 10 to 16")
        r.need(not re.search(r"\d", e["hook"] + e["cue"]), w, "spoken lines need numbers written as words")
        r.need(len(e["title"]) < 55, w, "title: under 55 characters")
        tags(r, w, e, 4, 8)
        language(r, w, e["hook"], e["cue"], e["title"], e["on_screen_hook"], e["fix_text"])
        repeats(r, w, e["hook"], old)
        old.append(e["hook"])
        if t:
            out.append({"id": nid, "topic": t["key"], "move": t["move"], "body_area": t["body_area"],
                        "mistake": t["wrong"], "camera": t["camera"], "fix": t["right"],
                        **{k: e[k].strip() for k in ANGEL[1:]}, "tags": e.get("tags")})
            nid += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--write", action="store_true", help="add the entries to the state file if everything passes")
    a = ap.parse_args()
    try:
        with open(a.file, encoding="utf-8-sig") as f:
            batch = json.load(f)
    except (OSError, ValueError) as e:
        print(f"REFUSED: can't read the file as JSON ({e})")
        return 1
    kind = batch.get("kind") if isinstance(batch, dict) else None
    if kind not in STATE:
        print("REFUSED: the file needs \"kind\": " + ", ".join(STATE))
        return 1
    path = os.path.join(ROOT, "state", STATE[kind])
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    state, r = json.loads(raw), Report()
    good = {"facts": facts, "tips": tips, "sonia": sonia, "angel": angel}[kind](r, batch, state)
    r.need(bool(good), kind, "no usable entries")
    for n in r.notes:
        print(f"look at   {n}")
    for e in r.errors:
        print(f"REFUSED   {e}")
    if r.errors:
        print(f"nothing queued: {len(r.errors)} problem(s)")
        return 1
    print(f"passed: {len(good)} {kind} entries")
    if not a.write:
        return 0
    if kind == "tips":
        if state.get("current"):
            state["done"].append(state["current"]["series_title"])
        state["topic_index"] = state.get("topic_index", 0) + 1
        state["current"] = {"series_title": batch["series_title"], "item_word": batch["item_word"],
                            "topic": batch["topic"], "tips": good, "next_part": 1,
                            "title_style": batch["title_style"]}
    else:
        state["queue"] += good
        if kind == "angel":
            state["next_id"] = good[-1]["id"] + 1
    with open(path, "w", encoding="utf-8") as f:   # same layout as the pipeline writes, for small diffs
        json.dump(state, f, indent=2, ensure_ascii=kind in ("facts", "tips"))
        f.write("\n" if raw.endswith("\n") else "")
    print(f"written to state/{STATE[kind]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
