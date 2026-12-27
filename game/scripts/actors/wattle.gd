class_name Wattle
extends RefCounted
## What the fight with the Thornwall Sentinel is made of (thornwall_sentinel.gd; the pictures: art/src/handdrawn/thornwall/things.py). A cane that is bent stands under strain: it lies still only as
## long as something holds both its ends, and here what holds the far one is rotten.
## Cane: laid link by link from its hand to where it ends, so it can bend and nothing is ever turned. Foot: where one has taken root; one blow, and it flies back to whoever pulls at it. Hook: the
## end of one that wants to hold on. Bands: all the ground along the canes that it pulls at. Net: they go all over the ground, knot by knot, and it hauls them in. brier: thorns that shoot up. Wall: the living wall of Sylvanreach, with a gap in it since its gate went for a walk. Spot: where the wall is
## rotten. Guard: the elf on top of it. Bit: a splinter. Words: what is said.

const SHEET := "enemies/thornwall-%s.png"
const PICTURES := ["ground", "wall", "cane", "foot", "hook", "knot", "hole", "bit", "dust", "guard", "arrow", "petal", "bird", "word", "brier", "crack"]
const LETTERS := "ABCDEGHILMNORSTUVWY.,K"
const LONG := [5, 4, 4, 5, 4, 5, 5, 1, 4, 5, 5, 5, 4, 4, 5, 5, 5, 5, 5, 1, 2, 5]
enum { ITS, THE_WOODS }                                # who says it: the Sentinel, or the forest behind it
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const FIELD := Rect2(Stage.LEFT + 18, 112, Stage.BROAD - 36, 180)   # where a cane can take root
const LINK := 5.0                                      # px: so long is a link of a cane
const THICK := [0, 1, 2]                               # and so thick one is, from its hand to its end (0 the most)
const THIN := [2, 2, 2]


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	var sheet := Game.tex(SHEET % name)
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


static func dust(parent: Node, at: Vector2, z := 0, late := 0) -> void:
	var o := Late.new()
	o.visible = late == 0
	o.born += late
	dress(o, "dust", Vector2i(44, 30), Vector2i(22, 22))
	o.position = at.round()
	o.z_index = z
	o.step = 75
	parent.add_child(o)


static func brier(parent: Node, at: Vector2, late := 0) -> void:
	## Thorns: up out of the ground, and down again.
	if at.y > Stage.FOOT + 14:
		return
	var o := Late.new()
	o.visible = late == 0
	o.born += late
	dress(o, "brier", Vector2i(64, 60), Vector2i(32, 48))
	o.position = at.round()
	o.row = randi() % 3
	o.frame = o.row * o.hframes
	o.step = 64
	parent.add_child(o)


static func briers(parent: Node, at: Vector2, r: float, rows: Array, holds := Callable()) -> void:
	## In rings round there: how far out (of r), how many, and ms later.
	for q: Array in rows:
		var turn := randf()
		for i in int(q[1]):
			var p := at + Vector2.from_angle(TAU * (i + turn) / float(q[1])) * GROUND * r * float(q[0])
			if not holds.is_valid() or holds.call(p):
				brier(parent, p, int(q[2]) + randi() % 30)


static func crack(parent: Node, at: Vector2, big: bool) -> void:
	## Where the gate has come down.
	var o := Late.new()
	dress(o, "crack", Vector2i(208, 112), Vector2i(104, 56))
	o.position = at.round()
	o.row = int(big)
	o.frame = o.row * o.hframes
	o.step = 260
	o.z_index = -7
	o.z_as_relative = false
	parent.add_child(o)


static func say(parent: Node, at: Vector2, what: String, who := ITS, holds := 1100) -> void:
	for w in parent.get_tree().get_nodes_in_group("words"):
		w.queue_free()
	var w := Words.new()
	w.text = what
	w.who = who
	w.holds = holds
	w.z_index = 9
	var x := 0
	for ch in what:
		w.at.append(x)
		x += 4 if ch == " " else LONG[LETTERS.find(ch)] + 2
	w.position = Vector2(clampf(at.x - x / 2.0, Stage.LEFT + 6.0, Stage.RIGHT - 6.0 - x), maxf(16.0, at.y)).round()
	w.add_to_group("words")
	parent.add_child(w)


# ---- a cane

static func arch(a: Vector2, b: Vector2, up: float, upto := 1.0) -> PackedVector2Array:
	## From here to there, so many px higher in the middle than the straight way (less than none: it hangs), or only the first bit of that.
	var out := PackedVector2Array()
	var n := 6 + int(a.distance_to(b) / 9.0)
	for i in n + 1:
		var k := i / float(n) * upto
		out.append(a.lerp(b, k) - Vector2(0, 4.0 * up * k * (1.0 - k)))
	return out


static func whips(a: Vector2, b: Vector2, k: float) -> PackedVector2Array:
	## One that was cut, on its way back to the hand (k: 0 cut, 1 there), in waves.
	var out := PackedVector2Array()
	var end := b.lerp(a, k * k)
	var side := (b - a).normalized().orthogonal()
	var n := 8 + int(a.distance_to(end) / 6.0)
	for i in n + 1:
		var u := i / float(n)
		out.append(a.lerp(end, u) + side * sin(u * 7.0 + k * 9.0) * 11.0 * u * sin(PI * minf(1.0, k + 0.25)))
	return out


