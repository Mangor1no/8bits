class_name Sung
extends RefCounted
## What the Siren of Grey Water sings, and the water does (siren.gd; the pictures: art/src/handdrawn/siren/things.py):
## Tide: the water over the whole floor; Lio wades in it. Rock: hers. Tooth: a rock of the reef round it. Note: it hangs over a ring, and after a while the water leaps up there; one
## blow, and it goes back to her. Voice: a drowned one that sings with her. Stave: her song on its way to Lio, whom it draws. Boat: it follows the
## song, too, until its lantern is lit. Shade: she herself, under the water. Fin: her white flag, all that is seen of her over it. Figure: a note
## that she holds, and the shape it gives the water, which then leaps wherever it is loud (Jets). Answer: Coralie sings back.

const SHEET := "enemies/siren-%s.png"
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.62)                       # it is this flat (Boss.Marker.FLAT_RING)
const ISLES := [Rect2(-71, 140, 36, 36), Rect2(-77, 245, 35, 35), Rect2(282, 158, 34, 36), Rect2(270, 278, 38, 30)]      # the grass in the temple's floor: the water doesn't reach over it
const NOBODY := Vector2(-99, -99)                      # the box of what hangs in the air, or only cuts the water: he doesn't bump into it (Hero._eased_out)
const LINE := Color8(0x18, 0x16, 0x32)
const VOICE := Color8(0x74, 0xE8, 0xD4)
const BRIGHT := Color8(0xDA, 0xFF, 0xF0)
const FOAM := Color8(0xB8, 0xE6, 0xDC)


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


class Once extends Node2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var picture: Sprite2D

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2) -> Once:
		var o := Once.new()
		o.position = at.round()
		o.picture = Sung.picture(name, cell, foot)
		o.add_child(o.picture)
		parent.add_child(o)
		return o

	static func splash(parent: Node, at: Vector2) -> Once:
		return plays(parent, "splash", Vector2i(100, 76), Vector2i(50, 54), at)

	static func crown(parent: Node, at: Vector2, r: float, many: int) -> void:
		## A ring of small ones round it, so that the water leaps wherever it was red.
		var from := randf() * TAU
		for i in many:
			var o := plays(parent, "jet", Vector2i(24, 40), Vector2i(12, 32), at + Vector2.from_angle(from + i * TAU / many) * GROUND * r)
			o.born += i * 53 % 90
			o.visible = false

	func _process(_dt: float) -> void:
		visible = Game.now() >= born
		var f := maxi(0, Game.now() - born) / STEP
		if f >= picture.hframes:
			queue_free()
		else:
			picture.frame = f


