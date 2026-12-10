class_name Boss
extends Actor
## A boss from art/sprites/enemies/bosses.json, fought in the temple arena. Its moves come from its sheet: a
## boss that can walk or run closes in and strikes in front of itself; one that can't strikes where Lio
## stands; howls, weeps and songs hit all round it. Every strike is telegraphed by a ground marker that
## fills in hard steps (combat-hit-feel: readable, then heavy). Bosses with phase sheets (the Keeper at
## chapter 21, the Hollow Keeper) change form at their HP thresholds. They die by their baked dissolve.

signal hp_changed

const SPECIAL := ["howl", "weep", "sing"]
const NOT_ATTACKS := ["idle", "walk", "run", "cleansed", "dissolve", "knockdown"]
const WINDUP_MS := 650

var id := "gloomhound"
var info: Dictionary
var title := ""
var chapter := 1
var cell := 64
var base_sheet: Texture2D
var suffixes := [""]
var phase := 0
var state := "rest"
var state_at := 0
var attack_i := 0
var attack := ""
var marker: Marker
var damage := 10
var speed := 30.0
var reach := 24.0
var safe_until := 0


func _ready() -> void:
	add_to_group("foe")
	add_to_group("boss")
	info = Game.data("enemies/bosses.json")[id]
	title = info["name"]
	chapter = int(info["chapter"])
	cell = int(info["cell"])
	max_hp = 240 + chapter * 40
	hp = max_hp
	damage = 10 + chapter / 2
	base_sheet = Game.tex(info["sheet"])
	make_sprite(base_sheet, Vector2i(cell, cell), Vector2i(int(info["anchor"][0]), int(info["anchor"][1])),
		Vector2i(maxi(15, int(info.get("shadowW", 14)) * 2 + 1), 7))
	var anims: Dictionary = info["anims"]
	if anims.has("idle2"):
		suffixes = ["", "2", "3"]
	elif anims.has("idleX"):
		suffixes = ["", "X"]
	speed = 34.0 if _name("walk") != "" or _name("run") != "" else 0.0
	reach = maxf(24.0, cell * 0.24)
	var shape := CollisionShape2D.new()
	var r := RectangleShape2D.new()
	r.size = Vector2(clampi(cell / 4, 12, 40), 8)
	shape.shape = r
	shape.position = Vector2(0, -4)
	add_child(shape)
	marker = Marker.new()
	marker.visible = false
	marker.z_index = -1
	get_parent().add_child.call_deferred(marker)
	dir = 2
	_rest(800)


func _name(base: String) -> String:
	## The anim for this phase: walk -> walk2 / walkX in later phases, when the sheet has them.
	var n: String = base + suffixes[phase]
	if info["anims"].has(n):
		return n
	return base if info["anims"].has(base) and suffixes[phase] == "" else ""


func _attacks() -> Array:
	var out := []
	for k in info["anims"]:
		var root: String = k.rstrip("23X") if suffixes.size() > 1 else k
		if root in NOT_ATTACKS or (suffixes.size() > 1 and k != root + suffixes[phase]):
			continue
		out.append(k)
	return out


func _rest(ms: int) -> void:
	state = "rest"
	state_at = Game.now() + ms
	play(_name("idle") if _name("idle") != "" else "idle")


