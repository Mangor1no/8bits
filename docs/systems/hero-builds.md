# Hero Builds: Classes and the Skill Tree

> Status: draft v0.2. All numbers are first-pass placeholders for the economy pass.
> Related: [`races-gear-trust.md`](races-gear-trust.md) (race gear, Concord, Trust, companions), [`overworld.md`](overworld.md).

## Decisions

| Topic | Decision |
|---|---|
| **Battles** | Fully **autopilot**. No input during fights. The player's skill is in **building** Lio. |
| **Builds** | Six **classes**: Knight, Breaker (heavy hitter), Assassin, Archer, Mage, Artificer. |
| **Skill points** | Enough to master **two classes per save**, no more. |
| **No respec** | Points are permanent once saved. To try other classes, start a **new save**. |
| **Trust matters** | Each class has a **major** and a **minor** race. That race's Trust boosts the class (e.g. Elf Trust powers the Archer). |

**Design goal:** every save is a different Keeper. A player's first run might be a Knight/Mage "Paladin"; the next an Assassin/Archer "Stalker". Replaying the story is how you explore the builds, and the six races feel different each time because different races matter most to your build.

---

## 1. Where Lio's power comes from

| Source | Type | Unlocks | What it gives |
|---|---|---|---|
| **Attributes** (STR, DEX, CON, INT, WIS, CHA) | **Build** | Arc 1 | 3 free points per level; weapon scaling, requirements, milestones |
| **Skill tree** (Hearth + two class paths) | **Build** | Arc 1 / Ch 5 / Arc 4 | Stats, class skills, notables, Masteries |
| **Class affinity** (race Trust) | **Build** | With each race | Bonus stats for classes tied to that race |
| **Light Arts** (skills) | **Build** | Ch 5 | Up to 4 auto-cast skills |
| **Lenses** (skill modifiers) | **Build** | Arc 3 | Change how a Light Art works |
| **Gear** (race bonus + drawback + affixes + uniques) | **Build** | Arc 1 | Race identity, random affixes, build-enabling uniques |
| **Kara's forge** | **Build** | Arc 5 | Reforge, seal and temper affixes |
| **Wisps** (pets) | Build | Arc 3 | Extra damage and effects |
| **Meals** (cooking) | Build | Arc 2 | Temporary buffs, many class-specific (see [`overworld.md`](overworld.md#7-cooking)) |
| **Training** (gold → flat stats) | Vertical | Arc 1 | Infinite flat stats. Fed by the Vigil. |
| **Companion passives** (Trust) | Vertical | Arc 2 | General passives (gold, cooldowns, attack...) |
| **Rekindle** (prestige) | Vertical | Arc 4 | Resets **Vigil** progress only, for permanent stats. Never touches the tree. |

---

## 2. Attributes and stats

### Six attributes (the classic set)

Lio uses the classic six attributes, with their standard names and three-letter abbreviations, so any RPG player reads them instantly. Their meanings follow the classic split: three **physical** (STR, DEX, CON) and three **mental** (INT, WIS, CHA).

| Attribute | Classic meaning | In battle, per point (placeholder) |
|---|---|---|
| **STR** Strength | Physical power | +1% damage with swords, axes and mauls · +0.05% Block (with a shield) · +0.1% stun duration |
| **DEX** Dexterity | Agility, reflexes, coordination | +1% damage with daggers, bows and crossbows · +0.15% attack speed · +0.05% Dodge |
| **CON** Constitution | Endurance, health | +1% max HP · +0.1% Defense · +0.02% HP regen per second · −0.1% ailment duration on Lio |
| **INT** Intelligence | Reasoning, knowledge | +1% construct damage and HP · +0.3% crit damage ("knows where to strike") · +0.2% Lens effect |
| **WIS** Wisdom | Insight, perception, the mystical | +1% **Spell Art** damage · +1% Wisp damage · +0.05% cooldown reduction · +0.05% crit chance · +0.2% ailment effect |
| **CHA** Charisma | Force of personality, leadership | +1% **Aura Art** effect (banners, songs, auras) · +0.05% chance an enemy **falters** and skips its attack · +0.2% HP restored by Resolve |

**Charisma is a battle stat here, not a social one.** It doesn't touch Trust, prices or companions: Trust is earned only through quests and gifts. Charisma is Lio's *presence*: the banner that steadies, the song that carries, the light enemies hesitate in front of.

**CON is everyone's stat.** Like in classic RPGs, it's no class's primary attribute, but every build puts some points in it to survive.

**Not used:** Luck (loot and gold stay in the Hearth tree and on gear) and Perception (folded into Wisdom, as many games do).

### What scales with what

| Thing | Scales with |
|---|---|
| Sword (Knight) | STR; the **shield's Block** also with STR |
| Axe / maul (Breaker) | STR |
| Twin daggers (Assassin) | DEX; INT adds crit damage |
| Bow (Archer) | DEX; WIS adds crit chance |
| Staff (Mage) | WIS (basic attacks are light bolts) |
| Crossbow (Artificer) | DEX; **constructs** scale with INT |
| **Weapon Arts** (Shield Bash, Cleave, Volley, Flare Slash, Dawnbreaker Cut...) | The weapon's attribute |
| **Spell Arts** (Riptide Lance, Frost Nova, Marking Arrow, Starfall Volley, Great Wave...) | WIS |
| **Aura Arts** (Rally Banner, War Cry, Tide Song, Wickhaven Stand, Beacon) | CHA (strength of the effect) |
| **Constructs** (Ballista Turret, Clockwork Hound, Forge Golem) | INT |
| Ailments (Burn, Rend, Chill...) | Damage from the Art that applied them; effect from WIS |

Every Light Art is tagged **Weapon**, **Spell** or **Aura** in its tooltip.

### Primary and secondary attribute per class

| Class | Primary | Secondary | Why |
|---|---|---|---|
| **Knight** | **CHA** | STR | A leader on the field: banners, Resolve, enemies falter. The sword and shield need STR. |
| **Breaker** | **STR** | CON | Biggest hits; needs a deep HP pool (and Last Stand lives on it) |
| **Assassin** | **DEX** | INT | Speed and dodges; INT finds the weak point for huge crits |
| **Archer** | **DEX** | WIS | Bow damage and speed; WIS gives the eye for crits and powers Marks |
| **Mage** | **WIS** | CHA | Spells from WIS; Tide Song and other auras from CHA (Coralie sings) |
| **Artificer** | **INT** | DEX | Constructs from INT; the crossbow from DEX |

Every attribute except CON is a primary for at least one class and a secondary for another:

| Attribute | Primary for | Secondary for |
|---|---|---|
| STR | Breaker | Knight |
| DEX | Assassin, Archer | Artificer |
| CON | — (everyone) | Breaker |
| INT | Artificer | Assassin |
| WIS | Mage | Archer |
| CHA | Knight | Mage |

### Where attribute points come from

| Source | Amount | Notes |
|---|---|---|
| **Starting value** | 10 in each | |
| **Level up** | **3 free points per level** (297 by level 100) | Player allocates. **Pencilled until saved** at a lantern post, then permanent, like skill points. |
| **Class path nodes** | About +15 primary and +10 secondary per path | Built into each class path's Tier I–III |
| **Gear affixes** | +5 to +40 per affix | The main way to reach requirements and milestones late |
| **Meals** | +5 to +20, temporary | e.g. *Keeper Bun* +10 CON |

**Typical level 100 hero:** primary **~250**, secondary **~130**, CON **~80**, the rest **10–40**.

**Flick's Picks** auto-allocates with a ratio for each class pair (e.g. Archer/Mage: 40% DEX, 35% WIS, 10% CHA, 15% CON). Players can take over at any time.

### Weapon requirements (soft)

Weapons and shields list an attribute **requirement** (e.g. *Starleaf Longbow: 120 DEX*). Below it, the item still works, at reduced strength:

```
item stats × (your attribute ÷ requirement), never below 50%
```

This is what makes the **second class** a real investment: a Mage who picks up the Archer path needs DEX before an Epic bow pays off. No item is ever greyed out.

### Milestones (every 50 points)

Every 50 points in an attribute unlocks a small perk. A primary attribute reaches all five; a secondary usually two or three. Flick comments the first time each one unlocks.

| Points | STR | DEX | CON |
|---|---|---|---|
| **50** | *Firm Grip*: +10% stun duration | *Light Feet*: +3% Dodge | *Stubborn*: +5% max HP |
| **100** | *Shove*: hits push enemies back, delaying their attacks | *Quick Hands*: +10% attack speed | *Warm Hands*: regenerate 0.5% HP per second |
| **150** | *Heavy Arms*: +10% damage to bosses | *Second Step*: after a dodge, the next attack is 50% faster | *Thick Skin*: ailments on Lio last half as long |
| **200** | *Unshaken*: immune to stun and knockback | *Fox's Eye*: +5% crit chance | *Not Yet*: Resolve revives with +30% HP |
| **250** | *Mountain's Weight*: +20% weapon damage | *Silver Wind*: +20% weapon damage | *Iron Heart*: +15% max HP, +10% Defense |

| Points | INT | WIS | CHA |
|---|---|---|---|
| **50** | *Tinker*: +1 construct HP bar segment (constructs survive one more hit) | *Kindled*: −5% cooldowns | *Steady Voice*: Aura Arts +10% area |
| **100** | *Weak Point*: +25% crit damage | *Bright Mind*: +1 level to all Light Arts | *Banner Bearer*: auras also grant +5% Defense |
| **150** | *Clever Glass*: +1 Lens socket on one Art | *Steady Glow*: ailments last 25% longer | *Falter*: enemies that falter are Dazzled |
| **200** | *Overclock*: constructs attack 20% faster | *Overflow*: 10% chance a Light Art doesn't go on cooldown | *Rally*: when Resolve triggers, +30% damage for 8 s |
| **250** | *Master Plan*: +20% construct damage | *Lantern Mind*: +20% Spell Art damage | *Beacon of Courage*: +1 Resolve per battle |

*Warm Hands* is a quiet callback: Aldric came home from the Long Night with cold hands.

### Dual-class pairs and attributes

| Kind of pair | Example | Attributes |
|---|---|---|
| **Focused** (share the primary or secondary) | Knight + Mage (CHA), Assassin + Archer (DEX), Archer + Mage (WIS), Assassin + Artificer (INT, DEX), Breaker + Knight (STR) | Easy to stat; reach high milestones fast |
| **Split** (share nothing) | Breaker + Mage, Knight + Artificer, Breaker + Archer | Need three or four attributes; fewer milestones, but more reactions and stronger-feeling titles |

**Balance target:** split pairs stay within ~10% of focused pairs' Power at endgame, through path attribute nodes, soft requirements and gear affixes.

### Aldric's attributes (Memory mode)

Fixed: **STR 260 · CON 220 · DEX 40 · INT 30 · WIS 10 · CHA 10.** The stat screen says it without a word: he never let the lantern help him (WIS 10), and he never rallied anyone (CHA 10).

### UI sketch: attributes

```
┌──────────────────────────────────┐
│  ATTRIBUTES        Free: 3 ✎     │
│  STR  Strength      42      [+]  │
│  DEX  Dexterity    268 ★5   [+]  │
│  CON  Constitution  86      [+]  │
│  INT  Intelligence  12      [+]  │
│  WIS  Wisdom       151 ★3   [+]  │
│       next: Overflow at 200      │
│  CHA  Charisma      24      [+]  │
├──────────────────────────────────┤
│ Power 18,420 → 18,610 (pencilled)│
│ [Flick's Picks]  [Training Yard] │
└──────────────────────────────────┘
 ★ = milestones reached · tap a row for its breakdown (base / gear / meal)
```

### Core stats

| Offense | Defense | Utility |
|---|---|---|
| Attack (weapon damage) | Max HP | Gold found |
| Attack speed | Defense (flat damage reduction) | XP gained |
| Skill damage | Dodge | Vigil earnings |
| Cooldown reduction (cap 60%) | Block (stops 60% of a hit) | Lamp Oil found |
| Crit chance / crit damage | Life steal / regen | Construct and Wisp power |
| Stun duration | Block chance | |
| Element damage (6 types) | **Resolve** (revives per battle) | Ailment chance / effect |

### Damage formula

```
Base damage (weapon + Light Art)
  + added flat damage
  × (1 + sum of all "increased" bonuses)     ← attributes, tree nodes, affixes, affinity, passives
  × each "more" multiplier, separately       ← Masteries, Lenses, dual-class title
  × crit (if it crits)
  × enemy weakness / resistance
```

The UI shows one **Power** number and DPS; a **Breakdown** panel shows the full math for theorycrafters.

---

## 3. The six classes

The **weapon** decides which class is active in battle. Lio carries the weapons of both his classes and switches between them with loadouts (§8).

| Class | Weapon | Primary / secondary | Role | Element | Major race | Minor race | Mentor |
|---|---|---|---|---|---|---|---|
| **Knight** | Sword and shield | CHA / STR | Balanced tank: Block, Resolve, steady damage | Light | **Humans** | Dwarves | Wren (and Captain Rusk) |
| **Breaker** *(heavy hitter)* | Two-handed axe or maul | STR / CON | Slow, huge hits; stronger when hurt | Frost | **Orcs** | Beastkin (bear-folk) | Thorga |
| **Assassin** | Twin daggers | DEX / INT | Fast, dodgy; bleeds and executes | Wild | **Beastkin** (fox- and wolf-folk) | Elves | Chief Ashfang |
| **Archer** | Bow | DEX / WIS | Ranged crits, multi-shot | Star | **Elves** | Humans (Aurel longbows) | Captain Rusk, then Ithiel |
| **Mage** | Staff | WIS / CHA | Light Arts caster: area, cooldowns, reactions | Tide (+ Frost) | **Merfolk** | Orcs (frost shamans) | Teacher Maris and Coralie |
| **Artificer** | Crossbow + contraptions | INT / DEX | Turrets, bombs and constructs fight with Lio | Ember | **Dwarves** | Merfolk (sea-glass and brass) | Kara |

Each race is the **major** race of one class and the **minor** race of another, so every race matters to exactly two classes.

### How each class looks in battle
Each class changes Lio's battle stance and attack animation, and his overworld sprite carries the weapon on his back. The scarf, the lantern and the rank outfit pieces stay on every version.

| Class | Battle look |
|---|---|
| Knight | Shield forward, short sword chops; Block flashes gold |
| Breaker | Two-handed overhead swings, ground cracks with frost |
| Assassin | Low stance, dashes through enemies, orange bleed slashes |
| Archer | Stands back, fires silver arrows, crits leave star sparkles |
| Mage | Staff raised, water and frost spells, Tide Song rings |
| Artificer | Crossbow bolts, a turret and a clockwork hound beside him, ember bombs |

---

## 4. The skill tree

```
                    ┌──────────────┐
                    │  HEARTH      │  ← shared trunk (27 points)
                    │  (everyone)  │
                    └──────┬───────┘
     ┌──────────┬──────────┼──────────┬──────────┬──────────┐
  KNIGHT     BREAKER   ASSASSIN    ARCHER      MAGE     ARTIFICER
  (50 pts)   (50 pts)  (50 pts)   (50 pts)   (50 pts)   (50 pts)

  Lio can walk at most TWO class paths per save.
```

### Skill points

| Source | Points |
|---|---|
| Hero level 2–100 | 1 per level (99), plus 3 **attribute** points per level (see §2) |
| Each Beacon lit | 2 (12) |
| Each of Aldric's 16 journal pages found in the overworld | 1 (16) |
| **Total per save** | **127** |

**127 = Hearth 27 + two full class paths 50 + 50.** A player who skips secrets can still master two classes by skimping on Hearth. There is no third path: the tree only allows two.

### When paths open (tied to the story)

| Moment | What opens |
|---|---|
| Arc 1 | **Hearth** only. Lio is just a kid with a plain sword. |
| **Ch 5, Shrine of Dawn** | **First Path.** After the Mirror Knight, the pool shows six reflections of Lio, one per class. Bramble: *"……Which one is you?"* The player picks. |
| **Ch 12, Rekindle** | **Second Path.** Varka relights the blue flame: *"When a flame goes out, relight it."* Any of the other five classes. |

Both choices show a clear warning: *"This path is yours for this whole journey."*

### No respec, but no accidents
- **Pencil, then ink.** New points are **pencilled in** and can be moved freely until Lio **saves at a lantern post**. Saving inks them in permanently. A misclick never costs a build.
- **Preview before you commit:** every node shows its effect on Power and DPS, and the **Training Yard** in Wickhaven lets you test pencilled points against any boss you've beaten.
- **New build = new save.** Up to **5 save slots**, all free.

### Hearth (shared trunk, 27 points)
Useful for everyone. Multi-rank nodes.

| Node | Ranks | Per rank |
|---|---|---|
| Sturdy | 5 | +4% max HP |
| Steady Hands | 5 | +3% Attack |
| Thick Coat | 3 | +4% Defense |
| Sweeper's Eye | 3 | +5% gold |
| Quick Study | 3 | +5% XP |
| Night Owl | 3 | +5% Vigil earnings |
| Lamp Trimmer | 2 | +5% Lamp Oil |
| **Left Foot Forward** (notable) | 1 | First hit of every battle always crits |
| **Grandma's Kitchen** (notable) | 1 | Meals last 50% longer; −50% "rustic" chance |
| **One More Step** (notable) | 1 | +1 Resolve per battle |

### Class path structure (50 points each)

| Tier | Needs (points in this path) | Contains |
|---|---|---|
| **I** | 0 | Weapon stat nodes, the class's first Art |
| **II** | 10 | Notables, the class's second Art |
| **III** | 25 | Bigger notables, the class's third Art |
| **Mastery** | 40 | Choose **one of two** Masteries (5 ranks). The other is locked for this save. |

The Mastery choice means even the same two classes can play differently on another save.

### Full example: Archer path

| Tier | Node | Ranks | Effect (at max) |
|---|---|---|---|
| I | Bowstring | 5 | +25% bow damage |
| I | Light Feet | 3 | +9% Dodge |
| I | **Piercing Shot** (Art) | 1 | Arrow that passes through every enemy in a line |
| I | Steady Aim | 3 | +9% crit chance |
| II | **Volley** (Art) | 1 | 5 arrows in a fan |
| II | Quick Draw | 4 | +20% attack speed |
| II | *Notable:* **Silver Fletching** | 1 | Crits apply Mark |
| II | *Notable:* **Rooftop Drill** | 1 | +30% damage to enemies at the back of a wave |
| III | **Marking Arrow** (Art) | 1 | Marks every enemy hit; Marked enemies take +20% crit damage |
| III | Keen Eye | 5 | +50% crit damage |
| III | *Notable:* **Never Miss** | 1 | Arrows can't be dodged; +10% hit damage |
| III | *Notable:* **Light Quiver** | 1 | Every 5th arrow is a free Piercing Shot |
| III | Wind Reader | 3 | +15% projectile speed and +1 projectile on Volley |
| Mastery | **Sharpshooter** | 5 | Crits deal **triple** damage; non-crits deal half |
| Mastery | **Windrunner** | 5 | +50% attack speed; arrows chain to 1 more enemy; −20% crit damage |

*(Tier points add up to 50 with Mastery maxed. Exact layout is for the tree pass.)*

### Every class at a glance

| Class | Arts (I / II / III) | Key notables | Mastery A | Mastery B |
|---|---|---|---|---|
| **Knight** | Shield Bash · Sweeping Cut · Rally Banner (aura: +Defense) | *Guard Drill* (+Block), *Hold the Line* (Block heals 2% HP), *Second Wind* (Resolve revives at full HP) | **Bulwark**: −25% damage taken, blocks reflect damage; −15% attack speed | **Lantern Knight**: hits add Light damage, Resolve revives with a blast of light |
| **Breaker** | Cleave · Ground Slam (Frost, Chill) · War Cry | *Heavy Hand* (every hit stuns briefly), *Not Today* (survive a lethal hit once per battle), *Seventy Winters* (+Freeze duration) | **Unstoppable**: hits deal 80% more damage and always stun; attack-speed bonuses don't apply | **Last Stand**: below 50% HP, +60% Attack and +15% life steal; can't be healed above 50% |
| **Assassin** | Fox Step (dash through) · Rend Flurry · Lantern Smoke (Dazzle, +Dodge) | *Thick Fur* (+Dodge), *Scent of Blood* (+Rend damage), *Low Stance* (+crit after dodging) | **Bladedancer**: every dodge triggers a free crit counter | **Hunter**: Rend stacks to 10; enemies below 15% HP are executed |
| **Archer** | Piercing Shot · Volley · Marking Arrow | *Silver Fletching*, *Never Miss*, *Light Quiver* | **Sharpshooter** | **Windrunner** |
| **Mage** | Riptide Lance · Tide Song (aura, Soak) · Frost Nova | *Undertow* (+damage to Soaked), *Off-Key Chorus* (multi-hit refunds cooldown), *Sea Glass* (+1 Lens socket) | **Tidecaller**: Light Arts deal 100% more damage; basic attacks deal none | **Elementalist**: reactions deal +60%; each element cast boosts the next different one by 20% |
| **Artificer** | Bellows Bomb (Ember area) · Ballista Turret · Clockwork Hound | *Riveted* (constructs +HP), *Bellows* (+Burn), *Master's Mark* (+stats on Epic+ gear) | **Siegewright**: +2 construct limit, constructs +50% damage; Lio's own bolts −40% | **Forgemaster**: gear affixes +25%; Kara's forge results doubled; hits apply Burn |

---

## 5. Class affinity: how race Trust shapes builds

Each class gets an **affinity bonus** from its two races. It scales with that race's Trust tier (the same scale as companion passives: Friendly 40%, Trusted 60%, Devoted 80%, Allied 100%). The minor race gives about half as much.

| Class | Major race: bonus at Allied | Minor race: bonus at Allied | **Affinity Art** (major race at Trusted) |
|---|---|---|---|
| **Knight** | Humans: +25% Defense, +1 Resolve | Dwarves: +15% Block | **Wickhaven Stand**: Lio plants his shield; 3 s of total Block, then a light blast. *Taught by Wren.* |
| **Breaker** | Orcs: +30% two-handed damage, +10% life steal below 50% HP | Beastkin: +15% max HP | **Avalanche Swing**: huge Frost swing that Freezes everything hit. *Taught by Thorga.* |
| **Assassin** | Beastkin: +15% Dodge, +30% Rend damage | Elves: +10% crit chance | **Pack Hunt**: three spirit foxes dash through, executing enemies under 15% HP. *Taught by Ashfang.* |
| **Archer** | Elves: +15% crit chance, +40% crit damage | Humans: +10% attack speed | **Starfall Volley**: a rain of silver arrows; every crit spawns another arrow. *Taught by Ithiel.* |
| **Mage** | Merfolk: +25% skill damage, −15% cooldowns | Orcs: +20% Frost damage | **Great Wave**: a wave Soaks the whole field; always double-casts. *Taught by Teacher Maris.* |
| **Artificer** | Dwarves: +30% construct damage, +1 construct limit | Merfolk: −15% construct cooldowns | **Forge Golem**: summons a small Forge Warden for 15 s. *Taught by Kara.* |

**Affinity Arts** are learned through a short mentor quest when the major race reaches **Trusted (60)**. They're the strongest Art each class gets.

### Timing (show, don't tell)
Races join at different points in the story, so each class has a different rhythm. That's intended and is part of why replays feel different.

| Class | Early help | Big payoff |
|---|---|---|
| Knight | Humans from Arc 1 | Steady all game |
| Breaker | Beastkin (Arc 2) | Orcs, Arc 4 |
| Assassin | Beastkin (Arc 2) | Elves join late as a bonus |
| Archer | Humans from Arc 1 | **Late bloomer:** Elves in Arc 8, then Starfall Volley |
| Mage | Merfolk (Arc 3) | Orcs (Arc 4) add Frost |
| Artificer | Merfolk (Arc 3) | Dwarves, Arc 5 |

Race gear naturally fits the classes too: Elf gear (+crit, +attack speed) for Archers, Orc gear (+Attack, low-HP life steal) for Breakers, Merfolk gear (+skill damage, −cooldowns) for Mages, and so on. Concord and Discord rules still apply (see [`races-gear-trust.md`](races-gear-trust.md)).

---

## 6. Dual-class titles

When **both** paths reach Mastery, Lio earns a **title** with an always-on bonus. Fifteen pairs, fifteen titles: a reason to replay.

| Pair | Title | Bonus |
|---|---|---|
| Knight + Breaker | **Juggernaut** | Blocking charges your next heavy hit: +50% damage |
| Knight + Assassin | **Duelist** | After a block, your next strike always crits |
| Knight + Archer | **Warden** | +15% Block; arrows apply Dazzle |
| Knight + Mage | **Paladin** | Light Arts heal 2% HP; +20% Light damage |
| Knight + Artificer | **Siege Knight** | Constructs draw enemy attacks; +5% Defense per construct |
| Breaker + Assassin | **Reaver** | Heavy-hit crits apply 3 Rend |
| Breaker + Archer | **Ironbow** | Arrows stun for 0.3 s |
| Breaker + Mage | **Battlemage** | Each Light Art cast gives +10% Attack for 5 s (stacks 3×) |
| Breaker + Artificer | **Demolisher** | Crack reactions spread to nearby enemies |
| Assassin + Archer | **Stalker** | Marks also apply Rend; Hunt reactions +50% |
| Assassin + Mage | **Spellblade** | Light Arts deal +5% per Rend stack on the target |
| Assassin + Artificer | **Saboteur** | Every dodge drops a Bellows Bomb |
| Archer + Mage | **Starweaver** | Arrows apply Soak; Tide spells apply Mark |
| Archer + Artificer | **Bolt Marshal** | Constructs use your crit chance and crit damage |
| Mage + Artificer | **Runesmith** | Constructs cast your last Light Art at 30% damage |

**Aldric** (Memory mode) is a fixed **Juggernaut**: Knight + Breaker, Bulwark + Unstoppable, plus his own *Carry It Alone* (+100% damage, +50% HP; companions, Concord and Wisps disabled). It shows the player what a finished build looks like, and why he still lost.

### Hall of Keepers (across saves)
A local record of every finished save: class pair, title, Masteries, final Power. Collecting titles unlocks **cosmetics only** (class outfits, portrait frames, a title banner). **No power carries between saves.**

---

## 7. Light Arts

Lio auto-casts up to **4 Light Arts**, plus his basic attack.

| Slot | Unlocks at rank |
|---|---|
| 1 | Spark (Arc 2, Ch 5) |
| 2 | Flame (Arc 3) |
| 3 | Blaze (Arc 4) |
| 4 | Torch (Arc 5) |

- **Class Arts** (3 per class from the tree + 1 Affinity Art) need that class's weapon equipped.
- **Story Arts** work with any weapon and change shape to match it:

| Story Art | Learned | Effect |
|---|---|---|
| **Flare Slash** | Ch 5 | A gold arc (a sweep for melee, a flare arrow for the bow, a light bolt for staff and crossbow) |
| **Dawnbreaker Cut** | Arc 4 (journal page, after the black knight duel) | Huge arc of light; the move Lio answers Aldric with in Ch 27 |
| **Beacon** | Arc 8 | Aura: +10% damage and regen |

Light Arts level up with **Art Pages** (Lantern Reveal, the Vigil, chests), max level 30.

---

## 8. Elements, reactions, Lenses, Wisps

### Six elements (one per Beacon)
| Element | Race | Color | Ailment |
|---|---|---|---|
| **Light** | Humans | Gold | **Dazzle**: enemy misses more, takes +10% Light damage |
| **Wild** | Beastkin | Hearth orange | **Rend**: bleed, stacks to 5 |
| **Tide** | Merfolk | Sea teal | **Soak**: slowed 20%, sets up reactions |
| **Frost** | Orcs | Ice blue | **Chill → Freeze** at 5 stacks |
| **Ember** | Dwarves | Ember red | **Burn**: stacks to 10 |
| **Star** | Elves | Silver | **Mark**: next crit +100% crit damage |

### Reactions
| Reaction | Trigger | Effect |
|---|---|---|
| **Crack** | Ember hits a Frozen enemy | +150% hit damage, consumes Freeze |
| **Floe** | Frost hits a Soaked enemy | Freezes at 2 Chill stacks instead of 5 |
| **Steam** | Ember + Soak | Area cloud that Dazzles |
| **Hunt** | Wild hits a Marked enemy | Rend can crit |
| **Prism** | 3+ elements on one enemy within 5 s | +25% damage taken for 5 s |

Dual-class builds are how most players reach reactions: a Mage/Artificer gets Floe and Crack; an Assassin/Archer gets Hunt.

**Boss weaknesses:** each boss shows one weak (+30%) and one resisted (−30%) element. The weakness is always one the player can already use.

### Lenses (Arc 3)
Sea-glass panes set into a Light Art. 1 socket at Art level 1, 2 at 10, 3 at 20.

| Lens | Effect |
|---|---|
| **Split** | +2 projectiles / targets; 30% less damage |
| **Echo** | Repeats 0.5 s later at 60% |
| **Widen** / **Focus** | +40% area / 40% more single-target damage |
| **Haste** / **Patience** | −25% cooldown, 15% less damage / 60% more damage, +50% cooldown |
| **Hunger** | 5% of damage heals Lio |
| **Chain** | Bounces to 2 more enemies |
| **Shatter** | Frozen enemies killed by it explode |
| **Retort** | Auto-casts when Lio takes a big hit |
| **Last Light** | Auto-casts with 200% more damage when Resolve triggers |
| **Element Glass** (6) | Converts 60% of damage to that element, adds its ailment, changes the Art's color |

### Wisps (Arc 3)
Small light spirits that orbit Lio and attack on their own. 3 slots; each Wisp has an element and a trait. They work with every class (their damage scales with WIS, so Mages and Archers get the most from them).

---

## 9. Gear for builds

Race gear rules stay as in [`races-gear-trust.md`](races-gear-trust.md). Builds add:

- **Weapon types per class:** sword + shield, two-handed axe/maul, twin daggers, bow, staff, crossbow. Every race makes every weapon type (an Elf bow, an Orc bow, a Dwarf bow...), each with its race bonus and drawback.
- **Affixes:** Common 0 · Uncommon 1 · Rare 2 · Epic 3 · Legendary 4 · Mythic 4 + a Mythic-only affix. Pool includes class-tagged affixes (+bow damage, +construct limit, +Block...).
- **Kara's forge (Arc 5):** Reforge (reroll one affix) · Seal (lock one) · Temper (raise a tier) · Salvage.
- **"Equip best"** follows the active loadout's class.

### Loadouts
Each save has **two class loadouts** (one per path: weapon, gear, Arts, Lenses, Wisps) and one of them is the **Vigil loadout**, which fights the idle Vigil in the background and offline. A common pattern: explore with one class, let the other farm the Vigil.

### Firstlight (Ch 14)
Kara and Thorga forge **Firstlight** in the shape of Lio's **first class's weapon** (a sword and shield, a maul, twin daggers, a bow, a staff or a crossbow), always with a blue frost-iron core and a gold edge. *"His was heavier."* works for all of them.

### Uniques (examples)
| Unique | Class | Effect | Where |
|---|---|---|---|
| **Hollis's Chain of Office** | Any | +60% gold and XP; you can't crit | Human quest |
| **Thorga's First Shield** | Knight | Block chance doubled; max 1 attack per second | Orc Allied recipe |
| **Kara's Practice Hammer** | Breaker | Hits always stun; stuns last twice as long | Dwarf Allied recipe |
| **Ashfang's Fang** | Assassin | Rend stacks to 8; Rend kills heal 3% HP | Beastkin quest |
| **Ithiel's Quill-Bow** | Archer | Marking Arrow fires twice | Elf Allied recipe |
| **Coralie's Lost Circlet** | Mage | +15% chance for Light Arts to cast twice | Merfolk Allied recipe |
| **Bramble's Spare Staff** | Mage | Wisps use your crit chance and crit damage | Beastkin Allied recipe |
| **Sal's Barrel Valve** | Artificer | Constructs apply Soak | Saltmere quest |
| **Old Grumbles' Nightcap** | Any | +30% Vigil earnings; −10% attack speed while exploring | Frostpeak secret |
| **Aldric's Greatsword, Reforged** | Breaker | +25% damage per Allied companion; can't be equipped with none | Post-game |

---

## 10. Example builds (one save each)

| Save | First path → Second path | Masteries | Title | Plays like |
|---|---|---|---|---|
| **The Paladin** | Knight → Mage | Lantern Knight + Elementalist | Paladin | Shield, light blasts, healing Arts. Safe, good first run. |
| **The Stalker** | Assassin → Archer | Hunter + Sharpshooter | Stalker | Marks and bleeds; enemies melt. Fragile until the elves join. |
| **The Juggernaut** | Breaker → Knight | Unstoppable + Bulwark | Juggernaut | Aldric's build: slow, unkillable, giant hits. |
| **The Runesmith** | Artificer → Mage | Siegewright + Tidecaller | Runesmith | A small army of constructs casting spells. Lio barely swings. |
| **The Reaver** | Breaker → Assassin | Last Stand + Bladedancer | Reaver | Lives on low HP, dodges, counters. High risk. |
| **The Starweaver** | Mage → Archer | Elementalist + Windrunner | Starweaver | Arrows and waves trading Soak and Mark; reaction engine. |

**Balance targets**
- Every **single class** must be able to finish the story on its own (the second path only opens in Arc 4).
- Every **pair** should clear all story content. Some pairs are easier than others; none should be required.
- Masteries: **+40–60% in their niche**, weaker outside it.

---

## 11. UX for casual players

| Feature | What it does |
|---|---|
| **Path preview** | Before choosing a path: a short battle demo of that class and Flick's one-line pitch (*"Bow. Stand at the back. Very sensible. Very boring. I love it."*). |
| **Flick's Picks** | Per class, a suggested route through the path. One tap pencils it in. |
| **Pencil, then ink** | Points stay movable until the next lantern-post save. |
| **Training Yard** | Test pencilled points against any defeated boss. |
| **Build card** | One screen: classes, title, Power, DPS, Toughness, elements, best use. |
| **Visible builds** | Weapon, stance, element colors, constructs and Wisps all show in battle. |

### UI sketch

```
┌──────────────────────────────────┐
│  SKILL TREE        Points: 3 ✎   │  ✎ = pencilled
│  Path 1: ARCHER  ████████░░ 38/50│
│  Path 2: MAGE    ███░░░░░░░ 14/50│
│  Hearth          ██████░░░░ 18/27│
├──────────────────────────────────┤
│   [ Silver Fletching ✓ ]         │
│        │                         │
│   [ Keen Eye 3/5 ✎ ]──[ Never ]  │
│        │                         │
│   [ MASTERY: Sharpshooter | Wind ]│
├──────────────────────────────────┤
│ Elf Trust: Trusted → Starfall    │
│ Volley ready to learn (Ithiel)   │
│ [Training Yard] [Flick's Picks]  │
└──────────────────────────────────┘
```

---

## 12. Unlock order

| Arc | Build features |
|---|---|
| 1 | Attributes, Hearth tree, Training, gear, the Vigil (Ch 3) |
| 2 | **First Path** (Ch 5), Light Arts, cooking |
| 3 | Lenses, Wisps, Art slot 2 |
| 4 | **Second Path** (Ch 12, Rekindle), Art slot 3 |
| 5 | Kara's forge, Firstlight, Art slot 4 |
| 6 | Aldric's fixed Juggernaut build (Memory mode) |
| 7–8 | Elf affinity (Archer and Assassin payoff), Beacon Art |
| 9 + post-game | Dual-class titles completed, Hall of Keepers, Night+ |

---

## 13. Monetization rules for builds

| Allowed | Never sold |
|---|---|
| Lens, Art Page and forge material **bundles** (same items that drop for free) | Skill points, attribute points, classes, Masteries, Affinity Arts |
| **Class outfits** and **weapon skins** (element colors always stay readable) | Save slots (5, all free) |
| VIP (24 h Vigil offline cap) | Trust |

**Purchases across saves:** permanent purchases (VIP, outfits, skins) apply to **every save**. Consumable bundles are delivered to the save that bought them.

---

## Open questions

- **Replay speed:** should a new save offer a "Legacy" option (skip seen cutscenes, +XP for each finished save, capped at +30%) to make replays less of a grind? It gives no tree power.
- Is **5 save slots** the right number?
- Six classes at launch, or start with four (Knight, Breaker, Archer, Mage) and add Assassin and Artificer in updates?
