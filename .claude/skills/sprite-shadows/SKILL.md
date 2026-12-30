---
name: sprite-shadows
description: Ground shadows under characters, enemies, bosses and props. Covers the blob, drop, skewed and light-driven dynamic shadow, drawn as a multiply (never black at partial opacity), with the lift for jumps, flyers and knock-ups. Use when drawing or baking any shadow, when a sprite looks pasted on or floating, or when adding lanterns or torches that should cast shadows.
---

# Sprite shadows

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-sprite-shadows-blob-drop-skewed.
Follow `pixel-perfect`. These notes override the prompt.

## Current state (2026-12-10)
- The sheets carry **no** ground shadow any more (`hero/figure.py` `BAKE_SHADOW = False`, also
  used by `cast/beasts.py`). The game draws a multiply blob for Lio, foes and townsfolk
  (`Actor.make_shadow`, `BLEND_MODE_MUL`, shade `#9088B0`, 19 × 5 for people, `z_index -1`). The
  preview page draws the same with `groundShadow()` in `page/js/core.js`.
- The page's foe, small-creature and in-air shadows use `groundShadow()` too.
- Lift: fliers hover ~10 px over a shadow 30% smaller and lighter (`foe.gd`). Dynamic skew: in the dark
  areas, near a fire or crystal, Lio's shadow is his own silhouette (`game/shaders/silhouette.gdshader`)
  sheared away from the light by the skill's `light_skew` rule (`overworld.gd` `_light_skew`). Bosses already have
  a shadow width in `sprites/enemies/bosses.json`.
- A boss on four legs also has `shadowL`: its shadow is an ellipse along its body, turned with it and as flat as its paws
  are drawn (`Actor.footprint` in the game, `beastShadow()` in `page/js/core.js`). A round blob made it look pinned.
- **Huge maps** (2026-12-30, "The houses are still flat", "trees and other stuff too"): the sun's shadows are baked as a layer of their own
  (`Land.shade` in `art/src/maps/kit.py`). **They fall straight towards the viewer, never to a side** ("too harsh and too right" sided, then "I want the shadow to
  face forward the pov"): 0.20 px per px of height by day, 0.38 in the afternoon, and all of it slid back under the thing by 0.09 of its height (`BACK`; "Maybe
  push the shadow to behind a little bit more"), so that a tree's pool lies mostly behind the trunk and a house has only a slim band in front. The look is the user's reference: a light, flat tone (it measured 0.78 of
  the ground, 0.73 right at the foot), a crisp edge, and under a tree a flat leafy pool, nine tenths as wide as its crown, with the trunk in its front half.
  Ours: one multiply, `#8c86ae`, at 47 %, 60 % at the foot, 34 % for what is thin (posts, flowers).
  - A picture laid down flat gives a paper cut-out, so each thing has a body: `form='round'` (an ellipse for each of its rows; a crown on a trunk gets the
    pool), `'flat'` (fences, boards, washing), a number (so many px deep: stalls, crates), `box` (houses, walls: every column of the picture throws its
    own, so a gable's shadow ends in a point). A round body begins behind its lowest pixel (`lift`), or the shadow hangs loose under it.
  - The things are lit the same way: left and right alike, bright on top (`houses.py`, `flora.py`). On a house a shade keeps 60 % of what it was drawn with (`SOFT`).
  - **Every dark spot on the ground must belong to something that stands there** ("Why are there some darker parts on the ground? I don't think it's the
    shadow"). Drifting cloud shadows were stains, islands of dark grass beside a tree looked like its shadow, dark waves in the earth like dirt: all gone.
    The ground varies by lighter patches only. Only a real wood has a floor of its own, a little darker (`ground.edges`, `L.wooded`).

## Our choices
- Shade: the article's cool (0.40, 0.44, 0.60) ≈ `#66708F`, tuned toward violet.
- Blob sizes for us: about 7 × 3 px for 24 px humans, 5 × 2 for 16 px foes, the `bosses.json` width
  for bosses.
- The dynamic shadow (slant from the light's ground point) near lantern posts, Flick, and in caves,
  because light is the story. Shear the **one-colour silhouette** with the node's `skew`/`Transform2D`
  (one flat colour, so resampling adds none), drawn with `BLEND_MODE_MUL`.
- Every frame has its feet on the bottom row (no empty rows under the feet).
