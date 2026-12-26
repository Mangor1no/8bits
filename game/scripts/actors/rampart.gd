class_name Rampart
extends RefCounted
## What the fight with the Night Herald is made of (night_herald.gd; the pictures: art/src/handdrawn/herald/things.py). The top of Wickhaven's wall, and behind it a black army as wide as the land, which does what a horn says.
## Wall: the sky with the sun out, that army, the great ones who look over the parapet in the end. Order: what he blows stands in the air, word by word; broken off, it falls on the floor and breaks. Sound: it runs
## over the floor. Ladder, Soldier: they come over the wall, stand in rank, and do nothing without an order. Rain: arrows, on every other square. Gate: a portcullis. Night: a piece of it. Pair: two who have come to hold
## a stretch of the wall, with a fire and a flag. Shard: of his horn. Once: a row of drawings.

const SHEET := "enemies/herald-%s.png"
const PICTURES := ["sky", "wall", "army", "soldier", "ladder", "arrow", "mark", "word", "gate", "crash", "flag", "night", "bump", "fire", "pennant", "shard", "sound"]
const LETTERS := "ACEFGHIKLMNOPRSTWXY?.B"
const STEP := 83                                       # ms: a drawing
const FLAT := 0.62                                     # the ground lies so flat
const MANY := 6                                        # stretches of the wall, 40 px each: an elf's, a human's, a merman's, an orc's, a beast's, a dwarf's
const SILL := 60.0                                     # there one looks out
const EDGE := 92.0                                     # and here the floor begins
const PAIRS := [["Ithiel", "Lady Sereth"], ["Wren", "Henderson"], ["Coralie", "Nerissa"], ["Thorga", "Old Runner"], ["Bramble", "Truffle"], ["Kara", "Captain Dagny"]]
const THEY_SAY := ["THIS TIME, YES.", "YOU GAVE US OUR DOG BACK. OUR TURN!", "THE MOAT IS OURS.", "NOBODY GETS PAST ME.", "THE WHOLE BEARCLAN! AND TRUFFLE.", "WE DON'T FALL. WE'RE TOO SHORT."]
const GREAT := [["Old Mother Oak", 30, 82, 0, 1], ["The Marshmother", 92, 76, 1, 2], ["Old Grumbles", 152, 86, 3, 4], ["The Forge Warden", 214, 92, 4, 5]]        # who, where, and behind which two stretches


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
	return 20.0 + 40.0 * stretch


static func stretch_at(x: float) -> int:
	return clampi(int(x / 40.0), 0, MANY - 1)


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

	func _init() -> void:
		z_index = -10
		add_child(Rampart.picture("sky", Vector2i(240, 76), Vector2i.ZERO))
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
		var front := Rampart.picture("wall", Vector2i(240, 304), Vector2i.ZERO)
		front.z_index = 4
		add_child(front)

	func rises(i: int) -> void:
		if rose[i] < 0:
			rose[i] = Game.now()
			Game.shake(3, 700)

	func _process(_dt: float) -> void:
		for i in great.size():
			if rose[i] >= 0:
				var k := clampf(float(Game.now() - rose[i]) / RISES, 0.0, 1.0)
				great[i].visible = true
				great[i].position.y = roundf(float(Rampart.GREAT[i][2]) + 70.0 * pow(1.0 - k, 2.0) - 5.0 * sin(k * PI))
				great[i].frame = Game.now() / 167 % 8


class Frame extends Node2D:
	## The dark round the arena, over everything: the army is wider than the wall, and he flies higher than the picture.
	const FAR := 1400.0
	var low := 306.0                                   # there the picture ends

	func _init() -> void:
		z_index = 90

	func _draw() -> void:
		var dark: Color = ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color")
		for r: Rect2 in [Rect2(-FAR, -FAR, FAR * 2.0, FAR), Rect2(-FAR, low, FAR * 2.0, FAR), Rect2(-FAR, -FAR, FAR, FAR * 2.0), Rect2(240, -FAR, FAR, FAR * 2.0)]:
			draw_rect(r, dark)


