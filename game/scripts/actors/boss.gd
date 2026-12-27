class_name Boss
extends Actor
## A boss from art/sprites/enemies/bosses.json, fought in the temple arena. Its moves come from its sheet: a
## boss that can walk or run closes in and strikes in front of itself; one that can't strikes where Lio
## stands; howls, weeps and songs hit all round it. Every strike is telegraphed by a ground marker that
## fills in hard steps (combat-hit-feel: readable, then heavy), while the boss plays "<strike>_windup" or, with
## no such drawings, holds the strike's first. Bosses with phase sheets (the Keeper at
## chapter 21, the Hollow Keeper) change form at their HP thresholds. They die by their baked dissolve; one whose
## fall is drawn falls first, and is cleansed as it lies: what it was is left standing there.

signal hp_changed

const SPECIAL := ["howl", "weep", "sing"]
const NOT_ATTACKS := ["idle", "walk", "run", "cleansed", "death", "dissolve", "knockdown"]
const WINDUP_MS := 650
const STALK := 34.0                                    # px/s: a walk's planted paws are drawn to hold the ground at this,
const GALLOP := 118.0                                  # and a run's at this, for a boss that has both
const FAR := [84.0, 50.0]                              # such a boss gallops from beyond the first, stalks from the second
const TURN_MS := 83                                    # its body turns one drawing at a time, at 12 a second
const PATIENCE := 1500                                 # how long it runs after him before it thinks again
const STANDS := 75                                     # ms: a drawing is up for a twelfth of a second (and a tick may come early)
const HEAVY := {"flash_frames": 2, "knockback_px": 10, "hitstop_ms": 80, "shake_px": 3, "shake_ms": 200}
const CRASH := 4                                       # the drawing of its fall in which it hits the ground
const LIES_MS := 300                                   # and how long it lies there before it is cleansed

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
var struck := false                                    # this strike has landed
var marker: Marker
var damage := 10
var rest_ms := 1000
var speed := 30.0
var aim := 2                                           # the way it means to face: its strikes go there, its body (dir)
var turned_at := 0                                     # follows, turning
var still := 0                                         # until then it stays on its spot, about to go after him
var up: Array = []                                     # the drawing it shows (action, view, which), and since when
var drawn_at := 0
var drawn_for := 0                                     # ms: and so long the one before it was up
var reach := Vector2(24, 24)                           # how far ahead it strikes: across the screen, and up or down it
var length := 0.0                                      # half the body of a boss on four legs
var safe_until := 0
var footprints: Array = []                             # a four-legged boss's shadow, facing each way
var ghost := Sprite2D.new()                            # Lio's outline, clipped to this boss: it shows where he is hidden
var crashed := false
var was: Dictionary                                    # what it was before the smoke took hold of it (npc/cast.json)
var freed: Freed                                       # and that, once it is cleansed
var pack: Array[Foe] = []                              # those it has called
var farewell := "Cleansed!"                            # what is said as its fight is over
var lingers := 2.2                                     # s: and how long one stays with what it was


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
	rest_ms = 1000 - mini(500, chapter * 15)
	base_sheet = Game.tex(info["sheet"])
	for a: Array in info["anims"].values():
		if a.size() > 3:
			pages.append(Game.tex(a[3]))
	if info.has("was"):
		for p: Dictionary in Game.data("npc/cast.json")["people"]:
			if p["name"] == info["was"]:
				was = p
				pages.append(Game.tex(p["sheet"]))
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
	add_box(Vector2(clampi(cell / 4, 12, 40), 8), FOES)
	marker = Marker.new()
	marker.z_index = -1
	marker.radius = 0.0                                # both are drawn once behind the closed screen, where they show nothing:
	marker.landed_at = 0                               # a shader first drawn in the fight halts it while it is made ready
	ghost.texture = shadow.texture
	ghost.position = sprite.offset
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


func _room() -> Rect2:
	## Where its feet may go, 2 px clear of the walls (the back wall is 34 px deep).
	return get_parent().get_parent().camera.bounds.grow_individual(-box.x / 2.0 - 2.0, -36.0 - box.y, -box.x / 2.0 - 2.0, -2.0)


