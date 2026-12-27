class_name Sentinel
extends Boss
## The Shade Sentinel, a suit of armour with nothing but shadow in it (docs/characters/villains-and-bosses.md): slow, heavy, and
## it never stops coming. The numbers are the preview page's (page/js/boss-data.js):
## Cleave: a chain of them, from one side and from the other, each a step nearer; the last comes straight down, the ground splits,
## and its shadow bursts out of it. Then the blade is stuck. Four in the first half of the fight, six in the second.
## Whirlwind: it goes round and round and walks Lio down, the ring with it, then stands there dizzy.
## Shield Rush: from afar, along a line; into a column it crashes and is dazed, else it stamps:
## Quake: the ground bursts at its feet, then ring after ring further out.
## From half its HP on, every Cleave ends in a Whirlwind.

## The states of its own moves: ms in the first and the second half of the fight, their drawings, and which of them are shown over
## that time (none: they loop).
const OWN := {
	"coil": [668, 500, "whirl_windup", [0, 1, 2, 3]],
	"whirl": [2200, 2800, "whirl", []],
	"brace": [668, 560, "rush_windup", [0, 1, 2, 3]],
	"rush": [540, 540, "rush", [0, 1, 2, 3, 4]],
	"halt": [170, 170, "rush", [5]],
	"roll": [420, 360, "bash", [5]],
	"daze": [1800, 1800, "daze", []],
}
const EVERY := {"whirl": [7000, 5500], "rush": [5000, 3800]}
const HARM := {"cleave": 0.85, "rift": 1.3, "whirl": 0.7, "rush": 1.2, "bash": 0.8}
const CHAIN := [["cleave", "back", "cleave", "chop"], ["cleave", "back", "cleave", "back", "cleave", "chop"]]
const CLEAVING := ["cleaves", "lifts", "stuck"]        # its states in there,
const DUE := [760, 590]                                # ms: from the first lift of the blade to its blow,
const NEXT := [415, 332]                               # from one blow to the next,
const LIFT := [760, 630]                               # and to the last, which first goes up over its head
const AIMS := 0.42                                     # so much of that time its lane follows Lio
const STUCK := [800, 300]
const SWEEP := 66.0                                    # px over the ground: the blade, with the shadow that flies off it,
const HALF := 75.0                                     # and degrees to either side
const STEP := 28.0                                     # px: so much nearer with each of them,
const NEAR := 22.0                                     # and no nearer than this
const RIFT := 21.0                                     # px: half as broad as the ground splits, from here to there
const SPLITS := [24.0, 176.0]
const CUT := "enemies/sentinel-cut.png"
const SPLIT := "enemies/sentinel-rift.png"
const TREAD := 28.0                                    # px/s: its walk's planted feet are drawn to hold the ground at this
const CLEAVES := Vector2(84, 52)                       # px: from no further off than this, across the screen and up or down it
const RING := 66.0                                     # the whirlwind's: as far as the shadow flies off its blade
const WHIRLS := 40.0                                   # px/s, slower than Lio walks
const TICK := 420                                      # ms between the cuts
const DIZZY := 700
const RUSHES := [70.0, 560.0]                          # px: it rushes from between these,
const RUSH := 320.0                                    # so far at most,
const RUNS := 415.0                                    # so fast (px/s),
const PAST := 34.0                                     # and no further than this past him
const HALTS := 0.12                                    # the last of its rush, braking
const SHIELD := Vector2(22, 20)                        # px: half as wide as the way it clears, and how far ahead of its middle it is
const WAVES := [58.0, 96.0, 134.0, 172.0]              # px: the quake, a circle and then rings, each round the last,
const QUAKES := [3, 4]                                 # so many of them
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
var other := Marker.new()                              # what the last blow showed is still white as the next one is marked
var n := 0                                             # the how manieth cleave this is
var due := 0                                           # ms: when its blow falls
var way := 0.0                                         # where it goes, over the ground
var was_aim := 0
var wave := 0                                          # the quake's ring


