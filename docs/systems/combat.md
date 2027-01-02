# Combat: Real-Time, Player-Controlled

> Status: draft v0.3 (combos, charge and Step for all six classes; hit feel tiers; class reactions). Numbers are placeholders for the balance pass.
> Related: [`overworld.md`](overworld.md) (the map, nests, the Vigil), [`hero-builds.md`](hero-builds.md) (classes, Light Arts, elements), [`consumables-and-quest-items.md`](consumables-and-quest-items.md) (belt potions), [`pets.md`](pets.md), [`economy.md`](economy.md#vip-two-kinds) (VIP), [`drops.md`](drops.md).

## Decisions

| Topic | Decision |
|---|---|
| **Who fights** | **The player.** They move Lio, attack and cast his Light Arts. The build (gear, stats, Mastery tree, Arts, pets) decides how strong each hit is; the player decides where Lio stands and when he strikes. |
| **Where** | **On the map**, where the monsters are. There is no separate battle screen and no transition: the fight happens in the overworld, around the nest. |
| **Monsters** | Live in **nests**. Walking into a nest's **trigger zone** makes them rise out of it and attack (§4). |
| **Running away** | **Leash and reset**: monsters chase Lio to the edge of the nest's area, then go back, heal and sink into the nest. The player can always escape (§4). |
| **Controls** | **Two thumbs**: floating joystick on the left, a big attack button on the right with the four Light Art buttons and the Step button around it, a potion button (§1). |
| **Depth** | Every class shares three verbs: a **3-hit combo** with a finisher, a **charged attack** (hold), and a **Step** with a Perfect Step. A **class gauge** fills from playing them well and Surges the next Art; each class has its own **reaction** to set up. Hits land in **tiers** (light, heavy, crushing) with hit-stop, knockback and shake (§2). |
| **Auto-attack** | A button for **VIP Monthly and VIP Lifetime** owners: Lio attacks the nearest enemy and casts his Arts off cooldown by himself; **the player still moves him** (§3). It is never stronger than playing by hand. |
| **The Vigil** | **Unchanged.** The idle wave ladder still fights by itself in the background and while the app is closed; it is a simulation, not the map (§7). |
| **A "battle"** | One nest or lair fight: from the moment the trigger zone wakes the nest until it is cleansed, Lio falls or the nest resets. Everything that says "per battle" (belt potions, *Not Today*, Resolve) counts this. |

**Why:** the overworld already puts the story on the map; fighting there with your own hands makes the nests, the cleansing and every class feel physical. The build stays the long game (it decides the numbers), and VIP's auto button is comfort, not power.

---

## 1. Controls (landscape, two thumbs)

The game is played with the phone on its side (since 2026-12-26; before, it stood upright). The arenas lie on their side, too: 400 px across and 304 deep, with what stands round them beside that.

```
┌────────────────────────────────────────────────────────────────────┐
│ ♥ ███████████░░  Lv 23  ✦        Wave 2/3               [AUTO] (☰) │  ← Lio's HP · level · Resolve ready · nest wave counter · auto (VIP) · menu
│ ◆◆◇  Arcana   [Burn][Haste]  ═══ THE MARSHMOTHER ═══               │  ← class gauge (§2) · buffs · **the boss's name and bar, on top** (lairs only; the user, 2027-01-02)
│                                                                    │
│                            FIELD VIEW                              │
│              (the camera follows Lio, or shows the                 │
│                   whole arena where it fits)              (Art2)   │
│                                                     (Art1)  (Art3) │
│                                                                    │
│   ( ◯ )                                             (»)  ( ⚔ )     │  ← joystick · STEP · ATTACK
│                                                    [🧪3]  (Art4)   │  ← potion
└────────────────────────────────────────────────────────────────────┘
```

When a nest wakes, the menu buttons (Bag, Build, Map, Quests) make way for the combat buttons; those leave again a moment after the fight ends. Exploring uses the overworld controls ([`overworld.md`](overworld.md#2-controls-landscape)).

| Control | How |
|---|---|
| **Move** | Floating **joystick**: appears where the left thumb lands. Lio runs (there is no walk in a fight). Tap-to-move is off while a nest is awake, so a stray tap never walks him into a wave. |
| **Attack** | **Tap** for the next hit of the **combo**: up to 3 hits, the third is the class's **finisher** (§2). Keep tapping to keep chaining. **Hold** for a **charged attack**: release to fire it. |
| **Attack while moving** | Combo hits 1 and 2 while moving play the **run attack**: Lio keeps going at **70%** speed, same damage. The finisher and the charged release always plant his feet. Charging, he walks at 40%. |
| **Step** | A quick move of **2.5 tiles** the way the joystick points (away from the target if it's centred), untouchable for most of it. **2 charges**, each back in 1.5 s. It cancels an attack's or a charge's recovery. Step just before a hit lands for a **Perfect Step** (§2). |
| **Aim** | **Soft lock**: Lio turns to the nearest enemy in front of him within his weapon's range; it gets a thin ring under its feet. **Tap an enemy** to lock onto it instead (a bright ring); tap empty ground or let it die to unlock. |
| **Light Arts** | Tap an **Art button** to cast at the locked or nearest target. **Drag** from the button to aim it by hand (a line, cone or circle shows where it lands) and release to cast. A clock-wipe shows the cooldown; a greyed button means no target in range. |
| **Potion** | Tap to drink the first **belt potion**. The belt's rules still drink by themselves (§5). |
| **Auto** | VIP only (§3). Without VIP the button shows a small lock; tapping it opens the VIP sheet once, never by itself. |
| **Left-handed** | Settings swap the sides: joystick right, attack and Arts left. |
| **Pause** | The corner menu pauses the fight (the game is offline and single-player, so pausing is always allowed). |

**Feel.** Every hit lands with a **tier** (§2, *Hit feel*): light hits flash and nudge, heavy hits freeze the frame and knock back, crushing hits shake the screen. Damage numbers pop (white, gold for crits, the element's colour for element damage). After Lio is hit he flashes and can't be hit again for **0.5 s**.

---

## 2. How each class fights

### Combo, charge and Step: the same three verbs for every class

**Why:** one repeated attack plus Arts on cooldown left nothing to master. Three verbs that every class shares, each with its own look and payoff per class, give the player timing to learn: when to finish the combo, when to commit to a charge, when to Step. The build still decides the numbers.

| Verb | How it works | Why it matters |
|---|---|---|
| **Combo** | Tap attack for up to **3 hits**; tap again within **0.45 s** of a hit for the next, or it resets. Hits 1–2 are quick (×1.0). Hit 3 is the **finisher**: heavy, and it **picks itself** where that helps (the Knight's Shield Bash becomes the Dawn Wheel, a full-circle cut, when 3+ enemies are in reach). He **keeps moving at 70% speed** while attacking (the run-attack frames): nothing roots him. | The finisher is the class's signature beat, and it feeds the class gauge. |
| **Charge** | **Hold** attack (a tap is anything under 0.15 s). **Half** at 0.25 s (×1.5, heavy), **full** at 0.6 s (the weapon flashes; ×2.4, crushing, the class's full-charge move). He moves at 50% while charging. Step cancels it. | A short commitment, not a stand-still. |
| **Step** | The Step button (§1): about 2 tiles in 0.22 s, untouchable for 0.2 s, 2 charges (the Assassin 3), back in 1.5 s. It **cancels anything**, and the **combo carries on** through it (0.4 s). **Every Step also attacks**, in its own way: the Knight's shield clips, the Breaker's shoulder knocks aside, the Assassin's shadow puff cuts, the Archer turns to the nearest enemy, flips away from it and looses an arrow over the leap, the Mage leaves a rune that zaps and slows, the Artificer drops a mine. | Dodging is attacking; there is never a reason to stand still. |
| **Perfect Step** | Step within **0.15 s** before an enemy hit would land: time slows to 30% for 0.4 s, +1 gauge, and the **next tap is the counter**: the finisher at once, and it crits (the Mage and Archer get their full charge at once; the Breaker's Brace swings a free Heavy chop by itself; the Assassin's Ghost puts him behind the attacker; the Artificer's Countermeasure blows his mine). | The reward for reading a telegraph late and right, with no extra input. |
| **Position** | Each class gets more for **where** it hits from: the Knight crits on Dazzled enemies, the Breaker's Crash always crits (knock them into walls and each other), the Assassin crits from behind, the Archer's piercing shots crit every enemy after the first, the Mage freezes Soaked enemies faster, the Artificer's mines and fire lines punish chasers. | Positioning is the skill, not button timing. |
| **Weaving** | An Art can be cast in the recovery of any attack or Step: it cancels it. No Art roots him for more than 0.3 s. | Combo, Step, Art, combo again is the rhythm. |
| **Class gauge** | Three pips from finishers, full charges and Perfect Steps; at three, the **next Art is Surged** (a visible twist on it, not just bigger numbers; a 0.1 s flash) and spends them. | Playing the basics well makes the Arts bigger. |

**Arts.** Every class has four (I, II, III and the **Affinity Art**), listed with their Surged twists in each class's *Arts* table ([`class-paths.md`](class-paths.md)). They are built to be seen: things that stay on the field (ice pillars, a bell, mines, turrets, whirlpools), chains and pulls, delayed hits that land all at once, and Arts that react to each other (a Lance into a Maelstrom makes a waterspout, a Frost Comet on it freezes it into a ring). Kills reset or extend some of them (Fox Step resets, Red Fox lasts longer, Pack Hunt sends another fox). An **Affinity Art** gets the **Art moment**: 0.25 s where the field dims, he is outlined in his class colour, the name slides in, and his mentor's spirit plays over the fight. Recasts are optional (Dawn Shield comes home by itself after 2 s); everything else is automatic.

The **Dodge** stat (a chance to avoid a hit outright) stays as it is; Step is the button, Dodge the passive. Effects that say "on dodge" (*Bladedancer*) also trigger on a Perfect Step.

**Animation:** the verbs reuse each stance's drawn actions, so no new body frames are needed. Combo hits 1–2 play the attack from its frame index 1 at 60 ms a frame; the finisher plays the full attack at 80 ms with the finisher's effects over it; the charge holds the cast's gather (frame indices 0–3, looping 2–3) and releases on index 4; Step hides or blurs him under the class's Step effect.

### Hit feel

Every hit has a **tier**. The numbers are starting points for the feel pass; rank power's hit-stop and shake (below) add on top.

| Tier | Used for | On the enemy | Hit-stop | Screen | Damage number |
|---|---|---|---|---|---|
| **Light** | Combo hits 1–2, damage over time, small Art ticks | White flash 1 frame, pushed 2 px | — | — | Normal |
| **Heavy** | Finishers, half charge, most Art hits | White flash 2 frames, knocked back **1 tile** | **60 ms** | Shake 2 px, 120 ms | ×1.2 |
| **Crushing** | Full charge, reactions (the six class reactions, Crack, Blight, Floe's Freeze), Surged Arts | White flash 2 frames, knocked back **1.5 tiles**, a burst of debris in its element | **100 ms** | Shake 4 px, 200 ms; one frame of the element's colour over the screen | ×1.4, bounces |
| **Last hit** | The last enemy of a wave or a boss | — | Time slows to 30% for 0.3 s | Zoom in 5% and back | — |

Settings have **Screen shake** (full, half, off) and **Flashes** (on, soft) for comfort; hit-stop always stays, it is how the hit is read.

### Each class's basic attack

The weapon still decides the active class ([`hero-builds.md`](hero-builds.md#3-the-six-classes)), and each class's stance is the one drawn in its sheets ([`main-cast.md`](../characters/main-cast.md)). The **hit frame** is the frame of the 8-frame attack where the damage lands (counted from 1); it is the moment to sync the sound and the hit-stop.

| Class | Weapon | Basic attack (each combo hit plays it; the finisher is below) | Reach | Hit frame |
|---|---|---|---|---|
| **Knight** | Sword and shield | A wide slash in front of him (a 150° arc) | 1.5 tiles | 5 |
| **Breaker** | Axe or maul | An overhead chop into the ground, then a wide level sweep; ice breaks out along both | Chop 1.7 tiles (90°), sweep 1.9 tiles (200°) | 4 |
| **Assassin** | Twin daggers | Two quick cuts, one per hand, round and low from either side, then a dash right through them with both blades out | 1.4 tiles (120°) | 3 |
| **Archer** | Bow | An **arrow** (projectile) that flies until it hits | 7 tiles | 5 (released) |
| **Mage** | Staff | The **Arcane** combo: an arcane bolt, a fan of sparks, then the Rune Burst finisher bursting out of the floor under the target ([`class-paths.md`](class-paths.md#mage)) | 7 tiles | 5 (released) |
| **Artificer** | Crossbow | A **bolt** (projectile), faster than an arrow | 6 tiles | 4 (released) |
| *No class weapon* | The lantern | A weak swing (no Weapon Arts) | 1 tile | — |

- **Projectiles are real**: they travel, can miss an enemy that moves, and stop at walls. They are fast enough that a standing target is always hit.
- **Melee hits everything in the arc** on the hit frame; a target that leaves the arc before it is missed.
- **Attack speed** shortens the whole 8-frame attack (the frames play faster), so a faster build visibly swings faster.

**Combos, charges, Steps and gauges per class.** The full tables are in each class's *Basics* ([`class-paths.md`](class-paths.md)); in short:

| Class | Combo (finisher) | Full charge | Step · Perfect Step | Gauge | Reaction |
|---|---|---|---|---|---|
| **Knight** | Slash, Backslash, **Shield Bash** (stun, Dazzle) or **Dawn Wheel** on a crowd | **Dawn Burst**: he brings the lit sword down and a crescent wave of light runs 5 tiles over the ground, through all it meets (no lunge), Dazzle and taunt | Guard Step (shield clip) · **Parry** (attacker staggered) | Vow | **Judgement**: a pillar of light on a Dazzled enemy |
| **Breaker** | Chop, Sweep, **Shoulder Charge** (a 2-tile dash that carries them into walls) | **Glacier Breaker**: leap and land, ring of ice, Freezes the Chilled | Shoulder Check (knocks aside) · **Brace** (free Heavy chop) | Rime | **Crash**: knocked into another enemy or a wall; always crits |
| **Assassin** | Cut, Cut, **Fang Dash** (through to their back, 2 Rend) | **Pounce**: 3 tiles through the line | Shadow Step (the puff cuts; 3 charges) · **Ghost** (he's behind the attacker) | Frenzy | **Bloodlet**: 5 Rend burst at once |
| **Archer** | Arrow, Arrow, **Starshot** (pierces, Marks); full power on the run | **Comet Draw**: starlight across the screen | Backflip (an arrow mid-air) · **Hawk Eye** (instant Comet Draw) | Focus | **Starburst**: pop a Mark, shards split off |
| **Mage** | Arcane bolt, Spark Fan (Static), **Rune Burst** | **Lightning Lance**: lightning through 14 tiles, 2 Static | Blink (a rune that zaps) · **Primed** (instant Lightning Lance) | Arcana | **Overload**: a Static hit on a Charged enemy (5 Static) |
| **Artificer** | Bolt, Bolt, **Scatter Charge** (2 Burn) | **Firebrand Bolt**: through 8 tiles, leaves a line of fire | Smoke Hop (drops a mine) · **Countermeasure** (the mine blows at once) | Heat | **Overheat**: 8+ Burn explodes and spreads |

Only the **Assassin** and the **Breaker** dash in their combos; the other four keep their feet and move freely while they swing ([`combo-brainstorm.md`](combo-brainstorm.md) §0 has the reasoning and what was left out).

The Mage was the pilot; the other five follow its shape and numbers. Melee finishers and full charges plant his feet in reach; ranged ones fire from the weapon's spawn point.

### Rank power: every rank hits harder, and looks it

Lio's **rank** (Wick → Keeper, [`progression.md`](progression.md)) is the story's measure of how bright his light has grown, so his attacks carry it. The class's own attack stays the same (the sword's arc, the axe's frost crack, the arrow); each rank wraps it in its own light, the colours of its outfit and aura ([`main-cast.md`](../characters/main-cast.md)), and every rank adds something to the one before:

| Rank | On the swing or the shot | On the projectile | On the hit | Hit-stop · shake · numbers |
|---|---|---|---|---|
| Wick | The plain attack | — | The impact alone | 0 ms · 0 · ×1 |
| Spark | A faint warm edge, hearth-orange sparks | A short warm streak | A few sparks | 20 ms · 0 · ×1 |
| Flame | A warm glow round the arc, more sparks | A glowing head, a longer streak | A ring of warm light | 30 ms · 1 px · ×1.05 |
| Blaze | An orange glow, embers rising | A wide ember trail | A flash, the ring, embers rising | 40 ms · 1 px · ×1.1 |
| Torch | A double glow, flame tongues licking up | A trail of fire | A crown of flame round the ring | 50 ms · 2 px · ×1.15 |
| *Flickering* | Violet light and ember shards that flicker on and off | A violet trail that keeps cutting out, sparking lightning | Violet lightning forking out, ember shards | 50 ms · 2 px · ×1.15 |
| Beacon | Gold light, the arc's core burns white, rays | A gold trail between two rays of light | Rays and light pillars rising | 60 ms · 2 px · ×1.2 |
| Keeper | White light with motes in all six Beacon colours | A white trail shedding six-colour sparkles | A six-point star in the six colours, rays, pillars | 70 ms · 3 px · ×1.25 |

Flickering is not weaker, it is *unstable*: the same strength as Torch, but the light keeps failing, like his aura. **Hit-stop** (the frames freeze for a moment on the hit frame), **screen shake** and the **damage-number size** grow with rank too; the numbers above are starting points for the feel pass. The rank's look is cosmetic: the damage itself comes from the build.

Art: his strikes are effects of their own (`fx/vfx.json`, drawn in `art/src/pixelfx`), and his rank says how strong their light is and in which tone. It is never baked into his sheets, so any weapon goes with any rank. **The Knight** (redrawn on 2026-12-28, as all of them): (`fx/vfx.json`: `dawn-cut`, `dawn-cut-back`, `shield-burst`, `dawn-wheel`, `dawn-cleave`, `dawn-wave`), and his rank says how strong their light is and in which tone (`RANK_LIGHT` in `page/js/core.js`: plain steel at Wick, full gold at Torch, a violet that keeps failing at Flickering, white at Keeper). **The Breaker** (the same day): `frost-chop`, `frost-sweep`, `frost-ram`, `frost-cleave`, `glacier-breaker`, `frost-hit`. Ice stays blue at every rank, only its shine grows (`ICE_TONE`). **The Assassin** (the same day): `fang-cut`, `fang-cut-back`, `fang-wings`, `fang-x`, `fang-bite`, `fang-maul`, and what he leaves behind (`shade-*`). His fire is red from Wick on, violet at Flickering and gold at Keeper, down to its darkest pixel (`FIRE_TONE`, `FIRE_LIFT`); his shadows stay shadows. **The Archer** (the same day): `sky-loose`, `sky-low`, `sky-star`, `sky-comet`, his arrows' own light with the stars they leave on their way (drawn by the page: `starShot` in `page/js/combat-stars.js`), `sky-hit`, `sky-pierce`, `sky-crash`. Starlight is blue-white at every rank and only gets brighter; it is violet at Flickering and gold at Keeper, and venom stays venom. **The Mage** (the same day): `volt-loose`, `volt-fan`, `volt-stamp`, `volt-cast`, and the bolts themselves, which no two times take the same way (drawn by the page: `page/js/combat-volt.js`), `volt-spark`, `volt-hit`, `volt-pierce`, `volt-crash`, `volt-rise`. Violet at every rank and only brighter with it, gold at Keeper. **The Artificer** (the same day): `forge-loose`, `forge-low`, `forge-scatter`, `forge-cast`, his bolts with the fire behind them (drawn by the page: `page/js/combat-forge.js`), `forge-hit`, `forge-spark`, `forge-pierce`, `forge-burst`; fire is orange before he has any light, and smoke is smoke at every rank. **Without a class** (the plain sword): `plain-cut`, `plain-whirl`, `plain-chop` are bare steel and earth at every rank; only the light that comes to the sword he holds up (`plain-gather`, `plain-ready`, `plain-spill`) is his.

---

## 3. Auto-attack (VIP)

| | |
|---|---|
| **Who** | **VIP Monthly** (while subscribed) and **VIP Lifetime** (one-time) owners, on every save and device of the Apple ID ([`economy.md`](economy.md#vip-two-kinds)). |
| **The button** | **AUTO**, under the attack button. A toggle, remembered per save. While on, it glows and slowly turns. |
| **What it does** | Lio **attacks the nearest enemy in range** (the full combo, finisher included) and **casts each Light Art as soon as it is off cooldown** and has a target (auras when enemies are close, constructs when a fight is on). He faces his targets by himself. It **never charges and never Steps**, so it fills the class gauge only from finishers. |
| **What it doesn't do** | **Move.** The player still steers Lio: walking into the zone, dodging telegraphs, kiting. If no enemy is in range, he simply holds. It never drinks potions beyond the belt's own rules, and it does nothing outside fights. |
| **Taking over** | Pressing attack or an Art while auto is on does that action now; auto carries on after it. |
| **Power** | Exactly the same damage, cooldowns and drops as playing by hand. A skilled player who times Arts well does better than auto. |
| **Cutscenes, story duels** | Auto pauses during scripted moments and resumes after. |

---

## 4. Nests and trigger zones

A **nest** is a pool of darkness on the map ([`overworld.md`](overworld.md#4-shadows-and-battles-on-the-map)). Its shadows sleep inside it: only a few violet wisps drift over the pool.

```
          · · · · · · · · · ·
       ·                      ·       ← leash ring (7 tiles): shown only in a fight
     ·      ╭ ─ ─ ─ ─ ─ ─╮      ·
    ·      │   trigger    │      ·    ← trigger zone (4 tiles): a faint dark ring
    ·      │    ( ●●● )   │      ·       on the ground, darker as Lio gets close
     ·      ╰ ─ ─ ─ ─ ─ ─╯      ·        ( ●●● ) = the nest's pool
       ·                      ·
          · · · · · · · · · ·
```

| Step | What happens |
|---|---|
| **Preview** | Long-press the nest from outside: enemy count, elements (weak / resists), **recommended power**. Too weak? Flick suggests the Vigil, a meal, the other loadout or a Trust quest. |
| **Wake** | Lio steps into the **trigger zone** (about **4 tiles** round the pool). The pool boils for **0.6 s**, then **wave 1 rises out of it** around the rim and attacks at once. The combat buttons slide in. |
| **Waves** | **3 waves of 3–5 shadows**; the last wave has one **elite** ([`drops.md`](drops.md)). The next wave rises when the current one is down to **one** enemy, or after **15 s**. The wave counter shows *Wave 2/3*. |
| **Leash** | Monsters chase Lio anywhere inside the **leash ring** (about **7 tiles** round the pool) and stop at its edge. If Lio stays outside it for **5 s**, the survivors walk back, heal to full and sink into the pool; the nest **resets** to wave 1 and sleeps again. Anything already killed keeps its drops and XP. |
| **Cleanse** | The last enemy falls: the pool turns to grass or stone, the nest's lantern post lights, the area brightens for good, and the nest's chest appears ([`overworld.md`](overworld.md#4-shadows-and-battles-on-the-map)). |
| **Defeat** | Lio's HP hits 0. **Resolve** revives him if he has it ([`races-gear-trust.md`](races-gear-trust.md)). Otherwise the screen fades and he wakes at the **last lantern post** at full HP; the nest resets. Nothing is lost: no gold, no gear, no XP. |

- **Zones never overlap.** Waking one nest never pulls another; a route's nests sit far enough apart.
- **Stray shadows** (at night on lit routes) have no nest: they wander and attack when Lio comes within **3 tiles**; their leash is **6 tiles** from where they woke.
- **Boss lairs** are closed places (a marked door or clearing). Entering wakes the boss; the room is the zone. Walking out through the entrance is the leash: the boss heals and the lair resets. After the first clear a boss can be re-fought once per in-game day ([`overworld.md`](overworld.md#4-shadows-and-battles-on-the-map)).
- **Story fights** (scripted duels, the first nest tutorial) follow the same controls; the script may lock the exits.

### First fight (tutorial, Ch 1)

Flick teaches one thing at a time, on the first nest outside Wickhaven: *"See the ring? Step in and they wake up. Hit the big button. …No, the big one."* Then the joystick (*"Walk out of the red. Red is bad. That's the whole lesson."*), then the leash (*"Too many? Run past the dots. They'll sulk back home."*). Light Arts are taught when Spark unlocks (Ch 5).

Before the nest, a **training dummy** stands in Wickhaven's square (a straw sack on a post with a target painted on its chest; [`art/sprites/props/training-dummy.png`](../../art/sprites/props/training-dummy.png)). Flick has the player hit it first: it flashes, rocks over on its springy post away from the blow, sheds straw and pops a damage number, and it never fights back. It stays there for trying out a new weapon or Art. The preview page's Characters tab shows every class hitting it.

---

## 5. Monsters in real time

Every shadow has one **archetype**. The region's look ([`villains-and-bosses.md`](../characters/villains-and-bosses.md#1-shadow-design-language)) sits on top.

| Archetype | Moves | Attacks | Telegraph |
|---|---|---|---|
| **Rusher** | Runs straight at Lio | A quick melee hit | Short wind-up: the ember eyes flare (**0.4 s**) |
| **Brute** | Slow | A heavy slam that hits a circle in front of it | A **red circle** on the ground (**0.9 s**) |
| **Shooter** | Keeps 4–5 tiles away, backs off if Lio closes in | A slow shadow bolt | The bolt glows in its hand (**0.5 s**); the bolt is slower than Lio's run |
| **Caster** | Stays at the back | An area burst at Lio's position | A **red circle** where it will land (**1.0 s**) |
| **Swarm** | Small and fast, in packs | Weak bites | None (they are weak) |
| **Elite** | Bigger, a violet aura | Its archetype's attack plus one special (a charge, a ring, a summon) | The special always has a red line or circle (**1.0 s**) |

- **Fair crowds:** at most **3 enemies attack at once**; the others circle at a short distance and step in when one is done. Shooters and casters count too.
- **Everything dangerous is telegraphed** and can be walked out of. Damage that can't be avoided is small.
- **Bosses** mix archetype attacks with their own pattern and get a phase change at 50% HP ([`villains-and-bosses.md`](../characters/villains-and-bosses.md#4-boss-roster-27-chapters)).
- **Playable now** (preview page, **Combat** tab: Foes *shadows: Whispering Woods* and *shadows: Mossback Hills*; the
  **Foes** tab shows each one alone with its moves and how to beat it): Swarm **shadow crow** (flies over the columns,
  circles, dives for a peck), Shooter **murk slime** (keeps 4-5.5 tiles, the bolt glows 0.5 s, a slow shadow bolt),
  Caster **cinder slime** (sinks, a red circle under Lio 1.0 s, bursts up out of it, then crawls away). An **Elite**
  (the gloom wolf: violet aura, 2.5x HP) begins sooner, and no blow breaks its moves. The three nearest may attack; the
  rest circle at about 3.5 tiles.
- **The shadow folk** (sixteen kinds, [`bestiary-art.md`](../characters/bestiary-art.md)) fight by moves of their own, each made of beats: it draws
  back, the ground shows red where it will strike, it strikes. Two blows within 1.3 s break a wind-up, the third braces it for 1.5 s;
  heavy and elite ones can't be broken (`big`: the thorn boar and the rot treant, who can't be pushed either). The **beasts** of the hills
  and woods fight by the same rules ([`bestiary-art.md`](../characters/bestiary-art.md)). A blow comes down on a disc, a fan or a lane, in a row, a ring, a cross or a rain; none of them is
  narrower than 32 px. What is red is hit, and nothing else. The seven small creatures round Wickhaven fight by the same rules, only gentler (9 to 12 a blow), and make off in the end. Some of them change what the others do: the drummer makes them faster, the
  powder imp takes them with it.
- **Ailments show on the enemy:** Chill frost on the feet, Burn flames (higher with every stack), Soak drips, Static violet crackle (flashing when Charged), Rend red ticks, Venom green bubbles, Dazzle a gold halo, Mark a silver star, Taunt a red ring that points at Lio ([`hero-builds.md`](hero-builds.md#8-elements-reactions-lenses)).

---

## 6. Pets, constructs, companions and potions

| Who | In a fight |
|---|---|
| **Pets** (up to 3) | Fight on their own: they follow Lio, attack the nearest enemy and use their skill on cooldown ([`pets.md`](pets.md#6-pets-in-battle-on-the-map-and-at-the-barn)). A knocked-out pet hides behind Lio and comes back. |
| **Constructs** (Artificer) | Placed where the Art is cast; they act on their own until their time or HP runs out. |
| **Companions** | Still **don't fight**. When a nest wakes, the party steps back to the edge of the zone and reacts (cheers, worries, Flick commentary); they rejoin the line after. |
| **Belt potions** | The **potion button** drinks the first slot by hand. Each slot's **rule** still drinks it by itself when it triggers ([`consumables-and-quest-items.md`](consumables-and-quest-items.md#belt-potions-auto-use-in-battle)). Each slot once per battle, as before. |

---

## 7. The Vigil stays automatic

The Vigil ([`overworld.md`](overworld.md#5-the-vigil-idle-layer)) is the idle layer and is **not** part of real-time combat. Lio's **Vigil loadout** keeps holding the tower in a simulated fight in the background and while the app is closed, for every player, VIP or not. Tapping the Vigil ticker still shows it fighting live by itself. Its rates and caps are unchanged.

---

## 8. Art and animation work list

What real-time combat needs on top of what is already drawn ([`art/README.md`](../../art/README.md); formats in [`art/sprites/README.md`](../../art/sprites/README.md)).

| Area | Have | Need |
|---|---|---|
| **Hero, basic attacks** | Every class stance and the plain sword: 14 actions in **8 true views** (`art/src/handdrawn/lio`; companions and NPCs still have 4 directions), each blow with an effect of its own; `sprites/hero/projectile-spawns.json` says where a shot leaves, on which frame and which way | The **lantern swing** (no class weapon) |
| **Combo, charge and Step** (§2) | **All six classes.** Mage (reworked 2026-12-09 from water and frost to Arcane and lightning): all of it drawn anew on 2026-12-28 (the shots, the bolts out of the sky, the circle under the charge, Rune Burst, the Blink and the rune it leaves, Static on whoever has it, Overload, Primed). Knight: Shield Bash, Dawn Thrust, Parry, Judgement. Breaker: all of it drawn anew on 2026-12-28 with pixelfx to his new drawings (Chop, Sweep, Shoulder Charge, Heavy chop, Glacier Breaker, Shoulder Check, the cold that gathers, his hits); only Crash is older. Assassin: all of it drawn anew on 2026-12-28, too (the cuts, Fang Dash, Lunge, Pounce, Shadow Step with its fox of shadow, Ghost, Bloodlet). Archer: all of it drawn anew on 2026-12-28 as well (the shots and what they do, the compass of stars under the charge, Comet Draw, the backflip's bow of stars, Hawk Eye, the Mark and Starburst). Artificer: all of it drawn anew on 2026-12-28, too (the bolts and what they do, Scatter Charge, the forge round him under the charge, Firebrand Bolt and the ground that burns under its way, Smoke Hop and its mine, Countermeasure, the flames on whoever burns, Overheat). The moves and hit tiers in `sprites/fx/arts.json` (`moves`, `hit_tiers`); every class playable in the preview page's **Combat** tab | Timings tuned in play; a Perfect Step ring. The preview page's **Combat** tab is now a 2D arena (walls, pillars, dummies that close in and swing at a red telegraph) where every class's combo, Step counters and all 24 Arts play, with a demo bot |
| **Hero, Light Arts** | **Rebuilt with pixelfx** (2026-12-08, to the PixelHit *Pixel Effects Pack* bar: big, lit, dense, an additive light layer; `art/src/pixelfx/src/fx/8bits/`, sheets in `sprites/fx/vfx/`): every Art's big moment (Sanctuary Bell's pillar and rings, smites on the Wickhaven line, the Breaker's Glacier Cleave and its wall, Frost Quake's star of cracks and the Blizzard in three sizes (all three drawn anew on 2026-12-28, struck where they are drawn), the Avalanche front, all four of the Assassin's (drawn anew on 2026-12-28: a fox of fire drawn by hand from eight sides that runs, stands beside him and bites; the lines of Thousand Cuts that hang in the stopped time and then open; Ashfang howling before the red moon; the jaws that end the weakest), all four of the Archer's (drawn anew on 2026-12-28: the arrow of light that stands in a shadow, the three-pointed star of a split, the nightshade that comes up, breathes and withers, the Hunter in the sky who draws his bow), all four of the Mage's (drawn anew on 2026-12-28: a chain that stands in the air as a whole, the rune circle that writes itself and calls a bolt down, the ball that hangs and draws in, the storm cloud over the field), all four of the Artificer's (drawn anew on 2026-12-28: the bomb that glows hotter with every bounce, the turret that builds itself and the rope of fire between two, the mines whose fuses run from one to the next, and the Forge Titan, a stove on two legs that falls out of the sky and that he drives himself)), the class reactions (Judgement, Bloodlet, Starburst, Overheat, Crash, Glacier Breaker, Parry) and the basic hits per element. The arena dims the field during an Art. The three Story Arts, for any weapon, are drawn anew, too (2026-12-29: the edge of a sun along his blade, the suns that rise out of the ground before him, the six Beacons that answer him). Nothing of the older Art sheets is left | Per-element hit sparks for the companions; the ailment loops (row below) |
| **Projectiles** | The page draws what he shoots as it flies: his arrows (`page/js/combat-stars.js`), his lightning (`combat-volt.js`) and his bolts (`combat-forge.js`). The Knight's Dawn Wave and the flying Flare are effects (`vfx.json`), the Artificer's charge, bomb and mines are drawn by hand (`handdrawn/forge.py`, in `sprites/summons/`), and two have a sheet in 16 directions: the hook of Chain of Dawn and the shadow bolt. Speed, piercing and what each is for: `sprites/fx/projectiles.json` | Ithiel's and the other companions' spells |
| **Rank power** | Every rank's overlay over every weapon's attack, its projectile trail and its hit (§2) | Over the Light Arts when they are drawn |
| **Impacts** | Every class's own (effects of `vfx.json`: `dawn-hit`, `frost-hit`, `fang-hit`, `sky-hit`, `volt-hit`, `forge-hit`), and a plain melee pair, `slash-hit` and `smash-hit` | A crit burst |
| **Ailments and reactions** | On the page: Mark, Static, Burn (`page/js/combat-stars.js`, `-volt.js`, `-forge.js`), ground that burns | Small loops on the enemy for Chill, Freeze, Soak, Rend, Venom, Dazzle, Taunt; bursts for Crack, Floe, Steam, Hunt, Prism, Blight; a heal pop (green crosses) on Lio |
| **Telegraphs** | — | Red ground circle, line and cone (filling up as the attack comes) |
| **Nests** | — | Sleeping pool with wisps, the trigger ring, the boiling wake-up, shadows rising out of it, the leash dots, sinking back, the cleansing |
| **Monsters** | Arc 1's five shadows, one per archetype (§5): gloom-wolf, shadow crow, thorn boar, murk slime, cinder slime; idle, move, attack, hurt, death in 4 directions; smoke, Elite aura and eye flare drawn by the game | Per archetype and region: idle, move, wind-up, attack, hurt, death (dissolving into wisps) and spawn (rising from the pool), 4 directions |
| **Pets and constructs** | The Arts' constructs: Ballista Turret, Forge Titan (with Lio at its levers), the mines and the bomb (`sprites/summons/`) | Pets' battle sheets: idle, move, attack, skill, knocked out |
| **UI** | — | Joystick, attack button, Art buttons with cooldown wipe, AUTO toggle, potion button, HP and boss bars, wave counter, damage-number font, target rings |

Suggested order: the element hit sparks (every class uses them) and the ailment loops the Arts apply, then telegraphs and the nest wake/spawn, then one monster of each archetype for Wickhaven.

---

## Open questions

- **Step distance and charges** (2.5 tiles, 2 charges, 1.5 s) are guesses until the sandbox is played on a phone.
- **Combos without new frames:** the combo reuses each stance's attack and cast. If hits 1–2 read too alike in play, a second attack row per stance is the fix.
- **Difficulty settings:** longer telegraphs as an accessibility option.
