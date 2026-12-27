class_name BogWyrm
extends Boss
## The Bog Wyrm (docs/script/arc-3-through-a-window.md, chapter 9): the marsh was drained, and what lived in it has put on the last of its mud. The mud does
## the fighting, and all of it goes by one rule: what is dark is wet, keep off; what is pale is dry, and one blow breaks it. What the marsh is made of is
## in mire.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-wyrm.js):
## Breach: it goes under, and the floor heaves over it as it comes. It bursts out jaws first at one wide ring, right over him, and goes down again
## through another, and where it goes in mud flies out all round. Three times; then four, and where it comes out, too. As it is in the air it can be struck, and he can run through under it.
## Stitch: a seam, dash by dash, right through him. It sews itself along it, and its loops stand there; between two of them nobody is hurt. The first
## one dries: a blow there, and the thread is cut. If not, it pulls the thread tight, and they come down, one after another.
## Gulp: its mouth opens in the floor, and half of the floor turns round it as mud and draws him in; and it coughs up more of it. Swallowed, he can strike it from inside: three blows, and HIC!, out he
## comes. If not it chews, and spits him over the whole marsh.
## Head First: it strikes, a wide ring, and is stuck to its eyes. Shake: like a wet dog; it rains mud, eighteen gobs of it, then twenty-eight, and its own coat is dry then: strike it, and it breaks.
## Old Skin: a dry coat that nobody broke it leaves standing. That comes down on him.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that
## time (none: it loops, or has a way of its own).
const OWN := {
	"cracks": [1200, 1200, "idle", []],
	"circles": [1700, 1700, "idle", []],
	"comes": [900, 780, "idle", []],
	"rises": [498, 498, "rise", [0, 1, 2, 3, 4, 5]],
	"roars": [1328, 996, "rise", [2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 4, 4, 5, 5]],
	"rears": [664, 540, "snap_windup", [0, 1, 2, 3]],
	"snaps": [0, 0, "snap", []],
	"swells": [498, 415, "shake_windup", [0, 1, 2]],
	"shakes": [664, 664, "shake", [0, 1, 2, 3, 4, 5, 6, 7]],
	"dries": [1900, 1600, "dry", []],
	"breaks": [332, 332, "burst", [0, 1, 2, 3]],
	"dazed": [2200, 1900, "daze", []],
	"dives": [415, 415, "dive", [0, 1, 2, 3, 4]],
	"slips": [420, 300, "idle", []],
	"hunts": [1000, 800, "idle", []],
	"locks": [680, 580, "idle", []],
	"leaps": [996, 996, "idle", []],
	"threads": [900, 760, "idle", []],
	"sews": [0, 0, "idle", []],
	"holds": [2300, 1900, "idle", []],
	"pulls": [0, 0, "idle", []],
	"whirls": [3300, 3500, "idle", []],
	"shuts": [415, 415, "idle", []],
	"gulps": [498, 498, "gulp", [0, 1, 2, 3, 4, 5]],
	"chews": [1992, 1992, "chew", []],
	"spits": [498, 498, "spit", [0, 1, 2, 3, 4, 5]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"snap": 1.0, "gob": 0.7, "breach": 1.2, "dive": 0.9, "stitch": 0.9, "tight": 1.0, "chew": 0.35, "spit": 0.8, "skin": 1.0, "comes": 0.7}
const UNDER := ["cracks", "circles", "comes", "slips", "hunts", "locks", "leaps", "threads", "sews", "holds", "pulls", "whirls", "shuts"]
const GROUND := Vector2(1, 0.5)                        # it is drawn on ground as flat as this (Mire.GROUND)
const FLOOR := Rect2(Stage.LEFT + 14, 54, Stage.BROAD - 28, 236)    # where its holes can be,
const ROOM := Rect2(Stage.LEFT + 44, 96, Stage.BROAD - 88, 172)     # where it can come up,
const POOL := Rect2(Stage.LEFT + 134, 136, Stage.BROAD - 268, 74)    # and where its mouth can open
const SPOT := Vector2(120, 128)
const TURNS := ["breach", "stitch", "gulp"]            # what it does under the floor, in turn
const JUMPS := [3, 4]                                  # it leaps so often,
const TIMES := [2, 3]                                  # and strikes so often, in each half
const TUNNEL := [138.0, 160.0]                         # px a second, under the floor: he runs 76
const STRIKES := 52.0                                  # px ahead: so far its head comes down,
const HEAD := 44.0                                     # on a ring so wide,
const NEAR := 92.0                                     # and it strikes at who is as near as this
const STUCK := [820, 600]                              # ms
const LEAP := [-22.0, 6.0, 32.0, 54.0, 73.0, 92.0, 112.0, 137.0, 164.0, 191.0, 219.0, 246.0]        # how far its nape has come in each drawing of a leap (whole.py),
const ARC := 141.4                                     # how long that way is,
const BODY := 122.0                                    # and the wyrm
const RINGS := [40.0, 36.0]                            # it comes out on a ring so wide, and goes in on one so wide
const COMES := 42.0                                    # and on this one it comes up, to stay
const GAP := 30.0                                      # px between two stitches: there he is safe
const BAND := 26.0                                     # half as wide as a dash
const SEWS := [250, 200]                               # ms from one stitch to the next,
const TIGHT := 620                                     # until the first comes down,
const SLAMS := [170, 130]                              # and from that to the next
const DRAWS := [58.0, 24.0]                            # px a second: the mud draws him so fast close to its mouth, and at its edge
const COUGHS := [560, 420]                             # ms from one mouthful of mud that it coughs up to the next
const LIPS := 26.0                                     # px from its middle: there he goes down
const GOBS := [18, 28]
const FLUNG := [7, 9]                                  # and so many fly all round wherever it comes down hard
const WHOLE := 0.05                                    # of its HP: what it feels when its whole coat breaks
const BLOWS := 3                                       # from inside

var roused := false                                    # the second half of the fight
var turn_i := 0
var left_ := 0                                         # times that it still leaps, or strikes
var shaken := false                                    # it has shaken itself since it came up
var cries := true                                      # it says something as it comes up
var way := 0.0                                         # under the floor it goes this way
var from := Vector2.ZERO
var goal := Vector2.ZERO
var leap_way := 0                                      # one of sixteen
var heaved := Vector2.INF                              # where the floor heaved last
var kind := 0
var out := false                                       # it has come out, and hit whom it could,
var in_ := false                                       # and it has gone in again
var seams: Array = []                                  # stitch by stitch: where, which way, whether it is a seam's first
var dashes: Array[Marker] = []
var sewn := 0
var held: Hero                                         # in there
var blows := 0
var blow_at := 0
var chewed := 0
var turns := false                                      # to where it will spit him
var hole: Mire.Hole
var maw: Mire.Maw
var marsh := Mire.Marsh.new()
var long_ := Mire.picture("leap", Vector2i(156, 132), Vector2i(78, 84))
var under := Mire.Shade.new()
var landing := Marker.new()                            # the second ring


func _ready() -> void:
	super()
	high = 30.0
	rest_ms = 420
	shadow.scale = Vector2.ZERO                        # it stands in a hole
	for k in ["leap", "loop", "hole", "heave", "burst", "gob", "shard", "maw", "swirl", "marsh", "lily", "word"]:
		pages.append(Game.tex(Mire.SHEET % k))
	position = SPOT
	long_.material = sprite.material
	long_.visible = false
	add_child(long_)
	add_child(under)
	under.lies(0.0, 0.0, 0.0)
	landing.z_index = -1
	landing.radius = 0.0
	landing.landed_at = 0
	for n in [marsh, landing]:
		get_parent().add_child.call_deferred(n)
	remove_from_group("foe")
	state = "cracks"
	state_at = -1
	sprite.visible = false
	box = Mire.NOBODY


func _begins() -> void:
	## The screen has opened. The floor cracks, and dries out; and something goes round him under it.
	marsh.cracks()
	Game.shake(2, 900)
	_enter("cracks")


# ---- where things are

func put(f: float, r: float, z: float) -> Vector2:
	## Where a place on it is seen, from its hole's middle: so far ahead, to its right, and up.
	var a := dir * PI / 4.0
	return Vector2(f * cos(a) - r * sin(a), (f * sin(a) + r * cos(a)) * GROUND.y - z)


func here() -> bool:
	return not state in UNDER


func spans() -> Array:
	## The two ends of what is over the ground of it, in the air: from its tail's end to its head.
	var s: float = LEAP[mini(11, maxi(0, Game.now() - state_at) / STEP_MS)]
	var d := Mire.way16(leap_way) * Mire.LEAP
	return [-cos(PI * clampf(s - BODY, 0.0, ARC) / ARC), -cos(PI * clampf(s + 10.0, 0.0, ARC) / ARC)].map(func(x): return global_position + d * x)


func nearest(at: Vector2) -> Vector2:
	## A sword meets it anywhere on its hole's edge; along its neck, as it lies there stuck; and all along it in the air.
	if state == "leaps":
		var a := spans()
		return Geometry2D.get_closest_point_to_segment(at, a[0], a[1])
	if state == "snaps":
		return Geometry2D.get_closest_point_to_segment(at, global_position, global_position + put(STRIKES, 0, 0))
	var to := (at - global_position) / Vector2(27, 12)
	return at if to.length() <= 1.0 else global_position + to.normalized() * Vector2(27, 12)


func _columns() -> Array[Rect2]:
	var feet: Array[Rect2] = []
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32.0 and s.shape.size.y <= 32.0:
			feet.append(Rect2(s.global_position - s.shape.size / 2.0, s.shape.size))
	return feet


func _free(a: Vector2, b: Vector2, clear := 9.0) -> bool:
	return not _columns().any(func(c): return _cuts(c.grow(clear), a, b))


func _stand(p: Vector2) -> Vector2:
	## There, or as near to it as it has room to come up: not in a column, and not in a wall.
	p = p.clamp(ROOM.position, ROOM.end)
	var cols := _columns().map(func(c): return c.get_center())
	var clear := func(q: Vector2) -> bool:
		return cols.all(func(c): return ((q - c) / Vector2(46, 26)).length() >= 1.0)
	if clear.call(p):
		return p.round()
	var best := SPOT
	for c: Vector2 in cols:
		for i in 16:
			var q := c + Vector2.from_angle(i * PI / 8.0) * Vector2(47, 27)
			if ROOM.has_point(q) and clear.call(q) and q.distance_to(p) < best.distance_to(p):
				best = q
	return best.round()


func _tunnels(to: Vector2, dt: float) -> void:
	## Under the floor, and the floor heaves.
	if global_position.distance_to(to) > 1.0:
		way = ((to - global_position) / GROUND).angle()
	global_position = global_position.move_toward(to, float(TUNNEL[int(roused)]) * dt)
	_heaves(13.0)


func _heaves(every: float) -> void:
	if heaved.distance_to(global_position) >= every:
		heaved = global_position
		kind += 1
		Mire.Once.heave(get_parent(), global_position, kind)


# ---- blows

func harm_of(move: String) -> int:
	return roundi(damage * float(HARM[move]))


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until or move == "gob" and held != null:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"gob": 6, "chew": 0, "stitch": 16, "tight": 14, "snap": 20}.get(move, 26)
	if move in ["breach", "comes"]:
		blow["toss_px"] = 34.0
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(harm_of(move), at, blow, 0)
	return true


