--[[
    WorldBuilder
    ------------
    Builds the launch rim, the five-biome canyon, plots, training pads and
    shop pedestals from WorldLayout/CanyonMath at server start, so the world
    is version-controlled with the code (Rojo does not sync Workspace).

    TEMPORARY ART: every generated prop is a primitive stand-in named with a
    TEMP_ prefix and tracked in Docs/TEMP_ART.md. The Blender kit replaces
    them by dropping models into ReplicatedStorage.Assets.World.<Name>;
    PlaceProp() prefers a real asset over the stand-in.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Module = require(ReplicatedStorage.Shared.Module)
local CanyonMath = require(ReplicatedStorage.Shared.CanyonMath)
local WorldLayout = require(ReplicatedStorage.Shared.WorldLayout)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)
local VoxelConfig = require(ReplicatedStorage.Config.VoxelConfig)
local ShopConfig = require(ReplicatedStorage.Config.ShopConfig)
local GameConfig = require(ReplicatedStorage.Config.GameConfig)
local Format = require(ReplicatedStorage.Shared.Format)

local INK = Color3.fromHex("1E1B2E")

local oWorld: Folder
local oRandom = Random.new(20261122)

local function Part(tProps: { [string]: any }): BasePart
    local sClass = tProps.ClassName or "Part"
    local oPart = Instance.new(sClass) :: BasePart
    oPart.Anchored = true
    oPart.TopSurface = Enum.SurfaceType.Smooth
    oPart.BottomSurface = Enum.SurfaceType.Smooth
    oPart.Material = Enum.Material.SmoothPlastic
    for k, v in tProps do
        if k ~= "ClassName" and k ~= "Parent" then
            (oPart :: any)[k] = v
        end
    end
    oPart.Parent = tProps.Parent or oWorld
    return oPart
end

local function Folder(sName: string, oParent: Instance): Folder
    local o = Instance.new("Folder")
    o.Name = sName
    o.Parent = oParent
    return o
end

local function Label(oParent: BasePart, sText: string, nSize: number, cColor: Color3?, vOffset: Vector3?): BillboardGui
    local oBillboard = Instance.new("BillboardGui")
    oBillboard.Size = UDim2.fromOffset(nSize * 9, nSize * 2.2)
    oBillboard.StudsOffsetWorldSpace = vOffset or Vector3.new(0, 6, 0)
    oBillboard.AlwaysOnTop = false
    oBillboard.MaxDistance = 260
    oBillboard.LightInfluence = 0
    local oText = Instance.new("TextLabel")
    oText.BackgroundTransparency = 1
    oText.Size = UDim2.fromScale(1, 1)
    oText.Font = Enum.Font.FredokaOne
    oText.TextScaled = true
    oText.TextColor3 = cColor or Color3.new(1, 1, 1)
    oText.Text = sText
    oText.Name = "Text"
    local oStroke = Instance.new("UIStroke")
    oStroke.Color = INK
    oStroke.Thickness = 3
    oStroke.Parent = oText
    oText.Parent = oBillboard
    oBillboard.Parent = oParent
    return oBillboard
end

-- Colour + material per mesh role name exported by Assets/Blender/scripts/world_props.py.
local PROP_ROLES = {
    Trunk = { Color3.fromHex("8B5A2B"), Enum.Material.SmoothPlastic },
    Leaves = { Color3.fromHex("2FB344"), Enum.Material.SmoothPlastic },
    Leaves2 = { Color3.fromHex("7CC63A"), Enum.Material.SmoothPlastic },
    Rock = { Color3.fromHex("A38B76"), Enum.Material.SmoothPlastic },
    RockDark = { Color3.fromHex("3B2E2A"), Enum.Material.SmoothPlastic },
    Ice = { Color3.fromHex("A8DDF5"), Enum.Material.Glass },
    Snow = { Color3.fromHex("F7FBFF"), Enum.Material.SmoothPlastic },
    Lava = { Color3.fromHex("FF6A1A"), Enum.Material.Neon },
    Glow = { Color3.fromHex("5EC8F2"), Enum.Material.Neon },
    Water = { Color3.fromHex("4FB8E8"), Enum.Material.Glass },
    Wood = { Color3.fromHex("A0703F"), Enum.Material.SmoothPlastic },
    Band = { Color3.fromHex("E53950"), Enum.Material.SmoothPlastic },
    Stone = { Color3.fromHex("F4F1EA"), Enum.Material.SmoothPlastic },
    Gold = { Color3.fromHex("FFC531"), Enum.Material.SmoothPlastic },
    Bait = { Color3.fromHex("D81B60"), Enum.Material.SmoothPlastic },
    BaitAccent = { Color3.fromHex("43A047"), Enum.Material.SmoothPlastic },
    Leather = { Color3.fromHex("7A4A2A"), Enum.Material.SmoothPlastic },
    Pouch = { Color3.fromHex("8A5530"), Enum.Material.SmoothPlastic },
}

-- Applies role colours; tOverrides[role] = Color3 recolours a role (e.g. slingshot tiers, biome leaves).
local function ColourProp(oModel: Model, tOverrides: { [string]: Color3 }?)
    for _, o in oModel:GetDescendants() do
        if o:IsA("BasePart") then
            -- Blender may suffix duplicate names ("Rock.003"); the role is the base name.
            local sRole = o.Name:gsub("%.%d+$", "")
            o.Name = sRole
            -- Hidden anchor markers (slingshot band tips and pouch centre).
            if sRole == "TipL" or sRole == "TipR" or sRole == "PouchMark" then
                o.Transparency = 1
                o.CanCollide = false
                o.CastShadow = false
            end
            local tRole = PROP_ROLES[sRole]
            local tItem = VoxelConfig.ItemRoles[sRole]
            if not tRole and tItem then
                o.Color = (tOverrides and tOverrides[sRole]) or Color3.fromHex(tItem[1])
                o.Material = if tItem[2] then Enum.Material.Neon else Enum.Material.SmoothPlastic
                o.Transparency = tItem[3] or 0
            elseif tRole then
                o.Color = (tOverrides and tOverrides[sRole]) or tRole[1]
                o.Material = tRole[2]
                if sRole == "Ice" or sRole == "Water" then
                    o.Transparency = 0.25
                end
            end
            o.TopSurface = Enum.SurfaceType.Smooth
            o.BottomSurface = Enum.SurfaceType.Smooth
        end
    end
end

-- Places a real asset from ReplicatedStorage.Assets.World if present; otherwise builds the TEMP stand-in.
local function PlaceProp(sAsset: string, cf: CFrame, nScale: number, fnTemp: (Model) -> (), tOverrides: { [string]: Color3 }?): Model
    local oAssets = ReplicatedStorage:FindFirstChild("Assets")
    local oWorldAssets = oAssets and oAssets:FindFirstChild("World")
    local oTemplate = oWorldAssets and oWorldAssets:FindFirstChild(sAsset)
    local oModel: Model
    if oTemplate and oTemplate:IsA("Model") then
        oModel = oTemplate:Clone()
        ColourProp(oModel, tOverrides)
        -- Voxel props: one stud per block (tiling UVs) over the role colour.
        local oKit = ReplicatedStorage:FindFirstChild("VoxelKit")
        local oStud = oKit and oKit:FindFirstChild("StudSurface")
        if oStud and VoxelConfig.Props[sAsset] then
            for _, o in oModel:GetDescendants() do
                if o:IsA("MeshPart") and o.Material ~= Enum.Material.Neon and o.Transparency < 1 then oStud:Clone().Parent = o end
            end
        end
        oModel:ScaleTo(nScale)
        oModel:PivotTo(cf)
    else
        oModel = Instance.new("Model")
        oModel.Name = "TEMP_" .. sAsset
        fnTemp(oModel)
        oModel:ScaleTo(nScale)
        oModel:PivotTo(cf)
    end
    oModel.Parent = oWorld
    return oModel
end

local function TempTree(cTrunk: Color3, cLeaves: Color3, nHeight: number)
    return function(oModel: Model)
        local oTrunk = Part({ Name = "Trunk", Shape = Enum.PartType.Cylinder, Size = Vector3.new(nHeight, 2.2, 2.2), CFrame = CFrame.new(0, nHeight / 2, 0) * CFrame.Angles(0, 0, math.rad(90)), Color = cTrunk, Parent = oModel })
        Part({ Name = "Canopy", Shape = Enum.PartType.Ball, Size = Vector3.one * (nHeight * 0.8), CFrame = CFrame.new(0, nHeight + nHeight * 0.2, 0), Color = cLeaves, Parent = oModel })
        oModel.PrimaryPart = oTrunk
    end
end

local function TempRock(cColor: Color3)
    return function(oModel: Model)
        local o = Part({ Name = "Rock", Size = Vector3.new(6, 4, 5), CFrame = CFrame.Angles(0, oRandom:NextNumber(0, 6), 0.2), Color = cColor, Material = Enum.Material.Slate, Parent = oModel })
        oModel.PrimaryPart = o
    end
end

-- ===== Stud look (VoxelConfig): checker-stud textures tinted per surface =====
-- Texture tiles are 20 studs (2x2 checker squares of 4x4 studs, so one stud = 2.5 studs).
local STUD_TILE = 20
local function Studs(oPart: BasePart, tFaces: { Enum.NormalId }, cColor: Color3, bChecker: boolean?)
    for _, eFace in tFaces do
        local oTex = Instance.new("Texture")
        oTex.Name = "Studs"
        oTex.Texture = if bChecker == false then VoxelConfig.PlainTexture else VoxelConfig.CheckerTexture
        oTex.Face = eFace
        oTex.StudsPerTileU = STUD_TILE
        oTex.StudsPerTileV = STUD_TILE
        oTex.Color3 = cColor
        oTex.Parent = oPart
    end
    oPart.Color = cColor
    oPart.Material = Enum.Material.SmoothPlastic
end

-- A studded block wall: stepped dirt terraces with grass ledges (the category cliff look).
-- nSide: -1 left wall (faces +X) / 1 right wall (faces -X). Segments vary in height so it never tiles.
local function TerraceWall(oParent: Instance, nSide: number, nX0: number, nZ0: number, nLen: number, nTop: number, cDirt: Color3, cLedge: Color3,
    fnDetail: ((nFaceX: number, nTopY: number, nZ: number, iTier: number, nSeg: number) -> ())?)
    local eFace = if nSide > 0 then Enum.NormalId.Left else Enum.NormalId.Right
    local nSeg = 50
    local tTiers = { { 0, 16, 0.22 }, { 14, 18, 0.45 }, { 30, 22, 0.72 }, { 50, 40, 1.0 } } -- offset, width, height share
    for z = 0, nLen - nSeg, nSeg do
        for k, t in tTiers do
            local nH = math.max(8, math.floor(nTop * t[3] + oRandom:NextNumber(-6, 6)))
            local nX = nSide * (nX0 + t[1] + t[2] / 2)
            local nZ = nZ0 - z - nSeg / 2
            local oBlock = Part({ Name = "Cliff", Size = Vector3.new(t[2], nH, nSeg + 0.05), Position = Vector3.new(nX, nH / 2, nZ), Parent = oParent })
            -- Only the face toward the canyon is ever seen (segments butt together): one texture, not three.
            Studs(oBlock, { eFace }, cDirt:Lerp(Color3.new(0, 0, 0), (k - 1) * 0.06))
            local oLedge = Part({ Name = "Ledge", Size = Vector3.new(t[2] + 1.5, 2.5, nSeg + 0.05), Position = Vector3.new(nX - nSide * 0.75, nH + 1.25, nZ), Parent = oParent })
            Studs(oLedge, { Enum.NormalId.Top, eFace }, cLedge)
            -- a couple of grass "drips" hanging over the ledge edge
            -- One grass drip per ledge (two halved the wall budget for a detail seen only up close).
            for _ = 1, 1 do
                local nDrip = oRandom:NextInteger(1, 3) * 2.5
                local oDrip = Part({ Name = "Drip", Size = Vector3.new(1.5, nDrip, 5), Position = Vector3.new(nX - nSide * (t[2] / 2 + 0.75), nH - nDrip / 2, nZ + oRandom:NextNumber(-20, 20)), Parent = oParent })
                Studs(oDrip, { eFace }, cLedge, false)
            end
            if fnDetail then
                fnDetail(nSide * (nX0 + t[1]), nH, nZ, k, nSeg)
            end
        end
    end
end

-- ===== Wall details: one signature touch per area on the terrace faces =====
-- Small hanging pieces are plain colour (no stud texture): they're thin and only seen at a distance,
-- so studs would cost a texture each for no visible gain.
local function Block(oParent: Instance, sName: string, vSize: Vector3, vPos: Vector3, cColor: Color3, eMat: Enum.Material?, nTransp: number?): Part
    return Part({ Name = sName, Size = vSize, Position = vPos, Color = cColor, Material = eMat or Enum.Material.SmoothPlastic,
        Transparency = nTransp or 0, CanCollide = false, CastShadow = false, Parent = oParent })
end

local WALL_DETAILS: { [string]: (oParent: Instance, nSide: number) -> ((number, number, number, number, number) -> ()) } = {
    -- A two-step cascade: down the second terrace onto the first ledge, across it, then down the front
    -- terrace into a foam pool. (A single fall off a back terrace hid behind the front ones.)
    Waterfall = function(oParent, nSide)
        local tFall: { number }? = nil
        local function Sheet(nX: number, nY0: number, nY1: number, nZc: number)
            local nH = nY1 - nY0
            if nH < 1 then return end
            local oFall = Block(oParent, "Waterfall", Vector3.new(2.2, nH, 10), Vector3.new(nX, nY0 + nH / 2, nZc), Color3.fromHex("4FC8F0"), Enum.Material.Glass, 0.15)
            Studs(oFall, { if nSide > 0 then Enum.NormalId.Left else Enum.NormalId.Right }, Color3.fromHex("4FC8F0"), false)
            oFall.Material = Enum.Material.Glass
            for _, nOff in { -2.6, 1.8 } do -- white streaks down the fall
                Block(oParent, "Streak", Vector3.new(0.4, nH * 0.8, 1), Vector3.new(nX - nSide * 1.2, nY0 + nH * 0.5, nZc + nOff), Color3.fromHex("E8FAFF"))
            end
        end
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if iTier == 1 then
                tFall = nil
                if oRandom:NextNumber() > 0.3 then return end
                local nZc = nZ + oRandom:NextNumber(-nSeg * 0.25, nSeg * 0.25)
                local nX = nFaceX - nSide * 1.2
                Sheet(nX, 0, nTopY + 2.5, nZc)
                local oFoam = Block(oParent, "Foam", Vector3.new(12, 1.4, 16), Vector3.new(nX - nSide * 6, 0.7, nZc), Color3.fromHex("F2FCFF"))
                Studs(oFoam, { Enum.NormalId.Top }, Color3.fromHex("F2FCFF"), false)
                tFall = { nFaceX, nTopY, nZc }
            elseif iTier == 2 and tFall then
                local nX1, nTop1, nZc = tFall[1], tFall[2], tFall[3]
                local nRun = math.abs(nFaceX - nX1)
                local oRiver = Block(oParent, "Stream", Vector3.new(nRun, 0.6, 10), Vector3.new((nFaceX + nX1) / 2, nTop1 + 2.8, nZc), Color3.fromHex("4FC8F0"), Enum.Material.Glass, 0.1)
                Studs(oRiver, { Enum.NormalId.Top }, Color3.fromHex("4FC8F0"), false)
                oRiver.Material = Enum.Material.Glass
                Sheet(nFaceX - nSide * 1.2, nTop1 + 2.5, nTopY + 2.5, nZc)
                tFall = nil
            end
        end
    end,
    -- Vines hanging over the first two ledges (Swamp, Redwood).
    Vines = function(oParent, nSide)
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if iTier > 2 or oRandom:NextNumber() > 0.55 then return end
            for _ = 1, oRandom:NextInteger(2, 3) do
                local nLenV = oRandom:NextInteger(3, 7) * 2.5
                local vTop = Vector3.new(nFaceX - nSide * 2.3, nTopY + 1.5, nZ + oRandom:NextNumber(-nSeg * 0.45, nSeg * 0.45))
                Block(oParent, "Vine", Vector3.new(1.4, nLenV, 1.6), vTop - Vector3.new(0, nLenV / 2, 0), Color3.fromHex("2E8A2A"))
                local bLeft = true
                for y = 3.75, nLenV - 1, 7.5 do -- leaves alternating along the vine
                    Block(oParent, "Leaf", Vector3.new(1.6, 1.6, 2.2), vTop - Vector3.new(0, y, if bLeft then 1.3 else -1.3), Color3.fromHex("5FCB3A"))
                    bLeft = not bLeft
                end
                Block(oParent, "Leaf", Vector3.new(2, 2, 2.6), vTop - Vector3.new(0, nLenV, 0), Color3.fromHex("5FCB3A"))
            end
        end
    end,
    -- Glossy tar oozing over the ledges.
    TarDrips = function(oParent, nSide)
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if iTier > 2 or oRandom:NextNumber() > 0.5 then return end
            for _ = 1, oRandom:NextInteger(1, 3) do
                local nLenV = oRandom:NextInteger(2, 5) * 2.5
                -- hangs just outside the grass lip (1.5 out), so it reads as ooze, not a slot in the wall
                local vTop = Vector3.new(nFaceX - nSide * 2.4, nTopY + 2.5, nZ + oRandom:NextNumber(-nSeg * 0.45, nSeg * 0.45))
                Block(oParent, "Tar", Vector3.new(1.8, nLenV, 3), vTop - Vector3.new(0, nLenV / 2, 0), Color3.fromHex("2A2026"))
                Block(oParent, "TarShine", Vector3.new(0.3, nLenV * 0.7, 0.6), vTop - Vector3.new(nSide * 0.8, nLenV * 0.4, 0.7), Color3.fromHex("6A5A70"))
                Block(oParent, "TarBlob", Vector3.new(2.4, 2, 3.6), vTop - Vector3.new(0, nLenV, 0), Color3.fromHex("2A2026"))
                Block(oParent, "TarCap", Vector3.new(3.4, 1, 4), vTop + Vector3.new(nSide * 0.5, 0.4, 0), Color3.fromHex("2A2026"))
            end
        end
    end,
    -- Icicles: stepped blue-white spikes under the ledges.
    Icicles = function(oParent, nSide)
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if oRandom:NextNumber() > 0.45 then return end
            for _ = 1, oRandom:NextInteger(2, 3) do
                local nL = oRandom:NextInteger(2, 4) * 1.5
                local vTop = Vector3.new(nFaceX - nSide * 2.3, nTopY + 1.5, nZ + oRandom:NextNumber(-nSeg * 0.45, nSeg * 0.45))
                Block(oParent, "Icicle", Vector3.new(1.6, nL, 2.2), vTop - Vector3.new(0, nL / 2, 0), Color3.fromHex("CDEFFF"), Enum.Material.Glass, 0.1)
                Block(oParent, "IcicleTip", Vector3.new(0.9, nL * 0.6, 1.1), vTop - Vector3.new(0, nL + nL * 0.3, 0), Color3.fromHex("E8F8FF"), Enum.Material.Glass, 0.1)
            end
        end
    end,
    -- Crystal clusters standing on the ledges: a tall centre shard with smaller ones fanning out and
    -- leaning toward the canyon. (Small shards stuck flat on the wall read as stray glowing bits.)
    Crystals = function(oParent, nSide)
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if iTier > 3 or oRandom:NextNumber() > 0.55 then return end
            local vBase = Vector3.new(nFaceX + nSide * 3, nTopY + 2.5, nZ + oRandom:NextNumber(-nSeg * 0.4, nSeg * 0.4))
            local cGlow = if oRandom:NextNumber() < 0.5 then Color3.fromHex("B86CFF") else Color3.fromHex("FF7BE0")
            local cDim = cGlow:Lerp(Color3.new(0.15, 0.05, 0.3), 0.45)
            local nBig = oRandom:NextNumber(9, 14)
            -- { lean toward canyon (deg), sideways lean (deg), height share, offset along z }
            for j, t in { { 8, 0, 1.0, 0 }, { 28, -22, 0.65, -2.6 }, { 30, 20, 0.6, 2.6 }, { 45, -8, 0.4, 0.9 }, { 18, 35, 0.38, -1.2 } } do
                local nH = nBig * t[3]
                local nW = if j == 1 then 3 else 2.2
                local o = Block(oParent, "Crystal", Vector3.new(nW, nH, nW), vBase, if j % 2 == 0 then cDim else cGlow, Enum.Material.Neon)
                o.CFrame = CFrame.new(vBase + Vector3.new(0, 0, t[4]))
                    * CFrame.Angles(math.rad(t[2]), 0, math.rad(nSide * t[1]))
                    * CFrame.new(0, nH / 2 - 0.5, 0)
            end
        end
    end,
    -- Lava falls: an orange stream with a thin glowing core, pooling at the foot.
    LavaFalls = function(oParent, nSide)
        local tFall: { number }? = nil
        local function Sheet(nX: number, nY0: number, nY1: number, nZc: number)
            local nH = nY1 - nY0
            if nH < 1 then return end
            local oFall = Block(oParent, "LavaFall", Vector3.new(2.2, nH, 8), Vector3.new(nX, nY0 + nH / 2, nZc), Color3.fromHex("FF7A1A"))
            Studs(oFall, { if nSide > 0 then Enum.NormalId.Left else Enum.NormalId.Right }, Color3.fromHex("FF7A1A"), false)
            Block(oParent, "LavaCore", Vector3.new(0.5, nH, 2), Vector3.new(nX - nSide * 1.2, nY0 + nH / 2, nZc), Color3.fromHex("FFB13B"), Enum.Material.Neon)
        end
        return function(nFaceX, nTopY, nZ, iTier, nSeg)
            if iTier == 1 then
                tFall = nil
                if oRandom:NextNumber() > 0.25 then return end
                local nZc = nZ + oRandom:NextNumber(-nSeg * 0.25, nSeg * 0.25)
                local nX = nFaceX - nSide * 1.2
                Sheet(nX, 0, nTopY + 2.5, nZc)
                Block(oParent, "LavaFoot", Vector3.new(10, 1, 14), Vector3.new(nX - nSide * 5, 0.5, nZc), Color3.fromHex("E8500F"), Enum.Material.Neon)
                tFall = { nFaceX, nTopY, nZc }
            elseif iTier == 2 and tFall then
                local nX1, nTop1, nZc = tFall[1], tFall[2], tFall[3]
                local nRun = math.abs(nFaceX - nX1)
                Block(oParent, "LavaStream", Vector3.new(nRun, 0.6, 8), Vector3.new((nFaceX + nX1) / 2, nTop1 + 2.8, nZc), Color3.fromHex("FF7A1A"))
                Sheet(nFaceX - nSide * 1.2, nTop1 + 2.5, nTopY + 2.5, nZc)
                tFall = nil
            end
        end
    end,
}

local function BuildRim()
    local oRim = Folder("Rim", oWorld)
    local nY = CanyonMath.RimY
    local vMin = Vector3.new(WorldLayout.RimMinX, 0, WorldLayout.RimMinZ)
    local vMax = Vector3.new(WorldLayout.RimMaxX, nY, WorldLayout.RimMaxZ)
    -- Rim plateau: a studded checker slab (top at RimY, where props and dinos stand).
    local oPlateau = Part({ Name = "RimFloor", Size = Vector3.new(vMax.X - vMin.X, 8, vMax.Z - vMin.Z),
        Position = Vector3.new((vMin.X + vMax.X) / 2, nY - 4, (vMin.Z + vMax.Z) / 2), Parent = oRim })
    Studs(oPlateau, { Enum.NormalId.Top }, Color3.fromHex("5ED43C"))
    -- Cliff face down into the canyon: a studded dirt wall with a grass-ledged step halfway down.
    local cDirt, cGrass = Color3.fromHex("A8713F"), Color3.fromHex("5ED43C")
    local nW = vMax.X - vMin.X + 40
    local oFace = Part({ Name = "RimCliff", Size = Vector3.new(nW, nY, 6), Position = Vector3.new(0, nY / 2, vMin.Z - 3), Parent = oRim })
    Studs(oFace, { Enum.NormalId.Front }, cDirt)
    local nStep = math.floor(nY * 0.45)
    local oStep = Part({ Name = "RimStep", Size = Vector3.new(nW, nStep, 10), Position = Vector3.new(0, nStep / 2, vMin.Z - 11), Parent = oRim })
    Studs(oStep, { Enum.NormalId.Front }, cDirt:Lerp(Color3.new(0, 0, 0), 0.08))
    for _, t in { { nY, -3, 6 }, { nStep, -11, 10 } } do
        local oLedge = Part({ Name = "Ledge", Size = Vector3.new(nW, 2.5, t[3] + 1.5), Position = Vector3.new(0, t[1] + 1.25 - (if t[1] == nY then 2.5 else 0), vMin.Z + t[2] - 0.75), Parent = oRim })
        Studs(oLedge, { Enum.NormalId.Top, Enum.NormalId.Front }, cGrass)
    end
    -- Low safety rail along the edge, with gaps in front of each launch stand
    for i = 1, GameConfig.PlotCount + 1 do
        local nX = -176 + (i - 1) * WorldLayout.PlotSpacing - WorldLayout.PlotSpacing / 2
        local oRail = Part({ Name = "Rail", Size = Vector3.new(22, 2.5, 2.5), Position = Vector3.new(nX, nY + 1.25, vMin.Z + 1), Parent = oRim })
        Studs(oRail, { Enum.NormalId.Top, Enum.NormalId.Front, Enum.NormalId.Back }, Color3.fromHex("B5793F"), false)
    end
    -- Back decoration
    for _ = 1, 18 do
        local vPos = Vector3.new(oRandom:NextNumber(-195, 195), nY, oRandom:NextNumber(125, 148))
        PlaceProp("JungleTree", CFrame.new(vPos), oRandom:NextNumber(0.9, 1.4), TempTree(Color3.fromHex("8B5A2B"), Color3.fromHex("2FB344"), 14))
    end
end

-- Per-area look. Prop: the main scattered prop (Tree props get trunk/leaf tints, others a Leaves tint
-- or an explicit Tint table). Decor: small ground clutter { asset, scale, tint? }. Feature: a second
-- terrain material splashed over the floor. Hero: a few big landmark props along the walls.
local tBiomeLook = {
    Jungle = { Floor = "5ED43C", WallDetail = "Waterfall", CliffTop = "5ED43C", Wall = "A8713F", Prop = "JungleTree", Tree = true, Trunk = "8B5A2B", Leaves = "1FA82F",
        Terrain = Enum.Material.Grass, Decor = { "GrassClump", 2.2 } },
    Swamp = { Floor = "7FA83A", WallDetail = "Vines", CliffTop = "8FBF3A", Wall = "6B5A34", Prop = "SwampTree", Tree = true, Trunk = "4E3B24", Leaves = "6B8E23",
        Terrain = Enum.Material.Mud, Feature = Enum.Material.Water, FeatureCount = 7, Decor = { "GrassClump", 2.6, { Leaves = "6B8E23" } } },
    TarPits = { Floor = "8A6A4E", WallDetail = "TarDrips", CliffTop = "7E9A3E", Wall = "5A4436", Prop = "TarRock", Leaves = "5A4A40",
        Terrain = Enum.Material.Ground, Feature = Enum.Material.Asphalt, FeatureCount = 9, Decor = { "Bones", 2 } },
    Badlands = { Floor = "F0C070", Wall = "D9773E", Prop = "Cactus", Tree = true, PropScale = { 3, 4.6 }, Count = 20, Trunk = "3E8E3A", Leaves = "4FA83F", CliffTop = "F0C070",
        Terrain = Enum.Material.Sandstone, Feature = Enum.Material.Sand, FeatureCount = 8, Decor = { "Bones", 2.2 } },
    CoralCoast = { Floor = "F7DE96", WallDetail = "Waterfall", CliffTop = "6FD65A", Wall = "D9A866", Prop = "PalmTree", Tree = true, PropScale = { 3.2, 4.6 }, Count = 20, Trunk = "B07A45", Leaves = "2FBF5A",
        Terrain = Enum.Material.Sand, Lagoon = true, Decor = { "Coral", 3, { Glow = "FF7BA8", Band = "FF5A5A", Gold = "FFB13B" } } },
    IceAge = { Floor = "EEF7FF", WallDetail = "Icicles", CliffTop = "FFFFFF", Wall = "8FCDEB", Prop = "IceBlock", Leaves = "FFFFFF",
        Terrain = Enum.Material.Snow, Feature = Enum.Material.Glacier, FeatureCount = 6, Decor = { "Crystal", 2.5 } },
    Redwood = { Floor = "48B04A", WallDetail = "Vines", CliffTop = "3E9A3A", Wall = "8A5A3A", Prop = "Redwood", Tree = true, PropScale = { 3.6, 5.6 }, Count = 24, Trunk = "8E3B22", Leaves = "1E7A3A",
        Terrain = Enum.Material.LeafyGrass, Decor = { "GrassClump", 3, { Leaves = "2E8B3E" } } },
    CrystalCaves = { Floor = "6A55B8", WallDetail = "Crystals", Wall = "4A3A7A", Prop = "CrystalCluster", PropScale = { 2.6, 4.8 }, Count = 20, Tint = { Glow = "5E2CA8", RockDark = "2A2240" }, CliffTop = "A97CFF",
        Terrain = Enum.Material.Rock, Decor = { "Crystal", 2.6, { Ice = "D46BC4" } }, Lights = "C27BFF" },
    Volcano = { Floor = "4A3434", WallDetail = "LavaFalls", Wall = "3B2420", Prop = "LavaRock", Leaves = "FF6A1A", CliffTop = "6A3A2A",
        Terrain = Enum.Material.Asphalt, Feature = Enum.Material.CrackedLava, FeatureCount = 12, Lights = "FF6A1A" },
    SkyIslands = { Floor = "F2F7FF", Wall = "BFD8FF", Prop = "Cloud", PropScale = { 2.5, 4.5 }, Tint = { Snow = "FFFFFF" },
        Terrain = Enum.Material.Salt, Decor = { "Cloud", 1.2 }, NoWalls = true, NoMounds = true },
}

-- How each terrain "feature" material looks as a flat studded pad on the part floor.
-- Rim: the pool's raised lip colour (default: the floor darkened). Bubble: blocks breaking the surface.
local FEATURE_LOOK = {
    [Enum.Material.Water] = { Color = Color3.fromHex("3FB8D8"), Material = Enum.Material.Glass, Transparency = 0.15, TextureTransparency = 0.6,
        Rim = Color3.fromHex("5E7A2E"), Bubble = Color3.fromHex("6FD45A") },                           -- lily pads
    [Enum.Material.Asphalt] = { Color = Color3.fromHex("231C1E"), Material = Enum.Material.SmoothPlastic,
        Rim = Color3.fromHex("5A4436"), Bubble = Color3.fromHex("3A2E30") },                           -- tar bubbles
    [Enum.Material.CrackedLava] = { Color = Color3.fromHex("E8500F"), Material = Enum.Material.Neon, TextureTransparency = 0.6,
        Rim = Color3.fromHex("2A1E1C"), Bubble = Color3.fromHex("FFB13B"), BubbleNeon = true },        -- lava with black basalt lip
    [Enum.Material.Sand] = { Color = Color3.fromHex("F5D98F"), Material = Enum.Material.SmoothPlastic, Rim = Color3.fromHex("D9A866") },
    [Enum.Material.Glacier] = { Color = Color3.fromHex("A8E4FF"), Material = Enum.Material.Glass, Transparency = 0.1, TextureTransparency = 0.5,
        Rim = Color3.fromHex("FFFFFF"), Bubble = Color3.fromHex("D9F4FF") },                           -- ice chunks
}

local function Tints(t: { [string]: string }?): { [string]: Color3 }?
    if not t then return nil end
    local tOut = {}
    for k, v in t do tOut[k] = Color3.fromHex(v) end
    return tOut
end

-- Stylised terrain palette (bright and saturated to match the art style).
local function ApplyTerrainColours()
    local oTerrain = Workspace.Terrain
    oTerrain:SetMaterialColor(Enum.Material.Grass, Color3.fromHex("5DC93E"))
    oTerrain:SetMaterialColor(Enum.Material.Mud, Color3.fromHex("6B7A34"))
    oTerrain:SetMaterialColor(Enum.Material.Ground, Color3.fromHex("6A5243"))
    oTerrain:SetMaterialColor(Enum.Material.Asphalt, Color3.fromHex("1E1A1C"))
    oTerrain:SetMaterialColor(Enum.Material.Snow, Color3.fromHex("F2F8FF"))
    oTerrain:SetMaterialColor(Enum.Material.Glacier, Color3.fromHex("9EDCF5"))
    oTerrain:SetMaterialColor(Enum.Material.Basalt, Color3.fromHex("3A1E18"))
    oTerrain:SetMaterialColor(Enum.Material.Rock, Color3.fromHex("4A3A80"))
    oTerrain:SetMaterialColor(Enum.Material.CrackedLava, Color3.fromHex("FF6A1A"))
    oTerrain:SetMaterialColor(Enum.Material.Sandstone, Color3.fromHex("E09A5A"))
    oTerrain:SetMaterialColor(Enum.Material.Sand, Color3.fromHex("F2D89A"))
    oTerrain:SetMaterialColor(Enum.Material.LeafyGrass, Color3.fromHex("3E9A3A"))
    oTerrain:SetMaterialColor(Enum.Material.Slate, Color3.fromHex("4A3F6B"))
    oTerrain:SetMaterialColor(Enum.Material.Salt, Color3.fromHex("EAF3FF"))
    oTerrain.WaterColor = Color3.fromHex("3AAFB8")
    oTerrain.WaterTransparency = 0.6
    oTerrain.WaterWaveSize = 0.1
end

local BuildLandmarks: (Folder) -> ()

local function BuildCanyon()
    local oCanyon = Folder("Canyon", oWorld)
    local oFloors = Folder("Floors", oCanyon)
    local nHalf = CanyonMath.CanyonHalfWidth
    local nLen = CanyonMath.BiomeLength
    for i, tBiome in DinoConfig.Biomes do
        local tLook = tBiomeLook[tBiome.Id]
        local oBiome = Folder(tBiome.Id, oCanyon)
        local nZ0 = CanyonMath.CanyonStartZ - (i - 1) * nLen
        local nMidZ = nZ0 - nLen / 2
        -- Floor: one studded checker slab per area in its own colours (cheap, and the checker squares
        -- help players read distance and where the bait lands). Floor pieces live in Canyon.Floors so
        -- the wildlife can stand on them without treating them as obstacles.
        local cFloor = Color3.fromHex(tLook.Floor)
        local nFloorMaxX = if tLook.Lagoon then 70 else nHalf + 20
        local nFloorMinX = -nHalf - 20
        local oFloor = Part({ Name = "Floor", Size = Vector3.new(nFloorMaxX - nFloorMinX, 4, nLen + 0.05),
            Position = Vector3.new((nFloorMinX + nFloorMaxX) / 2, CanyonMath.FloorY - 2, nMidZ), Parent = oFloors })
        Studs(oFloor, { Enum.NormalId.Top }, cFloor)
        if tLook.Lagoon then
            -- A turquoise lagoon along the right-hand side of the beach (terrain water, sand bed).
            local nW = nHalf + 20 - 70
            local oTerrain = Workspace.Terrain
            oTerrain:FillBlock(CFrame.new(70 + nW / 2, CanyonMath.FloorY - 4, nMidZ), Vector3.new(nW, 4, nLen), Enum.Material.Water)
            oTerrain:FillBlock(CFrame.new(70 + nW / 2, CanyonMath.FloorY - 8, nMidZ), Vector3.new(nW, 4, nLen), Enum.Material.Sand)
            local oEdge = Part({ Name = "Floor", Size = Vector3.new(2, 4, nLen), Position = Vector3.new(70, CanyonMath.FloorY - 2.2, nMidZ), Parent = oFloors })
            Studs(oEdge, { Enum.NormalId.Right }, cFloor:Lerp(Color3.new(0, 0, 0), 0.15))
        end
        -- Feature pools (swamp water, tar, lava, sand, ice): a pool surface inside a raised studded rim
        -- with stepped corners, plus a few bubbles / ice chunks poking out. Flat painted squares on the
        -- floor had no depth and read as stickers.
        local tFeature = tLook.Feature and FEATURE_LOOK[tLook.Feature]
        local nSnap = 2.5 -- whole studs, so everything lines up with the floor grid
        local function Snap(n: number): number return math.floor(n / nSnap + 0.5) * nSnap end
        -- Footprints already used on this floor (pools, then geysers), so nothing overlaps.
        local tUsed: { { number } } = {}
        local function Free(nX: number, nZ: number, nHW: number, nHD: number): boolean
            for _, r in tUsed do
                if math.abs(nX - r[1]) < nHW + r[3] + 6 and math.abs(nZ - r[2]) < nHD + r[4] + 6 then return false end
            end
            return true
        end
        for _ = 1, (if tFeature then tLook.FeatureCount or 0 else 0) do
            local nW = Snap(oRandom:NextNumber(20, 38))
            local nD = Snap(nW * oRandom:NextNumber(0.6, 0.85))
            local vC
            for _ = 1, 8 do
                local v = Vector3.new(Snap(oRandom:NextNumber(-nHalf + 62, nHalf - 62)), CanyonMath.FloorY, Snap(nZ0 - oRandom:NextNumber(35, nLen - 35)))
                if Free(v.X, v.Z, nW / 2 + 2.5, nD / 2 + 2.5) then vC = v break end
            end
            if not vC then continue end
            table.insert(tUsed, { vC.X, vC.Z, nW / 2 + 2.5, nD / 2 + 2.5 })
            local oPool = Instance.new("Model")
            oPool.Name = "Pool"
            local oPad = Part({ Name = "Surface", Size = Vector3.new(nW, 0.5, nD), Position = vC + Vector3.new(0, 0.6, 0), CanCollide = false, Parent = oPool })
            Studs(oPad, { Enum.NormalId.Top }, tFeature.Color, false)
            oPad.Material = tFeature.Material
            oPad.Transparency = tFeature.Transparency or 0
            for _, oTex in oPad:GetChildren() do
                if oTex:IsA("Texture") then oTex.Transparency = tFeature.TextureTransparency or 0 end
            end
            -- Rim: four studded walls one block wide, the corners cut in a step so it isn't a plain box.
            local cRim = if tFeature.Rim then tFeature.Rim else cFloor:Lerp(Color3.new(0, 0, 0), 0.28)
            for _, t in { { 0, nD / 2 + 1.25, nW - nSnap * 2, nSnap }, { 0, -nD / 2 - 1.25, nW - nSnap * 2, nSnap },
                          { nW / 2 + 1.25, 0, nSnap, nD - nSnap * 2 }, { -nW / 2 - 1.25, 0, nSnap, nD - nSnap * 2 } } do
                local oRim = Part({ Name = "Rim", Size = Vector3.new(t[3], 2, t[4]), Position = vC + Vector3.new(t[1], 1, t[2]), Parent = oPool })
                Studs(oRim, { Enum.NormalId.Top }, cRim, false)
            end
            for _, sx in { -1, 1 } do
                for _, sz in { -1, 1 } do
                    local oCorner = Part({ Name = "Rim", Size = Vector3.new(nSnap, 2, nSnap), Position = vC + Vector3.new(sx * (nW / 2 - 1.25), 1, sz * (nD / 2 - 1.25)), Parent = oPool })
                    Studs(oCorner, { Enum.NormalId.Top }, cRim, false)
                end
            end
            -- Bubbles / chunks: single blocks breaking the surface.
            if tFeature.Bubble then
                for _ = 1, oRandom:NextInteger(3, 5) do
                    local vB = vC + Vector3.new(Snap(oRandom:NextNumber(-nW / 2 + 5, nW / 2 - 5)), 1.1 + oRandom:NextNumber(0, 0.6), Snap(oRandom:NextNumber(-nD / 2 + 5, nD / 2 - 5)))
                    local oB = Part({ Name = "Bubble", Size = Vector3.one * nSnap * oRandom:NextInteger(1, 2) * 0.6, Position = vB, CanCollide = false, Parent = oPool })
                    Studs(oB, { Enum.NormalId.Top }, tFeature.Bubble, false)
                    if tFeature.BubbleNeon then oB.Material = Enum.Material.Neon end
                end
            end
            oPool.Parent = oFloors
        end
        -- Raised studded mounds: two or three stacked slabs on the sides of the canyon (never in the
        -- centre flight lane), giving each floor some height instead of one flat sheet.
        if not tLook.NoMounds then
            local cTop = Color3.fromHex(tLook.CliffTop or tLook.Floor)
            local cSide = Color3.fromHex(tLook.Wall)
            for k = 1, 4 do
                local nSide = if k % 2 == 0 then 1 else -1
                local vC = Vector3.new(Snap(nSide * (nHalf - 18)), CanyonMath.FloorY, Snap(nZ0 - 40 - (k - 1) * 95 - oRandom:NextNumber(0, 30)))
                local nW, nD = Snap(oRandom:NextNumber(22, 30)), Snap(oRandom:NextNumber(30, 48))
                local nY = 0
                for iTier = 1, oRandom:NextInteger(2, 3) do
                    local nH = oRandom:NextInteger(2, 4) * 2
                    local oTier = Part({ Name = "Mound", Size = Vector3.new(nW, nH, nD), Position = vC + Vector3.new(0, nY + nH / 2, 0), Parent = oBiome })
                    -- only the faces seen from the rim: toward the canyon centre and back up the canyon (+Z)
                    Studs(oTier, { if nSide > 0 then Enum.NormalId.Left else Enum.NormalId.Right, Enum.NormalId.Back }, cSide:Lerp(cTop, 0.15 * iTier))
                    local oTop = Part({ Name = "MoundTop", Size = Vector3.new(nW + 0.6, 1, nD + 0.6), Position = vC + Vector3.new(0, nY + nH + 0.5, 0), Parent = oBiome })
                    Studs(oTop, { Enum.NormalId.Top }, cTop)
                    nY += nH + 1
                    nW, nD = Snap(nW * 0.62), Snap(nD * 0.62)
                    if nW < 8 or nD < 8 then break end
                end
            end
        end
        -- Blended border: stud tiles of the previous area's floor scattered into this one, thinning out,
        -- so areas fade into each other instead of switching at a straight line.
        if i > 1 then
            local tPrev = tBiomeLook[DinoConfig.Biomes[i - 1].Id]
            local cPrev = Color3.fromHex(tPrev.Floor)
            for _ = 1, 18 do
                local nDepth = oRandom:NextNumber(0, 1) ^ 2 * 45
                local nSize = nSnap * oRandom:NextInteger(2, 4)
                local vT = Vector3.new(Snap(oRandom:NextNumber(-nHalf + 10, nHalf - 10)), CanyonMath.FloorY + 0.08, Snap(nZ0 - nDepth))
                local oTile = Part({ Name = "BorderTile", Size = Vector3.new(nSize, 0.2, nSize), Position = vT, CanCollide = false, Parent = oFloors })
                Studs(oTile, { Enum.NormalId.Top }, cPrev)
            end
        end
        -- Walls: stepped studded terraces with grass ledges, climbing toward the far areas.
        local nWallHeight = 70 + i * 8
        for _, nSide in (if tLook.NoWalls then {} else { -1, 1 }) do
            local fnMake = tLook.WallDetail and WALL_DETAILS[tLook.WallDetail]
            TerraceWall(oBiome, nSide, nHalf, nZ0, nLen, nWallHeight, Color3.fromHex(tLook.Wall), Color3.fromHex(tLook.CliffTop or tLook.Floor), fnMake and fnMake(oBiome, nSide))
        end
        -- Biome decoration from the Blender kit (cheap, small props).
        local tDecor = tLook.Decor
        if tDecor then
            local tTint = Tints(tDecor[3])
            for _ = 1, 16 do
                local vPos = Vector3.new(oRandom:NextNumber(-nHalf + 15, nHalf - 15), CanyonMath.FloorY, nZ0 - oRandom:NextNumber(15, nLen - 15))
                if tLook.Lagoon then
                    -- Coral grows on the lagoon bed.
                    vPos = Vector3.new(oRandom:NextNumber(88, nHalf - 12), CanyonMath.FloorY - 5, vPos.Z)
                end
                PlaceProp(tDecor[1], CFrame.new(vPos) * CFrame.Angles(0, oRandom:NextNumber(0, 6.28), 0), tDecor[2] * oRandom:NextNumber(0.8, 1.3), function() end, tTint).Parent = oBiome
            end
        end
        -- Biome gate: an arch of two pillars + a floating sign readable from the rim
        if i > 1 then
            for _, nSide in { -1, 1 } do
                -- Studded gate pillar in the area colour with a glowing cap (reads from the rim).
                local oPillar = Part({ Name = "GatePillar", Size = Vector3.new(10, 70, 10), Position = Vector3.new(nSide * (nHalf - 10), 35, nZ0), Parent = oBiome })
                Studs(oPillar, { Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right }, tBiome.Color)
                Part({ Name = "GateCap", Size = Vector3.new(12.5, 5, 12.5), Position = Vector3.new(nSide * (nHalf - 10), 72.5, nZ0), Color = tBiome.Color:Lerp(Color3.new(1, 1, 1), 0.35), Material = Enum.Material.Neon, Parent = oBiome })
            end
            local oSign = Part({ Name = "GateSign", Size = Vector3.new(1, 1, 1), Transparency = 1, CanCollide = false, Position = Vector3.new(0, 70, nZ0), Parent = oBiome })
            local oBillboard = Label(oSign, `{tBiome.Name}\n{Format.Meters(tBiome.MinMeters)}`, 36, Color3.new(1, 1, 1), Vector3.zero)
            -- Sized in studs (scale) so distant gates shrink naturally but stay readable from the rim.
            -- Only the next few gates show; farther ones piled into an unreadable cluster on the horizon.
            oBillboard.MaxDistance = 1300
            oBillboard.Size = UDim2.fromScale(110, 50)
        end
        -- Props
        local tScale = tLook.PropScale or (if tLook.Tree then { 1.6, 3 } else { 2.5, 6 })
        for _ = 1, tLook.Count or 26 do
            local vPos = Vector3.new(oRandom:NextNumber(-nHalf + 15, nHalf - 15), CanyonMath.FloorY, nZ0 - oRandom:NextNumber(20, nLen - 20))
            if math.abs(vPos.X) > 25 and not (tLook.Lagoon and vPos.X > 66) and Free(vPos.X, vPos.Z, 5, 5) then
                local cfProp = CFrame.new(vPos) * CFrame.Angles(0, oRandom:NextNumber(0, 6.28), 0)
                local nScale = oRandom:NextNumber(tScale[1], tScale[2])
                if tLook.Prop == "Cloud" then
                    -- Sky Islands: clouds drift at different heights above the cloud floor.
                    cfProp = cfProp + Vector3.new(0, oRandom:NextNumber(0, 40), 0)
                end
                if tLook.Tree then
                    PlaceProp(tLook.Prop, cfProp, nScale, TempTree(Color3.fromHex(tLook.Trunk), Color3.fromHex(tLook.Leaves), 16),
                        { Trunk = Color3.fromHex(tLook.Trunk), Leaves = Color3.fromHex(tLook.Leaves) }).Parent = oBiome
                else
                    local tTint = Tints(tLook.Tint)
                    PlaceProp(tLook.Prop, cfProp, nScale, TempRock(Color3.fromHex(tLook.Leaves or "FFFFFF")), tTint).Parent = oBiome
                end
            end
        end
        -- Landmarks hugging the walls (e.g. Badlands mesas), leaving the flight lane clear.
        if tLook.Hero then
            local tHero = tLook.Hero
            for k = 0, 3 do
                local nSide = if k % 2 == 0 then -1 else 1
                local vPos = Vector3.new(nSide * (nHalf - oRandom:NextNumber(10, 35)), CanyonMath.FloorY, nZ0 - 50 - k * 95)
                PlaceProp(tHero[1], CFrame.new(vPos) * CFrame.Angles(0, oRandom:NextNumber(0, 6.28), 0), oRandom:NextNumber(tHero[2], tHero[3]), function() end, Tints(tHero[4])).Parent = oBiome
            end
        end
        -- Coloured glow lights for the darker areas.
        if tLook.Lights then
            for k = 0, 3 do
                local oLamp = Part({ Name = "AreaLight", Size = Vector3.one, Transparency = 1, CanCollide = false,
                    Position = Vector3.new((k % 2 * 2 - 1) * nHalf * 0.5, 25, nZ0 - 50 - k * 100), Parent = oBiome })
                local oLight = Instance.new("PointLight")
                oLight.Range = 60
                oLight.Brightness = 2
                oLight.Color = Color3.fromHex(tLook.Lights)
                oLight.Parent = oLamp
            end
        end
        -- Geysers: visual bounce vents along the floor (the actual bounce timing is server-planned)
        for _ = 1, 6 do
            local vPos
            for _ = 1, 8 do
                local v = Vector3.new(oRandom:NextNumber(-nHalf + 45, nHalf - 45), CanyonMath.FloorY, nZ0 - oRandom:NextNumber(30, nLen - 30))
                if Free(v.X, v.Z, 6, 6) then vPos = v break end
            end
            if not vPos then continue end
            table.insert(tUsed, { vPos.X, vPos.Z, 6, 6 })
            PlaceProp("GeyserVent", CFrame.new(vPos), 2.2, function(oModel)
                Part({ Name = "Glow", Shape = Enum.PartType.Cylinder, Size = Vector3.new(1, 10, 10), CFrame = CFrame.Angles(0, 0, math.rad(90)), Color = Color3.fromHex("5EC8F2"), Material = Enum.Material.Neon, Parent = oModel })
            end).Parent = oBiome
        end
    end
    BuildLandmarks(oCanyon)
end

local function BiomeStartZ(sId: string): number?
    for i, tBiome in DinoConfig.Biomes do
        if tBiome.Id == sId then
            return CanyonMath.CanyonStartZ - (i - 1) * CanyonMath.BiomeLength
        end
    end
    return nil
end

-- Volcanoes towering over the Volcano area (one each side, outside the walls so the flight lane
-- stays clear), with smoke, embers and a crater glow; then floating islands for the Sky Islands finale.
BuildLandmarks = function(oCanyon: Folder)
    local nHalf = CanyonMath.CanyonHalfWidth
    local nLen = CanyonMath.BiomeLength
    local nVolcanoZ = BiomeStartZ("Volcano")
    if nVolcanoZ then
        for _, t in { { -1, 0.55, 3.9 }, { 1, 0.9, 3.2 } } do
            local nSide, nAlong, nScale = t[1], t[2], t[3]
            local oVolcano = PlaceProp("VolcanoBig", CFrame.new(nSide * (nHalf + 70 * nScale * 0.85), CanyonMath.FloorY - 6, nVolcanoZ - nLen * nAlong), nScale, function(oModel)
                for iLayer = 0, 5 do
                    local nRadius = 70 - iLayer * 10
                    Part({ Name = "RockDark", Shape = Enum.PartType.Cylinder, Size = Vector3.new(14, nRadius * 2, nRadius * 2), CFrame = CFrame.new(0, iLayer * 14 + 7, 0) * CFrame.Angles(0, 0, math.rad(90)), Color = Color3.fromHex("3B1A14"), Material = Enum.Material.Basalt, Parent = oModel })
                end
            end, { Rock = Color3.fromHex("5A2E24"), RockDark = Color3.fromHex("2A1612"), Lava = Color3.fromHex("FF7A1A"), Glow = Color3.fromHex("FF7A1A") })
            oVolcano.Parent = oCanyon
            -- Flat orange lava streams: neon at this size bloomed into a solid wall of glare.
            for _, o in oVolcano:GetDescendants() do
                if o:IsA("BasePart") and o.Material == Enum.Material.Neon then
                    o.Material = Enum.Material.SmoothPlastic
                    o.Color = Color3.fromHex("FF7A1A")
                end
            end
            local cfBox, vSize = oVolcano:GetBoundingBox()
            local vCrater = cfBox.Position + Vector3.new(0, vSize.Y / 2 - 4, 0)
            local oCrater = Part({ Name = "Crater", Size = Vector3.new(vSize.X * 0.2, 2, vSize.Z * 0.2), Transparency = 1, CanCollide = false, Position = vCrater, Parent = oCanyon })
            local oLight = Instance.new("PointLight")
            oLight.Range = 60
            oLight.Brightness = 6
            oLight.Color = Color3.fromHex("FF6A1A")
            oLight.Parent = oCrater
            local oSmoke = Instance.new("ParticleEmitter")
            oSmoke.Name = "Smoke"
            oSmoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
            oSmoke.Color = ColorSequence.new(Color3.fromHex("5A4A48"), Color3.fromHex("2A2222"))
            oSmoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 18 * nScale), NumberSequenceKeypoint.new(1, 45 * nScale) })
            oSmoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
            oSmoke.Lifetime = NumberRange.new(8, 12)
            oSmoke.Speed = NumberRange.new(10, 16)
            oSmoke.SpreadAngle = Vector2.new(12, 12)
            oSmoke.Rate = 3
            oSmoke.RotSpeed = NumberRange.new(-15, 15)
            oSmoke.Parent = oCrater
            local oEmbers = Instance.new("ParticleEmitter")
            oEmbers.Name = "Embers"
            oEmbers.Texture = "rbxasset://textures/particles/sparkles_main.dds"
            oEmbers.Color = ColorSequence.new(Color3.fromHex("FFB13B"), Color3.fromHex("FF3A1A"))
            oEmbers.LightEmission = 1
            oEmbers.Size = NumberSequence.new(2.5, 0.5)
            oEmbers.Lifetime = NumberRange.new(3, 5)
            oEmbers.Speed = NumberRange.new(30, 55)
            oEmbers.SpreadAngle = Vector2.new(25, 25)
            oEmbers.Acceleration = Vector3.new(0, -20, 0)
            oEmbers.Rate = 12
            oEmbers.Parent = oCrater
        end
    end
    local nSkyZ = BiomeStartZ("SkyIslands")
    if nSkyZ then
        local tIslands = {
            { -110, 60, 70, 3.2 }, { 120, 100, 150, 4.0 }, { -50, 150, 240, 2.8 }, { 100, 55, 310, 3.4 }, { -130, 120, 370, 4.4 },
            { 0, 170, nLen + 120, 9.0 }, -- the big finale island beyond the last metre
        }
        for _, t in tIslands do
            local vPos = Vector3.new(t[1], CanyonMath.FloorY + t[2], nSkyZ - t[3])
            PlaceProp("SkyIsland", CFrame.new(vPos) * CFrame.Angles(0, oRandom:NextNumber(0, 6.28), 0), t[4], function() end,
                { Leaves = Color3.fromHex("6FD45A"), Leaves2 = Color3.fromHex("B8F06A") }).Parent = oCanyon
        end
        -- Cloud banks along the edges and the far end hide the cloud floor's hard edges.
        local tWhite = { Snow = Color3.new(1, 1, 1) }
        for k = 0, 13 do
            for _, nSide in { -1, 1 } do
                local vPos = Vector3.new(nSide * (nHalf + oRandom:NextNumber(-10, 25)), CanyonMath.FloorY - oRandom:NextNumber(8, 16), nSkyZ - k * 32 - oRandom:NextNumber(0, 20))
                PlaceProp("Cloud", CFrame.new(vPos) * CFrame.Angles(0, math.rad(90 + oRandom:NextNumber(-20, 20)), 0), oRandom:NextNumber(5, 8), function() end, tWhite).Parent = oCanyon
            end
        end
        for k = -4, 4 do
            local vPos = Vector3.new(k * 48, CanyonMath.FloorY - oRandom:NextNumber(8, 16), nSkyZ - nLen - oRandom:NextNumber(0, 25))
            PlaceProp("Cloud", CFrame.new(vPos) * CFrame.Angles(0, oRandom:NextNumber(-0.3, 0.3), 0), oRandom:NextNumber(5, 8), function() end, tWhite).Parent = oCanyon
        end
    end
