# What is being worked on

Note of 2027-01-02, brought up to date with page 86.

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
| **66** | Waterfall, soft lights, open woods, hills, rocks, chimneys, the townsfolk's eyes | open |
| **67** | Camps to farm in, new grass, new water, a muted land, no more roads to the camps | "1. The paths are too small 2. The statue at the center of the town is not good 3. I don't like the wall around the town. Should leverage the terrain here and there instead of relying on the wall only" |
| **68** | Wide paths, Aldric's statue drawn anew, a town held by its land instead of a wall; and your list of bugs | "The scale of the houses and the NPCs are not making any sense, the houses are too small" (said while it was being made) |
| **69** | **Houses at the people's measure, and the town laid out anew for them** (`b846ac54`, web build `08ff33b1`); after it, in the game: shadows find the way round a house | "Too many mini obstackles around the map, affecting the movement of the player. We want to guide them, but also want to let them explore/juke the mobs around when fighting" |
| **70** | **Open camps, and a hitbox only for what is big by its type** | open; said while it was being made: "Don't limit them by pixel, limit them by the type of props. E.g: small rocks or the clothes hanging poles won't have hitbox, while trees and bushes will, etc", "Also don't enclose the mob camps, it's hard for player to juke around the mobs" |
| **71** | **Your whole list of these days checked again, thing by thing, and what was still wrong in it put right** | "next map"; then, when the next one was half planned: "Pause the new map. 1. Double check Wickhaven, I think the assets are still very flat and not a top-down view. Check references from the internet then fix it 2. Need to rework the camps' placement and map layout. Put the town at the corner of the map. Low-level & friendly-looking mobs should be nearby the town, while shadow mobs & bosses should be further." |
| **72** | **Everything on Wickhaven drawn anew, seen from 25° above** (the first of the two) | open; on my first picture of houses, seen from 45°: "Bugs. Tilted them by 45 deg is too much, maybe 25 deg is ok", with red circles where roofs lay over each other like paper and windows, a chimney and a bell were half hidden |
| **73** | **Wickhaven laid out anew: the town in its corner, friendly creatures round it, the shadows and the bosses far off** (the second of the two) | on my first plan of it: "The roads layout are too rectangle. I don't like it"; on the page: "1. The above section is too empty and cannot be reached 2. The section below is bugged, 2 houses are stuck together", "3. The mid section of the town (market) is too crowded, need to rearrange the props and extend the section 4. Bugged houses", "Need more stone paths within the town" |
| **74** | **The town made roomier and paved, the land above it opened** | open; said while it was being made: "The water here is too rectangle", "Push the house back a little bit. Also use only 1 type of stone path for the whole town", "Bridge is bugged", "House bugged out on the road"; on my picture of the finished town: "I want some flowers here, along with a few carts (different variants of market) selling other stuff. Some of the houses are specified for selling stuff to the player (clothes/potions/weaponry/etc) so their looks need to be different comparing to normal houses" |
| **75** | **Flowers and carts on the green, and shops that one knows as shops from afar** | "Continue with mossback hill. Also need to update the visual of thorn boar, dusk hare, rot stag, dusk fox, fox wolf, rot treant,"; "Btw the chickens are walking backward in wickhaven, need fix too"; "Bug in potion house window , the wheel is not circle around (the center part animation got only 2 frames)" |
| **76** | Those three bugs in Wickhaven | your walk through it: twenty-nine notes, word for word below |
| **77** | **Seven beasts drawn anew, every sprite on a small indexed palette, and your twenty-nine notes on Wickhaven** | open |
| **78** | The HUD for a phone, with ability buttons for all six classes | open |
| **79** | **Mossback Hills anew, and the road that leads into it from Wickhaven** | "Shadow of the statue is blocky which is incorrect", six pictures of bugs, "The beehive on the left is flat, the right one is ok", and two more bugs |
| **80** | Mossback's village tidied | the same walk through it |
| **81** | **Your bugs, and a rule against each kind of them that every map is checked by** | "Next build, check the props that have bold black border and reduce theirs (flowers, beehives, etc)" |
| **82**, **83** | **No thick black borders any more, and what the double check of your list still found** | "Add a few more NPCs for Mossback so it looks less empty comparing to Wickhaven"; "Bug in waterfall in Wickhaven" |
| **84** | **Sixteen more people in Mossback, three new folks among them; the foot of the waterfalls** | "Next map"; "After moving the character in game, the scene got pulled back which causing the player nausia. need to be fixed" |
| **85** | **The camera goes with Lio and does nothing else**: no running ahead, no sliding back, no pull to lantern posts. And **nothing cuts a slice off him** when he stands beside it ("bug, player got clipped here", at the statue's steps) | open |
| **86** | **The Saltmere Coast, the third huge map, and the roads into it from Wickhaven and Mossback** | open; on my first version of it, which was never published: "1. The quality of this map is not ok, especially the corals town. Coral does not grow on grass, have some basic knowledge please 2. The props are all over the place, making the map too crowded. It's a beach map, I want it to have more sand and santorini vibe. 3. The props are really flat, not following the 25 deg rule. The coconut tree is too ugly. Review and refine the map" |

## What comes now

Saltmere waits for your verdict. After it, each on your word:

- **Saltmere's own creatures.** Until now those of the other two maps live there. Planned: a gull, a hermit crab, a jelly and a seal pup for the friendly places, a deckhand and a diver for the shadows.
- **The other regions**: Frostpeak, the Ember Mines, Concord, Sylvanreach, Wickhaven at Night, the Heart of Night. Each gets its borders in `art/src/maps/world.py` first, then references, then a pilot that you see before the whole map is made.
- Something to spend gold on, and gear that drops; bodies, blows and Arts for the other five classes.
- The game's package grows with every region, and GitHub takes no file over 100 MB: before the next one or two, regions have to become packs of their own that are fetched when one walks over.

## What page 86 brings

**The Saltmere Coast** (6144 x 2880 px, chapters 7 to 9), planned and drawn anew after your three points:

1. "Coral does not grow on grass": the merfolk's Court was a town of corals on dry land. Now it stands **in a lagoon**: eleven white houses under shells, on platforms of stone with causeways between them. One wades through it, with rings round one's feet.
   The 130 corals, clams and stands of sea grass on the map all have their foot in the water (counted on the finished map), and a bake with one on land stops from now on.
2. "too crowded ... more sand and santorini vibe": the harbour is a **white town with blue domes on two terraces** over the bay, with a church, windmills whose sails turn, pergolas, bougainvillea and slate paving with white joints. The land is sand from the
   sea far up, and what lay about on it without a purpose is gone.
3. "The props are really flat", "The coconut tree is too ugly": what stands there is drawn anew as solids of which one sees the top, the **palm** first of all (`art/src/maps/shore.py`, `islands.py`). The old drawings are out of the code.

- Nineteen hunting grounds, seven of them friendly ones round the two towns, and three lairs. 41 people, 36 of them new; 19 are about at night (`docs/characters/supporting-cast.md`).
- **The roads**: south out of Wickhaven and south out of Mossback. Both end in Saltmere's north, and the Fogbound Road joins the two towns.
- Wickhaven's **potion house**: it is the old one again, as you wished, and one sees the whole round tower ("fix this by showing more from the body of cylinder house and less from body of rectangle house").
- New in the builder: whitewashed terraces, lagoons, causeways, wading, the grass of the dunes, round shadows under round houses.
- Looked at for it: [Petixel Greek Islands](https://ardonie.itch.io/petixel-greek-islands) for the roofs and domes, [Tropical Shores](https://seliel-the-shaper.itch.io/tropical-shores) for palms and sand. Nothing of them was taken over.

## What page 84 brings

- **Mossback is as lively as Wickhaven** ("Add a few more NPCs for Mossback so it looks less empty comparing to Wickhaven"): sixteen more people with rounds, lines and names of their own, 29 by day in the village (there were 15; 2.5 to a screen,
  Wickhaven has 2.2) and 14 by night (there were 8). Three new folks: hares of the turf row, badgers, otters by the river. The stalls have keepers; at night a drum and a song at the fire, and a night watch with a lantern on its round.
  Twice as many animals about the houses. Everybody is listed in `docs/characters/supporting-cast.md`.
- "Bug in waterfall in Wickhaven": beside a fall the wall is rock right down to its foot now; water had stood under it, painted as if it fell, and a splinter of rock between the two (`Land.fall`). Mossback had the same in small.

## What page 82 brought

- **No border is black, and none is thicker than one pixel** (your words of 2027-01-02: "check the props that have bold black border and reduce theirs (flowers, beehives, etc)"). Measured on all 1,080 kinds of things on both maps: flowers had two dark
  rings, the stacks of wood, the tents and the hives two rows of black. Now each line is a dark shade of the thing itself; round what stops one still clearly darker than round what one can walk through (`kit.slim`).
- From going through your thirty notes of the morning once more, for Mossback too: a boat that lay in a meadow lies on the river's bank; the two pools in the Felt Yard move as all water does; a guard stands at the western gate, too (Rowan, a wolf with an
  ash spear); snow lies on the striped awning and on the round hives; no bench stands with its end in a wall; no stack of wood touches a roof.
- The builder opens land that trees shut off only where trees stand in the way (it had tried it through a cliff).
- **Page 83**, the page alone: when the sky was set to snow, the stalls and benches were gone until the snow's pictures had come. Now the land stays as it was until then.

## What page 81 brought

Your walk through Mossback with the phone (2027-01-02, 10:31 to 11:06), point by point, each put right as a **rule of the builder**, so that no later map can have it again (`Land.apart`, `Land.crowded`, `Paths.behind`, `_shadow` in `art/src/maps/kit.py`):

- "Shadow of the statue is blocky which is incorrect": what stands on a round foot throws a round shadow. Aldric's statue, the towers of the gate, the turtle, tubs, drums, wells, toadstool houses.
- A bench in a lantern before the fox's house, a drum in a tent, a wash tub behind a flower bed with a bush before it: no two things stand in one another any more, nothing stands in or right before a bed, no lantern before a house. On both maps
  a good hundred things went a step aside, some twenty had no place of their own and are gone.
- The guests' house with a post on the cliff's edge: a house stands on level ground with its whole front. (The rule found two more, one of them in Wickhaven.)
- The pointed post in a hole with a toadstool and a second hole behind it: the old border is a row of holes now, nothing grows in them, and no tree grows into the new fence.
- The pyre's square shadow; the boulders in the waterfall's lip and on the wall beside it: gone, as in Wickhaven.
- "The beehive on the left is flat": the shelf of hives has a roof that one sees from above, a deep bench and round hives (`mossgoods.skeps`).
- The log ends painted on the long house's wall: a real stack of firewood stands before it now (`lodges.firewood`).
- Found on the way: Hollis walked behind the statue, Abel stood in Greta. Nobody's round leads behind things now, and no two people stop at one spot. Banners have shadows.
- On the phone: the line under the map fits, and the small map has no empty strip below it.

## What page 79 brings

**Mossback Hills, the second huge map, and the road to it.** After "finish the mossback village. Right now it's houses and props quality are low, remake them until they reach the level of Wickhaven. Also we want to connect Wickhaven with Mossback
village, so align the layout of Mossback so we can travel from Wickhaven to Mossback smoothly. We can have transition loading page between 2 places, but to travel between Wickhaven and Mossback we have to go on a road. This rule should be aligned
with other maps in the future too." Your verdict is open.

- **The village anew**: some twenty-five houses, of thirteen kinds, built with the same builder as Wickhaven's town but of what the beastkin have: logs, fieldstone, moss, shakes, reed, felt; round doors in rings of stone; carved heads where the boards cross
  over each gable (`art/src/maps/lodges.py`). The chief's hall with a roof on its roof; five shops: the hive (honey), the two toadstools (the healer), the tent with its own roof (felt), the carver's shed, the kite maker.
- **Its ways** are flat stones in moss, whole stones only; a square with the council fire, a market with five stalls, a well, beds of flowers, carved posts, lanterns whose arms end in heads, rune stones (`art/src/maps/mossgoods.py`).
- **The road**: Wickhaven's western road comes in at Mossback's eastern edge at the same height and width; its three walls of rock, its brook and its woods go on there. Lio keeps his height and his step; while the next land is fetched one sees him
  walk on along the road, under him the name of where he goes, and nine lanterns that light up one by one. All borders are written down in `art/src/maps/world.py`, and a bake that keeps to none of it is refused: that is the rule for the next regions.
- "This is too ugly and unacceptable" and "I hate that log (the dark hollow part), update it to something else": the Fallen Giant lies slantwise now, a whole trunk with moss, mushrooms and stubs, and its end is sound wood with year rings. No hole.
- "This section is weird" (the Peat Moor): one bog with tussocks, reeds and a plank walk over it, no more ponds of two colours side by side.
- "Remember the 25 deg top-down rule", "Remember the color palettes rule": everything new is built as solids from 25 degrees; every thing on the map has a palette of its own (12 colours up to 24 px, 16 up to 48, 32 above), and the check now counts each
  one of them.

**Page 80** tidies it after a look at double size: two flower beds, a well, a cart and a rack of hives stood half behind other things, four lanterns before the farm's windows, the pyre on Signal Hill threw a square shadow, and the hedgehogs' camp reached
onto the paved lane.

**What is open:** your verdict on Mossback, the HUD and the pages since 72. After that the next region on your word (Saltmere, Frostpeak, Ember Mines, Concord, Sylvanreach, Wickhaven at Night, Heart of Night): each has its border in `art/src/maps/world.py`
first. And: something to spend gold on, gear that drops, bodies and Arts for the other five classes.

## What page 78 brought

**The HUD**, built by an agent of its own after "let's spawn a separated subagent to build the HUD of the game to replace the current placeholder HUD", "He forgot the abilities of the hero. Also I want the boss
name/health bar on top" and "Make the sub agent create abilities buttons for all the classes". Your verdict is open.

- Lio's block, the small map, the bag and the book, the joystick and Attack, all drawn for a phone; with a keyboard the thumbs' controls make way for keys.
- A boss's name and bar stand at the top, between Lio's block and the map.
- Four round Art buttons round Attack for all six classes (24 icons). The Knight's four Arts really work in the game, as on the page; the other five classes have their buttons but not yet their bodies, blows and Arts.
- The icons also stand on the preview page, in the tab Arts.
- All 32 test parts: 3235 checks, none failed.

## What page 77 brought

**The beasts** ("update the visual of thorn boar, dusk hare, rot stag, dusk fox, fox wolf, rot treant"; there is no fox wolf, so both wolves): all seven are drawn by hand in all eight directions (`art/src/handdrawn/beasts/`), six of them on one skeleton with four legs, the
walking tree for itself, each with blows of its own and thirteen new effects. The heavy ones (boar, stag, treant) are not pushed about, and no blow breaks their moves. "The foots are not connected to the body": the legs grow out of haunch and shoulder. "Bug here" (the
hare's ears in its kick): they stand up, or lie flat along its back.

**The colours** ("Quantize your sprite to an indexed color palette"): `scripts/art index`. Lio, people, companions and mobs have 16 colours each (they had 55 to 148), things in the hand 8 to 12, bosses, effects, floors and tilesets 32, the ground of a whole region 48, of which a
screen shows about 26. One palette for all that belongs together (all views of a mob, a person and its shadow), picked from the colours that were drawn; single stray pixels are cleaned up. Run it again after anything that draws.

**Your walk through Wickhaven**, note by note:

1. "I don't like these grasses on the rock wall": nothing grows in the rock any more.
2. "Move this baguets table to down right, next to the light pole": it stands right beside the lamp.
3. "Make these flowers wiggle": flowers, ferns and reeds bend away from whoever walks in them, row by row, and stand up again.
4. "The NPC here is blocked by the view": Rusk stands before the gate, where one sees him, and the bake stops if anybody stands hidden behind something. "A few more guards": six new ones in steel hats with spears; nine keep watch by day, and nine by night.
5. "The dialog bubble must has the highest z-index": what somebody says lies over lamps, lit windows, snow and the HUD.
6. "Snow on barrel looks clipped": snow lies on a lid as a cushion with an edge of its own.
7. "Opened chest should be kept open": it stays open and empty, until the next day when he is far away.
8. "The table is quite huge": tables are as high as a belt, half as broad as they were.
9. "Stripped flag pole are placed onto road": no garland hangs over a street any more, poles and all.
10. "These water are static": all clear water moves, down to the ponds of the geese and frogs.
11. "This part of the bridge is mismatched with the river bank": a river is as broad as the arches it runs through, and its banks run into the bridge's walls.
12. "The waterfall was clipped": at both sides it ends in single threads over wet rock.
13. "The chickens animation are in sync": every animal has a pace and pauses of its own.
14. "Props that can be walk-through should have lighter/slimmer border": light coloured outline = one walks through it, dark outline = it stops one. By type, on every map.
15. "Make some variants of smaller props": eight benches, ten sorts of boxes, seven barrels, carts with seven loads, hand carts, barrows, baskets, tables, three wells, and five kiosks (tea, cheese, fish, juice, pots): `art/src/maps/stuff.py`.
16. "The wooden bay is bugged": landing stages are drawn anew. They lie over the water, on posts that stand in it, and throw a shade on it.
17. "The post is missing shadow": the lantern posts have one.
18. "This log shadow is bugged": what lies at a slant throws its shadow from its own foot line.
19. "The draw order is bugged": the bake finds what is drawn behind a thing it stands before, and moves it.
20. "I don't like this stair": stairs of stone, worn in the middle, between boulders.
21. "Remove the purple top of this watch tower": it is open now, with a fire basket and a horn.
22. "These tombs are ugly": a crypt whose door stands open, a chest of stone with its lid pushed across, a grave dug open.
23. "I meant you to create different variant for the bench in how they are placed", "Side view for the bench too": benches stand four ways now, seen from the front, from behind and from both sides, and each looks at something: the fountain from three sides, the river, the
    street, the falls. Some carts point the other way. The round juice bar is drawn anew, and nothing is cut off by a roof any more.
24. "These rocks should not be here": the lip of the waterfall is free.
25. "This barrel looks unmatched": gone from behind the fish stall.
26. Your reference for names and levels: over every creature and everybody in town stands the level in gold and the name in white, in small letters of our own, and a slim bar of health once it has been hit, not before. Twenty kinds have shorter names now
    (`docs/characters/bestiary-art.md`, "What they are called in the game").
27. "The border of pass through props are too light": the fourth of the five that I had laid side by side, as you picked it.
28. "The rocks are not matched with the rock wall": no loose boulders lie on the cliff beside the falls, its own stones run up to the water.
29. "Do not put any prop to block the roads, both basically and visually": the bake keeps every road free now. Some forty trees and rails before roads are gone, and as many lamps, carts, signs and tables stand beside them.

To see it: **Maps** and **Shadows** tab, or `/play/`.

## What page 76 brought

- "The chickens are walking backward": in the chickens' pack the rows for left and right are the other way round than we had written down. Hens and roosters in Wickhaven look where they go now, and so do the two roosters in Mae's yard, which had it wrong all along.
- "Bug in potion house window": the tower is round and its windows were flat, so the right one hung over the corner onto the shop's wall. Windows in a round wall now bend with it (`bent` in `houses.py`), on the two other round houses and the Keeper's Tower as well. The
  herbs that were crammed in between window and shop are gone, and the shop window stands in the middle of its wall.
- "The wheel is not circle around": the mill's wheel has sixteen boards and eight spokes, and its six drawings turned it by one board: then the spokes jumped back. Twelve drawings now, a whole spoke on. The axle behind it is of iron, not brown: it looked like a spoke that
  stands still.

## What page 75 brought

"I want some flowers here, along with a few carts (different variants of market) selling other stuff. Some of the houses are specified for selling stuff to the player (clothes/potions/weaponry/etc) so their looks need to be different comparing
to normal houses":

- **The green left of the market**, where your circle was: a paved walk winds over it, with four flower beds (tulips, daisies, roses, bells in drifts of one colour, dark earth in a ring of stones, no corner anywhere), benches and lamps. Whoever lives in town walks round the beds.
- **Six carts, each of another shape and with other wares** (`art/src/maps/carts.py`). On the green Dora's flowers under a striped cloth, Marlo's wagon with its patchwork roof and gems on velvet that flash now and then, and toys under a round parasol with
  pinwheels that turn. On the market Odo's heap of cabbages and a tinker's pans and jugs, in place of two of the six alike stalls. Over the river a little house on wheels full of books. Whoever sells stands beside his cart.
- **Six shops that no neighbour looks like** (`art/src/maps/shops.py`), each with a shape and a roof of its own, an emblem as big as a person, a shop window with what there is to buy, and wares beside its door:
  *weapons*, Hob's smithy: an iron roof, the forge's chimney, swords and a shield on the gable, an open forge with an anvil from which sparks fly; *clothes*, Lina's: rose tiles, a spool with its needle, a dress and a coat in the window; *potions*, the
  apothecary: a round white tower under a pointed green hat, a green flask over the door, a cauldron that stands before it; *bread*, Tom's: a pretzel on the roof, loaves and a cake in the window; *flowers*, Dora's: a roof on which flowers grow, a glass
  house, and a garden with sunflowers; *pets*, June's: an egg in its nest on the straw, hens in their boxes, a kennel. At night their windows shine.
- **Five new people** sell there: Yarrow (potions), Hanne (fruit), Tobin (the tinker), Linnet (toys), Tilda (books). 34 live in town now, it was 29.
- One hut made room for Dora's garden, so there are 40 houses in town.
- Nothing can be bought yet: gold has no use before the next step ("Next", 2). Who sells what is written down in `docs/systems/items.md`, "Shops".

To see it: **Maps** tab, or `/play/`.

## What page 74 brought

Your points on the town, one by one:

1. "The above section is too empty and cannot be reached": the land above the town is its **upper quarter** now. Three new stairs lead up the cliff, by the chapel, behind the hall and by the mill. Up there stand a windmill whose sails turn, with two
   corn fields, a barn and four houses; sheep graze, a child's kite flies, and a bridge over the river above the falls leads to a fifth house, a round one. **The Cherry Hill** is a tenth place of friendly creatures: bumblebees and dew slimes, level 1.
2. "2 houses are stuck together": every house in town was placed anew, with grass between it and the next. There are 41 instead of 47, seven of them on the cliff, so that each has room. The bake stops from now on if two stand nearer than 22 px, or if
   one stands on a street, on a cliff or in the water, or hides a street behind it (`Land.crowded` in `kit.py`).
3. "The market is too crowded, need to rearrange the props and extend the section": it is **1.9 times as big** and has two parts. Aldric stands by himself before the hall; the six stalls stand round the fountain by the river, each with room to walk round it.
4. "Bugged houses": the mill is drawn anew, a high part and a low wing, and its wheel faces us and turns in the water. The house across the river stands back from the bank.
5. "Need more stone paths within the town": stone covers **31 % of the town's ground, it was 14 %**. Streets go round behind the hall, along the south and up the cliff, lanes join them, and a stone path goes to every door.
6. "Use only 1 type of stone path for the whole town": streets, lanes, yards, door paths and bridges are all of the same cobbles.
7. "The water here is too rectangle": under the wheel the river has a bay with a winding bank (`Land.bay`).
8. "Push the house back a little bit": the mill stands 18 px further from the water.
9. "Bridge is bugged": all six bridges are drawn anew: a wall with pillars on both sides, arches over the water, and the street goes on over them.
10. "House bugged out on the road": seven houses had a corner on a street, and my check let that pass. Now grass goes round every house, in the country too, and only the path to its door crosses it; some thirty houses were moved for that, most of them by a few px. The bake
    stops if a street comes nearer than 8 px to a house. Where paths meet, the grass between them ends round, not in a spike (`Land.fillet`).

Found on the way: on both sides of the great gate the lower street ran into a rock and went on behind it, on page 73 too. The rocks begin below the street now, and the bake stops if a street runs into rock.

To see it: **Maps** tab, or `/play/`.

## What page 73 brought

"Put the town at the corner of the map. Low-level & friendly-looking mobs should be nearby the town, while shadow mobs & bosses should be further."

- **The town stands in the north-east corner**, with the cliff and the waterfall at its back, the mill brook at its side and Mae's hill next to it. Nothing of it was lost: the same 47 houses, market, gate, tower and mill. Above it, along the edge
  of the cliff, goes a walk from where one looks down on the roofs.
- **The further from the gate, the more dangerous.** Two rivers part the land into three strips, each with one bridge on the western road:
  1. *Round the town, levels 1 to 4*: nine places with **seven new creatures**, none of them a shadow: geese, dew slimes, hedgehogs, bumblebees, radishlings, toadlings and frogs (two or three colours each, drawn by code like the shadow folk). A goose
     meadow right outside the gate, the washing stones at the river, the orchard, hay, beans, turnips, the shore of the mere, a pond, a ring of toadstools. They don't die, they make off, and nothing violet is to be seen there.
  2. *Over the first river, levels 5 to 9*: seven camps of the shadows in and round the woods, and the Gloomhound.
  3. *Over the second, levels 10 to 14*: the five worst camps, the Thornmother in the darkest wood and the Shade Sentinel in the far corner.
- **"The roads layout are too rectangle. I don't like it"**: every road, lane, river and cliff was drawn anew. They wind, part at slanting angles and widen where they part. Only bridges, stairs and the last steps to a door are straight.
- **The woods are planted by the land now**: one group in each gap between ways, camps and water, as big as the gap allows, with open ground between them. Before, the pattern was a random one and fell on lanes and camps.
- **Nothing grows in front of what somebody put there**, and a tree counts as cover now: that found a post behind a tree, spears that stuck out behind a throne like feathers, and a dozen more.
- **Those who live in a camp no longer stand inside each other**, and the frame of every cliff winds, also where a hill bulges out to the side (there it was cut off along a straight line, which you had ruled out).
- Measured: before something stops him he runs 205 px straight on average (215 on page 72), in the town 211 (162), in the camps 247 (249). Of 780 runs beside all that stops him one was held up with a way round close by, between two trunks at the map's western edge.
- **A friendly place pays like a camp**: after fifty of them it is "in uproar" for half a minute, as a shadows' fire burns warm. They come twice as fast then and leave twice as much.
- **At night a lamp burns in each field where people work**; the shadows' side stays dark.
- To see it: **Maps** tab, or `/play/`. The creatures are also in the **Foes** tab ("Creatures round the town"), each with its moves and how to beat it.

## What page 72 brought

"The assets are still very flat and not a top-down view": they were. A house was a front with a roof painted above it, a barrel was seen from above and the shed next to it from the side. I compared with a pack made for just this view
(Cainos, *Pixel Art Top Down - Village*) and with Slynyrd's Pixelblog 3 on projections. Both say the same: one slant for everything, and never mix two. So:

- **One slant for everything: 25° from above**, as you said. What lies flat shows 47 % of its depth, what stands upright keeps its height, tops are lightest and fronts darker. It is one number (`SLANT` in `art/src/maps/slant.py`), and
  every drawing takes it from there.
- **Houses are solids now, not pictures laid over each other** (`art/src/maps/houses.py`): each roof, wing, gable, dormer, turret and chimney has a place in space, and for every pixel the nearest one wins. So two roofs meet in a
  valley, as roofs do, a chimney comes out of the slope it stands on, and eaves throw a shade on the wall. One sees the whole roof from above, both slopes, the left one lighter.
- **Nothing is half hidden.** Each house counts how much one sees of every window, door, sign, bell and chimney, and isn't built if something covers one. All 51 pass.
- **The great gate, the Keeper's tower, the mill, the statue's steps, the fountain and the well** stand on the same slant: round things are ellipses of one shape.
- **All props are drawn anew** (`art/src/maps/goods.py`): stalls with a roof and a counter one looks onto, barrels, crates, baskets, sacks, tables, benches, carts, chests, fences, beehives, woodpiles, haystacks, tubs, signposts, lamps. And all
  that stands in the 21 camps: tents, dens, fires, tombs, drums, racks, cages, the sawmill, the quarry, the wreck.
- People, animals and the ground stay as they were: they were drawn on this slant already.
- In the market five things overlapped; each has room of its own now.
- Seen from 25° a house is less deep than before, and that showed a bug in the game: shadows right in front of one waited for their turn there, and an archer shot at Lio through it. Now they look whether something stands in
  between and come round it (`_behind`, `_past` in `game/scripts/actors/foe.gd`; the region test lets four kinds do it).
- To see it: **Maps** tab, or `/play/`.

## What page 71 brought

"Double check my list above": every point you named on this map since 2026-12-30 was held against the published map, with a measurement or a sheet of pictures of every single case (all chests, ducks, crows, baskets,
bales, lanterns, puddles, flags, people, all 6,641 things with their hitboxes). Most of it held. This did not:

- **Walls that nobody could see.** Two things that stop Lio were joined whenever less than 46 px lay between them, though he is 20 px broad: a limit by pixels, just what you had ruled out. Now only a gap that he
  doesn't fit through is shut. What looks open is open.
- **He got stuck, even on open grass** (in the game only). A safety net from page 68, there to take him out of things, put him back again and again: whenever his foot only touched the upper edge of a house, a fence or a
  rock, and also on spots with nothing there at all, because the engine's own test for "is this point inside" errs in rare places. Now it is counted exactly, and he gets out of small nooks by himself. In 780 random
  runs beside all that stops him he was held up 34 times although there was a way round close by; now not once (`_glide` in `game/scripts/actors/hero.gd`, `shut` in `game/scripts/levels/region.gd`; the region
  test runs 70 of them and asks 991 of those places).
- **One camp still had a wall**: the palisade behind the Last Clearing. It is gone, so none has one any more.
- **Some types stood on the wrong side**: mushrooms with a trunk are trees, a single bale is a bale like those in a stack, the head-high barricades are walls, broken columns are ruins, beans as high as he is are bushes. They stop
  him now. And a small foot is no longer thrown away because it is small.
- **Great and crooked trees had their foot in the middle of the picture** instead of under the trunk: he ran through half a trunk and was stopped beside it. Each of the 17 has the foot now that its roots stand on.
- **Things that nobody could see and that stopped him** (two boulders behind the lighthouse, rocks behind houses), and things half hidden behind others (a bench behind crates, spear racks behind a standing stone,
  a market bench behind a stall). The bake finds them by itself now, for every map to come: it moves them to where one sees them, or leaves them out (`Land.uncover`).
- **Land that one saw and could not get to**: a meadow with a tarn north of the Mushroom Ring, the bank under the town's eastern hill, the isle in the west. A small bridge and a trodden path lead to each, and a chest waits there
  (19 now). The bake stops if any map has such a place (`cut_off`).
- **At night blue front doors and blue bricks shone like windows**, on 23 of 49 buildings. Only glass does now.
- The well no longer stands in front of the inn's tables, and there is one table less.
- Measured on the whole map: before something stops him he runs 155 px straight on page 69, 223 on pages 70 and 71 (in the camps 164, 272 and 269). 534 things stop him now, 395 did on page 70: small trees and
  bushes, whose foot had been dropped for its size, count again, as the rule says. He runs as far as before because the walls between them are gone.
- The camps pay as on page 70 (all 21 with the computer player).

## What page 70 brought

- **The type of a thing decides whether it stops Lio.** Trees, bushes, houses, fences, big rocks, tents, huts of straw and the like do. Small rocks, the poles of washing lines and flags, posts, lamps,
  signs, baskets, sacks, crates, barrels, carts, benches, tables, logs, gravestones, stakes, fires and burrows don't. It is one table, `HITBOX` in `art/src/maps/kit.py`: to move a type from one side to the
  other, add its name there or take it out. The next maps go by the same table.
- **No camp is shut in any more.** The palisades, hedges, spikes and rows of bales or stones round them are gone, and so is the wood right behind them. Before, 13 % of all directions led straight out of a
  camp's middle; now it is 56 % (what is left are cliffs, water and the edge of the map). Four to eight big things stand at each rim, far apart, to run round.
- **Fewer things in the way everywhere**: 395 things stop him (it was 669). The woods are groups with land to run through between them, no bush stands alone in the open (a small shrub is a bush too), the fields are fenced on
  two sides instead of four, and the Fallen Chapel's hill has three flights of steps.
- **He doesn't stick to edges**: along a slanted one he keeps his pace, and round a tree or a corner he steps aside by himself (`_glide` in `game/scripts/actors/hero.gd`).
- **A lantern post or a boss's lair opens only when he stops on it and no shadow is after him.** Until now the travel map popped up in the middle of a fight whenever he ran past a post, and seven of the twelve
  posts stand near a camp. If he stops there while he is hunted, a short note tells him why nothing opens (`_opens` in `game/scripts/levels/region.gd`).
- The camps pay as much as before (all 21 measured with the plain computer player, old map against new).
- To see it: **Maps** tab (tick "Walls and exits" to see in red what stops him), or `/play/`: the game starts on the market place.

## What page 69 brought

Your words: "The scale of the houses and the NPCs are not making any sense, the houses are too small". They were: a house was three times as high as a person, and a door
came up to the shoulders.

- **Every house is drawn anew** (`art/src/maps/houses.py`): doors 26 x 46 px for people of 33 to 35, floors of 50, windows of 20 x 25, chimneys, knee braces, stone steps. A cottage is some 120 px
  high now, a town house 170 to 210, the inn, the town hall and the chapel more.
- **The inn, the shop, the town hall, the chapel, the mill, the smithy and the Keeper's tower** are drawn by the same builder now, not cut from the packs. The chapel has a coloured window that
  glows at night.
- **The town is laid out anew**: 47 houses and the tower on the same streets (57 small ones before), no two alike, no door hidden, no street covered. The great gate and the street lamps grew too.
- **Fewer things in the way**: barrels, benches and crates stand at the walls instead of out on the grass, and signs hang over people's heads.
- **One gets to every door**: the bake stops now if a front door can't be reached on foot, and the way to each is at least 32 px wide. Lamps stand at the edge of a street, never before a house.
- **In snow** every roof is white, with some of its tiles showing, and no door is snowed over any more.
- Everybody's round leads to the new doors; Mae's cottage, the two farms and the goose herder's house grew as well.
- **After page 69, in the game only: shadows find their way round a house, a den or a bush.** They walked straight at Lio and trod on the spot for good when something stood between. Now they feel along
  the wall for the shorter side and come round (`_past`, `_shorter` in `game/scripts/actors/foe.gd`), and in a camp they step aside for each other instead of blocking each other. The camps are as hard and
  pay as much as before (measured with the plain computer player).

## What page 68 brought

- **The paths are twice as wide.** Paved streets 92 px (they had 46), lanes in the town 58 (28 to 34), roads between towns 100 (50 to 62), the trodden lanes to the camps 50 (24 to 30), the path to a
  door 32 (20). Stairs, bridges and jetties went with them; the great gate's opening is 92 (it was 32). 24 of the 57 houses moved a little to make room, one of them out along the eastern road.
  Lamps, benches, barrels, wells and signposts step beside the street by themselves (`Room.near` in `art/src/maps/wickhaven.py`).
- **The wall is gone, the land holds the town**: the cliff with the waterfall behind it, Mae's hill and a new knoll in the west, a new brook in the east with a bridge for the road, and in the south
  two new shoulders of rock. Between them stands the one thing that is built: a new great gate, two round towers with pointed roofs and a timbered room over a wide arch. In the west and in the east
  two stone piers with lanterns, and the guard.
- **Aldric's statue is drawn anew by hand** (`art/src/maps/aldric.py`), after the notes in `docs/characters/main-cast.md`: warm bronze with verdigris in the creases, natural proportions, hair swept
  back, a short beard, chin up, cape in the wind, Kara's greatsword before him, the lantern held out over the market place. He stands on three steps of stone, 170 px tall in all. By day a dove sits
  on his head, at night his lantern burns. The one before was the Mirror Knight's figure, recoloured green.
- **Your list of 2026-12-31**, each in your words, and what was done:
  - "The chests are bugged": their picture hung 6 px over the ground. They stand on their shadow now, and the generator puts none where something hides it (three were behind bushes).
  - "The crows are bugged behind the decoration": they sit in nests, on branches and sacks where one sees them (`art/src/builders/crow_sits.py`: sitting and sleeping, drawn for all directions),
    come down when Lio is near, and fly over what stands about, not behind it.
  - "Bug on these haybales", "This part is bugged" (the black egg between bushes), "Perspective of these baskets are incorrect", "These props perspectives are bugged (the wood & the wood table)",
    "Some radishes are bugged", "Lantern is bugged": straw caves, thorn dens, baskets, tubs, woodpiles, logs, the saw table, the nests and the spilt load of turnips are drawn anew, all from the
    same slant from above: one looks into them and onto them.
  - "Duck is bugged": it swam on the grass of the island. Ducks keep 14 px off the shore now, and a test follows them.
  - "Remove the camp mark (purple circle with C letter)": gone, from the ground, the trunks, the banners and the drums.
  - "these puddles are not making sense", "When 2 puddles are collided to eachother, they must be linked into 1": puddles are poured into one shape with one edge, and only where they have a
    reason (suds from the tubs to the brook, mud where boars lie, ooze where slimes come up, water among the graves).
  - "There are multiple lanterns laying on the ground randomly": all gone. The posts along the lanes stay, they lead to the camps.
  - "Need to increase the hitbox of the houses and bushes, etc. [...] It must be intended to lead the player": 4,522 small boxes became 736 closed outlines. Posts, lamps and candles stop
    nobody, bushes and stones stop him all across, houses are 34 to 56 px deep, gaps that are too narrow are shut, and he slides along every edge. Trees stand in groups along the
    ways, the middle of each camp is free, and what stops him there stands along the rim and leads to the dens.
- The camp "Under the Wall" is now **the Washing Stones** by the brook (level 2, 18 shadows): tubs, suds and the town's washing, which nobody has dared to fetch since the Night came.
- To see it: **Maps** tab, or `/play/`: the game starts on the market place.

## What page 67 brought

Your words: "We don't have to have paths lead to the mob camps, and the mob camps are quite simple now. Try to use grasses and guide the player in a more interesting way". And on 2026-12-31, while I
was making it: "2 things: 1. The mob camps are too small and the numbers of the mobs are too few. We need to consider the time that players will spend there to farm the mobs. No one like to run
around too much 2. The grass visual is bad. See https://youtube.com/shorts/OaRg269C_iI?si=koc5SHRFDkMnMuS0 and https://youtube.com/shorts/2JaqA4cokh4?si=D8gKj36EZwGP6meF for grass & water", "Let's change the
color of our grassland. I prefer the reference color, but not that exact color", "I think our grassland color is too vibrant".

- **The 21 camps are three to four times as big and hold three times as many**: 16 to 24 shadows each, 434 in all (it was 6 to 8 each). Every one is a place of its own: a goose meadow with
  stolen eggs, a sawmill behind a palisade, a chapel whose graves stand open, burrows round a mud hole, a ring of mushrooms, drowned graves with drums, a fort of logs.
- **Lio stays, they come.** Whoever falls comes out of a den (tent, burrow, straw cave, thorns, grave) again after 6 to 8 seconds. While he fights, six are after him at any time and three strike.
  Gold and light fly to him, and light mends him a little.
- **The fire**: 50 fallen shadows make the camp's fire burn warm. Their hoard lies there, and for 30 seconds they come twice as fast and leave twice as much. The small bar under the map shows it.
- **How long it takes**, measured with a plain computer player in a camp of its own level: a level in about one minute at 1 and 2, two to four at 3 to 5,
  four to nine at 6 to 12, and 23 in the last camp. The next shadow is nearly always within 110 px. It uses neither potions nor Light Arts; the Fallen Chapel (8) and the High Stones (12) are the hard
  ones, where it barely lasts two minutes, and in the Last Clearing (14) it falls after one.
- **The grass is drawn anew** after your reference: tufts with blades that open like a goblet, a dark outline, dark ground and a frayed edge under them, in closed patches. It lies flat under Lio's
  feet, rises behind him and springs. His sword mows it, and shadows notice him later in it.
- **The water is new**, in the six layers of your reference: the bank, trees, reeds and piers mirror in it and waver, it laps at the near shore, strokes go with the stream, drops make rings.
  Reeds and water lilies grow in it.
- **The land is a muted olive** near your reference and not the same; trees, bushes, flowers, earth and the violet grass are tuned to it.
- **No road leads to a camp any more.** The wind does: every crest that runs through the grass, and the seeds in the air, go towards the nearest camp. Then there are lanes trodden through the grass
  with things that somebody lost along them, crows circling over some camps, violet light at night.
- To see it: **Maps** tab (move the mouse through the grass), or `/play/`: out of the south gate and left to the Goose Meadow, level 1.

## What page 66 brought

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
  much again at night, and is back after 25 seconds. Nineteen chests, full again each morning.
- **Levels**: each makes Lio stronger and healthier and heals him. In the arenas he fights with his old strength, so the bosses are as they were.
- **Map** (key M, or tap the small map): levels, lairs, lantern posts. At a post: go to another one, rest until the next time of the day,
  or travel to the other lands.
- Gold, level and things are kept between visits. **Gold can't be spent yet, and gear doesn't drop yet.**

## Next

1. Your verdict on the town as it is now (pages 74 and 75), and what it asks for. Then, on your word, the other eight regions the same way, one after another: Mossback, Saltmere, Frostpeak, Ember Mines, Concord, Sylvanreach, Wickhaven
   at Night, Heart of Night (without the skulls that stand there now).
2. Then something to spend the gold on, and gear that drops (`docs/systems/drops.md`).

How: `art/src/maps/` (see `art/README.md`), `page/js/region.js`, `game/scripts/levels/region.gd`, `game/scripts/levels/life.gd`, `game/scripts/purse.gd`,
`scripts/godot test region`, `scripts/godot shots region`.

## Waiting for you

- A verdict on the 25° view (page 72), on the new layout with its friendly creatures (page 73), on the roomier town (page 74), and on its shops, carts and flowers (page 75).
- Words of yours on the open camps and the hitboxes (pages 70 and 71), on the houses (page 69) and on the paths, the statue, the town without its wall and the repaired camps (page 68). Of page 67 you named only the paths, the statue and the wall; the camps and the farming, the grass, the water and the colour of the land, and the
  waterfall, the lights and the woods of page 66 have no word of yours yet. When Wickhaven is right, the other regions get the same: towns that wind, life, shadows, soft
  lights, open woods, grass, real camps. First the game file has to be split
  by region (GitHub takes no file over 100 MB; it has 56 MB with one map, and each map is about 9 MB).
- Verdicts on the shadow folk, pages 58 to 62, and on the fights of chapters 15 to 26.
