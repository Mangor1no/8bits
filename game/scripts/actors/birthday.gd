class_name Birthday
extends RefCounted
## What the fight with Lio's Doubt is made of (lios_doubt.gd; the pictures: art/src/handdrawn/doubt/things.py). It is his sixteenth birthday, and he dreams that nobody comes. Who is asked in time stays,
## and what one is afraid of has to be done the other way round: go after them, eat the cake, stand still when he comes running.
## Field: the square of Wickhaven, the houses that look, the banner, the statue that is too big. Table: laid for five, a candle for each. Guest: one of them, a shade with its back to Lio, until he has got
## to it. Soot: what his broom sweeps up. Blot: what he says to himself; it comes down on Lio, and one gets stuck in it. Cake: its candle is a fuse, and one can eat it. Look: what the windows see; Glare: and
## what a look does. Stay: where Lio stands. Hug: somebody does. Words: what is said.

const SHEET := "enemies/doubt-%s.png"
const PICTURES := ["ground", "banner", "table", "statue", "candle", "shade", "cake", "soot", "boom", "drop", "eye", "look", "ink", "step", "puff", "hug", "word"]
const LETTERS := "ABCDEFGHIKLMNOPRSTUVWY.,?'-!J"
const LONG := [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1, 2, 1, 4]
const STEP := 83                                       # ms: a drawing
const FRIENDS := ["wren", "thorga", "coralie", "bramble", "kara"]
const THEY_SAY := ["OBVIOUSLY.", "ALWAYS.", "I'VE BEEN WAITING FOR YOU TO ASK!", "...TOOK YOU LONG ENOUGH.", "ANVIL'S WARM."]
const LIGHTS := [Color8(255, 217, 102), Color8(159, 216, 248), Color8(95, 224, 200), Color8(242, 166, 90), Color8(240, 104, 72)]          # and the light each of them has
const CHAIRS := [72, 96, 120, 144, 168]
const SEAT := 67.0                                     # they stand behind the table
const TABLE := Vector2(120, 86)
const PLINTH := Vector2(120, 26)
const EYES := [[17, 33, 0], [39, 36, 0], [64, 38, 0], [176, 38, 1], [201, 36, 1], [223, 33, 1], [-54, 18, 0], [-28, 20, 0], [268, 20, 1], [294, 18, 1], [-115, 17, 0], [-86, 19, 0], [326, 19, 1], [355, 17, 1], [-188, 17, 0], [-157, 19, 0], [397, 19, 1], [428, 17, 1]]          # the windows: where, and which way their house leans
const HOUSES := [[Stage.LEFT, 34, -8 - Stage.LEFT, 34], [-8, 34, 64, 48], [184, 34, 64, 48], [248, 34, Stage.RIGHT - 248, 34], [56, 34, 128, 52]]          # where nobody goes: the last is the table


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func say(parent: Node, at: Vector2, what: String, holds := 1100, theirs := false) -> void:
	for w in parent.get_tree().get_nodes_in_group("words"):
		w.queue_free()
	var w := Words.new()
	w.text = what
	w.holds = holds
	w.theirs = theirs
	w.z_index = 9
	var x := 0
	for ch in what:
		w.at.append(x)
		x += 4 if ch == " " else int(LONG[LETTERS.find(ch)]) + 2
	var y := maxf(16.0, at.y)
	if y > 43.0 and y < 88.0:                          # (on the white cloth nobody could read it)
		y = 88.0 if y > 77.0 else 43.0
	var room := Stage.of((parent.get_parent() as Level).get("area_id"))
	var free_ := func(left: float) -> float: return clampf(left, room.position.x + 6.0, maxf(room.position.x + 6.0, room.end.x - 6.0 - x))
	var x0: float = free_.call(at.x - x / 2.0)
	if y == 43.0:                                      # nor does it stand in the face of whoever sits there
		var sit := parent.get_tree().get_nodes_in_group("guests").filter(func(g: Guest) -> bool: return g.does == Guest.SITS).map(func(g: Guest) -> float: return g.position.x)
		var over := func(left: float) -> bool: return sit.any(func(c: float) -> bool: return left < c + 11.0 and left + x > c - 11.0)
		if over.call(x0):
			var best := x0
			for c: float in sit:
				for q: float in [free_.call(c + 11.0), free_.call(c - 11.0 - x)]:
					if not over.call(q) and (best == x0 or absf(q - x0) < absf(best - x0)):
						best = q
			x0 = best
	w.position = Vector2(x0, y).round()
	w.add_to_group("words")
	parent.add_child(w)


static func he(hero: Hero, act: String, f: int, to: int) -> void:
	## Lio, as somebody else moves him.
	hero.dir = to
	hero.set_frame(int(Hero.ACTIONS[act][0]) * 8 + Hero.ROW_OF_DIR8[to], f)


static func takes_hold(hero: Hero) -> void:
	hero.swing = {}
	hero.queued = false
	hero.velocity = Vector2.ZERO
	hero.step_until = 0
	hero.kb_px = 0
	hero.toss_from = -Hero.TOSS_MS
	hero.sprite.position.y = 0.0
	hero.set_physics_process(false)
	hero.sprite.material.set_shader_parameter("amount", 0.0)


