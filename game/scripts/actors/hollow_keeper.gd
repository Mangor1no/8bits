class_name HollowKeeper
extends Boss
## The Hollow Keeper (docs/script/arc-7-you-didnt-ask.md, chapter 21; docs/characters/villains-and-bosses.md, 2). "You came alone." - "Like you did." - "...Yes. Look where it got me." It is the knight
## of Chapter 12, nine chapters later. He went to the Hollow Gate by himself, and what waited there he took on his own shoulders: he carries the whole Night, and it breaks him. What the fight is made of
## is in burden.gd (and the footprints, the rings and the black fire are those of his lessons, lesson.gd). The numbers are the preview page's, too (page/js/boss-data.js, combat-gate.js):
## The one rule: what breaks off his load has two footprints under it. Whoever stands in them as it comes down carries it for him, and with the next blow he has it back: under one he staggers, under two
## he goes down on his knee. What nobody catches is smashed and leaves a pool of the Night. And all of it is one Night, so what he does in one place he does in all of them.
## Pieces of the Night: he heaves it up, and two come loose; later three. The Hollow Gate: his sword goes into the dark at his feet, and comes out of every pool; when there is none it sticks in the
## ground. Flare Slash: it isn't gold any more, and out of every pool comes another. A Heavy Step: whoever stays too near to him is there when his knee gives way.
## At 60 % of his HP Lio's blow is gold, and his helm goes in two: Great-grandpa. From then on: Carry This: he takes all of it over his head, and it comes down on him. There is one place on the whole
## field, beside him. It cannot be won: with 25 % left it breaks into six, and there are six pairs of footprints, and one Lio.

## The states of what he does: ms in the first and in the second half, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [700, 700, "idle", [0]],
	"emerges": [1250, 1250, "walk", []],
	"answers": [1250, 1250, "idle", []],
	"shrug_up": [667, 580, "shrug_windup", [0, 1, 2, 2]],
	"shrugs": [415, 415, "shrug", [0, 1, 2, 3, 4]],
	"cut_up": [660, 560, "cut_windup", [0, 1, 2, 2]],
	"cuts": [415, 415, "cut", [0, 1, 2, 3, 4]],
	"stab_up": [900, 720, "stab_windup", [0, 1, 2, 2, 2]],
	"stabs": [332, 332, "stab", [0, 1, 2, 3]],
	"pulls": [420, 340, "stab", [3]],
	"sticks": [1500, 1350, "stab", [3, 3, 2, 3, 3, 2, 3, 3]],                                          # there was no dark to put it into
	"step_up": [540, 480, "shrug_windup", [0, 1, 2]],
	"steps": [420, 420, "kneel", [0, 1, 1, 0]],
	"reels": [700, 640, "reel", [0, 1, 1, 2, 2, 3, 3]],
	"gives_way": [334, 334, "kneel", [0, 1]],
	"kneels": [2300, 2200, "kneel", []],
	"splits": [913, 913, "split", [0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 7]],
	"looks": [1500, 1500, "idle", []],
	"speaks": [1300, 1300, "idle", []],
	"goes": [2600, 2600, "walk", []],
	"lift_up": [668, 668, "lift_windup", [0, 1, 2, 3]],
	"lifts": [1750, 1750, "lift", []],
	"falls": [415, 415, "fell", [0, 1, 2, 3, 4]],
	"lies": [2300, 2300, "kneel", []],
	"end_goes": [3000, 3000, "walk", []],
	"end_breaks": [668, 668, "burst", [0, 1, 2, 3]],
	"end_waits": [2600, 2600, "burst", []],
	"end_floods": [1300, 1300, "burst", []],
	"end_lamp": [668, 668, "lamp_windup", [0, 1, 2, 3]],
	"end_swings": [1743, 1743, "lamp", [0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3]],
	"end_black": [2900, 2900, "lamp", [3]],
	"end_page": [2300, 2300, "lamp", [3]],
	"end_gate": [1500, 1500, "lamp", [3]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"piece": 0.8, "cut": 1.0, "wave": 0.7, "blade": 1.0, "stab": 0.9, "step": 0.6, "night": 1.3}