class Host extends Node2D:
	## The black army. When all that it hears is "fall", it does: from where he hangs, outwards.
	const BLOCKS := 13
	const LIES := 640                                  # ms
	var fell: Array[int] = []
	var heard: Array[int] = []                         # a word: up go the spears
	var gone := -1                                     # since then nobody gets up any more
	var sheet := Game.tex(Rampart.SHEET % "army")

	func _init() -> void:
		for i in BLOCKS:
			fell.append(-100000)
			heard.append(-100000)

	func hears(x: float) -> void:
		for i in BLOCKS:
			heard[i] = Game.now() + int(absf(i * 20.0 - x) * 1.6)

	func topples(x: float) -> void:
		for i in BLOCKS:
			fell[i] = Game.now() + int(absf(i * 20.0 - x) * 3.4)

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
			draw_texture_rect_region(sheet, Rect2(i * 20 - 14, SILL + 2 - 34 - up, 28, 36), Rect2(shown(i) * 28, (i * 5) % 6 * 36, 28, 36))


class Sound extends Node2D:
	## It runs over the floor. Whoever is in its way is thrown back, unless he steps through it, or stands where it has a hole. A loud one bowls over his own men, too.
	const FROM := 10.0                                 # px, over the ground
	var it: NightHerald
	var way := Vector2.RIGHT                           # over the ground: its middle,
	var wide := PI                                     # and so far it goes to either side
	var gap := 0.0                                     # there it has its hole (from `way` on),
	var half_gap := 0.0
	var fast := 120.0                                  # px a second
	var most := 74.0                                   # so far
	var move := "ring"
	var loud := false
	var kind := false                                  # one of ours: it does him no harm
	var born := Game.now()
	var past := false                                  # him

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
		return wide >= PI or absf(way.angle_to(q)) <= wide and not (half_gap > 0.0 and absf(angle_difference(way.angle() + gap, q.angle())) < half_gap)

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		if radius() > most:
			queue_free()
			return
		var hero := Lesson.hero_of(self)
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
		o.position = Vector2(clampf(left, 5.0, 233.0 - x), clampf(beak.y + 5.0, 27.0, 270.0)).round()
		o.z_index = 16
		o.add_to_group("orders")
		parent.add_child(o)
		return o

	func says() -> void:
		## The next word.
		since.append(Game.now())

	func goes() -> void:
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
					p.x += (120.0 - position.x - p.x) * minf(0.3, u * 0.0006)
					row = 0
			elif does == FALLS:
				var u: float = maxf(0.0, t - when - int(absf(j * 29 % 7 - 3.0) * 22.0))
				var down: float = floor_ - position.y + 12.0 * Rampart.pick(j, 1) - 4.0
				var lands := sqrt(down / 0.00042)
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
	## One of the black army, on the wall. One blow fells him. He stands in rank, and what he waits for is a word.
	enum { WAITS, CLIMBS, JUMPS, RUNS, STANDS, LEAPS, FALLEN }
	const FAST := 66.0                                 # px a second
	const LIES := 700                                  # ms, before he is ink again
	const LEAP := 22.0                                 # px: so high
	var it: NightHerald
	var does := WAITS
	var since := Game.now()
	var spot := Vector2.ZERO
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var long := 480                                    # ms
	var late := 0
	var ring: Boss.Marker
	var then_leaps := false                            # over the wall, and straight at him
	var falls_at := 0

	static func climbs(it_: NightHerald, stretch: int, spot_: Vector2, late_: int) -> Soldier:
		var s := Soldier.new()
		s.it = it_
		s.position = Vector2(Rampart.x_of(stretch), Rampart.SILL + 26.0)
		s.spot = spot_
		s.late = late_
		s.add_to_group("soldiers")
		it_.get_parent().add_child(s)
		return s

	func _ready() -> void:
		make_sprite(Game.tex(Rampart.SHEET % "soldier"), Vector2i(38, 38), Vector2i(19, 30), Vector2i(11, 4))
		collision_layer = 0
		collision_mask = 0
		thing = true
		high = 7.0
		dir = 2
		visible = false
		_drawn()

	func _does(what: int) -> void:
		does = what
		since = Game.now()
		if what in [RUNS, STANDS, LEAPS]:
			if not is_in_group("foe"):
				add_to_group("foe")
		elif is_in_group("foe"):
			remove_from_group("foe")

	func over() -> bool:
		## He is over the wall.
		return does in [RUNS, STANDS]

	func leaps(at: Vector2, long_: int) -> void:
		from = position
		to = at.clamp(Vector2(8, 98), Vector2(232, 300)).round()
		long = long_
		dir = Actor.dir8((to - from) / Vector2(1, Rampart.FLAT))
		_does(LEAPS)
		z_index = 0
		ring = Boss.Marker.new()
		ring.mark(to, NightHerald.LANDS)
		ring.z_index = -1
		get_parent().add_child(ring)

	func take_hit(_dmg: int, at: Vector2, _tier: Dictionary, _stun_ms := 0) -> void:
		if does in [RUNS, STANDS, LEAPS]:
			var by := (position - at).normalized() * 9.0
			position = (position + Vector2(by.x, by.y * Rampart.FLAT)).clamp(Vector2(8, 98), Vector2(232, 300)).round()
			falls()
			flash_until = Game.now() + 50

	func falls(late_ := 0) -> void:
		## On his face. (Not he who is still behind the wall: with the ladder.)
		if does == FALLEN or late_ and falls_at:
			return
		if late_:
			falls_at = Game.now() + late_
			return
		_drops_ring()
		if does in [WAITS, CLIMBS]:
			queue_free()
		_does(FALLEN)
		sprite.position.y = 0.0
		dead = true

	func calls_off() -> void:
		_drops_ring()
		queue_free()

	func _drops_ring() -> void:
		if is_instance_valid(ring):
			ring.queue_free()

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var hero := Lesson.hero_of(self)
		if falls_at and t >= falls_at:
			falls_at = 0
			falls()
		var ms := t - since
		match does:
			WAITS:
				if ms >= late:
					visible = true
					z_index = -8                       # behind the parapet
					_does(CLIMBS)
			CLIMBS:
				var k := clampf(ms / 400.0, 0.0, 1.0)
				position.y = roundf(lerpf(Rampart.SILL + 26.0, Rampart.SILL + 3.0, k))
				if k >= 1.0:
					z_index = 0
					if then_leaps and hero:
						leaps(hero.global_position + hero.velocity * 0.24, long)
						return
					from = position
					_does(JUMPS)
			JUMPS:
				var k := clampf(ms / 330.0, 0.0, 1.0)
				position.y = roundf(lerpf(from.y, 104.0, k))
				sprite.position.y = -roundf(14.0 * 4.0 * k * (1.0 - k))
				if k >= 1.0:
					sprite.position.y = 0.0
					_does(RUNS)
			RUNS:
				var by := spot - position
				if by.length() < 2.0:
					position = spot
					_does(STANDS)
				else:
					position += by.normalized() * Vector2(1, 0.85) * FAST * dt
					dir = Actor.dir8(by)
			STANDS:
				if hero and ms / 400 != (ms - int(dt * 1000.0)) / 400:
					dir = Actor.dir8((hero.global_position - position) / Vector2(1, Rampart.FLAT))
			LEAPS:
				var k := clampf(float(ms) / long, 0.0, 1.0)
				position = from.lerp(to, k)
				sprite.position.y = -roundf(LEAP * 4.0 * k * (1.0 - k))
				if is_instance_valid(ring):
					ring.progress = k
				if k >= 1.0:
					if is_instance_valid(ring):
						ring.land()
						if hero and not hero.dead and is_instance_valid(it) and ring.holds(hero.global_position):
							it.hurts(hero, "leap", position)
						ring.get_tree().create_timer(0.1).timeout.connect(ring.queue_free)
						ring = null
					Game.shake(1, 90)
					falls()
			FALLEN:
				if ms >= LIES + Rampart.STEP * 3:
					queue_free()
		_drawn()

	func _drawn() -> void:
		update_hit_reactions()
		var ms := Game.now() - since
		var i := 0
		match does:
			CLIMBS, RUNS:
				i = 2 + ms / 83 % 4
			STANDS:
				i = (ms + int(spot.x) * 7) / 420 % 2
			JUMPS:
				i = 6 + mini(2, ms / 110)
			LEAPS:
				i = 6 + mini(2, ms * 3 / long)
			FALLEN:
				i = 9 + mini(2, ms / 83) if ms < LIES else mini(14, 12 + (ms - LIES) / 83)
		set_frame(dir, i)
		shadow.visible = does in [RUNS, STANDS, LEAPS, JUMPS] or does == FALLEN and ms < LIES