func is_pale() -> bool:
	return state == "dries" or state == "shakes" and Game.now() - state_at >= 5 * STEP_MS


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	var t := maxi(stop_until, Game.now())
	var pale := is_pale()
	super(dmg + (roundi(max_hp * WHOLE) if pale else 0), at, tier, stun_ms)
	if dead:
		return
	if OWN.has(state) and state_at >= 0:               # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)
	if pale:
		_breaks()
	elif state == "dazed":
		Mire.Shards.fly(get_parent(), global_position + put(4, 0, 0), 3, 14.0, 44.0)


func _breaks() -> void:
	## Its whole coat comes off.
	Mire.Shards.fly(get_parent(), global_position, 22, 18.0, 62.0)
	Game.shake(4, 260)
	_enter("breaks")


func _marks(m: Marker, at: Vector2, r: float, along := Vector2.ZERO) -> void:
	m.mark(at, r, along)
	m.lean = GROUND.y


# ---- how it goes on

func _long(name: String) -> int:
	match name:
		"snaps":
			return 3 * STEP_MS + int(STUCK[int(roused)]) + 2 * STEP_MS
		"sews":
			return seams.size() * int(SEWS[int(roused)]) + 4 * STEP_MS
		"pulls":
			return TIGHT + seams.size() * int(SLAMS[int(roused)]) + 4 * STEP_MS
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])
	sprite.visible = here()
	long_.visible = next == "leaps"
	box = Vector2(40, 14) if here() else Mire.NOBODY
	if (here() or next == "leaps") and not is_in_group("foe"):
		add_to_group("foe")
	elif not here() and next != "leaps":
		remove_from_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	super(ms)
	if sprite:
		sprite.visible = true
		long_.visible = false
		box = Vector2(40, 14)


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # now it is angry: two seams at once
		roused = true
		rest_ms = 260
		turn_i = 1
		_roars()
		return
	if left_ > 0 and Mire.far(hero.global_position, global_position) < NEAR:
		left_ -= 1
		_rears(hero)
	elif not shaken:
		_enter("swells")
	else:
		_enter("dives")


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	var dt := get_physics_process_delta_time()
	velocity = Vector2.ZERO
	match state:
		"cracks":
			if over:
				global_position = Vector2(-50, 90)
				_enter("circles")
		"circles":
			var a := -2.4 + ms * 0.0042                # round him, closer and closer
			_tunnels((hero.global_position + Vector2.from_angle(a) * GROUND * (98.0 - 0.026 * ms)).clamp(FLOOR.position, FLOOR.end), dt * 1.7)
			if over:
				_comes(SPOT)
		"comes":
			_tunnels(goal, dt * 1.3)
			marker.progress = k
			if over and _stood():
				_comes_up(hero)
		"rises":
			if over:
				if cries:
					cries = false
					_roars()
				else:
					_rest(rest_ms / 2)
		"roars":
			if over:
				if roused and not shaken:
					shaken = true
					_enter("dives")
				else:
					_rest(300)
		"rears":
			marker.progress = k
			if over:
				_enter("snaps")
		"snaps":
			if not struck and ms >= STEP_MS:
				_snaps(hero)
			if over:
				_rest(rest_ms / 2)
		"swells":
			_looks(hero)
			if over:
				_enter("shakes")
		"shakes":
			while sewn < int(GOBS[int(roused)]) and ms >= 60 + sewn * 540 / int(GOBS[int(roused)]):
				_flings(hero, sewn)
				sewn += 1
			if over:
				shaken = true
				_enter("dries")
		"dries":
			if over:
				_sheds(hero)
		"breaks":
			if over:
				_enter("dazed")
		"dazed":
			if over:
				_enter("dives")
		"dives":
			if over:
				Mire.Hole.opens(get_parent(), global_position, true, true).closes(200)
				_goes_on(hero)
		"slips":
			if over:
				_goes_on(hero)
		"hunts":
			_tunnels((hero.global_position + hero.velocity * 0.3).clamp(FLOOR.position, FLOOR.end), dt)
			if over or ms >= 500 and global_position.distance_to(hero.global_position) < 26.0:
				_locks(hero)
		"locks":
			_tunnels(from, dt * 1.6)
			marker.progress = k
			landing.progress = k
			if over:
				_leaps_out()
		"leaps":
			_leaps(hero, ms)
			if over:
				_landed(hero)
		"threads":
			for i in dashes.size():                    # dash by dash
				dashes[i].progress = clampf(k * 1.9 - 0.9 * float(i) / dashes.size(), 0.0, 1.0)
			_tunnels(seams[0][0] - Mire.way16(seams[0][1]) * Mire.STITCH, dt * 1.6)
			if over:
				sewn = 0
				_enter("sews")
		"sews":
			_sews(hero, ms)
			if over:
				_enter("holds")
				_dries_first()
		"holds":
			if over:
				_tightens()
		"pulls":
			_pulls(ms)
			if over:
				_surfaces(hero)
		"whirls":
			_whirls(hero, ms, dt)
			if over and state == "whirls":
				maw.shuts()
				_enter("shuts")
		"shuts":
			if over:                                   # nothing but mud: it has to come up
				shaken = false
				left_ = 0
				global_position = _stand(maw.position if is_instance_valid(maw) else global_position)
				_comes_up(hero)
		"gulps", "chews":
			_from_inside(hero, t)
			if state == "chews" and OWN["chews"][0] - ms < 5 * STEP_MS and not turns:
				turns = true
				aim = _roomiest()                            # it turns to there while it chews for the last time
			if over and state == "gulps":
				_enter("chews")
			elif over and state == "chews":
				_enter("spits")
		"spits":
			if not struck and ms >= 2 * STEP_MS:
				_out_with(hero)
			if over:
				_rest(rest_ms)
	if state != "leaps":
		under.lies(0.0, 0.0, 0.0)


