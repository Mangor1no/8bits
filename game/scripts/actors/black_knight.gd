class_name BlackKnight
extends Boss
## The Black Knight (docs/script/arc-4-seventy-stones.md, chapter 12; docs/characters/villains-and-bosses.md, 2). "Turn back, child of Wickhaven." - "Who are you?" -
## "No one." He was a Keeper, and a teacher, and what is left of him still is one: his duel is a lesson. He draws the fencing master's circle in the snow, and in it
## what he will strike, as it is in the journal, and with it the one place to stand: two footprints, the left one ahead. They lie well inside of what is red. Whoever
## stands in them as the stroke falls has turned it, and it comes back to him in gold. "Good." All of a lesson turned leaves him open; what was missed he shows
## once more: "Again." What it is made of is in lesson.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-knight.js):
## Chain of Dawn: there, back, and down, and for each of the three another place; with each stroke a wave of black fire goes out to the circle. Flare Slash: two
## cuts leave his blade, one after the other, and run along the lines of the star, right across the road.
## The Black Lantern: he shakes it, and it is dark but for the light that Lio carries; two eyes go round in it, and then he comes. Dawnbreaker Cut: "Step in, turn the
## wrist, cut upward like the sun rising." Later, "Better.", he is quicker, his chain has five strokes, and three cuts run at once.
## The duel can't be won: with 30 % of his HP left he turns Lio's blow away, and Lio is on one knee, and what stops the next one is Thorga's shield.

## The states of his moves: ms in the first and the second half of the duel, the action, and which of its drawings are shown over that time (none: it loops, or
## has a way of its own).
const OWN := {
	"waits": [900, 900, "idle", []],
	"turns": [1300, 1300, "idle", []],
	"salutes": [664, 664, "salute", [0, 1, 2, 3, 4]],
	"traces": [1300, 1300, "trace", []],
	"comes": [1250, 1150, "walk", []],
	"stance": [340, 280, "idle", []],
	"cut_up": [480, 400, "cut_windup", [0, 1, 2, 2]],
	"cut": [332, 332, "cut", [0, 1, 2, 4]],
	"back_up": [420, 350, "back_windup", [0, 1, 1]],
	"back": [332, 332, "back", [0, 1, 2, 4]],
	"cut2_up": [420, 350, "cut_windup", [0, 1, 2]],
	"cut2": [332, 332, "cut", [0, 1, 2, 4]],
	"back2_up": [420, 350, "back_windup", [0, 1, 1]],
	"back2": [332, 332, "back", [0, 1, 2, 4]],
	"fall_up": [500, 420, "fall_windup", [0, 1, 2, 2]],
	"fall": [415, 415, "fall", [0, 1, 2, 3, 4]],
	"throw_up": [500, 430, "cut_windup", [0, 1, 2, 2]],
	"throws": [332, 332, "cut", [0, 1, 2, 4]],
	"throw2_up": [330, 260, "back_windup", [0, 1, 1]],
	"throws2": [332, 332, "back", [0, 1, 2, 4]],
	"throw3_up": [330, 260, "fall_windup", [0, 1, 2]],
	"throws3": [332, 332, "fall", [0, 1, 2, 4]],
	"watches": [6000, 6000, "idle", []],               # (or until all of it has burnt out)
	"lifts": [580, 500, "dark_windup", [0, 1, 2, 3, 3]],
	"shakes": [332, 332, "dark", [0, 1, 2, 3]],
	"stalks": [900, 750, "walk", []],
	"prowls": [560, 460, "walk", []],
	"aims": [640, 570, "lunge_windup", [0, 1, 2, 2]],
	"lunges": [332, 332, "lunge", [0, 1, 2, 4]],
	"dawn_up": [970, 840, "dawn_windup", [0, 1, 2, 3, 3, 3]],
	"dawn": [581, 581, "dawn", [0, 1, 2, 3, 4, 5, 6]],
	"reels": [332, 332, "reel", [0, 1, 2, 3]],
	"flung": [415, 415, "reel", [0, 1, 1, 2, 3]],
	"open": [2100, 1800, "open", []],
	"again": [430, 360, "idle", []],
	"corrects": [664, 664, "tap", [0, 1, 2, 3, 4]],
	"end_turns": [498, 498, "back", [0, 1, 2, 3, 4, 4]],
	"end_comes": [2400, 2400, "walk", []],
	"end_raises": [800, 800, "fell", [0, 1, 1, 1]],
	"end_falls": [1500, 1500, "fell", [2, 3, 4, 3, 4, 3, 4, 3, 4, 3, 4, 3, 3, 3, 3, 3, 3, 3]],
	"end_looks": [1900, 1900, "looks", [0, 1, 2, 3]],
	"end_taps": [835, 835, "tap", [0, 1, 2, 3, 4]],
	"end_waits": [1500, 1500, "idle", []],
	"end_goes": [3000, 3000, "walk", []],
	"end_gone": [1500, 1500, "idle", []],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"cut": 0.9, "back": 0.9, "fall": 1.1, "flare": 0.8, "lunge": 1.1, "dawn": 1.6}
