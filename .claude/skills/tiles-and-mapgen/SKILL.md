---
name: tiles-and-mapgen
description: Tiles and generated maps. Covers edge-matched Wang tiles (16 tiles that break up repetition in floors), the dual grid with 15-piece autotiles, the 17- and 47-piece blob alternatives, and wave function collapse for laying out roads, houses, trees and small details. Use when making ground tilesets, terrain transitions (grass to dirt, floor to pit), the overworld's regions, or procedurally laid-out nests and lairs.
---

# Tiles and map generation

**Spec:** the copy prompts in https://www.spritecook.ai/blog/wang-tiles-explained and
https://www.spritecook.ai/blog/wave-function-collapse-explained. Background for the dual grid and
autotiles: https://www.spritecook.ai/blog/dual-grid-tilesets-explained and
https://www.spritecook.ai/blog/autotile-tilesets-explained. Follow `pixel-perfect`. These notes
override the prompts.

## Which tool when
- A big solid interior (meadow, temple floor) without a visible grid: **Wang tiles**.
- Borders between two terrains: the **dual grid** with 15 pieces. Corner mask TL=1, TR=2, BL=4,
  BR=8. The drawn map is one tile wider and taller than the painted one. Write a `FRAME[mask]`
  table for **our** sheet's layout (SpriteCook's is `[12,15,8,9,0,11,14,7,13,4,1,10,3,2,5,6]`).
- Rule-based layouts (roads meet doors, flowers by houses): **WFC**, seeded so a seed replays.

## In the game now (2026-12-10)
- `art/src/builders/regions.py` builds every region's ground on the dual grid from the cottage pack's 13 grass/dirt pieces (`GRASS_OF_MASK`), recoloured per region; paths step at most one tile a row, so the missing diagonal pieces are never needed.
- **Wang tiles** in Mossback Hills' open grass (`regions.py` `wang_tiles`: 16 edge-matched tiles, a clover patch centred on each colour-1 edge so neighbours draw its halves; seeded coin flips per edge, 30%).
- **WFC** lays out Concord's details (`regions.py` `WFC`, `wfc_details`): 8 px spots, fence pieces chained by sockets a1/a2, b1/b2, c1/c2 (runs of four or more, never stacked, only near the ruins), flowers beside the ruins, pebbles on the path; lowest entropy in the frontier, a restart on contradiction.

## Huge maps (2026-12-30, `art/src/maps/`, `game/scripts/levels/region.gd`)
- **Measure before showing**: the first draft was 81 % green and "pretty bad". Stardew's forest and town have 39 to 45 % green, 24 to 29 %
  earth, 12 to 24 % water. Textured grass in 2 to 3 drawn tones, boulder cliffs, trees with trunks, and every place is about something.
- The plan (paths, water, places) is drawn by hand, point by point; only the woods between are filled by rules.
- **A town is not a grid** ("It's too squared and everything is in the same size, same order. This is a town, not a HOA"): streets wind, the wall
  bends, squares are polygons, no two houses alike (`maps/houses.py`: huts to a hall, wings, rows, barns, towers), stalls and lamps stand
  as they came.
- **A town lives** ("lifeless"): people on rounds by the hours, animals, smoke, washing, bunting. All of it is data in the region's JSON
  (`people`, `beasts`, `moving`), played alike by `page/js/region.js` and `game/scripts/levels/life.gd`. Rounds are found by A* on a 4 px grid
  (`kit.Paths`), over the largest connected ground only.
- **Shadows make the volume** ("The houses are still flat"): on the house (under eaves, wings, dormers and chimneys,
  darker towards the eaves) *and* on the ground, from a body and not from the picture laid down (`kit._shadow`, `_box_shadow`),
  light, crisp and straight towards the viewer (see `sprite-shadows`). Left and right of a house are lit alike. Recolour first, shade second, and keep the shade off window
  panes (the lit layer finds them by colour).
- **What hangs needs something to hang from** ("The hanging flags are connecting to nowhere"): poles or a rod drawn with it, and nothing in
  front of it. `hang()` looks for open ground, and trees keep clear of `L.hung`.
- One plan, all skies: summer and winter ground, the times and weathers are numbers in the JSON that page and game share.
- **Stream it**: ground in pieces of 1024 x 960, one picture a tick; things and blocks in cells of 320 x 240, two a tick, from 150 px outside
  the view. A test walks and jumps about and asks at every step whether the view is covered.

## Our choices
- The arena floor now comes from CraftPix *Ruined Temple* (the style bar). Our own tiles must match
  it.
- Cut Wang tiles in `art/src` from the plainest part of a seamless texture. Place loud features
  (rocks, bones) as props.
- WFC fits nests and lairs, Wickhaven's outskirts, and the side areas of the region routes
  (`docs/systems/overworld.md`).
