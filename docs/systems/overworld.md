# Overworld: Explore, Talk, Auto-Battle

> Status: draft v0.1. Numbers are placeholders.
> Related: [`hero-builds.md`](hero-builds.md), [`races-gear-trust.md`](races-gear-trust.md), [`../script/README.md`](../script/README.md).

## Decision

| Topic | Decision |
|---|---|
| **Movement** | The player **walks Lio around a top-down world** (towns, routes, dungeons) like Pokémon or Stardew Valley. |
| **NPCs** | Lio **talks to NPCs in person**: quests, gifts, shops, Trust scenes, chatter that changes every chapter. |
| **Combat** | Stays **auto-battle**. Touching a shadow on the map starts a battle that Lio's build fights by itself. |
| **Idle** | Stays, as a separate layer: **the Vigil**, an endless wave ladder that runs in the background and while the app is closed. |
| **Orientation** | **Portrait**, one-handed. |

**Why this mix:** the overworld gives the story a place to live (you *walk past* the gate opening, the statue cracking, Biscuit asleep on the porch), while auto-battle and the Vigil keep the idle economy, the build system and monetization intact.

---

## 1. Three layers

| Layer | Player does | Runs offline? | Purpose |
|---|---|---|---|
| **Explore** | Walks, talks, solves small puzzles, picks fights | No | Story, NPCs, Trust, secrets, gear from chests |
| **Battle** | Watches the build fight; can retreat or swap loadout before a fight | No | Story progress (nests and bosses) |
| **The Vigil** | Nothing: Lio holds the line at the Keeper's Tower in waves | **Yes** | Gold, XP, Lamp Oil, gear. Idle progression and prestige (Rekindle). |

### Core loop

```
Explore a region ──► Talk to NPCs, take quests, find secrets
       │                         │
       ▼                         ▼
Touch a shadow nest ──► Auto-battle ──► Nest cleansed, area lights up
       │
       ▼
Boss lair too hard? ──► Improve the build: Vigil rewards, gear, Lantern Road,
       ▲                 Trust passives, Kara's forge
       │                         │
       └──── come back stronger ◄┘

Meanwhile, always: the Vigil earns in the background and offline.
```

---

## 2. Controls (portrait, one hand)

```
┌──────────────────────────────┐
│ ☀ Day 3 · Morning   💰 1,240 │  ← time of day, currency
│                              │
│                              │
│        OVERWORLD VIEW        │
│     (Lio centered, camera    │
│      follows, ~11 tiles      │
│      wide × ~17 tall)        │
│                              │
│                              │
│                              │
├──────────────────────────────┤
│ Vigil: Wave 1,284 ▲ +3/min   │  ← idle ticker (tap to open)
│  ( ◯ )            [ TALK ]   │  ← joystick (optional) · context button
│ [Bag] [Build] [Map] [Quests] │
└──────────────────────────────┘
```

| Control | How |
|---|---|
| **Move** | **Tap a spot** to walk there (pathfinding). Or hold the floating **joystick** (appears where the thumb lands, bottom-left by default; can be switched to the right for left-handers). |
| **Run** | Double-tap, or push the joystick to the edge. |
| **Interact** | Walk into an NPC or object, or tap it. A context button shows the action: **Talk**, **Gift**, **Read**, **Open**, **Fight**. |
| **Inspect** | Long-press anything: **Flick comments on it** (one line). Cheap humor and hints. |
| **Auto-walk** | Tap a quest in the log → Lio walks to the next marker. |
| **Menus** | Bottom bar: Bag, Build, Map, Quests. Settings in the top corner. |

---

## 3. The world

### Structure
- **Regions (6 + 3 special):** one per race, plus Concord (memory), Wickhaven at night, and the Heart of Night.
- **Hub settlement** per region: NPCs, shops, quests, the race's district, a **lantern post** for fast travel.
- **Routes and dungeons:** the chapter areas from the story. Each chapter area has **9 shadow nests + 1 boss lair** (the old "10 stages per chapter", now placed on the map). 27 chapters × 10 = the same ~270 battles.
- **Beacon sites:** the climax location of each race's arc.

### Map list

