---
name: pixel-perfect
description: Base rules for drawing and shipping pixel art in Keeper of the Light. Covers integer scaling, no smoothing, snapping to whole pixels, no runtime rotation or scaling, palette-only effects, and checking any new or imported sprite (PixelLab, CraftPix, LPC, AI) for a clean grid. Use before adding or changing any sprite, effect, canvas draw call or art-build step, and whenever art looks blurry, shimmery or "off".
---

# Pixel-perfect rendering and art intake

Sources: https://www.spritecook.ai/blog/pixel-perfect-pixel-art-game-settings,
https://www.spritecook.ai/blog/why-ai-cant-match-pixel-art-resolution,
https://www.spritecook.ai/blog/nanobanana-pixel-art-for-games,
https://www.spritecook.ai/blog/unity-pixel-art-import-settings (read 2026-12-10).

Every other technique skill in this repo assumes these rules.

## Using a SpriteCook article's copy prompt in this repo

The other technique skills are thin wrappers. Each points at a SpriteCook article whose
**"prompt for your agent"** block is the real spec (numbers, pseudocode, pitfalls, checks). To
build a technique: fetch the article, take that prompt block as the task, and apply the wrapper's
notes and the facts below. **Where they disagree, these win.** The prompt's "look at my project
first" step is already answered here:

- **Engine:** the game is **Godot 4.7.2, GDScript**, in `game/` (run headless in Docker via
  `scripts/godot`: `import`, `run`, `test`, `web`). Shaders are available, and the copy prompts are
  written Godot-first, so follow their Godot path. Use the **Compatibility** renderer (it must run on
  the web and on phones). Anything static is still **baked** in the Python art build (`art/src`,
  Pillow plus numpy/scipy, `python3 build.py <part>`). Files in `art/sprites` and `art/previews` are
  generated, never edited by hand. The game loads only the sprites listed in `game/assets.txt`.
  `index.html` (code in `page/js/`) is the older Canvas 2D **preview page** for the art (no shaders, ms timings in
  `cb.g`/`cb.real`).
- **Time:** the game runs physics at 60 Hz, so a prompt's ticks map directly. `Game.now()` is in ms.
- **Code layout:** `game/scripts/game.gd` (the `Game` autoload: input, data, level changes with the
  iris, shake), `actors/actor.gd` (hit stop, flash, knockback, multiply blob shadow), `actors/hero.gd`,
  `actors/foe.gd`, `levels/*.gd`, `ui/hud.gd`, `fx.gd`, `follow_camera.gd`, `shaders/`.
  `game/tests/slice_test.gd` plays the slice headless, so extend it with each technique's checks.
- **Resolution:** the game is landscape and always 16:9: 640 × 360, or on odd windows down to 540 × 304 (`Game.view_of`),
  integer-scaled; an arena's ground is 640 × 304, as wide as the widest view (`camera-and-screen`: The view and the arenas).
- **Sizes:** humans 24 × 32 (skeleton in `docs/characters/README.md`), normal enemies 16–32, bosses
  48–96 facing 8 directions (`bosses.json`). Scale a prompt's distances by our sprite height
  divided by its sprite height.
- **Palette:** the outline is plum `#2B2230`, including inside lines. Shadows are violet-black
  (`#0E0A16` is the dark mix in `art/src/lib/px.py`). The warmest, brightest pixels are kept for
  light. Region ramps (`SHADE`, `FROST`, `WATER`, `PALE`, `DUSK`, `SLAG`, `INK`) and the ember
  colours are in `art/src/builders/shadow_common.py`. **Use these instead of a prompt's example
  colours.** If no ramp fits, ask before inventing one.
- **Art sources:** our own drawing code, LPC (credit every author), CraftPix (never commit raw
  files) and older PixelLab work. Skip a prompt's SpriteCook-generation steps.
- **Finish:** `scripts/godot test` passes, `scripts/godot web` rebuilds `play/`, look at it in a
  browser, then commit and push to the branch and gh-pages (the build is served at `/play/`).

## The eight rules (in this repo's terms)

1. **Nearest filtering everywhere.** In Godot, the project default is Nearest
   (`textures/canvas_textures/default_texture_filter=0`), but a node or material set to Linear by
   hand overrides it, so check. Import sprites Lossless with no mipmaps. In the preview page, set
   `ctx.imageSmoothingEnabled = false` on every 2D context, offscreen ones included.
2. **One base resolution, scaled by a whole number.** Godot: viewport 640 × 360, stretch mode
   `viewport`, scale mode `integer`; a screen of another shape keeps the rest dark (`Game.view_of`), nothing is stretched. A 5.45×
   scale gives columns 5 and 6 px wide that crawl as things move.