func _ready() -> void:
	super()
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = CLEAVES
	other.z_index = -1
	other.radius = 0.0                                 # (drawn once behind the closed screen, like the first: Boss)
	other.landed_at = 0
	get_parent().add_child.call_deferred(other)
	pages += [Game.tex(CUT), Game.tex(SPLIT)]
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
			_cleaves(hero)


func _windup(hero: Hero) -> void:
	_cleaves(hero)


func _begin(strike: String, hero: Hero) -> void:
	super(strike, hero)
	if strike == "bash":
		wave = 0
		marker.mark(global_position, WAVES[0])


func _cleaves(hero: Hero) -> void:
	attack = "cleave"
	n = -1
	_swings(hero, DUE[int(roused)])


func _swings(hero: Hero, ms: int) -> void:
	## The next one: it turns toward him, only so far, and will be a step nearer.
	var flat := Vector2(1, Marker.FLAT_RING)
	var to := (hero.global_position - global_position) / flat
	var sees := dir8(to) * PI / 4.0
	n += 1
	if hero.dead:
		_rest(rest_ms)
		return
	was_aim = aim if n else dir8(to)
	way = way + clampf(angle_difference(way, sees), -PI / 4.0, PI / 4.0) if n else sees
	due = ms
	struck = false
	var last := marker
	marker = other
	other = last
	state = "cleaves"
	state_at = Game.now()
	from = global_position
	goal = from
	if CHAIN[int(roused)][n] == "chop":
		state = "lifts"
		due = LIFT[int(roused)]
		marker.visible = false
		return
	var on := Vector2.from_angle(way) * flat * clampf(to.length() - NEAR, 0.0, STEP)
	var wall := move_and_collide(on, true)
	goal = from + (wall.get_travel() if wall else on)
	marker.fan(goal - Vector2(0, 2), SWEEP, Vector2.from_angle(way) * flat, deg_to_rad(HALF))


func _lane(hero: Hero) -> void:
	## Along the ground, over him and on, as far as it splits or to the wall.
	var flat := Vector2(1, Marker.FLAT_RING)
	way = ((hero.global_position - global_position) / flat).angle()
	var on := Vector2.from_angle(way) * flat
	var far: float = SPLITS[1]
	for axis in 2:
		if absf(on[axis]) > 0.001:
			var edge: float = ([Stage.RIGHT - 6.0, 298.0] if on[axis] > 0.0 else [Stage.LEFT + 6.0, 38.0])[axis]
			far = minf(far, maxf(SPLITS[0], (edge - global_position[axis]) / on[axis]))
	var filled := marker.progress
	marker.mark(global_position, RIFT, on * far)
	marker.progress = filled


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
	var k := minf(1.0, float(t - state_at) / float(_long(state)))
	var over := k >= 1.0
	match state:
		"cleaves":
			var ms := t - state_at
			aim = was_aim if ms < 160 else dir8(Vector2.from_angle(way))
			var steps := clampf((ms - due + 200) / 170.0, 0.0, 1.0)
			if steps > 0.0 and global_position == from and goal != from:
				FX.impact(get_parent(), "step-dust", global_position + Vector2(0, 4), 0)
			global_position = from.lerp(goal, steps)
			marker.progress = clampf(float(ms) / due, 0.0, 1.0)
			if ms >= due:
				marker.land()
				Cut.flies(get_parent(), global_position, aim, CHAIN[int(roused)][n] == "back", 0)
				Game.shake(2, 130)
				if marker.holds(hero.global_position):
					hero.take_hit(_harm("cleave"), global_position, HEAVY, 0)
				_swings(hero, NEXT[int(roused)])
		"lifts":
			var ms := t - state_at
			if not struck:                             # its lane goes after him as the blade goes up, then it stands
				_lane(hero)
				struck = ms >= due * AIMS
				marker.aims = not struck
			aim = was_aim if ms < 160 else dir8(Vector2.from_angle(way))
			marker.progress = clampf((ms - due * AIMS) / (due * (1.0 - AIMS)), 0.0, 1.0)
			if ms >= due:
				marker.land()
				Game.shake(5, 320)
				Rift.splits(self, marker.line)
				state = "stuck"
				state_at = t
				due = STUCK[int(roused)]
		"stuck":
			if over and roused:
				_coil()
			elif over:
				_rest(rest_ms)
		"coil":
			marker.progress = k
			if over:
				spun = dir
				cut_at = t
				_enter("whirl")
		"whirl":
			var turns := posmod(spun - (t - state_at) / TURN_MS, 8)            # round to its left, a view with each drawing,
			if turns != dir:                           # and the shadow flies off its blade all round it
				Cut.flies(get_parent(), global_position, turns, false, 1)
			dir = turns
			aim = dir
			var to := hero.global_position - global_position
			velocity = _way(to) * WHIRLS if to.length() > CLOSE else Vector2.ZERO
			marker.position = global_position.round()
			if t >= cut_at:
				cut_at = t + TICK
				if marker.holds(hero.global_position):
					hero.take_hit(_harm("whirl"), global_position, HEAVY, 0)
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
				_rolls()
		"daze":
			if over:
				_rest(200)


