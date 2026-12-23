"""Studio recorder for the clipping PC (VM 141, Windows). Mochi 2026-12-07 chose the Roblox Studio look.

Loop: take the next job from branch studio/jobs, serve it to the Studio player, press Play, record the viewport with
ffmpeg gdigrab while the story plays in slow motion, cut it at the magenta/green markers, speed it back up to real
time, crop to portrait, upload it to branch studio/renders and start the finish job (captions, voice, QA, upload).

    python studio/record.py            # run from C:\\clips\\leonida-clips in the signed-in desktop session

Needs: Roblox Studio open on barry_world.rbxl with studio/player_server.lua (ServerScriptService) and
studio/player_client.lua (StarterPlayerScripts) added, HTTP requests allowed, the Studio window maximised;
ffmpeg and gh on PATH; pip install pywinauto.
"""
import base64
import http.server
import json
import os
import subprocess
import threading
import time

REPO = "mochimosh101/leonida-clips"
PORT = 8766
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "out", "studio")
REGION = os.environ.get("STUDIO_REGION", "")       # "x,y,w,h" of the 3D viewport on screen; empty = whole screen
# Sharper takes: switch the desktop to 1920x1200 only while recording (virtio-gpu has no portrait modes), then back to
# 1280x800 for Brave and Mochi. Studio stays maximised, so its viewport follows the screen.
SETRES = os.environ.get("STUDIO_SETRES", r"C:\clips\setres.ps1")
REGION_HI = os.environ.get("STUDIO_REGION_HI", "4,168,1912,910")


def setres(w, h):
    if SETRES and os.path.exists(SETRES):
        subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", SETRES, str(w), str(h)], check=False)
        time.sleep(4)
        return True
    return False
JOB = {"body": b""}


def gh(*args, data=None):
    return subprocess.run(["gh", "api", *args], input=data, capture_output=True, text=True, check=True).stdout


