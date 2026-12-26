class_name Thornwall
extends Boss
## The Thornwall Sentinel (docs/script/arc-7-you-didnt-ask.md, chapter 19). "A giant guardian of woven thorns, riddled with rot, tears itself out of the wall." It was the gate of Sylvanreach, and it
## has kept everything out, and everything in, for seventy years. What the fight is made of is in wattle.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-thornwall.js):
## The one rule: it pulls at everything, with all its weight, and it can't let go. But what it puts into the ground is rotten there. A blow, and the cane flies back at it; and if there is nothing
## left to pull at, it falls on its back.
## Take Root: its canes come down round Lio and grow in, and then it pulls all of them out again, and whoever stands between it and them goes along.
## None Enter: its wings open, and shut. Only right at its breast is there room. Wait a Bit: the thorns of this one point back, so whoever pulls away is held, and whoever goes back a little is free.
## Over and Under: one that sews, after him, and then the seam is pulled tight. None Leave: they go all over the ground; only where a knot is cut one can stand.
## The Wall Walks (from a little over half on): it goes back to where it belongs, and the wall comes on, step by step. An elf shows him where it is rotten.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [1300, "idle", [0]],                      # a wall, and nobody in it
	"tears": [830, "shut", [5, 5, 5, 4, 3, 1, 0, 0]],
	"enters": [9000, "walk", []],                      # (till it stands in the way)
	"winds": [560, "cast_windup", [0, 1, 2, 3, 3]],
	"throws": [430, "cast", [0, 1, 2, 3, 4]],
	"waits_for_it": [560, "cast", [4]],
	"strains": [1000, "heave", [0, 1, 2, 3, 2, 3, 2, 3, 2, 3, 3, 3]],
	"pulls": [415, "heave", [5, 0, 3, 3, 2]],
	"opens": [800, "shut_windup", [0, 1, 2, 3, 3]],
	"shuts": [332, "shut", [0, 1, 2, 3]],
	"holds": [1700, "shut", [4, 5, 4, 5, 4]],
	"squeezes": [249, "shut", [1, 2, 3]],
	"aims": [650, "cast_windup", [0, 1, 2, 3, 3]],
	"flings": [415, "cast", [0, 1, 2, 3, 4]],          # (till it has him, or sticks)
	"reels": [9000, "heave", []],                      # (till he is there, or free)
	"tugs": [9000, "heave", []],
	"lifts": [500, "plant_windup", [0, 1, 2]],
	"plants": [332, "plant", [0, 1, 2, 3]],
	"weaves": [2500, "dig", []],
	"sews": [400, "dig", []],
	"falls": [415, "fall", [0, 1, 2, 3, 4]],
	"bare": [2600, "bare", []],
	"mends": [415, "mend", [0, 1, 2, 3, 4]],
	"goes": [9000, "walk", []],                        # (till it is where it belongs)
	"stands": [420, "shut_windup", [0, 1, 2]],
	"gate": [9000, "shut", []],
	"presses": [1000, "shut", []],
	"withdraws": [9000, "shut", []],
	"returns": [9000, "walk", []],
	"goes_home": [9000, "walk", []],
	"home": [420, "idle", []],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"root": 1.0, "heave": 0.9, "shut": 1.3, "squeeze": 1.0, "hook": 0.4, "thorn": 0.3, "thrown": 1.1, "net": 1.0, "stitch": 0.6, "seam": 1.0, "step": 0.6, "pressed": 1.2}
