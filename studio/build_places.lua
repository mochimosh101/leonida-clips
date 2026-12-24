-- More Spawn Point sets for Studio recording (Mochi 2026-12-07: "this studio, I want ours to be like this").
-- Our own parts only (no Toolbox). Paste into Studio's command bar after assets/studio/build_sets.lua.
local C = Color3.fromRGB
local function P(parent, name, size, cf, color, mat, extra)
	local p = Instance.new("Part")
	p.Name = name; p.Size = size; p.CFrame = cf; p.Anchored = true
	p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if extra then for k, v in pairs(extra) do p[k] = v end end
	p.Parent = parent
	return p
end
local function sign(part, face, text, fg, bg)
	local g = Instance.new("SurfaceGui"); g.Face = face; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 50; g.Parent = part
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundColor3 = bg
	t.TextColor3 = fg; t.Text = text; t.TextScaled = true; t.Font = Enum.Font.FredokaOne; t.Parent = g
end
local function room(name, ox, wall, floor, floorMat)
	local old = workspace:FindFirstChild(name); if old then old:Destroy() end
	local m = Instance.new("Model"); m.Name = name; m.Parent = workspace
	local O = Vector3.new(ox, 0, 0)
	local at = function(x, y, z) return CFrame.new(O + Vector3.new(x, y, z)) end
	P(m, "Floor", Vector3.new(44, 1, 34), at(0, 0.5, 0), floor, floorMat or Enum.Material.WoodPlanks)
	P(m, "BackWall", Vector3.new(44, 16, 1), at(0, 9, -15), wall, Enum.Material.Plaster)
	P(m, "LeftWall", Vector3.new(1, 16, 34), at(-22, 9, 0), wall, Enum.Material.Plaster)
	P(m, "RightWall", Vector3.new(1, 16, 34), at(22, 9, 0), wall, Enum.Material.Plaster)
	P(m, "Ceiling", Vector3.new(44, 1, 34), at(0, 17.5, 0), C(240, 240, 236))
	P(m, "Skirting", Vector3.new(44, 1, 0.4), at(0, 1.5, -14.4), C(255, 255, 255))
	local win = P(m, "Window", Vector3.new(8, 6, 0.3), at(-10, 9, -14.4), C(150, 205, 255), Enum.Material.Glass, {Transparency = 0.1})
	P(m, "WindowFrameH", Vector3.new(8.4, 0.3, 0.4), at(-10, 9, -14.2), C(250, 250, 250))
	P(m, "WindowFrameV", Vector3.new(0.3, 6.4, 0.4), at(-10, 9, -14.2), C(250, 250, 250))
	local lampPart = P(m, "CeilingLamp", Vector3.new(3, 0.5, 3), at(0, 17, -2), C(255, 240, 210), Enum.Material.Neon)
	local l = Instance.new("PointLight"); l.Range = 40; l.Brightness = 1.4; l.Color = C(255, 225, 180); l.Parent = lampPart
	return m, at
end

