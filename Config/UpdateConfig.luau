--!strict
--[[
    UpdateConfig
    ------------
    What the in-game "What's New" board shows, and when update features switch on.

    Every update (big Thursday or small Mon/Sat, see Docs/UPDATE_PLAN.md):
      1. Bump Id, set Title / Date / Items to what shipped.
      2. Set Next to the next big update (title, UTC time, one teaser line) so players
         see a countdown and know why to come back.
      3. Keep Planned to the 2-3 updates after that.
    Returning players see the board once per Id (PopupController); the NEWS button shows a dot
    until they've opened it.

    Features: each pre-built feature has a ReleaseAt (unix seconds, UTC). It is live in public
    servers once os.time() >= ReleaseAt, and always on in Studio for testing. Ship a feature by
    setting its ReleaseAt to the big update's time; no code change needed.
]]

local RunService = game:GetService("RunService")

local UpdateConfig = {
    Id = 1,
    Title = "LAUNCH! Slingshot your way to 40 dinos",
    Date = "Launch week",
    Items = {
        "10 areas from the Jungle to the Sky Islands",
        "30 dinos + 10 SECRET Mythic dinos, one hiding in every area",
        "Rare mutations: Golden, Frost, Magma, Toxic and Cosmic",
        "Daily rewards, playtime gifts and quests",
        "Invite friends: you BOTH get 2x luck",
        "Use code LAUNCH for a free luck boost!",
    },
    -- The next big update: a countdown on the board. At = 0 hides the countdown ("Coming soon").
    Next = {
        Title = "DINO EVOLUTIONS",
        At = 0,
        Teaser = "Merge 3 matching dinos into a BIGGER one. Start saving your duplicates!",
    },
    Planned = {
        "Christmas event: snowy skies, Gingerbread bait and a holiday Index page",
        "New area: Frozen Peaks with 3 new dinos and a secret Mythic",
        "Visit your friends' parks",
    },
    Features = {
        -- Week 2 big update. Set ReleaseAt to the update's Thursday (unix UTC) to switch it on.
        Evolve = { ReleaseAt = 0 },
    } :: { [string]: { ReleaseAt: number } },
}

-- True when a pre-built feature is switched on (always in Studio, for testing).
function UpdateConfig.IsLive(sFeature: string): boolean
    if RunService:IsStudio() then return true end
    local t = UpdateConfig.Features[sFeature]
    return t ~= nil and t.ReleaseAt > 0 and os.time() >= t.ReleaseAt
end

return UpdateConfig
