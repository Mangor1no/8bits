# Wisps (Pets)

> Status: draft v0.2. Numbers are placeholders for the balance pass.
> Related: [`items.md`](items.md), [`consumables-and-quest-items.md`](consumables-and-quest-items.md), [`overworld.md`](overworld.md), [`hero-builds.md`](hero-builds.md).

**Wisps are the game's pets.** They're small light spirits that shadows hunt. Lio rescues them, and each one takes the shape of a creature it loved: a cat, an otter, a goat kid. Wisps fight beside Lio, follow him around the map and gather for him at home.

## Goals

| Goal | How |
|---|---|
| **A friend, not a tool** | Wisps are **rescued and befriended**, never captured. Each has a name and a personality. |
| **Cozy** | Wisps **never die** and **Bond never drops**. Nothing punishes the player for being away. |
| **Useful in all three layers** | Wisps **fight** (3 battle slots), the **lead** Wisp **explores** with Lio (field talents), others **gather** at home. |
| **Every class, some more than others** | Wisp power comes mostly from the Wisp's level, Bond and gear. **WIS adds +1% Wisp damage per point**, so Mages and Archers get a little more from them. |
| **Show, don't tell** | Wisps react in story scenes. The first one hides in Lio's scarf. |

### Wisps and companions
| | Wisps | Companions |
|---|---|---|
| What | Light spirits shaped like creatures | Story characters (Wren, Bramble...) |
| In battle | Up to 3 fight on autopilot | Passives only |
| Overworld | The lead Wisp follows; **field talents** find extras | Follow; **field abilities** open the world |
| Grows by | Wisp level, Bond, Wisp gear, tricks | Trust |

**Field talents never block the story.** Field abilities (companions) open paths; field talents (Wisps) only find extras.

---

## 1. Getting Wisps

Wisps unlock in **Ch 7** (Arc 3): on the road to Saltmere, a Wisp chased by shadows hides in Lio's scarf (see [`arc-3-the-tide.md`](../script/arc-3-the-tide.md)). That's **Tuck**, the first Wisp.

| Way | How | Example |
|---|---|---|
| **Rescue** | Some shadow nests hold a trapped Wisp. Clear the nest and it's free; it follows Lio home. | Most region Wisps |
| **Befriend** | A shy Wisp hides near its favorite thing. Offer **Wisp Treats** on **3 different days**. | Hoot, Dapple |
| **Quest** | Help someone; the Wisp chooses Lio | Crumb, Honk, Woolly |
| **Spark** | A dim Wisp, almost out. Carry it in the lantern: **Flick keeps it warm** and it brightens after 30 battles (*"Shh. I've got you. Mostly."*) | Splash, Lumen, Kindle |
| **Built** | Kara builds a clockwork shell for a homeless Wisp | Tick |
| **Special** | Story moments and the post-game | Pinch, Glimmer, Smudge |

**Spark slots in the lantern:** 1 in Arc 3, 2 in Arc 5.

---

## 2. The roster (28 Wisps)

Roles: **Striker** (damage) · **Guard** (protects Lio, draws attacks) · **Mender** (heals) · **Charmer** (weakens enemies) · **Forager** (more loot, better gathering).

**Favorite thing:** each Wisp is drawn to something from the creature it's shaped like. It doesn't eat it; it just likes it near. Giving it doubles Bond from treats that day.

### Wickhaven
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Crumb** | Barn cat | Quest, after Ch 7: a cat-shaped light keeps sneaking into Mae's kitchen | Striker | Light | **Pounce**: 200% damage to the weakest enemy | Sniff | Fish scraps |
| **Sir Pigeon** | Pigeon | Befriend, on the statue's head | Charmer | Light | **Flap**: Dazzles the front enemy for 3 s | Fetch | Tom's bread crusts |
| **Honk** | Goose | Quest: Henderson's "goose" problem | Guard | Light | **Hiss**: draws every attack for 3 s, +50% Defense | Scare | Corn |
| **Bristle** | Hedgehog | Rescue, Outskirts at night | Guard | Wild | **Curl**: reflects 30% of hits for 4 s | Dig | Mealworms |

