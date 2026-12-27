class_name Smithy
extends RefCounted
## What the Cinder Golem's fight is made of (cinder_golem.gd; the pictures: art/src/handdrawn/golem/things.py). It makes, and never finishes: so Lio finishes. All that
## is hot glows, lights the floor, and glints; it takes one blow of his: TING! What has gone black is scrap.
## Sword: half-made, and thrown away; finished it flies home. Anvil: it stands where it came down last, and a bar may lie on it. Fire: it runs out along what was
## shown. Blast: what the bellows blow. Great, Flaw: a sword in one of the three moulds of the floor, and where it isn't done yet; Channel: by that the iron gets to
## the outer ones. Drop: iron that flies up out of a flaw. Splinter: what is left of them, if they never are done. Crucible: it hangs over the hearth. Lure: the
## light round what is hot. Embers: they rise.

const SHEET := "enemies/cinder-golem-%s.png"
const PICTURES := ["forge", "hall", "caps", "hearth", "crucible", "anvil", "shade", "sword", "spin", "home", "piece", "breath", "puff", "clang", "crack", "crash", "rift", "blaze", "gush", "chip",
	"runner", "ting", "glint", "gleam", "shard", "great", "front", "flaw", "word"]
const LETTERS := "KLANGTIBOCRF!"
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const FLOOR := Rect2(Stage.LEFT + 8, 44, Stage.BROAD - 16, 254)
const WALL := 40.0                                     # y: there the floor ends, and nothing red lies beyond it
const COLD := 5                                        # a half-made sword's heats: white 0, yellow, orange, red, dull, black
const BLACK := [0, 1]                                  # splinters: of scrap,
const HOT := [2, 3]                                    # of hot iron,
const BRIGHT := [4]                                    # and of what is finished


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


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


static func toward(angle: float) -> Vector2:
	return Vector2.from_angle(angle) * GROUND


static func once(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row := 0, z := 0, step := STEP) -> Dunes.Once:
	var o := Dunes.Once.new()
	dress(o, name, cell, foot)
	o.position = at.round()
	o.row = row
	o.z_index = z
	o.step = step
	o.frame = row * o.hframes
	parent.add_child(o)
	return o


static func say(parent: Node, at: Vector2, what: String, his := false) -> void:
	Dunes.Words.say(parent, at, what, LETTERS, Game.tex(SHEET % "word"), int(his))


static func shards(parent: Node, at: Vector2, n: int, kinds: Array, up := 0.0, wide := 8.0) -> void:
	Dunes.Shards.fly(parent, at, n, wide, 8.0, up, Game.tex(SHEET % "shard"), kinds)


static func puff(parent: Node, at: Vector2, size: int, z := 1) -> void:
	once(parent, "puff", Vector2i(36, 36), Vector2i(18, 18), at, size, z, 90)


static func klangs(parent: Node, at: Vector2, up := 0.0, says := true) -> void:
	## Its hammer: sparks, and what is left of that on the floor.
	once(parent, "clang", Vector2i(144, 100), Vector2i(72, 72), at + Vector2(0, 1 - up), 0, 1, 50)
	if up == 0.0:
		once(parent, "crack", Vector2i(80, 44), Vector2i(40, 22), at, 0, -6, 380)
	if says:
		say(parent, at + Vector2(0, -44 - up), "KLANG!")


static func crash(parent: Node, at: Vector2, k: int) -> void:
	## So hard that the floor breaks up: as far as its hammer strikes (0), or its anvil (1).
	once(parent, "crash", Vector2i(256, 176), Vector2i(128, 116), at, k, 0, 62)
	once(parent, "rift", Vector2i(208, 112), Vector2i(104, 56), at, k, -6, 380)
	once(parent, "clang", Vector2i(144, 100), Vector2i(72, 72), at + Vector2(0, 1), 0, 1, 50)
	say(parent, at + Vector2(0, -52), "KLANG!")


static func gush(parent: Node, at: Vector2) -> void:
	## Hot iron comes down there.
	once(parent, "gush", Vector2i(104, 80), Vector2i(52, 54), at + Vector2(0, 1), 0, 0, 55)


static func until(p: Vector2, way: Vector2) -> Vector2:
	## So far something gets that goes that way: to the wall.
	var q := p
	for i in 200:
		if not Rect2(Stage.LEFT - 3, WALL, Stage.BROAD + 6, 267).has_point(q + way * 4.0):
			break
		q += way * 4.0
	return q - p


static func tings(parent: Node, at: Vector2) -> void:
	## And Lio's blow.
	once(parent, "ting", Vector2i(72, 72), Vector2i(36, 36), at, 0, 3, 50)
	shards(parent, at + Vector2(0, 14), 5, BRIGHT, 14.0)
	say(parent, at + Vector2(0, -20), "TING!", true)