3. **Snap.** `snap_2d_transforms_to_pixel` and `snap_2d_vertices_to_pixel` are on. Still round the
   camera (`FollowCamera` does) and every hand-made offset: shake, knockback, bobbing. A sub-pixel
   camera makes the player shimmer.
4. **One pixel size; everything at scale 1.** No node `scale` other than ±1 (flips), including the
   total scale under scaled parents. No fractional `Camera2D.zoom`. UI, fonts, particles and effects
   use the same game pixel as the world: a HUD drawn at 2× over a 1× world shows two pixel sizes.
5. **No runtime rotation** except 90° steps. If a sprite must turn (a tilting body, a thrown weapon,
   a lantern swinging), bake the angles in `art/src` with a RotSprite-style rotate: upscale 8× nearest
   (Scale2x three times), rotate, then sample the centre of each 8 × 8 block. Bake 16, 32 or 64 angles
   and show the nearest one. Pre-drawn poses beat rotation for small props.
6. **Pixel fonts at their native size**, with no antialiasing. The UI font is **Planes_ValMore**
   (CraftPix magic-effects pack), native at **15 px** (its grid is 68 units in 1000). `Game` loads it
   with antialiasing, hinting and sub-pixel positioning off and sets it as the theme font. Draw text
   with `FX.draw_text` (a 1 px plum outline drawn as 8 offset copies, so no soft edges). Its licence
   allows use in a game but not handing the file on or changing it, so it stays out of git
   (`scripts/godot` copies it in) and is never baked into a bitmap font.
7. **Particles live on the same grid.** They are 1–3 px squares at rounded positions, not sub-pixel dots.
8. **Measure the pixel size of every new asset** before it goes into `art/sprites/` (see the audit below).

## No new colours (palette-only effects)

Alpha fades and tints add colours the art never had: one dungeon fade-out added 751, and a 40% object fade over 3,000. A shadow drawn as black at half opacity greys the ground. Prefer, in order:

- **Swapping to an index or ramp**: a darker tone from the same ramp, a palette lookup table, a colour-cycling ring.
- **Dither** (a 4 × 4 or 8 × 8 Bayer threshold) or **stepped** changes (4 steps rather than 33).
- **Multiply** with one fixed shade (Godot `CanvasItemMaterial.BLEND_MODE_MUL`; preview page
  `globalCompositeOperation = 'multiply'`) for shadows and light falloff.
- Only then real alpha, and say so in the code.

Bayer 4 × 4: `[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]`, threshold = `(v + 0.5) / 16`, indexed by `floor(worldPos) mod 4`, so the pattern stays fixed to the world and doesn't swim with the sprite.

No squash and stretch by scaling a small sprite: it breaks the grid. Use pre-drawn squash frames, or whole-pixel row and column offsets.

## Intake check for new art

Run `python3 .claude/skills/pixel-perfect/scripts/pixel_audit.py <png or folder> ...`. For each image it reports:

- `pixel_size`: the gcd of every run of equal neighbouring pixels, across rows and columns. `1` = native art, `2` = a 2× nearest upscale, and so on. If `1` comes with lots of colours and soft alpha, it is probably off-grid AI or resampled art: **flag it, don't resize it blindly**.
- `colours`: the count of distinct opaque colours (keep it small: 2–3 tones per material, see `docs/characters/README.md`).
- `soft_alpha`: pixels with alpha strictly between 0 and 255. It should be 0 for sprites; antialiased edges break palette lookups, outlines and shadows.
- `border`: whether the outermost ring of a frame is transparent. Shadows, outline effects and see-through all need a 1 px clear border on every frame.

**Fixing AI or off-grid art** (PixelLab exports, generated images). Image models paint *pictures of pixels*, about 1024 px with blocks of uneven size (6 or 7 px) and bleeding colours. Find the block size and grid offset (the run-length gcd on a cleaned image, or the most common distance between colour edges). Sample the **centre** of each block (never average), then reduce to a small palette, and inspect the result at 1× and 4×. Retrying with the same model tends to repeat the same wrong grid. Flat sprites with little inner detail give the grid detector nothing to lock on. Our standing rule (memory: PixelLab quality rules) still applies: inspect every frame at 3× before packing.

## Checks before calling art done

- Screenshot at a non-integer window: every game pixel is the same whole size, and the bars are black.
- Zoom in on sprite edges: no in-between colours.
- Search the change for `TEXTURE_FILTER_LINEAR`, `filter_linear`, `scale =`, `rotation`, `zoom =` (and
  in the preview page `imageSmoothingEnabled = true`, `ctx.scale(`, `ctx.rotate(`), and justify any you find.
- `pixel_audit.py` on the new sheets: `pixel_size 1`, `soft_alpha 0`, clear border.
