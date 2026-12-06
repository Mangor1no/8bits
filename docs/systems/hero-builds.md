# Hero Builds

> Status: draft v0.1. All numbers are first-pass placeholders for the economy pass.
> Related: [`races-gear-trust.md`](races-gear-trust.md) (race gear, Concord, Trust, companions).

**Goal:** give Lio deep, Path-of-Exile-style build variety (a big passive map, skills changed by supports, keystones with drawbacks, specializations, build-defining items) **without** breaking the casual idle loop. A player who never opens the build screens should still progress through presets; a player who loves theorycrafting should find dozens of real builds.

**Theme rule:** every build piece comes from a race. The strongest builds mix races, so the build system says the story's message too: *don't carry the light alone.*

---

## 1. Where Lio's power comes from

Power is split into **vertical** power (everyone gets it, no choices) and **build** power (choices that define how Lio plays).

| Source | Type | Unlocks | What it gives |
|---|---|---|---|
| **Training** (spend gold on Attack, HP, Defense) | Vertical | Arc 1 | Flat stats, infinite levels. The idle backbone, fed by the Vigil. |
| **Hero level** | Vertical + build | Arc 1 | Base stats, and **Kindling** points for the Lantern Road |
| **The Lantern Road** (passive map) | **Build** | Arc 1 | Stats, attributes, Waystones (notables), **Landmarks** (keystones) |
| **Light Arts** (skills) | **Build** | Arc 2 | Up to 4 auto-cast skills, each with an element and tags |
| **Lenses** (support gems) | **Build** | Arc 3 | Change how a Light Art works |
| **Wisps** (pets) | **Build** | Arc 3 | Extra damage and effects; core of summoner builds |
| **Gear** (race bonus + drawback + affixes + uniques) | **Build** | Arc 1 | Race identity, random affixes, build-enabling uniques |
| **Kara's forge** (crafting) | **Build** | Arc 5 | Reforge, seal and temper affixes |
| **Oaths** (specializations) | **Build** | Arc 4 | A companion-themed specialization with its own small tree |
| **Companion passives** (Trust) | Vertical | Arc 2 | Passive bonuses that scale with Trust |
| **Concord / Discord** | Build constraint | Arc 1 | Rewards for mixing races; penalties for feuding races |
| **Rekindle** (prestige) | Vertical | Arc 4 | Resets **Vigil** wave progress for permanent bonuses. **Never resets** the story, the map, the build, hero level, Arts or gear. |

---

## 2. Attributes and stats

### Attributes
Three attributes, raised by Lantern Road lamps, gear and Oaths. Each converts into stats.

| Attribute | Per point (placeholder) | Leans toward |
|---|---|---|
| **Might** | +0.5% max HP, +0.2% Attack, +0.05% Block | Orcs, Dwarves |
| **Grace** | +0.2% attack speed, +0.1% Dodge, +0.05% crit chance | Elves, Beastkin |
| **Spirit** | +0.3% skill damage, +0.3% Wisp power, +0.2% ailment effect | Merfolk, Beastkin |

Humans are balanced across all three.

### Core stats

| Offense | Defense | Utility |
|---|---|---|
| Attack (basic attack damage) | Max HP | Gold found |
| Attack speed | Defense (flat damage reduction) | XP gained |
| Skill damage | Dodge (chance to avoid a hit) | Offline earnings |
| Cooldown reduction (cap 60%) | Block (chance to stop 60% of a hit) | Lamp Oil found |
| Crit chance / crit damage | Life steal / regen | Wisp power |
| Element damage (6 types) | **Resolve** (revives per stage) | Ailment chance / effect |

### How damage is calculated

```
Base damage (weapon + Light Art)
  + added flat damage
  × (1 + sum of all "increased" bonuses)        ← tree lamps, affixes, passives
  × each "more" multiplier, separately          ← Landmarks, Lenses, Oaths
  × crit (if it crits)
  × enemy weakness / resistance
```

