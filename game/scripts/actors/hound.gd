class_name Hound
extends Boss
## The Gloomhound Alpha, a hunter (docs/characters/villains-and-bosses.md). Any boss's sheet gives it its strikes: here the
## Bite and the Howl. It has three moves of its own, with the numbers of the preview page (page/js/boss-data.js):
## Pounce: it crouches, leaps onto the place where Lio stood, and bites at once.
## The Hunt: it runs a half circle round him, its aim following him, then locks its line from behind and lunges along it
## (or pounces, over a column that stands in the way).
## The pack: at half its HP it howls, and two gloom-wolves come. Its later howls call them again.

## The states of its own moves: ms in the first and the second half of the fight, and the drawings shown over that time
## (none: they loop). It flies and lands in the drawings of its bite, lunges in those of its gallop, and springs into both in the
## bite's first.
const OWN := {
	"crouch": [530, 400, "attack_windup", [0, 1, 2, 3]],
	"leap": [320, 320, "attack", [0, 1, 1, 2]],
	"crash": [250, 250, "attack", [3, 4, 5]],
	"circle": [1900, 1500, "run", []],                 # at most: it is as long as the way round
	"lock": [400, 400, "attack_windup", [0, 1, 2, 3]],
	"lunge": [380, 380, "run", [["attack", 0], 4, 4, 5]],
	"skid": [250, 250, "attack", [3, 4, 5]],
}
const EVERY := {"pounce": [4200, 3200], "hunt": [6500, 5000], "howl": [9000, 9000], "pack": [16000, 16000]}
const HARM := {"attack": 1.0, "howl": 0.7, "pounce": 1.3, "hunt": 1.2}
const LEAP := [50.0, 130.0]                            # px: it pounces from between these
const HIGH := 16.0
const LANDS := 18.0                                    # the radius of the ring it comes down in
const HUNTS := [28.0, 112.0]                           # it hunts from between these
const ROUND := deg_to_rad(165)
const WIDE := [[51.0, 72.0], [42.0, 58.0]]             # how far from him it circles, at its gallop: closer, so sooner round
const LUNGE := 128.0
const SKIDS := 0.14                                    # the last of its lunge, braking
const DRAWN := 83                                      # ms: one drawing, at 12 a second
const SPRINGS := 3                                     # the drawing of its gallop in which it springs off its hind paws
const BRAKES := [15.0, 9.0, 170.0]                     # px: so far on it comes to a stop out of its gallop, the first of it
                                                       # in one stride, the rest in a skid, and the ms that takes
const LOW := {"howl_windup": [1, 3], "howl": [0, 6], "death": [5, 7], "dissolve": [0, 8]}   # the drawings in which it
const BROAD := [0.9, 1.45]                             # sits or lies: its shadow is so much shorter and broader then
const AHEAD := [0, 5, 10, 12, 9, 2]                    # px: so far ahead is its body in each drawing of its bite, its shadow too
const JAWS := 11.0                                     # px ahead of its middle, close to the ground
const ROOM := [48.0, 64.0, 48.0, 10.0]                 # px: its feet stay so far off the arena's left, top, right and lower edge,
                                                       # or its long body hangs out over the dark beyond
const PACK := 2

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var from := Vector2.ZERO                               # a leap or lunge: from here
var goal := Vector2.ZERO                               # to there
var lift := 0.0
var aloft: Array = []                                  # its shadow while it is up,
var broad: Array = []                                  # and as it sits or lies
var skid := Vector2.ZERO                               # how far it skids as it brakes, and since when
var slid_at := -1000
var round_him := 0.0                                   # the hunt: where round him it is, which way it runs,
var side := 1.0                                        # how far it still has to go, and how it passes a column
var left := 0.0
var past := 0
var pack: Array[Foe] = []


