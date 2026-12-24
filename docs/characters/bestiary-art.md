# Bestiary art: references, designs and animations

How each mob and boss was drawn: the references it was checked against, what makes it its own creature, where its
code lives, and the animations its sheet has. Every one faces eight ways (east, south-east, south, south-west, west,
north-west, north, north-east). The left-facing views mirror the right-facing ones, as they do for the cast.

References were image searches, used only to look at shape and proportion. Nothing was downloaded or traced.

## How they are drawn

| Group | Builder | Method |
|---|---|---|
| 18 beast mobs | `art/src/builders/mob_drawn.py` | Parts placed in 3D (x across, y forward, z up), turned to each view, projected for the game's three-quarter camera and drawn back to front at the hero's pixel size: flat tones, a lit top and shaded underside, the dark plum line on the silhouette only. Hurt flash and death smoke come from `shadow_common`. |
| The Gloomhound | `art/handdrawn/gloomhound*.pxo` | Pixelorama projects, one per view, rigged with Skeletor. First pass: curves placed by hand and inked at pixel size, posed by one skeleton for all eight directions (`art/src/handdrawn/hound/`, skill `handdrawn-rig`). |
| 19 bosses | `art/src/builders/boss_rig.py` | The same rig at k× scale (1.5–3× the hero's height, per the boss style). They don't need the CraftPix packs. |
| 4 bosses | `art/src/builders/boss_handdrawn.py` | Drawn at half size with their own three-quarter views, then enlarged by EPX (scorpion, drake, Bog Wyrm, colossus). |
| 9 people mobs | `art/src/builders/mob_people.py` | The rig in the cast's chibi proportions, at Lio's height. |

## Mobs

| Mob | References | Design | Animations |
|---|---|---|---|
| Gloom-wolf | 8-direction wolf packs (front: head over chest; back: rump and tail) | Violet wolf, a smoke-grey ruff, a tail that breaks into smoke, ember eyes | idle, run (gallop), attack (crouch, lunge, bite), hurt, death |
| Frost wolf | Ice/white wolf sprites | Heavier, ice-blue, ice crystals down its spine | Frost breath on the bite |
| Dusk fox | Two-tailed fox (kitsune) sprites | Slender, a white bib, two ember-tipped tails | Pounces up and over, sparks flick off its tails |
| Thorn boar | Top-down boar sprites | Squat, a mane of green thorns, tusks curving up | Charge and gore |
| Dusk hare | Jackalope sprites | Long ears, small antlers, big haunches; sits up when idle | Hops; turns and double-kicks |
| Rot stag | Undead / spirit stag sprites | Mossy branched antlers, bare ribs, mushrooms on its back, sickly green eyes | Head-down antler charge |
| Murk slime | Slime sprite sheets | Glossy green dome, a sunken skull, rising bubbles, weed on its crown | Squash-and-stretch hops; a gulping mouth |
| Ink slime | Slime sprite sheets | Glossy black, many small eyes, drips running into a puddle | Spits a gob of ink |
| Cinder slime | Slime / lava sprites | Dark crust split by glowing molten cracks | Erupts sparks |
| Shadow crow | Crow / raven sprites | Black, violet-dark, a fanned tail, an amber beak | Dives beak-first |
| Ice bat | Top-down bat sprites (wings spread, finger struts) | Big ears, fangs, icicles along the wing edges | Dives |
| Ink moth | Moth sprites (broad patterned wings, feathered antennae) | Parchment wings with lines of writing and ink eye-spots | Bursts of ink dust |
| Drowned lantern | Cursed lantern / lantern ghost sprites | Iron cage, broken chain, a ghost flame with a face, trailing weed | Flares out a ring of ghost-light |
| Bramble snake | Top-down snake sprites | Twisted vine body, thorns, a hood of leaves | Coils and strikes |
| Fog crab | Top-down crab sprites | Barnacled shell, eyes on stalks, one big claw, mist round its feet | Raises and snaps the claw |
| Sand scorpion | Top-down scorpion sprites | Banded sand-tan plates, pincers, a thick arching tail, a dark sting | Pincers snap, the sting strikes with venom |
| Rot treant | Treant / evil stump sprites | Walking stump, root feet, branch arms, glowing knot-eyes, moss and mushrooms | Branch-arm slam |
| Shadow scarecrow | Scarecrow enemy sprites | Hops on its pole, a stitched sack head, a hat, a ragged coat, straw hands | Sickle swing |

All the flyers have fly, attack, hurt and death; all the ground mobs have idle, run, attack, hurt and death.

## Bosses drawn in `boss_rig.py`

| Boss | References | Design | Animations (abilities) |
|---|---|---|---|
| Gloomhound Alpha (Ch 1; drawn in Pixelorama) | 8-direction wolves and hell hounds; Muybridge's galloping dogs (*Animal Locomotion*, plates 707-710) | A hunched shadow wolf with high shoulders, a dark brow over a pale muzzle, ember eyes, a mane and tail of violet flame, a frayed red collar with its torn end loose and a gold bell | idle, walk (stalks), run (gallops), attack_windup (coils) and attack (a leap that ends in a bite), howl_windup (sits, draws its breath) and howl, death (thrown back, crashes on its chest, lies with its chin on its paws) and its cleansing (its fire turns gold and burns it away; Biscuit, in the same collar and bell, shakes himself off and wags) |
| The Thornmother (Ch 2; drawn in Pixelorama) | villains-and-bosses.md: "a towering tangle of black thorns with a sorrowful face" | A grieving mother rooted to the ground: a pale face with ember eyes under a veil of black-violet thorn canes with amber sparks, a gown of bark that runs out into roots, the last of her light held in her hands | idle (rocks the light), lash_windup and lash (a cane whipped over her head), slam_windup and slam (both hands into her roots; thorns burst out under Lio, `thornmother-burst.png`), weep_windup and weep (hides her face, then flings her arms open; amber tears), death, then the cleansing: Old Mother Oak, the same woman on the same roots, her bark alive again, with silver braids and a crown of oak leaves |
| Bramblebeast (Ch 4; drawn in Pixelorama) | Wild boars: how they are built, how they gallop (hunt-animals pack, field guides); the story's "huge boar wrapped in black brambles" with "a curly pink tail" | A boar three times as long as Lio is tall: a hump of shoulders over short legs, a wedge of a head with bone tusks and two embers under the brow; a coat of night violet, paler on the muzzle, black on the legs and down the back; wound in black canes edged with the hound's violet, more of them standing on his back with their tips alight; and behind it all the one warm thing on him, a curly pink tail (so all eight views are drawn, none mirrored) | idle (snorts, an ear flicks), walk (slow, his head low), stampede_windup (paws the ground) and stampede (a gallop), gore_windup and gore (tusks low, then thrown up in a white arc), quills_windup and quills (draws himself in; the canes stand up and fly: `bramblebeast-quill.png`, `bramblebeast-thorns.png`), wallow_windup and wallow (over his back), daze (sits), death, then the cleansing: Truffle (`handdrawn/truffle*.pxo`), a muddy little piglet with the same curly tail, who has no idea where he is |
| Avalanche Troll (Ch 10) | Yeti sprites | A white-shagged yeti with a blue-black face, a heavy jaw, icicle tusks, long arms | idle, walk, throw (a snow boulder lifted overhead and hurled) |
| Cinder Golem (Ch 14) | Lava golem sprites | Basalt blocks with molten seams, a furnace heart behind a grate, a slit of fire for eyes, fists like anvils | idle, slam (both fists down, a ring of fire) |
| Echo of the Last Night (Ch 16) | Wraith / banshee sprites | A hooded wraith drifting above the floor, bone-white hands, a cracked bronze bell | idle, attack (tolls the bell: soul rings) |
| Thornwall Sentinel (Ch 19) | Earth golem sprites; tortoise | An old tortoise whose shell has grown into a hedge, stump legs, a hooked beak, moss on its brow | idle, attack (neck shoots out, beak snaps), slam (rears and stomps: a ring of thorns) |
| The Codex Guardian (Ch 20) | Grimoire and book-mimic sprites | A chained grimoire: a crimson throat, torn-page teeth, an eye in its throat, a bookmark-ribbon tongue | idle, attack (bites, the tongue lashes, pages fly out) |
| The Mirror Knight (Ch 5; drawn in Pixelorama) | A professional swordsman's sheet for his build, how pixel artists shade polished metal, how sword and shield are held together; the story's "Lio, taller, in Aldric's armour, with the statue's cold confident smile; under the smile, his own freckles" | Lio's reflection, more than twice his height: Aldric's plate polished until the night stands in it (dark blue steel, a few hard glints, gold trims, the Keepers' sun on his chest), a circlet in Lio's brown hair, ember eyes over a fixed smile, and Lio's freckles; a round mirror for a shield, and a cape of shadow whose hem burns with the hound's violet. As a reflection he is the other way round: his sword is in his left hand (so all eight views are drawn, none mirrored) | idle, walk, run, slash_windup, slash and back (a cut from one side, the next from the other, in white-gold crescents), blink_windup and blink (he salutes and turns to light from his feet up, then comes down blade first), guard (behind his mirror), reflect_windup and reflect (he strikes the mirror with his sword), lunge_windup and lunge (he aims along the blade, then is through), death (gold cracks run over him, down to his knees), then his end: he breaks like glass, and nobody is left standing there (`builders/shatter.py`). His glass is drawn apart (`handdrawn/mirrorknight/glass.py`): the mirror pool and its cracks, a standing mirror in a silver frame and in a golden one, shards, and the blow that his shield throws back. Every reflection, in the pool, in a mirror or in glass at Lio's side, is his own drawing from the other side, turned left to right; Lio's are Lio's |
| The Ice Warden (Ch 11) | Orc guards, frost knights; the story's "an orc guard in black ice, still standing at attention, facing the road, a brass message tube frozen in his hand" | Glassy blue-black ice with pale cracks and frost on its edges, a mantle hung with icicles, a heavy orc jaw with tusks of clear ice, a frozen cap, a spear held upright, the brass tube in his left hand | idle (at attention, not a breath), thrust (two spear jabs), cast (the spear raised, frost gathering at its point) |
| The Long Night's Vanguard (Ch 17) | Spear squads; the story's "shadows flooding Concord's streets, a crowd of helmets and spears under a black banner" | A phalanx of twelve shadow soldiers in kettle and nasal helms with ember eyes, the front rank's round shields locked, a forest of spears, a black banner with a broken sun behind | idle, walk (they march), attack (every spear lowers and the block lunges: Surge, Press of Shields) |
| Shadows of Despair (Ch 18) | Shadow crowds; the story's "shadows shaped like Elise, little Mae and the townsfolk, backs turned; Elise's red scarf" | Three looming smoke silhouettes, always facing away from Lio, their hems trailing into the floor: Elise with long hair and her red scarf (the only colour), little Mae with two bunches, a townsman in a bowler hat | idle, walk (they drift), attack (they lift their hands and murmur: Whispers, Everyone Leaves) |
| Shadowed Pip (Ch 6; drawn in Pixelorama) | Children's fear of the dark (the monster under the bed), night hands and bosses that are two hands (Don't Starve's Night Hand, Zelda's Bongo Bongo), a creature that fear itself has taken hold of (Ori's Mora), how pixel artists draw heavy cloth; the story's "a small boy wrapped in darkness. He's holding a wooden toy guard, painted to look like Wren" | Two of them: a small boy, frightened, with brown hair, a green shirt and his toy in his arms, and behind and over him his own blanket, night violet with stitched stars, that has grown a dark face with ember eyes, two ears and long arms, and holds him as he holds the toy. The boy is the only thing on it in the colours of the day (so all eight views are drawn, none mirrored) | idle, walk, pat_windup and pat, puppet_windup and puppet (a candle in one hand, the other before it), reach_windup and reach (both arms down into the floor), hide (down to a heap with toes), boo, toy_windup and toy, blow_windup and blow, daze, death (the blanket stands up empty and falls together over him); his candles, hands, empty blankets, BOO! and the eyes: `python3 -m handdrawn.pip.things`. Cleansed: Pip, the same boy (`npc/wickhaven/pip.png`) |
| The Lost Caravan (Ch 7; drawn in Pixelorama) | Conestoga wagons (the bed that sags in the middle, the bonnet that leans out over both ends, small front and big hind wheels, the hames bells), wagon trains that circled at night, a boss that is a train (Cuphead's Head of the Train); the story's "a ghostly wagon made of shadow rolls out of the fog, pulled by nothing, hands reaching from inside" | A covered wagon that hauls itself along on two great arms out of the dark of its hood, in the empty shafts, collar and bells of a horse that isn't there. Night-violet canvas patched with the blue of the company's jackets, the same blue on its sleeves, two lanterns for eyes, smaller hands on the rail and somebody looking out of every hole (so all eight views are drawn, none mirrored) | idle, walk (hand before hand; the wheels turn as fast as the ground goes by), run (both arms at once), dig, skid, reach_windup and reach (the arms are gone into the canvas: the game draws them over the floor), throw_windup and throw, call_windup and call (it rears up), daze (its right front wheel is off), death; its long arms, cargo, lost wheel, barrel carts, lights and MINE!: `python3 -m handdrawn.caravan.things`. Cleansed: the Caravan Crew (`npc/saltmere/caravan-crew.png`), the same wagon by day |
| Shade Sentinel (Ch 3; drawn in Pixelorama) | Hollow-armour knights; the story's "a suit of hollow armour full of shadow, a leather journal visible through the chest plate" | Rusted iron armour green with verdigris, shadow leaking from its joints, an empty bucket helm with ember eyes in a T-slit, a crack down its breastplate with Aldric's journal inside, a notched greatsword in his right hand, a tower shield with the Keepers' faded sun on his left arm (so all eight views are drawn, none mirrored). Unlike the Black Knight's dark plate | idle (the shadow swells and lifts one plate after the other), walk (heavy steps, every plate comes down late), cleave_windup and cleave (hauled off his shoulder, one wide crescent), whirl_windup and whirl (two drawings; the game turns him to his left), rush_windup and rush (behind his shield), bash_windup and bash (the shield into the ground: Quake), daze (on one knee, on his sword), death (the shadow goes out of him and the suit sits down empty, its helm rolls off), then the cleansing: The Empty Armour (`npc/cleansed`), the same suit old and rusty, Aldric's journal alight in its chest plate |
| The Siren of Grey Water (Ch 8; drawn in Pixelorama) | Sirens on rocks in surf, Waterhouse's *A Mermaid* (how she sits, one long stream of hair), sand on a Chladni plate, which takes the shape of a held note; the story's "a shadow singing on a black rock" and "still clutching a white flag of peace" | A merfolk woman, small on a black, wet rock. Teal hair as long as she is: at rest it hangs over one shoulder, and it rises and fans out as her song swells. A sky-blue blouse under a violet bodice, a violet tail round the rock's foot with fins as pale as foam, pearls, ember eyes; in her left hand, on a torn-off staff, the one bright thing on her: the white flag. Her rock is a thing of its own, because she leaves it (all eight views are drawn, none mirrored) | idle, sing_windup and sing (Siren Song, Hold the Note), beat (the Refrain: the flag is her baton), slap_windup and slap, dive (head first off her rock, the tail last), leap (out of the water), daze (off-key, out of breath), death; the water, her rock, notes, spouts, the shade and the flag she swims with, the boats and their wrecks, the drowned voices: `python3 -m handdrawn.siren.things`. Cleansed: Teacher Maris (`npc/saltmere/teacher-maris.png`), sitting in the shallows with the same flag |
| The Night Herald (Ch 24) | Wraith and herald references; the story's "tall robed shadow with a horn, floating above the black army" | Tall, masked, a double-peaked hood, a crimson tabard with a broken sun, an ivory war horn banded in gold, a black banner on a staff, floating over smoke | idle, attack (horn to the mask: rings of doom), summon (raises the banner, shadows well up) |
| The Black Knight (Ch 12), the Hollow Keeper (Ch 21, Ch 27) | Hollow-armour knights; the story's full spec (`villains-and-bosses.md` §2) | One figure for every stage: cracked black plate cut like Aldric's old Keeper armour, a long plated coat and belt, grey-violet light through the cracks, a T-visor with dying-ember eyes, frosted gauntlets, a tattered black cloak, the black hexagonal lantern with a violet flame, the black Dawnbreaker. Ch 12: whole, hairline cracks. Ch 21: badly cracked, shadow pouring out, then (the X animations) the helm split on Aldric's grey, tired face. Ch 27: helmetless, bearded, three phases: whole, flaking, then flickering violet and gold | idle, walk, slash (overhead, then the Dawnbreaker Cut: a black arc of fire with a journal page beside it), for each stage |
| The Hollow Vanguard (Ch 25) | The story's "six towering shadows of the leaders who refused at the Council, each holding their race's dark Beacon symbol" | Six shadow leaders standing in an arc, each its own silhouette: the wolf-headed beastkin, the stout bearded dwarf, the King of Aurel in a mantle and crown, young Ithiel with pointed ears and a bow, the merfolk queen with fins and a tiara, the orc chief in a horned helm. Each holds its race's Beacon, unlit and dark with a cold violet flame: a hearth bowl, an ember, a lantern, a star, a conch, a frost crystal | idle, attack (the six Beacons lifted together) |

## Bosses drawn earlier (half size, then enlarged)

| Boss | Design |
|---|---|
| Sandshade Scorpion (Ch 13) | Glass-plated scorpion with its own three-quarter views |
| Magma Drake (Ch 15) | A drake coiled round a beacon tower, bat wings, fire breath |
| Bog Wyrm (Ch 9) | Drawn from serpent-boss references: a coiled body in stacked rings, an S-neck, a pale segmented belly |
| Gloom Colossus (Ch 23) | A giant with its own turned three-quarter views |

## People mobs (drawn in `mob_people.py`)

The nine people mobs are drawn on the rig in the cast's chibi proportions: a big head with a readable face on a short
body, at Lio's height. Each is its own figure, with its own attack:

| Mob | Design | Attack |
|---|---|---|
| Hollow knight | A small copy of the Hollow Keeper: cracked black plate, T-visor with ember eyes, heater shield | Shield Wall, a sword cut |
| Long-night shade | A shadow foot-soldier: nasal helm, tattered cape, legs fading into smoke, a longsword | Two Cuts |
| Ink shade | Hooded, ink-black, dripping, two pale eyes in the dark of the hood, a curved sabre | Ink Step: melts into its puddle and runs |
| Snow shade | A frost troll: horned helm, an ice mantle, an underbite with tusks, a club | Snowball: scoops, then hurls |
| Mine shade | A goblin-faced orc miner: overalls, a kettle helmet with its lamp still lit, a pickaxe | Cave-in: the pick into the floor |
| Slag imp | Curled horns, pointed ears, bat wings, a lizard tail, slag glowing through its skin; it hovers | Slag Glob |
| Net wraith | A drowned fisherman: leather cap, straggly dripping beard, open vest, trident, a net | Fishing Net: flung out |
| Silent ghost | A yurei: a white robe, long black hair down her back and over her face, floating | Hush: arms up, a pale ring |
| Page wraith | A hooded scribe of ink, a quill-wand, pages turning round it | Written Lines |

No boss or mob is built from LPC layers any more (only the arena's practice orcs are). **Lio's Doubt and Shadow Lio** are drawn from the hero's own figure (`doubt.py`), because they are copies of Lio, each with its own finish: the Doubt (Lio at 16 in shadow, the burnt cake held out) with smoke rising off his head and shoulders and shadow dripping off him; Shadow Lio (older, in the Keeper armour, in the Book's ink) rimmed in the Book's violet light, cracks of it in his armour, ink dripping.

References checked: hollow-armour knights (a dark plate helm with a lit visor slit), hooded shades (a void face with two eyes), winged imps, sirens on rocks in surf, yurei ghost girls, frost knights, ghost miners and orc guards. Then the rest, one per figure: knights with a mirror for a shield (the Mirror Knight: Lio's bare head over night-blue plate), shadow doubles of the player (Lio's Doubt, Shadow Lio), drowned fishermen with tridents (the net wraith), spear squads (the Vanguards), hooded spellcasters (the page wraith), a frightened child wrapped in darkness (Pip) and crowds of shadows (Despair). Each design above was drawn after them.

Each boss's reference is also the look column in `villains-and-bosses.md` §4, and each mob's its entry in `page/js/combat-shadows.js`.

## Which animation each ability plays

`page/js/boss-data.js` names it with `anim` and `hitFrame` (the frame the hit lands on). Any ability that doesn't name one
plays the first of `attack`, `slash`, `gore`, `cleave`, `lash`, `snap`, `slam`, `strike`, `swing`, `stab` that the boss has.
The bosses drawn here name theirs:

- Gloomhound: `howl`
- Avalanche Troll: `throw`
- Cinder Golem: `slam`
- Thornwall: `slam` for Briar Burst and Roots Rise
- Echo: `attack`, its toll
- Codex: `attack`, its bite
- Thornmother: `lash`; `slam` for Bramble Hedges and Creeping Roots; `weep` for Weep and Crows
- Siren: `beat` for the Refrain; `slap` for Tail Slap; `sing` for Siren Song, Hold the Note and the Choir; `dive` and `leap` for Undertow; `daze` when she is off-key or out of breath
- Ice Warden: `thrust`; `cast` for Frozen Road, Icicle Ring, Spear Hail and Freezing Gale
- Mirror Knight: `slash` for Twin Slash, his reflection the same; `blink` for Wrong Reflection; `reflect` to call up his mirrors and for the Mirror Ray; `lunge` out of each mirror; `guard`; `lunge_windup` to point at Lio (Which One Is You?)
- Shadowed Pip: `pat` for Pat-a-cake; `puppet` for the wolf and the bird; `reach` for Under the Bed; `hide` for Hide-and-Seek and to duck; `boo`; `blow` for Fwooo; `toy` for the Guard's Shadow; `daze` when he is found
- Lost Caravan: `reach` for Mine! and the last grab of Circle the Wagons; `throw` for Lost Cargo; `dig` before it sets off, then `run`, for All of It! and Through the Fog; `skid` as it stops or loses a wheel; `daze` till a hand has fetched it; `call` as it comes and for Circle the Wagons
- Shade Sentinel: `cleave` for Cleave and Shade Blade; `whirl`; `rush`; `bash` for Quake
- Bramblebeast: `gore`; `stampede`; `quills` for Quill Burst and Squeal; `wallow`
- Night Herald: `attack` for Horn Blast, Dirge and Doom Notes; `summon` for The Army
- Shadows of Despair: `attack` for Whispers and Everyone Leaves
