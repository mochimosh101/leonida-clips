-- 14.5-second R6 test scene in the SOE Stories style (2026-12-24). Not a story yet: one gag, staged shot by shot.
-- Run once in Studio's command bar in barry_world.rbxl (Edit mode). It builds the cast and props on TownStreet and
-- defines _G.SP_FRAME(t) (poses everything and places the camera for time t, seconds). The capture loop calls
-- _G.SP_FRAME(i / 30) for i = 0..434 and captures the viewport after each call (portrait display, 1200x1920).
-- _G.SP_SHOTS lists the shots for the edit. Narration, for the voice track added afterwards:
--   0.0  "In THIS town, every sneeze drops something GIANT from the sky."
--   3.4  "Kevin sneezed."
--   5.4  "A rubber duck the size of a bus."
--   7.4  "Everyone thought it was hilarious..."
--   9.4  "until Barry worked out who has hay fever."
--  11.6  "Kevin... achoo!"
local Players = game:GetService("Players")
local old = workspace:FindFirstChild("SP_Scene"); if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "SP_Scene"; root.Parent = workspace

-- ground: TownStreet's road (rerun 1 found it at Workspace.TownStreet.Road)
local street = assert(workspace:FindFirstChild("TownStreet"), "workspace.TownStreet not found")
local piv = street:GetPivot()
local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = {street}
local hit = workspace:Raycast(piv.Position + Vector3.new(0, 80, 0), Vector3.new(0, -200, 0), rp)
local floorY = hit and hit.Position.Y or piv.Position.Y
local O = CFrame.new(piv.Position.X, floorY, piv.Position.Z) * (piv - piv.Position)   -- street origin on the road
local function at(x, z, yaw) return O * CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw or 0), 0) end
-- yaw (degrees) that turns someone at (x, z) to face (tx, tz). A Roblox yaw of 0 faces -Z, which is toward every
-- camera in this scene (take 1 had everyone at 180, so the close-ups showed the backs of heads).
local function toward(x, z, tx, tz) return math.deg(math.atan2(-(tx - x), -(tz - z))) end

local CLIPS = {idle = 180435571, walk = 180426354, cheer = 129423030, laugh = 129423131, point = 128853357,
	jump = 125750702, wave = 128777973}

local function weld(part, host)
	local w = Instance.new("WeldConstraint"); w.Part0 = host; w.Part1 = part; w.Parent = part
end
local function deco(model, host, name, size, color, offset, shape)
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color; p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic; p.Massless = true; p.CastShadow = true
	if shape then p.Shape = shape end
	p.CFrame = model[host].CFrame * offset; p.Parent = model; weld(p, model[host]); return p
end

