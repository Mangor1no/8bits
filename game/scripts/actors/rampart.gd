class_name Rampart
extends RefCounted
## What the fight with the Night Herald is made of (night_herald.gd; the pictures: art/src/handdrawn/herald/things.py). The top of Wickhaven's wall, and behind it a black army as wide as the land, which does what a horn says.
## Wall: the sky with the sun out, that army, the great ones who look over the parapet in the end. Order: what he blows stands in the air, word by word; broken off, it falls on the floor and breaks. Sound: it runs
## over the floor. Ladder, Soldier: they come over the wall, stand in files, and do nothing without an order. Spears, Wave: what they do when they get one, all at once. Rain: arrows, on every other square. Gate: a
## portcullis. Night: a piece of it. Pair: two who have come. One holds that stretch of the wall, with a fire and a flag, and throws brands over it (Friend, Brand); the other fights at Lio's side (Fighter). Reds: many red
## rings as one. Shard: of his horn. Once: a row of drawings.

const SHEET := "enemies/herald-%s.png"
const PICTURES := ["sky", "wall", "army", "soldier", "whirl", "stomp", "halo", "brand", "ladder", "arrow", "mark", "word", "gate", "crash", "flag", "night", "bump", "fire", "pennant", "shard", "sound"]
const LETTERS := "ACEFGHIKLMNOPRSTWXY?.B"
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const MANY := 6                                        # stretches of the wall, 80 px each (what lies beyond them belongs to the last of them): an elf's, a human's, a merman's, an orc's, a beast's, a dwarf's
const SILL := 60.0                                     # there one looks out
const EDGE := 92.0                                     # and here the floor begins
const POST := 86.0                                     # there stands who holds the wall
const ON := Rect2(Stage.LEFT + 8, 98, Stage.BROAD - 16, 202)                                 # the wall-walk
const FILE := [262, 228, 194, 160, 126]                # before each ladder they stand one behind the other, the first of them furthest out; and between the files there is room to walk
const PAIRS := [["Ithiel", "Lady Sereth"], ["Wren", "Henderson"], ["Coralie", "Nerissa"], ["Thorga", "Old Runner"], ["Bramble", "Truffle"], ["Kara", "Captain Dagny"]]          # who fights, and who holds the wall
const THEY_SAY := ["THIS TIME, YES.", "YOU GAVE US OUR DOG BACK. OUR TURN!", "THE MOAT IS OURS.", "NOBODY GETS PAST ME.", "THE WHOLE BEARCLAN! AND TRUFFLE.", "WE DON'T FALL. WE'RE TOO SHORT."]
const GREAT := [["Old Mother Oak", -40, 82, 0, 1], ["The Marshmother", 40, 76, 1, 2], ["Old Grumbles", 200, 86, 3, 4], ["The Forge Warden", 280, 92, 4, 5]]        # who, where, and behind which two stretches