func _looks(hero: Hero) -> void:
	_face((hero.global_position - global_position) / GROUND)


func _striking() -> bool:
	return state in ["snaps", "shakes", "spits", "leaps", "dives", "sews", "pulls"] or held != null


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	if state == "snaps":                               # out, flat, stuck; and with both hands it gets free
		var free := _long("snaps") - 2 * STEP_MS
		return ms / STEP_MS if ms < 3 * STEP_MS else 6 + mini(1, (ms - free) / STEP_MS) if ms >= free else 3 + ms / 125 % 3
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _roars() -> void:
	_enter("roars")
	Game.shake(3, 700)
	Mire.Words.say(get_parent(), global_position + Vector2(0, -58), "GLRRRRBBBLLL" if not roused else "GLRRBL!")


# ---- up, and down

func _comes(to: Vector2) -> void:
	goal = _stand(to)
	_enter("comes")
	_marks(marker, goal, COMES)


func _surfaces(hero: Hero) -> void:
	## It comes up beside him, near enough to strike, and so that he is right before it: on the side where there is most room.
	var at := hero.global_position
	var best := _stand(at + Vector2(0, -40))
	var least := INF
	for i in range(0, 16, 2):
		var p := _stand(at + Mire.way16(i) * 66.0)
		var off := absf(Mire.far(p, at) - 66.0) + (24.0 if p.y > at.y + 4.0 else 0.0) + randf() * 14.0          # (from in front of him it would hide him)
		if off < least:
			least = off
			best = p
	shaken = false
	left_ = int(TIMES[int(roused)])
	_comes(best)


