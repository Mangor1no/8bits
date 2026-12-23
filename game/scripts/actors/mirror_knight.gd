class_name MirrorKnight
extends Boss
## The Mirror Knight, Lio's own reflection in the statue's armour (docs/script/arc-2-which-one-is-you.md, chapter 5): he fights as
## Lio does, only too well. The numbers are the preview page's (page/js/boss-data.js):
## Statue Slash: up close, a cut from one side and the next from the other, a step with each.
## Mirror Step: he turns to light and comes down, blade first, where Lio stood; then again, from the other side of him.
## Mirror Dance: he stands across the floor from Lio and moves as he does, a gold thread between the two; then he cuts along it.
## Mirror Shield: from the front hardly a blow gets through. His back is open.
## Reflection: he strikes his mirror, and a ring of light rolls out from it.
## At half his HP the smile cracks: the Reflection comes, and from then on it is three cuts and three steps.

## The states of his moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over
## that time (none: it loops, or has a way of its own).
const OWN := {
	"draw": [650, 480, "slash_windup", [0, 1, 2, 3]],
	"cut": [332, 332, "slash", [0, 1, 2, 3]],
	"through": [166, 166, "slash", [4, 5]],
	"salute": [560, 360, "blink_windup", [0, 1, 2, 3]],
	"fall": [415, 415, "blink", [0, 1, 2, 3, 4]],
	"hop": [166, 166, "blink_windup", [2, 3]],
	"rise": [83, 83, "blink", [5]],
	"appear": [249, 249, "blink_windup", [3, 2, 1]],
	"dance": [2400, 2000, "idle", []],
	"aim": [520, 480, "lunge_windup", [0, 1, 2, 3]],
	"lunge": [332, 332, "lunge", [0, 1, 2, 3]],
	"halt": [249, 249, "lunge", [4, 5, 5]],
	"guard": [2600, 2200, "guard", []],
	"lift": [650, 500, "reflect_windup", [0, 1, 2, 3]],
	"ring": [498, 498, "reflect", [0, 1, 2, 3, 4, 5]],
}
const HITS := 249                                      # ms into a strike: its fourth drawing
const EVERY := {"blink": [4500, 3500], "dance": [7000, 5500], "guard": [7000, 5500], "ring": [7000, 7000]}
const HARM := {"slash": 1.0, "blink": 0.9, "dance": 1.15, "ring": 1.0}
const TREAD := 36.0                                    # px/s: his walk's planted feet are drawn to hold the ground at this,
const RUN := 78.0                                      # and his run's at this: as fast as Lio
const NEAR := Vector2(46, 30)                          # px: he cuts from no further off than this, across the screen and up or down it
const SWEEP := 54.0                                    # the cut: as far as the blade is drawn to reach,
const HALF := deg_to_rad(62)                           # and so far to either side
const STEP := 14.0                                     # he comes as much nearer with each
const SPOT := 22.0                                     # the ring where he comes down, his point in the middle of it:
const POINT := [Vector2(56, -1), Vector2(42, 13), Vector2(3, 19), Vector2(-37, 15), Vector2(-56, 1), Vector2(-42, -13),
	Vector2(-3, -19), Vector2(37, -15)]                # so far from his feet, in each view
const LINE := 8.0                                      # half as wide as the way he cuts through
const TIP := Vector2(56, 21)                           # and his point is so far ahead of him, across the screen and up or down it
const LUNGE := 190.0                                   # so far at most,
const PAST := 30.0                                     # and no further than this past him
const FRONT := deg_to_rad(80)                          # what the mirror covers, to either side
const ROOM := [26.0, 46.0, 26.0, 18.0]                 # px: his feet stay so far off the arena's left, top, right and lower edge
const GONE := 3                                        # the drawing of his end in which he goes to pieces,
const SPARKS := 6                                      # and from which the sparks go to Lio

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var from := Vector2.ZERO                               # a step, or a lunge: from here
var goal := Vector2.ZERO                               # to there
var more := 0                                          # cuts, or steps through the mirror, still to come
var told := 0                                          # since when the ground shows where it will hit,
var tells := 1                                         # and how long until it does
var reached := 0.0                                     # how far along its line his point has come
var tie: Tie
var sparks: Sparks
var spent := false                                     # they have set off


