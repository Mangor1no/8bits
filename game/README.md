# The game (Godot 4.7.2)

*Keeper of the Light* in Godot: GDScript, the Compatibility renderer, landscape, always 16:9: 640 × 360 at whole
pixels, 540 × 304 to 811 × 456 where the window allows no other whole scale (`Game.view_of`). Godot runs headless in Docker, so nothing needs installing but Docker:

```
scripts/play            # play it: rebuilds the web version if anything changed, serves it, opens the browser
                        #   (--rebuild, --no-build, --no-open, --native for a Godot window, PORT=9000)
scripts/godot import    # copy the sprites listed in game/assets.txt from art/sprites, import them
scripts/godot test      # play the game headless (tests/slice_test.gd), its parts side by side; fails on any FAIL or script error
                        #   (`test siren pip`: only those parts). The game's clock is counted there, 60 ticks a second (`--counted`), not real
                        #   time: all of it takes half a minute, one part a quarter
scripts/godot run 5     # run the main scene for 5 s headless
scripts/godot shots     # render it for real (Xvfb + Mesa in the container) and save screenshots to .shots/
scripts/godot web       # export the web build to play/ (gh-pages serves it at /play/)
scripts/godot serve     # play it locally at http://localhost:8060
```

The first run builds the image (`docker/godot/Dockerfile`: Godot plus the web and iOS export templates).
To open the editor, install Godot 4.7.2 on the Mac and open `game/project.godot` after `scripts/godot import`.
The final iOS build needs Xcode on the Mac.

## On an iPhone

Quickest: open https://mangor1no.github.io/8bits/play/ in Safari on the phone (Share > Add to Home Screen
gives it a full-screen icon). Touch works: a joystick wherever the left half is touched, Attack and Step bottom right.

As a real app (needs Xcode from the App Store, and your Apple ID added in Xcode > Settings > Accounts; a free
Personal Team is enough for your own phone, though its apps expire after 7 days):

    TEAM_ID=ABCDE12345 BUNDLE_ID=com.yourname.keeper scripts/ios

