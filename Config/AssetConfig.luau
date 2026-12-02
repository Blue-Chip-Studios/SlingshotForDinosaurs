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
        Compy = 87936352292289, -- voxel
        Velociraptor = 133328769908238, -- voxel
        Parasaurolophus = 86131298043492, -- voxel
        Dilophosaurus = 81045035477790, -- voxel
        Baryonyx = 134643004231679, -- voxel
        Spinosaurus = 125464104095034, -- voxel
        Pachycephalosaurus = 75504506328180, -- voxel
        Ankylosaurus = 131726444890095, -- voxel
        Triceratops = 71751712681797, -- voxel
        Cryolophosaurus = 136995371656494, -- voxel
        Therizinosaurus = 100310729376251, -- voxel
        Brachiosaurus = 99282457891534, -- voxel
        Carnotaurus = 106020262292324, -- voxel
        Giganotosaurus = 89070966850001, -- voxel
        TRex = 98499401278791, -- voxel
        Protoceratops = 96639890374363, -- voxel
        Gallimimus = 101607572377686, -- voxel
        Stegosaurus = 84185661264641, -- voxel
        Iguanodon = 89183210323556, -- voxel
        Corythosaurus = 77052684544795, -- voxel
        Ouranosaurus = 106912389536220, -- voxel
        Allosaurus = 83118881176034, -- voxel
        Styracosaurus = 99552277658403, -- voxel
        Diplodocus = 78906621197316, -- voxel
        Microraptor = 136165506391964, -- voxel
        Kentrosaurus = 115669541872425, -- voxel
        Amargasaurus = 84660931623656, -- voxel
        Pteranodon = 102948690431611, -- voxel
        Archaeopteryx = 86831325524058, -- voxel
        Quetzalcoatlus = 112062683734494, -- voxel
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
        Compy = 73932891846251, -- voxel
        Velociraptor = 82222210772129, -- voxel
        Parasaurolophus = 115702299663356, -- voxel
        Dilophosaurus = 89465815350591, -- voxel
        Baryonyx = 103134284946624, -- voxel
        Spinosaurus = 85200625596922, -- voxel
        Pachycephalosaurus = 73883261888207, -- voxel
        Ankylosaurus = 121585243199298, -- voxel
        Triceratops = 81517612502943, -- voxel
        Cryolophosaurus = 120195853134900, -- voxel
        Therizinosaurus = 84048246104934, -- voxel
        Brachiosaurus = 120561555728512, -- voxel
        Carnotaurus = 133165659035678, -- voxel
        Giganotosaurus = 88169672166160, -- voxel
        TRex = 103758485715033, -- voxel
        Protoceratops = 95026550213111, -- voxel
        Gallimimus = 70717424654614, -- voxel
        Stegosaurus = 120515442933918, -- voxel
        Iguanodon = 85737934819200, -- voxel
        Corythosaurus = 73696788978843, -- voxel
        Ouranosaurus = 116230877431760, -- voxel
        Allosaurus = 131864156983481, -- voxel
        Styracosaurus = 121958096793653, -- voxel
        Diplodocus = 106126310895722, -- voxel
        Microraptor = 88392266460202, -- voxel
        Kentrosaurus = 109596147703536, -- voxel
        Amargasaurus = 104104799621534, -- voxel
        Pteranodon = 110193418599146, -- voxel
        Archaeopteryx = 101709519621592, -- voxel
        Quetzalcoatlus = 115112016692504, -- voxel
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
