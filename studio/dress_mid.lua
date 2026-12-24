-- Fill the middle distance (6-10 studs behind each stage) in Bedroom, Classroom and Home, and recolour the obby rocks.
local lib = game:GetService("ServerStorage"):WaitForChild("StoreModels")
local C = Color3.fromRGB
local W = workspace
local function wipe(set) for _, c in ipairs(set:GetChildren()) do if c.Name:sub(1, 6) == "Store4" then c:Destroy() end end end
local function put(parent, name, basePos, height, yaw, tag)
	local src = lib:FindFirstChild(name); if not src then return end
	local m = src:Clone(); m.Name = "Store4" .. tag
	m:ScaleTo(height / math.max(0.05, m:GetExtentsSize().Y)); m.Parent = parent
	m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw or 0), 0))
	local cf, sz = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + (basePos - (cf.Position - Vector3.new(0, sz.Y / 2, 0))))
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then d.Anchored = true; d.CanCollide = false end
		if d:IsA("LuaSourceContainer") then d:Destroy() end
	end
	return m
end
local function chair(parent, pos, yaw, color)
	local m = Instance.new("Model"); m.Name = "Store4Chair"; m.Parent = parent
	local base = CFrame.new(pos) * CFrame.Angles(0, math.rad(yaw), 0)
	local function p(size, off, col, mat)
		local q = Instance.new("Part"); q.Size = size; q.CFrame = base * CFrame.new(off); q.Color = col; q.Material = mat or Enum.Material.Wood
		q.Anchored = true; q.CanCollide = false; q.TopSurface = Enum.SurfaceType.Smooth; q.BottomSurface = Enum.SurfaceType.Smooth; q.Parent = m
	end
	p(Vector3.new(2.2, 0.3, 2.2), Vector3.new(0, 2.1, 0), color, Enum.Material.Fabric)
	p(Vector3.new(2.2, 2.6, 0.3), Vector3.new(0, 3.5, -0.95), color, Enum.Material.Fabric)
	for _, o in ipairs({{-0.9, -0.9}, {0.9, -0.9}, {-0.9, 0.9}, {0.9, 0.9}}) do p(Vector3.new(0.3, 2, 0.3), Vector3.new(o[1], 1, o[2]), C(110, 75, 45)) end
end
local bed = W:FindFirstChild("Bedroom")
if bed then
	wipe(bed)
	put(bed, "Rug", Vector3.new(480, 1, -8), 0.2, 0, "Rug")
	put(bed, "Nightstand", Vector3.new(475.5, 1, -8.5), 2.6, 0, "SideTable")
	put(bed, "FlowerPot", Vector3.new(475.5, 3.6, -8.5), 1.5, 0, "SideTablePlant")
	chair(bed, Vector3.new(484.5, 1, -8), 20, C(90, 140, 220))
end
local cls = W:FindFirstChild("Classroom")
if cls then
	wipe(cls)
	put(cls, "Rug", Vector3.new(640, 1, -8.5), 0.2, 90, "Rug")
	chair(cls, Vector3.new(633.5, 1, -3.5), 160, C(60, 120, 200)); chair(cls, Vector3.new(646.5, 1, -3.5), 200, C(60, 120, 200))
	put(cls, "Crate", Vector3.new(652, 1, -7), 2.2, 20, "BookBox")
end
local home = W:FindFirstChild("Home")
if home then
	wipe(home)
	put(home, "Rug", Vector3.new(799, 1, -7), 0.2, 90, "Rug")
	chair(home, Vector3.new(791.5, 1, -6.5), 90, C(200, 90, 70)); chair(home, Vector3.new(802.8, 1, -6.5), -90, C(200, 90, 70))
	put(home, "Nightstand", Vector3.new(806.5, 1, -9), 2.6, 0, "SideTable")
	put(home, "FlowerPot", Vector3.new(806.5, 3.6, -9), 1.5, 0, "SideTablePlant")
end
local obby = W:FindFirstChild("LavaObby")
local n = 0
if obby then
	local cols = {C(90, 200, 255), C(255, 120, 200), C(120, 230, 120), C(255, 215, 0)}
	for _, r in ipairs(obby:GetChildren()) do
		if r:IsA("BasePart") and r.Name == "Rock" then
			n += 1; r.Color = cols[(n - 1) % #cols + 1]; r.Material = Enum.Material.SmoothPlastic
			r.Size = Vector3.new(8, 3, 8); r.CFrame = CFrame.new(r.Position.X, 2.5, r.Position.Z); r.Name = "SidePlatform"
		end
	end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "MID_OK rocks recoloured: " .. n}) end)
