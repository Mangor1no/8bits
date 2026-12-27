class_name Bedtime
extends RefCounted
## What Shadowed Pip's games are played with (shadowed_pip.gd; their pictures: art/src/handdrawn/pip/things.py):
## Night: it lies on the floor, and in it the light of the candles. Candle: mother left them there; who stands in its light is safe from the
## dark, once. Puppet: a shadow that hands throw on the floor. Hand: out of the floor, as big as Lio. Heap: a blanket with nobody under it.
## Eyes: there is something in every dark corner. Shout, Wind, Sparks: BOO!, his breath, and what flies up from fire.

const SHEET := "enemies/pip-%s.png"
const DARK := Color8(0x14, 0x0C, 0x24)
const RIM := Color8(0x8A, 0x4C, 0xBE)
const SMEAR := Color8(0x4E, 0x32, 0x76)
const PALE := Color8(0xD6, 0xCE, 0xEC)
const FIRE := [Color8(0xFF, 0xF6, 0xCE), Color8(0xFF, 0xD6, 0x6E), Color8(0xFF, 0x7A, 0x30), Color8(0x7E, 0x26, 0x2E)]
const FLAT := 0.62
const STEP := 83                                       # ms: a drawing


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func puff(parent: Node, name: String, at: Vector2, z := 40) -> void:
	## Dust, or smoke, that was drawn for the day: here it has the colours of the night.
	FX.impact(parent, name, at, z).modulate = Color8(0x8E, 0x74, 0xD6)


class Night extends Node2D:
	## A multiply over the floor, under the shadows and the markers (night.gdshader). Lio and the columns take the colours of the night as it
	## reaches them; in the light they have their own.
	const COMES := 0.3                                 # px each ms
	const RING_MS := 620.0

	var middle := Vector2.ZERO
	var began := -1
	var dawn := Vector2.ZERO
	var ended := -1
	var deep := 0.0                                    # in the second half of the fight it is darker
	var beam := 0.0                                    # the pale light of the candle he holds: how far it falls,
	var beam_from := Vector2.ZERO
	var beam_way := Vector2.RIGHT                      # which way (on the puppets' ground),
	var spread := 0.45                                 # and how wide
	var candles: Array[Candle] = []
	var columns: Array = []
	var rings: Array = []
	var over := Node2D.new()

	func _init() -> void:
		z_index = -9
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/night.gdshader")
		over.draw.connect(_rings)
		add_child(over)

	func _ready() -> void:
		for s in get_parent().get_children():
			if s is Sprite2D and s.material == null:
				s.material = ShaderMaterial.new()
				s.material.shader = Actor.FLASH
				columns.append(s)

	func falls(from: Vector2) -> void:
		middle = from
		began = Game.now()

	func lifts(from: Vector2) -> void:
		dawn = from
		ended = Game.now()
		beam = 0.0

	func at(p: Vector2) -> bool:
		## It is night there.
		if began < 0 or ((p - middle) / Vector2(1, 0.72)).length() > (Game.now() - began) * COMES:
			return false
		return ended < 0 or ((p - dawn) / Vector2(1, 0.72)).length() > (Game.now() - ended) * COMES

	func light_at(p: Vector2) -> Candle:
		## The candle in whose light that is.
		for c in candles:
			if c.lit and at(c.global_position) and ((p - c.global_position) / Vector2(1, Bedtime.FLAT)).length() <= Candle.POOL:
				return c
		return null

	func ring_at(p: Vector2, big: float, tone: Color) -> void:
		rings.append([p.round(), Game.now(), big, tone])

	func _process(_dt: float) -> void:
		var t := Game.now()
		var pools: Array[Vector3] = []
		for c in candles:
			pools.append(Vector3(c.global_position.x, c.global_position.y, Candle.POOL * c.glow()))
		var n := pools.size()
		pools.resize(8)
		var now := {"middle": middle, "comes": 0.0 if began < 0 else (t - began) * COMES, "dawn": dawn, "goes": 0.0 if ended < 0 else maxf(0.1, (t - ended) * COMES),
			"deep": deep, "pools": pools, "n": n, "from": beam_from, "way": beam_way, "spread": spread, "far": beam}
		for k in now:
			material.set_shader_parameter(k, now[k])
		for s: Sprite2D in columns:
			s.material.set_shader_parameter("tod", 2 if at(s.position) else 0)
		if ended >= 0:                                 # wherever it is day again mother's candle burns again
			for c in candles:
				if not at(c.global_position):
					c.burns()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero:
			hero.sprite.material.set_shader_parameter("tod", 2 if at(hero.global_position) and light_at(hero.global_position) == null else 0)
		over.queue_redraw()
		queue_redraw()

	func _draw() -> void:
		draw_rect(Stage.SEEN, Color.WHITE)

	func _rings() -> void:
		rings = rings.filter(func(r): return Game.now() - r[1] < RING_MS)
		for r: Array in rings:
			var k := float(Game.now() - int(r[1])) / RING_MS
			if k < 0.75 or int(k * 40.0) % 2:
				Mirrors.ring(over, r[0], 4.0 + float(r[2]) * sqrt(k), r[3])


