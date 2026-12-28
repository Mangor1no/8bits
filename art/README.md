# Art

Pixel art for *Keeper of the Light*. Most of it is drawn in code; the foes and bosses are modelled in 3D in code
(`src/lib/sculpt.py`) or built from the LPC generator's layers (see [LPC](#lpc-the-shadow-people-and-the-orcs-in-8-directions)),
and some older effects came from PixelLab (see [PixelLab pieces](#pixellab-pieces)). Every sheet is rebuilt by
`src/build.py`. Style, proportions and palettes: [`docs/characters/README.md`](../docs/characters/README.md).

```
art/
├── sprites/     game-ready sheets (1x, transparent): what the game loads. Formats: sprites/README.md
├── previews/    enlarged, labelled sheets and GIFs for review; never shipped
└── src/         the drawings, and build.py, which writes both folders above
```

## Rebuild

From `art/src` (needs Pillow):

```
python3 build.py                 # everything, a few minutes
python3 build.py hero weapons    # only some parts: hero, weapons, fx, props, cast, arts, vfx, craftpix, bosses
```

Parts that need numpy and scipy (`mobs`, `bosses`, `regions`, `reprocess`) run in Docker from the repo root:
`scripts/art regions reprocess` (the image is `docker/art/Dockerfile`).

**Re-processing with the technique skills** (`build.py reprocess`, `src/builders/reprocess.py`, after `mobs`
and `bosses`): translucent pixels (death smoke, glows) become opaque pixels thinned by a 4 × 4 Bayer
pattern, so no new colours; any ground shadow still baked into a sheet goes (the game draws them); and each
shadow and boss gets baked deaths in `sprites/enemies/deaths/`: a dissolve from the hit point with an ember
edge, and for upright shades and four-legged beasts a knockdown (RotSprite-rotated, beasts rolling onto
their backs). `previews/enemies/deaths.png` shows them.

**Day and night** (`src/builders/daynight.py`, run by the regions part after `overworld`): the cottage's ground and
props as palette rows (dusk, blue hour, night, dawn) in OKLab with lamplit window glass, and Wickhaven at Night.

**Extras** (`build.py extras`, `src/builders/extras.py`): the rune circle, the title's parallax layers, the bag's
frame and icons, the potion bottle, the sprite-stacked boat, laundry, the spider, birds and fish.

**The region areas** (`build.py regions`, `src/builders/regions.py`): a first area for each region (and the three
special ones: Concord in sepia, Wickhaven at Night, the Heart of Night), built from
the CraftPix packs: the cottage pack's grass/dirt pieces as a dual-grid autotile recoloured to the region,
a winding path, water and lava with distance fields, the packs' shadow-less props, townsfolk, roaming shadows
and a lantern post. Previews in `previews/overworld/`.

Everything in `sprites/` and `previews/` comes out of the build, apart from one hand-kept file,
`previews/hero/style-options.png` (the early style test that locked the look). Don't edit
generated files by hand: change the drawing in `src/` (or the PixelLab export) and rebuild.

## Hand-drawn creatures (Pixelorama + Skeletor)

Mobs and bosses are being redrawn by hand. Each one is a Pixelorama project in `handdrawn/<name>.pxo` (the
master), rigged with the Skeletor extension: group layers are bones, the Pose Layer shows the posed frames.
Limb poses are drawn by hand and the bones only move parts by whole pixels. `src/handdrawn/<name>.py` is the
first pass, which wrote the project; `python3 build.py handdrawn` reads every project and writes
`previews/handdrawn/`, plus the game sheet and `shadows.json` entry when the project is named after a shadow.
The gloom wolf is reworked from the CraftPix fox (needs the git-ignored pack to redo the first pass). Rules and timings: the `handdrawn-rig` skill (`.claude/skills/handdrawn-rig`).

## Effects drawn with pixelfx

The Arts' effects, the class reactions and the hits are drawn by code with
[pixelfx](https://github.com/patch-gg/pixelfx) (MIT, vendored in [`src/pixelfx/`](src/pixelfx/README.md)),
to the bar of the PixelHit *Pixel Effects Pack*: big, lit, dense effects with an additive light layer.
Our own effects are `src/pixelfx/src/fx/8bits/*.js`: most wrap a library effect in the class's
element colours (`_wrap.js`, `_pal.js`); the frost areas, the snow front, the fox
dash and the bell ring are drawn for the game's top-down camera (areas on the floor, not lines).
`python3 build.py vfx` (needs Node 18+) exports them to `sprites/fx/vfx/` (see
[sprites/README.md](sprites/README.md#fxvfx-effects-drawn-with-pixelfx)).

## CraftPix packs (the temple arena, effects)

The arena floor and some effects come from [CraftPix](https://craftpix.net/freebies/) freebie packs, picked to match
our look (the benchmark is the *Free Ruined Temple Top-Down Location* pack). Their licence lets us use and change them
in the game but not hand the raw files on, so the packs are **not in the repo**: download them (a free CraftPix account)
and unzip each into the git-ignored `vendor/craftpix/<pack>/` (`ruined-temple/`, `explosions/`, …). `python3 build.py craftpix`
then bakes only finished game art from them: `sprites/arena/`, `sprites/enemies/` and `sprites/fx/craftpix/`
([src/builders/craftpix_assets.py](src/builders/craftpix_assets.py)). Without the packs that part is skipped and the
committed sheets stay as they are.

The **Mage's Arcane effects** come from two of those freebies, recoloured to the violet Arcane ramp and given our
outline (`_mage_fx` in the same builder): the *Explosions* pack's blue orb (Ball Lightning, and its burst for
Overload), its dome burst (Rune Burst) and its lightning (Storm Rune, Tempest), and the *Pixel Magic Sprite Effects*
pack (`vendor/craftpix/magic-effects/`) puff (Blink) and pop (the shots' hits). They go to `sprites/fx/craftpix/cp-*.png` and `craftpix.json`, which the page plays like pixelfx's.
The Mage's shots (arcane bolt, spark, Lightning Lance) are drawn in `src/effects/projectiles.py`; the lightning
between enemies and the staff's charge glow are drawn by the game. No free pack has a rune circle that fits (the
cave pack's are skull pentagrams), so the runes are ours: `src/effects/runes.py` draws them (`build.py fx`) to
`sprites/fx/runes/` and `runes.json`: the big one for Storm Rune, the small one for Blink's rune and Rune Burst.


## LPC (the shadow people and the orcs, in 8 directions)

The humanoid shadows (hollow knight, Long Night shade, ink shade, snow shade, mine shade, slag imp, net wraith, silent
ghost, page wraith) and the practice orcs are built from the
[Universal LPC Spritesheet Character Generator](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)'s
layers. Clone it (a sparse checkout of `spritesheets/`, `sheet_definitions/` and `sources/` is enough) into the
git-ignored `vendor/lpc/`; `python3 build.py mobs` then composes each kind from its LPC items
(`KINDS` in [src/builders/lpc_assets.py](src/builders/lpc_assets.py)) as the generator would, wraps it in shadow (the
region's ramp, ember eyes from LPC's eye layer), scales it to Lio's size with an outline-keeping downscale
([src/builders/shrink.py](src/builders/shrink.py)) and adds the four diagonals (the front or back body, narrowed and
turned, under the side view's head). The LPC art is CC0 / CC-BY / CC-BY-SA / OGA-BY / GPL: unlike CraftPix it may be
changed and shared, but **every author must be credited**. The other shadows (the beasts, slimes, flyers, snake, crab,
scorpion, treant and scarecrow) are modelled in 3D in code (`src/builders/creatures.py`, `src/lib/sculpt.py`; it
needs numpy: `pip install pillow numpy`). The build writes the credits for the items used to
[LPC-CREDITS.md](LPC-CREDITS.md) and `sprites/enemies/lpc-credits.json`; the game's credits must show them.

## Bosses

Every boss (`docs/characters/villains-and-bosses.md` §4) faces 8 directions. `python3 build.py bosses`
([src/builders/boss_assets.py](src/builders/boss_assets.py)) builds them and packs `sprites/enemies/<boss>.png` and
`sprites/enemies/bosses.json` (cell, feet anchor, top, ground-shadow width, the 8 directions,
`{animation: [first row, frames, ms]}`), plus `previews/enemies/<boss>.gif`. Each attack animation has its strike in the
middle (the game holds the wind-up while the telegraph fills, `hitFrame` in `BOSS_FIGHT` where it differs). A boss can
have rows per stage of its fight (the Magma Drake's `<anim>2`, without its mountain; `b_<anim>`, the last Hollow Keeper without his armour; `mid_` and `small_`, Lio's Doubt). A big
boss is split over several sheets of at most ~8 MP (`<boss>-2.png`, …; the row's 4th entry names its sheet). LPC art may
be changed and redrawn (its authors stay credited): `boss_people.redraw` draws a figure 1.5x larger and crisp (Scale3x,
then each 2 x 2 block takes its most common colour), no blur and no new colours. They come from four places:

- **Drawn by hand, rigged in Pixelorama** ([handdrawn/](handdrawn), [src/handdrawn/](src/handdrawn); the
  `handdrawn-rig` skill): Gloomhound Alpha, the Thornmother and Old Mother Oak, who she was, the Shade Sentinel and the
  empty armour he leaves, the Bramblebeast and Truffle, who he was, the Mirror Knight, who leaves nobody, Shadowed Pip and
  the boy he was, the Lost Caravan and its crew, the Siren of Grey Water and Teacher
  Maris, who she was, the Bog Wyrm and the Marshmother, the Avalanche Troll and Old Grumbles, the Ice Warden and the old runner, the Black Knight, who leaves a page of the journal, the Sandshade Scorpion and the small one that it was, the Cinder Golem and the Forge Warden, the Magma Drake and Ember, the Echo of the Last Night and the Council Stone, the Long Night's Vanguard and the Banner of Concord, the Shadows of Despair and the Book, the Thornwall Sentinel and the Gate of Sylvanreach, the Codex Guardian and the Empty Pedestal, the Hollow Keeper of Chapter 21, who leaves a leaf of the journal, Lio's Doubt, in three sizes, and Lio at Sixteen, the Gloom Colossus, which was nobody but a thousand small ones, the Night Herald, in whose robe there was nobody at all, the six of the Hollow Vanguard, in the night's colours and in their own, Shadow Lio, who is made out of the Book, and the Hollow Keeper for the last time, old Aldric with a black sun behind his head. The Mirror Knight's pool, its cracks, his mirrors, their shards and the blow his shield throws back:
  The Shade Sentinel's blade as it whirls: `python3 -m handdrawn.sentinel.blade` (from `src/`) writes `sprites/enemies/sentinel-blade.png`.
  `python3 -m handdrawn.mirrorknight.glass` (from `src/`) writes `sprites/enemies/mirror-knight-{pool,cracks,mirror,shards,blow}.png`.
  Pip's candles, hands, empty blankets, BOO!, the eyes and the outlines of the shadows he throws:
  `python3 -m handdrawn.pip.things` writes `sprites/enemies/pip-{candle,hand,heap,boo,eyes}.png`, `pip-shadows.json` and
  `page/js/pip-shadows.js`. The caravan's long arms, its cargo, a lost wheel, its barrel carts, the lights it takes and MINE!:
  `python3 -m handdrawn.caravan.things` writes `sprites/enemies/caravan-{hand,sleeve,cargo,crash,wheel,cart,light,mine}.png` (how the cargo
  goes to pieces: `crash.py`). The Siren's water in three tides, her rock, her notes and the spouts under them, the wave that her flag sends out, the shade and
  the flag she swims with, the boats and their wrecks, and the voices that sing with her: `python3 -m handdrawn.siren.things`
  writes `sprites/enemies/siren-{tide,rock,note,spout,jet,splash,shade,fin,boat,wreck,choir,swell}.png`. The Bog Wyrm at full length, as it leaps and as it
  sews (`whole.py`), its holes, the heaving floor, mud wet and dry, its mouth in the floor, the marsh that cracks and fills again, lilies, and its letters:
  `python3 -m handdrawn.bogwyrm.things` writes `sprites/enemies/bog-wyrm-{leap,loop,hole,heave,burst,gob,shard,maw,swirl,marsh,lily,word}.png`.
  The Avalanche Troll rolled up, on his belly and asleep under his heap, and all of his snow (balls, heaps, powder, clods, the floor, what hangs over
  the wall, his letters): `python3 -m handdrawn.troll.things` writes
  `sprites/enemies/avalanche-troll-{ball,snowball,heap,burst,puff,angel,sleeper,cornice,far,snow,caps,clod,word}.png`.
  What the Ice Warden leaves hanging in the air, how it shatters, his block, his gate, the frost on the road and his letters:
  `python3 -m handdrawn.warden.things` writes
  `sprites/enemies/ice-warden-{lance,shard,icicle,shatter,chip,statue,spike,crag,plinth,block,word,gate,frost,rime}.png`.
  The circle that the Black Knight draws in the snow, where to stand in it and how long there still is, his black fire and the gold one, the pages of the
  journal, what is seen of him in the dark, his letters, the Frost Beacon and the peak by night: `python3 -m handdrawn.blackknight.things` writes
  `sprites/enemies/black-knight-{dial,feet,ring,flare,slash,wave,dawn,blaze,sun,flame,clang,page,word,glow,beacon,peak,snow,caps,guard}.png`.
  The lake of glass that the Scorpion's sting melts, the sheets that are left of it and how it splashes, its gobs and splinters, all of its sand (thrown up, in gusts and sweeps, the ridge over its back, holes, the funnel, the wave,
  the floor), itself seen through the glass, the burning spot and its letters: `python3 -m handdrawn.scorpion.things` writes
  `sprites/enemies/sandshade-scorpion-{glass,lake,melt,gob,gust,clap,splash,burst,puff,ridge,shade,hole,pit,wave,shard,spot,word,desert,sand,caps}.png`.
  The Golem's hall with the moulds in its floor, that floor as it breaks up, the hearth and the crucible, the anvil and its shadow, half-made swords as they cool and as they are done, the great sword and its flaws, fire,
  sparks and its letters: `python3 -m handdrawn.golem.things` writes
  `sprites/enemies/cinder-golem-{crash,rift,blaze,gush,chip,runner,forge,hall,caps,hearth,crucible,anvil,shade,sword,spin,home,piece,flame,breath,puff,clang,crack,ting,glint,gleam,shard,great,front,flaw,word}.png`.
  The Drake's crater, the lake round it, how that runs over and how it shoots up through the rock, the Beacon and the Drake asleep round it, every loose column of the floor, its lava and how it comes down, the pieces of its coat, its old tail,
  itself from 24 sides as its breath goes round, and its letters: `python3 -m handdrawn.drake.things` writes
  `sprites/enemies/magma-drake-{crater,lake,flood,beacon,coil,caps,key,stream,plunge,pool,spout,thud,whump,puff,rubble,lump,tail,shard,glint,word,spew}.png`.
  The Echo's council hall under the sea, the Listening Stone, the star that its word gathers to and how that bursts, the six who sat there and what they say, their lamps, the columns, its fist,
  the path of its arm, its medals, smoke and splinters, and its letters: `python3 -m handdrawn.echo.things` writes
  `sprites/enemies/echo-{hall,stone,knot,burst,ghost,shout,balloon,lamp,column,fist,arc,bang,medal,shard,puff,glint,word}.png`.
  The Vanguard's street by night and in the morning, its six windows and their light, one soldier of the crowd from eight sides (covered, and golden), the flood round his feet, splashes, the
  path of the banner, sparks, splinters, and its letters: `python3 -m handdrawn.vanguard.things` writes
  `sprites/enemies/vanguard-{street,dawn,window,pool,soldier,puddle,splash,crash,surge,swirl,spark,shard,glint,word}.png`.
  The square of the Shadows of Despair in six lights (`square.py`), five of the townsfolk from eight sides, Aldric's lantern, hands, moths, bits of light, smoke, his one swing, a torn page and the letters:
  `python3 -m handdrawn.despair.things` writes `sprites/enemies/despair-{floor,folk,lantern,hand,moth,glow,puff,slash,page,word}.png`.
  The Thornwall's road, overgrown and clean (`road.py`), the wall in all its states, the links of a cane, roots, its hook, the knots of its net, splinters, dust, the guard, his arrow, petals, nightingales and
  the letters: `python3 -m handdrawn.thornwall.things` writes `sprites/enemies/thornwall-{ground,wall,cane,foot,hook,knot,hole,bit,dust,guard,arrow,petal,bird,word,brier,crack}.png`.
  The Codex Guardian's vault and the two pages that lie on its floor later (`vault.py`), the pedestal, the quill, drops, blots, strokes, boot prints, the hand it writes, loose pages, the snail, moths, the holes
  they eat, the dust of its clap and the letters: `python3 -m handdrawn.codex.things` writes `sprites/enemies/codex-{ground,pedestal,quill,drop,blot,stroke,splat,print,script,leaf,dart,snail,moth,hole,dust,word}.png`.
  The Hollow Keeper's dead field with the gate, full of the Night and empty, the stars, the pieces that break off, how they are smashed, the pools they leave, his sword as it comes out of them, what
  Lio has on his back, the halves of the helm, the leaf and the letters: `python3 -m handdrawn.hollowkeeper.things` writes `sprites/enemies/keeper-21-{ground,stars,shard,smash,pool,blade,sweep,quake,load,helm,page,word}.png`.
  **Windows:** in these sheets and in his own a pixel with an alpha of one half is a hole into the Night. Game and page show the same stars there, where they stand on the field (`game/shaders/window.gdshader`,
  `kgSees` in `page/js/combat-gate.js`); `src/builders/windows.py` keeps the build from dithering them.
  The square of Wickhaven as Lio's Doubt dreams it and as it is, the banner, the table, the statue's boots, candles, the five friends as shadows, the cake, soot and fire, the windows' eyes and
  what they see, what he says to himself and how it falls, footprints, the hug and the letters: `python3 -m handdrawn.doubt.things` writes `sprites/enemies/doubt-{ground,banner,table,statue,candle,shade,cake,soot,boom,drop,eye,look,ink,step,puff,hug,word}.png`,
  and `python3 -m handdrawn.doubt.freed` draws Lio at Sixteen.
  The Eclipse Fields by night and in the light, in six gusts of wind, the small ones that the Gloom Colossus is made of, the black sun as it hangs, as it lies in the wheat and as it is struck, its hand and
  where that comes down, how the wheat lies down round it, in three sizes, the circles that stay in it, the wheat before Lio's feet, how one of them lets go, the lights, what it says, Lio's light in it, the count and the army on the horizon:
  `python3 -m handdrawn.colossus.things` writes `sprites/enemies/colossus-{field,small,sun,hand,mark,thud,plop,print,tuft,free,mote,bubble,glow,count,army}.png`. `bosses.json` has, for every one of its drawings, where its
  feet, its wrists and the black sun are (`rig`), and how far a stride takes it (`go`): the game sets its feet and lays its arms by that.
  The wall of Wickhaven and the sky behind it (two pictures, the army stands between them), the army, a soldier from eight sides, ladders, arrows, the squares they fall on, the letters of his orders, the
  portcullis and the flagstones that fly up under it, a piece of the night and the bump under it, fires, the flags of six races, the bits of his horn and its sound: `python3 -m handdrawn.herald.things` writes
  `sprites/enemies/herald-{sky,wall,army,soldier,ladder,arrow,mark,word,gate,crash,flag,night,bump,fire,pennant,shard,sound}.png`. `bosses.json` has, for every one of his drawings, where the cock's beak and his
  own head are (`rig`): the sound comes out of the one, and the words go by the other.
  The road of the Hollow Vanguard and the land beside it by night, under water and at noon, how it opens at its upper end, the six chairs and who sits in them, the letters N, O and E (of stone, of light, as a wall
  in the size of each copy of the game, and lying across the land) and their bits, shafts and the mound, the stones that fly, how the ground breaks up in two sizes, reeds, the waves and where they break, the border and its posts, the lamps and their light, the ON as it goes up, and the six lanterns: `python3 -m handdrawn.hollow.things`
  writes `sprites/enemies/hollow-vanguard-{seat,road,dome,word,chip,wall,giant,shaft,mound,rock,crash,quake,reed,wave,crest,foam,border,post,lamp,glow,lantern,light,spark}.png`. The six share one entry in `bosses.json`: the king's
  actions have plain names, those of the others begin with who it is (`dwarf_`, `orc_`, `queen_`, `chief_`, `elf_`).
  The round place of Shadow Lio, its dome as it opens, the Book as it flutters off, the Book as its pages turn black, the lines that wind round him, the two words in the ink, his black fire, his six shadows as they lie on the
  floor, get up and run (eight directions, made of his own drawings), the lantern's swing, ink that runs, blots, the six cracks and flakes of dried ink: `python3 -m handdrawn.shadowlio.things` writes
  `sprites/enemies/shadow-lio-{plaza,dome,bird,writes,lines,end,blaze,twin,whirl,stream,blot,crack,flake,name}.png`. The strokes of ink, the wet ink, his long shadows, the lanes and Lio's own shadow are
  computed (`game/shaders/ink.gdshader`, `wet.gdshader`, `sea.gdshader`, `lanes.gdshader`, `inky.gdshader`; on the page in `combat-bargain.js`). Where his cracks are in each drawing stands in `bosses.json` (`marks`), written by the rig.
  The last Hollow Keeper's hall in four lights, the eclipse and how the sun comes back, his throne with him on it and without, the throne as it is thrown, its pieces and those of his armour, his sword as it spins, the lantern on its chain, the black suns that it leaves, the
  crescents off his blade (thirty-two ways) and the gold ones off Lio's (sixteen), his small suns and the great one, frost, the eclipse that lies on the floor, the flagstones as they leap, and his end: `python3 -m handdrawn.aldric.things` writes
  `sprites/enemies/hollow-keeper-{ground,sun,throne,thrown,shard,sword,lantern,halfsun,crescent,arc,eclipse,blacksun,frost,blast,quake,end}.png`. How the hall turns from one light into another, the red areas, the lantern's way and the strokes that lie in the air are computed
  (`game/shaders/hall.gdshader`, `stroke.gdshader`, `spiral.gdshader`, `cuts.gdshader`; on the page in `combat-throne.js`).
- **Modelled in 3D** ([src/builders/boss_models.py](src/builders/boss_models.py), on `src/lib/sculpt.py`: ellipsoids,
  boxes, cylinders and limbs, rendered from any angle in flat light bands with coloured outlines):
  nobody any more; the Gloom Colossus was the last.
- **From LPC layers** ([src/builders/boss_people.py](src/builders/boss_people.py), credited in
  [LPC-CREDITS.md](LPC-CREDITS.md)): nobody any more; the Hollow Keeper of Chapter 27 was the last. All 27 bosses are
  drawn by hand now.

## PixelLab pieces

**Rules for every PixelLab generation** (checked frame by frame at 3x before anything is packed):

- **No blurry assets.** No smeared, mushy or anti-aliased frames, no motion-smear blobs, no
  half-transparent ghosting. A frame that is not clean pixel art is re-rolled or replaced.
- **No morphing on actions** (none at all is the goal). Anything carried or worn keeps its shape,
  size, colour and hand in every frame: it never vanishes, flips end for end, changes hands, floats
  free of the hand, melts into the body or changes length.

`src/pixellab/<name>.png` + `<name>.json` are effects made on PixelLab (the VFX Creator, through
the PixelLab MCP's `vfx_workbench`) and exported as they are: frames plus the anchor. They are saved
in My effects on pixellab.ai under the same title, so they can be opened there and changed. Effects
that wrap round the hero are exported with `--game-pack` around his sprite and kept as a folder
`src/pixellab/<name>/` (`manifest.json` plus the `whole`, `behind` and `front` sheets), which gives
the `-back` and `-front` sheets. An effect in parts is `<name>-start`, `<name>-loop` and
`<name>-end`, played one after the other; the sheet's frames and segments come from them. The
build only places them (`src/lib/pixellab.py`): it turns a projectile to its 16 directions, puts
each frame's anchor on the cell's. It draws nothing.

| Export | Becomes |
|---|---|
| `comet-burst` | `fx/impacts/comet-burst.png` (the Archer's Comet Draw) |
| `shield-charge-right/`; `-down/`, `-up/` | `fx/arts/shield-charge-back.png`, `-front.png`. Down and up are the side view turned a quarter turn about his body (the part can't be aimed) |
| `dawn-shield` | `fx/projectiles/dawn-shield.png` (looks the same every way: centred, not turned to a head) |
| `hallowed-ground-<start\|loop\|end>/` | `fx/arts/hallowed-ground-back.png`, `-front.png` |
| `wickhaven-stand-<start\|loop\|end>/` | `fx/arts/wickhaven-stand-back.png`, `-front.png` |
| `arrow`, `volley-arrow`, `venom-arrow`, `flare-arrow`, `piercing-shot`, `starfall-arrow`, `bolt`, `ballista-bolt`, `shadow-bolt`, `flare-bolt`, `spirit-fox` | `fx/projectiles/<name>.png`, drawn pointing right and turned to 16 directions |
| `clockwork-mine`, `bellows-bomb` | `fx/projectiles/<name>.png` (tossed in an arc: centred, not turned) |
| `cleave-<right\|down\|up>/`, `flare-slash-…/`, `dawnbreaker-cut-…/` | `fx/arts/<name>-back.png`, `-front.png`; made round his attack facing right, down and up turned a quarter turn |
| `ground-slam/`, `whirlwind/`, `blood-rush-<start\|loop>/`, `beacon-<start\|loop>/` | `fx/arts/<name>-back.png`, `-front.png` |
| `icebreak` | `fx/impacts/icebreak.png`: ice shattering (the Breaker's pillars and statues) |
| `dawn-thrust`, `starshot`, `comet-draw`, `firebrand-bolt` | `fx/projectiles/<name>.png`: the Knight's and Archer's and Artificer's full charges, the Archer's finisher, turned to 16 directions |
| `shield-bash`, `judgement`, `parry`, `avalanche-drop`, `glacier-breaker`, `crash`, `step-dust`, `fang-cross`, `shadow-step`, `bloodlet`, `starburst`, `smoke-hop`, `overheat` | `fx/impacts/<name>.png`: the other five classes' finishers, full charges, Steps, Perfect Steps and reactions (`moves` in `fx/arts.json` says which is which) |
| `fire-line` | `fx/arts/fire-line.png`: the burning strip Firebrand Bolt leaves on the ground (a loop) |
| `dawn-hook` | `fx/projectiles/dawn-hook.png`: Chain of Dawn's barbed hook of light (the engine draws the chain back to his hand), 16 directions |
| `sanctuary-bell` | `fx/arts/sanctuary-bell.png`: the bell falls (frames 0–3), lands and rings (4–9, replayed for each ring), then stands (10–13, hold the last); anchor on the ground under it |
| `ghost-shield` | `fx/arts/ghost-shield.png`: one ghostly gold shield, a loop; Wickhaven Stand sets a row of seven |
| `ice-pillar` | `fx/arts/ice-pillar.png`: Glacier Cleave's pillar rising out of the ground (hold the last frame) |
| `avalanche-front` | `fx/arts/avalanche-front.png`: a loop of rolling snow; Avalanche tiles copies every ~40 px into a front that sweeps the screen |
| `venom-flower` | `fx/arts/venom-flower.png`: Venom Bloom's flower, a loop on the ground |
| `starfall-zone`, `venom-cloud-<start\|loop\|end>`, `mine-armed-<start\|loop>`, `rend-flurry` | `fx/arts/<name>.png` |
| `arrow-hit`, `arrow-stuck`, `bolt-hit`, `light-hit`, `shadow-hit`, `flare-hit`, `pierce-hit`, `venom-hit`, `starfall-hit`, `ballista-hit`, `bomb-blast`, `mine-blast`, `slash-hit`, `smash-hit`, `fox-hit` | `fx/impacts/<name>.png` |

To use a PixelLab export for another sheet, drop it in `src/pixellab/` under the sheet's name and
give its `Projectile`, `Impact` or `Effect` the drawing `'pixellab'` instead of a draw function.

## Source map (`src/`)

| Folder | Module | What it draws |
|---|---|---|
| `lib/` | `px.py` | Pixel tools: sprites, palettes, labelled preview sheets, fonts |
| | `pixellab.py` | Reads the PixelLab exports in `pixellab/`; turns and places their frames |
| `handdrawn/lio/` | `heads.py`, `drawing.py`, `outfits.py`, `gear.py`, `poses.py`, `breaker.py`, `assassin.py`, `archer.py`, `views.py`, `sheets.py`, `order.py`, `points.py` | **The hero, drawn anew** (the Knight, the Breaker, the Assassin and the Archer so far): his head by the pixel, his body, clothes and arms, every action planned once for eight views; `order.py` finds drawings in which a blade goes through him; `points.py` says where the point of what he holds is, and where his arrows leave |
| `handdrawn/fox.py` | | The Assassin's fox: one body, eight true views, a run, a stand and a bite. It writes the drawings that the effects `fox-*` and `shade-leap` are made of |
| `hero/` | `outfits.py` | The old hero, for the stances not redone yet, and the skeleton of the companions. Facing down: the scarf and every rank's outfit |
| | `hair.py` | Bald heads in every view; the hair styles and colours drawn over them |
| | `figure.py` | The hero in 4 directions (front from `outfits.py`, side and back views), every action, the capelet and scarf; the shared skeleton, canvas and pose tools |
| | `armory.py` | The 21 class weapons and a stance per weapon type: poses, effects, where shots leave |
| | `aura.py` | The rank aura circles under his feet |
| | `power.py` | Rank power: each rank's light over the attacks, under the shots, on the hits |
| `effects/` | `projectiles.py` | Every projectile and its impact |
| | `arts.py` | The Light Arts: every Art's effects (swings, rifts, auras, the whirlpool, the wave...) and the list of what each Art plays |
| | `summons.py` | What the Arts summon: the Ballista Turret, the Forge Golem |
| `props/` | `dummy.py` | The training dummy |
| `cast/` | `companions.py` | The companions, on the hero's skeleton and actions |
| | `npc.py` | Townsfolk on the same skeleton (idle, walk, talk); Wickhaven's people |
| | `beasts.py` | Animals and riders: Flick, Biscuit, Truffle, Sal, Old Mother Oak |
| | `cleansed.py` | The cleansed creatures: those drawn by hand: Old Grumbles, the Marshmother, the Forge Warden, Ember |
| `cast/regions/` | `mossback.py`, `saltmere.py`, `frostpeak.py`, `embermines.py`, `sylvanreach.py`, `aldric.py` | Each region's people and rides |
| `builders/` | `hero_assets.py`, `weapon_assets.py`, `fx_assets.py`, `prop_assets.py`, `cast_assets.py`, `art_assets.py` | Turn the drawings into sheets and previews; `common.py` holds the shared grid and preview tools |

## Previews (`previews/`)

| Folder | What |
|---|---|
| `hero/` | `ranks.png` (every rank on its aura), `hair.png` (styles and colours), `aura.png`, `actions/<rank>.png` (every action, 4 directions), `anim/<action>.gif` (one action, every rank) |
| `weapons/` | `lineup.png` (every weapon in his hands), `<stance>.gif` (one stance, every action, shots flying) |
| `fx/` | `projectiles.png` and `.gif` (every projectile and its impact), `rank-power.png` and `.gif` (the same attacks at every rank) |
| `props/` | `training-dummy.png`, `dummy-attacks.gif` (every class hitting the dummy, at Wick and Keeper) |
| `arts/` | `<class>.gif` (each class's Light Arts used on the dummy: `knight`, `breaker`, `assassin`, `archer`, `mage`, `artificer`, `story`), `effects.png` (every Art effect), `summons.png` |
| `companions/` | `<name>.gif`: every action, 4 directions |
| `npc/` | `<region>.png` (everyone in the region), `<region>/<name>.gif` |