end

local function BuildPlots()
    local oPlots = Folder("Plots", oWorld)
    for i = 1, GameConfig.PlotCount do
        local tPlot = WorldLayout.Plot(i)
        local oPlot = Instance.new("Model")
        oPlot.Name = "Plot" .. i
        oPlot:SetAttribute("PlotIndex", i)
        local vSize = tPlot.Size
        local oFloor = Part({ Name = "Floor", Size = Vector3.new(vSize.X, 1, vSize.Z), Position = tPlot.Center + Vector3.new(0, 0.5, 0), Color = Color3.fromHex("C8E86A"), Material = Enum.Material.Grass, Parent = oPlot })
        Studs(oFloor, { Enum.NormalId.Top }, Color3.fromHex("9BE05A"))
        oPlot.PrimaryPart = oFloor
        -- Fence
        local cFence = Color3.fromHex("8B5A2B")
        for _, t in {
            { Vector3.new(vSize.X, 3, 1), Vector3.new(0, 2, vSize.Z / 2) },
            { Vector3.new(1, 3, vSize.Z), Vector3.new(-vSize.X / 2, 2, 0) },
            { Vector3.new(1, 3, vSize.Z), Vector3.new(vSize.X / 2, 2, 0) },
            { Vector3.new(vSize.X / 2 - 6, 3, 1), Vector3.new(-vSize.X / 4 - 3, 2, -vSize.Z / 2) },
            { Vector3.new(vSize.X / 2 - 6, 3, 1), Vector3.new(vSize.X / 4 + 3, 2, -vSize.Z / 2) },
        } do
            local oFence = Part({ Name = "Fence", Size = t[1], Position = tPlot.Center + t[2], CanCollide = true, Parent = oPlot })
            Studs(oFence, { Enum.NormalId.Top, Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right }, cFence, false)
        end
        -- Launch stand: the giant slingshot (Blender) on the canyon side of the pad, so the player stands behind it and looks through the fork.
        local vStand = tPlot.LaunchStand
        Part({ Name = "LaunchPad", Size = Vector3.new(10, 1, 8), Position = vStand + Vector3.new(0, 0.5, 0), Color = Color3.fromHex("FFC531"), Material = Enum.Material.SmoothPlastic, Parent = oPlot })
        local oSling = PlaceProp("LaunchSlingshot", CFrame.new(vStand + Vector3.new(0, 1, -3.4)), 1.15, function(oModel)
            Part({ Name = "Wood", Size = Vector3.new(1.2, 6, 1.2), CFrame = CFrame.new(0, 3, 0), Parent = oModel })
        end)
        -- Only the boulder base is solid: the fork, bands and pouch never snag the player.
        for _, o in oSling:GetDescendants() do
            if o:IsA("BasePart") and o.Name ~= "Rock" then o.CanCollide = false end
        end
        oSling.Parent = oPlot
        local oSign = Part({ Name = "OwnerSign", Size = Vector3.new(14, 4, 1), Position = tPlot.Center + Vector3.new(0, 6, vSize.Z / 2 + 1), Color = INK, Parent = oPlot })
        local oSurface = Instance.new("SurfaceGui")
        oSurface.Face = Enum.NormalId.Back
        oSurface.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
        oSurface.PixelsPerStud = 30
        oSurface.LightInfluence = 0
        local oText = Instance.new("TextLabel")
        oText.Name = "Text"
        oText.Size = UDim2.fromScale(1, 1)
        oText.BackgroundTransparency = 1
        oText.Font = Enum.Font.FredokaOne
        oText.TextScaled = true
        oText.TextColor3 = Color3.new(1, 1, 1)
        oText.Text = "Empty Plot"
        oText.Parent = oSurface
        oSurface.Parent = oSign
        local oDinos = Instance.new("Folder")
        oDinos.Name = "Dinos" -- clients render dino models here
        oDinos.Parent = oPlot
        oPlot.Parent = oPlots
    end
