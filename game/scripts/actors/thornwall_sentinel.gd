class_name Thornwall
extends Boss
## The Thornwall Sentinel (docs/script/arc-7-you-didnt-ask.md, chapter 19). "A giant guardian of woven thorns, riddled with rot, tears itself out of the wall." It was the gate of Sylvanreach, and it
## has kept everything out, and everything in, for seventy years. What the fight is made of is in wattle.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-thornwall.js):
## The one rule: it pulls at everything, with all its weight, and it can't let go. But what it puts into the ground is rotten there. A blow, and the cane flies back at it; and if there is nothing
## left to pull at, it falls on its back.
## Knock, Knock: for seventy years nobody has knocked, so now the gate does it itself. One wing comes down on him, and at once the other one, and then both; thorns shoot up all round. Every second
## blow leaves a cane rooted there. Then it leaps back to where it stands in the way, and pulls all of them out again, and whoever stands between it and them goes along.
## None Enter: its wings open, and shut, and a hedge of thorns shoots up before them. Only right at its breast is there room. Wait a Bit: three hooks at once, later five. Their thorns point back, so
## whoever pulls away is held, and whoever goes back a little is free; and those that missed it tears out of the ground again.
## Over and Under: one that sews, after him, later two, and then the seam is pulled tight. None Leave: they go all over the ground, and it hauls them in; only where a knot is cut one can stand.
## The Wall Walks (from a little over half on): it goes back to where it belongs, and the wall comes on, step by step, and canes shoot out from under it. An elf shows him where it is rotten.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [700, "idle", [0]],                       # a wall, and nobody in it
	"tears": [830, "shut", [5, 5, 5, 4, 3, 1, 0, 0]],
	"enters": [9000, "walk", []],                      # (till it stands in the way)
	"raises": [520, "slam_windup", [0, 1, 1, 2, 2]],   # (one hand, and then the other: play)
	"knocks": [332, "slam", [0, 0, 1, 2]],
	"more": [250, "slam_windup", [1, 2]],
	"knocked": [498, "slam", [0, 0, 1, 2, 2, 3]],
	"rears": [610, "plant_windup", [0, 1, 1, 2, 2]],
	"crashes": [415, "plant", [0, 1, 2, 2, 3]],
	"leaps": [400, "plant_windup", [0, 1, 1, 2]],
	"strains": [800, "heave", [0, 1, 2, 3, 2, 3, 2, 3, 3, 3]],
	"pulls": [415, "heave", [5, 0, 3, 3, 2]],
	"hauls": [760, "heave", [0, 1, 2, 3, 2, 3, 2, 3, 3]],
	"opens": [880, "shut_windup", [0, 1, 2, 3, 3]],
	"again": [560, "shut_windup", [1, 2, 3, 3]],
	"shuts": [332, "shut", [0, 1, 2, 3]],
	"holds": [1350, "shut", [4, 5, 4, 5, 4]],
	"squeezes": [249, "shut", [1, 2, 3]],
	"aims": [670, "cast_windup", [0, 1, 2, 3, 3]],
	"flings": [415, "cast", [0, 1, 2, 3, 4]],          # (till it has him, or they all stick)
	"reels": [9000, "heave", []],                      # (till he is there, or free)
	"tugs": [9000, "heave", []],
	"lifts": [500, "plant_windup", [0, 1, 2]],
	"plants": [332, "plant", [0, 1, 2, 3]],
	"weaves": [1940, "dig", []],
	"sews": [360, "dig", []],
	"falls": [415, "fall", [0, 1, 2, 3, 4]],
	"bare": [2100, "bare", []],
	"mends": [415, "mend", [0, 1, 2, 3, 4]],
	"goes": [9000, "walk", []],                        # (till it is where it belongs)
	"stands": [420, "shut_windup", [0, 1, 2]],
	"gate": [9000, "shut", []],
	"presses": [880, "shut", []],
	"withdraws": [9000, "shut", []],
	"returns": [9000, "walk", []],
	"goes_home": [9000, "walk", []],
	"home": [420, "idle", []],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"root": 0.85, "both": 1.15, "plant": 0.85, "heave": 0.8, "shut": 1.1, "squeeze": 1.0, "hook": 0.4, "thorn": 0.3, "thrown": 1.0, "tears": 0.8, "net": 0.8, "stitch": 0.53, "seam": 0.8, "step": 0.6, "spear": 0.67, "pressed": 1.2}
