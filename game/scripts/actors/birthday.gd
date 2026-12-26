class_name Birthday
extends RefCounted
## What the fight with Lio's Doubt is made of (lios_doubt.gd; the pictures: art/src/handdrawn/doubt/things.py). It is his sixteenth birthday, and he dreams that nobody comes. Who is asked in time stays,
## and what one is afraid of has to be done the other way round: go after them, eat the cake, stand still when he comes running.
## Field: the square of Wickhaven, the houses that look, the banner, the statue that is too big. Table: laid for five, a candle for each. Guest: one of them, a shade with its back to Lio, until he has got
## to it. Blot: what he says to himself; one gets stuck in it. Cake: its candle is a fuse, and one can eat it. Look: what the windows see. Stay: where Lio stands. Hug: somebody does. Words: what is said.

const SHEET := "enemies/doubt-%s.png"
const PICTURES := ["ground", "banner", "table", "statue", "candle", "shade", "cake", "boom", "eye", "look", "ink", "step", "puff", "hug", "word"]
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
const EYES := [[17, 33, 0], [39, 36, 0], [64, 38, 0], [176, 38, 1], [201, 36, 1], [223, 33, 1]]          # the windows: where, and which way their house leans
const HOUSES := [[0, 34, 56, 48], [184, 34, 56, 48], [56, 34, 128, 52]]                                   # where nobody goes: the last is the table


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
	var y := 43.0 if at.y > 43.0 and at.y < 88.0 else maxf(16.0, at.y)                             # (on the white cloth nobody could read it)
	w.position = Vector2(clampf(at.x - x / 2.0, 6.0, maxf(6.0, 234.0 - x)), y).round()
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


