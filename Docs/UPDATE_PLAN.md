# Slingshot For Dinosaurs: update and live-ops plan

The working plan for post-launch updates. Claude (or anyone on the team) should read this before planning an update, then update the **Log** at the bottom after shipping one.

**The rhythm:** one **big update every week** (Thursday) and a **small update every 2–3 days** in between (Monday and Saturday). Every update, big or small, gets a group shout and a new code.

## 1. KPI targets

Check them weekly with `powershell -NoProfile -ExecutionPolicy Bypass -File Tools/AnalyticsReport.ps1 -Days 14`. The report lands in `Docs/Analytics/`.

| Metric | Launch floor | Good | Great | Report column / source |
|---|---|---|---|---|
| D1 retention | 10% | 20% | 30%+ | `D1 ret.` |
| D7 retention | 1% | 4% | 8%+ | `D7 ret.` |
| Playtime per DAU | 15 min | 25 min | 40 min+ | `Playtime/DAU (min)` |
| Avg session | 8 min | 14 min | 20 min+ | `Session (min)` |
| Playthrough rate (store page to play) | top 50% | top 25% | top 10% | Creator Dashboard > Discovery |
| Payer conversion | 0.5% | 1.5% | 3%+ | `Payer CVR` |
| ARPDAU (R$) | 0.5 | 1.5 | 3+ | `ARPDAU` |
| Onboarding: Joined to FirstCatch | 80% | 90% | 95%+ | Onboarding funnel |
| Onboarding: FirstCatch to FirstUpgrade | 35% | 50% | 65%+ | Onboarding funnel |
| Purchase prompt to success | 15% | 25% | 35%+ | Purchase funnel |

Retention and growth systems to read in the report (custom events): `DailyClaim`, `StreakMilestone`, `PlaytimeGift` (value = minutes), `IndexMilestone`, `GroupChest`, `InviteSent`, `ReferralCredited`, `StarterOfferShown`, `QuestComplete`.

### Decision rules (what to fix first)