func _ready() -> void:
	super()
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = NEAR
	rest_ms = 750
	for k in ["flare-hit", "smash-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	var t := Game.now()
	again = {"blink": t + 2500, "dance": t + 5000, "guard": t + 7000, "ring": t}       # it begins with what is easy to read


func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	attack = move
	struck = false
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func _gait(far: float) -> bool:
	var runs: bool = far > FAR[1 if anim == "run" else 0]
	speed = RUN if runs else TREAD
	play("run" if runs else "walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the smile cracks
		roused = true
		rest_ms = 500
		Game.shake(3, 250)
		_lift()
		return
	var to := hero.global_position - global_position
	var may := ["slash", "slash", "slash"] if (to / reach).length() <= 1.0 else ["", ""]
	if _can("blink"):
		may += ["blink", "blink"]
	if _can("dance"):
		may += ["dance", "dance"]
	if _can("guard") and to.length() < 96.0:
		may.append("guard")
	if roused and _can("ring") and to.length() < 120.0:
		may += ["ring", "ring"]
	match may.pick_random():
		"slash":
			_draw_blade(hero)
		"blink":
			_blink(hero)
		"dance":
			_dance()
		"guard":
			_raise(hero)
		"ring":
			_lift()
		_:
			super(hero)


func _windup(hero: Hero) -> void:
	_draw_blade(hero)


func _enter(next: String, act := "") -> void:
	state = next
	state_at = Game.now()
	anim = ""
	play(act if act else OWN[next][2])


func _tell(ms: int) -> void:
	told = Game.now()
	tells = ms


func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


func _draw_blade(hero: Hero) -> void:
	attack = "slash"
	more = 3 if roused else 2
	_aim_cut(hero)
	_enter("draw")
	_tell(_long("draw") + HITS)


func _aim_cut(hero: Hero) -> void:
	## Towards him, and a step nearer; what the blade will sweep from there is on the ground.
	struck = false
	var to := hero.global_position - global_position
	aim = dir8(to / reach)
	from = global_position
	var wall := move_and_collide(to.limit_length(clampf(to.length() - 24.0, 0.0, STEP)), true)
	goal = (from + (wall.get_travel() if wall else to.limit_length(clampf(to.length() - 24.0, 0.0, STEP)))).clamp(_room().position, _room().end)
	marker.fan(goal, SWEEP, Vector2.from_angle(aim * PI / 4.0), HALF)


func _blink(hero: Hero) -> void:
	_took("blink")
	more = 3 if roused else 2
	_mark_spot(hero, dir8(hero.global_position - global_position))
	_enter("salute")
	_tell(_long("salute") + HITS)


func _mark_spot(hero: Hero, facing: int) -> void:
	## Where Lio stands now his point will come down, and he behind it, facing this way or, where there is no room for that, the
	## nearest to it. (Not from below: he would hide him.)
	struck = false
	var at := hero.global_position
	aim = facing
	goal = (at - POINT[facing]).clamp(_room().position, _room().end)
	for turn in [0, 1, -1, 2, -2, 3, -3, 4]:
		var d := posmod(facing + turn, 8)
		if d != 6 and _room().has_point(at - POINT[d]) and not _shut(at - POINT[d]):
			aim = d
			goal = at - POINT[d]
			break
	marker.mark(goal + POINT[aim], SPOT)


func _step_through(next: String) -> void:
	## All light by now, he is gone from here, and there already.
	FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -26))
	global_position = goal
	dir = aim
	_enter(next)


func _dance() -> void:
	_took("dance")
	marker.visible = false
	_enter("salute")


func _across(hero: Hero) -> Vector2:
	## Where Lio's reflection stands: across the middle of the floor.
	var room := _room()
	return (room.position + room.end - hero.global_position).clamp(room.position, room.end)