const TURNS := [["shrug", "cut", "shrug", "stab"], ["lift", "shrug", "stab", "shrug", "cut"]]          # in turn; and in the second half
const OPEN := {"reels": 1.25, "sticks": 1.5, "gives_way": 1.6, "kneels": 1.6, "lies": 1.5, "pulls": 1.25}       # so much a blow does then
const SCENES := ["waits", "emerges", "splits", "looks", "speaks"]                                      # (there he can't be hurt)
const GIVES := [0.022, 0.055]                          # of his HP: one piece, two
const HP := 2300
const SPLITS := 0.6                                    # of his HP, and there is a face
const LEFT := 0.25                                     # and it is over
const PIECES := [2, 3]
const FIRST := [1350, 1250]                            # ms: so long the first of them takes to come down,
const NEXT := [720, 640]                               # and each of the others after it
const NEAR := [15.0, 22.0]                             # px, over the ground: so far from Lio the first of them falls: he is in its ring, but not in its footprints
const AWAY := [38.0, 52.0]                             # px: so far they fall from each other: he can be there in time
const BLADE := 54.0                                    # px, over the ground
const ARC := PI / 3.0                                  # to either side
const IN_TURN := 420                                   # ms: from one pool to the next
const STICKS := 26.0                                   # px before him
const STEPS := 46.0                                    # so far his knee shakes the ground,
const HUGS := 34.0                                     # when Lio has been as near as this
const FOR := 1200                                      # so long,
const APART := 5200                                    # and it isn't long ago
const WALKS := 36.0                                    # px a second, as his feet are drawn
const CLOSE := 62.0                                    # and as near as this he comes before he strikes
const ROOM := Rect2(30, 120, 180, 164)                 # where he stands
const MIDDLE := Vector2(120, 190)
const PLACES := [0, 1, 2, 3, 4]                        # where one can stand beside him (behind his back one would not see it)
const BESIDE := 27.0                                   # px
const SIX := [Vector2(-50, -46), Vector2(50, -46), Vector2(86, 0), Vector2(50, 46), Vector2(-50, 46), Vector2(-86, 0)]                # six pairs of footprints, round one light (and none of them behind his back: there nobody would see it)
const GROUND := Vector2(1, Lesson.FLAT)
const LAST := 1900                                     # ms: so long those take

var bare := false                                      # his helm is off: the second half
var turn_i := 0
var twice := false                                     # the sword goes in once more
var way := 0                                           # of sixteen: his cut
var near_for := 0.0                                    # ms: so long Lio has been close to him
var stepped_at := 0
var goal := Vector2.ZERO
var ending := false
var thrown := [Vector2.ZERO, Vector2.ZERO]                 # Lio, as they come down: from there to there
var due := 0                                           # when all of it comes down
var place: Lesson.Feet                                 # and where to stand then
var ban: Burden.Ban
var caught := false
var said := 0
var to_come: Array = []                                # the cuts that come out of the pools: [when, which]
var field := Burden.Field.new()
var back := Burden.Load.new()
var flood: Burden.Flood
var dusk: Burden.Dusk


func _ready() -> void:
	super()
	high = 40.0
	farewell = "It takes six"
	rest_ms = 620
	for p in Burden.PICTURES:
		pages.append(Game.tex(Burden.SHEET % p))
	for p in ["feet", "ring", "flare", "flame", "clang"]:
		pages.append(Game.tex(Lesson.SHEET % p))
	max_hp = HP
	hp = max_hp
	sprite.material = Burden.glass()
	sprite.material.set_shader_parameter("tod", Game.tod)
	field.others.append(sprite.material)
	get_parent().add_child.call_deferred(field)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([0, 34, 240, 20])                      # (as far as that one can go)
	level.block([Burden.GATE.position.x, Burden.GATE.position.y, Burden.GATE.size.x, Burden.GATE.size.y])
	reach = Vector2(CLOSE, CLOSE * Lesson.FLAT)
	collision_mask |= PEN
	_pen()
	position = Vector2(120, 98)
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	sprite.visible = false
	shadow.visible = false
	remove_from_group("foe")


func _room() -> Rect2:
	return ROOM


