class_name MagmaDrake
extends Boss
## The Magma Drake (docs/script/arc-5-two-pairs-of-hands.md, chapter 15): "a dragon of molten rock and shadow coils around the Ember Beacon". It believes that it can fly. It has
## wings: two tiny red ones, the only thing on it that is its own, and a mountain on its back. So Lio takes the weight off it; and the lighter it gets, the better it flies, and
## the more his own weight counts. What the fight is made of is in crater.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-drake.js):
## Flap, Flap, WHUMP: it gets off the ground, for a moment, and once more. Where it comes down the rock dips, the lava comes over its rim and up between the stones; and one
## golden stone comes up with whoever stands on it: he comes down on its back. Lava Breath: all that weight goes round with its head; run round it one way, and it falls on its back like a turtle.
## The Tail: a club, that gets stuck. Out of Its Skin: at three fifths of its strength its coat goes dark, cracks, and bursts; its old tail doesn't notice.
## Swoop: now it does fly, and into whatever stands in its way; and when it sits down to pant, it is Lio's weight that throws it up.
## PFFFFT: its own breath drives it backwards, like a balloon that somebody has let go of. The second time it has understood that, and turns its back on him.

## The states of its moves: ms in its coat and out of it, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"sleeps": [2000, 2000, "idle", []],
	"wakes": [835, 835, "rise", [0, 1, 1, 2, 2]],
	"walks": [2700, 2500, "walk", []],                 # (or until it is near)
	"crouches": [500, 500, "flap_windup", [0, 1, 2]],
	"hops": [83, 83, "hop", [0]],
	"hangs": [1500, 1500, "hang", []],
	"again": [330, 330, "flap_windup", [0, 1, 2]],
	"strains": [1040, 1040, "hang", []],
	"plunges": [83, 83, "plunge", [0]],
	"whumps": [249, 249, "whump", [0, 1, 2]],
	"gathers": [420, 420, "rise", [0, 1, 2]],
	"waits": [3000, 3000, "whump", [1]],               # (till Lio comes down)
	"flattened": [1900, 1900, "flat", []],
	"inhales": [620, 620, "breath_windup", [0, 1, 2, 2]],
	"breathes": [4300, 4300, "breath", []],
	"coughs": [620, 900, "idle", []],
	"topples": [249, 249, "topple", [0, 1, 2]],
	"turtle": [2000, 2000, "back", []],
	"rolls": [249, 249, "roll", [0, 1, 2]],
	"turns": [1000, 1000, "walk", []],                 # (or till it has its back to him)
	"winds": [725, 725, "tail_windup", [0, 1, 2, 2]],
	"clubs": [249, 249, "tail", [0, 1, 2]],
	"stuck": [1420, 1420, "stuck", []],
	"frees": [166, 166, "free", [0, 1]],
	"sheds": [2700, 2700, "shed", []],
	"lifts_off": [249, 249, "takeoff", [0, 1, 2]],
	"hovers": [680, 680, "hover", []],
	"swoops": [3000, 3000, "swoop", []],
	"skids": [249, 249, "skid", [0, 1, 2]],
	"pants": [2100, 2100, "idle2", []],
	"flung": [780, 780, "bonk", [0]],
	"drops": [166, 166, "bonk", [1, 2]],
	"fills": [725, 725, "puff", [0, 1, 2, 2]],
	"jets": [3000, 3000, "jet", []],
	"bonks": [249, 249, "bonk", [0, 1, 2]],
	"dazed": [1800, 1800, "dazed", []],
	"flips": [166, 166, "flip", [0, 1]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"whump": 1.4, "flood": 0.7, "spout": 0.65, "lava": 1.0, "gob": 0.6, "puddle": 0.4, "burst": 1.0, "club": 1.2, "lump": 0.7, "tail": 0.5, "swoop": 1.1, "jet": 1.0, "rump": 1.1}
const TURNS := [["whump", "breath", "club"], ["swoop", "puff"]]                                                      # in turn, in its coat and out of it
const SOFT := {"waits": 1.5, "flattened": 1.5, "coughs": 1.5, "topples": 1.5, "turtle": 1.5, "stuck": 1.5, "pants": 1.5, "flung": 1.5, "drops": 1.5, "bonks": 1.5, "dazed": 1.5}   # so much a blow does then
const HURT := {"krak": 0.065, "turtle": 0.05, "bonk": 0.045, "flung": 0.07}                                           # of its HP: what weight does to it
const GROUND := Crater.GROUND
const ROOM := Rect2(Stage.LEFT + 48, 94, 304, 164)     # where it stands,
const SKY := Rect2(Stage.LEFT + 38, 84, 324, 182)      # and how far it flies
const LIES := Rect2(Stage.LEFT + 52, 88, 296, 174)     # and where it comes to lie
const SPOT := Vector2(120, 90)                         # there it sleeps
const HP := 1800
const WALKS := [32.0, 64.0]                            # px a second,
const STRIDE := [2.67, 5.33]                           # and so many px for a drawing of its walk
const CLOSE := 112.0                                   # px over the ground: it comes nearer than this for its lava, and its club;
const AFAR := 200.0                                    # and is he further off than this, in its coat, it hops over to him
const FLAPS := 2                                       # so often on end
const WHUMP := 80.0                                    # px: as wide as this it comes down,
const HANGS := 42.0                                    # from so high,
const FOLLOWS := 62.0                                  # px a second: so fast it comes after him up there (he walks 76),
const OVER := [240.0, 380, 1250]                       # (but so fast over to him at first, so long, or till it is there)
const STONE := [92.0, 114.0]                           # px over the ground: so far from it the golden stone is
const SPOUTS := [6, 3, 2, 3]                           # the lake finds so many ways up: after a WHUMP, a blow of its tail, a swoop,
const WELLS := 2200                                    # and once its coat has broken the rock, every so many ms
const BACK := 42.0                                     # px: so high its back is
const SPIN := 0.87                                     # its lava goes round after him, so much of a circle's radius a second,
const TOO_MUCH := 2.2                                  # and with so much the one way it loses its balance
const LEADS := 0.8                                     # so far behind him it begins
const SPEWS := [112.0, 206.0]                          # px over the ground: so far its lava goes, at the least and at the most,
const BROAD := 32.0                                    # so broad,
const THROWN := 390                                    # and every so many ms a gob of it flies off
const CLUB := 72.0                                     # px over the ground: so far behind it its club comes down,
const SMASH := 66.0                                    # so wide,
const SHAFT := 30.0                                    # its tail so broad,
const BACKS := 64.0                                    # and so far it steps back for that;
const CLUBS := 2                                       # so often: the last time it is stuck
const FAST := 297.0                                    # px a second: it swoops,
const WINGED := 34.0                                   # so wide,
const DRIFTS := 128.0                                  # and so fast it gets into line with him before
const HOVERS := 22.0
const SWOOPS := 4
const PUFFS := 3
const JET := 168.0                                     # px over the ground: so far its breath goes,
const FAN := 0.524                                     # so far to either side,
const BLOWS := 520                                     # ms: as long as this it burns there;
const THRUST := 232.0                                  # px a second: and it goes the other way
const FLOATS := 7.0                                    # px: full of hot air it doesn't touch the ground
const PIECES := 18
const STAY := 6                                        # so many of them stay there
const BURST := 96.0                                    # px over the ground: so wide it bursts
const MOUTH := [Vector2(58, -17), Vector2(40, 3), Vector2(0, 11), Vector2(-42, 2), Vector2(-58, -18), Vector2(-40, -39), Vector2(0, -47), Vector2(42, -38)]       # out of its coat

