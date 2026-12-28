class_name HollowKeeper
extends Boss
## The Hollow Keeper (docs/script/arc-7-you-didnt-ask.md, chapter 21; docs/characters/villains-and-bosses.md, 2). "You came alone." - "Like you did." - "...Yes. Look where it got me." It is the knight
## of Chapter 12, nine chapters later. He went to the Hollow Gate by himself, and what waited there he took on his own shoulders: he carries the whole Night, and it breaks him. What the fight is made of
## is in burden.gd (and the footprints, the rings and the black fire are those of his lessons, lesson.gd). The numbers are the preview page's, too (page/js/boss-data.js, combat-gate.js):
## The one rule: what breaks off his load has two footprints under it. Whoever stands in them as it comes down carries it for him, and with the next blow he has it back: under one he staggers, under two
## he goes down on his knee. What nobody catches is smashed and leaves a pool of the Night. And all of it is one Night, so what he does in one place he does in all of them.
## And it is too heavy for him to stop once he has begun: one cut pulls the next one after it, and a step becomes a run.
## Pieces of the Night: he heaves it up, and five come loose; later seven, and splinters round each. The Hollow Gate: his sword goes into the dark at his feet, and comes out of the pools, again and again,
## and that twice, later three times; when there is none it sticks in the ground. Flare Slash: it isn't gold any more; he cuts, is pulled after Lio and cuts back, and out of the pools come the others; later
## he brings it down as well, and splits the ground. A Heavy Step: the load goes ahead of him, and he has to run so as not to lie under it, right through Lio, till his foot comes down; later there and back.
## Whoever stays too near to him is there when it does so without a run, and when he gets up again.
## At 60 % of his HP Lio's blow is gold, and his helm goes in two: Great-grandpa. From then on: Carry This: he takes all of it over his head, he can't hold it, and it comes down and runs over all of the
## field. There is one place, beside him. It cannot be won: with 25 % left it breaks into six, and there are six pairs of footprints, and one Lio.

