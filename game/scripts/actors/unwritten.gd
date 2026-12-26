class_name Unwritten
extends RefCounted
## What the fight with the Codex Guardian is made of (codex_guardian.gd; the pictures: art/src/handdrawn/codex/things.py). Its ink is wet. What falls of it lies on the floor and shines, and does
## nobody any harm there; but whoever steps into it writes, with his boots, whether he wants to or not.
## Floor: the stones, later on a page, and all that is written there. Blot: a puddle, or a line through somebody. Print: a step of his. Writing: a line of its script. Quill: it writes by itself.
## Drop: one falls. Cross: somebody is crossed out. Lines: over the whole floor, and then between the lines. Snail: out of the margin. Leaf: one of its loose pages. Whirl: those it has left.
## Turned: the page that it throws over them all. Moth: they glow, and they eat holes. Stand: the pedestal. Rain: at the end. Words: what is said.

const SHEET := "enemies/codex-%s.png"
const PICTURES := ["ground", "pedestal", "quill", "drop", "blot", "stroke", "print", "script", "leaf", "dart", "snail", "moth", "hole", "word", "dust"]
const LETTERS := ".?ADEHORSWIKNPTY"
const LONG := [1, 4, 5, 5, 4, 5, 5, 4, 4, 5, 1, 4, 5, 4, 5, 5]
const ORDER := "abcdefghijklmnopqrstuvwxyz.,'?"                                                    # the hand it writes,
const WIDE := [4, 4, 3, 4, 4, 3, 4, 4, 1, 2, 4, 2, 5, 4, 4, 4, 4, 4, 4, 3, 4, 4, 5, 4, 4, 4, 1, 2, 1, 3]    # and how wide each letter is
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const FOOT := 88                                       # where the shelves stand on the floor
const TALL := 304 - FOOT                               # and so deep the floor is,
const BROAD := 400                                     # and so broad
const ROOM := Rect2(Stage.LEFT, 90, BROAD, 214)        # what one sees of it
const FIELD := Rect2(Stage.LEFT + 14, 106, BROAD - 28, 186)      # and where somebody can stand
const STAND := Vector2(120, 100)                       # the pedestal


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var sheet := Game.tex(SHEET % name)
	if s.texture != sheet:
		s.texture = sheet
		s.frame = 0
		s.hframes = sheet.get_width() / cell.x
		s.vframes = sheet.get_height() / cell.y
		s.centered = false
		s.offset = -Vector2(foot)
	return s


static func far(a: Vector2, b: Vector2) -> float:
	## Over the ground, as it lies.
	return ((a - b) / GROUND).length()


static func say(parent: Node, at: Vector2, what: String, holds := 1100) -> void:
	for w in parent.get_tree().get_nodes_in_group("words"):
		w.queue_free()
	var w := Words.new()
	w.text = what
	w.holds = holds
	w.z_index = 9
	var x := 0
	for ch in what:
		w.at.append(x)
		x += 4 if ch == " " else LONG[LETTERS.find(ch)] + 2
	w.position = Vector2(clampf(at.x - x / 2.0, Stage.LEFT + 6.0, Stage.RIGHT - 6.0 - x), maxf(16.0, at.y)).round()
	w.add_to_group("words")
	parent.add_child(w)


# ---- the floor

class Blot extends RefCounted:
	## Wet ink: a round one (0 to 2, the largest last), or a line through somebody (3 to 5: down to the right, up to the right, straight).
	const SIZES := [Vector2(13, 6.2), Vector2(20, 9.6), Vector2(28, 13.2)]
	const ENDS := [Vector2(66, 33), Vector2(66, -33), Vector2(78, 0)]                                  # from its middle to its end
	var at := Vector2.ZERO
	var kind := 1
	var born := Game.now()
	var wet_ms := 8500                                 # so long it stays wet
	var drawn := 1.0                                   # so much of a line there is yet

	func wet() -> bool:
		return Game.now() - born < wet_ms

	func holds(p: Vector2) -> bool:
		if kind < 3:
			return ((p - at) / SIZES[kind]).length() <= 1.0
		var e: Vector2 = ENDS[kind - 3] / GROUND
		var a := at / GROUND - e
		return Geometry2D.get_closest_point_to_segment(p / GROUND, a, a + e * 2.0 * drawn).distance_to(p / GROUND) <= 16.0

	func drawing() -> int:
		var ms := Game.now() - born
		if ms < wet_ms:
			return ms / 420 % 2
		ms -= wet_ms
		return 2 if ms < 900 else 3 if ms < 1500 else 4 if ms < 1900 else -1


class Print extends RefCounted:
	var at := Vector2.ZERO
	var way := 0                                       # of sixteen
	var left := false
	var born := Game.now()
	var read_at := -1


class Writing extends RefCounted:
	## A line of its script, over both columns of a page: thin, and dry at once.
	const DRIES := 1200
	const LASTS := 5600
	const COLUMNS := [22, 218]                         # their middles,
	const BESIDE := [41, 237]                          # and of a first line: beside the great letter, if that column begins with one
	var y := 0.0
	var text := ""
	var at: Array[int] = []
	var upto := 0.0                                    # so far across the quill has come
	var back := false                                  # it comes from the right
	var done := -1

	static func of(halves: Array, y_: float, back_: bool, letter := -1) -> Writing:
		var w := Writing.new()
		w.y = y_
		w.back = back_
		w.upto = Stage.RIGHT if back_ else Stage.LEFT
		for n in halves.size():
			var x := 0
			for ch: String in halves[n]:
				x += 3 if ch == " " else int(WIDE[ORDER.find(ch)]) + 1
			x = int((BESIDE if n == letter else COLUMNS)[n]) - x / 2
			for ch: String in halves[n]:
				w.text += ch
				w.at.append(x)
				x += 3 if ch == " " else int(WIDE[ORDER.find(ch)]) + 1
		return w


