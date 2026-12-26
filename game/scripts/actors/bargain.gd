class_name Bargain
extends RefCounted
## What the fight with Shadow Lio is made of (shadow_lio.gd; the pictures: art/src/handdrawn/shadowlio/things.py). Six armies hold a ring of light, and in the middle of it stands Lio as he would be if he had said yes.
## Place: the round place, and the dome behind it. Lamp: one of the six; Mate: who has come with it. Shades: whoever stands in the light of six lamps throws six shadows. Book: it makes an offer.
## Offer: a button as wide as the floor, and a small one; Stroke: where the next letter of a name will be; Closing: what is signed holds. Ink: all that he throws at Lio, and a stroke of it; End: the two words
## that lie there then. Number, Lines: how strong that makes one. Cracks: what is left of each who has come up behind him. Flame, Whirl, Blot, Bit, Flake, Stream, Name, No, Vision, Bird.

const SHEET := "enemies/shadow-lio-%s.png"
const PICTURES := ["plaza", "dome", "bird", "button", "tile", "paint", "crackle", "chunk", "number", "writes", "lines", "end", "flame", "whirl", "stream", "blot", "crack", "flake", "name", "vision"]
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const MID := Vector2(120, 190)
const TOP := 88.0                                      # from here on up nobody goes
const WHO := ["kara", "thorga", "coralie", "bramble", "wren", "ithiel"]
const LAMPS := [Vector2(20, 190), Vector2(220, 190), Vector2(70, 112), Vector2(70, 268), Vector2(170, 268), Vector2(170, 112)]
const HOMES := [Vector2(17, 215), Vector2(223, 215), Vector2(51, 107), Vector2(49, 277), Vector2(191, 277), Vector2(189, 107)]
const OPPOSITE := [1, 0, 4, 5, 2, 3]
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


static func away(him: Vector2, lamp: Vector2) -> Vector2:
	## Over the ground: the way his shadow lies in this light.
	var to := (him - lamp) / Vector2(1, FLAT)
	return to.normalized() if to.length() > 0.5 else Vector2.DOWN


static func shades(him: Vector2, lamp: Vector2, p: Vector2, long := 1000.0) -> bool:
	## Is that in the shadow he throws in this light? Then he stands between the two.
	var way := away(him, lamp)
	var q := (p - him) / Vector2(1, FLAT)
	var along := q.dot(way)
	return along >= FROM and along <= long and absf(q.cross(way)) <= HALF + OPENS * along


static func apart(i: int, j: int) -> int:
	## So many places round the ring from one to the other.
	return absi(wrapi(ROUND.find(i) - ROUND.find(j), -3, 3))


class Place extends Node2D:
	## Those who stand behind the six have lamps, too. In the end the dome opens.
	const EACH := 230                                  # ms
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
		draw_texture_rect_region(Game.tex(SHEET % "plaza"), Rect2(0, 0, 240, 304), Rect2(240 * (maxi(0, seen) % 2), 0, 240, 304))
		if opens >= 0:
			draw_texture_rect_region(Game.tex(SHEET % "dome"), Rect2(0, 0, 240, 100), Rect2(0, 100 * (seen / 2 - 1), 240, 100))


# ---- the six

class Lamp extends Sprite2D:
	## One of the six lights. It burns high while he who brought it has his arm raised. With fire over it, it bends, and holds.
	var who := 0
	var lit_at := -1
	var glow: Sprite2D
	var high := false
	var bends_from := 0
	var bends_until := 0
	var out_from := 0                                  # somebody has signed: nobody is there for him
	var out_until := 0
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

	func bends(ms: int) -> void:
		bends_from = Game.now()
		bends_until = Game.now() + ms

	func bent() -> bool:
		return Game.now() >= bends_from and Game.now() < bends_until

	func lit() -> bool:
		return lit_at >= 0 and not (Game.now() >= out_from and Game.now() < out_until)

	func _process(_dt: float) -> void:
		var t := Game.now()
		frame = who * 4 + (0 if not lit() else 1 if bent() else 1 + (t / (84 if high else 150) + who) % 3)
		glow.visible = lit() and (not bent() or t / 83 % 2 == 0)
		if high and lit() and t >= next_spark:
			next_spark = t + 330
			Council.Spark.burst(get_parent(), position, 24.0, who, 1, 9.0)


