# Hero Builds: Classes and the Mastery Tree

> Status: draft v0.2. All numbers are first-pass placeholders for the economy pass.
> Related: [`races-gear-trust.md`](races-gear-trust.md) (race gear, Concord, Trust, companions), [`overworld.md`](overworld.md).

## Decisions

| Topic | Decision |
|---|---|
| **Battles** | **Real time, player-controlled**: the player moves Lio, attacks and casts his Light Arts ([`combat.md`](combat.md)). The build decides the numbers; VIP owners can switch on auto-attack. |
| **Builds** | Six **classes**: Knight, Breaker (heavy hitter), Assassin, Archer, Mage, Artificer. |
| **Mastery points** | Enough to master **two classes per save**, no more. |
| **No respec** | Points are permanent once saved. To try other classes, start a **new save**. |
| **Trust matters** | Each class has a **major** and a **minor** race. That race's Trust boosts the class (e.g. Elf Trust powers the Archer). |

**Design goal:** every save is a different Keeper. A player's first run might be a Knight/Mage "Paladin"; the next an Assassin/Archer "Stalker". Replaying the story is how you explore the builds, and the six races feel different each time because different races matter most to your build.

---

## 1. Where Lio's power comes from

| Source | Type | Unlocks | What it gives |
|---|---|---|---|
| **Attributes** (STR, DEX, CON, INT, WIS, CHA) | **Build** | Arc 1 | 3 free points per level; weapon scaling, requirements, milestones |
| **Mastery tree** (Hearth + two class paths) | **Build** | Arc 1 / Ch 5 / Arc 4 | Stats, class skills, notables, Capstones |
| **Class affinity** (race Trust) | **Build** | With each race | Bonus stats for classes tied to that race |
| **Light Arts** (skills) | **Build** | Ch 5 | Up to 4 skills, cast with their buttons |
| **Lenses** (skill modifiers) | **Build** | Arc 3 | Change how a Light Art works |
| **Gear** (race bonus + drawback + affixes + uniques) | **Build** | Arc 1 | Race identity, random affixes, build-enabling uniques |
| **Forging and gems** | **Build** | Ch 1–2 | Forge gear +1 to +15 for more stats; set gems dropped by monsters for special effects (Hob's smithy; Kara's forge past +10) |
| **Radiant gear and talismans** (diamonds, optional) | Build | Ch 1 | Never needed: Radiant gear with chosen affixes and a build effect; talismans that protect forging and gem removal (see [`economy.md`](economy.md)) |
| **Pets** (side system) | Side | After Ch 3 | Hatched from monster eggs; up to 3 fight beside Lio (see [`pets.md`](pets.md)) |
| **Potions** (belt, tonics) | Side | Arc 1 | Auto-drunk by rules; short buffs (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md)) |
| **Item sets** | Build | Ch 5 | 6 per class; 4-piece bonuses change how a class plays (see [`item-sets.md`](item-sets.md)) |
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
| **WIS** Wisdom | Insight, perception, the mystical | +1% **Spell Art** damage · +1% pet damage · +0.05% cooldown reduction · +0.05% crit chance · +0.2% ailment effect |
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
| Staff (Mage) | WIS (basic attacks are arcane bolts) |
| Crossbow (Artificer) | DEX; **constructs** scale with INT |
| **Weapon Arts** (Chain of Dawn, Dawn Shield, Glacier Cleave, Blizzard, Avalanche, Split Arrow, Venom Bloom, Flare Slash, Dawnbreaker Cut...) | The weapon's attribute |
| **Spell Arts** (Chain Lightning, Storm Rune, Ball Lightning, Starfall, Tempest...) | WIS; their healing too; their pull (Ball Lightning) and stuns (Storm Rune, Tempest) also with CHA |
| **Aura Arts** (Sanctuary Bell, Red Fox, Wickhaven Stand, Beacon) | CHA (strength of the effect) |
| **Construct Arts** (Bouncing Bomb, Ballista Turret, Chain Mines, Forge Titan) | INT |
| Ailments (Burn, Rend, Venom, Chill...) | Damage from the Art that applied them; effect from WIS |

Every Light Art is tagged **Weapon**, **Spell**, **Aura** or **Construct** in its tooltip.

### Primary and secondary attribute per class

