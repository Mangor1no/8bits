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

Sprites: [`art/src/hero/outfits.py`](../../art/src/hero/outfits.py). Overview: [`art/previews/hero/ranks.png`](../../art/previews/hero/ranks.png).

**Sprite sheets** ([`art/src/hero/figure.py`](../../art/src/hero/figure.py)). The hero is a **top-down RPG chibi in 4 directions**, laid out like a standard character sheet: for every action there are four rows, **facing down, left, right, up**. Facing down is the approved front sprite ([`outfits.py`](../../art/src/hero/outfits.py)) with both arms redrawn as limbs and each leg moving as its own piece, so the arms swing and the legs stride fully; while running the sword's angle follows the arm swing in every direction; the side and back views are drawn to match, in every rank outfit (left is right mirrored). One sheet per look and rank in [`art/sprites/hero/full/`](../../art/sprites/hero/full/) (`male-wick.png` … `female-keeper.png`, each with its starting hair), plus the layers the game puts together, per weapon stance (`sword/`, `knight/`, `heavy/`, `daggers/`, `bow/`, `staff/`, `crossbow/`): a bald base sheet per look and rank in `<stance>/base/` and a hair sheet per style and rank in `<stance>/hair/` (see *Hair layer* below), and two weapon sheets per weapon in `weapons/` (see *Weapons* below): **64 × 56 frames**, transparent, with no ground shadow (the game draws it); the ground under the hero is **(32, 46)**, the same anchor as the aura. **The hero holds his main weapon in his right hand** (viewer's left facing down, viewer's right facing up, the near hand facing right; the left-facing row is the right-facing row mirrored, as on every 4-direction sheet). **The bow is the exception**: held in the left hand, drawn with the right. **The lantern hangs from his belt on the left hip, so both hands are free** for the weapon and the off hand (a shield, the second dagger, a two-handed grip). The lantern shows at the hip facing down and up and is hidden behind his body in the side view; its glow is the engine light either way. He only takes it in hand for lantern skills and for the weak lantern swing he fights with before his first weapon drop. Previews per rank in [`art/previews/hero/actions/`](../../art/previews/hero/actions/), animated GIFs (every rank, 4 directions, on the aura) in [`art/previews/hero/anim/`](../../art/previews/hero/anim/).

There is **no walk**: the hero always runs, in the field and in battle.

| Rows | Action | Frames | What happens | Suggested ms |
|---|---|---|---|---|
| 1–4 | Idle | 10 | Breathes (body sinks 1 px and rises), the scarf end sways, one blink | 140 |
| 5–8 | Run | 8 | Two strides, each contact (legs apart) → low (body sinks) → passing → airborne (body leaves the ground, the shadow stays); leaning in, sword held low and turning with the arm swing (the blade is drawn as one straight line from pommel to tip, so it never looks bent), the off arm pumps, the scarf streams back | 90 |
| 9–12 | Attack | 8 | Same footwork idea as the run attack, from a standstill: weight back with the off arm reaching forward on the wind-up, front knee up as the sword rises, step in, a wide low lunge with the off arm thrown back, the back foot sliding in on the follow-through. Ready → pull back → sword raised → spin slash: a thin white-blue arc opens, a gold crescent follows the blade, the arc runs round the hero and fades → recover | 80 |
| 13–16 | Run attack | 8 | Never rigid: the feet go into a step-in, a knee-up gather, a wide low lunge and a back-foot kick, and the off arm reaches forward while the sword goes back and is thrown back for balance as the blade comes through. Sword drawn back → raised → swept low → rises through with a gold trail → held high inside a wide white arc → follow-through as the arc fades in dots → back to running. Every slash arc lies over the sword. Facing down and in the side view it is drawn through the blade tip (a circle about the shoulder, from where the tip was to where it is). In the side view the run attack cuts top to bottom: the sword is pulled back, raised behind his head, comes over the top, cuts level through the front with the gold trail, then down the front and finishes low by the ground; he stays up while the blade is high and drops into a wide crouch on frames 6–7 as it comes down. Facing up, the blade comes out on his left, sweeps flat in front of him (seen as an arc over his head) and ends out on his right | 80 |
| 17–20 | Hurt | 5 | Knocked back with eyes squeezed shut, then flashes red → bright red → dark red | 100 |
| 21–24 | Death | 7 | Staggers, sinks to the knees, falls (red flash over 3 frames), lies still | 140 |

