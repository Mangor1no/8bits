# The game (Godot 4.7.2)

*Keeper of the Light* in Godot: GDScript, the Compatibility renderer, 360 × 640 portrait with integer
scaling. Godot runs headless in Docker, so nothing needs installing but Docker:

```
scripts/play            # play it: rebuilds the web version if anything changed, serves it, opens the browser
                        #   (--rebuild, --no-build, --no-open, --native for a Godot window, PORT=9000)
scripts/godot import    # copy the sprites listed in game/assets.txt from art/sprites, import them
scripts/godot test      # play the slice headless (tests/slice_test.gd); fails on any FAIL or script error
scripts/godot run 5     # run the main scene for 5 s headless
scripts/godot shots     # render it for real (Xvfb + Mesa in the container) and save screenshots to .shots/
scripts/godot web       # export the web build to play/ (gh-pages serves it at /play/)
scripts/godot serve     # play it locally at http://localhost:8060
```

The first run builds the image (`docker/godot/Dockerfile`: Godot plus the web and iOS export templates).
To open the editor, install Godot 4.7.2 on the Mac and open `game/project.godot` after `scripts/godot import`.
The final iOS build needs Xcode on the Mac.

## The slice so far

Lio starts at Grandma Mae's cottage on the edge of Wickhaven, under a meadow with a path winding
north towards the village (both baked from the CraftPix *Main Character's Home* pack by
`python3 art/src/build.py overworld`: the cottage from its Tiled map, the meadow autotiled from its
grass pieces). The road east leads through an iris to the temple arena, where two gloom wolves and a
hollow knight wait. Clear them and the road leads home.

Text uses the UI font, Planes_ValMore at 15 px (from the CraftPix magic-effects pack; `scripts/godot`
copies it into the git-ignored `assets/fonts/`). Without the packs, numbers fall back to 3 × 5 digits.

| Controls | Keyboard | Touch |
|---|---|---|
| Run (8 directions) | WASD / arrows | drag anywhere on the left |
| Attack (the Knight's 3-hit combo) | J / Space | orange button |
| Guard Step (2 charges) | K / Shift | blue button |
| Character showcase | C | "Cast", top right |

**The showcase** (`scripts/ui/showcase.gd`) shows everyone in the game by group: the heroes (Lio and Lia,
every rank), the companions, the townsfolk and creatures of every region, the shadows and the 27 bosses.
Each animates in place at 1×. Tap one for its own stage: turn it (K), play each move (J), cycle the
hero's ranks (R), step to the next (←/→). Its data comes from the art build: `npc/cast.json`,
`enemies/shadows.json`, `enemies/bosses.json`.

## Layout

| Path | What |
|---|---|
| `scripts/game.gd` | The `Game` autoload: input, JSON data, level changes behind the iris, screen shake |
| `scripts/actors/` | `actor.gd` (hit stop, flash, knockback, multiply shadow), `hero.gd`, `foe.gd` |
| `scripts/levels/` | `level.gd` (y-sorted world, blocks, camera, HUD), `overworld.gd`, `arena.gd` |
| `scripts/ui/hud.gd` | HP bar with a damage trail, touch controls |
| `scripts/fx.gd`, `follow_camera.gd`, `shaders/` | Damage numbers and impacts, the dead-zone camera, flash and iris |
| `assets.txt` | Which built sprites the game loads. `assets/sprites/` is a git-ignored copy |

Techniques come from the project skills in `.claude/skills/` (start with `pixel-perfect`).