### Mossback Hills
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Thump** | Hare | Rescue | Striker | Wild | **Kick-kick-kick**: 3 hits, each Rends | Dig | Clover |
| **Burrow** | Badger cub | Rescue | Guard | Wild | **Dig In**: can't be moved, draws attacks for 4 s | Dig | Honeycomb |
| **Hoot** | Owl | Befriend at night | Charmer | Star | **Night Watch**: Marks the strongest enemy | Sight | Seed cake |
| **Glow** | Firefly swarm | Befriend at dusk | Mender | Light | **Gentle Glow**: heal Lio 3% every 3 s for 9 s | Light | Honey |

### Saltmere
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Tuck** | Hermit crab | **First Wisp**, Ch 7: hides in Lio's scarf | Guard | Tide | **Shell Up**: −60% damage taken for 4 s, draws attacks | Comb | Lio's scarf |
| **Kelp** | Otter | Rescue, Saltmere docks | Striker | Tide | **Splash**: Soaks 3 enemies | Fish | Clams |
| **Splash** | Salamander | **Spark** from the Marshmother (after Ch 9) | Mender | Tide | **Mud Bath**: heal 15% and cleanse | Swim-fetch | Marsh snails |
| **Pouch** | Pelican | Rescue | Forager | Tide | **Scoop**: enemies it hits drop +50% gold | Fish | Sardines |

### Frostpeak
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Nibbles** | Goat kid | Rescue | Striker | Frost | **Headbutt**: stuns for 1 s | Climb | Apple cores |
| **Sliver** | Ferret | Befriend | Charmer | Frost | **Frost Bite**: 2 Chill, −15% enemy damage for 5 s | Sniff | Snow berries |
| **Woolly** | Yak calf | Quest: an orc herder's "lost calf" turns out to be a Wisp | Guard | Frost | **Shag Coat**: absorbs Lio's next 3 hits | Carry | Hay |
| **Puff** | Ptarmigan | Rescue | Mender | Frost | **Snow Bath**: heal 10%, +20% Defense for 5 s | Forage | Pine seeds |

### Cinder Desert and Ember Mines
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Pinch** | Scorpion | **Special**: after Ch 13, a scorpion-shaped light keeps turning up under rocks near Lio | Striker | Ember | **Sting**: 3 Burn | Dig | Cactus fruit |
| **Spade** | Mole | Rescue, mines | Forager | Ember | **Tunnel**: pops up behind the wave and hits the back enemy | Dig | Grubs |
| **Tick** | Sparrow | **Built**: Kara gives a Wisp a clockwork sparrow shell (Dwarf Trusted) | Charmer | Ember | **Wind-up**: Lio's cooldowns −10% for 5 s | Fetch | A drop of Lamp Oil |
| **Coal** | Beetle | Rescue, desert | Guard | Ember | **Hot Shell**: attackers are Burned | Light | Charcoal |

### Sylvanreach
| Wisp | Shape | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Lumen** | Moth | **Spark** in a Sylvanreach chest | Mender | Star | **Silver Dust**: heal 8%, +10% crit chance for 5 s | Light | Moonpetal |
| **Dapple** | Fawn | Befriend (after the Elves join) | Charmer | Star | **Startle**: every enemy may falter for 3 s | Sight | Silverleaf |
| **Murmur** | Starling flock | Rescue | Striker | Star | **Murmuration**: 8 pecks, each can crit | Fetch | Seeds |
| **Twig** | Acorn | Gift from Old Mother Oak (Arc 9) | Guard | Wild | **Rootbind**: roots hold the front enemies for 2 s | Grow | Rainwater |

