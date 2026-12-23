-- Client half of the Studio story player (StarterPlayerScripts, LocalScript, Play mode).
-- Plays one story part at SPEED (1/3 = slow motion) so a screen recording of the viewport can be sped back up
-- to smooth 30 fps even on a slow machine. A magenta frame marks the exact start for the capture script.
-- Mochi 2026-12-07: "this studio, I want ours to be like this". Real Roblox avatars, recorded on-platform.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local player = game:GetService("Players").LocalPlayer
local cam = workspace.CurrentCamera
local jobV = RS:WaitForChild("StudioJob", 30)
if not jobV or jobV.Value == "" then warn("STUDIO_NO_JOB"); return end
local job = HttpService:JSONDecode(jobV.Value)
local SPEED = job.speed or (1 / 3)
local C = Color3.fromRGB

-- where each scene's stage is (stage centre on the floor; the camera looks from +z toward -z unless flipped)
local STAGES = {
	shop = {o = Vector3.new(0, 1, 1), face = 0},            -- in front of Barry's counter (BarryShop)
	spawn = {o = Vector3.new(170, 1.6, 15), face = 180},     -- sidewalk in front of the shop front (TownStreet)
	trade = {o = Vector3.new(140, 1.6, -15), face = 0},
	obby = {o = Vector3.new(272, 4, 0), face = 0},           -- LavaObby start platform
	bedroom = {o = Vector3.new(480, 1, 0), face = 0},
	classroom = {o = Vector3.new(640, 1, -1), face = 0},
	home = {o = Vector3.new(800, 1, -1), face = 0},
	forest = {o = Vector3.new(960, 1, 0), face = 0},
	castle = {o = Vector3.new(1120, 1, -8), face = 0},
}
local ANIM = {   -- Roblox's default R15 animations and emotes
	idle = 507766388, walk = 507777826, run = 507767714, jump = 507765000, fall = 507767968,
	wave = 507770239, point = 507770453, cheer = 507770677, laugh = 507770818, dance = 507771019,
}

-- one clean, consistent grade (take 5: haze, olive skin and scene-to-scene colour shifts): start from a clean slate
local L = game:GetService("Lighting")
for _, e in ipairs(L:GetChildren()) do
	if e:IsA("PostEffect") or e:IsA("Atmosphere") then e:Destroy() end
end
-- SOE look (Mochi 2026-12-23, @watchsoestories): plain, bright, saturated Roblox daylight with soft shadows, no blur
-- and no moody grade. The earlier "Realistic" grade with bloom and depth of field read dark and muddy (takes 19-25).
local SOE = (job.look or "soe") == "soe"
-- 2026-12-23: tunable from the job (skits/studio_job.py LIGHT), so exposure fixes need no new paste into the place.
-- First SOE play test: whites and skin washed out in a spawn close-up at Brightness 3 / exposure 0.
local LT = job.light or {}
local SOE_BRIGHT, SOE_EXPO, SOE_SPAWN_EXPO = LT.brightness or 2.3, LT.exposure or -0.3, LT.spawn_exposure or -0.5
local SOE_AMB, SOE_OUT = LT.ambient or 110, LT.outdoor or 150
pcall(function() L.LightingStyle = SOE and Enum.LightingStyle.Soft or Enum.LightingStyle.Realistic; L.PrioritizeLightingQuality = true end)
L.ClockTime = SOE and 13 or 14.5; L.Brightness = SOE and SOE_BRIGHT or 2; L.ExposureCompensation = 0; L.EnvironmentDiffuseScale = 1; L.EnvironmentSpecularScale = 0.5
L.Ambient = SOE and C(SOE_AMB, SOE_AMB, SOE_AMB + 5) or C(90, 90, 95); L.OutdoorAmbient = SOE and C(SOE_OUT, SOE_OUT, SOE_OUT + 5) or C(140, 140, 145); L.FogEnd = 100000
local function fx(cls, props) local e = Instance.new(cls); for k, v in pairs(props) do e[k] = v end; e.Parent = L; return e end
fx("BloomEffect", {Intensity = SOE and 0 or 0.15, Size = 18, Threshold = 2})
local dof = fx("DepthOfFieldEffect", {FarIntensity = SOE and 0 or 0.06, FocusDistance = 14, InFocusRadius = 14, NearIntensity = 0})
fx("ColorCorrectionEffect", SOE and {Saturation = 0.12, Contrast = 0.08, Brightness = 0, TintColor = C(255, 255, 255)}
	or {Saturation = 0.18, Contrast = 0.14, Brightness = -0.04, TintColor = C(255, 255, 255)})   -- gift takes 4-7: pale street wall read washed out
local night = fx("ColorCorrectionEffect", {Brightness = 0, TintColor = C(255, 255, 255)})
night.Name = "Night"

-- cast: clones of the rigs in workspace.Avatars (Barry, Kevin, Mia, Slayer)
local SRC = {barry = "Barry", kevin = "Kevin", mia = "Mia", slayer = "Slayer"}
local cast = {}
-- 2026-12-23: the new Barry was built in a Studio version that left his R15 rig with no Motor6D joints and every part
-- anchored. Unanchored, he would fall apart, and act() could not pose him (it sets Motor6D.Transform by joint name).
-- Rebuild the standard R15 joints from the rig attachments, or from part positions if that fails, and weld every
-- loose costume part (hat, apron, mustache, "!" marker) to the nearest body part.
local R15 = {
	{"LowerTorso", "HumanoidRootPart", "Root"}, {"UpperTorso", "LowerTorso", "Waist"}, {"Head", "UpperTorso", "Neck"},
	{"RightUpperArm", "UpperTorso", "RightShoulder"}, {"RightLowerArm", "RightUpperArm", "RightElbow"}, {"RightHand", "RightLowerArm", "RightWrist"},
	{"LeftUpperArm", "UpperTorso", "LeftShoulder"}, {"LeftLowerArm", "LeftUpperArm", "LeftElbow"}, {"LeftHand", "LeftLowerArm", "LeftWrist"},
	{"RightUpperLeg", "LowerTorso", "RightHip"}, {"RightLowerLeg", "RightUpperLeg", "RightKnee"}, {"RightFoot", "RightLowerLeg", "RightAnkle"},
	{"LeftUpperLeg", "LowerTorso", "LeftHip"}, {"LeftLowerLeg", "LeftUpperLeg", "LeftKnee"}, {"LeftFoot", "LeftLowerLeg", "LeftAnkle"},
}
local function countMotors(m)
	local n = 0
	for _, d in ipairs(m:GetDescendants()) do if d:IsA("Motor6D") then n += 1 end end
	return n