func _comes_up(hero: Hero) -> void:
	marker.land()
	Game.shake(3, 220)
	if state == "comes":
		global_position = goal
		Mire.Once.crown(get_parent(), goal, COMES - 14.0, 7)
		if marker.holds(hero.global_position):
			harms(hero, "comes", goal)
	aim = dir8((hero.global_position - global_position) / GROUND)
	dir = aim
	sewn = 0
	Mire.Once.burst(get_parent(), global_position + Vector2(0, 1))
	_enter("rises")


func _goes_on(hero: Hero) -> void:
	## Under the floor, it is the next one's turn.
	var move: String = TURNS[turn_i % TURNS.size()]
	turn_i += 1
	attack = move
	heaved = Vector2.INF
	match move:
		"breach":
			left_ = int(JUMPS[int(roused)])
			_enter("hunts")
		"stitch":
			_threads(hero)
		"gulp":
			_opens(hero)


# ---- Head First

func _rears(hero: Hero) -> void:
	attack = "snap"
	aim = dir8((hero.global_position - global_position) / GROUND)
	_enter("rears")
	_marks(marker, (global_position + Vector2.from_angle(aim * PI / 4.0) * GROUND * STRIKES).round(), HEAD)


func _snaps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(5, 240)
	Mire.Once.splash(get_parent(), marker.position + Vector2(0, 3))       # mud, up to its eyes, and all round
	Mire.Once.crown(get_parent(), marker.position, HEAD - 15.0, 8)
	_flung(marker.position, 82.0)
	if marker.holds(hero.global_position):
		harms(hero, "snap", global_position)


