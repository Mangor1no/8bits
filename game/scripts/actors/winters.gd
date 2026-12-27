class_name Winters
extends RefCounted
## What the Ice Warden's fight is made of (ice_warden.gd; the pictures: art/src/handdrawn/warden/things.py). Ice waits. Whatever he strikes stays in the air where
## it was, until he calls, and then it all goes on at once. One blow of Lio's, and a thing that waits is only splinters:
## Hung: the light of a thrust, a bit of a wide cut, or he himself as he ran. Icicle: a winter's worth of it, over a spot of the floor. Lanes: where all that
## will go. Halt: the frost that runs out from his feet, and whoever moves his own is caught in a Block. Words: what he calls. Once: ice that bursts, and the road
## itself, that freezes and stands up in crags. Chips: what flies then. Frost: the floor. Gate, and Rime: the wall and the columns.

const SHEET := "enemies/ice-warden-%s.png"
const PICTURES := ["lance", "shard", "icicle", "shatter", "chip", "statue", "spike", "crag", "plinth", "block", "word", "gate", "frost", "rime"]
const STEP := 83                                       # ms: a drawing
const LEAN := 0.62                                     # what flies over the floor flies along lines on it, and it is this flat
const FLOOR := Rect2(Stage.LEFT + 4, 38, Stage.BROAD - 8, 260)     # as far as anything flies
const RED := Color8(0xE0, 0x50, 0x3A)


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func far(a: Vector2, b: Vector2) -> float:
	## Over the ground, as it lies.
	return ((a - b) / Vector2(1, LEAN)).length()


static func out(way: Vector2, half: Vector2) -> float:
	## From the middle of an ellipse to its edge, this way.
	return 1.0 / Vector2(way.x / half.x, way.y / half.y).length()


static func ends(world: Node, from: Vector2, way: Vector2, most := 500.0, wide := 4.0) -> Vector2:
	## So far it gets: to a wall, or to a column.
	var feet := Drift.columns(world)
	var p := from
	for i in int(most / 2.0):
		var q := p + way * 2.0
		if not FLOOR.has_point(q) or feet.any(func(c): return c.grow_individual(wide, 3, wide, 3).has_point(q)):
			break
		p = q
	return p


static func post(world: Node, p: Vector2, wide := 6.0) -> bool:
	## A column stands there.
	return Drift.columns(world).any(func(c): return c.grow_individual(wide, 5, wide, 5).has_point(p))


class Once extends Node2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := 66
	var row := 0
	var shown: Sprite2D

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row_ := 0, late := 0) -> Once:
		var o := Once.new()
		o.position = at.round()
		o.row = row_
		o.born += late
		o.visible = late == 0
		o.shown = Winters.picture(name, cell, foot)
		o.shown.frame = row_ * o.shown.hframes
		o.add_child(o.shown)
		parent.add_child(o)
		return o

	static func shatter(parent: Node, at: Vector2, size: int, up := 0.0) -> Once:
		var o := plays(parent, "shatter", Vector2i(112, 88), Vector2i(56, 62), at, size)
		o.shown.position.y = -roundf(up)
		return o

	static func spike(parent: Node, at: Vector2, kind: int, late := 0) -> Once:
		return plays(parent, "spike", Vector2i(16, 26), Vector2i(8, 22), at, kind % 3, late)

	static func crag(parent: Node, at: Vector2, kind: int, late := 0) -> void:
		## The road, that stands up (where there is one).
		if FLOOR.has_point(at) and not Winters.post(parent, at):
			plays(parent, "crag", Vector2i(44, 58), Vector2i(22, 49), at, posmod(kind, 3), late)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		if ms >= step * shown.hframes:
			queue_free()
		elif visible:
			shown.frame = row * shown.hframes + ms / step


