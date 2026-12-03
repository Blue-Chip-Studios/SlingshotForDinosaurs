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
        Compy = 81372307818577, -- toy
        Velociraptor = 130128586643033, -- toy
        Parasaurolophus = 114095217017407, -- toy
        Dilophosaurus = 79805175861642, -- toy
        Baryonyx = 79758903894287, -- toy
        Spinosaurus = 138901043193258, -- toy
        Pachycephalosaurus = 87040061604402, -- toy
        Ankylosaurus = 133773513151440, -- toy
        Triceratops = 120091419654727, -- toy
        Cryolophosaurus = 94154710751908, -- toy
        Therizinosaurus = 79052607520951, -- toy
        Brachiosaurus = 105131160474484, -- toy
        Carnotaurus = 92362170503573, -- toy
        Giganotosaurus = 88221439036336, -- toy
        TRex = 98101991355266, -- toy
        Protoceratops = 90641637510374, -- toy
        Gallimimus = 135363520039326, -- toy
        Stegosaurus = 103560836939252, -- toy
        Iguanodon = 73450425084727, -- toy
        Corythosaurus = 94861688457943, -- toy
        Ouranosaurus = 137658666542940, -- toy
        Allosaurus = 90537755310596, -- toy
        Styracosaurus = 119908709336740, -- toy
        Diplodocus = 72872240548642, -- toy
        Microraptor = 99567229026663, -- toy
        Kentrosaurus = 111588459454550, -- toy
        Amargasaurus = 105691232374899, -- toy
        Pteranodon = 96640752168594, -- toy
        Archaeopteryx = 137952909058389, -- toy
        Quetzalcoatlus = 97407428330254, -- toy
        -- secret Mythic dinos (one per area)
        Dracorex = 86021215397968, -- toy
        Concavenator = 137825424563034, -- toy
        Kosmoceratops = 124675894400444, -- toy
        Deinocheirus = 133551037119039, -- toy
        Tsintaosaurus = 127228595140537, -- toy
        Yutyrannus = 117323890213616, -- toy
        Mamenchisaurus = 135007159849727, -- toy
        Regaliceratops = 89298654970134, -- toy
        Ceratosaurus = 125996997004895, -- toy
        Hatzegopteryx = 117155355318841, -- toy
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
        LaunchSlingshot = 94305593208692, -- voxel
        SlingshotItem = 92434436498909, -- voxel
        Bait_Berries = 121541661943264, -- voxel
        Bait_Fish = 136168132211749, -- voxel
        Bait_Steak = 116337091151272, -- voxel
        Bait_GoldenEgg = 99809128542124, -- voxel
        Bait_AmberMosquito = 98626233617929, -- voxel
        Bait_MeteorMeat = 111740474698324, -- voxel
        CliffWall = 138097440252146,
        FenceSegment = 95809446148213, -- voxel
        Signpost = 110877687026575, -- voxel
        TrainingPad = 137189557840328, -- voxel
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
        Compy = 74593569209038, -- toy
        Velociraptor = 107707919847740, -- toy
        Parasaurolophus = 81559961786924, -- toy
        Dilophosaurus = 129372702663779, -- toy
        Baryonyx = 138810016019297, -- toy
        Spinosaurus = 119499539596950, -- toy
        Pachycephalosaurus = 138440601392625, -- toy
        Ankylosaurus = 123646165042078, -- toy
        Triceratops = 122346584685965, -- toy
        Cryolophosaurus = 134559848883660, -- toy
        Therizinosaurus = 116322880781906, -- toy
        Brachiosaurus = 100167262709240, -- toy
        Carnotaurus = 132969335783577, -- toy
        Giganotosaurus = 133792480179722, -- toy
        TRex = 76132111104543, -- toy
        Protoceratops = 120653988908741, -- toy
        Gallimimus = 93782180036966, -- toy
        Stegosaurus = 104047566816789, -- toy
        Iguanodon = 133511806755045, -- toy
        Corythosaurus = 112739939792056, -- toy
        Ouranosaurus = 133856728251327, -- toy
        Allosaurus = 132227740432189, -- toy
        Styracosaurus = 111995625021428, -- toy
        Diplodocus = 88113356817477, -- toy
        Microraptor = 114830608121343, -- toy
        Kentrosaurus = 103156029637737, -- toy
        Amargasaurus = 72340080558751, -- toy
        Pteranodon = 82680488082326, -- toy
        Archaeopteryx = 94689143311064, -- toy
        Quetzalcoatlus = 96208396495038, -- toy
        Dracorex = 92783911173105, -- toy
        Concavenator = 79272871254031, -- toy
        Kosmoceratops = 92767705277230, -- toy
        Deinocheirus = 84084377472638, -- toy
        Tsintaosaurus = 77704002871291, -- toy
        Yutyrannus = 130865523419118, -- toy
        Mamenchisaurus = 80328862004398, -- toy
        Regaliceratops = 72072218273210, -- toy
        Ceratosaurus = 84899508179651, -- toy
        Hatzegopteryx = 102198163411576, -- toy
        -- Shop items
        SlingshotItem = 99032474657018,
        Bait_Berries = 118989188290491,
        Bait_Fish = 137146148285522,
        Bait_Steak = 94120340127468,
        Bait_GoldenEgg = 132472977346185,
        Bait_AmberMosquito = 105297379203075,
        Bait_MeteorMeat = 121651359623609,
        -- HUD / pass / product icons (outlined toon renders, Assets/Blender/scripts/icons.py)
        Icon_Bag = 140004715626183, -- block
        Icon_Book = 135799591274847, -- block
        Icon_Cash = 83492022925196, -- block
        Icon_Crown = 106617919632195, -- block
        Icon_Speed = 130411973842159, -- block
        Icon_DoubleCash = 115029452280692, -- block
        Icon_DoublePower = 110062923382559,
        Icon_Gear = 71629062417460, -- block
        Icon_Gift = 87100163003433, -- block
        Icon_Meteor = 96213345941364, -- block
        Icon_Muscle = 131216187623689, -- block
        Icon_Potion = 80933559287703, -- block
        Icon_Power = 108901457813921, -- block
        Icon_Star = 112599760328237, -- block
        Icon_Target = 104850583682195, -- block
        Icon_Vault = 87853116195879, -- block
        Icon_Wrench = 80468300430536, -- block
        -- Shop: one slingshot per tier (ShopConfig.Slingshots Id) and the park-slots tab
        Sling_Twig = 110718978731336,
        Sling_Bamboo = 88924050468677,
        Sling_Bone = 76320760316344,
        Sling_TarRubber = 128100100529914,
        Sling_MammothTusk = 132635353892687,
        Sling_Obsidian = 113942538493113,
        Sling_Meteorite = 96561745823802,
        Sling_Crystal = 124609603993911,
        Sling_Celestial = 96635239280770,
        Icon_Park = 133522986782333, -- block
        Icon_News = 104527149415951, -- block (megaphone)
        Icon_Evolve = 123887811402656, -- block (arrow out of 3 eggs)
        -- Robux pet portraits in their mutation colours (pet cards and product images)
        Pet_GoldenRex = 109262710648617,
        Pet_CosmicPtero = 89529839969755,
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
        -- per-area ambience loops (rim + Jungle use Ambience), crossfaded by camera position
        Amb_Swamp = 128906140638284,
        Amb_TarPits = 126672573177236,
        Amb_Badlands = 101683257138745,
        Amb_CoralCoast = 135539561417430,
        Amb_IceAge = 132860152545892,
        Amb_Redwood = 114076646698615,
        Amb_CrystalCaves = 98432380993487,
        Amb_Volcano = 82492997200579,
        Amb_SkyIslands = 121377476332517,
        -- dino calls on the catch reveal (big theropods use Roar)
        Call_Small = 82997249647116,
        Call_Raptor = 131141456215054,
        Call_Honk = 124889777843059,
        Call_Bellow = 112667353635150,
        Call_Flyer = 82453349064547,
        -- game sounds
        Purchase = 114652347175743,
        QuestComplete = 122900086822329,
        NewIndex = 136408014177535,
        TrainTick = 127016005228820,
        Meteor = 126745038980964,
        Rebirth = 71839124184464,
    },
}
