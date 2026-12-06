# Economy: Gold and Diamonds

> Status: draft v0.1. Every number is a placeholder for the balance pass.
> Related: [`items.md`](items.md) (gear, shops, forging, gems), [`pets.md`](pets.md) (pet gear), [`progression.md`](progression.md) (levels and hours), [`overview.md`](../overview.md) (offline and StoreKit decisions).

## Goals

| Goal | How |
|---|---|
| **Two currencies, nothing else** | **Gold** (everyday) and **Diamonds** (rare). No fuel, dust, thread, tickets or energy. Everything else in the bag is an *item*, not money. |
| **Gold is earned by playing** | Fighting, the Vigil, chests, quests and salvage. It pays for every shop, forging, enchanting, Training and pets. |
| **Diamonds are rare and buy one thing** | They drop at a very low rate and are sold in **diamond packs**. They buy **Radiant gear** at Marlo's Glimmer Cart, and nothing else. |
| **One way to pay real money** | **Diamond packs are the only purchase.** No ads, no subscriptions, no VIP, no bundles, no random paid rewards. |
| **Fair to free players** | Radiant gear is never needed. The strongest raw stats in the game (Mythic drops, Night sets) still come from monsters. Every wall is passable for free. |
| **Costs grow with the player** | Gold income and gold prices both scale with level, `g(L) = 1.05^(L − 1)` (the same curve as item level), so a price "feels" the same at level 10 and level 90. |

---

## 1. Gold

