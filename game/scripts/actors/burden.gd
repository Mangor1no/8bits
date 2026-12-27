class_name Burden
extends RefCounted
## What the fight with the Hollow Keeper is made of (hollow_keeper.gd; the pictures: art/src/handdrawn/hollowkeeper/things.py). He carries the Night, and it is too much for one. What breaks off it has
## two footprints under it, as his lessons had (lesson.gd): whoever stands in them as it comes down has it on his own back, and with the next blow it goes back to him. What nobody catches is smashed, and
## leaves a pool. All of it is one Night: in him, in the pieces, in the pools and in the gate are the same stars, and they stand still, whatever moves in front of them (window.gdshader).
## Field: the ground, the gate, and the sky in all of it. Piece: one breaks off, and Bits: splinters round it. Load: what Lio has on his back. Back: it goes home. Smash, Pool: nobody was there. Blade: he
## puts his sword into the dark at his feet, and it comes out of theirs, again and again (Sword). Wave: a cut that has left the blade. Low: the cut itself, and the ground that breaks up under his foot.
## Crack: he has split it. Ban: all of the field, but for one place; Rain: he can't hold it; Rush: it runs over all of it. Half: of his helm. Flood: at the end they run together. Dusk: his lantern.
## Page: what he wrote. Words: what is said.

const SHEET := "enemies/keeper-21-%s.png"
const PICTURES := ["ground", "stars", "shard", "smash", "pool", "blade", "sweep", "quake", "load", "helm", "page", "word"]
const LETTERS := "ACDEFGHIKLMNOPRSTUVWY.,?'-!"
const LONG := [5, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1, 2, 1]
const LIES := 0.5                                      # so flat lie the pools, and the blades over them (rings and footprints: Lesson.FLAT)
const ARENA := Rect2(Stage.LEFT, 44, Stage.BROAD, 260)         # the field,
const FALLS := Rect2(Stage.LEFT + 18, 106, Stage.BROAD - 36, 184)     # and where something can fall
const ALL := Rect2(-380, 46, 1000, 406)                # all of the ground that one sees, on the widest screen, too
const GATE := Rect2(66, 34, 108, 60)                   # black stone

static var seen: ShaderMaterial                        # what one looks through
static var low: ShaderMaterial                         # (and what lies on the ground: none of it on the sky)


static func glass() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/window.gdshader")
	m.set_shader_parameter("night", Game.tex(SHEET % "stars"))
	return m


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	s.material = seen
	return s


static func way16(to: Vector2, flat: float) -> int:
	return posmod(roundi((to / Vector2(1, flat)).angle() / TAU * 16.0), 16)


static func toward16(way: int, flat: float) -> Vector2:
	return Vector2.from_angle(way * TAU / 16.0) * Vector2(1, flat)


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
	w.position = Vector2(clampf(at.x - x / 2.0, Stage.LEFT + 6.0, maxf(Stage.LEFT + 6.0, Stage.RIGHT - 6.0 - x)), maxf(16.0, at.y)).round()
	w.add_to_group("words")
	parent.add_child(w)