func _pen() -> void:
	## Walls for it alone, further in than the arena's, for one whose _room() is smaller (with PEN in its collision_mask).
	var pen := StaticBody2D.new()
	pen.collision_layer = PEN
	pen.collision_mask = 0
	var room := _room().grow(2)
	for edge in [[Vector2.RIGHT, room.position.x - box.x / 2.0], [Vector2.DOWN, room.position.y - box.y],
			[Vector2.LEFT, -room.end.x - box.x / 2.0], [Vector2.UP, -room.end.y]]:
		var wall := CollisionShape2D.new()
		wall.shape = WorldBoundaryShape2D.new()
		wall.shape.normal = edge[0]
		wall.shape.distance = edge[1]
		pen.add_child(wall)
	get_parent().add_child(pen)


func _way(to: Vector2) -> Vector2:
	## The way to him, or as near to him as it can come: straight, or, round a column, by the corner that makes it shortest. It
	## never treads against one.
	var at := global_position
	var room := _room()
	var goal := (at + to).clamp(room.position, room.end)
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x > 32 or s.shape.size.y > 32:
			continue                                   # a wall: he is never behind one
		var foot := Rect2(s.global_position - (s.shape.size + box) / 2.0 + Vector2(0, box.y / 2.0), s.shape.size + box)   # no room here
		var round_ := foot.grow(2)
		if round_.has_point(goal):                     # he stands beside it: then above or below it
			goal.y = round_.position.y if goal.y < foot.get_center().y else round_.end.y
		if not _cuts(foot, at, goal):
			continue
		var corners: Array = [round_.position, Vector2(round_.end.x, round_.position.y), round_.end, Vector2(round_.position.x, round_.end.y)]
		var first := goal
		var least := INF
		for i in 4:
			if at.distance_to(corners[i]) < 1.0 or _shut(corners[i]) or _cuts(foot, at, corners[i]):
				continue
			for by: Vector2 in [corners[i], corners[(i + 1) % 4], corners[(i + 3) % 4]]:       # from there straight on, or by the next
				var far: float = at.distance_to(corners[i]) + corners[i].distance_to(by) + by.distance_to(goal)
				if far < least and not _shut(by) and not _cuts(foot, by, goal):
					least = far
					first = corners[i]
		return at.direction_to(first)
	return at.direction_to(goal) if at.distance_to(goal) > 2.0 else to.normalized()


static func _cuts(r: Rect2, a: Vector2, b: Vector2) -> bool:
	## The straight way from a to b leads through this, or ends in it, or brushes it (unless it stands against it already).
	var q := r.grow(1)
	if q.has_point(a):
		q = r.grow(-0.5)
	return q.has_point(b) or Geometry2D.segment_intersects_segment(a, b, q.position, q.end) != null \
		or Geometry2D.segment_intersects_segment(a, b, Vector2(q.end.x, q.position.y), Vector2(q.position.x, q.end.y)) != null


func _shut(spot: Vector2, clear := 0.1) -> bool:
	## A wall or a column stands where it would, or closer than this.
	return test_move(Transform2D(0.0, spot), Vector2.ZERO, null, clear, true)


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
	update_hit_reactions()                             # before the freeze stops it: the white flash is shorter than that
	if frozen():
		return
	var t := Game.now()
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if dead:
		_end(hero)
		return
	if hero == null or (hero.dead and not _striking()):
		velocity = Vector2.ZERO                        # he is beaten: it ends the strike it is in, and stands over him
		marker.visible = false
		if state != "rest":
			_rest(0)
		_frame(true)
		return
	var to := hero.global_position - global_position
	match state:
		"rest":
			velocity = Vector2.ZERO
			if state_at - t < TURN_MS * 4:             # it comes round to him before it sets off
				_face(to)
			if t >= state_at and _stood():
				_next(hero)
		"move":
			var free := t >= still and _stood()
			var acts := free and ((to / reach).length() <= 1.0 or t - state_at > PATIENCE)
			if free and not acts:                      # (what it does next begins in the gait it is in)
				_gait(to.length())
			var way := _way(to)
			_face(way)
			velocity = way * speed if t >= still else Vector2.ZERO
			if acts:
				_next(hero)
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
			if not struck and anim_time() >= (frames / 2) * int(a[2]):
				_land(hero, damage)
			if anim_time() >= frames * int(a[2]):
				_rest(rest_ms)
		_:
			_own(t, hero)
	if velocity:                                       # standing, or in the air, it is not pushed off its place
		move_and_slide()
	if _stood():
		_turn()
	_frame(state == "rest" or state == "move")


func _own(_t: int, _hero: Hero) -> void:
	## The states of a boss with moves of its own (Hound).
	pass


