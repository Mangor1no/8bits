class_name Stage
## The ground of an arena, which lies on its side as the screen does, and is as wide as the screen: Lio can walk to both edges, and nothing
## stands there (art/src/lib/wide.py). Its middle is at x = 120.

const LEFT := -200
const RIGHT := 440
const MIDDLE := 120
const FOOT := 304
const BROAD := RIGHT - LEFT                            # px
const WIDE := Rect2(LEFT, 0, BROAD, FOOT)
const PICTURE := Vector2(-280, -48)                    # the upper left corner of an arena's picture, 800 x 400 px
const SEEN := Rect2(-380, -148, 1000, 600)             # more than the widest screen shows of it
const UPRIGHT := Rect2(0, 0, 240, FOOT)                # the fights still laid out for a narrow one: the wide one's middle part
const NARROW := [
	"herald", "hollow-vanguard", "shadow-lio"]


static func of(boss: String) -> Rect2:
	return UPRIGHT if boss in NARROW else WIDE


static func wide(x: float) -> float:
	## Places that were laid out for a ground of 400 px, spread over this one.
	return MIDDLE + (x - MIDDLE) * BROAD / 400.0