func _aim_line(hero: Hero) -> void:
	struck = false
	reached = 0.0
	var to := hero.global_position - global_position
	var way := to.normalized() if to else Vector2.from_angle(dir * PI / 4.0)
	var on := way * minf(LUNGE, to.length() + PAST)
	var wall := move_and_collide(on, true)             # no further than the first wall or column
	from = global_position
	goal = from + (wall.get_travel() if wall else on)
	aim = dir8(way)
	marker.mark(from, LINE, goal - from + way * _tip(way))
	_enter("aim")
	_tell(_long("aim") + 83)


func _tip(way: Vector2) -> float:
	return (way * TIP).length()


func _raise(hero: Hero) -> void:
	_took("guard")
	marker.visible = false
	aim = dir8(hero.global_position - global_position)
	_enter("guard")


func _lift() -> void:
	_took("ring")
	marker.mark(global_position, 30.0)
	_enter("lift")
	_tell(_long("lift") + HITS)


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	var ms := t - state_at
	var k := minf(1.0, float(ms) / _long(state))
	var over := k >= 1.0
	if marker.landed_at < 0:
		marker.progress = clampf(float(t - told) / tells, 0.0, 1.0)
	match state:
		"draw":
			if over:
				more -= 1
				_enter("cut")
		"cut":
			global_position = from.lerp(goal, minf(1.0, ms / 166.0))
			if not struck and ms >= HITS:
				_land(hero, _harm())
			if over:
				if more:
					_aim_cut(hero)
					_tell(_long("through") + HITS)
				_enter("through", anim)
		"through":
			if over and more:
				more -= 1
				_enter("cut", "slash" if anim == "back" else "back")
			elif over:
				_rest(rest_ms)
		"salute", "hop":
			if over and attack == "dance":
				goal = _across(hero)
				if _shut(goal):
					goal = global_position
				aim = dir8(hero.global_position - goal)
				_step_through("appear")
			elif over:
				more -= 1
				_step_through("fall")
		"fall":
			if not struck and ms >= HITS:
				Game.shake(2, 120)
				FX.impact(get_parent(), "smash-hit", marker.position + Vector2(0, -4))
				_land(hero, _harm())
			if over and more:                          # again, and from the other side of him
				_mark_spot(hero, posmod(aim + 4, 8))
				_enter("hop")
				_tell(_long("hop") + HITS)
			elif over:
				_enter("rise")
		"rise":
			if over and roused:
				_draw_blade(hero)
			elif over:
				_rest(rest_ms)
		"appear":
			if over:
				tie = Tie.new()
				tie.him = self
				tie.hero = hero
				get_parent().add_child(tie)
				_enter("dance")
		"dance":
			_mirror(hero)
			tie.tight = k
			if over:
				_untie()
				_aim_line(hero)
		"aim":
			if over:
				marker.land()
				_dust(-10.0)
				_enter("lunge")
		"lunge":
			global_position = from.lerp(goal, 0.92 * clampf((ms - 60) / 240.0, 0.0, 1.0))
			_runs_through(hero)
			if over:
				_dust(8.0)
				_enter("halt")
		"halt":
			global_position = from.lerp(goal, 1.0 - 0.08 * (1.0 - k) * (1.0 - k))
			if over:
				_rest(rest_ms)
		"guard":
			if over and roused and _can("ring"):
				_lift()
			elif over:
				_rest(200)
		"lift":
			if over:
				_enter("ring")
		"ring":
			if not struck and ms >= HITS:
				struck = true
				marker.land()
				Game.shake(3, 200)
				var ring := Wave.new()
				ring.harm = _harm()
				ring.position = global_position
				get_parent().add_child(ring)
			if over:
				_rest(rest_ms)


func _mirror(hero: Hero) -> void:
	## As Lio moves, so does he, across the middle from him: his steps, the other way round.
	var way := _across(hero) - global_position
	var runs := way.length() > (3.0 if anim == "run" else 6.0) and not _shut(global_position + way.normalized() * 3.0)
	if _stood() and runs != (anim == "run"):
		play("run" if runs else "idle")
	if anim == "run":
		velocity = way.limit_length(1.0) * RUN
		_face(way)
	else:
		_face(hero.global_position - global_position)


