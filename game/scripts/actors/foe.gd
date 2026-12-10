class_name Foe
extends Actor
## A shadow from art/sprites/enemies/shadows.json: chases the hero, winds up and strikes, reels when hit,
## and plays its death (it falls and comes apart into smoke) before it goes.

const STATS := {
	"gloom-wolf": {"hp": 40, "speed": 46.0, "damage": 8, "reach": 20.0, "cooldown": 1100},
	"hollow-knight": {"hp": 60, "speed": 32.0, "damage": 12, "reach": 22.0, "cooldown": 1400},
}

var kind := "gloom-wolf"
var info: Dictionary
var stats: Dictionary
var next_attack := 0
var striking := false
var struck := false


func _ready() -> void:
	add_to_group("foe")
	info = Game.data("enemies/shadows.json")[kind]
	stats = STATS.get(kind, STATS["gloom-wolf"])
	max_hp = stats["hp"]
	hp = max_hp
	var cell := int(info["cell"])
	make_sprite(Game.tex(info["sheet"]), Vector2i(cell, cell), Vector2i(int(info["anchor"][0]), int(info["anchor"][1])), Vector2i(17, 5))
	var shape := CollisionShape2D.new()
	var r := RectangleShape2D.new()
	r.size = Vector2(12, 6)
	shape.shape = r
	shape.position = Vector2(0, -3)
	add_child(shape)
	dir = 2
	next_attack = Game.now() + 800
	play("idle")


func _move_anim() -> String:
	return "run" if info["anims"].has("run") else "walk"


func _physics_process(_dt: float) -> void:
	if frozen():
		return
	update_hit_reactions()
	var t := Game.now()
	var a: Array = info["anims"][anim]
	if dead:
		if anim_time() > int(a[1]) * int(a[2]) + 200:
			died.emit()
			queue_free()
		_frame(a, false)
		return
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if anim == "hurt" and t >= stun_until:
		play("idle")
	if anim == "hurt" or hero == null or hero.dead:
		velocity = Vector2.ZERO
	elif striking:
		velocity = Vector2.ZERO
		var hit_at := int(a[1]) / 2
		if not struck and anim_time() / int(a[2]) >= hit_at:
			struck = true
			var to := hero.global_position - global_position
			if to.length() <= stats["reach"] + 4 and absf(Vector2.from_angle(dir * PI / 4.0).angle_to(to)) < deg_to_rad(70):
				hero.take_hit(stats["damage"], global_position, {"flash_frames": 2, "knockback_px": 6, "hitstop_ms": 60, "shake_px": 2, "shake_ms": 120}, 0)
		if anim_time() >= int(a[1]) * int(a[2]):
			striking = false
			next_attack = t + int(stats["cooldown"])
			play("idle")
	else:
		var to := hero.global_position - global_position
		dir = dir8(to)
		if to.length() <= stats["reach"] and t >= next_attack:
			striking = true
			struck = false
			anim = ""
			play("attack")
			velocity = Vector2.ZERO
		elif to.length() > stats["reach"] - 4:
			velocity = to.normalized() * float(stats["speed"])
			play(_move_anim())
		else:
			velocity = Vector2.ZERO
			play("idle")
	move_and_slide()
	_frame(info["anims"][anim], anim == "idle" or anim == _move_anim())


func _frame(a: Array, loop: bool) -> void:
	var f := anim_time() / int(a[2])
	f = f % int(a[1]) if loop else mini(f, int(a[1]) - 1)
	set_frame(int(a[0]) + dir, f)


func on_hit() -> void:
	striking = false
	anim = ""
	play("hurt")


func on_death() -> void:
	anim = ""
	play("death")
	if shadow:
		shadow.visible = false