static func lays(ci: CanvasItem, path: PackedVector2Array, sizes: Array = THICK, red := false) -> void:
	## A cane along this way: first the line round it, all along, then its thorns, then itself, so that no link has a line round it.
	var at := PackedVector2Array([path[0]])
	var left := LINK
	for i in range(1, path.size()):
		var a := path[i - 1]
		var d := a.distance_to(path[i])
		while d >= left:
			a = a.move_toward(path[i], left)
			d -= left
			left = LINK
			at.append(a)
		left -= d
	var n := at.size()
	if n < 2:
		return
	var sheet := Game.tex(SHEET % "cane")
	var turns := PackedInt32Array()
	for i in n:
		turns.append(roundi((at[mini(n - 1, i + 1)] - at[maxi(0, i - 1)]).angle() / (PI / 12.0)))
	for pass_ in 3:
		for i in n:
			var col := posmod(turns[i], 12)
			var row := int(sizes[mini(2, 3 * i / n)])
			if pass_ == 1:
				if i % 3 != 1 or i < 2 or i > n - 3:
					continue
				var way := posmod(turns[i] + (4 if i / 3 % 2 else -4), 24)
				col = way % 12
				row = 9 + way / 12
			elif pass_ == 2:
				row += 6 if red else 3
			ci.draw_texture_rect_region(sheet, Rect2(at[i].round() - Vector2(7, 7), Vector2(15, 15)), Rect2(col * 15, row * 15, 15, 15))


class Cane extends Node2D:
	## One of them, and under it its shadow. Its ways are the world's.
	var path := PackedVector2Array()
	var under := PackedVector2Array()                  # where its shadow lies
	var sizes := THICK
	var red := false
	var below := Node2D.new()

	func _init() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		below.material = m
		below.z_as_relative = false
		below.z_index = -8
		below.draw.connect(func() -> void:
			if under.size() > 1:
				below.draw_set_transform(-global_position)
				below.draw_polyline(under, Actor.SHADOW_SHADE, 4.0))
		add_child(below)

	func lies(path_: PackedVector2Array, under_ := PackedVector2Array()) -> void:
		path = path_
		under = under_
		queue_redraw()
		below.queue_redraw()

	func _draw() -> void:
		if path.size() > 1:
			draw_set_transform(-global_position)
			Wattle.lays(self, path, sizes, red)


class Bands extends Node2D:
	## One red area out of several strips on the ground, so far to either side of each: all that is pulled at. It goes red from its root on (bands.gdshader).
	var ways: Array[Vector4] = []                      # from where to where
	var broad := 34.0                                  # px over the ground
	var root := Vector2.ZERO
	var most := 1.0
	var progress := 0.0
	var landed_at := 0                                 # (drawn once behind the closed screen: a shader first used in the fight halts it)

	func _init() -> void:
		z_index = -1
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/bands.gdshader")

	func lies(ways_: Array[Vector4], broad_: float, root_: Vector2) -> void:
		ways = ways_
		broad = broad_
		root = root_.round()
		most = 1.0
		for w in ways:
			most = maxf(most, Wattle.far(root, Vector2(w.z, w.w)) + broad)
		landed_at = -1
		visible = not ways.is_empty()

	func land() -> void:
		landed_at = Game.now()
		progress = 1.0
		Boss.Marker.slimmest = minf(Boss.Marker.slimmest, broad)

	func holds(p: Vector2) -> bool:
		## What it shows is what is hit.
		var q := p / GROUND
		return ways.any(func(w: Vector4) -> bool: return Geometry2D.get_closest_point_to_segment(q, Vector2(w.x, w.y) / GROUND, Vector2(w.z, w.w) / GROUND).distance_to(q) <= broad)

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS:
			visible = false
		if not visible:
			return
		var all := PackedVector4Array(ways)
		all.resize(16)
		material.set_shader_parameter("ways", all)
		material.set_shader_parameter("n", mini(16, ways.size()))
		material.set_shader_parameter("broad", broad)
		material.set_shader_parameter("root", root)
		material.set_shader_parameter("most", most)
		material.set_shader_parameter("fill", ceilf(progress * 4.0) / 4.0)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		var box := Rect2(root, Vector2.ZERO)
		for w in ways:
			box = box.expand(Vector2(w.x, w.y)).expand(Vector2(w.z, w.w))
		draw_rect(box.grow(ceilf(broad) + 1.0), Color.WHITE)


# ---- where one has taken root

