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

## The huge maps' water, in six layers (2026-12-31, after the user's reference, the SpriteCook short "Fix boring pixel art water in 6 layers")
- `Land.water_map` in `art/src/maps/kit.py` bakes a *plan*, not a picture: R = how far from the land (up to 15 px) + 16 x which way it runs, G = what one sees there (mirrored dark, mirrored,
  the far bank's mud, its grass, near shore, lily pads, a fall), B = how far from the far bank's shade, A = water. `game/shaders/regionwater.gdshader` and `regionWater` in `page/js/region.js`
  make each pixel a number of one of 15 tones (`Land.WATER`) by the same rules, ten times a second. Change all three together.
- The layers: depth, the sky's light, the mirror (1 to 2 px of whole-pixel waver, row by row), the near shore (mud under it, laps), the far bank standing in it, drops and drifting strokes.
- Learned: dark ovals out on a lake read as stains: a slightly weaker tone with ragged ends instead. A mirrored bank narrows to a point below, straight or fanned out it is a fin. The mirror needs a
  ragged end, or it stops along a ruler. Where a stream begins in a lake both need tones between theirs. Lilies belong in the plan, or the water lies over them. Puddles under 900 px go.
- Godot takes no `TEXTURE` as a function's argument: write the `texelFetch` out.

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
