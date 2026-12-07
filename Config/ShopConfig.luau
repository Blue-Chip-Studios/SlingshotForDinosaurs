--!strict
--[[
    ShopConfig
    ----------
    Upgrade tracks. Each track has exactly one job:
        Slingshots = distance multiplier
        Bait       = luck multiplier
        Slots      = enclosure capacity
        Pads       = training power per tick (unlocked by Power, free)
        Weights    = training multiplier (cash, reset on rebirth)
    Robux = developer product price for the skip; the shop only offers a
    Robux skip for the next RobuxSkipAhead tiers. ProductKey names a
    MonetizationConfig product.
]]

return {
    RobuxSkipAhead = 2,

    -- Slingshots step ~1.3x each so every tier reaches about one more area (never skipping several).
    -- Prices are ~10-15 minutes of income at the area where that tier is needed (progression simulator).
    Slingshots = {
        { Id = "Twig", Name = "Twig Slingshot", Multiplier = 3, Price = 0, Color = Color3.fromHex("8B5A2B") },
        { Id = "Bamboo", Name = "Bamboo Slingshot", Multiplier = 4, Price = 250, ProductKey = "Slingshot_Bamboo", Color = Color3.fromHex("9CCC65") },
        { Id = "Bone", Name = "Bone Slingshot", Multiplier = 5, Price = 4000, ProductKey = "Slingshot_Bone", Color = Color3.fromHex("EDE6C8") },
        { Id = "TarRubber", Name = "Tar-Rubber Slingshot", Multiplier = 6.5, Price = 50000, ProductKey = "Slingshot_TarRubber", Color = Color3.fromHex("3A2F2A") },
        { Id = "MammothTusk", Name = "Mammoth Tusk Slingshot", Multiplier = 8.5, Price = 800000, ProductKey = "Slingshot_MammothTusk", Color = Color3.fromHex("C9B9A8") },
        { Id = "Obsidian", Name = "Obsidian Slingshot", Multiplier = 11, Price = 12000000, ProductKey = "Slingshot_Obsidian", Color = Color3.fromHex("263238") },
        { Id = "Meteorite", Name = "Meteorite Slingshot", Multiplier = 14, Price = 200000000, ProductKey = "Slingshot_Meteorite", Color = Color3.fromHex("8E44FF") },
        { Id = "Crystal", Name = "Crystal Slingshot", Multiplier = 18, Price = 4000000000, ProductKey = "Slingshot_Crystal", Color = Color3.fromHex("3FB8F0") },
        { Id = "Celestial", Name = "Celestial Slingshot", Multiplier = 23, Price = 80000000000, ProductKey = "Slingshot_Celestial", Color = Color3.fromHex("FFC531") },
    },

    Bait = {
        { Id = "Berries", Name = "Berries", Luck = 1.0, Price = 0, Color = Color3.fromHex("C2185B") },
        { Id = "Fish", Name = "Fish", Luck = 1.5, Price = 1500, ProductKey = "Bait_Fish", Color = Color3.fromHex("4FC3F7") },
        { Id = "Steak", Name = "Raw Steak", Luck = 2.5, Price = 30000, ProductKey = "Bait_Steak", Color = Color3.fromHex("E53935") },
        { Id = "GoldenEgg", Name = "Golden Egg", Luck = 4, Price = 600000, ProductKey = "Bait_GoldenEgg", Color = Color3.fromHex("FFC531") },
        { Id = "AmberMosquito", Name = "Amber Mosquito", Luck = 7, Price = 15000000, ProductKey = "Bait_AmberMosquito", Color = Color3.fromHex("FF9800") },
        { Id = "MeteorMeat", Name = "Meteor Meat", Luck = 12, Price = 500000000, ProductKey = "Bait_MeteorMeat", Color = Color3.fromHex("8E44FF") },
    },

    Slots = {
        -- Starts at 10 (was 6): at launch the park filled within ~6 catches, before players had
        -- seen much of the first two areas.
        { Slots = 10, Price = 0 },
        { Slots = 12, Price = 2500 },
        { Slots = 14, Price = 60000 },
        { Slots = 16, Price = 2000000 },
        { Slots = 18, Price = 60000000 },
        { Slots = 22, Price = 2000000000 },
    },
    VIPExtraSlots = 4,

    -- Weights: multiply training gain. A late-game cash sink between the last slingshot and rebirth
    -- (the QA sim had nothing to buy from ~75 min to the Volcano). Reset on rebirth like slingshots.
    -- Icon: Icon_Weights (white dumbbell) tinted with Color.
    Weights = {
        { Id = "BareHands", Name = "Bare Hands", Training = 1, Price = 0, Color = Color3.fromHex("D9C3A5") },
        { Id = "Stone", Name = "Stone Weights", Training = 1.2, Price = 3000000000, Color = Color3.fromHex("A8A29A") },
        { Id = "Bone", Name = "Bone Weights", Training = 1.4, Price = 12000000000, Color = Color3.fromHex("F2EAD3") },
        { Id = "Amber", Name = "Amber Weights", Training = 1.65, Price = 40000000000, Color = Color3.fromHex("FFB238") },
        { Id = "Obsidian", Name = "Obsidian Weights", Training = 1.95, Price = 120000000000, Color = Color3.fromHex("5B4E7A") },
        { Id = "Meteor", Name = "Meteor Weights", Training = 2.3, Price = 400000000000, Color = Color3.fromHex("A35BFF") },
    },

    -- Power per tick while standing on a pad (taps add GameConfig.TrainTapFraction of this each).
    -- Power is the main gate all game: each area needs ~2.5x the previous Power.
    Pads = {
        { Id = "Pebble", Name = "Pebble Pad", RequiredPower = 0, PowerPerTick = 1, Color = Color3.fromHex("3FD9C2") }, -- teal: grey neon glowed white,
        { Id = "Boulder", Name = "Boulder Pad", RequiredPower = 250, PowerPerTick = 3, Color = Color3.fromHex("8D6E63") },
        { Id = "Fossil", Name = "Fossil Pad", RequiredPower = 3000, PowerPerTick = 8, Color = Color3.fromHex("FFD54F") },
        { Id = "Lava", Name = "Lava Pad", RequiredPower = 18000, PowerPerTick = 20, Color = Color3.fromHex("FF6A1A") },
        { Id = "Crystal", Name = "Crystal Pad", RequiredPower = 75000, PowerPerTick = 50, Color = Color3.fromHex("C27BFF") },
    },
}