func _striking() -> bool:
	return super() or state in CLEAVING or state in ["whirl", "rush", "halt", "roll", "daze"]


func _rest(ms: int) -> void:
	## Some of its strikes go on into another.
	if state == "strike" and attack == "bash":
		_rolls()
	else:
		super(ms)


func _rolls() -> void:
	## The next ring of the quake, round the last.
	wave += 1
	if wave >= QUAKES[int(roused)]:
		super._rest(rest_ms)
		return
	struck = false
	var last := marker
	marker = other
	other = last
	marker.mark(global_position, WAVES[wave])
	marker.hole = WAVES[wave - 1]
	_enter("roll")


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
	var along := (goal - from).normalized()
	var by := (global_position - hero.global_position).dot(along) + SHIELD.y       # its shield has come to him, and it has not run by
	if struck or by < 0.0 or by > 30.0 or not marker.holds(hero.global_position):
		return
	struck = true
	var aside := 1.0 if along.cross(hero.global_position - from) >= 0.0 else -1.0
	var blow := HEAVY.duplicate()                      # he is thrown off its path
	blow["knockback_px"] = 20
	hero.take_hit(_harm("rush"), hero.global_position - along.rotated(aside * deg_to_rad(75)) * 10.0, blow, 0)


func _harm(what: String) -> int:
	return roundi(damage * float(HARM[what]))


func _land(hero: Hero, _dmg: int) -> void:
	super(hero, _harm(attack))
	if attack != "bash":
		return
	Game.shake(4, 300)
	var r := (marker.radius + marker.hole) / 2.0 if marker.hole > 0.0 else marker.radius * 0.72        # and the ground bursts all along it
	var many := roundi(TAU * r * 0.8 / 34.0)
	for i in many:
		Rift.bursts(self, marker.position + Vector2.from_angle((i + wave * 0.5) / many * TAU) * Vector2(1, Marker.FLAT_RING) * r, randi() % 60)


func _long(what: String) -> int:
	return maxi(200, int(from.distance_to(goal) / RUNS * 1000.0)) if what == "rush" else int(OWN[what][int(roused)]) if OWN.has(what) else due


func _dust(ahead: float) -> void:
	FX.impact(get_parent(), "step-dust", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * ahead, 0)


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	var k := float(Game.now() - state_at) / float(_long(state))
	return shown[clampi(int(k * shown.size()), 0, shown.size() - 1)]


func _frame(loop: bool) -> void:
	if dead or not state in CLEAVING:
		super(loop)
		return
	var shows := _swung(maxi(0, Game.now() - state_at))
	anim = shows[0]
	_show(anim, shows[1])


func _swung(ms: int) -> Array:
	## The drawing the chain has come to: the last cleave's end leads into the next one's beginning.
	if state == "stuck":
		return ["chop", mini(5, 3 + ms / 83)]
	if n == 0:
		var lifted := due - 249
		return ["cleave_windup", mini(3, ms * 4 / lifted)] if ms < lifted else ["cleave", mini(2, (ms - lifted) / 83)]
	var swings: Array = CHAIN[int(roused)]
	if ms < 166:
		return [swings[n - 1], 3 + ms / 83]
	if state == "lifts":
		var lifted := due - 415
		return ["chop_windup", mini(3, (ms - 166) * 4 / lifted)] if ms < 166 + lifted else ["chop", mini(2, (ms - 166 - lifted) / 83)]
	return [swings[n], clampi(5 - roundi(due / 83.0) + (ms - 166) / 83, 0, 2)]


