class_name Mire
extends RefCounted
## What the Bog Wyrm's marsh is made of (bog_wyrm.gd; the pictures: art/src/handdrawn/bogwyrm/things.py, whole.py). What is dark is wet, and best kept
## off; what is pale is dry, and one blow breaks it:
## Marsh: the floor, that cracks before it comes, and that the water comes back to in the end. Hole: where it goes in and comes out. Gob: mud that it
## shakes off. Loop: a stitch of the seam that it sews with itself. Husk: its old coat, left standing. Maw: its mouth, open in the floor. Shards: what
## is left of what was dry. Words: what it says. Shade: the shadow under it as it is in the air.

const SHEET := "enemies/bog-wyrm-%s.png"
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground that it is drawn on is this flat
const NOBODY := Vector2(-99, -99)                      # the box of what one can walk under, or through (Hero._eased_out)
const LEAP := 44.0                                     # px from the middle of a leap to the holes it goes through,
const STITCH := 30.0                                   # and of a stitch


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
	return ((a - b) / GROUND).length()


static func way16(k: int) -> Vector2:
	## One of the sixteen ways that it is drawn in, from the right clockwise: a px on the ground, as it is seen.
	return Vector2.from_angle(k * PI / 8.0) * GROUND


class Once extends Node2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := STEP
	var row := 0
	var from := 0                                      # nothing of it is seen before this drawing
	var picture: Sprite2D

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row_ := 0, z := 0) -> Once:
		var o := Once.new()
		o.position = at.round()
		o.row = row_
		o.z_index = z
		o.picture = Mire.picture(name, cell, foot)
		o.picture.frame = row_ * o.picture.hframes
		o.add_child(o.picture)
		parent.add_child(o)
		return o

	static func burst(parent: Node, at: Vector2) -> Once:
		## The floor breaks open.
		return plays(parent, "burst", Vector2i(128, 96), Vector2i(64, 70), at)

	static func splash(parent: Node, at: Vector2, late := 0.0) -> void:
		## Mud, as it lands.
		var o := plays(parent, "gob", Vector2i(80, 64), Vector2i(40, 44), at)
		o.from = 4
		o.born += int(late) - 4 * STEP
		o._process(0.0)

	static func crown(parent: Node, at: Vector2, r: float, many: int) -> void:
		## A ring of it round there, so that it lands wherever it was red.
		var a := randf() * TAU
		for i in many:
			splash(parent, at + Vector2.from_angle(a + i * TAU / many) * GROUND * r, i * 47 % 100)

	static func along(parent: Node, at: Vector2, k: int, wide: float) -> void:
		## And to both sides of a stitch.
		for s: float in [-0.6, 0.6]:
			for w: float in [-1.0, 1.0]:
				splash(parent, at + Mire.way16(k) * s * STITCH + Mire.way16(k + 4) * w * wide, randf() * 90.0)

	static func heave(parent: Node, at: Vector2, kind: int) -> Once:
		## It goes by underneath: the plates stand up, and fall back.
		return plays(parent, "heave", Vector2i(56, 44), Vector2i(28, 28), at, kind % 3, -8)

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / step
		if f >= picture.hframes:
			queue_free()
		else:
			picture.visible = f >= from
			picture.frame = row * picture.hframes + maxi(f, 0)


