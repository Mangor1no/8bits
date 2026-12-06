# Wisps (Pets)

> Status: draft v0.3. Numbers are placeholders for the balance pass.
> Related: [`items.md`](items.md), [`consumables-and-quest-items.md`](consumables-and-quest-items.md), [`overworld.md`](overworld.md), [`hero-builds.md`](hero-builds.md).

**Wisps are the game's pets.** They're small light spirits, and shadows hunt them. When Lio defeats a shadow, it sometimes lets go of a Wisp it swallowed: a **Wisp egg**, a light curled up in a shell of shadow. Hatch it and a Wisp comes out in the shape of some creature, with stats rolled by the egg's rarity.

## Goals

| Goal | How |
|---|---|
| **Every fight might pay off** | Any defeated monster can drop an egg. Bosses always do. |
| **Surprise in every egg** | The egg shows its **rarity**; the **species** and **stats** are a surprise when it hatches. |
| **Rarity matters, luck within it** | Rarity sets the range; each stat rolls inside that range. Two Epic cats are never quite the same. |
| **No dead ends** | Duplicates **fuse** into higher rarities or turn into **Wisp Dust** for rerolls. A full basket never deletes an egg. |
| **Cozy** | Wisps never die, Bond never drops, and the story never requires a Wisp. |

### Wisps and companions
| | Wisps | Companions |
|---|---|---|
| What | Light spirits shaped like creatures | Story characters (Wren, Bramble...) |
| Get | **Eggs** from defeated monsters | The story |
| In battle | Up to 3 fight on autopilot | Passives only |
| Overworld | The lead Wisp follows; **field talents** find extras | Follow; **field abilities** open the world |

---

## 1. Eggs

### The first Wisp (Ch 7)
On the road to Saltmere, a frightened Wisp hides in Lio's scarf (see [`arc-3-the-tide.md`](../script/arc-3-the-tide.md)). That's **Tuck**, a fixed Common hermit-crab Wisp. The next shadow Lio beats drops the first egg, guaranteed:

> **FLICK**: See? Shadows swallow 'em. Beat the shadow, sometimes you get one back.

### Where eggs drop
Every defeated monster has a chance to drop an egg. Item and egg rarity bonuses (gear affixes, the *Sharp Nose* trick, the *Lucky* trait) also raise egg rarity.

| Source | Egg chance | Rarity odds |
|---|---|---|
| Shadow (nests, strays) | **1.5%** per kill | Normal |
| Elite shadow (marked with a crown) | **6%** per kill | Normal, +1 tier chance 25% |
| **Boss** | **100%** (first clear and Night+ re-clears) | Boss |
| The Vigil | 2.5% per wave (offline: half) | Normal; +1% Rare or better per 100 waves reached |
| Shadow Rifts, Night+ | 3% per kill | Rift |

**Lure Incense** (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md)) brings stray shadows at night: the usual way to farm eggs on the map.

**Pacing target:** about **2–3 eggs per hour** of story play, most of them Common or Uncommon, so a player hatches around 150 eggs over the story.

### Rarity odds
| Egg rarity | Shell | Normal | Boss | Rift |
|---|---|---|---|---|
| Common | Linen glow | 55% | — | 20% |
| Uncommon | Moss glow | 28% | — | 30% |
| Rare | Sea glow | 12% | 60% | 28% |
| Epic | Heather glow | 4% | 30% | 15% |
| Legendary | Lantern-gold glow | 0.9% | 9% | 6% |
| Mythic | Silver-white, shimmering | 0.1% | 1% | 1% |

**Flick's Luck:** after **40 eggs** in a row without an Epic or better, the next egg is at least Epic. The counter is shown in the egg basket.

### Which species hatches
- **60%** a species from the **region where the egg dropped**, **40%** any species from regions Lio has visited.
- **Rare species** only hatch from certain eggs (§2).
- Eggs show their region by shell pattern, so players can farm for a species (*"Saltmere egg, Rare."*).