func _runs_through(hero: Hero) -> void:
	## His point has come to Lio, or gone by him, since the last look.
	var way := (goal - from).normalized()
	var before := reached
	reached = (global_position - from).length() + _tip(way)
	var his := (hero.global_position - from).dot(way)
	if struck or his < before - 4.0 or his > reached or not marker.holds(hero.global_position):
		return
	struck = true
	var aside := 1.0 if way.cross(hero.global_position - from) >= 0.0 else -1.0
	var blow := HEAVY.duplicate()                      # he is thrown off the line
	blow["knockback_px"] = 18
	hero.take_hit(_harm(), hero.global_position - way.rotated(aside * deg_to_rad(75)) * 10.0, blow, 0)


func _harm() -> int:
	return roundi(damage * float(HARM[attack]))


func _dust(ahead: float) -> void:
	FX.impact(get_parent(), "step-dust", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * ahead, 0)


func _striking() -> bool:
	return state in ["cut", "through", "hop", "fall", "rise", "appear", "lunge", "halt", "ring"]


func _rest(ms: int) -> void:
	_untie()
	super(ms)


func _untie() -> void:
	if tie:
		tie.queue_free()
		tie = null


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if state == "guard":                               # he raises it, then holds it, breathing
		var i := maxi(0, ms) / 167
		return i if i < 2 else 2 + (i - 2) % 4
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if state == "guard" and absf(angle_difference(dir * PI / 4.0, (at - global_position).angle())) < FRONT and not dead:
		dmg = maxi(1, dmg / 10)
		FX.impact(get_parent(), "smash-hit", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(18, 7) + Vector2(0, -26))
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		var held := maxi(0, stop_until - t)            # a blow stops him, too: then he goes on
		state_at += held
		told += held


func on_death() -> void:
	super()
	_untie()
	for w in get_tree().get_nodes_in_group("waves"):
		w.queue_free()


func _end(hero: Hero) -> void:
	## He was only ever a reflection: he goes to pieces, nobody is left standing there, and the sparks go to Lio.
	if anim == "dissolve":
		var i := anim_time() / int(info["anims"]["dissolve"][2])
		shadow.visible = i < GONE
		sprite.visible = i < int(info["anims"]["dissolve"][1])
		if i >= SPARKS and not spent and hero:
			spent = true
			sparks = Sparks.new()
			sparks.to = hero
			sparks.position = global_position
			get_parent().add_child(sparks)
		if is_instance_valid(sparks) and not sparks.over():
			_frame(false)
			return
	super(hero)


class Tie extends Node2D:
	## The gold thread between him and Lio while he dances: dotted, then whole, with lights running along it both ways and a knot in
	## the middle.
	const GOLD := Color8(0xFF, 0xD4, 0x5A)
	const LIGHT := Color8(0xFF, 0xF6, 0xDC)
	const RUNS_MS := 700.0

	var him: Actor
	var hero: Actor
	var tight := 0.0

	func _init() -> void:
		z_index = 1

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		var a := him.global_position + Vector2(0, -22)
		var b := hero.global_position + Vector2(0, -12)
		var n := int(a.distance_to(b))
		for i in range(12, n - 7):                     # (not over their faces)
			if tight > 0.6 or i % 4 < 2:
				draw_rect(Rect2(a.lerp(b, float(i) / n).round(), Vector2.ONE), GOLD)
		for i in 3:
			var k := fposmod(Game.now() / RUNS_MS + i / 3.0, 1.0)
			for p: Vector2 in [a.lerp(b, k), b.lerp(a, k)]:
				if p.distance_to(a) > 12.0 and p.distance_to(b) > 8.0:
					draw_rect(Rect2(p.round() - Vector2.ONE, Vector2(2, 2)), LIGHT)
		var mid := a.lerp(b, 0.5).round()
		for y in range(-2, 3):
			draw_rect(Rect2(mid + Vector2(absi(y) - 2, y), Vector2(5 - 2 * absi(y), 1)), LIGHT if absi(y) < 2 else GOLD)