class Ladder extends Actor:
	## It comes up against the wall in one of the gaps, and so many climb up it; whoever strikes at the parapet there pushes it off, and those who are still on it with it.
	enum { HITS, STANDS, GOES }
	const FIRST := 700                                 # ms
	const NEXT := 620
	var it: NightHerald
	var does := HITS
	var since := Game.now()
	var stretch := 0
	var men: Array = []
	var stays := 2000                                  # ms

	static func up_at(it_: NightHerald, stretch_: int, spots: Array) -> Ladder:
		var l := Ladder.new()
		l.it = it_
		l.stretch = stretch_
		l.position = Vector2(Rampart.x_of(stretch_), Rampart.SILL)
		l.stays = FIRST + NEXT * spots.size() + 300
		l.add_to_group("ladders")
		it_.get_parent().add_child(l)
		for i in spots.size():
			l.men.append(Soldier.climbs(it_, stretch_, spots[i], FIRST + NEXT * i))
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


class Rain extends Node2D:
	## Arrows, on every other square of the floor; the next time on the others. None where somebody of ours holds the wall.
	const SQUARE := Vector2(40, 25)
	const FIRST := 106.0
	const ROWS := 8
	const HALF := Vector2(17.6, 10.9)                  # what it shows is what is hit
	const FALLS := 150                                 # ms
	const STICKS := 520
	var it: NightHerald
	var born := Game.now()
	var volleys := 4
	var warns := 640                                   # ms
	var every := 660
	var odd := 0
	var hit := {}                                      # those that have come down
	var marks := Game.tex(Rampart.SHEET % "mark")
	var arrows := Game.tex(Rampart.SHEET % "arrow")

	static func over(it_: NightHerald, volleys_: int, warns_: int, every_: int) -> Rain:
		var r := Rain.new()
		r.it = it_
		r.volleys = volleys_
		r.warns = warns_
		r.every = every_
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
		var out := []
		for c in Rampart.MANY:
			if is_instance_valid(it) and it.held[c]:
				continue
			for r in ROWS:
				if (c + r + v + odd) % 2 == 0:
					out.append(Vector2(Rampart.x_of(c), FIRST + r * SQUARE.y))
		return out

	static func holds(at: Vector2, p: Vector2) -> bool:
		return ((p - at) / HALF).length() <= 1.0

	func ends() -> int:
		return every * (volleys - 1) + warns + STICKS + 260

	func calls_off() -> void:
		queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := Game.now() - born
		for v in volleys:
			if not hit.has(v) and ms >= v * every + warns:
				hit[v] = squares(v)
				Game.shake(2, 110)
				var hero := Lesson.hero_of(self)
				if hero and not hero.dead:
					for at: Vector2 in hit[v]:
						if holds(at, hero.global_position):
							it.hurts(hero, "rain", hero.global_position + Vector2(0, -8))
							break
				for s: Soldier in get_tree().get_nodes_in_group("soldiers"):       # (nobody has told them to step aside)
					if s.over() and hit[v].any(func(at: Vector2) -> bool: return holds(at, s.position)):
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
			for at: Vector2 in hit[v] if hit.has(v) else squares(v):
				draw_texture_rect_region(marks, Rect2(at - Vector2(20, 13), Vector2(40, 26)), Rect2(i * 40, 0, 40, 26))

	func _arrows(up: Node2D) -> void:
		var ms := Game.now() - born
		for v in volleys:
			var u := ms - v * every - warns
			if u < -FALLS or u > STICKS + 170:
				continue
			for at: Vector2 in hit[v] if hit.has(v) else squares(v):
				for n in 3:
					var a := at + Vector2([-9, 1, 9][n], [2, -4, 4][n]) + Vector2(roundf(4.0 * Rampart.pick(int(at.x) + n, int(at.y) + v)) - 2.0, 0)
					var i := 2
					if u < 0:
						a.y += u * 0.95
						i = (u / 40) & 1
					elif u > STICKS:
						i = 3 + int(u > STICKS + 85)
					up.draw_texture_rect_region(arrows, Rect2(a.round() - Vector2(5, 23), Vector2(10, 26)), Rect2(i * 10, 0, 10, 26))


