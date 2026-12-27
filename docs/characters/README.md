# Characters — Art Direction & Index

> Status: draft v0.1. Story context lives in [`../story-bible.md`](../story-bible.md) and [`../script/`](../script/README.md).

## Files

| File | Who |
|---|---|
| [`main-cast.md`](main-cast.md) | Lio, Flick, Grandma Mae, Aldric (and his statue) |
| [`companions.md`](companions.md) | Wren, Sage Bramble, Coralie, Thorga, Kara, Ithiel |
| [`supporting-cast.md`](supporting-cast.md) | Townsfolk, race leaders, memory characters |
| [`villains-and-bosses.md`](villains-and-bosses.md) | The Hollow Keeper, the Unwritten Book, shadows, all 27 bosses |

---

## 1. Style pillars

**Grounded medieval high fantasy, in pixel art.** The world should feel old, lived-in and handmade, like a tale told around a fire, not a toy box.

| Pillar | Means | Avoid |
|---|---|---|
| **Real materials** | Wool, linen, leather, iron, timber, stone, fur, rope. Clothes are patched, armor is dented, cloaks are muddy at the hem. | Shiny anime armor, spotless costumes, modern cuts, neon. |
| **Soft, warm color** | Soft, friendly, fairly saturated colors with 2–3 tones per material. The brightest, warmest pixels are still saved for **light**: lanterns, Beacons, magic. | Muddy browns everywhere; neon; pure black or pure white fills. |
| **Light is the story** | Characters are lit by the lantern. Shadows are violet-black. Stages start dark and brighten. | Flat, evenly lit scenes. |
| **Readable at small size** | Strong, simple silhouettes; one signature shape per character (Lio's scarf, Thorga's shield, Bramble's shell). | Busy details that turn to noise at 32 px. |
| **Cozy chibi proportions** | Big heads: on a 24 × 32 human the head is **15 rows**, the body 10, legs and shoes 7 (about **1 : 2**). Big low eyes, blush, no nose or mouth in the idle pose. | Realistic proportions; tiny heads; faces with too many features to read. |
| **Every race looks like its home** | Materials and colors come from where they live (see §3). | Races that differ only by ear shape or skin color. |

**Pixel style (locked with the hero sprite, [`art/previews/hero/style-options.png`](../../art/previews/hero/style-options.png)):** front-facing cozy chibi in the style of farm-life pixel RPGs. One near-black plum outline `#2B2230` around everything **and** on inside lines (arm against body, between the legs, the jerkin edge). Eyes are 3 × 2 px with a lash row above, a white catch-light on the outer side and the iris color below. Brows 2 rows above the lashes. Hair is big and drawn in clumps with light strands. Arms hang a little out from the body (an A-shape) and the feet stand apart.

**The 24 × 32 human skeleton** (every human-size sprite starts from this):

| Rows | Part |
|---|---|
| 0–14 | Head: hair top to chin. Brows row 8, lashes row 10, eyes rows 11–12. |
| 15–17 | Neck, collar or scarf |
| 18–24 | Body. Arms split from the body on row 19, widest on rows 21–22, hands on row 23. |
| 25 | Hips |
| 26–28 | Legs (2 px wide, 2 px apart) |
| 29–31 | Shoes |

**Reference tone:** classic high-fantasy films and illustrated folk tales: weathered travelers, stone halls, firelit taverns, misty forests. Take the *mood* and *material honesty*, not specific character designs.

---

## 2. Sprite and portrait specs

| Asset | Size (px) | Notes |
|---|---|---|
| **Game canvas** | 640 × 360 (landscape, 16:9) | Scaled by whole numbers (×2 to 720p, ×3 to 1080p, ×4 to 1440p, ×6 to 4K). The picture is 16:9 on every screen: on one of another shape the rest stays dark, and it shows 540 × 304 to 640 × 360, so that it is as big as whole pixels allow and never wider than an arena. An arena's ground is 640 × 304: it goes on to both edges of the screen. |
| **Human-size battle sprite** | 24 × 32 | Lio, Wren, most humans and elves (elves 24 × 36, taller and thinner). |
| **Dwarf sprite** | 22 × 26 | Wider than tall. |
| **Orc sprite** | 28 × 36 | Broad shoulders, big hands. |
| **Beastkin sprite** | 24 × 32 (fox) to 32 × 36 (bear) | Bramble is a special case: 48 × 40. |
| **Merfolk sprite** | 24 × 32 on land | Sal's barrel chair is 28 × 32. |
| **Flick** | 10 × 12 (normal), 6 × 8 (small), 16 × 18 (blazing) | Floats at Lio's shoulder; always has a soft glow. |
| **Normal enemy** | 16–32 px | |
| **Boss** | 48–96 px | Final bosses up to 96 × 96. |
| **Dialogue portrait** | 64 × 64 bust | 6 expressions minimum: neutral, happy, sad, angry, surprised, + one signature (see each sheet). |
| **Comic panel** | 360 × 240 | Same palette, more detail allowed. |
| **Overworld sprite** | 16 × 24 (dwarves 16 × 20, orcs 20 × 26, Bramble 28 × 24, Flick 8 × 8) | Top-down 3/4 view, **4 directions**. Walk 4 frames per direction, idle 2, talk 2. Every named character needs one. |
| **Overworld tiles** | 16 × 16 | One tileset per region. Camera is 2× zoom: ~11 × 17 tiles visible. |

**Animation set (per direction, from the reference character sheets)**

| Animation | Frames |
|---|---|
| Idle (breathing) | 10 |
| Run (no walk: the hero always runs) | 8 |
| Attack | 8 |
| Run attack | 8 |
| Hurt (ends in a red flash) | 5 |
| Death (red flash, then lying) | 7 |
| Skill / cast | 4–8 (still to draw) |
| Signature idle gag | 6–10 (e.g. Lio's scarf blowing into his face, Bramble's slow blink) |

**Sprite sheet format.** Characters are **top-down RPG chibis in 4 directions**. Every action gets four rows (**down, left, right, up**; left may be right mirrored), frames left to right, transparent background, with a soft ground shadow. Human-size characters use **64 × 56 frames** so swords, slash arcs and effects fit; the ground under the character, **(32, 46)**, is the anchor shared by every layer under or over it (aura circles, hit effects). Hurt and death flash the whole sprite red; sword swings are a thin circular arc plus a gold crescent behind the blade. The hero's sheets are the first ([`art/sprites/hero/`](../../art/sprites/hero/)).

**Rules**
- 1-pixel outline in plum-black `#2B2230` (never pure black), on the silhouette and on inside lines.
- Light source from the **lantern** (front-left of Lio) in battle; top-left in portraits.
- Dithering only for texture (wool, stone, fur), never for gradients on faces.
- Max **32 colors per character sprite**, including outline, shading and the lantern.

---

## 3. Race design language

Each race has a material, a shape and an **accent color that matches its Beacon**. When races unite, their accent colors appear together (on Lio's Keeper coat, on the Concord Set gear, on the final map).

| Race | Beacon color | Shape language | Materials | Look |
|---|---|---|---|---|
| **Humans** | Gold `#E8B04B` | Upright rectangles, practical layers | Wool, linen, leather, chainmail, timber | Farm folk and town guards. Patched, practical, a little shabby. |
| **Beastkin** | Hearth orange `#E07A3A` | Round, soft, low | Woven grass, hide, bone and wood beads, felt | Animal-headed folk (wolf, fox, bear, tortoise). Tribal patterns, braided fur, warm and earthy. |
| **Merfolk** | Sea teal `#3FA7A0` | Flowing curves, fins | Kelp cloth, shell, coral, pearl, net | Fish tails in water; young merfolk can shift to legs on land for a few hours if kept damp. Older merfolk use wheeled water barrels. |
| **Orcs** | Ice blue `#7FC8E8` | Broad triangles, heavy bases | Fur, frost-iron (blue-sheened steel), carved bone, thick leather | Grey-green skin, small tusks. Dignified, weathered mountain folk, **not** brutish. Carved cairn and snowflake motifs. |
| **Dwarves** | Ember red `#D4502E` | Wide squares, low center | Riveted plate, brass, leather aprons, soot | Short and wide. Beards on men and women, braided with brass rings. Forge soot on forearms. |
| **Elves** | Silver `#C9D3DC` | Tall, thin verticals | Living wood, fine grey wool, silver thread, leaves | Tall, slender, long pale or silver hair. Muted greys and moss greens; restrained, ancient. |
| **Shadows** | Violet-black `#2A1F3D` + ember eyes `#FF8A3D` | Smoky, ragged edges | Smoke, ink | The silhouette of what they consumed, wrapped in drifting violet smoke. |

---

## 4. Master palette (starter)

A shared palette keeps everything consistent. Character palettes in each sheet pick from these families.

| Family | Shades |
|---|---|
| Earth browns | `#2B1D14` `#4A3222` `#6E4C30` `#9A7048` `#C49A6C` |
| Moss greens | `#1F2A1C` `#344A2B` `#557043` `#86A06A` |
| Stone greys | `#22252B` `#3B4049` `#5E6673` `#8C95A3` `#C2C8D1` |
| Wool blues | `#1E2A3D` `#2F4566` `#4B6A94` |
| Skin tones | `#5A3A2A` `#8A5A3C` `#C08860` `#E2B48C` `#F3D2B0` |
| Orc skin | `#3E4A3A` `#5F6E57` `#8A9878` |
| Light (lantern) | `#FFF3C4` `#FFD66B` `#E8B04B` `#B8742A` |
| Shadow | `#120E1C` `#2A1F3D` `#4A3866` |
| Accent reds | `#5C1A1A` `#9C2A2A` `#D4502E` |

---

## 5. Cast index

| Character | Race | Role | First appears | Sheet |
|---|---|---|---|---|
| Lio | Human | Hero | Arc 1 | [main-cast](main-cast.md#lio) |
| Flick | Lumin (flame spirit) | Companion, mascot | Arc 1 | [main-cast](main-cast.md#flick) |
| Grandma Mae | Human | Family | Arc 1 | [main-cast](main-cast.md#grandma-mae) |
| Aldric / Hollow Keeper | Human | Legend / villain | Arc 1 (statue) | [main-cast](main-cast.md#aldric) |
| Wren | Human | Companion | Arc 1 | [companions](companions.md#wren) |
| Sage Bramble | Beastkin (tortoise) | Companion, mentor | Arc 2 | [companions](companions.md#sage-bramble) |
| Coralie | Merfolk | Companion | Arc 3 | [companions](companions.md#coralie) |
| Thorga | Orc | Companion | Arc 4 | [companions](companions.md#thorga) |
| Kara | Dwarf | Companion | Arc 4 | [companions](companions.md#kara) |
| Ithiel | Elf | Companion | Arc 3 (cameo) | [companions](companions.md#ithiel) |
| Supporting cast (20+) | All | — | Arcs 1–8 | [supporting-cast](supporting-cast.md) |
| Hollow Keeper, the Book, bosses | — | Antagonists | Arcs 1–9 | [villains-and-bosses](villains-and-bosses.md) |
