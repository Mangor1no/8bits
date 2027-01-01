# Hero Items

> Status: draft v0.1. Numbers are placeholders for the balance pass.
> Related: [`hero-builds.md`](hero-builds.md) (attributes, classes, Lenses), [`races-gear-trust.md`](races-gear-trust.md) (race bonuses, Discord, Concord), [`progression.md`](progression.md) (item level curve), [`overworld.md`](overworld.md) (cooking, chests, the Vigil).

## Goals

| Goal | How |
|---|---|
| **Items serve builds** | Every item says which build it's for: weapon type, armor weight, class-tagged affixes, Storied effects. |
| **Three readable layers** | **Race** (bonus + drawback) · **Base** (weapon type, armor weight, jewelry kind) · **Rarity and affixes** (random rolls). |
| **Two ways to get gear** | Gear **drops from defeated monsters** or is **bought in shops**. Chests and quests give gold, materials, gems and potions, never gear. **The story never gives, takes, breaks or locks gear.** |
| **Make it yours** | Any piece can be **forged** (+1 to +15) for more stats and **enchanted** with **gems** (also dropped by monsters) for special effects. |
| **Risk, with protection** | Forging can **fail** and reset an item to +0; taking a gem out can **break** it. **Talismans** (bought with diamonds) protect against both or raise the odds. Forge levels can still be **moved** to a new item, and a full bag salvages instead of deleting. |
| **Hands free for the fight** | Potions sit on a **belt**: one button drinks the first slot, and each slot also drinks itself by a rule the player sets (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md)). |
| **Story on the items** | Named items (Storied) belong to people Lio meets. The flavor line is one sentence, never a lore dump. |
| **Small art budget** | Gear **doesn't change Lio's outfit** (the story and cosmetics do). Only the **weapon** is drawn. |

---

## 1. Item families

