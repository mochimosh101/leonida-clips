-- Keep the town stage (x=170) clear: bench out to x=190, no street lamp within 10 studs of x=170.
local t = workspace.TownStreet
local b = t:FindFirstChild("Store2Bench")
if b then local cf = b:GetBoundingBox(); b:PivotTo(b:GetPivot() + Vector3.new(190 - cf.X, 0, 0)) end
for _, m in ipairs(t:GetChildren()) do
	if m.Name == "StoreLamp" then
		local cf = m:GetBoundingBox()
		if math.abs(cf.X - 170) < 10 then m:PivotTo(m:GetPivot() + Vector3.new(158 - cf.X, 0, 0)) end
	end
end
local xs = {}
for _, m in ipairs(t:GetChildren()) do if m.Name == "StoreLamp" or m.Name == "Store2Bench" then table.insert(xs, m.Name .. "@" .. math.floor(m:GetBoundingBox().X + 0.5)) end end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = table.concat(xs, " ")}) end)
