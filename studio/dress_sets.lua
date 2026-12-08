-- Dress every set with scanned Creator Store models (ServerStorage.StoreModels) plus a few parts of our own.
-- Everything new is named Store3*, anchored, CanCollide off. Safe to re-run: it removes its own earlier pieces first.
local lib = game:GetService("ServerStorage"):WaitForChild("StoreModels")
local C = Color3.fromRGB
local W = workspace
local Y = {Tent1 = 35, Tent2 = -30, Wardrobe = 90, Sofa = 0, Table = 90, Stove = 0, Mailbox = 0, Fence = 0, Car = 0, TVStand = 0}
local function wipe(set) for _, c in ipairs(set:GetChildren()) do if c.Name:sub(1, 6) == "Store3" then c:Destroy() end end end
local function finish(m)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then d.Anchored = true; d.CanCollide = false end
		if d:IsA("LuaSourceContainer") then d:Destroy() end
	end
end
local function put(parent, src, basePos, height, yaw, tag)
	if typeof(src) == "string" then src = lib:FindFirstChild(src) end
	if not src then return end
	local m
	if src:IsA("Model") then m = src:Clone() else m = Instance.new("Model"); src:Clone().Parent = m end
	m.Name = "Store3" .. tag
	m:ScaleTo(height / math.max(0.05, m:GetExtentsSize().Y))
	m.Parent = parent
	m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw or 0), 0))
	local cf, sz = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + (basePos - (cf.Position - Vector3.new(0, sz.Y / 2, 0))))
	finish(m)
	return m
end
local function part(parent, tag, size, cf, color, mat, shape)
	local p = Instance.new("Part"); p.Name = "Store3" .. tag; p.Size = size; p.CFrame = cf; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.Anchored = true; p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = parent; return p
end
local function light(p, range, bright, color) local l = Instance.new("PointLight"); l.Range = range; l.Brightness = bright; l.Color = color; l.Parent = p; return l end
local function glow(m, range, bright, color) if m then light(m:FindFirstChildWhichIsA("BasePart", true), range, bright, color) end end
local function poster(parent, tag, text, pos, size, bg, fg)
	local p = part(parent, tag, Vector3.new(size.X, size.Y, 0.1), CFrame.new(pos), bg)
	local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Back; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 50; g.Parent = p
	local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundColor3 = bg; t.TextColor3 = fg; t.Text = text; t.TextScaled = true; t.Font = Enum.Font.FredokaOne; t.Parent = g
end
local warm = C(255, 214, 150)

-- 1) Barry's shop (origin 0, camera on +z)
local shop = W:FindFirstChild("BarryShop")
if shop then
	wipe(shop)
	put(shop, "Crate", Vector3.new(-16, 1, 6.5), 3.2, 12, "Crate"); put(shop, "Crate", Vector3.new(-12.6, 1, 8.5), 2.5, -20, "Crate"); put(shop, "Crate", Vector3.new(-16, 4.2, 6.5), 2.2, 30, "Crate")
	put(shop, "Barrel", Vector3.new(16, 1, 7), 3.6, 0, "Barrel"); put(shop, "Barrel", Vector3.new(13, 1, 9.5), 3, 0, "Barrel")
	put(shop, "FlowerPot", Vector3.new(-6.3, 5.4, -2), 1.7, 0, "CounterPlant")
	glow(put(shop, "Lantern", Vector3.new(7.3, 5.4, -1.2), 1.5, 0, "CounterLantern"), 10, 1.5, warm)
	local neon = part(shop, "NeonOpen", Vector3.new(6, 2, 0.2), CFrame.new(-13, 12.5, -14.3), C(30, 30, 35))
	poster(shop, "NeonOpenText", "OPEN", Vector3.new(-13, 12.5, -14.15), Vector3.new(5.6, 1.7, 0), C(30, 30, 35), C(80, 255, 170))
	light(neon, 12, 1.2, C(80, 255, 170))
end