end

local function BuildTraining()
    local oTraining = Folder("Training", oWorld)
    for i, tPad in ShopConfig.Pads do
        local vPos = WorldLayout.Pad(i)
        local oPad = Part({ Name = "Pad" .. i, Size = WorldLayout.PadSize, Position = vPos + Vector3.new(0, 0.5, 0), Color = tPad.Color, Material = Enum.Material.Neon, Parent = oTraining })
        oPad:SetAttribute("PadIndex", i)
        -- Blender pad on top; the flat part stays as an invisible floor + label anchor.
        local bPadAsset = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets.World:FindFirstChild("TrainingPad") ~= nil
        if bPadAsset then
            oPad.Transparency = 1
            PlaceProp("TrainingPad", CFrame.new(vPos), 1.05, function() end, { Glow = tPad.Color }).Parent = oTraining
        end
        local sReq = if tPad.RequiredPower > 0 then `\nNeeds {Format.Number(tPad.RequiredPower)} Power` else ""
        Label(oPad, `{tPad.Name}\n+{Format.Number(tPad.PowerPerTick)} Power/s{sReq}`, 22, Color3.fromHex("FFE14D"), Vector3.new(0, 7, 0))
    end
    local oSign = Part({ Name = "TrainingSign", Size = Vector3.new(1, 1, 1), Transparency = 1, CanCollide = false, Position = WorldLayout.TrainingSign + Vector3.new(0, 14, 0), Parent = oTraining })
    Label(oSign, "TRAINING", 40, Color3.fromHex("FFE14D"), Vector3.zero)
