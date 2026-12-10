---
name: procedural-animation
description: Motion computed at runtime and redrawn as crisp pixels. Covers IK legs that find the ground (crabs, scorpions, spiders, many-legged bosses), Verlet cloth for capes, scarves and laundry, liquid sloshing in a bottle, boids for flocks of birds and schools of fish, and sprite stacking for fake-3D props. Use when a baked animation can't react (feet floating over steps, a scarf snapping on a turn, potions moving like blocks) or for ambient life in the overworld.
---

# Procedural animation

**Spec:** the copy prompts in https://www.spritecook.ai/blog/procedural-leg-animation-pixel-art-ik,
https://www.spritecook.ai/blog/2d-cape-cloth-physics-verlet-pixel-art,
https://www.spritecook.ai/blog/pixel-art-potion-liquid-slosh,
https://www.spritecook.ai/blog/boids-flocking-birds-fish-2d-game and
https://www.spritecook.ai/blog/sprite-stacking-pixel-art. Follow `pixel-perfect`. These notes
override the prompts.

## In the game now (2026-12-10)
- **Boids** (`Scenery.Flock`): 14 birds over Mae's meadow, 10 fish in the Mossback pond (kept to its water, fleeing Lio at the edge); separation / alignment / cohesion, a goal on a smooth swing, facing held 12 ticks.
- **Verlet cloth** (`Scenery.Laundry`): a heavy rope between poles in Mae's yard with a quilt and a sheet as 9 x 9 grids of 3 px; links fixed in place pass by pass, minimum-only diagonals, settled 300 steps before play, stepped at 1/120 s, pushed by Lio and the gusts.
- **IK legs** (`Scenery.Spider`): cave spiders in the Ember Mines; two alternating groups (never both up in the test), 0.19 s steps landing speed x 0.19 + 0.6 x step radius ahead, knees by two-bone IK with a fixed bend side.
- **Potion slosh** (`Bag.Potion`): potions in the bag lean and bob on the two springs from the window's motion, keep their pixel count, flat below half a pixel.
- **Sprite stacking**: `art/src/builders/extras.py` builds a boat from 18 slices and bakes it at 16 headings (RotSprite per slice, squash 0.75, one outline); `Scenery.Boat` sails the Fogbound Road's coast.

## Our choices
- Simulate in floats at a fixed step (1/60 s, or 1/120 s for cloth), draw from points rounded to
  whole pixels, and redraw the plum outline after filling.
- **IK legs**: our crab and scorpion foes (`creatures.py`) and many-legged bosses. The arenas
  are top-down, so "ground" means the walkable area: sample the collision map instead of raycasting.
  Body tilt uses **baked** rotation frames.
- **Verlet cloth**: **Lio's scarf** (his signature shape). The article's player is 46 px tall, so
  scale by 0.7. Mirror the chain on a turn. With 8 directions, the scarf draws behind the body
  facing down and in front facing up.
- **Potions**: the inventory, shops and Beacons in jars. Drive the lean from acceleration, and keep
  the flat zone.
- **Boids**: birds over the overworld, fish in ponds. Sprites of about 10–11 px drawn in code in the
  scene's colours.
- **Sprite stacking**: per-slice runtime rotation breaks `pixel-perfect`, so **bake** 16–32 headings
  in Python and outline the finished image once.
