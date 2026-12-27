class_name Sandshade
extends Boss
## The Sandshade Scorpion (docs/script/arc-5-two-pairs-of-hands.md, chapter 13): "Big bug. Bad bug." It has swallowed the noon of the desert, and carries it in the
## glasses of its tail. Sand is its element: it runs below it, and it can stop on it. But its sting is so hot that sand melts, and glass is Lio's: glowing it burns
## him; cold it bears him, and nothing gets through it from below, and nothing can stop on it from above. So he chooses where the glass goes, by where he stands as
## it stings, and then he has to be behind it, or on it. What it is made of is in dunes.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-scorpion.js):
## Sting: it strikes over its head at him, and there is a lake of glass, three or four times over. Snip, Snap: the right one, and then the left; later both at once.
## Sand Dive: it runs below at him, and up under his feet. Unless he stands on glass: BONK. Scuttle: it runs him down, stops in time, turns about, and comes again.
## Unless there is glass in its way. The Burning Glass: it holds its sting up to the sun, and two burning spots, later three, are after him, and leave ribbons of
## glass, till its tail is empty. The Hourglass: it digs itself in, and all of the sand runs down to it, and he with it; and its tail flings molten glass at him; on
## a sheet of it he comes slower, as on a raft. Then the glass is turned, and there are two waves of sand.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that time (none: it loops, or
## has a way of its own).
const OWN := {
	"hides": [1700, 1700, "idle", []],
	"walks": [2000, 1700, "walk", []],                 # (or until it is there)
	"lifts": [840, 720, "sting_windup", [0, 1, 2, 3, 3]],
	"again": [570, 500, "sting_windup", [1, 2, 3, 3]],
	"stings": [498, 498, "sting", [0, 1, 2, 3, 4, 5]],
	"opens": [640, 550, "snip_windup", [0, 1, 2]],
	"snips": [996, 996, "snip", [0, 1, 2, 3, 3, 3, 3, 3, 4, 5, 6, 7]],
	"spreads": [760, 660, "clap_windup", [0, 1, 1]],
	"claps": [415, 415, "clap", [0, 1, 2, 2, 3]],
	"backs": [590, 520, "run", []],                    # (or until it is there)
	"scrabbles": [840, 720, "run", []],
	"wheels": [690, 610, "run", []],                   # it has turned about, and its feet run again
	"runs": [0, 0, "run", []],
	"skids": [249, 249, "skid", [0, 1, 2]],
	"slips": [0, 0, "slip", []],
	"tumbles": [249, 249, "tumble", [0, 1, 2]],
	"dazed": [2300, 2000, "daze", []],
	"rights": [332, 332, "right", [0, 1, 2, 3]],
	"dives": [498, 498, "dive", [0, 1, 2, 4, 5, 7]],
	"digs": [3000, 2700, "idle", []],                  # (or until it is there)
	"comes": [690, 610, "idle", []],
	"erupts": [581, 581, "rise", [0, 1, 2, 3, 4, 5, 6]],
	"stuck": [2200, 1900, "stuck", []],
	"frees": [581, 581, "rise", [0, 1, 2, 3, 4, 5, 6]],
	"aims": [664, 560, "lens_windup", [0, 1, 2, 3]],
	"burns": [4150, 4150, "lens", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]],
	"spent": [1900, 1700, "spent", [0, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 9]],
	"draws": [5000, 5000, "funnel", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]],
	"turns": [581, 581, "rise", [0, 1, 2, 3, 4, 5, 6]],
}
const STEP_MS := 83                                    # a drawing
const QUICK := 1.35                                    # so much quicker its feet go than they were drawn for
const HARM := {"sting": 1.0, "burn": 0.4, "snip": 0.7, "clap": 1.1, "burst": 1.0, "run": 0.9, "ray": 0.4, "snap": 1.0, "wave": 0.8, "gob": 0.6}
const TURNS := [["sting", "scuttle", "lens", "dive"], ["sting", "hourglass", "sting", "scuttle", "lens", "dive"]]       # in turn, in each half
const BELOW := ["hides", "digs", "comes"]              # nobody can strike it then,
const SUNK := ["stuck", "draws"]                       # and then there is little of it to be seen
const SOFT := {"dazed": 1.5, "stuck": 1.25, "spent": 1.25}                              # so much a blow does then: its belly has no glass on it
const GROUND := Dunes.GROUND
const ROOM := Rect2(Stage.LEFT + 40, 84, Stage.BROAD - 80, 194)                  # where it stands,
const EDGE := Rect2(Stage.LEFT + 28, 62, Stage.BROAD - 56, 224)                  # as far as this it goes when it strikes,
const TRACK := Rect2(Stage.LEFT + 20, 58, Stage.BROAD - 40, 230)                 # and as far as this when it runs
const POOL := Rect2(Stage.LEFT + 52, 68, Stage.BROAD - 104, 208)                  # where there is room for the lake that its sting melts
const LIT := Rect2(Stage.LEFT + 22, 56, Stage.BROAD - 44, 234)                   # as far as this the sun burns
const SPOT := Vector2(120, 132)
const MIDDLE := Vector2(120, 170)                      # of the floor: there it digs itself in
const HP := 900
const WALKS := 83.0                                    # px a second
const CLOSE := 140.0                                   # px over the ground: as near as this it comes to sting,
const NEAR := 62.0                                     # and as near as this it snips
const STING := 44.0                                    # px ahead of it: there its sting comes down,
const STUNG := 74.0                                    # as wide as this,
const LUNGE := 96.0                                    # and so far it leaps for that
const STINGS := [3, 4]
const SNIPS := 132.0                                   # px: so far a pincer reaches,
const SIDE := deg_to_rad(35)                           # so far beside its way one of them sweeps,
const HALF := deg_to_rad(55)                           # and so wide to either side of that
const CLAPS := 150.0                                   # and both
const BOTH := deg_to_rad(75)
const RUNS := 285.0                                    # px a second
const SLIDES := 260.0
const PAST := 84.0                                     # px: so far beyond him it runs,
const BRAKES := 34.0                                   # and that is the way it stops in
const LEAST := 96.0                                    # (for less than this it isn't worth it)
const BACKS := 285.0                                   # px a second: backwards, for its run-up
const SKIDS := 136.0                                   # px: so far it goes on beyond the glass, until its feet catch in the sand
const LANE := 44.0                                     # px over the ground: so much to either side it strikes, itself and the sand that it throws
const HOLDS := 34.0                                    # px: so far before it it holds its pincers
const RUNS_ := [3, 4]
const DIGS := [125.0, 143.0]                           # px a second
const DIVES := [2, 3]
const BURST := 78.0                                    # px: so far round it the sand flies up,
const BURIED := 84.0                                   # and so far it covers glass
const SPOTS := [2, 3]                                  # where the sun burns: so many spots,
const BURNT := 33.0                                    # so wide,
const APART := 84.0                                    # and so far from one another they keep
const FOLLOWS := [58.0, 65.0]                          # px a second
const BEAD := 22.0                                     # px from one piece of its ribbon to the next
const TIP := [Vector2(-31, -87), Vector2(-23, -99), Vector2(-1, -104), Vector2(22, -100), Vector2(31, -88), Vector2(23, -77), Vector2(0, -73), Vector2(-22, -76)]       # its sting, held up to the sun
const DRAWS := [53.0, 40.0]                            # px a second: so fast the sand runs, at the middle and at its edge
const SNAPS := 70.0                                    # px from the middle: there are its pincers
const GOBS := 6                                        # so many its tail flings out of the funnel,
const GOB_MS := Vector2i(500, 640)                     # the first after so long, and one after the other
const AFTER := 900                                     # ms after the first wave there is another
const HURT := {"bonk": 0.03, "crash": 0.03, "ray": 0.03}                                # of its HP: what it does to itself

