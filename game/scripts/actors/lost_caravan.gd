class_name LostCaravan
extends Boss
## The Lost Caravan (docs/script/arc-3-through-a-window.md, chapter 7), a wagon in the fog that wants all there is. Nothing pulls it: two hands
## come out of the dark under its canvas and haul it along. What it plays with is in fogbound.gd. The numbers are the preview page's, too
## (page/js/boss-data.js, combat-caravan.js):
## Mine!: arms shoot out of it, straight from its mouth or round from its side, each along its lane. What a hand takes from Lio is a light; it is
## loaded, and shines through the canvas. Every blow on the wagon shakes one out, and who picks it up in time has it back. A blow on an arm
## makes it let go.
## Lost Cargo: it throws its load at him, and all of it goes to pieces on the floor. The wrecks lie about, and a blow bats one back into it.
## All of It!: it drives from piece to piece and loads them up again. If the last one is gone, it brakes so hard that a wheel comes off.
## Through the Fog: out it drives, and its lanterns show where it comes in again, right across. What stands in its way there costs it a wheel:
## a column, or a piece of its own cargo.
## Circle the Wagons: its bells call barrel carts out of the fog, and all of them drive round him, closer and closer, until every hand grabs for
## the middle. A blow breaks a cart, and there is a gap.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that
## time (none: it loops, or has a way of its own).
const OWN := {
	"lurks": [950, 760, "run", []],
	"across": [0, 0, "run", []],
	"skids": [332, 332, "skid", [0, 1, 2, 3]],
	"swerves": [581, 581, "skid", [0, 1, 0, 1, 1, 2, 3]],
	"dazed": [3000, 2600, "daze", []],
	"bulges": [668, 520, "reach_windup", [0, 1, 2, 3]],
	"grabs": [0, 0, "reach", []],
	"folds": [166, 166, "reach", [4, 5]],
	"rummages": [668, 540, "throw_windup", [0, 1, 2, 3]],
	"throws": [498, 498, "throw", [0, 1, 2, 3, 4, 5]],
	"digs": [668, 520, "dig", [0, 1, 2, 3]],
	"drives": [0, 0, "run", []],
	"rears": [668, 500, "call_windup", [0, 1, 2, 3]],
	"calls": [830, 664, "call", [0, 1, 2, 3, 4, 3, 4, 5]],
	"circles": [3500, 3300, "run", []],
	"closes": [760, 640, "reach_windup", [1, 2, 3, 3]],
	"knots": [0, 0, "reach", []],
}
const EVERY := {"throw": [7000, 6000], "gather": [6500, 5500], "fog": [17000, 14500], "circle": [21000, 18500]}
const HARM := {"reach": 0.9, "throw": 0.9, "gather": 1.2, "fog": 1.2, "circle": 1.3, "cart": 0.7, "comes": 1.2}
const GIVES := 0.6                                     # of what it took from him, a light has so much
const TREAD := 37.7                                    # px/s: its hands are drawn to hold the ground at this as it hauls itself along,
const RUN := 216.0                                     # and as it drives
const NEAR := Vector2(116, 88)                         # px: its arms are after who is no further off than this
const ROOM := [52.0, 74.0, 52.0, 24.0]                 # its middle stays so far off the arena's left, top, right and lower edge
const OUTSIDE := 92.0                                  # px beyond the edge nothing is seen of it any more
const FLOOR := Rect2(Stage.LEFT + 12, 46, Stage.WIDE.size.x - 24, 246)
const LANE := 17.0                                     # px: half as wide as its way
const ARM := 17.0                                      # and an arm's
const BODY := [-27.0, 46.0]                            # from its hind wheels to its hands
const CARGO := [3, 4]
const TRAIN := [4, 5]                                  # carts that follow it round,
const TAIL := 3                                        # and through the fog, in the second half
const FIRST := 62.0                                    # px behind its middle: the first of them,
const APART := 44.0                                    # and from one to the next
const RING := [88.0, 54.0]                             # px: how far off it goes round him, at first and at last
const GRAB := 31.0                                     # px round the middle: there all of them reach
const LOAD := 5                                        # lights that show
const SLEWS := [1, 1, 2, 2, 2, 2, 1, 1]                # without that wheel it slides round to this side, and the gap is seen

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var plain := true                                      # its last move was only a grab
var loot: Array = []                                   # what it took from Lio: how much each light is worth
var from := Vector2.ZERO                               # it slides from here
var goal := Vector2.ZERO                               # to there
var heading := Vector2.RIGHT
var on := 0.0                                          # px along its road
var more := 0                                          # times that it still comes across
var side := -1.0                                       # it comes in from the left (-1), or from the right
var middle := Vector2.ZERO                             # it goes round this,
var spin := 1.0                                        # this way round (1: clockwise),
var turn := 0.0                                        # and is here now
var got := false                                       # they had him
var fetches: Array = []                                # the pieces along its road: [the piece, how far along it lies]
var trail := PackedVector2Array()                      # where it has been, a point every 2 px
var bend := 1.0
var fog := Fogbound.Fog.new()
var ruts := Fogbound.Ruts.new()
var road := Fogbound.Lane.new()
var arms: Array = []
var carts: Array = []
var wheel: Fogbound.Wheel
var glows := Node2D.new()
var burnt := false