class Foot extends Actor:
	## ROOT: its hand has knocked it in there. OVER and UNDER: one that sews, up out of the ground and down into it again, from the last place to this.
	const CELL := Vector2i(44, 40)
	const STANDS := Vector2i(22, 30)
	const NECK := Vector2(0, -11)                      # there the cane goes into it
	const BACK := 250                                  # ms: so long a cut one is on its way back
	const UP := 34.0                                   # px over the ground, to either side: as broad as that the earth comes up with it
	const RING := 36.0                                 # px over the ground: so near a stitch one is hit as it comes,
	const COMES_MS := 520                              # and so long one sees it
	enum { ROOT, OVER, UNDER }
	enum { COMES, HOLDS, PULLED, CUT }
	var it: Thornwall
	var kind := ROOT
	var side := 0                                      # which hand holds it
	var before: Foot                                   # the last place of the seam (none: its hands)
	var way := COMES
	var since := Game.now()
	var comes := COMES_MS
	var strain := 0.0
	var told := false
	var cane := Cane.new()
	var ridge := Node2D.new()
	var marker := Boss.Marker.new()

	static func grows(it_: Thornwall, at: Vector2, kind_ := ROOT, before_: Foot = null, side_ := 0) -> Foot:
		var f := Foot.new()
		f.it = it_
		f.kind = kind_
		f.before = before_
		f.side = side_
		f.position = at.round()
		if kind_ == ROOT:                              # (it is in there already)
			f.way = HOLDS
		it_.get_parent().add_child(f)
		return f

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "foot"), CELL, STANDS, Vector2i.ZERO)
		sprite.visible = false
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 8.0
		add_to_group("roots")
		add_child(cane)
		if kind != ROOT:
			cane.sizes = [1, 1, 1]
		ridge.z_as_relative = false
		ridge.z_index = -7
		ridge.draw.connect(_draws_ridge)
		add_child(ridge)
		marker.z_index = -1
		marker.tone = Boss.Marker.RED
		marker.mark(position, RING)
		marker.lean = GROUND.y
		marker.visible = kind != ROOT
		get_parent().add_child(marker)
		tree_exiting.connect(marker.queue_free)
		if kind == ROOT:
			add_to_group("foe")

	func start() -> Vector2:
		return it.hand(side) if kind == ROOT or not is_instance_valid(before) else before.position + NECK

	func from() -> Vector2:
		return it.global_position if kind == ROOT or not is_instance_valid(before) else before.position

	func high_() -> float:
		## So high the cane goes over the ground.
		return clampf(start().distance_to(position + NECK) * 0.3, 4.0, 44.0) if kind == ROOT else 24.0

	func rooted() -> bool:
		return way == HOLDS

	func pulled() -> void:
		## Up it comes, all along: to the left of it, and to the right.
		if way != HOLDS:
			return
		way = PULLED
		since = Game.now()
		remove_from_group("foe")
		Wattle.dust(get_parent(), position)
		Bit.burst(get_parent(), position, 5, 2)
		var a := from()
		var along := position - a
		var out := (along / GROUND).normalized().orthogonal() * GROUND * UP * 0.55
		var n := clampi(roundi((along / GROUND).length() / 22.0), 1, 9)
		for i in n:
			var u := (i + 0.5) / n
			var p := a + along * u + out * (1.0 if i % 2 else -1.0)
			Wattle.brier(get_parent(), p, int((1.0 - u) * 110.0))
			if i % 2:
				Wattle.dust(get_parent(), p, 0, i * 20)
			else:
				Bit.burst(get_parent(), p, 2, 2)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if way == HOLDS:
			cut()
			it.cut_one(self)

	func cut() -> void:
		way = CUT
		since = Game.now()
		marker.visible = false
		if is_in_group("foe"):
			remove_from_group("foe")
		Bit.burst(get_parent(), position + Vector2(0, -6), 6, 1)

	func goes() -> void:
		## Its hand has let it go.
		if way in [COMES, HOLDS]:
			way = CUT
			since = Game.now()
			told = true
			marker.visible = false
			if is_in_group("foe"):
				remove_from_group("foe")

	func _physics_process(_dt: float) -> void:
		if it.frozen():                                # (it is in the hands of somebody who has stopped)
			since += roundi(1000.0 / Engine.physics_ticks_per_second)
			return
		var ms := Game.now() - since
		match way:
			COMES:
				marker.progress = clampf(ms / float(comes), 0.0, 1.0)
				if ms >= comes:
					way = HOLDS
					since = Game.now()
					marker.land()
					var hero := Lesson.hero_of(self)
					if hero and marker.holds(hero.global_position):
						it.harms(hero, "stitch", position)
					for i in 6:
						Wattle.brier(get_parent(), position + Vector2.from_angle(TAU * (i + randf() / 2.0) / 6.0) * GROUND * 24.0, 15 * i)
					Wattle.dust(get_parent(), position, -1)
					Bit.burst(get_parent(), position, 5, 2)
					Game.shake(2, 120)
					add_to_group("foe")
			CUT:
				if ms >= BACK and not told:
					told = true
					it.snaps(start())
				if ms >= 3 * STEP + 40 and told:
					queue_free()
			PULLED:
				if ms >= 260:
					queue_free()

	func _process(_dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		sprite.visible = way != COMES
		sprite.position = Vector2.ZERO
		match way:
			HOLDS:
				sprite.frame = mini(1, ms / STEP) if ms < 2 * STEP else 4 + t / STEP % 2 if strain > 0.0 else 2 + t / 420 % 2
			PULLED:
				sprite.frame = 5
				sprite.position = ((it.global_position - position) * 0.8 * pow(ms / 260.0, 2.0)).round()
			CUT:
				sprite.frame = mini(8, 6 + ms / STEP)
		cane.red = way == HOLDS and strain > 0.0 and t / 90 % 2 == 0
		cane.lies(_way(ms), _under(ms))
		ridge.queue_redraw()

	func _way(ms: int) -> PackedVector2Array:
		var a := start()
		var b := position + NECK
		if kind == UNDER:
			return PackedVector2Array()
		match way:
			COMES:
				var k := clampf(ms / float(comes), 0.0, 1.0)
				return Wattle.arch(a, b, high_() * 1.15, 1.0 - pow(1.0 - k, 1.6))
			PULLED:
				return Wattle.arch(a, b + sprite.position, 0.0)
			CUT:
				return Wattle.whips(a, b, minf(1.0, ms / float(BACK))) if ms < BACK else PackedVector2Array()
		var swings := 1.0 + 0.22 * exp(-ms / 160.0) * cos(ms / 48.0)          # (it swings as it stands still)
		return Wattle.arch(a, b, high_() * swings * (1.0 - 0.94 * minf(1.0, strain * 1.6)))

	func _under(ms: int) -> PackedVector2Array:
		if kind == UNDER or way == CUT:
			return PackedVector2Array()
		var a := from()
		return PackedVector2Array([a, a.lerp(position, clampf(ms / float(comes), 0.0, 1.0) if way == COMES else 1.0) + sprite.position])

	func _draws_ridge() -> void:
		## Where it goes along under the ground, that breaks open.
		if kind != UNDER or way == CUT:
			return
		var a := it.global_position + Vector2(0, 6) if not is_instance_valid(before) else before.position
		var to := position - a
		var n := int(to.length() / 9.0)
		var upto := n if way != COMES else int(n * clampf((Game.now() - since) / float(comes), 0.0, 1.0))
		for i in range(1, upto + 1):
			var p := (a - position + to * (i / float(maxi(1, n)))).round() + Vector2((i * 5) % 3 - 1, (i * 7) % 3 - 1)
			ridge.draw_texture_rect_region(Game.tex(SHEET % "hole"), Rect2(p - Vector2(10, 6), Vector2(20, 12)), Rect2((i % 2) * 20, 0, 20, 12))


# ---- a hooked one

class Hook extends Actor:
	## Its thorns point back. Whoever pulls away from it is held; whoever goes back a little is free.
	const CELL := Vector2i(65, 65)
	const MIDDLE := Vector2i(32, 32)
	const OVER_GROUND := 15.0                          # px: so high it flies
	const FAST := 520.0                                # px a second, over the ground
	const LANE := 26.0                                 # half as wide as its way
	const REELS := 55.0                                # px a second: so fast it takes him in,
	const WAITS := 590                                 # and after so many ms ever faster,
	const SLACK := 16.0                                # px: and so much nearer than it holds him he is free
	const PRICKS := 450                                # ms: so often it hurts to pull away
	enum { FLIES, HAS_HIM, STUCK, CUT, BACK }
	var it: Thornwall
	var way := FLIES
	var since := Game.now()
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var line := 0.0                                    # px over the ground: it lets him go so far and no farther
	var pricked := 0
	var sags := 0.0
	var cane := Cane.new()

	static func flies(it_: Thornwall, from_: Vector2, to_: Vector2) -> Hook:
		var h := Hook.new()
		h.it = it_
		h.from = from_
		h.to = to_
		h.position = from_
		it_.get_parent().add_child(h)
		return h

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "hook"), CELL, MIDDLE, Vector2i.ZERO)
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 6.0
		add_child(cane)
		add_to_group("hooks")
		cane.show_behind_parent = true

	func has_him() -> bool:
		return way == HAS_HIM

	func _turns(k: Vector2) -> void:
		sprite.frame = posmod(roundi(k.angle() / (PI / 8.0)), 16)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if way == STUCK:
			_is(CUT)
			remove_from_group("foe")
			Bit.burst(get_parent(), position + Vector2(0, -6), 6, 0)
			it.cut_one(self)

	func _is(next: int) -> void:
		way = next
		since = Game.now()

	func goes() -> void:
		if way != CUT and way != BACK:
			_is(BACK)
			if is_in_group("foe"):
				remove_from_group("foe")

	func tears() -> void:
		## Out of the ground, and back along the way that it came.
		if way != STUCK:
			return
		goes()
		var over := (position - from) / GROUND
		var out := over.normalized().orthogonal() * GROUND * 12.0
		var n := maxi(2, roundi(over.length() / 20.0))
		for i in range(1, n + 1):
			var late := int((1.0 - i / float(n)) * 170.0)
			var p := from.lerp(position, i / float(n))
			Wattle.brier(get_parent(), p + out * (1.0 if i % 2 else -1.0), late)
			if i % 2:
				Wattle.dust(get_parent(), p, 0, late)
		Bit.burst(get_parent(), position, 6, 2)

	func _physics_process(dt: float) -> void:
		var hero := Lesson.hero_of(self)
		if it.frozen() or hero == null:
			since += roundi(1000.0 * dt)
			return
		var ms := Game.now() - since
		match way:
			FLIES:
				var long := Wattle.far(from, to)
				var gone := minf(long, ms * FAST / 1000.0)
				position = from.lerp(to, gone / maxf(1.0, long))
				if it.state == "flings" and Wattle.far(hero.global_position, position) < LANE and not hero.dead and it.harms(hero, "hook", from):
					_is(HAS_HIM)
					line = Wattle.far(hero.global_position, it.global_position)
					hero.kb_px = 0
					pricked = Game.now()
					it.has_him()
				elif gone >= long:
					_is(STUCK)
					add_to_group("foe")
					Wattle.dust(get_parent(), position)
					Bit.burst(get_parent(), position, 4, 2)
					Game.shake(2, 120)
			HAS_HIM:
				_holds(hero, dt)
			CUT, BACK:
				if ms >= 250:
					if way == CUT:
						it.snaps(it.hand())
					queue_free()

	func _holds(hero: Hero, dt: float) -> void:
		var at := hero.global_position
		var d := Wattle.far(at, it.global_position)
		line -= REELS * clampf(1.0 + (Game.now() - since - WAITS) / 300.0, 1.0, 3.0) * dt
		position = at
		sags = maxf(0.0, line - d)
		if hero.dead:
			goes()
			return
		if sags > SLACK or d < it.box.x and sags > 4.0:                 # he has gone back to it, a little: nothing holds him now, and nothing holds it
			goes()
			it.lets_go()
			return
		if d > line:
			var way_ := ((it.global_position - at) / GROUND).normalized() * GROUND * (d - line)
			hero.move_and_collide(way_)
			if hero.velocity.dot(way_) < -1.0 and Game.now() - pricked >= PRICKS and it.harms(hero, "thorn", at + way_.normalized() * -6.0):
				pricked = Game.now()                   # they go in deeper
		if line <= it.CATCHES:
			goes()
			it.throws_him(hero)

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		var a := it.hand()
		var up := Vector2(0, -OVER_GROUND)
		match way:
			FLIES:
				sprite.position = up
				_turns((to - from))
				cane.lies(Wattle.arch(a, position + up, 5.0 * sin(ms / 30.0)), PackedVector2Array([it.global_position, position]))
			HAS_HIM:
				sprite.position = Vector2(0, -16)
				z_index = 1
				_turns(position - it.global_position)
				cane.red = sags <= 0.5 and Game.now() / 90 % 2 == 0
				cane.lies(Wattle.arch(a, position + sprite.position, -minf(16.0, sags * 0.9)), PackedVector2Array([it.global_position, position]))
			STUCK:
				sprite.position = Vector2(roundf(sin(ms / 28.0)), -4)
				z_index = 0
				cane.red = Game.now() / 90 % 2 == 0
				cane.lies(Wattle.arch(a, position + sprite.position, 0.0), PackedVector2Array([it.global_position, position]))
			CUT, BACK:
				z_index = 0
				var k := minf(1.0, ms / 250.0)
				cane.red = false
				cane.lies(Wattle.whips(a, position, k))
				sprite.position = ((a - position) * k * k).round()


