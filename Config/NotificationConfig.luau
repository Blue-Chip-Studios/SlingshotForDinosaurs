--[[
    NotificationConfig
    ------------------
    Roblox Experience Notifications (13+ users who opted in).

    MessageIds come from Creator Dashboard > Engagement > Notifications (or the
    create-notification Open Cloud endpoint). Leave an id "" and that
    notification is simply not sent.

    Sending needs an Open Cloud API key with the "notifications"
    (user.user-notification:write) permission, stored as a Roblox Secret named
    SecretName (Creator Dashboard > Secrets). No secret = sending is disabled.
]]

return {
    SecretName = "NotificationsKey",
    UniverseId = 10778444607,

    -- Ask for opt-in once the player is invested (not on first join).
    PromptAfterLaunches = 10,

    Messages = {
        -- "🎁 {giver} gifted you the {pass} pass! Hop in to use it."
        GiftReceived = { MessageId = "7a95acfe-c3ef-9d4f-aa1b-56b9928a79a0", Params = { "giver", "pass" } },
        -- Scheduled (see Schedule below). Create each string in Creator Dashboard >
        -- Engagement > Notifications with exactly this text, then paste its id here.
        -- "🎁 Your Day {day} reward is ready: {reward}! Keep your streak going."
        DailyReady = { MessageId = "546087a3-147a-8b48-83e0-9bcffd69b67f", Params = { "day", "reward" } },
        -- "🦖 Your dino park is full of cash! Come collect it."
        ParkFull = { MessageId = "f84c0224-332e-2b47-aaef-3beb33b80d75", Params = {} },
        -- "✨ A new limited dino just arrived: {dino}! Only here for a short time."
        NewExclusive = { MessageId = "2962c38d-2570-8042-bd18-0d9630b2ecf6", Params = { "dino" } },
    },

    --[[
        Scheduled notifications. When a player leaves, these are queued in a
        MemoryStore sorted map; every running server sends the ones that are due.
        Rejoining cancels a player's queue. Nothing is queued while the secret is missing.
    ]]
    Schedule = {
        QueueName = "SFD_NotifyQueue",
        PollSeconds = 60,
        -- Daily reward: at least MinHoursAfterLeave after they left, and after the next UTC midnight.
        DailyMinHoursAfterLeave = 18,
        DailyAfterMidnightMinutes = 60,
        -- Park full: when offline earnings hit their cap, only if that's well before the daily one.
        ParkFullMinGapHours = 3,
        -- New limited dino: only if the next rotation starts within this many hours of leaving.
        NewExclusiveWithinHours = 72,
    },
}