const TURNS := [["root", "hook", "net", "stitch", "root"], ["wall", "root", "stitch", "hook", "net", "root"]]                               # in turn; in the second half
const OPEN := {"falls": 1.5, "bare": 1.5, "gate": 0.35, "presses": 0.35, "withdraws": 0.35, "stands": 0.35}                                # so much a blow does then
const SHIELD := 0.35                                   # and so much from outside, when its wings are shut
const HURT := {"snap": 0.018, "net": 0.03, "wall": 0.04}                                                                                   # of its HP: a cane that flies back, the net, the wall
const LIES := {"root": 1770, "hook": 1350, "stitch": 1350, "net": 1770, "wall": 2100}                                                       # ms: so long it lies there then,
const WAKES := 640                                     # and so long before it is up again one sees it
const GROUND := Wattle.GROUND
const HP := 2100
const LATE := 0.55                                     # of its HP: the second half
const LINE := 128.0                                    # there it stands in the way,
const FROM := Stage.LEFT + 72.0                        # as far as this to either side
const TO := Stage.RIGHT - 72.0
const GAP := 120.0                                     # and here is where it belongs
const STRODE := 2.84                                   # px over the ground: a drawing of its step
const KEEPS := 59.0                                    # px a second: to the side, as he goes
const KNOCKS_IN := Rect2(Stage.LEFT + 40, 112, Stage.BROAD - 80, 172)  # there it can stand when it knocks
const PAIRS := [2, 3]                                  # so often it knocks, always twice:
const RING := 52.0                                     # px over the ground: as far round as its one hand is felt,
const BOTH := 92.0                                     # and both,
const PLANT := 60.0                                    # and both as it digs in, or gets up
const HOP := 64.0                                      # so far it hops,
const ARM := 44.0                                      # so far before it its hand comes down,
const FRONT := 26.0                                    # and both
const LANDS := 166                                     # ms: from up there to the ground
const PATIENT := 760                                   # ms: so long he can stand near it,
const AGAIN := 6700                                    # and so long at least from one time to the next
const NEARS := 74.0                                    # px over the ground: near it,
const REACH := 128.0                                   # as far as what shoots up before its wings gets,
const INSIDE := 30.0                                   # and so near it they don't
const SWEEP := 1.4                                     # so far to either side (radians)
const SHUTS := [1, 2]                                  # so often, one step after him each time
const NOTICES := 590                                   # ms: so long till it notices him at its breast
const CATCHES := 36.0                                  # so near he is there, on its hook
const PRONGS := [[0, -34, 34], [0, -34, 34, -68, 68]]  # degrees: its hooks, all at once
const STICKS := 470                                    # ms: then one sees that it tears them out,
const TEARS_OUT := 1040                                # and then it does
const TEARS := [4, 5]                                  # so many knots
const HAULS := [2, 3]                                  # and so often it hauls the net in
const STITCHES := [9, 14]                              # (in the second half with two threads)
const EACH := 910                                      # ms: from one step of the wall to the next,
const SLIDES := 180                                    # so long a step takes,
const STRIDE := 26.0                                   # px: and so long it is
const STRIDES := 6
const SPEAR := 24.0                                    # half as broad as a cane that shoots out from under the wall
## Where its hand is, or the middle of both, in px from its feet: x and y for each drawing, for each of its ways (art/src/handdrawn/thornwall/poses.py).
const HANDS := {
	"cast": [[17, -63, 37, -37, 38, -28, 34, -33, 33, -32], [-7, -62, 14, -29, 18, -19, 12, -26, 11, -25], [-27, -67, -17, -29, -13, -18, -17, -26, -18, -26], [-31, -77, -38, -38, -36, -26, -36, -35, -36, -35], [-17, -85, -37, -51, -38, -38, -34, -47, -33, -46], [7, -86, -14, -59, -18, -47, -12, -54, -11, -53], [27, -81, 17, -59, 13, -48, 17, -54, 18, -52], [31, -71, 38, -50, 36, -40, 36, -45, 36, -43]],
	"heave": [[19, -32, 13, -33, 10, -34, 9, -34, 12, -34, 16, -33], [13, -29, 9, -31, 7, -33, 6, -33, 9, -32, 12, -30], [0, -26, 0, -29, 0, -31, 0, -32, 0, -30, 0, -28], [-13, -29, -10, -31, -6, -32, -7, -33, -8, -31, -11, -30], [-17, -34, -12, -34, -8, -35, -8, -35, -10, -34, -14, -34], [-13, -39, -9, -39, -7, -38, -6, -38, -9, -38, -12, -39], [0, -41, 0, -40, 0, -39, 0, -39, 0, -40, 0, -41], [13, -39, 10, -38, 6, -38, 7, -38, 8, -38, 11, -39]],
	"jolt": [[5, -45, 11, -39, 17, -34], [4, -43, 6, -34, 12, -29], [-2, -42, -6, -34, -1, -28], [-8, -44, -14, -37, -14, -30], [-10, -47, -13, -42, -15, -36], [-4, -49, -6, -46, -12, -41], [2, -49, 6, -46, 1, -43], [8, -47, 14, -43, 14, -40]],
	"dig": [[29, -6], [21, 4], [0, 8], [-21, 4], [-29, -6], [-21, -12], [0, -16], [21, -12]],
	"plant_windup": [[16, -22, 16, -56, 11, -70], [12, -18, 11, -52, 8, -67], [0, -16, 0, -50, 0, -66], [-12, -18, -11, -52, -8, -67], [-16, -22, -16, -56, -11, -70], [-12, -26, -11, -60, -8, -73], [0, -28, 0, -62, 0, -74], [12, -26, 11, -60, 8, -73]],
	"plant": [[31, -44, 30, -7, 30, -3, 29, -6], [22, -35, 21, 2, 22, 6, 22, 4], [0, -32, 0, 6, 0, 9, 0, 7], [-22, -35, -21, 2, -22, 6, -22, 4], [-31, -44, -30, -7, -30, -3, -29, -6], [-22, -53, -21, -14, -22, -12, -22, -14], [0, -56, 0, -18, 0, -15, 0, -17], [22, -53, 21, -14, 22, -12, 22, -14]],
}
## And where both are as it knocks: its right one and its left one, four numbers for each drawing (with its left hand it is the same, the other way round).
const ARMS := {
	"slam_windup": [[-4, -13, 19, -34, -8, -67, 21, -36, -7, -79, 24, -37], [-29, -19, 32, -26, -29, -73, 32, -27, -24, -83, 33, -28], [-37, -30, 26, -16, -33, -83, 24, -18, -27, -92, 23, -18], [-23, -40, 5, -11, -18, -92, 2, -13, -14, -99, -1, -15], [4, -43, -19, -14, 8, -93, -21, -16, 7, -101, -22, -20], [29, -37, -32, -22, 29, -87, -32, -25, 24, -94, -33, -28], [37, -26, -26, -32, 33, -77, -24, -34, 27, -86, -23, -38], [23, -16, -5, -37, 18, -68, -2, -39, 14, -79, 1, -41]],
	"slam": [[28, -67, -2, -45, 45, -6, -1, -41, 46, -4, -1, -44, 43, -7, 0, -38], [4, -62, 24, -41, 24, 6, 23, -36, 25, 8, 21, -41, 21, 4, 24, -33], [-22, -65, 36, -31, -11, 8, 38, -26, -10, 10, 37, -32, -13, 5, 37, -23], [-35, -74, 27, -20, -40, 0, 31, -15, -40, 2, 32, -20, -40, -4, 28, -12], [-28, -85, 2, -16, -45, -14, 6, -9, -46, -12, 9, -13, -43, -17, 3, -7], [-4, -90, -24, -19, -24, -26, -23, -12, -25, -24, -21, -16, -21, -28, -24, -11], [22, -87, -36, -29, 11, -28, -38, -22, 10, -26, -37, -25, 13, -29, -37, -21], [35, -78, -27, -40, 40, -20, -31, -33, 40, -18, -32, -37, 40, -20, -28, -32]],
}

