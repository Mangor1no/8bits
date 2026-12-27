class_name AvalancheTroll
extends Boss
## The Avalanche Troll (docs/script/arc-4-seventy-stones.md, chapter 10): "A mountain of snow stands up. It has arms. It is angry." He naps by the pass every
## winter, and the shadow has woken him too early. All he does goes as an avalanche goes: it starts small, and grows as it rolls. So he is safest to be near,
## and whoever runs away from him has it all come down on them at its biggest. What it is made of is in drift.gd. The numbers are the preview page's, too
## (page/js/boss-data.js, combat-troll.js):
## Snow Shovel: he digs five snowballs out of the floor at him. They take along all the snow in their way. As long as one is smaller than Lio, a blow sends it
## back, and it still grows: then it bowls him over. If it is bigger, it rolls Lio up, until he cuts himself out, or a wall does it.
## Thump: both fists, and the snow jumps in a ring: too low to matter round his fists, over Lio's head at the walls. Behind a heap or a column nothing comes.
## Tumble: he curls up, and comes himself, and every time he has crossed the floor he is bigger. Into a column, and it is over.
## At each wall small ones fall off him, and roll away.
## Snow Angel: up he goes, down he comes flat on his belly, small ones roll out from under him all round, and up and down go his arms and legs. Over his head
## and between his feet one is safe from those.
## The Slide: all winter's snow has gathered over the back wall. He pounds on the floor until it breaks off, in two waves or three. And then he is tired:
## Forty Winks.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that
## time (none: it loops, or has a way of its own).
const OWN := {
	"sleeps": [2300, 2300, "idle", []],
	"peeps": [900, 900, "idle", []],
	"stirs": [560, 560, "idle", []],
	"roars": [1660, 1494, "roar", [0, 1, 2, 3, 4, 3, 4, 3, 4, 5]],
	"walks": [1000, 800, "walk", []],
	"scoops": [800, 640, "shovel_windup", [0, 1, 2, 3]],
	"shovels": [498, 498, "shovel", [0, 1, 2, 3, 4, 5]],
	"backhands": [498, 498, "backhand", [0, 1, 2, 3, 4, 5]],
	"lifts": [760, 620, "pound_windup", [0, 1, 2, 3]],
	"again": [500, 420, "pound_windup", [1, 2, 3, 3]],
	"thumps": [498, 498, "pound", [0, 1, 2, 3, 4, 5]],
	"curls": [249, 249, "curl", [0, 1, 2]],
	"locks": [620, 500, "idle", []],
	"tumbles": [0, 0, "idle", []],
	"reels": [332, 332, "death", [0, 1, 2, 3]],
	"dazed": [0, 0, "daze", []],                       # (as long as `dizzy` says)
	"crouches": [415, 332, "leap", [0, 0, 1, 1, 1]],
	"leaps": [332, 332, "leap", [2, 3, 3, 3]],
	"looms": [900, 760, "idle", []],
	"falls": [720, 620, "idle", []],
	"sweeps": [747, 747, "idle", []],
	"lies": [1100, 900, "idle", []],
	"calls": [760, 620, "pound_windup", [0, 1, 2, 3]],
	"brings": [498, 498, "pound", [0, 1, 2, 3, 4, 5]],
	"slides": [3350, 4250, "roar", [0, 1, 2, 3, 4, 3, 4, 3, 4, 3, 4, 5]],
	"naps": [3000, 2600, "nap", []],
	"wakes": [332, 332, "wake", [0, 1, 2, 3]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"scoop": 0.9, "ball": 0.5, "caught": 0.4, "wall": 0.9, "thump": 1.1, "wave": 0.8, "roll": 1.2, "flop": 1.3, "sweep": 0.8, "slide": 1.2}
const UNDER := ["sleeps", "peeps", "stirs", "leaps", "looms", "falls"]           # nobody can strike him then
const GROUND := Vector2(1, 0.4)                        # he is drawn on ground as flat as this
const ROOM := Rect2(Stage.LEFT + 46, 92, Stage.BROAD - 92, 184)     # where he can stand,
const FLAT_ := Rect2(Stage.LEFT + 76, 100, Stage.BROAD - 152, 160)   # where he can lie on his belly
const SPOT := Vector2(120, 134)
const APART := 112.0                                   # px from the middle of one tongue of the avalanche to the next
const TURNS := ["shovel", "thump", "tumble", "shovel", "angel", "slide"]          # what he does, in turn,
const HANGS := [0, 1, 2, 2, 3, 3]                      # and how much snow hangs over the wall by then
const WALKS := 30.0                                    # px a second: his knuckles are drawn to hold the ground at this
const NEAR := 62.0                                     # px: he comes as near as this first
const SCOOP := 84.0                                    # px: so far his hand sweeps round before him, and the snow that it throws up,
const WIDE := 1.05                                     # and so far to either side (radians)
const FAN := [-0.77, -0.385, 0.0, 0.385, 0.77]         # his five snowballs, round the way to Lio,
const BACK := [-0.58, -0.19, 0.19, 0.58]               # and those from the back of his hand
const THROWS := [78.0, 89.0]                           # px a second
const FISTS := 37.0                                    # px ahead: there they come down
const THUMP := 44.0
const THUMPS := [2, 3]                                 # so often
const ROLLS := 217.0                                   # px a second
const BALLS := [27.0, 37.0, 48.0]                      # px from his middle, rolled up, each time a bit more
const LEGS := [4, 6]                                   # so often he comes over the floor
const SHEDS := [2, 3]                                  # so many small ones fall off him at each wall,
const ROUND := [7, 9]                                  # and roll away from under his belly
const DIZZY := [1700, 2300]                            # ms it goes round after that; and after a column, or his own snowball
const LOCKS := 380                                     # ms: his later legs start after this
const LOOMS := 92.0                                    # px a second: his shadow follows Lio
const FLOPS := [2, 3]
const FLOPR := 84.0                                    # px from his middle: all of him, and the snow that he throws up
const QUAKE := 1080                                    # ms from his fists to the first snow
const WAVES := [2, 3]                                  # so many,
const EACH := 900                                      # and ms from one to the next
const BOWLED := 0.03                                   # of his HP: what his own snowball does to him,
const BUMPED := 0.015                                  # and one that is still small
const MOST := 13                                       # snowballs at once

var roused := false                                    # the second half of the fight
var turn_i := 0
var walked := false
var left_ := 0                                         # legs, thumps or flops still to come
var leg := 0
var way := Vector2.RIGHT                               # he rolls this way,
var goal := Vector2.ZERO                               # as far as this,
var post := Rect2()                                    # and this column stands there
var turn := 0.0
var dizzy := 0
var at_ := Vector2.ZERO                                # his shadow
var waves := 0                                         # so many of the avalanche's have begun
var back_ := 2                                         # that way he strikes with the back of his hand
var snow := Drift.Snow.new()
var flakes := Drift.Flakes.new()
var cornice := Drift.Cornice.new()
var sleeper := Drift.Sleeper.new()
var shade: Drift.Shade
var caps: Array[Drift.Cap] = []
var rolled := Drift.picture("ball", Vector2i(128, 128), Vector2i(64, 110))
var angel := Drift.picture("angel", Vector2i(160, 120), Vector2i(80, 64))
var stars: Array[Drift.Stars] = [Drift.Stars.new(), Drift.Stars.new()]


func _ready() -> void:
	super()
	high = 34.0
	rest_ms = 380
	for k in ["ball", "snowball", "heap", "burst", "puff", "angel", "sleeper", "cornice", "snow", "far", "caps", "clod", "word"]:
		pages.append(Game.tex(Drift.SHEET % k))
	position = SPOT
	flakes.many = 46
	angel.z_index = -1                                 # he lies under all that stands there
	ghost.material.set_shader_parameter("light", Color("ffa030"))         # (on all that snow Lio's edge is seen in a deeper gold)
	for p in [rolled, angel]:
		p.material = sprite.material
		p.visible = false
		add_child(p)
	add_child(sleeper)
	for i in 2:
		stars[i].near = i == 1
		stars[i].visible = false
		add_child(stars[i])
	move_child(stars[0], sprite.get_index())
	for n in [snow, flakes, cornice]:
		get_parent().add_child.call_deferred(n)
	remove_from_group("foe")
	state = "sleeps"
	state_at = -1
	sprite.visible = false
	box = Drift.NOBODY


func _begins() -> void:
	## The screen has opened. It snows; and there is a heap of it that wears a nightcap.
	snow.falls()
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		caps.append(Drift.Cap.lies(get_parent(), Vector2(c.get_center().x, c.end.y), i))
	_enter("sleeps")


# ---- where things are

func here() -> bool:
	## He stands, sits, or lies there (or rolls).
	return not state in UNDER and not dead


func ahead(px: float, face := dir) -> Vector2:
	return global_position + Vector2.from_angle(face * PI / 4.0) * GROUND * px


func size() -> float:
	return BALLS[mini(leg, 2)]


func nearest(at: Vector2) -> Vector2:
	## A sword meets him anywhere on what he stands on, or lies on.
	var half := Vector2(26, 12)
	if state == "sweeps" or state == "lies":
		half = Vector2(38, 30)
	elif state == "locks" or state == "tumbles":
		half = Vector2(size(), size() * 0.5)
	var to := (at - global_position) / half
	return at if to.length() <= 1.0 else global_position + to.normalized() * half


func _free(p: Vector2, wide := 30.0) -> bool:
	return Drift.columns(get_parent()).all(func(c): return ((p - c.get_center()) / Vector2(wide, wide * 0.55)).length() >= 1.0)


func _stand(p: Vector2) -> Vector2:
	## There, or as near to it as he has room to stand.
	p = p.clamp(ROOM.position, ROOM.end)
	if _free(p):
		return p.round()
	var best := SPOT
	for c in Drift.columns(get_parent()):
		for i in 16:
			var q := c.get_center() + Vector2.from_angle(i * PI / 8.0) * Vector2(32, 18)
			if ROOM.has_point(q) and _free(q) and q.distance_to(p) < best.distance_to(p):
				best = q
	return best.round()


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"ball": 8, "caught": 0, "wave": 18, "sweep": 20}.get(move, 26)
	if move in ["wall", "roll", "flop", "slide"]:
		blow["toss_px"] = {"slide": 62.0, "roll": 46.0}.get(move, 30.0)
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
	Drift.Clods.fly(get_parent(), global_position, 3, 18.0, 40.0, 10.0)


