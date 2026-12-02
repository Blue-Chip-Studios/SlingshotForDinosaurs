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
        Compy = 84548875708023, -- toy
        Velociraptor = 105605808841260, -- toy
        Parasaurolophus = 87234283741022, -- toy
        Dilophosaurus = 109484850371968, -- toy
        Baryonyx = 136318966765229, -- toy
        Spinosaurus = 78722391529739, -- toy
        Pachycephalosaurus = 88907848157450, -- toy
        Ankylosaurus = 89717945922324, -- toy
        Triceratops = 88368849935995, -- toy
        Cryolophosaurus = 76646991917163, -- toy
        Therizinosaurus = 124137248030774, -- toy
        Brachiosaurus = 71953641357742, -- toy
        Carnotaurus = 123960741127259, -- toy
        Giganotosaurus = 102949479325350, -- toy
        TRex = 87491904738213, -- toy
        Protoceratops = 137057777873999, -- toy
        Gallimimus = 125216648713219, -- toy
        Stegosaurus = 133880515369303, -- toy
        Iguanodon = 132901203302663, -- toy
        Corythosaurus = 134447626352518, -- toy
        Ouranosaurus = 71338145148026, -- toy
        Allosaurus = 91901985484194, -- toy
        Styracosaurus = 131431253977519, -- toy
        Diplodocus = 71527648257639, -- toy
        Microraptor = 90549461510083, -- toy
        Kentrosaurus = 96771837471771, -- toy
        Amargasaurus = 102297112958643, -- toy
        Pteranodon = 118735102882150, -- toy
        Archaeopteryx = 82344765061520, -- toy
        Quetzalcoatlus = 76609856691646, -- toy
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
        Compy = 95011140913660, -- toy
        Velociraptor = 116712514397216, -- toy
        Parasaurolophus = 76357368534026, -- toy
        Dilophosaurus = 93037607365675, -- toy
        Baryonyx = 101363983415165, -- toy
        Spinosaurus = 108307707151950, -- toy
        Pachycephalosaurus = 97681673896685, -- toy
        Ankylosaurus = 139243333835775, -- toy
        Triceratops = 94986656061924, -- toy
        Cryolophosaurus = 140163747260990, -- toy
        Therizinosaurus = 81595369589068, -- toy
        Brachiosaurus = 133950471153996, -- toy
        Carnotaurus = 76673151937237, -- toy
        Giganotosaurus = 97045409304753, -- toy
        TRex = 91403679192088, -- toy
        Protoceratops = 81204366698556, -- toy
        Gallimimus = 109977401644395, -- toy
        Stegosaurus = 83853176350047, -- toy
        Iguanodon = 79088563346050, -- toy
        Corythosaurus = 87149034091931, -- toy
        Ouranosaurus = 126700379059760, -- toy
        Allosaurus = 127893131814654, -- toy
        Styracosaurus = 117005263008937, -- toy
        Diplodocus = 78211178309833, -- toy
        Microraptor = 136604502210624, -- toy
        Kentrosaurus = 129604274078352, -- toy
        Amargasaurus = 138888193768446, -- toy
        Pteranodon = 134422493872560, -- toy
        Archaeopteryx = 140244848344352, -- toy
        Quetzalcoatlus = 97025405629045, -- toy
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
