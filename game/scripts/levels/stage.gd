class_name Stage
## The ground of an arena, which lies on its side as the screen does. Its middle is at x = 120; round it stands what the arena's own
## painter put there (art/src/lib/wide.py), up to the edge of the widest view.

const LEFT := -80
const RIGHT := 320
const MIDDLE := 120
const FOOT := 304
const WIDE := Rect2(LEFT, 0, RIGHT - LEFT, FOOT)
const PICTURE := Vector2(-280, -48)                    # the upper left corner of an arena's picture, 800 x 400 px
const SEEN := Rect2(-380, -148, 1000, 600)             # more than the widest screen shows of it
const UPRIGHT := Rect2(0, 0, 240, FOOT)                # the fights still laid out for a narrow one: the wide one's middle part
const NARROW := ["siren", "bog-wyrm", "avalanche-troll", "ice-warden", "black-knight",
	"sandshade-scorpion", "cinder-golem", "magma-drake", "echo", "vanguard", "despair", "thornwall", "codex", "keeper-21", "lios-doubt",
	"colossus", "herald", "hollow-vanguard", "shadow-lio"]


static func of(boss: String) -> Rect2:
	return UPRIGHT if boss in NARROW else WIDE
