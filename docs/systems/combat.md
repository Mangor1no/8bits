# Combat: Real-Time, Player-Controlled

> Status: draft v0.1. Numbers are placeholders for the balance pass.
> Related: [`overworld.md`](overworld.md) (the map, nests, the Vigil), [`hero-builds.md`](hero-builds.md) (classes, Light Arts, elements), [`consumables-and-quest-items.md`](consumables-and-quest-items.md) (belt potions), [`pets.md`](pets.md), [`economy.md`](economy.md#vip-two-kinds) (VIP), [`drops.md`](drops.md).

## Decisions

| Topic | Decision |
|---|---|
| **Who fights** | **The player.** They move Lio, attack and cast his Light Arts. The build (gear, stats, Mastery tree, Arts, pets) decides how strong each hit is; the player decides where Lio stands and when he strikes. |
| **Where** | **On the map**, where the monsters are. There is no separate battle screen and no transition: the fight happens in the overworld, around the nest. |
| **Monsters** | Live in **nests**. Walking into a nest's **trigger zone** makes them rise out of it and attack (§4). |
| **Running away** | **Leash and reset**: monsters chase Lio to the edge of the nest's area, then go back, heal and sink into the nest. The player can always escape (§4). |
| **Controls** | **Two thumbs**: floating joystick on the left, a big attack button on the right with the four Light Art buttons around it, a potion button (§1). |
| **Auto-attack** | A button for **VIP Monthly and VIP Lifetime** owners: Lio attacks the nearest enemy and casts his Arts off cooldown by himself; **the player still moves him** (§3). It is never stronger than playing by hand. |
| **The Vigil** | **Unchanged.** The idle wave ladder still fights by itself in the background and while the app is closed; it is a simulation, not the map (§7). |
| **A "battle"** | One nest or lair fight: from the moment the trigger zone wakes the nest until it is cleansed, Lio falls or the nest resets. Everything that says "per battle" (belt potions, *Not Today*, Resolve) counts this. |

**Why:** the overworld already puts the story on the map; fighting there with your own hands makes the nests, the cleansing and every class feel physical. The build stays the long game (it decides the numbers), and VIP's auto button is comfort, not power.

---

## 1. Controls (portrait, two thumbs)

```
┌──────────────────────────────┐
│ ♥ ███████████░░  Lv 23  ✦    │  ← Lio's HP · level · Resolve ready
│ [Burn][Haste]      Wave 2/3  │  ← buffs · nest wave counter
│ ═════ THE MARSHMOTHER ═════  │  ← boss bar (lairs only)
│                              │
│         FIELD VIEW           │
│   (camera follows Lio, eases │
│    out ~1 tile in a fight)   │
│                              │
│                    (Art2)    │
│              (Art1)    (Art3)│
│  ( ◯ )             ( ⚔ )     │  ← joystick · ATTACK
│ [🧪3]   [AUTO]       (Art4)  │  ← potion · auto (VIP)
└──────────────────────────────┘
```

When a nest wakes, the bottom bar (Bag, Build, Map, Quests) slides away and the combat buttons slide in; they leave again a moment after the fight ends. Exploring uses the overworld controls ([`overworld.md`](overworld.md#2-controls-portrait-one-hand)).

| Control | How |
|---|---|
| **Move** | Floating **joystick**: appears where the left thumb lands. Lio runs (there is no walk in a fight). Tap-to-move is off while a nest is awake, so a stray tap never walks him into a wave. |
| **Attack** | **Tap** the attack button for one attack; **hold** it to keep attacking at Lio's attack speed. |
| **Attack while moving** | Moving and attacking at once plays the **run attack**: Lio keeps going at **70%** speed. Standing still plays the full attack. Both deal the same damage. |
| **Aim** | **Soft lock**: Lio turns to the nearest enemy in front of him within his weapon's range; it gets a thin ring under its feet. **Tap an enemy** to lock onto it instead (a bright ring); tap empty ground or let it die to unlock. |
| **Light Arts** | Tap an **Art button** to cast at the locked or nearest target. **Drag** from the button to aim it by hand (a line, cone or circle shows where it lands) and release to cast. A clock-wipe shows the cooldown; a greyed button means no target in range. |
| **Potion** | Tap to drink the first **belt potion**. The belt's rules still drink by themselves (§5). |
| **Auto** | VIP only (§3). Without VIP the button shows a small lock; tapping it opens the VIP sheet once, never by itself. |
| **Left-handed** | Settings swap the sides: joystick right, attack and Arts left. |
| **Pause** | The corner menu pauses the fight (the game is offline and single-player, so pausing is always allowed). |

**Feel.** Every hit shows: the struck enemy flashes white for 1 frame and is pushed back 2–4 px; heavy hits and crits freeze the frame for ~40 ms; damage numbers pop (white, gold for crits, the element's colour for element damage). After Lio is hit he flashes and can't be hit again for **0.5 s**.

---

## 2. How each class fights

The weapon still decides the active class ([`hero-builds.md`](hero-builds.md#3-the-six-classes)), and each class's stance is the one drawn in its sheets ([`main-cast.md`](../characters/main-cast.md)). The **hit frame** is the frame of the 8-frame attack where the damage lands (counted from 1); it is the moment to sync the sound and the hit-stop.

| Class | Weapon | Basic attack | Reach | Hit frame |
|---|---|---|---|---|
| **Knight** | Sword and shield | A wide slash in front of him (a 150° arc) | 1.5 tiles | 5 |
| **Breaker** | Axe or maul | Overhead slam: the frost crack hits a small area in front of him | 1.5 tiles, area 1.2 tiles | 5 |
| **Assassin** | Twin daggers | Two quick slashes (one per hand), a stab, then both blades thrown apart in an X: four small hits | 1 tile | 3, 4, 5, 7 |
| **Archer** | Bow | An **arrow** (projectile) that flies until it hits | 7 tiles | 5 (released) |
| **Mage** | Staff | A **light bolt** (projectile) from the staff's head | 6 tiles | 5 (released) |
| **Artificer** | Crossbow | A **bolt** (projectile), faster than an arrow | 6 tiles | 4 (released) |
| *No class weapon* | The lantern | A weak swing (no Weapon Arts) | 1 tile | — |

- **Projectiles are real**: they travel, can miss an enemy that moves, and stop at walls. They are fast enough that a standing target is always hit.
- **Melee hits everything in the arc** on the hit frame; a target that leaves the arc before it is missed.
- **Attack speed** shortens the whole 8-frame attack (the frames play faster), so a faster build visibly swings faster.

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

Art: three layers on top of the class's own sheets (rank power is never baked into them, so any weapon goes with any rank): a **melee / release overlay** per weapon and rank over the attack, a **trail** under each projectile the hero shoots, and a **hit overlay** over the impact or melee hit ([`art/sprites/README.md`](../../art/sprites/README.md), `rank-power.json`).

---

## 3. Auto-attack (VIP)

| | |
|---|---|
| **Who** | **VIP Monthly** (while subscribed) and **VIP Lifetime** (one-time) owners, on every save and device of the Apple ID ([`economy.md`](economy.md#vip-two-kinds)). |
| **The button** | **AUTO**, under the attack button. A toggle, remembered per save. While on, it glows and slowly turns. |
| **What it does** | Lio **attacks the nearest enemy in range** and **casts each Light Art as soon as it is off cooldown** and has a target (auras when enemies are close, constructs when a fight is on). He faces his targets by himself. |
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

Before the nest, a **training dummy** stands in Wickhaven's square (a straw sack on a post with a target painted on its chest; [`art/sprites/props/training-dummy.png`](../../art/sprites/props/training-dummy.png)). Flick has the player hit it first: it flashes, rocks over on its springy post away from the blow, sheds straw and pops a damage number, and it never fights back. It stays there for trying out a new weapon or Art. Preview of every class hitting it: [`art/previews/props/dummy-attacks.gif`](../../art/previews/props/dummy-attacks.gif).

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
- **Ailments show on the enemy:** Chill frost on the feet, Burn embers, Soak drips, Rend red ticks, Venom green bubbles, Dazzle a gold halo, Mark a silver star, Taunt a red ring that points at Lio ([`hero-builds.md`](hero-builds.md#8-elements-reactions-lenses)).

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
| **Hero, basic attacks** | Every class stance: idle, run, attack, run attack, hurt, death, 4 directions; frost cracks, slash arcs; the bow's loose, the crossbow's muzzle sparks and the staff's gather-and-release on the frame the shot leaves (`sprites/hero/projectile-spawns.json` says where and which way) | The **lantern swing** (no class weapon) |
| **Hero, Light Arts** | All 27 ([`arts.py`](../../art/src/effects/arts.py), formats in [`sprites/README.md`](../../art/sprites/README.md#fxarts-the-light-arts)): a **cast** action for every stance (he crouches, rises, a ball of light over his head, released on frame 5 with a ring on the ground); the swings over his attack (Shield Charge, Cleave, Flare Slash, Dawnbreaker Cut) and the Avalanche Rift; the effects round him (Ground Slam, the Whirlwind he spins inside, Blood Rush's flames, Hallowed Ground, Wickhaven Stand's pull and dome, Beacon); the Fox Step streak, Rend Flurry on the target, the Venom Arrow's cloud, the Maelstrom, the Frost Comet's mark on the ground, the Starfall circle and the Great Wave; and the summons (Ballista Turret, Forge Golem); the Clockwork Mines, tossed and armed on the ground. `sprites/fx/arts.json` says what plays for each Art. Previews: every Art used on the dummy, one GIF per class (`previews/arts/`) | The ailment loops they leave on enemies (row below) |
| **Projectiles** | Every one as its own sprite (`sprites/fx/`, built by `projectiles.py`): arrow, crossbow bolt, the Mage's light bolt, the enemy shadow bolt, Flare arrow and Flare bolt, Dawn Shield, Riptide Lance (chains), Frost Comet (falls out of the sky, with its comet-burst), Piercing Shot, Venom Arrow, Volley and Starfall arrows, Bellows Bomb (a lob), Ballista bolt, Pack Hunt's spirit fox. Each has a flight loop in 16 directions (or one, if it only flies one way) and its own impact; speeds, piercing and lob height in `projectiles.json` | Ithiel's and the other companions' spells |
| **Rank power** | Every rank's overlay over every weapon's attack, its projectile trail and its hit (§2) | Over the Light Arts when they are drawn |
| **Impacts** | One per projectile (above), and a plain melee pair: `slash-hit` (swords, daggers) and `smash-hit` (axes, mauls) | A hit spark per element (Light, Wild, Tide, Frost, Ember, Star); a crit burst |
| **Ailments and reactions** | — | Small loops on the enemy for Chill, Freeze, Burn, Soak, Rend, Venom, Dazzle, Mark, Taunt; bursts for Crack, Floe, Steam, Hunt, Prism, Blight; Burning ground (Bellows Bomb); a heal pop (green crosses) on Lio |
| **Telegraphs** | — | Red ground circle, line and cone (filling up as the attack comes) |
| **Nests** | — | Sleeping pool with wisps, the trigger ring, the boiling wake-up, shadows rising out of it, the leash dots, sinking back, the cleansing |
| **Monsters** | — | Per archetype and region: idle, move, wind-up, attack, hurt, death (dissolving into wisps) and spawn (rising from the pool), 4 directions |
| **Pets and constructs** | The Arts' constructs: Ballista Turret, Forge Golem (`sprites/summons/`); Clockwork Mines (`sprites/fx/`) | Pets' battle sheets: idle, move, attack, skill, knocked out |
| **UI** | — | Joystick, attack button, Art buttons with cooldown wipe, AUTO toggle, potion button, HP and boss bars, wave counter, damage-number font, target rings |

Suggested order: the element hit sparks (every class uses them) and the ailment loops the Arts apply, then telegraphs and the nest wake/spawn, then one monster of each archetype for Wickhaven.

---

## Open questions

- **A dodge roll?** Not in v0.1: movement and telegraphs carry the dodging. Worth testing with the Assassin's dodge-based notables.
- **Combos?** v0.1 has one attack per class. A 2–3 hit chain would need more attack frames per stance.
- **Difficulty settings:** longer telegraphs as an accessibility option.