class Lure extends Node2D:
	## The light round what is hot, and now and then a glint on it: this is for Lio.
	var gleam := Smithy.picture("gleam", Vector2i(72, 36), Vector2i(36, 18))
	var glint := Smithy.picture("glint", Vector2i(16, 16), Vector2i(8, 8))
	var shift := randi() % 900

	func _init(at: Vector2) -> void:
		gleam.z_index = -2
		glint.z_index = 2
		glint.position = at
		add_child(gleam)
		add_child(glint)
		shows(9, false)

	func shows(heat: int, takes: bool) -> void:
		gleam.visible = heat < 5
		gleam.frame = clampi(heat, 0, 4)
		var f := (Game.now() + shift) % 760 / 70
		glint.visible = takes and f < 5
		glint.frame = mini(f, 4)


class Sword extends Actor:
	## It tears it out of its belly before it is done, and throws it away. It sticks in the floor and glows; one blow of Lio's finishes it, and it flies home. Black it
	## stays there, in nobody's way. Fire makes it glow again.
	const FLIES := 505                                 # ms
	const HIGH := 26.0
	const HEATS := [280, 850, 1550, 2150, 2700]        # ms: till then it is white, yellow, orange, red, dull
	const HOMEWARD := 400.0                            # px a second
	const WIDE := 34.0
	const MOST := 14
	const MELTS := 520                                 # ms: into the crucible

	var it: CinderGolem
	var from := Vector2.ZERO
	var up := 0.0
	var rests := Vector2.ZERO
	var born := Game.now()
	var stuck := -1
	var done := -1                                     # Lio has finished it,
	var homeward := false                              # and it is on its way
	var made := "sword"                                # (or on the anvil: "forge")
	var melts := -1
	var lean := randi() % 3
	var marker := Boss.Marker.new()
	var lure := Lure.new(Vector2(-3, -22))

	static func thrown(it_: CinderGolem, from_: Vector2, up_: float, to: Vector2) -> Sword:
		var s := Sword.new()
		s.it = it_
		s.from = from_
		s.up = up_
		s.rests = to.clamp(FLOOR.position, FLOOR.end).round()
		s.position = from_
		it_.get_parent().add_child(s)
		s.marker.z_index = -1
		s.marker.tone = it_.marker.tone
		it_.get_parent().add_child(s.marker)
		s.marker.top = WALL
		s.marker.mark(s.rests, WIDE)
		s.marker.lean = GROUND.y
		return s

	static func finished(it_: CinderGolem, from_: Vector2, up_: float) -> Sword:
		## Off the anvil.
		var s := Sword.new()
		s.it = it_
		s.position = from_
		s.up = up_
		s.stuck = Game.now()
		s.made = "forge"
		it_.get_parent().add_child(s)
		s.marker.visible = false
		s._homeward()
		return s

	func _ready() -> void:
		add_to_group("smithy")
		thing = true
		box = Drift.NOBODY
		high = 18.0
		make_sprite(Game.tex(SHEET % "spin"), Vector2i(56, 56), Vector2i(28, 28), Vector2i(17, 5))
		add_child(lure)
		if stuck < 0:
			_flies()

	func _exit_tree() -> void:
		marker.queue_free()

	func heat() -> int:
		if stuck < 0:
			return 0
		var ms := Game.now() - stuck
		for i in HEATS.size():
			if ms < HEATS[i]:
				return i
		return COLD

	func hot() -> bool:
		## It takes a blow.
		return stuck >= 0 and done < 0 and melts < 0 and heat() < COLD

	func scrap() -> bool:
		return stuck >= 0 and done < 0 and melts < 0 and heat() == COLD

	func _physics_process(dt: float) -> void:
		update_hit_reactions()
		if frozen():
			return
		var t := Game.now()
		if melts >= 0:
			_melts()
		elif stuck < 0:
			_flies()
		elif homeward:
			_goes_home(dt)
		elif done >= 0:
			sprite.frame = lean * 8 + 6 + (t - done) / STEP % 2
			if t - done >= 230 and not it.dead:
				_homeward()
		else:
			var h := heat()
			sprite.frame = lean * 8 + h
			if h == COLD and is_in_group("foe"):       # too late
				remove_from_group("foe")
				Smithy.puff(get_parent(), global_position + Vector2(0, -18), 1)
		lure.shows(heat() if not homeward and done < 0 and melts < 0 and stuck >= 0 else 9, hot())

	func _flies() -> void:
		var u := clampf(float(Game.now() - born) / FLIES, 0.0, 1.0)
		global_position = from.lerp(rests, u).round()
		sprite.position.y = -roundf(up * (1.0 - u) + 4.0 * HIGH * u * (1.0 - u))
		sprite.frame = (Game.now() - born) / 42 % 12
		marker.progress = u
		if u >= 1.0:
			_sticks()

	func _sticks() -> void:
		stuck = Game.now()
		sprite.position.y = 0.0
		Smithy.dress(sprite, "sword", Vector2i(48, 56), Vector2i(24, 46))
		sprite.frame = lean * 8
		add_to_group("foe")
		marker.land()
		Game.shake(3, 130)
		Smithy.gush(get_parent(), global_position)
		it._soots(global_position, 26.0)
		var hero := Lesson.hero_of(self)
		if hero and marker.holds(hero.global_position):
			it.harms(hero, "sword", global_position)
		it.scraps()

	func take_hit(_damage: int, _at: Vector2, tier: Dictionary, _stun := 0) -> void:
		if not hot():
			return
		finishes()
		stop_until = done + int(tier.get("hitstop_ms", 0))
		flash_until = done + 50
		Smithy.tings(get_parent(), global_position + Vector2(0, -20))

	func finishes() -> void:
		done = Game.now()
		remove_from_group("foe")

	func heats() -> void:
		## Fire has come over it.
		if stuck >= 0 and done < 0 and melts < 0:
			stuck = Game.now()
			add_to_group("foe")

	func _homeward() -> void:
		homeward = true
		done = Game.now()
		shadow.visible = true
		Smithy.dress(sprite, "home", Vector2i(72, 56), Vector2i(36, 28))
		_goes_home(0.0)

	func _goes_home(dt: float) -> void:
		var to := it.global_position + Vector2(0, 2)
		var ms := Game.now() - done
		global_position = global_position.move_toward(to, HOMEWARD * minf(1.0, 0.3 + ms / 260.0) * dt)
		up = move_toward(up, 40.0, 150.0 * dt)
		sprite.position.y = -roundf(up)
		var way := posmod(roundi((to - global_position).angle() / TAU * 16.0), 16)
		sprite.frame = (ms / 50 % 2) * 16 + way
		if global_position.distance_to(to) < 12.0 or it.dead:
			it.takes(made, global_position)
			queue_free()

	func into(late: int) -> void:
		## Into the crucible, for the great one.
		melts = Game.now() + late
		from = global_position
		remove_from_group("foe")

	func _melts() -> void:
		var u := float(Game.now() - melts) / MELTS
		if u < 0.0:
			return
		Smithy.dress(sprite, "spin", Vector2i(56, 56), Vector2i(28, 28))
		sprite.frame = 12 + int(u * MELTS / 42.0) % 12
		global_position = from.lerp(Crucible.MOUTH, minf(1.0, u)).round()
		sprite.position.y = -roundf(4.0 * 30.0 * u * (1.0 - u))
		shadow.visible = false
		if u >= 1.0:
			Smithy.puff(get_parent(), Crucible.MOUTH, 1)
			queue_free()

	func crumbles() -> void:
		Smithy.shards(get_parent(), global_position, 5, BLACK, 8.0)
		queue_free()


