class_name Bargain
extends RefCounted
## What the fight with Shadow Lio is made of (shadow_lio.gd; the pictures: art/src/handdrawn/shadowlio/things.py). Six armies hold a ring of light, and in the middle of it stands Lio as he would be if he had said yes.
## Place: the round place, and the dome behind it. Lamp: one of the six; Mate: who has come with it, and strikes whenever Lio does. Shades: whoever stands in the light of six lamps throws six shadows. Book: it writes for him, and is
## his ink. Ink: a stroke of all that, red before and black after; End: the two words that lie in the last one; Swipe: the way of his sword. Sea: black fire over the whole place, and Flames: how it burns. Rain: ink that comes down,
## or bursts up, in many places at once. Double: Lio's own shadow, on his heels, and Wet: what it leaves behind it. Twin: one of his six, and Volley: those who run at once. Lines, Cracks, Whirl, Blot, Flake, Stream, Name, Bird.

const SHEET := "enemies/shadow-lio-%s.png"
const PICTURES := ["plaza", "dome", "bird", "writes", "lines", "end", "blaze", "twin", "whirl", "stream", "blot", "crack", "flake", "name"]
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat,
const LIES := Vector2(1, FLAT)
const MID := Vector2(120, 190)
const TOP := 90.0                                      # from here on up nobody goes,
const GROUND := TOP + 3.0                              # and from here on nothing lies on the floor
const WHO := ["kara", "thorga", "coralie", "bramble", "wren", "ithiel"]
const LAMPS := [Vector2(-30, 190), Vector2(270, 190), Vector2(45, 112), Vector2(45, 268), Vector2(195, 268), Vector2(195, 112)]
const HOMES := [Vector2(-33, 215), Vector2(273, 215), Vector2(26, 107), Vector2(24, 277), Vector2(216, 277), Vector2(214, 107)]
const ROUND := [0, 2, 5, 1, 4, 3]                      # as they stand, one beside the other
const COLOURS := [Color8(255, 122, 48), Color8(120, 208, 255), Color8(92, 236, 200), Color8(255, 176, 84), Color8(255, 224, 110), Color8(236, 242, 255)]
const FROM := 4.0                                      # px, over the ground: there a shadow of him begins,
const HALF := 10.0                                     # so far to either side,
const OPENS := 0.22                                    # and with each px so much further: the lamp is near


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func way_to(from: Vector2, to: Vector2) -> Vector2:
	## Over the ground.
	var by := (to - from) / LIES
	return by.normalized() if by.length() > 0.5 else Vector2.DOWN


static func shades(him: Vector2, lamp: Vector2, p: Vector2) -> bool:
	## Is that in the shadow he throws in this light? Then he stands between the two.
	return in_shade(him, way_to(lamp, him), p)


static func in_shade(him: Vector2, way: Vector2, p: Vector2) -> bool:
	var q := (p - him) / LIES
	var along := q.dot(way)
	return along >= FROM and absf(q.cross(way)) <= HALF + OPENS * along


static func to_shade(him: Vector2, way: Vector2, p: Vector2) -> float:
	## So far it is from there to that shadow, over the ground.
	var q := (p - him) / LIES
	var along := q.dot(way)
	return q.length() if along < FROM else maxf(0.0, (absf(q.cross(way)) - HALF - OPENS * along) / sqrt(1.0 + OPENS * OPENS))


static func around(at: Vector2, far: float, many: int, turn: float) -> Array:
	## So many places round there, as far from each other as they can be.
	return range(many).map(func(i: int) -> Vector2: return at + Vector2.from_angle(turn + TAU * i / many) * far * LIES)


static func over_the_floor(s: Sprite2D, cell: Vector2i, foot: Vector2i) -> void:
	## What lies flat round there ends where the floor ends. (Its sheet has one row.)
	var up := maxi(0, int(GROUND) - (int(s.position.y) - foot.y))
	s.region_enabled = true
	s.region_rect = Rect2(0, up, s.texture.get_width(), cell.y - up)
	s.vframes = 1
	s.offset = Vector2(-foot.x, up - foot.y)


class Place extends Node2D:
	## Those who stand behind the six have lamps, too. In the end the dome opens.
	const EACH := 230                                  # ms
	const ALL := Vector2(800, 400)
	const DOME := Vector2(320, 140)
	var opens := -1
	var seen := -1

	func _init() -> void:
		z_index = -10

	func _process(_dt: float) -> void:
		var now_ := Game.now() / 240 % 2 + (0 if opens < 0 else 2 + 2 * mini(4, (Game.now() - opens) / EACH))
		if now_ != seen:
			seen = now_
			queue_redraw()

	func _draw() -> void:
		draw_texture_rect_region(Game.tex(SHEET % "plaza"), Rect2(Stage.PICTURE, ALL), Rect2(ALL.x * (maxi(0, seen) % 2), 0, ALL.x, ALL.y))
		if opens >= 0:
			draw_texture_rect_region(Game.tex(SHEET % "dome"), Rect2(Vector2(-40, Stage.PICTURE.y), DOME), Rect2(0, DOME.y * (seen / 2 - 1), DOME.x, DOME.y))


# ---- the six

class Lamp extends Sprite2D:
	## One of the six lights. It burns high while whoever brought it holds it against the fire; and with that over it, it bends, and holds.
	var who := 0
	var lit_at := -1
	var glow: Sprite2D
	var high := false
	var bends_from := 0
	var bends_until := 0
	var next_spark := 0

	static func stands(parent: Node, who_: int) -> Lamp:
		var l := Lamp.new()
		l.who = who_
		Council.dress(l, "lamp", Vector2i(16, 30), Vector2i(8, 27))
		l.position = LAMPS[who_]
		l.glow = Council.picture("glow", Vector2i(60, 38), Vector2i(30, 19))
		l.glow.position = LAMPS[who_] + Vector2(0, 2)
		l.glow.frame = who_
		l.glow.z_index = -5
		l.glow.visible = false
		parent.add_child(l.glow)
		parent.add_child(l)
		return l

	func lights() -> void:
		lit_at = Game.now()
		flares()

	func flares() -> void:
		Council.Spark.burst(get_parent(), position, 20.0, who, 7)

	func bends(late: int, ms: int) -> void:
		bends_from = Game.now() + late
		bends_until = bends_from + ms

	func bent() -> bool:
		return Game.now() >= bends_from and Game.now() < bends_until

	func lit() -> bool:
		return lit_at >= 0

	func _process(_dt: float) -> void:
		var t := Game.now()
		frame = who * 4 + (0 if not lit() else 1 if bent() else 1 + (t / (84 if high else 150) + who) % 3)
		glow.visible = lit() and (not bent() or t / 83 % 2 == 0)
		if high and lit() and t >= next_spark:
			next_spark = t + 330
			Council.Spark.burst(get_parent(), position, 24.0, who, 1, 9.0)


