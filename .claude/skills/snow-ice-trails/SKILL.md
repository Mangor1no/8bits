---
name: snow-ice-trails
description: Winter and ground marks. Covers snow that settles in discrete stages on the ground and on sprite tops, a pond freezing from the shore inward with cracks, layered snowfall, and one trail canvas following the player that drives footprints in snow, trampled grass lanes and water rings. Use for the frost regions (FROST ramp), snow shades, Glacier boss arenas, seasonal changes, or any footprints or trails.
---

# Snow, ice and trails

**Spec:** the copy prompts in https://www.spritecook.ai/blog/2d-pixel-art-snow-and-ice and
https://www.spritecook.ai/blog/2d-trail-render-texture-snow-grass-water. Follow `pixel-perfect`.
These notes override the prompts.

## In the game now (2026-12-10)
- The Frozen Pass: a baked bare winter ground and a stage map (1% / 7% / 38% / 41%, never on the path or the ice); the snow settles over 11 s on arrival, each stage in one frame (`game/shaders/snowstage.gdshader`). Boot prints (`Scenery.Footprints`) on his run's contact frames where the snow has settled: dent, wall, lip, deep while new. The ice pond, snowfall. Grass lanes come from each tuft's own trampling (`Scenery.Tuft`, the tall-grass recipe) and prints are decals, so no shared trail canvas is needed; no area has water Lio can wade, so there are no step rings.

## Our choices
- Snow and ice tones come from `FROST` and `PALE` (`shadow_common.py`), not the prompt's hexes.
- **Bake** a stage per pixel in Python. At runtime, switch stages in one frame (no fades). The
  winter light becomes palette rows (see `pixel-lighting`), not a live blend.
- Tile-based ground bakes in world pixels with a world-position hash, so tile copies don't snow
  the same way.
- The trail canvas is a small `Uint8Array` that follows Lio and shifts by how far it moved. Our walk
  cycle's contact frames place the boot dots.
- Snowy arenas (avalanche troll, Glacier) can use footprints and snowfall right away.
