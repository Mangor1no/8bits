class_name Dunes
extends RefCounted
## What the Sandshade Scorpion's fight is made of (sandshade.gd; the pictures: art/src/handdrawn/scorpion/things.py). Sand is its element, and glass is Lio's: where
## its hot sting comes down, or the sun burns through it, the sand melts. Glowing it burns; cold it holds, and it is smooth.
## Glass: all of it that lies in the sand: lakes, sheets, ribbons. Ridge: the sand over its back, as it runs below, and its sting sticks out; under glass one sees
## itself. Ray: the sun, through its tail, in two spots or three. Gust: the sand that its pincers throw. Pit: the funnel, and Gob: what its tail flings out of it.
## Wave: all of that sand, thrown out again. Shards, Words, Once: a splash, a burst, a puff of dust.

const SHEET := "enemies/sandshade-scorpion-%s.png"
const PICTURES := ["glass", "lake", "splash", "melt", "gob", "gust", "clap", "burst", "puff", "ridge", "shade", "hole", "pit", "wave", "shard", "spot", "word", "desert", "sand", "caps"]
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const FLOOR := Rect2(Stage.LEFT + 8, 44, Stage.BROAD - 16, 254)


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
	return ((a - b) / GROUND).length()


static func toward(angle: float) -> Vector2:
	return Vector2.from_angle(angle) * GROUND


class Piece extends RefCounted:
	## A sheet, or a piece of the ribbon that the sun leaves; or a lake, where the sting came down.
	var at := Vector2.ZERO
	var kind := 0                                      # its row of pictures: 0, 1 sheets; 2 a lake
	var born := 0
	var lasts := 0                                     # ms
	var cracked := -1
	var breaks := -1                                   # then it falls to pieces
	var buried := -1
	var glints := true                                 # (a ribbon with a glint on every piece is a rope)
	var over: Piece                                    # a lake lies over it: till that has gone it isn't seen

	func wide() -> float:
		return 26.0 if kind < 2 else 69.0

	func pieces() -> int:
		return 9 if kind < 2 else 26

	func shown() -> int:
		## Which of its drawings: it glows and cools (0 to 4), it is cold (5), cracked (6), and the sand comes over it (7 to 9).
		var t := Game.now()
		if buried >= 0:
			return 7 + (t - buried) / Glass.BURIES
		if cracked >= 0:
			return 6
		return mini(5, (t - born) / Glass.COOLS)


