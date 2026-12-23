class_name Fogbound
extends RefCounted
## What comes with the Lost Caravan (lost_caravan.gd; the pictures: art/src/handdrawn/caravan/things.py):
## Fog: it stands round the temple and lies on its floor, and the wagon's lanterns shine through it. Ruts: where its wheels went. Lane: the way
## that an arm or the wagon is about to take. Arm: out of its canvas, as long as it has to be; struck, it lets go. Light: what it took from
## Lio. Piece: of its load; a blow bats it back. Wheel: one it has lost. Cart: a barrel cart of its train, made of fog. Shout: MINE!

const SHEET := "enemies/caravan-%s.png"
const PALE := Color8(0xB2, 0xB4, 0xE0)
const MIST := Color8(0x88, 0x88, 0xBC)
const FIRE := [Color8(0xFF, 0xF8, 0xD6), Color8(0xFF, 0xE0, 0x84), Color8(0xFF, 0x7A, 0x30), Color8(0x7E, 0x26, 0x2E)]
const GROUND := Vector2(1, 0.62)                       # it is this flat under the lanes (Boss.Marker.FLAT_RING)
const STEP := 83                                       # ms: a drawing


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func dust(parent: Node, at: Vector2) -> void:
	FX.impact(parent, "step-dust", at, 0).modulate = Color8(0xC4, 0xC2, 0xEE)


static func sparks(parent: Node, at: Vector2, n: int, wide: float, high: float) -> void:
	Bedtime.Sparks.fly(parent, at, n, wide, high)


class Fog extends Node2D:
	## Two layers of it (fog.gdshader): this one lies on the floor, the other goes over everyone, thick round the edges.
	const CREEPS := 70.0                               # px a second
	const BURNS := 0.24                                # px each ms: from where the wagon falls, outward

	var wants := 14.0                                  # how far in from the edges it is on its way to come,
	var reach := -30.0                                 # and has come
	var wants_low := 0.62                              # how much of it lies on the floor
	var low := 0.0
	var lamps: Array[Vector3] = []                     # x, y, and how far they shine
	var eyes := 0                                      # so many of them, the first ones, look out of it
	var columns: Array = []                            # they have the colours of the evening in it
	var dawn := Vector2.ZERO
	var ended := -1
	var over := Node2D.new()

	func _init() -> void:
		z_index = -7
		over.z_as_relative = false
		over.z_index = 38
		for n: Node2D in [self, over]:
			n.material = ShaderMaterial.new()
			n.material.shader = preload("res://shaders/fog.gdshader")
			n.draw.connect(func() -> void: n.draw_rect(Rect2(-64, -172, 368, 652), Color.WHITE))
		over.material.set_shader_parameter("high", true)
		add_child(over)

	func _ready() -> void:
		for s in get_parent().get_children():
			if s is Sprite2D and s.material == null:
				s.material = ShaderMaterial.new()
				s.material.shader = Actor.FLASH
				columns.append(s)

	func burns(from: Vector2) -> void:
		dawn = from
		ended = Game.now()

	func gone() -> bool:
		return ended >= 0 and (Game.now() - ended) * BURNS > 420.0

	func _process(dt: float) -> void:
		reach = move_toward(reach, wants, CREEPS * dt)
		low = move_toward(low, wants_low, dt * 0.7)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		var shine := lamps.duplicate()
		var n := shine.size()
		shine.resize(4)
		var now := {"reach": maxf(0.0, reach), "lies": low, "who": hero.global_position if hero else Vector2(-999, 0), "lamps": shine, "n": n, "eyes": eyes,
			"dawn": dawn, "goes": 0.0 if ended < 0 else maxf(0.1, (Game.now() - ended) * BURNS)}
		for k in now:
			material.set_shader_parameter(k, now[k])
			over.material.set_shader_parameter(k, now[k])
		for s: Sprite2D in columns:
			var burnt := ended >= 0 and ((s.position - dawn) / Vector2(1, 0.8)).length() < (Game.now() - ended) * BURNS
			s.material.set_shader_parameter("tod", 0 if burnt or low < 0.3 else 2)
		if gone():
			visible = false