| Family | What | Bag tab |
|---|---|---|
| **Gear** | 8 equipment slots (§2), including **36 class sets** ([`item-sets.md`](item-sets.md)) | Gear |
| **Light items** | Lenses, Art Pages (see [`hero-builds.md`](hero-builds.md#8-elements-reactions-lenses)) | Light |
| **Potions** | Belt potions, tonics, overworld brews ([`consumables-and-quest-items.md`](consumables-and-quest-items.md#1-potions)) | Potions |
| **Pet items** | Eggs, pet food, treats, toys, pet gear ([`pets.md`](pets.md#7-pet-items)) | Pets |
| **Gems** | 10 kinds × 5 grades, set into gear sockets (§10) | Gems |
| **Materials** | Race materials, herbs (§10). Items, not money. | Materials |
| **Pantry** | Cooking ingredients and cooked meals (see [`overworld.md`](overworld.md#7-cooking)) | Pantry |
| **Quest items** | Deliveries, keys, letters, keepsakes. No stats, never lost ([`consumables-and-quest-items.md`](consumables-and-quest-items.md#2-quest-items)) | Quest |
| **Currencies** | **Gold** and **Diamonds**, the only two ([`economy.md`](economy.md)) | Shown at the top, not in the bag |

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

The race decides the weapon's trim and name. Sprites are built from **21 base silhouettes** with a **race trim** layer on top (6 per weapon type), plus unique sprites for Storied and set weapons. The 21 base silhouettes and their stance animations are drawn ([`art/src/hero/armory.py`](../../art/src/hero/armory.py), sheets in [`art/sprites/hero/weapons/`](../../art/sprites/hero/weapons/); see [*Weapons*](../characters/main-cast.md) in the hero's notes); the race trims are still to draw.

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
| **Element Band** (one per element) | +12% damage of its element |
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
| **Wolf Tooth** | Beastkin | On crit: your pets attack instantly |
| **Carved Acorn** | Beastkin | On dodge: regenerate 2% HP |
| **Bead String** | Beastkin | Every 5th dodge: all your pets attack at once |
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
| **Seed in Glass** | Elf | Marked enemies take +10% damage from pets |
| **Moth Wing** | Elf | On dodge: Mark the attacker |

---

## 6. Rarity

| Rarity | Frame color | Affixes | Gem sockets | Max forge | Base stat multiplier | Race bonus / drawback |
|---|---|---|---|---|---|---|
| Common | Linen `#B8B2A6` | 0 | 0 | +5 | ×1.0 | ×1.0 / ×1.0 |
| Uncommon | Moss `#6FAF5A` | 1 | 1 | +7 | ×1.1 | ×1.2 / ×1.05 |
| Rare | Sea `#4A86C8` | 2 | 1 | +9 | ×1.2 | ×1.4 / ×1.1 |
| Epic | Heather `#9A6AC8` | 3 | 2 | +11 | ×1.35 | ×1.6 / ×1.15 |
| Legendary | Lantern gold `#E8B04B` | 4 | 2 | +13 | ×1.5 | ×1.8 / ×1.2 |
| Mythic | Silver-white `#F2F4F7` + shimmer | 4 + 1 **Mythic affix** | 3 | +15 | ×1.7 | ×2.0 / ×1.25 |
| **Set** | Rose `#D46A8C` | Set bonus + 2 random | 2 | +12 | ×1.4 | Fixed race per piece |
| **Storied** | Bronze `#B8742A` | Fixed effect + 2 random | 1 | +12 | ×1.4 | Normal for its race |
| **Radiant** | Diamond blue `#7FE0F0` + sparkle | Radiant effect + 4 **chosen** | 3 | +15 | ×1.5 | Chosen race, ×1.8 / ×1.2 |

**Set** items belong to one of 36 class sets ([`item-sets.md`](item-sets.md)). **Storied** items are named items with a fixed effect that changes how a build plays (§9). Neither is a "better Legendary": they're build pieces. **Radiant** items are sold for diamonds at Marlo's cart ([`economy.md`](economy.md#3-radiant-gear-the-diamond-shop)); Mythic drops still have stronger raw stats.

---

## 7. Item level and affixes

### Item level (iLvl)
**Every piece of gear has a level: the level of the monster that dropped it.** All of its numbers (base damage, Defense, HP, implicits, affix ranges, the requirement) scale with that level: `× 1.05^(iLvl − 1)`. A level 20 sword is a level 20 sword whatever its rarity, set or name.

| Source | Monster level, so item level |
|---|---|
| Shadows in a chapter's region | The chapter's target level (see [`progression.md`](progression.md#1-level-targets-by-chapter)), ±1 |
| Elite shadows | Target level **+ 1** |
| Bosses | Target level **+ 2** |
| Stray shadows at night | The region's target level |
| **Night+ replays** (post-game) | Lio's level **+ 2**: the way to get **high-level versions of early drops** (sets, Storied items) |
| The Vigil | The boss wave's monster level (rises with the wave, **never above Lio's level**) |
| Shadow Rifts | Floor level, from 100 upward with no end |
| Shops (no monster) | The level of the strongest region Lio has cleared, rounded down to 5 |

So gear is **outgrown**: a Rare from Ch 2 is beaten by a Common from Ch 9. Higher rarity, forging and gems make a piece last longer, but a new region always brings stronger drops. Item levels keep going past 100 (Keeper levels, Rifts), so gear never stops improving.

### Affix tiers
Each affix rolls a tier allowed by the item level. Higher tiers have bigger ranges.

| Tier | I | II | III | IV | V | VI | VII |
|---|---|---|---|---|---|---|---|
| Item level | 1 | 15 | 30 | 50 | 70 | 90 | 120 (post-game) |

Tooltips show the tier as pips (●●●○○○○) so players can judge an item at a glance.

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
| | +% gem find | Ring, charm | 10–12% |
| | +% Vigil earnings | Amulet, charm | 10–12% |
| | +% item rarity (monster drops) | Helm, charm | 8–10% |

### Class-tagged affixes
Only roll on weapons of that class (and on Legendary+ amulets). They're what makes a dropped weapon feel like it was meant for your build.

| Class | Affixes |
|---|---|
| Knight | +% Block chance · +% Aura Art effect · Block heals 0.5% HP |
| Breaker | +% stun duration · +% damage while below 50% HP · +% Freeze duration |
| Assassin | +% Rend damage · +1 max Rend stack · +% crit chance after a dodge |
| Archer | +% Mark effect · +1 pierce · +% damage to the farthest enemy |
| Mage | +% Spell Art area · +% pet damage · +% damage to Soaked enemies |
| Artificer | +% construct HP · +% construct damage · **+1 construct limit** (Legendary and up) |

### Mythic affixes
Mythic items add one of these on top of their four affixes. Only one Mythic affix counts at a time (the highest wins).

| Mythic affix | Effect |
|---|---|
| **Twinlight** | Light Arts have a 10% chance to cast twice |
| **Kindred** | +3% all stats per Allied race |
| **Prismatic** | Prism triggers with 2 elements instead of 3 |
| **Undimmed** | Your first Resolve each battle restores full HP |
| **Shared Burden** | 15% of damage Lio takes goes to his constructs and pets instead |
| **Dawn's Patience** | +1% damage per second in battle, up to +30% |
| **Echo Step** | Every dodge casts Flare Slash |
| **Borrowed Flame** | Your pets take your weapon's element and ailment |

---

## 8. Getting items

Gear comes from **two places only: defeated monsters and shops.** No exceptions: the story never gives, takes, breaks or locks gear. Chests and quests give gold, materials, gems, potions, Art Pages, Lenses and journal pages, but never gear.

**Starting out:** Lio starts with every slot empty and swings the lantern (a weak basic attack). The **first monster drop of the game is always a Common weapon**, so the first fight is short. After each path choice (Ch 5, Ch 12) the next drop is a Common weapon of that class ([`drops.md`](drops.md#2-gear-drop-chance)).

### Monster drops
Every chance and the rarity table live in **[`drops.md`](drops.md)**. In short:

| Monster | Gear drop |
|---|---|
| **Shadow** | 6% |
| **Elite** | 25%, with a 25% chance to go one rarity up |
| **Boss** | 2 items on first clear and Night+ (1 on a re-fight), at least Rare (at least Epic from level 30), plus a 20% roll for its Storied item |
| **The Vigil** | Only **boss waves** drop gear: 20% playing, 10% offline. Offline drops wait in the **Vigil chest**. |
| **Rifts** | 4% per monster; floor bosses 1 Epic+ item |

**Rarity depends on the dropping monster's level** (Legendary from level 30, Mythic from 45), not on the chapter. *+% item rarity* bonuses make Rare and better more likely, up to +100%. Most players find their first Legendary in Arc 5 and their first Mythic in Arc 8–9.

**Race on drops:** weighted toward the region it dropped in (60% the local race, 40% races already met). Races not yet met never drop, so early bags aren't full of gear you'd take Discord for.

### Shops
| Shop | Where, when | Sells |
|---|---|---|
| **Hob's smithy** | Wickhaven, Ch 1 | Common–Uncommon weapons, Plate and Leather of races met (restocks daily), always including a Common weapon of each of Lio's classes; Training and Long Night set pieces (missing pieces only, for gold); **forging, enchanting, salvage** (§10) |
| **Race traders** | Each race's hub, when the race joins | That race's gear, better with **Trust**: Friendly adds Uncommon, Trusted Rare and the race's set pieces (missing pieces only), Devoted one Epic per day. Each trader also sells that race's **Storied items** once Trust is high enough (§9), and at **Allied** its Allied set. |
| **Kara's forge** | The great forge in the Ember Mines from Ch 14; also her forge in Wickhaven's dwarf district once the dwarves move in (Arc 5) | Forging **past +10** and Night set pieces (post-game, missing pieces only) |
| **Lina's**, the tailor | Wickhaven, Ch 1 | The same for **Woven** gear: caps, robes, mitts, felt shoes, always one Common of each; cloaks and hats for Lio's wardrobe (looks only) |
| **Yarrow's apothecary** | Wickhaven, Ch 1 | Belt potions, tonics and **herbs** for brewing |
| **Tom's bakery** | Wickhaven, Ch 1 | Buns and loaves (buffs), flour for the kitchen |
| **Dora's** | Wickhaven, Ch 1: her shop, and by day her cart on the green | Flowers: **Trust gifts** that everybody likes |
| **June's shop** | Wickhaven, the western end of the high street | **Pet** gear and supplies only (see [`pets.md`](pets.md)) |
| **The carts** | Wickhaven, by day: Odo and Tobin on the market, Linnet on the green, Tilda over the river (she stays at night) | Odo: cabbages and what the fields give, for the kitchen. Tobin, tinker: pans and jugs, materials. Linnet: toys, for children and pets (gifts). Tilda: books, recipes and journal pages that Lio has missed |
| **Hollis's museum booth** | Wickhaven | A few Storied curiosities |
| **Marlo's Glimmer Cart** | Wickhaven, on the green beside the market, Ch 1, and the **Shop** tab anywhere | **Radiant gear** for Lio and pets, and **talismans**, for **diamonds** only ([`economy.md`](economy.md#3-radiant-gear-the-diamond-shop)) |

**A shop looks like what it sells.** Nobody has to read a sign to find one: see the town rules in [`overworld.md`](overworld.md#11-wickhaven-hub-town).

Every shop except Marlo's takes **gold**, which comes from monsters, the Vigil, chests, quests and salvage, so shop purchases are earned by fighting. Prices: [`economy.md`](economy.md#1-gold).

---

## 9. Storied items

Storied items have a **fixed effect** and **two random affixes**. Each one belongs to someone, and the tooltip says it in one line. **60 in total**: 8 per class plus 12 for anyone.

**Where they come from:** every Storied item is either a **drop** or sold in a **shop**:
- **Drop: a boss** — 20% chance on each clear (Night+ re-clears too).
- **Drop: a region's monsters** — 0.3% chance per kill in that region.
- **Shop** — a race trader once Trust reaches the listed tier, or a Wickhaven shop. Bought once; it can be bought again if salvaged.

Found Storied items are recorded in **Flick's Ledger** (a collection page per save), with silhouettes for missing ones and a hint for where to look.

### Any class
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Hollis's Chain of Office** | Amulet | +60% gold and XP; you can't crit | Human trader (Trusted) | *"Return it after the parade." He never asked.* |
| **Old Grumbles' Nightcap** | Helm | +30% Vigil earnings; −10% attack speed while exploring | Drop: Avalanche Troll (Ch 10) | *Still warm.* |
| **Mae's Spare Spectacles** | Helm | +20% damage with the boss's weak element; weaknesses shown before the fight | Hollis's museum booth (after Ch 15) | *They're not spare.* |
| **Biscuit's Chewed Boot** | Boots | +15% Dodge. Lio trips on his scarf twice as often (looks only) | Drop: Gloomhound Alpha (Ch 1) | *Left, specifically.* |
| **Elise's Thimble** | Charm | The first lethal hit each battle leaves Lio at 1 HP (separate from Resolve) | Drop: Shadows of Despair (Ch 18) | *She mended everything twice.* |
| **Pip's Lucky Pebble** | Charm | +25% gold and gem find from chests | Drop: Shadowed Pip (Ch 6) | *It's lucky. He checked.* |
| **Brokk's Ledger Key** | Ring | +1% all stats per 10 Storied items found | Dwarf trader (Trusted) | *Three hundred years, settled.* |
| **The Unwritten Page** | Charm | Doubles your Mythic affix; −1 Resolve | Drop: Heart of Night Rift monsters (post-game) | *Something wants you to write on it.* |
| **Henderson's Scarecrow Hat** | Helm | The first enemy attack each wave hits a scarecrow decoy instead | Drop: Wickhaven Outskirts monsters | *Crows still won't land on it.* |
| **Tom's Oven Mitts** | Gloves | +20% Ember damage; Lio can't be Burned | Tom's bakery | *Lio burned every cake anyway.* |
| **Dunn's Tide Table** | Charm | Every 30 s the tide turns: +20% damage, then +20% Defense, and back | Merfolk trader (Trusted) | *High water at noon. Always.* |
| **Statue Pigeon Feather** | Charm | +10% Dodge, +10% gold | Drop: stray shadows in Wickhaven at night | *Finally, it gave something back.* |

### Knight
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Thorga's First Shield** | Weapon | Block chance doubled; max 1 attack per second | Orc trader (Allied) | *Too big for her, once.* |
| **Wren's Notched Sword** | Weapon | Every 5th hit throws a free Dawn Shield; −10% Attack | Human trader (Devoted) | *One notch per lesson she got wrong.* |
| **Aurel Guard Banner** | Charm | Lio gets +10% attack speed inside Sanctuary Bell | Human trader (Friendly) | *Faded. Still flies.* |
| **Plate of the Last Watch** | Armor | +40% Block chance above 50% HP; no Block below | Drop: The Night Herald (Ch 24) | *Nobody left the wall.* |
| **The Wickhaven Door** | Weapon | A sword and a **door**. +30% Block; blocks also protect your constructs and pets | Drop: Siege of Wickhaven monsters (Ch 24) | *Mae wants it back on its hinges.* |
| **Hollis's Parade Shield** | Weapon | Enemies falter twice as often; −15% Attack | Hollis's museum booth | *Polished. Never used. Until now.* |
| **Wren's Briarfield Ribbon** | Charm | Each block: +1% CHA for the battle (max +30%) | Drop: Whispering Woods monsters | *She tied it on for luck. Hers.* |
| **Aurel Gift Gauntlets** | Gloves | Chain of Dawn ends in a burst of light: 300% Light damage within 2 tiles | Drop: Arc 6 memory monsters | *A king's gift to Aldric. Never worn.* |

### Breaker
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Kara's Practice Hammer** | Weapon | Hits always stun; stuns last twice as long | Dwarf trader (Allied) | *Too heavy to practice with. That was the point.* |
| **Aldric's Greatsword, Reforged** | Weapon | +25% damage per Allied companion; can't be equipped with none | Drop: The Hollow Keeper on Night+ (post-game) | *Lighter now.* |
| **Varka's Cairnstone** | Amulet | +30% Frost damage; Freeze lasts until the enemy is hit | Orc trader (Trusted) | *One stone for every winter.* |
| **Runner's Wraps** | Gloves | +1% Attack per 1% missing HP (up to +50%) | Drop: The Ice Warden (Ch 11) | *He ran the whole way. Twice.* |
| **Thorga's Training Log** | Weapon (maul) | Hits ignore 30% of enemy Defense; can't crit | Orc trader (Devoted) | *Bark still on.* |
| **Frost Banner Pole** | Weapon (axe) | Blizzard also applies 1 Chill with every hit | Drop: Frostpeak monsters | *Heavier with the banner on.* |
| **Grumbles' Mittens** | Gloves | +30% stun duration; −20% attack speed | Drop: Avalanche Troll (Ch 10) | *Size: troll.* |
| **Bearclan Shoulder** | Armor | *Not Today* can trigger twice per battle | Beastkin trader (Trusted) | *Two bears said it fit.* |

### Assassin
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Ashfang's Fang** | Weapon | Rend stacks to 8; Rend kills heal 3% HP | Beastkin trader (Devoted) | *He'll want to know how it went.* |
| **Fox Riddle-Mask** | Helm | Fox Step leaves a decoy that enemies attack for 2 s | Beastkin trader (Friendly) | *Bramble cheated. You still won.* |
| **Redrunner's Hood** | Helm | Red Fox lasts twice as long; Lio can't be targeted for 1 s when it starts | Drop: Bramblebeast (Ch 4) | *Still warm from the last run.* |
| **Truffle's Collar Bell** | Charm | Hunt reactions also apply Mark | Drop: Mossback Hills monsters | *Doesn't ring. Never did.* |
| **Pip's Slingshot** | Charm | Every 6 s a pebble Dazzles the strongest enemy | Drop: Shadowed Pip (Ch 6) | *He aimed it at Lio first.* |
| **Bramble's Cheat Sheet** | Charm | +25% crit chance against enemies that haven't attacked yet | Beastkin trader (Trusted) | *Every answer, in tiny writing.* |
| **Mistwood Cloak** | Armor | +20% Dodge for 3 s after each kill | Drop: Sylvanreach monsters | *You only notice it when it's gone.* |
| **Gloomhound's Old Collar** | Ring | Thousand Cuts's last strike executes enemies below 10% HP | Drop: Gloomhound Alpha on Night+ | *He just wanted a walk.* |

### Archer
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Ithiel's Quill-Bow** | Weapon | Venom Bloom fires twice | Elf trader (Allied) | *Writes better than it shoots. It shoots very well.* |
| **Sereth's Silver String** | Ring | Venom Bloom's cloud also Marks every enemy inside | Elf trader (Trusted) | *Plucked once, it hums for an hour.* |
| **Rusk's Old Quiver** | Charm | Every 4th arrow is a Pinning Shot | Human trader (Trusted) | *Patched with a guard's cloak.* |
| **Seedwood Longbow** | Weapon | Arrows that kill grow a sapling: +5% attack speed per sapling this battle (max 5) | Drop: The Thornmother (Ch 2) | *Plant what you take.* |
| **Ithiel's Ink Bracers** | Gloves | +2% attack speed per journal page found | Elf trader (Devoted) | *Ink on the cuffs.* |
| **Gate Tower Bow** | Weapon | +50% damage to the first enemy each wave | Hob's smithy (after the trade gate reopens) | *Left on the tower, still strung.* |
| **Starleaf Hunting Horn** | Charm | At the start of each wave, Mark the 3 farthest enemies | Drop: Thornwall Sentinel (Ch 19) | *One note, very far.* |
| **Eclipse Arrowhead** | Ring | +25% Star damage; at night, +15% crit chance | Drop: Gloom Colossus (Ch 23) | *Still dark in the middle.* |

### Mage
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Coralie's Lost Circlet** | Helm | +15% chance for Light Arts to cast twice | Merfolk trader (Allied) | *She didn't lose it. She gave it away.* |
| **Bramble's Spare Staff** | Weapon | Pets use your crit chance and crit damage | Beastkin trader (Allied) | *It's his only staff.* |
| **Maris's Chalk** | Charm | Lenses +20% effect | Drop: The Siren of Grey Water (Ch 8) | *Worn down to a nub. Every word counted.* |
| **Nerissa's Pearl** | Amulet | Soak also lowers enemy damage by 15% | Merfolk trader (Devoted) | *Heavier than it looks.* |
| **Coralie's Songbook** | Charm | Ball Lightning zaps twice as fast; −20% damage a zap | Merfolk trader (Trusted) | *Every note slightly wrong. Still works.* |
| **Marsh Lily** | Amulet | Soaked enemies can't regenerate and take +10% Frost damage | Drop: Bog Wyrm (Ch 9) | *Blooms again.* |
| **Cairn Singer's Staff** | Weapon | Storm Rune lasts 1 s longer and pulls what stands on it toward its middle | Drop: Frostpeak monsters | *Hums in the cold.* |
| **Shrine of Dawn Bell** | Charm | Light Arts cast in the first 5 s of a battle deal +50% | Drop: The Mirror Knight (Ch 5) | *Rung once a morning.* |

### Artificer
| Item | Slot | Effect | Source | Line |
|---|---|---|---|---|
| **Sal's Barrel Valve** | Charm | Constructs apply Soak | Merfolk trader (Friendly) | *Still drips.* |
| **Dagny's Patrol Lamp** | Ring | Constructs Dazzle what they hit | Dwarf trader (Friendly) | *Lit every night for forty years.* |
| **Deepforge Repeater** | Weapon | Fires 3-bolt bursts; 40% less damage per bolt | Drop: Cinder Golem (Ch 14) | *Kara calls it "fussy."* |
| **Clockwork Heart** | Amulet | Your first construct each battle can't die for 10 s | Dwarf trader (Devoted) | *Two forges, one tick.* |
| **Kara's First Rivet** | Ring | +1 construct limit; −10% bolt damage | Dwarf trader (Trusted) | *Bent. Kept anyway.* |
| **Saltmere Bellows** | Gloves | Bouncing Bomb Soaks first, so its Burn triggers Steam | Drop: The Lost Caravan (Ch 7) | *Patched with a sail.* |
| **Shaft Nine Hardhat** | Helm | Constructs take 50% less area damage; Lio takes 10% less | Drop: Ember Mines monsters | *Dented. Did its job.* |
| **Windmill Cog** | Amulet | Every 4th construct comes out instantly with no cooldown | Drop: Shade Sentinel (Ch 3) | *Turned for sixty years.* |

### Aldric's Burden (story set, any class)
The only set not tied to a class (the 36 class sets are in [`item-sets.md`](item-sets.md)). Four pieces (helm, armor, gloves, boots) that **drop from monsters in Arc 7–9**.

| Pieces | Bonus |
|---|---|
| 2 | +30% Attack |
| 4 | **+50% all stats**, then **−10% all stats per companion** whose passive is active |

On paper it's the strongest set in the game, for a hero who walks alone. A Lio who fights with companions gets almost nothing from it.

Its twin, **Aldric's Coat, Mended** (same four slots), drops from **Shadow Rifts** (post-game): 4 pieces give **+5% all stats per Allied race**. Flavor line: *"That's how he should've worn it."*

---

## 10. Forging and enchanting

Both happen at **Hob's smithy** in Wickhaven from Ch 1 (forging past +10 needs **Kara's forge**, from Ch 14). Hero gear and pet gear use the same rules; each can only be worn by its owner (hero gear by Lio, pet gear by pets).

### Forging (+1 to +15)
| Rule | |
|---|---|
| **Effect** | Each forge level adds **+5% to the item's base stats** (weapon damage, Defense, body-armor HP, jewelry implicit). +10 = +50%, +15 = +75%. Affixes don't change. |
| **Cap** | By rarity (§6): Common +5 up to Mythic +15. **Hob forges up to +10**; past that it's "dwarf work" at Kara's forge. |
| **Cost** | **Gold only**, rising with forge level and item level ([`economy.md`](economy.md#where-gold-goes)) |
| **Success rate** | Depends **only on the forge level** being reached (table below), never on item level or rarity. Failures don't raise the next attempt's odds. The rate is shown before every attempt. |
| **Failure** | The item **loses all its forge levels** and goes back to **+0**. The gold is spent. The item itself is never destroyed. |
| **Talismans** | A **Ward Talisman** stops a failure from resetting the item; **Luck Talismans** raise the success rate. Diamonds only, at Marlo's cart ([`economy.md`](economy.md#4-talismans)). |
| **Forge transfer** | Move an item's forge level onto a new item for the same slot (up to the new item's cap) for 25% of what that forge level cost. Always succeeds. |
| **Dwarf gear** | Forges **30% cheaper** (the Dwarf "cheaper upgrades" bonus) |
| **Discounts stack** | Dwarf gear, Kara's passive (−20%) and the Forgemaster Capstone (−50%) multiply: at most −72%. They lower gold only, never the odds. |
| **No undo** | Each attempt is saved the moment it happens; reloading can't take back a failure ([`overworld.md`](overworld.md#8-saving)). |

**Success rate by the level being forged to:**

| Forge to | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 | +11 | +12 | +13 | +14 | +15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Success | 100% | 100% | 95% | 90% | 85% | 80% | 70% | 60% | 50% | 40% | 30% | 25% | 20% | 15% | 10% |
| Ward Talismans needed | — | — | 1 | 1 | 1 | 1 | 1 | 3 | 3 | 3 | 3 | 8 | 8 | 8 | 8 |

**Hob on a failure** (random line): *"Happens."* · *"Steel's stubborn."* · *"Again?"* **On a +10:** he puts down his whittling.

**Forge screen:**
```
┌──────────────────────────────────┐
│ FORGE  Ironbark Maul  +8 → +9    │
│ Success           50%            │
│ Cost              2,000 💰       │
│ If it fails:      back to +0 ⚠   │
├──────────────────────────────────┤
│ [ ] Ward Talisman ×3   (have 4)  │
│     keeps +8 if it fails         │
│ [ ] Luck Talisman  0/3 (have 1)  │
│     +10% each → 60%              │
├──────────────────────────────────┤
│ [Get talismans 💎]      [FORGE]  │
└──────────────────────────────────┘
```

### Gems (enchanting)
Gems **drop from defeated monsters** (**2%** per kill; elites 8%; bosses 1 guaranteed; Vigil boss waves 5%; grades and weights in [`drops.md`](drops.md#5-gems)). Set one in an empty socket and the item gains its effect. Setting a gem into a **filled** socket destroys the gem already there (the game asks twice). **Removing a gem costs gold and can break it** (below).

**Grades:** Chipped → Flawed → Clear → Flawless → **Perfect**. Monsters drop gems up to the grade their level allows (Chipped from iLvl 1, Flawed 20, Clear 40, Flawless 60, Perfect 80). **Three gems of the same kind and grade fuse into one of the next grade** at the smithy. Effects scale ×1 / ×2 / ×3 / ×4 / ×5 by grade; values below are for **Clear**.

| Gem | Element | In a weapon | In armor (helm, body, gloves, boots) | In jewelry (ring, amulet, charm) | **Perfect bonus** (special effect) |
|---|---|---|---|---|---|
| **Sunstone** | Light | Adds Light damage; 6% Dazzle chance | −9% Light damage taken | +9% Light damage | Hits have 5% chance to call a sunbeam (300% Light, Dazzles all) |
| **Amber** | Wild | Adds Wild damage; 6% Rend chance | −9% Wild damage taken | +9% Wild damage | Rend stacks 2 higher |
| **Aquamarine** | Tide | Adds Tide damage; 6% Soak chance | −9% Tide damage taken | +9% Tide damage | Hits on Soaked enemies splash to 2 more |
| **Ice Quartz** | Frost | Adds Frost damage; 6% Chill chance | −9% Frost damage taken | +9% Frost damage | Frozen enemies take +25% damage from Lio |
| **Fire Garnet** | Ember | Adds Ember damage; 6% Burn chance | −9% Ember damage taken | +9% Ember damage | Burn spreads when the enemy dies |
| **Star Sapphire** | Star | Adds Star damage; 6% Mark chance | −9% Star damage taken | +9% Star damage | Crits on Marked enemies deal +50% |
| **Bloodstone** | — | +1.5% life steal | +6% max HP | +3% life steal | Once per battle, below 30% HP: heal 30% |
| **Onyx** | — | +3% crit chance | +6% Defense | +15% crit damage | Crits Dazzle for 1 s |
| **Jade** | — | +6% attack speed | +0.3% HP regen per second | −3% cooldowns | Each Light Art cast heals 2% HP |
| **Lanternstone** | — | +9% Light Art damage | Resolve revives with +6% HP | +6 to all attributes | +1 Resolve per battle (counts once) |

**Enchanting cost:** gold per gem set, rising with grade; fusing costs gold too ([`economy.md`](economy.md#where-gold-goes)). **Pet gear** takes the same gems, with the jewelry effect applied to the pet.

### Removing gems
| Gem grade | Removal cost (gold × `g(iLvl)` of the item) | Chance the gem **breaks** and is lost | Gem Ward Talismans to make it safe |
|---|---|---|---|
| Chipped | 50 | 10% | 1 |
| Flawed | 150 | 15% | 2 |
| Clear | 400 | 20% | 3 |
| Flawless | 1,000 | 30% | 4 |
| Perfect | 2,500 | 40% | 5 |

- The gold is paid either way. A broken gem is gone; the socket is left empty and the item is unharmed.
- **Gem Ward Talismans** make the removal safe (no break). **Steady-Hand Talismans** lower the break chance by 10 points each, up to 3. Diamonds only ([`economy.md`](economy.md#4-talismans)).
- Saved instantly, like forging: reloading can't bring a broken gem back.
- Hob: *"Easy going in. Hard coming out."*

### Salvage
Break an item at the smithy (or from the bag) into **gold** (20% of its shop price plus 30% of what its current forge level cost) and its **race material**. **Gems still inside are destroyed** with it; the game warns and offers to remove them first (normal removal rules).

### Race materials
Used for **Trust gifts** and **brewing**, so salvaging feeds friendships too.

| Race | Material |
|---|---|
| Human | Wickhaven Wool |
| Beastkin | Braided Grass |
| Merfolk | River Pearl |
| Orc | Frost-iron Scrap |
| Dwarf | Ember Ore |
| Elf | Silverwood Twig |

---

## 11. Bag and equipping

### The bag
| Rule | |
|---|---|
| Gear space | 200 items. Materials, Pantry and Light items stack without limit. |
| **Lio's chest** | At Mae's house: 300 more gear spaces, **+100 at the start of Arcs 3, 5 and 7** (600 in the end). Never sold. |
| **Bag full** | New drops salvage automatically, lowest value first. Nothing is ever deleted. |
| **Auto-salvage filter** | By rarity (default: Common), always keeping upgrades, Storied items and set pieces you don't own yet |
| **Lock** | Locked items are never salvaged |
| **Shared gear** | An item can sit in both loadouts at once (the Vigil loadout too) |
| **Hero gear vs pet gear** | Separate tabs. Hero gear can only be worn by Lio; pet gear (collar, ribbon, bell) only by pets. |

### Equipping
- **Compare** shows the Power change for the active loadout, Discord/Concord changes and requirement penalties in one line.
- **Upgrade arrows** on icons say which loadout it helps: **↑1**, **↑2** or both.
- **Equip best** (per loadout) counts requirements, Discord and Concord, set bonuses and the loadout's class.
- **Memory mode:** Aldric has no gear screen; he fights with a fixed stat block (a memory doesn't change). Items dropped in memories go to Lio's bag.

### Tooltip sketch
```
┌──────────────────────────────────┐
│ STARLEAF LONGBOW +6     ◆ Epic   │
│ Elf · Bow · iLvl 37      🔒       │
├──────────────────────────────────┤
│ 122 damage · 1.0 / s  (+30%)     │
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
│ ◈ Star Sapphire (Clear): +Star   │
│   damage, 6% Mark chance         │
│ ○ empty socket                   │
├──────────────────────────────────┤
│ Power +312 (Loadout 1) ↑1        │
│ [Equip] [Forge] [Enchant] [Salv.]│
└──────────────────────────────────┘
```

---

## 12. Potions, quest items and pets

- **Potions** (belt potions, tonics, overworld brews) and **quest items** (deliveries, keys, letters, keepsakes): [`consumables-and-quest-items.md`](consumables-and-quest-items.md).
- **Pets** (a side system, with Wisps as one pet family) and pet items: [`pets.md`](pets.md).

---

## 13. Unlock order

| Arc | Items |
|---|---|
| 1 | Gear drops (8 slots), starter bases, rarities up to Rare, **Hob's smithy**: shop, **forging** up to +10 (Ch 1) and **gems and enchanting** (Ch 2), the Vigil chest, belt potions |
| 2 | Class weapons matter (First Path), **class sets** start dropping, race traders, Storied items, charms |
| 3 | Second weapon bases, Epic drops, Lenses |
| 4 | Second loadout (Ch 12), second armor bases |
| 5 | Third weapon bases, Legendary drops, **Kara's forge** (forging past +10) in Ch 14 |
| 6 | Long Night sets, Keeper's Locket |
| 7 | Mythic drops, Aldric's Burden |
| 8 | Allied sets and Storied items at the traders |
| Post-game | Mythics in numbers, iLvl 100+, tier VII affixes, Night sets, Aldric's Coat, Mended |

---

## Decisions
- **Bag size:** the bag stays at 200; Lio's chest grows with the story to 600 (see §11). Auto-salvage handles the rest.
- **Forging past +10 opens in Ch 14** at Kara's forge (confirmed): a story gate on the service, never on gear itself.
- **Armor weights stay** (Plate, Leather, Woven). Each gives a different kind of protection and a full-weight bonus (§4), and they're the easiest way to tell a Knight's helm from a Mage's at a glance.
- **Storied drop rate: 20% per boss clear**, every clear, Night+ included (at Night+ item level). Night+ re-clears are the intended farm, alongside the regional 0.3% and the traders.
