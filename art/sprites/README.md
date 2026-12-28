# Sprites: what the game loads

Every sheet here is written by `art/src/build.py`: 1x, transparent PNG, frames left to right.
Previews of all of it are in [`../previews/`](../previews/).

## Shared rules

- **Character frames are 64 × 56.** The ground under the character, **(32, 46)**, is the anchor for
  every layer drawn with it (aura, rank power, the dummy, hit effects).
- **No ground shadows in the sheets.** The game and the preview page draw each character's shadow on
  the anchor as a multiply (a 19 × 5 pixel ellipse in `#9088B0`; skill `sprite-shadows`), so it keeps
  the ground's colours and can lift or follow a light. `hero/figure.py`'s `BAKE_SHADOW` puts it back
  for a quick look at frames on their own.
- **Directions**, one row each. Companions, people and creatures have **four**, always in this
  order: **down, left, right, up**. **The hero has eight**: those four, then **down-left, down-right,
  up-left, up-right** (three-quarter views; the left ones are the right ones mirrored, but not the
  Knight's: his eight are drawn each for itself).
- **Hero and companion actions**, one block of rows each (8 for the hero, 4 for companions), in this
  order: idle 10, run 8, attack 8, run attack 8, hurt 5, death 7. Companions: 24 rows, 10 columns
  wide, unused cells empty. There is no walk: the hero always runs.
- **The hero has one more action:** cast 8, so his sheets are 7 blocks of 8 rows (56 rows), for the
  Light Arts that are not a weapon move. He
  crouches, rises onto his toes with his weapon up, a ball of light gathering over his head, and
  releases it on frame index 4 (like an attack's hit) with a ring of light on the ground. Every
  stance has it. Companions keep the 24 rows.
- **The Knight, the Breaker, the Assassin and the Archer are drawn anew** (2026-12-28, `src/handdrawn/lio`; the other classes follow) and have 14
  actions: `knight/`, `heavy/`, `daggers/`, `bow/`, their fifteen weapons in `weapons/` and `full/` are 20 columns wide, 7 blocks of 8 rows,
  two actions side by side in a block, the second from column 10: idle 10 + step 5, run 8 + back 8,
  attack 8 + third 8, run attack 8 + run back 8, hurt 5 + run third 8, death 7 + hold 8, cast 8 + run cast 8.
- **Suggested frame times (ms):** idle 140, run 90, attack 80, run attack 80, hurt 100, death 140,
  cast 90.

## `hero/`

| Path | What |
|---|---|
| `full/<face>-<rank>.png` | The whole hero as a Knight with his broadsword and his face's starting hair, all in one sheet (`male-wick` … `female-keeper`): the game plays these. |
| `<stance>/base/<face>-<rank>.png` | The body and that rank's outfit: no hair, no weapon. Stances: `sword` (no class), `knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`. |
| `<stance>/hair/<style>-<rank>.png` | One hair style alone, for either face. That of the Knight, the Breaker, the Assassin and the Archer goes with every rank: `<stance>/hair/<style>.png`. |
| `weapons/<weapon>-back.png`, `weapons/<weapon>-front.png` | The weapon behind him and in front of him, with its own effects (slash arcs, cracks, the release of a shot). The same for every face, rank and hair. |
| `power/<weapon>/<rank>.png` | Rank power over the attack and run-attack rows, from Spark up (Wick has none). Laid out like the hero sheets (56 rows). Not for the Knight, the Breaker, the Assassin and the Archer: their rank is in the light of their effects. |
| `points.json` | The Knight, the Breaker, the Assassin and the Archer: where the tip of each sword or dagger, the head of each axe and hammer, or the point of the arrow on each bow is while he holds a charge, per direction, from the anchor: the star that says it is full sits there. |
| `aura/<rank>.png` | The aura circle, Blaze up: 3 frames of 64 × 56, looping, drawn under the hero at the same anchor. |
| `projectile-spawns.json` | For each ranged weapon, action and direction: the frame the shot leaves on, where its head starts (x, y in the cell) and which way it flies. The bows' come from `handdrawn/lio/points.py`: the point of the arrow as it was on the string. |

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
| `arts/<name>.png` | An effect that is not on him: `starfall-zone` (on the ground where the arrows fall), `venom-cloud` (on the ground where the Venom Arrow hit), `mine-armed` (a Clockwork Mine where it landed: start, then blinking till it goes off), `rend-flurry` (over the target). The Mage's effects are CraftPix's, in `craftpix/` (`craftpix.json`). |
| `arts/fox-step.png` | The Fox Step streak under him while he dashes: 16 directions × 4 frames, 96 × 96, centred on his anchor. |

Some effects have **segments** (`start`, `loop`, `end`): play the start once, loop while the Art
lasts, then the end. The Arts' projectiles (Dawn Shield, Piercing Shot, Volley, Venom Arrow, Starfall, Bellows Bomb, the Clockwork mine (and its mine-blast), the Ballista bolt, Pack Hunt's spirit fox, the Flare arrow and bolt) are in
`fx/projectiles/` with the others.

### The class basics: combo, charge, Step

`fx/arts.json` also has `moves` (per stance: the three combo hits, the charge, the Step, the gauge and
the class reaction: which hero action and frames play, what is fired or played, the damage and hit
tier) and `hit_tiers` (light, heavy, crushing: the white flash, knockback, hit-stop, shake, screen
tint and damage-number size the game applies on a hit). Every stance has its set. Each combo hit and
charge has a `kind`: `shot` (projectiles from the weapon's spawn point), `melee` (a reach and an arc;
its impact plays on each enemy hit), `ground` (an impact on the ground under the target, or a set
distance ahead) or `dash` (he moves along the aim and hits what he passes). The Mage's
pieces: `projectiles/arcane-bolt.png`, `projectiles/arcane-spark.png`, `projectiles/lightning-lance.png`
(drawn in code), from `runes/`: `rune-s` (the rune he leaves, and Rune Burst's flash), and from `craftpix/`: `cp-rune-burst` (the finisher, on the ground under the target),
`cp-blink` (where he Blinks from and to), `cp-arcane-pop`
(the shots' hits) and `cp-arcane-burst` (Overload); the staff's charge glow is drawn by the game. The other classes' are named in
their `moves` (impacts placed with their anchor on the cell centre: on the target's body for hits,
on the ground for `judgement`, `avalanche-drop`, `glacier-breaker` and `step-dust`), plus
`arts/fire-line.png`. The preview page's Combat tab plays every class (pick it in Class).

`fx/arts.json` also has `flow`: the rules every class shares (he moves at `move_while_attacking` and
`move_while_charging` of his speed, no root longer than `max_root_ms`, the Step cancels anything and
the combo carries on for `combo_carries_ms`, the Art moment's and Surge flash's lengths, the auto-aim
reach). Each stance's `step` has an `attack` (what the Step itself hits with) and each finisher may
have a `crowd` version it swaps to. Each stance's `arts` lists its four Arts (I, II, III, Affinity):
the action he plays, the effects, projectiles and summons used, the numbers, `does` and `surged`
(the text), `recast`/`auto_ms` for Arts with an optional second press, and `mentor` (the sheet whose
idle frame is drawn as the mentor's spirit) for the Affinity Art. New effects for them:
`projectiles/dawn-hook.png`, `arts/sanctuary-bell.png`, `arts/ghost-shield.png`, `arts/ice-pillar.png`,
`arts/avalanche-front.png` and `arts/venom-flower.png`.

### `fx/vfx/`: effects drawn with pixelfx

Every Art's big effect, the class reactions and the hits are drawn by code with pixelfx
([`src/pixelfx/`](../src/pixelfx/), MIT) and exported by `python3 build.py vfx`. Each effect has up to
three sheets, laid out alike (a grid of `cols` frames per row, `rows_per_dir` rows per direction):

| Path | What |
|---|---|
| `vfx/<name>-back.png` | What goes behind characters (the far half of rings, floor frost, back crystals). |
| `vfx/<name>-front.png` | What goes in front of them. |
| `vfx/<name>-light.png` | Its light, kept at half size (`light_scale`): draw it scaled up and smoothed, **added** over the finished scene (canvas `lighter`, an additive blend in an engine). Premultiplied, it is the light itself. |

`fx/vfx.json` gives each effect its `frame` size, `anchor` (on the ground under it), `frames`, `fps`,
`loop`, `dirs` (null, or eight directions drawn from facing right: right, down-right, down,
down-left, left, up-left, up, up-right), `cols`, `rows_per_dir`, `light_scale` and `cues` (seconds into
the effect when something happens, e.g. `hit`). An effect that is cut short fades over its last 4
frames. The game dims the field while an Art plays, so their light reads.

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

`npc/cast.json` lists every sheet here and every companion: name, region, frame size, feet anchor,
directions and `anims` `{animation: [first row, frames, ms]}` (the game's character showcase reads it).
One sheet per person or creature, filed by region (`wickhaven`, `mossback`, `saltmere`,
`frostpeak`, `embermines`, `sylvanreach`, `aldric`, `cleansed`). One block of 4 rows per action:
idle 10, walk 8, talk 6. `wickhaven/old-mother-oak.png` is the exception: 96 × 80 frames,
anchor (48, 74), one row each for idle 8 and talk 6. Riders and large creatures use their own
frame size and anchor (see `art/src/cast/beasts.py`).

## `arena/` (from CraftPix, see [art/README.md](../README.md#craftpix-packs-the-temple-arena-the-orcs))

`temple.png`, `temple-dusk.png`: the whole arena, 240 × 304 (the page's `CB`), baked from the Ruined Temple pack:
paving worn to sand at the edges, the back wall with its foot at y = 32, banners, pots, a tree. The dusk one is the
same pixels pulled toward violet and darkened. `column-a.png`, `column-b.png` (and `-dusk`): the broken columns
drawn on the two pillar spots, their foot on the spot; on temple ground a pillar blocks only the column's 12 × 6 foot.

## `fx/runes/`: the Mage's rune circles (drawn in code)

Drawn by `src/effects/runes.py` (no free pack has one that fits) and listed in `fx/runes.json` in `vfx.json`'s
format, each with a `back` sheet (on the floor, under everyone) and a `light` sheet (a soft glow added on top); the
anchor is the circle's middle on the floor. A circle seen from above (0.6 as tall as wide): an outer ring with a
dark edge and four nodes, a band of glyphs, an inner ring, a hexagram and a bright heart. `rune` (64 wide, Storm
Rune) and `rune-s` (44 wide, Blink's rune and Rune Burst's flash), each as `-draw` (traces itself on, 0.33 s; it
doesn't fade at its end, the loop takes over), the plain name (turning: nodes round, hexagram the other way, a light
along the glyphs; loops), `-hot` (`rune` only: every glyph flickering white just before it goes off), `-fire`
(white, then spreading and fading, the glyphs floating up) and `-out` (fading away).

## `fx/craftpix/` (from CraftPix)

Two effects from the *11 Free Pixel Art Explosion Sprites* pack, halved to our scale (each 2 × 2 block becomes its
commonest colour, so it stays pixel art) and listed in `fx/craftpix.json` in `vfx.json`'s format; the page plays them
like the pixelfx ones (`page-data.js` merges both). `cp-bomb` (Circle_explosion): the Bouncing Bomb's last, big
blast. `cp-venom-burst` (Explosion_gas_circle, pulled to our venom green): Venom Bloom's contagion when an
Envenomed enemy dies. The small bounces and every other effect stay pixelfx.

## `enemies/` (every foe faces 8 ways)

Every foe's sheet has one row per animation **per direction**, the eight directions in the order
`right, down-right, down, down-left, left, up-left, up, up-right` (the game picks the nearest of the eight).

`orc.png` (the plain orc) and `orc-big.png` (the big foe), the arena's practice foes, built from LPC layers in their own
colours (`build.py mobs`, `lpc_assets.ORCS`): 64 × 64 cells, the feet on the anchor (32, 43). Blocks of 8 rows: idle 4,
walk 8, attack 8 (0-1 wind-up, held while the telegraph fills, 2-7 the swing once it lands), hurt 6, death 8.

**The shadows** (`build.py mobs`; one archetype each, `docs/systems/combat.md` §5). `shadows.json` gives per kind the
sheet, its square `cell`, the feet `anchor`, `dirs` (the eight), `anims` `{animation: [first row, frames, ms]}` and
`eyes` (`[animation][direction][frame]` = the ember pixels, which the game flares as a Rusher winds up). Animations:
idle, run or walk (fly for flyers), attack (the hit lands in its middle; a Caster's burst: 1 sunk, 2 rising, 3+ the
burst), hurt 4 (a flash and a shake) and death (it falls, then comes apart into smoke). The smoke curling off them,
the Elite's violet aura, the ground shadow and a flyer's height are drawn by the game. Every kind keeps the ember
eyes and a dark coloured outline, but has its own shape and colours, so no two read alike.

- **The people, from LPC** (`builders/lpc_assets.py`, credits in [art/LPC-CREDITS.md](../LPC-CREDITS.md)):
  `hollow-knight`, `long-night-shade`, `ink-shade`, `snow-shade` (a troll), `mine-shade`, `slag-imp` (winged, horned,
  tailed), `net-wraith`, and `silent-ghost` and `page-wraith`, which float, their legs thinning into wisps. Each is LPC
  items recoloured to the region's ramp, scaled to Lio's height and given its diagonals in code.
- **The creatures, modelled in 3D** (`builders/creatures.py` on `lib/sculpt.py`: each is built of ellipsoids and
  limbs, rendered from any angle in flat light bands with coloured outlines): the four-legged `gloom-wolf`,
  `frost-wolf`, `dusk-fox`, `thorn-boar`, `dusk-hare` (it hops), `rot-stag`; the slimes `murk-slime`, `cinder-slime`
  (sinks and bursts up in flame), `ink-slime`; the flyers `shadow-crow`, `ice-bat`, `ink-moth`, `drowned-lantern`;
  and `bramble-snake`, `fog-crab`, `sand-scorpion`, `rot-treant` and `shadow-scarecrow` (it hops on its pole).

**The bosses** (`build.py bosses`, see [art/README.md](../README.md#bosses)): `<boss>.png` and `bosses.json`, the
same layout: per boss its sheet, square `cell`, feet `anchor`, `top` (the empty rows above its head), `shadowW`, `dirs`
(the eight, `east` round to `north-east`) and `anims` `{animation: [first row, frames, ms]}`, a block of 8 rows each.

## `enemies/deaths/` (the re-process, `build.py reprocess`)

`<kind>-dissolve.png` for every shadow and boss (20 frames, 40 ms; one row per direction, like the kind's own
sheet) and `<kind>-knockdown.png` for upright shades and four-legged beasts (4 frames, 50 ms). They are listed
in `shadows.json` / `bosses.json` as anims with a fourth entry, the sheet: `"dissolve": [0, 20, 40,
"enemies/deaths/gloom-wolf-dissolve.png"]`.

## `overworld/` (areas)

`<area>.json` per area (`mae-house` from `build.py overworld`, the regions from `build.py regions`), and
`areas.json`, the list the lantern posts travel between. An area: `size`, `ground`, `props_sheet`, `props`
(`rect` in the sheet, `pos` top-left, `base` line for y-sorting, `blocks`, `shadow` width, optional `anim`),
`blocks`, `spawns`, `post`, `people` (cast.json entries plus `pos` and `dir`), `foes` (`kind`, `pos`), and
when present `water` (`map`: distance to land / 32 in red, water in alpha; `colours`: deep, mid, shallow,
shoal, wave, foam; a pond's green channel holds its baked reflections, tone x 60), `lava` (`index`: ring
start, row, length in R, G, B; `ramp`), `tufts`, `lights` (`[x, y, radius, colour]`), `dark`, `fog` (fog of
war), `weather`, `snow_stages` (`bare` ground, `stage` map in red, `at_s`), `times` (the cottage's palette rows:
`rows`, `ground`, `props`, `seconds`) or `fixed_time`. A prop may carry `wind` (`trunk`, `inside`, `clumps`:
rect, offset, weight) or `squash` (five frames). `areas.json` gives each area's three `bosses` (its lairs).

## `props/`

`training-dummy.png`: 64 × 56 frames, the foot of its post on the anchor (32, 46). Rows: idle 4,
then 6 frames each of hit-right, hit-left, hit-up and hit-down. It is knocked the way the hero faces:
it flashes white, rocks over on its springy post, wobbles back and sheds straw.
