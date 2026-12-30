import asyncio,json,sys,edge_tts
ep=sys.argv[1]; V="en-US-AvaMultilingualNeural"
async def go():
    only=sys.argv[2:]
    for i,t in json.load(open(f"{ep}/lines.json")):
        if only and i not in only: continue
        for a in range(4):
            try:
                c=edge_tts.Communicate(t,V,rate="+12%",boundary="WordBoundary"); w=[]
                with open(f"{ep}/{i}.mp3","wb") as f:
                    async for k in c.stream():
                        if k["type"]=="audio": f.write(k["data"])
                        elif k["type"]=="WordBoundary": w.append([k["text"],k["offset"]/1e7,k["duration"]/1e7])
                json.dump(w,open(f"{ep}/{i}.words.json","w")); print(i,round(w[-1][1]+w[-1][2],2),len(w)); break
            except Exception as e: print(i,a,e); await asyncio.sleep(3)
asyncio.run(go())
