# Decision log

Significant autonomous (BCDK Recommended) decisions, newest last. Each entry: what, why.

## 2026-11-22: Pre-production

1. **Art style: Stylized** (Developer Requested). The brief names it explicitly; the UI references are chunky, outlined simulator UI, which suits a stylized simulator.
2. **UI references live in `Docs/UI/References/`**, not `Docs/UI-refs/` as the brief says. Same content; the folder was created earlier in this repo.
3. **Blender 5.3 accepted** in place of 5.2. It is the running, MCP-connected Blender (Microsoft Store build); the pre-flight script only searches for 5.2 in the standard install path.
4. **Displayed distance is decoupled from world size.** Distance is a growing number (meters, up to 500,000 m), but the canyon is a fixed ~2,000-stud world: each biome is a 400-stud segment, and meters map piecewise onto it. Why: simulator numbers need exponential growth, but a physically 500 km canyon is impossible to render or stream on low-end mobile. Every biome stays visible from the rim (a must-keep).
5. **Server-authoritative launches.** The server computes the base distance, the bounce windows and every catch roll (species, size, mutation) from a server seed. The client only animates the flight and sends one bounce tap, validated against the server's window. Why: distance and rolls drive the whole economy, so they can't be trusted to the client.
6. **Training: auto-train while standing on a pad, plus tap-to-boost.** The brief says "train on pads"; pure standing is passive, and pure clicking is tiring on mobile. Standing gives steady gains (mobile-friendly, zero menus); tapping adds up to 5 trains/sec.
7. **Offline earnings at 50% of online rate, capped at 8h (12h with VIP).** An uncapped 100% rate breaks pacing and makes active play feel pointless. The cap is a retention hook (come back every day).
8. **Full enclosure → choice popup.** Replace the weakest dino, or sell the new one for 60 s of its income. "Auto-replace weaker" is a toggle. Why: catches never feel wasted, and there's no inventory screen to manage (the brief asks for zero tiny menus).
9. **Limited Exclusive Dino capped at one per player** and computed from the best *other* dino's base income. Why: without the cap, buying several would compound exponentially and break the economy.
10. **Mutation Reroll potions show their odds before purchase.** Roblox policy requires disclosure for paid random items, and the audience is 7-15. No fake "was" prices or pressure copy, even though one UI reference uses them.
11. **Weather cycle: 15 min clear + 5 min event, alternating Meteor Storm and Ice Age.** This fits the brief's "20-minute world events" while keeping clear-sky play the norm.
12. **Bait raises luck; slingshots raise distance.** Each upgrade track has one job, so players always know why they're buying.

## 2026-11-22: Core loop production

13. **No slow-mo during bounce windows** (GDD 8 mentioned 0.4x slow-mo on mobile). The server's clock judges the windows, so slowing the client's flight would desync timing. A shrinking TAP! ring with a geyser that erupts 0.6 s early gives the same readability.
14. **Early taps lose that window.** Tapping before a window (outside the OK range) marks it missed. Without this, tap-spamming would hit every window.
15. **Plot assignment is lazy** (`PlotServer.EnsurePlot`). BCDK runs `SMProfile.PlayerAdded` (which yields until the profile loads, then fires profile-ready) before project modules' `PlayerAdded`, so either path may assign the plot first.
16. **Cash writes bypass `SMCurrency:Add`** (`PlayerDataServer.AddCash/SpendCash`). They use the same `CurrencyReplica`, so LMCurrency still mirrors them. SMCurrency prints on every call, which would flood the Output window at one income tick per second.
17. **World is generated at server start** (`WorldBuilder`) because Rojo doesn't sync Workspace. Blender assets drop into `ReplicatedStorage.Assets.World/Dinos` and replace the stand-ins automatically.
18. **Robux items with Id 0 are simulated in Studio only.** Passes and products aren't created on Roblox yet. Studio grants them directly so the grant paths can be tested; live servers hide those buttons.

## 2026-11-22: Monetisation live + asset pipeline

