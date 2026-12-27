class_name Council
extends RefCounted
## What the fight with the Hollow Vanguard is made of (hollow_vanguard.gd; the pictures: art/src/handdrawn/hollow/things.py). A road of black stone into the dark, and beside it the six chairs of the Council.
## Ground: the road at night, under water, at noon. Figure: one of the six as he stands and walks. Seat: his chair, from which he hurls a word. Kerb: the lamp beside it. Word: NO is of stone, ON is of light.
## Pair: two words that come down at once; if they run into each other there is an ON in the middle (Light), or it is noon. Shaft, Mound: the dwarf's tunnels. Reed, Tide: the queen's marsh. Border, Wolf: the
## chief's treaty. Wall, Block: the king's NO ONE, letter by letter. Slab: a NO as wide as the road. Flight, Lantern: what becomes of them. Chip, Spark: of stone, of light.

const SHEET := "enemies/hollow-vanguard-%s.png"
const PICTURES := ["seat", "road", "dome", "word", "chip", "wall", "giant", "shaft", "mound", "reed", "wave", "crest", "foam", "border", "post", "lamp", "glow", "lantern", "light", "spark"]
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const SIX := ["dwarf", "orc", "queen", "chief", "king", "elf"]           # as they spoke at the Council, and so they have the floor
const SEATS := [Vector2(220, 118), Vector2(20, 118), Vector2(20, 192), Vector2(220, 192), Vector2(20, 266), Vector2(220, 266)]
const LAMPS := [Vector2(204, 154), Vector2(36, 154), Vector2(36, 228), Vector2(204, 228), Vector2(36, 302), Vector2(204, 302)]
const WEST := 40.0                                     # between these two kerbs it runs,
const EAST := 200.0
const END := 100.0                                     # and from here on up it is dark
const GOLD := Color8(0xFF, 0xC8, 0x4A)


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func letter(on: CanvasItem, ch: String, lean: int, light: bool, at: Vector2) -> void:
	## Its middle is there; it leans to the left (0), stands (1), leans to the right (2).
	var c := Vector2(26, 28)
	on.draw_texture_rect_region(Game.tex(SHEET % "word"), Rect2((at - Vector2(13, 12)).round(), c), Rect2(Vector2("NOE".find(ch) * 3 + lean, int(light)) * c, c))


static func on_the_road(p: Vector2, edge := 8.0) -> Vector2:
	return p.clamp(Vector2(WEST + edge, END + 6.0), Vector2(EAST - edge, 296.0))


class Ground extends Node2D:
	## It is night on it. It can be under water, from the kerbs inwards; and for a moment it can be noon.
	const SIZE := Vector2(240, 304)
	const GROWS := 430                                 # ms: till it is noon everywhere
	const WANES := 560
	var sheet := Game.tex(SHEET % "road")
	var flood := 0.0
	var noon_at := Vector2(120, 200)
	var noon_from := -100000
	var noon_for := 0
	var shown := Vector2i(-1, -1)

	func _init() -> void:
		z_index = -10

	func noon(at: Vector2, ms: int) -> void:
		noon_at = at
		noon_from = Game.now()
		noon_for = ms

	func day() -> float:
		## So much of it is there, 0 to 1.
		var ms := Game.now() - noon_from
		if ms >= noon_for + WANES:
			return 0.0
		return clampf(float(ms) / GROWS, 0.0, 1.0) if ms < noon_for else 1.0 - float(ms - noon_for) / WANES

	func _process(_dt: float) -> void:
		var now_ := Vector2i(roundi(flood * 128.0), roundi(day() * 170.0))
		if now_ != shown:
			shown = now_
			queue_redraw()

	func _part(k: int, r: Rect2) -> void:
		draw_texture_rect_region(sheet, r, Rect2(r.position + Vector2(SIZE.x * k, 0), r.size))

	func _draw() -> void:
		_part(0, Rect2(Vector2.ZERO, SIZE))
		if flood > 0.0:
			for y in range(0, 304, 4):
				var w := clampf(roundf(flood * 130.0 - 5.0 + 3.0 * sin(y * 0.21) + 2.0 * sin(y * 0.083 + 1.0)), 0.0, 120.0)
				if w <= 0.0:
					continue
				_part(1, Rect2(0, y, w, 4))
				_part(1, Rect2(240.0 - w, y, w, 4))
				if w < 119.0:                          # its edge
					draw_rect(Rect2(w - 2.0, y, 2, 4), Color8(0x8C, 0xDC, 0xD2))
					draw_rect(Rect2(240.0 - w, y, 2, 4), Color8(0x8C, 0xDC, 0xD2))
		var k := day()
		if k >= 1.0:
			_part(2, Rect2(Vector2.ZERO, SIZE))
		elif k > 0.0:                                  # a circle of it, over the ground
			var r := k * k * (3.0 - 2.0 * k) * 560.0
			for y in range(0, 304, 2):
				var up_ := (y + 1.0 - noon_at.y) / FLAT
				if absf(up_) >= r:
					continue
				var half := sqrt(r * r - up_ * up_)
				var a := clampf(roundf(noon_at.x - half), 0.0, 240.0)
				var b := clampf(roundf(noon_at.x + half), 0.0, 240.0)
				_part(2, Rect2(a, y, b - a, 2))
				for x: float in [a, b - 2.0]:
					if x > 0.0 and x < 238.0:
						draw_rect(Rect2(x, y, 2, 2), Color8(0xFF, 0xF4, 0xC8))


