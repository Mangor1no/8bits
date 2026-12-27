class_name Siren
extends Boss
## The Siren of Grey Water (docs/script/arc-3-through-a-window.md, chapter 8), a shadow that sings on a black rock, a white flag in her hand. What she
## sings, the water does; and one blow turns back whatever her song carries. What it is made of is in sung.gd. The numbers are the preview page's, too
## (page/js/boss-data.js, combat-siren.js):
## The Refrain: she beats time with the flag, and each stroke sends out three notes in a line, the next line lying another way. Each hangs over a ring.
## A bar later the water leaps up under them, three at a time, in the same order and to the same beat. A struck note turns gold and flies back at her,
## and nothing leaps there; five in one refrain, and she is off-key.
## Its last stroke is no note: with both hands she swings the flag round her, low over the water, and a broad wave runs out before it. Behind a column
## it breaks. She does that, too, as she comes to herself again after she has been off-key or out of breath.
## Tail Slap: for who comes close. The wave of it throws him back.
## Siren Song: black rocks come up out of the water all round hers, and then it draws him onto that reef, and three fishing boats with him, their
## lanterns dark. A blow lights one: that boat sails home, and the song is weaker. A wreck makes it stronger, and the reef wider. Without boats there is
## no song. Behind a column nobody hears it.
## Undertow: into the water she goes, and rock and all are gone. The white flag circles him, and then she comes up under his feet. Who strikes the flag
## has her.
## Hold the Note: the water takes the note's shape, as sand does on a plate that sings, and leaps wherever it is loud; the next time, wherever it was still.
## The last one is loud everywhere but at her rock, and then she is out of breath.
## The Choir: from half her HP the water is dark and high, and two drowned voices sing after her.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that
## time (none: it loops, or has a way of its own).
const OWN := {
	"floods": [1150, 1150, "idle", []],
	"laps": [1500, 1500, "idle", []],
	"leaps": [664, 664, "leap", [0, 1, 2, 3, 4, 5, 6, 7]],
	"sings": [0, 0, "beat", []],
	"takes": [664, 540, "sweep_windup", [0, 1, 2, 3]],
	"sweeps": [498, 498, "sweep", [0, 1, 2, 3, 4, 5]],
	"coils": [664, 540, "slap_windup", [0, 1, 2, 3]],
	"slaps": [498, 498, "slap", [0, 1, 2, 3, 4, 5]],
	"draws": [664, 540, "sing_windup", [0, 1, 2, 3]],
	"beckons": [1080, 900, "sing_windup", [0, 1, 2, 3]],
	"lures": [9500, 9500, "sing", []],
	"holds": [0, 0, "sing", []],
	"calls": [1328, 1328, "sing", []],
	"dives": [498, 498, "dive", [0, 1, 2, 3, 4, 5]],
	"swims": [1500, 1100, "idle", []],
	"strikes": [640, 540, "idle", []],
	"bursts": [249, 249, "leap", [0, 1, 2]],
	"falls": [249, 249, "dive", [3, 4, 5]],
	"flies": [747, 747, "leap", [2, 2, 3, 3, 4, 4, 5, 6, 7]],
	"dazed": [2500, 2200, "daze", []],
}
const STEP_MS := 83                                    # a drawing
const EVERY := {"slap": [2300, 1900], "lure": [24000, 21000], "hold": [19000, 16000], "dive": [16000, 13000], "choir": [15000, 15000]}
const HARM := {"refrain": 0.9, "slap": 1.0, "reef": 0.9, "wreck": 0.9, "undertow": 1.3, "hold": 1.1, "swell": 0.9}
const UNDER := ["floods", "laps", "swims", "strikes"]  # she is under the water
const AWAY := ["floods", "laps", "leaps", "dives", "swims", "strikes", "bursts", "falls", "flies"]      # and no blow finds her
const SPOTS := [Vector2(120, 104), Vector2(-19, 200), Vector2(259, 246)]                                  # where her rock comes up
const FLOOR := Rect2(Stage.LEFT + 14, 50, Stage.BROAD - 28, 238)
const BEAT := [415, 332]                               # ms
const LEAD := 380                                      # from the flag's going up to the first stroke
const TUNES := [[[0, 1, 2, 3], [0, 1, 3, 4], [0, 2, 3, 4], [0, 1, 2, 4]], [[0, 1, 2, 4, 5, 6], [0, 1, 3, 4, 6, 7], [0, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 6]]]
const CHORD := [3, 3]                                  # so many notes with one stroke, side by side in a line,
const APART := 48.0                                    # px over the ground from one to the next
const OFF_KEY := [5, 8]                                # so many of her notes come back, and she loses the tune
const NOTE_HURTS := 0.015                              # of her HP, each,
const FLAG_HURTS := 0.03                               # and when he has her by the flag
const NEAR := Vector2(76, 40)                          # px: her tail gets as far as this
const TAIL := 44.0                                     # it comes down so far ahead of her,
const SLAP := 42.0                                     # on a ring so wide
const ROUND := [58.0, 1.4]                             # her flag sweeps so wide round her, so far to each side (px over the ground, radians),
const RUNS := 178.0                                    # and the wave of it runs so far
const PULL := 46.0                                     # px a second: he runs 76
const REEF := 84.0                                     # px from her rock's middle: so wide the reef is, and the song ends there;
const WIDENS := 10.0                                   # so much wider with every wreck on it,
const TEETH := [[42.0, 6, 0.4], [70.0, 11, 0.0]]       # and so its rocks stand round hers: how far off, how many, from where on
const CRASHES := 54.0                                  # and a boat's planks fly as far as this
const SWIM := 128.0                                    # px a second
const ORBIT := 60.0                                    # she goes round him so far off
const UPS := 40.0                                      # she comes up on a ring so wide
const FILLS := [760, 620]                              # ms from one leap of the water to the next as she holds a note,
const LAST := [2000, 1750]                             # and to the last one
const FLAG := Vector3(9, -24, 46)                      # where a note leaves her: ahead, to her right, up
const THROAT := 49.0
const DIVES := [1.0, 1.0, 0.8, 0.4, 0.1, 0.0]          # how much of the rock there still is in each drawing as she dives,
const DIES := [1.0, 1.0, 1.0, 0.9, 0.6, 0.2, 0.0, 0.0] # and as she falls

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var plain := true                                      # her last move was only a refrain
var tune: Array = []                                   # on which beats its notes are,
var strokes: Array = []                                # and when the flag comes down, for them and for the water's answers (ms)
var turn := 0.0                                        # the line of its first three notes lies this way
var bar := 5                                           # so many beats later the water answers
var sung_ := 0                                         # strokes of it that are done
var sang_at := -1                                      # she has left off to use her tail, and this is when her song began
var off := 0                                           # and have come back
var count := 0
var lit := 0                                           # boats that sail home,
var lost := 0                                          # and that lie on the reef
var passes := 0                                        # times that she still comes up under him
var way := 0.0                                         # she swims this way
var spin := 1.0
var from := Vector2.ZERO
var goal := Vector2.ZERO
var had := false                                       # he has her by the flag
var cleared_ := false
var tide := Sung.Tide.new()
var rock := Sung.Rock.new()
var shade := Sung.Shade.new()
var fin := Sung.Fin.new()
var figure := Sung.Figure.new()
var stave: Sung.Stave


