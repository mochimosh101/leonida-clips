-- Take 18 notes: shelves of small products behind Barry's counter; framed pictures instead of flat colour blocks;
-- side tables out of the portrait frame edge. Our own parts, named Store6*, anchored, CanCollide off. Re-runnable.
local C = Color3.fromRGB
local function wipe(set) for _, c in ipairs(set:GetChildren()) do if c.Name:sub(1, 6) == "Store6" then c:Destroy() end end end
local function P(parent, tag, size, cf, color, mat, shape, transp)
	local p = Instance.new("Part"); p.Name = "Store6" .. tag; p.Size = size; p.CFrame = cf; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.Anchored = true; p.CanCollide = false; p.Transparency = transp or 0
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = parent; return p
end
local n = 0
-- 1) shop: product shelves behind the counter (between the two big shelf units, x -6.5..6.5)
local shop = workspace.BarryShop
wipe(shop)
P(shop, "ShelfBack", Vector3.new(13.6, 7.4, 0.2), CFrame.new(0, 7.4, -14.4), C(112, 74, 46), Enum.Material.Wood)
local cols = {C(230, 70, 70), C(70, 150, 230), C(250, 200, 60), C(110, 200, 100), C(190, 100, 220), C(250, 140, 50), C(240, 240, 235), C(60, 200, 190)}
for row, y in ipairs({4.6, 6.9, 9.2}) do
	P(shop, "ShelfPlank", Vector3.new(13.6, 0.25, 1.3), CFrame.new(0, y, -13.75), C(150, 100, 62), Enum.Material.Wood)
	for i = 0, 9 do
		local x = -6 + i * 1.33
		local c = cols[(i * 3 + row * 2) % #cols + 1]
		local kind = (i + row) % 3
		if kind == 0 then      -- jar: glass body + lid
			P(shop, "Jar", Vector3.new(0.9, 0.7, 0.7), CFrame.new(x, y + 0.58, -13.7) * CFrame.Angles(0, 0, math.rad(90)), c, Enum.Material.Glass, Enum.PartType.Cylinder, 0.15)
			P(shop, "JarLid", Vector3.new(0.16, 0.74, 0.74), CFrame.new(x, y + 1.1, -13.7) * CFrame.Angles(0, 0, math.rad(90)), C(200, 170, 90), Enum.Material.Metal, Enum.PartType.Cylinder)
			n += 2
		elseif kind == 1 then  -- box with a label stripe
			P(shop, "Box", Vector3.new(0.85, 1.05, 0.6), CFrame.new(x, y + 0.65, -13.7), c)
			P(shop, "BoxLabel", Vector3.new(0.87, 0.3, 0.62), CFrame.new(x, y + 0.75, -13.7), C(250, 250, 245))
			n += 2
		else                   -- bottle: body + neck + cap
			P(shop, "Bottle", Vector3.new(1.0, 0.5, 0.5), CFrame.new(x, y + 0.63, -13.7) * CFrame.Angles(0, 0, math.rad(90)), c, Enum.Material.Glass, Enum.PartType.Cylinder, 0.1)
			P(shop, "BottleNeck", Vector3.new(0.4, 0.22, 0.22), CFrame.new(x, y + 1.32, -13.7) * CFrame.Angles(0, 0, math.rad(90)), c, Enum.Material.Glass, Enum.PartType.Cylinder, 0.1)
			P(shop, "BottleCap", Vector3.new(0.12, 0.26, 0.26), CFrame.new(x, y + 1.56, -13.7) * CFrame.Angles(0, 0, math.rad(90)), C(40, 40, 45), nil, Enum.PartType.Cylinder)
			n += 3
		end
	end
end
-- 2) framed pictures
local function picture(parent, pos, w, h, sky1, sky2, hill, sun)
	P(parent, "Frame", Vector3.new(w + 0.6, h + 0.6, 0.25), CFrame.new(pos), C(96, 62, 38), Enum.Material.Wood)
	P(parent, "FrameMat", Vector3.new(w + 0.2, h + 0.2, 0.27), CFrame.new(pos), C(245, 240, 228))
	local canvas = P(parent, "Canvas", Vector3.new(w, h, 0.29), CFrame.new(pos), sky1)
	local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Back; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 60; g.LightInfluence = 1; g.Parent = canvas
	local bg = Instance.new("Frame"); bg.Size = UDim2.fromScale(1, 1); bg.BorderSizePixel = 0; bg.BackgroundColor3 = C(255, 255, 255); bg.Parent = g
	local grad = Instance.new("UIGradient"); grad.Rotation = 90; grad.Color = ColorSequence.new(sky1, sky2); grad.Parent = bg
	local s = Instance.new("Frame"); s.Size = UDim2.fromScale(0.26, 0.26 * w / h); s.Position = UDim2.fromScale(0.62, 0.14); s.BackgroundColor3 = sun; s.BorderSizePixel = 0; s.Parent = bg
	Instance.new("UICorner", s).CornerRadius = UDim.new(1, 0)
	for i, v in ipairs({{-0.25, 0.62, 0.9}, {0.35, 0.7, 1.0}}) do
		local hl = Instance.new("Frame"); hl.Size = UDim2.fromScale(v[3], v[3] * w / h); hl.Position = UDim2.fromScale(v[1], v[2]); hl.BorderSizePixel = 0
		hl.BackgroundColor3 = (i == 1) and hill or hill:Lerp(C(0, 0, 0), 0.18); hl.Parent = bg
		Instance.new("UICorner", hl).CornerRadius = UDim.new(1, 0)
	end
	bg.ClipsDescendants = true
end
local bed = workspace:FindFirstChild("Bedroom")
if bed then
	wipe(bed)
	for _, nm in ipairs({"Poster1", "Poster2"}) do local p = bed:FindFirstChild(nm); if p then p:Destroy() end end
	picture(bed, Vector3.new(482, 10, -14.3), 3.6, 4.6, C(120, 190, 255), C(255, 225, 190), C(90, 170, 90), C(255, 235, 120))
	picture(bed, Vector3.new(487.4, 10, -14.3), 3.6, 4.6, C(60, 50, 110), C(240, 130, 110), C(50, 60, 100), C(255, 250, 230))
	for _, c in ipairs(bed:GetChildren()) do
		if c.Name == "Store4SideTable" or c.Name == "Store4SideTablePlant" then c:PivotTo(c:GetPivot() + Vector3.new(468.6 - c:GetBoundingBox().X, 0, -12 - c:GetBoundingBox().Z)) end
	end
end
local home = workspace:FindFirstChild("Home")
if home then
	wipe(home)
	picture(home, Vector3.new(805.5, 9.6, -14.3), 3.2, 4, C(255, 190, 120), C(255, 240, 200), C(200, 110, 80), C(255, 250, 235))
	picture(home, Vector3.new(797.6, 12.2, -14.3), 3, 2.2, C(130, 200, 255), C(230, 245, 255), C(80, 160, 110), C(255, 230, 110))
	for _, c in ipairs(home:GetChildren()) do
		if c.Name == "Store4SideTable" or c.Name == "Store4SideTablePlant" then c:PivotTo(c:GetPivot() + Vector3.new(787.5 - c:GetBoundingBox().X, 0, -8 - c:GetBoundingBox().Z)) end
	end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "SHELVES_OK products=" .. n}) end)