class Mate extends Sprite2D:
	## Who has brought the lamp. One who has his arm raised comes when Lio strikes from the other side.
	const RUNS := 250                                  # ms: then he is there,
	const EACH := 66
	const BLOW := 4                                    # and in this drawing he strikes
	const BACK := 185.0                                # px a second, on his way home
	const BEHIND := 23.0                               # px, over the ground: so far behind his back
	var who := 0
	var it: ShadowLio
	var does := "stands"
	var since := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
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

	func comes() -> void:
		from = position
		to = (it.global_position - Bargain.away(it.global_position, LAMPS[who]) * Vector2(1, FLAT) * BEHIND).round()
		struck = false
		turns("comes")

	static func facing(way: Vector2) -> int:
		return (1 if way.x < 0.0 else 2) if absf(way.x) >= absf(way.y) else 3 if way.y < 0.0 else 0

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - since
		var looks := facing(it.global_position - position)
		offset.y = -46
		match does:
			"stands":
				frame = looks * 10 + (Game.now() + who * 130) / 140 % 10
			"raised":
				frame = (8 + looks) * 10 + 2
				offset.y = -46 - int(ms / 250 % 2 == 1)
			"holds":
				frame = (8 + looks) * 10 + 1
				offset.x = -32 + (Game.now() / 66 % 2 if it.lamps[who].bent() else 0)
			"comes":
				var k := minf(1.0, float(ms) / RUNS)
				position = from.lerp(to, k).round()
				frame = (4 + facing(to - from)) * 10 + ms / 50 % 8
				if ms / 60 != late:                    # so fast that he leaves light behind him
					late = ms / 60
					Council.Spark.burst(get_parent(), position, 14.0, who, 2, 8.0)
				if k >= 1.0:
					turns("strikes")
			"strikes":
				var i := 2 + ms / EACH
				frame = (8 + looks) * 10 + mini(7, i)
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
		if does != "holds":
			offset.x = -32


class Shades extends Node2D:
	## His shadows. Those in the light of the two who have their arms raised are long and dark, and their edge has the colour of that light.
	const DEEP := Color8(0x6E, 0x60, 0xA6)
	const FAINT := Color8(0xB2, 0xAA, 0xD4)
	const LONG := 300.0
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
		return him + (way * along + way.orthogonal() * half) * Vector2(1, FLAT)

	func _draw() -> void:
		if it == null or not it.casts():
			return
		var him := it.global_position.round()
		for i in 6:
			if not it.lamps[i].lit():
				continue
			var w := Bargain.away(him, LAMPS[i])
			if i in it.raised:
				draw_colored_polygon(PackedVector2Array([at(him, w, FROM, HALF + OPENS * FROM), at(him, w, LONG, HALF + OPENS * LONG), at(him, w, LONG, -HALF - OPENS * LONG), at(him, w, FROM, -HALF - OPENS * FROM)]), DEEP)
			else:
				draw_colored_polygon(PackedVector2Array([at(him, w, 0, 6), at(him, w, 30, 9), at(him, w, 47, 5), at(him, w, 47, -5), at(him, w, 30, -9), at(him, w, 0, -6)]), FAINT)


class Rims extends Node2D:
	## The edges of the two long ones. They run out from him; once somebody stands between them they are whole.
	var it: ShadowLio

	func _init() -> void:
		z_index = 1

	func _draw() -> void:
		if it == null or not it.casts():
			return
		var him := it.global_position.round()
		for i in it.raised:
			if not it.lamps[i].lit():
				continue
			var w := Bargain.away(him, LAMPS[i])
			var inside: bool = it.lio_in == i
			var run := Game.now() / 60 % 14
			for side: float in [-1.0, 1.0]:
				var s := FROM + (0.0 if inside else run - 14.0)
				while s < 230.0:
					var a := maxf(FROM, s)
					var b := s + (14.0 if inside else 8.0)
					if b > a:
						var p := Shades.at(him, w, a, side * (HALF + OPENS * a))
						var q := Shades.at(him, w, b, side * (HALF + OPENS * b))
						draw_line(p.round(), q.round(), COLOURS[i], 2.0 if inside else 1.0)
					s += 14.0


