"""Check a finished Blender story with the same reviewer as Barry's other stories, and upload it when MODE says post."""
import datetime as dt, json, os, re, statistics, subprocess, sys
import yaml
from autoclip.visual_qa import review
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(HERE, "cough.mp4")
CTX = "'In this town...' story, a 3D film in a blocky toy look with hardly any words. Everybody who opens a door gets a big entrance (fire, confetti, lightning, an explosion); Barry (green bowler, brown moustache, green apron) only gets a small cough. Captions come one or two words at a time."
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
    cfg = yaml.safe_load(open("config.roblox.yaml")); yt = cfg["youtube"]; state = json.load(open("state/roblox-stories.json")); SID = "blender-cough"
    if any(p.get("story") == SID for p in state["posted"]): print("already posted"); sys.exit(0)
    title = "In THIS town, every door gives you an entrance. Mine is a cough 🎩"
    desc = ("In this town, every door gives you an entrance. The mayor gets a red carpet. The gym gets fire. Barry gets a small, polite cough. Then a storm jams every door in town.\n\nWhat would your entrance be?\n\nMade by Spawn Point. Not affiliated with Roblox Corporation.\n"
            "Some sounds: in-this-town-kit by NikitaVoitik, CC BY 4.0, https://github.com/NikitaVoitik/in-this-town-kit (mixed and edited)\n#Roblox #RobloxStory #Shorts" + description_block(cfg))
    tags = list(dict.fromkeys(["in this town", "roblox story", "roblox animation", "barry", "entrance", "blender animation"] + yt["base_tags"]))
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
        g("add", "state/roblox-stories.json"); g("commit", "-qm", "Record Barry's Blender story: The polite cough")
        if g("push", "-q", "origin", "HEAD:main").returncode == 0: break
