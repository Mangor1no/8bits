class_name Crater
extends RefCounted
## What the Magma Drake's fight is made of (magma_drake.gd; the pictures: art/src/handdrawn/drake/things.py). It is all about weight. The top of the Beacon's rock is a raft of
## six-sided basalt columns in a lake of lava, and they are loose, like the keys of a piano: where something comes down on one end, the other end comes up.
## Keys: the loose floor, and the seesaw in it, with its golden stone. Lake, Flood: what lies round the rock, and what comes over its rim as it dips. Stream: lava that is
## spat, or a breath that is let go. Puddle: what stays of it. Gob: what flies off. Spout: where the lake finds a way up through the rock. Lump, Rubble: its old coat as it
## flies, and as it stands about. OldTail: hasn't noticed yet. Coil: the Drake asleep round the Beacon. Throw: Lio goes up, and comes down on something.

const SHEET := "enemies/magma-drake-%s.png"
const PICTURES := ["crater", "lake", "flood", "beacon", "coil", "caps", "key", "stream", "plunge", "pool", "spout", "thud", "whump", "puff", "rubble", "lump", "tail", "shard", "glint", "word"]
const LETTERS := "WHUMPKRABONFTLC!"
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const ROCK := Rect2(Stage.LEFT + 13, 41, 374, 249)
const BEACON := Vector2(120, 62)                       # its foot
const BLACK := [0, 1]                                  # splinters: of basalt,
const HOT := [2, 3]                                    # and of what was still molten
const WALL := 40.0                                     # nothing red lies on the crater's wall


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


static func thud(parent: Node, at: Vector2, late := 0) -> void:
	## What comes down there is only a piece.
	var o := once(parent, "thud", Vector2i(128, 88), Vector2i(64, 60), at + Vector2(0, 1), 0, 0, 62)
	if late > 0:
		o.born += late
		o.visible = false


static func rift(parent: Node, at: Vector2, k: int) -> void:
	## The floor cracks: as wide as its club (0), or as itself (1).
	Smithy.once(parent, "rift", Vector2i(208, 112), Vector2i(104, 56), at, k, -6, 380)


static func whump(parent: Node, at: Vector2, says := "WHUMP!", up := -58.0) -> void:
	## What comes down, comes down hard.
	once(parent, "whump", Vector2i(208, 124), Vector2i(104, 84), at + Vector2(0, 1), 0, 0, 62)
	shards(parent, at, 9, HOT, 6.0, 26.0)
	if says:
		say(parent, at + Vector2(0, up), says)


static func lands(ring: Boss.Marker) -> void:
	## White for a moment, and gone.
	ring.land()
	ring.create_tween().tween_callback(ring.queue_free).set_delay(0.1)


static func rim(p: Vector2) -> float:
	## How far in from the rock's edge that is.
	return minf(minf(p.x - ROCK.position.x, ROCK.end.x - p.x), minf(p.y - ROCK.position.y, ROCK.end.y - p.y))


