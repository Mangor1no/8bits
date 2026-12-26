class_name Whispers
extends RefCounted
## What the Echo's fight is made of (last_night.gd; the pictures: art/src/handdrawn/echo/things.py). The council hall of Concord is an oval, and an oval has two places where one
## hears everything: what is said at the one, the wall brings to the other, all of it, and all at once, for each way there is as long as any other. At the one stands the table;
## at the other lies the Listening Stone. So in this hall everything comes back.
## Sound: a shout as it runs out, is thrown back, and comes together; behind a column it is quiet. Knot: what has come together on the Stone; whoever strikes it, answers.
## Ways: the brass lines in the floor. Medals: the six off its chain, and they fly along them. Seat: a lamp, and who sat beside it. Balloon: what they shout, and it comes
## back smaller and smaller. Fist: comes down on somebody. Gloom: the night that runs with its last word. Bubbles: they are on the bottom of the sea, after all.

const SHEET := "enemies/echo-%s.png"
const PICTURES := ["hall", "stone", "knot", "burst", "ghost", "balloon", "lamp", "column", "fist", "arc", "boom", "medal", "shard", "puff", "glint", "word"]
const LETTERS := "BOMHEY!"
enum { ITS, PALE, HIS }                                # who says it: the Echo, its echo, or Lio
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const MID := Vector2(120, 172)
const HALF := 200.0                                    # px from there to the wall, across: the hall lies on its side,
const LONG := 172.0                                    # and up and down, over the ground
const TABLE := Vector2(18, 172)
const STONE := Vector2(222, 172)
const WHOLE := 400.0                                   # px over the ground: from the one to the other by the wall, whichever way
const SEATS := [Vector2(-18, 98), Vector2(120, 76), Vector2(258, 98), Vector2(-27, 253), Vector2(120, 278), Vector2(267, 253)]      # at the back: human, dwarf, merfolk; before us: beastkin, orc, elf
const BESIDE := [-10, 10, 10, -10, -10, 10]            # px: there stands each one's lamp
const MEDAL := [0, 2, 4, 5, 3, 1]                      # which one is whose (its rows in the sheet)
const COLUMN := 14.0                                   # px: half as broad as a column
const LOUD := [0]                                      # splinters: of a shout,
const SMOKE := [1]                                     # of the Echo,
const GOLD := [2, 3]                                   # and of an answer


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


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


static func ground(p: Vector2) -> Vector2:
	## A place on the picture, over the ground, from the hall's middle; and back.
	return (p - MID) / GROUND


static func seen(g: Vector2) -> Vector2:
	return MID + g * GROUND


static func rim(p: Vector2) -> float:
	## How far out it is: 1 is the wall.
	return ((p - MID) / Vector2(HALF, LONG * GROUND.y)).length()


static func within(p: Vector2, much := 0.92) -> Vector2:
	return p if rim(p) <= much else MID + (p - MID) * much / rim(p)


static func wall(i: int) -> Vector2:
	## Where the wall is that a seat stands at: there its way turns.
	return within(SEATS[i], 1.0)


static func way(i: int, s: float) -> Vector2:
	## The brass line by that seat, so far along: from the table to the wall, and on to the Stone.
	var w := ground(wall(i))
	var one := w.distance_to(ground(TABLE))
	return seen(ground(TABLE).lerp(w, s / one) if s < one else w.lerp(ground(STONE), (s - one) / (WHOLE - one)))


static func once(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row := 0, z := 0, step := STEP) -> Dunes.Once:
	var o := Dunes.Once.new()
	dress(o, name, cell, foot)
	o.position = at.round()
	o.row = row
	o.z_index = z
	o.step = step
	o.frame = row * o.hframes
	parent.add_child(o)
	return o


static func say(parent: Node, at: Vector2, what: String, who := ITS) -> void:
	Dunes.Words.say(parent, at, what, LETTERS, Game.tex(SHEET % "word"), who)


static func shards(parent: Node, at: Vector2, n: int, kinds: Array, up := 0.0, wide := 8.0) -> void:
	Dunes.Shards.fly(parent, at, n, wide, 8.0, up, Game.tex(SHEET % "shard"), kinds)