class Ruts extends Node2D:
	## Two lines on the floor that fade.
	const LASTS := 2400
	const DEEP := Color8(0xA6, 0x9C, 0xC0)             # a multiply
	const FAINT := Color8(0xCC, 0xC6, 0xDC)
	var marks: Array = []                              # of each: where, since when

	func _init() -> void:
		z_index = -8
		material = CanvasItemMaterial.new()
		material.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL

	func at(p: Vector2) -> void:
		marks.append([p.round(), Game.now()])

	func _process(_dt: float) -> void:
		while marks and Game.now() - int(marks[0][1]) > LASTS:
			marks.pop_front()
		queue_redraw()

	func _draw() -> void:
		var seen := {}
		for m: Array in marks:
			var age := Game.now() - int(m[1])
			if not seen.has(m[0]) and (age < LASTS * 0.75 or int(m[0].x + m[0].y) % 2 == 0):
				seen[m[0]] = true
				draw_rect(Rect2(m[0], Vector2(2, 1)), DEEP if age < LASTS / 2 else FAINT)


class Lane extends Node2D:
	## A band on the ground along a line that may bend, red, filling from its start on, white as it is taken (as Boss.Marker).
	const SEG := 2.0                                   # px between the points of `fine`
	const MOST := 24                                   # points that its shader takes

	var way := PackedVector2Array()
	var fine := PackedVector2Array()                   # the same way, a point every 2 px
	var total := 0.0                                   # px
	var wide := 12.0
	var progress := 0.0
	var landed_at := -1

	func _init() -> void:
		z_index = -1
		visible = false
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/lane.gdshader")

	func mark(points: PackedVector2Array, half: float) -> void:
		way = points
		wide = half
		fine = PackedVector2Array([way[0]])
		var left := SEG
		total = 0.0
		for i in way.size() - 1:
			var far := way[i].distance_to(way[i + 1])
			var on := left
			while on <= far:
				fine.append(way[i].lerp(way[i + 1], on / far))
				on += SEG
			left = on - far
			total += far
		progress = 0.0
		landed_at = -1
		visible = true

	func land() -> void:
		landed_at = Game.now()

	func at(s: float) -> Vector2:
		return fine[clampi(roundi(s / SEG), 0, fine.size() - 1)]

	func along(s: float) -> Vector2:
		## The way it goes there.
		return at(s - 6.0).direction_to(at(s + 6.0))

	func holds(p: Vector2) -> bool:
		return apart(p) <= wide

	func apart(p: Vector2) -> float:
		## How far off that is, on the ground.
		var least := INF
		for i in way.size() - 1:
			var a := way[i] / GROUND
			var b := way[i + 1] / GROUND
			least = minf(least, Geometry2D.get_closest_point_to_segment(p / GROUND, a, b).distance_to(p / GROUND))
		return least

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS:
			visible = false
		if visible:
			var pts := way.duplicate()
			pts.resize(MOST)
			material.set_shader_parameter("way", pts)
			material.set_shader_parameter("n", way.size())
			material.set_shader_parameter("wide", wide)
			material.set_shader_parameter("fill", ceilf(progress * 6.0) / 6.0)
			material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
			queue_redraw()

	func _draw() -> void:
		if way.is_empty():
			return
		var r := Rect2(way[0], Vector2.ZERO)
		for p in way:
			r = r.expand(p)
		draw_rect(r.grow(ceilf(wide) + 1.0), Color.WHITE)


