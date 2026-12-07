# Pets

> Status: draft v0.4. Numbers are placeholders for the balance pass.
> Related: [`items.md`](items.md), [`consumables-and-quest-items.md`](consumables-and-quest-items.md), [`overworld.md`](overworld.md), [`hero-builds.md`](hero-builds.md).

Pets are a **side system, separate from the main story**. Defeated monsters sometimes drop an **egg**; hatching it gives a **random pet** whose stats are rolled by the egg's **rarity**. Pets fight beside Lio, follow him on the map and gather at home.

**Wisps are one family of pets** (little light spirits), next to Critters (animals) and Oddities.

## Rules that keep pets out of the story

| Rule | |
|---|---|
| **The story never mentions pets** | No cutscene, boss, chapter or story character depends on them. The main story plays the same with or without them. |
| **A side character runs the system** | **June Henderson** introduces pets, runs the Hatchery and names every pet (§2). |
| **Unlocks by level, not chapter** | Pet slots, incubators and barn space unlock with **Lio's level** and Hatchery upgrades, not story beats. |
| **No story species** | No pet is a cleansed boss, a story character's animal or a story object. |
| **Two simple exceptions** | In **Memory mode** (playing Aldric) and the **Arc 7 solo chapters**, pets stay at the barn, like every other helper. No scene, just a note on the party screen: *"Pets are resting at the barn."* |

---

## 1. Eggs

### Drop rates
Every defeated monster can drop an egg. **Each rarity has its own chance, and the rarer the egg, the smaller the chance.**

| Egg rarity | Chance per defeated monster |
|---|---|
| Common | **3%** |
| Uncommon | **1.5%** |
| Rare | **0.75%** |
| Epic | **0.3%** |
| **Legendary** (highest) | **0.1%** |

- These rates are the same for every monster: shadows, elites and bosses. **Nothing raises them**: no gear affix, trait or meal changes egg rates.
- **The Vigil:** only the boss of a **boss wave** (every 10th wave) counts as a monster: full rates while playing, half offline. Idle play never floods the basket.
- At most **one egg** per monster (the game rolls Legendary first, then down).
- **Pacing:** about **3 eggs per hour** of story play plus **2–3 a day** from the Vigil. Over the 60-hour story that's roughly **330 eggs** and about **6 Legendaries** (model in [`drops.md`](drops.md#8-expected-results-the-model)).
- **Lure Incense** brings stray shadows at night: the usual way to farm eggs on the map (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md)).

### Which species hatches
- **60%** a species from the **region where the egg dropped**, **40%** any species from regions Lio has visited.
- **Wisps** only hatch from **Rare or better** eggs; **Oddities** only from **Epic or better** (§3).
- An egg's shell shows its region and its glow shows its rarity (*"Saltmere egg, Rare."*).

### Hatching
| | |
|---|---|
| **Incubators** | In June's Hatchery. 1 to start, up to 4 with Hatchery upgrades (§5). Eggs can be placed from the menu anywhere. |
| **Hatch time** | Common 10 min · Uncommon 30 min · Rare 1 h · Epic 3 h · Legendary 8 h |
| **Offline** | Hatching keeps going while the app is closed, with the Vigil's offline cap |
| **Egg basket** | Holds **30** unhatched eggs. When full, June buys the lowest-rarity egg for **gold** instead of it being lost. |
| **The moment** | Tap to crack: the shell splits and the pet tumbles out. June names it. Legendary hatches get a full-screen flash. |

---

## 2. June Henderson (the pet keeper)