func _striking() -> bool:
	## It cannot stop now.
	return state == "strike"


func _next(hero: Hero) -> void:
	## It has rested, come near him, or run after him for a while: near enough it strikes, else it goes after him.
	var to := hero.global_position - global_position
	if speed > 0.0 and (to / reach).length() > 1.0 and _gait(to.length()):
		state = "move"
		state_at = Game.now()
	else:
		_windup(hero)


func _land(hero: Hero, dmg: int) -> void:
	## The strike comes down on what its marker shows.
	struck = true
	marker.land()
	if marker.holds(hero.global_position):
		hero.take_hit(dmg, marker.position, HEAVY, 0)


func _windup(hero: Hero) -> void:
	var list := _attacks()
	if list.is_empty():
		_rest(800)
		return
	attack_i += 1
	_begin(list[(attack_i - 1) % list.size()], hero)


func _begin(strike: String, hero: Hero) -> void:
	attack = strike
	struck = false
	var to := hero.global_position - global_position
	aim = dir8(to / reach)
	var root := attack.rstrip("23X")
	if root in SPECIAL:
		marker.mark(global_position, maxf(maxf(34.0, cell * 0.32), reach.x * 1.1))
	elif speed > 0.0:
		var ahead := clampf((to / reach).length(), 0.4, 0.8) if length > 0.0 else 0.8        # no safe spot under its chin
		marker.mark(global_position + Vector2.from_angle(aim * PI / 4.0) * reach * ahead, maxf(20.0, cell * 0.2))
	else:
		marker.mark(hero.global_position, 22.0)
	state = "windup"
	state_at = Game.now()
	anim = ""
	if info["anims"].has(attack + "_windup"):
		play(attack + "_windup")
	else:
		play(attack)
		anim_from = Game.now() + 100000                # hold the first frame through the telegraph


func _frame(loop: bool) -> void:
	_show(anim, _drawing(loop))


func _drawing(loop: bool) -> int:
	## The drawing its action has come to.
	var a: Array = info["anims"][anim]
	var f := maxi(0, anim_time()) / int(a[2])
	return f % int(a[1]) if loop else mini(f, int(a[1]) - 1)


func _stood() -> bool:
	## The drawing that is up has had its time. It goes on to another action, or another view, only then: one that is there for a
	## tick or two flickers. (Its feet can go so fast that none is up for so long: the Scorpion walked on for ever, then.)
	var ms := Game.now() - drawn_at
	return ms >= STANDS or ms >= STANDS * 3 / 5 and drawn_for < STANDS


func _show(act: String, f: int) -> void:
	## This drawing of this action, as it is seen from here.
	var a: Array = info["anims"][act]
	var tex: Texture2D = Game.tex(a[3]) if a.size() > 3 else base_sheet
	if sprite.texture != tex:
		sprite.texture = tex
		sprite.hframes = tex.get_width() / cell
		sprite.vframes = tex.get_height() / cell
	var rows_per: int = info["dirs"].size()
	if up != [act, dir, f]:
		up = [act, dir, f]
		drawn_for = Game.now() - drawn_at
		drawn_at = Game.now()
	set_frame(int(a[0]) + (dir if rows_per > 1 else 0), f)
	if footprints:
		shadow.texture = footprints[dir]


func turned(to: int) -> int:
	return sprite.frame + (to - dir) * sprite.hframes if info["dirs"].size() > 1 else sprite.frame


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


func _knows(kind: String) -> void:
	## The sheets of a shadow that it will call, loaded before the fight.
	var foe: Dictionary = Game.data("enemies/shadows.json")[kind]
	pages.append(Game.tex(foe["sheet"]))
	for a: Array in foe["anims"].values():
		if a.size() > 3:
			pages.append(Game.tex(a[3]))


func _call(hero: Hero, kind: String, most: int) -> void:
	## Shadows come to its help, one on each side of it, until there are so many.
	pack = pack.filter(func(w): return is_instance_valid(w) and not w.dead)
	var mask := collision_mask
	collision_mask = WALLS                             # they may stand where it can't
	for side_ in [-1.0, 1.0]:
		if pack.size() >= most:
			break
		var w := Foe.new()
		w.kind = kind
		w.position = _flank(hero, side_)
		get_parent().add_child(w)
		w.next_attack = Game.now() + 1500
		pack.append(w)
		FX.impact(get_parent(), "shadow-hit", w.position + Vector2(0, -10))
	collision_mask = mask