class Chips extends Node2D:
	## Splinters: they fly, they turn, and they lie there for a while.
	const PULL := 350.0                                # px a second, each second
	const LIES := 520
	const CELL := Vector2(14, 14)
	var bits: Array = []                               # of each: where on the ground, how high, how it goes, how fast up, which one, when it came down
	var sheet := Game.tex(SHEET % "chip")

	static func fly(parent: Node, at: Vector2, n: int, wide: float, high: float, up := 0.0, blown := Vector2.ZERO) -> void:
		## From all over a thing so wide and so high (and so far up); blown: the way it was going.
		var s := Chips.new()
		s.position = at.round()
		s.z_index = 1
		for i in n:
			var a := TAU * (i + randf()) / n
			s.bits.append([Vector2.from_angle(a) * Vector2(1, 0.5) * wide * randf(), up + randf() * high, Vector2.from_angle(a) * Vector2(1, 0.5) * randf_range(24.0, 84.0) + blown * randf(),
				randf_range(30.0, 120.0), randi() % 4, -1])
		parent.add_child(s)

	func _process(dt: float) -> void:
		var t := Game.now()
		var left := false
		for b: Array in bits:
			if b[5] >= 0:
				left = left or t - int(b[5]) < LIES
				continue
			left = true
			b[0] += b[2] * dt
			b[1] += b[3] * dt
			b[3] -= PULL * dt
			if b[1] <= 0.0:
				b[1] = 0.0
				b[5] = t
		if not left:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for i in bits.size():
			var b: Array = bits[i]
			var f := (t / 50 + i) % 4
			if b[5] >= 0:
				var ms: int = t - int(b[5])
				if ms >= LIES:
					continue
				f = 4 if ms < LIES * 2 / 3 else 5
			draw_texture_rect_region(sheet, Rect2((b[0] - Vector2(0, b[1])).round() - CELL / 2.0, CELL), Rect2(Vector2(f, b[4]) * CELL, CELL))