class Glass extends Node2D:
	## All of it. Its rims are drawn first, then all bevels, then all insides, then what shines on it: so pieces that lie over one another are one. What still glows
	## lies over all that.
	const COOLS := 180                                 # ms: a drawing, five of them till it is cold
	const BURIES := 170
	const LASTS := [15000, 9000, 5000]                 # ms: then the wind has covered it: a sheet, a lake, a piece of a ribbon
	const MOST := 120
	const FLOATS := [12.0, 12.0]                       # px a second
	const CELL := Vector2(72, 48)
	const LAKE := Vector2(168, 104)
	var pieces: Array[Piece] = []
	var rims := Node2D.new()
	var insides := Node2D.new()
	var shine := Node2D.new()
	var seen: Array = []                               # the drawings that are up
	var beads := 0
	var moves := false
	var sheet := Game.tex(SHEET % "glass")
	var lake := Game.tex(SHEET % "lake")

	func _init() -> void:
		z_index = -7
		for layer in 3:
			var n: Node2D = [rims, insides, shine][layer]
			n.draw.connect(_draws.bind(n, layer))
			add_child(n)

	func melts(at: Vector2) -> void:
		## All that was red melts, to a lake; and when the wind has covered that, there is a sheet in its middle still.
		var q := lies(at)
		q.over = lies(at, 1)

	func lies(at: Vector2, how := 0) -> Piece:
		## A sheet (0), a lake (1), or a piece of a ribbon (2).
		var p := Piece.new()
		p.at = at.round()
		p.kind = 2 if how == 1 else randi() % 2
		p.born = Game.now()
		p.lasts = LASTS[how]
		if how == 2:
			beads += 1
			p.glints = beads % 2 == 0
		pieces.append(p)
		var whole := pieces.filter(func(q): return q.buried < 0)
		if whole.size() > MOST:
			whole[0].buried = Game.now()
		return p

	func holds(p: Vector2, more := 0.0) -> Piece:
		## The cold piece that is there; it bears whoever stands on it.
		for i in range(pieces.size() - 1, -1, -1):
			var q := pieces[i]
			if q.buried < 0 and q.shown() >= 5 and Dunes.far(p, q.at) < q.wide() + more:
				return q
		return null

	func burns(p: Vector2) -> Piece:
		## It still glows there.
		for q in pieces:
			if q.buried < 0 and q.shown() < 5 and Dunes.far(p, q.at) < q.wide() - 3.0:
				return q
		return null

	func breaks(at: Vector2, wide := 16.0) -> void:
		## It falls to pieces there.
		var t := Game.now()
		for q: Piece in pieces.duplicate():
			if q.buried < 0 and Dunes.far(at, q.at) < q.wide() + wide:
				Shards.fly(get_parent(), q.at, q.pieces(), q.wide() * 0.8, 6.0)
				pieces.erase(q)
		Game.shake(3, 220)
		seen = [t]

	func cracks(at: Vector2) -> void:
		for q in pieces:
			if q.cracked < 0 and q.buried < 0 and Dunes.far(at, q.at) < q.wide():
				q.cracked = Game.now()

	func shatters() -> void:
		## Whatever it has slid over breaks, one piece after another: it bears nobody twice.
		var n := 0
		for q in pieces:
			if q.cracked >= 0 and q.buried < 0 and q.breaks < 0:
				q.breaks = Game.now() + 80 + 90 * n
				n += 1

	func covers(at: Vector2, wide: float) -> void:
		## Sand has come down on all of it as far as this from there.
		for q in pieces:
			if q.buried < 0 and Dunes.far(at, q.at) < wide:
				q.buried = Game.now()

	func floats(pit: Pit, dt: float) -> void:
		## All of it runs along with the sand, slower, as rafts do; what comes to the middle is crushed there.
		for q: Piece in pieces.duplicate():
			q.at += pit.draws(q.at, FLOATS) * dt
			if Dunes.far(q.at, pit.position) < q.wide() - 4.0:
				Shards.fly(get_parent(), q.at, q.pieces(), q.wide() * 0.8, 6.0)
				pieces.erase(q)
		moves = true

	func _process(_dt: float) -> void:
		var t := Game.now()
		var now := []
		for q: Piece in pieces.duplicate():
			if q.buried < 0 and t - q.born > q.lasts:
				q.buried = t
			var i := q.shown()
			if q.breaks >= 0 and t >= q.breaks and q.buried < 0:
				Shards.fly(get_parent(), q.at, q.pieces(), q.wide() * 0.8, 8.0)
				pieces.erase(q)
			elif i > 9:
				pieces.erase(q)
			else:
				now.append(i)
		if now != seen or moves:
			seen = now
			moves = false
			for n: Node2D in [rims, insides, shine]:
				n.queue_redraw()

	func _draws(on: Node2D, layer: int) -> void:
		on.draw_rect(Rect2(-40, -40, 1, 1), Color.WHITE)         # (one that draws nothing doesn't clip what is in it)
		var cold := []
		var hot := []
		for q in pieces:
			if not (q.over and q.over.buried < 0 and q.over in pieces):
				(cold if q.shown() > 4 else hot).append(q)
		for row: int in [[0], [3, 1], [2]][layer]:
			for q: Piece in cold:
				if row != 2 or q.glints:
					_draws_one(on, q, row)
		if layer == 2:
			for row in 2:
				for q: Piece in hot:
					_draws_one(on, q, row)

	func _draws_one(on: Node2D, q: Piece, layer: int) -> void:
		## One of its layers: its rim, its inside within the bevel, what shines on it, all of its inside with the bevel.
		var i := mini(9, q.shown())
		if q.kind < 2:
			on.draw_texture_rect_region(sheet, Rect2(q.at.round() - CELL / 2.0, CELL), Rect2(Vector2(i, q.kind * 4 + layer) * CELL, CELL))
		else:                                          # (not over the horizon)
			var at := q.at.round() - LAKE / 2.0
			var cut := Vector2(0, maxf(0.0, 38.0 - at.y))
			on.draw_texture_rect_region(lake, Rect2(at + cut, LAKE - cut), Rect2(Vector2(i, layer) * LAKE + cut, LAKE - cut))


