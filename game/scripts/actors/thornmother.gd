class_name Thornmother
extends Boss
## The Thornmother, rooted where she stands (docs/characters/villains-and-bosses.md): she grows the clearing against Lio. The numbers
## are the preview page's (page/js/boss-data.js, combat-bosses.js):
## Thorn Lash: he is within reach of her whips: one side, then the other (a third time in the second half), then the crack, far out.
## Bramble Hedges: thorns run out along broad strips and stay there as hedges.
## Creeping Roots: they grow through the ground after him, bending so far and no further, and burst open piece by piece.
## Weep: thorns everywhere but at her feet, as far as half the clearing; and then the crows come out of the trees.

const HP := 560
const WHIP := Vector2(62, 34)                          # px: how far off it reaches him, across the screen and up or down it
const CRACK := 118.0                                   # and the crack of the last one, across
const LASHES := [2, 3]
const HEDGES := [2, 4]
const ROOTS := [2, 3]
const TEARS := [28.0, 122.0]                           # px: nobody is hit so near to her, or further off than that
const FLOCK := [7, 11]                                 # crows and, every third, a bramble-snake
const MOST := [8, 13]
const PECKS := 4                                       # what one of them takes from him: there are so many
const HARM := {"lash": 1.0, "hedge": 0.95, "prick": 0.25, "root": 0.8, "weep": 0.9}
const EVERY := {"hedge": [4200, 3400], "root": [5200, 4200], "weep": [9000, 7500]}
const STOUT := Vector2(12, 5)                          # she is met anywhere on her trunk, not only at its middle
const BURST := "enemies/thornmother-burst.png"
## The states of her own moves: ms in the first and the second half of the fight, their drawings, and which of them are shown over that time.
const OWN := {
	"coils": [511, 332, "lash_windup", [0, 1, 2, 3]],
	"lashes": [415, 415, "lash", [0, 1, 2, 3, 4]],
	"draws": [83, 83, "lash_windup", [3]],
	"cracks": [600, 600, "lash", [5]],
	"heaves": [664, 531, "slam_windup", [0, 1, 2, 3]],
	"digs": [498, 498, "slam", [0, 1, 2, 3, 4, 5]],
	"sobs": [868, 868, "weep_windup", [0, 1, 2, 3]],
	"weeps": [664, 664, "weep", [0, 1, 2, 3, 4, 5, 6, 7]],
	"calls": [664, 664, "weep", [4, 5, 6, 7, 6, 5, 6, 7]],
}

var roused := false                                    # the second half of the fight
var again := {}
var left := 0                                          # the lashes still to come
var side_ := 1.0


func _ready() -> void:
	super()
	max_hp = HP
	hp = HP
	pages += [Game.tex(BURST), Game.tex(Bramblebeast.Thorns.SHEET)]
	for k in ["shadow-crow", "bramble-snake"]:
		_knows(k)
	pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"]["shadow-hit"]["sheet"]))
	again = {"hedge": 0, "root": Game.now() + 2600, "weep": Game.now() + 6500}
	rest_ms = 640


func nearest(from: Vector2) -> Vector2:
	return global_position + ((from - global_position) / STOUT).limit_length() * STOUT


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the thorns grow wild
		roused = true
		rest_ms = 420
		_weeps()
		return
	var t := Game.now()
	var may := []
	if ((hero.global_position - global_position) / WHIP).length() <= 1.0:
		may += ["lash", "lash", "lash"]
	for k: String in ["hedge", "root", "weep"]:
		if t >= int(again[k]):
			may += [k] if k == "weep" else [k, k, k]
	if may.is_empty():
		_rest(200)
		return
	_does(may.pick_random(), hero)


func _does(move: String, hero: Hero) -> void:
	attack = move
	if move in EVERY:
		again[move] = Game.now() + int(EVERY[move][int(roused)])
	match move:
		"lash":
			left = LASHES[int(roused)]
			side_ = -1.0 if randf() < 0.5 else 1.0
			_aims(hero)
			_enter("coils")
		"hedge", "root":
			_enter("heaves")
			if move == "hedge":
				_hedges(hero)
		"weep":
			_weeps()


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])


func _long(s: String) -> int:
	return int(OWN[s][int(roused)])


func _harm(what: String) -> int:
	return roundi(damage * float(HARM[what]))


func _aims(hero: Hero) -> void:
	## Round to where he is, and a little to one side of it, then to the other.
	var to := hero.global_position - global_position
	marker.fan(global_position, WHIP.x, to.rotated(deg_to_rad(20.0 * side_)), deg_to_rad(70), WHIP.y / WHIP.x)
	aim = dir8(to)