class Hung extends Actor:
	## It comes out of his blow, and freezes in the air. It hangs there. When he calls it goes on, to the wall, or into whatever stands in its way. In the second
	## half of the fight a lance or a shard sticks in that wall, and at his next call it comes home, to him. Where it flies the road freezes: ice comes up to
	## either side of it, and that hurts, too (`wide`, px over the ground).
	const OUT := 90                                    # ms: from his spear to where it freezes
	const EVERY := 17.0                                # px from one pair of crags beside its way to the next
	const CHAIN := 46.0                                # px: a fence is one piece of ice. As near as this one splinter takes the next one with it,
	const CHAINS := 55                                 # ms after
	const KINDS := {
		"lance": {"cell": Vector2i(104, 104), "foot": Vector2i(52, 52), "ways": 16, "up": 22.0, "fast": 267.0, "wide": 32.0, "front": 20.0, "back": 22.0, "size": 1, "chips": 6},
		"shard": {"cell": Vector2i(60, 60), "foot": Vector2i(30, 30), "ways": 16, "up": 20.0, "fast": 237.0, "wide": 26.0, "front": 10.0, "back": 9.0, "size": 0, "chips": 3},
		"statue": {"cell": Vector2i(160, 120), "foot": Vector2i(80, 100), "ways": 8, "up": 0.0, "fast": 220.0, "wide": 32.0, "front": 8.0, "back": 8.0, "size": 2, "chips": 9}}

	var it: IceWarden
	var kind := "lance"
	var way := Vector2.RIGHT
	var from := Vector2.ZERO                           # there it came from,
	var rests := Vector2.ZERO                          # and there it hangs
	var moment := 0                                    # which one of his run
	var born := Game.now()
	var called := -1
	var stuck := false
	var home := false
	var done := false
	var falls_at := -1                                 # the one beside it has taken it along
	var way_run := 0.0                                 # px since the last crags,
	var pairs := 0                                     # and how many
	var k: Dictionary
	var ghost: Sprite2D                                # Lio's edge, on a statue that hides him

	static func hangs(it_: IceWarden, kind_: String, from_: Vector2, rests_: Vector2, way_: Vector2, late := 0) -> Hung:
		var h := Hung.new()
		h.it = it_
		h.kind = kind_
		h.way = way_.normalized()
		h.from = from_
		h.rests = rests_.round()
		h.born += late
		h.position = from_
		it_.get_parent().add_child(h)
		return h

	func _ready() -> void:
		for g in ["winters", "hung", "foe"]:
			add_to_group(g)
		thing = true
		box = Drift.NOBODY
		k = KINDS[kind]
		high = maxf(18.0, k["up"])
		make_sprite(Game.tex(SHEET % kind), k["cell"], k["foot"], Vector2i(31, 9) if kind == "statue" else Vector2i.ZERO)
		if kind == "statue":
			flash_until = Game.now() + 66
			position = rests
			ghost = Mirrors.outline(sprite)
			ghost.material.set_shader_parameter("light", Color("ffa030"))
		else:
			shadow = Winters.picture(kind, k["cell"], k["foot"])
			shadow.z_index = -1
			add_child(shadow)
		_shows()

	func flies() -> bool:
		return called >= 0 and not stuck

	func nearest(at: Vector2) -> Vector2:
		return Geometry2D.get_closest_point_to_segment(at, global_position - way * float(k["back"]), global_position + way * float(k["front"]))

	func _shows() -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		if ghost:
			Mirrors.outlines(ghost, get_tree().get_first_node_in_group("hero"), self)
		var row := posmod(roundi(way.angle() / TAU * int(k["ways"])), int(k["ways"]))
		var f := moment
		if kind != "statue":
			f = 4 if stuck else 3 if called >= 0 or ms < OUT else 0 if ms < OUT + STEP else 2 if ms / 250 % 5 == 4 else 1
			shadow.frame = row * shadow.hframes + 5
			shadow.visible = not stuck
		sprite.frame = row * sprite.hframes + f
		sprite.position = Vector2(float(Game.now() / 42 % 2) if it.calling > 0.0 and not flies() else 0.0, 0.0 if stuck else -float(k["up"]))

	func _physics_process(dt: float) -> void:
		update_hit_reactions()
		if done or frozen():
			return
		var ms := Game.now() - born
		if falls_at >= 0 and Game.now() >= falls_at and called < 0:
			_chains()
			breaks()
		elif flies():
			_goes_on(dt)
		elif not stuck and kind != "statue":
			var u := clampf(float(ms) / OUT, 0.0, 1.0)
			global_position = from.lerp(rests, u).round()
		if not done:
			_shows()

	func lane() -> Array:
		## Where it will go.
		if stuck:
			return [global_position, it.global_position]
		return [global_position + way * float(k["front"]), Winters.ends(get_parent(), global_position + way * float(k["front"]), way)]

	func calls() -> void:
		## He has called.
		if stuck:
			stuck = false
			home = true
			way = (it.global_position - global_position).normalized()
		called = Game.now()
		remove_from_group("hung")

	func _goes_on(dt: float) -> void:
		var before := global_position
		global_position += way * float(k["fast"]) * dt
		var tip := global_position + way * float(k["front"])
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and not hero.dead:
			var flat := Vector2(1, LEAN)
			var tail := (before - way * float(k["back"]) * 0.5) / flat
			var on := (hero.global_position / flat - tail).rotated(-(way / flat).angle())      # ice comes up beside its way, not ahead of its point
			if absf(on.y) < float(k["wide"]) and on.x > -6.0 and on.x < tail.distance_to(tip / flat) + 6.0 and it.harms(hero, kind, global_position - way * 16.0):
				breaks()
				return
		way_run += float(k["fast"]) * dt
		while way_run >= EVERY:
			way_run -= EVERY
			_freezes(tip)
		if home and Winters.far(global_position, it.global_position) < 22.0 or Winters.post(get_parent(), tip, 4.0):
			breaks()
		elif not FLOOR.has_point(tip) and not home:
			if it.roused and kind != "statue":
				_sticks(tip)
			else:
				breaks()

	func _freezes(tip: Vector2) -> void:
		var flat := Vector2(1, LEAN)
		var side := (way / flat).normalized().orthogonal() * float(k["wide"]) * flat
		pairs += 1
		for s: float in [-1.0, 1.0]:
			Once.crag(get_parent(), tip + side * s * (0.7 if (pairs % 2 == 0) == (s > 0.0) else 0.3), pairs + int(s) + 1)

	func _sticks(tip: Vector2) -> void:
		stuck = true
		called = -1
		global_position = tip.clamp(FLOOR.position, FLOOR.end).round()
		rests = global_position
		add_to_group("hung")
		Game.shake(1, 60)
		Chips.fly(get_parent(), global_position, 2, 4.0, 6.0)

	func _chains() -> void:
		if kind != "shard":
			return
		for h in get_tree().get_nodes_in_group("hung"):
			if h is Hung and h != self and h.kind == "shard" and h.falls_at < 0 and h.global_position.distance_to(global_position) < CHAIN:
				h.falls_at = Game.now() + CHAINS

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		Game.shake(1, 70)
		_chains()
		breaks((global_position - at).normalized() * 60.0)

	func breaks(blown := Vector2.ZERO) -> void:
		if done:
			return
		done = true
		for g in ["foe", "hung", "winters"]:
			remove_from_group(g)
		if visible:
			Once.shatter(get_parent(), global_position, k["size"], 0.0 if stuck or kind == "statue" else 8.0)
			Chips.fly(get_parent(), global_position, k["chips"], 10.0, 16.0, 0.0 if stuck else 12.0, blown + (way * 40.0 if flies() else Vector2.ZERO))
		queue_free()

	func goes() -> void:
		breaks()