const TURNS := [["chain", "flare", "dawn", "lantern"], ["flare", "lantern", "dawn", "chain"]]          # what he teaches, in turn, in the first half and the second
const PAGES := {"chain": 0, "flare": 1, "lantern": 2, "lunge": 2, "dawn": 3}
const STROKES := [["cut", "back", "fall"], ["cut", "back", "cut2", "back2", "fall"]]
const THROWS := ["throws", "throws2", "throws3"]       # the strokes that send a cut on its way,
const CUTS := [2, 3]                                   # and so many do
const PLACES := [0, 1, 2, 3, 4]                        # where one can stand: to his right, and on round before him (behind his back one would not see them)
const SPOT := Vector2(120, 112)                        # before the Frost Beacon
const ROOM := Rect2(Stage.LEFT + 104, 112, Stage.BROAD - 208, 120)   # there he takes his stance, so that most of the circle lies on the snow,
const MIDDLE := Vector2(120, 172)                      # and rather here than at the edge
const FIELD := Rect2(Stage.LEFT + 22, 84, Stage.BROAD - 44, 202)    # and as far as this he comes
const ARC := 1.4                                       # so far to either side goes a cut (radians)
const LUNGE := 64.0                                    # px beyond Lio
const LANE := 32.0
const LUNGES := [3, 4]
const VISITS := 2                                      # (and so many, when he comes to him)
const WALKS := 80.0                                    # px a second
const QUICK := 1.33                                    # (his feet go as fast as he does)
const ROUND := 92.0                                    # px: so far from Lio he goes round in the dark
const REPLY := 0.014                                   # of his HP: what comes back to him
const OPEN := 1.25                                     # so much a blow does then,
const GUARD := 0.7                                     # and so much on his guard
const HP := 1600                                       # (all that he teaches takes its time)
const BETTER := 0.62                                   # of his HP: the second half
const LEFT := 0.3                                      # of his HP, and it is over
const BESIDE := 68.0                                   # px: so far from him Lio is on one knee,
const REACH := 55.0                                    # and so near he comes to him
const STAND := [Vector2(0, 0), Vector2(-15, 1), Vector2(-8, 20), Vector2(25, -17), Vector2(29, 11), Vector2(4, -27), Vector2(-55, -2)]       # where the five of them are then, and he, seen from Lio (mirrored if Lio is on his left)

var roused := false                                    # the second half of the fight
var turn_i := 0
var tries := 0
var again := false                                     # the same once more
var stroke := 0                                        # which one of the lesson
var good := 0                                          # so many Lio has turned
var need := 3
var places: Array[int] = []
var feet: Array = []                                   # of each stroke: where to stand
var way := Vector2.DOWN
var from := Vector2.ZERO
var goal := Vector2.ZERO
var angle := 0.0                                       # where he is, seen from Lio, as he goes round him,
var swings := 0.0                                      # and how far he still goes
var side := 1.0                                        # on which side of him Lio is, at the end
var thrown := Vector2.ZERO                             # from there Lio was thrown back
var ending := false
var dial: Lesson.Dial
var page: Lesson.Page
var snow := Drift.Snow.new()
var storm := Lesson.Storm.new()
var dark := Lesson.Dark.new()
var beacon := Lesson.picture("beacon", Vector2i(72, 72), Vector2i(36, 60))
var glow := Lesson.picture("glow", Vector2i(128, 128), Vector2i(64, 104))               # two eyes and a flame
var friends: Array[Lesson.Friend] = []
var prints := Lesson.Prints.new()


func _ready() -> void:
	super()
	high = 40.0
	speed = 0.0
	farewell = "A draw"
	rest_ms = 290
	for p in Lesson.PICTURES:
		pages.append(Game.tex(Lesson.SHEET % p))
	for n in ["thorga", "wren", "coralie", "bramble"]:
		pages.append(Game.tex("companions/%s.png" % n))
	max_hp = HP
	hp = max_hp
	position = SPOT
	box = Vector2(26, 8)
	snow.texture = Game.tex(Lesson.SHEET % "snow")
	snow.round_.texture = Game.tex(Lesson.SHEET % "peak")
	snow.round_.hframes = 1
	snow.material.set_shader_parameter("whole", 0)
	snow.material.set_shader_parameter("trodden", 1)
	snow.began = 0                                     # (it lies there already)
	storm.many = 54
	storm.wind = -16.0
	beacon.position = Vector2(120, 48)
	beacon.z_index = -8
	glow.z_index = 8
	glow.visible = false
	add_child(glow)
	for n in [snow, beacon, dark, storm, prints]:
		get_parent().add_child.call_deferred(n)
	remove_from_group("foe")
	aim = 6                                            # with his back to him
	dir = 6
	state = "waits"
	state_at = -1


