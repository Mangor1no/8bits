# Sprites: what the game loads

Every sheet here is written by `art/src/build.py`: 1x, transparent PNG, frames left to right.
Previews of all of it are in [`../previews/`](../previews/).


## Colours

Every picture here is an indexed PNG with a palette of its own, as small as it can be ("Quantize your sprite to an indexed color palette", the user,
2027-01-02): **characters, townsfolk and mobs 16**, Lio's hair 6, **items 8 to 12**, **bosses, effects, floors and tilesets 32**, a whole region's ground 48 (half a
dozen tilesets in one; a screen shows about 26). What belongs together shares one palette. `scripts/art index` does it, as the last step after
whatever draws a sheet (`art/src/builders/index_assets.py`); `python3 art/src/builders/index_assets.py` checks all of them in a second. Left as they are: light that is
added to a picture (`-light`), and sheets that hold numbers (water, normals, lit windows).

## Shared rules

- **Character frames are 64 × 56.** The ground under the character, **(32, 46)**, is the anchor for
  every layer drawn with it (aura, rank power, the dummy, hit effects).
- **No ground shadows in the sheets.** The game and the preview page draw each character's shadow on
  the anchor as a multiply (a 19 × 5 pixel ellipse in `#9088B0`; skill `sprite-shadows`), so it keeps
  the ground's colours and can lift or follow a light. `hero/figure.py`'s `BAKE_SHADOW` puts it back
  for a quick look at frames on their own.
- **Directions**, one row each. Companions, people and creatures have **four**, always in this
  order: **down, left, right, up**. **The hero has eight**: those four, then **down-left, down-right,
  up-left, up-right**, each drawn for itself, none another one mirrored.
- **Companion actions**, one block of 4 rows each, in this order: idle 10, run 8, attack 8, run attack 8,
  hurt 5, death 7: 24 rows, 10 columns wide, unused cells empty.
- **Hero actions** (`src/handdrawn/lio`), 14 of them: his sheets are 20 columns wide, 7 blocks of 8 rows, two actions
  side by side in a block, the second from column 10: idle 10 + step 5, run 8 + back 8, attack 8 + third 8,
  run attack 8 + run back 8, hurt 5 + run third 8, death 7 + hold 8, cast 8 + run cast 8. The crossbow's have
  an eighth block: at the levers of the Forge Titan. There is no walk: the hero always runs.
- **Suggested frame times (ms):** idle 140, run 90, attack 80, run attack 80, hurt 100, death 140,
  cast 90.

## `hero/`

| Path | What |
|---|---|
| `full/<face>-<rank>.png` | The whole hero as a Knight with his broadsword and his face's starting hair, all in one sheet (`male-wick` … `female-keeper`): the game plays these. |
| `<stance>/base/<face>-<rank>.png` | The body and that rank's outfit: no hair, no weapon. Stances: `sword` (no class), `knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`. |
| `<stance>/hair/<style>.png` | One hair style alone, for either face and every rank. |
| `weapons/<weapon>-back.png`, `weapons/<weapon>-front.png` | All of what he holds, to be drawn behind him, and what of it is nearer than he is, to be drawn over him. No effects in it. The same for every face, rank and hair. |
| `points.json` | Where the tip of each sword or dagger, the head of each axe, hammer and staff, or the point of the arrow or bolt on each bow and crossbow is while he holds a charge, per direction, from the anchor: the star that says it is full sits there. |
| `aura/<rank>.png` | The aura circle, Blaze up: 3 frames of 64 × 56, looping, drawn under the hero at the same anchor. |
| `projectile-spawns.json` | For each ranged weapon, action and direction: the frame the shot leaves on, where its head starts (x, y in the cell) and which way it flies. The bows', the staves' and the crossbows' come from `handdrawn/lio/points.py`: the point of the arrow or bolt as it was on the string, the head of the staff as it stops. |

**Draw order:** aura → weapon back → base → hair → weapon front. Any weapon goes with
any face, rank and hair.

## `fx/`

| Path | What |
|---|---|
| `projectiles/<name>.png` | A projectile in flight, for the two that have a sheet (`dawn-hook`, `shadow-bolt`). One row per direction: 16 rows in steps of 22.5°, from east (right), clockwise on screen. The frame's centre is the projectile's position; its head is `lead` px ahead of it. |
| `impacts/<name>.png` | Played once on the point of impact, centred on it. The game plays them; the page has an effect of `vfx.json` for most of them by the same name. |
| `projectiles.json` | Per projectile: speed (tiles/s, 16 px tiles), whether it goes through, what it is for, and frame size, frames, fps and lead if it has a sheet, or `vfx`, the effect that it is. Per impact: frame size, frames, fps. |