# ---- Shake, and what comes of it

func _flings(hero: Hero, i: int) -> void:
	## The first ones at him, the others all round.
	var at := hero.global_position + hero.velocity * 0.5 * float(i % 2)
	if i > 1:
		for tries in 12:
			at = hero.global_position + Vector2.from_angle(randf() * TAU) * Vector2(1, 0.62) * randf_range(34.0, 170.0)
			if FLOOR.has_point(at) and get_tree().get_nodes_in_group("mire").all(func(n): return not n is Mire.Gob or n.landed or ((n.goal - at) / Vector2(1, 0.62)).length() > 2.0 * Mire.Gob.WIDE - 1.0):
				break
	_mud(global_position + Vector2(0, 2), 50.0, at.clamp(FLOOR.position, FLOOR.end), 700 + i * 24)


func _flung(from_: Vector2, r: float) -> void:
	## Wherever it comes down hard, mud flies all round.
	var many := int(FLUNG[int(roused)])
	var a := randf() * TAU
	for i in many:
		var to := from_ + Vector2.from_angle(a + i * TAU / many) * Vector2(1, 0.62) * r * randf_range(0.9, 1.4)
		if FLOOR.has_point(to):
			_mud(from_, 12.0, to, 600 + i * 3 % many * 40)


func _mud(from_: Vector2, high_: float, to: Vector2, flies: int) -> void:
	var g := Mire.Gob.new()
	g.it = self
	g.from = from_
	g.from_high = high_
	g.goal = to.round()
	g.flies = flies
	g.position = from_
	get_parent().add_child(g)


func _sheds(hero: Hero) -> void:
	## Nobody broke it: out it slips, down through its hole, and leaves its coat there.
	var s := Mire.Husk.new()
	s.it = self
	s.dir = dir8((hero.global_position - global_position) / GROUND)
	s.position = global_position
	get_parent().add_child(s)
	_enter("slips")


# ---- Breach