const TURNS := [["root", "hook", "net", "stitch", "root"], ["wall", "root", "stitch", "hook", "net", "root"]]                               # in turn; in the second half
const OPEN := {"falls": 1.5, "bare": 1.5, "gate": 0.35, "presses": 0.35, "withdraws": 0.35, "stands": 0.35}                                # so much a blow does then
const SHIELD := 0.35                                   # and so much from outside, when its wings are shut
const HURT := {"snap": 0.018, "net": 0.03, "wall": 0.04}                                                                                   # of its HP: a cane that flies back, the net, the wall
const LIES := {"root": 2600, "hook": 1800, "stitch": 1800, "net": 3000, "wall": 3200}                                                       # ms: so long it lies there then
const GROUND := Wattle.GROUND
const HP := 2100
const LATE := 0.55                                     # of its HP: the second half
const LINE := 128.0                                    # there it stands in the way,
const FROM := Stage.LEFT + 72.0                        # as far as this to either side
const TO := Stage.RIGHT - 72.0
const GAP := 120.0                                     # and here is where it belongs
const STRODE := 2.84                                   # px over the ground: a drawing of its step
const PATIENT := 1100                                  # ms: so long he can stand near it,
const AGAIN := 11500                                   # and so long at least from one time to the next
const REACH := 78.0                                    # px over the ground: as far as its wings get
const INSIDE := 30.0                                   # and so near it they don't
const SWEEP := 1.4                                     # so far to either side (radians)
const CATCHES := 36.0                                  # so near he is there, on its hook
const TEARS := [3, 4]                                  # so many knots
const STITCHES := [7, 9]
const ROOTS := [3, 4]
const EACH := 1000                                     # ms: from one step of the wall to the next,
const SLIDES := 180                                    # so long a step takes,
const STRIDE := 22.0                                   # px: and so long it is
const STRIDES := 7
## Where its hand is, or the middle of both, in px from its feet: x and y for each drawing, for each of its ways (art/src/handdrawn/thornwall/poses.py).
const HANDS := {
	"cast": [[17, -63, 37, -37, 38, -28, 34, -33, 33, -32], [-7, -62, 14, -29, 18, -19, 12, -26, 11, -25], [-27, -67, -17, -29, -13, -18, -17, -26, -18, -26], [-31, -77, -38, -38, -36, -26, -36, -35, -36, -35], [-17, -85, -37, -51, -38, -38, -34, -47, -33, -46], [7, -86, -14, -59, -18, -47, -12, -54, -11, -53], [27, -81, 17, -59, 13, -48, 17, -54, 18, -52], [31, -71, 38, -50, 36, -40, 36, -45, 36, -43]],
	"heave": [[19, -32, 13, -33, 10, -34, 9, -34, 12, -34, 16, -33], [13, -29, 9, -31, 7, -33, 6, -33, 9, -32, 12, -30], [0, -26, 0, -29, 0, -31, 0, -32, 0, -30, 0, -28], [-13, -29, -10, -31, -6, -32, -7, -33, -8, -31, -11, -30], [-17, -34, -12, -34, -8, -35, -8, -35, -10, -34, -14, -34], [-13, -39, -9, -39, -7, -38, -6, -38, -9, -38, -12, -39], [0, -41, 0, -40, 0, -39, 0, -39, 0, -40, 0, -41], [13, -39, 10, -38, 6, -38, 7, -38, 8, -38, 11, -39]],
	"jolt": [[5, -45, 11, -39, 17, -34], [4, -43, 6, -34, 12, -29], [-2, -42, -6, -34, -1, -28], [-8, -44, -14, -37, -14, -30], [-10, -47, -13, -42, -15, -36], [-4, -49, -6, -46, -12, -41], [2, -49, 6, -46, 1, -43], [8, -47, 14, -43, 14, -40]],
	"dig": [[29, -6], [21, 4], [0, 8], [-21, 4], [-29, -6], [-21, -12], [0, -16], [21, -12]],
}

var wall := Wattle.Wall.new()
var guard := Wattle.Guard.new()
var ground := Wattle.Ground.new()
var band := Marker.new()                               # what lies on the other side of the way through
var net: Wattle.Net
var hook: Wattle.Hook
var seam: Array[Wattle.Foot] = []
var turn_i := 0
var late := false
var thrown := 0                                        # so many canes of this throw
var strode := 0.0                                      # px over the ground: its steps go with its way
var fast := false
var jolted := -9999
var near_since := 0
var shut_at := -9999
var in_it := false                                     # he stands at its breast, and it has shut
var bare_ms := 2600
var steps := 0
var why := ""                                          # what it lies there for
var ending := false
var met := Vector2.ZERO                                # where the last blow met it


