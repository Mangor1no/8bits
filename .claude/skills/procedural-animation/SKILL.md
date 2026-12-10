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