func _locks(hero: Hero) -> void:
	## Out here, over him, and in there.
	from = (hero.global_position + hero.velocity * 0.2).clamp(FLOOR.position + Vector2(8, 8), FLOOR.end - Vector2(8, 8)).round()
	var off := (from - global_position) / GROUND
	var ahead := off.angle() if off.length() > 6.0 else way
	var best := 0
	var least := INF
	for i in 16:
		var to := from + Mire.way16(i) * 2.0 * Mire.LEAP
		var turn := absf(angle_difference(ahead, i * PI / 8.0))
		if not FLOOR.has_point(to):
			turn += 10.0 + to.distance_to(to.clamp(FLOOR.position, FLOOR.end)) * 0.1
		elif not _free(from, to):
			turn += 5.0
		if turn < least:
			least = turn
			best = i
	leap_way = best
	goal = (from + Mire.way16(best) * 2.0 * Mire.LEAP).round()
	_enter("locks")
	_marks(marker, from, RINGS[0])
	_marks(landing, goal, RINGS[1])


func _leaps_out() -> void:
	global_position = ((from + goal) / 2.0).round()
	dir = dir8(Mire.way16(leap_way) / GROUND)
	aim = dir
	out = false
	in_ = false
	_enter("leaps")
	hole = Mire.Hole.opens(get_parent(), from)
	Mire.Once.burst(get_parent(), from + Vector2(0, 1))
	_leaps(null, 0)


func _leaps(hero: Hero, ms: int) -> void:
	var i := mini(11, ms / STEP_MS)
	long_.frame = leap_way * long_.hframes + i
	var a := spans()
	under.position = (a[0] + a[1]) / 2.0 - global_position
	under.lies(leap_way * PI / 8.0, maxf(9.0, Mire.far(a[0], a[1]) / 2.0), 11.0)
	if hero and i >= 1 and not out:
		out = true
		marker.land()
		Game.shake(4, 220)
		Mire.Once.crown(get_parent(), from, float(RINGS[0]) - 13.0, 7)
		if roused:
			_flung(from, 80.0)
		if marker.holds(hero.global_position):
			harms(hero, "breach", from)
	if i >= 5 and i < 11 and is_instance_valid(hole) and hole.position == from:
		hole.closes(5 * STEP_MS)
		hole = Mire.Hole.opens(get_parent(), goal)
	if hero and i >= 6 and not in_:
		in_ = true
		landing.land()
		Game.shake(4, 220)
		Mire.Once.splash(get_parent(), goal + Vector2(0, 6))
		Mire.Once.crown(get_parent(), goal, float(RINGS[1]) - 13.0, 7)
		_flung(goal, 72.0)
		if landing.holds(hero.global_position):
			harms(hero, "dive", goal)


func _landed(hero: Hero) -> void:
	if is_instance_valid(hole):
		hole.closes(160)
	global_position = goal
	heaved = goal
	left_ -= 1
	if left_ > 0:
		_enter("hunts")
	else:
		_surfaces(hero)


# ---- Stitch

func _threads(hero: Hero) -> void:
	seams.clear()
	var ways := [2, 3, 5, 6, 4]
	var first: int = ways[randi() % 5] if not roused else [2, 3][randi() % 2]
	_seam(hero.global_position, first)
	if roused:                                         # and one across it
		_seam(hero.global_position, [5, 6][randi() % 2])
	if seams.is_empty():                               # (he stands where there is no room for one)
		left_ = 1
		_enter("hunts")
		return
	_enter("threads")
	for s in seams:
		var m := Marker.new()
		m.z_index = -1
		get_parent().add_child(m)
		var d := Mire.way16(s[1])
		_marks(m, s[0] - d * Mire.STITCH, BAND, d * 2.0 * Mire.STITCH)
		dashes.append(m)


func _seam(through: Vector2, k: int) -> void:
	## As many stitches as there is room for, and he stands in the middle of one.
	var d := Mire.way16(k)
	var got := []
	for n in range(-4, 5):
		var at := (through + d * n * (2.0 * Mire.STITCH + GAP)).round()
		var a := at - d * Mire.STITCH
		var b := at + d * Mire.STITCH
		if FLOOR.has_point(a) and FLOOR.has_point(b) and _free(a, b, 5.0):
			got.append([at, k, false])
	if got.size() > 1 and randi() % 2:                 # from the other end
		got.reverse()
		for s in got:
			s[1] = k + 8
	if got:
		got[0][2] = true
		seams.append_array(got)


