class_name Drift
extends RefCounted
## What the Avalanche Troll's fight is made of (avalanche_troll.gd; the pictures: art/src/handdrawn/troll/things.py). All of it is snow; it starts small,
## and grows as it goes. What is smaller than Lio, one blow sends back; what is bigger than he is rolls him up, or runs him down:
## Snow: the floor, white. What rolls takes it along, and leaves the stones bare; what walks treads it down; and it snows again. Flakes: it snows.
## Ball: a snowball. Heap: what is left of a big one, and it stands in the way of all that comes. Ring: the wave of snow round his fists. Shade: where he
## comes down, flat on his belly, and the print that he leaves. Slide: a tongue of the avalanche. Cornice: the snow over the back wall, that it is made of.
## Sleeper: the heap that he sleeps in. Clods, Words, Stars.

const SHEET := "enemies/avalanche-troll-%s.png"
const STEP := 83                                       # ms: a drawing
const GROUND := Vector2(1, 0.5)                        # the ground is this flat
const NOBODY := Vector2(-99, -99)                      # the box of what one can walk through (Hero._eased_out)
const FLOOR := Rect2(Stage.LEFT + 4, 40, Stage.BROAD - 8, 260)     # where a snowball can roll
const SIZES := [4.0, 6.0, 8.0, 11.0, 14.0, 17.0, 20.0, 25.0, 31.0]           # px from a snowball's middle, as they are drawn
const SMALL := 11.0                                    # up to that, one blow sends it back
const LIT := Color8(0xE2, 0xEC, 0xFC)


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


static func columns(world: Node) -> Array[Rect2]:
	## The feet of the columns.
	var feet: Array[Rect2] = []
	for s: CollisionShape2D in world.get_parent().blocks.get_children():
		if s.shape.size.x <= 32.0 and s.shape.size.y <= 32.0:
			feet.append(Rect2(s.global_position - s.shape.size / 2.0, s.shape.size))
	return feet


static func under(i: int, at: Vector2) -> bool:
	## Whether he lies on that place (from his middle) in this drawing of his flop: his body, or an arm.
	var p := Vector2(absf(at.x), at.y)
	if p.x <= 28.0 and p.y >= -34.0 and p.y <= 30.0:
		return true
	var arm: Array = [[Vector2(28, -20), Vector2(60, -12), Vector2(66, 10)], [Vector2(28, -22), Vector2(68, -28)], [Vector2(28, -24), Vector2(52, -52)]][[0, 0, 1, 2, 1, 0, 0, 0][i]]
	for k in arm.size() - 1:
		if Geometry2D.get_closest_point_to_segment(p, arm[k], arm[k + 1]).distance_to(p) <= 12.0:
			return true
	return false


class Once extends Node2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := STEP
	var row := 0
	var picture: Sprite2D

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, row_ := 0, z := 0) -> Once:
		var o := Once.new()
		o.position = at.round()
		o.row = row_
		o.z_index = z
		o.picture = Drift.picture(name, cell, foot)
		o.picture.frame = row_ * o.picture.hframes
		o.add_child(o.picture)
		parent.add_child(o)
		return o

	static func burst(parent: Node, at: Vector2, big := false) -> Once:
		return plays(parent, "burst", Vector2i(128, 96), Vector2i(64, 72), at, int(big))

	static func puff(parent: Node, at: Vector2, size: int, z := 0) -> Once:
		var o := plays(parent, "puff", Vector2i(36, 36), Vector2i(18, 18), at, size, z)
		o.step = 66
		return o

	func _process(_dt: float) -> void:
		var f := (Game.now() - born) / step
		if f >= picture.hframes:
			queue_free()
		else:
			picture.frame = row * picture.hframes + f


