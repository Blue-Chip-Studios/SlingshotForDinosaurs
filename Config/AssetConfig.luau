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
        Compy = 123456408244294, -- toy
        Velociraptor = 110573459332268, -- toy
        Parasaurolophus = 117531356859341, -- toy
        Dilophosaurus = 71265515783506, -- toy
        Baryonyx = 85300341664014, -- toy
        Spinosaurus = 112176798675841, -- toy
        Pachycephalosaurus = 134611731791151, -- toy
        Ankylosaurus = 95606328722806, -- toy
        Triceratops = 127428818993248, -- toy
        Cryolophosaurus = 135747704079836, -- toy
        Therizinosaurus = 136615327697742, -- toy
        Brachiosaurus = 127805658079246, -- toy
        Carnotaurus = 88864710847739, -- toy
        Giganotosaurus = 139707983915343, -- toy
        TRex = 88299117292982, -- toy
        Protoceratops = 77019144093674, -- toy
        Gallimimus = 106599350501164, -- toy
        Stegosaurus = 75732879689213, -- toy
        Iguanodon = 127752118644188, -- toy
        Corythosaurus = 91302765459604, -- toy
        Ouranosaurus = 110518426831091, -- toy
        Allosaurus = 115150173401369, -- toy
        Styracosaurus = 123440113100001, -- toy
        Diplodocus = 115166071228563, -- toy
        Microraptor = 97585888053142, -- toy
        Kentrosaurus = 88234708647341, -- toy
        Amargasaurus = 140063203083328, -- toy
        Pteranodon = 120033423858886, -- toy
        Archaeopteryx = 134252607688067, -- toy
        Quetzalcoatlus = 110602126262620, -- toy
        -- secret Mythic dinos (one per area)
        Dracorex = 100169640119343, -- toy
        Concavenator = 132277469180255, -- toy
        Kosmoceratops = 84541536493033, -- toy
        Deinocheirus = 129658208517961, -- toy
        Tsintaosaurus = 89636631778811, -- toy
        Yutyrannus = 107475832083731, -- toy
        Mamenchisaurus = 140106569378167, -- toy
        Regaliceratops = 77100092056536, -- toy
        Ceratosaurus = 93625185728490, -- toy
        Hatzegopteryx = 71393393045881, -- toy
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
        Compy = 112219586234283, -- toy
        Velociraptor = 136387585007972, -- toy
        Parasaurolophus = 139001653462463, -- toy
        Dilophosaurus = 115482748491081, -- toy
        Baryonyx = 130538653955634, -- toy
        Spinosaurus = 75389618522313, -- toy
        Pachycephalosaurus = 120521665526370, -- toy
        Ankylosaurus = 138982903811408, -- toy
        Triceratops = 118358700482679, -- toy
        Cryolophosaurus = 134577880121648, -- toy
        Therizinosaurus = 119572636052729, -- toy
        Brachiosaurus = 98664574271540, -- toy
        Carnotaurus = 94918495981857, -- toy
        Giganotosaurus = 114146127662686, -- toy
        TRex = 79049722469993, -- toy
        Protoceratops = 71969980541787, -- toy
        Gallimimus = 94619073783682, -- toy
        Stegosaurus = 107482046126618, -- toy
        Iguanodon = 120510428649455, -- toy
        Corythosaurus = 92874818722856, -- toy
        Ouranosaurus = 120888724149556, -- toy
        Allosaurus = 103878235576555, -- toy
        Styracosaurus = 86666906743905, -- toy
        Diplodocus = 119485391187351, -- toy
        Microraptor = 90223267378772, -- toy
        Kentrosaurus = 71454966285464, -- toy
        Amargasaurus = 78059725395688, -- toy
        Pteranodon = 86321239839094, -- toy
        Archaeopteryx = 83975672417602, -- toy
        Quetzalcoatlus = 81128840107052, -- toy
        Dracorex = 75469460024048, -- toy
        Concavenator = 90458464841598, -- toy
        Kosmoceratops = 78623256106366, -- toy
        Deinocheirus = 134405326912051, -- toy
        Tsintaosaurus = 84460788584675, -- toy
        Yutyrannus = 89940155591529, -- toy
        Mamenchisaurus = 117928160678412, -- toy
        Regaliceratops = 78522965064152, -- toy
        Ceratosaurus = 90595848826651, -- toy
        Hatzegopteryx = 134313006910124, -- toy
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
        Icon_Muscle = 139184271075301, -- block dumbbell (the old flexed arm was replaced: moderation rule, DECISIONS #115)
        Icon_Weights = 86103126979647, -- block, white dumbbell tinted per Weights tier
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
        ChargeStretch = 106977166014411, -- band stretch held while charging (pitch rises with charge)
        Whoosh = 129735043856201, -- looping flight wind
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