func _ready() -> void:
	super()
	high = 30.0
	rest_ms = 800
	shadow.scale = Vector2.ZERO                        # she sits on a rock
	for k in ["flare-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	for k in ["tide", "rock", "reef", "note", "spout", "jet", "splash", "shade", "fin", "boat", "wreck", "choir", "swell"]:
		pages.append(Game.tex(Sung.SHEET % k))
	position = SPOTS[0]
	fin.her = self
	figure.her = self
	for n in [tide, rock, fin, figure]:
		get_parent().add_child.call_deferred(n)
	add_child(shade)
	again = {"slap": 0, "lure": 0, "hold": 0, "dive": 0, "choir": 0}
	remove_from_group("foe")
	state = "floods"
	state_at = -1
	sprite.visible = false


func _begins() -> void:
	## The screen has opened: grey water runs in over the floor, and something swims in it.
	var t := Game.now()
	again = {"slap": 0, "lure": t + 6000, "hold": t + 15000, "dive": t + 25000, "choir": 0}         # one after another
	for c in _columns():
		tide.stones.append([c.get_center() + Vector2(0, 1), 13.0])
	figure.visible = false
	tide.runs_in()
	_enter("floods")


# ---- where things are

func put(f: float, r: float, z: float) -> Vector2:
	## Where a place on her is seen, from her rock's middle: so far ahead, to her right, and up.
	var a := dir * PI / 4.0
	return Vector2(f * cos(a) - r * sin(a), (f * sin(a) + r * cos(a)) * FLAT - z)


func here() -> bool:
	return not state in AWAY


func throat() -> float:
	return THROAT


func inside(p: Vector2) -> Vector2:
	## There, or as near to it as one can walk.
	p = p.clamp(FLOOR.position, FLOOR.end)
	for c in _columns():
		var foot := c.grow_individual(8, 4, 8, 8)
		if foot.has_point(p):
			p.y = foot.position.y if p.y < c.get_center().y else foot.end.y
	return p


func nearest(at: Vector2) -> Vector2:
	## A sword meets her anywhere on her rock's edge.
	var to := (at - global_position) / Vector2(21, 9)
	return at if to.length() <= 1.0 else global_position + to.normalized() * Vector2(21, 9)


func _columns() -> Array[Rect2]:
	var feet: Array[Rect2] = []
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32.0 and s.shape.size.y <= 32.0:
			feet.append(Rect2(s.global_position - s.shape.size / 2.0, s.shape.size))
	return feet


func _voices() -> Array:
	return get_tree().get_nodes_in_group("choir")


func _notes() -> Array:
	return get_tree().get_nodes_in_group("notes")


# ---- blows

func harm_of(move: String) -> int:
	return roundi(damage * float(HARM[move]))


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"refrain": 12, "hold": 8, "reef": 46, "swell": 36}.get(move, 26)
	if move == "undertow":
		blow["toss_px"] = 34.0
	hero.take_hit(harm_of(move), at, blow, 0)
	return true


