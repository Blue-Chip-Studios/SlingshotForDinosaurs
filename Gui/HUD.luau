--[[
    HUD
    ---
    Always-on screen (DesignSystem "Layout"): left menu stack, right offer
    column, currency pills bottom-left, event timer bottom-right, FTUE hint
    and best distance top-centre, and the contextual LAUNCH / TRAIN buttons
    bottom-centre. The centre of the screen stays clear for launching.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Fusion = require(ReplicatedStorage.Packages.fusion)
local Store = require(ReplicatedStorage.BCDKClient.LMGui.Store)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local Theme = require(ReplicatedStorage.Shared.Theme)
local Format = require(ReplicatedStorage.Shared.Format)
local ShopConfig = require(ReplicatedStorage.Config.ShopConfig)
local WeatherConfig = require(ReplicatedStorage.Config.WeatherConfig)
local UI = require(script.Parent.Components.UI)
local Nav = require(script.Parent.Components.Nav)
local LaunchController = require(ReplicatedStorage.ClientModules.LaunchController)
local SocialController = require(ReplicatedStorage.ClientModules.SocialController)
local Players = game:GetService("Players")
local QuestPicker = require(ReplicatedStorage.Shared.QuestPicker)
local RetentionConfig = require(ReplicatedStorage.Config.RetentionConfig)
local SocialConfig = require(ReplicatedStorage.Config.SocialConfig)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)
local ExclusiveRotation = require(ReplicatedStorage.Shared.ExclusiveRotation)
local GrowthModals = require(script.Parent.Components.GrowthModals)
local UpdateModals = require(script.Parent.Components.UpdateModals)
local UpdateConfig = require(ReplicatedStorage.Config.UpdateConfig)
local AnalyticsConfig = require(ReplicatedStorage.Config.AnalyticsConfig)
local UserInputService = game:GetService("UserInputService")

local Children = Fusion.Children
local V = Store.Values

local function NextAffordable(use): boolean
    local nCash = use(V.Cash)
    local function Check(tList, sCurrent)
        for i, t in tList do
            if t.Id == sCurrent then
                local tNext = tList[i + 1]
                return tNext ~= nil and nCash >= tNext.Price
            end
        end
        return false
    end
    local tNextSlot = ShopConfig.Slots[use(V.SlotTier) + 1]
    return Check(ShopConfig.Slingshots, use(V.Slingshot)) or Check(ShopConfig.Bait, use(V.Bait)) or Check(ShopConfig.Weights, use(V.Weights))
        or (tNextSlot ~= nil and nCash >= tNextSlot.Price)
end

-- True when any of today's quests (or the weekly) is finished but not claimed.
local function QuestReady(use): boolean
    if not use(V.DataLoaded) then return false end
    local tProgress, tClaimed = use(V.QuestProgress) or {}, use(V.QuestClaimed) or {}
    for _, tQuest in QuestPicker.Daily(Players.LocalPlayer.UserId) do
        if not tClaimed[tQuest.Id] and (tProgress[tQuest.Id] or 0) >= tQuest.Goal then return true end
    end
    local tW = RetentionConfig.WeeklyQuest
    return not use(V.WeeklyClaimed) and (use(V.WeeklyProgress) or 0) >= tW.Goal
end

-- The single most useful next goal: the next slingshot (cash progress) or the next biome (distance).
-- Distance = Power x slingshot, so the next area needs a known Power with the current slingshot.
local function NextGoal(use): (string, number)
    local nCash, nPower, nBest = use(V.Cash), use(V.Power), use(V.BestDistance)
    local iSling, nMult = 1, 3
    for i, t in ShopConfig.Slingshots do
        if t.Id == use(V.Slingshot) then iSling, nMult = i, t.Multiplier end
    end
    for _, tBiome in DinoConfig.Biomes do
        if nBest < tBiome.MinMeters then
            local nNeed = math.ceil(tBiome.MinMeters / nMult)
            if nPower < nNeed then
                -- A better slingshot that the player can already afford is the faster route.
                local tNext = ShopConfig.Slingshots[iSling + 1]
                if tNext and nCash >= tNext.Price then
                    return `Buy the {tNext.Name} in the Shop!`, 1
                end
                return `Train to {Format.Number(nNeed)} Power to reach {tBiome.Name}`, nPower / nNeed
            end
            return `Launch at full power to reach {tBiome.Name}!`, nBest / tBiome.MinMeters
        end
    end
    return "Every area reached! Rebirth for permanent bonuses", 1
end

-- Currency readout (refs 01/06): big icon + large outlined number, no backing capsule.
local function Pill(scope, props)
    return scope:New("Frame")({
        Name = props.Name,
        BackgroundTransparency = 1,
        Size = UDim2.fromOffset(320, 64),
        LayoutOrder = props.LayoutOrder,
        [Children] = {
            UI.Icon(scope, { Key = props.Icon, Size = UDim2.fromOffset(80, 80), Position = UDim2.fromOffset(-10, -8) }),
            UI.Text(scope, {
                Text = props.Text,
                TextSize = 52,
                Color = props.Color,
                StrokeThickness = 4,
                XAlign = Enum.TextXAlignment.Left,
                Position = UDim2.fromOffset(70, 0),
                Size = UDim2.new(0, 0, 1, 0),
                AutomaticSize = Enum.AutomaticSize.X,
            }),
            props[Children],
        },
    })
end

return function(scope, props)
    -- Progressive HUD: a brand-new player sees only what they need, the rest appears as it matters.
    local bCaught = scope:Computed(function(use)
        return use(V.FTUEStep) >= AnalyticsConfig.OnboardingSteps.FirstCatch or use(V.TotalLaunches) >= 3
    end)
    local bTutorialDone = scope:Computed(function(use)
        return use(V.FTUEStep) >= AnalyticsConfig.OnboardingSteps.FirstUpgrade or use(V.TotalLaunches) >= 15
    end)

    local tTrainEvent = Remote:GetEvent("TrainTap")

    local bLaunchVisible = scope:Computed(function(use)
        return use(V.DataLoaded) and not use(V.Flying) and use(V.Modal) == "" and use(V.Reveal) == false and use(V.OnPad) == 0 and not use(V.PopupOpen)
    end)

    return UI.Screen(scope, {
        Name = "HUD",
        Parent = props.Parent,
        Enabled = scope:Computed(function(use)
            return not use(V.Flying)
        end),
        [Children] = UI.ScaledRoot(scope, {
            [Children] = {
                -- Left menu stack
                scope:New("Frame")({
                    Name = "LeftStack",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(0, 0),
                    -- Top-anchored: on short phones a centred stack runs into the cash pills.
                    Position = UDim2.new(0, 30, 0, 28),
                    Size = UDim2.fromOffset(220, 360),
                    [Children] = {
                        -- On short phones, shrink the menu so it stays above the cash/power readout.
                        scope:New("UIScale")({ Scale = scope:Computed(function(use)
                            return math.clamp((use(UI.RootSize).Y - 28 - 230) / 360, 0.7, 1)
                        end) }),
                        scope:New("UIListLayout")({ Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }),
                        UI.Button(scope, { Name = "Shop", Variant = "Green", IconKey = "Icon_Bag", IconLeft = true, IconSize = 80, Text = "Shop", Size = UDim2.fromOffset(210, 54), LayoutOrder = 1,
                            Badge = scope:Computed(NextAffordable), OnClick = function() Nav.Open("Shop") end }),
                        UI.Button(scope, { Name = "Rewards", Variant = "Orange", IconKey = "Icon_Gift", IconLeft = true, IconSize = 80, Text = "Rewards", Size = UDim2.fromOffset(210, 54), LayoutOrder = 2,
                            Badge = scope:Computed(function(use) use(V.Now) return use(V.DataLoaded) and use(V.LastDailyDay) ~= QuestPicker.Today() end),
                            OnClick = function() Nav.Open("Rewards") end }),
                        UI.Button(scope, { Name = "Quests", Variant = "Teal", IconKey = "Icon_Target", IconLeft = true, IconSize = 80, Text = "Quests", Size = UDim2.fromOffset(210, 54), LayoutOrder = 3,
                            Visible = bCaught, Badge = scope:Computed(QuestReady), OnClick = function() Nav.Open("Quests") end }),
                        UI.Button(scope, { Name = "Index", Variant = "Blue", IconKey = "Icon_Book", IconLeft = true, IconSize = 80, Text = "Index", Size = UDim2.fromOffset(210, 54), LayoutOrder = 4,
                            Badge = scope:Computed(GrowthModals.IndexReady), OnClick = function() Nav.Open("Index") end }),
                        UI.Button(scope, { Name = "Passes", Variant = "Gold", IconKey = "Icon_Star", IconLeft = true, IconSize = 80, Text = "Passes", Size = UDim2.fromOffset(210, 54), LayoutOrder = 5,
                            Visible = bTutorialDone, OnClick = function() Nav.Open("Passes") end }),
                        -- Social row: Invite and Group both open the Friends & Group screen (invite rewards, group perks).
                        scope:New("Frame")({
                            Name = "SocialRow",
                            BackgroundTransparency = 1,
                            LayoutOrder = 6,
                            Visible = bTutorialDone,
                            Size = UDim2.fromOffset(210, 54),
                            [Children] = {
                                UI.Button(scope, { Name = "Invite", Variant = "Pink", Text = "Invite", TextSize = 28,
                                    Size = UDim2.fromOffset(102, 54),
                                    OnClick = function() Nav.Open("Friends") end }),
                                UI.Button(scope, { Name = "Group", Variant = "Purple", TextSize = 22,
                                    Text = scope:Computed(function(use) return if use(V.GroupMember) then "Chest" else "+10%" end),
                                    AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(102, 54),
                                    Badge = scope:Computed(GrowthModals.GroupChestReady),
                                    OnClick = function() Nav.Open("Friends") end }),
                            },
                        }),
                    },
                }),

                -- Right offer column. Top-anchored, and it wraps into a second column instead of running
                -- down into the bottom-right corner (the touch jump button and the weather timer).
                scope:New("Frame")({
                    Name = "RightStack",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(1, 0),
                    Position = UDim2.new(1, -16, 0, 28),
                    Size = UDim2.fromOffset(200, 700),
                    [Children] = {
                        scope:New("UIGridLayout")({
                            CellSize = UDim2.fromOffset(92, 92),
                            CellPadding = UDim2.fromOffset(12, 14),
                            FillDirection = Enum.FillDirection.Vertical,
                            StartCorner = Enum.StartCorner.TopRight,
                            HorizontalAlignment = Enum.HorizontalAlignment.Right,
                            SortOrder = Enum.SortOrder.LayoutOrder,
                            FillDirectionMaxCells = scope:Computed(function(use)
                                local nHeight = use(UI.RootSize).Y
                                local nReserve = if UserInputService.TouchEnabled then 270 else 140
                                return math.max(3, math.floor((nHeight - 28 - nReserve + 14) / 106))
                            end),
                        }),
                        -- What's New board: a dot until this update has been opened.
                        UI.Button(scope, { Name = "News", Variant = "Orange", IconKey = "Icon_News", IconSize = 92, Size = UDim2.fromOffset(92, 92), LayoutOrder = -2,
                            Visible = bCaught,
                            Badge = scope:Computed(UpdateModals.NewsUnseen),
                            OnClick = function() Nav.Open("News") end }),
                        -- Dino evolutions (once the feature is live).
                        UI.Button(scope, { Name = "Evolve", Variant = "Purple", IconKey = "Icon_Evolve", IconSize = 92, Size = UDim2.fromOffset(92, 92), LayoutOrder = -1,
                            Visible = scope:Computed(function(use) return use(bCaught) and UpdateConfig.IsLive("Evolve") end),
                            Badge = scope:Computed(UpdateModals.EvolveReady),
                            OnClick = function() Nav.Open("Evolve") end }),
                        -- Playtime gifts: countdown to the next one, or CLAIM when one is ready.
                        UI.Button(scope, { Name = "Gifts", Variant = "Gold", IconKey = "Icon_Gift", IconSize = 84, Size = UDim2.fromOffset(92, 92), LayoutOrder = 0,
                            Badge = scope:Computed(function(use) return GrowthModals.GiftsReady(use) > 0 end),
                            OnClick = function() Nav.Open("Gifts") end,
                            [Children] = UI.Text(scope, {
                                Text = scope:Computed(function(use)
                                    if not use(V.DataLoaded) then return "" end
                                    if GrowthModals.GiftsReady(use) > 0 then return "CLAIM!" end
                                    local nNext = GrowthModals.NextGift(use)
                                    if not nNext then return "DONE" end
                                    local n = math.ceil(nNext)
                                    return string.format("%d:%02d", n // 60, n % 60)
                                end),
                                TextSize = 22, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, 10), Size = UDim2.fromOffset(92, 26), ZIndex = 4,
                            }) }),
                        UI.Button(scope, { Name = "Offer", Variant = "Purple", IconKey = "Velociraptor", IconSize = 100, Size = UDim2.fromOffset(92, 92), LayoutOrder = 1,
                            Visible = bCaught,
                            Badge = scope:Computed(function(use) use(V.Now) return not (use(V.ExclusiveDinos) or {})[(ExclusiveRotation.Current()).Id] end),
                            OnClick = function() Nav.Open("Offer") end }),
                        UI.Button(scope, { Name = "Storm", Variant = "Red", IconKey = "Icon_Meteor", IconSize = 96, Size = UDim2.fromOffset(92, 92), LayoutOrder = 2,
                            Visible = bTutorialDone,
                            OnClick = function() Nav.PromptProduct("MeteorStorm") end }),
                        UI.Button(scope, { Name = "Reroll", Variant = "Blue", IconKey = "Icon_Potion", IconSize = 92, Size = UDim2.fromOffset(92, 92), LayoutOrder = 3,
                            Visible = scope:Computed(function(use) return use(bTutorialDone) or use(V.Rerolls) > 0 end),
                            OnClick = function() Nav.Open("Reroll") end,
                            [Children] = UI.Text(scope, {
                                Text = scope:Computed(function(use) return "x" .. use(V.Rerolls) end),
                                TextSize = 22, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -6, 1, -8), Size = UDim2.fromOffset(40, 24), ZIndex = 4,
                            }) }),
                        UI.Button(scope, { Name = "Rebirth", Variant = "Purple", IconKey = "Icon_Gear", IconSize = 86, Size = UDim2.fromOffset(92, 92), LayoutOrder = 4,
                            -- Only once rebirth is in sight (half way to the Volcano) or already done.
                            Visible = scope:Computed(function(use)
                                return use(V.Rebirths) > 0 or use(V.BestDistance) >= RetentionConfig.Rebirth.RequiredMeters * 0.5
                            end),
                            Badge = scope:Computed(function(use)
                                local tCfg = RetentionConfig.Rebirth
                                return use(V.BestDistance) >= tCfg.RequiredMeters and use(V.Cash) >= tCfg.BaseCost * tCfg.CostGrowth ^ use(V.Rebirths)
                            end),
                            OnClick = function() Nav.Open("Rebirth") end }),
                        UI.Button(scope, { Name = "Admin", Variant = "Grey", IconKey = "Icon_Wrench", IconSize = 76, Size = UDim2.fromOffset(92, 80), LayoutOrder = 5,
                            Visible = V.IsAdmin, OnClick = function() Nav.Open("Admin") end }),
                    },
                }),

                -- Currency pills (bottom-left)
                scope:New("Frame")({
                    Name = "Currencies",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(0, 1),
                    Position = UDim2.new(0, 16, 1, -16),
                    Size = UDim2.fromOffset(320, 200),
                    [Children] = {
                        scope:New("UIListLayout")({ Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder, VerticalAlignment = Enum.VerticalAlignment.Bottom }),
                        UI.Text(scope, {
                            Name = "Income",
                            Text = scope:Computed(function(use) return "+" .. Format.Cash(use(V.Income)) .. "/s" end),
                            TextSize = 28, Color = Theme.Cash, XAlign = Enum.TextXAlignment.Left,
                            Size = UDim2.fromOffset(300, 30), LayoutOrder = 1,
                        }),
                        Pill(scope, { Name = "Cash", Icon = "Icon_Cash", Color = Theme.Cash, LayoutOrder = 2,
                            Text = scope:Computed(function(use) return Format.Cash(use(V.Cash)) end),
                            -- "+" sits on the cash icon's corner (ref 01) so it stays next to short amounts.
                            [Children] = UI.Button(scope, { Name = "BuyCash", Variant = "Green", Text = "+", TextSize = 22, Size = UDim2.fromOffset(28, 32),
                                AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(60, 56), ZIndex = 3, OnClick = function() Nav.Open("Offer") end }) }),
                        Pill(scope, { Name = "Power", Icon = "Icon_Power", Color = Theme.Power, LayoutOrder = 3,
                            Text = scope:Computed(function(use) return Format.Number(use(V.Power)) end) }),
                    },
                }),

                -- Event timer (bottom-right)
                -- Event timer (ref 01): icon + outlined text, no dark box.
                scope:New("Frame")({
                    Name = "Weather",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(1, 1),
                    -- On touch devices Roblox's jump button owns the bottom-right corner; sit above it.
                    Position = scope:Computed(function(use)
                        return if use(UI.IsTouch) then UI.TouchWeatherPosition else UDim2.new(1, -16, 1, -16)
                    end),
                    Size = UDim2.fromOffset(340, 96),
                    [Children] = {
                        UI.Icon(scope, { Key = "Icon_Meteor", Size = UDim2.fromOffset(84, 84), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 0, 0.5, 0) }),
                        UI.Text(scope, {
                            Text = scope:Computed(function(use)
                                local sWeather = use(V.Weather)
                                if sWeather ~= "Clear" then
                                    return WeatherConfig.Events[sWeather].Name .. "!"
                                end
                                local sNext = use(V.NextWeather)
                                return (WeatherConfig.Events[sNext] or WeatherConfig.Events.MeteorStorm).Name
                            end),
                            TextSize = 30, XAlign = Enum.TextXAlignment.Left,
                            Size = UDim2.new(1, -92, 0.5, 0), Position = UDim2.fromOffset(90, 6),
                        }),
                        UI.Text(scope, {
                            Text = scope:Computed(function(use)
                                local nNow = use(V.Now)
                                if use(V.Weather) ~= "Clear" then
                                    return "ends in " .. Format.Duration(use(V.WeatherEndsAt) - nNow)
                                end
                                return "in " .. Format.Duration(use(V.NextWeatherAt) - nNow)
                            end),
                            TextSize = 40, StrokeThickness = 4, Color = Theme.Power, XAlign = Enum.TextXAlignment.Left,
                            Size = UDim2.new(1, -92, 0.5, 0), Position = UDim2.new(0, 90, 0.5, -6),
                        }),
                    },
                }),

                -- Server luck banner (admin / Mythic luck, times the weekend bonus)
                UI.Chip(scope, {
                    Text = scope:Computed(function(use)
                        local nNow = use(V.Now)
                        local nAdmin = if use(V.ServerLuckEndsAt) > nNow then use(V.ServerLuck) else 1
                        local nWeekend = if use(V.WeekendLuckEndsAt) > nNow then use(V.WeekendLuck) else 1
                        if nWeekend > 1 and nAdmin <= 1 then
                            return `WEEKEND LUCK x{nWeekend} · ends in {Format.Duration(use(V.WeekendLuckEndsAt) - nNow)}`
                        end
                        return `SERVER LUCK x{nAdmin * nWeekend}`
                    end),
                    Color = Theme.Variants.Green[2],
                    AnchorPoint = Vector2.new(0.5, 0),
                    Position = UDim2.new(0.5, 0, 0, 150),
                    Visible = scope:Computed(function(use)
                        local nNow = use(V.Now)
                        return (use(V.ServerLuck) > 1 and use(V.ServerLuckEndsAt) > nNow) or (use(V.WeekendLuck) > 1 and use(V.WeekendLuckEndsAt) > nNow)
                    end),
                }),

                -- Top centre: FTUE hint + best distance
                scope:New("Frame")({
                    Name = "Top",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(0.5, 0),
                    Position = UDim2.new(0.5, 0, 0, 12),
                    Size = UDim2.fromOffset(760, 200),
                    [Children] = {
                        -- Phones shrink the whole HUD to ~0.53; the status chips and goal text became ~10px.
                        -- There's spare width up here on touch screens, so this cluster gets a size bump.
                        scope:New("UIScale")({ Scale = scope:Computed(function(use) return if use(UI.IsTouch) then 1.3 else 1 end) }),
                        scope:New("UIListLayout")({ Padding = UDim.new(0, 6), HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }),
                        -- Row of status chips: best distance, personal luck boost, perfect streak.
                        scope:New("Frame")({
                            Name = "Chips",
                            LayoutOrder = 1,
                            BackgroundTransparency = 1,
                            Size = UDim2.fromOffset(760, 36),
                            [Children] = {
                                scope:New("UIListLayout")({ FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }),
                                UI.Chip(scope, { LayoutOrder = 1, Color = Theme.Variants.Blue[2],
                                    Text = scope:Computed(function(use) return "Best: " .. Format.Meters(use(V.BestDistance)) end) }),
                                UI.Chip(scope, { LayoutOrder = 2, Color = Theme.Variants.Green[2],
                                    Text = scope:Computed(function(use)
                                        return `{use(V.LuckBoostMult)}x Luck {Format.Duration(use(V.LuckBoostEndsAt) - use(V.Now))}`
                                    end),
                                    Visible = scope:Computed(function(use) return use(V.LuckBoostEndsAt) > use(V.Now) end) }),
                                UI.Chip(scope, { LayoutOrder = 3, Color = Theme.Variants.Orange[2],
                                    Text = scope:Computed(function(use)
                                        local n = math.min(use(V.PerfectStreak), RetentionConfig.PerfectStreak.MaxSteps)
                                        return `Perfect x{use(V.PerfectStreak)} (+{math.floor(n * RetentionConfig.PerfectStreak.LuckPerStep * 100)}% luck)`
                                    end),
                                    Visible = scope:Computed(function(use) return use(V.PerfectStreak) >= 2 end) }),
                                UI.Chip(scope, { LayoutOrder = 4, Color = Theme.Variants.Blue[2],
                                    Text = scope:Computed(function(use)
                                        local n = math.min(use(V.FriendsHere), SocialConfig.FriendLuckMaxFriends)
                                        return `Friends +{math.floor(n * SocialConfig.FriendLuckPerFriend * 100 + 0.5)}% luck`
                                    end),
                                    Visible = scope:Computed(function(use) return use(V.FriendsHere) > 0 end) }),
                            },
                        }),
                        -- Next-goal bar: always tells the player what to chase next.
                        -- Same language as the buttons: square, Ink outline, solid track, flat
                        -- green fill with a highlight band, and a target icon breaking out on the left.
                        scope:New("Frame")({
                            Name = "NextGoal",
                            LayoutOrder = 3,
                            BackgroundColor3 = Color3.fromHex("2A2733"),
                            Size = UDim2.fromOffset(500, 42),
                            Visible = scope:Computed(function(use) return use(V.DataLoaded) and use(V.Hint) == "" end),
                            [Children] = {
                                UI.Corner(scope, Theme.Radius.Button),
                                UI.Stroke(scope, Theme.Stroke.Button),
                                scope:New("Frame")({
                                    Name = "Fill",
                                    BackgroundColor3 = Theme.Variants.Green[1],
                                    Size = scope:Computed(function(use)
                                        local _, n = NextGoal(use)
                                        return UDim2.fromScale(math.clamp(n, 0, 1), 1)
                                    end),
                                    [Children] = {
                                        UI.Corner(scope, Theme.Radius.Button),
                                        -- Darker base strip and top highlight, like a button face.
                                        scope:New("Frame")({
                                            BackgroundColor3 = Theme.Variants.Green[2], BorderSizePixel = 0,
                                            AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 7),
                                            [Children] = UI.Corner(scope, Theme.Radius.Button),
                                        }),
                                        scope:New("Frame")({
                                            BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.78, BorderSizePixel = 0,
                                            Size = UDim2.new(1, 0, 0.4, 0),
                                            [Children] = UI.Corner(scope, Theme.Radius.Button),
                                        }),
                                    },
                                }),
                                UI.Icon(scope, { Key = "Icon_Target", Size = UDim2.fromOffset(82, 82), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 4, 0.5, 0), ZIndex = 2 }),
                                UI.Text(scope, {
                                    Text = scope:Computed(function(use) return (NextGoal(use)) end),
                                    TextSize = 24, StrokeThickness = 3, ZIndex = 2,
                                    Position = UDim2.fromOffset(30, 0), Size = UDim2.new(1, -40, 1, 0),
                                }),
                            },
                        }),
                        UI.Text(scope, {
                            LayoutOrder = 2,
                            Text = V.Hint,
                            TextSize = 40,
                            TextScaled = true, -- long hints shrink to fit instead of running under the side menus
                            Size = UDim2.fromOffset(760, 50),
                            Color = Theme.Power,
                            StrokeThickness = 4,
                            Visible = scope:Computed(function(use) return use(V.Hint) ~= "" end),
                        }),
                    },
                }),

                -- LAUNCH (hold) button with charge bar
                scope:New("Frame")({
                    Name = "LaunchArea",
                    BackgroundTransparency = 1,
                    AnchorPoint = Vector2.new(0.5, 1),
                    Position = UDim2.new(0.5, 0, 1, -20),
                    Size = UDim2.fromOffset(300, 170),
                    Visible = bLaunchVisible,
                    [Children] = {
                        scope:New("Frame")({
                            Name = "ChargeBar",
                            BackgroundColor3 = Theme.Ink,
                            Size = UDim2.fromOffset(300, 30),
                            Visible = V.Charging,
                            [Children] = {
                                UI.Corner(scope, 999),
                                scope:New("Frame")({
                                    BackgroundColor3 = Color3.new(1, 1, 1),
                                    Position = UDim2.fromOffset(4, 4),
                                    Size = scope:Computed(function(use)
                                        return UDim2.new(use(V.Charge), -8 * use(V.Charge), 1, -8)
                                    end),
                                    [Children] = {
                                        UI.Corner(scope, 999),
                                        scope:New("UIGradient")({ Color = ColorSequence.new(Theme.Variants.Gold[1], Theme.Variants.Red[1]) }),
                                    },
                                }),
                            },
                        }),
                        UI.Button(scope, {
                            Name = "Launch",
                            Variant = "Orange",
                            IconKey = "Icon_Target", IconSize = 70,
                            Text = scope:Computed(function(use)
                                if use(UI.IsGamepad) then return if use(V.Charging) then "RELEASE R2!" else "HOLD R2" end
                                if use(V.Charging) then return "LET GO!" end
                                return if use(UI.IsTouch) then "HOLD" else "HOLD [F]"
                            end),
                            TextSize = 44,
                            Size = UDim2.fromOffset(300, 120),
                            Position = UDim2.fromOffset(0, 40),
                            OnDown = function() LaunchController:BeginCharge() end,
                            OnUp = function() LaunchController:Release() end,
                        }),
                    },
                }),

                -- TRAIN (tap) when standing on a pad
                UI.Button(scope, {
                    Name = "Train",
                    Variant = "Gold",
                    IconKey = "Icon_Muscle", IconSize = 70,
                    Text = "TRAIN!",
                    TextSize = 44,
                    Size = UDim2.fromOffset(300, 120),
                    AnchorPoint = Vector2.new(0.5, 1),
                    Position = UDim2.new(0.5, 0, 1, -20),
                    Visible = scope:Computed(function(use) return use(V.OnPad) > 0 and use(V.Modal) == "" end),
                    OnClick = function() tTrainEvent:FireServer() end,
                }),
            },
        }),
    })
end
