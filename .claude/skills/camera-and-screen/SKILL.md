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

## Our choices
- Camera: the article's view is 128 × 128. Scale to ours (the 360 px wide portrait view, or the
  combat stage's 240 × 304). The overworld uses a dead zone plus look-ahead; boss fights use a
  point of interest. Round the camera when drawing, add shake to the offset, and **don't zoom by
  fractions** (whole steps or none).
- Transitions: the **iris** into lairs and nests and for lantern-post fast travel (centred on the
  post), and the **Bayer dither** for area changes. Plain and stepped fades add colours, so avoid
  them. Work in game pixels, pause the game, and draw the cover above the HUD.
- Parallax and haze are for backdrops only (the title screen, comic panels, Vigil vistas): the game
  is top-down. **Bake** the haze into the layers in Python.
- CRT: an optional, off-by-default display setting. A full-screen shader pass, only at
  ×4 or more, and with a lighter glow on phones.
