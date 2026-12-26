# Keeper of the Light — Project Overview

> Working title. Pixel-art, casual idle RPG for iOS with a full story campaign.

## Pillars

1. **Explore and fight by hand.** The player walks Lio around a top-down world and talks to NPCs (like Pokémon or Stardew Valley), and fights in real time right on the map: move, attack, cast Light Arts. Monsters rise out of their nests when Lio steps into the nest's zone. The build decides how hard he hits; VIP adds an auto-attack button. See [`systems/combat.md`](systems/combat.md). An idle layer, **the Vigil**, keeps earning in the background and while the app is closed. See [`systems/overworld.md`](systems/overworld.md).
2. **A real story.** A 9-arc campaign (27 chapters, ~270 stages) about legacy, a fallen hero and uniting divided races. See [`story-bible.md`](story-bible.md).
3. **Unity is the mechanic.** Race gear, Discord/Concord bonuses and race Trust make the story's message — *don't carry the light alone* — something the player feels in their stats. See [`systems/races-gear-trust.md`](systems/races-gear-trust.md).
4. **Fully offline.** Like Stardew Valley: no account, no server, playable anywhere.
5. **Fair optional purchases.** Two currencies: **gold** (earned) and **diamonds** (rare drops, or bought in packs). Real money buys only **diamond packs** and **VIP** (one-time Pass: offline cap 8 h → 16 h; Monthly subscription: the same plus daily diamonds); gear and cosmetics are never sold. Every wall is passable for free. See [`systems/economy.md`](systems/economy.md).

## Decisions so far