func _physics_process(_dt: float) -> void:
	if frozen():
		return
	update_hit_reactions()
	var t := Game.now()
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if dead:
		var a: Array = info["anims"][anim]
		if anim_time() > int(a[1]) * int(a[2]) + 200:
			died.emit()
			queue_free()
			return
		_frame(false)
		return
	if hero == null or hero.dead:
		velocity = Vector2.ZERO
		_frame(true)
		return
	var to := hero.global_position - global_position
	match state:
		"rest":
			velocity = Vector2.ZERO
			if t >= state_at:
				var mv := _name("run") if _name("run") != "" else _name("walk")
				if speed > 0.0 and to.length() > reach and mv != "":
					state = "move"
					play(mv)
				else:
					_windup(hero)
		"move":
			dir = dir8(to)
			velocity = to.normalized() * speed
			if to.length() <= reach:
				_windup(hero)
		"windup":
			velocity = Vector2.ZERO
			marker.progress = clampf(float(t - state_at) / WINDUP_MS, 0.0, 1.0)
			if t - state_at >= WINDUP_MS:
				state = "strike"
				state_at = t
				anim = ""
				play(attack)
		"strike":
			velocity = Vector2.ZERO
			var a: Array = info["anims"][attack]
			var frames := int(a[1])
			if marker.visible and anim_time() >= (frames / 2) * int(a[2]):
				marker.flash_at = t
				var p := marker.position
				var d := (hero.global_position - p) / Vector2(marker.radius, marker.radius * 0.62)
				if d.length() <= 1.0:
					hero.take_hit(damage, p, {"flash_frames": 2, "knockback_px": 10, "hitstop_ms": 80, "shake_px": 3, "shake_ms": 200}, 0)
				marker.visible = false
			if anim_time() >= frames * int(a[2]):
				_rest(1000 - mini(500, chapter * 15))
	move_and_slide()
	_frame(state == "rest" or state == "move")


func _windup(hero: Hero) -> void:
	var list := _attacks()
	if list.is_empty():
		_rest(800)
		return
	attack = list[attack_i % list.size()]
	attack_i += 1
	var to := hero.global_position - global_position
	dir = dir8(to)
	var root := attack.rstrip("23X")
	if root in SPECIAL:
		marker.position = global_position
		marker.radius = maxf(34.0, cell * 0.32)
	elif speed > 0.0:
		marker.position = global_position + Vector2.from_angle(dir * PI / 4.0) * reach * 0.8
		marker.radius = maxf(20.0, cell * 0.2)
	else:
		marker.position = hero.global_position
		marker.radius = 22.0
	marker.position = marker.position.round()
	marker.progress = 0.0
	marker.visible = true
	state = "windup"
	state_at = Game.now()
	anim = ""
	play(attack)
	anim_from = Game.now() + 100000                    # hold the first frame through the telegraph


func _frame(loop: bool) -> void:
	var a: Array = info["anims"][anim]
	var tex: Texture2D = Game.tex(a[3]) if a.size() > 3 else base_sheet
	if sprite.texture != tex:
		sprite.texture = tex
		sprite.hframes = tex.get_width() / cell
		sprite.vframes = tex.get_height() / cell
	var f := maxi(0, anim_time()) / int(a[2])
	f = f % int(a[1]) if loop else mini(f, int(a[1]) - 1)
	var rows_per: int = info["dirs"].size()
	set_frame(int(a[0]) + (dir if rows_per > 1 else 0), f)


func take_hit(dmg: int, from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
	if dead or Game.now() < safe_until:
		return
	var t2 := tier.duplicate()
	t2["knockback_px"] = 0                             # bosses don't get pushed around
	super(dmg, from, t2, 0)
	hp_changed.emit()
	var next_phase := int(floor((1.0 - float(hp) / max_hp) * suffixes.size()))
	if not dead and next_phase > phase and next_phase < suffixes.size():
		phase = next_phase
		safe_until = Game.now() + 700
		Game.shake(4, 300)
		marker.visible = false
		_rest(700)


func on_death() -> void:
	marker.visible = false
	anim = ""
	play("dissolve" if info["anims"].has("dissolve") else _name("idle"))
	if shadow:
		shadow.visible = false


class Marker extends Node2D:
	## The telegraph on the ground: a red ring that fills inward in 4 hard steps, white for a frame as it lands.
	var radius := 20.0
	var progress := 0.0
	var flash_at := -10000

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var ry := radius * 0.62
		var fill := ceilf(progress * 4.0) / 4.0
		var c := Color8(0xFF, 0xF6, 0xDC) if Game.now() - flash_at < 60 else Color8(0xE0, 0x50, 0x3A)
		for y in range(-int(ry), int(ry) + 1):
			for x in range(-int(radius), int(radius) + 1):
				var d := Vector2(x / radius, y / ry).length()
				if d > 1.0:
					continue
				if d > 0.86:
					draw_rect(Rect2(x, y, 1, 1), c)
				elif d > 1.0 - fill * 0.86 and (x + y) % 2 == 0:
					draw_rect(Rect2(x, y, 1, 1), Color(c, 1.0))