var roused := false                                    # it is out of its coat
var turn_i := 0
var walked := false
var left_ := 0                                         # swoops or puffs still to come,
var flaps := 0                                         # and WHUMPs,
var clubs_ := 0                                        # and blows of its tail
var thrown := 0
var wells := 0
var every := WELLS
var lit := 0
var goal := Vector2.ZERO
var at_ := Vector2.ZERO                                # where it comes down, or its club
var from := Vector2.ZERO
var blocked: Variant = null                            # what is in its way there (Rect2)
var way := 0.0                                         # where its lava goes, over the ground,
var wound := 0.0                                       # and how far round it has gone with it, the one way
var dripped := 0
var lift := 0.0                                        # px over the ground
var paced := 0.0                                       # px it has walked
var trod := 0
var burnt := 0
var cracked := 0
var shore := Crater.Shore.new()
var lane := Marker.new()
var keys := Crater.Keys.new()
var flood := Crater.Flood.new()
var stream := Crater.Stream.new()
var glints := Crater.Glints.new()
var coil := Crater.Coil.new()
var stove := Crater.picture("beacon", Vector2i(56, 84), Vector2i(28, 70))
var stars: Array[Drift.Stars] = [Drift.Stars.new(), Drift.Stars.new()]
var spew := Game.tex(Crater.SHEET % "spew")
var shades: Array = []                                 # its shadow: in its coat and out of it, each on the ground (by view) and in the air (four heights)