## The states of what he does: ms in the first and in the second half, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [700, 700, "idle", [0]],
	"emerges": [1250, 1250, "walk", []],
	"answers": [1250, 1250, "idle", []],
	"shrug_up": [440, 370, "shrug_windup", [0, 1, 2]],
	"shrugs": [415, 415, "shrug", [0, 1, 2, 3, 4]],
	"cut_up": [620, 540, "cut_windup", [0, 1, 2, 2]],
	"cuts": [249, 249, "cut", [0, 1, 2]],
	"follows": [260, 260, "run", []],                                                                   # he goes after him,
	"back_up": [240, 200, "back", [0]],
	"back_waits": [450, 380, "back", [0]],                                                              # or he needn't
	"backs": [249, 249, "back", [1, 2, 3]],
	"chop_up": [450, 450, "chop_windup", [0, 1, 1]],
	"chops": [249, 249, "chop", [0, 1, 2]],
	"chopped": [1000, 1000, "chop", [2, 2, 2, 2, 2, 2, 3]],
	"stab_up": [675, 576, "stab_windup", [0, 1, 2, 2]],
	"stab_more": [500, 420, "stab_windup", [1, 2, 2]],
	"stabs": [249, 249, "stab", [0, 1, 2]],
	"pulls": [210, 180, "stab", [3]],
	"sticks": [1500, 1350, "stab", [3, 3, 2, 3, 3, 2, 3, 3]],                                          # there was no dark to put it into
	"step_up": [510, 440, "shrug_windup", [0, 1, 2]],
	"runs": [1180, 1180, "run", []],
	"brakes": [83, 83, "brake", [0]],
	"stomps": [350, 280, "brake", [1]],
	"steps": [420, 420, "kneel", [0, 1, 1, 0]],                                                        # (on the spot)
	"reels": [640, 590, "reel", [0, 1, 1, 2, 2, 3, 3]],
	"gives_way": [334, 334, "kneel", [0, 1]],
	"kneels": [1760, 1680, "kneel", []],
	"splits": [913, 913, "split", [0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 7]],
	"looks": [1200, 1200, "idle", []],
	"speaks": [1000, 1000, "idle", []],
	"goes": [1260, 1260, "run", []],
	"lift_up": [600, 600, "lift_windup", [0, 1, 2, 3]],
	"lifts": [1450, 1450, "lift", []],
	"falls": [415, 415, "fell", [0, 1, 2, 3, 4]],
	"lies": [1800, 1800, "kneel", []],
	"end_goes": [2200, 2200, "run", []],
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
const HARM := {"piece": 0.8, "bit": 0.4, "cut": 0.9, "wave": 0.7, "chop": 1.0, "blade": 0.9, "stab": 0.9, "step": 0.9, "run": 0.7, "night": 1.3}
const TURNS := [["shrug", "cut", "stab", "step", "shrug", "stab", "cut", "step"], ["lift", "shrug", "cut", "stab", "step", "shrug", "step", "stab", "cut"]]          # in turn; and in the second half
const OPEN := {"reels": 1.25, "sticks": 1.5, "chopped": 1.5, "gives_way": 1.6, "kneels": 1.6, "lies": 1.5, "pulls": 1.25}       # so much a blow does then
const ON := ["lift_up", "lifts", "falls", "cuts", "follows", "back_up", "back_waits", "backs", "chop_up", "chops", "chopped", "stabs", "pulls", "stab_more", "sticks", "steps", "runs", "brakes", "stomps"]          # there one piece more doesn't stop him: he can't stop himself (two of them do)
const SCENES := ["waits", "emerges", "splits", "looks", "speaks"]                                      # (there he can't be hurt)
const GIVES := [0.022, 0.055]                          # of his HP: one piece, two
const HP := 2300
const SPLITS := 0.6                                    # of his HP, and there is a face
const LEFT := 0.25                                     # and it is over
const PIECES := [5, 7]
const FIRST := [1200, 1070]                            # ms: so long the first of them takes to come down,
const NEXT := [280, 230]                               # and each of the others after it
const NEAR := [15.0, 22.0]                             # px, over the ground: so far from Lio the first of them falls: he is in its ring, but not in its footprints
const AWAY := [62.0, 100.0]                            # px: so far they fall from each other,
const BACK := [56.0, 70.0]                             # and the last one so near to the first that he can be there, too
const AHEAD := [2, 3]                                  # so many go over his head as he can't stop
const FALLING := [800, 640]                            # ms: so long he lets them fall
const RESTS := [270, 200]                              # ms
const BLADE := 96.0                                    # px, over the ground
const ARC := deg_to_rad(75.0)                          # to either side
const CLOSER := 44.0                                   # px: as near as this he comes before he cuts back,
const PULLED := 54.0                                   # if it isn't further than that
const LEAVES := 62.0                                   # px before him: there it leaves his blade
const IN_TURN := 177                                   # ms: from one pool to the next
const STICKS := 26.0                                   # px before him,
const AROUND := 44.0                                   # and so far round it
const STROKES := [2, 3]                                # so often his sword goes in
const LEAST := [4, 5]                                  # and out of so many it comes with each
const STEPS := 92.0                                    # so far his foot shakes the ground,
const TREAD := 44.0                                    # and each of them as he runs
const UNDER := 44.0                                    # so broad to either side is what he runs down
const HUGS := 44.0                                     # when Lio has been as near as this
const FOR := 1000                                      # so long,
const APART := 4000                                    # and it isn't long ago
const PAST := 26.0                                     # px: so far behind Lio he comes to a stand
const RUNS_FOR := [122.0, 232.0]                       # px, over the ground: at least, and at most
const WALKS := 60.0                                    # px a second, as his feet are drawn;
const RUNS := 216.0                                    # and as he runs
const CLOSE := 84.0                                    # as near as this he comes before he cuts,
const AFAR := 170.0                                    # and before all else
const RISES := 640                                     # ms: so long before he gets up one sees where his foot comes down
const DRIPS := 177                                     # ms: from one splinter to the next, as he holds it over his head
const ROOM := Rect2(Stage.LEFT + 28, 106, Stage.BROAD - 56, 178)      # where he stands
const MIDDLE := Vector2(120, 190)
const PLACES := [0, 1, 2, 3, 4]                        # where one can stand beside him (behind his back one would not see it)
const BESIDE := 27.0                                   # px
const SIX := [Vector2(-50, -46), Vector2(50, -46), Vector2(86, 0), Vector2(50, 46), Vector2(-50, 46), Vector2(-86, 0)]                # six pairs of footprints, round one light (and none of them behind his back: there nobody would see it)
const GROUND := Vector2(1, Lesson.FLAT)
const LAST := 1900                                     # ms: so long those take