class Mate extends Sprite2D:
	## Who has brought the lamp. When Lio strikes him, whoever stands behind him comes, and strikes too.
	const RUNS := 230                                  # ms: then he is there,
	const EACH := 66
	const BLOW := 4                                    # and in this drawing he strikes
	const BACK := 185.0                                # px a second, on his way home
	const BESIDE := 24.0                               # px over the ground: so far from him
	var who := 0
	var it: ShadowLio
	var does := "stands"
	var since := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var side := Vector2.DOWN                           # over the ground: from him to where he strikes
	var struck := false
	var home := Vector2.ZERO
	var late := 0

	static func stands(it_: ShadowLio, who_: int) -> Mate:
		var m := Mate.new()
		m.who = who_
		m.it = it_
		m.texture = Game.tex("companions/%s.png" % WHO[who_])
		m.hframes = 10
		m.vframes = 24
		m.centered = false
		m.offset = Vector2(-32, -46)
		m.home = HOMES[who_]
		m.position = m.home
		var shade := Actor.make_shadow(Vector2i(19, 5))
		shade.show_behind_parent = true
		m.add_child(shade)
		it_.get_parent().add_child(m)
		return m

	func turns(next: String) -> void:
		does = next
		since = Game.now()

	func raises() -> void:
		if does in ["stands", "holds"]:
			turns("raised")

	func lowers() -> void:
		if does in ["raised", "holds"]:
			turns("stands")

	func holds() -> void:
		if does in ["raised", "stands"]:
			turns("holds")

	func comes(side_: Vector2) -> void:
		side = side_
		from = position
		struck = false
		turns("comes")

	static func facing(way: Vector2) -> int:
		return (1 if way.x < 0.0 else 2) if absf(way.x) >= absf(way.y) else 3 if way.y < 0.0 else 0

	func _physics_process(dt: float) -> void:
		if does in ["comes", "strikes"] and not struck:
			if it.is_in_group("foe"):                  # wherever he goes meanwhile
				to = (it.global_position + side * LIES * BESIDE).round()
				to.y = maxf(to.y, TOP + 5.0)
			else:
				turns("goes")
		var ms := Game.now() - since
		var looks := facing(it.global_position - position)
		offset = Vector2(-32, -46)
		match does:
			"stands":
				frame = looks * 10 + (Game.now() + who * 130) / 140 % 10
			"raised":
				frame = (8 + looks) * 10 + 2
				offset.y -= int(ms / 250 % 2 == 1)
			"holds":
				frame = (8 + looks) * 10 + 1
				offset.x += Game.now() / 66 % 2 if it.lamps[who].bent() else 0
			"comes":
				var k := minf(1.0, float(ms) / RUNS)
				position = from.lerp(to, k).round()
				frame = (4 + facing(to - from)) * 10 + ms / 50 % 8
				if ms / 50 != late:                    # so fast that he leaves light behind him
					late = ms / 50
					Council.Spark.burst(get_parent(), position, 14.0, who, 2, 8.0)
				if k >= 1.0:
					turns("strikes")
			"strikes":
				var i := 2 + ms / EACH
				frame = (8 + looks) * 10 + mini(7, i)
				if not struck:
					position = to
				if i >= BLOW and not struck:
					struck = true
					it.struck_by(who)
				if i > 8:
					turns("goes")
			"goes":
				position = position.move_toward(home, BACK * dt)
				frame = (4 + facing(home - position)) * 10 + ms / 80 % 8
				if position.distance_to(home) < 0.5:
					position = home
					turns("stands")


class Shades extends Node2D:
	## His shadows. While the fire comes those in the light of whoever holds are long and dark, and their edge has the colour of that light.
	const DEEP := Color8(0x6E, 0x60, 0xA6)
	const FAINT := Color8(0xB2, 0xAA, 0xD4)
	const LONG := 760.0
	static var floor_ := PackedVector2Array([Vector2(-380, GROUND - 1), Vector2(620, GROUND - 1), Vector2(620, 452), Vector2(-380, 452)])
	var it: ShadowLio
	var rims := Rims.new()

	func _init() -> void:
		z_index = -4
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		material = m
		add_child(rims)

	func _process(_dt: float) -> void:
		rims.it = it
		rims.queue_redraw()
		queue_redraw()

	static func at(him: Vector2, way: Vector2, along: float, half: float) -> Vector2:
		return him + (way * along + way.orthogonal() * half) * LIES

	func _lies(shape: Array, tone: Color) -> void:
		## On the floor, and on nothing else.
		for part in Geometry2D.intersect_polygons(PackedVector2Array(shape), floor_):
			draw_colored_polygon(part, tone)

	func _draw() -> void:
		if it == null or not it.casts():
			return
		var him := it.global_position.round()
		for i in 6:
			if not it.lamps[i].lit():
				continue
			var w := Bargain.way_to(LAMPS[i], him)
			if i in it.raised:
				_lies([at(him, w, FROM, HALF + OPENS * FROM), at(him, w, LONG, HALF + OPENS * LONG), at(him, w, LONG, -HALF - OPENS * LONG), at(him, w, FROM, -HALF - OPENS * FROM)], DEEP)
			else:
				_lies([at(him, w, 0, 6), at(him, w, 30, 9), at(him, w, 47, 5), at(him, w, 47, -5), at(him, w, 30, -9), at(him, w, 0, -6)], FAINT)