class Figure extends Sprite2D:
	## One of the six while somebody else has the floor, out of the boss's own sheets: he stands there, turns round, and goes to his chair.
	const FAST := 66.0                                 # px a second
	var it: HollowVanguard
	var who := 0
	var dir := 6
	var turns_at := -1                                 # then he turns round to us
	var goes_at := -1                                  # and then he goes
	var shade := Actor.make_shadow(Vector2i(29, 7))

	static func stands(it_: HollowVanguard, who_: int, at: Vector2) -> Figure:
		var f := Figure.new()
		f.it = it_
		f.who = who_
		f.position = at
		f.centered = false
		f.offset = -Vector2(it_.info["anchor"][0], it_.info["anchor"][1])
		f.add_child(f.shade)
		f.shade.show_behind_parent = true
		f.add_to_group("figures")
		it_.get_parent().add_child(f)
		return f

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var act := "idle"
		var f := t / 167 % 6
		if turns_at >= 0 and t >= turns_at and dir != 2 and goes_at < 0:
			dir = [6, 7, 0, 1, 2][mini(4, (t - turns_at) / STEP)]
		if goes_at >= 0 and t >= goes_at:
			var beside := Vector2(WEST + 5.0 if SEATS[who].x < 120.0 else EAST - 5.0, SEATS[who].y + 5.0)
			var way := beside - position
			if way.length() < 2.0:
				it.seats[who].sits()
				queue_free()
				return
			position = position.move_toward(beside, FAST * dt)
			dir = Actor.dir8(way)
			act = "walk"
			f = t / 62 % 8
		it.shows(self, it.named(act, who), dir, f)


class Seat extends Sprite2D:
	## A chair. Empty, or he sits on it, dark, or in his own colours; and hurls a word from it.
	enum { EMPTY, SITS, HURLS }
	const BACK := 260                                  # ms: he leans back,
	const OUT := 90                                    # it is out,
	const AFTER := 320                                 # and he looks after it
	var who := 0
	var does := EMPTY
	var lit := false
	var since := 0

	static func stands(parent: Node, who_: int) -> Seat:
		var s := Seat.new()
		s.who = who_
		Council.dress(s, "seat", Vector2i(72, 104), Vector2i(30, 96))           # (4 px further to the front: there its edge is)
		s.position = SEATS[who_] + Vector2(0, 4)
		s.add_to_group("chairs")
		parent.add_child(s)
		return s

	func sits(lit_ := false) -> void:
		does = SITS
		lit = lit_
		since = Game.now()
		Council.Chip.puff(get_parent(), position + Vector2(-10 if position.x > 120.0 else 10, 2))

	func hurls() -> void:
		does = HURLS
		since = Game.now()

	func mouth() -> Vector2:
		## On the ground, from where it flies (48 px over it).
		return position + Vector2(-16 if position.x > 120.0 else 16, -2)

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var col := 0
		if does == SITS:
			col = 1 + (Game.now() / 1000 + who) % 2
		elif does == HURLS:
			col = 3 if ms < BACK else 4 if ms < BACK + OUT else 5
			if ms > BACK + OUT + AFTER:
				does = SITS
		frame = who * hframes + (col + (5 if lit else 0) if col > 0 else 0)


class Kerb extends Sprite2D:
	## The lamp beside his chair, and its light on the road.
	var who := 0
	var lit_at := -1
	var glow: Sprite2D

	static func stands(parent: Node, who_: int) -> Kerb:
		var l := Kerb.new()
		l.who = who_
		Council.dress(l, "lamp", Vector2i(16, 30), Vector2i(8, 27))
		l.position = LAMPS[who_]
		l.glow = Council.picture("glow", Vector2i(60, 38), Vector2i(30, 19))
		l.glow.position = LAMPS[who_] + Vector2(-9 if LAMPS[who_].x > 120.0 else 9, 2)
		l.glow.frame = who_
		l.glow.z_index = -5
		l.glow.visible = false
		parent.add_child(l.glow)
		parent.add_child(l)
		return l

	func lights() -> void:
		lit_at = Game.now()
		glow.visible = true
		Council.Spark.burst(get_parent(), position, 20.0, who, 7)

	func _process(_dt: float) -> void:
		frame = who * 4 + (0 if lit_at < 0 else 1 + (Game.now() / 130 + who) % 3)


class Word extends Node2D:
	## Two letters that somebody hurls, of stone (NO) or of light (ON): from there to here, so high over the ground.
	const WIDE := 13.0                                 # px from one letter to the next
	var text := "NO"
	var light := false
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var from_high := 48.0
	var to_high := 9.0
	var arc := 24.0
	var born := Game.now()
	var long := 1000
	var high := 48.0
	var over := false
	var shade := Actor.make_shadow(Vector2i(27, 7))

	static func flies(parent: Node, text_: String, from_: Vector2, to_: Vector2, long_: int) -> Word:
		var w := Word.new()
		w.text = text_
		w.light = text_ == "ON"
		w.from = from_
		w.to = to_
		w.position = from_
		w.long = long_
		w.shade.visible = not w.light
		w.add_child(w.shade)
		w.add_to_group("hurled")
		parent.add_child(w)
		return w

	func _physics_process(_dt: float) -> void:
		var k := clampf(float(Game.now() - born) / long, 0.0, 1.0)
		position = from.lerp(to, k).round()
		high = lerpf(from_high, to_high, k) + arc * 4.0 * k * (1.0 - k)
		over = k >= 1.0
		queue_redraw()

	func _draw() -> void:
		for i in text.length():
			var lean: int = [0, 1, 2, 1][(Game.now() / STEP + i) % 4]
			Council.letter(self, text[i], lean, light, Vector2((i - (text.length() - 1) / 2.0) * WIDE, -high - (i + Game.now() / STEP) % 2))

	func breaks(out := 26.0) -> void:
		## Of stone it is in pieces, of light it goes out.
		if light:
			Council.Spark.burst(get_parent(), position, high, 4, 6)
		else:
			Council.Chip.burst(get_parent(), position, high, 7, out)
			Council.Chip.puff(get_parent(), position)
		queue_free()


