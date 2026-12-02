--!strict
--[[
    Rewards
    -------
    Shared helpers for the reward tables (RetentionConfig / SocialConfig) and offers,
    used by the server to validate and by the UI to describe:
      * Label(reward)       short text for a reward ("2x Luck 10m", "Loyal Raptor pet")
      * TodayDeal(day?)     today's MonetizationConfig.DailyDeals entry
      * NextStreakMilestone(streak), IndexCount(index)
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PetConfig = require(ReplicatedStorage.Config.PetConfig)
local RetentionConfig = require(ReplicatedStorage.Config.RetentionConfig)
local MonetizationConfig = require(ReplicatedStorage.Config.MonetizationConfig)

local Rewards = {}

function Rewards.Label(t: any): string
    local s
    if t.Kind == "Cash" then
        s = "Cash"
    elseif t.Kind == "Reroll" then
        s = if t.Amount == 1 then "1 Reroll" else `{t.Amount} Rerolls`
    elseif t.Kind == "Luck" then
        s = `{t.Multiplier}x Luck {t.Minutes}m`
    elseif t.Kind == "Pet" then
        local tPet = PetConfig.Get(t.Pet)
        s = (if tPet then tPet.Name else "Mystery") .. " pet"
    else
        s = "?"
    end
    if t.Bonus then
        s ..= " + " .. Rewards.Label(t.Bonus)
    end
    return s
end

-- Icon key for a reward card.
function Rewards.Icon(t: any): string
    if t.Kind == "Cash" then return "Icon_Cash" end
    if t.Kind == "Reroll" then return "Icon_Potion" end
    if t.Kind == "Pet" then
        local tPet = PetConfig.Get(t.Pet)
        return if tPet then tPet.Species else "Icon_Gift"
    end
    return "Icon_Star"
end

function Rewards.Today(): number
    return math.floor(workspace:GetServerTimeNow() / 86400)
end

function Rewards.TodayDeal(iDay: number?): any
    local tList = MonetizationConfig.DailyDeals
    return tList[((iDay or Rewards.Today()) % #tList) + 1]
end

-- Seconds until the next UTC midnight (when the daily reward, quests and deal roll over).
function Rewards.SecondsToMidnight(): number
    local n = workspace:GetServerTimeNow()
    return (math.floor(n / 86400) + 1) * 86400 - n
end

-- The first streak milestone at or after iStreak (nil once past the last one).
function Rewards.NextStreakMilestone(iStreak: number): any
    for _, t in RetentionConfig.StreakMilestones do
        if t.Day >= iStreak then return t end
    end
    return nil
end

function Rewards.IndexCount(tIndex: { [string]: any }?): number
    local n = 0
    for _ in tIndex or {} do
        n += 1
    end
    return n
end

return Rewards