func here() -> bool:
	return not dead and not ending and state_at >= 0 and not state in SCENES


func shoulders() -> Vector2:
	return global_position + Vector2(0, -62) - Vector2.from_angle(dir * PI / 4.0) * Vector2(10, 5)


func _act(base: String) -> String:
	## Once his helm is off every action is another one.
	return "bare_" + base if bare and info["anims"].has("bare_" + base) else base


func _long(name: String) -> int:
	return int(OWN[name][int(bare)])


# ---- blows

func nearest(at: Vector2) -> Vector2:
	return Vector2(clampf(at.x, global_position.x - 15.0, global_position.x + 15.0), clampf(at.y, global_position.y - 6.0, global_position.y + 6.0))


func told_at() -> Vector2:
	return global_position + Vector2(0, -34)


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if not here() or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"piece": 12, "cut": 20, "wave": 14, "blade": 16, "stab": 16, "step": 26, "night": 0}[move]
	if move == "night":
		blow["toss_px"] = 34.0
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	_drops(hero)
	return true


func carries(hero: Hero) -> bool:
	## Lio stood where he should, and he has it. For a third one there is no room.
	if not back.takes():
		return false
	hero.safe_until = maxi(hero.safe_until, Game.now() + 260)
	return true


func _drops(hero: Hero) -> void:
	## Whoever is hit lets go of it.
	var n := back.gives()
	for i in n:
		var at := hero.global_position + Vector2(-11 + 22 * i if n > 1 else 0, 5 * i)
		Burden.Smash.goes(get_parent(), at)
		Burden.Pool.opens(get_parent(), at)


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here():
		return
	var hero := Lesson.hero_of(self)
	super(clampi(roundi(dmg * float(OPEN.get(state, 1.0))), 1, maxi(1, hp - _least())), at, tier, stun_ms)
	if back.many > 0:
		_has_it_back(hero, back.gives())
	_is_it_so(hero)


func _least() -> int:
	return roundi(max_hp * (LEFT if bare else SPLITS))


func _has_it_back(hero: Hero, n: int) -> void:
	for i in n:
		Burden.Back.goes(self, hero.global_position + Vector2(0, -20 - 8 * i), i, i * 70)
	var much := mini(roundi(max_hp * float(GIVES[n - 1])), hp - _least())
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), global_position + Vector2(0, -78), much, true)
	Game.shake(2 + 2 * n, 160 + 100 * n)
	if state in ["gives_way", "kneels", "lies", "falls"]:
		return
	if n > 1:
		_breaks_off()
		_enter("gives_way")
	elif not state in ["lift_up", "lifts", "cuts", "stabs", "steps"]:
		_breaks_off()
		_enter("reels")


func _is_it_so(hero: Hero) -> void:
	if hp > _least() or not here() or hero == null or hero.dead:
		return
	if bare:
		_ends(hero)
	else:
		_splits(hero)


func _breaks_off() -> void:
	## What he was about to do is off.
	marker.visible = false
	if is_instance_valid(ban):
		ban.queue_free()
	to_come.clear()
	twice = false
	if is_instance_valid(place) and place.ended < 0:
		place.ends()
	for n in get_tree().get_nodes_in_group("burden"):
		if not n is Burden.Piece:
			n.calls_off()


func _clears() -> void:
	_breaks_off()
	for n in get_tree().get_nodes_in_group("burden"):
		n.calls_off()
		if not n.is_queued_for_deletion() and n is Burden.Wave:
			n.harmless = true


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(_act(OWN[next][2]))


func _rest(ms: int) -> void:
	marker.visible = false
	state = "rest"
	state_at = Game.now() + ms
	play(_act("idle"))


func _gait(_far: float) -> bool:
	speed = WALKS
	play(_act("walk"))
	return true


func _says(what: String, holds := 1000) -> void:
	Burden.say(get_parent(), global_position + Vector2(0, -122), what, holds)