class Icicle extends Actor:
	## One winter. It grows out of the cold air, over a spot of the floor, and hangs there; when he calls, down it comes.
	const UP := 26.0                                   # px from its point to the floor
	const WIDE := 27.0                                 # and so far from there it hurts
	const FALLS := 200                                 # ms
	const CALL := 594.0                                # px a second: his call runs out over the road, and where it comes by they fall
	var it: IceWarden
	var grows := 1200
	var born := Game.now()
	var called := -1
	var done := false
	var spot := Boss.Marker.new()

	func _ready() -> void:
		for g in ["winters", "hung", "foe"]:
			add_to_group(g)
		thing = true
		box = Drift.NOBODY
		high = 34.0
		make_sprite(Game.tex(SHEET % "icicle"), Vector2i(44, 96), Vector2i(22, 91), Vector2i(23, 9))
		spot.z_index = -1
		spot.mark(Vector2.ZERO, WIDE)
		spot.visible = false
		add_child(spot)
		_physics_process(0.0)

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		if done or frozen():
			return
		var t := Game.now()
		if called >= 0 and t >= called:
			var k := float(t - called) / FALLS
			sprite.frame = 6
			sprite.position = Vector2(0, -roundf(UP * (1.0 - k * k)))
			if k >= 1.0:
				_lands()
			return
		sprite.frame = mini(3, (t - born) * 4 / grows) if t - born < grows else 5 if t / 300 % 4 == 0 else 4
		sprite.position = Vector2(float(t / 42 % 2) if it.calling > 0.0 or called >= 0 else 0.0, -UP)
		spot.visible = it.calling > 0.0 or called >= 0
		spot.progress = 1.0 if called >= 0 else it.calling

	func lane() -> Array:
		return []

	func calls() -> void:
		called = Game.now() + int(Winters.far(global_position, it.global_position) / CALL * 1000.0)
		spot.progress = 1.0
		remove_from_group("hung")

	func _lands() -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and spot.holds(hero.global_position - global_position):
			it.harms(hero, "icicle", global_position)
		sprite.position.y = 0.0
		Game.shake(2, 120)
		breaks()
		for i in 5:
			Once.crag(get_parent(), global_position + Vector2.from_angle(TAU * i / 5 + 0.31) * Vector2(16, 16 * LEAN), i, 20)

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		Game.shake(1, 70)
		breaks((global_position - at).normalized() * 50.0)

	func breaks(blown := Vector2.ZERO) -> void:
		if done:
			return
		done = true
		for g in ["foe", "hung", "winters"]:
			remove_from_group(g)
		var up := -sprite.position.y
		Once.shatter(get_parent(), global_position, 1 if up < 1.0 else 0, up)
		Chips.fly(get_parent(), global_position, 6, 7.0, 26.0, up, blown)
		queue_free()

	func goes() -> void:
		breaks()


class Lanes extends Node2D:
	## Where all that hangs there will go, and how broad: while he lifts his spear, red dashes run along either side of its way, over the floor.
	const DASH := 7.0
	const GAP := 6.0
	const FAST := 70.0                                 # px a second
	var it: IceWarden

	func _init() -> void:
		z_index = -2

	func _process(_dt: float) -> void:
		visible = it.calling > 0.0
		queue_redraw()

	func _draw() -> void:
		if not visible:
			return
		var on := fmod(Game.now() / 1000.0 * FAST, DASH + GAP)
		for h in get_tree().get_nodes_in_group("hung"):
			var l: Array = h.lane()
			if l.is_empty():
				continue
			var flat := Vector2(1, LEAN)
			var side: Vector2 = ((l[1] - l[0]) / flat).normalized().orthogonal() * float(h.k["wide"]) * flat
			for s: float in [-1.0, 1.0]:
				_dashes(l[0] + side * s, l[1] + side * s, on - DASH)

	func _dashes(a: Vector2, b: Vector2, d: float) -> void:
		var long := a.distance_to(b)
		var way := a.direction_to(b)
		while d < long:
			var p := a + way * maxf(0.0, d)
			var q := a + way * minf(long, d + DASH)
			if d + DASH > 1.0 and FLOOR.has_point(p) and FLOOR.has_point(q):
				draw_line((p - global_position).round(), (q - global_position).round(), RED, 2.0)
			d += DASH + GAP