func _weeps() -> void:
	attack = "weep"
	again["weep"] = Game.now() + int(EVERY["weep"][int(roused)])
	marker.mark(global_position, TEARS[1])
	marker.hole = TEARS[0]
	_enter("sobs")


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	match state:
		"coils", "draws":
			marker.progress = clampf(float(ms) / (_long(state) + 249), 0.0, 1.0)
			if over:
				_enter("lashes")
		"lashes":
			if not struck:
				marker.progress = 1.0
				if ms >= 249:
					_strikes(hero, "lash")
					left -= 1
					side_ = -side_
			if over and left > 0:
				_aims(hero)
				_enter("draws")
			elif over:                                 # and it cracks, far out
				marker.fan(global_position, CRACK, hero.global_position - global_position, deg_to_rad(70), WHIP.y / WHIP.x)
				marker.hole = WHIP.x
				_enter("cracks")
		"cracks":
			marker.progress = k
			if over:
				Whipcrack.goes(get_parent(), global_position, marker.ahead, WHIP.x, CRACK)
				_strikes(hero, "lash")
				_rest(rest_ms)
		"heaves":
			if over:
				_enter("digs")
		"digs":
			if not struck and ms >= 249:
				struck = true
				Game.shake(3, 200)
				if attack == "root":
					var many: int = ROOTS[int(roused)]
					for i in many:
						Root.grows(self, (hero.global_position - global_position) / Vector2(1, Marker.FLAT_RING), (i - (many - 1) / 2.0) * deg_to_rad(64), i * 90, roused)
			if over:
				_rest(rest_ms)
		"sobs":
			marker.progress = clampf(ms / float(_long("sobs") + 332), 0.0, 1.0)
			if over:
				_enter("weeps")
		"weeps":
			if not struck and ms >= 332:
				_strikes(hero, "weep")
				Game.shake(4, 320)
				Spike.fills(get_parent(), global_position, TEARS[0], TEARS[1])
			if over:
				_enter("calls")
				_flock()
		"calls":
			if over:
				_rest(rest_ms)


func _strikes(hero: Hero, what: String) -> void:
	struck = true
	marker.land()
	if marker.holds(hero.global_position):
		hero.take_hit(_harm(what), global_position, HEAVY, 0)


func _hedges(hero: Hero) -> void:
	## Broad strips from her to the walls, one of them through him.
	var flat := Vector2(1, Marker.FLAT_RING)
	var way := ((hero.global_position - global_position) / flat).angle()
	var n: int = HEDGES[int(roused)]
	for i in n:
		Hedge.runs(self, Vector2.from_angle(way + (i - (n - 1) / 2.0) * deg_to_rad(32)) * flat, _long("heaves") + 249)


func _flock() -> void:
	## Crows out of the trees at both sides, and snakes out of her thorns.
	pack = pack.filter(func(w): return is_instance_valid(w) and not w.dead)
	var n := mini(int(FLOCK[int(roused)]), int(MOST[int(roused)]) - pack.size())
	for i in n:
		var w := Foe.new()
		w.kind = "bramble-snake" if i % 3 == 2 else "shadow-crow"
		if i % 3 == 2:
			w.position = global_position + Vector2.from_angle(TAU * i / n + 0.6) * Vector2(1, Marker.FLAT_RING) * 52.0
			FX.impact(get_parent(), "shadow-hit", w.position + Vector2(0, -10))
		else:
			w.position = Vector2(Stage.LEFT + 14 if i % 2 else Stage.RIGHT - 14, lerpf(64.0, 280.0, (i + 0.5) / n))
		w.position = w.position.round()
		get_parent().add_child(w)
		w.stats["damage"] = PECKS
		w.next_attack = Game.now() + 900 + i * 120
		pack.append(w)


