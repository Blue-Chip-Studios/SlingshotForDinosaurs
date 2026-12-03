--[[
    UpdateModals
    ------------
    Screens for live updates, mounted by Gui/Modals:
      News    "What's New": this update's highlights, a countdown to the next big update and
              what's planned after it (UpdateConfig). Opening it marks the update as seen.
      Evolve  Dino evolutions (UpdateConfig.Features.Evolve): merge 3 matching dinos
              (species + size + mutation) into one of the next size.
    Plus helpers for the HUD: NewsUnseen, EvolveReady.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Fusion = require(ReplicatedStorage.Packages.fusion)
local Store = require(ReplicatedStorage.BCDKClient.LMGui.Store)
local Remote = require(ReplicatedStorage.BCDKShared.Remote)
local Theme = require(ReplicatedStorage.Shared.Theme)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)
local UpdateConfig = require(ReplicatedStorage.Config.UpdateConfig)
local SoundController = require(ReplicatedStorage.ClientModules.SoundController)
local UI = require(script.Parent.UI)
local Nav = require(script.Parent.Nav)

local Children, peek = Fusion.Children, Fusion.peek
local V = Store.Values

local M = {}

-- ===== helpers =====

function M.NewsUnseen(use): boolean
    return use(V.DataLoaded) and (use(V.SeenUpdate) or 0) < UpdateConfig.Id
end

-- Groups of matching dinos: { Key, Species, Size, Mutation, Ids, Count, NextSize? } sorted by readiness.
local function Groups(tDinos): { any }
    local tByKey, tOut = {}, {}
    for _, d in tDinos or {} do
        local sKey = `{d.Species}|{d.Size}|{d.Mutation}`
        local t = tByKey[sKey]
        if not t then
            t = { Key = sKey, Species = d.Species, Size = d.Size, Mutation = d.Mutation, Ids = {}, Count = 0 }
            tByKey[sKey] = t
            table.insert(tOut, t)
        end
        t.Count += 1
        table.insert(t.Ids, d.Id)
    end
    for _, t in tOut do
        for i, s in DinoConfig.Sizes do
            if s.Id == t.Size and i < #DinoConfig.Sizes then t.NextSize = DinoConfig.Sizes[i + 1].Id end
        end
    end
    table.sort(tOut, function(a, b)
        local ra = if a.NextSize and a.Count >= 3 then 1 else 0
        local rb = if b.NextSize and b.Count >= 3 then 1 else 0
        if ra ~= rb then return ra > rb end
        if a.Count ~= b.Count then return a.Count > b.Count end
        return a.Key < b.Key
    end)
    return tOut
end

function M.EvolveReady(use): boolean
    if not UpdateConfig.IsLive("Evolve") then return false end
    for _, t in Groups(use(V.Dinos)) do
        if t.NextSize and t.Count >= 3 then return true end
    end
    return false
end

local function Countdown(nAt: number, nNow: number): string
    local n = math.max(0, math.floor(nAt - nNow))
    local d, h, m = n // 86400, (n % 86400) // 3600, (n % 3600) // 60
    if d > 0 then return `{d}d {h}h` end
    if h > 0 then return `{h}h {m}m` end
    return `{m}m {n % 60}s`
end

local function Panel(scope, props)
    return scope:New("Frame")({
        Name = props.Name,
        BackgroundColor3 = props.Color or Color3.new(1, 1, 1),
        AnchorPoint = props.AnchorPoint,
        Position = props.Position,
        Size = props.Size,
        LayoutOrder = props.LayoutOrder,
        [Children] = {
            UI.Corner(scope, Theme.Radius.Card),
            UI.Stroke(scope, 3),
            props[Children],
        },
    })
end

-- ===== News =====

function M.News(scope)
    local tItems = {}
    for i, s in UpdateConfig.Items do
        tItems[i] = UI.Text(scope, { Text = "• " .. s, TextSize = 22, Color = Theme.Ink, NoStroke = true, Font = Theme.Body,
            XAlign = Enum.TextXAlignment.Left, TextWrapped = true, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, LayoutOrder = i })
    end
    local tPlanned = {}
    for i, s in UpdateConfig.Planned do
        tPlanned[i] = UI.Text(scope, { Text = "• " .. s, TextSize = 20, Color = Theme.Ink, NoStroke = true, Font = Theme.Body,
            XAlign = Enum.TextXAlignment.Left, TextWrapped = true, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, LayoutOrder = i })
    end
    local tNext = UpdateConfig.Next
    local oModal = UI.Modal(scope, {
        Name = "News",
        Title = "What's New",
        Variant = "Orange",
        Size = UDim2.fromOffset(1000, 620),
        OnClose = Nav.Close,
        [Children] = {
            -- This update (left)
            Panel(scope, {
                Name = "ThisUpdate", Size = UDim2.new(0.56, -8, 1, -76),
                [Children] = {
                    scope:New("UIPadding")({ PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16), PaddingTop = UDim.new(0, 12) }),
                    UI.Text(scope, { Text = UpdateConfig.Date, TextSize = 20, Color = Theme.Variants.Orange[2], NoStroke = true, Size = UDim2.new(1, 0, 0, 24) }),
                    UI.Text(scope, { Text = UpdateConfig.Title, TextSize = 30, TextScaled = true, TextWrapped = true, Position = UDim2.fromOffset(0, 26), Size = UDim2.new(1, 0, 0, 72) }),
                    scope:New("Frame")({
                        BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 106), Size = UDim2.new(1, 0, 1, -110),
                        [Children] = { scope:New("UIListLayout")({ Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }), tItems },
                    }),
                },
            }),
            -- Coming next (right top) with a live countdown
            Panel(scope, {
                Name = "Next", Color = Color3.fromHex("FFF3C4"), AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.44, -8, 0, 250),
                [Children] = {
                    scope:New("UIPadding")({ PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14), PaddingTop = UDim.new(0, 10) }),
                    UI.Text(scope, { Text = "NEXT UPDATE", TextSize = 20, Color = Theme.Ink, NoStroke = true, Size = UDim2.new(1, 0, 0, 24) }),
                    UI.Text(scope, { Text = tNext.Title, TextSize = 34, TextScaled = true, Color = Theme.Variants.Purple[1], Position = UDim2.fromOffset(0, 26), Size = UDim2.new(1, 0, 0, 46) }),
                    UI.Text(scope, {
                        Text = scope:Computed(function(use)
                            if tNext.At <= 0 then return "Coming soon!" end
                            local nNow = use(V.Now)
                            if nNow >= tNext.At then return "Out now!" end
                            return "in " .. Countdown(tNext.At, nNow)
                        end),
                        TextSize = 34, Color = Theme.Variants.Orange[1], Position = UDim2.fromOffset(0, 76), Size = UDim2.new(1, 0, 0, 44),
                    }),
                    UI.Text(scope, { Text = tNext.Teaser, TextSize = 20, Color = Theme.Ink, NoStroke = true, Font = Theme.Body, TextWrapped = true,
                        Position = UDim2.fromOffset(0, 124), Size = UDim2.new(1, 0, 0, 110), YAlign = Enum.TextYAlignment.Top }),
                },
            }),
            -- Planned (right bottom)
            Panel(scope, {
                Name = "Planned", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 262), Size = UDim2.new(0.44, -8, 1, -338),
                [Children] = {
                    scope:New("UIPadding")({ PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14), PaddingTop = UDim.new(0, 10) }),
                    UI.Text(scope, { Text = "PLANNED", TextSize = 20, Color = Theme.Ink, NoStroke = true, Size = UDim2.new(1, 0, 0, 24) }),
                    scope:New("Frame")({
                        BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 30), Size = UDim2.new(1, 0, 1, -34),
                        [Children] = { scope:New("UIListLayout")({ Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }), tPlanned },
                    }),
                },
            }),
            -- Footer: group for news and codes
            UI.Button(scope, { Name = "Group", Variant = "Purple", Text = "Join the group for codes + news", TextSize = 24,
                AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(0.56, -8, 0, 62),
                OnClick = function() Nav.Open("Friends") end }),
            UI.Button(scope, { Name = "Play", Variant = "Green", Text = "LET'S GO!", TextSize = 28,
                AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.new(0.44, -8, 0, 62),
                OnClick = Nav.Close }),
        },
    })
    -- Opening the board marks this update as seen.
    scope:Observer(V.Modal):onBind(function()
        if peek(V.Modal) == "News" and (peek(V.SeenUpdate) or 0) < UpdateConfig.Id then
            Remote:GetEvent("MarkUpdateSeen"):FireServer()
        end
    end)
    return oModal