-- R6 actor: plain body colours + our own parts (no catalog items). Feet on the road: R6 HRP centre is 3 studs up,
-- and we set HumanoidRootPart.CFrame directly (rerun 2: PivotTo on this rig sank him 1.4 studs into the road).
local cast = {}
local function actor(id, skin, shirt, pants, dress)
	local d = Instance.new("HumanoidDescription")
	d.HeadColor = skin; d.LeftArmColor = skin; d.RightArmColor = skin; d.TorsoColor = shirt
	d.LeftLegColor = pants; d.RightLegColor = pants
	local m = Players:CreateHumanoidModelFromDescriptionAsync(d, Enum.HumanoidRigType.R6)
	m.Name = id; m.Parent = root
	local hum = m:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	m.HumanoidRootPart.CFrame = at(0, 0) * CFrame.new(0, 3, 0)
	if dress then dress(m) end
	if not m.Head:FindFirstChild("face") then   -- take 1: plain heads. Studio's own default face texture.
		local f = Instance.new("Decal"); f.Name = "face"; f.Face = Enum.NormalId.Front
		f.Texture = "rbxasset://textures/face.png"; f.Parent = m.Head
	end
	for _, p in ipairs(m:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = false end end
	m.HumanoidRootPart.Anchored = true
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local tracks = {}
	for name, aid in pairs(CLIPS) do
		local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. aid
		local tr = animator:LoadAnimation(a); tr:Play(0); tr:AdjustSpeed(0); tr:AdjustWeight(0); tracks[name] = tr
	end
	local neck = m.Torso:FindFirstChild("Neck")
	cast[id] = {m = m, hrp = m.HumanoidRootPart, animator = animator, tracks = tracks, neck = neck, neck0 = neck and neck.C0}
	return cast[id]
end
local C = Color3.fromRGB
local function hat(color, band) return function(m)
	deco(m, "Head", "HatBrim", Vector3.new(2.2, 0.15, 2.2), color, CFrame.new(0, 0.62, 0), Enum.PartType.Cylinder).CFrame =
		m.Head.CFrame * CFrame.new(0, 0.62, 0) * CFrame.Angles(0, 0, math.rad(90))
	deco(m, "Head", "HatTop", Vector3.new(1.3, 0.9, 1.3), color, CFrame.new(0, 1.05, 0))
	if band then deco(m, "Head", "HatBand", Vector3.new(1.32, 0.18, 1.32), band, CFrame.new(0, 0.75, 0)) end
end end

local kevin = actor("Kevin", C(245, 205, 48), C(13, 105, 172), C(40, 127, 71), function(m)
	deco(m, "Head", "Cap", Vector3.new(1.25, 0.45, 1.25), C(196, 40, 28), CFrame.new(0, 0.72, 0))
	deco(m, "Head", "CapBill", Vector3.new(1.2, 0.12, 0.7), C(196, 40, 28), CFrame.new(0, 0.55, -0.85))
end)
local barry = actor("Barry", C(234, 184, 146), C(245, 245, 245), C(40, 40, 50), function(m)
	hat(C(40, 160, 70), C(250, 210, 40))(m)
	deco(m, "Torso", "Apron", Vector3.new(1.7, 1.9, 0.12), C(40, 150, 70), CFrame.new(0, -0.1, -0.52))
	deco(m, "Torso", "Badge", Vector3.new(0.6, 0.25, 0.05), C(250, 210, 40), CFrame.new(0.45, 0.45, -0.6))
	deco(m, "Head", "Moustache", Vector3.new(1.1, 0.22, 0.06), C(110, 70, 40), CFrame.new(0, -0.18, -0.6))   -- take 2: thicker read as a nose in profile
	deco(m, "Head", "Mark", Vector3.new(0.35, 0.9, 0.35), C(255, 230, 0), CFrame.new(0, 2.4, 0))
	deco(m, "Head", "MarkDot", Vector3.new(0.35, 0.35, 0.35), C(255, 230, 0), CFrame.new(0, 1.7, 0))
end)
local townsfolk = {
	actor("Gran", C(240, 200, 170), C(160, 90, 170), C(90, 60, 110), function(m)
		deco(m, "Head", "Bun", Vector3.new(0.8, 0.8, 0.8), C(220, 220, 225), CFrame.new(0, 0.75, 0.3), Enum.PartType.Ball) end),
	actor("Chef", C(140, 95, 70), C(250, 250, 250), C(60, 60, 60), function(m)
		deco(m, "Head", "ChefHat", Vector3.new(1.1, 1.0, 1.1), C(255, 255, 255), CFrame.new(0, 1.0, 0)) end),
	actor("Skater", C(250, 215, 180), C(240, 120, 30), C(30, 30, 90), function(m)
		deco(m, "Head", "Hair", Vector3.new(1.25, 0.5, 1.25), C(40, 200, 220), CFrame.new(0, 0.7, 0.1)) end),
	actor("Mayor", C(200, 150, 110), C(20, 20, 30), C(20, 20, 30), function(m)
		deco(m, "Head", "TopHat", Vector3.new(1.0, 1.3, 1.0), C(15, 15, 20), CFrame.new(0, 1.2, 0))
		deco(m, "Torso", "Sash", Vector3.new(0.3, 2.2, 0.12), C(200, 30, 40), CFrame.new(0.3, 0, -0.52) * CFrame.Angles(0, 0, math.rad(35))) end),
}

-- the gag prop: a bus-sized rubber duck built from parts
local duck = Instance.new("Model"); duck.Name = "GiantDuck"; duck.Parent = root
local function dp(name, size, color, shape)
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color; p.Anchored = true; p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic; p.Shape = shape or Enum.PartType.Ball; p.Parent = duck; return p
end
local dBody = dp("Body", Vector3.new(14, 11, 18), C(255, 215, 0))
local dHead = dp("Head", Vector3.new(8, 8, 8), C(255, 215, 0))
local dBeak = dp("Beak", Vector3.new(4, 1.6, 3.5), C(255, 130, 20), Enum.PartType.Block)
local dEyeL = dp("EyeL", Vector3.new(1.1, 1.1, 1.1), C(20, 20, 20))
local dEyeR = dp("EyeR", Vector3.new(1.1, 1.1, 1.1), C(20, 20, 20))
local function placeDuck(cf, scale)
	scale = scale or 1
	dBody.Size = Vector3.new(14, 11, 18) * scale; dHead.Size = Vector3.new(8, 8, 8) * scale
	dBeak.Size = Vector3.new(4, 1.6, 3.5) * scale; dEyeL.Size = Vector3.new(1.1, 1.1, 1.1) * scale; dEyeR.Size = dEyeL.Size
	dBody.CFrame = cf * CFrame.new(0, 5.5 * scale, 0)
	dHead.CFrame = cf * CFrame.new(0, 12.5 * scale, -6 * scale)
	dBeak.CFrame = cf * CFrame.new(0, 11.5 * scale, -10.6 * scale)
	dEyeL.CFrame = cf * CFrame.new(-2.2 * scale, 14 * scale, -9.4 * scale); dEyeR.CFrame = cf * CFrame.new(2.2 * scale, 14 * scale, -9.4 * scale)
end
-- the sneeze cloud
local puffs = {}
for i = 1, 7 do
	local p = Instance.new("Part"); p.Shape = Enum.PartType.Ball; p.Anchored = true; p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic; p.Color = C(240, 248, 255); p.Transparency = 1; p.Parent = root; puffs[i] = p
end

local function smooth(a, b, t) t = math.clamp((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) end
local function pose(r, cf, clip, clipT, rate)
	r.hrp.CFrame = cf * CFrame.new(0, 3, 0)
	for name, tr in pairs(r.tracks) do
		if name == clip then
			tr:AdjustWeight(1, 0); tr.TimePosition = ((clipT or 0) * (rate or 1)) % math.max(tr.Length, 0.05)
		else
			tr:AdjustWeight(0, 0)
		end
	end
	r.animator:StepAnimations(0)
	if r.neck then r.neck.C0 = r.neck0 end
end
local function nod(r, deg) if r.neck then r.neck.C0 = r.neck0 * CFrame.Angles(math.rad(deg), 0, 0) end end

local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
local function shot(fov, from, to, shake)
	cam.FieldOfView = fov
	local s = shake and Vector3.new(math.noise(os.clock() * 0 + shake * 7, 1) , math.noise(shake * 7, 2), 0) * 0.6 or Vector3.zero
	cam.CFrame = CFrame.lookAt(O * from + s, O * to)
end

-- Take 3 timeline (2026-12-24): retimed to the narration as the Edge voices actually speak it (take 1's voice track ran
-- 1.5-2 s behind the picture, so the reviewer saw "sneeze" captions over nothing happening). Lines start at
-- 0.0, 3.4, 5.4, 7.4, 9.4 and 11.6 s; each event lands on its word.
_G.SP_SHOTS = {
	{0.0, 1.8, "wide high: street with the townsfolk"}, {1.8, 3.9, "medium: Kevin's nose twitches"},
	{3.9, 4.9, "close-up: Kevin sneezes"}, {4.9, 6.6, "low angle: the duck falls"},
	{6.6, 7.6, "wide: the duck lands, everyone jumps"}, {7.6, 9.3, "reaction: the townsfolk laugh and point"},
	{9.3, 11.6, "Barry walks in and points at Kevin"}, {11.6, 14.5, "two-shot: Kevin sneezes again, a duck lands on Barry"},
}
local SNEEZE1, FALL0, LAND, SNEEZE2, DUCK2 = 4.4, 4.9, 6.6, 12.9, 13.05

_G.SP_FRAME = function(t)
	-- the crowd walks across the street until the duck lands, jumps, then laughs at Kevin
	local spots = {{-9, 6, 90}, {8, 5, 270}, {-5, 10, 120}, {6, 11, 230}}
	for i, r in ipairs(townsfolk) do
		local sp = spots[i]
		local dir = sp[3] < 180 and 1 or -1
		local x1 = sp[1] + dir * 2.2 * LAND
		if t < LAND then
			pose(r, at(sp[1] + dir * 2.2 * t, sp[2], dir > 0 and -90 or 90), "walk", t, 2.2 / 14.5 * 10)
		elseif t < 7.5 then
			pose(r, at(x1, sp[2], toward(x1, sp[2], 2, 20)), "jump", t - LAND)          -- startled by the duck
		else
			pose(r, at(x1, sp[2], toward(x1, sp[2], 0, 0)), (i % 2 == 0) and "point" or "laugh", t - 7.5)   -- at Kevin
		end
	end
	-- Kevin: idle, nose twitch (head back) on "Kevin sneezed", sneeze (head snaps forward), again on "achoo"
	pose(kevin, at(0, 0, 0), "idle", t)
	local back = smooth(3.4, 4.2, t) * (1 - smooth(SNEEZE1 - 0.15, SNEEZE1, t))
		+ smooth(12.0, 12.7, t) * (1 - smooth(SNEEZE2 - 0.15, SNEEZE2, t))
	local fwd = smooth(SNEEZE1 - 0.15, SNEEZE1, t) * (1 - smooth(SNEEZE1 + 0.25, SNEEZE1 + 0.8, t))
		+ smooth(SNEEZE2 - 0.15, SNEEZE2, t) * (1 - smooth(SNEEZE2 + 0.25, SNEEZE2 + 0.8, t))
	nod(kevin, -12 * back + 12 * fwd)   -- take 2: 28 deg forward hid his eyes under the cap
	for i, p in ipairs(puffs) do   -- the cloud blows out to his side and is gone before the next shot
		local u = (t >= SNEEZE1 + 0.05 and t < SNEEZE1 + 0.5) and (t - SNEEZE1 - 0.05) / 0.45
			or ((t >= SNEEZE2 + 0.05 and t < SNEEZE2 + 0.6) and (t - SNEEZE2 - 0.05) / 0.55 or nil)
		if u then
			local a = i * 0.9
			p.Size = Vector3.one * (0.4 + 1.0 * u); p.Transparency = 0.25 + 0.75 * u
			p.CFrame = kevin.m.Head.CFrame * CFrame.new(1.2 + 2.2 * u + math.cos(a) * 0.5 * u, -0.3 + math.sin(a) * 0.5 * u, -1.2 - 2.0 * u)
		else
			p.Transparency = 1
		end
	end
	-- Barry walks in on "until Barry", points at Kevin, then the second duck lands on his head and knocks him down
	if t < 9.3 then
		pose(barry, at(-14, -2, toward(-14, -2, 0, 0)), "idle", t)
	elseif t < 10.1 then
		pose(barry, at(-14 + 10 * smooth(9.3, 10.1, t), -2, -90), "walk", t, 0.8)
	elseif t < DUCK2 + 0.35 then
		pose(barry, at(-4, -1, toward(-4, -1, 0, -4)), "point", t - 10.1)   -- three-quarters to camera, not profile
	else
		local k = smooth(DUCK2 + 0.35, DUCK2 + 0.6, t)                        -- flattened: he tips over backwards
		pose(barry, at(-4, -1, toward(-4, -1, -1, -11)) * CFrame.Angles(math.rad(-70) * k, 0, 0), "jump", 0)
	end
	-- the big duck: falls on "a rubber duck", hits on "bus" with a squash; the second one (bigger than Barry) drops on him
	local fall = smooth(FALL0, LAND, t) ^ 1.6
	local squash = (t > LAND and t < LAND + 0.5) and (1 - 0.12 * math.sin((t - LAND) / 0.5 * math.pi)) or 1
	placeDuck(at(2, 20, 20) * CFrame.new(0, 90 * (1 - fall), 0), squash)
	if t >= DUCK2 then
		local d = smooth(DUCK2, DUCK2 + 0.35, t)
		placeDuck(at(-4.5, -1.5, 15) * CFrame.new(0, 30 * (1 - d), 0), 0.38)
	end
	-- camera, shot by shot (SOE: low and three-quarter angles, a new shot every 1-2 s). Every shot drifts a little
	-- (take 1 review: static shots read as frozen frames).
	local function push(a, b) return smooth(a, b, t) end
	if t < 1.8 then shot(60, Vector3.new(-6 + t, 14 - t, -22 + 1.5 * t), Vector3.new(0, 2, 4))
	elseif t < 3.9 then shot(55, Vector3.new(2, 4.2, -8 + 1.6 * push(1.8, 3.9)), Vector3.new(0, 4, 0))
	elseif t < 4.9 then shot(45, Vector3.new(0.8, 4.0, -4.6 + 0.4 * push(3.9, 4.9)), Vector3.new(0, 5.2, 0))   -- head below the caption
	elseif t < LAND then shot(65, Vector3.new(-2, 1.2, -9), Vector3.new(2, 30 * (1 - fall) + 10, 20))
	elseif t < 7.6 then shot(65, Vector3.new(10, 9, -20), Vector3.new(1, 5, 10), t < LAND + 0.6 and t or nil)
	elseif t < 9.3 then shot(65, Vector3.new(8 - push(7.6, 9.3), 6, -6 + 1.5 * push(7.6, 9.3)), Vector3.new(0, 3.5, 8))   -- Kevin out of frame
	elseif t < 11.6 then shot(55, Vector3.new(1, 4.8, -11 + 1.5 * push(9.3, 11.6)), Vector3.new(-2, 3.8, -0.5))  -- Barry and Kevin both in
	else shot(58, Vector3.new(-1, 5, -12 + 1.0 * push(11.6, 12.9)), Vector3.new(-2, 4.5, 0), (t > DUCK2 + 0.35 and t < DUCK2 + 0.9) and t or nil) end
end
_G.SP_FRAME(0)
-- one still per shot, for checking before a full capture: _G.SP_FRAME(t) for each t in _G.SP_STILLS
_G.SP_STILLS = {0.9, 3.0, 4.45, 5.9, 6.8, 8.6, 10.6, 13.6}
print("SP_SCENE ready: 14.5 s, 435 frames at 30 fps; stills at 0.9 3.0 4.45 5.9 6.8 8.6 10.6 13.6")