end
local function ensureJoints(m)
	if countMotors(m) == 0 then
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then pcall(function() hum:BuildRigFromAttachments() end) end
	end
	if countMotors(m) == 0 then
		for _, j in ipairs(R15) do
			local p1, p0 = m:FindFirstChild(j[1]), m:FindFirstChild(j[2])
			if p1 and p0 and p1:IsA("BasePart") and p0:IsA("BasePart") then
				-- pivot at the top of the child part (shoulder, elbow, hip, neck), at the centre for the root
				local pivot = j[3] == "Root" and p0.CFrame or (p1.CFrame * CFrame.new(0, p1.Size.Y / 2, 0))
				local mo = Instance.new("Motor6D"); mo.Name = j[3]; mo.Part0 = p0; mo.Part1 = p1
				mo.C0 = p0.CFrame:Inverse() * pivot; mo.C1 = p1.CFrame:Inverse() * pivot
				mo.Parent = p1
			end
		end
	end
	local body, joined = {}, {}
	for _, j in ipairs(R15) do local p = m:FindFirstChild(j[1]); if p then body[#body + 1] = p end end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("JointInstance") or d:IsA("WeldConstraint") then   -- RigidConstraint has no Part0: reading it errored and took the whole cast with it (take 202612230535)
			if d.Part0 then joined[d.Part0] = true end
			if d.Part1 then joined[d.Part1] = true end
		end
	end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and not joined[d] and d.Name ~= "HumanoidRootPart" then
			local best, bd = nil, math.huge
			for _, b in ipairs(body) do
				if b ~= d then
					local dist = (b.Position - d.Position).Magnitude
					if dist < bd then best, bd = b, dist end
				end
			end
			if best then local w = Instance.new("WeldConstraint"); w.Part0 = best; w.Part1 = d; w.Parent = d end
		end
	end
	print("STUDIO_JOINTS " .. m.Name .. " motors=" .. countMotors(m))
end
local function rigFor(id)
	if cast[id] then return cast[id] end
	local src = workspace:WaitForChild("Avatars"):WaitForChild(SRC[id] or "Kevin", 60)
	src:WaitForChild("HumanoidRootPart", 60)
	local m = src:Clone()
	local okj, errj = pcall(ensureJoints, m)
	if not okj then warn("STUDIO_JOINTS_FAILED " .. tostring(errj)) end
	for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = false end end
	m.HumanoidRootPart.Anchored = true
	m.Parent = workspace
	local hum = m:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None   -- no floating name tags
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local tracks = {}
	for name, aid in pairs(ANIM) do
		local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. aid
		tracks[name] = animator:LoadAnimation(a)
	end
	local r = {model = m, hum = hum, tracks = tracks, cur = nil, props = {}}
	cast[id] = r
	return r
end
local function play(r, name, speed)
	if r.cur == name then return end
	if r.cur and r.tracks[r.cur] then r.tracks[r.cur]:Stop(0.15) end
	r.cur = name
	local t = r.tracks[name]
	if t then t:Play(0.15); t:AdjustSpeed(speed or SPEED) end
end
-- procedural poses for actions with no stock animation (right arm / head / waist via Motor6D.Transform overrides)
local function motor(m, part, name) local p = m:FindFirstChild(part); return p and p:FindFirstChild(name) end

-- hand props built from parts (same list as the 3D renderer)
local function prop(name)
	local g = Instance.new("Model"); g.Name = name
	local function part(size, color, mat, shape, off)
		local p = Instance.new("Part"); p.Size = size; p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
		p.CanCollide = false; p.Massless = true; if shape then p.Shape = shape end
		p:SetAttribute("off", off or CFrame.new()); p.Parent = g; return p
	end
	if name == "phone" then part(Vector3.new(0.5, 0.95, 0.1), C(30, 30, 36)); part(Vector3.new(0.42, 0.8, 0.02), C(90, 170, 255), Enum.Material.Neon, nil, CFrame.new(0, 0, -0.06))
	elseif name == "egg" then part(Vector3.new(0.9, 1.15, 0.9), C(250, 238, 214), nil, Enum.PartType.Ball)
	elseif name == "clock" then part(Vector3.new(0.2, 1.1, 1.1), C(255, 255, 255), nil, Enum.PartType.Cylinder, CFrame.Angles(0, math.rad(90), 0))
	elseif name == "sword" then part(Vector3.new(0.2, 2.6, 0.06), C(210, 220, 235), Enum.Material.Metal, nil, CFrame.new(0, 1.4, 0)); part(Vector3.new(0.9, 0.16, 0.2), C(214, 170, 60), nil, nil, CFrame.new(0, 0.1, 0))
	elseif name == "book" then   -- take 19: a 0.25 slab "read as a flat red card"; a fat spell book with pages and a gold star
		part(Vector3.new(1.0, 1.25, 0.5), C(130, 40, 150)); part(Vector3.new(0.9, 1.15, 0.52), C(250, 240, 215), nil, nil, CFrame.new(0.08, 0, 0))
		part(Vector3.new(0.12, 1.27, 0.54), C(110, 30, 130), nil, nil, CFrame.new(-0.46, 0, 0))
		part(Vector3.new(0.4, 0.4, 0.04), C(255, 210, 60), Enum.Material.Neon, nil, CFrame.new(0, 0.1, -0.27) * CFrame.Angles(0, 0, math.rad(45)))
	elseif name == "cup" then   -- take 20: a plain white cup in the hand "read as a pale, off-colour hand"; a pink milkshake with lid and straw
		part(Vector3.new(0.8, 0.6, 0.6), C(240, 110, 170), nil, Enum.PartType.Cylinder, CFrame.new(0, 0.1, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.12, 0.66, 0.66), C(250, 250, 250), nil, Enum.PartType.Cylinder, CFrame.new(0, 0.55, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.08, 0.7, 0.08), C(230, 50, 60), nil, nil, CFrame.new(0.1, 0.85, 0) * CFrame.Angles(0, 0, math.rad(-12)))
	elseif name == "key" then part(Vector3.new(0.12, 0.9, 0.1), C(240, 200, 60), Enum.Material.Metal); part(Vector3.new(0.5, 0.5, 0.1), C(240, 200, 60), Enum.Material.Metal, nil, CFrame.new(0, 0.6, 0))
	elseif name == "coin" then part(Vector3.new(0.12, 0.75, 0.75), C(250, 200, 50), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder, CFrame.Angles(0, math.rad(90), 0))
	elseif name == "letter" then part(Vector3.new(1.1, 0.75, 0.04), C(250, 246, 232))
	elseif name == "gift" then part(Vector3.new(0.9, 0.8, 0.9), C(80, 160, 240)); part(Vector3.new(0.2, 0.82, 0.92), C(250, 220, 70))
	elseif name == "flashlight" then part(Vector3.new(0.3, 0.9, 0.3), C(60, 60, 70), Enum.Material.Metal)
		local lens = part(Vector3.new(0.4, 0.1, 0.4), C(255, 250, 200), Enum.Material.Neon, nil, CFrame.new(0, 0.5, 0))
		local beam = Instance.new("SpotLight"); beam.Face = Enum.NormalId.Top; beam.Angle = 50; beam.Range = 24
		beam.Brightness = 4; beam.Color = C(255, 244, 210); beam.Shadows = true; beam.Parent = lens   -- take 15: a visible beam at night
	elseif name == "trophy" then   -- take 19: a single block "read as a flat yellow card"; cup, handles, stem and base
		local gold = C(250, 200, 50)
		part(Vector3.new(0.9, 0.9, 0.9), gold, Enum.Material.Metal, Enum.PartType.Cylinder, CFrame.new(0, 0.85, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.14, 0.5, 0.14), gold, Enum.Material.Metal, nil, CFrame.new(0, 0.25, 0))
		part(Vector3.new(0.6, 0.18, 0.6), gold, Enum.Material.Metal, nil, CFrame.new(0, -0.05, 0))   -- take 24: a brown base read as "a brown box"
		part(Vector3.new(0.14, 0.5, 0.14), gold, Enum.Material.Metal, nil, CFrame.new(-0.55, 0.9, 0)); part(Vector3.new(0.14, 0.5, 0.14), gold, Enum.Material.Metal, nil, CFrame.new(0.55, 0.9, 0))
	elseif name == "wand" then part(Vector3.new(0.08, 1.3, 0.08), C(70, 45, 30), nil, nil, CFrame.new(0, 0.5, 0)); part(Vector3.new(0.35, 0.35, 0.35), C(255, 225, 75), Enum.Material.Neon, Enum.PartType.Ball, CFrame.new(0, 1.2, 0))
	elseif name == "map" then part(Vector3.new(1.2, 0.85, 0.04), C(228, 205, 150))
	elseif name == "ball" then part(Vector3.new(0.9, 0.9, 0.9), C(240, 120, 40), nil, Enum.PartType.Ball)
	elseif name == "pizza" then part(Vector3.new(0.08, 1, 1), C(245, 190, 70), nil, Enum.PartType.Wedge)
	elseif name == "cake" then part(Vector3.new(1.2, 0.6, 1.2), C(140, 80, 50), nil, Enum.PartType.Cylinder, CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.2, 1.24, 1.24), C(255, 182, 210), nil, Enum.PartType.Cylinder, CFrame.new(0, 0.35, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.1, 0.35, 0.1), C(120, 190, 255), nil, nil, CFrame.new(0, 0.62, 0))
		part(Vector3.new(0.12, 0.12, 0.12), C(255, 190, 60), Enum.Material.Neon, Enum.PartType.Ball, CFrame.new(0, 0.85, 0))
	elseif name == "photo" then part(Vector3.new(1.05, 0.85, 0.06), C(120, 80, 50)); part(Vector3.new(0.85, 0.65, 0.02), C(150, 205, 255), nil, nil, CFrame.new(0, 0, -0.04))
		part(Vector3.new(0.18, 0.3, 0.02), C(255, 210, 60), nil, nil, CFrame.new(-0.15, -0.05, -0.055)); part(Vector3.new(0.18, 0.3, 0.02), C(224, 68, 122), nil, nil, CFrame.new(0.17, -0.05, -0.055))
	elseif name == "burger" then part(Vector3.new(0.2, 1, 1), C(215, 150, 70), nil, Enum.PartType.Cylinder, CFrame.new(0, -0.15, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.16, 1.04, 1.04), C(110, 60, 35), nil, Enum.PartType.Cylinder, CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.05, 1.1, 1.1), C(90, 190, 70), nil, Enum.PartType.Cylinder, CFrame.new(0, 0.1, 0) * CFrame.Angles(0, 0, math.rad(90)))
		part(Vector3.new(0.3, 1, 1), C(225, 160, 75), nil, Enum.PartType.Cylinder, CFrame.new(0, 0.27, 0) * CFrame.Angles(0, 0, math.rad(90)))
	elseif name == "balloon" then part(Vector3.new(1.2, 1.45, 1.2), C(235, 60, 80), nil, Enum.PartType.Ball, CFrame.new(0, 2.3, 0)); part(Vector3.new(0.04, 1.6, 0.04), C(240, 240, 240), nil, nil, CFrame.new(0, 0.85, 0))
	elseif name == "camera" then part(Vector3.new(0.95, 0.6, 0.45), C(40, 40, 46)); part(Vector3.new(0.3, 0.44, 0.44), C(20, 20, 24), nil, Enum.PartType.Cylinder, CFrame.new(0, 0, -0.3) * CFrame.Angles(0, math.rad(90), 0))
	elseif name == "money" then part(Vector3.new(1, 0.2, 0.5), C(110, 190, 100)); part(Vector3.new(0.2, 0.24, 0.52), C(240, 210, 80))
	else return nil end
	return g