func _ready() -> void:
	super()
	high = 22.0
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = NEAR
	rest_ms = 850
	for k in ["smash-hit", "crash", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	for k in ["hand", "sleeve", "cargo", "crash", "wheel", "cart", "light", "mine"]:
		pages.append(Game.tex(Fogbound.SHEET % k))
	glows.draw.connect(_shines)
	sprite.add_child(glows)
	road.mark(PackedVector2Array([Vector2(-60, -60), Vector2(-40, -60)]), LANE)       # (drawn once behind the closed screen, as the marker is)
	for n in [fog, ruts, road]:
		get_parent().add_child.call_deferred(n)
	again = {"throw": 0, "gather": 0, "fog": 0, "circle": 0}
	position = Vector2(Stage.LEFT - OUTSIDE, 132)
	dir = 0
	aim = 0
	remove_from_group("foe")
	attack = "comes"
	state = "lurks"
	state_at = -1
	play("run")


func _begins() -> void:
	## The screen has opened: fog, and two lights in it.
	var t := Game.now()
	again = {"throw": t + 4500, "gather": t + 7000, "fog": t + 14000, "circle": t + 22000}      # one after another
	road.visible = false
	road.mark(PackedVector2Array([position, Vector2(104, 132)]), LANE)
	road.visible = false
	_enter("lurks")


# ---- where things are

func put(f: float, r: float, z: float) -> Vector2:
	## Where a place on it is seen, from its own spot: so far ahead of its middle, to its right, and up.
	var a := dir * PI / 4.0
	return Vector2(f * cos(a) - r * sin(a), (f * sin(a) + r * cos(a)) * FLAT - z)


func here() -> bool:
	## It is on the floor, not out in the fog.
	return global_position.x > Stage.LEFT + 6.0 and global_position.x < Stage.RIGHT - 6.0


func drives() -> bool:
	return state in ["across", "drives", "circles", "swerves"]


func inside(p: Vector2) -> Vector2:
	## There, or as near to it as one can walk.
	p = p.clamp(FLOOR.position, FLOOR.end)
	for c in _columns():
		var foot := c.grow_individual(8, 4, 8, 8)
		if foot.has_point(p):
			p.y = foot.position.y if p.y < c.get_center().y else foot.end.y
	return p


func nearest(at: Vector2) -> Vector2:
	## All of it can be struck, from its hind wheels to its hands.
	var way := Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT)
	return Geometry2D.get_closest_point_to_segment(at, global_position + way * BODY[0], global_position + way * (BODY[1] - 10.0))


func _columns() -> Array[Rect2]:
	var feet: Array[Rect2] = []
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32.0 and s.shape.size.y <= 32.0:
			feet.append(Rect2(s.global_position - s.shape.size / 2.0, s.shape.size))
	return feet


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func _open(spot: Vector2) -> bool:
	return _room().grow(1).has_point(spot) and not _shut(spot)