class Ridge extends Node2D:
	## It runs below: a ridge of sand, its sting sticks out like a shark's fin, and behind it the sand falls in again. Under glass there is no ridge: there one
	## sees itself.
	var way := Vector2.RIGHT
	var there := false
	var ridge := Dunes.picture("ridge", Vector2i(104, 80), Vector2i(52, 46))
	var shade := Dunes.picture("shade", Vector2i(176, 136), Vector2i(88, 92))
	var glass: Glass
	var puffed := Vector2.ZERO

	func _init(glass_: Glass) -> void:
		glass = glass_
		z_index = -8
		add_child(ridge)
		glass.insides.add_child(shade)                 # (what is below glass is seen through it, and only there)
		_shows(false)

	func _shows(on: bool) -> void:
		there = on
		visible = on
		shade.visible = on
		glass.insides.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW if on else CanvasItem.CLIP_CHILDREN_DISABLED       # (it costs a picture more)

	func comes(at: Vector2, way_: Vector2) -> void:
		position = at
		puffed = at
		way = way_
		_shows(true)
		_process(0.0)

	func goes() -> void:
		_shows(false)

	func to(at: Vector2) -> void:
		if at.distance_to(position) > 0.05:
			way = (at - position) / GROUND
		position = at
		if puffed.distance_to(at) > 13.0:
			puffed = at
			if glass.holds(at) == null:
				Once.puff(get_parent(), at - way.normalized() * GROUND * 16.0 + Vector2(randf_range(-6, 6), 0), randi() % 2, -7)

	func _process(_dt: float) -> void:
		if not there:
			return
		var row := Actor.dir8(way)
		var f := Game.now() / 66 % 4
		ridge.frame = row * 4 + f
		shade.frame = row * 4 + f
		shade.position = position.round() + Vector2(0, 8)
		ridge.position = position.round() - position


class Once extends Sprite2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := STEP
	var row := 0

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row_ := 0, z := 0) -> Once:
		var o := Once.new()
		o.texture = Game.tex(SHEET % name)
		o.hframes = o.texture.get_width() / cell.x
		o.vframes = o.texture.get_height() / cell.y
		o.centered = false
		o.offset = -Vector2(foot)
		o.position = at.round()
		o.row = row_
		o.z_index = z
		o.frame = row_ * o.hframes
		parent.add_child(o)
		return o

	static func splash(parent: Node, at: Vector2) -> Once:
		var o := plays(parent, "splash", Vector2i(96, 88), Vector2i(48, 64), at + Vector2(0, 1))
		o.step = 66
		return o

	static func melt(parent: Node, at: Vector2) -> Once:
		var o := plays(parent, "melt", Vector2i(208, 168), Vector2i(104, 118), at + Vector2(0, 1))
		o.step = 66
		return o

	static func burst(parent: Node, at: Vector2, big := true, late := 0) -> Once:
		var o := plays(parent, "burst", Vector2i(144, 120), Vector2i(72, 90), at + Vector2(0, 1), int(big))
		o.born += late
		o.visible = late == 0
		return o

	static func crown(parent: Node, at: Vector2, r: float, n: int) -> void:
		## And all round it, too.
		var turn := randf() * TAU
		for i in n:
			var p := at + Dunes.toward(turn + TAU * i / n) * r
			if FLOOR.has_point(p):
				burst(parent, p, false, 60 + i % 3 * 35)

	static func puff(parent: Node, at: Vector2, size: int, z := 0) -> Once:
		var o := plays(parent, "puff", Vector2i(36, 36), Vector2i(18, 18), at, size, z)
		o.step = 75
		return o

	static func hole(parent: Node, at: Vector2) -> Once:
		## Where it went in, or came out: the sand runs back into it.
		var o := plays(parent, "hole", Vector2i(112, 64), Vector2i(56, 30), at, 0, -8)
		o.step = 420
		return o

	func _process(_dt: float) -> void:
		if Game.now() < born:
			return
		visible = true
		var f := (Game.now() - born) / step
		if f >= hframes:
			queue_free()
		else:
			frame = row * hframes + f