class Pair extends Node2D:
	## One on the left and one on the right hurl a word at him, and both come down at once, each of them where he stood as it left. Two red marks; but if he hasn't moved there is one, and it is gold: they run into
	## each other over his head. In the middle of N-O-N-O there is an ON. And sits the one on the right in the light already, he hurls an ON: N-O-O-N. (One alone, in the light, throws him a lamp.)
	const FIRST := 1250                                # ms in the air
	const SECOND := 800
	const ONE := 16.0                                  # px: so near to each other, and they are one
	const R := 20.0
	const MEET := 24.0                                 # px over the ground
	var it: HollowVanguard
	var chairs: Array[Seat] = []
	var words: Array[Word] = []
	var marks: Array[Boss.Marker] = []
	var born := Game.now()
	var one := false
	var landed_at := -1
	var off := false

	static func hurled(it_: HollowVanguard, chairs_: Array[Seat]) -> Pair:
		var p := Pair.new()
		p.it = it_
		p.chairs = chairs_
		p.add_to_group("hurls")
		it_.get_parent().add_child(p)
		return p

	func _ready() -> void:
		for i in chairs.size():
			var m := Boss.Marker.new()
			m.z_index = -1
			m.visible = false
			add_child(m)
			marks.append(m)
			words.append(null)
		chairs[0].hurls()

	func calls_off() -> void:
		off = true
		for w in words:
			if is_instance_valid(w):
				w.breaks(14.0)
		queue_free()

	func leaves(i: int) -> int:
		## ms: then his is out.
		return Seat.BACK + (0 if i == 0 else FIRST - SECOND)

	func _physics_process(_dt: float) -> void:
		var hero := Lesson.hero_of(self)
		var ms := Game.now() - born
		if off or hero == null:
			return
		if landed_at >= 0:
			if ms - landed_at > 200:
				queue_free()
			return
		if chairs.size() > 1 and ms >= leaves(1) - Seat.BACK and chairs[1].does != Seat.HURLS and words[1] == null:
			chairs[1].hurls()
		for i in chairs.size():
			if ms >= leaves(i) and words[i] == null:
				_out(i, hero, (FIRST if i == 0 else SECOND) + leaves(i) - ms)
			marks[i].progress = clampf(float(ms - Seat.BACK) / FIRST, 0.0, 1.0)
		if ms >= Seat.BACK + FIRST:
			landed_at = ms
			_lands(hero)

	func _out(i: int, hero: Hero, long: int) -> void:
		var here := Council.on_the_road(hero.global_position)
		words[i] = Word.flies(it.get_parent(), "ON" if chairs[i].lit else "NO", chairs[i].mouth(), here, long)
		marks[i].mark(here, R)
		if words[i].light:
			marks[i].tone = GOLD
		if i == 1 and here.distance_to(marks[0].position) <= ONE:
			one = true
			here = ((here + marks[0].position) / 2.0).round()
			var left := 0 if chairs[0].position.x < 120.0 else 1
			for n in 2:                                # beside each other: N-O N-O
				words[n].to = here + Vector2(-Word.WIDE if n == left else Word.WIDE, 0)
				words[n].to_high = MEET
			marks[0].visible = false
			marks[1].mark(here, Light.BURST)
			marks[1].tone = GOLD

	func _lands(hero: Hero) -> void:
		if one:
			var at := marks[1].position
			marks[1].land()
			var noon := words[0].light != words[1].light
			for w in words:
				w.queue_free()
			Game.shake(4, 240)
			if noon:
				it.at_noon(at, "NOON")
				Council.Stand.up(it.get_parent(), "NOON", at, MEET)
			else:
				for x: float in [-1.5, 1.5]:           # the first and the last of them fall
					Council.Chip.burst(it.get_parent(), at + Vector2(x * Word.WIDE, 0), MEET, 5, 20.0)
				Light.comes(it.get_parent(), at)
			return
		for i in words.size():
			marks[i].land()
			if words[i].light:
				Light.comes(it.get_parent(), marks[i].position)
				words[i].queue_free()
				continue
			words[i].breaks()
			Game.shake(2, 130)
			if marks[i].holds(hero.global_position):
				it.hurts(hero, "no", marks[i].position)


class Light extends Node2D:
	## An ON that stands on the road, and a circle of light round it. Whoever is of the dark and steps into it is moved by it; then it is used up.
	const BURST := 40.0                                # px, over the ground, as it comes;
	const R := 30.0                                    # and then
	const COMES := 260                                 # ms
	const LASTS := 5200
	const GOES := 520
	var born := Game.now()
	var used := -1
	var disc := Council.picture("light", Vector2i(96, 64), Vector2i(48, 32))

	static func comes(parent: Node, at: Vector2) -> Light:
		var l := Light.new()
		l.position = at.round()
		l.disc.z_index = -3
		l.add_child(l.disc)
		l.add_to_group("lamps")
		parent.add_child(l)
		Council.Spark.burst(parent, at, 20.0, 4, 9)
		return l

	func holds(p: Vector2) -> bool:
		return used < 0 and Lesson.far(position, p) <= (BURST if Game.now() - born < COMES else R)

	func goes() -> void:
		if used < 0:
			used = Game.now()
			Council.Spark.burst(get_parent(), position, 24.0, 4, 10)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms > LASTS and used < 0:
			goes()
		var since := Game.now() - used
		if used >= 0 and since > GOES:
			queue_free()
			return
		disc.frame = mini(3, ms / 66) if ms < COMES else 4 + ms / 300 % 2 if used < 0 else mini(3, 1 + since / 90)
		disc.visible = used < 0 or since < 270 or ms < COMES
		visible = (ms < LASTS - 900 or ms / 90 % 2 == 0) if used < 0 else since < GOES - 160 or since / 40 % 2 == 0
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		var up_ := 24.0 - minf(8.0, ms / 40.0) + roundf(1.4 * sin(ms * 0.004))
		if used >= 0:
			up_ += (Game.now() - used) / 16.0
		for i in 2:
			Council.letter(self, "ON"[i], 1, true, Vector2((i - 0.5) * Word.WIDE, -up_))


