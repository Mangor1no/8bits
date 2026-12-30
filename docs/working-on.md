# What is being worked on

Note of 2026-12-30, written with page 63.

## The task

Your words of 2026-12-30: "Let's create maps next. I want 3 time in a day for each map: Day, afternoon, night, each time will have
different weather effects: normal, rain, snow, etc.", "I want our maps are huge, so the players can explore and focus on farming
gold/xp/items", and on the first draft: "The map seems pretty bad. Take a look from references online like we did with the bosses".

"When the weekly limit reach 90%, temporary pause your work and update @docs/working-on.md": a session can't read that
percentage, so this note is brought up to date with every page. Tell me when it is reached, and I stop right there.

| Page | What | Your verdict |
|---|---|---|
| **63** | **Wickhaven, the first huge map**, on the preview page (this commit) | open |

## What page 63 brings

- **Wickhaven, 5120 x 2880 px** (64 screens): the village under the cliff, Mae's cottage and orchard, farms, quarry, stone circle, ruined
  chapel, mere, falls, 19 hunting grounds of level 1 to 14 and three boss lairs.
- **Day, afternoon and night**, each with clear sky, rain, snow, fog or storm. Forecast: clear, then rain, then snow.
- To see it: **Maps** tab. Drag the map, use the arrow keys, or click the small map; Time and Sky are under it.
- Measured against Stardew Valley's forest and town: green covers 51 % (the draft 81 %, theirs 39 to 45 %), earth 21 % (6 %; 24 to 29 %),
  water 16 % (5 %; 12 to 24 %).

## Next

1. The game: walking through the huge map, hunting grounds that fill up again, gold, XP and items that drop. **None of that is in the game yet.**
2. The other eight regions the same way, one after another: Mossback, Saltmere, Frostpeak, Ember Mines, Concord, Sylvanreach, Wickhaven
   at Night, Heart of Night (without the skulls that stand there now).

How: `art/src/maps/` (see `art/README.md`), `page/js/region.js`.

## Waiting for you

- A verdict on Wickhaven.
- Verdicts on the shadow folk, pages 58 to 62, and on the fights of chapters 15 to 26.
