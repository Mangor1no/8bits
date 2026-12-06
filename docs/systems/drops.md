# Drops and Rarity

> Status: draft v0.1. One place for every drop chance in the game. Numbers are placeholders; the model behind the expected results is in §8.
> Related: [`items.md`](items.md) (gear, rarity, item level), [`item-sets.md`](item-sets.md), [`pets.md`](pets.md) (eggs), [`economy.md`](economy.md) (gold, diamonds), [`progression.md`](progression.md) (hours and levels).

## Goals

| Goal | How |
|---|---|
| **Drops come from monsters** | Every gear piece, gem, egg and free diamond drops from a defeated monster. Chests and quests never give gear, eggs or diamonds. |
| **Rarity follows monster level, not the story** | The rarity table depends only on the dropping monster's level, so a Night+ replay or a Rift pays the same as story monsters of that level. |
| **Active play beats idle** | The Vigil only drops items from its **boss waves**, and offline halves those chances. |
| **Big moments feel big** | Most players see their **first Legendary in Arc 5** and their **first Mythic in Arc 8–9**. |
| **No pity timers** | Drops are honest dice. The safety nets are boss floors (§3) and shops selling missing set pieces. |

---

## 1. Where kills come from (the model)

A **play day** in the model is what [`progression.md`](progression.md) assumes: about **1 active hour** plus the **8-hour offline cap**.

| Source | Per active hour | Notes |
|---|---|---|
| **Shadow nests** | ~4 nests: **~44 shadows + ~4 elites** | 9 nests per chapter, ~2.2 h per chapter. A nest is 3 waves of 3–5 shadows; the last wave has one **elite**. Cleared nests don't respawn. |
| **Stray shadows** (night) | ~10 | Optional. Lure Incense brings more. |
| **Bosses** | ~0.45 | One per chapter, first clear. Re-fights: once per in-game day (§2). |
| **The Vigil, while playing** | ~180 waves, **18 boss waves** | +3 waves a minute in the background; every 10th wave is a boss |
| **The Vigil, offline** | ~430 waves, **~43 boss waves** per night | 30% of the online rate, up to 8 h (16 h with VIP) |
| **Shadow Rifts** (post-game) | ~120 kills, ~5 floor bosses | Tougher monsters, so fewer kills |

---

## 2. Gear drop chance

| Monster | Chance of a gear drop | Notes |
|---|---|---|
| **Shadow** (nest or stray) | **6%** | |
| **Elite** (crowned) | **25%** | 25% chance its rarity goes **one tier up** |
| **Boss**, first clear and Night+ clears | **2 items** | Rarity floor (§3). Plus a 20% roll for its Storied item |
| **Boss**, re-fight | **1 item** | Rarity floor (§3). Plus a 20% roll for its Storied item |
| **Vigil boss wave**, playing | **20%** | Normal waves never drop gear (they give gold and XP) |
| **Vigil boss wave**, offline | **10%** | Waits in the **Vigil chest** |
| **Rift monster** | **4%** | 10% chance its rarity goes one tier up |
| **Rift floor boss** (every 5 floors) | **1 item** | Floor: Epic |
| **Region monsters** | 0.3% per kill | A roll for one of that region's Storied items ([`items.md`](items.md#9-storied-items)) |

**First drop:** the first monster drop of the game is always a Common weapon.

**Path weapons:** after Lio chooses a path (Ch 5 and Ch 12), the next monster drop is always a Common weapon **of that class**, so a new loadout is never stuck without one. Hob's smithy also always stocks a Common weapon of each of Lio's classes.

**Scripted boss fights** (the Ch 12 draw, the Ch 18 and Ch 21 losses) count as first clears for drops when the scene ends. They can't be re-fought; they return on Night+.

---

## 3. Rarity