class Rims extends Node2D:
	## The edges of the long ones. They run out from him; once Lio stands between them they are whole.
	const LONG := 560.0                                # px over the ground
	var it: ShadowLio

	func _init() -> void:
		z_index = 1

	func _draw() -> void:
		if it == null or not it.casts():
			return
		var him := it.global_position.round()
		for i in it.raised:
			var w := Bargain.way_to(LAMPS[i], him)
			var inside: bool = it.lio_in == i
			var run := Game.now() / 60 % 14
			for side: float in [-1.0, 1.0]:
				var s := FROM + (0.0 if inside else run - 14.0)
				while s < LONG:
					var a := maxf(FROM, s)
					var b := s + (14.0 if inside else 8.0)
					var p := Shades.at(him, w, a, side * (HALF + OPENS * a))
					var q := Shades.at(him, w, b, side * (HALF + OPENS * b))
					if p.y < GROUND - 1.0 or not Stage.SEEN.has_point(p):
						break
					if b > a and q.y >= GROUND - 1.0:
						draw_line(p.round(), q.round(), COLOURS[i], 2.0 if inside else 1.0)
					s += 14.0


# ---- the Book

class Book extends Sprite2D:
	## It comes down out of the dark, and turns its own pages. It hovers beside him, not behind him; and to make him strong it comes to his side, and writes, and its pages turn black.
	const AT := Vector2(120, 87)
	const COMES := 1000                                # ms
	const ASIDE := 50.0
	const NEAR := 46.0                                 # px: so far from him it writes
	const BEHIND := 46.0                               # px: it hovers, so whoever passes behind it goes before it
	const PACE := [96.0, 420.0]                        # px a second: aside; to him, and back
	const PAGE := Vector2i(6, 6)                       # drawings: of what it writes for him
	var came := -1
	var flips_from := -100000
	var beside := 0.0
	var at := AT                                       # its place on the floor
	var goal := AT
	var page := -1                                     # 0 to 3 it writes, 4 it is black, 5 all the ink runs off it; else it does as it likes
	var page_at := 0
	var page_ms := 500

	func _init() -> void:
		centered = false
		_takes("npc/cleansed/the-book.png", Vector2i(18, 2))
		_stands(0.0)
		visible = false

	func _takes(sheet: String, drawings: Vector2i) -> void:
		var t := Game.tex(sheet)
		if texture == t:
			return
		frame = 0
		texture = t
		hframes = drawings.x
		vframes = drawings.y

	func _stands(up: float) -> void:
		position = at - Vector2(0, BEHIND)
		offset = Vector2(-36, BEHIND - 72.0 - up)

	func writes(n: int, ms := 500) -> void:
		page = n
		page_ms = ms
		page_at = Game.now()

	func blanks() -> void:
		if page >= 0 and page < 5:
			writes(5)

	func comes() -> void:
		came = Game.now()
		flips_from = came
		visible = true

	func flips() -> void:
		flips_from = Game.now() - 6 * 125

	func _process(dt: float) -> void:
		if came < 0:
			return
		var ms := Game.now() - came
		var k := clampf(float(ms) / COMES, 0.0, 1.0)
		at = at.move_toward(goal, float(PACE[int(not is_equal_approx(at.y, goal.y))]) * dt)
		_stands(roundf(110.0 * (1.0 - k) * (1.0 - k)) + roundf(1.5 * sin(ms * 0.0026)))
		var on := Game.now() - page_at
		if page == 5 and on >= page_ms + 250:          # and it begins again
			page = -1
			flips_from = Game.now() - 9 * 125
		if page >= 0:
			_takes(SHEET % "writes", PAGE)
			frame = page * PAGE.x + (on / STEP % PAGE.x if page == 4 else mini(PAGE.x - 1, on * PAGE.x / page_ms))
			return
		_takes("npc/cleansed/the-book.png", Vector2i(18, 2))
		var f := (Game.now() - flips_from) / 125
		frame = 18 + f if f < 18 else ms / 167 % 16


class Bird extends Sprite2D:
	## It has nobody left to write with. It shuts, hangs there for a moment, and flutters off into the dark.
	const HANGS := 900                                 # ms
	const FLIES := 1500
	var born := Game.now()
	var from := Vector2.ZERO

	static func flees(parent: Node, at: Vector2) -> Bird:
		var b := Bird.new()
		Bargain.dress(b, "bird", Vector2i(72, 80), Vector2i(36, 72))
		b.from = at
		b.position = at
		b.z_index = 8
		parent.add_child(b)
		return b

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < HANGS:
			frame = mini(1, ms / 100)
			position = from + Vector2(0, roundf(2.0 * sin(ms * 0.02)) if ms > 500 else 0.0)
			return
		var k := float(ms - HANGS) / FLIES
		if k >= 1.0:
			queue_free()
			return
		frame = 2 + ms / 75 % 4
		position = (from + Vector2(-34.0 * sin(k * 9.0) * (1.0 - 0.4 * k) + 60.0 * k, -110.0 * k * k - 8.0 * absf(sin(k * 20.0)))).round()


# ---- ink

class Ink extends Node2D:
	## So far, and so broad, runs what the Book has written: four strokes, each longer and broader than the last. First it is red. Then it lies there, black; and so does a stroke with his sword, or where one of them has run.
	const LONG := [120.0, 205.0, 320.0, 480.0]         # px, over the ground
	const WIDE := [38.0, 56.0, 76.0, 98.0]             # to either side, at its end;
	const NARROW := 26.0                               # and where it leaves him
	const STAYS := [460, 300]                          # ms: all of it, a stroke
	const DRIES := 400
	var way := Vector2.DOWN                            # over the ground
	var long := 120.0
	var broad := 38.0
	var progress := 0.0
	var landed_at := -1
	var wet := false                                   # it is ink, and no longer a warning,
	var brush := false                                 # with his sword

	func _init() -> void:
		z_index = -1
		visible = false
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/ink.gdshader")

	static func half_at(along: float, long_: float, wide: float) -> float:
		## Half as wide as it is there: broader all the way, and round at its end.
		var end := minf(26.0, long_ * 0.3)
		var past := maxf(0.0, (along - long_ + end) / end)
		return lerpf(NARROW, wide, along / long_) * sqrt(maxf(0.0, 1.0 - past * past))

	static func runs(parent: Node, at: Vector2, way_: Vector2, long_: float, broad_: float, brush_ := true, ends := false) -> void:
		## And there it runs.
		var i := Ink.new()
		i.mark(at, way_, long_, broad_)
		i.wet = true
		i.brush = brush_
		i.landed_at = Game.now()
		i.add_to_group("inks")
		parent.add_child(i)
		if ends:
			var end := End.new()
			end.way = i.way
			i.add_child(end)

	func mark(at: Vector2, way_: Vector2, long_: float, broad_: float) -> void:
		position = at.round()
		way = way_.normalized()
		long = long_
		broad = broad_
		landed_at = -1
		visible = true

	func land() -> void:
		landed_at = Game.now()
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, NARROW)

	func holds(p: Vector2) -> bool:
		var q := (p - position) / LIES
		var along := q.dot(way)
		return p.y >= GROUND and along >= 0.0 and along <= long and absf(q.cross(way)) <= half_at(along, long, broad)

	func _process(_dt: float) -> void:
		var ms := Game.now() - landed_at
		var stays := int(STAYS[int(brush)])
		if landed_at >= 0 and wet and ms >= stays + DRIES:
			queue_free()
		if landed_at >= 0 and not wet and ms >= Boss.Marker.WHITE_MS:
			visible = false
		if not visible:
			return
		var m: ShaderMaterial = material
		m.set_shader_parameter("line", way * long)
		m.set_shader_parameter("broad", broad)
		m.set_shader_parameter("top", GROUND - position.y)
		m.set_shader_parameter("odd", float(posmod(roundi(position.x + position.y), 2)))
		m.set_shader_parameter("kind", 0 if not wet else 2 if brush else 1)
		m.set_shader_parameter("fill", minf(1.0, ceilf(ms / 28.0 + 0.5) / 4.0) if wet else 1.0 if landed_at >= 0 else ceilf(progress * 5.0) / 5.0)
		m.set_shader_parameter("dried", floorf(clampf(float(ms - stays) / DRIES, 0.0, 1.0) * 5.0) / 5.0 if wet else 0.0)
		m.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, Vector2.ZERO)
		var to := way * long
		var n := way.orthogonal() * (broad + 2.0)
		for p: Vector2 in [n, -n, to + n, to - n]:
			r = r.expand((p * LIES).round())
		draw_rect(r.grow(2), Color.WHITE)