var bare := false                                      # his helm is off: the second half
var turn_i := 0
var strokes := 0                                       # so often more the sword goes in
var again := 0                                         # so often more he runs
var treads := 0
var twin := Boss.Marker.new()                          # where the next blow comes down while the last one still shows
var red: Boss.Marker
var told := 0                                          # when that was shown, and how long it is till then
var tells := 1
var next_at := Vector2.ZERO                            # where he cuts back,
var next_way := 0
var next_ms := 0                                       # and how long it takes him to get there
var stands_at := Vector2.ZERO                          # where his sword goes in
var was_at := Vector2.ZERO                             # where he set off
var drips := 0                                         # when the next splinter falls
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
	rest_ms = RESTS[0]
	for p in Burden.PICTURES:
		pages.append(Game.tex(Burden.SHEET % p))
	for p in ["feet", "ring", "slash", "flame", "clang"]:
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
	level.block([Stage.LEFT, 34, Stage.BROAD, 20])             # (as far as that one can go)
	level.block([Burden.GATE.position.x, Burden.GATE.position.y, Burden.GATE.size.x, Burden.GATE.size.y])
	reach = Vector2(CLOSE, CLOSE * Lesson.FLAT)
	collision_mask |= PEN
	_pen()
	red = marker
	twin.z_index = -1
	twin.radius = 0.0
	twin.landed_at = 0
	get_parent().add_child.call_deferred(twin)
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
	blow["knockback_px"] = {"piece": 12, "bit": 8, "cut": 20, "wave": 14, "chop": 16, "blade": 16, "stab": 16, "step": 26, "run": 20, "night": 0}[move]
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
	elif not state in ON:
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
	twin.visible = false
	if is_instance_valid(ban):
		ban.queue_free()
	to_come.clear()
	strokes = 0
	again = 0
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
	for c in get_tree().get_nodes_in_group("cracks"):
		c.struck = true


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
	twin.visible = false
	state = "rest"
	state_at = Game.now() + ms
	play(_act("idle"))


func _wants() -> float:
	return CLOSE if attack == "cut" else AFAR


func _gait(_far: float) -> bool:
	var hero := Lesson.hero_of(self)
	var far := Lesson.far(hero.global_position, global_position) if hero else 0.0
	var runs := far > _wants() + 16.0 or anim == _act("run") and far > _wants()
	speed = RUNS if runs else WALKS
	play(_act("run" if runs else "walk"))
	return true