class Anvil extends Actor:
	## It stands where it came down last. It gives way like a body, and a blow on it does nothing, but for when a bar lies there and has just been struck.
	enum { STANDS, HELD, UP, FALLS, HOPS }
	const BOX := Vector2(42, 11)
	const FACE := 17.0                                 # px over the floor
	const RISES := 240                                 # ms
	const FALL := 170
	const HOP := 300
	const BOUND := 90.0                                # px: so far it gets with one

	var it: CinderGolem
	var how := STANDS
	var since := -9999
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var up := 0.0                                      # where its way begins
	var bar := -1                                      # so many blows of Lio's has the bar that lies on it, -1: nothing lies there
	var need := 2
	var open := -1                                     # it was struck then, and takes one of his
	var whither := Vector2.ZERO
	var coming := false                                # it was called, and isn't there yet
	var piece := Smithy.picture("piece", Vector2i(56, 52), Vector2i(28, 40))
	var shade := Smithy.picture("shade", Vector2i(72, 32), Vector2i(36, 16))
	var lure := Lure.new(Vector2(-6, -FACE - 3))

	func _ready() -> void:
		for g in ["smithy", "foe"]:
			add_to_group(g)
		thing = true
		box = BOX
		high = FACE
		make_sprite(Game.tex(SHEET % "anvil"), Vector2i(56, 52), Vector2i(28, 40), Vector2i(47, 13))
		shade.z_index = -1
		add_child(shade)
		add_child(piece)
		add_child(lure)
		_shows()

	func nearest(at: Vector2) -> Vector2:
		var half := BOX / 2.0
		return at.clamp(global_position - half, global_position + half)

	func _turns(to_: int) -> void:
		how = to_
		since = Game.now()
		if how == STANDS:
			add_to_group("foe")
			box = BOX
		else:
			remove_from_group("foe")
			box = Drift.NOBODY
		_shows()

	func held() -> void:
		## (It is in the golem's drawings now.)
		bar = -1
		coming = false
		_turns(HELD)

	func rises(at: Vector2, up_: float) -> void:
		global_position = at.round()
		up = up_
		_turns(UP)

	func falls() -> void:
		up = 260.0
		_turns(FALLS)

	func lands() -> void:
		_turns(STANDS)

	func hops(to_: Vector2, up_ := 0.0) -> void:
		from = global_position
		to = to_.round()
		whither = to
		coming = false
		up = up_
		_turns(HOPS)

	func comes(to_: Vector2) -> void:
		## Its master has called it: hop by hop, over all that lies between.
		hops(to_)
		to = from.move_toward(whither, BOUND).round()
		coming = to != whither

	func lies(need_: int) -> void:
		## A bar, white-hot.
		bar = 0
		need = need_
		open = -1

	func struck() -> void:
		open = Game.now()

	func takes() -> bool:
		return how == STANDS and bar >= 0 and open >= 0

	func take_hit(_damage: int, _at: Vector2, tier: Dictionary, _stun := 0) -> void:
		if not takes():
			return
		open = -1
		bar += 1
		stop_until = Game.now() + int(tier.get("hitstop_ms", 0))
		Smithy.tings(get_parent(), global_position + Vector2(-4, -FACE - 6))
		if bar >= need:
			bar = -1
			it.finished(Sword.finished(it, global_position + Vector2(0, 1), FACE))

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		if how == HOPS:
			var u := clampf(float(Game.now() - since) / HOP, 0.0, 1.0)
			global_position = from.lerp(to, u).round()
			if u >= 1.0:
				_turns(STANDS)
				Game.shake(2, 140)
				Smithy.puff(get_parent(), global_position + Vector2(-20, 0), 1, 0)
				Smithy.puff(get_parent(), global_position + Vector2(20, 0), 1, 0)
		elif coming and how == STANDS and Game.now() - since >= STEP:
			comes(whither)
		_shows()

	func _shows() -> void:
		var ms := Game.now() - since
		sprite.visible = how != HELD
		shadow.visible = how == STANDS or how == HOPS
		shade.visible = how == UP or how == FALLS
		sprite.position.y = 0.0
		match how:
			STANDS:
				sprite.frame = 1 if ms < 70 else 2 if ms < 150 else 0
			UP:
				var u := float(ms) / RISES
				sprite.frame = 3
				sprite.position.y = -roundf(up + 260.0 * u)
				sprite.visible = u < 1.0
				shade.frame = clampi(ms / 450, 0, 2)
			FALLS:
				var u := minf(1.0, float(ms) / FALL)
				sprite.frame = 3
				sprite.position.y = -roundf(up * (1.0 - u * u))
				shade.frame = 3 + int(u > 0.5)
			HOPS:
				var u := clampf(float(ms) / HOP, 0.0, 1.0)
				sprite.frame = 3
				sprite.position.y = -roundf(up * (1.0 - u) + 4.0 * 20.0 * u * (1.0 - u))
		piece.visible = bar >= 0 and how == STANDS
		var heat := 9
		if piece.visible:
			heat = clampi((Game.now() - open) / 260, 0, 2) if open >= 0 else 2 + int(Game.now() / 260 % 3 == 0)
			piece.frame = mini(bar, 2) * 5 + heat
			piece.position.y = float(ms < 70)
		lure.shows(heat, takes())