class Gust extends Sprite2D:
	## The sand that its pincers throw, as far as they reach: one of them, or both.
	const EACH := 58                                   # ms: a drawing
	var born := Game.now()
	var row := 0
	var both := false

	static func goes(parent: Node, at: Vector2, both_: bool, row_: int) -> void:
		var g := Gust.new()
		g.both = both_
		g.texture = Game.tex(SHEET % ("clap" if both_ else "gust"))
		g.position = at.round()
		g.z_index = -4
		g.row = row_
		parent.add_child(g)
		g._process(0.0)

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / EACH
		if f >= 6:
			queue_free()
		elif both:
			Lesson.on_snow(self, Vector2i(340, 196), Vector2i(170, 104), f, row)
		else:
			Lesson.on_snow(self, Vector2i(300, 176), Vector2i(150, 94), f, row)


class Ray extends Node2D:
	## The sun stands over the mesas, it holds its sting up to it, and through its tail the light falls in two burning spots, and later in three. They follow Lio, and
	## each leaves a ribbon of glass.
	const SUN := Vector2(60, 11)
	const PALE := [Color8(0xFF, 0xFC, 0xE8), Color8(0xFF, 0xE8, 0x9E), Color8(0xFF, 0xB8, 0x4E)]
	var tip := Vector2.ZERO                            # its sting
	var spots: Array[Vector2] = []
	var laid: Array[Vector2] = []                      # of each: the last piece of its ribbon
	var on := false
	var drawn := 0
	var pictures: Array[Sprite2D] = []
	var light := Node2D.new()

	func _init() -> void:
		light.z_index = 4
		add_child(light)
		for i in 3:
			var s := Sprite2D.new()
			s.texture = Game.tex(SHEET % "spot")
			s.z_index = -6
			pictures.append(s)
			add_child(s)
		light.draw.connect(_draws)
		visible = false

	func burns(tip_: Vector2, spots_: Array[Vector2]) -> void:
		tip = tip_
		spots = spots_
		laid.assign(spots.map(func(_p): return Vector2.INF))
		on = true
		visible = true

	func goes() -> void:
		on = false
		visible = false

	func _process(_dt: float) -> void:
		if not on:
			return
		for i in 3:
			pictures[i].visible = i < spots.size()
			if i < spots.size():
				pictures[i].position = spots[i].round()
				Lesson.on_snow(pictures[i], Vector2i(104, 64), Vector2i(52, 34), (Game.now() / 66 + i) % 4, 0)
		if Game.now() / 33 != drawn:
			drawn = Game.now() / 33
			light.queue_redraw()

	func _draws() -> void:
		## Lines of light, in whole pixels: a thin one from the sun, and from its tail to each of the spots one that opens to the ground. They shimmer.
		var beat := Game.now() / 66
		_line(SUN, tip, true, beat)
		for p in spots:
			_line(tip, p, false, beat)

	func _line(a: Vector2, b: Vector2, thin: bool, beat: int) -> void:
		var n := int(maxf(absf(b.x - a.x), absf(b.y - a.y)))
		var flat := absf(b.x - a.x) > absf(b.y - a.y)
		for i in n:
			var p := (a + (b - a) * i / n).round()
			if thin:
				if (i + beat * 3) % 10 < 5:
					light.draw_rect(Rect2(p, Vector2.ONE), PALE[1])
				continue
			var w := 1 + roundi(5.0 * i / n)
			if (i + beat * 5) % 7 < 5:
				_across(p, flat, -w - 1, 1, 2)
				_across(p, flat, w + 1, 1, 2)
			if (i + beat * 3) % 2:
				_across(p, flat, -w, w * 2 + 1, 1)
			_across(p, flat, -(w / 2), w / 2 * 2 + 1, 0 if (i + beat * 5) % 11 < 7 else 1)

	func _across(p: Vector2, flat: bool, start: int, long: int, tone: int) -> void:
		light.draw_rect(Rect2(p + (Vector2(0, start) if flat else Vector2(start, 0)), Vector2(1, long) if flat else Vector2(long, 1)), PALE[tone])