var roused := false                                    # the second half of the fight
var turn_i := 0
var walked := false
var since := 0                                         # turns since it snipped
var left_ := 0                                         # stings, runs or dives still to come
var way := Vector2.DOWN
var from := Vector2.ZERO
var goal := Vector2.ZERO
var at_ := Vector2.ZERO                                # where its sting comes down
var thrown := Vector2.INF                              # there the sand flew up beside it, last
var flung := 0
var puffed := 0
var spins := 1
var post := false                                      # something stands in its way
var pane := Vector2.ZERO                               # it has its head through a sheet there
var flips := false                                     # it was on its back as it died
var sand := Drift.Snow.new()
var glass := Dunes.Glass.new()
var ridge := Dunes.Ridge.new(glass)
var ray := Dunes.Ray.new()
var wind := Dunes.Wind.new()
var pit: Dunes.Pit
var stars: Array[Drift.Stars] = [Drift.Stars.new(), Drift.Stars.new()]


func _ready() -> void:
	super()
	high = 20.0
	speed = 0.0
	lingers = 4.4                                      # (the small one takes its time)
	rest_ms = 290
	for p in Dunes.PICTURES:
		pages.append(Game.tex(Dunes.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = SPOT
	shadow.texture = blob(63, 25)
	marker.tone = Color8(0xA8, 0x14, 0x3C)             # (red would be lost on this sand)
	sand.texture = Game.tex(Dunes.SHEET % "sand")
	sand.round_.texture = Game.tex(Dunes.SHEET % "desert")
	sand.round_.hframes = 1
	sand.material.set_shader_parameter("whole", 0)
	sand.material.set_shader_parameter("trodden", 1)
	sand.began = 0                                     # (it lies there already)
	sand.hard = true
	for i in 2:
		stars[i].near = i == 1
		stars[i].visible = false
		add_child(stars[i])
	move_child(stars[0], sprite.get_index())
	for n in [sand, wind, ridge, glass, ray]:
		get_parent().add_child.call_deferred(n)
	remove_from_group("foe")
	state = "hides"
	state_at = -1
	sprite.visible = false
	shadow.visible = false
	box = Drift.NOBODY


func _begins() -> void:
	## The screen has opened: nobody. But something runs round below the sand.
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		var cap := Dunes.picture("caps", Vector2i(19, 33), Vector2i(9, 33))
		cap.frame = i
		cap.position = Vector2(c.get_center().x, c.end.y + 0.1)
		get_parent().add_child(cap)
	_enter("hides")
	global_position = _round(0.0)
	ridge.comes(global_position, Vector2.RIGHT)


# ---- where things are

func here() -> bool:
	return not state in BELOW and not dead


func ahead(px: float, face := aim) -> Vector2:
	return global_position + Dunes.toward(face * PI / 4.0) * px


func nearest(at: Vector2) -> Vector2:
	## A sword meets it anywhere on what it stands on, or lies on.
	var half := Vector2(26, 13) if state in SUNK else Vector2(36, 18)
	var to := (at - global_position) / half
	return at if to.length() <= 1.0 else global_position + to.normalized() * half


func _free(p: Vector2, wide := 30.0) -> bool:
	return Drift.columns(get_parent()).all(func(c): return ((p - c.get_center()) / Vector2(wide, wide * 0.55)).length() >= 1.0)


func _stand(p: Vector2, room := ROOM) -> Vector2:
	## There, or as near to it as it has room to stand.
	p = p.clamp(room.position, room.end)
	if _free(p):
		return p.round()
	var best := SPOT
	for c in Drift.columns(get_parent()):
		for i in 16:
			var q := c.get_center() + Vector2.from_angle(i * PI / 8.0) * Vector2(32, 18)
			if room.has_point(q) and _free(q) and q.distance_to(p) < best.distance_to(p):
				best = q
	return best.round()


func _face(to: Vector2) -> void:
	super(to / GROUND)                                 # (it is drawn as it lies on the ground)


func _looks(hero: Hero) -> void:
	_face(hero.global_position - global_position)


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"burn": 10, "ray": 8, "snip": 18, "sting": 24}.get(move, 22)
	if move in ["burst", "snap", "wave", "run", "clap"]:
		blow["toss_px"] = {"snap": 74.0, "burst": 44.0}.get(move, 34.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	var t := maxi(stop_until, Game.now())
	super(roundi(dmg * float(SOFT.get(state, 1.0))), at, tier, stun_ms)
	if not dead and OWN.has(state) and state_at >= 0:  # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)


func _hurts(how: String) -> void:
	## What it does to itself.
	super.take_hit(roundi(max_hp * float(HURT[how])), global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 90, "shake_px": 0})


# ---- how it goes on

func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])
	_shows()