class Field extends Sprite2D:
	## A dead field, and a gate in it that leads nowhere. It is full of the Night.
	const PASSES := 300                                # ms: it goes by a px
	const BEATS := 640
	const GOES := 240                                  # ms: a drawing, as the stars go out
	var others: Array[ShaderMaterial] = []             # who else has a window
	var out := -1                                      # since then they go out

	func _init() -> void:
		Burden.seen = Burden.glass()
		Burden.low = Burden.glass()
		Burden.low.set_shader_parameter("above", 46.0)
		others.append(Burden.seen)
		others.append(Burden.low)
		Burden.dress(self, "ground", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
		z_index = -8

	func _process(_dt: float) -> void:
		var t := Game.now()
		for m in others:
			m.set_shader_parameter("sky", mini(5, 2 + (t - out) / GOES) if out >= 0 else t / BEATS % 2)
			m.set_shader_parameter("drift", Vector2(t / PASSES % 256, 0))


class Piece extends Node2D:
	## Up it goes, out of the picture, and down again; and there it says where it will fall, and where one has to stand.
	const GOES := 380                                  # ms: so long one sees it go,
	const COMES := 420                                 # and come
	const HIGH := 250.0
	const RING := 46.0
	const CALLS := 1000                                # ms: so long before it falls the footprints call him
	const BITS := 5                                    # so many splinters come down round it
	var it: HollowKeeper
	var kind := 0
	var from := Vector2.ZERO                           # where it broke off, seen from where it will fall
	var born := 0
	var due := 0
	var bits: Array[Bit] = []
	var ring := Boss.Marker.new()
	var feet: Lesson.Feet
	var shown := Burden.picture("shard", Vector2i(52, 48), Vector2i(26, 26))
	var shade := Actor.make_shadow(Vector2i(9, 5))
	var shades: Array[ImageTexture] = [Actor.blob(9, 5), Actor.blob(19, 9), Actor.blob(29, 13)]

	static func breaks_off(it_: HollowKeeper, from_: Vector2, to: Vector2, kind_: int, ms: int) -> Piece:
		var p := Piece.new()
		p.it = it_
		p.kind = kind_
		p.position = to.round()
		p.from = from_ - p.position
		p.born = Game.now()
		p.due = p.born + ms
		p.add_to_group("burden")
		p.add_child(p.shade)
		p.add_child(p.shown)
		var parent := it_.get_parent()
		p.ring.mark(p.position, RING)
		p.ring.z_index = -2
		parent.add_child(p.ring)
		var hero := Lesson.hero_of(it_)
		p.feet = Lesson.Feet.lie(parent, p.position, Actor.dir8(it_.global_position - p.position) if hero else 6)
		parent.add_child(p)
		p._process(0.0)
		var a := randf() * TAU
		for i in BITS:
			var to_ := p.position + Lesson.toward(a + (i + randf() * 0.5) * TAU / BITS) * RING * (0.86 if i % 2 else 0.62)
			p.bits.append(Bit.comes(parent, to_, 3 + i % 2, ms + 40 + 45 * i))
		return p

	func calls_off() -> void:
		## (he can't be hurt by it any more)
		if is_queued_for_deletion():
			return
		if is_instance_valid(feet) and feet.ended < 0:
			feet.ends()
		ring.queue_free()
		for b in bits:
			if is_instance_valid(b):
				b.queue_free()
		Smash.goes(get_parent(), position, true)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if t >= due - CALLS and not feet.live:
			feet.calls(due)
		if t < due:
			return
		var hero := Lesson.hero_of(self)
		var took := hero != null and not hero.dead and feet.took() and it.carries(hero)
		ring.land()
		ring.get_tree().create_timer(0.1).timeout.connect(ring.queue_free)
		feet.ends(took)
		if took:
			Lesson.Once.clang(get_parent(), hero.global_position + Vector2(0, -26))
			Game.shake(3, 180)
		else:
			Smash.goes(get_parent(), position)
			Game.shake(3, 200)
			Pool.opens(get_parent(), position)
			if hero and ring.holds(hero.global_position):
				it.harms(hero, "piece", position)
		queue_free()

	func _process(_dt: float) -> void:
		var t := Game.now()
		var on := t - born
		var left := due - t
		ring.progress = clampf(float(on) / maxi(1, due - born), 0.0, 1.0)
		if on < GOES:
			var k := float(on) / GOES
			shown.position = Vector2(from.x * (1.0 - 0.4 * k), from.y - HIGH * k * k).round()
		else:
			var k := clampf(1.0 - float(left) / COMES, 0.0, 1.0)
			shown.position = Vector2(roundf(10.0 * (1.0 - k)), -8.0 - roundf(HIGH * (1.0 - k * k)))
		shown.visible = on < GOES or left < COMES
		shown.frame = kind * 8 + on / 83 % 8
		shade.visible = left < 900
		shade.texture = shades[clampi(2 - left / 300, 0, 2)]
		shade.offset = Vector2.ZERO


class Bit extends Node2D:
	## A splinter of it. That comes down out of the picture, too.
	var kind := 3
	var born := Game.now()
	var due := 0
	var lands := Callable()
	var shown := Burden.picture("shard", Vector2i(52, 48), Vector2i(26, 26))
	var shade := Actor.make_shadow(Vector2i(5, 3))
	var shades: Array[ImageTexture] = [Actor.blob(9, 5), Actor.blob(15, 7)]

	static func comes(parent: Node, at: Vector2, kind_: int, ms: int, lands_ := Callable()) -> Bit:
		var b := Bit.new()
		b.position = at.round()
		b.kind = kind_
		b.due = b.born + ms
		b.lands = lands_
		b.add_child(b.shade)
		b.add_child(b.shown)
		parent.add_child(b)
		b._process(0.0)
		return b

	func _process(_dt: float) -> void:
		var left := due - Game.now()
		if left <= 0:
			if Burden.ARENA.grow(8).has_point(position) and position.y > 50.0:
				Smash.splinter(get_parent(), position)
			if lands.is_valid():
				lands.call()
			queue_free()
			return
		var k := clampf(1.0 - float(left) / Piece.COMES, 0.0, 1.0)
		shown.visible = left < Piece.COMES
		shown.position = Vector2(roundf(8.0 * (1.0 - k)), -5.0 - roundf(Piece.HIGH * (1.0 - k * k)))
		shown.frame = kind * 8 + ((Game.now() - born) / 62 + kind * 3) % 8
		shade.visible = left < 700
		shade.texture = shades[1 if left < 260 else 0]
		shade.offset = Vector2.ZERO


class Smash extends Sprite2D:
	## Nobody was there.
	const STEP := 66
	var step := STEP
	var row := 0
	var born := Game.now()

	static func goes(parent: Node, at: Vector2, small := false) -> Smash:
		return _new(parent, at, 0, -STEP * 4 if small else 0)                 # (small: only its splinters)

	static func splinter(parent: Node, at: Vector2, late := 0) -> Smash:
		return _new(parent, at, 1, late)

	static func _new(parent: Node, at: Vector2, row_: int, late: int) -> Smash:
		var s := Smash.new()
		Burden.dress(s, "smash", Vector2i(112, 72), Vector2i(56, 46))
		s.position = at.round()
		s.row = row_
		s.step = 58 if row_ else STEP
		s.born += late
		parent.add_child(s)
		s._process(0.0)
		return s

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		if ms / step >= hframes:
			queue_free()
		elif visible:
			frame = row * hframes + ms / step


class Low extends Sprite2D:
	## What lies on the ground, under everybody, and not on the sky.
	var from := 0                                      # its first drawing,
	var many := 1
	var step := 66                                     # ms: each of them,
	var holds := 0                                     # and how long the last one stays
	var born := Game.now()

	static func sweep(parent: Node, at: Vector2, way8: int, again: bool) -> Low:
		## His cut. The air is open as far as it goes, and there are the stars.
		return _new(parent, "sweep", Vector2i(116, 80), at, way8 * 10 + (5 if again else 0), 5, 66, 0)

	static func quake(parent: Node, at: Vector2, big: int) -> Low:
		## His foot. The ground breaks up, falls back, and has cracks.
		return _new(parent, "quake", Vector2i(116, 98), at, big * 8, 8, 75, 420)

	static func _new(parent: Node, name_: String, foot: Vector2i, at: Vector2, from_: int, many_: int, step_: int, holds_: int) -> Low:
		var l := Low.new()
		Burden.dress(l, name_, Vector2i(232, 152), foot)
		l.material = Burden.low
		l.from = from_
		l.many = many_
		l.step = step_
		l.holds = holds_
		l.position = at.round()
		l.z_index = -5
		parent.add_child(l)
		l._process(0.0)
		return l

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms >= many * step + holds:
			queue_free()
		else:
			frame = from + mini(many - 1, ms / step)


class Load extends Node2D:
	## What Lio has on his back: one, or two. For more it takes more than one.
	const MOST := 2
	const UP := [[22, 25, 26, 25, 22, 18, 17, 18], [18, 19, 20, 19, 18, 17, 17, 17]]           # px over his feet, in each view: what is behind his back lies higher in the picture as he faces us
	var hero: Hero
	var many := 0
	var since := 0
	var shown := Burden.picture("load", Vector2i(56, 44), Vector2i(28, 30))

	func _init() -> void:
		add_child(shown)
		visible = false

	func takes() -> bool:
		if many >= MOST:
			return false
		many += 1
		since = Game.now()
		return true

	func gives() -> int:
		var n := many
		many = 0
		return n

	func _process(_dt: float) -> void:
		visible = many > 0
		if not visible:
			return
		show_behind_parent = not hero.dir in [5, 6, 7]
		shown.frame = (mini(many, MOST) - 1) * 8 + hero.dir
		var ms := Game.now() - since
		shown.position = Vector2(0, (4 if ms < 70 else 2 if ms < 140 else 0) + (float(Game.now() / 180 % 2) if hero.velocity.length() > 20.0 else 0.0) - UP[mini(many, MOST) - 1][hero.dir])


class Back extends Node2D:
	## It goes back to him whose it is, and it is gold.
	const TAKES := 140.0
	var it: HollowKeeper
	var from := Vector2.ZERO
	var kind := 0
	var born := Game.now()
	var lit := 0
	var shown := Burden.picture("shard", Vector2i(52, 48), Vector2i(26, 26))

	static func goes(it_: HollowKeeper, from_: Vector2, kind_: int, late := 0) -> void:
		var b := Back.new()
		b.it = it_
		b.from = from_
		b.kind = kind_
		b.born += late
		b.position = from_
		b.z_index = 3
		b.visible = false
		b.add_child(b.shown)
		it_.get_parent().add_child(b)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		if not visible:
			return
		var to := it.global_position + Vector2(0, -52)
		var k := clampf(ms / TAKES, 0.0, 1.0)
		position = from.lerp(to, k).round()
		shown.frame = kind * 8 + ms / 40 % 8
		if ms / 26 > lit:
			lit = ms / 26
			var f := Lesson.Once.flame(get_parent(), position + Vector2(0, 8), true)
			f.z_index = 3
		if k >= 1.0:
			Lesson.Once.clang(get_parent(), to)
			Smash.goes(get_parent(), it.global_position + Vector2(0, -44), true).z_index = 3
			queue_free()


class Hole extends Sprite2D:
	## In the ground, with the sky in it. Where two of them meet they are one: what is inside them lies over all their rims.
	const STEP := 83
	var row := 0
	var born := Game.now()
	var ends_at := 0
	var inside := Sprite2D.new()

	func _init() -> void:
		Burden.dress(self, "pool", Vector2i(72, 44), Vector2i(36, 22))
		Burden.dress(inside, "pool", Vector2i(72, 44), Vector2i(36, 22))
		z_index = -7
		inside.z_index = 1
		add_child(inside)

	func _process(_dt: float) -> void:
		var t := Game.now()
		visible = t >= born
		var f := maxi(0, t - born)
		f = f / STEP if f < STEP * 4 else 4 + (f - STEP * 4) / 190 % 4
		if t >= ends_at:
			f = 8 + (t - ends_at) / 100
			if f > 11:
				queue_free()
				return
		frame = row * 12 + f
		inside.frame = frame + 24


class Pool extends Hole:
	## Nobody has caught it. Now there is the Night.
	const LASTS := 11000                               # ms: then it dries up
	const MOST := 8
	const NEAR := 30.0                                 # px: nearer to another it runs into it
	var used := 0                                      # when his sword last came out of it

	static func at_his_feet(parent: Node, at: Vector2, ms: int) -> void:
		## Into this one he puts his sword. (It is his own: nothing comes out of it.)
		var p := Pool.new()
		p.position = at.round()
		p.ends_at = p.born + ms
		parent.add_child(p)

	static func opens(parent: Node, at: Vector2) -> Pool:
		at = at.clamp(Burden.FALLS.position, Burden.FALLS.end).round()
		var there := all(parent)
		for q in there:
			if ((q.position - at) / Vector2(1, Burden.LIES)).length() < NEAR:
				q.ends_at = Game.now() + LASTS
				return q
		if there.size() >= MOST:
			there[0].closes()
		var p := Pool.new()
		p.row = there.size() % 2
		p.position = at
		p.ends_at = p.born + LASTS
		p.add_to_group("pools")
		parent.add_child(p)
		p._process(0.0)
		return p

	static func all(near: Node) -> Array[Pool]:
		## Those that are open, the oldest first.
		var out: Array[Pool] = []
		for p in near.get_tree().get_nodes_in_group("pools"):
			if not p.is_queued_for_deletion() and p.ends_at > Game.now():
				out.append(p)
		return out

	func closes() -> void:
		ends_at = mini(ends_at, Game.now())


class Crack extends Hole:
	## The ground breaks open before him, on and on. Each part of it strikes as it opens.
	const FROM := 34.0                                 # px before him,
	const GAP := 26.0
	const MANY := 9
	const BROAD := 28.0                                # to either side
	const EACH := 25                                   # ms: from one to the next
	const LASTS := 700
	var it: HollowKeeper
	var u := Vector2.RIGHT                             # on the screen
	var struck := false

	static func runs(it_: HollowKeeper, way: int) -> void:
		var u_ := Burden.toward16(way, Burden.LIES)
		for i in MANY:
			var at := it_.global_position + u_ * (FROM + i * GAP)
			if at.y < 52.0 or at.y > 318.0 or not Burden.ARENA.grow(30).has_point(at):
				return
			var c := Crack.new()
			c.it = it_
			c.u = u_
			c.row = i % 2
			c.position = at.round()
			c.born += i * EACH
			c.ends_at = c.born + LASTS + i * 24
			c.add_to_group("cracks")
			it_.get_parent().add_child(c)
			c._process(0.0)

	func holds(p: Vector2) -> bool:
		var flat := Vector2(1, Burden.LIES)
		var way := (u / flat).normalized()
		var q := (p - position) / flat
		return absf(q.dot(way)) <= GAP * 0.62 and absf(q.cross(way)) <= BROAD

	func _physics_process(_dt: float) -> void:
		if struck or Game.now() < born:
			return
		struck = true
		Smash.splinter(get_parent(), position + Vector2(0, 2))
		if row:
			var side := Vector2(-u.y / Burden.LIES, u.x * Burden.LIES) * 22.0
			for k: float in [-1.0, 1.0]:
				Lesson.Once.flame(get_parent(), position + side * k, false, 40)
		var hero := Lesson.hero_of(self)
		if hero and holds(hero.global_position):
			it.harms(hero, "chop", position - u * 14.0)


class Blade extends Node2D:
	## One stroke, and it comes out of the ground from every one of them on: his sword, again and again.
	const REACH := 152.0                               # px, over the ground
	const BROAD := 26.0
	const MANY := 10                                   # in two rows,
	const FROM := 12.0
	const GAP := 15.0
	const ASIDE := 13.0
	const EACH := 20                                   # ms: from one to the next
	var it: HollowKeeper
	var way := 0
	var told := Game.now()
	var due := 0
	var lane := Boss.Marker.new()

	static func comes(it_: HollowKeeper, pool: Pool, at: Vector2, ms: int) -> Blade:
		var b := Blade.new()
		b.it = it_
		b.position = pool.position
		b.way = Burden.way16(at - pool.position, Burden.LIES)
		b.due = b.told + ms
		b.add_to_group("burden")
		b.lane.mark(b.position, BROAD, Burden.toward16(b.way, Burden.LIES) * REACH)
		b.lane.lean = Burden.LIES
		b.lane.z_index = -2
		it_.get_parent().add_child(b.lane)
		it_.get_parent().add_child(b)
		return b

	func calls_off() -> void:
		lane.queue_free()
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - due
		lane.progress = clampf(1.0 + float(ms) / maxi(1, due - told), 0.0, 1.0)
		if ms < 0:
			return
		var u := Burden.toward16(way, Burden.LIES)
		var side := Vector2(-u.y / Burden.LIES, u.x * Burden.LIES) * ASIDE
		for i in MANY:
			var at := position + u * (FROM + i * GAP) + side * (1.0 if i % 2 else -1.0)
			if at.y > 50.0 and at.y < 312.0:
				Sword.comes(get_parent(), at, way, i * EACH)
		lane.land()
		lane.get_tree().create_timer(0.1).timeout.connect(lane.queue_free)
		var hero := Lesson.hero_of(self)
		if hero and lane.holds(hero.global_position):
			it.harms(hero, "blade", position)
		queue_free()


class Sword extends Sprite2D:
	const MS := [50, 83, 83, 200, 83]                  # its point, all of it, a little further, there it stands, back it goes
	var way := 0
	var born := Game.now()

	static func comes(parent: Node, at: Vector2, way_: int, late: int) -> void:
		var s := Sword.new()
		Burden.dress(s, "blade", Vector2i(132, 104), Vector2i(66, 66))
		s.way = way_
		s.born += late
		s.position = at.round()
		parent.add_child(s)
		s._process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		visible = ms >= 0
		var f := 0
		while f < MS.size() and ms >= int(MS[f]):
			ms -= int(MS[f])
			f += 1
		if f >= MS.size():
			queue_free()
		elif visible:
			frame = f * 16 + way


class Wave extends Node2D:
	## The Flare Slash. It isn't gold any more.
	const FAST := 287.0                                # px a second, over the ground
	const BROAD := 28.0                                # to either side: as broad as one sees it
	const TOLD := 560                                  # ms: so long the line lies there (Lio can walk out of it)
	var it: HollowKeeper
	var way := 0
	var told := Game.now()
	var born := 0
	var gold := false                                  # (his is)
	var gone := 0.0                                    # px
	var u := Vector2.RIGHT
	var harmless := false
	var lane := Boss.Marker.new()
	var shown := Lesson.picture("slash", Vector2i(120, 120), Vector2i(60, 70))

	static func goes(it_: HollowKeeper, from: Vector2, at: Vector2, ms: int, gold_ := false) -> Wave:
		var w := Wave.new()
		w.it = it_
		w.way = Burden.way16(at - from, Lesson.FLAT)
		w.u = Burden.toward16(w.way, Lesson.FLAT)
		w.position = from
		w.born = w.told + ms
		w.gold = gold_
		w.harmless = gold_
		w.shown.visible = false
		w.add_child(w.shown)
		w.add_to_group("burden")
		var parent := it_.get_parent()
		if not gold_:
			w.lane.mark(from, BROAD, w.u * edge(from, w.u))
			w.lane.z_index = -2
		w.lane.visible = not gold_
		parent.add_child(w.lane)
		parent.add_child(w)
		return w

	static func edge(from: Vector2, u_: Vector2) -> float:
		## So far it is from there to the end of the field.
		var far := 700.0
		for axis in 2:
			if absf(u_[axis]) > 0.001:
				var to: float = Burden.ARENA.end[axis] if u_[axis] > 0.0 else Burden.ARENA.position[axis]
				far = minf(far, maxf(0.0, (to - from[axis]) / u_[axis]))
		return far

	func calls_off() -> void:
		if Game.now() < born:
			lane.queue_free()
			queue_free()

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if t < born:
			lane.progress = clampf(float(t - told) / maxi(1, born - told), 0.0, 1.0)
			return
		if not shown.visible:
			shown.visible = true
			lane.land()
		position += u * FAST * (1.5 if gold else 1.0) * dt
		shown.frame = way * 6 + (3 if gold else 0) + t / 60 % 3
		var hero := Lesson.hero_of(self)
		if hero and not harmless and Lesson.far(hero.global_position, position) < BROAD:
			harmless = it.harms(hero, "wave", position - u * 8.0)
		if not Burden.ARENA.grow(40).has_point(position):
			lane.queue_free()
			queue_free()


class Ban extends Node2D:
	## He holds all of it over his head, and there is one place beside him.
	const HOLE := 16.0
	var place := Vector2.ZERO
	var progress := 0.0

	func _init() -> void:
		z_index = -2
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/ban.gdshader")

	func holds(p: Vector2) -> bool:
		return Lesson.far(p, place) > HOLE

	func _process(_dt: float) -> void:
		material.set_shader_parameter("at", place)
		material.set_shader_parameter("hole", HOLE)
		material.set_shader_parameter("fill", ceilf(progress * 6.0) / 6.0)

	func _draw() -> void:
		draw_rect(Burden.ALL, Color.WHITE)


class Rain extends Node2D:
	## He can't hold it: a splinter comes down, and there is a red ring where it will.
	const R := 24.0                                    # px, over the ground
	const TAKES := 590                                 # ms
	var it: HollowKeeper
	var born := Game.now()
	var ring := Boss.Marker.new()
	var bit: Bit

	static func falls(it_: HollowKeeper, at: Vector2) -> Rain:
		var r := Rain.new()
		r.it = it_
		r.position = at.round()
		r.add_to_group("burden")
		r.ring.mark(r.position, R)
		r.ring.z_index = -2
		it_.get_parent().add_child(r.ring)
		it_.get_parent().add_child(r)
		r.bit = Bit.comes(it_.get_parent(), at, 3 + randi() % 2, TAKES)
		return r

	func calls_off() -> void:
		if is_queued_for_deletion():
			return
		if is_instance_valid(bit):
			bit.queue_free()
		ring.queue_free()
		queue_free()

	func _physics_process(_dt: float) -> void:
		var k := float(Game.now() - born) / TAKES
		ring.progress = minf(1.0, k)
		if k < 1.0:
			return
		ring.land()
		ring.get_tree().create_timer(0.1).timeout.connect(ring.queue_free)
		var hero := Lesson.hero_of(self)
		if hero and ring.holds(hero.global_position):
			it.harms(hero, "bit", position)
		queue_free()


class Rush extends Node2D:
	## And as it comes down it runs over all of the field, out from him; but for that one place.
	const TAKES := 1180                                # ms
	const FAST := 0.86                                 # px a ms, over the ground
	var began := Game.now()

	static func runs(parent: Node, from: Vector2, free_: Vector2) -> Rush:
		var r := Rush.new()
		r.material = Burden.glass()
		r.material.set_shader_parameter("pools", PackedVector2Array([from, from, from, from, from, from]))
		r.material.set_shader_parameter("left_free", Vector3(free_.x, free_.y, Ban.HOLE + 3.0))
		r.z_index = -4
		parent.add_child(r)
		r._process(0.0)
		return r

	func _process(_dt: float) -> void:
		var ms := Game.now() - began
		var front := 20.0 + ms * FAST
		material.set_shader_parameter("rush", Vector2(front, front - 130.0 - ms * 0.16))
		if ms > TAKES:
			queue_free()

	func _draw() -> void:
		draw_rect(Burden.ALL, Color.WHITE)


class Half extends Node2D:
	## His helm is in two. It stays where it falls.
	const COMES := 430.0                               # ms
	var row := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var high := 40.0
	var born := Game.now()
	var shown := Burden.picture("helm", Vector2i(44, 40), Vector2i(22, 26))

	static func falls(parent: Node, row_: int, from_: Vector2, to_: Vector2, high_: float) -> Half:
		var h := Half.new()
		h.row = row_
		h.from = from_
		h.to = to_.clamp(Burden.FALLS.position, Burden.FALLS.end).round()
		h.high = high_
		h.z_index = -3
		h.add_child(h.shown)
		h.add_to_group("halves")
		parent.add_child(h)
		h._process(0.0)
		return h

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := clampf(ms / COMES, 0.0, 1.0)
		var up := high * (1.0 - k * k)
		if k >= 1.0:                                   # once more, a little
			up = 6.0 * sin(PI * clampf((ms - COMES) / 190.0, 0.0, 1.0))
		position = from.lerp(to, k).round()
		shown.position = Vector2(0, -roundf(up))
		shown.frame = row * 6 + (ms / 80 % 4 if k < 1.0 else 4 if ms < COMES + 260 else 5)


class Flood extends Node2D:
	## Six of them, and they run together.
	const FAST := 0.2                                  # px a ms, over the ground
	var began := Game.now()
	var free_ := Vector3.ZERO                          # Lio's place

	static func runs(parent: Node, from: PackedVector2Array, free_: Vector3) -> Flood:
		var f := Flood.new()
		f.material = Burden.glass()
		f.material.set_shader_parameter("pools", from)
		f.material.set_shader_parameter("flood", 0.0)
		f.free_ = free_
		f.z_index = -4
		parent.add_child(f)
		return f

	func _process(_dt: float) -> void:
		material.set_shader_parameter("flood", 16.0 + (Game.now() - began) * FAST)
		material.set_shader_parameter("left_free", free_)

	func _draw() -> void:
		draw_rect(Burden.ALL, Color.WHITE)


class Dusk extends Node2D:
	## His lantern gives no light, it takes it: from the edges in, till there is none.
	const TAKES := 900.0                               # ms
	const MOST := 780.0
	const SMALL := 44.0                                # what there is then: one light
	var middle := Vector2.ZERO
	var wide := MOST
	var goal := -20.0
	var from := MOST
	var began := Game.now()

	func _init() -> void:
		z_index = 8
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/dark.gdshader")

	func _to(px: float) -> void:
		from = wide
		goal = px
		began = Game.now()

	func lights() -> void:
		_to(SMALL)

	func opens() -> void:
		_to(MOST)

	func _process(_dt: float) -> void:
		var k := clampf((Game.now() - began) / TAKES, 0.0, 1.0)
		wide = lerpf(from, goal, k * k if goal > from else 1.0 - (1.0 - k) * (1.0 - k))
		material.set_shader_parameter("middle", middle)
		material.set_shader_parameter("wide", wide)
		if goal == MOST and k >= 1.0:
			queue_free()

	func _draw() -> void:
		draw_rect(Stage.SEEN, Color.WHITE)


class Page extends Sprite2D:
	## Six pairs of footprints, round one light.
	const COMES := 1500.0
	var to := Vector2.ZERO
	var born := Game.now()

	static func falls(parent: Node, to_: Vector2) -> Page:
		var p := Page.new()
		Burden.dress(p, "page", Vector2i(48, 60), Vector2i(24, 30))
		p.to = to_
		p.position = to_ - Vector2(0, 90)
		p.z_index = -2
		parent.add_child(p)
		return p

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := clampf(ms / COMES, 0.0, 1.0)
		position = Vector2(to.x + roundf(9.0 * sin(k * 9.0) * (1.0 - k)), roundf(to.y - 90.0 * (1.0 - k)))
		frame = 1 if k < 1.0 else mini(5, 2 + (ms - int(COMES)) / 200)


class Words extends Node2D:
	## What he says, and what Lio does: letter by letter.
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