class Swell extends Sprite2D:
	## The broad wave that her flag throws up: a bow of it runs out from her rock over the water, and thins out.
	const CELL := Vector2i(236, 176)
	const FOOT := Vector2i(118, 92)
	const FIRST := 40.0                                # px over the ground: there it rises,
	const EACH := 19.0                                 # and so much further it is with every drawing
	const N := 9                                       # (the last one is only foam)
	const HALF := 0.593                                # 34 degrees to each side
	const DEEP := 11.0                                 # px: so far before it and behind it it still carries him off
	const FLOOR := Rect2(Stage.LEFT, 36, 400, 268)
	var her: Siren
	var from := Vector2.ZERO
	var way := 0                                       # one of eight
	var born := Game.now()
	var had := false

	static func runs(her_: Siren, way_: int) -> Swell:
		var s := Swell.new()
		s.her = her_
		s.from = her_.global_position.round()
		s.way = way_
		s.texture = Game.tex(SHEET % "swell")
		s.region_enabled = true
		s.centered = false
		s.add_to_group("sung")
		her_.get_parent().add_child(s)
		s._process(0.0)
		return s

	func goes() -> void:
		queue_free()

	func crest() -> float:
		return FIRST + EACH * (Game.now() - born) / float(STEP)

	func holds(p: Vector2) -> bool:
		var q := (p - from) / GROUND
		return absf(q.length() - crest()) <= DEEP and absf(angle_difference(q.angle(), way * PI / 4.0)) <= HALF

	func _physics_process(_dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if not had and hero and not her.dead and Game.now() - born < (N - 1) * STEP and holds(hero.global_position) and not her.dry(hero.global_position):
			had = her.harms(hero, "swell", from)

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / STEP
		if f >= N:
			queue_free()
			return
		position = (from + Vector2.from_angle(way * PI / 4.0) * GROUND * (FIRST + EACH * f)).round()
		var corner := position - Vector2(FOOT)
		var box := Rect2(corner, CELL).intersection(FLOOR)                                             # (not over the wall)
		offset = box.position - position
		region_rect = Rect2(Vector2(f * CELL.x, way * CELL.y) + box.position - corner, box.size)


class Tide extends Sprite2D:
	## It runs in over the floor, wave after wave, and lies there. At half her strength it is high, and dark; once she is free it is clear.
	const RUNS := 1500.0
	const SPREADS := 0.21                              # px each ms: from her outward
	const RING_MS := 720.0
	const DEEP := [4.0, 6.0, 4.0]                      # px that he stands in it
	enum { GREY, DARK, CLEAR }

	var born := -1
	var water := GREY
	var next := GREY
	var turned_at := -1
	var middle := Vector2(120, 100)
	var rings: Array = []                              # of each: where, since when, how wide it gets
	var last := Vector2.INF                            # where Lio made his last one
	var stones: Array = []                             # what stands in it: where, and how wide
	var draws := 0.0                                   # how strongly it runs in to her rock now,
	var wants := 0.0                                   # and should
	var rock := Vector2.ZERO
	var over := Node2D.new()

	func _init() -> void:
		texture = Game.tex(SHEET % "tide")
		centered = false
		region_enabled = true
		region_rect = Rect2(0, 0, 400, 304)
		offset = Vector2(Stage.LEFT, 0)
		z_index = -9                                   # over the floor, under the shadows and the markers
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/tide.gdshader")
		over.draw.connect(_rings)
		add_child(over)

	func _ready() -> void:
		get_parent().child_entered_tree.connect(func(n: Node) -> void:                      # whoever lands in it, or dashes through it, throws up no dust
			if n is FX.OneShot and n.texture.resource_path.ends_with("step-dust.png") and over_him(n.position):
				n.modulate = Color8(0x8E, 0xE4, 0xDE)
				ripples(n.position, 18.0))

	func runs_in() -> void:
		born = Game.now()

	func turns(to: int, from: Vector2) -> void:
		turned_at = Game.now()
		next = to
		middle = from

	func front() -> float:
		if born < 0:
			return -20.0
		var k := (Game.now() - born) / RUNS
		return 30.0 + 296.0 * minf(1.0, k + 0.07 * sin(minf(k, 1.0) * TAU * 3.0))          # three waves, and between them it draws back a little

	func over_him(at: Vector2) -> bool:
		return at.y < front() - 6.0 and not ISLES.any(func(isle): return isle.has_point(at))

	static func wet(at: Vector2) -> bool:
		## Whether the water gets there at all: between the temple's two banks of grass, and round what grows in its floor.
		return Rect2(Stage.LEFT + 9, 36, 382, 261).has_point(at) and not ISLES.any(func(isle): return isle.has_point(at))

	func ripples(at: Vector2, big := 11.0) -> void:
		rings.append([at.round(), Game.now(), big])

	func _process(dt: float) -> void:
		var t := Game.now()
		draws = move_toward(draws, wants, dt * 1.6)
		if turned_at >= 0 and t - turned_at > 2200:
			water = next
			turned_at = -1
		for v: Array in [["front", front()], ["water", water], ["next", next], ["shown", t / 166 % 8], ["middle", middle], ["radius", 0.0 if turned_at < 0 else (t - turned_at) * SPREADS]]:
			material.set_shader_parameter(v[0], v[1])
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.sprite.position.y >= 0.0:     # (thrown up, he is out of it)
			var wet := over_him(hero.global_position)
			hero.sink(DEEP[water] if wet else 0.0)
			hero.shadow.visible = not wet
			if wet and last.distance_to(hero.global_position) > 12.0:                       # a ring for every step
				last = hero.global_position
				ripples(last)
		elif hero:
			hero.shadow.visible = true
		over.queue_redraw()

	func _rings() -> void:
		var t := Game.now()
		rings = rings.filter(func(r): return t - r[1] < RING_MS * maxf(1.0, r[2] / 60.0))
		for r: Array in rings:
			var k := (t - int(r[1])) / (RING_MS * maxf(1.0, float(r[2]) / 60.0))
			if k < 0.7 or int(k * 40.0) % 2:
				Mirrors.ring(over, r[0], 4.0 + float(r[2]) * sqrt(k), FOAM, wet)
		if draws > 0.0:
			_runs(t)
		var breath := t / 250 % 2
		for s: Array in stones:
			if over_him(s[0]):
				Mirrors.ring(over, s[0], float(s[1]) + breath, FOAM)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.sprite.position.y > 0.0:      # round his legs
			Mirrors.ring(over, hero.global_position.round() + Vector2(0, -1), 7.0 + breath, FOAM)

	func _runs(t: int) -> void:
		## Foam on it, from all sides in to her rock, quicker and quicker.
		for i in int(72.0 * minf(1.0, draws)):
			var k := fposmod(i * 0.377 + t / 2300.0, 1.0)
			var r := 330.0 - 300.0 * k * sqrt(k)
			var a := i * 2.39996 + 0.5 * (1.0 - k)
			var long := 4.0 + 13.0 * k
			var p := rock + Vector2.from_angle(a) * GROUND * r
			var q := rock + Vector2.from_angle(a + 0.5 * long / 300.0) * GROUND * (r + long)
			if wet(p) and wet(q):
				over.draw_line(p.round() + Vector2(0.5, 0.5), q.round() + Vector2(0.5, 0.5), FOAM if k > 0.45 else Color8(0x78, 0xA8, 0xB4), 1.0)


class Rock extends Node2D:
	## Black, and wet. It comes up out of the water when she wants to sit, and goes down with her.
	var up := 0.0                                      # 0: under the water; 1: it stands there
	var picture := Sung.picture("rock", Vector2i(76, 56), Vector2i(38, 40))

	func _ready() -> void:
		add_child(picture)

	func _process(_dt: float) -> void:
		var f := roundi(up * 8.0)
		visible = f > 0
		if visible:
			picture.frame = f - 1 if f < 8 else 8 + Game.now() / 166 % 4


class Tooth extends Node2D:
	## One of the reef's black rocks. It comes up as she begins to sing, and sinks again when her song is over.
	var kind := 0
	var born := 0
	var gone := -1
	var picture := Sung.picture("reef", Vector2i(44, 48), Vector2i(22, 38))

	func _ready() -> void:
		add_to_group("sung")
		add_to_group("teeth")
		add_child(picture)
		_process(0.0)

	func _process(_dt: float) -> void:
		var t := Game.now()
		var f := (t - born) / STEP if t >= born else -1
		if gone >= 0:
			f = mini(f, 5) - (t - gone) / STEP
			if f < 0:
				queue_free()
		elif f >= 6:
			f = 6 + (t / 166 + kind) % 4
		picture.visible = f >= 0
		picture.frame = kind * picture.hframes + maxi(0, f)

	func sinks() -> void:
		if gone < 0:
			gone = Game.now()

	func goes() -> void:
		sinks()


class Note extends Actor:
	## It hangs over its ring as long as her tune takes. Then the water leaps up there, unless a blow has sent the note back to her.
	const HIGH := 27.0
	const WIDE := 25.0
	const STANDS := 17.0                               # px: so thick is the water, as long as it stands
	const FLIES := 300.0                               # ms, from her to its place,
	const HOME := 380.0                                # and back
	const CELL := Vector2i(26, 28)

	var her: Siren
	var kind := 0
	var from := Vector2.ZERO                           # on the ground under it
	var from_high := 40.0
	var goal := Vector2.ZERO
	var born := Game.now()
	var due := 0                                       # when the water leaps
	var up := 0.0
	var gold := -1                                     # struck, at that time
	var risen := false
	var landed := false
	var marker := Boss.Marker.new()

	func _ready() -> void:
		add_to_group("sung")
		add_to_group("notes")
		thing = true
		high = HIGH
		make_sprite(Game.tex(SHEET % "note"), CELL, Vector2i(13, 15), Vector2i(13, 5))
		box = NOBODY
		marker.z_index = -1
		get_parent().add_child(marker)
		marker.mark(goal, WIDE)
		_physics_process(0.0)

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		var ringing := (t - born) / 130 % 2
		if gold >= 0:                                  # the wrong way round: back it goes
			var k := minf(1.0, (t - gold) / HOME)
			global_position = goal.lerp(her.global_position + Vector2(0, 1), k * k)
			_lifts(lerpf(up, her.throat(), k * k) + 16.0 * sin(PI * k))
			sprite.frame = kind * sprite.hframes + 2 + (t - gold) / 66 % 2
			if k >= 1.0:
				her.stung(self)
				goes()
			return
		var k := minf(1.0, (t - born) / FLIES)
		global_position = from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k))
		up = lerpf(from_high, HIGH, k) + 18.0 * sin(PI * k) + (1.5 * sin((t - born) / 160.0) if k >= 1.0 else 0.0)
		_lifts(up)
		sprite.frame = kind * sprite.hframes + ringing
		if k > 0.6 and not risen and not is_in_group("foe"):
			add_to_group("foe")
		if not landed:
			marker.progress = clampf(float(t - born) / (due - born), 0.0, 1.0)
		if t >= due - STEP and not risen:              # the water swells,
			risen = true
			remove_from_group("foe")
			sprite.visible = false
			shadow.visible = false
			Once.plays(get_parent(), "spout", Vector2i(52, 88), Vector2i(26, 74), goal)
			Once.crown(get_parent(), goal, WIDE - 9.0, 6)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if t >= due and not landed:                    # and leaps
			landed = true
			marker.land()
			her.tide.ripples(goal, 26.0)
			Game.shake(1, 90)
			if hero and marker.holds(hero.global_position):
				her.harms(hero, "refrain", goal)
		elif landed and hero and t < due + 2 * STEP and Sung.far(hero.global_position, goal) < STANDS:
			her.harms(hero, "refrain", goal)
		if t >= due + 3 * STEP:
			goes()

	func _lifts(px: float) -> void:
		sprite.position.y = -roundf(px)

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if gold >= 0 or risen:
			return
		gold = Game.now()
		flash_until = gold + 50
		goal = global_position
		remove_from_group("foe")
		marker.visible = false
		Bedtime.Sparks.fly(get_parent(), global_position + Vector2(0, -up), 7, 6.0, 6.0)
		Game.shake(1, 80)
		if at.x > global_position.x:                   # (it swings about as it is struck)
			sprite.flip_h = true

	func goes() -> void:
		remove_from_group("foe")
		remove_from_group("notes")
		queue_free()

	func _exit_tree() -> void:
		marker.queue_free()