func _shows() -> void:
	sprite.visible = not state in BELOW
	shadow.visible = sprite.visible and not state in SUNK
	for s in stars:
		s.visible = state == "dazed" or state == "stuck"
		s.high = 40.0 if state == "stuck" else 30.0
		s.position = Dunes.toward(aim * PI / 4.0) * (18.0 if state == "stuck" else 22.0)
	box = Vector2(40, 8) if here() else Drift.NOBODY
	if here() and not is_in_group("foe"):
		add_to_group("foe")
	elif not here():
		remove_from_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	super(ms)
	if ray:
		ray.goes()
		_shows()


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # with both of them, now
		roused = true
		rest_ms = 200
		turn_i = 0
		walked = false
		since = 0
		attack = "snip"
		_spreads(hero)
		return
	var turns: Array = TURNS[int(roused)]
	var to := Dunes.far(hero.global_position, global_position)
	if to < NEAR and since >= 1:
		since = 0
		attack = "snip"
		_opens(hero)
		return
	attack = turns[turn_i % turns.size()]
	if attack == "sting" and to > CLOSE and not walked:
		walked = true
		_enter("walks")
		return
	_begin_turn(hero)


func _begin_turn(hero: Hero) -> void:
	walked = false
	since += 1
	turn_i += 1
	_looks(hero)
	match attack:
		"sting":
			left_ = STINGS[int(roused)]
			_aims_at(hero)
			_enter("lifts")
		"scuttle":
			left_ = RUNS_[int(roused)]
			_backs(hero)
		"dive":
			left_ = DIVES[int(roused)]
			_enter("dives")
		"lens":
			_enter("aims")
		"hourglass":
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
		"hides":
			global_position = _round(k)
			ridge.to(global_position)
			if over:
				_erupts(hero, false)
		"walks":
			var to := hero.global_position - global_position
			_face(to)
			velocity = _way(to) * WALKS
			if (over or Dunes.far(hero.global_position, global_position) < CLOSE - 12.0) and _stood():
				_begin_turn(hero)
		"lifts", "again":
			if k < (0.3 if state == "lifts" else 0.12):
				_aims_at(hero)
			marker.progress = k
			if over:
				dir = aim
				from = global_position
				_enter("stings")
		"stings":
			global_position = from.lerp(goal, clampf(ms / 100.0, 0.0, 1.0)).round()
			if not struck and ms >= STEP_MS:
				_stings(hero)
			if over:
				left_ -= 1
				if left_ > 0:
					_aims_at(hero)
					_enter("again")
				else:
					_rest(rest_ms)
		"opens":
			if k < 0.35:
				_looks(hero)
				_half(1)
			marker.progress = k
			if over:
				dir = aim
				left_ = 3
				_enter("snips")
		"snips":
			if left_ == 3 and ms >= STEP_MS:
				_shuts(hero, 1)
			elif left_ == 2 and ms >= STEP_MS * 2:
				left_ = 1
				_half(-1)
			elif left_ == 1:
				marker.progress = clampf((ms - STEP_MS * 2) / (STEP_MS * 7.0), 0.0, 1.0)
				if ms >= STEP_MS * 9:
					_shuts(hero, -1)
			if over:
				if roused:
					_spreads(hero)
				else:
					_rest(rest_ms)
		"spreads":
			if k < 0.25:
				_looks(hero)
				_both()
			marker.progress = k
			if over:
				dir = aim
				_enter("claps")
		"claps":
			if not struck and ms >= STEP_MS:
				_claps(hero)
			if over:
				_rest(rest_ms)
		"backs":
			_looks(hero)
			global_position = global_position.move_toward(goal, BACKS * dt)
			_dust(t, 110)
			if global_position.distance_to(goal) < 1.0 or over:
				_scrabbles(hero)
		"scrabbles", "wheels":
			if k < 0.25:
				_lane(hero)
			marker.progress = k
			_dust(t, 110)
			if over:
				marker.visible = false
				dir = aim
				_enter("runs")
		"runs":
			_runs(hero, t, dt)
		"skids":
			global_position = from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k)).round()
			_bumps(hero)
			if k < 0.7 and glass.holds(global_position):
				_slips()
			elif over:
				left_ -= 1
				if left_ > 0:
					_about(hero)
				else:
					_rest(rest_ms)
		"slips":
			if t - turned_at >= STEP_MS:
				turned_at = t
				aim = posmod(aim + spins, 8)
				dir = aim
			global_position = global_position.move_toward(goal, SLIDES * dt)
			glass.cracks(global_position)
			_bumps(hero)
			if global_position.distance_to(goal) < 1.0:
				if not post and glass.holds(global_position):         # (here is more of it)
					_on(60.0)
				else:
					_crashes()
		"tumbles":
			global_position = from.lerp(goal, k).round()
			if over:
				Dunes.Once.puff(get_parent(), global_position + Vector2(-20, 4), 2)
				Dunes.Once.puff(get_parent(), global_position + Vector2(20, 4), 2)
				Game.shake(2, 160)
				glass.shatters()
				_enter("dazed")
		"dazed":
			if over:
				_enter("rights")
		"rights":
			if over:
				_rest(260)
		"dives":
			shadow.visible = ms < STEP_MS * 3
			if not struck and ms >= STEP_MS * 3:
				struck = true
				Dunes.Once.burst(get_parent(), ahead(20.0), false)
				Dunes.Once.hole(get_parent(), ahead(18.0))
				Game.shake(2, 200)
			if over:
				_looks(hero)
				ridge.comes(global_position, (hero.global_position - global_position) / GROUND)
				_enter("digs")
		"digs":
			var to := MIDDLE if attack == "hourglass" else hero.global_position
			global_position = global_position.move_toward(to, (150.0 if attack == "hourglass" else DIGS[int(roused)]) * dt)
			ridge.to(global_position)
			if global_position.distance_to(to) < 6.0 or over:
				if attack == "hourglass":
					_digs_in(hero)
				else:
					global_position = to.clamp(Vector2(Stage.LEFT + 16, 52), Vector2(Stage.RIGHT - 16, 292)).round()
					marker.mark(global_position, BURST)
					marker.lean = GROUND.y
					_enter("comes")
		"comes":
			marker.progress = k
			if over:
				if glass.holds(global_position):
					_bonk(hero)
				else:
					_erupts(hero, true)
		"erupts", "frees", "turns":
			shadow.visible = ms >= STEP_MS * 2
			global_position = from.lerp(goal, clampf((ms - 166) / 166.0, 0.0, 1.0)).round()
			if not struck and ms >= STEP_MS * 4:
				struck = true
				Game.shake(2, 160)
				Dunes.Once.puff(get_parent(), global_position + Vector2(-26, 6), 2)
				Dunes.Once.puff(get_parent(), global_position + Vector2(26, 6), 2)
			if over:
				if state == "turns":
					_enter("spent")
				elif state == "erupts" and left_ > 0:
					_looks(hero)
					_enter("dives")
				else:
					_rest(rest_ms)
		"stuck":
			if over:
				from = global_position
				goal = _stand(from)
				Dunes.Once.burst(get_parent(), from, false)
				glass.breaks(pane)
				_enter("frees")
		"aims":
			if k < 0.5:
				_looks(hero)
			if over:
				dir = aim
				ray.burns(global_position + TIP[dir], _spots(hero))
				_enter("burns")
		"burns":
			_burns(hero, ms, dt)
			if over:
				ray.goes()
				_enter("spent")
		"spent":
			if over:
				_rest(260)
		"draws":
			if flung < GOBS and ms >= GOB_MS.x + GOB_MS.y * flung:
				_flings(hero)
			_draws(hero, dt)
			if over:
				_turns_it()
	if state in ["walks", "backs", "runs"]:
		sand.walks(self, 7.0, 23.0, Vector2i(2, 1))