| Ch | Area | Type | Hub | Field ability used for secrets |
|---|---|---|---|---|
| 1 | Wickhaven Outskirts | Farmland route | **Wickhaven** | Light |
| 2 | Whispering Woods | Forest route | Wickhaven | Light, Vault |
| 3 | Ruined Keeper's Tower | Dungeon (tower) | Wickhaven | Light |
| 4 | Mossback Hills | Hill route | **Mossback camp** | Vault, Grow |
| 5 | Shrine of Dawn | Dungeon (shrine) | Mossback camp | Grow |
| 6 | Briarfield | Village + fields | Briarfield | Grow |
| 7 | Fogbound Road | Coastal route | **Saltmere** | Swim |
| 8 | Saltmere Harbor | Town + docks | Saltmere | Swim |
| 9 | Sunken Marsh | Marsh dungeon | Coral Court | Swim |
| 10 | Frozen Pass | Mountain route | **Orc Stronghold** | Push |
| 11 | Orc Stronghold | Town + cairn road | Orc Stronghold | Push |
| 12 | Frost Beacon | Peak | Orc Stronghold | Push |
| 13 | Cinder Desert | Desert route | **Ember Mines gate** | Mine |
| 14 | Ember Mines | Dungeon (mines) | Ember Mines halls | Mine |
| 15 | Ember Beacon | Volcano | Ember Mines halls | Mine |
| 16 | The Drowned City | Ruins | Concord ruins | Swim |
| 17 | Memory: the Council | Memory town | Concord (70 years ago) | — (Aldric alone) |
| 18 | Memory: the Choice | Memory route | — | — |
| 19 | Thornwall | Forest edge | **Sylvanreach** | Read |
| 20 | Vault of Whispers | Dungeon (library) | Sylvanreach | Read |
| 21 | The Hollow Gate | Dead field | — | **None** (see §8) |
| 22 | Wickhaven at night | Town (dream, then real) | Wickhaven | All |
| 23 | Eclipse Fields | Open field | Wickhaven | All |
| 24 | Siege of Wickhaven | Town defense | Wickhaven | All |
| 25 | The Road into Night | Route | — | All |
| 26 | Heart of Night | Dungeon | — | All |
| 27 | The Hollow Throne | Arena | — | — |

