class_name Council
extends RefCounted
## What the fight with the Hollow Vanguard is made of (hollow_vanguard.gd; the pictures: art/src/handdrawn/hollow/things.py). A road of black stone into the dark, the land on both sides of it as far as one sees, and at the
## end of it, on a step, the six chairs of the Council.
## Ground: the road and the land, at night, under water, at noon. Figure: one of the six as he stands and walks. Seat: his chair, from which he hurls a word. Kerb: the lamp beside it. Word: NO is of stone, ON is of light.
## Pair: two words at Lio, and many more of them round him and all over the land, which come down at once; if the first two run into each other there is an ON in the middle (Light), or it is noon. Heckle: one at his heels.
## Rows: all of them say it, from edge to edge. Once, Stones, Sprout: the ground breaks up, and what flies out of it. Shaft, Mound, Cave: the dwarf's tunnels. Reed, Tide, Surge: the queen's marsh. Border, Pack: the chief's
## treaty. Wall, Block: the king's NO ONE, letter by letter. Slab: NO, NO, NO, from edge to edge. Flight, Lantern: what becomes of them. Chip, Spark: of stone, of light.

const SHEET := "enemies/hollow-vanguard-%s.png"
const PICTURES := ["seat", "road", "dome", "word", "chip", "wall", "giant", "shaft", "mound", "reed", "wave", "crest", "foam", "border", "post", "lamp", "glow", "lantern", "light", "spark", "rock", "crash", "quake"]
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const SIX := ["dwarf", "orc", "queen", "chief", "king", "elf"]           # as they spoke at the Council, and so they have the floor
const SEATS := [Vector2(268, 97), Vector2(-152, 97), Vector2(-90, 97), Vector2(330, 97), Vector2(-28, 97), Vector2(392, 97)]          # three on either side of the road
const LAMPS := [Vector2(238, 97), Vector2(-126, 97), Vector2(-64, 97), Vector2(300, 97), Vector2(-2, 97), Vector2(362, 97)]
const END := 104.0                                     # there the step begins on which they sit, and from there on up it is dark
const GOLD := Color8(0xFF, 0xC8, 0x4A)
const STONE := 26.0                                    # px over the ground: so far it breaks up where a stone of it comes down,
const QUAKE := 74.0                                    # and where one of them comes up, or down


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


static func on_the_road(p: Vector2, edge := 12.0) -> Vector2:
	## Or beside it: as near to there as somebody can stand.
	return p.clamp(Vector2(Stage.LEFT + edge, 110.0), Vector2(Stage.RIGHT - edge, 296.0))


static func on_land(p: Vector2, edge := 8.0) -> bool:
	return p.x >= Stage.LEFT + edge and p.x <= Stage.RIGHT - edge and p.y >= END + 8.0 and p.y <= 300.0


static func marker(on: Node, tone := Boss.Marker.RED) -> Boss.Marker:
	## Another red area on the ground (not up the step); it shows nothing yet.
	var m := Boss.Marker.new()
	m.visible = false
	m.tone = tone
	m.top = END
	m.z_index = -1
	m.z_as_relative = false
	on.add_child(m)
	return m


static func reds(on: Node) -> Rampart.Reds:
	var r := Rampart.Reds.new()
	r.top = END
	r.z_as_relative = false
	r.lies([], STONE)
	on.add_child(r)
	return r


static func crash(parent: Node, at: Vector2, late := 0) -> void:
	## A stone of it has come down there.
	Once.plays(parent, "crash", Vector2i(76, 62), Vector2i(38, 40), at, 66, 0, late)


static func cracks(parent: Node, at: Vector2) -> void:
	## And there he has gone through under it.
	Once.plays(parent, "crash", Vector2i(76, 62), Vector2i(38, 40), at, 190, 6)


static func quake(it: HollowVanguard, at: Vector2, stones := 0) -> void:
	## The ground breaks up, stone by stone, and some of them fly out and come down.
	Game.shake(6, 340)
	Once.plays(it.get_parent(), "quake", Vector2i(188, 138), Vector2i(94, 88), at, 74)
	for i in 5:
		Chip.puff(it.get_parent(), at + Lesson.toward(TAU * i / 5.0 + 0.35) * 58.0, 30 * i)
	if stones > 0:
		Stones.fly(it, at, stones)


class Ground extends Node2D:
	## The road, and the land on both sides of it. It is night; it can be under water, from the edges of the screen inwards; and for a moment it can be noon.
	const SIZE := Vector2(800, 400)
	const HALF := Stage.BROAD / 2.0
	const GROWS := 520                                 # ms: till it is noon everywhere
	const WANES := 620
	const FOAM := Color8(0x8C, 0xDC, 0xD2)
	const LIT := Color8(0xFF, 0xF4, 0xC8)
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
		var now_ := Vector2i(roundi(flood * 340.0), roundi(day() * 230.0))
		if now_ != shown:
			shown = now_
			queue_redraw()

	func _part(k: int, r: Rect2) -> void:
		draw_texture_rect_region(sheet, r, Rect2(r.position - Stage.PICTURE + Vector2(SIZE.x * k, 0), r.size))

	func _draw() -> void:
		var whole := Rect2(Stage.PICTURE, SIZE)
		var k := day()
		if k >= 1.0:
			_part(2, whole)
			return
		_part(1 if flood >= 1.0 else 0, whole)
		if flood > 0.0 and flood < 1.0:
			var beyond := Stage.LEFT - whole.position.x
			for y in range(int(whole.position.y), int(whole.end.y), 4):
				var w := clampf(roundf(flood * (HALF + 12.0) - 6.0 + 4.0 * sin(y * 0.21) + 3.0 * sin(y * 0.083 + 1.0)), 0.0, HALF)
				if w <= 0.0:
					continue
				_part(1, Rect2(whole.position.x, y, beyond + w, 4))
				_part(1, Rect2(Stage.RIGHT - w, y, beyond + w, 4))
				if w < HALF - 1.0:                     # its edge
					draw_rect(Rect2(Stage.LEFT + w - 2.0, y, 2, 4), FOAM)
					draw_rect(Rect2(Stage.RIGHT - w, y, 2, 4), FOAM)
		if k > 0.0:                                    # a circle of it, over the ground
			var r := k * k * (3.0 - 2.0 * k) * 900.0
			for y in range(int(whole.position.y), int(whole.end.y), 2):
				var up_ := (y + 1.0 - noon_at.y) / FLAT
				if absf(up_) >= r:
					continue
				var half := sqrt(r * r - up_ * up_)
				var a := maxf(roundf(noon_at.x - half), whole.position.x)
				var b := minf(roundf(noon_at.x + half), whole.end.x)
				if b > a:
					_part(2, Rect2(a, y, b - a, 2))
				for x: float in [a, b - 2.0]:
					if x > whole.position.x and x < whole.end.x - 2.0:
						draw_rect(Rect2(x, y, 2, 2), LIT)