class Voice extends Actor:
	## One whom the grey water has taken, and who sings with her, a bar behind. One blow, and it is still.
	enum { RISES, HUMS, SINGS, BURSTS }

	var her: Siren
	var act := RISES
	var act_at := Game.now()
	var to_sing: Array = []                            # when each of its notes comes, and when the water leaps for it

	func _ready() -> void:
		add_to_group("sung")
		add_to_group("choir")
		thing = true
		high = 18.0
		make_sprite(Game.tex(SHEET % "choir"), Vector2i(40, 48), Vector2i(20, 40), Vector2i(0, 0))
		add_box(Vector2(14, 6), 0)
		collision_mask = 0
		her.tide.ripples(global_position, 20.0)

	func _does(what: int) -> void:
		act = what
		act_at = Game.now()

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		var f := (t - act_at) / STEP
		match act:
			RISES:
				if f >= 4:
					_does(HUMS)
					add_to_group("foe")
			HUMS:
				f = f / 2 % 4
				if to_sing and t >= int(to_sing[0][0]) - 2 * STEP:
					_does(SINGS)
			SINGS:
				if to_sing and t >= int(to_sing[0][0]):
					var n: Array = to_sing.pop_front()
					her.sings_out(global_position, 24.0, int(n[1]))
					her.tide.ripples(global_position, 14.0)
				if f >= 4:
					if to_sing and t >= int(to_sing[0][0]) - 2 * STEP or not to_sing:
						_does(HUMS)
			BURSTS:
				if f >= 4:
					queue_free()
					return
		sprite.frame = act * sprite.hframes + clampi(f, 0, 3)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if act == BURSTS:
			return
		flash_until = Game.now() + 50
		Game.shake(2, 110)
		goes()

	func goes() -> void:
		if act == BURSTS:
			return
		remove_from_group("foe")
		remove_from_group("choir")
		_does(BURSTS)
		her.tide.ripples(global_position, 26.0)


