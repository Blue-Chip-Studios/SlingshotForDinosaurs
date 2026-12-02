--!strict
--[[
    MonetizationConfig
    ------------------
    Gamepasses and developer products. Id = 0 means "not created on Roblox
    yet": the buy button is hidden in live servers, and in Studio a purchase
    is simulated so the grant path can be tested.
    Prices are the intended Robux prices (set on the Creator Dashboard /
    Open Cloud; the in-game label reads the live price when available).
]]

return {
    Passes = {
        DoubleCash = { Id = 2094102161, Price = 99, Name = "2x Cash", Description = "Doubles all enclosure income, online and offline." },
        DoublePower = { Id = 2096418101, Price = 149, Name = "2x Slingshot Power", Description = "Doubles Power from training." },
        AutoLaunch = { Id = 2092638260, Price = 199, Name = "Auto-Launch", Description = "Launches for you at full charge with Good bounces." },
        DoubleLuck = { Id = 2093460329, Price = 249, Name = "2x Luck", Description = "Doubles your luck: rarer species, bigger sizes and more mutations." },
        VIP = { Id = 2093292202, Price = 299, Name = "VIP Enclosure", Description = "+4 slots, golden fence, 12h offline cap, 1.25x income." },
        SpeedBoots = { Id = 2093749386, Price = 99, Name = "Speed Boots", Description = "Run 50% faster and walk 25% faster, everywhere." },
    },

    Products = {
        MeteorStorm = { Id = 3734667473, Price = 149, Name = "Server Meteor Storm", Kind = "MeteorStorm" },
        Reroll1 = { Id = 3734667479, Price = 49, Name = "Mutation Reroll", Kind = "Reroll", Amount = 1 },
        Reroll3 = { Id = 3734667487, Price = 129, Name = "Mutation Reroll x3", Kind = "Reroll", Amount = 3 },
        ExclusiveDino = { Id = 3734667495, Price = 499, Name = "Celestial Raptor", Kind = "ExclusiveDino" },
        CashSmall = { Id = 3734667504, Price = 29, Name = "Cash Pouch", Kind = "Cash", Minutes = 10 },
        CashMedium = { Id = 3734667512, Price = 99, Name = "Cash Crate", Kind = "Cash", Minutes = 45 },
        CashLarge = { Id = 3734667525, Price = 249, Name = "Cash Vault", Kind = "Cash", Minutes = 150 },
        StarterPack = { Id = 3734667534, Price = 99, Name = "Starter Pack", Kind = "StarterPack", OneTime = true, OwnedKey = "StarterPackBought" },
        LuckPotion = { Id = 3734723453, Price = 39, Name = "Luck Potion", Kind = "Luck", Multiplier = 2, Minutes = 15 },
        SuperLuckPotion = { Id = 3734723473, Price = 99, Name = "Super Luck Potion", Kind = "Luck", Multiplier = 5, Minutes = 15 },
        -- Cheap first purchase: one time only.
        LuckyStart = { Id = 3738743134, Price = 25, Name = "Lucky Start", Kind = "Bundle", OneTime = true, OwnedKey = "LuckyStartBought",
            Rewards = { { Kind = "Luck", Multiplier = 2, Minutes = 30 }, { Kind = "Reroll", Amount = 1 } } },

        -- Daily deals (see DailyDeals below): discounted copies of regular products, one buy per UTC day.
        Deal_SuperLuck = { Id = 3738743198, Price = 49, Name = "Deal: Super Luck Potion", Kind = "Luck", Multiplier = 5, Minutes = 15, Deal = true },
        Deal_Reroll3 = { Id = 3738743209, Price = 79, Name = "Deal: Mutation Reroll x3", Kind = "Reroll", Amount = 3, Deal = true },
        Deal_CashCrate = { Id = 3738743216, Price = 49, Name = "Deal: Cash Crate", Kind = "Cash", Minutes = 45, Deal = true },
        Deal_MeteorStorm = { Id = 3738743225, Price = 79, Name = "Deal: Server Meteor Storm", Kind = "MeteorStorm", Deal = true },

        Slingshot_Bamboo = { Id = 3734667545, Price = 29, Name = "Bamboo Slingshot", Kind = "Slingshot", Item = "Bamboo" },
        Slingshot_Bone = { Id = 3734667556, Price = 49, Name = "Bone Slingshot", Kind = "Slingshot", Item = "Bone" },
        Slingshot_TarRubber = { Id = 3734667565, Price = 99, Name = "Tar-Rubber Slingshot", Kind = "Slingshot", Item = "TarRubber" },
        Slingshot_MammothTusk = { Id = 3734667575, Price = 199, Name = "Mammoth Tusk Slingshot", Kind = "Slingshot", Item = "MammothTusk" },
        Slingshot_Obsidian = { Id = 3734667581, Price = 399, Name = "Obsidian Slingshot", Kind = "Slingshot", Item = "Obsidian" },
        Slingshot_Meteorite = { Id = 3734667589, Price = 799, Name = "Meteorite Slingshot", Kind = "Slingshot", Item = "Meteorite" },
        Slingshot_Crystal = { Id = 3734917012, Price = 1499, Name = "Crystal Slingshot", Kind = "Slingshot", Item = "Crystal" },
        Slingshot_Celestial = { Id = 3734917014, Price = 2499, Name = "Celestial Slingshot", Kind = "Slingshot", Item = "Celestial" },

        Bait_Fish = { Id = 3734667597, Price = 29, Name = "Fish Bait", Kind = "Bait", Item = "Fish" },
        Bait_Steak = { Id = 3734667604, Price = 79, Name = "Raw Steak Bait", Kind = "Bait", Item = "Steak" },
        Bait_GoldenEgg = { Id = 3734667613, Price = 149, Name = "Golden Egg Bait", Kind = "Bait", Item = "GoldenEgg" },
        Bait_AmberMosquito = { Id = 3734667622, Price = 299, Name = "Amber Mosquito Bait", Kind = "Bait", Item = "AmberMosquito" },
        Bait_MeteorMeat = { Id = 3734667631, Price = 599, Name = "Meteor Meat Bait", Kind = "Bait", Item = "MeteorMeat" },

        -- Pets (PetConfig): Robux-only mythic baby dinos. Id 0 = not created on Roblox yet.
        Pet_GoldenRex = { Id = 3735175296, Price = 399, Name = "Golden Baby Rex", Kind = "Pet", Item = "GoldenRex" },
        Pet_CosmicPtero = { Id = 3735175313, Price = 299, Name = "Cosmic Pterodactyl", Kind = "Pet", Item = "CosmicPtero" },

        -- Gifts: buy a pass for another player in the server (delivered even if they leave).
        Gift_DoubleCash = { Id = 3734731964, Price = 99, Name = "Gift: 2x Cash", Kind = "Gift", Pass = "DoubleCash" },
        Gift_DoublePower = { Id = 3734731982, Price = 149, Name = "Gift: 2x Slingshot Power", Kind = "Gift", Pass = "DoublePower" },
        Gift_DoubleLuck = { Id = 3734732000, Price = 249, Name = "Gift: 2x Luck", Kind = "Gift", Pass = "DoubleLuck" },
        Gift_AutoLaunch = { Id = 3734732013, Price = 199, Name = "Gift: Auto-Launch", Kind = "Gift", Pass = "AutoLaunch" },
        Gift_VIP = { Id = 3734732025, Price = 299, Name = "Gift: VIP Enclosure", Kind = "Gift", Pass = "VIP" },
        Gift_SpeedBoots = { Id = 3735272732, Price = 99, Name = "Gift: Speed Boots", Kind = "Gift", Pass = "SpeedBoots" },
    },

    -- Today's deal = DailyDeals[(UTC day % #DailyDeals) + 1]. Was = the regular price shown crossed out.
    DailyDeals = {
        { Key = "Deal_SuperLuck", Was = 99, Icon = "Icon_Potion", Text = "5x luck for 15 minutes." },
        { Key = "Deal_Reroll3", Was = 129, Icon = "Icon_Potion", Text = "3 Mutation Rerolls." },
        { Key = "Deal_CashCrate", Was = 99, Icon = "Icon_Cash", Text = "45 minutes of your income, instantly." },
        { Key = "Deal_MeteorStorm", Was = 149, Icon = "Icon_Meteor", Text = "A 5-minute Meteor Storm for the whole server." },
    },

    -- Starter pack popup: shown once per session, at most MaxSessions sessions, once the player
    -- has made this many launches (around their first upgrade).
    StarterOffer = { AfterLaunches = 12, MaxSessions = 3 },

    --[[
        Limited exclusive dino rotation. The "ExclusiveDino" product always sells
        the current entry; entries rotate every PeriodDays from AnchorUnix (UTC).
        Each exclusive is owned once. Income: the best owned exclusive earns
        Multiplier x your best regular dino; each extra exclusive adds +100%.
    ]]
    ExclusiveRotation = {
        AnchorUnix = 1795392000, -- 2026-11-23 00:00 UTC
        PeriodDays = 14,
        Multiplier = 10,
        ExtraEachMultiplier = 1,
        List = {
            { Id = "CelestialRaptor", Name = "Celestial Raptor", Species = "Velociraptor", Mutation = "Cosmic", Size = "Huge" },
            { Id = "MagmaRex", Name = "Magma King Rex", Species = "TRex", Mutation = "Magma", Size = "Huge" },
            { Id = "FrostBrachio", Name = "Frostbite Brachio", Species = "Brachiosaurus", Mutation = "Frost", Size = "Big" },
            { Id = "ToxicSpino", Name = "Toxic Spino", Species = "Spinosaurus", Mutation = "Toxic", Size = "Huge" },
            { Id = "GoldenTrike", Name = "Golden Trike", Species = "Triceratops", Mutation = "Golden", Size = "Colossal" },
        },
    },
}