func _physics_process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if hero == null or state_at < 0:
		return
	if hero.visible:
		sand.walks(hero, Drift.Snow.BOOT, 3.0, Vector2i(1, 1))
	if not dead and hero.sprite.position.y >= 0.0 and Game.now() > hero.toss_from + Hero.TOSS_MS:
		var hot := glass.burns(hero.global_position)
		if hot:
			harms(hero, "burn", hot.at)


func _round(k: float) -> Vector2:
	## As it runs round, at the beginning.
	return (SPOT + Vector2.from_angle(-2.7 + 5.4 * k) * Vector2(140, 50) * (1.0 - k * k)).clamp(Vector2(Stage.LEFT + 20, 60), Vector2(Stage.RIGHT - 20, 280))


func _striking() -> bool:
	return OWN.has(state) and not state in ["walks", "lifts", "again", "opens", "spreads", "backs", "scrabbles", "wheels", "aims", "burns", "spent", "dazed"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	var shown: Array = OWN[state][3]
	if state in ["walks", "backs", "scrabbles", "wheels", "runs"]:
		var row: Array = info["anims"][OWN[state][2]]
		var f := int(ms * QUICK) / int(row[2]) % int(row[1])
		return int(row[1]) - 1 - f if state == "backs" else f
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _dust(t: int, every: int) -> void:
	if t - puffed >= every:
		puffed = t
		Dunes.Once.puff(get_parent(), global_position - way.normalized() * Vector2(34, 20) + Vector2(randf_range(-9, 9), randf_range(-3, 3)), 1 + randi() % 2, -1)


# ---- Sting

func _aims_at(hero: Hero) -> void:
	## It leaps so that its sting comes down right on him, or as near to him as it gets.
	_looks(hero)
	var off := Dunes.toward(aim * PI / 4.0) * STING
	goal = global_position.move_toward(_stand(hero.global_position.clamp(POOL.position, POOL.end) - off, EDGE), LUNGE).round()
	at_ = goal + off
	marker.mark(at_, STUNG)
	marker.lean = GROUND.y


func _stings(hero: Hero) -> void:
	struck = true
	global_position = goal
	marker.land()
	Dunes.Once.melt(get_parent(), at_)
	glass.melts(at_)
	Game.shake(5, 300)
	if marker.holds(hero.global_position):
		harms(hero, "sting", at_)


# ---- Snip, Snap, and both

func _opens(hero: Hero) -> void:
	_looks(hero)
	_half(1)
	_enter("opens")


func _half(side: int) -> void:
	## What one pincer sweeps: its right (1), or its left.
	marker.fan(global_position, SNIPS, Dunes.toward(aim * PI / 4.0 + side * SIDE), HALF, GROUND.y)


func _shuts(hero: Hero, side: int) -> void:
	left_ -= 1
	marker.land()
	Game.shake(3, 180)
	Dunes.Gust.goes(get_parent(), global_position, false, aim * 2 + int(side < 0))
	Dunes.Words.say(get_parent(), ahead(46.0) + Vector2(0, -46), "SNIP!" if side > 0 else "SNAP!")
	if marker.holds(hero.global_position):
		harms(hero, "snip", global_position)


func _spreads(hero: Hero) -> void:
	_looks(hero)
	_both()
	_enter("spreads")


func _both() -> void:
	marker.fan(global_position, CLAPS, Dunes.toward(aim * PI / 4.0), BOTH, GROUND.y)


func _claps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(6, 340)
	Dunes.Gust.goes(get_parent(), global_position, true, aim)
	Dunes.Words.say(get_parent(), ahead(46.0) + Vector2(0, -50), "CLACK!")
	if marker.holds(hero.global_position):
		harms(hero, "clap", global_position)


# ---- Scuttle

func _backs(hero: Hero) -> void:
	## Its run-up: backwards, with its face to him, to where its way through him is long, and as it stands now there is no glass in it. (That is for him to see to.)
	goal = global_position
	var best := -INF
	for i in 25:
		var q := _stand(global_position + (Vector2.from_angle(i * PI / 12.0) * Vector2(84, 60) if i < 24 else Vector2.ZERO))
		way = (hero.global_position - q).normalized()
		var end := _until(q, q.distance_to(hero.global_position) + PAST)
		var clear := range(int(q.distance_to(end) / 10.0)).all(func(n): return glass.holds(q + way * n * 10.0) == null)
		var worth := minf(240.0, end.distance_to(q)) + (90.0 if clear else 0.0) - 0.25 * q.distance_to(global_position) \
			- 2.0 * maxf(0.0, 90.0 - q.distance_to(hero.global_position))
		if worth > best:
			best = worth
			goal = q
	way = (goal - global_position).normalized()
	_enter("backs")


func _about(hero: Hero) -> void:
	## There he is: about it turns, and at him again, from where it stands; if there is room for it, and no glass.
	_lane(hero)
	var clear := range(int(global_position.distance_to(goal) / 10.0)).all(func(n): return glass.holds(global_position + way * n * 10.0) == null)
	if clear and goal.distance_to(global_position) >= LEAST:
		dir = aim
		_enter("wheels")
	else:
		marker.visible = false
		_backs(hero)


func _scrabbles(hero: Hero) -> void:
	_lane(hero)
	if goal.distance_to(global_position) >= LEAST:
		_enter("scrabbles")
		return
	marker.visible = false                             # (he has gone where there is no room for it)
	attack = "dive"
	left_ = 1
	_enter("dives")


func _lane(hero: Hero) -> void:
	## Through him, and a bit further; but never into a wall, or a column.
	way = (hero.global_position - global_position).normalized()
	if not way:
		way = Vector2.DOWN
	_face(way)
	goal = _until(global_position, hero.global_position.distance_to(global_position) + PAST)
	marker.mark(global_position, LANE, goal - global_position + _claws())
	marker.lean = GROUND.y


func _until(p: Vector2, most: float) -> Vector2:
	## So far it comes from there, before a wall or a column.
	for i in int(most / 2.0):
		var q := p + way * 2.0
		if not TRACK.has_point(q) and (TRACK.has_point(p) or i > 20) or not _free(q, 26.0) and _free(p, 26.0):
			break
		p = q
	return p


func _runs(hero: Hero, t: int, dt: float) -> void:
	global_position = global_position.move_toward(goal, RUNS * dt)
	_dust(t, 90)
	_flies()
	_bumps(hero)
	if glass.holds(global_position):
		_slips()
	elif global_position.distance_to(goal) <= BRAKES:
		from = global_position
		for i in 3:
			Dunes.Once.puff(get_parent(), global_position + way * Vector2(40, 24) + Vector2((i - 1) * 14, (i % 2) * 5), 2)
		_enter("skids")


func _flies() -> void:
	## To both sides of it the sand flies up, along its whole lane.
	if thrown.distance_to(global_position) < 26.0:
		return
	thrown = global_position
	var across := (way / GROUND).normalized().orthogonal() * GROUND * 32.0
	for p: Vector2 in [global_position + across, global_position - across]:
		if Dunes.FLOOR.has_point(p) and glass.holds(p) == null:
			Dunes.Once.burst(get_parent(), p, false)


func _claws() -> Vector2:
	return way * Vector2(1, 0.7) * HOLDS


func _bumps(hero: Hero) -> void:
	## Its body, or what it holds out before it.
	var p := Geometry2D.get_closest_point_to_segment(hero.global_position, global_position, global_position + (Vector2.ZERO if state == "slips" else _claws()))
	if Dunes.far(hero.global_position, p) < LANE:
		harms(hero, "run", global_position)


func _slips() -> void:
	## No hold for eight feet: it goes on and on, and round and round, until something is in its way.
	glass.cracks(global_position)
	Game.shake(2, 200)
	spins = 1 if randf() < 0.5 else -1
	_on(SKIDS)
	_enter("slips")


func _on(far: float) -> void:
	goal = _until(global_position, far)
	post = goal.distance_to(global_position) < far - 4.0
	marker.mark(global_position, LANE, goal - global_position)
	marker.lean = GROUND.y
	marker.progress = 1.0


func _crashes() -> void:
	## Against a wall, or a column; or its feet catch in the sand again, and over it goes.
	marker.visible = false
	Game.shake(5 if post else 3, 340)
	if post:
		Dunes.Words.say(get_parent(), global_position + Vector2(0, -52), "BONK!")
	else:
		Dunes.Once.burst(get_parent(), global_position + way * Vector2(26, 16), false)
	for i in 5:
		Dunes.Once.puff(get_parent(), global_position + way * Vector2(24, 14) + Vector2.from_angle(TAU * i / 5.0) * GROUND * 20.0, 2 + i % 2)
	from = global_position
	goal = _stand(from + way * (-26.0 if post else 22.0))
	_enter("tumbles")
	_hurts("crash")


# ---- Sand Dive

func _erupts(hero: Hero, strikes: bool) -> void:
	## Up, and all that lies there with it.
	ridge.goes()
	left_ -= 1
	from = global_position
	goal = _stand(from)
	Dunes.Once.hole(get_parent(), from)
	Dunes.Once.burst(get_parent(), from)
	Dunes.Once.crown(get_parent(), from, 50.0, 8)
	glass.covers(from, BURIED)
	Game.shake(6, 360)
	if strikes:
		marker.land()
		if marker.holds(hero.global_position):
			harms(hero, "burst", from)
	else:
		marker.visible = false
	var to := hero.global_position - goal
	aim = dir8(to / GROUND) if to.length() > 12.0 else 2
	dir = aim
	_enter("erupts")


func _bonk(hero: Hero) -> void:
	## Glass. Its head is through, and that is all of it. Whoever stood on the pane goes up in the air, and nothing worse.
	ridge.goes()
	left_ = 0
	marker.visible = false
	var sheet := glass.holds(global_position)
	sheet.cracked = Game.now()
	if sheet.kind < 2:                                 # (through its middle; a lake is wide enough anywhere)
		global_position = (sheet.at + Vector2(0, 3)).round()
	pane = global_position
	Dunes.Shards.fly(get_parent(), pane, 9, 14.0, 10.0)
	Dunes.Words.say(get_parent(), pane + Vector2(0, -62), "BONK!")
	Game.shake(6, 380)
	aim = [0, 1, 2, 3, 4, 3, 2, 1][aim]                # (with its face to us)
	dir = aim
	if Dunes.far(hero.global_position, pane) < 44.0 and not hero.dead:
		var to := hero.global_position - pane
		if to.length() < 5.0:
			to = Vector2(1.0 if pane.x < 120.0 else -1.0, 0.4)
		hero.toss_from = Game.now()
		hero.toss_way = to.normalized() * 44.0 / (Hero.TOSS_MS / 1000.0)
		hero.safe_until = Game.now() + Hero.TOSS_MS + 200
	_enter("stuck")
	_hurts("bonk")


# ---- The Burning Glass

func _focus(hero: Hero) -> Vector2:
	## Where it begins to burn: between them, or, with him close by, out beyond him. So it has to be led under its own belly, round it.
	var off := hero.global_position - global_position
	if Dunes.far(hero.global_position, global_position) > 80.0:
		return hero.global_position - (off * 0.58).limit_length(100.0)
	var best := hero.global_position
	for turn: float in [0.0, 0.7, -0.7, 1.4, -1.4]:
		var p := (hero.global_position + Dunes.toward((off / GROUND).angle() + turn) * 62.0).clamp(Dunes.FLOOR.position, Dunes.FLOOR.end)
		if Dunes.far(p, hero.global_position) > Dunes.far(best, hero.global_position) + 8.0:
			best = p
	return best


func _spots(hero: Hero) -> Array[Vector2]:
	## One goes after him, one to where he will be, and one comes from the other side.
	var first := _focus(hero)
	var turn := ((first - hero.global_position) / GROUND).angle()
	var side := 1.0 if randf() < 0.5 else -1.0
	var all: Array[Vector2] = []
	for i: int in SPOTS[int(roused)]:
		var at := first if i == 0 else hero.global_position + Dunes.toward(turn + [0.0, 2.0, -2.0][i] * side) * 104.0
		all.append(at.clamp(LIT.position, LIT.end))
	return all


func _burns(hero: Hero, ms: int, dt: float) -> void:
	ray.tip = global_position + TIP[dir]
	for i in ray.spots.size():
		var at := ray.spots[i]
		var to := hero.global_position
		if i == 1:
			to += hero.velocity * 0.76
		elif i == 2 and Dunes.far(at, to) > 90.0:
			to += (to - ray.spots[0]) * 0.5
		at = at.move_toward(to.clamp(LIT.position, LIT.end), FOLLOWS[int(roused)] * dt)
		for j in i:                                    # (never two of them in one place)
			var off := (at - ray.spots[j]) / GROUND
			if off.length() < APART:                   # (it has to give way faster than it comes)
				at = at.move_toward(ray.spots[j] + (off if off else Vector2.RIGHT).normalized() * APART * GROUND, FOLLOWS[int(roused)] * 1.6 * dt)
		at = at.clamp(LIT.position, LIT.end)
		ray.spots[i] = at
		if ray.laid[i] == Vector2.INF or Dunes.far(at, ray.laid[i]) >= BEAD:
			ray.laid[i] = at
			glass.lies(at, 2)
		if Dunes.far(hero.global_position, at) < BURNT:
			harms(hero, "ray", at)
	if ms > 930 and ray.spots.any(func(p): return ((p - global_position) / Vector2(54, 26)).length() < 1.0):         # under its own belly
		ray.goes()
		Dunes.Once.puff(get_parent(), global_position + Vector2(0, 8), 3)
		_enter("spent")
		_hurts("ray")


# ---- The Hourglass

func _digs_in(hero: Hero) -> void:
	ridge.goes()
	global_position = MIDDLE
	_looks(hero)
	dir = aim
	pit = Dunes.Pit.new()
	pit.position = MIDDLE
	get_parent().add_child(pit)
	Dunes.Once.burst(get_parent(), MIDDLE, false)
	Game.shake(3, 500)
	flung = 0
	marker.mark(MIDDLE, SNAPS)
	marker.lean = GROUND.y
	marker.progress = 1.0
	_enter("draws")


func _flings(hero: Hero) -> void:
	## Its tail is out of the sand still, and full of molten glass: at him, and at where he runs to, in turn.
	var g := Dunes.Gob.new()
	g.it = self
	g.goal = (hero.global_position + (hero.velocity * 0.59 if flung % 2 else Vector2.ZERO)).clamp(Vector2(Stage.LEFT + 18, 48), Vector2(Stage.RIGHT - 18, 283)).round()
	g.from = global_position + Vector2(TIP[dir].x * 0.6, 0)
	g.high = -TIP[dir].y * 0.7
	flung += 1
	get_parent().add_child(g)


func _draws(hero: Hero, dt: float) -> void:
	_looks(hero)
	glass.floats(pit, dt)
	if hero.dead or hero.frozen() or Game.now() < hero.toss_from + Hero.TOSS_MS:
		return
	if Dunes.far(hero.global_position, global_position) < SNAPS and Game.now() >= hero.safe_until:
		Dunes.Words.say(get_parent(), global_position + Vector2(0, -54), "SNAP!")
		harms(hero, "snap", global_position)
	else:                                              # (on a raft he goes with that)
		var raft := glass.holds(hero.global_position, 2.0)
		hero.move_and_collide((pit.draws(raft.at, Dunes.Glass.FLOATS) if raft else pit.draws(hero.global_position, DRAWS)) * dt)


func _turns_it() -> void:
	## It has all run down. So the glass is turned.
	pit.ends()
	marker.visible = false
	from = MIDDLE
	goal = MIDDLE
	Dunes.Once.hole(get_parent(), MIDDLE)
	Dunes.Once.burst(get_parent(), MIDDLE)
	Dunes.Once.crown(get_parent(), MIDDLE, 50.0, 8)
	Game.shake(5, 460)
	for i in 2:
		var w := Dunes.Wave.new()
		w.it = self
		w.second = i > 0
		w.born += AFTER * i
		w.position = MIDDLE
		get_parent().add_child(w)
	_enter("turns")


# ---- its end

func on_death() -> void:
	flips = state in ["tumbles", "dazed", "rights"]    # (off its back first)
	if state in SUNK or state in ["dives", "erupts", "frees", "turns"]:
		Dunes.Once.burst(get_parent(), global_position, false)
	ray.goes()
	ridge.goes()
	get_tree().call_group("dunes", "goes")
	if is_instance_valid(pit):
		pit.ends()
	for s in stars:
		s.visible = false
	sprite.visible = true
	shadow.visible = true
	super()


func _frame(loop: bool) -> void:
	if dead and flips and anim == "death" and _drawing(false) < 3:
		_show("right", _drawing(false))
	else:
		super(loop)


func _free_it(hero: Hero) -> void:
	## A small one, and a stone: beside Lio, not behind him, and not in a wall.
	super(hero)
	var spot := Vector2(clampf(0.0, Stage.LEFT + 38.0 - global_position.x, Stage.RIGHT - 60.0 - global_position.x), 0)
	var to := hero.global_position - global_position if hero else Vector2(0, 99)
	if to.y > 0.0 and to.y < 34.0 and absf(to.x - spot.x - 11.0) < 52.0:
		spot.y = maxf(-minf(34.0 - to.y, 22.0), 66.0 - global_position.y)
	freed.position = spot.round()
	shadow.position = freed.position + Vector2(34, -1)
	shadow.texture = blob(35, 7)
