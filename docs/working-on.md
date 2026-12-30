# What is being worked on

Note of 2026-12-31, written with page 66.

## The task

Your words of 2026-12-30: "Let's create maps next. I want 3 time in a day for each map: Day, afternoon, night, each time will have
different weather effects: normal, rain, snow, etc.", "I want our maps are huge, so the players can explore and focus on farming
gold/xp/items", and on the first draft: "The map seems pretty bad. Take a look from references online like we did with the bosses".

"When the weekly limit reach 90%, temporary pause your work and update @docs/working-on.md": a session can't read that
percentage, so this note is brought up to date with every page. Tell me when it is reached, and I stop right there.

| Page | What | Your verdict |
|---|---|---|
| **63** | Wickhaven, the first huge map, on the preview page | "The town is not big enough, and it looks lifeless" |
| **64** | Wickhaven in the game, to walk and farm in | "It's too squared and everything is in the same size, same order. This is a town, not a HOA" |
| **65** | The town made anew, on the page and in the game | "The waterfall is not good. Take a loom at this reference: https://youtube.com/shorts/3VCn9L-hv-g?si=R3cElOiT4Y_2kjud also the forest is quite lots of tree. We don't have to have paths lead to the mob camps, and the mob camps are quite simple now. Try to use grasses and guide the player in a more interesting way", "The lights at night are also too hard. The light polls did not light at all, and their lighting are off imo", "The border of the chimneys are too thick, looks completely out of sync with the other parts of the houses"; on what I was making: "The rocks you added to the waterfall are not matching with our art at all", "Never make the hill edges flat like this", "The eye of the NPCs on the side view is weird, the old main character had the same issue and we fixed it. Apply the fix to the NPCs" |
| **66** | **Waterfall, soft lights, open woods, hills, rocks, chimneys, the townsfolk's eyes** (this commit and the web build after it) | open |
| 67 | In the making: tall grass, no more roads to the camps, camps that are real places | |

## What page 66 brings

- **The waterfall is new**, after your reference (Medievara): the water darkens as it bends over the lip, breaks into strands that close up to
  white, strikes a wide field of foam that tears into lace and drifts away. Boulders hold it on both sides, stand in its lip and lie in the pool
  below; the river is twice as wide there. 24 drawings at 12 a second (`art/src/maps/cascade.py`), in the game and on the page.
- **The light at night is soft**: each lamp's pool lies flat on the ground and fades out to nothing, without rings; where two meet they add up. **All 59
  street lamps burn now**: the glass is alight, a small glow round it, the pool right under it. A test looks at every one of them.
- **The woods are open**: 762 trees instead of a carpet, in groups with meadows between them, and no dark ground under them.
- **Chimneys** without the black frame: they end in a darker tone of their own, like the rest of the house.
- **Hills** are rock from every side: their flanks wind, swell and narrow, end in round stones and begin behind a boulder. The bake measures the longest straight upright edge and stops if
  there is one (`Land.straight`), so no map can have a flat hill edge again.
