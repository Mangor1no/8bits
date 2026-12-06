# Races, Gear and Trust

> Status: draft v0.1. Numbers are first-pass placeholders for balancing later.

The story's theme — *don't carry the light alone* — is built into three connected systems:

1. **Race gear** — every item belongs to a race, with a bonus and a drawback.
2. **Discord / Concord** — mixing feuding races costs you; mixing united races rewards you.
3. **Trust** — Lio earns each race's trust through quests. More Trust = a stronger companion passive. Full Trust = the full buff.

---

## 1. Race gear

Every piece of gear (monster drops and shops) belongs to one of the six races.

**Gear slots (8):** weapon, helm, armor, gloves, boots, ring, amulet, charm.

| Race gear | Bonus | Drawback | Example item |
|---|---|---|---|
| Human | +Gold and XP gained; **Resolve** (revive once per stage) | Lower top-end stats | *Aurel Guard Plate* |
| Beastkin | +pet power, +Dodge | −Skill damage | *Wolfpelt Mantle* |
| Merfolk | +Skill damage, −Cooldowns | −Max HP | *Tidecaller Trident* |
| Orc | +Attack, life steal at low HP | −Defense | *Frost-iron Cleaver* |
| Dwarf | +Defense, cheaper forging | −Attack speed | *Emberforged Helm* |
| Elf | +Crit chance, +Attack speed | −Max HP | *Starleaf Bow* |

Rarity tiers still apply on top: Common, Uncommon, Rare, Epic, Legendary, Mythic. Higher rarity raises the bonus more than the drawback.

Slots, weapon types, armor weights, affixes, Storied items, drop sources and Kara's forge are covered in [`items.md`](items.md).

### The story never touches gear

Gear only comes from monster drops and shops, and the story never gives, takes, breaks or locks it. The *"No one offered."* beats use the **party screen** instead:
- **Arc 6 (Memory mode):** Aldric's companion slots are empty and locked (*"No one offered."*).
- **Arc 7, Ch 20–21:** Lio's companion slots lock (*"You didn't ask."*) and passives are removed. His gear is untouched.
- **Arc 8, Ch 22:** the player taps **Ask for help** on each companion to unlock their slot again.
- **After the ending:** Memory-mode Aldric can bring companions (*"Everyone offered."*).

---

## 2. Discord and Concord

### Discord (penalty)
Equipping gear from **two races that are still feuding** applies **−5% to all stats per feuding pair**.

Feuds end **only through the main story**, permanently:

| Feud | Ends in |
|---|---|
| Human ↔ Beastkin | Arc 2 |
| Human ↔ Merfolk | Arc 3 |
| Orc ↔ Human | Arc 4 |
| Dwarf ↔ Orc | Arc 5 |
| Elf ↔ Human, Elf ↔ Dwarf | Arc 8 |

### Concord (bonus)
Equipping gear from several **different** races:

| Distinct races equipped | Bonus to all stats |
|---|---|
| 3 | +5% |
| 4 | +10% |
| 5 | +15% |
| 6 | **+25% (Concord Set)** |

Early in the game mixing races is risky; by the end it is the strongest choice. The message is in the stats.

### Casual-friendly UX
- Feuding items show a ⚡ icon; the compare screen shows the Discord cost.
- **Equip best** accounts for Discord and Concord automatically.
- When a feud ends: pop-up — *"The Dwarves and Orcs have made peace! Discord removed."*

---

## 3. Trust

Each race has a **Trust** value from **0 to 100**. Lio raises it by completing quests for that race. Trust **never decreases**.

