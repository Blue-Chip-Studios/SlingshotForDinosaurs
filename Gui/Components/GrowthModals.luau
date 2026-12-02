--[[
    GrowthModals
    ------------
    Screens for the stay / come-back / share rewards, mounted by Gui/Modals:
      Gifts         playtime gifts that unlock through the day (RetentionConfig.PlaytimeGifts)
      Friends       invite rewards ladder + group perks and daily chest (SocialConfig)
      StarterOffer  the one-time starter pack popup (MonetizationConfig.StarterOffer)
    Plus helpers the HUD and Index use: PlaytimeNow, GiftsReady, NextGift, IndexStrip,
    IndexReady, GroupChestReady.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Fusion = require(ReplicatedStorage.Packages.fusion)
local Store = require(ReplicatedStorage.BCDKClient.LMGui.Store)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local Theme = require(ReplicatedStorage.Shared.Theme)
local Format = require(ReplicatedStorage.Shared.Format)
local Rewards = require(ReplicatedStorage.Shared.Rewards)
local RetentionConfig = require(ReplicatedStorage.Config.RetentionConfig)
local SocialConfig = require(ReplicatedStorage.Config.SocialConfig)
local MonetizationConfig = require(ReplicatedStorage.Config.MonetizationConfig)
local DataClient = require(ReplicatedStorage.ClientModules.DataClient)
local SocialController = require(ReplicatedStorage.ClientModules.SocialController)
local UI = require(script.Parent.UI)
local Nav = require(script.Parent.Nav)
local RetentionModals = require(script.Parent.RetentionModals)

local Children, peek = Fusion.Children, Fusion.peek
local V = Store.Values
local Feedback = RetentionModals.Feedback

local M = {}

-- ===== Playtime =====

-- The server saves PlaytimeSeconds every few seconds; count on locally in between.
local nSyncedAt = 0
DataClient:Changed("PlaytimeSeconds", function()
    nSyncedAt = Workspace:GetServerTimeNow()
end)

function M.PlaytimeNow(use): number
    local nNow = use(V.Now)
    return use(V.PlaytimeSeconds) + math.clamp(nNow - nSyncedAt, 0, 6)
end

local function GiftClaimed(use, i: number): boolean
    return (use(V.PlaytimeClaimed) or {})[tostring(i)] == true
end

-- Number of gifts unlocked but not claimed.
function M.GiftsReady(use): number
    if not use(V.DataLoaded) then return 0 end
    local nPlayed, n = M.PlaytimeNow(use), 0
    for i, t in RetentionConfig.PlaytimeGifts do
        if not GiftClaimed(use, i) and nPlayed >= t.Minutes * 60 then n += 1 end
    end
    return n
end

-- Seconds until the next locked gift (nil when every gift is unlocked).
function M.NextGift(use): number?
    local nPlayed = M.PlaytimeNow(use)
    for _, t in RetentionConfig.PlaytimeGifts do
        if nPlayed < t.Minutes * 60 then return t.Minutes * 60 - nPlayed end
    end
    return nil
end

function M.Gifts(scope)
    local oClaim = Remote:GetFunction("ClaimPlaytime")
    local tCards = {}
    for i, tGift in RetentionConfig.PlaytimeGifts do
        local nNeed = tGift.Minutes * 60
        local bClaimed = scope:Computed(function(use) return GiftClaimed(use, i) end)
        local bReady = scope:Computed(function(use) return not use(bClaimed) and M.PlaytimeNow(use) >= nNeed end)
        tCards[i] = scope:New("Frame")({
            Name = "Gift" .. i,
            LayoutOrder = i,
            BackgroundColor3 = scope:Computed(function(use)
                if use(bClaimed) then return Theme.PanelDeep end
                return if use(bReady) then Theme.Variants.Gold[1] else Color3.new(1, 1, 1)
            end),
            [Children] = {
                UI.Corner(scope, Theme.Radius.Card),
                UI.Stroke(scope, 3),
                UI.Icon(scope, { Key = Rewards.Icon(tGift.Reward), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), Size = UDim2.fromOffset(72, 72) }),
                UI.Text(scope, { Text = Rewards.Label(tGift.Reward), TextSize = 18, TextScaled = true, TextWrapped = true,
                    Position = UDim2.fromOffset(6, 82), Size = UDim2.new(1, -12, 0, 40) }),
                UI.Button(scope, {
                    Variant = scope:Computed(function(use)
                        if use(bClaimed) then return "Grey" end
                        return if use(bReady) then "Green" else "Grey"
                    end),
                    Text = scope:Computed(function(use)
                        if use(bClaimed) then return "DONE" end
                        if use(bReady) then return "CLAIM" end
                        return Format.Duration(nNeed - M.PlaytimeNow(use))
                    end),
                    TextSize = 22,
                    Position = UDim2.new(0, 8, 1, -58),
                    Size = UDim2.new(1, -16, 0, 50),
                    OnClick = function()
                        if peek(bReady) then Feedback(oClaim:InvokeServer(i), "Gift: ", "Reveal") end
                    end,
                }),
            },
        })
    end
    return UI.Modal(scope, {
        Name = "Gifts",
        Title = "Free Gifts",
        Variant = "Gold",
        Size = UDim2.fromOffset(1000, 560),
        OnClose = Nav.Close,
        [Children] = {
            UI.Text(scope, {
                Text = scope:Computed(function(use)
                    local nNext = M.NextGift(use)
                    local sPlayed = `Played today: {Format.Duration(M.PlaytimeNow(use))}`
                    return if nNext then `{sPlayed}  ·  Next gift in {Format.Duration(nNext)}` else `{sPlayed}  ·  All gifts unlocked! New gifts tomorrow.`
                end),
                TextSize = 24, Color = Theme.Ink, NoStroke = true, Font = Theme.Body, Size = UDim2.new(1, 0, 0, 30),
            }),
            scope:New("Frame")({
                BackgroundTransparency = 1,
                Position = UDim2.fromOffset(0, 44),
                Size = UDim2.new(1, 0, 1, -44),
                [Children] = {
                    scope:New("UIGridLayout")({ CellSize = UDim2.fromOffset(220, 196), CellPadding = UDim2.fromOffset(14, 14),
                        HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }),
                    tCards,
                },
            }),
        },
    })
end

-- ===== Index milestones =====

-- The first unclaimed milestone (nil when all are claimed).
local function NextIndexMilestone(use): any
    local tClaimed = use(V.IndexRewardsClaimed) or {}
    for _, t in RetentionConfig.IndexMilestones do
        if not tClaimed[tostring(t.Count)] then return t end
    end
    return nil
end

function M.IndexReady(use): boolean
    local tClaimed = use(V.IndexRewardsClaimed) or {}
    local n = Rewards.IndexCount(use(V.Index))
    for _, t in RetentionConfig.IndexMilestones do
        if n >= t.Count and not tClaimed[tostring(t.Count)] then return true end
    end
    return false
end

-- Strip shown above the Index grid: progress to the next milestone and its claim button.
function M.IndexStrip(scope)
    local oClaim = Remote:GetFunction("ClaimIndexReward")
    local tNext = scope:Computed(NextIndexMilestone)
    local nFound = scope:Computed(function(use) return Rewards.IndexCount(use(V.Index)) end)
    local bReady = scope:Computed(function(use)
        local t = use(tNext)
        return t ~= nil and use(nFound) >= t.Count
    end)
    return scope:New("Frame")({
        Name = "Milestones",
        BackgroundColor3 = Color3.new(1, 1, 1),
        Size = UDim2.new(1, 0, 0, 76),
        [Children] = {
            UI.Corner(scope, Theme.Radius.Card),
            UI.Stroke(scope, 3),
            UI.Icon(scope, { Key = scope:Computed(function(use)
                local t = use(tNext)
                return if t then Rewards.Icon(t.Reward) else "Icon_Star"
            end), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 6, 0.5, 0), Size = UDim2.fromOffset(64, 64) }),
            UI.Text(scope, {
                Text = scope:Computed(function(use)
                    local t = use(tNext)
                    if not t then return "Index complete! Every reward claimed." end
                    return `Find {t.Count}: {Rewards.Label(t.Reward)}`
                end),
                TextSize = 24, Color = Theme.Ink, NoStroke = true, XAlign = Enum.TextXAlignment.Left,
                Position = UDim2.fromOffset(78, 6), Size = UDim2.new(1, -310, 0, 30),
            }),
            scope:New("Frame")({
                BackgroundColor3 = Theme.PanelDeep,
                Position = UDim2.fromOffset(78, 42),
                Size = UDim2.new(1, -310, 0, 22),
                [Children] = {
                    UI.Corner(scope, 11),
                    scope:New("Frame")({
                        BackgroundColor3 = Theme.Variants.Green[1],
                        Size = scope:Computed(function(use)
                            local t = use(tNext)
                            return UDim2.fromScale(if t then math.clamp(use(nFound) / t.Count, 0, 1) else 1, 1)
                        end),
                        [Children] = UI.Corner(scope, 11),
                    }),
                    UI.Text(scope, { Text = scope:Computed(function(use)
                        local t = use(tNext)
                        return if t then `{use(nFound)}/{t.Count}` else tostring(use(nFound))
                    end), TextSize = 16, StrokeThickness = 2 }),
                },
            }),
            UI.Button(scope, {
                Variant = scope:Computed(function(use) return if use(bReady) then "Green" else "Grey" end),
                Text = scope:Computed(function(use) return if use(bReady) then "CLAIM" else "KEEP CATCHING" end),
                TextSize = 22,
                AnchorPoint = Vector2.new(1, 0.5),
                Position = UDim2.new(1, -10, 0.5, 0),
                Size = UDim2.fromOffset(210, 58),
                OnClick = function()
                    local t = peek(tNext)
                    if t and peek(bReady) then Feedback(oClaim:InvokeServer(t.Count), "Index reward: ", "NewIndex") end
                end,
            }),
        },
    })