class Gob extends Node2D:
	## A gob of molten glass out of its tail: up, over, and down on its ring. Where it lies there is a sheet, a raft for whoever waits till it is cold.
	const WIDE := 42.0                                 # px over the ground
	const FLIES := 640                                 # ms
	var it: Sandshade
	var from := Vector2.ZERO
	var high := 60.0
	var goal := Vector2.ZERO
	var born := Game.now()
	var landed := false
	var marker := Boss.Marker.new()
	var shadow := Actor.make_shadow(Vector2i(17, 7))
	var gob := Dunes.picture("gob", Vector2i(28, 28), Vector2i(14, 14))

	func _ready() -> void:
		add_to_group("dunes")
		add_child(shadow)
		add_child(gob)
		marker.z_index = -1
		marker.tone = it.marker.tone
		get_parent().add_child(marker)
		marker.mark(goal, WIDE)
		marker.lean = GROUND.y
		_process(0.0)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := minf(1.0, float(ms) / FLIES)
		position = from.lerp(goal, k)
		gob.position.y = -roundf(high * (1.0 - k) + 200.0 * k * (1.0 - k))
		gob.frame = ms / 66 % 4
		marker.progress = k
		if k >= 1.0 and not landed:
			landed = true
			gob.visible = false
			shadow.visible = false
			marker.land()
			Once.splash(get_parent(), goal)
			it.glass.lies(goal)
			Game.shake(2, 160)
			var hero := Lesson.hero_of(self)
			if hero and marker.holds(hero.global_position):
				it.harms(hero, "gob", goal)
		if ms > FLIES + 100:
			queue_free()

	func goes() -> void:
		if not landed:
			queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Pit extends Node2D:
	## The hourglass: all the sand runs round and down to the middle, and takes along what stands on it. What lies on it, floats: glass stays where it is.
	const WIDE := 150.0                                # px over the ground: beyond that it runs no slower
	const REACH := 390.0                               # and from as far as this: from everywhere on the floor
	const TONES := [Color8(0xCD, 0xA7, 0x92), Color8(0xE3, 0xC4, 0xA7), Color8(0xA1, 0x77, 0x75)]
	var born := Game.now()
	var ended := -1
	var bowl := Dunes.picture("pit", Vector2i(208, 116), Vector2i(104, 56))
	var grains: Array = []                             # of each: how far round, how far out, how fast, its tone

	func _init() -> void:
		z_index = -8
		add_child(bowl)
		for i in 260:
			grains.append([randf() * TAU, randf_range(14.0, REACH), randf_range(0.8, 1.25), i % 3])

	func ends() -> void:
		if ended < 0:
			ended = Game.now()

	func open() -> float:
		## 0 to 1.
		var t := Game.now()
		return clampf((t - born) / 500.0, 0.0, 1.0) if ended < 0 else clampf(1.0 - (t - ended) / 250.0, 0.0, 1.0)

	func draws(p: Vector2, fast: Array) -> Vector2:
		## So fast it takes along who stands there: down, and round.
		var off := (position - p) / GROUND
		var k := minf(1.0, off.length() / WIDE)
		if off.length() < 2.0:
			return Vector2.ZERO
		return (off.normalized() - off.orthogonal().normalized() * 0.4) * GROUND * lerpf(fast[0], fast[1], k) * open()

	func _process(dt: float) -> void:
		var k := open()
		if ended >= 0 and k <= 0.0:
			queue_free()
			return
		bowl.frame = int(k * 2.99) if k < 1.0 else 3 + Game.now() / 83 % 6
		for g: Array in grains:
			var fast: float = (54.0 + 2600.0 / (g[1] + 12.0)) * g[2]
			g[0] += fast * 0.62 / maxf(12.0, g[1]) * dt
			g[1] -= fast * dt
			if g[1] < 12.0:
				g[1] = randf_range(WIDE * 0.7, REACH)
				g[0] = randf() * TAU
		queue_redraw()

	func _draw() -> void:
		var k := open()
		for g: Array in grains:
			if g[1] > REACH * k:
				continue
			for q in 3:                                # a short streak, along the way it runs
				var p: Vector2 = (Vector2.from_angle(g[0] - q * 2.4 / maxf(14.0, g[1])) * (g[1] + q * 1.8) * GROUND).round()
				if FLOOR.grow(6).has_point(p + position):
					draw_rect(Rect2(p, Vector2.ONE), TONES[g[3]])