class No extends Node2D:
	## One of them says it, over his own head, and in his own light.
	const LONG := 1300                                 # ms
	const TEXT := "NO."
	var who := 0
	var born := 0

	static func said(parent: Node, at: Vector2, who_: int, late := 0) -> void:
		var n := No.new()
		n.who = who_
		n.position = at.round()
		n.born = Game.now() + late
		n.z_index = 9
		parent.add_child(n)

	func _process(_dt: float) -> void:
		if Game.now() - born > LONG:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		var x := -8.0
		var up := 0.0 if ms > 160 else 3.0
		for ch in TEXT:
			draw_texture_rect_region(Game.tex(Birthday.SHEET % "word"), Rect2(x - 2, -up, 12, 14), Rect2(Birthday.LETTERS.find(ch) * 12, 14, 12, 14))
			x += int(Birthday.LONG[Birthday.LETTERS.find(ch)]) + 2


# ---- the Book, and what it offers

class Book extends Sprite2D:
	## It comes down out of the dark, and turns its own pages. When he steps up beside it, it makes room for him; and to make him strong it comes to his side, and writes, and its pages turn black.
	const AT := Vector2(120, 87)
	const COMES := 1000                                # ms
	const ASIDE := 50.0
	const NEAR := 46.0                                 # px: so far from him it writes
	const BEHIND := 46.0                               # px: it hovers, so whoever passes behind it goes before it
	const PACE := [96.0, 320.0]                        # px a second: aside; to him, and back
	const PAGE := Vector2i(6, 6)                       # drawings: of what it writes for him
	var came := -1
	var flips_from := -100000
	var beside := 0.0
	var at := AT                                       # its place on the floor
	var goal := AT
	var page := -1                                     # 0 to 3 a number, 4 it is black, 5 all the ink has run off it; else it does as it likes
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

	func writes(n: int, ms: int) -> void:
		page = n
		page_ms = ms
		page_at = Game.now()

	func burns() -> void:
		writes(4, 500)

	func blanks() -> void:
		if page >= 0 and page < 5:
			writes(5, 500)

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
	## No more offers. It shuts, hangs there for a moment, and flutters off into the dark.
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