class Floor extends Node2D:
	const FULL := 10                                   # so many steps boots write,
	const APART := 9.0                                 # px from one to the next (nearer to each other up and down the picture)
	const LASTS := 10000                               # ms: and so long they stay
	const READ := 900
	const WASHES := 0.25                               # px a ms
	var it: CodexGuardian
	var under: Image                                   # what lies there now
	var shown: ImageTexture
	var base := Sprite2D.new()
	var blots: Array[Blot] = []
	var prints: Array[Print] = []
	var lines: Array[Writing] = []
	var boots := 0                                     # so many steps are still in them
	var last := Vector2.ZERO
	var left := false
	var washes := -1                                   # since then it all runs off
	var letter := -1                                   # the column that begins with a great letter, on the page that lies there

	func _init() -> void:
		z_index = -8
		var sheet := Game.tex(SHEET % "ground")
		under = sheet.get_image().get_region(Rect2i(0, 0, 800, 400))
		under.convert(Image.FORMAT_RGBA8)
		shown = ImageTexture.create_from_image(under)
		base.texture = shown
		base.centered = false
		base.offset = Stage.PICTURE
		base.z_index = -1
		base.material = ShaderMaterial.new()
		base.material.shader = preload("res://shaders/washes.gdshader")
		base.material.set_shader_parameter("stones", sheet)
		add_child(base)

	func blot(at: Vector2, kind: int, wet_ms := 8500) -> Blot:
		var b := Blot.new()
		b.at = at.round()
		b.kind = kind
		b.wet_ms = wet_ms
		blots.append(b)
		return b

	func wet_at(p: Vector2) -> bool:
		return blots.any(func(b: Blot) -> bool: return b.wet() and b.holds(p))

	func unread() -> Array[Print]:
		return prints.filter(func(p: Print) -> bool: return p.read_at < 0)

	func turns_to(next: Image, which: int) -> void:
		## Another page lies on it. What was written is under that.
		letter = which - 1
		under.blend_rect(next, Rect2i(0, 0, BROAD, TALL), Vector2i(Stage.LEFT, FOOT) - Vector2i(Stage.PICTURE))
		shown.update(under)
		blots.clear()
		prints.clear()
		lines.clear()
		boots = 0

	func _gone(p: Vector2) -> bool:
		return washes >= 0 and ((p - STAND) / Vector2(1, 0.8)).length() < (Game.now() - washes) * WASHES

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		blots = blots.filter(func(b: Blot) -> bool: return b.drawing() >= 0 and not _gone(b.at))
		prints = prints.filter(func(p: Print) -> bool: return (t - p.born < LASTS if p.read_at < 0 else t - p.read_at < READ) and not _gone(p.at))
		lines = lines.filter(func(w: Writing) -> bool: return w.done < 0 or t - w.done < Writing.LASTS + 1200)
		var hero := Lesson.hero_of(self)
		if hero == null or hero.dead or it.dead or it.ending:
			return
		var at := hero.global_position
		if hero.sprite.position.y < 0.0:                # he is in the air
			last = at
			return
		if wet_at(at):
			boots = FULL
			last = at
			return
		if boots <= 0 or ((at - last) * Vector2(1, 1.5)).length() < APART:
			return
		var u := ((at - last) / GROUND).normalized()
		left = not left
		var p := Print.new()
		p.at = (at + u.orthogonal() * GROUND * (2.6 if left else -2.6)).round()
		p.way = posmod(roundi(u.angle() / (TAU / 16.0)), 16)
		p.left = left
		prints.append(p)
		last = at
		boots -= 1

	func _process(_dt: float) -> void:
		base.material.set_shader_parameter("wide", 0.0 if washes < 0 else (Game.now() - washes) * WASHES)
		queue_redraw()

	func _bit(tex: Texture2D, at: Vector2, src: Rect2) -> void:
		## Only what lies on the floor.
		var to := Rect2(at.round(), src.size)
		var in_ := to.intersection(ROOM)
		if in_.has_area():
			draw_texture_rect_region(tex, in_, Rect2(src.position + in_.position - to.position, in_.size))

	func _draw() -> void:
		var t := Game.now()
		var script_ := Game.tex(SHEET % "script")
		for w in lines:
			var dry := w.done >= 0 and t - w.done > Writing.DRIES
			var fades := 0 if w.done < 0 else (t - w.done - Writing.LASTS) / 110
			for i in w.text.length():
				var x := w.at[i]
				if w.text[i] == " " or (x < w.upto if w.back else x > w.upto - 4) or (i * 7) % 11 < fades or _gone(Vector2(x, w.y)):
					continue
				_bit(script_, Vector2(x - 1, w.y - 8), Rect2(ORDER.find(w.text[i]) * 7, 11 if dry else 0, 7, 11))
		for b in blots:
			var f := b.drawing()
			if f < 0:
				continue
			if b.kind < 3:
				_bit(Game.tex(SHEET % "blot"), b.at - Vector2(36, 20), Rect2(f * 72, b.kind * 40, 72, 40))
			else:
				var half: float = Blot.ENDS[b.kind - 3].x
				_bit(Game.tex(SHEET % "stroke"), b.at - Vector2(84, 46), Rect2(f * 168, (b.kind - 3) * 92, roundf(84 - half + 2.0 * half * b.drawn) + (6 if b.drawn >= 1.0 else 0), 92))
		for p in prints:
			var row := (4 if p.read_at >= 0 else 0 if t - p.born < 1300 else 2) + (0 if p.left else 1)
			_bit(Game.tex(SHEET % "print"), p.at - Vector2(8, 6), Rect2(p.way * 17, row * 13, 17, 13))


# ---- what writes