func _ready() -> void:
	super()
	high = 30.0
	speed = 0.0
	farewell = "Come in"
	lingers = 3.8
	rest_ms = 850
	for p in Wattle.PICTURES:
		pages.append(Game.tex(Wattle.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = Vector2(GAP, Wattle.Wall.HOME + 4)
	marker.tone = Marker.RED
	wall.it = self
	guard.it = self
	guard.wall = wall
	guard.z_index = 1
	band.z_index = -1
	band.visible = false
	for n in [ground, wall, band, guard]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # a road has no columns
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	sprite.visible = false
	shadow.visible = false
	remove_from_group("foe")


# ---- its hands, and what is in them

func hand() -> Vector2:
	var act: String = up[0] if up else "heave"
	var row: Array = HANDS.get(act, HANDS["heave"])[dir]
	var i := clampi(int(up[2]) if up and HANDS.has(act) else 0, 0, row.size() / 2 - 1)
	return global_position + Vector2(row[i * 2], row[i * 2 + 1])


func here() -> bool:
	return not dead and not ending and not state in ["waits", "tears"]


func roots() -> Array:
	## The places where it has something to pull at.
	return get_tree().get_nodes_in_group("roots").filter(func(f: Wattle.Foot) -> bool: return f.rooted())


func cut_one(what: Actor) -> void:
	## Lio has cut one of them.
	if what is Wattle.Foot and what.kind != Wattle.Foot.ROOT:
		for f in get_tree().get_nodes_in_group("roots"):           # a seam is one cane
			f.goes()
		_falls("stitch")
	elif what is Wattle.Hook:
		_falls("hook")
	elif what is Wattle.Knot and is_instance_valid(net) and net.holes.size() >= int(TEARS[int(late)]) and net.gone < 0:
		net.goes(true)
		_loses("net", global_position + Vector2(0, -40))
		_falls("net")


func snaps(at: Vector2) -> void:
	## And here it is, back at the hand that pulled at it.
	_loses("snap", at)
	jolted = Game.now()
	FX.impact(get_parent(), "slash-hit", at)
	Wattle.Bit.burst(get_parent(), at, 5, 0)


func has_him() -> void:
	if state == "flings":
		_enter("reels")
		Game.shake(2, 120)


func stuck() -> void:
	if state == "flings":
		_enter("tugs")


func lets_go() -> void:
	## It pulls, and there is nobody at the other end.
	_loses("snap", hand())
	_falls("hook")


func throws_him(hero: Hero) -> void:
	harms(hero, "thrown", global_position)
	Game.shake(4, 220)
	_enter("pulls")
	struck = true


func through(hero: Hero) -> void:
	## He has gone through where it was rotten: the wall is behind him, and falls.
	if not state in ["gate", "presses"]:
		return
	marker.visible = false
	band.visible = false
	hero.safe_until = maxi(hero.safe_until, Game.now() + 400)
	wall.falls()
	guard.leaps()
	Game.shake(6, 520)
	_loses("wall", global_position + Vector2(0, -40))
	_falls("wall")


# ---- blows

func nearest(at: Vector2) -> Vector2:
	var half := Vector2(box.x / 2.0, 5.0)
	return Vector2(clampf(at.x, global_position.x - half.x, global_position.x + half.x), clampf(at.y, global_position.y - half.y, global_position.y + half.y))


func told_at() -> Vector2:
	return met


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or ending or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"heave": 38, "seam": 24, "shut": 26, "squeeze": 34, "hook": 0, "thorn": 0, "stitch": 12, "step": 6, "pressed": 0}.get(move, 16)
	if move in ["thrown", "net", "seam", "pressed"]:
		blow["toss_px"] = {"thrown": 78.0, "net": 26.0, "seam": 30.0}.get(move, 0.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here():
		return
	met = global_position + Vector2(0, -30)
	var t := maxi(stop_until, Game.now())
	var much := float(OPEN.get(state, 1.0))
	if state in ["holds", "squeezes"]:                 # its wings are shut: he is in there with it, or not
		much = 1.5 if Wattle.far(at, global_position) < INSIDE + 12.0 else SHIELD
	super(clampi(roundi(dmg * much), 1, maxi(1, hp - 1)), at, tier, stun_ms)
	if OWN.has(state) and state_at >= 0:               # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)
	_is_it_over()


func _loses(how: String, where: Vector2) -> void:
	var much := mini(maxi(1, roundi(max_hp * float(HURT[how]))), hp - 1)
	if dead or ending or much < 1:
		return
	met = where + Vector2(0, 24)
	super.take_hit(much, global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 0, "shake_px": 3, "shake_ms": 160})
	_is_it_over()


func _is_it_over() -> void:
	var hero := Lesson.hero_of(self)
	if ending or hp > 1 or hero == null or hero.dead:
		return
	ending = true                                      # it is over; and it goes home
	_clears()
	remove_from_group("foe")
	_enter("goes_home")


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][1])