func bowled(ball: Drift.Ball) -> void:
	## His own snowball comes back.
	var big := ball.r >= Drift.SMALL
	take_hit(roundi(max_hp * (BOWLED if big else BUMPED)), ball.global_position, {"flash_frames": 3 if big else 1, "hitstop_ms": 90 if big else 30, "shake_px": 4 if big else 1, "shake_ms": 240})
	if big and not dead and state in ["rest", "walks", "scoops", "shovels", "backhands", "lifts", "again", "thumps", "crouches"]:
		aim = dir8(ball.global_position - global_position)
		dir = aim
		_enter("reels")


func shakes_off(c: Rect2) -> void:
	## Something big has struck that column.
	for one in caps:
		if absf(one.position.x - c.get_center().x) < 4.0:
			one.falls()


func heaps(at: Vector2, size_: int) -> void:
	## One more, where there is room for it; the oldest falls apart then.
	at = at.clamp(Vector2(Stage.LEFT + 24, 58), Vector2(Stage.RIGHT - 24, 286))
	if not _free(at, 22.0) or here() and ((at - global_position) / Vector2(1, 0.6)).length() < 46.0:
		return
	var all := get_tree().get_nodes_in_group("heaps")
	if all.any(func(h): return h.global_position.distance_to(at) < 28.0):
		return
	if all.size() >= 6:
		all[0].breaks()
	var h := Drift.Heap.new()
	h.size = size_
	h.position = at.round()
	get_parent().add_child(h)


