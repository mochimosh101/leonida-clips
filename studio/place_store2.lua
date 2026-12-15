-- Second batch of Creator Store props: bed, bookshelves, school desks, throne, wall torches, park bench.
local lib = game:GetService("ServerStorage"):WaitForChild("StoreModels")
local YAW = {Bed = 90, ShelfBedroom = 90, Desk = 0, ShelfHome = 180, Throne = 0, Torch = 0, Bench = 90}
local function put(parent, modelName, basePos, height, yaw, tag)
	local src = lib:FindFirstChild(modelName); if not src then return end
	local m = src:Clone(); m.Name = tag
	m:ScaleTo(height / m:GetExtentsSize().Y)
	m.Parent = parent
	m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw or 0), 0))
	local cf, sz = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + (basePos - (cf.Position - Vector3.new(0, sz.Y / 2, 0))))
	return m
end
local function clear(set, names) for _, c in ipairs(set:GetChildren()) do if names[c.Name] then c:Destroy() end end end
local function wipe(set, prefix) for _, c in ipairs(set:GetChildren()) do if c.Name:sub(1, #prefix) == prefix then c:Destroy() end end end
local W = workspace
local bed = W:FindFirstChild("Bedroom")
if bed then
	wipe(bed, "Store2"); clear(bed, {BedFrame = true, Mattress = true, Blanket = true, Pillow = true, Bookshelf = true})
	put(bed, "Bed", Vector3.new(480 - 15, 1, -8.5), 5, YAW.Bed, "Store2Bed")
	put(bed, "Bookshelf", Vector3.new(480 + 18.5, 1, -13.6), 10, YAW.ShelfBedroom, "Store2Bookshelf")
end
local cls = W:FindFirstChild("Classroom")
if cls then
	wipe(cls, "Store2"); clear(cls, {Desk = true, DeskLegs = true, Chair = true})
	for _, z in ipairs({-6, -11}) do for _, x in ipairs({-8, 0, 8}) do
		put(cls, "SchoolDesk", Vector3.new(640 + x, 1, z), 3.8, YAW.Desk, "Store2Desk")
	end end
end
local home = W:FindFirstChild("Home")
if home then
	wipe(home, "Store2")
	put(home, "Bookshelf", Vector3.new(800 + 20.6, 1, -3), 10, YAW.ShelfHome, "Store2Bookshelf")
end
local castle = W:FindFirstChild("Castle")
if castle then
	wipe(castle, "Store2")
	put(castle, "Throne", Vector3.new(1120, 1, -22), 9, YAW.Throne, "Store2Throne")
	for _, x in ipairs({-9.5, 9.5}) do
		local t = put(castle, "WallTorch", Vector3.new(1120 + x, 8, -26.2), 3.5, YAW.Torch, "Store2Torch")
		if t then local l = Instance.new("PointLight"); l.Range = 16; l.Brightness = 1.5; l.Color = Color3.fromRGB(255, 170, 90); l.Parent = t:FindFirstChildWhichIsA("BasePart", true) end
	end
end
local town = W:FindFirstChild("TownStreet")
if town then
	wipe(town, "Store2")
	put(town, "ParkBench", Vector3.new(179.5, 1, 19.6), 3.2, YAW.Bench, "Store2Bench")
end
print("PLACED2_OK")
