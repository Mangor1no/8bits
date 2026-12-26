class_name Burden
extends RefCounted
## What the fight with the Hollow Keeper is made of (hollow_keeper.gd; the pictures: art/src/handdrawn/hollowkeeper/things.py). He carries the Night, and it is too much for one. What breaks off it has
## two footprints under it, as his lessons had (lesson.gd): whoever stands in them as it comes down has it on his own back, and with the next blow it goes back to him. What nobody catches is smashed, and
## leaves a pool. All of it is one Night: in him, in the pieces, in the pools and in the gate are the same stars, and they stand still, whatever moves in front of them (window.gdshader).
## Field: the ground, the gate, and the sky in all of it. Piece: one breaks off. Load: what Lio has on his back. Back: it goes home. Smash, Pool: nobody was there. Blade: he puts his sword into the dark
## at his feet, and it comes out of theirs. Wave: a cut that has left the blade. Ban: all of the field, but for one place. Half: of his helm. Flood: at the end they run together. Dusk: his lantern. Page: what he wrote. Words: what is said.

const SHEET := "enemies/keeper-21-%s.png"
const PICTURES := ["ground", "stars", "shard", "smash", "pool", "blade", "load", "helm", "page", "word"]
const LETTERS := "ACDEFGHIKLMNOPRSTUVWY.,?'-!"
const LONG := [5, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1, 2, 1]
const LIES := 0.5                                      # so flat lie the pools, and the blades over them (rings and footprints: Lesson.FLAT)
const ARENA := Rect2(0, 44, 240, 260)                  # what one sees of the field,
const FALLS := Rect2(16, 106, 208, 184)                # and where something can fall
const GATE := Rect2(66, 34, 108, 60)                   # black stone

static var seen: ShaderMaterial                        # what one looks through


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
	w.position = Vector2(clampf(at.x - x / 2.0, 6.0, maxf(6.0, 234.0 - x)), maxf(16.0, at.y)).round()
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
		others.append(Burden.seen)
		Burden.dress(self, "ground", Vector2i(240, 304), Vector2i.ZERO)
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
	const RING := 26.0
	const CALLS := 1100                                # ms: so long before it falls the footprints call him
	var it: HollowKeeper
	var kind := 0
	var from := Vector2.ZERO                           # where it broke off, seen from where it will fall
	var born := 0
	var due := 0
	var last := false                                  # one of the six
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
		return p

	func calls_off() -> void:
		## (he can't be hurt by it any more)
		if is_queued_for_deletion():
			return
		if is_instance_valid(feet) and feet.ended < 0:
			feet.ends()
		ring.queue_free()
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


class Smash extends Sprite2D:
	## Nobody was there.
	const STEP := 66
	var born := Game.now()

	static func goes(parent: Node, at: Vector2, small := false) -> Smash:
		var s := Smash.new()
		Burden.dress(s, "smash", Vector2i(112, 72), Vector2i(56, 46))
		s.position = at.round()
		if small:
			s.born -= STEP * 4                         # (only its splinters)
		parent.add_child(s)
		s._process(0.0)
		return s

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / STEP
		if f >= hframes:
			queue_free()
		else:
			frame = f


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


class Pool extends Sprite2D:
	## A hole in the ground, with the sky in it.
	const LASTS := 13000                               # ms: then it dries up
	const MOST := 6
	const NEAR := 20.0                                 # px: nearer to another it runs into it
	const STEP := 83
	var row := 0
	var born := Game.now()
	var ends_at := 0

	static func at_his_feet(parent: Node, at: Vector2, ms: int) -> void:
		## Into this one he puts his sword. (It is his own: nothing comes out of it.)
		var p := Pool.new()
		Burden.dress(p, "pool", Vector2i(52, 32), Vector2i(26, 16))
		p.position = at.round()
		p.ends_at = p.born + ms
		p.z_index = -7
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
		Burden.dress(p, "pool", Vector2i(52, 32), Vector2i(26, 16))
		p.row = there.size() % 2
		p.frame = p.row * 12
		p.position = at
		p.ends_at = p.born + LASTS
		p.z_index = -7
		p.add_to_group("pools")
		parent.add_child(p)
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

	func _process(_dt: float) -> void:
		var t := Game.now()
		var f := t - born
		f = f / STEP if f < STEP * 4 else 4 + (f - STEP * 4) / 190 % 4
		if t >= ends_at:
			f = 8 + (t - ends_at) / 100
			if f > 11:
				queue_free()
				return
		frame = row * 12 + f