class End extends Node2D:
	## Two words lie in the last one, and whichever way it runs, one can read them: along it, or one below the other.
	const WORDS := [0, 1, 2, -1, 2, 3, 4]              # T, H, E, N, D
	const FLAT_ENOUGH := 0.8                           # (it runs to the side)
	const COMES := 22                                  # ms
	var way := Vector2.DOWN
	var born := Game.now()

	static func place(way_: Vector2, k: int) -> Vector2:
		## Of the letter with this number.
		if absf(way_.x) > FLAT_ENOUGH:
			return way_ * (60.0 + 34.0 * (6 - k if way_.x < 0.0 else k)) * LIES
		return way_ * (138.0 if (way_.y < 0.0) == (k < 3) else 98.0) * LIES + Vector2((k % 4 - 1) * 23, 0)

	func _process(_dt: float) -> void:
		queue_redraw()
		if Game.now() - born > int(Ink.STAYS[0]) + 200:
			queue_free()

	func _draw() -> void:
		var sheet := Game.tex(SHEET % "end")
		for k in WORDS.size():
			var which := int(WORDS[k])
			var ms := Game.now() - born - k * COMES
			if which < 0 or ms < 0:
				continue
			var row := 0 if ms < 50 else 1 if ms < 170 else 2 if ms < int(Ink.STAYS[0]) else 3
			draw_texture_rect_region(sheet, Rect2(place(way, k).round() - Vector2(11, 11), Vector2(22, 22)), Rect2(which * 22, row * 22, 22, 22))


class Swipe extends Node2D:
	## The way of his sword: a stroke of the same ink, in a bow before him; there from his right to his left, and then back (swipe.gdshader).
	const STAYS := 300                                 # ms
	const DRIES := 340
	var r := 100.0
	var born := Game.now()

	static func cuts(parent: Node, at: Vector2, way: Vector2, r_: float, wide: float, back: bool) -> void:
		var s := Swipe.new()
		s.r = r_
		s.position = at.round()
		s.z_index = -1
		s.material = ShaderMaterial.new()
		s.material.shader = preload("res://shaders/swipe.gdshader")
		for k: Array in [["way", way], ["r", r_], ["wide", wide], ["back", back], ["top", GROUND - s.position.y]]:
			s.material.set_shader_parameter(k[0], k[1])
		s.add_to_group("inks")
		parent.add_child(s)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms >= STAYS + DRIES:
			queue_free()
		material.set_shader_parameter("fill", minf(1.0, ceilf(ms / 25.0 + 0.5) / 5.0))
		material.set_shader_parameter("dried", floorf(clampf(float(ms - STAYS) / DRIES, 0.0, 1.0) * 5.0) / 5.0)

	func _draw() -> void:
		draw_rect(Rect2(-r, -r * FLAT, 2.0 * r, 2.0 * r * FLAT).grow(2), Color.WHITE)


class Rain extends Node2D:
	## Ink that comes down in many places at once, or bursts up in them; each of them is red before that.
	const DROP := Rect2(-22, -30, 44, 40)
	const SEEN_FOR := 300                              # ms: so long one sees it fall
	var it: ShadowLio
	var where: Callable                                # so many places, asked for when it begins
	var born := 0
	var takes := 800
	var r := 40.0
	var move := "rain"
	var falls := true
	var reds := Rampart.Reds.new()
	var asked := false
	var done_at := -1

	static func comes(it_: ShadowLio, where_: Callable, late: int, takes_: int, r_: float, move_ := "rain", falls_ := true) -> void:
		var a := Rain.new()
		a.it = it_
		a.where = where_
		a.born = Game.now() + late
		a.takes = takes_
		a.r = r_
		a.move = move_
		a.falls = falls_
		a.z_index = 12
		a.reds.top = GROUND
		a.reds.lies([], r_)
		a.add_to_group("rains")
		it_.get_parent().add_child(a.reds)
		a.tree_exiting.connect(a.reds.queue_free)
		it_.get_parent().add_child(a)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		if done_at >= 0:
			if Game.now() - done_at > 80:
				queue_free()
			return
		if not asked:
			asked = true
			reds.lies(where.call().filter(func(p: Vector2) -> bool: return Rect2(Stage.LEFT - 12, TOP + r * FLAT - 4.0, Stage.BROAD + 24, 316 - TOP - r * FLAT).has_point(p)), r)
		if reds.at.is_empty():
			queue_free()
			return
		reds.fill = float(ms) / takes
		queue_redraw()
		if ms < takes:
			return
		done_at = Game.now()
		reds.land()
		Game.shake(3 if falls else 4, 200)
		for p in reds.at:
			Unwritten.splat(get_parent(), p, int(r > 60.0))
			if randf() < 0.4:
				Blot.falls(get_parent(), p, 900)
		var hero := Lesson.hero_of(self)
		if hero and reds.holds(hero.global_position):
			it.hurts(hero, move, reds.nearest(hero.global_position))

	func _draw() -> void:
		var left := born + takes - Game.now()
		if falls and done_at < 0 and left <= SEEN_FOR:
			for p in reds.at:
				draw_texture_rect_region(Game.tex(Unwritten.SHEET % "drop"), Rect2(p + DROP.position - Vector2(0, roundf(left * 0.95)), DROP.size), Rect2(Vector2(Game.now() / 60 % 3 * DROP.size.x, 0), DROP.size))