func _begins() -> void:
	## The screen has opened. He stands before the Frost Beacon, his lantern in his hand.
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		var cap := Lesson.picture("caps", Vector2i(19, 33), Vector2i(9, 33))
		cap.frame = i
		cap.position = Vector2(c.get_center().x, c.end.y + 0.1)
		get_parent().add_child(cap)
	_enter("waits")


func _process(dt: float) -> void:
	super(dt)
	beacon.frame = maxi(0, (Game.now() / 160) % 22 - 18)
	glow.visible = dark.there() and anim in ["walk", "lunge_windup", "idle", "dark"]
	if glow.visible:
		glow.frame = dir * 11 + (8 + mini(2, up[2]) if anim == "lunge_windup" else up[2] % 8 if anim == "walk" else 0)
	marker.z_index = 8 if dark.there() else -1


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or ending or hero.dead or Game.now() < hero.safe_until:
		return false
	move = move.trim_suffix("2")
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"flare": 14, "fall": 24, "lunge": 26, "dawn": 34}.get(move, 18)
	if move == "dawn":
		blow["toss_px"] = 40.0
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or ending:
		return
	var least := roundi(max_hp * LEFT)
	var t := maxi(stop_until, Game.now())
	super(clampi(roundi(dmg * (OPEN if state in ["open", "flung", "reels"] else GUARD)), 1, maxi(1, hp - least)), at, tier, stun_ms)
	_holds(maxi(0, stop_until - t))
	if hp <= least and not Lesson.hero_of(self).dead:
		_ends()


func _holds(ms: int) -> void:
	## A blow stops him, too: then he goes on, and so does all that waits for him.
	if OWN.has(state) and state_at >= 0:
		state_at += ms
	for f in feet:
		if is_instance_valid(f):
			f.due += ms
	for f: Lesson.Flare in get_tree().get_nodes_in_group("flares"):
		if Game.now() < f.born:                        # (it is still on his blade)
			f.born += ms


func parried(hero: Hero, answers := true) -> void:
	## Lio stood where he should: he has turned a stroke of his, and it goes back.
	good += 1
	Lesson.Once.clang(get_parent(), (hero.global_position + global_position) / 2.0 + Vector2(0, -20), 9 if dark.there() else 6)
	Game.shake(4, 200)
	stop_until = Game.now() + 120
	hero.stop_until = stop_until
	_holds(120)
	hero.safe_until = maxi(hero.safe_until, Game.now() + 520)
	hero.dir = dir8(global_position - hero.global_position)
	hero.touch_attack = true                           # his own blade comes round
	if answers:
		_answers(hero.global_position)


func _answers(at: Vector2) -> void:
	var a := Answer.new()
	a.it = self
	a.position = at
	get_parent().add_child(a)


func answered(at: Vector2) -> void:
	## His own stroke, in gold.
	if dead or ending:
		return
	var blow := {"flash_frames": 2, "hitstop_ms": 40, "shake_px": 2, "shake_ms": 120}
	take_hit(maxi(1, roundi(max_hp * REPLY / (1.0 if state in ["open", "flung", "reels"] else GUARD))), at, blow, 0)


# ---- how he goes on

func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


func _enter(next: String) -> void:
	var hero := Lesson.hero_of(self)
	if next in ["comes", "stalks", "prowls", "lunges"]:          # (he goes by Lio, as one does who isn't afraid of him)
		add_collision_exception_with(hero)
	else:
		remove_collision_exception_with(hero)
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])
	if not ending and not is_in_group("foe") and not next in ["waits", "turns"]:
		add_to_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	storm.still = false
	super(ms)


func _clears() -> void:
	## What is still on the snow of the last lesson.
	marker.visible = false
	for n in get_tree().get_nodes_in_group("lesson"):
		n.goes()
	feet.clear()


func _says(what: String, holds := 1100) -> void:
	Lesson.Words.say(get_parent(), global_position + Vector2(0, -98), what, holds)