class Halt extends Node2D:
	## The frost runs out over the road from his feet, in a ring. Stand still, and it goes by. Whoever moves his feet as it does is frozen where he is.
	const FAST := 157.0                                # px a second
	const FROM := 24.0
	const MOST := 330.0
	const EVERY := 20.0                                # px from one ring of crags to the next
	const MANY := 44
	const BAND := 14.0
	const RUNS := 12.0                                 # px a second: faster than that he moves
	var it: IceWarden
	var born := Game.now()
	var asked := false                                 # it has caught him
	var crags: Array[Sprite2D] = []
	var shown := -1                                    # (they are laid out anew only when the ring has got that far)

	func _ready() -> void:
		add_to_group("winters")
		y_sort_enabled = true
		for i in MANY * 3:
			var s := Winters.picture("crag", Vector2i(44, 58), Vector2i(22, 49))
			crags.append(s)
			add_child(s)
		_physics_process(0.0)

	func wide() -> float:
		return FROM + (Game.now() - born) / 1000.0 * FAST

	func holds(p: Vector2) -> bool:
		return absf(Winters.far(p, global_position) - wide()) < BAND

	func _physics_process(_dt: float) -> void:
		var r := wide()
		if r > MOST:
			queue_free()
			return
		var half_ := int(r / EVERY * 2.0)
		if half_ != shown:
			shown = half_
			_lays(half_ / 2, half_ % 2)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if asked or hero == null or hero.dead or r < 34.0 or not holds(hero.global_position) or not hero.is_physics_processing():
			return
		var t := Game.now()
		if hero.sprite.position.y >= 0.0 and t >= hero.hurt_until and (t < hero.step_until or hero.velocity.length() > RUNS):
			asked = true
			it.catches(hero)

	func _lays(n: int, late: int) -> void:
		## This ring, and what is left of the two before it.
		for j in 3:
			var at := (n - j) * EVERY
			var many := mini(MANY, roundi(at * 0.23))
			for i in MANY:
				var s := crags[j * MANY + i]
				s.visible = at >= FROM and i < many
				if s.visible:
					s.position = (Vector2.from_angle(TAU * (i + 0.5 * ((n - j) & 1)) / many) * Vector2(1, LEAN) * at).round()
					s.visible = FLOOR.grow(2).has_point(global_position + s.position)
					s.frame = posmod(i + n - j, 3) * 5 + (j * 2 + late if j < 2 else 4)

	func goes() -> void:
		queue_free()


class Block extends Node2D:
	## Lio, in ice. It holds for a second, and every blow from inside takes a third of that off it.
	const HOLDS := 1100.0
	const TAKES := 370.0
	var it: IceWarden
	var hero: Hero
	var left := HOLDS                                  # ms
	var born := Game.now()
	var cracks := 0
	var struck_at := -1000
	var shown := Winters.picture("block", Vector2i(40, 56), Vector2i(20, 48))

	static func closes(it_: IceWarden, hero_: Hero) -> Block:
		var b := Block.new()
		b.it = it_
		b.hero = hero_
		b.position = hero_.position + Vector2(0, 0.1)
		hero_.velocity = Vector2.ZERO
		hero_.swing = {}
		hero_.queued = false
		hero_.touch_attack = false
		hero_.step_until = 0
		hero_.set_physics_process(false)
		hero_.sprite.material.set_shader_parameter("amount", 0.0)
		hero_.get_parent().add_child(b)
		return b

	func _ready() -> void:
		add_to_group("winters")
		add_child(shown)

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		left -= dt * 1000.0
		if Input.is_action_just_pressed("attack") or hero.touch_attack:
			left -= TAKES
			cracks += 1
			struck_at = t
			Game.shake(1, 80)
			Chips.fly(get_parent(), global_position, 3, 12.0, 26.0, 6.0)
		hero.touch_attack = false
		hero.touch_step = false
		shown.frame = mini(1, (t - born) / 66) if t - born < 132 else mini(5, 3 + cracks) if cracks else 2 + int(t / 260 % 3 == 0)
		shown.position.x = float((t / 40 % 2) * 2 - 1) if t - struck_at < 100 or left < 260.0 else 0.0
		if left <= 0.0 or hero.dead:
			breaks()

	func breaks() -> void:
		if is_queued_for_deletion():
			return
		hero.set_physics_process(true)
		hero.touch_attack = false
		hero.safe_until = maxi(hero.safe_until, Game.now() + 260)
		it.held = null
		Once.shatter(get_parent(), global_position, 1)
		Chips.fly(get_parent(), global_position, 9, 13.0, 34.0)
		queue_free()

	func goes() -> void:
		breaks()