# ---- black fire

class Sea extends Node2D:
	## It runs over all there is, and it eats light: where he himself keeps that out, in the long shadows of those who hold, it finds none.
	const RUNS := 1.5                                  # px a ms, over the ground: so fast it comes from him
	const BURNS := 340                                 # ms: so long it burns in one place
	const STEPS := 5
	const EACH := 78.0                                 # px over the ground: with each step so much more is red
	const FOOT := 344.0                                # y: the floor goes on below the edge of the field
	const ROWS := 17
	const ROW := 14.0                                  # px: from one row of flames to the next
	const WIDE := [9.0, 7.0, 10.0, 6.0]                # px: half as wide is each of the four tongues,
	const NEXT := [17.0, 14.0, 18.0, 13.0]             # and so far on stands the next
	var it: ShadowLio
	var him := Vector2.ZERO
	var ways: Array = []                               # over the ground: of the shadows
	var fill := 0.0
	var landed_at := -1
	var rows: Array = []                               # [y, its tongues]; one with each tick, for that takes a while

	static func rises(it_: ShadowLio, who: Array) -> Sea:
		var s := Sea.new()
		s.it = it_
		s.him = it_.global_position.round()
		for i: int in who:
			s.ways.append(Bargain.way_to(LAMPS[i], s.him))
		s.z_index = -2
		s.material = ShaderMaterial.new()
		s.material.shader = preload("res://shaders/sea.gdshader")
		s.add_to_group("seas")
		it_.get_parent().add_child(s)
		return s

	func spared(p: Vector2) -> bool:
		return ways.any(func(w: Vector2) -> bool: return Bargain.in_shade(him, w, p))

	func holds(p: Vector2) -> bool:
		return p.y >= GROUND and not spared(p)

	func burns(p: Vector2) -> bool:
		## Just now, there.
		var ms := Game.now() - landed_at - Lesson.far(him, p) / RUNS
		return landed_at >= 0 and ms >= 0.0 and ms <= BURNS and holds(p)

	func _row(r: int) -> void:
		var y := TOP + 14.0 + ROW * r
		var x := Stage.LEFT - 4.0 + r % 2 * 9
		var n := r * 3
		var those := []
		while x < Stage.RIGHT + 8.0:
			var kind: int = [0, 1, 2, 3, 0, 2, 1, 3][n % 8]
			var p := Vector2(x + randf_range(-2, 2), y + randf_range(-2.5, 2.5)).round()
			var side := Vector2(WIDE[kind], 0)
			var far := Lesson.far(him, p)
			if far > 17.0 and not (spared(p - side) or spared(p + side) or spared(p + Vector2(0, 3)) or spared(p - Vector2(0, 3))):
				those.append([p, int(far / RUNS + randf() * 30.0), kind, randi() % 6])
			x += float(NEXT[kind])
			n += 1
		rows.append([y, those])

	func lands() -> void:
		landed_at = Game.now()
		while rows.size() < ROWS:
			_row(rows.size())
		for r: Array in rows:
			if not r[1].is_empty():
				Flames.burn(get_parent(), r[0], r[1])

	func _physics_process(_dt: float) -> void:
		if landed_at < 0:
			if rows.size() < ROWS:
				_row(rows.size())
			return
		if Game.now() - landed_at > BURNS + 460:
			queue_free()
		var hero := Lesson.hero_of(self)
		if hero and burns(hero.global_position):
			it.hurts(hero, "fire", him)

	func _process(_dt: float) -> void:
		visible = landed_at < 0 or Game.now() - landed_at < Boss.Marker.WHITE_MS
		if not visible:
			return
		var all := PackedVector2Array(ways)
		all.resize(3)
		var k := STEPS if landed_at >= 0 else clampi(ceili(fill * STEPS), 1, STEPS)
		material.set_shader_parameter("him", him)
		material.set_shader_parameter("ways", all)
		material.set_shader_parameter("n", ways.size())
		material.set_shader_parameter("red", 10000.0 if k == STEPS else EACH * k)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)

	func _draw() -> void:
		draw_rect(Rect2(Stage.LEFT, GROUND, Stage.BROAD, FOOT - GROUND), Color.WHITE)


class Flames extends Node2D:
	## One row of it, tongue beside tongue: it runs up, it stands, it sinks away. Right before Lio it stays low, or one couldn't see him.
	const CELL := Vector2(40, 68)
	const FOOT := Vector2(20, 60)
	const TONGUE := 75                                 # ms: a drawing
	var those: Array = []                              # [where, how much later, which of the four, and which of its drawings first]
	var born := Game.now()
	var seen := -1

	static func burn(parent: Node, y: float, those_: Array) -> void:
		var f := Flames.new()
		f.those = those_
		f.position = Vector2(0, y)
		f.add_to_group("flames")
		parent.add_child(f)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > Sea.BURNS + 420:
			queue_free()
		if ms / 33 != seen:
			seen = ms / 33
			queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		var hero := Lesson.hero_of(self)
		var him := hero.global_position if hero else Vector2(0, 10000)
		var sheet := Game.tex(SHEET % "blaze")
		for f: Array in those:
			var on: int = ms - int(f[1])
			if on < 0 or on >= Sea.BURNS + 60:
				continue
			var p: Vector2 = f[0]
			var low := p.y > him.y and p.y - him.y < 50.0 and absf(p.x - him.x) < 24.0
			var row := 0 if on < 60 or low else 1 if on < Sea.BURNS - 40 else 2
			draw_texture_rect_region(sheet, Rect2(p - position - FOOT, CELL), Rect2(Vector2(int(f[2]) * 6 + (int(f[3]) + on / TONGUE) % 6, row) * CELL, CELL))


# ---- those who are nothing but ink