func _next(hero: Hero) -> void:
	var far := Lesson.far(hero.global_position, global_position)
	var turns: Array = TURNS[int(bare)]
	attack = turns[turn_i % turns.size()]
	if near_for > FOR and Game.now() - stepped_at > APART and attack != "lift":
		near_for = 0.0
		stepped_at = Game.now()
		_enter("step_up")
		marker.mark(global_position, STEPS)
		return
	if state == "rest" and far > (CLOSE if attack == "cut" else 118.0) and attack != "lift":
		state = "move"
		state_at = Game.now()
		_gait(far)
		return
	turn_i += 1
	_begins(hero)


func _begins(hero: Hero) -> void:
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	match attack:
		"shrug":
			_enter("shrug_up")
		"cut":
			_enter("cut_up")
			way = Burden.way16(hero.global_position - global_position, Lesson.FLAT)
			var u := Burden.toward16(way, Lesson.FLAT)
			aim = roundi(way / 2.0) % 8
			marker.fan(global_position, BLADE, u, ARC, Lesson.FLAT)
			Burden.Wave.goes(self, global_position + u * 44.0, global_position + u * 90.0, _long("cut_up") + STEP_MS)
		"stab":
			_face(to)
			twice = bare
			_aims(hero)
		"lift":
			goal = MIDDLE + Vector2(clampf(hero.global_position.x - MIDDLE.x, -20.0, 20.0), 0)
			if global_position.distance_to(goal) > 36.0:
				_enter("goes")
			else:
				_offers(hero)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		hero.sprite.add_child(back)
		back.hero = hero
		_enter("waits")
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	velocity = Vector2.ZERO
	match state:
		"waits":
			if over:
				sprite.visible = true
				shadow.visible = true
				sprite.material.set_shader_parameter("gone", 1.0)
				_enter("emerges")
				_says("YOU CAME ALONE.", 800)
		"emerges":                                     # out of the Night
			sprite.material.set_shader_parameter("gone", clampf(1.0 - ms / 620.0, 0.0, 1.0))
			global_position.y = 98.0 + WALKS * ms / 1000.0
			if over:
				sprite.material.set_shader_parameter("gone", 0.0)
				_enter("answers")
				Burden.say(get_parent(), hero.global_position + Vector2(0, -58), "LIKE YOU DID.", 700, true)
				add_to_group("foe")
		"answers":
			_face(to)
			if over:
				_says("...YES. LOOK WHERE IT GOT ME.", 900)
				_rest(500)
		"shrug_up":
			_face(to)
			if over:
				_enter("shrugs")
		"shrugs":
			if not struck and ms >= STEP_MS:
				struck = true
				Game.shake(3, 220)
				_throws_off(hero)
			if over:
				_rest(rest_ms)
		"cut_up":
			marker.progress = k
			if over:
				_enter("cuts")
		"cuts":
			if not struck and ms >= STEP_MS:
				struck = true
				marker.land()
				Game.shake(2, 140)
				if marker.holds(hero.global_position):
					harms(hero, "cut", global_position)
				var i := 1
				for p in Burden.Pool.all(self):        # and out of each of them
					to_come.append([t + i * IN_TURN - Burden.Wave.TOLD + 260, p])
					i += 1
			if over:
				_rest(rest_ms)
		"stab_up":
			marker.progress = k
			if over:
				_enter("stabs")
		"stabs":
			if not struck and ms >= STEP_MS:
				_puts_it_in(hero)
			if over:
				_enter("pulls" if Burden.Pool.all(self) else "sticks")
		"pulls":
			if over:
				if twice:
					twice = false
					_face(to)
					_aims(hero)
				else:
					for p in Burden.Pool.all(self):    # and it closes behind it
						p.closes()
					_rest(rest_ms)
		"sticks":
			if over:
				_rest(rest_ms / 2)
		"step_up":
			marker.progress = k
			if over:
				_enter("steps")
				marker.land()
				Game.shake(4, 260)
				for i in 8:
					Lesson.Once.flame(get_parent(), global_position + Lesson.toward(TAU * i / 8.0) * STEPS * 0.8, false, i * 14)
				if marker.holds(hero.global_position):
					harms(hero, "step", global_position)
		"steps", "reels":
			if over:
				_rest(rest_ms / 2)
		"gives_way":
			if not struck and ms >= 167:
				struck = true
				Game.shake(5, 300)
			if over:
				_enter("kneels")
		"kneels", "lies":
			if over:
				_rest(300)
		"splits":
			if not struck and ms >= STEP_MS * 5:
				struck = true
				_drops_his_helm()
			if over:
				bare = true
				turn_i = 0
				near_for = 0.0
				_enter("looks")
				Burden.say(get_parent(), hero.global_position + Vector2(0, -58), "...GREAT-GRANDPA.", 900, true)
		"looks":
			_face(to)
			if over:
				_enter("speaks")
				_says("GO HOME, KID.", 700)
		"speaks":
			_face(to)
			if over:
				_next(hero)
		"goes":
			var by := goal - global_position
			_face(by)
			global_position = global_position.move_toward(goal, WALKS * 1.18 * get_physics_process_delta_time())
			if over or by.length() < 2.0:
				_offers(hero)
		"lift_up", "lifts":
			ban.progress = clampf(1.0 - float(due - t) / (_long("lift_up") + _long("lifts") + STEP_MS), 0.0, 1.0)
			if over:
				_enter("lifts" if state == "lift_up" else "falls")
		"falls":
			if not struck and ms >= STEP_MS:
				_comes_down(hero)
			if over:
				_enter("lies")
				if not caught:
					state_at -= 1300                   # (he is up again sooner)
		_:
			_ends_so(hero, ms, over)


