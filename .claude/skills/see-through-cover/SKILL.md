---
name: see-through-cover
description: Keeping Lio (or any actor) visible when he walks behind trees, walls, roofs or big bosses in the top-down view. Covers the behind-and-covered test and eight looks (fade, dither, dithered fade, cutout, fade circle, silhouette, outline, dithered character). Use when adding tall scenery or overworld buildings, or when the player gets lost behind something.
---

# See-through cover

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-see-through-fade-dither-cutout-silhouette.
Follow `pixel-perfect`. These notes override the prompt.

## In the game now (2026-12-10)
- Every prop 40 px or taller gets `game/shaders/seethrough.gdshader` (the dither hole, Bayer indexed by world pixels, eased over 0.2 s); `overworld.gd` switches it on when Lio's feet are behind the prop's base and inside its width.
- Bosses (2026-12-22): Lio's **outline** in warm light (`game/shaders/outline.gdshader`), a child of the boss's sprite with
  `clip_children`, so it shows only where the boss hides him (`Boss._process`). On the preview page, too (`cbShows`, 2026-12-24). On the Avalanche
  Troll's snow the pale line was lost: a deeper gold there (`ffa030`).

## Our choices
- The article tunes for a 20 × 36 character. Ours is 24 × 32, so scale radii by about 0.9.
- Trees and roofs: the **dither hole** (no new colours). Fade and fade circle add thousands of
  colours, so don't use them.
- Behind walls and big bosses: the **outline** look, in a colour used nowhere else (a lightened
  plum, or Flick's warm light).
- Godot: a shader on each tall prop discards pixels by the Bayer pattern (indexed by **world**
  pixels). The clipped looks use `clip_children` as in the prompt. Props are `Level.prop()` sprites
  in the y-sorted `world`, with their origin at their base.
- Every character frame needs a 1 px clear border (check with `pixel_audit.py`), and every tall
  object needs its own sprite with its origin at its base.