static func spreads(parent: Node, at: Vector2, many: int, r0: float, r1: float, goes_: Callable, lines_ := [], how := {}) -> Soot:
	## Many small clouds, spread evenly from r0 to r1 (px, over the ground) and from one side to the other: goes_(how far out 0..1, how far across 0..1, px) says where one goes, and from where:
	## [degrees, px, degrees, px, ms later].
	var o := Soot.new()
	o.hot = how.get("hot", false)
	o.lines = lines_
	for i in many:
		var k := (i + 0.5) / many
		var to: Array = goes_.call(k, fmod(i * 0.618 + 0.31, 1.0), sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * k))
		o.balls.append({"from": Lesson.toward(deg_to_rad(to[2])) * to[3], "to": Lesson.toward(deg_to_rad(to[0])) * to[1], "late": to[4], "goes": how.get("goes", 190.0),
			"lasts": float(how.get("lasts", 400.0)) * (0.85 + 0.4 * _any(i * 3 + many)), "high": float(how.get("high", 6.0)) * (0.6 + 0.8 * _any(i * 7 + many)), "row": (0 if _any(i * 5 + 1) < 0.62 else 2 if _any(i * 11) < 0.7 else 4) + i % 2})
	o.position = at.round()
	parent.add_child(o)
	return o


static func _any(i: int) -> float:
	return posmod(hash(i * 7919 + 13), 1000) / 1000.0


static func thrust(parent: Node, at: Vector2, r: float, to: float, half: float) -> Soot:
	## A poke: it comes off the twigs, and shoots out. to, half: degrees, over the ground.
	var over_: Array = range(7).map(func(i: int) -> Array: return [to + (i - 3) / 3.3 * half, 30.0, to + (i - 3) / 3.3 * half, r - 3.0 - 9.0 * _any(i + 3), 18.0 * (i % 3)])
	return spreads(parent, at, roundi(r / 5.0), 40.0, r - 11.0, func(k: float, w: float, q: float) -> Array:
		var a := (2.0 * w - 1.0) * maxf(0.0, half - rad_to_deg(asin(minf(1.0, 11.0 / q))))
		return [to + a, q, to + a * 0.3, 24.0, 46.0 * k], over_)


static func swung(parent: Node, at: Vector2, r: float, to: float, way: int) -> Soot:
	## And here it goes round.
	var over_: Array = range(9).map(func(i: int) -> Array: return [to - way * (88.0 - 9.0 * _any(i)), 26.0 + i * (r - 30.0) / 8.4, to + way * (88.0 - 14.0 * _any(i + 9)), 27.0 + i * (r - 30.0) / 8.4, 10.0 * (i % 3)])
	return spreads(parent, at, roundi(r * 0.42), 26.0, r - 11.0, func(_k: float, w: float, q: float) -> Array:
		var a := to + way * (180.0 * w - 90.0) * (1.0 - 11.0 / q / 1.6)
		return [a, q, a - way * 34.0, q * 0.8, 150.0 * w], over_, {"goes": 170.0, "lasts": 380.0})


static func all_round(parent: Node, at: Vector2, r: float) -> Soot:
	Game.shake(5 if r > 60.0 else 4, 240)
	var over_: Array = range(16).map(func(i: int) -> Array: return [i * 22.5 + 8.0, 18.0, i * 22.5 + 8.0, r - 3.0 - 10.0 * _any(i), 16.0 * (i % 2)])
	return spreads(parent, at, roundi(r * (0.36 + r / 900.0)), r * 0.2, r - 11.0, func(k: float, w: float, q: float) -> Array: return [360.0 * w, q, 360.0 * w, q * 0.25, 40.0 * k], over_, {"goes": 220.0, "lasts": 420.0, "high": 9.0})


static func fwoomp(parent: Node, at: Vector2) -> void:
	## And that was a cake: a ball of fire, and crumbs.
	spreads(parent, at, 32, 0.0, Cake.WIDE - 12.0, func(k: float, w: float, q: float) -> Array: return [360.0 * w, q, 360.0 * w, q * 0.2, 70.0 * k], [], {"goes": 210.0, "lasts": 520.0, "high": 13.0, "hot": true})
	var c := Crumbs.new()
	c.position = at.round()
	c.z_index = 4
	parent.add_child(c)
	Game.shake(4, 260)


