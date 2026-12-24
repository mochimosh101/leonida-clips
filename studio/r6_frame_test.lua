-- R6 frame-by-frame test (2026-12-23, "Studio rebuild setup.md" step "Test before building anything big").
-- Run once in Studio's command bar (Edit mode, not Play) in barry_world.rbxl, or through Studio MCP execute_luau.
-- It builds one R6 character and one part-built fridge on legs on the spawn street, then defines _G.SP_FRAME(t),
-- which poses everything for time t (seconds) and places the camera. The capture loop calls
--   execute_luau("_G.SP_FRAME(<t>)")  then  screen_capture
-- for t = 0, 1/12, 2/12 ... (50 frames), timing each pair. Nothing here uploads anything.
local Players = game:GetService("Players")
local root = workspace:FindFirstChild("SP_R6Test")
if root then root:Destroy() end
root = Instance.new("Folder"); root.Name = "SP_R6Test"; root.Parent = workspace

-- Rerun 1 (12-24): there is no workspace.Sets; the sets sit in workspace (TownStreet, BarryShop, ...). Stand on the
-- TownStreet floor, found by a raycast down from above its pivot.
local street = workspace:FindFirstChild("TownStreet")
assert(street, "workspace.TownStreet not found")
local piv = street:GetPivot()
local params = RaycastParams.new(); params.FilterType = Enum.RaycastFilterType.Include; params.FilterDescendantsInstances = {street}
local hit = workspace:Raycast(piv.Position + Vector3.new(0, 80, 0), Vector3.new(0, -200, 0), params)
local floorY = hit and hit.Position.Y or piv.Position.Y
local origin = CFrame.new(piv.Position.X, floorY, piv.Position.Z) * (piv - piv.Position)
print("SP_R6TEST floorY=" .. floorY .. (hit and (" on " .. hit.Instance:GetFullName()) or " (no hit, using pivot)"))

-- one R6 character (Kevin's colours), no catalog items, so nothing depends on layered clothing
local desc = Instance.new("HumanoidDescription")
desc.HeadColor = Color3.fromRGB(245, 205, 48); desc.LeftArmColor = desc.HeadColor; desc.RightArmColor = desc.HeadColor
desc.TorsoColor = Color3.fromRGB(13, 105, 172); desc.LeftLegColor = Color3.fromRGB(40, 127, 71); desc.RightLegColor = desc.LeftLegColor
local kid = Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6)
kid.Name = "TestKid"; kid.Parent = root
for _, p in ipairs(kid:GetDescendants()) do if p:IsA("BasePart") then p.Anchored = false end end
kid.HumanoidRootPart.Anchored = true
local motors, ajc = 0, 0
for _, d in ipairs(kid:GetDescendants()) do
	if d:IsA("Motor6D") then motors += 1 elseif d.ClassName == "AnimationConstraint" then ajc += 1 end
end
print("SP_R6TEST rig motors=" .. motors .. " animationconstraints=" .. ajc)

-- stock R6 walk clip, scrubbed by TimePosition (laSenu method)
local hum = kid:FindFirstChildOfClass("Humanoid")
hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None   -- rerun 1: the "TestKid" name tag showed
local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
local walkA = Instance.new("Animation"); walkA.AnimationId = "rbxassetid://180426354"
local walk = animator:LoadAnimation(walkA); walk:Play(0); walk:AdjustSpeed(0)

-- the gag prop: a fridge on two legs, built from parts
local fridge = Instance.new("Model"); fridge.Name = "WalkingFridge"; fridge.Parent = root
local function part(name, size, color, cf)
	local p = Instance.new("Part"); p.Name = name; p.Size = size; p.Color = color; p.Anchored = true
	p.Material = Enum.Material.SmoothPlastic; p.CFrame = cf; p.Parent = fridge; return p
end
local body = part("Body", Vector3.new(3, 5, 2.4), Color3.fromRGB(235, 240, 245), CFrame.new())
local handle = part("Handle", Vector3.new(0.2, 1.6, 0.2), Color3.fromRGB(120, 125, 135), CFrame.new())
local legL = part("LegL", Vector3.new(0.6, 2.2, 0.6), Color3.fromRGB(60, 60, 70), CFrame.new())
local legR = part("LegR", Vector3.new(0.6, 2.2, 0.6), Color3.fromRGB(60, 60, 70), CFrame.new())
local eyeL = part("EyeL", Vector3.new(0.5, 0.5, 0.1), Color3.fromRGB(20, 20, 20), CFrame.new())
local eyeR = part("EyeR", Vector3.new(0.5, 0.5, 0.1), Color3.fromRGB(20, 20, 20), CFrame.new())

local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.FieldOfView = 60

_G.SP_FRAME = function(t)
	-- the kid walks left to right at 6 studs/s (walk rate 6/14.5), the fridge chases 4 studs behind
	local x = -8 + 6 * t
	kid:PivotTo(origin * CFrame.new(x, 3, 2) * CFrame.Angles(0, math.rad(90), 0))
	walk:AdjustSpeed(0); walk.TimePosition = (t * 6 / 14.5) % math.max(walk.Length, 0.1)
	animator:StepAnimations(0)
	local fx = x - 5
	local step = math.sin(t * 9)
	local base = origin * CFrame.new(fx, 0, 2) * CFrame.Angles(0, math.rad(90), 0)
	body.CFrame = base * CFrame.new(0, 4.7 + 0.15 * math.abs(step), 0) * CFrame.Angles(0, 0, math.rad(4 * step))
	handle.CFrame = body.CFrame * CFrame.new(1.25, 0.6, -1.25)
	eyeL.CFrame = body.CFrame * CFrame.new(-0.6, 1.6, -1.25); eyeR.CFrame = body.CFrame * CFrame.new(0.6, 1.6, -1.25)
	legL.CFrame = base * CFrame.new(-0.8, 1.6, 0) * CFrame.Angles(math.rad(30 * step), 0, 0) * CFrame.new(0, -0.5, 0)
	legR.CFrame = base * CFrame.new(0.8, 1.6, 0) * CFrame.Angles(math.rad(-30 * step), 0, 0) * CFrame.new(0, -0.5, 0)
	-- SOE-style three-quarter camera, a little low, tracking the pair
	local mid = origin * CFrame.new(x - 2.5, 3.5, 2)
	cam.CFrame = CFrame.lookAt((mid * CFrame.new(-6, 2.5, -13)).Position, mid.Position)
	return x
end
_G.SP_FRAME(0)
print("SP_R6TEST ready")