static func picture(name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	return dress(Sprite2D.new(), name, cell, foot)


static func dress(s: Sprite2D, name: String, cell: Vector2i, foot: Vector2i) -> Sprite2D:
	s.texture = Game.tex(SHEET % name)
	s.hframes = s.texture.get_width() / cell.x
	s.vframes = s.texture.get_height() / cell.y
	s.centered = false
	s.offset = -Vector2(foot)
	return s


static func x_of(stretch: int) -> float:
	return -80.0 + 80.0 * stretch


static func stretch_at(x: float) -> int:
	return clampi(floori((x + 120.0) / 80.0), 0, MANY - 1)


static func gaps_of(stretch: int) -> Array:
	## Where the parapet is low: a ladder can stand there.
	var x := x_of(stretch)
	return ([x - 100.0, x - 60.0] if stretch == 0 else []) + [x - 20.0, x + 20.0] + ([x + 60.0, x + 100.0] if stretch == MANY - 1 else [])


static func file(x: float) -> Array:
	return range(FILE.size()).map(func(n: int) -> Vector2: return Vector2(x + (7.0 if n % 2 else -7.0), FILE[n]))


static func who_is(name: String) -> Dictionary:
	var cast: Dictionary = Game.data("npc/cast.json")
	for p: Dictionary in cast["companions"] + cast["people"]:
		if p["name"] == name:
			return p
	return {}


static func pick(n: int, k: int) -> float:
	## From 0 to 1, always the same for these two.
	return fposmod(sin(n * 12.9898 + k * 78.233) * 43758.5453, 1.0)


class Wall extends Node2D:
	## What is behind the parapet, and the parapet. (What climbs over it stands between the two: z -8.)
	const RISES := 900                                 # ms
	var host := Host.new()
	var great: Array[Sprite2D] = []
	var rose: Array[int] = []
	var treads: Array[int] = []                        # when each of them puts a foot down the next time, among the army

	func _init() -> void:
		z_index = -10
		add_child(Rampart.picture("sky", Vector2i(800, 124), -Vector2i(Stage.PICTURE)))
		add_child(host)
		for g: Array in Rampart.GREAT:
			var p := Rampart.who_is(g[0])
			var s := Sprite2D.new()
			s.texture = Game.tex(p["sheet"])
			s.hframes = s.texture.get_width() / int(p["frame"][0])
			s.vframes = s.texture.get_height() / int(p["frame"][1])
			s.centered = false
			s.offset = -Vector2(p["anchor"][0], p["anchor"][1])
			s.position = Vector2(g[1], g[2])
			s.visible = false
			add_child(s)
			great.append(s)
			rose.append(-1)
			treads.append(0)
		var front := Rampart.picture("wall", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
		front.z_index = 4
		add_child(front)

	func rises(i: int) -> void:
		if rose[i] < 0:
			rose[i] = Game.now()
			treads[i] = Game.now() + 1500
			Game.shake(3, 700)

	func _process(_dt: float) -> void:
		var t := Game.now()
		for i in great.size():
			if rose[i] < 0:
				continue
			if t >= treads[i]:
				treads[i] = t + 2600 + 400 * i
				host.topples(Rampart.GREAT[i][1], 44.0)
				Game.shake(1, 140)
			var k := clampf(float(t - rose[i]) / RISES, 0.0, 1.0)
			great[i].visible = true
			great[i].position.y = roundf(float(Rampart.GREAT[i][2]) + (2.0 if treads[i] - t > 2400 else 0.0) + 70.0 * pow(1.0 - k, 2.0) - 5.0 * sin(k * PI))
			great[i].frame = t / 167 % 8


class Frame extends Node2D:
	## The dark round an arena that is still laid out for a narrow screen, over everything (hollow_vanguard.gd, shadow_lio.gd).
	const FAR := 1400.0
	var low := 306.0                                   # there the picture ends

	func _init() -> void:
		z_index = 90

	func _draw() -> void:
		var dark: Color = ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color")
		for r: Rect2 in [Rect2(-FAR, -FAR, FAR * 2.0, FAR), Rect2(-FAR, low, FAR * 2.0, FAR), Rect2(-FAR, -FAR, FAR, FAR * 2.0), Rect2(240, -FAR, FAR, FAR * 2.0)]:
			draw_rect(r, dark)


class Host extends Node2D:
	## The black army, twenty px of it at a time. When all that it hears is "fall", it does: from where he hangs, outwards.
	const FIRST := Stage.LEFT - 80
	const BLOCKS := (Stage.BROAD + 160) / 20 + 1
	const LIES := 640                                  # ms
	var fell: Array[int] = []
	var heard: Array[int] = []                         # a word: up go the spears
	var gone := -1                                     # since then nobody gets up any more
	var sheet := Game.tex(Rampart.SHEET % "army")

	func _init() -> void:
		for i in BLOCKS:
			fell.append(-100000)
			heard.append(-100000)

	static func at(i: int) -> float:
		return FIRST + i * 20.0

	func hears(x: float) -> void:
		for i in BLOCKS:
			heard[i] = Game.now() + int(absf(at(i) - x) * 1.6)

	func topples(x: float, far := INF) -> void:
		for i in BLOCKS:
			if absf(at(i) - x) <= far:
				fell[i] = Game.now() + int(absf(at(i) - x) * 3.4)

	func wavers(x: float) -> void:
		topples(x)
		gone = Game.now()

	func shown(i: int) -> int:
		var ms := Game.now() - fell[i]
		if ms < 0 or gone < 0 and ms >= Rampart.STEP * 3 + LIES + 220:
			return (Game.now() / 240 + i * 3) % 4
		if ms < Rampart.STEP * 3:
			return 4 + ms / Rampart.STEP
		return 7 if gone >= 0 or ms < Rampart.STEP * 3 + LIES else 8 + (ms - Rampart.STEP * 3 - LIES) / 110

	func falls() -> int:
		## So many blocks of it are down, or on the way there.
		return range(BLOCKS).filter(func(i: int) -> bool: return shown(i) > 3).size()

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		for i in BLOCKS:
			var ms := Game.now() - heard[i]
			var up := (3 if ms < 90 else 1) if ms >= 0 and ms < 180 and shown(i) < 4 else 0
			draw_texture_rect_region(sheet, Rect2(at(i) - 14, SILL + 2 - 34 - up, 28, 36), Rect2(shown(i) * 28, (i * 5) % 6 * 36, 28, 36))


class Reds extends Node2D:
	## Many rings at once, as one red area: where two of them meet it is no redder, and there is no line (reds.gdshader).
	const MOST := 64
	var at: Array[Vector2] = []
	var r := 26.0                                      # px over the ground
	var top := -10000.0                                # y: the floor ends there
	var fill := 0.0
	var landed_at := 0                                 # (drawn once behind the closed screen: a shader first used in the fight halts it)

	func _init() -> void:
		z_index = -1
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/reds.gdshader")

	func _ready() -> void:
		add_to_group("reds")

	func lies(those: Array, r_: float) -> void:
		at.assign(those.map(func(p: Vector2) -> Vector2: return p.round()))
		r = r_
		fill = 0.0
		landed_at = -1
		visible = not at.is_empty()

	func without(p: Vector2) -> void:
		at.erase(p.round())

	func land() -> void:
		landed_at = Game.now()

	func holds(p: Vector2) -> bool:
		## What it shows is what is hit.
		return p.y >= top and at.any(func(q: Vector2) -> bool: return ((p - q) / Vector2(1, Rampart.FLAT)).length_squared() <= r * r)

	func nearest(p: Vector2) -> Vector2:
		## The middle of the ring that strikes there.
		var best := p
		var least := INF
		for q in at:
			if q.distance_squared_to(p) < least:
				least = q.distance_squared_to(p)
				best = q
		return best

	func _process(_dt: float) -> void:
		if landed_at >= 0 and Game.now() - landed_at >= Boss.Marker.WHITE_MS or at.is_empty():
			visible = false
		if not visible:
			return
		var two := PackedVector4Array()
		two.resize(MOST / 2)
		for i in mini(MOST, at.size()):
			var v := two[i / 2]
			two[i / 2] = Vector4(at[i].x, at[i].y, v.z, v.w) if i % 2 == 0 else Vector4(v.x, v.y, at[i].x, at[i].y)
		material.set_shader_parameter("spots", two)
		material.set_shader_parameter("n", mini(MOST, at.size()))
		material.set_shader_parameter("r", r)
		material.set_shader_parameter("top", top)
		material.set_shader_parameter("fill", 1.0 if landed_at >= 0 else ceilf(fill * 4.0) / 4.0)
		material.set_shader_parameter("colour", Boss.Marker.WHITE if landed_at >= 0 else Boss.Marker.RED)
		queue_redraw()

	func _draw() -> void:
		if at.is_empty():
			draw_rect(Rect2(0, 0, 1, 1), Color.WHITE)
			return
		var box := Rect2(at[0], Vector2.ZERO)
		for p in at:
			box = box.expand(p)
		draw_rect(box.grow_individual(r + 2.0, ceilf(r * Rampart.FLAT) + 2.0, r + 2.0, ceilf(r * Rampart.FLAT) + 2.0), Color.WHITE)


class Sound extends Node2D:
	## It runs over the floor. Whoever is in its way is thrown back, unless he steps through it, or stands where it has a hole, or behind somebody at whom it breaks. A loud one bowls over his own men, too.
	const FROM := 10.0                                 # px, over the ground
	const BREAKS := 8                                  # at so many it can break
	var it: NightHerald
	var way := Vector2.RIGHT                           # over the ground: its middle,
	var wide := PI                                     # and so far it goes to either side
	var gap := 0.0                                     # there it has its hole (from `way` on),
	var half_gap := 0.0
	var fast := 160.0                                  # px a second
	var most := 118.0                                  # so far
	var move := "ring"
	var loud := false
	var kind := false                                  # one of ours: it does him no harm
	var born := Game.now()
	var past := false                                  # him
	var quiet: Array = []                              # [which way, so far to either side, behind which distance, who]

	static func out(it_: NightHerald, at: Vector2, move_: String) -> Sound:
		var s := Sound.new()
		s.it = it_
		s.position = at.round()
		s.move = move_
		s.z_index = -1
		s.add_to_group("sound")
		it_.get_parent().add_child(s)
		return s

	func _init() -> void:
		material = ShaderMaterial.new()
		material.shader = preload("res://shaders/sound.gdshader")

	func radius() -> float:
		return FROM + (Game.now() - born) / 1000.0 * fast

	func holds(p: Vector2, thick := 6.0) -> bool:
		var q := (p - position) / Vector2(1, Rampart.FLAT)
		return absf(q.length() - radius()) <= thick and reaches(q)

	func reaches(q: Vector2) -> bool:
		if wide < PI and (absf(way.angle_to(q)) > wide or half_gap > 0.0 and absf(angle_difference(way.angle() + gap, q.angle())) < half_gap):
			return false
		return not quiet.any(func(b: Array) -> bool: return q.length() > b[2] and absf(angle_difference(b[0], q.angle())) < b[1])

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		if radius() > most:
			queue_free()
			return
		var hero := Lesson.hero_of(self)
		if not kind:
			for f: Fighter in get_tree().get_nodes_in_group("fighters"):
				if quiet.size() < BREAKS and holds(f.position, 5.0) and not quiet.any(func(b: Array) -> bool: return b[3] == f):
					var q := (f.position - position) / Vector2(1, Rampart.FLAT)
					quiet.append([q.angle(), atan(15.0 / maxf(12.0, q.length())), q.length(), f])
					if move == "wave":
						f.thrown(position, 12.0)
		if hero and not past and not kind and is_instance_valid(it) and holds(hero.global_position):
			past = true                                # (through it, or thrown back by it: once)
			it.hurts(hero, move, position)
		if loud:
			for s: Soldier in get_tree().get_nodes_in_group("soldiers"):
				if holds(s.position):
					s.falls()

	func _process(_dt: float) -> void:
		for k in ["way", "wide", "gap", "half_gap", "most"]:
			material.set_shader_parameter(k, get(k))
		var breaks := PackedVector4Array()
		breaks.resize(BREAKS)
		for i in quiet.size():
			breaks[i] = Vector4(quiet[i][0], quiet[i][1], 0, 0)
		material.set_shader_parameter("quiet", breaks)
		material.set_shader_parameter("n", quiet.size())
		material.set_shader_parameter("radius", radius())
		material.set_shader_parameter("beat", Game.now() / 66 % 6 * 1.05)
		material.set_shader_parameter("ours", kind)
		queue_redraw()

	func _draw() -> void:
		var r := ceilf(radius()) + 3.0
		var top := -r * Rampart.FLAT if kind else maxf(-r * Rampart.FLAT, Rampart.EDGE - position.y)                  # (it runs over the floor, and not up the wall; but ours goes out over all of them)
		if top < r * Rampart.FLAT:
			draw_rect(Rect2(-r, top, r * 2.0, r * Rampart.FLAT - top), Color.WHITE)


class Order extends Node2D:
	## What he blows. A word at a time it comes out of the beak, and stands there; whole, it goes over the wall to them; broken off, it falls on the floor, and lies there in pieces.
	enum { STANDS, GOES, FALLS }
	const LETTER := 7                                  # px
	const SPACE := 5
	const LIES := 2600                                 # ms
	var words: Array = []
	var from := Vector2.ZERO                           # the beak
	var at: Array = []                                 # [which letter, where, of which word, which of that word]
	var since: Array[int] = []                         # each word
	var does := STANDS
	var when := 0
	var floor_ := 0.0
	var whispers := false
	var stays := 0                                     # ms, or for good
	var sheet := Game.tex(Rampart.SHEET % "word")

	static func of(parent: Node, words_: Array, beak: Vector2, to_right: bool) -> Order:
		var o := Order.new()
		o.words = words_
		o.from = beak
		var x := 0
		for w in words_.size():
			var i := 0
			for ch: String in words_[w]:
				if ch != " ":
					o.at.append([Rampart.LETTERS.find(ch), x, w, i])
					i += 1
				x += SPACE if ch == " " else LETTER
			x += SPACE
		x -= SPACE
		var left := beak.x + 6.0 if to_right else beak.x - 6.0 - x
		o.position = Vector2(clampf(left, Stage.LEFT + 5.0, Stage.RIGHT - 7.0 - x), clampf(beak.y + 5.0, 27.0, 270.0)).round()
		o.z_index = 16
		o.add_to_group("orders")
		parent.add_child(o)
		return o

	func says() -> void:
		## The next word.
		since.append(Game.now())

	func goes() -> void:
		if does == STANDS:
			does = GOES
			when = Game.now()

	func falls(floor_at: float) -> void:
		does = FALLS
		when = Game.now()
		floor_ = floor_at

	func _process(_dt: float) -> void:
		var ms := Game.now() - when
		if does == GOES and ms > 700 or does == FALLS and ms > LIES + 900 or does == STANDS and stays and since and Game.now() - since[-1] > stays:
			queue_free()
		if does == FALLS and ms > 760:
			z_index = -2
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for j in at.size():
			var l: Array = at[j]
			if int(l[2]) >= since.size():
				continue
			var ms: int = t - since[int(l[2])] - int(l[3]) * 24
			if ms < 0:
				continue
			var p := Vector2(l[1], 0)
			var row := 0 if ms < 166 and not whispers else 1
			if ms < 83 and not whispers:
				p = p.lerp(from - position, 0.45)
			elif ms < 166:
				p.y -= 2.0
			elif does == STANDS and not whispers and int(l[2]) == since.size() - 1 and ms < 560 and (ms / 60 + j) % 3 == 0:
				p.y -= 1.0                             # as long as it sounds
			if does == GOES:
				var u: int = t - when - j * 16
				if u > 0:
					p.y -= u * u * 0.0011
					p.x += (Stage.MIDDLE - position.x - p.x) * minf(0.3, u * 0.0006)
					row = 0
			elif does == FALLS:
				var u: float = maxf(0.0, t - when - int(absf(j * 29 % 7 - 3.0) * 22.0))
				var down: float = floor_ - position.y + 12.0 * Rampart.pick(j, 1) - 4.0
				var lands := sqrt(maxf(1.0, down) / 0.00042)
				var v := (Rampart.pick(j, 2) - 0.5) * 34.0
				if u < lands:
					p.y += 0.00042 * u * u
					p.x += v * u / lands
				else:
					var b := clampf((u - lands) / 200.0, 0.0, 1.0)                           # it hops once
					p.y += down - 6.0 * 4.0 * b * (1.0 - b)
					p.x += v + v * 0.2 * b
					row = 2
				if t - when > LIES + j * 30 and (t - when) / 60 % 2 == 0:
					continue
			draw_texture_rect_region(sheet, Rect2(p.round(), Vector2(10, 12)), Rect2(int(l[0]) * 10, row * 12, 10, 12))


class Soldier extends Actor:
	## One of the black army, on the wall. One blow fells him. He stands in his file, and what he waits for is a word.
	enum { WAITS, CLIMBS, JUMPS, RUNS, STANDS, STEPS, DRAWS, SWINGS, LEAPS, DROPS, FALLEN }
	const READY := [RUNS, STANDS, STEPS, DRAWS, SWINGS]                                      # over the wall, and on his feet
	const FAST := 107.0                                # px a second
	const LIES := 700                                  # ms, before he is ink again
	const GOES := 185                                  # ms: a step
	var it: NightHerald
	var does := WAITS
	var since := Game.now()
	var spot := Vector2.ZERO
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var long := 480                                    # ms: a leap,
	var top := 26.0                                    # px: and so high
	var up_ := 0.0                                     # he is so high now
	var late := 0
	var falls_at := 0
	var told := false                                  # he will leap
	var by: Fighter                                    # who goes for him

	static func climbs(it_: NightHerald, x: float, spot_: Vector2, late_: int) -> Soldier:
		var s := Soldier.new()
		s.it = it_
		s.position = Vector2(x, Rampart.SILL + 26.0)
		s.spot = spot_
		s.late = late_
		s.add_to_group("soldiers")
		it_.get_parent().add_child(s)
		return s

	static func flies(it_: NightHerald, x: float, to_: Vector2, long_: int, top_: float) -> Soldier:
		## Over the wall in one leap, from far out.
		var s := climbs(it_, x, to_, 0)
		s.position.y = 66.0
		s.z_index = -8
		s.leaps(to_, long_, top_)
		return s

	func _ready() -> void:
		make_sprite(Game.tex(Rampart.SHEET % "soldier"), Vector2i(38, 38), Vector2i(19, 30), Vector2i(11, 4))
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 7.0
		dir = 2
		_drawn()

	func _does(what: int) -> void:
		does = what
		since = Game.now()
		if what in READY or what == LEAPS:
			if not is_in_group("foe"):
				add_to_group("foe")
		elif is_in_group("foe"):
			remove_from_group("foe")

	func over() -> bool:
		return does in READY and not is_queued_for_deletion()

	func waits() -> bool:
		## And nobody has told him anything.
		return over() and does in [RUNS, STANDS] and not falls_at and not told

	func behind() -> bool:
		## He comes flying, and is still beyond the parapet.
		return does == LEAPS and from.y < Rampart.EDGE and float(Game.now() - since) / long < 0.16

	func looks(at: Vector2) -> void:
		dir = Actor.dir8((at - position) / Vector2(1, Rampart.FLAT))

	func steps(to_: Vector2, at: Vector2) -> void:
		from = position
		to = to_
		looks(at)
		_does(STEPS)

	func leaps(to_: Vector2, long_: int, top_: float) -> void:
		from = position
		to = to_
		long = long_
		top = top_
		told = false
		looks(to)
		_does(LEAPS)

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if not (does in READY or does == LEAPS and up_ < 16.0):
			return
		var by_ := (position - at).normalized() * 9.0
		falls()
		position = (position + Vector2(by_.x, by_.y * Rampart.FLAT)).clamp(Rampart.ON.position, Rampart.ON.end).round()
		flash_until = Game.now() + 50

	func falls(late_ := 0) -> void:
		## On his face. (Not he who is still behind the wall: with the ladder.)
		if does in [FALLEN, DROPS] or late_ and falls_at:
			return
		if late_:
			falls_at = Game.now() + late_
			return
		if does in [WAITS, CLIMBS] or behind():
			calls_off()
			return
		for r: Spears in get_tree().get_nodes_in_group("spears"):
			r.loses(self)
		_does(DROPS if up_ > 6.0 else FALLEN)
		dead = true

	func calls_off() -> void:
		dead = true
		queue_free()

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if falls_at and t >= falls_at:
			falls_at = 0
			falls()
			if is_queued_for_deletion():
				return
		var hero := Lesson.hero_of(self)
		var ms := t - since
		match does:
			WAITS:
				if ms >= late:
					z_index = -8                       # behind the parapet
					_does(CLIMBS)
			CLIMBS:
				var k := clampf(ms / 300.0, 0.0, 1.0)
				position.y = roundf(lerpf(Rampart.SILL + 26.0, Rampart.SILL + 3.0, k))
				if k >= 1.0:
					z_index = 0
					from = position
					_does(JUMPS)
			JUMPS:
				var k := clampf(ms / 320.0, 0.0, 1.0)
				position.y = roundf(lerpf(from.y, 104.0, k))
				up_ = 56.0 * k * (1.0 - k)
				if k >= 1.0:
					up_ = 0.0
					_does(RUNS)
			RUNS:
				var way := spot - position
				if way.length() < FAST * dt + 0.5:
					position = spot
					_does(STANDS)
				else:
					position += way.normalized() * Vector2(1, 0.85) * FAST * dt
					dir = Actor.dir8(way)
			STANDS:
				if hero and ms / 400 != (ms - int(dt * 1000.0)) / 400:
					looks(hero.global_position)
			STEPS:
				var k := clampf(float(ms) / GOES, 0.0, 1.0)
				position = from.lerp(to, k)
				if k >= 1.0:
					_does(DRAWS)
			SWINGS:
				if ms >= 300:
					_does(RUNS)
			LEAPS:
				var k := clampf(float(ms) / long, 0.0, 1.0)
				z_index = -8 if behind() else 0
				position = from.lerp(to, k)
				up_ = 4.0 * top * k * (1.0 - k)
				if k >= 1.0:
					up_ = 0.0
					_does(FALLEN)
					dead = true
			DROPS:
				up_ = maxf(0.0, up_ - 420.0 * dt)
				if up_ == 0.0:
					_does(FALLEN)
			FALLEN:
				if ms >= LIES + Rampart.STEP * 3:
					queue_free()
		_drawn()

	func _drawn() -> void:
		update_hit_reactions()
		var ms := Game.now() - since
		var i := 2 + ms / Rampart.STEP % 4
		var seen := dir
		match does:
			STANDS:
				i = (ms + absi(int(spot.x)) * 7) / 420 % 2
			JUMPS:
				i = 6 + mini(2, ms / 110)
			LEAPS:
				i = 6 + mini(2, ms * 3 / long)
			DROPS:
				i = 8
			DRAWS:
				i = 15 if ms < 110 else 16
			SWINGS:
				i = 17
				seen = (dir + 2 * mini(3, ms / 75)) % 8                                      # (round he goes with it)
			FALLEN:
				i = 9 + mini(2, ms / 83) if ms < LIES else mini(14, 12 + (ms - LIES) / 83)
		set_frame(seen, i)
		sprite.position.y = -roundf(up_)
		visible = does != WAITS
		shadow.visible = not (does in [WAITS, CLIMBS] or does == FALLEN and ms >= LIES or behind())


class Ladder extends Actor:
	## It comes up against the wall in one of the gaps, and so many climb up it; whoever strikes at the parapet there pushes it off, and those who are still on it with it.
	enum { HITS, STANDS, GOES }
	const FIRST := 480                                 # ms
	const NEXT := 255
	var it: NightHerald
	var does := HITS
	var since := Game.now()
	var stretch := 0
	var men: Array = []
	var stays := 2000                                  # ms
	var by: Fighter                                    # who goes for it

	static func up_at(it_: NightHerald, stretch_: int, x: float, spots: Array) -> Ladder:
		var l := Ladder.new()
		l.it = it_
		l.stretch = stretch_
		l.position = Vector2(x, Rampart.SILL)
		l.stays = FIRST + NEXT * spots.size() + 300
		l.add_to_group("ladders")
		it_.get_parent().add_child(l)
		for i in spots.size():
			l.men.append(Soldier.climbs(it_, x, spots[i], FIRST + NEXT * i))
		return l

	func _ready() -> void:
		sprite = Rampart.picture("ladder", Vector2i(24, 44), Vector2i(12, 16))
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = FLASH
		add_child(sprite)
		collision_layer = 0
		collision_mask = 0
		z_index = -8
		thing = true
		high = 16.0
		add_to_group("foe")
		Game.shake(1, 100)

	func nearest(from: Vector2) -> Vector2:
		## He reaches over the parapet.
		return Vector2(clampf(from.x, position.x - 8.0, position.x + 8.0), Rampart.EDGE + 2.0)

	func take_hit(_dmg: int, _at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if does != GOES:
			flash_until = Game.now() + 50
			goes(true)

	func goes(pushed := false) -> void:
		if does == GOES:
			return
		does = GOES
		since = Game.now()
		dead = true
		if pushed:
			Game.shake(2, 160)
			for s in men:
				if is_instance_valid(s) and s.does in [Soldier.WAITS, Soldier.CLIMBS]:
					s.calls_off()

	func calls_off() -> void:
		goes(true)

	func _physics_process(_dt: float) -> void:
		update_hit_reactions()
		var ms := Game.now() - since
		match does:
			HITS:
				sprite.frame = ms / Rampart.STEP
				if ms >= Rampart.STEP * 2:
					does = STANDS
					sprite.frame = 2
			STANDS:
				if ms >= stays:
					goes()
			GOES:
				sprite.frame = mini(6, 3 + ms / 100)
				if ms >= 400:
					queue_free()


class Spears extends Node2D:
	## Fall To: all who stand in rank take a step towards him, draw back and swing their spears round, all at once; and again.
	const R := 34.0                                    # px over the ground: a spear goes round so far out,
	const FAR := 18.0                                  # after a step
	var it: NightHerald
	var times := 2
	var warns := 600                                   # ms
	var men: Array = []
	var red := Reds.new()
	var swings := false
	var since := Game.now()

	static func all(it_: NightHerald, many: Array) -> Spears:
		var o := Spears.new()
		o.it = it_
		o.times = many[0]
		o.warns = many[1]
		o.add_to_group("spears")
		it_.get_parent().add_child(o)
		o.add_child(o.red)
		o._steps()
		return o

	func _steps() -> void:
		var hero := Lesson.hero_of(self)
		var those := get_tree().get_nodes_in_group("soldiers").filter(func(s: Soldier) -> bool: return s.waits())
		if those.is_empty() or hero == null:
			queue_free()
			return
		var at := hero.global_position
		var goals: Array = those.map(func(s: Soldier) -> Vector2:
			var way := (at - s.position) / Vector2(1, Rampart.FLAT)
			return (s.position + way.normalized() * clampf(way.length() - 22.0, 0.0, FAR) * Vector2(1, Rampart.FLAT)).clamp(Rampart.ON.position, Rampart.ON.end))
		var best := Vector2.INF                        # there is always a place, near him, where no spear goes round: whoever would close the last one hasn't heard
		var least := INF
		for r: float in [0.0, 14.0, 24.0, 34.0, 44.0]:
			for i in 16 if r else 1:
				var p := at + Vector2.from_angle(i * PI / 8.0) * r
				if not Rect2(Stage.LEFT + 12, 102, Stage.BROAD - 24, 192).has_point(p):
					continue
				var bad := goals.filter(func(q: Vector2) -> bool: return Lesson.far(p, q) <= R + 6.0).size() * 100.0 + r
				if bad < least:
					least = bad
					best = p
		men.clear()
		for i in those.size():
			if Lesson.far(best, goals[i]) > R + 6.0:
				those[i].steps(goals[i], at)
				men.append(those[i])
		if men.is_empty():
			queue_free()
			return
		red.lies(men.map(func(s: Soldier) -> Vector2: return s.to), R)
		swings = false
		since = Game.now()
		times -= 1

	func loses(s: Soldier) -> void:
		## Whoever is felled takes his ring with him.
		if not swings and s in men:
			men.erase(s)
			red.without(s.to)

	func calls_off() -> void:
		for s in men:
			if is_instance_valid(s) and s.does in [Soldier.STEPS, Soldier.DRAWS]:
				s._does(Soldier.RUNS)
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		if swings:
			if ms >= 330:
				if times > 0:
					_steps()
				else:
					queue_free()
			return
		red.fill = clampf(float(ms) / (Soldier.GOES + warns), 0.0, 1.0)
		if ms < Soldier.GOES + warns:
			return
		swings = true
		since = Game.now()
		red.land()
		if men.is_empty():
			return
		Game.shake(3, 180)
		var hero := Lesson.hero_of(self)
		var by: Soldier = men[0]
		for s: Soldier in men:
			s._does(Soldier.SWINGS)
			Once.plays(get_parent(), "whirl", Vector2i(76, 56), Vector2i(38, 40), s.position, 75)
			if hero and s.position.distance_to(hero.global_position) < by.position.distance_to(hero.global_position):
				by = s
		it.strikes("spear", red.holds, by.position)


class Wave extends Node2D:
	## Fall On Him: eight of them come down in the same moment, one on Lio, and seven all round him. Whoever stands in rank near there leaps; the others come over the wall, from far out.
	const R := 26.0                                    # px over the ground: round each of them,
	const ROUND := 66.0                                # and so far round Lio the seven
	const HIGH := 100.0                                # px: so high over the wall they come
	var it: NightHerald
	var spots: Array[Vector2] = []
	var jobs: Array = []                               # [where to, who, when he sets off]
	var red := Reds.new()
	var born := Game.now()
	var lands := 0

	static func comes(it_: NightHerald, warns: int) -> Wave:
		var w := Wave.new()
		w.it = it_
		w.lands = w.born + warns
		w.add_to_group("waves")
		it_.get_parent().add_child(w)
		w.add_child(w.red)
		w._picks(Lesson.hero_of(w), warns)
		return w

	func _picks(hero: Hero, warns: int) -> void:
		var at := (hero.global_position + hero.velocity.limit_length(76.0) * 0.11).clamp(Rampart.ON.position, Rampart.ON.end)
		spots.append(at)
		var a0 := randf() * TAU / 7.0
		for i in 7:
			var p := at + Lesson.toward(a0 + i * TAU / 7.0) * ROUND
			if Rampart.ON.has_point(p):
				spots.append(p)
		for i in 200:                                  # (at the edge of the wall there is less room round him: those come down further in)
			if spots.size() >= 8:
				break
			var p := at + Lesson.toward(randf() * TAU) * (60.0 + 140.0 * randf())
			if Rampart.ON.has_point(p) and spots.all(func(q: Vector2) -> bool: return Lesson.far(p, q) >= 48.0):
				spots.append(p)
		red.lies(spots, R)
		var those := get_tree().get_nodes_in_group("soldiers").filter(func(s: Soldier) -> bool: return s.waits())
		for to in spots:
			var best: Soldier = null
			var least := 170.0
			for s: Soldier in those:
				var d := Lesson.far(s.position, to)
				if d < least and d > 30.0 and not s.told:
					least = d
					best = s
			if best:
				best.told = true
			jobs.append([to.round(), best, lands - (clampi(int(340.0 + 1.95 * least), 400, 675) if best else mini(warns, 760))])

	func calls_off() -> void:
		for j: Array in jobs:
			if is_instance_valid(j[1]):
				j[1].told = false
		queue_free()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if red.landed_at >= 0:
			if t - red.landed_at >= Boss.Marker.WHITE_MS:
				queue_free()
			return
		red.fill = float(t - born) / (lands - born)
		for j: Array in jobs.duplicate():
			if t < int(j[2]):
				continue
			jobs.erase(j)
			var long := lands - t
			var s: Variant = j[1]
			if is_instance_valid(s) and s.over() and not s.falls_at:
				s.leaps(j[0], long, 24.0 + long / 34.0)
			else:                                      # (and if somebody has felled him, another one comes)
				Soldier.flies(it, clampf(j[0].x + (randf() - 0.5) * 120.0, Stage.LEFT + 6.0, Stage.RIGHT - 6.0), j[0], maxi(360, long), HIGH + 26.0 * randf())
		if t < lands:
			return
		red.land()
		Game.shake(4, 200)
		var hero := Lesson.hero_of(self)
		var by := spots[0]
		for p in spots:
			Once.plays(get_parent(), "stomp", Vector2i(64, 48), Vector2i(32, 32), p, 70)
			if hero and p.distance_to(hero.global_position) < by.distance_to(hero.global_position):
				by = p
		it.strikes("leap", red.holds, by)


class Rain extends Node2D:
	## Arrows, on every other square of the floor; the next time on the others. None where somebody of ours holds the wall.
	const ROWS := [113, 154, 195, 236, 277]
	const HALF := Vector2(37, 19)                      # what it shows is what is hit
	const FALLS := 150                                 # ms
	const STICKS := 617
	var it: NightHerald
	var born := Game.now()
	var volleys := 5
	var warns := 600                                   # ms
	var every := 606
	var odd := 0
	var hit := {}                                      # those that have come down
	var feet := {}                                     # where each arrow sticks
	var marks := Game.tex(Rampart.SHEET % "mark")
	var arrows := Game.tex(Rampart.SHEET % "arrow")

	static func over(it_: NightHerald, many: Array) -> Rain:
		var r := Rain.new()
		r.it = it_
		r.volleys = many[0]
		r.warns = many[1]
		r.every = many[2]
		r.odd = randi() % 2
		r.z_index = -1
		r.add_to_group("rain")
		it_.get_parent().add_child(r)
		var up := Node2D.new()                         # (the arrows are over whoever stands there)
		up.z_index = 13
		r.add_child(up)
		up.draw.connect(r._arrows.bind(up))
		return r

	func squares(v: int) -> Array:
		if hit.has(v):
			return hit[v]
		var out := []
		for c in range(-1, Rampart.MANY + 1):
			if is_instance_valid(it) and it.held[clampi(c, 0, Rampart.MANY - 1)]:
				continue
			for r in ROWS.size():
				if (c + r + v + odd + 8) % 2 == 0:
					out.append(Vector2(Rampart.x_of(c), ROWS[r]))
		return out

	static func holds(at: Vector2, p: Vector2) -> bool:
		## A square with round corners.
		var q := ((p - at) / HALF).abs()
		return pow(q.x, 5.0) + pow(q.y, 5.0) <= 1.0

	func warned() -> Array:
		## What is still to come down: [how soon, 0 to 1, where].
		var ms := Game.now() - born
		return range(volleys).filter(func(v: int) -> bool: return not hit.has(v) and ms >= v * every).map(func(v: int) -> Array: return [clampf(float(ms - v * every) / warns, 0.0, 1.0), squares(v)])

	func ends() -> int:
		return every * (volleys - 1) + warns + STICKS + 260

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		for v in volleys:
			if hit.has(v) or ms < v * every + warns:
				continue
			hit[v] = squares(v)
			Game.shake(2, 110)
			var hero := Lesson.hero_of(self)
			var there := func(p: Vector2) -> bool: return hit[v].any(func(at: Vector2) -> bool: return holds(at, p))
			if hero:
				it.strikes("rain", there, hero.global_position + Vector2(0, -8))
			for s: Soldier in get_tree().get_nodes_in_group("soldiers"):           # (nobody has told them to step aside)
				if s.over() and there.call(s.position):
					s.falls()
		if ms > ends():
			queue_free()

	func _process(_dt: float) -> void:
		queue_redraw()
		get_child(0).queue_redraw()

	func _draw() -> void:
		var ms := Game.now() - born
		for v in volleys:
			var u := ms - v * every
			if u < 0 or u > warns + 70:
				continue
			var i := 4 if u >= warns else clampi(u * 4 / warns, 0, 3)
			for at: Vector2 in squares(v):
				draw_texture_rect_region(marks, Rect2(at - Vector2(38, 20), Vector2(76, 40)), Rect2(i * 76, 0, 76, 40))

	func _nine(at: Vector2, v: int) -> PackedVector2Array:
		var key := Vector3i(int(at.x), int(at.y), v)
		if not feet.has(key):
			var out := PackedVector2Array()
			for n in 9:
				out.append((at + Vector2((n % 3 - 1) * 23.0 + 14.0 * Rampart.pick(key.x + n, key.y + v) - 7.0, (n / 3 - 1) * 12.0 + 8.0 * Rampart.pick(key.y + n, key.x - v) - 4.0)).round())
			feet[key] = out
		return feet[key]

	func _arrows(up: Node2D) -> void:
		var ms := Game.now() - born
		for v in volleys:
			var u := ms - v * every - warns
			if u < -FALLS or u > STICKS + 170:
				continue
			var i := (-u / 40) & 1 if u < 0 else 2 if u <= STICKS else 3 + int(u > STICKS + 85)
			var high := roundf(u * 0.95) if u < 0 else 0.0
			for at: Vector2 in squares(v):
				for a in _nine(at, v):
					up.draw_texture_rect_region(arrows, Rect2(a + Vector2(-5, high - 23.0), Vector2(10, 26)), Rect2(i * 10, 0, 10, 26))


class Gate extends Node2D:
	## A portcullis, as wide as the wall-walk. It comes down where its teeth have been marked, and goes up again; but the last one stays, and nobody gets through it, not even he.
	const DROPS := 166                                 # ms
	const RISES := 560
	const HOLDS := 260
	var it: NightHerald
	var stays := false
	var fell := -1
	var goes := -1
	var born := Game.now()
	var bars := Rampart.picture("gate", Vector2i(Stage.BROAD, 74), Vector2i(Stage.BROAD / 2, 72))
	var body := StaticBody2D.new()

	static func drops(it_: NightHerald, y: float, stays_: bool) -> Gate:
		var g := Gate.new()
		g.it = it_
		g.stays = stays_
		g.position = Vector2(Stage.MIDDLE, roundf(y))
		g.add_to_group("gates")
		it_.get_parent().add_child(g)
		return g

	func _ready() -> void:
		add_child(bars)
		var s := CollisionShape2D.new()
		s.shape = RectangleShape2D.new()
		s.shape.size = Vector2(Stage.BROAD + 20, 6)
		s.position.y = -3.0
		body.collision_layer = 0
		body.collision_mask = 0
		body.add_child(s)
		add_child(body)
		_process(0.0)

	func shuts() -> bool:
		return stays and fell >= 0 and goes < 0

	func lifts() -> void:
		if goes < 0:
			goes = Game.now()
			body.collision_layer = 0

	func calls_off() -> void:
		if fell < 0:
			queue_free()
		lifts()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if fell >= 0 or goes >= 0:
			if fell >= 0 and not stays and t - fell >= HOLDS:
				lifts()
			return
		if t - born < DROPS:
			return
		fell = t
		body.collision_layer = Actor.WALLS if stays else 0
		Game.shake(7, 380)
		for x in range(Stage.LEFT + 20, Stage.RIGHT, 40):
			Once.plays(get_parent(), "crash", Vector2i(40, 26), Vector2i(20, 22), Vector2(x, position.y + 1.0), 70)
		for i in Stage.BROAD / 20:                     # and to either side of it the flagstones fly out of their beds
			Once.plays(get_parent(), "flag", Vector2i(36, 48), Vector2i(18, 38), Vector2(Stage.LEFT + 10 + 20 * i + randi_range(-5, 5), position.y + (-15.0 if i % 2 else 16.0)), 62, i / 2 % 2, randi_range(0, 60))
		it.gate_is_down(self)

	func _process(_dt: float) -> void:
		var high := position.y + 56.0                  # px: so far up it is out of sight
		var k := clampf(float(Game.now() - born) / DROPS, 0.0, 1.0)
		var up := high * (1.0 - k * k)
		if goes >= 0:
			k = float(Game.now() - goes) / RISES
			up = high * k * k
			if k >= 1.0:
				queue_free()
		bars.position.y = -roundf(up)


class Night extends Node2D:
	## A piece of the night. It comes down like a sheet; who is under it is a bump with a light in it, and it is thin: three blows.
	enum { FALLS, LIES, OPENS }
	const HALF := Vector2(84, 50)
	var it: NightHerald
	var does := FALLS
	var since := Game.now()
	var cloth := Rampart.picture("night", Vector2i(184, 152), Vector2i(92, 92))

	static func comes(it_: NightHerald, at: Vector2) -> Night:
		var n := Night.new()
		n.it = it_
		n.position = at.round()
		n.z_index = 14
		n.add_to_group("night")
		it_.get_parent().add_child(n)
		return n

	func _ready() -> void:
		add_child(cloth)

	func holds(p: Vector2, in_ := 1.0) -> bool:
		return ((p - position) / (HALF * in_)).length() <= 1.0

	func opens() -> void:
		if does != OPENS:
			does = OPENS
			since = Game.now()
			z_index = -2

	func calls_off() -> void:
		opens()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - since
		match does:
			FALLS:
				if ms >= Rampart.STEP * 3:
					does = LIES
					since = Game.now()
					z_index = -2
					it.night_lies(self)
			LIES:
				if ms > 900 and it.night != self:
					opens()
			OPENS:
				if ms >= Rampart.STEP * 4:
					queue_free()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		cloth.frame = mini(2, ms / Rampart.STEP) if does == FALLS else 3 + ms / 170 % 4 if does == LIES else mini(10, 7 + ms / Rampart.STEP)


# ---- who comes. Two at a time: one holds the wall, the other fights

class Friend extends Node2D:
	## Up to the parapet, and there he stays, and throws burning brands over it.
	const FAST := 188.0                                # px a second
	var it: NightHerald
	var entry: Dictionary
	var there := -1
	var throws := 0
	var body := Sprite2D.new()

	func _ready() -> void:
		Rampart.wears(body, entry)
		add_child(Actor.make_shadow(Vector2i(19, 5)))
		add_child(body)
		_process(0.0)

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if there >= 0:
			if t >= throws and is_instance_valid(it) and not it.ending:
				throws = t + randi_range(1700, 2400)
				Brand.thrown(it, position + Vector2(5, -26))
			return
		position.y = move_toward(position.y, Rampart.POST, FAST * dt)
		for s: Soldier in get_tree().get_nodes_in_group("soldiers"):               # he doesn't go round anybody
			if s.over() and absf(s.position.x - position.x) < 13.0 and absf(s.position.y - position.y) < 9.0:
				s.falls()
		if position.y == Rampart.POST:
			there = t
			throws = t + 700

	func _process(_dt: float) -> void:
		var a: Array = entry["anims"]["idle"]
		if there < 0:
			a = entry["anims"].get("run", entry["anims"].get("walk", a))
		var ms := 60 if there < 0 else int(a[2])
		var left := throws - Game.now()
		body.frame = (int(a[0]) + maxi(0, entry["dirs"].find("up"))) * body.hframes + Game.now() / ms % int(a[1])
		body.position.y = -2.0 if there >= 0 and (left > 1580 or left < 120) else 0.0


class Brand extends Sprite2D:
	## Over the wall it goes, and down among those who stand there with their ladders.
	const LONG := 700                                  # ms
	const BURNS := [1, 2, 3, 4, 5, 6, 7, 3, 2, 1]
	var it: NightHerald
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var born := Game.now()
	var burns := -1

	static func thrown(it_: NightHerald, at: Vector2) -> Brand:
		var b := Brand.new()
		Rampart.dress(b, "brand", Vector2i(14, 14), Vector2i(7, 7))
		b.it = it_
		b.from = at
		b.to = Vector2(clampf(at.x + randf_range(-55.0, 55.0), Stage.LEFT + 6.0, Stage.RIGHT - 6.0), randf_range(48.0, 58.0)).round()
		b.position = at.round()
		b.z_index = 13
		b.add_to_group("brands")
		it_.get_parent().add_child(b)
		return b

	func _process(_dt: float) -> void:
		var t := Game.now()
		if burns >= 0:
			var i := (t - burns) / Rampart.STEP
			if i >= BURNS.size():
				queue_free()
			else:
				frame = BURNS[i]
			return
		var k := clampf(float(t - born) / LONG, 0.0, 1.0)
		frame = (t - born) / 60 % 8
		position = (from.lerp(to, k) + Vector2(0, -176.0 * k * (1.0 - k))).round()
		if k > 0.52:
			z_index = -8                               # behind the parapet
		if k >= 1.0:
			burns = t
			frame = 0
			Rampart.dress(self, "fire", Vector2i(26, 38), Vector2i(13, 30))
			frame = BURNS[0]
			if is_instance_valid(it):
				it.wall.host.topples(to.x, 34.0)


class Fighter extends Node2D:
	## At Lio's side. He fells whoever stands in rank, pushes ladders off, and goes for the Herald as long as he is open. What strikes him only throws him back; and a sound breaks at him (Sound).
	enum { RUNS, STRIKES, THROWN }
	const HURRIES := 101.0                             # px a second
	const FAR_ONES := ["Ithiel", "Coralie", "Bramble"]
	var it: NightHerald
	var entry: Dictionary
	var stretch := 0
	var does := RUNS
	var since := Game.now()
	var did := false
	var prey: Variant = null                           # whom he goes for
	var way := "up"
	var aim := Vector2.UP                              # over the ground
	var from := Vector2.ZERO
	var back := Vector2.ZERO
	var moves := true
	var flees := Vector2.INF
	var reach := 21.0                                  # px over the ground
	var body := Sprite2D.new()
	var halo := Rampart.picture("halo", Vector2i(30, 16), Vector2i(15, 8))

	func _ready() -> void:
		reach = 30.0 if entry["name"] in FAR_ONES else 21.0
		Rampart.wears(body, entry)
		halo.z_index = -1
		add_child(Actor.make_shadow(Vector2i(19, 5)))
		add_child(halo)
		add_child(body)
		add_to_group("fighters")
		_process(0.0)

	func _does(what: int) -> void:
		does = what
		since = Game.now()
		did = false

	func lets() -> void:
		if is_instance_valid(prey) and prey is Actor and prey != it and prey.by == self:
			prey.by = null
		prey = null

	func thrown(at: Vector2, much := 26.0) -> void:
		if does == THROWN and Game.now() - since < 700 or it.ending:
			return
		var q := ((position - at) / Vector2(1, Rampart.FLAT)).normalized()
		from = position
		back = (position + (q if q else Vector2.RIGHT) * much * Vector2(1, Rampart.FLAT)).clamp(Rampart.ON.position, Rampart.ON.end)
		way = side(-q)
		lets()
		_does(THROWN)

	static func side(to: Vector2) -> String:
		return ("left" if to.x < 0.0 else "right") if absf(to.x) > absf(to.y) * 1.1 else "up" if to.y < 0.0 else "down"

	func may(p: Vector2) -> bool:
		## Or there is a gate between them.
		return not it.shut() or (p.y < it.gate.position.y) == (position.y < it.gate.position.y)

	func lives(p: Variant) -> bool:
		if p == null or not is_instance_valid(p) or p.is_queued_for_deletion():
			return false
		if p == it:
			return it.is_open()
		return p.over() if p is Soldier else p.does != Ladder.GOES

	func _picks() -> void:
		## The Herald himself, if he is open; or whoever is nearest to him and to his stretch of the wall, and whom nobody else goes for.
		lets()
		if lives(it) and may(it.global_position):
			prey = it
			return
		var least := INF
		for o: Actor in get_tree().get_nodes_in_group("soldiers") + get_tree().get_nodes_in_group("ladders"):
			var at := o.nearest(position)
			if not lives(o) or not may(at) or is_instance_valid(o.by) and o.by != self and o.by.prey == o:
				continue
			var d := Lesson.far(position, at) + 0.3 * absf(at.x - Rampart.x_of(stretch)) + (24.0 if o is Ladder else 0.0)
			if d < least:
				least = d
				prey = o
		if prey:
			prey.by = self

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		var hero := Lesson.hero_of(self)
		moves = false
		if hero == null or not is_instance_valid(it):
			return
		if does == THROWN:
			position = from.lerp(back, 1.0 - pow(1.0 - clampf(ms / 340.0, 0.0, 1.0), 2.0))
			if ms >= 420:
				_does(RUNS)
			return
		if does == STRIKES:
			if not did and ms >= 320:
				did = true
				_lands()
			if ms >= 560:
				_does(RUNS)
			return
		var beat := Engine.get_physics_frames() + stretch * 3
		if beat % 18 == 0 or prey != null and not lives(prey):                               # (each of them in another moment)
			_picks()
		if beat % 5 == 0 and not it.ending and (flees == Vector2.INF or beat % 15 == 0):
			var red: Array = it.dangers()
			flees = it.way_out(position, red) if it.red_at(position, red) else Vector2.INF
		var goal := hero.global_position + Lesson.toward(deg_to_rad(30.0 + 60.0 * stretch)) * 52.0
		var near := 5.0
		if it.ending:
			var a := PI * (1.0 - stretch / 5.0)
			goal = Vector2(Stage.MIDDLE, 160) + Vector2.from_angle(a) * 74.0 * Vector2(1, Rampart.FLAT)
			if Lesson.far(goal, hero.global_position) < 30.0:
				goal.x = hero.global_position.x + (-26.0 if goal.x < hero.global_position.x else 26.0)
		elif flees != Vector2.INF:
			goal = flees
		elif prey:
			goal = prey.nearest(position)
			near = reach + (6.0 if prey == it else 0.0)
		goal = goal.clamp(Rampart.ON.position, Rampart.ON.end)
		if Lesson.far(position, goal) <= near:
			if it.ending:
				way = side(it.global_position - position)
			elif flees != Vector2.INF:
				flees = Vector2.INF
			elif prey:
				aim = ((prey.nearest(position) - position) / Vector2(1, Rampart.FLAT)).normalized()
				way = side(prey.nearest(position) - position)
				_does(STRIKES)
			else:
				way = side(hero.global_position - position)
			return
		var by := (goal - position).normalized()
		var next := position + by * HURRIES * (1.5 if it.ending or flees != Vector2.INF else 1.0) * dt
		for f: Fighter in get_tree().get_nodes_in_group("fighters"):                         # (not two of them in one place)
			var q := Lesson.far(next, f.position)
			if f != self and q < 17.0 and q > 0.1:
				next += (next - f.position) / q * Vector2(36, 24) * dt
		if it.shut() and (next.y < it.gate.position.y) != (position.y < it.gate.position.y):
			next.y = position.y
		position = Vector2(clampf(next.x, Rampart.ON.position.x, Rampart.ON.end.x), next.y if position.y > Rampart.ON.end.y else clampf(next.y, Rampart.ON.position.y, Rampart.ON.end.y))
		moves = true
		way = side(by)

	func _lands() -> void:
		## It meets all who stand there.
		var at := position + aim * reach * 0.8 * Vector2(1, Rampart.FLAT)
		if prey == it and lives(it) and Lesson.far(it.global_position, position) < reach + 26.0:
			it.struck_by(self)
		for s: Soldier in get_tree().get_nodes_in_group("soldiers"):
			if s.over() and Lesson.far(s.position, at) <= 26.0:
				s.take_hit(0, position, {})
		for l: Ladder in get_tree().get_nodes_in_group("ladders"):
			if l.does != Ladder.GOES and Lesson.far(l.nearest(position), at) <= 26.0:
				l.take_hit(0, position, {})

	func _process(_dt: float) -> void:
		var t := Game.now()
		var ms := t - since
		var act := "hurt" if does == THROWN else "attack" if does == STRIKES else "run" if moves else "idle"
		var a: Array = entry["anims"][act]
		var i := ms / 110 % 2 if act == "hurt" else mini(int(a[1]) - 1, ms / int(a[2])) if act == "attack" else (t + stretch * 97) / (75 if act == "run" else int(a[2])) % int(a[1])
		body.frame = (int(a[0]) + maxi(0, entry["dirs"].find(way))) * body.hframes + i
		halo.frame = stretch * 2 + t / 260 % 2


static func wears(body: Sprite2D, entry: Dictionary) -> void:
	body.texture = Game.tex(entry["sheet"])
	body.hframes = body.texture.get_width() / int(entry["frame"][0])
	body.vframes = body.texture.get_height() / int(entry["frame"][1])
	body.centered = false
	body.offset = -Vector2(entry["anchor"][0], entry["anchor"][1])


class Pair extends Node2D:
	## Two who have come. With them there is a fire on the parapet and a flag, and nothing gets over the wall there, and no arrow comes down behind them.
	var it: NightHerald
	var stretch := 0
	var holds := Friend.new()
	var fights := Fighter.new()
	var up := -1                                       # since then the wall is held
	var fire := Rampart.picture("fire", Vector2i(26, 38), Vector2i(13, 36))
	var flag := Rampart.picture("pennant", Vector2i(22, 34), Vector2i(3, 32))
	var flares := -100000

	static func comes(it_: NightHerald, stretch_: int) -> Pair:
		var p := Pair.new()
		p.it = it_
		p.stretch = stretch_
		p.position = Vector2(Rampart.x_of(stretch_), Rampart.SILL + 1.0)
		p.z_index = -5                                 # on the parapet, behind him
		p.add_to_group("pairs")
		it_.get_parent().add_child(p)
		return p

	func _ready() -> void:
		holds.entry = Rampart.who_is(Rampart.PAIRS[stretch][1])
		fights.entry = Rampart.who_is(Rampart.PAIRS[stretch][0])
		fights.stretch = stretch
		for f: Node2D in [holds, fights]:
			f.it = it
			f.position = Vector2(position.x, 322.0 if f == holds else 324.0)
			get_parent().add_child.call_deferred(f)
		fire.visible = false
		fire.position.x = -20.0
		flag.visible = false
		flag.position = Vector2(15, -12)
		add_child(flag)
		add_child(fire)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if up < 0 and is_instance_valid(holds) and holds.there >= 0:
			up = t
			if not it.ending:                          # (then he has something to say himself)
				Birthday.say(get_parent(), Vector2(position.x, 30), Rampart.THEY_SAY[stretch], 1100, true)
			it.held_now(stretch)
		if up >= 0:
			var ms := t - up
			fire.visible = true
			flag.visible = true
			fire.frame = 0 if ms < 120 else mini(3, 1 + (ms - 120) / Rampart.STEP) if ms < 370 else 3 if t - flares < 300 else 4 + ms / 90 % 6
			flag.frame = t / 130 % 4 + stretch * 4


class Shard extends Sprite2D:
	## Of his horn.
	var from := Vector2.ZERO
	var out := Vector2.ZERO                            # so far it flies
	var top := 0.0
	var born := Game.now()
	var row := 0
	var long := 520

	static func flies(parent: Node, at: Vector2, floor_: float, row_: int, far := 34.0) -> Shard:
		var s := Shard.new()
		Rampart.dress(s, "shard", Vector2i(16, 16), Vector2i(8, 8))
		s.row = row_
		s.from = Vector2(at.x, floor_)
		s.top = maxf(0.0, floor_ - at.y)
		s.out = Lesson.toward(randf() * TAU) * far * randf_range(0.5, 1.2)
		s.long = randi_range(430, 620)
		s.position = at.round()
		s.add_to_group("shards")
		parent.add_child(s)
		return s

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		var k := clampf(float(ms) / long, 0.0, 1.0)
		var b := clampf((ms - long) / 170.0, 0.0, 1.0)                                       # it hops once
		position = (from + out * (k + 0.18 * b) + Vector2(0, -top * (1.0 - k * k) - 20.0 * 4.0 * k * (1.0 - k) * 0.6 - 5.0 * 4.0 * b * (1.0 - b))).round()
		frame = row * 4 + (ms / 60 % 4 if k < 1.0 else row % 4)
		z_index = 15 if k < 1.0 else -2
		if ms > long + 1700:
			visible = ms / 60 % 2 == 0
		if ms > long + 2100:
			queue_free()


class Once extends Sprite2D:
	## A row of drawings, one after another, and gone.
	var born := Game.now()
	var step := 66
	var first := 0
	var many := 0

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, step_: int, row := 0, late := 0) -> Once:
		var o := Once.new()
		Rampart.dress(o, name, cell, foot)
		o.position = at.round()
		o.step = step_
		o.first = row * o.hframes
		o.many = o.hframes
		o.frame = o.first
		o.born += late
		o.visible = late <= 0
		parent.add_child(o)
		return o

	func _process(_dt: float) -> void:
		var i := (Game.now() - born) / step
		if i >= many:
			queue_free()
		elif Game.now() >= born:
			visible = true
			frame = first + i
