# Villains and Bosses

> **Core rule:** almost every enemy in the game is **something that was lost or left alone**, wrapped in shadow. Beating a boss **cleanses** it, and the cleansed form is shown right after the fight. The player should learn by Ch 1 that the monsters are victims, so Aldric being the final boss lands.

---

## 1. Shadow design language

| Element | Rule |
|---|---|
| **Body** | The silhouette of the thing consumed, wrapped in drifting **violet-black smoke** (`#120E1C` `#2A1F3D` `#4A3866`). Edges are ragged and animated (2-frame smoke flicker). |
| **Eyes** | Ember orange `#FF8A3D`, like coals. Two dots for small enemies, slits for bosses. |
| **What's left inside** | Each shadow shows **one clue** of the real thing in its normal colors: Gloomhound's collar, the Siren's white flag, the Ice Warden's message tube. This is the "show, don't tell" hint. |
| **Cleanse animation** | The smoke burns off from the outside in with gold sparks (8 frames), revealing the real creature, which shakes itself off. |
| **The Book's things** | Anything touched by the Book is **grey-violet** `#8A7AA8` with **ink** details (black drips, writing on the surface) instead of smoke. |
| **Never** | Gore, skulls as decoration, demonic horns. Scary through darkness and silence, not blood. |

### Normal enemies (by region)
| Region | Common shadows |
|---|---|
| Whispering Woods (Arc 1) | Shadow crows, gloom-wolves, bramble-snakes (lost birds, stray dogs, vines); murk and cinder slimes |
| Mossback Hills (Arc 2) | Thorn boars, dusk foxes, shadow scarecrows, dusk hares |
| Saltmere Coast (Arc 3) | Fog crabs, drowned lanterns, net-wraiths |
| Frostpeak (Arc 4) | Frost wolves, snow shades, ice bats |
| Cinder Desert / Ember Mines (Arc 5) | Sand scorpions, slag imps, mine shades (the miners of the mine-cart roads) |
| Concord Ruins / memory (Arc 6) | **Silent shouting ghosts** of all six races (translucent, no sound), Long Night shadows |
| Sylvanreach (Arc 7) | Ink moths, rot-treants, page wraiths, rot stags, ink slimes |
| The siege (Arc 8) | The black army: every enemy type from Arcs 1–7 at once |
| Heart of Night (Arc 9) | Hollow knights (smaller copies of the Hollow Keeper), ink shades |