class Wave extends Node2D:
	## The ring of light from his mirror: it rolls out over the ground, bright in front and breaking up behind, and hits who does not
	## step through it.
	const FROM := 16.0
	const TO := 130.0
	const MS := 1100.0
	const HALF := 7.0
	const TONES := [[3.0, Color8(0xFF, 0xF6, 0xDC)], [1.0, Color8(0xFF, 0xD4, 0x5A)], [-1.0, Color8(0xCC, 0x90, 0x4A)]]        # how far ahead of its middle each begins

	var harm := 10
	var born := Game.now()
	var hit := false

	func _init() -> void:
		z_index = -1
		add_to_group("waves")

	func radius() -> float:
		return lerpf(FROM, TO, (Game.now() - born) / MS)

	func _physics_process(_dt: float) -> void:
		if Game.now() - born >= MS:
			queue_free()
			return
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and not hit:
			var far := ((hero.global_position - global_position) / Vector2(1, Marker.FLAT_RING)).length()
			if absf(far - radius()) <= HALF:
				var had := hero.hp
				hero.take_hit(harm, global_position, HEAVY, 0)
				hit = hero.hp < had
		queue_redraw()

	func _draw() -> void:
		var floor_ := Rect2(4, 34, 232, 268)           # not up the wall
		for tone: Array in TONES:
			_band(radius() + tone[0], 2.0, tone[1], floor_, 0)
		_band(radius() - 5.0, 1.0, TONES[1][1], floor_, 5)
		_band(radius() - 8.0, 1.0, TONES[2][1], floor_, 9)

	func _band(r: float, thick: float, tone: Color, floor_: Rect2, gaps: int) -> void:
		## A ring as flat as the ground, row by row; with gaps, only one pixel in so many of it.
		var flat := Marker.FLAT_RING
		for y in range(-int(r * flat), int(r * flat) + 1):
			var out := roundf(sqrt(maxf(0.0, r * r - pow(y / flat, 2))))
			var in_ := roundf(sqrt(maxf(0.0, pow(r - thick, 2) - pow(y / flat, 2))))
			for side: float in [-1.0, 1.0]:
				if gaps and posmod(y * 7 + int(side), gaps) != 0:
					continue
				var bit := Rect2(in_ if side > 0.0 else -out, y, maxf(1.0, out - in_), 1).intersection(Rect2(floor_.position - position, floor_.size))
				if bit.size.x > 0.0 and bit.size.y > 0.0:
					draw_rect(bit, tone)


class Sparks extends Node2D:
	## What is left of him: gold sparks. They go to Lio, sink into his hands, and fade.
	const N := 18
	const FLIES := 640.0
	const LAG := 26
	const TONES := [Color8(0xFF, 0xF6, 0xDC), Color8(0xFF, 0xD4, 0x5A), Color8(0xCC, 0x90, 0x4A)]

	var to: Actor
	var born := Game.now()
	var at: Array[Vector2] = []

	func _ready() -> void:
		z_index = 40
		for i in N:
			at.append(Vector2(randf_range(-30, 30), randf_range(-52, 2)))

	func over() -> bool:
		return Game.now() - born > FLIES + N * LAG + 250

	func _process(_dt: float) -> void:
		if over():
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var hands := to.global_position + Vector2(0, -11) - global_position
		var sunk := 0
		for i in N:
			var k := (Game.now() - born - i * LAG) / FLIES
			if k >= 1.0:
				sunk += 1
				continue
			for tail in [2, 1, 0]:                     # each with the end of its path behind it
				var u := clampf(k - tail * 0.045, 0.0, 1.0)
				u = u * u * (3.0 - 2.0 * u)
				var p := at[i].lerp(hands, u) + Vector2(sin(i * 2.4) * 16.0, -14.0 - i % 5 * 4.0) * sin(PI * u)
				draw_rect(Rect2(p.round(), Vector2.ONE * (1 if tail else 2)), TONES[tail])
		var r := 0 if sunk == 0 or over() else 1 + (Game.now() / 83) % 3                                       # his hands shine as they sink in
		for i in range(-r, r + 1):
			for q in [Vector2(i, 0), Vector2(0, i)]:
				draw_rect(Rect2((hands + q).round(), Vector2.ONE), TONES[0] if absi(i) < 2 else TONES[1])
