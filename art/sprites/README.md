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
- **Suggested frame times (ms):** idle 140, run 90, attack 80, run attack 80, hurt 100, death 140.

## `hero/`

| Path | What |
|---|---|
| `full/<face>-<rank>.png` | The whole hero, plain sword and his face's starting hair, all in one sheet (`male-wick` … `female-keeper`). Handy as a reference; the game builds him from the layers below. |
| `<stance>/base/<face>-<rank>.png` | The body and that rank's outfit: no hair, no weapon. Stances: `sword` (no class), `knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`. |
| `<stance>/hair/<style>-<rank>.png` | One hair style alone, for either face. |
| `weapons/<weapon>-back.png`, `weapons/<weapon>-front.png` | The weapon behind him and in front of him, with its own effects (slash arcs, cracks, the release of a shot). The same for every face, rank and hair. |
| `power/<weapon>/<rank>.png` | Rank power over the attack and run-attack rows, from Spark up (Wick has none). |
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
