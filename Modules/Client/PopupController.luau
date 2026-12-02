--[[
    PopupController
    ---------------
    Opens a screen on its own at the right moment, once the player is idle (never mid-launch):
      * Daily reward: on join, for returning players whose reward is ready, so the streak is
        the first thing they see (the main "come back tomorrow" hook).
      * Starter pack: once per session, for at most MonetizationConfig.StarterOffer.MaxSessions
        sessions, after AfterLaunches launches (around the first upgrade), until bought.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Module = require(ReplicatedStorage.Shared.Module)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local MonetizationConfig = require(ReplicatedStorage.Config.MonetizationConfig)
local QuestPicker = require(ReplicatedStorage.Shared.QuestPicker)
local DataClient = require(ReplicatedStorage.ClientModules.DataClient)
local SocialController = require(ReplicatedStorage.ClientModules.SocialController)
local Store = require(ReplicatedStorage.BCDKClient.LMGui.Store)
local peek = require(ReplicatedStorage.Packages.fusion).peek

local V = Store.Values

local mPopup = Module()

local function OpenWhenIdle(sModal: string): boolean
    if not SocialController:WaitUntilIdle() then return false end
    if peek(V.Modal) ~= "" then return false end
    V.Modal:set(sModal)
    return true
end

function mPopup.StartAsync(self)
    while not peek(V.DataLoaded) do
        task.wait(0.5)
    end

    -- Daily reward on join (returning players only: new players are in the tutorial).
    task.spawn(function()
        task.wait(4)
        if (DataClient:Get("TotalLaunches") or 0) > 0 and DataClient:Get("LastDailyDay") ~= QuestPicker.Today() then
            OpenWhenIdle("Rewards")
        end
    end)

    -- Starter pack popup.
    local tCfg = MonetizationConfig.StarterOffer
    local tProduct = MonetizationConfig.Products.StarterPack
    local bShown = false
    DataClient:Changed("TotalLaunches", function(iLaunches)
        if bShown or (iLaunches or 0) < tCfg.AfterLaunches then return end
        if DataClient:Get("StarterPackBought") or (DataClient:Get("StarterOfferShown") or 0) >= tCfg.MaxSessions then return end
        if tProduct.Id == 0 and not RunService:IsStudio() then return end
        bShown = true
        if OpenWhenIdle("StarterOffer") then
            Remote:GetEvent("StarterOfferShown"):FireServer()
        else
            bShown = false
        end
    end)
end

return mPopup