### Rarity table (by the dropping monster's level)
| Monster level | Common | Uncommon | Rare | Epic | Legendary | Mythic | Where (roughly) |
|---|---|---|---|---|---|---|---|
| 1–14 | 65% | 28% | 7% | — | — | — | Arcs 1–2 |
| 15–29 | 45% | 33% | 17% | 5% | — | — | Arcs 3–4 |
| 30–44 | 30% | 35% | 24% | 10% | 1% | — | Arcs 5–6 |
| 45–64 | 22% | 33% | 28% | 14% | 2.7% | 0.3% | Arcs 7–8 |
| 65–84 | 16% | 30% | 30% | 18% | 5% | 1% | Arc 9, early post-game |
| 85–99 | 12% | 26% | 32% | 21% | 7.5% | 1.5% | Post-game |
| 100+ | 10% | 25% | 32% | 22% | 9% | 2% | Rifts, Keeper levels |

### Modifiers
| Modifier | Effect |
|---|---|
| **Tier up** (elites 25%, Rift monsters 10%, Ithiel's Allied perk 10%) | After the roll, a chance to move up one rarity. Chances add up (an elite with Ithiel: 35%). It never goes past the **highest rarity in that level's row** (no Legendary below level 30, no Mythic below 45). |
| **Boss floor** | Anything below the floor becomes the floor: **Rare** for bosses of level 1–29, **Epic** for level 30+. Rift floor bosses: Epic. |
| **+% item rarity** | Multiplies the chances of **Rare, Epic, Legendary and Mythic**; Common and Uncommon shrink to fit. Capped at **+100%**. |
| **Night+ replays** | +25% item rarity on top of everything else, and item level = Lio's level + 2 |

**Item rarity sources:** helm and charm affixes (8–10% each), *Sharp Nose* pet trick (+15%), Lucky Tonic (+15%), Night+ (+25%). A well-geared post-game hero sits around +50–75%.

**Example**, monster level 50 with +50% item rarity:

| | Common | Uncommon | Rare | Epic | Legendary | Mythic |
|---|---|---|---|---|---|---|
| Base | 22% | 33% | 28% | 14% | 2.7% | 0.3% |
| +50% item rarity | 18% | 26.9% | 34.3% | 17.1% | 3.3% | 0.4% |

So +50% gives about **+22% more** of each rare tier, not +50%: the bonus has to share the 100%.

### No other tricks
- Nothing changes the rarity table except the modifiers above. Diamonds, VIP and talismans never touch drops.
- **The Vigil's monsters are never above Lio's level**, so idling can't reach a better rarity band than playing.

---

## 4. What the drop is

After the rarity roll, the game picks the item:

| Step | Rule |
|---|---|
| **Set piece?** | If the rarity is **Rare or better** and a set can drop here ([`item-sets.md`](item-sets.md)), **15%** of the time it becomes a **set piece** instead. Before Ch 12, 70% of set pieces belong to Lio's first class; after, 85% to his two classes. |
| **Hero or pet gear** | From Ch 3 (when pets open), **15%** of gear drops are **pet gear** (collar, ribbon or bell, equally likely); the rest is hero gear. Set pieces are always hero gear. |
| **Slot** | All 8 hero slots equally likely. |
| **Weapon type** | From Ch 5: **60%** a weapon of one of Lio's classes, 40% any type. Before Ch 5: any type. |
| **Race** | 60% the region's race, 40% any race Lio has met. Races not met never drop. |
| **Item level** | The monster's level ([`items.md`](items.md#item-level-ilvl)) |
| **Affixes** | Rolled by rarity ([`items.md`](items.md#7-item-level-and-affixes)) |

**Storied items** don't come from the rarity roll: they have their own rolls (boss 20%, region monsters 0.3%) and their own frame.

---

## 5. Gems

| Monster | Gem chance |
|---|---|
| Shadow | **2%** |
| Elite | **8%** |
| Boss | **1 guaranteed** |
| Vigil boss wave | **5%** playing · 2.5% offline |
| Rift monster | 3% · floor boss 1 guaranteed |

**Kind:** any of the 10, equally likely.

**Grade:** a monster can drop grades up to what its level allows (Chipped from 1, Flawed from 20, Clear from 40, Flawless from 60, Perfect from 80). Among the allowed grades the weights are **Chipped 50 · Flawed 30 · Clear 15 · Flawless 4 · Perfect 1**. So at level 85 a gem is Chipped 50%, Flawed 30%, Clear 15%, Flawless 4%, **Perfect 1%**; most Perfect gems come from fusing.

*Gem find* (affixes, the *Gem Sense* node, *Lucky Find* pet trick) multiplies the gem chance, capped at +100%.

---

## 6. Eggs

Rates are fixed by design and **nothing raises them** ([`pets.md`](pets.md#1-eggs)). Eggs drop **from Ch 3 on**; the first one is always a Common Cat.

| Egg | Per defeated monster |
|---|---|
| Common | 3% |
| Uncommon | 1.5% |
| Rare | 0.75% |
| Epic | 0.3% |
| **Legendary** | **0.1%** |

- At most one egg per monster (Legendary is rolled first, then down).
- **In the Vigil only the boss of a boss wave counts as a monster**: full rates while playing, half offline.
- Barn helpers add one roll per hour at normal rates.

---

## 7. Diamonds and gold

Listed in full in [`economy.md`](economy.md); same monsters, same model.

| Monster | Diamond chance | Gold (× `g(level)`) |
|---|---|---|
| Shadow | 0.1% (1) | 5 |
| Elite | 1% (1–3) | 25 |
| Boss | 10% (5) | 300 |
| Vigil wave | — (boss waves: 1% playing, 0.5% offline) | 10 per wave (30% offline) |
| Rift monster | 0.2% (1) · floor boss 10% (5) | 5 · floor boss 300 |

---

## 8. Expected results (the model)

Story path only (no farming, no item rarity bonus), using §1's kill model and the level targets in [`progression.md`](progression.md).

| Arc | Hours | Gear drops | Rare | Epic | Legendary | Mythic |
|---|---|---|---|---|---|---|
| 1 | 3 | ~40 | 5 | — | — | — |
| 2 | 4 | ~50 | 7 | — | — | — |
| 3 | 5 | ~65 | 15 | 3 | — | — |
| 4 | 7 | ~90 | 21 | 5 | — | — |
| 5 | 8 | ~105 | 25 | 15 | **~1 (first)** | — |
| 6 | 6 | ~80 | 18 | 13 | ~1 | — |
| 7 | 7 | ~90 | 24 | 18 | ~3 | 0.3 |
| 8 | 9 | ~120 | 31 | 24 | ~3 | 0.4 |
| 9 | 11 | ~145 | 40 | 34 | ~8 | **~1.6** |
| **Story** | **60** | **~790** | **~185** | **~110** | **~16** | **~2.3** |

About **13 gear drops per play day** (from Ch 3, 15% of them pet gear), roughly a third of them auto-salvaged Commons. About **45 of the Rare-or-better drops are set pieces**.

| Milestone | Chance |
|---|---|
| At least one Legendary by the end of Arc 5 | ~70% |
| At least one Mythic by the end of the story | ~90% |
| A full Mythic kit (8 slots) | Post-game goal: Rifts give about one Mythic every 4 hours (before item rarity bonuses) |

| Other drops over the story | |
|---|---|
| Gems | ~230 (about 4 a day) |
| Eggs | ~330 (about 5–6 a day), **~6 Legendary** |
| Free diamonds | ~45 |
| Gold | ~2,300 × g per active hour, plus ~1,300 × g per night offline |

---

## Decisions
- **No pity / bad-luck protection** on any drop. Boss floors and shops (missing set pieces) are the safety nets.
- **Rarity by monster level**, not by arc, so replays, the Vigil and Rifts all follow one table.
- **The Vigil drops items only on boss waves**, and its monsters never out-level Lio.
