-- Barry v2 (Mochi 2026-12-23: new Studio look). Blocky R15 with classic proportions; everything he wears is built from
-- our own parts (apron, badge, mustache, face, bowler hat, hair, quest marker), so no catalog items and no licences.
local Players = game:GetService("Players")
local C = Color3.fromRGB
local folder = workspace:FindFirstChild("Avatars") or Instance.new("Folder"); folder.Name = "Avatars"; folder.Parent = workspace
local old = folder:FindFirstChild("Barry")
local at = old and old:GetPivot() or CFrame.new(-60, 4, 30) * CFrame.Angles(0, math.rad(180), 0)
if old then old:Destroy() end
local d = Instance.new("HumanoidDescription")
local SKIN = C(250, 192, 140)
d.HeadColor = SKIN; d.TorsoColor = C(232, 236, 242); d.LeftArmColor = C(232, 236, 242); d.RightArmColor = C(232, 236, 242)
d.LeftLegColor = C(32, 32, 38); d.RightLegColor = C(32, 32, 38)
d.BodyTypeScale = 0; d.ProportionScale = 0; d.HeightScale = 1; d.WidthScale = 1; d.HeadScale = 1
local m = Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
m.Name = "Barry"; m.Parent = folder; m:PivotTo(at)
for _, x in ipairs(m:GetDescendants()) do
	if x:IsA("LuaSourceContainer") or x:IsA("BodyColors") then x:Destroy() end
end
for _, x in ipairs(m:GetDescendants()) do
	if (x:IsA("Decal") and x.Parent.Name == "Head") or x:IsA("FaceControls") or x:IsA("HumanoidDescription") then x:Destroy() end
end
pcall(function() m.Head.TextureID = "" end)
m.Head.Color = SKIN
for _, n in ipairs({"LeftHand", "RightHand"}) do m[n].Color = SKIN end
for _, n in ipairs({"LeftFoot", "RightFoot"}) do m[n].Color = C(122, 78, 44) end
for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = true; p.Material = Enum.Material.SmoothPlastic end end
local function acc(host, name, size, offset, color, mat, shape)
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color
	p.Material = mat or Enum.Material.SmoothPlastic; p.CanCollide = false; p.Anchored = true; p.Massless = true; p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.CFrame = m[host].CFrame * offset; p.Parent = m
	local w = Instance.new("WeldConstraint"); w.Part0 = m[host]; w.Part1 = p; w.Parent = p
	return p
end
local GREEN, DGREEN, BROWN = C(46, 168, 88), C(30, 120, 62), C(110, 66, 34)
-- apron
acc("UpperTorso", "ApronBib", Vector3.new(1.45, 1.25, 0.1), CFrame.new(0, -0.2, -0.54), GREEN, Enum.Material.Fabric)
acc("UpperTorso", "ApronStrapL", Vector3.new(0.2, 0.55, 0.1), CFrame.new(-0.5, 0.6, -0.54), GREEN, Enum.Material.Fabric)
acc("UpperTorso", "ApronStrapR", Vector3.new(0.2, 0.55, 0.1), CFrame.new(0.5, 0.6, -0.54), GREEN, Enum.Material.Fabric)
acc("LowerTorso", "ApronSkirt", Vector3.new(1.95, 1.15, 0.1), CFrame.new(0, -0.4, -0.54), GREEN, Enum.Material.Fabric)
acc("LowerTorso", "ApronPocket", Vector3.new(0.9, 0.42, 0.06), CFrame.new(0, -0.45, -0.61), DGREEN, Enum.Material.Fabric)
acc("LowerTorso", "ApronTie", Vector3.new(2.06, 0.16, 1.06), CFrame.new(0, 0.12, 0), DGREEN, Enum.Material.Fabric)
local badge = acc("UpperTorso", "Badge", Vector3.new(0.72, 0.3, 0.06), CFrame.new(0, -0.22, -0.61), C(255, 214, 40))
local sg = Instance.new("SurfaceGui"); sg.Face = Enum.NormalId.Front; sg.CanvasSize = Vector2.new(248, 120); sg.LightInfluence = 0.3; sg.Parent = badge
local tl = Instance.new("TextLabel"); tl.Size = UDim2.fromScale(1, 1); tl.BackgroundTransparency = 1; tl.Text = "BARRY"; tl.Font = Enum.Font.GothamBlack
tl.TextScaled = true; tl.TextColor3 = C(40, 30, 10); tl.Parent = sg
-- face (our own parts, matched to the profile picture: big glossy eyes, brows up, moustache above an open smile)
local BALL = Enum.PartType.Ball
for s = -1, 1, 2 do
	acc("Head", "Eye", Vector3.new(0.27, 0.37, 0.12), CFrame.new(s * 0.24, 0.15, -0.58), C(22, 22, 28), nil, BALL)
	acc("Head", "EyeShine", Vector3.new(0.1, 0.1, 0.06), CFrame.new(s * 0.24 + 0.05, 0.24, -0.635), C(255, 255, 255), Enum.Material.Neon, BALL)
	acc("Head", "EyeShineSmall", Vector3.new(0.05, 0.05, 0.05), CFrame.new(s * 0.24 - 0.05, 0.07, -0.635), C(255, 255, 255), Enum.Material.Neon, BALL)
	acc("Head", s < 0 and "BrowL" or "BrowR", Vector3.new(0.32, 0.09, 0.08), CFrame.new(s * 0.25, 0.44, -0.6) * CFrame.Angles(0, 0, math.rad(s * 9)), BROWN)
	acc("Head", "Cheek", Vector3.new(0.17, 0.11, 0.04), CFrame.new(s * 0.45, -0.1, -0.585), C(255, 150, 130), nil, BALL)