end

-- ===== Friends & group =====

function M.GroupChestReady(use): boolean
    use(V.Now)
    return use(V.DataLoaded) and use(V.GroupMember) == true and use(V.GroupChestDay) ~= Rewards.Today()
end

local function ReferralCount(use): number
    local n = 0
    for _ in use(V.Referrals) or {} do n += 1 end
    return n
end

function M.Friends(scope)
    local oChest = Remote:GetFunction("ClaimGroupChest")
    local tCfg = SocialConfig.Referral
    local tSteps = {}
    for i, tMilestone in tCfg.Milestones do
        local bDone = scope:Computed(function(use) return ReferralCount(use) >= tMilestone.Count end)
        tSteps[i] = scope:New("Frame")({
            Name = "Step" .. i,
            LayoutOrder = i,
            Size = UDim2.fromOffset(200, 150),
            BackgroundColor3 = scope:Computed(function(use) return if use(bDone) then Theme.Variants.Green[1] else Color3.new(1, 1, 1) end),
            [Children] = {
                UI.Corner(scope, Theme.Radius.Card),
                UI.Stroke(scope, 3),
                UI.Text(scope, { Text = if tMilestone.Count == 1 then "1 friend" else `{tMilestone.Count} friends`, TextSize = 22, Position = UDim2.fromOffset(0, 4), Size = UDim2.new(1, 0, 0, 26) }),
                UI.Icon(scope, { Key = Rewards.Icon(tMilestone.Reward), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 30), Size = UDim2.fromOffset(70, 70) }),
                UI.Text(scope, { Text = Rewards.Label(tMilestone.Reward), TextSize = 17, TextScaled = true, TextWrapped = true,
                    Position = UDim2.fromOffset(6, 102), Size = UDim2.new(1, -12, 0, 40) }),
            },
        })
    end
    return UI.Modal(scope, {
        Name = "Friends",
        Title = "Friends & Group",
        Variant = "Pink",
        Size = UDim2.fromOffset(1000, 600),
        OnClose = Nav.Close,
        [Children] = {
            UI.Text(scope, {
                Text = scope:Computed(function(use)
                    return `Invite a friend: when they play, you BOTH get {Rewards.Label(tCfg.PerFriendReward)}. Friends joined: {ReferralCount(use)}`
                end),
                TextSize = 22, Color = Theme.Ink, NoStroke = true, Font = Theme.Body, TextWrapped = true, Size = UDim2.new(1, 0, 0, 52),
            }),
            scope:New("Frame")({
                BackgroundTransparency = 1,
                Position = UDim2.fromOffset(0, 58),
                Size = UDim2.new(1, 0, 0, 150),
                [Children] = {
                    scope:New("UIListLayout")({ FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 14), HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }),
                    tSteps,
                },
            }),
            UI.Button(scope, {
                Name = "InviteFriends",
                Variant = "Pink",
                Text = "INVITE FRIENDS",
                TextSize = 30,
                AnchorPoint = Vector2.new(0.5, 0),
                Position = UDim2.new(0.5, 0, 0, 218),
                Size = UDim2.fromOffset(440, 72),
                OnClick = function() task.spawn(SocialController.Invite, SocialController) end,
            }),
            -- Group perks
            scope:New("Frame")({
                Name = "Group",
                BackgroundColor3 = Color3.new(1, 1, 1),
                AnchorPoint = Vector2.new(0, 1),
                Position = UDim2.fromScale(0, 1),
                Size = UDim2.new(1, 0, 0, 170),
                [Children] = {
                    UI.Corner(scope, Theme.Radius.Card),
                    UI.Stroke(scope, 3),
                    UI.Icon(scope, { Key = "Compy", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, 0), Size = UDim2.fromOffset(110, 110) }),
                    UI.Text(scope, { Text = "Join the Blue Chip group", TextSize = 28, Color = Theme.Variants.Purple[2], NoStroke = true, XAlign = Enum.TextXAlignment.Left,
                        Position = UDim2.fromOffset(130, 10), Size = UDim2.new(1, -400, 0, 34) }),
                    UI.Text(scope, {
                        Text = `• +{math.floor(SocialConfig.GroupIncomeBonus * 100)}% cash forever\n• Club Compy pet (members only)\n• Free chest every day: {Rewards.Label(SocialConfig.GroupChest[1])} + {Rewards.Label(SocialConfig.GroupChest[2])}`,
                        TextSize = 20, Color = Theme.Ink, NoStroke = true, Font = Theme.Body, XAlign = Enum.TextXAlignment.Left, YAlign = Enum.TextYAlignment.Top,
                        Position = UDim2.fromOffset(130, 48), Size = UDim2.new(1, -400, 0, 110),
                    }),
                    UI.Button(scope, {
                        Name = "GroupAction",
                        Variant = scope:Computed(function(use)
                            if not use(V.GroupMember) then return "Purple" end
                            return if M.GroupChestReady(use) then "Green" else "Grey"
                        end),
                        Text = scope:Computed(function(use)
                            if not use(V.GroupMember) then return "JOIN GROUP" end
                            if M.GroupChestReady(use) then return "OPEN CHEST" end
                            return "NEXT CHEST " .. Format.Duration(Rewards.SecondsToMidnight())
                        end),
                        TextSize = 24,
                        AnchorPoint = Vector2.new(1, 0.5),
                        Position = UDim2.new(1, -14, 0.5, 0),
                        Size = UDim2.fromOffset(250, 72),
                        OnClick = function()
                            if not peek(V.GroupMember) then
                                task.spawn(SocialController.PromptGroup, SocialController)
                            elseif M.GroupChestReady(peek) then
                                Feedback(oChest:InvokeServer(), "Group chest: ", "Reveal")
                            end
                        end,
                    }),
                },
            }),
        },
    })