class Candle extends Actor:
	## On its stick, on the floor. A bite of the dark in its light puts it out instead of hurting him; when its wick has done smoking, a blow
	## of Lio's lights it again.
	const POOL := 38.0                                 # px: how far its light reaches, across the screen
	const COLD := 2400                                 # ms: so long the wick smokes

	var lit := true
	var since := -10000                                # it burns, or is out, since then
	var low_until := 0                                 # its flame is all but blown out
	var ring := Node2D.new()

	func _ready() -> void:
		max_hp = 1
		hp = 1
		thing = true
		make_sprite(Game.tex(SHEET % "candle"), Vector2i(24, 40), Vector2i(12, 36), Vector2i(17, 5))
		add_box(Vector2(6, 4), 0)
		collision_mask = 0
		ring.z_index = -1
		ring.draw.connect(_ring)
		add_child(ring)

	func glow() -> float:
		var ms := Game.now() - since
		if not lit:
			return clampf(1.0 - ms / 130.0, 0.0, 1.0)
		if Game.now() < low_until:
			return 0.45
		return minf(1.0, ms / 200.0) + 0.16 * sin(PI * clampf(ms / 420.0, 0.0, 1.0))

	func warm() -> bool:
		## It can be lit again.
		return not lit and Game.now() - since >= COLD

	func burns() -> void:
		if lit:
			return
		lit = true
		since = Game.now()
		remove_from_group("foe")
		Sparks.fly(get_parent(), global_position, 9, 4.0, 22.0)
		FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -22))

	func goes_out() -> void:
		if lit:
			lit = false
			since = Game.now()

	func takes(night: Night) -> void:
		## It takes a bite for him.
		FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -22))
		night.ring_at(global_position, POOL, FIRE[1])
		Sparks.fly(get_parent(), global_position, 12, 14.0, 26.0)
		Game.shake(2, 120)
		goes_out()

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if warm():
			burns()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		if lit:
			sprite.frame = 8 if Game.now() < low_until else 8 + ms / STEP if ms < 3 * STEP else posmod(Game.now() / 125 + int(position.x), 4)
		else:
			sprite.frame = 5 + ms / 125 % 3 if ms < COLD else 4
		if warm() and not is_in_group("foe"):
			add_to_group("foe")
		ring.visible = warm()
		if ring.visible:
			ring.queue_redraw()

	func _ring() -> void:
		## The wick still glows, and a ring says where a blow lights it.
		var t := Game.now()
		if t / 415 % 2 == 0:
			Mirrors.ring(ring, Vector2.ZERO, 13.0, FIRE[1])
		ring.draw_rect(Rect2(-1, -18, 1, 1), FIRE[1 if t / 166 % 2 else 2])
		for i in 2:
			var k := float((t + i * 300) % 600) / 600.0
			ring.draw_rect(Rect2(roundf(-1.0 + 2.0 * sin(k * 7.0 + i * 3.0)), roundf(-20.0 - 9.0 * k), 1, 1), FIRE[1 if k < 0.5 else 2])


