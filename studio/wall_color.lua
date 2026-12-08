local w = workspace.TownStreet:FindFirstChild("BarryShopFrontWalls")
local out = "no wall"
if w then w.Color = Color3.fromRGB(196, 120, 80); w.Material = Enum.Material.Brick; out = "BarryShopFrontWalls recoloured" end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = out}) end)
