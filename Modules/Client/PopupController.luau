--[[
    PopupController
    ---------------
    Opens a screen on its own at the right moment. Every popup waits for the shared idle slot
    (SocialController:WaitUntilIdle: never mid-launch, and at most one popup every 2 minutes):
      * Daily reward: on join for returning players whose reward is ready, and for new players
        right after the tutorial ends (their first claim shows "come back tomorrow for X").
      * Starter pack: once per session, for at most MonetizationConfig.StarterOffer.MaxSessions
        sessions, after AfterLaunches launches, until bought.
      * Friends: once per session after FriendsAfterLaunches launches, while the player has
        invited nobody yet (invite rewards for both players).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Module = require(ReplicatedStorage.Shared.Module)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local MonetizationConfig = require(ReplicatedStorage.Config.MonetizationConfig)
local AnalyticsConfig = require(ReplicatedStorage.Config.AnalyticsConfig)
local QuestPicker = require(ReplicatedStorage.Shared.QuestPicker)
local UpdateConfig = require(ReplicatedStorage.Config.UpdateConfig)
local DataClient = require(ReplicatedStorage.ClientModules.DataClient)
local SocialController = require(ReplicatedStorage.ClientModules.SocialController)
local Store = require(ReplicatedStorage.BCDKClient.LMGui.Store)
local peek = require(ReplicatedStorage.Packages.fusion).peek

local V = Store.Values
local FRIENDS_AFTER_LAUNCHES = 25

local mPopup = Module()

local function OpenWhenIdle(sModal: string): boolean
    if not SocialController:WaitUntilIdle() then return false end
    if peek(V.Modal) ~= "" then return false end
    V.Modal:set(sModal)
    return true
end

local function DailyReady(): boolean
    return DataClient:Get("LastDailyDay") ~= QuestPicker.Today()
end

local function TutorialDone(): boolean
    return (DataClient:Get("FTUEStep") or 0) >= AnalyticsConfig.OnboardingSteps.FirstUpgrade
end

function mPopup.StartAsync(self)
    while not peek(V.DataLoaded) do
        task.wait(0.5)
    end

    -- Daily reward: returning players on join; new players once the tutorial is done.
    local bDailyShown = false
    local function TryDaily()
        if bDailyShown or not DailyReady() then return end
        local bReturning = (DataClient:Get("TotalLaunches") or 0) > 0 and TutorialDone()
        if not bReturning then return end
        bDailyShown = true
        if not OpenWhenIdle("Rewards") then bDailyShown = false end
    end
    task.delay(4, TryDaily)
    DataClient:Changed("FTUEStep", function() task.spawn(TryDaily) end)

    -- What's New: returning players see each update's board once (after the daily reward, which
    -- waits on the shared idle slot first). New players skip it: they're playing the update already.
    task.delay(6, function()
        local bReturning = (DataClient:Get("TotalLaunches") or 0) > 0 and TutorialDone()
        if bReturning and (DataClient:Get("SeenUpdate") or 0) < UpdateConfig.Id then
            OpenWhenIdle("News")
        end
    end)

    -- Starter pack popup.
    local tCfg = MonetizationConfig.StarterOffer
    local tProduct = MonetizationConfig.Products.StarterPack
    local bStarterShown = false
    -- Friends nudge.
    local bFriendsShown = false
    DataClient:Changed("TotalLaunches", function(iLaunches)
        iLaunches = iLaunches or 0
        if not bStarterShown and iLaunches >= tCfg.AfterLaunches and not DataClient:Get("StarterPackBought")
            and (DataClient:Get("StarterOfferShown") or 0) < tCfg.MaxSessions
            and (tProduct.Id ~= 0 or RunService:IsStudio()) then
            bStarterShown = true
            if OpenWhenIdle("StarterOffer") then
                Remote:GetEvent("StarterOfferShown"):FireServer()
            else
                bStarterShown = false
            end
        elseif not bFriendsShown and iLaunches >= FRIENDS_AFTER_LAUNCHES and next(DataClient:Get("Referrals") or {}) == nil then
            bFriendsShown = true
            OpenWhenIdle("Friends")
        end
    end)
end

return mPopup