func stung(_note: Sung.Note) -> void:
	## One of her notes comes back, the wrong way round.
	if dead or not here():
		return
	off += 1
	FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -THROAT))
	take_hit(maxi(1, roundi(max_hp * NOTE_HURTS)), global_position + Vector2(0, 6), {"flash_frames": 2, "hitstop_ms": 60, "shake_px": 3, "shake_ms": 180})
	if not dead and off >= int(OFF_KEY[int(roused)]) and state in ["sings", "rest"]:
		_breaks_off()


func _breaks_off() -> void:
	## She has lost the tune.
	off = 0
	for n in _notes():
		if n.gold < 0:
			n.goes()
	for b in get_tree().get_nodes_in_group("boats"):
		if b.lit < 0:
			b.goes()
	_quiet()
	Game.shake(3, 220)
	tide.ripples(global_position, 90.0)
	_enter("dazed")


func _quiet() -> void:
	marker.visible = false
	tide.wants = 0.0
	for n in get_tree().get_nodes_in_group("teeth"):
		n.sinks()
	if is_instance_valid(stave):
		stave.goes()
	stave = null


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if not dead and OWN.has(state) and state_at >= 0:  # a blow stops her, too: then she goes on
		state_at += maxi(0, stop_until - t)


# ---- how it goes on

func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	attack = move
	plain = move == "slap" and plain
	struck = false
	marker.visible = false
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])
	sprite.visible = not next in UNDER
	if here() and not is_in_group("foe"):
		add_to_group("foe")
	elif not here():
		remove_from_group("foe")
	fin.shows(next in ["laps", "swims", "strikes"])
	shade.seen = next in ["laps", "swims", "strikes"]


