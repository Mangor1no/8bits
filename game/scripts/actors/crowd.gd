class_name Crowd
extends RefCounted
## What the fight with the Gloom Colossus is made of (gloom_colossus.gd; the pictures: art/src/handdrawn/colossus/things.py). The Eclipse Fields at noon, with the sun out, and a thousand small ones in hoods who are so
## afraid of the dark that they stand on one another. Whoever is struck off is a light and stays one, and the wheat under it is gold again; and whoever lands in the light isn't afraid any more.
## Field: the wheat, in the dark and in the light. Lights: they hang over it. Small: one of them. Hand: its hand on the ground, and the arm that they climb along. Print, Evening: where it will be. Sun: what it has for a
## head. Bubble: what it says. Count: how many are still in it. Once: a row of drawings.

const SHEET := "enemies/colossus-%s.png"
const PICTURES := ["field", "small", "sun", "hand", "mark", "thud", "plop", "print", "sheaf", "tuft", "free", "mote", "bubble", "glow", "count", "army"]
const STEP := 83                                       # ms: a drawing
const DOES := {"stand": [0, 2, 420], "run": [2, 4, 83], "daze": [6, 2, 260], "ball": [8, 4, 83], "push": [12, 2, 210], "cower": [14, 1, 100], "light": [15, 3, 83]}      # its drawings: the first, how many, ms
const LAND := Rect2(-68, 54, 376, 238)                 # where one of them lies
const SHEAVES := [Vector2(-60, 96), Vector2(301, 128), Vector2(-63, 246), Vector2(304, 272)]


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func pick(n: int, k: int) -> float:
	## From 0 to 1, always the same for these two.
	return fposmod(sin(n * 12.9898 + k * 78.233) * 43758.5453, 1.0)