func _rest(ms: int) -> void:
	marker.visible = false
	band.visible = false
	z_index = 0
	in_it = false
	super(ms)


func _clears() -> void:
	## It lets go of all it has.
	marker.visible = false
	band.visible = false
	z_index = 0
	for f in get_tree().get_nodes_in_group("roots"):
		f.goes()
	seam.clear()
	if is_instance_valid(hook):
		hook.goes()
	if is_instance_valid(net):
		net.goes()
	for a in get_tree().get_nodes_in_group("arrows"):
		a.queue_free()


func _falls(for_: String) -> void:
	if dead or ending:
		return
	_clears()
	why = for_
	bare_ms = int(LIES[for_])
	near_since = Game.now()
	Game.shake(3, 200)
	_enter("falls")


func _next(hero: Hero) -> void:
	if not late and hp <= max_hp * LATE:
		late = true
		turn_i = 0
	if _shuts_out(hero, PATIENT / 2):
		return
	var turns: Array = TURNS[int(late)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	match attack:
		"root":
			thrown = 0
			_enter("winds")
		"hook":
			_aims(hero)
			_enter("aims")
		"stitch", "net":
			seam.clear()
			_enter("lifts")
		"wall":
			_enter("goes")


func _shuts_out(hero: Hero, ms: int) -> bool:
	## He has been standing so near to it for so long.
	var t := Game.now()
	if Wattle.far(hero.global_position, global_position) > REACH - 4.0 or hero.global_position.y < global_position.y - 6.0:
		near_since = t
		return false
	if t - near_since < ms or t - shut_at < AGAIN:
		return false
	shut_at = t
	attack = "shut"
	_face(hero.global_position - global_position)
	marker.fan(global_position, REACH, Vector2.from_angle(aim * PI / 4.0) * GROUND, SWEEP, GROUND.y)
	marker.hole = INSIDE
	_enter("opens")
	Wattle.say(get_parent(), global_position + Vector2(0, -112), "NONE ENTER...", Wattle.ITS, 700)
	return true


func _place(at: Vector2, apart: float) -> Vector2:
	## There, or as near to it as there is room for one more.
	for i in 6:
		at = at.clamp(Wattle.FIELD.position, Wattle.FIELD.end)
		for f: Node2D in get_tree().get_nodes_in_group("roots") + [self]:
			var least := apart if f != self else 22.0     # (at its feet he is not safe)
			var d := Wattle.far(at, f.position)
			if d < least:
				var out := ((at - f.position) / GROUND).normalized() if d > 1.0 else Vector2.DOWN
				at += out * GROUND * (least - d + 1.0)
	return at.clamp(Wattle.FIELD.position, Wattle.FIELD.end)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var long := float(bare_ms if state == "bare" else OWN[state][0])
	var k := clampf(ms / long, 0.0, 1.0)
	var over := ms >= long
	var to := hero.global_position - global_position
	velocity = Vector2.ZERO
	match state:
		"waits":
			if ms > 420 and ms % 130 < 17:             # something stirs in there
				wall.shakes = t
				Game.shake(1, 100)
				Wattle.Bit.burst(get_parent(), Vector2(GAP + randf_range(-30, 30), Wattle.Wall.HOME - 12), 2, 1)
			if over:
				wall.whole = false
				sprite.visible = true
				shadow.visible = true
				guard.now(Wattle.Guard.HOLDS)
				for i in 6:
					Wattle.dust(get_parent(), Vector2(GAP - 45 + i * 18, Wattle.Wall.HOME + 4 + i % 2 * 4))
					Wattle.Bit.burst(get_parent(), Vector2(GAP - 45 + i * 18, Wattle.Wall.HOME - 30), 4, i % 3)
				Game.shake(5, 420)
				Wattle.say(get_parent(), Vector2(GAP, 150), "NONE ENTER...", Wattle.ITS, 900)
				_enter("tears")
		"tears":
			if over:
				add_to_group("foe")
				_enter("enters")
		"enters", "returns":
			_face(to)
			if _goes_to(Vector2(clampf(global_position.x, FROM, TO), LINE), 26.0 if state == "enters" else 60.0):
				guard.now(Wattle.Guard.STANDS)
				_rest(500)
		"winds":
			_face(to)
			if over:
				_throws(hero)
		"throws":
			_face(to)
			if over:
				if thrown < int(ROOTS[int(late)]):
					_throws(hero)
				else:
					_enter("waits_for_it")
		"waits_for_it":
			if over:
				_enter("strains")
		"strains":
			for f in roots():
				f.strains(k)
			if roots().is_empty():                     # it pulls with all its weight, and there is nothing
				_falls("root")
			elif over:
				_enter("pulls")
		"pulls":
			if not struck and ms >= 2 * STEP_MS:
				struck = true
				Game.shake(4, 220)
				for f in roots():
					f.pulled(hero, "heave" if attack == "root" else "seam")
				if attack == "net" and is_instance_valid(net):
					if net.holds(hero.global_position):
						harms(hero, "net", hero.global_position + (hero.global_position - global_position).normalized() * 10.0)
					net.goes()
				seam.clear()
			if over:
				_rest(rest_ms)
		"opens":
			marker.progress = k
			if over:
				_enter("shuts")
		"shuts":
			if not struck and ms >= 2 * STEP_MS:
				struck = true
				marker.land()
				Game.shake(4, 200)
				Wattle.dust(get_parent(), global_position + Vector2.from_angle(dir * PI / 4.0) * GROUND * 46.0)
				if marker.holds(hero.global_position):
					harms(hero, "shut", global_position)
				elif not hero.dead and to.y > 0.0 and Wattle.far(hero.global_position, global_position) <= INSIDE + 2.0:
					in_it = true
					z_index = 1                        # he is behind them
			if over:
				if in_it:
					_enter("holds")
				else:
					_rest(rest_ms)
		"holds":
			if Wattle.far(hero.global_position, global_position) > INSIDE + 8.0:           # he has slipped out
				_rest(rest_ms / 2)
				return
			if ms >= 900:                              # it has noticed
				if not marker.visible:
					marker.mark(global_position, INSIDE + 6.0)
					marker.lean = GROUND.y
				marker.progress = (ms - 900) / (long - 900.0)
			if over:
				_enter("squeezes")
		"squeezes":
			if not struck and ms >= STEP_MS:
				struck = true
				marker.land()
				Game.shake(3, 160)
				if marker.holds(hero.global_position):
					harms(hero, "squeeze", global_position)
			if over:
				_rest(rest_ms)
		"aims":
			if k < 0.5:
				_aims(hero)
			_face(marker.line)
			marker.progress = k
			marker.aims = k < 0.5
			if over:
				marker.land()
				hook = Wattle.Hook.flies(self, global_position + Vector2(0, 2), marker.position + marker.line)
				_enter("flings")
		"flings", "tugs":
			if not is_instance_valid(hook) or hook.way == Wattle.Hook.BACK:
				_rest(rest_ms)
		"reels":
			_face(to)
			if not is_instance_valid(hook):
				_rest(rest_ms)
		"lifts":
			_face(to)
			if over:
				_enter("plants")
		"plants":
			if not struck and ms >= STEP_MS:
				struck = true
				Game.shake(3, 180)
				Wattle.dust(get_parent(), global_position + Vector2.from_angle(dir * PI / 4.0) * GROUND * 26.0)
				Wattle.Bit.burst(get_parent(), global_position + Vector2.from_angle(dir * PI / 4.0) * GROUND * 26.0, 8, 2)
				if attack == "net":
					net = Wattle.Net.grows(self)
					Wattle.say(get_parent(), global_position + Vector2(0, -112), "NONE LEAVE...", Wattle.ITS, 900)
			if over:
				if attack == "net":
					_enter("weaves")
				else:
					_sews(hero)
		"weaves":
			long += 500.0 * int(late)
			if is_instance_valid(net):
				net.fill = clampf((ms - 300.0) / (long - 300.0), 0.0, 1.0)
			if ms >= long:
				_enter("pulls")
		"sews":
			if over:
				if seam.size() < int(STITCHES[int(late)]):
					_sews(hero)
				else:
					_enter("strains")
		"falls":
			if not struck and ms >= 2 * STEP_MS:       # it sits down, hard
				struck = true
				Game.shake(5, 260)
				Wattle.dust(get_parent(), global_position + Vector2(-14, 4))
				Wattle.dust(get_parent(), global_position + Vector2(14, 4))
				Wattle.Bit.burst(get_parent(), global_position + Vector2(0, -20), 9, 0)
			if over:
				_enter("bare")
		"bare":
			if over:
				_enter("mends")
		"mends":
			if over:
				if global_position.y > LINE + 1.0 or global_position.y < LINE - 1.0:
					_enter("returns")
				else:
					_rest(rest_ms / 2)
		"goes":
			_face(Vector2.DOWN)
			if _goes_to(Vector2(GAP, Wattle.Wall.HOME + 4), 52.0) and dir == 2:
				_enter("stands")
				guard.now(Wattle.Guard.HOLDS)
		"stands":
			if over:
				_enter("gate")
				steps = 0
				wall.walks = true
				wall.rots(Wattle.Wall.somewhere(hero.global_position.x))
				Game.shake(4, 260)
				guard.shoots(Vector2(Wattle.Wall.middle(wall.rotten), wall.position.y - 26))
				Wattle.say(get_parent(), Vector2(GAP, wall.position.y + 26), "NONE LEAVE...", Wattle.ITS, 900)
		"gate":
			global_position = Vector2(GAP, wall.position.y + 4)
			var u := float(ms % EACH) / (EACH - SLIDES)
			if hero.dead:
				_enter("withdraws")
			elif u < 1.0 and ms / EACH == steps:
				_marks(wall.position.y + 2, wall.position.y + STRIDE + 5, u)
			elif ms / EACH >= steps:                   # (blows that held it still may have swallowed the moment: then it takes the step now)
				steps += 1
				marker.land()
				band.land()
				wall.steps(STRIDE, SLIDES)
				Game.shake(3, 180)
				for i in 15:
					Wattle.dust(get_parent(), Vector2(Stage.LEFT + 4 + i * 28 + randf_range(-9, 9), wall.position.y + STRIDE + randf_range(-4, 5)), 0, randi() % 130)
				if steps >= STRIDES:
					_enter("presses")
		"presses":
			global_position = Vector2(GAP, wall.position.y + 4)
			if hero.dead:
				_enter("withdraws")
				return
			if ms >= SLIDES:
				_marks(wall.position.y + 2, Stage.FOOT, (ms - SLIDES) / (long - SLIDES))
			if over:
				marker.land()
				band.land()
				Game.shake(6, 420)
				if not wall.opened(hero.global_position.x):
					harms(hero, "pressed", hero.global_position + Vector2(0, -8))
				_enter("withdraws")
		"withdraws":
			wall.walks = false
			if wall.rotten >= 0:
				wall.rots(-1)
			global_position = Vector2(GAP, wall.position.y + 4)
			if ms / 420 >= steps - 1 and not wall.sliding():
				if wall.position.y <= Wattle.Wall.HOME:
					guard.now(Wattle.Guard.STANDS)
					_enter("returns")
				else:
					steps = ms / 420 + 2
					wall.steps(-52.0, 380)
		"goes_home":
			_face(Vector2.DOWN)
			var home := Vector2(GAP, Wattle.Wall.HOME + 4)
			if _goes_to(home, maxf(40.0, global_position.distance_to(home) / maxf(0.2, 2.2 - ms / 1000.0))) and dir == 2:
				_enter("home")
		"home":
			if over:
				speed = 0.0                            # (what it was stays where it is)
				crashed = true
				stop_until = t
				hp = 0
				hp_changed.emit()
				fall()


func _physics_process(dt: float) -> void:
	super(dt)
	if dead or frozen() or ending:
		return
	var hero := Lesson.hero_of(self)
	if hero == null:
		return
	if hero.dead and state == "rest" and (roots() or is_instance_valid(net) or is_instance_valid(hook)):
		_clears()
	if state == "rest" and not hero.dead:
		_keeps(hero, dt)
		_shuts_out(hero, PATIENT)


func _process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if z_index > 0 and hero and not dead:              # (it is drawn over him, though he stands before it: he is inside)
		ghost.visible = true
		for k in ["texture", "hframes", "vframes", "frame", "offset"]:
			ghost.set(k, hero.sprite.get(k))
		ghost.global_position = hero.sprite.global_position


# ---- it stands in the way

func _keeps(hero: Hero, dt: float) -> void:
	## Wherever he goes, there it is, as a goalkeeper: to the side, or backwards, never with its back to him.
	var x := clampf(hero.global_position.x, FROM, TO)
	global_position.y = move_toward(global_position.y, LINE, STALK * dt)
	var off := x - global_position.x
	var goes := absf(off) > (1.0 if anim in ["walk", "side"] else 7.0)
	if goes:
		var by := Vector2(clampf(off, -STALK * dt, STALK * dt), 0)
		global_position += by
		fast = false
		_strides(by)
	elif anim != "idle" and _stood():
		play("idle")


func _goes_to(to: Vector2, px: float) -> bool:
	var was_ := global_position
	global_position = global_position.move_toward(to, px * get_physics_process_delta_time())
	fast = px > 30.0
	_strides(global_position - was_)
	if global_position.distance_to(to) >= 0.5:
		return false
	global_position = to
	return true


func _strides(by: Vector2) -> void:
	var over := by / GROUND
	var ahead := Vector2.from_angle(dir * PI / 4.0)
	var fore := over.dot(ahead)
	var aside := over.dot(ahead.orthogonal())          # (its right)
	var act := "walk" if absf(fore) >= absf(aside) else "side"
	if anim != act and _stood():
		play(act)
	strode += fore if anim == "walk" else aside


func _drawing(loop: bool) -> int:
	if dead:
		return super(loop)
	if anim in ["walk", "side"]:
		var f := floori(strode / STRODE)
		return posmod(f - (posmod(f, 2) if fast else 0), 8)
	if not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if state in ["gate", "presses", "withdraws"]:      # it is a gate, and shut
		return mini(3, ms / STEP_MS) if state == "gate" and ms < 4 * STEP_MS else 4 + Game.now() / 420 % 2
	var shown: Array = OWN[state][2]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / float(OWN[state][0]) * shown.size()), 0, shown.size() - 1)]