### Special
| Wisp | What | Get | Role | Element | Skill | Field talent | Favorite thing |
|---|---|---|---|---|---|---|---|
| **Glimmer** | No shape yet: a plain ball of light | One of the thousand Wisps from the Gloom Colossus (Ch 23) that wouldn't leave | Striker | Light | **Flare**: a light bolt that chains to 2 enemies | Light | Sitting near Flick |
| **Scone** | Sheepdog pup | Henderson, epilogue: it took Biscuit's shape, only smaller | Guard | Light | **Herd**: pushes enemies together (area hits catch more) | Sniff | Biscuits |
| **Kindle** | Lizard | **Spark** from Kara, post-game: it took Ember's shape | Striker | Ember | **Magma Spit**: 150% Ember damage, 2 Burn | Light | Coal |
| **Smudge** | A Wisp with one dark smudge | Shadow Rifts, post-game: a shadow that turned into a Wisp but kept a little dark | Charmer | Takes the element of Lio's weapon | **Hush**: enemies deal −20% damage for 5 s | Sniff (Rifts) | Lantern light |

*Smudge is the game's theme in one Wisp: something lost in the dark that just wanted company.*

---

## 3. Growth

### Wisp level
- Wisp level goes up to **Lio's level**. Wisps earn XP in every battle they fight, from **Wisp food**, and from jobs at home (§4).
- Stats grow like Lio's: `× 1.05^(Wisp level − 1)`, plus **+1% damage per WIS** point Lio has.

| Role | Attack (L1) | HP (L1) | Defense (L1) |
|---|---|---|---|
| Striker | 4 | 40 | 1 |
| Guard | 2 | 80 | 3 |
| Mender | 2 | 55 | 2 |
| Charmer | 3 | 55 | 2 |
| Forager | 3 | 50 | 2 |

**Balance target:** three Wisps together add about **20% of Lio's damage** for a typical build (a Striker about 8% each); a Guard takes about **15% of the hits** aimed at Lio.

### Bond (0–10 hearts)
Bond grows from **Wisp Treats** (doubled on the day you give its favorite thing), petting (tap it once a day), toys at home, grooming and battles together. **It never decreases.**

| Hearts | Unlocks |
|---|---|
| 2 | The Wisp's **passive** (e.g. Crumb: +5% crit chance for Lio) |
| 3 | **Trick slot 1** |
| 5 | Skill +50% effect; better home jobs |
| 7 | **Trick slot 2** |
| 10 | **Bright**: full color, its skill gains an extra effect, and it brings Lio a small gift each morning |

### How a Wisp looks
A Wisp's shape gets clearer as Bond grows, so players can see the friendship:

| Bond | Look |
|---|---|
| 0–4 | **Faint**: a soft silhouette of its creature in pale light |
| 5–9 | **Clear**: the full creature sprite in its element color |
| 10 | **Bright**: full color plus a glow and sparkle trail |

### Tricks
Learned from **Trick Cards** (chests, nests, Henderson). Each role has its own trick pool; a Wisp can hold 2.