**Playable** (Combat tab: a "shadows" arena per region, and the siege; Foes tab: every kind with its moves; `index.html`
`SHADOW_FIGHT`, `SHADOW_GROUPS`). Every kind fights one of five ways (Rusher: runs in and bites; Brute: slow, a slam in
front of it; Shooter: keeps its distance and spits bolts; Caster: hangs back, sinks and bursts up under Lio; Swarm: flies,
circles and dives). Arc 1's first five (gloom-wolf, shadow crow, thorn boar, murk and cinder slimes) are those five ways;
every other kind also has **one ability of its own**, no two alike (checked with the bosses', in their own namespace):

| Shadow | Ability | | Shadow | Ability |
|---|---|---|---|---|
| bramble-snake | Thorn Whip (one line) | | sand scorpion | Burrow (comes up under Lio) |
| dusk fox | Zigzag (three dashes, each re-aimed) | | slag imp | Slag Glob (a slow bolt leaving burning slag) |
| dusk hare | Hop Hop Hop (three hops at Lio) | | mine shade | Cave-in (rocks falling toward Lio) |
| shadow scarecrow | Straw Burst (straw out every way) | | Long Night shade | Two Cuts (two cones) |
| fog crab | Fog Surge (a ring rolling out) | | silent ghost | Hush (a closing mark on Lio) |
| drowned lantern | Lantern Glare (a sweeping beam) | | ink moth | Ink Dust (two rings rippling out) |
| net-wraith | Fishing Net (a tether; a column breaks it) | | rot-treant | Root Grab (drags Lio in, then snaps) |
| frost wolf | Frost Howl (a ring round it) | | rot stag | Antler Charge (a line) |
| snow shade | Snowball (bounces off the walls) | | page wraith | Written Lines (lines in sequence) |
| ice bat | Ice Shards (a fan of three) | | ink slime | Ink Blot (follows Lio, then stays) |
| hollow knight | Shield Wall (hit it from behind) | | ink shade | Ink Step (a dash leaving ink) |

Art: the CraftPix hunt animals, slimes, orcs, swordsmen and vampires recoloured onto each region's shadow ramp
(`art/src/builders/craftpix_assets.py`), and PixelLab for the snake, scarecrow, crab, lantern, bat, scorpion, moth and treant
(`art/src/builders/mob_assets.py`; hurt and death drawn in code).

---|---|
| Whispering Woods (Arc 1) | Shadow crows, gloom-wolves, bramble-snakes (lost birds, stray dogs, vines) |
| Mossback Hills (Arc 2) | Thorn boars, dusk foxes, shadow scarecrows |
| Saltmere Coast (Arc 3) | Fog crabs, drowned lanterns, net-wraiths |
| Frostpeak (Arc 4) | Frost wolves, snow shades, ice bats |
| Cinder Desert / Ember Mines (Arc 5) | Sand scorpions, slag imps, mine-cart shades |
| Concord Ruins / memory (Arc 6) | **Silent shouting ghosts** of all six races (translucent, no sound), Long Night shadows |
| Sylvanreach (Arc 7) | Ink moths, rot-treants, page wraiths |
| The siege (Arc 8) | The black army: every enemy type from Arcs 1–7 at once |
| Heart of Night (Arc 9) | Hollow knights (smaller copies of the Hollow Keeper), ink shades |

---

## 2. The Hollow Keeper

| | |
|---|---|
| **Role** | Main villain. Leader of the new Long Night. |
| **Who** | Aldric's soul, bound to the Dark by the Book's price |
| **Appears** | As the **black knight**: background of Arc 3 → duel in Arc 4 (Ch 12) → helmet breaks in Arc 7 (Ch 21) → final boss Arc 9 (Ch 27) |
| **Personality** | Tired, few words, heavy. Still Aldric underneath: corrects Lio's stance, tells him to go home. Never cruel. |

**Look.**
- **Towering knight**, two and a half times Lio's height in Chapter 12 (drawn by hand, 79 px, all eight views); in Chapters 21 and 27, until they are
  drawn anew, about 1.5× (a 48 × 64 sprite; 96 × 96 as the final boss).
- **Cracked black plate armor** in the shape of Aldric's old Keeper armor (same pauldron, same coat cut, now a tattered black cloak). Grey-violet light **leaks through the cracks**.
- **T-shaped visor**, nothing visible inside but two dying-ember eyes.
- **Frost** on the gauntlets and boots: everything he touches ices over (Mae's "cold hands").
- The **black lantern**: the same hexagonal shape as the family lantern, but black iron with a **violet flame**. Its dented corner is on the **same side** as Flick's lantern's dent (players who look closely will notice).
- Wields a black version of the Dawnbreaker greatsword.

**Palette.** Armor `#1A1622` / `#2E2838` · Crack light `#8A7AA8` / `#B8A8D8` · Frost `#C9E4F0` · Eyes `#FF8A3D` · Lantern flame `#9A6AE0`

**Stages of decay (shows the story).**
| When | Change |
|---|---|
| Arc 3 | Distant silhouette only. Never in the same place twice. |
| Arc 4 (Ch 12) | Full armor, a few hairline cracks. |
| Arc 7 (Ch 21) | Armor badly cracked, shadows pour out. **Helmet splits**: Aldric's face, grey, tired, ember eyes. |
| Arc 9 (Ch 27) | Helmetless on the black throne. Phase 1: full armor. Phase 2: armor flaking. Phase 3: barely holding together; his light flickers between violet and gold. |
| Freed | Armor falls away like burnt paper: an **old man in a plain brown coat**, white beard, warm face. Frost melts from his fingers when Lio holds his hand. He turns to gold light, feet first, and drifts into Flick. |

**Signature animations.** Dawnbreaker Cut (a black arc of fire, with the journal page flashing beside it); the lantern swing (screen goes dark from the edges); the stance tap (taps Lio's left foot forward with the flat of the blade).

**Portrait expressions (helmet off).** Neutral (tired), sad, angry, **gentle** (signature: the ghost of the statue's smile).

---

## 3. The Unwritten Book

| | |
|---|---|
| **Role** | The "Book of Evil." Grants power at a price. True antagonist of the series. |
| **Origin** | Unknown (Part 2). Appeared in the elves' vault a thousand years ago, vanished seventy years ago. |
| **Voice** | Never has a face or a voice actor. Speaks only in **text that writes itself** in dark ink, bold italic. Polite, patient, reasonable. Never threatens; only offers. |

**Look.**
- A large, old, **closed** book bound in pale grey-violet leather, no title, no lock. Corners capped in tarnished silver.
- When open: the pages are **blank**, and ink writes itself across them in elegant handwriting. Ink drips upward, off the page, like smoke.
- It floats a little above the ground, pages turning by themselves. In the Arc 9 temptation it's the only lit thing on screen.
- When defeated it **snaps shut** and flutters away like a scared bird.

**Palette.** Cover `#8A7AA8` / `#5A4A78` · Pages `#E8E2F0` · Ink `#120E1C` · Silver `#C2C8D1`

**UI presence (show, don't tell).**
- The Book's lines appear as faint ink at the **bottom of the screen**, over companion bubbles (Ch 20), not in a speech bubble.
- The Arc 9 **ACCEPT THE BOOK** button uses the Book's palette and handwriting: it should look more beautiful than any button in the game.

---

## 4. Boss roster (27 chapters)

Size: S = 48 px, M = 64 px, L = 80 px, XL = 96 px.

### Arc 1 — It Picked You (Wickhaven)
| Ch | Boss | Size | Shadow form | Clue left visible | Cleansed form |
|---|---|---|---|---|---|
| 1 | **Gloomhound Alpha** | M | A huge smoke wolf with ember eyes | A **frayed red collar** with a bell | **Biscuit**, the Hendersons' ancient sheepdog |
| 2 | **The Thornmother** | L | A towering tangle of black thorns with a sorrowful face | **Amber sparks** among the thorns | **Old Mother Oak** |
| 3 | **Shade Sentinel** | M | A suit of hollow armor full of shadow, guarding the ruined tower | A **leather journal** visible through the chest plate | Rusty empty armor; **Aldric's journal** |

**How many abilities a boss has.** Every boss has at least 3 and at most 6 abilities that hurt (an ability is an attack or a
behaviour with its own warning, such as a summon), and the count rises with the arc and with how hard the boss is meant to be: Arc 1
**3-5** (the Gloomhound 5: Bite, Pounce, The Hunt, Howl, Call the Pack; the Thornmother 5: Lash, Bramble, Snare, Weep, Crows; the Shade Sentinel, the arc's last boss, 5:
Cleave, Whirl, Shield Rush, Shade Blade, Quake), Arc 2 **5-6**, Arc 3 **4-6**, Arc 4 and the finale **5-6**. Each boss's set
should cover every range it fights at (close, mid, far), so neither hugging it nor running away is safe.

**Every ability is unique.** No two abilities in the game, across all bosses (and, separately, all mobs), work the same
way. An ability's mechanic is its shape (cone, ring, line, circles, missiles, charge, leap, wave, pull, beam, wall, mark,
guard, orbit, safe spot, ripple, summon) plus its variants (a combo, a lunge, a thrust; a ring with a safe middle or a second
band; missiles that bounce, come back, split, home, spiral, fan all round or leave a trail; lines in a cross, in sequence or
wall to wall; circles that follow Lio, fall in a checkerboard, walk toward him or linger; charges that ricochet or leave a
trail; leaps that chain or send out a shock; waves with a gap, closing in or coming twice; a pull or a push). The pair is the
ability's signature, and the preview page checks that no two share one (`gbCheckSigs`, `window.GB_DUPES`). Summons are told
apart by what they summon. The Hollow Keeper is one knight fighting three times, so his moves are one list he shows more of
each time, not copies. In Chapter 12 each of them is a lesson, with a way of its own to turn it (below).

**Playable in the preview page** (Combat tab, and the Foes tab with each move and how to beat it; `index.html`
`BOSS_FIGHT`). Everything they do is telegraphed in red and can be walked or Stepped out of; numbers are first guesses.
All 27 bosses are playable. Those that the Godot game has too are below; from Arc 2 on each boss is data (`BOSS_FIGHT`: its abilities, phases,
script), and the Foes tab lists every ability's tell, hit and how to beat it.
- **Gloomhound Alpha:** a hunter. Bite up close; Pounce chains straight into a Bite; **The Hunt** (its signature): it runs a half circle round Lio, its line following him, then locks and lunges from behind (a column in the way: it pounces over it). At half HP it Howls and two gloom-wolves join; they fall with it. The Godot game has all five moves too (`game/scripts/actors/hound.gd`).
- **The Thornmother:** rooted; she shapes the arena. Thorn Lash (two lashes and a whip-crack band); **Bramble Hedges** (her signature): thorn lines that stay as hedges for 4.5 s, walling Lio in; Creeping Roots (eruptions walking from her toward him); Weep (thorns all round her except at her trunk: run in, not out); from half HP crows and bramble-snakes. Cleansed: Old Mother Oak.
- **Shade Sentinel:** slow, heavy, never stops. Cleave; **Whirlwind** (its signature): it spins and walks Lio down, the ring going with it; Shield Rush (crashes into columns, DAZED) chaining into a Quake (two shockwaves that blow him back); Shade Blade, thrown out and back. From half HP every Cleave ends in a Whirlwind. The Godot game has all but the Shade Blade (`game/scripts/actors/sentinel.gd`). Cleansed: nothing gets up; the suit lies there, old and rusty, with Aldric's journal in its chest plate.
- **Bramblebeast:** whatever stands before him he runs down. **Gore Toss** (his signature): Lio flies up and lands hard a long way off; Stampede: he paws the ground, charges to the wall, wheels round and charges again (into a column: DAZED); Quill Burst: his thorns fly out all round, and leave lines of brambles; Bramble Wallow against whoever stays at his side (thorns round him, then a wider band: back in!); from half HP he Squeals and two thorn boars join, who go when he does. The Godot game has all five moves (`game/scripts/actors/bramblebeast.gd`). Cleansed: Truffle, with the curly tail he had all along.
- **The Mirror Knight:** all that he does, he does with mirrors. As the fight begins the shrine's pool runs out over the whole floor, and whoever stands on it stands in it, too, upside down. Twin Slash: his reflection climbs out on Lio's other side, and both cut at once; Wrong Reflection: he sinks into the floor, the reflection at Lio's feet is *his* now, and where it stops he breaks up through it; **Hall of Mirrors** (his signature): mirrors rise round Lio, he is in every one, and out of each in turn comes a lunge (the golden one is he himself: smash it, and he falls out and lies open); Mirror Ray: light goes from his shield to one mirror after another, and through Lio; Mirror Shield: a blow from the front flies back at Lio, his back is open. At half HP the smile cracks, and the floor with it: Which One Is You? (Lio's own reflection climbs out and does what Lio did a second ago; its blade cuts whoever is there, the knight, too), three cuts, Wrong Reflection twice, four mirrors, two rays, and his reflection guards his back. All that is glass breaks at one blow, and he feels that blow. The Godot game has all of it (`game/scripts/actors/mirror_knight.gd`, `mirrors.gd`). Beaten, he breaks like glass; the pool is whole again with only Lio in it, and the gold sparks sink into Lio's hands.
- **Shadowed Pip:** a child who can't sleep, and the dark that plays his own games with Lio. His arena is a bedroom at night: he blows out the day, it gets dark from him outward, and only the three candles mother left still burn. **In the light of a candle nothing hurts Lio, once:** the candle takes the blow for him and goes out; when its wick has done smoking, one blow lights it again. A blow on Pip in that light hurts him half as much again. Pat-a-cake: two hands as big as Lio come up out of the floor and clap, from the left and the right, then from above and below; Shadow Puppets: he holds a hand before a candle, and on the floor a wolf opens its jaws round Lio, or a bird flies through the whole room; Under the Bed: his arms sink into the floor, and hands shut where Lio stands, again and again; **Hide-and-Seek** (his signature): he ducks, and there is one blanket too many: they run about and lie still, his has toes, and somebody sobs under it (that blow counts twice; under the others there is nobody: BOO!); Boo!: down he goes, and up right beside Lio; Fwooo: he blows Lio away, and out go the candles before him, but it does no harm. At half HP he blows out every light, there are eyes in the dark, and he holds up his toy: the Guard's Shadow, as big as a house, sweeps, thrusts and treads. The Godot game has all of it (`game/scripts/actors/shadowed_pip.gd`, `bedtime.gd`). Beaten, the blanket burns, and it gets day again, from him outward: a boy with a wooden guard in his arms.
- **The Lost Caravan:** it wants all there is. Fog comes in over the arena before it does, then two eyes in the fog, and it comes across at a gallop, on its two arms. **What it takes from Lio shines through its canvas,** and every blow on it shakes a light out for him to pick up. Mine!: its arms shoot down red lanes, one straight out of its hood and one round from its side; a hand that has him has a light of his, and a blow anywhere on the arm makes it let go, and hurts the wagon; Lost Cargo: a crate, a barrel and a sack come down round Lio and burst on the floor (boards and straw, staves and a splash, a cloud of flour); their wrecks stay there, and a blow bats one back into the wagon, or to bits against a wall; All of It!: it drives from piece to piece and picks up what it lost; Through the Fog: it drives out, where nothing can touch it, shows its eyes at the left or the right, and comes across Lio's row, twice; **Circle the Wagons** (its signature): four barrel carts out of the fog follow it round Lio, closer and closer, until every hand on them grabs for the middle, but one blow breaks a cart. It sees nothing in its own fog: a column in its way, or its own cargo, and off comes a wheel; the same if the last piece of its road is gone. Then it is DAZED for 3 s, until a hand has fetched the wheel. At half HP the fog closes in and it circles at once; three arms, four pieces, three times across with three carts behind it, five carts round Lio. The Godot game has all of it (`game/scripts/actors/lost_caravan.gd`, `fogbound.gd`). Beaten, every light flies back to Lio, and the fog burns away from where it fell: the same wagon by day, its driver, one of the crew on a crate and one of the merfolk in his barrel cart, all in patched blue jackets.
- **The Siren of Grey Water:** what she sings, the water does. As the fight begins grey water runs in over the floor, wave after wave, and Lio wades in it from then on; a white flag swims round in it, and up she comes with her black rock. **Her song can be turned against her: one blow, and whatever it carries goes home.** The Refrain: she beats time with the flag, and each stroke sends out a note that hangs over a ring; a bar later the water leaps up under them, in the same order and to the same beat. A struck note turns gold, flies back at her (3 % of her HP), and nothing leaps there; two of them in one refrain and she is off-key: DAZED. Tail Slap for who comes close, and its wave throws back who stands beside it; Siren Song: it draws Lio to the reef, and three fishing boats with him, their lanterns dark. A blow lights one, and it comes about and sails home, and the song gets weaker; all three, and she is DAZED; the ones that reach the rock go to pieces, and it gets stronger. Behind a column nobody hears it; Undertow: she dives, and rock and all are gone but for the white flag that circles him. Then she comes up under his feet and throws him. Who strikes the flag has her: she is flung onto another rock, DAZED; **Hold the Note** (her signature): the water takes the note's shape, as sand does on a plate that sings, and leaps wherever it is loud, first where Lio stands; the next time, wherever it was still. The last one is loud everywhere but at her rock, and then she is out of breath: DAZED. At half HP the tide is dark and high, and two drowned voices sing after her, so the water leaps from three sides in canon (one blow, and one is still); six notes, two shapes, three times out of the deep. The Godot game has all of it (`game/scripts/actors/siren.gd`, `sung.gd`). Beaten, she falls into the water while Coralie's notes come in from the shore, bright and a little off-key; the water gets clear from where she lies, and a grey-haired merfolk woman sits in it, still clutching the white flag.
- **Bog Wyrm:** her marsh was drained, so the Marshmother put on a skin of its last mud, and the mud does the fighting. As the fight begins the floor cracks and dries from the middle outward, something goes round Lio under it, closer and closer, and it breaks out and says all that it ever says: *GLRRRRBBBLLL.* **Where it is dark its mud is wet: keep off. Where it is pale it is dry, and one blow breaks it** (5 % of its HP, and it is DAZED). Under the floor, where nothing can touch it, it does one of three things in turn. Breach: the floor heaves behind Lio, then two rings; it bursts out of the one, right under him, flies over in an arch and dives into the other, twice. In the air it can be struck, and he can run through under it. Stitch: a seam of red dashes through the spot where he stands, and it sews itself through the floor along them. Between two stitches nobody is hurt; the first loop of a seam dries, and who breaks it cuts the thread; if nobody does, it pulls the thread tight, and loop after loop slams down. **Gulp** (its signature): its mouth opens in the floor, and the mud turns round it and draws him in. Swallowed, his lantern shines through its neck: it chews three times and spits him over the marsh, unless he strikes it three times from inside (HIC!, and out he comes, and it is DAZED). If it gets nothing but mud, it has to come up. Then it is up beside him: Head First for who stands near (its head comes down like a hammer, and is stuck in the mud to its eyes); Shake, like a wet dog: it rains mud, and its own coat is dry from head to foot; and if nobody breaks that, it slips out of it, and the Old Skin is left standing there, empty, and topples over on him (one blow, and it is crumbs). At half HP it roars once more, *GLRRBL!*, and sews two seams at once that cross under him; three leaps, three strikes, ten gobs. The Godot game has all of it (`game/scripts/actors/bog_wyrm.gd`, `mire.gd`). Beaten, the mud burns off her, and the water comes back up through the cracks: lilies open on it, and a giant blue salamander shakes the last of the mud off and flops onto her back for a belly rub.
- **Avalanche Troll:** Old Grumbles naps by the pass every winter, and the shadow has woken him too early. As the fight begins it snows until the floor is white, and there lies a heap of snow with a nightcap on, and it snores. Two eyes open in it, it shakes, and the mountain stands up: *GRRRUMBLE!* **All that he does goes as an avalanche goes: it starts small, and grows as it rolls. So it is safest near him, and whoever runs away gets it at its biggest.** Snow Shovel (his signature): his hand digs through the snow, and three snowballs roll at Lio. They take along all the snow in their way and leave a bare track behind. As long as one is small, a blow sends it back, still growing, and it bowls him over (5 % of his HP, and he is DAZED). A big one only gets smaller from a blow; if it catches Lio it ROLLS HIM UP and takes him along to the wall, unless he strikes himself free. Where one bursts a heap is left. Thump: both fists come down, and the snow jumps in a ring, knee-high at his fists, over Lio's head at the walls; it breaks on a heap or a column. Tumble: he curls up and comes himself, three times, each time a bigger ball; in front of a column it goes BONK, and he is DAZED. Snow Angel: he jumps out of the picture, his shadow follows Lio and grows, and down he comes flat on his belly, his arms and legs going up and down; over his head and between his feet it is safe, and the print stays. The Slide: all the while snow has gathered over the back wall; he pounds on the floor until it cracks, and it comes down in two tongues as broad as a street. It parts at whatever stands in its way: behind a column, a heap, or him, it is quiet. That made him tired: he sits down for Forty Winks, and that is when to hit him. At half HP the nightcap slips, he roars once more, now properly awake, and brings the slide down at once: a second one runs where the first did not, he thumps twice, tumbles five times, jumps twice, throws two more with the back of his hand, and it snows harder. The Godot game has all of it (`game/scripts/actors/avalanche_troll.gd`, `drift.gd`). Beaten, the mountain sits down, and the shadow burns off; Old Grumbles shakes off the last of the snow, yawns as wide as he can, topples over, and sleeps across the path like a giant pillow.
- **The Ice Warden:** Thorga's grandfather ran to Concord for help seventy years ago, was told "tomorrow", ran back and stood at the gate to wait. He still stands there. As the fight begins he is a statue under rime, on a block of ice, facing the road; two embers light in it, the rime falls off him, and he stamps his spear: the road freezes over with ferns of frost, the gate freezes shut, and it says *HOLD THE GATE*. **All that he does waits, as he does: whatever he strikes hangs frozen in the air, and does nothing. When he stamps his spear, it all goes on at once.** Until then one blow breaks each thing that hangs there, so Lio always chooses: hit him, or clear the air. Hold the Gate: two thrusts, and each leaves a lance of ice hanging before him; The Road Is Closed: a wide cut leaves a fence of seven splinters across the road; Seventy Winters: he counts, and six icicles grow in the air over marked spots, one of them over Lio's head; HALT!: he bars the road and shouts, and a ring of frost runs out from him. Who stands still is let through. Who moves is FROZEN in a block of ice, and gets the spear; blows from inside break it. **Someone Will Come** (his signature): he lifts the spear, and red dashes march along the way that everything in the air will take. Then he stamps. If nothing hangs there any more, nothing comes: "…", and he stands listening, DAZED. That is when to hit him. At half HP his patience is gone. **The Whole Way. Twice.:** he bursts out of his block and runs, through Lio and to the end of the road, and home again, and the air keeps him as he was at every fifth step: statues of ice of himself, running, and at the next stamp they run on. Then three thrusts, nine icicles, and what has stuck in the walls comes home at a second stamp. The Godot game has all of it (`game/scripts/actors/ice_warden.gd`, `winters.gd`). Beaten, all that hangs in the air shatters at once, the frost runs back off the road, and the gate cracks and is water: an old orc kneels there under a red blanket, his spear still upright. The tube has dropped open, and he holds the scrap of paper that was in it.

- **The Black Knight:** he was a Keeper and a teacher, and what is left of him still teaches. He stands before the Frost Beacon and looks at it, not at Lio. Then he turns round (*TURN BACK, CHILD.*), salutes as one does before a duel, and with the point of his sword draws the fencing master's circle round himself in the snow, with the Keepers' sun in it. **His duel is a lesson. What he will strike lies drawn in the snow before he strikes, and a page of Aldric's journal hangs beside him and shows it. In the middle of the red are two footprints, the left one ahead: whoever stands in them as the stroke falls has turned it,** and it goes back to him in gold (1.4 % of his HP). All of a lesson turned: *GOOD.*, and he stands there open. What was missed he shows once more: *AGAIN.* Missed again, he only taps Lio's foot with the flat of the blade, and it does no harm: *LEFT FOOT FORWARD.* On his guard a blow does him less than when he is open, so nobody gets far without learning, and to whoever keeps away he comes. Chain of Dawn: a cut there, a cut back, and one straight down, and for each another place to stand; Flare Slash: the cut leaves his blade and runs along the lines of the star in his circle, six of them, and each goes by a pair of footprints; The Black Lantern: he lifts it and shakes the night out of it. Nobody sees further than the light that Lio carries, two eyes and a violet flame go round in the dark, then a red line comes out of it, and he with it. The place to stand is on that line, one step towards him; **Dawnbreaker Cut** (his signature, and Aldric's): *STEP IN.* The storm holds its breath, the snowflakes stand still in the air, and all before him is red, but for two footprints right at his feet. *Turn the wrist, cut upward like the sun rising:* a black sun comes up. Turned, it is a sunrise in gold, and it throws him back. At 62 % of his HP *BETTER.*, and he salutes once more: he is quicker, two cuts run at once, and he comes out of the dark three times. It can't be won. At 30 % he turns Lio's blow away, and Lio is on one knee; he lifts his sword, and what it meets is Thorga's shield: *NOT TODAY.* Wren, Coralie and Bramble step up beside her. He looks at the five of them for a long moment, lowers his sword, puts Lio's left foot right, and goes back into the blizzard. Where he stood a page of the journal comes down out of the snow: page 8, the Dawnbreaker Cut. The Godot game has all of it (`game/scripts/actors/black_knight.gd`, `lesson.gd`).
- **Sandshade Scorpion:** it is an ordinary scorpion that has swallowed the noon of the desert, and carries it in the five glasses of its tail. As the fight begins there is nobody there: only a sting runs round through the sand like a shark's fin, and then it bursts out. **Sand is its element: it runs below it, and it can stop on it. But its sting is so hot that the sand melts where it strikes, and glass is Lio's. Glowing it burns him; cold it bears him, and nothing gets through it from below, and nothing can stop on it from above. So he chooses where the glass goes, by where he stands as it stings.** Sting: over its own head, right at his feet, twice, and each time a sheet of glass is left there. Snip, Snap for who comes too close: its right pincer, then the left. Scuttle: it backs away for its run-up, its feet run on the spot, and it runs him down and stops in time; but over a sheet of glass there is no hold for eight feet, and it spins and lies on its back, DAZED (4 % of its HP), and a blow on its belly does half as much again. Sand Dive: a ridge of sand comes at him, and up it comes under his feet; if he stands on cold glass it goes BONK: its head is through the pane, and that is all of it: STUCK (4 %). The Burning Glass: it holds its sting up to the sun, and through its tail the light comes together in one spot that comes after Lio and leaves a ribbon of glass behind it. One glass of its tail after another goes out, and then it lies there, empty; and who leads the spot round under its own belly has it burn itself (3 %). **The Hourglass** (its signature, from half HP): it digs itself in, in the middle of the floor, and all of the sand runs down to it, and Lio with it, down to its pincers. A sheet of glass is a raft, and comes down slower. Then the glass is turned: all of that sand comes out again in one wave, as far as the walls, and buries every sheet; whoever stands on one has it run through below him. At half HP it learns to use both pincers at once (CLACK!), too, and it stings three times, runs twice and dives twice. The Godot game has all of it (`game/scripts/actors/sandshade.gd`, `dunes.gd`). Beaten, the noon goes out of its tail, glass by glass, and there sits a scorpion of the normal size. It snips at Lio, twice, to make things clear, and scuttles under a rock, and from there two eyes look out.
- **Cinder Golem:** for a thousand years it guarded the deep forge. Now it just makes, and never finishes. As the fight begins it stands at an empty anvil below its crucible: *KLANG. KLANG. KLANG.* Then it sees Lio. **Whatever is still hot there glows, lights the floor and glints, and takes one blow of Lio's: *TING!*, it is done, and then it flies home, right at the one who made it. What has gone black is scrap. So he strikes while the iron is hot, and finishes what it doesn't.** Half-made Swords: it tears them out of its own belly and throws them away, three of them; they stick in the floor and go from white over yellow, orange and red to black, and each one that Lio finishes costs it 2 % of its HP. KLANG for who comes too close: its hammer. The Anvil: it throws its anvil straight up, out of the picture, and the shadow of it comes over Lio and follows him, until it stands still. Whoever leads it over the golem, and gets away from there in time, hears *BONK!*: its head is in its shoulders, and it stands there STUCK until it has pulled it out again (5 %). Two at One Anvil: where the anvil came down it lays a bar on it and forges it, and with each blow fire runs along four red lanes, straight, then aslant, then straight. Between them nothing burns, and right after its blow the bar is bright: then it is Lio's turn, as a smith and his striker take turns. Two blows of his and that sword is done, and the golem sits there DAZED (5.5 %); if not, it throws that one away, too. Bellows: it breathes in, and all is drawn to it, he too, and then its grate stands open: one blow into it slams it shut, and it chokes on its own fire (*COFF!*, 4 %, DAZED). Or it all comes out in a fan, and what lay there black glows again. **The Great Sword** (its signature, from half HP): it beats its own chest until its seams burst, all that lies there flies into the crucible, and it pulls the chain. In the floor there is, from the first second on, the mould of a sword as long as the hall, and now the iron runs into it. It hammers it wherever Lio is, and the fire goes to both sides. Three flaws glint in it; one blow on each while it is hot, and that part of it is steel, and bears him. All three, and the whole sword goes up out of the picture, and comes down on the golem, point first (11 %). Gone black it shakes its head, as always, and smashes it, and the splinters fly along red lines. At half HP: three times KLANG, five swords, four blows at the anvil. The Godot game has all of it (`game/scripts/actors/cinder_golem.gd`, `smithy.gd`). Beaten, all the swords that lie around are finished at once, and the lava in it goes from black to a warm orange. The Forge Warden sits down by the anvil like a big, patient dog, shakes the soot off, sees that a sword lies there, finished, and taps it with one finger, to be sure. Then, *crack*, the great crucible splits.
- **Magma Drake:** it believes that it can fly. It has wings: two tiny red ones, the only thing on it that is its own, and a mountain on its back. As the fight begins it sleeps, coiled round the cold Ember Beacon; one eye opens, then its head comes up, and it stands. **It is too heavy to fly. So Lio takes the weight off it; and the lighter it gets, the better it flies, and the more his own weight counts.** The top of its rock is a raft of loose basalt columns in a lake of lava: where something comes down on one end, the other end comes up. **Flap, Flap, WHUMP** (its signature): it beats its wings with all its might and is off the ground, for a moment. A red ring comes after Lio, and then stops; one of the loose stones round it is golden, and a red band runs along the rim, because when it comes down the whole rock dips and the lake runs over its edge. Whoever stands on the golden stone just then goes up as it comes down, sword first onto its back: *KRAK!* (8 % of its HP), and it lies there flat. Lava Breath: a stream as thick as a tree, and it comes round after Lio; where it was, the lava lies, glows, gets a skin and goes black. But all of that weight goes round with its head: whoever runs round it, and on, the one way, has it lose its balance, and there it lies on its back like a turtle and rows with its feet (5 %). The Tail: it turns its back on him, takes a look over its shoulder, steps back, and its club of basalt comes down on him: *THUMP!* It is stuck in the rock then, and it tugs, and tugs. At 60 % of its HP it goes dark and stands still. A crack, two, three. **Out of Its Skin:** *KRAAAK!* Its coat bursts off it in eight pieces, and four of them stay where they come down. Its old tail hasn't noticed, and hops after Lio by itself. What stands there now is a third as heavy and twice as quick, dark red with stars down its back, and it does fly. Swoop: three times, straight through him, in a red lane; and whatever stands in its way goes *BONK!*: a column, or a piece of its own mountain, which breaks (6 %, DAZED). After the third it sits there and pants, on one end of a slab whose other end is golden. This time a single step of Lio's is enough, and up it goes, and comes down on its back (8 %). *PFFFFT:* it fills up with hot air, and out it comes; and as it hardly weighs anything any more, its own breath drives it backwards over the whole rock, like a balloon that somebody has let go of, into whatever stands behind it. The second time it has understood that: it floats, turns its back on him, and comes rump first. Then it is empty, and coughs. The Godot game has all of it (`game/scripts/actors/magma_drake.gd`, `crater.gd`). Beaten, the last of its lava goes dull and burns off, and there sits a small red magma lizard with the same two wings. It looks at them, gives them a try, and flies: once round Lio's head, and down again, and purrs. The Beacon stays dark for now: that is for Kara and Thorga.
- **Echo of the Last Night:** in the great council hall of drowned Concord six peoples once shouted, all at once, and nobody listened; and that has stayed in the hall, as an echo stays. As the fight begins there is only an empty table. Then all the dark in the hall comes together on it and stands up: a giant from the waist up, with both fists on the table and the six medals of the six peoples on a chain round its neck. It never leaves the table, and it always has the last word. **In this hall everything comes back, and it all comes together in one place. So Lio answers.** The hall is an oval, and an oval has two places where one hears everything: what is said at the one, the walls throw to the other, all of it at the same moment. At the one stands the table. At the other, right across the hall, lies the Listening Stone, and the brass in the floor shows the ways between. **Fist on the Table** (its signature): *BOOM!* Its word runs out as a ring, the wall throws it back, and it gathers over the Stone in a crackling star. In the middle of the Stone the ring does Lio no harm; and if he strikes the star, that is his answer: *HEY!* A golden ring runs back to the table (6 % of its HP), and that is something it has never heard: it holds its ears shut, open to every blow. Unanswered the star bursts, and its word goes home the way it came. Off the Table: whoever stays too close is swept off with its whole arm; and half a second later comes its arm's echo, from the other side. Boom, Boom, Boom: its fist comes down on Lio, then a smaller one where he is now, and a smaller one still. Everybody Shouting: it spreads its arms, and there they stand at their six seats, as the hall remembers them, and shout. What they shout flies about in balloons, comes back from the wall smaller, and nobody could say what it means. One of the six is quiet, and would like to say something: whoever stands before them and listens (0.6 s) sees their people's sign in gold. Their lamp burns from then on, they shout no more, and it reels (4 %). Point by Point: the six medals off its chain fly along the brass, each past the seat of its own people, and all of them meet on the Stone. Struck there they fly home golden, and it reels (8 %). From half its HP on it is the Long Night again. **The Last Word:** both fists; and as its word runs through the hall, every light goes out, but for Lio's own and the lamps of those he has listened to. With his answer the day comes back, behind the golden ring. But it has to have the last word, and answers him, and quicker; and again. After the third *HEY!* it has nothing left to say (12 %). Its end: it scatters, all six lamps burn, and what is left on the table is what was always under it: the Council Stone. One sign after another lights up; and then one last ring runs out from it, a golden one, to the Listening Stone, and this time the hall hears them all. So the fight teaches what the chapter is about: whoever listens gets further here than whoever shouts.

**Signatures (Arcs 1-3, and Chapters 10 to 16).** Each boss has one move no other has: the Gloomhound's Hunt (flanking charge), the Thornmother's
hedges, the Sentinel's Whirlwind (a walking ring), the Bramblebeast's Gore Toss (Lio thrown into the air), the Mirror
Knight's Hall of Mirrors (he is in every mirror round Lio, and a lunge comes out of each: which one is he?), Pip's
Hide-and-Seek (one blanket too many: which one is he under?), the Caravan's Circle the Wagons (its train closes in round Lio, and every hand on it grabs), the Siren's
Hold the Note (the water takes the shape of the note, and leaps wherever it is loud), the Bog Wyrm's Gulp (swallowed, chewed, spat out, or hiccupped), the Avalanche Troll's
Snow Shovel (snowballs that grow as they roll: sent back while they are small, they bowl him over), the Ice Warden's Someone Will Come
(all that he left hanging in the air flies on at one stamp of his spear), the Black Knight's Dawnbreaker Cut (step in, right to his feet, and the black
sunrise is a gold one, and Lio's), the Scorpion's Hourglass (all of the sand runs down to its pincers, and Lio with it, and then the glass is turned), the Cinder
Golem's Great Sword (as long as the hall, and never finished, unless Lio does it: then it comes down on its maker), the Magma Drake's Flap, Flap, WHUMP
(a seesaw: it comes down on one end, and up goes Lio on the other, and down on its back) and the Echo's Fist on the Table (its word comes back from the walls and
gathers on one stone, and there Lio answers it). Moves chain
(`then`) so the fights flow: a Pounce into a Bite, a Stampede into a Gore, a Shield Rush into a Quake, Pip's wolf into
his bird. A boss's hit throws Lio back (a charge throws him aside), with a hit-stop.

### Arc 2 — Which One Is You? (Mossback Hills)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 4 | **Bramblebeast** | L | A huge boar wrapped in black brambles | A **curly pink tail** | **Truffle**, a tiny confused piglet |
| 5 | **The Mirror Knight** | M | Lio, taller, in Aldric's armor, with the statue's confident smile | Lio's **freckles** under the statue's smile | Shatters into gold sparks → Flare Slash |
| 6 | **Shadowed Pip** | S | A small boy wrapped in darkness under a well | The **wooden toy guard** painted like Wren | **Pip** |

### Arc 3 — Through a Window (Saltmere)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 7 | **The Lost Caravan** | L | A ghost wagon pulled by nothing, hands reaching from inside | **Patched blue jackets** | The human-and-merfolk caravan crew |
| 8 | **The Siren of Grey Water** | M | A singing shadow on a black rock | A **white flag of peace** | **Teacher Maris** |
| 9 | **Bog Wyrm** | XL | A huge serpent of mud and shadow | Small **blue salamander toes** | A **Marshmother**, a giant gentle blue salamander; water returns to the marsh |

### Arc 4 — Seventy Stones (Frostpeak)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 10 | **Avalanche Troll** | XL | A mountain of snow and shadow with arms | A **knitted nightcap** | **Old Grumbles**, a fluffy troll who naps across the pass |
| 11 | **The Ice Warden** | M | An orc in black ice, at attention, facing the road | A **message tube** frozen in his hand | **The old runner**, Thorga's grandfather |
| 12 | **The Black Knight** (scripted draw) | M | — | — | — (the Hollow Keeper; see §2) |

### Arc 5 — Two Pairs of Hands (Cinder Desert, Ember Mines)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 13 | **Sandshade Scorpion** | L | A giant scorpion of black glass and sand | — | A normal scorpion that scuttles under a rock (comic) |
| 14 | **Cinder Golem** | XL | Black iron and lava, hammering an empty anvil | **Half-made swords** around it | **The Forge Warden**, sits by the anvil like a patient dog |
| 15 | **Magma Drake** | XL | A dragon of molten rock and shadow coiled around the Beacon | Tiny **red wings** | **Ember**, a small magma lizard (Kara keeps it) |

### Arc 6 — No One Offered (Concord ruins, memory)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 16 | **Echo of the Last Night** | XL | A vast shadow that leans on the council table with both fists | The **six medals** of the six peoples on its chain, each with its sign | Reveals the **Council Stone**, with the same six signs |
| 17 | **The Long Night's Vanguard** *(play as Aldric)* | L | A flood of shadows through Concord's streets | — | Aldric wins, barely, alone |
| 18 | **Shadows of Despair** *(play as Aldric, scripted loss)* | L | Shadows shaped like **Elise, little Mae and the townsfolk**, backs turned | Elise's **red scarf** | — (the Book appears) |

### Arc 7 — You Didn't Ask (Sylvanreach)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 19 | **Thornwall Sentinel** | XL | A guardian of woven thorns riddled with black rot | — | The wall's thorns relax and part |
| 20 | **The Codex Guardian** | L | A giant of ink and loose pages (Book-style, grey-violet) | An **empty pedestal** behind it | Ink rains down: *"WHOEVER READS, PAYS."* |
| 21 | **The Hollow Keeper** (scripted loss, solo) | L | — | — | Helmet splits (see §2) |

### Arc 8 — Unite the Lights (Wickhaven)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 22 | **Lio's Doubt** (nightmare) | M | A shadow Lio in front of the statue | A **burnt cake** in his hands | A scared 16-year-old Lio; Lio hugs him |
| 23 | **Gloom Colossus** | XL+ (fills the background) | A silent shadow giant as tall as the Keeper's Tower | — | Breaks into a thousand **motes of light** |
| 24 | **The Night Herald** | L | A tall robed shadow with a horn, floating above the black army | — | Horn shatters; the army wavers |

### Arc 9 — Once and for All… (Heart of Night)
| Ch | Boss | Size | Shadow form | Clue | Cleansed |
|---|---|---|---|---|---|
| 25 | **The Hollow Vanguard** | 6 × M | Six towering shadows of the leaders who refused at the Council, **including young Ithiel** and the King of Aurel | Each holds their race's **dark Beacon symbol** | They become lanterns of light drifting into the sky |
| 26 | **The Book's Temptation (Shadow Lio)** | M | Lio, older, in black Keeper armor with a black lantern (Book-style ink, not smoke) | **No scarf** (the only version of Lio without it) | Cracks like dried ink; the Book flees |
| 27 | **The Hollow Keeper** (final, 3 phases) | XL | See §2 | — | **Aldric, freed** |

---

## 5. Cleansed creatures as allies

Everything Lio cleanses **comes back** to defend Wickhaven in the Ch 24 siege, in their cleansed form and colors. Design their cleansed sprites as reusable village NPCs.

| Creature | Look (cleansed) | Size |
|---|---|---|
| **Biscuit** | Scruffy grey-white sheepdog | 16 × 12 |
| **Truffle** | Round pink piglet with a muddy snout | 12 × 10 |
| **Old Grumbles** | Huge white shaggy troll, sleepy eyes, knitted nightcap | 92 × 80, asleep 150 × 60 |
| **The Marshmother** | Giant round blue salamander, frilly gills, lily on her head, big eyes, gentle smile | 112 × 52 |
| **The Forge Warden** | A stove of black iron on two short legs, warm orange in its seams, a hammer for a right hand, a chain for a tail; sits by its anvil, on which lies a finished sword | 96 × 96, with the anvil 142 × 96 |
| **Ember** | Small red magma lizard with two red wings and cream horns: what the Drake wore its mountain over | 36 × 24; on Kara's shoulder 8 × 6 |
| **Teacher Maris** and the caravan crew | See supporting cast | — |
| **The old runner** | See supporting cast | — |

**Sprites (`art/src/cast/cleansed.py`).** Old Grumbles (176 × 128), the Marshmother (136 × 88), the old runner as he is freed (112 × 104) and the Forge Warden (176 × 136) are drawn by hand, from the front alone (`art/handdrawn/old-grumbles.pxo`, `marshmother.pxo`, `old-runner.pxo`, `forge-warden.pxo`): idle, talk, shake, and wag for all but the runner. Ember (88 × 72, with room to fly in) is drawn by hand from all four sides (`ember.pxo`, `ember-down.pxo`, `ember-up.pxo`, `ember-side-left.pxo`) and walks, too. Line-up: `art/previews/npc/cleansed.png`.
- **Old Grumbles:** a huge fluffy white troll, the same mountain without the shadow: long arms, slate-grey knuckles, a grey-blue face with a big round nose, small tusks, rosy cheeks, and eyes that are never more than half open. His red-and-cream knitted nightcap, with its ribbed band and a pompom that sways as he breathes, is the one that the Avalanche Troll wore. Freed, he shakes off the last of the snow, yawns, topples over and sleeps across the path, all of him one long pillow.
- **The Marshmother:** a round blue salamander, closer to a giant axolotl: wet and shining, a white belly, stubby legs with the same small blue toes that the Wyrm has, a long finned tail that curls round beside her, and three rosy feathery gills either side of her head that wave as if there were water round them. On her head is the lily that was shut on the Wyrm's brow, open. Big glossy eyes, pink cheeks, a smile as wide as her head. Freed, she shakes the last of the mud off, rolls over, and lies on her back with all four paws in the air.
- **The old runner:** the same orc without the ice, down on one knee at the gate: the horned cap and the spear, which he still holds upright, a white beard to his belt with ice in its tips, a deep red blanket with a gold stripe round him (the Warden's cape), and in his other hand the scrap of paper out of the brass tube that lies open at his feet. Freed, he shakes, reads it, and looks up.
- **The Forge Warden:** the Cinder Golem without the shadow, the same stove of black iron: a furnace for a belly, with a fire behind its grate, domes for shoulders, a small helmet sunk between them with a beard of iron plates, a chimney at its back. Its right arm still ends in a hammer and its left in a big careful hand, but the slag in its joints is a warm orange now, and its eyes are round. It sits by its anvil like a big, patient dog, both hands before it, and the chain at its back wags. Its mouth glows when it speaks, which is seldom, and a rumble. Freed, it shakes the soot off as a dog shakes off water, sees the sword that lies there, and taps it with one finger.
- **Ember:** the Magma Drake without its mountain: a small red magma lizard with a big head, round dark eyes, two cream horns, a tail that glows at its tip, and the same two red wings, which are quite big enough for one of its size. Freed, it opens one eye, looks round at its wings, gives them a try, flies once round, lands and purrs, its tail going to and fro.