func _next(hero: Hero) -> void:
	if not roused and hp <= max_hp * BETTER:           # "Better."
		roused = true
		rest_ms = 200
		turn_i = 0
		again = false
		storm.many = 130
		storm.wind = -40.0
		_says("BETTER.")
		_looks(hero)
		_enter("salutes")
		return
	if again:
		again = false
		_takes_stance(hero)
		return
	var turns: Array = TURNS[int(roused)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	tries = 0
	if attack == "lantern":
		_begin_lantern(hero)
		return
	goal = _spot(hero)
	from = global_position
	_enter("comes")


func _begin_turn(hero: Hero) -> void:
	## (at once, where he stands)
	tries = 0
	if attack == "lantern":
		_begin_lantern(hero)
	else:
		_takes_stance(hero)


func _spot(hero: Hero) -> Vector2:
	## So that Lio is before him, a few steps away, and all of the circle is on the snow: rather in the middle, but near enough to him.
	var to := hero.global_position + Vector2(signf(global_position.x - hero.global_position.x) * 20.0, -26)
	var at := to
	for part: float in [0.6, 0.3, 0.0]:
		at = to.lerp(MIDDLE, part).clamp(ROOM.position, ROOM.end).round()
		if Lesson.far(at, hero.global_position) < 96.0:
			break
	return at


func _nearest(hero: Hero) -> int:
	var best := 2
	for k: int in PLACES:
		if Lesson.far(_place(k), hero.global_position) < Lesson.far(_place(best), hero.global_position):
			best = k
	return best


func _place(k: int) -> Vector2:
	return global_position + Lesson.toward(k * PI / 4.0) * Lesson.NEAR


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	velocity = Vector2.ZERO
	match state:
		"waits":
			if over:
				_enter("turns")
				aim = 2
				_says("TURN BACK, CHILD.", 900)
		"turns":
			if over:
				_enter("salutes")
		"salutes":
			if over:
				if roused:
					_rest(120)
				else:
					dial = Lesson.Dial.lies(get_parent(), global_position)
					_enter("traces")
		"traces":                                      # once round, and the circle comes behind the point of his sword
			dial.traced = k
			aim = posmod(2 + int(k * 8.0), 8)
			if int(k * 16.0) != stroke:
				stroke = int(k * 16.0)
				Lesson.Once.flame(get_parent(), global_position + Lesson.toward(PI / 2.0 + TAU * k) * Lesson.WIDE, false)
			if over:
				aim = 2
				dial.opens()
				attack = TURNS[0][0]
				turn_i = 1
				_takes_stance(hero)
		"comes":
			var to := goal - global_position
			if to.length() > 2.0:
				_face(to)
				velocity = to.normalized() * WALKS
			if over or to.length() <= 2.0:
				velocity = Vector2.ZERO
				if attack != "dawn" and Lesson.far(hero.global_position, global_position) > 118.0:         # he keeps away: then he comes to him
					turn_i -= 1
					attack = "lunge"
					need = 1
					good = 0
					stroke = LUNGES[int(roused)] - VISITS
					_opens_page(hero)
					_sets(hero)
				else:
					_takes_stance(hero)
		"stance":
			if over:
				_enter({"chain": "cut_up", "flare": "throw_up", "dawn": "dawn_up"}[attack])
				if attack != "flare":
					_measures()
		"cut_up", "back_up", "cut2_up", "back2_up", "fall_up":
			marker.progress = k
			if over:
				_enter(STROKES[int(roused)][stroke])
		"cut", "back", "cut2", "back2", "fall":
			if not struck and ms >= STEP_MS:
				_strikes(hero)
			if over:
				stroke += 1
				if good < need and stroke < STROKES[int(roused)].size():
					aim = places[stroke]
					_enter(STROKES[int(roused)][stroke] + "_up")
					_measures()
				else:
					_judges(hero)
		"throw_up", "throw2_up", "throw3_up":
			if over:
				_enter(THROWS[stroke])
		"throws", "throws2", "throws3":                # one cut after the other leaves his blade
			if not struck and ms >= STEP_MS:
				struck = true
				Game.shake(2, 140)
				dial.strikes()
			if over:
				stroke += 1
				if stroke >= int(CUTS[int(roused)]):
					_enter("watches")
				else:
					for f: Lesson.Flare in get_tree().get_nodes_in_group("flares"):
						if f.which == stroke:
							aim = f.place
					_enter(["throw_up", "throw2_up", "throw3_up"][stroke])
		"watches":
			var fire := get_tree().get_nodes_in_group("flares")
			if over or fire.is_empty() or good >= need and not fire.any(func(f): return f.gold):
				_judges(hero)
		"lifts":
			if over:
				_enter("shakes")
		"shakes":
			if not struck and ms >= STEP_MS:
				struck = true
				Game.shake(3, 260)
				dark.closes()
				page.goes()
			if over:
				_stalks(hero)
		"stalks", "prowls":                            # two eyes and a flame go round him
			var a := angle + swings * k
			var to := (hero.global_position + Vector2(cos(a), sin(a) * Lesson.FLAT) * ROUND).clamp(FIELD.position, FIELD.end)
			global_position = global_position.move_toward(to, 356.0 * get_physics_process_delta_time())
			_looks(hero)
			if over:
				_sets(hero)
		"aims":
			marker.progress = k
			if over:
				from = global_position
				_enter("lunges")
		"lunges":
			_lunges(hero, ms)
			if over:
				if good > 0:
					_judges(hero)
				elif stroke + 1 < LUNGES[int(roused)]:
					stroke += 1
					if attack == "lunge":
						_sets(hero)
					else:
						_stalks(hero, "prowls")
				else:
					_judges(hero)
		"dawn_up":
			marker.progress = k
			storm.still = true
			if over:
				_enter("dawn")
		"dawn":
			if not struck and ms >= STEP_MS * 2:
				_strikes(hero)
			if over:
				_judges(hero)
		"reels":
			if over:
				_enter("open")
		"flung":
			global_position = from.lerp(goal, 1.0 - pow(1.0 - k, 3.0)).round()
			if over:
				_enter("open")
		"open":
			if over:
				_rest(260)
		"again":
			_looks(hero)
			if over:
				again = true
				_next(hero)
		"corrects":
			if not struck and ms >= STEP_MS * 4:
				_taps(hero)
			if over:
				_rest(rest_ms)
		_:
			_ends_so(hero, ms, k, over)


func _looks(hero: Hero) -> void:
	_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))