class Wet extends Node2D:
	## The ink that lies in somebody's steps (wet.gdshader).
	const MOST := 64
	var at: Array = []
	var r := 17.0                                      # px over the ground

	func _init() -> void:
		z_index = -1
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/wet.gdshader")

	func holds(p: Vector2) -> bool:
		return at.any(func(q: Vector2) -> bool: return Lesson.far(p, q) <= r)

	func _process(_dt: float) -> void:
		visible = not at.is_empty()
		if not visible:
			return
		var two := PackedVector4Array()
		two.resize(MOST / 2)
		for i in mini(MOST, at.size()):
			var v := two[i / 2]
			var p: Vector2 = at[i].round()
			two[i / 2] = Vector4(p.x, p.y, v.z, v.w) if i % 2 == 0 else Vector4(v.x, v.y, p.x, p.y)
		material.set_shader_parameter("spots", two)
		material.set_shader_parameter("n", mini(MOST, at.size()))
		material.set_shader_parameter("r", r)
		material.set_shader_parameter("top", GROUND)
		queue_redraw()

	func _draw() -> void:
		if at.is_empty():
			return
		var box := Rect2(at[0], Vector2.ZERO)
		for p: Vector2 in at:
			box = box.expand(p)
		draw_rect(box.grow_individual(r + 2.0, r * FLAT + 2.0, r + 2.0, r * FLAT + 2.0), Color.WHITE)


class Double extends Actor:
	## Lio's own shadow. It gets up where he stands, and runs after him, in his own steps; what lies before it is red, and behind it the ink is still wet. One blow, and it is only a spot on the floor. But it gets up again.
	const STEPS := 17.0                                # px to either side
	const WETS := 520                                  # ms: so long the ink lies there after it;
	const GETS_UP := 440                               # so long it takes to get up,
	const AGAIN := 1300                                # and so much later it does so once more
	const HEELS := 200                                 # ms: what lies closer to Lio than that is not red: he sees where it goes
	const GOES := 260
	var it: ShadowLio
	var late := 740                                    # ms: so far it is behind him
	var starts := 0
	var born := -1
	var leaves := -1
	var reds := Rampart.Reds.new()
	var wet := Wet.new()
	var key := Vector4.INF

	static func follows(it_: ShadowLio, late_: int, wait: int) -> void:
		var d := Double.new()
		d.it = it_
		d.late = late_
		d.starts = Game.now() + wait
		d.position = Vector2(-9999, -9999)
		d.add_to_group("doubles")
		for n: Node2D in [d.reds, d.wet]:
			it_.get_parent().add_child(n)
			d.tree_exiting.connect(n.queue_free)
		d.reds.top = GROUND
		d.reds.lies([], STEPS)
		it_.get_parent().add_child(d)

	func _ready() -> void:
		make_sprite(Lesson.hero_of(self).sprite.texture, Hero.CELL, Hero.ANCHOR, Vector2i.ZERO)
		var ink := ShaderMaterial.new()
		ink.shader = preload("res://shaders/inky.gdshader")
		ink.set_shader_parameter("cell", Vector2(Hero.CELL))
		sprite.material = ink
		collision_layer = 0
		collision_mask = 0
		box = Vector2(-20, -20)                        # (a shadow holds nobody up)
		high = 16.0
		visible = false

	func up() -> bool:
		return born >= 0 and Game.now() - born >= GETS_UP and leaves < 0

	func take_hit(_dmg: int, _at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not up():
			return
		Flake.rises(get_parent(), position, 5, 8.0, 34.0)
		for i in 3:
			Blot.falls(get_parent(), position + Vector2(randf_range(-12, 12), randf_range(-6, 6)), 700)
		born = -1
		starts = Game.now() + AGAIN
		_clears()

	func goes() -> void:
		if leaves >= 0:
			return
		leaves = Game.now()
		reds.lies([], STEPS)
		remove_from_group("foe")
		if born < 0:
			queue_free()

	func _clears() -> void:
		visible = false
		key = Vector4.INF
		reds.lies([], STEPS)
		wet.at = []
		remove_from_group("foe")

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if leaves >= 0:
			wet.at = [position]
			if t - leaves >= GOES:
				queue_free()
			_stands(1.0 - float(t - leaves) / GOES)
			return
		if it.trail.is_empty() or born < 0 and t < starts:
			return
		if born < 0:
			born = t
			visible = true
		var from := maxi(born, t - late)
		var was: Array = it.then_at(from)
		position = was[1]
		sprite.frame = was[2]
		var before := it.path(from, t - HEELS)
		var last: Vector2 = position if before.is_empty() else before[-1]
		var key_ := Vector4(position.x, position.y, last.x, last.y).snappedf(2.0)
		if key_ != key:
			key = key_
			reds.lies([position] + before, STEPS)
		reds.fill = 1.0
		wet.at = [position]
		_stands(float(t - born) / GETS_UP)
		if not up():
			return
		if not is_in_group("foe"):
			add_to_group("foe")
		wet.at = it.path(maxi(born, from - WETS), from) + [position]
		var hero := Lesson.hero_of(self)
		if hero and wet.holds(hero.global_position):
			it.hurts(hero, "double", position)

	func _stands(k: float) -> void:
		## So much of him has come out of the floor.
		var under := roundf((1.0 - clampf(ceilf(k * 6.0) / 6.0, 0.0, 1.0)) * 40.0)
		sprite.position.y = under
		sprite.material.set_shader_parameter("cut", 100000.0 if under <= 0.0 else 3.0 - under)


class Twin extends Actor:
	## One of his six shadows. It runs along the floor to its place, and lies there; it gets up, with his sword, and runs right through where Lio stands. It falls to one blow.
	const CELL := Vector2i(140, 126)
	const FOOT := Vector2i(70, 100)
	const SLIDES := 360                                # ms: along the floor
	const RISES := 415
	const BRAKES := 330
	const PAST := 90.0                                 # px over the ground: so far beyond Lio it runs
	var it: ShadowLio
	var at := Vector2.ZERO                             # its place
	var from := Vector2.ZERO
	var does := "slides"
	var since := Game.now()
	var way := Vector2.DOWN                            # over the ground
	var reach := 0.0                                   # px
	var inked := false

	static func tears_loose(it_: ShadowLio, at_: Vector2, from_: Vector2) -> Twin:
		var o := Twin.new()
		o.it = it_
		o.at = at_
		o.from = from_
		o.position = at_
		o.add_to_group("twins")
		it_.get_parent().add_child(o)
		return o

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "twin"), CELL, FOOT, Vector2i(27, 7))
		collision_layer = 0
		collision_mask = 0
		box = Vector2(-20, -20)                        # (a shadow holds nobody up)
		high = 30.0
		dir = 2
		_drawn()

	func turns(next: String) -> void:
		does = next
		since = Game.now()

	func up() -> bool:
		return does == "stands" and Game.now() - since > 170 and not dead

	func aims_at(p: Vector2) -> void:
		way = Bargain.way_to(at, p)
		reach = roundf(minf(it.reaches(at, way), Lesson.far(at, p) + PAST))
		dir = Actor.dir8(way)

	func take_hit(_dmg: int, _at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not up():
			return
		it.loses(ShadowLio.PART, position)
		falls_apart(9)

	func falls_apart(many: int) -> void:
		dead = true
		remove_from_group("foe")
		Flake.rises(get_parent(), position, many, 12.0, 60.0)
		for i in 4:
			Blot.falls(get_parent(), position + Vector2(randf_range(-20, 20), randf_range(-10, 10)), 900)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		if does == "slides" and ms >= SLIDES:
			turns("lies")
		elif does == "brakes" and ms >= BRAKES:
			queue_free()
		if up() != is_in_group("foe"):
			if up():
				add_to_group("foe")
			else:
				remove_from_group("foe")
		_drawn()

	func _drawn() -> void:
		var ms := Game.now() - since
		var f := 0
		match does:
			"stands":
				f = [1, 2, 3, 4, 4][ms / STEP] if ms < RISES else 5
			"runs":
				f = 6
			"brakes":
				f = 7 if ms < 110 else [3, 2, 1, 0][mini(3, (ms - 110) / 55)]
		sprite.visible = does != "slides"
		shadow.visible = f > 2
		z_index = -1 if does in ["slides", "lies"] else 0
		set_frame(dir, f)
		queue_redraw()

	func _draw() -> void:
		if does != "slides":
			return
		var ms := Game.now() - since
		for i in 4:                                    # a spot, and what it leaves
			var k := clampf(float(ms) / SLIDES - i * 0.07, 0.0, 1.0)
			draw_texture_rect_region(Game.tex(SHEET % "blot"), Rect2((from.lerp(at, k * k * (3.0 - 2.0 * k)) - position - Vector2(14, 8)).round(), Vector2(28, 16)), Rect2((i + ms / 60) % 4 * 28, 0, 28, 16))


class Lanes extends Node2D:
	## The ways of all who run at once, as one red area (lanes.gdshader).
	const BROAD := 27.0                                # px to either side
	const MORE := 14.0                                 # and so far beyond where one of them stops
	var ways: Array = []                               # [from where, which way over the ground, how far]
	var progress := 0.0
	var landed_at := -1

	func _init() -> void:
		z_index = -1
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/lanes.gdshader")

	func lies(ways_: Array) -> void:
		ways = ways_
		landed_at = -1

	func land() -> void:
		landed_at = Game.now()
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, BROAD)

	static func on(way: Array, p: Vector2, most := INF) -> bool:
		var q: Vector2 = (p - way[0]) / LIES
		var along := q.dot(way[1])
		return p.y >= GROUND and along >= 0.0 and along <= minf(way[2], most) and absf(q.cross(way[1])) <= BROAD

	func holds(p: Vector2) -> bool:
		return ways.any(func(w: Array) -> bool: return on(w, p))

	func _process(_dt: float) -> void:
		visible = not ways.is_empty() and (landed_at < 0 or Game.now() - landed_at < Boss.Marker.WHITE_MS)
		if not visible:
			return
		var all := PackedVector4Array()
		var far := PackedFloat32Array()
		for w: Array in ways:
			all.append(Vector4(w[0].x, w[0].y, w[1].x, w[1].y))
			far.append(w[2])
		all.resize(6)
		far.resize(6)
		material.set_shader_parameter("ways", all)
		material.set_shader_parameter("reach", far)
		material.set_shader_parameter("n", ways.size())
		material.set_shader_parameter("broad", BROAD)
		material.set_shader_parameter("top", GROUND)
		material.set_shader_parameter("fill", 1.0 if landed_at >= 0 else ceilf(progress * 4.0) / 4.0)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		if ways.is_empty():
			return
		var box := Rect2(ways[0][0], Vector2.ZERO)
		for w: Array in ways:
			box = box.expand(w[0]).expand(w[0] + w[1] * w[2] * LIES)
		draw_rect(box.grow(BROAD + 2.0), Color.WHITE)