func _ready() -> void:
	super()
	collision_mask = WALLS | PEN                       # its pack makes way for it
	_pen.call_deferred()
	var width := float(info["shadowW"])
	aloft = range(8).map(func(d): return footprint(length * 0.8, width * 0.8, d * PI / 4.0))
	broad = range(8).map(func(d): return footprint(length * BROAD[0], width * BROAD[1], d * PI / 4.0))
	var wolf: Dictionary = Game.data("enemies/shadows.json")["gloom-wolf"]
	pages.append(Game.tex(wolf["sheet"]))
	for a: Array in wolf["anims"].values():
		if a.size() > 3:
			pages.append(Game.tex(a[3]))
	for k in ["smash-hit", "shadow-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	again = {"pounce": Game.now() + 2500, "hunt": Game.now() + 5000}       # it begins with what is easy to read


func _pen() -> void:
	## Walls for it alone, further in than the arena's (ROOM).
	var pen := StaticBody2D.new()
	pen.collision_layer = PEN
	pen.collision_mask = 0
	var room := _room().grow(2)
	for edge in [[Vector2.RIGHT, room.position.x - box.x / 2.0], [Vector2.DOWN, room.position.y - box.y],
			[Vector2.LEFT, -room.end.x - box.x / 2.0], [Vector2.UP, -room.end.y]]:
		var wall := CollisionShape2D.new()
		wall.shape = WorldBoundaryShape2D.new()
		wall.shape.normal = edge[0]
		wall.shape.distance = edge[1]
		pen.add_child(wall)
	get_parent().add_child(pen)


func _can(move: String) -> bool:
	return Game.now() >= int(again.get(move, 0))


func _took(move: String) -> void:
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:
		roused = true
		rest_ms = 650
		_took("howl")
		_begin("howl", hero)
		return
	var to := hero.global_position - global_position
	var near := (to / reach).length() <= 1.0
	var may := ["attack", "attack", "attack"] if near else ["", "", ""]    # each as often as it is likely
	if near and _can("howl"):
		may += ["howl"]
	if to.length() > LEAP[0] and to.length() < LEAP[1] and _can("pounce"):
		may += ["pounce", "pounce"]
	if to.length() > HUNTS[0] and to.length() < HUNTS[1] and _can("hunt") and maxi(_open(hero, 1.0), _open(hero, -1.0)) > 0:
		may += ["hunt", "hunt"]
	var move: String = may.pick_random()
	if move in EVERY:
		_took(move)
	match move:
		"":
			super(hero)
		"pounce":
			_pounce(hero)
		"hunt":
			_hunt(hero)
		_:
			_begin(move, hero)


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	play(OWN[next][2])


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	var k := minf(1.0, float(t - state_at) / float(OWN[state][int(roused)]))
	var over := k >= 1.0
	match state:
		"crouch":
			marker.progress = k * 0.6
			if over:
				from = global_position
				_dust(-0.8)
				_enter("leap")
		"leap":
			marker.progress = 0.6 + k * 0.4
			global_position = from.lerp(goal, k)
			lift = 4.0 * HIGH * k * (1.0 - k)
			if over:
				_land(hero, damage)
				Game.shake(4, 300)
				FX.impact(get_parent(), "smash-hit", marker.position + Vector2(0, -6))
				_dust(0.8)
				_enter("crash")
		"crash":
			if over:
				if ((hero.global_position - global_position) / reach).length() < 1.3:
					_begin("attack", hero)
				else:
					_rest(rest_ms)
		"circle":
			_circle(hero, over)
		"lock":
			marker.progress = k
			if over:
				marker.land()
				_dust(-0.8)
				_enter("lunge")
		"lunge":
			global_position = from.lerp(goal, k * (1.0 - SKIDS))
			_lunges(hero)
			if over:
				_dust(0.8)
				_enter("skid")
		"skid":
			global_position = from.lerp(goal, 1.0 - SKIDS * (1.0 - k) * (1.0 - k))
			_lunges(hero)
			if over:
				_rest(rest_ms)


func _striking() -> bool:
	return super() or state in ["leap", "crash", "lunge", "skid"]


func _rest(ms: int) -> void:
	_brake()
	super(ms)


func _begin(strike: String, hero: Hero) -> void:
	_brake()
	super(strike, hero)


func _gait(far: float) -> bool:
	## It gathers itself before its gallop, and brakes out of it into its walk.
	var ran := anim == "run"
	if ran and far <= FAR[1]:
		_brake()
	var goes := super(far)
	if anim == "run" and not ran:
		_set_off()
	return goes


func _set_off() -> void:
	## For one drawing it gathers itself, then it springs into its gallop.
	still = Game.now() + DRAWN
	anim_from = still - SPRINGS * DRAWN


func _brake() -> void:
	## Out of its gallop it comes down on its forepaws and skids. It is there at once, and only seen to skid there (_frame): what
	## it aims from there doesn't move under him.
	if anim != "run":
		return
	anim = ""
	if Game.now() < still:                             # it has not set off yet
		return
	var on := Vector2.from_angle(dir * PI / 4.0) * BRAKES[0]
	var stop := move_and_collide(on, true)
	on = stop.get_travel() if stop else on
	skid = on - on.limit_length(BRAKES[1])
	slid_at = Game.now()
	still = slid_at + 2 * DRAWN
	global_position += on
	_dust(0.9)


func _pounce(hero: Hero) -> void:
	_brake()
	var to := hero.global_position - global_position
	var way := to.normalized()
	var room := _room()
	goal = hero.global_position - way * Vector2(1, FLAT) * length * 0.7       # its forepaws come down on him, not its middle
	goal = goal.clamp(room.position, room.end)
	while not _free(goal) and goal != global_position:
		goal = goal.move_toward(global_position, 4.0)
	attack = "pounce"
	struck = false
	aim = dir8(way)
	marker.mark(hero.global_position, LANDS)
	_enter("crouch")


func _hunt(hero: Hero) -> void:
	round_him = _from(hero).angle()
	var ways := [_open(hero, 1.0), _open(hero, -1.0)]
	side = 1.0 if ways[0] > ways[1] - randi_range(0, 1) else -1.0
	left = ROUND * ((ways.max() + 3) % 4 + 1) / 4.0
	past = 0
	attack = "hunt"
	struck = false
	marker.mark(global_position, JAWS)
	marker.aims = true
	var ran := anim == "run"
	_enter("circle")
	if not ran:
		_set_off()


func _from(hero: Hero) -> Vector2:
	## Where it is, seen from him, on a circle that lies flat.
	return (global_position - hero.global_position) / Vector2(1, 0.8)


func _beside(hero: Hero, angle: float, away: float) -> Vector2:
	return hero.global_position + Vector2.from_angle(angle) * Vector2(1, 0.8) * away


func _wide(away: float) -> float:
	return clampf(away, WIDE[int(roused)][0], WIDE[int(roused)][1])


func _open(hero: Hero, way: float) -> int:
	## How far round him it gets on that side, in quarters of its half circle (none: not even half of it), and, as much again,
	## whether it can lunge at him from there.
	var here := _from(hero)
	var far := 0
	var end := global_position
	for i in range(1, 5):
		var spot := _beside(hero, here.angle() + way * ROUND * i / 4.0, _wide(here.length()))
		if not _free(spot) or test_move(Transform2D(0.0, end), spot - end):
			break
		far = i
		end = spot
	return 0 if far < 2 else far + (4 if _meets(hero, end) else 0)


func _meets(hero: Hero, spot: Vector2) -> bool:
	## Lunging from there its jaws get to him, and a little past him: nothing stands between.
	var to := hero.global_position - spot
	return not test_move(Transform2D(0.0, spot), to - to.normalized() * (JAWS - 4.0))


func _circle(hero: Hero, over: bool) -> void:
	## Round him at its gallop, on from wherever it is now, however he moves.
	var here := _from(hero)
	left -= side * angle_difference(round_him, here.angle())
	round_him = here.angle()
	if (over or left <= 0.0) and _stood():
		_lock(hero)
		return
	var out := here.normalized()
	var pull := clampf((_wide(here.length()) - here.length()) / 24.0, -0.7, 0.7)         # out, or in, to its circle
	var way := _clear(((out.rotated(side * PI / 2.0) + out * pull) * Vector2(1, 0.8)).normalized())
	if not way:
		left = 0.0                                     # it has run into a corner: from here, then
	else:
		_face(way)
		if Game.now() >= still:
			velocity = way * GALLOP * [1.0, 1.0, 0.5, 0.0, 0.0][absi(wrapi(aim - dir, -4, 4))]   # it turns into its run first
	marker.position = global_position.round()
	marker.line = (hero.global_position - global_position).round()


func _clear(way: Vector2) -> Vector2:
	## This way, or, along a wall or past a column, as little off it as it takes, and on the side it began to pass it on. None: it
	## stands in a corner.
	for deg in [0, 20, -20, 40, -40, 60, -60, 80, -80, 100, -100]:
		var turned := way.rotated(deg_to_rad(deg))
		if deg * past >= 0 and not test_move(global_transform, turned * 8.0):
			past = deg
			return turned
	return Vector2.ZERO


func _lock(hero: Hero) -> void:
	_brake()
	var to := hero.global_position - global_position
	if not _meets(hero, global_position):
		_pounce(hero)
		return
	var way := to.normalized()
	var wall := move_and_collide(way * LUNGE, true)    # no further than the first wall or column
	from = global_position
	goal = from + (wall.get_travel() if wall else way * LUNGE)
	aim = dir8(way)
	marker.mark(from, JAWS, goal - from + way * JAWS)
	_enter("lock")


func _lunges(hero: Hero) -> void:
	var way := (goal - from).normalized()
	var by := (global_position - hero.global_position).dot(way) + JAWS         # its jaws have come to him, and it has not run by
	if struck or by < 0.0 or by > 25.0 or not marker.holds(hero.global_position):
		return
	struck = true
	var aside := 1.0 if way.cross(hero.global_position - from) >= 0.0 else -1.0
	var blow := HEAVY.duplicate()                      # he is thrown off its path
	blow["knockback_px"] = 20
	hero.take_hit(_harm(), hero.global_position - way.rotated(aside * deg_to_rad(75)) * 10.0, blow, 0)


func _harm() -> int:
	return roundi(damage * float(HARM[attack]))


func _land(hero: Hero, _dmg: int) -> void:
	super(hero, _harm())
	if roused and attack == "howl" and _can("pack"):
		_call(hero)


func _call(hero: Hero) -> void:
	pack = pack.filter(func(w): return is_instance_valid(w) and not w.dead)
	collision_mask = WALLS                             # they may stand where it can't
	for side_ in [-1.0, 1.0]:
		if pack.size() >= PACK:
			break
		var w := Foe.new()
		w.kind = "gloom-wolf"
		w.position = _flank(hero, side_)
		get_parent().add_child(w)
		w.next_attack = Game.now() + 1500
		pack.append(w)
		FX.impact(get_parent(), "shadow-hit", w.position + Vector2(0, -10))
	collision_mask = WALLS | PEN
	_took("pack")


func _flank(hero: Hero, side_: float) -> Vector2:
	## A place for a wolf of its pack on this side of it, seen from Lio, or as near to that, away from him first, as there is
	## room and it is seen: not behind its body.
	var way := (hero.global_position - global_position).angle() + side_ * PI / 2.0
	for i in 13:
		for turn in [i, -i]:
			var off := Vector2.from_angle(way + side_ * turn * PI / 12.0) * Vector2(56, 30)
			var at := (global_position + off).round()
			if (off.y > 8.0 or absf(off.x) > 50.0) and _free(at) and at.distance_to(hero.global_position) > 30.0 \
					and pack.all(func(w): return w.position.distance_to(at) > 24.0):
				return at
	return global_position


func _room() -> Rect2:
	## Where its feet may go, 2 px clear of its walls.
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func _free(spot: Vector2) -> bool:
	return not _shut(spot, 2.0)


func _dust(ahead: float) -> void:
	## Kicked up by its hind paws, or by its forepaws, ahead.
	var paws := Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * length * ahead
	FX.impact(get_parent(), "step-dust", global_position + paws, 0)


func _frame(loop: bool) -> void:
	if freed != null:
		super(loop)
		return
	var act := anim
	var f := _drawing(loop or state == "circle")
	var since := Game.now() - slid_at
	var brakes := false
	if not dead:
		if OWN.has(state) and OWN[state][3]:
			var shown: Array = OWN[state][3]
			var k := float(Game.now() - state_at) / float(OWN[state][int(roused)])
			var one = shown[clampi(int(k * shown.size()), 0, shown.size() - 1)]
			act = one[0] if one is Array else anim
			f = one[1] if one is Array else one
		if anim == "run" and Game.now() < still:       # it gathers itself: as at the start of a threat
			act = "attack_windup"
			f = 0
		elif since < 400 and anim_from - slid_at < DRAWN and f < (2 if anim == "walk" else 1) and act != "run":
			act = "attack"                             # it brakes, as at the end of its bite, and goes on in the next drawing of
			f += 4                                     # whatever it began with that
			brakes = true
	_show(act, f)
	var ahead := Vector2.ZERO
	if act == "attack":
		ahead = (Vector2.from_angle(dir * PI / 4.0) * Vector2(1, 0.35) * AHEAD[f]).round()
	if brakes:                                         # its body is where it is, its paws where they will be
		var back := maxf(0.0, 1.0 - since / BRAKES[2])
		shadow.position = (-skid * back * back).round()
		sprite.position = shadow.position - ahead
	else:
		shadow.position = ahead
		sprite.position = Vector2(0, -roundf(lift))
	if lift > 5.0:
		shadow.texture = aloft[dir]
	elif LOW.has(act) and f >= LOW[act][0] and f <= LOW[act][1]:
		shadow.texture = broad[dir]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		state_at += maxi(0, stop_until - t)            # a blow stops it in the air, too: then the leap goes on
	slid_at += maxi(0, stop_until - t)


func on_death() -> void:
	super()
	collision_mask = WALLS                             # Biscuit is smaller than it was
	for w in pack:
		if is_instance_valid(w) and not w.dead:
			w.hp = 0
			w.fall()


func _end(hero: Hero) -> void:
	lift = maxf(0.0, lift - 1.5)                       # struck down out of a leap
	super(hero)