**Increased** bonuses add together; **more** bonuses multiply. That's what makes Landmarks and Lenses feel build-defining. The player-facing UI only shows **"+X% damage"** and a DPS number; the details live in an optional "Breakdown" panel for players who want it.

---

## 3. Six elements (one per Beacon)

Each race's Beacon color is also a damage type. Damage effects use these colors in battle, so players can **see** a build: a frost build's slashes are ice blue, a burn build leaves red embers.

| Element | Race | Color | Ailment | Ailment effect |
|---|---|---|---|---|
| **Light** | Humans | Gold | **Dazzle** | Enemy misses 15% more often; +10% Light damage taken |
| **Wild** | Beastkin | Hearth orange | **Rend** | Bleed: damage over time, stacks up to 5 |
| **Tide** | Merfolk | Sea teal | **Soak** | Enemy slowed 20%; sets up reactions |
| **Frost** | Orcs | Ice blue | **Chill → Freeze** | Each stack slows; 5 stacks = Frozen for 1.5 s |
| **Ember** | Dwarves | Ember red | **Burn** | Damage over time, stacks up to 10 |
| **Star** | Elves | Silver | **Mark** | Next crit on the enemy deals +100% crit damage and removes Mark |

### Reactions (two races, one hit)

Two elements together trigger a **reaction**: the mechanical version of two races working together. Reactions trigger automatically; Waystones on the race roads (§4) make them stronger.

| Reaction | Trigger | Effect | Story echo |
|---|---|---|---|
| **Crack** | Ember hits a **Frozen** enemy | Consumes Freeze; +150% hit damage | Firstlight: orc frost-iron, dwarf fire |
| **Floe** | Frost hits a **Soaked** enemy | Freezes at 2 Chill stacks instead of 5 | Orcs and merfolk on the frozen coast |
| **Steam** | Ember hits a **Soaked** enemy (or Tide hits a Burning one) | Area cloud: enemies inside are Dazzled | — |
| **Hunt** | Wild hits a **Marked** enemy | Rend stacks can crit | Beastkin and elves, the old forest |
| **Prism** | 3+ different elements hit the same enemy within 5 s | +25% damage taken from everything for 5 s | Concord |

### Boss weaknesses
Every boss shows **one weak element (+30% taken)** and **one resisted element (−30%)** as icons before the fight. **Rule:** the weakness is always an element the player can already use at that point in the story, so a boss can be a nudge to try another build, never a hard wall.

---

## 4. The Lantern Road (passive map)

The passive tree is drawn as a **map of the world**: Wickhaven in the center, six roads leading out to the six race regions, and a ring road connecting neighboring regions. Every node is a **lamp on a road post**. Spending a point lights it, and the light spreads along the road.

| Term | Means | PoE equivalent |
|---|---|---|
| **Kindling** | A passive point | Passive skill point |
| **Lamp** | Small node: +stats or +attribute | Small passive |
| **Waystone** | Named, bigger node | Notable |
| **Landmark** | Build-changing node with a drawback | Keystone |

### Layout

```
                      ★ ELVES (Star)
              Old Grove  /        \  Poisoned Roots
                        /          \   (blocked until Arc 8)
       ✦ BEASTKIN (Wild)            ♦ DWARVES (Ember)
               |                              |
  Fence Line   |        ☀ WICKHAVEN          |  North Tunnels
  (Arc 2)      |      (start, center)         |  (blocked until Arc 5)
               |                              |
       ☀ HUMANS (Light)              ❄ ORCS (Frost)
                        \          /
         Saltmere Docks  \        /  Frozen Coast
         (Arc 3)          ≈ MERFOLK (Tide)
```

- **Center (Wickhaven, ~15 lamps):** attributes, HP, Training efficiency, and the **Great Lantern** Waystones (Concord, see below).
- **Six regions (~25 lamps each):** each with its element, about 4 Waystones and 2 Landmarks.
- **Six ring roads (~6 lamps each):** hybrid lamps and one hybrid Waystone that strengthens a reaction.
- **Total:** ~200 lamps. Points available by the end of Part 1: ~**127**. A build lights about 60% of the map, so choices matter.