| Class | Primary | Secondary | Why |
|---|---|---|---|
| **Knight** | **CHA** | STR | A leader on the field: taunts, holy ground, Resolve, enemies falter. The sword and shield need STR. |
| **Breaker** | **STR** | CON | Biggest hits; needs a deep HP pool (and Last Stand lives on it) |
| **Assassin** | **DEX** | INT | Speed and dodges; INT finds the weak point for huge crits |
| **Archer** | **DEX** | WIS | Bow damage and speed; WIS gives the eye for crits and powers Marks |
| **Mage** | **WIS** | CHA | Spells from WIS; CHA makes the storm obey: Ball Lightning's pull, Storm Rune's and Tempest's stuns (Coralie sings) |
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
| **Level up** | **3 free points per level** (297 by level 100) | Player allocates. **Pencilled until saved** at a lantern post, then permanent, like Mastery points. |
| **Class path nodes** | About +15 primary and +10 secondary per path | Built into each class path's Tier I–III |
| **Gear affixes** | +5 to +40 per affix | The main way to reach requirements and milestones late |
| **Meals** | +5 to +20, temporary | e.g. *Keeper Bun* +10 CON |

**Typical level 100 hero:** primary **~250**, secondary **~130**, CON **~80**, the rest **10–40**. Level curve, growth projections and milestone timing: [`progression.md`](progression.md).

**Before the First Path (Ch 5),** all attribute and Hearth points stay movable, so nothing spent before choosing a class can hurt it.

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
| Cooldown reduction (cap 60%) | Block (stops 60% of a hit) | Gem find |
| Crit chance / crit damage | Life steal / regen | Construct and pet power |
| Stun duration | Block chance | |
| Element damage (6 types) | **Resolve** (revives per battle) | Ailment chance / effect |

### Damage formula

```
Base damage (weapon + Light Art)
  + added flat damage
  × (1 + sum of all "increased" bonuses)     ← attributes, tree nodes, affixes, affinity, passives
  × each "more" multiplier, separately       ← Capstones, Lenses, dual-class title
  × crit (if it crits)
  × enemy weakness / resistance
```

The UI shows one **Power** number and DPS; a **Breakdown** panel shows the full math for theorycrafters.

---

## 3. The six classes

The **weapon** decides which class is active in battle. Lio carries the weapons of both his classes and switches between them with loadouts (§9). A loadout without a weapon of its class fights with the lantern (a weak basic attack, no Weapon Arts); after each path choice the next drop is a weapon of that class, and Hob always stocks one.

| Class | Weapon | Primary / secondary | Role | Element | Major race | Minor race | Mentor |
|---|---|---|---|---|---|---|---|
| **Knight** | Sword and shield | CHA / STR | **Tank**: taunts, Block, barriers, Resolve | Light | **Humans** | Dwarves | Wren (and Captain Rusk) |
| **Breaker** *(heavy hitter)* | Two-handed axe or maul | STR / CON | **Cleave and area**: huge swings that hit whole crowds; stronger when hurt | Frost | **Orcs** | Beastkin (bear-folk) | Thorga |
| **Assassin** | Twin daggers | DEX / INT | **Attack speed and damage**: fast hits, crits, bleeds, executes | Wild | **Beastkin** (fox- and wolf-folk) | Elves | Chief Ashfang |
| **Archer** | Bow | DEX / WIS | **Projectile effects and poison**: pierce, fan, ricochet, split; Venom | Star | **Elves** | Humans (Aurel longbows) | Captain Rusk, then Ithiel |
| **Mage** | Staff | WIS / CHA | **Area spells and healing**: arcane bolts, chain and falling lightning, a pulling orb; healing song | Arcane (its own) | **Merfolk** | Orcs (storm shamans) | Teacher Maris and Coralie |
| **Artificer** | Crossbow + contraptions | INT / DEX | **Burning and minions**: bombs, mines and Burn; a turret fights with Lio, and he drives a Titan himself | Ember | **Dwarves** | Merfolk (sea-glass and brass) | Kara |

Each race is the **major** race of one class and the **minor** race of another, so every race matters to exactly two classes.

### How each class looks in battle
Each class changes Lio's battle stance and attack animation, and his overworld sprite carries the weapon on his back. The scarf, the lantern and the rank outfit stay on every version. The main weapon is in his right hand (the bow in his left, drawn with the right) and the lantern hangs at his left hip, so the off hand is free for the shield, the second dagger or a two-handed grip; he takes the lantern in hand only for lantern skills and the weak no-weapon swing.

