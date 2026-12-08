# Sprites: what the game loads

Every sheet here is written by `art/src/build.py`: 1x, transparent PNG, frames left to right.
Previews of all of it are in [`../previews/`](../previews/).

## Shared rules

- **Character frames are 64 × 56.** The ground under the character, **(32, 46)**, is the anchor for
  every layer drawn with it (aura, rank power, the dummy, hit effects).
- **Four directions**, one row each, always in this order: **down, left, right, up**. Left is right
  mirrored.
- **Hero and companion actions**, one block of 4 rows each, in this order: idle 10, run 8, attack 8,
  run attack 8, hurt 5, death 7. That is 24 rows, 10 columns wide, unused cells empty. There is no
  walk: the hero always runs.
- **The hero has one more:** cast 8 (rows 25-28), for the Light Arts that are not a weapon move. He
  crouches, rises onto his toes with his weapon up, a ball of light gathering over his head, and
  releases it on frame index 4 (like an attack's hit) with a ring of light on the ground. Every
  stance has it. Companions keep the 24 rows.
- **Suggested frame times (ms):** idle 140, run 90, attack 80, run attack 80, hurt 100, death 140,
  cast 90.

## `hero/`

| Path | What |
|---|---|
| `full/<face>-<rank>.png` | The whole hero, plain sword and his face's starting hair, all in one sheet (`male-wick` … `female-keeper`). Handy as a reference; the game builds him from the layers below. |
| `<stance>/base/<face>-<rank>.png` | The body and that rank's outfit: no hair, no weapon. Stances: `sword` (no class), `knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`. |
| `<stance>/hair/<style>-<rank>.png` | One hair style alone, for either face. |
| `weapons/<weapon>-back.png`, `weapons/<weapon>-front.png` | The weapon behind him and in front of him, with its own effects (slash arcs, cracks, the release of a shot). The same for every face, rank and hair. |
| `power/<weapon>/<rank>.png` | Rank power over the attack and run-attack rows, from Spark up (Wick has none). Laid out like the hero sheets (28 rows). |
| `aura/<rank>.png` | The aura circle, Blaze up: 3 frames of 64 × 56, looping, drawn under the hero at the same anchor. |
| `projectile-spawns.json` | For each ranged weapon, action and direction: the frame the shot leaves on, where its head starts (x, y in the cell) and which way it flies. |

**Draw order:** aura → weapon back → base → hair → weapon front → rank power. Any weapon goes with
any face, rank and hair.

## `fx/`

| Path | What |
|---|---|
| `projectiles/<name>.png` | A projectile in flight. One row per direction: 16 rows in steps of 22.5°, from east (right), clockwise on screen. A projectile that only flies one way, or looks the same every way, has one row. The frame's centre is the projectile's position; its head is `lead` px ahead of it. |
| `impacts/<name>.png` | Played once on the point of impact, centred on it. `slash-hit` and `smash-hit` are the plain melee hits. |
| `projectiles.json` | Per projectile: frame size, frames, fps, speed (tiles/s, 16 px tiles), lead, piercing, lob height, which impact. Per impact: frame size, frames, fps. |
| `rank/<rank>-trail.png` | Rank power under any projectile the hero shoots: 16 rows × 4 frames, 64 × 64, centred on the projectile's **head**. |
| `rank/<rank>-hit.png` | Rank power over a hit: 7 frames, 64 × 64, centred on the hit. |
| `rank-power.json` | The above per rank, plus the suggested hit-stop, screen shake and damage-number size. |

The hero's sheets show only the release of a shot; the game spawns the projectile at the point in
`hero/projectile-spawns.json` and flies it itself.

### `fx/arts/`: the Light Arts

`fx/arts.json` (sheet paths relative to `fx/`) lists all 27 Arts: which hero action plays (his weapon's `attack`, `run_attack` or
the `cast`), with which weapon, and which effects, projectiles and summons go with it. Then each
effect's frame size, anchor, rows, fps and segments.

| Path | What |
|---|---|
| `arts/<name>-back.png`, `arts/<name>-front.png` | An effect round the hero, drawn under him (back) and over him (front), its anchor on his. **Swings** (`shield-charge`, `cleave`, `flare-slash`, `dawnbreaker-cut`): 192 × 160, one row per direction, played frame for frame with his attack (Shield Charge with his run attack, the game sliding him). **Avalanche Rift** (`avalanche-rift`): 224 × 224, one row per direction, from his frame index 4; the rift runs 5 tiles along his aim. **Round him** (`ground-slam`, `whirlwind`, `blood-rush`, `hallowed-ground`, `wickhaven-stand`, `beacon`): one row, starting on his frame index 4. |
| `arts/<name>.png` | An effect that is not on him: `starfall-zone` (on the ground where the arrows fall), `venom-cloud` (on the ground where the Venom Arrow hit), `maelstrom` (the whirlpool on the ground where the Mage aims), `comet-mark` (the Frost Comet's shadow and closing ring, played once over its fall), `mine-armed` (a Clockwork Mine where it landed: start, then blinking till it goes off), `rend-flurry` (over the target), `great-wave` (a breaking wave the game moves across the field, rising over its start then looping; one row per direction: its foam crest and hollow coming at you, a row of its curl side-on, its swell going away). |
| `arts/fox-step.png` | The Fox Step streak under him while he dashes: 16 directions × 4 frames, 96 × 96, centred on his anchor. |

Some effects have **segments** (`start`, `loop`, `end`): play the start once, loop while the Art
lasts, then the end. The Arts' projectiles (Dawn Shield, Riptide Lance, Frost Comet and its
comet-burst, Piercing Shot, Volley, Venom Arrow, Starfall, Bellows Bomb, the Clockwork mine (and its mine-blast), the Ballista bolt, Pack Hunt's spirit fox, the Flare arrow and bolt) are in
`fx/projectiles/` with the others.

### The class basics: combo, charge, Step

`fx/arts.json` also has `moves` (per stance: the three combo hits, the charge, the Step, the gauge and
the class reaction: which hero action and frames play, what is fired or played, the damage and hit
tier) and `hit_tiers` (light, heavy, crushing: the white flash, knockback, hit-stop, shake, screen
tint and damage-number size the game applies on a hit). Every stance has its set. Each combo hit and
charge has a `kind`: `shot` (projectiles from the weapon's spawn point), `melee` (a reach and an arc;
its impact plays on each enemy hit), `ground` (an impact on the ground under the target, or a set
distance ahead) or `dash` (he moves along the aim and hits what he passes). The Mage's
pieces: `projectiles/spray-drop.png`, `projectiles/deep-lance.png`, `impacts/breaking-spout.png`
(anchor on the ground under the target), `impacts/icebreak.png`, `impacts/tide-step.png` (anchor on
the ground where he stood or lands), `arts/tide-puddle.png` (a loop on the ground) and
`arts/deep-charge.png` (a loop over his head while he charges). The other classes' are named in
their `moves` (impacts placed with their anchor on the cell centre: on the target's body for hits,
on the ground for `judgement`, `avalanche-drop`, `glacier-breaker` and `step-dust`), plus
`arts/fire-line.png`. The preview page's Combat tab plays every class (pick it in Class).

## `summons/`

What the Arts put on the field, laid out like the townsfolk: one block of rows per action, one row
per direction (down, left, right, up). Frame size, anchor, fps and actions are in `fx/arts.json`.

| Sheet | Frame | Actions |
|---|---|---|
| `ballista-turret.png` | 48 × 48 | build 6, idle 4, fire 4 (the bolt leaves on frame 0, from `bolt_spawn`), break 6 |
| `forge-golem.png` | 64 × 64 | rise 6 (out of a molten pool), idle 4, walk 6, smash 6 (the blow on frame 2), crumble 6 |

## `companions/`

`<name>.png` for Wren, Bramble, Coralie, Thorga, Kara and Ithiel, laid out exactly like the hero's
full sheets.

## `npc/<region>/`

One sheet per person or creature, filed by region (`wickhaven`, `mossback`, `saltmere`,
`frostpeak`, `embermines`, `sylvanreach`, `aldric`, `cleansed`). One block of 4 rows per action:
idle 10, walk 8, talk 6. `wickhaven/old-mother-oak.png` is the exception: 96 × 80 frames,
anchor (48, 74), one row each for idle 8 and talk 6. Riders and large creatures use their own
frame size and anchor (see `art/src/cast/beasts.py`).

## `props/`

`training-dummy.png`: 64 × 56 frames, the foot of its post on the anchor (32, 46). Rows: idle 4,
then 6 frames each of hit-right, hit-left, hit-up and hit-down. It is knocked the way the hero faces:
it flashes white, rocks over on its springy post, wobbles back and sheds straw.