class Offer extends Node2D:
	## ACCEPT THE BOOK. +9,999% ATTACK. WIN INSTANTLY. There is no lovelier button, and it lies over the whole floor. The other one is small, and plain.
	const AT := Vector2(4, 86)
	const ALL := Vector2(232, 218)
	const SIZES := [Vector2(232, 218), Vector2(200, 188), Vector2(168, 158)]          # each time that somebody has signed it is a little smaller
	const UNROLLS := 500                               # ms
	const ROLLS := 340
	const STAGES := [5, 4, 6]                          # drawings of each letter,
	const WET := 42                                    # and so many ms for one
	const TILE := Vector2(44, 30)
	const SPOTS := [Vector2(56, 150), Vector2(184, 150), Vector2(56, 224), Vector2(184, 224), Vector2(120, 272)]           # (none of the six stands there)
	const HOP := 104.0                                 # px: about so far off it hops
	const PRESSED := 500                               # ms: so long he stands on it
	var row := 0
	var born := Game.now()
	var signed: Array[int] = []
	var no := Vector2.INF
	var pressed := 0
	var cracked := false
	var breaks: Array = []                             # [where, since]
	var gone := -1
	var small := Small.new()

	static func lies(parent: Node, row_: int) -> Offer:
		var o := Offer.new()
		o.row = row_
		o.z_index = -8
		o.position = AT
		o.add_to_group("offers")
		o.small.offer = o
		o.small.z_index = 2
		o.add_child(o.small)
		parent.add_child(o)
		return o

	func rect() -> Rect2:
		return Rect2(AT + (ALL - SIZES[row]) / 2.0, SIZES[row])

	func open() -> bool:
		return gone < 0 and Game.now() - born >= UNROLLS

	func on_no(p: Vector2) -> bool:
		return no.is_finite() and Rect2(no - TILE / 2.0, TILE).grow(1).has_point(p)

	func holds(p: Vector2) -> bool:
		return rect().has_point(p) and not on_no(p)

	func spots() -> Array:
		return SPOTS.filter(func(s: Vector2) -> bool: return rect().grow(-19).has_point(s))

	func spot_far_from(p: Vector2) -> Vector2:
		return spots().reduce(func(a: Vector2, b: Vector2) -> Vector2: return a if a.distance_to(p) >= b.distance_to(p) else b)

	func hops(p: Vector2) -> void:
		no = spots().filter(func(s: Vector2) -> bool: return s != no).reduce(func(a: Vector2, b: Vector2) -> Vector2: return a if absf(a.distance_to(p) - HOP) <= absf(b.distance_to(p) - HOP) else b)

	func cracks(at_: Vector2) -> void:
		breaks.append([at_ - AT, Game.now()])

	func bursts() -> void:
		## It was only paint and gold.
		var r := rect()
		for y in range(int(r.position.y) + 20, int(r.end.y), 40):
			for x in range(int(r.position.x) + 18, int(r.end.x), 40):
				Bit.burst(get_parent(), Vector2(x, y), 0.0, 2, 30.0)
		rolls_up(true)

	func rolls_up(at_once := false) -> void:
		if gone < 0:
			gone = Game.now() - (ROLLS if at_once else 0)
			no = Vector2.INF

	func _process(_dt: float) -> void:
		if gone >= 0 and Game.now() - gone >= ROLLS:
			queue_free()
		queue_redraw()
		small.queue_redraw()

	func _draw() -> void:
		var k := clampf(float(Game.now() - born) / UNROLLS, 0.0, 1.0) if gone < 0 else 1.0 - clampf(float(Game.now() - gone) / ROLLS, 0.0, 1.0)
		var inset: Vector2 = (ALL - SIZES[row]) / 2.0
		var h := roundf(inset.y + SIZES[row].y * ceilf(k * 9.0) / 9.0)
		draw_texture_rect_region(Game.tex(SHEET % "button"), Rect2(0, 0, ALL.x, h), Rect2(0, row * ALL.y, ALL.x, h))
		if k < 1.0:                                    # it is a scroll, after all
			draw_rect(Rect2(inset.x - 2.0, h - 4.0, SIZES[row].x + 4.0, 6.0), Color8(34, 18, 38))
			draw_rect(Rect2(inset.x - 1.0, h - 3.0, SIZES[row].x + 2.0, 4.0), Color8(200, 136, 58))
			draw_rect(Rect2(inset.x - 1.0, h - 3.0, SIZES[row].x + 2.0, 1.0), Color8(255, 228, 148))
		var first := 0
		for i in signed.size():
			var stage := mini(STAGES[i] - 1, (Game.now() - signed[i]) / WET)
			draw_texture_rect_region(Game.tex(SHEET % "paint"), Rect2(0, 0, ALL.x, h), Rect2((first + stage) * ALL.x, 0, ALL.x, h))
			first += STAGES[i]
		for b: Array in breaks:
			draw_texture_rect_region(Game.tex(SHEET % "crackle"), Rect2((b[0] - Vector2(60, 46)).round(), Vector2(120, 92)), Rect2(120 * mini(2, (Game.now() - int(b[1])) / 70), 0, 120, 92))


class Small extends Node2D:
	## NO.
	var offer: Offer

	func _draw() -> void:
		if offer == null or not offer.no.is_finite():
			return
		var at := (offer.no - Offer.AT - Vector2(22, 16)).round()
		var f := 2 if offer.cracked else int(offer.pressed > 0)
		draw_texture_rect_region(Game.tex(SHEET % "tile"), Rect2(at, Vector2(44, 32)), Rect2(44 * f, 0, 44, 32))


class Stroke extends Node2D:
	## Where the brush will come down, as wide as it is: red, filling the way it is written.
	const WIDE := 17.0
	const CIRCLE := 22
	var way := PackedVector2Array()
	var progress := 0.0
	var landed_at := -1

	static func ways(letter: int) -> Array:
		## L, an i that stands on its head, O; as they lie on the button (things.py: STROKES).
		match letter:
			0:
				return [PackedVector2Array([Vector2(46, 44), Vector2(46, 176), Vector2(98, 176)])]
			1:
				return [PackedVector2Array([Vector2(124, 64), Vector2(124, 126)]), PackedVector2Array([Vector2(124, 172), Vector2(124, 173)])]
		var o := PackedVector2Array()
		for i in CIRCLE + 1:
			o.append(Vector2(184 + 24 * sin(TAU * i / CIRCLE), 118 - 36 * cos(TAU * i / CIRCLE)))
		return [o]

	static func ahead(parent: Node, points: PackedVector2Array) -> Stroke:
		var s := Stroke.new()
		for p in points:
			s.way.append(p + Offer.AT)
		s.z_index = -2
		s.material = ShaderMaterial.new()
		s.material.shader = preload("res://shaders/lane.gdshader")
		s.add_to_group("strokes")
		parent.add_child(s)
		return s

	func lands() -> void:
		landed_at = Game.now()
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, WIDE)

	func holds(p: Vector2) -> bool:
		for i in way.size() - 1:
			if Geometry2D.get_closest_point_to_segment(p, way[i], way[i + 1]).distance_to(p) <= WIDE:
				return true
		return false

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS:
			queue_free()
		var pts := way.duplicate()
		pts.resize(24)
		material.set_shader_parameter("lean", 1.0)
		material.set_shader_parameter("way", pts)
		material.set_shader_parameter("n", way.size())
		material.set_shader_parameter("wide", WIDE)
		material.set_shader_parameter("fill", ceilf(progress * 6.0) / 6.0)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(way[0], Vector2.ZERO)
		for p in way:
			r = r.expand(p)
		draw_rect(r.grow(WIDE + 2.0), Color.WHITE)


