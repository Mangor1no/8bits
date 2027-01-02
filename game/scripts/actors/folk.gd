class_name Folk
extends Foe
## One of the shadow folk, the people whom the Night has taken: drawn by hand and smaller than Lio (art/src/handdrawn/shades). Or one of
## the small creatures that live round the town (art/src/handdrawn/meadow): they have only had enough, and are off (`ends`).
## Or a beast of the hills and woods (art/src/handdrawn/beasts). Each kind fights in its own way: `fight` in shadows.json, the same numbers that the preview page plays (combat-mobs.js, where
## it says what the words mean). A move is a row of beats: first it tells (its wind-up, and red on the floor where it will
## strike), then it does it. A blow breaks what it is about to do, but not a third time at once: then it is braced.

const HARM := 0.4                                      # the page's Lio has more HP
const RISES := 620                                     # ms: it comes up out of the ground
const AFTER := 240                                     # they begin one after the other, so far apart
const FLINCHES := 2                                    # so many blows within so many ms break its own; then it is braced for so long
const WITHIN := 1300
const BRACED := 1500
const REST := 380
const LIES := 900                                      # ms: what it was lies there; then it blinks out
const BLINKS := 480
const ARM := 0.85                                      # nearer to him than so much of its reach, it steps back
const SHIELD := 75.0                                   # degrees to either side of a guard's way: there next to nothing gets through
const LEADS := 60.0                                    # px: so far ahead of him they aim at the most
const WALKS := 76.0                                    # px/s: (he does)
const STRONGER := 31.0                                 # so many times the game's are the page's strengths: for who has no fight of its own
const FASTER := 1.35                                   # so much, for who has heard the drum

static var next_of_all := 0

var fight: Dictionary
var move: Dictionary = {}                              # what it does,
var beat: Dictionary = {}                              # and which part of it
var beat_i := 0
var tells_from := 0
var hit_at := 0
var ends_at := 0
var did := false
var aim := PI / 2.0
var mark := Boss.Marker.new()
var goes: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]            # from here to there, with the blow
var again: Dictionary = {}                             # its moves: when it can do each of them again
var hunts_since := 0
var backs := false                                    # it steps back
var felt: Array = []                                   # when it was struck
var braced := 0
var risen := 0
var gone := false
var under := false                                     # it is under the floor: nobody can strike it there
var up := 0.0                                          # px over the ground
var landed := false
var kept: Array = []                                   # the pictures of its effects, so that none is loaded in a fight
var row: Row                                           # the places that will go up one after the other (walks)
var trail: FX.Vfx                                      # what goes with it (runs)
var rolled: Array = []                                 # which of its rings have hit him (rolls)
var fast_until := 0
var fast_fx := ""
var fast_shown := 0
var gained := 0.0                                      # ms: so far its walk is ahead


func _init() -> void:
	mark.z_index = -1
	mark.visible = false


func _ready() -> void:
	super()
	fight = info["fight"]
	stats["speed"] = float(fight["speed"])
	max_hp = int(fight["game_hp"])
	hp = max_hp
	high = float(fight["top"]) * 0.45
	girth = float(fight["r"])
	add_to_group("horde")
	if info.has("looks"):                              # not all of a kind look alike
		base_sheet = Game.tex(info["looks"].pick_random())
		sprite.texture = base_sheet
	for a: Array in info["anims"].values():
		if a.size() > 3:
			kept.append(Game.tex(a[3]))
	var shown := [fight.get("ends", "mob-burn"), "mob-hit"]
	for m: Dictionary in fight["moves"]:
		again[m["id"]] = Game.now() + randi_range(0, int(m["every"][0]) / 2)
		for b: Dictionary in m["beats"]:
			shown.append_array(_effects(b) + _effects(b.get("stays", {})) + (["mob-clang"] if b["does"] == "guard" else []))
			shown.append_array(_effects(b.get("fast", {})))
			for k: String in ["what", "trail", "falls"]:
				if b.has(k):
					shown.append(b[k])
			for n: Dictionary in b.get("again", []):
				shown.append_array(_effects(n))
	shown.append_array(_effects(fight.get("last", {})))
	for n: String in shown:
		kept.append(FX.Vfx.sheets_of(n))
	get_parent().add_child.call_deferred(mark)
	if aggro <= 0.0 or comes:                          # (who roams the land stands there already)
		risen = Game.now() + RISES
		FX.vfx(get_parent(), fight.get("rises", "mob-rise"), position)
		_up()


func _exit_tree() -> void:
	mark.queue_free()
	if row:
		row.queue_free()


func _up() -> void:
	var k := clampf(float(risen - 120 - Game.now()) / float(RISES - 220), 0.0, 1.0)
	if fight.has("lands"):                             # a goose comes down out of the air,
		sink(-k * k * float(fight["lands"]))
		return
	sink(k * (float(fight["top"]) + 2.0))             # all the others up out of the ground
	shadow.visible = k < 0.5


func _quick() -> float:
	return FASTER if Game.now() < fast_until else 1.0  # (it has heard the drum)


func anim_time() -> int:
	return super() + (roundi(gained) if anim == "walk" else 0)


func hears(what: Dictionary) -> void:
	fast_until = Game.now() + int(what["ms"])
	fast_fx = what["fx"]


func _drops() -> void:
	## (what is in the air then falls)
	move = {}
	beat = {}
	mark.visible = false
	trail = null
	if row:
		row.queue_free()
		row = null
	_hides(false)
	collision_mask = stops