func _frame(loop: bool) -> void:
	var ms := Game.now() - jolted
	if not dead and ms < 3 * STEP_MS and state in ["rest", "throws", "waits_for_it", "strains", "pulls"]:
		_show("jolt", ms / STEP_MS)                    # what flew back has met it
	else:
		super(loop)


func _striking() -> bool:
	return state in ["pulls", "shuts", "squeezes", "falls", "mends", "goes", "stands", "gate", "presses", "withdraws", "returns"] or ending


func _marks(y0: float, y1: float, k: float) -> void:
	## All that the wall is about to walk over; not where it is open.
	var gap := Wattle.Wall.middle(wall.rotten) if wall.rotten >= 0 and wall.sections[wall.rotten] == Wattle.Wall.OPENED else Stage.RIGHT + Wattle.Wall.THROUGH
	var y := (y0 + y1) / 2.0
	marker.mark(Vector2(Stage.LEFT, y), (y1 - y0) / 2.0, Vector2(gap - Wattle.Wall.THROUGH - Stage.LEFT, 0))
	marker.lean = 1.0
	marker.progress = k
	band.visible = false
	if gap < Stage.RIGHT:
		band.mark(Vector2(gap + Wattle.Wall.THROUGH, y), (y1 - y0) / 2.0, Vector2(Stage.RIGHT - gap - Wattle.Wall.THROUGH, 0))
		band.lean = 1.0
		band.progress = k