Godot exports the Xcode project in Docker to build/ios/ (git-ignored) and Xcode opens it. Plug the phone in,
pick it at the top of Xcode, press Run. On the phone the first time: Settings > Privacy & Security >
Developer Mode on; after the install, Settings > General > VPN & Device Management > trust your certificate.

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
| Attack (the Knight's 3-hit combo) | J / Space | the big button with his weapon |
| Guard Step (2 charges) | K / Shift | the button with the winged boot |
| The four Light Arts: Chain of Dawn, Dawn Shield (again: it comes home), Sanctuary Bell, Wickhaven Stand | 1 to 4 | their buttons round Attack: a tap casts at the nearest, sliding off aims by hand |
| Character showcase | C | the two heads, top right |
| Fast travel | walk up to a lantern post, or T | walk up to a lantern post |
| The bag | B | the rucksack, top right |
| The map (on a huge map) | M | the small map, top right |
| CRT look (2x window and up) | V | |

**The huge map.** The game opens in Wickhaven (`scripts/levels/region.gd`), 6144 x 2880 px: only the ground, things, blocks and shadows near
the view are there. Three times of day with five weathers, hunting grounds that fill up again, and gold, XP and things to bring home
(`scripts/purse.gd`, kept in `user://keeper.json`). `scripts/levels/life.gd` plays the town: people on their rounds who stop and speak, animals, smoke,
washing, the mill's wheel. Keys: M the map, T travel, B the bag. The tests still begin at Mae's cottage.

**The areas.** Mae's cottage, and a first area for every region, each built from the CraftPix packs by
`scripts/art regions` (`art/src/builders/regions.py`) and alive with the technique skills:

| Area | Region | What it shows |
|---|---|---|
| Mae's Cottage | Wickhaven | the cottage, the meadow, the road east to the temple arena; day, dusk, blue hour, night and dawn in turn |
| Mossback Hills | Mossback | a pond with the far bank's reflections, ripples and glints; tall grass; trees in the wind |
| The Fogbound Road | Saltmere | the coast: depth bands, waves rolling in, foam; corals and shells on the tide line; palms in the wind |
| The Frozen Pass | Frostpeak | snow settling in stages on a bare winter ground, boot prints, a frozen pond, snowfall |
| The Ember Mines | Ember Mines | dark, lit by shadowcasting from the fires, the lava and Lio's lantern; colour-cycled lava |
| Concord, Seventy Years Ago | (memory) | a sepia memory town, young Aldric, wraiths |
| Thornwall | Sylvanreach | a dusk forest with fireflies, tall grass and trees in the wind |
| Wickhaven at Night | Wickhaven | the cottage held at night, windows lit, the Long Night's shadows about |
| The Heart of Night | (the end) | ink-black, glowing crystals, fog of war that lifts only where Lio has been |

Every area has a lantern post (fast travel), its region's townsfolk (`npc/cast.json`) and its region's
shadows roaming near home (they hunt Lio within 90 px). The post's menu also lists the area's three
**lairs**: each a boss fight in the temple arena (`scripts/actors/boss.gd`: every one of the 27 bosses,
telegraphed strikes, phases for the Keepers, a boss bar), won back to where he came from. The Gloomhound also has
moves of its own (`hound.gd`: it pounces, hunts Lio from behind and calls its pack). Bushes squash
as he walks through them, lantern posts swing as he passes, the cottage's chest bumps and Mae's roosters
flee and come home; fliers hover over smaller shadows; in the dark, props are lit through normal maps and
near a light his shadow slants away from it. Tall props open a dithered see-through hole when he
walks behind them; every prop and person casts a multiply shadow. Shadows die as the art re-process baked
them (`scripts/art reprocess`): upright shades and beasts are knocked down and blink out, the rest dissolve
from the hit point in an ember edge.

The game opens on a **title screen** of parallax layers drifting at their own speeds. In Mae's yard
laundry flaps on a line and a flock of birds wheels over the meadow; the chest by the door holds the bag's
first loot (a reveal, item by item, by rarity); potions in the bag slosh. Fish school in the Mossback pond,
a sprite-stacked boat sails the Fogbound Road, cave spiders walk the Ember Mines on IK legs, lantern flames
and the Heart of Night's rune circle cycle their colours.

**The showcase** (`scripts/ui/showcase.gd`) shows everyone in the game by group: the heroes (Lio and Lia,
every rank), the companions, the townsfolk and creatures of every region, the shadows and the 27 bosses.
Each animates in place at 1×. Tap one for its own stage: turn it (K), play each move (J), cycle the
hero's ranks (R), step to the next (←/→). Its data comes from the art build: `npc/cast.json`,
`enemies/shadows.json`, `enemies/bosses.json`.

## Layout

| Path | What |
|---|---|
| `scripts/game.gd` | The `Game` autoload: input, JSON data, level changes behind the iris, screen shake |
| `scripts/actors/` | `actor.gd` (hit stop, flash, knockback, multiply shadow), `hero.gd`, `arts.gd` (his Light Arts: the Knight's four, cooldowns, the gauge), `foe.gd`, `boss.gd`, `hound.gd` (a boss with moves of its own) |
| `scripts/levels/` | `level.gd` (y-sorted world, blocks, camera, HUD), `region.gd` (a huge map), `life.gd` (who and what moves in it), `overworld.gd` (any area that is still small), `arena.gd` (waves or a boss), `scenery.gd` (tall grass, wind and trees, bushes, weather, ripples, footprints, the shadowcast light map, animated props) |
| `scripts/ui/` | `hud.gd` (Lio's health, level, Steps and gold, what he finds, a boss's bar, titles, the keys and the touch controls), `hud_map.gd` (the small map), `hud_art.gd` (lays down the pieces that `art/src/builders/hud_art.py` draws), `showcase.gd`, `travel.gd` |
| `scripts/fx.gd`, `follow_camera.gd`, `shaders/` | Damage numbers and impacts, the dead-zone camera; shaders: flash (+ time of day), iris, water (+ reflections), lava, see-through, snow stages, silhouette, a strike's marker |
| `assets.txt` | Which built sprites the game loads. `assets/sprites/` is a git-ignored copy |

Techniques come from the project skills in `.claude/skills/` (start with `pixel-perfect`).
