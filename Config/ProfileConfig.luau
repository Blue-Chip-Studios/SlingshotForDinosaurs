--[[
    ProfileConfig
    -------------
    ProfileStore settings and the saved-data template used by BCDK SMProfile.
    Every key in ProfileTemplate is created for new players and reconciled
    into existing profiles. Bump SchemaVersion and add a migration in
    PlayerDataServer when a key's meaning changes.

    Cash is added by SMCurrency from CurrencyConfig.
]]

return {
    StoreName = "SlingshotForDinosaurs_Store",
    Prefix = "P_",
    SchemaVersion = 1,
    ProfileTemplate = {
        SchemaVersion = 1,
        Power = 10,
        Slingshot = "Twig",
        Bait = "Berries",
        Weights = "BareHands",
        SlotTier = 1,
        Dinos = {}, -- array of { Id, Species, Size, Mutation, CaughtAt }
        NextDinoId = 1,
        ExclusiveDino = false,
        Index = {}, -- ["Species:Mutation"] = true
        BestDistance = 0,
        TotalLaunches = 0,
        BiomesReached = {}, -- [BiomeId] = true
        FTUEStep = 0,
        LastOnline = 0,
        PendingOffline = 0,
        Rerolls = 0,
        Passes = {}, -- refreshed from Roblox each join
        PurchaseIds = {}, -- [PurchaseId] = unix time, receipt idempotency
        StarterPackBought = false,
        Settings = { AutoLaunch = false }, -- AskWhenFull = true brings back the park-full choice card
        -- Retention (RetentionConfig)
        DailyStreak = 0,
        LastDailyDay = 0,
        QuestDay = 0,
        QuestProgress = {}, -- [questId] = count (today)
        QuestClaimed = {}, -- [questId] = true (today)
        WeekIndex = 0,
        WeeklyProgress = 0,
        WeeklyClaimed = false,
        CodesRedeemed = {}, -- [CODE] = unix time
        Rebirths = 0,
        LuckBoostMult = 1,
        LuckBoostEndsAt = 0,
        PerfectStreak = 0,
        GiftedPasses = {}, -- [passKey] = true (received as gifts)
        PendingGifts = {}, -- [passKey] = { UserId, At }: recipient chosen when the gift prompt opened
        ExclusiveDinos = {}, -- [exclusiveId] = true (rotation; replaces ExclusiveDino)
        NotificationsPrompted = false,
        GroupPrompted = false,
        FavoritePrompted = false,
        Pets = {}, -- [PetId] = true (PetConfig)
        EquippedPet = "", -- PetId following the player ("" = none)
        -- Playtime gifts (per UTC day)
        PlaytimeDay = 0,
        PlaytimeSeconds = 0,
        PlaytimeClaimed = {}, -- ["<gift index>"] = true
        IndexRewardsClaimed = {}, -- ["<milestone count>"] = true
        -- Group perks
        GroupChestDay = 0,
        -- Referrals (SocialConfig.Referral)
        ReferredBy = 0, -- inviter's UserId (0 = none)
        ReferralCredited = false, -- this player has counted for their inviter
        Referrals = {}, -- ["<friend UserId>"] = unix time credited
        -- Offers
        StarterOfferShown = 0, -- sessions the starter pack popup has been shown in
        LuckyStartBought = false,
        DealDay = 0, -- UTC day the daily deal was last bought
        -- What's New board (UpdateConfig.Id last opened)
        SeenUpdate = 0,
    },
}