func _rest(ms: int) -> void:
	_quiet()
	super(ms)
	if sprite and rock.up >= 1.0 and not is_in_group("foe"):
		add_to_group("foe")


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the tide is high, and she isn't alone in it
		roused = true
		rest_ms = 480
		tide.turns(Sung.Tide.DARK, global_position)
		_took("choir")
		_enter("calls")
		return
	if ((hero.global_position - global_position) / NEAR).length() < 1.0 and _can("slap"):
		_coils(hero)
		return
	var may := ["lure", "hold", "dive", "choir"].filter(_can)
	if not roused or _voices():
		may.erase("choir")
	if may and plain:                                  # by turns: a refrain, then something else
		may.sort_custom(func(a, b): return again[a] < again[b])
		_took(may[0])
		match may[0]:
			"dive":
				passes = 3 if roused else 2
				spin = -1.0 if randi() % 2 else 1.0
				had = false
				_enter("dives")
			"choir":
				_enter("calls")
			"lure":
				_beckons()
			_:
				_enter("draws")
	else:
		_refrain()


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	var dt := get_physics_process_delta_time()
	velocity = Vector2.ZERO
	match state:
		"floods":
			if over:
				global_position = Vector2(-54, 66)
				way = 0.6
				spin = 1.0
				_enter("laps")
		"laps":
			_swims(Vector2(120, 176), 140.0, 260.0, dt)
			if over:
				from = global_position
				_comes_up(SPOTS[0])
		"leaps":
			rock.up = [0.0, 0.25, 0.7, 1.0, 1.0, 1.0, 1.0, 1.0][mini(7, int(k * 8.0))]
			if over:
				_rest(500)
		"sings":
			_face(hero.global_position - global_position)
			_sings(hero, ms)
		"takes":
			marker.progress = k
			if over:
				_enter("sweeps")
		"sweeps":
			if not struck and ms >= STEP_MS:
				_sweeps(hero)
			if over:
				_rest(rest_ms)
		"coils":
			marker.progress = k
			if over:
				_enter("slaps")
		"slaps":
			if not struck and ms >= STEP_MS:
				_slaps(hero)
			if over:
				if sang_at >= 0 and _notes():              # she takes up her song where it is by now
					var at := sang_at
					attack = "refrain"
					marker.visible = false
					_enter("sings")
					state_at = at
				else:
					_rest(rest_ms / 2)
				sang_at = -1
		"draws":
			_face(hero.global_position - global_position)
			if over:
				figure.sings(_shapes(hero))
				_enter("holds")
		"beckons":
			_face(hero.global_position - global_position)
			marker.progress = 0.5 * k
			if over:
				_lures(hero)
		"lures":
			_face(hero.global_position - global_position)
			_pulls(hero, ms, dt)
		"holds":
			if figure.over():
				_enter("dazed")
		"calls":
			_face(hero.global_position - global_position)
			if not struck and k > 0.3:
				struck = true
				_calls_voices(hero)
			if over:
				_rest(rest_ms)
		"dives":
			rock.up = DIVES[mini(5, int(k * 6.0))]
			if not struck and ms >= 2 * STEP_MS:
				struck = true
				_splash(global_position + Vector2(0, 2))
			if over:
				way = randf() * TAU
				_enter("swims")
		"swims":
			_swims(hero.global_position, ORBIT, SWIM, dt)
			if over:
				from = global_position
				goal = inside(hero.global_position + hero.velocity * 0.25)
				_enter("strikes")
				marker.mark(goal, UPS)
		"strikes":
			var to := (goal - from) / Sung.GROUND
			way += angle_difference(way, to.angle()) * minf(1.0, dt * 9.0)
			global_position = from.lerp(goal, k * k)
			marker.progress = k
			_steers()
			if over:
				dir = 2
				aim = 2
				global_position = goal
				_enter("bursts")
				_bursts(hero)
		"bursts":
			if over:
				passes -= 1
				if passes <= 0:
					_flies()
				else:
					_enter("falls")
					_splash(global_position + Vector2(0, 2))
		"falls":
			if over:
				_enter("swims")
		"flies":
			var up := clampf(k * 9.0 / 4.0, 0.0, 1.0)
			global_position = from.lerp(goal, up)
			sprite.position.y = -roundf(4.0 * 30.0 * up * (1.0 - up))
			rock.up = up
			if up >= 1.0 and not struck:
				struck = true
				Game.shake(2, 160)
				tide.ripples(goal, 40.0)
			if over:
				sprite.position.y = 0.0
				if had:
					_enter("dazed")
				else:
					_rest(rest_ms)
		"dazed":
			if over:
				_takes(hero)                               # she comes to herself again, and the first thing she does is swing that flag
	rock.global_position = (goal if state == "flies" else global_position) - Vector2(0, 0.5) if rock.up > 0.0 else rock.global_position


