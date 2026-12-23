class_name Thornmother
extends Boss
## The Thornmother, rooted where she stands (docs/characters/villains-and-bosses.md). Any boss's sheet gives it its strikes; here
## each one is used where it is drawn to land:
## Lash: he is within reach of her whip.
## Slam: he is further off. She strikes her own roots, and thorns burst out of the ground where he stood.
## Weep: every third time, all round her.

const WHIP := Vector2(59, 31)                          # px: how far off it reaches him, across the screen and up or down it
const TEARS := 52.0                                    # px: how far they fly, all round her
const STOUT := Vector2(12, 5)                          # she is met anywhere on her trunk, not only at its middle
const BURST := "enemies/thornmother-burst.png"
const BURST_FEET := Vector2(30, 39)
const BURST_FRAMES := 6
const BURST_MS := 83.0


func _ready() -> void:
	super()
	pages.append(Game.tex(BURST))


func nearest(from: Vector2) -> Vector2:
	return global_position + ((from - global_position) / STOUT).limit_length() * STOUT


func _windup(hero: Hero) -> void:
	attack_i += 1
	var close := ((hero.global_position - global_position) / WHIP).length() <= 1.0
	_begin("weep" if attack_i % 3 == 0 else "lash" if close else "slam", hero)


func _begin(strike: String, hero: Hero) -> void:
	super(strike, hero)
	if strike == "weep":
		marker.mark(global_position, TEARS)


func _land(hero: Hero, dmg: int) -> void:
	super(hero, dmg)
	if attack != "slam":
		return
	Game.shake(3, 200)
	var s := FX.OneShot.new()
	s.texture = Game.tex(BURST)
	s.hframes = BURST_FRAMES
	s.ms = BURST_MS
	s.centered = false
	s.offset = -BURST_FEET
	s.position = marker.position
	get_parent().add_child(s)
