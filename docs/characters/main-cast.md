# Main Cast

> Sprite sizes, palette rules and race design language: see [`README.md`](README.md).

---

## Lio

| | |
|---|---|
| **Role** | Hero. The new Keeper of the Light. **The player names the hero and picks Male or Female** (see *The player's hero* below). "Lio" is the default male name; the female default is **Lia**. These docs say "Lio" and "he" for short. |
| **Race / age** | Human, 16 |
| **First appears** | Arc 1, Ch 1 |
| **Personality** | Earnest, kind, nervous rambler ("Okay. Okay okay okay."), braver than he thinks |
| **Wants / needs** | To prove he's worthy of the family name / to accept he doesn't have to be Aldric, and let others help |
| **Signature shape** | Small figure + **short hooded capelet** over the shoulders + **red scarf** wrapped high, its long end hanging over his left shoulder and streaming out behind when he runs + lantern glow at his hip. No villager wears either. |

**Backstory.** Raised by Grandma Mae while his parents trade in the capital. Swept the bakery, burned every cake he ever made, grew up under the statue of a great-grandfather everyone says he looks like. The lantern chooses him on his 16th birthday.

**Appearance.** Scrawny, a little short for his age. Messy chestnut hair that sticks up at the back. Freckles. Big, earnest blue eyes. Usually has flour or soot on him somewhere.

**Base outfit (Arc 1): the lamplighter.** A mustard-yellow wool tunic, a short leather jerkin with a satchel strap across the chest, moss-green trousers, red-and-cream striped socks, scuffed brown boots a size too big. It's the old village lamplighter's kit from Mae's attic, so it fits like a hand-me-down. Over it, a short **navy hooded capelet** with a gold trim, the lamplighter's foul-weather cape (he wears one at every rank: see below). The **red scarf** (Elise's), wrapped twice over the capelet, its long end hanging over his left shoulder and always flying out. The plain old sword from the flour cupboard. The family lantern on his left hip.

**Palette** (from the sprite, [`art/src/hero/outfits.py`](../../art/src/hero/outfits.py)).
| Use | Hex |
|---|---|
| Outline (all of it, inside lines too) | `#2B2230` |
| Hair | `#B8804E` / `#8C5634` / `#5E3624` |
| Skin / blush | `#FFD2B6` / `#F2AA8E` / `#F7948A` |
| **Eyes** (blue) | `#62B4F0` / `#2E64B4` / `#22304E` |
| Tunic (mustard) | `#F8DC8A` / `#F2C450` / `#D4A030` |
| Jerkin / strap | `#8A5A3A` / `#5A3A24` |
| Trousers (moss) | `#5E8A50` / `#43663C` |
| **Scarf** | `#EE6A58` / `#C23A34` / `#7E2228` |
| **Capelet** (navy, gold trim) | `#5468A8` / `#3A4A80` / `#283458` · trim `#E8B848` / `#B8862A` · hood lining `#1C2440` |
| Mouth | `#A8484A` |
| Lantern light | `#FFF8D0` / `#FFD966` / `#F29A3A` |

**Outfit evolution (each rank is a whole new outfit from the race that taught it — the story's theme, worn on his body).** Every rank has its own silhouette and main color, so ranks read apart at a glance even without the aura. The red scarf, the hooded capelet and the lantern are on every one, and they mark him out from every other character. The capelet is navy with a gold trim; Blaze trims it with white fur, Flickering turns it violet with an ember trim, Beacon and Keeper wear it white and gold to match the coat.

| Rank (arc) | Outfit | Main color | From |
|---|---|---|---|
| Wick (1) | **Lamplighter**: mustard tunic, leather jerkin and satchel strap, moss trousers, striped socks | Mustard | Wickhaven |
| Spark (2) | **Woven poncho** with a cream zigzag band and a tasselled point, brown sleeves, wrapped leggings, fur-cuffed boots | Hearth orange | Beastkin |
| Flame (3) | **Sailor tunic** with white wave trim, short sleeves, kelp sash with a shell clasp, white trousers rolled to the shin, sandals | Sea teal | Merfolk |
| Blaze (4) | **White wolf-fur mantle** over a quilted coat with a fur-trimmed hem, leather bracers, big fur boots | Ice blue + white | Orcs |
| Torch (5) | **Riveted leather breastplate** over a tunic, iron pauldrons on both shoulders, brass buckle, gloves, iron-capped boots, soot on the cheek | Ember red + iron | Dwarves |
| *Flickering (6–7)* | **Shadow-touched**: the Torch outfit turns violet and indigo, the brass and soot glow as ember-orange cracks, the lantern burns **violet like the Hollow Keeper's**. Skin, eyes, hair and the red scarf stay true, the last warm thing on him. High contrast on purpose: it must never blend into a stage. | Violet + ember | — |
| Beacon (8) | **White-and-gold Keeper's coat** to the knee, white cape with a gold hem, silver leaf pin, pale trousers, gold boots | White + gold | Elves + all |
| Keeper (9) | Full Keeper's coat with **trim in all six Beacon colors** down the front, on the cuffs and around the hem | White + all six | All six |

**How he is drawn** (since 2026-12-28, with every class's weapons and with the plain sword he has before he has a class). Lio is drawn by hand like the bosses, and he has the size he always had: a chibi 33 to 35 px tall, as tall as Wren and Kara and a little under Thorga, in a 64 × 56 cell, in **eight true views** (none is another one mirrored: his sword stays in his right hand, his shield on his left arm). One skeleton and one set of poses drive all eight ([`art/src/handdrawn/lio/`](../../art/src/handdrawn/lio/)): `poses.py` plans every action once (the Breaker's blows are in `breaker.py`, the Assassin's in `assassin.py`, the Archer's in `archer.py`, the Mage's in `mage.py`, the Artificer's in `artificer.py`, those with the plain sword in `novice.py`), `drawing.py` has his body, `outfits.py` a rank's clothes, `gear.py` what he holds.

His **head is placed pixel by pixel** (`heads.py`), five turns of it, and only ever moves by whole pixels: messy chestnut hair with a tuft at the crown, big blue eyes, a small level mouth. From the front an eye is two pixels wide and three high, a dark lid with one glint on the left and light blue at its foot; from the side it is another drawing, a lash right across, the white behind, the iris looking where he goes. Moods: calm, ready (the lid comes down towards his nose), striking, hit, blinking. The head is a ball, 16 px wide and 15 high without its line and its tuft, with one light on it from the picture's top left whichever way he looks, and his chin lies in front of his scarf. Turned halfway, one sees his ear, his cheek and both his eyes, whatever hair he has (only the long hair and the bob lie over the ear). All six hair styles (short, long, ponytail, bob, spiky, buzz cut) are drawn on that same head, and so is the bald one.

Overview: [`art/previews/hero/ranks.png`](../../art/previews/hero/ranks.png), every hair style from every side: [`hair.png`](../../art/previews/hero/hair.png), every action: [`actions/`](../../art/previews/hero/actions/) and, in motion, [`anim/`](../../art/previews/hero/anim/).

There is **no walk**: the hero always runs, in the field and in battle. The Knight's actions, all planned by the five animation rules (few drawings, smears, a wind-up, the scarf, hair and shield following late, an overshoot that settles):

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle | 10 | Breathes in fast and out slowly, the scarf stirs, one blink | 140 |
| Run | 8 | Two strides, leaning in; the sword trails low, the scarf streams behind him | 90 |
| Attack 1, 2, 3 | 8 each | Slash (from his right, low and round), Backslash (back up across), Shield Bash (the shield thrust forward): each begins where the one before ends. The blow lands on drawing 3, the bash on 4 | 80, 70 |
| Running attack 1, 2, 3 | 8 each | The same three over running legs: his feet never stop | 80, 70 |
| Charge | 8 | The sword goes up and stays up while the light gathers in it, then comes down in one cut | 90 |
| Charge, walking and on the move | 8 each | He walks with the raised sword; the same cut over running legs | 90 |
| Step | 5 | Off his feet low behind the shield, a skid at the end | 40 to 70 |
| Hurt | 5 | Thrown back with his eyes squeezed shut, doubled up, back on guard | 100 |
| Fall | 7 | Staggers, his knees give, down on the ground beside his sword | 140 |

The Breaker has the same fourteen, with an axe or a hammer in both hands and blows of his own. What he strikes freezes, and the ice stands where the weapon went:

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle, Run | 10, 8 | The weapon lies ready beside his shoulder; running he carries it low in both hands | 140, 90 |
| Chop (attack 1) | 8 | Up over his head, one smear, down into the ground in front of him; ice breaks out there. It lands on drawing 3 | 55 |
| Sweep (attack 2) | 8 | Wound up on his left, level all the way round to his right; a row of ice follows it. It lands on drawing 3 | 55 |
| Shoulder Charge (attack 3) | 8 | Two drawings of wind-up, then he dashes 2 tiles, left shoulder first, the weapon trailing behind him | 50 |
| Charge | 8 | He heaves it up and holds it over his shoulder while the cold gathers in it. Let go half full it is a Heavy chop on the spot; full, he leaps and lands in a ring of ice (Glacier Breaker) | 90, then 70 to 150 |
| Step | 5 | A shove with the shoulder, low, ice under his feet | 40 to 70 |
| Hurt, Fall | 5, 7 | Thrown back; he goes down beside his weapon | 100, 140 |

The Assassin has the same fourteen too, a blade in each hand, low and always leaning in. He fights like a beast, so what he strikes is clawed, and fire comes out of the wounds:

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle, Run | 10, 8 | Bent knees, both blades out low; running he is stretched out, the blades behind him like wings | 140, 90 |
| Cut, Cut (attack 1, 2) | 8 each | One hand, then the other, each round and low from its own side; the second begins where the first ends. They land on drawing 3 | 45 |
| Fang Dash (attack 3) | 8 | Both blades crossed before him, then flat through the air with his arms thrown open; the ground burns behind him and an X stands on whom he went through | 45 |
| Charge | 8 | He crouches on his fingertips like a cat while fires gather round him. Let go half full he snaps shut once (Lunge); full, he springs 3 tiles through them all and lands low (Pounce) | 90, then 30 to 170 |
| Step | 5 | He folds up and is gone: a fox of shadow runs in his place, where he stood a hole of shadow cuts, and he comes up out of the dark 3 tiles on | 40 to 70 |
| Hurt, Fall | 5, 7 | Thrown back; he goes down between his blades | 100, 140 |

**His fox** (Red Fox, Pack Hunt, and he himself in Fox Step) is drawn by hand as he is ([`art/src/handdrawn/fox.py`](../../art/src/handdrawn/fox.py)): one body, eight true views, a run of six drawings, a stand of four, a bite of four, with its tail and nape on fire.

The Archer has the same fourteen once more. He stands sideways to what he aims at, the bow in his left hand, and his right one is always on its way: to the string, past his ear, to the quiver at his hip, to the string again. In every view the arrow on the string lies the way it will fly, and it leaves from there. What he shoots is starlight:

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle, Run | 10, 8 | The bow hangs ready at his left side; running he carries it low before him, his scarf behind him | 140, 90 |
| Arrow, Arrow (attack 1, 2) | 8 each | Drawn past his ear and let go; the second one low, out of a lunge. The arrow leaves on drawing 3 and he has the next one on the string by the last | 55 |
| Starshot (attack 3) | 8 | He leans far back into the draw, and a big star breaks at his fist as it goes. It flies on drawing 4 | 70 |
| Charge | 8 | Down on one knee behind the drawn bow, a compass of joined stars on the ground round him. Full, a star lights at the arrow's point; let go, it is a comet | 90, then 80 to 110 |
| Step | 5 | A backflip: off both feet, head over heels, a hand's breadth over the ground, and down with the next arrow on the string. He turns to whoever is nearest first and keeps his eyes on them | 40 to 70 |
| Hurt, Fall | 5, 7 | Thrown back, the bow flung out at his side; he goes down and it lies beside him | 100, 140 |

The Mage has the fourteen, too. The head of his staff goes first and always in a bow, for what is in it has to be flung; he skips into every blow, and his left hand points at whom he means. Whatever he does, it is lightning, and it comes out of the staff's head where that is drawn:

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle, Run | 10, 8 | He leans on the staff a little and it stands where it stands, however he breathes; running he has it by its middle, its head before him | 140, 90 |
| Arcane bolt (attack 1) | 8 | From behind his right shoulder, round, and out: the bolt flies on from where the staff's head stops, on drawing 3 | 55 |
| Spark Fan (attack 2) | 8 | Back again, round his left side and level across: three sparks go off to three sides | 55 |
| Rune Burst (attack 3) | 8 | He skips up with the staff, a rune writes itself under whom his left hand points at, and as he comes down on the staff's foot the ground there opens. On drawing 4 | 70 |
| Charge | 8 | The staff up as high as he can get it, a circle of runes writes itself round his feet, and lightning climbs out of it. Full, a bolt falls out of the sky into the staff's head; let go, he throws all of it, and himself after it | 90, then 80 to 110 |
| Step | 5 | He pulls himself in round his staff, is a streak of lightning, and comes out of it elsewhere, down low with the staff flung wide. His rune stays where he stood | 40 to 70 |
| Hurt, Fall | 5, 7 | The staff flies out at his right side, and lies at his feet | 100, 140 |

The Artificer has the fourteen as well. Whatever he shoots kicks: he leans into it, the kick takes his arm or all of him, and his left hand is at once on its way to the string, for the next bolt. In every view the bolt lies in its groove the way it will fly, and it leaves from there. What he shoots is fire:

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle, Run | 10, 8 | The crossbow ready at his right side; running he carries it low before him | 140, 90 |
| Bolt (attack 1) | 8 | Up, aimed, and gone on drawing 3 while he leans in. The kick throws it up; his left hand draws the string and lays the next bolt on | 55 |
| Bolt (attack 2) | 8 | The second one from the hip, out of a lunge, at arm's length. On drawing 3 | 55 |
| Scatter Charge (attack 3) | 8 | He claps a charge onto the bow and crouches behind it. As it goes, on drawing 4, it lifts him off his feet; he flies back and lands on his heels | 70 |
| Charge | 8 | Down on one knee he winds the string back, notch by notch, and a forge lights up round him. Full, the bolt burns white; let go, it drives him back over the ground | 90, then 80 to 90 |
| Step | 5 | He claps a mine down, goes off with its smoke, and lands on three points | 40 to 70 |
| Hurt, Fall | 5, 7 | Thrown back, the crossbow flung out at his side; it lies beside him | 100, 140 |

**What he builds** (the turret, the mines, the bouncing bomb, the Scatter Charge) is drawn by hand as he is ([`art/src/handdrawn/forge.py`](../../art/src/handdrawn/forge.py)): dark iron and brass, and only the heat in it is red. The bomb glows hotter with every bounce, till it is white.

**The Forge Titan** ([`art/src/handdrawn/titan.py`](../../art/src/handdrawn/titan.py)), which Kara's spirit lets fall out of the sky for him, is a small Forge Warden, built by the same dwarves: a stove of black iron on two short legs, a fire behind the grate of its belly, domes for shoulders, two chimneys, a hammer for a right hand and a fist like an anvil for a left one. It has no head: Lio stands there himself, at two levers, in his own clothes and with his own hair, and works them, in ten drawings a view. Nothing of it is mirrored: the hammer is in its right hand from all eight sides.

| Action | Drawings | What happens | a second |
|---|---|---|---|
| Falls, lands | 7 | Out of the sky with nobody in it, and down on one fist; its fire takes, and he shoots up out of the hole at its top | 12 |
| Idle, walk | 6, 8 | Its bellows go, its fire with them, and the wheel on its back turns; a heavy tread every fourth drawing, and one chimney at a time | 7, 9 |
| Hammer, fist | 8 each | The arm goes back, shoots out on its piston past where it should stop, and is pulled home. It lands on drawing 3 | 18 |
| Slam | 8 | Both of them up over his head, and through the floor on drawing 4 | 16 |
| Breath | 8 | The grate opens (2 drawings), it breathes (4, as long as he holds), the grate shuts (2) | 12 |
| Hop | 6 | It crouches, goes up on two jets, and lands on whoever is there | 16 |
| Its end | 4 or 4 | The fire goes out and it sinks down, a husk that burns away; Surged it glows white and blows up, and he leaps out | 12 |

**With the plain sword** ([`novice.py`](../../art/src/handdrawn/lio/novice.py)), before he has a class, he does everything as somebody does it whom nobody has taught: "Your stance is wrong. Left foot forward."

| Action | Drawings | What happens | ms |
|---|---|---|---|
| Idle | 10 | The wrong foot ahead, the sword up beside him as the knights in picture books have it, his other arm held out against its weight. Its point sinks, and he hitches it up again | 140 |
| Run | 8 | He carries it before him like a torch | 90 |
| Attack 1, 2, 3 | 8 each | A swing with all of him that leaves him on one leg; back again, and the sword takes him once round himself, till he is dizzy; a jump with both feet, and it sticks in the ground: he pulls it out with both hands and staggers back. Lands on drawing 3, 3 and 4 | 55, 55, 70 |
| Charge | 8 | He holds it up, there is light in it, and he looks at it with his mouth open. Let go, all of the light falls out of it at once, and he goes after it | 90, then 70 |
| Step | 5 | A hop with both feet at once and his eyes squeezed shut; he lands rowing with his arms | 40 to 70 |

His blows are plain steel at every rank, and the earth that flies is earth. The light that comes to the sword is his, and has his rank's colour.

**Weapons** ([`art/src/handdrawn/lio/gear.py`](../../art/src/handdrawn/lio/gear.py)): every weapon type has its own **stance**, a full set of his actions with the same frame counts, rows and anchor, so the game swaps a stance's sheets as a whole when the weapon type changes ([`hero-builds.md`](../systems/hero-builds.md#how-each-class-looks-in-battle)). All **21 base silhouettes** of [`items.md`](../systems/items.md#3-weapons) are drawn:

| Stance (folder) | Class | Weapons (slug) | How it moves |
|---|---|---|---|
| `sword` | before a class | `plain-sword` | The last table above. It is heavier than he had thought |
| `knight` | Knight | `arming-sword` (buckler), `broadsword` (heater), `longsword` (tower shield) | The table above. The shield is on his left arm in every view and nothing shows through it; from behind one sees its wooden back |
| `heavy` | Breaker | `woodsmans-axe`, `bearded-axe`, `great-axe`, `mallet`, `warhammer`, `great-maul` | The second table above. Two hands on the haft in every drawing, and the haft never goes through his head |
| `daggers` | Assassin | `twin-knives`, `fang-daggers`, `kris-pair` | The third table above. A blade in each hand in every drawing, never a fork from one spot |
| `bow` | Archer | `shortbow`, `recurve-bow`, `longbow` | The fourth table above. The bow in his left hand in every view and all of one piece in front of him, the quiver at his hip |
| `staff` | Mage | `walking-staff` (teal grip, ruby knob, red ribbon), `crook-staff` (pale birch, a leafy curl and a gold bell), `orb-staff` (violet with gold bands, a glowing orb in gold prongs) | The fifth table above. One hand on the staff, the other one free to point; its head glows as long as there is something in it |
| `crossbow` | Artificer | `hand-crossbow`, `windlass-crossbow`, `arbalest` | The sixth table above. The crossbow in his right hand and never across his face, a bolt in its groove whenever he has one, his left hand free to draw the string |

**Layers and draw order.** Per stance, look, rank, hair style and weapon, the game draws four sheets with the same frames, one over the other: **weapon back** (`weapons/<slug>-back.png`: all that he holds) → **base** (`<stance>/base/<look>-<rank>.png`: body and outfit, no hair, no weapon) → **hair** (`<stance>/hair/<style>.png`, for every rank) → **weapon front** (`weapons/<slug>-front.png`: only what of it is nearer to us than he is). The base is the same for every weapon of a stance, and a weapon's sheets are the same for every look, rank and hair, so any weapon goes with any look. None of them has an effect in it: arcs, ice, arrows, bolts and lightning are drawn on their own ([`combat.md`](../systems/combat.md#rank-power-every-rank-hits-harder-and-looks-it)). Previews: [`art/previews/weapons/lineup.png`](../../art/previews/weapons/lineup.png) (every weapon in 3 directions) and one GIF per stance in [`art/previews/weapons/`](../../art/previews/weapons/) (rows are directions, columns are actions). **Anything a weapon shoots or casts starts from the weapon, never from behind the head.** `order.py` goes through every drawing and reports a blade that goes through him or comes out from behind his head without a hand. Still to draw: the lantern skill (cast), the signature scarf gag (6–10 frames), and the smaller overworld sprite if the field map uses one.

**Sprite notes.**
- **Signature gag:** the scarf end blows into his face or tangles round his feet, and he trips. Frequency drops each rank (Wick: often → Keeper: almost never, but it still happens once in a long while).
- Flare Slash always leaves a gold arc.
- **Rank power:** his attacks carry his rank's light. The light in his strikes, shots and Arts grows from rank to rank, and its tone follows: none at Wick, gold at Torch, a violet that keeps failing at Flickering, white at Keeper ([`combat.md`](../systems/combat.md#rank-power-every-rank-hits-harder-and-looks-it)).
- Lantern light is an engine light (not baked into the sprite); its radius grows with rank, and it turns violet at Flickering.
- **Rank aura** (from Blaze up): a **magic circle on the ground under the hero's feet**, drawn top-down and squashed into a flat ellipse (about 40 × 16 px). It is its own layer ([`art/src/hero/aura.py`](../../art/src/hero/aura.py)): **3 frames per rank**, 64 × 56, anchored at (32, 46) like the hero, drawn first with the hero on top. Its back half passes behind the legs, its front half sits in front of the feet. **No two frames are the same:** in every rank a light ripple spreads out from the feet across the 3 frames (small → mid → wide), and each frame has its own beat on top (below). Played 1 → 2 → 3 → 1 it pulses. Sheets: [`art/sprites/hero/aura/`](../../art/sprites/hero/aura/) (`blaze.png` … `keeper.png`, 3 frames in a row). Preview: [`art/previews/hero/aura.png`](../../art/previews/hero/aura.png).

| Rank | Aura | Animation (3 frames) |
|---|---|---|
| Wick, Spark, Flame | None | — |
| Blaze | Warm dithered floor glow; orange ring with white-hot gleams; dashed inner ring; four diamond nodes on the diagonals; embers drifting inside and sparks rising | 1 flare (orange) → 2 peak (bright gold, ripple at mid) → 3 ebb (deep orange, ripple at the rim); gleams travel, sparks rise |
| Torch | Ember floor glow (solid core, dithered edge); heavy double ring; a band of flame notches before a bright inner ring; a **crown of flames** licking up from the ring; sparks and star-sparks rising | Each frame a different crown: 1 tall flames at the sides → 2 tall at the diagonals → 3 tall at front and back, so the fire seems to run round the ring |
| *Flickering* | **Broken violet circle**: a patchy violet floor with glowing cracks running from the hero's feet; rings snapped into arcs; violet lightning; smoke where the flames were; ember shards and violet motes | 1 nearly whole → 2 breaking (arcs jump, two bolts) → 3 almost out, with a pillar of violet light flashing up; reads as a light that keeps failing |
| Beacon | **Rune circle**: dark-gold floor glow; dark-gold outer ring, bright-gold inner ring, rune ticks between them, arrow points at the four compass points | 1 rest → 2 four light pillars shoot up from the compass points → 3 settle; the runes turn |
| Keeper | **Star seal**: gold floor glow; silver and gold rings around a **six-point star**, one node at each point in a Beacon color (gold, hearth orange, sea teal, ice blue, ember red, silver), sparkles in the air | The star turns; each frame a different pair of nodes sends up a beam in its own color, so the six colors take turns |

**Portrait expressions.** Neutral, happy, sad, angry, surprised, **panicking** (signature: sweat drop, wide eyes, "okay okay okay").

### The player's hero

At the start of a new save the player picks a **look** (Male or Female) and types a **name**. The look sets the face and the hair the hero starts with; **the hair is its own layer**, so the hair style and hair colour can be changed later, on either look (clothes will follow the same way). Everything else about the hero is the same: personality, backstory, wants and needs, every line of dialogue, every relationship. The story was written for both; nothing is cut or added for one of them.

| | Male | Female |
|---|---|---|
| **Default name** | Lio | Lia |
| **Pronouns in the script** | he / him / his | she / her / her |
| **Kin words** | grandson, great-grandson, boy | granddaughter, great-granddaughter, girl |
| **Starting hair** | Short, messy chestnut with a cowlick on top; ears and sideburns show | Long chestnut hair past the shoulders, a small tuft on top tied with a red band that sticks up anyway |
| **Face** | Thicker brows | Softer brows, longer lashes |
| **Shared** | Freckles, big blue eyes (Aldric's), flour or soot somewhere, the red scarf, every outfit piece on the rank table, every class animation | |

**Name rules.**

| Rule | Detail |
|---|---|
| **Where** | The birthday banner at the start of a new save ([Arc 1](../script/arc-1-it-picked-you.md#new-game--the-banner-before-the-first-comic-no-words)) |
| **Length** | 1–20 characters |
| **Characters** | Letters **a–z only** (upper or lower case). No spaces, digits, accents or symbols. Shown exactly as typed everywhere except the birthday banner, which is painted in capitals. |
| **Filter** | **No word filter.** Any a–z name is accepted except the names below. |
| **NPC names are refused** | The hero can't share a name with any named character in the game. The check ignores upper/lower case and matches the whole name, so *Pip* and *PIP* are refused but *Pippa* is fine. The list: **Aldric, Ashfang, Biscuit, Bramble, Brokk, Coralie, Dagny, Dunn, Elise, Flick, Grumbles, Henderson, Hob, Hollis, Ithiel, June, Kara, Mae, Maris, Marlo, Nerissa, Pip, Rusk, Sal, Sereth, Thorga, Tom, Truffle, Varka, Wren**, plus full names and titles written without spaces (*GrandmaMae*, *SageBramble*, *OldMotherOak*, *OldGrumbles*, *BakerTom*…). Every new named character is added to the list. A refused name gets Flick on the banner: *"Taken. Trust me, it'd get weird."* |
| **Settled once set** | The name and look (the face) **can't be changed** in that save. To use a different name or look, start a **new game** (a new save slot, or a Legacy start). The hair style and hair colour are not part of this: they can be changed in the save. |
| **Per save** | Each of the 5 save slots has its own hero, name and look. A Legacy start asks again. |
| **Long names** | Anywhere space is tight (HUD nameplate, notification titles, the banner) the text shrinks to fit; the name is never cut. |

**Hair layer.** The hair is drawn apart from the head ([`art/src/handdrawn/lio/heads.py`](../../art/src/handdrawn/lio/heads.py)): each **hair style** is a drawing for each of the five turns of his head, laid over it, so any style goes on either face. The styles: **short** (Lio's), **long** (Lia's, a knot on top and the rest over the shoulders), **spiky** (it stands up in points), **ponytail** (a high tail tied with a red band), **bob** (chin length, a straight fringe, over the ears), **buzz** (cropped close, so that his brows show) and **bald** (nothing but his brows). A style may rise above the head (the tuft, the points, the knot, the tied tail). In the game the hero is two sheets drawn on top of each other: the **base sheet** of his look and rank, then the **hair sheet** of his style, one for either face and every rank (`art/sprites/hero/<stance>/base/`, `art/sprites/hero/<stance>/hair/`, between the weapon's back and front sheets). The hair has five tones, and which one lies where the light decides. All of it is **chestnut** so far (`#D8A468` / `#B07846` / `#875231` / `#5C3423` / `#3C2119`); **black**, **blonde**, **ginger** and **silver** are to be another five tones each. A new style is one drawing a turn. Preview: [`art/previews/hero/hair.png`](../../art/previews/hero/hair.png).

**Art cost of the second look.** The battle and overworld bodies, the outfits per rank and all six class animation sets are **shared**. The hair sits on its own layer (above), so the Female look adds only its face, one set of **6 dialogue portraits**, and its own versions of the few story-only sprites of the hero (the shadow hero in Ch 5 and Ch 22, the older black-armored hero in Ch 26, the comic panels that show the hero's face).

**Why it fits the story.** Mae's first gift is Elise's scarf: *"You remind me of her."* Everyone else says the hero looks like *him*, the statue. Both are true for either look; the hero's eyes are Aldric's (Ithiel: *"You have his eyes"*). The story is about a family name and a lantern, never about being a grandson or a granddaughter, and no character is a love interest, so no scene changes.

---

## Flick

| | |
|---|---|
| **Role** | Lio's companion and the game's mascot. Lives in the family lantern. |
| **Race / age** | Lumin (flame spirit), very old. Served Aldric from age 16. |
| **First appears** | Arc 1, Ch 1 |
| **Personality** | Motor-mouth, dramatic, calls himself "legendary," gives everyone nicknames. Goes very quiet when hurt. |
| **Wants / needs** | To protect Aldric's memory / to tell the truth and forgive himself |
| **Signature shape** | A **teardrop flame** with two dot eyes and stubby arms |

**Backstory.** The flame inside the Keeper's lantern. Rode on Aldric's shoulder for years, saw him make the deal with the Unwritten Book, and kept the secret. Went dormant the night Aldric died, 50 years ago, and wakes when Lio picks up the lantern.

**Appearance.** Apple-sized teardrop of flame. Two black dot eyes, a small mouth, tiny flickering arms. No legs; floats. Always glows softly.

**Mood states (show, don't tell — this is how players read his secret).**

| State | When | Size | Colors |
|---|---|---|---|
| **Normal** | Default | 10 × 12 | `#FFD66B` core, `#E8B04B` edge, `#FFF3C4` highlight |
| **Blazing** | Happy, proud, Beacons lit | 16 × 18 | Brighter, extra sparks |
| **Small / dim** | Aldric mentioned, hiding something | 6 × 8 | `#B8742A`, weak glow |
| **Guttering** | Black knight appears | Flickers out for 1 frame | — |
| **Gold-warm** | After Arc 9 (Aldric's light inside him) | 12 × 14 | Deeper gold `#E8B04B` with a faint red heart `#D4502E` |

**The lantern.** Old hexagonal iron lantern, soot-stained, one dented corner, a little loop of red thread on the handle (Mae tied it when she was five). 10 × 14 px.

**Sprite notes.** Bobs gently at Lio's shoulder. Animations: talk (mouth flicker), laugh (spins), sulk (turns away and shrinks), nap (Zzz smoke).

**Portrait expressions.** Neutral, happy, sad, angry, surprised, **smug** ("legendary"), **tiny** (hiding something).

---

## Grandma Mae

| | |
|---|---|
| **Role** | Lio's grandmother, Aldric's daughter |
| **Race / age** | Human, 75 |
| **First appears** | Arc 1, Ch 1 |
| **Personality** | Deadpan, sharp, warm underneath. Never raises her voice. |
| **Wants / needs** | To keep Lio safe / to let him go, and to talk about her father honestly |
| **Signature shape** | **Tiny figure, round spectacles, teacup** |

**Backstory.** Was five during the last Long Night, waiting at the window with her mother Elise. Watched her father come home "cold." Never asked him why. Keeps his letters in a chest nobody's allowed to open.

**Appearance.** Very small, slightly stooped. White hair in a tight bun with a wooden pin. Round wire spectacles. Sharp grey eyes. Laugh lines.

**Outfit.** Lavender wool dress, cream knitted shawl, flour-dusted apron, soft slippers. Almost always holding a teacup.

**Palette.** Hair `#E6E2DA` · Dress `#7A6A8C` · Shawl `#E8DCC0` · Apron `#C2C8D1` · Skin `#E2B48C`

**Props.** The teacup (breaks in Ch 15), Elise's chest (dark oak, iron corners), Aldric's letters, a candle for the window.

**Sprite notes.** Mostly a village and story-scene character; small battle sprite only for the Ch 24 siege (throwing rolling pins). Idle: sips tea.

**Portrait expressions.** Neutral, happy, sad, stern, surprised, **deadpan** (signature: half-lidded eyes over the teacup).

---

## Aldric

Aldric appears in four forms. They should all read as **the same man**: big frame, strong jaw, a straight nose, the lantern.

### Aldric — the statue (Arcs 1–9)
- **Bronze statue** in Wickhaven square, about 3× life size in the village view. Idealized: chin up, lantern raised, cape flowing.
- Plaque: *"ALDRIC — HUMANITY'S SAVIOR."*
- **Changes over the game:** pigeon on head (Arc 1) → face in shadow (Ch 15) → crack down the face (Arc 7) → repaired with a **gold seam**, new inscription *"One Keeper among many,"* the red scarf wrapped around its hands (epilogue).
- Palette: bronze `#8A5A2A` `#B8742A` `#D9A15A`, verdigris `#5E8A7A` in the creases.

### Young Aldric — memories (Arc 6)
| | |
|---|---|
| **Age** | About 30 |
| **Personality** | Loud, warm, confident, terrible singer. Carries everything himself. |
| **Appearance** | Tall and broad. Chestnut hair tied back, short beard, big grin, scarred knuckles. Lio's eyes. |
| **Outfit** | Deep **burgundy Keeper's coat** with gold trim, heavy leather belt, a single dented pauldron, **Kara's huge greatsword** on his back. The iron lantern on his hip, Flick on his shoulder. |
| **Palette** | Hair `#6E4C30` · Coat `#5C1A1A` / `#9C2A2A` · Trim `#E8B04B` · Steel `#8C95A3` |
| **Playable notes** | Memory-mode hero. Sprite 26 × 34 (bigger than Lio). Only Human gear equippable until after the ending. After touching the Book (Ch 18), his light changes from gold to **grey-violet** `#8A7AA8`. |

### Old Aldric — journal and the epilogue light
- Seen only in Mae's memories (an old man in a plain brown coat, white beard, the warm face under the statue's idealized one) and as the freed soul at the end of Arc 9, in the Keeper's burgundy coat that he wore under the black armor all along.

### Aldric's walking sprites
**`art/src/cast/regions/aldric.py`** (`art/sprites/npc/aldric/young-aldric.png`, `old-aldric.png`; line-up `art/previews/npc/aldric.png`). Same skeleton and actions as the townsfolk (idle, walk, talk in 4 directions).
- **Young Aldric:** 3 px taller than the hero and broad. Chestnut hair swept back and tied, a short beard, a big toothy grin, Lio's blue eyes. Burgundy coat open over a cream shirt with gold trim, a heavy belt, a dented steel pauldron, Kara's greatsword on his back (hilt over the shoulder from the front), the iron lantern on his hip. Flick (a little gold teardrop flame with eyes, swaying) rides on his right shoulder in every view; the sword hilt is over his left.
- **Old Aldric:** thin white hair combed back, white brows and beard, smile lines, the same blue eyes, a warm smile. Plain brown coat over a cream shirt, a walking stick.
- The statue is a set piece for the village scene, not a sprite.

### The Hollow Keeper
See [`villains-and-bosses.md`](villains-and-bosses.md#2-the-hollow-keeper).
