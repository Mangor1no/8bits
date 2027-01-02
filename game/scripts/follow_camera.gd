class_name FollowCamera
extends Camera2D
## It goes with Lio and does nothing else. In the middle of the picture he moves about without it stirring (a dead zone); at the edge of that it goes along with him, and it comes to rest just after him,
## the way he went. It never moves against him and never by itself: "After moving the character in game, the scene got pulled back which causing the player nausia" (the user, 2027-01-02). It had run up to
## 32 px ahead of him and slid back whenever he stopped, and lantern posts drew it to them as he passed.
## Clamped to the level, centred on any axis where the level is smaller than the view; drawn at whole pixels plus the shake. Its pixels and his fall together (`_apply`): walking, he stands still in the
## picture and the land goes by; rounded each for itself, he had trembled by a pixel.

const DEAD := Vector2(22, 18)                          # px: so far from the middle he walks before it goes along
const RATE := 12.0                                     # a second: so fast it closes up. Walking it is some 8 px behind, and a fifth of a second after him it stands

var target: Node2D
var bounds := Rect2()
var goal := Vector2.ZERO
var pos := Vector2.ZERO
var _drawn := Vector2.ZERO                             # where it is drawn, in whole px
var _was := Vector2.ZERO                               # `pos` in the level, a frame ago
var _his := Vector2.ZERO                               # and his pixel then


func _ready() -> void:
	Game.camera = self
	process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	if target:
		jump(target.global_position)
	else:
		_apply(true)
	make_current()


func jump(to: Vector2) -> void:
	## It is there at once (a new level, a journey by lantern).
	goal = to
	pos = to
	_apply(true)


func _physics_process(dt: float) -> void:
	if target and is_instance_valid(target):
		var d := target.global_position - goal
		goal.x += signf(d.x) * maxf(0.0, absf(d.x) - DEAD.x)
		goal.y += signf(d.y) * maxf(0.0, absf(d.y) - DEAD.y)
	pos += (goal - pos) * (1.0 - exp(-RATE * dt))
	_apply()


func _in_level() -> Vector2:
	var view := get_viewport_rect().size
	var p := pos
	for axis in 2:
		var lo := bounds.position[axis] + view[axis] / 2.0
		var hi := bounds.end[axis] - view[axis] / 2.0
		p[axis] = (bounds.position[axis] + bounds.end[axis]) / 2.0 if lo > hi else clampf(p[axis], lo, hi)
	return p


func _apply(at_once := false) -> void:
	var p := _in_level()
	var his := target.global_position.round() if target and is_instance_valid(target) else p.round()
	for axis in 2:
		var way := p[axis] - _was[axis]
		var to := roundf(p[axis])
		if not at_once:
			if absf(way) < 0.02:                       # it lies still
				to = _drawn[axis] if absf(_drawn[axis] - p[axis]) <= 0.75 else to
			else:                                      # it goes along: by as many px as he does, if that is where it is
				var along := _drawn[axis] + his[axis] - _his[axis]
				if absf(along - p[axis]) <= 1.0:
					to = along
				if (to - _drawn[axis]) * way < 0.0:    # never a step back
					to = _drawn[axis]
		_drawn[axis] = to
	_was = p
	_his = his
	global_position = _drawn + Game.shake_offset()
