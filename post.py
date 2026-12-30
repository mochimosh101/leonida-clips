"""Check a finished Blender story with the same reviewer as Barry's other stories, and upload it when MODE says post."""
import datetime as dt, json, os, re, statistics, subprocess, sys
import yaml
from autoclip.visual_qa import review
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "number2.mp4")
CTX = "'In this town...' story, a 3D film in a blocky toy look: solid block limbs on purpose. White captions are the narrator, who is Barry himself (green bowler, brown handlebar moustache, green apron), green is Barry speaking, pink is Pip (small girl, orange bunches, pink dress), purple is the giant (huge, green skin, dark red waistcoat, gold bow tie), yellow is Barry's mother or a customer. Counted numbers are larger and gold on purpose. Captions come one or two words at a time."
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
    cfg = yaml.safe_load(open("config.roblox.yaml")); yt = cfg["youtube"]; state = json.load(open("state/roblox-stories.json")); SID = "blender-number2"
    if any(p.get("story") == SID for p in state["posted"]): print("already posted"); sys.exit(0)
    title = "In THIS town, a polite giant eats one shopkeeper a year 🎟️"
    desc = ("In this town, once a year, a giant comes to eat one shopkeeper. And he has lovely manners. So Barry tells him the only thing he ever tells anybody: take a number.\n\nWould you have let him in?\n\nMade by Spawn Point. Not affiliated with Roblox Corporation.\n"
            "Some sounds: in-this-town-kit by NikitaVoitik, CC BY 4.0, https://github.com/NikitaVoitik/in-this-town-kit (mixed and edited)\n#Roblox #RobloxStory #Shorts" + description_block(cfg))
    tags = list(dict.fromkeys(["in this town", "roblox story", "roblox animation", "barry", "giant", "blender animation"] + yt["base_tags"]))
    sys.path.insert(0, "scripts"); import rotation; from zoneinfo import ZoneInfo   # stories stay hours apart, 7 AM to 10 PM Pacific
    day = lambda: rotation.DAY[0] <= dt.datetime.now(ZoneInfo("America/Los_Angeles")).hour < rotation.DAY[1]
    if not (day() and rotation.wait_for_gap("story") and day()):
        open(out, "w").write("not posted: too close to another Short or outside posting hours, push again later"); print(open(out).read()); sys.exit(0)
    vid = youtube.upload(V, f"{title} #roblox #shorts"[:100], desc, tags, yt, synthetic_label=False)
    open(out, "w").write(f"https://youtube.com/shorts/{vid}"); print("uploaded", vid)
    g = lambda *a: subprocess.run(["git", *a], check=False)
    g("config", "user.name", "autoclip-bot"); g("config", "user.email", "autoclip-bot@users.noreply.github.com")
    for _ in range(3):
        g("fetch", "-q", "origin", "main"); g("reset", "-q", "--hard", "origin/main")
        state = json.load(open("state/roblox-stories.json")); state["posted"].append({"title": title, "story": SID, "part": 1, "youtube_id": vid, "posted_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        json.dump(state, open("state/roblox-stories.json", "w"), indent=1, ensure_ascii=False)
        g("add", "state/roblox-stories.json"); g("commit", "-qm", "Record Barry's Blender story: Take a number")
        if g("push", "-q", "origin", "HEAD:main").returncode == 0: break
