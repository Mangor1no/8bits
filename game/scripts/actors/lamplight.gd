class_name Lamplight
extends RefCounted
## What the fight with the Shadows of Despair is made of (shadows_of_despair.gd; the pictures: art/src/handdrawn/despair/things.py). A shadow falls away from the light, always: so he who
## carries the light sees nothing but backs. On this square there is one light, his lantern, and a blow sends it sliding over the stones.
## Shade: what somebody throws who stands in the light. Square: the stones, and what lies on them. Lamp: his lantern. Hand: it comes up where all is black. Eyes: they are there, too.
## Townsman: one of those whom he knows. Round: they go round the light, six of them, or ten, and those let nothing out. Bit: a little light, on its way back. Scarf: it hangs in the air where
## she will come. Moths: they keep their backs to the light, and so they never get away from it. Leaf: a torn page.

const SHEET := "enemies/despair-%s.png"
const PICTURES := ["floor", "folk", "lantern", "hand", "moth", "glow", "puff", "slash", "page", "word"]
const LETTERS := "ABCDEFGHIKLMNOPRSTUVWY.,?'"
const LONG := [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1]
enum { THEIRS, HIS, INK }                              # who says it: the shadows, he, or the Book
enum { LIT, ASLEEP, WAKES, AWAKE, NIGHT }              # what it is like where somebody stands
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const STONES := Rect2(Stage.LEFT + 8, 42, Stage.BROAD - 16, 256)     # where somebody can stand
const RED := [Color8(0x4E, 0x12, 0x20), Color8(0x8A, 0x1E, 0x2A), Color8(0xC4, 0x30, 0x34), Color8(0xEE, 0x5A, 0x48)]    # the scarf's


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var sheet := Game.tex(SHEET % name)
	if s.texture != sheet:
		s.texture = sheet
		s.frame = 0
		s.hframes = sheet.get_width() / cell.x
		s.vframes = sheet.get_height() / cell.y
		s.centered = false
		s.offset = -Vector2(foot)
	return s


static func far(a: Vector2, b: Vector2) -> float:
	## Over the ground, as it lies.
	return ((a - b) / GROUND).length()


static func toward(angle: float) -> Vector2:
	return Vector2.from_angle(angle) * GROUND


static func goes(from: Vector2, to: Vector2, px: float) -> Vector2:
	## So many px over the ground nearer to it.
	return from + ((to - from) / GROUND).limit_length(px) * GROUND


static func puff(parent: Node, at: Vector2) -> void:
	## A blow goes through her as through smoke.
	var o := Dunes.Once.new()
	dress(o, "puff", Vector2i(32, 26), Vector2i(16, 13))
	o.position = at.round()
	o.z_index = 2
	o.step = 66
	parent.add_child(o)


static func say(parent: Node, at: Vector2, what: String, who := THEIRS, holds := 1100) -> void:
	Words.say(parent, at, what, who, holds)


class Shade extends RefCounted:
	## What he throws who stands in the light: a band, away from it, as wide as he is and wider and wider. The nearer he stands to it, the larger it is.
	var at := Vector2.ZERO                             # where he stands
	var half := 7.0                                    # px over the ground: half as wide as he is
	var wakes := 0.0                                   # 0: it sleeps; to 1: it is about to wake; 1: it is awake
	var move := "shadow"                               # and does this
	var huge := false                                  # it is hers, and she stands right at the light: it takes many more hands
	var hand_at := 0

	func holds(p: Vector2, lamp: Vector2) -> bool:
		var q := (p - lamp) / GROUND
		var b := (at - lamp) / GROUND
		var far_ := maxf(1.0, b.length())
		var along := q.dot(b / far_)
		return along > far_ and absf(q.cross(b / far_)) * far_ < half * along