class Wave extends Node2D:
	## The glass is turned: all of that sand comes out again, one ring, and buries what lies there. Whoever stands on glass has it run through below him.
	const FROM := 14.0                                 # px over the ground: drawing by drawing it is so much further out (things.WAVE)
	const EACH := 13.5
	const DRAWINGS := 30                               # as far as the edges of the floor
	const BAND := 9.0
	var it: Sandshade
	var born := Game.now()
	var second := false                                # another one, a moment later: and the first has buried all of the glass
	var met := false                                   # it has come to him: over him, or below him
	var ring := Dunes.picture("wave", Vector2i(640, 271), Vector2i(320, 137))

	func _init() -> void:
		z_index = -6
		add_child(ring)
		add_to_group("dunes")
		ring.visible = false

	func goes() -> void:
		queue_free()

	func wide() -> float:
		return FROM + EACH * (Game.now() - born) / STEP

	func _physics_process(_dt: float) -> void:
		if Game.now() < born:
			return
		if not ring.visible:
			ring.visible = true
			if second:
				Once.burst(get_parent(), position)
				Game.shake(4, 320)
		var f := (Game.now() - born) / STEP
		var hero := Lesson.hero_of(self)
		if not met and hero and (f >= DRAWINGS or Dunes.far(hero.global_position, position) < wide() + BAND):        # (and at last it is in the corners, too)
			met = true
			if it.glass.holds(hero.global_position, 2.0) == null:
				it.harms(hero, "wave", position)
		if f >= DRAWINGS:
			it.glass.covers(position, 999.0)
			queue_free()
			return
		ring.frame = f
		it.glass.covers(position, wide() - 40.0)       # (when it has gone all the way through below a sheet)
		it.sand.turns(position, wide() - 10.0, Drift.Snow.WHITE)


class Wind extends Node2D:
	## Wisps of sand, low over the floor.
	const TONES := [Color8(0xD4, 0xAE, 0x98), Color8(0xE3, 0xC4, 0xA7)]
	const PARTS := [[0, 7], [9, 4], [15, 2]]           # px: each is a broken line
	var wisps: Array = []                              # of each: where, how fast, its tone, where in its sway

	func _init() -> void:
		z_index = -5
		for i in 25:
			wisps.append([Vector2(Stage.LEFT - 40.0 + randf() * (Stage.BROAD + 80.0), randf_range(48.0, 298.0)), randf_range(46.0, 88.0), i % 2, randf() * TAU])

	func _process(dt: float) -> void:
		var t := Game.now()
		for w: Array in wisps:
			w[0] += Vector2(-w[1], 5.0 * sin(t * 0.0016 + w[3])) * dt
			if w[0].x < Stage.LEFT - 40.0:
				w[0] = Vector2(Stage.RIGHT + 20.0 + randf() * 40.0, randf_range(48.0, 298.0))
		queue_redraw()

	func _draw() -> void:
		for w: Array in wisps:
			var at: Vector2 = w[0].round()
			for i in 3:
				draw_rect(Rect2(at + Vector2(PARTS[i][0], int(i == 1)), Vector2(PARTS[i][1], 1)), TONES[w[2]])