| Topic | Decision |
|---|---|
| Genre | Exploration action RPG with real-time combat and an idle layer (idle side inspired by Legend of Mushroom, Forge Master, Capybara Go!, Super Snail; exploration by Pokémon and Stardew Valley) |
| Controls | Exploring: tap-to-move or floating joystick, talk to NPCs. **Fighting: the player controls movement, attacks and Light Arts** (two thumbs: joystick left, attack and Art buttons right). **VIP Monthly and VIP Lifetime** get an **auto-attack** button: Lio attacks and casts by himself while the player still moves him. See [`systems/combat.md`](systems/combat.md). |
| Hero | The player **names the hero** and picks **Male or Female** on a new save (defaults Lio / Lia). Same story, lines and outfits for both. Name (a–z, up to 20 letters, no word filter, can't match an NPC's name) and look are settled for that save; a new game is the only way to change them. The hair is a separate layer: its style and colour can be changed in the save, on either look. Docs say "Lio" for short. See [`characters/main-cast.md`](characters/main-cast.md#the-players-hero). |
| Builds | Six classes (Knight, Breaker, Assassin, Archer, Mage, Artificer). Mastery points for **two classes per save**, no respec; new builds = new save. Race Trust boosts the classes tied to that race. |
| Saving | At lantern posts. 5 free save slots. A **Legacy** start (skip seen cutscenes, +XP) after finishing the story. |
| Time | In-game day/night clock (24 real minutes per day). |
| Art | Pixel art |
| Platform | iOS first |
| Connectivity | **Strictly offline.** Nothing connects except Apple's own services (the purchase sheet, and iCloud save sync if the player has it on). No ads, no analytics, no backend. |
| Monetization | In-app purchases: **diamond packs** (consumables), **VIP Lifetime** (one-time: offline cap 8 h → 16 h and the auto-attack button) and **VIP Monthly** (auto-renewing subscription: the same plus daily diamonds). StoreKit 2 with on-device verification. Diamonds buy Radiant gear and talismans in game. No ads. |
| Orientation | Landscape (since 2026-12-26). The phone lies on its side, a thumb at each end: the joystick left, the buttons right. Fights happen on the same map, with the combat buttons in place of the menus. |
| Companions | Give **passive bonuses only** (do not fight). Bonus strength scales with that race's Trust. |

## Core loop

```
Explore a region ──► Talk to NPCs, take quests, find secrets
       │                         │
       ▼                         ▼
Step into a nest's zone ──► Fight (real time) ──► Nest cleansed, area lights up
       │
       ▼
Boss lair too hard? ──► Improve the build: Vigil rewards, gear, Mastery tree,
       ▲                 Trust (class affinity), meals, forging, gems
       └──── come back stronger ◄────┘

Meanwhile, always: the Vigil (idle wave ladder) earns in the background and offline.
```

## Main systems (unlock order follows the story)

| Arc | Unlocks |
|---|---|
| 1 | Overworld (walk, talk), Wickhaven, **the Vigil** (idle, Ch 3), stats, **Mastery tree** (Hearth), **loot drops**, Hob's smithy (**forging** and **gems**), **gold and diamonds**, Marlo's Glimmer Cart (Radiant gear, talismans), belt potions; field abilities Light, Vault |
| 2 | **First class path** (Ch 5), **Light Arts** (skills), **race Trust & quests**, first companion, followers, cooking and brewing, **class item sets**, field ability Grow |
| 3 | **Lenses** (skill modifiers), field ability Swim |
| 4 | **Second class path** and **Rekindle** (Ch 12), field ability Push |
| 5 | Kara's forge (forging past +10), field ability Mine |
| 6 | Aldric as a second playable hero (Memory mode) |
| Side system | **Pets** after Ch 3 (June's Hatchery); slots unlock by Lio's level, not chapters |
| Post-story | Night+ difficulty replays, endless Shadow Rifts, collections |

## Offline constraints (summary)

- **Offline earnings** (the Vigil) use the device clock: capped at 8 h (16 h with VIP); clock moving backwards pauses timers.
- **Story, Trust and passes are tied to progress, not dates**, so changing the clock gains nothing important.
- **Notifications** are scheduled locally on the device (Flick's messages).
- **Events** (Festival of Lanterns, Longest Night, Aldric's Day) are built into the app and keyed to the calendar; new ones ship with app updates.
- **iCloud: yes, optional.** If the player has iCloud on, saves sync through their own iCloud (run by Apple, no game server), and the diamond wallet lives in iCloud Keychain. This protects saves and purchased diamonds on a new phone or reinstall. A Settings toggle turns save sync off.

## Documents

- [`story-bible.md`](story-bible.md) — world, races, characters, hidden truth, 9 arcs, ending, Part 2 teaser
- [`systems/races-gear-trust.md`](systems/races-gear-trust.md) — race gear, Discord/Concord, Trust and race quests, companions
- [`systems/progression.md`](systems/progression.md) — level and XP curve, level targets per chapter, XP sources, Mastery-point timing, attribute growth
- [`systems/class-paths.md`](systems/class-paths.md) — full node-by-node Mastery tree branches for all six classes
- [`systems/items.md`](systems/items.md) — hero items: slots, weapon and armor bases, rarity, affixes, 60 Storied items, drop sources, item level, forging and gems
- [`systems/item-sets.md`](systems/item-sets.md) — 36 class item sets (6 per class) with 2- and 4-piece bonuses
- [`systems/drops.md`](systems/drops.md) — every drop chance in one place: kill model, gear drop rates, rarity by monster level, set pieces, gems, eggs, diamonds, expected results per arc
- [`systems/economy.md`](systems/economy.md) — the two currencies (gold and diamonds), gold sources and sinks, diamond drop rates, diamond packs, Radiant gear at Marlo's Glimmer Cart
- [`systems/consumables-and-quest-items.md`](systems/consumables-and-quest-items.md) — potions (belt, tonics, brews), brewing, quest items and keepsakes
- [`systems/pets.md`](systems/pets.md) — pets (side system, outside the story): eggs from monsters by rarity, random species incl. Wisps, rarity-rolled stats, fusing, June's Hatchery
- [`systems/combat.md`](systems/combat.md) — real-time combat: two-thumb controls, class attacks, VIP auto-attack, nests and trigger zones (leash and reset), monster archetypes and telegraphs, the animation work list
- [`systems/overworld.md`](systems/overworld.md) — overworld: controls, map list, shadows on the map, the Vigil, NPCs and day/night, cooking, saving, field abilities, Wickhaven
- [`systems/hero-builds.md`](systems/hero-builds.md) — hero builds: six classes, the Mastery tree (two paths per save), class affinity from race Trust, dual-class titles, elements and reactions, Light Arts, Lenses, gear
- [`script/`](script/README.md) — full dialogue script for all 9 arcs, journal pages, notifications
- [`characters/`](characters/README.md) — character sheets, pixel art direction, race design language, villains and all 27 bosses
