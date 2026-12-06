# Keeper of the Light — Script

> Status: first draft v0.1. Story outline lives in [`../story-bible.md`](../story-bible.md).

## Files

| File | Content | Release |
|---|---|---|
| [`arc-1-it-picked-you.md`](arc-1-it-picked-you.md) | Ch 1–3 · Humans · Wickhaven | Launch |
| [`arc-2-which-one-is-you.md`](arc-2-which-one-is-you.md) | Ch 4–6 · Beastkin · Mossback Hills | Launch |
| [`arc-3-through-a-window.md`](arc-3-through-a-window.md) | Ch 7–9 · Merfolk · Saltmere Coast | Launch |
| [`arc-4-seventy-stones.md`](arc-4-seventy-stones.md) | Ch 10–12 · Orcs · Frostpeak | Launch |
| [`arc-5-two-pairs-of-hands.md`](arc-5-two-pairs-of-hands.md) | Ch 13–15 · Dwarves · Ember Mines | Launch |
| [`arc-6-no-one-offered.md`](arc-6-no-one-offered.md) | Ch 16–18 · Memories · Drowned City | Update 1 |
| [`arc-7-you-didnt-ask.md`](arc-7-you-didnt-ask.md) | Ch 19–21 · Elves · Sylvanreach | Update 1 |
| [`arc-8-unite-the-lights.md`](arc-8-unite-the-lights.md) | Ch 22–24 · All races · Wickhaven | Update 2 |
| [`arc-9-once-and-for-all.md`](arc-9-once-and-for-all.md) | Ch 25–27 · Heart of Night · Finale | Update 2 |
| [`journal-pages.md`](journal-pages.md) | Aldric's torn journal pages (collectibles) | Across all |
| [`notifications.md`](notifications.md) | Local push notifications (Flick and others) | Across all |

## Show, don't tell

**The game tells the story. Dialogue fills the gaps.** If something can be shown through gameplay, visuals or UI, it is not said out loud.

> **Status:** All 9 arcs are written in this style (v0.4).

### The storytelling toolkit (cheapest words first)