func _cargo() -> Array:
	return get_tree().get_nodes_in_group("cargo").filter(func(p): return p.lies())


func trail_far() -> float:
	return maxf(0.0, (trail.size() - 1) * 2.0)


func behind(gap: float) -> Vector2:
	## Where it was, so many px ago.
	return trail[clampi(trail.size() - 1 - roundi(gap / 2.0), 0, trail.size() - 1)] if trail else global_position


# ---- what it takes, and gives back

func harm_of(move: String) -> int:
	return roundi(damage * float(HARM[move]))


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	if move != "reach" and move != "throw":
		blow["knockback_px"] = 26
	hero.take_hit(harm_of(move), at, blow, 0)
	return true


func takes(hero: Hero, at: Vector2) -> int:
	## A hand has got him. It pulls, and has a light of his.
	if not harms(hero, "reach", hero.global_position * 2.0 - at):
		return 0
	got = true
	Fogbound.Shout.mine(get_parent(), hero.global_position + Vector2(0, -54))
	Fogbound.sparks(get_parent(), hero.global_position + Vector2(0, -10), 8, 7.0, 12.0)
	return maxi(1, roundi(harm_of("reach") * GIVES))


func loads(worth: int) -> void:
	loot.append(worth)
	if loot.size() > LOAD:
		loot[0] += loot.pop_back()


func _spills(towards: Vector2) -> void:
	## A light falls out, at the feet of who struck it.
	if loot.is_empty():
		return
	var way := global_position.direction_to(towards).rotated(randf_range(-0.5, 0.5))
	Fogbound.Light.falls(self, global_position + Vector2(0, -34), nearest(towards) + way * 30.0, loot.pop_back())


func stung(dmg: int, at: Vector2, tier: Dictionary, _where: Vector2) -> void:
	## One of its arms was struck.
	take_hit(dmg, at, tier)


func bumped(piece: Fogbound.Piece) -> void:
	## Its own cargo comes back.
	_spills(piece.global_position)
	take_hit(maxi(1, roundi(max_hp * 0.03)), piece.global_position, {"flash_frames": 2, "hitstop_ms": 60, "shake_px": 3, "shake_ms": 180})


func _shines() -> void:
	const AT := [[-9, 0, 38], [7, 7, 33], [-1, -6, 41], [12, -1, 38], [-15, 5, 31]]
	for i in loot.size():
		Fogbound.Light.under_cloth(glows, put(AT[i][0], AT[i][1], AT[i][2]), i)


func _process(dt: float) -> void:
	super(dt)
	glows.queue_redraw()
	fog.lamps = [] as Array[Vector3]
	fog.eyes = 0
	if dead:
		return
	if state == "lurks" and state_at >= 0:             # two eyes in the fog
		var k := clampf(float(Game.now() - state_at) / _long("lurks"), 0.0, 1.0)
		var edge := float(Stage.LEFT if side < 0.0 else Stage.RIGHT)
		for x in [7.0, 22.0]:
			fog.lamps.append(Vector3(edge - side * (x - 12.0 * (1.0 - k)), global_position.y - 24.0, lerpf(3.0, 13.0, minf(1.0, k * 1.6)) + 1.2 * sin(Game.now() / 60.0 + x)))
		fog.eyes = 2
	elif global_position.x > Stage.LEFT - 40.0 and global_position.x < Stage.RIGHT + 40.0:
		var at := global_position + put(23, 0, 15)
		fog.lamps.append(Vector3(at.x, at.y, 27.0))


# ---- how it goes on

