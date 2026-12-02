--[[
    NotificationServer
    ------------------
    Sends Roblox Experience Notifications through Open Cloud
    (POST /cloud/v2/users/{id}/notifications). The API key is read from a
    Roblox Secret, never from code. Disabled (no-op) until the secret and the
    message ids in Config/NotificationConfig exist.

    Also records the client's opt-in prompt so it is only shown once.
]]

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Module = require(ReplicatedStorage.Shared.Module)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local NotificationConfig = require(ReplicatedStorage.Config.NotificationConfig)

local MemoryStoreService = game:GetService("MemoryStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local RetentionConfig = require(ReplicatedStorage.Config.RetentionConfig)
local GameConfig = require(ReplicatedStorage.Config.GameConfig)
local Rewards = require(ReplicatedStorage.Shared.Rewards)
local ExclusiveRotation = require(ReplicatedStorage.Shared.ExclusiveRotation)

local PlayerDataServer = require(ServerStorage.ServerModules.PlayerDataServer)
local AnalyticsServer = require(ServerStorage.ServerModules.AnalyticsServer)

local oSecret: Secret? = nil

local mNotification = Module()

function mNotification.IsEnabled(self): boolean
    return oSecret ~= nil
end

-- Sends sName to iUserId. tParams maps the message's {param} names to strings.
-- Returns true if Roblox accepted it. Yields; call from a spawned thread.
function mNotification.Send(self, iUserId: number, sName: string, tParams: { [string]: string }?, sLaunchData: string?): boolean
    local tMessage = NotificationConfig.Messages[sName]
    if not oSecret or not tMessage or tMessage.MessageId == "" then return false end
    local tParameters = {}
    for sKey, sValue in tParams or {} do
        tParameters[sKey] = { stringValue = tostring(sValue) }
    end
    local tBody = {
        source = { universe = "universes/" .. NotificationConfig.UniverseId },
        payload = {
            type = "MOMENT",
            messageId = tMessage.MessageId,
            parameters = tParameters,
            joinExperience = { launchData = sLaunchData or sName },
        },
    }
    local bOk, tResponse = pcall(HttpService.RequestAsync, HttpService, {
        Url = `https://apis.roblox.com/cloud/v2/users/{iUserId}/notifications`,
        Method = "POST",
        Headers = {
            ["Content-Type"] = "application/json",
            ["x-api-key"] = oSecret,
        } :: any,
        Body = HttpService:JSONEncode(tBody),
    })
    local bSent = bOk and tResponse.Success
    if not bSent then
        warn(`[Notification] {sName} to {iUserId} failed: {if bOk then tResponse.StatusCode else tResponse}`)
    end
    return bSent
end

-- ===== Scheduled notifications (NotificationConfig.Schedule) =====

local tSchedule = NotificationConfig.Schedule
local SCHEDULED = { "DailyReady", "ParkFull", "NewExclusive" }
local oQueue: MemoryStoreSortedMap? = nil

local function IsConfigured(sName: string): boolean
    local t = NotificationConfig.Messages[sName]
    return oSecret ~= nil and t ~= nil and t.MessageId ~= ""
end

local function QueueKey(iUserId: number, sName: string): string
    return `{iUserId}:{sName}`
end

local function Enqueue(iUserId: number, sName: string, nSendAt: number, tParams: { [string]: string })
    if not oQueue or not IsConfigured(sName) then return end
    local nNow = os.time()
    local nTtl = math.clamp(math.ceil(nSendAt - nNow) + 86400, 60, 45 * 86400)
    local bOk, sErr = pcall(oQueue.SetAsync, oQueue, QueueKey(iUserId, sName), { UserId = iUserId, Name = sName, Params = tParams }, nTtl, nSendAt)
    if not bOk then
        warn("[Notification] queue failed:", sErr)
    end
end

-- Cancels everything queued for a player (they came back).
local function CancelAll(iUserId: number)
    if not oQueue then return end
    for _, sName in SCHEDULED do
        pcall(oQueue.RemoveAsync, oQueue, QueueKey(iUserId, sName))
    end
end

-- Works out what to send a player who just left. Reads data synchronously (profile still loaded).
local function ScheduleFor(oPlayer: Player)
    if not oQueue or not oSecret then return end
    local iUserId = oPlayer.UserId
    local nNow = os.time()
    local iStreak = PlayerDataServer:Get(oPlayer, "DailyStreak") or 0
    local iLast = PlayerDataServer:Get(oPlayer, "LastDailyDay") or 0
    local nIncome = oPlayer:GetAttribute("Income") or 0
    local bVIP = ((PlayerDataServer:Get(oPlayer, "Passes") or {}) :: any).VIP == true

    local tSends = {}
    -- Daily reward ready (the streak continues if they claim tomorrow).
    local iToday = math.floor(nNow / 86400)
    local iNextDay = if iLast == iToday then iStreak + 1 else (if iLast == iToday - 1 then iStreak + 1 else 1)
    local tDaily = RetentionConfig.Daily[((iNextDay - 1) % #RetentionConfig.Daily) + 1]
    local nDailyAt = math.max(nNow + tSchedule.DailyMinHoursAfterLeave * 3600, (iToday + 1) * 86400 + tSchedule.DailyAfterMidnightMinutes * 60)
    table.insert(tSends, { "DailyReady", nDailyAt, { day = tostring(iNextDay), reward = Rewards.Label(tDaily) } })
    -- Park full: offline earnings capped.
    if nIncome > 0 then
        local nFullAt = nNow + (if bVIP then GameConfig.OfflineCapSecondsVIP else GameConfig.OfflineCapSeconds)
        if nFullAt < nDailyAt - tSchedule.ParkFullMinGapHours * 3600 then
            table.insert(tSends, { "ParkFull", nFullAt, {} })
        end
    end
    -- Next limited dino.
    local _, nEndsAt = ExclusiveRotation.Current(nNow)
    if nEndsAt - nNow <= tSchedule.NewExclusiveWithinHours * 3600 then
        local tNext = ExclusiveRotation.Current(nEndsAt + 1)
        table.insert(tSends, { "NewExclusive", nEndsAt + 600, { dino = tNext.Name } })
    end

    task.spawn(function()
        for _, t in tSends do
            Enqueue(iUserId, t[1], t[2], t[3])
        end
    end)
end

-- Sends due notifications. Each entry is claimed with UpdateAsync first so two servers never both send it.
local function PollQueue()
    if not oQueue or not oSecret then return end
    local bOk, tItems = pcall(oQueue.GetRangeAsync, oQueue, Enum.SortDirection.Ascending, 20, nil, { sortKey = os.time() })
    if not bOk or typeof(tItems) ~= "table" then return end
    for _, tItem in tItems do
        local bMine = false
        pcall(oQueue.UpdateAsync, oQueue, tItem.key, function(vOld, nSortKey)
            bMine = false
            if typeof(vOld) ~= "table" or vOld.Claimed then return nil end
            vOld.Claimed = true
            bMine = true
            return vOld, nSortKey
        end, 300)
        if bMine then
            local tValue = tItem.value
            if typeof(tValue) == "table" and typeof(tValue.UserId) == "number" and not Players:GetPlayerByUserId(tValue.UserId) then
                mNotification:Send(tValue.UserId, tValue.Name, tValue.Params, tValue.Name)
            end
            pcall(oQueue.RemoveAsync, oQueue, tItem.key)
        end
    end
end

function mNotification.PlayerRemoving(self, oPlayer: Player)
    if RunService:IsStudio() then return end
    local bOk, sErr = pcall(ScheduleFor, oPlayer)
    if not bOk then
        warn("[Notification] schedule failed:", sErr)
    end
end

function mNotification.StartAsync(self)
    if not oSecret or RunService:IsStudio() then return end
    local bOk, vMap = pcall(MemoryStoreService.GetSortedMap, MemoryStoreService, tSchedule.QueueName)
    if not bOk then return end
    oQueue = vMap
    PlayerDataServer:OnReady(function(oPlayer)
        CancelAll(oPlayer.UserId)
    end)
    while true do
        task.wait(tSchedule.PollSeconds + math.random() * 10)
        local bPolled, sErr = pcall(PollQueue)
        if not bPolled then
            warn("[Notification] poll failed:", sErr)
        end
    end
end

function mNotification.PreloadAsync(self)
    local bOk, vSecret = pcall(HttpService.GetSecret, HttpService, NotificationConfig.SecretName)
    if bOk then
        oSecret = vSecret
    end

    Remote:GetEvent("NotificationPrompted"):OnServerEvent(function(oPlayer: Player, bOptedIn)
        if not PlayerDataServer:IsReady(oPlayer) or PlayerDataServer:Get(oPlayer, "NotificationsPrompted") then return end
        PlayerDataServer:Set(oPlayer, "NotificationsPrompted", true)
        AnalyticsServer:Custom(oPlayer, "NotificationOptIn", if bOptedIn == true then 1 else 0)
    end)
end

return mNotification
