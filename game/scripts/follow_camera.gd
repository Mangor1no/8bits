class_name FollowCamera
extends Camera2D
## Dead-zone follow with frame-rate-independent easing, clamped to the level, centred on any axis where
## the level is smaller than the view; drawn at whole pixels plus the shake (camera-and-screen skill).
## Look-ahead: up to 32 px the way he moves (rate 3.4). Points of interest (lantern posts, a boss) pull it
## by 0.6 x smoothstep from 0 at 60 px to 1 at 24 px (rate 3.5).

var target: Node2D
var bounds := Rect2()
var dead_zone := Vector2(22, 18)
var rate := 8.0
var goal := Vector2.ZERO
var pos := Vector2.ZERO
var lead := Vector2.ZERO
var pull := Vector2.ZERO
var last := Vector2.ZERO
var pois: Array = []                                  # Vector2 or Node2D


func _ready() -> void:
	Game.camera = self
	process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	if target:
		pos = target.global_position
		goal = pos
		last = pos
	_apply()
	make_current()


func _physics_process(dt: float) -> void:
	if target and is_instance_valid(target):
		var tp := target.global_position
		var d := tp - goal
		goal.x += signf(d.x) * maxf(0.0, absf(d.x) - dead_zone.x)
		goal.y += signf(d.y) * maxf(0.0, absf(d.y) - dead_zone.y)
		var moved := tp - last
		last = tp
		var want := moved.normalized() * 32.0 if moved.length() > 0.2 else Vector2.ZERO
		lead += (want - lead) * (1.0 - exp(-3.4 * dt))
		var p_goal := Vector2.ZERO
		for poi in pois:
			if typeof(poi) == TYPE_OBJECT and not is_instance_valid(poi):
				continue
			var at: Vector2 = poi.global_position if poi is Node2D else poi
			var dist := at.distance_to(tp)
			var u := clampf((60.0 - dist) / (60.0 - 24.0), 0.0, 1.0)
			p_goal += 0.6 * u * u * (3.0 - 2.0 * u) * (at - tp)
		pull += (p_goal - pull) * (1.0 - exp(-3.5 * dt))
	pos += (goal + lead + pull - pos) * (1.0 - exp(-rate * dt))
	_apply()


func _apply() -> void:
	var view := get_viewport_rect().size
	var p := pos
	for axis in 2:
		var lo := bounds.position[axis] + view[axis] / 2.0
		var hi := bounds.end[axis] - view[axis] / 2.0
		p[axis] = (bounds.position[axis] + bounds.end[axis]) / 2.0 if lo > hi else clampf(p[axis], lo, hi)
	global_position = p.round() + Game.shake_offset()