19. **4 passes and 19 developer products created on Roblox** (on sale at the brief's prices), with IDs in `MonetizationConfig`. Earlier messages said 22 products; the config only ever had 19.
20. **Assets load by ID at runtime** (`AssetLoader`, in parallel, with a 6 s cap) rather than living in the place file. They stay version-controlled through config, and the world falls back to stand-ins if Roblox is slow.
21. **Dinos are untextured meshes with named colour regions** (Body, Belly, Accent, EyeWhite, Pupil). The game colours them from `DinoConfig` and recolours them for mutations, so 15 species x 6 mutations need no texture variants.
22. **No music loop yet.** The connected ElevenLabs connector only offers SFX and voice. Music needs the full ElevenLabs connector.
23. **Procedural dino walk instead of rigged skeletal animation.** Dinos wander their plot with a waddle (bob + roll) and idle pauses, driven by client CFrames. This is cheap on mobile and works for all 15 species without rigs. Skeletal cycles can come later.
24. **Plot fences stay as simple planks.** Modelled fence segments around 8 plots would add about 130k triangles, too much for the low-end mobile budget.
25. **Bottom-right HUD widgets move up on touch devices**, so Roblox's jump button never covers the event timer.
26. **Paid rerolls never downgrade.** If the new mutation is worth less than the current one, the dino keeps its mutation and the player sees "No luck this time". Losing a Golden to a bought potion felt bad in QA, which matters for a 7-15 audience.
27. **Biome floors and the rim use Roblox Terrain** (one material and colour per biome, plus pools, tar, glacier and lava patches) rather than Blender floor meshes. Terrain textures large ground areas far more cheaply, and the Blender kit covers the vertical surfaces.
28. **QA admin tools (+3 rerolls, fill park) are Studio-only.** Both the client and the server refuse them in live servers.

## 2026-11-22: Pre-launch retention + monetisation

29. **Server size 8** set through the Places API.
30. **New monetisation:** 2x Luck pass (249 R$), Luck Potion (2x for 15 min, 39 R$) and Super Luck Potion (5x for 15 min, 99 R$), with private servers at 50 R$. Potion time stacks rather than wasting overlap.
31. **Retention systems** (`RetentionServer`, `Config/RetentionConfig`): a 7-day login streak (resets if a day is missed), 3 seeded daily quests plus a weekly quest, promo codes (LAUNCH, DINOPARK), Rebirth (+25% Power and distance each; keeps dinos, Index, slots and passes), a perfect-bounce streak (+5% luck per step, max +50%), and a +10% Premium income bonus. Every value is live-tunable.
32. **Global leaderboards** (Farthest Launch, Top Earners) are physical boards on the rim, backed by OrderedDataStores, written every 3 minutes and on leave, and refreshed every 90 seconds.
33. **Store page:** title "Slingshot For Dinosaurs", a description with feature bullets and codes, a Blender game icon, and 2 thumbnails in the reference style (chrome + pink 3D logo top-left, cheering avatars, giant Cosmic T-Rex, sunset sky). They're set via the Assets API and pending moderation.

## 2026-11-22: Gifting, exclusive rotation, notifications, voice chat

34. **Exclusive dino rotation** (`MonetizationConfig.ExclusiveRotation`, `Shared/ExclusiveRotation`): 5 limited dinos (Celestial Raptor, Magma King Rex, Frost Brachio, Toxic Spino, Golden Trike) rotate every 14 days, deterministic from a fixed anchor so every server agrees with no DataStore. Players keep every one they buy. Income: the first owned exclusive earns 1000% of the best regular dino, and each extra one adds +100%. Stacking 10x per exclusive would have broken the economy. The old one-off exclusive flag migrates to Celestial Raptor. An owned exclusive can't be bought again, and owned offer cards hide entirely.
35. **Pass gifting:** 5 "Gift: <pass>" developer products at pass price. The buyer picks a player in the server from the GIFT button on each pass card. The server validates the recipient (present, not the buyer, doesn't own the pass) and records the target for 5 minutes. If the recipient left mid-purchase, the gift is delivered by ProfileStore message on their next join. If the recipient already owns the pass, they get 3 rerolls instead. Gifted passes live in the profile (`GiftedPasses`) and merge with real ownership.
36. **Voice chat disabled** via the Open Cloud universe API (`voiceChatEnabled = false`). Note: the age rating comes from the maturity questionnaire, not the voice setting.
37. **Experience notifications:** the opt-in prompt appears once, after 10 launches (13+ eligible users only, per Roblox). `NotificationServer` sends through Open Cloud with a key held in a Roblox Secret (`NotificationsKey`). It's a no-op until that secret and the message ids in `Config/NotificationConfig` exist. First use: "GiftReceived" for recipients who were offline.
38. **QA helpers `QA_Exclusive` and `QA_Gift`** join the Studio-only admin actions.

## 2026-11-22: Social, badges, music, analytics

39. **Badges** (`BadgeConfig`, `BadgeServer`): 10 badges (first catch, first mutation, 4 biome badges, Legendary, Colossal, Cosmic, first rebirth). Creating them through the API needs the `legacy-badges` key permission. `create_badges.sh` uses only the free daily quota (`expectedCost=0`), so it never spends group Robux. Ids of 0 are skipped in game until then.
40. **Friends:** an Invite button (SocialService), plus +10% luck per friend in the server (max 3), shown as a HUD chip. Co-op play is the cheapest growth loop.
41. **Community group:** Roblox has no API to create a group (it costs Robux and is web-only), so the existing owner group "Blue Chip Games" is the community. Members earn +10% income, and there's one automatic join prompt after 15 launches plus a HUD button for non-members.
42. **Music:** Roblox-licensed APM tracks (free, no licensing risk): a shuffled upbeat playlist with a storm track that crossfades in during weather events, and a "Mute Music" toggle. The ElevenLabs connector has no music generation.
43. **Favourite prompt:** shown once, on the first mutated catch after 8 launches (a happy moment). Asking on join hurts conversion.
44. **Session and acquisition analytics:** SessionStart/SessionEnd custom events carry the join source (launchData `src:<source>:<campaign>`, notification, invite, teleport or Roblox) and a length bucket. `Tools/AnalyticsReport.ps1` pulls KPIs, funnels, custom events and sponsored ad spend from the Open Cloud Analytics Query API. `Docs/UPDATE_PLAN.md` holds the targets, decision rules and roadmap.
45. **Asset 203785492 warning** comes from the Rojo Studio plugin's sound player (a "Pop Close Sound" loaded as the wrong type), not the game. It doesn't occur in live servers. While tracking it, the guide beam's missing built-in texture was replaced with a Blender chevron.

## 2026-11-22: Launch hardening

46. **Soft shutdown** (`SoftShutdownServer` / `SoftShutdownController`): when public servers close for an update, players see an "updating" screen, are moved to a temporary reserved server, and are sent straight back to a fresh server on the new version. ProfileStore session locking carries their progress over. This is skipped in Studio and in player-owned private servers.
47. **Analytics alerts** (`Tools/create_alerts.sh`): 7 alerts covering client crash rate, server FPS, phone FPS, and week-over-week drops in DAU, peak CCU, revenue and D1 retention. Roblox refused them for now ("not enrolled in PerformanceMonitoringV2", which needs live traffic) and the key needs `universe.analytics.alert:write`. Run the script after launch.
48. **Dev save reset:** a Studio-only `QA_ResetSave` admin action (also a button in the admin panel) backs up the profile to `Backup_P_<userId>_<utc time>` in the profile DataStore, resets every key to the template (keeping PurchaseIds), clears global leaderboard entries and kicks the player. Used on the owner account on 2026-11-22; backups are `Backup_P_11712429117_202611221652` (full save) and `_202611221654` (cash).
49. **Store description** now lists the limited dino, friends/gifting, badges and the group perk (via the Places API).

## 2026-11-22: Pre-launch QA pass

50. **Device testing** with the Studio Device Simulator: Galaxy A06 (smallest common phone, 705x338), iPhone 17 Pro, iPad 6th gen (4:3), Xbox One (1080p TV) and desktop. Fixes: the left menu is top-anchored with 54px rows (it ran into the cash pills at the 0.5 minimum scale), and on touch screens the event timer sits left of the right-hand column and above the jump button.
51. **Console/controller:** D-pad Left/Right jumps into the left menu or right column (Roblox's own UI-select is hidden on console), D-pad Down leaves. Prompts switch to controller wording ("HOLD R2", "PRESS A!") while a controller is the last input. Consoles get a 4% overscan-safe margin around the HUD.
52. **Code review fixes:**
    - The gift recipient is saved in the buyer's profile (`PendingGifts`) and cleared only after delivery, so a crash or leave mid-purchase can no longer hand the pass to the buyer.
    - The MessageAsync result is checked.
    - A per-receipt lock prevents double grants.
    - RefreshPasses merges instead of overwriting: it re-reads gifts after its yields, keeps a pass when the ownership lookup fails, and keeps passes bought this session.
    - The rotation and daily quests use the server-synced clock on clients.
    - SocialAction is rate-limited, with one group recheck at a time.
    - Per-player tables are cleaned up even when a player leaves mid-load.
    - The friend scan no longer blocks other join logic.
    - The soft-shutdown holding server retries the teleport and then asks the player to rejoin.
    - The Quests window rebuilds at UTC midnight.
    - Gifting to someone who owns the pass now explains why it was refused.
    - A failed invite prompt no longer leaves a listener behind.
53. **Stress test:** 4,800 junk remote calls in 0.1 s (wrong types, NaN, 5,000-character strings) caused no errors, granted nothing, and the server held 59 Hz. PromptPurchase is now limited to 1 per second per player (it previously opened a prompt and logged a funnel event per call).
54. **Performance (Studio, this PC):** client 59–60 fps with a full park (worst frame 19 ms); server 59 Hz (worst 32 ms); about 1,590 workspace instances and 836 parts. A real low-end phone test is still needed.

## 2026-11-22: Playtest feedback fixes

55. **Dinos sank into the park.** The rim terrain was filled to RimY, but Roblox's 4-stud terrain voxels put the grass surface about 2 studs higher, so dinos (and the launch pads) placed at RimY sat inside the ground and small dinos vanished. The rim is now filled to RimY − 2, so the surface lands at RimY, and park dinos are also snapped onto the terrain by raycast at their home spot and wander targets.
56. **Clicking the world started the slingshot.** Holding the left mouse button anywhere began charging, which blocked camera control. Charging now starts only from the HOLD button, Space or R2. A click or tap anywhere still bounces mid-flight. Letting go anywhere fires (so sliding off the button can't leave a charge stuck), and the launcher ignores input while the Welcome Back popup is up (a tap on Collect used to fall through to HOLD).
57. **UI restyle** to match the references (see the note at the top of Docs/UI/DesignSystem.md): squarer flat buttons on a same-hue base, breakout menu icons, distinct colours per button, bare outlined currency and timer, dark-framed windows, no emoji.
58. **Icon refresh.** The whole Blender icon set rendered pastel: palette values were fed to materials as linear (not sRGB), and strong sky light plus emission clipped colours toward white. `icons.py` now gamma-converts the palette and uses toon lighting (dim ambient, softer sun, emission 0.75) during icon renders only. All 16 HUD icons were re-rendered.
    - New: one slingshot icon per tier (twig, bamboo, bone, tar-rubber, mammoth tusk, obsidian, meteorite) and a park icon for Park Slots, replacing a single grey slingshot and an emoji.
    - The same icons are set on every pass and developer product through Open Cloud: 31 items, including per-tier slingshot products, the luck potions and the gift products.

## 2026-11-22: Dinosaur rebuild (pilot)

59. **Dino v2 generator** (`Assets/Blender/scripts/dino_v2.py`). The v1 dinos were pastel (sRGB/linear bug), faceted (coarse metaballs plus heavy decimation), stood on brick feet, and shared one theropod silhouette (T-Rex and Compy looked alike).
    - **Shapes:** fine metaballs (resolution 0.1), decimated per region to about 3.4–4.2k triangles per dino, then smoothed on the soft regions.
    - **Silhouettes:** long tapered tails, toed feet, toy heads with big eyes.
    - **Species features:** teeth, brows, stripes and spots, and a scalloped frill with horns and a beak.
    - **Separate leg meshes:** LegL/LegR, or LegFL/LegFR/LegBL/LegBR.
    - **Portraits:** toon outline and the corrected colours, matching the icons.
    - **Pilots:** Compy, T-Rex and Triceratops. The other 12 stay on v1 until the look is approved.
60. **Walking legs.** `DinoModels.Pose` swings each leg about its hip; bipeds alternate legs, quadrupeds move diagonal pairs together. The park wander drives it, so the old whole-body waddle is reduced to a small bob. `PlaceAt` now caches each model's rest feet offset so swinging legs can't make it bob into the ground. v1 models have no legs, so `Pose` does nothing for them.
61. **All 15 dinos on v2.** The other 12 species are built with the same generator and their signature features.
    - **Velociraptor:** feather tuft and a sickle claw that moves with the leg.
    - **Dilophosaurus:** twin crests and a neck frill.
    - **Baryonyx:** croc snout and thumb claws.
    - **Spinosaurus:** croc snout and a curved spined sail.
    - **Cryolophosaurus:** a wavy fan crest.
    - **Therizinosaurus:** an upright long neck, a feather mane and scythe claws.
    - **Carnotaurus:** bull horns and tiny arms.
    - **Giganotosaurus:** a big toothy head with brows.
    - **Parasaurolophus:** a duck bill and a tube crest.
    - **Pachycephalosaurus:** a knobbed dome.
    - **Ankylosaurus:** a new plan with back spikes, side spikes and a club tail.
    - **Brachiosaurus:** a new plan with a long upright neck, a nose crest and taller front legs.

    They come to about 3.0–4.1k triangles each. Portraits are re-rendered and the limited-dino product icon is updated. `dino_generator.py` (v1) is marked superseded.
62. **Mutations on v2 models.** Golden and Frost carried over well. Magma looked muddy, because v2 models have less Accent area and only that glowed, and Toxic looked like a normal green dino. Changes:
    - **Magma:** charred black basalt with glowing lava on the belly and Accent parts (stripes, crests, sails, frills, spikes).
    - **Toxic:** a vivid lime body, a yellow belly and neon green markings.
    - **Cosmic:** glowing pink markings added.

    Eyes, teeth and horns (EyeWhite) are never tinted.

## 2026-11-22/23: Economy redesign, 10 areas, celebration, world rebuild

63. **Economy redesign (simulated before shipping).** Players reported that training past ~400 Power was pointless once they owned the top slingshot, and that progress felt too easy. Distance is now Power x slingshot multiplier x charge x bounce, and rebirth no longer multiplies distance, so training stays the gate through every area. Slingshot multipliers run 3 -> 23 over 9 tiers, and pad unlocks and power-per-tick scale with them (Pebble 1/tick up to Crystal 50/tick at 75k Power). Tapping a pad gives 20% of a hold tick, so holding on a pad is the efficient choice. Income per area grows about 5x per area (Common 1 -> 2,000,000/s; Rare x3, Legendary x10).
64. **Rebirth is a real loop.** It needs 1.1M m (Volcano) and $20B x4 per rebirth. It resets cash, Power, slingshot, bait and best distance, and keeps the best dino. Each rebirth gives +50% income and +30% training forever. The Rebirth modal explains exactly what is lost and kept.
65. **Depth luck.** Landing deeper inside an area raises luck by up to +60% (`GameConfig.DepthLuckBonus`), so a better throw inside the same area still matters.
66. **Big-catch celebration.** Catches carry a Tier. Epic is any rare. Mythic is a Cosmic, or a Colossal Legendary or top mutation. Epic plays a flash, a spinning-ray banner, confetti, a camera shake and a fanfare. Mythic is bigger, adds a roar and rainbow confetti, gives the whole server x2 luck for 2 minutes, and shows a gold banner (with flash and confetti) for everyone else. Sounds were made with ElevenLabs.
67. **5 -> 10 areas, 15 new species.** Desert Badlands, Coral Coast, Redwood Forest, Crystal Caves and Sky Islands slot between and after the originals, three species each. Pterosaurs use a new "flyer" plan and stegosaurs a "stegosaur" plan. `CanyonMath` reads the area count from DinoConfig, so the canyon grows automatically. Two new top slingshots (Crystal and Celestial) are also Robux products.
68. **World rebuild.**
    - **Kit:** new Blender props (cactus, layered mesa butte, palm, coral, redwood, crystal cluster, floating island with a waterfall, cloud, and a lathed stratovolcano with lava rivers).
    - **Coral Coast:** a carved turquoise lagoon with coral on the bed.
    - **Volcano:** two towering volcanoes outside the walls with smoke, embers and crater glow, on a black floor with lava cracks.
    - **Sky Islands:** a cloud floor ringed by cloud banks under floating islands, with a giant finale island.
    - **Terrain:** feature layers are 4 studs thick, because thinner fills fell below the voxel size and never rendered.
    - **Gate signs:** they only draw within 1,300 studs, so distant ones don't pile up on the horizon.
69. **Dino review loop (screenshots in game and in Blender).**
    - **Flyers:** wings are now a real membrane stretched from the arm and wing finger back to the hip. The mesh is solidified and its normals recalculated so neither wing is culled. The old version had paddles hanging under stick arms.
    - **Theropods:** the belly moved up to the chest. It used to bulge out between the legs like a nappy.
    - **Gallimimus:** given ostrich proportions (long neck, small head).
    - **Diplodocus:** warm colours, bands, dorsal spikes and a raised neck. It had read as a grey plank.
    - **Microraptor:** gliding feathered wings instead of an oval shield.
    - **Corythosaurus:** the crest is now half buried in the skull so it reads as a helmet.
70. **Phone HUD.** On phones the whole HUD scales to about 0.53, which made the status chips and goal text about 10px. The top cluster now gets an extra 1.3x on touch devices.
71. **Space is jump, F is launch.** Space used to charge the slingshot as well as jump, so hopping on the rim fired shots. Keyboard launch is now F (button shows HOLD [F]); Space only bounces mid-flight, when walking is disabled anyway.
72. **Social prompts wait for idle.** The favourite and group prompts are Roblox modals that eat the next click, and they fired a few seconds after a launch, while the ball was still flying. They now wait until the player has spent 6 seconds idle on the rim (not charging, flying, on the reveal card or in a menu).
73. **Predator silhouettes (dino v5).** T-Rex, Giganotosaurus, Carnotaurus, Allosaurus and Cryolophosaurus shared one body and differed mostly by colour. New generator options: skull length and depth, an open roaring jaw (T-Rex), back spikes (Giganotosaurus), staggered armour bumps and stub arms (Carnotaurus), snout ridges (Allosaurus), a bigger crest (Cryolophosaurus). Their eyes sit lower on the sides of the skull under a brow, which fixes the frog-like front view on predators.
74. **Lower eyes on every two-legged dino.** The other 13 theropod-plan species (Compy, Velociraptor, Dilophosaurus, Baryonyx, Spinosaurus, Therizinosaurus, Parasaurolophus, Pachycephalosaurus, Gallimimus, Iguanodon, Corythosaurus, Ouranosaurus, Microraptor) now use the same low, side-of-skull eyes as the predators. Narrow skulls with big eyes pull the eyes inward so they do not stick out from the front. Pachycephalosaurus's knob ring moved up so it no longer crowds the eyes.
75. **Long-necks and Archaeopteryx (dino v6).** Sauropod legs were straight tubes, so Diplodocus read as a table. They are now elephant pillars: a muscular thigh, a slight knee waist, a wide foot pad and toenails, under a deeper torso. All three long-necks get a pale throat stripe (on the front of Brachiosaurus's upright neck). Brachiosaurus gets smooth darker flank patches instead of being one flat blue, and its nose crest is skin-coloured so it no longer reads as a hat. Archaeopteryx moves from the pterosaur plan, where it stood upright like a person, to its own bird plan: level body, S-curved neck, raised feathered wings, and a long tail lined with feather pairs.
76. **Idle life and a catch roar.** Standing park dinos used to bounce on a constant sine. They now breathe (slow nose rise), shift their weight, turn to look around every few seconds, and now and then hop, shuffle their feet or sniff the ground, each on its own random timer. A freshly caught dino pops out of the ground, dips on landing, rears back and roars with a shake and stamping feet, then idles while the reveal card is up. The models are one fused mesh plus legs, so all of this is whole-body motion pivoting around the feet (DinoModels.Idle / DinoModels.Roar); bending heads and tails would need split meshes or rigs.
77. **Split heads, jaws and tails (dino v7).** The generator now outputs the head, lower jaw and tail as separate pieces (parts named `<Region>_Head`, `_Jaw`, `_Tail`), plus hidden `Joint_<Group>` marker parts at the neck, jaw hinge and tail root, so the game pivots each piece at the right place with no hand-tuned numbers. All 30 species were rebuilt and re-uploaded; portraits are unchanged. In game (DinoModels.Articulate):
    - **Idle:** the head does most of the looking around, the tail sways, the mouth breathes slightly open, sniffs dip the head instead of the whole body, and a new Yawn action opens the jaw wide.
    - **Walking:** the tail swings with the stride and the head bobs.
    - **Catch roar:** the head throws back, the jaw opens wide and the tail lashes.
    - Older or TEMP models without the pieces still animate as one body. Colour and mutation logic reads the region before the underscore.
78. **Plush art style for every dino (requested by the developer, with plush-toy references).** All 30 species are now soft toys: a big round head on a small upright pear body, stubby arms and legs with toe pads, small black bead eyes with a shine dot, pink blush cheeks, tiny nostrils, and a smile crease instead of rows of teeth (predators keep two tiny fangs). Each species keeps its signature feature in a soft form: frills, horns, plates, sails, crests, domes, duck bills, claws, wings, armour shell. Colours are softened towards white (in the generator and in DinoModels). Generator: `Assets/Blender/scripts/plush.py`, on the dino_v2 Builder, keeping the split head / jaw / tail and joint markers so the idle and roar animations still work.
    - **Blender mesh pass:** every soft region is voxel-remeshed and relaxed before decimation (smooth round curves, no metaball ripples or sliver facets), with higher triangle budgets for the body.
    - **Index portraits:** Cycles studio renders with fuzzy sheen materials, a warm key / cool fill / rim softbox rig, a contact shadow, AgX Punchy, and a camera-ray-only ink outline.
    - **Rejected:** Roblox's Fabric material crushed the pastels to near-black in shade, and reflective pupils mirrored the sky blue. Both are SmoothPlastic.
    - **Trade-off:** the dinos read as cute rather than fierce. Rarity is carried by size and the mutation auras.
79. **Catch camera frames the dino beside the reveal card.** It used to centre the dino, so the reveal card covered it on every device. The camera now reads where the card (and its portrait icon) actually sit, puts the dino in the clear space to the left, a third of the way down, and keeps the horizon level, using the FOV and aspect ratio so it works on desktops and phones. The card's portrait icon was removed: it duplicated the real dino and covered it. A soft warm light on the caught dino keeps it bright even when it lands in a canyon shadow.
80. **Park labels scale with distance.** They were a fixed 160×46px, which piled up into a wall of text on small phones. They are now mostly world-sized with a small pixel minimum.
81. **Plush round 2: features that read at game distance.** In a 30-dino lineup the two-legged dinos differed mostly by colour. Head features are about 1.4× bigger. Two-legged dinos get real soft dino spikes from the crown down the back and onto the tail. Spinosaurus and Ouranosaurus get one wide scalloped fan (the old plates lined up into a stick). Stegosaurus plates are thicker, the Corythosaurus helmet is half sunk into the skull, and the Carnotaurus armour is raised bumps instead of dark sunk spots.
82. **Readable bounce timing.** The second bounce was too hard for three reasons: the TAP prompt appeared only ~0.45s before the perfect moment with a randomly pulsing ring (nothing to time against); geysers could land well under a second apart on short flights; and a tap 0.4–1.0s early burned the window, so an eager double-click after the first bounce cost the second. Changes:
    - An approach ring now shrinks onto a fixed target ring over 1.0s and meets it on the perfect moment, gold inside the Perfect window.
    - Geysers are at least 1.2s apart (short flights get fewer).
    - Windows are slightly wider (Perfect/Good/OK 0.15/0.30/0.45s).
    - The early-miss zone is 0.45–0.75s early.
    - Taps within 0.35s of a successful bounce are ignored.
83. **Visible, silly training.** Standing on a training pad, the avatar now runs a dino workout that changes every 6–9s: squat-pressing a giant cartoon bone, juggling three speckled eggs, a tiny-arms T-Rex stomp with "RAWR!" pops, or pressing a wiggling plush Compy overhead, with sweat drops. TrainingController animates every training player on every client, writing joint Transforms just before physics (works for both Motor6D and the newer AnimationConstraint avatar joints).
84. **Buyable pet dinos (requested by the developer).** Nine plush baby dinos in a new Pets tab in the Shop. Each follows its owner, hopping, and runs the dino idle animation when stopped; the Cosmic Pterodactyl hovers. Each gives one perk while equipped:
    - Common, cash: Baby Compy $2.5K (+5% Cash), Baby Protoceratops $4K (+5% Power).
    - Rare, cash: Baby Triceratops $250K (+10% Cash), Baby Stegosaurus $400K (+10% Power).
    - Epic, cash: Baby Spinosaurus $25M (+15% Luck), Baby Brachiosaurus $40M (+20% Cash).
    - Legendary, cash: Baby T-Rex $3B (+30% Cash).
    - Mythic, Robux: Golden Baby Rex R$399 (+50% Cash), Cosmic Pterodactyl R$299 (+25% Luck).
    Cash prices sit beside the matching slingshot tiers, so each pet is a goal at its stage. One pet is equipped at a time (tap EQUIPPED to put it away), and owned pets are saved. Perks plug into the existing income, luck and power multipliers. Everyone sees everyone's pets (a replicated "Pet" attribute). The two Robux pets are real developer products (Golden Baby Rex 3735175296, Cosmic Pterodactyl 3735175313), with gold- and cosmic-tinted plush portraits as their icons.
85. **Plush round 3: full-body portraits and distinct predators.**
    - **Portraits:** each one is framed from the dino's real vertices, centred, and pulled back until it fits with a 5% margin. Before, every Index card cut off the feet.
    - **Big hunters:** T-Rex, Giganotosaurus and Carnotaurus get grumpy-cute brow ridges, a row of soft bumps over each eye. Big-headed hunters get four cute fangs instead of two specks. The T-Rex arms are smaller still (comically tiny). Together these stop the big meat-eaters reading as recoloured copies of each other.
    - **Markings:** T-Rex, Velociraptor and Allosaurus have tiger stripes across the back. Giganotosaurus, Baryonyx and Dilophosaurus have soft spots.
    - **Signature features enlarged:** Therizinosaurus claws (about 1.5× longer), the Baryonyx hook claw and the Iguanodon thumb spikes. Stegosaurus and Kentrosaurus plates now fan out from the spine, staggered left and right. Standing upright, they had stacked into one sail.
86. **Roaming wildlife on the canyon floor (requested by the developer).** Every area now has its own dinos wandering about (WildlifeController, client-only, purely visual; tuned in Config/CritterConfig.luau).
    - **Grazers:** herbivores stop to eat grass (lean in, head down, chewing, the odd glance up).
    - **Hunters:** sniff about, yawn and sometimes rear up and roar.
    - **Flyers:** the Sky Islands flyers circle overhead, banking.
    - **Themed critters,** made as plush models in Blender (Assets/Blender/scripts/critters.py):
      - a woolly mammoth herd that travels together through the Ice Age;
      - sabre-tooth cats prowling the Tar Pits;
      - sea turtles paddling in and out of the Coral Coast lagoon;
      - giant dragonflies darting low over the Jungle and Swamp.
    - **Visual only:** animals avoid water and canyon props when choosing where to go.
    - **Mutant wanderers:** about 3% are Golden, Frost or Cosmic, for players to spot.
    - **Cost:** an area only wakes when the camera is within 380 studs. Sleeping areas keep their models unparented. Animals beyond 240 studs update at a quarter rate.
87. **New slingshot with a stretchy band.**
    - **Model:** the launch slingshot was a straight cylinder Y with a flat box band. It's now a gnarled, curved wooden fork with leather grip wraps, dino-tooth prong tips, fat rubber bands, a leather pouch, and a mossy boulder base with crossed dino bones. It is about 1.9k faces; the tori use low segment counts. The shop pedestals reuse the same design at hand size.
    - **Game feel:** on your own plot, SlingshotController draws the pouch back and down while you charge, and the bands stretch (thinning) from the prong tips. On release it snaps forward past the frame and wobbles to rest.
    - **Collision:** only the boulder base collides, so the fork never snags the player.
    - **Optimisation:** pedestal items only spin while the camera is within 180 studs.
88. **Plush round 4: herbivores.**
    - **Stegosaurus and Kentrosaurus:** the plates are biggest just behind the head, so they show over it from the front.
    - **Diplodocus:** a row of soft spines along the neck and back.
    - **Brachiosaurus:** a taller nasal dome with an accent cap.
    - Together these stop the two long-necks reading as recolours of each other.
89. **Notifications prompt waits for idle.** The Experience Notifications opt-in fired a fixed 6s after a launch (and on every join until answered), so it could land mid-flight. This is the same click-stealing problem as the old like/favourite prompt. It now uses SocialController's idle wait (6s idle: not charging, flying, revealing or in a menu). It is skipped in Studio playtests, which can't answer it and get no notifications anyway.
90. **Slingshot placement and flyer pose (from the on-screen check).**
    - **Placement:** the launch slingshot stood behind the launch stand, so the avatar stood inside it and hid it. It now sits on the canyon side of the pad at 1.15× scale. The player stands behind it, looks through the fork down the canyon, and the pouch draws back and down toward them while charging.
    - **Flyer pose:** wild flyers are tipped forward to glide belly-down; the plush models are built standing up and looked like they were standing in mid-air.
91. **Shop and Offers scroll vertically.** Both used one horizontal strip of cards, which the mouse wheel doesn't scroll, cut cards off at the edge, and was fiddly to swipe. They are now vertical grids of centred cards, three per row, with a thicker scrollbar. The wheel, touch swipes and gamepad all scroll them naturally, and each shop tab opens at the top.
92. **Three bounce taps again.** Decision 82's 1.2s minimum gap cut mid-length flights (about 700–1,000 studs, 2.7–3.3s) to two geysers.
    - **Spacing:** MinGap is now 1.0s and the approach ring 0.9s, still one ring at a time.
    - **Flight time:** flights of 700+ studs last at least 3.4s (a slightly floatier arc), so three geysers always fit.
    - **Placement:** the spare time is now shared out randomly before, between and after the geysers, so the last one never falls off the end of the flight.
    - **Checked:** over 200 seeds per distance, all 700+ stud flights get three taps at least 1.0s apart, the last by 85% of the flight.
93. **Bigger, busier canyon wildlife (requested by the developer).**
    - **Size:** wild dinos are 2.6× park size with a 14-stud minimum, so Compys and raptors read from the rim. Critters are 1.7×.
    - **Numbers:** areas have 9–12 dinos plus more critters, and the mammoth herd spacing and flyer circles are scaled to match.
    - **Catch reveal:** wild animals near the landing spot step out of view while a catch is shown.
    - **Performance:** 34 animals active at 60 fps in Studio.
94. **Running.**
    - **Keyboard:** hold Shift.
    - **Gamepad:** click the left stick to toggle, or hold the stick fully over.
    - **Touch:** push the thumbstick all the way out for half a second.
    - **Speed:** walk 16, run 28, eased (GameConfig.Sprint).
    - **Shift-Lock:** Roblox's option is off (StarterPlayer.EnableMouseLockOption) so Shift is free.
95. **Speed Boots pass (R$99, requested by the developer).**
    - **Effect:** walk 20 instead of 16, and run 42 instead of 28 (GameConfig.Sprint.BootsWalk / BootsRun), on top of free running.
    - **Price:** R$99, the same impulse tier as 2x Cash.
    - **Shop:** it sits second in the Passes window, which now fits six cards. It has a gift product like every other pass.
    - **Icon:** a Blender winged sneaker with speed streaks (icons.py Speed).
    - **IDs:** pass 2093749386, gift product 3735272732.
96. **New art direction: stud-voxel (requested by the developer).** Next to the category leaders, our smooth plush dinos and low-poly terrain looked flat and off-genre. Everything is now built from studded blocks.
    - **Dinos (Assets/Blender/scripts/voxel_species.py):** all 30 are sculpted from body plans (biped, ceratopsian, stegosaur, ankylosaur, sauropod, pterosaur) with real anatomy, rather than auto-converted from the plush models; auto-converting broke horns and plates.
      - **Signature features exaggerated** so each species reads from the rim and in a tiny Index card: frills and horns, narrow plates and thagomizer, sails, crests, long necks.
      - **Faces:** big eyes with a brow line; hunters show teeth, plant-eaters get bills and beaks.
      - **Colours:** strong three-colour schemes (VoxelConfig.Species).
      - **Mesh:** greedy-meshed to 3–7k triangles each (a naive mesh was ~20k). Head, jaw and tail stay separate with joints, so the existing idle, walk and roar animations work unchanged.
    - **Studs:** one tiling stud tile as a SurfaceAppearance in Overlay mode (Assets/VoxelKit), so the part colour shows through.
      - Its transparent pixels are black and its shading darkens only. Roblox mipmaps without weighting by alpha, so white transparent pixels turned every distant model hazy white.
    - **Environment (WorldBuilder):**
      - checker-stud floors per area (the squares help judge distance and the landing spot);
      - stepped studded terraces with grass ledges and drips for the canyon walls;
      - a studded rim plateau and cliff face with a ledge step;
      - studded plot floors, fences, rails and gate pillars with glowing caps;
      - all 22 world props re-made as blocks; the Badlands mesas were removed (they dwarfed the terraces).
    - **Area animals:** mammoth, sabre-tooth, turtle and dragonfly re-made as blocks.
    - **Portraits:** 30 new Index and reveal portraits.
    - **Mutations:** readable on blocks. Golden is reflective gold that keeps its studs. On Magma, Toxic and Cosmic only the markings glow (neon drops the stud overlay). Auras are about half as dense, because a park of mutants was one glowing blur.
97. **Tidy park.** Big and Huge voxel dinos overlapped and their labels piled up, because dinos wandered anywhere in the plot at full size.
    - **Grid:** every dino gets its own cell, on a grid sized to the plot and the number of dinos, with alternate rows staggered.
    - **Fitting:** models shrink to fit their cell. Bigger sizes keep up to 18% extra per size step so Huge still reads as huge.
    - **Order:** the largest go in the back rows. Dinos stroll only around their own cell and ease back to face the launch side.
    - **Labels:** alternate labels sit 2.2 studs higher and show within 55 studs.
    - **VIP fence:** the golden recolour now tints the stud textures too, instead of swapping to Wood.
98. **Voxel dinos v2.**
    - **Chunkier blocks:** cell 0.2 instead of 0.15. At 0.15 the studs read as noise on a phone; chunkier blocks match the category and halve the triangles (about 3.4k on average).
    - **Eyes:** 35% bigger, with a white shine block on each pupil (new Shine region, which mutations never recolour). This is the single biggest gain in charm and readability; the Stegosaurus finally has a visible face.
    - **Portraits:** re-rendered; the pterosaurs are shot from the front and above so their wingspan shows.
99. **Toxic and phone budget.**
    - **Toxic:** now a dark purple-black body with acid-green markings and no PointLight. The old lime body, neon markings and green light bloomed into one yellow-green blob and tinted every neighbour.
    - **Canyon terraces:** they texture only the face toward the canyon (the hidden front and back faces were textured too) and have one grass drip per ledge. Scene went from 4,208 to 3,610 parts and from 4,409 to 2,681 textures.
    - **Phone check (Galaxy A06 viewport in Studio):** the HUD fits, assets are ready in 0.5s and it holds 60 fps on the dev PC. A real low-end phone still needs a check.
100. **Art direction check: toy proportions (prototype only, not shipped).**
    - **Problem:** next to the category leaders, our voxel dinos are still "off". They have realistic anatomy (small heads, long thin tails), curved surfaces that become lumpy staircases, and blocks small relative to the body.
    - **Prototype:** toy-proportion versions in voxel_species.py (chibi_trex, chibi_trike) are built from flat boxes, with the head about 40% of the height, a short body, stubby legs, huge eyes and blocks about 1/10 of the height. They read instantly, look like collectible toys, and are about 650 triangles instead of 3.5k.
    - **Next:** converting all 30 waits on the developer's go-ahead.
101. **Toy-style dinos (developer approved).** All 30 are rebuilt in toy proportions from flat boxes (Assets/Blender/scripts/voxel_toys.py: toy_biped, toy_quad, toy_ptero) with big blocks (cell 0.34). They read instantly and look like collectibles, at about 680 triangles each (about a fifth of the previous models).
    - **Iterated with a self-review each round:**
      - **Disappearing features:** anything thinner than a block vanished (claws, teeth, crests), so every feature is now at least one block thick.
      - **Hats:** a generic head cap read as a hat on every dino and was removed. The Allosaurus brow horns are pale angled horns and the Pachycephalosaurus dome is pale bone, because dark blocks on top read as hats.
      - **Tails:** long thin stepped tails read as sticks; tails are now short and chunky.
      - **Signature features bigger:** the Spinosaurus sail is about 6.5 units tall, Stegosaurus plates are taller and there are nine of them, Carnotaurus has big white bull horns, and Therizinosaurus has big scythe claws.
      - **Pterosaur wings:** broad, stepped membranes raised in a V so they don't disappear edge-on.
      - **Sauropods:** thicker necks and bigger heads.
      - **Compy:** recoloured yellow and orange. As the first catch it must not blend into the green jungle.
    - **Known heavy look:** on Magma Ankylosauruses the whole armour shell glows (it is all marking).

## 102. Store icon and thumbnails v3 uploaded (2026-12-02)
Icon 94551215647014; previews in order Launch 87429843474167, Cosmic 92934601082766, Collect 91373267878629, Mutations 93489074912602, Pets 120323949714318 (group-owned Open Use images). Set on place 112349951625680 with `Assets/Blender/scripts/set_place_media.sh` (Assets API `updateMask=icon|previews`). Launch first because it shows the core loop; Collect third as the strongest "lots to get" image.

## 103. Dino faces, avatars and thumbnails v4 (2026-12-02)
User feedback: some thumbnails were unclear, the dinos looked silly and the avatars weren't good enough.
- **Eyes** (`voxel_toys.eyes`): snapped to whole grid blocks (`cells()`): 2x2, pupil column at the front, so dinos look forward. Hunters get a dark brow that sticks out one block and slants over the eye; friendly species get one lash block. The old big white panel + pupil + shine quantised into an L-shaped pupil, which was the "derp" look.
- **Mouths**: upper teeth only, one block apart, over a dark maroon mouth (7A1C30, also in `DinoModels`). Two touching rows of teeth on a pink band read as a checkerboard / lipstick.
- **Hunter skulls** narrower (hw 1.25H vs 1.55H; snout and jaw scale with it) and the T-Rex head smaller (0.95) with a longer snout: no more cube heads.
- **Mesher**: faces between different moving parts (Head / Jaw / Tail / legs vs body) are no longer culled, so an opening jaw or turning head shows a closed surface instead of a hole. About 690 tris average, unchanged budget.
- **Portraits** now three-quarter front so the face and horns read on Index cards.
- **Avatars** (`avatars.py`): jointed R15-style players (elbows and knees), rounded classic heads, glossy eyes and brows with expressions, outfits (two-tone tee, hoodie, open jacket, explorer vest), hair styles, caps, headphones, backpack. Elbows bend in the body plane so raised forearms don't poke at the camera.
- **Thumbnails v4** (`thumbs_v4.py`): one clear idea each; no subject cut off or covered by text; Mutations cut to three labelled dinos (GOLDEN / COSMIC / FROST); Launch shows the bait reaching the T-Rex; roaring open jaw on the icon.
All 30 models and portraits re-uploaded (AssetConfig Dinos + Images).

## 104. Store icon and thumbnails v4 live (2026-12-02)
Replaced v3 on place 112349951625680: icon 77723731340942; previews Launch 121151951373618, Cosmic 82377024621021, Collect 79736714795551, Mutations 105728380490574, Pets 127585333422028.

## 105. Species fixes and Collect redesign (2026-12-02)
- Velociraptor recoloured violet (8E5BD9 / F1E6FF / 2E1A4D): it was the same orange as the T-Rex and read as a small T-Rex.
- Pachycephalosaurus dome is an ellipsoid growing out of the skull, ringed with dark knobs (the flat pale box read as a chef's hat).
- Protoceratops frill 1.05 (from 0.75) in red-orange E8542F: it was a tan blob.
- Ankylosaurus shell is pale armour (Belly) with dark Accent knobs; Magma now glows only on the knobs and club instead of the whole shell.
- Collect thumbnail redesigned: five dinos on studded rarity-coloured pedestals (Legendary T-Rex raised in the middle), dark mystery silhouettes with "?" at the ends. The previous heap of a dozen overlapping dinos was unreadable at thumbnail size.
- Mutations: T-Rex pushed back so the Golden Spinosaurus isn't hidden. Pets: larger, Triceratops side-on, Golden T-Rex no longer cut off. Launch: second player fully in frame. Softer rim light on Launch/Collect (it blew the T-Rex head out to white).

## 106. Updated store set live (2026-12-02)
Icon 74675467558125; previews Launch 115784782951290, Cosmic 131364795349559, Collect (rarity pedestals) 123235707622494, Mutations 77497695618643, Pets 89722163290961.

## 107. Collect thumbnail re-posed (2026-12-02)
User: the dinos were in weird positions doing silly things (T-Rex staring down at the camera with a foreshortened box head, Triceratops face lost in its frill, silhouettes overlapping so dinos looked like they were riding each other). Now two clear rows, every figure three-quarter facing the centre on its own pedestal, silhouettes on grey Common pedestals at the ends with the "?" above them. Live as preview 3: 111482075219218.

## 108. Block-art bait, slingshot, shop plinths and training pads (2026-12-02)
The thrown food, giant slingshot, shop stands and training pads were still the smooth pre-stud art.
- `voxel_items.py`: six baits built as chunky stud-voxel models with one bold silhouette each (red berry cluster with leaves, blue fish with a forked orange tail, meat-on-the-bone steak, speckled golden egg, see-through amber with a pixel mosquito, dark meteor drumstick with glowing purple veins), a block launch slingshot (TipL/TipR/PouchMark kept so the band rig still works) and the hand slingshot for the shop. Training pad voxelised from the old prop. 494-1678 tris each.
- Colours live in `VoxelConfig.ItemRoles` (shared by WorldBuilder and LaunchController).
- The bait you throw is now that model, welded to the flight part and tumbling, 5.5 studs across (the follow-cam sits ~80 studs back; the old 2.2-stud ball was a speck). Other players' launches show their bait too (`BaitId` in the plan and broadcast).
- Shop stands: studded blocks in the item's colour on a darker step; baits 3.4x and sat on the block, signs raised.
- Sculpt priority (`SCULPT_RANK`) lets thin parts (bands, bug, fins) claim voxels before the big masses.

## 109. Environment pass: pools, mounds, borders, Volcano glare (2026-12-02)
- Feature pools (swamp water, tar, lava, sand, ice) are now a surface inside a raised studded rim with stepped corners, plus lily pads / tar bubbles / glowing lava blobs / ice chunks breaking the surface. The old flat painted squares had no depth. Lava pools sit in black basalt lips; Volcano pools 22 -> 12.
- Two or three stacked studded mounds per area hug the walls (out of the flight lane); landings now stay 40 studs clear of the walls (CanyonMath.LandingPoint) so bait never lands inside one.
- Area borders blend: stud tiles of the previous area's floor scatter into the next one, thinning out.
- Volcano: the giant volcano props' lava streams are flat orange instead of neon (at that size neon bloomed into a solid wall of yellow/red glare); the crater lights, embers and lava pools carry the heat.
- Pools, geysers and scattered props check a per-floor footprint list so nothing overlaps.
- Budget: rims/mounds textured only on faces seen from the rim. Workspace ~10.7k instances, ~3.7k textures, ~4.4k parts (from ~3.6k parts / 2.7k textures after the phone trim; the new plinths, pads and pools account for it).

## 110. Wall details and per-area sky (2026-12-02)
- Each area's terraces get one signature detail (`WALL_DETAILS` in WorldBuilder, chosen by `WallDetail` in tBiomeLook): Jungle / Coral Coast two-step waterfall cascades with foam, Swamp / Redwood leafy vines, Tar Pits glossy tar ooze, Ice Age icicles, Crystal Caves glowing crystal clusters, Volcano two-step lava falls. Details hang outside the grass lip (inside it they read as slots in the wall). Plain colour, no stud textures, no collision or shadows.
- Area moods (`MOODS` in WeatherController): the camera's area blends its own lighting, atmosphere, colour grade and cloud colour/cover over the weather preset, easing across the last 25% of each area. Volcano ash-orange haze and grey smoke clouds, Crystal Caves dusky purple, Swamp misty green, Badlands warm, Coral Coast clear blue, Ice Age cold, Redwood forest-green haze. During weather events the area adds 30% on top, so Meteor Storm / Ice Age still read. ClockTime stays weather-driven.
- Crystal prop glow tints darkened (they bloomed to white in the dimmer purple light).
- Budget: ~5.1k parts, 3.8k textures, 11.4k instances; 60 fps in Studio. Vines / icicles thinned after a first pass hit 6k parts.

## 111. Phone check after the environment passes; crystal fixes (2026-12-02)
- Galaxy A06 simulator (705x338): 60 fps on the rim and through a full camera fly-through of all ten areas (worst single frame 30 ms); texture memory 67 MB; HUD and Welcome Back popup fit. One early sample read 15 fps right after load and didn't reproduce (60 fps with and without the canyon on re-runs), so it was Studio warming up, not the scene. Still unverified on a physical phone.
- Wall review: Coral Coast cascades and Redwood vines read well. Crystal Caves crystals were small shards flat on the wall (read as stray glowing bits): now 5-shard clusters standing on the ledges and leaning out. The big CrystalCluster props' neon glow darkened to 5E2CA8 (it bloomed into a magenta blob).

## 112. Shop icons, pets, meat-eater builds, secret Mythics, Launch thumbnail (2026-12-02)
- Shop icons: 6 bait and 9 slingshot icons re-rendered from the block models (`voxel_items.item_icon`), same studio look as the dino portraits; also set as the images on 13 Robux products (`set_product_icons.sh`). Amber Mosquito's bug is now a block-snapped pixel sprite painted on the gem (thin 3D parts vanished and it read as an eye).
- Slingshot tier colours moved into ShopConfig (`Color`): Crystal 3FB8F0 and Celestial FFC531 stands were white. Pebble pad teal 3FD9C2 (grey neon glowed white).
- Pets: Golden Baby Rex and Cosmic Pterodactyl have their own block portraits (AssetConfig `Pet_<Id>`; the card used a tinted species portrait); product images updated. Other pets already use the toy models and portraits.
- Asset 203785492 warning: already traced (#45) to the Rojo plugin's sound in Studio only, not the game. No change.
- Meat-eater builds (`hip` leg length and `chest` depth on toy_biped): long-legged slim raptors and Carnotaurus, low long Spinosaurus and Baryonyx, barrel-chested T-Rex and Giganotosaurus, deep-chested Allosaurus. 650-930 tris.
- Secret Mythic dino per area (Biome.Mythic, rarity weight 0.4 luck-boostable, 30x the area's Common income, sparkle aura, always the full Mythic celebration, Legendary badge): Dracorex, Concavenator, Kosmoceratops, Deinocheirus, Tsintaosaurus, Yutyrannus, Mamenchisaurus, Regaliceratops, Ceratosaurus, Hatzegopteryx. Kept out of Biome.Species so wildlife and area lists are unchanged; shown in the Index as "???" until caught. Index total 180 -> 240. Roll test: 0.45% in the Volcano at luck 1, ~1.9% at luck 5.
- Launch thumbnail uses the block slingshot and a block steak in flight (live as preview 1: 125174061055581).

## 113. ElevenLabs sound pass 2: area ambience, dino calls, game sounds (2026-12-02)
20 new sounds generated with ElevenLabs (eleven_text_to_sound_v3, one take each, ~17 credits each), saved in Assets/Exports/Audio and uploaded:
- Ambience per area (Amb_<BiomeId>, 20 s loops): Swamp, Tar Pits, Badlands, Coral Coast, Ice Age, Redwood, Crystal Caves, Volcano, Sky Islands. The rim and Jungle keep the original jungle loop. SoundController crossfades by camera position (eased over the last 25% of each area, like the sky moods); at most two loops audible, 0.2 volume at full; silent loops pause.
- Dino calls on the catch reveal (`SoundController:PlayCall`, pitched by size): Call_Small (Compy, Archaeopteryx), Call_Raptor (Velociraptor, Microraptor, Dilophosaurus, Concavenator), Roar (other theropods), Call_Honk (ornithopods, quadrupeds, Gallimimus, Therizinosaurus, Deinocheirus), Call_Bellow (sauropods), Call_Flyer (pterosaurs).
- Game sounds: Purchase (cash and Robux buys, pets), QuestComplete (quest claim), NewIndex (catch with a new Index entry), TrainTick (Power gain on a pad, at most 1/s), Meteor (meteor storm, throttled to one per 1.3 s), Rebirth.
Verified in Studio: all 20 load at full length, crossfade blends Jungle->Swamp and Volcano->Sky Islands, a real catch played the reveal + call with no errors.

## 114. Growth pass: D1, D7, playtime, sharing, buying (2026-12-02)

- **Playtime gifts** (`RetentionConfig.PlaytimeGifts`, `RewardsServer`): 8 gifts at 2/5/10/15/20/30/45/60 minutes, counted per UTC day so rejoining neither resets nor farms them. Gold "Gifts" button tops the right column with a countdown; the right column is now top-anchored so six buttons fit on short phones.
- **Daily reward:** auto-opens on join for returning players whose reward is ready (`PopupController`, after the player is idle). Claiming says "Come back tomorrow for X"; the screen shows tomorrow's reward and the next streak prize. Streak milestones (`StreakMilestones`): day 3 reroll, day 7 Loyal Raptor pet, day 14 5x luck 30m, day 30 Royal Brachio pet.
- **Index milestones** (`IndexMilestones`): 10 claims from 5 to 240 entries, pets at 50, 150 and 240. A progress strip with a Claim button sits above the Index grid; the Index button badges when one is ready.
- **Invite rewards** (`SocialConfig.Referral`, `ReferralServer`): a new player who joins from an invite (Roblox `ReferredByPlayerId`, at most 3 launches when they arrive) counts after 10 launches. Both get 2x luck 20m (inviter also a reroll); milestones at 1/3/5/10 friends with pets at 3 and 10. An offline inviter is credited through a ProfileStore message. Invite and Group HUD buttons now open a Friends & Group screen.
- **Group perks:** members get the Club Compy pet (granted when membership is seen) and a daily chest (cash + 2x luck 10m) on top of +10% cash.
- **Reward pets:** 8 new pets with an empty Price and a `Source`; the shop shows them locked with how to unlock. Reward pets only auto-equip when nothing is equipped. `RetentionServer:Grant` gained the `Pet` kind (already owned = 15 minutes of cash) and applies `Bonus` itself.
- **Buying:** starter pack popup once per session for up to 3 sessions after 12 launches; R$25 Lucky Start (one time); a daily deal rotating at UTC midnight, one buy per day (`DailyDeals`). The 5 new products have `Id = 0` until created on Roblox. Products can now set `OwnedKey` for one-time purchases.
- **Scheduled notifications** (`NotificationServer`, `NotificationConfig.Schedule`): on leave, DailyReady (18h+ later and after UTC midnight), ParkFull (when offline cash caps, if well before the daily one) and NewExclusive (if the rotation changes within 72h) are queued in a MemoryStore sorted map. Every server polls it each minute and claims each entry with UpdateAsync before sending; rejoining cancels the queue. Off until the message ids and the secret exist; never runs in Studio.
- **KPI floors** in `Docs/UPDATE_PLAN.md` now match the target screenshot (D1 10%, D7 1%, 15 min playtime); the plan was rewritten around a weekly big update plus small updates every 2–3 days.
Verified in a Studio playtest: every claim path (playtime, Index, group chest, daily with tomorrow preview, referral with dedupe and pet milestone, Lucky Start and deal once-only) granted correctly with no new console errors; Gifts, Friends, Rewards, Index, Offers and Starter Pack screens rendered.

## 115. Products created, weekend luck, notification script (2026-12-02)

- Created on Roblox with the API: Lucky Start (3738743134, R$25) and the daily deals Super Luck (3738743198, R$49), Reroll x3 (3738743209, R$79), Cash Crate (3738743216, R$49), Meteor Storm (3738743225, R$79), with icons. Ids are in `MonetizationConfig`.
- **Automatic weekend luck** (`WeatherConfig.Weekend`): server luck x2 from Saturday 00:00 to Monday 00:00 UTC, multiplied with admin/Mythic luck. The HUD chip reads "WEEKEND LUCK x2 · ends in ..." and an announcement fires when it starts. The Mythic blessing now checks admin luck only (`WeatherServer:GetAdminLuck`) so it still triggers on weekends.
- Notification messages could not be created: neither the `.env` key nor the Studio Assistant has `universe.notification-string:write`. `Tools/create_notifications.sh` creates all three once the key has it.
- Notification messages created via the API once the key had `universe.notification-string:write` (all experiences): DailyReady 546087a3-…, ParkFull f84c0224-…, NewExclusive 2962c38d-…

## 116. Launch QA pass: phones, tablets, popups, sound (2026-12-02)

Fresh-save playthrough plus Galaxy A06, iPhone 13, iPhone 17 Pro and iPad 10th gen in the Device Simulator.
- **UI scale ignored the top bar/safe area:** `UI.UpdateScale` used the full viewport, so on phones every screen was laid out ~17% taller than the usable area (the Shop ran off the bottom on a Galaxy A06). It now subtracts `GuiService:GetGuiInset()` and publishes `UI.RootSize`. Modals shrink to fit it, the left menu scales down to stay above the cash readout, and the right column wraps into a second column instead of covering the touch jump button.
- **Progressive HUD:** new players see Shop, Rewards, Index, Gifts. Quests and the limited-dino offer appear after the first catch; Passes, Invite/Group, Storm and Reroll after the tutorial; Rebirth at half the Volcano distance.
- **Popup pacing:** all automatic popups (favourite, group, notification opt-in, starter pack, daily reward, friends) share one slot: never mid-launch and at most one every 2 minutes. New players get the daily reward right after the tutorial; a one-per-session Friends nudge at 25+ launches while they've invited nobody.
- **Catch card:** routine repeat catches close after 2.5s (was 6s); new Index, mutated and Rare+ catches keep 6s.
- **Bug:** pressing F on a training pad fired the slingshot. F now trains on a pad, and launching is blocked while on one.
- **Sound:** Perfect bounce now louder than Good/OK (0.8 vs 0.55); no extra roar on Mythic and a softer fanfare (fewer stacked sounds); your own catches no longer play the "someone caught" ping and others' pings are limited to one per 3s; training tick every 3s at 0.15.
- **Events:** a "METEOR STORM IN 1 MINUTE!" announcement before each weather event.
- **Products:** all 36 products and 6 passes verified on Roblox (for sale, price matches config, image set). The limited-dino product was renamed "Limited Dino" (it was "Celestial Raptor", which would be wrong after the rotation changes).
- Still open: flight has no wind sound and the charge sound doesn't rise; there is no SFX-only mute.

## 114. What's New board and week-2 Dino Evolutions (2026-12-03)
- **What's New** (`Config/UpdateConfig.luau`, `Gui/Components/UpdateModals.luau`): a NEWS button (dot until opened) and a board with this update's highlights, the next big update with a live countdown and a teaser, the planned list, and a group button. Returning players get it once per update Id on join, after the daily reward, through the shared popup slot. Saved as `SeenUpdate`; `NewsOpened` analytics event. Players learn in-game why to come back, not only from group shouts.
- **Dino Evolutions** (week 2 roadmap, built ahead): 3 dinos with the same species, size and mutation merge into one of the next size; the chosen dino is kept and the 2 newest matches are removed. Server-checked `EvolveDino` remote, EVOLVE button + screen (ready groups first), `Evolve` event. Switched off in live servers until `UpdateConfig.Features.Evolve.ReleaseAt` is set (always on in Studio). Known tuning point: evolving lowers income slightly (3 Tiny = 1.5 vs 1 Normal) in exchange for 2 free slots.
- Studio QA admin button "3 Compys (evolve)".

## 115. Block-art UI restyle; moderation incident (2026-12-03)
- **Moderation:** the first block "2x Slingshot Power" icon (two zigzag lightning bolts side by side, image 127507195048059) was flagged by Roblox as the "SS" hate symbol and the owning account got a warning. It was never used in game. Its decal (135623910236074) is archived and the PNG deleted. Rule for all future art: **never two lightning bolts side by side, no crosses or spokes inside circles, no raised fists, no symbols that could read as hate or political emblems.** 2x Power is now one bolt on a round blue badge; the safe dial lost its spokes; the Muscle icon is a dumbbell.
- **Icons** (`Assets/Blender/scripts/voxel_icons.py`, `Assets/Exports/Icons/blocks`): all 20 HUD / pass icons rebuilt as stud-voxel models (bag, gift, target, book, star, meteor, potion, gear, wrench, cash, 2x cash, power, 2x power badge, crown, vault, dumbbell, speed boots, park) plus new NEWS (megaphone) and EVOLVE (arrow out of three eggs). AssetConfig `Icon_*` marked "-- block". Pass/product images on Roblox still use the older icons (not re-uploaded).
- **Studs on UI** (`UI.Studs`): every button face and window header gets a tiled stud pattern from `UIStudTile` (a transparent PNG with only each stud's highlight, rim and drop shadow, so it works over any colour), 18 px tiles on buttons, 22 px on headers, 35% transparent. Tinting the floor stud tile didn't work (it's opaque, so it only darkened).
- Checked on desktop and the Galaxy A06 simulator; no console errors.
- Store images: the 6 passes and 15 non-item products (storm, potions, cash packs, vault, gifts, pass gifts) now use the block icons too (`Assets/Exports/Icons/Icon_*.png` replaced, `set_monetization_icons.sh` re-run for those). Slingshot, bait and pet products were already block art.

## 116. Wildlife stutter, silent music, Triceratops / Stegosaurus / Spinosaurus rework (2026-12-03)
- **Stutter from the rim** was a bug, not network: roaming animals beyond 240 studs of the camera only updated 4x a second, and from the rim most of the floor is 250-450 studs away. DetailRange 520, far step 0.1 s (`CritterConfig.FarStep`). Verified: animals 266-349 studs away now move every frame.
- **Silence between launches** was a bug: a fade-out that finished late paused the main track after it had been told to play again (e.g. after a storm), and nothing restarted it. One live fade per sound (new fades cancel old ones, pause only if still wanted silent) plus a 3 s watchdog that restarts the expected track. Music is meant to play continuously (the genre norm), with the area ambience under it.
- **Triceratops** (`toy_trike`): barrel body, low head, frill tilted up and back with a scalloped rim, long brow horns and a nose horn thick enough to survive voxelisation (thin caps under one block wide vanished, which is why the old horns were specks).
- **Stegosaurus** (`toy_stego`): arched back peaking over the hips, small low head, shorter front legs, two alternating rows of broad kite plates (the old plates fused into one wall and read as a sail), visible 4-spike thagomizer.
- **Spinosaurus**: the sail now spans the whole back with an arch (it had shrunk to a post after the body was lengthened). Same code reshapes Ouranosaurus.
- Training animations kept: dino-themed workouts (bone lift, egg juggling, T-Rex arms, lifting a plush Compy) fit the playful tone.

## 117. Ten more dinos rebuilt (2026-12-03)
- **Horned family** shares `toy_trike` with a `style`: Protoceratops (small, no brow horns, beak and a plain frill), Styracosaurus (big nose horn and long frill spikes), Kosmoceratops (frill rim of curled hooks), Regaliceratops (crown of broad frill plates). Each one reads as a different animal from the side.
- **Kentrosaurus** uses `toy_stego` with `kentro`: plates on the front half that become long paired spikes over the hips and tail.
- **Ankylosaurus** (`toy_ankylo`): wide low body with bands of armour studs, side spikes and a big tail club.
- **Sauropods** (`toy_sauro`): Brachiosaurus (neck up, front legs taller, nasal crest), Diplodocus (long low neck and whip tail), Amargasaurus (double row of neck spines), Mamenchisaurus (very long upright neck with bands).
- Rule: any cap narrower than about half a block (radius under 0.2) disappears when voxelised, so horns, spikes and spines are at least 0.2.

## 118. Big theropods, duck-bills and bird-like dinos rebuilt (2026-12-03)
- **`toy_rex`** (T-Rex, Giganotosaurus, Yutyrannus): level back, a big head pushed forward on a thick neck, heavy thighs, a long tail balancing the head. T-Rex has a deep, wide skull and tiny arms; Giganotosaurus a longer, narrower skull, brow horns and back spikes; Yutyrannus a feather mane. The generic biped made them squat and upright.
- **`toy_hadro`** (Parasaurolophus, Corythosaurus, Tsintaosaurus, Iguanodon): now four-legged with high hips, a long level tail and the head held up on a curved neck. Each crest is one solid shape: a thick tube, a rounded helmet, a forward horn with a bulb, and Iguanodon's thumb spikes. They had stood upright like kangaroos with thin stair-step crests.
- **`toy_ornitho`** (Gallimimus, Therizinosaurus, Deinocheirus): long legs, long neck, small head. Gallimimus reads as an ostrich; Therizinosaurus has a pot belly, a feather coat and three huge scythe claws per arm; Deinocheirus has a tall sail-hump, a duck bill and long clawed arms.
- Models scale to `DinoConfig` Height, so Gallimimus went from 5 to 7.5 (its long neck had shrunk the body to about 1 stud wide).

## 119. Mid-size hunters and pterosaurs rebuilt (2026-12-03)
- `toy_rex` now takes presets (`REX_KINDS`: skull width and depth, snout length, arms, features), so Allosaurus, Carnotaurus, Ceratosaurus, Dilophosaurus, Cryolophosaurus, Baryonyx and Concavenator share the level-backed theropod body. Each keeps its own signature: brow horns and snout ridge, bull horns, a tall nose blade, twin crests and neck frill, a fan crest across the head, a long croc snout with hooked thumb claws, and a tall hip hump. T-Rex, Giganotosaurus and Yutyrannus were re-exported from the same code.
- Pterosaur wings are raised into a stronger V with a thicker leading edge; nearly flat wings read as thin lines from the side. Their `DinoConfig` heights went up by about 20% (Pteranodon 6, Quetzalcoatlus 12, Hatzegopteryx 13) so the taller wings don't shrink the bodies.
- Still on the old builder, and judged good enough for now: Compy, Velociraptor, Microraptor, Archaeopteryx, Pachycephalosaurus, Dracorex.

## 120. Last six dinos rebuilt; shorter weather cycle (2026-12-03)
- **`toy_raptor`** (Compy, Velociraptor, Microraptor, Archaeopteryx): a slim level body on long thin legs, an S neck with the head held forward, and a short, thick, stiff tail (a long thin tail read as a stick in game). Velociraptor has a long low snout, folded feathered arms, a raised sickle claw and a tail fan. Microraptor has half-open arm wings plus leg feathers. Archaeopteryx has a toothy beak, half-open wings and a feather fringe down its tail. Compy stays small and friendly.
- **`toy_dome`** (Pachycephalosaurus, Dracorex): level-backed, with a big skull and beak. Pachycephalosaurus has a huge round dome ringed by knobs; Dracorex a flat dragon head with a crown of swept-back spikes, snout knobs and back spikes.
- All 40 species are now on the dedicated builders; `toy_biped` and `toy_quad` are no longer used by the roster.
- **Weather cycle** shortened from 20 min (15 clear + 5 event) to 8 min (5 clear + 3 event). The wait felt too long. Events now run about 37% of the time instead of 25%, so mutation odds are boosted more often. The purchased Meteor Storm still lasts 5 min. Keep an eye on whether that product sells now that free storms are frequent.

## 121. Pre-launch QA pass: odds, economy, Evolve, camera (2026-12-03)
Simulated with the real `CatchRoller` and config tables in Studio (40k rolls per luck level; a 2-hour progression sim with 40% training / 60% launching, greedy shopping), then played as a fresh save on the Galaxy A06 simulator.
- **Mutations were the norm, not a treat.** With full luck on every roll, ~95% of mid-game catches were mutated and a "secret" Mythic came every 23-36 launches (~5 min). Added `DinoConfig.LuckPower` (luck^power per roll: Mythic 0.5, Size 0.6, Mutation 0.4; species Rare/Legendary keep full luck) and cut the Mythic base to 0.25%. Now: mutated 15% at start to 47% with Meteor Meat; Mythic 1 in 440 at start to ~1 in 150; Cosmic about 1 in 1,000 at start (the pitch) to 1 in 300. Storms still feel big (Meteor Storm at Steak: 18% Normal). The reroll odds shown in the shop use luck 1, so they're unchanged.
- **Economy:** slingshot tiers now land as each area opens (Swamp 2 min, Tar Pits 7, Badlands 12, Coral 19, Ice Age 35, Redwood ~52, Volcano ~110). The sim reached the Volcano with 20-30x the 20B rebirth cost, so `Rebirth.BaseCost` is now 100B. A player earning at half the sim's rate still has ~180B there. Known gap: after the last slingshot (~80 min) there's nothing to buy until rebirth; a 10th slingshot or a cash sink would help in a later update.
- **Evolve lowered income** (3 Tiny = 1.5 became 1 Normal = 1.0). Evolved dinos now carry `Evolved = true` and earn `DinoConfig.EvolveIncomeBonus` (1.5x), so evolving never earns less and still frees 2 slots. The modal text says so. The feature is still switched off until week 2.
- **Camera after a catch** came back facing wherever the reveal left it (often sideways), and since aim follows the camera, the next launch went into the wall. `LaunchController` now restores the pre-launch view when the flight ends (verified: identical look vector before and after).
- Your own "<you> caught a ..." toast no longer shows to you; it covered the top of your reveal card on phones. Other players still see it.
- Checked at phone size: spawn HUD, first launch and FTUE hints, reveal card, Shop and Index. No game errors in the console.

## 122. Weights: a late-game cash sink; old arm icon replaced (2026-12-03)
- **Gap:** the QA sim had nothing to buy from the last slingshot (~75-80 min) until rebirth at the Volcano (~110 min), so cash piled up with no use.
- **Weights** shop track (fifth Shop tab, cash only): Bare Hands 1x, Stone 1.2x (3B), Bone 1.4x (12B), Amber 1.65x (40B), Obsidian 1.95x (120B), Meteor 2.3x (400B), multiplying training gain (`TrainingServer`). Power is the late-game gate, so the purchase speeds up the current goal. Reset on rebirth like slingshots and bait (rebirth text updated). The Shop badge counts it. No Robux skip: developer products can't be deleted, so none were created.
- **Sim:** purchases now land at ~47-75 min; the Volcano moves from ~110 to ~88-100 min; players arrive a little short of the 100B rebirth, which gives a short savings goal after the Volcano. Weights 6 (400B) is mostly for later runs, where rebirth income bonuses apply.
- Verified in Studio (Studio-only `QA_Cash` admin action, 1T): all tiers buy in order, owned tiers are refused, cash drops by exactly 575B, training on the Pebble pad ran at 1 x 2.3 x 2 (Double Power pass on the test account), and the tab shows each tier's tinted dumbbell.
- **Icon fix found while doing this:** the uploaded `Icon_Muscle` (the TRAIN button) was still the old flexed arm, which the moderation rule in #115 says to avoid. The builder had been changed to a dumbbell but the image was never re-uploaded. Now replaced with the block dumbbell; `Icon_Weights` is a white version tinted per tier.

## 123. Store icon and thumbnails v5 live (2026-12-03)
- Re-rendered with the rebuilt dinos (`thumbs_v5.py`, output `Assets/Exports/Thumbnails/v5`). The new T-Rex is about 2.3x as long as it is tall, so the Icon, Cosmic, Mutations and Pets shots were re-framed (head in frame, players not covered). The icon no longer uses `toy(jaw=)`, which detached the new jaw; the mouth is open in the model.
- Set via `set_place_media.sh`. Icon image 76012206125673; previews (Launch, Cosmic, Collect, Mutations, Pets): 74382258627419, 73238171790951, 70711963412246, 100949600789043, 127338196739731.
- Previous (v4) for rollback: icon 74675467558125; previews 125174061055581, 131364795349559, 111482075219218, 77497695618643, 89722163290961.

## 124. First-session fixes from launch data (2026-12-07)

Launch data (3–6 Dec): D1 ~2%, 4–6 min playtime, 51% of sessions under 2 minutes, EnclosureFullChoice 2,298 times for 188 players.
- **Park-full is automatic:** keep the better dino, sell the other; the catch card adds "replaced your X" or "park full, sold for $Y". The choice card is opt-in (Settings.AskWhenFull, "Ask when park full" toggle); the old AutoReplace setting is retired.
- **Bigger park:** slot tiers 10/12/14/16/18/22 (were 6/8/10/12/15/18), same prices.
- **First two minutes:** catches 2–4 pick a species not yet found in the landing area; catch 5 is Golden (first mutation).
- **Tutorial funnel:** the Analytics Query API can't read the built-in onboarding funnel, so each new FTUE step is also logged as a regular funnel "FTUE" (FTUEServer, only when the saved step advances). Tools/AnalyticsReport.ps1 now reports players per FTUE step. Data starts with the next publish.
Verified in Studio from a fresh save: Velociraptor, Parasaurolophus, Compy (all NEW), then Golden on catch 5; with a full park the catch replaced the weakest Compy with no card.

## 125. Charge-up and flight wind sounds (2026-12-07)

Two new ElevenLabs sounds (eleven_text_to_sound_v3, one take each, 17 credits each), in Assets/Exports/Audio and uploaded to the group:
- **ChargeStretch** (106977166014411, 4 s): a slingshot band stretching. It plays while charging, and `SoundController:SetChargeLevel` raises its pitch from 0.9 to 1.25 with the charge. It replaces the old one-shot Charge sound and stops on release.
- **Whoosh** (129735043856201, 5 s loop): flight wind. It starts at launch, follows the arc through `SetWind(sin(pi*alpha))` (volume 0.12–0.42, pitch 0.85–1.15, loudest at the top of the arc), and fades out over about 0.25 s at landing so the impact reads cleanly. A token stops a late fade from cutting the next flight.
Verified in Studio: the stretch pitch rose 0.99→1.25 while held, and the wind went 0.29→0.42→0.03 across a flight and stopped after landing.
