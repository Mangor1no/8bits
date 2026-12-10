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

## Our choices
- The arena floor now comes from CraftPix *Ruined Temple* (the style bar). Our own tiles must match
  it.
- Cut Wang tiles in `art/src` from the plainest part of a seamless texture. Place loud features
  (rocks, bones) as props.
- WFC fits nests and lairs, Wickhaven's outskirts, and the side areas of the region routes
  (`docs/systems/overworld.md`).
