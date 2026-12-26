class_name Ranks
extends RefCounted
## What the Vanguard's fight is made of (long_night_vanguard.gd; the pictures: art/src/handdrawn/vanguard/things.py). A street of Concord, on the night when nobody came. The crowd stands shoulder to
## shoulder, and each one's shield covers the next, so nothing gets through; only the last in a row has nobody beside him. Trip that one, and they go down like dominoes, all the way to
## the one whom they carry.
## Street: the square behind the gate, and later the morning on it. Windows: one of each people, and their light on the stones; they shut, one after another. Soldier: one of the crowd. Rank: a row of
## them, that knows who covers whom, and falls. And their drill: Wheel, a line that goes round him like the hand of a clock. Train: they go where he went. Ring: round Lio. Lane: two
## rows, and the way between them. Waves: row after row, down the street.

const SHEET := "enemies/vanguard-%s.png"
const PICTURES := ["street", "dawn", "window", "pool", "soldier", "puddle", "splash", "crash", "swirl", "spark", "shard", "glint", "word"]
const LETTERS := "WEI?.CLANG"
enum { CROWD, HIS, RINGS }                             # who says it: the crowd, their captain, or iron
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const BESIDE := 16.0                                   # px over the ground, from one to the next
const IRON := [0, 0, 1]                                # splinters: of a shield,
const BRONZE := [2]                                    # of the captain's,
const GOLD := [3]                                      # and of somebody who has nobody beside him
const STREET := Rect2(-66, 46, 372, 250)               # where one of them can stand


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


static func say(parent: Node, at: Vector2, what: String, who := CROWD) -> void:
	Dunes.Words.say(parent, at, what, LETTERS, Game.tex(SHEET % "word"), who)


static func shards(parent: Node, at: Vector2, n: int, kinds: Array, up := 0.0, wide := 8.0) -> void:
	Dunes.Shards.fly(parent, at, n, wide, 8.0, up, Game.tex(SHEET % "shard"), kinds)


static func splash(parent: Node, at: Vector2, big := false) -> void:
	if big:
		once(parent, "crash", Vector2i(112, 96), Vector2i(56, 70), at)
	else:
		once(parent, "splash", Vector2i(56, 48), Vector2i(28, 36), at, 0, 0, 66)


static func spark(parent: Node, at: Vector2, gold := false) -> void:
	once(parent, "spark", Vector2i(28, 28), Vector2i(14, 14), at, int(gold), 2, 50)


static func glint(parent: Node, at: Vector2) -> void:
	once(parent, "glint", Vector2i(16, 16), Vector2i(8, 8), at, 0, 2, 66)


