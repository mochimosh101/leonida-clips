import asyncio, json, edge_tts
L = [
 ("n1", "In this town, every time you lie, your hat grows."),
 ("n2", "The mayor said he loves his job. We all live under it now."),
 ("n3", "I told one customer this sandwich was fresh."),
 ("n4", "Then Grandma said: no dear, I'm not mad."),
]
async def go():
    for k, t in L:
        c = edge_tts.Communicate(t, "en-GB-RyanNeural", rate="+14%", boundary="WordBoundary")
        words = []
        with open(f"previews/grok/{k}.mp3", "wb") as f:
            async for x in c.stream():
                if x["type"] == "audio": f.write(x["data"])
                elif x["type"] == "WordBoundary": words.append([x["offset"]/1e7, x["duration"]/1e7, x["text"]])
        json.dump(words, open(f"previews/grok/{k}.json", "w"))
asyncio.run(go())