class Fire extends Node:
	## It runs out along what was shown, and burns whoever stands there as it comes by.
	const RUNS := 520.0                                # px a second, over the ground
	const EACH := 24.0                                 # px from one flame to the next
	const TAIL := 110.0                                # px: so long it burns behind its front
	var it: CinderGolem
	var lines: Array = []                              # of each: where it begins, and its way
	var wide := 18.0
	var born := Game.now()
	var lit := 0

	static func runs(it_: CinderGolem, markers: Array) -> Fire:
		var f := Fire.new()
		f.it = it_
		for m: Boss.Marker in markers:
			f.lines.append([m.position, m.line])
			f.wide = m.radius
		f.add_to_group("smithy")
		it_.get_parent().add_child(f)
		return f

	func _physics_process(_dt: float) -> void:
		var front := RUNS * (Game.now() - born) / 1000.0
		var hero := Lesson.hero_of(self)
		var left := false
		while lit * EACH <= front:
			for l in lines:
				_burns(l, lit * EACH + 12.0, 0.5 if lit % 2 else -0.5)
			lit += 1
		for l in lines:
			var way: Vector2 = l[1] / GROUND
			left = left or front - TAIL < way.length()
			if hero:
				var q: Vector2 = (hero.global_position - l[0]) / GROUND
				var along := q.dot(way) / way.length()
				if along >= maxf(0.0, front - TAIL) and along <= minf(front, way.length()) and absf(q.cross(way)) / way.length() <= wide:
					it.harms(hero, "ray", l[0])
		if not left:
			queue_free()

	func _burns(l: Array, far_: float, side: float) -> void:                                # (by turns before and behind, where it goes to the side: a flame is as broad as it was red)
		var way: Vector2 = l[1] / GROUND
		if far_ > way.length():
			return
		var on := way.normalized()
		var at: Vector2 = l[0] + (on * far_ + Vector2(0, side * wide * on.x)) * GROUND + Vector2(randf_range(-3, 3), randf_range(-2, 2))
		if FLOOR.grow(6).has_point(at) and at.y >= 42.0:
			Smithy.once(get_parent(), "blaze", Vector2i(72, 64), Vector2i(36, 54), at, lit % 2, 0, 58)
			for i in 3:
				it.hall.turns(at + Vector2(randf_range(-9, 9), randf_range(-4, 4)), randf_range(1.5, 4.0), Drift.Snow.TRODDEN)