class Street extends Sprite2D:
	## Black water runs in its gutters. When all is over the sun comes over the roofs, and its light goes down the street.
	const MORNING := 2600.0                            # ms: so long it takes to the end of it
	const SLANT := 160.0                               # px: its edge lies aslant, as the roofs do
	var dawns := -1

	func _init() -> void:
		Ranks.dress(self, "street", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
		z_index = -9

	func _process(_dt: float) -> void:
		frame = Game.now() / 160 % 6
		if dawns >= 0:
			queue_redraw()

	func _draw() -> void:
		if dawns < 0:
			return
		var all := Vector2(800, 400)
		var y := clampf((Game.now() - dawns) / MORNING, 0.0, 1.0) * (all.y + SLANT)                  # so far down it has got at the right
		if y <= 1.0:
			return
		var lit := PackedVector2Array([Vector2.ZERO, Vector2(all.x, 0), Vector2(all.x, minf(y, all.y))])
		if y > all.y:
			lit.append(Vector2(all.x * (1.0 - (y - all.y) / SLANT), all.y))
		if y > SLANT:
			lit.append(Vector2(0, minf(y - SLANT, all.y)))
		var at := PackedVector2Array()
		for i in lit.size():
			at.append(lit[i] / all)
			lit[i] += Stage.PICTURE
		draw_polygon(lit, PackedColorArray([Color.WHITE]), at, Game.tex(SHEET % "dawn"))


class Windows extends Node2D:
	## Six peoples, six windows; somebody stands behind each of them, and looks on. The last of them is shut when half of it is over.
	const AT := [Vector2(-51, 17), Vector2(7, 16), Vector2(64, 18), Vector2(176, 18), Vector2(234, 16), Vector2(292, 19)]          # human, elf, dwarf; the gate; orc, merfolk, beastkin
	const ORDER := [2, 3, 4, 5, 0, 1]                  # as they walked out: dwarf, orc, merfolk, beastkin, human; and last of all the elf
	const SHUTS := 110                                 # ms: a drawing
	var shut_at: Array[int] = [-1, -1, -1, -1, -1, -1]
	var panes: Array[Sprite2D] = []
	var pools: Array[Sprite2D] = []

	func _init() -> void:
		z_index = -8
		for k in 6:
			var p := Ranks.picture("pool", Vector2i(72, 64), Vector2i(36, 0))
			p.position = Vector2(AT[k].x, 37)
			add_child(p)
			pools.append(p)
		for k in 6:
			var w := Ranks.picture("window", Vector2i(24, 26), Vector2i(12, 13))
			w.position = AT[k]
			add_child(w)
			panes.append(w)

	func lit() -> int:
		return shut_at.count(-1)

	func shuts(left: int) -> void:
		## Until so many are lit yet.
		for k: int in ORDER:
			if lit() <= left:
				return
			if shut_at[k] < 0:
				shut_at[k] = Game.now()

	func _process(_dt: float) -> void:
		var t := Game.now()
		for k in 6:
			var f := 0 if shut_at[k] < 0 else 1 + mini(3, (t - shut_at[k]) / SHUTS)
			panes[k].frame = k * 5 + (int((t / 90 + k * 37) % 23 < 2) if f == 0 else mini(4, f + 1))
			pools[k].visible = f < 3
			pools[k].frame = k * 3 + mini(2, f)


class Soldier extends Actor:
	## One of the crowd. Whoever strikes him strikes his neighbour's shield; unless he has no neighbour: then all of him is gold.
	const CELL := Vector2i(96, 80)
	const FOOT := Vector2i(48, 57)
	const COMES := 60                                  # ms: a drawing, as he comes up,
	const FALLS := [80, 66, 50, 420]                   # as he falls, and lies there,
	const SINKS := 100                                 # and as he goes under
	const PULLS := 160                                 # his spear goes back before it comes
	enum { LEFT, RIGHT, ON }                           # which way he falls
	var it: LongNight
	var rank: Rank
	var kind := 0
	var part := "comes"                                # comes, stands, levels, marches, thrusts, falls, goes; or he is out, for no one can stand there
	var since := 0
	var bare := false
	var falls := ON
	var going := false                                 # he moves: then he steps
	var shines_at := 0
	var beat := 0
	var puddle: Sprite2D

	static func rises(it_: LongNight, at: Vector2, facing: int) -> Soldier:
		var s := Soldier.new()
		s.it = it_
		s.position = at
		s.dir = facing
		s.kind = it_.count % 2
		s.beat = it_.count * 170
		it_.count += 1
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "soldier"), CELL, FOOT, Vector2i.ZERO)
		add_box(Vector2(13, 7), 0)
		collision_mask = 0
		high = 14.0
		thing = true
		puddle = Ranks.picture("puddle", Vector2i(40, 22), Vector2i(20, 11))
		puddle.z_index = -1
		add_child(puddle)
		move_child(puddle, 0)
		add_to_group("rank")
		if STREET.has_point(position):
			add_to_group("foe")
			does("comes")
		else:
			part = "out"
			visible = false

	func faces(way: Vector2) -> void:
		## Over the ground; on the edge of two views he keeps to the one that he has.
		if absf(angle_difference(way.angle(), dir * PI / 4.0)) > PI / 8.0 + 0.1:
			dir = dir8(way)

	func stands_at(p: Vector2) -> void:
		## The line takes him there, if there is a street.
		position = p
		out(not STREET.has_point(p))

	func does(what: String) -> void:
		if part == what and since > 0:
			return
		part = what
		since = Game.now()
		if what == "comes":
			visible = true
			Ranks.splash(get_parent(), position + Vector2(0, 1))
		elif what == "goes":
			dead = true
			remove_from_group("foe")

	func there() -> bool:
		## He stands, and is in the way.
		return not dead and not part in ["comes", "falls", "goes", "out"]

	func stands_bare(on: bool) -> void:
		if bare == on:
			return
		bare = on
		first = on
		thing = not on

	func out(on: bool) -> void:
		## Here is a wall, and nobody can stand here; and here there is room again.
		if dead:
			return
		if on and part != "out":
			part = "out"
			visible = false
			remove_from_group("foe")
		elif not on and part == "out":
			since = 0
			does("comes")
			add_to_group("foe")

	func trips(way: Vector2) -> void:
		## He goes over, stiff as he is, that way.
		if dead:
			return
		dead = true
		remove_from_group("foe")
		var turn := angle_difference(dir * PI / 4.0, (way / GROUND).angle())
		falls = ON if absf(turn) < PI / 4.0 + 0.05 else RIGHT if turn > 0.0 else LEFT
		stands_bare(false)
		does("falls")

	func take_hit(_dmg: int, from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not there() and part != "comes":
			return
		if bare and rank:
			flash_until = Game.now() + 66
			rank.trips(self)
		else:
			it.rings(position + Vector2(0, -high), from)

	func _process(_dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		sprite.material.set_shader_parameter("amount", 1.0 if t < flash_until else 0.0)
		if part == "out":
			return
		var row := kind * 16 + dir
		var col := 0
		match part:
			"comes":
				col = ms / COMES
				if col > 3:
					part = "stands"
					since = t
					col = 4
			"stands":
				col = 4 + (t + beat) / 420 % 2
			"levels":
				col = 6 + ((t + beat) / 90 % 4 if going else ((t + beat) / 480 % 2) * 2)
			"marches":
				col = 10 + ((t + beat) / 80 % 4 if going else ((t + beat) / 480 % 2) * 2)
			"thrusts":
				col = 14 + (0 if ms < PULLS else 1 if ms < PULLS + STEP else 2)
			"falls":
				row += 8
				var f := 0
				while f < 4 and ms >= FALLS[f]:
					ms -= FALLS[f]
					f += 1
				if f > 3:
					f = 4 + ms / SINKS
				if f > 5:
					queue_free()
					return
				col = falls * 6 + f
			"goes":
				col = 3 - ms / COMES
				if col < 0:
					queue_free()
					return
		if bare and col >= 4 and col < 14:
			col += 13
		set_frame(row, col)
		puddle.frame = mini(2, ms / COMES) if part == "comes" else 7 + mini(2, ms / 80) if part == "goes" or part == "falls" and col % 6 > 3 else 3 + (t + beat) / 150 % 4


class Rank extends Node:
	## A row of them, from the captain outwards. Whoever is at its end has nobody beside him, unless he stands against something (held).
	const NEXT := 62                                   # ms from one to the next, as they fall: the wave soon runs at one speed, however hard the first was struck
	var it: LongNight
	var men: Array[Soldier] = []
	var held := false                                  # nobody can get at its end
	var loose := false                                 # its beginning is an end, too
	var to_him := true                                 # its beginning is where he stands
	var worth := 1.0                                   # what each of them costs him: the longer the row, the less
	var falling := 0                                   # -1: from its end to him; 1: from him outwards; 0: it stands
	var at := 0                                        # who falls next
	var next_at := 0
	var fell := 0

	static func forms(it_: LongNight) -> Rank:
		var r := Rank.new()
		r.it = it_
		it_.get_parent().add_child(r)
		it_.ranks.append(r)
		return r

	func joins(at_: Vector2, facing: int) -> Soldier:
		var s := Soldier.rises(it, at_, facing)
		s.rank = self
		men.append(s)
		return s

	func end() -> Soldier:
		## The last of them who is there.
		for i in range(men.size() - 1, -1, -1):
			if is_instance_valid(men[i]) and men[i].there():
				return men[i]
		return null

	func beginning() -> Soldier:
		for m in men:
			if is_instance_valid(m) and m.there():
				return m
		return null

	func stands() -> bool:
		return falling == 0 and end() != null

	func trips(who: Soldier = null) -> void:
		## One at its end has been struck.
		if falling != 0:
			return
		var last := who if who else end()
		if last == null:
			return
		at = men.find(last)
		falling = 1 if loose and last != end() else -1
		next_at = Game.now()
		Ranks.spark(it.get_parent(), last.position + Vector2(0, -14), true)
		Ranks.shards(it.get_parent(), last.position, 5, GOLD, 12.0, 6.0)
		Game.shake(2, 120)
		it.tripped(self)

	func gives_way(from := 0) -> void:
		## The one whom they lean on isn't there any more.
		if falling != 0:
			return
		at = from
		falling = 1
		next_at = Game.now()

	func goes() -> void:
		_ends()

	func _ends() -> void:
		for m in men:                                  # (those who were still about to come up)
			if is_instance_valid(m) and not m.dead:
				m.does("goes")
		it.ranks.erase(self)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var last := end()
		var first_ := beginning() if loose else null
		for m in men:
			if is_instance_valid(m) and not m.dead:
				m.stands_bare((m == last or m == first_) and not held and falling == 0)
				if m.bare and Game.now() >= m.shines_at:
					m.shines_at = Game.now() + 760
					Ranks.glint(it.get_parent(), m.position + Vector2(5, -27))
		if falling == 0 or Game.now() < next_at:
			return
		while at >= 0 and at < men.size() and (not is_instance_valid(men[at]) or men[at].dead or men[at].part == "out"):
			at += falling
		if at < 0 or at >= men.size():
			if falling < 0 and to_him:
				it.falls_with(self)
			_ends()
			return
		var m := men[at]
		var to := at + falling
		var way := m.position - it.global_position if falling > 0 else it.global_position - m.position
		if to >= 0 and to < men.size() and is_instance_valid(men[to]):
			way = men[to].position - m.position
		elif falling > 0 and at > 0 and is_instance_valid(men[at - 1]):
			way = m.position - men[at - 1].position
		m.trips(way)
		fell += 1
		it.loses_one(m, fell)
		at = to
		next_at = Game.now() + NEXT


class Drill extends Node:
	## Something that they do together. It is over when they have done it, or when somebody falls.
	var it: LongNight
	var over := false
	var marks: Array[Boss.Marker] = []

	func _init() -> void:
		add_to_group("drill")

	func mark() -> Boss.Marker:
		var m := Boss.Marker.new()
		m.z_index = -1
		m.visible = false
		m.tone = it.marker.tone
		it.get_parent().add_child(m)
		marks.append(m)
		return m

	func ends() -> void:
		if over:
			return
		over = true
		remove_from_group("drill")
		for m in marks:
			m.queue_free()
		queue_free()

	static func stood(r: Variant) -> bool:
		return is_instance_valid(r) and not r.is_queued_for_deletion() and r.falling == 0


class Wheel extends Drill:
	## Shoulder to shoulder, from him to the wall: a step, and a stand. What it goes over next is red.
	const STEP_ := TAU / 16.0
	const GOES := 170                                  # ms: a step
	const NEAR := 36.0                                 # px over the ground from him to the first of them
	const EACH := 62
	const WIDE := 13.0
	var rank: Rank
	var marker: Boss.Marker
	var most := 10                                     # as many as it takes to the wall
	var angle := 0.0
	var way := 1.0
	var stands := 290                                  # ms
	var left := 16                                     # steps
	var from := -1                                     # (it waits for his word)
	var moving := false
	var next_at := 0

	static func turns(it_: LongNight, angle_: float, way_: float, stands_: int) -> Wheel:
		var w := Wheel.new()
		w.it = it_
		w.angle = angle_
		w.way = way_
		w.stands = stands_
		w.marker = w.mark()
		w.rank = Rank.forms(it_)
		w.rank.worth = 0.7
		it_.get_parent().add_child(w)
		return w

	func place(i: int, a: float) -> Vector2:
		return it.global_position + Ranks.toward(a) * (NEAR + BESIDE * i)

	func goes() -> void:
		from = Game.now()
		_shows()

	func far_out() -> float:
		var last := rank.end()
		return NEAR + BESIDE * maxi(0, rank.men.find(last)) + 11.0

	func _shows() -> void:
		marker.fan(it.global_position, far_out(), Ranks.toward(angle + way * STEP_ / 2.0), STEP_ / 2.0, GROUND.y)

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if not stood(rank):
			ends()
			return
		if rank.men.size() < most and t >= next_at:
			rank.joins(place(rank.men.size(), angle), Actor.dir8(Vector2.from_angle(angle + way * PI / 2.0)))
			next_at = t + EACH
		if from < 0:
			return
		var ms := t - from
		if not moving:
			marker.progress = clampf(ms / float(stands), 0.0, 1.0)
			if ms < stands:
				return
			if left == 0:
				rank.goes()
				ends()
				return
			moving = true
			from = t
			marker.land()
			if left % 4 == 0 and rank.end():
				Ranks.say(it.get_parent(), rank.end().position + Vector2(0, -34), "WE.")
		else:
			var k := clampf(ms / float(GOES), 0.0, 1.0)
			var a := angle + way * STEP_ * (1.0 - (1.0 - k) * (1.0 - k))
			for i in rank.men.size():
				rank.men[i].stands_at(place(i, a))
				rank.men[i].dir = Actor.dir8(Vector2.from_angle(a + way * PI / 2.0))
			_touches(a)
			if k >= 1.0:
				angle = wrapf(angle + way * STEP_, -PI, PI)
				moving = false
				from = t
				left -= 1
				_shows()
		for m in rank.men:
			m.going = moving
			if m.part == "stands":
				m.does("levels")

	func _touches(a: float) -> void:
		var hero := Lesson.hero_of(it)
		if hero == null:
			return
		var q := ((hero.global_position - it.global_position) / GROUND).rotated(-a)          # (at his very feet, too: it is red there)
		if q.x > 0.0 and q.x < far_out() and q.y * way > -5.0 and q.y * way < WIDE:
			it.harms(hero, "wheel", hero.global_position - Ranks.toward(a + way * PI / 2.0) * 12.0)


class Train extends Drill:
	## Each in the steps of the one before him, wherever those lead.
	const FIRST := 36.0                                # px over the ground, from him to the first of them,
	const GAP := 15.0                                  # and to the next
	const EACH := 50
	const TOUCH := 12.0
	const RUNS_IN := 17.0
	var rank: Rank
	var most := 14
	var pts := PackedVector2Array()                    # where he went, the last of it last
	var runs := false
	var next_at := 0

	static func forms(it_: LongNight, away: Vector2, most_: int) -> Train:
		var f := Train.new()
		f.it = it_
		f.most = most_
		f.pts = way_back(it_.global_position, away, FIRST + GAP * most_ + 12.0)
		f.rank = Rank.forms(it_)
		it_.get_parent().add_child(f)
		return f

	static func way_back(from: Vector2, away: Vector2, long: float) -> PackedVector2Array:
		## Where he would have come from: straight, and along the houses where those are in the way.
		var out := PackedVector2Array([from])
		var room := STREET.grow(-8)
		var p := from
		var h := away.angle()
		for i in int(long / 4.0):
			var off := Vector2(maxf(0.0, 1.0 - (p.x - room.position.x) / 40.0) - maxf(0.0, 1.0 - (room.end.x - p.x) / 40.0),
				maxf(0.0, 1.0 - (p.y - room.position.y) / 20.0) - maxf(0.0, 1.0 - (room.end.y - p.y) / 20.0))
			h = rotate_toward(h, (Vector2.from_angle(h) + off * 1.7).angle() + 0.02, 0.17)
			p = (p + Ranks.toward(h) * 4.0).clamp(room.position, room.end)
			out.append(p)
		out.reverse()
		return out

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if not stood(rank):
			ends()
			return
		if runs and Ranks.far(it.global_position, pts[-1]) > 0.8:
			pts.append(it.global_position)
		if rank.men.size() < most and t >= next_at:
			rank.joins(Vector2(-100, -100), it.dir)
			next_at = t + EACH
			_places()
			var m := rank.men[-1]
			m.stands_at(m.position)
		else:
			_places()
		if not runs:
			return
		var hero := Lesson.hero_of(it)
		for i in rank.men.size():
			var m := rank.men[i]
			if m.part == "stands":
				m.does("marches")
			m.going = it.velocity != Vector2.ZERO
			if not m.there():
				continue
			if hero and Ranks.far(hero.global_position, m.position) < TOUCH:
				it.harms(hero, "train", m.position)
			if i > 4 and Ranks.far(it.global_position, m.position) < RUNS_IN:
				it.runs_into(m)
				return

	func _places() -> void:
		var i := pts.size() - 1
		var gone := 0.0
		var k := 0
		while i > 0 and k < rank.men.size():
			var l := Ranks.far(pts[i], pts[i - 1])
			while k < rank.men.size() and l > 0.0 and gone + l >= FIRST + GAP * k:
				rank.men[k].position = pts[i].lerp(pts[i - 1], (FIRST + GAP * k - gone) / l)
				rank.men[k].faces((pts[i] - pts[i - 1]) / GROUND)
				k += 1
			gone += l
			i -= 1
		if i > 60:
			pts = pts.slice(i - 8)


class Ring extends Drill:
	## Round Lio, one after another. As long as it isn't shut, the ones beside the gap have nobody.
	const MEN := 15
	const WIDE := [46.0, 36.0, 27.0]                   # px over the ground: it steps in twice
	const EACH := 84
	const STANDS := [300, 380]                         # ms before each step,
	const THRUSTS := 460                               # and before they thrust
	const GOES := 160
	var rank: Rank
	var marker: Boss.Marker
	var middle := Vector2.ZERO
	var angles: Array[float] = []
	var next_at := 0
	var stage := -1                                    # -1: it isn't shut yet; 0, 1: before a step; 2: before the thrust; 3: after it
	var from := 0

	static func closes(it_: LongNight, at: Vector2) -> Ring:
		var r := Ring.new()
		r.it = it_
		r.middle = at
		r.marker = r.mark()
		r.rank = Rank.forms(it_)
		r.rank.to_him = false
		r.rank.loose = true
		var first_ := randi() % MEN
		for i in MEN:                                  # it begins at a wall, if there is one
			if r.inside(i) and not r.inside(i - 1):
				first_ = i
		for i in MEN:
			if r.inside(first_ + i):
				r.angles.append(TAU * (first_ + i) / MEN)
		it_.get_parent().add_child(r)
		return r

	func inside(i: int) -> bool:
		return STREET.has_point(middle + Ranks.toward(TAU * i / MEN) * WIDE[0])

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if not stood(rank):
			ends()
			return
		if stage < 0:
			if rank.men.size() < angles.size():
				if t >= next_at:
					var a := angles[rank.men.size()]
					rank.joins(middle + Ranks.toward(a) * WIDE[0], Actor.dir8(-Vector2.from_angle(a)))
					next_at = t + EACH
			elif rank.men[-1].there():                 # shut
				rank.held = true
				stage = 0
				from = t
				marker.mark(middle, WIDE[2] + 6.0)
				marker.lean = GROUND.y
				Ranks.say(it.get_parent(), middle + Vector2(0, -56), "WE.")
				for m in rank.men:
					m.does("levels")
			return
		var ms := t - from
		marker.progress = clampf((ms + (0 if stage == 0 else STANDS[0] if stage == 1 else STANDS[0] + STANDS[1])) / float(STANDS[0] + STANDS[1] + THRUSTS), 0.0, 1.0)
		if stage < 2:
			var k := clampf((ms - STANDS[stage] + GOES) / float(GOES), 0.0, 1.0)
			for i in rank.men.size():
				rank.men[i].going = k > 0.0
				rank.men[i].position = middle + Ranks.toward(angles[i]) * lerpf(WIDE[stage], WIDE[stage + 1], 1.0 - (1.0 - k) * (1.0 - k))
			if ms >= STANDS[stage]:
				stage += 1
				from = t
		elif stage == 2:
			for m in rank.men:
				m.going = false
				if ms >= THRUSTS - Soldier.PULLS:
					m.does("thrusts")
			if ms >= THRUSTS:
				stage = 3
				from = t
				marker.land()
				Game.shake(4, 220)
				var hero := Lesson.hero_of(it)
				if hero and marker.holds(hero.global_position):
					it.harms(hero, "ring", middle)
		elif ms >= 420:
			rank.goes()
			ends()


class Lane extends Drill:
	## Two rows, and at the end of the way between them he waits. Their spears cross behind Lio, and then where he stood a moment ago.
	const WIDE := 25.0                                 # px to either side
	const GAP := 13.0                                  # px from pair to pair
	const NEAR := 27.0                                 # px from him to the first of them
	const EACH := 40
	const WAITS := 640                                 # ms till the first of them thrust,
	const BEHIND := 30.0                               # px behind Lio
	const LEAD := 520                                  # so long before it one sees where
	var rows: Array[Rank] = []
	var each := 190                                    # ms from pair to pair
	var way := -1.0                                    # to him: up, or down the street
	var pairs := 0
	var formed := 0
	var next_at := 0
	var from := -1
	var thrust := 0

	static func opens(it_: LongNight, hero: Hero, each_: int) -> Lane:
		var l := Lane.new()
		l.it = it_
		l.each = each_
		l.way = signf(it_.global_position.y - hero.global_position.y)
		l.pairs = int((absf(hero.global_position.y - it_.global_position.y) + BEHIND - NEAR) / GAP) + 1
		while not STREET.has_point(Vector2(120, l.y(l.pairs))):
			l.pairs -= 1
		for i in 2:
			l.rows.append(Rank.forms(it_))
			l.rows[i].held = true                      # its last two stand shoulder to shoulder
		for i in 4:
			l.mark()
		it_.get_parent().add_child(l)
		return l

	func y(j: int) -> float:
		## The j-th pair, from him; the last of them shuts it.
		return it.global_position.y - way * (NEAR + GAP * j)

	func ready_() -> bool:
		return from >= 0 and Game.now() - from > WAITS - 200

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if not (stood(rows[0]) and stood(rows[1])):
			ends()
			return
		var x := it.global_position.x
		if formed <= pairs:
			if t >= next_at:
				for i in 2:
					var side := -1.0 if i == 0 else 1.0
					if formed < pairs:
						rows[i].joins(Vector2(x + side * WIDE, y(formed)), 0 if i == 0 else 4)
					else:
						rows[i].joins(Vector2(x + side * 9.0, y(pairs)), 6 if way < 0.0 else 2)
				formed += 1
				next_at = t + EACH
			if formed > pairs:
				from = t
				Ranks.say(it.get_parent(), Vector2(x, y(pairs)) + Vector2(0, 12), "WE.")
			return
		for m in marks:
			m.visible = m.visible and m.landed_at >= 0
		for n in range(thrust, pairs + 1):             # n: how many pairs from the end of it
			var due := from + WAITS + n * each
			if t < due - LEAD:
				break
			var j := pairs - n
			var mark_ := marks[n % marks.size()]
			if t >= due:
				thrust = n + 1
				mark_.mark(Vector2(x - WIDE, y(j)), 16.0, Vector2(WIDE * 2.0, 0))
				mark_.lean = GROUND.y
				mark_.land()
				_strikes(x, y(j))
				continue
			mark_.mark(Vector2(x - WIDE, y(j)), 16.0, Vector2(WIDE * 2.0, 0))
			mark_.lean = GROUND.y
			mark_.progress = 1.0 - (due - t) / float(LEAD)
			for r in rows:
				if t >= due - Soldier.PULLS:
					r.men[j].does("thrusts")
				elif r.men[j].part == "stands":
					r.men[j].does("levels")
		if t >= from + WAITS + pairs * each + 300:
			for r in rows:
				r.goes()
			ends()

	func _strikes(x: float, at: float) -> void:
		var hero := Lesson.hero_of(it)
		if hero and absf(hero.global_position.y - at) <= GAP * 0.62 and absf(hero.global_position.x - x) <= WIDE + 5.0:
			it.harms(hero, "lane", hero.global_position - Vector2(0, way * 12.0))


class Waves extends Drill:
	## Row after row, from wall to wall. In each there is a gap somewhere, and the two beside it have nobody; and he comes up out of the last.
	const EVERY := 2350                                # ms from one to the next
	const BEAT := 450                                  # a pace, and its share of the stand after it
	const GOES := 210
	const STEP_ := 14.0                                # px: a pace
	const PACES := 2                                   # and so many they take at a time: a broad strip of the street, not one row of its stones
	const LAST := 292.0                                # px: no farther
	const TOP := 54.0
	const WALL := -58.0                                # px: there the first of them stands,
	const PLACES := 23                                 # and so many places there are, from wall to wall
	const GAP := 2                                     # nobody stands in these,
	const EDGE := 3                                    # and so many stand to either side of them at the least
	const RISES := 110.0                               # px: there they lift him up
	const LEADS := 244.0                               # and so far he comes with them
	var most := 3
	var gap := 10                                      # where it is in the next of them: the first empty place
	var rows: Array = []                               # of each: its ranks, how far down it is, since when it stands or goes, its marker, whether it goes, whether he is in it
	var came := 0
	var next_at := 0

	static func comes(it_: LongNight, most_: int, x: float) -> Waves:
		## The first gap isn't far from Lio.
		var w := Waves.new()
		w.it = it_
		w.most = most_
		w.gap = clampi(roundi((x - WALL) / BESIDE) + [-5, 3].pick_random(), EDGE, PLACES - GAP - EDGE)
		it_.get_parent().add_child(w)
		return w

	func _new_row() -> void:
		var last := came == most - 1
		var parts: Array = []                          # each half of it comes down for itself
		if last:                                       # from the middle outwards; the three in the middle will carry him
			parts.append([])
			for i in 3:
				var r := Rank.forms(it)
				var line: Array = [[104, 120, 136], range(88, -24, -16), range(152, 264, 16)][i]
				r.held = i == 0
				r.to_him = i > 0
				r.worth = 0.65
				for x: int in line:
					r.joins(Vector2(x, TOP), 2)
				parts[0].append(r)
		else:
			for i in 2:                                # from either wall to the gap
				var r := Rank.forms(it)
				r.to_him = false
				r.worth = 0.57
				for k in (gap if i == 0 else PLACES - gap - GAP):
					r.joins(Vector2(WALL + BESIDE * (k if i == 0 else PLACES - 1 - k), TOP), 2)
				parts.append([r])
			var on: int = randi_range(4, 7) * (1 if gap < 8 else -1 if gap > 13 else [-1, 1].pick_random())
			gap = clampi(gap + on, EDGE, PLACES - GAP - EDGE)
		for ranks: Array in parts:
			rows.append({"ranks": ranks, "y": TOP, "from": Game.now() + 260, "mark": mark(), "goes": false, "his": last})
		Ranks.say(it.get_parent(), Vector2(120, TOP + 4), "WE.")
		came += 1

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if came < most and t >= next_at:
			next_at = t + EVERY
			_new_row()
		for row: Dictionary in rows.duplicate():
			row["ranks"] = row["ranks"].filter(func(r): return stood(r))
			var mark_: Boss.Marker = row["mark"]
			if row["ranks"].is_empty() or row["his"] and not it.state in ["waves", "comes", "leads"]:
				rows.erase(row)
				mark_.visible = false
				continue
			_marches(row, mark_, t)
		if came >= most and rows.is_empty():
			ends()

	func _marches(row: Dictionary, mark_: Boss.Marker, t: int) -> void:
		if row["his"] and it.state == "comes":         # they wait for him
			row["from"] = t
			mark_.visible = false
			return
		var ms: int = t - int(row["from"])
		var n: int = PACES if row["y"] + STEP_ * PACES <= LAST else 1                                   # (down there is room for one more)
		var rests := (BEAT - GOES) * PACES
		if not row["goes"]:
			if ms < 0:
				return
			if not mark_.visible:
				var xs := [INF, -INF]
				for r: Rank in row["ranks"]:
					for m in r.men:
						if is_instance_valid(m) and not m.dead:
							xs = [minf(xs[0], m.position.x), maxf(xs[1], m.position.x)]
				var deep := STEP_ * n + (4.0 if n == PACES else 10.0)
				mark_.mark(Vector2(xs[0] - 9.0, row["y"] + 2.0 + deep * 0.5), deep * 0.5 / GROUND.y, Vector2(xs[1] - xs[0] + 18.0, 0))
				mark_.lean = GROUND.y
			mark_.progress = clampf(ms / float(rests), 0.0, 1.0)
			if ms >= rests:
				if row["his"] and it.state == "waves" and row["y"] >= RISES:
					row["ranks"][0].goes()
					it.comes_up(Vector2(120, row["y"]))
					return
				if row["y"] >= (LEADS if row["his"] else 284.0):
					for r: Rank in row["ranks"]:
						r.goes()
					return
				row["goes"] = true
				row["from"] = t
				mark_.land()
		else:
			var k := clampf(ms / float(GOES), 0.0, float(n))
			var done := minf(floorf(k), n - 1.0)
			var at: float = row["y"] + STEP_ * (done + 1.0 - (1.0 - k + done) * (1.0 - k + done))
			_stand(row, at, true)
			_touches(row, at, 6.0 if n == PACES else 12.0)
			if k >= n:
				row["y"] += STEP_ * n
				row["goes"] = false
				row["from"] = t
				_stand(row, row["y"], false)

	func _stand(row: Dictionary, at: float, going: bool) -> void:
		for r: Rank in row["ranks"]:
			for m in r.men:
				if is_instance_valid(m) and not m.dead:
					m.position.y = at
					m.going = going
					if m.part == "stands":
						m.does("marches")
		if row["his"] and it.state == "leads":
			it.position = Vector2(120, at)

	func _touches(row: Dictionary, at: float, before: float) -> void:
		var hero := Lesson.hero_of(it)
		if hero == null or hero.global_position.y < at - 3.0 or hero.global_position.y > at + before:
			return
		for r: Rank in row["ranks"]:
			for m in r.men:
				if is_instance_valid(m) and m.there() and absf(m.position.x - hero.global_position.x) < 11.0:
					it.harms(hero, "wave", hero.global_position - Vector2(0, 12))
					return