func _ready() -> void:
	super()
	suffixes = [""]                                    # (its second half isn't a sheet of its own)
	speed = 0.0
	high = 24.0
	lingers = 5.2                                      # (Ember tries its wings, and lands)
	rest_ms = 340
	for p in Crater.PICTURES:
		pages.append(Game.tex(Crater.SHEET % p))
	for p in ["rift", "blaze"]:
		pages.append(Game.tex(Smithy.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = SPOT
	marker.tone = Color8(0xE4, 0x30, 0x4C)             # (its fire is orange)
	for coat in [[45.0, 30.0], [35.0, 22.0]]:
		shades.append([range(8).map(func(d): return footprint(coat[0], coat[1], d * PI / 4.0)),
			range(4).map(func(i): return blob(roundi(coat[0] * (1.7 - 0.22 * i)), roundi(coat[0] * (0.62 - 0.08 * i)), 1.0 - 0.14 * i))])
	footprints = shades[0][0]
	var ground := Crater.picture("crater", Vector2i(800, 400), -Vector2i(Stage.PICTURE))
	ground.z_index = -8
	stove.position = Crater.BEACON
	shore.tone = marker.tone
	lane.z_index = -1
	lane.tone = marker.tone
	lane.visible = false
	marker.top = Crater.WALL
	lane.top = Crater.WALL
	for i in 2:
		stars[i].near = i == 1
		stars[i].visible = false
		add_child(stars[i])
	move_child(stars[0], sprite.get_index())
	stream.it = self
	for n in [Crater.Lake.new(), ground, flood, keys, stove, coil, stream, glints, lane, shore, Smithy.Embers.new()]:
		get_parent().add_child.call_deferred(n)
	var arena := get_parent().get_parent()
	arena.block([Stage.LEFT, 0, 400, 43])              # nobody walks on lava
	arena.block([Stage.LEFT, 0, 15, 304])
	arena.block([Stage.RIGHT - 15, 0, 15, 304])
	arena.block([Stage.LEFT, 289, 400, 15])
	arena.block([104, 50, 32, 12])                     # and the Beacon stands in the way, too
	state = "sleeps"
	state_at = -1
	sprite.visible = false
	shadow.visible = false
	stove.visible = false
	remove_from_group("foe")
	play("idle")


func _begins() -> void:
	## The screen has opened: there it lies.
	for n in get_parent().get_children():
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.visible = false
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		var cap := Crater.picture("caps", Vector2i(44, 68), Vector2i(22, 56))
		cap.frame = i
		cap.position = Vector2(c.get_center().x, c.end.y + 0.1)
		get_parent().add_child(cap)
	_enter("sleeps")


# ---- where things are

func nearest(at: Vector2) -> Vector2:
	## A sword meets it anywhere on what it stands on.
	var a := dir * PI / 4.0
	var half := Vector2(lerpf(22.0, 37.0, absf(cos(a))), lerpf(13.0, 20.0, absf(sin(a)))) * (0.76 if roused else 1.0)
	var to := (at - global_position) / half
	return at if to.length() <= 1.0 else global_position + to.normalized() * half


func _walls() -> Array[Rect2]:
	## The two columns, the Beacon, and what it has left standing about.
	return Drift.columns(get_parent())


func _free(p: Vector2, wide := 34.0) -> bool:
	return _walls().all(func(c): return ((p - c.get_center()) / Vector2(wide, wide * 0.6)).length() >= 1.0)


func _stand(p: Vector2, room := ROOM, wide := 34.0, whole := true) -> Vector2:
	## There, or as near to it as it has room to stand.
	p = p.clamp(room.position, room.end)
	if _free(p, wide):
		return p.round() if whole else p
	var best := Vector2(120, 170)
	for c in _walls():
		for i in 16:
			var q := c.get_center() + Vector2.from_angle(i * PI / 8.0) * Vector2(wide + 2.0, wide * 0.6 + 2.0)
			if room.has_point(q) and _free(q, wide) and q.distance_to(p) < best.distance_to(p):
				best = q
	return best.round()


func _room() -> Rect2:
	return ROOM


func _shut(spot: Vector2, clear := 0.1) -> bool:
	return super(spot, clear) or not ROOM.grow(4).has_point(spot)


func _until(p: Vector2, to: Vector2) -> Array:
	## So far it flies that way: where to, and what is in its way there.
	var q := p
	var all := _walls().filter(func(c): return not c.grow_individual(14, 8, 14, 10).has_point(p))
	for i in 100:
		var n := q + to * 4.0
		for c: Rect2 in all:
			if c.grow_individual(14, 8, 14, 10).has_point(n):
				return [q, c]
		var out := n.distance_to(_held(n))
		if out > 0.5 and out >= q.distance_to(_held(q)):
			break
		q = n
	return [q, null]


func _seen(p: Vector2, away: Vector2) -> Vector2:
	## There, or as near to it as it lies where nothing stands before it and hides it; that way, rather than another.
	p = p.clamp(LIES.position, LIES.end)
	for r in range(0, 90, 4):
		for i in (24 if r > 0 else 1):
			var q := (p + Vector2.from_angle(away.angle() + (i + 1) / 2 * (PI / 12.0) * (1 if i % 2 else -1)) * r).round()
			if LIES.grow(0.5).has_point(q) and _walls().all(func(c: Rect2): return not c.grow_individual(14, 8, 14, 10).has_point(q) and (absf(c.get_center().x - q.x) > 31.0 or c.end.y < q.y or c.end.y - q.y > 44.0)):
				return q
	return p


func _face(to: Vector2) -> void:
	super(to / GROUND)                                 # (it is drawn as it lies on the ground)


func _looks(hero: Hero) -> void:
	_face(hero.global_position - global_position)


func _name(base: String) -> String:
	return base + "2" if roused and info["anims"].has(base + "2") else super(base)


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"lava": 18, "puddle": 6, "flood": 26, "tail": 16, "jet": 26, "gob": 16}.get(move, 20)
	if move in ["whump", "club", "swoop", "rump", "burst", "spout"]:
		blow["toss_px"] = {"whump": 44.0, "club": 40.0, "burst": 40.0, "spout": 22.0}.get(move, 30.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func _least(dmg: int) -> int:
	## In its coat it can't die: first it has to come out of it.
	return dmg if roused else clampi(dmg, 0, maxi(1, hp - int(max_hp * 0.3)))


func here() -> bool:
	## Asleep it is too deep for a sword, and up there too high; and then it is in nobody's way.
	return lift <= 30.0 and state != "sleeps"


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or not here():
		return
	var t := maxi(stop_until, Game.now())
	super(_least(roundi(dmg * float(SOFT.get(state, 1.0)))), at, tier, stun_ms)
	if not dead and OWN.has(state) and state_at >= 0:  # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)


func _hurts(how: String) -> void:
	super.take_hit(_least(roundi(max_hp * float(HURT[how]))), global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 90, "shake_px": 0})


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
	var act: String = OWN[next][2]
	play(_name(act) if act in ["idle", "walk"] else act)
	_shows()


func _shows() -> void:
	for s in stars:
		s.visible = state in ["flattened", "turtle", "dazed"]
		s.high = 62.0 if state == "flattened" else 66.0 if state == "turtle" else 42.0


func _rest(ms: int) -> void:
	marker.visible = false
	lane.visible = false
	lift = 0.0
	stream.on = false
	super(ms)
	if stars[0].is_inside_tree():
		_shows()


func _next(hero: Hero) -> void:
	if not roused and hp * 5 <= max_hp * 3:
		_goes_dark()
		return
	attack = TURNS[int(roused)][turn_i % TURNS[int(roused)].size()]
	var off := Crater.far(hero.global_position, global_position)
	if attack in ["breath", "club", "puff"] and off > CLOSE and not walked:
		walked = true
		if off > AFAR and not roused:                  # (on foot it would never get there)
			turn_i -= 1
			attack = "whump"
			_begin_turn(hero)
			walked = true
		else:
			_enter("walks")
		return
	_begin_turn(hero)


func _begin_turn(hero: Hero) -> void:
	walked = false
	turn_i += 1
	_looks(hero)
	match attack:
		"whump":
			left_ = 0
			flaps = FLAPS
			_enter("crouches")
		"breath":
			_draws_breath(hero)
		"club":
			clubs_ = CLUBS
			_turns_away(hero)
		"swoop":
			left_ = SWOOPS
			_enter("lifts_off")
		"puff":
			left_ = PUFFS
			_fills(hero)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	var dt := get_physics_process_delta_time()
	velocity = Vector2.ZERO
	match state:
		"sleeps":
			coil.eye = ms > 1250
			coil.head = ms > 1650
			if over:
				coil.queue_free()
				sprite.visible = true
				shadow.visible = true
				stove.visible = true
				aim = 0
				dir = 0
				Crater.puff(get_parent(), global_position + Vector2(-40, -4), 2)
				_enter("wakes")
		"wakes":
			if over:
				attack = "whump"
				_begin_turn(hero)
		"walks":
			var to := hero.global_position - global_position
			_face(to)
			velocity = _way(to) * Vector2(1, 0.76) * WALKS[int(roused)]
			paced += velocity.length() * dt
			if not roused and int(paced / STRIDE[0]) / 4 != trod:                                                     # the whole rock feels each step
				trod = int(paced / STRIDE[0]) / 4
				Game.shake(1, 90)
				keys.rattles(global_position, 2.0, 62.0)
			if (over or Crater.far(hero.global_position, global_position) < CLOSE - 14.0) and _stood():
				_begin_turn(hero)
		"crouches", "again":
			if k < 0.5:
				_looks(hero)
			if over:
				dir = aim
				left_ = 0
				at_ = global_position
				for x in [-26, 0, 26]:
					Crater.puff(get_parent(), global_position + Vector2(x, 4), 2)
				keys.rattles(global_position, 3.0, 60.0)
				Crater.say(get_parent(), global_position + Vector2(-26, -96), "FLAP!")
				_enter("hops")
		"hops":
			lift = 12.0 * k
			if over:
				_enter("hangs")
		"hangs":
			if not struck and ms > 330:
				struck = true
				Crater.say(get_parent(), global_position + Vector2(30, -100 - lift), "FLAP!")
			if left_ == 0 and ms > OVER[1] and (ms > OVER[2] or at_.distance_to(_stand(hero.global_position, ROOM, 34.0, false)) < 8.0):
				left_ = 1                              # it has him
			at_ = _stand(at_.move_toward(hero.global_position, (FOLLOWS if left_ else OVER[0]) * dt), ROOM, 34.0, false)
			_hangs(hero, ms, dt)
			marker.progress = k * 0.5
			if over:
				_strains(hero)
		"strains":
			_hangs(hero, ms + 1500, dt)
			marker.progress = 0.5 + 0.5 * k
			shore.progress = k
			if over:
				global_position = at_.round()
				_enter("plunges")
		"plunges":
			lift = HANGS * (1.0 - k * k)
			if over:
				_whumps(hero)
		"whumps":
			if over:
				_enter("waits" if get_tree().get_nodes_in_group("crater").any(func(n): return n is Crater.Throw) else "gathers")
		"waits":
			if over:
				_enter("gathers")
		"gathers":
			if over:
				flaps -= 1
				if attack == "whump" and flaps > 0:    # it believes it can fly: so once more
					_enter("again")
				else:
					_rest(200)
		"frees":
			if over and clubs_ > 0:
				_turns_away(hero)
			elif over:
				_rest(rest_ms)
		"flips", "rolls":
			if over:
				_rest(rest_ms)
		"flattened":
			if over:
				_enter("gathers")
		"inhales":
			if k < 0.6:
				_looks(hero)
				_shows_lane(hero)
			lane.progress = k
			if over:
				_breathes_out(hero)
		"breathes":
			_goes_round(hero, ms, dt)
			if state == "breathes" and over:
				_coughs()
		"coughs":
			if ms / 130 > left_ and left_ < 6:
				left_ += 1
				if left_ == 1:
					Crater.say(get_parent(), global_position + Vector2(0, -56 if roused else -92), "COFF!")
				Crater.puff(get_parent(), global_position + (MOUTH[dir] if roused else _mouth(way)) + Vector2(randf_range(-7, 7), randf_range(-8, 2)), 1 + randi() % 2)
			if over:
				_rest(rest_ms)
		"topples":
			if not struck and k > 0.7:
				struck = true
				Game.shake(6, 340)
				keys.rattles(global_position, 6.0, 110.0)
				Crater.whump(get_parent(), global_position, "WHUMP!", -92.0)
				_hurts("turtle")
			if over:
				_enter("turtle")
		"turtle":
			if over:
				_enter("rolls")
		"turns":
			_aims_club(hero)
			paced += WALKS[0] * dt
			if (dir == aim or over) and _stood():
				dir = aim
				from = global_position
				_enter("winds")
		"winds":
			if k < 0.5:
				_aims_club(hero)
			global_position = from.lerp(goal, smoothstep(0.0, 0.62, k)).round()
			marker.progress = k
			lane.progress = k
			if over:
				_enter("clubs")
		"clubs":
			if not struck and ms >= STEP_MS:
				_clubs(hero)
			if over:
				clubs_ -= 1
				_enter("frees" if clubs_ > 0 else "stuck")
		"stuck":
			if ms / 420 > left_:                       # it tugs
				left_ += 1
				keys.rattles(global_position + _club(), 2.5, 40.0)
			if over:
				Crater.shards(get_parent(), global_position + _club(), 7, Crater.BLACK, 6.0)
				Crater.puff(get_parent(), global_position + _club(), 2)
				_enter("frees")
		"sheds":
			_sheds(hero, ms)
			if over:
				_rest(240)
		_:
			_flies(hero, ms, k, over, dt)


func _flies(hero: Hero, ms: int, k: float, over: bool, dt: float) -> void:
	## What it does without its coat.
	match state:
		"lifts_off":
			lift = HOVERS * maxf(0.0, k - 0.5) * 2.0
			if over:
				_enter("hovers")
		"hovers":
			lift = HOVERS + 2.0 * sin(ms * 0.012)
			if k < 0.62:
				_lines_up(hero, dt)
			lane.progress = k
			if over:
				from = global_position
				glints.spots = []
				_enter("swoops")
		"swoops":
			global_position = global_position.move_toward(goal, FAST * dt)
			var u := from.distance_to(global_position) / maxf(1.0, from.distance_to(goal))
			lift = lerpf(HOVERS, 9.0, minf(1.0, u * 2.5)) if u < 0.75 else lerpf(9.0, HOVERS if left_ > 1 and blocked == null else 9.0, (u - 0.75) * 4.0)
			if not struck and Crater.far(hero.global_position, global_position) < WINGED + 6.0:
				struck = harms(hero, "swoop", global_position - (goal - from).normalized() * 20.0)
			if ms / 60 > cracked:
				cracked = ms / 60
				Crater.shards(get_parent(), global_position, 1, Crater.HOT, 10.0, 8.0)
			paced += FAST * dt
			if paced > 42.0 and Crater.rim(global_position) > 10.0:                                  # (it is red-hot: what it flies over burns)
				paced = 0.0
				Crater.Puddle.lies(self, global_position - (goal - from).normalized() * 14.0 + Vector2(randf_range(-3, 3), 0))
			if global_position.distance_to(goal) < 1.0 or over:
				lane.visible = false
				if blocked != null:
					_bonks()
					return
				_spouts(hero, SPOUTS[2])
				left_ -= 1
				if left_ > 0:
					_enter("hovers")
				else:
					_skids(11.0)
		"skids":
			global_position = from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k))
			if ms / 60 > cracked:
				cracked = ms / 60
				Crater.puff(get_parent(), global_position + Vector2(randf_range(-14, 14), 2), 1)
			if over:
				_sits(hero)
		"pants":
			_looks(hero)
			if keys.on(hero.global_position) and hero.sprite.position.y >= 0.0:
				_flung(hero)
			elif over:
				keys.parts()
				glints.spots = []
				_rest(rest_ms - 160)
		"flung":
			lift = 4.0 * 74.0 * k * (1.0 - k)
			if over:
				_falls_down("flung", "WHUMP!")
				_enter("drops")
		"fills":
			if left_ == 1:
				lift = FLOATS * smoothstep(0.1, 0.6, k)
			if k < 0.6:
				_points(hero, dt)
			marker.progress = k
			lane.progress = k
			if over:
				dir = aim
				_lets_go()
		"jets":
			_jets(hero, ms, dt)
			if global_position.distance_to(goal) < 1.0 and (ms >= BLOWS or blocked != null) or over:
				stream.on = false
				lane.visible = false
				if blocked != null:
					_bonks()
					return
				left_ -= 1
				_skids(-9.0)
		"bonks":                                       # and off it again, like a ball
			lift = 9.0 * (1.0 - k) + 32.0 * k * (1.0 - k)
			global_position = from.lerp(goal, 1.0 - (1.0 - k) * (1.0 - k))
			if over:
				lift = 0.0
				_enter("dazed")
		"drops":
			if over:
				_enter("dazed")
		"dazed":
			if over:
				_enter("flips")