class Closing extends Node2D:
	## The name is under it: now it holds, all of it but the small one. Red, from its rim inwards.
	static var checker: ImageTexture
	var offer: Offer
	var progress := 0.0
	var landed_at := -1

	static func over(offer_: Offer) -> Closing:
		if checker == null:
			var im := Image.create(2, 2, false, Image.FORMAT_RGBA8)
			im.fill(Color(1, 1, 1, 0))
			im.set_pixel(0, 0, Color.WHITE)
			im.set_pixel(1, 1, Color.WHITE)
			checker = ImageTexture.create_from_image(im)
		var c := Closing.new()
		c.offer = offer_
		c.z_index = 1
		c.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		offer_.add_child(c)
		return c

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS or offer.gone >= 0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(offer.rect().position - Offer.AT, offer.rect().size)
		var tone: Color = Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED
		var k := 1.0 if landed_at >= 0 else ceilf(progress * 5.0) / 5.0
		var deep := roundf(minf(r.size.x, r.size.y) / 2.0 * k)
		for q: Rect2 in [Rect2(r.position, Vector2(r.size.x, deep)), Rect2(r.position.x, r.end.y - deep, r.size.x, deep),
				Rect2(r.position.x, r.position.y + deep, deep, r.size.y - 2.0 * deep), Rect2(r.end.x - deep, r.position.y + deep, deep, r.size.y - 2.0 * deep)]:
			if q.size.x > 0.0 and q.size.y > 0.0:
				draw_texture_rect_region(checker, q, Rect2(q.position, q.size), tone)
		draw_rect(r.grow(-1), tone, false, 2.0)
		if offer.no.is_finite():                       # and there it doesn't
			draw_rect(Rect2(offer.no - Offer.AT - Offer.TILE / 2.0, Offer.TILE + Vector2(0, 2)).grow(3), Color8(255, 246, 220) if Game.now() / 166 % 2 == 0 else Color8(240, 188, 88), false, 2.0)


class Vision extends Node2D:
	## What he would have had: the town is saved, in daylight, and there he stands, in bronze, alone; and in a window burns a candle for one who doesn't come home. Then it runs back.
	const LONG := 1250                                 # ms
	const AT := Vector2(50, 96)
	const SIZE := Vector2(140, 100)
	var born := Game.now()
	var dim := Sprite2D.new()

	func _init() -> void:
		z_index = 30
		var im := Image.create(1, 1, false, Image.FORMAT_RGBA8)
		im.fill(Color8(0x56, 0x4C, 0x84))
		dim.texture = ImageTexture.create_from_image(im)
		dim.scale = Vector2(240, 304)                  # (one flat colour: nothing in it gets coarser)
		dim.centered = false
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		dim.material = m
		dim.show_behind_parent = true
		add_child(dim)

	func _process(_dt: float) -> void:
		if Game.now() - born > LONG:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		var k := clampf(ms / 170.0, 0.0, 1.0) if ms < LONG - 260 else clampf((LONG - ms) / 260.0, 0.0, 1.0)
		var h := roundf(SIZE.y / 2.0 * ceilf(k * 5.0) / 5.0)
		if h < 1.0:
			return
		draw_rect(Rect2(AT + Vector2(-3, SIZE.y / 2.0 - h - 3.0), Vector2(SIZE.x + 6.0, h * 2.0 + 6.0)), Color8(34, 18, 38))
		draw_rect(Rect2(AT + Vector2(-2, SIZE.y / 2.0 - h - 2.0), Vector2(SIZE.x + 4.0, h * 2.0 + 4.0)), Color8(200, 136, 58))
		if ms < LONG - 260:
			draw_texture_rect_region(Game.tex(SHEET % "vision"), Rect2(AT + Vector2(0, SIZE.y / 2.0 - h), Vector2(SIZE.x, h * 2.0)), Rect2(0, SIZE.y / 2.0 - h, SIZE.x, h * 2.0))
			return
		for y in range(0, int(h * 2.0), 4):            # it runs back: the lines slip
			var row := SIZE.y / 2.0 - h + y
			draw_texture_rect_region(Game.tex(SHEET % "vision"), Rect2(AT + Vector2(0, row), Vector2(SIZE.x, 4)), Rect2(posmod(int(9.0 * sin(y * 1.7 + ms * 0.05)), 12), row, SIZE.x - 12.0, 4))


