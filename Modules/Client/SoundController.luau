--[[
    SoundController
    ---------------
    One place to play UI and gameplay sounds by name. Ids come from
    Config/AssetConfig.Sounds (ElevenLabs-generated, uploaded to the game's
    group). FALLBACK lists Roblox built-ins used only if a sound id is
    missing (e.g. still in moderation), so the game is never silent.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local Workspace = game:GetService("Workspace")

local Module = require(ReplicatedStorage.Shared.Module)
local AssetConfig = require(ReplicatedStorage.Config.AssetConfig)
local CanyonMath = require(ReplicatedStorage.Shared.CanyonMath)
local DinoConfig = require(ReplicatedStorage.Config.DinoConfig)

local SOUNDS = {
    Click = { Volume = 0.45 },
    Charge = { Volume = 0.4 },
    Launch = { Volume = 0.7 },
    Bounce = { Volume = 0.55 },
    Perfect = { Volume = 0.8 },
    Impact = { Volume = 0.6 },
    Reveal = { Volume = 0.7 },
    Coin = { Volume = 0.45 },
    Error = { Volume = 0.4 },
    Event = { Volume = 0.7 },
    -- dino calls (catch reveal)
    Roar = { Volume = 0.75 },
    Call_Small = { Volume = 0.7 },
    Call_Raptor = { Volume = 0.7 },
    Call_Honk = { Volume = 0.7 },
    Call_Bellow = { Volume = 0.75 },
    Call_Flyer = { Volume = 0.7 },
    -- game sounds
    Purchase = { Volume = 0.55 },
    QuestComplete = { Volume = 0.55 },
    NewIndex = { Volume = 0.55 },
    TrainTick = { Volume = 0.15 },
    Meteor = { Volume = 0.45 },
    Rebirth = { Volume = 0.7 },
}

-- Ambience per area; the rim and Jungle share the original jungle loop.
local AMBIENCE_VOLUME = 0.2
local function AmbienceKey(sBiome: string?): string
    if not sBiome or sBiome == "Jungle" then return "Ambience" end
    local sKey = "Amb_" .. sBiome
    return if AssetConfig.Sounds[sKey] then sKey else "Ambience"
end

-- Which call a species makes: small chirp, raptor screech, big roar, plant-eater honk,
-- sauropod bellow or pterosaur cry.
local RAPTORS = { Velociraptor = true, Microraptor = true, Dilophosaurus = true, Concavenator = true }
local function CallFor(sSpecies: string): string
    local t = DinoConfig.Species[sSpecies]
    if not t then return "Roar" end
    if t.Archetype == "Small" and not RAPTORS[sSpecies] then return "Call_Small" end
    if RAPTORS[sSpecies] then return "Call_Raptor" end
    if t.Archetype == "Theropod" then
        -- feathered / beaked theropods aren't roarers
        if sSpecies == "Gallimimus" or sSpecies == "Therizinosaurus" or sSpecies == "Deinocheirus" then return "Call_Honk" end
        return "Roar"
    end
    if t.Archetype == "Sauropod" then return "Call_Bellow" end
    if t.Archetype == "Flyer" then return if sSpecies == "Archaeopteryx" then "Call_Small" else "Call_Flyer" end
    return "Call_Honk" -- Ornithopod, Quadruped
end

local FALLBACK = {
    Click = "rbxasset://sounds/electronicpingshort.wav",
    Bounce = "rbxasset://sounds/action_jump.mp3",
    Impact = "rbxasset://sounds/impact_water.mp3",
    Error = "rbxasset://sounds/uuhhh.mp3",
}

local tCache: { [string]: Sound } = {}

local mSound = Module()

function mSound.PreloadAsync(self)
    for sName, t in SOUNDS do
        local iId = AssetConfig.Sounds[sName]
        local sId = if iId then "rbxassetid://" .. iId else FALLBACK[sName]
        if sId then
            local o = Instance.new("Sound")
            o.Name = sName
            o.SoundId = sId
            o.Volume = t.Volume
            o.Parent = SoundService
            tCache[sName] = o
        end
    end
end

function mSound.StartAsync(self)
    -- Looping ambience beds under the music, one per area, crossfaded by where the camera is
    -- (eased over the last 25% of each area, like WeatherController's sky moods). Loops play only
    -- while audible, so at most two run at once.
    local tLoops: { [string]: Sound } = {}
    local function Loop(sKey: string): Sound?
        if tLoops[sKey] then return tLoops[sKey] end
        local iId = AssetConfig.Sounds[sKey]
        if not iId then return nil end
        local o = Instance.new("Sound")
        o.Name = sKey
        o.SoundId = "rbxassetid://" .. iId
        o.Looped = true
        o.Volume = 0
        o.Parent = SoundService
        tLoops[sKey] = o
        return o
    end
    local tBiomes = DinoConfig.Biomes
    RunService.RenderStepped:Connect(function(nDt)
        local oCamera = Workspace.CurrentCamera
        if not oCamera then return end
        local nStuds = CanyonMath.CanyonStartZ - oCamera.CFrame.Position.Z
        local tTarget: { [string]: number } = {}
        if nStuds < 0 then
            tTarget.Ambience = 1 -- on the rim
        else
            local nLen = CanyonMath.BiomeLength
            local i = math.clamp(math.floor(nStuds / nLen) + 1, 1, #tBiomes)
            local nFrac = math.clamp((nStuds - (i - 1) * nLen) / nLen, 0, 1)
            local t = math.clamp((nFrac - 0.75) / 0.25, 0, 1)
            t = t * t * (3 - 2 * t)
            local sA = AmbienceKey(tBiomes[i].Id)
            local sB = AmbienceKey(if i < #tBiomes then tBiomes[i + 1].Id else tBiomes[i].Id)
            tTarget[sA] = (tTarget[sA] or 0) + (1 - t)
            tTarget[sB] = (tTarget[sB] or 0) + t
        end
        local k = 1 - math.exp(-nDt * 2)
        for sKey in tTarget do Loop(sKey) end
        for sKey, o in tLoops do
            local nGoal = (tTarget[sKey] or 0) * AMBIENCE_VOLUME
            o.Volume += (nGoal - o.Volume) * k
            if o.Volume > 0.003 then
                if not o.IsPlaying then o:Play() end
            elseif nGoal == 0 and o.IsPlaying then
                o:Pause()
            end
        end
    end)
end

-- ===== Continuous sounds: slingshot stretch while charging, wind while flying =====

local tHeld: { [string]: Sound } = {}
local function Held(sKey: string, bLooped: boolean): Sound?
    if tHeld[sKey] then return tHeld[sKey] end
    local iId = AssetConfig.Sounds[sKey]
    if not iId then return nil end
    local o = Instance.new("Sound")
    o.Name = sKey
    o.SoundId = "rbxassetid://" .. iId
    o.Looped = bLooped
    o.Volume = 0
    o.Parent = SoundService
    tHeld[sKey] = o
    return o
end

-- Rubber band stretch that tightens (rises in pitch) with the charge.
function mSound.StartCharge(self)
    local o = Held("ChargeStretch", false)
    if not o then return end
    o.TimePosition = 0
    o.PlaybackSpeed = 0.9
    o.Volume = 0.45
    o:Play()
end

function mSound.SetChargeLevel(self, nCharge: number)
    local o = tHeld.ChargeStretch
    if o and o.IsPlaying then
        o.PlaybackSpeed = 0.9 + 0.35 * math.clamp(nCharge, 0, 1)
    end
end

function mSound.StopCharge(self)
    local o = tHeld.ChargeStretch
    if o then o:Stop() end
end

-- Wind rushing past the bait in flight. SetWind(0..1) follows the arc (loudest mid-flight).
local iWindToken = 0
function mSound.StartWind(self)
    local o = Held("Whoosh", true)
    if not o then return end
    iWindToken += 1 -- cancels a fade-out still running from the last flight
    o.Volume = 0
    o.PlaybackSpeed = 0.9
    if not o.IsPlaying then o:Play() end
end

function mSound.SetWind(self, nIntensity: number)
    local o = tHeld.Whoosh
    if not o or not o.IsPlaying then return end
    local n = math.clamp(nIntensity, 0, 1)
    o.Volume = 0.12 + 0.3 * n
    o.PlaybackSpeed = 0.85 + 0.3 * n
end

function mSound.StopWind(self)
    local o = tHeld.Whoosh
    if not o or not o.IsPlaying then return end
    iWindToken += 1
    local iMine = iWindToken
    -- Quick fade so the landing thud reads cleanly.
    task.spawn(function()
        for _ = 1, 8 do
            if iWindToken ~= iMine then return end
            o.Volume *= 0.6
            task.wait(0.03)
        end
        if iWindToken == iMine then o:Stop() end
    end)
end

-- Plays the species' call for a caught dino, pitched by size (bigger = deeper).
function mSound.PlayCall(self, sSpecies: string, nSizeScale: number?)
    local nScale = nSizeScale or 1
    self:Play(CallFor(sSpecies), math.clamp(1.15 - (nScale - 1) * 0.3, 0.7, 1.3))
end

-- Plays a named sound; nPitch optionally overrides playback speed (e.g. roar pitch by size).
function mSound.Play(self, sName: string, nPitch: number?)
    local o = tCache[sName]
    if not o then return end
    if nPitch then
        local oClone = o:Clone()
        oClone.PlaybackSpeed = nPitch
        oClone.Parent = SoundService
        oClone:Play()
        oClone.Ended:Once(function() oClone:Destroy() end)
        return
    end
    SoundService:PlayLocalSound(o)
end

return mSound