class Arm extends Actor:
	## It comes along its lane as its time is up, and closes on what is there. Lio's light is the wagon's then, once the hand is back with it.
	## A blow anywhere on it hurts the wagon, and it lets go of what it has.
	const OUT := 520.0                                 # px a second: out,
	const BACK := 320.0                                # home,
	const FLEES := 620.0                               # and home when it was struck
	const GRIP := 13.0                                 # px
	const LINE := Color8(0x1A, 0x11, 0x2A)
	const CLOTH := [Color8(0x4B, 0x6A, 0x94), Color8(0x2C, 0x40, 0x6A), Color8(0x1C, 0x28, 0x4A), Color8(0x7A, 0x9C, 0xC2)]
	enum { WAITS, REACHES, HOLDS, HOME }

	var him: LostCaravan
	var lane := Lane.new()
	var waits := 600.0                                 # ms until it sets off
	var stays := 260.0                                 # ms that it is out there
	var grabs := true                                  # it is after Lio
	var from_high := 27.0                              # px over the ground: where it comes out,
	var to_high := 9.0                                 # and where it is going
	var does := WAITS
	var ms := 0.0
	var far := 0.0
	var has := 0                                       # the light that it took
	var struck := false
	var brings: Node2D                                 # what else it fetches
	var hand: Sprite2D
	var bits: Texture2D
	var under := Node2D.new()                          # its shadow

	func _ready() -> void:
		thing = true
		high = 11.0
		max_hp = 1
		hp = 1
		collision_layer = 0
		collision_mask = 0
		add_to_group("fogbound")
		material = ShaderMaterial.new()
		material.shader = FLASH
		hand = Fogbound.picture("hand", Vector2i(40, 40), Vector2i(20, 20))
		hand.use_parent_material = true
		bits = Game.tex(SHEET % "sleeve")
		under.z_index = -1
		under.material = CanvasItemMaterial.new()
		under.material.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		under.draw.connect(_shade)
		add_child(under)
		add_child(hand)
		get_parent().add_child(lane)
		_places()

	func _places() -> void:
		## It is as near to us as its hand (who stands behind that is behind the arm).
		position = Vector2(0, maxf(lane.at(lane.total).y, 0.0) + 3.0)

	func nearest(at: Vector2) -> Vector2:
		var best := lane.at(far)
		var s := 0.0
		while s < far:
			if lane.at(s).distance_squared_to(at) < best.distance_squared_to(at):
				best = lane.at(s)
			s += 6.0
		return best

	func take_hit(dmg: int, from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if struck or not does in [REACHES, HOLDS]:
			return
		struck = true
		remove_from_group("foe")
		flash_until = Game.now() + 83
		var at := nearest(from)
		if has:                                        # it falls out of its fingers
			Light.falls(him, lane.at(far), at + from.direction_to(at) * -16.0, has)
			has = 0
		does = HOME
		him.stung(dmg, from, tier, at)

	func _physics_process(dt: float) -> void:
		material.set_shader_parameter("amount", 1.0 if Game.now() < flash_until else 0.0)
		if him.frozen() and does != HOME:
			return
		ms += dt * 1000.0
		match does:
			WAITS:
				if lane.landed_at < 0:
					lane.progress = clampf(ms / waits, 0.0, 1.0)
				if ms >= waits:
					lane.land()
					does = REACHES
					ms = 0.0
					_places()
					add_to_group("foe")
			REACHES:
				far = minf(lane.total, far + OUT * dt)
				var hero := get_tree().get_first_node_in_group("hero") as Hero
				if grabs and hero and ((hero.global_position - lane.at(far)) / GROUND).length() <= GRIP:
					has = him.takes(hero, lane.at(maxf(0.0, far - 20.0)))
					grabs = has == 0
				if has or far >= lane.total:
					does = HOLDS
					ms = 0.0
			HOLDS:
				if ms >= stays:
					does = HOME
					remove_from_group("foe")
			HOME:
				far -= (FLEES if struck else BACK) * dt
				if far <= 0.0:
					if has:
						him.loads(has)
					goes()
					return
		if is_instance_valid(brings) and does == HOME:
			brings.position = lane.at(far)

	func goes() -> void:
		remove_from_group("foe")
		queue_free()

	func _exit_tree() -> void:
		lane.queue_free()

	func _over(s: float) -> Vector2:
		## So many px along it, in the air, and it is never quite still.
		var up := lerpf(from_high, to_high, smoothstep(0.0, 0.75, s / maxf(1.0, lane.total)))
		var sway := sin(s / 15.0 - Game.now() / (45.0 if struck else 110.0)) * (3.4 if struck else 1.8) * sin(PI * clampf(s / maxf(1.0, far), 0.0, 1.0))
		return lane.at(s) + lane.along(s).orthogonal() * sway - Vector2(0, up)

	func _process(_dt: float) -> void:
		hand.visible = does != WAITS and far > 4.0
		if hand.visible:
			var on := _over(far)
			hand.position = (on - position).round()
			var way := (on - _over(maxf(0.0, far - 9.0))).angle()
			var how := 0 if struck or does == REACHES and far < lane.total - 26.0 else 1 if does == REACHES else 3 if has else 2
			hand.frame = posmod(roundi(way / (PI / 8.0)), 16) * hand.hframes + how
		queue_redraw()
		under.queue_redraw()

	func _draw() -> void:
		if does == WAITS or far < 5.0:
			return
		var mid := PackedVector2Array()
		var shade := PackedVector2Array()
		var dark := PackedVector2Array()
		var lit := PackedVector2Array()
		var n := maxi(2, int(far / 3.0))
		var pts := PackedVector2Array()
		for i in n + 1:
			pts.append(_over(far * i / n) - position)
		for i in n + 1:
			var side := (pts[mini(n, i + 1)] - pts[maxi(0, i - 1)]).normalized().orthogonal()
			var sun := side.dot(Vector2(-0.5, -0.87))                                       # the light comes from up there
			mid.append(pts[i])
			shade.append(pts[i] - side * sun * 1.5)
			dark.append(pts[i] - side * sun * 2.9)
			lit.append(pts[i] + side * sun * 2.6)
		draw_polyline(mid, LINE, 10.4)
		draw_polyline(mid, CLOTH[0], 8.4)
		draw_polyline(shade, CLOTH[1], 5.0)
		draw_polyline(dark, CLOTH[2], 2.4)
		draw_polyline(lit, CLOTH[3], 1.8)
		var s := far - 24.0
		var i := 0
		while s > 8.0:                                 # its seams, and a patch on every elbow
			draw_texture_rect_region(bits, Rect2((_over(s) - position).round() - Vector2(6, 6), Vector2(12, 12)), Rect2(12 * (6 if i % 3 == 1 else 5), 0, 12, 12))
			s -= 17.0
			i += 1

	func _shade() -> void:
		if does == WAITS or far < 5.0:
			return
		var pts := PackedVector2Array()
		var n := maxi(2, int(far / 5.0))
		for i in n + 1:
			pts.append(lane.at(far * i / n) - position)
		under.draw_polyline(pts, SHADOW_SHADE, 6.0)


class Light extends Node2D:
	## It was Lio's, and is again if he comes for it in time. When the wagon falls all that it had flies back to him.
	const LIES_MS := 4600
	const FLIES_MS := 360.0
	const NEAR := 13.0

	var him: LostCaravan
	var from := Vector2.ZERO
	var goal := Vector2.ZERO
	var worth := 5
	var seeks := false                                 # it goes to him by itself
	var born := Game.now()
	var taken := -1
	var sprite: Sprite2D

	static func falls(him: LostCaravan, from: Vector2, to: Vector2, worth: int, seeks := false) -> void:
		var l := Light.new()
		l.him = him
		l.from = from
		l.goal = him.inside(to)
		l.worth = worth
		l.seeks = seeks
		him.get_parent().add_child(l)

	func _ready() -> void:
		add_to_group("fogbound")
		position = from
		sprite = Fogbound.picture("light", Vector2i(16, 16), Vector2i(8, 8))
		add_child(sprite)

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		var up := 6.0 + 1.6 * sin((t - born) / 260.0)
		if taken >= 0:
			sprite.frame = mini(9, 6 + (t - taken) / 60)
			if t - taken >= 230:
				queue_free()
			return
		var k := minf(1.0, (t - born) / FLIES_MS)
		if seeks and hero:
			k = clampf((t - born) / 640.0, 0.0, 1.0)
			position = from.lerp(goal, minf(1.0, k * 2.2)).lerp(hero.global_position, k * k * k)
			up = 12.0 + 26.0 * sin(PI * k)
		else:
			position = from.lerp(goal, k)
			up += 24.0 * sin(PI * k) + 12.0 * (1.0 - k)
		sprite.position.y = -roundf(up)
		sprite.frame = (t - born) / STEP % 6
		visible = seeks or t - born < LIES_MS - 1300 or t / 100 % 2 == 0
		if hero and not hero.dead and (k >= 1.0 if seeks else k > 0.6 and ((hero.global_position - position) / GROUND).length() < NEAR):
			taken = t
			visible = true
			hero.hp = mini(hero.max_hp, hero.hp + worth)
			Game.hero_hp = hero.hp
			Fogbound.sparks(get_parent(), hero.global_position + Vector2(0, -8), 9, 8.0, 14.0)
		elif not seeks and t - born >= LIES_MS:
			taken = t                                  # out it goes

	static func under_cloth(ci: CanvasItem, at: Vector2, i: int) -> void:
		## One that shines through its canvas.
		var big := (Game.now() / 166 + i * 2) % 5 < 3
		at = at.round()
		for y in range(-3, 4):
			for x in range(-3, 4):
				var d := absi(x) + absi(y)
				if d <= (3 if big else 2):
					if d > 1 and (x + y) % 2:
						continue
					ci.draw_rect(Rect2(at + Vector2(x, y), Vector2.ONE), FIRE[0] if d == 0 else FIRE[1] if d <= 1 else Color8(0xC8, 0x7A, 0x5E))


class Piece extends Actor:
	## A crate, a barrel or a sack. It comes down in its ring and lies there; a blow bats it away, and into the wagon if that is the way it goes.
	const HIGH := 44.0
	const WIDE := 15.0
	const BATTED := 290.0                              # px a second
	const SLIDES := 74.0                               # px, if nothing is in its way
	enum { COMES, LIES, FLIES, GONE }

	var him: LostCaravan
	var kind := 0
	var from := Vector2.ZERO
	var from_high := 40.0
	var goal := Vector2.ZERO
	var waits := 0.0                                   # ms until it is thrown,
	var takes := 720.0                                 # and until it comes down
	var does := COMES
	var ms := 0.0
	var way := Vector2.ZERO
	var home := false                                  # it is on its way into the wagon
	var marker := Boss.Marker.new()

	func _ready() -> void:
		thing = true
		high = 8.0
		max_hp = 1
		hp = 1
		add_to_group("fogbound")
		add_to_group("cargo")
		make_sprite(Game.tex(SHEET % "cargo"), Vector2i(32, 32), Vector2i(16, 26), Vector2i(19, 7))
		add_box(Vector2(14, 8), 0)
		collision_mask = WALLS
		position = from
		marker.z_index = -1
		marker.visible = false
		get_parent().add_child(marker)
		_frame(1)
		visible = false

	func _frame(f: int) -> void:
		sprite.frame = kind * sprite.hframes + f

	func lies() -> bool:
		return does == LIES

	func _physics_process(dt: float) -> void:
		update_hit_reactions()
		if him.frozen() and does == COMES:
			return
		ms += dt * 1000.0
		match does:
			COMES:
				var k := clampf((ms - waits) / takes, 0.0, 1.0)
				if ms >= waits and not marker.visible and marker.landed_at < 0:
					marker.mark(goal, WIDE)
					visible = true
				if marker.landed_at < 0:
					marker.progress = k
				global_position = from.lerp(goal, k)
				sprite.position.y = -roundf(from_high * (1.0 - k) + 4.0 * HIGH * k * (1.0 - k))
				_frame(1 + int(ms / STEP) % 6)
				if k >= 1.0:
					_lands()
			FLIES:
				_flies(dt)

	func _lands() -> void:
		marker.land()
		does = LIES
		sprite.position.y = 0.0
		_frame(0)
		add_to_group("foe")
		Fogbound.dust(get_parent(), global_position)
		Game.shake(1, 100)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and marker.holds(hero.global_position):
			him.harms(hero, "throw", global_position + Vector2(0, -1))

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if does != LIES:
			return
		flash_until = Game.now() + 66
		does = FLIES
		ms = 0.0
		remove_from_group("foe")
		way = at.direction_to(global_position)
		from = global_position
		var to := him.nearest(global_position) - global_position
		home = him.here() and absf(way.angle_to(to)) < deg_to_rad(65)
		Game.shake(2, 120)

	func _flies(dt: float) -> void:
		var to := him.nearest(global_position) - global_position
		if home and him.here():
			way = way.slerp(to.normalized(), minf(1.0, dt * 14.0)) if way.dot(to) > 0.0 else to.normalized()
		else:
			home = false
		var left := 1.0 if home else clampf(1.0 - global_position.distance_to(from) / SLIDES, 0.0, 1.0)
		var stops := move_and_collide(way * BATTED * maxf(0.35, left) * dt) != null
		sprite.position.y = -roundf(11.0 * absf(sin(ms / 170.0)) * (1.0 if home else left))
		_frame(1 + int(ms / STEP) % 6)
		if home and to.length() < 17.0:
			him.bumped(self)
			breaks()
		elif not home and (left <= 0.0 or stops):      # it stays there
			does = LIES
			sprite.position.y = 0.0
			_frame(0)
			add_to_group("foe")

	func taken() -> void:
		## Back into the load.
		does = GONE
		remove_from_group("foe")
		remove_from_group("cargo")
		marker.visible = false
		var t := create_tween()
		t.tween_property(self, "global_position", him.global_position, 0.12)
		t.parallel().tween_property(sprite, "position:y", -30.0, 0.12)
		t.tween_callback(queue_free)

	func breaks() -> void:
		does = GONE
		remove_from_group("cargo")
		FX.impact(get_parent(), "smash-hit", global_position + Vector2(0, -12))
		Planks.fly(get_parent(), global_position, kind)
		goes(false)

	func goes(puffs := true) -> void:
		remove_from_group("foe")
		if puffs and visible:
			Wisps.rise(get_parent(), global_position + Vector2(0, -8))
		queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Planks extends Node2D:
	## What is left of a piece that has gone to pieces.
	const TONES := [[Color8(0x6C, 0x54, 0x68), Color8(0x4C, 0x38, 0x50)], [Color8(0x4B, 0x6A, 0x94), Color8(0x2C, 0x40, 0x6A)], [Color8(0x7F, 0x72, 0xA6), Color8(0x46, 0x3B, 0x6C)]]
	const LASTS := 520.0
	var kind := 0
	var bits: Array = []                               # of each: the way it flies (px in all), how high, how big, its tone
	var born := Game.now()

	static func fly(parent: Node, at: Vector2, kind: int) -> void:
		var p := Planks.new()
		p.kind = kind
		p.position = at.round()
		for i in 11:
			var a := TAU * i / 11.0 + randf() * 0.4
			p.bits.append([Vector2(cos(a), sin(a) * 0.62) * randf_range(16.0, 38.0), randf_range(12.0, 26.0), Vector2(randi_range(2, 6), randi_range(1, 3)), i % 2])
		parent.add_child(p)

	func _process(_dt: float) -> void:
		if Game.now() - born >= LASTS:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := (Game.now() - born) / LASTS
		if k > 0.75 and Game.now() / 33 % 2:
			return
		for b: Array in bits:
			var p: Vector2 = b[0] * (1.0 - (1.0 - k) * (1.0 - k)) - Vector2(0, 8.0 * (1.0 - k) + 4.0 * float(b[1]) * k * (1.0 - k))
			var size: Vector2 = b[2] if int(k * 8.0) % 2 else Vector2(b[2].y, b[2].x)
			draw_rect(Rect2(p.round() - Vector2.ONE, size + Vector2(2, 2)), Color8(0x1A, 0x11, 0x2A))
			draw_rect(Rect2(p.round(), size), TONES[kind][b[3]])


class Wheel extends Node2D:
	## It rolls off, topples, and lies there until a hand comes for it.
	const ROLLS := 700.0
	var way := Vector2.RIGHT                           # px in all
	var from := Vector2.ZERO
	var born := Game.now()
	var sprite: Sprite2D
	var blob: Sprite2D

	func _ready() -> void:
		add_to_group("fogbound")
		from = position
		sprite = Fogbound.picture("wheel", Vector2i(36, 36), Vector2i(18, 30))
		blob = Actor.make_shadow(Vector2i(19, 5))
		add_child(blob)
		add_child(sprite)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < ROLLS:
			var k := ms / ROLLS
			position = (from + way * (1.0 - (1.0 - k) * (1.0 - k))).round()
			sprite.position.y = -roundf(absf(sin(k * PI * 3.0)) * 13.0 * (1.0 - k))
			var f := int(k * 13.0) % 3
			sprite.frame = f if way.x >= 0.0 else 2 - f
		else:
			sprite.position.y = 0.0
			sprite.frame = mini(7, 3 + int(ms - ROLLS) / STEP)

	func goes() -> void:
		Wisps.rise(get_parent(), position + Vector2(0, -4))
		queue_free()


class Cart extends Actor:
	## Half a barrel on two wheels, and somebody in it. It follows in the wagon's ruts, so far behind it. One blow, and it is fog.
	const CLOSE := Vector2(15, 11)                     # px: who is so near to its middle is run over

	var him: LostCaravan
	var gap := 60.0
	var out_at := -1                                   # it has come out of the fog, since then
	var gone_at := -1
	var fades_at := 0                                  # its train is no more, from then on
	var off := 0.0                                     # on its spot, it rocks

	func _ready() -> void:
		add_to_group("fogbound")
		add_to_group("carts")
		thing = true
		high = 14.0
		max_hp = 1
		hp = 1
		make_sprite(Game.tex(SHEET % "cart"), Vector2i(56, 56), Vector2i(28, 42), Vector2i(29, 9))
		add_box(Vector2(20, 8), 0)
		collision_mask = 0
		visible = false
		off = randf() * TAU

	func rides() -> bool:
		return out_at >= 0 and gone_at < 0

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		update_hit_reactions()
		if gone_at >= 0:
			var f := (t - gone_at) / STEP
			if f >= 4:
				queue_free()
			else:
				sprite.frame = (8 if dir in [6, 7, 0, 1, 2] else 9) * sprite.hframes + f
				shadow.visible = f < 2
			return
		if fades_at and t >= fades_at:
			goes()
			return
		if out_at < 0:
			if him.trail_far() < gap:
				return
			out_at = t
			visible = true
			add_to_group("foe")
			Wisps.rise(get_parent(), him.behind(gap) + Vector2(0, -12))
		var was := global_position
		global_position = him.behind(gap)
		var way := him.behind(gap - 8.0) - him.behind(gap + 8.0)
		if way.length() > 1.0:
			dir = Actor.dir8(way)
		if was.distance_to(global_position) < 0.2:
			sprite.position.y = -1.0 if sin(t / 90.0 + off) > 0.4 else 0.0
		else:
			sprite.position.y = 0.0
		sprite.frame = dir * sprite.hframes + (t - out_at) / STEP % 4
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and him.drives() and absf(hero.global_position.x - global_position.x) < CLOSE.x and absf(hero.global_position.y - global_position.y) < CLOSE.y:
			him.harms(hero, "cart", global_position)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if rides():
			Game.shake(2, 120)
			goes()

	func goes() -> void:
		if gone_at >= 0:
			return
		if out_at < 0:
			queue_free()
			return
		gone_at = Game.now()
		flash_until = gone_at + 33
		remove_from_group("foe")
		remove_from_group("carts")
		Wisps.rise(get_parent(), global_position + Vector2(0, -14), 9)


class Wisps extends Node2D:
	## Fog that something came out of, or has turned to.
	const LASTS := 620.0
	var bits: Array = []                               # of each: where, the way it drifts, how big, how late
	var born := Game.now()

	static func rise(parent: Node, at: Vector2, n := 6, wide := 15.0) -> void:
		var w := Wisps.new()
		w.position = at.round()
		w.z_index = 2
		for i in n:
			var a := TAU * i / n + randf() * 0.7
			w.bits.append([Vector2(cos(a) * wide, sin(a) * wide * 0.6) * randf_range(0.3, 1.0), Vector2(cos(a) * 14.0, randf_range(-20, -6)), randf_range(4.0, 7.5), randf() * 0.25])
		parent.add_child(w)

	func _process(_dt: float) -> void:
		if Game.now() - born >= LASTS:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for b: Array in bits:
			var k := clampf(((Game.now() - born) / LASTS - float(b[3])) / 0.75, 0.0, 1.0)
			var r := float(b[2]) * (minf(1.0, k * 5.0) if k < 0.2 else 1.0 - 0.75 * (k - 0.2) / 0.8)
			var at: Vector2 = (b[0] + b[1] * k).round()
			if k <= 0.0 or k >= 1.0:
				continue
			for y in range(-int(r * 0.7), int(r * 0.7) + 1):
				if k > 0.55 and (y + int(at.y)) % 2 or k > 0.8 and (y + int(at.y)) % 4:
					continue
				var w := roundf(sqrt(maxf(0.0, r * r - y * y * 2.04)))
				draw_rect(Rect2(at.x - w, at.y + y, 2.0 * w + 1.0, 1), PALE if y < r * 0.1 else MIST)


class Shout extends Sprite2D:
	## MINE!
	const LASTS := 720
	var born := Game.now()

	static func mine(parent: Node, at: Vector2) -> void:
		var s := Shout.new()
		s.position = Vector2(clampf(at.x, 40.0, 200.0), maxf(at.y, 30.0)).round()
		parent.add_child(s)

	func _ready() -> void:
		texture = Game.tex(SHEET % "mine")
		hframes = texture.get_width() / 76
		z_index = 51

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		frame = 0 if ms < 34 else 1 if ms < 117 else 2 + ms / 66 % 2
		visible = ms < LASTS - 160 or ms / 33 % 2 == 0
		if ms >= LASTS:
			queue_free()
