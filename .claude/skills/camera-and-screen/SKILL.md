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
- `FollowCamera` **goes with Lio and does nothing else** (since 2027-01-02): a dead zone of 22 x 18 px, closing up at 12 a second, at rest a third of a second after him. **No look-ahead, no points of interest, no aim offset**: "After moving the character in game, the scene got pulled back which causing the player nausia" (the user). It had run 32 px ahead and slid back at every stop, and lantern posts drew it aside. It never steps against the way he goes, and its whole pixels fall together with his, so he doesn't tremble in the picture. The region test walks in eight directions and holds it to that.
- Transitions: the iris for lairs and level changes, the **Bayer dither** for lantern travel (`shaders/dither.gdshader`).
- **Title screen** (`levels/title.gd`): six parallax layers baked by `extras.py` (sky 0.03 ... ground 1.0, tiling 720 px), the far ones hazed toward the sky behind their rows and stepped into bands.
- **CRT** (V): `shaders/crt.gdshader` at the window's real pixels (the stretch switches to canvas_items while it is on); only from 2x up.

## The view and the arenas (landscape since 2026-12-26: "we are changing the game perspective from vertical to horizontal")
- **The view is always 16:9** (the user, 2026-12-26: "Use 16:9 res for landscape"; before that it took the shape of the window): 640 × 360 on 720p, 1080p, 1440p and 4K. Elsewhere
  `Game.view_of(window)` gives the 16:9 picture nearest to that which fills the most of the window at a whole scale, 540 × 304 to 640 × 360, never wider than an arena; what is left over stays dark (a wide phone:
  a bar at either side, and its notch lies in it: `Hud.lost`). Nothing may be placed by a number from the left or the top alone: take `Game.view()`.
- **Every area** is larger than the widest view (960 × 480), so its end is never seen.
- **An arena goes on to both edges of the screen** (the user, 2026-12-27: "Don't cap the sides of the playground like that"): its ground is 640 × 304, x −200 to 440 with its middle at x = 120
  (`Stage` in `levels/stage.gd`), on the page the whole stage, x −150 to 390 (`CB.L`, `CB.R`, `CB.MID`). Lio can walk to the edge of the picture. **Nothing stands at the sides and it isn't darker
  there.** Until then the ground was only 400 px wide, with columns, rocks or trees and the night on either side of it: that read as a playground with its sides fenced off. An upright
  arena in the middle of a wide screen still looked like an upright game: seen in a mock-up before anything was built.
- **What there is to be seen stands behind the ground**, along its upper edge, or lies flat on it, and in front, at the foot, there are only low things. The arena's own painter puts it all into
  one still picture of 800 × 400 px whose corner is at (−280, −48), so that 80 px more go on at either side when the picture shakes: `art/src/lib/wide.py` has the measures, `lay` (in the fight's
  own measures) and `into_night`, for what lies beyond the screen. Nothing painted into the field may look as if he had to walk round it.
- What moves is painted for the field (640 × 304 a picture, from x = −200) or for the whole picture (800 wide, from −280), and no sheet has a side over 4096 px. The page shows its part of it.
- **The preview page's stage** is 540 × 304 (x −150 to 390), 16:9 too, and is always shown whole (`fitStage`): where a list or the buttons would take the room beside it, they go above or below it.
- To widen a fight: what kept to an edge keeps its distance from it; what was spread over the ground is spread again (`Stage.wide(x)`, `cbWide(x)`), with so many more of it that no strip at the
  sides is safe; what is measured from him or from Lio stays as it is, unless it no longer crosses the room. A charge has a pace, not a time, and a slow boss needs another way over a wide room.
- **The page shakes its finished picture as a whole** (the end of `cbDraw`): shaken layer by layer, the temple's bright floor flashed at the edge of a dark arena.
- **What lies over a floor goes on over all that is seen** (`Stage.SEEN`; on the page a sheet as big as the stage, `glStage`, `glLay`): the night, a fog. Ending with the ground, it left the trees
  beside it in broad daylight. And what waits outside to come in needs its fog there from the first moment.
- **A floor that is flooded, frozen or snowed in** asks the temple's picture what is seen where, and whether that is its floor, grass or something standing (`Temple` in `lib/wide.py`), so
  the banks, the pots and the rubble need no list of places. What is recoloured beside the ground takes the colour as it was before the night
  (`Temple.bare`) and gets its share of the dark afterwards (`darker`), or it goes dark twice.

## Our choices
- Camera: the article's view is 128 × 128. Scale to ours (below). The overworld uses a dead zone (look-ahead and
  points of interest made the user's players sick: never again). Round the camera when drawing, add shake to the offset, and **don't zoom by
  fractions** (whole steps or none).
- Transitions: the **iris** into lairs and nests and for lantern-post fast travel (centred on the
  post), and the **Bayer dither** for area changes. Plain and stepped fades add colours, so avoid
  them. Work in game pixels, pause the game, and draw the cover above the HUD.
- Parallax and haze are for backdrops only (the title screen, comic panels, Vigil vistas): the game
  is top-down. **Bake** the haze into the layers in Python.
- CRT: an optional, off-by-default display setting. A full-screen shader pass, only at
  ×4 or more, and with a lighter glow on phones.
