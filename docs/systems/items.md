# Hero Items

> Status: draft v0.1. Numbers are placeholders for the balance pass.
> Related: [`hero-builds.md`](hero-builds.md) (attributes, classes, Lenses, Wisps), [`races-gear-trust.md`](races-gear-trust.md) (race bonuses, Discord, Concord), [`progression.md`](progression.md) (item level curve), [`overworld.md`](overworld.md) (cooking, chests, the Vigil).

## Goals

| Goal | How |
|---|---|
| **Items serve builds** | Every item says which build it's for: weapon type, armor weight, class-tagged affixes, Storied effects. |
| **Three readable layers** | **Race** (bonus + drawback) · **Base** (weapon type, armor weight, jewelry kind) · **Rarity and affixes** (random rolls). |
| **Never lose progress** | Upgrades belong to the **slot**, not the item, so swapping gear never wastes gold. A full bag salvages; it never deletes. |
| **Autopilot-friendly** | Nothing is pressed in battle. Potions sit on a **belt** and drink themselves by rules the player sets (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md)). |
| **Story on the items** | Named items (Storied) belong to people Lio meets. The flavor line is one sentence, never a lore dump. |
| **Small art budget** | Gear **doesn't change Lio's outfit** (the story and cosmetics do). Only the **weapon** is drawn. |

---

## 1. Item families

