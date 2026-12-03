--!strict
--[[
    WeatherConfig
    -------------
    8-minute world cycle: CycleSeconds long, the event fills the last
    EventSeconds. Event types alternate by cycle index. Mutation multipliers
    are applied to the base chance before luck.
]]

return {
    CycleSeconds = 8 * 60, -- 5 min clear + 3 min event (was 15 + 5: players waited too long)
    EventSeconds = 3 * 60,
    Order = { "MeteorStorm", "IceAge" },
    PurchasedStormSeconds = 5 * 60,

    -- Automatic weekend event: server luck x Multiplier from Saturday 00:00 to Monday 00:00 UTC
    -- (Friday evening in the Americas). Stacks with admin / Mythic luck.
    Weekend = { Enabled = true, Multiplier = 2 },

    Events = {
        MeteorStorm = {
            Name = "Meteor Storm",
            MutationMultipliers = { Golden = 3, Frost = 3, Magma = 5, Toxic = 3, Cosmic = 5 },
            SizeLuck = 1,
        },
        IceAge = {
            Name = "Ice Age",
            MutationMultipliers = { Frost = 6 },
            SizeLuck = 2,
        },
    },
}
