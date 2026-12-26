---
name: camera-and-screen
description: The camera and whole-screen effects. Covers camera follow modes (smooth, dead zone, room by room, look-ahead, points of interest, aim offset, two targets), screen transitions that add no new colours (dither, pixelate, iris, wipes, diamonds, shutters), parallax layers with atmospheric haze, and an optional CRT shader. Use for overworld and arena cameras, scene and area changes, title or comic-panel backdrops, and retro display options.
---

# Camera and screen

**Spec:** the copy prompts in https://www.spritecook.ai/blog/2d-camera-follow-dead-zone-look-ahead,
https://www.spritecook.ai/blog/pixel-art-screen-transitions,
https://www.spritecook.ai/blog/2d-parallax-scrolling-infinite-background,
https://www.spritecook.ai/blog/2d-parallax-background-atmospheric-perspective and
https://www.spritecook.ai/blog/crt-shader-pixel-art. Follow `pixel-perfect`. These notes override
the prompts.

## In the game now (2026-12-10)
- `FollowCamera`: dead zone, look-ahead (32 px, rate 3.4), points of interest (lantern posts, bosses: 0.6 x smoothstep 60 -> 24 px), rounded, shake added.
- Transitions: the iris for lairs and level changes, the **Bayer dither** for lantern travel (`shaders/dither.gdshader`).
- **Title screen** (`levels/title.gd`): six parallax layers baked by `extras.py` (sky 0.03 ... ground 1.0, tiling 720 px), the far ones hazed toward the sky behind their rows and stepped into bands.
- **CRT** (V): `shaders/crt.gdshader` at the window's real pixels (the stretch switches to canvas_items while it is on); only from 2x up.

## The view and the arenas (landscape since 2026-12-26: "we are changing the game perspective from vertical to horizontal")
- **The view is always 16:9** (the user, 2026-12-26: "Use 16:9 res for landscape"; before that it took the shape of the window): 640 × 360 on 720p, 1080p, 1440p and 4K. Elsewhere
  `Game.view_of(window)` gives the 16:9 picture nearest to that which fills the most of the window at a whole scale, 540 × 304 to 811 × 456; what is left over stays dark (a wide phone:
  a bar at either side, and its notch lies in it: `Hud.lost`). Nothing may be placed by a number from the left or the top alone: take `Game.view()`.
- **Every area** is larger than the widest view (960 × 480), so its end is never seen.
- **An arena lies on its side, too**: its ground is 400 × 304, x −80 to 320 with its middle at x = 120 (`Stage` in `levels/stage.gd`; `CB.L`, `CB.R`, `CB.MID` on the page). An upright
  arena in the middle of a wide screen still looked like an upright game: seen in a mock-up before anything was built.
- **Round the ground stands what belongs there**, painted by the arena's own painter into one still picture of 800 × 400 px whose corner is at (−280, −48): `art/src/lib/wide.py` has the
  measures, `lay` (in the fight's own measures) and `into_night`, which darkens it in seven dithered steps from the ground's edge out. Things that stop him stand
  in a row at the edge (the temple's broken columns), bigger ones further out; the ground's own ragged edge reaches a few pixels into the field. Nothing painted into the
  field may look as if he had to walk round it, and at its foot only low bushes stand, or he would walk over them.
- What moves is painted for the field only (400 × 304 a picture), and no sheet has a side over 4096 px.
- **The preview page's stage** is 540 × 304 (x −150 to 390), 16:9 too, and is always shown whole (`fitStage`): where a list or the buttons would take the room beside it, they go above or below it.
- To widen a fight: what kept to an edge keeps its distance from it (0 → −80, 240 → 320); what was spread over the ground is spread again (x' = 120 + (x − 120) × 5/3); what is measured from him
  or from Lio stays as it is.
- **What lies over a floor goes on over all that is seen** (`Stage.SEEN`; on the page a sheet as big as the stage, `glStage`, `glLay`): the night, a fog. Ending with the ground, it left the trees
  beside it in broad daylight. And what waits outside to come in needs its fog there from the first moment.
- **A floor that is flooded, frozen or snowed in** asks the temple's picture what is seen where, and whether that is its floor, grass or something standing (`Temple` in `lib/wide.py`), so
  the banks, the pots and the rubble need no list of places. What is recoloured beside the ground takes the colour as it was before the night
  (`Temple.bare`) and gets its share of the dark afterwards (`darker`), or it goes dark twice.

## Our choices
- Camera: the article's view is 128 × 128. Scale to ours (below). The overworld uses a dead zone plus look-ahead; boss fights use a
  point of interest. Round the camera when drawing, add shake to the offset, and **don't zoom by
  fractions** (whole steps or none).
- Transitions: the **iris** into lairs and nests and for lantern-post fast travel (centred on the
  post), and the **Bayer dither** for area changes. Plain and stepped fades add colours, so avoid
  them. Work in game pixels, pause the game, and draw the cover above the HUD.
- Parallax and haze are for backdrops only (the title screen, comic panels, Vigil vistas): the game
  is top-down. **Bake** the haze into the layers in Python.
- CRT: an optional, off-by-default display setting. A full-screen shader pass, only at
  ×4 or more, and with a lighter glow on phones.