func _flank(hero: Hero, side_: float) -> Vector2:
	## A place for one that it calls on this side of it, seen from Lio, or as near to that, away from him first, as there is
	## room and it is seen: not behind its body.
	var way := (hero.global_position - global_position).angle() + side_ * PI / 2.0
	for i in 13:
		for turn in [i, -i]:
			var off := Vector2.from_angle(way + side_ * turn * PI / 12.0) * Vector2(56, 30)
			var at := (global_position + off).round()
			if (off.y > 8.0 or absf(off.x) > 50.0) and not _shut(at, 2.0) and at.distance_to(hero.global_position) > 30.0 \
					and pack.all(func(w): return w.position.distance_to(at) > 24.0):
				return at
	return global_position


func on_death() -> void:
	marker.visible = false
	for w in pack:                                     # those it called go with it
		if is_instance_valid(w) and not w.dead:
			w.hp = 0
			w.fall()
	anim = ""
	if info["anims"].has("death"):
		play("death")
		anim_from = stop_until                         # the freeze holds the blow, the first drawing of its fall
		_frame(false)
		return
	play("dissolve" if info["anims"].has("dissolve") else _name("idle"))
	if shadow:
		shadow.visible = false


func _end(hero: Hero) -> void:
	var a: Array = info["anims"][anim]
	var i := anim_time() / int(a[2])
	var over := anim_time() - int(a[1]) * int(a[2])
	if anim == "death":
		if i >= CRASH and not crashed:
			crashed = true
			Game.shake(3, 200)
		if over >= LIES_MS:
			play("dissolve")
	elif was:
		if freed == null:
			shadow.visible = i < int(info["reveal"]) - 2        # until the flames close over it
			if i >= int(info["reveal"]):
				_free_it(hero)
		if over >= 0:                                  # the last spark is out, and it stays there
			sprite.visible = false
			died.emit()
			set_physics_process(false)
			return
	elif over > 200:
		died.emit()
		queue_free()
		return
	_frame(false)


func _free_it(hero: Hero) -> void:
	## What it was stands in the last of the blaze, turned to Lio (never its back: he should see who it is).
	freed = Freed.new()
	freed.entry = was
	var to := hero.global_position - global_position if hero else Vector2.DOWN
	if hero and speed > 0.0:                           # (what is rooted stays where it is)
		freed.position = clear_of(to)
		shadow.position = freed.position
		to -= freed.position
	freed.facing = "down" if to.y >= absf(to.x) else "left" if to.x < 0.0 else "right"
	add_child(freed)
	move_child(freed, sprite.get_index())
	footprints = []
	shadow.texture = blob(int(was["frame"][0]) * 5 / 8, 9) if int(was["frame"][0]) > 64 else blob(19, 5)       # a tree's roots, or paws
	shadow.visible = true


func clear_of(to: Vector2) -> Vector2:
	## Lio (at `to`), right in front of it, would hide it: it stands as much further back as it takes to see it, or
	## beside him where a wall is in the way.
	if to.y <= 0.0 or to.y >= 34.0 or absf(to.x) >= 20.0:
		return Vector2.ZERO
	var side := -22.0 if to.x > 0.0 else 22.0
	for spot: Vector2 in [Vector2(0, -minf(34.0 - to.y, 18.0)), Vector2(to.x + side, 0), Vector2(to.x - side, 0)]:
		if not test_move(global_transform, spot.round()):
			return spot.round()
	return Vector2.ZERO


class Freed extends Sprite2D:
	## A person or creature the smoke had hold of (npc/cast.json): all light at first, then it shakes itself off, and
	## stands there, glad to see him.
	const LIT_MS := 83
	const LIGHT := Vector3(255, 234, 148) / 255.0

	var entry: Dictionary
	var facing := "down"
	var from := Game.now()

	func _ready() -> void:
		texture = Game.tex(entry["sheet"])
		hframes = texture.get_width() / int(entry["frame"][0])
		vframes = texture.get_height() / int(entry["frame"][1])
		centered = false
		offset = -Vector2(entry["anchor"][0], entry["anchor"][1])
		material = ShaderMaterial.new()
		material.shader = FLASH
		material.set_shader_parameter("tod", Game.tod)
		material.set_shader_parameter("tint", LIGHT)
		_process(0.0)

	func _process(_dt: float) -> void:
		var t := Game.now() - from - LIT_MS
		material.set_shader_parameter("amount", 1.0 if t < 0 else 0.0)
		var a: Array = entry["anims"].get("shake", entry["anims"]["idle"])
		var f := maxi(0, t) / int(a[2])
		if f >= int(a[1]):
			t -= int(a[1]) * int(a[2])
			a = entry["anims"].get("wag", entry["anims"]["idle"])
			f = t / int(a[2]) % int(a[1])
		frame = (int(a[0]) + maxi(0, entry["dirs"].find(facing))) * hframes + f         # (a tree has only its front)