func _striking() -> bool:
	return state in ["cut", "back", "cut2", "back2", "fall", "throws", "throws2", "throws3", "lunges", "dawn"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		if state == "comes":
			return int(maxi(0, Game.now() - state_at) * QUICK) / int(info["anims"]["walk"][2]) % int(info["anims"]["walk"][1])
		return super(true)
	return shown[clampi(int(float(maxi(0, Game.now() - state_at)) / _long(state) * shown.size()), 0, shown.size() - 1)]


# ---- a lesson

func _page_goes() -> void:
	if is_instance_valid(page):
		page.goes()


func _opens_page(hero: Hero) -> void:
	_page_goes()
	var off := -48.0 if hero.global_position.x >= global_position.x else 48.0
	var at := Vector2(clampf(global_position.x + off, Stage.LEFT + 24.0, Stage.RIGHT - 24.0), maxf(36.0, global_position.y - 62.0))
	page = Lesson.Page.opens(get_parent(), at, PAGES[attack])


func _takes_stance(hero: Hero) -> void:
	## The circle opens round him, and in it lies what comes.
	global_position = global_position.round()
	good = 0
	stroke = 0
	need = 3 if attack == "chain" else 1
	places.clear()
	feet.clear()
	if is_instance_valid(dial) and dial.global_position != global_position:
		dial.goes()
	if not is_instance_valid(dial) or dial.ended >= 0:
		dial = Lesson.Dial.lies(get_parent(), global_position)
		dial.opens()
	_opens_page(hero)
	_enter("stance")
	var first := _nearest(hero)
	aim = first
	var t := Game.now() + _long("stance")
	if attack == "flare":
		var turn := 1 if first <= 2 else -1
		need = 1 + int(roused)
		t += _long("throw_up") + STEP_MS
		for i in int(CUTS[int(roused)]):
			_throws(i, [first, posmod(first + 2 * turn, 8), first][i], turn if i == 0 else -turn, t)
			if i + 1 < THROWS.size():
				t += _long(THROWS[i]) + _long("throw%d_up" % (i + 2))
		return
	places.append(first)
	if attack == "chain":
		for i in STROKES[int(roused)].size() - 1:
			places.append(_after(places[-1], places))
	for i in places.size():
		feet.append(Lesson.Feet.lie(get_parent(), _place(places[i]), (places[i] + 4) % 8))
	if attack == "chain":
		feet[0].calls(t + _long("cut_up") + STEP_MS)
	else:
		feet[0].calls(t + _long("dawn_up") + STEP_MS * 2)
		_says("STEP IN.")


func _after(k: int, had: Array[int]) -> int:
	## The next place: two away from it, on either side; in the second half of the fight it may be three.
	var may: Array[int] = []
	for d: int in ([2, -2, 3, -3] if roused else [2, -2]):
		if k + d in PLACES and not Winters.post(get_parent(), _place(k + d), 7.0):
			may.append(k + d)
			if not k + d in had:                       # (rather one that is new)
				may.append(k + d)
	return may[randi() % may.size()] if may else k


func _throws(which: int, first: int, turn: int, t: int) -> void:
	var f := Lesson.Flare.new()
	f.it = self
	f.which = which
	f.place = first
	f.turn = turn
	f.born = t
	get_parent().add_child(f)


func _measures() -> void:
	var u := Lesson.toward(places[stroke] * PI / 4.0)
	marker.fan(global_position, Lesson.WIDE, u, ARC, Lesson.FLAT)


func _strikes(hero: Hero) -> void:
	struck = true
	marker.land()
	dial.strikes()
	var f: Lesson.Feet = feet[stroke]
	var took := f.took() and not hero.dead
	var u := Lesson.toward(places[stroke] * PI / 4.0)
	Game.shake(4 if state == "dawn" else 2, 260 if state == "dawn" else 140)
	if state == "dawn":
		storm.still = false
		Lesson.Once.sun(get_parent(), global_position + u * 74.0 + Vector2(0, 6), took)
	Lesson.Wave.goes(get_parent(), global_position, places[stroke], took)
	for ring: Array in [[100.0, 7, false, 130], [Lesson.WIDE - 4.0, 12, true, 200]]:        # it goes out as far as the circle, and where it went it burns
		for i in int(ring[1]):
			var a := places[stroke] * PI / 4.0 + ((i + 0.5) / int(ring[1]) - 0.5) * 2.0 * (ARC - 0.07) * (1.0 if stroke % 2 == 0 else -1.0)
			Lesson.burns(get_parent(), global_position + Lesson.toward(a) * float(ring[0]), took, ring[2], int(ring[3]) + i * 14)
	if took:
		parried(hero)
	elif marker.holds(hero.global_position):
		harms(hero, state, global_position)
	f.ends(took)
	if stroke + 1 < feet.size():
		feet[stroke + 1].calls(Game.now() + _long(state) - STEP_MS + _long(STROKES[int(roused)][stroke + 1] + "_up") + STEP_MS)


func _judges(hero: Hero) -> void:
	## "Good." Or: "Again." And if it was wrong again, he shows him how to stand.
	marker.visible = false
	dark.opens()
	var move := attack
	var done := good >= need
	_clears_lines()
	if done:
		if not is_instance_valid(page) or page.ended >= 0:
			_opens_page(hero)
			page.born -= 2000
		page.understood()
		_says("GOOD.")
		from = global_position
		way = (global_position - hero.global_position).normalized()
		goal = (global_position + way * (44.0 if move == "dawn" else 0.0)).clamp(ROOM.position - Vector2(14, 8), ROOM.end + Vector2(14, 8)).round()
		_enter("flung" if move == "dawn" else "reels")
	elif tries == 0 and move in ["chain", "flare", "dawn"]:
		tries = 1
		_page_goes()
		_says("AGAIN.", 700)
		_enter("again")
	else:
		_page_goes()
		if move in ["lantern", "lunge"]:
			_rest(rest_ms)
			return
		_says("LEFT FOOT FORWARD.")
		_looks(hero)
		_enter("corrects")


func _clears_lines() -> void:
	for n in get_tree().get_nodes_in_group("flares"):
		n.goes()
	for f in feet:
		if is_instance_valid(f) and f.ended < 0:
			f.ends()
	feet.clear()


func _taps(hero: Hero) -> void:
	## With the flat of the blade, and it does him no harm.
	struck = true
	if Lesson.far(hero.global_position, global_position) > 84.0:
		return
	Game.shake(1, 80)
	var f := Lesson.Feet.lie(get_parent(), hero.global_position, dir8(global_position - hero.global_position))
	f.ends(true)
	f.ended += 500


# ---- the black lantern

func _begin_lantern(hero: Hero) -> void:
	good = 0
	stroke = 0
	need = 1
	if is_instance_valid(dial):
		dial.goes()
	_opens_page(hero)
	_looks(hero)
	_enter("lifts")


func _stalks(hero: Hero, how := "stalks") -> void:
	_enter(how)
	var to := (global_position - hero.global_position) / Vector2(1, Lesson.FLAT)
	angle = to.angle()
	var best := -INF
	for i in 12:                                       # to one side of Lio, or behind him: from before him he would hide him, and where a wall is there is no room for him
		var way_ := deg_to_rad(randf_range(80.0, 150.0)) * (1.0 if i % 2 else -1.0)
		var p := Lesson.toward(angle + way_) * ROUND + hero.global_position
		var good_ := -maxf(0.0, sin(angle + way_) - 0.25) * 60.0 - p.distance_to(p.clamp(FIELD.position, FIELD.end))
		if good_ > best:
			best = good_
			swings = way_


func _sets(hero: Hero) -> void:
	## A line, right through Lio; and on it, a step towards him, the place to stand.
	_enter("aims")
	way = hero.global_position - global_position
	var off := way.length()
	way = way.normalized() if off > 1.0 else Vector2.DOWN
	aim = dir8(way / Vector2(1, Lesson.FLAT))
	goal = global_position + way * (off + LUNGE)
	marker.mark(global_position, LANE, goal - global_position)
	feet.clear()
	var f := Lesson.Feet.lie(get_parent(), global_position + way * maxf(off - 19.0, 24.0), dir8(-way / Vector2(1, Lesson.FLAT)))
	f.z_index = 8 if dark.there() else -1
	f.calls(Game.now() + _long("aims") + STEP_MS)
	feet.append(f)


func _lunges(hero: Hero, ms: int) -> void:
	if struck and good > 0:                            # it has been turned: there he stands
		return
	var k := clampf((ms - 30) / 210.0, 0.0, 1.0)
	var at := from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k))
	if not struck and ms >= STEP_MS:
		struck = true
		marker.land()
		Game.shake(3, 180)
		var f: Lesson.Feet = feet[0]
		var took := f.took() and not hero.dead
		f.ends(took)
		if took:
			at = hero.global_position - way * 34.0
			global_position = at.clamp(FIELD.position, FIELD.end).round()
			dark.opens()
			parried(hero)
			return
		if marker.holds(hero.global_position):
			harms(hero, "lunge", from)
		var flat := Vector2(1, Lesson.FLAT)
		var beside := (way / flat).normalized().orthogonal() * LANE * flat
		var i := 0
		for far_ in range(14, int(from.distance_to(goal)), 17):            # black fire, to either side of his way
			for s in 2:
				Lesson.burns(get_parent(), from + way * float(far_) + beside * (-1.0 if s == 0 else 1.0) * (0.78 if (i + s) % 2 == 0 else 0.4), false, (i + s) % 2 == 0, int(far_ * 0.6))
			i += 1
	global_position = at.clamp(FIELD.position, FIELD.end).round()


