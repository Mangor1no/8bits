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
- Tall grass in Mossback Hills and Thornwall (`Scenery.Tuft`: lean on the 2.6 Hz spring, trample to a third over 0.12 s, recover over 0.7 s, rustle). Trees in wind and reactive props are not built yet. Campfires animate (`Scenery.AnimProp`).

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