### Fast travel
Every **lantern post** Lio lights (one per hub, one at each boss lair after it's cleansed) becomes a fast-travel point. Fast travel is free and never sold.

---

## 4. Shadows and battles on the map

- **No random encounters.** Shadows are visible on the map: smoky shapes with ember eyes, drifting near their **nest** (a pool of darkness).
- **Touch a shadow → auto-battle.** A quick wipe transition to the battle screen (the same auto-battle and art specs as before). The player can tap **Retreat** at any time, or **Auto-continue** to fight the next nest on the route without walking.
- **Clearing a nest** cleanses it: the darkness pool becomes grass or stone, a **lantern post lights**, and the area around it brightens permanently. This is the old "stages start dark and brighten" idea, now physical: a route goes from dark to lit as you clear it.
- **Cleansed creatures stay in the world.** The piglet Truffle trots around the Bearclan farm; Old Grumbles naps across the pass; Biscuit sleeps on the porch. Every one of them shows up on the walls in Ch 24.
- **Nest preview:** tapping a nest shows its enemy count, element weakness/resistance and a **recommended power**. Too weak? The game suggests the Vigil, a loadout or a Trust quest.
- **Boss lairs** are a marked door or clearing at the end of each area, with the boss's shadow visible before you enter.
- **Respawning shadows:** cleared nests stay clean. At **night** (§6), weaker **stray shadows** wander lit routes: optional, quick fights for materials.

---

## 5. The Vigil (idle layer)

Unlocks in **Ch 3**, when Lio relights the Great Lantern in the Keeper's Tower.

- **What it is:** an endless ladder of waves at the tower. Lio "keeps vigil" automatically: in the background while the player explores, and while the app is closed (offline cap 8 h, 24 h with VIP, as before). Boss wave every 10 waves.
- **Rewards:** gold, XP, Lamp Oil, gear, Art Pages, Lenses.
- **Vigil loadout:** the build used for the Vigil (see [`hero-builds.md`](hero-builds.md#respec-and-loadouts-casual-friendly)). You can explore with a "push" build while the Vigil runs a "farm" build.
- **Rekindle (prestige)** resets **Vigil wave progress** (never the story, the map or the build) for permanent power.
- **The Vigil ticker** sits above the bottom bar: current wave, rewards per minute. Tap it to watch the Vigil fight live.
- Flick's offline notifications describe the Vigil (*"Held the tower all night. You're welcome. Legendary."*).

---

## 6. NPCs, time and Trust

### Day and night
- **1 in-game day = 24 real minutes** of play (time only passes while exploring, not in menus or battles).
- **Day:** shops open, NPCs follow **schedules** (Tom at the bakery in the morning, Hollis at the statue at noon, Rusk drilling guards in the afternoon).
- **Night:** NPCs go home, **stray shadows** wander lit routes (optional loot), some characters only appear at night (Mae lighting a candle in her window in Arc 7).
- **Sleep** in Mae's house (or any inn) to skip to morning. No energy meter, no penalty for staying up.
- **Story override:** some arcs lock the time. The Arc 8 siege is permanent night; the epilogue is permanent sunrise.

### Talking
- Every named NPC has **1–3 lines that change after each chapter** (the old "village chat"). This is where most "show the world changing" dialogue lives.
- **Quest givers** show a lantern icon over their heads.
- **Companions follow Lio:** choose one companion to walk behind him on the map (Flick always floats at his shoulder). Talking to the follower gives a short context comment about the current place; each companion has different lines.

### Gifts and Trust, in person
The Trust systems from [`races-gear-trust.md`](races-gear-trust.md) move into the world:

| Trust quest type | In the overworld |
|---|---|
| **Gift** (3 per race per day) | Hand items directly to that race's NPCs. Each NPC has liked and loved gifts (Thorga loves smoked fish; Kara loves rare ore; Coralie loves *anything* from the surface). |
| **Race quest** | Given by an NPC with a lantern icon; played out on the map. |
| **Village** | Walk to the empty lot in Wickhaven and build the district; the builders appear and work. |
| **Trust tier scenes** | At each new tier, the companion waits somewhere specific (Thorga at the cairns, Ithiel in the library) for a short in-world scene. |
| **Campfire Talks** | **Real campfires** on the map, lit after certain chapters. Sit down to play the talk. |

---

## 7. Field abilities (the world needs other races)

Each companion brings one **field ability** that opens paths in the overworld. The theme becomes a navigation rule: **Lio can't reach everything alone.**

| Ability | From | Joins | Opens |
|---|---|---|---|
| **Light** | Flick | Ch 1 | Lights dark areas; light radius grows with hero rank; reveals hidden doors |
| **Vault** | Wren | Arc 1 | Jumps fences, gaps and low walls |
| **Grow** | Bramble | Arc 2 | Grows moss bridges and vine ladders; lets Lio talk to animals |
| **Swim** | Coralie | Arc 3 | Swims canals, rivers and the sea (Coralie tows Lio) |
| **Push** | Thorga | Arc 4 | Shoves boulders, breaks ice walls |
| **Mine** | Kara | Arc 5 | Breaks cracked rock, mines ore veins |
| **Read** | Ithiel | Arc 7 | Reads elven runes, opens sealed doors, translates old signs |

- An ability works whenever its companion has joined, whoever is following. The companion pops in to do it (a 1-second animation, then back).
- **Backtracking rewards:** every region hides secrets behind **later** abilities, so old areas are worth revisiting: chests, Wisps to rescue, Lenses, and **Aldric's journal pages** (each gives 1 Kindling, see [`hero-builds.md`](hero-builds.md#kindling-sources)).
- Field abilities are **never sold**, and they never block the main story path beyond the chapter they're introduced in.

---

## 8. Show, don't tell: what the overworld adds

| Story beat | How the overworld shows it |
|---|---|
| The gate opens a little more every arc | Lio **walks through it**. In Arc 1 he has to climb the wall; by Arc 3 the sign is a plank over the canal; in Ch 23 the gate is gone. |
| Wickhaven changes | NPC schedules, new districts, new residents. Sal parks by the canal; the orc lodge and dwarf forge share a wall. |
| The statue | It's in the square you cross every day: pigeon → shadowed face → crack → gold seam and scarf. |
| **Arc 6: Aldric pushes everyone away** | In Memory mode, allies walk up to Aldric. The **Talk** button over them shows **"…"** and Aldric walks past. The player *can't* ask. |
| **Ch 20–21: Lio goes alone** | No follower, no Flick. **The light radius shrinks to almost nothing** and the map is dark. Every field ability is greyed out: *"You didn't ask."* |
| **Ch 22: Ask for help** | Literally: walk through Wickhaven at night and **talk to each companion** to bring them back. Each conversation relights part of the town. |
| Every kindness comes back | Cleansed creatures live in the world and show up for the siege. |
| Unity | Field abilities: the world physically needs all six races. |

---

## 9. Wickhaven (hub town)

The town the player returns to all game. Built like a small Stardew-style town.

| Place | What's there |
|---|---|
| **Mae's house** | Home. Bed (sleep), Elise's chest, the window candle, Lio's room (outfit wardrobe). Mae at the table with her teacup. |
| **Statue square** | Aldric's statue, the notice board (side quests), Hollis's museum booth. |
| **The gate** | The story's progress meter (see §8). Sal's window, then Sal's stall. |
| **Tom's bakery** | Shop (healing items, buff buns). The floor Lio used to sweep. |
| **Guard yard** | Rusk, Wren's training post, the **Training Yard** (build testing). |
| **Keeper's Tower** | The Great Lantern and **the Vigil**. |
| **Henderson farm** | Biscuit, outside the gate. |
| **Race districts** | Six empty lots that fill in as races join: beastkin longhouse, merfolk canal, orc lodge, dwarf forge (Kara's forge), elf grove. |
| **Lantern post** | Fast travel. |

---

## 10. How the script maps to the overworld

The written script (v0.4) mostly stays as is. Scene types move onto the map:

| Script scene type | Now plays as |
|---|---|
| **Comic** | Unchanged (full-screen panels) |
| **Story scene** | An **in-world cutscene** with map sprites, at the chapter's start or end location |
| **Stage moment** (stage 5) | An event at **nest 5** on the route, played with map sprites |
| **Battle banter** (stages 3, 7) | Unchanged, during the battles at nests 3 and 7 |
| **Boss** before/after | Before: at the lair door. After: in-world, showing the cleansed creature |
| **Campfire Talk** | At a campfire on the map |
| **Village chat** | Walk-up NPC lines (1–3 bubbles), updated per chapter |
| `[SHOW]` beats | Staged with map sprites wherever possible (walking, gestures, objects) |

Required reading budget stays at **~2 minutes per chapter**.

---

## 11. Art impact

New asset types (see [`../characters/README.md`](../characters/README.md) for specs):

| Asset | Spec (placeholder) |
|---|---|
| **Tiles** | 16 × 16, a tileset per region (Wickhaven, forest, hills, coast, marsh, snow, desert, mines, ruins, elf forest, night) |
| **Overworld character sprites** | 16 × 24, **4 directions**, walk (4 frames each), idle (2), talk (2) |
| **Camera** | 2× zoom on the 360 × 640 canvas: ~11 tiles wide × ~17 tall above the bottom bar |
| **Battle sprites, portraits, comics** | Unchanged |

**Scope warning:** this is the biggest change so far. Every named character now needs a 4-direction overworld sprite, and every chapter needs a handcrafted map instead of a stage background. Rough estimate: **2–3× the art and level-design workload** of the pure idle version. A smaller launch (Arcs 1–3 instead of 1–5) may be worth considering.

---

## 12. Monetization (unchanged rules, new surfaces)

- **More valuable cosmetics:** outfits are now seen all the time on the map; follower cosmetics (Thorga's festival cloak, Coralie's tank covers).
- **Never sold:** field abilities, fast travel, map access, Trust.
- **VIP** keeps the 24 h Vigil offline cap.
- Vigil boosters, Lamp Oil and gear bundles work as before.

---

## 13. Unlock order

| Arc | Overworld features |
|---|---|
| 1 | Walking, talking, Wickhaven, Light (Flick), Vault (Wren), **the Vigil** (Ch 3), day/night, fast travel |
| 2 | Grow (Bramble), followers, gifts in person, first campfire |
| 3 | Swim (Coralie), Wickhaven canal district |
| 4 | Push (Thorga) |
| 5 | Mine (Kara) |
| 6 | Memory mode overworld (Aldric, no help) |
| 7 | Read (Ithiel), then the dark solo chapter |
| 8 | All abilities back; Wickhaven fully explorable at night |
| 9 + post-game | Every region revisitable for secrets; Night+ replays; Shadow Rifts |

---

## Open questions

- **A small hands-on battle input?** For example, one optional "Lantern Burst" tap per battle. It would add engagement but must never be required.
- **Farming / cooking?** Mae's kitchen (Lio's "rustic" cooking) could make buff food. Nice Stardew flavor, but more scope.
- **Day length:** 24 minutes per in-game day, or tie day/night to the device clock?
- **Save model:** autosave everywhere (recommended for mobile) or save at lantern posts?
- **Launch scope:** keep Arcs 1–5 at launch, or cut to Arcs 1–3 because of the extra map work?