| Class | Battle look |
|---|---|
| Knight | Shield forward, charging in behind it; Block flashes gold; a thrown shield of light; a circle of holy ground and a dome of light |
| Breaker | Two-handed overhead swings, ground cracks with frost, the frost whirlwind, a rift of ice spikes |
| Assassin | Low stance, dashes through enemies, orange bleed slashes; red flames when the rush is on |
| Archer | Stands back, fires silver arrows, crits leave star sparkles; green venom clouds |
| Mage | Staff raised, violet bolts and sparks, lightning leaping between enemies, bolts falling out of the sky onto rune rings, a crackling orb dragging them in, a black sky full of lightning |
| Artificer | Bolts that burn as they fly, a turret that builds itself beside him, a bomb that glows hotter with every bounce, iron mines ticking on the ground, burning ground |

---

## 4. The Mastery tree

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

### Mastery points

| Source | Points |
|---|---|
| Hero level 2–100 | 1 per level (99), plus 3 **attribute** points per level (see §2) |
| Each Beacon lit | 2 (12) |
| Each of Aldric's 16 journal pages (hidden in the overworld, or a rare monster drop) | 1 (16) |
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
- **Legacy start.** Once a save has finished the story, a new save can start as **Legacy**: seen cutscenes can be skipped, and Lio gets **+10% XP per finished save** (up to +30%). No Mastery points, gear, gold or Trust carry over; the build starts from zero.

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
| Gem Sense | 2 | +5% gem find |
| **Left Foot Forward** (notable) | 1 | First hit of every battle always crits |
| **Grandma's Kitchen** (notable) | 1 | Meals last 50% longer; −50% "rustic" chance |
| **One More Step** (notable) | 1 | +1 Resolve per battle |

### Class path structure (50 points each)

| Tier | Needs (points in this path) | Points | Contains |
|---|---|---|---|
| **I** | 0 | 14 | Weapon stat nodes, +15 primary attribute, the class's first Art |
| **II** | 10 | 14 | +10 secondary attribute, 3 notables, the class's second Art |
| **III** | 25 | 17 | Bigger nodes, 3 notables, the class's third Art |
| **Capstone** | 40 | 5 | Choose **one of two** Capstones (5 ranks). The other is locked for this save. |

The Capstone choice means even the same two classes can play differently on another save.

**Full node-by-node layouts for all six classes:** [`class-paths.md`](class-paths.md).

### Every class at a glance

