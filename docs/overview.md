# Keeper of the Light — Project Overview

> Working title. Pixel-art, casual idle RPG for iOS with a full story campaign.

## Pillars

1. **Idle RPG, casual sessions.** The hero fights automatically, including while the app is closed (capped offline earnings). The player's job is to make the hero stronger and open loot.
2. **A real story.** A 9-arc campaign (27 chapters, ~270 stages) about legacy, a fallen hero and uniting divided races. See [`story-bible.md`](story-bible.md).
3. **Unity is the mechanic.** Race gear, Discord/Concord bonuses and race Trust make the story's message — *don't carry the light alone* — something the player feels in their stats. See [`systems/races-gear-trust.md`](systems/races-gear-trust.md).
4. **Fully offline.** Like Stardew Valley: no account, no server, playable anywhere.
5. **Fair optional purchases.** Packages of power-ups, items and cosmetics. Every wall is passable for free with patience.

## Decisions so far

| Topic | Decision |
|---|---|
| Genre | Idle RPG with loot (inspired by Legend of Mushroom, Forge Master, Capybara Go!, Super Snail) |
| Art | Pixel art |
| Platform | iOS first |
| Connectivity | **Strictly offline.** Nothing connects except the Apple purchase sheet. No ads, no analytics, no backend. |
| Monetization | In-app purchases only (StoreKit 2, on-device transaction verification) |
| Orientation | Portrait, one-handed. Battle on top ~40%, menus on bottom ~60%. |
| Companions | Give **passive bonuses only** (do not fight). Bonus strength scales with that race's Trust. |

## Core loop

```
Hero auto-fights waves ──► Earns gold, Lamp Oil and drops
        ▲                              │
        │                              ▼
Push to the next stage ◄── Upgrade stats, Lantern Reveal (loot), equip race gear,
        │                   complete race quests (Trust), rebuild Wickhaven
        ▼
Boss every 10 stages ──► Can't win? Upgrade, or do race quests for Trust buffs
```

## Main systems (unlock order follows the story)

| Arc | Unlocks |
|---|---|
| 1 | Stats, **Lantern Road** (passive map), **Lantern Reveal** (loot), village (Wickhaven) |
| 2 | **Light Arts** (skills), **race Trust & quests**, first companion, build loadouts |
| 3 | **Wisps** (pets), **Lenses** (skill modifiers) |
| 4 | **Rekindle** (prestige reset), **Oaths** (specializations) |
| 5 | Gear upgrades and affix crafting at Kara's forge |
| 6 | Aldric as a second playable hero (Memory mode) |
| Post-story | Night+ difficulty replays, endless Shadow Rifts, collections |

## Offline constraints (summary)

- **Offline earnings** use the device clock: capped at 8 h (24 h with VIP); clock moving backwards pauses timers.
- **Story, Trust and passes are tied to progress, not dates**, so changing the clock gains nothing important.
- **Notifications** are scheduled locally on the device (Flick's messages).
- **Events** (Festival of Lanterns, Longest Night, Aldric's Day) are built into the app and keyed to the calendar; new ones ship with app updates.
- **Open question:** allow iCloud save sync? It is run by Apple and protects purchased consumables on reinstall.

## Documents

- [`story-bible.md`](story-bible.md) — world, races, characters, hidden truth, 9 arcs, ending, Part 2 teaser
- [`systems/races-gear-trust.md`](systems/races-gear-trust.md) — race gear, Discord/Concord, Trust and race quests, companions
- [`systems/hero-builds.md`](systems/hero-builds.md) — hero builds: attributes, six elements and reactions, the Lantern Road passive map, Light Arts, Lenses, Oaths, uniques, example builds
- [`script/`](script/README.md) — full dialogue script for all 9 arcs, journal pages, notifications
- [`characters/`](characters/README.md) — character sheets, pixel art direction, race design language, villains and all 27 bosses