class Puppet extends Node2D:
	## A shadow on the floor, from its outlines (pip-shadows.json): each part turns about its joint. It lies away from him, `way`, its upper
	## side up the picture whichever way that is.
	const LEAN := 0.86                                 # the floor is this flat under it (night.gdshader)

	var what := "wolf"
	var at := Vector2.ZERO                             # where it begins,
	var way := Vector2.RIGHT                           # which way it goes (on its own ground),
	var out := 0.0                                     # so many px out along it,
	var least := -INF                                  # (no part of it lies nearer than that)
	var grow := 1.0                                    # and how big it is
	var turns := {}                                    # of its parts, in degrees
	var thin := {}                                     # a wing seen from the side
	var smear := []                                    # the way a blade has just come: [the part, from, to (degrees), how near and how far out]
	var data: Dictionary = Game.data("enemies/pip-shadows.json")
	var cuts := {}                                     # of each part, its triangles

	func _init() -> void:
		z_index = -8
		visible = false

	static func toward(from: Vector2, to: Vector2) -> Vector2:
		## The way, and how far, on its ground.
		return (to - from) / Vector2(1, LEAN)

	func put(u: float, w: float) -> Vector2:
		var k: float = data[what]["size"] * grow
		var x := maxf(u * k + out, least)
		var y := w * k * (-1.0 if way.x >= -0.001 else 1.0)
		return at + Vector2(way.x * x - way.y * y, (way.y * x + way.x * y) * LEAN)

	func on(part: String, u: float, w: float) -> Vector2:
		## A place on one of its parts.
		var j: Array = data[what]["parts"][part]["at"]
		var t := deg_to_rad(turns.get(part, 0.0))
		w *= thin.get(part, 1.0)
		return put(j[0] + cos(t) * u - sin(t) * w, j[1] + sin(t) * u + cos(t) * w)

	func _process(_dt: float) -> void:
		if visible:
			queue_redraw()

	func _draw() -> void:
		var parts: Dictionary = data[what]["parts"]
		var shapes := {}
		for n in parts:
			var pts := PackedVector2Array()
			for q in parts[n]["points"]:
				pts.append(on(n, q[0], q[1]))
			shapes[n] = pts
			if not cuts.has(what + n):
				cuts[what + n] = Geometry2D.triangulate_polygon(PackedVector2Array(parts[n]["points"].map(func(q): return Vector2(q[0], q[1]))))
		if smear:
			var arc := PackedVector2Array()
			var was: float = turns.get(smear[0], 0.0)
			for i in 9:
				turns[smear[0]] = lerpf(smear[1], smear[2], i / 8.0)
				arc.append(on(smear[0], smear[4], 0.0))
			for i in range(8, -1, -1):
				turns[smear[0]] = lerpf(smear[1], smear[2], i / 8.0)
				arc.append(on(smear[0], lerpf(smear[4], smear[3], i / 8.0), 0.0))
			turns[smear[0]] = was
			for i in 8:
				draw_colored_polygon(PackedVector2Array([arc[i], arc[i + 1], arc[16 - i], arc[17 - i]]), SMEAR)
		for off in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1), Vector2.ZERO]:
			for n in shapes:
				var pts: PackedVector2Array = shapes[n]
				for i in pts.size():
					pts[i] += off
				RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), cuts[what + n], pts, PackedColorArray([RIM if off else DARK]))
				for i in pts.size():
					pts[i] -= off
				shapes[n] = pts
		for e in data[what]["eyes"]:
			draw_circle(on(e["part"], e["at"][0], e["at"][1]), maxf(1.0, float(e["r"]) * float(data[what]["size"]) * grow), PALE)


class Hand extends Node2D:
	## Out of the floor, three times as big as his whole head and shoulders. Its plan says from when on it shows which drawing, and when it slides where.
	enum { FROM_LEFT, FROM_RIGHT, FROM_ABOVE, FROM_BELOW, GRABS }

	var small := false                                 # (those that snatch round him as he shouts are only as big as Lio)
	var row := 0
	var plan: Array = []                               # [[ms, its drawing (-1: none)]...]; the last one is its end
	var goal := Vector2.INF
	var slides := [0, 1]                               # ms: from when to when
	var from := Vector2.ZERO
	var born := Game.now()
	var sprite: Sprite2D

	func _ready() -> void:
		add_to_group("bedtime")
		from = position
		sprite = Bedtime.picture("hand", Vector2i(56, 72), Vector2i(28, 67)) if small else Bedtime.picture("big", Vector2i(84, 108), Vector2i(42, 101))
		add_child(sprite)
		_process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var f := -1
		for p in plan:
			if ms >= int(p[0]):
				f = p[1]
		if ms >= int(plan[-1][0]):
			queue_free()
			return
		sprite.visible = f >= 0
		sprite.frame = row * sprite.hframes + maxi(0, f)
		if goal != Vector2.INF:
			var k := clampf(float(ms - slides[0]) / (slides[1] - slides[0]), 0.0, 1.0)
			position = from.lerp(goal, k * k).round()

	func goes() -> void:
		## Back into the floor, now.
		var ms := Game.now() - born
		plan = [[0, 1], [ms + 60, 0], [ms + 120, -1]]

	static func fingers(parent: Node, at: Vector2) -> void:
		## BOO!: all round him they snatch out of the floor.
		for i in 9:
			var h := Hand.new()
			var late := i % 3 * 28
			h.small = true
			h.row = GRABS
			h.plan = [[0, -1], [late, 0], [late + 60, 1], [late + 230, 0], [late + 320, -1]]
			h.position = (at + Vector2.from_angle((i + 0.5) / 9.0 * TAU) * ShadowedPip.LOUD * 0.8 * Vector2(1, FLAT)).round()
			parent.add_child(h)