| Role | Tricks (examples) |
|---|---|
| Striker | **Sneak Attack** (first hit each wave crits) · **Pile On** (+30% damage to stunned enemies) · **Copycat** (uses Lio's weapon element) |
| Guard | **Bodyguard** (takes 30% of hits aimed at Lio) · **Hold On** (can't flicker out for 5 s, once per battle) · **Thorns** |
| Mender | **Second Helping** (heals also add +10% Defense) · **Quick Paws** (−25% skill cooldown) · **Wake Up** (Lio's Resolve revives with +15% HP) |
| Charmer | **Distract** (enemy attacks have 10% to miss) · **Spread Out** (debuffs hit 1 more enemy) · **Showoff** (+10% Aura Art effect) |
| Forager | **Sharp Nose** (+15% item rarity) · **Pockets** (+20% gold) · **Lucky Find** (+10% Lamp Oil) |

---

## 4. Wisps in battle, overworld and home

### In battle
- **Wisp slots:** 1 at Ch 7, 2 at the end of Arc 3, **3 from Arc 5**. Each loadout has its own Wisp party (a Wisp can sit in both).
- Wisps fight on autopilot: basic attacks plus their skill on cooldown.
- When a Wisp's HP runs out, it **flickers out** and hides in the lantern for 10 s, then comes back at 50% HP. Wisps never die.
- Wisps show their element color, so reactions read clearly (Kelp's Soak + an Ember Art = Steam).
- **Story locks:** in Memory mode Aldric has no Wisps (*Carry It Alone*). In the Arc 7 solo chapters, Lio leaves them at home; the Wisp Garden is the first thing that lights up in Ch 22.

### In the overworld
The **lead Wisp** (first slot) follows Lio, behind any companions. Its **field talent** works on its own:

| Talent | Does |
|---|---|
| **Sniff** | A "!" pops over the Wisp when a hidden item is within 5 tiles |
| **Dig** | Digs up items at sparkling **dig spots** |
| **Fetch** | Brings back items from rooftops, ledges and across gaps |
| **Fish / Swim-fetch / Comb** | Gets ingredients and shells from water and beaches |
| **Climb** | Reaches cliff ledges with chests |
| **Sight** | Shows hidden secrets at night |
| **Light** | Lights a wide circle at night |
| **Scare** | Stray shadows keep their distance |
| **Carry** | +20 bag space while leading |
| **Grow** | Picked forage spots near the Wisp regrow |
| **Forage** | Finds herbs while walking |

Some Storied items and keepsakes are hidden behind field talents, never story items.

### At home: the Wisp Garden
A lantern garden behind Mae's house (Arc 3). Mae: *"Not in the house."* Next scene: a Wisp asleep in her teacup.

| | |
|---|---|
| **Helper slots** | 1 in Arc 3, 2 in Arc 4 |
| **Helper passive** | Each helper gives **50% of its passive** to Lio |
| **Jobs** | Each helper gathers by its talent: herbs, ingredients, materials, Lamp Oil, gold. While playing **and offline**, with the same offline cap as the Vigil. |
| **Comfort** | Toys and lanterns in the Garden raise **comfort**: faster jobs and a little daily Bond |
| **Visiting** | Walk into the Garden to pet everyone; every Wisp lives there once befriended |

### Wisp Journal
A page in Flick's Ledger: every Wisp, silhouettes for the missing ones and a hint where to look. Every Wisp befriended gives **+1% max HP** to Lio; all 28 give the title **"Friend of Every Light."**

---

## 5. Wisp items

| Item | Use | Examples | Source |
|---|---|---|---|
| **Wisp food** | Wisp XP. Wisps "eat" light. | Candle Stub · Lamp Oil Drop · Sunlit Honey | Shops, nests, Lantern Reveal |
| **Wisp Treats** | Bond | Wisp Treat, Golden Wisp Treat (×3) | Quest rewards, shops, chests |
| **Favorite things** | Doubles treat Bond that day | Fish scraps, clover, clams, apple cores, honeycomb... | Forage, shops, cooking |
| **Toys** | Bond over time in the Garden; +comfort | Yarn ball, feather wand, spinning top, bell, mirror shard | Shops, chests |
| **Garden decor** | +comfort; looks | Paper lanterns, perches, a pond, a warm stone, a tiny house | Shops, quests, Kara (Arc 5) |
| **Grooming brush** | Small daily Bond; a short shine | Soft brush | Henderson |
| **Wisp gear** | Stats and effects (below) | Glass, ribbons, bells | Nests, chests, Lantern Reveal, Kara |
| **Sparks** | Dim Wisps that brighten in the lantern | Marshmother's spark, moth spark, Ember's spark | Story, chests |
| **Trick Cards** | Teach a trick | *Card: Bodyguard* | Chests, nests, Henderson |
| **Wisp Bell** | Swap the party anywhere, not only at the Garden | — | Quest, Arc 3 |
| **Name tag** | Rename a Wisp | — | Henderson |
| **Wisp outfits** | Looks only: hats, bows, a tiny red scarf like Lio's | — | Quests, chests |

### Wisp gear (3 slots)
Wisp gear has rarity (Common to Legendary) and 0–3 affixes, but **no race**, so it never affects Lio's Concord.

| Slot | Main stat | Affix examples |
|---|---|---|
| **Glass** (a tinted glass shell around its light) | +% Wisp Attack and HP | +Wisp crit chance, +Wisp attack speed, +Wisp element damage |
| **Ribbon** | Role boost (Guard: longer taunts · Striker: +crit damage · Mender: +healing · Charmer: +debuff duration · Forager: +loot) | +Wisp Defense, −skill cooldown |
| **Bell** | A trigger (e.g. *when Lio crits, the Wisp attacks*) | +Bond gain, +job speed |

Kara makes **custom bells** from Arc 5 (pick the trigger).

### Bonuses from Lio's side
- **WIS:** +1% Wisp damage per point.
- **Beastkin gear:** +Wisp power. **Bramble's passive:** +25% Wisp power.
- **Items and skills:** *Bramble's Spare Staff* (Wisps use Lio's crit), *Wolf Tooth* and *Bead String* charms, *Borrowed Flame* (Mythic), the Assassin's *Pack Instinct*, the *Hollow Moon Pack* set (Wisps become spirit foxes).

---

## 6. UI sketch

```
┌──────────────────────────────────┐
│ WISPS        Party: 3/3          │
├──────────────────────────────────┤
│ ★ Crumb  Lv 24 Striker · Light   │  ★ = lead (follows Lio)
│ ♥♥♥♥♥♥♡♡♡♡  (Bond 6, Clear)      │
│ Pounce ▸ 200% to the weakest     │
│ Passive ▸ +5% crit (Lio)         │
│ Tricks ▸ [Sneak Attack] [ — 7♥ ] │
│ Gear ▸ Glass · Ribbon · Bell     │
│   Kelp   Lv 22 Striker · Tide    │
│   Tuck   Lv 23 Guard · Tide      │
├──────────────────────────────────┤
│ Garden: Spade (Dig) · Glow       │
│ Comfort ★★★☆☆ · back in 3 h 12 m │
├──────────────────────────────────┤
│ [Feed] [Treat] [Pet] [Swap]      │
└──────────────────────────────────┘
```

---

## 7. Art

| Asset | Spec |
|---|---|
| Wisp sprites | 16 × 16, one creature sprite per Wisp (**28**), 4 directions for walking, idle and skill frames |
| Faint / Bright looks | Shaders on the same sprite (pale single color, or glow + sparkles), no extra drawing |
| Wisp outfits | Small overlays per body size (small round, bird, four-legged, tall) rather than per Wisp |
| Wisp Garden | One handcrafted map behind Mae's house, decor as 16 × 16 props |

---

## 8. Unlock order

| Arc | Wisps |
|---|---|
| 3 | **Tuck** (Ch 7), Wisp slot 1, then slot 2 at arc end; the Wisp Garden and helper slot 1; Sparks; Trick Cards; Wisp Bell; Saltmere Wisps; Crumb, and Wickhaven and Mossback Wisps on return visits |
| 4 | Helper slot 2, Frostpeak Wisps |
| 5 | **Wisp slot 3**, Kara's custom bells, Tick, second Spark slot, desert and mine Wisps |
| 7–8 | Sylvanreach Wisps |
| 9 + post-game | Twig, Glimmer, Scone, Kindle, Smudge |

---

## Open questions
- Should Bond-10 Wisps get a short scene with Lio (a few panels)?
- Should a 4th Wisp slot open in the post-game?