# ---- all over the ground

class Net extends Node2D:
	## Where a knot is cut there is a hole in it, so wide; and with so many cut it tears. It is hauled in, and all that is in it goes along, the holes too.
	const HOLE := 34.0                                 # px over the ground
	const ROWS := [150, 184, 218, 252, 286, 320, 354]  # (it is longer than the road)
	const HAUL := 34.0                                 # px: so much of it comes in each time,
	const SLIDES := 200.0                              # ms: in this time
	const FROM := 104.0                                # its upper edge
	var it: Thornwall
	var knots: Array[Knot] = []
	var ways: Array[Vector2i] = []
	var held: Array[Vector2i] = []                     # the three that it has in its hand
	var holes: Array[Vector3] = []                     # (where they were when it was tied)
	var off := 0.0                                     # so much of it has come in
	var slid := 0.0
	var cut_at := 0
	var born := Game.now()
	var fill := 0.0
	var gone := -1                                     # since then it is on its way back
	var torn := false
	var red := Mesh_.new()

	static func grows(it_: Thornwall) -> Net:
		var n := Net.new()
		n.it = it_
		n.z_index = -1
		n.add_to_group("nets")
		n.red.net = n
		it_.get_parent().add_child(n)
		it_.get_parent().add_child(n.red)
		n.tree_exiting.connect(func() -> void:
			n.red.queue_free()
			for k in n.knots:
				k.queue_free())
		return n

	func _ready() -> void:
		for j in ROWS.size():
			for i in 14 - j % 2:
				var k := Knot.new()
				k.net = self
				k.y0 = ROWS[j]
				k.position = Vector2(Stage.LEFT + 20 + 45 * i + 22 * (j % 2), ROWS[j])
				k.late = roundi(Wattle.far(Vector2(k.position.x, minf(k.y0, 290.0)), it.global_position) * 1.2)
				get_parent().add_child(k)
				knots.append(k)
		for a in knots.size():
			for b in range(a + 1, knots.size()):
				if knots[a].position.distance_to(knots[b].position) < 50.0:
					ways.append(Vector2i(a, b))
		_held()

	func _held() -> void:
		## The three nearest go to its hand.
		var row: float = ROWS[roundi(slid / HAUL)]
		var near := range(knots.size()).filter(func(i: int) -> bool: return knots[i].y0 == row)
		near.sort_custom(func(a: int, b: int) -> bool: return absf(knots[a].position.x - it.global_position.x) < absf(knots[b].position.x - it.global_position.x))
		held.assign(near.slice(0, 3).map(func(i: int) -> Vector2i: return Vector2i(-1, i)))

	func slides() -> void:
		slid += HAUL
		fill = 0.0
		_held()

	func _physics_process(dt: float) -> void:
		if not it.frozen():
			off = minf(slid, off + HAUL * dt * 1000.0 / SLIDES)

	func holds(p: Vector2) -> bool:
		if p.y < FROM:
			return false
		for h in holes:
			if Wattle.far(p, Vector2(h.x, h.y - off)) <= h.z:
				return false
		return true

	func cut(k: Knot) -> void:
		cut_at = Game.now()
		holes.append(Vector3(k.position.x, k.y0, HOLE))
		it.cut_one(k)

	func goes(torn_ := false) -> void:
		if gone >= 0:
			return
		gone = Game.now()
		torn = torn_
		red.visible = false
		for k in knots:
			k.goes()

	func _process(_dt: float) -> void:
		if gone >= 0 and Game.now() - gone > 3 * STEP:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		var hand := it.hand()
		var u := 0.0 if gone < 0 else pow((t - gone) / 240.0, 2.0)
		if u >= 1.0:
			return
		for w in ways + held:
			var b := knots[w.y]
			var a: Knot = knots[w.x] if w.x >= 0 else null
			if b.is_cut or a and a.is_cut or gone < 0 and (b.gone or a and a.gone) or b.position.y > Stage.FOOT + 24 and (a == null or a.position.y > Stage.FOOT):
				continue
			var from := a.position + Vector2(0, -4) if a else hand
			var to := b.position + Vector2(0, -4)
			var k := clampf((t - born - b.late + 170) / 170.0, 0.0, 1.0)
			if k <= 0.0:
				continue
			if gone >= 0:
				from = from.lerp(hand, u)
				to = to.lerp(hand, u)
			var tight := fill > 0.0 and gone < 0
			Wattle.lays(self, Wattle.arch(from, to, (4.0 if a else 12.0) * (1.0 - fill), k), THIN if a else [1, 1, 2], tight and t / 90 % 2 == 0)


