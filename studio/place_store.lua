-- Swap our primitive props for the scanned Creator Store models in ServerStorage.StoreModels.
local lib = game:GetService("ServerStorage"):WaitForChild("StoreModels")
local function put(parent, modelName, basePos, height, yaw, tag)
	local src = lib:FindFirstChild(modelName); if not src then return end
	local m = src:Clone(); m.Name = tag or modelName
	local size = m:GetExtentsSize()
	m:ScaleTo(height / size.Y)
	m.Parent = parent
	local cf, sz = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + (basePos - (cf.Position - Vector3.new(0, sz.Y / 2, 0))))
	if yaw then m:PivotTo(CFrame.new(m:GetPivot().Position) * CFrame.Angles(0, math.rad(yaw), 0) * (CFrame.new(m:GetPivot().Position):Inverse() * m:GetPivot())) end
	return m
end
local function base(p) return p.Position - Vector3.new(0, p.Size.Y / 2, 0) end
local function near(set, pos, names, r)
	for _, c in ipairs(set:GetChildren()) do
		if c:IsA("BasePart") and names[c.Name] and (Vector3.new(c.Position.X, 0, c.Position.Z) - Vector3.new(pos.X, 0, pos.Z)).Magnitude < r then c:Destroy() end
	end
end
local n = {tree = 0, lamp = 0, pine = 0, plant = 0, other = 0}
local town = workspace:FindFirstChild("TownStreet")
if town then
	for _, t in ipairs(town:GetChildren()) do
		if t:IsA("BasePart") and t.Name == "Trunk" then
			local b, h = base(t), t.Size.Y * 2.7
			near(town, b, {Leaves = true, Leaves2 = true}, 6); t:Destroy()
			put(town, "Tree", b, h, (b.X * 37) % 360, "StoreTree"); n.tree += 1
			put(town, "Bush", b + Vector3.new(4, 0, 1.5), 2.6, nil, "StoreBush")
		elseif t:IsA("BasePart") and t.Name == "LampPost" then
			local b = base(t)
			near(town, b, {LampHead = true}, 4); t:Destroy()
			local lamp = put(town, "StreetLamp", b, 12, 90, "StoreLamp"); n.lamp += 1
			if lamp then
				local host = lamp:FindFirstChildWhichIsA("BasePart", true)
				local pl = Instance.new("PointLight"); pl.Range = 20; pl.Brightness = 1.2; pl.Color = Color3.fromRGB(255, 235, 190); pl.Parent = host
			end
		end
	end
end
local forest = workspace:FindFirstChild("Forest")
if forest then
	local ground = forest:FindFirstChild("Ground")
	for _, t in ipairs(forest:GetChildren()) do
		if t:IsA("BasePart") and t.Name == "Trunk" then
			local b, h = base(t), t.Size.Y * 2.6
			near(forest, b, {Leaves = true}, 7); t:Destroy()
			put(forest, "PineTree", b, h, (b.Z * 53) % 360, "StorePine"); n.pine += 1
		end
	end
	local fire = forest:FindFirstChild("Campfire")
	if fire then
		local b = base(fire)
		put(forest, "Rock", b + Vector3.new(9, 0, -6), 2.6, 40, "StoreRock"); put(forest, "Rock", b + Vector3.new(-10, 0, -5), 3.4, 200, "StoreRock")
		put(forest, "Bush", b + Vector3.new(-7, 0, -9), 3, nil, "StoreBush"); put(forest, "Bush", b + Vector3.new(12, 0, -9), 3.4, nil, "StoreBush"); n.other += 4
	end
end
local shop = workspace:FindFirstChild("BarryShop")
if shop then
	local reg = shop:FindFirstChild("Register")
	if reg then
		local b = base(reg); local scr = shop:FindFirstChild("RegisterScreen"); if scr then scr:Destroy() end; reg:Destroy()
		put(shop, "CashRegister", b, 1.7, 180, "StoreRegister"); n.other += 1
	end
	local floor = shop:FindFirstChild("Floor")
	if floor then
		local top = floor.Position + Vector3.new(0, floor.Size.Y / 2, 0)
		put(shop, "PottedPlant", top + Vector3.new(-17.5, 0, 11), 6, nil, "StorePlant"); put(shop, "PottedPlant", top + Vector3.new(17.5, 0, 11), 6, nil, "StorePlant"); n.plant += 2
	end
end
local text = ("PLACED trees=%d lamps=%d pines=%d plants=%d other=%d"):format(n.tree, n.lamp, n.pine, n.plant, n.other)
print(text)
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/place_report.txt", Method = "PUT", Body = text}) end)
