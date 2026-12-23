class_name Sentinel
extends Boss
## The Shade Sentinel, a suit of armour with nothing but shadow in it (docs/characters/villains-and-bosses.md): slow, heavy, and
## it never stops coming. The numbers are the preview page's (page/js/boss-data.js):
## Cleave: up close, one wide swing.
## Whirlwind: it goes round and round and walks Lio down, the ring with it, then stands there dizzy.
## Shield Rush: from afar, along a line; into a column it crashes and is dazed, else it stamps:
## Quake: the ground shakes twice, the second time further out.
## From half its HP on, every Cleave ends in a Whirlwind.

## The states of its own moves: ms in the first and the second half of the fight, their drawings, and which of them are shown over
## that time (none: they loop).
const OWN := {
	"coil": [668, 500, "whirl_windup", [0, 1, 2, 3]],
	"whirl": [2200, 2800, "whirl", []],
	"brace": [668, 560, "rush_windup", [0, 1, 2, 3]],
	"rush": [415, 415, "rush", [0, 1, 2, 3, 4]],
	"halt": [170, 170, "rush", [5]],
	"roll": [420, 420, "bash", [5]],
	"daze": [1800, 1800, "daze", []],
}
const EVERY := {"whirl": [7000, 5500], "rush": [5000, 3800]}
const HARM := {"cleave": 1.3, "whirl": 0.7, "rush": 1.2, "bash": 0.8}
const TREAD := 28.0                                    # px/s: its walk's planted feet are drawn to hold the ground at this
const CLEAVES := Vector2(46, 30)                       # px: from no further off than this, across the screen and up or down it
const RING := 46.0                                     # the whirlwind's: as far as the blade is drawn to reach
const WHIRLS := 36.0                                   # px/s, slower than Lio walks
const TICK := 420                                      # ms between the cuts
const DIZZY := 700
const RUSHES := [56.0, 150.0]                          # px: it rushes from between these,
const RUSH := 144.0                                    # so far at most,
const PAST := 34.0                                     # and no further than this past him
const HALTS := 0.12                                    # the last of its rush, braking
const SHIELD := Vector2(11, 20)                        # px: half as wide as the way it clears, and how far ahead of its middle it is
const WAVES := [46.0, 72.0]                            # the quake's two rings
const ROOM := [26.0, 46.0, 26.0, 18.0]                 # px: his feet stay so far off the arena's left, top, right and lower edge, or
                                                       # what is left of him, and the journal in it, lies over the dark beyond
const CLOSE := 20.0                                    # px: the whirlwind comes no nearer to him than this

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var from := Vector2.ZERO                               # a rush: from here
var goal := Vector2.ZERO                               # to there
var crashes := false                                   # where a column stands in its way
var spun := 0                                          # the way it faced as it began to whirl
var cut_at := 0