class Mesh_ extends Node2D:
	## What the net takes along when it is pulled: all of it but its holes (net.gdshader).
	var net: Net

	func _init() -> void:
		z_index = -2
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/net.gdshader")

	func _process(_dt: float) -> void:
		var all: Array[Vector3] = net.holes.duplicate()
		for i in all.size():
			all[i].y -= net.off
		var n := all.size()
		all.resize(12)
		material.set_shader_parameter("holes", all)
		material.set_shader_parameter("n", mini(12, n))
		material.set_shader_parameter("fill", ceilf(net.fill * 4.0) / 4.0)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Stage.LEFT, Net.FROM, Stage.BROAD, Stage.FOOT - Net.FROM), Color.WHITE)


class Knot extends Actor:
	const CELL := Vector2i(32, 26)
	const STANDS := Vector2i(16, 16)
	var net: Net
	var y0 := 0.0                                      # where it was tied; the net is hauled in, and it goes along
	var late := 0
	var since := Game.now()
	var is_cut := false
	var gone := false

	func _ready() -> void:
		make_sprite(Game.tex(SHEET % "knot"), CELL, STANDS, Vector2i.ZERO)
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 5.0
		sprite.visible = false

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not is_cut and not gone and net.cut_at != Game.now():        # (with one blow one of them)
			is_cut = true
			since = Game.now()
			remove_from_group("foe")
			Bit.burst(get_parent(), position + Vector2(0, -4), 5, 1)
			net.cut(self)

	func goes() -> void:
		if gone:
			return
		gone = true
		if is_in_group("foe"):
			remove_from_group("foe")
		if not is_cut:
			since = Game.now()

	func _physics_process(_dt: float) -> void:
		position.y = roundf(y0 - net.off)
		if position.y < Net.FROM + 16.0:               # (up there it is in its hands already)
			goes()

	func _process(_dt: float) -> void:
		var t := Game.now()
		if is_cut or gone:
			var f := 4 + (t - since) / STEP
			sprite.frame = mini(6, f)
			sprite.visible = f <= 6 and (is_cut or sprite.visible)
			return
		if t - since < late:
			return
		if not sprite.visible:
			sprite.visible = true
			if position.y < Stage.FOOT:
				Bit.burst(get_parent(), position, 2, 2)
		if position.y < Stage.FOOT - 6 and not is_in_group("foe"):
			add_to_group("foe")
		sprite.frame = 2 + t / STEP % 2 if net.fill > 0.0 else t / 380 % 2