class Field extends Node2D:
	## As he dreams it; and from where somebody stays, as it is.
	const GOES := 420                                  # ms: the statue, one drawing
	const BRIGHT := 2770.0                             # ms: so long the light needs to the corners
	const WIDEST := 410.0                              # px: from wherever he is hugged to the farthest of them
	var ground := Birthday.picture("ground", Vector2i(240, 304), Vector2i.ZERO)
	var light := Birthday.picture("ground", Vector2i(240, 304), Vector2i.ZERO)
	var statue := Birthday.picture("statue", Vector2i(76, 36), Vector2i(38, 26))
	var banner := Birthday.picture("banner", Vector2i(240, 40), Vector2i.ZERO)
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
			if i > trod and i in [3, 5]:               # his foot comes down
				Game.shake(5 if i == 3 else 7, 340)
			trod = i
			statue.frame = mini(i, 4)
			statue.visible = i < 5
		if dawn >= 0:
			light.material.set_shader_parameter("wide", wide())
			if bright(statue.position):
				left = -1
				statue.visible = true
				statue.frame = 5
			if bright(Vector2(120, 20)):
				banner.frame = 1
				bits.falls = true
		var hero := Lesson.hero_of(self)
		for i in windows.size():
			var on := opened >= 0 and t - opened >= i * 60
			var f := clampi((t - opened - i * 60) / STEP, 0, 3) if on else 0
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
		for i in 44:
			var fall := (ms - i * 53) * (0.034 + 0.011 * (i % 5))
			if fall < 0.0:
				continue
			var y := fmod(fall, 320.0) - 8.0
			var x := fmod(i * 61.0, 236.0) + 5.0 * sin(ms / 330.0 + i)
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
	const FAST := 20.0                                 # px a second
	const NEAR := 15.0                                 # px, over the ground: so near he has to come
	const WAITS := 900                                 # ms: it stands there first
	const WAY := 96.0                                  # px: from where it stands to where it is out of the picture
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
				elif position.x < -10.0 or position.x > 250.0 or position.y > 314.0:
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
		var col := 1 + ms / 100 % 8 if goes else 0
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
	## What he says to himself lies in the way. One gets stuck in it; who dashes through it, or strikes it, breaks it.
	const SIZES := [Vector2(21, 14), Vector2(24, 10), Vector2(20, 14), Vector2(24, 10), Vector2(31, 14)]
	const STICKS := 0.55                               # so much of his pace it takes
	var row := 0
	var born := Game.now()
	var broke := -1

	static func runs_out(parent: Node, at: Vector2, row_: int, late := 0) -> Blot:
		var b := Blot.new()
		Birthday.dress(b, "ink", Vector2i(80, 36), Vector2i(40, 18))
		b.row = row_
		b.born += late
		b.position = at.round()
		b.z_index = -3
		b.add_to_group("birthday")
		parent.add_child(b)
		return b

	func _ready() -> void:
		var hero := Lesson.hero_of(self)
		if hero:
			hero.swung.connect(func(m: Dictionary) -> void: _struck(hero, m))
		_process(0.0)

	func holds(p: Vector2) -> bool:
		return broke < 0 and Game.now() - born > STEP * 2 and ((p - position) / SIZES[row]).length() < 1.0

	func calls_off() -> void:
		if broke < 0:
			broke = Game.now()
			remove_from_group("birthday")

	func _struck(hero: Hero, m: Dictionary) -> void:
		var by := hero.global_position - position
		var edge: Vector2 = by.normalized() * SIZES[row]
		if broke < 0 and (holds(hero.global_position) or Hero.sweeps(m, hero.dir, position + edge * minf(1.0, by.length() / maxf(1.0, edge.length())) - hero.global_position)):
			calls_off()

	func _physics_process(dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if hero == null or hero.dead or not holds(hero.global_position):
			return
		if Game.now() < hero.step_until:
			calls_off()
		elif not hero.frozen():
			hero.global_position -= hero.velocity * STICKS * dt

	func _process(_dt: float) -> void:
		var ms := Game.now() - (born if broke < 0 else broke)
		visible = ms >= 0
		if broke >= 0:
			frame = row * 11 + 7 + mini(3, ms / STEP)
			if ms >= STEP * 4:
				queue_free()
		else:
			frame = row * 11 + (maxi(0, ms / STEP) if ms < STEP * 3 else 3 + ms / 170 % 4)


class Cake extends Node2D:
	## It flies, turning over; it lies there, and its candle burns down; FWOOMP. Unless somebody eats it.
	const FLIES := 640
	const BURNS := 2700                                # ms
	const WIDE := 30.0                                 # px, over the ground
	const NEAR := 12.0
	const EATS := 220                                  # ms: so long he has to stand there
	const HIGH := 46.0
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
			Birthday.Once.plays(get_parent(), "boom", Vector2i(112, 92), Vector2i(56, 60), position, 72).z_index = 4
			Game.shake(4, 260)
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
	## What the windows see. It comes after him; if he stays in it, it has seen him.
	const FAST := 48.0
	const SEES := 720.0                                # ms
	const WIDE := 15.0                                 # px, over the ground
	const AGAIN := 1300                                # ms: then it blinks
	const APART := Vector2(62, 38)                     # px: two of them never lie on each other
	var it: LiosDoubt
	var since := Game.now()
	var does := "opens"
	var had := 0.0
	var ends := 0

	static func opens(it_: LiosDoubt, at: Vector2, late: int, until: int) -> Look:
		var l := Look.new()
		Birthday.dress(l, "look", Vector2i(68, 44), Vector2i(34, 22))
		l.it = it_
		l.position = at.round()
		l.since += late
		l.ends = until
		l.z_index = -2
		l.add_to_group("birthday")
		it_.get_parent().add_child(l)
		l._process(0.0)
		return l

	func holds(p: Vector2) -> bool:
		return Lesson.far(p, position) <= WIDE

	func calls_off() -> void:
		if does != "shuts":
			_does("shuts")
			ends = 0

	func _does(what: String) -> void:
		does = what
		since = Game.now()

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
				var to := hero.global_position
				for l in get_tree().get_nodes_in_group("birthday"):                            # one has him, and the others wait round it
					if l is Look and l != self and l.does != "shuts" and Lesson.far(l.position, to) + l.get_index() * 0.001 < Lesson.far(position, to) + get_index() * 0.001 \
							and ((to - l.position) / APART).length() < 1.0:
						to = l.position + ((position - l.position) / APART).normalized() * APART
						break
				position = position.move_toward(to.clamp(Vector2(24, 100), Vector2(216, 292)), FAST * dt)
				had = had + dt * 1000.0 if holds(hero.global_position) and not hero.dead else maxf(0.0, had - dt * 1600.0)
				if had >= SEES:
					_does("sees")
				elif Game.now() >= ends:
					_does("shuts")
			"sees":
				if ms >= 160 and had > 0.0:
					had = 0.0
					Game.shake(2, 140)
					if ((hero.global_position - position) / Vector2(32, 18)).length() <= 1.0:
						it.harms(hero, "look", position)
				if ms >= 330:
					_does("shuts")
			"shuts":
				if ms >= STEP * 2 and Game.now() >= ends:
					queue_free()
				elif ms >= AGAIN:
					var at := hero.global_position + Lesson.toward(randf() * TAU) * 66.0
					position = at.clamp(Vector2(30, 110), Vector2(210, 286))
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
			"sees":
				frame = 5 + ms / 110 % 2
			"shuts":
				frame = maxi(0, 1 - ms / STEP)
				visible = ms < STEP * 2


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
