#!/usr/bin/env python3
"""Generate the Lua for one Barry photo shot. usage: barry_booth.py <shot> <bg> > out.lua
shots: wave, thumb, point, cheer (profile portraits), full, three4.  bg: magenta | sky.  'restore' puts everything back."""
import sys
shot, bg = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "sky")
BG = {"magenta": "255, 0, 255", "sky": "120, 200, 255"}[bg] if shot != "restore" else ""
POSES = {  # joint -> (rx, ry, rz) degrees about the rig attachment; plus face tweaks
 "wave":  dict(RightShoulder=(0, 0, 138), Neck=(0, 0, -7), yaw=-20, brows=0, mouth=1.0),
 "thumb": dict(RightShoulder=(100, 0, 15), RightElbow=(80, 0, 0), Neck=(0, 0, 7), yaw=20, brows=1, mouth=1.0),
 "point": dict(LeftShoulder=(0, 0, -165), Neck=(0, 0, 7), yaw=-20, brows=2, mouth=0.75),
 "cheer": dict(RightShoulder=(0, 0, 140), LeftShoulder=(0, 0, -140), Neck=(-5, 0, 0), yaw=18, brows=2, mouth=1.3),
 "full": dict(RightShoulder=(0, 0, 138), Neck=(0, 0, -5), yaw=0, brows=0, mouth=1.0),
 "three4": dict(RightShoulder=(100, 0, 15), RightElbow=(80, 0, 0), Neck=(0, 0, 5), yaw=35, brows=0, mouth=1.0),
}
print('''local L = game:GetService("Lighting")
local b = workspace.Avatars.Barry
local booth = workspace:FindFirstChild("PhotoBooth"); if booth then booth:Destroy() end
-- undo any earlier pose
for _, p in ipairs(b:GetDescendants()) do
	if p:IsA("BasePart") and p:GetAttribute("Rest") then p.CFrame = b.HumanoidRootPart.CFrame * p:GetAttribute("Rest"); p:SetAttribute("Rest", nil) end
end
for _, p in ipairs(b:GetDescendants()) do
	if p:IsA("BasePart") and p:GetAttribute("Off") then p.CFrame = b.Head.CFrame * p:GetAttribute("Off"); p:SetAttribute("Off", nil) end
	if p:IsA("BasePart") and p:GetAttribute("Sz") then p.Size = p:GetAttribute("Sz"); p:SetAttribute("Sz", nil) end
end
if b:GetAttribute("Home") then b:PivotTo(b:GetAttribute("Home")); b:SetAttribute("Home", nil) end
for _, p in ipairs(b:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = true end end
for _, e in ipairs(L:GetChildren()) do if e:GetAttribute("WasOn") ~= nil then e.Enabled = e:GetAttribute("WasOn"); e:SetAttribute("WasOn", nil) end end
if L:GetAttribute("Clock") then L.ClockTime = L:GetAttribute("Clock"); L.Brightness = L:GetAttribute("Bright"); L.ExposureCompensation = L:GetAttribute("Expo"); L:SetAttribute("Clock", nil) end
b.Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None''')
if shot == "restore":
    print('workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed; workspace.CurrentCamera.FieldOfView = 70')
    sys.exit()
P = POSES[shot]
print(f'''L:SetAttribute("Clock", L.ClockTime); L:SetAttribute("Bright", L.Brightness); L:SetAttribute("Expo", L.ExposureCompensation)
L.ClockTime = 14; L.Brightness = 2.5; L.ExposureCompensation = -0.45
for _, e in ipairs(L:GetChildren()) do if e:IsA("PostEffect") then e:SetAttribute("WasOn", e.Enabled); e.Enabled = false end end
b:SetAttribute("Home", b:GetPivot())
local spot = CFrame.new(0, 300, 0)
b:PivotTo(spot * CFrame.Angles(0, math.rad({P["yaw"]}), 0))
local root = b.HumanoidRootPart
for _, p in ipairs(b:GetDescendants()) do if p:IsA("BasePart") then p:SetAttribute("Rest", root.CFrame:ToObjectSpace(p.CFrame)) end end
local CHAIN = {{RightShoulder = {{"RightUpperArm", "RightLowerArm", "RightHand"}}, RightElbow = {{"RightLowerArm", "RightHand"}},
	LeftShoulder = {{"LeftUpperArm", "LeftLowerArm", "LeftHand"}}, LeftElbow = {{"LeftLowerArm", "LeftHand"}}, Neck = {{"Head"}}, Waist = {{}}}}
local function bend(name, rx, ry, rz)
	local parts = CHAIN[name]; if not parts or not parts[1] then return end
	local first = b[parts[1]]
	local att = first:FindFirstChild(name .. "RigAttachment")
	local piv = att and att.WorldCFrame or first.CFrame
	local turn = piv * CFrame.Angles(math.rad(rx), math.rad(ry), math.rad(rz)) * piv:Inverse()
	local set = {{}}
	for _, n in ipairs(parts) do set[b[n]] = true end
	for _, x in ipairs(b:GetDescendants()) do if x:IsA("WeldConstraint") and x.Part0 and set[x.Part0] and x.Part1 then set[x.Part1] = true end end
	for p in pairs(set) do p.CFrame = turn * p.CFrame end
end''')
for k, v in P.items():
    if isinstance(v, tuple):
        print(f'bend("{k}", {v[0]}, {v[1]}, {v[2]})')