class Marsh extends Sprite2D:
	## The temple's floor is the marsh that was drained: it cracks into plates from the middle out. When she is free, the water comes back through the
	## cracks, and lilies with it.
	const SPLITS := 230                                # ms: a drawing in which it cracks,
	const RISES := 130                                 # in which the water comes,
	const LIES := 250                                  # and in which it lies there
	const DEEP := 3.0                                  # px that he stands in it
	const FOAM := Color8(0xBE, 0xEE, 0xE0)
	const LILIES := [Vector2(-109, 104), Vector2(355, 92), Vector2(36, 88), Vector2(-108, 170), Vector2(-25, 214), Vector2(205, 262), Vector2(349, 232), Vector2(353, 146),
	Vector2(201, 84), Vector2(56, 280), Vector2(-121, 268), Vector2(242, 148), Vector2(77, 160), Vector2(-162, 220), Vector2(286, 276), Vector2(408, 122),
	Vector2(116, 230), Vector2(-174, 134), Vector2(-48, 130), Vector2(414, 204), Vector2(381, 274), Vector2(-58, 252), Vector2(288, 192), Vector2(-176, 176),
	Vector2(-182, 262), Vector2(416, 166), Vector2(424, 246), Vector2(-150, 92), Vector2(400, 92)]

	var cracked := -1
	var flooded := -1
	var middle := Vector2(120, 176)                    # she lies there
	var over := Node2D.new()
	var shown := 0

	func _init() -> void:
		texture = Game.tex(SHEET % "marsh")
		centered = false
		region_enabled = true
		region_rect = Rect2(0, 0, 800, 304)
		offset = Vector2(Stage.PICTURE.x, 0)
		z_index = -9                                   # over the floor, under the holes, the shadows and the markers
		visible = false
		over.draw.connect(_foam)
		over.z_index = 1
		add_child(over)

	func cracks() -> void:
		cracked = Game.now()

	func floods(from: Vector2) -> void:
		flooded = Game.now()
		middle = from
		for p: Vector2 in LILIES:
			if ((p - from) / Vector2(76, 46)).length() > 1.0:
				var one := Lily.new()
				one.position = p
				one.waits = 500 + int(p.distance_to(Vector2(120, 176)) * 4.0) + randi() % 300
				get_parent().add_child(one)

	func wet() -> bool:
		return flooded >= 0 and Game.now() - flooded > 4 * RISES

	func _process(_dt: float) -> void:
		visible = cracked >= 0
		var t := Game.now()
		shown = mini(4, (t - cracked) / SPLITS)
		if flooded >= 0:
			var ms := t - flooded
			shown = 5 + ms / RISES if ms < 7 * RISES else 12 + ms / LIES % 4
		region_rect.position = Vector2(shown % 4, shown / 4) * region_rect.size
		if wet():
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			if hero and hero.sprite.position.y >= 0.0:
				var in_ := hero.global_position.y > 78.0
				hero.sink(DEEP if in_ else 0.0)
				hero.shadow.visible = not in_
			over.queue_redraw()

	func _foam() -> void:
		if not wet():
			return
		var breath := Game.now() / 250 % 2
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.sprite.position.y > 0.0:
			Mirrors.ring(over, hero.global_position.round() + Vector2(0, -1), 7.0 + breath, FOAM)
		Mirrors.ring(over, middle.round() + Vector2(2, -4), 50.0 + breath, FOAM)


class Lily extends Node2D:
	## Her leaf comes up, the bud, and it opens.
	const OPENS := 190
	var born := Game.now()
	var waits := 0
	var picture := Mire.picture("lily", Vector2i(28, 24), Vector2i(14, 16))

	func _ready() -> void:
		add_child(picture)
		_process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born - waits
		visible = ms >= 0
		picture.frame = clampi(ms / OPENS, 0, 3)
		picture.position.y = float((Game.now() + int(position.x) * 90) / 700 % 2)            # it floats


class Hole extends Node2D:
	## It opens as it breaks through, and afterwards it closes, and dries.
	const OPENS := 55
	const HEALS := 260
	var opened := Game.now()
	var closing := -1
	var row := 0
	var picture := Mire.picture("hole", Vector2i(76, 48), Vector2i(38, 24))

	static func opens(parent: Node, at: Vector2, big := false, open := false) -> Hole:
		var h := Hole.new()
		h.position = at.round()
		h.row = int(big)
		if open:
			h.opened -= 4 * OPENS
		parent.add_child(h)
		return h

	func _ready() -> void:
		add_to_group("mire")
		z_index = -8
		add_child(picture)
		_process(0.0)

	func closes(in_ := 0) -> void:
		if closing < 0:
			closing = Game.now() + in_

	func _process(_dt: float) -> void:
		var t := Game.now()
		var f := clampi((t - opened) / OPENS, 0, 3) if closing < 0 or t < closing else 4 + (t - closing) / HEALS
		if f > 8:
			queue_free()
		else:
			picture.frame = row * picture.hframes + f

	func goes() -> void:
		closes()


