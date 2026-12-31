"""Scratch: measure today's clips and earlier picks, and save contact sheets."""
import json, os, subprocess, sys, yaml
sys.path.insert(0, os.getcwd())
from autoclip import footage, twitch
from splitfacts.main import pick_clip
W="/tmp/w"; os.makedirs(W, exist_ok=True); OUT="previews/footage"; os.makedirs(OUT, exist_ok=True)
cfg=yaml.safe_load(open("config.facts.yaml"))
pool=pick_clip(cfg,set())
f=json.load(open("state/facts.json"))["posted"]
r=json.load(open("state/posted.json"))
old=[(p["footage_clip"],"top",p["title"]) for p in f if p["posted_at"]<"2026-12-29T13" and p.get("footage_clip")][-12:]
old+=[(p["bottom_clip"],"bottom",p["title"]) for p in f if p.get("bottom_clip")][-12:]
old+=[(p["footage_clip"],"full",p["hook"]) for p in r if p.get("format")=="series" and p.get("posted_at","0")<"2026-12-29T13"][-12:]
ids=[i for i,_,_ in old]; got={c.id:c for c in twitch.clips_by_id(list(dict.fromkeys(ids)))}
res={"pool":[], "old":[]}
for c in pool[:3]:
    subprocess.run(['yt-dlp','--no-warnings','-F',c.url]); subprocess.run(['yt-dlp','--no-warnings','-f','best[ext=mp4]/best','--print','PICKED %(format_id)s %(width)sx%(height)s',c.url])
def sheet(path,name):
    subprocess.run(["ffmpeg","-v","error","-y","-i",path,"-vf","fps=1/5,scale=240:136,tile=6x1","-frames:v","1",f"{OUT}/{name}.jpg"])
def one(c,views,tag,kind):
    p=f"{W}/small-{c.id}.mp4"
    try:
        if not os.path.exists(p): footage._small_copy(c,p)
    except Exception as e: print("fail",c.id,e); return
    sheet(p,tag)
    row={"tag":tag,"id":c.id,"title":c.title,"who":c.broadcaster_login,"views":c.view_count,"dur":c.duration}
    for v in views:
        m=footage.measure(p,v); row[v]={**{k:round(x,2) for k,x in (m or {}).items()},"score":round(footage.picture_score(m),2)}
    res[kind].append(row)
from concurrent.futures import ThreadPoolExecutor
def get(c):
    try: footage._small_copy(c,f"{W}/small-{c.id}.mp4")
    except Exception as e: print("fail",c.id,e)
list(ThreadPoolExecutor(6).map(get,{c.id:c for c in pool+list(got.values())}.values()))
for i,c in enumerate(pool): one(c,["full","top","bottom"],f"pool{i:02d}","pool")
for i,(cid,v,t) in enumerate(old):
    if cid in got: one(got[cid],[v],f"old-{v}-{i:02d}","old")
    else: print("gone",cid)
json.dump(res,open(f"{OUT}/res.json","w"),indent=1,ensure_ascii=False)