class Serve(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(JOB["body"])

    def log_message(self, *a):
        pass


def next_job(skip=()):
    try:
        items = json.loads(gh(f"repos/{REPO}/contents?ref=studio/jobs"))
    except subprocess.CalledProcessError:
        return None
    todo = sorted(i["name"] for i in items if i["name"].endswith(".json"))
    for name in todo:
        jid = name[:-5]
        if jid in skip:
            continue
        try:
            gh(f"repos/{REPO}/contents/{jid}.mp4?ref=studio/renders")
            continue                                   # already rendered
        except subprocess.CalledProcessError as e:
            if "404" not in (e.stderr or "") + (e.stdout or ""):
                continue                               # 2026-12-08: a transient API error re-recorded an old job
            return jid, gh(f"repos/{REPO}/contents/{name}?ref=studio/jobs", "-H", "Accept: application/vnd.github.raw")
    return None


def studio_key(keys):
    from pywinauto import Application
    app = Application(backend="uia").connect(title_re=".*Roblox Studio.*", timeout=20)
    w = app.top_window(); w.set_focus(); w.type_keys(keys)


def wait_for_end(rec, region, secs):
    """Stop the capture a second after the green end marker shows (or at the time limit)."""
    try:
        from PIL import ImageGrab
    except ImportError:
        rec.wait(); return
    x, y = (int(v) + 8 for v in region.split(",")[:2]) if region else (8, 8)
    t_end = time.time() + secs
    while rec.poll() is None and time.time() < t_end:
        try:
            r, g, b = ImageGrab.grab(bbox=(x, y, x + 1, y + 1)).getpixel((0, 0))[:3]
        except Exception:  # noqa: BLE001
            r = g = b = 0
        if g > 200 and r < 60 and b < 60:
            time.sleep(1.5)
            break
        time.sleep(0.5)
    if rec.poll() is None:
        rec.communicate(b"q", timeout=30)


def _green(region):
    """True while the green end marker is on screen (Studio still in Play at the end of a take)."""
    try:
        from PIL import ImageGrab
        x, y = (int(v) + 8 for v in region.split(",")[:2]) if region else (8, 8)
        r, g, b = ImageGrab.grab(bbox=(x, y, x + 1, y + 1)).getpixel((0, 0))[:3]
        return g > 200 and r < 60 and b < 60
    except Exception:  # noqa: BLE001
        return False


def stop_play(region, always=True):
    """Shift+F5 until the green end marker is gone. VM test 2026-12-23: one Stop keystroke was ignored and Studio
    sat in Play, so the next take saw green at once and failed with 'markers not found'."""
    for i in range(5):
        if i or always or _green(region):
            studio_key("+{F5}")
            time.sleep(3)
        if not _green(region):
            return
    print("stop_play: Studio still shows the end marker", flush=True)


def fit_studio():
    """2026-12-23 take 202612230710: after the switch to 1920x1200 Studio stayed at its old window size, so the capture
    area held half a viewport, a browser bar and the desktop wallpaper. Maximise Studio after every resolution change
    and park the mouse in a corner (it showed mid-frame)."""
    try:
        import ctypes
        from ctypes import wintypes
        from pywinauto import Application, mouse
        app = Application(backend="uia").connect(title_re=".*Roblox Studio.*", timeout=20)
        w = app.top_window()
        h, u, r = w.handle, ctypes.windll.user32, wintypes.RECT()
        # VM check 2026-12-23: after a resolution switch Studio still reports "maximised" but keeps its old size
        # (0,0,1280,752 on a 1920x1200 screen) and UIA restore/maximise did not resize it. The Win32 calls do.
        for _ in range(3):
            u.ShowWindow(h, 9); time.sleep(1); u.ShowWindow(h, 3); time.sleep(2)
            u.GetWindowRect(h, ctypes.byref(r))
            if r.right - r.left >= u.GetSystemMetrics(0):
                break
        w.set_focus(); time.sleep(1)
        print("studio window", r.left, r.top, r.right, r.bottom, flush=True)
        mouse.move(coords=(u.GetSystemMetrics(0) - 1, u.GetSystemMetrics(1) - 1))
    except Exception as e:  # noqa: BLE001
        print("fit_studio failed:", e, flush=True)


def record(jid, job):
    hi = setres(1920, 1200)
    fit_studio()
    try:
        return _record(jid, job, REGION_HI if hi else REGION)
    finally:
        if hi:
            setres(1280, 800)
            fit_studio()                            # same stale-size problem on the way back down


def _record(jid, job, region):
    os.makedirs(WORK, exist_ok=True)
    JOB["body"] = job.encode()
    j = json.loads(job)
    speed = j.get("speed", 1 / 3)
    # Upper bound only: Play can take ~60 s to start at 1920x1200 on the CPU. The take stops as soon as the green end
    # marker shows on screen.
    secs = j["total"] / speed * 1.5 + 240
    raw = os.path.join(WORK, f"{jid}-raw.mp4")
    grab = ["-f", "gdigrab", "-framerate", "30", "-draw_mouse", "0"]
    if region:
        x, y, w, h = region.split(",")
        grab += ["-offset_x", x, "-offset_y", y, "-video_size", f"{w}x{h}"]
    stop_play(region, always=False)                     # a lost Stop keystroke leaves Studio in Play at the green end marker
    rec = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *grab, "-i", "desktop", "-t", str(secs),
                            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", raw], stdin=subprocess.PIPE)
    time.sleep(1)
    studio_key("{F5}")                                  # Play
    wait_for_end(rec, region, secs)
    stop_play(region)                                   # Stop, checked
    # find the magenta start marker and the green end marker (tiny 4x4 frames, top-left pixel)
    tiny = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-vf", "scale=4:4,format=rgb24", "-f", "rawvideo", "-"],
                          capture_output=True).stdout
    last_mag, start, end = None, None, None
    for i in range(len(tiny) // 48):
        r, g, b = tiny[i * 48: i * 48 + 3]
        if r > 200 and b > 200 and g < 60:
            last_mag, start = i, None
        elif last_mag is not None and start is None:
            start = i
        elif start is not None and end is None and g > 200 and r < 60 and b < 60:
            end = i
    if start is None or end is None:
        raise RuntimeError(f"markers not found (start={start}, end={end})")
    out = os.path.join(WORK, f"{jid}.mp4")
    t0, t1 = start / 30, end / 30
    # speed back up to real time from the measured marker gap (keeps lip sync even if Studio ran slower than 1/3)
    factor = j["total"] / max(0.1, t1 - t0)
    print(f"take {t1 - t0:.1f} s for {j['total']:.1f} s of story (x{1 / factor:.2f})", flush=True)
    vf = f"trim={t0}:{t1},setpts=(PTS-STARTPTS)*{factor:.6f},fps=30,crop=ih*9/16:ih,scale=1080:1920:flags=lanczos"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "22", "-maxrate", "3M", "-bufsize", "6M", "-pix_fmt", "yuv420p", out], check=True)
    return out


def upload(jid, path, dry=False):
    meta = {"message": f"Studio render {jid}", "branch": "studio/renders",
            "content": base64.b64encode(open(path, "rb").read()).decode()}
    try:                                        # replacing an existing render needs its sha
        meta["sha"] = json.loads(gh(f"repos/{REPO}/contents/{jid}.mp4?ref=studio/renders"))["sha"]
    except (subprocess.CalledProcessError, KeyError, ValueError):
        pass
    body = json.dumps(meta)
    gh("-X", "PUT", f"repos/{REPO}/contents/{jid}.mp4", "--input", "-", data=body)
    if jid.endswith("-stills"):                 # framing check only (skits/studio_stills.py): no finish run
        return
    gh("-X", "POST", f"repos/{REPO}/actions/workflows/roblox-story-studio.yml/dispatches", "-f", "ref=main",
       "-f", f"inputs[job]={jid}", *(["-F", "inputs[dry_run]=true"] if dry else []))


MAX_TRIES = 3                                   # then leave the job; the scheduler falls back after 4 h


def main():
    tries = {}
    threading.Thread(target=http.server.HTTPServer(("127.0.0.1", PORT), Serve).serve_forever, daemon=True).start()
    while True:
        nj = next_job({j for j, n in tries.items() if n >= MAX_TRIES})
        if nj:
            jid, job = nj
            print("recording", jid, flush=True)
            try:
                upload(jid, record(jid, job), dry=bool(json.loads(job).get("dry_run")) if isinstance(job, str) else bool(job.get("dry_run")))
                print("uploaded", jid, flush=True)
            except Exception as e:  # noqa: BLE001
                tries[jid] = tries.get(jid, 0) + 1
                print("FAILED", jid, f"try {tries[jid]}/{MAX_TRIES}", e, flush=True)
        time.sleep(60)


if __name__ == "__main__":
    main()