class Figure extends Sprite2D:
	## One of the six while somebody else has the floor, out of the boss's own sheets: he stands there, turns round, and goes to his chair.
	const FAST := 122.0                                # px a second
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
			var before: Vector2 = SEATS[who] + Vector2(0, 7)
			var way := before - position
			if way.length() < 2.0:
				it.seats[who].sits()
				queue_free()
				return
			position = position.move_toward(before, FAST * dt)
			dir = Actor.dir8(way)
			act = "walk"
			f = t / 75 % 8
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
		Council.dress(s, "seat", Vector2i(72, 104), Vector2i(30, 96))
		s.position = SEATS[who_]
		s.add_to_group("chairs")
		parent.add_child(s)
		return s

	func sits(lit_ := false) -> void:
		does = SITS
		lit = lit_
		since = Game.now()
		Council.Chip.puff(get_parent(), position + Vector2(-10 if position.x > Stage.MIDDLE else 10, 2))

	func hurls() -> void:
		if does != EMPTY:
			does = HURLS
			since = Game.now()

	func mouth() -> Vector2:
		## On the ground, from where it flies (48 px over it).
		return position + Vector2(-16 if position.x > Stage.MIDDLE else 16, -2)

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
	## The lamp beside his chair, and its light on the ground before it.
	var who := 0
	var lit_at := -1
	var glow: Sprite2D

	static func stands(parent: Node, who_: int) -> Kerb:
		var l := Kerb.new()
		l.who = who_
		Council.dress(l, "lamp", Vector2i(16, 30), Vector2i(8, 27))
		l.position = LAMPS[who_]
		l.glow = Council.picture("glow", Vector2i(60, 38), Vector2i(30, 0))
		l.glow.position = Vector2(LAMPS[who_].x, END - 3.0)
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


# ---- what they hurl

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
	var bits := 7                                      # so many pieces it breaks into
	var ends := -1.0                                   # px: alone, and there it breaks, and they fly so far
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
		if over and ends >= 0.0:
			breaks(ends)

	func _draw() -> void:
		for i in text.length():
			var lean: int = [0, 1, 2, 1][(Game.now() / STEP + i) % 4]
			Council.letter(self, text[i], lean, light, Vector2((i - (text.length() - 1) / 2.0) * WIDE, -high - (i + Game.now() / STEP) % 2))

	func breaks(out := 26.0) -> void:
		## Of stone it is in pieces, of light it goes out.
		if is_queued_for_deletion():
			return
		if light:
			Council.Spark.burst(get_parent(), position, high, 4, 6)
		else:
			Council.Chip.burst(get_parent(), position, high, bits, out)
			if bits > 3:
				Council.Chip.puff(get_parent(), position)
		queue_free()


class Pair extends Node2D:
	## One on the left and one on the right hurl a word at him, each of them where he stands as it leaves; and all who say no hurl more of them, round him and all over the land. They come down in the same moment, and what they
	## strike is one red area. But if he hasn't moved, the first two run into each other over his head, and there it is gold: in the middle of N-O-N-O there is an ON. And sits the one on the right in the light already, he
	## hurls an ON: N-O-O-N. (One alone, in the light, throws him a lamp.)
	const FIRST := [1110, 990]                         # ms in the air
	const SECOND := [710, 630]
	const ONE := 18.0                                  # px: so near to each other, and they are one
	const R := 38.0                                    # over the ground: so wide each of them comes down
	const MEET := 24.0                                 # px over the ground
	const ROUND := 5                                   # so many round him, wherever he may run to,
	const MORE := [12, 15]                             # and with those so many in all;
	const BESIDE := 92.0                               # px: between any two of them there is a way
	var it: HollowVanguard
	var chairs: Array[Seat] = []
	var rest: Array = []                               # those who hurl the others: Seats, or he himself
	var words: Array[Word] = []
	var more: Array[Word] = []
	var at := Vector2.INF                              # there he stood when the first of them left
	var red: Rampart.Reds
	var gold: Boss.Marker
	var first := 0
	var second := 0
	var born := Game.now()
	var calls := false                                 # the one on the right leans back
	var one := false
	var landed_at := -1

	static func hurled(it_: HollowVanguard, chairs_: Array[Seat], rest_: Array = []) -> Pair:
		var p := Pair.new()
		p.it = it_
		p.chairs = chairs_
		p.rest = rest_
		p.first = FIRST[it_.half()]
		p.second = SECOND[it_.half()]
		p.add_to_group("hurls")
		it_.get_parent().add_child(p)
		return p

	func _ready() -> void:
		red = Council.reds(self)
		gold = Council.marker(self, GOLD)
		for i in chairs.size():
			words.append(null)
		chairs[0].hurls()
		for s: Node2D in rest:
			if s is Seat and not s in chairs:
				s.hurls()

	func calls_off() -> void:
		if landed_at < 0:
			for w in words + more:
				if is_instance_valid(w):
					w.breaks(14.0)
		queue_free()

	func leaves(i: int) -> int:
		## ms: then his is out.
		return Seat.BACK + (0 if i == 0 else first - second)

	func _physics_process(_dt: float) -> void:
		var hero := Lesson.hero_of(self)
		var ms := Game.now() - born
		if hero == null or is_queued_for_deletion():
			return
		if landed_at >= 0:
			if ms - landed_at > 150:
				queue_free()
			return
		if chairs.size() > 1 and not calls and ms >= leaves(1) - Seat.BACK:
			calls = true
			chairs[1].hurls()
		for i in chairs.size():
			if ms >= leaves(i) and words[i] == null:
				_out(i, hero, maxi(1, Seat.BACK + first - ms))
		var k := clampf(float(ms - Seat.BACK) / first, 0.0, 1.0)
		red.fill = k
		gold.progress = k
		if k >= 1.0:
			landed_at = ms
			_lands(hero)

	func _red(those: Array) -> void:
		var all: Array = []
		all.append_array(red.at)
		all.append_array(those)
		red.lies(all, R)

	func _out(i: int, hero: Hero, long: int) -> void:
		var here := Council.on_the_road(hero.global_position).round()
		words[i] = Word.flies(it.get_parent(), "ON" if chairs[i].lit else "NO", chairs[i].mouth(), here, long)
		if i == 1 and here.distance_to(at) <= ONE:     # beside each other: N-O N-O
			one = true
			here = ((here + at) / 2.0).round()
			var left := 0 if chairs[0].position.x < Stage.MIDDLE else 1
			for n in 2:
				words[n].to = here + Vector2(-Word.WIDE if n == left else Word.WIDE, 0)
				words[n].to_high = MEET
			red.without(at)
			gold.mark(here, Light.BURST)
			return
		if chairs[i].lit:
			gold.mark(here, Light.BURST)
		else:
			_red([here])
		if i == 0:
			at = here
			_others(long)

	func _others(long: int) -> void:
		if rest.is_empty():
			return
		var spots: Array[Vector2] = []
		var turn := randf() * TAU / ROUND
		for i in ROUND:
			var p := (at + Lesson.toward(turn + TAU * i / ROUND) * randf_range(90.0, 102.0)).round()
			if Council.on_land(p):
				spots.append(p)
		for t in 220:
			if spots.size() >= int(MORE[it.half()]):
				break
			var p := Vector2(randf_range(Stage.LEFT + 16.0, Stage.RIGHT - 16.0), randf_range(END + 24.0, END + 188.0)).round()
			if Lesson.far(p, at) >= BESIDE and spots.all(func(q: Vector2) -> bool: return Lesson.far(p, q) >= BESIDE):
				spots.append(p)
		for i in spots.size():
			var by: Node2D = rest[i % rest.size()]
			var w := Word.flies(it.get_parent(), "NO", by.mouth() if by is Seat else by.global_position, spots[i], long)
			w.from_high = 48.0 if by is Seat else 62.0
			w.arc = 18.0 + 8.0 * (i % 5)
			w.bits = 3
			more.append(w)
		_red(spots)

	func _lands(hero: Hero) -> void:
		for w in more:
			w.breaks()
		Game.shake(4 if not more.is_empty() else 2, 200)
		red.land()
		if red.holds(hero.global_position):
			it.hurts(hero, "no", red.nearest(hero.global_position))
		if not one:
			for w in words:
				if w.light:
					Light.comes(it.get_parent(), gold.position)
					w.queue_free()
				else:
					w.breaks()
			if gold.visible:
				gold.land()
			return
		var here := gold.position
		var noon := words[0].light != words[1].light
		gold.land()
		for w in words:
			w.queue_free()
		if noon:
			it.at_noon(here, "NOON")
			Council.Stand.up(it.get_parent(), "NOON", here, MEET)
			return
		for x: float in [-1.5, 1.5]:                   # the first and the last of them fall
			Council.Chip.burst(it.get_parent(), here + Vector2(x * Word.WIDE, 0), MEET, 5, 20.0)
		Light.comes(it.get_parent(), here)