func _striking() -> bool:
	return state in ["slaps", "sweeps", "holds"] or not here()


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	if state == "sings":
		return _beats(ms)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


# ---- the Refrain

func _refrain() -> void:
	attack = "refrain"
	plain = true
	var beat: int = BEAT[int(roused)]
	tune = TUNES[int(roused)].pick_random()
	bar = int(tune[-1]) + 2
	turn = randi() % 4 * PI / 4.0
	sung_ = 0
	off = 0
	strokes = tune.map(func(n): return LEAD + int(n) * beat) + tune.map(func(n): return LEAD + (int(n) + bar) * beat)
	_enter("sings")
	var voices := _voices()
	for v in voices.size():                            # they sing it after her, by turns, as the water answers her
		voices[v].to_sing = []
		for i in range(v, tune.size(), 2):
			var at := state_at + LEAD + (int(tune[i]) + bar) * beat
			voices[v].to_sing.append([at, at + 4 * beat])


func _sings(hero: Hero, ms: int) -> void:
	while sung_ < tune.size() and ms >= int(strokes[sung_]):
		sung_ += 1
		var p := put(FLAG.x, FLAG.y, 0.0)
		sings_out(global_position + p, FLAG.z, Game.now() + bar * int(BEAT[int(roused)]), int(CHORD[int(roused)]))
		tide.ripples(global_position, 30.0)
	if sung_ == tune.size():
		if ms >= int(strokes[-1]) + 260 and _notes().is_empty():
			_takes(hero)
		elif ms >= int(strokes[sung_ - 1]) + 300 and ((hero.global_position - global_position) / NEAR).length() < 0.9 and _can("slap"):
			var at := state_at
			_coils(hero)                               # her song goes on without her
			sang_at = at


func _beats(ms: int) -> int:
	## The flag goes up, and down, and back, however long the beat is: which of its drawings.
	var last := -9999
	var next := 9999
	for s in strokes:
		if int(s) <= ms:
			last = int(s)
		else:
			next = int(s)
			break
	if next - ms <= STEP_MS:
		return 2
	if ms - last < STEP_MS:
		return 3
	if next - ms <= 2 * STEP_MS:
		return 1
	if ms - last < 2 * STEP_MS:
		return 4
	return 0 if next - ms < 9999 - ms else 5


func sings_out(at: Vector2, high_: float, due: int, many := 1) -> void:
	## Notes leave her, side by side in a line, or one of them one of the voices, and the water will leap under them then.
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if dead or hero == null or hero.dead:
		return
	var goals := _line(hero, sung_ > 1 or state != "sings", many)
	for i in goals.size():
		var n := Sung.Note.new()
		n.her = self
		n.kind = count % 3
		n.from = at
		n.from_high = high_ + 7.0 * i
		n.goal = goals[i]
		n.due = due
		n.position = at
		count += 1
		get_parent().add_child(n)


func _line(hero: Hero, ahead: bool, many: int) -> Array[Vector2]:
	## So many places side by side, where no other note hangs; the line of the next stroke lies another way.
	var res: Array[Vector2] = [_spot(hero, ahead)]
	var hung := _notes().map(func(n): return n.goal)
	for j in 4:
		for s: float in [1.0, -1.0, 2.0, -2.0]:
			var p := (res[0] + Vector2.from_angle(turn + (sung_ + j) * PI / 4.0) * s * APART * Sung.GROUND).round()
			if res.size() < many and inside(p).distance_to(p) <= 3.0 and Sung.far(p, global_position) > 40.0 and (hung + res).all(func(q): return Sung.far(p, q) > APART - 3.0):
				res.append(p)
	while res.size() < many:                           # (no room for a line there: wherever there is some)
		res.append(_spot(hero, ahead, res))
	return res


func _takes(hero: Hero) -> void:
	## The last stroke. She takes the flag in both hands, and swings it back.
	aim = dir8((hero.global_position - global_position) / Sung.GROUND)
	_enter("takes")
	marker.fan(global_position, RUNS, Vector2.from_angle(aim * PI / 4.0) * Sung.GROUND, Sung.Swell.HALF)


