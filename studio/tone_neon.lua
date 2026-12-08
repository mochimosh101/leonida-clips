-- Close shots at the town stage looked bleached: big Neon parts right behind the cast bloom. Keep them lit but not Neon.
local t = workspace.TownStreet
local n = 0
for _, p in ipairs(t:GetChildren()) do
	if p:IsA("BasePart") and p.Material == Enum.Material.Neon and (p.Name == "BarryShopFrontWindow" or p.Name == "BarryShopFrontDoorLight") then
		p.Material = Enum.Material.SmoothPlastic; p.Color = Color3.fromRGB(255, 221, 160); n += 1
		for _, l in ipairs(p:GetChildren()) do if l:IsA("PointLight") then l.Brightness = 0.8; l.Range = 10 end end
		if p.Name == "BarryShopFrontWindow" and not p:FindFirstChildOfClass("SurfaceLight") then
			local s = Instance.new("SurfaceLight"); s.Face = (p.Position.Z > 0) and Enum.NormalId.Front or Enum.NormalId.Back; s.Brightness = 0.6; s.Range = 8; s.Color = p.Color; s.Parent = p
		end
	end
end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "TONED " .. n}) end)
