"""One-off audit: what does Whisper hear in every Sonia clip (speaking clips + idle/reaction clips)?"""
import glob, json, os, subprocess, requests
from faster_whisper import WhisperModel
RAW = "https://raw.githubusercontent.com/mochimosh101/leonida-clips/claude/project-thread-c75y3q/ricotrader/clips/"
API = "https://api.github.com/repos/mochimosh101/leonida-clips/contents/ricotrader/clips?ref=claude/project-thread-c75y3q&per_page=100"
os.makedirs("aud", exist_ok=True)
names = [x["name"] for x in requests.get(API, timeout=60).json() if x["name"].startswith("sonia-")]
files = []
for n in sorted(names):
    p = os.path.join("aud", n)
    open(p, "wb").write(requests.get(RAW + n, timeout=120).content)
    files.append(p)
files += sorted(glob.glob("sonia/clips/*.mp4"))
m = WhisperModel("small", device="cpu", compute_type="int8")
out = []
for f in files:
    for vad in (False, True):
        segs, info = m.transcribe(f, language=None, word_timestamps=True, vad_filter=vad)
        segs = list(segs)
        words = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for s in segs for w in (s.words or [])]
        out.append({"file": os.path.basename(f), "vad": vad, "lang": info.language,
                    "lang_p": round(info.language_probability, 2),
                    "text": " ".join(w for _, _, w in words), "words": words})
        print(os.path.basename(f), vad, info.language, "|", out[-1]["text"])
os.makedirs("audit", exist_ok=True)
json.dump(out, open("audit/sonia-audit.json", "w"), ensure_ascii=False, indent=1)
