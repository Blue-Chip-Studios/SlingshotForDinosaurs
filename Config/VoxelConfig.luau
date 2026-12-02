--!strict
--[[
    VoxelConfig
    -----------
    The stud-voxel art direction (Assets/Blender/scripts/voxel_sculpt.py). A species listed in
    Species uses its voxel model (AssetConfig.Dinos) with these colours; every block face draws one
    stud from the tiling StudTexture (MeshPart.TextureID; mostly transparent, so the part Color
    shows through and only the bevel shadow, stud rim and highlight are drawn on top).

    Regions: Body / Belly / Accent (stripes, horns, claws, plates) / EyeWhite (eyes and teeth) /
    Pupil / Mouth (gums and tongue). Legs take the Body colour.
]]

local function c(h: string): Color3
    return Color3.fromHex(h)
end

return {
    StudTexture = "rbxassetid://107797674202048",
    -- Environment: opaque white checker-stud / plain-stud tiles, tinted with Texture.Color3.
    CheckerTexture = "rbxassetid://129302042258017",
    PlainTexture = "rbxassetid://106485088003166",
    -- World props replaced by voxel versions (Assets/Blender/scripts/voxel_sculpt.py voxelize_prop).
    Props = {
        JungleTree = true, SwampTree = true, Rock = true, TarRock = true, IceBlock = true, LavaRock = true, Cactus = true,
        Mesa = true, PalmTree = true, Coral = true, Redwood = true, CrystalCluster = true, Cloud = true, GrassClump = true,
        Bones = true, Crystal = true, GeyserVent = true,   -- (Volcano, VolcanoBig, SkyIsland: blocky but no studs; they are scaled huge)
        FenceSegment = true, Signpost = true,
        -- block-art items (Assets/Blender/scripts/voxel_items.py)
        LaunchSlingshot = true, SlingshotItem = true, Bait_Berries = true, Bait_Fish = true, Bait_Steak = true,
        Bait_GoldenEgg = true, Bait_AmberMosquito = true, Bait_MeteorMeat = true, TrainingPad = true,
    } :: { [string]: boolean },
    -- Role colours for the block-art items: { hex, glows?, transparency? }. Shared by WorldBuilder (shop
    -- stands, launch slingshot) and LaunchController (the bait you throw). Keep in step with ITEM_COLOURS
    -- in voxel_items.py.
    ItemRoles = {
        BerryRed = { "E0233F" }, BerryDark = { "9C1030" }, Shine = { "FFFFFF" }, Leaf = { "3DCB3A" }, Stem = { "6B4423" },
        FishBlue = { "2F8FE8" }, FishBelly = { "EAF7FF" }, FishFin = { "FF8A2A" }, Eye = { "FFFFFF" }, Pupil = { "141018" },
        Meat = { "D8343C" }, Fat = { "FFD9C9" }, Bone = { "F6F1E4" },
        EggGold = { "FFC531" }, EggShine = { "FFF3A6" }, EggCrack = { "FFFFFF" },
        Amber = { "FF9A1A", false, 0.35 }, AmberDark = { "D06A06", false, 0.25 }, Bug = { "2A1E18" }, BugWing = { "F2F6FF" },
        Crust = { "3A2A50" }, MeteorGlow = { "B05CFF", true },
        WoodDark = { "8A5528" },
    } :: { [string]: { any } },
    Critters = { Mammoth = true, SabreTooth = true, SeaTurtle = true, Dragonfly = true } :: { [string]: boolean },

    Species = {
        Compy = { Body = c("F7D44A"), Belly = c("FFF6D0"), Accent = c("E0722A") }, -- yellow: green vanished on the jungle floor
        Velociraptor = { Body = c("8E5BD9"), Belly = c("F1E6FF"), Accent = c("2E1A4D") },
        Parasaurolophus = { Body = c("3FB8B0"), Belly = c("EAF7EE"), Accent = c("E8542F") },
        Dilophosaurus = { Body = c("A9C93E"), Belly = c("F5F1C4"), Accent = c("E64A8B") },
        Baryonyx = { Body = c("4E8F6A"), Belly = c("E8E3C4"), Accent = c("214A32") },
        Spinosaurus = { Body = c("3F7FA0"), Belly = c("DDEBE3"), Accent = c("F0A030") },
        Pachycephalosaurus = { Body = c("B87A48"), Belly = c("F2DCBF"), Accent = c("5C3A22") },
        Ankylosaurus = { Body = c("8A6E4A"), Belly = c("E8D9B5"), Accent = c("3E2E1E") },
        Triceratops = { Body = c("5E8FD0"), Belly = c("E6EEF8"), Accent = c("F5C542") },
        Protoceratops = { Body = c("E0A060"), Belly = c("F9E8CE"), Accent = c("E8542F") },
        Gallimimus = { Body = c("F0C24E"), Belly = c("FFF6D8"), Accent = c("C0611C") },
        Stegosaurus = { Body = c("7FB04E"), Belly = c("EDF3D2"), Accent = c("E8633A") },
        Iguanodon = { Body = c("5AA6D2"), Belly = c("E8F5FB"), Accent = c("F2D65E") },
        Corythosaurus = { Body = c("F2826A"), Belly = c("FFEADF"), Accent = c("2FBFB2") },
        Ouranosaurus = { Body = c("2EBBA6"), Belly = c("E2FAF5"), Accent = c("FF6FB0") },
        Cryolophosaurus = { Body = c("E8F0F8"), Belly = c("FFFFFF"), Accent = c("2F86E0") },
        Therizinosaurus = { Body = c("D9A45F"), Belly = c("FFF0D9"), Accent = c("8C4F2B") },
        Brachiosaurus = { Body = c("5EB4E0"), Belly = c("EEF8FC"), Accent = c("2D6A8C") },
        Allosaurus = { Body = c("B0562C"), Belly = c("F4DCC6"), Accent = c("3B2414") },
        Styracosaurus = { Body = c("6E9A3A"), Belly = c("EAF1D4"), Accent = c("D94A2B") },
        Diplodocus = { Body = c("E3A35C"), Belly = c("FCEED6"), Accent = c("7B4FA8") },
        Microraptor = { Body = c("3A3F80"), Belly = c("BCC6FF"), Accent = c("45E0FF") },
        Kentrosaurus = { Body = c("7A5CC9"), Belly = c("E8E0FF"), Accent = c("FF5ED1") },
        Amargasaurus = { Body = c("44AAA2"), Belly = c("DDF5F2"), Accent = c("C27BFF") },
        Carnotaurus = { Body = c("C2402C"), Belly = c("F4CCAA"), Accent = c("2A1A16") },
        Giganotosaurus = { Body = c("6E5C50"), Belly = c("E4CCB0"), Accent = c("FF6A1A") },
        TRex = { Body = c("C97A36"), Belly = c("F8E7BF"), Accent = c("5A3216") },
        Pteranodon = { Body = c("F2A65A"), Belly = c("FFF2E2"), Accent = c("D94F70") },
        Archaeopteryx = { Body = c("3FA0E0"), Belly = c("F4FAFF"), Accent = c("F5C542") },
        Quetzalcoatlus = { Body = c("EAE4D2"), Belly = c("FFFFFF"), Accent = c("E0503A") },
        -- secret Mythic dinos
        Dracorex = { Body = c("2ED47A"), Belly = c("F0FFF4"), Accent = c("FFD23F") },
        Concavenator = { Body = c("1FA3A3"), Belly = c("E6FFF9"), Accent = c("FF4FA3") },
        Kosmoceratops = { Body = c("3A5BFF"), Belly = c("E8EEFF"), Accent = c("FFC531") },
        Deinocheirus = { Body = c("D9364A"), Belly = c("FFE6E0"), Accent = c("FFD23F") },
        Tsintaosaurus = { Body = c("F2E8FF"), Belly = c("FFFFFF"), Accent = c("FF6FD8") },
        Yutyrannus = { Body = c("E6F2FF"), Belly = c("FFFFFF"), Accent = c("2FB8FF") },
        Mamenchisaurus = { Body = c("8E4AD8"), Belly = c("F2E6FF"), Accent = c("FFB13B") },
        Regaliceratops = { Body = c("C27BFF"), Belly = c("F4EAFF"), Accent = c("3FE0FF") },
        Ceratosaurus = { Body = c("2E2638"), Belly = c("6A5A78"), Accent = c("FF6A1A") },
        Hatzegopteryx = { Body = c("FFC531"), Belly = c("FFF4CC"), Accent = c("7A3EFF") },
    } :: { [string]: { [string]: Color3 } },
}