### Where gold comes from
| Source | Gold (× `g(L)` of the monster or region level) | Notes |
|---|---|---|
| **Shadow** killed | 5 | Every kill, every battle |
| **Elite shadow** | 25 | |
| **Boss** | 300 | Every clear, including replays |
| **The Vigil** | 10 per wave online · 30% of that offline | Offline cap 8 h, for everyone |
| **Chests** | 50–200 | Overworld chests, nests, boss lairs |
| **Quests and Trust gifts back** | Fixed amounts in the script (e.g. `Gold ×500`) | |
| **Salvage** | 20% of the item's shop price, plus 30% of the gold spent forging it | Also gives the item's race material |
| **Pets** | Releasing a pet: 50 / 150 / 400 / 1,000 / 3,000 by rarity | June finds it a good home (§[pets](pets.md#releasing)) |
| **Gold finders** | +% gold affixes, the *Sweeper's Eye* node, *Pockets* pet trick, Lucky Tonic, Hollis's Chain of Office | Boost every gold source above |

**Target income:** about **2,000 × g(L) gold per active hour** of story play, plus the Vigil.

### Where gold goes
| Sink | Price (× `g` of the item level or Lio's level) |
|---|---|
| **Shop gear** | Common 60 · Uncommon 150 · Rare 400 · Epic 1,000 · set piece 1,500 · Storied 2,500 · Allied set piece 3,000 |
| **Forging** (per level, ×10) | +1 to +10 at Hob's: 2 · 3 · 4 · 6 · 8 · 10 · 13 · 16 · 20 · 25. +11 to +15 at Kara's: 35 · 45 · 60 · 80 · 100 |
| **Forge transfer** | 25% of the gold already spent forging the old item |
| **Enchanting** (setting a gem) | 20 × gem grade (Chipped 1 … Perfect 5). Taking a gem out is free. |
| **Fusing gems** (3 → 1) | Flat: 100 / 300 / 900 / 2,700 gold for Flawed / Clear / Flawless / Perfect |
| **Training** (flat stats) | Rises per Training level; the main long-term gold sink ([`hero-builds.md`](hero-builds.md)) |
| **Pets** | June's shop (food, treats, toys, pet gear), Hatchery upgrades, **rerolls** (stat 100 × rarity tier, trait 200 × rarity tier) |
| **Everyday** | Herbs and ingredients at shops, Tom's bakery, Hollis's museum booth |

**Pacing checks** (placeholders to test):
- Forging a fresh Rare to +9: ~820 × g gold, about **25 minutes** of play.
- An Epic from a shop: about **30 minutes**.
- A full 8-slot kit forged to +10: about **4–5 hours**. Players forge their best pieces, not everything.

### Rules
- **Gold belongs to the save.** Each of the 5 saves has its own gold.
- **Gold is never sold** for real money and never bought with diamonds.

---

## 2. Diamonds

### Where diamonds come from (for free)
Diamonds are **very rare**. A sparkle and a soft chime mark the drop; Flick gasps every time (*"Is that—? It is. Don't spend it on hats."*).

| Source | Chance | Amount |
|---|---|---|
| **Shadow** killed | **0.1%** (1 in 1,000) | 1 |
| **Elite shadow** | **1%** | 1–3 |
| **Boss** (every clear) | **10%** | 5 |
| **The Vigil**, boss waves (every 10th) | **1%** online · 0.5% offline | 1 |
| **Shadow Rifts / Night+** | 0.2% per kill · 10% per floor boss | 1 · 5 |

Nothing raises diamond rates: no affix, pet, tonic or node. Chests, quests and the story never give diamonds.

**Expected free income** (placeholder model): about **100 diamonds over the 60-hour story**, then about **3 per active hour** in the post-game. A free player can afford **one Radiant charm or pet piece around the end of the story**.

### Diamond packs (the only purchase)
| Pack | Price (US, Apple tier) | Diamonds | First purchase of this pack |
|---|---|---|---|
| Pinch | $0.99 | 60 | ×2 |
| Pouch | $4.99 | 330 | ×2 |
| Sack | $9.99 | 700 | ×2 |
| Chest | $19.99 | 1,450 | ×2 |
| Vault | $49.99 | 3,800 | ×2 |
| Hoard | $99.99 | 8,000 | ×2 |

- Bought from the **Shop** tab in the menu or at Marlo's cart, through the Apple purchase sheet (StoreKit 2 consumables, checked on the device).
- **No timers, no "limited offer" pop-ups, no countdowns.** The first-purchase double is permanent until used.
- The pack sheet always shows what the diamonds buy (*"A Radiant weapon is 400 diamonds."*).

### The diamond wallet
| Rule | |
|---|---|
| **Shared by all saves** | Diamonds sit in one wallet on the device, used by any of the 5 saves. Starting a new build never strands a purchase. Dropped and bought diamonds are the same coin. |
| **Kept safe** | The wallet lives in the device Keychain (and iCloud Keychain if the player has it on), so deleting a save or the app doesn't lose it. |
| **Radiant gear stays in its save** | Like all gear, a Radiant item belongs to the save that bought it. |

### What diamonds buy, and what they never buy
| Diamonds buy | Diamonds never buy |
|---|---|
| **Radiant gear** for Lio and for pets (§3) | Gold, XP, levels, Mastery points, attribute points, Trust |
| **Attuning** Radiant gear to a higher item level (§3) | Ordinary gear, set pieces, Storied items, gems, potions, meals |
| | Eggs, pets, rerolls, hatch speed-ups |
| | Story, regions, classes, save slots, skips, Vigil speed or offline time |
| | Anything random |

---

## 3. Radiant gear (the diamond shop)

### Marlo's Glimmer Cart
**Marlo**, a cheerful travelling peddler, parks his cart in Wickhaven's market square from Ch 1 ([`supporting-cast.md`](../characters/supporting-cast.md#marlo-the-peddler)). The same stock opens from the **Shop** tab anywhere. Marlo is a side character with no story role.

- **Fixed catalog, no rotation.** Every item is always there; nothing is timed or random.
- **What shows:** any-class and pet items from the start; a class's items once Lio has chosen that class.

### Rules
Radiant gear follows every normal gear rule ([`items.md`](items.md)): item level, forging, gems, race, owner-only (hero Radiant gear for Lio, pet Radiant gear for pets).

| Rule | |
|---|---|
| **Power** | Base stats **×1.5** (like Legendary). Mythic (×1.7) is still stronger in raw stats. |
| **Radiant effect** | One fixed effect that changes how a build plays (list below) |
| **Affixes** | **4, chosen by the player** at purchase from the slot's affix pool (no random rolls) |
| **Race** | **Chosen** at purchase (Legendary race bonus ×1.8 / drawback ×1.2). Pet Radiant gear has no race, like all pet gear. |
| **Gem sockets** | **3** |
| **Forge cap** | **+15** (Hob to +10, Kara past it, gold as normal) |
| **Item level** | The shop rule: Lio's strongest cleared region, rounded down to 5 |
| **Attune** | Raise a Radiant item's item level to the current shop level. Keeps its forge level, gems and affixes. Costs **40% of its diamond price**. |
| **Salvage** | Gives gold like a Legendary. **Never refunds diamonds**; the game asks twice. |
| **Frame** | Diamond blue `#7FE0F0` with a slow sparkle |

### Prices
| Slot | Diamonds |
|---|---|
| Weapon | 400 |
| Body armor | 300 |
| Helm, gloves, boots, ring, amulet | 240 |
| Charm | 180 |
| Pet gear (collar, ribbon, bell) | 150 |

### Catalog (30 items)

**Any class**
| Item | Slot | Radiant effect |
|---|---|---|
| **Dawnglass Helm** | Helm | Ailments on Lio last 50% shorter |
| **Starlit Boots** | Boots | +10% Dodge; +25% walking speed in the overworld |
| **Prism Band** | Ring | Lio's element hits count as **two stacks** for reactions |
| **Wayfarer's Prism** | Amulet | Concord counts one extra race |
| **Glimmerheart Charm** | Charm | Each battle starts with a shield of 15% max HP |
| **Marlo's Lucky Coin** | Charm | +25% gold from every source |

**Knight**
| Item | Slot | Radiant effect |
|---|---|---|
| **Sunward Bulwark** | Weapon (sword and shield) | Every 5 blocks release a Light wave (150% Attack) |
| **Vowkeeper Plate** | Armor | Aura Arts also affect Lio's pets |
| **Herald's Gauntlets** | Gloves | When an Aura Art ends, heal 8% HP |

**Breaker**
| Item | Slot | Radiant effect |
|---|---|---|
| **Dawnbreaker** | Weapon (maul or axe) | Every 4th hit is an area slam that stuns for 1 s |
| **Avalanche Greaves** | Boots | Stuns spread to one nearby enemy |
| **Bloodiron Helm** | Helm | +1% damage per 1% missing HP (up to +40%) |

**Assassin**
| Item | Slot | Radiant effect |
|---|---|---|
| **Twinlight Daggers** | Weapon | Crits mark the target: the next Art on it deals +20% |
| **Veilsilk Hood** | Helm | Can't be hit for the first 3 s of each battle |
| **Quickstep Wraps** | Boots | Each dodge takes 1 s off the shortest cooldown |

**Archer**
| Item | Slot | Radiant effect |
|---|---|---|
| **Skylark Longbow** | Weapon | Every 5th arrow splits into 3 |
| **Windreader Gloves** | Gloves | +1% crit chance per enemy alive (up to +10%) |
| **Falconer's Mantle** | Armor | Pets deal +30% damage while Lio is above 50% HP |

**Mage**
| Item | Slot | Radiant effect |
|---|---|---|
| **Prismheart Staff** | Weapon | Spell Arts cycle through the six elements, +15% damage |
| **Starweave Robe** | Armor | Every 10th Spell Art has no cooldown |
| **Echo Circlet** | Helm | 15% chance a Spell Art casts twice |

**Artificer**
| Item | Slot | Radiant effect |
|---|---|---|
| **Brasslight Repeater** | Weapon (crossbow) | Constructs fire a bolt whenever Lio crits |
| **Tinker's Goggles** | Helm | Constructs start each battle already built |
| **Cogheart Gauntlets** | Gloves | A destroyed construct explodes for 200% construct damage |

**Pets**
| Item | Slot | Radiant effect |
|---|---|---|
| **Prism Collar** | Collar | +20% to all the pet's stats |
| **Moonthread Collar** | Collar | The pet gets up once per battle at 50% HP |
| **Comet Ribbon** | Ribbon | The pet's hits count as two element stacks |
| **Sunny Ribbon** | Ribbon | Treats give double Bond |
| **Star-Bell** | Bell | The pet's field talent always works at double range |
| **Chorus Bell** | Bell | The pet passes **+50% more** of its passive to Lio |

No Radiant item touches egg rates, diamond rates or Trust.

---

## 4. Currency UI
- **Top bar:** gold and diamonds side by side (`💰 12,480  💎 37`). Tapping diamonds opens the pack sheet; tapping gold shows where it came from today.
- **Prices** always show the currency icon. Diamond prices are never shown in real money inside the game, except on the pack sheet.
- **Confirmations:** any diamond spend over 100 asks once; salvaging Radiant gear asks twice.

---

## Open questions
- Should diamonds also buy **cosmetics** (outfits, weapon skins, follower cosmetics)? Today cosmetics are earned in play (Allied outfits, Festival).
- The old **VIP** (24 h offline cap) is gone. Is the 8 h offline cap right for everyone, or should it rise to 12 h?
- Is **Attune** at 40% of the price too cheap or too dear? Without it, Radiant gear would be outgrown like everything else.
- Should Marlo's catalog grow with content updates (new Radiant items per new arc)?