class Blade extends Node2D:
	## One stroke, and it comes out of every one of them.
	const REACH := 84.0                                # px, over the ground
	const BROAD := 18.0
	const MS := [60, 83, 83, 260, 83]                  # its point, all of it, a little further, there it stands, back it goes
	var it: HollowKeeper
	var pool: Pool
	var way := 0
	var told := Game.now()
	var due := 0
	var struck := false
	var lane := Boss.Marker.new()
	var shown := Burden.picture("blade", Vector2i(216, 140), Vector2i(108, 74))

	static func comes(it_: HollowKeeper, pool_: Pool, at: Vector2, ms: int) -> Blade:
		var b := Blade.new()
		b.it = it_
		b.pool = pool_
		b.position = pool_.position
		b.way = Burden.way16(at - pool_.position, Burden.LIES)
		b.due = b.told + ms
		b.shown.visible = false
		b.add_child(b.shown)
		b.add_to_group("burden")
		b.lane.mark(b.position, BROAD, Burden.toward16(b.way, Burden.LIES) * REACH)
		b.lane.lean = Burden.LIES
		b.lane.z_index = -2
		it_.get_parent().add_child(b.lane)
		it_.get_parent().add_child(b)
		return b

	func calls_off() -> void:
		if Game.now() < due:
			lane.queue_free()
			queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - due
		lane.progress = clampf(1.0 + float(ms) / maxi(1, due - told), 0.0, 1.0)
		if ms < 0:
			return
		var f := 0
		while f < MS.size() and ms >= int(MS[f]):
			ms -= int(MS[f])
			f += 1
		if f >= MS.size():
			lane.queue_free()
			queue_free()
			return
		shown.visible = true
		shown.frame = f * 16 + way
		if f >= 1 and not struck:
			struck = true
			lane.land()
			var hero := Lesson.hero_of(self)
			if hero and lane.holds(hero.global_position):
				it.harms(hero, "blade", position)


class Wave extends Node2D:
	## The Flare Slash. It isn't gold any more.
	const FAST := 230.0                                # px a second, over the ground
	const BROAD := 18.0                                # to either side: as broad as one sees it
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
	var shown := Lesson.picture("flare", Vector2i(72, 72), Vector2i(36, 46))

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
		var far := 400.0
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
		if not Burden.ARENA.grow(26).has_point(position):
			lane.queue_free()
			queue_free()


class Ban extends Node2D:
	## He holds all of it over his head, and there is one place beside him.
	const HOLE := 15.0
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
		material.set_shader_parameter("fill", ceilf(progress * 5.0) / 5.0)

	func _draw() -> void:
		draw_rect(Rect2(0, 46, 240, 258), Color.WHITE)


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
	const FAST := 0.105                                # px a ms, over the ground
	var began := Game.now()
	var free_ := Vector3.ZERO                          # Lio's place

	static func runs(parent: Node, from: PackedVector2Array, free_: Vector3) -> Flood:
		var f := Flood.new()
		f.material = Burden.glass()
		f.material.set_shader_parameter("pools", from)
		f.material.set_shader_parameter("flood", 0.0)
		f.free_ = free_
		f.z_index = -6
		parent.add_child(f)
		return f

	func _process(_dt: float) -> void:
		material.set_shader_parameter("flood", 16.0 + (Game.now() - began) * FAST)
		material.set_shader_parameter("left_free", free_)

	func _draw() -> void:
		draw_rect(Rect2(0, 46, 240, 258), Color.WHITE)


class Dusk extends Node2D:
	## His lantern gives no light, it takes it: from the edges in, till there is none.
	const TAKES := 900.0                               # ms
	const MOST := 270.0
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
		draw_rect(Rect2(-8, -8, 256, 320), Color.WHITE)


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