-- 2) Town street (origin 160, stage at x=170 z=15, camera on the road side looking +z)
local town = W:FindFirstChild("TownStreet")
if town then
	wipe(town)
	for _, w in ipairs(town:GetChildren()) do
		if w:IsA("BasePart") and w.Name:sub(-6) == "Window" then w.Material = Enum.Material.Neon; w.Color = warm; w.Transparency = 0 end
	end
	put(town, "Fence", Vector3.new(151.5, 1, 23), 3, Y.Fence, "Fence"); put(town, "Fence", Vector3.new(188.8, 1, 23), 3, Y.Fence, "Fence")
	put(town, "Fence", Vector3.new(131, 1, 23), 3, Y.Fence, "Fence"); put(town, "Fence", Vector3.new(208, 1, 23), 3, Y.Fence, "Fence")
	put(town, "Mailbox", Vector3.new(159.5, 1, 19.6), 3.3, Y.Mailbox, "Mailbox")
	put(town, "Hydrant", Vector3.new(184, 1.6, 13.2), 2.6, 0, "Hydrant")
	put(town, "TrashCan", Vector3.new(155, 1, 19.8), 3, 0, "TrashCan")
	put(town, "FlowerPot", Vector3.new(165, 1, 20.2), 2.2, 0, "DoorPot"); put(town, "FlowerPot", Vector3.new(175, 1, 20.2), 2.2, 0, "DoorPot")
	local cars = lib:FindFirstChild("Cars")
	if cars then
		local list = {}
		for _, c in ipairs(cars:GetDescendants()) do if (c:IsA("Model") or c:IsA("MeshPart")) and c.Parent and (c.Parent == cars or c.Parent.Parent == cars) and (c:IsA("MeshPart") or #c:GetDescendants() > 0) then table.insert(list, c) end end
		if #list > 0 then
			put(town, list[1], Vector3.new(199, 1.2, 5.5), 4.6, Y.Car, "Car")
			put(town, list[math.min(#list, 2)], Vector3.new(138, 1.2, 5.5), 4.6, Y.Car, "Car")
		end
	end
	for i = 0, 9 do   -- string lights across the shop front
		local x = 161.5 + i * 1.9
		local b = part(town, "StringLight", Vector3.new(0.5, 0.5, 0.5), CFrame.new(x, 12.6 - math.sin(i / 9 * math.pi) * 0.9, 20.4), ({C(255, 90, 90), C(255, 220, 90), C(90, 220, 255), C(140, 255, 140)})[i % 4 + 1], Enum.Material.Neon, Enum.PartType.Ball)
		if i % 3 == 0 then light(b, 7, 0.8, b.Color) end
	end
end

-- 3) Forest camp (origin 960, camera on +z)
local forest = W:FindFirstChild("Forest")
if forest then
	wipe(forest)
	local old = forest:FindFirstChild("Tent"); if old then old:Destroy() end
	put(forest, "Tent", Vector3.new(944, 1, -17), 8, Y.Tent1, "Tent"); put(forest, "Tent", Vector3.new(979, 1, -19), 7, Y.Tent2, "Tent")
	put(forest, "Log", Vector3.new(963, 1, -9.5), 1.8, 0, "Stump"); put(forest, "Log", Vector3.new(973, 1, -11), 1.8, 0, "Stump")
	glow(put(forest, "Lantern", Vector3.new(960.5, 1, -12), 1.9, 0, "Lantern"), 14, 1.8, warm)
	glow(put(forest, "Lantern", Vector3.new(948.5, 1, -11), 1.6, 0, "Lantern"), 10, 1.4, warm)
	for i = 0, 15 do   -- fireflies
		local a = i * 2.4
		local f = part(forest, "Firefly", Vector3.new(0.25, 0.25, 0.25), CFrame.new(962 + math.cos(a) * (8 + i), 3 + (i % 5) * 1.3, -14 + math.sin(a) * 7), C(220, 255, 120), Enum.Material.Neon, Enum.PartType.Ball)
		light(f, 5, 1, C(220, 255, 120))
	end
	for i = 0, 11 do   -- dense treeline at the back
		put(forest, "PineTree", Vector3.new(922 + i * 7, 1, -36 - (i % 3) * 4), 26 + (i % 4) * 4, i * 47, "BackPine")
	end
end

-- 4) Lava obby (stage 272, course runs toward -z)
local obby = W:FindFirstChild("LavaObby")
if obby then
	wipe(obby)
	local flagCols = {C(60, 200, 90), C(255, 210, 60), C(90, 170, 255)}
	for k, z in ipairs({-22, -52, -82}) do
		for _, x in ipairs({262, 282}) do
			part(obby, "FlagPole", Vector3.new(0.35, 9, 0.35), CFrame.new(x, 5.5, z), C(230, 230, 235), Enum.Material.Metal)
			part(obby, "Flag", Vector3.new(3, 1.8, 0.1), CFrame.new(x + (x < 272 and 1.6 or -1.6), 9, z), flagCols[k], Enum.Material.Fabric)
			part(obby, "FlagBase", Vector3.new(3, 1.2, 3), CFrame.new(x, 1.3, z), C(70, 60, 60), Enum.Material.Basalt)
		end
	end
	for _, z in ipairs({-15, -45, -75, -100}) do
		local g = part(obby, "LavaGlow", Vector3.new(1, 1, 1), CFrame.new(272, 2.5, z), C(255, 120, 40)); g.Transparency = 1
		light(g, 46, 2.2, C(255, 120, 40))
	end
	local bar = obby:FindFirstChild("KillBrickBeam")
	if bar and not bar:FindFirstChild("Store3Spin") then
		local s = Instance.new("Script"); s.Name = "Store3Spin"
		s.Source = "-- our own: spins the red bar during Play\nlocal p = script.Parent\ngame:GetService('RunService').Heartbeat:Connect(function(dt) p.CFrame = p.CFrame * CFrame.Angles(0, dt * 1.6, 0) end)\n"
		s.Parent = bar
	end
end

-- 5) Bedroom (480)
local bed = W:FindFirstChild("Bedroom")
if bed then
	wipe(bed)
	put(bed, "Wardrobe", Vector3.new(500.2, 1, -5.5), 9.5, Y.Wardrobe, "Wardrobe")
	put(bed, "Nightstand", Vector3.new(471, 1, -13), 2.6, 0, "Nightstand")
	glow(put(bed, "DeskLamp", Vector3.new(496.5, 4.25, -12.6), 1.9, 0, "DeskLamp"), 10, 1.4, warm)
	put(bed, "FlowerPot", Vector3.new(461, 1, -13), 3, 0, "Plant")
	put(bed, "Crate", Vector3.new(461.5, 1, 8), 2.6, 15, "ToyBox")
end
-- Classroom (640)
local cls = W:FindFirstChild("Classroom")
if cls then
	wipe(cls)
	put(cls, "Globe", Vector3.new(625, 5, -10), 2.3, 0, "Globe")
	put(cls, "FlowerPot", Vector3.new(659.5, 1, -12.5), 3.2, 0, "Plant")
	put(cls, "TrashCan", Vector3.new(621, 1, -4), 2.6, 0, "Bin")
	poster(cls, "PosterA", "READ MORE BOOKS", Vector3.new(622.5, 9.5, -14.3), Vector3.new(4, 5, 0), C(255, 200, 70), C(60, 40, 20))
	poster(cls, "PosterB", "2 + 2 = 4", Vector3.new(658.5, 8, -14.3), Vector3.new(4, 3, 0), C(90, 170, 255), C(255, 255, 255))
	poster(cls, "PosterC", "NO RUNNING", Vector3.new(658.5, 4.5, -14.3), Vector3.new(4, 2.4, 0), C(240, 80, 80), C(255, 255, 255))
end
-- Home (800)
local home = W:FindFirstChild("Home")
if home then
	wipe(home)
	put(home, "DiningTable", Vector3.new(797, 1, -6.5), 3.6, Y.Table, "DiningTable")
	put(home, "Stove", Vector3.new(801.6, 1, -12.6), 4.2, Y.Stove, "Stove")
	put(home, "FlowerPot", Vector3.new(812, 2.5, -5), 1.7, 0, "TablePlant")
	put(home, "FlowerPot", Vector3.new(820, 1, -12.5), 3.2, 0, "Plant")
	put(home, "Rug", Vector3.new(811, 1, -5), 0.22, 0, "Rug")
	glow(put(home, "Lantern", Vector3.new(786, 5.4, -12.5), 1.4, 0, "CounterLantern"), 9, 1.2, warm)
end
-- Castle (1120)
local castle = W:FindFirstChild("Castle")
if castle then
	wipe(castle)
	put(castle, "Barrel", Vector3.new(1104, 1, -24.5), 4.2, 0, "Barrel"); put(castle, "Barrel", Vector3.new(1108, 1, -25.5), 3.5, 0, "Barrel")
	put(castle, "Crate", Vector3.new(1134, 1, -25), 3.8, 10, "Crate"); put(castle, "Crate", Vector3.new(1137.5, 1, -23), 2.9, -25, "Crate"); put(castle, "Crate", Vector3.new(1134, 4.8, -25), 2.4, 40, "Crate")
	for _, x in ipairs({-20, 20}) do
		glow(put(castle, "WallTorch", Vector3.new(1120 + x, 8, -26.2), 3.5, 0, "Torch"), 18, 1.6, C(255, 170, 90))
	end
	for _, x in ipairs({-30, -22, 22, 30}) do put(castle, "Fence", Vector3.new(1120 + x, 1, -18), 3, 0, "Fence") end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/dress.txt", Method = "PUT", Body = "DRESS_OK"}) end)
print("DRESS_OK")