class Soot extends Node2D:
	## Many small clouds that are one, for first all their edges are laid, and then all their insides. Those behind Lio lie behind him. hot: fire, and then the smoke of it. lines: how it goes over the
	## stones, [degrees, px, degrees, px, ms later].
	const CELL := 36
	const TONE := Color8(0x8C, 0x84, 0xC4)
	const DRAWS := 620                                 # ms: so long one sees the lines
	var balls: Array = []
	var lines: Array = []
	var hot := false
	var born := Game.now()
	var ends := 0.0
	var front := Node2D.new()
	var strokes: Array[PackedVector2Array] = []
	var sheet: Texture2D

	func _ready() -> void:
		sheet = Game.tex(SHEET % ("boom" if hot else "soot"))
		z_index = -1
		front.z_index = 4
		front.draw.connect(func() -> void: _shows(front, true))
		add_child(front)
		for b: Dictionary in balls:
			ends = maxf(ends, b["late"] + b["lasts"])
		if lines:
			ends = maxf(ends, DRAWS)
		for l: Array in lines:
			var many := ceili(maxf(absf(l[3] - l[1]), deg_to_rad(absf(l[2] - l[0])) * maxf(l[1], l[3])))
			var at := PackedVector2Array()
			for i in many:
				var k := float(i) / many
				at.append((Lesson.toward(deg_to_rad(lerpf(l[0], l[2], k))) * lerpf(l[1], l[3], k)).round())
			strokes.append(at)

	func _process(_dt: float) -> void:
		if Game.now() - born > ends:
			queue_free()
		queue_redraw()
		front.queue_redraw()

	func _draw() -> void:
		var t := Game.now() - born
		for n in lines.size():
			var k0 := clampf((t - float(lines[n][4]) - 150.0) / 330.0, 0.0, 1.0)
			var k1 := clampf((t - float(lines[n][4])) / 170.0, 0.0, 1.0)
			var at := strokes[n]
			for g in range(ceili(k0 * at.size()) / 4, ceili(k1 * at.size() / 4.0)):                # (four pixels of it stay or go together)
				if Birthday._any(n * 31 + g) >= 0.3 + 0.5 * k0:
					for i in range(g * 4, mini(g * 4 + 4, at.size())):
						draw_rect(Rect2(at[i], Vector2.ONE), TONE)
		_shows(self, false)

	func _shows(on: Node2D, before: bool) -> void:
		var t := Game.now() - born
		var hero := Lesson.hero_of(self)
		var line := hero.global_position.y - global_position.y if hero else INF
		var up: Array = []
		for b: Dictionary in balls:
			var ms: float = t - b["late"]
			if ms < 0.0 or ms >= b["lasts"] or (b["to"].y >= line) != before:
				continue
			var k: float = ms / b["lasts"]
			var at: Vector2 = b["from"].lerp(b["to"], 1.0 - pow(1.0 - minf(1.0, ms / b["goes"]), 2.0)).round()
			up.append([at.y, Vector2(at.x - CELL / 2.0, at.y - roundf(b["high"] * 4.0 * k * (1.0 - k)) - 23.0), int(k * 7.0) * CELL, b["row"] * CELL])
		up.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
		for side in [0, 7 * CELL]:
			for a: Array in up:
				on.draw_texture_rect_region(sheet, Rect2(a[1], Vector2(CELL, CELL)), Rect2(side + a[2], a[3], CELL, CELL))


class Crumbs extends Node2D:
	## They are all that is left of it.
	const TONES := [Color8(0x2C, 0x1A, 0x1B), Color8(0x48, 0x2A, 0x22), Color8(0x6A, 0x40, 0x2C), Color8(0xEC, 0x68, 0x22)]
	var born := Game.now()

	func _process(_dt: float) -> void:
		if Game.now() - born > 700:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var t := float(Game.now() - born)
		for i in 18:
			var z := (0.13 + 0.09 * Birthday._any(i + 5)) * t - 0.00036 * t * t
			if z < 0.0 and t > 620.0:
				continue
			var at := Lesson.toward(deg_to_rad(i * 137.5)) * (0.05 + 0.075 * Birthday._any(i + int(position.x))) * t - Vector2(0, maxf(0.0, z))
			draw_rect(Rect2(at.round(), Vector2(2 if i % 3 else 3, 1 if i % 3 == 1 else 2)), TONES[i % 4])


