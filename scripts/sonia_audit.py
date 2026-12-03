"""One-off audit: what does Whisper hear in every Sonia clip (speaking clips + idle/reaction clips)?"""
import glob, json, os, subprocess, traceback
os.makedirs("aud", exist_ok=True)
os.makedirs("audit", exist_ok=True)
out = []
try:
    from faster_whisper import WhisperModel
    subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "claude/project-thread-c75y3q"], check=True)
    names = subprocess.run(["git", "ls-tree", "--name-only", "FETCH_HEAD", "ricotrader/clips/"],
                           capture_output=True, text=True).stdout.split()
    files = []
    for n in sorted(x for x in names if "/sonia-" in x):
        p = os.path.join("aud", os.path.basename(n))
        open(p, "wb").write(subprocess.run(["git", "show", "FETCH_HEAD:" + n], capture_output=True).stdout)
        files.append(p)
    files += sorted(glob.glob("sonia/clips/*.mp4"))
    m = WhisperModel("small", device="cpu", compute_type="int8")
    for f in files:
        for vad in (False, True):
            try:
                segs, info = m.transcribe(f, language=None, word_timestamps=True, vad_filter=vad)
                words = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for s in segs for w in (s.words or [])]
                out.append({"file": os.path.basename(f), "vad": vad, "lang": info.language,
                            "lang_p": round(info.language_probability, 2),
                            "text": " ".join(w for _, _, w in words), "words": words})
            except Exception as e:
                out.append({"file": os.path.basename(f), "vad": vad, "error": repr(e)})
except Exception:
    out.append({"fatal": traceback.format_exc()})
json.dump(out, open("audit/sonia-audit.json", "w"), ensure_ascii=False, indent=1)