end
acc("Head", "Nose", Vector3.new(0.17, 0.15, 0.14), CFrame.new(0, -0.03, -0.6), SKIN, nil, BALL)
acc("Head", "Mouth", Vector3.new(0.5, 0.26, 0.04), CFrame.new(0, -0.34, -0.587), C(112, 26, 38))
acc("Head", "Teeth", Vector3.new(0.42, 0.09, 0.05), CFrame.new(0, -0.255, -0.59), C(255, 255, 255))
acc("Head", "Tongue", Vector3.new(0.28, 0.1, 0.05), CFrame.new(0, -0.41, -0.59), C(240, 112, 124))
-- handlebar moustache, sitting above the smile
acc("Head", "StacheMid", Vector3.new(0.34, 0.13, 0.14), CFrame.new(0, -0.13, -0.64), BROWN)
for s = -1, 1, 2 do
	acc("Head", "StacheSide", Vector3.new(0.3, 0.14, 0.13), CFrame.new(s * 0.27, -0.14, -0.63) * CFrame.Angles(0, 0, math.rad(s * 10)), BROWN)
	acc("Head", "StacheCurl", Vector3.new(0.2, 0.2, 0.13), CFrame.new(s * 0.46, -0.1, -0.62), BROWN, nil, BALL)
	acc("Head", "StacheTip", Vector3.new(0.13, 0.13, 0.11), CFrame.new(s * 0.55, 0.02, -0.61), BROWN, nil, BALL)
end
-- skin-coloured hands and brown shoes as covers, so they keep their colour whatever the rig's body colours do
for _, n in ipairs({"LeftHand", "RightHand"}) do acc(n, "HandSkin", m[n].Size * 1.06, CFrame.new(), SKIN) end
for _, n in ipairs({"LeftFoot", "RightFoot"}) do acc(n, "Shoe", m[n].Size * 1.08 + Vector3.new(0, 0, 0.12), CFrame.new(0, 0, -0.06), C(122, 78, 44)) end
-- hair and a small green bowler hat
acc("Head", "Hair", Vector3.new(1.3, 0.5, 1.0), CFrame.new(0, 0.38, 0.17), BROWN)
acc("Head", "HairSideL", Vector3.new(0.1, 0.5, 0.3), CFrame.new(-0.62, 0.1, 0.0), BROWN)
acc("Head", "HairSideR", Vector3.new(0.1, 0.5, 0.3), CFrame.new(0.62, 0.1, 0.0), BROWN)
local CYL = Enum.PartType.Cylinder
local up = CFrame.Angles(0, 0, math.rad(90))
acc("Head", "HatBrim", Vector3.new(0.09, 1.75, 1.75), CFrame.new(0, 0.63, 0) * up, GREEN, nil, CYL)
acc("Head", "HatBand", Vector3.new(0.16, 1.22, 1.22), CFrame.new(0, 0.74, 0) * up, C(255, 214, 40), nil, CYL)
acc("Head", "HatCrown", Vector3.new(0.4, 1.18, 1.18), CFrame.new(0, 0.98, 0) * up, GREEN, nil, CYL)
acc("Head", "HatTop", Vector3.new(1.18, 0.5, 1.18), CFrame.new(0, 1.16, 0), GREEN, nil, BALL)
-- quest marker "!"
acc("Head", "QuestBar", Vector3.new(0.3, 0.85, 0.3), CFrame.new(0, 3.2, 0), C(255, 221, 51), Enum.Material.Neon)
acc("Head", "QuestDot", Vector3.new(0.34, 0.34, 0.34), CFrame.new(0, 2.5, 0), C(255, 221, 51), Enum.Material.Neon, BALL)
local n = 0; for _, x in ipairs(m:GetDescendants()) do if x:IsA("BasePart") then n += 1 end end
workspace.CurrentCamera.CFrame = CFrame.lookAt((at * CFrame.new(0, 1, -9)).Position, (at * CFrame.new(0, 0.6, 0)).Position)
local msg = Instance.new("Message"); msg.Text = "Barry v2 parts " .. n; msg.Parent = workspace; task.delay(3, function() msg:Destroy() end)