class Volley extends Node2D:
	## Those who run at once.
	const FLIES := 300                                 # ms
	const AHEAD := 34.0                                # px: so far before it its sword is
	var it: ShadowLio
	var those: Array = []
	var born := 0
	var takes := 600                                   # ms: it is red before that,
	var follows := 0.35                                # and up to here it goes after Lio
	var lanes := Lanes.new()
	var to := Vector2.INF
	var stands := false
	var ran_at := -1

	static func of(it_: ShadowLio, those_: Array, late: int, takes_: int, follows_ := 0.35) -> void:
		var v := Volley.new()
		v.it = it_
		v.those = those_
		v.born = Game.now() + late
		v.takes = takes_
		v.follows = follows_
		v.add_to_group("volleys")
		v.add_child(v.lanes)
		it_.get_parent().add_child(v)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		var hero := Lesson.hero_of(self)
		those = those.filter(func(o: Variant) -> bool: return is_instance_valid(o) and not o.dead)
		if those.is_empty() or hero == null:
			queue_free()
			return
		if not stands:
			stands = true
			for o in those:
				o.turns("stands")
		if ran_at < 0:
			var k := float(ms) / takes
			if k < follows and to.distance_to(hero.global_position) > 1.0 or not to.is_finite():
				to = hero.global_position.round()
				for o in those:
					o.aims_at(to)
			lanes.lies(those.map(func(o: Twin) -> Array: return [o.at, o.way, o.reach + Lanes.MORE]))
			lanes.progress = k
			if ms < takes:
				return
			ran_at = Game.now()
			lanes.land()
			Game.shake(3, 220)
			for o in those:
				o.turns("runs")
				if not those.any(func(q: Twin) -> bool: return q.inked and absf(q.way.cross(o.way)) < 0.05):         # (two who come from both ends of one line leave one)
					o.inked = true
					Ink.runs(get_parent(), o.at, o.way, o.reach + Lanes.MORE, Lanes.BROAD)
		var run := float(Game.now() - ran_at) / FLIES
		var q := 1.0 - pow(1.0 - minf(1.0, run), 1.8)
		for o in those:
			o.position = (o.at + o.way * LIES * o.reach * q).round()
			if run < 1.1 and Lanes.on([o.at, o.way, o.reach + Lanes.MORE], hero.global_position, o.reach * q + AHEAD):
				it.hurts(hero, "twin", hero.global_position - o.way * LIES * 9.0)
		if run >= 1.1:
			for o in those:
				o.turns("brakes")
			queue_free()


