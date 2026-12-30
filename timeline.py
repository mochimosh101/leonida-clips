"""Builds <ep>/timeline.json: start of every line, word times, scene ends. gaps.json gives the silence after a line (default .22)."""
import json,sys,os
ep=sys.argv[1]; g=json.load(open(f"{ep}/gaps.json")) if os.path.exists(f"{ep}/gaps.json") else {}
t=g.get("lead",0.1); out=[]
for i,txt in json.load(open(f"{ep}/lines.json")):
    w=json.load(open(f"{ep}/{i}.words.json")); toks=txt.split(); ws=[]
    j=0
    for k,(x,s,d) in enumerate(w):   # keep the written punctuation for the captions
        ws.append([x,round(t+s,3),round(t+s+d,3)])
    end=t+w[-1][1]+w[-1][2]
    out.append({"id":i,"text":txt,"t0":round(t,3),"t1":round(end,3),"words":ws}); t=end+g.get(i,.22)
json.dump({"lines":out,"dur":round(t+g.get("tail",.6),3)},open(f"{ep}/timeline.json","w"),indent=1)
print([(l["id"],l["t0"]) for l in out],t)