# ---- the wall

class Wall extends Node2D:
	## Trees, plaited into each other, taller than a castle, and as long as one can see. Its position is its foot, in the middle of the way.
	const TALL := 92
	const FOOT := 84                                   # the row of it that stands on the ground
	const HOME := 88.0
	const NEAR := 9.0                                  # px: so near it Lio can stand
	const SECTIONS := [Vector2i(-168, -126), Vector2i(-126, -84), Vector2i(-84, -42), Vector2i(-42, 0), Vector2i(0, 42), Vector2i(42, 84),
		Vector2i(156, 198), Vector2i(198, 240), Vector2i(240, 282), Vector2i(282, 324), Vector2i(324, 366), Vector2i(366, 408)]
	const ENDS := Vector2i(-280, 520)                  # so far its picture goes
	const WALK := 200.0                                # px: it is rotten no farther from him than that
	const THROUGH := 13.0                              # px to either side of its middle: so wide it is open
	enum { WHOLE, ROTTEN, HOLED, TORN, OPENED, GAP, FLOWERS, FALLS }
	var it: Thornwall
	var whole := true                                  # its gate is still in it
	var sections := [GAP, GAP, GAP, GAP, GAP, GAP, GAP, GAP, GAP, GAP, GAP, GAP]
	var rotten := -1
	var spot := Spot.new()
	var from := HOME
	var to := HOME
	var slides_at := 0
	var slides_ms := 1
	var walks := false                                 # whoever is in its way is hurt
	var grown := -10000                                # since then it grows again
	var flowers_at := -1
	var shakes := 0

	func _init() -> void:
		position = Vector2(0, HOME)
		spot.wall = self

	func _ready() -> void:
		get_parent().add_child.call_deferred(spot)

	static func middle(i: int) -> float:
		return (SECTIONS[i].x + SECTIONS[i].y) / 2.0

	static func somewhere(x: float) -> int:
		## A section that he can walk to from there while the wall comes on.
		var near := range(SECTIONS.size()).filter(func(i: int) -> bool: return absf(middle(i) - x) <= WALK)
		return near.pick_random()

	func opened(x: float) -> bool:
		return rotten >= 0 and sections[rotten] == OPENED and absf(x - middle(rotten)) <= THROUGH

	func steps(by: float, ms: int) -> void:
		from = position.y
		to = maxf(HOME, position.y + by)
		slides_at = Game.now()
		slides_ms = ms

	func rots(i: int) -> void:
		if rotten >= 0:
			sections[rotten] = GAP
		rotten = i
		if i >= 0:
			sections[i] = ROTTEN
			spot.add_to_group("foe")
		elif spot.is_in_group("foe"):
			spot.remove_from_group("foe")

	func sliding() -> bool:
		return Game.now() - slides_at < slides_ms

	func struck(at: Vector2) -> void:
		if rotten < 0 or sections[rotten] >= OPENED:
			return
		sections[rotten] += 1
		shakes = Game.now()
		Game.shake(2, 120)
		Bit.burst(get_parent(), Vector2(clampf(at.x, middle(rotten) - 12, middle(rotten) + 12), position.y - 12), 8, 1)
		if sections[rotten] == OPENED:
			spot.remove_from_group("foe")
			Game.shake(3, 220)

	func falls() -> void:
		## To pieces, where it stands; and at home it grows again, from below.
		Heap.lies(get_parent(), position.y)
		walks = false
		rots(-1)
		position.y = HOME
		from = HOME
		to = HOME
		grown = Game.now()

	func _physics_process(_dt: float) -> void:
		var k := clampf((Game.now() - slides_at) / float(slides_ms), 0.0, 1.0)
		position.y = roundf(lerpf(from, to, 1.0 - pow(1.0 - k, 2.0)))
		if it.state in ["gate", "presses", "withdraws"]:
			it.global_position = Vector2(it.GAP, position.y + 4)       # (its gate is in it)
		var hero := Lesson.hero_of(self)
		if hero == null or it.ending and it.dead:
			return
		var by := position.y + NEAR - hero.global_position.y
		if by <= 0.0:
			return
		if opened(hero.global_position.x):
			if by > NEAR + 2.0 and walks:
				it.through(hero)
			return
		hero.global_position.y += by
		if walks and sliding() and to > from:              # (standing at it does nothing)
			it.harms(hero, "step", hero.global_position + Vector2(0, -12))

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var sheet := Game.tex(SHEET % "wall")
		var t := Game.now()
		var jolt := Vector2((t / 40 % 3 - 1) if t - shakes < 160 else 0, 0)
		if whole:
			_piece(sheet, WHOLE, ENDS.x, ENDS.y, jolt)
			return
		var growing := FALLS + 3 - (t - grown) / 130
		if growing >= FALLS:                           # (its fall, backwards)
			_piece(sheet, growing, ENDS.x, ENDS.y)
			return
		if flowers_at < 0:
			var gate := it.state in ["stands", "gate", "presses", "withdraws", "home"] or it.dead
			if not gate:                               # nobody gets through there, either: what is left of it has closed over the way
				Wattle.lays(self, Wattle.arch(Vector2(80, -26), Vector2(160, -7), -5.0), [1, 2, 1])
				Wattle.lays(self, Wattle.arch(Vector2(160, -29), Vector2(80, -6), -5.0), [1, 2, 1])
		_piece(sheet, GAP, ENDS.x, SECTIONS[0].x)
		_piece(sheet, GAP, 84, 156)
		_piece(sheet, GAP, SECTIONS[-1].y, ENDS.y)
		for i in SECTIONS.size():
			_piece(sheet, sections[i], SECTIONS[i].x, SECTIONS[i].y, jolt if i == rotten else Vector2.ZERO)
		if flowers_at >= 0:                            # and from its gate on it comes out in flower
			var far_ := (t - flowers_at) * 0.24
			for x in range(ENDS.x, ENDS.y, 3):
				if absf(x - 118.5) + posmod(x * 7, 23) < far_:
					_piece(sheet, FLOWERS, x, x + 3)

	func _piece(sheet: Texture2D, row: int, x0: int, x1: int, off := Vector2.ZERO) -> void:
		draw_texture_rect_region(sheet, Rect2(Vector2(x0, -FOOT) + off, Vector2(x1 - x0, TALL)), Rect2(x0 - ENDS.x, row * TALL, x1 - x0, TALL))