class Shards extends Node2D:
	## Splinters of glass: they fly, they turn, they lie there, and the sand has them.
	const PULL := 330.0                                # px a second, each second
	const LIES := 900
	const CELL := Vector2(14, 14)
	var bits: Array = []                               # of each: where on the ground, how high, how it goes, how fast up, which one, when it came down
	var sheet := Game.tex(SHEET % "shard")

	static func fly(parent: Node, at: Vector2, n: int, wide: float, high: float, up := 0.0, sheet_: Texture2D = null, kinds := [0, 1, 2, 3]) -> void:
		var s := Shards.new()
		if sheet_:
			s.sheet = sheet_
		s.position = at.round()
		s.z_index = 1
		for i in n:
			var a := TAU * (i + randf()) / n
			s.bits.append([Vector2.from_angle(a) * GROUND * wide * randf(), up + randf() * high, Vector2.from_angle(a) * GROUND * randf_range(24.0, 88.0), randf_range(50.0, 150.0), kinds.pick_random(), -1])
		parent.add_child(s)

	func _process(dt: float) -> void:
		var t := Game.now()
		var left := false
		for b: Array in bits:
			if b[5] >= 0:
				left = left or t - int(b[5]) < LIES
				continue
			left = true
			b[0] += b[2] * dt
			b[1] += b[3] * dt
			b[3] -= PULL * dt
			if b[1] <= 0.0:
				b[1] = 0.0
				b[5] = t
		if not left:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for i in bits.size():
			var b: Array = bits[i]
			var f := (t / 50 + i) % 4
			if b[5] >= 0:
				var ms: int = t - int(b[5])
				if ms >= LIES:
					continue
				f = 4 if ms < LIES / 2 else 5
			draw_texture_rect_region(sheet, Rect2((b[0] - Vector2(0, b[1])).round() - CELL / 2.0, CELL), Rect2(Vector2(f, b[4]) * CELL, CELL))


class Words extends Node2D:
	## What one hears: BONK! SNIP! SNAP! It jumps out, letter by letter, shakes, and drops.
	const CELL := Vector2(22, 26)
	const FOOT := Vector2(11, 20)
	const EACH := 38
	const HOLDS := 300
	var text := ""
	var born := Game.now()
	var letters := "BONKSIPACL!"
	var row := 0
	var sheet := Game.tex(SHEET % "word")

	static func say(parent: Node, at: Vector2, what: String, letters_ := "", sheet_: Texture2D = null, row_ := 0) -> void:
		var w := Words.new()
		if sheet_:
			w.letters = letters_
			w.sheet = sheet_
			w.row = row_
		w.position = Vector2(clampf(at.x, Stage.LEFT + 34.0, Stage.RIGHT - 34.0), maxf(44.0, at.y)).round()
		w.text = what
		w.z_index = 9
		parent.add_child(w)

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH + HOLDS + 300:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var n := text.length()
		for i in n:
			var ms := Game.now() - born - i * EACH
			var late := ms - HOLDS
			if ms < 0 or late > 200:
				continue
			var k := minf(1.0, ms / 130.0)
			var at := Vector2((i - (n - 1) / 2.0) * 13.0, -12.0 * sin(PI * 0.5 * k) - 4.0 * sin(PI * i / maxi(1, n - 1)))
			if ms > 130 and ms < 330:
				at.x += [-1.0, 1.0][ms / 33 % 2]
			if late > 0:
				at.y += 0.0007 * late * late
			draw_texture_rect_region(sheet, Rect2(at.round() - FOOT, CELL), Rect2(Vector2(letters.find(text[i]) * 2 + int(ms > 90 and ms < 200 or late > 0), row) * CELL, CELL))