end

-- ===== Evolve =====

function M.Evolve(scope)
    local oEvolve = Remote:GetFunction("EvolveDino")
    local bBusy = scope:Value(false)
    local tGroups = scope:Computed(function(use) return Groups(use(V.Dinos)) end)
    return UI.Modal(scope, {
        Name = "Evolve",
        Title = "Dino Evolutions",
        Variant = "Purple",
        Size = UDim2.fromOffset(1000, 620),
        OnClose = Nav.Close,
        [Children] = {
            UI.Text(scope, { Text = "Merge 3 matching dinos (same species, size and mutation) into ONE bigger dino with +50% income. Never earns less, and frees 2 park slots!",
                TextSize = 20, Color = Theme.Ink, NoStroke = true, Font = Theme.Body, TextWrapped = true, Size = UDim2.new(1, 0, 0, 50) }),
            scope:New("ScrollingFrame")({
                Name = "Grid",
                BackgroundTransparency = 1, BorderSizePixel = 0,
                Position = UDim2.fromOffset(0, 56), Size = UDim2.new(1, 0, 1, -56),
                CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
                ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 14, ScrollBarImageColor3 = Theme.Ink,
                VerticalScrollBarInset = Enum.ScrollBarInset.ScrollBar, Selectable = false,
                [Children] = {
                    scope:New("UIPadding")({ PaddingLeft = UDim.new(0, 8), PaddingTop = UDim.new(0, 8), PaddingRight = UDim.new(0, 8), PaddingBottom = UDim.new(0, 14) }),
                    scope:New("UIGridLayout")({ CellSize = UDim2.fromOffset(300, 190), CellPadding = UDim2.fromOffset(12, 12), SortOrder = Enum.SortOrder.LayoutOrder }),
                    scope:ForPairs(tGroups, function(use, innerScope, i, t)
                        local tMut = DinoConfig.GetMutation(t.Mutation)
                        local tSize = DinoConfig.GetSize(t.Size)
                        local bReady = t.NextSize ~= nil and t.Count >= 3
                        local sStatus = if not t.NextSize then "MAX SIZE" elseif bReady then `{t.Size} → {t.NextSize}` else `{math.min(t.Count, 3)}/3 to evolve`
                        return i, Panel(innerScope, {
                            Name = t.Key, LayoutOrder = i, Color = if bReady then Color3.fromHex("F3E6FF") else Color3.new(1, 1, 1),
                            [Children] = {
                                UI.Icon(innerScope, { Key = t.Species, Position = UDim2.fromOffset(6, 6), Size = UDim2.fromOffset(110, 110) }),
                                UI.Text(innerScope, { Text = DinoConfig.Species[t.Species].Name, TextSize = 24, TextScaled = true, Position = UDim2.fromOffset(120, 8), Size = UDim2.new(1, -128, 0, 30) }),
                                UI.Text(innerScope, { Text = `{tSize.Name} · {tMut.Name}`, TextSize = 20, Color = if tMut.Default then Theme.White else tMut.Color,
                                    Position = UDim2.fromOffset(120, 40), Size = UDim2.new(1, -128, 0, 24) }),
                                UI.Text(innerScope, { Text = `x{t.Count}`, TextSize = 30, Color = Theme.Variants.Orange[1], Position = UDim2.fromOffset(120, 68), Size = UDim2.new(1, -128, 0, 38) }),
                                UI.Button(innerScope, {
                                    Variant = if bReady then "Purple" else "Grey",
                                    Text = if bReady then "EVOLVE" else sStatus,
                                    TextSize = 22,
                                    Position = UDim2.new(0, 8, 1, -64),
                                    Size = UDim2.new(1, -16, 0, 56),
                                    Disabled = innerScope:Computed(function(use2) return not bReady or use2(bBusy) end),
                                    OnClick = function()
                                        if not bReady or peek(bBusy) then return end
                                        bBusy:set(true)
                                        local tResult = oEvolve:InvokeServer(t.Ids[1])
                                        bBusy:set(false)
                                        if tResult and tResult.Ok then
                                            SoundController:Play("Rebirth", 1.15)
                                            V.Toast:set(`Evolved into a {tResult.Size} {DinoConfig.Species[t.Species].Name}!`)
                                        else
                                            SoundController:Play("Error")
                                        end
                                    end,
                                }),
                            },
                        })
                    end),
                },
            }),
        },
    })
end

return M