class Snow extends Sprite2D:
	## The floor, white after a while. What rolls over it takes it along, what walks over it treads it down, and it snows again.
	enum { BARE = 0, TRODDEN = 128, WHITE = 255 }
	const WIDE := Stage.BROAD
	const HIGH := 304
	const TOP := 34                                    # px: there the floor begins
	const SETTLES := 300                               # ms: a drawing in which it settles
	const HEALS := [34, 15]                            # ms from one patch of new snow to the next
	const BOOT := 9.0                                  # px from one print to the next

	var began := -1
	var hard := false                                  # it snows harder
	var mask := Image.create(WIDE, HIGH, false, Image.FORMAT_L8)
	var seen: ImageTexture
	var stale := false
	var heals_at := 0
	var trod := {}                                     # who walks there: where he trod last, and with which foot
	var round_ := Sprite2D.new()                       # the trees, the stones and the grass that stand round it

	func _init() -> void:
		mask.fill(Color.WHITE)
		seen = ImageTexture.create_from_image(mask)
		texture = Game.tex(SHEET % "snow")
		centered = false
		region_enabled = true
		region_rect = Rect2(0, 0, WIDE, HIGH)
		offset = Vector2(Stage.LEFT, 0)
		round_.texture = Game.tex(SHEET % "far")
		round_.centered = false
		round_.offset = Stage.PICTURE
		round_.hframes = 5
		round_.show_behind_parent = true
		add_child(round_)
		z_index = -9                                   # over the floor, under the shadows and the markers
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/snowfloor.gdshader")
		material.set_shader_parameter("mask", seen)
		visible = false

	func falls() -> void:
		began = Game.now()

	func stage() -> int:
		return mini(4, (Game.now() - began) / SETTLES)

	func on(p: Vector2) -> bool:
		## There is snow there.
		return Rect2(Stage.LEFT, TOP, WIDE, HIGH - TOP).has_point(p) and mask.get_pixel(int(p.x - Stage.LEFT), int(p.y)).r8 > 0

	func share(at: Vector2, half: float, way: Vector2) -> float:
		## How much of its way there is white, 0 to 1.
		var n := 0
		for i in 5:
			n += int(on(at + way.orthogonal() * half * (i - 2) / 2.0))
		return n / 5.0

	func turns(at: Vector2, half: float, to: int) -> void:
		## A round spot of it, as flat as the ground.
		var deep := maxf(1.0, half * 0.6)
		for y in range(-int(deep), int(deep) + 1):
			var w := int(half * sqrt(maxf(0.0, 1.0 - y * y / (deep * deep))) + 0.5)
			if int(at.y) + y >= TOP:
				mask.fill_rect(Rect2i(int(at.x) - Stage.LEFT - w, int(at.y) + y, 2 * w + 1, 1), Color8(to, to, to))
		stale = true

	func white(y: int, x0: float, x1: float) -> void:
		## New snow in one row of it.
		mask.fill_rect(Rect2i(int(x0) - Stage.LEFT, y, int(x1 - x0) + 1, 1), Color.WHITE)
		stale = true

	func walks(who: Node2D, every: float, apart: float, half: Vector2i) -> void:
		## One print after the other, left and right; where the stones are bare it leaves none.
		var last: Array = trod.get(who, [who.global_position, 1.0])
		var way: Vector2 = who.global_position - last[0]
		if way.length() < every and trod.has(who):
			return
		trod[who] = [who.global_position, -float(last[1])]
		var at := (who.global_position + way.normalized().orthogonal() * apart * float(last[1]) * Vector2(1, 0.6)).round()
		for y in range(-half.y, half.y + 1):
			for x in range(-half.x, half.x + 1):
				var p := Vector2i(at) + Vector2i(x, y)
				if (absi(x) < half.x or absi(y) < half.y or half.x < 2) and on(p):
					mask.set_pixel(p.x - Stage.LEFT, p.y, Color8(TRODDEN, TRODDEN, TRODDEN))
		stale = true

	func _process(_dt: float) -> void:
		visible = began >= 0
		if not visible:
			return
		var t := Game.now()
		material.set_shader_parameter("stage", stage())
		round_.frame = mini(stage(), round_.hframes - 1)
		if stage() >= 4 and t >= heals_at:             # it snows into the tracks
			heals_at = t + int(HEALS[int(hard)])
			for tries in 14:
				var p := Vector2(randf_range(Stage.LEFT + 2, Stage.RIGHT - 2), randf_range(TOP + 4, HIGH - 2))
				if not on(p):
					turns(p, randf_range(2.0, 5.0), WHITE)
					break
		if stale:
			stale = false
			seen.update(mask)


