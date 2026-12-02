--[[
    SocialConfig
    ------------
    Friends, community group and favourite prompt tuning.
]]

return {
    -- Playing with friends: +10% luck per friend in the server, up to 3 friends.
    FriendLuckPerFriend = 0.10,
    FriendLuckMaxFriends = 3,

    -- Community group (owns the game): members earn +10% income.
    GroupId = 144483796,
    GroupIncomeBonus = 0.10,
    GroupPromptAfterLaunches = 15, -- one automatic join prompt per player

    -- Group perks (members only): a free chest once per UTC day and an exclusive pet.
    GroupChest = {
        { Kind = "Cash", Minutes = 5, Min = 1000 },
        { Kind = "Luck", Multiplier = 2, Minutes = 10 },
    },
    GroupPet = "GroupCompy",

    -- Referrals: a new player who joins from your invite (Roblox ReferredByPlayerId) and
    -- plays QualifyLaunches launches counts as one friend. Both players are rewarded.
    Referral = {
        QualifyLaunches = 10,
        NewPlayerMaxLaunches = 3, -- only players this new when they arrive from the invite count
        NewPlayerReward = { Kind = "Luck", Multiplier = 2, Minutes = 20 },
        PerFriendReward = { Kind = "Luck", Multiplier = 2, Minutes = 20, Bonus = { Kind = "Reroll", Amount = 1 } },
        Milestones = {
            { Count = 1, Reward = { Kind = "Cash", Minutes = 10, Min = 2500 } },
            { Count = 3, Reward = { Kind = "Pet", Pet = "FriendDilo" } },
            { Count = 5, Reward = { Kind = "Reroll", Amount = 3 } },
            { Count = 10, Reward = { Kind = "Pet", Pet = "FriendTrike" } },
        },
    },

    -- Favourite prompt: once, on the first mutated catch after this many launches.
    FavoritePromptAfterLaunches = 8,
}
