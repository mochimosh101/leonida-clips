-- After the obby was turned, its FINISH sign stood edge-on to the camera (a thin dark line in the sky).
local o = workspace.LavaObby
local s = o:FindFirstChild("FinishSign")
local out = "no FinishSign"
if s then
	s.CFrame = CFrame.new(272, 14, -101.5)
	local g = s:FindFirstChildOfClass("SurfaceGui"); if g then g.Face = Enum.NormalId.Back end
	out = ("FinishSign size %.1fx%.1fx%.1f at (%.0f,%.0f,%.0f)"):format(s.Size.X, s.Size.Y, s.Size.Z, s.Position.X, s.Position.Y, s.Position.Z)
end
local thin = {}
for _, p in ipairs(o:GetDescendants()) do
	if p:IsA("BasePart") and p.Size.Y > 4 and math.min(p.Size.X, p.Size.Z) < 1.2 then table.insert(thin, p.Name .. "@" .. math.floor(p.Position.X) .. "," .. math.floor(p.Position.Z)) end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = out .. " | thin tall parts: " .. table.concat(thin, " ")}) end)