func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	attack = move
	plain = false
	struck = false
	got = false
	marker.visible = false
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _gait(_far: float) -> bool:
	speed = TREAD
	play("walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # now it wants all of it: the fog closes in, and the train comes
		roused = true
		rest_ms = 520
		fog.wants = 22.0
		fog.wants_low = 1.0
		_took("circle")
		_enter("rears")
		return
	var lies := _cargo().size()
	var may := again.keys().filter(func(k): return _can(k))
	if lies < 2:
		may.erase("gather")
	if lies > 2:
		may.erase("throw")
	if may and (plain or ((hero.global_position - global_position) / reach).length() > 1.0):        # by turns: a grab, then something else
		match "gather" if "gather" in may else may.pick_random():
			"throw":
				_took("throw")
				_enter("rummages")
			"gather":
				_took("gather")
				_maps()
				_enter("digs")
			"fog":
				_took("fog")
				more = 3 if roused else 2
				_leaves()
				_enter("digs")
			"circle":
				_took("circle")
				_enter("rears")
	else:
		super(hero)


func _enter(next: String, act := "") -> void:
	state = next
	state_at = Game.now()
	anim = ""
	play(act if act else OWN[next][2])


func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


# ---- Mine!

func _windup(hero: Hero) -> void:
	attack = "reach"
	plain = true
	got = false
	marker.visible = false
	bend = -bend
	arms = []
	for i in ([0.0, bend, -bend] if roused else [0.0, bend]):
		var a := Fogbound.Arm.new()
		a.him = self
		a.waits = _long("bulges") + arms.size() * 170.0
		a.from_high = 33.0 if i == 0.0 else 30.0
		a.lane.mark(_way_to(hero.global_position, i), ARM)
		a.set_meta("bend", i)
		get_parent().add_child(a)
		arms.append(a)
	aim = dir8(hero.global_position - global_position)
	_enter("bulges")


func _way_to(at: Vector2, round_: float, past := 20.0) -> PackedVector2Array:
	## Over the floor to there: straight out of its mouth and on past it, or out at its side, and round.
	at = at.clamp(Vector2(Stage.LEFT + 8, 40), Vector2(Stage.RIGHT - 8, 300))
	if round_ == 0.0:
		var a := global_position + put(21, 0, 0)
		return PackedVector2Array([a, at + a.direction_to(at) * past])
	var a := (global_position + put(-3, -11.0 * round_, 0)) / Fogbound.GROUND
	var b := at / Fogbound.GROUND
	var out := a.direction_to(b).orthogonal() * round_ * clampf(a.distance_to(b) * 0.62, 44.0, 78.0)
	var way := PackedVector2Array()
	for i in 14:
		way.append(a.bezier_interpolate(a + out, b + out, b - out.normalized() * 3.0, i / 13.0) * Fogbound.GROUND)
	return way


func _reaches(hero: Hero, t: int) -> void:
	## Its lanes follow him, and then they stay.
	if t - state_at < _long("bulges") * 0.42:
		_face(hero.global_position - global_position)
		for a in arms:
			var p: float = a.lane.progress
			a.lane.mark(_way_to(hero.global_position, a.get_meta("bend")), ARM)
			a.lane.progress = p


func _all_home() -> bool:
	arms = arms.filter(func(a): return is_instance_valid(a) and not a.is_queued_for_deletion())
	return arms.is_empty()


# ---- Lost Cargo

func _throws(hero: Hero) -> void:
	struck = true
	var lying := _cargo()
	var n: int = CARGO[int(roused)]
	while lying.size() + n > 7:
		lying.pop_front().goes()
	var goals: Array = []
	var first := randf() * TAU
	for i in n:
		var at := hero.global_position + hero.velocity * 0.3
		if i:
			at += Vector2.from_angle(first + i * TAU / (n - 1)) * Vector2(1, 0.72) * randf_range(38.0, 56.0)
		at = inside(at.round())
		for turns in 8:                                # not in a heap
			if goals.all(func(q): return q.distance_to(at) > 26.0):
				break
			at = inside((hero.global_position + Vector2.from_angle(first + turns * 0.8) * Vector2(1, 0.72) * randf_range(36.0, 74.0)).round())
		goals.append(at)
		var p := Fogbound.Piece.new()
		p.him = self
		p.kind = i % 3
		p.from = global_position + (put(52, 0, 0) if i == 0 else put(14, 0, 0))
		p.from_high = 56.0 if i == 0 else 32.0
		p.goal = at
		p.waits = i * 130.0
		p.takes = 640.0 if roused else 740.0
		get_parent().add_child(p)


# ---- on its wheels

func _rolls(to: Vector2, hero: Hero, harms_ := true) -> void:
	## On to there, over whoever is in the way.
	var way := to - global_position
	global_position = to
	if way.length() < 0.01:
		return
	heading = way.normalized()
	_face(way)
	var last := trail[-1] if trail else to
	while last.distance_to(to) >= 2.0:
		last = last.move_toward(to, 2.0)
		trail.append(last)
		for s in [-14.4, 14.4]:
			ruts.at(last + put(-19, s, 0))
	if here() != is_in_group("foe"):
		if here():
			add_to_group("foe")
		else:
			remove_from_group("foe")
	if harms_:
		var ahead := Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT)
		var p := Geometry2D.get_closest_point_to_segment(hero.global_position, to + ahead * BODY[0], to + ahead * BODY[1])
		if ((hero.global_position - p) / Fogbound.GROUND).length() < LANE:
			harms(hero, attack, p - heading * 8.0)


