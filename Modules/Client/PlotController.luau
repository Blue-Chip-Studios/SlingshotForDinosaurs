--[[
    PlotController
    --------------
    Renders every plot's dinosaurs from the public "Plot" replicas. Models are
    client-only (the server holds data, not instances), are rebuilt only for
    dinos that changed, and idle-animate only when the camera is near.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Module = require(ReplicatedStorage.Shared.Module)
local ReplicaClient = require(ReplicatedStorage.External.Replica.ReplicaClient)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)
local MonetizationConfig = require(ReplicatedStorage.Config.MonetizationConfig)
local GameConfig = require(ReplicatedStorage.Config.GameConfig)
local ExclusiveRotation = require(ReplicatedStorage.Shared.ExclusiveRotation)
local WorldLayout = require(ReplicatedStorage.Shared.WorldLayout)
local Format = require(ReplicatedStorage.Shared.Format)
local Theme = require(ReplicatedStorage.Shared.Theme)
local DinoModels = require(ReplicatedStorage.ClientModules.DinoModels)

type Rendered = { oModel: Model, sKey: string, vHome: Vector3, nPhase: number, vLook: Vector3 }

local tPlots: { [number]: { [number]: Rendered } } = {} -- [plotIndex][dinoId]
local ANIMATE_DISTANCE = 220

-- Snap a point onto the real ground (the rim's grass Terrain sits above CanyonMath.RimY,
-- so placing dinos at the layout height buried small ones).
local oGroundParams = RaycastParams.new()
oGroundParams.FilterType = Enum.RaycastFilterType.Include
oGroundParams.FilterDescendantsInstances = { Workspace.Terrain }
local function OnGround(v: Vector3): Vector3
    -- Ground is the studded rim slab and plot floors (parts) now, plus any terrain.
    local oWorld = Workspace:FindFirstChild("World")
    oGroundParams.FilterDescendantsInstances = { Workspace.Terrain, oWorld and oWorld:FindFirstChild("Rim"), oWorld and oWorld:FindFirstChild("Plots") }
    local oHit = Workspace:Raycast(Vector3.new(v.X, v.Y + 40, v.Z), Vector3.new(0, -120, 0), oGroundParams)
    return if oHit then Vector3.new(v.X, oHit.Position.Y, v.Z) else v
end

local function Key(t): string
    return `{t.Species}:{t.Size}:{t.Mutation}`
end

local function AddLabel(oModel: Model, tDino, nIncome: number, iSlot: number?)
    local oRoot = oModel:FindFirstChild("Body") or oModel:FindFirstChildWhichIsA("BasePart", true)
    if not oRoot then return end
    local oBillboard = Instance.new("BillboardGui")
    oBillboard.Name = "Label"
    -- Mostly world-sized (studs) so labels shrink with distance like the dinos do and a crowded
    -- park stays readable on small phones; the pixel part keeps far labels legible.
    oBillboard.Size = UDim2.new(6.5, 46, 1.85, 13)
    -- Alternate slots sit a little higher so neighbouring labels never stack on top of each other.
    local nStagger = if iSlot and iSlot % 2 == 0 then 2.2 else 0
    oBillboard.StudsOffsetWorldSpace = Vector3.new(0, DinoModels.Height(oModel) * 0.6 + 1.5 + nStagger, 0)
    oBillboard.MaxDistance = 55
    oBillboard.LightInfluence = 0
    local function Line(sText: string, cColor: Color3, nY: number, nH: number)
        local o = Instance.new("TextLabel")
        o.BackgroundTransparency = 1
        o.Size = UDim2.new(1, 0, nH, 0)
        o.Position = UDim2.fromScale(0, nY)
        o.FontFace = Theme.Display
        o.TextScaled = true
        o.TextColor3 = cColor
        o.Text = sText
        local s = Instance.new("UIStroke")
        s.Color = Theme.Ink
        s.Thickness = 2
        s.Parent = o
        o.Parent = oBillboard
    end
    local tSize = DinoConfig.GetSize(tDino.Size)
    local tMut = DinoConfig.GetMutation(tDino.Mutation)
    local sName = (if tSize.Default then "" else tSize.Name .. " ") .. (if tMut.Default then "" else tMut.Name .. " ") .. DinoConfig.Species[tDino.Species].Name
    Line(sName, if tMut.Default then Theme.White else Theme.Mutation[tDino.Mutation], 0, 0.55)
    Line(Format.Cash(nIncome) .. "/s", Theme.Cash, 0.55, 0.45)
    oBillboard.Parent = oRoot
end

-- ===== Park layout =====
-- Every dino gets its own cell on a grid sized to the park and the number of dinos; models are
-- shrunk to fit their cell (big species and Huge/Colossal sizes would otherwise overlap), bigger
-- dinos keep a little extra so sizes still read, and the largest stand in the back rows.
local function Cells(iPlot: number, n: number): ({ Vector3 }, number)
    local tLayout = WorldLayout.Plot(iPlot)
    local nW, nD = tLayout.Size.X - 6, tLayout.Size.Z - 8
    local iCols = math.max(2, math.min(n, math.floor(math.sqrt(n * nW / nD) + 0.5)))
    local iRows = math.ceil(n / iCols)
    local nCellW, nCellD = nW / iCols, nD / iRows
    local tOut = {}
    for i = 1, n do
        local r, c = (i - 1) // iCols, (i - 1) % iCols
        -- Row 0 is the back of the park (away from the launch side); stagger alternate rows a little.
        local nX = tLayout.Center.X - nW / 2 + (c + 0.5 + (if r % 2 == 1 then 0.18 else -0.18)) * nCellW
        local nZ = tLayout.Center.Z + nD / 2 - (r + 0.5) * nCellD
        tOut[i] = Vector3.new(nX, tLayout.Center.Y, nZ)
    end
    return tOut, math.min(nCellW, nCellD)
end

local function Footprint(oModel: Model): number
    local _, v = oModel:GetBoundingBox()
    return math.max(v.X, v.Z)
end

local function FitToCell(oModel: Model, tDino, nCell: number)
    local tSize = DinoConfig.GetSize(tDino.Size)
    local nAllow = nCell * 1.35 * (1 + 0.18 * ((tSize and tSize.Scale or 1) - 1))
    local nFoot = Footprint(oModel)
    if nFoot > nAllow then
        oModel:ScaleTo(oModel:GetScale() * nAllow / nFoot)
    end
end

local function PlotFolder(iPlot: number): Instance?
    local oWorld = Workspace:FindFirstChild("World")
    local oPlot = oWorld and oWorld:FindFirstChild("Plots") and oWorld.Plots:FindFirstChild("Plot" .. iPlot)
    return oPlot and oPlot:FindFirstChild("Dinos")
end

local function Render(iPlot: number, tData)
    local oFolder = PlotFolder(iPlot)
    if not oFolder then return end
    tPlots[iPlot] = tPlots[iPlot] or {}
    local tRendered = tPlots[iPlot]
    local tList = table.clone(tData.Dinos or {})
    -- Owned rotation exclusives get negative ids so they never clash with regular dinos.
    for i, sId in tData.Exclusives or {} do
        local tEx = ExclusiveRotation.Get(sId)
        if tEx then
            table.insert(tList, { Id = -i, Species = tEx.Species, Size = tEx.Size, Mutation = tEx.Mutation, Exclusive = true, ExName = tEx.Name, Best = i == 1 })
        end
    end
    local tSeen = {}
    -- Best other income, for the exclusive dinos' labels.
    local nBest = 0
    for _, t in tData.Dinos or {} do
        nBest = math.max(nBest, DinoConfig.GetIncome(t))
    end
    -- Biggest first, so they take the back rows and never hide the small ones.
    table.sort(tList, function(a, b)
        local ha = DinoConfig.Species[a.Species].Height * DinoConfig.GetSize(a.Size).Scale
        local hb = DinoConfig.Species[b.Species].Height * DinoConfig.GetSize(b.Size).Scale
        if ha ~= hb then return ha > hb end
        return a.Id < b.Id
    end)
    local tCells, nCell = Cells(iPlot, math.max(#tList, 1))
    for i, tDino in tList do
        tSeen[tDino.Id] = true
        local tExisting = tRendered[tDino.Id]
        local vHome = OnGround(tCells[i])
        if tExisting and tExisting.sKey == Key(tDino) then
            -- Slot moved (a dino was added or removed): walk to the new spot, and refit.
            if (tExisting.vHome - vHome).Magnitude > 0.5 then
                (tExisting :: any).vTarget = vHome
                FitToCell(tExisting.oModel, tDino, nCell)
            end
            tExisting.vHome = vHome
            ;(tExisting :: any).nRoam = nCell * 0.28
        else
            if tExisting then tExisting.oModel:Destroy() end
            local oModel = DinoModels.Build(tDino)
            oModel.Name = "Dino_" .. tDino.Id
            FitToCell(oModel, tDino, nCell)
            -- Face the launch side (where players view the park from), with a little variety.
            local vLook = Vector3.new((math.random() - 0.5) * 1.2, 0, -1)
            DinoModels.PlaceAt(oModel, vHome, vLook)
            local tRot = MonetizationConfig.ExclusiveRotation
            local nIncome = if tDino.Exclusive then nBest * (if tDino.Best then tRot.Multiplier else tRot.ExtraEachMultiplier) else DinoConfig.GetIncome(tDino)
            AddLabel(oModel, tDino, nIncome, i)
            if tDino.Exclusive then
                local oLabel = oModel:FindFirstChild("Label", true)
                if oLabel then
                    (oLabel :: any):FindFirstChildWhichIsA("TextLabel").Text = tDino.ExName
                end
            end
            oModel.Parent = oFolder
            tRendered[tDino.Id] = { oModel = oModel, sKey = Key(tDino), vHome = vHome, nPhase = math.random() * 6.28, vLook = vLook }
            ;(tRendered[tDino.Id] :: any).nRoam = nCell * 0.28
            ;(tRendered[tDino.Id] :: any).iSlot = i
        end
    end
    for iId, t in tRendered do
        if not tSeen[iId] then
            t.oModel:Destroy()
            tRendered[iId] = nil
        end
    end
    -- VIP: golden fence
    local oPlot = oFolder.Parent
    for _, o in oPlot:GetChildren() do
        if o.Name == "Fence" and o:IsA("BasePart") then
            -- Studded fence (WorldBuilder Studs): recolour the part and its stud textures together.
            local c = if tData.VIP then Color3.fromHex("FFC531") else Color3.fromHex("8B5A2B")
            o.Color = c
            o.Material = Enum.Material.SmoothPlastic
            o.Reflectance = if tData.VIP then 0.2 else 0
            for _, oTex in o:GetChildren() do
                if oTex:IsA("Texture") then oTex.Color3 = c end
            end
        end
    end
end

local function Clear(iPlot: number)
    for _, t in tPlots[iPlot] or {} do
        t.oModel:Destroy()
    end
    tPlots[iPlot] = nil
end

local mPlot = Module()

function mPlot.PreloadAsync(self)
    ReplicaClient.OnNew("Plot", function(oReplica)
        local iPlot = oReplica.Data.PlotIndex
        Workspace:WaitForChild("World"):WaitForChild("Plots")
        Render(iPlot, oReplica.Data)
        oReplica:OnChange(function()
            Render(iPlot, oReplica.Data)
        end)
        -- Replica destroyed when the owner leaves.
        task.spawn(function()
            while oReplica:IsActive() do
                task.wait(1)
            end
            Clear(iPlot)
        end)
    end)
end

function mPlot.StartAsync(self)
    -- Procedural wander: each nearby dino idles, then waddles to a random spot inside its
    -- plot (bob + side-to-side roll while walking). CFrame only, no physics or rigs.
    local oRandom = Random.new()
    RunService.Heartbeat:Connect(function(nDt)
        local oCamera = Workspace.CurrentCamera
        if not oCamera then return end
        local vCam = oCamera.CFrame.Position
        local nT = os.clock()
        for iPlot, tPlot in tPlots do
            local tLayout = WorldLayout.Plot(iPlot)
            for _, t in tPlot do
                local tw = t :: any
                tw.vPos = tw.vPos or t.vHome
                if (tw.vPos - vCam).Magnitude < ANIMATE_DISTANCE and t.oModel.Parent then
                    tw.nNextMove = tw.nNextMove or (nT + oRandom:NextNumber(0.5, 4))
                    if not tw.vTarget and nT >= tw.nNextMove then
                        -- Short strolls around its own cell, so dinos never pile into each other.
                        local nR = tw.nRoam or 3
                        tw.vTarget = OnGround(t.vHome + Vector3.new(oRandom:NextNumber(-nR, nR), 0, oRandom:NextNumber(-nR, nR)))
                        -- Keep the idle head-turn as the starting heading so it doesn't snap.
                        if tw.tIdle then
                            t.vLook = CFrame.Angles(0, tw.tIdle.nYaw, 0):VectorToWorldSpace(t.vLook)
                            tw.tIdle.nYaw, tw.tIdle.nYawTarget, tw.tIdle.sAction = 0, 0, nil
                            tw.tIdle.nNextAction = nT + 3 + oRandom:NextNumber(0, 6)
                        end
                    end
                    local nBob, nRoll = math.abs(math.sin(nT * 2 + t.nPhase)) * 0.12, 0
                    local nStride, nSwing = 0, 0
                    if tw.vTarget then
                        local vTo = tw.vTarget - tw.vPos
                        local nDist = Vector3.new(vTo.X, 0, vTo.Z).Magnitude
                        local nSpeed = 4 * math.clamp(t.oModel:GetScale(), 0.6, 2)
                        if nDist < 0.5 then
                            tw.vTarget = nil
                            tw.nNextMove = nT + oRandom:NextNumber(3, 8)
                            -- Ease back round to face the viewers once it stops.
                            tw.vFace = Vector3.new((oRandom:NextNumber() - 0.5) * 1.2, 0, -1).Unit
                        else
                            local vDir = Vector3.new(vTo.X, 0, vTo.Z).Unit
                            tw.vPos += vDir * math.min(nDist, nSpeed * nDt)
                            -- Turn smoothly toward the walk direction.
                            t.vLook = t.vLook:Lerp(vDir, math.min(1, nDt * 5))
                            -- Legs stride (v2 models); a small bob per step and a little sway on top.
                            nStride = nT * 9 + t.nPhase
                            nSwing = 0.5
                            nBob = math.abs(math.sin(nStride)) * 0.18
                            nRoll = math.sin(nStride) * 0.035
                        end
                    end
                    if tw.vTarget then
                        DinoModels.PlaceAt(t.oModel, tw.vPos + Vector3.new(0, nBob, 0), t.vLook)
                        DinoModels.Pose(t.oModel, nStride, nSwing)
                        DinoModels.WalkArticulate(t.oModel, nStride)
                        if nRoll ~= 0 then
                            t.oModel:PivotTo(t.oModel:GetPivot() * CFrame.Angles(0, 0, nRoll))
                        end
                    else
                        -- Standing: breathing, looking around, the odd hop / shuffle / sniff.
                        tw.tIdle = tw.tIdle or DinoModels.NewIdleState()
                        if tw.vFace then
                            t.vLook = t.vLook:Lerp(tw.vFace, math.min(1, nDt * 2.5))
                        end
                        DinoModels.PlaceAt(t.oModel, tw.vPos, t.vLook)
                        DinoModels.Idle(t.oModel, tw.vPos, t.vLook, tw.tIdle)
                    end
                end
            end
        end
    end)
end

-- World position of a dino on a plot (for the catch fly-in).
function mPlot.GetDinoModel(self, iPlot: number, iDinoId: number): Model?
    local t = tPlots[iPlot] and tPlots[iPlot][iDinoId]
    return t and t.oModel
end

return mPlot