class Field extends Node2D:
	## The wheat. What is gold in it is written in a mask, pixel by pixel.
	const WIND := 150                                  # ms: a drawing
	const GROWS := 420.0                               # ms: a pool of light
	const BRIGHT := 2600.0                             # ms: so long the light needs to the corners in the end
	const WIDEST := 640.0
	const SOWN := Rect2(-120, 0, 480, 352)             # what the mask covers: no pool of light reaches further
	const POOLS := [12.0, 19.0]                        # px, over the ground: that of one on its own, and of one who has held its foot
	var ground := Sprite2D.new()
	var army := Crowd.picture("army", Vector2i(800, 26), Vector2i(-Stage.PICTURE.x, 0))
	var mask := Image.create(int(SOWN.size.x), int(SOWN.size.y), false, Image.FORMAT_L8)
	var seen: ImageTexture
	var pools: Array = []                              # those that still grow: [where, how wide, since when, a number of its own, so far]
	var shapes := {}                                   # how a pool of light looks, in four steps: [its white, its shape]
	var dawn := -1
	var middle := Vector2(120, 200)
	var comes := -1                                    # since then they are on the horizon
	var sheaves: Array[Sprite2D] = []

	func _init() -> void:
		z_index = -8
		for r: float in POOLS:
			for n in 3:
				for k in 4:
					shapes[[r, n, k]] = _shape(r * (k + 1) / 4.0, r, n * 37)
		mask.fill(Color.BLACK)
		seen = ImageTexture.create_from_image(mask)
		ground.texture = Game.tex(Crowd.SHEET % "field")
		ground.region_enabled = true
		ground.region_rect = Rect2(0, 0, 800, 400)
		ground.centered = false
		ground.offset = Stage.PICTURE
		ground.material = ShaderMaterial.new()
		ground.material.shader = preload("res://shaders/wheat.gdshader")
		ground.material.set_shader_parameter("mask", seen)
		add_child(ground)
		army.visible = false
		add_child(army)

	static func _shape(r: float, whole: float, seed_: int) -> Array:
		var half := Vector2i(int(whole * 1.3) + 2, int(whole * 0.8) + 2)
		var is_ := Image.create(half.x * 2 + 1, half.y * 2 + 1, false, Image.FORMAT_LA8)
		for y in is_.get_height():
			for x in is_.get_width():
				var p := Vector2(x - half.x, (y - half.y) / 0.62)
				var d := p.length() / (r * (1.0 + 0.16 * sin(3.0 * p.angle() + seed_) + 0.1 * sin(5.0 * p.angle() + seed_ * 2.0)))
				is_.set_pixel(x, y, Color.WHITE if d < 0.84 or d < 1.0 and (x + y) % 2 == 0 else Color(1, 1, 1, 0))
		var white := Image.create(is_.get_width(), is_.get_height(), false, Image.FORMAT_L8)
		white.fill(Color.WHITE)
		return [white, is_, half]

	func gold() -> int:
		## So many pixels of it.
		var n := 0
		for b in mask.get_data():
			n += int(b > 127)
		return n

	func lit(p: Vector2) -> bool:
		## It is light there.
		var q := (p - SOWN.position).floor()
		return SOWN.has_point(p) and mask.get_pixel(int(q.x), int(q.y)).r8 > 127 or dawn >= 0 and ((p - middle) / Vector2(1, 0.8)).length() < wide() - 9.0

	func wide() -> float:
		return -20.0 if dawn < 0 else WIDEST * clampf((Game.now() - dawn) / BRIGHT, 0.0, 1.0)

	func darkest(near: Vector2, most := 96.0) -> Vector2:
		## A place not far from there where it is still dark.
		var best := near
		var least := INF
		for i in 14:
			var p := (near + Lesson.toward(randf() * TAU) * sqrt(randf()) * most).clamp(Vector2(Stage.LEFT + 8, 34), Vector2(Stage.RIGHT - 8, 298))
			var good := near.distance_to(p) * 0.012
			for q: Vector2 in [Vector2.ZERO, Vector2(10, 0), Vector2(-10, 0), Vector2(0, 6), Vector2(0, -6)]:
				good += 1.0 if lit(p + q) else 0.0
			for q: Array in pools:
				good += 2.0 if ((p - Vector2(q[0])) / Vector2(1, 0.62)).length() < float(q[1]) else 0.0
			if good < least:
				least = good
				best = p
		return best.round()

	func warms(at: Vector2, r: float) -> void:
		pools.append([at.round(), r, Game.now(), randi() % 3, 0.0])

	func dawns(at: Vector2) -> void:
		dawn = Game.now()
		middle = at.round()
		ground.material.set_shader_parameter("middle", middle)

	func _process(_dt: float) -> void:
		var t := Game.now()
		ground.material.set_shader_parameter("turn", t / WIND % 6)
		ground.material.set_shader_parameter("wide", wide())
		var changed := false
		for q: Array in pools:
			var k := minf(1.0, ceilf((t - int(q[2])) / GROWS * 4.0) / 4.0)
			if k > float(q[4]):
				q[4] = k
				changed = true
				var s: Array = shapes[[q[1], q[3], roundi(k * 4.0) - 1]]
				var at := Vector2i(q[0]) - Vector2i(s[2]) - Vector2i(SOWN.position)
				var under := maxi(0, 25 - at.y)        # (not the sky)
				mask.blit_rect_mask(s[0], s[1], Rect2i(0, under, s[0].get_width(), s[0].get_height() - under), at + Vector2i(0, under))
		pools = pools.filter(func(q: Array) -> bool: return float(q[4]) < 1.0)
		if changed:
			seen.update(mask)
		for i in sheaves.size():
			sheaves[i].frame = (t + i * 300) / 700 % 2 + (2 if lit(sheaves[i].position + Vector2(0, 3)) else 0)
		army.visible = comes >= 0
		if comes >= 0:
			army.frame = mini(3, (t - comes) / 420)


