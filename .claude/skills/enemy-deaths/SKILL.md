---
name: enemy-deaths
description: Six ways an enemy dies, with exact timings. Covers a death animation, flash and poof, knockdown, dissolve from the hit point with embers, sinking into the floor, and a ghost rising. Use when making or changing how a shadow, beast, orc or boss dies, either the baked death frames in art/src (shadow_common.death) or the death played in index.html.
---

# Enemy deaths

**Spec:** the copy prompt in https://www.spritecook.ai/blog/2d-enemy-death-effects-dissolve-knockdown-ghost.
Follow `pixel-perfect` and `combat-hit-feel`. These notes override the prompt.

## Where it lives
`art/src/builders/shadow_common.py` bakes `hurt()` (a white flash and a shake) and `death()` (six
frames of the body turning to smoke from the edges, rising and thinning) for every shadow. The page
plays them as animation rows. New styles can be **baked** as frames in Python, or drawn per pixel
on an offscreen canvas at sprite size (cheap at 32 px, the same size as the article's enemy).

## Our choices
- Shadows (the Long Night given form): **dissolve**, with the edge in the ember ramp
  (`EMBER #FF8A3D`, `EMBER_HOT #FFD27A`) instead of white and grey, and embers rising. Or **ghost**.
- Orcs and beasts: knockdown or a death animation. Slimes, or anything falling into a darkness pool:
  sink. Bosses: animation, then dissolve.
- Knockdown angles (15/35/60/90°) are **baked** with a RotSprite-style rotate, never `ctx.rotate`.
- Fades are stepped or dithered, not alpha.
- Note: the article's prose and its code disagree on the knockdown bounce and on the kill's
  slow-mo (0.5× here vs 0.3× in the hit article). Follow `combat-hit-feel` for the slow-mo.