func _sets_off() -> void:
	road.land()
	on = 0.0
	trail = PackedVector2Array([global_position])
	Fogbound.dust(get_parent(), global_position + put(-24, 0, 0))


func _maps() -> void:
	## Its road from piece to piece, the nearest one first.
	var left := _cargo()
	var stops: Array = []
	var at := global_position
	while left and stops.size() < 5:
		left.sort_custom(func(a, b): return a.global_position.distance_to(at) < b.global_position.distance_to(at))
		var p: Fogbound.Piece = left.pop_front()
		stops.append(p)
		at = p.global_position
	var knots: Array = [global_position]
	for p in stops:
		knots.append(p.global_position)
	var room := _room()
	knots.append((knots[-1] + knots[-2].direction_to(knots[-1]) * 30.0).clamp(room.position, room.end))
	var way := PackedVector2Array()
	var legs := knots.size() - 1
	var per := 22 / legs
	for i in legs:
		var a: Vector2 = knots[maxi(0, i - 1)]
		var d: Vector2 = knots[mini(legs, i + 2)]
		for j in per:
			way.append(knots[i].cubic_interpolate(knots[i + 1], a, d, float(j) / per))
	way.append(knots[-1])
	road.mark(way, LANE)
	fetches = []
	for p in stops:
		var best := 0
		for i in road.fine.size():
			if road.fine[i].distance_squared_to(p.global_position) < road.fine[best].distance_squared_to(p.global_position):
				best = i
		fetches.append([p, best * Fogbound.Lane.SEG])
	fetches.sort_custom(func(a, b): return a[1] < b[1])
	aim = dir8(road.at(24.0) - global_position)


func _beyond() -> float:
	## Out there on that side nothing is seen of it.
	return Stage.LEFT - OUTSIDE if side < 0.0 else Stage.RIGHT + OUTSIDE


func _leaves() -> void:
	## Out into the fog, by the nearer edge.
	side = -1.0 if global_position.x < Stage.MIDDLE else 1.0
	road.mark(PackedVector2Array([global_position, Vector2(_beyond(), global_position.y)]), LANE)
	aim = 4 if side < 0.0 else 0


func _lurks(hero: Hero) -> void:
	## Where it comes in again.
	side = -side if randf() < 0.4 else side
	more -= 1
	_enter("lurks")
	_aims(hero)
	dir = aim
	carts = []


func _aims(hero: Hero) -> void:
	var y := clampf(roundf(hero.global_position.y), 64.0, 290.0)
	for c in _columns():                               # right beside a column, or well clear of it
		var off := y - c.get_center().y
		if absf(off) < 15.0:
			y = c.get_center().y + (15.0 if off >= 0.0 else -15.0)
	var a := Vector2(_beyond(), y)
	var b := Vector2(Stage.MIDDLE - side * 34.0, y) if more == 0 else Vector2(a.x - side * (Stage.WIDE.size.x + 2.0 * OUTSIDE + (TAIL * APART if roused else 0.0)), y)
	global_position = a
	aim = 0 if side < 0.0 else 4
	var p := road.progress
	road.mark(PackedVector2Array([a, b]), LANE)
	road.progress = p


