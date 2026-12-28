class_name Throne
extends RefCounted
## What the last fight is made of (last_keeper.gd; the pictures: art/src/handdrawn/aldric/things.py). His hall lies under a black sun, and an army of six peoples stands round it.
## Hall: its four lights, and Above, what stands in its sky. Seat: the black throne, and he in it. Stroke: where a stroke goes. Crescent: what flies off his blade, and Arc, off Lio's in the end. Sword: he has let go of it. Bits: what breaks off,
## and comes down. Mate: one of the six who run behind Lio, and Ray, his light. Thrown: the throne, torn out. Spiral: the way of the lantern on its chain, Lantern, that itself, and Half, where it has been. Lights: all his small suns. Net:
## stroke upon stroke, and none has come down yet. Black: the big one, brought down. Kneels: his end. Once, Pop: drawings that are played and gone.

const SHEET := "enemies/hollow-keeper-%s.png"
const PICTURES := ["ground", "sun", "throne", "thrown", "shard", "sword", "lantern", "halfsun", "crescent", "arc", "eclipse", "blacksun", "frost", "blast", "quake", "end"]
const FLAT := 0.62                                     # the ground lies so flat,
const LIES := Vector2(1, FLAT)
const TOP := 100.0                                     # from here on up are the steps to his throne, and nobody goes there;
const GROUND := TOP + 3.0                              # and from here on nothing lies on the floor
const SEAT := Vector2(120, 76)
const SKY := Vector2(120, 28)
const DOWN := Vector2(120, 124)                        # there he stands once he has come down,
const MID := Vector2(120, 192)
const HOMES := [Vector2(-98, 236), Vector2(-53, 270), Vector2(25, 292), Vector2(215, 292), Vector2(293, 270), Vector2(338, 236)]           # the six, as they come in; and where the dark throws them
const FAR := [Vector2(-152, 140), Vector2(392, 140), Vector2(-162, 276), Vector2(402, 276), Vector2(13, 150), Vector2(229, 292)]


static func edge(at: Vector2, way: Vector2, m := 14.0) -> float:
	## So far it is that way to the edge of the hall, over the ground, less so much; or, below nothing, so much beyond it.
	var far := 9999.0
	var more := (14.0 - m) * FLAT
	if absf(way.x) > 0.001:
		far = minf(far, ((Stage.RIGHT - m if way.x > 0.0 else Stage.LEFT + m) - at.x) / way.x)
	if absf(way.y) > 0.001:
		far = minf(far, ((298.0 + more if way.y > 0.0 else TOP + 12.0 - more) - at.y) / way.y / FLAT)
	return maxf(0.0, far)


static func round_(at: Vector2, r: float, many: int) -> Array:
	## So many places round there.
	var turn := randf() * TAU
	return range(many).map(func(i: int) -> Vector2: return at + Vector2.from_angle(turn + TAU * i / many) * r * LIES)


static func part(on: Node2D, name: String, cell: Vector2, foot: Vector2, col: int, row: int, at := Vector2.ZERO) -> void:
	## One drawing of a sheet, its foot there.
	on.draw_texture_rect_region(Game.tex(SHEET % name), Rect2((at - foot).round(), cell), Rect2(Vector2(col, row) * cell, cell))


static func blast(parent: Node, at: Vector2, row := 0, late := 0) -> void:
	## An eclipse that lies on the floor: 100, 62 or 84 px round.
	var cell: Vector2 = [Vector2(264, 168), Vector2(172, 112), Vector2(224, 142)][row]
	Once.plays(parent, "blast", cell, cell / 2.0, 7, 75, at, {"row": row, "grid": Vector2(264, 168), "late": late})


static func quake(parent: Node, at: Vector2) -> void:
	## The flagstones leap, 92 px round.
	Game.shake(6, 340)
	Once.plays(parent, "quake", Vector2(256, 176), Vector2(128, 112), 8, 75, at, {"holds": 700})
	for i in 6:
		Wattle.dust(parent, at + Vector2.from_angle(deg_to_rad(60.0 * i + 20.0)) * LIES * 66.0, 0, 25 * i)


class Once extends Node2D:
	## A row of drawings, one after another, and gone. On the floor it ends where the floor ends.
	var name_ := ""
	var cell := Vector2.ZERO
	var foot := Vector2.ZERO
	var grid := Vector2.ZERO                           # from one drawing to the next on its sheet
	var many := 0
	var step := 75
	var row := 0
	var holds := 0                                     # ms: so long the last one stays
	var born := Game.now()
	var seen := -1

	static func plays(parent: Node, what: String, cell_: Vector2, foot_: Vector2, many_: int, step_: int, at: Vector2, how := {}) -> Once:
		var o := Once.new()
		o.name_ = what
		o.cell = cell_
		o.foot = foot_
		o.many = many_
		o.step = step_
		o.position = at.round()
		o.row = how.get("row", 0)
		o.grid = how.get("grid", cell_)
		o.holds = how.get("holds", 0)
		o.born += int(how.get("late", 0))
		o.z_index = how.get("z", -2)
		o.add_to_group("onces")
		parent.add_child(o)
		return o

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms >= many * step + holds:
			queue_free()
		var i := mini(many - 1, ms / step) if ms >= 0 else -1
		if i != seen:
			seen = i
			queue_redraw()

	func _draw() -> void:
		var up := maxf(0.0, TOP - 8.0 - (position.y - foot.y)) if z_index < 0 else 0.0
		if seen >= 0 and up < cell.y:
			draw_texture_rect_region(Game.tex(SHEET % name_), Rect2(-foot + Vector2(0, up), cell - Vector2(0, up)), Rect2(Vector2(seen, row) * grid + Vector2(0, up), cell - Vector2(0, up)))


class Pop extends Sprite2D:
	## A small black sun bursts.
	var born := Game.now()

	static func bursts(parent: Node, at: Vector2) -> void:
		var p := Pop.new()
		p.texture = Game.tex(SHEET % "eclipse")
		p.hframes = 5
		p.vframes = 3
		p.frame = 10
		p.position = at.round()
		p.z_index = 12
		parent.add_child(p)

	func _process(_dt: float) -> void:
		var i := (Game.now() - born) / 66
		if i > 4:
			queue_free()
		frame = 10 + mini(4, i)


# ---- the hall