end

local function BuildPedestals()
    local oShop = Folder("Shop", oWorld)
    local function Pedestal(sKind: string, i: number, tItem, vPos: Vector3, cColor: Color3)
        local oModel = Instance.new("Model")
        oModel.Name = `{sKind}_{tItem.Id}`
        oModel:SetAttribute("Kind", sKind)
        oModel:SetAttribute("ItemId", tItem.Id)
        oModel:SetAttribute("Tier", i)
        local oBase = Part({ Name = "Base", Size = Vector3.new(10, 4, 10), Position = vPos + Vector3.new(0, 2, 0), Color = Color3.fromHex("F4F1EA"), Material = Enum.Material.SmoothPlastic, Parent = oModel })
        -- Studded display block in the item's colour on a darker step (the plain white box predated
        -- the stud art direction).
        local tSides = { Enum.NormalId.Top, Enum.NormalId.Front, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Right }
        Studs(oBase, tSides, cColor:Lerp(Color3.new(1, 1, 1), 0.35), false)
        local oStep = Part({ Name = "Step", Size = Vector3.new(12, 1, 12), Position = vPos + Vector3.new(0, 0.5, 0), Parent = oModel })
        Studs(oStep, tSides, cColor:Lerp(Color3.new(0, 0, 0), 0.35), false)
        oModel.PrimaryPart = oBase
        -- Display item (Blender): slingshots share one model recoloured per tier; each bait has its own model.
        local sAsset = if sKind == "Bait" then "Bait_" .. tItem.Id else "SlingshotItem"
        local tTint = if sKind == "Slingshot" then { Wood = cColor } else nil
        local oItem = PlaceProp(sAsset, CFrame.new(vPos + Vector3.new(0, if sKind == "Bait" then 6.6 else 4.5, 0)), if sKind == "Bait" then 3.4 else 1.6, function(oTemp)
            Part({ Name = "Bait", Shape = if sKind == "Bait" then Enum.PartType.Ball else Enum.PartType.Block, Size = if sKind == "Bait" then Vector3.one * 3.5 else Vector3.new(1.2, 5, 3.5),
                CFrame = CFrame.new(0, 2, 0), Color = cColor, Parent = oTemp })
        end, tTint)
        for _, o in oItem:GetDescendants() do
            if o:IsA("BasePart") then o.CanCollide = false end
        end
        oItem.Name = "Item"
        oItem:SetAttribute("Spin", true)
        oItem.Parent = oModel
        local oPrompt = Instance.new("ProximityPrompt")
        oPrompt.ActionText = "View"
        oPrompt.ObjectText = tItem.Name
        oPrompt.KeyboardKeyCode = Enum.KeyCode.E
        oPrompt.GamepadKeyCode = Enum.KeyCode.ButtonX
        oPrompt.HoldDuration = 0
        oPrompt.MaxActivationDistance = 12
        oPrompt.RequiresLineOfSight = false
        oPrompt.Style = Enum.ProximityPromptStyle.Default
        oPrompt.Parent = oBase
        local sPrice = if tItem.Price > 0 then Format.Cash(tItem.Price) else "FREE"
        local sStat = if sKind == "Bait" then `{tItem.Luck}x Luck` else `{tItem.Multiplier}x Distance`
        local oLabel = Label(oBase, `{tItem.Name}\n{sStat}\n{sPrice}`, 20, Color3.new(1, 1, 1), Vector3.new(0, 14.5, 0))
        -- Sized in studs (not pixels) so neighbouring pedestal signs never overlap at a distance.
        oLabel.Size = UDim2.fromScale(15, 6.5)
        oLabel.MaxDistance = 90
        oModel.Parent = oShop
    end
    local tSlingColors = { "8B5A2B", "9CCC65", "F5F5DC", "3A2F2A", "D7CCC8", "263238", "8E44FF" }
    for i, tItem in ShopConfig.Slingshots do
        Pedestal("Slingshot", i, tItem, WorldLayout.SlingshotPedestal(i), Color3.fromHex(tSlingColors[i] or "FFFFFF"))
    end
    for i, tItem in ShopConfig.Bait do
        Pedestal("Bait", i, tItem, WorldLayout.BaitPedestal(i), tItem.Color)
    end
    local oSlingSign = Part({ Name = "SlingshotSign", Size = Vector3.one, Transparency = 1, CanCollide = false, Position = WorldLayout.SlingshotPedestal(4) + Vector3.new(0, 22, 0), Parent = oShop })
    Label(oSlingSign, "SLINGSHOTS", 36, Color3.fromHex("3DDC4E"), Vector3.zero)
    local oBaitSign = Part({ Name = "BaitSign", Size = Vector3.one, Transparency = 1, CanCollide = false, Position = WorldLayout.BaitPedestal(3.5) + Vector3.new(0, 22, 0), Parent = oShop })
    Label(oBaitSign, "BAIT", 36, Color3.fromHex("FFA62B"), Vector3.zero)