| Tool | Example |
|---|---|
| **Mechanics** | Lio fights alone in Ch 21: companion passives switch off and his stats visibly drop. The player *feels* why going alone is a mistake. |
| **Scripted fights** | Unwinnable or drawn fights (Ch 12, 18, 21) instead of someone saying "he's too strong." |
| **Stage visuals** | Every stage starts dark and brightens as it's cleared. Old fire scars in the Whispering Woods. A black knight standing in the background of stages before he's ever named. |
| **The village** | Wickhaven changes on screen: the gate opens a little more each arc, cleansed enemies move in (Biscuit on the Hendersons' porch), each race's district gets built. |
| **The statue** | Aldric's statue changes over the game: pigeon, festival flowers, a crack in Arc 7, the new inscription at the end. |
| **Flick's flame** | Flick's size and brightness show his mood. He shrinks when he's hiding something, dims when Aldric comes up, blazes after he confesses. |
| **Lio's sprite** | Rank-ups change his outfit; the scarf occasionally trips him in idle animations. |
| **UI** | Six Beacon slots on the map from Ch 3 (five dark) say "you need all six" without a speech. An empty companion slot in Ch 21. Gear that sparks ⚡ when races are feuding. |
| **Item and journal text** | Item drops carry one-line flavor text; Aldric's journal pages fill in backstory for players who want it. |
| **Dialogue** | Only for jokes, personality, and moments that need a human voice. |

### Length budgets

| Scene | When | Length | Pauses idle? |
|---|---|---|---|
| **Comic** | Big visual moments | 2–5 panels, mostly no words | Yes |
| **Story scene** | Chapter opening / closing | **6–14 bubbles** | Yes |
| **Stage moment** | Stage 5 | **≤ 8 bubbles**, mostly visual | Yes |
| **Battle banter** | Stages 3 and 7 | **1–3 bubbles** | No |
| **Tutorial beat** | Only where a system first appears (e.g. Ch 1 Stages 1–2: first fight, first drop) | **≤ 6 bubbles** | Yes |
| **Boss** | Before / after | **2–4** before, **4–8** after | Yes |
| **Campfire Talk** (optional) | Unlocked by chapter or Trust | **8–14 bubbles** | Player chooses |
| **Village chat** | Tap an NPC | **1–3 bubbles** | No |

> **Overworld:** stages are now shadow nests on a walkable map, and story scenes play as in-world cutscenes. See [`../systems/overworld.md`](../systems/overworld.md#12-how-the-script-maps-to-the-overworld) for how each scene type maps.

Target: **about 2 minutes of required reading per chapter.** Optional Campfire Talks hold the extra character depth for players who want it.

### Campfire Talks

Optional short conversations in the **Campfire** menu: backstory, jokes, small secrets. Unlocked by chapter progress or a race's Trust tier. Reward: a little Trust and a small non-gear item (an ingredient, a potion or a keepsake). Never needed to follow the main story.

### Rules

- **Max two short lines per bubble** (~80 characters).
- **One line, one job.** If a line only repeats what the player can see, cut it.
- Every scene has **Skip**, **Auto** and **Log**, and is replayable from the **Story** menu.
- Banter never pauses the game.
- Enemies are **cleansed**, never killed. Every cleansed boss *shows* who they were.

## Script format

```
### Story scene — Title
**[BG: Location, time of day]** · **[MUSIC: track mood]**
*Stage direction in italics.*

> **SPEAKER** *(expression)*: Line of dialogue.
> **OTHER**: Each line is one bubble.
```

- `*(expression)*` sets the portrait expression (happy, sad, angry, surprised, smug, quiet…).
- `[SHOW]` lines are **story told without words**: gameplay, visuals, animation, UI or village changes. Art and design implement these; they are as important as the dialogue.
- `[SYSTEM]` lines are UI moments (unlocks, rank-ups, Trust changes).
- `*BOOK:*` text is the Unwritten Book. It never speaks aloud; its words **write themselves** across the screen.

### The hero's name and gender

The player names the hero and picks **Male** or **Female** ([`main-cast.md`](../characters/main-cast.md#the-players-hero)). The script is written once for both.

| In the script | In the game |
|---|---|
| **LIO** as a speaker, "Lio" inside a line | The player's chosen name (`{Name}`). Defaults: Lio (Male), Lia (Female). |
| `{he/she}` `{him/her}` `{his/her}` `{himself/herself}` | Pronouns for the chosen look |
| `{boy/girl}` `{grandson/granddaughter}` `{great-grandson/great-granddaughter}` | Kin words for the chosen look |

- **Every line the player reads** (dialogue, `[SYSTEM]`, `*BOOK:*`, journal pages, notifications, item text) uses these tokens when it means the hero.
- **Stage directions** (`[SHOW]`, panels) and design docs say "Lio" and "he" for short. Art draws both looks for every one of them.
- **Write lines that don't need a token.** Other characters call the hero by name, "kid", "Keeper" or "dear". A token is the fallback, not the habit.
- **No line, scene or relationship changes with the look.** No romance, no "be a man", no jokes about either.
- **Names in lines:** a name can be up to 20 letters, so a line with `{Name}` keeps room for 20 and still fits two lines of a bubble.

## Dialogue style: natural and fun

People should sound like **people**, not like a fantasy novel. Read every line out loud: if nobody would actually say it, rewrite it.

**Do**
- **Contractions and casual speech.** "I'm gonna," "wait, what?", "okay, so," "nope."
- **Interrupt and overlap.** People cut each other off (`—`), trail off (`…`), talk over each other.
- **React before answering.** "Huh?" "Wait." "Oh no." People rarely answer the question they were asked straight away.
- **Let jokes come from character.** Wren is funny because she's prickly, Flick because he's dramatic, Mae because she's deadpan, Lio because he panics.
- **Subtext over speeches.** Characters dodge, change the subject, make a joke instead of saying the feeling. The player gets it.
- **Callbacks and running gags** (see below). A joke that comes back three times is funnier the third time.
- **Short exchanges.** Ping-pong beats monologues. If one character talks for more than 3 bubbles in a row, break it up with a reaction.

**Don't**
- No fortune-cookie lines ("Scared people are careful. Careful people come home."). **Max one sincere, quotable line per scene**, and it should land because everything around it is casual.
- No characters explaining their own feelings in full sentences ("I feel sad because…").
- No exposition two characters already both know ("As you know, our town has a statue…").
- No formal words in casual mouths: kids say "weird," not "peculiar."
- Don't let everyone be witty. Someone has to be the straight man in each scene.

### Running gags

| Gag | Who | Example |
|---|---|---|
| "The lantern is a box" | Flick, to anyone new | "I talk. The lantern's a *box*. Why does nobody get this?" |
| "Legendary" | Flick, about himself | "The *legendary* flame, thanks." |
| Lio's cooking is "rustic" | Lio, Mae, Wren | Burnt = "rustic." Very burnt = "extra rustic." |
| Wren never says thank you | Wren | "Th— …I'm not saying it." |
| Tripping on the scarf | Lio | Happens at the worst possible moment. |
| "Weather" | Mayor Hollis | Any sign of doom is "weather." |
| Flick's nicknames | Flick | Hollis = "Necklace," Rusk = "Mustache," Wren = "Angry," Bramble = "Rock," Thorga = "Shield." |
| Biscuit the dog | Biscuit | Turns up somewhere unexpected every arc. |

## Companions in the story vs. the system

Companions travel with Lio in the story as soon as they join the scene. Their **passive bonus** activates separately, when that race reaches **Friendly (40 Trust)**. See [`../systems/races-gear-trust.md`](../systems/races-gear-trust.md).

## Voice guide

| Character | Voice | Sample |
|---|---|---|
| **Lio** | Earnest, a bit of a rambler when nervous, says "okay okay okay" when panicking. Kind to a fault. Gets braver every arc. | "Okay. Okay okay okay. Is it supposed to be on fire?" |
| **Flick** | Motor-mouth, dramatic, calls himself legendary, gives everyone nicknames. Goes very quiet when hurt. | "I'm not bored. I'm *very* bored. I'm legendarily bored." |
| **Wren** | Short sentences, eye-rolls, sarcastic, competitive. Soft underneath and furious when anyone notices. | "I had it handled." *(She did not have it handled.)* |
| **Grandma Mae** | Deadpan. Never raises her voice. Lands the best jokes and the hardest truths in the same tone. | "Dear, the cake is on fire." |
| **Mayor Hollis** | Pompous, proud of Aldric, slowly softens. | "This town has one hero, and he's bronze." |
| **Sage Bramble** | Very slow, very dry. Long pauses (`……`). Wise in a sideways way. | "……You're shorter than he was." |
| **Coralie** | Dramatic, curious, delighted by everything on land. | "Is that a CART? Do the round things just *go around*?" |
| **Thorga** | Blunt, few words, dry humor, fiercely fair. | "Everyone knows. Nobody saw." |
| **Kara** | Gruff, talks in forge metaphors. | "Steel's only as strong as the fire that agrees to share the anvil." |
| **Ithiel** | Formal, gentle, heavy with lifelong regret. | "Elves outlive many things. Not regret." |
| **Aldric** (memories) | Warm, confident, stubborn. Carries everything himself. | "Then I'll do it myself." |
| **The Hollow Keeper** | Few words. Archaic, weary. Old habits of care leak through. | "Your stance is wrong. Left foot forward." |
| **The Unwritten Book** | Never speaks; writes. Polite, patient, reasonable. That's what makes it scary. | *Hello, Lio.* |

## Character depth: want, need, secret

Every main character carries these into every scene. Conflict between what they **want** and what they **need** drives the dialogue.

| Character | Wants | Needs | Secret / wound | Arc in one line |
|---|---|---|---|---|
| **Lio** | To prove he's worthy of the family name | To accept he doesn't have to be Aldric, and to let others help | Afraid everyone will be disappointed when they see the real him | From "the statue's great-grandkid" to their own kind of Keeper |
| **Flick** | To protect Aldric's memory | To tell the truth and forgive himself | Watched Aldric make the deal and said nothing; went dormant when Aldric died | From hiding behind jokes to being honest |
| **Wren** | To be chosen, to matter | To see she matters without a lantern picking her | Sends all her guard pay home to Briarfield; scared she's not enough to protect Pip | From rival to the friend who carries Lio home |
| **Grandma Mae** | To keep Lio safe | To let him go, and to talk about her father honestly | Always knew something was wrong with her father's "cold hands", never asked | From keeping quiet to telling the truth (Arc 6) |
| **Mayor Hollis** | To keep Wickhaven "as it always was" | To admit the legend was incomplete | His grandfather was the Wickhaven mayor who shut the gates during the last Long Night | From gatekeeper to the man who opens every gate |
| **Sage Bramble** | Peace and quiet | To stop avoiding the past | Let Aldric leave Mossback angry and never went after him | From silent mentor to the one who says it out loud |
| **Coralie** | Adventure, the surface, everything | To be taken seriously | Feels useless at court; her mother calls her "the spare" | From tourist to diplomat |
| **Thorga** | Justice for her people | To let people earn forgiveness | Her grandfather was the frozen runner; she grew up on his story | From guarding the door to opening it |
| **Kara** | Perfect work | To admit she's lonely | Made Aldric's sword too heavy because he asked, and always regretted it | From grudges to partnerships |
| **Ithiel** | To be forgiven | To forgive himself and act | Said no at the Council; has rewritten that moment in his head every night for seventy years | From regret to lighting the Star Beacon |

## Recurring motifs

- **The red scarf.** Elise's scarf, given to Lio by Grandma Mae on his 16th birthday (Ch 1). It's what he keeps tripping over. Wren teases him about it; in the epilogue, Mae wraps it around the statue's cold bronze hands.

- **"Left foot forward."** — Aldric's advice to children. The Hollow Keeper says it to Lio (Arc 4); Grandma Mae recognises it (Arc 5); Aldric says it in his own memory (Arc 6); Lio says it to Pip in the epilogue.
- **"No one offered."** — Aldric's companion slots are locked in Memory mode (Arc 6). Lio's lock the same way when he goes alone (Arc 7: *"You didn't ask."*). He unlocks them by asking each companion for help (Arc 8). The story never touches gear. After the ending, Aldric's note changes to *"Everyone offered."*
- **The empty portrait slot** — in Ch 21 Flick's slot is empty, no banter plays and cleared stages stay dark. Silence is the point.
- **The village gate** — shut (Ch 1) → a crack → wider each arc → almost open at the Festival (Ch 15) → gone (Ch 23).
- **The statue** — pigeon on its head (Arc 1) → face in shadow (Ch 15) → cracked (Arc 7) → repaired with a gold seam, new inscription *"One Keeper among many,"* red scarf on its hands (epilogue).
- **Lights coming on** — each stage starts dark and brightens; in Arc 8 the whole map lights up at once.