func _hides(yes: bool) -> void:
	if yes == under:
		return
	under = yes
	shadow.visible = not yes
	collision_layer = 0 if yes or dead else FOES
	collision_mask = WALLS if yes else stops
	if yes:
		remove_from_group("foe")
	else:
		add_to_group("foe")


func big() -> bool:
	## Too heavy to be pushed, and no blow breaks what it does (a boar, a treant).
	return fight.has("big")


func guards() -> bool:
	return not move.is_empty() and did and beat["does"] == "guard"


func take_hit(damage: int, from: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if under:
		return
	if big():
		tier = tier.duplicate()
		tier["knockback_px"] = 0
	var to := from - global_position
	if guards() and absf(angle_difference(aim, to.angle())) < deg_to_rad(SHIELD):
		damage = maxi(1, damage / 10)
		stun_ms = 0
		tier = tier.duplicate()
		tier["knockback_px"] = 0
		FX.vfx(get_parent(), "mob-clang", global_position + to.normalized() * Vector2(8, 5) - Vector2(0, 11))
	super(damage, from, tier, stun_ms)


func on_hit() -> void:
	var t := Game.now()
	if hp > 0 and not move.is_empty():
		if t >= hit_at + int(beat.get("air", 0)) or t < braced or beat.has("steady") or big():
			return                                     # its blow is on its way
		felt = felt.filter(func(w: int) -> bool: return t - w < WITHIN) + [t]
		if felt.size() > FLINCHES:
			braced = t + BRACED
			felt = []
			return
		_drops()
		next_attack = maxi(next_attack, t + REST)
	anim = ""
	play("hurt")


func on_death() -> void:
	_drops()
	sink(-up)
	anim = ""
	play("death")
	if shadow:
		shadow.visible = false
	FX.vfx(get_parent(), fight.get("ends", "mob-burn"), global_position)
	if fight.has("last"):
		var keg := Keg.new()
		keg.of(self, fight["last"])
		get_parent().add_child(keg)


func vanishes() -> void:
	## Nothing is left of it.
	dead = true
	collision_layer = 0
	_drops()
	if not gone:
		gone = true
		died.emit()
	queue_free()


func _physics_process(dt: float) -> void:
	update_hit_reactions()
	if frozen():
		return
	var t := Game.now()
	if t < fast_until and not dead:
		gained += dt * 1000.0 * (FASTER - 1.0)          # (and its feet keep up)
		if t >= fast_shown:
			fast_shown = t + 460
			FX.vfx(self, fast_fx, Vector2.ZERO)
	if up > 0.0 and move.is_empty():
		up = maxf(0.0, up - 200.0 * dt)
		sink(-up)
	if dead:
		_lies()
		return
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	velocity = Vector2.ZERO
	backs = false
	if t < risen:
		_up()
		if hero:
			aim = (hero.global_position - global_position).angle()
	elif not move.is_empty():
		_acts(hero, dt)
	elif anim == "hurt" and t < stun_until:
		pass
	else:
		if anim == "hurt":
			play(rest_anim)
		var to := hero.global_position - global_position if hero else Vector2.INF
		if lured():
			_heeds()
			aim = (lure.global_position - global_position).angle()
		elif hero == null or hero.dead or aggro > 0.0 and (not roused and to.length() > aggro * (1.0 if hunts_since == 0 else 1.6) or led_astray()):
			hunts_since = 0
			_roam(t)
			aim = dir * PI / 4.0
		else:
			if hunts_since == 0:
				hunts_since = t
			_hunts(hero, to)
	dir = dir8(Vector2.from_angle(aim))
	if t >= risen and up == 0.0 and not under:
		velocity += _apart(hero)
	move_and_slide()
	if not move.is_empty() and did:                    # what goes with it goes where it is now
		if beat["does"] == "hunts":
			mark.position = global_position.round()
		if is_instance_valid(trail):
			trail.position = global_position.round()
	_frame(info["anims"][anim], anim == rest_anim or anim == "walk" or not beat.is_empty() and beat.has("loop" if did else "winds"))


func _frame(a: Array, loop: bool) -> void:
	super(a, loop)
	if backs:
		set_frame(int(a[0]) + dir, int(a[1]) - 1 - anim_time() / int(a[2]) % int(a[1]))


func _lies() -> void:
	var a: Array = info["anims"]["death"]
	var after := anim_time() - int(a[1]) * int(a[2])
	_frame(a, false)
	if after >= 0 and not gone:
		gone = true
		died.emit()
	sprite.visible = after < LIES or (after / 60) % 2 == 1
	if after > LIES + BLINKS:
		queue_free()


static func far(to: Vector2) -> float:
	## How far that is over the ground, which is seen at a slant.
	return (to / Vector2(1, Boss.Marker.FLAT_RING)).length()


func busy() -> bool:
	return not move.is_empty()


func _turn_is_mine(to: Vector2) -> bool:
	if aggro > 0.0:
		return super(to)
	var nearer := 0
	for f: Folk in get_tree().get_nodes_in_group("horde"):
		if f != self and not f.dead and (not f.move.is_empty() or f.global_position.distance_to(global_position + to) < to.length()):
			nearer += 1
	return nearer < AT_ONCE


func _hunts(hero: Hero, to: Vector2) -> void:
	var t := Game.now()
	var d := far(to)
	var mine := _turn_is_mine(to)
	aim = to.angle()
	var behind := _behind(to)                          # (then it comes round that first: nobody strikes through a house)
	if mine and not behind and t >= next_attack and t >= next_of_all:
		for m: Dictionary in fight["moves"]:
			if t >= int(again[m["id"]]) and d <= float(m["far"]) and d >= float(m.get("near", 0)):
				_begin(hero, m)
				return
	var v := float(stats["speed"]) * _quick() * (1.5 if aggro > 0.0 and d > FAR_OFF else 1.0)
	var goal := hero.global_position
	var waits := not behind and (d <= float(fight["keep"][1]) if fight.has("keep") else not mine and d < NEAR and off == 0.0)
	if behind:
		pass
	elif fight.has("keep"):                            # who fights from afar keeps so far from him, and goes round him meanwhile
		var near := float(fight["keep"][0])
		var most := float(fight["keep"][1])
		if d < near:
			goal = global_position - to.normalized().rotated(round_ * 0.5) * 20.0
		elif d <= most:
			goal = hero.global_position + (-to).normalized().rotated(round_ * 0.25) * (near + most) / 2.0
			v *= 0.6
	elif not mine:                                     # not its turn: round him, at a distance
		goal = hero.global_position + (-to).normalized().rotated(round_ * 0.38) * Vector2(1, 0.8) * Game.TILE * 3.2
		v *= 0.65
	elif d <= _reach():
		backs = d < _reach() * ARM                     # (its eyes stay on him)
		play("walk" if backs else rest_anim)
		if backs:
			velocity = -to.normalized() * v * 0.7
		return
	var way := goal - global_position
	if way.length() < 3.0:
		play(rest_anim)
		return
	velocity = way.normalized() * v
	play("walk")
	if not waits:                                      # on its way to him
		velocity = _past(velocity, way)
	elif test_move(global_transform, velocity * 0.1):  # round him: at a wall it turns back
		round_ = -round_


func _reach() -> float:
	var least := INF
	for m: Dictionary in fight["moves"]:
		if int(m["every"][1]) == 0:
			least = minf(least, float(m["far"]))
	return maxf(12.0, least - 7.0)


# ---- a move, beat by beat
func _begin(hero: Hero, m: Dictionary) -> void:
	move = m
	beat_i = 0
	next_of_all = Game.now() + AFTER
	again[m["id"]] = Game.now() + randi_range(int(m["every"][0]), int(m["every"][1]))
	_tells(hero)


func _tells(hero: Hero) -> void:
	beat = move["beats"][beat_i]
	tells_from = Game.now()
	hit_at = tells_from + roundi(float(beat["tell"]) / _quick())
	did = false
	if hero:
		aim = (hero.global_position - global_position).angle()
	if beat.has("wind"):
		anim = ""
		play(beat["wind"])
	trail = null
	if beat.get("shape", "") in ["row", "rain"]:
		row = Row.new()
		row.of(beat, hit_at - tells_from)
		get_parent().add_child(row)
	mark.visible = false
	_hides(beat.has("hidden"))
	collision_mask = WALLS if under else stops
	_marks(hero)


func _way(ang: float, px: float) -> Vector2:
	## So far it can go that way before something is in it.
	var way := Vector2.from_angle(ang) * px
	if px < 1.0:
		return Vector2.ZERO
	var mask := collision_mask
	collision_mask = WALLS
	var wall := move_and_collide(way, true)
	collision_mask = mask
	return wall.get_travel() if wall else way


func _aimed(hero: Hero) -> Vector2:
	## Where he is, or (lead) where he will be when it lands, if he runs on as he does.
	var px := 0.0
	if beat.get("at") is String and beat["at"] == "lead":
		px = minf(LEADS, minf(WALKS, hero.velocity.length()) * float(maxi(0, hit_at - Game.now()) + int(beat.get("air", 0))) / 1000.0)
	return hero.global_position + hero.velocity.normalized() * px


func _marks(hero: Hero) -> void:
	## Where this beat will strike, as it stands and looks now.
	var at := global_position
	var ahead := Vector2.from_angle(aim)
	var full := clampf((hero.global_position - at).length() - 15.0, 0.0, float(beat.get("go", 0.0))) if hero else 0.0
	var to := at + _way(aim, full)
	var filled := mark.progress if mark.visible else 0.0
	match beat.get("shape", ""):
		"fan":
			mark.fan(to, float(beat["r"]), ahead, deg_to_rad(float(beat["half"])))
		"disc":
			var spot := _aimed(hero) if hero and beat.get("at") is String else to + ahead * float(beat.get("at", 0.0)) * Vector2(1, 0.8)
			mark.mark(spot, float(beat["r"]))
			if beat["does"] == "leap":                   # beside him, on its own side
				to = spot - (spot - at).normalized() * float(beat.get("short", 11.0)) * Vector2(1, 0.8)
		"lane":                                         # it goes so far with it (go), or all of it
			var end := at + _way(aim, float(beat["len"]))
			mark.mark(at, float(beat["w"]), end - at)
			if not beat.has("go"):
				to = end
		"row":
			row.lay(at, ahead, _way(aim, float(beat["first"]) + float(beat["step"]) * (int(beat["n"]) - 1)).length())
			mark.visible = false
		"rain":                                         # the first on him, the others round him
			row.falls(_aimed(hero) if hero else to)
			mark.visible = false
		"lanes":
			mark.several(at, float(beat["w"]), PackedVector2Array(range(int(beat["n"])).map(func(i: int) -> Vector2: return _way(_lane(i), float(beat["len"])))))
		"cross":                                        # two lines that cross each other there
			mark.several(_aimed(hero) if hero else to, float(beat["w"]), PackedVector2Array(range(4).map(func(i: int) -> Vector2:
				return Vector2.from_angle(deg_to_rad(float(beat["turn"])) + i * PI / 2.0) * float(beat["len"]) * Vector2(1, Boss.Marker.FLAT_RING))))
		"ring":                                         # at its feet one is safe
			mark.mark(at, float(beat["r"]))
			mark.hole = float(beat["first"]) - float(beat["w"])
		_:
			mark.visible = false
	mark.progress = filled
	goes = [at, to]


func _lane(i: int) -> float:
	return aim + deg_to_rad((i - (int(beat["n"]) - 1) / 2.0) * float(beat["spread"]))


func _acts(hero: Hero, dt: float) -> void:
	var t := Game.now()
	if t < hit_at:                                     # it draws back; until shortly before the blow it goes on turning to him
		if hit_at - t > int(beat.get("lock", 170)) and hero:
			var to := (hero.global_position - global_position).angle()
			if absf(angle_difference(to, aim)) > 0.07 or global_position.distance_to(goes[0]) > 2.0 or beat.get("at") is String:
				aim = to
				_marks(hero)
		mark.progress = float(t - tells_from) / float(hit_at + int(beat.get("air", 0)) - tells_from)
		if row:
			row.fills(t - tells_from)
		return
	if not did:
		did = true
		ends_at = hit_at + int(beat["ms"])
		goes[0] = global_position
		anim = ""
		play(beat["play"])
		_does(hero)
		if dead:                                       # (it went up with its blow)
			return
	_goes_on(hero, dt)
	if t >= ends_at:
		if beat_i + 1 < move["beats"].size():
			beat_i += 1
			_tells(hero)
		else:
			_drops()
			next_attack = t + roundi(randi_range(int(fight["rest"][0]), int(fight["rest"][1])) / _quick())


func _does(hero: Hero) -> void:
	landed = false
	match beat["does"]:
		"strike":
			_hides(false)
			_strikes(hero)
		"dive":
			_hides(true)
		"throws":
			var thrown := Thrown.new()
			thrown.of(self, hero, beat, mark.position, hit_at - tells_from)
			mark.visible = false
			get_parent().add_child(thrown)
		"walks":
			row.goes()
			row = null
		"shoots":                                      # they fly by themselves, and the red goes with them
			var flight := Flight.new()
			flight.of(self, beat, mark.bands, range(int(beat["n"])).map(_lane))
			mark.visible = false
			get_parent().add_child(flight)
		"rolls":
			rolled = []
			mark.progress = 1.0
			Game.shake(float(beat.get("shake", 0)), 130)
		"runs":                                        # through them all
			collision_mask = WALLS
			mark.progress = 1.0
			if beat.has("trail"):
				trail = FX.vfx(get_parent(), beat["trail"], global_position, dir8(Vector2.from_angle(aim)))
				trail.around(self)
		"hunts":
			mark.mark(global_position, float(beat["r"]))
		"bursts":
			_strikes(hero)
			Game.shake(float(beat["shake"]), 260)
			blasts(self, mark.position, beat)
			vanishes()


func _strikes(hero: Hero) -> void:
	## Here it lands: what is red is hit.
	mark.land()
	for n: String in _effects(beat):                   # one with directions hangs round it, any other lies on the red
		if FX.info(n)["dirs"]:
			var fx := FX.vfx(get_parent(), n, goes[1], dir8(Vector2.from_angle(aim)))
			if not beat.has("flat"):
				fx.around(self)
		else:
			FX.vfx(get_parent(), n, mark.position)
	_harms(hero, mark, goes[0])
	if beat.has("fast"):                              # whoever of them is near enough hears it
		for f: Folk in get_tree().get_nodes_in_group("horde"):
			if f != self and not f.dead and far(f.global_position - global_position) <= float(beat["fast"]["r"]):
				f.hears(beat["fast"])
	if beat.has("stays"):
		var pool := Pool.new()
		pool.position = mark.position
		pool.of(beat["stays"])
		get_parent().add_child(pool)


func _goes_on(hero: Hero, dt: float) -> void:
	var t := Game.now()
	var to := hero.global_position - global_position if hero else Vector2.ZERO
	match beat["does"]:
		"strike":                                      # it goes on with its blow: fast, then braking
			var k := minf(1.0, float(t - hit_at) / 100.0)
			velocity = (goes[0].lerp(goes[1], 1.0 - (1.0 - k) * (1.0 - k)) - global_position) / dt if k < 1.0 else Vector2.ZERO
		"leap":                                        # it flies to the red, which stays there till it lands
			if landed:
				return
			var k := minf(1.0, float(t - hit_at) / float(beat["air"]))
			global_position = goes[0].lerp(goes[1], k)
			up = 4.0 * float(beat["up"]) * k * (1.0 - k)
			sink(-up)
			mark.progress = float(t - tells_from) / float(hit_at + int(beat["air"]) - tells_from)
			if k >= 1.0:
				landed = true
				_strikes(hero)
		"dive":                                        # it runs along under the floor till it is under him
			aim = to.angle()
			velocity = to.normalized() * minf(float(beat["speed"]) * minf(1.0, 0.3 + float(t - hit_at) / 250.0), to.length() / dt)
			if to.length() < 5.0:
				ends_at = t
		"guard":
			if _comes(to, dt):
				ends_at = t                            # there: on to the next
			elif t >= ends_at:
				beat_i = move["beats"].size()          # it never got to him
		"hunts":                                       # (and if this one never does, it goes up all the same)
			if _comes(to, dt):
				ends_at = t
		"rolls":
			_rolls(hero, t)
		"runs":                                        # all of the lane, and whom it passes it hits, once
			if not mark.visible:
				return
			var k := minf(1.0, float(t - hit_at) / maxf(150.0, float(beat["run"]) * goes[0].distance_to(goes[1]) / float(beat["len"])))
			velocity = (goes[0].lerp(goes[1], 1.0 - pow(1.0 - k, 1.4)) - global_position) / dt
			if not landed and hero and far(to) <= float(beat["w"]) + 5.0 and mark.holds(hero.global_position):
				landed = true
				_harms(hero, mark, global_position)
			if k >= 1.0:
				mark.visible = false


func _rolls(hero: Hero, t: int) -> void:
	## Whom does one of its rings run over?
	if not mark.visible:
		return
	var n := int(beat["n"])
	var k := 0.0
	for i in n:
		k = float(t - hit_at - i * int(beat["gap"])) / float(beat["roll"])
		if k < 0.0:
			break
		if rolled.size() <= i:
			rolled.append(false)
			for name_: String in _effects(beat):
				FX.vfx(get_parent(), name_, goes[0])
		var at := lerpf(float(beat["first"]), float(beat["r"]), k)
		if k <= 1.0 and not rolled[i] and hero and absf(far(hero.global_position - goes[0]) - at) <= float(beat["w"]):
			rolled[i] = _harms(hero, mark, goes[0])
	if k > 1.0:
		mark.visible = false


func _comes(to: Vector2, dt: float) -> bool:
	## It comes at him, and turns only so fast. Is it there?
	var turn := angle_difference(aim, to.angle())
	var most := deg_to_rad(float(beat["turns"])) * dt
	aim += clampf(turn, -most, most)
	if far(to) <= float(beat["until"]):
		return absf(turn) < 0.87
	if Game.now() < ends_at:
		velocity = Vector2.from_angle(aim) * float(beat["speed"]) * _quick()
	return false


func throws(b: Dictionary) -> bool:
	## It is still about it: what it threw is on its rope.
	return not move.is_empty() and did and is_same(beat, b)


func goes_on(b: Dictionary) -> bool:
	## Or it has gone on to what comes after that.
	return not move.is_empty() and move["beats"].any(func(o: Dictionary) -> bool: return is_same(o, b))


func hand() -> Vector2:
	## Where the hand is that holds the rope (sheets.py: HOLDS), from its feet.
	if not info.get("holds", {}).has(anim):
		return Vector2.INF
	var each: Array = info["holds"][anim][dir]
	var at: Array = each[mini(anim_time() / int(info["anims"][anim][2]), each.size() - 1)]
	return Vector2(at[0], at[1])


static func _effects(b: Dictionary) -> Array:
	var fx: Variant = b.get("fx", [])
	return fx if fx is Array else [fx]


func _harms(hero: Hero, area: Boss.Marker, from: Vector2) -> bool:
	return harms(hero, area, from, beat)


static func harms(hero: Hero, area: Boss.Marker, from: Vector2, b: Dictionary) -> bool:
	## Lio, if he stands in it: he is thrown so far (push below 0: he is pulled). True if it hurt him.
	if hero == null or hero.dead or not area.holds(hero.global_position):
		return false
	var before := hero.hp
	var push := float(b.get("push", 0 if b.has("slow") else 6))
	hero.take_hit(roundi(float(b["dmg"]) * HARM), from if push >= 0.0 else hero.global_position * 2.0 - from,
		{"flash_frames": 2, "knockback_px": absf(push), "hitstop_ms": 50, "shake_px": float(b.get("shake", 2)), "shake_ms": 130}, 0)
	if hero.hp < before:
		FX.vfx(hero, "mob-hit", Vector2(0, -13))
	return hero.hp < before


static func blasts(who: Folk, at: Vector2, b: Dictionary) -> void:
	## What goes up is no friend of theirs: it costs each of them the same share of its strength as on the page.
	for n: Node in Game.get_tree().get_nodes_in_group("foe"):
		var f := n as Foe
		if f == null or f == who or f.dead or far(f.global_position - at) > float(b["r"]) + 6.0:
			continue
		var share := float(f.info["fight"]["game_hp"]) / float(f.info["fight"]["hp"]) if f is Folk else 1.0 / STRONGER
		f.take_hit(roundi(float(b["foes"]) * share), at, {"flash_frames": 3, "knockback_px": 20, "hitstop_ms": 60}, 220)


class Row extends Node2D:
	## The ground goes up in one place after the other, away from who strikes it: all of them are shown as it draws back, and then they go by themselves.
	var b: Dictionary
	var marks: Array[Boss.Marker] = []
	var told := 1                                      # ms: so long it is shown before the first of them goes
	var from := Vector2.ZERO
	var born := -1
	var i := 0
	var struck := false
	var after := 0                                     # (rain) ms from the shot to the first of them
	var round_him: Array[Vector2] = []
	var seen := 0                                      # so many of them are on their way down
	var early := 0

	func of(beat_: Dictionary, told_: int) -> void:
		b = beat_
		told = told_
		after = int(b.get("after", 0))
		if b.has("falls"):
			var what := FX.info(b["falls"])
			early = roundi(float(what["frames"]) * 1000.0 / float(what["fps"]))
		if b.has("round"):
			var turned := randf() * TAU
			for k in int(b["n"]) - 1:
				round_him.append(Vector2.from_angle(turned + (k + 0.25 * randf()) * TAU / (int(b["n"]) - 1)) * float(b["round"]) * randf_range(0.75, 1.0) * Vector2(1, Boss.Marker.FLAT_RING))
			round_him.shuffle()
			round_him.push_front(Vector2.ZERO)
		for k in int(b["n"]):
			var m := Boss.Marker.new()
			m.z_index = -1
			marks.append(m)
			add_child(m)

	func _ready() -> void:
		add_to_group("thrown")

	func lay(at: Vector2, way: Vector2, most: float) -> void:
		## most: so far there is floor that way
		from = at
		for k in marks.size():
			var d := float(b["first"]) + float(b["step"]) * k
			marks[k].mark(at + way * d, float(b["r"]))
			marks[k].visible = k == 0 or d <= most + 4.0

	func falls(at: Vector2) -> void:
		for k in marks.size():
			marks[k].mark(at + round_him[k], float(b["r"]))

	func fills(ms: int) -> void:
		for k in marks.size():
			if marks[k].landed_at < 0:
				marks[k].progress = float(ms) / float(told + after + k * int(b["late"]))

	func goes() -> void:
		born = Game.now()

	func _physics_process(_dt: float) -> void:
		if born < 0:
			return
		var ms := Game.now() - born
		fills(told + ms)
		while b.has("falls") and seen < marks.size() and ms >= after + seen * int(b["late"]) - early:
			FX.vfx(get_parent(), b["falls"], marks[seen].position)
			seen += 1
		while i < marks.size() and ms >= after + i * int(b["late"]):
			var m := marks[i]
			i += 1
			if not m.visible:
				continue
			m.land()
			for n: String in Folk._effects(b):
				FX.vfx(get_parent(), n, m.position)
			if not struck:
				struck = Folk.harms(get_tree().get_first_node_in_group("hero") as Hero, m, m.position if round_him else from, b)
		if ms > after + marks.size() * int(b["late"]) + 100:
			queue_free()


class Flight extends Node2D:
	## What it has shot: each flies along its own red lane, low over the ground, and hits whom it passes. At the end it sticks there, or hangs
	## in the air for a moment (back) and comes home, and hits again.
	const NEAR := 8.0
	const EDGE := Color8(0x16, 0x0E, 0x22)
	const AIR := Color8(0xD6, 0xB8, 0xFF)
	const PALE := Color8(0xF1, 0xE8, 0xDA)
	const SHAFT := {-6: PALE, -5: PALE, -4: Color8(0xD5, 0x52, 0x4B), 4: Color8(0xE6, 0xEE, 0xFA), 5: Color8(0xE6, 0xEE, 0xFA)}
	const WOOD := Color8(0xC8, 0x95, 0x5E)

	var b: Dictionary
	var mark := Boss.Marker.new()
	var from := Vector2.ZERO
	var born := 0
	var all: Array[Dictionary] = []                    # each: to, ang, at, leg (0 out, 1 it hangs there, 2 home), had, gone, node

	func of(who: Folk, beat_: Dictionary, lanes: PackedVector2Array, angs: Array) -> void:
		b = beat_
		from = who.global_position
		born = Game.now()
		mark.z_index = -1
		mark.several(from, float(b["w"]), lanes)
		mark.progress = 1.0
		add_child(mark)
		for i in lanes.size():
			var one := One.new()
			one.of(b, angs[i])
			one.visible = false
			all.append({"to": lanes[i], "ang": angs[i], "at": from, "leg": 0, "had": false, "gone": false, "node": one})

	func _ready() -> void:
		add_to_group("thrown")
		for p in all:                                  # (each stands among the others where it is over the ground)
			get_parent().add_child.call_deferred(p["node"])

	func _exit_tree() -> void:
		for p in all:
			if is_instance_valid(p["node"]):
				p["node"].queue_free()

	func _physics_process(_dt: float) -> void:
		var ms := float(Game.now() - born)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		var back := float(b.get("back", 0))
		for p in all:
			if p["gone"]:
				continue
			var way: Vector2 = p["to"]
			var out := maxf(NEAR, way.length()) / float(b["v"]) * 1000.0
			var home := ms - out - back
			var leg := 0 if ms < out else 1 if home < 0.0 else 2
			if leg != p["leg"]:
				p["leg"] = leg
				p["had"] = false
				if leg == 1 and back:
					_ends(from + way, 0)
			var k := minf(1.0, ms / out)
			if back:
				k = 1.0 - pow(1.0 - k, 1.6) if leg == 0 else 1.0 if leg == 1 else maxf(0.0, 1.0 - pow(home / out, 1.6))
			var at := from + way * k
			p["at"] = at
			var one: Node2D = p["node"]
			one.position = at.round()
			one.visible = true
			if leg != 1 and not p["had"] and hero and Folk.far(hero.global_position - at) <= float(b["w"]):
				p["had"] = Folk.harms(hero, mark, at - way.normalized() * (-24.0 if leg == 2 else 24.0), b)
			if leg == 2 and k <= 0.0 or not back and k >= 1.0:
				p["gone"] = true
				one.queue_free()
				if not back:
					_ends(at, Actor.dir8(Vector2.from_angle(p["ang"])))
		if all.all(func(p: Dictionary) -> bool: return p["gone"]):
			queue_free()

	func _ends(at: Vector2, facing: int) -> void:
		for n: String in Folk._effects(b):
			FX.vfx(get_parent(), n, at, facing)

	class One extends Node2D:
		## One of them, so high over its shadow.
		var b: Dictionary
		var ang := 0.0
		var what: Dictionary
		var born := 0
		var picture: Sprite2D

		func of(beat: Dictionary, way: float) -> void:
			b = beat
			ang = way
			born = Game.now()
			add_child(Actor.make_shadow(Vector2i(9, 5)))
			if b.has("bolt"):
				return
			what = FX.info(b["what"])
			picture = Sprite2D.new()
			picture.texture = Game.tex("fx/" + what["sheets"]["front"])
			picture.hframes = int(what["cols"])
			picture.vframes = picture.texture.get_height() / int(what["frame"][1])
			picture.centered = false
			picture.offset = -Vector2(what["anchor"][0], what["anchor"][1])
			picture.position = Vector2(0, -float(b["high"]))
			add_child(picture)

		func _process(_dt: float) -> void:
			if picture:
				picture.frame = int((Game.now() - born) * float(what["fps"]) / 1000.0 + get_index()) % int(what["frames"])

		func _draw() -> void:
			## An arrow, whichever way it flies: pixel by pixel, a dark line round it, and the air behind it.
			if not b.has("bolt"):
				return
			var way := Vector2.from_angle(ang)
			var on := Vector2(0, -float(b["high"]))
			for d: int in [8, 10, 12, 14, 16, 18, 22, 26]:
				_dot((on - way * d).round(), AIR)
			for d in range(-6, 6):
				var p := (on + way * d).round()
				draw_rect(Rect2(p - Vector2(1, 0), Vector2(3, 1)), EDGE)
				draw_rect(Rect2(p - Vector2(0, 1), Vector2(1, 3)), EDGE)
			for d in range(-6, 6):
				_dot((on + way * d).round(), SHAFT.get(d, WOOD))
			var side := Vector2.DOWN if absf(way.x) > absf(way.y) else Vector2.RIGHT
			for s: int in [1, -1]:
				_dot((on - way * 6).round() + side * s, PALE)

		func _dot(p: Vector2, c: Color) -> void:
			draw_rect(Rect2(p, Vector2.ONE), c)


class Keg extends Node2D:
	## It is down, and what it carried lies there: that goes up a moment later, among whoever stands round it.
	const HELD := 150                                  # ms: the last blow holds the picture for so long
	var who: Folk
	var b: Dictionary
	var mark := Boss.Marker.new()
	var from := 0

	func of(whose: Folk, last: Dictionary) -> void:
		who = whose
		b = last
		from = Game.now() + HELD
		mark.z_index = -1
		mark.mark(who.global_position, float(b["r"]))
		add_child(mark)

	func _ready() -> void:
		add_to_group("thrown")

	func _physics_process(_dt: float) -> void:
		if mark.landed_at >= 0:
			if Game.now() - mark.landed_at > 100:
				queue_free()
			return
		mark.progress = clampf(float(Game.now() - from) / float(b["ms"]), 0.0, 1.0)
		if mark.progress < 1.0:
			return
		mark.land()
		FX.vfx(get_parent(), b["fx"], mark.position)
		Game.shake(float(b["shake"]), 260)
		Folk.harms(get_tree().get_first_node_in_group("hero") as Hero, mark, mark.position, b)
		Folk.blasts(who if is_instance_valid(who) else null, mark.position, b)
		if is_instance_valid(who):
			who.vanishes()


class Pool extends Node2D:
	## What it leaves on the floor: it stays there for a while, and hurts whoever steps in it.
	var broad := 20.0
	var harm := 1
	var until := 0
	var next := 0

	func of(what: Dictionary) -> void:
		broad = float(what["r"])
		harm = roundi(float(what["dmg"]) * HARM)
		until = Game.now() + int(what["ms"])
		next = Game.now() + 600
		FX.vfx(self, what["fx"], Vector2.ZERO)

	func _physics_process(_dt: float) -> void:
		if Game.now() >= until + 300:
			queue_free()
			return
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if Game.now() < next or Game.now() >= until or hero == null or hero.dead or Folk.far(hero.global_position - global_position) > broad:
			return
		next = Game.now() + 700
		hero.take_hit(harm, hero.global_position, {"flash_frames": 2, "hitstop_ms": 0, "shake_px": 1, "shake_ms": 90}, 0)


class Thrown extends Node2D:
	## What one of them has let go of: it flies by itself, smashes where the red is, and goes on from there if it still can.
	## Whoever is caught in it can hardly walk (a Step frees him, and so does a blow on who threw it), and is hauled in.
	const HAULS := 34.0                                # px: so near to him
	const HEAVE := 170.0                               # ms
	const CORD := Color8(0xBF, 0xB3, 0xB5)
	const CORD_DARK := Color8(0x2A, 0x22, 0x34)

	var who: Folk
	var b: Dictionary
	var what: Dictionary
	var hops: Array[Dictionary] = []                   # one after the other: from, to, when it is there, its mark
	var i := 0
	var born := 0
	var since := 0
	var lead := 0
	var at := Vector2.ZERO
	var up := 0.0
	var lies: FX.Vfx
	var lain := Vector2.ZERO
	var caught := false
	var heaves: Array = []
	var heave := 0
	var pulls := Vector2.ZERO
	var picture := Sprite2D.new()
	var cast_shadow: Sprite2D

	func of(thrower: Folk, hero: Hero, beat_: Dictionary, spot: Vector2, told: int) -> void:
		who = thrower
		b = beat_
		what = FX.info(b["what"])
		lead = told
		born = Game.now()
		since = born
		at = thrower.global_position + Vector2.from_angle(thrower.aim) * Vector2(6, 4)
		up = float(b.get("high", 22))
		var way := (spot - at).normalized()
		var all := int(b["air"])
		hops.append(_hop(b, at, spot, up, all))
		for n: Dictionary in b.get("again", []):
			var to: Vector2 = hops[-1]["to"] + way * float(n["on"]) * Vector2(1, 0.8)
			all += int(n["air"])
			hops.append(_hop(n, hops[-1]["to"], to, 0.0, all))
		if hero:
			heaves = b.get("haul", []).duplicate()

	func _hop(of_: Dictionary, from: Vector2, to: Vector2, high: float, all: int) -> Dictionary:
		var m := Boss.Marker.new()
		m.z_index = -1
		m.mark(to, float(of_["r"]))
		add_child(m)
		return {"b": of_, "from": from, "to": to, "high": high, "all": all, "mark": m}

	func _ready() -> void:
		add_to_group("thrown")
		var wide := int(b.get("shade", 6))
		cast_shadow = Actor.make_shadow(Vector2i(wide * 2 + 1, roundi(wide * 0.8) + 1))
		add_child(cast_shadow)
		picture.texture = Game.tex("fx/" + what["sheets"]["front"])
		picture.hframes = int(what["cols"])
		picture.vframes = picture.texture.get_height() / int(what["frame"][1])
		picture.centered = false
		picture.offset = -Vector2(what["anchor"][0], what["anchor"][1])
		add_child(picture)
		_shows()

	func _shows() -> void:
		## (it stands among the others where it is over the ground)
		var flies := i < hops.size()
		position = at.round() if flies else position
		for h: Dictionary in hops:
			(h["mark"] as Boss.Marker).position = (h["to"] as Vector2).round() - position
		picture.visible = flies
		cast_shadow.visible = flies
		picture.position = Vector2(0, -roundf(up))
		var k := int((Game.now() - born) * float(what["fps"]) / 1000.0)
		picture.frame = posmod(k, int(what["frames"])) if what["loop"] else mini(k, int(what["frames"]) - 1)
		queue_redraw()

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		for h: Dictionary in hops:
			var m: Boss.Marker = h["mark"]
			if m.landed_at < 0:
				m.progress = float(lead + t - born) / float(lead + int(h["all"]))
		if i < hops.size():
			var h := hops[i]
			var k := minf(1.0, float(t - since) / float(h["b"]["air"]))
			at = (h["from"] as Vector2).lerp(h["to"], k)
			up = float(h["high"]) * (1.0 - k) + 4.0 * float(h["b"]["up"]) * k * (1.0 - k)
			if k >= 1.0:
				_lands(hero, h)
		elif not caught and t > since + 120:
			queue_free()
			return
		if caught:
			_holds(hero, t, dt)
		_shows()

	func _lands(hero: Hero, h: Dictionary) -> void:
		var m: Boss.Marker = h["mark"]
		m.land()
		since = Game.now()
		i += 1
		for n: String in Folk._effects(h["b"]):
			lies = FX.vfx(get_parent(), n, h["to"])
		m.position = h["to"]                           # (it asks where it lies on the floor)
		if Folk.harms(hero, m, h["from"], h["b"]) and h["b"].has("slow"):
			caught = true
			lain = lies.position - hero.global_position
			hero.netted_until = since + int(h["b"]["slow"])

	func _holds(hero: Hero, t: int, dt: float) -> void:
		## What he is caught in goes with him, till he is free.
		if hero == null or t >= hero.netted_until or not is_instance_valid(who) or who.dead or not who.throws(b) and not who.goes_on(b):
			caught = false
			if hero:
				hero.netted_until = 0
			return
		if is_instance_valid(lies):
			lies.position = (hero.global_position + lain).round()
		if heaves and t - born >= int(heaves[0][0]):
			var to := who.global_position - hero.global_position
			pulls = to.normalized() * clampf((to.length() - HAULS) * float(heaves[0][1]), 0.0, 52.0)
			heaves.pop_front()
			heave = t
		if t < heave + HEAVE and t >= hero.step_until:   # fast, then easing off
			var k := 1.0 - float(t - heave) / HEAVE
			hero.move_and_collide(pulls * 3.0 * k * k * dt * 1000.0 / HEAVE)

	func _draw() -> void:
		## The rope, from his hand.
		if not is_instance_valid(who) or not who.throws(b) or who.hand() == Vector2.INF or i >= hops.size() and not caught:
			return
		var from := (who.global_position + who.hand()).round() - position
		var to := Vector2(0, -roundf(up))
		if i >= hops.size():
			if not is_instance_valid(lies):
				return
			var side := (who.global_position - lies.position).sign()
			to = lies.position + side * Vector2(24, 8) - position
		var n := maxi(2, roundi(maxf(absf(to.x - from.x), absf(to.y - from.y))))
		for dark in [true, false]:
			for q in n + 1:
				var k := float(q) / n
				var p := (from.lerp(to, k) + Vector2(0, 16.0 * k * (1.0 - k) * minf(1.0, n / 60.0))).round()
				draw_rect(Rect2(p + (Vector2.DOWN if dark else Vector2.ZERO), Vector2.ONE), CORD_DARK if dark else CORD)