### Hatching
| | |
|---|---|
| **Incubator** | Flick keeps eggs warm in the lantern (*"I'm a flame, not a hen. …Fine."*). **1 slot** at Ch 7, 2 in Arc 4, 3 in Arc 5, 4 in Arc 8. |
| **Hatch time** | Common 10 min · Uncommon 30 min · Rare 1 h · Epic 3 h · Legendary 6 h · Mythic 12 h |
| **Offline** | Hatching keeps going while the app is closed, with the Vigil's offline cap |
| **Egg basket** | Holds **30** unhatched eggs. When full, the lowest-rarity egg turns into Wisp Dust instead of being lost. |
| **The moment** | Tap to crack: the shadow shell splits, the light pops out, spins, and settles into its creature shape. Flick names it (§4). Mythic hatches get a full-screen flash. |

---

## 2. Species (28)

Roles: **Striker** (damage) · **Guard** (protects Lio, draws attacks) · **Mender** (heals) · **Charmer** (weakens enemies) · **Forager** (more loot, better gathering).

**Favorite thing:** each species likes something from the creature it's shaped like. It doesn't eat it; it just likes it near. Giving it doubles Bond from treats that day.

The **first name** in each row is the name Flick gives the first Wisp of that species.

### Wickhaven eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Cat Wisp** | Crumb | Striker | Light | **Pounce**: 200% damage to the weakest enemy | Sniff | Fish scraps |
| **Pigeon Wisp** | Sir Pigeon | Charmer | Light | **Flap**: Dazzles the front enemy for 3 s | Fetch | Bread crusts |
| **Goose Wisp** | Honk | Guard | Light | **Hiss**: draws every attack for 3 s, +50% Defense | Scare | Corn |
| **Hedgehog Wisp** | Bristle | Guard | Wild | **Curl**: reflects 30% of hits for 4 s | Dig | Mealworms |

### Mossback eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Hare Wisp** | Thump | Striker | Wild | **Kick-kick-kick**: 3 hits, each Rends | Dig | Clover |
| **Badger Wisp** | Burrow | Guard | Wild | **Dig In**: can't be moved, draws attacks for 4 s | Dig | Honeycomb |
| **Owl Wisp** | Hoot | Charmer | Star | **Night Watch**: Marks the strongest enemy | Sight | Seed cake |
| **Firefly Wisp** | Glow | Mender | Light | **Gentle Glow**: heal Lio 3% every 3 s for 9 s | Light | Honey |

### Saltmere eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Hermit Crab Wisp** | Tuck *(story)* | Guard | Tide | **Shell Up**: −60% damage taken for 4 s, draws attacks | Comb | Scarves |
| **Otter Wisp** | Kelp | Striker | Tide | **Splash**: Soaks 3 enemies | Fish | Clams |
| **Salamander Wisp** | Splash | Mender | Tide | **Mud Bath**: heal 15% and cleanse | Swim-fetch | Marsh snails |
| **Pelican Wisp** | Pouch | Forager | Tide | **Scoop**: enemies it hits drop +50% gold | Fish | Sardines |

### Frostpeak eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Goat Wisp** | Nibbles | Striker | Frost | **Headbutt**: stuns for 1 s | Climb | Apple cores |
| **Ferret Wisp** | Sliver | Charmer | Frost | **Frost Bite**: 2 Chill, −15% enemy damage for 5 s | Sniff | Snow berries |
| **Yak Wisp** | Woolly | Guard | Frost | **Shag Coat**: absorbs Lio's next 3 hits | Carry | Hay |
| **Ptarmigan Wisp** | Puff | Mender | Frost | **Snow Bath**: heal 10%, +20% Defense for 5 s | Forage | Pine seeds |

### Cinder Desert and Ember Mines eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Scorpion Wisp** | Pinch | Striker | Ember | **Sting**: 3 Burn | Dig | Cactus fruit |
| **Mole Wisp** | Spade | Forager | Ember | **Tunnel**: pops up behind the wave and hits the back enemy | Dig | Grubs |
| **Clockwork Sparrow Wisp** | Tick | Charmer | Ember | **Wind-up**: Lio's cooldowns −10% for 5 s | Fetch | A drop of Lamp Oil |
| **Beetle Wisp** | Coal | Guard | Ember | **Hot Shell**: attackers are Burned | Light | Charcoal |