# ---- its ink

class Ink extends Node2D:
	## So far it will run, and so broad, when he throws all of it. The more percent, the more of it. Or a stroke with his sword.
	const LONG := [70.0, 120.0, 180.0, 262.0]          # px, over the ground
	const WIDE := [20.0, 26.0, 34.0, 43.0]             # to either side, at its end;
	const NARROW := 17.0                               # and where it leaves him
	const LIES := [560, 300]                           # ms: all of it, a stroke
	const DRIES := 400
	var way := Vector2.DOWN                            # over the ground
	var long := 70.0
	var broad := 20.0
	var progress := 0.0
	var landed_at := -1
	var brush := false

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

	func mark(at: Vector2, way_: Vector2, long_: float, broad_: float) -> void:
		position = at.round()
		way = way_.normalized()
		long = long_
		broad = broad_
		landed_at = -1
		brush = false
		visible = true

	func strokes(at: Vector2, way_: Vector2, long_: float, broad_: float) -> void:
		## The ink runs along there.
		mark(at, way_, long_, broad_)
		brush = true
		landed_at = Game.now()

	func lands() -> void:
		landed_at = Game.now()
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, NARROW)
		var end := End.new()
		end.way = way
		add_child(end)

	func holds(p: Vector2) -> bool:
		var q := (p - position) / Vector2(1, FLAT)
		var along := q.dot(way)
		return along >= 0.0 and along <= long and absf(q.cross(way)) <= half_at(along, long, broad)

	func _process(_dt: float) -> void:
		var ms := Game.now() - landed_at
		var lies := int(LIES[int(brush)])
		if landed_at >= 0 and ms >= lies + DRIES:
			visible = false
		if not visible:
			return
		var m: ShaderMaterial = material
		m.set_shader_parameter("line", way * long)
		m.set_shader_parameter("broad", broad)
		m.set_shader_parameter("kind", 0 if landed_at < 0 else 2 if brush else 1)
		m.set_shader_parameter("fill", ceilf(progress * 5.0) / 5.0 if landed_at < 0 else minf(1.0, ceilf(ms / 28.0 + 0.5) / 4.0))
		m.set_shader_parameter("dried", 0.0 if landed_at < 0 else floorf(clampf(float(ms - lies) / DRIES, 0.0, 1.0) * 5.0) / 5.0)
		m.set_shader_parameter("colour", Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, Vector2.ZERO)
		var to := way * long
		var n := way.orthogonal() * (broad + 2.0)
		for p: Vector2 in [n, -n, to + n, to - n]:
			r = r.expand((p * Vector2(1, FLAT)).round())
		draw_rect(r.grow(2), Color.WHITE)


class End extends Node2D:
	## Two words lie in it, one letter after the other from him on; and whichever way it runs, one can read them.
	const WORDS := [0, 1, 2, -1, 2, 3, 4]              # T, H, E, N, D
	const FIRST := 42.0                                # px, over the ground
	const NEXT := 31.0
	const COMES := 22                                  # ms
	var way := Vector2.DOWN
	var born := Game.now()

	static func backwards(way_: Vector2) -> bool:
		return way_.x < -0.35 or absf(way_.x) <= 0.35 and way_.y < 0.0

	func _process(_dt: float) -> void:
		queue_redraw()
		if Game.now() - born > int(Ink.LIES[0]) + 200:
			queue_free()

	func _draw() -> void:
		var sheet := Game.tex(SHEET % "end")
		for k in WORDS.size():
			var which := int(WORDS[WORDS.size() - 1 - k if backwards(way) else k])
			var ms := Game.now() - born - k * COMES
			if which < 0 or ms < 0:
				continue
			var row := 0 if ms < 50 else 1 if ms < 170 else 2 if ms < int(Ink.LIES[0]) else 3
			draw_texture_rect_region(sheet, Rect2((way * (FIRST + NEXT * k) * Vector2(1, FLAT)).round() - Vector2(11, 11), Vector2(22, 22)), Rect2(which * 22, row * 22, 22, 22))