# ---- the end: nobody wins

func _ends() -> void:
	ending = true
	var hero := Lesson.hero_of(self)
	_clears()
	dark.opens()
	storm.still = false
	if is_instance_valid(dial):
		dial.goes()
	for w in get_tree().get_nodes_in_group("words"):
		w.queue_free()
	remove_from_group("foe")
	velocity = Vector2.ZERO
	side = 1.0 if hero.global_position.x >= global_position.x else -1.0
	goal = _clear(global_position.clamp(Vector2(Stage.LEFT + (76 if side > 0.0 else 90), 108), Vector2(Stage.RIGHT - (90 if side > 0.0 else 76), 236))).round()
	thrown = hero.global_position
	hero.swing = {}
	hero.queued = false
	hero.velocity = Vector2.ZERO
	hero.step_until = 0
	hero.kb_px = 0
	hero.toss_from = -Hero.TOSS_MS
	hero.sprite.position.y = 0.0
	hero.set_physics_process(false)
	hero.sprite.material.set_shader_parameter("amount", 0.0)
	aim = 0 if side > 0.0 else 4
	_enter("end_turns")
	stop_until = 0


func _clear(at: Vector2) -> Vector2:
	## So near to there that none of them stands behind a column.
	var feet_ := Drift.columns(get_parent())
	for dy: int in [0, -14, 14, -28, 28, -42, 42, -56, 56]:
		var there := at + Vector2(BESIDE * side, 2 + dy)
		if there.y < 108.0 or there.y > 238.0:
			continue
		if not STAND.any(func(s: Vector2) -> bool:
				var p := there + s * Vector2(side, 1)
				return feet_.any(func(c: Rect2) -> bool: return absf(p.x - c.get_center().x) < 17.0 and p.y < c.end.y + 1.0 and p.y > c.end.y - 32.0)):
			return at + Vector2(0, dy)
	return at