class Heap extends Node2D:
	## A wall that falls to pieces.
	var born := Game.now()

	static func lies(parent: Node, y: float) -> void:
		var h := Heap.new()
		h.position = Vector2(0, y)
		parent.add_child(h)
		for i in 24:
			Wattle.dust(parent, Vector2(Stage.LEFT + 14 + i * 26.5, y + 3 + (i * 5) % 7))
			Bit.burst(parent, Vector2(Stage.LEFT + 14 + i * 26.5, y - 24), 3, i % 3)

	func _process(_dt: float) -> void:
		if Game.now() - born > 4 * 125 + 500:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var f := mini(3, (Game.now() - born) / 125)
		if f == 3 and Game.now() / 70 % 2:
			return
		draw_texture_rect_region(Game.tex(SHEET % "wall"), Rect2(Wall.ENDS.x, -Wall.FOOT, 800, Wall.TALL), Rect2(0, (Wall.FALLS + f) * Wall.TALL, 800, Wall.TALL))


class Spot extends Actor:
	## Where the wall is rotten. It is struck anywhere along its foot.
	var wall: Wall

	func _ready() -> void:
		collision_layer = 0
		collision_mask = 0
		first = true
		high = 20.0

	func _physics_process(_dt: float) -> void:
		global_position = Vector2(Wall.middle(maxi(0, wall.rotten)), wall.position.y)

	func nearest(from: Vector2) -> Vector2:
		var x := global_position.x
		return Vector2(clampf(from.x, x - 16.0, x + 16.0), global_position.y)

	func take_hit(_dmg: int, from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		wall.struck(from)


class Guard extends Sprite2D:
	## He has stood on it for seventy years, and looked out. What is under his feet he sees only now.
	const CELL := Vector2i(36, 44)
	const STANDS_AT := Vector2i(18, 38)
	const UP := 50.0                                   # px: so high up
	enum { STANDS, HOLDS, DRAWS, LOOSED, BOWS, LEAPS }
	var it: Thornwall
	var wall: Wall
	var does := STANDS
	var since := Game.now()
	var mark := Vector2.ZERO                           # what he shoots at
	var leapt := Vector2.ZERO
	var x := 212.0

	func _ready() -> void:
		Wattle.dress(self, "guard", CELL, STANDS_AT)

	func now(what: int) -> void:
		if does != what:
			does = what
			since = Game.now()

	func shoots(at: Vector2) -> void:
		mark = at
		now(DRAWS)

	func leaps() -> void:
		## Down to where it stood, and it is there again.
		leapt = Vector2(x, wall.position.y - UP)
		now(LEAPS)

	func _process(_dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		position = Vector2(x, wall.position.y - UP)
		match does:
			STANDS:
				frame = t / 900 % 2
			HOLDS:
				frame = 2 + t / 120 % 2
			DRAWS:
				frame = 4 if ms < 160 else 5
				if ms >= 460:
					Arrow.flies(get_parent(), position + Vector2(-12, -14), mark, wall)
					now(LOOSED)
			LOOSED:
				frame = 6
				if ms >= 400:
					now(HOLDS)
			BOWS:
				frame = 7 if ms < 260 else 8
			LEAPS:
				var k := minf(1.0, ms / 460.0)
				frame = 9
				position = leapt.lerp(position, k) - Vector2(0, 110.0 * k * (1.0 - k))
				if k >= 1.0:
					now(STANDS)
		position = position.round()


class Arrow extends Node2D:
	## Silver. It sticks where the wall is rotten, and goes along with it.
	const FLIES := 260
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var wall: Wall
	var born := Game.now()
	var up := 0.0

	static func flies(parent: Node, from_: Vector2, to_: Vector2, wall_: Wall) -> void:
		var a := Arrow.new()
		a.from = from_
		a.to = to_
		a.wall = wall_
		a.up = to_.y - wall_.position.y
		a.z_index = 1
		a.add_to_group("arrows")
		parent.add_child(a)

	func _process(_dt: float) -> void:
		if wall.rotten < 0 or wall.sections[wall.rotten] >= Wall.OPENED:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := (Game.now() - born) / float(FLIES)
		to.y = wall.position.y + up
		if k < 1.0:
			var p := from.lerp(to, k)
			var u := (to - from).normalized()
			draw_polyline(PackedVector2Array([p - u * 13.0, p]), Color8(0x96, 0xCE, 0xE8), 1.0)
			draw_polyline(PackedVector2Array([p - u * 5.0, p]), Color8(0xFA, 0xFF, 0xFF), 2.0)
			return
		var f := (Game.now() - born) / 110 % 9
		draw_texture_rect_region(Game.tex(SHEET % "arrow"), Rect2((to - Vector2(4, 14)).round(), Vector2(18, 18)), Rect2(mini(f, 2) * 18, 0, 18, 18))


# ---- small things

class Ground extends Sprite2D:
	## The old road, overgrown, and behind the wall the silver forest. At the end it comes up anew, all round the gate.
	var spreads := -1

	func _init() -> void:
		texture = Game.tex(SHEET % "ground")
		region_enabled = true
		region_rect = Rect2(0, 0, 800, 400)
		centered = false
		offset = Stage.PICTURE
		z_index = -9
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/spreads.gdshader")

	func _process(_dt: float) -> void:
		material.set_shader_parameter("wide", 0.0 if spreads < 0 else (Game.now() - spreads) * 0.25)


class Bit extends Sprite2D:
	## A splinter of cane (0), rot (1), or earth (2).
	var goes := Vector2.ZERO
	var rises := 0.0
	var born := Game.now()
	var turn := randi() % 4

	static func burst(parent: Node, at: Vector2, n: int, row: int) -> void:
		for i in n:
			var b := Bit.new()
			Wattle.dress(b, "bit", Vector2i(8, 8), Vector2i(4, 4))
			b.position = at.round()
			b.goes = Vector2.from_angle(TAU * (i + randf()) / n) * randf_range(16.0, 46.0) * GROUND
			b.rises = randf_range(60.0, 120.0)
			b.turn += row * 4
			parent.add_child(b)

	func _process(dt: float) -> void:
		var s := (Game.now() - born) / 1000.0
		position += goes * dt
		var up := rises * s - 240.0 * s * s
		offset = Vector2(-4, -4 - roundf(maxf(0.0, up)))
		frame = turn / 4 * 4 + (turn + int(s * 12.0)) % 4
		if up < 0.0:
			queue_free()


class Late extends Dunes.Once:
	## It comes a little later than it was called.
	func _process(dt: float) -> void:
		if Game.now() >= born:
			visible = true
			super(dt)


class Petal extends Sprite2D:
	var born := Game.now()
	var from := Vector2.ZERO

	static func falls(parent: Node, at: Vector2) -> void:
		var p := Petal.new()
		Wattle.dress(p, "petal", Vector2i(5, 5), Vector2i(2, 2))
		p.from = at
		p.z_index = 2
		parent.add_child(p)

	func _process(_dt: float) -> void:
		var s := (Game.now() - born) / 1000.0
		position = (from + Vector2(6.0 * sin(s * 2.6 + from.x), 26.0 * s)).round()
		frame = posmod(int(s * 6.0) + int(from.x), 4)
		if s > 3.4 or position.y > 300.0:
			queue_free()


class Bird extends Sprite2D:
	## A nightingale. For seventy years there was only the one in the gate; now that it is open the others come, sit down on it,
	## and answer her.
	const FLIES := 900                                 # ms
	const BEHIND := 93.0                               # it sits behind whoever stands before the gate
	const SONG := [0, 0, 0, 0, 3, 1, 2, 1, 3, 1, 2, 1, 0, 0, 0, 0]
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var beat := 0                                      # where it is in its song
	var born := Game.now()

	static func comes(parent: Node, from_: Vector2, to_: Vector2, beat_: int) -> void:
		var b := Bird.new()
		Wattle.dress(b, "bird", Vector2i(18, 14), Vector2i(9, 12))
		b.from = from_
		b.to = to_
		b.beat = beat_
		b._process(0.0)
		parent.add_child(b)

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := minf(1.0, ms / float(FLIES))
		var at := from.lerp(to, 1.0 - (1.0 - k) * (1.0 - k)) + Vector2(0, 3.0 * sin(ms / 90.0) if k < 1.0 else 0.0)
		position = Vector2(roundf(at.x), BEHIND)
		offset = Vector2(-9, roundf(at.y) - BEHIND - 12.0)
		frame = (8 if to.x < from.x else 0) + (ms / 60 % 4 if k < 1.0 else 4 + int(SONG[(ms / 125 + beat) % SONG.size()]))


class Words extends Node2D:
	## It comes letter by letter, stands there, and goes as it came.
	const EACH := 45                                   # ms
	var text := ""
	var who := ITS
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
			draw_texture_rect_region(sheet, Rect2(at[i] - 2, 2 if ms < 60 else 0, 12, 14), Rect2(LETTERS.find(text[i]) * 12, who * 14, 12, 14))