end
local function hold(r, name)
	for k, g in pairs(r.props) do g.Parent = (k == name) and r.model or nil end
	if not name or name == "" then return end
	if not r.props[name] then
		local g = prop(name); if not g then return end
		local hand = r.model:FindFirstChild("RightHand")
		for _, p in ipairs(g:GetChildren()) do
			p.CFrame = hand.CFrame * CFrame.new(0, -0.5, -0.35) * p:GetAttribute("off")
			local w = Instance.new("WeldConstraint"); w.Part0 = hand; w.Part1 = p; w.Parent = p
		end
		r.props[name] = g
	end
	-- A prop that was put away and is held again must be snapped back to the hand: a WeldConstraint keeps
	-- whatever offset the parts have when it becomes active again, so a re-held prop stayed where the hand
	-- used to be (the burger at Kevin's feet).
	local g, hand = r.props[name], r.model:FindFirstChild("RightHand")
	if hand then
		for _, p in ipairs(g:GetChildren()) do
			local w = p:FindFirstChildOfClass("WeldConstraint")
			if w then w.Enabled = false end
			p.CFrame = hand.CFrame * CFrame.new(0, -0.5, -0.35) * p:GetAttribute("off")
			if w then w.Enabled = true end
		end
	end
	g.Parent = r.model
end

-- magenta start marker for the recorder
-- wait for the world to be on this client before the start marker (StreamingEnabled or slow loads)
if not game:IsLoaded() then game.Loaded:Wait() end
for _, n in pairs(SRC) do workspace:WaitForChild("Avatars"):WaitForChild(n, 60):WaitForChild("HumanoidRootPart", 60) end
local SG = game:GetService("StarterGui")
pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)   -- no player list, chat, backpack
for _ = 1, 20 do                                                           -- no Roblox buttons top-left
	if pcall(function() SG:SetCore("TopbarEnabled", false) end) then break end
	task.wait(0.25)
