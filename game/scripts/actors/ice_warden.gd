class_name IceWarden
extends Boss
## The Ice Warden (docs/script/arc-4-seventy-stones.md, chapter 11): "At the frozen gate: an orc guard in black ice, still standing at attention, facing the road."
## Seventy winters ago he ran to Concord for help, and back, and nobody came. He holds the gate. All he does goes as ice goes: it waits. Whatever he strikes stays in
## the air where it was; and when he stamps his spear on the road, and calls, it all goes on at once. What hangs there one blow breaks, and if nothing is left of it,
## nobody answers his call. What it is made of is in winters.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-warden.js):
## Hold the Gate: he thrusts at him, three times, the road stands up in crags of ice as far as the lane goes, and each thrust leaves its light in the air.
## The Road Is Closed: one wide cut, and a fence of splinters, that is one piece of ice. Seventy Winters: they grow out of the cold air over the floor, one of
## them over Lio. HALT!: the frost runs out from his feet, in two rings or three; whoever moves his own is frozen.
## Someone Will Come: the call. The Whole Way. Twice.: from half his HP on he breaks out of the ice that holds him, and runs to the far end of the road, and back,
## and leaves himself behind, all along it; and from then on what has flown off to the walls comes home at his second call.

## The states of his moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that time (none: it loops, or
## has a way of its own).
const OWN := {
	"stands": [1100, 1100, "wake", [0]],
	"opens": [668, 668, "wake", [1, 1, 2, 3]],
	"raises": [500, 500, "stamp_windup", [0, 1, 2, 3]],
	"knocks": [498, 498, "stamp", [0, 1, 2, 3, 4, 5]],
	"gathers": [700, 700, "idle", []],
	"aims": [770, 650, "thrust_windup", [0, 1, 2, 3]],
	"again": [600, 520, "thrust_windup", [1, 2, 3, 3]],
	"thrusts": [415, 332, "thrust", [0, 1, 2, 3, 4, 5]],
	"swings": [860, 720, "sweep_windup", [0, 1, 2, 3]],
	"sweeps": [498, 498, "sweep", [0, 1, 2, 3, 4, 5]],
	"counts": [1300, 1080, "wake", [3, 2, 1, 1, 1, 1, 1, 1, 2, 3]],
	"bars": [560, 460, "halt", [0]],
	"halts": [1160, 1380, "halt", [1, 2, 3, 3, 3, 3]],
	"lifts": [980, 840, "stamp_windup", [0, 1, 2, 3, 2, 3, 2, 3]],
	"stamps": [498, 498, "stamp", [0, 1, 2, 3, 4, 5]],
	"waits": [1100, 1100, "idle", []],                 # (or until all has come down)
	"relifts": [660, 600, "stamp_windup", [1, 2, 3, 2, 3]],
	"listens": [2600, 2300, "daze", []],
	"bursts": [498, 498, "free", [0, 1, 2, 3, 4, 5]],
	"sets": [660, 600, "free", [4, 5, 5, 5, 5]],
	"runs": [0, 0, "run", []],
	"skids": [332, 332, "skid", [0, 1, 2, 3]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"thrust": 1.0, "sweep": 1.0, "stamp": 1.1, "lance": 0.8, "shard": 0.6, "icicle": 0.9, "run": 1.2, "statue": 0.9, "caught": 1.4}
const TURNS := [["thrust", "sweep", "stamp", "halt", "icicles", "thrust", "stamp"],       # what he does, in turn, in the first half and in the second
	["run", "thrust", "stamp", "halt", "icicles", "sweep", "stamp"]]
const SPOT := Vector2(114, 104)                        # before the gate
const ROOM := Rect2(Stage.LEFT + 30, 66, Stage.BROAD - 60, 218)     # as far as he runs
const GROUND := Vector2(1, 0.5)                        # he is drawn on ground as flat as this
const SPEAR := Vector2(88, 58)                         # px: so far his spear goes. But the road freezes before it, to the edge of it,
const FREEZES := Vector2(84, 58)                       # and there its light stops, in the air
const LANE := 34.0                                     # and so far to either side
const THRUSTS := [3, 5]
const CUT := 136.0                                     # px: the wide cut,
const CUT_LEAN := 0.56                                 # which is drawn as flat as this,
const WIDE := 1.25                                     # and so far to either side (radians)
const FENCE := 11                                      # splinters, all along it
const WINTERS := [35, 50]
const RINGS := [2, 3]                                  # of frost,
const AGAIN := 400                                     # ms one after another
const ROUND := 88.0                                    # px: too near to the butt of his spear
const RUN := 237.0                                     # px a second
const BROAD := 32.0
const EVERY := 52.0                                    # px from one of him to the next
const SLIDES := 42.0                                   # px: at the end of the road he slides round, and comes home another way

var roused := false                                    # the second half of the fight
var turn_i := 0
var left_ := 0                                         # thrusts, calls or ways still to come
var way := Vector2.DOWN                                # he thrusts, or runs, this way,
var goal := Vector2.ZERO                               # as far as this
var ends := Vector2.ZERO                               # and there he turned
var ran := 0.0                                         # px since the last one that he left behind,
var frost_run := 0.0                                   # and since the last crags beside his way,
var pairs := 0                                         # and how many
var rings := 0                                         # HALT!: so many have run out
var calling := 0.0                                     # how far he has lifted his spear, to call
var answered := 0                                      # so many came
var held: Winters.Block                                # Lio, in there
var frost := Winters.Frost.new()
var gate := Winters.Gate.new()
var lanes := Winters.Lanes.new()
var flakes := Drift.Flakes.new()
var rime: Array[Winters.Rime] = []
var plinth: Array[Sprite2D] = []                       # the ice that holds him: what is behind him, and what is before him


func _ready() -> void:
	super()
	high = 40.0
	speed = 0.0                                        # (what he was kneels where he stood)
	rest_ms = 330
	for p in Winters.PICTURES:
		pages.append(Game.tex(Winters.SHEET % p))
	position = SPOT
	flakes.many = 26
	flakes.wind = -4.0
	lanes.it = self
	for i in 2:
		var p := Winters.picture("plinth", Vector2i(88, 56), Vector2i(44, 40))
		p.frame = i * p.hframes
		plinth.append(p)
		add_child(p)
	move_child(plinth[0], sprite.get_index())
	for n in [frost, gate, lanes, flakes]:
		get_parent().add_child.call_deferred(n)
	remove_from_group("foe")
	_stands_in(Vector2(44, 14))
	state = "stands"
	state_at = -1
	play("wake")
	_show("wake", 0)


func _stands_in(size: Vector2) -> void:
	box = size


func _begins() -> void:
	## The screen has opened. There he stands, as he has for seventy winters.
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		rime.append(Winters.Rime.lies(get_parent(), Vector2(c.get_center().x, c.end.y), i))
	_enter("stands")


# ---- where things are

func hung() -> Array:
	return get_tree().get_nodes_in_group("hung")


func nearest(at: Vector2) -> Vector2:
	## A sword meets him anywhere on the ice that he stands in.
	var half := Vector2(26, 13) if plinth[0].visible else Vector2(16, 8)
	var to := (at - global_position) / half
	return at if to.length() <= 1.0 else global_position + to.normalized() * half


func tip(k := 1.0) -> Vector2:
	## Where the point of his spear is, over the ground, this much of the way out.
	return global_position + way * Winters.out(way, SPEAR) * k


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until and not is_instance_valid(held):
		return false
	if is_instance_valid(held):                        # it breaks, with him in it
		held.breaks()
		hero.safe_until = 0
		if move == "thrust":
			move = "caught"
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"shard": 8, "icicle": 6, "sweep": 22, "stamp": 26, "caught": 30}.get(move, 16)
	if move in ["run", "statue"]:
		blow["toss_px"] = {"run": 44.0}.get(move, 26.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if dead:
		return
	if OWN.has(state) and state_at >= 0:               # a blow stops him, too: then he goes on
		state_at += maxi(0, stop_until - t)
	Winters.Chips.fly(get_parent(), global_position, 3, 14.0, 40.0, 10.0)
	for i in 2:                                        # the ice that holds him cracks, and cracks again
		plinth[i].frame = i * plinth[i].hframes + (0 if hp > max_hp * 0.8 else 1 if hp > max_hp * 0.62 else 2)


func catches(hero: Hero) -> void:
	## He moved.
	if not is_instance_valid(held):
		held = Winters.Block.closes(self, hero)
		Game.shake(2, 140)


# ---- how he goes on

func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	calling = 0.0
	anim = ""
	play(OWN[next][2])
	if next == "runs":                                 # nothing stops him
		remove_from_group("foe")
	elif not is_in_group("foe") and not next in ["stands", "opens"]:
		add_to_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	calling = 0.0
	super(ms)


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # nobody came. So he goes himself, once more
		roused = true
		rest_ms = 220
		turn_i = 0
		flakes.many = 70
		flakes.wind = -22.0
		_enter("bursts")
		return
	_begin_turn(hero)


func _begin_turn(hero: Hero) -> void:
	var turns: Array = TURNS[int(roused)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	_looks(hero)
	match attack:
		"thrust":
			left_ = THRUSTS[int(roused)]
			_enter("aims")
			_aims(hero)
		"sweep":
			_enter("swings")
			_measures()
		"icicles":
			_enter("counts")
			_counts(hero)
		"halt":
			_enter("bars")
			Winters.Words.say(get_parent(), global_position + Vector2(0, -74), "HALT!")
		"stamp":
			left_ = 1 if roused else 0
			_enter("lifts")
			marker.mark(global_position, ROUND)
		"run":
			left_ = 2
			_sets(hero)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	velocity = Vector2.ZERO
	match state:
		"stands":
			if over:
				_enter("opens")
		"opens":
			if over:
				_enter("raises")
		"raises":
			if over:
				_enter("knocks")
		"knocks":
			if not struck and ms >= STEP_MS:           # and the whole road freezes
				struck = true
				frost.spreads()
				Game.shake(3, 260)
				_spikes(20.0, 9)
			for c in rime:
				c.visible = c.visible or ms > 330
			if over:
				_enter("gathers")
		"gathers":
			if over:
				_rest(260)
		"aims", "again":
			if k < 0.3:                                # the line follows him, and then it stays: long enough to walk out of it
				_looks(hero)
				_aims(hero)
			marker.progress = k
			if over:
				_enter("thrusts")
		"thrusts":
			if not struck and ms >= STEP_MS:
				_thrusts(hero)
			if over:
				if left_ > 0:
					_looks(hero)
					_enter("again")
					_aims(hero)
				else:
					_rest(rest_ms)
		"swings":
			if k < 0.3:
				_looks(hero)
				_measures()
			marker.progress = k
			if over:
				_enter("sweeps")
		"sweeps":
			if not struck and ms >= STEP_MS * 2:
				_sweeps(hero)
			if over:
				_rest(rest_ms)
		"counts":
			if over:
				_rest(rest_ms / 2)
		"bars":
			_looks(hero)
			if over:
				_enter("halts")
		"halts":
			if not struck:
				struck = true
				rings = 0
			if rings < int(RINGS[int(roused)]) and ms >= rings * AGAIN and not is_instance_valid(held):
				rings += 1
				Game.shake(2, 200)
				var h := Winters.Halt.new()
				h.it = self
				h.position = global_position
				get_parent().add_child(h)
			if is_instance_valid(held) and ms >= STEP_MS * 4:          # and he who moved is thrust at
				left_ = 1
				_looks(hero)
				_enter("aims")
				_aims(hero)
			elif over:
				_rest(rest_ms)
		"lifts", "relifts":
			calling = maxf(0.01, k)
			marker.progress = k
			if over:
				_enter("stamps")
		"stamps":
			if not struck and ms >= STEP_MS:
				_calls(hero)
			if over:
				if answered == 0:
					_enter("listens")
					Winters.Words.say(get_parent(), global_position + Vector2(-42, -44), "...", 1500, 12.0)
				elif left_ > 0:
					_enter("waits")
				else:
					_rest(rest_ms)
		"waits":                                       # until all of it has got where it was going
			if over or not get_tree().get_nodes_in_group("winters").any(func(n): return n is Winters.Hung and n.flies()):
				left_ = 0
				if hung().is_empty():
					_rest(rest_ms)
				else:
					_enter("relifts")
					marker.mark(global_position, ROUND)
		"listens":
			if over:
				_rest(200)
		"bursts":
			if not struck and ms >= STEP_MS * 2:
				_bursts()
			if over:
				_rest(120)
		"sets":
			marker.progress = k
			if over and dir == aim:
				marker.visible = false
				ran = 0.0
				_enter("runs")
		"runs":
			_runs(hero)
		"skids":
			if left_ > 0:
				global_position = goal.lerp(ends, 1.0 - (1.0 - k) * (1.0 - k)).round()
			if over:
				if left_ > 0:
					_sets(hero)
				else:
					_rest(rest_ms / 2)


func _looks(hero: Hero) -> void:
	_face((hero.global_position - global_position) / GROUND)


func _striking() -> bool:
	return state in ["thrusts", "sweeps", "stamps", "runs", "skids", "bursts"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	var shown: Array = OWN[state][3]
	if state == "listens":                             # his spear sinks; he looks at the tube; and he looks up again
		return ms / 167 if ms < 334 else 7 if ms > _long(state) - 200 else 2 + (ms - 334) / 230 % 5
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _spikes(r: float, n: int) -> void:
	## Ice shoots up out of the road, all round him.
	for i in n:
		var a := TAU * (i + 0.5) / n
		Winters.Once.spike(get_parent(), global_position + Vector2.from_angle(a) * Vector2(1, Winters.LEAN) * r, i, i % 3 * 16)


func _crags(r: float, n: int, late := 0) -> void:
	## The road stands up, all round him.
	for i in n:
		Winters.Once.crag(get_parent(), global_position + Vector2.from_angle(TAU * (i + 0.5) / n) * Vector2(1, Winters.LEAN) * r, i, late + i % 3 * 16)


# ---- Hold the Gate

func _aims(hero: Hero) -> void:
	way = (hero.global_position - global_position).normalized()
	if not way:
		way = Vector2.DOWN
	goal = Winters.ends(get_parent(), global_position, way)
	if absf(goal.x - Stage.MIDDLE) > Stage.BROAD / 2.0 - 10.0:         # (and over it, at the sides)
		goal += way * 20.0
	var k := marker.progress
	marker.mark(global_position, LANE, goal - global_position)
	marker.progress = k


func _thrusts(hero: Hero) -> void:
	struck = true
	left_ -= 1
	marker.land()
	Game.shake(2, 140)
	if marker.holds(hero.global_position):
		harms(hero, "thrust", global_position)
	_field()
	var there := global_position + way * Winters.out(way, FREEZES)
	if global_position.distance_to(goal) < global_position.distance_to(there) + 16.0 and Winters.post(get_parent(), goal + way * 6.0):
		Winters.Once.shatter(get_parent(), goal, 0, 10.0)               # (a column was in its way)
		Winters.Chips.fly(get_parent(), goal, 5, 6.0, 12.0, 14.0, way * -30.0)
		return
	while hung().any(func(h): return h is Winters.Hung and h.rests.distance_to(there) < 14.0):
		there += way * 24.0                            # (one behind the other)
	_leaves("lance", tip(0.7), there, way)


func _field() -> void:
	## It is not only the point of his spear: the road freezes before it, to the edge of it, and stands up in crags, from him outwards.
	var flat := Vector2(1, Winters.LEAN)
	var d := (goal - global_position) / flat
	var u := d.normalized()
	var i := 0
	for far_ in range(26, int(d.length()) + 1, 17):
		for side: float in ([-0.66, 0.0, 0.66] if i % 2 == 0 else [-0.34, 0.34]):
			Winters.Once.crag(get_parent(), global_position + (u * float(far_) + u.orthogonal() * side * LANE) * flat, i + int(side * 3.0) + 3, int(far_ * 0.4))
		i += 1


# ---- The Road Is Closed

func _measures() -> void:
	var k := marker.progress
	marker.fan(global_position, CUT, Vector2.from_angle(aim * PI / 4.0) * Vector2(1, CUT_LEAN), WIDE, CUT_LEAN)
	marker.progress = k


func _sweeps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(3, 180)
	if marker.holds(hero.global_position):
		harms(hero, "sweep", global_position)
	for j in 5:                                        # and the road stands up, as far as the light of it went
		var r := 32.0 + 25.0 * j
		var n := roundi(2.0 * WIDE * r / 27.0) + 1
		for i in n:
			var u := Vector2.from_angle(aim * PI / 4.0 + ((i + 0.5) / n - 0.5) * 2.0 * (WIDE - 0.05)) * Vector2(1, CUT_LEAN)
			Winters.Once.crag(get_parent(), global_position + u * r, i + j, j * 38 + (i % 2) * 20)
	for i in FENCE:
		var a := aim * PI / 4.0 + (i - (FENCE - 1) / 2.0) * 2.0 * (WIDE - 0.1) / (FENCE - 1)
		var u := Vector2.from_angle(a) * Vector2(1, CUT_LEAN)
		_leaves("shard", global_position + u * CUT * 0.5, global_position + u * CUT * 0.97, u, (FENCE - 1 - i) * 12)


func _leaves(kind: String, from: Vector2, there: Vector2, to: Vector2, late := 0) -> void:
	## It hangs there, unless there is a wall, or a column.
	if Winters.post(get_parent(), there):
		Winters.Once.shatter(get_parent(), there, 0, 10.0)
	elif Winters.FLOOR.grow(-6).has_point(there):
		Winters.Hung.hangs(self, kind, from, there, to, late)


# ---- Seventy Winters

func _counts(hero: Hero) -> void:
	var spots: Array[Vector2] = [hero.global_position.clamp(Vector2(Stage.LEFT + 16, 54), Vector2(Stage.RIGHT - 16, 290))]
	for tries in 1500:
		if spots.size() >= WINTERS[int(roused)]:
			break
		var p := Vector2(randf_range(Stage.LEFT + 18, Stage.RIGHT - 18), randf_range(58.0, 286.0))
		if Winters.far(p, global_position) < 48.0 or Winters.post(get_parent(), p, 14.0) or spots.any(func(q): return Winters.far(p, q) < (56.0 if tries < 1000 else 50.0)):
			continue
		spots.append(p)
	for i in spots.size():
		var c := Winters.Icicle.new()
		c.it = self
		c.grows = _long("counts") - 100
		c.born += (i % 3) * 60
		c.position = spots[i].round()
		get_parent().add_child(c)


# ---- Someone Will Come

func _calls(hero: Hero) -> void:
	## The butt of his spear comes down on the road. And all that has waited goes on.
	struck = true
	calling = 0.0
	marker.land()
	Game.shake(4, 260)
	_crags(ROUND * 0.3, 6)
	_crags(ROUND * 0.58, 11, 40)
	_crags(ROUND * 0.86, 17, 80)
	if marker.holds(hero.global_position):
		harms(hero, "stamp", global_position)
	var all := hung()
	answered = all.size()
	for h in all:
		h.calls()


# ---- The Whole Way. Twice.

func _bursts() -> void:
	## The ice that has held him for seventy winters.
	struck = true
	Game.shake(5, 400)
	for p in plinth:
		p.visible = false
	_stands_in(Vector2(28, 8))
	Winters.Once.shatter(get_parent(), global_position + Vector2(0, 1), 2)
	Winters.Chips.fly(get_parent(), global_position, 16, 26.0, 26.0)
	_crags(30.0, 7)
	_crags(56.0, 12, 50)
	for i in 14:
		var u := Vector2.from_angle(TAU * (i + 0.5) / 14) * Vector2(1, Winters.LEAN)
		_leaves("shard", global_position + u * 24.0, global_position + u * 72.0, u)


func _sets(hero: Hero) -> void:
	## Down, like a runner; and a line right through Lio, to the far end of the road. And then home.
	left_ -= 1
	if left_ > 0:
		way = (hero.global_position - global_position).normalized()
		if not way:
			way = Vector2.DOWN
		goal = global_position
		for i in 260:
			var q := goal + way * 2.0
			if not ROOM.has_point(q) or Winters.post(get_parent(), q, 14.0):
				break
			goal = q
		if global_position.distance_to(goal) < 60.0:   # (there is no way there: down the road, then)
			way = Vector2.DOWN
			goal = Vector2(global_position.x, ROOM.end.y)
	else:
		goal = SPOT
		way = (goal - global_position).normalized()
	aim = dir8(way)
	_enter("sets")
	marker.mark(global_position, BROAD, goal - global_position)


func _runs(hero: Hero) -> void:
	var before := global_position
	global_position = before.move_toward(goal, RUN * get_physics_process_delta_time())
	ran += before.distance_to(global_position)
	if ran >= EVERY and global_position.distance_to(goal) > (14.0 if left_ > 0 else 40.0):
		ran -= EVERY
		var h := Winters.Hung.new()
		h.it = self
		h.kind = "statue"
		h.way = way
		h.moment = _drawing(true) / 2 % 4
		h.rests = (global_position - way * 6.0).round()
		h.position = h.rests
		get_parent().add_child(h)
	frost_run += before.distance_to(global_position)
	while frost_run >= 17.0:                           # the road stands up beside him
		frost_run -= 17.0
		pairs += 1
		var flat := Vector2(1, Winters.LEAN)
		var side := (way / flat).normalized().orthogonal() * BROAD * flat
		for s: float in [-1.0, 1.0]:
			Winters.Once.crag(get_parent(), global_position + side * s * (0.72 if (pairs % 2 == 0) == (s > 0.0) else 0.36), pairs + int(s) + 1)
	if randi() % 6 == 0:
		Winters.Chips.fly(get_parent(), global_position - way * 8.0, 1, 4.0, 3.0)
	if Winters.far(hero.global_position, global_position) < BROAD + 2.0:
		harms(hero, "run", global_position - way * 6.0)
	if global_position.distance_to(goal) <= 1.0:
		global_position = goal.round()
		Game.shake(2, 160)
		Winters.Chips.fly(get_parent(), global_position, 7, 10.0, 4.0, 0.0, way * 70.0)
		ends = goal
		for turn: float in [1.0, -1.0]:                # to the side where there is more of the floor
			var q: Vector2 = (goal + way.orthogonal() * SLIDES * turn).clamp(ROOM.position, ROOM.end)
			if not Winters.post(get_parent(), q, 14.0) and q.distance_to(ROOM.get_center()) < ends.distance_to(ROOM.get_center()) or ends == goal:
				ends = q
		_enter("skids")


# ---- the end

func on_death() -> void:
	super()
	calling = 0.0
	global_position = global_position.clamp(ROOM.position, ROOM.end).round()
	for n in get_tree().get_nodes_in_group("winters"):
		n.goes()
	if plinth[0].visible:
		for p in plinth:
			p.visible = false
		Winters.Once.shatter(get_parent(), global_position + Vector2(0, 1), 2)
	Winters.Chips.fly(get_parent(), global_position, 14, 20.0, 40.0)
	frost.thaws()
	gate.cracks()
	for c in rime:
		c.falls()
	flakes.many = 14
	flakes.wind = -3.0


func _end(hero: Hero) -> void:
	if anim == "death" and anim_time() < CRASH * STEP_MS and anim_time() > 0:            # (he reels to where he has room to kneel)
		global_position = global_position.move_toward(global_position.clamp(Vector2(Stage.LEFT + 48, 78), Vector2(Stage.RIGHT - 48, 272)), 2.0)
	super(hero)
