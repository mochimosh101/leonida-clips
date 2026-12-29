"""Check a finished Blender story with the same reviewer as Barry's other stories, and upload it when MODE says post."""
import datetime as dt, json, os, re, statistics, subprocess, sys
import yaml
from autoclip.visual_qa import review
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "price2.mp4")
CTX = "'In this town...' story, a 3D film in a blocky toy look: solid block limbs on purpose, one skin tone per character. White captions are the narrator, who is Barry himself (green bowler, brown handlebar moustache, green apron, tag 1), green is Barry speaking, pink is Pip (small girl, orange bunches, pink dress, tag 40), purple is the Collector (tall, white face, top hat, monocle, purple coat), who buys people in pairs. Prices are larger and gold on purpose. Everybody wears a price tag with a brown smudge; people who are sold get a red SOLD stamp and blank eyes. In his house everything exists twice: two moons as pictures on the wall, two mayors, and cream-coloured wax copies of people; the two identical Pips are the story, not a mistake. The loaf used as a sword is a joke. The droopy Barry at the end is the melted wax copy. Captions come one or two words at a time."
script = json.load(open(os.path.join(HERE, "script.json"))); mode = open(os.path.join(HERE, "MODE")).read().strip(); out = os.path.join(HERE, "report.txt")
if mode == "check":
    runs = []
    for _ in range(3):
        _, r = review(V, kind="Roblox-style 3D story Short with captions", context=CTX, script=script, frames=40, fatal=True)
        m = re.search(r"score (\d+)/10", r); runs.append((int(m.group(1)) if m else 0, r))
    med = statistics.median(s for s, _ in runs)
    if sum("FATAL:" in r for _, r in runs) >= 2: med = min(med, 3)
    open(out, "w").write(f"median {med}/10 over {[s for s, _ in runs]}\n" + "\n".join(r for _, r in runs)); print(open(out).read())
elif mode == "post":
    from autoclip import youtube
    from autoclip.outro import description_block
    cfg = yaml.safe_load(open("config.roblox.yaml")); yt = cfg["youtube"]; state = json.load(open("state/roblox-stories.json")); SID = "blender-price2"
    if any(p.get("story") == SID for p in state["posted"]): print("already posted"); sys.exit(0)
    title = "In THIS town, everyone has a price tag. Mine says ONE 🏷️"
    desc = ("In this town everyone is born with a price tag, and whoever can pay it owns you. The mayor's says a million. Barry's says one. Then the Collector comes, and he only buys things in twos.\n\nWhat would your tag say?\n\nMade by Spawn Point. Not affiliated with Roblox Corporation.\n"
            "Some sounds: in-this-town-kit by NikitaVoitik, CC BY 4.0, https://github.com/NikitaVoitik/in-this-town-kit (mixed and edited)\n#Roblox #RobloxStory #Shorts" + description_block(cfg))
    tags = list(dict.fromkeys(["in this town", "roblox story", "roblox animation", "barry", "price tag", "blender animation"] + yt["base_tags"]))
    vid = youtube.upload(V, f"{title} #roblox #shorts"[:100], desc, tags, yt, synthetic_label=False)
    open(out, "w").write(f"https://youtube.com/shorts/{vid}"); print("uploaded", vid)
    g = lambda *a: subprocess.run(["git", *a], check=False)
    g("config", "user.name", "autoclip-bot"); g("config", "user.email", "autoclip-bot@users.noreply.github.com")
    for _ in range(3):
        g("fetch", "-q", "origin", "main"); g("reset", "-q", "--hard", "origin/main")
        state = json.load(open("state/roblox-stories.json")); state["posted"].append({"title": title, "story": SID, "part": 1, "youtube_id": vid, "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        json.dump(state, open("state/roblox-stories.json", "w"), indent=1, ensure_ascii=False)
        g("add", "state/roblox-stories.json"); g("commit", "-qm", "Record Barry's Blender story: Price tags")
        if g("push", "-q", "origin", "HEAD:main").returncode == 0: break