end

local mWorldBuilder = Module()

function mWorldBuilder.PreloadAsync(self)
    -- Real Blender assets first, so PlaceProp uses them instead of TEMP stand-ins.
    local nStart = os.clock()
    require(script.Parent.AssetLoader).LoadAll(6)
    print(string.format("[WorldBuilder] assets ready in %.1fs", os.clock() - nStart))
    local oExisting = Workspace:FindFirstChild("World")
    if oExisting then
        oExisting:Destroy()
    end
    oWorld = Instance.new("Folder")
    oWorld.Name = "World"
    Workspace.Terrain:Clear()
    ApplyTerrainColours()
    BuildRim()
    BuildCanyon()
    BuildPlots()
    BuildTraining()
    BuildPedestals()
    oWorld.Parent = Workspace
    -- Remove Studio's default baseplate/spawn so players only spawn on plots.
    for _, sName in { "Baseplate", "SpawnLocation" } do
        local o = Workspace:FindFirstChild(sName)
        if o then o:Destroy() end
    end
end

function mWorldBuilder.GetPlotModel(self, iPlot: number): Model?
    local oPlots = oWorld and oWorld:FindFirstChild("Plots")
    return oPlots and oPlots:FindFirstChild("Plot" .. iPlot) :: Model?
end

return mWorldBuilder
