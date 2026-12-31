---
name: foliage-and-props
description: Scenery that reacts. Covers tall grass tufts that hide Lio's legs, lean away and get trampled; trees whose leaf clumps step in 1 px poses under travelling wind gusts while the trunk stays still; and props that react to the player (bush squash, lantern and sign swing, chest bump, a critter fleeing, footstep dust). Use when adding grass, trees, bushes, lanterns, signs, chests or critters to the overworld, Wickhaven or arenas.
---

# Foliage and reactive props

**Spec:** the copy prompts in https://www.spritecook.ai/blog/interactive-tall-grass-top-down-pixel-art,
https://www.spritecook.ai/blog/pixel-art-trees-wind-animation and
https://www.spritecook.ai/blog/2d-interactive-props-react-to-player. Follow `pixel-perfect`. These
notes override the prompts.

## In the game now (2026-12-10)
- **The huge maps' tall grass** (2026-12-31): `art/src/maps/grass.py` draws the sheet (`sprites/overworld/grass.png`: 4 colours x 3 heights x 4 cuts, 14 poses,
  once more under snow) and says in `lay` where it stands: a grid of 12 x 8 px cells with kind and height, the distance to the nearest camp, and the way it lies there.
  Page: `page/js/grass.js`. Game: `game/scripts/levels/meadow.gd` (chunks of 32 x 30 cells, one node per row so that Lio is sorted in between) and
  `game/shaders/tallgrass.gdshader` (picks the pose: sway, a crest that runs to the nearest camp, parted and pressed down by feet, mown, violet or green).
  Drawn anew the same day ("The grass visual is bad", reference: the SpriteCook short "Make pixel art tall grass you can walk through"): a tuft is a *goblet*, blades of whole pixels that part and stand
  upright again at the tip, a dark outline all round, a middle tone between them lower down, a solid round foot, one design in four a shade darker; hardly wider than its cell, rows 8 px apart. Dark ground and a
  frayed fringe under each patch, longer to the south. Closed patches with round lobes, each of one kind, on very calm ground. What looked bad: upright hatching, light tips as specks, overlapping tufts.
  Feet lay it flat at once; it is half up after 0.2 s, up after 0.45 s and springs (`exp(-3.6 a) cos(16.3 a)`, past where it stood).
  Learned: grass must duck for a red area *and* the rows in front of it, or the warning is hidden;
  whoever fights needs a wider opening than whoever walks; small plants and stones must not stand in it, one sees only crumbs of them. The user wants the land muted ("too vibrant"): olive, and all that grows tuned to it.
- Tall grass in Mossback Hills and Thornwall (`Scenery.Tuft`). **Trees in wind**: `regions.py` `split_tree` (watershed clumps, inside layer, still trunk) for the leafy regions; `Scenery.WindTree` steps the clumps through 1 px poses 10 times a second under six travelling gusts (`Scenery.Wind`). **Bushes** squash on entering and leaving from baked frames (`squash_frames`, `Scenery.Bush`). Campfires animate. **Lantern posts** swing on their hooks (`Scenery.Lantern`: the 0.95 swings/s spring, kicked as Lio passes, six baked RotSprite poses), the cottage's **chest** bumps (`Scenery.Chest`, 18 ticks, lid frames, dust), and Mae's **roosters** flee and come home (`Scenery.Critter`). Baked by `regions.py` `react_props`.

## Our choices
- The articles' player is 32 px tall, the same as ours, so use their distances as given.
- Trees: **bake** the clump split (watershed) in `art/src` into `trunk`, `inside` and `clump_NN`
  layers. At runtime, only offset the clumps by whole pixels, 10 poses a second.
- Bush squash and lantern swing come from **pre-drawn frames and poses** (the lantern has 6 poses),
  never runtime scaling or rotation.
- **Lantern posts** are the obvious first target: the swing, plus a light pool in hard steps (see
  `pixel-lighting`).
- Footstep dust: reuse our `step-dust` sheet on walk frames 1 and 5.
- Darker tuft shades come from stepping down our grass ramp.