class Marker extends Node2D:
	## The telegraph on the ground, red, filled in 4 hard steps, and white for a moment as it lands (marker.gdshader):
	## a ring that fills inward (with a `hole`, only as far as that: who stands in it is safe), or, with a `line`, a band that
	## fills along it. While it only `aims`, that line is dotted. With an angle `wide` it is a fan, that far to either side of
	## `ahead`, and fills outward (a blade's sweep; at his very feet nobody is safe). With `lids` it is an eye, so far to its
	## corners and so far up to its lid, and fills from the pupil. A band with a `head` ends in a disc so far round, and the two
	## have one edge.
	const FLAT_RING := 0.62
	const RED := Color8(0xE0, 0x50, 0x3A)
	const WHITE := Color8(0xFF, 0xF6, 0xDC)
	const WHITE_MS := 60
	const FEET := 9.0                                  # px (as in marker.gdshader)
	const LID := 1.75                                  # (that is how round a lid is; art/src/handdrawn/doubt/things.py, look())
	static var slimmest := INF                         # half as wide as the narrowest band that ever landed: under 16 px a strike is one thin row, and no boss has that (slice_test.gd)

	var radius := 20.0                                 # half as wide as the band, too
	var lean := FLAT_RING                              # the ground is this flat
	var hole := 0.0
	var line := Vector2.ZERO
	var head := 0.0
	var aims := false
	var wide := 0.0
	var ahead := Vector2.RIGHT
	var lids := Vector2.ZERO
	var progress := 0.0
	var landed_at := -1
	var tone := RED
	var top := -10000.0                                # y: the floor ends there, nothing of it lies on the wall

	func _init() -> void:
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/marker.gdshader")

	func mark(at: Vector2, r: float, along := Vector2.ZERO) -> void:
		position = at.round()
		radius = r
		lean = FLAT_RING
		hole = 0.0
		line = along
		head = 0.0
		aims = false
		wide = 0.0
		lids = Vector2.ZERO
		progress = 0.0
		landed_at = -1
		visible = true

	func fan(at: Vector2, r: float, way: Vector2, half: float, flat := FLAT_RING) -> void:
		mark(at, r)
		lean = flat
		wide = half
		ahead = (way / Vector2(1, lean)).normalized()

	func eye(at: Vector2, size: Vector2) -> void:
		mark(at, size.x)
		lids = size

	func land() -> void:
		landed_at = Game.now()
		if line:
			slimmest = minf(slimmest, radius if lean < 0.9 else radius / FLAT_RING)                     # (measured over the ground)

	func holds(p: Vector2) -> bool:
		## What it shows is what is hit.
		if p.y < top:
			return false
		if lids:
			var u := absf(p.x - position.x) / lids.x
			return u < 1.0 and absf(p.y - position.y) <= lids.y * (1.0 - pow(u, LID))
		var q := (p - position) / Vector2(1, lean)
		var way := line / Vector2(1, lean)
		if way:
			var along := q.dot(way) / way.length()
			if head and q.distance_to(way) <= head:
				return true
			return along >= 0.0 and along <= way.length() and absf(q.cross(way)) / way.length() <= radius
		if wide and q.length() > FEET and absf(ahead.angle_to(q)) > wide:
			return false
		return q.length() <= radius and q.length() >= hole

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= WHITE_MS:
			visible = false
		if visible:
			for k in ["lean", "radius", "hole", "line", "head", "aims", "wide", "ahead", "lids"]:
				material.set_shader_parameter(k, get(k))
			material.set_shader_parameter("top", top - position.y)
			material.set_shader_parameter("odd", float(posmod(roundi(position.x + position.y), 2)))
			material.set_shader_parameter("fill", ceilf(progress * 4.0) / 4.0)
			material.set_shader_parameter("colour", WHITE if landed_at >= 0 else tone)
			queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, line.round()).abs().grow(ceilf(maxf(radius, head)) + 1.0), Color.WHITE)