A shot sets off at the point in `hero/projectile-spawns.json`. The page draws his arrows, his lightning and his bolts itself
(`page/js/combat-stars.js`, `combat-volt.js`, `combat-forge.js`).

### The class basics: combo, charge, Step

`fx/arts.json` also has `moves` (per stance: the three combo hits, the charge, the Step, the gauge and
the class reaction: which hero action and frames play, what is fired or played, the damage and hit
tier) and `hit_tiers` (light, heavy, crushing: the white flash, knockback, hit-stop, shake, screen
tint and damage-number size the game applies on a hit). Every stance has its set. Each combo hit and
charge has a `kind`: `shot` (projectiles from the weapon's spawn point), `melee` (a reach and an arc;
its impact plays on each enemy hit), `ground` (an impact on the ground under the target, or a set
distance ahead) or `dash` (he moves along the aim and hits what he passes). The Mage's
are pixelfx's (`volt-*`), and the bolts themselves are drawn by the page (`page/js/combat-volt.js`). So are the Artificer's
(`forge-*`; his shots, flames and fuses: `page/js/combat-forge.js`). The other classes' are named in
their `moves` (impacts placed with their anchor on the cell centre: on the target's body for hits,
on the ground for `judgement`, `avalanche-drop`, `glacier-breaker` and `step-dust`). The preview page's Combat tab plays every class (pick it in Class).

