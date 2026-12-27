class_name Lesson
extends RefCounted
## What the Black Knight's duel is made of (black_knight.gd; the pictures: art/src/handdrawn/blackknight/things.py). The snow is a page of Aldric's journal: what he
## will strike is drawn on it before he strikes, with the one place to stand.
## Dial: the circle that a fencing master draws on the floor, with the Keepers' sun in it. Feet: where to stand, the left foot forward. Flare: a cut that has left
## the blade, and runs along the lines. Page: what he does is in the journal. Words: the few that he says. Once: the sun, a flame, steel on steel. Dark: what his
## lantern leaves of the night. Friend: those who come at the end. Storm: the blizzard, and it can hold its breath.

const SHEET := "enemies/black-knight-%s.png"
const PICTURES := ["dial", "feet", "ring", "flare", "slash", "wave", "dawn", "blaze", "sun", "flame", "clang", "page", "word", "glow", "beacon", "peak", "snow", "caps", "guard"]
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const WIDE := 168.0                                    # px: the circle, as wide as the road. So far goes what he strikes,
const INNER := 64.0                                    # by here go the lines of the star,
const NEAR := 38.0                                     # and here one stands
const SNOW := Rect2(Stage.LEFT, 40, Stage.BROAD, 264)          # (and what is drawn on it ends where it ends)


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
	return ((a - b) / Vector2(1, FLAT)).length()


static func toward(angle: float) -> Vector2:
	return Vector2.from_angle(angle) * Vector2(1, FLAT)


static func on_snow(s: Sprite2D, cell: Vector2i, foot: Vector2i, f: int, row: int) -> void:
	## That drawing of the sheet, as far as the snow goes, and no further.
	var all := Rect2(s.global_position - Vector2(foot), cell)
	var there := all.intersection(SNOW)
	s.region_enabled = true
	s.region_rect = Rect2(Vector2(f * cell.x, row * cell.y) + there.position - all.position, there.size)
	s.centered = false
	s.offset = there.position - s.global_position


static func burns(parent: Node, at: Vector2, gold: bool, tall: bool, late := 0) -> void:
	## (on the snow, and nowhere else)
	if not Rect2(Stage.LEFT + 6, 50, Stage.BROAD - 12, 249).has_point(at) or Winters.post(parent, at, 5.0):
		return
	if tall:
		Once.blaze(parent, at, gold, late)
	else:
		Once.flame(parent, at, gold, late)


static func hero_of(n: Node) -> Hero:
	return n.get_tree().get_first_node_in_group("hero") as Hero


class Dial extends Sprite2D:
	## It comes behind the point of his sword as he turns; or it opens round him at once, as he takes his stance.
	const OPENS := 90                                  # ms: a drawing
	var drawing := 0
	var traced := 0.0                                  # so much of the circle there is, 0 to 1
	var opened := -1
	var lit_until := 0
	var ended := -1

	static func lies(parent: Node, at: Vector2) -> Dial:
		var d := Dial.new()
		d.texture = Game.tex(SHEET % "dial")
		d.position = at.round()
		d.z_index = -8
		d.add_to_group("lesson")
		parent.add_child(d)
		d._process(0.0)
		return d

	func opens() -> void:
		opened = Game.now()

	func strikes() -> void:
		lit_until = Game.now() + 130

	func goes() -> void:
		if ended < 0:
			ended = Game.now()
			remove_from_group("lesson")

	func _process(_dt: float) -> void:
		var t := Game.now()
		if ended >= 0:
			drawing = mini(15, 13 + (t - ended) / 110)
			if t - ended > 330:
				queue_free()
		elif opened >= 0:
			drawing = 12 if t < lit_until else mini(11, 8 + (t - opened) / OPENS)
		else:
			drawing = clampi(int(traced * 8.0), 0, 7)
		Lesson.on_snow(self, Vector2i(356, 226), Vector2i(178, 113), drawing % 8, drawing / 8)