func _sweeps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(3, 220)
	tide.ripples(global_position, 60.0)
	Sung.Swell.runs(self, aim)
	var to := (hero.global_position - global_position) / Sung.GROUND
	if to.length() < float(ROUND[0]) and absf(angle_difference(to.angle(), aim * PI / 4.0)) < float(ROUND[1]):
		harms(hero, "swell", global_position)


func dry(p: Vector2) -> bool:
	## There stands a column between her and that place.
	return _columns().any(func(c): return _cuts(c.grow_individual(2, 3, 2, 3), global_position, p))


func _spot(hero: Hero, ahead: bool, taken: Array[Vector2] = []) -> Vector2:
	## Where he is, or is about to be, or beside that: not where another one hangs.
	var at := hero.global_position + (hero.velocity * 0.4 if ahead else Vector2.ZERO)
	var best := inside(at.round())
	var room := -INF
	for i in 22:
		var p := inside((at + (Vector2.ZERO if i == 0 else Vector2.from_angle(randf() * TAU) * Sung.GROUND * randf_range(24.0, 30.0 + 5.0 * i))).round())
		var least := Sung.far(p, global_position) - 14.0
		for n in _notes():
			least = minf(least, Sung.far(p, n.goal))
		for q in taken:
			least = minf(least, Sung.far(p, q))
		if least >= APART:
			return p
		if least > room:
			room = least
			best = p
	return best


# ---- Tail Slap

func _coils(hero: Hero) -> void:
	_took("slap")
	aim = dir8((hero.global_position - global_position) / Vector2(1, FLAT))
	_enter("coils")
	var a := aim * PI / 4.0
	marker.mark(global_position + Vector2(cos(a), sin(a) * FLAT) * TAIL, SLAP)


func _slaps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(3, 200)
	_splash(marker.position + Vector2(0, 3))
	Sung.Once.crown(get_parent(), marker.position, SLAP - 10.0, 9)
	tide.ripples(marker.position, 70.0)
	if marker.holds(hero.global_position):
		harms(hero, "slap", global_position)
	elif Sung.far(hero.global_position, marker.position) < 78.0 and not hero.dead:           # the wave of it
		var off_ := hero.global_position - global_position
		hero.kb_dir = off_.normalized() if off_ else Vector2.DOWN
		hero.kb_px = 26.0
		hero.kb_from = Game.now()
		hero.kb_done = 0.0


func _splash(at: Vector2) -> void:
	Sung.Once.splash(get_parent(), at)
	tide.ripples(at, 34.0)


# ---- Siren Song

func strong() -> float:
	return clampf(1.0 - 0.3 * lit + 0.12 * lost, 0.25, 1.3)


func reef() -> float:
	return REEF + WIDENS * lost


func _beckons() -> void:
	## The reef: black rocks that come up round hers, the near ones first; as the song ends they sink again.
	lit = 0
	lost = 0
	_enter("beckons")
	marker.mark(global_position, REEF)
	var k := 0
	for row: Array in TEETH:
		for i in int(row[1]):
			k += 1
			var p := (global_position + Vector2.from_angle(float(row[2]) + (i + randf_range(0.0, 0.5)) / float(row[1]) * TAU) * Sung.GROUND * (float(row[0]) + randf_range(0.0, 7.0))).round()
			if Rect2(Stage.LEFT + 12, 48, Stage.BROAD - 24, 246).has_point(p) and not _columns().any(func(c): return c.grow_individual(9, 3, 9, 6).has_point(p)):
				var tooth := Sung.Tooth.new()
				tooth.position = p
				tooth.kind = (k * 3 + k / 4) % 5
				tooth.born = Game.now() + int(float(row[0]) * 5.0) + randi() % 160
				get_parent().add_child(tooth)
				tide.ripples(p, 16.0)