var wall := Wattle.Wall.new()
var guard := Wattle.Guard.new()
var ground := Wattle.Ground.new()
var band := Marker.new()                               # what lies on the other side of the way through
var twin := Marker.new()                               # one ring is still white, and here is the next
var red: Marker                                        # which of the two
var lanes: Array[Marker] = []
var bands := Wattle.Bands.new()                        # all along what it pulls at
var net: Wattle.Net
var goals: Array[Vector2] = []                         # there its hooks go
var threads := [[], []]                                # what it has sewn
var turn_i := 0
var late := false
var knocked := 0
var pulled := 0
var sewn := 0
var shuts := 0
var speared := 0
var banded := 0
var goal := Vector2.ZERO                               # there the gate comes down
var hop_from := Vector2.ZERO
var hop_to := Vector2.ZERO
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
	rest_ms = 350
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
	red = marker
	for i in 6:
		lanes.append(Marker.new())
	for m: Marker in lanes + [twin]:
		m.tone = Marker.RED
		m.z_index = -1
		m.radius = 0.0
		m.landed_at = 0
	for n in [ground, wall, band, guard, twin, bands] + lanes:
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

func hand(side := 0) -> Vector2:
	## 1: its right one, -1: its left one, 0: between them.
	var act: String = up[0] if up else "heave"
	var f := int(up[2]) if up else 0
	var left := act.begins_with("knock")
	var arms: Array = ARMS.get("slam" + act.substr(5) if left else act, [])
	if arms:
		var both_: Array = arms[posmod(12 - dir, 8) if left else dir]
		var s := -1 if left else 1
		var j := 4 * clampi(f, 0, both_.size() / 4 - 1)
		var right := Vector2(both_[j] * s, both_[j + 1])
		var other := Vector2(both_[j + 2] * s, both_[j + 3])
		return global_position + ((right + other) / 2.0 if side == 0 else right if side == s else other)
	var row: Array = HANDS.get(act, HANDS["heave"])[dir]
	var i := clampi(f if HANDS.has(act) else 0, 0, row.size() / 2 - 1)
	return global_position + Vector2(row[i * 2], row[i * 2 + 1])


