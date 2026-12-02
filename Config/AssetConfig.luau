--!strict
--[[
    AssetConfig
    -----------
    Roblox asset ids for content made in the Blender / ElevenLabs pipeline
    (uploaded with Assets/Blender/scripts/upload_asset.sh, owned by the
    game's group). AssetLoader (server) loads the models into
    ReplicatedStorage.Assets at startup; anything missing falls back to the
    TEMP_ stand-ins.
]]

return {
    -- Dinosaur models: MeshParts named Body / Belly / Accent / EyeWhite / Pupil / Leg*, facing -Z.
    -- v7+: moving pieces are "<Region>_Head", "_Jaw" or "_Tail", pivoting on hidden "Joint_<Group>" markers.
    Dinos = {
        Compy = 96234437890341, -- voxel v2
        Velociraptor = 77063292148586, -- voxel v2
        Parasaurolophus = 80805923935412, -- voxel v2
        Dilophosaurus = 93766520788173, -- voxel v2
        Baryonyx = 103830847288756, -- voxel v2
        Spinosaurus = 124799075696187, -- voxel v2
        Pachycephalosaurus = 71776075702636, -- voxel v2
        Ankylosaurus = 138034052417394, -- voxel v2
        Triceratops = 78155248920974, -- voxel v2
        Cryolophosaurus = 76659297143653, -- voxel v2
        Therizinosaurus = 100338644385809, -- voxel v2
        Brachiosaurus = 95179265663245, -- voxel v2
        Carnotaurus = 76547229472953, -- voxel v2
        Giganotosaurus = 91336996909130, -- voxel v2
        TRex = 116878324060833, -- voxel v2
        Protoceratops = 98108274077330, -- voxel v2
        Gallimimus = 82737937465345, -- voxel v2
        Stegosaurus = 135715261207010, -- voxel v2
        Iguanodon = 74542824314924, -- voxel v2
        Corythosaurus = 89829234164064, -- voxel v2
        Ouranosaurus = 129232546838349, -- voxel v2
        Allosaurus = 82480190047095, -- voxel v2
        Styracosaurus = 105357706119577, -- voxel v2
        Diplodocus = 125160752194999, -- voxel v2
        Microraptor = 91245584408806, -- voxel v2
        Kentrosaurus = 94229733273955, -- voxel v2
        Amargasaurus = 93119218701296, -- voxel v2
        Pteranodon = 86635263876381, -- voxel v2
        Archaeopteryx = 111878875579015, -- voxel v2
        Quetzalcoatlus = 96993286631557, -- voxel v2
    },

    -- World props (Model assets), keyed by the names WorldBuilder.PlaceProp asks for.
    World = {
        JungleTree = 112949119821755, -- voxel
        SwampTree = 134604883962969, -- voxel
        Rock = 74591807309252, -- voxel
        TarRock = 81659238307095, -- voxel
        IceBlock = 126016391845061, -- voxel
        LavaRock = 125190244599505, -- voxel
        Volcano = 97950376993524, -- voxel fine
        GeyserVent = 139836445227407, -- voxel
        Cactus = 118801572514950, -- voxel
        Mesa = 79983119954604, -- voxel
        PalmTree = 84608584416701, -- voxel
        Coral = 93234385223415, -- voxel
        Redwood = 98797029961563, -- voxel
        CrystalCluster = 71057144822300, -- voxel
        SkyIsland = 125830469365855, -- voxel fine
        Cloud = 116037924141106, -- voxel
        VolcanoBig = 74088062734683, -- voxel fine
        LaunchSlingshot = 111335399092205,
        SlingshotItem = 133661315809449,
        Bait_Berries = 139213804648851,
        Bait_Fish = 100215674017841,
        Bait_Steak = 93890753615551,
        Bait_GoldenEgg = 139274410998847,
        Bait_AmberMosquito = 104951567041903,
        Bait_MeteorMeat = 128989995866679,
        CliffWall = 138097440252146,
        FenceSegment = 95809446148213, -- voxel
        Signpost = 110877687026575, -- voxel
        TrainingPad = 110135813692547,
        GrassClump = 118426389882241, -- voxel
        Bones = 88012162364424, -- voxel
        Crystal = 102193746901687, -- voxel
    },

    -- Ambient wildlife (Config/CritterConfig.luau), plush models from Assets/Blender/scripts/critters.py.
    Critters = {
        Mammoth = 101259185639747, -- voxel
        SabreTooth = 76816866310494, -- voxel
        SeaTurtle = 74207639317673, -- voxel
        Dragonfly = 115777206114466, -- voxel
    },

    -- Images (rbxassetid) for UI icons / portraits.
    Images = {
        -- Dino portraits (reveal card, Index): plush studio renders (plush.py render_plush_portrait)
        Compy = 132772437395185, -- voxel v2
        Velociraptor = 78263559482891, -- voxel v2
        Parasaurolophus = 122931634283797, -- voxel v2
        Dilophosaurus = 89288417241726, -- voxel v2
        Baryonyx = 102287119935809, -- voxel v2
        Spinosaurus = 114363663854094, -- voxel v2
        Pachycephalosaurus = 86979820352875, -- voxel v2
        Ankylosaurus = 85392844686127, -- voxel v2
        Triceratops = 136027713232336, -- voxel v2
        Cryolophosaurus = 131927104105199, -- voxel v2
        Therizinosaurus = 106170287849900, -- voxel v2
        Brachiosaurus = 84759724996622, -- voxel v2
        Carnotaurus = 120022081496340, -- voxel v2
        Giganotosaurus = 105236433709611, -- voxel v2
        TRex = 102002877471331, -- voxel v2
        Protoceratops = 107498631171201, -- voxel v2
        Gallimimus = 91916548782157, -- voxel v2
        Stegosaurus = 91321875892558, -- voxel v2
        Iguanodon = 97992705195949, -- voxel v2
        Corythosaurus = 96490860326549, -- voxel v2
        Ouranosaurus = 113571605540215, -- voxel v2
        Allosaurus = 127824719894435, -- voxel v2
        Styracosaurus = 81263007347389, -- voxel v2
        Diplodocus = 99124388707184, -- voxel v2
        Microraptor = 139073407808821, -- voxel v2
        Kentrosaurus = 100961544624825, -- voxel v2
        Amargasaurus = 90444743597421, -- voxel v2
        Pteranodon = 93629849498196, -- voxel v2
        Archaeopteryx = 78528411869292, -- voxel v2
        Quetzalcoatlus = 98260965034129, -- voxel v2
        -- Shop items
        SlingshotItem = 99032474657018,
        Bait_Berries = 96598653687184,
        Bait_Fish = 84706401426083,
        Bait_Steak = 122289660973681,
        Bait_GoldenEgg = 140339826667206,
        Bait_AmberMosquito = 81487227930950,
        Bait_MeteorMeat = 97852309002124,
        -- HUD / pass / product icons (outlined toon renders, Assets/Blender/scripts/icons.py)
        Icon_Bag = 128006754112758,
        Icon_Book = 108826882497453,
        Icon_Cash = 84102090721361,
        Icon_Crown = 85550489389171,
        Icon_Speed = 82566878336372,
        Icon_DoubleCash = 82260075122915,
        Icon_DoublePower = 110062923382559,
        Icon_Gear = 96674620702454,
        Icon_Gift = 96613586098184,
        Icon_Meteor = 126913879394980,
        Icon_Muscle = 102679189623491,
        Icon_Potion = 110536541498183,
        Icon_Power = 70713605133785,
        Icon_Star = 111021003107050,
        Icon_Target = 82230488634213,
        Icon_Vault = 135875098785893,
        Icon_Wrench = 139649092164224,
        -- Shop: one slingshot per tier (ShopConfig.Slingshots Id) and the park-slots tab
        Sling_Twig = 133911825178042,
        Sling_Bamboo = 122397234807451,
        Sling_Bone = 93186687518247,
        Sling_TarRubber = 106533721339327,
        Sling_MammothTusk = 104883648884293,
        Sling_Obsidian = 129839138715805,
        Sling_Meteorite = 114117888526333,
        Sling_Crystal = 108676606921566,
        Sling_Celestial = 109375242842889,
        Icon_Park = 107898141125354,
    },

    -- Sounds (rbxassetid) keyed by SoundController names.
    Sounds = {
        Launch = 86400273776083,
        Charge = 74016606023909,
        Bounce = 105105157209278,
        Perfect = 83842964434961,
        Impact = 96690035989640,
        Reveal = 99556875150161,
        Coin = 123599546494514,
        Click = 128874029466854,
        Error = 100156454441026,
        Event = 75349777382519,
        Ambience = 109438410222145, -- looping jungle soundscape (ElevenLabs)
        Fanfare = 116569728192023, -- celebration (Epic/Mythic catches)
        Roar = 117194036391090, -- Mythic catch roar
    },
}