func _follow(n: int) -> void:
	## Carts for its train.
	carts = []
	for i in n:
		var c := Fogbound.Cart.new()
		c.him = self
		c.gap = FIRST + i * APART
		get_parent().add_child(c)
		carts.append(c)


func _no_train(at_once := true) -> void:
	for i in carts.size():
		var c = carts[i]
		if is_instance_valid(c):
			if at_once or not c.rides():
				c.goes()
			else:                                      # one after the other
				c.fades_at = Game.now() + i * 90
	carts = []


func _snag() -> bool:
	## Something in its way catches its wheel: a column; or, in the fog, what it can't see, its own cargo.
	if not here():
		return false
	for c in _columns():
		var off := (global_position + heading * 12.0 - c.get_center()).abs()
		if off.x < 12.0 and off.y < 17.0:
			FX.impact(get_parent(), "crash", c.get_center() + Vector2(0, -8))
			return true
	if attack == "fog":
		for p: Fogbound.Piece in _cargo():
			var off: Vector2 = (global_position + heading * 16.0 - p.global_position).abs()
			if off.x < 10.0 and off.y < 11.0:
				p.breaks()
				return true
	return false


func _swerves() -> void:
	## Off comes a wheel, and it slides on without it.
	struck = true
	road.visible = false
	Game.shake(4, 280)
	wheel = Fogbound.Wheel.new()
	wheel.position = global_position + put(16.5, 14.4, 0)
	get_parent().add_child(wheel)
	Fogbound.dust(get_parent(), wheel.position)
	from = global_position
	goal = from
	for far: float in [58.0, 72.0, 44.0, 88.0, 30.0, 104.0, 16.0]:
		var at := (from + heading * far).clamp(_room().position, _room().end)
		if _open(at):
			goal = at
			break
	wheel.way = inside(goal + Vector2(-38, 27)) - wheel.position                                     # before it, where it is seen
	_no_train()
	_enter("swerves")


func _mends() -> void:
	## A hand goes for the wheel.
	var a := Fogbound.Arm.new()
	a.him = self
	a.waits = 1.0
	a.stays = 160.0
	a.grabs = false
	a.brings = wheel
	a.to_high = 5.0
	a.lane.mark(_way_to(wheel.position + Vector2(0, -2), 0.0, 0.0), ARM)
	a.lane.visible = false
	get_parent().add_child(a)
	arms = [a]


# ---- Circle the Wagons

func _middle(hero: Hero) -> void:
	## Its way round him, from where it stands on.
	middle = hero.global_position.clamp(Vector2(Stage.LEFT + 92, 132), Vector2(Stage.RIGHT - 92, 232)).round()
	turn = ((global_position - middle) / Fogbound.GROUND).angle()
	spin = 1.0 if (global_position - middle).cross(Vector2.from_angle(dir * PI / 4.0)) >= 0.0 else -1.0
	var way := PackedVector2Array()
	for i in Fogbound.Lane.MOST:
		way.append(middle + Vector2.from_angle(turn + spin * TAU * i / (Fogbound.Lane.MOST - 1)) * Fogbound.GROUND * RING[0])
	road.mark(way, LANE)


func _round(ms: int) -> Vector2:
	var u := clampf(float(ms) / _long("circles"), 0.0, 1.0)
	var r := lerpf(RING[0], RING[1], u * u * (3.0 - 2.0 * u))
	var dt := get_physics_process_delta_time()
	turn += spin * RUN * dt / (r * Vector2(sin(turn), 0.62 * cos(turn)).length())             # as fast on the screen all the way round
	var at := middle + Vector2.from_angle(turn) * Fogbound.GROUND * r
	var k := clampf(ms / 420.0, 0.0, 1.0)
	return global_position.move_toward(at, RUN * dt * 1.25) if k < 1.0 else global_position.move_toward(at, RUN * dt * 1.6)