class Heckle extends Node2D:
	## While one of them does what he has said, the others go on: a NO at Lio's heels, and another one beside him.
	var it: HollowVanguard
	var seat: Seat
	var beside := INF                                  # that way from him
	var p := Vector2.ZERO
	var word: Word
	var red: Boss.Marker
	var long := 700
	var born := Game.now()

	static func says(it_: HollowVanguard, seat_: Seat, beside_ := INF) -> Heckle:
		var o := Heckle.new()
		o.it = it_
		o.seat = seat_
		o.beside = beside_
		o.long = Pair.SECOND[it_.half()]
		o.add_to_group("heckles")
		it_.get_parent().add_child(o)
		seat_.hurls()
		return o

	func _ready() -> void:
		red = Council.marker(self)

	func calls_off() -> void:
		if is_instance_valid(word):
			word.breaks(14.0)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		var hero := Lesson.hero_of(self)
		if ms < Seat.BACK or hero == null or is_queued_for_deletion():
			return
		if red.landed_at >= 0:
			if not red.visible:
				queue_free()
			return
		if word == null:
			p = hero.global_position + hero.velocity.limit_length(76.0) * 0.12
			if beside != INF:
				p += Lesson.toward(beside) * 84.0
			p = Council.on_the_road(p).round()
			word = Word.flies(it.get_parent(), "NO", seat.mouth(), p, long)
			word.bits = 5
			red.mark(p, Pair.R)
		var k := clampf(float(ms - Seat.BACK) / long, 0.0, 1.0)
		red.progress = k
		if k < 1.0:
			return
		red.land()
		word.breaks()
		Game.shake(2, 130)
		if red.holds(hero.global_position):
			it.hurts(hero, "no", p)


class Rows extends Node2D:
	## WE SAID NO: row after row of it, down the land, from edge to edge; and there is one gap in it: before him who says nothing, or beside Lio when somebody has just got up and gone.
	const LANES := 960                                 # ms: so long one sees where
	const EVERY := 278
	const FALLS := 178.0                               # px a second
	const EACH := 27.0                                 # px from one to the next
	const TOP := 130.0
	const LOW := 298.0
	var it: HollowVanguard
	var gap := Vector2(178, 230)                       # from there to there
	var many := 3
	var born := Game.now()
	var out: Array[Row] = []
	var marks: Array[Boss.Marker] = []

	static func come(it_: HollowVanguard, gap_: Vector2, many_: int) -> Rows:
		var o := Rows.new()
		o.it = it_
		o.gap = gap_
		o.many = many_
		o.add_to_group("rows")
		it_.get_parent().add_child(o)
		return o

	func bands() -> Array:
		return [Vector2(Stage.LEFT, gap.x), Vector2(gap.y, Stage.RIGHT)]

	func _ready() -> void:
		for b: Vector2 in bands():
			var m := Council.marker(self)
			m.mark(Vector2((b.x + b.y) / 2.0, 124.0), (b.y - b.x) / 2.0, Vector2(0, 179))
			marks.append(m)

	func goes_by() -> bool:
		## There is little left of the land for the last of them.
		return Game.now() - born > LANES + EVERY * (many - 1) + 640

	func free_at(p: Vector2) -> bool:
		return p.x > gap.x and p.x < gap.y

	func calls_off() -> void:
		for r in out:
			if is_instance_valid(r):
				r.breaks(14.0)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		var hero := Lesson.hero_of(self)
		for m in marks:
			m.progress = clampf(float(ms) / LANES, 0.0, 1.0)
		if ms < LANES or hero == null or is_queued_for_deletion():
			return
		for m in marks:
			if m.landed_at < 0:
				m.land()
		for i in many:
			var on := ms - LANES - EVERY * i
			if on < 0:
				break
			if out.size() <= i:
				Game.shake(4, 220)
				var xs: Array[float] = []
				for b: Vector2 in bands():             # (from one end of it to the other)
					var n := maxi(1, roundi((b.y - b.x) / EACH) - i % 2)
					for k in n:
						xs.append(roundf(b.x + (k + 0.5) * (b.y - b.x) / n))
				out.append(Row.of(get_parent(), xs))
			var y := TOP + on / 1000.0 * FALLS
			if y < LOW + 8.0 and absf(hero.global_position.y - y) < 10.0 and not free_at(hero.global_position):
				it.hurts(hero, "no", hero.global_position + Vector2(0, -6))
			if is_instance_valid(out[i]) and not out[i].is_queued_for_deletion():
				out[i].goes(y)
		if out.size() == many and not is_instance_valid(out[-1]):
			queue_free()