func on_death() -> void:
	super()
	other.visible = false
	get_tree().call_group("rifts", "queue_free")


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state) or state in CLEAVING:
		state_at += maxi(0, stop_until - t)            # a blow stops it in its rush, too: then it goes on


func clear_of(_to: Vector2) -> Vector2:
	return Vector2.ZERO                                # nobody gets up out of it: the empty armour lies where it fell


class Cut extends Sprite2D:
	## The shadow that flies off its blade: a crescent, one for each of the eight ways, from its right to its left or back again.
	const FEET := Vector2(76, 60)
	const MS := 60
	const MANY := 4
	var born := Game.now()
	var first := 0

	static func flies(parent: Node, at: Vector2, way8: int, back: bool, first_: int) -> void:
		var c := Cut.new()
		var behind := way8 in [5, 6, 7]                # (it strikes up the picture: it stands before it)
		var low := -1.0 if behind else 30.0
		c.texture = Game.tex(CUT)
		c.hframes = MANY
		c.vframes = 16
		c.centered = false
		c.offset = -FEET - Vector2(0, low)
		c.position = at.round() + Vector2(0, low)
		c.first = first_
		c.frame = ((8 if back else 0) + way8) * MANY + first_
		parent.add_child(c)

	func _process(_dt: float) -> void:
		var f := first + (Game.now() - born) / MS
		if f >= MANY:
			queue_free()
		else:
			frame = frame / MANY * MANY + f


class Rift extends Sprite2D:
	## The ground splits where its blade came down, piece by piece, and its shadow bursts out of it.
	const FOOT := Vector2(36, 58)
	const MS := 83
	const MANY := 7
	const TOOTH := 20.0                                # px over the ground, from one piece to the next,
	const RUNS := 24                                   # and ms
	const HURTS := 270
	var he: Sentinel
	var born := 0
	var from := Vector2.ZERO
	var way := Vector2.ZERO                            # along the lane, over the ground (none: it only bursts)
	var s := 0.0

	static func bursts(he_: Sentinel, at: Vector2, late: int) -> Rift:
		var r := Rift.new()
		r.he = he_
		r.texture = Game.tex(SPLIT)
		r.hframes = MANY
		r.vframes = 3
		r.frame = randi() % 3 * MANY
		r.centered = false
		r.offset = -FOOT
		r.position = at.round()
		r.born = Game.now() + late
		r.visible = false
		r.add_to_group("rifts")
		he_.get_parent().add_child(r)
		return r

	static func splits(he_: Sentinel, line: Vector2) -> void:
		var flat := Vector2(1, Marker.FLAT_RING)
		var on := (line / flat).normalized()
		var far := (line / flat).length()
		var at: float = SPLITS[0]
		var i := 0
		while at < far:
			var r := bursts(he_, he_.global_position + (on * at + on.orthogonal() * (6.0 if i % 2 else -6.0)) * flat, i * RUNS)
			r.from = he_.global_position
			r.way = on
			r.s = at
			at += TOOTH
			i += 1

	func _process(_dt: float) -> void:
		var ms := Game.now() - born
		if ms < 0:
			return
		visible = true
		if ms / MS >= MANY:
			queue_free()
			return
		frame = frame / MANY * MANY + ms / MS
		if way and ms <= HURTS:
			var hero := get_tree().get_first_node_in_group("hero") as Hero
			if hero and is_instance_valid(he) and _holds(hero.global_position):
				way = Vector2.ZERO
				hero.take_hit(he._harm("rift"), position, HEAVY, 0)

	func _holds(p: Vector2) -> bool:
		var q := (p - from) / Vector2(1, Marker.FLAT_RING)
		var on := q.dot(way) - s
		return absf(q.cross(way)) <= RIFT and on <= TOOTH * 0.75 and on >= -TOOTH * (1.5 if s == SPLITS[0] else 0.75)