end
local gui = Instance.new("ScreenGui"); gui.IgnoreGuiInset = true; gui.ResetOnSpawn = false; gui.DisplayOrder = 1000; gui.Parent = player:WaitForChild("PlayerGui")
local mark = Instance.new("Frame"); mark.Size = UDim2.fromScale(1, 1); mark.BackgroundColor3 = C(255, 0, 255); mark.Parent = gui
pcall(function() game:GetService("ReplicatedFirst"):RemoveDefaultLoadingScreen() end)
cam.CameraType = Enum.CameraType.Scriptable
cam.FieldOfView = job.fov or 40
-- VM check 2026-12-09: the first few seconds after the marker were dark and flat, then the lighting popped to normal
-- mid-hook (lighting settling where the camera first lands). Park the camera on the first shot with its exposure
-- while the marker is still up, and hold 8 s longer so the scene is lit before recording starts.
do
	local b1 = job.beats[1]
	local st1 = STAGES[b1.scene] or STAGES.shop
	local base1 = CFrame.new(st1.o) * CFrame.Angles(0, math.rad(st1.face), 0)
	cam.CFrame = CFrame.lookAt(base1 * Vector3.new(b1.cam.x, b1.cam.height, b1.cam.dist), base1 * Vector3.new(b1.cam.x, b1.cam.look_y, 0))
	L.ExposureCompensation = b1.night and 0.2 or (SOE and (b1.scene == "spawn" and SOE_SPAWN_EXPO or SOE_EXPO) or (b1.scene == "spawn" and -0.45 or (b1.scene == "shop" and -0.1 or 0)))
end
task.wait(20)   -- Roblox shows no PlayerGui for the first ~6 s of Play on the CPU, then the lighting needs to settle
mark:Destroy()
print("STUDIO_PLAY_START")

local function beatAt(t)
	for i, b in ipairs(job.beats) do if t < b.t1 or i == #job.beats then return b end end
end
local hidden, lastBeat = {}, nil
local smallParts = {}
local poles = {}         -- thin upright parts (posts, flag poles) anywhere in the place
local storeModels = {}   -- Creator Store set dressing (trees, lamps, bushes, pines, rocks): judged by the model's box
local avatars = workspace:FindFirstChild("Avatars")
local glassy = {}        -- gift takes 3-4: closer street shots looked bleached, as if seen through a pale pane
for _, p in ipairs(workspace:GetDescendants()) do
	if p:IsA("BasePart") and p.Transparency > 0.02 and p.Transparency < 0.98 and not (avatars and p:IsDescendantOf(avatars)) then
		table.insert(glassy, p)
	end
end
for _, p in ipairs(workspace:GetDescendants()) do
	if p:IsA("Model") and p.Name:match("^Store") and p.Name ~= "StoreRegister" then
		table.insert(storeModels, p)
	elseif p:IsA("BasePart") and math.max(p.Size.X, p.Size.Z) < 1.2 and p.Size.Y > 2.5 and not p.Name:match("Door")
		and not (avatars and p:IsDescendantOf(avatars))
		and not ((p:FindFirstAncestorWhichIsA("Model") or p).Name:match("^Store")) then
		table.insert(poles, p)
		if math.max(p.Size.X, p.Size.Z) < 4 then table.insert(smallParts, p) end
	elseif p:IsA("BasePart") and p.Name ~= "Baseplate" and math.max(p.Size.X, p.Size.Z) < 4
		and not (avatars and p:IsDescendantOf(avatars)) then
		local m = p:FindFirstAncestorWhichIsA("Model")
		if not (m and m.Name:match("^Store")) then table.insert(smallParts, p) end
	end