Trust also powers **class affinity**: each class has a major and a minor race, and their Trust boosts that class (e.g. Elf Trust for the Archer). See [`hero-builds.md`](hero-builds.md#5-class-affinity-how-race-trust-shapes-builds).

### Tiers

| Trust | Tier | Companion passive strength |
|---|---|---|
| 0–19 | Wary | — (companion not yet joined) |
| 20–39 | Neutral | — |
| 40–59 | **Friendly** — companion joins | 40% |
| 60–79 | Trusted | 60% |
| 80–99 | Devoted | 80% |
| 100 | **Allied** | **100% (full buff) + signature perk** |

### How Trust ties to the story

- Main-story chapters in a race's region give Trust automatically (about **25** per race over the arc).
- To **light that race's Beacon** and finish the arc, Lio needs **Friendly (40)**. The gap from 25 to 40 is closed with a handful of race quests, so the story never stalls for long.
- **40 → 100** comes from side quests over the following weeks. This is the long-term goal; it is never required to finish the story.
- **Elves** are the exception: their quests stay locked until Arc 7, and they reach Friendly in Arc 8 when Ithiel lights the Star Beacon.
- **Humans** represent Wickhaven believing in Lio (Mayor Hollis, the townsfolk, Wren).

### Quest types

| Type | Trust | Repeatable | Example |
|---|---|---|---|
| **Story** (main chapters in the region) | +3 to +5 | No | Clear Ch 8: Saltmere Harbor |
| **Race quest** (handcrafted, short dialogue scene) | +2 to +4 | No | *Merfolk:* "Return the Coral Court's lost pearls from the Fogbound Road" |
| **Gift** (deliver race materials) | +1 | Yes, max 3 per race per day | *Dwarves:* deliver 20 Ember Ore |
| **Respect** (equip that race's gear) | +2 | No, milestone | *Elves:* defeat a boss wearing 3 Elf items |
| **Village** (build or upgrade their district) | +3 per level | No | *Orcs:* build the Frost-iron Lodge in Wickhaven |
| **Reconciliation** (joint quest for two races) | +3 to **both** | No | *Dwarves + Orcs:* forge a blade together (after Arc 5) |
| **Rift trial** (Shadow Rift with a race modifier) | +2 | No | *Beastkin:* clear Rift floor 10 with pets only |

Gifts are handed to that race's NPCs **in person** in the overworld; each NPC has liked and loved gifts (see [`overworld.md`](overworld.md#gifts-and-trust-in-person)). Gift caps use the device clock. Changing the clock only skips ahead a few gifts, which is not worth much.

**Example race quests**
- **Humans:** convince Mayor Hollis to reopen the gate to traders; rebuild the Keeper's Tower stairs.
- **Beastkin:** find the lost cubs in Mossback Hills; win the Fox Tribe's riddle contest (Bramble cheats).
- **Merfolk:** escort Coralie on her first surface market visit; clean the poisoned Sunken Marsh.
- **Orcs:** recover the stolen Frost Banner; clear the orcs' name in a Wickhaven tavern (Thorga's quest).
- **Dwarves:** settle a 300-year-old ledger dispute; bring Kara a rare ore without letting her know it came from orcs.
- **Elves:** return a burned seed to the Great Tree; help Ithiel finish a letter to Aldric's memory.

### Full Trust (Allied) rewards

- Companion passive at **100%** plus a **signature perk**
- A **race outfit** for Lio
- The race's **district** in Wickhaven fully restored
- An **Allied scene** with the companion
- The race's trader stocks its **Allied set** and **Allied Storied items**

### All six Allied: the Concord Light

Permanent **+10% to all stats**, the title **"Keeper of Concord"**, and a special Lio outfit. Not required for the ending.

---

## 4. Companions (passive only)

Companions **do not fight**. Each gives a passive bonus that scales with their race's Trust tier.

| Companion | Race | Passive at 100% Trust | Allied signature perk |
|---|---|---|---|
| **Wren** | Human | +20% gold | Resolve revives +1 per stage |
| **Bramble** | Beastkin | +25% pet power | Offline earnings cap +2 hours ("patience") |
| **Coralie** | Merfolk | −15% skill cooldowns | 10% chance for skills to cast twice |
| **Thorga** | Orc | +20% attack | Life steal below 30% HP |
| **Kara** | Dwarf | −20% forging cost | 10% chance a successful forge goes up two levels for the price of one |
| **Ithiel** | Elf | +15% crit chance | +1 rarity tier chance on gear drops (10%) |

---

## 5. Purchases

**None.** Real money buys only diamond packs and VIP (Pass or Monthly); diamonds buy Radiant gear and talismans ([`economy.md`](economy.md)). Radiant hero gear lets the player **choose its race**, so it counts for Discord and Concord like any race gear.

- **Trust, race materials and gifts are never sold.** Earning Trust is the story's point.
- **Race outfits** for Lio are earned: Allied unlocks each race's outfit.

---

## 6. UI sketch: the Concord screen

```
┌──────────────────────────────────┐
│  THE SIX BEACONS                 │
│  🧑 Humans    ████████░░  82 Devoted │
│  🐾 Beastkin  ██████░░░░  61 Trusted │
│  🧜 Merfolk   ████░░░░░░  43 Friendly│
│  🪓 Orcs      ██░░░░░░░░  22 Neutral │
│  ⛏️ Dwarves   ░░░░░░░░░░   0 (locked)│
│  🧝 Elves     ░░░░░░░░░░   0 (locked)│
├──────────────────────────────────┤
│  Tap a race → quests, gifts,     │
│  companion passive, next reward  │
└──────────────────────────────────┘
```

---

## Decisions
- **No race-specific stage modifiers from Trust.** Trust already gives companion passives, class affinity, Affinity Arts and better traders; more would be hard to read.
- **Discord, Concord and passive numbers** are placeholders until the balance pass ([`economy.md`](economy.md)).