func _ready() -> void:
	super()
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = CLEAVES
	for k in ["crash", "smash-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	again = {"whirl": Game.now() + 4000, "rush": Game.now() + 2500}        # it begins with what is easy to read


func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func _gait(_far: float) -> bool:
	play("walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the armour splits, the shadow pours out
		roused = true
		rest_ms = 600
		Game.shake(3, 250)
		_coil()
		return
	var to := hero.global_position - global_position
	var may := ["", ""]
	if (to / reach).length() <= 1.0:
		may = ["cleave", "cleave"]
	if to.length() < RING * 1.6 and _can("whirl"):
		may += ["whirl", "whirl"]
	if to.length() > RUSHES[0] and to.length() < RUSHES[1] and _can("rush"):
		may += ["rush", "rush", "rush"]
	var move: String = may.pick_random()
	match move:
		"":
			super(hero)
		"whirl":
			_coil()
		"rush":
			_brace(hero)
		_:
			_begin(move, hero)


func _windup(hero: Hero) -> void:
	_begin("cleave", hero)


func _begin(strike: String, hero: Hero) -> void:
	super(strike, hero)
	if strike == "bash":
		marker.mark(global_position, WAVES[0])


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	anim = ""
	play(OWN[next][2])


func _coil() -> void:
	attack = "whirl"
	struck = false
	_took("whirl")
	marker.mark(global_position, RING)
	_enter("coil")


func _brace(hero: Hero) -> void:
	attack = "rush"
	struck = false
	_took("rush")
	var to := hero.global_position - global_position
	var way := to.normalized()
	var on := way * minf(RUSH, to.length() + PAST)
	var wall := move_and_collide(on, true)             # no further than the first wall or column
	from = global_position
	goal = from + (wall.get_travel() if wall else on)
	var post := wall.get_collider_shape() as CollisionShape2D if wall else null
	crashes = post != null and post.shape is RectangleShape2D and maxf(post.shape.size.x, post.shape.size.y) <= 32.0       # a column, not a wall
	aim = dir8(way)
	marker.mark(from, SHIELD.x, goal - from + way * SHIELD.y)
	_enter("brace")


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	var k := minf(1.0, float(t - state_at) / float(OWN[state][int(roused)]))
	var over := k >= 1.0
	match state:
		"coil":
			marker.progress = k
			if over:
				spun = dir
				cut_at = t
				_enter("whirl")
		"whirl":
			dir = posmod(spun - (t - state_at) / TURN_MS, 8)                   # round to its left, a view with each drawing
			aim = dir
			var to := hero.global_position - global_position
			velocity = _way(to) * WHIRLS if to.length() > CLOSE else Vector2.ZERO
			marker.position = global_position.round()
			if t >= cut_at:
				cut_at = t + TICK
				if marker.holds(hero.global_position):
					hero.take_hit(_harm(), global_position, HEAVY, 0)
			if over:
				_daze(DIZZY)
		"brace":
			marker.progress = k
			if over:
				marker.land()
				_dust(-10.0)
				_enter("rush")
		"rush":
			global_position = from.lerp(goal, k * (1.0 if crashes else 1.0 - HALTS))
			_runs_into(hero)
			if over and crashes:
				_crash()
			elif over:
				_dust(10.0)
				_enter("halt")
		"halt":
			global_position = from.lerp(goal, 1.0 - HALTS * (1.0 - k) * (1.0 - k))
			_runs_into(hero)
			if over:
				_begin("bash", hero)
		"roll":
			marker.progress = k
			if over:
				_land(hero, damage)
				super._rest(rest_ms)
		"daze":
			if over:
				_rest(200)


func _striking() -> bool:
	return super() or state in ["whirl", "rush", "halt", "roll", "daze"]


func _rest(ms: int) -> void:
	## Some of its strikes go on into another.
	if state == "strike" and attack == "cleave" and roused:
		_coil()
	elif state == "strike" and attack == "bash":
		struck = false
		marker.mark(global_position, WAVES[1])
		_enter("roll")
	else:
		super(ms)


func _daze(ms: int) -> void:
	marker.visible = false
	_enter("daze")
	state_at += ms - int(OWN["daze"][int(roused)])     # (as if it had begun earlier)


func _crash() -> void:
	Game.shake(4, 300)
	FX.impact(get_parent(), "crash", global_position + Vector2.from_angle((goal - from).angle()) * SHIELD.y + Vector2(0, -20))
	_dust(10.0)
	_daze(int(OWN["daze"][int(roused)]))


func _runs_into(hero: Hero) -> void:
	var way := (goal - from).normalized()
	var by := (global_position - hero.global_position).dot(way) + SHIELD.y         # its shield has come to him, and it has not run by
	if struck or by < 0.0 or by > 30.0 or not marker.holds(hero.global_position):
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
	if attack != "bash":
		return
	Game.shake(4, 300)
	for i in 8:                                        # the wave throws up dust all along it
		var off := Vector2.from_angle(i * PI / 4.0 + marker.radius) * Vector2(1, Marker.FLAT_RING) * marker.radius * 0.8
		FX.impact(get_parent(), "step-dust", marker.position + off, 0)


func _dust(ahead: float) -> void:
	FX.impact(get_parent(), "step-dust", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * ahead, 0)


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	var k := float(Game.now() - state_at) / float(OWN[state][int(roused)])
	return shown[clampi(int(k * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		state_at += maxi(0, stop_until - t)            # a blow stops it in its rush, too: then it goes on


func clear_of(_to: Vector2) -> Vector2:
	return Vector2.ZERO                                # nobody gets up out of it: the empty armour lies where it fell