end

-- ===== Starter offer popup =====

function M.StarterOffer(scope)
    local tProduct = MonetizationConfig.Products.StarterPack
    return UI.Modal(scope, {
        Name = "StarterOffer",
        Title = "Starter Pack: one time only!",
        Variant = "Gold",
        Size = UDim2.fromOffset(820, 520),
        OnClose = Nav.Close,
        [Children] = {
            UI.Icon(scope, { Key = "Sling_Bone", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.2, 0, 0, 10), Size = UDim2.fromOffset(150, 150) }),
            UI.Icon(scope, { Key = "Bait_Steak", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.fromOffset(150, 150) }),
            UI.Icon(scope, { Key = "Icon_Potion", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.8, 0, 0, 10), Size = UDim2.fromOffset(150, 150) }),
            UI.Text(scope, { Text = "Bone Slingshot  +  Raw Steak bait  +  1 Mutation Reroll", TextSize = 28, Color = Theme.Ink, NoStroke = true,
                Position = UDim2.fromOffset(0, 170), Size = UDim2.new(1, 0, 0, 36) }),
            UI.Text(scope, { Text = "Launch much further and catch rarer dinos right away.", TextSize = 22, Color = Theme.Ink, NoStroke = true, Font = Theme.Body,
                Position = UDim2.fromOffset(0, 210), Size = UDim2.new(1, 0, 0, 30) }),
            UI.Button(scope, {
                Name = "Buy",
                Variant = "Green",
                Text = `GET IT · R$ {tProduct.Price}`,
                TextSize = 34,
                AnchorPoint = Vector2.new(0.5, 1),
                Position = UDim2.new(0.5, 0, 1, -76),
                Size = UDim2.fromOffset(440, 86),
                OnClick = function()
                    Nav.PromptProduct("StarterPack")
                    Nav.Close()
                end,
            }),
            UI.Button(scope, {
                Name = "NoThanks",
                Variant = "Grey",
                Text = "No thanks",
                TextSize = 22,
                AnchorPoint = Vector2.new(0.5, 1),
                Position = UDim2.new(0.5, 0, 1, -6),
                Size = UDim2.fromOffset(220, 54),
                OnClick = Nav.Close,
            }),
        },
    })
end

return M