func _sews(hero: Hero, ms: int) -> void:
	var every: int = SEWS[int(roused)]
	while sewn < seams.size() and ms >= sewn * every:
		var s: Array = seams[sewn]
		var one := Mire.Loop.new()
		one.it = self
		one.way = s[1]
		one.position = s[0]
		one.set_meta("i", sewn)
		get_parent().add_child(one)
		global_position = s[0]
		Game.shake(2, 90)
		Mire.Once.along(get_parent(), s[0], s[1], 15.0)
		dashes[sewn].land()
		if dashes[sewn].holds(hero.global_position):
			harms(hero, "stitch", s[0] - Mire.way16(s[1]) * Mire.STITCH)
		sewn += 1


func _loops() -> Array:
	return get_tree().get_nodes_in_group("loops")


func _dries_first() -> void:
	for one: Mire.Loop in _loops():
		if seams[one.get_meta("i")][2]:
			one.dries = Game.now() + 150


func _tightens() -> void:
	_enter("pulls")
	_unmarked()
	for one: Mire.Loop in _loops():
		one.tautens(BAND)


func _slams_at(i: int) -> int:
	return TIGHT + (seams.size() - 1 - i) * int(SLAMS[int(roused)])


func _pulls(ms: int) -> void:
	## The last one first.
	for one: Mire.Loop in _loops():
		var at := _slams_at(one.get_meta("i"))
		if one.marker.landed_at < 0:
			one.marker.progress = clampf(float(ms) / at, 0.0, 1.0)
		if one.pulled < 0 and ms >= at - STEP_MS:
			one.pulled = Game.now()


func slams(one: Mire.Loop) -> void:
	one.marker.land()
	Game.shake(2, 120)
	Mire.Once.along(get_parent(), one.global_position, one.way, 15.0)
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if hero and one.holds(hero.global_position):
		harms(hero, "tight", one.global_position)


func cut(one: Mire.Loop, dmg: int, at: Vector2, tier: Dictionary) -> void:
	## The thread is cut, and all of the seam is only dry mud.
	if not state in ["sews", "holds", "pulls"]:
		return
	global_position = _stand(one.global_position)
	for other: Mire.Loop in _loops():
		other.breaks()
	_unmarked()
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	aim = dir8((hero.global_position - global_position) / GROUND) if hero else 2
	dir = aim
	shaken = true
	left_ = 0
	Mire.Once.burst(get_parent(), global_position + Vector2(0, 1))
	_breaks()
	take_hit(dmg + roundi(max_hp * WHOLE), at, tier)


func _unmarked() -> void:
	for m in dashes:
		m.queue_free()
	dashes.clear()
	marker.visible = false
	landing.visible = false


# ---- Gulp

func _opens(hero: Hero) -> void:
	## Near him, but not under him.
	var best := POOL.get_center()
	var least := INF
	for i in 24:
		var p := POOL.position + Vector2(randf(), randf()) * POOL.size
		var off := absf(Mire.far(p, hero.global_position) - 82.0)
		if off < least:
			least = off
			best = p
	global_position = best.round()
	maw = Mire.Maw.new()
	maw.position = global_position
	get_parent().add_child(maw)
	Game.shake(2, 600)
	sewn = 0
	_enter("whirls")


func _coughs(hero: Hero, ms: int) -> void:
	## It coughs up mud while it pulls: one gob for him, the others round about.
	if ms < 700 + sewn * int(COUGHS[int(roused)]) or ms > _long("whirls") - 400:
		return
	sewn += 1
	var many := 6 if roused else 4
	var a := randf() * TAU
	for i in many:
		var to := hero.global_position + hero.velocity * 0.5 if i == 0 else global_position + Vector2.from_angle(a + i * TAU / many) * Vector2(1, 0.62) * randf_range(62.0, 140.0)
		_mud(global_position + Vector2(0, 2), 6.0, to.clamp(FLOOR.position, FLOOR.end), 680 + i * 36)


func _whirls(hero: Hero, ms: int, dt: float) -> void:
	_coughs(hero, ms)
	var off := (global_position - hero.global_position) / Vector2(1, 0.62)
	var wide := maw.wide()
	if hero.dead or hero.frozen() or ms < 420 or off.length() > wide + 8.0 or Game.now() < hero.toss_from + Hero.TOSS_MS:
		return
	var k := clampf(off.length() / Mire.Maw.WIDE, 0.0, 1.0)
	var draws := lerpf(DRAWS[0], DRAWS[1], k) * (1.1 if roused else 1.0)
	hero.move_and_collide((off.normalized() + off.orthogonal().normalized() * 0.35) * Vector2(1, 0.62) * draws * dt)          # and round with it
	if off.length() < LIPS and Game.now() >= hero.safe_until:
		_swallows(hero)