### Kindling sources

| Source | Kindling |
|---|---|
| Hero level 2–100 | 1 per level (99) |
| Each Beacon lit | 2 (12) |
| Each of Aldric's 16 journal pages found | 1 (16) |
| **Total (Part 1)** | **127** |

Journal pages giving points is deliberate: Lio literally learns from his great-grandfather's notes.

### Show, don't tell: the map follows the story
- **Regions open with the story.** A region's road lights up the moment that race's Trust unlocks (Beastkin Ch 4, Merfolk Ch 7, Orcs Ch 10, Dwarves Ch 13, Elves Ch 19). Before that, the region is drawn in fog.
- **Feud roads are physically blocked.** The ring roads between feuding races show the feud on the map: Ashfang's **fence** across the Fence Line, a **locked canal gate** at Saltmere Docks, **rockfall** in the North Tunnels, the **thorn wall** on the Poisoned Roots. When the story ends a feud, the obstacle is cleared on the map with a short animation (the fence posts walk fifty steps back).
- **Arc 7, Ch 20–21:** every non-Human region's lamps **go dark**, matching the gear lock (*"You didn't ask."*). The points stay spent; the lamps just give nothing. Chapter 21 is balanced around this state. In Ch 22, **Ask for help** relights each region one by one.

### Wickhaven center: the Great Lantern
| Waystone | Effect |
|---|---|
| **Concord Road** | +4% all damage for each region with at least 5 lit lamps (max +24%) |
| **Many Hands** | +1% all stats per Allied race (max +6%) |
| **Hearth and Home** | +15% max HP, +10% Training efficiency |

### Regions

#### ☀ Humans: Wickhaven Fields (Light)
Balanced, Resolve, gold and XP. The best start and the best farming region.

| Waystone | Effect |
|---|---|
| **Left Foot Forward** | First hit on each new wave always crits |
| **Guard Drill** | +12% Attack, +8% Block |
| **Baker's Dozen** | Every 13th hit deals +300% damage |
| **Sweeper's Broom** | +20% gold, loot is picked up instantly |

| Landmark | Benefit | Drawback |
|---|---|---|
| **Second Wind** | Resolve revives at full HP and grants +40% damage for 10 s | No HP regen or life steal outside of Resolve |
| **The Long Watch** | +50% offline earnings, +30% gold and XP | −30% damage to bosses |

#### ✦ Beastkin: Mossback Hills (Wild)
Wisps, Dodge, Rend, patience.

| Waystone | Effect |
|---|---|
| **Pack Tactics** | +8% Wisp power per Wisp equipped |
| **Thick Fur** | +10% Dodge, +10% max HP |
| **Slow Blink** | +3% damage per second in a fight (max +60%), resets each wave |
| **Scent of Home** | Rend lasts 50% longer; kills by Rend heal 2% HP |

| Landmark | Benefit | Drawback |
|---|---|---|
| **Shepherd** | +2 Wisp slots, Wisps +60% power | Lio's own hits deal 40% less damage |
| **Patience of Stone** | Slow Blink cap becomes +150% | −30% attack speed |

#### ≈ Merfolk: Saltmere and the Coral Court (Tide)
Light Arts, cooldowns, chains, Soak.

| Waystone | Effect |
|---|---|
| **Undertow** | Soaked enemies take +12% skill damage |
| **Off-Key Chorus** | A skill that hits 3+ enemies refunds 15% of its cooldown |
| **Sea Glass** | +1 Lens socket on one Light Art of your choice |
| **Mist Tank** | +15% skill damage while above 50% HP |

| Landmark | Benefit | Drawback |
|---|---|---|
| **High Tide** | Light Arts deal 100% more damage | Basic attacks deal no damage (pure caster) |
| **Riptide** | −40% cooldowns | Each Light Art cast costs 3% of current HP |