**Hero-only pieces in every view:** the hooded capelet (over the shoulders; its hood lies on his back), the long scarf end (drawn as one shaded ribbon from the knot at his left shoulder: over the capelet facing down and up, trailing from the nape facing right; it sways when standing and streams out when running), and a fist closed over the sword grip in the side and back views (facing right the sword hand is held out in front of him, clear of the body and the capelet). In attacks the sword arm comes out over the capelet facing right; facing up, the wind-up arm comes out at the capelet's edge; once the sword is raised in front of him and through the swing, his hands stay hidden behind the capelet and head, only the blade showing. The face has a small mouth and freckles above the scarf; facing right the head is 1 px taller than the base side head and set 2 px back over the shoulders, a real profile: the eye's iris sits at its front edge (the white behind it), so he looks the way he faces; the nose tip sticks out past the brow at the bottom of the eye, a blush on the cheek, the mouth, and a chin under it. Running facing down, the sword swings between 45 degrees and steeper, never out flat.

The full sheets above hold the plain sword. **Weapons** ([`art/src/hero/armory.py`](../../art/src/hero/armory.py)): every weapon type has its own **stance**, a full set of the six actions in 4 directions with the same frame counts, rows and anchor, so the game swaps a stance's sheets as a whole when the weapon type changes ([`hero-builds.md`](../systems/hero-builds.md#how-each-class-looks-in-battle)). All **21 base silhouettes** of [`items.md`](../systems/items.md#3-weapons) are drawn:

| Stance (folder) | Class | Weapons (slug) | How it moves |
|---|---|---|---|
| `sword` | before a class | `plain-sword` | The sheets above |
| `knight` | Knight | `arming-sword` (buckler), `broadsword` (heater), `longsword` (tower shield) | The sword's actions with a shield on the off arm: carried at rest, raised to guard on the wind-up and while lunging, swung out for balance; facing up the shield's wooden back shows on his back, unless raised |
| `heavy` | Breaker | `woodsmans-axe`, `bearded-axe`, `great-axe`, `mallet`, `warhammer`, `great-maul` | Two hands on the haft, carried on the shoulder when running. The attack lifts the head overhead and slams it down: the ground cracks with frost and ice shards fly; the run attack swings it round in a flat arc |
| `daggers` | Assassin | `twin-knives`, `fang-daggers`, `kris-pair` | One blade in each hand, held low and forward. Attack: a slash with each hand (orange crescents), then a stab; the run attack is a dash with speed lines and two crossing cuts that leave an X |
| `bow` | Archer | `shortbow`, `recurve-bow`, `longbow` | Bow in the left hand, quiver on the back. Nock, draw to the cheek (a glint), loose: a big red-fletched arrow flies out over 3 frames; the run attack shoots on the move |
| `staff` | Mage | `walking-staff` (teal grip, ruby knob, red ribbon), `crook-staff` (pale birch, a leafy curl and a gold bell), `orb-staff` (violet with gold bands, a glowing orb in gold prongs) | Held upright at rest; the attack raises the staff and casts a burst of frost magic at its head. Facing up, the staff stays in view in front of him, held up at his side and raised high to cast, the burst on its head |
| `crossbow` | Artificer | `hand-crossbow`, `windlass-crossbow`, `arbalest` | Held at the hip, raised to the shoulder to aim, fired with a big ember-fletched bolt and muzzle sparks, then lowered and spanned again by the off hand (the windlass is cranked, the arbalest's stirrup is stepped in) |

**Layers and draw order.** Per stance, look, rank, hair style and weapon, the game draws four sheets with the same frames, one over the other: **weapon back** (`weapons/<slug>-back.png`: the parts behind the hero, like a blade passing behind him facing up or the far hand's dagger) → **base** (`<stance>/base/<look>-<rank>.png`: body, outfit and fists, no hair, no weapon) → **hair** (`<stance>/hair/<style>-<rank>.png`) → **weapon front** (`weapons/<slug>-front.png`: the weapon, shield or quiver in front, and the effects: arcs, cracks, arrows, bolts, magic). The base is the same for every weapon of a stance, and a weapon's sheets are the same for every look, rank and hair, so any weapon goes with any look. Stacked, the four give exactly the full render, frame by frame. Previews: [`art/previews/weapons/lineup.png`](../../art/previews/weapons/lineup.png) (every weapon in 3 directions) and one GIF per stance in [`art/previews/weapons/`](../../art/previews/weapons/) (rows are directions, columns are actions). Facing up, every swing goes away from the camera: the weapon is wound back in view, then passes behind his body, with only the slash arc showing above him. **Anything a weapon shoots or casts starts from the weapon, never from behind the head**: facing up the bow is held out past the left side of his head and the arrow leaves its grip, the crossbow is raised past his right shoulder and the bolt leaves its muzzle, the staff is raised at his side with the burst on its head, and the dagger thrust comes out past his head with the spark on its point. The companions' casters do the same (Bramble's staff, Coralie's wand, Ithiel's open hand). Still to draw: the lantern skill (cast), the signature scarf gag (6–10 frames), and the smaller overworld sprite if the field map uses one.

**Sprite notes.**
- **Signature gag:** the scarf end blows into his face or tangles round his feet, and he trips. Frequency drops each rank (Wick: often → Keeper: almost never, but it still happens once in a long while).
- Flare Slash always leaves a gold arc.
- **Rank power:** his attacks carry his rank's light. From Spark up, every swing, shot and hit gets a layer in the rank's colours, growing rank by rank: sparks → warm glow → embers → fire → flickering violet lightning → gold rays → six-colour starlight ([`combat.md`](../systems/combat.md#rank-power-every-rank-hits-harder-and-looks-it)). Preview: [`art/previews/fx/rank-power.gif`](../../art/previews/fx/rank-power.gif).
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

**Hair layer.** The hair is drawn apart from the head ([`art/src/hero/hair.py`](../../art/src/hero/hair.py)): each look has a **bald head** in every view (front, side, back) and each **hair style** is one layer per view painted over it, so any style goes on either face. Styles so far: **short** (Lio's), **long** (Lia's, with the locks behind the shoulders), **spiky** (swept up and back, jagged bangs), **ponytail** (a high tail tied with a red band, side-swept fringe), **bob** (rounded, chin length, blunt bangs over the ears) and **buzz** (cropped close). A style may rise above the head's box (the spikes, the tied tail); newer styles are drawn as the hair's inside and get their outline in code. Colours are a palette swap of the three hair shades, and the brows take the hair colour: **chestnut** (default) `#B8804E` / `#8C5634` / `#5E3624`, **black**, **blonde**, **ginger**, **silver**. In the game the hero is two sheets drawn on top of each other: the bald **base sheet** of the look and rank, then the **hair sheet** of the style and rank (`art/sprites/hero/<stance>/base/`, `art/sprites/hero/<stance>/hair/`, between the weapon's back and front sheets). Together they give exactly the full sheet, frame by frame. The exported hair sheets are chestnut for now; the other colours are drawn by the art code (see the preview) and get their own sheets once the colour list is settled (the colour also changes the brows, so a colour sheet carries them). A new style is one layer per view; a new colour is a row in the colour table. Preview: [`art/previews/hero/hair.png`](../../art/previews/hero/hair.png).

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
