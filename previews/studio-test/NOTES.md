# Studio recording test (VM 141, no GPU, software rendering) — 2026-12-06

Scene: `assets/studio/barry_world.rbxl` (4 R15 rigs + Barry's shop, town, obby), signed in as Barry_Spawnpoint.

- **Lighting:** `Lighting.Technology` can't be read or set from the command bar ("lacking capability RobloxScript").
  The scriptable replacement worked: `Lighting.LightingStyle = Enum.LightingStyle.Realistic` (+ `PrioritizeLightingQuality = true`).
  Added Bloom (0.6 / 28 / 1.1), DepthOfField (focus 22, radius 14, far 0.35) and ColorCorrection (sat +0.2, contrast +0.12, warm tint). ClockTime 16.5.
- **Viewport fps:** 23.6 fps, measured over 5 s with a RenderStepped counter, viewport about 810x250 px (Output panel open).
  VM has 8 vCPUs and 8 GB RAM.
- **Capture:** ffmpeg `gdigrab` of the viewport region (808x512 at 30 fps requested, x264 ultrafast) while a RenderStepped script
  orbited the camera. Result: 10.0 s, about 181 unique frames, so about 18 fps effective while recording. Watchable but not smooth.
  The clip here is cropped to 808x400 because the expanded command bar covered the bottom of the region.
- **Offline frame stepping:** not timed. Each command-bar paste plus console screenshot round trip through my tooling takes about 8 to 10 s,
  so a 30 fps, 60 s Short would take hours that way. A faster offline route would be a plugin or script that steps the camera and
  calls a screenshot API inside Studio, or recording with gdigrab at a fixed slow-motion rate and speeding it up (animate at 1/3 speed, speed up 3x).
- **Not done:** largest portrait window (Studio's docked panels were left in place), Rig Builder rigs (reused the existing 4 rigs).

Files: `orbit.mp4`, `still-1.png`, `still-2.png`, `still-3.png`.