# ---- its canes

func _throws(hero: Hero) -> void:
	_enter("throws")
	thrown += 1
	Wattle.Foot.grows(self, _place(hero.global_position + (hero.velocity * 0.5 if thrown % 2 == 0 else Vector2.ZERO), 34.0))


func _sews(hero: Hero) -> void:
	## Up out of the ground, and down into it again, and always after him.
	_enter("sews")
	var last: Wattle.Foot = seam.back() if seam else null
	var from := last.position if last else global_position
	var most := Vector2(42, 32) if last else Vector2(180, 116)
	var to := (hero.global_position + hero.velocity * 0.34 - from) / most
	if to.length() < 0.6:
		to = (to.normalized() if to.length() > 0.05 else Vector2.DOWN) * 0.6
	var at := (from + to.limit_length(1.0) * most).clamp(Wattle.FIELD.position, Wattle.FIELD.end)
	var f := Wattle.Foot.grows(self, at, Wattle.Foot.UNDER if seam.size() % 2 == 0 else Wattle.Foot.OVER, last)
	if last == null:                                   # (it has a way to go)
		f.comes = 700 + int(maxf(0.0, from.distance_to(at) - 120.0) * 4.0)
		state_at += f.comes - 420
	seam.append(f)


func _aims(hero: Hero) -> void:
	## Through him, and on, as far as there is room.
	var from := global_position + Vector2(0, 2)
	var u := ((hero.global_position - from) / GROUND).normalized()
	if u == Vector2.ZERO:
		u = Vector2.DOWN
	var goal := from
	for i in range(1, 80):
		var p := from + u * GROUND * i * 4.0
		if not Rect2(Stage.LEFT + 12, 98, 376, 198).has_point(p) or i * 4.0 > Wattle.far(from, hero.global_position) + 60.0:
			break
		goal = p
	marker.mark(from, Wattle.Hook.LANE, goal - from)
	marker.lean = GROUND.y


# ---- the end

func _free_it(hero: Hero) -> void:
	## The gate of Sylvanreach, open. The wall is in flower.
	super(hero)
	var t := Game.now()
	wall.flowers_at = t
	ground.spreads = t
	guard.now(Wattle.Guard.BOWS)
	for i in 44:
		get_tree().create_timer(0.3 + i * 0.07).timeout.connect(func() -> void:
			if is_instance_valid(guard):
				Wattle.Petal.falls(guard.get_parent(), Vector2(randf_range(Stage.LEFT - 60, Stage.RIGHT + 60), randf_range(20, 84))))
	for b in [[1.0, Vector2(-60, -84), Vector2(63, 62), 0], [1.35, Vector2(300, -84), Vector2(177, 62), 6], [1.7, Vector2(-96, -72), Vector2(44, 15), 11]]:
		get_tree().create_timer(b[0]).timeout.connect(func() -> void:
			if is_instance_valid(guard):
				Wattle.Bird.comes(guard.get_parent(), b[1], b[2], b[3]))
	get_tree().create_timer(1.3).timeout.connect(func() -> void:
		if is_instance_valid(guard):
			Wattle.say(guard.get_parent(), Vector2(GAP, 62), "COME IN.", Wattle.THE_WOODS, 1500))