func here() -> bool:
	return not dead and not ending and not state in ["waits", "tears"]


func roots() -> Array:
	## The places where it has something to pull at.
	return get_tree().get_nodes_in_group("roots").filter(func(f: Wattle.Foot) -> bool: return f.rooted())


func hooks(way := -1) -> Array:
	return get_tree().get_nodes_in_group("hooks").filter(func(h: Wattle.Hook) -> bool: return way < 0 or h.way == way)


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
	for h in hooks():
		if h.way != Wattle.Hook.HAS_HIM:
			h.goes()
	_enter("reels")
	Game.shake(2, 120)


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
	_hides()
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
	blow["knockback_px"] = {"root": 22, "plant": 22, "heave": 38, "seam": 24, "shut": 26, "squeeze": 34, "hook": 0, "thorn": 0, "tears": 14, "stitch": 12, "step": 6, "pressed": 0}.get(move, 16)
	if move in ["both", "spear", "thrown", "net", "seam", "pressed"]:
		blow["toss_px"] = {"both": 28.0, "spear": 16.0, "thrown": 78.0, "net": 26.0, "seam": 30.0}.get(move, 0.0)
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
	var act: String = OWN[next][1]
	play("knock" + act.substr(4) if act.begins_with("slam") and knocked % 2 else act)


func _hides() -> void:
	for m: Node2D in lanes + [marker, twin, band, bands]:
		m.visible = false


func _rest(ms: int) -> void:
	_hides()
	z_index = 0
	in_it = false
	super(ms)