class Flakes extends Node2D:
	## It snows: far ones, small and slow, and near ones.
	const TONES := [Color8(0x9A, 0xAE, 0xD6), Color8(0xC4, 0xD4, 0xF0), Color8(0xFF, 0xFF, 0xFF)]
	const EVERY := 1860.0                              # px of the screen for each of them, if there are 46 (`many`)
	var many := 0
	var wind := -7.0
	var fresh := true
	var bits: Array = []                               # of each: where, how near it is, and where in its sway
	var sky := Rect2(Vector2(Stage.MIDDLE, 152) - Game.view() / 2.0 - Vector2(20, 6), Game.view() + Vector2(40, 12))         # it snows on all that is seen

	func _init() -> void:
		z_index = 6

	func _process(dt: float) -> void:
		var all := int(many * sky.get_area() / EVERY / 46.0)
		while bits.size() < all and (bits.is_empty() or fresh):
			bits.append([sky.position + Vector2(randf(), randf()) * sky.size, randi() % 3, randf() * TAU])
		fresh = false
		for i in mini(3, all - bits.size()):           # it snows harder now: they come in from above, one by one
			bits.append([sky.position + Vector2(randf() * sky.size.x, randf() * -40.0), randi() % 3, randf() * TAU])
		var t := Game.now()
		for b: Array in bits:
			b[0] += Vector2(wind * (0.6 + 0.4 * b[1]) + 7.0 * sin(t * 0.0012 + b[2]), 26.0 + 17.0 * b[1] - 0.5 * wind) * dt
			if b[0].y > sky.end.y:
				b[0] = sky.position + Vector2(randf() * (sky.size.x + 40.0) - (0.0 if wind < 0.0 else 40.0), 0.0)
		if bits.size() > all:
			bits.resize(maxi(all, bits.size() - 1))
		queue_redraw()

	func _draw() -> void:
		for b: Array in bits:
			draw_rect(Rect2(b[0].round(), Vector2.ONE * (1.0 if b[1] < 2 else 2.0)), TONES[b[1]])


class Cornice extends Sprite2D:
	## The snow that hangs over the back wall. As long as he does other things there comes more and more of it; when it is all there it will soon come down.
	var cracked := -1

	func _init() -> void:
		texture = Game.tex(SHEET % "cornice")
		vframes = 7
		centered = false
		offset = Vector2(Stage.PICTURE.x, -24)         # (the wall's top is at y = -15)
		z_index = -8
		visible = false

	func grows(to: int) -> void:
		if cracked < 0:
			visible = true
			frame = clampi(to, 0, 3)

	func cracks() -> void:
		cracked = Game.now()
		visible = true

	func breaks_off() -> void:
		cracked = -1
		visible = false

	func _process(_dt: float) -> void:
		if cracked >= 0:
			frame = 4 + mini(2, (Game.now() - cracked) / 180)


class Cap extends Node2D:
	## The snow on a column.
	static func lies(parent: Node, foot: Vector2, kind: int) -> Cap:
		var c := Cap.new()
		c.position = foot + Vector2(0, 0.1)
		var p := Drift.picture("caps", Vector2i(19, 33), Vector2i(9, 33))
		p.frame = kind
		c.add_child(p)
		c.visible = false
		parent.add_child(c)
		return c

	func falls() -> void:
		if visible:
			visible = false
			Clods.fly(get_parent(), position, 9, 7.0, 30.0, 26.0)


class Sleeper extends Node2D:
	## A heap of snow with a nightcap on. It breathes; two eyes open in it; it shakes.
	var opened := -1
	var shaken := -1
	var picture := Drift.picture("sleeper", Vector2i(112, 96), Vector2i(56, 72))

	func _ready() -> void:
		add_child(picture)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if shaken >= 0:
			picture.frame = 6 + t / 66 % 2
			picture.position.x = [-1.0, 1.0][t / 66 % 2]
		elif opened >= 0:
			picture.frame = mini(5, 4 + (t - opened) / 166)
		else:
			picture.frame = [0, 1, 2, 3, 3, 2, 1, 0][t / 210 % 8]