class Row extends Node2D:
	## So many NOs beside each other.
	var xs: Array[float] = []
	var high := 40.0
	var shades := Node2D.new()

	static func of(parent: Node, xs_: Array[float]) -> Row:
		var r := Row.new()
		r.xs = xs_
		r.position = Vector2(0, Rows.TOP)
		var one := Actor.blob(27, 7)
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		r.shades.material = m
		r.shades.z_index = -1
		r.shades.draw.connect(func() -> void:
			for x in r.xs:
				r.shades.draw_texture(one, Vector2(x - 13.0, -3.0)))
		r.add_child(r.shades)
		r.add_to_group("volley")
		parent.add_child(r)
		return r

	func goes(y: float) -> void:
		position.y = roundf(minf(y, Rows.LOW))
		high = lerpf(40.0, 9.0, clampf((y - Rows.TOP) / (Rows.LOW - Rows.TOP), 0.0, 1.0))
		queue_redraw()
		if y >= Rows.LOW:
			breaks()

	func breaks(out := 26.0) -> void:
		if is_queued_for_deletion():
			return
		for x in xs:
			Council.Chip.burst(get_parent(), Vector2(x, position.y), high, 2, out)
		queue_free()

	func _draw() -> void:
		var t := Game.now() / STEP
		for x in xs:
			for i in 2:
				Council.letter(self, "NO"[i], [0, 1, 2, 1][(t + i) % 4], false, Vector2(x + (i - 0.5) * Word.WIDE, -high - (i + t) % 2))


class Light extends Node2D:
	## An ON that stands there, and a circle of light round it. Whoever is of the dark and steps into it is moved by it; then it is used up.
	const BURST := 62.0                                # px, over the ground, as it comes;
	const R := 43.0                                    # and then
	const COMES := 260                                 # ms
	const LASTS := 5200
	const GOES := 520
	var born := Game.now()
	var used := -1
	var disc := Council.picture("light", Vector2i(128, 84), Vector2i(64, 42))

	static func comes(parent: Node, at: Vector2) -> Light:
		for o: Light in parent.get_tree().get_nodes_in_group("lamps"):           # (two of them in one place are one)
			if Lesson.far(o.position, at) < R:
				o.remove_from_group("lamps")
				o.queue_free()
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

class Once extends Sprite2D:
	## A row of drawings, one after another, on the ground under everybody.
	var born := Game.now()
	var step := 66
	var first := 0

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, step_: int, first_ := 0, late := 0) -> void:
		at = at.round()
		if at.y < END + 2.0 or at.y > Stage.FOOT + 26.0:
			return
		var o := Once.new()
		Council.dress(o, name, cell, foot)
		o.position = at
		o.step = step_
		o.first = first_
		o.frame = first_
		o.born += late
		o.visible = late <= 0
		o.z_index = -2
		o.add_to_group("broken")
		parent.add_child(o)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		visible = true
		if first + ms / step >= hframes:
			queue_free()
		else:
			frame = first + ms / step


class Stones extends Node2D:
	## They fly out of it; each of them has its red ring, and breaks up the ground where it comes down.
	const FLIES := 740                                 # ms
	const NEAR := 104.0                                # px over the ground
	const FAR := 158.0
	var it: HollowVanguard
	var from := Vector2.ZERO
	var spots: Array[Vector2] = []
	var highs: Array[float] = []
	var red: Rampart.Reds
	var born := Game.now()
	var sheet := Game.tex(SHEET % "rock")

	static func fly(it_: HollowVanguard, from_: Vector2, many: int) -> Stones:
		var s := Stones.new()
		s.it = it_
		s.from = from_
		var turn := randf() * TAU
		for i in many:
			for t in 12:
				var p := (from_ + Lesson.toward(turn + TAU * (i + randf() * 0.6) / many) * randf_range(NEAR, FAR)).round()
				if Council.on_land(p) and s.spots.all(func(q: Vector2) -> bool: return Lesson.far(p, q) > 58.0):
					s.spots.append(p)
					s.highs.append(randf_range(62.0, 96.0))
					break
		s.z_index = 12
		s.add_to_group("stones")
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		red = Council.reds(self)
		red.lies(spots, STONE)

	func calls_off() -> void:
		if red.landed_at < 0:
			for p in spots:
				Council.Chip.burst(get_parent(), p, 30.0, 1, 10.0)
		queue_free()

	func _physics_process(_dt: float) -> void:
		if red.landed_at >= 0:
			if Game.now() - red.landed_at > 90:
				queue_free()
			return
		var k := clampf(float(Game.now() - born) / FLIES, 0.0, 1.0)
		red.fill = k
		queue_redraw()
		if k < 1.0:
			return
		red.land()
		Game.shake(3, 180)
		for p in spots:
			Council.crash(get_parent(), p)
		var hero := Lesson.hero_of(self)
		if hero and red.holds(hero.global_position):
			it.hurts(hero, "stone", red.nearest(hero.global_position))

	func _draw() -> void:
		var ms := Game.now() - born
		var k := clampf(float(ms) / FLIES, 0.0, 1.0)
		if red.landed_at >= 0:
			return
		for i in spots.size():
			var p := from.lerp(spots[i], k) + Vector2(0, -highs[i] * 4.0 * k * (1.0 - k))
			draw_texture_rect_region(sheet, Rect2((p - Vector2(11, 11)).round(), Vector2(22, 22)), Rect2((i % 3 * 4 + (ms / 66 + i) % 4) * 22, 0, 22, 22))


class Sprout extends Node2D:
	## A NO of stone shoots up out of the ground, and crumbles.
	const LONG := 300                                  # ms
	var born := Game.now()

	static func up(parent: Node, at: Vector2, late := 0) -> void:
		if not Council.on_land(at, -8.0):
			return
		var s := Sprout.new()
		s.position = at.round()
		s.born += late
		s.add_to_group("sprouts")
		parent.add_child(s)

	func _process(_dt: float) -> void:
		if Game.now() - born >= LONG:
			Council.Chip.burst(get_parent(), position, 9.0, 2, 16.0)
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		var n := 11 if ms < 34 else 19 if ms < 68 else 23
		var up_ := 0 if ms < 68 or ms > 130 else 3
		for i in 2:
			draw_texture_rect_region(Game.tex(SHEET % "word"), Rect2((7 if i else -7) - 13, -n - up_, 26, n), Rect2(i * 5 * 26, 0, 26, n))