static func puff(parent: Node, at: Vector2, size: int, z := 1) -> void:
	once(parent, "puff", Vector2i(36, 36), Vector2i(18, 18), at, size, z, 90)


static func walls() -> StaticBody2D:
	## The hall's wall: as many straight ones as it takes to be round.
	var body := StaticBody2D.new()
	body.collision_layer = Actor.WALLS
	body.collision_mask = 0
	var half := Vector2(HALF, LONG * GROUND.y) - Vector2(1, 1)
	for i in 28:
		var a := TAU * i / 28.0
		var s := CollisionShape2D.new()
		s.shape = WorldBoundaryShape2D.new()
		s.shape.normal = -(Vector2.from_angle(a) / half).normalized()
		s.shape.distance = s.shape.normal.dot(MID + Vector2.from_angle(a) * half)
		body.add_child(s)
	return body


class Hall extends Sprite2D:
	## The light of the sea wanders over it.
	func _init() -> void:
		Whispers.dress(self, "hall", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
		z_index = -9

	func _process(_dt: float) -> void:
		frame = Game.now() / 200 % 6


class Bubbles extends Node2D:
	## Out there.
	const TONES := [Color8(0x44, 0x7C, 0x98), Color8(0x74, 0xB4, 0xC6)]

	func _init() -> void:
		z_index = -9

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for i in 26:
			var ms: float = fmod(t + i * 977.0, 7000.0 + 430.0 * (i % 5)) / 1000.0
			var p := Vector2([-92, 334, -150, 390, 30, 206, 118, 352, -124, 300, -60, 420, -180][i % 13] + 2.0 * sin(ms * 2.4 + i), [296, 290, 250, 150, 40, 62, 34, 220, 320, 130, 312, 270, 190][(i * 5) % 13] - ms * 14.0).round()
			if Whispers.rim(p) > 1.28:
				draw_rect(Rect2(p, Vector2.ONE * (1 + i % 2)), TONES[i % 2])


class Stone extends Sprite2D:
	## It hums as something comes; and when somebody has answered it is all gold.
	var hums := false
	var gold_until := -1

	func _init() -> void:
		Whispers.dress(self, "stone", Vector2i(72, 44), Vector2i(36, 22))
		position = STONE
		z_index = -8

	func _process(_dt: float) -> void:
		var t := Game.now()
		frame = 4 + t / 90 % 3 if t < gold_until else 1 + t / 100 % 3 if hums else 0


class Sound extends Node2D:
	## It is a ring as it runs out. The wall throws each bit of it back, and because the hall is an oval, all of them get to the other place at the same moment.
	const RAYS := 240
	const WIDE := 7.0                                  # px over the ground: nearer than this it goes through whoever stands there,
	const CALM := 24.0                                 # but not on the Stone: what comes together there does it no harm
	const TOOTH := 7.0                                 # px from tip to foot: a shout has teeth
	const BITE := 3.0
	enum { SHOUT, WEAK, ANSWER }
	const LOOK := [[[11.0, Color8(48, 112, 142), 1.0], [5.5, Color8(112, 212, 226), 2.0], [0.0, Color8(240, 254, 255), 2.0]],
		[[5.0, Color8(72, 64, 122), 1.0], [0.0, Color8(142, 164, 208), 1.0]],
		[[11.0, Color8(198, 126, 44), 2.0], [5.5, Color8(250, 202, 84), 2.0], [0.0, Color8(255, 246, 208), 2.0]]]
	var it: LastNight
	var kind := SHOUT
	var speed := 165.0                                 # px a second, over the ground
	var gone := 6.0                                    # px
	var home := Vector2.ZERO                           # where it was said, and where it goes, over the ground
	var goal := Vector2.ZERO
	var ways := PackedVector2Array()                   # of each bit of it: which way it goes,
	var turns := PackedVector2Array()                  # where the wall throws it back,
	var walls := PackedFloat32Array()                  # after so many px,
	var stops := PackedFloat32Array()                  # and after how many a column stops it (or none)
	var runs: Array = []                               # its line, as it is drawn: unbroken pieces, of each tip and foot: which bit, and which of the two
	var cut_at := -999
	var last := false                                  # the last of all, when it is over

	static func goes(it_: LastNight, at: Vector2, kind_: int, speed_: float) -> Sound:
		var s := Sound.new()
		s.it = it_
		s.kind = kind_
		s.speed = speed_
		s.home = Whispers.ground(at)
		s.goal = Whispers.ground(TABLE if at == STONE else STONE)
		s.z_index = -2
		s.add_to_group("whisper")
		var to := (s.goal - s.home).normalized()
		var feet := Drift.columns(it_.get_parent()).map(func(c): return Whispers.ground(c.get_center()))
		for i in RAYS:
			var d := to.rotated(PI + TAU * i / RAYS)
			var far_ := (HALF * HALF - s.home.length_squared()) / (HALF - s.home.length() * d.dot(to))
			var turn := s.home + d * far_
			var stop := INF
			for q: Vector2 in feet:
				stop = minf(stop, _meets(s.home, d, far_, q))
				if stop == INF:
					stop = minf(stop, far_ + _meets(turn, (s.goal - turn).normalized(), WHOLE - far_, q))
			s.ways.append(d)
			s.turns.append(turn)
			s.walls.append(far_)
			s.stops.append(stop)
		it_.get_parent().add_child(s)
		return s

	static func _meets(from: Vector2, d: Vector2, most: float, q: Vector2) -> float:
		var along := (q - from).dot(d)
		var off := absf((q - from).cross(d))
		return along - sqrt(COLUMN * COLUMN - off * off) if off < COLUMN and along > 0.0 and along < most else INF

	func at(i: int, s: float) -> Vector2:
		## Where that bit of it is after so many px, over the ground.
		return home + ways[i] * s if s <= walls[i] else turns[i].lerp(goal, (s - walls[i]) / (WHOLE - walls[i]))

	func near(p: Vector2) -> float:
		## How near it is to somebody who stands there.
		var g := Whispers.ground(p)
		var best := INF
		var last := Vector2.INF
		for i in RAYS + 1:
			var k := i % RAYS
			if gone > stops[k]:
				last = Vector2.INF
				continue
			var q := at(k, gone)
			best = minf(best, (q if last == Vector2.INF else Geometry2D.get_closest_point_to_segment(g, last, q)).distance_to(g))
			last = q
		return best

	func _physics_process(dt: float) -> void:
		if it.dead and not last:
			queue_free()
			return
		gone += speed * dt
		if gone >= WHOLE - 4.0:
			queue_free()
			if last:
				it.stone.gold_until = Game.now() + 9000
			else:
				it.arrives(self)
			return
		var hero := Lesson.hero_of(self)
		if kind != ANSWER and hero and hero.sprite.position.y >= 0.0 and Game.now() >= hero.safe_until and Whispers.far(hero.global_position, STONE) > CALM and near(hero.global_position) < WIDE:
			var i := roundi(((Whispers.ground(hero.global_position) - home).angle() - (goal - home).angle() - PI) / TAU * RAYS)
			it.harms(hero, "shout" if kind == SHOUT else "weak", hero.global_position - ways[posmod(i, RAYS)] * GROUND * 8.0)

	func _process(_dt: float) -> void:
		queue_redraw()

	func _cuts() -> void:
		## Its teeth are cut anew with each drawing, as long as it grows.
		cut_at = Game.now()
		runs = []
		var run: Array = []
		var side := 1
		var since := INF
		var last := at(0, gone)
		for i in RAYS + 1:
			var k := i % RAYS
			var q := at(k, gone)
			since += ((q - last) * GROUND).length()
			last = q
			if gone > stops[k]:
				if run.size() > 1:
					runs.append(run)
				run = []
				continue
			if run.is_empty() or since >= (TOOTH if kind != ANSWER else 4.0) or i == RAYS or gone > stops[(k + 1) % RAYS]:
				run.append([k, side])
				side = -side
				since = 0.0
		if run.size() > 1:
			runs.append(run)

	func _draw() -> void:
		if Game.now() - cut_at >= STEP:
			_cuts()
		for layer: Array in LOOK[kind]:
			var s: float = gone - layer[0]
			if s < 5.0:
				continue
			for run: Array in runs:
				var line := PackedVector2Array()
				for tip: Array in run:
					var q := at(tip[0], s)
					if kind != ANSWER:
						var on := (at(tip[0], s + 1.0) - q) * GROUND
						q = at(tip[0], maxf(1.0, s + tip[1] * (BITE if kind == SHOUT else 2.0) / maxf(0.4, on.length())))
					line.append(Whispers.seen(q).round())
				draw_polyline(line, layer[1], layer[2])
		for i in range(0, RAYS, 2):                    # it strikes sparks from the wall
			if absf(gone - walls[i]) < 5.0 and gone < stops[i]:
				draw_rect(Rect2(Whispers.seen(turns[i]).round() + Vector2(i % 5 - 2, i % 3 - 2), Vector2(2, 2)), LOOK[kind][-1][1])


class Knot extends Actor:
	## All of it in one place, for a moment. It waits for an answer; without one it bursts, and goes home the way it came.
	const WIDE := 32.0                                 # px over the ground
	const HIGH := 20.0
	var it: LastNight
	var what := "shout"
	var holds := 900
	var born := Game.now()
	var ring := Boss.Marker.new()
	var done := false

	static func ties(it_: LastNight, what_: String, holds_: int) -> Knot:
		var k := Knot.new()
		k.it = it_
		k.what = what_
		k.holds = holds_
		k.position = STONE
		k.ring.z_index = -1
		k.ring.tone = it_.marker.tone
		it_.get_parent().add_child(k.ring)
		it_.get_parent().add_child(k)
		k.ring.mark(STONE, WIDE)
		k.ring.lean = GROUND.y
		return k

	func _ready() -> void:
		add_to_group("foe")
		add_to_group("whisper")
		first = true
		high = 12.0
		make_sprite(Game.tex(SHEET % "knot"), Vector2i(56, 56), Vector2i(28, 40), Vector2i(27, 9))
		add_box(Vector2(8, 4), FOES)

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		set_frame(0, ms / (62 if ms < holds - 260 else 34) % 6)
		sprite.position.y = -HIGH - float(ms / 170 % 2)    # (over the Stone, or he hides it who stands before it)
		ring.progress = clampf(float(ms) / holds, 0.0, 1.0)
		if it.dead:
			queue_free()
		elif ms >= holds and not done:
			done = true
			var hero := Lesson.hero_of(self)
			if hero and Whispers.far(hero.global_position, STONE) <= WIDE:
				it.harms(hero, "burst", STONE)
			Game.shake(4, 220)
			_bursts(false)
			it.unanswered(self)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if done or it.dead:
			return
		done = true
		_bursts(true)
		it.answered(self)

	func _bursts(gold: bool) -> void:
		Whispers.once(get_parent(), "burst", Vector2i(56, 56), Vector2i(28, 40 + int(HIGH)), STONE, int(gold), 2, 70)
		Whispers.shards(get_parent(), STONE, 14, GOLD if gold else LOUD, 12.0 + HIGH)
		queue_free()


class Ways extends Node2D:
	## The brass in the floor lights up, from the table on, before something comes along it.
	var progress := -1.0
	var tone := Color.RED
	var landed_at := -1

	func _init() -> void:
		z_index = -5

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at > 90:
			landed_at = -1
			progress = -1.0
		queue_redraw()

	func lands() -> void:
		landed_at = Game.now()
		progress = 1.0

	func _draw() -> void:
		if progress < 0.0:
			return
		for i in 6:
			var s := 34.0
			while s < WHOLE - 22.0:
				if s <= WHOLE * progress or int(s / 5.0) % 3 == 0:
					draw_rect(Rect2(Whispers.way(i, s).round() - Vector2.ONE, Vector2(2, 2)), Color.WHITE if landed_at >= 0 else tone if s <= WHOLE * progress else tone.darkened(0.35))
				s += 5.0


class Medals extends Node2D:
	## Out they fly, each to its own people's seat, off the wall there, and to the Stone, all at once. And from there home again.
	const WIDE := 17.0                                 # px over the ground: it ploughs through the air, and that throws one over, too
	const HIGH := 11.0
	const CELL := Vector2(18, 18)
	var it: LastNight
	var gone := 24.0
	var speed := 150.0
	var gold := false
	var sheet := Game.tex(SHEET % "medal")
	var shade := Actor.blob(11, 5)
	var under := Node2D.new()                          # their shadows

	static func fly(it_: LastNight, back := false, gold_ := false) -> Medals:
		var m := Medals.new()
		m.it = it_
		m.gold = gold_
		m.gone = WHOLE - 8.0 if back else 24.0
		m.speed = (-215.0 if gold_ else -150.0) if back else 150.0
		m.z_index = 1
		m.under.z_index = -2
		m.under.material = CanvasItemMaterial.new()
		m.under.material.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		m.under.draw.connect(m._shades)
		m.add_child(m.under)
		m.add_to_group("whisper")
		it_.get_parent().add_child(m)
		return m

	func _physics_process(dt: float) -> void:
		gone += speed * dt
		if it.dead or gone < 20.0 or gone > WHOLE - 6.0:
			queue_free()
			if not it.dead:
				it.arrives(self)
			return
		var hero := Lesson.hero_of(self)
		if gold or hero == null or hero.sprite.position.y < 0.0:
			return
		for i in 6:
			if Whispers.far(hero.global_position, Whispers.way(i, gone)) < WIDE:
				it.harms(hero, "medal", Whispers.way(i, gone - signf(speed) * 8.0))

	func _process(_dt: float) -> void:
		queue_redraw()
		under.queue_redraw()

	func _shades() -> void:
		for i in 6:
			under.draw_texture(shade, Whispers.way(i, gone).round() - Vector2(5, 2))

	func _draw() -> void:
		var hue := Color8(250, 202, 84) if gold else Color8(112, 212, 226)
		for i in 6:
			var at_ := Whispers.way(i, gone) - Vector2(0, HIGH)
			var ahead := (Whispers.way(i, gone + signf(speed) * 4.0) - Whispers.way(i, gone)) / GROUND
			var u := ahead.normalized()
			for side: float in [-1.0, 1.0]:            # its bow wave, to either side
				for k in 5:
					var p := at_ + (u * (8.0 - k * 5.0) + u.orthogonal() * side * (5.0 + k * 3.0)) * GROUND
					draw_rect(Rect2(p.round() - Vector2(1, 1), Vector2(3, 2) if k < 3 else Vector2(2, 1)), hue.lightened(0.5) if k < 2 else hue)
			for back in [14.0, 7.0, 0.0]:              # (and behind each what it was a moment ago)
				var at := Whispers.way(i, clampf(gone - signf(speed) * back, 20.0, WHOLE)) - Vector2(0, HIGH)
				if back > 0.0:
					draw_rect(Rect2(at.round() - Vector2(1, 1), Vector2(3, 3) if back < 10.0 else Vector2(2, 2)), Color8(250, 202, 84) if gold else Color8(112, 212, 226))
				else:
					draw_texture_rect_region(sheet, Rect2(at.round() - CELL / 2.0, CELL), Rect2(Vector2((Game.now() / 60 + i) % 4, MEDAL[i] + (6 if gold else 0)) * CELL, CELL))


class Seat extends Sprite2D:
	## One of the six: whoever sat there, as the hall remembers them, and their lamp.
	const COMES := 332
	enum { COLD, OUT, LIT }
	var it: LastNight
	var which := 0
	var part := ""                                     # what they are doing, since when
	var since := 0
	var heard := false                                 # somebody has listened to them, once
	var flame := COLD
	var lamp := Whispers.picture("lamp", Vector2i(24, 56), Vector2i(12, 51))
	var bubble := Whispers.picture("balloon", Vector2i(44, 36), Vector2i(22, 34))
	var listened := 0.0                                # ms
	var shouts_at := 0
	var here := Here.new()

	static func stands(it_: LastNight, i: int) -> Seat:
		var s := Seat.new()
		s.it = it_
		s.which = i
		Whispers.dress(s, "ghost", Vector2i(48, 48), Vector2i(24, 42))
		s.position = SEATS[i]
		s.self_modulate.a = 0.0
		s.lamp.position = Vector2(BESIDE[i], 3)
		s.lamp.frame = i % 4
		s.bubble.position = Vector2(0, -32)
		s.bubble.visible = false
		s.bubble.z_index = 8
		s.add_child(s.lamp)
		s.add_child(s.bubble)
		s.here.position = s.inside()
		it_.get_parent().add_child.call_deferred(s.here)
		it_.get_parent().add_child.call_deferred(s)
		return s

	func does(what: String) -> void:
		part = what
		since = Game.now()
		bubble.visible = false

	func inside() -> Vector2:
		## Where one stands to listen to them.
		return Whispers.within(position, 0.9)

	func _process(_dt: float) -> void:
		var t := Game.now()
		lamp.frame = 7 + (t / 110 + which) % 4 if flame == LIT else 4 + (t / 150 + which) % 3 if flame == OUT else (t / 110 + which) % 4
		var ms := t - since
		self_modulate.a = 0.0 if part == "" else 1.0
		var row := which * hframes
		here.shown = part == "quiet"
		here.much = listened / LastNight.LISTENS
		match part:
			"comes":
				frame = row + 14 + clampi(ms / STEP, 0, 3)
			"shouts":
				frame = row + ms / 92 % 6
			"quiet", "looks":
				frame = row + 6 + ms / 260 % 4
			"heard":
				frame = row + 10 + ms / 130 % 4
			"goes":
				frame = row + 17 - clampi(ms / STEP, 0, 3)
				if ms >= COMES:
					does("")
		if part == "quiet":                            # there is something they would like to say
			bubble.visible = true
			bubble.frame = 4 * 3 + (clampi(int(listened / LastNight.LISTENS * 3.0), 0, 2) if listened > 0.0 else ms / 330 % 3)
			bubble.position.y = -32 - (1 if ms / 330 % 2 else 0)
		elif part == "heard":
			bubble.visible = ms < 1500
			bubble.frame = (5 + which) * 3 + (ms / 110 % 3)
			bubble.position.y = -32 - minf(4.0, ms / 40.0)


class Here extends Node2D:
	## Here one hears who is quiet. Its dots light up as he listens.
	const DOTS := 18
	var shown := false
	var much := 0.0

	func _init() -> void:
		z_index = -6

	func _process(_dt: float) -> void:
		visible = shown
		if shown:
			queue_redraw()

	func _draw() -> void:
		var on := roundi(clampf(much, 0.0, 1.0) * DOTS)
		var turn := Game.now() / 240.0 / DOTS          # (it wanders round)
		for i in DOTS:
			var a := TAU * (i + 0.5) / DOTS - PI / 2.0 + (0.0 if on else turn)
			var p := Vector2(cos(a), sin(a) * GROUND.y) * (LastNight.NEARBY * 0.5)
			if Whispers.rim(position + p) < 1.02:
				draw_rect(Rect2(p.round() - Vector2(1, 1), Vector2(3, 3) if i < on else Vector2(2, 2)), Color8(255, 246, 208) if i < on else Color8(250, 202, 84))


class Balloon extends Sprite2D:
	## It flies over the hall, comes back from the wall, smaller, and once more. Whatever it says, nobody could tell.
	const WIDE := [12.0, 9.0, 7.0]                     # px over the ground
	const FAST := [100.0, 87.0, 76.0]
	const HIGH := 15.0
	var it: LastNight
	var size := 0
	var way := Vector2.RIGHT                           # over the ground
	var at := Vector2.ZERO
	var born := Game.now()
	var shade := Actor.make_shadow(Vector2i(21, 7), 0.7)

	static func flies(it_: LastNight, from: Vector2, to: Vector2) -> void:
		var b := Balloon.new()
		b.it = it_
		Whispers.dress(b, "balloon", Vector2i(44, 36), Vector2i(22, 18 + int(HIGH)))
		b.at = Whispers.ground(from)
		b.way = (Whispers.ground(to) - b.at).normalized()
		b.position = from.round()
		b.add_child(b.shade)
		b.add_to_group("balloon")
		it_.get_parent().add_child(b)

	func pops() -> void:
		if is_queued_for_deletion():
			return
		var o := Whispers.once(get_parent(), "balloon", Vector2i(44, 36), Vector2i(22, 18 + int(HIGH)), position, 3, 1, 62)
		o.scale = Vector2.ONE
		queue_free()

	func _physics_process(dt: float) -> void:
		at += way * FAST[size] * dt
		var p := Whispers.seen(at)
		position = p.round()
		frame = size * 3 + (Game.now() - born) / 90 % 3
		if Whispers.rim(p) > 0.985:
			var n := (at / Vector2(HALF * HALF, LONG * LONG)).normalized()
			if way.dot(n) > 0.0:                       # it comes back, and it is smaller
				if size == 2:
					pops()
					return
				way = way.bounce(n)
				size += 1
				Whispers.shards(get_parent(), p, 4, LOUD, HIGH, 3.0)
		if Drift.columns(get_parent()).any(func(c): return Whispers.far(c.get_center(), p) < COLUMN + float(WIDE[size]) * 0.5):
			pops()
			return
		var hero := Lesson.hero_of(self)
		if hero and hero.sprite.position.y >= 0.0 and Whispers.far(hero.global_position, p) < WIDE[size] + 3.0 and it.harms(hero, "balloon%d" % size, p - way * 6.0):
			pops()


class Fist extends Sprite2D:
	## It comes down on somebody, and a smaller one after it, and a smaller one after that.
	const WIDE := [28.0, 22.0, 16.0]                   # px over the ground
	const FALLS := 110                                 # ms
	const HIGH := 92.0
	const GOES := 270
	var it: LastNight
	var size := 0
	var lands_at := 0
	var born := Game.now()
	var follows := 0                                   # ms: so long its ring goes after him
	var down := false
	var goes_at := -1
	var ring := Boss.Marker.new()
	var shade := Actor.make_shadow(Vector2i(33, 13), 0.9)

	static func falls(it_: LastNight, size_: int, at: Vector2, in_ms: int, follows_ := 0) -> Fist:
		var f := Fist.new()
		f.it = it_
		f.size = size_
		f.lands_at = Game.now() + in_ms
		f.follows = follows_
		Whispers.dress(f, "fist", Vector2i(72, 88), Vector2i(36, 72))
		f.frame = size_ * 6
		f.visible = false
		f.position = Whispers.within(at).round()
		f.ring.z_index = -1
		f.ring.tone = it_.marker.tone
		f.add_child(f.shade)
		f.add_to_group("fist")
		it_.get_parent().add_child(f.ring)
		it_.get_parent().add_child(f)
		f.ring.mark(f.position, WIDE[size_])
		f.ring.lean = GROUND.y
		return f

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func lies() -> bool:
		return down and goes_at < 0

	func goes() -> void:
		## Smoke again.
		if goes_at < 0:
			goes_at = Game.now()
			ring.visible = ring.visible and down
			if not down:
				queue_free()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		var hero := Lesson.hero_of(self)
		if goes_at >= 0:
			var i := (t - goes_at) / 90
			visible = i < 3
			frame = size * 6 + 3 + clampi(i, 0, 2)
			shade.visible = false
			if i >= 3:
				queue_free()
			return
		if not down:
			if t - born < follows and hero:
				position = Whispers.within(hero.global_position).round()
				ring.mark(position, WIDE[size])
				ring.lean = GROUND.y
			ring.progress = clampf(float(t - born) / (lands_at - born), 0.0, 1.0)
			var left := float(lands_at - t) / FALLS
			visible = left <= 1.0
			offset.y = -72.0 - roundf(HIGH * maxf(0.0, left))
			if t < lands_at:
				return
			down = true
			offset.y = -72.0
			ring.land()
			Game.shake([6, 4, 2][size], [260, 200, 140][size])
			Whispers.say(get_parent(), position + Vector2(0, [-44, -36, -28][size]), "BOOM!", ITS if size == 0 else PALE)
			Whispers.shards(get_parent(), position, [10, 7, 5][size], LOUD + SMOKE, 3.0, 14.0)
			for x in [-1, 1]:
				Whispers.puff(get_parent(), position + Vector2(x * WIDE[size] * 0.7, 0), 2 - size)
			if hero and ring.holds(hero.global_position):
				it.harms(hero, "fist%d" % size, position)
		visible = true
		frame = size * 6 + (1 if t - lands_at < 120 else 2)


class Gloom extends Node2D:
	## Every light goes out. The night runs over the floor with its last word, and the day comes back with the answer.
	const NIGHT := Color(0.44, 0.42, 0.68)             # what stands in it
	const ALL := 760.0                                 # px over the ground: from either place to the end of all that is seen
	var it: LastNight
	var word: Sound                                    # with this it comes,
	var answer: Sound                                  # and with this it goes
	var falling := false                               # (either is gone before the whole hall is crossed)
	var lifting := false
	var comes := 0.0                                   # px over the ground
	var goes := 0.0
	var things: Array = []                             # what stands about
	var shine: Shine

	func _init() -> void:
		z_index = -4
		visible = false
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/gloom.gdshader")
		material.set_shader_parameter("table", TABLE)
		material.set_shader_parameter("stone", STONE)

	func falls(with_: Sound) -> void:
		word = with_
		falling = true
		lifting = false
		comes = 0.0
		goes = 0.0

	func lifts(with_: Sound) -> void:
		answer = with_
		lifting = true

	func ends() -> void:
		## It is over.
		falling = false
		lifting = false
		comes = 0.0
		goes = 0.0

	func there() -> bool:
		return comes > 0.0

	func at(p: Vector2) -> bool:
		## It is night there.
		return Whispers.far(p, TABLE) < comes and Whispers.far(p, STONE) >= goes

	func _process(dt: float) -> void:
		if falling:                                    # as fast as the word, and on, when that has got there
			comes = word.gone if is_instance_valid(word) else comes + 170.0 * dt
			if comes > ALL:
				comes = ALL
				falling = false
		if lifting:
			goes = answer.gone if is_instance_valid(answer) else goes + 215.0 * dt
			if goes > ALL:
				ends()
		visible = there()
		if shine:
			shine.dark = visible
		for s in it.seats:
			s.flame = Seat.LIT if s.heard else Seat.OUT if visible and at(s.position) else Seat.COLD
			s.lamp.modulate = NIGHT if s.flame == Seat.OUT else Color.WHITE
		for s: Sprite2D in things:
			s.modulate = NIGHT if visible and at(s.position) else Color.WHITE
		if not visible:
			return
		var hero := Lesson.hero_of(self)
		var pools: Array[Vector3] = []
		if hero:
			pools.append(Vector3(hero.global_position.x, hero.global_position.y, 44.0))
		for s in it.seats:
			if s.heard:
				pools.append(Vector3(s.position.x + s.lamp.position.x, s.position.y, 66.0))
		if Game.now() < it.stone.gold_until:
			pools.append(Vector3(STONE.x, STONE.y, 60.0))
		var n := pools.size()
		pools.resize(8)
		var now := {"comes": comes, "goes": goes, "pools": pools, "n": n}
		for k in now:
			material.set_shader_parameter(k, now[k])
		queue_redraw()

	func _draw() -> void:
		draw_rect(Stage.SEEN, Color.WHITE)


class Shine extends Node2D:
	## The light of the lamps that burn again; and in the night his own.
	var it: LastNight
	var dark := false

	func _init() -> void:
		z_index = -3
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/shine.gdshader")

	func _process(_dt: float) -> void:
		var pools: Array[Vector3] = []
		for s in it.seats:
			if s.heard:
				pools.append(Vector3(s.position.x + s.lamp.position.x * 0.4, s.position.y + 2.0, 48.0))
			elif s.part == "quiet":                    # it falls where one hears them
				pools.append(Vector3(s.here.position.x, s.here.position.y, LastNight.NEARBY * 0.5))
		var hero := Lesson.hero_of(self)
		if dark and hero and not it.dead:
			pools.append(Vector3(hero.global_position.x, hero.global_position.y, 30.0))
		visible = not pools.is_empty()
		material.set_shader_parameter("n", pools.size())
		pools.resize(8)                                # (six, his own, and who is quiet)
		material.set_shader_parameter("pools", pools)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Stage.SEEN, Color.WHITE)
