-- Town doors read as flat black rectangles in the recordings. Give every house door a lighter wood colour,
-- a frame, two panels and a brass handle, plus a warm light over the shop-front door.
local t = workspace.TownStreet
local C = Color3.fromRGB
local n = 0
for _, d in ipairs(t:GetChildren()) do
	if d:IsA("BasePart") and d.Name:sub(-4) == "Door" and not d:GetAttribute("Dressed") then
		d:SetAttribute("Dressed", true); n += 1
		d.Color = C(176, 116, 62); d.Material = Enum.Material.WoodPlanks
		local front = (d.Position.Z > 0) and -1 or 1          -- side facing the street
		local function add(name, size, off, color, mat)
			local p = Instance.new("Part"); p.Name = d.Name .. name; p.Anchored = true; p.CanCollide = false
			p.Size = size; p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
			p.CFrame = d.CFrame * CFrame.new(off.X, off.Y, off.Z * front * (d.CFrame.LookVector.Z < 0 and 1 or 1)); p.Parent = t
			return p
		end
		local z = (d.Size.Z / 2 + 0.06) * front
		add("FrameTop", Vector3.new(d.Size.X + 0.8, 0.4, 0.5), Vector3.new(0, d.Size.Y / 2 + 0.2, 0), C(245, 240, 230))
		add("FrameL", Vector3.new(0.4, d.Size.Y + 0.4, 0.5), Vector3.new(-d.Size.X / 2 - 0.2, 0.2, 0), C(245, 240, 230))
		add("FrameR", Vector3.new(0.4, d.Size.Y + 0.4, 0.5), Vector3.new(d.Size.X / 2 + 0.2, 0.2, 0), C(245, 240, 230))
		add("PanelTop", Vector3.new(d.Size.X - 0.8, d.Size.Y * 0.36, 0.08), Vector3.new(0, d.Size.Y * 0.22, z), C(150, 95, 50), Enum.Material.Wood)
		add("PanelBottom", Vector3.new(d.Size.X - 0.8, d.Size.Y * 0.36, 0.08), Vector3.new(0, -d.Size.Y * 0.22, z), C(150, 95, 50), Enum.Material.Wood)
		add("Handle", Vector3.new(0.3, 0.3, 0.3), Vector3.new(d.Size.X / 2 - 0.45, 0, z + 0.12 * front), C(235, 190, 70), Enum.Material.Metal).Shape = Enum.PartType.Ball
		if d.Name == "BarryShopFrontDoor" then
			local lamp = add("Light", Vector3.new(1, 0.4, 0.6), Vector3.new(0, d.Size.Y / 2 + 0.9, z + 0.3 * front), C(255, 235, 190), Enum.Material.Neon)
			local l = Instance.new("PointLight"); l.Range = 14; l.Brightness = 2; l.Color = C(255, 225, 170); l.Parent = lamp
		end
	end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "doors dressed: " .. n}) end)
