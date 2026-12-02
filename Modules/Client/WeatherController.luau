--[[
    WeatherController
    -----------------
    Client-side look of the world cycle: the Stylized lighting preset for
    clear skies, plus Meteor Storm (red sky, falling meteors) and Ice Age
    (cyan haze, snow). Purely cosmetic: reads Workspace.Weather.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Module = require(ReplicatedStorage.Shared.Module)
local CanyonMath = require(ReplicatedStorage.Shared.CanyonMath)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)
local SoundController = require(ReplicatedStorage.ClientModules.SoundController)
local nLastMeteorSound = 0

local PRESETS = {
    Clear = {
        Lighting = { ClockTime = 14.2, Brightness = 2.6, OutdoorAmbient = Color3.fromRGB(150, 140, 130), Ambient = Color3.fromRGB(90, 90, 100) },
        Atmosphere = { Density = 0.28, Haze = 1.2, Color = Color3.fromRGB(199, 225, 255), Decay = Color3.fromRGB(120, 170, 220), Glare = 0.2 },
        Color = { Saturation = 0.18, Contrast = 0.06, TintColor = Color3.fromRGB(255, 250, 240), Brightness = 0.02 },
    },
    MeteorStorm = {
        Lighting = { ClockTime = 17.6, Brightness = 2.0, OutdoorAmbient = Color3.fromRGB(150, 80, 60), Ambient = Color3.fromRGB(90, 50, 40) },
        Atmosphere = { Density = 0.38, Haze = 2.2, Color = Color3.fromRGB(255, 140, 100), Decay = Color3.fromRGB(120, 30, 20), Glare = 0.6 },
        Color = { Saturation = 0.25, Contrast = 0.12, TintColor = Color3.fromRGB(255, 205, 180), Brightness = 0 },
    },
    IceAge = {
        Lighting = { ClockTime = 12.5, Brightness = 2.4, OutdoorAmbient = Color3.fromRGB(150, 180, 210), Ambient = Color3.fromRGB(110, 130, 160) },
        Atmosphere = { Density = 0.45, Haze = 2.6, Color = Color3.fromRGB(220, 240, 255), Decay = Color3.fromRGB(170, 210, 240), Glare = 0.1 },
        Color = { Saturation = -0.05, Contrast = 0.04, TintColor = Color3.fromRGB(225, 240, 255), Brightness = 0.04 },
    },
}

-- Area moods: overrides blended over the weather preset by where the camera is in the canyon, so each
-- area has its own sky (Volcano ash-orange, Crystal Caves dusky purple, Swamp misty green...). Missing
-- fields fall back to the weather. Clouds = { Color, Cover }.
local MOODS: { [string]: any } = {
    Swamp = { Atmosphere = { Color = Color3.fromHex("CFE3B4"), Decay = Color3.fromHex("7A9A5A"), Density = 0.36, Haze = 2.0 },
        Color = { TintColor = Color3.fromHex("F2FFE6") }, Clouds = { Color3.fromHex("DCE8CF"), 0.65 } },
    TarPits = { Atmosphere = { Color = Color3.fromHex("EAD6B6"), Decay = Color3.fromHex("A07850"), Density = 0.33, Haze = 1.8 },
        Color = { TintColor = Color3.fromHex("FFF1DE") } },
    Badlands = { Atmosphere = { Color = Color3.fromHex("FFE2B4"), Decay = Color3.fromHex("E09A5A"), Density = 0.3, Haze = 1.6 },
        Color = { TintColor = Color3.fromHex("FFF0D6"), Saturation = 0.24 }, Clouds = { Color3.fromHex("FFF4E2"), 0.35 } },
    CoralCoast = { Atmosphere = { Color = Color3.fromHex("C8F0FF"), Decay = Color3.fromHex("60C8E0"), Density = 0.26, Haze = 1.0 },
        Color = { TintColor = Color3.fromHex("F2FFFF"), Saturation = 0.22 }, Clouds = { Color3.fromHex("FFFFFF"), 0.4 } },
    IceAge = { Lighting = { OutdoorAmbient = Color3.fromHex("98B4D2"), Ambient = Color3.fromHex("6E82A0") },
        Atmosphere = { Color = Color3.fromHex("E2F2FF"), Decay = Color3.fromHex("A8D8F0"), Density = 0.4, Haze = 2.2 },
        Color = { TintColor = Color3.fromHex("E8F4FF"), Saturation = 0.05 } },
    Redwood = { Lighting = { Brightness = 2.3 }, Atmosphere = { Color = Color3.fromHex("BCD9AA"), Decay = Color3.fromHex("4A7A4A"), Density = 0.38, Haze = 2.0 },
        Color = { TintColor = Color3.fromHex("F0FFEE") } },
    CrystalCaves = { Lighting = { Brightness = 1.7, OutdoorAmbient = Color3.fromHex("8A6AC8"), Ambient = Color3.fromHex("6A50A0") },
        Atmosphere = { Color = Color3.fromHex("C9AAFF"), Decay = Color3.fromHex("6A3AB8"), Density = 0.42, Haze = 2.4, Glare = 0.3 },
        Color = { TintColor = Color3.fromHex("ECDDFF"), Saturation = 0.24 }, Clouds = { Color3.fromHex("B89AF0"), 0.7 } },
    Volcano = { Lighting = { Brightness = 1.9, OutdoorAmbient = Color3.fromHex("B07050"), Ambient = Color3.fromHex("70402E") },
        Atmosphere = { Color = Color3.fromHex("FFB585"), Decay = Color3.fromHex("8A2A10"), Density = 0.45, Haze = 2.6, Glare = 0.4 },
        Color = { TintColor = Color3.fromHex("FFE2CC") }, Clouds = { Color3.fromHex("7A6A68"), 0.75 } },
    SkyIslands = { Atmosphere = { Color = Color3.fromHex("EAF6FF"), Decay = Color3.fromHex("B0D8FF"), Density = 0.22, Haze = 0.8 },
        Color = { TintColor = Color3.fromHex("FFFFFF"), Brightness = 0.04 }, Clouds = { Color3.fromHex("FFFFFF"), 0.45 } },
}
local CLEAR_CLOUDS = { Color3.fromRGB(255, 255, 255), 0.55 }

local oAtmosphere: Atmosphere
local oColor: ColorCorrectionEffect
local oClouds: Clouds?
local oSnow: ParticleEmitter
local sCurrent = ""
local bMeteors = false

-- Blends the weather preset with the camera's area mood (eased across the area borders) and moves the
-- live lighting toward it. Weather events keep most of their look: an area only adds 30% on top.
local function Lerp(a: any, b: any, t: number): any
    if typeof(a) == "Color3" then return a:Lerp(b, t) end
    return a + (b - a) * t
end

local function AreaWeights(nZ: number): (string?, string?, number)
    local nStuds = CanyonMath.CanyonStartZ - nZ
    if nStuds < -40 then return nil, nil, 0 end -- on the rim: plain weather
    local nLen = CanyonMath.BiomeLength
    local tBiomes = DinoConfig.Biomes
    local i = math.clamp(math.floor(nStuds / nLen) + 1, 1, #tBiomes)
    local nFrac = math.clamp((nStuds - (i - 1) * nLen) / nLen, 0, 1)
    local sA = tBiomes[i].Id
    local sB = if i < #tBiomes then tBiomes[i + 1].Id else sA
    -- ease into the next area over the last 25% of this one
    local t = math.clamp((nFrac - 0.75) / 0.25, 0, 1)
    return sA, sB, t * t * (3 - 2 * t)
end

local function MoodValue(sArea: string?, sGroup: string, sKey: string, vBase: any): any
    local tMood = sArea and MOODS[sArea]
    local tGroup = tMood and tMood[sGroup]
    local v = tGroup and tGroup[sKey]
    if v == nil then return vBase end
    return v
end

local function Blend(nDt: number)
    local oCamera = Workspace.CurrentCamera
    if not oCamera or not oAtmosphere then return end
    local tWeather = PRESETS[sCurrent] or PRESETS.Clear
    local sA, sB, t = AreaWeights(oCamera.CFrame.Position.Z)
    local nMoodWeight = if sCurrent == "Clear" or sCurrent == "" then 1 else 0.3
    local k = 1 - math.exp(-nDt * 1.6) -- ~1.5 s to settle
    local tTargets = { { Lighting, "Lighting" }, { oAtmosphere, "Atmosphere" }, { oColor, "Color" } }
    for _, p in tTargets do
        local oInst, sGroup = p[1], p[2]
        for sKey, vBase in tWeather[sGroup] do
            if sKey ~= "ClockTime" then
                local vArea = Lerp(MoodValue(sA, sGroup, sKey, vBase), MoodValue(sB, sGroup, sKey, vBase), t)
                local vTarget = Lerp(vBase, vArea, nMoodWeight)
                oInst[sKey] = Lerp(oInst[sKey], vTarget, k)
            end
        end
    end
    if oClouds then
        local tA = (sA and MOODS[sA] and MOODS[sA].Clouds) or CLEAR_CLOUDS
        local tB = (sB and MOODS[sB] and MOODS[sB].Clouds) or CLEAR_CLOUDS
        local cTarget = CLEAR_CLOUDS[1]:Lerp(tA[1]:Lerp(tB[1], t), nMoodWeight)
        local nCover = CLEAR_CLOUDS[2] + ((tA[2] + (tB[2] - tA[2]) * t) - CLEAR_CLOUDS[2]) * nMoodWeight
        oClouds.Color = oClouds.Color:Lerp(cTarget, k)
        oClouds.Cover = oClouds.Cover + (nCover - oClouds.Cover) * k
    end
end

local function Ensure(sClass: string, sName: string): Instance
    local o = Lighting:FindFirstChild(sName)
    if not o then
        o = Instance.new(sClass)
        o.Name = sName
        o.Parent = Lighting
    end
    return o
end

local function Apply(sWeather: string)
    if sWeather == sCurrent then return end
    sCurrent = sWeather
    local t = PRESETS[sWeather] or PRESETS.Clear
    -- ClockTime tweens here; everything else is blended every frame with the area mood (Blend).
    TweenService:Create(Lighting, TweenInfo.new(3, Enum.EasingStyle.Sine), { ClockTime = t.Lighting.ClockTime }):Play()
    oSnow.Enabled = sWeather == "IceAge"
    bMeteors = sWeather == "MeteorStorm"
end

local function Meteor()
    local oCamera = Workspace.CurrentCamera
    local vBase = oCamera.CFrame.Position
    local vTarget = Vector3.new(math.random(-170, 170), CanyonMath.FloorY, vBase.Z - math.random(80, 600))
    local vStart = vTarget + Vector3.new(math.random(-60, 60), 260, 140)
    local oRock = Instance.new("Part")
    oRock.Shape = Enum.PartType.Ball
    oRock.Size = Vector3.one * math.random(4, 8)
    oRock.Material = Enum.Material.Neon
    oRock.Color = Color3.fromHex("FF6A1A")
    oRock.Anchored = true
    oRock.CanCollide = false
    oRock.CanQuery = false
    oRock.Position = vStart
    local a0 = Instance.new("Attachment", oRock)
    a0.Position = Vector3.new(0, 1, 0)
    local a1 = Instance.new("Attachment", oRock)
    a1.Position = Vector3.new(0, -1, 0)
    local oTrail = Instance.new("Trail")
    oTrail.Attachment0, oTrail.Attachment1 = a0, a1
    oTrail.Color = ColorSequence.new(Color3.fromHex("FFC531"), Color3.fromHex("FF4D1A"))
    oTrail.Lifetime = 0.5
    oTrail.LightEmission = 1
    oTrail.WidthScale = NumberSequence.new(3, 0)
    oTrail.Parent = oRock
    oRock.Parent = Workspace
    local oTween = TweenService:Create(oRock, TweenInfo.new(1.4, Enum.EasingStyle.Linear), { Position = vTarget })
    oTween:Play()
    -- whoosh-and-boom for about one meteor in four (a 2 s sound every 0.35 s would be a wall of noise)
    local nNow = os.clock()
    if nNow - nLastMeteorSound > 1.3 then
        nLastMeteorSound = nNow
        SoundController:Play("Meteor", 0.9 + math.random() * 0.25)
    end
    oTween.Completed:Once(function()
        oRock.Transparency = 1
        local oFlash = Instance.new("PointLight", oRock)
        oFlash.Color = Color3.fromHex("FF6A1A")
        oFlash.Range = 40
        oFlash.Brightness = 6
        task.delay(0.4, function() oRock:Destroy() end)
    end)
end

local mWeather = Module()

function mWeather.PreloadAsync(self)
    oAtmosphere = Ensure("Atmosphere", "SFD_Atmosphere") :: Atmosphere
    oColor = Ensure("ColorCorrectionEffect", "SFD_Color") :: ColorCorrectionEffect
    local oBloom = Ensure("BloomEffect", "SFD_Bloom") :: BloomEffect
    oBloom.Intensity = 0.6
    oBloom.Size = 28
    oBloom.Threshold = 1.6
    local oSunRays = Ensure("SunRaysEffect", "SFD_SunRays") :: SunRaysEffect
    oSunRays.Intensity = 0.06
    Lighting.EnvironmentDiffuseScale = 0.6
    Lighting.EnvironmentSpecularScale = 0.4
    Lighting.ShadowSoftness = 0.6
    Lighting.GlobalShadows = true
    -- Dynamic clouds for a fuller stylised sky.
    local oTerrain = Workspace:FindFirstChildOfClass("Terrain")
    if oTerrain then
        oClouds = oTerrain:FindFirstChildOfClass("Clouds")
        if not oClouds then
            local o = Instance.new("Clouds")
            o.Cover = 0.55
            o.Density = 0.6
            o.Color = Color3.fromRGB(255, 255, 255)
            o.Parent = oTerrain
            oClouds = o
        end
    end

    -- Snow follows the camera.
    local oSnowAnchor = Instance.new("Part")
    oSnowAnchor.Name = "SFD_SnowAnchor"
    oSnowAnchor.Anchored = true
    oSnowAnchor.CanCollide = false
    oSnowAnchor.CanQuery = false
    oSnowAnchor.Transparency = 1
    oSnowAnchor.Size = Vector3.new(160, 1, 160)
    oSnowAnchor.Parent = Workspace
    oSnow = Instance.new("ParticleEmitter")
    oSnow.Texture = "rbxasset://textures/particles/sparkles_main.dds"
    oSnow.Color = ColorSequence.new(Color3.new(1, 1, 1))
    oSnow.Size = NumberSequence.new(0.5)
    oSnow.Rate = 160
    oSnow.Lifetime = NumberRange.new(5, 7)
    oSnow.Speed = NumberRange.new(8, 12)
    oSnow.EmissionDirection = Enum.NormalId.Bottom
    oSnow.Enabled = false
    oSnow.Parent = oSnowAnchor
    RunService.RenderStepped:Connect(function(nDt)
        local oCamera = Workspace.CurrentCamera
        if oCamera then
            oSnowAnchor.Position = oCamera.CFrame.Position + Vector3.new(0, 50, -30)
        end
        Blend(nDt)
    end)
end

function mWeather.StartAsync(self)
    Apply(Workspace:GetAttribute("Weather") or "Clear")
    Workspace:GetAttributeChangedSignal("Weather"):Connect(function()
        Apply(Workspace:GetAttribute("Weather") or "Clear")
    end)
    while true do
        task.wait(0.35)
        if bMeteors then
            Meteor()
        end
    end
end

return mWeather
