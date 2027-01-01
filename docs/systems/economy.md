# Economy: Gold and Diamonds

> Status: draft v0.1. Every number is a placeholder for the balance pass.
> Related: [`items.md`](items.md) (gear, shops, forging, gems), [`pets.md`](pets.md) (pet gear), [`progression.md`](progression.md) (levels and hours), [`overview.md`](../overview.md) (offline and StoreKit decisions).

## Goals

| Goal | How |
|---|---|
| **Two currencies, nothing else** | **Gold** (everyday) and **Diamonds** (rare). No fuel, dust, thread, tickets or energy. Everything else in the bag is an *item*, not money. |
| **Gold is earned by playing** | Fighting, the Vigil, chests, quests and salvage. It pays for every shop, forging, enchanting, Training and pets. |
| **Diamonds are rare and buy two things** | They drop at a very low rate and are sold in **diamond packs**. They buy **Radiant gear** and **Talismans** (forging and gem protection) at Marlo's Glimmer Cart, and nothing else. |
| **What real money buys** | **Diamond packs** and **VIP**, in two kinds: **VIP Lifetime** (one-time: offline cap 8 h → 16 h and the **auto-attack** button) and **VIP Monthly** (subscription: the same plus diamonds every day). Gear and cosmetics are never sold for money. No ads, no bundles, no random paid rewards. |
| **Fair to free players** | Radiant gear and talismans are never needed. The strongest raw stats (Mythic drops, Night sets) come from monsters, forging to +10 is reachable with gold alone, and every wall is passable for free. Talismans mostly matter past +10. |
| **Costs grow with the player** | Gold income and gold prices both scale with level, `g(L) = 1.05^(L − 1)` (the same curve as item level), so a price "feels" the same at level 10 and level 90. |

---

## 1. Gold