class Gate extends Node2D:
	## A portcullis, as wide as the wall-walk. It comes down where its teeth have been marked, and nobody gets through it, not even he.
	const DROPS := 166                                 # ms
	const RISES := 620
	const HIGH := 260.0                                # px: so far up it is out of sight
	var it: NightHerald
	var down := false
	var goes := -1
	var born := Game.now()
	var bars := Rampart.picture("gate", Vector2i(240, 74), Vector2i(120, 72))
	var body := StaticBody2D.new()

	static func drops(it_: NightHerald, y: float) -> Gate:
		var g := Gate.new()
		g.it = it_
		g.position = Vector2(120, y)
		g.add_to_group("gates")
		it_.get_parent().add_child(g)
		return g

	func _ready() -> void:
		add_child(bars)
		var s := CollisionShape2D.new()
		s.shape = RectangleShape2D.new()
		s.shape.size = Vector2(260, 6)
		s.position.y = -3.0
		body.collision_layer = 0
		body.collision_mask = 0
		body.add_child(s)
		add_child(body)
		_process(0.0)

	func lifts() -> void:
		if goes < 0:
			goes = Game.now()
			down = false
			body.collision_layer = 0

	func calls_off() -> void:
		lifts()

	func _physics_process(_dt: float) -> void:
		if not down and goes < 0 and Game.now() - born >= DROPS:
			down = true
			body.collision_layer = Actor.WALLS
			Game.shake(7, 380)
			for i in 6:
				Once.plays(get_parent(), "crash", Vector2i(40, 26), Vector2i(20, 22), position + Vector2(-100 + 40 * i, 1), 70)
			for i in 16:                               # and to either side of it the flagstones fly out of their beds
				var s := Once.plays(get_parent(), "flag", Vector2i(36, 48), Vector2i(18, 38), position + Vector2(-112 + 32 * (i / 2) + (12 if i % 2 else 0) + randi_range(-3, 3), -15 if i % 2 else 16), 62, (i / 2 + i) % 2)
				s.born += randi_range(0, 60)
			it.gate_is_down()

	func _process(_dt: float) -> void:
		var k := clampf(float(Game.now() - born) / DROPS, 0.0, 1.0)
		var up := HIGH * (1.0 - k * k)
		if goes >= 0:
			k = float(Game.now() - goes) / RISES
			up = HIGH * k * k
			if k >= 1.0:
				queue_free()
		bars.position.y = -roundf(up)


