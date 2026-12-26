class_name Mirrors
extends RefCounted
## What the Mirror Knight's moves are made of (mirror_knight.gd; their pictures: art/src/handdrawn/mirrorknight/glass.py):
## Pool: still water over the whole floor, and all who stand on it upside down in it.
## Pane: a mirror that stands in it, and shows who is in front of it. Double: he himself, all glass. Echo: Lio, all glass, who does
## what he did a moment ago. Ray: light on its way from mirror to mirror. Blow: one that his shield throws back. Splinters.
## A mirror shows everyone the other way round: his sword is in his other hand.

const SHEET := "enemies/mirror-knight-%s.png"
const PALE := Color8(0xD6, 0xE8, 0xFA)
enum { GLASS, SEEN, WET, WATER, CRACK }                # the looks of mirror.gdshader


static func look(sprite: Sprite2D, which: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/mirror.gdshader")
	m.set_shader_parameter("look", which)
	sprite.material = m
	return m


static func flipped(facing: int) -> int:
	## The view that, turned about left to right, faces this way.
	return posmod(4 - facing, 8)


static func same(to: Sprite2D, as_: Sprite2D) -> void:
	for k in ["texture", "hframes", "vframes", "frame"]:
		to.set(k, as_.get(k))


static func bare(centred := false) -> Sprite2D:
	var s := Sprite2D.new()
	s.centered = centred
	return s


static func outline(on: Sprite2D) -> Sprite2D:
	## Lio's, on what hides him, as on a boss (Boss.ghost).
	var g := bare()
	g.material = ShaderMaterial.new()
	g.material.shader = preload("res://shaders/outline.gdshader")
	on.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	on.add_child(g)
	return g


static func outlines(g: Sprite2D, hero: Hero, on: Node2D) -> void:
	g.visible = hero != null and hero.global_position.y <= on.global_position.y
	if g.visible:
		same(g, hero.sprite)
		g.offset = hero.sprite.offset
		g.global_position = hero.sprite.global_position


static func ring(ci: CanvasItem, at: Vector2, r: float, tone: Color, wet := Callable()) -> void:
	## A ring on the water, a pixel wide. `wet(p)`: whether there is any at that place (none given: everywhere).
	var last := roundf(r)
	for y in range(0, int(r * 0.5) + 1):
		var out := roundf(sqrt(maxf(0.0, r * r - 4.0 * y * y)))
		var wide := maxf(1.0, last - out)
		for up in ([1, -1] if y else [1]):
			for p: Vector2 in [Vector2(at.x + out, at.y + y * up), Vector2(at.x - out - wide + 1.0, at.y + y * up)]:
				if wet.is_null() or wet.call(p):
					ci.draw_rect(Rect2(p, Vector2(wide, 1)), tone)
		last = out


class Pool extends Sprite2D:
	## It runs out from where he stands, dawn on it, and ripples under every step. In the second half of the fight it is cracked.
	const FAR := 420.0                                 # from the middle of the floor to its furthest corner, and more
	const SPREAD_MS := 1100.0
	const CRACK_MS := 420.0
	const RING_MS := 620.0
	const TONE := Color8(0xC8, 0xA0, 0xC8)

	var born := -1
	var cracked := -1
	var whole := false                                 # they close again
	var cracks := Mirrors.bare()
	var shown: Array = []                              # who is seen in it: [who, his sprite, the one that shows it]
	var hides: Node2D                                  # but not this one now
	var under: Node2D                                  # and this one though he isn't there
	var last := {}                                     # where each made his last ring
	var rings: Array = []
	var over := Node2D.new()

	func _init() -> void:
		centered = false
		offset = Stage.PICTURE                         # it lies in the temple as the temple is painted
		z_index = -9                                   # over the floor, under the shadows and the markers
		texture = Game.tex(SHEET % "pool")
		Mirrors.look(self, WATER)
		clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW                                  # it shows nothing beyond itself
		cracks.texture = Game.tex(SHEET % "cracks")
		cracks.offset = offset
		Mirrors.look(cracks, CRACK)
		cracks.material.set_shader_parameter("middle", Vector2(118, 160))
		add_child(cracks)
		over.draw.connect(_rings)
		add_child(over)

	func floods(from: Vector2) -> void:
		born = Game.now()
		material.set_shader_parameter("middle", from)

	func cracks_up() -> void:
		cracked = Game.now()

	func heals() -> void:
		whole = cracked >= 0
		cracked = Game.now() if whole else -1

	func shows(who: Node2D, its: Sprite2D) -> void:
		## This sprite of someone's is seen in it from now on. (One who comes up out of it, or sinks into it, is whole in it.)
		var s := Mirrors.bare()
		s.flip_v = true
		Mirrors.look(s, WET)
		shown.append([who, its, s])
		add_child(s)
		move_child(cracks, -1)
		move_child(over, -1)

	func rings_at(at: Vector2, big := 11.0) -> void:
		rings.append([at.round(), Game.now(), big])

	func _process(_dt: float) -> void:
		var t := Game.now()
		material.set_shader_parameter("radius", 0.0 if born < 0 else FAR * float(t - born) / SPREAD_MS)
		var k := 0.0 if cracked < 0 else minf(1.0, float(t - cracked) / CRACK_MS)
		cracks.material.set_shader_parameter("radius", FAR * (1.0 - k if whole else k))
		for one: Array in shown.duplicate():
			if not is_instance_valid(one[0]):
				one[2].queue_free()
				shown.erase(one)
				continue
			var who: Node2D = one[0]
			var its: Sprite2D = one[1]
			var s: Sprite2D = one[2]
			s.visible = who == under or who != hides and its.visible
			if not s.visible or its.texture == null:
				continue
			s.material.set_shader_parameter("radius", material.get_shader_parameter("radius"))
			s.material.set_shader_parameter("middle", material.get_shader_parameter("middle") - who.global_position.round())
			s.material.set_shader_parameter("near", who == under)
			Mirrors.same(s, its)
			s.flip_h = its.flip_h
			s.position = who.global_position.round()
			s.offset = Vector2(its.offset.x, 1.0 - its.texture.get_height() / its.vframes - its.offset.y - minf(0.0, its.position.y))
			if (last.get(who, Vector2.INF) as Vector2).distance_to(s.position) > 13.0:         # a ring for every step
				last[who] = s.position
				rings_at(s.position)
		over.queue_redraw()

	func _rings() -> void:
		rings = rings.filter(func(r): return Game.now() - r[1] < RING_MS)
		for r: Array in rings:
			var k := float(Game.now() - int(r[1])) / RING_MS
			if k < 0.75 or int(k * 40.0) % 2:
				Mirrors.ring(over, r[0], 4.0 + float(r[2]) * sqrt(k), TONE)


class Pane extends Actor:
	## A mirror. One blow breaks it.
	const SIZE := Vector2i(40, 72)
	const ANCHOR := Vector2i(20, 70)
	const RISE_MS := 332.0

	var him: MirrorKnight
	var born := 0
	var golden := false                                # he is in this one,
	var golden_at := 0                                 # since then
	var holds := false                                 # he looks out of it, or the picture of him does
	var act := "idle"                                  # as he stands in it, and since when
	var act_at := 0
	var glass := Mirrors.bare()
	var lio := Mirrors.bare()
	var knight := Mirrors.bare()
	var ghost: Sprite2D
	var broken := false

	func _ready() -> void:
		add_to_group("foe")
		add_to_group("panes")
		max_hp = 1
		hp = 1
		make_sprite(Game.tex(SHEET % "mirror"), SIZE, ANCHOR, Vector2i(35, 5))
		add_box(Vector2(30, 6), FOES)
		collision_mask = 0
		Mirrors.same(glass, sprite)
		glass.offset = sprite.offset
		glass.frame = 2
		Mirrors.look(glass, SEEN).set_shader_parameter("cut", 0.0)
		add_child(glass)
		move_child(glass, sprite.get_index())
		for s: Sprite2D in [lio, knight]:
			Mirrors.look(s, SEEN)
			s.flip_h = true
			glass.add_child(s)
		var light := Mirrors.bare()
		Mirrors.same(light, sprite)
		light.offset = sprite.offset
		light.frame = 3
		glass.add_child(light)
		ghost = Mirrors.outline(glass)
		_process(0.0)

	func up() -> bool:
		return not broken and Game.now() - born >= RISE_MS

	func shines() -> void:
		## He is in it: its frame is gold.
		golden = true
		golden_at = Game.now()
		FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -56))

	func poses(how: String) -> void:
		act = how
		act_at = Game.now()

	func _process(_dt: float) -> void:
		var t := Game.now()
		var k := clampf(float(t - born) / RISE_MS, 0.0, 1.0)
		sink(roundf(76.0 * (1.0 - k) * (1.0 - k)) if k < 1.0 else 0.0)                    # up out of the water
		glass.position = sprite.position
		glass.material.set_shader_parameter("cut", 100000.0 if k >= 1.0 else -sprite.position.y)
		sprite.frame = 1 if golden and (t - golden_at > 420 or (t - golden_at) % 166 < 83) else 0            # it flickers up, then it stays gold
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		lio.visible = not holds and hero != null and not hero.dead and hero.global_position.y > global_position.y
		Mirrors.outlines(ghost, hero, self)
		if lio.visible:                                # as deep in the glass as he is before it, only nearer
			var to := hero.global_position - global_position
			Mirrors.same(lio, hero.sprite)
			lio.frame = hero.turned(posmod(hero.dir + 4, 8))
			lio.offset = hero.sprite.offset
			lio.position = Vector2(roundf(to.x * 0.4), -7.0 - roundf(minf(to.y, 110.0) * 0.16))
		knight.visible = holds and hero != null
		if knight.visible:                             # close behind the glass, his eyes on Lio
			var d := Actor.dir8(hero.global_position - global_position)
			him.pictured(knight, act, Mirrors.flipped(posmod(8 - d, 8) if d > 4 else d), t - act_at)
			knight.position = Vector2(0, 13)

	func take_hit(dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not broken:
			him.pane_struck(self, dmg)

	func breaks(way := Vector2.ZERO) -> void:
		if broken:
			return
		broken = true
		dead = true
		remove_from_group("foe")
		remove_from_group("panes")
		Splinters.burst(get_parent(), global_position, 22, 13.0, 58.0, way)
		queue_free()


class Double extends Actor:
	## His reflection, out of the glass: it does what he tells it to (MirrorKnight._double). One blow breaks it.
	const UP_MS := 200.0

	var him: MirrorKnight
	var marker := Boss.Marker.new()
	var run: Lunge                                     # on its way along a line
	var born := 0
	var facing := 2
	var rises := false
	var ghost: Sprite2D

	func _init() -> void:
		marker.z_index = -1
		marker.visible = false

	func _ready() -> void:
		add_to_group("foe")
		add_to_group("doubles")
		max_hp = 1
		hp = 1
		make_sprite(him.base_sheet, Vector2i(him.cell, him.cell), him.stands_at(), Vector2i(27, 7))
		Mirrors.look(sprite, GLASS)
		sprite.flip_h = true
		ghost = Mirrors.outline(sprite)
		add_box(Vector2(20, 8), FOES)
		collision_mask = 0
		get_parent().add_child(marker)
		if rises:
			sink(74.0)

	func shows(act: String, f: int) -> void:
		him.drawn(sprite, act, Mirrors.flipped(facing), f)

	func _process(_dt: float) -> void:
		if rises:
			var k := clampf((Game.now() - born) / UP_MS, 0.0, 1.0)
			sink(74.0 * (1.0 - k) * (1.0 - k))
			rises = k < 1.0
		Mirrors.outlines(ghost, get_tree().get_first_node_in_group("hero"), self)
		sprite.material.set_shader_parameter("bright", 1.0 if Game.now() - born < 84 else 0.0)

	func _physics_process(_dt: float) -> void:
		if run == null:
			return
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		var ms := Game.now() - run.at
		global_position = run.place()
		shows("lunge", ms / 83)
		if hero and run.meets(hero, global_position):
			run.throws(hero, him.harm_of("hall"))
		if ms >= 480:
			breaks(run.way)

	func take_hit(dmg: int, from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if dead:
			return
		him.through_glass(dmg, global_position)
		breaks(from.direction_to(global_position))

	func breaks(way := Vector2.ZERO) -> void:
		if dead:
			return
		dead = true
		remove_from_group("foe")
		remove_from_group("doubles")
		marker.queue_free()
		Splinters.burst(get_parent(), global_position, 20, 12.0, 60.0, way)
		queue_free()


class Lunge extends RefCounted:
	## Along a line, through all that stands on it, a little way past Lio.
	const WIDE := 17.0                                 # half as wide as the way it cuts through
	const LONG := 330.0                                # so far at most,
	const PAST := 34.0                                 # and no further than this past him
	const TIP := Vector2(56, 21)                       # the blade's point is so far ahead, across the screen and up or down it

	var from: Vector2
	var goal: Vector2
	var way: Vector2
	var marker: Boss.Marker
	var reached := 0.0
	var struck := false
	var at := 0                                        # when it set off

	func _init(him: MirrorKnight, start: Vector2, hero: Hero, on: Boss.Marker) -> void:
		marker = on
		from = start
		var to := hero.global_position - start
		way = to.normalized() if to else Vector2.DOWN
		var far := 0.0
		while far < minf(LONG, to.length() + PAST) and him.open(start + way * (far + 4.0)):
			far += 4.0
		goal = start + way * far
		marker.mark(start, WIDE, goal - start + way * tip())

	func tip() -> float:
		return (way * TIP).length()

	func sets_off() -> void:
		at = Game.now()
		marker.land()

	func place() -> Vector2:
		## Off with a jerk, through in one stride, the last of it braking.
		var ms := float(Game.now() - at)
		return from.lerp(goal, 0.92 * clampf((ms - 40.0) / 240.0, 0.0, 1.0) + 0.08 * clampf((ms - 280.0) / 160.0, 0.0, 1.0))

	func meets(hero: Hero, now: Vector2) -> bool:
		## Its point has come to Lio, or gone by him, since the last look.
		var before := reached
		reached = (now - from).length() + tip()
		var his := (hero.global_position - from).dot(way)
		if struck or his < before - 4.0 or his > reached or not marker.holds(hero.global_position):
			return false
		struck = true
		return true

	func throws(hero: Hero, harm: int) -> void:
		## He is thrown off the line.
		var aside := 1.0 if way.cross(hero.global_position - from) >= 0.0 else -1.0
		var blow := Boss.HEAVY.duplicate()
		blow["knockback_px"] = 18
		hero.take_hit(harm, hero.global_position - way.rotated(aside * deg_to_rad(75)) * 10.0, blow, 0)


class Ray extends Node2D:
	## Light, from his shield to one mirror after another, and from the last through where Lio stood. Before it comes, its way is red on
	## the ground; it goes over it at the height of a breast. A column stops it.
	const HIGH := 15.0
	const WIDE := 16.0                                 # px over the ground, to either side: as broad as the mirrors

	var way := PackedVector2Array()                    # on the ground
	var shown := 0.0
	var fill := 0.0
	var lit := -1                                      # since when
	var lasts := 332.0
	var struck := false

	func _init() -> void:
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/ray.gdshader")
		z_index = -1

	func goes(by: PackedVector2Array) -> void:
		way = by
		lit = -1
		struck = false
		shown = 0.0
		fill = 0.0
		z_index = -1
		position = Vector2.ZERO
		visible = by.size() > 1

	func fires() -> void:
		lit = Game.now()
		z_index = 1
		position = Vector2(0, -HIGH)

	func meets(p: Vector2) -> bool:
		var flat := Vector2(1, Boss.Marker.FLAT_RING)
		for i in way.size() - 1:
			if (p / flat).distance_to(Geometry2D.get_closest_point_to_segment(p / flat, way[i] / flat, way[i + 1] / flat)) <= WIDE:
				return true
		return false

	func _process(_dt: float) -> void:
		var on := lit >= 0
		var k := (Game.now() - lit) / lasts if on else 0.0
		if on and k >= 1.0:
			visible = false
		var seven := way.duplicate()
		seven.resize(7)
		var now := {"way": seven, "n": way.size(), "half_wide": WIDE, "shown": 1.0 if on else shown, "fill": ceilf(fill * 8.0) / 8.0, "lit": on,
			"thick": 1.12 if k < 0.25 else 1.0 if k < 0.7 else 0.45}
		for v in now:
			material.set_shader_parameter(v, now[v])
		queue_redraw()

	func _draw() -> void:
		draw_rect(Stage.WIDE.grow(8.0), Color.WHITE)


class Blow extends Node2D:
	## Lio's own: the shield catches it, holds it for a moment, and throws it back along the way it came.
	const HOLD_MS := 260
	const SPEED := 165.0
	const FAR := 130.0
	const SIZE := 30

	var way := Vector2.RIGHT
	var harm := 8
	var gone := 0.0
	var born := Game.now()
	var sprite := Mirrors.bare(true)

	func _ready() -> void:
		add_to_group("glass")
		sprite.texture = Game.tex(SHEET % "blow")
		sprite.hframes = sprite.texture.get_width() / SIZE
		sprite.frame = posmod(roundi(way.angle() / (TAU / 16.0)), 16)
		sprite.position = Vector2(0, -15)
		sprite.z_index = 1
		var under := Actor.make_shadow(Vector2i(13, 5))
		add_child(under)
		add_child(sprite)

	func breaks(_way := Vector2.ZERO) -> void:
		queue_free()

	func _physics_process(dt: float) -> void:
		var held := Game.now() - born
		sprite.visible = held >= HOLD_MS or held / 66 % 2 == 0
		if held < HOLD_MS:
			return
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		position += way * SPEED * dt
		gone += SPEED * dt
		sprite.visible = gone < FAR - 24.0 or int(gone / 6.0) % 2 == 0
		if hero and not hero.dead and ((hero.global_position - global_position) / Vector2(1, 0.7)).length() < 11.0 and Game.now() >= hero.safe_until:
			hero.take_hit(harm, global_position - way * 10.0, Boss.HEAVY, 0)
			Splinters.burst(get_parent(), global_position, 7, 4.0, 18.0, way)
			queue_free()
		elif gone >= FAR:
			queue_free()


class Echo extends Node2D:
	## Lio's reflection, out of the floor, scarf and all. It stands up where he stood, and from then on does all that he did, a moment
	## later: it runs where he ran and strikes where he struck. Who is there then is hit, whoever it is. It hurts him to be caught by it.
	const LAG := 1000
	const LASTS := 8000
	const UP_MS := 420.0
	const NEAR := 9.0

	var him: MirrorKnight
	var hero: Hero
	var harm := 10
	var born := Game.now()
	var path: Array = []                               # of him: when, where, the frame, the view, how high, its action
	var blows: Array = []                              # when, the move, where, which way
	var swings: Array = []                             # when each began, where, which way, the move
	var sprite := Mirrors.bare()
	var shadow: Sprite2D
	var marker := Boss.Marker.new()
	var i := 0
	var had := {}                                      # the swing that he is in

	func _ready() -> void:
		add_to_group("glass")
		shadow = Actor.make_shadow(Vector2i(19, 5))
		add_child(shadow)
		sprite.offset = hero.sprite.offset
		sprite.flip_h = true
		Mirrors.look(sprite, GLASS)
		add_child(sprite)
		marker.z_index = -1
		marker.visible = false
		get_parent().add_child(marker)
		hero.swung.connect(func(m: Dictionary) -> void: blows.append([Game.now(), m, hero.global_position, hero.dir]))
		_note()
		_process(0.0)

	func breaks(_way := Vector2.ZERO) -> void:
		if is_queued_for_deletion():
			return
		marker.queue_free()
		Splinters.burst(get_parent(), global_position, 14, 7.0, 32.0)
		queue_free()

	func _note() -> void:
		path.append([Game.now(), hero.global_position, hero.turned(Mirrors.flipped(hero.dir)), hero.sprite.position.y, hero.anim, hero.sprite.texture, hero.sprite.hframes, hero.sprite.vframes])
		if hero.swing != had:
			had = hero.swing
			if not had.is_empty():
				swings.append([Game.now(), had, hero.global_position, hero.dir])

	func _physics_process(_dt: float) -> void:
		if not is_instance_valid(hero) or hero.dead or Game.now() - born > LASTS:
			breaks()
			return
		_note()
		var t := Game.now() - LAG
		var before := global_position
		while i + 1 < path.size() and int(path[i + 1][0]) <= t:
			i += 1
		global_position = path[i][1]
		if swings and int(swings[0][0]) <= t:          # the ground shows where its blade will come down, as for every strike
			var s: Array = swings.pop_front()
			marker.fan(s[2], float(s[1]["reach_tiles"]) * Game.TILE + 6.0, Vector2.from_angle(int(s[3]) * PI / 4.0), minf(PI, deg_to_rad(float(s[1]["arc_deg"]) / 2.0)))
			marker.progress = 0.5
		if blows and int(blows[0][0]) <= t:
			var b: Array = blows.pop_front()
			marker.land()
			hero.cuts(b[1], b[2], int(b[3]))
			if Hero.sweeps(b[1], int(b[3]), hero.global_position - b[2]):
				hero.take_hit(harm, b[2], Boss.HEAVY, 0)
		elif before != global_position and path[i][4] != "hurt" and ((hero.global_position - global_position) / Vector2(1, 0.7)).length() < NEAR:
			hero.take_hit(harm, before, Boss.HEAVY, 0)

	func _process(_dt: float) -> void:
		var at: Array = path[i]
		sprite.texture = at[5]
		sprite.hframes = at[6]
		sprite.vframes = at[7]
		sprite.frame = at[2]
		var k := clampf((Game.now() - born) / UP_MS, 0.0, 1.0)                             # first it climbs out
		var down := roundf(36.0 * (1.0 - k)) if k < 1.0 else float(at[3])
		sprite.position.y = down
		sprite.material.set_shader_parameter("cut", 100000.0 if down <= 0.0 else 2.0 - down)
		sprite.material.set_shader_parameter("bright", 1.0 if Game.now() - born < 84 else 0.0)


class Splinters extends Node2D:
	## Glass, on its way through the air: it tumbles, falls, lies there a moment, and is gone.
	const SIZE := 15
	const FALLS := 420.0                               # px/s, each second
	const LIES := 260

	var bits: Array = []                               # of each: where on the ground, how high, its way, how fast it rises, its kind, its turn, when it came down
	var sheet: Texture2D
	var born := Game.now()

	static func burst(parent: Node, at: Vector2, n: int, wide: float, high: float, way := Vector2.ZERO) -> void:
		## So many, from a pane so wide and so high that stands there; `way`: what broke it went that way.
		var s := Splinters.new()
		s.position = at.round()
		for i in n:
			var off := Vector2(randf_range(-wide, wide), 0)
			var out := Vector2(off.x / wide * 55.0 + randf_range(-28, 28), randf_range(-30, 42)) + way * randf_range(20, 95)
			s.bits.append([off, randf_range(4.0, high), out, randf_range(20, 120), randi() % 5 if i % 3 else randi() % 2, randi() % 4, -1])
		parent.add_child(s)
		FX.impact(parent, "flare-hit", at + Vector2(0, -high * 0.5))
		Game.shake(2, 120)

	func _ready() -> void:
		sheet = Game.tex(SHEET % "shards")

	func _process(dt: float) -> void:
		var there := false
		for b in bits:
			if b[6] < 0:
				b[0] += b[2] * dt
				b[1] += b[3] * dt
				b[3] -= FALLS * dt
				if b[1] <= 0.0:
					b[1] = 0.0
					b[6] = Game.now()
			there = there or b[6] < 0 or Game.now() - int(b[6]) < LIES
		if not there:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var turn := (Game.now() - born) / 60
		for b in bits:
			var since := -1 if b[6] < 0 else Game.now() - int(b[6])
			if since >= LIES or since > LIES / 2 and since / 33 % 2:
				continue
			var f := (int(b[5]) + (turn if since < 0 else 0)) % 4
			draw_texture_rect_region(sheet, Rect2((b[0] - Vector2(0, b[1]) - Vector2(7, 7)).round(), Vector2(SIZE, SIZE)), Rect2(f * SIZE, int(b[4]) * SIZE, SIZE, SIZE))
