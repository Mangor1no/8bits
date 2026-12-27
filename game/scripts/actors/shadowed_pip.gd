class_name ShadowedPip
extends Boss
## Shadowed Pip, Wren's little brother, lost in the dark (docs/script/arc-2-which-one-is-you.md, chapter 6). It has crept under his blanket
## and stands behind him, and it plays his own games, those of a child who can't sleep (bedtime.gd). The numbers are the preview page's, too
## (page/js/boss-data.js, combat-bedtime.js):
## Fwooo: as the fight begins he blows out the day. Three candles are left, that mother put there.
## Only the dark bites. In a candle's light nothing gets at Lio, but the bite puts the candle out. His blow lights it again. And who is made of
## the dark burns in that light: a blow there hurts it half as much again.
## Pat-a-cake: two hands three times as tall as Lio come up out of the floor on both sides of him and clap; then two from above and below,
## and so on, five claps in a row. In the second half seven, and each time two more hands clap right beside him, the other way round.
## Shadow Puppets: a candle held high, a hand before it: on the floor a wolf gapes and snaps where Lio is, or a bird flies the whole room.
## They need a floor to lie on: if Lio stands at his side, off he leaps first.
## Under the Bed: his arms sink into the floor, and hands come up under Lio, one after another. He can't get away meanwhile.
## Hide-and-Seek: blankets too many. They run about, and lie still. Under his one there are toes, and somebody sobs. Found, he sees stars.
## The others can't lie still for long: one after another jumps up, BOO!
## Boo!: down he goes, and up again right beside Lio, and fingers snatch out of the floor all round him.
## Fwooo, again: out go the candles before him, and Lio is blown off. It doesn't hurt.
## The Guard's Shadow: at half his HP every light goes out, and there are eyes in the dark. He holds up the toy that is painted like his
## sister, and her shadow, as big as a house, comes at Lio with the sword.

## The states of his moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over
## that time (none: it loops, or has a way of its own).
const OWN := {
	"breathe": [668, 500, "blow_windup", [0, 1, 2, 3]],
	"blow": [664, 581, "blow", [0, 1, 2, 3, 3, 4, 5, 5]],
	"apart": [560, 440, "pat_windup", [0, 1, 2, 3]],
	"again": [400, 320, "pat_windup", [1, 2, 3]],
	"pat": [498, 415, "pat", [0, 1, 2, 3, 4, 5]],
	"lamp": [501, 420, "puppet_windup", [0, 1, 2]],
	"gape": [600, 470, "puppet_windup", [3]],
	"snap": [332, 332, "puppet", [2, 3, 4, 5]],
	"flutter": [700, 540, "puppet_windup", [3]],
	"flies": [0, 0, "puppet", [2, 3, 4, 5, 5, 5, 5, 5]],
	"snuff": [166, 166, "puppet_windup", [1, 0]],
	"kneel": [501, 420, "reach_windup", [0, 1, 2, 3]],
	"reach": [0, 0, "reach", []],
	"pull": [166, 166, "reach_windup", [1, 0]],
	"duck": [249, 249, "hide", [1, 2, 3]],
	"flits": [498, 415, "boo", [0, 1, 1, 1, 1, 4]],
	"squash": [664, 560, "boo", [0]],
	"spring": [249, 249, "boo", [1]],
	"roar": [415, 332, "boo", [2, 3, 2, 3]],
	"settle": [249, 166, "boo", [4, 5]],
	"hush": [415, 332, "hide", [0, 0, 1, 2, 3]],
	"shuffle": [1260, 1260, "hide", []],
	"hidden": [4600, 4000, "hide", []],
	"found": [1670, 1500, "daze", []],
	"hoist": [501, 420, "toy_windup", [0, 1, 2]],
	"looms": [640, 560, "toy_windup", [3]],
	"strikes": [415, 332, "toy", [2, 3, 4, 5, 5]],
	"lower": [166, 166, "toy_windup", [1, 0]],
}
const HITS := 249                                      # ms into a clap: its fourth drawing
const FALLS := 83                                      # into a bite, a stroke: its second
const BLOWS := 166                                     # into his breath
const EVERY := {"puppet": [6500, 5200], "under": [7000, 5600], "boo": [4400, 3400], "hide": [15000, 13000], "guard": [12000, 11000], "blow": [11000, 9000]}
const HARM := {"pat": 0.8, "puppet": 0.9, "under": 0.65, "boo": 0.9, "hide": 0.65, "guard": 1.1}
## How many of each in the first and in the second half,
const MANY := {"claps": [5, 7], "bites": [3, 4], "flights": [2, 3], "grabs": [7, 11], "blankets": [4, 6], "boos": [2, 3]}
## and how big they are, in px: a clap's band (half as broad, half as long, up and down the picture), the wolf's bite (at its own size), half
## of the bird's way, BOO!, the guard's thrust, and her sole (half as broad, half as long).
const PAT := Vector3(26, 58, 46)
const BITE := 28.0
const WING := 30.0
const LOUD := 48.0
const THRUST := 27.0
const SOLE := Vector2(28, 52)
const TREAD := 26.0                                    # px/s: his walk's planted feet are drawn to hold the ground at this
const NEAR := Vector2(112, 78)                         # px: his hands come up as far off as this
const ROOM := [30.0, 60.0, 30.0, 10.0]                 # his feet stay so far off the arena's left, top, right and lower edge
const CANDLES := [Vector2(-94, 186), Vector2(213, 112), Vector2(69, 244), Vector2(347, 238), Vector2(40, 124), Vector2(338, 122)]
const HIDES := [Vector2(-40, 96), Vector2(44, 84), Vector2(94, 98), Vector2(146, 82), Vector2(214, 88), Vector2(274, 100), Vector2(-46, 148), Vector2(30, 152),
	Vector2(80, 158), Vector2(124, 148), Vector2(170, 160), Vector2(226, 148), Vector2(282, 158), Vector2(-44, 226), Vector2(34, 214), Vector2(128, 206),
	Vector2(186, 216), Vector2(288, 204), Vector2(-10, 272), Vector2(42, 276), Vector2(134, 272), Vector2(196, 276), Vector2(240, 284), Vector2(-98, 112),
	Vector2(-104, 184), Vector2(-92, 254), Vector2(-54, 284), Vector2(336, 106), Vector2(344, 176), Vector2(334, 246), Vector2(296, 276), Vector2(-160, 140),
	Vector2(-164, 216), Vector2(-150, 282), Vector2(392, 138), Vector2(400, 212), Vector2(388, 280)]