class Field extends Node2D:
	## As he dreams it; and from where somebody stays, as it is.
	const GOES := 420                                  # ms: the statue, one drawing
	const GONE := 7                                    # and then there is only what he stood on
	const BRIGHT := 3700.0                             # ms: so long the light needs to the corners
	const WIDEST := 730.0                              # px: from wherever he is hugged to the farthest of them, on the widest screen
	var ground := Birthday.picture("ground", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
	var light := Birthday.picture("ground", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
	var statue := Birthday.picture("statue", Vector2i(76, 84), Vector2i(38, 74))
	var banner := Birthday.picture("banner", Vector2i(800, 88), -Vector2i(Stage.PICTURE))
	var windows: Array[Sprite2D] = []
	var pupils: Array[Sprite2D] = []
	var opened := -1                                   # since then they look
	var shut := -1
	var left := -1                                     # since then even he goes
	var trod := 0
	var dawn := -1                                     # and since then it gets light
	var middle := Vector2.ZERO
	var bits := Bits.new()

	func _init() -> void:
		z_index = -8
		light.frame = 1
		light.material = ShaderMaterial.new()
		light.material.shader = preload("res://shaders/dawn.gdshader")
		light.material.set_shader_parameter("wide", -10.0)                                     # (once behind the closed screen, or its first use halts the fight)
		statue.position = Birthday.PLINTH
		add_child(ground)
		add_child(light)
		add_child(statue)
		for e: Array in Birthday.EYES:
			var w := Birthday.picture("eye", Vector2i(13, 17), Vector2i(6, 8))
			w.position = Vector2(e[0], e[1])
			w.visible = false
			var p := Birthday.picture("eye", Vector2i(13, 17), Vector2i(6, 8))
			p.frame = int(e[2]) * 5 + 4
			w.add_child(p)
			add_child(w)
			windows.append(w)
			pupils.append(p)
		add_child(banner)
		bits.z_index = 15
		add_child(bits)

	func wide() -> float:
		return -10.0 if dawn < 0 else WIDEST * clampf((Game.now() - dawn) / BRIGHT, 0.0, 1.0)

	func bright(at: Vector2) -> bool:
		## The light has come as far as this.
		return dawn >= 0 and ((at - middle) / Vector2(1, 0.8)).length() < wide() - 5.0

	func looks(on: bool) -> void:
		if on:
			opened = Game.now()
			shut = -1
		elif opened >= 0 and shut < 0:
			shut = Game.now()

	func dawns(at: Vector2) -> void:
		dawn = Game.now()
		middle = at.round()
		light.material.set_shader_parameter("middle", middle)
		looks(false)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if left >= 0:
			var i := (t - left) / GOES
			if i > trod and i in [4, GONE]:            # his foot comes down
				Game.shake(5 if i == 4 else 7, 340)
			trod = i
			statue.frame = mini(i, GONE - 1)
			statue.visible = i < GONE
		if dawn >= 0:
			light.material.set_shader_parameter("wide", wide())
			if bright(statue.position):
				left = -1
				statue.visible = true
				statue.frame = GONE
			if bright(Vector2(120, 20)):
				banner.frame = 1
				bits.falls = true
		var hero := Lesson.hero_of(self)
		for i in windows.size():
			var on := opened >= 0 and t - opened >= i * 40
			var f := clampi((t - opened - i * 40) / STEP, 0, 3) if on else 0
			if shut >= 0:
				f = 3 - (t - shut) / STEP
			windows[i].visible = on and f >= 0
			if windows[i].visible:
				windows[i].frame = int(Birthday.EYES[i][2]) * 5 + f
				pupils[i].visible = f == 3
				if hero:
					pupils[i].position = ((hero.global_position - windows[i].position).normalized() * Vector2(2.4, 3.4)).round()
		if shut >= 0 and t - shut > STEP * 4:
			opened = -1
			shut = -1


class Bits extends Node2D:
	## Paper, in the four colours of the banner.
	const TONES := [Color8(206, 72, 66), Color8(84, 128, 186), Color8(238, 190, 92), Color8(92, 160, 132)]
	var falls := false
	var began := 0

	func _process(_dt: float) -> void:
		if falls:
			began = began if began else Game.now()
			queue_redraw()

	func _draw() -> void:
		if not falls:
			return
		var ms := Game.now() - began
		for i in 216:                                  # (enough for the widest screen)
			var fall := (ms - i * 14) * (0.034 + 0.011 * (i % 5))
			if fall < 0.0:
				continue
			var y := fmod(fall, 470.0) - 84.0
			var x := fmod(i * 61.0, 820.0) - 290.0 + 5.0 * sin(ms / 330.0 + i)
			var on := (ms / 120 + i) % 4               # it turns over
			draw_rect(Rect2(roundf(x), roundf(y), 1 if on == 0 else 2, 2 if on == 2 else 1), TONES[i % 4])


class Table extends Sprite2D:
	## Laid for five, and a candle for each.
	const BEAT := 140
	var candles: Array[Sprite2D] = []
	var lit: Array[bool] = [false, false, false, false, false]
	var field: Field

	func _init() -> void:
		Birthday.dress(self, "table", Vector2i(124, 30), Vector2i(62, 29))
		position = Birthday.TABLE
		for x: int in Birthday.CHAIRS:
			var c := Birthday.picture("candle", Vector2i(9, 16), Vector2i(4, 15))
			c.position = Vector2(x - position.x, -17)
			add_child(c)
			candles.append(c)

	func _process(_dt: float) -> void:
		if field.bright(position):
			frame = 1
		for i in 5:
			candles[i].frame = 1 + (Game.now() / BEAT + i * 2) % 3 if lit[i] else 0


class Guest extends Node2D:
	## One of them. It has its back to Lio and goes; whoever gets to it before it is out of the picture has asked, and it stays.
	enum { SITS, SLIPS, STANDS, GOES, TURNS, FLIES }
	const FAST := 25.0                                 # px a second
	const NEAR := 15.0                                 # px, over the ground: so near he has to come
	const WAITS := 900                                 # ms: it stands there first
	const WAY := [140.0, 200.0, 200.0]                 # px: from where it stands to where it is out of the picture: down, left, right
	const RISES := 480                                 # ms: its colours, from its feet up
	const LEAVES := [Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT, Vector2.UP]
	var it: LiosDoubt
	var who := 0
	var way := 0                                       # down, left, right, up
	var does := STANDS
	var since := Game.now()
	var says := 120                                    # ms: when it answers
	var flies := 1250                                  # and when it goes to its place
	var told := false
	var stays := false
	var cheers := false
	var ring := Birthday.picture("step", Vector2i(36, 22), Vector2i(18, 11))
	var under := Actor.make_shadow(Vector2i(19, 5))
	var shade := Birthday.picture("shade", Vector2i(64, 56), Vector2i(32, 46))
	var alive := Sprite2D.new()                        # as they are

	static func comes(it_: LiosDoubt, who_: int, at: Vector2, way_: int, does_: int) -> Guest:
		var g := Guest.new()
		g.it = it_
		g.who = who_
		g.way = way_
		g.does = does_
		g.position = at.round()
		g.add_to_group("guests")
		it_.get_parent().add_child(g)
		return g

	func _ready() -> void:
		for s in [shade, alive]:
			var m := ShaderMaterial.new()
			m.shader = Actor.FLASH
			s.material = m
			s.centered = false
			s.hframes = 1
			s.vframes = 1
			s.region_enabled = true
		alive.texture = Game.tex("companions/%s.png" % Birthday.FRIENDS[who])
		ring.z_index = -2
		add_child(ring)
		add_child(under)
		add_child(shade)
		add_child(alive)
		_process(0.0)

	func leaves() -> bool:
		return does == STANDS or does == GOES

	func does_now(what: int) -> void:
		does = what
		since = Game.now()

	func calls_off() -> void:
		if leaves():
			queue_free()

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - since
		var hero := Lesson.hero_of(self)
		match does:
			SLIPS:                                     # from its place at the table, along the houses, into the dark
				position += Vector2(LEAVES[way]) * 46.0 * dt
				if ms > 900:
					queue_free()
			STANDS, GOES:
				if does == STANDS and ms >= WAITS:
					does_now(GOES)
				elif does == GOES:
					position += Vector2(LEAVES[way]) * FAST * dt
				if hero and not hero.dead and Lesson.far(hero.global_position, position) <= NEAR:
					_stays(hero)
				elif position.x < Stage.LEFT - 10.0 or position.x > Stage.RIGHT + 10.0 or position.y > Stage.FOOT + 10.0:
					remove_from_group("guests")
					queue_free()
			TURNS:
				if not told and ms >= says:
					told = true
					Birthday.say(get_parent(), global_position + Vector2(0, -56), Birthday.THEY_SAY[who], 900, true)
				if ms >= flies:
					does_now(FLIES)
			FLIES:
				if ms >= 460:
					position = Vector2(Birthday.CHAIRS[who], Birthday.SEAT)
					does_now(SITS)
					it.comes_back(who)

	func _stays(hero: Hero) -> void:
		stays = true
		position = position.round()
		does_now(TURNS)
		var to := hero.global_position - position
		way = (1 if to.x < 0.0 else 2) if absf(to.x) > absf(to.y) else (3 if to.y < 0.0 else 0)
		if way == 3:                                   # (never its back)
			way = 0
		it.stays(self, hero)

	func _part(s: Sprite2D, col: int, row: int, top: int, tall: int) -> void:
		s.region_rect = Rect2(col * 64, row * 56 + top, 64, tall)
		s.offset = Vector2(-32, -46 + top)
		s.visible = tall > 0

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var goes := does == GOES or does == SLIPS
		var col := 1 + ms / (80 if does == GOES else 100) % 8 if goes else 0
		var h := 0                                     # so many rows of it have their colours back
		match does:
			TURNS:
				h = 7 * clampi(ms * 8 / RISES, 0, 8)
			SITS:
				h = 56 if stays else 0
		var cut := 40 if does == SITS else 56          # (behind the table its feet aren't seen)
		_part(shade, col, who * 4 + way, 0, 56 - h if cut == 56 else cut * int(h == 0))
		_part(alive, Game.now() / 140 % 10, way, 56 - h, h - 56 + cut if h else 0)
		if does == SITS and h:
			_part(alive, (Game.now() / 140 + who * 3) % 10, 0, 0, cut)
			alive.position.y = -absf(roundf(3.0 * sin(Game.now() / 130.0 + who * 1.3))) if cheers else 0.0
		alive.material.set_shader_parameter("amount", 1.0 if does == SITS and ms < 83 and stays else 0.0)
		alive.material.set_shader_parameter("tint", Vector3(1, 0.96, 0.8))
		shade.material.set_shader_parameter("gone", clampf(ms / 900.0, 0.0, 1.0) if does == SLIPS else 0.0)
		ring.visible = leaves() or does == TURNS and ms < 420
		ring.frame = 1 + Game.now() / 260 % 2 if leaves() else 3 if ms < 120 else 4
		under.visible = does != SITS and does != FLIES
		z_index = 6 if does == FLIES else 0
		if does == FLIES:
			shade.visible = false
			alive.visible = false
		if does == FLIES or does == TURNS or does == SITS and ms < 200:
			queue_redraw()

	func _draw() -> void:
		## A light, on its way to its candle.
		if does != FLIES:
			return
		var from := Vector2(0, -18)
		var to := Vector2(Birthday.CHAIRS[who], Birthday.SEAT - 14.0) - position
		for i in 6:
			var k := clampf((Game.now() - since - i * 34) / 440.0, 0.0, 1.0)
			var at := (from.lerp(to, k) + Vector2(0, -34.0 * 4.0 * k * (1.0 - k))).round()
			var tone: Color = Color8(255, 250, 226) if i == 0 else Birthday.LIGHTS[who]
			if i == 0:
				draw_rect(Rect2(at - Vector2(2, 0), Vector2(5, 1)), Birthday.LIGHTS[who])
				draw_rect(Rect2(at - Vector2(0, 2), Vector2(1, 5)), Birthday.LIGHTS[who])
				draw_rect(Rect2(at - Vector2(1, 1), Vector2(3, 3)), tone)
			else:
				draw_rect(Rect2(at, Vector2.ONE * (2 if i < 4 else 1)), tone)


class Blot extends Sprite2D:
	## What he says to himself comes down on Lio, and lies in the way. One gets stuck in it; who dashes through it, or strikes it, breaks it.
	const SIZE := Vector2(38, 23.5)
	const STICKS := 0.55                               # so much of his pace it takes
	const RING := 40.0                                 # px, over the ground: who is in there as it comes down
	const WARNS := 800                                 # ms
	const DROPS := 350                                 # so long it falls
	var row := 0
	var born := Game.now()                             # when it is there
	var broke := -1
	var it: LiosDoubt                                  # it falls,
	var mark: Boss.Marker                              # and there
	var drop: Sprite2D
	var under: Sprite2D

	static func runs_out(parent: Node, at: Vector2, row_: int, late := 0) -> Blot:
		var b := Blot.new()
		Birthday.dress(b, "ink", Vector2i(112, 68), Vector2i(56, 34))
		b.row = row_
		b.born += late
		b.position = at.round()
		b.z_index = -3
		b.add_to_group("birthday")
		parent.add_child(b)
		return b

	static func falls(it_: LiosDoubt, at: Vector2, row_: int) -> Blot:
		var b := runs_out(it_.get_parent(), at, row_, WARNS)
		b.it = it_
		b.mark = Boss.Marker.new()
		b.mark.mark(b.position, RING)
		b.mark.z_index = -2
		it_.get_parent().add_child(b.mark)
		b.drop = Birthday.picture("drop", Vector2i(24, 44), Vector2i(12, 40))
		b.drop.z_index = 8
		b.under = Actor.make_shadow(Vector2i(9, 3))
		b.under.z_index = 1
		b.add_child(b.under)
		b.add_child(b.drop)
		b._process(0.0)
		return b

	func _ready() -> void:
		var hero := Lesson.hero_of(self)
		if hero:
			hero.swung.connect(func(m: Dictionary) -> void: _struck(hero, m))
		_process(0.0)

	func holds(p: Vector2) -> bool:
		return broke < 0 and Game.now() - born > STEP * 2 and ((p - position) / SIZE).length() < 1.0

	func calls_off() -> void:
		if broke >= 0:
			return
		broke = Game.now()
		remove_from_group("birthday")
		if mark:
			mark.queue_free()
			mark = null
		if broke < born:                               # (it isn't there yet)
			queue_free()

	func _struck(hero: Hero, m: Dictionary) -> void:
		var by := hero.global_position - position
		var edge: Vector2 = by.normalized() * SIZE
		if broke < 0 and Game.now() >= born and (holds(hero.global_position) or Hero.sweeps(m, hero.dir, position + edge * minf(1.0, by.length() / maxf(1.0, edge.length())) - hero.global_position)):
			calls_off()

	func _physics_process(dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if mark:
			mark.progress = clampf(1.0 - float(born - Game.now()) / WARNS, 0.0, 1.0)
			if Game.now() >= born:
				mark.land()
				mark.get_tree().create_timer(0.1).timeout.connect(mark.queue_free)
				Game.shake(3, 160)
				if hero and mark.holds(hero.global_position):
					it.harms(hero, "word", position)
				mark = null
		if hero == null or hero.dead or not holds(hero.global_position):
			return
		if Game.now() < hero.step_until:
			calls_off()
		elif not hero.frozen():
			hero.global_position -= hero.velocity * STICKS * dt

	func _process(_dt: float) -> void:
		var ms := Game.now() - (born if broke < 0 else broke)
		if drop:
			var k := 1.0 + float(ms) / DROPS
			drop.visible = broke < 0 and k > 0.0 and ms < 0
			under.visible = drop.visible
			drop.position.y = roundf(-210.0 * (1.0 - k * k))
			drop.frame = Game.now() / 70 % 3
			self_modulate.a = float(ms >= 0)
			visible = true
			if drop.visible and under.get_meta("size", 0) != int(k * 3.0) + 1:
				under.set_meta("size", int(k * 3.0) + 1)
				under.texture = Actor.blob(9 + 6 * int(k * 3.0), 3 + 2 * int(k * 3.0))
		else:
			visible = ms >= 0
		if broke >= 0:
			frame = row * 11 + 7 + mini(3, ms / STEP)
			if ms >= STEP * 4:
				queue_free()
		elif ms >= 0:
			frame = row * 11 + (ms / STEP if ms < STEP * 3 else 3 + ms / 170 % 4)


class Cake extends Node2D:
	## It flies, turning over; it lies there, and its candle burns down; FWOOMP. Unless somebody eats it.
	const FLIES := 480
	const BURNS := 2100                                # ms
	const WIDE := 62.0                                 # px, over the ground
	const APART := 86.0                                # so far from each other: whoever eats one stands beside the rings of the others
	const NEAR := 12.0
	const EATS := 220                                  # ms: so long he has to stand there
	const HIGH := 52.0
	var it: LiosDoubt
	var from := Vector2.ZERO
	var born := Game.now()
	var by := 0.0                                      # ms: so long he has been there
	var eaten := -1
	var ring := Boss.Marker.new()
	var shown := Birthday.picture("cake", Vector2i(28, 40), Vector2i(14, 27))
	var under := Actor.make_shadow(Vector2i(17, 7))

	static func flies(it_: LiosDoubt, from_: Vector2, to: Vector2, late := 0) -> Cake:
		var c := Cake.new()
		c.it = it_
		c.position = to.round()
		c.from = from_ - c.position
		c.born += late
		c.add_to_group("birthday")
		c.add_child(c.under)
		c.add_child(c.shown)
		c.ring.mark(c.position, WIDE)
		c.ring.z_index = -2
		it_.get_parent().add_child(c.ring)
		it_.get_parent().add_child(c)
		c._process(0.0)
		return c

	func calls_off() -> void:
		## (she burns out)
		if eaten < 0:
			remove_from_group("birthday")
			ring.queue_free()
			Birthday.Once.puff(get_parent(), position + Vector2(0, -4))
			queue_free()

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - born - FLIES
		var hero := Lesson.hero_of(self)
		if eaten >= 0 or ms < 0:
			return
		if hero and not hero.dead and Lesson.far(hero.global_position, position) <= NEAR:
			by += dt * 1000.0
			if by >= EATS:
				eaten = Game.now()
				remove_from_group("birthday")
				ring.queue_free()
				it.is_eaten(self, hero)
				return
		else:
			by = 0.0
		if ms >= BURNS:
			ring.land()
			ring.get_tree().create_timer(0.1).timeout.connect(ring.queue_free)
			Birthday.fwoomp(get_parent(), position)
			if hero and ring.holds(hero.global_position):
				it.harms(hero, "cake", position)
			queue_free()

	func _process(_dt: float) -> void:
		var t := Game.now() - born
		var ms := t - FLIES
		visible = t >= 0
		if is_instance_valid(ring):
			ring.visible = t >= 0
		if eaten >= 0:
			var i := (Game.now() - eaten) / 130
			shown.frame = 14 + mini(i, 2)
			if i > 12:
				queue_free()
			return
		if ms < 0:
			var k := clampf(float(t) / FLIES, 0.0, 1.0)
			shown.position = (from.lerp(Vector2(0, -6), k) + Vector2(0, -HIGH * 4.0 * k * (1.0 - k))).round()
			shown.frame = t / STEP % 4
			under.position = Vector2((from.x * (1.0 - k)), 0).round()
		else:
			shown.position = Vector2(0, -2 if ms < 60 else 0)
			under.position = Vector2.ZERO
			shown.frame = 4 + mini(4, ms * 5 / BURNS) * 2 + ms / 110 % 2
		if is_instance_valid(ring):
			ring.progress = clampf(float(maxi(0, ms)) / BURNS, 0.0, 1.0)


class Look extends Sprite2D:
	## What the windows see. It comes after him; if he stays in it, it has seen him, and stares; and one after another they stare where he is going, anyway.
	const FAST := 54.6
	const SEES := 354.0                                # ms
	const STARES := 657                                # and so long it does, and then it burns
	const FIRST := 926
	const EACH := [758, 657]
	const WIDE := 32.0                                 # px, over the ground
	const AGAIN := 505                                 # ms: then it blinks
	const LIDS := Vector2(66, 37)                      # px: to its corners, and to its lid
	var it: LiosDoubt
	var since := Game.now()
	var does := "opens"
	var had := 0.0
	var ends := 0
	var mark: Boss.Marker

	static func opens(it_: LiosDoubt, at: Vector2, late: int, until: int) -> Look:
		var l := Look.new()
		Birthday.dress(l, "look", Vector2i(136, 88), Vector2i(68, 44))
		l.it = it_
		l.position = at.round()
		l.since += late
		l.ends = until
		l.z_index = -2
		l.add_to_group("birthday")
		it_.get_parent().add_child(l)
		l._process(0.0)
		return l

	static func beside(hero: Hero, px: float, way: float) -> Vector2:
		## Round Lio, not on him.
		return (hero.global_position + Lesson.toward(way) * px).clamp(Vector2(Stage.LEFT + 40, 118), Vector2(Stage.RIGHT - 40, 282)).round()

	func holds(p: Vector2) -> bool:
		return Lesson.far(p, position) <= WIDE

	func over(l: Look) -> float:
		## px: so far one eye reaches into another.
		var by := (position - l.position).abs() / 2.0
		return 0.0 if by.x >= LIDS.x else maxf(0.0, LIDS.y * (1.0 - pow(by.x / LIDS.x, Boss.Marker.LID)) - by.y) * 2.0

	func calls_off() -> void:
		if mark:
			mark.queue_free()
			mark = null
		if does != "shuts":
			_does("shuts")
			ends = 0

	func _does(what: String) -> void:
		does = what
		since = Game.now()

	func stares() -> void:
		position = position.round()
		_does("stares")
		mark = Boss.Marker.new()
		mark.eye(position, LIDS)
		mark.z_index = -1
		get_parent().add_child(mark)

	func _physics_process(dt: float) -> void:
		var ms := Game.now() - since
		var hero := Lesson.hero_of(self)
		if ms < 0 or hero == null:
			return
		match does:
			"opens":
				if ms >= STEP * 2:
					_does("looks")
			"looks":
				var at := hero.global_position
				position = position.move_toward(at, FAST * dt)
				for l in get_tree().get_nodes_in_group("birthday"):                            # one has him, and the others wait round it: no eye lies on another
					if l is Look and l != self and l.does != "shuts" and Lesson.far(l.position, at) + l.get_index() * 0.001 < Lesson.far(position, at) + get_index() * 0.001:
						var gap := over(l)
						if gap > 0.0:
							var by: Vector2 = (position - l.position) / Vector2(1, Lesson.FLAT)
							position += (by if by.length() > 0.01 else Vector2.RIGHT).normalized() * Vector2(1, Lesson.FLAT) * minf(gap, 2.2 * FAST * dt)
				position = position.clamp(Vector2(Stage.LEFT + 24, 104), Vector2(Stage.RIGHT - 24, 288))
				had = had + dt * 1000.0 if holds(at) and not hero.dead else maxf(0.0, had - dt * 1600.0)
				if Game.now() >= ends:
					_does("shuts")
				elif had >= SEES:
					stares()
			"stares":
				mark.progress = clampf(float(ms) / STARES, 0.0, 1.0)
				if ms >= STARES:
					mark.land()
					mark.get_tree().create_timer(0.1).timeout.connect(mark.queue_free)
					had = 0.0
					Game.shake(3, 140)
					Birthday.Glare.burns(get_parent(), position)
					if mark.holds(hero.global_position):
						it.harms(hero, "look", position)
					mark = null
					_does("sees")
			"sees":
				if ms >= 240:
					_does("shuts")
			"shuts":
				if ms >= STEP * 2 and Game.now() >= ends:
					queue_free()
				elif ms >= AGAIN:
					position = beside(hero, 104.0, randf() * TAU)
					had = 0.0
					_does("opens")

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		visible = ms >= 0
		match does:
			"opens":
				frame = clampi(ms / STEP, 0, 1)
			"looks":
				frame = 2 + clampi(int(had * 3.0 / SEES), 0, 2)
			"stares", "sees":
				frame = 5 + ms / 110 % 2
			"shuts":
				frame = maxi(0, 1 - ms / STEP)
				visible = ms < STEP * 2


class Glare extends Node2D:
	## And that is what a look does: it burns, from the middle out.
	const LASTS := 330.0
	var born := Game.now()

	static func burns(parent: Node, at: Vector2) -> void:
		var g := Glare.new()
		g.position = at.round()
		g.z_index = 4
		parent.add_child(g)

	func _process(_dt: float) -> void:
		if Game.now() - born >= LASTS:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := (Game.now() - born) / LASTS
		for i in 26:
			var way := Vector2.from_angle(deg_to_rad(i * 360.0 / 26.0 + 5.0))
			var most := 1.0 / pow(pow(absf(way.x), 1.2) + pow(absf(way.y), 1.2), 1.0 / 1.2)
			var r0 := most * clampf(k * 1.5 - 0.35, 0.0, 1.0)
			var r1 := most * clampf(0.3 + k * 1.6 - 0.25 * Birthday._any(i), 0.0, 0.98)
			var r := r0
			while r < r1:
				draw_rect(Rect2((way * Look.LIDS * r).round(), Vector2(2 if Birthday._any(i + 40) < 0.4 else 1, 1)), Color8(0xC8, 0xD8, 0xFF) if r > r1 - 0.12 else Color.WHITE)
				r += 0.02


class Stay extends Sprite2D:
	## Where Lio stands. It closes while he does.
	const LONG := 850.0                                # ms
	const DRIFTS := 14.0                               # px a second is still standing there
	var stood := 0.0
	var done := -1
	var on: Node2D                                     # or it is under somebody else, and calls him

	static func under(parent: Node, who: Node2D = null) -> Stay:
		var s := Stay.new()
		Birthday.dress(s, "step", Vector2i(36, 22), Vector2i(18, 11))
		s.on = who
		s.z_index = -2
		s.add_to_group("birthday")
		parent.add_child(s)
		s._physics_process(0.0)
		s._process(0.0)
		return s

	func full() -> bool:
		return stood >= LONG

	func calls_off() -> void:
		if done < 0:
			queue_free()

	func holds_on() -> void:
		done = Game.now()
		remove_from_group("birthday")

	func _physics_process(dt: float) -> void:
		var hero := on if on else Lesson.hero_of(self) as Node2D
		if hero == null:
			return
		position = hero.global_position.round()
		if on or done >= 0:
			return
		var h := hero as Hero
		var still := h.velocity.length() < DRIFTS and Game.now() >= h.step_until and Game.now() >= h.hurt_until
		stood = minf(LONG, stood + dt * 1000.0) if still else maxf(0.0, stood - dt * 3600.0)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if on:
			frame = 1 + t / 260 % 2
		elif done >= 0:
			frame = 4
			if t - done > 420:
				queue_free()
		else:
			frame = 0 if stood < 90.0 else 3 if full() else 1 if stood < LONG * 0.55 else 2


class Once extends Sprite2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := 66

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, step_: int) -> Once:
		var o := Once.new()
		Birthday.dress(o, name, cell, foot)
		o.position = at.round()
		o.step = step_
		parent.add_child(o)
		return o

	static func puff(parent: Node, at: Vector2) -> Once:
		var o := plays(parent, "puff", Vector2i(44, 44), Vector2i(22, 26), at, 66)
		o.z_index = 3
		return o

	func _process(_dt: float) -> void:
		var i := (Game.now() - born) / step
		if i >= hframes:
			queue_free()
		else:
			frame = i


class Hug extends Sprite2D:
	## Somebody stays. It is his left side that one sees, and Lio stands to the left of him.
	const APART := Vector2(21, 1)                      # px: from Lio to him
	const RUNS := 110                                  # ms: a drawing, as he runs into his arms,
	const RISES := 330                                 # and as his colours come back
	var born := Game.now()

	func _init() -> void:
		Birthday.dress(self, "hug", Vector2i(48, 52), Vector2i(24, 44))

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		frame = ms / RUNS if ms < RUNS * 2 else mini(7, 2 + (ms - RUNS * 2) / RISES) if ms < RUNS * 2 + RISES * 6 else 8 + (ms - RUNS * 2 - RISES * 6) / 260 % 4


class Words extends Node2D:
	## What he says, and what is answered: letter by letter.
	const EACH := 45                                   # ms
	var text := ""
	var holds := 1100
	var theirs := false                                # (not his)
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
			draw_texture_rect_region(sheet, Rect2(at[i] - 2, 2 if ms < 60 else 0, 12, 14), Rect2(LETTERS.find(text[i]) * 12, 14 if theirs else 0, 12, 14))