### Sylvanreach eggs
| Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|
| **Moth Wisp** | Lumen | Mender | Star | **Silver Dust**: heal 8%, +10% crit chance for 5 s | Light | Moonpetal |
| **Fawn Wisp** | Dapple | Charmer | Star | **Startle**: every enemy may falter for 3 s | Sight | Silverleaf |
| **Starling Wisp** | Murmur | Striker | Star | **Murmuration**: 8 pecks, each can crit | Fetch | Seeds |
| **Acorn Wisp** | Twig | Guard | Wild | **Rootbind**: roots hold the front enemies for 2 s | Grow | Rainwater |

### Rare species
Only hatch from certain eggs. Players see a "?" silhouette and a hint in the Wisp Journal.

| Species | First name | Hatches from | Role | Element | Skill | Field talent |
|---|---|---|---|---|---|---|
| **Lightball Wisp** | Glimmer | Epic+ eggs dropped after Ch 23 (the Gloom Colossus became a thousand Wisps) | Striker | Light | **Flare**: a light bolt that chains to 2 enemies | Light |
| **Sheepdog Wisp** | Scone | Legendary+ Wickhaven eggs, post-game | Guard | Light | **Herd**: pushes enemies together (area hits catch more) | Sniff |
| **Lizard Wisp** | Kindle | Epic+ Ember Mines eggs | Striker | Ember | **Magma Spit**: 150% Ember damage, 2 Burn | Light |
| **Smudge Wisp** | Smudge | **Rift eggs only** | Charmer | Takes the element of Lio's weapon | **Hush**: enemies deal −20% damage for 5 s | Sniff |

*Smudge is the game's theme in one Wisp: something lost in the dark that just wanted company.*

---

## 3. Rarity and stats

### What rarity sets
Every Wisp rolls **five stats**: **Attack, HP, Defense, Speed** and **Skill Power**. Rarity sets the range each roll can land in, how many **traits** it has, and its **halo** color.

| Rarity | Stat roll range (× species base) | Traits | Halo |
|---|---|---|---|
| Common | 0.80 – 1.00 | 0 | none |
| Uncommon | 0.90 – 1.10 | 1 | moss |
| Rare | 1.00 – 1.25 | 1 | sea |
| Epic | 1.15 – 1.40 | 2 | heather |
| Legendary | 1.30 – 1.60 | 3 | lantern gold |
| Mythic | 1.50 – 1.80 | 3 + 1 **Mythic trait** | silver-white, shimmering |

The ranges overlap on purpose: a great Rare can beat a poor Epic.

### Grades
Each roll shows as a **grade** for where it landed in its range: **D** (bottom 20%) · **C** · **B** · **A** · **S** (top 10%). A Wisp with all five at S gets a **"Perfect"** ribbon and a little extra sparkle.

```
Wisp stat = role base × species tweak × roll × 1.05^(Wisp level − 1) × (1 + 1% per WIS)
```

| Role | Attack (L1) | HP (L1) | Defense (L1) | Speed (attacks / s) |
|---|---|---|---|---|
| Striker | 4 | 40 | 1 | 1.0 |
| Guard | 2 | 80 | 3 | 0.7 |
| Mender | 2 | 55 | 2 | 0.8 |
| Charmer | 3 | 55 | 2 | 0.9 |
| Forager | 3 | 50 | 2 | 0.9 |

**Skill Power** multiplies the Wisp's skill (damage, healing, duration).

**Balance target:** three average Rare Wisps add about **20% of Lio's damage**; three good Legendaries about **35%**.

### Traits
Rolled at random from a pool. Rarer Wisps have more.