func _kneels(hero: Hero, act: String, f: int) -> void:
	hero.dir = 4 if side > 0.0 else 0
	hero.set_frame(int(Hero.ACTIONS[act][0]) * 8 + Hero.ROW_OF_DIR8[hero.dir], f)


func _brings(name: String, off: Vector2, faces: int, ms := 0) -> Lesson.Friend:
	var hero := Lesson.hero_of(self)
	var to := (hero.global_position + off).clamp(Vector2(Stage.LEFT + 12, 50), Vector2(Stage.RIGHT - 12, 296))
	var f := Lesson.Friend.comes(get_parent(), name, Vector2(clampf(to.x + 140.0 * side, Stage.LEFT - 40.0, Stage.RIGHT + 40.0), to.y), to, faces, ms)
	friends.append(f)
	return f


func _ends_so(hero: Hero, ms: int, k: float, over: bool) -> void:
	var to_him := 1 if side > 0.0 else 2               # (which way one looks who looks at him: left, or right)
	match state:
		"end_turns":                                   # he turns the blow away, and Lio with it
			if not struck and ms >= STEP_MS:
				struck = true
				Lesson.Once.clang(get_parent(), (global_position + thrown) / 2.0 + Vector2(0, -20))
				Game.shake(4, 260)
			if struck:
				var u := clampf((ms - STEP_MS) / 340.0, 0.0, 1.0)
				hero.global_position = thrown.lerp(goal + Vector2(BESIDE * side, 2), 1.0 - (1.0 - u) * (1.0 - u)).round()
				_kneels(hero, "hurt" if u < 1.0 else "death", 1 if u < 1.0 else 2)
			if over:
				goal = hero.global_position - Vector2(REACH * side, 2)
				_enter("end_comes")
		"end_comes":                                   # Lio is on one knee
			_kneels(hero, "death", 2)
			var to := goal - global_position
			if to.length() > 1.5:
				global_position = global_position.move_toward(goal, WALKS * get_physics_process_delta_time())
			if over or to.length() <= 1.5:
				global_position = goal.round()
				_enter("end_raises")
		"end_raises":
			if not struck and ms >= 400:               # somebody comes running
				struck = true
				_brings("thorga", Vector2(-15.0 * side, 1), to_him, _long("end_raises") - 400 + STEP_MS / 2)
			if over:
				_enter("end_falls")
				friends[0].braces()
				friends[0].position = friends[0].goal
		"end_falls":
			if not struck and ms >= STEP_MS / 2:
				struck = true
				friends[0].held = true
				Lesson.Once.clang(get_parent(), friends[0].position + Vector2(0, -38))
				Game.shake(6, 420)
				for i in 8:
					Lesson.Once.flame(get_parent(), friends[0].position + Lesson.toward(TAU * i / 8.0) * 26.0, false, i * 20)
			if ms >= 700:                              # and it throws him back a step
				global_position = (goal - Vector2(12.0 * side * minf(1.0, (ms - 700) / 260.0), 0)).round()
			if ms >= 420 and friends.size() == 1:
				Lesson.Words.say(get_parent(), friends[0].position + Vector2(24.0 * side, -74), "NOT TODAY.", 1000, true)
				_brings("wren", Vector2(25.0 * side, -17), to_him)
				_brings("coralie", Vector2(29.0 * side, 11), to_him)
				_brings("bramble", Vector2(4.0 * side, -27), to_him)
			if over:
				friends[0].braced = -1
				friends[0].goal = hero.global_position + Vector2(-8.0 * side, 20)
				friends[0].fast = 60.0
				_enter("end_looks")
		"end_looks":                                   # at the five of them, for a long moment
			if over:
				_enter("end_taps")
		"end_taps":                                    # and he puts it right
			global_position = goal + Vector2((-12.0 + 18.0 * clampf(ms / 400.0, 0.0, 1.0)) * side, 0)
			if not struck and ms >= STEP_MS * 5:
				struck = true
				Game.shake(1, 80)
				var f := Lesson.Feet.lie(get_parent(), hero.global_position, 4 if side > 0.0 else 0)
				f.ends(true)
				f.ended += 2600
				_says("LEFT FOOT FORWARD.", 1700)
			if struck:
				_kneels(hero, "idle", 0)
			if over:
				_enter("end_waits")
		"end_waits":
			if over:
				aim = 6
				storm.many = 190
				storm.wind = -100.0
				_enter("end_goes")
		"end_goes":                                    # and back into the blizzard
			if ms > 420:
				var before := global_position
				global_position.y -= 40.0 * get_physics_process_delta_time()
				if int(before.y / 9.0) != int(global_position.y / 9.0):
					prints.there.append((global_position + Vector2(4 if int(before.y / 9.0) % 2 else -4, 0)).round())
					prints.queue_redraw()
			sprite.material.set_shader_parameter("gone", clampf((ms - 1100) / 1500.0, 0.0, 1.0))
			shadow.visible = ms < 1900
			if over:
				visible = false
				storm.many = 60
				storm.wind = -20.0
				page = Lesson.Page.opens(get_parent(), goal, PAGES["dawn"])       # and where he stood something comes down out of the snow: page 8
				page.falls_to = goal + Vector2(0, -12)
				_enter("end_gone")
		"end_gone":
			if over and not struck:
				struck = true
				dead = true
				hero.set_physics_process(true)
				died.emit()
				set_physics_process(false)


func _physics_process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if hero and not frozen():
		snow.walks(hero, Drift.Snow.BOOT, 3.0, Vector2i(1, 1))
		if not dead and visible and state != "stalks":
			snow.walks(self, 15.0, 5.0, Vector2i(2, 1))


class Answer extends Node2D:
	## A stroke of his that Lio has turned, on its way back to him, in gold.
	const FAST := 300.0
	var it: BlackKnight
	var shown := Lesson.picture("flare", Vector2i(72, 72), Vector2i(36, 46))

	func _ready() -> void:
		add_child(shown)
		_physics_process(0.0)

	func _physics_process(dt: float) -> void:
		if it.frozen():
			return
		position = position.move_toward(it.global_position, FAST * dt)
		var way := it.global_position - position
		if way.length() < 10.0:
			it.answered(global_position)
			queue_free()
			return
		shown.frame = posmod(roundi((way / Vector2(1, Lesson.FLAT)).angle() / TAU * 16.0), 16) * 6 + 3 + Game.now() / 60 % 3