class Hall extends Node2D:
	## Under the black sun; in the dark; in the first gold; in the morning. In the dark there is only the light that Lio carries, and what each of his friends has.
	enum { ECLIPSE, DARK, GOLD, MORNING }
	const ALL := Vector2(800, 400)
	const DAWNS := 760                                 # ms, from one light to the next
	const LONE := 26.0                                 # px: so far shines whoever stands alone in the dark
	const BEATS := [0, 0, 1, 0, 1, 1]
	var it: LastKeeper
	var state := ECLIPSE
	var was := ECLIPSE
	var turned := -100000

	func _init() -> void:
		z_index = -10
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/hall.gdshader")

	func turns(to: int) -> void:
		if state != to:
			was = state
			state = to
			turned = Game.now()

	func lights() -> Array:
		## [x, y, how far] of each there is.
		var t := Game.now()
		var beat := func(i: int) -> float: return 2.0 * BEATS[int(t / 130.0 + i * 1.7) % 6]
		var hero := Lesson.hero_of(self)
		var out := []
		if hero:
			out.append(Vector3(roundf(hero.global_position.x), roundf(hero.global_position.y), 2.0 * roundf(it.light / 2.0) + beat.call(0)))
		for m in it.mates:
			if not m in it.line:
				out.append(Vector3(m.position.x, m.position.y, LONE + beat.call(m.who + 1)))
		return out

	func _process(_dt: float) -> void:
		var q := float(Game.now() - turned) / DAWNS
		var all := lights() if it and (state == DARK or q < 1.0 and was == DARK) else []
		var those := PackedVector3Array(all)
		those.resize(7)
		material.set_shader_parameter("flick", Game.now() / 240 % 2)
		material.set_shader_parameter("was", was)
		material.set_shader_parameter("state", state)
		material.set_shader_parameter("k", 16.0 if q >= 1.0 else floorf(q * 17.0))
		material.set_shader_parameter("lights", those)
		material.set_shader_parameter("n", all.size())

	func _draw() -> void:
		draw_texture_rect_region(Game.tex(SHEET % "ground"), Rect2(Stage.PICTURE, ALL), Rect2(Vector2.ZERO, ALL))


class Above extends Node2D:
	## A black sun with its corona; nothing; the first bead of gold; the sun, as it is. When the black one breaks, one sees that, too.
	const CELL := Vector2(256, 136)
	const BREAKS := 110                                # ms, a drawing; and when it goes back again
	const SHUTS := 80
	var how := "eclipse"                               # "dark", "gold", "sun"; "breaks" and "shuts" end in one of them
	var since := 0
	var seen := Vector2i(-1, -1)

	func _init() -> void:
		z_index = -9
		position = SKY

	func turns(to: String) -> void:
		how = to
		since = Game.now()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var cell := Vector2i(Game.now() / 150 % 4, {"eclipse": 0, "dark": 1, "gold": 2, "sun": 3, "breaks": 3, "shuts": 2}[how])
		if how == "breaks" and ms < 8 * BREAKS:
			cell = Vector2i(ms / BREAKS, 4)
		elif how == "shuts" and ms < 8 * SHUTS:
			cell = Vector2i(7 - ms / SHUTS, 4)
		if cell != seen:
			seen = cell
			queue_redraw()

	func _draw() -> void:
		Throne.part(self, "sun", CELL, CELL / 2.0, maxi(0, seen.x), maxi(0, seen.y))


class Seat extends Node2D:
	## He sits in it; he looks up; he rises; it is empty. And what is left of it.
	const CELL := Vector2(148, 122)
	const FOOT := Vector2(74, 98)
	var how := "sits"
	var since := Game.now()
	var seen := Vector2i(-1, -1)

	func _init() -> void:
		position = SEAT

	func turns(to: String) -> void:
		how = to
		since = Game.now()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var cell: Vector2i = {"sits": Vector2i(ms / 167 % 8, 0), "looks": Vector2i(mini(3, ms / 150), 1), "rises": Vector2i(mini(5, ms / 110), 2), "empty": Vector2i(0, 3), "stump": Vector2i(1, 3)}[how]
		if cell != seen:
			seen = cell
			queue_redraw()

	func _draw() -> void:
		Throne.part(self, "throne", CELL, FOOT, maxi(0, seen.x), maxi(0, seen.y))


# ---- strokes

class Stroke extends Node2D:
	## Where a stroke goes: as far as his blade reaches, and the ways of what flies off it, to the very edge; one red area. Or, all round, his sword as it spins, and where it flies next.
	var way := Vector2.DOWN                            # over the ground
	var r := 84.0
	var wide := 1.4                                    # radians to either side; PI: all round
	var lanes: Array = []                              # over the ground: which ways
	var broad := 38.0                                  # px to either side
	var reach := 9999.0                                # px
	var long := 0.0                                    # px: the longest of them, within the hall
	var fill := 0.0
	var landed_at := 0                                 # (drawn once behind the closed screen: a shader first used in the fight halts it)

	func _init() -> void:
		z_index = -1
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/stroke.gdshader")

	func lies(at: Vector2, way_: Vector2, r_: float, wide_: float, lanes_: Array, broad_: float, reach_ := 9999.0) -> void:
		position = at.round()
		way = way_
		r = r_
		wide = wide_
		lanes = lanes_
		broad = broad_
		reach = reach_
		long = 0.0
		for w: Vector2 in lanes:
			long = maxf(long, minf(reach, Throne.edge(position, w, -40.0)))
		landed_at = -1
		visible = true

	func land() -> void:
		landed_at = Game.now()
		if not lanes.is_empty():
			Boss.Marker.slimmest = minf(Boss.Marker.slimmest, broad)

	func shown() -> bool:
		return visible and landed_at < 0

	func in_fan(p: Vector2) -> bool:
		var q := (p - position) / LIES
		return p.y >= GROUND and q.length() <= r and (wide > 3.0 or q.length() <= 9.0 or absf(way.angle_to(q)) <= wide)

	func holds(p: Vector2) -> bool:
		## What it shows is what is hit.
		if in_fan(p):
			return true
		var q := (p - position) / LIES
		return p.y >= GROUND and lanes.any(func(w: Vector2) -> bool: return q.dot(w) >= 0.0 and q.dot(w) <= reach and absf(q.cross(w)) <= broad)

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS:
			visible = false
		if not visible:
			return
		var those := PackedVector2Array(lanes)
		those.resize(3)
		var k := ceilf(fill * 4.0) / 4.0
		material.set_shader_parameter("ahead", way)
		material.set_shader_parameter("r", r)
		material.set_shader_parameter("wide", wide)
		material.set_shader_parameter("lanes", those)
		material.set_shader_parameter("n", lanes.size())
		material.set_shader_parameter("broad", broad)
		material.set_shader_parameter("reach", reach)
		material.set_shader_parameter("hot", 9999.0 if k >= 1.0 or landed_at >= 0 else (r + long) * k if wide > 3.0 else r * k + maxf(0.0, k - 0.5) * 2.0 * long)
		material.set_shader_parameter("top", GROUND - position.y)
		material.set_shader_parameter("odd", float(posmod(roundi(position.x + position.y), 2)))
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2(Stage.LEFT - 6, GROUND) - position, Vector2(Stage.BROAD + 12, 240)), Color.WHITE)


