---
name: pixel-lighting
description: Lighting that keeps the palette. Covers day, dusk, blue hour, night and dawn through a per-colour lookup table (no grey overlay); torchlight, lantern posts, fog of war and enemy line of sight by recursive shadowcasting in hard light bands; normal maps generated from a sprite's outline; and lit props. Use for the day/night cycle, the Long Night, darkness pools being cleansed, lantern posts and Flick's light, caves and mines, and stealth or vision.
---

# Pixel lighting

**Spec:** the copy prompts in https://www.spritecook.ai/blog/pixel-art-day-night-cycle-color-lookup-table,
https://www.spritecook.ai/blog/2d-shadowcasting-torchlight-fog-of-war and
https://www.spritecook.ai/blog/pixel-art-normal-maps-from-outline. Follow `pixel-perfect`. These
notes override the prompts.

## In the game now (2026-12-10)
- **Day and night**: `art/src/builders/daynight.py` bakes the cottage's ground and props at dusk, blue hour, night and dawn (OKLab; night is the skill's formula; window glass lamplit), the game steps through the rows (`overworld.gd` `_time_of_day`), and `game/shaders/flash.gdshader` (`tod`) shifts characters the same way. Wickhaven at Night holds the night row.
- **Shadowcasting** (`Scenery.LightMap`): recursive shadowcasting on 2 px cells, 6 hard bands, the feet of tall props as walls, fixed lights (fires, lava, crystals) and Lio's lantern recast as he walks; fog of war in the Heart of Night. The test checks the skill's 25 / 45 / 69 / 106 cells.
- **Normal maps**: `regions.py` `normal_map` bakes `<area>-props-normal.png` for the dark areas (bevel from the outline, detail from brightness); `game/shaders/prop.gdshader` lights each prop in 6 bands from its nearest fires, lava and crystals and from Lio's lantern (and carries the see-through hole).

- **Huge maps at night** (`game/shaders/hour.gdshader`, `lightOf` and `glows` in `page/js/region.js`, 2026-12-31): the user found hard rings "too hard", so there the pools
  are **soft**: `mix(light, lamp colour, (1 - d^2)^2 * strength)`, one lamp after the other, on an ellipse 1.55 times as wide as high. A lamp is lit in
  three places or it looks off: its glass (the `lit` layer, laid over the darkness), a small added glow round its head, and the pool on the
  ground **under its foot**, not round its head. A lamp hidden behind a wall must not exist: its glow shines through the stone. The test looks at each
  lamp's glass and counts the lamps in the busiest view (there is room for 48).

## Our choices
- "Light is the story": stages start dark and brighten, shadows are violet-black, and the warmest
  pixels are kept for light. Night ambient should lean violet.
- **Day and night**: follow the prompt's Godot path: an index texture plus a lookup-table shader,
  with the table built in `art/src` from our ramps. Prefer stepping between rows, or 1–2 in-between
  rows, to a live mix (a live mix adds colours). Lit windows, Beacons and Flick get their own colours in the table.
  The UI is never recoloured.
- **Shadowcasting**: use it for lantern posts, torches in mines and caves, and the fog over
  **darkness pools and nests**. Clearing a nest marks its area explored and lit for good, which is
  the overworld's "routes go from dark to lit". Apply the light in its 6 hard bands with `multiply`.
  Cast per pixel on art that doesn't sit on the tile grid.
- **Normal maps**: bake them in `art/src` per sheet. Light them in a canvas shader (`light()`) with
  the stepped bands. Mind the cost on phones with the Compatibility renderer.