-- bedroom (x = 480)
local bed, at = room("Bedroom", 480, C(160, 200, 240), C(190, 150, 105))
P(bed, "BedFrame", Vector3.new(8, 2, 12), at(-15, 2, -8), C(120, 80, 50), Enum.Material.Wood)
P(bed, "Mattress", Vector3.new(7.6, 1, 11.6), at(-15, 3.5, -8), C(250, 250, 250), Enum.Material.Fabric)
P(bed, "Blanket", Vector3.new(7.8, 0.6, 7), at(-15, 4.1, -6), C(80, 120, 220), Enum.Material.Fabric)
P(bed, "Pillow", Vector3.new(5, 1, 2.4), at(-15, 4.4, -12.6), C(255, 255, 255), Enum.Material.Fabric)
P(bed, "Desk", Vector3.new(8, 0.5, 4), at(13, 4, -12.5), C(150, 110, 70), Enum.Material.Wood)
for _, x in ipairs({9.5, 16.5}) do P(bed, "DeskLeg", Vector3.new(0.5, 3.6, 3.6), at(x, 2, -12.5), C(130, 95, 60), Enum.Material.Wood) end
P(bed, "Monitor", Vector3.new(4, 2.6, 0.3), at(13, 5.8, -13.6), C(30, 30, 35), Enum.Material.Metal)
P(bed, "MonitorScreen", Vector3.new(3.6, 2.2, 0.1), at(13, 5.8, -13.4), C(90, 170, 255), Enum.Material.Neon)
P(bed, "Rug", Vector3.new(12, 0.1, 8), at(0, 1.05, -2), C(230, 120, 140), Enum.Material.Fabric, {Shape = Enum.PartType.Block})
local p1 = P(bed, "Poster1", Vector3.new(4, 5, 0.1), at(2, 10, -14.4), C(255, 90, 90)); sign(p1, Enum.NormalId.Front, "OBBY KING", C(255, 255, 255), C(255, 90, 90))
local p2 = P(bed, "Poster2", Vector3.new(4, 5, 0.1), at(7, 10, -14.4), C(60, 60, 140)); sign(p2, Enum.NormalId.Front, "LVL 999", C(255, 220, 70), C(60, 60, 140))
P(bed, "Bookshelf", Vector3.new(5, 10, 2), at(19, 6, -13), C(130, 90, 55), Enum.Material.Wood)
P(bed, "Box", Vector3.new(3, 3, 3), at(-19, 2.5, 6), C(200, 160, 110), Enum.Material.Cardboard)

-- classroom (x = 640)
local cls, at2 = room("Classroom", 640, C(245, 230, 190), C(170, 180, 190), Enum.Material.Concrete)
local board = P(cls, "Chalkboard", Vector3.new(24, 8, 0.3), at2(2, 10, -14.4), C(45, 95, 65))
sign(board, Enum.NormalId.Front, "FINAL EXAM TODAY", C(255, 255, 255), C(45, 95, 65))
local clock = P(cls, "WallClock", Vector3.new(0.3, 3, 3), at2(18, 13, -14.4) * CFrame.Angles(0, math.rad(90), 0), C(255, 255, 255), Enum.Material.SmoothPlastic, {Shape = Enum.PartType.Cylinder})
for row = 0, 1 do for k = -2, 2 do
	local x, z = k * 8, -9 + row * 0
	if row == 0 then
		P(cls, "Desk", Vector3.new(5, 0.4, 3), at2(x, 3.6, z), C(180, 140, 90), Enum.Material.Wood)
		P(cls, "DeskLegs", Vector3.new(4.6, 3.2, 2.6), at2(x, 1.8, z), C(90, 90, 100), Enum.Material.Metal, {Transparency = 0.6})
		P(cls, "Chair", Vector3.new(3, 0.4, 3), at2(x, 2.6, z - 3), C(60, 120, 200))
	end
end end
P(cls, "TeacherDesk", Vector3.new(9, 4, 4), at2(-15, 3, -10), C(140, 95, 60), Enum.Material.Wood)

-- home: living room + kitchen (x = 800)
local home, at3 = room("Home", 800, C(250, 220, 200), C(185, 140, 95))
for i = 0, 3 do P(home, "Counter", Vector3.new(4.4, 4, 4), at3(-19 + i * 4.5, 3, -12.5), C(240, 240, 240)) end
P(home, "CounterTop", Vector3.new(18.4, 0.4, 4.4), at3(-12.25, 5.2, -12.5), C(60, 60, 65), Enum.Material.Marble)
P(home, "Fridge", Vector3.new(4.5, 10, 4), at3(-4.5, 6, -12.5), C(220, 225, 230), Enum.Material.Metal)
P(home, "Sofa", Vector3.new(12, 3, 4), at3(12, 2.5, -11), C(90, 120, 170), Enum.Material.Fabric)
P(home, "SofaBack", Vector3.new(12, 3, 1.4), at3(12, 5, -12.6), C(80, 110, 160), Enum.Material.Fabric)
P(home, "TV", Vector3.new(8, 4.5, 0.4), at3(12, 9.5, -14.3), C(20, 20, 25))
P(home, "TVScreen", Vector3.new(7.4, 4, 0.1), at3(12, 9.5, -14.05), C(70, 140, 255), Enum.Material.Neon)
P(home, "CoffeeTable", Vector3.new(6, 1.5, 3), at3(12, 1.75, -5), C(140, 95, 60), Enum.Material.Wood)
local hs = P(home, "Sign", Vector3.new(5, 3, 0.1), at3(1, 10, -14.4), C(255, 245, 220)); sign(hs, Enum.NormalId.Front, "HOME SWEET HOME", C(190, 80, 60), C(255, 245, 220))