`fx/arts.json` also has `flow`: the rules every class shares (he moves at `move_while_attacking` and
`move_while_charging` of his speed, no root longer than `max_root_ms`, the Step cancels anything and
the combo carries on for `combo_carries_ms`, the Art moment's and Surge flash's lengths, the auto-aim
reach). Each stance's `step` has an `attack` (what the Step itself hits with) and each finisher may
have a `crowd` version it swaps to. Each stance's `arts` lists its four Arts (I, II, III, Affinity):
the action he plays, the effects (`vfx`), projectiles and summons used, the numbers, `does` and `surged`
(the text), `recast`/`auto_ms` for Arts with an optional second press, and `mentor` (the sheet whose
idle frame is drawn as the mentor's spirit) for the Affinity Art. The three Story Arts, which any weapon can cast, are in the page
(`STORY_ARTS` in `page/js/combat-arts.js`).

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
per direction. Frame size, anchor, directions, fps and actions are in `fx/arts.json`. All are drawn by hand
(`src/handdrawn/forge.py`, `src/handdrawn/titan.py`).

| Sheet | Frame | Actions |
|---|---|---|
| `ballista-turret.png` | 56 × 56, 8 directions | build 7, idle 4, fire 6 (the bolt leaves on frame 0, from `muzzle`), fold 4 |
| `forge-mine.png` | 32 × 32, one direction | toss 8 (it turns over), land 3, idle 8 (its eye blinks), blow 2 |
| `forge-bomb.png` | 36 × 36, one direction | spin 8 and bounce 2, each at three heats (cold iron, red-hot, white-hot); `spark` says where its fuse burns |
| `forge-charge.png` | 24 × 24, one direction | spin 8: the Scatter Charge as it flies |
| `forge-titan.png` | cut out, 8 directions | drop 7, idle 6, walk 8 (a foot lands on frames 0 and 4), punch 8, left 8 and slam 8 (the blows on frames 3, 3 and 4), breath 8 (frames 2 to 5 go round), hop 6, spent 4, bursts 4, burns 6. `titan` in `fx/arts.json` says of every drawing where it lies in the sheet, what of it is behind Lio and what before him, which of his `drive` drawings goes with it (none: -1), where he stands in it, and where its two chimneys are |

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

## `arena/` (from CraftPix, see [art/README.md](../README.md#craftpix-packs-the-temple-arena))

`temple.png`, `temple-dusk.png`: the whole arena, 240 × 304 (the page's `CB`), baked from the Ruined Temple pack:
paving worn to sand at the edges, the back wall with its foot at y = 32, banners, pots, a tree. The dusk one is the
same pixels pulled toward violet and darkened. `column-a.png`, `column-b.png` (and `-dusk`): the broken columns
drawn on the two pillar spots, their foot on the spot; on temple ground a pillar blocks only the column's 12 × 6 foot.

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

- **The shadow folk, drawn by hand** (`build.py shades`, `src/handdrawn/shades`): `long-night-shade`. All eight views are
  drawn, 18 to 28 px high. Their animations: idle, walk, attack_windup, attack, hurt, death (the smoke burns away, what they wore
  falls and stays) and some of their own. `fight` holds their HP, speed and moves for the page and the game. A sheet higher
  than 4096 px goes on in `<kind>-2.png`.
- **The people, from LPC** (`builders/lpc_assets.py`, credits in [art/LPC-CREDITS.md](../LPC-CREDITS.md)):
  `hollow-knight`, `ink-shade`, `snow-shade` (a troll), `mine-shade`, `slag-imp` (winged, horned,
  tailed), `net-wraith`, and `silent-ghost` and `page-wraith`, which float, their legs thinning into wisps. Each is LPC
  items recoloured to the region's ramp, scaled to Lio's height and given its diagonals in code.
- **The creatures, modelled in 3D** (`builders/creatures.py` on `lib/sculpt.py`: each is built of ellipsoids and
  limbs, rendered from any angle in flat light bands with coloured outlines): the slimes `murk-slime`, `cinder-slime`
  (sinks and bursts up in flame), `ink-slime`; the flyers `shadow-crow`, `ice-bat`, `ink-moth`, `drowned-lantern`;
  and `bramble-snake`, `fog-crab`, `sand-scorpion`.
- **The beasts, drawn by hand** (`handdrawn/beasts/`, with the shadow folk's tools): `gloom-wolf`, `frost-wolf`, `dusk-fox`,
  `thorn-boar`, `dusk-hare`, `rot-stag`, `rot-treant`, each with its `fight`.

**The bosses** (`build.py bosses`, see [art/README.md](../README.md#bosses)): `<boss>.png` and `bosses.json`, the
same layout: per boss its sheet, square `cell`, feet `anchor`, `top` (the empty rows above its head), `shadowW`, `dirs`
(the eight, `east` round to `north-east`) and `anims` `{animation: [first row, frames, ms]}`, a block of 8 rows each.

## `enemies/deaths/` (the re-process, `build.py reprocess`)

`<kind>-dissolve.png` for every shadow and boss (20 frames, 40 ms; one row per direction, like the kind's own
sheet) and `<kind>-knockdown.png` for upright shades (4 frames, 50 ms); who has a `fight` of his own is drawn to the end instead. They are listed
in `shadows.json` / `bosses.json` as anims with a fourth entry, the sheet: `"dissolve": [0, 20, 40,
"enemies/deaths/shadow-crow-dissolve.png"]`.

## `extras/letters.png` (names and levels over their heads, `build.py tags`)
Our own small letters: capitals 6 px high, small ones 4. Three rows of `high` + 2 px: the dark line round each letter, then the letters in white and in gold. `letters.json`: `at` gives for each letter [where its cell begins, how wide it is]; a cell has
1 px of room on both sides, and the next letter goes its width + 1 further. The same part writes `name` (ten letters at the most), `level` and `tall` (px from the feet to the top of the head) for every kind into `shadows.json`, and `tall` for everybody into
`npc/cast.json`; run it after anything that writes those two. The game draws them in `game/scripts/ui/tags.gd`, the page in `page/js/tags.js`.

## `extras/hud.png`, `extras/art-icons.png` (the HUD and the Light Arts' buttons, `build.py hud`)

- **`hud.json`**: `at`, where each piece lies on the sheet (`x, y, w, h`); `inside`, the windows in the frames that the game fills; `faces`, where Lio's head is in his own sheet; `colours`. All in one
  palette of 24 colours (`builders/hud_art.py`). An Art's button is a frame (`art-<class>` 41 × 41 px for a thumb, `tile-<class>` 30 × 30 px beside a key; `-down`, `-spent`, `-flash`, `-surge-0/1`) with its
  icon in the middle; `pip-<class>`, `pip-spent`, `pip-full` are the gauge.
- **`art-icons.json`**: `classes`, by the names of `fx/arts.json` (`knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`): `title`, `gauge`, `weapon` (30 × 30 px, for the Attack button) and four `arts`:
  `id`, `name`, `key`, `cooldown_s`, `aims` (by hand: along a `line`, at a `spot`, as a `wall`), and the icon's place, 24 × 24 px, as it is (`at`) and while it recovers (`spent`). Names and times are taken from
  `fx/arts.json`: run `build.py hud` after changing them there.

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