#### ❄ Orcs: Frostpeak (Frost)
Attack, Block, life steal, Freeze, toughness.

| Waystone | Effect |
|---|---|
| **Cairn Stones** | +15% max HP, +10% Defense |
| **Shield Wall** | +10% Block; blocking Chills the attacker |
| **Seventy Winters** | +20% Frost damage, Freeze lasts 1 s longer |
| **Not Today** | Once per stage, a lethal hit leaves you at 1 HP |

| Landmark | Benefit | Drawback |
|---|---|---|
| **Hold the Gate** | +30% Block; every block heals 3% HP and deals Frost damage back | Can't Dodge; −20% attack speed |
| **Last Stand** | Below 50% HP: +60% Attack and +15% life steal | You can't be healed above 50% HP |

#### ♦ Dwarves: Ember Mines (Ember)
Heavy hits, Burn, Defense, gear.

| Waystone | Effect |
|---|---|
| **Riveted** | +20% Defense |
| **Bellows** | +1 max Burn stack, Burn deals +15% damage |
| **Master's Mark** | +10% to all stats on equipped Epic or better gear |
| **Hammer Rhythm** | Every 4th basic attack stuns for 0.5 s |

| Landmark | Benefit | Drawback |
|---|---|---|
| **Heavy Hand** | Hits deal 80% more damage and always stun | −35% attack speed; attack-speed bonuses don't apply |
| **Book of Grudges** | Each hit you take adds a Grudge: +2% damage (max 50 stacks), cleared when the stage ends | You take 15% more damage |

#### ★ Elves: Sylvanreach (Star)
Crit, attack speed, delayed runes, glass cannon.

| Waystone | Effect |
|---|---|
| **Silver Leaf** | +10% crit chance |
| **Long Memory** | +40% crit damage |
| **Moth Light** | +15% attack speed |
| **Living Script** | Crits apply Mark |

| Landmark | Benefit | Drawback |
|---|---|---|
| **Starfall** | Crits deal triple damage | Non-crits deal half damage |
| **Silver Script** | Light Arts become runes that strike 1.5 s later for 120% more damage | Delay: runes can miss enemies that already died (wasted on weak waves) |

### Ring roads (hybrids)

| Road | Between | Opens | Hybrid Waystone |
|---|---|---|---|
| **Fence Line** | Humans ↔ Beastkin | Arc 2 (feud ends) | **Fifty Steps**: +10% Dodge, +10% gold |
| **Saltmere Docks** | Merfolk ↔ Humans | Arc 3 (feud ends) | **Soup Bread**: each Light Art cast heals 1% HP |
| **Frozen Coast** | Orcs ↔ Merfolk | Arc 4 (no feud) | **Ice Floe**: Floe reactions deal +50% damage |
| **North Tunnels** | Dwarves ↔ Orcs | Arc 5 (feud ends) | **Two Hands Made It**: Crack reactions deal +80% damage |
| **Old Grove** | Beastkin ↔ Elves | Arc 7 (no feud) | **Silver Seed**: Hunt reactions; Wisps can crit |
| **Poisoned Roots** | Elves ↔ Dwarves | Arc 8 (feud ends) | **A Good Trowel**: crits apply Burn |