class Night extends Node2D:
	## A piece of the night. It comes down like a sheet; who is under it is a bump with a light in it, and it is thin: three blows.
	enum { FALLS, LIES, OPENS }
	const HALF := Vector2(58, 34)
	var does := FALLS
	var since := Game.now()
	var cloth := Rampart.picture("night", Vector2i(132, 116), Vector2i(66, 74))

	static func comes(parent: Node, at: Vector2) -> Night:
		var n := Night.new()
		n.position = at.round()
		n.z_index = 14
		n.add_to_group("night")
		parent.add_child(n)
		return n

	func _ready() -> void:
		add_child(cloth)

	func holds(p: Vector2, in_ := 1.0) -> bool:
		return ((p - position) / (HALF * in_)).length() <= 1.0

	func opens() -> void:
		if does != OPENS:
			does = OPENS
			since = Game.now()

	func calls_off() -> void:
		opens()

	func _process(_dt: float) -> void:
		var ms := Game.now() - since
		match does:
			FALLS:
				cloth.frame = mini(2, ms / Rampart.STEP)
				if ms >= Rampart.STEP * 3:
					does = LIES
					since = Game.now()
					z_index = -2
					cloth.frame = 3
			LIES:
				cloth.frame = 3 + ms / 170 % 4
			OPENS:
				cloth.frame = mini(10, 7 + ms / Rampart.STEP)
				if ms >= Rampart.STEP * 4:
					queue_free()