class Quill extends Actor:
	## A great feather with a nib of silver. Nobody holds it.
	const CELL := Vector2i(96, 72)
	const NIB := Vector2i(40, 58)
	const FLOATS := 54.0                               # px: so high it hangs at its shoulder
	const TUMBLES := 1100                              # ms
	const FRESH := Vector2(60, 30)                     # px: where it has just been, and where it is going, on its line, a blow meets it, too: it goes by faster than one can strike
	enum { HANGS, GOES, RACES, WRITES, FALLS }
	var it: CodexGuardian
	var up := FLOATS
	var does := HANGS
	var todo: Array = []                               # its next ways: [where to, how high, there at, how]
	var from := Vector2.ZERO
	var from_up := FLOATS
	var from_at := 0
	var back := false                                  # it writes to the left
	var shakes_at := -9999
	var fell_at := 0
	var unseen := false

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "quill"), CELL, NIB, Vector2i(11, 5))
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 12.0

	func ready_for(more := false) -> void:
		## From where it is, now.
		if does == FALLS:
			does = GOES
		if not more or todo.is_empty():
			todo.clear()
			from = position
			from_up = up
			from_at = Game.now()

	func then(to: Vector2, up_: float, by: int, how := GOES) -> void:
		ready_for(true)
		todo.append([to, up_, by, how])

	func writes(at: Vector2, back_: bool) -> void:
		todo.clear()
		does = WRITES
		position = at
		up = 0.0
		back = back_
		if not is_in_group("foe"):
			add_to_group("foe")

	func nearest(at: Vector2) -> Vector2:
		if does != WRITES:
			return position
		return Vector2(clampf(at.x, position.x - (FRESH.y if back else FRESH.x), position.x + (FRESH.x if back else FRESH.y)), position.y)

	func rises_from(at: Vector2, up_: float) -> void:
		## Between two lines.
		todo.clear()
		does = GOES
		position = at
		up = up_
		if is_in_group("foe"):
			remove_from_group("foe")

	func leaves() -> void:
		## It goes back to its place.
		todo.clear()
		does = HANGS
		if is_in_group("foe"):
			remove_from_group("foe")

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if does != WRITES:
			return
		remove_from_group("foe")
		does = FALLS
		fell_at = Game.now()
		from = position
		kb_dir = Vector2(-1.0 if at.x > position.x else 1.0, 0)
		it.breaks_off(position)

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if does == FALLS:
			var k := minf(1.0, (t - fell_at) / 420.0)
			up = 26.0 * 4.0 * k * (1.0 - k)
			position = (from + kb_dir * 26.0 * k).clamp(FIELD.position, FIELD.end)
			if t - fell_at >= TUMBLES:
				leaves()
		elif todo:
			var g: Array = todo[0]
			var k := clampf((t - from_at) / float(maxi(1, int(g[2]) - from_at)), 0.0, 1.0)
			does = g[3]
			var e := k if does == RACES else k * k * (3.0 - 2.0 * k)
			position = from.lerp(g[0], e)
			up = lerpf(from_up, g[1], e) + (14.0 * 4.0 * k * (1.0 - k) if does == GOES else 0.0)
			if k >= 1.0:
				from = g[0]
				from_up = g[1]
				from_at = g[2]
				todo.pop_front()
				if todo.is_empty():
					does = GOES
		elif does == HANGS:
			var e := 1.0 - exp(-dt * 7.0)
			position = position.lerp(it.shoulder(), e)
			up = lerpf(up, FLOATS + 3.0 * sin(t / 420.0), e)

	func _process(_dt: float) -> void:
		var t := Game.now()
		sprite.visible = not unseen
		shadow.visible = not unseen
		sprite.position = Vector2(0, -roundf(up))
		match does:
			RACES:
				var right: bool = todo.is_empty() or todo[0][0].x >= from.x
				sprite.frame = (4 if right else 8) + t / STEP % 2
			WRITES:
				sprite.frame = (8 if back else 4) + t / 60 % 2
			FALLS:
				sprite.frame = 12 + mini(3, (t - fell_at) / 105) if t - fell_at < TUMBLES - 160 else 16
			_:
				sprite.frame = 16 + (t - shakes_at) / 60 % 2 if t - shakes_at < 200 else t / 167 % 4      # (it shakes one off)


class Drop extends Node2D:
	## Ink, where it falls. Or a full stop: then the quill comes down there itself.
	const CELL := Vector2i(44, 40)
	const STANDS := Vector2i(22, 30)
	const FALLS := 250                                 # ms
	const FROM := 92.0                                 # px: so high up
	var it: CodexGuardian
	var takes := 800
	var ring := 15.0
	var kind := 1
	var move := "dot"
	var born := Game.now()
	var landed := false
	var marker := Boss.Marker.new()
	var ink := Sprite2D.new()

	static func falls(it_: CodexGuardian, at: Vector2, takes_ := 800, ring_ := 15.0, kind_ := 1, move_ := "dot") -> Drop:
		var d := Drop.new()
		d.it = it_
		d.position = at.round()
		d.takes = takes_
		d.ring = ring_
		d.kind = kind_
		d.move = move_
		d.add_to_group("unwritten")
		it_.get_parent().add_child(d)
		return d

	func _ready() -> void:
		Unwritten.dress(ink, "drop", CELL, STANDS)
		ink.visible = false
		add_child(ink)
		marker.z_index = -1
		marker.mark(position, ring)
		marker.lean = GROUND.y
		get_parent().add_child(marker)
		tree_exiting.connect(marker.queue_free)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if landed:
			ink.position.y = 0.0
			ink.frame = mini(7, 3 + (ms - takes) / STEP)
			if ms >= takes + 5 * STEP:
				queue_free()
			return
		marker.progress = clampf(ms / float(takes), 0.0, 1.0)
		if ms >= takes - FALLS and move == "dot":
			var k := clampf((ms - takes + FALLS) / float(FALLS), 0.0, 1.0)
			if not ink.visible:
				it.quill.shakes_at = Game.now()
			ink.visible = true
			ink.frame = mini(2, int(k * 3.0))
			ink.position.y = -roundf(FROM * (1.0 - k * k))
		if ms >= takes:
			landed = true
			marker.land()
			ink.visible = true
			it.floor_.blot(position, kind)
			Game.shake(1, 90)
			var hero := Lesson.hero_of(self)
			if hero and marker.holds(hero.global_position):
				it.harms(hero, move, position)


