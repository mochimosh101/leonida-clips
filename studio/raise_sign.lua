local s = workspace.LavaObby:FindFirstChild("FinishSign")
local out = "no sign"
if s then s.CFrame = CFrame.new(272, 22, -101.5); out = ("FinishSign at y=%.0f"):format(s.Position.Y) end
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/move.txt", Method = "PUT", Body = out}) end)