class Chip extends Sprite2D:
	## A bit of a word. It flies, hops once, and lies there.
	var from := Vector2.ZERO
	var out := Vector2.ZERO
	var top := 0.0
	var born := Game.now()
	var kind := 0
	var long := 480

	static func burst(parent: Node, at: Vector2, high: float, many: int, far := 26.0, wide := 8.0) -> void:
		for i in many:
			var c := Chip.new()
			Council.dress(c, "chip", Vector2i(12, 12), Vector2i(6, 6))
			c.kind = randi() % 4
			c.from = at + Vector2(randf_range(-wide, wide), 0)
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
	## Where he has broken through. It stays open; and as long as he is below there is light in it, and a ladder: that is, one can go in.
	const IN := Vector2(19, 12)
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


class Cave extends Node2D:
	## His tunnel: wherever he has been the ground is red, and it falls in, from there to here, before he comes up.
	const APART := 24.0                                # px
	const EVERY := 26                                  # ms
	var it: HollowVanguard
	var last := Vector2.INF
	var red: Rampart.Reds
	var born := Game.now()
	var falls := -1                                    # then
	var fell := 0

	static func digs(it_: HollowVanguard) -> Cave:
		var c := Cave.new()
		c.it = it_
		c.add_to_group("caves")
		it_.get_parent().add_child(c)
		return c

	func _ready() -> void:
		red = Council.reds(self)

	func goes(p: Vector2) -> void:
		var hero := Lesson.hero_of(self)
		if last != Vector2.INF and Lesson.far(p, last) < APART:
			return
		last = p.round()                               # (not where Lio stands, and not where one climbs down to him)
		if hero and Lesson.far(last, hero.global_position) < 46.0 or get_tree().get_nodes_in_group("shafts").any(func(s: Shaft) -> bool: return s.shuts < 0 and Lesson.far(last, s.position) < 44.0):
			return
		var all: Array = []
		all.append_array(red.at)
		all.append(last)
		var fill := red.fill
		red.lies(all, STONE)
		red.fill = fill

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if red.at.is_empty():
			if falls >= 0:
				queue_free()
			return
		if red.landed_at < 0:
			red.fill = minf(0.7, (t - born) / 1000.0) if falls < 0 else 0.7 + 0.3 * clampf(1.0 - (falls - t) / 260.0, 0.0, 1.0)
			if falls < 0 or t < falls:
				return
			red.land()
			Game.shake(4, 260)
			var hero := Lesson.hero_of(self)
			if hero and red.holds(hero.global_position):
				it.hurts(hero, "stone", red.nearest(hero.global_position))
		while fell < red.at.size() and t >= falls + EVERY * fell:
			Council.crash(get_parent(), red.at[fell])
			fell += 1
		if fell >= red.at.size() and t - red.landed_at > 90:
			queue_free()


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
	## A wave, from one edge of the land or from the other. It breaks where it meets a clump of reeds, and right behind that the water is still; further on it closes again.
	const FAST := 178.0                                # px a second
	const RISES := 720                                 # ms
	const HIGH := 16.0                                 # a row of it
	const ROWS := 13
	const DEEP := 56.0                                 # px: from its crest back
	const LEE := 14.0                                  # px: so far to either side of its middle a clump shelters,
	const LONG := [84.0, 106.0]                        # and so far behind it: that is how long it takes the two rows of it to close again
	const CREST := [70.0, 25.0]                        # px: there it is in its picture
	var it: HollowVanguard
	var way := 1                                       # to the right, or to the left
	var x := 0.0
	var born := Game.now()
	var runs: Array[bool] = []
	var shut: Array[float] = []                        # px, along its way: there each row of it closes again, and before that there is none
	var met: Array = []                                # clumps
	var mark: Boss.Marker
	var shown := false

	static func comes(it_: HollowVanguard, way_: int, late := 0) -> Tide:
		var w := Tide.new()
		w.it = it_
		w.way = way_
		w.born += late
		w.x = Stage.LEFT - 10.0 if way_ > 0 else Stage.RIGHT + 10.0
		w.z_index = -2
		w.add_to_group("tides")
		it_.get_parent().add_child(w)
		return w

	static func row(y: float) -> int:
		return int(floor((y - END) / HIGH))

	func _ready() -> void:
		runs.resize(ROWS)
		runs.fill(true)
		shut.resize(ROWS)
		shut.fill(-INF)
		mark = Council.marker(self)

	func holds(p: Vector2) -> bool:
		var i := row(p.y)
		var back := (x - p.x) * way
		return i >= 0 and i < ROWS and runs[i] and back >= -6.0 and back <= DEEP and p.x * way >= shut[i]

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0 or is_queued_for_deletion():
			return
		if not shown:
			shown = true
			mark.mark(Vector2(Stage.LEFT + 20.0 if way > 0 else Stage.RIGHT - 20.0, END), 20.0, Vector2(0, 199))
		mark.progress = clampf(float(ms) / RISES, 0.0, 1.0)
		queue_redraw()
		if ms < RISES:
			return
		if mark.landed_at < 0:
			mark.land()
		x += FAST * way * dt
		for r: Reed in get_tree().get_nodes_in_group("reeds"):
			if r in met or r.ebbs >= 0 or (x - r.position.x) * way < -4.0:
				continue
			met.append(r)
			if r.cut:
				continue
			r.bent = Game.now() + 380
			Council.Foam.plays(get_parent(), r.position + Vector2(-8 * way, 2))
			for i in ROWS:
				var off := absf(END + HIGH * (i + 0.5) - r.position.y)
				if off < LEE + 1.0:
					runs[i] = false
					shut[i] = r.position.x * way + float(LONG[1 if off < HIGH / 2.0 else 0])
		for i in ROWS:
			if not runs[i] and x * way >= shut[i]:
				runs[i] = true
				Council.Foam.plays(get_parent(), Vector2(shut[i] * way, END + HIGH * i + 14.0))
		var hero := Lesson.hero_of(self)
		if hero and holds(hero.global_position):
			it.hurts(hero, "wave", hero.global_position - Vector2(way * 8.0, 0))
		if x > Stage.RIGHT + 90.0 if way > 0 else x < Stage.LEFT - 90.0:
			queue_free()

	func calls_off() -> void:
		queue_free()

	func _draw() -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		var i_ := 0 if way > 0 else 1
		var f := ms / STEP % 4
		var left: float = roundf(x) - CREST[i_] - roundf((1.0 - clampf(float(ms) / RISES, 0.0, 1.0)) * 18.0) * way             # it draws itself up at the edge
		var waves := Game.tex(SHEET % "wave")
		var ends := Game.tex(SHEET % "crest")
		for i in ROWS:
			if not runs[i]:
				continue
			var y := END + HIGH * i
			var off := clampf(shut[i] - (left if way > 0 else -left - 96.0), 0.0, 95.0)                                        # (behind the place where it has closed there is none)
			draw_texture_rect_region(waves, Rect2(left + (off if way > 0 else 0.0), y, 96.0 - off, 16), Rect2(f * 96 + (off if way > 0 else 0.0), i_ * 48 + (i * 16) % 48, 96.0 - off, 16))
			if i > 0 and not runs[i - 1]:
				draw_texture_rect_region(ends, Rect2(left, y - HIGH, 96, 16), Rect2(f * 96, i_ * 16, 96, 16))
			if i < ROWS - 1 and not runs[i + 1]:
				draw_texture_rect_region(ends, Rect2(left, y + HIGH, 96, 16), Rect2((4 + f) * 96, i_ * 16, 96, 16))