const MOUTH := 107.0                                   # px: the middle of the wolf's jaws, from where its shadow begins
const BEAM := 250.0                                    # px: so far his candle shines
const FLIES := 0.34                                    # px each ms: the bird
const GUARD := 118.0                                   # px: her blade is over who stands so far off

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var plain := true                                      # his last move was only a clap
var from := Vector2.ZERO                               # a leap, or a flight: from here
var goal := Vector2.ZERO                               # to there
var more := 0                                          # of the same still to come
var told := 0                                          # since when the ground shows where it will hit,
var tells := 1                                         # and how long until it does
var night := Bedtime.Night.new()
var twin := Marker.new()                               # where two more hands clap beside him
var then := ""                                         # what he leaps off for
var tired_at := 0                                      # when the next of the empty blankets can lie still no longer
var puppet := Bedtime.Puppet.new()
var boot := Bedtime.Puppet.new()                       # hers, over his head
var eyes := Bedtime.Eyes.new()
var hands: Array = []                                  # out of the floor
var upright := true                                    # the last ones came from above and below
var shows_bird := false                                # which puppet's turn it is
var flight := 1                                        # ms that the bird needs
var way_from := Vector2.RIGHT                          # a puppet turns from here to there
var way_to := Vector2.RIGHT
var out_from := 0.0
var out_to := 0.0
var strokes: Array = []                                # of the guard, still to come
var stroke := ""
var side := 1.0
var next_at := 0
var legs: Array = []                                   # the ways of the blankets as they run about: [[a place for each], ...], his first
var heaps: Array = []
var basks := 0.0                                       # how long Lio has been standing in the light, in s
var spared_until := 0                                  # a candle took this bite for him
var dawned := false