func _striking() -> bool:
	return super() or state in ["lashes", "digs", "weeps", "calls"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][3]
	var k := float(Game.now() - state_at) / _long(state)
	return shown[clampi(int(k * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		state_at += maxi(0, stop_until - t)            # a blow stops her, too: then she goes on


func on_death() -> void:
	super()
	get_tree().call_group("thorns", "wither")
	get_tree().call_group("roots", "wither")


class Spike extends Sprite2D:
	## Her thorns bursting out of the ground: a circle, or a ring round her, is full of them.
	const FEET := Vector2(30, 39)
	const MS := 83
	const MANY := 6
	var born := 0

	static func at(parent: Node, foot: Vector2, late := 0) -> void:
		var s := Spike.new()
		s.texture = Game.tex(BURST)
		s.hframes = MANY
		s.centered = false
		s.offset = -FEET
		s.position = foot.round()
		s.born = Game.now() + late
		s.visible = false
		parent.add_child(s)

	static func fills(parent: Node, middle: Vector2, r0: float, r1: float) -> void:
		if r0 <= 0.0:
			at(parent, middle)
		var r := r0 + 14.0 if r0 > 0.0 else minf(24.0, r1 * 0.62)
		var k := 0
		while r <= r1 - 6.0:
			var n := maxi(4, roundi(TAU * r * 0.82 / 28.0))
			for i in n:
				at(parent, middle + Vector2.from_angle((i + k * 0.5) / n * TAU) * r * Vector2(1, Marker.FLAT_RING), int((r - r0) * 0.9) + randi() % 50)
			r += 25.0
			k += 1

	func _process(_dt: float) -> void:
		var f := floori(float(Game.now() - born) / MS)
		if f >= MANY:
			queue_free()
			return
		visible = f >= 0
		frame = maxi(0, f)


class Hedge extends Node2D:
	## Thorns burst out all along a broad strip, and stay there as a hedge.
	const BROAD := 20.0                                # px over the ground, to either side
	const STAYS := 4200
	var she: Thornmother
	var way := Vector2.RIGHT                           # along it, on the screen
	var far := 100.0
	var told := Game.now()
	var due := 0
	var lane := Marker.new()

	static func runs(she_: Thornmother, way_: Vector2, ms: int) -> void:
		var h := Hedge.new()
		h.she = she_
		h.way = way_.normalized()
		h.position = (she_.global_position + h.way * 14.0).round()
		h.due = h.told + ms
		h.far = 400.0
		for axis in 2:
			if absf(h.way[axis]) > 0.001:
				var to: float = ([Stage.RIGHT - 8.0, 298.0] if h.way[axis] > 0.0 else [Stage.LEFT + 8.0, 40.0])[axis]
				h.far = minf(h.far, maxf(0.0, (to - h.position[axis]) / h.way[axis]))
		if h.far < 24.0:
			return
		h.add_to_group("roots")
		h.lane.mark(h.position, BROAD, h.way * h.far)
		h.lane.z_index = -1
		she_.get_parent().add_child(h.lane)
		she_.get_parent().add_child(h)

	func wither() -> void:
		lane.queue_free()
		queue_free()

	func _physics_process(_dt: float) -> void:
		lane.progress = clampf(float(Game.now() - told) / maxi(1, due - told), 0.0, 1.0)
		if Game.now() < due:
			return
		lane.land()
		Game.shake(3, 220)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and lane.holds(hero.global_position):
			hero.take_hit(she._harm("hedge"), hero.global_position - way * 10.0, HEAVY, 0)
		var across := way.orthogonal() * Vector2(1, Marker.FLAT_RING)
		var s := 8.0
		var i := 0
		while s < far - 4.0:
			Spike.at(get_parent(), position + way * s + across * (9.0 if i % 2 else -9.0), int(s * 0.9))
			var b := Bramblebeast.Thorns.new()
			b.position = (position + way * s + across * (5.0 if i % 2 else -5.0)).round()
			b.stays = STAYS
			b.harm = she._harm("prick")
			get_parent().add_child(b)
			s += 15.0
			i += 1
		set_physics_process(false)
		await get_tree().create_timer(0.1).timeout
		wither()


class Root extends Node2D:
	## It grows through the ground after him, lifts the earth, and bends toward where he is: with every piece only so far. Piece by piece it bursts open.
	const GROWS := 38.0                                # px over the ground: a piece
	const BENDS := deg_to_rad(36)
	const WIDE := 34.0
	const TOLD := 760
	const PIECES := [9, 11]
	const APART := [200, 165]                          # ms
	var she: Thornmother
	var way := 0.0
	var from := 0
	var many := 9
	var gap := 200
	var at := PackedVector2Array()
	var marks: Array = []                              # [the marker, when it bursts]

	static func grows(she_: Thornmother, to: Vector2, turned_: float, late: int, wild: bool) -> void:
		var r := Root.new()
		r.she = she_
		r.way = to.angle() + turned_
		r.from = Game.now() + late
		r.many = PIECES[int(wild)]
		r.gap = APART[int(wild)]
		r.at.append(she_.global_position)
		r.z_index = -1
		r.add_to_group("roots")
		she_.get_parent().add_child(r)

	func wither() -> void:
		for m: Array in marks:
			m[0].queue_free()
		queue_free()

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		var flat := Vector2(1, Marker.FLAT_RING)
		while hero and at.size() <= many and t >= from + (at.size() - 1) * gap:
			var last := at[at.size() - 1]
			if at.size() > 1:
				way += clampf(angle_difference(way, ((hero.global_position - last) / flat).angle()), -BENDS, BENDS)
			at.append((last + Vector2.from_angle(way) * flat * GROWS).clamp(Vector2(Stage.LEFT + 14, 46), Vector2(Stage.RIGHT - 14, 294)))
			var m := Marker.new()
			m.mark(at[at.size() - 1], WIDE)
			m.z_index = -1
			get_parent().add_child(m)
			marks.append([m, t + TOLD])
		for m: Array in marks:
			var circle: Marker = m[0]
			circle.progress = clampf(1.0 - float(int(m[1]) - t) / TOLD, 0.0, 1.0)
			if t >= int(m[1]) and circle.landed_at < 0:
				circle.land()
				Game.shake(2, 110)
				Spike.fills(get_parent(), circle.position, 0.0, WIDE)
				if hero and circle.holds(hero.global_position):
					hero.take_hit(she._harm("root"), circle.position, HEAVY, 0)
		if at.size() > many and t > from + many * gap + TOLD + 700:
			wither()
		queue_redraw()

	func _draw() -> void:
		## The ridge that it throws up, as far as it has grown; behind it, it sinks again.
		for i in at.size() - 1:
			for q in 9:
				var age := Game.now() - from - i * gap - q * gap / 9
				if age < 0:
					return
				var up := minf(1.0, minf(age / 90.0, maxf(0.0, (TOLD + 420 - age) / 260.0)))
				if up <= 0.0:
					continue
				var p := (at[i].lerp(at[i + 1], q / 9.0) + Vector2(sin((i * 9 + q) * 1.3) * 1.5, 0)).round()
				var w := roundi((5 + q % 3) * up)
				var h := roundi(4 * up)
				draw_rect(Rect2(p.x - w, p.y - h, w * 2 + 1, h + 2), Color8(0x0E, 0x0A, 0x16))
				draw_rect(Rect2(p.x - w + 1, p.y - h + 1, w * 2 - 1, h), Color8(0x2F, 0x25, 0x48))
				draw_rect(Rect2(p.x - w + 2, p.y - h, w * 2 - 4, 1), Color8(0x5A, 0x4A, 0x86) if q % 2 else Color8(0x4A, 0x3D, 0x6C))
				if q == 4 and up == 1.0:               # a thorn on it
					draw_rect(Rect2(p.x - 1, p.y - h - 4, 3, 4), Color8(0x0E, 0x0A, 0x16))
					draw_rect(Rect2(p.x, p.y - h - 4, 1, 3), Color8(0x80, 0x6E, 0xAE))


class Whipcrack extends Node2D:
	## The end of her longest thorn, for a moment, all along the arc that it takes.
	const MS := 200
	var ahead := Vector2.RIGHT
	var near := 60.0
	var far := 118.0
	var born := Game.now()

	static func goes(parent: Node, at: Vector2, ahead_: Vector2, near_: float, far_: float) -> void:
		var c := Whipcrack.new()
		c.position = at
		c.ahead = ahead_
		c.near = near_
		c.far = far_
		c.z_index = 1
		parent.add_child(c)
		Game.shake(3, 180)

	func _process(_dt: float) -> void:
		if Game.now() - born > MS:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := clampf(float(Game.now() - born) / MS, 0.0, 1.0)
		var r := lerpf(near + 14.0, far - 6.0, minf(1.0, k * 1.6))
		for i in 57:
			var a := ahead.angle() + deg_to_rad(-70.0 + i * 2.5)
			var p := (Vector2.from_angle(a) * (r - 3.0 * (i % 3)) * Vector2(1, WHIP.y / WHIP.x) + Vector2(0, -8)).round()
			var w := 4 if k < 0.6 else 2
			draw_rect(Rect2(p.x - w / 2 - 1, p.y - 2, w + 2, 4), Color8(0x0E, 0x0A, 0x16))
			draw_rect(Rect2(p.x - w / 2, p.y - 1, w, 2), Color8(0x80, 0x6E, 0xAE) if i % 3 else Color8(0xD8, 0xC8, 0xF0))