class Cross extends Node2D:
	## A line through somebody.
	const TAKES := 750                                 # ms
	const RACES := 130
	const HALF := 18.0                                 # px over the ground: as broad as the ink
	var it: CodexGuardian
	var kind := 0
	var born := Game.now()
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var line: Blot
	var marker := Boss.Marker.new()

	static func middle(at: Vector2, way: Vector2) -> Vector2:
		## Where its middle has to be, so that all of it is on the floor. Near a wall it is moved along the line itself: that still goes through him.
		if way.y == 0.0:
			return Vector2(clampf(at.x, Stage.LEFT + 56, Stage.RIGHT - 56), clampf(at.y, 100, 300))
		for i in 41:
			var p := at + way * (ceilf(i / 2.0) * (1.0 if i % 2 else -1.0) / 20.0)
			if Rect2(Stage.LEFT + 56, 116, BROAD - 111, 165).has_point(p):
				return p
		return Vector2(clampf(at.x, Stage.LEFT + 56, Stage.RIGHT - 56), clampf(at.y, 116, 280))                                  # (into this corner it can't go: the other one does)

	static func through(it_: CodexGuardian, at: Vector2, kind_: int) -> Cross:
		var c := Cross.new()
		c.it = it_
		c.kind = kind_
		c.position = middle(at, Blot.ENDS[kind_]).round()
		c.a = c.position - Blot.ENDS[kind_]
		c.b = c.position + Blot.ENDS[kind_]
		c.add_to_group("unwritten")
		it_.get_parent().add_child(c)
		return c

	func _ready() -> void:
		marker.z_index = -1
		var on := ROOM.grow(1)
		var ends: Array[Vector2] = []
		for i in 61:                                   # as much of it as is on the floor
			var p := a.lerp(b, i / 60.0)
			if on.has_point(p):
				ends.append(p)
		marker.mark(ends[0], HALF, ends[-1] - ends[0])
		marker.lean = GROUND.y
		get_parent().add_child(marker)
		tree_exiting.connect(marker.queue_free)
		it.quill.then(a, 30.0, born + TAKES - 90)
		it.quill.then(a, 0.0, born + TAKES, Quill.RACES)
		it.quill.then(b, 0.0, born + TAKES + RACES, Quill.RACES)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		marker.progress = clampf(ms / float(TAKES), 0.0, 1.0)
		if ms < TAKES:
			return
		if line == null:
			marker.land()
			line = it.floor_.blot(position, 3 + kind)
			line.drawn = 0.0
			Game.shake(2, 120)
			var hero := Lesson.hero_of(self)
			if hero and marker.holds(hero.global_position):
				it.harms(hero, "cross", hero.global_position + Vector2(-6, 0))
		line.drawn = clampf((ms - TAKES) / float(RACES), 0.0, 1.0)
		if ms >= TAKES + RACES:
			Unwritten.flecks(get_parent(), b.clamp(ROOM.position, ROOM.end))
			queue_free()


class Lines extends Node2D:
	## Line after line, across the whole floor; and when it has come to the end it goes back, and writes between the lines. Where the quill goes by nobody can stand. Struck as it goes by, it breaks off.
	const TOP := 100.0                                 # the first of eight bands,
	const EACH := 24.0                                 # and so tall each is: as on the page that it writes on later
	const FLOOR_ := Vector2(88, 306)                   # the first begins at the shelves, and the last goes to the edge: one can stand there, too
	const LEAD := 900                                  # ms: so long before one sees where
	const SAYS := [["a boy came down with a light,", "and asked what was written here."], ["his friends came down the stairs with him,", "for nobody should read alone."],
		["they read what was written on the door,", "and one of them read it twice."], ["and then all of them went in together,", "the smallest of them first."],
		["you would be faster on your own,", "and you have always known it."], ["they will only slow you down,", "look how often you wait for them."], ["he would have understood,", "he went up there alone."], ["whoever reads, pays,", "and you have read all of it."]]
	const WAYS := [[0, 2, 4, 6, 1, 3, 5, 7], [0, 2, 4, 6, 7, 5, 3, 1]]                                 # (later, as an ox ploughs)
	const WRITES := [720, 590]                         # ms: a line,
	const BETWEEN := [120, 110]                        # and from its end to the next one's beginning
	const PAUSE := [420, 260]                          # before it goes back
	var it: CodexGuardian
	var born := Game.now()
	var late := 0
	var jobs: Array = []                               # [band, from, till, to the left, its Writing, its Marker, he has been hit]
	var x_was := 0.0
	var over := false

	static func begins(it_: CodexGuardian, late_: int) -> Lines:
		var l := Lines.new()
		l.it = it_
		l.late = late_
		l.add_to_group("unwritten")
		it_.get_parent().add_child(l)
		return l

	func _ready() -> void:
		var at := LEAD
		for i in 8:
			if i == 4:
				at += int(PAUSE[late])
			var back: bool = late == 1 and i % 2 == 1
			var m := Boss.Marker.new()
			m.z_index = -1
			m.visible = false
			get_parent().add_child(m)
			tree_exiting.connect(m.queue_free)
			var band: int = WAYS[late][i]
			jobs.append([band, at, at + int(WRITES[late]), back, Writing.of(SAYS[i], TOP + EACH * (band + 1) - 1, back, it.floor_.letter if band == 0 else -1), m, false])
			at += int(WRITES[late]) + int(BETWEEN[late])
		it.quill.then(Vector2(Stage.LEFT + 6, _y(0)), 24.0, born + LEAD)

	func _y(i: int) -> float:
		return TOP + EACH * (int(jobs[i][0]) + 1) - 3

	static func band(n: int) -> Vector2:               # from where, to where
		return Vector2(FLOOR_.x if n == 0 else TOP + EACH * n, FLOOR_.y if n == 7 else TOP + EACH * (n + 1))

	func _physics_process(_dt: float) -> void:
		if over:
			return
		var ms := Game.now() - born
		var hero := Lesson.hero_of(self)
		for i in jobs.size():
			var j: Array = jobs[i]
			var m: Boss.Marker = j[5]
			var ys := band(j[0])
			var mid := (ys.x + ys.y) / 2.0
			var half := (ys.y - ys.x) / 2.0
			if ms < int(j[1]) - LEAD or ms >= int(j[2]):
				if ms >= int(j[2]) and j[4].done < 0:   # the line is written
					j[4].done = Game.now()
					j[4].upto = Stage.LEFT if j[3] else Stage.RIGHT
					m.visible = false
					if i == jobs.size() - 1:
						over = true
						it.quill.leaves()
				elif ms >= int(j[2]) and i + 1 < jobs.size() and ms < int(jobs[i + 1][1]):
					var k := clampf((ms - int(j[2])) / float(int(jobs[i + 1][1]) - int(j[2])), 0.0, 1.0)
					var a := Vector2(Stage.LEFT if j[3] else Stage.RIGHT, _y(i))
					var b := Vector2(Stage.RIGHT if jobs[i + 1][3] else Stage.LEFT, _y(i + 1))
					it.quill.rises_from(a.lerp(b, k), 26.0 * 4.0 * k * (1.0 - k))
				continue
			var x := 0.0
			if ms >= int(j[1]):
				var k := (ms - int(j[1])) / float(int(j[2]) - int(j[1]))
				x = BROAD * k
				if j[4].done < 0 and not it.floor_.lines.has(j[4]):
					it.floor_.lines.append(j[4])
					x_was = 0.0
				var at := Stage.RIGHT - x if j[3] else Stage.LEFT + x
				j[4].upto = at
				it.quill.writes(Vector2(at, _y(i)), j[3])
				if hero and not j[6] and absf(hero.global_position.y - mid) <= half:
					var his := Stage.RIGHT - hero.global_position.x if j[3] else hero.global_position.x - Stage.LEFT
					if his >= x_was - 7.0 and his <= x + 7.0:
						j[6] = true
						it.harms(hero, "line", hero.global_position + Vector2(8 if j[3] else -8, 0))
				x_was = x
			m.mark(Vector2(Stage.LEFT if j[3] else Stage.LEFT + x, mid), half - 1.0, Vector2(BROAD - x, 0))                    # (what is not written yet)
			m.lean = 1.0
			m.progress = clampf((ms - int(j[1]) + LEAD) / float(LEAD), 0.0, 1.0)

	func breaks() -> void:
		over = true
		for j in jobs:
			j[5].visible = false
			if j[4].done < 0:
				j[4].done = Game.now()
		queue_free()