class Stave extends Node2D:
	## Five lines, and notes that run along them: her song, on its way to him. It leaves her as a thread and opens. It ends at a column, if he stands
	## behind one.
	const APART := 5.2                                 # px from line to line
	const STARTS := [26.0, 17.0, 9.0, 17.0, 26.0]      # px from her throat: there each line begins,
	const ENDS := [22.0, 15.0, 19.0, 13.0, 20.0]       # and so far from him it ends
	const RUNS := 0.085                                # px each ms
	const GLYPHS := [["...#..", "...##.", "...#.#", "...#.#", "...#..", ".###..", "####..", ".##..."], ["...#", "...#", "...#", "...#", ".###", "####", ".##."]]

	var from := Vector2.ZERO                           # her throat
	var to := Vector2.ZERO                             # and him
	var strong := 1.0
	var born := Game.now()

	func _ready() -> void:
		add_to_group("sung")
		z_index = 2

	func goes() -> void:
		queue_free()

	func _process(_dt: float) -> void:
		queue_redraw()

	func _on(k: float, line: float) -> Vector2:
		## So far along it (0 to 1), on one of its lines.
		var t := Game.now() - born
		var way := to - from
		var side := way.normalized().orthogonal()
		var s := k * way.length()
		var bend := side * sin(t / 760.0) * minf(34.0, way.length() * 0.3)
		var mid := from + way * 0.5 + bend
		var tangent := (mid - from).lerp(to - mid, k).normalized()
		var open := APART * smoothstep(0.02, 0.5, k) * (0.55 + 0.45 * strong)
		var swings := sin(s * 0.062 - t / 125.0) * 6.0 * smoothstep(0.05, 0.4, k)
		return from.lerp(mid, k).lerp(mid.lerp(to, k), k) + tangent.orthogonal() * ((line - 2.0) * open + swings)

	func _draw() -> void:
		var long := (to - from).length()
		if long < 40.0:
			return
		var got := minf(1.0, (Game.now() - born) / 480.0)
		for l in 5:
			if l % 4 == 0 and strong < 0.55 or l % 2 and strong < 0.35:                      # it gets thinner with every lantern
				continue
			var pts := PackedVector2Array()
			var s: float = STARTS[l]
			var end: float = (long - ENDS[l]) * got
			while s < end:
				pts.append(_on(s / long, l).round() + Vector2(0.5, 0.5))
				s += 5.0
			if pts.size() < 2:
				continue
			draw_set_transform(Vector2(0, 1))
			draw_polyline(pts, LINE, 1.0)
			draw_set_transform(Vector2.ZERO)
			draw_polyline(pts, VOICE, 1.0)
			for i in 3:                                # and frays out
				var p := _on(minf(1.0, (end + 3.0 + i * 3.0) / long), l).round()
				draw_rect(Rect2(p, Vector2.ONE), VOICE)
		var on := (Game.now() - born) * RUNS
		for i in range(maxi(0, ceili((on - long * got + 26.0) / 30.0)), ceili(on / 30.0)):
			var s := on - i * 30.0
			if s > 34.0:
				_glyph(_on(s / long, float((i * 2 + i / 3) % 5)), GLYPHS[i % 2])

	func _glyph(at: Vector2, rows: Array) -> void:
		at = at.round() - Vector2(2, rows.size() - 2)
		for pass_ in 2:
			for y in rows.size():
				for x in rows[y].length():
					if rows[y][x] == "#":
						if pass_ == 0:
							draw_rect(Rect2(at + Vector2(x - 1, y - 1), Vector2(3, 3)), LINE)
						else:
							draw_rect(Rect2(at + Vector2(x, y), Vector2.ONE), BRIGHT)