class Grab extends Hand:
	## From under the bed: where he stands a ring closes, and fingers come up behind him; then it is out before him, and shut.
	const WIDE := 30.0

	var him: ShadowedPip
	var tells := 500
	var marker := Boss.Marker.new()
	var struck := false

	func _ready() -> void:
		row = GRABS
		plan = [[0, -1], [tells * 2 / 5, 0], [tells - 60, 1], [tells, 4], [tells + 83, 2], [tells + 166, 5], [tells + 380, 1], [tells + 440, 0], [tells + 500, -1]]
		super()
		marker.z_index = -1
		get_parent().add_child(marker)
		marker.mark(position, WIDE)
		_stands(-8)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if marker.landed_at < 0:
			marker.progress = clampf(float(ms) / tells, 0.0, 1.0)
		if not struck and ms >= tells:
			struck = true
			marker.land()
			_stands(6)
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			for s in [-1, 1]:
				Bedtime.puff(get_parent(), "step-dust", marker.position + Vector2(s * 17, 2), 0)
			if hero and marker.holds(hero.global_position):
				him.bites(hero, marker.position + Vector2(0, 1), "under")

	func _stands(y: int) -> void:
		## So far before or behind the ring's middle, for who covers whom; its picture stays where it is.
		position = marker.position + Vector2(0, y)
		sprite.position.y = -y

	func goes() -> void:
		marker.visible = false
		struck = true
		super()

	func _exit_tree() -> void:
		marker.queue_free()


class Heap extends Actor:
	## An empty blanket, in the shape of him. Who strikes it is told off. It can't lie still for long, either.
	const LEAPS := 498                                 # ms after the blow, or after it could wait no longer

	var him: ShadowedPip
	var jumped := -1
	var struck := false
	var marker := Boss.Marker.new()

	func _ready() -> void:
		add_to_group("bedtime")
		add_to_group("heaps")
		max_hp = 1
		hp = 1
		make_sprite(Game.tex(SHEET % "heap"), Vector2i(100, 100), Vector2i(50, 89), Vector2i(37, 7))
		add_box(Vector2(24, 8), FOES)
		collision_mask = 0
		marker.z_index = -1
		marker.visible = false
		get_parent().add_child.call_deferred(marker)

	func lies() -> void:
		## It has come to rest: a blow finds it now.
		add_to_group("foe")

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		jumps()

	func jumps() -> void:
		if jumped >= 0:
			return
		jumped = Game.now()
		remove_from_group("foe")
		marker.mark(global_position, ShadowedPip.LOUD)
		Game.shake(1, 80)

	func _physics_process(_dt: float) -> void:
		if jumped < 0:
			sprite.frame = posmod(Game.now() / 125 + int(position.x), 4)
			return
		var ms := Game.now() - jumped
		sprite.frame = sprite.hframes + (0 if ms < LEAPS - STEP else 1 if ms < LEAPS else 2 + (ms - LEAPS) / STEP % 2)
		if marker.landed_at < 0:
			marker.progress = clampf(float(ms) / LEAPS, 0.0, 1.0)
		if not struck and ms >= LEAPS:
			struck = true
			marker.land()
			Shout.boo(get_parent(), global_position)
			Hand.fingers(get_parent(), global_position)
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			if hero and marker.holds(hero.global_position):
				him.bites(hero, global_position, "hide")
		if ms >= LEAPS + 415:
			goes()

	func goes() -> void:
		if is_queued_for_deletion():
			return
		Bedtime.puff(get_parent(), "smoke-hop", global_position + Vector2(0, -16))
		queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Shout extends Sprite2D:
	## BOO!
	const LASTS := 620
	var born := Game.now()

	static func boo(parent: Node, at: Vector2) -> void:
		var s := Shout.new()
		s.position = Vector2(clampf(at.x, Stage.LEFT + 46.0, Stage.RIGHT - 46.0), maxf(at.y - 74.0, 26.0)).round()
		parent.add_child(s)
		Game.shake(3, 200)

	func _ready() -> void:
		texture = Game.tex(SHEET % "boo")
		hframes = texture.get_width() / 88
		z_index = 41

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		frame = 0 if ms < 34 else 1 if ms < 117 else 2 + ms / 100 % 2
		visible = ms < LASTS - 130 or ms / 33 % 2 == 0
		if ms >= LASTS:
			queue_free()