### Where gold comes from
| Source | Gold (× `g(L)` of the monster or region level) | Notes |
|---|---|---|
| **Shadow** killed | 5 | Every kill, every battle |
| **Elite shadow** | 25 | |
| **Boss** | 300 | Every clear, including re-fights (once per in-game day) |
| **The Vigil** | 10 per wave online · 30% of that offline | Offline cap 8 h, **16 h with VIP** (§2) |
| **Chests** | 50–200 | Overworld chests, nests, boss lairs |
| **Quests and Trust gifts back** | Fixed amounts in the script (e.g. `Gold ×500`) | |
| **Salvage** | 20% of the item's shop price, plus 30% of what its **current** forge level cost (successful attempts only, at list price) | Also gives the item's race material |
| **Pets** | Releasing a pet: 50 / 150 / 400 / 1,000 / 3,000 by rarity | June finds it a good home (§[pets](pets.md#releasing)) |
| **Gold finders** | +% gold affixes, the *Sweeper's Eye* node, *Pockets* pet trick, Lucky Tonic, Hollis's Chain of Office | Boost every gold source above |

**Target income:** about **2,300 × g(L) gold per active hour** (story fights ~500, the Vigil running in the background ~1,800), plus about **1,300 × g(L)** from a night offline ([`drops.md`](drops.md#8-expected-results-the-model)).

### Where gold goes
| Sink | Price (× `g` of the item level or Lio's level) |
|---|---|
| **Shop gear** | Common 60 · Uncommon 150 · Rare 400 · Epic 1,000 · set piece 1,500 · Storied 2,500 · Allied set piece 3,000 |
| **Forging** (per level, ×10) | +1 to +10 at Hob's: 2 · 3 · 4 · 6 · 8 · 10 · 13 · 16 · 20 · 25. +11 to +15 at Kara's: 35 · 45 · 60 · 80 · 100 |
| **Forge transfer** | 25% of what the old item's forge level cost (at list price) |
| **Enchanting** (setting a gem) | 20 × gem grade (Chipped 1 … Perfect 5) |
| **Removing a gem** | Chipped 50 · Flawed 150 · Clear 400 · Flawless 1,000 · Perfect 2,500. Can break the gem ([`items.md`](items.md#removing-gems)). |
| **Fusing gems** (3 → 1) | Flat: 100 / 300 / 900 / 2,700 gold for Flawed / Clear / Flawless / Perfect |
| **Training** (flat stats) | Rises per Training level; the main long-term gold sink ([`hero-builds.md`](hero-builds.md)) |
| **Pets** | June's shop (food, treats, toys, pet gear), Hatchery upgrades, **rerolls** (stat 100 × rarity tier, trait 200 × rarity tier) |
| **Everyday** | Herbs and potions at Yarrow's apothecary, bread and flour at Tom's bakery, ingredients from the carts, Hollis's museum booth |

**Pacing checks** (placeholders to test). Forging can fail and reset to +0 ([`items.md`](items.md#forging-1-to-15)), so these are **expected** costs, in gold × g:

| Forge from +0 to | Expected gold, no talismans | Play time (at ~2,300/h) | With Wards on every risky attempt | Expected Ward Talismans used |
|---|---|---|---|---|
| +5 | ~300 | 8 min | ~250 | ~0.3 |
| +7 | ~900 | 23 min | ~560 | ~1 |
| +9 | ~3,900 | 1.7 h | ~1,200 | ~6 |
| +10 | ~10,400 | 4.5 h | ~1,850 | ~11 |
| +12 | ~145,000 | not practical | ~4,800 | ~42 |
| +15 | ~48,700,000 | not practical | ~23,000 | ~190 |

- A free player can reach **+9 or +10** on their best pieces with gold alone. **+11 to +15** is where talismans come in.
- An Epic from a shop: about **30 minutes**.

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
| **Shadow Rifts** | 0.2% per kill · 10% per floor boss | 1 · 5 |
| **Night+ replays** | Same as the story monsters above | |

Nothing raises diamond rates: no affix, pet, tonic or node. Chests, quests and the story never give diamonds.

**Expected free income** ([`drops.md`](drops.md#8-expected-results-the-model)): about **45 diamonds over the 60-hour story** (under 1 a day), then about **3 per active hour** in the Rifts. A free player can buy **a few Ward Talismans** during the story; a Radiant piece takes until the post-game.

### Diamond packs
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

### VIP (two kinds)
| | **VIP Lifetime** (one-time) | **VIP Monthly** (subscription) |
|---|---|---|
| **Offline cap** | **8 h → 16 h** | **8 h → 16 h** while subscribed |
| **Auto-attack** | **Yes**: the AUTO button in fights ([`combat.md`](combat.md#3-auto-attack-vip)) | **Yes**, while subscribed |
| **Diamonds** | — | **+100 💎** when it starts or renews, then **+20 💎 every day** (about 700 a month) |
| **StoreKit 2 type** | Non-consumable: works fully offline, restorable with **Restore Purchases** | Auto-renewable subscription, managed and cancelled in Apple's settings |
| **Price** (placeholder) | $9.99 once | $4.99 a month |
| **Scope** | Every save, every device on the same Apple ID | Every save, every device on the same Apple ID; diamonds go to the shared wallet |

**Both kinds**
- The **offline cap** covers everything that runs while the app is closed: the Vigil (XP, gold, drops, its rare diamonds), egg hatching and barn helpers.
- **Owning both** doesn't stack the cap (16 h is the most VIP gives). Lifetime is for players who want the longer cap and auto-attack for good with one payment; Monthly is the better deal for players who also want diamonds.
- **Stacks with** Bramble's Allied perk (+2 h): 10 h without VIP, 18 h with it.
- **What VIP never does:** faster Vigil, better drop rates, forge success, gear, Trust or anything in the story. **Auto-attack** deals exactly the same damage as playing by hand; it saves effort, not time or power.
- **When Monthly lapses**, the AUTO button locks again at the next fight; nothing else changes.

**VIP Monthly's daily diamonds**
- Delivered **automatically** the first time the app opens each day (device clock), with a small Flick line (*"Daily sparkle. Don't spend it all on talismans. …Okay, spend some."*).
- **Missed days are not banked**: a day the app isn't opened gives nothing.
- At most **one delivery per calendar day**, and only for days inside the paid period, so moving the device clock forward can't pull in more than the subscription covers.
- **Offline:** StoreKit 2 keeps the subscription status on the device. If the phone stays offline past a renewal date, the daily diamonds pause until Apple confirms the renewal, then resume. Days already passed aren't paid back.
- **Cancelling** keeps the benefits until the end of the paid month. Diamonds already received stay.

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
| **Talismans** for forging and gem removal (§4) | |
| | Eggs, pets, rerolls, hatch speed-ups |
| | **Cosmetics** (outfits, skins): earned in play, never sold |
| | Story, regions, classes, save slots, skips, Vigil speed or offline time |
| | Anything random |

---

## 3. Radiant gear (the diamond shop)

### Marlo's Glimmer Cart
**Marlo**, a cheerful travelling peddler, parks his cart on the green beside Wickhaven's market from Ch 1 ([`supporting-cast.md`](../characters/supporting-cast.md#marlo-the-peddler)). The same stock opens from the **Shop** tab anywhere. Marlo is a side character with no story role.

- **Fixed catalog, no rotation.** Every item is always there; nothing is timed or random.
- **What shows:** any-class and pet items from the start; a class's items once Lio has chosen that class.
- **Grows with updates.** Each content update that adds an arc adds a few Radiant items (about one any-class, one pet and one per class). Nothing is ever removed or made cheaper later, so an early purchase never feels wasted.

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
| **Sunsplitter** | Weapon (maul or axe) | Every 4th hit is an area slam that stuns for 1 s |
| **Avalanche Greaves** | Boots | Stuns spread to one nearby enemy |
| **Bloodiron Helm** | Helm | +1% damage per 1% missing HP (up to +40%) |

**Assassin**
| Item | Slot | Radiant effect |
|---|---|---|
| **Twinstar Daggers** | Weapon | Crits mark the target: the next Art on it deals +20% |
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
| **Spellsilk Robe** | Armor | Every 10th Spell Art has no cooldown |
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

## 4. Talismans

Charms of folded paper and diamond dust, sold **only at Marlo's Glimmer Cart, for diamonds**. They never drop, and no quest, chest or story scene gives them. They work on hero gear and pet gear alike.

| Talisman | Used when | Effect | Price | Per attempt |
|---|---|---|---|---|
| **Ward Talisman** | Forging | If the forge fails, the item **keeps its level** instead of going back to +0. Used up **only if the forge fails**. | 10 💎 | 1 for +3 to +7 · 3 for +8 to +11 · 8 for +12 to +15 |
| **Luck Talisman** | Forging | **+10 points** of success chance. Used up on every attempt. | 15 💎 | Up to 3 (+30) |
| **Gem Ward Talisman** | Removing a gem | The gem **can't break**. Used up on the removal. | 10 💎 | 1 per gem grade (Chipped 1 … Perfect 5) |
| **Steady-Hand Talisman** | Removing a gem | **−10 points** of break chance. Used up on the removal. | 5 💎 | Up to 3 |

**Rules**
- Talismans go into the save that bought them (bag tab: **Talismans**). They never expire.
- The forge and gem screens show the odds with and without talismans, and a **Get talismans** button that opens Marlo's stock without leaving the smithy. Every diamond spend asks once.
- Talismans can't push forging success above **95%** (except +1 and +2, which always succeed). Nothing makes a forge certain.
- **Decided:** success depends **only on the forge level** (never on item level or rarity), and failures build **no pity bonus**. Talismans are the only way to change the odds or protect an item.
- No affix, pet, tonic, node or companion changes forge success or gem break chance. Only talismans do.

---

## 5. Currency UI
- **Top bar:** gold and diamonds side by side (`💰 12,480  💎 37`). Tapping diamonds opens the pack sheet; tapping gold shows where it came from today.
- **Prices** always show the currency icon. Diamond prices are never shown in real money inside the game, except on the pack sheet.
- **Confirmations:** every diamond spend asks once; salvaging Radiant gear asks twice.
- **Shop tab:** diamond packs, VIP Lifetime, VIP Monthly and Marlo's stock (Radiant gear, talismans) in one place.

---

## Decisions
- **Attune stays at 40%** of the item's diamond price. Cheaper would make buying new Radiant gear pointless; dearer would make paid gear feel outgrown like dropped gear.
- **Free diamonds stay very rare:** about 45 over the story (confirmed). Packs and VIP Monthly are the main source.
- **Marlo's catalog grows** with each content update (see §3) and never shrinks.