func _clears() -> void:
	## It lets go of all it has.
	_hides()
	z_index = 0
	for f in get_tree().get_nodes_in_group("roots"):
		f.goes()
	threads = [[], []]
	for h in hooks():
		h.goes()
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
		rest_ms = 250
	if _shuts_out(hero, PATIENT / 2):
		return
	var turns: Array = TURNS[int(late)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	knocked = 0
	pulled = 0
	sewn = 0
	threads = [[], []]
	match attack:
		"root":
			_enter("raises")
			_tells(hero, ARM, RING)
		"hook":
			_enter("aims")
			_aims(hero)
		"stitch", "net":
			_enter("lifts")
			_digs_in(hero, attack == "net")
		"wall":
			_enter("goes")


func _shuts_out(hero: Hero, ms: int) -> bool:
	## He has been standing so near to it for so long.
	var t := Game.now()
	if Wattle.far(hero.global_position, global_position) > NEARS or hero.global_position.y < global_position.y - 6.0:
		near_since = t
		return false
	if t - near_since < ms or t - shut_at < AGAIN:
		return false
	shut_at = t
	shuts = 0
	attack = "shut"
	_opens(hero, global_position)
	_enter("opens")
	Wattle.say(get_parent(), global_position + Vector2(0, -112), "NONE ENTER...", Wattle.ITS, 700)
	return true


func _opens(hero: Hero, at: Vector2) -> void:
	## All that is before it there, but not at its very feet.
	_face(hero.global_position - at)
	marker.fan(at, REACH, Vector2.from_angle(aim * PI / 4.0) * GROUND, SWEEP, GROUND.y)
	marker.hole = INSIDE
	hop_from = global_position
	hop_to = at


func _tells(hero: Hero, arm: float, r: float, ahead := 0.17) -> void:
	## Where the gate will come down: on him, as far as it gets; and its feet so far before that. One sees it at once.
	var over := (hero.global_position + hero.velocity.limit_length(Hero.SPEED) * ahead - global_position) / GROUND
	var u := over.normalized() if over.length() > 1.0 else Vector2.DOWN
	hop_from = global_position
	hop_to = (global_position + u * GROUND * (minf(over.length(), HOP + arm) - arm)).clamp(KNOCKS_IN.position, KNOCKS_IN.end)
	goal = (hop_to + u * GROUND * arm).round()
	_rings(r)
	_face(u)


func _digs_in(hero: Hero, home: bool) -> void:
	## Both hands, before its feet; home: for that it jumps back to where it stands in the way.
	hop_from = global_position
	hop_to = Vector2(clampf(global_position.x, FROM, TO), LINE) if home else global_position
	var to := hero.global_position - hop_to
	_face(Vector2(to.x, maxf(8.0, to.y)) / GROUND)
	goal = (hop_to + Vector2.from_angle(aim * PI / 4.0) * GROUND * FRONT).round()
	_rings(PLANT)


func _rings(r: float) -> void:
	red = twin if red == marker else marker
	red.mark(goal, r)
	red.lean = GROUND.y


func _hops(k: float) -> void:
	global_position = hop_from.lerp(hop_to, clampf(k, 0.0, 1.0))


func _slams(hero: Hero, move: String) -> void:
	## There the gate has come down, and thorns shoot up all round.
	var both := red.radius > PLANT
	var r := red.radius
	red.land()
	Game.shake(6 if both else 4, 340 if both else 220)
	if red.holds(hero.global_position):
		harms(hero, move, goal - Vector2(0, 1))
	Wattle.briers(get_parent(), goal, r, [[0.28, 5, 0], [0.56, 10, 30], [0.86, 15, 60]] if both else [[0.36, 5, 0], [0.82, 10, 30]])
	Wattle.crack(get_parent(), goal, both)
	var n := 8 if both else 5
	for i in n:
		Wattle.dust(get_parent(), goal + Vector2.from_angle(TAU * (i + 0.5) / n) * GROUND * r * 0.7, 0, i * 14)
	Wattle.Bit.burst(get_parent(), goal - Vector2(0, 4), 12 if both else 7, 2)
	Wattle.Bit.burst(get_parent(), goal - Vector2(0, 8), 5, 0)


func _roots() -> void:
	## There it has grown in.
	Wattle.Foot.grows(self, goal.clamp(Wattle.FIELD.position, Wattle.FIELD.end), Wattle.Foot.ROOT, null, -1 if knocked % 2 else 1)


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
			if _goes_to(Vector2(clampf(global_position.x, FROM, TO), LINE), 59.0 if state == "enters" else 107.0):
				guard.now(Wattle.Guard.STANDS)
				_rest(350)
		"raises", "more":                              # up goes one wing of the gate, and it hops after him
			red.progress = 0.35 + 0.35 * k if state == "more" else 0.7 * k
			_hops(k * 0.6 if state == "more" else (k - 0.3) / 0.7 * 0.6)
			if over:
				_enter("knocked" if state == "more" else "knocks")
		"knocks", "knocked":                           # and down
			var twice := state == "knocked"
			if not struck:
				red.progress = 0.7 + 0.3 * ms / LANDS
				_hops(0.6 + 0.4 * ms / LANDS)
				if ms >= LANDS:
					struck = true
					_hops(1.0)
					_slams(hero, "root")
					Wattle.say(get_parent(), goal - Vector2(0, 62), "KNOCK." if twice else "KNOCK,", Wattle.ITS, 240)
					if twice:
						_roots()
					else:
						_tells(hero, ARM, RING, 0.22)
			elif not twice:
				red.progress = 0.35 * (ms - LANDS) / (long - LANDS)
			if over:
				knocked += 1
				if not twice:
					_enter("more")
				elif knocked < 2 * int(PAIRS[int(late)]):
					_enter("raises")
					_tells(hero, ARM, RING)
				else:
					_enter("rears")
					_tells(hero, FRONT, BOTH)
		"rears":
			red.progress = 0.9 * k
			_hops((k - 0.3) / 0.7 * 0.85)
			if over:
				_enter("crashes")
		"crashes":
			if not struck:
				_hops(0.85 + 0.15 * ms / STEP_MS)
				if ms >= STEP_MS:
					struck = true
					_hops(1.0)
					_slams(hero, "both")
					Wattle.say(get_parent(), goal - Vector2(0, 74), "NOBODY.", Wattle.ITS, 500)
					_roots()
			if over:
				_enter("leaps")
				hop_from = global_position
				hop_to = Vector2(clampf(global_position.x, FROM, TO), LINE)
		"leaps":                                       # back to where it stands in the way, with all of them in its hands
			_face(to)
			_hops((k - 0.15) / 0.85)
			if roots().is_empty():
				_falls("root")
			elif over:
				_hops(1.0)
				Wattle.dust(get_parent(), global_position + Vector2(0, 4))
				Game.shake(3, 160)
				_enter("strains")
				banded = 0
		"strains":
			var all := roots()
			if all.is_empty():                         # it pulls with all its weight, and there is nothing
				_falls("stitch" if attack == "stitch" else "root")
				return
			if all.size() != banded:
				banded = all.size()
				var ways: Array[Vector4] = []
				for f: Wattle.Foot in all:
					var a := f.from()
					ways.append(Vector4(a.x, a.y, f.position.x, f.position.y))
				bands.lies(ways, Wattle.Foot.UP, global_position)
			for f: Wattle.Foot in all:
				f.strain = k
			bands.progress = k
			if over:
				_enter("pulls")
		"pulls":
			if not struck and ms >= 2 * STEP_MS:
				struck = true
				Game.shake(4, 220)
				var way := (hero.global_position - global_position).normalized()
				if is_instance_valid(net) and net.gone < 0:
					if net.holds(hero.global_position):
						harms(hero, "net", hero.global_position + way * 10.0)
					pulled += 1
					if pulled < int(HAULS[int(late)]):
						net.slides()
					else:
						net.goes()
				else:
					bands.land()
					if bands.holds(hero.global_position):           # (and they drag him along)
						harms(hero, "heave" if attack == "root" else "seam", hero.global_position + way * 12.0)
					for f: Wattle.Foot in roots():
						f.pulled()
			if over:
				if is_instance_valid(net) and net.gone < 0:
					_enter("hauls")
				else:
					_rest(rest_ms)
		"hauls":                                       # hand over hand: so much of it comes in each time
			if is_instance_valid(net):
				net.fill = clampf((ms - 125.0) / (long - 125.0), 0.0, 1.0)
			if over:
				_enter("pulls")
		"opens", "again":
			marker.progress = k
			if state == "again":
				_hops((k - 0.2) / 0.6)
			if over:
				_enter("shuts")
		"shuts":
			if not struck and ms >= 2 * STEP_MS:
				struck = true
				marker.land()
				Game.shake(5, 240)
				Wattle.dust(get_parent(), global_position + Vector2.from_angle(dir * PI / 4.0) * GROUND * 46.0)
				Wattle.briers(get_parent(), global_position, REACH, [[0.42, 14, 0], [0.66, 22, 40], [0.9, 30, 80]], marker.holds)
				if marker.holds(hero.global_position):
					harms(hero, "shut", global_position)
				elif not hero.dead and to.y > 0.0 and Wattle.far(hero.global_position, global_position) <= INSIDE + 2.0:
					in_it = true
					z_index = 1                        # he is behind them
			if over:
				shuts += 1
				if in_it:
					_enter("holds")
				elif shuts < int(SHUTS[int(late)]) and to.y > -6.0:         # one step after him, and once more
					var d := Wattle.far(hero.global_position, global_position)
					var at := (global_position + to * clampf(d - 50.0, 0.0, 50.0) / maxf(1.0, d)).clamp(KNOCKS_IN.position, KNOCKS_IN.end)
					_opens(hero, at)
					_enter("again")
				else:
					_rest(rest_ms)
		"holds":
			if Wattle.far(hero.global_position, global_position) > INSIDE + 8.0:           # he has slipped out
				_rest(rest_ms / 2)
				return
			if ms >= NOTICES:                          # it has noticed
				if not marker.visible:
					marker.mark(global_position, INSIDE + 6.0)
					marker.lean = GROUND.y
				marker.progress = (ms - NOTICES) / (long - NOTICES)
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
			if k < 0.4:
				_aims(hero)
			elif not bands.visible:
				for m in lanes:
					m.visible = false
				_strips()
			bands.progress = k
			if over:
				bands.land()
				for g in goals:
					Wattle.Hook.flies(self, global_position + Vector2(0, 2), g)
				_enter("flings")
		"flings":
			if ms > 100 and hooks(Wattle.Hook.FLIES).is_empty():
				if hooks(Wattle.Hook.STUCK):
					_enter("tugs")
				else:
					_rest(rest_ms)
		"tugs":                                        # they stick; and then it tears them out again
			if hooks(Wattle.Hook.STUCK).is_empty():
				_rest(rest_ms)
				return
			if ms < STICKS:
				return
			if not bands.visible:
				_strips()
			bands.progress = (ms - STICKS) / float(TEARS_OUT - STICKS)
			if ms >= TEARS_OUT:
				bands.land()
				Game.shake(4, 220)
				if bands.holds(hero.global_position):
					harms(hero, "tears", hero.global_position + to * 0.1)
				for h in hooks():
					h.tears()
				_enter("pulls")
				struck = true
		"reels":
			_face(to)
			if hooks(Wattle.Hook.HAS_HIM).is_empty():
				_rest(rest_ms)
		"lifts":
			red.progress = 0.9 * k
			_hops((k - 0.2) / 0.8 * 0.9)
			if over:
				_enter("plants")
		"plants":
			if not struck:
				_hops(0.9 + 0.1 * ms / STEP_MS)
				if ms >= STEP_MS:
					struck = true
					_hops(1.0)
					_slams(hero, "plant")
					if attack == "net":
						net = Wattle.Net.grows(self)
						Wattle.say(get_parent(), global_position + Vector2(0, -112), "NONE LEAVE...", Wattle.ITS, 900)
			if over:
				if attack == "net":
					_enter("weaves")
				else:
					_sews(hero)
		"weaves":
			if is_instance_valid(net):
				net.fill = clampf((ms - 420.0) / (long - 420.0), 0.0, 1.0)
			if over:
				_enter("pulls")
		"sews":
			if over:
				if sewn < int(STITCHES[int(late)]):
					_sews(hero)
				else:
					_enter("strains")
					banded = 0
		"falls":
			if not struck and ms >= 2 * STEP_MS:       # it sits down, hard
				struck = true
				Game.shake(5, 260)
				Wattle.dust(get_parent(), global_position + Vector2(-14, 4))
				Wattle.dust(get_parent(), global_position + Vector2(14, 4))
				Wattle.Bit.burst(get_parent(), global_position + Vector2(0, -20), 9, 0)
			if over:
				_enter("bare")
		"bare":                                        # up it comes, and thorns all round it
			if ms >= long - WAKES:
				if not struck:
					struck = true
					goal = (global_position + Vector2(0, 4)).round()
					_rings(PLANT)
				red.progress = (ms - long + WAKES) / WAKES
			if over:
				_slams(hero, "root")
				_enter("mends")
		"mends":
			if over:
				if global_position.y > LINE + 1.0 or global_position.y < LINE - 1.0:
					_enter("returns")
				else:
					_rest(rest_ms / 2)
		"goes":
			_face(Vector2.DOWN)
			if _goes_to(Vector2(GAP, Wattle.Wall.HOME + 4), 119.0) and dir == 2:
				_enter("stands")
				guard.now(Wattle.Guard.HOLDS)
		"stands":
			if over:
				_enter("gate")
				steps = 0
				speared = 0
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
				if speared != steps:
					speared = steps
					_spears(hero, wall.position.y + STRIDE + 6)
				for m in lanes:
					m.progress = u
			elif ms / EACH >= steps:                   # (blows that held it still may have swallowed the moment: then it takes the step now)
				steps += 1
				marker.land()
				band.land()
				_shoots(hero)
				wall.steps(STRIDE, SLIDES)
				Game.shake(3, 180)
				for i in 23:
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
	if hero.dead and state == "rest" and (roots() or is_instance_valid(net) or hooks()):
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
	global_position.y = move_toward(global_position.y, LINE, KEEPS * dt)
	var off := x - global_position.x
	var goes := absf(off) > (1.0 if anim in ["walk", "side"] else 7.0)
	if goes:
		var by := Vector2(clampf(off, -KEEPS * dt, KEEPS * dt), 0)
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
	if not dead and ms < 3 * STEP_MS and state in ["rest", "strains", "pulls", "hauls", "tugs"]:
		_show("jolt", ms / STEP_MS)                    # what flew back has met it
	else:
		super(loop)


func _striking() -> bool:
	return state in ["knocks", "knocked", "crashes", "leaps", "plants", "pulls", "shuts", "squeezes", "falls", "mends", "goes", "stands", "gate", "presses", "withdraws", "returns"] or ending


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

func _spears(hero: Hero, y0: float) -> void:
	## Canes shoot out from under the wall, as far as there is ground: one at him, and two to either side of him; and the next time none at him.
	var open := Wattle.Wall.middle(wall.rotten) if wall.rotten >= 0 and wall.sections[wall.rotten] == Wattle.Wall.OPENED else -1000.0
	var i := 0
	for d: int in [-192, -96, 0, 96, 192] if steps % 2 else [-240, -144, -48, 48, 144, 240]:
		var x := roundf(hero.global_position.x + d)
		if x > Stage.LEFT + 10 and x < Stage.RIGHT - 10 and absf(x - open) > SPEAR + Wattle.Wall.THROUGH + 4.0:
			lanes[i].mark(Vector2(x, y0), SPEAR, Vector2(0, Stage.FOOT + 2 - y0))
			i += 1


func _shoots(hero: Hero) -> void:
	## Up they come, one thorn after another.
	for m in lanes:
		if not m.visible or m.landed_at >= 0:
			continue
		m.land()
		if m.holds(hero.global_position):
			harms(hero, "spear", hero.global_position + Vector2(0, -12))
		var n := 0
		for y in range(int(m.position.y) + 8, Stage.FOOT + 2, 13):
			Wattle.brier(get_parent(), Vector2(m.position.x + (11 if n % 2 else -11) + randf_range(-3, 3), y), int((y - m.position.y) * 1.1))
			n += 1


func _sews(hero: Hero) -> void:
	## Up out of the ground, and down into it again, and always after him; with two threads the other one goes where he is going.
	_enter("sews")
	var i := sewn % 2 if late else 0
	var seam: Array = threads[i]
	var last: Wattle.Foot = seam.back() if seam else null
	var from := last.position if last else global_position
	var most := Vector2(60, 40) if last else Vector2(180, 116)
	var to := (hero.global_position + hero.velocity.limit_length(Hero.SPEED) * (0.76 if i else 0.32) - from) / most
	if to.length() < 0.6:
		to = (to.normalized() if to.length() > 0.05 else Vector2.RIGHT if i else Vector2.DOWN) * 0.6
	var at := (from + to.limit_length(1.0) * most).clamp(Wattle.FIELD.position, Wattle.FIELD.end)
	var f := Wattle.Foot.grows(self, at, Wattle.Foot.UNDER if seam.size() % 2 == 0 else Wattle.Foot.OVER, last, (-1 if i else 1) if late else 0)
	if last == null:                                   # (it has a way to go)
		f.comes = 590 + int(maxf(0.0, from.distance_to(at) - 120.0) * 4.0)
		state_at += f.comes - Wattle.Foot.COMES_MS
	sewn += 1
	seam.append(f)


func _aims(hero: Hero) -> void:
	## Through him, and to both sides of him, as far as there is room. Dotted, as long as it only looks.
	var from := (global_position + Vector2(0, 2)).round()
	var u := ((hero.global_position - from) / GROUND).normalized()
	if u == Vector2.ZERO:
		u = Vector2.DOWN
	_face(u)
	goals.clear()
	for m in lanes:
		m.visible = false
	for deg: int in PRONGS[int(late)]:
		var way := u.rotated(deg_to_rad(deg)) * GROUND
		var to := from
		for i in range(1, 130):
			var p := from + way * i * 4.0
			if not Rect2(Stage.LEFT + 12, 98, Stage.BROAD - 24, 198).has_point(p):
				break
			to = p
		if Wattle.far(from, to) > 60.0:
			var m := lanes[goals.size()]
			m.mark(from, Wattle.Hook.LANE, to - from)
			m.lean = GROUND.y
			m.aims = true
			goals.append(to.round())


func _strips() -> void:
	## All along where its hooks go.
	var from := (global_position + Vector2(0, 2)).round()
	var ways: Array[Vector4] = []
	for g in goals:
		ways.append(Vector4(from.x, from.y, g.x, g.y))
	bands.lies(ways, Wattle.Hook.LANE, from)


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