class Lights extends Node2D:
	## Whoever isn't afraid any more hangs over the field, and it is light under them.
	const FLIES := 760.0
	const MOST := 120
	var all: Array = []                                # [from, to, since, how much light it is, a number of its own]
	var field: Field
	var sheet := Game.tex(Crowd.SHEET % "mote")

	func _init() -> void:
		z_index = 15

	func goes(from: Vector2, wide: float, to := Vector2.INF, late := 0) -> void:
		all.append([from.round(), field.darkest(Vector2(from.x, from.y)) if to == Vector2.INF else to, Game.now() + late, wide, randi() % 1000])

	func _process(_dt: float) -> void:
		var t := Game.now()
		for m: Array in all:
			if float(m[3]) > 0.0 and t - int(m[2]) >= FLIES:
				field.warms(m[1], m[3])
				m[3] = 0.0
		if all.size() > MOST:
			all = all.slice(all.size() - MOST)
		queue_redraw()

	func place(m: Array) -> Vector2:
		var k := clampf((Game.now() - int(m[2])) / FLIES, 0.0, 1.0)
		var e := k * k * (3.0 - 2.0 * k)
		var hangs := Vector2(m[1]) + Vector2(0, -16.0 - 8.0 * Crowd.pick(m[4], 1) + 1.6 * sin(Game.now() / 420.0 + int(m[4])))
		return (Vector2(m[0]).lerp(hangs, e) + Vector2(7.0 * sin(k * 7.0 + int(m[4])) * (1.0 - k), -26.0 * 4.0 * e * (1.0 - e) * 0.6)).round()

	func _draw() -> void:
		for m: Array in all:
			var ms := Game.now() - int(m[2])
			if ms < 0:
				continue
			var i: int = 2 if ms < FLIES else [0, 1, 0, 2, 1, 0, 0, 0][(ms / 190 + int(m[4])) % 8]
			draw_texture_rect_region(sheet, Rect2(place(m) - Vector2(5, 5), Vector2(11, 11)), Rect2(i * 11, 0, 11, 11))