1. **Joined to FirstCatch under 80%:** FTUE problem. Check the GuideController arrow, the launch button size on phones, and load time (`[WorldBuilder] assets ready in` should be under 3 s).
2. **D1 under 10% but onboarding fine:** the first-session goal or the reason to return is unclear. Check `PlaytimeGift` counts (do players reach the 10- and 15-minute gifts?), `DailyClaim` with streak 2, then tune the NextGoal bar, early biome distances (`DinoConfig` MinMeters) and first shop prices (`ShopConfig`).
3. **D7 low, D1 fine:** not enough to come back for. Ship content (new species or area), refresh the quest pool, check `StreakMilestone` 3/7 counts and `IndexMilestone` counts, and run a weekend event.
4. **Playtime low:** check which `PlaytimeGift` minutes most players stop at. Move a juicier gift just past that point (`RetentionConfig.PlaytimeGifts`), and check `BiomesReached` for an area where players stall.
5. **Invites low (`InviteSent` under 2% of DAU):** raise `SocialConfig.Referral.PerFriendReward`, or move a pet to the 1-friend step.
6. **Payer CVR low, purchase funnel fine:** offers aren't seen. Check `StarterOfferShown`, `OfferOpened` and `ProductViewed`; try `MonetizationConfig.StarterOffer.AfterLaunches` lower, or reorder `DailyDeals`.
7. **Purchase prompt-to-success low:** price or value problem. Change one thing at a time (price, or what's in it) and keep it for at least 3 days.
8. **Ad campaign D1 below organic D1:** the ad creative mis-sells the game. Change the thumbnail or creative before raising spend.

Change **one lever per area per week** so its effect can be read in the data.

## 2. What's in the game for each metric

| Metric | Systems (config) |
|---|---|
| D1 | Daily reward auto-opens on join (`PopupController`), "come back tomorrow for X" after claiming, tomorrow + next streak prize shown in Rewards, offline cash, notifications for "daily reward ready" and "park full" |
| D7 | 7-day streak + milestones at day 3/7/14/30 (`RetentionConfig.StreakMilestones`, pets at 7 and 30), Index milestones with pets (`IndexMilestones`), weekly quest, limited dino rotation, rebirth |
| Playtime | Playtime gifts at 2/5/10/15/20/30/45/60 minutes per day (`PlaytimeGifts`), 20-minute weather cycle, daily quests |
| Sharing | Invite rewards for both players + pets at 3 and 10 friends (`SocialConfig.Referral`), +10% luck per friend in the server |
| Group | Members get +10% cash, the Club Compy pet and a free chest every day (`SocialConfig.GroupChest`) |
| Buying | Starter pack popup (`StarterOffer`), R$25 Lucky Start, a rotating daily deal (`DailyDeals`), passes, gifts, limited dino |

## 3. Weekly calendar

| Day | Size | What |
|---|---|---|
| Monday | small | Run the analytics report, pick the week's focus with the decision rules. **Small update:** new code + quest pool or daily deal tweak. Group shout. |
| Tue–Wed | | Build the big update. Playtest in Studio, check the console, phone-size screenshots. |
| Thursday | **BIG** | **Big update** (headline from section 5). Update the game title tag ("[UPDATE]") and description, new code, group shout, Discord, notification if relevant. |
| Saturday | small | **Small update:** weekend event (2x luck runs automatically every weekend, `WeatherConfig.Weekend`; add something on top, a limited bait, a new limited dino week). **Admin Abuse hour** at the same time every week (announce Thursday): server luck x5, 2 Meteor Storms, a Rare Spawn. Group shout. |
| Sunday | | Read weekend data: event joins, peak CCU, revenue. |

**Small update menu** (pick one each time, rotate so it never feels the same): new code · new quest in `QuestPool` · new `DailyDeals` entry · weekend luck event · limited bait for 3 days · balance pass (cheaper next area) · new playtime gift tier · new pet in the shop · a new Index milestone · new mutation odds during an event.

## 4. Limited dino calendar

These rotate automatically (`MonetizationConfig.ExclusiveRotation`, 14-day windows). Announce each in the update notes and the group shout. Opted-in players get the "NewExclusive" notification once its message id is set (section 7).

| Window (UTC) | Limited dino |
|---|---|
| now to 2026-12-07 | Celestial Raptor (Huge Cosmic Velociraptor) |
| 2026-12-07 to 2026-12-21 | Magma King Rex (Huge Magma T-Rex) |
| 2026-12-21 to 2027-01-04 | Frost Brachio (Big Frost Brachiosaurus): Christmas window |
| 2027-01-04 to 2027-01-18 | Toxic Spino (Huge Toxic Spinosaurus) |
| 2027-01-18 to 2027-02-01 | Golden Trike (Colossal Golden Triceratops) |
| then repeats | Add new entries to `List` to extend; never reorder past entries, or owned dinos shift windows. |

Option once D7 data exists: move to 7-day windows (`PeriodDays = 7`) so every Saturday small update brings a new limited dino. Only change it on a window boundary, and add more entries first.

## 5. Big update roadmap (first 8 weeks after launch)

Every area up to Sky Islands is already in the game. Each week has one headline, chosen by what the data says (section 1); swap the order if a metric is failing.

| Week | Big update (Thursday) | Small updates (Mon / Sat) |
|---|---|---|
| 1 (launch) | Launch + LAUNCH code | Hotfixes only. Watch funnels daily. Sat: first Admin Abuse hour. |
| 2 | **Dino evolutions:** merge 3 of a kind into the next size (**built, switched off**: set `UpdateConfig.Features.Evolve.ReleaseAt`) | Mon: new code. Sat: Evolve/Merge daily quests + weekend 2x luck. |
| 3 | **Christmas event:** snow skybox, Gingerbread bait, Christmas Index page with a pet milestone | Mon: "Gift a pass" banner. Sat: Frost Brachio limited window starts (notification). |
| 4 | **Area 11: Frozen Peaks** (3 species + secret Mythic) and a new slingshot/bait tier | Mon: new daily deals. Sat: Ice Age weather twice as often for the weekend. |
| 5 | **Park visits:** visit and like friends' parks, "most liked park" board | Mon: social quest ("Visit a friend's park"). Sat: invite reward doubled for the weekend. |
| 6 | **Trading** (only if D7 ≥ 4%; otherwise a second content week) | Mon: trade-safe audit. Sat: limited bait. |
| 7 | **Clans:** team up for a shared clan Index with clan rewards | Mon: new code. Sat: clan weekend event. |
| 8 | **Season 1 pass** (free + premium track, 30 days) | Mon: price review against 6 weeks of data. Sat: season kickoff event. |

## 6. Group, ads and acquisition

### Group posting schedule ("Blue Chip Games", 144483796)

| When | Post |
|---|---|
| Thursday (big update) | Shout: what's new + the code. Example: "🦖 NEW: Dino Evolutions! Merge 3 dinos into a bigger one. Code: EVOLVE for 2x luck!" |
| Monday (small update) | Shout: the new code and this week's limited dino. |
| Saturday | Shout 1 hour before Admin Abuse: "Admin Abuse in 1 hour! 5x luck + Meteor Storms. Join now!" |
| Every new limited dino | Shout with the dino's name and how long it stays. |

Group description (set in the group settings): "Official group for Slingshot For Dinosaurs! Members get +10% cash, the exclusive Club Compy pet and a FREE chest every day. Codes are posted here first."

### Ads and links

* **Sponsored ads (Roblox Ads Manager):** start at $10–20 a day once D1 is at least 15% organically. The report pulls `SponsoredAdsSpendUsd` and `SponsoredAdsClicks` by campaign, and D1 by `AcquisitionSource`. Scale a campaign only if its D1 is within 80% of organic D1.
* **External links (TikTok, YouTube, Discord):** always use a launchData tag so joins are attributed in our own events:
  `https://www.roblox.com/games/start?placeId=112349951625680&launchData=src%3Atiktok%3Acampaign1`
  The format is `src:<source>:<campaign>`. The report shows avg session minutes per source (`SessionEnd`, CustomField1).
* **Thumbnails and icon (playthrough rate):** test 2–3 at a time with the Roblox thumbnail/icon tests once there's traffic. Keep the winning style: chrome/pink logo top-left, cheering avatars, a giant mutated dino.

## 7. Pending setup (do when unblocked)

- [ ] **Notifications secret:** the 3 scheduled messages exist (ids in `Config/NotificationConfig.luau`). Sending needs the `NotificationsKey` Roblox Secret (an Open Cloud key with `user.user-notification:write`); without it nothing is queued.
- [ ] **Maturity questionnaire:** complete it so the rating can be All Ages / 9+ (13+ hides the game from most of the target audience).
- [ ] **Badges:** add the API key permission `legacy-badges` (create/manage) for this universe, then run `bash Assets/Blender/scripts/create_badges.sh` and paste the ids into `Config/BadgeConfig.luau`.
- [ ] **Group description:** paste the text from section 6.
- [ ] **Analytics alerts:** once the game has live traffic, add `universe.analytics.alert:write` to the key and run `bash Tools/create_alerts.sh`.
- [ ] **Auto-translation:** turn it on in Creator Dashboard > Localization.

## 8. Update checklist (every release)

1. Change only what the plan says. Note config changes in `Docs/DECISIONS.md`.
2. Studio playtest: no new console errors, phone-size screenshot of any new UI.
3. New analytics events added to `Config/AnalyticsConfig.luau` (unknown names are dropped with a warning).
4. New products: create them with the API and add them to `MonetizationConfig`, never with a 0 id in live servers.
5. Commit and push, publish, update the description, shout, and add a code.
6. Next Monday: run the report and write the result in the Log below.

## 9. Log

| Date | Update | Result after 1 week |
|---|---|---|
| 2026-11-22 | Pre-launch: gifting, limited rotation, notifications, badges (pending ids), friend invites + luck, group perk, music, favourite prompt, session analytics | (launch pending) |
| 2026-12-02 | Pre-launch growth pass: playtime gifts, daily reward auto-open + tomorrow preview + streak milestones, Index milestones, invite rewards, group chest + pet, 8 reward pets, Lucky Start, daily deal, starter pack popup, scheduled notifications, automatic weekend 2x luck, Lucky Start + 4 daily deal products created | (launch pending) |
| 2026-12-02 | Pre-launch art + content pass: block-art dinos (all 30 reworked, meat-eaters given distinct builds), 10 secret Mythic dinos (one per area, Index now 240), block bait / slingshots / shop stands / training pads, environment pass (rimmed pools, mounds, wall details, per-area sky moods), store icon + 5 thumbnails, 20 ElevenLabs sounds (per-area ambience, dino calls, purchase/quest/index/training/meteor/rebirth) | (launch pending) |
| 2026-12-03 | What's New board (NEWS button, auto-opens once per update for returning players, countdown to the next update, planned list, group button; `Config/UpdateConfig.luau`). **Week 2 Dino Evolutions built and switched off** (`UpdateConfig.Features.Evolve.ReleaseAt = 0`; always on in Studio) | (launch pending) |

### How to ship an update with the board

1. Edit `Config/UpdateConfig.luau`: bump `Id`, set `Title`, `Date`, `Items` to what shipped, set `Next` (title, `At` = unix UTC time of the next big update, teaser) and `Planned`.
2. For a pre-built feature, set its `Features.<Name>.ReleaseAt` to the update's unix time (e.g. Evolve for week 2). It switches on by itself at that time, no republish needed after the first publish.
3. Returning players get the board once on their next join (after the daily reward); everyone sees the NEWS dot until they open it. Read `NewsOpened` in the report to see how many saw it.

### Week 2 (Dino Evolutions) is ready

Merge 3 dinos of the same species, size and mutation into one of the next size (Tiny → Normal → Big → Huge → Colossal). EVOLVE button + screen, server-checked (`EvolveDino` remote), `Evolve` analytics event. To ship: set `Features.Evolve.ReleaseAt`, update the board, shout "NEW: Dino Evolutions!". **Tune before shipping:** three Tiny dinos earn 1.5x a Normal one, so evolving trades a little income for 2 free park slots; if players don't evolve, give the evolved dino a bonus (e.g. a free mutation roll) or raise the size cash multipliers. The Saturday follow-up adds Evolve quests to `QuestPool` (Track "Evolve" needs a `RetentionServer:Track` call in the EvolveDino handler).