static func flecks(parent: Node, at: Vector2, z := 0) -> void:
	Plays.at(parent, "drop", Drop.CELL, Drop.STANDS, at, 8, 11, z)


class Plays extends Sprite2D:
	## A few drawings of a row, and gone.
	var born := Game.now()
	var a := 0
	var b := 0

	static func at(parent: Node, name: String, cell: Vector2i, foot: Vector2i, where: Vector2, a_: int, b_: int, z := 0) -> void:
		var p := Plays.new()
		Unwritten.dress(p, name, cell, foot)
		p.position = where.round()
		p.a = a_
		p.b = b_
		p.frame = a_
		p.z_index = z
		parent.add_child(p)

	func _process(_dt: float) -> void:
		var f := a + (Game.now() - born) / STEP
		if f > b:
			queue_free()
			return
		frame = f


# ---- out of the margin

class Snail extends Actor:
	## Monks drew it, seven hundred years ago, and knights to fight it.
	const CELL := Vector2i(48, 40)
	const STANDS := Vector2i(24, 32)
	const EACH := 170                                  # ms: a drawing of it, as it is drawn
	const CRAWLS := 25.0                               # px a second
	const LIVES := 15000                               # ms: then it dries up
	const TOUCHES := 12.0                              # px over the ground
	const HIDES := 950
	enum { DRAWN, CRAWLING, HID, BURST }
	var it: CodexGuardian
	var does := DRAWN
	var since := Game.now()
	var born := Game.now()
	var left := false
	var blows := 0
	var trail := Vector2.ZERO

	const MARGINS := [Stage.LEFT + 24, 120, Stage.RIGHT - 24]        # a page has three: at its sides, and between its columns

	static func from_margin(it_: CodexGuardian, hero: Hero, second := 0) -> Snail:
		## Out of the next one that is not too near to him; the second one out of the one after that.
		var s := Snail.new()
		s.it = it_
		var all := MARGINS.duplicate()
		all.sort_custom(func(a: int, b: int) -> bool: return absf(absf(a - hero.global_position.x) - 130.0) < absf(absf(b - hero.global_position.x) - 130.0))
		s.position = Vector2(all[second], clampf(hero.global_position.y + 34.0 * second, 128, 280)).round()
		s.left = s.position.x > hero.global_position.x
		s.add_to_group("snails")
		it_.get_parent().add_child(s)
		if second:                                     # (the other one comes by itself)
			return s
		for i in 5:                                    # and the quill draws it
			var p := s.position + Vector2(-12 + 6 * i, -4 if i % 2 else 0)
			it_.quill.then(p, 0.0 if i else 4.0, s.born + (i + 1) * EACH - 40, Quill.GOES if i == 0 else Quill.RACES)
		return s

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "snail"), CELL, STANDS, Vector2i(23, 7))
		shadow.visible = false
		add_box(Vector2(16, 6), 0)
		collision_mask = WALLS
		thing = true
		high = 8.0
		trail = position

	func _is(next: int) -> void:
		does = next
		since = Game.now()

	func bursts() -> void:
		if does == BURST:
			return
		_is(BURST)
		shadow.visible = false
		if is_in_group("foe"):
			remove_from_group("foe")
		it.floor_.blot(position, 2)

	func take_hit(_dmg: int, at: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if does == BURST or does == DRAWN:
			return
		blows += 1
		flash_until = Game.now() + 66
		if blows >= 3:
			Game.shake(2, 140)
			bursts()
			return
		kb_dir = (position - at).normalized()
		kb_px = 22.0
		kb_from = Game.now()
		kb_done = 0.0
		Game.shake(tier.get("shake_px", 0), 80)
		_is(HID)

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		var ms := t - since
		var hero := Lesson.hero_of(self)
		match does:
			DRAWN:
				if ms >= 6 * EACH:
					shadow.visible = true
					add_to_group("foe")
					_is(CRAWLING)
			CRAWLING:
				if t - born > LIVES or it.ending:
					bursts()
				elif hero and not hero.dead:
					var to := hero.global_position - position
					if absf(to.x) > 3.0:
						left = to.x < 0.0
					var pulls: float = [0.5, 0.9, 1.4, 1.5, 1.0, 0.7][ms / 110 % 6]                # it draws itself together, and stretches
					velocity = (to / GROUND).normalized() * GROUND * CRAWLS * pulls
					move_and_slide()
					if position.distance_to(trail) > 21.0:
						trail = position
						it.floor_.blot(position + Vector2(8 if left else -8, 1), 0, 3600)
					if Unwritten.far(hero.global_position, position) < TOUCHES and it.harms(hero, "snail", position):
						_is(HID)
			HID:
				if ms >= HIDES:
					_is(CRAWLING)
			BURST:
				if ms >= 4 * STEP:
					queue_free()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var f := 0
		match does:
			DRAWN:
				f = mini(5, ms / EACH)
			CRAWLING:
				f = 6 + ms / 110 % 6
			HID:
				f = 13 if kb_px > 0.0 else 12 if ms < HIDES - 260 else 14 if ms / 60 % 2 else 12
			BURST:
				f = mini(18, 15 + ms / STEP)
		sprite.frame = f + (19 if left else 0)


# ---- its pages

class Whirl extends Node2D:
	## As many as it has left, round its shoulders.
	const WIDE_ := Vector2(37, 12)
	const HIGH := 47.0
	var it: CodexGuardian
	var front := false

	func place(i: int) -> Vector3:
		## Where that one is: from its feet, and whether it is before it.
		var a := Game.now() / 620.0 + TAU * i / maxi(1, it.most())
		return Vector3(cos(a) * WIDE_.x + 5.0 * cos(it.dir * PI / 4.0), -HIGH + sin(a) * WIDE_.y + 7.0 * sin(a * 2.0 + i), sin(a))

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		if it.dead or it.pages_left <= 0 or not it.sprite.visible:
			return
		var sheet := Game.tex(SHEET % "leaf")
		for i in it.pages_left:
			var p := place(i)
			if (p.z > 0.0) == front:
				draw_texture_rect_region(sheet, Rect2((Vector2(p.x, p.y) - Vector2(11, 9)).round(), Vector2(22, 18)), Rect2((Game.now() / STEP + i * 3) % 8 * 22, 0, 22, 18))


class Leaf extends Sprite2D:
	## One that it has paid with. It flutters down, and lies there; and later it stands up on its edge, and flies back.
	const CELL := Vector2i(22, 18)
	const MIDDLE := Vector2i(11, 9)
	const FALLS := 950                                 # ms
	const FAST := 460.0                                # px a second
	const HALF := 16.0                                 # px over the ground: half as wide as its way: it comes in three strips, side by side
	enum { FALLING, LYING, EDGE, FLYING, HOME }
	var it: CodexGuardian
	var i := 0
	var does := FALLING
	var since := Game.now()
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var from_up := 40.0
	var up := 0.0
	var late := 0
	var hit := false
	var tame := false                                  # it only comes
	var marker := Boss.Marker.new()

	static func torn(it_: CodexGuardian, i_: int, from_: Vector2, up_: float, to_: Vector2) -> Leaf:
		var l := Leaf.new()
		l.it = it_
		l.i = i_
		l.from = from_
		l.from_up = up_
		l.to = to_.clamp(FIELD.position, FIELD.end).round()
		l.position = from_
		l.add_to_group("leaves")
		it_.get_parent().add_child(l)
		return l

	func _ready() -> void:
		Unwritten.dress(self, "leaf", CELL, MIDDLE)
		marker.z_index = -1
		marker.visible = false
		get_parent().add_child(marker)
		tree_exiting.connect(marker.queue_free)

	func _is(next: int, late_ := 0) -> void:
		does = next
		since = Game.now()
		late = late_

	func hops() -> void:
		## The floor has been turned under it.
		if does == LYING:
			from = position
			from_up = 0.0
			to = (position + Vector2(randf_range(-26, 26), randf_range(-12, 12))).clamp(FIELD.position, FIELD.end).round()
			_is(FALLING)

	func edge(late_: int) -> void:
		_is(EDGE, late_)
		from = to
		up = 0.0
		if tame:
			return
		marker.mark(to, HALF, it.global_position - to)
		marker.lean = GROUND.y

	func _draw() -> void:
		## On edge it is three strips of paper, side by side.
		if does != FLYING:
			return
		var u := ((it.global_position - from) / GROUND).normalized()
		for side: float in [-1.0, 1.0]:
			var p := (u.orthogonal() * side * 11.0 - u * 7.0) * GROUND * (0.35 if tame else 1.0)
			draw_texture_rect_region(texture, Rect2(offset + p.round(), Vector2(23, 23)), Rect2(frame * 23, 0, 23, 23))

	func home(place: Vector2, late_: int) -> void:
		marker.visible = false
		from = Vector2(position.x, position.y)
		from_up = up
		to = place
		_is(HOME, late_)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		match does:
			FALLING:
				var k := minf(1.0, ms / float(FALLS))
				up = from_up * (1.0 - k) + (34.0 if from_up < 1.0 else 14.0) * 4.0 * k * (1.0 - k)
				position = from.lerp(to, k) + Vector2(sin(k * 9.0 + i) * 9.0 * (1.0 - k), 0)
				if k >= 1.0:
					position = to
					_is(LYING)
			EDGE:
				marker.progress = clampf(ms / float(late), 0.0, 1.0)
				if ms >= late:
					marker.land()
					_is(FLYING)
			FLYING:
				var goal := it.global_position
				var long := maxf(1.0, Unwritten.far(from, goal))
				var k := minf(1.0, ms * FAST / 1000.0 / long)
				position = from.lerp(goal, k)
				up = 7.0 + 33.0 * k * k
				var hero := Lesson.hero_of(self)
				if hero and not hit and not tame and Unwritten.far(hero.global_position, position) < HALF:
					hit = it.harms(hero, "dart", position)
				if k >= 1.0:
					if not tame:
						it.gets_one()
					queue_free()
			HOME:
				if ms < late:
					return
				var k := minf(1.0, (ms - late) / 1100.0)
				var e := k * k * (3.0 - 2.0 * k)
				position = Vector2(lerpf(from.x, to.x, e) + sin(k * 8.0 + i) * 10.0 * (1.0 - k), lerpf(from.y, 91.0, e))
				up = lerpf(from_up, 91.0 - to.y, e) + 40.0 * k * (1.0 - k)
				if k >= 1.0:
					queue_free()

	func _process(_dt: float) -> void:
		var t := Game.now()
		z_index = -5 if does in [LYING] else 0
		if does == FLYING:
			Unwritten.dress(self, "dart", Vector2i(23, 23), Vector2i(11, 11))
			frame = posmod(roundi((it.global_position - from + Vector2(0, -33)).angle() / (TAU / 16.0)), 16)
			offset = Vector2(-11, -11 - roundf(up))
			queue_redraw()
			return
		Unwritten.dress(self, "leaf", CELL, MIDDLE)
		offset = Vector2(-11, -9 - roundf(up))
		frame = 8 + i % 4 if does == LYING else mini(13, 12 + (t - since) / STEP) if does == EDGE else (t / STEP + i * 3) % 8


class Turned extends Node2D:
	## The next page, as wide and as deep as the room. It is bound at its right side, stands up, and comes down on everybody. Where moths have eaten a hole into it there is none, and one can cut one.
	const GRIPS := 2100                                # ms: so long it stands there,
	const ANGLES := [80.0, 70.0, 58.0, 45.0, 31.0, 18.0, 8.0]                                          # and so it falls, drawing by drawing
	const CUTS := 380                                  # ms before it lies there: so near it is that a blow goes through it
	const HOLE := 19.5                                 # px over the ground
	const EDGE := Color8(0xE8, 0xE2, 0xF0)
	const SEEN := -90.0                                # the row above which nothing is seen on any screen
	var it: CodexGuardian
	var which := 1                                     # of the two pages
	var next: Image
	var tex: ImageTexture
	var holes: Array[Vector3] = []
	var born := Game.now()
	var red := Node2D.new()
	var shade := Node2D.new()
	var over := Over.new()

	static func stands_up(it_: CodexGuardian, which_: int, n: int) -> Turned:
		var p := Turned.new()
		p.it = it_
		p.which = which_
		p.z_index = 3
		p.add_to_group("unwritten")
		var sheet := Game.tex(SHEET % "ground").get_image()
		p.next = sheet.get_region(Rect2i(BROAD * (which_ - 1), 400, BROAD, TALL))
		p.next.convert(Image.FORMAT_RGBA8)
		p.tex = ImageTexture.create_from_image(p.next)
		it_.get_parent().add_child(p)
		p._eaten(n)
		return p

	func _ready() -> void:
		red.z_index = -6                               # (on the ground: -3)
		red.material = ShaderMaterial.new()
		red.material.shader = preload("res://shaders/turned.gdshader")
		red.draw.connect(func() -> void: red.draw_rect(Rect2(Stage.LEFT, FOOT, BROAD, TALL), Color.WHITE))
		add_child(red)
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		shade.material = m
		shade.z_index = -5
		shade.draw.connect(_shades)
		add_child(shade)
		over.page = self
		get_parent().add_child(over)
		tree_exiting.connect(over.queue_free)

	func ms() -> int:
		return Game.now() - born

	func falls_at() -> int:
		return GRIPS + ANGLES.size() * STEP

	func _eaten(n: int) -> void:
		## One of them not far from him, but not where he is.
		var hero := Lesson.hero_of(self)
		var at := hero.global_position if hero else Vector2(120, 220)
		for i in n:
			for tries in 60:
				var p := Vector2(randf_range(Stage.LEFT + 36, Stage.RIGHT - 36), randf_range(124, 280))
				var d := p.distance_to(at)
				if (i == 0 and (d < 38.0 or d > 92.0)) or d < 30.0 and tries < 40:
					continue
				if holes.all(func(h: Vector3) -> bool: return Vector2(h.x, h.y).distance_to(p) > 58.0):
					_hole(p, i % 3)
					break
		for m: Moth in get_tree().get_nodes_in_group("moths"):
			if holes and m.i < holes.size() * 2:
				var h := holes[m.i % holes.size()]
				m.over = Vector2(h.x, h.y)

	func _hole(p: Vector2, kind: int) -> void:
		p = p.round()
		holes.append(Vector3(p.x, p.y, HOLE))
		var sheet := Game.tex(SHEET % "hole").get_image()
		sheet.convert(Image.FORMAT_RGBA8)
		var none := Image.create(sheet.get_width(), sheet.get_height(), false, Image.FORMAT_RGBA8)
		var at := Vector2i(p) - Vector2i(26, 16) - Vector2i(Stage.LEFT, FOOT)
		next.blit_rect_mask(none, sheet, Rect2i(kind * 52, 32, 52, 32), at)
		next.blend_rect(sheet, Rect2i(kind * 52, 0, 52, 32), at)
		tex.update(next)

	func holds(p: Vector2) -> bool:
		## It comes down on whoever stands there.
		return holes.all(func(h: Vector3) -> bool: return Unwritten.far(p, Vector2(h.x, h.y)) > h.z)

	func cut(p: Vector2) -> void:
		_hole(p, 3)
		Unwritten.flecks(get_parent(), p + Vector2(0, -10), 4)
		Game.shake(2, 120)

	func _physics_process(_dt: float) -> void:
		if ms() < falls_at():
			return
		it.floor_.turns_to(next, which)
		Game.shake(5, 320)
		var hero := Lesson.hero_of(self)
		if hero and holds(hero.global_position):
			it.harms(hero, "page", hero.global_position + Vector2(10, 0))
		for l: Leaf in get_tree().get_nodes_in_group("leaves"):
			l.hops()
		for s: Snail in get_tree().get_nodes_in_group("snails"):
			s.bursts()
		for m: Moth in get_tree().get_nodes_in_group("moths"):
			m.over = Vector2.INF
		queue_free()

	func angle() -> float:
		var t := ms()
		if t < GRIPS:                                  # it begins to stand up, and trembles
			var k := minf(1.0, t / 700.0)
			return deg_to_rad(90.0 - 6.4 * k * (2.0 - k) - 1.1 * sin(t / 70.0) * k)
		return deg_to_rad(ANGLES[mini(ANGLES.size() - 1, (t - GRIPS) / STEP)])

	func _process(_dt: float) -> void:
		var all := holes.duplicate()
		var n := all.size()
		all.resize(8)
		red.material.set_shader_parameter("holes", all)
		red.material.set_shader_parameter("n", mini(8, n))
		red.material.set_shader_parameter("fill", ceilf(clampf(ms() / float(falls_at() - 200), 0.0, 1.0) * 4.0) / 4.0)
		for c: CanvasItem in [self, red, shade]:
			c.queue_redraw()

	func _shades() -> void:
		var wide := roundf(BROAD * cos(angle()))
		shade.draw_rect(Rect2(Stage.RIGHT - wide, FOOT, wide, TALL), Actor.SHADOW_SHADE)

	func _draw() -> void:
		var a := angle()
		var c := cos(a)
		var s := sin(a)
		var x0 := Stage.RIGHT - roundi(BROAD * c)
		var tint := Color.WHITE.darkened(0.36 * s)
		for x in range(x0, Stage.RIGHT):               # column by column: the further from where it is bound, the higher up
			var d := minf(BROAD - 0.5, (Stage.RIGHT - x - 0.5) / c)
			var y := roundf(FOOT - d * s)
			var cut_ := maxf(0.0, SEEN - y)             # (over the picture nobody sees it)
			if cut_ < TALL:
				draw_texture_rect_region(tex, Rect2(x, y + cut_, 1, TALL - cut_), Rect2(BROAD - d, cut_, 1, TALL - cut_), tint)
		var top := maxf(SEEN, roundf(FOOT - BROAD * s))
		draw_rect(Rect2(x0 - 1, top, 1, maxf(0.0, FOOT + TALL - BROAD * s - top)), EDGE)


class Over extends Actor:
	## It is right over him: whatever he does with his sword now goes through it.
	var page: Turned

	func _ready() -> void:
		collision_layer = 0
		collision_mask = 0
		first = true
		high = 26.0

	func nearest(at: Vector2) -> Vector2:
		var hero := Lesson.hero_of(self)               # (it is all over him: whichever way he strikes)
		return at + Vector2.from_angle(hero.dir * PI / 4.0) * 10.0 if hero else at

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if is_in_group("foe"):
			remove_from_group("foe")
			page.cut(global_position)

	func _physics_process(_dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if hero == null or not is_instance_valid(page) or page.is_queued_for_deletion():
			return
		global_position = hero.global_position
		var left_ := page.falls_at() - page.ms()
		if left_ > 0 and left_ <= Turned.CUTS and page.holds(global_position) and not is_in_group("foe"):
			add_to_group("foe")


# ---- and who lives there

class Moth extends Sprite2D:
	## By their light one reads here. They live on paper.
	const WHERE := [Vector2(-30, 66), Vector2(262, 72), Vector2(26, 150), Vector2(226, 172), Vector2(122, 236), Vector2(-44, 246), Vector2(290, 266), Vector2(62, 62), Vector2(-52, 160), Vector2(182, 284)]
	const SITS := [Vector2(-24, 44), Vector2(270, 30), Vector2(66, 26), Vector2(176, 60), Vector2(98, 14), Vector2(-60, 72), Vector2(306, 58), Vector2(30, 60), Vector2(-112, 28), Vector2(214, 74)]
	var i := 0
	var over := Vector2.INF                            # there it has eaten a hole
	var sits := false

	func _ready() -> void:
		Unwritten.dress(self, "moth", Vector2i(11, 7), Vector2i(5, 3))
		position = WHERE[i]
		z_index = 4
		add_to_group("moths")

	func _process(dt: float) -> void:
		var t := Game.now() / 1000.0 + i * 1.7
		var goal: Vector2 = WHERE[i] + Vector2(24.0 * sin(t * 0.7) + 7.0 * sin(t * 2.9), 13.0 * sin(t * 1.1) + 5.0 * sin(t * 3.7))
		if sits:
			goal = SITS[i]
		elif over != Vector2.INF:
			goal = over + Vector2(cos(t * 4.6 + i * PI), sin(t * 4.6 + i * PI) * 0.5) * 17.0 - Vector2(0, 9)
		global_position = global_position.lerp(goal, 1.0 - exp(-dt * (5.0 if over != Vector2.INF else 1.6)))
		offset = -Vector2(5, 3) + (global_position.round() - global_position)
		frame = 4 + int(t * 0.8) % 2 if sits and global_position.distance_to(goal) < 2.0 else int(t * 12.0) % 4


class Stand extends Sprite2D:
	## Here it lay. Its ink has run down over the writing, so that nobody could read it who came for it.
	func _init() -> void:
		Unwritten.dress(self, "pedestal", Vector2i(64, 60), Vector2i(32, 50))
		position = STAND

	func _process(_dt: float) -> void:
		frame = Game.now() / 420 % 2


class Rain extends Node2D:
	## It has held on for a thousand years. Now it lets go.
	const N := 76
	const FALLS := 260
	var born := Game.now()
	var at: Array[Vector3] = []                        # where, and when

	func _init() -> void:
		z_index = 3
		for i in N:
			at.append(Vector3(randf_range(Stage.LEFT + 10, Stage.RIGHT - 10), randf_range(100, 298), randf_range(0, 1500)))

	func _process(_dt: float) -> void:
		if Game.now() - born > 1500 + FALLS + 4 * STEP:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var sheet := Game.tex(SHEET % "drop")
		for p in at:
			var ms := Game.now() - born - int(p.z)
			if ms < 0 or ms >= FALLS + 4 * STEP:
				continue
			var k := minf(1.0, ms / float(FALLS))
			var f := mini(2, int(k * 3.0)) if ms < FALLS else 8 + (ms - FALLS) / STEP
			draw_texture_rect_region(sheet, Rect2(Vector2(p.x - 22, p.y - 30 - 120.0 * (1.0 - k * k)).round(), Vector2(44, 40)), Rect2(f * 44, 0, 44, 40))


class Words extends Node2D:
	## It comes letter by letter, stands there, and goes as it came.
	const EACH := 45                                   # ms
	var text := ""
	var holds := 1100
	var born := Game.now()
	var at: Array[int] = []
	var sheet := Game.tex(SHEET % "word")

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + holds:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for i in text.length():
			var ms := Game.now() - born - i * EACH
			if ms < 0 or ms > holds + text.length() * EACH or text[i] == " ":
				continue
			draw_texture_rect_region(sheet, Rect2(at[i] - 2, 2 if ms < 60 else 0, 12, 14), Rect2(LETTERS.find(text[i]) * 12, 0, 12, 14))