func _red() -> Boss.Marker:
	## The other one: the last blow is still white.
	red = twin if red == marker else marker
	return red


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
		goal = Vector2.ZERO
		_red().mark(global_position, STEPS)
		return
	if state == "rest" and far > _wants() and not attack in ["lift", "step"]:
		state = "move"
		state_at = Game.now()
		reach = Vector2(1, Lesson.FLAT) * (_wants() - 8.0)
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
			way = roundi(Burden.way16(hero.global_position - global_position, Lesson.FLAT) / 2.0) % 8 * 2
			aim = way / 2
			_red().fan(global_position, BLADE, Burden.toward16(way, Lesson.FLAT), ARC, Lesson.FLAT)
			_flies(global_position, way, _long("cut_up") + STEP_MS)
		"stab":
			_face(to)
			strokes = STROKES[int(bare)]
			_aims(hero, "stab_up")
		"step":
			again = int(bare)
			_falls_on(hero)
		"lift":
			var far := Lesson.far(hero.global_position, global_position)
			var by := (hero.global_position - global_position) * (maxf(0.0, far - 80.0) / maxf(far, 1.0) if far > 88.0 else 0.0)
			goal = (global_position + by).clamp(Vector2(Stage.LEFT + 50, 128), Vector2(Stage.RIGHT - 50, 262)).round()
			if global_position.distance_to(goal) > 12.0:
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
			global_position.y = 98.0 + 36.0 * ms / 1000.0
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
				_rest(FALLING[int(bare)])
		"cut_up", "cuts", "follows", "back_up", "back_waits", "backs", "chop_up", "chops", "chopped":
			_cuts_on(t, ms, k, over, hero)
		"stab_up", "stab_more":
			red.progress = k
			if over:
				_enter("stabs")
		"stabs":
			if not struck and ms >= STEP_MS:
				_puts_it_in(hero)
			if over:
				_enter("pulls" if strokes > 0 else "sticks")
		"pulls":
			if over:
				strokes -= 1
				if strokes > 0:
					_face(to)
					_aims(hero, "stab_more")
				else:
					for p in Burden.Pool.all(self):        # and they close behind it
						p.closes()
					_rest(rest_ms)
		"step_up":
			if goal == Vector2.ZERO:                       # (on the spot)
				red.progress = k
				if over:
					_enter("steps")
					red.land()
					_stamps(hero)
				return
			marker.progress = k * 0.4
			twin.progress = k
			if over:
				_enter("runs")
				treads = 0
		"runs", "brakes", "stomps":
			_runs(ms, k, over, hero)
		"sticks", "steps", "reels":
			if over:
				_rest(rest_ms / 2)
		"gives_way":
			if not struck and ms >= 167:
				struck = true
				Game.shake(5, 300)
			if over:
				_enter("kneels")
		"kneels", "lies":
			var left := _long(state) - ms
			if left < RISES and not struck:                # and as he gets up his foot comes down
				struck = true
				_red().mark(global_position, STEPS)
			if struck:
				red.progress = clampf(1.0 - float(left) / RISES, 0.0, 1.0)
			if over:
				red.land()
				_stamps(hero)
				state = "rest"                             # (the ring is white for a moment)
				state_at = t + 180
				play(_act("idle"))
		"splits":
			if not struck and ms >= STEP_MS * 5:
				struck = true
				_drops_his_helm()
			if over:
				bare = true
				rest_ms = RESTS[1]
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
			global_position = global_position.move_toward(goal, RUNS * get_physics_process_delta_time())
			if over or by.length() < 2.0:
				_offers(hero)
		"lift_up", "lifts":
			ban.progress = clampf(1.0 - float(due - t) / (_long("lift_up") + _long("lifts") + STEP_MS), 0.0, 1.0)
			if t >= drips and due - t > RISES:
				drips = t + DRIPS
				_drips(hero)
			if over:
				_enter("lifts" if state == "lift_up" else "falls")
		"falls":
			if not struck and ms >= STEP_MS:
				_comes_down(hero)
			if over:
				_enter("lies")
				if not caught:
					state_at -= 760                    # (he is up again sooner)
		_:
			_ends_so(hero, ms, over)


# ---- Pieces of the Night

func _throws_off(hero: Hero, ahead := 0) -> void:
	## The first a step from where Lio is going, so in its ring he has to do something; the others round about. ahead: so many, over his head and before his feet.
	var at := global_position + Lesson.toward(aim * PI / 4.0) * 84.0 if ahead else hero.global_position + hero.velocity.limit_length(76.0) * 0.35
	var n := ahead if ahead else int(PIECES[int(bare)])
	at = _room_for(at, [], NEAR)
	var had: Array[Vector2] = [at]
	if not ahead:
		had.append(_room_for(at, had, BACK))           # (the last one has its place before the others do: soon there is none left so near to the first)
	for i in n:
		if i == n - 1 and not ahead:
			at = had[1]
		elif i:
			at = _room_for(at, had, AWAY)
			had.append(at)
		Burden.Piece.breaks_off(self, shoulders(), at, i % 3, int(FIRST[int(bare)]) + i * int(NEXT[int(bare)]))