class Words extends Node2D:
	## What he calls, in letters of ice: they slam down one after another, and stand there, and break off.
	const LETTERS := "HALT!."
	const CELL := Vector2(24, 32)
	const FOOT := Vector2(12, 24)
	const EACH := 70                                   # ms
	var text := ""
	var wide := 19.0
	var holds := 900
	var born := Game.now()
	var sheet := Game.tex(SHEET % "word")
	var lies := false

	static func say(parent: Node, at: Vector2, what: String, holds_ := 900, wide_ := 19.0) -> void:
		var w := Words.new()
		w.position = at.round()
		w.text = what
		w.holds = holds_
		w.wide = wide_
		w.z_index = 5
		parent.add_child(w)

	func _ready() -> void:
		add_to_group("winters")

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + holds + 400:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var n := text.length()
		for i in n:
			var ms := Game.now() - born - i * EACH
			if ms < 0:
				continue
			var at := Vector2(roundf((i - (n - 1) / 2.0) * wide), 0)
			var f := 0
			if ms < 80:                                # down it comes,
				at.y -= 22.0 * (1.0 - ms / 80.0)
			elif ms < 170:                             # and it is squashed, for a moment
				f = 1
			var late := ms - holds - i * EACH
			if late > 0:
				at.y += 0.0005 * late * late
				if late > 300:
					continue
			draw_texture_rect_region(sheet, Rect2(at.round() - FOOT, CELL), Rect2(Vector2(LETTERS.find(text[i]) * 2 + f, 0) * CELL, CELL))

	func goes() -> void:
		queue_free()


class Frost extends Sprite2D:
	## Where the butt of his spear meets the road the frost begins, and it runs out over all of it, and over the trees beside it; and when he falls it goes back there.
	const SPREADS := 130                               # ms: a drawing
	const THAWS := 190
	var began := -1
	var thaws_at := -1

	func _init() -> void:
		texture = Game.tex(SHEET % "frost")
		hframes = 3
		vframes = 2
		centered = false
		offset = Stage.PICTURE
		z_index = -9
		visible = false

	func spreads() -> void:
		began = Game.now()

	func thaws() -> void:
		thaws_at = Game.now()

	func stage() -> int:
		if began < 0:
			return -1
		if thaws_at >= 0:
			return frame if Game.now() - thaws_at < THAWS else mini(frame, 5 - (Game.now() - thaws_at) / THAWS)
		return mini(5, (Game.now() - began) / SPREADS)

	func _process(_dt: float) -> void:
		var s := stage()
		visible = s >= 0
		if visible:
			frame = s


class Gate extends Sprite2D:
	## The gate he was told to hold, and the wall it is in: frozen shut. It cracks as he falls, and thaws.
	var cracked := -1

	func _init() -> void:
		texture = Game.tex(SHEET % "gate")
		vframes = 3
		centered = false
		offset = Vector2(Stage.PICTURE.x, -16)         # (the wall's upper edge)
		z_index = -8

	func cracks() -> void:
		cracked = Game.now()

	func _process(_dt: float) -> void:
		if cracked >= 0:
			frame = 1 if Game.now() - cracked < 900 else 2


class Rime extends Node2D:
	## What of it is on a column.
	static func lies(parent: Node, foot: Vector2, kind: int) -> Rime:
		var c := Rime.new()
		c.position = foot + Vector2(0, 0.1)
		var p := Winters.picture("rime", Vector2i(19, 33), Vector2i(9, 33))
		p.frame = kind
		c.add_child(p)
		c.visible = false
		parent.add_child(c)
		return c

	func falls() -> void:
		if visible:
			visible = false
			Chips.fly(get_parent(), position, 6, 8.0, 30.0, 16.0)