class Wind extends Node2D:
	## Fwooo: his breath, in streaks that curl at their ends.
	const LASTS := 560.0
	var way := Vector2.RIGHT
	var half := PI
	var far := 150.0
	var born := Game.now()
	var streaks: Array = []

	func _ready() -> void:
		z_index = 2
		for i in (44 if half > 2.0 else 20):
			streaks.append([randf_range(-half, half) * 0.92, randf() * 0.45, randf_range(0.7, 1.0), randf_range(-8, 8), 1 if randf() < 0.5 else -1])

	func _process(_dt: float) -> void:
		if Game.now() - born >= LASTS:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := (Game.now() - born) / LASTS
		for s: Array in streaks:
			var head := (k * 1.5 - float(s[1])) * far * float(s[2])
			var end := far * float(s[2])
			for i in 26:
				var d := head - i
				if d < 8.0 or d > end:
					continue
				var u := maxf(0.0, (d - end + 26.0) / 26.0)                                  # the curl
				var p := (way.rotated(s[0]) * (d - 9.0 * u * u) + Vector2(0, float(s[3]) - 9.0 * u * float(s[4]) * sin(u * 2.6))) * Vector2(1, 0.7) + Vector2(0, -16)
				draw_rect(Rect2(p.round(), Vector2.ONE), PALE if i < 10 else Color(PALE, 0.55) if i < 18 else Color(RIM, 0.55))


class Sparks extends Node2D:
	## From fire: up, a little to and fro, white, gold, red, out.
	var bits: Array = []                               # of each: where, how it goes, when it began, how long it lasts, its sway
	var born := Game.now()

	static func fly(parent: Node, from: Vector2, n: int, wide: float, high: float) -> void:
		var s := Sparks.new()
		s.position = from.round()
		for i in n:
			s.bits.append([Vector2(randf_range(-wide, wide), -randf() * high), Vector2(randf_range(-9, 9), randf_range(-42, -16)), randi() % 90, randi_range(300, 620), randf() * TAU])
		parent.add_child(s)

	func _ready() -> void:
		z_index = 3

	func _process(_dt: float) -> void:
		if Game.now() - born > 720:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for b in bits:
			var ms := Game.now() - born - int(b[2])
			var k := float(ms) / int(b[3])
			if ms >= 0 and k < 1.0:
				var p: Vector2 = b[0] + b[1] * (ms / 1000.0) + Vector2(2.0 * sin(k * 6.0 + b[4]), 0)
				draw_rect(Rect2(p.round(), Vector2.ONE * (2 if k < 0.3 else 1)), FIRE[mini(3, int(k * 4.0))])


class Eyes extends Node2D:
	## Pairs of them, in the dark along the walls and under the trees. They open one after another, blink, and watch Lio; from light, and from him, they shrink.
	const PLACES := [Vector2(-106, 64), Vector2(-8, 46), Vector2(83, 44), Vector2(179, 46), Vector2(256, 58), Vector2(349, 72), Vector2(-189, 120), Vector2(-167, 206),
		Vector2(-197, 268), Vector2(426, 110), Vector2(410, 190), Vector2(434, 262), Vector2(-122, 128), Vector2(362, 150), Vector2(-66, 296), Vector2(59, 294),
		Vector2(189, 290), Vector2(309, 292), Vector2(40, 108), Vector2(213, 190)]
	const CELL := Vector2(15, 9)

	var night: Night
	var pairs: Array = []                              # of each: where, its sort, open since (or -1), until, shut until
	var open := false
	var sheet: Texture2D

	func _ready() -> void:
		z_index = -2
		sheet = Game.tex(SHEET % "eyes")
		for i in PLACES.size():
			pairs.append([PLACES[i], [1, 0, 2][i % 3], -1, 0, 0])

	func opens() -> void:
		open = true
		for i in pairs.size():
			pairs[i][4] = Game.now() + 260 + i * 140

	func shuts() -> void:
		open = false

	func _process(_dt: float) -> void:
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		for p in pairs:
			var shy: bool = not open or night.light_at(p[0]) != null or hero and hero.global_position.distance_to(p[0]) < 30.0
			if p[2] < 0:
				if not shy and t >= p[4]:
					p[2] = t
					p[3] = t + randi_range(1800, 5200)
			elif shy or t >= p[3]:
				p[2] = -1
				p[4] = t + (900 if shy else 130)
		queue_redraw()

	func _draw() -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		for p in pairs:
			if p[2] < 0:
				continue
			var ms: int = Game.now() - p[2]
			var f := mini(2, ms / 66)
			if f == 2 and hero and absf(hero.global_position.x - p[0].x) > 26.0:
				f = 3 if hero.global_position.x > p[0].x else 4
			draw_texture_rect_region(sheet, Rect2(p[0] - Vector2(7, 5), CELL), Rect2(Vector2(f, p[1]) * CELL, CELL))
