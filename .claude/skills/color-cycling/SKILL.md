---
name: color-cycling
description: Palette-index colour cycling, the classic way to make lava, slag seams, molten falls, glowing runes, beacon light, waterfalls and conveyor-like flows move without redrawing frames or blending colours. Use when anything should flow or shimmer in place (the slag region, forges, mines, the Great Lantern) or when a looping animation would need too many frames.
---

# Colour cycling

**Spec:** the copy prompt in https://www.spritecook.ai/blog/pixel-art-lava-color-cycling.
Follow `pixel-perfect`. These notes override the prompt.

## Our choices
- Colours: build the rings from `SLAG` (`shadow_common.py`: black crust glowing at the seams) and
  the ember colours, not the prompt's lava hexes.
- **Bake** the index map (R = start, G = ramp row, B = ring length, A = cycles) and the ramp table
  in Python as lossless PNGs. At runtime, decode them once into typed arrays, then on each new step
  (12 a second) write the looked-up colours into an `ImageData`.
- Use the non-negative ring formula `(start + ring − step % ring) % ring`. Ring lengths must divide
  the loop length.
- Other uses here: Beacon and lantern flames, rune circles pulsing (`src/effects/runes.py`), slag
  bosses' seams, waterfalls in a water ramp.