class Blast extends Node2D:
	## What its bellows blow out of its belly: fire, and then smoke.
	const CELL := Vector2(40, 40)
	const LASTS := 420                                 # ms
	const MANY := 120
	const EACH := 2.4
	var bits: Array = []                               # of each: where it comes out, how it goes, when, how big
	var born := Game.now()
	var sheet := Game.tex(SHEET % "breath")

	static func blows(parent: Node, at: Vector2, up: Vector2, way: float, half: float, reach: float) -> void:
		var b := Blast.new()
		b.position = at.round()
		b.z_index = -1 if sin(way) < -0.4 else 1
		for i in MANY:
			var off := half * (randf() * 2.0 - 1.0)
			b.bits.append([up, Smithy.toward(way + off) * reach * (0.3 + 0.7 * sqrt(randf())) - up * randf_range(0.5, 0.9), int(i * EACH), 1 + randi() % 3])
		parent.add_child(b)

	func _process(_dt: float) -> void:
		if Game.now() - born > LASTS + MANY * EACH:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var t := Game.now() - born
		for b: Array in bits:
			var ms: int = t - int(b[2])
			if ms < 0 or ms >= LASTS:
				continue
			var u := float(ms) / LASTS
			var row := mini(int(b[3]), int(u * 6.0))
			var at: Vector2 = (b[0] + b[1] * (1.0 - (1.0 - u) * (1.0 - u))).round()
			if position.y + at.y >= 30.0:              # (not up the wall)
				draw_texture_rect_region(sheet, Rect2(at - CELL / 2.0, CELL), Rect2(Vector2(int(u * 7.0), row) * CELL, CELL))


