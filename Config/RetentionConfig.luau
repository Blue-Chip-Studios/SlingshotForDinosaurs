--!strict
--[[
    RetentionConfig
    ---------------
    Live-tunable values for daily rewards, quests, promo codes, rebirth,
    the perfect-bounce streak, luck boosts and the Premium bonus.
    Reward kinds:
        Cash      Minutes = minutes of current income (Min = floor)
        Reroll    Amount
        Luck      Multiplier, Minutes (timed personal luck boost)
        Pet       Pet = PetConfig id (already owned: PetFallbackMinutes of cash instead)
    Any reward can carry Bonus = <another reward>.
]]

return {
    -- 7-day login streak (resets if a day is missed). Day index = UTC day.
    Daily = {
        { Kind = "Cash", Minutes = 3, Min = 500, Label = "Cash" },
        { Kind = "Luck", Multiplier = 2, Minutes = 10, Label = "2x Luck" },
        { Kind = "Reroll", Amount = 1, Label = "Reroll" },
        { Kind = "Cash", Minutes = 8, Min = 2000, Label = "Cash" },
        { Kind = "Luck", Multiplier = 2, Minutes = 20, Label = "2x Luck" },
        { Kind = "Cash", Minutes = 15, Min = 5000, Label = "Big Cash" },
        { Kind = "Reroll", Amount = 2, Label = "2 Rerolls", Bonus = { Kind = "Luck", Multiplier = 5, Minutes = 10 } },
    },

    -- Login streak milestones, granted on top of that day's reward when the streak reaches Day.
    -- Shown in the Rewards screen so there is always a bigger prize to protect.
    StreakMilestones = {
        { Day = 3, Reward = { Kind = "Reroll", Amount = 1 } },
        { Day = 7, Reward = { Kind = "Pet", Pet = "StreakRaptor" } },
        { Day = 14, Reward = { Kind = "Luck", Multiplier = 5, Minutes = 30 } },
        { Day = 30, Reward = { Kind = "Pet", Pet = "StreakBrachio" } },
    },

    -- Playtime gifts: unlock after this many minutes played today (UTC day, so rejoining
    -- neither resets nor farms them). Front-loaded so the first ones land in the first session.
    PlaytimeGifts = {
        { Minutes = 2, Reward = { Kind = "Cash", Minutes = 2, Min = 300 } },
        { Minutes = 5, Reward = { Kind = "Luck", Multiplier = 2, Minutes = 5 } },
        { Minutes = 10, Reward = { Kind = "Cash", Minutes = 4, Min = 800 } },
        { Minutes = 15, Reward = { Kind = "Reroll", Amount = 1 } },
        { Minutes = 20, Reward = { Kind = "Cash", Minutes = 6, Min = 1500 } },
        { Minutes = 30, Reward = { Kind = "Luck", Multiplier = 3, Minutes = 10 } },
        { Minutes = 45, Reward = { Kind = "Cash", Minutes = 12, Min = 4000 } },
        { Minutes = 60, Reward = { Kind = "Reroll", Amount = 2, Bonus = { Kind = "Luck", Multiplier = 5, Minutes = 10 } } },
    },

    -- Index milestones: claimable once the Index (species x mutation entries, 240 in all) reaches Count.
    IndexMilestones = {
        { Count = 5, Reward = { Kind = "Cash", Minutes = 5, Min = 1000 } },
        { Count = 10, Reward = { Kind = "Reroll", Amount = 1 } },
        { Count = 20, Reward = { Kind = "Luck", Multiplier = 3, Minutes = 15 } },
        { Count = 35, Reward = { Kind = "Reroll", Amount = 2 } },
        { Count = 50, Reward = { Kind = "Pet", Pet = "IndexAnkylo" } },
        { Count = 75, Reward = { Kind = "Cash", Minutes = 30, Min = 50000 } },
        { Count = 100, Reward = { Kind = "Luck", Multiplier = 5, Minutes = 30, Bonus = { Kind = "Reroll", Amount = 3 } } },
        { Count = 150, Reward = { Kind = "Pet", Pet = "IndexDiplo" } },
        { Count = 200, Reward = { Kind = "Reroll", Amount = 5 } },
        { Count = 240, Reward = { Kind = "Pet", Pet = "IndexQuetzal" } },
    },

    PetFallbackMinutes = 15, -- cash minutes given instead of a reward pet the player already owns

    -- Daily quests: 3 picked per UTC day from the pool (seeded per player+day).
    DailyQuestCount = 3,
    QuestPool = {
        { Id = "Launch", Text = "Launch %d times", Goal = 15, Reward = { Kind = "Cash", Minutes = 4, Min = 800 } },
        { Id = "Perfect", Text = "Hit %d Perfect bounces", Goal = 6, Reward = { Kind = "Luck", Multiplier = 2, Minutes = 10 } },
        { Id = "Rare", Text = "Catch %d Rare or Legendary dinos", Goal = 4, Reward = { Kind = "Cash", Minutes = 6, Min = 1500 } },
        { Id = "Mutated", Text = "Catch %d mutated dinos", Goal = 2, Reward = { Kind = "Reroll", Amount = 1 } },
        { Id = "Train", Text = "Train %d times", Goal = 80, Reward = { Kind = "Cash", Minutes = 3, Min = 600 } },
        { Id = "Big", Text = "Catch %d Big or larger dinos", Goal = 5, Reward = { Kind = "Cash", Minutes = 5, Min = 1000 } },
    },
    -- One weekly quest (UTC week).
    WeeklyQuest = { Id = "WeeklyMutated", Track = "Mutated", Text = "Catch %d mutated dinos this week", Goal = 12, Reward = { Kind = "Reroll", Amount = 3 } },

    -- Promo codes: each redeemable once per player. Expires = unix seconds (0 = never).
    Codes = {
        LAUNCH = { Rewards = { { Kind = "Reroll", Amount = 1 }, { Kind = "Luck", Multiplier = 2, Minutes = 15 } }, Expires = 0 },
        DINOPARK = { Rewards = { { Kind = "Cash", Minutes = 10, Min = 2500 } }, Expires = 0 },
    },

    -- Rebirth: reset Cash, Power, Slingshot and Bait (dinos, Index and slots are kept)
    -- for a permanent multiplier on Power gain and launch distance.
    -- Rebirth: the long-term loop. Needs the Volcano and a big cash cost; resets Power, cash, slingshot,
    -- bait and the park (your single best dino is kept). Each rebirth gives permanent income and training
    -- bonuses, so the next run is faster (simulator: Volcano 102 min -> 79 min after 1 -> 54 min after 3).
    Rebirth = {
        RequiredMeters = 1100000, -- must have reached the Volcano
        BaseCost = 100000000000, -- 100B: at 20B the QA sim reached the Volcano with 20-30x the cost already saved
        CostGrowth = 4, -- cost = BaseCost * CostGrowth^rebirths
        IncomePerRebirth = 0.5, -- +50% income per rebirth
        PowerPerRebirth = 0.3, -- +30% training gain per rebirth
    },

    -- Consecutive Perfect bounces across launches add luck (reset on any non-Perfect bounce).
    PerfectStreak = { LuckPerStep = 0.05, MaxSteps = 10 },

    PremiumIncomeBonus = 0.10, -- Roblox Premium members earn +10%
}