| | |
|---|---|
| **Who** | Farmer Henderson's granddaughter, **12**. Runs the **Hatchery** in his barn, outside Wickhaven's gate. |
| **Personality** | Loud, fearless, talks to animals more than people. Keeps a notebook on every pet. Names everything after food. |
| **Look** | Freckles, a straw hat too big for her (her grandpa's old one), patched overalls, one boot untied, a hen usually under one arm |
| **Palette** | Overalls `#5E6673` · Hat `#C49A6C` · Hair `#B8742A` · Skin `#E2B48C` |
| **Role** | Introduces pets, hatches eggs, names pets, sells pet supplies, runs the Pet Barn and the Pet Journal |

### How Lio meets her (side scene, optional to start)
After **Ch 3**, the next shadow Lio beats drops an egg. A marker appears over Henderson's farm.

> **JUNE**: Is that an *egg*? Off a *shadow*? Give it here. No, gently!
> **JUNE**: Shadows pick up all sorts. Eggs, sometimes. Don't ask me how. I don't ask them.
> **JUNE**: It goes in the warm box. You come back later. I name it. Those are the rules.
> **LIO**: Do I get a say in the name?
> **JUNE**: No.

`[SYSTEM]` **Pets unlocked!** Defeated monsters sometimes drop eggs. Bring them to June's Hatchery.

The first egg is a guaranteed **Common Cat** (named **Crumb**) so every player gets the same first pet and a quick tutorial. After that, every egg is random.

### Naming
June names every pet. The first of each species gets its "first name" (§3); after that she picks from her list for that species, getting more desperate (*"Crumb Two. No. Crumble. Final answer."*). Players can rename any pet for free.

### Her lines are pet-only
June talks about pets, eggs and her grandpa's farm. She never comments on the main story, so the system stays separate.

---

## 3. Species (34)

Three families:

| Family | What | Hatches from | Family rule |
|---|---|---|---|
| **Critters** (24) | Ordinary animals, 4 per region | Any egg | Walk beside Lio; the widest choice of field talents |
| **Wisps** (6) | Little light spirits, one per element | **Rare+** eggs of their region | Float around Lio; take 50% less area damage; their skill also applies their element's ailment; field talent is always **Light** |
| **Oddities** (4) | Strange one-offs | **Epic+** eggs of their region (Smudge: Rift eggs) | Each has a quirk (see table) |

Roles: **Striker** (damage) · **Guard** (protects Lio, draws attacks) · **Mender** (heals) · **Charmer** (weakens enemies) · **Forager** (more loot, better gathering).

**Favorite thing:** each species likes something. Giving it doubles Bond from treats that day.

### Critters
| Region | Species | First name | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| Wickhaven | **Cat** | Crumb | Striker | Light | **Pounce**: 200% damage to the weakest enemy | Sniff | Fish scraps |
| Wickhaven | **Pigeon** | Sir Pigeon | Charmer | Light | **Flap**: Dazzles the front enemy for 3 s | Fetch | Bread crusts |
| Wickhaven | **Goose** | Honk | Guard | Light | **Hiss**: draws every attack for 3 s, +50% Defense | Scare | Corn |
| Wickhaven | **Hedgehog** | Bristle | Guard | Wild | **Curl**: reflects 30% of hits for 4 s | Dig | Mealworms |
| Mossback | **Hare** | Thump | Striker | Wild | **Kick-kick-kick**: 3 hits, each Rends | Dig | Clover |
| Mossback | **Badger** | Burrow | Guard | Wild | **Dig In**: can't be moved, draws attacks for 4 s | Dig | Honeycomb |
| Mossback | **Owl** | Hoot | Charmer | Star | **Night Watch**: Marks the strongest enemy | Sight | Seed cake |
| Mossback | **Firefly swarm** | Glow | Mender | Light | **Gentle Glow**: heal Lio 3% every 3 s for 9 s | Light | Honey |
| Saltmere | **Hermit crab** | Tuck | Guard | Tide | **Shell Up**: −60% damage taken for 4 s, draws attacks | Comb | Scarves |
| Saltmere | **Otter** | Kelp | Striker | Tide | **Splash**: Soaks 3 enemies | Fish | Clams |
| Saltmere | **Salamander** | Splash | Mender | Tide | **Mud Bath**: heal 15% and cleanse | Swim-fetch | Marsh snails |
| Saltmere | **Pelican** | Pouch | Forager | Tide | **Scoop**: enemies it hits drop +50% gold | Fish | Sardines |
| Frostpeak | **Goat kid** | Nibbles | Striker | Frost | **Headbutt**: stuns for 1 s | Climb | Apple cores |
| Frostpeak | **Ferret** | Sliver | Charmer | Frost | **Frost Bite**: 2 Chill, −15% enemy damage for 5 s | Sniff | Snow berries |
| Frostpeak | **Yak calf** | Woolly | Guard | Frost | **Shag Coat**: absorbs Lio's next 3 hits | Carry | Hay |
| Frostpeak | **Ptarmigan** | Puff | Mender | Frost | **Snow Bath**: heal 10%, +20% Defense for 5 s | Forage | Pine seeds |
| Ember | **Scorpion** | Pinch | Striker | Ember | **Sting**: 3 Burn | Dig | Cactus fruit |
| Ember | **Mole** | Spade | Forager | Ember | **Tunnel**: pops up behind the wave and hits the back enemy | Dig | Grubs |
| Ember | **Beetle** | Coal | Guard | Ember | **Hot Shell**: attackers are Burned | Light | Charcoal |
| Ember | **Lizard** | Kindle | Striker | Ember | **Magma Spit**: 150% Ember damage, 2 Burn | Climb | Warm stones |
| Sylvanreach | **Moth** | Lumen | Mender | Star | **Silver Dust**: heal 8%, +10% crit chance for 5 s | Light | Moonpetal |
| Sylvanreach | **Fawn** | Dapple | Charmer | Star | **Startle**: every enemy may falter for 3 s | Sight | Silverleaf |
| Sylvanreach | **Starling flock** | Murmur | Striker | Star | **Murmuration**: 8 pecks, each can crit | Fetch | Seeds |
| Sylvanreach | **Squirrel** | Hazel | Forager | Wild | **Stash**: enemies it hits drop +30% materials | Forage | Acorns |

### Wisps
| Region | Species | First name | Role | Element | Skill |
|---|---|---|---|---|---|
| Wickhaven | **Light Wisp** | Glimmer | Striker | Light | **Flare**: a light bolt that chains to 2 enemies, Dazzles |
| Mossback | **Wild Wisp** | Sprig | Striker | Wild | **Thornflash**: 4 quick darts, each Rends |
| Saltmere | **Tide Wisp** | Drip | Charmer | Tide | **Bubble**: Soaks every enemy |
| Frostpeak | **Frost Wisp** | Flurry | Charmer | Frost | **Snowfall**: 2 Chill to every enemy |
| Ember | **Ember Wisp** | Cinder | Striker | Ember | **Spark Burst**: 180% area Ember damage, Burns |
| Sylvanreach | **Star Wisp** | Twinkle | Mender | Star | **Starlight**: heal 10%, Marks the strongest enemy |

### Oddities
| Region | Species | First name | Role | Element | Skill | Quirk |
|---|---|---|---|---|---|---|
| Ember (Epic+) | **Clockwork Sparrow** | Tick | Charmer | Ember | **Wind-up**: Lio's cooldowns −10% for 5 s | Never needs food: it levels by eating **salvaged gear** instead |
| Sylvanreach (Epic+) | **Acorn Sprite** | Twig | Guard | Wild | **Rootbind**: roots hold the front enemies for 2 s | Field talent **Grow**: forage spots near it regrow |
| Frostpeak (Epic+) | **Pebble Golem** | Cobble | Guard | Frost | **Rockwall**: blocks the next 2 hits on Lio | Can't flicker out for the first 10 s of a battle |
| Rifts only (Epic+) | **Smudge** | Smudge | Charmer | Takes the element of Lio's weapon | **Hush**: enemies deal −20% damage for 5 s | Its element changes with Lio's weapon |

---

## 4. Rarity and stats

### What rarity sets
Every pet rolls **five stats**: **Attack, HP, Defense, Speed** and **Skill Power**. Rarity sets the range each roll can land in, how many **traits** it has, and its **halo** color.

| Rarity | Stat roll range (× species base) | Traits | Halo |
|---|---|---|---|
| Common | 0.80 – 1.00 | 0 | none |
| Uncommon | 0.90 – 1.10 | 1 | moss |
| Rare | 1.00 – 1.25 | 1 | sea |
| Epic | 1.15 – 1.40 | 2 | heather |
| **Legendary** | 1.35 – 1.70 | 3 + 1 **Legendary trait** | lantern gold, shimmering |

The ranges overlap on purpose: a great Rare can beat a poor Epic.

### Grades
Each roll shows as a **grade** for where it landed in its range: **D** (bottom 20%) · **C** · **B** · **A** · **S** (top 10%). A pet with all five at S gets a **"Perfect"** ribbon in June's notebook.

```
Pet stat = role base × species tweak × roll × 1.05^(pet level − 1) × (1 + 1% per WIS)
```

| Role | Attack (L1) | HP (L1) | Defense (L1) | Speed (attacks / s) |
|---|---|---|---|---|
| Striker | 4 | 40 | 1 | 1.0 |
| Guard | 2 | 80 | 3 | 0.7 |
| Mender | 2 | 55 | 2 | 0.8 |
| Charmer | 3 | 55 | 2 | 0.9 |
| Forager | 3 | 50 | 2 | 0.9 |

**Skill Power** multiplies the pet's skill (damage, healing, duration).

**Balance target:** three average Rare pets add about **20% of Lio's damage**; three good Legendaries about **35%**.

### Traits
Rolled at random. Rarer pets have more.

| Trait | Effect | Trait | Effect |
|---|---|---|---|
| **Brave** | +10% Attack | **Sturdy** | +15% HP |
| **Quick** | +10% Speed | **Keen** | +8% crit chance |
| **Lucky** | +5% item rarity (not eggs) | **Loyal** | +25% Bond gain |
| **Night Owl** | +20% damage at night | **Early Bird** | +20% damage in the morning |
| **Homebody** | +30% barn job speed | **Wanderer** | Field talent range ×2 |
| **Element-born** | +15% damage of its element | **Protective** | Taunts and shields last 30% longer |
| **Gentle** | +20% healing done | **Pesky** | Debuffs last 30% longer |
| **Steadfast** | Lio's Resolve revives with +5% HP | **Brightheart** | Reaches 10 hearts' bonus at 8 hearts |

**Legendary traits (one per Legendary pet):**

| Legendary trait | Effect |
|---|---|
| **Twin Strike** | Its skill has a 25% chance to cast twice |
| **Prism Heart** | Counts as two elements for reactions (its own + Lio's weapon element) |
| **Old Soul** | +1 trick slot (3 total) |
| **Starborn** | All five stat rolls count as one grade higher |
| **Best Friend** | +10% to all of Lio's stats while it's in the party |

---

## 5. Improving pets

### Duplicates: fusing
Three pets of the **same species and rarity** fuse into **one of the next rarity**:
- New rolls in the higher range, but **each stat is at least as good (by grade) as the best of the three**.
- The player keeps **one trait** of their choice; the rest roll fresh.
- Bond: the new pet keeps the highest Bond of the three.
- Fusing works up to **Legendary**.

### Releasing
June finds the pet a good home on a farm down the road. Lio gets **gold** ([`economy.md`](economy.md#where-gold-comes-from)): Common 50 · Uncommon 150 · Rare 400 · Epic 1,000 · Legendary 3,000. Pets with high Bond ask "Are you sure?" twice.

### Rerolls (gold)
| Use | Cost (placeholder) |
|---|---|
| **Reroll one stat** within its rarity range; **choose** old or new, so it never gets worse | 100 × rarity tier gold |
| **Reroll one trait** (choose old or new) | 200 × rarity tier gold |

### Level and Bond
- **Pet level** goes up to Lio's level. Pets earn XP in battle, from **pet food** and from barn jobs.
- **Bond** (0–10 hearts) from treats, petting once a day, toys, grooming and battles together. It **never decreases**.

| Hearts | Unlocks |
|---|---|
| 2 | The species **passive** (e.g. Cat: +5% crit chance for Lio) |
| 3 | **Trick slot 1** |
| 5 | Skill +50% effect; better barn jobs |
| 7 | **Trick slot 2** |
| 10 | **Best buddies**: the pet's skill gains an extra effect, and it brings Lio a small gift each morning |

### Tricks
Learned from **Trick Cards** (chests, nests, June's shop). A pet holds 2 (3 with *Old Soul*).

| Role | Tricks (examples) |
|---|---|
| Striker | **Sneak Attack** (first hit each wave crits) · **Pile On** (+30% damage to stunned enemies) · **Copycat** (uses Lio's weapon element) |
| Guard | **Bodyguard** (takes 30% of hits aimed at Lio) · **Hold On** (can't be knocked out for 5 s, once per battle) · **Thorns** |
| Mender | **Second Helping** (heals also add +10% Defense) · **Quick Paws** (−25% skill cooldown) · **Wake Up** (Lio's Resolve revives with +15% HP) |
| Charmer | **Distract** (enemy attacks have 10% to miss) · **Spread Out** (debuffs hit 1 more enemy) · **Showoff** (+10% Aura Art effect) |
| Forager | **Sharp Nose** (+15% item rarity) · **Pockets** (+20% gold) · **Lucky Find** (+10% gem find) |

### Hatchery and barn upgrades
Bought from June with gold and materials. Each needs a minimum **Lio level**, never a chapter.

| Upgrade | Lio level | Gives |
|---|---|---|
| Hatchery 1 | Pets unlocked | 1 incubator, 1 party slot, barn for 40 pets, 1 helper |
| **Party slot 2** | 15 | 2 pets fight |
| Hatchery 2 | 15 | 2 incubators |
| Barn helper 2 | 20 | 2 helpers |
| **Party slot 3** | 30 | 3 pets fight |
| Hatchery 3 | 30 | 3 incubators |
| Barn extension | 40 | Room for 80 pets |
| Hatchery 4 | 55 | 4 incubators |
| Barn extension 2 | 70 | Room for 120 pets |

---

## 6. Pets in battle, on the map and at the barn

### In battle
- **Up to 3 pets** fight on their own in the real-time fight ([`combat.md`](combat.md#6-pets-constructs-companions-and-potions)): they follow Lio, attack the nearest enemy and use their skill on cooldown. Each loadout has its own party (a pet can sit in both).
- When a pet's HP runs out, it's **knocked out**: it hides behind Lio for 10 s, then comes back at 50% HP. Pets never die.

### On the map
The **lead pet** (first slot) follows Lio. Its **field talent** works on its own and only ever finds **extras** (never story items or story paths):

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

### At the barn
The **Pet Barn** on Henderson's farm. Every pet Lio owns lives there; walk in to pet them.

| | |
|---|---|
| **Helpers** | Each helper gives **50% of its passive** to Lio and gathers by talent: herbs, ingredients, materials, gold, and now and then an egg (normal egg rates, one roll per hour). While playing and offline (Vigil cap). |
| **Comfort** | Toys and decor raise comfort: faster jobs and a little daily Bond |

### Pet Journal (June's notebook)
Every species (silhouettes and hints for missing ones) and the best rarity owned of each.

| Milestone | Reward |
|---|---|
| Each species hatched | +1% max HP for Lio |
| All 24 Critters | Title **"June's Favorite"** |
| All 6 Wisps | Title **"Friend of Every Light"** |
| A Legendary of every role | +10 egg basket space |
| All 34 species | A golden incubator (hatches 25% faster) |

---

## 7. Pet items

| Item | Use | Source |
|---|---|---|
| **Eggs** | Hatch into pets | Defeated monsters (§1), barn helpers |
| **Pet food** (Kibble · Hearty Feed · Feast Bowl) | Pet XP. Lio can cook pet food too; rustic results work just as well (*"They don't mind."*) | June's shop, cooking, nests |
| **Treats** (normal, Golden ×3) | Bond | June's shop, chests, quests |
| **Favorite things** | Doubles treat Bond that day | Forage, shops, cooking |
| **Warm Stone** | Instantly finishes one hatch (Common to Rare eggs) | Chests, boss first clears |
| **Toys** and **barn decor** | Bond over time; comfort | June's shop, chests |
| **Grooming brush** | Small daily Bond | June's shop |
| **Pet gear** | Stats and effects (below) | Monster drops, June's shop |
| **Trick Cards** | Teach a trick | Chests, nests, June's shop |
| **Pet Whistle** | Swap the party anywhere | June, at Hatchery 2 |
| **Pet outfits** | Looks only: hats, bows, a tiny scarf | Chests, June's shop |

### Pet gear (3 slots)
Pet gear works **exactly like hero gear**: it drops from monsters (or is bought at June's shop), has an **item level** equal to the monster's level, rarity Common to Mythic with affixes and **gem sockets**, and can be **forged** and **enchanted** at Hob's smithy (see [`items.md`](items.md#10-forging-and-enchanting)). Gems use their jewelry effect, applied to the pet. Two differences: pet gear has **no race** (it never affects Lio's Concord), and it **can only be worn by pets**, just as hero gear can only be worn by Lio.

| Slot | Main stat | Affix examples |
|---|---|---|
| **Collar** (Wisps: a tinted glass shell) | +% pet Attack and HP | +pet crit chance, +pet Speed, +pet element damage |
| **Ribbon** | Role boost (Guard: longer taunts · Striker: +crit damage · Mender: +healing · Charmer: +debuff duration · Forager: +loot) | +pet Defense, −skill cooldown |
| **Bell** | A trigger (e.g. *when Lio crits, the pet attacks*) | +Bond gain, +job speed |

### Bonuses from Lio's side
- **WIS:** +1% pet damage per point. **Beastkin gear:** +pet power. **Bramble's passive:** +25% pet power.
- *Bramble's Spare Staff* (pets use Lio's crit), *Wolf Tooth* and *Bead String* charms, *Borrowed Flame* (Mythic gear affix), the Assassin's *Pack Instinct*, the *Hollow Moon Pack* set.

---

## 8. UI sketches

```
┌──────────────────────────────────┐
│ JUNE'S HATCHERY     Basket 12/30 │
├──────────────────────────────────┤
│ [◆ Rare · Saltmere   0:42:10]    │
│ [◇ Common · Frostpeak  ready!]   │
│ [ 🔒 Lio Lv 30 ]  [ 🔒 Lv 55 ]    │
├──────────────────────────────────┤
│ Basket: ◇◇◇◈◈◆◇◇◈◇◇◆            │
│ [Hatch ready] [Fill incubators]  │
└──────────────────────────────────┘

┌──────────────────────────────────┐
│ CRUMB  Cat · ◆ Epic halo         │
│ Lv 24 · Striker · Light          │
│ ♥♥♥♥♥♥♡♡♡♡  (Bond 6)             │
├──────────────────────────────────┤
│ Attack  A   HP  B   Defense C    │
│ Speed   S   Skill Power A        │
│ Traits: Keen · Night Owl         │
├──────────────────────────────────┤
│ Pounce ▸ 200% to the weakest     │
│ Tricks ▸ [Sneak Attack] [ — 7♥ ] │
│ Gear ▸ Collar · Ribbon · Bell    │
│ [Feed] [Treat] [Reroll] [Fuse]   │
└──────────────────────────────────┘
```

---

## 9. Art

| Asset | Spec |
|---|---|
| Pet sprites | 16 × 16, one per species (**34**), 4 directions, idle and skill frames |
| Rarity halo | One ring sprite, tinted per rarity |
| Eggs | One shell per region (6) + Rift; rarity shown by glow color; one shared crack-and-hatch animation |
| Pet outfits | Overlays per body size (small round, bird, four-legged, tall, floating) |
| June | Overworld sprite (16 × 24, 4 directions), portrait with 4 expressions (neutral, excited, stern, proud) |
| Pet Barn and Hatchery | Two interior maps on Henderson's farm |

---

## Decisions

- **Pets are separate from the main story.** June Henderson introduces them; nothing in the story depends on them.
- **Wisps are one family of pets** (light spirits). The story no longer uses the word "Wisp".
- **Egg rates by rarity:** Common 3% · Uncommon 1.5% · Rare 0.75% · Epic 0.3% · **Legendary 0.1%** (highest rarity) per defeated monster. Nothing raises them.
- **Eggs only come from defeated monsters.** **No fourth party slot.**
- **June has no quest line of her own.** She only runs the Hatchery, the Pet Barn and her shop.
