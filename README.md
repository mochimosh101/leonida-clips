# Barry v2 (Studio design)

Built in `barry_world.rbxl` as `workspace.Avatars.Barry` on VM 141 (the previous Barry is kept as `ServerStorage.BarryOld`).

## Item list
No catalog items are used, so there is nothing to license and nothing was bought.

- Body: Roblox's default blocky R15 rig from `Players:CreateHumanoidModelFromDescription` with an empty description
  (classic proportions, BodyTypeScale 0, ProportionScale 0). Scripts scanned: none. Default face decal removed.
- Everything else is our own parts welded to the rig (`studio/barry_v2.lua`): green apron with straps, pocket and tie,
  yellow BARRY badge (SurfaceGui text), eyes, brows, open-smile mouth, cheeks, brown handlebar mustache, brown hair,
  green bowler hat with a yellow band, neon yellow "!" quest marker above the head.
- Colours: skin 255,213,178; shirt 232,236,242; pants 32,32,38; shoes 122,78,44; apron 46,168,88.

## Renders (`renders/`, 2048x2048)
Captured from the Studio viewport at 926 px and upscaled, because the VM screen tops out at 1920x1200.
- `portrait_<pose>_sky.png` and `_magenta.png` for wave, fist, cheer, plus `portrait_hat_tip_magenta.png`
  (magenta is flat 255,0,255 from an unlit SurfaceGui; bloom and depth of field off)
- `full_body_front.png`, `three_quarter.png`
- `contact_sheet.jpg` shows all of them.

## Notes for the video scripts
- The updated Studio builds this rig with no Motor6D joints (the joint list is empty), so poses here were made by
  rotating parts around the `...RigAttachment` points. Check how the player script animates him before recording.
- `studio/barry_booth.py <shot> <sky|magenta>` generates the Lua for each shot; `restore` puts everything back.