class Boat extends Actor:
	## A fishing boat out of the grey, its lantern dark. It steers for her voice, and for the rock under it. A blow lights the lantern: then it sees
	## where it is, comes about, and sails home.
	const SAILS := [27.0, 32.0]                        # px a second, as it drifts,
	const HOME := 74.0                                 # and home
	const TURNS := 2.4                                 # radians a second

	var her: Siren
	var home := Vector2.ZERO
	var heading := 0.0
	var born := Game.now()
	var waits := 0                                     # ms until it is there
	var lit := -1
	var last := Vector2.INF

	func _ready() -> void:
		add_to_group("sung")
		add_to_group("boats")
		thing = true
		high = 12.0
		make_sprite(Game.tex(SHEET % "boat"), Vector2i(64, 60), Vector2i(32, 40), Vector2i(0, 0))
		add_box(Vector2(24, 10), 0)
		collision_mask = 0
		home = global_position
		heading = ((her.global_position - home) / GROUND).angle()
		visible = false

	func _mist(n: int, wide: float) -> void:
		Fogbound.Wisps.rise(get_parent(), global_position + Vector2(0, -10), n, wide)
		get_parent().get_child(-1).modulate = Color(0.76, 0.98, 0.94)

	func _physics_process(dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		if t - born < waits:
			return
		if not visible:
			visible = true
			add_to_group("foe")
			_mist(9, 20.0)
		var to := ((home if lit >= 0 else her.global_position) - global_position) / GROUND
		heading += clampf(angle_difference(heading, to.angle()), -TURNS * dt, TURNS * dt) * (1.6 if lit >= 0 else 1.0)
		var speed: float = SAILS[int(her.roused)] * her.strong() if lit < 0 else lerpf(20.0, HOME, clampf((t - lit) / 900.0, 0.0, 1.0))
		global_position += Vector2.from_angle(heading) * GROUND * speed * dt
		if last.distance_to(global_position) > 15.0:
			last = global_position
			her.tide.ripples(global_position - Vector2.from_angle(heading) * GROUND * 14.0, 9.0)
		sprite.frame = posmod(roundi(heading / (PI / 4.0)), 8) * sprite.hframes + (t / 332 % 2) + (2 if lit >= 0 else 0)
		if lit < 0 and to.length() < her.reef() - 6.0:
			her.wrecks(self)
			goes()
		elif lit >= 0 and (to.length() < 8.0 or t - lit > 3200):
			_mist(7, 18.0)
			Bedtime.Sparks.fly(get_parent(), global_position + Vector2(0, -20), 8, 10.0, 8.0)
			goes()

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if lit >= 0:
			return
		lit = Game.now()
		flash_until = lit + 50
		remove_from_group("foe")
		Game.shake(2, 110)
		Bedtime.Sparks.fly(get_parent(), global_position + Vector2(0, -24), 12, 7.0, 8.0)
		FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -26))
		her.lit_one()

	func goes() -> void:
		remove_from_group("foe")
		remove_from_group("boats")
		queue_free()