func _closes() -> void:
	## They stop, and every hand goes for the middle.
	marker.mark(middle, GRAB)
	aim = dir8(middle - global_position)
	arms = []
	for c in carts.filter(func(q): return is_instance_valid(q) and q.rides()) + [self]:
		var a := Fogbound.Arm.new()
		var at: Vector2 = c.global_position
		a.him = self
		a.grabs = false
		a.from_high = 26.0 if c == self else 17.0
		a.to_high = 10.0
		var end := middle + (at - middle).normalized() * Vector2(9, 6)
		var start := at + (Vector2.from_angle(aim * PI / 4.0) * Vector2(14, 5) if c == self else Vector2.ZERO)
		a.lane.mark(PackedVector2Array([start, end]), ARM)
		a.lane.visible = false
		a.waits = maxf(1.0, _long("closes") - a.lane.total / Fogbound.Arm.OUT * 1000.0)
		a.stays = 1500.0
		get_parent().add_child(a)
		arms.append(a)
	_enter("closes")


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := minf(1.0, float(ms) / maxi(1, _long(state)))
	var over := k >= 1.0
	var dt := get_physics_process_delta_time()
	match state:
		"lurks":
			if attack == "fog" and k < 0.45:
				_aims(hero)
			if road.visible:
				road.progress = k
			if over:
				_sets_off()
				if attack == "fog" and roused:
					_follow(TAIL)
				_enter("across")
		"across", "drives":
			on += RUN * dt * (minf(1.0, 0.35 + ms / 260.0) if state == "drives" or attack == "fog" and more and not here() and ms < 200 else 1.0)
			_rolls(road.at(on), hero)
			if state == "drives":
				for f in fetches:
					if is_instance_valid(f[0]) and f[0].lies() and on + 24.0 >= float(f[1]):
						f[0].taken()
						f.append(true)                 # it has that one
			if attack != "comes" and _snag():
				_swerves()
			elif on >= road.total:
				if state == "drives" and fetches and fetches[-1].size() < 3:
					_swerves()                         # it isn't there any more
				elif attack == "fog" and more > 0:
					_no_train()
					_lurks(hero)
				else:
					from = global_position
					goal = from + heading * 26.0
					Fogbound.dust(get_parent(), from + put(30, 0, 0))
					_no_train(false)
					_enter("skids")
		"skids":
			_rolls(from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k)), hero, k < 0.4)
			if over:
				if attack == "comes":
					aim = dir8(hero.global_position - global_position)
					_enter("rears")
				else:
					_rest(rest_ms)
		"swerves":
			_rolls(from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k)), hero, k < 0.4)
			aim = SLEWS[aim]
			if over:
				_enter("dazed")
		"dazed":
			if over and arms.is_empty() and is_instance_valid(wheel):
				_mends()
			elif over and _all_home():
				if is_instance_valid(wheel):
					wheel.queue_free()
				Game.shake(1, 100)
				_rest(200)
		"bulges":
			_reaches(hero, t)
			if over:
				_enter("grabs")
		"grabs":
			if _all_home():
				_enter("folds")
		"folds":
			if over:
				_rest(rest_ms)
		"rummages":
			_face(hero.global_position - global_position)
			if over:
				_enter("throws")
		"throws":
			if not struck and ms >= 83:
				_throws(hero)
			if over:
				_rest(rest_ms)
		"digs":
			road.progress = k
			if over:
				_sets_off()
				_enter("drives" if attack == "gather" else "across")
				if attack == "fog":
					more += 1                          # (this one is only its way out)
					heading = Vector2(side, 0)
		"rears":
			if attack == "circle" and k < 0.6:
				_middle(hero)
			if attack == "circle":
				road.progress = k * 0.45
			_face(hero.global_position - global_position)
			if over:
				_enter("calls")
				Fogbound.Shout.mine(get_parent(), global_position + Vector2(0, -92))
				Game.shake(2, 300)
		"calls":
			if attack == "circle":
				road.progress = 0.45 + 0.55 * k
			if over:
				if attack == "comes":
					_rest(450)
				else:
					road.land()
					trail = PackedVector2Array([global_position])
					_follow(TRAIN[int(roused)])
					_enter("circles")
		"circles":
			_rolls(_round(ms), hero)
			if over:
				_closes()
		"closes":
			_turn_to(middle)
			marker.progress = k
			if over:
				marker.land()
				Game.shake(3, 220)
				FX.impact(get_parent(), "smash-hit", middle + Vector2(0, -10))
				if marker.holds(hero.global_position):
					var has := takes(hero, middle)
					if has:
						for a in arms:
							a.stays = 420.0
						if is_instance_valid(arms[-1]):
							arms[-1].has = has
				_enter("knots")
		"knots":
			if _all_home():
				_no_train(false)
				_enter("folds")


