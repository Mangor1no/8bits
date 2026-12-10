---
name: pixel-lighting
description: Lighting that keeps the palette. Covers day, dusk, blue hour, night and dawn through a per-colour lookup table (no grey overlay); torchlight, lantern posts, fog of war and enemy line of sight by recursive shadowcasting in hard light bands; normal maps generated from a sprite's outline; and lit props. Use for the day/night cycle, the Long Night, darkness pools being cleansed, lantern posts and Flick's light, caves and mines, and stealth or vision.
---

# Pixel lighting

**Spec:** the copy prompts in https://www.spritecook.ai/blog/pixel-art-day-night-cycle-color-lookup-table,
https://www.spritecook.ai/blog/2d-shadowcasting-torchlight-fog-of-war and
https://www.spritecook.ai/blog/pixel-art-normal-maps-from-outline. Follow `pixel-perfect`. These
notes override the prompts.

## Our choices
- "Light is the story": stages start dark and brighten, shadows are violet-black, and the warmest
  pixels are kept for light. Night ambient should lean violet.
- **Day and night**: there are no shaders, so **bake** a recoloured copy of each sheet per table
  row (day, dusk, blue hour, night, dawn) in `art/src`. At runtime, step between rows. Don't mix
  them live (that adds colours). Lit windows, Beacons and Flick get their own colours in the table.
  The UI is never recoloured.
- **Shadowcasting**: use it for lantern posts, torches in mines and caves, and the fog over
  **darkness pools and nests**. Clearing a nest marks its area explored and lit for good, which is
  the overworld's "routes go from dark to lit". Apply the light in its 6 hard bands with `multiply`.
  Cast per pixel on art that doesn't sit on the tile grid.
- **Normal maps**: an `ImageData` pass per frame is costly, so keep it to bosses and the hero near a
  light, or bake it for fixed lights.