class Stand extends Node2D:
	## Letters of light, which go up, and are gone.
	const LONG := 1500                                 # ms
	var text := "NOON"
	var born := Game.now()
	var high := 24.0

	static func up(parent: Node, text_: String, at: Vector2, high_: float) -> void:
		var s := Stand.new()
		s.text = text_
		s.position = at.round()
		s.high = high_
		s.z_index = 14
		parent.add_child(s)

	func _process(_dt: float) -> void:
		if Game.now() - born > LONG:
			Council.Spark.burst(get_parent(), position, high + 26.0, 4, 12)
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := clampf(float(Game.now() - born) / LONG, 0.0, 1.0)
		for i in text.length():
			Council.letter(self, text[i], 1, true, Vector2((i - (text.length() - 1) / 2.0) * (Word.WIDE + 3.0 * minf(1.0, k * 4.0)), -high - 26.0 * k * (2.0 - k)))


# ---- of stone, of light

class Chip extends Sprite2D:
	## A bit of a word. It flies, hops once, and lies there.
	var from := Vector2.ZERO
	var out := Vector2.ZERO
	var top := 0.0
	var born := Game.now()
	var kind := 0
	var long := 480

	static func burst(parent: Node, at: Vector2, high: float, many: int, far := 26.0) -> void:
		for i in many:
			var c := Chip.new()
			Council.dress(c, "chip", Vector2i(12, 12), Vector2i(6, 6))
			c.kind = randi() % 4
			c.from = at + Vector2(randf_range(-8, 8), 0)
			c.top = high
			c.out = Lesson.toward(TAU * (i + randf()) / many) * far * randf_range(0.5, 1.15)
			c.long = randi_range(330, 520)
			c.position = at + Vector2(0, -high)
			c.add_to_group("chips")
			parent.add_child(c)

	static func puff(parent: Node, at: Vector2, late := 0) -> void:
		Wattle.dust(parent, at, 0, late)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := clampf(float(ms) / long, 0.0, 1.0)
		var b := clampf((ms - long) / 150.0, 0.0, 1.0)
		position = (from + out * (k + 0.16 * b) + Vector2(0, -top * (1.0 - k * k) - 40.0 * k * (1.0 - k) - 14.0 * b * (1.0 - b))).round()
		frame = kind * 4 + (ms / 60 % 4 if k < 1.0 else kind)
		z_index = 12 if k < 1.0 else -2
		if ms > long + 900:
			visible = ms / 60 % 2 == 0
		if ms > long + 1300:
			queue_free()


class Spark extends Sprite2D:
	## It goes up and out.
	var from := Vector2.ZERO
	var out := Vector2.ZERO
	var up_ := 30.0
	var born := Game.now()
	var long := 500
	var row := 0

	static func burst(parent: Node, at: Vector2, high: float, row_: int, many: int, far := 26.0) -> void:
		for i in many:
			var s := Spark.new()
			Council.dress(s, "spark", Vector2i(11, 11), Vector2i(5, 5))
			s.row = row_
			s.from = at + Vector2(0, -high)
			s.out = Vector2.from_angle(TAU * (i + randf() * 0.7) / many) * far * randf_range(0.5, 1.2)
			s.up_ = randf_range(6, 26)
			s.long = randi_range(380, 680)
			s.position = s.from.round()
			s.z_index = 13
			parent.add_child(s)

	func _process(_dt: float) -> void:
		var k := float(Game.now() - born) / long
		if k >= 1.0:
			queue_free()
			return
		position = (from + out * k * (2.0 - k) + Vector2(0, -up_ * k * k)).round()
		frame = row * 3 + mini(2, int(k * 3.0))


class Flight extends Node2D:
	## He is all light, and flies to his chair.
	const LONG := 820                                  # ms
	const MANY := 15
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var row := 0
	var born := Game.now()
	var sheet := Game.tex(SHEET % "spark")

	static func goes(parent: Node, from_: Vector2, to_: Vector2, row_: int) -> Flight:
		var f := Flight.new()
		f.from = from_
		f.to = to_
		f.row = row_
		f.z_index = 14
		parent.add_child(f)
		return f

	func _process(_dt: float) -> void:
		if Game.now() - born > LONG:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		for i in MANY:
			var k := clampf((ms - i * 24) / float(LONG - MANY * 24), 0.0, 1.0)
			if k <= 0.0 and i > 8 or k >= 1.0:
				continue
			var e := k * k * (3.0 - 2.0 * k)
			var p := from.lerp(to, e) + Vector2(6.0 * sin(i * 2.1 + ms * 0.012), -42.0 - 50.0 * k * (1.0 - k) * 4.0 * 0.6 + (24.0 - i * 3.4) * (1.0 - e) + 4.0 * cos(i * 1.7 + ms * 0.01))
			draw_texture_rect_region(sheet, Rect2((p - Vector2(5, 5)).round(), Vector2(11, 11)), Rect2(11 * (0 if i < 5 else 1 if i < 10 else 2), 11 * row, 11, 11))


class Lantern extends Sprite2D:
	## Let go of, as they do on the last evening of the year. Up it goes, and gets small.
	const LONG := 4600                                 # ms
	var from := Vector2.ZERO
	var born := Game.now()
	var row := 0

	static func rises(parent: Node, at: Vector2, row_: int, late := 0) -> Lantern:
		var l := Lantern.new()
		Council.dress(l, "lantern", Vector2i(22, 28), Vector2i(11, 14))
		l.from = at
		l.row = row_
		l.born += late
		l.visible = false
		l.z_index = 20
		l.add_to_group("lanterns")
		parent.add_child(l)
		return l

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		var k := float(ms) / LONG
		if k >= 1.0:
			queue_free()
			return
		visible = true
		var middle := (120.0 - from.x) * 0.45 * k      # they come nearer to each other
		position = (from + Vector2(middle + 5.0 * sin(ms * 0.0016 + row), -(from.y + 30.0) * k * (0.35 + 0.65 * k))).round()
		frame = row * 6 + (0 if k < 0.45 else 2 if k < 0.75 else 4) + ms / 210 % 2


# ---- Tunnels

