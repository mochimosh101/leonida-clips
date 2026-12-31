"""Scratch: what the free pick chooses for several scripts."""
import json, os, subprocess, sys, yaml
sys.path.insert(0, os.getcwd())
from splitfacts import main as m
from autoclip import footage
cfg=yaml.safe_load(open("config.facts.yaml")); q=json.load(open("state/facts.json"))["queue"]
W="/tmp/w"; os.makedirs(W,exist_ok=True); clips=m.pick_clip(cfg,set())
for k,f in enumerate(q[:8]):
    r=footage.rank(clips,f"{f['footage']} {f['hook']}","top",W)
    print("PICK",f["title"],"|",f["footage"],"->",[(s,c.title[:30],x["title"]) for s,c,x in r[:3]])
c=footage.pick(clips,"driving","full",W)
for s,c,x in footage.rank(clips,"driving","full",W): print("EXPOSED",footage.exposed(f"{W}/small-{c.id}.mp4"),s,c.title)