func _ready() -> void:
	super()
	high = 40.0                                        # it is the dark that a blow meets, over the boy's head
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = NEAR
	rest_ms = 420
	for k in ["flare-hit", "light-hit", "smash-hit", "crash", "shadow-hit", "smoke-hop", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	for k in ["candle", "hand", "big", "heap", "boo", "eyes"]:
		pages.append(Game.tex(Bedtime.SHEET % k))
	for at in CANDLES:
		var c := Bedtime.Candle.new()
		c.position = at
		night.candles.append(c)
		get_parent().add_child.call_deferred(c)
	eyes.night = night
	boot.what = "boot"
	marker.z_index = -3                                # what is red lies under his shadows, or they pale just as they strike;
	twin.z_index = -3
	twin.radius = 0.0                                  # (nothing is red yet)
	twin.landed_at = 0
	puppet.z_index = -2                                # only the sole of a boot hides its own
	for n in [night, twin, puppet, boot, eyes]:        # (drawn once behind the closed screen, as the marker is)
		get_parent().add_child.call_deferred(n)
	again = {"puppet": 0, "under": 0, "boo": 0, "hide": 0, "guard": 0, "blow": 0}
	attack = "night"
	state = "breathe"
	state_at = -1


func _begins() -> void:
	## The screen has opened: he breathes in, and it gets dark.
	var t := Game.now()
	again = {"puppet": t + 4000, "under": t + 9000, "boo": t + 2500, "hide": t + 15000, "guard": t, "blow": t + 12000}      # one after another
	_enter("breathe")


func _process(dt: float) -> void:
	super(dt)
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	basks = clampf(basks + (dt if hero and night.light_at(hero.global_position) else -dt * 0.7), 0.0, 6.0)


func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	attack = move
	plain = false
	struck = false
	marker.visible = false
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func open(spot: Vector2) -> bool:
	## There is room for his feet there.
	return _room().grow(1).has_point(spot) and not _shut(spot)


func _gait(_far: float) -> bool:
	speed = TREAD
	play("walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # every light goes out
		roused = true
		rest_ms = 240
		_breathes("dark")
		return
	var to := hero.global_position - global_position
	var near := (to / reach).length() <= 1.0
	var may := ["puppet", "under", "boo", "hide", "blow", "guard"].filter(func(k): return _can(k))
	if to.length() < 50.0:
		may.erase("boo")
	if not roused:
		may.erase("guard")
	if basks < 1.6 and night.candles.any(func(c): return not c.lit):
		may.erase("blow")
	if may and (plain or not near):                    # by turns: a clap, then another game
		match "guard" if "guard" in may else "blow" if basks > 2.4 and "blow" in may else "boo" if to.length() > 125.0 and "boo" in may else may.pick_random():
			"puppet":
				_took("puppet")
				more = _many("bites")
				_makes_room(hero, "lamp")
			"under":
				_took("under")
				more = _many("grabs")
				_enter("kneel")
			"boo":
				_took("boo")
				more = _many("boos")
				_enter("duck")
			"hide":
				_took("hide")
				aim = 2                                # his toes are to be seen
				_enter("hush")
			"blow":
				_took("blow")
				_breathes("blow")
			"guard":
				_took("guard")
				strokes = ["sweep", "thrust", "stomp"]                                      # each once, in any order, and two more, none twice running
				strokes.shuffle()
				var two := strokes.filter(func(s): return s != strokes[2])
				two.shuffle()
				strokes += two
				_makes_room(hero, "hoist")
	else:
		super(hero)


func _windup(hero: Hero) -> void:
	attack = "pat"
	plain = true
	more = _many("claps")
	_claps(hero, "apart")


func _many(what: String) -> int:
	return MANY[what][int(roused)]


func _makes_room(hero: Hero, next: String) -> void:
	## His shadows need a floor to lie on. If Lio stands at his side, off he leaps, 150 px from him, but no farther round him than it needs.
	then = next
	var at := hero.global_position
	var best := 0.0
	goal = Vector2.INF
	if global_position.distance_to(at) < 100.0:
		for i in 48:
			var far := 150.0 if i < 24 else 125.0
			var p := at + Vector2.from_angle(i / 12.0 * PI) * far
			var good := far - 0.2 * p.distance_to(global_position)
			if good > best and open(p):
				best = good
				goal = p
	from = global_position
	_enter("flits" if goal != Vector2.INF else next)


func _enter(next: String, act := "") -> void:
	state = next
	state_at = Game.now()
	anim = ""
	play(act if act else OWN[next][2])


func _tell(ms: int) -> void:
	told = Game.now()
	tells = ms


func _long(name: String) -> int:
	return flight if name == "flies" else int(OWN[name][int(roused)])


func harm_of(move: String) -> int:
	return roundi(damage * float(HARM[move]))


func bites(hero: Hero, at: Vector2, move := "", blow := HEAVY) -> void:
	## The dark has got him. If he stands in the light of a candle, that takes it for him, and goes out.
	if hero.dead or Game.now() < maxi(hero.safe_until, spared_until):
		return
	var c := night.light_at(hero.global_position)
	if c:
		c.takes(night)
		spared_until = Game.now() + 260                # (all of this one)
		return
	hero.take_hit(harm_of(move if move else attack), at, blow, 0)


# ---- Pat-a-cake

func _claps(hero: Hero, tell: String) -> void:
	## Where he is now, from the left and the right, then from above and below.
	struck = false
	more -= 1
	upright = not upright
	var at := (hero.global_position + (hero.velocity * 0.14 if roused else Vector2.ZERO)).clamp(Vector2(Stage.LEFT + 26, 50), Vector2(Stage.RIGHT - 26, 296)).round()
	aim = dir8(at - global_position)
	goal = at
	var ms := _long(tell) + HITS
	_pats(marker, at, upright, ms)
	twin.visible = false
	if roused:                                         # and two more right beside him, the other way round: where he would go
		var beside := [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)].map(func(w): return at + (w * Vector2(PAT.x + PAT.y + 4.0, PAT.z + 18.0)).round())
		beside = beside.filter(func(p): return p.x > Stage.LEFT + 40 and p.x < Stage.RIGHT - 40 and p.y > 66 and p.y < 286)
		if beside:
			_pats(twin, beside.pick_random(), not upright, ms)
	_enter(tell)
	_tell(ms)


func _pats(red: Marker, at: Vector2, up_: bool, ms: int) -> void:
	## Two hands clap there, from above and below or from both sides.
	if up_:
		red.mark(at + Vector2(0, -PAT.z), PAT.x, Vector2(0, PAT.z * 2.0))
	else:
		red.mark(at + Vector2(-PAT.y, 0), PAT.x, Vector2(PAT.y * 2.0, 0))
	for s in [-1, 1]:
		var h := Bedtime.Hand.new()
		h.row = (Bedtime.Hand.FROM_ABOVE if s < 0 else Bedtime.Hand.FROM_BELOW) if up_ else (Bedtime.Hand.FROM_LEFT if s < 0 else Bedtime.Hand.FROM_RIGHT)
		h.plan = [[0, 0], [83, 1], [166, 2], [ms - 166, 3], [ms - 83, 4], [ms, 5], [ms + 180, 2], [ms + 245, 1], [ms + 310, 0], [ms + 370, -1]]
		var off := Vector2(0, -40) if up_ else Vector2(s * 54, 0)
		if up_ and s > 0:                              # the one before him only shows its fingers, or he would be hidden behind it
			off = Vector2(0, 58)
			h.plan = [[0, 0], [ms - 166, 1]] + h.plan.slice(4)
		h.position = at + off
		h.goal = at + (Vector2(0, s * 12) if up_ else Vector2(s * 13, 0))
		h.slides = [ms - 83, ms]
		get_parent().add_child(h)
		hands.append(h)


# ---- Shadow Puppets, and the Guard's Shadow

func _on_floor(at: Vector2) -> Vector2:
	return at.clamp(Vector2(Stage.LEFT + 11, 41), Vector2(Stage.RIGHT - 11, 300)).round()


func _turns_to(at: Vector2, k: float) -> void:
	## The puppet comes round to there, so far.
	puppet.at = global_position
	way_to = Bedtime.Puppet.toward(global_position, at).normalized()
	var e := 1.0 - pow(1.0 - clampf(k, 0.0, 1.0), 2.0)
	puppet.way = way_from.slerp(way_to, e) if way_from.dot(way_to) > -0.98 else way_to
	puppet.out = lerpf(out_from, out_to, e)
	_shines(at)


func _shines(at: Vector2) -> void:
	## The pale light falls that way.
	night.beam_from = global_position
	night.beam_way = Bedtime.Puppet.toward(global_position, at).normalized()


func _gapes(hero: Hero) -> void:
	struck = false
	more -= 1
	goal = _on_floor(hero.global_position + (hero.velocity * 0.16 if roused else Vector2.ZERO))
	var far := maxf(30.0, Bedtime.Puppet.toward(global_position, goal).length())
	puppet.what = "wolf"
	puppet.least = 0.0
	puppet.visible = true
	puppet.grow = clampf(far * 1.25 / MOUTH, 0.85, 1.7)
	marker.mark(goal, BITE * puppet.grow)
	way_from = puppet.way
	out_from = puppet.out
	out_to = far - MOUTH * puppet.grow
	_turns_to(goal, 0.0)
	aim = dir8(goal - global_position)
	_enter("gape")
	_tell(_long("gape") + FALLS)


func _flutters(hero: Hero, at: Vector2) -> void:
	## The bird, from there through where he is, as far as the floor goes.
	struck = false
	puppet.what = "bird"
	puppet.least = -INF
	puppet.visible = true
	puppet.grow = 1.2
	puppet.out = 0.0
	puppet.at = at + Vector2(0, 2)
	_flaps()
	from = at
	var on := at.direction_to(hero.global_position) if at.distance_to(hero.global_position) > 4.0 else Vector2.DOWN
	goal = at
	var floor_ := Stage.WIDE.grow_individual(-4, -38, -4, -2)
	while floor_.has_point(goal + on * 4.0) or goal.distance_to(at) < at.distance_to(hero.global_position):
		goal += on * 4.0
	flight = maxi(332, int(from.distance_to(goal + on * 24.0) / FLIES))
	marker.mark(from, WING, goal - from)
	way_from = puppet.way
	way_to = Bedtime.Puppet.toward(from, goal).normalized()
	aim = dir8(hero.global_position - global_position)
	_enter("flutter")
	_tell(_long("flutter"))


func _flaps() -> void:
	## A drawing each twelfth of a second: up, open, down, open.
	var f := Game.now() / Bedtime.STEP % 4
	var a: float = [-26.0, 0.0, 16.0, 0.0][f]
	puppet.turns = {"left": a, "right": -a}
	puppet.thin = {"left": [0.6, 1.0, 0.86, 1.0][f], "right": [0.6, 1.0, 0.86, 1.0][f]}


func _looms(hero: Hero) -> void:
	## Her next stroke: a sweep all round her, a thrust along a line, or her boot.
	struck = false
	stroke = strokes.pop_front()
	side = -side
	var at := _on_floor(hero.global_position + hero.velocity * 0.14)
	var far := Bedtime.Puppet.toward(global_position, at).length()
	puppet.at = global_position
	puppet.way = Bedtime.Puppet.toward(global_position, at).normalized()
	puppet.grow = clampf(far * 1.25 / GUARD, 0.95, 1.6)
	puppet.out = clampf(far - GUARD * puppet.grow, -72.0, 150.0)
	puppet.visible = true
	puppet.turns = {}
	puppet.smear = []
	var arm := puppet.on("sword", 0.0, 0.0)
	puppet.at -= (arm - puppet.put(67.0, 0.0)).round()                                      # her sword arm is in line with him
	arm = puppet.on("sword", 0.0, 0.0)
	aim = dir8(at - global_position)
	goal = at
	var on := puppet.way * Vector2(1, Bedtime.Puppet.LEAN)
	match stroke:
		"sweep":
			marker.fan(arm, 97.0 * puppet.grow, on, deg_to_rad(72), Bedtime.Puppet.LEAN)
		"thrust":
			marker.mark(arm, THRUST, puppet.on("sword", 96.0 + 34.0 / puppet.grow, 0.0) - arm)
		"stomp":
			marker.mark(at - on * SOLE.y, SOLE.x, on * SOLE.y * 2.0)
			boot.at = at
			boot.way = puppet.way
	out_from = puppet.out
	_shines(at)
	_enter("looms")
	_tell(_long("looms") + FALLS)


func _guards(ms: int) -> void:
	## How she moves, a drawing at a time.
	var tell := state == "looms"
	var k := clampf(floorf(ms / 83.0) * 83.0 / (_long("looms") * 0.7), 0.0, 1.0) if tell else 1.0
	k = 1.0 - pow(1.0 - k, 2.0)
	var late := ms >= FALLS
	puppet.smear = []
	match stroke:
		"sweep":
			if tell:
				puppet.turns = {"sword": 86.0 * side * k, "tail": 8.0 * side * k, "head": 6.0 * side * k}
			else:
				puppet.turns = {"sword": (-20.0 if not late else -78.0) * side, "tail": -14.0 * side, "head": -5.0 * side}
				if ms < FALLS * 3:
					puppet.smear = ["sword", (86.0 if not late else 60.0) * side, (-20.0 if not late else -78.0) * side, 30.0, 94.0]
		"thrust":
			puppet.turns = {"sword": 0.0, "tail": 10.0 * k if tell else -16.0, "hang": 24.0 if not tell else 0.0}
			puppet.out = out_from + (-16.0 * k if tell else 18.0 if not late else 34.0)
		"stomp":                                       # she leaps: only the shadow of her sole is left, over his head
			puppet.turns = {"sword": 40.0 * side, "tail": 14.0}
			puppet.out = out_from - 14.0
			puppet.visible = tell and ms < 166
			boot.visible = not puppet.visible
			boot.grow = lerpf(0.46, 1.42, k) if tell else 1.66


# ---- Hide-and-Seek

func _runs_about(hero: Hero) -> void:
	## As many empty blankets, and three times each runs to another place.
	var n := _many("blankets")
	var at: Array = []
	var left := HIDES.duplicate()
	left.shuffle()
	for clear in [[62.0, 56.0], [44.0, 42.0], [44.0, 34.0]]:                                # near him, but not under his feet, and not in a heap
		for p: Vector2 in left:
			if at.size() < n and p.distance_to(hero.global_position) > clear[0] and p.distance_to(hero.global_position) < 170.0 and open(p) \
					and at.all(func(q): return q.distance_to(p) > clear[1]):
				at.append(p)
	n = at.size()
	legs = [range(n).map(func(_i): return global_position)]
	for i in 3:
		at = at.duplicate()
		at.append(at.pop_front())
		if i == 1:
			at.reverse()
		legs.append(at)
	heaps = []
	for i in n - 1:
		var h := Bedtime.Heap.new()
		h.him = self
		h.position = global_position
		get_parent().add_child(h)
		heaps.append(h)
	remove_from_group("foe")
	_enter("shuffle")


func _run_at(i: int, k: float) -> Vector2:
	## Where the blanket with that number is, as they run.
	var l := mini(int(k * 3.0), 2)
	var u := k * 3.0 - l
	u = u * u * (3.0 - 2.0 * u)
	var a: Vector2 = legs[l][i]
	var b: Vector2 = legs[l + 1][i]
	return (a.lerp(b, u) + (b - a).orthogonal().normalized() * sin(PI * u) * minf(18.0, a.distance_to(b) * 0.2) * Vector2(1, 0.7)).round()


# ---- Boo!, Fwooo

func _squashes(hero: Hero) -> void:
	struck = false
	more -= 1
	marker.mark(hero.global_position, LOUD)
	_enter("squash")
	_tell(_long("squash") + _long("spring"))


func _right_there(at: Vector2) -> Vector2:
	## Where he comes down: right behind him, so that one sees both their faces, or at his side.
	var s := 1.0 if global_position.x > at.x else -1.0
	for off in [Vector2(s * 9, -11), Vector2(s * -9, -11), Vector2(s * 17, 2), Vector2(s * -17, 2)]:
		if open(at + off):
			return at + off
	return at.clamp(_room().position, _room().end) if open(at.clamp(_room().position, _room().end)) else global_position


func _breathes(what: String) -> void:
	attack = what
	marker.visible = false
	struck = false
	_enter("breathe")
	_tell(_long("breathe") + BLOWS)


func _fwooo(hero: Hero) -> void:
	struck = true
	var w := Bedtime.Wind.new()
	w.position = global_position
	match attack:
		"night":
			night.falls(global_position)
			w.far = 240.0
			for c in night.candles:                    # they all but go out
				c.low_until = Game.now() + 300 + int(c.position.distance_to(global_position) / Bedtime.Night.COMES)
		"dark":
			w.far = 290.0
			for c in night.candles:
				c.goes_out()
			night.deep = 1.0
			eyes.opens()
			Game.shake(5, 420)
		"blow":
			w.way = Vector2.from_angle(aim * PI / 4.0)
			w.half = deg_to_rad(52)
			w.far = 210.0
			marker.land()
			for c in night.candles:
				if marker.holds(c.position):
					c.goes_out()
			if marker.holds(hero.global_position) and not hero.dead and Game.now() >= hero.safe_until:
				hero.kb_dir = global_position.direction_to(hero.global_position)
				hero.kb_px = 46.0
				hero.kb_from = Game.now()
				hero.kb_done = 0.0
	get_parent().add_child(w)


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := minf(1.0, float(ms) / maxi(1, _long(state)))
	var over := k >= 1.0
	for red: Marker in [marker, twin]:
		if red.landed_at < 0:
			red.progress = clampf(float(t - told) / tells, 0.0, 1.0)
	match state:
		"breathe":
			if attack == "blow":
				if k < 0.6:
					aim = dir8(hero.global_position - global_position)
					marker.fan(global_position, 210.0, Vector2.from_angle(aim * PI / 4.0), deg_to_rad(52))
					marker.tone = Bedtime.PALE          # it takes the light, it doesn't bite
				marker.progress = clampf(float(t - told) / tells, 0.0, 1.0)
			if over:
				_enter("blow")
		"blow":
			if not struck and ms >= BLOWS:
				_fwooo(hero)
			if over:
				_rest(rest_ms if attack == "blow" else 350)
		"apart", "again":
			if over:
				_enter("pat")
		"pat":
			if not struck and ms >= HITS:
				struck = true
				marker.land()
				FX.impact(get_parent(), "smash-hit", goal + Vector2(0, -46))
				var both := marker.holds(hero.global_position)
				if twin.visible:
					twin.land()
					both = both or twin.holds(hero.global_position)
					FX.impact(get_parent(), "smash-hit", (twin.position + twin.line / 2.0).round() + Vector2(0, -46))
				Game.shake(3, 180)
				if both:
					bites(hero, goal + Vector2(0, -1 if upright else 1) * 2.0)
			if more and ms >= HITS + Bedtime.STEP:     # (the next one begins as soon as this one is over)
				_claps(hero, "again")
			elif over:
				_rest(rest_ms)
		"lamp":
			aim = dir8(hero.global_position - global_position)
			_shines(hero.global_position)
			night.spread = 0.46
			night.beam = floorf(k * 4.0) / 4.0 * BEAM
			if over:
				puppet.way = night.beam_way
				puppet.out = -40.0
				puppet.turns = {}
				puppet.thin = {}
				if shows_bird:
					more = _many("flights")
					_flutters(hero, global_position)
				else:
					_gapes(hero)
		"gape":
			var j := floorf(ms / 83.0) * 83.0
			_turns_to(goal, j / 250.0)
			var open_ := clampf(j / (_long("gape") * 0.75), 0.0, 1.0)
			var shiver := 2.0 if open_ >= 1.0 and int(j / 83.0) % 2 else 0.0
			puppet.turns = {"skull": 22.0 * open_ - shiver, "jaw": -34.0 * open_ + shiver}
			puppet.out -= 12.0 * open_
			if over:
				_enter("snap")
		"snap":
			var late := ms >= FALLS
			puppet.turns = {"skull": -2.0 if late else 8.0, "jaw": 2.0 if late else -12.0}
			puppet.out = out_to + (3.0 if late else 8.0)
			if not struck and late:
				struck = true
				marker.land()
				FX.impact(get_parent(), "shadow-hit", goal + Vector2(0, -8))
				Game.shake(3, 160)
				if marker.holds(hero.global_position):
					bites(hero, global_position)
			if over:
				if more:
					_gapes(hero)
				elif roused:
					more = 2
					_flutters(hero, global_position)
				else:
					shows_bird = true
					_enter("snuff")
		"flutter":
			puppet.at = from + Vector2(0, 2)
			var e := clampf(ms / 330.0, 0.0, 1.0)
			puppet.way = way_from.slerp(way_to, e) if way_from.dot(way_to) > -0.98 else way_from.rotated(PI * e)
			_flaps()
			if from == global_position:
				_shines(hero.global_position)
			if over:
				_enter("flies")
		"flies":
			var on := (goal - from).normalized()
			puppet.at = from + on * (from.distance_to(goal) + 24.0) * k * lerpf(k, 1.0, 0.7)
			_flaps()
			if marker.landed_at < 0:
				marker.progress = 1.0
			var past := (puppet.at - from).dot(on)
			if not struck and marker.holds(hero.global_position) and absf((hero.global_position - from).dot(on) - past) < 20.0:
				struck = true
				bites(hero, hero.global_position - on * 10.0)
			if over:
				marker.visible = false
				more -= 1
				if more > 0:
					_flutters(hero, goal)
				else:
					shows_bird = false
					puppet.visible = false
					_enter("snuff")
		"snuff", "lower":
			puppet.visible = false
			boot.visible = false
			night.beam = BEAM * (1.0 - ceilf(k * 2.0) / 2.0)
			if over:
				_rest(rest_ms)
		"flits":
			global_position = from.lerp(goal, k)
			sink(-40.0 * sin(PI * k))
			aim = dir8(hero.global_position - global_position)
			if over:
				sink(0.0)
				Bedtime.puff(get_parent(), "step-dust", global_position, 0)
				_enter(then)
		"kneel":
			aim = dir8(hero.global_position - global_position)
			if over:
				Game.shake(1, 200)
				next_at = t
				_enter("reach")
		"reach":
			if more > 0 and t >= next_at:
				more -= 1
				next_at = t + (320 if roused else 400)
				var g := Bedtime.Grab.new()
				g.him = self
				g.tells = 560 if roused else 600
				g.position = _on_floor(hero.global_position + (hero.velocity * 0.26 if roused and more % 2 else Vector2.ZERO))
				get_parent().add_child(g)
				hands.append(g)
			elif more <= 0 and t >= next_at + 700:
				_enter("pull")
		"pull", "settle":
			if over:
				_rest(rest_ms)
		"duck":
			if over:
				_squashes(hero)
		"squash":
			if k < 0.45:                               # it follows him, then it stands
				marker.position = hero.global_position.round()
			if over:
				from = global_position
				goal = _right_there(marker.position)
				aim = dir8(goal - from) if goal.distance_to(from) > 4.0 else aim
				_enter("spring")
		"spring":
			global_position = from.lerp(goal, k)
			sink(-38.0 * sin(PI * minf(1.0, k + 0.08)))
			if over:
				sink(0.0)
				struck = true
				marker.land()
				Bedtime.Shout.boo(get_parent(), global_position)
				Bedtime.Hand.fingers(get_parent(), marker.position)
				Bedtime.puff(get_parent(), "step-dust", global_position, 0)
				aim = dir8(hero.global_position - global_position)
				if marker.holds(hero.global_position):
					var blow := HEAVY.duplicate()
					blow["knockback_px"] = 24
					bites(hero, global_position, "", blow)
				_enter("roar")
		"roar":
			if over:
				if more > 0:
					_squashes(hero)
				else:
					_enter("settle")
		"hush":
			if over:
				_runs_about(hero)
		"shuffle":
			global_position = _run_at(0, k)
			for i in heaps.size():
				heaps[i].global_position = _run_at(i + 1, k)
			if over:
				add_to_group("foe")
				for h in heaps:
					h.lies()
				next_at = t + 200
				tired_at = t + 1500
				_enter("hidden")
		"hidden":
			if t >= next_at:                           # somebody sobs
				next_at = t + 760
				night.ring_at(global_position + Vector2(0, 2), 17.0, Color8(0xCE, 0xEC, 0xFF))
			if t >= tired_at:                          # and the others can't lie still for long
				tired_at = t + (620 if roused else 850)
				for h in heaps:
					if is_instance_valid(h) and h.jumped < 0:
						h.jumps()
						break
			if over:
				_empties_go()
				_took("boo")
				more = 1
				_squashes(hero)
		"found":
			if over:
				_rest(0)
		"hoist":
			aim = dir8(hero.global_position - global_position)
			_shines(hero.global_position)
			night.spread = 0.6
			night.beam = floorf(k * 4.0) / 4.0 * (BEAM + 20.0)
			puppet.what = "guard"
			puppet.least = 0.0
			puppet.visible = k > 0.3
			puppet.at = global_position
			puppet.way = night.beam_way
			puppet.out = 0.0
			puppet.thin = {}
			puppet.turns = {}
			puppet.smear = []
			puppet.grow = lerpf(0.2, 0.9, floorf(k * 6.0) / 6.0)
			if over:
				_looms(hero)
		"looms":
			_guards(ms)
			if over:
				_enter("strikes")
		"strikes":
			_guards(ms)
			if not struck and ms >= FALLS:
				struck = true
				marker.land()
				Game.shake(5 if stroke == "stomp" else 3, 260)
				if stroke == "stomp":
					night.ring_at(goal, 66.0, Bedtime.PALE)
					for p in [Vector2(-40, 8), Vector2(40, 8), Vector2(-22, -14), Vector2(22, -14)]:
						Bedtime.puff(get_parent(), "step-dust", goal + p, 0)
				if marker.holds(hero.global_position):
					bites(hero, goal if stroke == "stomp" else puppet.on("sword", 0.0, 0.0))
			if over:
				boot.visible = false
				puppet.smear = []
				if strokes:
					_looms(hero)
				else:
					_enter("lower")


func _empties_go() -> void:
	for h in heaps:
		if is_instance_valid(h):
			h.goes()
	heaps = []


func _striking() -> bool:
	return state in ["blow", "pat", "snap", "flits", "flies", "spring", "roar", "strikes"]


func _rest(ms: int) -> void:
	_let_go()
	super(ms)


func _let_go() -> void:
	## All that he plays with is gone.
	_empties_go()
	puppet.visible = false
	boot.visible = false
	twin.visible = false
	night.beam = 0.0
	marker.tone = Marker.RED
	hands = hands.filter(func(h): return is_instance_valid(h))
	sink(0.0)
	if not dead:
		add_to_group("foe")


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	if state == "shuffle" or state == "hidden":
		return 4 + ms / Bedtime.STEP % 4
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if state == "shuffle":
		return
	var found := state == "hidden"
	if found:
		dmg *= 2
	elif not dead and night.light_at(global_position):         # the light eats at it
		dmg = roundi(dmg * 1.5)
		Bedtime.Sparks.fly(get_parent(), global_position, 14, 16.0, 60.0)
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if dead:
		return
	if found:
		_empties_go()
		Bedtime.Sparks.fly(get_parent(), global_position, 18, 16.0, 40.0)
		Game.shake(4, 260)
		_enter("found")
		return
	if OWN.has(state):
		var held := maxi(0, stop_until - t)            # a blow stops him, too: then he goes on, and his hands with him
		state_at += held
		told += held
		next_at += held
		tired_at += held
		for h in hands:
			if is_instance_valid(h) and not h is Bedtime.Grab:
				h.born += held


func on_death() -> void:
	super()
	_let_go()
	remove_from_group("foe")
	eyes.shuts()
	for h in hands:
		h.goes()


func _end(hero: Hero) -> void:
	## The dark burns, and it gets day, from him outward. Mother's candles all burn again.
	if anim == "dissolve":
		if not dawned:
			dawned = true
			night.lifts(global_position)
	super(hero)