class Keys extends Node2D:
	## The floor, where it moves. At rest it is only a picture (the crater); this draws the columns that are up or down just now.
	const CELL := Vector2(24, 40)
	const FOOT := Vector2(12, 28)
	const LOW := -6                                    # px: so far one goes down,
	const TOP := 16                                    # and up
	const RUNS := 0.27                                 # px a ms: the rattle that goes out from a blow
	const JUMPS := 170.0                               # ms: up, and down, and it dips once more
	const GOLD := 4                                    # its rows in the sheet: the golden one (4 drawings), the one that was hit, and those that are loose
	const STRUCK := 8
	const LOOSE := 9
	const TIPS := [90, 430, 900]                       # ms: the seesaw goes over, stays so, and comes back
	var all: Array = []                                # of each: where it is, how high the rock is there, which stone
	var blows: Array = []                              # of each: where, since when, how high they jump, how far it goes
	var dents: Array = []                              # where something heavy lies: where, since when, how wide
	var slab: Array = []                               # the loose ones: which, and how near the golden one's end (0 to 1)
	var gold := -1                                     # and which is golden
	var tipped := -1                                   # it goes over since then,
	var back := false                                  # and Lio's end goes down
	var sheet := Game.tex(SHEET % "key")

	func _init() -> void:
		z_index = -7
		for r in 20:
			for c in range(1, 24):
				var at := Vector2(-72 + 16 * c, 50 + 12 * r + 6 * ((c + 1) % 2))
				if at.y - 5.0 >= ROCK.position.y and at.y + 5.0 <= ROCK.end.y:
					all.append([at, [0, 1, 0, 2, 1, 0, 0, 1, 2, 0, 1][(c * 5 + r * 3 + (c * c + r) % 7) % 11], [0, 0, 1, 0, 2, 0, 3, 1, 0][(c * 7 + r * 13 + (c * r) % 5) % 9]])
		all.sort_custom(func(a, b): return a[0].y < b[0].y if a[0].y != b[0].y else a[0].x < b[0].x)

	func rattles(at: Vector2, high: float, wide: float) -> void:
		blows.append([at, Game.now(), high, wide])

	func dips(at: Vector2, wide: float) -> void:
		dents.append([at, Game.now(), wide])

	func joins(from: Vector2, to: int) -> void:
		## Those between here and that one hang together.
		gold = to
		tipped = -1
		slab = []
		var b: Vector2 = all[to][0]
		for i in all.size():
			var at: Vector2 = all[i][0]
			if at.distance_to(Geometry2D.get_closest_point_to_segment(at, from, b)) <= 8.0:
				slab.append([i, clampf((at - from).dot(b - from) / (b - from).length_squared(), 0.0, 1.0)])

	func tips(his := false) -> void:
		tipped = Game.now()
		back = his

	func parts() -> void:
		slab = []
		gold = -1
		tipped = -1

	func stone() -> Vector2:
		return all[gold][0] if gold >= 0 else Vector2(-999, -999)

	func on(p: Vector2) -> bool:
		return gold >= 0 and tipped < 0 and Crater.far(p, stone()) <= 15.0

	func _process(_dt: float) -> void:
		var t := Game.now()
		blows = blows.filter(func(b): return t - int(b[1]) < b[3] / RUNS + JUMPS * 2.0)
		dents = dents.filter(func(d): return t - int(d[1]) < 1300)
		if tipped >= 0 and t - tipped > TIPS[2]:
			parts()
		queue_redraw()

	func _draw() -> void:
		if blows.is_empty() and dents.is_empty() and slab.is_empty():
			return
		var t := Game.now()
		var over := {}
		for s: Array in slab:
			over[s[0]] = s[1]
		var tip := 0.0
		if tipped >= 0:
			var ms := float(t - tipped)
			tip = ms / TIPS[0] if ms < TIPS[0] else 1.0 if ms < TIPS[1] else 1.0 - (ms - TIPS[1]) / (TIPS[2] - TIPS[1])
		for i in all.size():
			var at: Vector2 = all[i][0]
			var h := 0.0
			var row := int(all[i][2])
			for b: Array in blows:
				var d := Crater.far(at, b[0])
				var ms: float = t - int(b[1]) - d / RUNS
				if d < b[3] and ms > 0.0 and ms < JUMPS * 2.0:
					h += b[2] * (1.0 - d / b[3]) * sin(PI * ms / JUMPS) * (1.0 if ms < JUMPS else 0.45)
			for d: Array in dents:
				var ms: int = t - int(d[1])
				var off := Crater.far(at, d[0])
				if off < d[2]:                         # what lies under it goes down, and all round it they stand on end
					h -= 6.0 * minf(1.0, (1300 - ms) / 400.0)
					if ms < 760:
						row = STRUCK
				elif off < d[2] + 24.0:
					h += 15.0 * (1.0 - absf(off - d[2] - 11.0) / 13.0) * minf(minf(1.0, ms / 70.0), maxf(0.0, 760 - ms) / 420.0)
			if over.has(i):
				var u: float = over[i]
				if tipped >= 0:
					h += tip * (lerpf(TOP, LOW, u) if back else lerpf(LOW, TOP, u))
				else:                                  # it isn't firm: it trembles a little
					h += 1.0 + sin(t * 0.021 + u * 5.0) * 0.6
				if row != STRUCK:
					row = LOOSE
				if i == gold:
					row = GOLD + mini(3, t % 720 / 120)
					h += 1.0 if tipped < 0 else 0.0
			var f := clampi(roundi(h), LOW, TOP)
			if f != 0 or over.has(i) or row == STRUCK:
				draw_texture_rect_region(sheet, Rect2(at - Vector2(0, all[i][1]) - FOOT, CELL), Rect2(Vector2(f - LOW, row) * CELL, CELL))