func _turn_to(at: Vector2) -> void:
	aim = dir8(at - global_position)


func _striking() -> bool:
	return state in ["across", "drives", "swerves", "skids", "grabs", "knots", "throws"]


func _rest(ms: int) -> void:
	_let_go()
	super(ms)


func _let_go() -> void:
	## All its hands are home, its train is fog.
	for a in arms:
		if is_instance_valid(a):
			a.goes()
	arms = []
	_no_train()
	road.visible = false
	if is_instance_valid(wheel) and not wheel.is_queued_for_deletion():
		wheel.goes()
	if not dead and here():
		add_to_group("foe")


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	if state == "grabs" or state == "knots":
		return ms / Fogbound.STEP if ms < 2 * Fogbound.STEP else 2 + ms / Fogbound.STEP % 2
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or not here():
		return
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if dead:
		return
	_spills(at)
	if OWN.has(state):                                 # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)


func on_death() -> void:
	super()
	_let_go()
	remove_from_group("foe")
	for p in get_tree().get_nodes_in_group("cargo"):
		p.goes()
	for i in loot.size():                              # it all goes back to Lio
		Fogbound.Light.falls(self, global_position + Vector2(0, -30), global_position + Vector2.from_angle(i * 1.3 - 2.4) * Vector2(34, 22), loot[i], true)
	loot = []


func _end(hero: Hero) -> void:
	## It comes down, and the gust of it throws him back; then the fog burns away, from here outward.
	var lay := crashed
	if anim == "dissolve" and not burnt:
		burnt = true
		fog.burns(global_position)
	super(hero)
	if crashed and not lay and hero and not hero.dead:
		var off := hero.global_position - global_position
		var far := (off / Vector2(76, 40)).length()
		Fogbound.dust(get_parent(), global_position + Vector2(-30, 4))
		Fogbound.dust(get_parent(), global_position + Vector2(30, 4))
		if far < 1.0:
			var way := (off if off.length() > 2.0 else Vector2.DOWN).normalized()
			hero.kb_dir = way
			hero.kb_px = (1.0 - far) / (way / Vector2(76, 40)).length()
			hero.kb_from = Game.now()
			hero.kb_done = 0.0


func _free_it(hero: Hero) -> void:
	super(hero)
	var img := Image.create(144, 25, false, Image.FORMAT_RGBA8)                              # each of them has a shadow of its own
	img.fill(Color(1, 1, 1, 0))
	for s: Array in [[75, 15, 45, 9], [31, 19, 23, 5], [119, 16, 33, 7]]:
		var one := blob(s[2], s[3]).get_image()
		img.blend_rect(one, Rect2i(Vector2i.ZERO, one.get_size()), Vector2i(s[0] - s[2] / 2, s[1] - s[3] / 2))
	shadow.texture = ImageTexture.create_from_image(img)


func clear_of(to: Vector2) -> Vector2:
	## There are three of them, and the wagon: they need room, on the floor, beside the columns and off Lio's toes.
	var best := Vector2.ZERO
	var least := INF
	for x in range(-66, 67, 3):
		for y in range(-45, 46, 3):
			var off := Vector2(x, y)
			var at := global_position + off
			var toes := to - off
			if off.length() >= least or not Rect2(Stage.LEFT + 62, 86, Stage.WIDE.size.x - 124, 196).has_point(at) or absf(toes.x) < 62.0 and toes.y > -22.0 and toes.y < 20.0:
				continue
			if _columns().any(func(c): return Rect2(at - Vector2(58, 14), Vector2(116, 26)).intersects(c)):
				continue
			least = off.length()
			best = off
	return best