- **Rocks** everywhere (waterfall, hills, quarry) are painted by the same rule as the cliffs. The stone circle has standing stones with signs cut into them.
- **The townsfolk and companions look where they go**: from the side they have Lio's eye now, the white behind and the iris in front.
  A pole (guards, Henderson, the miner, the elders) leans forward out of the hand and passes behind the head; it ran straight across the face before. (My first
  try held it out at arm's length: "The NPCs arm after your side view fix is too long".)

## What page 67 will bring (being made)

- **Tall grass** that sways in the wind and parts round Lio, high enough to hide in. **No dirt roads to the camps any more**: gusts of wind that run through the
  grass, trodden lanes, things that somebody lost, light and smoke in the distance lead there.
- **Each of the 21 camps and 3 lairs a place of its own**, by who lives there, with its folk standing guard, sitting at the fire, asleep.

## What page 65 brought


- **A bigger town**: 2260 x 1390 px on a map of 6144 x 2880. Streets that wind, a curved wall with three gates, a market place, a mill on the
  river, a chapel on its hill, a green with a pond, gardens. **57 houses, no two alike**: huts, cottages, tall narrow ones, long ones, wings,
  rows, barns, round towers, an inn, a smithy, shops, the town hall. Code puts them together from drawn textures and the packs' windows and doors.
- **It lives**: 19 new townsfolk and those Lio knows, on their rounds by the hours. They stop and speak when he comes near. Children on the
  green, sheep, hens, cats, ducks, doves that fly up, smoke, washing (in dry weather), the mill's wheel, the fountain, bunting. At night
  they sit in front of the inn.
- While it was being made you said: "The houses are still flat. I think we might need to implement shadows for them", "Don't forget the trees and
  other stuff too, they need shadows as well", "The hanging flags are connecting to nowhere, need fix too". On the first shadows: "The shadow is
  a little bit too harsh and too right" sided, a reference picture for the light, "I want the shadow to face forward the pov", "Maybe push the
  shadow to behind a little bit more". And on the ground: "Why are there some darker parts on the ground? I don't think it's the shadow".
- So: **shadows** on the houses themselves (under eaves, wings, dormers and chimneys) and on the ground for everything that stands there, falling
  straight towards the viewer, light and crisp as in your picture, with a leafy pool under each tree. **Nothing else on the ground is dark**: the
  darker parts were the shadows of clouds in clear weather, and patches of dark grass and earth; both are gone. **Every flag hangs from a rod or
  between two poles**, with nothing in front of it.

## What page 63 brought

- **Wickhaven**: the village under the cliff, Mae's cottage and orchard, farms, quarry, stone circle, ruined
  chapel, mere, falls, now 21 hunting grounds of level 1 to 14 and three boss lairs.
- **Day, afternoon and night**, each with clear sky, rain, snow, fog or storm. Forecast: clear, then rain, then snow.
- To see it: **Maps** tab. Drag the map, use the arrow keys, or click the small map; Time and Sky are under it.
- Measured against Stardew Valley's forest and town: green covers 51 % (the draft 81 %, theirs 39 to 45 %), earth 21 % (6 %; 24 to 29 %),
  water 16 % (5 %; 12 to 24 %).

## What page 64 brought, in the game (`/play/`)

- The game starts in Wickhaven, at the gate. Day (4 minutes), afternoon (3) and night (4) go by, each with its weather: the first day has
  the forecast, every later one is drawn by lot.
- **Farming**: 21 hunting grounds, level 1 to 14. A fallen shadow leaves gold and light (XP), 12 % of them a thing for the bag, half as
  much again at night, and is back after 25 seconds. Sixteen chests, full again each morning.
- **Levels**: each makes Lio stronger and healthier and heals him. In the arenas he fights with his old strength, so the bosses are as they were.
- **Map** (key M, or tap the small map): levels, lairs, lantern posts. At a post: go to another one, rest until the next time of the day,
  or travel to the other lands.
- Gold, level and things are kept between visits. **Gold can't be spent yet, and gear doesn't drop yet.**

## Next

1. Page 67 (above).
2. The other eight regions the same way, one after another: Mossback, Saltmere, Frostpeak, Ember Mines, Concord, Sylvanreach, Wickhaven
   at Night, Heart of Night (without the skulls that stand there now).

3. Then something to spend the gold on, and gear that drops (`docs/systems/drops.md`).

How: `art/src/maps/` (see `art/README.md`), `page/js/region.js`, `game/scripts/levels/region.gd`, `game/scripts/levels/life.gd`, `game/scripts/purse.gd`,
`scripts/godot test region`, `scripts/godot shots region`.

## Waiting for you

- A verdict on the waterfall, the lights and the woods, then on page 67. When Wickhaven is right, the other regions get the same: towns that wind, life, shadows, soft
  lights, open woods, grass, real camps. First the game file has to be split
  by region (GitHub takes no file over 100 MB; it has 56 MB with one map, and each map is about 9 MB).
- Verdicts on the shadow folk, pages 58 to 62, and on the fights of chapters 15 to 26.