-- forest campsite (x = 960)
local old = workspace:FindFirstChild("Forest"); if old then old:Destroy() end
local forest = Instance.new("Model"); forest.Name = "Forest"; forest.Parent = workspace
local at4 = function(x, y, z) return CFrame.new(Vector3.new(960 + x, y, z)) end
P(forest, "Ground", Vector3.new(160, 1, 160), at4(0, 0.5, 0), C(90, 160, 70), Enum.Material.Grass)
P(forest, "Campfire", Vector3.new(3, 0.6, 3), at4(8, 1.3, -6), C(110, 75, 45), Enum.Material.Wood)
local fire = P(forest, "Fire", Vector3.new(1.6, 2, 1.6), at4(8, 2.4, -6), C(255, 140, 30), Enum.Material.Neon, {Shape = Enum.PartType.Ball})
Instance.new("Fire", fire).Size = 4
local fl = Instance.new("PointLight"); fl.Range = 24; fl.Color = C(255, 160, 80); fl.Brightness = 2; fl.Parent = fire
P(forest, "Log", Vector3.new(8, 2, 2), at4(14, 2, -9) * CFrame.Angles(0, math.rad(20), 0), C(120, 80, 50), Enum.Material.Wood)
P(forest, "Tent", Vector3.new(10, 7, 10), at4(-16, 4, -16) * CFrame.Angles(0, math.rad(35), 0), C(230, 120, 50), Enum.Material.Fabric, {Shape = Enum.PartType.Wedge})
for i = 0, 59 do
	local a = i * 2.39996; local r = 26 + (i % 7) * 8
	local x, z = math.cos(a) * r, math.sin(a) * r * 0.8 - 26
	if not (z > -10 and math.abs(x) < 22) then
		local s = 1 + (i % 4) * 0.25
		P(forest, "Trunk", Vector3.new(2 * s, 10 * s, 2 * s), at4(x, 1 + 5 * s, z), C(110, 75, 45), Enum.Material.Wood)
		P(forest, "Leaves", Vector3.new(9 * s, 9 * s, 9 * s), at4(x, 1 + 12 * s, z), C(50 + (i % 3) * 15, 130 + (i % 4) * 10, 60), Enum.Material.Grass, {Shape = Enum.PartType.Ball})
	end
end

-- castle courtyard (x = 1120)
old = workspace:FindFirstChild("Castle"); if old then old:Destroy() end
local castle = Instance.new("Model"); castle.Name = "Castle"; castle.Parent = workspace
local at5 = function(x, y, z) return CFrame.new(Vector3.new(1120 + x, y, z)) end
P(castle, "Yard", Vector3.new(160, 1, 120), at5(0, 0.5, 0), C(170, 160, 140), Enum.Material.Cobblestone)
P(castle, "BackWall", Vector3.new(90, 22, 6), at5(0, 12, -30), C(150, 150, 155), Enum.Material.Brick)
for x = -42, 42, 6 do P(castle, "Merlon", Vector3.new(3, 3, 6), at5(x, 24.5, -30), C(150, 150, 155), Enum.Material.Brick) end
P(castle, "Gate", Vector3.new(12, 14, 1), at5(0, 8, -26.8), C(110, 75, 45), Enum.Material.Wood)
for _, x in ipairs({-45, 45}) do
	P(castle, "Tower", Vector3.new(14, 34, 14), at5(x, 18, -30), C(140, 140, 148), Enum.Material.Brick)
	P(castle, "TowerRoof", Vector3.new(16, 10, 16), at5(x, 40, -30), C(160, 50, 60), Enum.Material.Slate, {Shape = Enum.PartType.Wedge})
end
for _, x in ipairs({-14, 14}) do
	local b = P(castle, "Banner", Vector3.new(5, 12, 0.3), at5(x, 14, -26.8), C(170, 30, 40), Enum.Material.Fabric)
end
game:GetService("Lighting").ClockTime = 14.5
print("BUILD_PLACES_OK")
