class_name CinderGolem
extends Boss
## The Cinder Golem (docs/script/arc-5-two-pairs-of-hands.md, chapter 14): the Forge Warden, a stove on two legs with a hammer for a hand. "Now it just... makes, and
## never finishes." So Lio finishes: all that is hot takes one blow of his, TING!, and is done, and then it comes home. What has gone black is scrap. What the fight is
## made of is in smithy.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-golem.js):
## Klang: whoever comes too near gets the hammer, later thrice. Half-made Swords: it tears them out of its belly and throws them; they stick there and glow.
## The Anvil: it throws it up out of the picture, and its shadow follows him; whoever stands under it as it comes down... and that may be the golem itself: BONK!
## Two at One Anvil: where it came down it forges: a cross of fire with each blow, once straight, once aslant; and after each the bar takes one blow of Lio's.
## Bellows: it breathes in, its grate stands open, and one blow then slams it shut. Else there comes out what was in there.
## The Great Sword: it empties its crucible into the mould of the floor, and hammers where Lio is. Three flaws, while it is hot; or it smashes it, as it does with all.

## The states of its moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over that time (none: it loops, or
## has a way of its own).
const OWN := {
	"works": [1992, 1992, "forge", []],
	"sees": [560, 560, "idle", []],
	"walks": [2600, 2200, "walk", []],                 # (or until it is near)
	"goes": [2600, 2600, "walk", []],                  # (or until it is there)
	"raises": [620, 520, "klang_windup", [0, 1, 2, 3]],
	"again": [415, 380, "klang_windup", [2, 3, 3]],
	"strikes": [498, 498, "klang", [0, 1, 2, 3, 4, 5]],
	"draws": [249, 249, "draw", [0, 1, 2]],
	"throws": [415, 415, "throw", [0, 1, 2, 3, 4]],
	"lifts": [830, 700, "lift", [0, 0, 1, 2, 3, 4]],
	"hurls": [332, 332, "hurl", [0, 1, 2, 3]],
	"hunts": [0, 0, "walk", []],
	"lays": [332, 332, "draw", [0, 1, 2, 2]],
	"forges": [913, 830, "forge", []],
	"gapes": [1700, 1700, "idle", []],                 # (or until it comes home)
	"bonked": [249, 249, "bonk", [0, 1, 2]],
	"stub": [2700, 2400, "stub", []],
	"pops": [332, 332, "pop", [0, 1, 2, 3]],
	"reels": [332, 332, "reel", [0, 1, 2, 3]],
	"dazed": [2500, 2200, "daze", []],
	"rises": [332, 332, "rise", [0, 1, 2, 3]],
	"breathes": [1350, 1150, "breathe", []],
	"blows": [415, 415, "blow", [0, 1, 2, 2, 3]],
	"chokes": [498, 498, "choke", [0, 1, 2, 3, 4, 5]],
	"beats": [664, 664, "beat", [0, 1, 2, 3, 4, 4, 5, 5]],
	"calls": [664, 664, "beat", [0, 1, 2, 3, 4, 4, 5, 5]],
	"hauls": [668, 668, "haul", [0, 1, 2, 3]],
	"pours": [1000, 1000, "haul", [3, 2, 3, 2, 3]],
	"shakes": [830, 830, "shake", [0, 1, 2, 3, 4, 5]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"klang": 1.1, "sword": 0.8, "anvil": 1.4, "ray": 0.9, "blast": 1.1, "iron": 0.7, "splinter": 0.9}
const TURNS := [["swords", "klang", "anvil", "bellows"], ["great", "swords", "klang", "anvil", "bellows"]]                                # in turn, in each half
const SOFT := {"dazed": 1.5, "stub": 1.5, "reels": 1.5, "bonked": 1.5, "chokes": 1.5}                                  # so much a blow does then
const HURT := {"sword": 0.02, "forge": 0.055, "bonk": 0.05, "choke": 0.04, "great": 0.11}                              # of its HP: its own works
const GROUND := Smithy.GROUND
const ROOM := Rect2(Stage.LEFT + 38, 86, 324, 194)                  # where it stands
const SPOT := Vector2(120, 130)
const HP := 1650
const WALKS := [50.0, 58.0]                            # px a second,
const STRIDE := 3.8                                    # and so many px for a drawing of its walk
const NEAR := 58.0                                     # px over the ground: as near as this it gets the hammer,
const CLOSE := 118.0                                   # and as near as this it comes for its bellows,
const HAMMERS := 78.0                                  # or, when it is its hammer's turn, for that
const HITS := [Vector2(45, 4), Vector2(25, 15), Vector2(-9, 18), Vector2(-38, 10), Vector2(-45, -4), Vector2(-25, -15), Vector2(9, -18), Vector2(38, -10)]                    # there its hammer comes down
const GRIPS := [Vector2(39, -8), Vector2(42, 5), Vector2(20, 16), Vector2(-13, 17), Vector2(-39, 8), Vector2(-42, -5), Vector2(-20, -16), Vector2(13, -17)]                 # there its hand lets go,
const LETS_GO := 50.0                                  # so high up
const MOUTH := [Vector2(17, -31), Vector2(12, -27), Vector2(0, -25), Vector2(-12, -27), Vector2(-17, -31), Vector2(-12, -36), Vector2(0, -38), Vector2(12, -36)]            # its grate,
const STACK := [Vector2(-4, -90), Vector2(2, -90), Vector2(14, -87), Vector2(17, -82), Vector2(16, -80), Vector2(-2, -76), Vector2(-14, -79), Vector2(-17, -84)]             # and its chimney
const KLANG := 30.0                                    # px: as wide as this its blow is,
const LUNGE := 40.0                                    # and so far it steps for that
const KLANGS := [1, 3]
const BLOWS := [2, 3]                                  # and so many when it has come for that
const THROWS := [3, 5]
const BEHIND := Vector2(0, -15)                        # of the anvil: there it works
const CALLS := 110.0                                   # px: when it is further off than this it calls it,
const BESIDE := 56.0                                   # as near as this
const FOLLOWS := [56.0, 62.0]                          # px a second: the shadow (he walks 76)
const OVER := 320.0                                    # (and so fast it comes over to him, at first,
const OVER_MS := 500                                   # so long)
const FOLLOWED := [1450, 1300]                         # ms, and then it stays where it is,
const LOCKED := 370                                    # so long
const UNDER := 30.0                                    # px: whoever is as near as this is under it;
const BROAD := 46.0                                    # the golem's shoulders are broader
const KEEPS := 62.0                                    # (the golem doesn't come nearer to him than this, meanwhile)
const STROKES := [3, 4]
const TINGS := [2, 3]
const RAY := 124.0                                     # px over the ground
const RAY_WIDE := 18.0
const GUARD_WIDE := 10.0                               # half as wide as the guard of the great sword (the rest of it is its blade)
const REACH := 152.0                                   # of its bellows,
const FAN := 0.55                                      # so far to either side
const OPENS := 0.56                                    # of its breath: then its grate stands open
const PULL := 26.0                                     # px a second
const HAUL := Vector2(160, 88)                         # there it has its chain in its hand
const STATION := Vector2(165, 4)                       # and here it stands beside the great sword, below a flaw

var roused := false                                    # the second half of the fight
var turn_i := 0
var walked := false
var since := 0                                         # turns since its last near blow
var left_ := 0                                         # blows, swords or strokes still to come
var stroke := 0
var from := Vector2.ZERO
var goal := Vector2.ZERO
var at_ := Vector2.ZERO                                # where its hammer comes down
var then: Callable                                     # what it does when it is there,
var turns_to := 2                                      # and which way it looks then
var straight := false
var paced := 0.0                                       # px it has walked
var stays := 0                                         # ms: its head is in its shoulders
var smoked := 0
var alight := -1                                       # its bellows blow since then
var anvil := Smithy.Anvil.new()
var great := Smithy.Great.new()
var crucible := Smithy.Crucible.new()
var hall := Drift.Snow.new()
var rays: Array[Marker] = []
var lure := Smithy.Lure.new(Vector2.ZERO)
var draught := Smithy.Draught.new()
var stars: Array[Drift.Stars] = [Drift.Stars.new(), Drift.Stars.new()]


func _ready() -> void:
	super()
	high = 34.0
	speed = 0.0
	lingers = 5.0                                      # (the Warden takes its time, and then the crucible cracks)
	rest_ms = 460
	for p in Smithy.PICTURES:
		pages.append(Game.tex(Smithy.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = SPOT
	shadow.texture = blob(77, 27)
	marker.tone = Color8(0xE4, 0x30, 0x4C)             # (its fire is orange)
	hall.texture = Game.tex(Smithy.SHEET % "hall")
	hall.round_.texture = Game.tex(Smithy.SHEET % "forge")
	hall.round_.hframes = 1
	hall.material.set_shader_parameter("whole", 0)
	hall.material.set_shader_parameter("trodden", 1)
	hall.began = 0                                     # (it lies there already)
	for i in 6:
		var m := Marker.new()
		m.z_index = -1
		m.tone = marker.tone
		m.visible = false
		rays.append(m)
	for i in 2:
		stars[i].near = i == 1
		stars[i].visible = false
		add_child(stars[i])
	move_child(stars[0], sprite.get_index())
	lure.gleam.z_index = -2
	add_child(lure)
	anvil.it = self
	anvil.position = SPOT - BEHIND
	great.it = self
	for n in [hall, anvil, great, crucible, draught, Smithy.Embers.new()] + rays:
		get_parent().add_child.call_deferred(n)
	state = "works"
	state_at = -1
	play("forge")


func _begins() -> void:
	## The screen has opened: it hammers its empty anvil. KLANG. KLANG. KLANG.
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		var cap := Smithy.picture("caps", Vector2i(25, 41), Vector2i(12, 38))
		cap.frame = i
		cap.position = Vector2(c.get_center().x, c.end.y + 0.1)
		get_parent().add_child(cap)
	var fire := Smithy.picture("hearth", Vector2i(64, 30), Vector2i.ZERO)
	fire.position = Vector2(88, 4)
	fire.z_index = -8
	get_parent().add_child(fire)
	fire.create_tween().set_loops().tween_property(fire, "frame", 5, 0.6).from(0)
	left_ = 3
	_enter("works")


# ---- where things are

func ahead(px: float, face := aim) -> Vector2:
	return global_position + Smithy.toward(face * PI / 4.0) * px


func nearest(at: Vector2) -> Vector2:
	## A sword meets it anywhere on what it stands on.
	var half := Vector2(30, 13)
	var to := (at - global_position) / half
	return at if to.length() <= 1.0 else global_position + to.normalized() * half


func _free(p: Vector2, wide := 30.0) -> bool:
	return Drift.columns(get_parent()).all(func(c): return ((p - c.get_center()) / Vector2(wide, wide * 0.55)).length() >= 1.0)


func _stand(p: Vector2, room := ROOM, wide := 30.0) -> Vector2:
	## There, or as near to it as it has room to stand.
	p = p.clamp(room.position, room.end)
	if _free(p, wide):
		return p.round()
	var best := SPOT
	for c in Drift.columns(get_parent()):
		for i in 16:
			var q := c.get_center() + Vector2.from_angle(i * PI / 8.0) * Vector2(wide + 2.0, wide * 0.55 + 2.0)
			if room.has_point(q) and _free(q, wide) and q.distance_to(p) < best.distance_to(p):
				best = q
	return best.round()


func _room() -> Rect2:
	return ROOM


func _shut(spot: Vector2, clear := 0.1) -> bool:
	return super(spot, clear) or not ROOM.grow(4).has_point(spot)        # (it doesn't squeeze through between a column and the wall)


func _place(p: Vector2) -> Vector2:
	## Where the anvil can stay: there is room for the golem behind it.
	return _stand(p + BEHIND, ROOM, 36.0) - BEHIND


func _face(to: Vector2) -> void:
	super(to / GROUND)                                 # (it is drawn as it lies on the ground)


func _looks(hero: Hero) -> void:
	_face(hero.global_position - global_position)


func swords() -> Array:
	return get_tree().get_nodes_in_group("smithy").filter(func(n): return n is Smithy.Sword and not n.is_queued_for_deletion())


# ---- blows

func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"sword": 14, "iron": 30, "ray": 18, "blast": 26}.get(move, 22)
	if move in ["klang", "anvil", "splinter"]:
		blow["toss_px"] = {"anvil": 46.0, "klang": 34.0}.get(move, 26.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	var t := maxi(stop_until, Game.now())
	super(roundi(dmg * float(SOFT.get(state, 1.0))), at, tier, stun_ms)
	if dead or not OWN.has(state) or state_at < 0:
		return
	if gapes_open() and absf(angle_difference(((at - global_position) / GROUND).angle(), aim * PI / 4.0)) < 1.15:
		_slams()
	else:                                              # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)


func _hurts(how: String) -> void:
	## What its own works do to it.
	super.take_hit(roundi(max_hp * float(HURT[how])), global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 90, "shake_px": 0})


func takes(how: String, at: Vector2) -> void:
	## Something that Lio has finished comes home.
	if dead:
		return
	if how == "great":
		stays = 3600
		_bonk(how)
		return
	Smithy.once(get_parent(), "ting", Vector2i(72, 72), Vector2i(36, 36), global_position + Vector2(0, -38), 0, 3, 50)
	Smithy.shards(get_parent(), global_position + (at - global_position) * 0.4, 5, Smithy.BRIGHT, 34.0)
	Game.shake(3 if how == "sword" else 5, 200)
	_hurts(how)
	if not dead and how == "forge":
		_enter("reels")


# ---- how it goes on

func _long(name: String) -> int:
	return stays if name == "stub" else int(OWN[name][int(roused)])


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
	for s in stars:
		s.visible = state == "dazed" or state == "stub"
		s.high = 74.0 if state == "stub" else 58.0


func _rest(ms: int) -> void:
	marker.visible = false
	super(ms)
	if anvil:
		_shows()


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # its seams burst
		roused = true
		rest_ms = 340
		turn_i = 0
		walked = false
		since = 0
		aim = 2
		_enter("beats")
		return
	var turns: Array = TURNS[int(roused)]
	var to := Smithy.far(hero.global_position, global_position)
	if to < NEAR and since >= 1:
		since = 0
		attack = "klang"
		left_ = KLANGS[int(roused)]
		_aims_at(hero)
		_enter("raises")
		return
	attack = turns[turn_i % turns.size()]
	if to > float({"bellows": CLOSE, "klang": HAMMERS}.get(attack, INF)) and not walked:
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
		"swords":
			left_ = THROWS[int(roused)]
			_draws(hero)
		"klang":                                       # it goes after him with its hammer
			since = 0
			left_ = BLOWS[int(roused)]
			_aims_at(hero)
			_enter("raises")
		"anvil":
			if (anvil.global_position + BEHIND).distance_to(global_position) > CALLS:
				left_ = 0
				aim = 2
				_enter("calls")
			else:
				_goes(anvil.global_position + BEHIND, _lifts)
		"bellows":
			_fans(hero)
			_enter("breathes")
		"great":
			var late := 0
			for s: Smithy.Sword in swords():
				if s.done < 0:
					s.into(late)
					late += 110
			_goes(HAUL, _hauls, 6)


func _goes(to: Vector2, then_: Callable, face := 2, straight_ := false) -> void:
	goal = to
	then = then_
	turns_to = face
	straight = straight_
	_enter("goes")


func _walks(way: Vector2, up := 0.76) -> void:
	velocity = way * Vector2(1, up) * WALKS[int(roused)]


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := clampf(float(ms) / maxi(1, _long(state)), 0.0, 1.0)
	var over := ms >= _long(state)
	var dt := get_physics_process_delta_time()
	velocity = Vector2.ZERO
	match state:
		"works":
			if left_ > 0 and ms >= (3 - left_) * 664 + STEP_MS * 4:
				left_ -= 1
				Smithy.klangs(get_parent(), anvil.global_position, 17.0)
				Game.shake(2, 130)
			if over:
				_looks(hero)
				_enter("sees")
		"sees":
			if over:
				attack = "swords"
				left_ = 1
				_draws(hero)
		"walks":
			var to := hero.global_position - global_position
			_face(to)
			_walks(_way(to))
			if (over or Smithy.far(hero.global_position, global_position) < (CLOSE - 12.0 if attack == "bellows" else HAMMERS - 8.0)) and _stood():
				_begin_turn(hero)
		"goes":
			var to := goal - global_position
			if to.length() > 1.5:
				_face(to)
				if straight or over:                   # (where there is no wall, or nothing else helps)
					var on := global_position.move_toward(goal, WALKS[int(roused)] * (1.0 if absf(to.x) > absf(to.y) or goal == HAUL else 0.86) * dt)
					paced += on.distance_to(global_position)
					global_position = on
				else:
					_walks(_way(to), 1.0 if goal == HAUL else 0.76)          # (to its chain it hurries)
			else:
				global_position = goal
				aim = turns_to
				if dir == aim and _stood():
					then.call(hero)
		"raises", "again":
			if k < (0.55 if state == "raises" else 0.4) and attack == "klang":
				_aims_at(hero)
			marker.progress = k
			for m in rays:
				m.progress = 0.5 + 0.5 * k if attack == "smash" else k
			if over:
				dir = aim
				from = global_position
				_enter("strikes")
		"strikes":
			if attack == "klang":
				global_position = from.lerp(goal, clampf(ms / 100.0, 0.0, 1.0)).round()
			if not struck and ms >= STEP_MS:
				struck = true
				_strikes(hero)
			if over:
				_struck(hero)
		"draws":
			_looks(hero)
			_rings(hero)
			marker.progress = k * 0.3
			if over:
				dir = aim
				_enter("throws")
		"throws":
			if not struck and ms < STEP_MS:
				_rings(hero)
			elif not struck:
				struck = true
				marker.visible = false
				Smithy.Sword.thrown(self, global_position + GRIPS[dir], LETS_GO, at_)
			if over:
				left_ -= 1
				if left_ > 0:
					_draws(hero)
				else:
					_rest(rest_ms)
		"lifts":
			if over:
				_enter("hurls")
		"hurls":
			if not struck and ms >= STEP_MS:
				struck = true
				anvil.rises(global_position + Vector2(0, 2), 87.0)
				Game.shake(2, 160)
			if over:
				_enter("hunts")
		"hunts":
			_hunts(hero, ms, dt)
		"lays":
			if not struck and k > 0.7:
				struck = true
				anvil.lies(TINGS[int(roused)])
			if over:
				stroke = 0
				_forges()
		"forges":
			var hit := _long(state) - STEP_MS * 4
			for m in rays:
				m.progress = clampf(float(ms) / hit, 0.0, 1.0)
			if not struck and ms >= hit:
				struck = true
				for m in rays:
					m.land()
				Smithy.Fire.runs(self, rays.slice(0, 4))
				Smithy.klangs(get_parent(), anvil.global_position, Smithy.Anvil.FACE)
				Game.shake(4, 220)
				anvil.struck()
			if over:
				stroke += 1
				if stroke < STROKES[int(roused)]:
					_forges()
				else:                                  # not good enough. Away with it
					anvil.bar = -1
					left_ = 1
					_draws(hero)
		"gapes":
			if over:
				_rest(rest_ms)
		"bonked":
			if over:
				_enter("stub")
		"stub":
			if over:
				_enter("pops")
		"reels":
			if over:
				_enter("dazed")
		"dazed":
			if over:
				_enter("rises")
		"pops", "rises":
			if over:
				_rest(240)
		"breathes":
			if k < 0.5:
				_looks(hero)
				_fans(hero)
			marker.progress = k
			_pulls(hero, dt)
			if over:
				dir = aim
				_enter("blows")
		"blows":
			if not struck and ms >= STEP_MS:
				_blows()
			if alight >= 0 and t - alight < 300 and marker.holds(hero.global_position):
				harms(hero, "blast", global_position)
			if over:
				_rest(rest_ms)
		"chokes":
			if ms / 90 > left_:
				left_ += 1
				if left_ == 4:
					Smithy.say(get_parent(), global_position + Vector2(0, -78), "COFF!")
				Smithy.puff(get_parent(), global_position + MOUTH[dir] + Vector2(randf_range(-9, 9), randf_range(-4, 4)), 1 + randi() % 3)
			if over:
				_enter("dazed")
		"beats", "calls":
			for i in 2:
				if left_ == i and ms >= STEP_MS * (1 + 2 * i):
					left_ += 1
					Smithy.klangs(get_parent(), global_position + Vector2(0, 2), 40.0)
					Game.shake(3 + i, 200)
					if state == "calls" and i == 0:    # and its anvil comes to it
						var off := anvil.global_position + BEHIND - global_position
						anvil.comes(_place(global_position - BEHIND + off.limit_length(BESIDE)))
			if over and state == "calls":
				_goes(anvil.whither + BEHIND, _lifts)
			elif over:
				_rest(120)
		"hauls":
			for i in 2:
				rays[i].progress = k
			if not struck and k > 0.45:
				struck = true
				crucible.turns("tips")
				Game.shake(2, 200)
				if absf(anvil.global_position.x - Smithy.Great.MIDDLE) < 44.0:       # out of the way
					anvil.hops(_place(Vector2(192.0 if anvil.global_position.x > Smithy.Great.MIDDLE else 48.0, anvil.global_position.y)))
			if over:
				_enter("pours")
		"pours":
			var r := great.rows()                      # (what is red has still to come)
			rays[0].position.y = Smithy.Great.AT.y + 2.0 + r
			rays[0].line.y = maxf(1.0, Smithy.Great.CELL.y - 6.0 - r)
			rays[0].visible = r < Smithy.Great.CELL.y - 8.0
			rays[1].visible = r < Smithy.Great.GUARD[1]
			for i in 2:
				rays[i].progress = 1.0
			if not struck and ms >= 40:
				struck = true
				crucible.turns("pours")
				great.runs()
			if over:
				_dark()
				crucible.turns("rights")
				_station(hero)
		"shakes":
			for m in rays:
				m.progress = 0.5 * k
			if over:
				_enter("raises")
	if velocity:
		paced += velocity.length() * dt


func _physics_process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if hero == null or state_at < 0:
		return
	if not dead and great.burns(hero.global_position) and hero.sprite.position.y >= 0.0:
		harms(hero, "iron", Vector2(minf(119.0, hero.global_position.x - 1.0) if hero.global_position.x >= 120.0 else 121.0, hero.global_position.y))
	var t := Game.now()
	lure.glint.position = MOUTH[dir]
	lure.shows(9, gapes_open())
	draught.blows = state == "breathes"
	if not dead and t - smoked > (320 if roused else 620) and not state in ["dazed", "stub", "bonked", "pops", "chokes", "hauls", "pours"]:
		smoked = t
		Smithy.puff(get_parent(), global_position + STACK[dir] + Vector2(0, -4), randi() % 2)


func _striking() -> bool:
	return OWN.has(state) and not state in ["works", "sees", "walks", "goes", "raises", "again", "draws", "gapes", "stub", "dazed", "breathes", "shakes"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	var shown: Array = OWN[state][3]
	if anim == "walk":
		return int(paced / STRIDE) % 8
	if state == "forges":                              # up, and held there; then down, and what follows
		var hit := _long(state) - STEP_MS * 4
		return mini(3, ms / STEP_MS) if ms < hit else 4 + mini(3, (ms - hit) / STEP_MS)
	if state == "breathes":
		var k := float(ms) / _long(state)
		return 3 if k >= OPENS else int(k / OPENS * 3.0)
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _soots(at: Vector2, wide: float) -> void:
	## Spots of it, round there.
	for i in 9:
		hall.turns(at + Smithy.toward(randf() * TAU) * wide * randf(), randf_range(2.0, 5.0), Drift.Snow.TRODDEN)


func _dark() -> void:
	for m in rays:
		m.visible = false


# ---- Klang

func _aims_at(hero: Hero) -> void:
	## It steps so that its hammer comes down right on him, or as near to him as it gets.
	_looks(hero)
	goal = global_position.move_toward(_stand(hero.global_position - HITS[aim]), LUNGE).round()
	at_ = goal + HITS[aim]
	marker.mark(at_, KLANG)
	marker.lean = GROUND.y


func _strikes(hero: Hero) -> void:
	marker.land()
	Game.shake(5, 260)
	match attack:
		"klang":
			global_position = goal
			Smithy.klangs(get_parent(), at_)
			_soots(at_, 16.0)
			if marker.holds(hero.global_position):
				harms(hero, "klang", at_)
		"great":                                       # on the flaw, and the fire goes to both sides
			Smithy.klangs(get_parent(), at_)
			for i in 2:
				rays[i].land()
			Smithy.Fire.runs(self, rays.slice(0, 2))
		"smash":
			Smithy.klangs(get_parent(), at_)
			for i in 3:
				if not great.done[i]:
					Smithy.shards(get_parent(), Vector2(120, Smithy.Great.FLAWS[i]), 9, Smithy.BLACK, 6.0, 26.0)
			for m in rays:
				if m.visible:
					m.land()
					Smithy.Splinter.flies(self, m)
			great.ends()


func _struck(hero: Hero) -> void:
	match attack:
		"klang":
			left_ -= 1
			if left_ > 0:
				_aims_at(hero)
				_enter("again")
			else:
				_rest(rest_ms)
		"great":
			_station(hero)
		"smash":
			_rest(rest_ms)


# ---- Half-made Swords

func _draws(hero: Hero) -> void:
	_rings(hero)
	_enter("draws")


func _rings(hero: Hero) -> void:
	at_ = hero.global_position
	marker.mark(at_, Smithy.Sword.WIDE)
	marker.lean = GROUND.y


func scraps() -> void:
	## No more of them than so many.
	var black := swords().filter(func(s): return s.done < 0 and s.melts < 0 and s.stuck >= 0)
	black.sort_custom(func(a, b): return a.stuck < b.stuck)
	for i in black.size() - Smithy.Sword.MOST:
		if black[i].scrap():
			black[i].crumbles()


# ---- The Anvil

func _lifts(_hero: Hero) -> void:
	if anvil.coming or anvil.how == Smithy.Anvil.HOPS:                    # (it isn't here yet)
		return
	anvil.held()
	_enter("lifts")


func _hunts(hero: Hero, ms: int, dt: float) -> void:
	## The shadow is with him at once, and stays with him. The golem comes, too, but not so near; when the shadow stands still, it stands and looks up.
	var on: int = FOLLOWED[int(roused)]
	var to := hero.global_position - global_position
	if ms < on:
		if Smithy.far(hero.global_position, global_position) > KEEPS:
			_face(to)
			_walks(_way(to))
		anvil.global_position = anvil.global_position.move_toward(hero.global_position, (OVER if ms < OVER_MS else FOLLOWS[int(roused)]) * dt)
	marker.mark(anvil.global_position, UNDER)
	marker.lean = GROUND.y
	marker.progress = clampf(float(ms) / (on + LOCKED), 0.0, 1.0)
	if ms >= on + LOCKED - Smithy.Anvil.FALL and anvil.how == Smithy.Anvil.UP:
		anvil.global_position = anvil.global_position.round()
		anvil.falls()
	if ms >= on + LOCKED:
		_lands(hero)


func _lands(hero: Hero) -> void:
	var at := anvil.global_position
	marker.land()
	Game.shake(6, 340)
	if marker.holds(hero.global_position):
		harms(hero, "anvil", at)
	if Smithy.far(at, global_position) < BROAD:
		stays = _long_of("stub")
		anvil.hops(_place(global_position + Vector2(34.0 if at.x > global_position.x or global_position.x < Stage.LEFT + 80.0 else -34.0, 18.0)), 80.0)
		_bonk("bonk")
		return
	anvil.lands()
	_soots(at, 22.0)
	var to := _place(at)
	if to.distance_to(at) > 2.0:
		anvil.hops(to)
	_goes(to + BEHIND, func(_h: Hero) -> void: _enter("lays"))


func _long_of(name: String) -> int:
	return int(OWN[name][int(roused)])


func _bonk(how: String) -> void:
	## On its own head.
	marker.visible = false
	_dark()
	Smithy.klangs(get_parent(), global_position + Vector2(0, 2), 84.0, false)
	Smithy.say(get_parent(), global_position + Vector2(0, -112), "BONK!" if how == "bonk" else "KLANG!")
	Smithy.shards(get_parent(), global_position + Vector2(0, 2), 6, Smithy.HOT, 76.0, 12.0)
	Game.shake(7, 420)
	aim = [0, 1, 2, 3, 4, 3, 2, 1][aim]                # (with its face to us)
	dir = aim
	_enter("bonked")
	_hurts(how)


# ---- Two at One Anvil

func _forges() -> void:
	## A cross of fire: straight, or aslant.
	for i in 4:
		rays[i].mark(anvil.global_position, RAY_WIDE, Smithy.toward(i * PI / 2.0 + (PI / 4.0 if stroke % 2 == 1 else 0.0)) * RAY)
		rays[i].lean = GROUND.y
	_enter("forges")


func finished(_it: Smithy.Sword) -> void:
	## The first thing that ever was, here.
	_dark()
	_enter("gapes")


# ---- Bellows

func _fans(_hero: Hero) -> void:
	marker.fan(global_position, REACH, Smithy.toward(aim * PI / 4.0), FAN, GROUND.y)
	draught.position = global_position + MOUTH[aim]
	draught.way = aim * PI / 4.0


func gapes_open() -> bool:
	return state == "breathes" and not dead and float(Game.now() - state_at) / _long(state) >= OPENS


func _pulls(hero: Hero, dt: float) -> void:
	var to := global_position - hero.global_position
	if Smithy.far(hero.global_position, global_position) > 44.0 and not hero.frozen() and Game.now() >= hero.toss_from + Hero.TOSS_MS:
		hero.move_and_collide(to.normalized() * PULL * dt)


func _blows() -> void:
	struck = true
	marker.land()
	alight = Game.now()
	Game.shake(4, 320)
	Smithy.Blast.blows(get_parent(), global_position + Vector2(0, 2), MOUTH[aim] - Vector2(0, 2), aim * PI / 4.0, FAN, REACH)
	for i in 26:
		var at := global_position + Smithy.toward(aim * PI / 4.0 + randf_range(-FAN, FAN)) * REACH * sqrt(randf_range(0.06, 0.95))
		if Smithy.FLOOR.has_point(at):
			hall.turns(at, randf_range(6.0, 13.0), Drift.Snow.TRODDEN)
	for s: Smithy.Sword in swords():
		if marker.holds(s.global_position):
			s.heats()


func _slams() -> void:
	## Shut, with all that was to come out.
	marker.visible = false
	var at: Vector2 = global_position + MOUTH[dir]
	Smithy.tings(get_parent(), at)
	Game.shake(5, 300)
	left_ = 0
	_enter("chokes")
	_hurts("choke")


# ---- The Great Sword

func _hauls(_hero: Hero) -> void:
	## The shape of it is there before the iron is.
	var g := Smithy.Great
	rays[0].mark(Vector2(g.MIDDLE, g.AT.y + 2.0), g.BLADE, Vector2(0, g.CELL.y - 6.0))
	rays[1].mark(Vector2(g.MIDDLE - g.ARMS, g.AT.y + 45.0), GUARD_WIDE, Vector2(g.ARMS * 2.0, 0))
	for i in 2:
		rays[i].lean = 1.0
	_enter("hauls")


func _station(hero: Hero) -> void:
	## To the flaw that is nearest to him; and when it has gone black, that was that.
	_dark()
	if great.heat() >= Smithy.Great.HEATS.size():
		_shakes(hero)
		return
	var best := -1
	for i in 3:
		if not great.done[i] and (best < 0 or absf(Smithy.Great.FLAWS[i] - hero.global_position.y) < absf(Smithy.Great.FLAWS[best] - hero.global_position.y)):
			best = i
	at_ = Vector2(Smithy.Great.MIDDLE, Smithy.Great.FLAWS[best])
	_goes(Vector2(STATION.x, at_.y + STATION.y), _hammers, 4, true)


func _hammers(hero: Hero) -> void:
	attack = "great"
	if great.heat() >= Smithy.Great.HEATS.size():
		_shakes(hero)
		return
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		rays[i].mark(at_ + Vector2(side * 20.0, 0), 16.0, Vector2(side * 176.0, 0))
		rays[i].lean = GROUND.y
	marker.mark(at_, 22.0)
	marker.lean = GROUND.y
	_enter("raises")


func _shakes(hero: Hero) -> void:
	## Not good enough. As always.
	attack = "smash"
	at_ = global_position + HITS[4]
	aim = 4
	var n := 0
	for i in 3:
		if great.done[i]:
			continue
		var o := Vector2(Smithy.Great.MIDDLE, Smithy.Great.FLAWS[i])
		var to := hero.global_position - o
		for way: Vector2 in [to, Vector2(-to.x, to.y)]:
			rays[n].mark(o, 16.0, _until(o, way.normalized()))
			rays[n].lean = GROUND.y
			n += 1
	marker.visible = false
	_enter("shakes")


func _until(p: Vector2, way: Vector2) -> Vector2:
	## So far it flies, into the wall's foot.
	var q := p
	for i in 80:
		if not Smithy.FLOOR.grow(11).has_point(q + way * 4.0):
			break
		q += way * 4.0
	return q - p


func crowned() -> void:
	## All of it is done. It goes up...
	marker.visible = false
	_dark()
	Game.shake(4, 500)
	_enter("gapes")


# ---- its end

func on_death() -> void:
	marker.visible = false
	_dark()
	for s in stars:
		s.visible = false
	draught.blows = false
	lure.visible = false
	if anvil.how != Smithy.Anvil.STANDS and anvil.how != Smithy.Anvil.HOPS:
		anvil.global_position = _place(global_position + Vector2(36, 16))
		anvil.falls()
		anvil.hops(anvil.global_position, 90.0)
	anvil.bar = -1
	great.ends()
	super()


func _free_it(hero: Hero) -> void:
	## The Warden sits down by its anvil, and all that it never finished is done.
	super(hero)
	var spot := Vector2(clampf(0.0, Stage.LEFT + 62.0 - global_position.x, Stage.RIGHT - 88.0 - global_position.x), 0)
	var to := hero.global_position - global_position if hero else Vector2(0, 99)
	if to.y > 0.0 and to.y < 40.0 and absf(to.x - spot.x - 10.0) < 76.0:
		spot.y = maxf(-minf(40.0 - to.y, 24.0), 76.0 - global_position.y)
	freed.position = spot.round()
	shadow.position = freed.position + Vector2(-1, -1)
	shadow.texture = blob(81, 23)
	Smithy.once(get_parent(), "ting", Vector2i(72, 72), Vector2i(36, 36), anvil.global_position + Vector2(0, -12), 0, 3, 50)
	anvil.queue_free()
	for s: Smithy.Sword in swords():
		s.finishes()
	crucible.cracks_at = Game.now() + 3100