func spreads(at: Vector2, from: float, n: int, flat: float, turn_: float, all := TAU) -> void:
	## Small ones, all round or half round: they roll away from there, and grow.
	if get_tree().get_nodes_in_group("balls").size() >= MOST:
		return
	for i in n:
		var to := Vector2.from_angle(turn_ + (i * TAU / n if all == TAU else all * (float(i) / (n - 1) - 0.5)))
		var p := at + to * Vector2(from, from * flat)
		if Rect2(Stage.LEFT + 14, 50, Stage.BROAD - 28, 238).has_point(p) and _free(p, 20.0):
			_ball(p, to)


func _ball(p: Vector2, to: Vector2) -> void:
	var b := Drift.Ball.new()
	b.it = self
	b.way = to
	b.goes_ = THROWS[int(roused)]
	b.position = p
	get_parent().add_child(b)


# ---- how he goes on

func _long(name: String) -> int:
	if name == "locks" and leg > 0:
		return LOCKS
	if name == "dazed":
		return dizzy
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])
	_shows()


func _shows() -> void:
	sleeper.visible = state in ["sleeps", "peeps", "stirs"]
	rolled.visible = state in ["locks", "tumbles"]
	angel.visible = state in ["sweeps", "lies"]
	sprite.visible = not (sleeper.visible or rolled.visible or angel.visible or state in ["looms", "falls"])
	sprite.position.y = 0.0
	shadow.visible = not (sleeper.visible or angel.visible or state in ["looms", "falls"])
	for s in stars:
		s.visible = state == "dazed"
	box = Drift.NOBODY if not here() or rolled.visible else Vector2(52, 34) if angel.visible else Vector2(39, 8)
	if here() and not is_in_group("foe"):
		add_to_group("foe")
	elif not here():
		remove_from_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	super(ms)
	if rolled:
		_shows()


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the nightcap slips: now he is properly awake
		roused = true
		rest_ms = 260
		turn_i = TURNS.find("slide")
		walked = false
		flakes.many = 110
		flakes.wind = -34.0
		snow.hard = true
		_roars()
		return
	if not walked and global_position.distance_to(hero.global_position) > NEAR:
		walked = true
		_enter("walks")
		return
	walked = false
	_begin_turn(hero)


