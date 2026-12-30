---
name: pixel-water
description: Water that is painted into the ground rather than pasted on. Covers ponds (depth tones, squashed and wobbling reflections, shore lapping, glints, ripples, leaves, lily pads, all palette-indexed on one seamless loop), coasts and lakes (a distance-to-land field giving depth bands, foam and waves rolling in), and wading. Use when drawing ponds, rivers, coasts (Saltmere, the Fogbound Road), wells or any water in the overworld or arenas.
---

# Pixel water

**Spec:** the copy prompts in https://www.spritecook.ai/blog/pixel-art-pond-water-reflections-ripples
(ponds) and https://www.spritecook.ai/blog/2d-water-shoreline-distance-field (coasts, lakes,
rivers). Wading and rings: https://www.spritecook.ai/blog/2d-trail-render-texture-snow-grass-water
(see `snow-ice-trails`). Follow `pixel-perfect`. These notes override the prompts.


## A waterfall seen from the front (`art/src/maps/cascade.py`, after the user's reference, 2026-12-31)
- An even ribbon with a white line at the lip and a dark crack at the foot was "not good". Now: the water **darkens** as it bends over the lip; strands one pixel wide,
  dark at the top, close up to white further down; puffs pop up along the foot; a wide field of pale foam breaks into lace with holes and drifts off.
- The lip and the foot are uneven, the foam is wider than the fall, boulders stand in the lip, on both sides and in the pool (each with the shoreline's white round it).
- The river is wider at the lip than above it, and falls into a pool. Nothing casts a shadow on the falling water.

## In the game now (2026-12-10)
- `game/shaders/water.gdshader` draws bands, waves and foam from the distance maps `art/src/builders/regions.py` bakes (`overworld/<area>-water.png`): the pond in Mossback Hills, the sea on the Fogbound Road. The pond's far-bank trees are baked into the map's green channel (flipped, squashed to 55%, three dark tones; the shader wobbles their rows by whole pixels, darker wins). `Scenery.Ripples` plays ripple rings and glints on a 5 s loop at new spots each loop.

## Our choices
- Every water pixel is a **tone index**. Colours are looked up once at the end, never blended.
- Palette: build the water tones from our region ramps (`WATER` in `shadow_common.py` is a dark
  shadow ramp, so lighten it for living water). The prompt's 10 hex colours are only an example.
  Ask before inventing a new ramp.
- **Bake** masks, depth and the distance field in Python (`scipy.ndimage.distance_transform_edt`)
  at art resolution. At runtime, a canvas shader writes the tones (the prompt's Godot path), and
  the palette lookup happens last.
- Coasts: keep the ±3 px wobble (without it, the bands copy the coast's stair steps), and take the
  wobble from world position so chunks match.
- No light pixels on the back bank, and no light line all round the shore.
