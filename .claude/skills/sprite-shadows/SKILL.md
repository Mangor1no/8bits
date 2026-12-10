---
name: sprite-shadows
description: Ground shadows under characters, enemies, bosses and props. Covers the blob, drop, skewed and light-driven dynamic shadow, drawn as a multiply (never black at partial opacity), with the lift for jumps, flyers and knock-ups. Use when drawing or baking any shadow, when a sprite looks pasted on or floating, or when adding lanterns or torches that should cast shadows.
---

# Sprite shadows

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-sprite-shadows-blob-drop-skewed.
Follow `pixel-perfect`. These notes override the prompt.

## Known problem (2026-12-10)
- The hero and NPC sheets **bake** the ground shadow into every frame as `rgba(10,8,12,92)`
  (`pixel_audit.py` flags it). The page also draws ellipses of `rgba(12,10,22,0.3)` and
  `rgba(14,10,22,0.6)` (`index.html` around lines 2363, 2422, 2442). Black at partial opacity greys
  the ground, adds colours, and can't lift or follow a light.
- Fix: draw shadows at runtime with `globalCompositeOperation = 'multiply'` and one fixed shade,
  on the ground, behind the sprite, then drop the baked shadow from the sheets. Bosses already have
  a shadow width in `sprites/enemies/bosses.json`.

## Our choices
- Shade: the article's cool (0.40, 0.44, 0.60) ≈ `#66708F`, tuned toward violet.
- Blob sizes for us: about 7 × 3 px for 24 px humans, 5 × 2 for 16 px foes, the `bosses.json` width
  for bosses.
- The dynamic shadow (slant from the light's ground point) near lantern posts, Flick, and in caves,
  because light is the story. Shear the **one-colour silhouette** with `setTransform` (no new
  colours), then multiply.
- Every frame has its feet on the bottom row (no empty rows under the feet).
