-- Our own obby pieces behind the LavaObby stage (course runs toward -z from x=272): truss bridge, jump pads,
-- ladder tower, spinner posts. Named Store5*, anchored, CanCollide off. Stage area (within 8 studs of 272,0) stays clear.
local o = workspace.LavaObby
for _, c in ipairs(o:GetChildren()) do if c.Name:sub(1, 6) == "Store5" then c:Destroy() end end
local C = Color3.fromRGB
local function P(class, tag, size, cf, color, mat, shape)
	local p = Instance.new(class); p.Name = "Store5" .. tag; p.Size = size; p.CFrame = cf; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.Anchored = true; p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = o; return p
end
local n = 0
-- truss bridge across the course at z=-34
for _, x in ipairs({258, 286}) do P("TrussPart", "BridgeTower", Vector3.new(2, 14, 2), CFrame.new(x, 8, -34), C(255, 200, 40)); n += 1 end
P("TrussPart", "BridgeSpan", Vector3.new(2, 26, 2), CFrame.new(272, 14, -34) * CFrame.Angles(0, 0, math.rad(90)), C(255, 200, 40)); n += 1
P("Part", "BridgeDeck", Vector3.new(26, 0.5, 4), CFrame.new(272, 12.6, -34), C(60, 170, 255)); n += 1
-- jump pads with glowing rings
for i, v in ipairs({Vector3.new(262, 2.3, -14), Vector3.new(283, 2.3, -17), Vector3.new(260, 2.3, -46), Vector3.new(285, 2.3, -64)}) do
	local col = ({C(80, 255, 120), C(255, 235, 60), C(255, 120, 220), C(90, 220, 255)})[i]
	P("Part", "JumpPadBase", Vector3.new(1.2, 6, 6), CFrame.new(v) * CFrame.Angles(0, 0, math.rad(90)), C(50, 50, 60), Enum.Material.Metal, Enum.PartType.Cylinder)
	local pad = P("Part", "JumpPad", Vector3.new(0.5, 4.6, 4.6), CFrame.new(v + Vector3.new(0, 0.75, 0)) * CFrame.Angles(0, 0, math.rad(90)), col, Enum.Material.Neon, Enum.PartType.Cylinder)
	local l = Instance.new("PointLight"); l.Range = 12; l.Brightness = 1.5; l.Color = col; l.Parent = pad
	n += 2
end
-- ladder tower with a platform and flag on the right, deeper in
P("TrussPart", "LadderTower", Vector3.new(2, 22, 2), CFrame.new(289, 12, -78), C(240, 240, 245)); n += 1
P("Part", "TowerTop", Vector3.new(8, 1, 8), CFrame.new(289, 23.5, -78), C(255, 90, 90)); n += 1
P("Part", "TowerPole", Vector3.new(0.3, 6, 0.3), CFrame.new(292.5, 27, -74.5), C(230, 230, 235), Enum.Material.Metal); n += 1
P("Part", "TowerFlag", Vector3.new(3, 1.8, 0.1), CFrame.new(290.9, 29, -74.5), C(255, 215, 0), Enum.Material.Fabric); n += 1
-- a second, lower tower on the left for balance
P("TrussPart", "LadderTowerL", Vector3.new(2, 14, 2), CFrame.new(255, 8, -66), C(240, 240, 245)); n += 1
P("Part", "TowerTopL", Vector3.new(7, 1, 7), CFrame.new(255, 15.5, -66), C(120, 230, 120)); n += 1
-- checkered arch near the finish
for i = 0, 5 do P("Part", "ArchBlock", Vector3.new(2, 2, 1), CFrame.new(261 + i * 4.4, 17, -92), (i % 2 == 0) and C(20, 20, 25) or C(245, 245, 245)); n += 1 end
for _, x in ipairs({260, 284}) do P("Part", "ArchPost", Vector3.new(1.2, 16, 1.2), CFrame.new(x, 9, -92), C(245, 245, 245)); n += 1 end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "OBBY_PIECES " .. n}) end)