| Class | Arts (I / II / III) | Key notables | Capstone A | Capstone B |
|---|---|---|---|---|
| **Knight** (tank) | Chain of Dawn (rush, taunt) · Dawn Shield (bouncing taunt) · Sanctuary Bell (taunting holy ground) | *Guard Drill* (+Block), *Hold the Line* (Block heals 2% HP), *Bring It* (less damage per attacker) | **Bulwark**: −25% damage taken, blocks reflect damage; −15% attack speed | **Lantern Knight**: hits add Light damage, taunted enemies take more, Resolve revives with a blast of light |
| **Breaker** (cleave, area) | Glacier Cleave · Frost Quake (Frost, Chill) · Blizzard (spin) | *Sweeping Blows* (basic attacks hit all round), *Not Today* (survive a lethal hit once per battle), *Eye of the Storm* (Blizzard pulls enemies in) | **Unstoppable**: hits deal 80% more damage, stun and splash; attack-speed bonuses don't apply | **Last Stand**: below 50% HP, +60% Attack and +15% life steal; can't be healed above 50% |
| **Assassin** (speed, damage) | Fox Step (dash through) · Thousand Cuts · Red Fox (+40% attack speed) | *Frenzy* (hits stack attack speed), *Scent of Blood* (+Rend damage), *Pack Instinct* (+attack speed per pet) | **Bladedancer**: every dodge triggers a free crit counter | **Hunter**: Rend stacks to 10; enemies below 15% HP are executed |
| **Archer** (projectiles, poison) | Pinning Shot (Venom) · Split Arrow · Venom Bloom (venom cloud) | *Ricochet* (arrows bounce), *Split Shaft* (arrows split), *Silver Fletching* (crits Mark) | **Blightbow**: every arrow applies Venom; Venom stacks to 12 | **Windrunner**: +50% attack speed, arrows chain; −20% crit damage |
| **Mage** (projectiles, area) | Chain Lightning (leaps, Static) · Storm Rune (a rune circle that slows, then calls a bolt down; stuns) · Ball Lightning (pulls in, zaps, bursts) | *Conductor* (+damage to enemies with Static), *Overflow* (overhealing becomes a barrier), *Life Spark* (spells heal per enemy hit) | **Stormcaller**: Light Arts deal 100% more damage; combo hits 1–2 deal none, finishers give 2 Arcana | **Wellspring**: spell hits heal Lio and pets; overhealing bursts as Arcane damage |
| **Artificer** (burning, minions) | Bouncing Bomb (Burn, burning ground) · Ballista Turret · Chain Mines (a minefield) | *Riveted* (constructs +HP), *Firebrand Crew* (constructs' hits Burn), *Wildfire* (Burn spreads on death) | **Siegewright**: +2 construct limit, constructs +50% damage; Lio's own bolts −40% | **Forgemaster**: every hit Burns, +60% Burn damage, forging costs halved |

---

## 5. Class affinity: how race Trust shapes builds

Each class gets an **affinity bonus** from its two races. It scales with that race's Trust tier (the same scale as companion passives: Friendly 40%, Trusted 60%, Devoted 80%, Allied 100%). The minor race gives about half as much.

| Class | Major race: bonus at Allied | Minor race: bonus at Allied | **Affinity Art** (major race at Trusted) |
|---|---|---|---|
| **Knight** | Humans: +25% Defense, +1 Resolve | Dwarves: +15% Block | **Wickhaven Stand**: Lio leaps in, drags every enemy within 4 tiles to him; 3 s of total Block, then a light blast. *Taught by Wren.* |
| **Breaker** | Orcs: +30% two-handed damage, +10% life steal below 50% HP | Beastkin: +15% max HP | **Avalanche**: a rift of ice spikes tears 5 tiles ahead, Freezing everything on the line. *Taught by Thorga.* |
| **Assassin** | Beastkin: +15% Dodge, +30% Rend damage | Elves: +10% crit chance | **Pack Hunt**: three spirit foxes dash through, executing enemies under 15% HP. *Taught by Ashfang.* |
| **Archer** | Elves: +15% crit chance, +40% crit damage | Humans: +10% attack speed | **Starfall**: a rain of silver arrows; every crit spawns another arrow. *Taught by Ithiel.* |
| **Mage** | Merfolk: +25% skill damage, −15% cooldowns | Orcs: +20% Arcane damage | **Tempest**: the sky goes black and lightning hammers the whole field, a bolt on every enemy (3 Static, stunned); always double-casts. *Taught by Teacher Maris.* |
| **Artificer** | Dwarves: +30% construct damage, +1 construct limit | Merfolk: −15% construct cooldowns | **Forge Titan**: a small Forge Warden, a stove on two legs, falls out of the sky, and he drives it for 10 s. *Taught by Kara.* |

**Affinity Arts** are learned through a short mentor quest when the major race reaches **Trusted (60)**. They're the strongest Art each class gets.

### Timing (show, don't tell)
Races join at different points in the story, so each class has a different rhythm. That's intended and is part of why replays feel different.

| Class | Early help | Big payoff |
|---|---|---|
| Knight | Humans from Arc 1 | Steady all game |
| Breaker | Beastkin (Arc 2) | Orcs, Arc 4 |
| Assassin | Beastkin (Arc 2) | Elves join late as a bonus |
| Archer | Humans from Arc 1 | **Late bloomer:** Elves in Arc 8, then Starfall |
| Mage | Merfolk (Arc 3) | Orcs (Arc 4): their storm shamans add Arcane damage |
| Artificer | Merfolk (Arc 3) | Dwarves, Arc 5 |

Race gear naturally fits the classes too: Elf gear (+crit, +attack speed) for Archers, Orc gear (+Attack, low-HP life steal) for Breakers, Merfolk gear (+skill damage, −cooldowns) for Mages, and so on. Concord and Discord rules still apply (see [`races-gear-trust.md`](races-gear-trust.md)).

---

## 6. Dual-class titles

When **both** paths reach Capstone, Lio earns a **title** with an always-on bonus. Fifteen pairs, fifteen titles: a reason to replay.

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
| Assassin + Artificer | **Saboteur** | Every dodge drops a Bouncing Bomb |
| Archer + Mage | **Starweaver** | Arrows apply Static; Arcane spells apply Mark |
| Archer + Artificer | **Bolt Marshal** | Constructs use your crit chance and crit damage |
| Mage + Artificer | **Runesmith** | Constructs cast your last Light Art at 30% damage |

**Aldric** (Memory mode) is a fixed **Juggernaut**: Knight + Breaker, Bulwark + Unstoppable, plus his own *Carry It Alone* (+100% damage, +50% HP; Concord and pets disabled, and companions too until after the ending). It shows the player what a finished build looks like, and why he still lost.

### Hall of Keepers (across saves)
A local record of every finished save: class pair, title, Capstones, final Power. Collecting titles unlocks **cosmetics only** (class outfits, portrait frames, a title banner). **No power carries between saves.**

---

## 7. Light Arts

Lio has up to **4 Light Arts**, plus his basic attack. Each Art has a button next to the attack button: tap to cast at the target, or drag to aim ([`combat.md`](combat.md#1-controls-landscape-two-thumbs)). With VIP auto-attack on, he casts them off cooldown by himself.

| Slot | Unlocks at rank |
|---|---|
| 1 | Spark (Arc 2, Ch 5) |
| 2 | Flame (Arc 3) |
| 3 | Blaze (Arc 4) |
| 4 | Torch (Arc 5) |

- **Class Arts** (3 per class from the tree + 1 Affinity Art) need that class's weapon equipped.
- **Story Arts** work with any weapon and change shape to match it. They are gold in every rank, for this light was given to him:

| Story Art | Learned | Effect |
|---|---|---|
| **Flare Slash** | Ch 5 | The edge of a sun flares up along his blade, 2.5 tiles out, and its flames fly on (160%, heavy). From the bow, the staff or the crossbow a slice of it flies off by itself, 7 tiles, through everything. *Surged:* all the way round him, or three of them in a fan |
| **Dawnbreaker Cut** | Arc 4 (journal page, after the black knight duel) | He cuts upward, and the sun rises out of the ground before him, a bigger one behind it, and a bigger one still: 4.5 tiles, 260%, crushing. The move Lio answers Aldric with in Ch 27. *Surged:* a fourth sun, the biggest |
| **Beacon** | Arc 8 | The six Beacons answer him: their beams meet over his head, and six lights go round him for 8 s: +10% damage and regen. Then they fly home. *Surged:* 12 s |

Light Arts level up with **Art Pages** (monster drops, the Vigil, chests), max level 30.

What each Art looks like on screen (the hero's cast, the swings, novas, auras and summons): [`combat.md` §8](combat.md#8-art-and-animation-work-list), and all of them at play in the preview page's **Light Arts** tab.

---

## 8. Elements, reactions, Lenses

### Six elements (one per Beacon)
| Element | Race | Color | Ailment |
|---|---|---|---|
| **Light** | Humans | Gold | **Dazzle**: enemy misses more, takes +10% Light damage |
| **Wild** | Beastkin | Hearth orange | **Rend**: bleed, stacks to 5 |
| **Tide** | Merfolk | Sea teal | **Soak**: slowed 20%, sets up reactions |
| **Frost** | Orcs | Ice blue | **Chill → Freeze** at 5 stacks |
| **Ember** | Dwarves | Ember red | **Burn**: stacks to 10 |
| **Star** | Elves | Silver | **Mark**: next crit +100% crit damage |

**Arcane** is the Mage's own element: it belongs to no Beacon and no race (Tide stays the Merfolk's). Violet; its
ailment is **Static**: stacks to 5 and fades 5 s after the last stack; at 5 the enemy is **Charged**, and the next
Static hit **Overloads** it (the Mage's reaction, below). Element damage and Element Glass stay the six of the Beacons.

**Venom** is the one ailment with no element. The Archer brings it (Pinning Shot, Venom Bloom, *Tipped Arrows*, *Blightbow*), and a few items do. It is poison green on the enemy (bubbles and drips).

| Ailment | Color | Effect |
|---|---|---|
| **Venom** | Poison green | Poison damage over time, stacks to 8 (each stack adds damage, every stack refreshes on a new one); a Venomed enemy **heals 50% less**. Weaknesses and resistances don't touch it, and Element Glass doesn't convert it. |

### Reactions
| Reaction | Trigger | Effect |
|---|---|---|
| **Crack** | Ember hits a Frozen enemy | +150% hit damage, consumes Freeze |
| **Icebreak** | Tide hits a Frozen enemy | +120% hit damage, ice shards hit everything within 1 tile for 50%, consumes Freeze |
| **Overload** | A Static hit on a Charged enemy (5 Static) | +120% hit damage, lightning arcs to every enemy within 2 tiles for 50%, stun 0.5 s, Static back to 0 (the Mage's own) |
| **Judgement** | A Knight finisher or Dawn Burst hits a Dazzled enemy | A pillar of light: +80% damage, stun 1 s, consumes Dazzle |
| **Crash** | A Breaker knockback drives an enemy into another enemy or a wall | Both take 60% of the hit again and are stunned 0.5 s |
| **Bloodlet** | An Assassin finisher or Pounce hits an enemy with 5 Rend | All its Rend bursts at once, +50% |
| **Starburst** | Starshot or Comet Draw hits a Marked enemy | +60% damage, consumes Mark; 3 starlight shards split off (60% each) |
| **Overheat** | An Artificer finisher or Firebrand Bolt hits an enemy with 8+ Burn | It explodes (200% within 3 tiles); half its Burn jumps to everything caught |
| **Floe** | Frost hits a Soaked enemy | Freezes at 2 Chill stacks instead of 5 |
| **Conduct** | Arcane hits a Soaked enemy | Lightning runs through the water: every Soaked enemy within 3 tiles takes 40% of the hit and 1 Static |
| **Steam** | Ember + Soak | Area cloud that Dazzles |
| **Hunt** | Wild hits a Marked enemy | Rend can crit |
| **Prism** | 3+ elements on one enemy within 5 s | +25% damage taken for 5 s |
| **Blight** | Ember hits an enemy with 5+ Venom | The venom catches fire: all its remaining damage at once, to that enemy and every enemy within 1 tile |

Each class has one reaction of its own (Judgement, Crash, Bloodlet, Starburst, Overload, Overheat: [`class-paths.md`](class-paths.md)), set up by its combo, charge and Step. Dual-class builds are how most players reach the cross-element ones: a Breaker/Artificer gets Crack; an Assassin/Archer gets Hunt; an Archer/Artificer gets Blight. Soak and Tide come from Merfolk gear and Element Glass: a Mage carrying them gets Conduct, a Breaker gets Floe and Icebreak.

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

### Pets
Pets are a side system outside the story: eggs drop from defeated monsters, hatch into random pets with rarity-rolled stats, and up to 3 fight beside Lio. **Wisps** (light spirits) are one pet family. WIS adds +1% pet damage per point. Full system: [`pets.md`](pets.md).

---

## 9. Gear for builds

Race gear rules stay as in [`races-gear-trust.md`](races-gear-trust.md); every item detail is in [`items.md`](items.md). Builds add:

- **Weapon types per class:** sword + shield, two-handed axe/maul, twin daggers, bow, staff, crossbow. Every race makes every weapon type (an Elf bow, an Orc bow, a Dwarf bow...), each with its race bonus and drawback.
- **Affixes:** Common 0 · Uncommon 1 · Rare 2 · Epic 3 · Legendary 4 · Mythic 4 + a Mythic-only affix. Pool includes class-tagged affixes (+bow damage, +construct limit, +Block...).
- **Item level:** every piece has the level of the monster that dropped it, and its stats scale with that level.
- **Forging and enchanting** (Hob's smithy from Ch 1–2; Kara's forge past +10 from Ch 14): forge +1 to +15 for base stats (each attempt can fail and reset to +0), set gems for special effects (removing one costs gold and can break it). Talismans bought with diamonds protect both. See [`items.md`](items.md#10-forging-and-enchanting).
- **"Equip best"** follows the active loadout's class.

### Loadouts
Each save has **two class loadouts** (one per path: weapon, gear, Arts, Lenses, pets) and one of them is the **Vigil loadout**, which fights the idle Vigil in the background and offline. A common pattern: explore with one class, let the other farm the Vigil.

### Uniques (Storied items)
Named items with a fixed, build-changing effect (e.g. *Ithiel's Quill-Bow*: Venom Bloom fires twice). The full list, plus slots, weapon types, armor weights, rarity, affixes, drop sources and upgrading: [`items.md`](items.md).

---

## 10. Example builds (one save each)

| Save | First path → Second path | Capstones | Title | Plays like |
|---|---|---|---|---|
| **The Paladin** | Knight → Mage | Bulwark + Wellspring | Paladin | Taunts everything, then out-heals it: every spell that lands heals him. Safe, good first run. |
| **The Stalker** | Assassin → Archer | Hunter + Blightbow | Stalker | Bleeds, venom and Marks; enemies melt. Fragile until the elves join. |
| **The Juggernaut** | Breaker → Knight | Unstoppable + Bulwark | Juggernaut | Aldric's build: slow, unkillable, giant hits. |
| **The Runesmith** | Artificer → Mage | Siegewright + Stormcaller | Runesmith | A small army of constructs casting spells. Lio barely swings. |
| **The Reaver** | Breaker → Assassin | Last Stand + Bladedancer | Reaver | Lives on low HP, dodges, counters. High risk. |
| **The Starweaver** | Mage → Archer | Stormcaller + Windrunner | Starweaver | Chaining arrows and lightning trading Static and Mark; reaction engine. |

**Balance targets**
- Every **single class** must be able to finish the story on its own (the second path only opens in Arc 4).
- Every **pair** should clear all story content. Some pairs are easier than others; none should be required.
- Capstones: **+40–60% in their niche**, weaker outside it.

---

## 11. UX for casual players

| Feature | What it does |
|---|---|
| **Path preview** | Before choosing a path: a short battle demo of that class and Flick's one-line pitch (*"Bow. Stand at the back. Very sensible. Very boring. I love it."*). |
| **Flick's Picks** | Per class, a suggested route through the path. One tap pencils it in. |
| **Pencil, then ink** | Points stay movable until the next lantern-post save. |
| **Training Yard** | Test pencilled points against any defeated boss. |
| **Build card** | One screen: classes, title, Power, DPS, Toughness, elements, best use. |
| **Visible builds** | Weapon, stance, element colors, constructs and pets all show in battle. |

### UI sketch

```
┌──────────────────────────────────┐
│  MASTERY TREE        Points: 3 ✎   │  ✎ = pencilled
│  Path 1: ARCHER  ████████░░ 38/50│
│  Path 2: MAGE    ███░░░░░░░ 14/50│
│  Hearth          ██████░░░░ 18/27│
├──────────────────────────────────┤
│   [ Silver Fletching ✓ ]         │
│        │                         │
│   [ Keen Eye 3/5 ✎ ]──[ Never ]  │
│        │                         │
│   [ CAPSTONE: Blightbow | Wind ] │
├──────────────────────────────────┤
│ Elf Trust: Trusted → Starfall    │
│ Split Arrow ready to learn (Ithiel)   │
│ [Training Yard] [Flick's Picks]  │
└──────────────────────────────────┘
```

---

## 12. Unlock order

| Arc | Build features |
|---|---|
| 1 | Attributes, Hearth tree, Training, gear, the Vigil (Ch 3) |
| 2 | **First Path** (Ch 5), Light Arts, cooking |
| 3 | Lenses, Art slot 2 |
| 4 | **Second Path** (Ch 12, Rekindle), Art slot 3 |
| 5 | Kara's forge (forging past +10), Art slot 4 |
| 6 | Aldric's fixed Juggernaut build (Memory mode) |
| 7–8 | Elf affinity (Archer and Assassin payoff), Beacon Art |
| 9 + post-game | Dual-class titles completed, Hall of Keepers, Night+ |

---

## 13. Monetization rules for builds

Real money buys only **diamond packs** and **VIP** (VIP Lifetime, one-time: offline cap 8 h → 16 h and the auto-attack button; VIP Monthly, subscription: the same plus daily diamonds). Diamonds buy **Radiant gear** and **talismans** in game ([`economy.md`](economy.md)). Gear and cosmetics are never sold for money.

| Diamonds can help a build with | Never sold, for money or diamonds |
|---|---|
| **Radiant gear**: chosen affixes, a chosen race, 3 sockets and a build-shaping Radiant effect (1–3 items per class, plus any-class and pet pieces) | Mastery points, attribute points, classes, Capstones, Affinity Arts, Lenses, Art Pages |
| | Save slots (5, all free), Trust, gold, XP |

**Across saves:** the diamond wallet is shared by all saves; Radiant gear stays in the save that bought it.

---

## Decisions
- **Legacy start: yes** (see *No respec, but no accidents*). It speeds up replays without giving tree power.
- **5 save slots** stay. Six classes make 15 two-class pairs, and five slots is plenty for a player trying several; old saves can be deleted. Slots are never sold.
- **All six classes at launch.** Sets, Storied items, Radiant gear and the story's race affinities are all built for six; cutting two would leave holes in every table.