class Crescent extends Node2D:
	## Off his blade, along the ground, and out over the edge.
	const CELL := Vector2(132, 100)
	const FOOT := Vector2(66, 54)
	const WIDE := 38.0                                 # px to either side
	const FLIES := 475.0                               # px a second, over the ground
	var it: LastKeeper
	var way := Vector2.DOWN                            # over the ground
	var from := Vector2.ZERO
	var at := 44.0                                     # px: so far it is by now,
	var ends := 0.0                                    # and so far it goes
	var row := 0
	var born := Game.now()

	static func flies(it_: LastKeeper, from_: Vector2, way_: Vector2) -> void:
		var c := Crescent.new()
		c.it = it_
		c.from = from_
		c.way = way_
		c.ends = Throne.edge(from_, way_, -70.0)
		c.row = posmod(roundi(rad_to_deg(way_.angle()) / 11.25), 32)
		c.add_to_group("crescents")
		c._stands()
		it_.get_parent().add_child(c)

	func holds(p: Vector2) -> bool:
		var q := (p - from) / LIES
		var on := q.dot(way) - at
		return on >= -20.0 and on <= 15.0 and absf(q.cross(way)) <= WIDE

	func _stands() -> void:
		position = (from + way * LIES * at).round()
		visible = position.y > TOP - 6.0
		queue_redraw()

	func _physics_process(dt: float) -> void:
		at += FLIES * dt
		if at > ends:
			queue_free()
			return
		_stands()
		it.scatters(holds, position - way * LIES * 30.0)
		var hero := Lesson.hero_of(self)
		if hero and holds(hero.global_position):
			it.hurts(hero, "crescent", hero.global_position - way * LIES * 9.0)

	func _draw() -> void:
		Throne.part(self, "crescent", CELL, FOOT, (Game.now() - born) / 70 % 3, row)