class Small extends Actor:
	## One of the thousand. It holds a foot of the giant; it falls, and holds its head; and it runs home, for it is afraid alone. A blow lets it go; and so does the light, if it stands in it long enough to notice.
	enum { HOLDS, FALLS, DAZED, HOME, ROUND, LIGHT }
	const FAST := 109.0                                # px a second
	const NOTICES := 340.0                             # ms: so long it has to stand in the light,
	const AT_WORK := 3200.0                            # and with its hands full longer
	var it: GloomColossus
	var who := 0
	var does := DAZED
	var since := Game.now()
	var act := "daze"
	var side := 0                                      # the foot it holds,
	var slot := 0                                      # and where
	var from := Vector2.ZERO                           # it falls: from there,
	var top := 0.0                                     # so high,
	var to := Vector2.ZERO
	var arc := 0.0                                     # over an arc so high,
	var long := 400                                    # ms
	var tips := 0.0                                    # or it goes over with the whole tower: so far up in it it stood
	var harms := ""                                    # and who stands there is hurt so much (HARM)
	var ring: Boss.Marker
	var dazed := 1300                                  # ms
	var warm := 0.0
	var angle := 0.0                                   # its place in the round,
	var of_ring := false                               # if it was in it;
	var held := false                                  # or it has held a foot
	var up := 0.0

	static func one(it_: GloomColossus, at: Vector2, does_: int) -> Small:
		var s := Small.new()
		s.it = it_
		s.who = it_.many
		it_.many += 1
		s.position = at.round()
		s.does = does_
		s.add_to_group("small")
		it_.get_parent().add_child(s)
		return s

	static func falls(it_: GloomColossus, from_: Vector2, top_: float, to_: Vector2, long_: int, arc_ := 0.0, late := 0) -> Small:
		var s := one(it_, from_, FALLS)
		s.from = from_
		s.top = top_
		s.to = to_.clamp(Crowd.LAND.position, Crowd.LAND.end).round()
		s.long = long_
		s.arc = arc_
		s.since += late
		s.act = "ball"
		s._stands()
		return s

	func _ready() -> void:
		make_sprite(Game.tex(Crowd.SHEET % "small"), Vector2i(18, 18), Vector2i(9, 15), Vector2i(9, 4))
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 6.0
		dir = randi() % 8
		_stands()
		_drawn()

	func free_() -> bool:
		## It is on its own, down in the wheat.
		return does == DAZED or does == HOME or does == ROUND

	func _does(what: int, how: String) -> void:
		does = what
		since = Game.now()
		act = how
		if free_() and not is_in_group("foe"):
			add_to_group("foe")
		elif not free_() and is_in_group("foe"):
			remove_from_group("foe")

	func _stands() -> void:
		if free_() and not is_in_group("foe"):
			add_to_group("foe")

	func take_hit(_dmg: int, _at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if free_():
			it.let_go(self)

	func lights(wide: float) -> void:
		## It straightens up, its hood falls back, and it is a light.
		_does(LIGHT, "light")
		dead = true
		remove_from_group("small")
		if is_instance_valid(ring):
			ring.queue_free()
		flash_until = 0
		var at := position + Vector2(0, -8 - up)
		it.lights.goes(at, wide, Vector2.INF, 200)
		Crowd.Once.plays(get_parent(), "free", Vector2i(32, 32), Vector2i(16, 22), position + Vector2(0, -up), 55).z_index = 14

	func red() -> Small:
		## Whoever stands there gets it on the head.
		harms = "sow"
		ring = Boss.Marker.new()
		ring.mark(to, GloomColossus.PLOP)
		ring.z_index = -2
		get_parent().add_child(ring)
		return self

	func rolls(to_: Vector2, long_: int, arc_: float, dazed_: int) -> void:
		## It goes on from where it is.
		_does(FALLS, "ball")
		from = position
		to = to_.clamp(Crowd.LAND.position, Crowd.LAND.end).round()
		top = 0.0
		up = 0.0
		tips = 0.0
		arc = arc_
		long = long_
		dazed = dazed_
		red()

	func calls_off() -> void:
		if is_instance_valid(ring):
			ring.queue_free()
		queue_free()

	func _walk(at: Vector2, fast: float, dt: float) -> bool:
		## -> it is there
		var by := at - position
		var there := by.length() <= fast * dt + 0.5
		position = at if there else position + by.normalized() * Vector2(1, 0.8) * fast * dt
		if by.length() > 2.0:
			dir = Actor.dir8(by)
		return there

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		var hero := Lesson.hero_of(self)
		if it == null or not is_instance_valid(it):
			queue_free()
			return
		match does:
			HOLDS:
				var foot := it.foot(side)
				var place := foot + Vector2.from_angle(TAU * (slot + 0.5) / GloomColossus.BASE) * Vector2(14, 8)
				if _walk(place, 142.0, dt):
					act = "push"
					dir = Actor.dir8(foot - place)
				else:
					act = "run"
			FALLS:
				var k := clampf(float(ms) / long, 0.0, 1.0)
				if tips > 0.0:                         # with the whole tower, faster and faster
					var a := lerpf(0.44, PI / 2.0, k * k)
					position = from.lerp(to, sin(a))
					up = tips * cos(a) + 4.0 * sin(k * PI) * Crowd.pick(who, 3)
				else:
					position = from.lerp(to, k)
					up = top * (1.0 - k * k) + arc * 4.0 * k * (1.0 - k)
				if is_instance_valid(ring):
					ring.progress = k
				if k >= 1.0:
					up = 0.0
					position = to
					if is_instance_valid(ring):
						ring.land()
						if hero and not hero.dead and ring.holds(hero.global_position):
							it.hurts(hero, harms, position)
						ring.get_tree().create_timer(0.1).timeout.connect(ring.queue_free)
						Crowd.Once.plays(get_parent(), "plop", Vector2i(64, 48), Vector2i(32, 30), position, 66)
					_does(DAZED, "daze")
			DAZED:
				if ms >= dazed:
					_does(HOME, "run")
			HOME:
				if _walk(it.home(position), FAST, dt):
					it.takes_in(self)
					queue_free()
					return
			ROUND:
				if it.state != "rounds":               # there is nobody any more to hold on to
					dazed = 500 + randi() % 500
					_does(DAZED, "daze")
				else:
					var there := _walk(it.ring_at(angle), 166.0 if it.closing() else 237.0, dt)
					act = "push" if there or it.closing() else "run"
					if hero and act == "push":
						dir = Actor.dir8(hero.global_position - position)
			LIGHT:
				if ms >= STEP * 3:
					queue_free()
					return
		if does == DAZED or does == HOME or does == HOLDS and it.here():
			warm = warm + dt * 1000.0 if it.field.lit(position) else 0.0
			if warm >= (AT_WORK if does == HOLDS else NOTICES):        # it is light here. It isn't afraid any more
				it.let_go(self, false)
		if hero and hero.dead and does == ROUND:
			_does(HOME, "run")

	func _process(_dt: float) -> void:
		_drawn()

	func _drawn() -> void:
		var d: Array = Crowd.DOES[act]
		var ms := maxi(0, Game.now() - since + (who * 97 if act != "light" else 0))
		var i := ms / int(d[2])
		set_frame(dir + 8 * (who % 3), int(d[0]) + (mini(i, int(d[1]) - 1) if act == "light" else i % int(d[1])))
		sprite.position.y = -roundf(up)
		visible = Game.now() >= since or does != FALLS
		shadow.visible = does != LIGHT


class Hand extends Actor:
	## Its hand, made of whoever has climbed out along its arm. It is there to be struck, too. Then it falls apart, and all of them run home.
	const PALM := 29.0                                 # px, over the ground, as it is drawn (things.py)
	const FINGERS := [[-50, 88.0], [-17, 104.0], [17, 104.0], [50, 88.0]]
	const THUMB := [100, 62.0]
	const THICK := 9.0
	enum { UP, COMES, LIES, SLIDES }
	var it: GloomColossus
	var way := 0
	var which := 0                                     # 0 its right one, 1 its left one
	var does := COMES
	var since := Game.now()
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var top := 0.0
	var up := 0.0
	var long := 166

	static func comes(it_: GloomColossus, from_: Vector2, top_: float, to_: Vector2, way_: int, which_: int) -> Hand:
		var h := Hand.new()
		h.it = it_
		h.from = from_
		h.top = top_
		h.to = to_.round()
		h.way = way_
		h.which = which_
		h.position = from_
		h.add_to_group("hand")
		it_.get_parent().add_child(h)
		return h

	func _ready() -> void:
		sprite = Crowd.picture("hand", Vector2i(240, 156), Vector2i(120, 86))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		high = 4.0
		z_index = -1                                   # it lies flat on the ground: whoever stands between its fingers stands before it
		_physics_process(0.0)

	static func reaches(way_: int, which_: int) -> Array:
		var out := []
		for f: Array in FINGERS:
			out.append([way_ * 45 + int(f[0]), f[1]])
		out.append([way_ * 45 + int(THUMB[0]) * (-1 if which_ == 0 else 1), THUMB[1]])
		return out

	static func holds(p: Vector2, at: Vector2, way_: int, which_: int) -> bool:
		## It is under the hand. (Between two fingers it isn't.)
		var q := (p - at) / Vector2(1, Lesson.FLAT)
		if q.length() <= PALM:
			return true
		for f: Array in reaches(way_, which_):
			var a := Vector2.from_angle(deg_to_rad(f[0]))
			if Geometry2D.get_closest_point_to_segment(q, Vector2.ZERO, a * (float(f[1]) - THICK)).distance_to(q) <= THICK:
				return true
		return false

	func nearest(at: Vector2) -> Vector2:
		var by := (at - position) / Vector2(1, Lesson.FLAT)
		return position + by.limit_length(PALM) * Vector2(1, Lesson.FLAT)

	func lies() -> void:
		does = LIES
		since = Game.now()
		position = to
		up = 0.0
		if not is_in_group("foe"):
			add_to_group("foe")

	func slides(to_: Vector2, long_: int) -> void:
		does = SLIDES
		since = Game.now()
		from = position
		to = to_.round()
		long = long_

	func take_hit(dmg: int, at: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		flash_until = Game.now() + 66
		it.hand_struck(self, dmg, at, tier)

	func falls_apart() -> void:
		## The ones it was made of sit there, and hold their heads.
		if dead:
			return
		dead = true
		remove_from_group("foe")
		remove_from_group("hand")
		for f: Array in reaches(way, which):
			var n := 3 if float(f[1]) > 70.0 else 2
			for j in n:
				var r := lerpf(32.0, float(f[1]) - 6.0, float(j) / maxf(1.0, n - 1.0))
				var at := position + Lesson.toward(deg_to_rad(f[0])) * r
				var s := Small.falls(it, at, 5.0, at + Lesson.toward(deg_to_rad(f[0])) * 6.0, 200, 9.0)
				s.dazed = 700 + randi() % 700
		queue_free()

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		var k := clampf(float(ms) / long, 0.0, 1.0)
		match does:
			COMES:
				position = from.lerp(to, k)
				up = top * (1.0 - k * k)
			SLIDES:
				position = from.lerp(to, k * k)
		sprite.position.y = -roundf(up)
		sprite.frame = (way + 8 * which) * 3 + (0 if does == COMES or does == UP else 1 if ms < 170 and does == LIES else 2)
		sprite.material.set_shader_parameter("amount", 1.0 if Game.now() < flash_until else 0.0)


class Arm extends Node2D:
	## From its wrist to where its hand is, one behind the other: they climb out along it.
	const APART := 6.5                                 # px: two of them
	const SAGS := 0.16
	var it: GloomColossus
	var hand: Hand
	var which := 0
	var back := -1                                     # since then they are on their way home
	var there := Vector2.ZERO
	var sheet := Game.tex(Crowd.SHEET % "small")

	static func of(it_: GloomColossus, hand_: Hand) -> Arm:
		var a := Arm.new()
		a.it = it_
		a.hand = hand_
		a.which = hand_.which
		a.add_to_group("arm")
		it_.get_parent().add_child(a)
		return a

	func calls_off() -> void:
		queue_free()

	func _process(_dt: float) -> void:
		if is_instance_valid(hand) and not hand.dead:
			there = hand.position + Vector2(0, -hand.up - 6.0)
			position = Vector2(hand.position.x, hand.position.y - 5.0).round()        # (among the others, where its hand is)
		elif back < 0:
			back = Game.now()
		if back >= 0 and Game.now() - back > 240 or not it.sprite.visible:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var a := it.wrist(which) - position
		var b := there - position
		var k := 1.0 if back < 0 else 1.0 - (Game.now() - back) / 240.0
		var far := a.distance_to(b)
		var n := int(far / APART)
		var goes := fposmod(Game.now() / 46.0, APART) / APART if back < 0 else 0.0
		var rows := []
		for i in n:
			var u := (i + goes) / maxf(1.0, n)
			if u > k:
				continue
			var p := a.lerp(b, u) + Vector2(0, -far * SAGS * 4.0 * u * (1.0 - u))
			var aside := (b - a).normalized().orthogonal() * (5.5 - 1.5 * u)
			rows.append([p.round(), i])
			rows.append([(p - aside).round(), i + 40])
			if u < 0.6:                                # (it is thicker where it leaves its body)
				rows.append([(p + aside).round(), i + 80])
		for r: Array in rows:
			var i: int = r[1]
			var row := (6 if Crowd.pick(i, 5) < 0.7 else 2) + 8 * (i % 3)
			draw_texture_rect_region(sheet, Rect2(Vector2(r[0]) - Vector2(9, 9), Vector2(18, 14)), Rect2(0, row * 18, 18, 14))


class Print extends Sprite2D:
	## Where its hand will be.
	var way := 0
	var which := 0
	var progress := 0.0
	var landed_at := -1

	static func of(parent: Node, at: Vector2, way_: int, which_: int) -> Print:
		var p := Print.new()
		Crowd.dress(p, "mark", Vector2i(240, 156), Vector2i(120, 86))
		p.position = at.round()
		p.position.y += posmod(int(p.position.x + p.position.y), 2)        # (where two of them lie on each other their dots are the same)
		p.way = way_
		p.which = which_
		p.z_index = -2
		p.add_to_group("print")
		parent.add_child(p)
		p._process(0.0)
		return p

	func holds(p: Vector2) -> bool:
		return Hand.holds(p, position, way, which)

	func land() -> void:
		landed_at = Game.now()

	func calls_off() -> void:
		queue_free()

	func _process(_dt: float) -> void:
		frame = (way + 8 * which) * 5 + (4 if landed_at >= 0 else clampi(ceili(progress * 4.0) - 1, 0, 3))
		if landed_at >= 0 and Game.now() - landed_at > 60:
			queue_free()


class Evening extends Sprite2D:
	## Its shadow, longer than it is tall: it goes round to where Lio is, and stays there; and then it falls into it.
	var way := Vector2.RIGHT                           # over the ground

	static func of(parent: Node, at: Vector2) -> Evening:
		var e := Evening.new()
		e.texture = Game.tex(Crowd.SHEET % "count")        # (any will do: the shader draws)
		e.region_enabled = true
		e.region_rect = Rect2(0, 0, 460, 292)
		e.centered = false
		e.offset = Vector2(-230, -146)
		e.position = at.round()
		e.z_index = -3
		e.material = ShaderMaterial.new()
		e.material.shader = preload("res://shaders/evening.gdshader")
		e.material.set_shader_parameter("far", GloomColossus.TALL)
		e.material.set_shader_parameter("broad", GloomColossus.FALLS)
		e.add_to_group("print")
		parent.add_child(e)
		e._process(0.0)
		return e

	func calls_off() -> void:
		queue_free()

	func _process(_dt: float) -> void:
		material.set_shader_parameter("way", way)


class Trodden extends Sprite2D:
	## Where it has stood. The wheat stands up again.
	const LIES := 5200                                 # ms
	const MOST := 12
	var field: Field
	var born := Game.now()

	static func by(parent: Node, field_: Field, at: Vector2) -> Trodden:
		var all := parent.get_tree().get_nodes_in_group("trodden")
		if all.size() >= MOST:
			all[0].born = mini(all[0].born, Game.now() - LIES)
		var p := Trodden.new()
		Crowd.dress(p, "print", Vector2i(104, 68), Vector2i(52, 34))
		p.field = field_
		p.position = at.round()
		p.z_index = -7
		p.add_to_group("trodden")
		parent.add_child(p)
		return p

	func _process(_dt: float) -> void:
		var ms := Game.now() - born - LIES
		frame = clampi(1 + ms / 260 if ms >= 0 else 0, 0, 2) + (3 if field.lit(position) else 0)
		if ms > 520:
			queue_free()


class Sun extends Actor:
	## What it has for a head. It lies in the wheat, and they carry it to where they will stand again.
	var it: GloomColossus
	var up := 0.0
	var struck_at := -10000

	func _ready() -> void:
		sprite = Crowd.picture("sun", Vector2i(72, 64), Vector2i(36, 46))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		shadow = Actor.make_shadow(Vector2i(25, 9))
		add_child(shadow)
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		_process(0.0)

	func _process(_dt: float) -> void:
		var t := Game.now()
		var ms := t - struck_at
		sprite.position.y = -roundf(up)
		sprite.frame = t / 125 % 6 if up > 2.0 else 10 + ms / STEP if ms < STEP * 3 else 6 + t / 167 % 4


class Bubble extends Sprite2D:
	## What it says.
	var born := Game.now()
	var holds := 900

	static func over(parent: Node, at: Vector2, holds_ := 900) -> Bubble:
		var b := Bubble.new()
		Crowd.dress(b, "bubble", Vector2i(24, 20), Vector2i(9, 18))
		b.position = at.clamp(Vector2(Stage.LEFT + 12, 24), Vector2(Stage.RIGHT - 18, 290)).round()
		b.holds = holds_
		b.z_index = 16
		parent.add_child(b)
		return b

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		frame = 0 if ms < 70 else 3 if ms > holds else 1 + ms / 260 % 2
		if ms > holds + 70:
			queue_free()


class Glow extends Sprite2D:
	## Somebody in there has a light.
	func _init() -> void:
		Crowd.dress(self, "glow", Vector2i(32, 36), Vector2i(16, 18))
		z_index = 3

	func _process(_dt: float) -> void:
		frame = Game.now() / 110 % 4


class Count extends Node2D:
	## How many of them are still in it.
	var it: GloomColossus
	var shown := 1000.0
	var sheet := Game.tex(Crowd.SHEET % "count")

	func _init() -> void:
		z_index = 17
		position = Vector2(220, 5)

	func _process(dt: float) -> void:
		visible = it.field.comes < 0                   # (then nobody counts any more)
		var n := ceilf(1000.0 * it.hp / it.max_hp) if not it.ending else 0.0
		shown = move_toward(shown, n, maxf(30.0, absf(shown - n) * 5.0) * dt)
		queue_redraw()

	func _draw() -> void:
		var text := str(ceili(shown))
		draw_texture_rect_region(sheet, Rect2(-12, 0, 10, 11), Rect2(100, 0, 10, 11))
		for i in text.length():
			draw_texture_rect_region(sheet, Rect2(i * 6 - 2, 0, 10, 11), Rect2(int(text[i]) * 10, 0, 10, 11))


class Tuft extends Sprite2D:
	## Wheat before somebody's feet.
	var of: Node2D
	var field: Field
	var at := Vector2.ZERO

	static func before(of_: Node2D, field_: Field, at_ := Vector2.ZERO) -> Tuft:
		var t := Tuft.new()
		Crowd.dress(t, "tuft", Vector2i(16, 8), Vector2i(8, 6))
		t.of = of_
		t.field = field_
		t.at = at_
		of_.add_child(t)
		return t

	static func middle(y: float) -> float:
		## The track (fields.py).
		return 118.0 + 13.0 * sin((y - 20.0) / 62.0) - 5.0 * sin(y / 27.0)

	func _process(_dt: float) -> void:
		position = at
		var p := of.global_position + at
		var a: Actor = of as Actor
		visible = p.y > 32.0 and absf(p.x - middle(p.y)) > 9.0 + (p.y - 25.0) * 0.034 and (a == null or a.sprite.position.y >= 0.0)
		frame = absi((Game.now() / 260 + int(p.x) / 9) % 4 - 1) % 3 + (3 if field.lit(p) else 0)


class Once extends Sprite2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := 66
	var row := 0

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, step_: int, row_ := 0) -> Once:
		var o := Once.new()
		Crowd.dress(o, name, cell, foot)
		o.position = at.round()
		o.step = step_
		o.row = row_
		o.frame = row_ * o.hframes
		parent.add_child(o)
		return o

	func _process(_dt: float) -> void:
		var i := (Game.now() - born) / step
		if i >= hframes:
			queue_free()
		else:
			frame = row * hframes + i