class Great extends Node2D:
	## A sword in one of the moulds of the floor. The iron runs down from its pommel; as long as it is hot it burns, and it has three flaws: a blow of Lio's on each.
	## What he has finished is steel, and bears him. There are three of them; the outer ones get their iron by a channel, and later.
	const TOP := 58.0                                  # there they lie in the hall,
	const MIDDLES := [-6.0, 120.0, 246.0]
	const LATE := [480, 0, 480]                        # ms
	const CELL := Vector2(104, 236)
	const PARTS := [0, 110, 165, 236]                  # its rows, a part for each flaw
	const FLAWS := [140.0, 196.0, 250.0]
	const GUARD := [40, 52]                            # rows
	const BLADE := 20.0                                # px to either side,
	const ARMS := 50.0
	const GRIP := 8.0
	const RUNS := 262.0                                # px a second
	const HEATS := [1500, 3300, 5900, 8700]            # ms: till then it is white, yellow, orange, red; then it is black
	const RISES := 460
	const RISES_BY := 390.0                            # px: out of the highest picture

	var it: CinderGolem
	var which := 1
	var middle := 120.0
	var began := -1
	var rose := -1
	var done: Array[bool] = [false, false, false]
	var flaws: Array[Flaw] = []
	var sheet := Game.tex(SHEET % "great")
	var front := Smithy.picture("front", Vector2i(56, 20), Vector2i(28, 10))
	var shade := Smithy.picture("shade", Vector2i(72, 32), Vector2i(36, 16))
	var fell := false

	func _init(which_ := 1) -> void:
		which = which_
		middle = MIDDLES[which]
		z_index = -7
		add_child(front)
		add_child(shade)
		shade.z_index = 6
		visible = false

	func runs() -> void:
		began = Game.now()
		rose = -1
		fell = false
		done = [false, false, false]
		visible = true
		for i in 3:
			var f := Flaw.new()
			f.great = self
			f.i = i
			f.position = Vector2(middle, FLAWS[i])
			get_parent().add_child(f)
			flaws.append(f)

	func rows() -> float:
		return 0.0 if began < 0 else clampf(RUNS * (Game.now() - began - int(LATE[which])) / 1000.0, 0.0, CELL.y)

	func along() -> float:
		## So far the iron has got in the channel.
		return RUNS * (Game.now() - began) / 1000.0

	func heat() -> int:
		var ms := Game.now() - began
		for i in HEATS.size():
			if ms < HEATS[i]:
				return i
		return HEATS.size()

	func there() -> bool:
		return began >= 0 and rose < 0

	func burns(p: Vector2) -> bool:
		var y := p.y - TOP
		if not there() or heat() >= HEATS.size():
			return false
		if p.y >= Channel.FROM and p.y <= Channel.TILL and (p.x - 120.0) * (middle - 120.0) > 0.0 and absf(p.x - 120.0) <= minf(130.0, along()):
			return true
		if y < 0.0 or y > rows():
			return false
		for i in 3:
			if done[i] and y >= PARTS[i] and y < PARTS[i + 1]:
				return false
		return absf(p.x - middle) <= (GRIP if y < GUARD[0] else ARMS if y < GUARD[1] else minf(BLADE, (CELL.y - y) * 0.6))

	func takes(i: int) -> void:
		done[i] = true
		Smithy.tings(get_parent(), Vector2(middle, FLAWS[i]) + Vector2(0, -8))
		if not false in done:
			rose = Game.now()
			z_index = 5
			it.crowned()

	func ends() -> void:
		## It is gone: smashed, or it has come down.
		began = -1
		visible = false
		z_index = -7
		position = Vector2.ZERO
		for f in flaws:
			if is_instance_valid(f):
				f.queue_free()
		flaws.clear()

	func _process(_dt: float) -> void:
		if began < 0:
			return
		var r := rows()
		front.visible = r > 0.0 and r < CELL.y
		front.position = Vector2(middle, TOP + roundf(r))
		front.frame = Game.now() / 70 % 3
		shade.visible = false
		if rose >= 0:
			_rises(Game.now() - rose)
		queue_redraw()

	func _rises(ms: int) -> void:
		## Up out of the picture, over the golem, and down, point first.
		if ms < RISES:
			var u := maxf(0.0, (ms - 120.0) / (RISES - 120.0))
			position.y = -roundf(RISES_BY * u * u)
			return
		var head := it.global_position + Vector2(0, -92)
		position.x = roundf(head.x - middle)
		var u := clampf((ms - RISES - 420.0) / 190.0, 0.0, 1.0)
		position.y = roundf(head.y - TOP - 234.0 - RISES_BY * (1.0 - u * u))
		shade.visible = not fell
		shade.position = Vector2(middle, it.global_position.y - position.y)
		shade.frame = clampi((ms - RISES) / 130, 0, 4)
		if u >= 1.0 and not fell:
			fell = true
			it.takes("great", it.global_position)
		if ms > RISES + 610 + 260:
			for i in 5:
				Smithy.shards(get_parent(), it.global_position + Vector2(randf_range(-6, 6), 4), 4, BRIGHT, 90.0 + i * 42.0, 14.0)
			ends()

	func _draw() -> void:
		if began < 0:
			return
		var r := rows()
		var h := heat()
		var at := Vector2(middle - CELL.x / 2.0, TOP)
		for i in 3:
			var a: int = PARTS[i]
			var b := mini(PARTS[i + 1], int(r))
			var col := 5 if done[i] else h
			if b > a:
				draw_texture_rect_region(sheet, Rect2(at + Vector2(26, a), Vector2(52, b - a)), Rect2(col * CELL.x + 26, a, 52, b - a))
			if i == 0 and r > GUARD[0]:                # its arms fill from the middle
				var half := minf(CELL.x / 2.0, roundf((r - GUARD[0]) * 1.4))
				draw_texture_rect_region(sheet, Rect2(at + Vector2(CELL.x / 2.0 - half, GUARD[0] - 2), Vector2(half * 2.0, 16)), Rect2(col * CELL.x + CELL.x / 2.0 - half, GUARD[0] - 2, half * 2.0, 16))


class Channel extends Node2D:
	## Along the wall, from the middle to both sides.
	const AT := Vector2(-14, 42)
	const CELL := Vector2(268, 22)
	const FROM := 43.0                                 # y: there it burns
	const TILL := 51.0
	var it: CinderGolem
	var sheet := Game.tex(SHEET % "runner")

	func _init() -> void:
		z_index = -8

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var lit := it.greats.filter(func(g): return g.there())
		if lit.is_empty():
			return
		var u := minf(134.0, roundf(lit[0].along()))
		var from := 120.0 - (u if it.greats[0].began >= 0 else 0.0)
		var till := 120.0 + (u if it.greats[2].began >= 0 else 0.0)
		if till > from:
			draw_texture_rect_region(sheet, Rect2(from, AT.y, till - from, CELL.y), Rect2(from - AT.x, lit[0].heat() * CELL.y, till - from, CELL.y))


