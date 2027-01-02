# Overworld: Explore, Talk, Fight

> Status: draft v0.1. Numbers are placeholders.
> Related: [`hero-builds.md`](hero-builds.md), [`races-gear-trust.md`](races-gear-trust.md), [`../script/README.md`](../script/README.md).

## Decision

| Topic | Decision |
|---|---|
| **Movement** | The player **walks Lio around a top-down world** (towns, routes, dungeons) like Pokémon or Stardew Valley. |
| **NPCs** | Lio **talks to NPCs in person**: quests, gifts, shops, Trust scenes, chatter that changes every chapter. |
| **Combat** | **Real time, on the map, controlled by the player**: move, attack, cast Light Arts. Monsters rise out of their **nests** when Lio walks into the nest's trigger zone. VIP owners get an **auto-attack** button (Lio attacks and casts by himself; the player still moves him). Full rules: [`combat.md`](combat.md). |
| **Idle** | Stays, as a separate layer: **the Vigil**, an endless wave ladder that runs in the background and while the app is closed. |
| **Orientation** | **Landscape** (since 2026-12-26): the phone lies on its side, a thumb at each end. |
| **Time** | In-game clock: 1 day = 24 real minutes of exploring. |
| **Saving** | **At lantern posts** (and beds). See §8. |
| **Cooking** | Yes: Mae's kitchen and campfires. See §7. |

**Why this mix:** the overworld gives the story a place to live (you *walk past* the gate opening, the statue cracking, Biscuit asleep on the porch), fighting on the map makes the nests and every class physical, and the Vigil keeps the idle economy, the build system and monetization intact.

---

## 1. Three layers

| Layer | Player does | Runs offline? | Purpose |
|---|---|---|---|
| **Explore** | Walks, talks, solves small puzzles, picks fights | No | Story, NPCs, Trust, secrets, gear from stray shadows and shops |
| **Battle** | Fights on the map in real time: moves, attacks, casts Arts (VIP: auto-attack). Walks out of the nest's area to escape | No | Story progress (nests and bosses) |
| **The Vigil** | Nothing: Lio holds the line at the Keeper's Tower in waves | **Yes** | Gold, XP, gear, a rare diamond. Idle progression and prestige (Rekindle). |

### Core loop

```
Explore a region ──► Talk to NPCs, take quests, find secrets
       │                         │
       ▼                         ▼
Step into a nest's zone ──► Fight ──► Nest cleansed, area lights up
       │
       ▼
Boss lair too hard? ──► Improve the build: Vigil rewards, gear, Mastery tree,
       ▲                 Trust (class affinity), meals, Kara's forge
       │                         │
       └──── come back stronger ◄┘

Meanwhile, always: the Vigil earns in the background and offline.
```

---

## 2. Controls (landscape)

```
┌────────────────────────────────────────────────────────────────────┐
│ ☀ Morning  💰 1,240  💎 37               [Bag][Build][Map][Quests] │  ← time of day, gold, diamonds · menus
│                                                                    │
│                                                                    │
│                          OVERWORLD VIEW                            │
│                     (Lio in the middle, the                        │
│                       camera follows him)                          │
│                                                                    │
│                                                                    │
│   ( ◯ )                                               [ TALK ]     │  ← joystick (optional) · context button
│                   Vigil: Wave 1,284 ▲ +3/min                       │  ← idle ticker (tap to open)
└────────────────────────────────────────────────────────────────────┘
```

| Control | How |
|---|---|
| **Move** | **Tap a spot** to walk there (pathfinding). Or hold the floating **joystick** (appears where the thumb lands, bottom-left by default; can be switched to the right for left-handers). |
| **Run** | Double-tap, or push the joystick to the edge. |
| **Interact** | Walk into an NPC or object, or tap it. A context button shows the action: **Talk**, **Gift**, **Read**, **Open**, **Fight**. |
| **Inspect** | Long-press anything: **Flick comments on it** (one line). Cheap humor and hints. |
| **Auto-walk** | Tap a quest in the log → Lio walks to the next marker. |
| **Menus** | Top right corner: Bag, Build, Map, Quests, Settings. |

