--[[
    ReferralServer
    --------------
    Invite rewards (SocialConfig.Referral). A friend invite carries the inviter in
    Player:GetJoinData().ReferredByPlayerId. When a brand-new player arrives that way:
      1. ReferredBy is saved on the new player.
      2. Once they have made QualifyLaunches launches, they count: the new player gets
         NewPlayerReward and the inviter gets PerFriendReward (+ any milestone reward).
         The inviter is credited directly if they are in this server, otherwise through
         a ProfileStore message that is delivered when they next play.
    Each friend counts once (Referrals[userId]); a player counts for one inviter only.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Module = require(ReplicatedStorage.Shared.Module)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local SocialConfig = require(ReplicatedStorage.Config.SocialConfig)
local ProfileConfig = require(ReplicatedStorage.Config.ProfileConfig)
local ProfileStore = require(ReplicatedStorage.External.ProfileStore)

local PlayerDataServer = require(ServerStorage.ServerModules.PlayerDataServer)
local AnalyticsServer = require(ServerStorage.ServerModules.AnalyticsServer)
local RetentionServer = require(ServerStorage.ServerModules.RetentionServer)

local tCfg = SocialConfig.Referral
local oStore = ProfileStore.New(ProfileConfig.StoreName, ProfileConfig.ProfileTemplate)
local tCrediting: { [Player]: boolean } = {}

local function Announce(oPlayer: Player, sText: string)
    Remote:GetEvent("Announcement"):FireClient(oPlayer, { Text = sText, Kind = "Purchase" })
end

local function CountReferrals(oPlayer: Player): number
    local n = 0
    for _ in PlayerDataServer:Get(oPlayer, "Referrals") or {} do
        n += 1
    end
    return n
end

local mReferral = Module()

-- Credits oInviter for the friend iFriendId (in this server, or via a delivered message).
function mReferral.ApplyReferral(self, oInviter: Player, iFriendId: number, sFriendName: string)
    local sKey = tostring(iFriendId)
    if (PlayerDataServer:Get(oInviter, "Referrals") or {})[sKey] then return end
    PlayerDataServer:Update(oInviter, "Referrals", function(t)
        t = t or {}
        t[sKey] = os.time()
        return t
    end)
    local iCount = CountReferrals(oInviter)
    local sGot = RetentionServer:Grant(oInviter, tCfg.PerFriendReward, "Referral")
    for _, tMilestone in tCfg.Milestones do
        if tMilestone.Count == iCount then
            sGot ..= ` + {iCount} friends bonus: ` .. RetentionServer:Grant(oInviter, tMilestone.Reward, "ReferralMilestone")
        end
    end
    AnalyticsServer:Custom(oInviter, "ReferralCredited", iCount)
    Announce(oInviter, `{sFriendName} joined from your invite! You got {sGot}`)
end

local function TryCredit(oPlayer: Player)
    if tCrediting[oPlayer] or PlayerDataServer:Get(oPlayer, "ReferralCredited") then return end
    local iInviter = PlayerDataServer:Get(oPlayer, "ReferredBy") or 0
    if iInviter <= 0 or (PlayerDataServer:Get(oPlayer, "TotalLaunches") or 0) < tCfg.QualifyLaunches then return end
    tCrediting[oPlayer] = true
    local oInviter = Players:GetPlayerByUserId(iInviter)
    local bDelivered = false
    if oInviter and PlayerDataServer:IsReady(oInviter) then
        mReferral:ApplyReferral(oInviter, oPlayer.UserId, oPlayer.DisplayName)
        bDelivered = true
    else
        -- MessageAsync returns false (not an error) while the server is closing: check both.
        local bOk, bSent = pcall(oStore.MessageAsync, oStore, ProfileConfig.Prefix .. iInviter,
            { Type = "Referral", From = oPlayer.UserId, Name = oPlayer.DisplayName })
        bDelivered = bOk and bSent ~= false
    end
    if bDelivered and oPlayer.Parent == Players then
        PlayerDataServer:Set(oPlayer, "ReferralCredited", true)
        local sGot = RetentionServer:Grant(oPlayer, tCfg.NewPlayerReward, "Referred")
        Announce(oPlayer, `Friend bonus for joining from an invite: {sGot}!`)
    end
    tCrediting[oPlayer] = nil
end

function mReferral.StartAsync(self)
    PlayerDataServer:OnReady(function(oPlayer)
        if (PlayerDataServer:Get(oPlayer, "ReferredBy") or 0) > 0 then return end
        local bOk, tJoin = pcall(oPlayer.GetJoinData, oPlayer)
        local iInviter = bOk and typeof(tJoin) == "table" and tonumber(tJoin.ReferredByPlayerId) or 0
        if iInviter and iInviter > 0 and iInviter ~= oPlayer.UserId
            and (PlayerDataServer:Get(oPlayer, "TotalLaunches") or 0) <= tCfg.NewPlayerMaxLaunches then
            PlayerDataServer:Set(oPlayer, "ReferredBy", iInviter)
        end
    end)

    PlayerDataServer:OnMessage(function(oPlayer, tMessage)
        if typeof(tMessage) == "table" and tMessage.Type == "Referral" and typeof(tMessage.From) == "number" then
            mReferral:ApplyReferral(oPlayer, tMessage.From, tostring(tMessage.Name or "A friend"))
        end
    end)

    Players.PlayerRemoving:Connect(function(oPlayer)
        tCrediting[oPlayer] = nil
    end)

    while true do
        task.wait(10)
        for _, oPlayer in Players:GetPlayers() do
            if PlayerDataServer:IsReady(oPlayer) then
                task.spawn(TryCredit, oPlayer)
            end
        end
    end
end

return mReferral