class Wave extends Sprite2D:
	## What goes out from his blade, over all that was red, up to the circle: black fire, or gold, if it has been turned.
	const EACH := 58                                   # ms: a drawing
	var row := 0
	var born := Game.now()

	static func goes(parent: Node, at: Vector2, k: int, gold: bool) -> Wave:
		var w := Wave.new()
		w.texture = Game.tex(SHEET % ("dawn" if gold else "wave"))
		w.position = at.round()
		w.z_index = -1
		w.row = k
		parent.add_child(w)
		w._process(0.0)
		return w

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / EACH
		if f >= 6:
			queue_free()
		else:
			Lesson.on_snow(self, Vector2i(384, 254), Vector2i(192, 127), f, row)


class Feet extends Node2D:
	## Where to stand, and how. A ring closes round them as the stroke comes; whoever stands in them as it falls has turned it.
	const ROOM := 13.0                                 # px: so exactly
	const LEAD := 720                                  # ms: so long the ring closes
	const LATE := 120                                  # and he may just have been there
	var way := 0                                       # to him
	var due := 0                                       # when the stroke falls
	var live := false                                  # it is the next one
	var stood := -100000
	var ended := -1
	var prints := Lesson.picture("feet", Vector2i(40, 28), Vector2i(20, 14))
	var ring := Lesson.picture("ring", Vector2i(64, 44), Vector2i(32, 22))

	static func lie(parent: Node, at: Vector2, way_: int) -> Feet:
		var f := Feet.new()
		f.position = at.round()
		f.way = way_
		f.z_index = -1
		f.add_to_group("lesson")
		parent.add_child(f)
		return f

	func _ready() -> void:
		add_child(ring)
		add_child(prints)
		_process(0.0)

	func calls(when: int) -> void:
		live = true
		due = when

	func holds(p: Vector2) -> bool:
		return Lesson.far(p, global_position) <= ROOM

	func took() -> bool:
		return Game.now() - stood <= LATE

	func ends(good := false) -> void:
		remove_from_group("lesson")
		if good:
			ended = Game.now()
		else:
			queue_free()

	func goes() -> void:
		ends()

	func _physics_process(_dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if hero and not hero.dead and holds(hero.global_position):
			stood = Game.now()

	func _process(_dt: float) -> void:
		var t := Game.now()
		if ended >= 0:
			prints.frame = way * 4 + 3
			ring.visible = false
			if t - ended > 260:
				queue_free()
			return
		var left := due - t
		prints.frame = way * 4 + (0 if not live else 3 if t - stood < 40 else 1 + t / 150 % 2)
		ring.visible = live and left > 0 and left < LEAD
		ring.frame = clampi(7 - left * 8 / LEAD, 0, 7)


class Flare extends Node2D:
	## Black fire. It leaves his blade, flies out to the circle, and then it runs along the lines of the star, from corner to corner. Each of them goes by a place to
	## stand: turned there, it is gold, and flies back to him.
	const FAST := 415.0                                # px a second, over the ground
	const HOME := 356.0
	const BROAD := 32.0                                # px over the ground, to either side: as broad as one sees it
	const LINES := 4                                   # so many of the star each of them runs along
	var it: BlackKnight
	var which := 0                                     # the first that left his blade, or the second
	var place := 0                                     # by which one the line goes that it is on,
	var turn := 1                                      # and which way round
	var left := LINES
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var run := 0.0
	var long := 1.0
	var out := true                                    # it is still on its way to the circle
	var passed := false
	var gold := false
	var born := 0
	var lane := Boss.Marker.new()                      # the line it is on,
	var then := Boss.Marker.new()                      # and the one after that
	var feet: Feet
	var after: Feet
	var shown := Lesson.picture("slash", Vector2i(120, 120), Vector2i(60, 70))

	func _ready() -> void:
		add_to_group("lesson")
		add_to_group("flares")
		add_child(shown)
		for m in [lane, then]:
			m.z_index = -2
			get_parent().add_child(m)
		_lines()

	func corner(k: int, end: float) -> Vector2:
		return it.global_position + Lesson.toward((k + 1.5 * end * turn) * PI / 4.0) * WIDE

	func _foot(k: int, late: int) -> Feet:
		if not k in BlackKnight.PLACES:                # (behind his back one would not see them)
			return null
		var f := Feet.lie(get_parent(), it.global_position + Lesson.toward(k * PI / 4.0) * INNER, (k + 4) % 8)
		f.due = Game.now() + late
		return f

	func _lines() -> void:
		## The line that it takes now, and the one after it.
		var a := corner(place, -1)
		var b := corner(place, 1)
		passed = false
		if out:
			from = it.global_position + Lesson.toward((place - 1.5 * turn) * PI / 4.0) * 20.0
			to = a
		else:
			from = a
			to = b
		run = 0.0
		long = Lesson.far(from, to)
		position = from
		lane.mark(a, BROAD, b - a)
		var next := posmod(place + 3 * turn, 8)
		var c := corner(next, -1)
		if left > 1:
			then.mark(c, BROAD, corner(next, 1) - c)
			then.aims = true
		else:
			then.visible = false
		if out:
			feet = _foot(place, 0)
			after = _foot(next, 0) if left > 1 else null
		else:
			feet = after if after else null
			after = _foot(next, 0) if left > 1 else null
		if feet:
			feet.calls(maxi(Game.now(), born) + int(1000.0 * ((long if out else 0.0) + Lesson.far(a, b) / 2.0) / FAST))

	func _physics_process(dt: float) -> void:
		visible = Game.now() >= born
		if it.frozen() or not visible:
			return
		var hero := Lesson.hero_of(self)
		if gold:
			var chest := it.global_position
			position = position.move_toward(chest, HOME * dt)
			_shows(chest - position)
			if position.distance_to(chest) < 10.0:
				it.answered(global_position)
				goes()
			return
		run += FAST * dt
		var u := minf(1.0, run / long)
		if feet and not passed:                        # (a blow that stops him stops it, too)
			feet.due = Game.now() + int(1000.0 * ((1.0 - u) * long + Lesson.far(to, corner(place, 1)) / 2.0 if out else (0.5 - u) * long) / FAST)
		position = from.lerp(to, u)
		_shows(to - from)
		if not out:
			lane.progress = u
			if not passed and u >= 0.5:
				passed = true
				if feet and hero and feet.took():
					_turned(hero)
					return
				if feet:
					feet.ends()
					feet = null
		if hero and not hero.dead and Lesson.far(hero.global_position, position) < BROAD and not (feet and not passed and feet.took()):
			it.harms(hero, "flare", global_position - (to - from).normalized() * 8.0)
		if u >= 1.0:
			if out:
				out = false
				var f := feet
				var a := after
				run = 0.0
				from = to
				to = corner(place, 1)
				long = Lesson.far(from, to)
				feet = f
				after = a
				return
			left -= 1
			if left <= 0:
				goes()
				return
			place = posmod(place + 3 * turn, 8)
			_lines()

	func _turned(hero: Hero) -> void:
		feet.ends(true)
		feet = null
		gold = true
		lane.visible = false
		then.visible = false
		if after:
			after.ends()
			after = null
		it.parried(hero, false)

	func _shows(way: Vector2) -> void:
		var k := posmod(roundi((way / Vector2(1, FLAT)).angle() / TAU * 16.0), 16)
		shown.frame = k * 6 + (3 if gold else 0) + Game.now() / 60 % 3

	func goes() -> void:
		if is_queued_for_deletion():
			return
		remove_from_group("lesson")
		remove_from_group("flares")
		if visible:
			Once.flame(get_parent(), position, gold)
		for n in [lane, then]:
			n.queue_free()
		for f in [feet, after]:
			if is_instance_valid(f) and f.ended < 0:
				f.ends()
		queue_free()


class Page extends Sprite2D:
	## What he does is in the journal.
	var row := 0
	var born := Game.now()
	var ended := -1
	var gold := false
	var falls_to := Vector2.INF                        # at the end it comes down to Lio

	static func opens(parent: Node, at: Vector2, row_: int) -> Page:
		var p := Page.new()
		p.texture = Game.tex(SHEET % "page")
		p.hframes = 8
		p.vframes = 4
		p.centered = false
		p.offset = Vector2(-24, -30)
		p.row = row_
		p.position = at.round()
		p.z_index = -3                                 # (it hides nobody)
		p.frame = row_ * 8
		p.add_to_group("lesson")
		parent.add_child(p)
		return p

	func understood() -> void:
		gold = true
		ended = Game.now()
		remove_from_group("lesson")

	func goes() -> void:
		if ended < 0:
			ended = Game.now()
			remove_from_group("lesson")

	func _process(dt: float) -> void:
		var t := Game.now()
		if falls_to != Vector2.INF:
			var k := clampf((t - born) / 1500.0, 0.0, 1.0)
			frame = row * 8 + 6
			offset = Vector2(-24, -30) + Vector2(roundf(9.0 * sin(k * 9.0) * (1.0 - k)), 0)
			position.y = roundf(lerpf(falls_to.y - 90.0, falls_to.y, k))
			return
		if ended >= 0:
			var ms := t - ended
			if gold and ms < 620:
				frame = row * 8 + 6
			else:
				frame = row * 8 + 7
				position += Vector2(-150, -40) * dt
				if ms > (900 if gold else 240):
					queue_free()
			return
		var on := t - born
		frame = row * 8 + (on / STEP if on < 166 else mini(4, 2 + (on - 166) / 130) if on < 556 else 4 + on / 240 % 2)


class Words extends Node2D:
	## The few that he says: they come letter by letter, stand there, and the wind has them.
	const LETTERS := "ABCDEFGHIKLNOPRSTUWY.,?"
	const LONG := [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 4, 4, 4, 5, 5, 5, 5, 1, 2, 4]
	const EACH := 45                                   # ms
	var text := ""
	var holds := 1100
	var theirs := false                                # (it is an answer)
	var born := Game.now()
	var at: Array[int] = []
	var sheet := Game.tex(SHEET % "word")

	static func say(parent: Node, where: Vector2, what: String, holds_ := 1100, theirs_ := false) -> Words:
		for w in parent.get_tree().get_nodes_in_group("words"):
			w.queue_free()
		var w := Words.new()
		w.text = what
		w.holds = holds_
		w.theirs = theirs_
		w.z_index = 9
		var x := 0
		for ch in what:
			w.at.append(x)
			x += 3 if ch == " " else LONG[LETTERS.find(ch)] + 2
		w.position = Vector2(clampf(where.x - x / 2.0, Stage.LEFT + 6.0, Stage.RIGHT - 6.0 - x), maxf(16.0, where.y)).round()
		w.add_to_group("words")
		parent.add_child(w)
		return w

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + holds + 400:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for i in text.length():
			var ms := Game.now() - born - i * EACH
			var late := ms - holds - (text.length() - i) * 12
			if ms < 0 or late > 320 or text[i] == " ":
				continue
			var p := Vector2(at[i] - 2, 2 if ms < 60 else 0)
			if late > 0:
				p += Vector2(-0.0009 * late * late, -0.00025 * late * late + 2.0 * sin(late * 0.02 + i))
			draw_texture_rect_region(sheet, Rect2(p.round(), Vector2(12, 14)), Rect2(LETTERS.find(text[i]) * 12, 14 if theirs else 0, 12, 14))


class Once extends Sprite2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := 66
	var row := 0

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row_ := 0, late := 0) -> Once:
		var o := Once.new()
		o.texture = Game.tex(SHEET % name)
		o.hframes = o.texture.get_width() / cell.x
		o.vframes = o.texture.get_height() / cell.y
		o.centered = false
		o.offset = -Vector2(foot)
		o.position = at.round()
		o.row = row_
		o.born += late
		o.visible = late == 0
		o.frame = row_ * o.hframes
		parent.add_child(o)
		return o

	static func sun(parent: Node, at: Vector2, gold: bool) -> Once:
		var o := plays(parent, "sun", Vector2i(280, 168), Vector2i(140, 150), at, int(gold))
		o.step = 75
		return o

	static func flame(parent: Node, at: Vector2, gold: bool, late := 0) -> Once:
		var o := plays(parent, "flame", Vector2i(20, 32), Vector2i(10, 28), at, int(gold), late)
		o.step = 75
		return o

	static func blaze(parent: Node, at: Vector2, gold: bool, late := 0) -> Once:
		var o := plays(parent, "blaze", Vector2i(40, 64), Vector2i(20, 58), at, int(gold), late)
		o.step = 75
		return o

	static func clang(parent: Node, at: Vector2, over := 6) -> Once:
		var o := plays(parent, "clang", Vector2i(104, 88), Vector2i(52, 48), at)
		o.z_index = over
		o.step = 58
		return o

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		if ms >= step * hframes:
			queue_free()
		elif visible:
			frame = row * hframes + ms / step


