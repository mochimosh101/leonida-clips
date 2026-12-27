-- Pull Creator Store models into ServerStorage.StoreModels, scanning every script first (Mochi 2026-12-07):
-- keep scripts that only animate parts (doors, lights, effects); delete anything that uses require(assetId),
-- loadstring, getfenv/setfenv, HttpService, TeleportService, MarketplaceService, obfuscated code, or inserts models.
local IDS = {
	Crate = 182451181, Barrel = 204351788, Rug = 11829259774, Cars = 113700576399250, Fence = 8092188374, Mailbox = 56449011,
	Hydrant = 16650935345, Tent = 341666811, Lantern = 9666312574, StreetLantern = 8990192177, Log = 265431546, Sofa = 13609374179,
	Wardrobe = 123405301, TVStand = 815361091, Stove = 2676405747, DiningTable = 56449509, FlowerPot = 8975295794,
	TrashCan = 18684226685, Nightstand = 120914956799165, Globe = 5139025639, DeskLamp = 1744217931,
}
local BAD = {"require%s*%(%s*%d", "require%s*%(%s*tonumber", "loadstring", "getfenv", "setfenv", "HttpService", "TeleportService",
	"MarketplaceService", "InsertService", "LoadAsset", "GetObjects", "AssetService", "DataStoreService", "MessagingService",
	"string%.reverse", "string%.char%s*%(", "\\%d%d%d?\\%d%d%d?\\%d", "_G%s*%[", "shared%s*%[", "PromptPurchase", "Kick%s*%(", "game:Shutdown"}
local function verdict(src)
	if #src == 0 then return "empty" end
	for _, p in ipairs(BAD) do if src:find(p) then return "bad:" .. p end end
	for line in src:gmatch("[^\n]+") do if #line > 600 then return "bad:obfuscated-long-line" end end
	if #src > 6000 then return "bad:too-long-to-trust" end
	return nil
end
local SS = game:GetService("ServerStorage")
local lib = SS:FindFirstChild("StoreModels") or Instance.new("Folder"); lib.Name = "StoreModels"; lib.Parent = SS
local report = {}
for name, id in pairs(IDS) do
	if lib:FindFirstChild(name) then lib[name]:Destroy() end
	local ok, objs = pcall(function() return game:GetObjects("rbxassetid://" .. id) end)
	if not ok or #objs == 0 then
		table.insert(report, name .. " " .. id .. " LOAD_FAILED " .. tostring(objs))
	else
		local m = Instance.new("Model"); m.Name = name
		for _, o in ipairs(objs) do o.Parent = m end
		local kept, removed, notes = 0, 0, {}
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("LuaSourceContainer") then
				local okS, src = pcall(function() return d.Source end)
				local v = (not okS) and "bad:unreadable" or verdict(src)
				if v then removed += 1; table.insert(notes, d.Name .. "=" .. v); d:Destroy() else kept += 1; table.insert(notes, d.Name .. "=kept(" .. #src .. ")") end
			end
		end
		local parts = 0
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then parts += 1; d.Anchored = true end
			if d:IsA("RemoteEvent") or d:IsA("RemoteFunction") or d:IsA("BindableEvent") or d:IsA("Tool") or d:IsA("HopperBin") then d:Destroy() end
		end
		local size = parts > 0 and m:GetExtentsSize() or Vector3.zero
		m:SetAttribute("StoreAssetId", id)
		m.Parent = lib
		table.insert(report, ("%s %d parts=%d size=%.1fx%.1fx%.1f kept=%d removed=%d %s"):format(name, id, parts, size.X, size.Y, size.Z, kept, removed, table.concat(notes, ",")))
	end
end
local text = table.concat(report, "\n")
print(text)
pcall(function() game:GetService("HttpService"):RequestAsync({Url = "http://10.0.0.62:8898/store_report2.txt", Method = "PUT", Body = text}) end)
