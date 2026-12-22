class_name Boss
extends Actor
## A boss from art/sprites/enemies/bosses.json, fought in the temple arena. Its moves come from its sheet: a
## boss that can walk or run closes in and strikes in front of itself; one that can't strikes where Lio
## stands; howls, weeps and songs hit all round it. Every strike is telegraphed by a ground marker that
## fills in hard steps (combat-hit-feel: readable, then heavy), while the boss plays "<strike>_windup" or, with
## no such drawings, holds the strike's first. Bosses with phase sheets (the Keeper at
## chapter 21, the Hollow Keeper) change form at their HP thresholds. They die by their baked dissolve.

signal hp_changed

const SPECIAL := ["howl", "weep", "sing"]
const NOT_ATTACKS := ["idle", "walk", "run", "cleansed", "dissolve", "knockdown"]
const WINDUP_MS := 650
const STALK := 34.0                                    # px/s: a walk's planted paws are drawn to hold the ground at this,
const GALLOP := 118.0                                  # and a run's at this, for a boss that has both
const FAR := [84.0, 50.0]                              # such a boss gallops from beyond the first, stalks from the second
const TURN_MS := 83                                    # its body turns one drawing at a time, at 12 a second

var id := "gloomhound"
var info: Dictionary
var title := ""
var chapter := 1
var cell := 64
var base_sheet: Texture2D
var pages: Array[Texture2D] = []                       # its other sheets, kept: loading one halts the fight for a moment
var suffixes := [""]
var phase := 0
var state := "rest"
var state_at := 0
var attack_i := 0
var attack := ""
var marker: Marker
var damage := 10
var speed := 30.0
var aim := 2                                           # the way it means to face: its strikes go there, its body (dir)
var turned_at := 0                                     # follows, turning
var reach := Vector2(24, 24)                           # how far ahead it strikes: across the screen, and up or down it
var length := 0.0                                      # half the body of a boss on four legs
var safe_until := 0
var box := Vector2.ZERO                                # its collision box
var footprints: Array = []                             # a four-legged boss's shadow, facing each way
var ghost := Sprite2D.new()                            # Lio's outline, clipped to this boss: it shows where he is hidden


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
	for a: Array in info["anims"].values():
		if a.size() > 3:
			pages.append(Game.tex(a[3]))
	make_sprite(base_sheet, Vector2i(cell, cell), Vector2i(int(info["anchor"][0]), int(info["anchor"][1])),
		Vector2i(maxi(15, int(info.get("shadowW", 14)) * 2 + 1), 7))
	reach = Vector2.ONE * maxf(24.0, cell * 0.24)
	if info.has("shadowL"):
		length = float(info["shadowL"])
		reach.x = length * 2.0                         # seen from the side its jaws come down far ahead of it
		footprints = range(8).map(func(d): return footprint(length, float(info["shadowW"]), d * PI / 4.0))
	ghost.centered = false
	ghost.material = ShaderMaterial.new()
	ghost.material.shader = preload("res://shaders/outline.gdshader")
	sprite.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	sprite.add_child(ghost)
	var anims: Dictionary = info["anims"]
	if anims.has("idle2"):
		suffixes = ["", "2", "3"]
	elif anims.has("idleX"):
		suffixes = ["", "X"]
	speed = STALK if _name("walk") != "" or _name("run") != "" else 0.0
	var shape := CollisionShape2D.new()
	var r := RectangleShape2D.new()
	box = Vector2(clampi(cell / 4, 12, 40), 8)
	r.size = box
	shape.shape = r
	shape.position = Vector2(0, -4)
	add_child(shape)
	marker = Marker.new()
	marker.visible = false
	marker.z_index = -1
	get_parent().add_child.call_deferred(marker)
	dir = 2
	_rest(800)
	_frame(true)                                       # facing him from the first: nothing moves until the screen has opened


