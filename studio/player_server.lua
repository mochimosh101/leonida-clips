-- Server half of the Studio story player (ServerScriptService, Play mode). Fetches the job written by
-- skits/studio_job.py from the clipping PC's local server and hands it to the client player.
-- Needs Game Settings > Security > Allow HTTP Requests (or HttpService.HttpEnabled = true in the command bar).
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
Players.CharacterAutoLoads = false
local url = workspace:GetAttribute("StudioJobUrl") or "http://localhost:8766/studio/job.json"   -- 2026-12-23: newer Studio refuses 127.0.0.1
local ok, body = pcall(function() return HttpService:GetAsync(url, true) end)
local v = Instance.new("StringValue"); v.Name = "StudioJob"
v.Value = ok and body or ""
v.Parent = game:GetService("ReplicatedStorage")
print(ok and ("STUDIO_JOB_LOADED " .. #body) or ("STUDIO_JOB_FAILED " .. tostring(body)))