class Dark extends Node2D:
	## It closes in from the edges, as far as the light that Lio carries.
	const LEAST := 47.0
	const MOST := 420.0
	const CLOSES := 620.0                              # ms
	const OPENS := 340.0
	var began := -1
	var ended := -1

	func _init() -> void:
		z_index = 7
		visible = false
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/dark.gdshader")

	func closes() -> void:
		began = Game.now()
		ended = -1

	func opens() -> void:
		if began >= 0 and ended < 0:
			ended = Game.now()

	func wide() -> float:
		var t := Game.now()
		if began < 0:
			return MOST
		if ended >= 0:
			return LEAST + (MOST - LEAST) * pow(clampf((t - ended) / OPENS, 0.0, 1.0), 2.0)
		return LEAST + (MOST - LEAST) * pow(1.0 - clampf((t - began) / CLOSES, 0.0, 1.0), 2.0)

	func there() -> bool:
		return began >= 0 and (ended < 0 or Game.now() - ended < OPENS)

	func _process(_dt: float) -> void:
		visible = there()
		if not visible:
			return
		var hero := Lesson.hero_of(self)
		material.set_shader_parameter("middle", (hero.global_position + Vector2(0, -12)).round() if hero else Vector2(120, 170))
		material.set_shader_parameter("wide", wide())
		queue_redraw()

	func _draw() -> void:
		draw_rect(Stage.SEEN, Color.WHITE)