func _held(p: Vector2) -> Vector2:
	return p.clamp(SKY.position, SKY.end)


func _physics_process(dt: float) -> void:
	super(dt)
	sprite.position.y = -roundf(lift)
	if not dead and here() != is_in_group("foe"):
		if here():
			add_to_group("foe")
		else:
			remove_from_group("foe")
	if not dead and shadow.visible:
		var air: Array = shades[int(roused)][1]
		footprints = [] if lift > 4.0 else shades[int(roused)][0]
		shadow.texture = air[clampi(int(lift / 14.0), 0, 3)] if lift > 4.0 else footprints[dir]
	var hero := Lesson.hero_of(self)
	if hero == null or state_at < 0 or dead:
		return
	if SOFT.has(state) or state == "sheds":
		wells = Game.now()
	elif roused and Game.now() - wells > every:        # (the rock is broken)
		wells = Game.now()
		_spouts(hero, SPOUTS[3])
	if flood.burns(hero.global_position) and hero.sprite.position.y >= 0.0:
		harms(hero, "flood", hero.global_position + (hero.global_position - Vector2(120, 170)).normalized() * 8.0)


func _striking() -> bool:
	return OWN.has(state) and not state in ["sleeps", "wakes", "walks", "crouches", "again", "waits", "flattened", "inhales", "coughs", "turtle", "turns", "winds", "stuck", "hovers", "pants", "fills", "dazed"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	var shown: Array = OWN[state][3]
	if state == "walks" or state == "turns":
		return int(paced / STRIDE[int(roused)]) % 8
	if state == "sheds":                               # dark, and nothing moves; then it cracks
		return 0 if ms < 900 else 1 if ms < 1150 else 2 if ms < 1400 else 3 if ms < 1700 else 4 if ms < 1960 else 5
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _show(act: String, f: int) -> void:
	## While its lava goes round it is seen from 24 sides.
	if state != "breathes" or dead:
		super(act, f)
		return
	if sprite.texture != spew:
		sprite.texture = spew
		sprite.hframes = 4
		sprite.vframes = 24
	var row := posmod(roundi(way / TAU * 24.0), 24)
	if up != ["spew", row, f]:
		up = ["spew", row, f]
		drawn_at = Game.now()
	set_frame(row, f)


# ---- Flap, Flap, WHUMP

func _hangs(_hero: Hero, ms: int, dt: float) -> void:
	## Up there it paddles, and its wings do what they can.
	global_position = global_position.move_toward(at_, 130.0 * dt)
	lift = lerpf(12.0, HANGS, 1.0 - pow(1.0 - minf(1.0, ms / 520.0), 2.0)) + 2.5 * sin(ms * 0.019)
	if state != "strains" or ms < 1540:
		marker.mark(at_, WHUMP)
		marker.lean = GROUND.y
	if state == "hangs":
		_face(at_ - global_position if at_.distance_to(global_position) > 12.0 else Vector2(cos(aim * PI / 4.0), sin(aim * PI / 4.0)))


func _strains(hero: Hero) -> void:
	## The ring stands still. One of the stones round it is loose.
	at_ = at_.round()
	_seesaw(at_, hero, false)
	shore.marks()                                      # and there the lava will come
	_enter("strains")


func _seesaw(here: Vector2, hero: Hero, his: bool) -> void:
	## Between where it is and a stone that Lio can get to the columns hang together. his: it is his weight that counts, so it lies on his side.
	var best := -1
	var least := INF
	for i in keys.all.size():
		var q: Vector2 = keys.all[i][0]
		var d := Crater.far(q, here)
		if d < STONE[0] or d > STONE[1] or Crater.rim(q) < (24.0 if his else Crater.Shore.IN + 10.0) or _walls().any(func(c): return c.grow_individual(16, 10, 16, 14).has_point(q) or Boss._cuts(c.grow(4), here, q)):
			continue
		var off := q.distance_to(hero.global_position)
		var cost: float = off if his else absf(off - 58.0) + randf() * 18.0
		if cost < least:
			least = cost
			best = i
	if best >= 0:
		keys.joins(here, best)
		glints.spots = [keys.stone()]


func _whumps(hero: Hero) -> void:
	lift = 0.0
	marker.land()
	shore.land()
	Game.shake(7, 420)
	Crater.whump(get_parent(), global_position)
	Crater.rift(get_parent(), global_position, 1)
	keys.rattles(global_position, 9.0, 190.0)
	keys.dips(global_position, 58.0)
	flood.comes()
	_spouts(hero, SPOUTS[0])
	var up_he_goes := keys.on(hero.global_position) and not hero.dead and hero.sprite.position.y >= 0.0
	if marker.holds(hero.global_position):
		harms(hero, "whump", global_position)
	if keys.gold >= 0:
		from = keys.stone()
		keys.tips()
	glints.spots = []
	_enter("whumps")
	if up_he_goes:
		hero.dir = dir8(global_position - hero.global_position)
		Crater.Throw.goes(self, hero, global_position + Vector2(0, 1), 800, 78.0, BACK, true, _krak)


func _krak() -> void:
	## All of his weight, on top of all of its own.
	var hero := Lesson.hero_of(self)
	flaps = 0
	Crater.say(get_parent(), global_position + Vector2(0, -92), "KRAK!", true)
	Crater.shards(get_parent(), global_position + Vector2(0, 2), 16, Crater.BLACK + Crater.HOT, 44.0, 14.0)
	Game.shake(6, 360)
	keys.rattles(global_position, 5.0, 110.0)
	if hero:
		Crater.Throw.goes(self, hero, _beside(from), 460, 22.0)
	if dead:
		return
	_enter("flattened")
	_hurts("krak")


func _spouts(hero: Hero, n: int) -> void:
	## What comes down on the rock presses the lake up through it: right by him, and elsewhere.
	var box := Rect2(Stage.LEFT + 30, 66, 340, 210)
	var got: Array[Vector2] = [(hero.global_position + hero.velocity * 0.25).clamp(box.position, box.end)]
	for i in 90:
		if got.size() >= n:
			break
		var q := box.position + Vector2(randf(), randf()) * box.size
		if Crater.far(q, global_position) > 50.0 and got.all(func(p): return Crater.far(p, q) > 74.0):
			got.append(q)
	for i in got.size():
		Crater.Spout.rises(self, got[i], 60 + i * 70)


func _beside(p: Vector2) -> Vector2:
	## A place for Lio, off its back again, on that side.
	var to := (p - global_position).normalized() if p.distance_to(global_position) > 4.0 else Vector2.DOWN
	for i in 12:
		var q := global_position + to.rotated((i + 1) / 2 * PI / 6.0 * (1 if i % 2 else -1)) * Vector2(50, 34)
		if Crater.rim(q) > 12.0 and _walls().all(func(c): return not c.grow(8).has_point(q)):
			return q.round()
	return global_position + Vector2(0, 30)


# ---- Lava Breath

func _mouth(angle: float) -> Vector2:
	return Vector2(65.0 * cos(angle), 32.5 * sin(angle) - 17.5)


func _shows_lane(hero: Hero) -> void:
	var a := aim * PI / 4.0
	lane.mark(global_position + Crater.toward(a) * 24.0, BROAD, Crater.toward(a) * (clampf(Crater.far(hero.global_position, global_position) + 12.0, SPEWS[0], SPEWS[1]) - 24.0))
	lane.lean = GROUND.y


func _draws_breath(hero: Hero) -> void:
	_shows_lane(hero)
	_enter("inhales")


func _breathes_out(hero: Hero) -> void:
	lane.visible = false
	var to := ((hero.global_position - global_position) / GROUND).angle()
	var a := aim * PI / 4.0
	var side := signf(angle_difference(a, to))         # he has left already: it comes after him
	way = a if absf(angle_difference(a, to)) > LEADS * 0.6 else to - (side if side != 0.0 else 1.0) * LEADS
	wound = 0.0
	left_ = 0
	stream.up = _mouth(way)
	stream.way = way
	stream.reach = SPEWS[0]
	stream.thick = Vector2(4.4, 11.0)
	stream.falls = true
	stream.starts()
	_enter("breathes")


func _goes_round(hero: Hero, ms: int, dt: float) -> void:
	var to := (hero.global_position - global_position) / GROUND
	var off := angle_difference(way, to.angle())
	var by := clampf(off, -SPIN * dt, SPIN * dt)
	if ms < 120:
		by = 0.0
	way = wrapf(way + by, -PI, PI)
	if absf(off) > 0.04:                               # the one way, and on, and on
		wound = wound + by if signf(by) == signf(wound) or wound == 0.0 else by
	aim = posmod(roundi(way / (PI / 4.0)), 8)
	dir = aim
	stream.way = way
	stream.up = _mouth(way)
	stream.reach = _spat(move_toward(stream.reach, clampf(to.length() + 8.0, SPEWS[0], SPEWS[1]), 110.0 * dt))
	var end := stream.end()
	if ms > 200 and Game.now() - dripped > 180 and Crater.rim(end) > 4.0:
		dripped = Game.now()
		Crater.Puddle.lies(self, end + Vector2(randf_range(-6, 6), randf_range(-4, 4)))
	if ms > 420 and Game.now() - thrown > THROWN:      # as fast as that it doesn't keep all of it
		thrown = Game.now()
		Crater.Gob.flies(self, end, (end + Crater.toward(way + randf_range(-0.9, 0.9)) * randf_range(46, 116)).clamp(Vector2(Stage.LEFT + 24, 56), Vector2(Stage.RIGHT - 24, 280)))
	if ms > 160 and hero.sprite.position.y >= 0.0:
		var w := Vector2.from_angle(way)
		var along := to.dot(w)
		if along > 18.0 and along < stream.reach + 10.0 and absf(to.cross(w)) < BROAD or Crater.far(hero.global_position, end) < BROAD:
			harms(hero, "lava", global_position + Crater.toward(way) * maxf(0.0, along - 12.0))
	var lean := absf(wound) / TOO_MUCH
	if lean > 0.55 and ms / 150 != cracked:            # it slips
		cracked = ms / 150
		Crater.shards(get_parent(), global_position + Vector2(randf_range(-20, 20), 4), 1, Crater.BLACK, 20.0)
		Game.shake(1, 80)
	if lean >= 1.0:
		_topples()


func _spat(reach: float) -> float:
	## A column stops it.
	for i in range(8, int(reach / 4.0)):
		var p := global_position + Crater.toward(way) * i * 4.0
		if _walls().any(func(c): return c.grow(3).has_point(p)):
			return i * 4.0 - 4.0
	return reach


func _topples() -> void:
	stream.on = false
	cracked = 0
	Crater.puff(get_parent(), global_position + _mouth(way), 2)
	_enter("topples")


func _coughs() -> void:
	stream.on = false
	left_ = 0
	_enter("coughs")


# ---- The Tail

func _club() -> Vector2:
	return -Crater.toward(aim * PI / 4.0) * CLUB


func _turns_away(hero: Hero) -> void:
	_aims_club(hero)
	_enter("turns")


func _aims_club(hero: Hero) -> void:
	## It turns its back on him, and steps so that its club comes down on him, or as near to that as it gets.
	_face(global_position - hero.global_position)
	var here := from if state == "winds" else global_position
	goal = _stand(here.move_toward(hero.global_position - _club(), BACKS))
	at_ = goal + _club()
	marker.mark(at_, SMASH)
	marker.lean = GROUND.y
	lane.mark(goal + _club() * 0.4, SHAFT, _club() * 0.4)
	lane.lean = GROUND.y


func _clubs(hero: Hero) -> void:
	struck = true
	left_ = 0
	marker.land()
	lane.land()
	Game.shake(6, 320)
	Crater.rift(get_parent(), at_, 0)
	Crater.whump(get_parent(), at_, "THUMP!", -44.0)
	Crater.shards(get_parent(), at_, 8, Crater.BLACK, 0.0, 30.0)
	keys.rattles(at_, 6.0, 130.0)
	keys.dips(at_, 46.0)
	_spouts(hero, SPOUTS[1])
	if marker.holds(hero.global_position) or lane.holds(hero.global_position):
		harms(hero, "club", global_position)


# ---- Out of Its Skin

func _goes_dark() -> void:
	marker.visible = false
	lane.visible = false
	cracked = 0
	aim = 2 if aim in [1, 2, 3] else aim
	_enter("sheds")


func _sheds(hero: Hero, ms: int) -> void:
	if not struck and ms > 260:                        # so wide it will burst
		if not marker.visible:
			marker.mark(global_position, BURST)
			marker.lean = GROUND.y
		marker.progress = (ms - 260) / 1440.0
	for i in 3:                                        # it cracks: once, twice, and again
		if cracked == i and ms >= [900, 1150, 1400][i]:
			cracked += 1
			Game.shake(1 + i, 120)
			Crater.shards(get_parent(), global_position, 3 + 2 * i, Crater.HOT, 30.0, 18.0)
	if struck or ms < 1700:
		return
	struck = true                                      # and out!
	roused = true
	footprints = shades[1][0]
	high = 18.0
	turn_i = 0
	walked = false
	rest_ms = 240
	Game.shake(8, 520)
	if marker.holds(hero.global_position):
		harms(hero, "burst", global_position)
	marker.land()
	Crater.rift(get_parent(), global_position, 1)
	Crater.whump(get_parent(), global_position, "KRAAAK!", -96.0)
	for i in 8:
		Crater.thud(get_parent(), global_position + Crater.toward(i * PI / 4.0 + 0.4) * 66.0, 40)
	Crater.shards(get_parent(), global_position, 20, Crater.BLACK + Crater.HOT, 40.0, 22.0)
	keys.rattles(global_position, 7.0, 150.0)
	var spots := _places(hero)
	for i in PIECES:
		Crater.Lump.flies(self, global_position, spots[i], i % 4 if i < STAY else -1)
	Crater.OldTail.hops(self, global_position - Crater.toward(aim * PI / 4.0) * 30.0)


func _places(hero: Hero) -> Array:
	## Where the pieces come down: those that stay, with room between them; one where Lio is; and the others wherever.
	var out := []
	var all := [Vector2(-28, 150), Vector2(43, 172), Vector2(114, 206), Vector2(168, 142), Vector2(76, 240), Vector2(-14, 236), Vector2(176, 250), Vector2(262, 236), Vector2(268, 150), Vector2(-40, 196), Vector2(218, 122)]
	all.shuffle()
	for q: Vector2 in all:
		if out.size() < STAY and Crater.far(q, global_position) > 46.0 and _free(q, 30.0) and out.all(func(p): return Crater.far(p, q) > 60.0):
			out.append(q)
	while out.size() < STAY:
		var q := Vector2(randf_range(Stage.LEFT + 40, Stage.RIGHT - 40), randf_range(120, 262))
		if Crater.far(q, global_position) > 40.0 and _free(q, 24.0):
			out.append(q)
	out.append(hero.global_position)
	while out.size() < PIECES:
		out.append(Vector2(randf_range(Stage.LEFT + 26, Stage.RIGHT - 26), randf_range(70, 280)))
	return out


# ---- Swoop

func _lines_up(hero: Hero, dt: float) -> void:
	## It looks at him along one of its eight ways, and drifts aside till he is on it.
	_looks(hero)
	var w := Crater.toward(aim * PI / 4.0).normalized()
	var to := hero.global_position - global_position
	var aside := to - w * to.dot(w)
	global_position = _held(global_position + aside.limit_length(DRIFTS * dt))
	var end := _until(global_position, w)
	goal = end[0]
	blocked = end[1]
	lane.mark(global_position, WINGED, goal - global_position)
	lane.lean = GROUND.y
	glints.spots = [blocked.get_center() + Vector2(0, -22)] if blocked != null else []


func _sits(hero: Hero) -> void:
	## Out of breath; or, if it was its own breath, it takes another.
	cracked = 0
	if attack == "puff":
		if left_ > 0:
			_fills(hero)
		else:                                          # it is empty
			_coughs()
		return
	_seesaw(global_position, hero, true)
	_enter("pants")


func _flung(_hero: Hero) -> void:
	## He steps on the stone; and it goes up like nothing.
	keys.tips(true)
	glints.spots = []
	keys.rattles(keys.stone(), 4.0, 80.0)
	Crater.puff(get_parent(), keys.stone(), 1)
	Crater.say(get_parent(), keys.stone() + Vector2(0, -34), "WHUMP!", true)
	Game.shake(3, 200)
	_enter("flung")


func _falls_down(how: String, says: String) -> void:
	lift = 0.0
	Crater.whump(get_parent(), global_position, says, -52.0)
	keys.rattles(global_position, 5.0, 100.0)
	Game.shake(5, 300)
	_hurts(how)


func _skids(far: float) -> void:
	## It comes down, and skids: so far on, the way it faces.
	var on := Crater.toward(aim * PI / 4.0) * far
	lift = 0.0
	from = global_position
	goal = _seen(from + on, on)
	_enter("skids")


func _bonks() -> void:
	## Something stood in its way.
	stream.on = false
	marker.visible = false
	glints.spots = []
	cracked = 0
	var hit: Rect2 = blocked
	Crater.say(get_parent(), global_position + Vector2(0, -56), "BONK!", true)
	Crater.shards(get_parent(), (global_position + hit.get_center()) / 2.0, 12, Crater.BLACK + Crater.HOT, 8.0, 26.0)
	Game.shake(6, 340)
	keys.rattles(hit.get_center(), 5.0, 100.0)
	for r: Crater.Rubble in get_tree().get_nodes_in_group("rubble"):
		if hit.has_point(r.wall.global_position):
			r.breaks()
	from = global_position
	goal = _seen(from + (from - hit.get_center()).normalized() * 16.0, from - hit.get_center())
	_enter("bonks")
	_hurts("bonk")


# ---- PFFFFT

func _points(hero: Hero, dt: float) -> void:
	## First its fire at him; then its rump, and, as it floats, right into line with him.
	var to := hero.global_position - global_position
	_face(to if left_ > 1 else -to)
	var w := Crater.toward(aim * PI / 4.0)
	var back := -w.normalized()
	if left_ == 1:
		global_position = _held(global_position + (to - back * to.dot(back)).limit_length(DRIFTS * dt))
	marker.fan(global_position, JET, w, FAN, GROUND.y)
	var end := _until(global_position, back)
	goal = end[0]
	blocked = end[1]
	lane.mark(global_position, WINGED if left_ == 1 else 9.0, goal - global_position)
	lane.lean = GROUND.y
	lane.aims = left_ > 1                              # (that way it only flies)
	glints.spots = [blocked.get_center() + Vector2(0, -22)] if blocked != null else []


func _fills(hero: Hero) -> void:
	_points(hero, 0.0)
	_enter("fills")


func _lets_go() -> void:
	from = global_position
	marker.land()
	glints.spots = []
	stream.up = MOUTH[dir]
	stream.way = dir * PI / 4.0
	stream.reach = JET
	stream.thick = Vector2(4.0, 13.0)
	lit = 0
	stream.falls = false
	stream.starts()
	dripped = Game.now()
	Game.shake(3, 300)
	Crater.say(get_parent(), global_position + Vector2(0, -64), "PFFFFT!")
	_enter("jets")


func _jets(hero: Hero, ms: int, dt: float) -> void:
	global_position = global_position.move_toward(goal, THRUST * minf(1.0, 0.35 + ms / 260.0) * dt)
	lift = 7.0 * minf(1.0, ms / 120.0) + 2.0 * sin(ms * 0.03)
	var w := Vector2.from_angle(dir * PI / 4.0)
	var to := (hero.global_position - global_position) / GROUND
	if left_ == 1 and not struck and to.length() < WINGED + 6.0:
		struck = harms(hero, "rump", global_position + w * GROUND * 40.0)
	if ms >= BLOWS:
		stream.reach = maxf(66.0, stream.reach - 280.0 * dt)
		return
	if marker.holds(hero.global_position) and hero.sprite.position.y >= 0.0:                      # (its breath burns where the fan was, however far it has flown from there)
		harms(hero, "jet", from)
	if Game.now() - dripped > 74:
		dripped = Game.now()
		var at := from + (w * randf_range(40.0, 144.0)).rotated(randf_range(-0.43, 0.43)) * GROUND
		if Crater.rim(at) > 6.0:
			Crater.Puddle.lies(self, at)
	while lit < mini(7, ms / 32):                      # and where it goes the floor burns
		lit += 1
		for off: float in [-0.38, 0.0, 0.38]:
			var at := from + (w * (14.0 + 21.0 * lit)).rotated(off + (0.14 if lit % 2 else -0.14)) * GROUND
			if Crater.rim(at) > 4.0:
				Smithy.once(get_parent(), "blaze", Vector2i(72, 64), Vector2i(36, 54), at + Vector2(0, 2), lit % 2, 0, 58)


# ---- its end

func on_death() -> void:
	marker.visible = false
	lane.visible = false
	shore.visible = false
	for s in stars:
		s.visible = false
	stream.on = false
	keys.parts()
	glints.spots = []
	for n in get_tree().get_nodes_in_group("crater"):
		if n is Crater.OldTail:
			n.fall.call_deferred()
		elif n is Crater.Lump:
			n.stays = -1
		elif n is Crater.Spout:
			n.queue_free()
	create_tween().tween_property(self, "lift", 0.0, 0.26)
	var hero := get_tree().get_first_node_in_group("hero") as Node2D
	create_tween().tween_property(self, "global_position", _seen(global_position, global_position - hero.global_position if hero else Vector2.DOWN), 0.26).set_ease(Tween.EASE_OUT)
	super()


func _free_it(hero: Hero) -> void:
	super(hero)
	shadow.texture = blob(23, 9)                       # (its picture is wide, because it flies in it)