class Shade extends Node2D:
	## She herself under the water, long and dark.
	var way := 0.0
	var seen := false
	var picture := Sung.picture("shade", Vector2i(96, 72), Vector2i(48, 36))

	func _ready() -> void:
		z_index = -8
		add_child(picture)

	func _process(_dt: float) -> void:
		visible = seen
		picture.frame = posmod(roundi(way / (PI / 8.0)), 16) * picture.hframes + Game.now() / STEP % 6


class Fin extends Actor:
	## The white flag. It cuts the water over her. Who strikes it has her.
	const AHEAD := 16.0                                # px, from her middle

	var her: Siren
	var way := 0.0

	func _ready() -> void:
		add_to_group("sung")
		thing = true
		high = 16.0
		make_sprite(Game.tex(SHEET % "fin"), Vector2i(40, 44), Vector2i(20, 34), Vector2i(0, 0))
		box = NOBODY
		visible = false

	func shows(on: bool) -> void:
		visible = on
		if on and not is_in_group("foe"):
			add_to_group("foe")
		elif not on:
			remove_from_group("foe")

	func _process(_dt: float) -> void:
		update_hit_reactions()
		global_position = (her.global_position + Vector2.from_angle(way) * GROUND * AHEAD).round()
		sprite.frame = posmod(roundi(way / (PI / 4.0)), 8) * sprite.hframes + Game.now() / STEP % 4

	func take_hit(dmg: int, _from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if visible:
			flash_until = Game.now() + 50
			her.caught(dmg, tier)

	func goes() -> void:
		shows(false)


class Figure extends Node2D:
	## A note held so long that the water takes its shape: rings round her and ways between them, as sand does on a plate that sings. Where it is loud
	## the water leaps, and the next time it is loud where it was still. The last one is loud everywhere but at her rock.
	const LOUD := 0.15
	const STANDS := 166                                # ms: so long the water harms who is in it
	const REST := 330                                  # and so long it is until she goes on
	const HOLE := 47.0

	var her: Siren
	var beats: Array = []                              # of each: the length of its waves, where the first is, its ways round, how they are turned, its hole, its ms
	var i := 0                                         # which of them
	var at := 0
	var landed_at := -1
	var middle := Vector2.ZERO

	func _init() -> void:
		z_index = -2
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/figure.gdshader")
		material.set_shader_parameter("hole", 100000.0)    # (drawn once behind the closed screen, where it shows nothing)

	func over() -> bool:
		return i >= beats.size()

	func sings(what: Array) -> void:
		middle = her.global_position
		beats = what
		i = -1
		next()

	func ends() -> void:
		beats = []
		i = 0
		visible = false

	func next() -> void:
		i += 1
		at = Game.now()
		landed_at = -1
		if over():
			visible = false
			return
		var b: Array = beats[i]
		for v: Array in [["middle", middle], ["wave", b[0]], ["first", b[1]], ["ways", b[2]], ["turn", b[3]], ["hole", b[4]]]:
			material.set_shader_parameter(v[0], v[1])
		visible = true
		_process(0.0)

	static func value(b: Array, p: Vector2) -> float:
		## How loud it is so far from her (over 0: too loud).
		p /= GROUND
		if b[4]:
			return (p.length() - float(b[4])) / 180.0
		var v := cos(TAU * (p.length() - float(b[0 + 1])) / float(b[0]))
		return (v * cos(float(b[2]) * p.angle() + float(b[3])) if b[2] else v) - LOUD

	func loud(p: Vector2) -> bool:
		return not over() and value(beats[i], p.round() - middle) > 0.03

	func _process(_dt: float) -> void:
		if over() or i < 0:
			return
		var t := Game.now()
		var k := clampf(float(t - at) / int(beats[i][5]), 0.0, 1.0)
		material.set_shader_parameter("fill", ceilf(k * 4.0) / 4.0)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		visible = landed_at < 0 or t - landed_at < Boss.Marker.WHITE_MS

	func _physics_process(_dt: float) -> void:
		if i < 0 or over():
			return
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if landed_at < 0 and t - at >= int(beats[i][5]):
			landed_at = t
			Game.shake(3, 200)
			Jets.leap(get_parent(), beats[i], middle)
			her.tide.ripples(middle, 170.0)
		if landed_at >= 0 and t - landed_at < STANDS and hero and loud(hero.global_position):
			her.harms(hero, "hold", hero.global_position * 2.0 - middle if beats[i][4] else hero.global_position + Vector2(0, 4))
		if landed_at >= 0 and t - landed_at >= REST:
			next()

	func _draw() -> void:
		draw_rect(Stage.WIDE.grow_individual(0, -34, 0, 0), Color.WHITE)


class Jets extends Node2D:
	## The water leaps, all over the floor. (One of these for each row of it: who stands behind it is hidden, who stands before it isn't.)
	const APART := Vector2(17, 12)
	const CELL := Vector2(24, 40)
	const FOOT := Vector2(12, 32)

	var spots: Array = []                              # of each: x, how much it is off its row, how late it is
	var born := Game.now()
	var sheet: Texture2D

	static func leap(parent: Node, beat: Array, middle: Vector2) -> void:
		var y := 44.0
		while y < 304.0:
			var row := Jets.new()
			row.position = Vector2(0, y)
			var x := Stage.LEFT + 6.0
			while x < Stage.RIGHT - 4.0:
				var spot := Vector2(x + randf_range(-4, 4), y + randf_range(-3, 3)).round()
				if Figure.value(beat, spot - middle) > 0.05:
					row.spots.append([spot.x, spot.y - y, randi() % 60])
				x += APART.x
			if row.spots:
				parent.add_child(row)
			y += APART.y

	func _ready() -> void:
		sheet = Game.tex(SHEET % "jet")

	func _process(_dt: float) -> void:
		if Game.now() - born > 60 + 6 * STEP:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		for s: Array in spots:
			var f := (Game.now() - born - int(s[2]) + 40) / STEP
			if f >= 0 and f < 6:
				draw_texture_rect_region(sheet, Rect2(Vector2(s[0], s[1]) - FOOT, CELL), Rect2(f * CELL.x, 0, CELL.x, CELL.y))


class Answer extends Sprite2D:
	## Coralie sings back: bright, wobbly, and a little off-key.
	const TAKES := 640.0
	var from := Vector2.ZERO
	var her: Siren
	var waits := 0
	var kind := 0
	var born := Game.now()

	func _ready() -> void:
		var p := Sung.picture("note", Vector2i(26, 28), Vector2i(13, 15))
		texture = p.texture
		hframes = p.hframes
		vframes = p.vframes
		p.free()
		z_index = 45
		visible = false

	func _process(_dt: float) -> void:
		var ms := Game.now() - born - waits
		var k := ms / TAKES
		visible = k >= 0.0
		if k >= 1.0:
			Bedtime.Sparks.fly(get_parent(), position, 10, 8.0, 8.0)
			FX.impact(get_parent(), "flare-hit", position)
			queue_free()
			return
		if visible:
			var to := her.global_position + Vector2(0, -her.throat() * 0.7)
			position = (from.lerp(to, k) + Vector2(0, 13.0 * sin(k * 9.0 + kind) * (1.0 - k) - 22.0 * sin(PI * k))).round()
			frame = kind * hframes + 2 + ms / 83 % 2