class Lake extends Sprite2D:
	## Round the rock. It moves slowly.
	func _init() -> void:
		Crater.dress(self, "lake", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
		z_index = -9

	func _process(_dt: float) -> void:
		frame = Game.now() / 190 % 6


class Flood extends Sprite2D:
	## It comes over the rim, and runs back, and what it leaves goes black.
	const STEPS := [60, 120, 180, 330, 480, 600, 730, 900]                                    # ms: till then each drawing is up,
	const REACH := [12, 30, 43, 46, 45, 0, 0, 0]       # px: and so far in it burns
	var since := -1

	func _init() -> void:
		Crater.dress(self, "flood", Vector2i(440, 310), Vector2i(100, -20))
		z_index = -6
		visible = false

	func comes() -> void:
		since = Game.now()
		_process(0.0)

	func reach() -> int:
		return REACH[frame] if visible else 0

	func burns(p: Vector2) -> bool:
		return Crater.rim(p) < reach() - 2

	func _process(_dt: float) -> void:
		var i := 0
		while since >= 0 and i < STEPS.size() and Game.now() - since >= STEPS[i]:
			i += 1
		visible = since >= 0 and i < STEPS.size()
		frame = mini(i, STEPS.size() - 1)


class Shore extends Node2D:
	## So far the lava will come: a line all round, and the red fills up toward it (as in a Marker: in four steps, white for a moment as it comes).
	const IN := 46.0
	var tone := Color.RED
	var progress := 0.0
	var landed_at := -1
	static var check: ImageTexture

	func _init() -> void:
		z_index = -1
		visible = false
		texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		if check == null:
			var im := Image.create(2, 2, false, Image.FORMAT_RGBA8)
			im.set_pixel(0, 0, Color.WHITE)
			im.set_pixel(1, 1, Color.WHITE)
			check = ImageTexture.create_from_image(im)

	func marks() -> void:
		progress = 0.0
		landed_at = -1
		visible = true

	func land() -> void:
		landed_at = Game.now()

	func _process(_dt: float) -> void:
		if visible and landed_at >= 0 and Game.now() - landed_at > 90:
			visible = false
		queue_redraw()

	func _draw() -> void:
		var c := tone if landed_at < 0 else Color.WHITE
		_band(ROCK, ceilf(progress * 4.0) * IN / 4.0, func(r): draw_texture_rect(check, r, true, c))
		_band(ROCK.grow(2.0 - IN), 2.0, func(r): draw_rect(r, c))

	static func _band(r: Rect2, w: float, how: Callable) -> void:
		if w > 0.0:
			how.call(Rect2(r.position, Vector2(r.size.x, w)))
			how.call(Rect2(r.position.x, r.end.y - w, r.size.x, w))
			how.call(Rect2(r.position.x, r.position.y + w, w, r.size.y - 2.0 * w))
			how.call(Rect2(r.end.x - w, r.position.y + w, w, r.size.y - 2.0 * w))


class Stream extends Node2D:
	## What comes out of its mouth, in round bits, each a little bigger than the one before: their edges first, then what is hot, then what is white.
	const CELL := Vector2(32, 32)
	const EACH := 6.0                                  # px from one to the next
	var it: MagmaDrake
	var up := Vector2.ZERO                             # its mouth, from its foot
	var way := 0.0                                     # where to, over the ground,
	var reach := 60.0                                  # and how far
	var thick := Vector2(3.5, 7.5)                     # there, and at its end
	var falls := true                                  # lava does; a breath of fire flies level
	var on := false
	var born := 0
	var sheet := Game.tex(SHEET % "stream")
	var crown := Game.tex(SHEET % "plunge")

	func starts() -> void:
		on = true
		born = Game.now()

	func _process(_dt: float) -> void:
		visible = on
		position = it.global_position + Vector2(0, -1 if sin(way) < -0.3 else 1)
		queue_redraw()

	func end() -> Vector2:
		## Where it comes down.
		return it.global_position + Crater.toward(way) * reach

	func _draw() -> void:
		var t := Game.now() - born
		var to := Crater.toward(way) * reach
		var across := Crater.toward(way + PI / 2.0)
		var n := maxi(3, int((to - up).length() / EACH))
		var out := mini(n, t / (14 if falls else 5))   # (it takes a moment to get there)
		var gone := 0.0 if falls else (t - 280) / 7.0
		for layer in 3:
			for i in out:
				var u := float(i) / n
				var at := up.lerp(to, u)
				if falls:
					at.y -= 13.0 * sin(PI * u)
				var r := lerpf(thick.x, thick.y, u) + 0.9 * sin(t * 0.03 - i * 1.1)
				if not falls:
					r *= 1.0 - 0.5 * maxf(0.0, u - 0.7) / 0.3
					at += Vector2(0, 1.6 * sin(t * 0.024 - i * 0.7)) * u
				for side: float in ([-1.0, 1.0, 0.0] if falls else [-2.0, 2.0, -1.0, 1.0, 0.0]):  # (lava comes in three strands, one round the other; a breath of fire in five, each a way of its own, and as long as it likes, and then it has left its mouth)
					if not falls and (side != 0.0 and (u < 0.12 or i < gone) or u > 1.0 - 0.2 * absf(sin(t * 0.017 + side * 2.1))):
						continue
					var p := at + across * side * u * (17.0 + 3.0 * sin(t * 0.012 - i * 0.4) if falls else reach * 0.23)
					if not falls:
						p -= Crater.toward(way) * absf(side) * u * reach * 0.05
					draw_texture_rect_region(sheet, Rect2(p.round() - CELL / 2.0, CELL), Rect2(Vector2(clampi(roundi(r) - 2, 0, 11), layer) * CELL, CELL))
		if falls and out >= n:
			draw_texture_rect_region(crown, Rect2(to.round() - Vector2(72, 68), Vector2(144, 104)), Rect2(Vector2(t / 66 % 4 * 144, 0), Vector2(144, 104)))


class Puddle extends Sprite2D:
	## It burns, gets a skin, goes black, and crumbles.
	const COOLS := [1150, 1650, 2150, 2700, 3900, 4400]
	const BURNS := 2150                                # ms
	const WIDE := 26.0
	const MOST := 44
	var it: MagmaDrake
	var kind := randi() % 3
	var born := Game.now()

	static func lies(it_: MagmaDrake, at: Vector2) -> void:
		var all := it_.get_tree().get_nodes_in_group("puddle")
		if all.size() >= MOST:
			all[0].queue_free()
		var p := Puddle.new()
		p.it = it_
		Crater.dress(p, "pool", Vector2i(88, 48), Vector2i(44, 24))
		p.position = at.round()
		p.z_index = -5
		p.add_to_group("puddle")
		p.add_to_group("crater")
		it_.get_parent().add_child(p)

	func hot() -> bool:
		return Game.now() - born < BURNS

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		var i := 0
		while i < COOLS.size() and ms >= COOLS[i]:
			i += 1
		if i >= COOLS.size():
			queue_free()
			return
		frame = kind * 7 + (ms / 160 % 2 if i == 0 else i + 1)
		var hero := Lesson.hero_of(self)
		if hero and hot() and ms > 120 and hero.sprite.position.y >= 0.0 and Crater.far(hero.global_position, position) < WIDE:
			it.harms(hero, "puddle", position)


class Lump extends Sprite2D:
	## A piece of its coat: it flies, turns over and over, and comes down: some of it stays there.
	const FLIES := 810
	const HIGH := 74.0
	const WIDE := 34.0
	var it: MagmaDrake
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var up := 40.0
	var born := Game.now()
	var stays := -1                                    # which piece it is then
	var kind := randi() % 3
	var ring := Boss.Marker.new()
	var shade := Actor.make_shadow(Vector2i(21, 7), 0.8)

	static func flies(it_: MagmaDrake, from_: Vector2, to_: Vector2, stays_ := -1, up_ := 40.0) -> void:
		var l := Lump.new()
		l.it = it_
		l.from = from_
		l.to = to_.round()
		l.stays = stays_
		l.up = up_
		Crater.dress(l, "lump", Vector2i(36, 36), Vector2i(18, 18))
		l.position = from_
		l.ring.z_index = -1
		l.ring.tone = it_.marker.tone
		l.ring.top = WALL
		l.ring.mark(l.to, WIDE)
		l.ring.lean = GROUND.y
		l.add_child(l.shade)
		l.add_to_group("crater")
		it_.get_parent().add_child(l.ring)
		it_.get_parent().add_child(l)

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _physics_process(_dt: float) -> void:
		var k := float(Game.now() - born) / FLIES
		ring.progress = k
		if k < 1.0:
			position = from.lerp(to, k)
			offset.y = -18.0 - roundf(lerpf(up, 6.0, k) + 4.0 * HIGH * k * (1.0 - k))
			frame = kind * 5 + (Game.now() - born) / 70 % 4
			return
		Crater.shards(get_parent(), to, 8, HOT + BLACK, 0.0, 16.0)
		Crater.thud(get_parent(), to)
		Game.shake(3, 160)
		it.keys.rattles(to, 5.0, 80.0)
		var hero := Lesson.hero_of(self)
		if hero and ring.holds(hero.global_position):
			it.harms(hero, "lump", to)
		Crater.lands(ring)
		ring = null
		if stays >= 0:
			Rubble.stands(it, to, stays)
		queue_free()


class Spout extends Node2D:
	## What comes down on the rock presses the lake up through it. It shows, and shoots up, and what comes down lies there and burns.
	const TELLS := 705                                 # ms
	const WIDE := 28.0
	var it: MagmaDrake
	var born := 0
	var ring := Boss.Marker.new()

	static func rises(it_: MagmaDrake, at: Vector2, late: int) -> Spout:
		var s := Spout.new()
		s.it = it_
		s.born = Game.now() + late
		s.position = at.round()
		s.ring.z_index = -1
		s.ring.tone = it_.marker.tone
		s.ring.top = WALL
		s.ring.mark(s.position, WIDE)
		s.ring.lean = GROUND.y
		s.ring.visible = false
		s.add_to_group("crater")
		s.add_to_group("spout")
		it_.get_parent().add_child(s.ring)
		it_.get_parent().add_child(s)
		return s

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _physics_process(_dt: float) -> void:
		var k := float(Game.now() - born) / TELLS
		ring.visible = k >= 0.0
		ring.progress = clampf(k, 0.0, 1.0)
		if k < 1.0:
			return
		Crater.once(get_parent(), "spout", Vector2i(104, 152), Vector2i(52, 128), position, 0, 0, 66)
		it.keys.rattles(position, 5.0, 52.0)
		Puddle.lies(it, position)
		var hero := Lesson.hero_of(self)
		if hero and ring.holds(hero.global_position):
			it.harms(hero, "spout", position)
		Crater.lands(ring)
		ring = null
		queue_free()


class Gob extends Node2D:
	## As fast as its lava goes round it doesn't keep all of it: a gob flies off, and lies there, and burns.
	const FLIES := 675
	const HIGH := 58.0
	const CELL := Vector2(32, 32)
	var it: MagmaDrake
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var up := 0.0
	var born := Game.now()
	var ring := Boss.Marker.new()
	var shade := Actor.make_shadow(Vector2i(16, 6), 0.8)
	var sheet := Game.tex(SHEET % "stream")

	static func flies(it_: MagmaDrake, from_: Vector2, to_: Vector2) -> Gob:
		var g := Gob.new()
		g.it = it_
		g.from = from_
		g.to = to_.round()
		g.position = from_
		g.ring.z_index = -1
		g.ring.tone = it_.marker.tone
		g.ring.top = WALL
		g.ring.mark(g.to, Spout.WIDE)
		g.ring.lean = GROUND.y
		g.add_child(g.shade)
		g.add_to_group("crater")
		it_.get_parent().add_child(g.ring)
		it_.get_parent().add_child(g)
		return g

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _physics_process(_dt: float) -> void:
		var k := float(Game.now() - born) / FLIES
		ring.progress = k
		if k < 1.0:
			position = from.lerp(to, k)
			up = 6.0 + 4.0 * HIGH * k * (1.0 - k)
			queue_redraw()
			return
		Crater.thud(get_parent(), to)
		Puddle.lies(it, to)
		var hero := Lesson.hero_of(self)
		if hero and ring.holds(hero.global_position):
			it.harms(hero, "gob", to)
		Crater.lands(ring)
		ring = null
		queue_free()

	func _draw() -> void:
		for layer in 3:
			draw_texture_rect_region(sheet, Rect2(Vector2(-16, -16.0 - roundf(up)), CELL), Rect2(Vector2(7, layer) * CELL, CELL))


class Rubble extends Sprite2D:
	## A piece of the mountain it wore. It is in everybody's way.
	const FOOT := Vector2(28, 11)                      # px: the ground that it takes
	const GOES := 1100
	var it: MagmaDrake
	var kind := 0
	var broke := -1
	var wall := CollisionShape2D.new()
	var shade := Actor.make_shadow(Vector2i(39, 13))

	static func stands(it_: MagmaDrake, at: Vector2, kind_: int) -> void:
		var r := Rubble.new()
		r.it = it_
		r.kind = kind_
		Crater.dress(r, "rubble", Vector2i(60, 68), Vector2i(30, 54))
		r.frame = kind_ * 2
		r.position = at
		r.add_child(r.shade)
		r.add_to_group("rubble")
		r.add_to_group("crater")
		r.wall.shape = RectangleShape2D.new()
		r.wall.shape.size = FOOT
		r.wall.position = at - Vector2(0, FOOT.y / 2.0 - 4.0)
		it_.get_parent().add_child(r)
		it_.get_parent().get_parent().blocks.add_child(r.wall)
		var hero := Lesson.hero_of(r)                  # nobody is walled in
		if hero and Rect2(r.wall.position - FOOT / 2.0, FOOT).grow(5).has_point(hero.global_position):
			hero.global_position.y = r.wall.position.y + FOOT.y / 2.0 + 8.0

	func _exit_tree() -> void:
		if is_instance_valid(wall):
			wall.queue_free()

	func breaks() -> void:
		if broke >= 0:
			return
		broke = Game.now()
		remove_from_group("rubble")
		wall.queue_free()
		frame = kind * 2 + 1
		shade.visible = false
		Crater.shards(get_parent(), position, 14, HOT + BLACK, 14.0, 16.0)
		for i in 3:
			Crater.puff(get_parent(), position + Vector2(-12 + 12 * i, -8 - 6 * (i % 2)), 2)

	func _process(_dt: float) -> void:
		if broke >= 0 and Game.now() - broke > GOES:
			visible = Game.now() / 66 % 2 == 0
			if Game.now() - broke > GOES + 400:
				queue_free()


class OldTail extends Actor:
	## It was only its coat. It hops after Lio all the same, for a while.
	const HOP := 498                                   # ms
	const GOES := 27.0                                 # px a hop
	const LIVES := 6500
	const WIDE := 40.0                                 # px over the ground: so far the floor feels it
	const UPS := [0, 5, 9, 7, 2, 0]
	var it: MagmaDrake
	var born := Game.now()
	var way := Vector2.DOWN
	var row := 2
	var hopped := -1
	var ring := Boss.Marker.new()                      # there it comes down next

	static func hops(it_: MagmaDrake, at: Vector2) -> void:
		var o := OldTail.new()
		o.it = it_
		o.position = at
		o.ring.z_index = -1
		o.ring.tone = it_.marker.tone
		o.ring.top = WALL
		o.ring.visible = false
		it_.get_parent().add_child(o.ring)
		it_.get_parent().add_child(o)

	func _exit_tree() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _ready() -> void:
		add_to_group("foe")
		add_to_group("crater")
		thing = true
		max_hp = 14
		hp = max_hp
		high = 8.0
		make_sprite(Game.tex(SHEET % "tail"), Vector2i(72, 56), Vector2i(36, 38), Vector2i(41, 13))
		add_box(Vector2(14, 6), FOES)
		collision_mask = WALLS

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		if frozen():
			return
		var t := Game.now()
		var hero := Lesson.hero_of(self)
		var n := (t - born) / HOP
		var f := (t - born) % HOP / STEP
		if n != hopped:
			hopped = n
			if n > 0:
				Crater.thud(get_parent(), global_position)
				it.keys.rattles(global_position, 4.0, 64.0)
				if hero and not dead and Crater.far(hero.global_position, global_position) < WIDE:
					it.harms(hero, "tail", global_position)
			if hero and not hero.dead:
				way = (hero.global_position - global_position).normalized()
				row = dir8(way / GROUND)
			ring.mark(global_position + way * GOES * 0.9, WIDE)
			ring.lean = GROUND.y
			ring.visible = true
		ring.progress = float((t - born) % HOP) / HOP
		if t - born > LIVES:
			fall()
			return
		velocity = way * GOES / 0.332 if f >= 1 and f <= 4 else Vector2.ZERO
		if velocity:
			move_and_slide()
		set_frame(row, mini(f, 5))

	func on_death() -> void:
		fall()

	func fall() -> void:
		if is_queued_for_deletion():
			return
		Crater.shards(get_parent(), global_position, 12, HOT + BLACK, 8.0, 16.0)
		Crater.puff(get_parent(), global_position + Vector2(0, -6), 2)
		queue_free()


class Coil extends Sprite2D:
	## Asleep, round a stove that is long cold.
	const BREATH := 330
	var eye := false
	var head := false

	func _init() -> void:
		Crater.dress(self, "coil", Vector2i(176, 116), Vector2i(88, 78 + 28))
		position = BEACON + Vector2(0, 28)             # (sorted by where it lies, not by where the Beacon stands)

	func _process(_dt: float) -> void:
		frame = 5 if head else 4 if eye else Game.now() / BREATH % 4


class Throw extends Node:
	## Lio goes up, and comes down: on something.
	var hero: Hero
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var low := 0.0                                     # px over the ground: there he begins,
	var end := 0.0                                     # and there he comes down
	var ms := 640
	var high := 70.0
	var strikes := false                               # sword first
	var then: Callable
	var born := Game.now()

	static func goes(it: Node, hero_: Hero, to_: Vector2, ms_: int, high_: float, end_ := 0.0, strikes_ := false, then_ := Callable()) -> Throw:
		var f := Throw.new()
		f.hero = hero_
		f.from = hero_.global_position
		f.low = -hero_.sprite.position.y
		f.to = to_
		f.ms = ms_
		f.high = high_
		f.end = end_
		f.strikes = strikes_
		f.then = then_
		hero_.set_physics_process(false)
		hero_.velocity = Vector2.ZERO
		hero_.swing = {}
		hero_.queued = false
		hero_.touch_attack = false
		hero_.touch_step = false
		hero_.kb_px = 0.0
		hero_.safe_until = Game.now() + ms_ + 400
		hero_.toss_from = -Hero.TOSS_MS * 2
		f.add_to_group("crater")
		it.get_parent().add_child(f)
		return f

	func _exit_tree() -> void:
		if is_instance_valid(hero):
			hero.set_physics_process(true)

	func _physics_process(_dt: float) -> void:
		if not is_instance_valid(hero):
			queue_free()
			return
		var k := clampf(float(Game.now() - born) / ms, 0.0, 1.0)
		hero.global_position = from.lerp(to, k)
		hero.sprite.position.y = -roundf(lerpf(low, end, k) + 4.0 * high * k * (1.0 - k))
		hero.update_hit_reactions()
		var act := "attack" if strikes else "idle"
		var f := (0 if k < 0.25 else 1 if k < 0.55 else 2 if k < 0.86 else 3) if strikes else 0
		hero.set_frame(int(Hero.ACTIONS[act][0]) * 8 + Hero.ROW_OF_DIR8[hero.dir], f)
		if k >= 1.0:
			hero.set_physics_process(true)
			if end == 0.0:
				hero.sprite.position.y = 0.0
				hero.anim = ""
				hero.play("idle")
				Crater.puff(get_parent(), hero.global_position + Vector2(0, -2), 0)
			set_physics_process(false)
			queue_free()
			if then.is_valid():
				then.call()


class Glints extends Node2D:
	## Gold, on what is Lio's just now.
	var spots: Array = []                              # where
	var sheet := Game.tex(SHEET % "glint")

	func _init() -> void:
		z_index = 3

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		for i in spots.size():
			var f := (Game.now() + i * 260) % 780 / 70
			if f < 5:
				var off: Vector2 = [Vector2(-5, 0), Vector2(5, -3), Vector2(1, 3)][(Game.now() + i * 260) / 780 % 3]
				draw_texture_rect_region(sheet, Rect2((spots[i] + off).round() - Vector2(8, 8), Vector2(16, 16)), Rect2(f * 16, 0, 16, 16))
