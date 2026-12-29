class_name Folk
extends Foe
## One of the shadow folk, the people whom the Night has taken: drawn by hand and smaller than Lio (art/src/handdrawn/shades).
## Each kind fights in its own way: `fight` in shadows.json, the same numbers that the preview page plays (combat-mobs.js, where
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
const AT_ONCE := 3                                     # so many of them go for him; the others wait round him
const SHIELD := 75.0                                   # degrees to either side of a guard's way: there next to nothing gets through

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
var felt: Array = []                                   # when it was struck
var braced := 0
var risen := 0
var round_ := 1.0                                      # which way it goes round him
var gone := false
var under := false                                     # it is under the floor: nobody can strike it there
var up := 0.0                                          # px over the ground
var landed := false
var kept: Array = []                                   # the pictures of its effects, so that none is loaded in a fight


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
	round_ = [-1.0, 1.0].pick_random()
	add_to_group("horde")
	if info.has("looks"):                              # not all of a kind look alike
		base_sheet = Game.tex(info["looks"].pick_random())
		sprite.texture = base_sheet
	for a: Array in info["anims"].values():
		if a.size() > 3:
			kept.append(Game.tex(a[3]))
	var shown := ["mob-burn", "mob-hit"]
	for m: Dictionary in fight["moves"]:
		again[m["id"]] = Game.now() + randi_range(0, int(m["every"][0]) / 2)
		for b: Dictionary in m["beats"]:
			shown.append_array(_effects(b) + _effects(b.get("stays", {})) + (["mob-clang"] if b["does"] == "guard" else []))
	for n: String in shown:
		kept.append(FX.Vfx.sheets_of(n))
	get_parent().add_child.call_deferred(mark)
	if aggro <= 0.0:                                   # (who roams the land stands there already)
		risen = Game.now() + RISES
		FX.vfx(get_parent(), "mob-rise", position)
		_up()


func _exit_tree() -> void:
	mark.queue_free()


func _up() -> void:
	var k := clampf(float(risen - 120 - Game.now()) / float(RISES - 220), 0.0, 1.0)
	sink(k * (float(fight["top"]) + 2.0))
	shadow.visible = k < 0.5


func _quick() -> float:
	return 1.0


func _drops() -> void:
	## (what is in the air then falls)
	move = {}
	beat = {}
	mark.visible = false
	_hides(false)


func _hides(yes: bool) -> void:
	if yes == under:
		return
	under = yes
	shadow.visible = not yes
	collision_layer = 0 if yes or dead else FOES
	collision_mask = WALLS if yes else WALLS | FOES
	if yes:
		remove_from_group("foe")
	else:
		add_to_group("foe")


func guards() -> bool:
	return not move.is_empty() and did and beat["does"] == "guard"


func take_hit(damage: int, from: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if under:
		return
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
		if t >= hit_at + int(beat.get("air", 0)) or t < braced or beat.has("steady"):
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
	FX.vfx(get_parent(), "mob-burn", global_position)


func _physics_process(dt: float) -> void:
	update_hit_reactions()
	if frozen():
		return
	var t := Game.now()
	if up > 0.0 and move.is_empty():
		up = maxf(0.0, up - 200.0 * dt)
		sink(-up)
	if dead:
		_lies()
		return
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	velocity = Vector2.ZERO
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
		if hero == null or hero.dead or aggro > 0.0 and (to.length() > aggro * (1.0 if hunts_since == 0 else 1.6) or home.distance_to(global_position) > leash):
			hunts_since = 0
			_roam(t)
			aim = dir * PI / 4.0
		else:
			if hunts_since == 0:
				hunts_since = t
			_hunts(hero, to)
	dir = dir8(Vector2.from_angle(aim))
	move_and_slide()
	_frame(info["anims"][anim], anim == rest_anim or anim == "walk")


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


func _turn_is_mine(to: Vector2) -> bool:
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
	if mine and t >= next_attack and t >= next_of_all:
		for m: Dictionary in fight["moves"]:
			if t >= int(again[m["id"]]) and d <= float(m["far"]) and d >= float(m.get("near", 0)):
				_begin(hero, m)
				return
	var v := float(stats["speed"]) * _quick()
	var goal := hero.global_position
	if fight.has("keep"):                              # who fights from afar keeps so far from him, and goes round him meanwhile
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
		play(rest_anim)
		if d < 12.0:
			velocity = -to.normalized() * 30.0         # (not on top of him)
		return
	var way := goal - global_position
	if way.length() < 3.0:
		play(rest_anim)
		return
	velocity = way.normalized() * v
	play("walk")
	if fight.has("keep") and test_move(global_transform, velocity * 0.1):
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
	mark.visible = false
	_hides(beat.has("hidden"))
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
			var spot := hero.global_position if hero and beat.get("at") is String else to + ahead * float(beat.get("at", 0.0)) * Vector2(1, 0.8)
			mark.mark(spot, float(beat["r"]))
			if beat["does"] == "leap":                   # beside him, on its own side
				to = spot - (spot - at).normalized() * float(beat.get("short", 11.0)) * Vector2(1, 0.8)
		"lane":
			to = at + _way(aim, float(beat["len"]))
			mark.mark(at, float(beat["w"]), to - at)
		_:
			mark.visible = false
	mark.progress = filled
	goes = [at, to]


func _acts(hero: Hero, dt: float) -> void:
	var t := Game.now()
	if t < hit_at:                                     # it draws back; until shortly before the blow it goes on turning to him
		if hit_at - t > int(beat.get("lock", 170)) and hero:
			var to := (hero.global_position - global_position).angle()
			if absf(angle_difference(to, aim)) > 0.07 or global_position.distance_to(goes[0]) > 2.0 or beat.get("at") is String:
				aim = to
				_marks(hero)
		mark.progress = float(t - tells_from) / float(hit_at + int(beat.get("air", 0)) - tells_from)
		return
	if not did:
		did = true
		ends_at = hit_at + int(beat["ms"])
		goes[0] = global_position
		anim = ""
		play(beat["play"])
		_does(hero)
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
		"guard":                                       # it comes at him behind its shield, and turns only so fast
			var turn := angle_difference(aim, to.angle())
			var most := deg_to_rad(float(beat["turns"])) * dt
			var d := far(to)
			aim += clampf(turn, -most, most)
			if d <= float(beat["until"]) and absf(turn) < 0.87:
				ends_at = t                            # there: on to the next
			elif t >= ends_at:
				beat_i = move["beats"].size()          # it never got to him
			elif d > float(beat["until"]):
				velocity = Vector2.from_angle(aim) * float(beat["speed"]) * _quick()


static func _effects(b: Dictionary) -> Array:
	var fx: Variant = b.get("fx", [])
	return fx if fx is Array else [fx]


func _harms(hero: Hero, area: Boss.Marker, from: Vector2) -> bool:
	## Lio, if he stands in it: he is thrown so far (push below 0: he is pulled).
	if hero == null or hero.dead or not area.holds(hero.global_position):
		return false
	var before := hero.hp
	var push := float(beat.get("push", 6))
	hero.take_hit(roundi(float(beat["dmg"]) * HARM), from if push >= 0.0 else hero.global_position * 2.0 - from,
		{"flash_frames": 2, "knockback_px": absf(push), "hitstop_ms": 50, "shake_px": float(beat.get("shake", 2)), "shake_ms": 130}, 0)
	if hero.hp < before:
		FX.vfx(hero, "mob-hit", Vector2(0, -13))
	return true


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
