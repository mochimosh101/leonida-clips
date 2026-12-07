-- Barry, Kevin, Mia, Slayer as R15 rigs with real Roblox catalog items (Mochi 2026-12-07: "better models").
-- Bodies and animated faces come from Roblox's free official "Man" / "Woman" bundles; hair, clothing and the
-- layered hoodies are free official Roblox items. Barry's apron, glasses and the small props are our own parts.
local Players = game:GetService("Players")
local C = Color3.fromRGB
local folder = workspace:FindFirstChild("Avatars") or Instance.new("Folder"); folder.Name = "Avatars"; folder.Parent = workspace
folder:ClearAllChildren()
local MAN = {Head = 10725826963, Torso = 86500008, RightArm = 86500036, LeftArm = 86500054, LeftLeg = 86500064, RightLeg = 86500078, MoodAnimation = 10725833199}
local WOMAN = {Head = 10725626210, Torso = 86499666, RightArm = 86499698, LeftArm = 86499716, LeftLeg = 86499753, RightLeg = 86499793, MoodAnimation = 10725638029}
local function rig(name, body, skin, o, x)
	local d = Instance.new("HumanoidDescription")
	for k, v in pairs(body) do d[k] = v end
	d.HeadColor = o.head or skin; d.TorsoColor = o.torso or skin; d.LeftArmColor = o.arms or skin; d.RightArmColor = o.arms or skin
	d.LeftLegColor = o.legs or skin; d.RightLegColor = o.legs or skin
	if o.hair then d.HairAccessory = tostring(o.hair) end
	if o.hat then d.HatAccessory = tostring(o.hat) end
	if o.shirt then d.Shirt = o.shirt end
	if o.pants then d.Pants = o.pants end
	d.BodyTypeScale = 0; d.ProportionScale = 0; d.HeightScale = o.height or 1; d.WidthScale = 1; d.HeadScale = 1
	if o.layered then
		local list = {}
		for i, a in ipairs(o.layered) do table.insert(list, {AssetId = a[1], AccessoryType = a[2], Order = i, IsLayered = true}) end
		-- SetAccessories replaces every accessory, so hair and hats have to be listed here too
		if o.hair then table.insert(list, {AssetId = o.hair, AccessoryType = Enum.AccessoryType.Hair, IsLayered = false}) end
		if o.hat then table.insert(list, {AssetId = o.hat, AccessoryType = Enum.AccessoryType.Hat, IsLayered = false}) end
		pcall(function() d:SetAccessories(list, true) end)
	end
	local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15) end)
	if not ok then warn("AVATAR_FAIL", name, m); m = Players:CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15) end
	m.Name = name; m.Parent = folder
	m:PivotTo(CFrame.new(-60 + x, 4, 30) * CFrame.Angles(0, math.rad(180), 0))
	for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = true end end
	return m
end
local function acc(m, partName, name, size, offset, color, mat, shape)
	local host = m:FindFirstChild(partName)
	if not host then return end
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.CanCollide = false; p.Anchored = true; p.Massless = true
	if shape then p.Shape = shape end
	p.CFrame = host.CFrame * offset; p.Parent = m
	local w = Instance.new("WeldConstraint"); w.Part0 = host; w.Part1 = p; w.Parent = p
	return p
end
local JACKET = Enum.AccessoryType.Jacket
-- Barry: shopkeeper. Brown hair, patterned shirt, jeans, plus our green apron, glasses and mustache.
local barry = rig("Barry", MAN, C(234, 184, 146), {hair = 62234425, shirt = 3670737444, pants = 398633812}, 0)
acc(barry, "UpperTorso", "Apron", Vector3.new(1.25, 1.15, 0.08), CFrame.new(0, -0.15, -0.52), C(40, 130, 70), Enum.Material.Fabric)
acc(barry, "LowerTorso", "ApronSkirt", Vector3.new(1.3, 0.8, 0.08), CFrame.new(0, -0.1, -0.52), C(40, 130, 70), Enum.Material.Fabric)
acc(barry, "UpperTorso", "ApronPocket", Vector3.new(0.5, 0.3, 0.04), CFrame.new(0, -0.35, -0.57), C(30, 105, 55), Enum.Material.Fabric)
acc(barry, "Head", "GlassL", Vector3.new(0.26, 0.2, 0.04), CFrame.new(-0.2, 0.12, -0.6), C(30, 30, 35), Enum.Material.Glass)
acc(barry, "Head", "GlassR", Vector3.new(0.26, 0.2, 0.04), CFrame.new(0.2, 0.12, -0.6), C(30, 30, 35), Enum.Material.Metal)
acc(barry, "Head", "GlassBridge", Vector3.new(0.16, 0.04, 0.04), CFrame.new(0, 0.14, -0.6), C(30, 30, 35), Enum.Material.Metal)
-- Kevin: noob-ish but modern. Classic noob colours on a modern body, with a Roblox cap.
local kevin = rig("Kevin", MAN, C(245, 205, 48), {torso = C(13, 105, 172), legs = C(75, 151, 75), hat = 417457461}, 6)
-- Mia: stylish. Blonde braids, teal zip hoodie (layered), jeans.
local mia = rig("Mia", WOMAN, C(255, 220, 200), {hair = 376526888, pants = 398634487, torso = C(255, 120, 190), layered = {{8648389231, JACKET}}}, 12)
acc(mia, "RightHand", "Bag", Vector3.new(0.7, 0.6, 0.3), CFrame.new(0, -0.45, 0), C(255, 90, 170), Enum.Material.Leather)
-- Slayer: tryhard in black and red. Black zip hoodie (layered), ripped pants, beanie hair, red visor + headphones.
local slayer = rig("Slayer", MAN, C(200, 160, 130), {hair = 63690008, pants = 398635338, torso = C(25, 25, 30), layered = {{7192553841, JACKET}}}, 18)
acc(slayer, "Head", "PhoneL", Vector3.new(0.2, 0.45, 0.45), CFrame.new(-0.72, 0.05, 0), C(255, 30, 60), Enum.Material.Metal)
acc(slayer, "Head", "PhoneR", Vector3.new(0.2, 0.45, 0.45), CFrame.new(0.72, 0.05, 0), C(255, 30, 60), Enum.Material.Metal)
print("AVATARS_OK", #folder:GetChildren())