class Surge extends Node2D:
	## The sea, from both sides at once. There they run into each other, and nothing is left of them; and if somebody has stood his ground there, there is an ON.
	const BETWEEN := 20.0                              # px: so far to either side of it one can stand
	var it: HollowVanguard
	var meet := 120.0
	var born := Game.now()
	var meets := 0                                     # then
	var two: Array[Tide] = []
	var gold: Boss.Marker

	static func comes(it_: HollowVanguard, meet_: float) -> Surge:
		var s := Surge.new()
		s.it = it_
		s.meet = roundf(meet_)
		s.add_to_group("surges")
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		var ways := [(meet - Stage.LEFT) / Tide.FAST * 1000.0, (Stage.RIGHT - meet) / Tide.FAST * 1000.0]
		var long: float = maxf(ways[0], ways[1])
		meets = born + Tide.RISES + int(long)
		for i in 2:
			two.append(Tide.comes(it, 1 if i == 0 else -1, int(long - ways[i])))
		gold = Council.marker(self, GOLD)
		gold.mark(Vector2(meet, END), BETWEEN, Vector2(0, 199))

	func calls_off() -> void:
		for w in two:
			if is_instance_valid(w):
				w.calls_off()
		queue_free()

	func over() -> bool:
		return gold.landed_at >= 0

	func _physics_process(_dt: float) -> void:
		if over() or is_queued_for_deletion():
			if over() and not gold.visible:
				queue_free()
			return
		gold.progress = clampf(float(Game.now() - born) / (meets - born), 0.0, 1.0)
		if not (is_instance_valid(two[0]) and is_instance_valid(two[1])):
			queue_free()
			return
		if two[1].x - two[0].x > 2.0 * BETWEEN + 14.0:
			return
		gold.land()
		Game.shake(5, 280)
		for i in Tide.ROWS:
			if two[0].runs[i] or two[1].runs[i]:
				for d: float in [-18.0, 12.0]:
					Council.Foam.plays(get_parent(), Vector2(meet + d + i % 2 * 9, END + Tide.HIGH * i + 12.0))
		for w in two:
			w.queue_free()
		var hero := Lesson.hero_of(self)
		if hero and not hero.dead and it.inside == null and absf(hero.global_position.x - meet) <= BETWEEN:
			Light.comes(get_parent(), Vector2(meet, hero.global_position.y))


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
	## A line from edge to edge that nobody may cross. It burns; and whoever crosses it all the same has broken the treaty.
	const HALF := 24.0                                 # px of the picture: as deep as its flames stand
	const GROWS := 490                                 # ms
	const GOES := 260
	const ROWS := [-17.0, -5.0, 7.0, 19.0]             # px
	const POSTS := [-156.0, 4.0, 236.0, 396.0]
	var it: HollowVanguard
	var born := Game.now()
	var went := -1
	var rows: Array[Flames] = []
	var posts: Array[Sprite2D] = []
	var mark: Boss.Marker

	static func drawn(it_: HollowVanguard, y: float) -> Border:
		var b := Border.new()
		b.it = it_
		b.position = Vector2(0, roundf(y))
		b.add_to_group("borders")
		it_.get_parent().add_child(b)
		return b

	func _ready() -> void:
		mark = Council.marker(self)
		mark.mark(Vector2(Stage.LEFT, 0), HALF, Vector2(Stage.BROAD, 0))
		mark.top = -HALF
		mark.lean = 1.0
		for i in ROWS.size():
			var f := Flames.new()
			f.position = Vector2(0, position.y + ROWS[i])
			f.shift = i * 7 % 18
			f.turn = i
			f.of = self
			get_parent().add_child.call_deferred(f)
			rows.append(f)
		for x: float in POSTS:
			var p := Council.picture("post", Vector2i(18, 42), Vector2i(9, 39))
			p.position = Vector2(x, position.y + 8.0)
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
		if mark.landed_at < 0:
			mark.visible = false
		if broken:
			for p in posts:
				p.frame = 1
				Council.Chip.puff(get_parent(), p.position)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if went < 0:
			mark.progress = clampf(float(ms) / GROWS, 0.0, 1.0)
			if ms >= GROWS and mark.landed_at < 0:
				mark.land()
		elif Game.now() - went > GOES + (700 if posts[0].frame == 1 else 0):
			queue_free()

	func _exit_tree() -> void:
		for n in rows + posts:                         # (without a type: some of them may be gone)
			if is_instance_valid(n):
				n.queue_free()


class Flames extends Node2D:
	## A row of them.
	var of: Border
	var shift := 0.0
	var turn := 0
	var sheet := Game.tex(SHEET % "border")

	func _process(_dt: float) -> void:
		if not is_instance_valid(of) or of.went >= 0 and Game.now() - of.went > Border.GOES:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		if not is_instance_valid(of):
			return
		var ms := Game.now() - of.born
		var x := Stage.LEFT + 2.0 + shift
		var i := 0
		while x < Stage.RIGHT + 6.0:
			var up_ := clampf((ms - 40.0 - (x - Stage.LEFT) * 0.47) / 140.0, 0.0, 1.0)            # as he draws it
			if of.went >= 0:
				up_ = 1.0 - clampf((Game.now() - of.went) / float(Border.GOES), 0.0, 1.0)
			var h := roundf(32.0 * up_)
			if h > 4.0:
				draw_texture_rect_region(sheet, Rect2(x - 9.0, 4.0 - h, 18, h), Rect2(18 * ((Game.now() / 95 + i * 3 + turn) % 4), 0, 18, h))
			x += 18.0
			i += 1