class Flaw extends Actor:
	## Here it isn't done yet.
	var great: Great
	var i := 0
	var lure := Lure.new(Vector2.ZERO)

	func _ready() -> void:
		add_to_group("smithy")
		thing = true
		box = Drift.NOBODY
		high = 0.0
		z_index = -5
		make_sprite(Game.tex(SHEET % "flaw"), Vector2i(48, 28), Vector2i(24, 14), Vector2i.ZERO)
		add_child(lure)
		sprite.visible = false

	func nearest(at: Vector2) -> Vector2:
		## (Its blade is broad: he needn't lean over it.)
		return at.clamp(global_position - Vector2(16, 9), global_position + Vector2(16, 9))

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var on: bool = great.there() and great.rows() > global_position.y - Great.TOP + 12.0 and great.heat() < Great.HEATS.size() and not great.done[i]
		if on != is_in_group("foe"):
			if on:
				add_to_group("foe")
			else:
				remove_from_group("foe")
		sprite.visible = on
		sprite.frame = Game.now() / 110 % 4
		lure.shows(9, on)

	func take_hit(_damage: int, _at: Vector2, _tier: Dictionary, _stun := 0) -> void:
		if not great.done[i]:
			remove_from_group("foe")
			great.takes(i)


class Drop extends Node2D:
	## A drop of iron out of the flaw that it struck: up, over, and down on its ring.
	const WIDE := 26.0                                 # px over the ground
	const HIGH := 74.0
	var it: CinderGolem
	var from := Vector2.ZERO
	var goal := Vector2.ZERO
	var born := Game.now()                             # (some set out later)
	var flies := 640                                   # ms
	var landed := false
	var marker := Boss.Marker.new()
	var shadow := Actor.make_shadow(Vector2i(14, 5))
	var gob := Dunes.picture("gob", Vector2i(28, 28), Vector2i(14, 14))

	func _ready() -> void:
		add_to_group("smithy")
		add_child(shadow)
		add_child(gob)
		marker.z_index = -1
		marker.tone = it.marker.tone
		marker.top = WALL
		get_parent().add_child(marker)
		marker.mark(goal, WIDE)
		marker.lean = GROUND.y
		_process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		marker.visible = ms >= 0 and (not landed or marker.visible)
		if ms < 0:
			return
		var k := minf(1.0, float(ms) / flies)
		position = from.lerp(goal, k).round()
		gob.position.y = -roundf(4.0 * HIGH * k * (1.0 - k))
		gob.frame = ms / 66 % 4
		if not landed:
			marker.progress = k
		if k >= 1.0 and not landed:
			landed = true
			gob.visible = false
			shadow.visible = false
			marker.land()
			Smithy.gush(get_parent(), goal)
			it._soots(goal, 18.0)
			var hero := Lesson.hero_of(self)
			if hero and marker.holds(hero.global_position):
				it.harms(hero, "drop", goal)
		if ms > flies + 100:
			queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Splinter extends Node2D:
	## A piece of a great one: any way it likes, at a speed of its own, and once off a wall, anywhere. Then it is done for.
	const WIDE := 15.0                                 # px over the ground
	const WALLS := Rect2(Stage.LEFT + 5, 46, Stage.BROAD - 10, 254)
	var it: CinderGolem
	var way := Vector2.RIGHT                           # over the ground, as it lies
	var fast := 150.0                                  # px a second
	var left := 1                                      # walls
	var born := Game.now()
	var spin := 40 + randi() % 30                      # ms for a twelfth of a turn,
	var turns := 1 if randi() % 2 else -1              # and which way round
	var kind := randi() % 3
	var shade := Actor.make_shadow(Vector2i(17, 6))
	var chip := Smithy.picture("chip", Vector2i(36, 36), Vector2i(18, 28))

	static func flies(it_: CinderGolem, at: Vector2, angle: float, fast_: float) -> void:
		var s := Splinter.new()
		s.it = it_
		s.position = at
		s.way = Smithy.toward(angle)
		s.fast = fast_
		s.add_child(s.shade)
		s.add_child(s.chip)
		s.add_to_group("smithy")
		it_.get_parent().add_child(s)

	func _physics_process(dt: float) -> void:
		position += way * fast * dt
		var side := position.x < WALLS.position.x or position.x > WALLS.end.x
		var end := position.y < WALLS.position.y or position.y > WALLS.end.y
		if side or end:
			position = position.clamp(WALLS.position, WALLS.end)
			left -= 1
			if left < 0:
				_breaks()
				return
			var off := Smithy.toward((Vector2(-way.x if side else way.x, -way.y if end else way.y) / GROUND).angle() + randf_range(-0.44, 0.44))
			if side:
				off.x = maxf(0.2, absf(off.x)) * (1.0 if position.x <= WALLS.position.x else -1.0)
			if end:
				off.y = maxf(0.1, absf(off.y)) * (1.0 if position.y <= WALLS.position.y else -1.0)
			way = off
			Smithy.once(get_parent(), "ting", Vector2i(72, 72), Vector2i(36, 36), position + Vector2(0, -10), 0, 3, 40)
		chip.frame = kind * 12 + posmod((Game.now() - born) / spin * turns, 12)
		var hero := Lesson.hero_of(self)
		if hero and hero.sprite.position.y >= 0.0 and Smithy.far(hero.global_position, position) < WIDE and it.harms(hero, "splinter", position - way * 10.0):
			_breaks()

	func _breaks() -> void:
		Smithy.shards(get_parent(), position, 4, BLACK, 8.0)
		Smithy.puff(get_parent(), position + Vector2(0, -6), 0, 0)
		queue_free()

	func _draw() -> void:
		Mirrors.ring(self, Vector2.ZERO, WIDE, it.marker.tone)