In a fight the menu buttons make way for the combat buttons (joystick, attack, Light Arts, potion, auto): see [`combat.md`](combat.md#1-controls-landscape-two-thumbs).

---

## 3. The world

### Structure
- **Regions (6 + 3 special):** one per race, plus Concord (memory), Wickhaven at night, and the Heart of Night.
- **Hub settlement** per region: NPCs, shops, quests, the race's district, a **lantern post** for fast travel.
- **Routes and dungeons:** the chapter areas from the story. Each chapter area has **9 shadow nests + 1 boss lair** (the old "10 stages per chapter", now placed on the map). 27 chapters × 10 = the same ~270 battles.
- **Beacon sites:** the climax location of each race's arc.

### Huge maps (since 2026-12-30)
A region is one map of about **6144 x 2880 px**, 77 screens, made for exploring and for farming gold, XP and items. Wickhaven is the first
(chapters 1 to 3); the other areas are still small (960 x 480) until their turn comes.

- **Three times of day**: day, afternoon, night. In the afternoon the light is golden and the shadows are long; at night the lamps and
  windows are lit. Each street lamp burns and clears a soft pool on the ground right under it, which fades out without an edge.
- **Five weathers**: clear (seeds by day, fireflies by night), rain (puddles), snow (ground, trees and roofs white), fog
  and storm. Every weather goes with every time. Each map has its own forecast; Wickhaven's is clear, rain, snow.
- **The town stands in a corner of its map, and the further from it, the more dangerous** (the user: "Put the town at the corner of the map. Low-level & friendly-looking mobs should be nearby the town, while
  shadow mobs & bosses should be further"). Wickhaven lies in the north-east, and the land falls into three strips, parted by two rivers with one bridge each on the western road:
  1. *Round the town* (levels 1 to 4): ten places of small creatures, no shadow among them: geese, dew slimes, hedgehogs, bumblebees, radishlings, toadlings, frogs
     ([`bestiary-art.md`](../characters/bestiary-art.md)). A goose meadow before the gate, a hill of cherry trees with beehives above the town, the washing stones, the orchard on the hill, hay, beans and turnips, the shore of the mere, a pond, a ring of mushrooms. Nothing violet: no fire of the
     Night, no rags, no stolen lanterns. They don't die, they make off; and when Lio has had fifty of them, the whole place is in uproar for half a minute (the same rule as the fire below).
  2. *Over the Wend* (5 to 9): the first seven camps of the shadows, in and round the woods, and the Gloomhound's lair. Britt stands guard at the bridge.
  3. *Over the Lantern brook* (10 to 14): the five worst, the Shade Sentinel in the north-west corner and the Thornmother in the darkest wood.
  The test measures it: every shadow lives further from the gate than any of the creatures, and each ring further out than the last.
- **Nothing that leads through a land runs straight** (the user: "The roads layout are too rectangle. I don't like it"). Roads and lanes wind round hills, water and fields, and part at slanting angles, widening where they part; rivers turn, and are
  broad and still in their bends; cliffs run in waves. Only a bridge, a stair and the last steps to a door are straight.
- **Hunting grounds**: Wickhaven has 22, each a named place with those who live there. A camp is as big as the
  screen or bigger (400 to 600 px wide) and holds 16 to 24 of them, 450 on the map. **Lio comes to stay, he never has to run after them:**
  - Four to six *dens* stand round its middle: tents, burrows, caves of straw bales, thorns, open graves, slime holes. Whoever falls comes out of one of them again
    after 6 to 8.5 seconds, near Lio but never on top of him.
  - While he fights there, six of them are after him at any time: first those who share a den with one that fights already, then the nearest. Three strike, the
    others go round him. Who is far off comes running. They follow him no further than 130 px past the camp's edge.
  - What stands between them and him they go round, on the shorter side (`Foe._past`); they step aside for one another, and only walls stop them.
  - Gold and light fly to him by themselves, and a mote of light mends 1 % of his health.
  - *The fire* (in the camps of the shadows): every shadow that falls gives the camp's fire a little of its light (the small bar under the map). After 50 of them it burns warm: what they had gathered
    lies there, the violet grass turns green, and for 30 seconds they come twice as fast and leave twice as much. Then it is quiet for 8 seconds, and the Night's fire burns again.
    It forgets its light 40 seconds after the last blow.
  - A blow in a camp costs 0.35 of what it costs in an arena, for there are three times as many. Each level is worth 12 % in strength on both sides.
  - One of them leaves 2 x g(level) gold and a quarter of the XP in [`progression.md`](progression.md) (2 x level^0.6 x g(level), less for one more than two levels below him), times how hard it
    is to beat (0.6 for a crow, 1 for a wolf, 2 for a treant, 2.4 to 3 for whoever carries a weapon and steps aside), and, 12 % of the time, a thing for the bag; at night half as much again.
  - Measured with a plain player who hits what is next to him and steps out of the red (game's time, a camp of his own level): 10 to 60 of them fall a minute; a level takes about one
    minute at 1 and 2, two to four at 3 to 5, four to nine at 6 to 12, and 23 in the last camp; something to hit is nearly always within 110 px. He uses neither potions nor Light Arts: the
    Fallen Chapel and the High Stones he barely stands for two minutes, the Last Clearing for one.
- **Each ground is a place of its own**, by who lives there: a goose herder's meadow turned into a counting house for stolen eggs, a sawmill
  with its stacks of wood, a chapel whose graves stand open, burrows round a mud hole, a ring of mushrooms, drowned graves with drums, a field with straw piled as high as huts. Its shadows have
  something to do there: some stand guard at the ways in, some sit at the fire, sleep (a "Zz" over them; they notice Lio late), walk their round, or wander before their den.
  Crows sit in nests, on branches and on sacks, out of a sword's reach, until somebody comes near; then they are down and round his ears. What flies passes over what stands.
  Violet is theirs (fires, banners, rags, candles), warm light is what they stole. They have no sign of their own on the ground or on poles.
- **The type of a thing decides whether it stops Lio, never its size** (the user: "Don't limit them by pixel, limit them by the type of props"). One table says so, `HITBOX` in `art/src/maps/kit.py`:
  - *It stops him*: water, rock faces, houses, walls, fences, wells, market stalls, the fountain, the statue; trees, bushes (the small upright shrubs too), rocks as high as a man, standing stones, ruins; and the big things in a camp
    (tents, huts of straw, bales, stacks of wood, thorn dens, burrows, tombs, wagon, boat, towers, barricades). A type is what a thing looks like: a mushroom with a trunk is a tree, beans as high as Lio are bushes.
  - *It doesn't*: small rocks, the poles of washing lines and flags, posts, lamps, signs, baskets, sacks, crates, barrels, carts, benches, tables, logs, stumps, gravestones, stakes, fires. He runs
    through them. The bake stops if a thing has no type.
  - *What looks open is open.* He is 20 px broad: only a gap that he doesn't fit through is shut (under 20 px side by side, 14 one behind the other), and a wood where its crowns touch, with bushes in its gaps to
    show it. Until page 70 every gap under 46 px was shut, a wall that nobody could see. These are outlines, not boxes (`Land.stops`, `rings`).
  - *It stops him where it stands*: a foot lies under what touches the ground. A crooked tree's is under its trunk, not in the middle of its crown (the third number of its foot).
  - *What nobody sees stops nobody* (`Land.uncover`): a thing that stands hidden behind another one (a tree, a bush and the washing on its line hide it, too) moves to where one sees it, or is left out together with its foot.
  - *All land that one sees can be walked on* (`cut_off`): the bake stops if a piece of it can't be reached.
  - *He never sticks to an edge* (`Hero._glide`): along a slanted one he keeps his full pace, and round a trunk or a corner that he runs into he steps aside by himself, up to 20 px, if
    that gets him on (it reckons with sliding along whatever comes next). The region test lets him run against 70 things all over the map and fails if he stands still where there is a way round.
  - *What is shut is counted, edge by edge* (`Region.shut`): `Geometry2D.is_point_in_polygon` errs where its ray runs through a corner of the outline, and the net that takes him out of things pinned him to the open grass there.
- **Its border says so** (the user, 2027-01-02: "Props that can be walk-through should have lighter/slimmer border than props that have hitbox"): what stops him has a dark outline, what he can walk through has a light one in
  its own colours (`kit.slim`; the moving things too, `life.build`). **No border is black, and none is thicker than one pixel** ("check the props that have bold black border and reduce theirs (flowers, beehives, etc)"): round what stops
  him the line is the thing's own colour at 0.38, round what doesn't at 0.45, between the parts of a thing at 0.52; the second dark row that a drawing leaves behind its border takes that lighter line, too. Holes, eyes and letters stay dark. A flower has
  one thin line in the dark of its own petals (`carts.petal`, `leafed`).
- **What one wades through gives way**: flowers, ferns, tufts and reeds (`kit.SWAYS`, `sways` in the map's json) bend away from Lio row by row, swing back past where they stood and settle, as the tall grass does (`Scenery.Plant`,
  `Meadow._bends`; on the page `grass.js: bends`).
- **Nobody stands hidden** behind a house or a gate: the bake refuses him (`settle`). **Nothing that is hung stands on a street** (`lay.hang`).
- **A river is as broad at a bridge as the bridge's arches** and finds back to its own banks from there (`lay.banks`). **All clear water moves**, the small ponds in the meadows too (`kit.CLEAR`). A **waterfall** comes apart into single threads at its
  sides, over wet rock, and boulders stand at its real edges; nothing grows in a wall of rock.
- **Snow** lies on a lid as a cushion with an edge of its own, a little over the thing's top (`kit.HEAD`, `Pad.lies`), and here and there it hangs over the rim.
- **The town guard** wears a steel hat with a broad brim and carries a spear: two before the great gate, one at each way in, at the hall, on the cliff and over the river, and one on his round, by day and by night.
- **What somebody says lies over everything** (`Life.WORDS`): lamps, lit windows, rain, snow and the HUD. **A chest that he has emptied stays open**, until it is filled again the next day, when he isn't near.
- **Of every small thing several kinds** (`art/src/maps/stuff.py`; the user: "make some variants of smaller props like the benches/carts/kios/boxes so the game has more depth"): eight benches (planks, painted slats on iron, stone, half a trunk, with
  a blanket, with a pot of flowers), ten sorts of boxes (stacks, trays, bottles in straw, jam, pumpkins, a pile under a waxed cloth, cases and a hat box), seven barrels, farm carts with seven loads, hand carts in five paints, barrows, eight baskets,
  four tables and a long one, three wells (roofed, open, a pump), and five kiosks: tea, cheese under straw, fish on ice, juice at a round counter, a potter's table. What stands at a house says who lives there.
- **Stairs up a cliff are steps of stone**, worn in their middle, between boulders. **A landing stage** lies over the water (it is a thing, not painted ground): it begins and ends on land, or ends in the water on two piles, and its posts stand in the
  water (`lay.pier`, `goods.jetty`, `goods.pile`). The Night's **watchtower** is open to the sky, with a fire basket and a horn.
- **Tombs** (`art/src/maps/tombs.py`; shades come out of them) are three: a crypt whose door stands open on steps that go down, a chest of stone with its lid pushed across, a grave dug open with the heap and the spade beside it. Violet light comes up out of all three.
- **What lies at a slant** (a log, a boat, a mound: `kit.LYING`) throws its shadow from its own foot line, column by column. **Nobody is drawn behind what he stands before**: `Land.untangle` finds such pairs (a toadstool at the end of a mound) and
  moves the smaller one aside.
- **Whoever stands beside something stands beside it** ("bug, player got clipped here", the user, 2027-01-02, at the steps of Aldric's statue). What is drawn over what goes by one line, a thing's foot. What is broad and stands on a round foot, or lies
  at a slant, meets the ground further back at its sides: it is cut into upright strips, each on the line where it stands there (`kit.upright`; the fountain and the turtle, too, `cut` in `moving`). And what stops him is as broad as one sees it
  stand there (`foot_of`), plus the 3 px by which he is broader than his feet (`ARM`).
- **No two things stand in one another** (`Land.apart`, the last word of every bake, for every region): of what people have put there, whatever can be carried (a lantern, a bench, a cart, a drum, a banner, crates, washing) goes to the
  nearest place where it stands by itself, or goes altogether. Nothing stands before the front of a house but what belongs to it (tubs of flowers, a board, barrels at its corner), nothing in a flower bed or right before one; a lantern's foot
  is beside the road, never on its edge, and no two lanterns stand side by side; no stone lies in a crate, no tree before a fence. What belongs together says so (`with`, `pile`). A house stands on level ground with its whole
  front, posts included (`Land.crowded`). The bake prints what still touches.
- **No two people stop at the same spot, and nobody's round leads behind a statue, a stall or a roof** if there is a way on the near side (`Paths.behind`): a name over nobody is a riddle.
- **Nothing stands on a road, and nothing hides one** (the user: "please do not put any prop to block the roads, both basically and visually UNLESS it's intentional for the gameplay"). `Land.core` knows where people walk (every road and street; the market is a place, not a
  road), and `Land.uncover` keeps it free: trees, bushes and rails before a road go, lamp posts, carts, signs, tables and bales move to its side, and the bake says what is still in the way. Bridges and gates belong to the road.
- **Names and levels** stand over the heads of creatures and people: the level in gold, the name in white, a slim bar of health only for who has been hit. Small letters of our own, 6 px high. Where two would lie over each other one sees that of the nearer one.
- **No two animals keep time**: each has a pace of its own and stands still now and then (`Life.Beast.STILL`, `region.js: ownTime`).
- **A camp is never shut in** (the user: "don't enclose the mob camps, it's hard for player to juke around the mobs"). No palisade, no hedge, no ring of stones or bales goes round it, and no wood grows at
  its rim: he runs in and out on every side. Trodden earth and the tall grass show where it is. Four to eight big things stand far apart at the rim, to run round; the middle is free. A test runs
  straight out of the middle of each camp in 24 directions.
- **Woods** stand in groups with open land between them, wide enough to shake off whoever comes after him. A group grows in the middle of whatever lies open between the ways, the camps and the water, and is as big as its place allows (`lay.groves`). A bush or a shrub grows where a wood is closed anyway, at a wall or behind a burrow, never alone in the open. A field is fenced on
  two sides, so that he can run across it.
- **Puddles that touch are one**, with one edge, and each has a reason: suds that run from the tubs to the brook, mud where boars lie, ooze where slimes well up, water among the drowned graves.
- **Nothing lies about without a purpose.** A lantern stands or hangs where somebody needs its light or where it leads the way; none lies on the ground.
- **Everything is seen from the same slant, 25° from above** (the user: "Tilted them by 45 deg is too much, maybe 25 deg is ok"). What lies flat shows 47 % of its depth (`SLANT` in `art/src/maps/slant.py`), what stands upright keeps
  its height, the top is the lightest side. One looks onto both slopes of a roof, into baskets and tubs and onto tables, stalls and chests, and each stands on its own shadow.
  - *Houses are solids* (`houses.py`): roofs, gables, wings, dormers and chimneys have a place in space and the nearest one wins, so two roofs meet in a valley and nothing lies over the other like paper. A house that hides part of one of its own
    windows, doors, signs, bells or chimneys isn't built.
  - *Two views are never mixed*: a barrel from above beside a shed from the side makes both look flat. People, animals and shadows keep their 33 to 35 px; they were drawn on this slant.
  - Nothing that one has to find (a chest, a post, a den) is hidden behind something else: the generator looks for a place where it is seen.
- **No road leads to a hunting ground.** What leads there instead:
  1. *Tall grass*, in closed patches on 10 % of the land, green, golden or blue-green, sways in the wind, and every crest that runs through it runs towards the nearest
     camp. Seeds drift the same way.
  2. *Lanes* that feet have trodden through it. Feathers or the marks of claws on them say who lives ahead, and at their edge stand the shadows' posts with a violet rag and a stolen
     lantern that burns at night, each in sight of the last.
  3. From afar: crows circling over six of the camps, violet fire light at night, and patches of violet grass round the camps.
- **In tall grass** Lio stands up to his belt. It lies flat under his feet, rises behind him within half a second and springs past where it stood before it is still; his sword mows it (it has
  grown again after 30 seconds, once he is out of sight, and one clump in eighty hides a coin). Shadows see him at 96 px in the open, at 58 px when he is in the grass. It ducks wherever a red
  area lies, so a warning is never hidden.
- **Water in six layers**: depth, the light of the sky, what it mirrors (its bank, trees, reeds, piers, wavering by whole pixels), a shallow near shore where it laps, the far bank standing in
  it, and what falls into it or drifts on it (rings, many more in rain; strokes that go with the stream). Reeds stand in the shallows, lilies in still bays.
- **The land is a muted olive**, never a bright green, and everything that grows is tuned to it: the brightest colours are for light, fire and danger.
- **The days go by** while he is out: 4 minutes of day, 3 of afternoon, 4 of night. At a lantern post he can rest until the next one.
- **A lantern post and a boss's lair open for whoever stops there**, never for one who runs past and never while shadows are after him: a fight goes over such places too.
- **Chests** fill up again every morning.
- **The great gate of Wickhaven**, in the south, stands open by day and in the afternoon and is shut at night, when Sal talks through her
  window. Where the street leaves the town in the west there is no gate, only two stone piers with lanterns and a guard, so the way out to the hunting
  grounds is open at every hour.
- **No wall runs round the town, the land shuts it in**: the cliff with the waterfall at its back (four stairs lead up to the town's upper quarter on it, from where one looks down on the roofs), Mae's hill and a knoll in the west, the river through its middle, the
  mill brook in the east, and in the south two shoulders of rock. The road goes down between them through the great gate, two round
  towers with an arch as wide as the street. The next regions do the same: their towns are held by cliffs, water and woods, and what is built stands only where a road goes through.
- **What one walks on is wide** (Lio is 20 px broad): roads between towns 100 px, paved streets 92, the lanes of a town 58, trodden lanes to the camps 50, the path to a
  door 32; bridges, stairs and gates as wide as the way they carry. Houses, lamps, benches and signposts stand beside it, never on it.
- **Houses are made to people's measure.** People are 33 to 35 px tall, so a door is 26 x 46, a gate or a barn door 34 to 44 x 46 to 60, a floor 48 to 50, a window 20 x 25. A
  cottage stands some 120 px high, a town house 170 to 210, the inn, the hall and the chapel more: four to seven times a person. What belongs to them keeps that measure:
  signs hang over people's heads (54 px), a street lamp is nearly twice as high as a man. Barrels, benches and crates stand at the walls, not out on the grass, and the
  gardens lie between the houses. Not one door is hidden behind another house, and no house hides a street.
- **Aldric** stands by himself before the town hall, where the street from the gate looks straight up at him: bronze, about three times as tall as a man, on three steps of
  stone, chin up, his cape in the wind, the lantern held out. By day a dove sits on his head; at night his lantern burns, over the whole place.
- **A town is roomy, and paved with one kind of stone** (the user: "The mid section of the town (market) is too crowded, need to rearrange the props and extend the section", "Need more stone paths within the town", "use only 1 type of stone
  path for the whole town", "2 houses are stuck together", "too empty and cannot be reached"):
  - Its streets, lanes, yards, bridges and the path to every door are of the same cobbles; they cover about a third of its ground. A market has room to walk round each stall.
  - Between any two houses one sees grass (22 px at least). Grass goes round each of them, in the country too, and only the path to its door crosses it: no street, road or yard comes nearer than 8 px (the user: "House bugged out on the road").
    None stands on a cliff or at the water's very edge, and none hides a street. The bake stops if one does (`Land.crowded`).
  - No street runs into rock, and no land in sight of the town is bare or out of reach.
  - Where the river widens, its bank winds there too, never along a ruler. A bridge is the street itself, carried over arches, with a wall and pillars on both sides.
- **A shop looks like what it sells** (the user: "Some of the houses are specified for selling stuff to the player (clothes/potions/weaponry/etc) so their looks need to be different comparing to normal houses"). One knows it by four things, from far to near:
  1. *its shape and its roof*, which no dwelling has: the smithy's iron roof and forge chimney, the apothecary's round tower under a pointed green hat, the florist's roof on which flowers grow, the tailor's rose tiles;
  2. *its emblem*, as big as a person, on the roof or over the door: swords and shield, a flask, a spool with its needle, a pretzel, a flower, an egg in its nest;
  3. *its shop window*, with the very things one can buy, lit at night;
  4. *its wares* beside the door: a barrel of swords, a suit of armour, cloaks on their stands, a cauldron that bubbles, baskets of bread, steps with pots, a kennel.
  A dwelling has none of these. Small hanging signs are left to the inn, the school and the post.
- **Carts sell what the stalls don't** (the user: "a few carts (different variants of market) selling other stuff"), and no two have the same shape: flowers under a cloth, gems in a covered wagon, toys under a round parasol, cabbages in a heap, pans on a
  frame, books in a little house on wheels. They stand on the upper side of a way, their front to the viewer, with room before them for a dozen people; whoever sells stands beside his cart, never behind it.
- **Flowers grow in beds**: dark earth in a ring of stones with a winding outline, never a rectangle, the flowers close together and in drifts, one kind and one colour next to the other (tulips, daisies, roses, bells, sunflowers at the back). No violet ones: violet is the shadows' colour. Whoever lives in town walks round them (`Land.planted`); Lio may run through.
- **The town lives.** Wickhaven itself is 2260 x 1390 px, and it goes on up on the cliff behind it: streets that wind, 40 houses of which no two are alike, six of them shops, a market
  place, a watermill, a windmill, a chapel on its hill, a green with a pond, flower beds and carts, gardens. Some thirty-five people are about by the hours: they walk their rounds, stand
  and talk, sit in front of the inn at night, stay in when it rains, and speak to Lio when he comes near (two lines each). Children run
  about the green; hens, sheep, cats, ducks and doves have places of their own, and the doves fly up. Chimneys smoke, washing hangs out in dry
  weather, the mill's wheel turns. Nobody appears or vanishes while he can see it.
- **A hill is rock from every side**: its flanks wind and end in round stones, never in a straight upright cut; at its back it runs out into the meadow. Loose rocks are of the same stone.
- **Woods are open**: trees stand in groups, close together, with meadows between them where one sees far. No carpet of trees, no dark ground under them.
- **Everything throws a light shadow, straight towards the viewer**, never to a side: a house its own outline, a tree a leafy pool that lies
  mostly behind its trunk; short by day, longer in the afternoon. A thing that hangs shows what it hangs from: flags on a rod or between two poles, washing between two posts.

### From one region into the next (the rule of all maps, 2027-01-02)

The user: "to travel between Wickhaven and Mossback we have to go on a road. This rule should be aligned with other maps in the future too. We can have transition loading page between 2 places."

1. **Two regions that touch share a road.** It leaves the one exactly where it comes into the other: at the same height (in the north and south: as far from the west), just as broad, and straight over the border.
2. **There is road all the way**, from the village of the one to the village of the other.
3. **What else lies on the border goes on beyond it**: the three walls of rock on Wickhaven's western edge, its brook and its woods go on in Mossback.
4. **Lio walks over it.** He comes in where he went out, at the height at which he left and with the same step. In between is a picture of the same road: he walks on along it while the next land is fetched thing by thing, its name and the levels of who
   lives there under him, and nine small lanterns begin to burn one after the other.

All borders are written down once, in `art/src/maps/world.py` (`BORDERS`): whichever region is planned first says what lies there, its neighbour is planned to it. Every bake checks it (`world.check`): no road over the border at the right place, none all the
way from the village, or a cliff or a river that ends at the edge, and there is no map. The picture of the road is painted by `maps/between.py` (one from west to east, one from north to south); the crossing is `Game.cross`, the picture `ui/road.gd`. On the preview
page a click where a road leaves the map follows it into the next region. Regions that are still small have no border yet: one comes into them as before.

### Mossback Hills (page 79)

- **A shadow has the shape of what throws it.** What stands on a round foot throws a round shadow: the base of Aldric's statue, the towers of the gate, tubs, drums, wells, a toadstool house ("Shadow of the statue
  is blocky which is incorrect", the user, 2027-01-02). `kit._shadow` sees an arc at a thing's foot by itself (`round_foot`); what is made of several bodies says which (`form=(middle, solids)`, as the statue: three round steps and
  his own outline over them).
- **The village of the beastkin** lies in the south-east corner, on the road from Wickhaven: some twenty-five houses round a square with the council fire, the chief's hall over it on a knoll, a market, the foxes' warren in the cliff, the bears' farm. The user on the
  first version, all of green mounds: "it's houses and props quality are low, remake them until they reach the level of Wickhaven".
- **How they build** (`maps/lodges.py`): whole logs on a foot of fieldstone, round doors in a ring of stones, steep roofs of moss, rust-red heather, silver or cedar shakes and reed, and over every gable two boards that cross and end in carved heads. One tells the
  houses apart by their outline: a cabin with one gable, a long house, a house with a porch, three gables under one turf roof, a store on stone legs, two floors with a gallery, a tree stump, a round house, a tent of felt with its family's pattern, a shell
  house (the tortoise-folk), a den in the cliff.
- **Its shops**: honey (a hive of coiled straw, and a pot as big as a bear), what heals (two toadstools grown together), felt (a tent with a roof before its door), carvings (an open shed with a bear's head half out of its log), kites.
- **Its ways are of flat stones laid in moss** (`Land.flags`, `ground._whole_flags`): whole stones only, so a paved place has no cut edge, it peters out stone by stone.
- **Their small things** (`maps/mossgoods.py`): five market stalls, each with another roof, carved posts with the heads of their folks, lanterns whose arm ends in a head, blankets on a rail, rune stones, peat in stacks, a border fence that winds.
- Where one is: small creatures this side of the river (levels 8 to 10), shadows beyond it (11 to 20), three lairs: the Bramblebeast, the Mirror Knight, Pip.

### The Saltmere Coast (page 86)

Chapters 7 to 9 on one map (`art/src/maps/saltmere.py`). The user on its first version (2027-01-02): "The quality of this map is not ok, especially the corals town. Coral does not grow on grass, have some basic knowledge please", "The props are all
over the place, making the map too crowded. It's a beach map, I want it to have more sand and santorini vibe", "The props are really flat, not following the 25 deg rule. The coconut tree is too ugly". It was planned and drawn anew from that:

- **It is sand**, from the sea far into the land; what grass there is lies in it in islands, dry and short. Rock and roads are red earth. Coconut palms stand in small groups along the shore, olives and stone pines inland; here and there an agave or a
  prickly pear.
- **The harbour is a white town** (`maps/islands.py`): cubes with flat roofs that one lives on, vaults, blue domes, blue doors and shutters, steps up the outside, pergolas with bougainvillea, now and then an ochre, a rosy or a pale blue wall. It climbs in two
  terraces with whitewashed walls (`Land.terrace`) from the quay to the church between its windmills. Its ways are slabs of slate with whitewash in the joints (`Land.plaka`). Four shops show on their roof and on their counter what they sell; the inn is a ship
  that was turned over, limed and painted.
- **The Coral Court stands in its lagoon** (`maps/coral.py`): eleven houses, white too, each under a shell that somebody left, on platforms of stone with causeways between them. The lagoon is ankle deep and one walks through it, with foam and rings round
  one's feet (`Land.lay_lagoon`, `plinth`, `causeway`; the json's `wade`). Its water is pale over banks of sand, darker in the hollows, with a net of light over it.
- **Coral grows in the sea, and nowhere else.** Every coral, clam and stand of sea grass has its foot in the water (`shore.reef`); a bake with one on land stops.
- **Few things, each for somebody**, and no clutter on the sand. What stands there is built as a solid of which one sees the top (`maps/shore.py`).
- **One sees all of a round tower** (the user, on Wickhaven's potion house: "fix this by showing more from the body of cylinder house and less from body of rectangle house"): the house that leans on it begins where the tower is broadest.
- Where one is: small creatures round both towns (levels 15 to 17), the Night's between them (18 to 26), three lairs: the Lost Caravan, the Siren of Grey Water, the Bog Wyrm. The marsh that was drained for the people's fields lies there split and pale; the
  merfolk's old columns and lamps still stand in it.
- Roads: to Wickhaven and to Mossback, both over the northern border; the Fogbound Road joins the two towns.

### Map list

| Ch | Area | Type | Hub | Field ability used for secrets |
|---|---|---|---|---|
| 1 | Wickhaven Outskirts | Farmland route | **Wickhaven** | Light |
| 2 | Whispering Woods | Forest route | Wickhaven | Light, Vault |
| 3 | Ruined Keeper's Tower | Dungeon (tower) | Wickhaven | Light |
| 4 | Mossback Hills | Hill route | **Mossback camp** | Vault, Grow |
| 5 | Shrine of Dawn | Dungeon (shrine) | Mossback camp | Grow |
| 6 | Briarfield | Village + fields | Briarfield | Grow |
| 7 | Fogbound Road | Coastal route | **Saltmere** | Swim |
| 8 | Saltmere Harbor | Town + docks | Saltmere | Swim |
| 9 | Sunken Marsh | Marsh dungeon | Coral Court | Swim |
| 10 | Frozen Pass | Mountain route | **Orc Stronghold** | Push |
| 11 | Orc Stronghold | Town + cairn road | Orc Stronghold | Push |
| 12 | Frost Beacon | Peak | Orc Stronghold | Push |
| 13 | Cinder Desert | Desert route | **Ember Mines gate** | Mine |
| 14 | Ember Mines | Dungeon (mines) | Ember Mines halls | Mine |
| 15 | Ember Beacon | Volcano | Ember Mines halls | Mine |
| 16 | The Drowned City | Ruins | Concord ruins | Swim |
| 17 | Memory: the Council | Memory town | Concord (70 years ago) | — (Aldric alone) |
| 18 | Memory: the Choice | Memory route | — | — |
| 19 | Thornwall | Forest edge | **Sylvanreach** | Read |
| 20 | Vault of Whispers | Dungeon (library) | Sylvanreach | Read |
| 21 | The Hollow Gate | Dead field | — | **None** (see §10) |
| 22 | Wickhaven at night | Town (dream, then real) | Wickhaven | All |
| 23 | Eclipse Fields | Open field | Wickhaven | All |
| 24 | Siege of Wickhaven | Town defense | Wickhaven | All |
| 25 | The Road into Night | Route | — | All |
| 26 | Heart of Night | Dungeon | — | All |
| 27 | The Hollow Throne | Arena | — | — |

### Fast travel
Every **lantern post** Lio lights (one per hub, one at each boss lair after it's cleansed) becomes a fast-travel point. Fast travel is free and never sold.

---

## 4. Shadows and battles on the map

- **No random encounters.** Shadows sleep inside their **nest** (a pool of darkness, violet wisps drifting over it). A faint dark ring round it is the **trigger zone**.
- **Step into the zone → they rise and attack.** The fight happens right there on the map, in real time, with no transition: 3 waves rise out of the pool one after another. Lio can run out of the nest's area to escape; the shadows go back and the nest resets. Controls, waves, leash and defeat: [`combat.md`](combat.md).
- **Clearing a nest** cleanses it: the darkness pool becomes grass or stone, a **lantern post lights**, and the area around it brightens permanently. This is the old "stages start dark and brighten" idea, now physical: a route goes from dark to lit as you clear it.
- **Cleansed creatures stay in the world.** The piglet Truffle trots around the Bearclan farm; Old Grumbles naps across the pass; Biscuit sleeps on the porch. Every one of them shows up on the walls in Ch 24.
- **Nest preview:** long-pressing a nest from outside its zone shows its enemy count, element weakness/resistance and a **recommended power**. Too weak? The game suggests the Vigil, a meal, the other class loadout or a Trust quest.
- **Boss lairs** are a marked door or clearing at the end of each area, with the boss's shadow visible before you enter. After the first clear, a boss can be **re-fought once per in-game day** (its lair relights at dawn) for one more drop.
- **Respawning shadows:** cleared nests stay clean. At **night** (§6), weaker **stray shadows** wander lit routes: optional, quick fights for materials.

---

## 5. The Vigil (idle layer)

Unlocks in **Ch 3**, when Lio relights the Great Lantern in the Keeper's Tower.

- **What it is:** an endless ladder of waves at the tower. Lio "keeps vigil" automatically: in the background while the player explores, and while the app is closed (offline cap 8 h, 16 h with VIP). Boss wave every 10 waves.
- **Rewards:** gold and XP every wave; gear, gems, eggs and, very rarely, a diamond on **boss waves** only (see [`drops.md`](drops.md)). Art Pages and Lenses now and then.
- **Offline bonus:** Bramble's *Patience* lesson (Ch 5) gives **+5% offline earnings** for good; his Allied perk adds +2 h to the offline cap.
- **Vigil loadout:** the build used for the Vigil (see [`hero-builds.md`](hero-builds.md#loadouts)). You can explore with one class while the Vigil runs the other.
- **Rekindle (prestige)** resets **Vigil wave progress** (never the story, the map or the build) for permanent power.
- **The Vigil ticker** sits at the foot of the screen, between the thumbs: current wave, rewards per minute. Tap it to watch the Vigil fight live.
- Flick's offline notifications describe the Vigil (*"Held the tower all night. You're welcome. Legendary."*).

---

## 6. NPCs, time and Trust

### Day and night
- **In-game time:** 1 day = 24 real minutes of play. Time only passes while exploring and fighting on the map, not in menus, and never while the app is closed (the Vigil uses the device clock for offline earnings; the world clock doesn't).
- **Day:** shops open, NPCs follow **schedules** (Tom at the bakery in the morning, Hollis at the statue at noon, Rusk drilling guards in the afternoon).
- **Night:** NPCs go home, **stray shadows** wander lit routes (optional loot), some characters only appear at night (Mae lighting a candle in her window in Arc 7).
- **Sleep** in Mae's house (or any inn) to skip to morning. No energy meter, no penalty for staying up.
- **Story override:** some arcs lock the time. The Arc 8 siege is permanent night; the epilogue is permanent sunrise.

### Talking
- Every named NPC has **1–3 lines that change after each chapter** (the old "village chat"). This is where most "show the world changing" dialogue lives.
- **Quest givers** show a lantern icon over their heads.
- **Companions follow Lio:** choose one companion to walk behind him on the map (Flick always floats at his shoulder). Talking to the follower gives a short context comment about the current place; each companion has different lines.

### Gifts and Trust, in person
The Trust systems from [`races-gear-trust.md`](races-gear-trust.md) move into the world:

| Trust quest type | In the overworld |
|---|---|
| **Gift** (3 per race per day) | Hand items directly to that race's NPCs. Each NPC has liked and loved gifts (Thorga loves smoked fish; Kara loves rare ore; Coralie loves *anything* from the surface). |
| **Race quest** | Given by an NPC with a lantern icon; played out on the map. |
| **Village** | Walk to the empty lot in Wickhaven and build the district; the builders appear and work. |
| **Trust tier scenes** | At each new tier, the companion waits somewhere specific (Thorga at the cairns, Ithiel in the library) for a short in-world scene. |
| **Campfire Talks** | **Real campfires** on the map, lit after certain chapters. Sit down to play the talk. |

---

## 7. Cooking

Lio cooks meals that buff him for a while. It's Stardew flavor with a build purpose: many meals favor a class.

### Where
- **Mae's kitchen** in Wickhaven (full recipe list).
- **Campfires** on the map (simple recipes only, while traveling).

### Ingredients and recipes
- **Ingredients** come from the overworld: forage spots (mushrooms, herbs, berries), gifts from cleansed creatures (Truffle digs up truffles), shops (Tom's flour, Sal's seaweed), and the Vigil.
- **Recipes** are learned by talking to NPCs (each race teaches its dishes as Trust grows), found in the world, or **discovered by experimenting**: combine 2–3 ingredients and see what happens.
- About **36 recipes at launch**: 6 per race plus Wickhaven classics.
- **Brewing** potions uses the same kitchens and campfires from Arc 2 (see [`consumables-and-quest-items.md`](consumables-and-quest-items.md#1-potions)).

### Effects
- **One meal active at a time.** It lasts for a number of battles (story fights) or hours of Vigil time.
- **Pack a lunch:** one meal can be set aside for the Vigil while you explore.
- Meals are also **loved gifts** for NPCs.

| Example meal | Race | Effect | Best for |
|---|---|---|---|
| **Keeper Bun** | Humans (Tom) | +10 CON, +1 Resolve | Knight |
| **Smoked Ridge Fish** | Orcs (Thorga) | +15% two-handed damage | Breaker |
| **Hunter's Stew** | Beastkin (Ashfang) | +10% Dodge, +20% Rend damage | Assassin |
| **Silverleaf Cake** | Elves (Ithiel) | +8% crit chance | Archer |
| **Soup Bread** | Merfolk + Humans (Tom's invention) | −10% cooldowns | Mage |
| **Rock Roll** | Dwarves (Kara) | +20% construct HP | Artificer |
| **Mae's Tea** | Wickhaven | +10% XP | Anyone |

### Running gag: "rustic"
Lio is a bad cook. Every meal has a chance to come out **"rustic"**: 70% strength, a lumpy sprite and a new item description (*"Rustic Keeper Bun. Technically bread."*). Mae's deadpan reaction plays the first time. The chance drops as Lio cooks more, and the Hearth node *Grandma's Kitchen* halves it. Lio never gets it to zero.

### Never sold
Recipes, meals and ingredients are never sold for real money or diamonds.

---

## 8. Saving

- **Save at lantern posts.** Every lit lantern post (and Mae's bed, and inn beds) is a save point. Saving is instant: tap the post.
- **What a save locks in:** position, story progress, items found, chests opened, Trust and **pencilled Mastery points** (they become permanent, see [`hero-builds.md`](hero-builds.md#no-respec-but-no-accidents)).
- **Always kept, even without saving:** diamonds (bought or dropped), Radiant gear bought, talismans bought or used, Vigil earnings and Rekindle progress.
- **Saved the moment they happen:** every **forge attempt** and **gem removal** (success or failure, gold and talismans spent). Closing the app or loading an older save can't undo a failed forge or a broken gem. Money spent must never vanish, and the Vigil runs on its own.
- **Suspend (not a save):** if iOS closes the app (a phone call, low memory), the game resumes exactly where it was **once**. The snapshot is deleted on resume, so it can't be used to undo choices.
- **Lantern posts are frequent:** at least one per hub, one per lair, and one every few nests, so a session never loses more than a couple of minutes.
- **Save slots:** 5, all free. Each slot is a different Keeper (class pair) for that playthrough.

---

## 9. Field abilities (the world needs other races)

Each companion brings one **field ability** that opens paths in the overworld. The theme becomes a navigation rule: **Lio can't reach everything alone.**

| Ability | From | Joins | Opens |
|---|---|---|---|
| **Light** | Flick | Ch 1 | Lights dark areas; light radius grows with hero rank; reveals hidden doors |
| **Vault** | Wren | Arc 1 | Jumps fences, gaps and low walls |
| **Grow** | Bramble | Arc 2 | Grows moss bridges and vine ladders; lets Lio talk to animals |
| **Swim** | Coralie | Arc 3 | Swims canals, rivers and the sea (Coralie tows Lio) |
| **Push** | Thorga | Arc 4 | Shoves boulders, breaks ice walls |
| **Mine** | Kara | Arc 5 | Breaks cracked rock, mines ore veins |
| **Read** | Ithiel | Arc 7 | Reads elven runes, opens sealed doors, translates old signs |

- An ability works whenever its companion has joined, whoever is following. The companion pops in to do it (a 1-second animation, then back).
- **Backtracking rewards:** every region hides secrets behind **later** abilities, so old areas are worth revisiting: chests, Lenses, and **Aldric's journal pages** (each gives 1 Mastery point, see [`hero-builds.md`](hero-builds.md#mastery-points)).
- Field abilities are **never sold**, and they never block the main story path beyond the chapter they're introduced in.

---

## 10. Show, don't tell: what the overworld adds

| Story beat | How the overworld shows it |
|---|---|
| The gate opens a little more every arc | Lio **walks through it**. In Arc 1 he has to go round by the rocks; by Arc 3 the sign is a plank over the canal; in Ch 23 the gate is gone. |
| Wickhaven changes | NPC schedules, new districts, new residents. Sal parks by the canal; the orc lodge and dwarf forge share a wall. |
| The statue | It's in the square you cross every day: pigeon → shadowed face → crack → gold seam and scarf. |
| **Arc 6: Aldric pushes everyone away** | In Memory mode, allies walk up to Aldric. The **Talk** button over them shows **"…"** and Aldric walks past. The player *can't* ask. |
| **Ch 20–21: Lio goes alone** | No follower, no Flick. **The light radius shrinks to almost nothing** and the map is dark. Every field ability is greyed out: *"You didn't ask."* |
| **Ch 22: Ask for help** | Literally: walk through Wickhaven at night and **talk to each companion** to bring them back. Each conversation relights part of the town. |
| Every kindness comes back | Cleansed creatures live in the world and show up for the siege. |
| Unity | Field abilities: the world physically needs all six races. |

---

## 11. Wickhaven (hub town)

The town the player returns to all game. Built like a small Stardew-style town.

| Place | What's there |
|---|---|
| **Mae's house** | Home. Bed (sleep and save), **kitchen** (cooking), Elise's chest, the window candle, Lio's room (outfit wardrobe). Mae at the table with her teacup. |
| **Statue square** | Aldric's statue, the notice board (side quests), Hollis's museum booth. |
| **The gate** | The story's progress meter (see §10). Sal's window, then Sal's stall. |
| **Tom's bakery** | On the market, a pretzel on its roof. Shop (bread, buff buns). The floor Lio used to sweep. |
| **Lina's** | Beside it, a spool and a needle on the roof. Clothes: Woven gear, cloaks, hats. |
| **Yarrow's apothecary** | On the street from the gate, a round white tower with a green flask over its door. Potions, tonics, herbs. |
| **Dora's** | Across the lane from it, flowers on its roof, a glass house and a garden. Flowers (gifts). |
| **June's shop** | At the western end of the high street, an egg in its nest on the roof. Pet gear and supplies. |
| **The green** | Left of the market: a walk between flower beds, and three carts: Dora's flowers, **Marlo's Glimmer Cart**, Linnet's toys. Cabbages and pans stand on the market, books over the river. |
| **Hob's smithy** | By the gate, swords and a shield on its gable. Gear shop, **forging** and **enchanting with gems** (see [`items.md`](items.md#10-forging-and-enchanting)). |
| **Guard yard** | Rusk, Wren's training post, the **Training Yard** (test pencilled Mastery points against defeated bosses). |
| **Keeper's Tower** | The Great Lantern and **the Vigil**. |
| **Henderson farm** | Biscuit, outside the gate. **June's Hatchery** and the **Pet Barn** (pets, a side system: see [`pets.md`](pets.md)); her shop is in town. |
| **Race districts** | Six empty lots that fill in as races join: beastkin longhouse, merfolk canal, orc lodge, dwarf forge (Kara's forge), elf grove. |
| **Lantern post** | Fast travel. |

---

## 12. How the script maps to the overworld

The written script (v0.4) mostly stays as is. Scene types move onto the map:

| Script scene type | Now plays as |
|---|---|
| **Comic** | Unchanged (full-screen panels) |
| **Story scene** | An **in-world cutscene** with map sprites, at the chapter's start or end location |
| **Stage moment** (stage 5) | An event at **nest 5** on the route, played with map sprites |
| **Battle banter** (stages 3, 7) | Unchanged, during the battles at nests 3 and 7 |
| **Boss** before/after | Before: at the lair door. After: in-world, showing the cleansed creature |
| **Campfire Talk** | At a campfire on the map |
| **Village chat** | Walk-up NPC lines (1–3 bubbles), updated per chapter |
| `[SHOW]` beats | Staged with map sprites wherever possible (walking, gestures, objects) |

Required reading budget stays at **~2 minutes per chapter**.

---

## 13. Art impact

New asset types (see [`../characters/README.md`](../characters/README.md) for specs):

| Asset | Spec (placeholder) |
|---|---|
| **Tiles** | 16 × 16, a tileset per region (Wickhaven, forest, hills, coast, marsh, snow, desert, mines, ruins, elf forest, night) |
| **Overworld character sprites** | 16 × 24, **4 directions**, walk (4 frames each), idle (2), talk (2) |
| **Camera** | The view is 16:9 on every screen, 640 × 360 where whole pixels allow it (else down to 540 × 304; beside it the screen stays dark): ~40 × 22 tiles. Every area is 960 × 480 px, so no view shows its end |
| **Lio's class variants** | 6 weapon/stance sets (Knight, Breaker, Assassin, Archer, Mage, Artificer). Fights happen on the map, so the sprite that explores is the sprite that fights. |
| **Combat effects, monsters, nests** | See [`combat.md`](combat.md#8-art-and-animation-work-list) |
| **Portraits, comics** | Otherwise unchanged |

**Scope warning:** this is the biggest change so far. Every named character now needs a 4-direction overworld sprite, and every chapter needs a handcrafted map instead of a stage background. Rough estimate: **2–3× the art and level-design workload** of the pure idle version. Launch stays at Arcs 1–5 (see Decisions); the art plan has to budget for it.

---

## 14. Monetization

- **Real money buys two things:** diamond packs and **VIP** (VIP Lifetime, one-time: offline cap 8 h → 16 h and the auto-attack button; VIP Monthly, subscription: the same plus daily diamonds). Diamonds buy Radiant gear and talismans at **Marlo's Glimmer Cart** in Wickhaven's market (or the Shop tab). See [`economy.md`](economy.md).
- **Cosmetics** (outfits, follower cosmetics such as Thorga's festival cloak or Coralie's tank covers) are earned in play, not sold.
- **Never sold:** field abilities, fast travel, map access, Trust, recipes, save slots, Vigil speed. (Longer offline time comes only with VIP.)

---

## 15. Unlock order

| Arc | Overworld features |
|---|---|
| 1 | Walking, talking, Wickhaven, Light (Flick), Vault (Wren), **the Vigil** (Ch 3), day/night, fast travel, saving at lantern posts |
| 2 | Grow (Bramble), followers, gifts in person, first campfire, **cooking**, **First Path** (Ch 5) |
| 3 | Swim (Coralie), Wickhaven canal district |
| 4 | Push (Thorga), **Second Path** (Ch 12) |
| 5 | Mine (Kara) |
| 6 | Memory mode overworld (Aldric, no help) |
| 7 | Read (Ithiel), then the dark solo chapter |
| 8 | All abilities back; Wickhaven fully explorable at night |
| 9 + post-game | Every region revisitable for secrets; Night+ replays; Shadow Rifts |

---

## Decisions
- **Launch scope: Arcs 1–5** (Ch 1–15, about 27 hours). The script is written to end launch content on Arc 5's cliffhanger, and every system unlocks by Arc 5. Arcs 6–9 follow as updates.
- **No fishing.** Foraging, shops, cleansed creatures and the Vigil already cover ingredients; fishing would be a new minigame for little gain. It can come back as a post-launch idea.