end
-- a big plain ground under each stage, so the edge of a set never shows below the floor
for name, st in pairs(STAGES) do if name ~= "obby" then   -- the obby floats over lava
	local g = Instance.new("Part"); g.Name = "StageGround_" .. name; g.Anchored = true; g.CanCollide = false
	g.Size = Vector3.new(140, 1, 140)   -- stages are 140+ studs apart; g.Position = st.o - Vector3.new(0, 1.05, 0)
	g.Color = (name == "spawn" or name == "trade" or name == "forest") and C(96, 140, 70) or C(120, 120, 124)
	g.Material = Enum.Material.SmoothPlastic; g.Parent = workspace
end end
for _, p in ipairs(workspace:GetDescendants()) do
	if p:IsA("BasePart") and (p.Name == "SaleSign" or p.Name == "SignBoard") then   -- SignBoard: flat yellow band
		p.LocalTransparencyModifier = 1
		for _, g in ipairs(p:GetDescendants()) do if g:IsA("SurfaceGui") then g.Enabled = false end end
	end
end
-- the shop-front sign is wider than a portrait shot and always ends up cut ("ARRY'S SHO") under the PART caption
for _, p in ipairs(workspace:GetDescendants()) do
	if p:IsA("BasePart") and (p.Name == "ShopSign" or p.Name == "FinishSign") then   -- take 19: FINISH! sat in the captions
		p.LocalTransparencyModifier = 1
		for _, g in ipairs(p:GetDescendants()) do if g:IsA("SurfaceGui") then g.Enabled = false end end
	end
end
-- particle fx near the stage: rain, smoke, sparkle, explosion, plus a spotlight on the lead
local fxPart = Instance.new("Part"); fxPart.Anchored = true; fxPart.CanCollide = false; fxPart.Transparency = 1
fxPart.Size = Vector3.new(30, 1, 16); fxPart.Parent = workspace
local function emitter(props) local e = Instance.new("ParticleEmitter"); for k2, v in pairs(props) do e[k2] = v end; e.Enabled = false; e.TimeScale = SPEED; e.Parent = fxPart; return e end   -- slow motion like everything else
local EM = {
	rain = emitter({Texture = "rbxasset://textures/particles/sparkles_main.dds", Rate = 900, Lifetime = NumberRange.new(0.8),
		Speed = NumberRange.new(60), EmissionDirection = Enum.NormalId.Bottom, Size = NumberSequence.new(0.08),
		Color = ColorSequence.new(C(200, 215, 255)), Transparency = NumberSequence.new(0.3), LightEmission = 0.2}),
	smoke = emitter({Texture = "rbxasset://textures/particles/smoke_main.dds", Rate = 40, Lifetime = NumberRange.new(3),
		Speed = NumberRange.new(2), Size = NumberSequence.new(4, 10), Color = ColorSequence.new(C(150, 150, 155)),
		Transparency = NumberSequence.new(0.4, 1), EmissionDirection = Enum.NormalId.Top}),
	sparkle = emitter({Texture = "rbxasset://textures/particles/sparkles_main.dds", Rate = 80, Lifetime = NumberRange.new(1.2),
		Speed = NumberRange.new(3), Size = NumberSequence.new(0.6, 0), Color = ColorSequence.new(C(255, 230, 120), C(200, 140, 255)),
		LightEmission = 1, SpreadAngle = Vector2.new(180, 180)}),
	explosion = emitter({Texture = "rbxasset://textures/particles/fire_main.dds", Rate = 300, Lifetime = NumberRange.new(0.6),
		Speed = NumberRange.new(20), Size = NumberSequence.new(3, 8), Color = ColorSequence.new(C(255, 180, 60), C(255, 60, 20)),
		LightEmission = 1, SpreadAngle = Vector2.new(180, 180), Transparency = NumberSequence.new(0, 1)}),
}
local spot = Instance.new("SpotLight"); spot.Brightness = 6; spot.Range = 30; spot.Angle = 35; spot.Face = Enum.NormalId.Bottom
spot.Enabled = false; spot.Parent = fxPart
function stageFx(b, base, fxn)
	local high = (fxn == "rain") and 22 or ((fxn == "spotlight" or fxn == "blackout") and 18 or 2)
	local lead = b.chars[1]
	fxPart.CFrame = base * CFrame.new(lead and fxn ~= "rain" and lead.x or 0, high, lead and fxn ~= "rain" and lead.z or 0)
	for name, e in pairs(EM) do e.Enabled = (name == fxn) end
	spot.Enabled = fxn == "spotlight" or fxn == "blackout"
end
local rimPart = Instance.new("Part"); rimPart.Anchored = true; rimPart.CanCollide = false; rimPart.Transparency = 1
rimPart.Size = Vector3.new(0.2, 0.2, 0.2); rimPart.Parent = workspace
local rim = Instance.new("PointLight"); rim.Brightness = 0.8; rim.Range = 12; rim.Color = C(200, 215, 255); rim.Shadows = false
rim.Enabled = false; rim.Parent = rimPart
-- ACTING LAYER (Mochi 2026-12-09, take 21: "they're not even animated, just doing emotes"). Every frame each
-- character gets a pose on top of the idle animation: talk gestures on the words, nods, a lean, the listener
-- turning to the speaker, breathing, emotion poses (sad slump, shocked recoil, angry lean, happy bounce, smug tilt)
-- and props held up in front of the chest. Poses are written in RenderStepped and applied in Stepped, after the
-- Animator, so the animation can't overwrite them.
local function ease(x) x = math.clamp(x, 0, 1); return x * x * (3 - 2 * x) end
local function pulse(age, len) if age < 0 or age > len then return 0 end; return math.sin(age / len * math.pi) end
local function wordState(words, u)
	local idx, age, talking = nil, 99, false
	for i, w in ipairs(words or {}) do
		if u >= w[1] then idx = i; age = u - w[1]; talking = u < w[2] + 0.12 end
	end
	return idx, age, talking