# ---- Pieces of the Night

func _throws_off(hero: Hero) -> void:
	## The first a step from where Lio is going, so in its ring he has to do something; the others as far from it as he can go in time.
	var n := int(PIECES[int(bare)])
	var had: Array[Vector2] = []
	var at := hero.global_position + hero.velocity * 0.4
	for i in n:
		at = _room_for(at if i == 0 else had[-1], had, i == 0)
		had.append(at)
		Burden.Piece.breaks_off(self, shoulders(), at, i, int(FIRST[int(bare)]) + i * int(NEXT[int(bare)]))


func _room_for(at: Vector2, had: Array[Vector2], first_: bool) -> Vector2:
	## Not under him, not in the gate, not on another one.
	var best := at.clamp(Burden.FALLS.position, Burden.FALLS.end)
	var most := -INF
	for i in 28:
		var p := (at + Vector2.from_angle(randf() * TAU) * (Vector2(1, Lesson.FLAT) * randf_range(NEAR[0], NEAR[1]) if first_ else Vector2.ONE * randf_range(AWAY[0], AWAY[1]))).round()
		var q := p.clamp(Burden.FALLS.position, Burden.FALLS.end)
		var good := -p.distance_to(q) * 2.0
		good -= maxf(0.0, 40.0 - Lesson.far(q, global_position)) * 3.0
		for h in had:
			good -= maxf(0.0, 36.0 - q.distance_to(h)) * 4.0
		if good > most:
			most = good
			best = q
	return best


# ---- The Hollow Gate

func _aims(hero: Hero) -> void:
	_enter("stab_up")
	var there := Burden.Pool.all(self)
	for p in there:
		Burden.Blade.comes(self, p, hero.global_position + hero.velocity * 0.25, _long("stab_up") + STEP_MS)
	if there.is_empty():
		twice = false
		marker.mark(global_position + Lesson.toward(aim * PI / 4.0) * STICKS, 22.0)


func _puts_it_in(hero: Hero) -> void:
	struck = true
	Game.shake(4, 240)
	var at := global_position + Lesson.toward(dir * PI / 4.0) * STICKS
	if marker.visible:
		marker.land()
		if marker.holds(hero.global_position):
			harms(hero, "stab", marker.position)
		Lesson.Once.clang(get_parent(), marker.position)
	else:
		Burden.Pool.at_his_feet(get_parent(), at, 700)


# ---- Carry This

func _offers(hero: Hero) -> void:
	## All of it, over his head; and one place beside him.
	global_position = global_position.round()
	velocity = Vector2.ZERO
	var best := 2
	for i: int in PLACES:
		if Lesson.far(_beside(i), hero.global_position) < Lesson.far(_beside(best), hero.global_position):
			best = i
	aim = best
	_enter("lift_up")
	due = Game.now() + _long("lift_up") + _long("lifts") + STEP_MS
	place = Lesson.Feet.lie(get_parent(), _beside(best), (best + 4) % 8)
	place.calls(due)
	ban = Burden.Ban.new()
	ban.place = place.position
	get_parent().add_child(ban)
	_says("YOU CAN'T CARRY THIS ALONE." if said == 0 else "CARRY THIS.", 1100)
	said += 1