| Trait | Effect | Trait | Effect |
|---|---|---|---|
| **Brave** | +10% Attack | **Sturdy** | +15% HP |
| **Quick** | +10% Speed | **Keen** | +8% crit chance |
| **Lucky** | +5% egg and item rarity | **Loyal** | +25% Bond gain |
| **Night Owl** | +20% damage at night | **Early Bird** | +20% damage in the morning |
| **Homebody** | +30% Garden job speed | **Wanderer** | Field talent range ×2 |
| **Element-born** | +15% damage of its element | **Protective** | Taunts and shields last 30% longer |
| **Gentle** | +20% healing done | **Pesky** | Debuffs last 30% longer |
| **Lantern-kin** | Lio's Resolve revives with +5% HP | **Brightheart** | Reaches Bright at 8 hearts instead of 10 |

**Mythic traits (one per Mythic Wisp):**

| Mythic trait | Effect |
|---|---|
| **Twinlight** | Its skill has a 25% chance to cast twice |
| **Prism Heart** | Counts as two elements for reactions (its own + Lio's weapon element) |
| **Old Soul** | +1 trick slot (3 total) |
| **Starborn** | All five stat rolls count as one grade higher |
| **Keeper's Friend** | +10% to all of Lio's stats while it's in the party |

---

## 4. Names, duplicates and improving Wisps

### Names
Flick names every hatched Wisp. The first of each species gets its "first name" (Crumb, Kelp...); after that Flick picks from a list for the species, with growing desperation (*"Crumb Two. No. Crumble. Final answer."*). Players can rename any Wisp for free.

### Fusing (duplicates)
Three Wisps of the **same species and rarity** fuse into **one of the next rarity**:
- New rolls in the higher range, but **each stat is at least as good (by grade) as the best of the three**.
- The player keeps **one trait** of their choice from the three; the rest roll fresh.
- Bond: the new Wisp keeps the highest Bond of the three.
- Fusing works up to Mythic. Mythic Wisps also come from eggs.

### Releasing
Let a Wisp go: it drifts up into the sky (a short, gentle animation) and leaves **Wisp Dust**: Common 1 · Uncommon 3 · Rare 8 · Epic 20 · Legendary 50 · Mythic 120. Bond-10 Wisps ask "Are you sure?" twice.

### Wisp Dust
| Use | Cost (placeholder) |
|---|---|
| **Reroll one stat** within its rarity range; **choose** old or new, so it never gets worse | 5 × rarity tier |
| **Reroll one trait** (choose old or new) | 10 × rarity tier |
| Buy Wisp food and treats from Henderson | Small amounts |

### Growth that isn't random
- **Wisp level** goes up to Lio's level. Wisps earn XP in battle, from **Wisp food**, and from Garden jobs.
- **Bond** (0–10 hearts) from Wisp Treats, petting once a day, toys, grooming and battles together. It never decreases.

| Hearts | Unlocks |
|---|---|
| 2 | The species **passive** (e.g. Cat: +5% crit chance for Lio) |
| 3 | **Trick slot 1** |
| 5 | Skill +50% effect; better Garden jobs |
| 7 | **Trick slot 2** |
| 10 | **Bright**: full color, its skill gains an extra effect, and it brings Lio a small gift each morning |

- **Looks:** **Faint** silhouette (0–4 hearts) → **Clear** creature sprite (5–9) → **Bright** with glow (10). The rarity halo shows at all stages.
- **Tricks:** learned from **Trick Cards** (chests, nests, Henderson). A Wisp holds 2 (3 with *Old Soul*).

| Role | Tricks (examples) |
|---|---|
| Striker | **Sneak Attack** (first hit each wave crits) · **Pile On** (+30% damage to stunned enemies) · **Copycat** (uses Lio's weapon element) |
| Guard | **Bodyguard** (takes 30% of hits aimed at Lio) · **Hold On** (can't flicker out for 5 s, once per battle) · **Thorns** |
| Mender | **Second Helping** (heals also add +10% Defense) · **Quick Paws** (−25% skill cooldown) · **Wake Up** (Lio's Resolve revives with +15% HP) |
| Charmer | **Distract** (enemy attacks have 10% to miss) · **Spread Out** (debuffs hit 1 more enemy) · **Showoff** (+10% Aura Art effect) |
| Forager | **Sharp Nose** (+15% egg and item rarity) · **Pockets** (+20% gold) · **Lucky Find** (+10% Lamp Oil) |

---

## 5. Wisps in battle, overworld and home

### In battle
- **Wisp slots:** 1 at Ch 7, 2 at the end of Arc 3, **3 from Arc 5**. Each loadout has its own party (a Wisp can sit in both).
- Wisps fight on autopilot: basic attacks plus their skill on cooldown.
- When a Wisp's HP runs out, it **flickers out** and hides in the lantern for 10 s, then comes back at 50% HP. Wisps never die.
- **Story locks:** Aldric has no Wisps in Memory mode (*Carry It Alone*). In the Arc 7 solo chapters Lio leaves them at home; the Wisp Garden is the first thing that lights up in Ch 22.

### In the overworld
The **lead Wisp** (first slot) follows Lio. Its **field talent** works on its own and never blocks the story:

| Talent | Does |
|---|---|
| **Sniff** | A "!" pops up when a hidden item is within 5 tiles |
| **Dig** | Digs up items at sparkling **dig spots** |
| **Fetch** | Brings back items from rooftops, ledges and across gaps |
| **Fish / Swim-fetch / Comb** | Ingredients and shells from water and beaches |
| **Climb** | Reaches cliff ledges with chests |
| **Sight** | Shows hidden secrets at night |
| **Light** | Lights a wide circle at night |
| **Scare** | Stray shadows keep their distance |
| **Carry** | +20 bag space while leading |
| **Grow** | Picked forage spots nearby regrow |
| **Forage** | Finds herbs while walking |

### At home: the Wisp Garden
A lantern garden behind Mae's house (Arc 3). Mae: *"Not in the house."* Next scene: a Wisp asleep in her teacup.

| | |
|---|---|
| **Capacity** | 40 Wisps; 80 from Arc 6; 120 post-game |
| **Helper slots** | 1 in Arc 3, 2 in Arc 4. Each gives **50% of its passive** to Lio. |
| **Jobs** | Helpers gather by talent: herbs, ingredients, materials, Lamp Oil, gold, and now and then **an egg**. While playing and offline (Vigil cap). |
| **Comfort** | Toys and lanterns raise comfort: faster jobs and a little daily Bond |

### Wisp Journal
A page in Flick's Ledger with every species (silhouettes and hints for missing ones) and the **best rarity** owned of each.

| Milestone | Reward |
|---|---|
| Each species hatched | +1% max HP for Lio |
| All 24 regular species | Title **"Friend of Every Light"** |
| A Legendary of every role | +1 egg basket row (+10) |
| All 28 species | A golden incubator slot (hatches 25% faster) |

---

## 6. Wisp items

| Item | Use | Source |
|---|---|---|
| **Wisp eggs** | Hatch into Wisps | Defeated monsters (§1), Garden jobs |
| **Wisp food** (Candle Stub · Lamp Oil Drop · Sunlit Honey) | Wisp XP. Wisps "eat" light. | Shops, nests, Lantern Reveal |
| **Wisp Treats** (normal, Golden ×3) | Bond | Quest rewards, shops, chests |
| **Favorite things** | Doubles treat Bond that day | Forage, shops, cooking |
| **Wisp Dust** | Rerolls (§4) | Releasing Wisps, full basket |
| **Warm Stone** | Instantly finishes one hatch (Common to Rare eggs) | Chests, boss first clears |
| **Toys** and **Garden decor** | Bond over time; comfort | Shops, chests, Kara (Arc 5) |
| **Grooming brush** | Small daily Bond | Henderson |
| **Wisp gear** | Stats and effects (below) | Nests, chests, Lantern Reveal, Kara |
| **Trick Cards** | Teach a trick | Chests, nests, Henderson |
| **Wisp Bell** | Swap the party anywhere | Quest, Arc 3 |
| **Wisp outfits** | Looks only: hats, bows, a tiny red scarf | Quests, chests |

### Wisp gear (3 slots)
Rarity Common to Legendary, 0–3 affixes, **no race** (never affects Lio's Concord).

| Slot | Main stat | Affix examples |
|---|---|---|
| **Glass** (a tinted glass shell around its light) | +% Wisp Attack and HP | +Wisp crit chance, +Wisp Speed, +Wisp element damage |
| **Ribbon** | Role boost (Guard: longer taunts · Striker: +crit damage · Mender: +healing · Charmer: +debuff duration · Forager: +loot) | +Wisp Defense, −skill cooldown |
| **Bell** | A trigger (e.g. *when Lio crits, the Wisp attacks*) | +Bond gain, +job speed |

Kara makes **custom bells** from Arc 5.

### Bonuses from Lio's side
- **WIS:** +1% Wisp damage per point. **Beastkin gear:** +Wisp power. **Bramble's passive:** +25% Wisp power.
- *Bramble's Spare Staff* (Wisps use Lio's crit), *Wolf Tooth* and *Bead String* charms, *Borrowed Flame* (Mythic affix), the Assassin's *Pack Instinct*, the *Hollow Moon Pack* set.

---

## 7. UI sketches

```
┌──────────────────────────────────┐
│ EGGS      Basket 12/30  Luck 23/40│
├──────────────────────────────────┤
│ Incubator                        │
│ [◆ Rare · Saltmere   0:42:10]    │
│ [◇ Common · Frostpeak  ready!]   │
│ [  empty  ]  [ 🔒 Arc 8 ]        │
├──────────────────────────────────┤
│ Basket: ◇◇◇◈◈◆◇◇◈◇◇◆            │
│ [Hatch ready] [Fill incubator]   │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│ CRUMB  Cat Wisp · ◆ Epic halo    │
│ Lv 24 · Striker · Light          │
│ ♥♥♥♥♥♥♡♡♡♡  (Bond 6, Clear)      │
├──────────────────────────────────┤
│ Attack  A   HP  B   Defense C    │
│ Speed   S   Skill Power A        │
│ Traits: Keen · Night Owl         │
├──────────────────────────────────┤
│ Pounce ▸ 200% to the weakest     │
│ Tricks ▸ [Sneak Attack] [ — 7♥ ] │
│ Gear ▸ Glass · Ribbon · Bell     │
│ [Feed] [Treat] [Reroll] [Fuse]   │
└──────────────────────────────────┘
```

---

## 8. Art

| Asset | Spec |
|---|---|
| Wisp sprites | 16 × 16, one per species (**28**), 4 directions, idle and skill frames |
| Faint / Bright looks | Shaders on the same sprite |
| Rarity halo | One ring sprite, tinted per rarity |
| Eggs | One shell sprite per region (6) + Rift; rarity shown by glow color; crack and hatch animation shared |
| Wisp outfits | Overlays per body size (small round, bird, four-legged, tall) |
| Wisp Garden | One handcrafted map behind Mae's house |

---

## 9. Unlock order

| Arc | Wisps |
|---|---|
| 3 | Tuck and the first egg (Ch 7), incubator slot 1, Wisp slot 1 then 2, the Wisp Garden, helper slot 1, Trick Cards, Wisp Bell, fusing and releasing |
| 4 | Incubator slot 2, helper slot 2 |
| 5 | **Wisp slot 3**, incubator slot 3, Kara's custom bells, Kindle can hatch |
| 6 | Garden capacity 80 |
| 8 | Incubator slot 4; Glimmer can hatch (after Ch 23) |
| Post-game | Rift eggs, Smudge, Scone, Garden capacity 120 |

---

## Open questions
- Is **1.5% per shadow kill** the right feel, or should eggs be rarer but always at least Uncommon?
- Should Wisp eggs also show up in **Lantern Reveal**?
- Should a 4th Wisp slot open in the post-game?
