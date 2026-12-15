# Roblox Studio look (stories)

Mochi chose this on 2026-12-07: stories are acted out inside Roblox Studio with real Roblox avatars, lighting and
default animations, and recorded on the clipping PC (VM 141). Our captions, voices, sound and reviewer stay the same.
Recording in Studio is on-platform use, so real avatar bodies are fine here (unlike our own three.js renderer).

## Flow

1. `roblox-stories.yml` (scheduled) sees `story_renderer: studio` in `config.roblox.yaml` and dispatches
   `roblox-story-studio.yml` when no job is pending.
2. Prep: writes the next story part, voices it, and turns the beats into a Studio job (`skits/studio_job.py`).
   It pushes `<id>.json` (the job) and `<id>.tgz` (work folder + state) to branch `studio/jobs`.
3. VM 141: `studio/record.py` picks up the job, serves it on `http://127.0.0.1:8766/studio/job.json`, presses
   Play in Studio, records the viewport with ffmpeg while the story plays at 1/3 speed, cuts at the magenta/green
   marker frames, speeds it up 3x, crops to 1080x1920 and uploads `<id>.mp4` to branch `studio/renders`.
4. It dispatches `roblox-story-studio.yml` with `job=<id>`: the finish step adds captions, voice, effects and the
   end card, runs the 3-review check, and posts.
5. If a job sits on the VM for 4+ hours, the scheduler falls back to the regular renderer so a story still posts.

## One-time setup on VM 141

1. Open Roblox Studio (signed in as Barry_Spawnpoint) and open `assets/studio/barry_world.rbxl`.
2. In the command bar, run the contents of `assets/studio/build_sets.lua`, `assets/studio/build_avatars.lua`
   and `studio/build_places.lua` (shop, town, obby, bedroom, classroom, home, forest, castle; Barry, Kevin, Mia,
   Slayer in `workspace.Avatars`).
3. Add `studio/player_server.lua` as a Script in ServerScriptService and `studio/player_client.lua` as a
   LocalScript in StarterPlayer > StarterPlayerScripts.
4. Game Settings > Security: allow HTTP requests. Save the place.
5. Maximise the Studio window, hide the Explorer/Properties panels if they cover the viewport. If the viewport
   isn't the whole screen, set `STUDIO_REGION=x,y,w,h`.
6. `pip install pywinauto` (ffmpeg and gh are already installed and signed in).
7. Add a Task Scheduler task "SpawnPointStudio" that runs at log-on in the signed-in session (not "run whether
   user is logged on or not", which has no screen):
   `python C:\clips\leonida-clips\studio\record.py`
8. Test: dispatch `roblox-story-studio.yml` with `dry_run=true`. The preview lands on branch `previews/story-v2`.
9. Switch on: set `story_renderer: studio` in `config.roblox.yaml`.

## Notes

- Without the GPU, Studio runs at about 18-23 fps, which is why it plays at 1/3 speed and is sped up after.
  After the GPU passthrough it can play at real speed (`speed` in `skits/studio_job.py`).
- `Lighting.Technology` can't be set from the command bar; the player uses `LightingStyle.Realistic` plus
  bloom, depth of field and colour correction.
- Mochi watches the VM 141 screen: the recorder only opens Studio's own window and closes nothing else.