class Number extends Sprite2D:
	## 9%. 99%. 999%. 9,999%. Nobody is hidden by it: it hangs behind all of them.
	const WIDE := [34.0, 56.0, 80.0, 110.0, 34.0]      # px
	const BEHIND := 90.0
	var since := Game.now()
	var until := -1

	func _init() -> void:
		Bargain.dress(self, "number", Vector2i(116, 40), Vector2i(58, 18))
		visible = false

	func stands_over(him: Vector2, sword: float, side: float) -> void:
		## Over the Book, beside his sword, and clear of those who stand at the back.
		var half: float = WIDE[frame] / 2.0
		position = Vector2(clampf(sword + side * (18.0 + half), half + 2.0, 238.0 - half), him.y - BEHIND).round()
		up = (52.0 if him.y < 206.0 else roundf(him.y) - 88.0) - position.y

	var up := 0.0

	func shows(row: int, ms := -1) -> void:
		frame = row
		since = Game.now()
		until = since + ms if ms > 0 else -1
		visible = true

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		offset.y = up - 18.0 - (5.0 if ms < 83 else 2.0 if ms < 166 else 0.0)
		if until >= 0 and Game.now() >= until:
			visible = false


class Lines extends Node2D:
	## What it writes goes round him, and once more with each number; and when he strikes, all of it runs up his sword.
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
	var born := Game.now()

	static func round_(parent: Node, at: Vector2) -> void:
		var w := Whirl.new()
		Bargain.dress(w, "whirl", Vector2i(168, 112), Vector2i(84, 56))
		w.position = at.round()
		w.z_index = -2
		parent.add_child(w)

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / 66
		if f >= hframes:
			queue_free()
		frame = mini(f, hframes - 1)


class Flame extends Sprite2D:
	## The fire of his lantern. It is black in the middle.
	var born := Game.now()
	var long := 420
	var small := false
	var beat := 0

	static func pours(parent: Node, at: Vector2, long_: int, late: int, small_ := false) -> void:
		var f := Flame.new()
		Bargain.dress(f, "flame", Vector2i(24, 36), Vector2i(12, 32))
		f.position = at.round()
		f.born += late
		f.long = long_
		f.small = small_
		f.beat = randi() % 4
		f.visible = false
		f.add_to_group("flames")
		parent.add_child(f)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms >= long:
			queue_free()
		visible = ms >= 0
		frame = (4 if small or ms < 60 or ms > long - 90 else 0) + (ms / 75 + beat) % 4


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


class Bit extends Sprite2D:
	## Gold and violet, all in pieces.
	var from := Vector2.ZERO
	var out := Vector2.ZERO
	var top := 0.0
	var kind := 0
	var born := Game.now()
	var long := 460

	static func burst(parent: Node, at: Vector2, high: float, many: int, far := 26.0) -> void:
		for i in many:
			var b := Bit.new()
			Bargain.dress(b, "chunk", Vector2i(16, 16), Vector2i(8, 8))
			b.kind = randi() % 3
			b.from = at + Vector2(randf_range(-9, 9), randf_range(-6, 6))
			b.top = high
			b.out = Vector2.from_angle(TAU * (i + randf()) / many) * Vector2(1, FLAT) * far * randf_range(0.5, 1.2)
			b.long = randi_range(340, 560)
			b.position = b.from
			b.add_to_group("bits")
			parent.add_child(b)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := clampf(float(ms) / long, 0.0, 1.0)
		position = (from + out * k + Vector2(0, -top * (1.0 - k * k) - 88.0 * k * (1.0 - k))).round()
		frame = kind * 4 + (ms / 66 % 4 if k < 1.0 else kind)
		z_index = 12 if k < 1.0 else -3
		if ms > long + 700:
			visible = ms / 60 % 2 == 0
		if ms > long + 1000:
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
	const LONG := 1500                                 # ms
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
		frame = mini(3, ms / 130)