end
local function actPose(r, c, b, u, t, spk, turn)
	local P = {neck = CFrame.new(), waist = CFrame.new(), rs = CFrame.new(), ls = CFrame.new(), re = CFrame.new(), le = CFrame.new()}
	local seed = #c.id * 1.7 + (string.byte(c.id) or 0) * 0.01
	local expr = c.expr or "neutral"
	-- breathing and a slow weight shift: nobody stands frozen
	local breathe = math.sin(t * 2.1 + seed) * 0.025
	P.waist = CFrame.Angles(breathe, math.sin(t * 0.7 + seed) * 0.05, math.sin(t * 0.5 + seed) * 0.02)
	P.rs = CFrame.Angles(0, 0, 0.06 + breathe); P.ls = CFrame.Angles(0, 0, -0.06 - breathe)
	local neckP, neckY, neckR = 0, 0, 0
	local idx, age, talking = wordState(c.words, u)
	if talking and idx then
		-- a beat gesture on every other word, alternating arms, plus a head nod on each word
		local g = pulse(age, 0.42)
		local which = math.noise(idx * 0.73, seed) > 0 and "rs" or "ls"
		local big = 0.55 + 0.35 * (math.noise(idx * 1.31, seed + 3) + 0.5)
		if idx % 2 == 1 or expr == "angry" or expr == "shocked" then
			if which == "rs" then P.rs = P.rs * CFrame.Angles(big * g, 0, 0.25 * g); P.re = CFrame.Angles(0.9 * g, 0, 0)
			else P.ls = P.ls * CFrame.Angles(big * g, 0, -0.25 * g); P.le = CFrame.Angles(0.9 * g, 0, 0) end
		end
		neckP = neckP - 0.1 * pulse(age, 0.25)
		P.waist = P.waist * CFrame.Angles(-0.06 - 0.04 * g, 0, 0)          -- leans into the line
	elseif spk and spk ~= c then
		-- listening: turn head and chest toward whoever talks, small nods on their words
		local dir = CFrame.Angles(0, turn, 0):VectorToObjectSpace(Vector3.new(spk.x - c.x, 0, (spk.z or 0) - (c.z or 0)))
		local yaw = math.clamp(math.atan2(-dir.X, -dir.Z), -0.75, 0.75)
		neckY = neckY + yaw * 0.6
		P.waist = P.waist * CFrame.Angles(0, yaw * 0.35, 0)
		local si, sage = wordState(spk.words, u)
		if si and si % 3 == 0 then neckP = neckP - 0.08 * pulse(sage, 0.35) end
	end
	-- emotion poses
	if expr == "sad" then
		neckP = neckP + 0.28; P.waist = P.waist * CFrame.Angles(0.1, 0, 0)
		P.rs = P.rs * CFrame.Angles(0.12, 0, -0.04); P.ls = P.ls * CFrame.Angles(0.12, 0, 0.04)
	elseif expr == "shocked" then
		local k = 1 - ease((u - 0.35) / 0.8) * 0.5                          -- a big recoil that settles
		neckP = neckP - 0.18 * k; P.waist = P.waist * CFrame.Angles(-0.12 * k, 0, 0)
		P.rs = P.rs * CFrame.Angles(1.3 * k * ease(u / 0.18), 0, 0.5 * k); P.re = P.re * CFrame.Angles(1.1 * k, 0, 0)
		P.ls = P.ls * CFrame.Angles(1.3 * k * ease(u / 0.18), 0, -0.5 * k); P.le = P.le * CFrame.Angles(1.1 * k, 0, 0)
	elseif expr == "angry" then
		P.waist = P.waist * CFrame.Angles(-0.12, 0, 0); neckP = neckP - 0.08
		P.rs = P.rs * CFrame.Angles(0.35, 0, 0.18); P.re = P.re * CFrame.Angles(0.8, 0, 0)
		P.ls = P.ls * CFrame.Angles(0.35, 0, -0.18); P.le = P.le * CFrame.Angles(0.8, 0, 0)
	elseif expr == "happy" then
		neckR = neckR + math.sin(t * 3 + seed) * 0.06
	elseif expr == "smug" then
		neckR = neckR + 0.14; neckP = neckP - 0.06
		P.ls = P.ls * CFrame.Angles(0.15, 0, -0.55); P.le = P.le * CFrame.Angles(1.5, 0, 0)   -- hand on hip
	end
	-- props: held up in front of the chest (take 19-21: boxes "floated beside the hand"); "show" lifts it higher
	if c.hold and c.hold ~= "" then
		-- VM test of PR #186: "show" at 1.15 brought the gift up over the face in tight shots; lower and out to the side
		local show = c.action == "show"
		-- take 24: every holder had the same "arm out holding a box" pose; at rest the prop is cradled low in front of
		-- the belly (upper arm down, forearm forward), lifted only for "show" or on the holder's own words
		local _, wage, wtalk = wordState(c.words, u)
		local lift = show and 1 or (wtalk and 0.5 * ease(wage / 0.3) or 0)
		P.rs = CFrame.Angles(0.35 + 0.55 * lift + breathe, 0, 0.06 + 0.3 * lift); P.re = CFrame.Angles(1.35 - 0.7 * lift, 0, 0)
	end
	local a = c.action or ""
	if a == "facepalm" then P.rs = CFrame.Angles(2.4, 0, -0.3); P.re = CFrame.Angles(1.6, 0, 0); neckP = neckP + 0.2
	elseif a == "think" then P.rs = CFrame.Angles(1.6, 0, -0.35); P.re = CFrame.Angles(2.0, 0, 0); neckY = neckY + 0.15; neckP = neckP - 0.1
	elseif a == "cry" then P.rs = CFrame.Angles(2.2, 0, -0.35); P.re = CFrame.Angles(1.9, 0, 0); P.ls = CFrame.Angles(2.2, 0, 0.35); P.le = CFrame.Angles(1.9, 0, 0); neckP = neckP + 0.4
	elseif a == "scared" then P.rs = CFrame.Angles(1.1, 0, 0.3); P.re = CFrame.Angles(1.6, 0, 0); P.ls = CFrame.Angles(1.1, 0, -0.3); P.le = CFrame.Angles(1.6, 0, 0); neckP = neckP + 0.1
	elseif a == "look_phone" or a == "check_time" then P.rs = CFrame.Angles(1.0, 0, -0.15); P.re = CFrame.Angles(1.3, 0, 0); neckP = neckP + 0.32
	elseif a == "bow" then P.waist = P.waist * CFrame.Angles(0.45 * pulse(u, 1.4), 0, 0)
	elseif a == "nod" then neckP = neckP + 0.18 * math.max(0, math.sin(u * 7)) * (u < 1.6 and 1 or 0)
	elseif a == "shake" then neckY = neckY + math.sin(u * 14) * 0.25 * (u < 1.4 and 1 or 0) end
	P.neck = CFrame.Angles(-neckP, neckY, neckR)
	r.pose = P