# ---- how he is seen

class Lines extends Node2D:
	## What it writes goes round him, once more with each stroke; and when he strikes, all of it runs up his sword.
	const STEPS := 16                                  # drawings
	var level := -1
	var pulled := -1                                   # ms
	var behind := Bargain.picture("lines", Vector2i(64, 124), Vector2i(32, 114))
	var before := Bargain.picture("lines", Vector2i(64, 124), Vector2i(32, 114))

	static func round_(him: Node2D) -> Lines:
		var l := Lines.new()
		l.visible = false
		l.behind.visible = false
		l.add_child(l.before)
		him.add_child(l.behind)
		him.move_child(l.behind, 0)
		him.add_child(l)
		return l

	func goes_round(n: int) -> void:
		level = n
		pulled = -1

	func pulls() -> void:
		pulled = Game.now()

	func stops() -> void:
		level = -1

	func _process(_dt: float) -> void:
		if pulled >= 0 and Game.now() - pulled >= 2 * STEP:
			stops()
		visible = level >= 0
		behind.visible = visible
		if visible:
			var i := Game.now() / STEP % STEPS if pulled < 0 else STEPS + mini(1, (Game.now() - pulled) / STEP)
			behind.frame = level * 2 * behind.hframes + i
			before.frame = (level * 2 + 1) * before.hframes + i


class Cracks extends Node2D:
	## Where one of them has struck him it stays open, and it glows in that one's light (the places: art/handdrawn/shadow-lio-marks.json).
	const FRESH := 170                                 # ms
	var it: ShadowLio
	var since := [-1, -1, -1, -1, -1, -1]

	func opens(who: int) -> void:
		since[who] = Game.now()

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var sheet := Game.tex(SHEET % "crack")
		for i in 6:
			if int(since[i]) < 0:
				continue
			var at := it.mark_of(i)
			if at.is_finite():
				var ms := Game.now() - int(since[i])
				draw_texture_rect_region(sheet, Rect2((at - Vector2(6, 6)).round(), Vector2(13, 13)), Rect2(13 * (0 if ms < FRESH else 1 + (ms / 230 + i) % 2), 13 * i, 13, 13))


class Whirl extends Sprite2D:
	## He has swung the lantern once round himself.
	const CELL := Vector2i(288, 184)
	const MIDDLE := Vector2i(144, 92)
	var born := Game.now()

	static func round_(parent: Node, at: Vector2) -> void:
		var w := Whirl.new()
		Bargain.dress(w, "whirl", CELL, MIDDLE)
		w.position = at.round()
		w.z_index = -2
		Bargain.over_the_floor(w, CELL, MIDDLE)
		parent.add_child(w)

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / 66
		if f >= hframes:
			queue_free()
		frame = mini(f, hframes - 1)


class Blot extends Sprite2D:
	## A spot of ink. It stays for a while.
	var born := Game.now()
	var long := 2600

	static func falls(parent: Node, at: Vector2, long_ := 2600) -> void:
		var b := Blot.new()
		Bargain.dress(b, "blot", Vector2i(28, 16), Vector2i(14, 8))
		b.position = at.round()
		b.frame = randi() % 4
		b.long = long_ + randi() % 500
		b.z_index = -6
		b.add_to_group("blots")
		parent.add_child(b)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > long - 500:
			visible = ms / 83 % 2 == 0
		if ms > long:
			queue_free()


class Flake extends Sprite2D:
	## Dried ink. It falls upwards, as his always does.
	var from := Vector2.ZERO
	var kind := 0
	var born := Game.now()
	var long := 900
	var sway := 0.0

	static func rises(parent: Node, at: Vector2, many: int, wide := 14.0, high := 60.0) -> void:
		for i in many:
			var f := Flake.new()
			Bargain.dress(f, "flake", Vector2i(9, 9), Vector2i(4, 4))
			f.kind = randi() % 2
			f.from = at + Vector2(randf_range(-wide, wide), -randf() * high)
			f.long = randi_range(620, 1200)
			f.sway = randf() * TAU
			f.position = f.from
			f.z_index = 11
			parent.add_child(f)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > long:
			queue_free()
		var k := float(ms) / long
		position = (from + Vector2(6.0 * sin(sway + ms * 0.006), -58.0 * k * k - 8.0 * k)).round()
		frame = kind * 4 + ms / 90 % 4


class Stream extends Sprite2D:
	## The ink runs off its pages.
	const LONG := 1250                                 # ms
	var born := Game.now()

	static func runs(parent: Node, at: Vector2) -> void:
		var s := Stream.new()
		Bargain.dress(s, "stream", Vector2i(24, 84), Vector2i(12, 78))
		s.position = at.round()
		s.z_index = 2
		parent.add_child(s)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > LONG:
			queue_free()
		var h := int(84 * clampf(ms / 200.0, 0.0, 1.0))                      # it gets there first; and it runs out from above
		var cut := int(78 * clampf((ms - LONG + 260) / 260.0, 0.0, 1.0))
		region_enabled = true
		region_rect = Rect2(24 * (ms / 83 % 4), cut, 24, maxi(1, h - cut))
		hframes = 1
		offset = Vector2(-12, -78 + cut)


class Name extends Sprite2D:
	## It has read of him for a long time: his name, in red paint, and one letter is upside down.
	const LONG := 1200                                 # ms
	var born := Game.now()

	static func writes(parent: Node, at: Vector2) -> void:
		var n := Name.new()
		Bargain.dress(n, "name", Vector2i(52, 26), Vector2i.ZERO)
		n.position = at.round()
		n.z_index = 9
		parent.add_child(n)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > LONG:
			queue_free()
		frame = mini(3, ms / 110)
