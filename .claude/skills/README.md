# Project skills: pixel-art and game-feel techniques

These skills apply the SpriteCook technique articles (https://www.spritecook.ai/learn/techniques and
the tileset posts on https://www.spritecook.ai/blog, read 2026-12-10) to this repo.

Each article ends with a **copy prompt for your agent**, which is the spec: numbers, pseudocode,
pitfalls, checks. The skills are thin wrappers. They say which article to use, where it fits in
this repo, and which choices we've made. `pixel-perfect` holds the repo facts every prompt's
"look at my project first" step needs: the Godot 4.7.2 game in `game/` (run in Docker by
`scripts/godot`), the Python art build for anything baked, our sizes and our ramps. Where a wrapper and a prompt disagree, the
wrapper wins.

| Skill | Use it for |
|---|---|
| `pixel-perfect` | **Base rules for every other skill.** Integer scale, no smoothing, no runtime rotation or scaling, palette-only effects, and a check for new art (`scripts/pixel_audit.py`). |
| `combat-hit-feel` | Hit stop, hit flash, knockback, screen shake, sparks, damage numbers, kill slow-mo, i-frames |
| `enemy-deaths` | Six death styles: animation, flash and poof, knockdown, dissolve, sink, ghost |
| `sprite-shadows` | Blob, drop, skewed and light-driven ground shadows, drawn as multiply |
| `see-through-cover` | Keeping Lio visible behind trees, walls and roofs (dither, cutout, silhouette, outline) |
| `pixel-water` | Ponds (reflections, ripples, glints), coasts (distance-field bands, foam, waves), wading |
| `color-cycling` | Lava, slag, glowing seams and falls, using palette-index rings |
| `foliage-and-props` | Tall grass (wading, leaning, trampling), trees in wind gusts, props that react to Lio |
| `snow-ice-trails` | Snow building up in stages, a pond freezing, snowfall, footprints and trampled lanes |
| `pixel-lighting` | Day and night through a palette table, torchlight and fog of war by shadowcasting, normal maps from outlines |
| `tiles-and-mapgen` | Wang tiles, the dual grid and 15/17/47-piece autotiles, wave function collapse maps |
| `procedural-animation` | IK legs (crab, scorpion, spider), a Verlet cape for Lio's scarf, potion slosh, boids, sprite stacking |
| `hud-ui` | Health bar (trail, heal chunk, low-HP pulse), 9-slice windows, loot slots coloured by rarity, the loot reveal |
| `handdrawn-rig` | **How creatures are made now**: drawn by hand in Pixelorama, rigged with Skeletor, chibi style rules, animation timings (not a SpriteCook article: Slynyrd's pixelblogs and Skeletor's source) |
| `camera-and-screen` | Camera follow modes, screen transitions without blended colours, parallax, atmospheric haze, a CRT look |

Not turned into skills: the three platformer posts (no jumping in a top-down game), the
Unity/Godot/Tiled import how-tos (their pixel rules are folded into `pixel-perfect`), and
SpriteCook's product and announcement posts.

The prompts aren't copied here (this repo is published on gh-pages). Fetch the article when building.