class Shaft extends Sprite2D:
	## Where he has broken through the road. It stays open; and as long as he is below there is light in it, and a ladder: that is, one can go in.
	const IN := Vector2(17, 11)
	const SHUTS := 240                                 # ms
	var born := Game.now()
	var lit := false
	var shuts := -1

	static func opens(parent: Node, at: Vector2) -> Shaft:
		var s := Shaft.new()
		Council.dress(s, "shaft", Vector2i(48, 34), Vector2i(24, 17))
		s.position = at.round()
		s.z_index = -4
		s.add_to_group("shafts")
		parent.add_child(s)
		Council.Chip.burst(parent, at, 4.0, 6, 22.0)
		Council.Chip.puff(parent, at)
		return s

	func holds(p: Vector2) -> bool:
		return shuts < 0 and ((p - position) / IN).length() <= 1.0

	func goes() -> void:
		if shuts < 0:
			shuts = Game.now()

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if shuts >= 0:
			var k := Game.now() - shuts
			if k > SHUTS:
				queue_free()
			else:
				frame = 2 - mini(2, k / 80)
			return
		frame = mini(2, ms / 70) if ms < 210 else 4 + ms / 150 % 2 if lit else 3


class Mound extends Sprite2D:
	## He is under it.
	static func runs(parent: Node, at: Vector2) -> Mound:
		var m := Mound.new()
		Council.dress(m, "mound", Vector2i(30, 22), Vector2i(15, 16))
		m.position = at.round()
		parent.add_child(m)
		return m

	func _process(_dt: float) -> void:
		frame = Game.now() / 75 % 3


# ---- Marsh