func _lures(hero: Hero) -> void:
	_enter("lures")
	marker.progress = 0.5
	stave = Sung.Stave.new()
	stave.from = global_position + Vector2(0, -THROAT)
	stave.to = stave.from
	get_parent().add_child(stave)
	var starts := []                                   # out of the grey, with nothing in their way
	for p: Vector2 in [Vector2(-132, 80), Vector2(-130, 114), Vector2(-132, 208), Vector2(-79, 282), Vector2(36, 286), Vector2(204, 286), Vector2(302, 280), Vector2(375, 226), Vector2(375, 134), Vector2(375, 80), Vector2(-6, 58), Vector2(246, 58)]:
		if Sung.far(p, global_position) > REEF + 84.0 and Sung.far(p, global_position) < 340.0 and hero.global_position.distance_to(p) > 30.0 and not _columns().any(func(c): return _cuts(c.grow(11), p, global_position)):
			starts.append(p)
	starts.shuffle()
	var took := []
	for p: Vector2 in starts:                          # from three sides
		if took.size() < 3 and took.all(func(q): return p.distance_to(q) > 130.0):
			took.append(p)
	for p: Vector2 in starts:
		if took.size() < 3 and not p in took:
			took.append(p)
	for i in took.size():
		var b := Sung.Boat.new()
		b.her = self
		b.position = took[i]
		b.waits = 250 + i * 700
		get_parent().add_child(b)


func _heard(hero: Hero) -> Vector2:
	## As far as her song gets on its way to him: a column stands in it.
	var to := hero.global_position
	for c in _columns():
		if _cuts(c.grow_individual(2, 3, 2, 3), global_position, to):
			return global_position.lerp(to, clampf(global_position.distance_to(c.get_center()) / global_position.distance_to(to), 0.0, 1.0))
	return to


func _pulls(hero: Hero, ms: int, dt: float) -> void:
	var to := _heard(hero)
	stave.to = to + Vector2(0, -16)
	stave.strong = strong()
	tide.wants = strong()
	tide.rock = global_position
	marker.radius = reef()
	marker.progress = 0.5
	var way_ := global_position - hero.global_position
	if to == hero.global_position and ms > 350 and not hero.dead and not hero.frozen() and Game.now() > hero.toss_from + Hero.TOSS_MS:
		hero.move_and_collide(way_.normalized() * PULL * strong() * dt)
		if Sung.far(hero.global_position, global_position) < reef() and harms(hero, "reef", global_position):
			_splash(hero.global_position + Vector2(0, 2))
	var out := get_tree().get_nodes_in_group("boats")
	if ms > 2600 and out.filter(func(b): return b.lit < 0).is_empty() or ms >= _long("lures"):
		for b in out:
			if b.lit < 0:
				b.goes()
		_rest(rest_ms)


func lit_one() -> void:
	## He has lit its lantern.
	lit += 1
	if state == "lures" and lit >= 3:
		_breaks_off()


func wrecks(boat: Sung.Boat) -> void:
	lost += 1
	Sung.Once.plays(get_parent(), "wreck", Vector2i(100, 80), Vector2i(50, 56), boat.global_position)
	Sung.Once.crown(get_parent(), boat.global_position, CRASHES - 12.0, 9)
	tide.ripples(boat.global_position, 60.0)
	Game.shake(3, 220)
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if hero and Sung.far(hero.global_position, boat.global_position) < CRASHES:
		harms(hero, "wreck", boat.global_position)


# ---- Undertow

func _swims(round_: Vector2, wide: float, speed_: float, dt: float) -> void:
	## Round that place, or on her way there.
	var out := (global_position - round_) / Sung.GROUND
	if out.length() < 4.0:
		out = Vector2.from_angle(way) * 4.0
	var to := round_ + out.normalized().rotated(spin * 0.8) * wide * Sung.GROUND
	to = to.clamp(FLOOR.position + Vector2(8, 8), FLOOR.end - Vector2(8, 8))
	way += clampf(angle_difference(way, ((to - global_position) / Sung.GROUND).angle()), -6.0 * dt, 6.0 * dt)
	global_position = (global_position + Vector2.from_angle(way) * Sung.GROUND * speed_ * dt).clamp(FLOOR.position, FLOOR.end)
	_steers()


func _steers() -> void:
	shade.way = way
	fin.way = way


func _bursts(hero: Hero) -> void:
	marker.land()
	Game.shake(4, 240)
	_splash(goal + Vector2(0, 2))
	Sung.Once.crown(get_parent(), goal, UPS - 9.0, 9)
	if marker.holds(hero.global_position):
		harms(hero, "undertow", goal + Vector2(0, 1) if hero.global_position.distance_to(goal) > 2.0 else goal + Vector2(0, -4))


