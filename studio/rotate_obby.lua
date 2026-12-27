-- Turn the lava obby so the course runs away from the camera (toward -z) from the stage at (272, 4, 0),
-- like every other set. Run once (guarded by an attribute).
local o = workspace:FindFirstChild("LavaObby")
if o and not o:GetAttribute("FacesMinusZ") then
	local P = Vector3.new(272, 0, 0)
	local T = CFrame.new(P) * CFrame.Angles(0, math.rad(90), 0) * CFrame.new(-P)
	for _, d in ipairs(o:GetDescendants()) do if d:IsA("BasePart") then d.CFrame = T * d.CFrame end end
	local lava = o:FindFirstChild("Lava")
	if lava then lava.Size = Vector3.new(120, 1, 100); lava.CFrame = CFrame.new(272, 0.5, -44) * CFrame.Angles(0, math.rad(90), 0) end
	o:SetAttribute("FacesMinusZ", true)
end
print("OBBY_ROTATED", o and o:GetAttribute("FacesMinusZ"))