class Arc extends Node2D:
	## And off Lio's, in the end: gold, and right through him.
	const CELL := Vector2(76, 60)
	const FOOT := Vector2(38, 32)
	const LASTS := 260                                 # ms
	var way := Vector2.UP
	var from := Vector2.ZERO
	var born := Game.now()

	static func flies(it: LastKeeper, hero: Hero) -> void:
		var a := Arc.new()
		a.from = it.global_position
		a.way = Bargain.way_to(hero.global_position, it.global_position)
		a.z_index = 12
		a.position = a.from
		a.add_to_group("arcs")
		it.get_parent().add_child(a)
		Council.Spark.burst(it.get_parent(), a.from, 34.0, 4, 5, 24.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > LASTS:
			queue_free()
		position = (from + way * LIES * (0.36 * ms - 14.0) + Vector2(0, -22)).round()
		queue_redraw()

	func _draw() -> void:
		Throne.part(self, "arc", CELL, FOOT, (Game.now() - born) / 66 % 2, posmod(roundi(rad_to_deg(way.angle()) / 22.5), 16))


class Bits extends Node2D:
	## What breaks off flies out, turning, and each piece says where it comes down.
	var it: LastKeeper
	var from := Vector2.ZERO
	var high := 24.0                                   # px
	var takes := 640                                   # ms
	var move := "shard"
	var kinds := [0, 1, 2]
	var black := false                                 # (sparks of the sun, and no pieces)
	var born := Game.now()
	var reds := Rampart.Reds.new()

	static func fly(it_: LastKeeper, from_: Vector2, high_: float, at: Array, takes_: int, move_: String, r := 24.0, kinds_ := [0, 1, 2]) -> void:
		var those := at.filter(func(p: Vector2) -> bool: return p.x > Stage.LEFT - 14 and p.x < Stage.RIGHT + 14 and p.y > TOP + 10.0 and p.y < Stage.FOOT + 6)
		if those.is_empty():
			return
		var b := Bits.new()
		b.it = it_
		b.from = from_
		b.high = high_
		b.takes = takes_
		b.move = move_
		b.kinds = kinds_
		b.black = move_ == "spark"
		b.z_index = 12
		b.reds.top = GROUND
		b.reds.lies(those, r)
		b.add_to_group("bits")
		it_.get_parent().add_child(b.reds)
		b.tree_exiting.connect(b.reds.queue_free)
		it_.get_parent().add_child(b)

	func _physics_process(_dt: float) -> void:
		if reds.landed_at >= 0:
			if Game.now() - reds.landed_at > 80:
				queue_free()
			return
		reds.fill = float(Game.now() - born) / takes
		queue_redraw()
		if reds.fill < 1.0:
			return
		reds.land()
		Game.shake(3, 200)
		for p in reds.at:
			if black:
				Pop.bursts(get_parent(), p - Vector2(0, 6))
			else:
				Wattle.dust(get_parent(), p)
		it.scatters(reds.holds, from)
		var hero := Lesson.hero_of(self)
		if hero and reds.holds(hero.global_position):
			it.hurts(hero, move, reds.nearest(hero.global_position))

	func _draw() -> void:
		if reds.landed_at >= 0:
			return
		var k := clampf(reds.fill, 0.0, 1.0)
		var ms := Game.now() - born
		for i in reds.at.size():
			var at := from.lerp(reds.at[i], k) - Vector2(0, high * (1.0 - k) + (150.0 + 40.0 * (i % 3)) * k * (1.0 - k))
			var f := ms / 62 + i * 3
			if black:
				Throne.part(self, "eclipse", Vector2(40, 40), Vector2(20, 26), f % 4, 1, at)
			else:
				Throne.part(self, "shard", Vector2(28, 28), Vector2(14, 19), f % 8, kinds[i % kinds.size()], at)


class Sword extends Node2D:
	## He has let go of it. It spins flat over the ground, from edge to edge, and each time through where Lio stands; and back to his hand.
	const CELL := Vector2(112, 80)
	const HALF := 44.0                                 # px to either side
	const WAITS := 580                                 # ms: at the edge, and red where it goes next;
	const GAP := 1370                                  # longer if it would be back too soon: from one time past Lio to the next there is time for his fist
	const LEGS := 6                                    # so many times through the hall
	const PACE := 665.0                                # px a second, over the ground
	var it: LastKeeper
	var does := "flies"
	var since := Game.now()
	var born := Game.now()
	var at := Vector2.ZERO
	var from := Vector2.ZERO
	var way := Vector2.DOWN                            # over the ground
	var long := 0.0
	var run := 0.0
	var legs := 0
	var home := false
	var by := false                                    # it has gone past Lio on this way,
	var by_at := -10000                                # and when it last did
	var waits := WAITS
	var red := Stroke.new()

	static func flies(it_: LastKeeper, way_: Vector2) -> Sword:
		var s := Sword.new()
		s.it = it_
		s.at = it_.global_position + way_ * LIES * 14.0
		s.position = s.at.round()
		s.add_to_group("swords")
		var shade := Actor.make_shadow(Vector2i(73, 31))
		s.add_child(shade)
		it_.get_parent().add_child(s.red)
		s.tree_exiting.connect(s.red.queue_free)
		it_.get_parent().add_child(s)
		s.leaves(way_, Throne.edge(s.at, way_))
		return s

	func leaves(way_: Vector2, long_: float) -> void:
		does = "flies"
		way = way_
		long = long_
		from = at
		run = 0.0
		by = false
		_reddens(1.0)
		Game.shake(2, 120)

	func holds(p: Vector2, less := 0.0) -> bool:
		return Lesson.far(p, at) <= HALF - less and not (home and does == "flies" and ((p - from) / LIES).dot(way) > long)          # (home, it goes as far as his hand, and strikes nobody behind him)

	func back_in(p: Vector2) -> float:
		## ms, till it goes past there.
		var t := Game.now()
		if does == "spins":
			return since + waits - t + Lesson.far(at, p) / PACE * 1000.0
		if not by:
			return (((p - from) / LIES).dot(way) - run) / PACE * 1000.0
		return maxf(by_at + GAP - t, WAITS + (long - run + Lesson.far(from + way * LIES * long, p)) / PACE * 1000.0)

	func _reddens(k: float) -> void:
		red.lies(at, way, clampf(long - run, 1.0, HALF) if home else HALF, PI, [way], HALF, long - run if home else 9999.0)
		red.fill = k

	func _physics_process(dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if it.dead or hero == null:
			queue_free()
			return
		if does == "flies":
			run = minf(long, run + PACE * dt)
			at = from + way * LIES * run
			position = at.round()
			_reddens(1.0)
			it.scatters(holds, at - way * LIES * 30.0)
			if holds(hero.global_position):
				it.hurts(hero, "sword", at - way * LIES * 12.0)
			if not by and ((hero.global_position - from) / LIES).dot(way) < run - HALF:
				by = true
				by_at = Game.now()
			if run >= long:
				Boss.Marker.slimmest = minf(Boss.Marker.slimmest, HALF)
				if home:
					it.sword = null
					queue_free()
					return
				legs += 1
				does = "spins"
				since = Game.now()
				waits = maxi(WAITS, by_at + GAP - since - int(Lesson.far(at, hero.global_position) / PACE * 1000.0))
				home = legs >= LEGS
				red.visible = false
			queue_redraw()
			return
		var k := float(Game.now() - since) / waits
		if k < 0.4 or not red.shown():
			var to := it.global_position if home else hero.global_position
			way = Bargain.way_to(at, to)
			run = 0.0
			long = Lesson.far(at, to) if home else Throne.edge(at, way)
		_reddens(k)
		if holds(hero.global_position, 8.0):
			it.hurts(hero, "sword", at)
		if k >= 1.0:
			leaves(way, long)
		queue_redraw()

	func _draw() -> void:
		Throne.part(self, "sword", CELL, Vector2(56, 52), (Game.now() - born) / 50 % 8, 0)


# ---- the six who run behind Lio

class Mate extends Sprite2D:
	## One after the other they run behind Lio, each with his light; and with Lio's blows theirs come too. The dark throws them far apart. Whoever stands alone out there waits till Lio comes by, or till he finds the way himself.
	const FIRST := 34.0                                # px behind Lio,
	const EACH := 23.0                                 # and behind one another
	const PACE := 190.0                                # px a second
	const NEAR := 34.0                                 # px: so near Lio has to come to one whom he has lost
	const GIVES := 520                                 # ms: and in the middle of it his light goes
	const GOES_AT := 240
	var who := 0
	var it: LastKeeper
	var does := "waits"
	var since := Game.now()
	var at := Vector2.ZERO
	var rests := 0                                     # until then he can't send another
	var joined := 0
	var look := 3                                      # 0 down, 1 left, 2 right, 3 up
	var v := Vector2.ZERO                              # px a ms, evened out
	var on := false
	var goes := false
	var gave := false
	var lasts := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var high := 0.0
	var stays := 0

	static func stands(it_: LastKeeper, who_: int) -> Mate:
		var m := Mate.new()
		m.who = who_
		m.it = it_
		m.joined = who_
		m.texture = Game.tex("companions/%s.png" % Bargain.WHO[who_])
		m.hframes = 10
		m.vframes = 24
		m.centered = false
		m.offset = Vector2(-32, -46)
		m.at = HOMES[who_]
		m.position = m.at
		var shade := Actor.make_shadow(Vector2i(19, 5))
		shade.show_behind_parent = true
		m.add_child(shade)
		it_.get_parent().add_child(m)
		return m

	static func looks(way: Vector2, lean := 1.0) -> int:
		return (1 if way.x < 0.0 else 2) if absf(way.x) * lean >= absf(way.y) else 3 if way.y < 0.0 else 0

	func turns(next: String) -> void:
		does = next
		since = Game.now()

	func _off(to_: Vector2, next: String, ms: int, high_: float) -> void:
		from = at
		to = to_.clamp(Vector2(Stage.LEFT + 14, TOP + 14.0), Vector2(Stage.RIGHT - 14, 294))
		lasts = ms
		high = high_
		look = looks(from - to)
		turns(next)

	func flies(by: Vector2) -> void:
		## A stroke has caught him: he is back in a moment.
		var way := Bargain.way_to(by, at) if Lesson.far(by, at) > 2.0 else Vector2.from_angle(randf() * TAU)
		rests = Game.now() + 2500
		Council.Spark.burst(get_parent(), at, 20.0, who, 5, 18.0)
		_off(at + way * LIES * 54.0, "thrown", 330, 20.0)

	func flung(late: int) -> void:
		## The throne has: far out into the dark. (Coralie sings, and is back first.)
		rests = Game.now() + 1500
		stays = 3200 if who == 2 else 6500 + 4600 * late
		_off(FAR[who], "flung", 640, 90.0)

	func found() -> void:
		joined = Game.now()
		turns("runs")
		Council.Spark.burst(get_parent(), at, 26.0, who, 12, 26.0)

	func gives() -> void:
		rests = Game.now() + LastKeeper.HELPS[1]
		gave = false
		look = looks(it.global_position - at)
		turns("gives")

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - since
		var hero := Lesson.hero_of(self)
		var was := at
		if lasts > 0:
			var k := minf(1.0, float(ms) / lasts)
			at = from.lerp(to, 1.0 - pow(1.0 - k, 1.6))
			if k >= 1.0:
				lasts = 0
				turns("lost" if does == "flung" else "runs")
		elif does == "runs":
			var n: int = it.line.find(self)
			var goal: Vector2 = it.slots[n] if n >= 0 and n < it.slots.size() else at
			var far := at.distance_to(goal)
			on = far > (0.6 if on else 3.0)
			if on:
				at = at.move_toward(goal, (1.7 if far > EACH * 2.0 else 1.0) * PACE * dt)
		elif does == "gives":
			if ms >= GOES_AT and not gave:
				gave = true
				Ray.goes_to(it, self)
			if ms >= GIVES:
				turns("runs")
		elif does == "lost" and (ms > stays or ms > 250 and hero and at.distance_to(hero.global_position) < NEAR):
			found()
		v = v.lerp((at - was) / (dt * 1000.0), minf(1.0, dt * 1000.0 / 70.0))
		var fast := absf(v.x) + absf(v.y)
		goes = fast > (0.006 if goes and does == "runs" else 0.014)
		if does != "gives" and does != "waits" and lasts == 0:
			look = looks(v if goes else (it.global_position if not it.dead else hero.global_position) - at, 1.3 if look in [1, 2] else 0.77)          # (he doesn't dither between two views)
		position = at.round()
		_drawn()

	func _drawn() -> void:
		var ms := Game.now() - since
		var t := Game.now() + who * 130
		var k := clampf(float(ms) / lasts, 0.0, 1.0) if lasts > 0 else 0.0
		offset = Vector2(-32, -46.0 - roundf(4.0 * high * k * (1.0 - k)))
		if lasts > 0:
			frame = (16 + look) * 10 + (0 if ms < 90 else 1)
		elif does == "gives":
			frame = (8 + look) * 10 + mini(7, ms / 65)
		elif goes:
			frame = (4 + look) * 10 + t / 90 % 8
		else:
			frame = look * 10 + t / 140 % 10


class Ray extends Node2D:
	## His light goes after Lio's blow, and into him.
	const LASTS := 240                                 # ms
	var it: LastKeeper
	var who := 0
	var from := Vector2.ZERO
	var born := Game.now()

	static func goes_to(it_: LastKeeper, m: Mate) -> void:
		var r := Ray.new()
		r.it = it_
		r.who = m.who
		r.from = m.at - Vector2(0, 20)
		r.z_index = 13
		r.add_to_group("rays")
		it_.get_parent().add_child(r)

	func _physics_process(_dt: float) -> void:
		queue_redraw()
		if Game.now() - born < LASTS:
			return
		queue_free()
		it.lit_by(who)

	func _draw() -> void:
		var to := it.global_position - Vector2(0, 38)
		for i in 7:
			var k := float(Game.now() - born) / LASTS - i * 0.06
			if k > 0.0 and k < 1.0:
				draw_texture_rect_region(Game.tex(Council.SHEET % "spark"), Rect2((from.lerp(to, k) - Vector2(5, 5.0 + 20.0 * sin(k * PI))).round(), Vector2(11, 11)), Rect2((0 if i < 3 else 1 if i < 5 else 2) * 11, who * 11, 11, 11))


# ---- the throne

class Thrown extends Node2D:
	## He has torn it out, and holds it over his head; and then he throws it, and it is dark.
	const CELL := Vector2(124, 116)
	const R := 92.0                                    # px round it, where it comes down
	const FLIES := 540                                 # ms
	const HIGH := 52.0                                 # px
	const HELD := 112.0
	const RINGS := [[122.0, 6], [178.0, 10]]           # px, and so many: there its pieces come down
	var it: LastKeeper
	var from := Vector2.ZERO
	var goal := Vector2.INF
	var since := Game.now()
	var up_ := 20.0
	var shade := Actor.make_shadow(Vector2i(69, 31))

	static func torn(it_: LastKeeper) -> Thrown:
		var t := Thrown.new()
		t.it = it_
		t.shade.visible = false
		t.add_child(t.shade)
		t.add_to_group("thrown")
		t._stands(0.0)
		it_.get_parent().add_child(t)
		return t

	func leaves(to: Vector2) -> void:
		from = position
		goal = to
		since = Game.now()
		z_index = 11
		shade.visible = true
		shade.z_index = -12

	func _stands(k: float) -> void:
		var q := k * k * (3.0 - 2.0 * k)
		position = Vector2(roundf(lerpf(SEAT.x, it.global_position.x, q)), it.global_position.y - 1.0)        # (behind him, as long as he holds it)
		up_ = 20.0 + (HELD - 20.0) * q
		queue_redraw()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		if not goal.is_finite():
			_stands(clampf(ms / 400.0, 0.0, 1.0))
			return
		var k := minf(1.0, float(ms) / FLIES)
		position = from.lerp(goal, k).round()
		up_ = lerpf(HELD, 26.0, k) + 4.0 * HIGH * k * (1.0 - k)
		queue_redraw()
		if k < 1.0:
			return
		var hero := Lesson.hero_of(self)
		Throne.quake(get_parent(), goal)
		it.crashes(hero)
		var places := []
		for ring: Array in RINGS:
			places.append_array(Throne.round_(goal, ring[0], ring[1]))
		Bits.fly(it, goal, 24.0, places, 640, "shard", 26.0, [0, 1, 0, 2])
		queue_free()

	func _draw() -> void:
		Throne.part(self, "thrown", CELL, Vector2(62, 58.0 + roundf(up_)), (Game.now() - since) / 72 % 8 if goal.is_finite() else 0, 0)


# ---- the lantern on its chain

class Spiral extends Node2D:
	## A chain's length further out with each turn, or further in; and wherever it has been a black sun goes down. Its way leads right through where Lio stands when it sets off. Between two of its rounds there is room for one.
	const FROM := 15.0                                 # px from him
	const GROWS := 70.0
	const HALF := 22.0                                 # px to either side
	const TURN := 893.0                                # ms, once round
	const TURNS := 4.2                                 # and so often: to the edges of the hall
	const SHOWS := 760.0                               # ms: so long before it one sees where;
	const BURNS := 400.0                               # and so long it burns there
	const APART := 19.0                                # px, from one of them to the next
	var it: LastKeeper
	var dir := 1.0
	var back := false                                  # from outside in
	var start := 0.0                                   # radians, over the ground
	var born := 0
	var was := 0.0
	var left := 0.0
	var seen := false

	static func turns_round(it_: LastKeeper, hero: Hero, dir_: float, lead: int, back_: bool) -> Spiral:
		var s := Spiral.new()
		s.it = it_
		s.dir = dir_
		s.back = back_
		s.born = Game.now() + lead
		s.position = it_.global_position.round()
		var q := (hero.global_position - s.position) / LIES
		s.start = q.angle() - dir_ * TAU * fposmod((q.length() - FROM) / GROWS, 1.0)
		s.z_index = -1
		s.material = ShaderMaterial.new()
		s.material.shader = preload("res://shaders/spiral.gdshader")
		for k: Array in [["from", FROM], ["grows", GROWS], ["half_", HALF], ["turns", TURNS], ["turn", TURN], ["start", s.start], ["dir", dir_], ["back", back_], ["shows", SHOWS], ["top", GROUND - s.position.y], ["ms", -100000.0]]:
			s.material.set_shader_parameter(k[0], k[1])
		s.add_to_group("spirals")
		it_.get_parent().add_child(s)
		return s

	func ms() -> float:
		return Game.now() - born

	func ends() -> float:
		return TURN * TURNS

	func spot(t: float) -> Array:
		## Where it is then: the place, the angle over the ground, how far from him.
		var n := clampf(ends() - t if back else t, 0.0, ends()) / TURN
		var a := start + dir * TAU * n
		var r := FROM + GROWS * n
		return [position + Vector2.from_angle(a) * r * LIES, a, r]

	func when(p: Vector2) -> float:
		## And when it comes there: ms; −1: never.
		var q := (p - position) / LIES
		var part_ := fposmod((q.angle() - start) * dir / TAU, 1.0)
		var n := maxf(0.0, roundf((q.length() - FROM) / GROWS - part_)) + part_
		if p.y < GROUND or n > TURNS or absf(q.length() - FROM - GROWS * n) > HALF:
			return -1.0
		return (TURNS - n if back else n) * TURN

	func burns(p: Vector2) -> bool:
		var t := when(p)
		return t >= 0.0 and ms() - t >= -30.0 and ms() - t <= BURNS

	func comes(p: Vector2, within := SHOWS) -> bool:
		var t := when(p)
		return t >= 0.0 and t - ms() > -BURNS and t - ms() < within

	func _physics_process(_dt: float) -> void:
		var now_ := ms()
		material.set_shader_parameter("ms", now_)
		if now_ > ends() + BURNS + 60.0:
			queue_free()
			return
		if now_ < 0.0:
			return
		var t := was
		var before: Vector2 = spot(t)[0]
		while t < minf(now_, ends()):
			t += 5.0
			var p: Vector2 = spot(t)[0]
			left -= Lesson.far(before, p)
			before = p
			if left <= 0.0:
				left += APART
				if p.y > TOP + 5.0 and p.y < Stage.FOOT + 28 and p.x > Stage.LEFT - 24 and p.x < Stage.RIGHT + 24:
					Half.sets(get_parent(), p)
		was = t
		var hero := Lesson.hero_of(self)
		if hero and burns(hero.global_position):
			it.hurts(hero, "lantern", position)
		it.scatters(burns, position)

	func _draw() -> void:
		draw_rect(Rect2(Vector2(Stage.LEFT - 6, GROUND) - position, Vector2(Stage.BROAD + 12, 240)), Color.WHITE)


class Half extends Sprite2D:
	## A black sun, half in the ground. Right before Lio it stays low, or one couldn't see him.
	const LASTS := 540                                 # ms
	var born := Game.now()

	static func sets(parent: Node, at: Vector2) -> void:
		var h := Half.new()
		h.texture = Game.tex(SHEET % "halfsun")
		h.hframes = 8
		h.centered = false
		h.offset = Vector2(-28, -34)
		h.position = at.round()
		h.add_to_group("halves")
		parent.add_child(h)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms >= LASTS:
			queue_free()
		var hero := Lesson.hero_of(self)
		var by := position - hero.global_position if hero else Vector2.ZERO
		var low := by.y > 0.0 and by.y < 40.0 and absf(by.x) < 30.0
		frame = (1 if ms < 480 else 7) if low else 0 if ms < 60 else 1 if ms < 120 else 2 + ms / 75 % 4 if ms < 420 else 6 if ms < 480 else 7


class Lantern extends Node2D:
	## From his fist to the lantern, link by link.
	const CELL := Vector2(44, 40)
	const LINK := [Color8(0x5D, 0x55, 0x80), Color8(0xA4, 0x9C, 0xC4)]
	const DARK := Color8(0x12, 0x0D, 0x1C)
	var it: LastKeeper
	var up_ := 0.0                                     # px over the ground
	var way := 90.0                                    # degrees: it leans that way,
	var angle := 0.0                                   # and stands there, seen from him, over the ground
	var sag := 4.0
	var shade := Actor.make_shadow(Vector2i(23, 11))

	func _init() -> void:
		visible = false
		add_child(shade)

	func hangs(at: Vector2, up__: float, way_: float, sag_ := 4.0) -> void:
		position = at.round()
		up_ = roundf(up__)
		way = way_
		sag = sag_
		visible = true
		shade.visible = up_ < 60.0 and position.y > TOP - 6.0
		queue_redraw()

	func _process(_dt: float) -> void:
		if visible:
			queue_redraw()

	func _draw() -> void:
		var fist := it.mark_of(1)
		var from := (it.global_position + (fist if fist.is_finite() else Vector2(0, -50)) - position).round()
		var to := Vector2(0, -up_ - 8.0)
		var n := maxi(1, roundi(from.distance_to(to) / 4.0))
		for i in n + 1:
			var k := float(i) / n
			var p := (from.lerp(to, k) + Vector2(0, sag * 4.0 * k * (1.0 - k))).round()
			draw_rect(Rect2(p - Vector2(1, 1), Vector2(3, 3)), DARK)
			draw_rect(Rect2(p, Vector2(1 if i % 2 else 2, 1)), LINK[i % 2])
		Throne.part(self, "lantern", CELL, Vector2(22, 20.0 + up_), posmod(roundi(way / 22.5), 16), Game.now() / 100 % 2)


# ---- all his small suns

class Lights extends Actor:
	## Six at a time stream out of his lantern, and each time a little further round; there they hang, and all of them turn round him; and all at once they fly back. A blow puts them out.
	const ARMS := 6
	const BEATS := 12                                  # so often,
	const EACH := 168                                  # ms
	const TURNS := 13.0                                # degrees, further round each time
	const SWIRL := 16.6                                # degrees a second: so all of them turn round him
	const PACE := 78.0                                 # px a second
	const FLIES := 2780                                # ms, till they hang;
	const HANGS := 522                                 # and so long
	const HOME := 243.0                                # px a second, on their way back;
	const BACK := 1010                                 # ms: then the last of them is there
	const R := 11.0                                    # px round each of them,
	const BURST := 100.0                               # and round them all;
	const OPENS := 62.0                                # and round his lantern, as the first of them burst out of it
	const WAKES := 160                                 # ms: so old a sun has to be before it strikes
	var it: LastKeeper
	var all: Array = []                                # [degrees, px from him, ms since then]
	var shades := Shades.new()
	var beat := 0
	var does := "streams"
	var born := Game.now()
	var since := 0
	var turn := randf() * 60.0
	var last := Vector2.INF                            # which of them his blow meets

	static func streams(it_: LastKeeper) -> Lights:
		var l := Lights.new()
		l.it = it_
		l.position = it_.global_position.round()
		l.add_to_group("foe")
		l.add_to_group("lights")
		it_.get_parent().add_child(l)
		return l

	func _ready() -> void:
		collision_layer = 0
		collision_mask = 0
		box = Vector2(-20, -20)                        # (they hold nobody up)
		thing = true
		high = 14.0
		shades.of = self
		add_child(shades)

	func at(q: Array) -> Vector2:
		return position + Vector2.from_angle(deg_to_rad(q[0])) * float(q[1]) * LIES

	func nearest(from: Vector2) -> Vector2:
		last = Vector2.INF
		for q: Array in all:
			if q[2] >= 200.0 and (not last.is_finite() or at(q).distance_squared_to(from) < last.distance_squared_to(from)):
				last = at(q)
		return last if last.is_finite() else Vector2(-9999, -9999)

	func take_hit(_dmg: int, from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		var there := nearest(from)
		if last.is_finite():
			puts_out(func(q: Array) -> bool: return at(q).distance_to(there) < 27.0)

	func puts_out(which: Callable) -> void:
		for q: Array in all.duplicate():
			if which.call(q):
				all.erase(q)
				Pop.bursts(get_parent(), at(q) - Vector2(0, 14))

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		var hero := Lesson.hero_of(self)
		if does == "streams":
			while beat < BEATS and ms >= beat * EACH:
				for i in ARMS:
					all.append([turn + 360.0 / ARMS * i + TURNS * beat, 24.0, 0.0])
				beat += 1
			if ms >= FLIES:
				does = "hangs"
				since = Game.now()
				it.marker.mark(position, BURST)
		for q: Array in all:
			q[0] += SWIRL * dt
			q[2] += dt * 1000.0
			q[1] += PACE * dt if does == "streams" else -HOME * dt if does == "home" else 0.0
		var on := Game.now() - since
		if does == "hangs":
			it.marker.progress = float(on) / (HANGS + BACK)
			if on >= HANGS:
				does = "home"
				since = Game.now()
		elif does == "home":
			it.marker.progress = float(HANGS + on) / (HANGS + BACK)
			all = all.filter(func(q: Array) -> bool: return q[1] > 14.0)
			if on >= BACK:
				Throne.blast(get_parent(), position)
				it.lights = null
				it.lands(hero, "burst", 8)
				queue_free()
				return
		if hero:
			for q: Array in all:
				if q[2] > WAKES and Lesson.far(at(q), hero.global_position) <= R:
					var out := Vector2.from_angle(deg_to_rad(q[0])) * LIES * (-9.0 if does == "home" else 9.0)
					if it.hurts(hero, "light", hero.global_position - out):
						all.erase(q)
						Pop.bursts(get_parent(), at(q) - Vector2(0, 14))
					break
		queue_redraw()

	func _draw() -> void:
		var those := all.map(func(q: Array) -> Array: return [at(q), q])
		those.sort_custom(func(a: Array, b: Array) -> bool: return a[0].y < b[0].y)
		for s: Array in those:
			if s[0].y < TOP - 20.0:
				continue
			var q: Array = s[1]
			var ms := int(q[2])
			var f := int(ms + absf(q[0])) / 90
			var sways := 0.0 if does == "home" else roundf(sin(ms * 0.006 + deg_to_rad(q[0]) * 5.0))
			Throne.part(self, "eclipse", Vector2(40, 40), Vector2(20, 20), ms / 55 if ms < 220 else f % 4, 0 if ms < 220 else 1, s[0] - position + Vector2(f % 2 if does == "hangs" else 0, sways - 14.0))


class Shades extends Node2D:
	## What they throw on the floor.
	var of: Lights
	var spot := Actor.blob(15, 7)

	func _init() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		material = m
		z_index = -1

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		for q: Array in of.all:
			var p := of.at(q)
			if p.y > TOP - 6.0:
				draw_texture(spot, (p - of.position).round() - Vector2(7, 3))


# ---- stroke upon stroke

class Net extends Node2D:
	## Each lies right across the hall, and none of them has come down yet. Somewhere near Lio they leave a place free.
	const MANY := [14, 16]
	const EACH := 52                                   # ms, from one to the next
	const HALF := 24.0                                 # px to either side
	const FREE := 23.0                                 # px: at least so much round that place
	const BURSTS := 64                                 # ms, a drawing
	var spot := Vector2.ZERO
	var cuts: Array = []                               # a place on each, and which way is across it, over the ground
	var many := 0
	var fill := 0.0
	var landed_at := -1

	static func lies(parent: Node, hero: Hero, n: int, from := Vector2.INF) -> Net:
		var o := Net.new()
		o._thinks(hero.global_position, int(MANY[n]), from)
		o.z_index = -1
		o.material = ShaderMaterial.new()
		o.material.shader = preload("res://shaders/cuts.gdshader")
		o.material.set_shader_parameter("top", GROUND)
		o.material.set_shader_parameter("half_", HALF)
		o.add_to_group("nets")
		parent.add_child(o)
		o._process(0.0)
		return o

	func _thinks(him: Vector2, all: int, from: Vector2) -> void:
		## The free place: a step or two from Lio; and the second time a step or two from the first one.
		var at := from if from.is_finite() else him
		spot = at.clamp(Vector2(Stage.LEFT + 34, TOP + 50.0), Vector2(Stage.RIGHT - 34, 278)).round()
		for i in 240:
			var p := at + Vector2.from_angle(randf() * TAU) * LIES * (randf_range(50.0, 90.0) if from.is_finite() else randf_range(28.0, 48.0))
			if Rect2(Stage.LEFT + 34, TOP + 50.0, Stage.BROAD - 68, 228.0 - TOP).has_point(p) and Lesson.far(p, him) < 96.0:
				spot = p.round()
				break
		var turn := randf() * TAU / 5.0
		var those := []
		for i in all:                                  # five shut it in, and the others lie anywhere
			var way := Vector2.from_angle(turn + (TAU / 5.0 * i if i < 5 else deg_to_rad(137.5) * i))
			var off := HALF + FREE + (randf() * 5.0 if i < 5 else 16.0 + fmod((i - 5) * 0.618, 1.0) * 230.0)
			those.append([spot + way * off * LIES, way])
		for i in all:                                  # (now one of these, now one of those)
			cuts.append(those[(i * 5 + 5) % all])

	func adds() -> void:
		many = mini(many + 1, cuts.size())

	func holds(p: Vector2) -> bool:
		return p.y >= GROUND and range(many).any(func(i: int) -> bool: return absf(((p - cuts[i][0]) / LIES).dot(cuts[i][1])) <= HALF)

	func bursts() -> void:
		landed_at = Game.now()
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, HALF)

	func _process(_dt: float) -> void:
		var i := -1 if landed_at < 0 else (Game.now() - landed_at) / BURSTS
		if i > 5:
			queue_free()
			return
		var those := PackedVector4Array()
		for c: Array in cuts:
			those.append(Vector4(c[0].x, c[0].y, c[1].x, c[1].y))
		those.resize(16)
		material.set_shader_parameter("cuts", those)
		material.set_shader_parameter("n", many)
		material.set_shader_parameter("fill", ceilf(fill * 4.0) / 4.0)
		material.set_shader_parameter("bursts", i)

	func _draw() -> void:
		draw_rect(Rect2(Stage.LEFT - 6, GROUND, Stage.BROAD + 12, 240), Color.WHITE)


# ---- the black sun

class Black extends Node2D:
	## He has brought it down. It comes nearer; and then it bounds after Lio, and each time sparks of it fly out.
	const CELL := Vector2(212, 188)
	const FOOT := Vector2(106, 134)
	const R := 84.0                                    # px round it, where it comes down;
	const LAST := 100.0                                # and the last time
	const TAKES := [980, 930, 890, 850, 820, 930]      # ms, from one bound to the next
	const HIGH := 118.0
	const NEARS := 640
	const LANDS := 171
	const SPARKS := 6
	var it: LastKeeper
	var does := "nears"
	var since := Game.now()
	var n := 0
	var up_ := 34.0
	var from := Vector2.ZERO
	var from_up := 0.0
	var goal := Vector2.INF
	var shade := Actor.make_shadow(Vector2i(75, 33))
	var ball := Sprite2D.new()
	var ghost: Sprite2D                                # Lio's edge, on it, where it hides him

	static func comes(it_: LastKeeper) -> Black:
		var b := Black.new()
		b.it = it_
		b.position = Vector2(SKY.x, TOP + 6.0)
		b.shade.visible = false
		b.add_child(b.shade)
		b.ball.texture = Game.tex(SHEET % "blacksun")
		b.ball.hframes = 6
		b.ball.vframes = 4
		b.ball.centered = false
		b.ball.offset = -FOOT
		b.ghost = Mirrors.outline(b.ball)
		b.add_child(b.ball)
		b.add_to_group("blacks")
		it_.get_parent().add_child(b)
		b._shows()
		return b

	func is_last() -> bool:
		return n >= TAKES.size() - 1

	func left() -> int:
		return int(TAKES[mini(n, TAKES.size() - 1)]) - (Game.now() - since)

	func _turns(next: String) -> void:
		does = next
		since = Game.now()

	func _sets(hero: Hero) -> void:
		from = position
		from_up = up_
		goal = (hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.145).clamp(Vector2(Stage.LEFT + 20, TOP + 22.0), Vector2(Stage.RIGHT - 20, 290)).round()
		it.marker.mark(goal, LAST if is_last() else R)
		_turns("flies")

	func _physics_process(_dt: float) -> void:
		_goes(Lesson.hero_of(self))
		_shows()

	func _goes(hero: Hero) -> void:
		var ms := Game.now() - since
		if hero == null:
			return
		if does == "nears":
			if ms >= NEARS:
				_sets(hero)
			return
		if does == "lands":
			if ms >= LANDS:
				n += 1
				_sets(hero)
			return
		var k := minf(1.0, float(ms) / int(TAKES[n]))
		position = from.lerp(goal, k).round()
		up_ = from_up * (1.0 - k) + 4.0 * HIGH * k * (1.0 - k)
		shade.visible = position.y > TOP - 4.0 and up_ < 90.0
		it.marker.progress = k
		if k < 1.0:
			return
		up_ = 0.0
		var ends := is_last()
		Throne.blast(get_parent(), goal, 0 if ends else 2)
		it.lands(hero, "sun", 10 if ends else 6)
		Bits.fly(it, goal, 20.0, Throne.round_(goal, 128.0 if ends else 124.0, 9 if ends else SPARKS), 540, "spark")
		if ends:
			Bits.fly(it, goal, 20.0, Throne.round_(goal, 188.0, 14), 760, "spark")
			Once.plays(get_parent(), "blacksun", CELL, FOOT, 6, 85, goal, {"row": 2, "z": 0})
			it.has_carried()
			queue_free()
		else:
			_turns("lands")

	func _shows() -> void:
		var ms := Game.now() - since
		ball.position.y = -roundf(up_)
		ball.frame = 18 + mini(3, ms / 160) if does == "nears" else 6 + mini(2, ms / 57) if does == "lands" else ms / 80 % 4
		Mirrors.outlines(ghost, Lesson.hero_of(self), self)


# ---- his end

class Kneels extends Node2D:
	## Down on his knee; he holds out his hand; it turns gold in him; and from his feet up he is all light.
	const CELL := Vector2(168, 128)
	const FOOT := Vector2(84, 108)
	var it: LastKeeper
	var seen := Vector2i(-1, -1)

	static func down(it_: LastKeeper) -> void:
		var k := Kneels.new()
		k.it = it_
		k.position = it_.global_position.round()
		k.add_child(Actor.make_shadow(Vector2i(31, 11)))
		it_.get_parent().add_child(k)

	func _process(_dt: float) -> void:
		var ms := Game.now() - it.state_at
		var t: Dictionary = LastKeeper.T
		var cell := Vector2i(-1, -1)
		if ms < 332:
			pass
		elif ms < 332 + 6 * 105:
			cell = Vector2i((ms - 332) / 105, 0)
		elif ms < int(t["hand"]):
			cell = Vector2i(ms / 200 % 4, 1)
		elif ms < int(t["mae"]):
			cell = Vector2i(mini(5, (ms - int(t["hand"])) / 110), 2)
		elif ms < int(t["light"]):
			cell = Vector2i(ms / 200 % 4, 3)
		elif ms < int(t["light"]) + 1500:
			cell = Vector2i((ms - int(t["light"])) / 150, 4)
		if it.dead:
			cell = Vector2i(-1, -1)
		get_child(0).visible = cell.x >= 0 and (cell.y < 4 or cell.x < 6)
		if cell != seen:
			seen = cell
			queue_redraw()

	func _draw() -> void:
		if seen.x >= 0:
			Throne.part(self, "end", CELL, FOOT, seen.x, seen.y)