class Pack extends Node2D:
	## Some of his wolves, close together. They run right across the land along their mark, and bite.
	const FAST := 320.0                                # px a second
	const WARNS := 730                                 # ms
	const HALF := 16.0                                 # px of the picture, up and down
	const THEY := [[0.0, -7.0], [22.0, 8.0], [50.0, -3.0], [74.0, 9.0]]          # so far behind the first of them, and beside him
	var it: HollowVanguard
	var way := 1
	var born := Game.now()
	var x := 0.0
	var y := 200.0
	var bitten := false
	var mark: Boss.Marker
	var shown := false
	var wolves: Array[Wolf] = []

	static func runs(it_: HollowVanguard, y_: float, way_: int, late := 0) -> Pack:
		var p := Pack.new()
		p.it = it_
		p.way = way_
		p.y = roundf(y_)
		p.x = Stage.LEFT - 20.0 if way_ > 0 else Stage.RIGHT + 20.0
		p.born += late
		p.add_to_group("wolves")
		it_.get_parent().add_child(p)
		return p

	func _ready() -> void:
		mark = Council.marker(self)
		for q: Array in THEY:
			var w := Wolf.new()
			w.of = self
			w.back = q[0]
			w.position = Vector2(x - q[0] * way, y + q[1])
			get_parent().add_child.call_deferred(w)
			wolves.append(w)

	func calls_off() -> void:
		queue_free()

	func _exit_tree() -> void:
		for w in wolves:
			if is_instance_valid(w):
				w.queue_free()

	func runs_now() -> bool:
		return Game.now() - born >= WARNS

	func holds(p: Vector2) -> bool:
		var back := (x - p.x) * way
		return back >= -18.0 and back <= 92.0 and absf(p.y - y) <= HALF

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0 or is_queued_for_deletion():
			return
		if not shown:
			shown = true
			mark.mark(Vector2(Stage.LEFT if way > 0 else Stage.RIGHT, y), HALF, Vector2(Stage.BROAD * way, 0))
			mark.lean = 1.0
		mark.progress = clampf(float(ms) / WARNS, 0.0, 1.0)
		if ms < WARNS:
			return
		if mark.landed_at < 0:
			mark.land()
		x += FAST * way * dt
		var hero := Lesson.hero_of(self)
		if hero and not bitten and holds(hero.global_position) and it.hurts(hero, "wolf", Vector2(hero.global_position.x - way * 10.0, y)):
			bitten = true
		if x > Stage.RIGHT + 110.0 if way > 0 else x < Stage.LEFT - 110.0:
			queue_free()


class Wolf extends Sprite2D:
	## One of them.
	var of: Pack
	var back := 0.0
	var run: Array = []
	var shade := Actor.make_shadow(Vector2i(27, 7))

	func _ready() -> void:
		var foe: Dictionary = Game.data("enemies/shadows.json")["gloom-wolf"]
		texture = Game.tex(foe["sheet"])
		hframes = texture.get_width() / int(foe["cell"])
		vframes = texture.get_height() / int(foe["cell"])
		centered = false
		offset = -Vector2(foe["anchor"][0], foe["anchor"][1])
		run = foe["anims"]["run"]
		add_child(shade)
		shade.show_behind_parent = true
		_process(0.0)

	func _process(_dt: float) -> void:
		if not is_instance_valid(of):
			queue_free()
			return
		var ms := Game.now() - of.born
		visible = ms >= 0
		position.x = roundf(of.x - back * of.way)
		frame = (int(run[0]) + (0 if of.way > 0 else 4)) * hframes + ((ms + int(back) * 5) / int(run[2]) % int(run[1]) if of.runs_now() else 0)


# ---- We Need No One