func _process(_dt: float) -> void:
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	ghost.visible = hero != null and not dead and hero.global_position.y < global_position.y
	if ghost.visible:
		for k in ["texture", "hframes", "vframes", "frame", "offset"]:
			ghost.set(k, hero.sprite.get(k))
		ghost.global_position = hero.sprite.global_position


func nearest(from: Vector2) -> Vector2:
	## A long beast is met anywhere along its body, not only at its middle.
	var half := Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * length
	return Geometry2D.get_closest_point_to_segment(from, global_position - half, global_position + half)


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
		if root in NOT_ATTACKS or k.ends_with("_windup") or (suffixes.size() > 1 and k != root + suffixes[phase]):
			continue
		out.append(k)
	return out


func _gait(far: float) -> bool:
	## Takes the gait for this distance; false when it has none in this phase.
	var walk := _name("walk")
	var run := _name("run")
	var gallop: bool = walk != "" and run != "" and far > FAR[1 if anim == run else 0]
	var gait := run if gallop or walk == "" else walk
	if gait != "":
		speed = GALLOP if gallop else STALK
		play(gait)
	return gait != ""


func _way(to: Vector2) -> Vector2:
	## The way to him: straight, or past the nearer side of a column standing between, never treading against it.
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x > 32 or s.shape.size.y > 32:
			continue                                   # a wall: he is never behind one
		var half: Vector2 = (s.shape.size + box) / 2.0 # measured in these, the column and its own box make a square of 1
		var c := (s.global_position - global_position - Vector2(0, -4)) / half
		var goal := to / half
		var near := Geometry2D.get_closest_point_to_segment(c, Vector2.ZERO, goal)
		if near != goal and near.distance_to(c) < 1.45:
			var side := -1.0 if goal.cross(c) > 0.0 else 1.0
			return (c.rotated(side * asin(minf(1.0, 1.5 / c.length()))) * half).normalized()
	return to.normalized()


func _face(way: Vector2) -> void:
	## It means to face this way, unless it nearly does: on the edge of two views it would flicker between them.
	if absf(angle_difference(way.angle(), aim * PI / 4.0)) > PI / 8.0 + 0.1:
		aim = dir8(way)


func _turn() -> void:
	## A body this big comes round through the views between, the short way, never in one jump.
	if dir != aim and Game.now() - turned_at >= TURN_MS:
		dir = posmod(dir + signi(wrapi(aim - dir, -4, 4)), 8)
		turned_at = Game.now()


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
			if state_at - t < TURN_MS * 4:             # it comes round to him before it sets off
				_face(to)
			if t >= state_at:
				if speed > 0.0 and (to / reach).length() > 1.0 and _gait(to.length()):
					state = "move"
				else:
					_windup(hero)
		"move":
			_gait(to.length())
			var way := _way(to)
			_face(way)
			velocity = way * speed
			if (to / reach).length() <= 1.0:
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
	_turn()
	_frame(state == "rest" or state == "move")


func _windup(hero: Hero) -> void:
	var list := _attacks()
	if list.is_empty():
		_rest(800)
		return
	attack = list[attack_i % list.size()]
	attack_i += 1
	var to := hero.global_position - global_position
	aim = dir8(to / reach)
	var root := attack.rstrip("23X")
	if root in SPECIAL:
		marker.position = global_position
		marker.radius = maxf(maxf(34.0, cell * 0.32), reach.x * 1.1)
	elif speed > 0.0:
		var ahead := clampf((to / reach).length(), 0.4, 0.8) if length > 0.0 else 0.8        # no safe spot under its chin
		marker.position = global_position + Vector2.from_angle(aim * PI / 4.0) * reach * ahead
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
	if info["anims"].has(attack + "_windup"):
		play(attack + "_windup")
	else:
		play(attack)
		anim_from = Game.now() + 100000                # hold the first frame through the telegraph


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
	if footprints:
		shadow.texture = footprints[dir]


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
	var look := []                                     # what it shows: drawn again only when that changes

	func _process(_dt: float) -> void:
		var now := [radius, ceilf(progress * 4.0), Game.now() - flash_at < 60]
		if look != now:
			look = now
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
