workspace.Baseplate.Color = Color3.fromRGB(91,93,105)
-- Barry's sets, built from our own parts only (no Toolbox). Each set is a Model in Workspace.
local function P(parent, name, size, cf, color, mat, extra)
	local p = Instance.new("Part")
	p.Name = name; p.Size = size; p.CFrame = cf; p.Anchored = true
	p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if extra then for k, v in pairs(extra) do p[k] = v end end
	p.Parent = parent
	return p
end
local function sign(part, face, text, fg, bg, font)
	local g = Instance.new("SurfaceGui"); g.Face = face; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 50; g.Parent = part
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundColor3 = bg
	t.TextColor3 = fg; t.Text = text; t.TextScaled = true; t.Font = font or Enum.Font.FredokaOne; t.Parent = g
	return g
end
local C = Color3.fromRGB
for _, n in ipairs({"BarryShop", "TownStreet", "LavaObby"}) do
	local old = workspace:FindFirstChild(n); if old then old:Destroy() end
end

---------------------------------------------------------------- 1) Barry's shop interior
local shop = Instance.new("Model"); shop.Name = "BarryShop"; shop.Parent = workspace
local O = Vector3.new(0, 0, 0)
local function at(x, y, z) return CFrame.new(O + Vector3.new(x, y, z)) end
P(shop, "Floor", Vector3.new(40, 1, 30), at(0, 0.5, 0), C(150, 105, 70), Enum.Material.WoodPlanks)
P(shop, "BackWall", Vector3.new(40, 16, 1), at(0, 9, -15), C(240, 220, 180), Enum.Material.Plaster)
P(shop, "LeftWall", Vector3.new(1, 16, 30), at(-20, 9, 0), C(240, 220, 180), Enum.Material.Plaster)
P(shop, "RightWall", Vector3.new(1, 16, 30), at(20, 9, 0), C(240, 220, 180), Enum.Material.Plaster)
P(shop, "Ceiling", Vector3.new(40, 1, 30), at(0, 17.5, 0), C(230, 230, 225), Enum.Material.SmoothPlastic)
P(shop, "Trim", Vector3.new(40, 1.2, 1.2), at(0, 2, -14.4), C(110, 70, 40), Enum.Material.Wood)
-- counter
P(shop, "Counter", Vector3.new(16, 4, 3), at(0, 3, -2), C(120, 75, 45), Enum.Material.Wood)
P(shop, "CounterTop", Vector3.new(16.6, 0.4, 3.6), at(0, 5.2, -2), C(70, 70, 75), Enum.Material.Marble)
local reg = P(shop, "Register", Vector3.new(2, 1.4, 1.6), at(5, 6.1, -2), C(40, 40, 45), Enum.Material.Metal)
local scr = P(shop, "RegisterScreen", Vector3.new(1.6, 0.9, 0.1), at(5, 7.1, -1.6) * CFrame.Angles(math.rad(-20), 0, 0), C(20, 200, 120), Enum.Material.Neon)
-- shelves with items on the back and side walls
local itemColors = {C(230, 60, 60), C(60, 160, 230), C(250, 200, 50), C(120, 210, 90), C(190, 90, 220), C(250, 140, 40)}
local function shelfUnit(x, z, rotY, label)
	local base = CFrame.new(O + Vector3.new(x, 0, z)) * CFrame.Angles(0, math.rad(rotY), 0)
	P(shop, label .. "Frame", Vector3.new(10, 12, 2.5), base * CFrame.new(0, 7, 0), C(100, 65, 40), Enum.Material.Wood, {Transparency = 0})
	for i = 0, 3 do
		local y = 2.2 + i * 2.8
		P(shop, label .. "Shelf" .. i, Vector3.new(9.6, 0.3, 2.8), base * CFrame.new(0, y, 0.5), C(140, 95, 60), Enum.Material.Wood)
		for j = -3, 3 do
			local c = itemColors[((i * 7 + j) % #itemColors) + 1]
			if (i + j) % 3 == 0 then
				P(shop, label .. "Potion", Vector3.new(0.8, 1.4, 0.8), base * CFrame.new(j * 1.3, y + 0.85, 0.8), c, Enum.Material.Glass, {Shape = Enum.PartType.Cylinder, Transparency = 0.25, Size = Vector3.new(1.4, 0.8, 0.8)}).CFrame = base * CFrame.new(j * 1.3, y + 0.85, 0.8) * CFrame.Angles(0, 0, math.rad(90))
			else
				P(shop, label .. "Box", Vector3.new(1, 1, 1), base * CFrame.new(j * 1.3, y + 0.65, 0.8), c, Enum.Material.SmoothPlastic)
			end
		end
	end
end
shelfUnit(-12, -13.2, 0, "BackShelfL")
shelfUnit(12, -13.2, 0, "BackShelfR")
shelfUnit(-18.6, 3, 90, "SideShelf")
-- big sign over the counter
local sgn = P(shop, "SignBoard", Vector3.new(18, 3.5, 0.5), at(0, 13.5, -14.3), C(255, 210, 60), Enum.Material.SmoothPlastic)
sign(sgn, Enum.NormalId.Front, "BARRY'S SHOP", C(120, 40, 10), C(255, 210, 60))
-- price tags + welcome mat + lamps
local tag = P(shop, "SaleSign", Vector3.new(4, 2, 0.2), at(-5, 6.5, -0.4), C(255, 255, 255))
sign(tag, Enum.NormalId.Front, "SALE! 50 R$", C(220, 30, 30), C(255, 255, 255))
P(shop, "WelcomeMat", Vector3.new(8, 0.1, 4), at(0, 1.05, 11), C(170, 40, 40), Enum.Material.Fabric)
for _, x in ipairs({-10, 10}) do
	P(shop, "LampCord", Vector3.new(0.2, 3, 0.2), at(x, 15.5, -2), C(30, 30, 30), Enum.Material.Metal)
	local bulb = P(shop, "LampBulb", Vector3.new(1.4, 1.4, 1.4), at(x, 13.6, -2), C(255, 230, 170), Enum.Material.Neon, {Shape = Enum.PartType.Ball})
	local l = Instance.new("PointLight"); l.Range = 22; l.Brightness = 1.6; l.Color = C(255, 220, 170); l.Parent = bulb
end
shop.PrimaryPart = shop.Floor

---------------------------------------------------------------- 2) town street with spawn pad and trees
local town = Instance.new("Model"); town.Name = "TownStreet"; town.Parent = workspace
O = Vector3.new(160, 0, 0)
P(town, "Grass", Vector3.new(120, 1, 90), at(0, 0.5, 0), C(90, 170, 70), Enum.Material.Grass)
P(town, "Road", Vector3.new(120, 0.2, 18), at(0, 1.1, 0), C(55, 55, 60), Enum.Material.Asphalt)
for x = -54, 54, 12 do P(town, "LaneLine", Vector3.new(6, 0.05, 0.6), at(x, 1.25, 0), C(250, 220, 60), Enum.Material.SmoothPlastic) end
for _, z in ipairs({-11.5, 11.5}) do P(town, "Sidewalk", Vector3.new(120, 0.6, 5), at(0, 1.3, z), C(190, 190, 185), Enum.Material.Concrete) end
local spawnPad = Instance.new("SpawnLocation"); spawnPad.Name = "SpawnPad"; spawnPad.Size = Vector3.new(10, 1, 10)
spawnPad.CFrame = at(-40, 1.6, 22); spawnPad.Anchored = true; spawnPad.Color = C(80, 200, 255); spawnPad.Material = Enum.Material.Neon
spawnPad.Duration = 0; spawnPad.Parent = town
local function house(x, z, w, h, wall, roof, name)
	P(town, name .. "Walls", Vector3.new(w, h, 14), at(x, 1 + h / 2, z), wall, Enum.Material.Brick)
	local r = P(town, name .. "Roof", Vector3.new(w + 2, 4, 16), at(x, 1 + h + 2, z), roof, Enum.Material.Slate)
	local door = P(town, name .. "Door", Vector3.new(3, 6, 0.4), at(x, 4, z + (z > 0 and -7.1 or 7.1)), C(90, 55, 30), Enum.Material.Wood)
	for _, dx in ipairs({-w / 4 - 1, w / 4 + 1}) do
		P(town, name .. "Window", Vector3.new(3, 3, 0.3), at(x + dx, h - 1, z + (z > 0 and -7.1 or 7.1)), C(170, 220, 255), Enum.Material.Glass, {Transparency = 0.2})
	end
end
house(-15, 28, 16, 12, C(200, 90, 70), C(70, 50, 60), "HouseA")
house(10, 28, 18, 14, C(240, 200, 120), C(150, 40, 40), "BarryShopFront")
house(35, 28, 14, 11, C(120, 160, 210), C(60, 60, 80), "HouseB")
house(-20, -28, 18, 13, C(230, 230, 230), C(40, 90, 60), "HouseC")
house(15, -28, 16, 12, C(180, 140, 200), C(70, 50, 90), "HouseD")
local front = P(town, "ShopSign", Vector3.new(14, 3, 0.5), at(10, 13, 20.6), C(255, 210, 60))
sign(front, Enum.NormalId.Front, "BARRY'S SHOP", C(120, 40, 10), C(255, 210, 60))
local function tree(x, z, s)
	P(town, "Trunk", Vector3.new(1.6 * s, 6 * s, 1.6 * s), at(x, 1 + 3 * s, z), C(110, 75, 45), Enum.Material.Wood)
	P(town, "Leaves", Vector3.new(7 * s, 7 * s, 7 * s), at(x, 1 + 7.5 * s, z), C(60, 150, 60), Enum.Material.Grass, {Shape = Enum.PartType.Ball})
	P(town, "Leaves2", Vector3.new(5 * s, 5 * s, 5 * s), at(x + 1.5 * s, 1 + 9.5 * s, z - 1 * s), C(80, 170, 70), Enum.Material.Grass, {Shape = Enum.PartType.Ball})
end
for _, t in ipairs({{-52, 20, 1}, {-30, 40, 1.2}, {25, 40, 0.9}, {50, 18, 1.1}, {-50, -20, 1}, {0, -40, 1.3}, {45, -22, 1}, {-5, 18, 0.7}}) do tree(t[1], t[2], t[3]) end
for x = -50, 50, 20 do
	P(town, "LampPost", Vector3.new(0.5, 9, 0.5), at(x, 6, 13.5), C(40, 40, 45), Enum.Material.Metal)
	local lb = P(town, "LampHead", Vector3.new(1.4, 1, 1.4), at(x, 10.8, 13.5), C(255, 240, 200), Enum.Material.Neon)
	local pl = Instance.new("PointLight"); pl.Range = 18; pl.Parent = lb
end
local cloudCol = C(250, 250, 255)
town.PrimaryPart = town.Grass

---------------------------------------------------------------- 3) lava obby
local obby = Instance.new("Model"); obby.Name = "LavaObby"; obby.Parent = workspace
O = Vector3.new(320, 0, 0)
local lava = P(obby, "Lava", Vector3.new(110, 1, 40), at(0, 0.5, 0), C(255, 80, 10), Enum.Material.Neon)
local lavaLight = Instance.new("PointLight"); lavaLight.Range = 40; lavaLight.Color = C(255, 120, 40); lavaLight.Parent = lava
P(obby, "StartPlatform", Vector3.new(12, 2, 12), at(-48, 3, 0), C(120, 120, 130), Enum.Material.Slate)
P(obby, "FinishPlatform", Vector3.new(12, 2, 12), at(48, 9, 0), C(255, 215, 0), Enum.Material.SmoothPlastic)
local fin = P(obby, "FinishSign", Vector3.new(8, 3, 0.4), at(48, 14, -5.5), C(30, 30, 30))
sign(fin, Enum.NormalId.Front, "FINISH!", C(255, 215, 0), C(30, 30, 30))
local stepCols = {C(255, 255, 255), C(90, 200, 255), C(120, 230, 120), C(255, 120, 200)}
for i = 1, 9 do
	local x = -38 + (i - 1) * 9.5
	local y = 3 + i * 0.6
	local z = (i % 2 == 0) and 4 or -4
	local sz = (i % 3 == 0) and Vector3.new(3, 1, 3) or Vector3.new(5, 1, 5)
	P(obby, "Step" .. i, sz, at(x, y, z), stepCols[(i % #stepCols) + 1], Enum.Material.SmoothPlastic)
end
P(obby, "KillBrickBeam", Vector3.new(1, 1, 14), at(10, 9, 0), C(255, 30, 30), Enum.Material.Neon)
for _, x in ipairs({-55, 55}) do for _, z in ipairs({-20, 20}) do
	P(obby, "Rock", Vector3.new(8, 10, 8), at(x, 5, z), C(60, 50, 50), Enum.Material.Basalt)
end end
obby.PrimaryPart = obby.Lava

game:GetService("Lighting").ClockTime = 14.5
print("BUILD_SETS_OK", #shop:GetDescendants(), #town:GetDescendants(), #obby:GetDescendants())