func _room_for(at: Vector2, had: Array[Vector2], off: Array) -> Vector2:
	## Not under him, not in the gate, not on another one. If there is no room so near, further off.
	var best := at.clamp(Burden.FALLS.position, Burden.FALLS.end)
	var most := -INF
	for i in 240:
		var p := (at + Lesson.toward(randf() * TAU) * randf_range(off[0], off[1])).round()
		var q := p.clamp(Burden.FALLS.position, Burden.FALLS.end)
		var good := -p.distance_to(q) * 2.0
		good -= _crowds(40.0 - Lesson.far(q, global_position))
		for h in had:
			good -= _crowds(56.0 - Lesson.far(q, h))
		if good > most:
			most = good
			best = q
	return best if most > -400.0 or off[1] > 400.0 else _room_for(at, had, [off[0], off[1] * 2.0])


static func _crowds(by: float) -> float:
	## by: px, so much too near. 15 of them, and they lie on one another: better anywhere else.
	return maxf(0.0, by) * 3.0 + (400.0 if by > 15.0 else 0.0)


# ---- Flare Slash

func _flies(from: Vector2, way_: int, ms: int) -> void:
	## What leaves his blade as he cuts.
	var u := Burden.toward16(way_, Lesson.FLAT)
	Burden.Wave.goes(self, from + u * LEAVES, from + u * 120.0, ms)


func _answers(n: int) -> void:
	## His cut comes out of every other pool; and as he cuts back, out of the rest.
	var i := 0
	var late := 110
	for p in Burden.Pool.all(self):
		if i % 2 == n:
			to_come.append([Game.now() + late, p])
			late += IN_TURN
		i += 1


func _pulled_on(hero: Hero) -> void:
	## It pulls him round, and on: from where he cuts next, and which way. He goes after Lio, but only so far.
	var by := hero.global_position - global_position
	var far := Lesson.far(hero.global_position, global_position)
	var px := minf(PULLED, far - CLOSER) if far > CLOSER + 22.0 else 0.0
	next_at = (global_position + by * px / maxf(far, 1.0)).clamp(ROOM.position, ROOM.end).round()
	next_ms = int(Lesson.far(next_at, global_position) / RUNS * 1000.0)
	next_way = roundi(Burden.way16(hero.global_position - next_at, Lesson.FLAT) / 2.0) % 8 * 2
	was_at = global_position


func _cuts_on(t: int, ms: int, k: float, over: bool, hero: Hero) -> void:
	if state == "cut_up":
		red.progress = k
	elif state != "chopped" and (state != "cuts" or struck) and (state != "backs" or struck) and (state != "chops" or not struck):
		red.progress = clampf(float(t - told) / tells, 0.0, 1.0)
	match state:
		"cut_up":
			if over:
				_enter("cuts")
		"cuts":
			if not struck and ms >= STEP_MS:
				_cut_lands(hero, false)
				_answers(0)
				_pulled_on(hero)
				tells = _long("cuts") - STEP_MS + (next_ms + _long("back_up") if next_ms > 40 else _long("back_waits")) + 40
				told = t
				_red().fan(next_at, BLADE, Burden.toward16(next_way, Lesson.FLAT), ARC, Lesson.FLAT)
				_flies(next_at, next_way, tells)
			if over:
				_enter("follows" if next_ms > 40 else "back_waits")
		"follows":
			_face((next_at - global_position) / GROUND)
			global_position = was_at.lerp(next_at, clampf(float(ms) / next_ms, 0.0, 1.0))
			if ms >= next_ms:
				_enter("back_up")
		"back_up", "back_waits":
			way = next_way
			aim = way / 2
			if over:
				_enter("backs")
		"backs":
			if not struck and ms >= 40:
				_cut_lands(hero, true)
				_answers(1)
				if bare:                                   # and once more, with all that weighs on him
					way = Burden.way16(hero.global_position - global_position, Burden.LIES)
					told = t
					tells = _long("backs") - 40 + _long("chop_up") + STEP_MS
					_red().mark(global_position, Burden.Crack.BROAD, Burden.toward16(way, Burden.LIES) * (Burden.Crack.FROM + Burden.Crack.MANY * Burden.Crack.GAP))
					red.lean = Burden.LIES
			if over:
				if bare:
					_enter("chop_up")
				else:
					_rest(rest_ms)
		"chop_up":
			aim = roundi(way / 2.0) % 8
			if over:
				_enter("chops")
		"chops":
			if not struck and ms >= STEP_MS:
				struck = true
				red.land()
				Game.shake(6, 420)
				Burden.Crack.runs(self, way)
			if over:
				_enter("chopped")
		"chopped":
			if over:
				_rest(rest_ms)