func _far_spot() -> Vector2:
	## Her rock comes up somewhere else, and not under him.
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	var may := SPOTS.filter(func(p): return p.distance_to(rock.global_position) > 20.0)
	may.shuffle()
	if hero:
		may.sort_custom(func(a, b): return minf(70.0, a.distance_to(hero.global_position)) > minf(70.0, b.distance_to(hero.global_position)))
	for p in may:
		if _voices().all(func(v): return v.global_position.distance_to(p) > 40.0):
			return p
	return may[0]


func _flies() -> void:
	## From where she is, over the water, and onto it.
	from = global_position
	goal = _far_spot()
	_enter("flies")
	_splash(from + Vector2(0, 2))


func _comes_up(spot: Vector2) -> void:
	global_position = spot
	dir = 2
	aim = 2
	_enter("leaps")
	_splash(spot + Vector2(0, 2))


func caught(dmg: int, tier: Dictionary) -> void:
	## He has struck her flag.
	if not state in ["swims", "strikes"]:
		return
	had = true
	passes = 0
	marker.visible = false
	dir = 2
	aim = 2
	_flies()
	take_hit(dmg + roundi(max_hp * FLAG_HURTS), global_position + Vector2(0, 6), tier)


# ---- Hold the Note

func _shapes(hero: Hero) -> Array:
	## Each of them twice, and the second time it is loud where it was still.
	var ms: int = FILLS[int(roused)]
	var beats := []
	var kinds := [[4.0, 72.0], [0.0, 64.0], [6.0, 80.0], [3.0, 68.0]]
	kinds.shuffle()
	var off_ := (hero.global_position - global_position) / Sung.GROUND
	for i in (2 if roused else 1):                     # (where he stands it is loud)
		var b := [kinds[i][1], off_.length() + randf_range(-0.1, 0.1) * kinds[i][1], kinds[i][0], randf_range(-0.4, 0.4) - kinds[i][0] * off_.angle(), 0.0, ms + (260 if i == 0 else 0)]
		beats.append(b)
		var c := b.duplicate()
		c[1] += c[0] / 2.0
		c[5] = ms
		beats.append(c)
	beats.append([70.0, 0.0, 0.0, 0.0, Sung.Figure.HOLE, LAST[int(roused)]])
	return beats


# ---- the Choir

func _calls_voices(hero: Hero) -> void:
	var places := [Vector2(-20, 156), Vector2(263, 112), Vector2(-16, 262), Vector2(276, 240), Vector2(263, 66), Vector2(120, 282), Vector2(-40, 90)]
	places.shuffle()
	var took := []
	for p: Vector2 in places:
		if took.size() < 2 and p.distance_to(global_position) > 66.0 and p.distance_to(hero.global_position) > 34.0 and took.all(func(q): return p.distance_to(q) > 90.0) \
				and SPOTS.all(func(q): return p.distance_to(q) > 40.0):
			took.append(p)
	for p: Vector2 in took:
		var v := Sung.Voice.new()
		v.her = self
		v.position = p
		get_parent().add_child(v)


# ---- the end

func on_death() -> void:
	super()
	struck = false
	_quiet()
	figure.ends()
	fin.shows(false)
	shade.seen = false
	for n in get_tree().get_nodes_in_group("sung"):
		n.goes()
	for i in 3:                                        # Coralie sings back
		var a := Sung.Answer.new()
		a.her = self
		a.from = Vector2(Stage.RIGHT + 80, 150 + i * 34)
		a.waits = 60 + i * 190
		a.kind = i
		get_parent().add_child(a)


func _end(hero: Hero) -> void:
	## She falls into the water, and it is clear from where she lies outward.
	if anim == "death":
		rock.up = DIES[mini(7, anim_time() / STEP_MS)]
		if anim_time() >= 4 * STEP_MS and not struck:
			struck = true
			_splash(global_position + Vector2(0, 2))
	elif not cleared_:
		cleared_ = true
		rock.up = 0.0
		tide.turns(Sung.Tide.CLEAR, global_position)
		tide.stones.append([global_position + Vector2(0, 2), 24.0])
	super(hero)