portrait = shot not in ("full", "three4")
print(f'''local head = b.Head
local function tweak(name, off, size)
	for _, p in ipairs(b:GetChildren()) do
		if p.Name == name then
			local cur = head.CFrame:ToObjectSpace(p.CFrame)
			p:SetAttribute("Off", cur); if size then p:SetAttribute("Sz", p.Size); p.Size = size end
			p.CFrame = head.CFrame * (off(cur))
		end
	end
end
local mouthK = {P["mouth"]}
tweak("Mouth", function(c) return c end, Vector3.new(0.5, 0.26 * math.min(mouthK, 1.05), 0.04))
local browMode = {P["brows"]}
if browMode == 1 then tweak("BrowR", function(c) return c * CFrame.new(0, 0.07, 0) end) end
if browMode == 2 then tweak("BrowR", function(c) return c * CFrame.new(0, 0.07, 0) end); tweak("BrowL", function(c) return c * CFrame.new(0, 0.07, 0) end) end
{'tweak("QuestBar", function(c) return CFrame.new(0, 2.14, 0) end, Vector3.new(0.26, 0.5, 0.26)); tweak("QuestDot", function(c) return CFrame.new(0, 1.7, 0) end, Vector3.new(0.26, 0.26, 0.26))' if portrait else ''}
booth = Instance.new("Folder"); booth.Name = "PhotoBooth"; booth.Parent = workspace
local wall = Instance.new("Part"); wall.Anchored = true; wall.CanCollide = false; wall.CastShadow = false; wall.Size = Vector3.new(120, 80, 0.5)
wall.CFrame = spot * CFrame.new(0, 0, 8); wall.Color = Color3.fromRGB({BG}); wall.Material = Enum.Material.SmoothPlastic; wall.Parent = booth
local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Front; g.LightInfluence = 0; g.Brightness = 1; g.Parent = wall
local f = Instance.new("Frame"); f.Size = UDim2.fromScale(1, 1); f.BackgroundColor3 = Color3.fromRGB({BG}); f.BorderSizePixel = 0; f.Parent = g
local function lamp(pos, bright, range, color)
	local p = Instance.new("Part"); p.Anchored = true; p.Transparency = 1; p.CanCollide = false; p.Size = Vector3.new(1, 1, 1); p.CFrame = spot * CFrame.new(pos); p.Parent = booth
	local l = Instance.new("PointLight"); l.Brightness = bright; l.Range = range; l.Color = color; l.Shadows = false; l.Parent = p
end
lamp(Vector3.new(7, 5, -9), 0.9, 28, Color3.fromRGB(255, 244, 225))      -- key, front left of camera view
lamp(Vector3.new(-6, 2, -7), 0.6, 24, Color3.fromRGB(220, 235, 255))     -- soft fill
lamp(Vector3.new(-3, 6, 5), 2.2, 16, Color3.fromRGB(255, 255, 255))      -- rim from behind
local cam = workspace.CurrentCamera; cam.CameraType = Enum.CameraType.Scriptable
''')
if portrait:
    print('cam.FieldOfView = 14; local t = spot * Vector3.new(0, 2.3, 0); cam.CFrame = CFrame.lookAt(spot * Vector3.new(0, 2.6, -17), t)')
elif shot == "full":
    print('cam.FieldOfView = 23.5; cam.CFrame = CFrame.lookAt(spot * Vector3.new(0, 1.4, -24), spot * Vector3.new(0, 1.1, 0))')
else:
    print('cam.FieldOfView = 23.5; cam.CFrame = CFrame.lookAt(spot * Vector3.new(0, 2.4, -24), spot * Vector3.new(0, 1.1, 0))')