class Crucible extends Sprite2D:
	## It hangs over the hearth. It tips when its chain is pulled, and in the end it cracks.
	const MOUTH := Vector2(120, 34)
	const ROWS := {"hangs": [0, 200, true], "tips": [1, 150, false], "pours": [2, 90, true], "rights": [1, 110, false], "cracks": [3, 170, false]}
	var how := "hangs"
	var since := Game.now()
	var cracks_at := -1

	func _init() -> void:
		Smithy.dress(self, "crucible", Vector2i(96, 128), Vector2i.ZERO)
		position = Vector2(72, -48)                    # (its chain goes up out of the picture)
		z_index = -4

	func turns(to: String) -> void:
		how = to
		since = Game.now()

	func _process(_dt: float) -> void:
		var a: Array = ROWS[how]
		var f := (Game.now() - since) / int(a[1])
		if how == "rights" and f > 3:
			turns("hangs")
			return
		f = f % 4 if a[2] else mini(f, 3)
		frame = int(a[0]) * 4 + (3 - f if how == "rights" else f)
		if cracks_at >= 0 and Game.now() >= cracks_at:
			cracks_at = -1
			turns("cracks")
			Game.shake(5, 420)
			Smithy.say(get_parent(), Vector2(120, 70), "CRACK!")
			Smithy.shards(get_parent(), Vector2(120, 62), 8, BLACK, 26.0)


class Embers extends Node2D:
	## They rise out of the hearth, and out of all that burns.
	const TONES := [Color8(0xFF, 0xD0, 0x6A), Color8(0xFF, 0x8A, 0x36), Color8(0xC8, 0x44, 0x2A)]
	var bits: Array = []                               # of each: where, how fast up, where in its sway, how long it still glows

	func _init() -> void:
		z_index = 6
		for i in 58:
			bits.append(_one(randf() * 3.0))

	func _one(left: float) -> Array:
		return [Vector2(Stage.LEFT - 20.0 + randf() * (Stage.BROAD + 40.0), 40.0 + randf() * 270.0), 9.0 + randf() * 14.0, randf() * TAU, left]

	func _process(dt: float) -> void:
		for i in bits.size():
			var b: Array = bits[i]
			b[0] += Vector2(6.0 * sin(Game.now() * 0.0016 + b[2]), -b[1]) * dt
			b[3] -= dt
			if b[3] <= 0.0 or b[0].y < 20.0:
				bits[i] = _one(1.6 + randf() * 2.4)
		queue_redraw()

	func _draw() -> void:
		for b: Array in bits:
			draw_rect(Rect2(b[0].round(), Vector2.ONE), TONES[0 if b[3] > 1.6 else 1 if b[3] > 0.6 else 2])


class Draught extends Node2D:
	## It breathes in: all that is loose flies to its grate.
	const TONES := [Color8(0xE8, 0xDA, 0xE6), Color8(0xB4, 0xA2, 0xB8), Color8(0xFF, 0xB0, 0x58)]
	var blows := false
	var way := 0.0
	var bits: Array = []                               # of each: where it comes from, since when, its tone

	func _init() -> void:
		z_index = 2

	func _process(_dt: float) -> void:
		var t := Game.now()
		bits = bits.filter(func(b): return t - int(b[1]) < 460)
		if blows and bits.size() < 26:
			bits.append([Smithy.toward(way + randf_range(-0.6, 0.6)) * randf_range(60.0, 150.0) + Vector2(0, 14), t, randi() % 3])
		queue_redraw()

	func _draw() -> void:
		for b: Array in bits:
			var u := (Game.now() - int(b[1])) / 460.0
			for i in 3:                                # (a short streak)
				var k := minf(1.0, u + i * 0.02)
				draw_rect(Rect2((b[0] * (1.0 - k * k)).round(), Vector2.ONE), TONES[b[2]])
