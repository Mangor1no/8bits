---
name: sprite-shadows
description: Ground shadows under characters, enemies, bosses and props. Covers the blob, drop, skewed and light-driven dynamic shadow, drawn as a multiply (never black at partial opacity), with the lift for jumps, flyers and knock-ups. Use when drawing or baking any shadow, when a sprite looks pasted on or floating, or when adding lanterns or torches that should cast shadows.
---

# Sprite shadows

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-sprite-shadows-blob-drop-skewed.
Follow `pixel-perfect`. These notes override the prompt.

## Current state (2026-12-10)
- The hero and NPC sheets **bake** the ground shadow into every frame as `rgba(10,8,12,92)`
  (`pixel_audit.py` flags it). The page also draws ellipses of `rgba(12,10,22,0.3)` and
  `rgba(14,10,22,0.6)` (`index.html` around lines 2363, 2422, 2442). Black at partial opacity greys
  the ground, adds colours, and can't lift or follow a light.
- In the game, foes already get a runtime **multiply blob** (`Actor.make_sprite` → `BLEND_MODE_MUL`,
  shade `#66708F`, `z_index -1`). The hero still uses the shadow baked into his sheets (`shadow_w 0`).
  Next: drop the baked shadow from the hero and NPC sheets and give them the blob, then add lift and
  the dynamic (light-driven) skew. Bosses already have
  a shadow width in `sprites/enemies/bosses.json`.

## Our choices
- Shade: the article's cool (0.40, 0.44, 0.60) ≈ `#66708F`, tuned toward violet.
- Blob sizes for us: about 7 × 3 px for 24 px humans, 5 × 2 for 16 px foes, the `bosses.json` width
  for bosses.
- The dynamic shadow (slant from the light's ground point) near lantern posts, Flick, and in caves,
  because light is the story. Shear the **one-colour silhouette** with the node's `skew`/`Transform2D`
  (one flat colour, so resampling adds none), drawn with `BLEND_MODE_MUL`.
- Every frame has its feet on the bottom row (no empty rows under the feet).
