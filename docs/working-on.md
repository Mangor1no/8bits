# What is being worked on

Note of 2026-12-30, written with page 64.

## The task

Your words of 2026-12-30: "Let's create maps next. I want 3 time in a day for each map: Day, afternoon, night, each time will have
different weather effects: normal, rain, snow, etc.", "I want our maps are huge, so the players can explore and focus on farming
gold/xp/items", and on the first draft: "The map seems pretty bad. Take a look from references online like we did with the bosses".

"When the weekly limit reach 90%, temporary pause your work and update @docs/working-on.md": a session can't read that
percentage, so this note is brought up to date with every page. Tell me when it is reached, and I stop right there.

| Page | What | Your verdict |
|---|---|---|
| **63** | **Wickhaven, the first huge map**, on the preview page | open |
| **64** | **Wickhaven in the game**, to walk and farm in (this commit and the web build after it) | open |

## What page 63 brings

- **Wickhaven, 5120 x 2880 px** (64 screens): the village under the cliff, Mae's cottage and orchard, farms, quarry, stone circle, ruined
  chapel, mere, falls, 19 hunting grounds of level 1 to 14 and three boss lairs.
- **Day, afternoon and night**, each with clear sky, rain, snow, fog or storm. Forecast: clear, then rain, then snow.
- To see it: **Maps** tab. Drag the map, use the arrow keys, or click the small map; Time and Sky are under it.
- Measured against Stardew Valley's forest and town: green covers 51 % (the draft 81 %, theirs 39 to 45 %), earth 21 % (6 %; 24 to 29 %),
  water 16 % (5 %; 12 to 24 %).

## What page 64 brings, in the game (`/play/`)

- The game starts in Wickhaven, at the gate. Day (4 minutes), afternoon (3) and night (4) go by, each with its weather: the first day has
  the forecast, every later one is drawn by lot.
- **Farming**: 19 hunting grounds, level 1 to 14. A fallen shadow leaves gold and light (XP), 12 % of them a thing for the bag, half as
  much again at night, and is back after 25 seconds. Six chests, full again each morning.
- **Levels**: each makes Lio stronger and healthier and heals him. In the arenas he fights with his old strength, so the bosses are as they were.
- **Map** (key M, or tap the small map): levels, lairs, lantern posts. At a post: go to another one, rest until the next time of the day,
  or travel to the other lands.
- Gold, level and things are kept between visits. **Gold can't be spent yet, and gear doesn't drop yet.**

## Next

1. The other eight regions the same way, one after another: Mossback, Saltmere, Frostpeak, Ember Mines, Concord, Sylvanreach, Wickhaven
   at Night, Heart of Night (without the skulls that stand there now).

2. Then something to spend the gold on, and gear that drops (`docs/systems/drops.md`).

How: `art/src/maps/` (see `art/README.md`), `page/js/region.js`, `game/scripts/levels/region.gd`, `game/scripts/purse.gd`,
`scripts/godot test region`, `scripts/godot shots region`.

## Waiting for you

- A verdict on Wickhaven.
- Verdicts on the shadow folk, pages 58 to 62, and on the fights of chapters 15 to 26.