class Shade extends Node2D:
	## Under what is in the air: an ellipse along its way, pixel by pixel, a multiply as every shadow is.
	var way := 0.0
	var along := 40.0
	var across := 10.0

	func _init() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		material = m
		z_index = -1

	func lies(way_: float, along_: float, across_: float) -> void:
		if way != way_ or along != along_ or across != across_:
			way = way_
			along = along_
			across = across_
			queue_redraw()

	func _draw() -> void:
		if along < 3.0:
			return
		var c := cos(way)
		var s := sin(way)
		var a := c * c / (along * along) + s * s / (across * across)
		for y in range(-int(along * GROUND.y) - 1, int(along * GROUND.y) + 2):
			var v := y / GROUND.y
			var b := v * c * s * (1.0 / (along * along) - 1.0 / (across * across))
			var d := b * b - a * (v * v * (s * s / (along * along) + c * c / (across * across)) - 1.0)
			if d > 0.0:
				var x0 := roundf((-b - sqrt(d)) / a)
				var x1 := roundf((-b + sqrt(d)) / a)
				draw_rect(Rect2(x0, y, x1 - x0 + 1.0, 1), Actor.SHADOW_SHADE)


class Gob extends Node2D:
	## Mud off its back: up, over, and down on its ring, where it lies and dries.
	const WIDE := 22.0
	var it: BogWyrm
	var from := Vector2.ZERO
	var from_high := 50.0
	var goal := Vector2.ZERO
	var flies := 700
	var born := Game.now()
	var landed := false
	var marker := Boss.Marker.new()
	var shadow := Actor.make_shadow(Vector2i(15, 7))
	var picture := Mire.picture("gob", Vector2i(80, 64), Vector2i(40, 44))

	func _ready() -> void:
		add_to_group("mire")
		add_child(shadow)
		add_child(picture)
		marker.z_index = -1
		get_parent().add_child(marker)
		marker.mark(goal, WIDE)
		_process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < flies:
			var k := float(ms) / flies
			position = from.lerp(goal, k)
			picture.position.y = -roundf(from_high * (1.0 - k) + 4.0 * 34.0 * k * (1.0 - k))
			picture.frame = ms / 66 % 4
			marker.progress = k
			return
		if not landed:
			landed = true
			position = goal
			picture.position.y = 0.0
			shadow.visible = false
			marker.land()
			Game.shake(1, 80)
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			if hero and marker.holds(hero.global_position):
				it.harms(hero, "gob", goal)
		var f := (ms - flies) / STEP
		picture.frame = 4 + (f if f < 4 else 4 + mini(3, (ms - flies - 4 * STEP) / 420))
		z_index = 0 if f < 4 else -7
		if ms - flies > 4 * STEP + 4 * 420:
			queue_free()

	func goes() -> void:
		if not landed:
			queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Loop extends Actor:
	## A stitch: its head goes through the floor, and there it stands, an arch that he can walk under. The first one of a seam dries: a blow there, and the
	## thread is cut. If not, it is pulled tight, and the arch comes down flat.
	var it: BogWyrm
	var way := 0
	var born := Game.now()
	var dries := -1                                    # it is pale from then on
	var pulled := -1
	var landed := false
	var holes: Array = []
	var under := Shade.new()
	var marker: Boss.Marker                            # it is taut, and here it comes down

	func _ready() -> void:
		add_to_group("mire")
		add_to_group("loops")
		thing = true
		high = 20.0
		add_child(under)
		make_sprite(Game.tex(SHEET % "loop"), Vector2i(116, 96), Vector2i(58, 62), Vector2i(0, 0))
		box = NOBODY
		for p in ends():
			holes.append(Hole.opens(get_parent(), p))
		holes[1].opened += 2 * STEP
		_physics_process(0.0)

	func ends() -> Array:
		return [global_position - Mire.way16(way) * STITCH, global_position + Mire.way16(way) * STITCH]

	func nearest(from: Vector2) -> Vector2:
		var a := ends()
		return Geometry2D.get_closest_point_to_segment(from, a[0], a[1])

	func tautens(wide: float) -> void:
		marker = Boss.Marker.new()
		add_child(marker)
		marker.mark(-Mire.way16(way) * STITCH, wide, Mire.way16(way) * 2.0 * STITCH)
		marker.lean = GROUND.y

	func holds(at: Vector2) -> bool:
		return marker.holds(at - global_position)

	func pale() -> bool:
		return dries >= 0 and pulled < 0 and Game.now() >= dries + 250

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		var i := mini(3, (t - born) / STEP)
		if pulled >= 0 and t >= pulled:
			i = 8 + (t - pulled) / STEP
			remove_from_group("foe")
			if i >= 9 and not landed:
				landed = true
				it.slams(self)
			if i > 11:
				goes()
				return
		elif dries >= 0 and t >= dries:
			i = 7 if pale() else 6
			if pale() and not is_in_group("foe"):
				add_to_group("foe")
		elif t - born >= 4 * STEP:
			i = 4 + (t - born) / 332 % 2
		sprite.frame = way * sprite.hframes + i
		sprite.position.x = float(t / STEP % 2) if marker and pulled < 0 else 0.0
		under.lies(way * PI / 8.0, [6.0, 14.0, 24.0, 34.0, 36.0, 36.0, 36.0, 36.0, 38.0, 0.0, 0.0, 0.0][i], 10.0)

	func take_hit(dmg: int, from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if pale():
			it.cut(self, dmg, from, tier)

	func breaks() -> void:
		Shards.fly(get_parent(), global_position, 12, 26.0, 26.0, way * PI / 8.0)
		goes()

	func goes() -> void:
		remove_from_group("foe")
		remove_from_group("loops")
		for h in holes:
			if is_instance_valid(h):
				h.closes(120)
		queue_free()


class Husk extends Actor:
	## Its dry coat, and nobody in it any more. It leans over, and comes down on whoever stands before it. A blow, and it is only crumbs.
	const STANDS := 820
	const LONG := 66.0
	const HALF := 26.0
	var it: BogWyrm
	var born := Game.now()
	var marker := Boss.Marker.new()
	var hole: Hole
	var row := 0

	func _ready() -> void:
		add_to_group("mire")
		add_to_group("husks")
		add_to_group("foe")
		thing = true
		high = 30.0
		var a: Array = it.info["anims"]["husk"]
		row = int(a[0]) + dir
		make_sprite(Game.tex(a[3]), Vector2i(it.cell, it.cell), Vector2i(it.info["anchor"][0], it.info["anchor"][1]), Vector2i(0, 0))
		box = NOBODY
		hole = Hole.opens(get_parent(), global_position, true, true)
		hole.closes(700)
		marker.z_index = -1
		get_parent().add_child(marker)
		var way := Vector2.from_angle(dir * PI / 4.0) * GROUND
		marker.mark(global_position + way * 10.0, HALF, way * LONG)
		marker.lean = GROUND.y
		_physics_process(0.0)

	func nearest(from: Vector2) -> Vector2:
		var to := (from - global_position) / Vector2(20, 9)
		return from if to.length() <= 1.0 else global_position + to.normalized() * Vector2(20, 9)

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var ms := Game.now() - born
		var i := ms / 166 % 2 if ms < STANDS else 2 + (ms - STANDS) / STEP
		marker.progress = clampf(float(ms) / (STANDS + 2 * STEP), 0.0, 1.0)
		if i >= 5:
			goes()
			return
		sprite.frame = row * sprite.hframes + i
		if i == 4 and is_in_group("foe"):              # it is down, and to pieces
			remove_from_group("foe")
			marker.land()
			Game.shake(3, 200)
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			if hero and marker.holds(hero.global_position):
				it.harms(hero, "skin", global_position)
			var way := Vector2.from_angle(dir * PI / 4.0)
			for k in 6:
				Shards.fly(get_parent(), global_position + (way * (16.0 + 11.0 * k) + way.orthogonal() * (13.0 if k % 2 else -13.0)) * GROUND, 5, 14.0, 14.0)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		Game.shake(2, 120)
		Shards.fly(get_parent(), global_position, 16, 16.0, 56.0)
		goes()

	func goes() -> void:
		remove_from_group("foe")
		remove_from_group("husks")
		queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Maw extends Node2D:
	## Its mouth, open in the floor, and all the mud round it turns, and goes down there.
	const OPENS := 700.0
	const WIDE := 130.0                                # px over the ground
	var born := Game.now()
	var shut := -1
	var swirl := Mire.picture("swirl", Vector2i(272, 178), Vector2i(136, 89))
	var mouth := Mire.picture("maw", Vector2i(128, 84), Vector2i(64, 42))

	func _ready() -> void:
		add_to_group("mire")
		z_index = -8
		swirl.material = ShaderMaterial.new()
		swirl.material.shader = preload("res://shaders/swirl.gdshader")
		add_child(swirl)
		add_child(mouth)
		_process(0.0)

	func wide() -> float:
		var t := Game.now()
		var k := clampf((t - born) / OPENS, 0.0, 1.0)
		if shut >= 0:
			k *= clampf(1.0 - (t - shut) / 520.0, 0.0, 1.0)
		return WIDE * k * (2.0 - k)

	func _process(_dt: float) -> void:
		var t := Game.now()
		swirl.frame = (t - born) / STEP % 8
		swirl.material.set_shader_parameter("radius", wide())
		if shut >= 0:
			mouth.visible = t - shut < 4 * STEP
			mouth.frame = 12 + mini(3, (t - shut) / STEP)
			if t - shut > 540:
				queue_free()
		else:
			var f := (t - born - 160) / STEP
			mouth.visible = f >= 0
			mouth.frame = clampi(f, 0, 3) if f < 4 else 4 + (f - 4) % 8

	func shuts() -> void:
		if shut < 0:
			shut = Game.now()

	func goes() -> void:
		shuts()


class Shards extends Node2D:
	## Pieces of what was dry: they fly, they turn, violet inside, and where they come down they crumble.
	const PULL := 330.0                                # px a second, each second
	const LIES := 420
	const CELL := Vector2(20, 20)
	var bits: Array = []                               # of each: where on the ground, how high, how it goes, how fast up, which one, when it came down
	var sheet := Game.tex(SHEET % "shard")

	static func fly(parent: Node, at: Vector2, n: int, wide: float, high: float, along := 0.0) -> void:
		## From all over a thing so wide and so high; along: the way it lies, if it is long.
		var s := Shards.new()
		s.position = at.round()
		s.z_index = 1
		for i in n:
			var a := TAU * (i + randf()) / n
			var p := Vector2.from_angle(a) * GROUND * wide * randf() * 0.7
			if along:
				p = Vector2.from_angle(along) * GROUND * randf_range(-wide, wide)
			s.bits.append([p, randf() * high, Vector2.from_angle(a) * GROUND * randf_range(18.0, 62.0), randf_range(40.0, 120.0), randi() % 6, -1])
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
			var f := (t / 66 + i) % 4
			if b[5] >= 0:
				var ms: int = t - int(b[5])
				if ms >= LIES:
					continue
				f = 4 if ms < LIES / 2 else 5
			draw_texture_rect_region(sheet, Rect2((b[0] - Vector2(0, b[1])).round() - CELL / 2.0, CELL), Rect2(Vector2(f, b[4]) * CELL, CELL))


class Words extends Node2D:
	## What it says, letter by letter, thick with mud: out of its mouth, in a bow over its head, and down again.
	const LETTERS := "GLRBHIC!"
	const CELL := Vector2(22, 26)
	const FOOT := Vector2(11, 18)
	const EACH := 60
	const HOLDS := 900
	var text := ""
	var wide := 11.0
	var up := 26.0
	var born := Game.now()
	var sheet := Game.tex(SHEET % "word")

	static func say(parent: Node, at: Vector2, what: String, up_ := 26.0, wide_ := 11.0) -> void:
		var w := Words.new()
		w.position = at.round()
		w.text = what
		w.up = up_
		w.wide = wide_
		w.z_index = 5
		w.add_to_group("mire")
		parent.add_child(w)

	func goes() -> void:
		pass

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + HOLDS + 500:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var n := text.length()
		for i in n:
			var ms := Game.now() - born - i * EACH
			if ms < 0:
				continue
			var k := minf(1.0, ms / 240.0)
			var to := Vector2((i - (n - 1) / 2.0) * wide, -up - 7.0 * sin(PI * i / maxi(1, n - 1)))
			var p := to * (1.0 - (1.0 - k) * (1.0 - k)) + Vector2(0, -9.0 * sin(PI * k))
			if k >= 1.0:
				p.y += roundf(1.2 * sin(ms / 130.0 + i))
			var late := ms - HOLDS - i * EACH
			if late > 0:                               # it runs down
				p.y += 0.00026 * late * late
				if late > 380:
					continue
			var f := 1 if k >= 1.0 and ms < 330 or late > 0 else 0
			draw_texture_rect_region(sheet, Rect2(p.round() - FOOT, CELL), Rect2(Vector2(LETTERS.find(text[i]) * 2 + f, 0) * CELL, CELL))