func _swallows(hero: Hero) -> void:
	held = hero
	blows = 0
	chewed = 0
	turns = false
	blow_at = Game.now() + 200
	hero.velocity = Vector2.ZERO
	hero.swing = {}
	hero.queued = false
	hero.visible = false
	hero.set_physics_process(false)
	global_position = _stand(global_position)
	aim = 2
	dir = 2
	maw.shuts()
	Game.shake(3, 220)
	Mire.Once.burst(get_parent(), global_position + Vector2(0, 1))
	_enter("gulps")


func _from_inside(hero: Hero, t: int) -> void:
	## Dark, and wet. But he has a sword.
	hero.global_position = global_position + Vector2(0, 2)
	var pressed := Input.is_action_just_pressed("attack") or hero.touch_attack
	hero.touch_attack = false
	hero.touch_step = false
	if pressed and t >= blow_at:
		blow_at = t + 230
		blows += 1
		take_hit(Hero.BASE_DAMAGE, global_position + Vector2(0, 6), {"flash_frames": 2, "hitstop_ms": 50, "shake_px": 3, "shake_ms": 140})
		if dead:
			return
		if blows >= BLOWS:
			_hiccups(hero)
			return
	if state == "chews" and (t - state_at) / (8 * STEP_MS) >= chewed and t - state_at >= chewed * 8 * STEP_MS + 4 * STEP_MS:
		chewed += 1
		hero.safe_until = 0
		harms(hero, "chew", global_position)
		if hero.dead:
			_lets_go(hero, put(26, 0, 0))
			_rest(rest_ms)


func _lets_go(hero: Hero, off: Vector2) -> void:
	held = null
	hero.global_position = (global_position + off).clamp(Vector2(Stage.LEFT + 10, 46), Vector2(Stage.RIGHT - 10, 296))
	hero.visible = true
	hero.touch_attack = false
	hero.set_physics_process(true)


func _hiccups(hero: Hero) -> void:
	_lets_go(hero, put(26, 0, 0))
	hero.toss_from = Game.now()                        # out, high, and on his feet
	hero.toss_way = Vector2.from_angle(dir * PI / 4.0) * Vector2(1, 0.62) * 34.0 / (Hero.TOSS_MS / 1000.0)
	hero.safe_until = Game.now() + Hero.TOSS_MS + 400
	Mire.Words.say(get_parent(), global_position + Vector2(0, -60), "HIC!", 22.0, 12.0)
	Bedtime.Sparks.fly(get_parent(), global_position + Vector2(0, -44), 16, 8.0, 10.0)
	shaken = true
	left_ = 0
	_breaks()


func _roomiest() -> int:
	## Where there is most room, and no column in the way: there it spits.
	var best := 2
	var most := -INF
	for i in 8:
		var room := 0.0
		while room < 170.0:
			var there := global_position + Vector2.from_angle(i * PI / 4.0) * Vector2(1, 0.62) * (room + 8.0)
			if not FLOOR.has_point(there) or not _free(global_position, there):
				break
			room += 8.0
		if room > most:
			most = room
			best = i
	return best


func _out_with(hero: Hero) -> void:
	struck = true
	if held == null:
		return
	dir = aim
	_lets_go(hero, put(30, 0, 0))
	hero.safe_until = 0
	Game.shake(3, 200)
	harms(hero, "spit", global_position)
	hero.toss_from = hero.stop_until
	hero.toss_way = Vector2.from_angle(dir * PI / 4.0) * Vector2(1, 0.62) * 104.0 / (Hero.TOSS_MS / 1000.0)
	hero.safe_until = hero.toss_from + Hero.TOSS_MS + 400


# ---- the end

func on_death() -> void:
	super()
	if held:
		_lets_go(held, put(28, 0, 0))
	_unmarked()
	under.lies(0.0, 0.0, 0.0)
	long_.visible = false
	sprite.visible = true
	var spot := _stand(global_position)
	if state in UNDER:
		global_position = spot
	if is_instance_valid(maw):
		maw.shuts()
	for n in get_tree().get_nodes_in_group("mire"):
		if n is Mire.Loop:
			n.breaks()
		else:
			n.goes()
	Mire.Shards.fly(get_parent(), global_position, 16, 18.0, 60.0)


func _end(hero: Hero) -> void:
	## The mud falls off her, and the water comes back.
	if anim != "death" and marsh.flooded < 0:
		marsh.floods(global_position)
	super(hero)