class Friend extends Node2D:
	## Somebody whom he knows.
	const FAST := 168.0                                # px a second
	var entry: Dictionary
	var to := Vector2.ZERO
	var there := -1
	var body := Sprite2D.new()

	func _ready() -> void:
		body.texture = Game.tex(entry["sheet"])
		body.hframes = body.texture.get_width() / int(entry["frame"][0])
		body.vframes = body.texture.get_height() / int(entry["frame"][1])
		body.centered = false
		body.offset = -Vector2(entry["anchor"][0], entry["anchor"][1])
		add_child(Actor.make_shadow(Vector2i(19, 5)))
		add_child(body)
		_process(0.0)

	func _physics_process(dt: float) -> void:
		if there >= 0:
			return
		position = position.move_toward(to, FAST * dt)
		for s: Soldier in get_tree().get_nodes_in_group("soldiers"):               # they don't go round anybody
			if s.over() and absf(s.position.x - position.x) < 13.0 and absf(s.position.y - position.y) < 9.0:
				s.falls()
		if position == to:
			there = Game.now()

	func _process(_dt: float) -> void:
		var a: Array = entry["anims"]["idle"]
		if there < 0:
			a = entry["anims"].get("run", entry["anims"].get("walk", a))
		var ms := 60 if there < 0 else int(a[2])
		body.frame = (int(a[0]) + maxi(0, entry["dirs"].find("up"))) * body.hframes + Game.now() / ms % int(a[1])


class Pair extends Node2D:
	## Two who have come. With them there is a fire in the gap and a flag on the parapet, and nothing gets over the wall there, and no arrow comes down behind them.
	var it: NightHerald
	var stretch := 0
	var two: Array[Friend] = []
	var up := -1                                       # since then they hold it
	var fire := Rampart.picture("fire", Vector2i(26, 38), Vector2i(13, 36))
	var flag := Rampart.picture("pennant", Vector2i(22, 34), Vector2i(3, 32))
	var flares := -100000

	static func comes(it_: NightHerald, stretch_: int) -> Pair:
		var p := Pair.new()
		p.it = it_
		p.stretch = stretch_
		p.position = Vector2(Rampart.x_of(stretch_), Rampart.SILL + 1.0)
		p.z_index = -5                                 # on the parapet, behind the two
		p.add_to_group("pairs")
		it_.get_parent().add_child(p)
		return p

	func _ready() -> void:
		for i in 2:
			var f := Friend.new()
			f.entry = Rampart.who_is(Rampart.PAIRS[stretch][i])
			f.to = Vector2(clampf(position.x, 25.0, 212.0) - 9.0 + 18.0 * i, 85.0 + 3.0 * i)       # (all of them is to be seen)
			f.position = Vector2(f.to.x, 322.0 + 26.0 * i)
			get_parent().add_child.call_deferred(f)
			two.append(f)
		fire.visible = false
		flag.visible = false
		flag.position = Vector2(15, -12)
		add_child(flag)
		add_child(fire)

	func _process(_dt: float) -> void:
		var t := Game.now()
		if up < 0 and two.all(func(f: Friend) -> bool: return is_instance_valid(f) and f.there >= 0):
			up = t
			if not it.ending:                          # (then he has something to say himself)
				Birthday.say(get_parent(), Vector2(position.x, 40), Rampart.THEY_SAY[stretch], 1100, true)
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

	static func plays(parent: Node, name: String, cell: Vector2i, foot: Vector2i, at: Vector2, step_: int, row := 0) -> Once:
		var o := Once.new()
		Rampart.dress(o, name, cell, foot)
		o.position = at.round()
		o.step = step_
		o.first = row * o.hframes
		o.many = o.hframes
		o.frame = o.first
		parent.add_child(o)
		return o

	func _process(_dt: float) -> void:
		var i := maxi(0, Game.now() - born) / step
		if i >= many:
			queue_free()
		else:
			frame = first + i