end
local JOINTS = {neck = {"Head", "Neck"}, waist = {"UpperTorso", "Waist"}, rs = {"RightUpperArm", "RightShoulder"},
	ls = {"LeftUpperArm", "LeftShoulder"}, re = {"RightLowerArm", "RightElbow"}, le = {"LeftLowerArm", "LeftElbow"}}
Run.Stepped:Connect(function()
	for _, r in pairs(cast) do
		if r.pose and r.model.Parent then
			for k, cf in pairs(r.pose) do
				local j = JOINTS[k]; local m = j and motor(r.model, j[1], j[2])
				if m then m.Transform = cf end
			end
		end
	end
end)
local t0 = os.clock()
local conn
conn = Run.RenderStepped:Connect(function()
	local t = (os.clock() - t0) * SPEED
	if t >= job.total then
		conn:Disconnect(); print("STUDIO_PLAY_END")
		local endMark = Instance.new("Frame"); endMark.Size = UDim2.fromScale(1, 1); endMark.BackgroundColor3 = C(0, 255, 0); endMark.Parent = gui
		return
	end
	local b = beatAt(t)
	local st = STAGES[b.scene] or STAGES.shop
	local u = t - b.t0
	local rot = CFrame.Angles(0, math.rad(st.face), 0)
	local base = CFrame.new(st.o) * rot
	-- camera: b.cam = {dist, height, x, look_y, push}; push dollies in over the beat
	local k = math.clamp(u / math.max(0.1, b.t1 - b.t0), 0, 1)
	local d = b.cam.dist * (1 - (b.cam.push or 0) * 0.25 * k)
	local camPos = base * Vector3.new(b.cam.x + (b.cam.ax or 0), b.cam.height, d)
	local look = base * Vector3.new(b.cam.x, b.cam.look_y, 0)
	local sway = Vector3.new(math.sin(t * 0.6) * 0.05, math.sin(t * 0.8) * 0.04, 0)
	-- story fx (Mochi 2026-12-07: show what the story says, e.g. the lights flickering)
	local fxn, fu = b.fx or "", u
	local bright, tint, kick = 0, nil, Vector3.zero
	local function n01(a) return (math.noise(a, 7.3) + 0.5) end
	if fxn == "flicker" then
		bright = (n01(t * 9) < 0.45) and -0.18 or 0.1   -- takes 12/15: deeper dips read as black or murky
	elseif fxn == "blackout" then   -- dark, but the lead stays visible in a cold rim light (take 10: frames read as black)
		bright = fu < 0.35 and ((n01(t * 12) < 0.5) and -0.25 or 0) or -0.12   -- take 17: the hook still read murky
		tint = C(170, 190, 255)
	elseif fxn == "thunder" then
		bright = (fu < 0.12 or (fu > 0.22 and fu < 0.3)) and 0.6 or -0.25
		if fu < 0.9 then kick = Vector3.new(math.noise(t * 30, 1), math.noise(t * 30, 2), 0) * 0.35 * (1 - fu / 0.9) end
	elseif fxn == "shake" or fxn == "explosion" then
		local amp = fxn == "explosion" and 0.6 or 0.35
		if fu < 1.2 then kick = Vector3.new(math.noise(t * 25, 3), math.noise(t * 25, 4), 0) * amp * (1 - fu / 1.2) end
		if fxn == "explosion" and fu < 0.25 then bright = 0.5; tint = C(255, 200, 140) end
	elseif fxn == "door_slam" then
		if fu < 0.35 then kick = Vector3.new(0, math.noise(t * 40, 5), 0) * 0.25 * (1 - fu / 0.35) end
	elseif fxn == "alarm" then
		tint = (t % 0.6 < 0.3) and C(255, 120, 120) or nil
	elseif fxn == "glitch" then
		if n01(t * 14) < 0.35 then kick = Vector3.new(math.noise(t * 60, 6), 0, 0) * 0.8; tint = C(170, 255, 255) end
	elseif fxn == "spotlight" then
		bright = -0.2
	end
	cam.CFrame = CFrame.lookAt(camPos + sway + kick, look + kick * 0.5)
	dof.FocusDistance = d
	night.Brightness = bright                                           -- dusk, not dark: faces and feet stay readable
	night.TintColor = tint or (b.night and C(225, 230, 255) or C(255, 255, 255))
	L.ClockTime = b.night and 17.6 or (SOE and 13 or 14.5)
	L.ExposureCompensation = b.night and 0.2 or (SOE and (b.scene == "spawn" and SOE_SPAWN_EXPO or SOE_EXPO) or (b.scene == "spawn" and -0.45 or (b.scene == "shop" and -0.1 or 0)))   -- take 19: the shop read "very dark and muddy red" after the dark wood shelves went in   -- gift takes 4-11: the pale storefront blew out
	L.OutdoorAmbient = b.night and C(150, 155, 180) or (SOE and C(SOE_OUT, SOE_OUT, SOE_OUT + 5) or C(140, 140, 145))
	stageFx(b, base, fxn)
	-- take 23: at night the lead melts into the dark set; a soft key light just in front of them separates them
	rim.Enabled = b.night or fxn == "blackout" or fxn == "flicker"
	local ld = b.chars[1]
	if ld then rimPart.CFrame = base * CFrame.new(ld.x, 6.5, (ld.z or 0) + 4) end
	local seen = {}
	local spk = nil
	for _, c in ipairs(b.chars) do if c.words and #c.words > 0 then spk = c end end
	for _, c in ipairs(b.chars) do
		local r = rigFor(c.id); seen[c.id] = true
		local x, z = c.x, c.z
		local act = c.action or ""
		local turn = math.rad(c.turn or 0)
		-- walking (research 2026-12-09: walk_in "slides"): an eased 1.2 s walk over 8 studs, facing the way they go,
		-- turning to the camera as they arrive; the walk cycle plays only while they move
		local WALK, WD, moving = 1.2, 8, false
		local function lerpA(a0, a1, k) return a0 + (a1 - a0) * k end
		if act == "walk_in" then
			local k = ease(u / WALK); x = x + (1 - k) * WD; moving = u < WALK
			turn = lerpA(math.pi / 2, turn, ease((u - WALK + 0.35) / 0.35))
		elseif act == "walk_out" then
			local s0 = (b.t1 - b.t0) - WALK
			local k = ease((u - s0) / WALK); x = x + k * WD; moving = u >= s0
			turn = lerpA(turn, 3 * math.pi / 2, ease((u - s0) / 0.3))
		end
		if act == "spin" and u < 0.6 then turn = turn + u / 0.6 * math.pi * 2 end
		local shake = (act == "shake" or act == "scared") and math.sin(t * 60) * 0.12 or 0
		local hop = (b.scene == "shop" and c.id == "barry") and 2.4 or 0   -- on a step behind the counter
		if act == "jump" and u < 0.8 then hop = hop + math.sin(u / 0.8 * math.pi) * 3 end
		if c.expr == "shocked" then z = z - 0.6 * ease(u / 0.25) end      -- a startled step back
		if c.expr == "happy" then
			local _, _, tk = wordState(c.words, u)
			if tk then hop = hop + math.abs(math.sin(t * 7)) * 0.12 end   -- bouncy while talking happily
		end
		r.model:PivotTo(base * CFrame.new(x + shake, 3 + hop, z) * CFrame.Angles(0, turn, 0))
		local anim = ({walk_in = "walk", walk_out = "walk", run = "run", jump = "jump", fall = "fall", wave = "wave",
			point = "point", cheer = "cheer", dance = "dance", laugh = "laugh"})[act] or "idle"
		-- take 21: looping emotes all beat long read as "just doing emotes": an emote plays once at the start of the
		-- beat, then the acting layer (gestures, nods, looks) carries the shot
		local EMOTE = {wave = 1.2, point = 1.1, cheer = 1.3, dance = 1.6, laugh = 1.4}
		if EMOTE[anim] and u > EMOTE[anim] then anim = "idle" end
		if (act == "walk_in" or act == "walk_out") and not moving then anim = "idle" end
		if b.scene == "shop" and c.id == "barry" and anim ~= "point" then anim = "idle" end
		play(r, anim, anim == "walk" and SPEED * 0.6 or nil)   -- 8 studs in 1.2 s: the stock cycle at ~60% stops foot sliding
		if not moving then pcall(actPose, r, c, b, u, t, spk, turn) else r.pose = nil end
		hold(r, c.hold)
	end
	for id, r in pairs(cast) do if not seen[id] then r.model.Parent = nil else r.model.Parent = workspace end end
	-- nothing thin stands between the camera and the cast (a lamp post dead centre in the town shots): every
	-- small-footprint set piece in front of the stage line and inside the shot is hidden for this beat
	if b ~= lastBeat then
		lastBeat = b
		local now = {}
		local function inShot(pos, pad)
			local lp = base:PointToObjectSpace(pos)
			return lp.Z > 0.6 and lp.Z < d + 1 and math.abs(lp.X - b.cam.x) < 4 + pad + lp.Z * 0.5
		end
		for _, p in ipairs(smallParts) do if inShot(p.Position, 0) then now[p] = true end end
		-- take 12: a thin pole far behind the obby read as a stray black line in the sky; poles anywhere in view go
		for _, p in ipairs(poles) do
			local lp = base:PointToObjectSpace(p.Position)
			if lp.Z < d + 1 and math.abs(lp.X - b.cam.x) < 6 + math.abs(d - lp.Z) * 0.45 then now[p] = true end
		end
		-- any see-through part (glass, invisible walls, spawn pads) between the camera and the stage line, or around
		-- the camera itself, is hidden whatever its size
		local camPos = base:PointToWorldSpace(Vector3.new(b.cam.x, 0, d))
		for _, p in ipairs(glassy) do
			local lp = base:PointToObjectSpace(p.Position)
			local half = p.Size.Magnitude / 2
			local rel = p.CFrame:PointToObjectSpace(camPos)
			local holdsCam = math.abs(rel.X) <= p.Size.X / 2 + 1 and math.abs(rel.Z) <= p.Size.Z / 2 + 1
			if holdsCam or (lp.Z + half > 0.6 and lp.Z - half < d + 1) then now[p] = true end
		end
		for _, m in ipairs(storeModels) do
			local cf, size = m:GetBoundingBox()
			if inShot(cf.Position, math.max(size.X, size.Z) / 2) then
				for _, q in ipairs(m:GetDescendants()) do if q:IsA("BasePart") then now[q] = true end end
			end
		end
		-- take 23: a hidden wall still cast its shadow, so the close shop shot read "very dark red" while the wider one
		-- was bright: hidden parts stop casting shadows too (restored when they come back)
		for p in pairs(hidden) do if not now[p] then p.LocalTransparencyModifier = 0; p.CastShadow = hidden[p]; hidden[p] = nil end end
		for p in pairs(now) do
			if hidden[p] == nil then hidden[p] = p.CastShadow end
			p.LocalTransparencyModifier = 1; p.CastShadow = false
		end
	end
end)
