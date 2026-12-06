-- Barry, Kevin, Mia, Slayer as R15 rigs (Roblox's default R15 body) + accessories made from our own parts.
local Players = game:GetService("Players")
local C = Color3.fromRGB
local folder = workspace:FindFirstChild("Avatars") or Instance.new("Folder"); folder.Name = "Avatars"; folder.Parent = workspace
folder:ClearAllChildren()
local function rig(name, head, torso, arms, legs, x)
	local d = Instance.new("HumanoidDescription")
	d.HeadColor = head; d.TorsoColor = torso; d.LeftArmColor = arms; d.RightArmColor = arms
	d.LeftLegColor = legs; d.RightLegColor = legs
	local m = Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
	m.Name = name; m.Parent = folder
	m:PivotTo(CFrame.new(-60 + x, 4, 30) * CFrame.Angles(0, math.rad(180), 0))
	for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = true end end
	return m
end
local function acc(m, partName, name, size, offset, color, mat, shape)
	local host = m:FindFirstChild(partName)
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.CanCollide = false; p.Anchored = true; p.Massless = true
	if shape then p.Shape = shape end
	p.CFrame = host.CFrame * offset; p.Parent = m
	local w = Instance.new("WeldConstraint"); w.Part0 = host; w.Part1 = p; w.Parent = p
	return p
end
-- Barry: shopkeeper, tan skin, white shirt, brown pants, green apron, glasses, mustache
local barry = rig("Barry", C(234, 184, 146), C(245, 245, 245), C(234, 184, 146), C(105, 70, 45), 0)
acc(barry, "UpperTorso", "Apron", Vector3.new(1.7, 1.5, 0.12), CFrame.new(0, -0.1, -0.55), C(40, 130, 70), Enum.Material.Fabric)
acc(barry, "LowerTorso", "ApronSkirt", Vector3.new(1.8, 1.1, 0.12), CFrame.new(0, -0.3, -0.55), C(40, 130, 70), Enum.Material.Fabric)
acc(barry, "UpperTorso", "ApronPocket", Vector3.new(0.7, 0.4, 0.05), CFrame.new(0, -0.35, -0.63), C(30, 105, 55), Enum.Material.Fabric)
acc(barry, "Head", "GlassL", Vector3.new(0.35, 0.3, 0.05), CFrame.new(-0.22, 0.12, -0.6), C(30, 30, 35), Enum.Material.Metal)
acc(barry, "Head", "GlassR", Vector3.new(0.35, 0.3, 0.05), CFrame.new(0.22, 0.12, -0.6), C(30, 30, 35), Enum.Material.Metal)
acc(barry, "Head", "GlassBridge", Vector3.new(0.12, 0.05, 0.05), CFrame.new(0, 0.15, -0.6), C(30, 30, 35), Enum.Material.Metal)
acc(barry, "Head", "Mustache", Vector3.new(0.6, 0.12, 0.08), CFrame.new(0, -0.18, -0.6), C(90, 55, 30))
acc(barry, "Head", "Hair", Vector3.new(1.25, 0.35, 1.25), CFrame.new(0, 0.55, 0.05), C(90, 55, 30))
-- Kevin: classic noob (yellow head/arms, blue torso, green legs)
local kevin = rig("Kevin", C(245, 205, 48), C(13, 105, 172), C(245, 205, 48), C(75, 151, 75), 6)
-- Mia: pink trader with a bow and a pink bag
local mia = rig("Mia", C(255, 220, 200), C(255, 120, 190), C(255, 220, 200), C(250, 170, 210), 12)
acc(mia, "Head", "Hair", Vector3.new(1.3, 0.5, 1.3), CFrame.new(0, 0.5, 0.08), C(120, 70, 40))
acc(mia, "Head", "HairBack", Vector3.new(1.2, 1.1, 0.35), CFrame.new(0, 0, 0.55), C(120, 70, 40))
acc(mia, "Head", "BowL", Vector3.new(0.35, 0.3, 0.2), CFrame.new(-0.25, 0.8, 0.1) * CFrame.Angles(0, 0, math.rad(20)), C(255, 60, 150))
acc(mia, "Head", "BowR", Vector3.new(0.35, 0.3, 0.2), CFrame.new(0.25, 0.8, 0.1) * CFrame.Angles(0, 0, math.rad(-20)), C(255, 60, 150))
acc(mia, "RightHand", "Bag", Vector3.new(0.7, 0.6, 0.3), CFrame.new(0, -0.45, 0), C(255, 90, 170), Enum.Material.Leather)
-- Slayer: black hoodie tryhard with hood, headphones and a red visor stripe
local slayer = rig("Slayer", C(200, 160, 130), C(25, 25, 30), C(25, 25, 30), C(35, 35, 40), 18)
acc(slayer, "Head", "Hood", Vector3.new(1.35, 1.25, 1.35), CFrame.new(0, 0.12, 0.1), C(25, 25, 30), Enum.Material.Fabric)
acc(slayer, "Head", "Visor", Vector3.new(1.0, 0.18, 0.05), CFrame.new(0, 0.1, -0.62), C(255, 30, 60), Enum.Material.Neon)
acc(slayer, "Head", "PhoneL", Vector3.new(0.2, 0.45, 0.45), CFrame.new(-0.7, 0.05, 0), C(255, 30, 60), Enum.Material.Metal)
acc(slayer, "Head", "PhoneR", Vector3.new(0.2, 0.45, 0.45), CFrame.new(0.7, 0.05, 0), C(255, 30, 60), Enum.Material.Metal)
acc(slayer, "UpperTorso", "HoodieLogo", Vector3.new(0.6, 0.6, 0.05), CFrame.new(0, 0.1, -0.52), C(255, 30, 60), Enum.Material.Neon)
print("AVATARS_OK", #folder:GetChildren())