func _begin_turn(hero: Hero) -> void:
	var i := turn_i % TURNS.size()
	turn_i += 1
	attack = TURNS[i]
	cornice.grows(HANGS[i])
	_looks(hero)
	match attack:
		"shovel":
			_enter("scoops")
			marker.fan(global_position, SCOOP, hero.global_position - global_position, WIDE)
		"thump":
			left_ = THUMPS[int(roused)]
			_enter("lifts")
			marker.mark(ahead(FISTS, aim), THUMP)
		"tumble":
			left_ = LEGS[int(roused)]
			leg = 0
			_enter("curls")
		"angel":
			left_ = FLOPS[int(roused)]
			_enter("crouches")
		"slide":
			_enter("calls")
			marker.mark(ahead(FISTS, aim), THUMP)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	var dt := get_physics_process_delta_time()
	velocity = Vector2.ZERO
	match state:
		"sleeps":
			if snow.stage() >= 3 and cornice.frame == 0 and not cornice.visible:
				cornice.grows(0)
				for c in caps:
					c.visible = true
			while left_ < 3 and ms >= 350 + left_ * 420:
				Drift.Words.say(get_parent(), global_position + Vector2(20 + left_ * 9, -42 - left_ * 7), "Z", 0.0, 0.0, true)
				left_ += 1
			if over:
				sleeper.opened = t
				_enter("peeps")
		"peeps":
			if over:
				sleeper.shaken = t
				Game.shake(2, 560)
				_enter("stirs")
		"stirs":
			if over:
				Drift.Once.burst(get_parent(), global_position + Vector2(0, 1), true)
				Drift.Clods.fly(get_parent(), global_position, 20, 34.0, 44.0)
				_looks(hero)
				dir = aim
				_roars()
		"roars":
			if over:
				_rest(300)
		"walks":
			var to := hero.global_position - global_position
			_face(to)
			velocity = _way(to) * WALKS
			if (over or to.length() < NEAR - 8.0) and _stood():
				_begin_turn(hero)
		"scoops":
			if k < 0.3:
				_looks(hero)
				marker.fan(global_position, SCOOP, Vector2.from_angle(aim * PI / 4.0), WIDE)
			marker.progress = k
			if over:
				_enter("shovels")
		"shovels", "backhands":
			var backs := state == "backhands"
			if not struck and ms >= STEP_MS * (2 if backs else 1):
				_throws(hero)
			if not backs and roused and struck and ms >= 2 * STEP_MS and marker.landed_at >= 0:          # (the back of his hand is red as soon as the
				back_ = dir8(hero.global_position - global_position)               # first stroke has landed: it is that one's way back)
				marker.fan(global_position, SCOOP, Vector2.from_angle(back_ * PI / 4.0), WIDE)
			if marker.landed_at < 0:
				marker.progress = clampf(float((_long("shovels") if backs else 0) + ms - 2 * STEP_MS) / _long("shovels"), 0.0, 1.0)
			if over:
				if not backs and roused:
					aim = back_
					_enter("backhands")
				else:
					_rest(rest_ms)
		"lifts", "again", "calls":
			marker.progress = k
			if over:
				_enter("brings" if state == "calls" else "thumps")
		"thumps", "brings":
			if not struck and ms >= STEP_MS:
				_thumps(hero)
			if over:
				if state == "brings":
					_slides(hero)
				elif left_ > 0:
					_looks(hero)
					marker.mark(ahead(FISTS, aim), THUMP)
					_enter("again")
				else:
					_rest(rest_ms)
		"curls":
			_looks(hero)
			if over:
				_puffs(5, 22.0)
				_aims(hero)
		"locks":
			rolled.position.x = float(t / 50 % 2) if k > 0.5 else 0.0
			marker.progress = k
			_rolls()
			if over:
				marker.visible = false
				rolled.position.x = 0.0
				_enter("tumbles")
		"tumbles":
			_tumbles(hero, dt)
		"reels":
			if over:
				_dazes(DIZZY[1])
		"dazed":
			if over:
				_enter("wakes")
		"crouches":
			if over:
				Drift.Once.burst(get_parent(), global_position + Vector2(0, 1))
				Game.shake(2, 160)
				_enter("leaps")
		"leaps":
			sprite.position.y = -roundf(300.0 * k * k)
			shadow.scale = Vector2.ONE * (1.0 - 0.7 * k)
			if over:
				shadow.scale = Vector2.ONE
				_looms(hero)
		"looms":
			at_ = at_.move_toward((hero.global_position + hero.velocity * 0.2).clamp(FLAT_.position, FLAT_.end), LOOMS * dt)
			shade.position = at_.round()
			if over:
				shade.locks()
				marker.mark(shade.position, FLOPR)
				_enter("falls")
		"falls":
			marker.progress = k
			if over:
				_flops(hero)
		"sweeps":
			var i := 0 if ms < STEP_MS else 1 + (ms - STEP_MS) * 10 / (_long("sweeps") - STEP_MS) % 5
			angel.frame = i
			if i > 0 and Drift.under(i, hero.global_position - global_position):
				harms(hero, "sweep", global_position)
			if over:
				_enter("lies")
		"lies":
			angel.frame = 6 + ms / 250 % 2
			if over or left_ > 0 and ms >= 420:
				_gets_up(hero)
		"slides":
			if waves < int(WAVES[int(roused)]) and ms >= EACH * waves:
				waves += 1
				_wave(hero, waves == 2)
			if over:
				_enter("naps")
		"naps":
			if over:
				_enter("wakes")
		"wakes":
			if over:
				_rest(300)
	if here() and not rolled.visible and not angel.visible:
		global_position = global_position.clamp(ROOM.position, ROOM.end)
		if state == "walks":
			snow.walks(self, 11.0, 24.0, Vector2i(5, 2))
	snow.walks(hero, Drift.Snow.BOOT, 3.0, Vector2i(1, 1))


