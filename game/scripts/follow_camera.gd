class_name FollowCamera
extends Camera2D
## Dead-zone follow with frame-rate-independent easing, clamped to the level, centred on any axis where
## the level is smaller than the view; drawn at whole pixels plus the shake (camera-and-screen skill).

var target: Node2D
var bounds := Rect2()
var dead_zone := Vector2(22, 18)
var rate := 8.0
var goal := Vector2.ZERO
var pos := Vector2.ZERO


func _ready() -> void:
	Game.camera = self
	process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	if target:
		pos = target.global_position
		goal = pos
	_apply()
	make_current()


func _physics_process(dt: float) -> void:
	if target and is_instance_valid(target):
		var d := target.global_position - goal
		goal.x += signf(d.x) * maxf(0.0, absf(d.x) - dead_zone.x)
		goal.y += signf(d.y) * maxf(0.0, absf(d.y) - dead_zone.y)
	pos += (goal - pos) * (1.0 - exp(-rate * dt))
	_apply()


func _apply() -> void:
	var view := get_viewport_rect().size
	var p := pos
	for axis in 2:
		var lo := bounds.position[axis] + view[axis] / 2.0
		var hi := bounds.end[axis] - view[axis] / 2.0
		p[axis] = (bounds.position[axis] + bounds.end[axis]) / 2.0 if lo > hi else clampf(p[axis], lo, hi)
	global_position = p.round() + Game.shake_offset()