class Block extends Actor:
	## A letter of it, as broad as a house. It breaks, blow by blow.
	const STANDS := {"N": 4, "O": 4, "E": 2}           # so many it takes; that E is loose
	var ch := "N"
	var i := 0
	var left := 4
	var wall: Wall
	var down := false
	var gone := -1
	var golden := false

	func _ready() -> void:
		left = STANDS[ch]
		sprite = Council.picture("wall", Vector2i(132, 86), Vector2i(66, 80))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 26.0

	func nearest(from: Vector2) -> Vector2:
		return Vector2(clampf(from.x, position.x - Wall.BROAD / 2.0 + 5.0, position.x + Wall.BROAD / 2.0 - 5.0), position.y)

	func take_hit(dmg: int, at: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if left <= 0 or golden or not down:
			return
		var far := nearest(at).distance_to(at)         # (one blow strikes one letter, the nearest)
		if wall.whole().any(func(o: Block) -> bool: return o != self and o.nearest(at).distance_to(at) < far - 0.5):
			return
		left -= 2 if dmg >= 17 else 1
		flash_until = Game.now() + 66
		Game.shake(tier.get("shake_px", 1), 100)
		Council.Chip.burst(get_parent(), Vector2(nearest(at).x, position.y), 26.0, 3, 18.0)
		if left <= 0:
			falls()
			wall.lost(self)

	func falls() -> void:
		left = 0
		gone = Game.now()
		if is_in_group("foe"):
			remove_from_group("foe")
		for d: float in [-46.0, -16.0, 16.0, 46.0]:
			Council.Chip.burst(get_parent(), position + Vector2(d, 0), 34.0, 4, 28.0)
			Council.Chip.puff(get_parent(), position + Vector2(d, 0))

	func _process(_dt: float) -> void:
		sprite.material.set_shader_parameter("amount", 1.0 if Game.now() < flash_until else 0.0)
		var k := 4 if golden else 3 if left <= 0 else 2 if left <= 1 else 1 if left < STANDS[ch] or ch == "E" else 0
		sprite.frame = ("NOE".find(ch) + 3) * 5 + k
		if left <= 0:
			z_index = -2
			visible = Game.now() - gone < 900 or Game.now() / 60 % 2 == 0
			if Game.now() - gone > 1300:
				queue_free()


class Wall extends Node2D:
	## NO ONE, from edge to edge, and it comes down the land. Every letter of it can be broken, and there is a gap; but whoever strikes off only the last one has changed what it says.
	const TEXT := "NOONE"
	const BROAD := 128.0                               # px from one letter to the next
	const WARNS := 730                                 # ms: so long one sees where it comes down;
	const DROPS := 170
	const LETTER := 83                                 # ms from one letter to the next
	const FAST := 56.0                                 # px a second
	const ABOVE := 20.0                                # px: what it strikes as it comes down,
	const BELOW := 14.0
	var it: HollowVanguard
	var born := Game.now()
	var y := 142.0
	var blocks: Array[Block] = []
	var mark: Boss.Marker
	var over := false
	var noon_at := -1
	var grinds := 0

	static func comes(it_: HollowVanguard, y_: float) -> Wall:
		var w := Wall.new()
		w.it = it_
		w.y = y_
		w.add_to_group("walls")
		it_.get_parent().add_child(w)
		return w

	func _ready() -> void:
		mark = Council.marker(self)
		mark.mark(Vector2(Stage.LEFT, y + (BELOW - ABOVE) / 2.0), (ABOVE + BELOW) / 2.0, Vector2(Stage.BROAD, 0))
		mark.lean = 1.0
		for i in TEXT.length():
			var b := Block.new()
			b.ch = TEXT[i]
			b.i = i
			b.wall = self
			b.position = Vector2(Stage.LEFT + BROAD * (i + 0.5), y)
			b.visible = false
			get_parent().add_child.call_deferred(b)
			blocks.append(b)

	func whole() -> Array:
		return blocks.filter(func(b: Variant) -> bool: return is_instance_valid(b) and b.left > 0)

	func stands() -> bool:
		return is_instance_valid(blocks[-1]) and blocks[-1].down or blocks.any(func(b: Variant) -> bool: return not is_instance_valid(b))

	func lost(b: Block) -> void:
		if b.ch == "E" and whole().size() == 4:        # N-O-O-N
			noon_at = Game.now()
			for o: Block in whole():
				o.golden = true
				if o.is_in_group("foe"):
					o.remove_from_group("foe")
			it.at_noon(Vector2(Stage.MIDDLE, y), "")

	func calls_off() -> void:
		if noon_at >= 0 or over:                       # (it stands there a moment longer, all of light)
			return
		over = true
		for b: Block in whole():
			if b.down:
				b.falls()
			else:
				b.queue_free()
		queue_free()

	func _physics_process(dt: float) -> void:
		var on := Game.now() - born - WARNS
		if is_queued_for_deletion():
			return
		mark.progress = clampf(float(on + WARNS) / WARNS, 0.0, 1.0)
		var hero := Lesson.hero_of(self)
		if on >= 0 and mark.landed_at < 0:
			mark.land()
		for b: Block in whole():                       # letter by letter
			if b.down:
				continue
			var ms := on - LETTER * b.i
			b.visible = ms >= -DROPS
			b.z_index = 8
			b.sprite.position.y = -roundf(230.0 * (1.0 - clampf((ms + DROPS) / float(DROPS), 0.0, 1.0)))
			if ms < 0:
				continue
			b.down = true
			b.z_index = 0
			b.add_to_group("foe")
			Game.shake(5, 200)
			for d: float in [-52.0, -18.0, 18.0, 52.0]:
				Council.Chip.puff(get_parent(), b.position + Vector2(d, 2))
			if hero and absf(hero.global_position.x - b.position.x) <= BROAD / 2.0 and hero.global_position.y >= y - ABOVE and hero.global_position.y <= y + BELOW:
				it.hurts(hero, "wall", Vector2(hero.global_position.x, y - 8.0))
		if not stands():
			return
		if noon_at >= 0:
			if Game.now() - noon_at > 1100:
				for b: Block in whole():
					for d: float in [-42.0, 0.0, 42.0]:
						Council.Spark.burst(get_parent(), b.position + Vector2(d, 0), 30.0, 4, 5)
					b.queue_free()
				over = true
				queue_free()
			return
		if on < LETTER * 4 + 200:
			return
		y += FAST * dt
		for b: Block in whole():
			b.position.y = roundf(y)
			if hero and absf(hero.global_position.x - b.position.x) <= BROAD / 2.0 - 1.0 and absf(hero.global_position.y - y) < 12.0:
				it.hurts(hero, "wall", Vector2(hero.global_position.x, y - 8.0))
		if Game.now() - grinds > 180:
			grinds = Game.now()
			for b: Block in whole():
				if randf() < 0.6:
					Council.Chip.puff(get_parent(), b.position + Vector2(randf_range(-54, 54), 3))
		if y > 302.0 or whole().is_empty():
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
	## NO, NO, NO, from edge to edge. It shows where it will lie; and in an O of it one can stand, and between the strokes of an N.
	const X := [82.0, 158.0]                           # the middle of the N on the road, and of the O;
	const ALL := [[-222.0, 0], [-146.0, 1], [-70.0, 0], [6.0, 1], [82.0, 0], [158.0, 1], [234.0, 0], [310.0, 1], [386.0, 0], [462.0, 1]]            # and of all of them
	const WARNS := 990                                 # ms
	const DROPS := 170
	const LIES := 620
	const GOES := 240
	const A := 38.0                                    # half as wide as one of them (things.py, `giant` and `cut`),
	const B := 23.56                                   # half as deep in the picture,
	const S := 19.0                                    # and as wide are its strokes
	var it: HollowVanguard
	var born := Game.now()
	var landed := false
	var letters: Array = ALL
	var shows: Array[Sprite2D] = []
	var stays := false                                 # it doesn't crumble,
	var turns_at := -1                                 # its two letters change places

	static func falls(it_: HollowVanguard, y: float, letters_: Array = ALL) -> Slab:
		var s := Slab.new()
		s.it = it_
		s.letters = letters_
		s.position = Vector2(0, roundf(y))
		s.add_to_group("slabs")
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		for q: Array in letters:
			var l := Council.picture("giant", Vector2i(88, 66), Vector2i(44, 28))
			l.position.x = q[0]
			l.z_index = -3
			l.frame = int(q[1]) * 10
			add_child(l)
			shows.append(l)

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
		return letters.any(func(q: Array) -> bool: return on_it(q[1], p - position - Vector2(q[0], 0)))

	func there() -> bool:
		## One has to look out for it still.
		return Game.now() - born < WARNS + 200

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
			for i in shows.size():
				shows[i].frame = int(letters[i][1]) * 10 + (5 if down else k)
				shows[i].z_index = 20 if down else -3
				shows[i].position.y = -roundf(150.0 * (WARNS - ms) / DROPS) if down else 0.0
			return
		if not landed:
			landed = true
			for l in shows:
				l.position.y = 0.0
				l.z_index = -3
				for d: Vector2 in [Vector2(-34, -16), Vector2(30, 18)]:
					Council.Chip.puff(get_parent(), position + Vector2(l.position.x, 0) + d)
			Game.shake(6, 300)
			var hero := Lesson.hero_of(self)
			if hero and holds(hero.global_position):
				it.hurts(hero, "giant", hero.global_position + Vector2(0, -6))
		var on := ms - WARNS
		for i in shows.size():
			shows[i].frame = int(letters[i][1]) * 10 + (4 if on < 60 else 5 if on < LIES or stays else mini(8, 6 + (on - LIES) / 80))
		if on > LIES + GOES and not stays:
			queue_free()

	func _turned(ms: int) -> void:
		## They get up, go round each other, and lie down again, and are of light.
		var k := clampf(ms / 900.0, 0.0, 1.0)
		var e := k * k * (3.0 - 2.0 * k)
		for i in 2:
			var a: float = X[i]
			var b: float = X[1 - i]
			shows[i].position = Vector2(lerpf(a, b, e), -roundf(sin(e * PI) * (44.0 if i == 0 else 18.0))).round()
			shows[i].z_index = (3 if i == 0 else 2) if k < 1.0 else -3
			shows[i].frame = i * 10 + (5 if ms < 260 else 9)