### Respec and loadouts (casual-friendly)
- **Unlight one lamp:** small gold cost (refund at any time).
- **Full reset:** gold cost that scales with level; **free once after every Rekindle** and free whenever a new region opens.
- **Loadouts:** save a full build (Lantern Road + Light Arts + Lenses + gear + Wisps + Oath) and switch in one tap. **3 loadouts free** (unlocked at Arcs 2, 4 and 6).
- **Vigil loadout:** choose the loadout that fights **the Vigil** (the idle wave ladder, see [`overworld.md`](overworld.md#5-the-vigil-idle-layer)), in the background and while the app is closed. The intended pattern is a **"push" build for exploring and story battles, a "farm" build for the Vigil**, a build decision that only an idle game has.

---

## 5. Light Arts (skills)

Lio auto-casts up to **4 Light Arts** on cooldown, in addition to his basic attack.

| Slot | Unlocks at rank |
|---|---|
| 1 | Spark (Arc 2, Ch 5: Flare Slash) |
| 2 | Flame (Arc 3) |
| 3 | Blaze (Arc 4) |
| 4 | Torch (Arc 5) |

Light Arts are learned through the story and from **Art Pages** (Lantern Reveal, Rifts). Duplicate pages level them up (max level 30).

### Tags
**Strike** (melee) · **Projectile** · **Area** · **Aura** (always on) · **Summon** · **Rune** (delayed)

### Launch list

| Light Art | Element | Tags | Learned | Notes |
|---|---|---|---|---|
| **Flare Slash** | Light | Strike, Area | Ch 5 (Mirror Knight) | Gold arc in front of Lio. The starter. |
| **Bramble Snare** | Wild | Area | Arc 2 (Beastkin quest) | Roots enemies, applies Rend |
| **Wisp Swarm** | Light | Summon | Arc 3 (Wisps unlock) | Summons 3 temporary Wisps for 8 s |
| **Tide Song** | Tide | Aura, Area | Arc 3 (Coralie) | Pulses every 2 s, Soaks everything nearby |
| **Riptide Lance** | Tide | Projectile | Arc 3 (Lantern Reveal) | Chains between 3 enemies |
| **Shield Bash** | Frost | Strike | Arc 4 (Thorga) | Stuns, applies 2 Chill; +Block for 3 s |
| **Avalanche** | Frost | Area | Arc 4 (Lantern Reveal) | Big slam, slow cooldown |
| **Forge Hammer** | Ember | Strike | Arc 5 (Kara) | One heavy hit, stuns, applies 3 Burn |
| **Cinder Rain** | Ember | Area | Arc 5 (Lantern Reveal) | Burning ground for 4 s |
| **Star Rune** | Star | Rune, Area | Arc 7 (Ithiel) | Delayed blast, applies Mark |
| **Silver Volley** | Star | Projectile | Arc 8 (Lantern Reveal) | 5 arrows of light, high crit |
| **Dawnbreaker Cut** | Light | Strike, Area | Arc 4 (journal page, after the Black Knight duel) | Huge arc of light. The black knight's move; Lio uses it to answer him in Ch 27. |
| **Beacon** | Light | Aura | Arc 8 (rank Beacon) | +10% damage and regen while active; glowing ring under Lio |

---

## 6. Lenses (support gems)

**Lenses** are panes of colored sea glass set into a Light Art. Merfolk glassmakers make them, so they unlock in **Arc 3** (Sal sells the first one through the gate window, and Coralie explains them).

**Sockets per Light Art:** 1 at level 1, 2 at level 10, 3 at level 20. The Merfolk Waystone **Sea Glass** adds +1 on one Art.

Lenses drop from Lantern Reveal and Rifts in rarity tiers (stronger effect at higher rarity). Lens effects are **more** multipliers (§2).

### Launch list

| Lens | Effect |
|---|---|
| **Split** | +2 projectiles / targets; 30% less damage |
| **Echo** | Repeats the skill 0.5 s later at 60% damage |
| **Widen** | +40% area |
| **Focus** | 40% more damage to a single target; −30% area |
| **Haste** | −25% cooldown; 15% less damage |
| **Patience** | 60% more damage; +50% cooldown |
| **Hunger** | 5% of damage dealt heals Lio |
| **Chain** | Hits bounce to 2 more enemies |
| **Shatter** | Frozen enemies killed by this skill explode |
| **Wisp-bond** | Kills with this skill summon a temporary Wisp |
| **Retort** | Casts this skill automatically when Lio is hit hard (>10% HP); no cooldown, max once per 2 s |
| **Last Light** | Casts this skill when Resolve triggers, with 200% more damage |
| **Light / Wild / Tide / Frost / Ember / Star Glass** (6) | Converts 60% of the skill's damage to that element and adds its ailment. **The skill's visual changes color.** |

Element Glass is how one skill serves many builds: Flare Slash with Frost Glass becomes an ice-blue slash that Chills.

---

## 7. Wisps

Wisps (Arc 3) are small light spirits that orbit Lio and attack on their own.
- **Slots:** 3 (Shepherd Landmark +2; Lorekeeper Oath +1).
- **Each Wisp has an element** (rescued from that race's region) and one trait (e.g. *Tide Wisp: its hits Soak*).
- Wisp power scales with **Spirit**, Wisp power bonuses, Bramble's passive and Beastkin gear.
- Wisps make summoner builds possible and help any build trigger reactions (a Tide Wisp Soaks for a frost build's Floe).

---

## 8. Gear for builds

Race gear rules stay as in [`races-gear-trust.md`](races-gear-trust.md) (race bonus + drawback, Discord, Concord). Builds add **affixes**, **uniques** and **crafting** on top.

### Affixes
| Rarity | Random affixes |
|---|---|
| Common | 0 |
| Uncommon | 1 |
| Rare | 2 |
| Epic | 3 |
| Legendary | 4 |
| Mythic | 4 + one Mythic-only affix |

Affix pool examples: +% element damage · +1 level to all Strike/Area/Projectile Arts · +ailment duration · +Wisp power · +attribute · +crit · +Block · +reaction damage · +Lens effect · +Resolve.

**"Equip best"** follows the active loadout's priorities (e.g. "Frost, Block, HP") so casual players aren't punished by builds.

### Kara's forge (Arc 5)
| Action | Effect | Cost |
|---|---|---|
| **Reforge** | Reroll one chosen affix | Embers (forge material) |
| **Seal** | Lock one affix so Reforge can't touch it | Rare material |
| **Temper** | Raise one affix's tier | Embers + gold |
| **Salvage** | Break an item into materials | — |

Kara's passive (−20% upgrade cost) and Allied perk (double upgrades) make the Dwarves the crafter's race.

### Uniques (build-enablers)
Named items with fixed stats and one rule-breaking effect. Many come from the story's world.

| Unique | Slot | Effect | Where |
|---|---|---|---|
| **Hollis's Chain of Office** | Amulet | +60% gold and XP. You can't crit. | Human quest |
| **Old Grumbles' Nightcap** | Helm | +30% offline earnings; −10% attack speed while the app is open | Frostpeak Rifts |
| **Bramble's Spare Staff** | Weapon | Wisps use your crit chance and crit damage | Beastkin Allied recipe |
| **Coralie's Lost Circlet** | Helm | +15% chance for Light Arts to cast twice | Merfolk Allied recipe |
| **Thorga's First Shield** | Charm | Block chance is doubled. Attack speed can't exceed 1 attack per second. | Orc Allied recipe |
| **Kara's Practice Hammer** | Weapon | Ember hits always stun; stuns last twice as long | Dwarf Allied recipe |
| **Ithiel's Quill** | Ring | Star Runes also cast your Light Art in slot 1 | Elf Allied recipe |
| **Sal's Gate Window** | Charm | +1 Concord tier (counts as one more distinct race) | Saltmere Rifts |
| **Aldric's Greatsword, Reforged** | Weapon | +25% damage per companion at Allied. **Can't be equipped with 0 Allied companions.** | Post-game: Kara and Thorga reforge it lighter, together |

The Greatsword closes the loop from Arc 5 (*"Requires: one person who refuses help"*): after the ending, the same sword only works if you've let people help.

---

## 9. Oaths (specializations)

At rank **Blaze (Arc 4)**, Lio can swear an **Oath** to one companion's way of fighting. Each Oath has a small tree of 8 nodes; Lio earns up to **8 Oath points** from **Oath Trials** (a Rift trial per race, one point per floor milestone).

- **Unlock:** an Oath opens when its companion reaches **Trusted (60)**. This gives Trust a direct build reward.
- **Switching:** free while not in a stage; Oath points don't need to be re-earned.
- **Only one Oath active** at a time, until the post-game Keeper's Oath.

| Oath | Companion | Fantasy | Signature nodes (examples) |
|---|---|---|---|
| **Warden** | Wren | Guard, Resolve, Block | *Back to Back*: +1 Resolve per stage · *Sergeant's Stripe*: +20% damage for 5 s after blocking |
| **Lorekeeper** | Bramble | Wisps, patience | *Garden Shell*: +1 Wisp slot · *Very Slow Blink*: Wisps deal +5% per second in a fight |
| **Tidesinger** | Coralie | Light Arts, songs | *Encore*: double-cast chance +10% · *Off-Key*: Auras also apply Soak |
| **Shieldbearer** | Thorga | Block, Frost, retaliation | *CLANG*: blocks reflect 50% of the hit as Frost · *Not Today, Again*: Not Today works twice per stage |
| **Forgeheart** | Kara | Heavy hits, gear | *Tempered*: gear affixes +15% · *Two Hands*: Crack reactions also apply 3 Burn |
| **Runescribe** | Ithiel | Crit, runes | *Inked*: runes apply 2 Marks · *Long Memory*: crit damage +60% vs Marked |
| **Keeper** *(post-game)* | All six | Concord | Unlocks when all six races are **Allied**: choose **one** node from **each** of the other six Oaths |

---

## 10. Example builds

Each row is a real, distinct playstyle made only from the systems above.

| Build | Core pieces | Plays like | Best for | From |
|---|---|---|---|---|
| **Lanternblade** | Humans region · Flare Slash + Echo · Dawnbreaker Cut · Second Wind | Balanced Light melee, revives | Everything, beginners | Arc 2 |
| **The Long Watch** | Long Watch Landmark · Hollis's Chain · Sweeper's Broom · Vigil loadout | Kills slowly, earns a lot | **Offline farming only** | Arc 2 |
| **Wisp Shepherd** | Shepherd · Lorekeeper Oath · Wisp Swarm + Wisp-bond · Beastkin gear · Bramble's Staff | A cloud of Wisps does the work | Safe offline pushing | Arc 4 |
| **Tidesinger** | High Tide · Tidesinger Oath · Tide Song + Riptide Lance (Chain, Echo) · Coralie's Circlet | Pure caster, waves of water | Fast wave clear | Arc 4 |
| **Frost Bulwark** | Hold the Gate · Shieldbearer Oath · Shield Bash + Retort · Thorga's First Shield | Barely attacks; enemies break on the shield | Hard bosses, safe | Arc 4 |
| **Last Stand** | Last Stand · Thorga's passive (life steal below 30%) · Hunger Lens · Not Today | Lives on the edge, huge damage | High-risk pushing | Arc 4 |
| **Two Hands** | North Tunnels · Avalanche + Shatter · Cinder Rain · Forgeheart Oath (Two Hands) | Freeze, then crack with fire | Bosses and waves | Arc 5 |
| **Forge Breaker** | Heavy Hand · Forge Hammer + Patience + Focus · Kara's Practice Hammer | One giant stunning hit every few seconds | Bosses | Arc 5 |
| **Starfall Duelist** | Starfall · Silver Volley + Split · Living Script · Elf gear (−HP) | Glass cannon, every hit a crit | Fast pushing, fragile | Arc 8 |
| **Concord Keeper** | Concord Road · Prism reactions via Element Glass · Concord Set gear · Sal's Gate Window · Keeper's Oath | A bit of everything, every color at once | Best overall endgame | Post-game |

**Balance targets**
- A Landmark build should be **+40–60% stronger in its niche** and **−20–30% weaker outside it**.
- A complete **Concord** build should be ~**10–15% stronger overall** than any single-race build at endgame, but less spiky. Mixing should win in the long run, never by a mile.
- At least **6 viable builds at launch** (Arcs 1–5) and **10+ by Arc 9**.

### Aldric's build (Memory mode)
Aldric uses the same systems with the story's limits:
- Only the **Humans region** of the Lantern Road; other regions show *"No one offered."*
- His own Landmark, **Carry It Alone**: +100% damage and +50% HP; companion passives, Concord and Wisps are disabled.
- After the ending, Memory-mode Aldric gets the full map (*"Everyone offered."*), and **Carry It Alone** can be turned off.

It's strong on paper and great for short Memory challenges, but the math makes the point: a full Concord build outscales it.

---

## 11. Casual-friendly UX

| Feature | What it does |
|---|---|
| **Flick's Picks** | Preset builds (the table above). Pick one and Kindling, Arts and Lenses are **auto-allocated** as you level. Players can leave the preset at any time. |
| **Auto-light** | One tap spends all Kindling along the preset's path. |
| **Build card** | One screen: element ring, DPS, Toughness, and tags like *Push / Boss / Farm / Offline*. |
| **Training Yard** | Wren's practice post in Wickhaven. Test DPS against any defeated boss's shadow, no risk. |
| **Breakdown panel** | Optional full math (increased vs more) for theorycrafters. |
| **Visible builds** | Element colors, Lens effects, Wisp swarms and Landmark auras all show on Lio's sprite in battle. |
| **New-region nudge** | When a region opens, Flick suggests one Waystone to try (free reset that day). |

### UI sketch: the Lantern Road

```
┌──────────────────────────────────┐
│  THE LANTERN ROAD    Kindling: 4 │
│                                  │
│          ★ · · ◆ · ·             │
│      ✦ ·/          \· ♦          │
│      · ·    ☀ ◉ ☀    · ·         │
│      ☀ ·\    (you)  /· ❄         │
│          · · ◆ · · ≈             │
│                                  │
│  ◉ Landmark  ◆ Waystone  · Lamp  │
├──────────────────────────────────┤
│ [Flick's Picks] [Auto-light]     │
│ [Loadout 1 ▾]   [Reset]          │
└──────────────────────────────────┘
```
Pinch to zoom; tap a lamp to see its effect and the path to it.

---

## 12. Unlock order by arc

| Arc | Build features unlocked |
|---|---|
| 1 | Training, hero level, Lantern Road (center + Humans region), gear with race bonus/drawback |
| 2 | Light Arts (slot 1), Beastkin region, Fence Line road, Loadout 1, Flick's Picks |
| 3 | **Lenses**, Wisps, Merfolk region, Saltmere Docks road, Art slot 2 |
| 4 | Orc region, Frozen Coast road, **Oaths**, Art slot 3, Loadout 2, Rekindle |
| 5 | Dwarf region, North Tunnels road, **Kara's forge** (affix crafting), Art slot 4 |
| 6 | Aldric's build (Memory mode), Loadout 3 |
| 7 | Elf region, Old Grove road (then everything dims in Ch 20–21) |
| 8 | Everything relights; Poisoned Roots road; Beacon Aura |
| 9 + post-game | Keeper's Oath, Aldric's Greatsword (Reforged), full Aldric map, Night+ build challenges |

---

## 13. Monetization rules for builds

Builds are where players invest thought, so purchases must never make a choice for them.

| Allowed | Not sold |
|---|---|
| **Extra loadout slots** (beyond the 3 free) | Kindling, Oath points, Landmarks |
| Lens and Art Page **bundles** (same items that drop for free) | Exclusive Lenses, Arts or uniques |
| Forge material bundles | Respecs (always paid with gold) |
| **Cosmetic Art effects** (new shapes for skill effects; the element **color** always stays, so builds stay readable) | Trust |

---

## Open questions

- Is ~200 lamps the right size for mobile, or should Part 1 start with ~140 and grow in updates?
- Should Night+ add **build-specific challenges** (e.g. "clear with a Wild-only build") for cosmetic rewards?
- Should Aldric have his own separate hero level and Kindling, or share Lio's?
- Do player-side elemental resistances add enough depth to be worth the complexity? (Not in v1.)
