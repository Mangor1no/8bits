---
name: see-through-cover
description: Keeping Lio (or any actor) visible when he walks behind trees, walls, roofs or big bosses in the top-down view. Covers the behind-and-covered test and eight looks (fade, dither, dithered fade, cutout, fade circle, silhouette, outline, dithered character). Use when adding tall scenery or overworld buildings, or when the player gets lost behind something.
---

# See-through cover

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-see-through-fade-dither-cutout-silhouette.
Follow `pixel-perfect`. These notes override the prompt.

## Our choices
- The article tunes for a 20 × 36 character. Ours is 24 × 32, so scale radii by about 0.9.
- Trees and roofs: the **dither hole** (no new colours). Fade and fade circle add thousands of
  colours, so don't use them.
- Behind walls and big bosses: the **outline** look, in a colour used nowhere else (a lightened
  plum, or Flick's warm light).
- Canvas: draw the object to an offscreen canvas, punch the Bayer pattern (indexed by **world**
  pixels), then draw it. For clipped looks, use `destination-in` with the object's frame.
- Every character frame needs a 1 px clear border (check with `pixel_audit.py`), and every tall
  object needs its own sprite with its origin at its base.