class Heap extends Actor:
	## What is left of a big one: nothing that rolls or runs down gets past it but what is bigger still. A blow, and it falls apart.
	const WIDE := [13.0, 17.0, 21.0, 27.0]
	var size := 1
	var born := Game.now()
	var broke := -1

	func _ready() -> void:
		add_to_group("drift")
		add_to_group("heaps")
		add_to_group("foe")
		thing = true
		high = 7.0
		make_sprite(Game.tex(SHEET % "heap"), Vector2i(78, 64), Vector2i(39, 42), Vector2i(0, 0))
		box = Vector2(float(WIDE[size]) * 1.5, 8.0)
		_physics_process(0.0)

	func nearest(from: Vector2) -> Vector2:
		var half := Vector2(WIDE[size], float(WIDE[size]) * 0.45)
		var to := (from - global_position) / half
		return from if to.length() <= 1.0 else global_position + to.normalized() * half

	func holds(p: Vector2, more := 0.0) -> bool:
		return ((p - global_position) / Vector2(1, 0.6)).length() < float(WIDE[size]) * 0.8 + more

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var t := Game.now()
		var i := mini(2, (t - born) / STEP)
		if broke >= 0:
			i = 3 + (t - broke) / STEP
			z_index = -7 if i > 4 else 0
			if t - broke > 700:
				queue_free()
		sprite.frame = size * sprite.hframes + mini(6, i)

	func take_hit(_dmg: int, _from: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		Game.shake(1, 80)
		breaks()

	func breaks() -> void:
		if broke >= 0:
			return
		broke = Game.now()
		remove_from_group("foe")
		remove_from_group("heaps")
		Clods.fly(get_parent(), global_position, 6 + 3 * size, float(WIDE[size]) * 0.7, 12.0)

	func wears() -> void:
		## The wave has broken on it.
		if size == 0:
			breaks()
		elif broke < 0:
			size -= 1
			Clods.fly(get_parent(), global_position, 4, 12.0, 12.0)

	func goes() -> void:
		breaks()


class Ball extends Actor:
	## It rolls, and all the snow that lies in its way it takes along: it is small where he throws it, and at the other end of the floor it is bigger than Lio.
	const GROWS := 0.095                               # px, for each px of its way over snow
	const MOST := 31.0
	const FAST := 119.0
	const BACK := 196.0
	const TAKES := 5.0                                 # px of it a blow takes off, if it is too big
	const ROLLED := 25.0                               # so big it is with Lio in it
	const BOUNCES := 2                                 # it comes back off so many walls
	const BURSTS := 24.0                               # and from this size on off none
	static var shades := {}

	var it: AvalancheTroll
	var r := 6.0
	var way := Vector2.RIGHT
	var goes_ := 78.0                                  # px a second
	var turn := 0.0                                    # how far round it is, in radians
	var sent := false                                  # Lio has sent it back
	var walls := 0
	var puffed := 0.0
	var held: Hero                                     # in there
	var done := false

	func _ready() -> void:
		add_to_group("drift")
		add_to_group("balls")
		add_to_group("foe")
		thing = true
		box = NOBODY
		make_sprite(Game.tex(SHEET % "snowball"), Vector2i(76, 76), Vector2i(38, 68), Vector2i(3, 3))
		_shows()

	func size() -> int:
		for i in SIZES.size():
			if r <= SIZES[i] + 1.4:
				return i
		return SIZES.size() - 1

	func nearest(from: Vector2) -> Vector2:
		var half := Vector2(r, r * 0.6)
		var to := (from - global_position) / half
		return from if to.length() <= 1.0 else global_position + to.normalized() * half

	func touches(p: Vector2, more := 0.0) -> bool:
		return ((p - global_position) / Vector2(1, 0.6)).length() < r * 0.75 + more

	func _shows() -> void:
		var i := size()
		high = r
		sprite.frame = (SIZES.size() if held else i) * sprite.hframes + dir8(way) * 6 + posmod(int(turn / (TAU / 6.0)), 6)
		var wide := int(SIZES[i])
		if not shades.has(wide):
			shades[wide] = Actor.blob(wide * 2 - 1, maxi(3, wide), 1.0)
		shadow.texture = shades[wide]

	func _physics_process(dt: float) -> void:
		update_hit_reactions()
		if done or frozen():
			return
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		goes_ = move_toward(goes_, BACK if sent else FAST, (420.0 if sent else 30.0) * dt)
		var px := goes_ * dt
		global_position += way * px
		turn += px / r
		r = minf(MOST, r + px * GROWS * (2.0 if sent else 1.0) * it.snow.share(global_position + way * r * 0.5, r * 0.6, way))
		it.snow.turns(global_position, r * 0.58, Snow.BARE)
		puffed += px
		if puffed > 9.0 + r:
			puffed = 0.0
			Once.puff(get_parent(), global_position - way * r * 0.7 + Vector2(0, -2), clampi(size() / 2, 0, 4), -1)
		_shows()
		_meets(hero)
		if held and not done:
			_carries()

	func _meets(hero: Hero) -> void:
		var p := global_position
		for h: Heap in get_tree().get_nodes_in_group("heaps"):
			if h.holds(p, r * 0.6):
				h.breaks()
				if not sent and r < 14.0:
					bursts(false)
					return
				r = minf(MOST, r + 2.0)                # (it takes that along, too)
		if sent:
			for b: Ball in get_tree().get_nodes_in_group("balls"):
				if b != self and not b.done and not b.held and touches(b.global_position, b.r * 0.75):
					b.bursts(false)
					r = minf(MOST, r + 2.0)
			if it.here() and touches(it.global_position, 20.0):
				it.bowled(self)
				bursts(false)
				return
		elif hero and not held and not hero.dead and Game.now() >= hero.safe_until and touches(hero.global_position, 5.0):
			if r <= SMALL:
				it.harms(hero, "ball", p)
				bursts(false)
				return
			if hero.visible and hero.is_physics_processing():
				_catches(hero)
		if not sent and (walls > 0 or it.state == "tumbles") and it.here() and touches(it.global_position, 14.0):
			bursts(false)                              # (back off the wall: a mountain stands there. And as he rolls, he rolls over it)
			return
		var room := FLOOR.grow_individual(-r, 0.0, -r, 0.0)
		if not room.has_point(p):
			_strikes(Vector2(signf(room.get_center().x - p.x), 0) if p.x < room.position.x or p.x > room.end.x else Vector2(0, signf(room.get_center().y - p.y)))
			return
		for c in Drift.columns(get_parent()):
			var foot := c.grow_individual(r * 0.8, r * 0.4, r * 0.8, r * 0.4)
			if foot.has_point(p):
				var off := (p - c.get_center()) / foot.size
				it.shakes_off(c)
				_strikes(Vector2(signf(off.x), 0) if absf(off.x) > absf(off.y) else Vector2(0, signf(off.y)))
				return

	func _strikes(out: Vector2) -> void:
		## A wall, or a column: out is the way off it.
		if way.dot(out) >= 0.0:
			return
		if held:
			_throws(out)
		elif sent or r >= BURSTS or walls >= BOUNCES:
			bursts(true)
		else:
			walls += 1
			way = way.bounce(out)
			goes_ *= 0.8
			Clods.fly(get_parent(), global_position, 3, r, r)

	func _catches(hero: Hero) -> void:
		## Over and over with him.
		it.harms(hero, "caught", global_position)
		if hero.dead:
			return
		held = hero
		r = ROLLED
		goes_ = 112.0
		hero.velocity = Vector2.ZERO
		hero.swing = {}
		hero.queued = false
		hero.touch_attack = false
		hero.visible = false
		hero.set_physics_process(false)
		remove_from_group("foe")
		Game.shake(2, 160)

	func _carries() -> void:
		held.global_position = global_position
		var pressed := Input.is_action_just_pressed("attack") or held.touch_attack
		held.touch_attack = false
		held.touch_step = false
		if pressed:                                    # out of it
			var hero := held
			lets_go()
			hero.safe_until = Game.now() + 500
			bursts(false)

	func lets_go() -> void:
		if held == null:
			return
		held.global_position = global_position.clamp(Vector2(Stage.LEFT + 10, 46), Vector2(Stage.RIGHT - 10, 296))
		held.visible = true
		held.touch_attack = false
		held.set_physics_process(true)
		held = null

	func _throws(out: Vector2) -> void:
		var hero := held
		lets_go()
		hero.safe_until = 0
		Game.shake(3, 200)
		it.harms(hero, "wall", hero.global_position - out * 8.0)
		bursts(true)

	func take_hit(_dmg: int, from: Vector2, tier: Dictionary, _stun_ms := 0) -> void:
		if done or held or sent:
			return
		var t := Game.now()
		flash_until = t + 66
		stop_until = t + int(tier.get("hitstop_ms", 50))
		Clods.fly(get_parent(), global_position, 4, r, r * 1.4)
		if r > SMALL:                                  # too big: it only gets smaller
			r = maxf(6.0, r - TAKES)
			goes_ *= 0.5
			Game.shake(1, 80)
			return
		sent = true
		thing = true
		goes_ = 130.0
		var to := it.global_position - global_position
		way = to.normalized() if it.here() and to.length() > 4.0 else (global_position - from).normalized()
		if not way:
			way = Vector2.UP
		remove_from_group("foe")
		Game.shake(2, 100)

	func bursts(leaves: bool) -> void:
		if done:
			return
		done = true
		lets_go()
		for g in ["foe", "balls"]:
			remove_from_group(g)
		var big := r >= 11.0
		Once.burst(get_parent(), global_position, big)
		Clods.fly(get_parent(), global_position, 4 + int(r / 2.0), r * 0.7, r)
		if big:
			Game.shake(2, 140)
		if leaves and r > 9.0:
			it.heaps(global_position, 0 if r < 12.0 else 1 if r < 17.0 else 2 if r < 24.0 else 3)
		queue_free()

	func goes() -> void:
		bursts(false)


class Ring extends Node2D:
	## The floor jumps, and the snow on it: no higher than a boot round his fists, and higher and higher the further it runs. Nothing gets past a column.
	const FLAT_ := Vector2(1, 0.66)                    # as the place on the floor that his fists strike
	const FROM := 16.0
	const FAST := 133.0                                # px a second
	const FAR := 330.0
	const BITES := 74.0                                # px: nearer to his fists it is too low to hurt anybody
	const PUFFS := 60
	const BAND := 10.0
	var it: AvalancheTroll
	var born := Game.now()
	var there: Array = []                              # of each puff: whether it still runs
	var puffs: Array[Sprite2D] = []
	var broken := {}                                   # the heaps that it has broken on
	var hit := false

	func _ready() -> void:
		add_to_group("drift")
		y_sort_enabled = true
		for i in PUFFS:
			var p := Drift.picture("puff", Vector2i(36, 36), Vector2i(18, 18))
			puffs.append(p)
			there.append(true)
			add_child(p)
		_physics_process(0.0)

	func wide() -> float:
		return FROM + (Game.now() - born) / 1000.0 * FAST

	func _stops(i: int) -> void:
		for k in [-1, 0, 1]:
			there[posmod(i + k, PUFFS)] = false

	func _physics_process(_dt: float) -> void:
		var r := wide()
		if r > FAR:
			queue_free()
			return
		var k := 0 if r < 26.0 else 1 if r < BITES else 2 if r < 98.0 else 3 if r < 134.0 else 4
		var cols := Drift.columns(get_parent())
		for i in PUFFS:
			var p := (Vector2.from_angle(TAU * i / PUFFS) * FLAT_ * r).round()
			var at := global_position + p
			if there[i]:
				if not Rect2(Stage.LEFT + 2, 38, Stage.BROAD - 4, 264).has_point(at):
					there[i] = false
				elif r > 24.0 and cols.any(func(c): return c.grow(4.0).has_point(at)):
					_stops(i)
				else:
					for h: Heap in get_tree().get_nodes_in_group("heaps"):
						if r > 24.0 and h.holds(at):
							if not broken.has(h):
								broken[h] = true
								h.wears()
							_stops(i)
							break
			puffs[i].visible = there[i]
			puffs[i].position = p
			puffs[i].offset.y = -18.0 - [2.0, 3.0, 5.0, 7.0, 9.0][k]
			puffs[i].frame = k * 6 + (Game.now() / 66 + i) % 6
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and not hit and r >= BITES and holds(hero.global_position):
			hit = it.harms(hero, "wave", global_position)

	func holds(p: Vector2) -> bool:
		var d := (p - global_position) / FLAT_
		return absf(d.length() - wide()) < BAND + 2.0 and there[posmod(roundi(d.angle() / TAU * PUFFS), PUFFS)]

	func goes() -> void:
		queue_free()


class Shade extends Node2D:
	## Where he comes down, flat on his belly: his shadow grows there, and as its edge lights up it stays where it is. And afterwards his print, in the snow.
	var born := Game.now()
	var grows := 900.0
	var locked := -1
	var printed := -1
	var picture := Drift.picture("angel", Vector2i(160, 120), Vector2i(80, 64))

	func _ready() -> void:
		add_to_group("drift")
		z_index = -7
		add_child(picture)
		_process(0.0)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if printed >= 0:
			picture.frame = 8 + 5
		elif locked >= 0:
			picture.frame = 8 + 3 + (t - locked) / 66 % 2
		else:
			picture.frame = 8 + mini(2, int(3.0 * (t - born) / grows))

	func locks() -> void:
		locked = Game.now()

	func rests() -> void:
		## He has landed: it is under him.
		locked = -1
		born = -99999

	func prints() -> void:
		printed = Game.now()
		z_index = -8
		add_to_group("prints")

	func goes() -> void:
		if printed < 0:
			queue_free()


class Slide extends Node2D:
	## A tongue of the avalanche. Where it breaks off it is as narrow as a crack in the wall, and down here it is as broad as a street. It parts at what stands
	## in its way, a column, a heap, or him, and behind that there is a quiet place.
	const TOP := 34.0
	const BOTTOM := 304.0
	const NARROW := 11.0                               # half as wide as it is, up there
	const BROAD := 50.0                                # and down here
	const LEE := 64.0                                  # px: so far down the quiet place goes
	const SLIVER := 7.0                                # px: what is left beside it is no wider than this? Then nothing comes there either
	const FAST := 196.0                                # px a second
	const LONG := 104.0                                # so much of it runs at once
	const ROWS := 9
	const COLS := 7
	var it: AvalancheTroll
	var x0 := 120.0
	var x1 := 120.0
	var warns := 1100
	var born := Game.now()
	var lees := PackedVector3Array()                   # of each: where, and half how wide
	var laid := int(TOP)                               # so far down its snow lies
	var flung := 0.0                                   # so far down it has flung clods
	var warning := Sprite2D.new()
	var puffs: Array[Sprite2D] = []

	func _ready() -> void:
		add_to_group("drift")
		add_to_group("slides")
		y_sort_enabled = true
		warning.texture = Game.tex(SHEET % "snow")     # (any: the shader paints it)
		warning.region_enabled = true
		warning.region_rect = Rect2(0, 0, Stage.BROAD, 304)
		warning.offset = Vector2(Stage.LEFT, 0)
		warning.centered = false
		warning.z_index = -6
		warning.material = ShaderMaterial.new()
		warning.material.shader = preload("res://shaders/slide.gdshader")
		for k in [["x0", x0], ["x1", x1], ["narrow", NARROW], ["broad", BROAD], ["lee_long", LEE], ["sliver", SLIVER]]:
			warning.material.set_shader_parameter(k[0], k[1])
		add_child(warning)
		for i in ROWS * COLS:
			var p := Drift.picture("puff", Vector2i(36, 36), Vector2i(18, 27))
			p.visible = false
			puffs.append(p)
			add_child(p)
		_physics_process(0.0)

	func middle(y: float) -> float:
		return lerpf(x0, x1, (y - TOP) / (BOTTOM - TOP))

	func half(y: float) -> float:
		return lerpf(NARROW, BROAD, (y - TOP) / (BOTTOM - TOP))

	func quiet(p: Vector2) -> bool:
		for l in lees:
			var down := p.y - l.y
			if down > -2.0 and down < LEE:
				var w := l.z * (1.0 - 0.75 * maxf(0.0, down) / LEE)
				var side := 1.0 if p.x > l.x else -1.0
				if absf(p.x - l.x) < w or absf(middle(p.y) + side * half(p.y) - l.x) < w + SLIVER and (middle(p.y) + side * half(p.y) - l.x) * side > 0.0:
					return true
		return false

	func holds(p: Vector2) -> bool:
		## What it shows is what is hit.
		return p.y >= TOP and absf(p.x - middle(p.y)) <= half(p.y) and not quiet(p)

	func comes() -> float:
		## So far down its front is.
		return TOP + (Game.now() - born - warns) / 1000.0 * FAST

	func _finds() -> void:
		lees.clear()
		for c in Drift.columns(get_parent()):
			lees.append(Vector3(c.get_center().x, c.position.y, 13.0))
		for h: Heap in get_tree().get_nodes_in_group("heaps"):
			lees.append(Vector3(h.global_position.x, h.global_position.y - 4.0, 6.0 + float(Heap.WIDE[h.size]) * 0.7))
		if it.here():
			lees.append(Vector3(it.global_position.x, it.global_position.y - 8.0, 27.0))
		lees = lees.slice(0, 8)

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < warns:                                 # it is still to come
			_finds()
			warning.material.set_shader_parameter("lees", lees)
			warning.material.set_shader_parameter("many", lees.size())
			warning.material.set_shader_parameter("fill", ceilf(4.0 * ms / warns) / 4.0)
			return
		warning.visible = false
		var y := comes()
		if y - LONG > BOTTOM + 8.0:
			queue_free()
			return
		while laid < mini(int(y) - 40, int(BOTTOM)):   # and new snow lies there
			it.snow.white(laid, middle(laid) - half(laid), middle(laid) + half(laid))
			laid += 1
		if y > flung + 22.0 and y < BOTTOM:
			flung = y
			Clods.fly(get_parent(), Vector2(middle(y), y), 5, half(y) * 1.1, 10.0, 6.0)
		_rolls(y)
		for p: Node2D in get_tree().get_nodes_in_group("prints"):
			if y > p.global_position.y and holds(p.global_position):
				p.queue_free()                         # (that is covered, too)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.global_position.y < y + 4.0 and hero.global_position.y > y - LONG and holds(hero.global_position):
			it.harms(hero, "slide", hero.global_position + Vector2(0, -12))

	func _rolls(y: float) -> void:
		## Cloud upon cloud of it: the highest at its front, and the last of it only crumbs.
		var beat := Game.now() / 66
		for i in puffs.size():
			var row := i / COLS
			var col := i % COLS
			var back := y - row * LONG / ROWS
			var n := clampi(roundi(half(back) / 7.0), 1, COLS)
			var u := 0.0 if n == 1 else (2.0 * col + float(row % 2) * 0.8 - 0.4) / (n - 1) - 1.0
			var at := Vector2(middle(back) + clampf(u, -1.0, 1.0) * half(back), back - 6.0 * u * u + 3.0 * sin(i * 2.4 + beat * 0.3))
			puffs[i].visible = col < n and back > TOP + 2.0 and back < BOTTOM + 8.0 and not quiet(at)
			puffs[i].position = at.round()
			puffs[i].frame = clampi(int(half(back) / 9.0) + 1 - int(row > 2) - int(row > 4) - int(row > 6), 0, 4) * 6 + (beat + i * 2 + row) % 6

	func goes() -> void:
		queue_free()


class Clods extends Node2D:
	## Bits of snow: they fly, they turn, and they lie there for a while.
	const PULL := 330.0                                # px a second, each second
	const LIES := 460
	const CELL := Vector2(14, 14)
	var bits: Array = []                               # of each: where on the ground, how high, how it goes, how fast up, which one, when it came down
	var sheet := Game.tex(SHEET % "clod")

	static func fly(parent: Node, at: Vector2, n: int, wide: float, high: float, up := 0.0) -> void:
		## From all over a thing so wide and so high (and so far up).
		var s := Clods.new()
		s.position = at.round()
		s.z_index = 1
		for i in n:
			var a := TAU * (i + randf()) / n
			s.bits.append([Vector2.from_angle(a) * GROUND * wide * randf(), up + randf() * high, Vector2.from_angle(a) * GROUND * randf_range(20.0, 74.0), randf_range(30.0, 110.0), randi() % 4, -1])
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
			var f := (t / 66 + i) % 4
			if b[5] >= 0:
				var ms: int = t - int(b[5])
				if ms >= LIES:
					continue
				f = 4 if ms < LIES / 2 else 5
			draw_texture_rect_region(sheet, Rect2((b[0] - Vector2(0, b[1])).round() - CELL / 2.0, CELL), Rect2(Vector2(f, b[4]) * CELL, CELL))


class Words extends Node2D:
	## What he says, letter by letter, snowed in: out of his mouth, in a bow over his head, and off.
	const LETTERS := "GRUMBLE!Z"
	const CELL := Vector2(22, 26)
	const FOOT := Vector2(11, 20)
	const EACH := 55
	const HOLDS := 900
	var text := ""
	var wide := 13.0
	var up := 26.0
	var rises := false                                 # as a snore does
	var born := Game.now()
	var sheet := Game.tex(SHEET % "word")

	static func say(parent: Node, at: Vector2, what: String, up_ := 26.0, wide_ := 13.0, rises_ := false) -> void:
		var w := Words.new()
		w.position = at.round()
		w.text = what
		w.up = up_
		w.wide = wide_
		w.rises = rises_
		w.z_index = 5
		parent.add_child(w)

	func _process(_dt: float) -> void:
		if Game.now() - born > text.length() * EACH * 2 + HOLDS + 600:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var n := text.length()
		for i in n:
			var ms := Game.now() - born - i * EACH
			if ms < 0:
				continue
			var at := Vector2.ZERO
			var f := 0
			if rises:
				if ms > 1300:
					continue
				at = Vector2(3.0 * sin(ms / 170.0) + ms * 0.012, -ms * 0.028)
				f = ms / 332 % 2
			else:
				var k := minf(1.0, ms / 220.0)
				var to := Vector2((i - (n - 1) / 2.0) * wide, -up - 8.0 * sin(PI * i / maxi(1, n - 1)))
				at = to * (1.0 - (1.0 - k) * (1.0 - k)) + Vector2(0, -10.0 * sin(PI * k))
				if k >= 1.0:
					at += Vector2(roundf(1.3 * sin(ms / 23.0 + i * 2.0)) if ms < 760 else 0.0, 0)
				var late := ms - HOLDS - i * EACH
				if late > 0:                           # they drop off, as snow off a roof
					at.y += 0.0004 * late * late
					if late > 360:
						continue
				f = 1 if ms < 330 or late > 0 else 0
			draw_texture_rect_region(sheet, Rect2(at.round() - FOOT, CELL), Rect2(Vector2(LETTERS.find(text[i]) * 2 + f, 0) * CELL, CELL))


class Stars extends Node2D:
	## Round and round his head, while it all goes round in it.
	const ROWS := ["..#..", ".###.", "#####", ".###.", "..#.."]
	const GOLD := [Color8(0xFF, 0xE8, 0x9E), Color8(0xFF, 0xA6, 0x44)]
	var high := 60.0
	var near := false                                  # those that are before him now, or those behind

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for i in 4:
			var a := t * 0.0052 + i * TAU / 4.0
			if (sin(a) >= 0.0) != near:
				continue
			var at := Vector2(24.0 * cos(a), 6.0 * sin(a) - high + 2.0 * sin(t * 0.004 + i)).round()
			for y in 5:
				for x in 5:
					if ROWS[y][x] == "#":
						draw_rect(Rect2(at + Vector2(x - 2, y - 2), Vector2.ONE), GOLD[int(absi(x - 2) + absi(y - 2) > 1)])