| Family | What | Bag tab |
|---|---|---|
| **Gear** | 8 equipment slots (§2), including **36 class sets** ([`item-sets.md`](item-sets.md)) | Gear |
| **Light items** | Lenses, Art Pages (see [`hero-builds.md`](hero-builds.md#8-elements-reactions-lenses-wisps)) | Light |
| **Potions** | Belt potions, tonics, overworld brews ([`consumables-and-quest-items.md`](consumables-and-quest-items.md#1-potions)) | Potions |
| **Wisp items** | Wisp eggs, food, treats, toys, Wisp gear, Wisp Dust ([`pets.md`](pets.md#5-wisp-items)) | Wisps |
| **Materials** | Lantern Shards, Set Thread, race materials, herbs (§10) | Materials |
| **Pantry** | Cooking ingredients and cooked meals (see [`overworld.md`](overworld.md#7-cooking)) | Pantry |
| **Quest items** | Deliveries, keys, letters, keepsakes. No stats, never lost ([`consumables-and-quest-items.md`](consumables-and-quest-items.md#2-quest-items)) | Quest |
| **Currencies** | Gold, Lamp Oil | Shown at the top, not in the bag |

---

## 2. Equipment slots

Eight slots (as in [`races-gear-trust.md`](races-gear-trust.md#1-race-gear)). Every item in every slot has a **race**.

| Slot | Base kinds | Fixed (implicit) stat | Random affixes from |
|---|---|---|---|
| **Weapon** | 7 weapon types (§3) | Damage, speed, type implicit, attribute **requirement** | Offense, class-tagged, attributes |
| **Helm** | Plate / Leather / Woven | Armor weight stat (§4) | Defense, cooldowns, crit, attributes |
| **Armor** (body) | Plate / Leather / Woven | Weight stat **+ max HP** | Defense, HP, attributes |
| **Gloves** | Plate / Leather / Woven | Weight stat | Offense (attack, speed, ailments) |
| **Boots** | Plate / Leather / Woven | Weight stat | Dodge, HP, ailment resistance |
| **Ring** | 4 ring kinds (§5) | One offense stat | Offense, utility |
| **Amulet** | 6 pendants, one per attribute (§5) | **+attribute** | Attributes, Art damage, crit damage |
| **Charm** | Race keepsake charms (§5) | A **trigger** ("when X, Y") | Utility, cooldowns |

**The weapon slot holds the whole kit:** a sword *and* its shield, *both* daggers, a bow *and* quiver. One item, one icon.

---

## 3. Weapons

Each class uses one weapon type (the Breaker picks axe or maul). Each type has **three bases**: a starter, one from Arc 3 and one from Arc 5. **Every race makes every base**, with its race bonus and drawback.

| Type | Class | Scales with | Base | Opens | Attacks / s | Damage per hit (iLvl 1) | Implicit |
|---|---|---|---|---|---|---|---|
| **Sword and shield** | Knight | STR | Arming Sword & Buckler | Arc 1 | 1.3 | 7.8 | +12% Block chance |
| | | | Broadsword & Heater | Arc 3 | 1.2 | 8.5 | +15% Block chance |
| | | | Longsword & Tower Shield | Arc 5 | 1.0 | 10 | +25% Block chance, −5% Dodge |
| **Two-handed axe** | Breaker | STR | Woodsman's Axe | Arc 1 | 0.85 | 14 | +15% crit damage |
| | | | Bearded Axe | Arc 3 | 0.8 | 15 | +20% crit damage |
| | | | Great Axe | Arc 5 | 0.7 | 17.5 | +25% crit damage; hits 1 extra enemy |
| **Two-handed maul** | Breaker | STR | Mallet | Arc 1 | 0.75 | 16 | +20% stun duration |
| | | | Warhammer | Arc 3 | 0.7 | 17 | +25% stun duration |
| | | | Great Maul | Arc 5 | 0.6 | 20.5 | +35% stun duration; knocks back |
| **Twin daggers** | Assassin | DEX | Twin Knives | Arc 1 | 1.9 | 6.1 | +4% crit chance |
| | | | Fang Daggers | Arc 3 | 1.8 | 6.5 | 10% chance to Rend on hit |
| | | | Kris Pair | Arc 5 | 1.6 | 7.3 | +7% crit chance |
| **Bow** | Archer | DEX | Shortbow | Arc 1 | 1.2 | 10 | Arrows pierce 1 enemy |
| | | | Recurve Bow | Arc 3 | 1.0 | 12 | Pierce 1, +5% crit chance |
| | | | Longbow | Arc 5 | 0.85 | 14.5 | Arrows pierce 2 enemies |
| **Staff** | Mage | WIS | Walking Staff | Arc 1 | 1.0 | 10.8 | +10% Spell Art damage |
| | | | Crook Staff | Arc 3 | 0.9 | 12 | +15% Aura Art effect |
| | | | Orb Staff | Arc 5 | 0.8 | 13.5 | +20% Spell Art damage |
| **Crossbow** | Artificer | DEX | Hand Crossbow | Arc 1 | 0.8 | 12.8 | +10% construct damage |
| | | | Windlass Crossbow | Arc 3 | 0.6 | 17 | +15% construct damage |
| | | | Arbalest | Arc 5 | 0.45 | 23 | +20% construct damage; bolts pierce |

Sword, staff and crossbow damage sits about 10–15% under the others; the shield, spells and constructs make up for it. Later bases aren't simply better: they trade speed for weight, so a fast Shortbow can still beat a Longbow for some builds.

```
Weapon damage per hit = base (table) × 1.05^(iLvl − 1) × rarity multiplier (§6)
```

### Requirements (soft)

Every weapon has a requirement in the attribute it scales with. Below it, the weapon works at reduced strength (`stats × attribute ÷ requirement`, never below 50%; see [`hero-builds.md`](hero-builds.md#weapon-requirements-soft)).

| The weapon's attribute is the class's... | Requirement at item level L |
|---|---|
| **Primary** (axe, maul, daggers, bow, staff) | ≈ 0.95 × projected **primary** at L |
| **Secondary** (Knight's sword: STR · Artificer's crossbow: DEX) | ≈ 0.95 × projected **secondary** at L |

Projections are in [`progression.md`](progression.md#7-attribute-growth). Example: an iLvl 37 bow asks about **102 DEX**; an iLvl 37 sword and shield about **59 STR**.

### Race looks (weapons)

The race decides the weapon's trim and name. Sprites are built from **21 base silhouettes** with a **race trim** layer on top (6 per weapon type), plus unique sprites for Storied and set weapons.

| Race | Look | Name pattern | Example |
|---|---|---|---|
| Human | Plain steel, leather grips, timber | *Aurel* / *Wickhaven* | *Aurel Guard Sword* |
| Beastkin | Bone, antler, beads, braided grips | *Wolfpelt* / *Briar* | *Briar Twinfangs* |
| Merfolk | Shell, coral, pearl inlay | *Tidecaller* / *Coral* | *Tidecaller Staff* |
| Orc | Frost-iron (blue-sheened), carved bone | *Frost-iron* / *Cairn* | *Frost-iron Cleaver* |
| Dwarf | Riveted brass, ember glow, gears | *Emberforged* / *Deepforge* | *Deepforge Arbalest* |
| Elf | Silverwood, silver thread, leaves | *Starleaf* / *Silverwood* | *Starleaf Longbow* |

---

## 4. Armor (helm, body, gloves, boots)

Each armor piece has a **weight**. There are no requirements: any class can wear any weight. The weight decides *how* it protects.

| Weight | Per piece | Full set (4 pieces of one weight) | Natural fit |
|---|---|---|---|
| **Plate** | Defense **1.5** × 1.05^(iLvl−1); +2% Block chance (with a shield) | **Iron Wall**: +10% Defense, can't be knocked back | Knight, Breaker |
| **Leather** | Defense 0.75 × 1.05^(iLvl−1); **+2% Dodge** | **Light Feet**: the first hit each battle is always dodged | Assassin, Archer, Artificer |
| **Woven** | Defense 0.5 × 1.05^(iLvl−1); **−2% cooldowns** | **Kindled**: Light Arts start each battle half charged | Mage, auras-heavy Knights |

Body armor also gives **max HP = 20 × 1.05^(iLvl − 1)** whatever its weight.

### Armor bases
Two bases per weight and slot. The second one (from Arc 4) has **+25% of its weight stat**.

| Weight | Helm | Body | Gloves | Boots |
|---|---|---|---|---|
| Plate | Kettle Helm → Great Helm | Chainmail → Plate Cuirass | Mail Mitts → Gauntlets | Mail Boots → Sabatons |
| Leather | Leather Cap → Ranger's Hood | Jerkin → Brigandine | Bracers → Grip Gloves | Soft Boots → Ranger's Boots |
| Woven | Wool Cap → Cowl | Tunic → Robe | Wraps → Mitts | Felt Shoes → Wool-lined Boots |

Race and weight are separate: an *Orc Woven helm* is a fur-lined hood with a cooldown bonus, the Orc +Attack bonus and the Orc −Defense drawback.

**Gear doesn't change Lio's sprite.** His outfit follows the story ([`main-cast.md`](../characters/main-cast.md#lio)) and cosmetics. Armor is icons only: 6 races × 3 weights × 4 slots = 2 bases = 144 icons (16 × 16), recolored per rarity frame.

---

## 5. Jewelry

### Rings (offense)
| Ring | Implicit |
|---|---|
| **Iron Band** | +8% Attack |
| **Silver Band** | +4% crit chance |
| **Copper Coil** | +6% attack speed |
| **Gem Ring** (one per element) | +12% damage of its gem's element |
| **Bone Ring** | +2% life steal |
| **Signet Ring** | +10% Aura Art effect |

### Amulets (attributes)
The amulet is the most reliable way to fix a weak attribute, especially for split dual-class builds.

| Pendant | Implicit (iLvl 1 → 100) |
|---|---|
| **Oak Token** | +3 → +25 STR |
| **Feather Pendant** | +3 → +25 DEX |
| **Hearthstone** | +3 → +25 CON |
| **Brass Quill** | +3 → +25 INT |
| **Moonstone** | +3 → +25 WIS |
| **Banner Crest** | +3 → +25 CHA |
| **Keeper's Locket** (Arc 6) | +1 → +8 to **all** attributes |

### Charms (triggers)
One per hero. Each race makes three kinds; all charms can roll any trigger strength by rarity.

| Charm | Race | Trigger |
|---|---|---|
| **Lucky Horseshoe** | Human | When Resolve triggers: +20% Attack for 10 s |
| **Wheat Knot** | Human | After each battle: heal 10% HP |
| **Copper Bell** | Human | When an enemy falters: heal 2% HP |
| **Wolf Tooth** | Beastkin | On crit: Wisps attack instantly |
| **Carved Acorn** | Beastkin | On dodge: regenerate 2% HP |
| **Bead String** | Beastkin | Every 5th dodge: all your Wisps attack at once |
| **Conch** | Merfolk | When a Light Art casts: 10% chance to refund half its cooldown |
| **Pearl Drop** | Merfolk | Enemies you Soak take +10% damage |
| **Net Float** | Merfolk | When a Soaked enemy dies, the nearest enemy is Soaked |
| **Cairn Stone** | Orc | Below 30% HP: +30% Defense |
| **Snowflake Bead** | Orc | On stun: apply 1 Chill |
| **Frost Feather** | Orc | On kill: +5% attack speed for 5 s (stacks 3) |
| **Brass Gear** | Dwarf | When a construct is destroyed: it explodes for 100% of its damage |
| **Ember in a Jar** | Dwarf | Every 10th hit: Burn the target |
| **Brass Key** | Dwarf | Constructs start each battle half charged |
| **Silver Leaf** | Elf | First Light Art of each battle crits |
| **Seed in Glass** | Elf | Marked enemies take +10% damage from Wisps |
| **Moth Wing** | Elf | On dodge: Mark the attacker |

---

## 6. Rarity

| Rarity | Frame color | Affixes | Base stat multiplier | Race bonus / drawback |
|---|---|---|---|---|
| Common | Linen `#B8B2A6` | 0 | ×1.0 | ×1.0 / ×1.0 |
| Uncommon | Moss `#6FAF5A` | 1 | ×1.1 | ×1.2 / ×1.05 |
| Rare | Sea `#4A86C8` | 2 | ×1.2 | ×1.4 / ×1.1 |
| Epic | Heather `#9A6AC8` | 3 | ×1.35 | ×1.6 / ×1.15 |
| Legendary | Lantern gold `#E8B04B` | 4 | ×1.5 | ×1.8 / ×1.2 |
| Mythic | Silver-white `#F2F4F7` + shimmer | 4 + 1 **Mythic affix** | ×1.7 | ×2.0 / ×1.25 |
| **Set** | Rose `#D46A8C` | Set bonus + 2 random | ×1.4 | Fixed race per piece |
| **Storied** | Bronze `#B8742A` | Fixed effect + 2 random | ×1.4 | Normal for its race |

**Set** items belong to one of 36 class sets ([`item-sets.md`](item-sets.md)). **Storied** items are named items with a fixed effect that changes how a build plays (§9). Neither is a "better Legendary": they're build pieces.

---

## 7. Item level and affixes

### Item level (iLvl)
| Source | Item level |
|---|---|
| Shadow nests, stray shadows | The chapter's target level (see [`progression.md`](progression.md#1-level-targets-by-chapter)) |
| Bosses | Target level **+ 2** |
| Lantern Reveal, the Vigil | Lio's level |
| Shops | Chapter target level |
| Kara's forge (crafted) | Lio's level |
| Shadow Rifts, Night+ | Lio's level **+ 5**, and keeps rising past 100 |

Item levels keep going past 100 (Keeper levels), so gear never stops improving.

### Affix tiers
Each affix rolls a tier allowed by the item level. Higher tiers have bigger ranges.

| Tier | I | II | III | IV | V | VI | VII |
|---|---|---|---|---|---|---|---|
| Item level | 1 | 15 | 30 | 50 | 70 | 90 | 120 (post-game) |

Tooltips show the tier as pips (●●●○○○○) so players can see what's worth Sealing at Kara's forge.

### Affix pool (values at tier VI)

An item never rolls the same affix twice.

| Group | Affix | Slots | Tier VI range |
|---|---|---|---|
| **Offense** | +% Attack | Weapon, gloves, ring | 15–20% |
| | Adds flat damage | Weapon, gloves, ring | scales with iLvl |
| | +% attack speed | Weapon, gloves, ring | 8–10% |
| | +% crit chance | Weapon, helm, ring | 4–5% |
| | +% crit damage | Weapon, amulet | 20–25% |
| | +% element damage (one of 6) | Any | 15–20% |
| | +% Light Art damage | Weapon, helm, amulet | 15–20% |
| | +% damage to bosses | Weapon, amulet | 10–12% |
| | +% ailment chance | Weapon, gloves | 8–10% |
| **Defense** | +% max HP | Armor, helm, boots, amulet | 10–12% |
| | +% Defense | Helm, armor, gloves, boots | 12–15% |
| | +% Dodge | Armor, boots | 3–4% |
| | +% Block chance | Weapon (shield), armor | 4–5% |
| | +% life steal | Weapon, ring | 2–3% |
| | +% HP regen per second | Armor, amulet | 0.4–0.5% |
| | −% ailment duration on Lio | Helm, boots | 15–20% |
| **Attributes** | +STR / DEX / CON / INT / WIS / CHA | Any (ring and amulet roll higher) | +25–40 |
| | +% to one attribute | Amulet, Legendary and up only | 6–8% |
| **Cast** | −% cooldowns (game cap 60%) | Helm, amulet, charm | 5–6% |
| | +1 level to one class's Arts | Amulet, Legendary and up only | +1 |
| **Utility** | +% gold | Helm, ring, charm | 12–15% |
| | +% XP | Charm only | 6–8% |
| | +% Lamp Oil | Ring, charm | 10–12% |
| | +% Vigil earnings | Amulet, charm | 10–12% |
| | +% item rarity (Lantern Reveal and chests) | Helm, charm | 8–10% |

### Class-tagged affixes
Only roll on weapons of that class (and on Legendary+ amulets). They're what makes a dropped weapon feel like it was meant for your build.

| Class | Affixes |
|---|---|
| Knight | +% Block chance · +% Aura Art effect · Block heals 0.5% HP |
| Breaker | +% stun duration · +% damage while below 50% HP · +% Freeze duration |
| Assassin | +% Rend damage · +1 max Rend stack · +% crit chance after a dodge |
| Archer | +% Mark effect · +1 pierce · +% damage to the farthest enemy |
| Mage | +% Spell Art area · +% Wisp damage · +% damage to Soaked enemies |
| Artificer | +% construct HP · +% construct damage · **+1 construct limit** (Legendary and up) |

### Mythic affixes
Mythic items add one of these on top of their four affixes. Only one Mythic affix counts at a time (the highest wins).

| Mythic affix | Effect |
|---|---|
| **Twinlight** | Light Arts have a 10% chance to cast twice |
| **Kindred** | +3% all stats per Allied race |
| **Prismatic** | Prism triggers with 2 elements instead of 3 |
| **Undimmed** | Your first Resolve each battle restores full HP |
| **Shared Burden** | 15% of damage Lio takes goes to his constructs and Wisps instead |
| **Dawn's Patience** | +1% damage per second in battle, up to +30% |
| **Echo Step** | Every dodge casts Flare Slash |
| **Borrowed Flame** | Wisps take your weapon's element and ailment |

---

## 8. Getting items

| Source | When | What drops | Notes |
|---|---|---|---|
| **Lantern Reveal** | Arc 1 | 1 gear item per reveal, sometimes Art Pages or Lenses | Spend Lamp Oil. Odds depend on the **Lantern level** (below). |
| **Shadow nests** | Arc 1 | End-of-nest chest: 1–2 items, Uncommon–Rare (Epic from Arc 5) | First clear only; nests don't respawn |
| **Bosses** | Arc 1 | Guaranteed Rare (Epic from Arc 3, Legendary from Arc 7) + **20% chance** at that boss's Storied item | Night+ re-clears can drop it again |
| **Overworld chests** | Arc 1 | Fixed contents: a guaranteed rarity, a Storied item, or a Lens | Hand-placed, many behind field abilities. Shown on the map once seen. |
| **Race traders** | With each race | Common–Rare items of that race, refreshed daily | Better stock with **Trust**: Friendly adds Uncommon, Trusted Rare, Devoted one Epic per day |
| **The Vigil** | Ch 3 | Items while playing and offline (iLvl = Lio's level) | Offline drops wait in the **Vigil chest**, filtered by auto-salvage |
| **Quests** | Arc 2 | Fixed rewards, often Storied | Trust and NPC quests |
| **Kara's forge** | Arc 5 | Crafted bases (pick slot, race, weight) | Targeted crafting; see §10 |
| **Shadow Rifts, Night+** | Post-game | Highest rarity odds; Mythic and iLvl 100+ | Only place Mythics are common |

**Race on drops:** an item's race is weighted toward the region it dropped in (60% the local race, 40% races already met). Lantern Reveal and the Vigil roll evenly across races met. Races not yet met never drop, so early bags aren't full of gear you'd take Discord for.

### Lantern Reveal

Flick shines the lantern into the dark and finds something. Each reveal costs Lamp Oil (from the Vigil, nests and chests).

| Lantern level | Common | Uncommon | Rare | Epic | Legendary | Mythic |
|---|---|---|---|---|---|---|
| 1 | 70% | 25% | 5% | — | — | — |
| 5 | 50% | 33% | 14% | 3% | — | — |
| 10 | 30% | 35% | 25% | 9% | 1% | — |
| 15 | 15% | 30% | 33% | 17% | 4.5% | 0.5% |
| 20 | 5% | 20% | 35% | 28% | 10% | 2% |

- **Raising the Lantern level** costs gold and Lamp Oil, no timers. The maximum rises with the story: **+2 per arc** (18 at Arc 9, 20 in the post-game).
- **Auto-reveal** (Arc 2): Flick keeps revealing while Lamp Oil lasts, salvaging by your filter. Odds are always shown.
- Ithiel's Allied perk adds a chance to bump the rarity one tier.
- Flick's reveal lines rotate (*"A sock. No, wait. A sword. Next to a sock."*).

---

## 9. Storied items

Storied items have a **fixed effect** and **two random affixes**. Each one belongs to someone, and the tooltip says it in one line. **60 in total**: 8 per class plus 12 for anyone.

Found Storied items are recorded in **Flick's Ledger** (a collection page per save), with silhouettes for missing ones and a hint for where to look.

### Any class
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Hollis's Chain of Office** | Amulet | +60% gold and XP; you can't crit | Human quest | *"Return it after the parade." He never asked.* |
| **Old Grumbles' Nightcap** | Helm | +30% Vigil earnings; −10% attack speed while exploring | Old Grumbles, after Ch 10 | *Still warm.* |
| **Mae's Spare Spectacles** | Helm | +20% damage with the boss's weak element; weaknesses shown before the fight | Mae, after Ch 15 | *They're not spare.* |
| **Biscuit's Chewed Boot** | Boots | +15% Dodge. Lio trips on his scarf twice as often (looks only) | Henderson's farm | *Left, specifically.* |
| **Elise's Thimble** | Charm | The first lethal hit each battle leaves Lio at 1 HP (separate from Resolve) | Elise's chest, Arc 6 | *She mended everything twice.* |
| **Pip's Lucky Pebble** | Charm | +25% gold and item rarity from chests | Trade with Pip | *It's lucky. He checked.* |
| **Brokk's Ledger Key** | Ring | +1% all stats per 10 Storied items found | Dwarf ledger quest | *Three hundred years, settled.* |
| **The Unwritten Page** | Charm | Doubles your Mythic affix; −1 Resolve | Heart of Night, post-game | *Something wants you to write on it.* |
| **Henderson's Scarecrow Hat** | Helm | The first enemy attack each wave hits a scarecrow decoy instead | Henderson's crow problem | *Crows still won't land on it.* |
| **Tom's Oven Mitts** | Gloves | +20% Ember damage; Lio can't be Burned | Baker Tom | *Lio burned every cake anyway.* |
| **Dunn's Tide Table** | Charm | Every 30 s the tide turns: +20% damage, then +20% Defense, and back | Harbormaster Dunn | *High water at noon. Always.* |
| **Statue Pigeon Feather** | Charm | +10% Dodge, +10% gold | The statue, after Ch 15 | *Finally, it gave something back.* |

### Knight
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Thorga's First Shield** | Weapon | Block chance doubled; max 1 attack per second | Orc Allied recipe | *Too big for her, once.* |
| **Wren's Notched Sword** | Weapon | Every 5th hit is a free Shield Bash; −10% Attack | Wren's Trust quest | *One notch per lesson she got wrong.* |
| **Aurel Guard Banner** | Charm | Rally Banner also grants +10% attack speed | Captain Rusk | *Faded. Still flies.* |
| **Plate of the Last Watch** | Armor | +40% Block chance above 50% HP; no Block below | Siege of Wickhaven (Ch 24) | *Nobody left the wall.* |
| **The Wickhaven Door** | Weapon | A sword and a **door**. +30% Block; blocks also protect your constructs and Wisps | Siege of Wickhaven (Ch 24) | *Mae wants it back on its hinges.* |
| **Hollis's Parade Shield** | Weapon | Enemies falter twice as often; −15% Attack | Hollis's gate quest | *Polished. Never used. Until now.* |
| **Wren's Briarfield Ribbon** | Charm | Each block: +1% CHA for the battle (max +30%) | Wren's Trust quest | *She tied it on for luck. Hers.* |
| **Aurel Gift Gauntlets** | Gloves | Sweeping Cut deals 100% Light damage | Arc 6 memory chest | *A king's gift to Aldric. Never worn.* |

### Breaker
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Kara's Practice Hammer** | Weapon | Hits always stun; stuns last twice as long | Dwarf Allied recipe | *Too heavy to practice with. That was the point.* |
| **Aldric's Greatsword, Reforged** | Weapon | +25% damage per Allied companion; can't be equipped with none | Post-game | *Lighter now.* |
| **Varka's Cairnstone** | Amulet | +30% Frost damage; Freeze lasts until the enemy is hit | Elder Varka | *One stone for every winter.* |
| **Runner's Wraps** | Gloves | +1% Attack per 1% missing HP (up to +50%) | Thorga's grandfather | *He ran the whole way. Twice.* |
| **Thorga's Training Log** | Weapon (maul) | Hits ignore 30% of enemy Defense; can't crit | Thorga's Trust quest | *Bark still on.* |
| **Frost Banner Pole** | Weapon (axe) | War Cry also applies 3 Chill to every enemy | Orc quest: the stolen Frost Banner | *Heavier with the banner on.* |
| **Grumbles' Mittens** | Gloves | +30% stun duration; −20% attack speed | Old Grumbles, after Ch 10 | *Size: troll.* |
| **Bearclan Shoulder** | Armor | *Not Today* can trigger twice per battle | Mossback bear-folk | *Two bears said it fit.* |

### Assassin
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Ashfang's Fang** | Weapon | Rend stacks to 8; Rend kills heal 3% HP | Beastkin quest | *He'll want to know how it went.* |
| **Fox Riddle-Mask** | Helm | Fox Step leaves a decoy that enemies attack for 2 s | Fox Tribe riddle contest | *Bramble cheated. You still won.* |
| **Smokeweaver's Hood** | Helm | Lantern Smoke lasts twice as long; you can't be targeted for 1 s after it | Arc 2 boss | *Smells of campfire.* |
| **Truffle's Collar Bell** | Charm | Hunt reactions also apply Mark | Mossback secret | *Doesn't ring. Never did.* |
| **Pip's Slingshot** | Charm | Every 6 s a pebble Dazzles the strongest enemy | Pip, after Ch 6 | *He aimed it at Lio first.* |
| **Bramble's Cheat Sheet** | Charm | +25% crit chance against enemies that haven't attacked yet | Fox Tribe riddle contest (second place) | *Every answer, in tiny writing.* |
| **Mistwood Cloak** | Armor | +20% Dodge for 3 s after each kill | Sylvanreach secret | *You only notice it when it's gone.* |
| **Gloomhound's Old Collar** | Ring | Rend Flurry's last strike executes enemies below 10% HP | Gloomhound Alpha on Night+ | *He just wanted a walk.* |

### Archer
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Ithiel's Quill-Bow** | Weapon | Marking Arrow fires twice | Elf Allied recipe | *Writes better than it shoots. It shoots very well.* |
| **Sereth's Silver String** | Ring | Marking Arrow marks 2 enemies | Lady Sereth | *Plucked once, it hums for an hour.* |
| **Rusk's Old Quiver** | Charm | Every 4th arrow is a Piercing Shot | Captain Rusk | *Patched with a guard's cloak.* |
| **Seedwood Longbow** | Weapon | Arrows that kill grow a sapling: +5% attack speed per sapling this battle (max 5) | Old Mother Oak | *Plant what you take.* |
| **Ithiel's Ink Bracers** | Gloves | +2% attack speed per journal page found | Ithiel's letter quest | *Ink on the cuffs.* |
| **Gate Tower Bow** | Weapon | +50% damage to the first enemy each wave | Wickhaven gate, after Hollis reopens it | *Left on the tower, still strung.* |
| **Starleaf Hunting Horn** | Charm | At the start of each wave, Mark the 3 farthest enemies | Elf quest: the burned seed | *One note, very far.* |
| **Eclipse Arrowhead** | Ring | +25% Star damage; at night, +15% crit chance | Eclipse Fields (Ch 23) | *Still dark in the middle.* |

### Mage
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Coralie's Lost Circlet** | Helm | +15% chance for Light Arts to cast twice | Merfolk Allied recipe | *She didn't lose it. She gave it away.* |
| **Bramble's Spare Staff** | Weapon | Wisps use your crit chance and crit damage | Beastkin Allied recipe | *It's his only staff.* |
| **Maris's Chalk** | Charm | Lenses +20% effect | Teacher Maris | *Worn down to a nub. Every word counted.* |
| **Nerissa's Pearl** | Amulet | Soak also lowers enemy damage by 15% | Queen Nerissa | *Heavier than it looks.* |
| **Coralie's Songbook** | Charm | Tide Song pulses twice as fast; −20% pulse damage | Coralie's Trust quest | *Every note slightly wrong. Still works.* |
| **Marsh Lily** | Amulet | Soaked enemies can't regenerate and take +10% Frost damage | Merfolk quest: the Sunken Marsh | *Blooms again.* |
| **Cairn Singer's Staff** | Weapon | Frost Nova leaves ice that Chills every second | Frostpeak secret | *Hums in the cold.* |
| **Shrine of Dawn Bell** | Charm | Light Arts cast in the first 5 s of a battle deal +50% | Shrine of Dawn | *Rung once a morning.* |

### Artificer
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Sal's Barrel Valve** | Charm | Constructs apply Soak | Saltmere quest | *Still drips.* |
| **Dagny's Patrol Lamp** | Ring | Constructs Dazzle what they hit | Captain Dagny | *Lit every night for forty years.* |
| **Deepforge Repeater** | Weapon | Fires 3-bolt bursts; 40% less damage per bolt | Ember Mines boss | *Kara calls it "fussy."* |
| **Clockwork Heart** | Amulet | Your first construct each battle can't die for 10 s | Dwarf + Orc reconciliation quest | *Two forges, one tick.* |
| **Kara's First Rivet** | Ring | +1 construct limit; −10% bolt damage | Kara's Trust quest | *Bent. Kept anyway.* |
| **Saltmere Bellows** | Gloves | Bellows Bomb Soaks first, so its Burn triggers Steam | Sal | *Patched with a sail.* |
| **Shaft Nine Hardhat** | Helm | Constructs take 50% less area damage; Lio takes 10% less | Ember Mines secret | *Dented. Did its job.* |
| **Windmill Cog** | Amulet | Every 4th construct comes out instantly with no cooldown | Henderson's windmill | *Turned for sixty years.* |

### Aldric's Burden (story set, any class)
The only set not tied to a class (the 36 class sets are in [`item-sets.md`](item-sets.md)). Four pieces (helm, armor, gloves, boots) found in the Hollow Keeper's lair in Arc 7–9.

| Pieces | Bonus |
|---|---|
| 2 | +30% Attack |
| 4 | **+50% all stats**, then **−10% all stats per companion** whose passive is active |

On paper it's the strongest set in the game, for a hero who walks alone. After Ch 22 Lio never does, so a Lio with full Trust gets almost nothing from it. After the epilogue, Kara mends it into **Aldric's Coat, Mended**: 4 pieces give **+5% all stats per Allied race**. Flick has one line when it changes: *"There. That's how he should've worn it."*

---

## 10. Upgrading

### Polish (any lantern post, Arc 1)
Flick polishes a **slot**, not an item. Swap gear freely: the polish stays.

| | |
|---|---|
| Effect | +4% to the slot item's **base stats** per Polish level (not affixes) |
| Cost | Gold, rising per level |
| Max level | **5 per rank** (Wick 5 → Keeper 45), then +1 per Keeper Star |
| Dwarf gear | A Dwarf item in the slot makes its Polish **30% cheaper** (the Dwarf "cheaper upgrades" bonus) |

Polish is shared by both loadouts, so the second one is never behind.

### Kara's forge (Wickhaven dwarf district, Arc 5)
| Action | Does | Cost |
|---|---|---|
| **Reforge** | Reroll one unsealed affix | Lantern Shards + the item's race material |
| **Seal** | Lock one affix so Reforge never touches it (1 per item) | Lantern Shards |
| **Temper** | Raise one affix's tier by one (up to the item level's max) | Shards + Ember Ore |
| **Craft** | Make a base item: pick slot, race, weight or weapon type. Rarity rolls with the Lantern odds +1 level. | Shards + race material + gold |
| **Recipe** | Forge a Storied item from an Allied recipe | Recipe materials |
| **Salvage** | Break an item into Lantern Shards (more for higher rarity) and its race material | — |

### Race materials
Used for Kara's forge **and** for Trust gifts, so salvaging feeds friendships too.

| Race | Material |
|---|---|
| Human | Wickhaven Wool |
| Beastkin | Braided Grass |
| Merfolk | River Pearl |
| Orc | Frost-iron Scrap |
| Dwarf | Ember Ore |
| Elf | Silverwood Twig |

---

## 11. Firstlight

Kara and Thorga forge **Firstlight** in Ch 14, in the shape of Lio's first class's weapon (see [`hero-builds.md`](hero-builds.md#firstlight-ch-14)).

| Rule | |
|---|---|
| Item level | **Always Lio's level.** It never needs replacing. |
| Rarity | Legendary; Lio picks its 4 affixes at the forge, one at a time as he lights Beacons 5–8 |
| Race | **Dwarf and Orc** at once: counts as both for Concord. No race drawback. |
| Arc 7 | It's non-Human, so it locks with the other slots (*"You didn't ask."*). Lio fights with the old flour-cupboard sword. |
| Ch 22 | When Lio asks for help, Kara and Thorga reforge it so it can **also take the second class's shape**: Firstlight works in both loadouts. |

---

## 12. Bag and equipping

### The bag
| Rule | |
|---|---|
| Gear space | 200 items. Materials, Pantry and Light items stack without limit. |
| **Lio's chest** | At Mae's house: 300 more gear spaces |
| **Bag full** | New drops salvage automatically, lowest value first. Nothing is ever deleted. |
| **Auto-salvage filter** | By rarity (default: Common), always keeping upgrades, Storied items and set pieces you don't own yet |
| **Lock** | Locked items are never salvaged |
| **Shared gear** | An item can sit in both loadouts at once (the Vigil loadout too) |

### Equipping
- **Compare** shows the Power change for the active loadout, Discord/Concord changes and requirement penalties in one line.
- **Upgrade arrows** on icons say which loadout it helps: **↑1**, **↑2** or both.
- **Equip best** (per loadout) counts requirements, Discord and Concord, set bonuses and the loadout's class.
- **Memory mode:** Aldric has his own fixed kit (Kara's greatsword, Human-only gear). Items found in memories go to Lio's bag.

### Tooltip sketch
```
┌──────────────────────────────────┐
│ STARLEAF LONGBOW        ◆ Epic   │
│ Elf · Bow · iLvl 37      🔒       │
├──────────────────────────────────┤
│ 94 damage · 1.0 / s              │
│ Arrows pierce 1 enemy            │
│ Needs 102 DEX  (you: 96 → 94%)   │
├──────────────────────────────────┤
│ Elf: +6% crit, +4% atk speed     │
│      −5% max HP                  │
├──────────────────────────────────┤
│ +14% Attack            ●●●○○○○   │
│ +3% crit chance        ●●○○○○○   │
│ +1 pierce (Archer)     ●●●○○○○   │
├──────────────────────────────────┤
│ Power +312 (Loadout 1) ↑1        │
│ [Equip]  [Compare]  [Salvage]    │
└──────────────────────────────────┘
```

---

## 13. Potions, quest items and Wisps

- **Potions** (belt potions, tonics, overworld brews) and **quest items** (deliveries, keys, letters, keepsakes): [`consumables-and-quest-items.md`](consumables-and-quest-items.md).
- **Wisps** (the game's pets) and Wisp items: [`pets.md`](pets.md).

---

## 14. Unlock order

| Arc | Items |
|---|---|
| 1 | Gear (8 slots), starter bases, rarities up to Rare, Lantern Reveal, Polish, overworld chests, the Vigil chest, belt potions |
| 2 | Class weapons matter (First Path), **class sets** start dropping, race traders, Storied items, auto-reveal, charms |
| 3 | Second weapon bases, Epic drops from bosses, Lenses and Wisps |
| 4 | Second loadout (Ch 12), second armor bases |
| 5 | Third weapon bases, Kara's forge, Set Thread, Firstlight (Ch 14) |
| 6 | Long Night sets, Keeper's Locket |
| 7 | Legendary boss drops, Aldric's Burden |
| 8 | Allied recipes in full, Firstlight's second shape |
| Post-game | Mythics in numbers, iLvl 100+, tier VII affixes, Night sets, Aldric's Coat, Mended |

---

## Open questions

- **Bag size:** 200 + 300 enough, or let the chest grow with the story?
- **Armor weights:** keep three weights, or drop them (race only) for an even simpler bag?
- **Storied drop rate:** 20% per boss clear feels right for a story game; Night+ re-clears could be the farm.
- **Lantern Reveal on replay:** should a new save start with Lantern level 1 again? (Yes by default: every save is a fresh Keeper.)