func _cut_lands(hero: Hero, back_: bool) -> void:
	struck = true
	red.land()
	Burden.Low.sweep(get_parent(), global_position, way / 2, back_)
	Game.shake(3, 160)
	if red.holds(hero.global_position):
		harms(hero, "cut", global_position)


# ---- The Hollow Gate

func _aims(hero: Hero, next: String) -> void:
	## His sword goes into the dark at his feet, and comes out of theirs: of those that lie nearest to Lio, and with the next stroke of others.
	_enter(next)
	stands_at = global_position + Lesson.toward(aim * PI / 4.0) * STICKS
	_red().mark(stands_at, AROUND)
	var there := Burden.Pool.all(self)
	if there.is_empty():
		strokes = 0
		return
	var at := hero.global_position
	there = there.filter(func(p): return ((p.position - at) / Vector2(1, Burden.LIES)).length() < Burden.Blade.REACH + 60.0)
	there.sort_custom(func(p, q): return p.used < q.used if p.used != q.used else ((p.position - at) / Vector2(1, Burden.LIES)).length() < ((q.position - at) / Vector2(1, Burden.LIES)).length())
	for p in there.slice(0, LEAST[int(bare)]):
		p.used = Game.now()
		Burden.Blade.comes(self, p, at + hero.velocity.limit_length(76.0) * 0.25, _long(next) + STEP_MS)


func _puts_it_in(hero: Hero) -> void:
	struck = true
	Game.shake(4, 240)
	red.land()
	Burden.Low.quake(get_parent(), stands_at, 0)
	if red.holds(hero.global_position):
		harms(hero, "stab", stands_at)
	if strokes > 0:
		Burden.Pool.at_his_feet(get_parent(), stands_at, 520)
	else:
		Lesson.Once.clang(get_parent(), stands_at)


# ---- A Heavy Step

func _stamps(hero: Hero) -> void:
	## All that he carries, on one foot. (What is red there has been told.)
	Game.shake(6, 360)
	Burden.Low.quake(get_parent(), global_position, 1)
	for i in 10:
		var at := global_position + Lesson.toward((i * 36.0 + 12.0) * PI / 180.0) * STEPS * (0.94 if i % 2 else 0.62)
		if at.y > 50.0:
			Burden.Smash.splinter(get_parent(), at, 150 if i % 2 else 60)
	if Lesson.far(hero.global_position, global_position) <= STEPS:
		harms(hero, "step", global_position)


func _falls_on(hero: Hero) -> void:
	## It goes ahead of him, and he has to run so as not to lie under it. He can't stop where he wants to: past Lio, and then his foot comes down.
	var at := hero.global_position + hero.velocity.limit_length(76.0) * 0.25
	var far := maxf(1.0, Lesson.far(at, global_position))
	goal = (global_position + (at - global_position) * clampf(far + PAST, RUNS_FOR[0], RUNS_FOR[1]) / far).clamp(ROOM.position, ROOM.end).round()
	_enter("step_up")
	aim = dir8((goal - global_position) / GROUND)
	stepped_at = Game.now()
	was_at = global_position
	marker.mark(goal, STEPS)
	red = marker
	var by := goal - global_position
	var most := Lesson.far(goal, global_position)
	if most > STEPS + 14.0:                            # (else his foot comes down on all of it)
		twin.mark(global_position, UNDER, by * (most - STEPS + 6.0) / most)
	else:
		twin.visible = false