class Square extends Sprite2D:
	## The stones, and the light on them. Where it doesn't get, somebody takes hold of Lio.
	const BITES := 620                                 # ms: so long he can stand there
	const EASES := 190.0                               # px a second, as it grows and shrinks
	var it: Despair
	var lamp: Lamp
	var shades: Array[Shade] = []
	var his := Shade.new()                             # Lio has a shadow, too
	var wide := 0.0
	var dark_since := -1
	var dark_at := 0
	var grey := 0.0
	var dawn := -1000.0
	var greys := -1                                    # since then the other light grows
	var dawns := -1

	func _init() -> void:
		texture = Game.tex(SHEET % "floor")
		region_enabled = true
		region_rect = Rect2(0, 0, 800, 400)
		centered = false
		offset = Stage.PICTURE
		z_index = -9
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/lamplight.gdshader")
		his.half = 4.0

	func look(p: Vector2) -> int:
		var res := LIT
		for s in shades:
			if s.holds(p, lamp.position):
				res = maxi(res, AWAKE if s.wakes >= 1.0 else WAKES if s.wakes > 0.0 else ASLEEP)
		return NIGHT if res < AWAKE and Lamplight.far(p, lamp.position) > wide + 4.0 else res

	func _physics_process(_dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if hero == null or hero.dead or it.dead or it.ending:
			return
		var t := Game.now()
		var at := hero.global_position
		for s in shades:
			if s.wakes >= 1.0 and s.holds(at, lamp.position):
				it.harms(hero, s.move, at + (s.at - at).normalized() * 6.0)
				break
		if not it.hunting() and Lamplight.far(at, lamp.position) > wide + 4.0:
			if dark_since < 0:
				dark_since = t
			elif t - dark_since >= BITES and it.harms(hero, "night", at + (at - lamp.position).normalized() * 6.0):
				dark_since = t                         # (and it throws him back to the light)
		else:
			dark_since = -1

	func _process(dt: float) -> void:
		var t := Game.now()
		wide = move_toward(wide, it.light(), EASES * dt)
		if greys >= 0:
			grey = minf(680.0, (t - greys) * 0.92)
		if dawns >= 0:
			dawn = -130.0 + (t - dawns) * 0.33             # (from the upper left corner of the picture)
		var hero := Lesson.hero_of(self)
		var all := shades.duplicate()
		if hero and lamp.position.distance_to(hero.global_position) > 5.0:
			his.at = hero.global_position
			all.append(his)
		var folk: Array[Vector4] = []
		for s: Shade in all:
			folk.append(Vector4(s.at.x, s.at.y, s.half, s.wakes))
		var n := mini(28, folk.size())
		folk.resize(28)
		var now := {"lamp": lamp.position.round(), "wide": maxf(0.0, wide + [0.0, 2.0, -1.0, 3.0, 1.0, -2.0][t / 110 % 6] * minf(1.0, wide / 60.0)), "folk": folk, "n": n, "grey": grey, "dawn": dawn}
		for k in now:
			material.set_shader_parameter(k, now[k])
		if not it.ending:
			_hands(hero, t)

	func _hands(hero: Hero, t: int) -> void:
		for s in shades:
			if s.wakes < 1.0 or t < s.hand_at:
				continue
			if t - s.hand_at > 400:                    # it has just got up: they come up along it, one after another
				for i in 52 if s.huge else 15:
					Hand.comes(self, Vector2.ZERO, s, 10.0 + i * 6.0 if s.huge else 16.0 + i * 19.0, sin(i * 2.4) * 0.92 if s.huge else [-0.5, 0.5, 0.0][i % 3], i * (5 if s.huge else 15))
			else:
				for i in 6 if s.huge else 1:
					Hand.comes(self, Vector2.ZERO, s, randf_range(14.0, 300.0), randf_range(-0.8, 0.8))
			s.hand_at = t + 105
		if hero == null or it.hunting() or t < dark_at:
			return
		dark_at = t + 60
		var at := hero.global_position + Lamplight.toward(randf() * TAU) * randf_range(13.0, 34.0)
		if Lamplight.far(at, lamp.position) > wide + 9.0 and STONES.has_point(at):
			Hand.comes(self, at)


class Hand extends Sprite2D:
	## It comes up where all is black, feels about, and closes on nothing.
	const CELL := Vector2i(26, 40)
	const FOOT := Vector2i(13, 35)
	const COMES := 60                                  # ms: a drawing, as it comes up, and goes down
	const FEELS := 380
	var square: Square
	var shade: Shade                                   # it stands in this one's shadow, and goes with it,
	var along := 0.0                                   # px over the ground from him,
	var aside := 0.0                                   # and so far to the side of its middle, -1 to 1
	var row := randi() % 3
	var born := 0

	static func comes(square_: Square, at: Vector2, shade_: Shade = null, along_ := 0.0, aside_ := 0.0, late := 0) -> void:
		var h := Hand.new()
		h.square = square_
		h.shade = shade_
		h.along = along_
		h.aside = aside_
		h.born = Game.now() + late
		h.position = at.round()
		h.visible = false
		Lamplight.dress(h, "hand", CELL, FOOT)
		h.add_to_group("hands")
		square_.get_parent().add_child(h)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		if shade and shade.wakes < 1.0 and ms < COMES * 2 + FEELS:
			born -= COMES * 2 + FEELS - ms             # it sleeps again
			ms = COMES * 2 + FEELS
		var f := ms / COMES if ms < COMES * 2 else 2 + (ms / 95 + row) % 3 if ms < COMES * 2 + FEELS else 5 + (ms - COMES * 2 - FEELS) / COMES
		if f > 6:
			queue_free()
			return
		visible = true
		frame = row * 7 + f
		if shade:
			var b := (shade.at - square.lamp.position) / GROUND
			var far_ := maxf(1.0, b.length())
			var u := b / far_
			position = (square.lamp.position + (u * (far_ + along) + u.orthogonal() * aside * shade.half * (far_ + along) / far_) * GROUND).round()
			visible = STONES.has_point(position)


class Eyes extends Node2D:
	## Somebody looks at him out of the dark.
	const EMBER := [Color8(0xE8, 0x7A, 0x30), Color8(0x8A, 0x34, 0x22)]
	var square: Square
	var there: Array[Vector2] = []

	func _init() -> void:
		z_index = -7
		for j in 9:
			for i in 20:                               # (all over the square)
				if (i * 5 + j) % 3:
					there.append(Vector2(Stage.LEFT + 2 + i * 33 + (j % 2) * 14 + (i * 7 + j * 5) % 9, 50 + j * 28 + (i * 11 + j * 3) % 13))

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var hero := Lesson.hero_of(self)
		var t := Game.now()
		if hero == null or square.grey > 0.0:
			return
		for i in there.size():
			var p := there[i]
			var beat := (t / 90 + i * 37) % 61
			if beat < 3:
				continue
			var black := Lamplight.far(p, square.lamp.position) > square.wide + 12.0
			for s in square.shades:
				black = black or s.wakes >= 1.0 and s.holds(p, square.lamp.position)
			if not black:
				continue
			var to := (hero.global_position - p).normalized()
			p = (p + Vector2(roundf(to.x), roundf(to.y))).round()
			for x in [-2, 2]:
				draw_rect(Rect2(p + Vector2(x, 0), Vector2.ONE), EMBER[int(beat < 6)])


class Lamp extends Actor:
	## His lantern. It stands on the stones; a blow sends it sliding, and it burns on. Nobody looks at it. She doesn't, either: so she never sees it come.
	const CELL := Vector2i(24, 28)
	const FOOT := Vector2i(12, 23)
	const SETS_OFF := 205.0                            # px a second, over the ground
	const SLOWS := 200.0                               # and so much less, each second
	const ROOM := Rect2(Stage.LEFT + 26, 62, Stage.BROAD - 52, 222)
	const AIMS := 0.42                                 # so nearly at her (radians) is at her
	const NEAR := 14.0                                 # px over the ground: then its light goes through her
	var it: Despair
	var way := Vector2.ZERO                            # over the ground
	var fast := 0.0
	var at_her := false
	var low := false
	var grey := false
	var shut := false                                  # they stand round it: nobody gets at it

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "lantern"), CELL, FOOT, Vector2i(11, 5))
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 9.0
		add_to_group("foe")

	func shuts(on: bool) -> void:
		shut = on
		if on and is_in_group("foe"):
			remove_from_group("foe")
		elif not on and not is_in_group("foe") and not it.ending:
			add_to_group("foe")

	func take_hit(_dmg: int, from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if shut or it.ending:
			return
		var hero := Lesson.hero_of(self)
		var to := (position - from) / GROUND
		flash_until = Game.now() + 50
		slides(to if to.length() > 3.0 or hero == null else Vector2.from_angle(hero.dir * PI / 4.0), 1.2 if float(tier.get("knockback_px", 0)) > 12.0 else 1.0)

	func slides(to: Vector2, hard := 1.0) -> void:
		way = to.normalized()
		var her := (it.position - position) / GROUND
		at_her = it.here() and absf(way.angle_to(her)) < AIMS
		if at_her:
			way = her.normalized()
		fast = SETS_OFF * hard
		for i in 4:
			Bit.flies(get_parent(), position + Vector2(0, -8), null, Lamplight.toward(way.angle() + randf_range(-0.9, 0.9)) * randf_range(40.0, 90.0))

	func _physics_process(dt: float) -> void:
		if fast <= 0.0:
			return
		position += way * GROUND * fast * dt
		for k in 2:                                    # a wall gives it back
			if position[k] < ROOM.position[k] or position[k] > ROOM.end[k]:
				position[k] = clampf(position[k], ROOM.position[k], ROOM.end[k])
				way[k] = -way[k]
				fast *= 0.7
				at_her = false
		var her := (it.position - position) / GROUND
		if it.here() and her.length() < NEAR:
			at_her = false
			it.burns()
		elif at_her and her.dot(way) < 0.0:
			at_her = false
		fast = maxf(90.0 if at_her else 0.0, fast - SLOWS * dt)

	func _process(_dt: float) -> void:
		var t := Game.now()
		sprite.material.set_shader_parameter("amount", 1.0 if t < flash_until else 0.0)
		if grey:
			frame_is(15 + t / 150 % 2 if low else 11 + t / 120 % 4)
		else:
			frame_is(8 + t / 170 % 2 if low else 4 + t / 70 % 4 if fast > 30.0 else t / 120 % 4)

	func frame_is(f: int) -> void:
		set_frame(0, f)


class Bit extends Sprite2D:
	## A little light. Struck off the lantern it flies, and is gone; given back, it finds its way there.
	var lamp: Lamp
	var fast := Vector2.ZERO
	var born := Game.now()
	var gives := Callable()

	static func flies(parent: Node, at: Vector2, to: Lamp, fast_: Vector2, gives_ := Callable()) -> void:
		var b := Bit.new()
		Lamplight.dress(b, "glow", Vector2i(9, 9), Vector2i(4, 4))
		b.position = at
		b.lamp = to
		b.fast = fast_
		b.gives = gives_
		b.z_index = 3
		parent.add_child(b)

	func _process(dt: float) -> void:
		var ms := Game.now() - born
		frame = ms / 60 % 4 if lamp else mini(3, ms / 90)
		if lamp:
			var to := lamp.position + Vector2(0, -9) - position
			fast = fast.lerp(to.normalized() * 240.0, minf(1.0, dt * 5.0))
			if to.length() < 8.0 or ms > 2400:
				if gives.is_valid():
					gives.call()
				queue_free()
		elif ms > 340:
			queue_free()
		position += fast * dt


class Townsman extends Actor:
	## One of those whom he knows: a baker, a farmer, a neighbour, somebody's grandmother, a boy. Each has his back to the light. He who gets before one of them and strikes finds that it was
	## only smoke.
	const CELL := Vector2i(48, 72)
	const FOOT := Vector2i(24, 60)
	const COMES := 83                                  # ms: a drawing
	const LEAVES := 47.5                               # px a second over the ground, as they go
	const SETS_OFF := 840                              # ms: so long they stand first, and their shadows wake
	const WIDE := 14.0                                 # and who stands so near is walked over
	var it: Despair
	var shade := Shade.new()
	var kind := 0
	var part := "comes"                                # comes, stands, goes
	var since := Game.now()
	var steps := false                                 # he walks
	var leaves := false                                # away from the light, into the night, and takes some of it along
	var stood := 0.0                                   # ms
	var harmless := false

	static func comes(it_: Despair, at: Vector2, kind_: int, facing: int, late := 0) -> Townsman:
		var m := Townsman.new()
		m.it = it_
		m.position = at
		m.kind = kind_ % 5
		m.dir = facing
		m.since += late
		m.visible = late <= 0
		it_.get_parent().add_child(m)
		return m

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "folk"), CELL, FOOT, Vector2i.ZERO)
		collision_layer = 0
		collision_mask = 0
		high = 24.0
		shade.half = 6.5
		add_to_group("folk")

	func faces(way: Vector2) -> void:
		## Over the ground; on the edge of two views he keeps to the one that he has.
		if absf(angle_difference(way.angle(), dir * PI / 4.0)) > PI / 8.0 + 0.1:
			dir = dir8(way)

	func there() -> bool:
		return part == "stands"

	func in_face(from: Vector2) -> bool:
		return ((from - position) / GROUND).normalized().dot(Vector2.from_angle(dir * PI / 4.0)) > 0.1

	func take_hit(_dmg: int, from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if part != "stands":
			return
		if in_face(from):
			it.faced(self)
			goes()
		else:
			Lamplight.puff(get_parent(), position + Vector2(0, -26))

	func goes() -> void:
		if part == "goes":
			return
		part = "goes"
		since = maxi(since, Game.now())
		dead = true
		remove_from_group("foe")
		it.square.shades.erase(shade)
		shade.wakes = 0.0                              # (and the hands in it go down)

	func _physics_process(dt: float) -> void:
		shade.at = position
		if part != "stands" or not leaves or it.frozen():
			return
		if not harmless:                               # it wakes before him, and then he sets off
			stood += dt * 1000.0
			shade.move = "leave"
			shade.wakes = clampf(stood / SETS_OFF, 0.01, 0.999) if stood < SETS_OFF else 1.0
			if stood < SETS_OFF:
				return
		var out := (position - it.lamp.position) / GROUND
		position += out.normalized() * GROUND * LEAVES * dt
		faces(out)
		steps = true
		if harmless:
			if out.length() > it.square.wide + 6.0 or not STONES.has_point(position):
				goes()
			return
		var hero := Lesson.hero_of(self)
		if hero and Lamplight.far(hero.global_position, position) < WIDE:
			it.harms(hero, "leave", position)
		if out.length() > it.square.wide or not STONES.has_point(position):
			it.takes()
			goes()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		if ms < 0:
			return
		visible = true
		var f := 0
		match part:
			"comes":
				f = ms / COMES
				if f > 2:
					part = "stands"
					add_to_group("foe")
					it.square.shades.append(shade)
					f = 3
			"stands":
				f = 5 + (ms / 110 + kind) % 4 if steps else 3 + (ms / 420 + kind) % 2
			"goes":
				f = 9 + ms / COMES
				if f > 12:
					queue_free()
					return
		set_frame(kind * 8 + dir, f)


class Round extends Node:
	## They go round the light, and their shadows go with them like the spokes of a wheel. Six leave room between them. Ten don't: only where the smallest stands does the light get over.
	const FAST := 0.7                                  # radians a second,
	const SHUTS := 0.6                                 # and the ten of them
	const WARNS := 1010                                # ms: so long they only throw a shadow
	const LASTS := 6900
	const HALF := 9.5                                  # px over the ground: half as wide as one of the six is;
	const FAR := 40.0                                  # so far from the light they go,
	const OUT := 84.0                                  # and later six more, and those the other way,
	const SHUT := 46.0                                 # and the ten of them
	const GAP := 0.36                                  # radians: half as wide as what they leave open
	const BESIDE := 0.34                               # and so far from its middle stands she (and Mae in it)
	var it: Despair
	var middle := Vector2.ZERO
	var men: Array[Townsman] = []
	var at: Array[float] = []                          # of each: where he goes, seen from the middle
	var way := 1.0
	var ten := false
	var angle := 0.0                                   # where the gap is
	var from := 0.0
	var backs := 0                                     # so often it has turned about
	var born := Game.now()
	var ended := false

	static func comes(it_: Despair, from_: float, way_: float, ten_ := false, more := false) -> Round:
		var r := Round.new()
		r.it = it_
		r.middle = it_.lamp.position
		r.way = way_
		r.ten = ten_
		r.from = from_
		r.angle = from_
		var wide := (TAU - 2.0 * GAP) / 10.0
		for i in 10 if ten_ else 12 if more else 6:
			r.at.append(GAP + wide * (i + 0.5) if ten_ else TAU * (i % 6 + 0.5) / 6.0)
			var m := Townsman.comes(it_, r.place(i), i * 3 + int(absf(from_) * 7.0), Actor.dir8(Vector2.from_angle(from_ + r.at[i])), (i * 3 % 10) * 45)
			m.shade.half = SHUT * tan(wide / 2.0 + 0.02) if ten_ else HALF
			m.shade.move = "ring" if ten_ else "round"
			r.men.append(m)
		r.add_to_group("round")
		it_.get_parent().add_child(r)
		return r

	func out(i: int) -> bool:
		return not ten and i > 5

	func goes_at(i: int) -> float:
		return (2.0 * from - angle if out(i) else angle) + at[i]

	func place(i: int) -> Vector2:
		return middle + Lamplight.toward(goes_at(i)) * (SHUT if ten else OUT if out(i) else FAR)

	func hers() -> Vector2:
		return middle + Lamplight.toward(angle - BESIDE) * SHUT

	func ends() -> void:
		if ended:
			return
		ended = true
		remove_from_group("round")
		for m in men:
			if is_instance_valid(m):
				m.goes()
		queue_free()

	func _physics_process(dt: float) -> void:
		if it.frozen() or ended:
			return
		var ms := Game.now() - born
		if ms > LASTS or Lamplight.far(it.lamp.position, middle) > FAR - 2.0:                # (it has got out: they have lost the light)
			ends()
			return
		var n := 3 if ten else 2
		if backs < n - 1 and ms > WARNS + (LASTS - WARNS) / n * (backs + 1):
			backs += 1
			way = -way
		angle += way * (SHUTS if ten else FAST) * dt * clampf((ms - 300) / 900.0, 0.0, 1.0)
		var left := false
		for i in men.size():
			var m := men[i]
			if not is_instance_valid(m) or m.dead:
				continue
			left = true
			m.position = place(i)
			m.shade.at = m.position
			m.steps = ms > 400
			m.faces(Vector2.from_angle(goes_at(i) + (0.0 if ten else way * (-PI / 2.0 if out(i) else PI / 2.0))))
			m.shade.wakes = clampf(float(ms - 260) / (WARNS - 260), 0.0, 1.0)
		if not left:
			ends()


class Scarf extends Node2D:
	## Her scarf. It is all that one sees of her in the dark, and it lies where she will come.
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var shown := 0.0                                   # so much of it has come out

	func _init() -> void:
		z_index = 2
		visible = false

	func lies(a: Vector2, b: Vector2, k: float) -> void:
		from = a
		to = b
		shown = clampf(k, 0.0, 1.0)
		visible = true
		queue_redraw()

	func _draw() -> void:
		var way := to - from
		var long := way.length() * shown
		if long < 4.0:
			return
		var u := way.normalized()
		var side := Vector2(-u.y, u.x)
		var up := absf(side.y) > absf(side.x)          # (put down column by column, or row by row)
		var t := Game.now()
		var last := Vector2.INF
		var i := 0
		while i < long:
			var wave := (3.4 * sin(i / 13.0 - t / 85.0) + 1.6 * sin(i / 6.1 - t / 60.0)) * clampf(i / 26.0, 0.3, 1.0)
			var p := (from + u * i + side * wave + Vector2(0, -5)).round()
			i += 1
			if p == last or (up and p.x == last.x) or (not up and p.y == last.y):
				continue
			last = p
			var bar := int(i / 7.0) % 3                # its stripes
			for w in range(-3, 4):
				var c: Color = RED[0] if absi(w) == 3 or i < 2 else RED[1] if w == 2 or bar == 0 else RED[3] if w == -1 and bar == 1 else RED[2]
				if i > long - 5.0 and (w + 3) % 2 == 0:
					continue                           # its fringe
				draw_rect(Rect2(p + (Vector2(0, w) if up else Vector2(w, 0)), Vector2.ONE), c)


class Moths extends Node2D:
	## They keep their backs to the light, and so they fly round and round it.
	const MANY := 5
	var lamp: Lamp
	var middle := Vector2.ZERO
	var angles: Array[float] = []
	var sheet := Game.tex(SHEET % "moth")

	func _init() -> void:
		z_index = 1
		for i in MANY:
			angles.append(TAU * i / MANY)

	func _process(dt: float) -> void:
		middle = lamp.position if middle == Vector2.ZERO else middle.lerp(lamp.position, minf(1.0, dt * 3.0))
		for i in MANY:
			angles[i] += (1.7 + 0.35 * i) * dt * (1.0 if i % 2 else -1.0)
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for i in MANY:
			var r := 15.0 + 3.5 * i + 5.0 * sin(t / 430.0 + i * 2.1)
			var p := middle + Lamplight.toward(angles[i]) * r + Vector2(0, -12.0 - 3.0 * i - 4.0 * sin(t / 310.0 + i))
			var row := Actor.dir8(Vector2.from_angle(angles[i] + (PI / 2.0 if i % 2 else -PI / 2.0)))
			draw_texture_rect_region(sheet, Rect2(p.round() - Vector2(5, 5), Vector2(11, 11)), Rect2((t / 60 + i) % 2 * 11, row * 11, 11, 11))


class Swing extends Sprite2D:
	## His one swing: a half-moon over the whole square, away from us.
	const EACH := 75                                   # ms: a drawing
	var born := Game.now()

	static func goes(parent: Node, at: Vector2) -> void:
		var s := Swing.new()
		Lamplight.dress(s, "slash", Vector2i(400, 168), Vector2i(200, 154))
		s.flip_v = true
		s.frame = 1
		s.position = at.round()
		s.z_index = 5
		parent.add_child(s)

	func _process(_dt: float) -> void:
		var f := 1 + (Game.now() - born) / EACH
		if f > 5:
			queue_free()
		else:
			frame = f


class Leaf extends Sprite2D:
	## A torn page comes down, and lies there.
	var goal := Vector2.ZERO
	var born := Game.now()

	static func falls(parent: Node, to: Vector2) -> void:
		var l := Leaf.new()
		Lamplight.dress(l, "page", Vector2i(14, 12), Vector2i(7, 8))
		l.goal = to.round()
		l.position = l.goal
		l.offset.y -= 70
		l.z_index = 1
		parent.add_child(l)

	func _process(_dt: float) -> void:
		var k := clampf((Game.now() - born) / 1500.0, 0.0, 1.0)
		offset = Vector2(-7, -8) + Vector2(roundf(10.0 * sin(k * 9.0) * (1.0 - k)), roundf(-70.0 * (1.0 - k)))
		frame = 4 if k >= 1.0 else (Game.now() - born) / 130 % 4
		z_index = 1 if k < 1.0 else 0


class Words extends Node2D:
	## What is said: it comes letter by letter, stands there, and goes as it came.
	const EACH := 45                                   # ms
	var text := ""
	var who := THEIRS
	var holds := 1100
	var born := Game.now()
	var at: Array[int] = []
	var sheet := Game.tex(SHEET % "word")

	static func say(parent: Node, where: Vector2, what: String, who_: int, holds_: int) -> void:
		for w in parent.get_tree().get_nodes_in_group("words"):
			w.queue_free()
		var w := Words.new()
		w.text = what
		w.who = who_
		w.holds = holds_
		w.z_index = 9
		var x := 0
		for ch in what:
			w.at.append(x)
			x += 4 if ch == " " else LONG[LETTERS.find(ch)] + 2
		w.position = Vector2(clampf(where.x - x / 2.0, Stage.LEFT + 6.0, Stage.RIGHT - 6.0 - x), maxf(16.0, where.y)).round()
		w.add_to_group("words")
		parent.add_child(w)

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + holds:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for i in text.length():
			var ms := Game.now() - born - i * EACH
			if ms < 0 or ms > holds + text.length() * EACH or text[i] == " ":
				continue
			draw_texture_rect_region(sheet, Rect2(at[i] - 2, 2 if ms < 60 else 0, 12, 14), Rect2(LETTERS.find(text[i]) * 12, who * 14, 12, 14))