func _beside(i: int) -> Vector2:
	return (global_position + Lesson.toward(i * PI / 4.0) * BESIDE).round()


func _comes_down(hero: Hero) -> void:
	struck = true
	ban.queue_free()                                   # (all of the field, white for a moment, would be too much)
	Game.shake(8, 520)
	caught = is_instance_valid(place) and place.took() and not hero.dead
	if is_instance_valid(place):
		place.ends(caught)
	Burden.Smash.goes(get_parent(), global_position + Vector2(0, 3))
	if caught:
		back.takes()
		Lesson.Once.clang(get_parent(), hero.global_position + Vector2(0, -26))
		_says("LIGHTER...", 900)
	else:
		harms(hero, "night", global_position)
	for i in (1 if caught else 3):
		var a := randf() * 0.6 + i * TAU / 3.0 + 0.4
		var at := (global_position + Lesson.toward(a) * 66.0).clamp(Burden.FALLS.position, Burden.FALLS.end)
		Burden.Smash.goes(get_parent(), at)
		Burden.Pool.opens(get_parent(), at)


# ---- there is a face

func _splits(hero: Hero) -> void:
	_clears()
	var u := (global_position - hero.global_position).normalized()
	Burden.Wave.goes(self, hero.global_position + Vector2(0, 2) + u * 6.0, global_position + Vector2(0, 2), 0, true)          # gold against black
	Lesson.Once.clang(get_parent(), global_position + Vector2(0, -58), 9)
	Game.shake(7, 460)
	_enter("splits")
	aim = dir8((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
	stop_until = Game.now() + 280
	hero.stop_until = stop_until
	state_at = stop_until


func _drops_his_helm() -> void:
	var right := Vector2.from_angle(dir * PI / 4.0 + PI / 2.0) * GROUND
	var ahead := Vector2.from_angle(dir * PI / 4.0) * GROUND
	for i in 2:
		var side := 1.0 if i == 0 else -1.0
		var from := global_position + right * side * 13.0 + ahead * 12.0
		Burden.Half.falls(get_parent(), i, from, from + right * side * 20.0 + ahead * 10.0, 34.0)


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	match state:
		"kneels", "lies":
			return 2 + ms / 167 % 4
		"lifts":
			return ms / STEP_MS if ms < STEP_MS * 2 else 2 + ms / STEP_MS % 2
		"end_waits", "end_floods":
			return 2 + ms / 333 % 2
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["shrugs", "cuts", "stabs", "falls", "steps", "splits"] or ending


func _physics_process(dt: float) -> void:
	super(dt)
	if dead or ending or state_at < 0:
		return
	var hero := Lesson.hero_of(self)
	if hero == null:
		return
	if hero.dead:
		if get_tree().get_nodes_in_group("burden") or back.many:
			_clears()
			back.gives()
		return
	if Lesson.far(hero.global_position, global_position) < HUGS and here():
		near_for += dt * 1000.0
	else:
		near_for = maxf(0.0, near_for - dt * 1500.0)
	while to_come and Game.now() >= int(to_come[0][0]):
		var p = to_come.pop_front()[1]
		if is_instance_valid(p) and not p.is_queued_for_deletion():
			Burden.Wave.goes(self, p.position, hero.global_position, Burden.Wave.TOLD)


# ---- the end: it takes six

func _ends(hero: Hero) -> void:
	_clears()
	back.gives()
	ending = true
	remove_from_group("foe")
	goal = Vector2(120, 190)
	_says("I COULDN'T.", 1300)
	_enter("end_goes")
	if hero.global_position.distance_to(goal) < 10.0:
		stop_until = Game.now() + 60


func _he(hero: Hero, act: String, f: int, to := 6) -> void:
	hero.dir = to
	hero.set_frame(int(Hero.ACTIONS[act][0]) * 8 + Hero.ROW_OF_DIR8[to], f)


func _in_the_open(at: Vector2) -> Vector2:             # where Lio is thrown to as they come down: whoever stands behind him isn't seen
	var by := at - global_position
	return Vector2(global_position.x + (44.0 if by.x >= 0.0 else -44.0), at.y).round() if by.y < 3.0 and by.y > -92.0 and absf(by.x) < 44.0 else at


func _takes_hold(hero: Hero) -> void:
	hero.swing = {}
	hero.queued = false
	hero.velocity = Vector2.ZERO
	hero.step_until = 0
	hero.kb_px = 0
	hero.toss_from = -Hero.TOSS_MS
	hero.sprite.position.y = 0.0
	hero.set_physics_process(false)
	hero.sprite.material.set_shader_parameter("amount", 0.0)


func _ends_so(hero: Hero, ms: int, over: bool) -> void:
	match state:
		"end_goes":
			var by := goal - global_position
			if by.length() > 1.0:
				_face(by)
			global_position = global_position.move_toward(goal, 45.0 * get_physics_process_delta_time())
			if over or by.length() < 1.0:
				global_position = global_position.round()
				aim = 2
				_enter("end_breaks")
		"end_breaks":                                  # it takes six
			if not struck and ms >= 334:
				struck = true
				Game.shake(6, 420)
				Burden.Smash.goes(get_parent(), global_position + Vector2(0, -44), true).z_index = 3
				for i in SIX.size():
					Burden.Piece.breaks_off(self, shoulders(), goal + SIX[i], i % 3, LAST)
			if over:
				_enter("end_waits")
		"end_waits":
			if get_tree().get_nodes_in_group("burden").is_empty():
				_takes_hold(hero)
				Game.shake(8, 700)
				var from := PackedVector2Array()
				for s: Vector2 in SIX:
					from.append(goal + s if back.many == 0 or (goal + s).distance_to(hero.global_position) > 26.0 else Vector2(-400, -400))
				thrown = [hero.global_position, _in_the_open(hero.global_position)]
				flood = Burden.Flood.runs(get_parent(), from, Vector3(thrown[1].x, thrown[1].y, 26.0))
				_enter("end_floods")
		"end_floods":                                  # and one is on his knee under it
			_he(hero, "hurt" if ms < 200 else "death", 1 if ms < 200 else 2, dir8(global_position - hero.global_position))
			hero.global_position = thrown[0].lerp(thrown[1], 1.0 - pow(1.0 - clampf(ms / 200.0, 0.0, 1.0), 2)).round()
			if over:
				_enter("end_lamp")
		"end_lamp":
			_he(hero, "death", 2, dir8(global_position - hero.global_position))
			aim = 2
			if over:
				_enter("end_swings")
		"end_swings":                                  # his lantern gives no light
			if not struck and ms >= STEP_MS:
				struck = true
				Game.shake(5, 500)
				field.out = Game.now()
			if dusk == null and ms >= 720:             # (one sees the stars go out)
				dusk = Burden.Dusk.new()
				dusk.middle = (hero.global_position + Vector2(0, -8)).round()
				get_parent().add_child(dusk)
			if over:
				_enter("end_black")
		"end_black":
			if not struck and ms >= 260:               # nobody sees it
				struck = true
				sprite.visible = false
				shadow.visible = false
				back.gives()
				flood.queue_free()
				for p in get_tree().get_nodes_in_group("pools"):
					p.queue_free()
				field.frame = 1
				_he(hero, "death", int(Hero.ACTIONS["death"][1]) - 1, 2)
				Burden.say(get_parent(), Vector2(120, 150), "...LIO...", 700, true)
			if ms >= 1700 and said < 100:
				said = 100
				Burden.say(get_parent(), Vector2(120, 150), "LIO!", 900, true)
				Game.shake(2, 200)
			if over:
				_enter("end_page")
				dusk.lights()
				Burden.Page.falls(get_parent(), hero.global_position + Vector2(36 if hero.global_position.x < 190.0 else -36, 3))
		"end_page":
			if over:
				_enter("end_gate")
				dusk.opens()
		"end_gate":
			if over:
				dead = true
				died.emit()
				set_physics_process(false)