func _runs(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"runs":                                        # each of his feet shakes the ground, and whoever is under them is run down
			marker.progress = 0.4 + 0.5 * (1.0 - Lesson.far(goal, global_position) / maxf(1.0, Lesson.far(goal, was_at)))
			var n := (ms + 34) / (3 * STEP_MS)
			if n > treads:
				treads = n
				Game.shake(3, 130)
				Burden.Low.quake(get_parent(), global_position, 0)
				if Lesson.far(hero.global_position, global_position) <= TREAD:
					harms(hero, "run", global_position)
			if Lesson.far(hero.global_position, global_position) <= 18.0:
				harms(hero, "run", global_position)
			var by := goal - global_position
			_face(by)
			global_position = global_position.move_toward(goal, RUNS * (0.8 if absf(by.y) > absf(by.x) else 1.0) * get_physics_process_delta_time())
			if over or by.length() < 1.0:
				global_position = goal
				twin.visible = false
				_enter("brakes")
		"brakes":
			marker.progress = 0.9 + 0.1 * k
			if over:
				_enter("stomps")
				marker.land()
				_stamps(hero)
				_throws_off(hero, AHEAD[int(bare)])
		"stomps":
			if over:
				if again > 0:                              # and back again
					again -= 1
					_falls_on(hero)
				else:
					_rest(rest_ms)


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
	drips = Game.now() + 350
	_says("YOU CAN'T CARRY THIS ALONE." if said == 0 else "CARRY THIS.", 1100)
	said += 1


func _beside(i: int) -> Vector2:
	return (global_position + Lesson.toward(i * PI / 4.0) * BESIDE).round()


func _drips(hero: Hero) -> void:
	## He can't hold it: splinters of it come down all round, but never where one has to go.
	if not is_instance_valid(place):
		return
	var best := hero.global_position
	var most := -INF
	var free_ := 0.0
	for i in 14:
		var at := (hero.global_position + Lesson.toward(randf() * TAU) * randf_range(30.0, 140.0)).clamp(Burden.FALLS.position, Burden.FALLS.end)
		var off := at.distance_to(Geometry2D.get_closest_point_to_segment(at, hero.global_position, place.position))
		var good := minf(40.0, off) * 2.0 - at.distance_to(hero.global_position) * 0.4 - maxf(0.0, 50.0 - Lesson.far(at, place.position)) * 4.0 + randf() * 20.0
		if good > most:
			most = good
			best = at
			free_ = off
	if free_ > 32.0:
		Burden.Rain.falls(self, best)


func _comes_down(hero: Hero) -> void:
	struck = true
	ban.queue_free()                                   # (all of the field, white for a moment, would be too much)
	Burden.Rush.runs(get_parent(), global_position, place.position if is_instance_valid(place) else global_position)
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
	return state in ["shrugs", "cuts", "backs", "chops", "stabs", "falls", "steps", "brakes", "stomps", "splits"] or ending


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
	goal = MIDDLE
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
			global_position = global_position.move_toward(goal, RUNS * 0.8 * get_physics_process_delta_time())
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
					from.append(goal + s if back.many == 0 or (goal + s).distance_to(hero.global_position) > 26.0 else Vector2(-4000, -4000))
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
				Burden.Page.falls(get_parent(), hero.global_position + Vector2(36 if hero.global_position.x < Stage.RIGHT - 58.0 else -36, 3))
		"end_page":
			if over:
				_enter("end_gate")
				dusk.opens()
		"end_gate":
			if over:
				dead = true
				died.emit()
				set_physics_process(false)
