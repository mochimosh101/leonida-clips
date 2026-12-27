local n = 0
for _, p in ipairs(workspace.TownStreet:GetChildren()) do
	if p.Name == "Store3StringLight" and not p:GetAttribute("Lowered") then p.CFrame = p.CFrame - Vector3.new(0, 3.5, 0); p:SetAttribute("Lowered", true); n += 1 end
end
local shop = workspace.BarryShop
local old = shop:FindFirstChild("Store3CounterKeyLight"); if old then old:Destroy() end
local k = Instance.new("Part"); k.Name = "Store3CounterKeyLight"; k.Size = Vector3.new(0.4, 0.4, 0.4); k.Transparency = 1; k.Anchored = true; k.CanCollide = false
k.CFrame = CFrame.new(0, 9.5, -1); k.Parent = shop
local l = Instance.new("PointLight"); l.Range = 12; l.Brightness = 1.5; l.Color = Color3.fromRGB(255, 226, 180); l.Shadows = false; l.Parent = k
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = "string lights lowered: " .. n .. "; counter key light added"}) end)
