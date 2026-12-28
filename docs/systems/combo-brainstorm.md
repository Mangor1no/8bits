# Combo and Arts brainstorm: what other games do, new combos and new Arts per class

> Status: **direction set and built (2026-12-08), picks in §0.** Everything in §0 and every Art in
> §8 is in `art/src/effects/moves.py` and plays in the preview page's Combat arena; the canonical
> tables are now in [`class-paths.md`](class-paths.md) and [`combat.md`](combat.md) §2. The rest of
> this doc is the research and the options that were considered.

## 0. Direction and picks

**The direction:** aggressive, free-flowing play. Don't slow the fight down and don't make it
mechanical. What matters is **positioning, hitting and dodging**. Only the **Assassin** and the
**Breaker** dash in their combos.

### Out, because they slow the fight or ask for precise inputs

- Pause branches (tap, wait, tap).
- Blocking, and holding a shield up.
- Perfect-release windows on charges.
- Bonuses for standing still.
- Reloading, and switching modes.
- Long freezes and cut-ins.

### Rules for every class

1. **He keeps moving while he attacks.** Taps don't root him; he runs at 70% speed through a combo.
   Charging slows him to 50%, never to a stop.
2. **The Step cancels anything, at any time**, and the combo carries on after it (the next tap
   within 0.4 s continues the chain). Dodge freely, never lose your flow.
3. **Every Step also attacks or leaves something behind.** Dodging is part of the offence.
4. **A Perfect Step gives an instant counter**: the next tap fires at once and crits. Nothing to
   remember for later.
5. **Finishers pick themselves** where a class has two (one enemy vs a crowd). No extra input.
6. **Position is rewarded**: from behind, into walls, through lines, at the right range.
7. **Faster charges**: half at 250 ms, full at 600 ms (were 300 and 900).
8. **Kills keep you going**: some Arts come back or last longer on a kill.

### The combos

| Class | Combo (tap, tap, tap) | Charge (half · full) | Step (and Perfect Step) | Position reward |
|---|---|---|---|---|
| **Knight** | Slash, Backslash, then **by itself**: **Shield Bash** on one enemy (Dazzles, knocks back) or **Dawn Wheel** with 3 or more in reach (a full circle cut) | Overhead · **Dawn Burst**: the spear of light flies 3 tiles from where he stands, Dazzles and taunts (no lunge) | **Guard Step**: the shield edge clips whatever he passes (40%, Dazzles). Perfect: **Parry**, the attacker is staggered and his counter crits | Crits on **Dazzled** enemies; Judgement as before |
| **Breaker** | Chop, Sweep, **Shoulder Charge**: dashes 2 tiles shoulder first, carrying what he hits | Heavy chop · **Glacier Breaker** (the leap and the ring of ice). Can't be stopped while charging | **Shoulder Check**: knocks aside what he passes. Perfect: **Brace**, a free Heavy chop | Anything carried or knocked into a wall or another enemy **Crashes** and always crits |
| **Assassin** | Cut, Cut, **Fang Dash**: through the target to its back, cutting an X (2 Rend) | Lunge · **Pounce** (3 tiles through the line) | **Shadow Step**: leaves a puff that cuts (1 Rend). Perfect: **Ghost**, he reappears **behind the attacker** | Hits from **behind** always crit, and the Fang Dash puts him there |
| **Archer** | Arrow, Arrow, **Starshot** (pierces, Marks). Fires at full power while running | Drawn arrow · **Comet Draw** | **Backflip**, firing an arrow as he flips. Perfect: **Hawk Eye**, his counter is a Comet Draw at once | Arrows that hit **through two or more enemies** crit the later ones; Marked enemies crit |
| **Mage** | Light bolt, Spray, **Breaking Spout** (as now) | Swollen bolt · **Deep Lance** | **Tide Step**: the puddle Soaks and slows. Perfect: **Primed**, an instant Deep Lance | Reactions as now: Soaked then frozen means Icebreak |
| **Artificer** | Bolt, Bolt, **Scatter Charge** (as now) | Cranked bolt · **Firebrand Bolt** (the line of fire) | **Smoke Hop**: **drops a mine** where he was, every time. Perfect: **Countermeasure**, the mine blows at once | Enemies that chase him walk into his mines and fire lines |

### The Arts, adjusted

The Part 2 Arts stay, with these changes for pace:

- **The Art moment** (freeze and dim) is only for the **Affinity Art**, and lasts **0.25 s**. The
  mentor spirit plays **over the fight**, which doesn't stop. A Surged Art gets only a 0.1 s
  flash.
- **Arts cast on the move.** No Art roots him for longer than 0.3 s.
- **Every recast is optional**: if you don't press again, the second act happens by itself (Dawn
  Shield comes home after 2 s, for example).
- **Thousand Cuts** keeps its "time stops" look, but it lasts only 0.5 s, and he can't be hit
  during it.
- **Fox Step resets on a kill**, **Red Fox** and **Pack Hunt** last longer on kills; the Breaker's
  **Blizzard** and the Artificer's **Forge Titan** are transforms you run around in.
- Interactions (Lance into Maelstrom, a comet on a Maelstrom, a hit on an ice wall) **happen on
  their own** when the pieces meet. There's nothing extra to press.

## 1. What other games do

| Game | What its combos do | What we can take |
|---|---|---|
| **Hades** (Zagreus) | Each weapon has an attack chain, a special, a dash-strike and a hold. The Spear's hold is a spin attack, the Shield's hold is a block that becomes the Bull Rush, the Bow has a perfect-release window. | **Hold that changes the move**, not just its damage. **A perfect-release window** on a charge. |
| **Hades II** (Sister Blades) | The dash-strike puts you behind the enemy, and the attack gets a big backstab bonus. | **Positional bonus**: hits from behind crit (Assassin). |
| **Dead Cells** | Broadsword: hits 2 and 3 always crit. War Spear: crits when it hits several enemies. Rapier: crits right after a roll or parry. Shields parry, each with its own effect. | **A crit rule per weapon**: a set hit in the chain, several targets, or just after a Step. |
| **Monster Hunter** | Great Sword: charge, then strong charge, then True Charged Slash, each charge leading into a bigger one. Charge Blade: sword hits store phials, the axe spends them. Bow and Hammer: the charge level changes the move. | **Charge chains** (one release leads into a bigger hold). **Build a resource with one move and spend it with another.** |
| **Kingdom Hearts** | The finisher is picked by the situation (one enemy or a crowd). Combo Plus and Negative Combo change how long the chain is. Combo Boost makes the finisher stronger the longer the chain. | **A finisher that depends on the situation.** **Chain length as a build choice** (gear or talents). |
| **Bayonetta, DMC** | Pause combos: hit, hit, *wait*, hit gives a different string. Dodge offset: hold attack through a dodge and the combo carries on. Style rank punishes repeating the same string. | **A pause branch**: the same button, different timing, a different finisher. **The combo survives a Step.** |
| **God of War (2018)** | Combo strings carry on after a step-dodge. | Same: **the Step doesn't reset the combo.** |
| **Children of Morta** (Linda) | While she stands still, her damage climbs with each arrow. | **Reward for standing still** (Archer). |
| **Genshin Impact** | A chain of 4 to 6 hits, then a charged attack; bows aim and charge into an element shot. | Ranged classes **aim and charge**; the charge adds the element. |
| **Hyper Light Drifter**, **Death's Door** | Sword hits reload the gun, or refill the magic for the bow. | **Hits that feed the shots** (Artificer, Archer). |
| **Nioh**, **Ghost of Tsushima** | Stances: the same button gives a different set of moves in each stance. | A **two-mode weapon** (Artificer's crossbow). |

## 2. The tools that aren't dashes

1. **Pause branch.** *Tap, tap, wait about 0.3 s, tap* plays a second finisher. One button, two
   endings. Easy on a phone and easy to explain in the tutorial.
2. **Situation finisher.** The finisher changes when 3 or more enemies are within reach (a wide
   hit) or when there is only one (a heavy single hit).
3. **Crit rule per class.** A set hit always crits, or hits from behind crit, or the first hit
   after a Step crits.
4. **Charge chain.** Release a charge, then hold again within 0.3 s: the second charge fills
   faster and is a bigger move.
5. **Perfect release.** The charge flashes at full; releasing within 150 ms of the flash is a
   stronger shot. Releasing late (over-drawing) is weaker.
6. **Build and spend.** Combo hits fill something (ammo, heat, stacks); the charge spends it.
7. **Moving vs standing.** Attacking while moving the joystick gives a quick, weaker version.
   Standing still gives the full one.
8. **The combo survives a Step.** If the next tap comes within 0.4 s of the Step, the chain
   carries on from where it was.

Rules 1 and 8 would apply to **every class**, so all six feel like one system. The rest are given
out per class below, so each class has its own trick.

## 3. New combos per class (options considered; the picks are in §0)

All of them use the hero sheets we already have: combo hits play `attack`, finishers and charges
play `cast` (combat.md: animation reuse). The **only** combos with a dash are the Assassin's and the
Breaker's.

### Knight: holds the line, never moves to attack

v1 problem: **Dawn Thrust** lunged 2 tiles. It goes.

**Option A: Shield wall** (Hades Shield + Dead Cells shields) *(recommended)*
- **Tap:** Slash, Backslash, **Shield Bash** (Dazzle, stun 0.5 s).
- **Pause branch:** **Dawn Wheel**: a full circle cut around him, 1.5 tiles, hits everything
  (for crowds).
- **Hold:** he raises his shield and blocks from the front. Releasing within 150 ms of a blocked
  hit is a **Riposte** (crushing, Dazzles). Otherwise, at full the release is **Dawn Burst**: he
  plants his feet and a spear of light shoots out 3 tiles (the Dawn Thrust spear we already made),
  Dazzles and taunts. No lunge.
- **Crit rule:** Shield Bash and Riposte crit a Dazzled enemy (still sets up Judgement).

**Option B: Oath strikes** (Dead Cells Broadsword, Kingdom Hearts)
- **Tap:** Slash, Slash, then a **situation finisher**: with one enemy in reach, **Sunder** (a
  thrust in place, 220%); with 3 or more, **Dawn Wheel**.
- **Hold:** **Overhead**, then the charge chain into **Judgement Cut** (a pillar of light on the
  target).
- **Crit rule:** hits 2 and 3 always crit.

### Breaker: momentum, the dash lives here

v1 had the leap only in the full charge. Now the dash is **in the combo**.

**Option A: Avalanche** (Monster Hunter Great Sword chain) *(recommended)*
- **Tap:** Chop, Sweep, **Shoulder Charge**: he dashes 2 tiles shoulder first and carries what he
  hits with him; anything he slams into another enemy or a wall **Crashes**.
- **Pause branch:** **Avalanche Drop** in place (ice bursts from the ground, 2 Chill), for when you
  don't want to move.
- **Hold:** Heavy chop. Hold again right after (charge chain): **Glacier Breaker**, the leap and the
  ring of ice. The second charge fills twice as fast.
- **Crit rule:** a Crash always crits.

**Option B: Rolling thunder**
- Each combo hit adds 1 **Momentum** (up to 3). At 3, the finisher becomes a 3-tile **Bull Rush**
  through the line; below 3 it's Avalanche Drop.
- **Hold:** Glacier Breaker (leap).

### Assassin: in, through and out, the other dash class

**Option A: Through and behind** (Hades II Sister Blades, Hades dash-strike, Dead Cells Rapier)
*(recommended)*
- **Tap:** Cut, Cut, **Fang Dash**: he dashes 2 tiles **through** the target and ends behind it,
  cutting an X on the way (2 Rend).
- **Crit rule:** hits from behind always crit. After a Fang Dash he *is* behind, so the next combo
  opens with crits.
- **Pause branch:** **Fang Cross** in place (2 Rend), when the dash would be unsafe.
- **Hold:** Pounce, 3 tiles through the whole line.
- **After a Shadow Step:** the first hit is a sure crit.

**Option B: Flurry**
- No finisher cap: every tap within 0.3 s of the last keeps the chain going, faster each time (up to
  8 hits). Every 4th hit is a **Fang Dash**.
- **Hold:** Pounce.

### Archer: rooted, rewards standing still and timing

v1 problem: the **Backflip** Step jumps back. It's the Step, not the combo, so it can stay; if you
want the Archer to move even less, it becomes a **Sidestep** (a short roll sideways).

**Option A: Draw and loose** (Hades Bow, Monster Hunter Bow, Genshin aimed shot)
*(recommended)*
- **Tap:** Arrow, Arrow, **Starshot** (pierces, Marks).
- **Pause branch:** **Spread**: three arrows in a 30° fan.
- **Hold:** draw. At full, the bow flashes: releasing within 150 ms of the flash is a **Perfect
  Comet Draw** (crit, crushing). Releasing late is a normal shot.
- **Standing still** (Children of Morta, Linda): each arrow while he hasn't moved adds +5% damage,
  up to +25%. Moving resets it.
- **Moving:** tapping while moving fires quick **snap shots** (60%, no combo finisher).

**Option B: Volley count**
- Every 5th arrow is a **Starshot** on its own; no taps to count.
- **Hold:** Comet Draw with a perfect-release window.

### Mage: weaves the tide, no change in spirit

> *Superseded (2026-12-09): the Mage is now Arcane and lightning, not water and frost. Its current kit is in
> [`class-paths.md`](class-paths.md#mage); this section is kept as the record of how the water kit was shaped.*

**Option A: Tide weave** *(recommended)*. v1 already had no dashes. Add the shared tools:
- **Tap:** Light bolt, Spray, **Breaking Spout**.
- **Pause branch:** **Undertow**: a whirlpool under the target that pulls enemies within 1.5 tiles
  together (sets up a Spout).
- **Hold:** charge chain. Release at full for Deep Lance; hold again right after for a **Tidal
  Ring** around him (knocks back, Soaks).

**Option B: Resonance**
- A Tide hit on a Soaked enemy gives back part of a Step charge, so the Mage keeps away by weaving.

### Artificer: loads and fires, no dash

**Option A: Magazine** (Charge Blade phials, Monster Hunter bowgun ammo, Hyper Light Drifter)
*(recommended)*
- The crossbow holds **3 bolts**. Taps fire them (Bolt, Bolt, **Scatter Charge**). After the third
  he cranks to reload (the combo pause).
- **Pause branch:** **Drop a mine** at his feet instead of the third bolt.
- **Hold:** cranking loads a **special bolt**; the charge level picks it: half = **Piercing bolt**,
  full = **Firebrand Bolt** (the line of fire).
- **Build and spend:** each bolt that hits adds 1 **Heat**; at 3 Heat the next charge is free and
  instant.

**Option B: Two modes** (Nioh, Charge Blade)
- The Step switches the crossbow between **Rapid** (fast bolts, small damage) and **Siege** (slow,
  heavy bolts that burst). Each mode has its own finisher.

## 4. What changes in what we've made

- **Knight:** Dawn Thrust loses its lunge and becomes **Dawn Burst**. Since 2026-12-28 it is a wave
  of light that runs over the ground (`dawn-wave`), no longer the spear. Riposte needs a block pose (the first `cast` frame could do).
- **Breaker:** the Shoulder Charge needs a dash look. Since 2026-12-28 it has one: his shoulder pushes a bow of ice
  ahead of him (`frost-ram`).
- **Assassin:** the Fang Dash has a look of its own since 2026-12-28: two crescents open behind his arms like wings (`fang-wings`),
  the ground burns where he went (`fang-dash`), and an X stands on whom he went through (`fang-x`).
- **Archer:** Spread reuses `arrow`; the perfect-release flash is a small new effect. Since 2026-12-28 every shot of his has a look of its own:
  starlight, with the stars it leaves behind on its way (`sky-*`, `page/js/combat-stars.js`).
- **Mage:** Undertow and Tidal Ring are new effects (Maelstrom's pool could be a base). (Of the time before he was Arcane. Since 2026-12-28 all he does is
  lightning with a look of its own: `volt-*`, `page/js/combat-volt.js`.)
- **Artificer:** the mine reuses `clockwork-mine`; a reload "crank" needs only a sound and a pause. Since 2026-12-28 he winds the string back himself, his
  mine, bomb, charge and turret are drawn by hand (`handdrawn/forge.py`), and all he shoots is fire with a look of its own: `forge-*`, `page/js/combat-forge.js`.
- **Sandbox:** melee classes no longer step in on their own. Only the Assassin and the Breaker
  move in a combo.

## Sources

- [Hades II weapon and aspect overview (Maxroll)](https://maxroll.gg/hades-2/guides/hades-2-weapon-and-aspect-overview)
- [Hades combat (Fextralife wiki)](https://hades.wiki.fextralife.com/Combat)
- [Hades Infernal Arms and aspects (RPG Site)](https://www.rpgsite.net/feature/10254-hades-infernal-arms-weapon-aspects-guide-every-weapon-aspect-and-upgrade)
- [Designing each of the 50 weapons in Dead Cells (Game Developer)](https://www.gamedeveloper.com/design/designing-each-of-the-50-weapons-in-i-dead-cells-i-to-feel-distinctive)
- [Dead Cells weapon mechanics](https://webpages.charlotte.edu/aatkin26/DeadCells/howto.html)
- [Monster Hunter Wilds Great Sword guide (Icy Veins)](https://www.icy-veins.com/monster-hunter-wilds/great-sword-guide)
- [Monster Hunter Rise combos (GamesRadar)](https://www.gamesradar.com/monster-hunter-rise-combos)
- [Kingdom Hearts Combo Boost (KH Wiki)](https://www.KHWiki.com/Combo_Boost)
- [Kingdom Hearts II Finishing Leap (KH Wiki)](https://www.khwiki.com/Finishing_Leap)
- [Dodge offset in Bayonetta and Platinum games (Screen Rant)](https://screenrant.com/dodge-offset-bayonetta-nier-metal-gear-rising-platniumgames/)
- [Bayonetta 2 combo list (Nintendo Life)](https://www.nintendolife.com/guides/bayonetta-2-combo-list-all-of-the-attack-combos-by-weapon)
- [Children of Morta characters guide](https://gameplay.tips/guides/5225-children-of-morta.html)

Genshin Impact, Hyper Light Drifter, Death's Door, Nioh and Ghost of Tsushima are described from
general knowledge of those games, not from a source above.

---

# Part 2: the Arts (abilities)

> Feedback: the current Arts are boring, with no WOW. Diagnosis below, then what other games do,
> then a rework per class. Names are kept where they're good.

## 5. Why the current Arts fall flat

Almost every Art is **a shape of damage**: a fan (Volley), a cone (Cleave), a circle (Ground Slam,
Hallowed Ground), a line (Piercing Shot, Fox Step), a cloud (Venom Arrow), or a stat buff (Blood
Rush). They:

- **Happen in one beat.** Press, the shape appears, numbers pop. There's no wind-up to look forward
  to and no aftermath to enjoy.
- **Don't change the fight.** The field looks the same after the Art as before. Nothing is left
  standing, pulled together, frozen in place or set up.
- **Don't talk to each other.** No Art makes another Art better, so the order you cast them in
  doesn't matter.
- **Grow only in numbers.** Surged means "twice as wide" or "twice as long". You don't see anything
  new.
- **Are small on screen.** On a phone, a 2-tile circle is a small blot. Nothing uses the whole
  screen.

The few that already work (Maelstrom's pull and collapse, Frost Comet's falling shadow, Avalanche
Rift's line of spikes) all have **a wind-up, a payoff and something left behind**.

## 6. What other games do

| Game | What makes its abilities hit | What we can take |
|---|---|---|
| **Honkai: Star Rail**, **Genshin Impact** | Ultimates get a short **cut-in**: the camera moves in, the background drops away, then the attack lands. In Genshin the zoom is a separate camera. | **An Art moment** for the big ones: a short freeze, the field dims, Lio lights up, the name slides in. |
| **Zenless Zone Zero** | A **perfect dodge** slows time; **chain attacks** pass the fight from one character to the next, each with its own cut-in. | We already have the Perfect Step. **Arts that chain into each other** with a beat between them. |
| **Lost Ark** | **Awakening skills**: once per fight, cinematic, the class fantasy at full size. **Hyper Awakening** evolves them. | The **Affinity Art is the Awakening**: rare, huge and staged. |
| **Brawl Stars** | Some Supers **transform** the brawler (Meg climbs into a mech, Starr Nova draws her Nova sword). **Hypercharge** adds a twist to the Super, not just more damage. | **Transform Arts** that change your basic attacks for a few seconds. **Surged = a twist you can see.** |
| **Vampire Survivors** | **Evolutions**: a maxed weapon plus an item becomes a new weapon that can attack in a whole new way. | **Surged Arts change how they behave**, not just their numbers. |
| **Hades II** | **Omega moves** (the charged version of every move); **Hexes** fill as you spend Magick; **boons** that work together. | **Arts that set up other Arts**; a payoff earned by playing. |
| **Path of Exile 2** | Skills built as **combos**: freeze, then a skill that **shatters** frozen enemies into an area blast; break armour, then hit. | **Setup Art then detonator Art** inside one class. |
| **Diablo IV** | One **Ultimate** per build, big and rare. | The Affinity Art stays one per class and is the big one. |
| **God of War (2018)** | The **thrown axe comes back** when called, hitting everything on its way home. | **Recast Arts**: press again for a second act (call back, detonate, swap places). |
| **Sea of Stars** | **Combo moves** between two party members, paid with points built by fighting. | **Mentor cameo**: the mentor who taught the Affinity Art shows up for it. |
| **Game-feel research** | Impact feel comes from **hit stop, sound and the camera** together; leave one out and it falls flat. Rules of thumb: about 2 frames of freeze for a jab, 12 for a parry, never past 20. | Every Art gets **anticipation, impact and aftermath**, plus our hit tiers. |

## 7. Rules for every Art

1. **Three beats.** **Wind-up** (a tell: a shadow falling, a glow gathering, the ground cracking),
   **payoff** (the hit, with hit-stop and shake from its tier), **aftermath** (something left on
   the field: ice, fire, a pull, a ward, a marker).
2. **Change the field.** Each Art leaves the fight in a different state: walls, pulls, frozen
   statues, burning lines, pinned enemies.
3. **One setup, one detonator per class.** At least one Art sets something up (marks, freezes,
   places) and another sets it off. The order you cast them in matters.
4. **Recast where it's natural.** Throw, then press again to call it back, set it off or swap.
5. **Surged = Evolved.** At 3 pips the Art doesn't just grow: it gains a **new stage or a new
   look** (a second wave, a clone, a colour change, a different finish).
6. **Use the whole screen.** Big Arts come from the sky or roll over all of its breadth. The stage
   lies on its side.
7. **The Affinity Art is the Awakening.** It gets the **Art moment** (0.4 s: the field dims to
   40%, Lio is outlined in his class colour, the Art's name slides in, a deep hit-stop) and a
   **mentor cameo**: the mentor who taught it appears as a spirit for the Art (Wren, Thorga,
   Ithiel, Maris, Kara, Chief Ashfang). Companions still don't fight; this is a vision, gone in
   2 s.

## 8. The Arts, reworked (§0 adjusts them for pace)

Each Art: **the fantasy**, what you see in three beats, the **twist**, and the **Surged** form.

### Knight: the wall that pulls them in

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Chain of Dawn** (replaces Shield Charge) | Wind-up: he winds a chain of light. Payoff: it shoots 5 tiles, hooks the first enemy and **yanks it to his feet**, Dazzled and taunted. A big enemy pulls **him** to it instead. | The tank grabs the archer at the back. Straight into a Shield Bash, so it opens a combo. | Hooks up to 3 enemies in a fan and drags all of them in a bunch. |
| **II. Dawn Shield** | The shield of light bounces between 4 enemies, Dazzling each, **then hangs in the air** where it stopped. | **Recast:** it flies home and **cuts through everything on the way back** (the God of War axe). Aim your position so the return path crosses the crowd. | It stays out for 4 s spinning like a saw, then comes home. |
| **III. Sanctuary Bell** (replaces Hallowed Ground) | Wind-up: a bell-shaped shadow grows on the ground around him. Payoff: a **huge bell of light drops from the top of the screen** 3 tiles ahead of him (on the nearest enemy) and **rings**: a shockwave that taunts everything within 3 tiles. Aftermath: the bell stands for 6 s and every enemy taunted swings at it instead of him, so he stays free; every hit on it rings it again (another shockwave). | Enemies hitting the bell hurt themselves. | Rings on its own every second, and each ring heals Lio. |
| **Affinity: Wickhaven Stand** (Wren) | **Art moment.** He plants his shield; **Wren's spirit** and a line of ghostly Wickhaven shields rise behind him across the field: a wall that stops every shot for 3 s. Then **the wall marches forward 3 tiles**, pushing every enemy before it, and bursts with light. | Pushes enemies into each other and into walls (Crash). | The wall marches twice. |

### Breaker: winter that breaks the ground

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Glacier Cleave** (replaces Cleave) | A huge swing; the arc it cuts **freezes in the air as a wall of ice** for 4 s. | The wall blocks enemies and shots. **Hit it** (combo, Art, anything) and it **shatters outward** in a spray of shards. | The wall is a full half ring around him. |
| **II. Frost Quake** (replaces Ground Slam) | Wind-up: he leaps. Payoff: he lands; **cracks race out** in a 6-point star. Aftermath: **0.5 s later** the cracks burst into rows of spikes. | Two beats: the slam, then the delayed eruption. Enemies who flee the slam walk onto the cracks. | The cracks branch once more before they burst. |
| **III. Blizzard** (replaces Whirlwind) | He spins and **becomes a storm** that moves with him. Each enemy it hits makes it **grow** (up to 3 sizes). It ends by **hurling everything caught** outward in a burst. | The longer you keep it fed, the bigger it gets (snowball). | Starts at the largest size. |
| **Affinity: Avalanche** (Thorga) | **Art moment.** **Thorga's spirit** roars at the top of the screen; **a wall of snow and ice rolls down from the top of the screen** over the whole field. Everything it buries is left a **frozen statue**. | Statues **shatter when hit**, each into a burst that hits its neighbours: chain shatters. | A second, smaller avalanche follows from the other side. |

### Assassin: gone before they fall

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Fox Step** | Dashes through a line of enemies. | **A kill resets it**: if Fox Step kills, he can cast it again at once. A good line becomes a chain of five dashes. | No cooldown for 4 s. |
| **II. Thousand Cuts** (replaces Rend Flurry) | Wind-up: **time stops** (the field goes grey). He blinks between every enemy within 3 tiles, leaving red after-images. Payoff: time starts again and **every cut lands at once**, with a red flash and a single long hit-stop. | The "you're already cut" moment. Each cut adds Rend, so it sets up Bloodlet. | Twice the cuts; the after-images stay and strike once more. |
| **III. Red Fox** (replaces Blood Rush) | For 6 s **a fox of fire** runs beside him and **leaps at whoever he hits**. A kill adds 1 s. | Your combo hits twice, so it's a damage window you build around. | Two foxes. |
| **Affinity: Pack Hunt** (Chief Ashfang) | **Art moment.** A red moon rises behind the field; **Ashfang's spirit howls**; three spirit foxes run through the enemies. Each **execute** (enemy under 15%) gets its own short freeze and a red flash. | Every kill during the hunt sends a fox on another run. | Five foxes. |

### Archer: the patient shot

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Pinning Shot** (replaces Piercing Shot) | A heavy arrow that pierces the line and **carries the last enemy back** until it hits a wall or an obstacle, **pinning** it there (stunned 1.5 s). | Pins also count as Crash for anything else that hits them. | Pins every enemy on the line in a row. |
| **II. Split Arrow** (replaces Volley) | One arrow; on its first hit it **splits into 3**, and each of those splits again on its next hit. | Damage grows with the crowd: one target gets one hit, a pack gets nine. | Splits one generation more. |
| **III. Venom Bloom** (replaces Venom Arrow) | The arrow plants a seed; **a venom flower blooms** over 0.5 s and spits Venom at enemies nearby for 5 s. | **Contagion:** an enemy that dies Envenomed bursts into a small cloud, which can kill the next one, and so on. | Two flowers. |
| **Affinity: Starfall** (Ithiel) | **Art moment.** He fires one arrow **straight up out of the screen**. Ithiel's spirit draws beside him. A second of silence, the sky darkens; **a silver comet falls on every enemy on screen**, Marked ones first and hardest. | Every crit spawns another comet. | Two waves of comets. |

### Mage: the tide comes in

> *Superseded (2026-12-09): the Mage is now Arcane and lightning, not water and frost. Its current kit is in
> [`class-paths.md`](class-paths.md#mage); this section is kept as the record of how the water kit was shaped.*

His Arts already have wind-ups and aftermaths. The rework links them, so the order you cast them
in matters.

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Riptide Lance** | The water spear leaps from enemy to enemy, up to 3. | **Each leap grows** the spear (bigger sprite, +30% damage). | Leaps 6 times. |
| **II. Frost Comet** | The falling shadow, then the comet; it Freezes. | **On a Maelstrom**, the comet freezes the whirlpool into a ring of ice that shatters outward. | Three comets in a row. |
| **III. Maelstrom** | The whirlpool pulls them in, then collapses. | **Cast Riptide Lance into its eye** and the collapse becomes a **waterspout** that throws everything up and drops it (heavy, then crushing on landing). | Two whirlpools that pull toward each other. |
| **Affinity: Great Wave** (Maris) | **Art moment.** Maris's spirit raises both hands; a **wave rises from the bottom of the screen** and rolls up the whole field, with **Lio riding its crest**. | Everything is Soaked, so his next Frost Comet freezes all of it (Icebreak everywhere). | A second wave rolls back down. |

### Artificer: his machines do the work

| Art | What happens | Twist | Surged |
|---|---|---|---|
| **I. Bouncing Bomb** (replaces Bellows Bomb) | The bomb **bounces 3 times**, a small blast on each bounce and a big one at the end. | Aim it off a wall and it comes back. | Splits into 3 bombs at the last bounce. |
| **II. Ballista Turret** | The turret fires piercing bolts. | **Place two and a beam of fire joins them**: a burning tripwire across the field. | The beam pulses and Burns twice as fast. |
| **III. Chain Mines** (replaces Clockwork Mines) | Mines tossed in a line. | **Domino:** one blast sets off the next mine, and the next, in a running chain of explosions. Plan the line. | The chain loops back once. |
| **Affinity: Forge Titan** (Kara) (replaces Forge Golem) | **Art moment.** **Kara's spirit** throws him a lever; a **forge mech drops from the top of the screen** and he climbs in for 10 s. His combo becomes huge punches, his Step a rocket hop, his charge a flame breath. | A **transform** (Brawl Stars' Meg): the whole moveset changes for a while. | The mech ends by self-destructing in a huge blast. |

## 9. Costs and order of work

- **New art, small** (PixelLab effects, as before): bell, chain, ice wall, crack lines, storm,
  after-images, pin, flower, beam, comets, wave crest, mech blast.
- **New art, large:** the **Forge Titan mech** (a full sprite sheet; drawn by hand on 2026-12-28, `art/src/handdrawn/titan.py`) and the **mentor spirits**
  (one pose each, tinted, no animation beyond a fade). Spirits could be the existing portraits
  traced as glowing silhouettes.
- **Engine:** the Art moment (freeze, dim, outline, name banner), recast slots, statues, walls
  that block, delayed effects.
- **Suggested order:** the shared rules (§7) and the **Art moment** first, then **one class's full
  Art set** in the sandbox (like the Mage combo pilot), then the rest.

## Sources (Part 2)

- [Honkai: Star Rail ultimate animations can't be skipped (Ginx)](https://www.ginx.tv/en/skip-ultimate-animation)
- [Genshin Impact zoom cancel (KQM library)](https://library.keqingmains.com/combat-mechanics/tech/zoom-cancel)
- [Zenless Zone Zero combat guide (Pocket Gamer)](https://www.pocketgamer.com/zenless-zone-zero/combat-guide)
- [Zenless Zone Zero perfect dodge (ONE Esports)](https://www.oneesports.gg/zenless-zone-zero/perfect-dodge-zzz-guide/)
- [Lost Ark awakening guide (Maxroll)](https://maxroll.gg/lost-ark/resources/awakening-guide)
- [Lost Ark awakening skills (Fextralife)](https://lostark.wiki.fextralife.com/Awakening%20Skills)
- [Brawl Stars hypercharges (Mobile Matters)](https://mobilematters.gg/brawl-stars/all-hypercharges-listed)
- [Brawl Stars hypercharge interview (Pocket Gamer)](https://www.pocketgamer.com/brawl-stars/frank-keineburg-interview-hypercharge-update)
- [Brawl Stars: Meg (Brawl Stars Wiki)](https://brawlstars.fandom.com/wiki/Meg)
- [Vampire Survivors evolutions (PC Gamer)](https://pcgamer.com/vampire-survivors-evolve-weapons-evolutions-guide)
- [Hades II: Omega moves (GameLeap)](https://gameleap.com/articles/hades-2-what-are-omega-moves)
- [Hades II hexes (Mobalytics)](https://mobalytics.gg/hades-2/wiki/hexes)
- [Path of Exile 2 skills (Maxroll)](https://maxroll.gg/poe2/resources/skills-in-path-of-exile-2)
- [Diablo IV skills (Fextralife)](https://diablo4.wiki.fextralife.com/skills)
- [Sea of Stars combat (Sea of Stars Wiki)](https://seaofstars.fandom.com/wiki/Combat)
- [Impact feel: hit stop, sound and camera (University of Washington paper)](https://faculty.washington.edu/zkwen/articles/lin22features.pdf)
- [Hit pause timing (Bugnet)](https://bugnet.io/blog/how-to-use-hit-pause-to-make-impacts-feel-powerful)

God of War's axe recall and the "time stops, every cut lands at once" moment are described from
general knowledge, not from a source above.