func _physics_process(dt: float) -> void:
	super(dt)
	if not OWN.has(state) and snow.began >= 0:         # (he rests: Lio walks on)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.visible:
			snow.walks(hero, Drift.Snow.BOOT, 3.0, Vector2i(1, 1))


func _looks(hero: Hero) -> void:
	_face(hero.global_position - global_position)


func _striking() -> bool:
	return state in ["shovels", "backhands", "thumps", "brings", "tumbles", "leaps", "looms", "falls", "sweeps", "slides"] \
		or get_tree().get_nodes_in_group("balls").any(func(b): return b.held)


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	if state == "slides":                              # he roars all the while
		return mini(1, ms / 166) if ms < 332 else 5 if ms > _long(state) - 166 else 3 + ms / 166 % 2
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _roars() -> void:
	_enter("roars")
	Game.shake(3, 900)
	Drift.Words.say(get_parent(), global_position + Vector2(0, -66), "GRRRUMBLE!")


func _puffs(n: int, wide: float) -> void:
	for i in n:
		Drift.Once.puff(get_parent(), global_position + Vector2.from_angle(TAU * i / n) * GROUND * wide, 2 + i % 2)


# ---- Snow Shovel

func _throws(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(2, 140)
	if marker.holds(hero.global_position):
		harms(hero, "scoop", global_position)
	var from := global_position + (hero.global_position - global_position).normalized() * Vector2(30, 18)
	var to := (hero.global_position + hero.velocity * 0.25 - from).angle()
	snow.turns(ahead(34.0), 13.0, Drift.Snow.BARE)     # where he has dug, and all that snow comes with it
	for i in 5:
		var flies := marker.ahead.rotated((i - 2) * 0.436)
		Drift.Once.burst(get_parent(), global_position + flies * Vector2(64, 64 * Marker.FLAT_RING) + Vector2(0, 4))
	for off: float in FAN if state == "shovels" else BACK:
		var goes := Vector2.from_angle(to + off)
		_ball((from + goes * 4.0).clamp(Vector2(Stage.LEFT + 12, 48), Vector2(Stage.RIGHT - 12, 290)), goes)


# ---- Thump

func _thumps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(5, 260)
	var at := ahead(FISTS)
	Drift.Once.burst(get_parent(), at)
	_crown(at, THUMP - 14.0, 6)
	snow.turns(at, 34.0, Drift.Snow.TRODDEN)
	if marker.holds(hero.global_position):
		harms(hero, "thump", at)
	if state == "brings":
		return
	left_ -= 1
	var r := Drift.Ring.new()
	r.it = self
	r.position = at.round()
	get_parent().add_child(r)


func _crown(at: Vector2, r: float, n: int) -> void:
	## Snow thrown up in a ring, so that it comes down wherever it was red.
	for i in n:
		Drift.Once.burst(get_parent(), at + Vector2.from_angle(TAU * i / n + 0.52) * Vector2(r, r * Marker.FLAT_RING) + Vector2(0, 2))


# ---- Tumble

func _aims(hero: Hero) -> void:
	## Right at him, and as far as the floor goes; if a column stands in the way, that is as far as he gets.
	way = (hero.global_position - global_position).normalized()
	if not way:
		way = Vector2.DOWN
	var r := size()
	var room := Rect2(Stage.LEFT + r - 2.0, 46.0 + r * 0.4, Stage.BROAD - 2.0 * (r - 2.0), 296.0 - 46.0 - r * 0.4)
	goal = global_position.clamp(room.position, room.end)
	post = Rect2()
	for i in 380:
		var p := goal + way * 2.0
		if not room.has_point(p):
			if i < 8:                                  # (he lies right at that wall: along it, then)
				p = (goal + Vector2(signf(120.0 - goal.x) * 2.0 * absf(way.y), signf(170.0 - goal.y) * 2.0 * absf(way.x))).clamp(room.position, room.end)
				way = (p - goal).normalized() if p != goal else -way
				continue
			break
		goal = p
		for c in Drift.columns(get_parent()):
			if c.grow_individual(r * 0.75, r * 0.4, r * 0.75, r * 0.4).has_point(p) and i > 4:
				post = c
		if post.size:
			break
	aim = dir8(way)
	dir = aim
	_enter("locks")
	marker.mark(global_position, r * 0.8, goal - global_position)
	marker.lean = 0.62
	_rolls()


func _rolls() -> void:
	rolled.frame = (mini(leg, 2) * 8 + dir8(way)) * rolled.hframes + posmod(int(turn / (TAU / 8.0)), 8)
	var wide := int(size() * 2.0)
	if shadow.texture.get_width() != wide - 1:
		shadow.texture = Actor.blob(wide - 1, int(size() * 0.9))


func _tumbles(hero: Hero, dt: float) -> void:
	var r := size()
	var before := global_position
	global_position = before.move_toward(goal, ROLLS * dt)
	turn += before.distance_to(global_position) / r
	for i in 3:
		snow.turns(before.lerp(global_position, i / 2.0), r * 0.58, Drift.Snow.BARE)
	_rolls()
	if randi() % 5 == 0:
		Drift.Once.puff(get_parent(), global_position - way * r * 0.8, 2 + mini(leg, 1), -1)
	for h: Drift.Heap in get_tree().get_nodes_in_group("heaps"):
		if h.holds(global_position, r * 0.7):
			h.breaks()
	if ((hero.global_position - global_position) / Vector2(1, 0.6)).length() < r * 0.78 + 5.0:
		harms(hero, "roll", global_position)
	if global_position.distance_to(goal) > 1.0:
		return
	Game.shake(4 if post.size else 3, 260)
	left_ -= 1
	if post.size:                                      # BONK
		shakes_off(post)
		_out_of_it()
	elif left_ <= 0:
		_out_of_it()
	else:
		leg += 1
		_puffs(6, r)
		spreads(global_position, r + 14.0, SHEDS[int(roused)], 0.7, (Vector2(120, 170) - global_position).angle(), 1.92)
		_aims(hero)


func _out_of_it() -> void:
	## Out of all that snow; and it all goes round.
	var at := global_position
	Drift.Once.burst(get_parent(), at + Vector2(0, 1), true)
	Drift.Clods.fly(get_parent(), at, 18, 30.0, 40.0)
	global_position = _stand(at)
	shadow.texture = Actor.blob(maxi(15, int(info.get("shadowW", 14)) * 2 + 1), 7)
	turn = 0.0
	_dazes(DIZZY[int(post.size != Vector2.ZERO)])
	for i in 3:
		var a := randf() * TAU
		heaps(at + Vector2.from_angle(a + i * TAU / 3.0) * Vector2(58, 40), [3, 2, 1][i])


func _dazes(ms: int) -> void:
	## He sits down with his face to us: how it all goes round in his eyes is to be seen.
	dizzy = ms
	aim = [0, 1, 2, 3, 4, 3, 2, 1][dir]
	dir = aim
	_enter("dazed")


# ---- Snow Angel

func _looms(hero: Hero) -> void:
	at_ = global_position.clamp(FLAT_.position, FLAT_.end).lerp(hero.global_position.clamp(FLAT_.position, FLAT_.end), 0.5)
	shade = Drift.Shade.new()
	shade.grows = _long("looms")
	shade.position = at_.round()
	get_parent().add_child(shade)
	_enter("looms")


func _flops(hero: Hero) -> void:
	left_ -= 1
	global_position = shade.position
	dir = 2
	aim = 2
	angel.frame = 0
	shade.rests()
	_enter("sweeps")
	Game.shake(6, 360)
	marker.land()
	_crown(global_position, FLOPR - 14.0, 12)
	snow.turns(global_position + Vector2(0, -4), 52.0, Drift.Snow.TRODDEN)
	for i in 7:
		Drift.Once.puff(get_parent(), global_position + Vector2(-72 + i * 24, 26 - 6 * absi(i - 3)), 3)
	Drift.Clods.fly(get_parent(), global_position, 16, 74.0, 6.0)
	for h: Drift.Heap in get_tree().get_nodes_in_group("heaps"):
		if marker.holds(h.global_position):
			h.breaks()
	spreads(global_position + Vector2(0, -4), 44.0, ROUND[int(roused)], Marker.FLAT_RING, randf() * TAU)
	if marker.holds(hero.global_position):
		harms(hero, "flop", global_position + Vector2(0, 10) if hero.global_position.y < global_position.y else global_position - Vector2(0, 10))


func _gets_up(hero: Hero) -> void:
	for old in get_tree().get_nodes_in_group("prints"):
		if old.global_position.distance_to(global_position) < 90.0:
			old.queue_free()
	if is_instance_valid(shade):
		shade.prints()
	shade = null
	if left_ > 0:
		_looks(hero)
		dir = aim
		_enter("crouches")
	else:
		_enter("wakes")


# ---- The Slide

func _slides(hero: Hero) -> void:
	_enter("slides")
	waves = 1
	cornice.grows(3)
	cornice.cracks()
	Game.shake(2, QUAKE)
	Drift.Words.say(get_parent(), global_position + Vector2(0, -66), "RRRUMBLE!")
	_wave(hero, false)


func _wave(hero: Hero, gaps: bool) -> void:
	## Five tongues or six, one of them at him. The second wave runs where the first did not.
	var ends: Array = []
	if gaps:
		var was_: Array = get_tree().get_nodes_in_group("slides").map(func(s): return s.x1)
		for x in range(Stage.LEFT + 30, Stage.RIGHT - 29, 5):
			if was_.all(func(w): return absf(w - x) > 54.0) and ends.all(func(e): return absf(e - x) > 90.0):
				ends.append(float(x))
	else:
		var x := clampf(hero.global_position.x, Stage.LEFT + 44.0, Stage.RIGHT - 44.0)
		for i in range(-6, 7):
			ends.append(x + i * APART)
	for x: float in ends:
		if x < Stage.LEFT + 30.0 or x > Stage.RIGHT - 30.0:
			continue
		var s := Drift.Slide.new()
		s.it = self
		s.x1 = x
		s.x0 = clampf(x + randf_range(-30.0, 30.0), Stage.LEFT + 20.0, Stage.RIGHT - 20.0)
		s.warns = QUAKE
		get_parent().add_child(s)
	if waves == 1:
		get_tree().create_timer(QUAKE / 1000.0).timeout.connect(func() -> void:
			if is_instance_valid(cornice):
				cornice.breaks_off()
				Game.shake(4, 900))


# ---- the end

func on_death() -> void:
	super()
	for b: Drift.Ball in get_tree().get_nodes_in_group("balls"):
		b.lets_go()
	if state in UNDER:
		global_position = _stand(at_ if state != "leaps" else global_position)
	global_position = _stand(global_position)
	if state in ["sweeps", "lies"] and is_instance_valid(shade):
		shade.prints()
	for n in get_tree().get_nodes_in_group("drift"):
		n.goes()
	for p in [rolled, angel, sleeper, stars[0], stars[1]]:
		p.visible = false
	sprite.visible = true
	sprite.position.y = 0.0
	shadow.visible = true
	shadow.scale = Vector2.ONE
	shadow.texture = Actor.blob(maxi(15, int(info.get("shadowW", 14)) * 2 + 1), 7)
	cornice.breaks_off()
	Drift.Clods.fly(get_parent(), global_position, 14, 26.0, 50.0)


func _end(hero: Hero) -> void:
	## The mountain sits down; he shakes it off, yawns, and sleeps across the path like a giant pillow. It snows softly.
	flakes.many = 30
	flakes.wind = -4.0
	snow.hard = false
	if anim == "death" and anim_time() < CRASH * STEP_MS and anim_time() > 0:            # (he reels to where he has room to lie)
		global_position.x = move_toward(global_position.x, clampf(global_position.x, Stage.LEFT + 84.0, Stage.RIGHT - 82.0), 2.0)
	super(hero)
