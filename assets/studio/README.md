# Roblox Studio assets (Spawn Point)

Built in Roblox Studio on the homelab VM, signed in as Barry_Spawnpoint (2026-12-06). Everything is made from our
own parts plus Roblox's default R15 body. No Toolbox models were used.

| Folder | What |
|---|---|
| `barry_shop/` | Barry's shop interior: counter, register, 3 shelf units with items, "BARRY'S SHOP" sign, sale sign, lamps, welcome mat |
| `town_street/` | Town street: road with lane lines, sidewalks, 5 houses (one is Barry's shop front), trees, lamp posts, blue spawn pad |
| `lava_obby/` | Lava obby: lava floor, start and gold finish platforms, 9 jump steps, a red kill beam, rocks |
| `barry/` | Barry, R15: green apron, glasses, mustache, hair |
| `kevin/` | Kevin, R15: classic noob (yellow head and arms, blue torso, green legs) |
| `mia/` | Mia, R15: pink trader with a bow, hair and a pink bag |
| `slayer/` | Slayer, R15: black hoodie tryhard with hood, red visor, headphones, logo |

Each folder holds `<name>.obj` + `.mtl` + PNG textures, from Studio's "Export as .obj".
`barry_world.rbxl` is the whole Studio place. `build_sets.lua` and `build_avatars.lua` rebuild everything when pasted
into Studio's command bar.
