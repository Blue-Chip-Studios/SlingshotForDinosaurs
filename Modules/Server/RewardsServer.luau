--[[
    RewardsServer
    -------------
    Progress rewards that give players a reason to stay and to come back:
      * Playtime gifts (RetentionConfig.PlaytimeGifts): minutes played per UTC day,
        counted here; ClaimPlaytime(index) once a gift's minutes are reached.
      * Index milestones (RetentionConfig.IndexMilestones): ClaimIndexReward(count).
      * Group perks (SocialConfig): a daily chest (ClaimGroupChest) and the group pet,
        granted as soon as membership is seen (SocialServer sets GroupMember).
    Every grant goes through RetentionServer:Grant; the client only asks.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Module = require(ReplicatedStorage.Shared.Module)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local RetentionConfig = require(ReplicatedStorage.Config.RetentionConfig)
local SocialConfig = require(ReplicatedStorage.Config.SocialConfig)
local Rewards = require(ReplicatedStorage.Shared.Rewards)

local PlayerDataServer = require(ServerStorage.ServerModules.PlayerDataServer)
local AnalyticsServer = require(ServerStorage.ServerModules.AnalyticsServer)
local RetentionServer = require(ServerStorage.ServerModules.RetentionServer)
local PetServer = require(ServerStorage.ServerModules.PetServer)

local TICK = 5 -- seconds between playtime saves
local MAX_DAY_SECONDS = 24 * 3600

local tBusy: { [Player]: boolean } = {}

local function RollPlaytimeDay(oPlayer: Player)
    local iDay = Rewards.Today()
    if (PlayerDataServer:Get(oPlayer, "PlaytimeDay") or 0) ~= iDay then
        PlayerDataServer:Set(oPlayer, "PlaytimeDay", iDay)
        PlayerDataServer:Set(oPlayer, "PlaytimeSeconds", 0)
        PlayerDataServer:Set(oPlayer, "PlaytimeClaimed", {})
    end
end

-- Wraps a claim handler: one claim at a time per player, data loaded.
local function Guard(fn)
    return function(oPlayer: Player, ...)
        if tBusy[oPlayer] or not PlayerDataServer:IsReady(oPlayer) then return { Ok = false } end
        tBusy[oPlayer] = true
        local bOk, tResult = pcall(fn, oPlayer, ...)
        tBusy[oPlayer] = nil
        if not bOk then
            warn("[Rewards] claim failed:", tResult)
            return { Ok = false }
        end
        return tResult
    end
end

local function GrantGroupPet(oPlayer: Player)
    if oPlayer:GetAttribute("GroupMember") and PlayerDataServer:IsReady(oPlayer)
        and not PetServer:Owns(oPlayer, SocialConfig.GroupPet) then
        RetentionServer:Grant(oPlayer, { Kind = "Pet", Pet = SocialConfig.GroupPet }, "GroupPet")
        Remote:GetEvent("Announcement"):FireClient(oPlayer, { Text = "Thanks for joining the group! Club Compy pet unlocked!", Kind = "Purchase" })
    end
end

local mRewards = Module()

function mRewards.PreloadAsync(self)
    Remote:GetFunction("ClaimPlaytime"):OnServerInvoke(Guard(function(oPlayer: Player, iIndex)
        if typeof(iIndex) ~= "number" then return { Ok = false } end
        local tGift = RetentionConfig.PlaytimeGifts[iIndex]
        if not tGift then return { Ok = false } end
        RollPlaytimeDay(oPlayer)
        local sKey = tostring(iIndex)
        if (PlayerDataServer:Get(oPlayer, "PlaytimeClaimed") or {})[sKey] then return { Ok = false, Reason = "Claimed" } end
        if (PlayerDataServer:Get(oPlayer, "PlaytimeSeconds") or 0) < tGift.Minutes * 60 then return { Ok = false, Reason = "NotDone" } end
        PlayerDataServer:Update(oPlayer, "PlaytimeClaimed", function(t)
            t = t or {}
            t[sKey] = true
            return t
        end)
        AnalyticsServer:Custom(oPlayer, "PlaytimeGift", tGift.Minutes)
        return { Ok = true, Got = RetentionServer:Grant(oPlayer, tGift.Reward, "PlaytimeGift") }
    end))

    Remote:GetFunction("ClaimIndexReward"):OnServerInvoke(Guard(function(oPlayer: Player, iCount)
        if typeof(iCount) ~= "number" then return { Ok = false } end
        for _, tMilestone in RetentionConfig.IndexMilestones do
            if tMilestone.Count == iCount then
                local sKey = tostring(iCount)
                if (PlayerDataServer:Get(oPlayer, "IndexRewardsClaimed") or {})[sKey] then return { Ok = false, Reason = "Claimed" } end
                if Rewards.IndexCount(PlayerDataServer:Get(oPlayer, "Index")) < iCount then return { Ok = false, Reason = "NotDone" } end
                PlayerDataServer:Update(oPlayer, "IndexRewardsClaimed", function(t)
                    t = t or {}
                    t[sKey] = true
                    return t
                end)
                AnalyticsServer:Custom(oPlayer, "IndexMilestone", iCount)
                return { Ok = true, Got = RetentionServer:Grant(oPlayer, tMilestone.Reward, "IndexMilestone") }
            end
        end
        return { Ok = false }
    end))

    -- The client opened the starter pack popup (counted so it stops after a few sessions).
    local tOfferShown: { [Player]: boolean } = {}
    Players.PlayerRemoving:Connect(function(oPlayer) tOfferShown[oPlayer] = nil end)
    Remote:GetEvent("StarterOfferShown"):OnServerEvent(function(oPlayer: Player)
        if tOfferShown[oPlayer] or not PlayerDataServer:IsReady(oPlayer) then return end
        tOfferShown[oPlayer] = true
        PlayerDataServer:Set(oPlayer, "StarterOfferShown", (PlayerDataServer:Get(oPlayer, "StarterOfferShown") or 0) + 1)
        AnalyticsServer:Custom(oPlayer, "StarterOfferShown", 1)
    end)

    Remote:GetFunction("ClaimGroupChest"):OnServerInvoke(Guard(function(oPlayer: Player)
        if not oPlayer:GetAttribute("GroupMember") then return { Ok = false, Reason = "NotMember" } end
        local iDay = Rewards.Today()
        if (PlayerDataServer:Get(oPlayer, "GroupChestDay") or 0) == iDay then return { Ok = false, Reason = "Claimed" } end
        PlayerDataServer:Set(oPlayer, "GroupChestDay", iDay)
        local tGot = {}
        for _, tReward in SocialConfig.GroupChest do
            table.insert(tGot, RetentionServer:Grant(oPlayer, tReward, "GroupChest"))
        end
        AnalyticsServer:Custom(oPlayer, "GroupChest", 1)
        return { Ok = true, Got = table.concat(tGot, " + ") }
    end))
end

function mRewards.StartAsync(self)
    PlayerDataServer:OnReady(function(oPlayer)
        RollPlaytimeDay(oPlayer)
        GrantGroupPet(oPlayer)
        oPlayer:GetAttributeChangedSignal("GroupMember"):Connect(function()
            GrantGroupPet(oPlayer)
        end)
    end)
    Players.PlayerRemoving:Connect(function(oPlayer)
        tBusy[oPlayer] = nil
    end)

    while true do
        task.wait(TICK)
        for _, oPlayer in Players:GetPlayers() do
            if PlayerDataServer:IsReady(oPlayer) then
                RollPlaytimeDay(oPlayer)
                local n = PlayerDataServer:Get(oPlayer, "PlaytimeSeconds") or 0
                if n < MAX_DAY_SECONDS then
                    PlayerDataServer:Set(oPlayer, "PlaytimeSeconds", n + TICK)
                end
            end
        end
    end
end

return mRewards