class Reed extends Actor:
	## A clump of it. A wave that meets it breaks there; and he can cut it himself, by mistake.
	var born := Game.now()
	var cut := false
	var bent := 0                                      # until then a wave leans on it
	var ebbs := -1

	static func grows(parent: Node, at: Vector2) -> Reed:
		var r := Reed.new()
		r.position = at.round()
		r.add_to_group("reeds")
		parent.add_child(r)
		return r

	func _ready() -> void:
		sprite = Council.picture("reed", Vector2i(48, 42), Vector2i(20, 38))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 10.0
		add_to_group("foe")

	func take_hit(_dmg: int, _at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if cut or ebbs >= 0 or Game.now() - born < 300:
			return
		cut = true
		remove_from_group("foe")
		Council.Spark.burst(get_parent(), position, 14.0, 2, 5, 16.0)

	func goes() -> void:
		if ebbs < 0:
			ebbs = Game.now()
			if is_in_group("foe"):
				remove_from_group("foe")

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var up_ := clampf(ms / 420.0, 0.0, 1.0) if ebbs < 0 else 1.0 - clampf((Game.now() - ebbs) / 420.0, 0.0, 1.0)
		if ebbs >= 0 and up_ <= 0.0:
			queue_free()
			return
		sink(roundf(36.0 * (1.0 - up_)))               # out of the water, and back into it
		sprite.frame = 4 if cut else 3 if Game.now() < bent else [0, 1, 2, 1][posmod(ms / 190 + int(position.x), 4)]


class Tide extends Node2D:
	## A wave, from one kerb to the other. It breaks where it meets a clump of reeds, and behind that the water is still.
	const FAST := 124.0                                # px a second
	const RISES := 720                                 # ms
	const HIGH := 16.0                                 # a row of it
	const ROWS := 13
	const DEEP := 32.0                                 # px: from its crest back
	const LEE := 14.0                                  # px: so far to either side of its middle a clump shelters
	var it: HollowVanguard
	var way := 1                                       # to the right, or to the left
	var x := 0.0
	var born := Game.now()
	var runs: Array[bool] = []
	var mark := Boss.Marker.new()
	var broken: Array = []                             # clumps that it has met
	var off := false

	static func comes(it_: HollowVanguard, way_: int) -> Tide:
		var w := Tide.new()
		w.it = it_
		w.way = way_
		w.x = WEST - 4.0 if way_ > 0 else EAST + 4.0
		w.z_index = -2
		w.add_to_group("tides")
		it_.get_parent().add_child(w)
		return w

	static func row(y: float) -> int:
		return int(floor((y - END) / HIGH))

	func _ready() -> void:
		runs.resize(ROWS)
		runs.fill(true)
		add_child(mark)
		mark.mark(Vector2(WEST + 17.0 if way > 0 else EAST - 17.0, END), 17.0, Vector2(0, 204))

	func over() -> bool:
		return x > EAST + 40.0 if way > 0 else x < WEST - 40.0

	func holds(p: Vector2) -> bool:
		var i := row(p.y)
		var back := (x - p.x) * way
		return i >= 0 and i < ROWS and runs[i] and back >= -3.0 and back <= DEEP

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		mark.progress = clampf(float(ms) / RISES, 0.0, 1.0)
		queue_redraw()
		if ms < RISES:
			return
		if mark.landed_at < 0:
			mark.land()
		x += FAST * way * dt
		for r: Reed in get_tree().get_nodes_in_group("reeds"):
			if r in broken or r.ebbs >= 0 or (x - r.position.x) * way < -4.0:
				continue
			broken.append(r)
			if r.cut:
				continue
			r.bent = Game.now() + 380
			Council.Foam.plays(get_parent(), r.position + Vector2(-8 * way, 2))
			for i in ROWS:
				if absf(END + HIGH * (i + 0.5) - r.position.y) < LEE + 1.0:
					runs[i] = false
		var hero := Lesson.hero_of(self)
		if hero and holds(hero.global_position) and not off:
			it.hurts(hero, "wave", hero.global_position - Vector2(way * 8.0, 0))
		if over():
			queue_free()

	func calls_off() -> void:
		off = true
		queue_free()

	func _draw() -> void:
		var ms := Game.now() - born
		var up_ := clampf(float(ms) / RISES, 0.0, 1.0)
		var f := ms / STEP % 4
		var cell := 0 if way > 0 else 1
		var left := roundf(x) - (34.0 if way > 0 else 14.0)
		if ms < RISES:                                 # it draws itself up at the kerb
			left -= roundf((1.0 - up_) * 26.0) * way
		var waves := Game.tex(SHEET % "wave")
		var ends := Game.tex(SHEET % "crest")
		for i in ROWS:
			if not runs[i]:
				continue
			var y := END + HIGH * i
			_cut(waves, left, y, f, cell * 48 + (i * 16) % 48)
			if i > 0 and not runs[i - 1]:
				_cut(ends, left, y - HIGH, f, cell * 16)
			if i < ROWS - 1 and not runs[i + 1]:
				_cut(ends, left, y + HIGH, 4 + f, cell * 16)

	func _cut(tex: Texture2D, left: float, y: float, col: int, top: int) -> void:
		## Only what is on the road, between its kerbs.
		var a := maxf(left, WEST)
		var b := minf(left + 48.0, EAST)
		if b > a:
			draw_texture_rect_region(tex, Rect2(a, y, b - a, 16), Rect2(col * 48 + a - left, top, b - a, 16))


class Foam extends Sprite2D:
	var born := Game.now()

	static func plays(parent: Node, at: Vector2) -> void:
		var f := Foam.new()
		Council.dress(f, "foam", Vector2i(32, 30), Vector2i(16, 24))
		f.position = at.round()
		parent.add_child(f)

	func _process(_dt: float) -> void:
		frame = mini(4, (Game.now() - born) / 75)
		if Game.now() - born > 375:
			queue_free()


# ---- Treaty

class Border extends Node2D:
	## A line across the road that nobody may cross. It burns; and whoever crosses it all the same has broken the treaty.
	const HALF := 17.0
	const GROWS := 520                                 # ms
	const GOES := 260
	var it: HollowVanguard
	var born := Game.now()
	var went := -1
	var rows: Array[Flames] = []
	var posts: Array[Sprite2D] = []
	var mark := Boss.Marker.new()

	static func drawn(it_: HollowVanguard, y: float) -> Border:
		var b := Border.new()
		b.it = it_
		b.position = Vector2(0, y)
		b.add_to_group("borders")
		it_.get_parent().add_child(b)
		return b

	func _ready() -> void:
		mark.z_index = -1
		add_child(mark)
		mark.mark(Vector2(WEST, 0), HALF, Vector2(160, 0))
		mark.lean = 1.0                                # (34 px of the picture: as deep as its flames stand)
		for i in 2:
			var f := Flames.new()
			f.position = Vector2(0, position.y + (-7.0 if i == 0 else 10.0))
			f.shift = 0.0 if i == 0 else 9.0
			f.of = self
			get_parent().add_child.call_deferred(f)
			rows.append(f)
			var p := Council.picture("post", Vector2i(18, 42), Vector2i(9, 39))
			p.position = Vector2(WEST - 3.0 if i == 0 else EAST + 3.0, position.y + 4.0)
			get_parent().add_child.call_deferred(p)
			posts.append(p)

	func burns() -> bool:
		return went < 0 and Game.now() - born >= GROWS

	func holds(p: Vector2) -> bool:
		return absf(p.y - position.y) <= HALF

	func goes(broken := false) -> void:
		if went >= 0:
			return
		went = Game.now()
		if broken:
			for p in posts:
				p.frame = 1
				Council.Chip.puff(get_parent(), p.position)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		mark.progress = clampf(float(ms) / GROWS, 0.0, 1.0)
		if ms >= GROWS and mark.landed_at < 0:
			mark.land()
		if went >= 0 and Game.now() - went > GOES + 700:
			for n in posts:
				n.queue_free()
			queue_free()

	func _exit_tree() -> void:
		for n in rows + posts:                         # (without a type: some of them may be gone)
			if is_instance_valid(n):
				n.queue_free()


class Flames extends Node2D:
	## A row of them.
	var of: Border
	var shift := 0.0
	var sheet := Game.tex(SHEET % "border")

	func _process(_dt: float) -> void:
		if not is_instance_valid(of) or of.went >= 0 and Game.now() - of.went > Border.GOES:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - of.born
		var x := WEST + 9.0 + shift
		var i := 0
		while x < EAST - 4.0:
			var up_ := clampf((ms - 60.0 - absf(x - 120.0) * 3.4) / 160.0, 0.0, 1.0)              # from the middle to the kerbs
			if of.went >= 0:
				up_ = 1.0 - clampf((Game.now() - of.went) / float(Border.GOES), 0.0, 1.0)
			var h := roundf(32.0 * up_)
			if h > 4.0:
				draw_texture_rect_region(sheet, Rect2(x - 9.0, 4.0 - h, 18, h), Rect2(18 * ((Game.now() / 95 + i * 3) % 4), 0, 18, h))
			x += 18.0
			i += 1


class Wolf extends Sprite2D:
	## One of the pack. It runs across the road along its mark, and bites.
	const FAST := 236.0                                # px a second
	const WARNS := 760                                 # ms
	const HALF := 17.0
	var it: HollowVanguard
	var way := 1
	var born := Game.now()
	var x := 0.0
	var row := 0
	var bitten := false
	var mark := Boss.Marker.new()
	var shade := Actor.make_shadow(Vector2i(27, 7))

	static func runs(it_: HollowVanguard, y: float, way_: int, late := 0) -> Wolf:
		var w := Wolf.new()
		w.it = it_
		w.way = way_
		w.born += late
		w.position = Vector2(WEST - 8.0 if way_ > 0 else EAST + 8.0, roundf(y))
		w.add_to_group("wolves")
		it_.get_parent().add_child(w)
		return w

	func _ready() -> void:
		var foe: Dictionary = Game.data("enemies/shadows.json")["gloom-wolf"]
		texture = Game.tex(foe["sheet"])
		hframes = texture.get_width() / int(foe["cell"])
		vframes = texture.get_height() / int(foe["cell"])
		centered = false
		offset = -Vector2(foe["anchor"][0], foe["anchor"][1])
		row = int(foe["anims"]["run"][0])
		visible = false
		add_child(shade)
		shade.show_behind_parent = true
		mark.z_index = -1
		mark.visible = false
		get_parent().add_child.call_deferred(mark)

	func _exit_tree() -> void:
		if is_instance_valid(mark):
			mark.queue_free()

	func calls_off() -> void:
		queue_free()

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		if mark.landed_at < 0 and not mark.visible:
			mark.mark(Vector2(WEST if way > 0 else EAST, position.y), HALF, Vector2(160 * way, 0))
			visible = true
		mark.progress = clampf(float(ms) / WARNS, 0.0, 1.0)
		frame = (row + (0 if way > 0 else 4)) * hframes + (ms / 80 % 6 if ms >= WARNS else 0)
		if ms < WARNS:
			return
		if mark.landed_at < 0:
			mark.land()
		position.x += FAST * way * dt
		var hero := Lesson.hero_of(self)
		if hero and not bitten and absf(hero.global_position.x - position.x) <= 18.0 and absf(hero.global_position.y - position.y) <= HALF * FLAT and it.hurts(hero, "wolf", position):
			bitten = true
		if position.x < WEST - 24.0 or position.x > EAST + 24.0:
			queue_free()


# ---- We Need No One

class Block extends Actor:
	## A letter of it. It breaks, blow by blow.
	const STANDS := {"N": 5, "O": 5, "E": 2}           # so many it takes; that E is loose
	var ch := "N"
	var left := 5
	var wall: Wall
	var gone := -1
	var golden := false

	func _ready() -> void:
		left = STANDS[ch]
		sprite = Council.picture("wall", Vector2i(36, 50), Vector2i(18, 46))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 16.0

	func nearest(from: Vector2) -> Vector2:
		return Vector2(clampf(from.x, position.x - 14.0, position.x + 14.0), position.y)

	func take_hit(dmg: int, _at: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if left <= 0 or golden:
			return
		left -= 2 if dmg >= 17 else 1
		flash_until = Game.now() + 66
		Game.shake(tier.get("shake_px", 1), 100)
		Council.Chip.burst(get_parent(), position, 20.0, 2, 16.0)
		if left <= 0:
			falls()
			wall.lost(self)

	func falls() -> void:
		left = 0
		gone = Game.now()
		if is_in_group("foe"):
			remove_from_group("foe")
		Council.Chip.burst(get_parent(), position, 24.0, 8, 26.0)
		Council.Chip.puff(get_parent(), position)

	func _process(_dt: float) -> void:
		sprite.material.set_shader_parameter("amount", 1.0 if Game.now() < flash_until else 0.0)
		var row := "NOE".find(ch)
		var k := 4 if golden else 3 if left <= 0 else 2 if left <= 1 else 1 if left < STANDS[ch] or ch == "E" else 0
		sprite.frame = row * 5 + k
		if left <= 0:
			z_index = -2
			visible = Game.now() - gone < 900 or Game.now() / 60 % 2 == 0
			if Game.now() - gone > 1300:
				queue_free()


class Wall extends Node2D:
	## NO ONE, from kerb to kerb, and it comes down the road. Every letter of it can be broken, and there is a gap; but whoever strikes off only the last one has changed what it says.
	const TEXT := "NOONE"
	const WARNS := 760                                 # ms
	const DROPS := 170
	const FAST := [31.0, 36.0]                         # px a second
	var it: HollowVanguard
	var born := Game.now()
	var y := 136.0
	var blocks: Array[Block] = []
	var mark := Boss.Marker.new()
	var over := false
	var noon_at := -1
	var fast := 31.0
	var grinds := 0

	static func comes(it_: HollowVanguard, y_: float) -> Wall:
		var w := Wall.new()
		w.it = it_
		w.y = y_
		w.fast = FAST[int(it_.who >= 4)]
		w.add_to_group("walls")
		it_.get_parent().add_child(w)
		return w

	func _ready() -> void:
		mark.z_index = -1
		add_child(mark)
		mark.mark(Vector2(WEST, y - 3.0), 17.0, Vector2(160, 0))
		for i in TEXT.length():
			var b := Block.new()
			b.ch = TEXT[i]
			b.wall = self
			b.position = Vector2(WEST + 16.0 + 32.0 * i, y)
			b.visible = false
			get_parent().add_child.call_deferred(b)
			blocks.append(b)

	func whole() -> Array:
		return blocks.filter(func(b: Variant) -> bool: return is_instance_valid(b) and b.left > 0)

	func lost(b: Block) -> void:
		if b.ch == "E" and whole().size() == 4:        # N-O-O-N
			noon_at = Game.now()
			for o: Block in whole():
				o.golden = true
				o.remove_from_group("foe")
			it.at_noon(Vector2(104, y), "")

	func calls_off() -> void:
		if noon_at >= 0:                               # (it stands there a moment longer, all of light)
			return
		over = true
		for b: Block in whole():
			b.falls()
		queue_free()

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		mark.progress = clampf(float(ms) / WARNS, 0.0, 1.0)
		if ms < WARNS - DROPS:
			return
		var hero := Lesson.hero_of(self)
		var down := roundf(110.0 * clampf(1.0 - float(ms - WARNS + DROPS) / DROPS, 0.0, 1.0))
		if mark.landed_at < 0:
			for b in blocks:
				b.visible = true
				b.sprite.position.y = -down
				b.z_index = 8
			if ms < WARNS:
				return
			mark.land()
			Game.shake(5, 260)
			for b in blocks:
				b.z_index = 0
				b.add_to_group("foe")
				Council.Chip.puff(get_parent(), b.position)
			if hero and mark.holds(hero.global_position):
				it.hurts(hero, "wall", hero.global_position + Vector2(0, -6))
			return
		if noon_at >= 0:
			if Game.now() - noon_at > 900:
				for b: Block in whole():
					Council.Spark.burst(get_parent(), b.position, 24.0, 4, 6)
					b.queue_free()
				over = true
				queue_free()
			return
		if ms < WARNS + 350:
			return
		y += fast * dt
		for b: Block in whole():
			b.position.y = roundf(y)
			if hero and absf(hero.global_position.x - b.position.x) <= 17.0 and hero.global_position.y - y > -9.0 and hero.global_position.y - y < 9.0:
				it.hurts(hero, "wall", hero.global_position + Vector2(0, -6))
		if Game.now() - grinds > 260:
			grinds = Game.now()
			for b: Block in whole():
				if randf() < 0.4:
					Council.Chip.puff(get_parent(), b.position + Vector2(randf_range(-12, 12), 2))
		if y > 298.0 or whole().is_empty():
			calls_off()


# ---- ...

class Old extends Sprite2D:
	## Ithiel, seventy years later.
	const CELL := Vector2i(64, 56)
	var goal := Vector2.ZERO
	var fast := 120.0
	var faces := 3                                     # down, left, right, up
	var waits := false                                 # for him who goes with him: he looks round
	var walked := 0.0

	static func comes(parent: Node, from: Vector2, to: Vector2) -> Old:
		var o := Old.new()
		o.texture = Game.tex("companions/ithiel.png")
		o.hframes = o.texture.get_width() / CELL.x
		o.vframes = o.texture.get_height() / CELL.y
		o.centered = false
		o.offset = Vector2(-32, -46)
		o.position = from
		o.goal = to
		var shade := Actor.make_shadow(Vector2i(19, 5))
		shade.show_behind_parent = true
		o.add_child(shade)
		o.add_to_group("old")
		parent.add_child(o)
		return o

	func _physics_process(dt: float) -> void:
		var way := goal - position
		if way.length() > 0.5:
			position = position.move_toward(goal, fast * dt)
			walked += fast * dt
			frame = (4 + (1 if way.x < 0.0 else 2) if absf(way.x) > absf(way.y) * 1.5 else 4 + (3 if way.y < 0.0 else 0)) * hframes + int(walked / 7.0) % 8
		else:
			position = goal
			frame = (0 if waits else faces) * hframes + Game.now() / 140 % 10


class Slab extends Node2D:
	## A NO as wide as the road. It shows where it will lie; and in its O one can stand, and between the strokes of its N.
	const X := [81.0, 157.0]                           # the middle of the N, and of the O
	const WARNS := 1360                                # ms
	const DROPS := 190
	const LIES := 820
	const GOES := 270
	const A := 38.0                                    # half as wide as one of them (things.py, `giant` and `cut`),
	const B := 23.56                                   # half as deep in the picture,
	const S := 19.0                                    # and as wide are its strokes
	var it: HollowVanguard
	var born := Game.now()
	var landed := false
	var two: Array[Sprite2D] = []
	var stays := false                                 # it doesn't crumble,
	var turns_at := -1                                 # its two letters change places

	static func falls(it_: HollowVanguard, y: float) -> Slab:
		var s := Slab.new()
		s.it = it_
		s.position = Vector2(0, roundf(y))
		s.add_to_group("slabs")
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		for i in 2:
			var l := Council.picture("giant", Vector2i(88, 66), Vector2i(44, 28))
			l.position.x = X[i]
			l.z_index = -3
			add_child(l)
			two.append(l)

	static func on_it(i: int, p: Vector2) -> bool:
		## Whether that place, seen from the letter's middle, is on it.
		var u := p.x
		var v := -p.y
		if absf(u) > A or absf(v) > B:
			return false
		if i == 0:
			return absf(u) > A - S or absf(u + (A - S / 2.0) * v / B) < 0.66 * S
		return pow(absf(u) / A, 2.6) + pow(absf(v) / B, 2.6) <= 1.0 and pow(absf(u) / (A - S), 2.3) + pow(absf(v) / (B - S * FLAT), 2.3) > 1.0

	func holds(p: Vector2) -> bool:
		return on_it(0, p - position - Vector2(X[0], 0)) or on_it(1, p - position - Vector2(X[1], 0))

	func there() -> bool:
		## One has to look out for it still.
		return Game.now() - born < WARNS + 260

	func calls_off() -> void:
		queue_free()

	func turns() -> void:
		## NO: ON.
		turns_at = Game.now()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if turns_at >= 0:
			_turned(Game.now() - turns_at)
			return
		if ms < WARNS:
			var k := mini(3, ms * 4 / WARNS)
			var down := WARNS - ms < DROPS
			for i in 2:
				two[i].frame = i * 10 + (5 if down else k)
				two[i].z_index = 20 if down else -3
				two[i].position.y = -roundf(150.0 * (WARNS - ms) / DROPS) if down else 0.0
			return
		if not landed:
			landed = true
			for i in 2:
				two[i].position.y = 0.0
				two[i].z_index = -3
				for n in 4:
					Council.Chip.puff(get_parent(), position + Vector2(X[i] + [-34, 34, -30, 30][n], [-16, -14, 20, 18][n]))
			Game.shake(6, 300)
			var hero := Lesson.hero_of(self)
			if hero and holds(hero.global_position):
				it.hurts(hero, "giant", hero.global_position + Vector2(0, -6))
		var on := ms - WARNS
		for i in 2:
			two[i].frame = i * 10 + (4 if on < 60 else 5 if on < LIES or stays else mini(8, 6 + (on - LIES) / 90))
		if on > LIES + GOES and not stays:
			queue_free()

	func _turned(ms: int) -> void:
		## They get up, go round each other, and lie down again, and are of light.
		var k := clampf(ms / 900.0, 0.0, 1.0)
		var e := k * k * (3.0 - 2.0 * k)
		for i in 2:
			var a: float = X[i]
			var b: float = X[1 - i]
			two[i].position = Vector2(lerpf(a, b, e), -roundf(sin(e * PI) * (44.0 if i == 0 else 18.0))).round()
			two[i].z_index = (3 if i == 0 else 2) if k < 1.0 else -3
			two[i].frame = i * 10 + (5 if ms < 260 else 9)