class Storm extends Drift.Flakes:
	## The blizzard. Before the Dawnbreaker it holds its breath.
	var still := false

	func _process(dt: float) -> void:
		if still:
			queue_redraw()
		else:
			super(dt)


class Friend extends Sprite2D:
	## Those who come at the end: out of the blizzard they run to where they are needed, and stand there.
	const FAST := 170.0
	const CELL := Vector2(64, 56)
	const SHOWS := 260.0                               # ms
	var goal := Vector2.ZERO
	var born := Game.now()
	var fast := FAST
	var faces := 1                                     # which way, once there: down, left, right, up
	var braced := -1                                   # Thorga, behind her shield: since then
	var held := false                                  # and it has held
	var sheet: Texture2D
	var shade := Actor.make_shadow(Vector2i(19, 5))

	static func comes(parent: Node, name: String, from: Vector2, to: Vector2, faces_: int, ms := 0) -> Friend:
		var f := Friend.new()
		f.sheet = Game.tex("companions/%s.png" % name)
		f.texture = f.sheet
		f.hframes = 10
		f.vframes = 24
		f.centered = false
		f.offset = Vector2(-32, -46)
		f.position = from.round()
		f.goal = to.round()
		f.faces = faces_
		if ms > 0:
			f.fast = from.distance_to(to) / ms * 1000.0
		f.material = ShaderMaterial.new()
		f.material.shader = Actor.FLASH
		f.material.set_shader_parameter("gone", 1.0)
		f.add_child(f.shade)
		f.shade.show_behind_parent = true
		parent.add_child(f)
		return f

	func braces() -> void:
		braced = Game.now()

	func _process(dt: float) -> void:
		var way := goal - position
		material.set_shader_parameter("gone", clampf(1.0 - (Game.now() - born) / SHOWS, 0.0, 1.0))
		if braced >= 0:
			if texture == sheet:
				texture = Game.tex(SHEET % "guard")
				hframes = 2
				vframes = 2
			frame = (0 if faces == 1 else 2) + int(held)
			return
		if texture != sheet:
			texture = sheet
			hframes = 10
			vframes = 24
		if way.length() > 0.5:
			position = position.move_toward(goal, fast * dt)
			frame = (4 + (1 if way.x < 0.0 else 2) if absf(way.x) >= absf(way.y) else 4 + (3 if way.y < 0.0 else 0)) * 10 + Game.now() / 80 % 8
		else:
			position = goal
			frame = faces * 10 + Game.now() / 140 % 10


class Prints extends Node2D:
	## What is left of him: frost, where he trod.
	var there: Array[Vector2] = []

	func _init() -> void:
		z_index = -8

	func _draw() -> void:
		for p in there:
			draw_rect(Rect2(p + Vector2(-2, -1), Vector2(4, 2)), Color8(0x9A, 0xB8, 0xE4))
			draw_rect(Rect2(p + Vector2(-1, -1), Vector2(2, 1)), Color8(0xEE, 0xF8, 0xFF))
