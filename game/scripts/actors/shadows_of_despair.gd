class_name Despair
extends Boss
## The Shadows of Despair (docs/script/arc-6-no-one-offered.md, chapter 18). "Shadows shaped like everyone he loves: Elise, little Mae, the townsfolk, all turning their backs on him." It is a
## memory of Aldric's, and Lio stands in it with Aldric's lantern. What the fight is made of is in lamplight.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-despair.js):
## The one rule: a shadow falls away from the light, always. So she stands behind it, and has her back to it, wherever it goes, and a blow from behind goes through her as through smoke. Either
## Lio gets before her, or he sends the lantern through her: she never sees it come, for she never looks at it.
## The Long Shadow: the nearer somebody stands to a light, the larger his shadow. She comes between Lio and his, right up to it, and hers gets up, with hands, all the way out to the night; and
## again, wherever he is now. Move the light, and it falls elsewhere.
## Come Here: for who stands before her for long. She has nobody in her arms, then.
## Round and Round: six of them go round the light, and their shadows are the spokes of a wheel; later six more, the other way. Everyone Leaves: eight walk out into the night, and then eight more,
## and each takes a little of the light along.
## The Red Scarf: the light goes down, and all that one sees of her is where she will come. If the lantern stands in her way, she runs into it.
## You Were Always Alone (from a little over half on): ten of them shut the light in, and it only gets out over the smallest.
## The end is in the script. "The fight cannot be won."

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [900, "rise", [0]],                       # an empty square, and a lantern
	"rises": [830, "rise", [0, 0, 1, 2, 3, 4, 4, 4]],
	"stirs": [800, "call_windup", [0, 1, 2, 2]],
	"again": [580, "call_windup", [1, 2, 2]],
	"wakes": [420, "call", []],
	"opens": [800, "embrace_windup", [0, 1, 2, 3, 3]],
	"closes": [332, "embrace", [0, 1, 2, 3]],
	"empty": [1300, "empty", []],
	"calls": [500, "call_windup", [0, 1, 2]],
	"calling": [12000, "call", []],                    # (till they are gone)
	"sinks": [415, "fade", [0, 1, 2, 3, 4]],
	"hangs": [580, "fade", [4]],
	"flies": [900, "dash", []],                        # (till she is there)
	"slips": [166, "fade", [3, 4]],
	"comes": [415, "rise", [0, 1, 2, 3, 4]],
	"breathes": [1000, "empty", []],
	"gathers": [415, "fade", [0, 1, 2, 3, 4]],
	"enters": [415, "rise", [0, 1, 2, 3, 4]],
	"alone": [12000, "idle", []],                      # (till they are gone)
	"burns": [332, "burnt", [0, 1, 2, 3]],
	"dazed": [1800, "dazed", []],
	"end_gust": [900, "burnt", [0, 1, 2, 3, 3, 3, 3]],
	"end_walks": [1900, "walk", []],
	"end_looks": [2700, "death", [0, 1, 2, 3, 4, 5, 5, 5, 5, 6, 7, 6, 7, 6, 7, 8, 9, 10, 11, 12, 13, 14, 14]],
	"end_kneels": [2300, "death", [14]],
	"end_book": [4500, "death", [14]],
	"end_yes": [1700, "death", [14]],
	"end_stands": [700, "death", [14]],
	"end_swings": [900, "death", [14]],
	"end_dawns": [2100, "death", [14]],
	"end_page": [2000, "death", [14]],
	"end_words": [2300, "death", [14]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"shadow": 0.9, "embrace": 1.25, "round": 0.7, "leave": 0.55, "scarf": 0.9, "ring": 0.35, "night": 0.35}
const TURNS := [["shadow", "round", "shadow", "scarf", "shadow", "leave"], ["alone", "shadow", "round", "scarf", "shadow", "leave"]]       # in turn; in the second half
const OPEN := {"empty": 1.5, "breathes": 1.5, "burns": 1.5, "dazed": 1.5}                                                                  # so much a blow does then
const SMOKE := 0.25                                    # and from behind so much
const ALL_ROUND := ["burns", "dazed"]                  # then it is the same from everywhere
const HURT := {"burns": 0.03, "faced": 0.006}          # of her HP: the light through her, and one of them looked in the face
const CALM := ["rest", "calls", "calling"]             # then she keeps behind the light
const GROUND := Lamplight.GROUND
const HP := 1900
const MIDDLE := Vector2(120, 166)                      # of the sun in the stones: there stands the lantern
const ROOM := Rect2(Stage.LEFT + 36, 84, Stage.BROAD - 72, 178)                # so far from the walls that one gets before her
const RINGS := Rect2(Stage.LEFT + 92, 102, Stage.BROAD - 184, 146)                # so far from them that there is room round the lantern for all of them, and for Lio round those
const FIELD := Rect2(Stage.LEFT + 20, 58, Stage.BROAD - 40, 232)                # and as far as this she flies
const NEAREST := 56.0                                  # px over the ground: she keeps no nearer to the light,
const FARTHEST := 110.0                                # and no farther
const GLIDES := 66.0                                   # px a second, over the ground
const DRIFTS := 0.35                                   # radians a second: and to where Lio isn't
const MOST := 310.0                                    # px over the ground: so far the lantern shines at first,
const LEAST := 150.0                                   # and at last
const LOW := 46.0                                      # and while she hunts
const EACH := 0.06                                     # so much of its light one of them takes along
const BODY := Vector2(9, 5)                            # she stands on so much ground
const STEPS_UP := 24.0                                 # px over the ground from the light: there she stands for the Long Shadow,
const SPREADS := 14.0                                  # and with her arms open she is so wide, to either side;
const TIMES := [2, 3]                                  # and so often it gets up
const LONG := ["stirs", "again", "wakes"]
const ARMS := 84.0                                     # px over the ground: as far as she reaches (and the hands in the ground with her),
const WIDE := 1.25                                     # and so far to either side (radians)
const LUNGE := 24.0
const PATIENT := 670                                   # ms: so long he can stand before her,
const LONELY := 4600                                   # and so long at least from one embrace to the next
const FLIES := 500.0                                   # px a second, over the ground
const LANE := 30.0                                     # half as wide as her way,
const TOUCHES := 18.0                                  # and so near the lantern is in it
const HUNTS_ON := [4, 6]                               # so often she comes
const WAVES := [2, 3]                                  # so many times eight of them leave,
const NEXT := 1260                                     # ms from the one to the next,
const SETS := 32.0                                     # px from the light
const AGAIN := 3800                                    # ms: so long the light does nothing to her then
const LATE := 0.55                                     # of her HP: the second half
const LEFT := 0.1                                      # of her HP, and it is over
const BREAKS := 0.05                                   # of her HP: so much, and the ring breaks
const LAMP_END := Vector2(134, 192)                    # where the lantern is, at the end,
const KNEES := Vector2(117, 191)                       # where he is,
const BOOK := Vector2(119, 150)                        # and what comes to him then

var lamp := Lamplight.Lamp.new()
var square := Lamplight.Square.new()
var scarf := Lamplight.Scarf.new()
var moths := Lamplight.Moths.new()
var eyes := Lamplight.Eyes.new()
var shade := Lamplight.Shade.new()
var huge: Lamplight.Shade                              # what she throws, right at the light,
var huge_way := 0.0                                    # and where to
var came := Vector2.ZERO                               # where she was, seen from the light: which way, and how far
var stays := false                                     # it has been struck: she stands where she is
var times := 0
var waves := 0
var leave_way := 0.0
var ring: Lamplight.Round
var turn_i := 0
var late := false
var stolen := 0.0                                      # so much of the light they have taken along
var near_since := 0
var hugged_at := -9999
var hugs := false
var from := Vector2.ZERO
var goal := Vector2.ZERO
var hunts := 0
var unburnt := 0                                       # until then the light does nothing to her
var burnt := 0                                         # so often it has gone through her
var ring_hp := 0
var glides := false
var hands_at := 0
var ending := false
var shines := 0.0                                      # the lantern, at the end
var met := Vector2.ZERO                                # where the last blow met her


func _ready() -> void:
	super()
	high = 36.0
	speed = 0.0
	farewell = "Dawn"
	lingers = 2.6
	rest_ms = 240
	for p in Lamplight.PICTURES:
		pages.append(Game.tex(Lamplight.SHEET % p))
	for p: Dictionary in Game.data("npc/cast.json")["people"]:
		if p["name"] == "The Book":                    # that is what comes when all of them have gone
			was = p
			pages.append(Game.tex(p["sheet"]))
	max_hp = HP
	hp = max_hp
	position = MIDDLE + Vector2(0, -42)
	box = Vector2.ZERO
	marker.tone = Color8(0xE4, 0x30, 0x4C)
	shadow.visible = false                             # (she stands in smoke)
	shade.at = position
	shade.half = 9.0
	lamp.it = self
	lamp.position = MIDDLE
	square.it = self
	square.lamp = lamp
	square.wide = 250.0
	moths.lamp = lamp
	eyes.square = square
	for n in [square, lamp, scarf, moths, eyes]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # a square has no columns
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	aim = 6                                            # with her back to him
	dir = 6
	state = "waits"
	state_at = -1
	remove_from_group("foe")
	play("rise")


# ---- the light

func light() -> float:
	if ending:
		return shines
	if hunting():
		return LOW
	return lerpf(LEAST, MOST, clampf((float(hp) / max_hp - LEFT) / (1.0 - LEFT), 0.0, 1.0)) * (1.0 - stolen)


func hunting() -> bool:
	## The light is low, and there are no hands in the dark. There is she.
	return state in ["sinks", "hangs", "flies", "slips"]


func here() -> bool:
	return not dead and not ending and not state in ["waits", "rises", "hangs", "slips", "gathers", "enters"]


func burns() -> void:
	## The lantern has come through her.
	if not here() or Game.now() < unburnt or state in ALL_ROUND:
		return
	burnt += 1
	_clears()
	_enter("burns")
	_loses("burns", position + Vector2(0, -34))
	Game.shake(4, 260)
	for i in 6:
		Lamplight.Bit.flies(get_parent(), position + Vector2(0, -20 - i * 6), null, Lamplight.toward(TAU * i / 6.0) * 70.0 + Vector2(0, -20))


func takes() -> void:
	## One of them has got out into the dark, and what he took along is gone.
	stolen = minf(0.6, stolen + EACH)


func faced(m: Lamplight.Townsman) -> void:
	## Somebody has looked one of them in the face.
	_loses("faced", m.position + Vector2(0, -20))
	if m.leaves:
		Lamplight.Bit.flies(get_parent(), m.position + Vector2(0, -22), lamp, Vector2(0, -40), func() -> void: stolen = maxf(0.0, stolen - EACH))


# ---- blows

func nearest(at: Vector2) -> Vector2:
	var to := (at - global_position) / BODY
	return at if to.length() <= 1.0 else global_position + to.normalized() * BODY


func told_at() -> Vector2:
	return met


func before(at: Vector2) -> bool:
	## Somebody there sees her face.
	return ((at - global_position) / GROUND).normalized().dot(Vector2.from_angle(dir * PI / 4.0)) > 0.12


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or ending or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"night": 16, "ring": 12, "leave": 14}.get(move, 20)
	if move in ["embrace", "scarf"]:
		blow["toss_px"] = 40.0
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here():
		return
	met = global_position + Vector2(0, -26)
	var t := maxi(stop_until, Game.now())
	var much := float(OPEN.get(state, 1.0))
	if not before(at) and not state in ALL_ROUND:
		much = SMOKE
		Lamplight.puff(get_parent(), global_position + (at - global_position).normalized() * 5.0 + Vector2(0, -34))
	var least := roundi(max_hp * LEFT)
	var before_ := hp
	super(clampi(roundi(dmg * much), 1, maxi(1, hp - least)), at, tier, stun_ms)
	ring_hp += before_ - hp
	if OWN.has(state) and state_at >= 0:               # a blow stops her, too: then she goes on
		state_at += maxi(0, stop_until - t)
	_is_it_over()


func _loses(how: String, where: Vector2) -> void:
	var much := mini(maxi(1, roundi(max_hp * float(HURT[how]))), hp - roundi(max_hp * LEFT))
	if dead or ending or much < 1:
		return
	met = where
	var lit := [flash_until, stop_until]
	super.take_hit(much, global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 0, "shake_px": 0})
	if how == "faced":
		flash_until = lit[0]
		stop_until = lit[1]
	_is_it_over()


func _is_it_over() -> void:
	var hero := Lesson.hero_of(self)
	if not ending and hp <= roundi(max_hp * LEFT) and hero and not hero.dead:
		_ends()


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][1])
	if not next in LONG:
		_sleeps()


func _rest(ms: int) -> void:
	marker.visible = false
	scarf.visible = false
	_sleeps()
	super(ms)


func _clears() -> void:
	## All of them go.
	_sleeps()
	marker.visible = false
	scarf.visible = false
	for r in get_tree().get_nodes_in_group("round"):
		r.ends()
	for m in get_tree().get_nodes_in_group("folk"):
		m.goes()
	lamp.shuts(false)


func _folk() -> bool:
	return get_tree().get_nodes_in_group("folk").any(func(m: Lamplight.Townsman) -> bool: return not m.dead)


func _face(_way: Vector2) -> void:
	## She turns to nobody. She has her back to the light, and that is all.
	super((global_position - lamp.position) / GROUND)


func _next(hero: Hero) -> void:
	if not late and hp <= max_hp * LATE:
		late = true
		turn_i = 0
		rest_ms = 150
	if _hugs(hero, PATIENT / 2):
		return
	var turns: Array = TURNS[int(late)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	match attack:
		"shadow":
			times = 0
			_stirs(hero, "stirs")
		"round", "leave":
			_enter("calls")
		"scarf":
			hunts = 0
			_enter("sinks")
		"alone":
			_enter("gathers")


func _hugs(hero: Hero, ms: int) -> bool:
	## He has been standing before her for so long.
	var t := Game.now()
	if not before(hero.global_position) or Lamplight.far(hero.global_position, global_position) > ARMS:
		near_since = t
		return false
	if t - near_since < ms or t - hugged_at < LONELY:
		return false
	hugged_at = t
	attack = "embrace"
	aim = dir
	marker.fan(global_position, ARMS, Vector2.from_angle(dir * PI / 4.0) * GROUND, WIDE, GROUND.y)
	_enter("opens")
	return true


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var long := float(OWN[state][0])
	var k := clampf(ms / long, 0.0, 1.0)
	var over := ms >= long
	velocity = Vector2.ZERO
	if ending:
		_ends_so(hero, ms, k, over)
		return
	match state:
		"waits":
			if over:
				_enter("rises")
		"rises":
			if over:
				_rest(250)
		"stirs", "again":
			_steps_up(k)
			if over:
				times += 1
				_enter("wakes")
				huge.wakes = 1.0
				Game.shake(4, 260)
		"wakes":
			_face(Vector2.ZERO)
			huge.at = global_position
			if over and times < int(TIMES[int(late)]) and not hero.dead:
				_stirs(hero, "again")
			elif over:
				_rest(rest_ms)
		"opens":
			marker.progress = k
			if over:
				from = global_position
				goal = from + Vector2.from_angle(dir * PI / 4.0) * GROUND * LUNGE
				hugs = false
				_enter("closes")
		"closes":
			var u := clampf(ms / 200.0, 0.0, 1.0)
			global_position = from.lerp(goal, 1.0 - (1.0 - u) * (1.0 - u)).clamp(FIELD.position, FIELD.end)
			if not struck and ms >= STEP_MS:
				struck = true
				marker.land()
				hugs = marker.holds(hero.global_position) and harms(hero, "embrace", global_position)
				_grasps(30)
				Game.shake(4, 200)
			if over:
				if hugs:
					_rest(rest_ms)
				else:
					_enter("empty")
		"empty", "breathes":
			if over:
				_rest(rest_ms / 2)
		"calls":
			_face(Vector2.ZERO)
			_hands_it_in()
			if over:
				_calls(hero)
		"calling":
			_face(Vector2.ZERO)
			var waits: bool = attack == "leave" and waves < int(WAVES[int(late)]) and not hero.dead
			if waits and ms >= waves * NEXT:
				_leave()
			if ms > 700 and not waits and not _folk() or over:
				_clears()
				_rest(rest_ms)
		"sinks":
			if over:
				_hangs(hero)
		"hangs":
			if k < 0.5:
				_draws_line(hero)
			scarf.lies(from, goal, k * 1.5)
			marker.progress = k
			marker.aims = k < 0.5
			if over:
				marker.land()
				global_position = from
				aim = dir8((goal - from) / GROUND)
				dir = aim
				_enter("flies")
		"flies":
			_flies(hero, ms)
		"slips":
			if over:
				hunts += 1
				if hunts < int(HUNTS_ON[int(late)]) and not hero.dead:
					_hangs(hero)
				else:
					_comes_up(hero)
		"comes":
			if over:
				_enter("breathes")
		"gathers":
			_hands_it_in()
			if over:
				_shuts_in(hero)
		"enters", "alone":
			_stands_in_ring(hero)
			if state == "enters" and over:
				_enter("alone")
		"burns":
			_face(Vector2.ZERO)
			if over:
				_enter("dazed")
		"dazed":
			_face(Vector2.ZERO)
			if over:
				unburnt = t + AGAIN
				_rest(140)


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	shade.at = global_position
	if here() != is_in_group("foe"):
		if here():
			add_to_group("foe")
		else:
			remove_from_group("foe")
	if here() != square.shades.has(shade):
		if here():
			square.shades.append(shade)
		else:
			square.shades.erase(shade)
	if frozen() or ending:
		return
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and state == "rest" and _folk():
		_clears()
	if stolen > 0.0 and state != "calling":
		stolen = maxf(0.0, stolen - dt * 0.13)
	if state in CALM:
		_glides(dt, hero)
	if state == "rest" and hero and not hero.dead:
		_hugs(hero, PATIENT)


func _glides(dt: float, hero: Hero) -> void:
	## She keeps behind the light, as a shadow does: never near, never far, and rather where Lio isn't. (While it slides she doesn't: she hasn't seen it.)
	if lamp.fast > 40.0:
		return
	var q := (global_position - lamp.position) / GROUND
	var angle := q.angle()
	if hero:
		angle = rotate_toward(angle, ((lamp.position - hero.global_position) / GROUND).angle(), DRIFTS * dt)
	var to := _roomed(angle, clampf(q.length(), NEAREST, FARTHEST))
	var far_ := Lamplight.far(to, global_position)
	glides = far_ > (0.4 if glides else 3.0)
	if glides:
		global_position = Lamplight.goes(global_position, to, GLIDES * dt)
	if state == "rest" and _stood():
		play("walk" if glides else "idle")
	_face(Vector2.ZERO)


func _roomed(angle: float, d: float) -> Vector2:
	## So far from the lantern, that way or as nearly that way as there is room for her, and for Lio before her.
	for i in 13:
		for turn: int in [i, -i]:
			for r: float in [d, NEAREST]:
				var p := lamp.position + Lamplight.toward(angle + turn * PI / 12.0) * r
				if ROOM.has_point(p):
					return p
	return global_position


func _striking() -> bool:
	return state in ["closes", "flies", "slips", "comes", "enters"] or ending


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][2]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(Game.now() - state_at) / float(OWN[state][0]) * shown.size()), 0, shown.size() - 1)]


# ---- The Long Shadow

func _sleeps() -> void:
	if huge:
		huge.wakes = 0.0                               # (and the hands in it go down)
		square.shades.erase(huge)
		huge = null


func _stirs(hero: Hero, next: String) -> void:
	## She comes between him and his light.
	_sleeps()
	_enter(next)
	huge_way = ((hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.27 - lamp.position) / GROUND).angle()
	var q := (global_position - lamp.position) / GROUND
	came = Vector2(q.angle(), q.length())
	stays = false
	huge = Lamplight.Shade.new()
	huge.half = SPREADS
	huge.huge = true
	square.shades.append(huge)
	_steps_up(0.0)


func _steps_up(k: float) -> void:
	## Round it, and up to it. Once it has been struck she stands where she is (she hasn't seen it), and what she throws falls elsewhere.
	if lamp.fast > 30.0:
		stays = true
	if stays:
		huge.at = global_position
	else:
		var u := k * k * (3.0 - 2.0 * k)
		huge.at = lamp.position + Lamplight.toward(huge_way) * STEPS_UP
		global_position = lamp.position + Lamplight.toward(came.x + angle_difference(came.x, huge_way) * u) * lerpf(came.y, STEPS_UP, u)
	huge.wakes = clampf(k, 0.01, 0.999)
	_face(Vector2.ZERO)


func _grasps(many: int) -> void:
	## And with her arms all of theirs close: the ground is full of hands.
	var got := 0
	for i in 300:
		var d := ARMS * sqrt(randf())
		var p := from + Lamplight.toward(randf() * TAU) * d
		if got < many and d > 18.0 and marker.holds(p) and Lamplight.STONES.has_point(p):
			Lamplight.Hand.comes(square, p, null, 0.0, 0.0, roundi(d))
			got += 1


# ---- Round and Round, and Everyone Leaves

func _hands_it_in() -> void:
	## Beside a wall there is no room round the light: hands take it and push it out into the square.
	var to := lamp.position.clamp(RINGS.position, RINGS.end)
	if lamp.position == to:
		return
	lamp.fast = 0.0
	lamp.position = Lamplight.goes(lamp.position, to, 260.0 * get_physics_process_delta_time())
	if Game.now() >= hands_at:
		hands_at = Game.now() + 45
		var back := (lamp.position - to).normalized() * 9.0
		Lamplight.Hand.comes(square, lamp.position + back + Vector2(randf_range(-7, 7), randf_range(-3, 3)))


func _calls(hero: Hero) -> void:
	_enter("calling")
	waves = 0
	leave_way = ((hero.global_position - lamp.position) / GROUND).angle()
	if attack == "round":
		Lamplight.Round.comes(self, randf() * TAU, 1.0 if randf() < 0.5 else -1.0, false, late)


func _leave() -> void:
	## Eight of them, and then eight more where those have left room.
	for i in 8:
		var a := leave_way + TAU * (i + (0.0 if waves % 2 else 0.5)) / 8.0
		Lamplight.Townsman.comes(self, lamp.position + Lamplight.toward(a) * SETS, i * 2 + 1 + waves, dir8(Vector2.from_angle(a))).leaves = true
	waves += 1


# ---- The Red Scarf

func _hangs(hero: Hero) -> void:
	## Somewhere in the dark, not too near: and from there through him, and on.
	var at := hero.global_position
	from = Vector2.INF
	for i in 24:
		var p := at + Lamplight.toward(randf() * TAU) * randf_range(92.0, 124.0)
		if FIELD.has_point(p) and Lamplight.far(p, lamp.position) > LOW + 8.0:
			from = p
			break
	if from == Vector2.INF:
		from = at + (MIDDLE - at).normalized() * 70.0
	global_position = from
	_draws_line(hero)
	_enter("hangs")


func _draws_line(hero: Hero) -> void:
	var u := ((hero.global_position - from) / GROUND).normalized()
	goal = from
	for i in 60:                                       # as far as there is room, and no farther than well past him
		var p := from + u * GROUND * i * 4.0
		if not FIELD.has_point(p) or i * 4.0 > Lamplight.far(from, hero.global_position) + 78.0:
			break
		goal = p
	marker.mark(from, LANE, goal - from)
	marker.lean = GROUND.y


func _flies(hero: Hero, ms: int) -> void:
	var long := Lamplight.far(from, goal)
	var gone := minf(long, ms * FLIES / 1000.0)
	global_position = from + ((goal - from) / GROUND).normalized() * GROUND * gone
	scarf.lies(global_position, goal, 1.0)
	if Game.now() >= hands_at:                         # and hands behind her, to either side
		hands_at = Game.now() + 30
		var side := ((goal - from) / GROUND).normalized().orthogonal() * GROUND
		for q: float in [-1.0, 1.0]:
			Lamplight.Hand.comes(square, global_position + side * q * randf_range(8.0, 28.0))
	if Lamplight.far(lamp.position, global_position) < TOUCHES:        # it stands in her way
		scarf.visible = false
		if Game.now() >= unburnt:
			burns()
			return
	if not struck and Lamplight.far(hero.global_position, global_position) < LANE and marker.holds(hero.global_position) and harms(hero, "scarf", from):
		struck = true
	if gone >= long:
		scarf.visible = false
		_enter("slips")


func _comes_up(hero: Hero) -> void:
	global_position = _roomed(((lamp.position - hero.global_position) / GROUND).angle(), 84.0)
	_face(Vector2.ZERO)
	dir = aim
	_enter("comes")


# ---- You Were Always Alone

func _shuts_in(hero: Hero) -> void:
	lamp.shuts(true)
	lamp.fast = 0.0
	ring_hp = 0
	ring = Lamplight.Round.comes(self, ((hero.global_position - lamp.position) / GROUND).angle(), 1.0 if randf() < 0.5 else -1.0, true)
	_enter("enters")
	Lamplight.say(get_parent(), lamp.position + Vector2(0, -84), "YOU WERE ALWAYS ALONE.")
	_stands_in_ring(hero)
	dir = aim


func _stands_in_ring(hero: Hero) -> void:
	if not is_instance_valid(ring) or ring.ended:
		lamp.shuts(false)
		_rest(rest_ms)
		return
	global_position = ring.hers()
	_face(Vector2.ZERO)
	var out := (hero.global_position - ring.middle) / GROUND
	if out.length() < Lamplight.Round.SHUT + 14.0 and not hero.frozen():       # nobody stays inside: they press him out, and that is all
		hero.move_and_collide(out.normalized() * GROUND * 110.0 * get_physics_process_delta_time())
	if ring_hp >= max_hp * BREAKS:
		_clears()
		Game.shake(4, 260)
		_enter("dazed")


# ---- the end: the fight cannot be won

func _ends() -> void:
	ending = true
	var hero := Lesson.hero_of(self)
	_clears()
	for w in get_tree().get_nodes_in_group("words") + get_tree().get_nodes_in_group("hands"):
		w.queue_free()
	remove_from_group("foe")
	lamp.remove_from_group("foe")
	lamp.fast = 0.0
	shines = minf(square.wide, 130.0)
	moths.visible = false
	hero.swing = {}
	hero.queued = false
	hero.velocity = Vector2.ZERO
	hero.step_until = 0
	hero.kb_px = 0
	hero.toss_from = -Hero.TOSS_MS
	hero.sprite.position.y = 0.0
	hero.set_physics_process(false)
	hero.sprite.material.set_shader_parameter("amount", 0.0)
	if not visible or not sprite.visible or hunting():
		_comes_up(hero)
	_enter("end_gust")
	stop_until = 0


func _he(hero: Hero, act: String, f: int, to := 6) -> void:
	hero.dir = to
	hero.set_frame(int(Hero.ACTIONS[act][0]) * 8 + Hero.ROW_OF_DIR8[to], f)


func _he_goes(hero: Hero, dt: float) -> bool:
	## To his lantern. True when he is there.
	var to := KNEES - hero.global_position
	if to.length() < 1.5:
		hero.global_position = KNEES
		return true
	hero.global_position = hero.global_position.move_toward(KNEES, 62.0 * dt)
	_he(hero, "run", Game.now() / 90 % 8, dir8(to))
	return false


func _ends_so(hero: Hero, ms: int, _k: float, over: bool) -> void:
	var dt := get_physics_process_delta_time()
	match state:
		"end_gust":                                    # all of it goes out of her, and the lantern is blown along the stones
			_he(hero, "idle", 0, dir8(global_position - hero.global_position))
			lamp.position = Lamplight.goes(lamp.position, LAMP_END, 190.0 * dt)
			if not struck:
				struck = true
				Game.shake(5, 420)
			if over:
				_enter("end_walks")
				Lamplight.say(get_parent(), Vector2(120, 78), "YOU'RE ALONE.", Lamplight.THEIRS, 1200)
				for i in 8:
					var a := TAU * (i + 0.5) / 8.0
					var m := Lamplight.Townsman.comes(self, lamp.position + Lamplight.toward(a) * 34.0, i * 2 + 1, dir8(Vector2.from_angle(a)), (i * 3 % 8) * 60)
					m.leaves = true
					m.harmless = true
		"end_walks":                                   # everyone leaves
			lamp.position = Lamplight.goes(lamp.position, LAMP_END, 190.0 * dt)
			shines = 104.0
			_face(Vector2.ZERO)
			global_position = (global_position + ((global_position - lamp.position) / GROUND).normalized() * GROUND * 15.0 * dt).clamp(Vector2(Stage.LEFT + 30, 74), Vector2(Stage.RIGHT - 30, 280))
			if _he_goes(hero, dt):
				_he(hero, "idle", 0, dir8(global_position - hero.global_position))
			if over:
				_enter("end_looks")
				Lamplight.say(get_parent(), Vector2(120, 78), "YOU WERE ALWAYS ALONE.", Lamplight.THEIRS, 900)
		"end_looks":                                   # she looks round, once, and Mae waves
			shines = 82.0
			if _he_goes(hero, dt):
				_he(hero, "idle", 0, dir8(global_position - hero.global_position))
			if over:
				_enter("end_kneels")
		"end_kneels":
			sprite.visible = false
			shines = 26.0
			if _he_goes(hero, dt * 1.6):
				_he(hero, "hurt" if ms < 260 else "death", 1 if ms < 260 else 2)
			else:
				state_at = Game.now()                  # (he had a long way)
			lamp.low = ms > 300
			if not struck and ms >= 800:
				struck = true
				Lamplight.say(get_parent(), hero.global_position + Vector2(0, -58), "I KNOW.", Lamplight.HIS, 900)
			if over:
				_enter("end_book")
				freed = Freed.new()
				freed.entry = was
				freed.position = BOOK
				freed.z_index = 1
				get_parent().add_child(freed)
		"end_book":                                    # in the black, a soft glow
			_he(hero, "death", 2)
			if not struck and ms >= 1750:              # (it has begun to write)
				struck = true
				Lamplight.say(get_parent(), BOOK + Vector2(0, -92), "DO YOU WANT TO SAVE THEM?", Lamplight.INK, 1500)
			if over:
				_enter("end_yes")
				Lamplight.say(get_parent(), hero.global_position + Vector2(0, -58), "YES.", Lamplight.HIS, 700)
		"end_yes":                                     # his hand touches the page
			_he(hero, "death" if ms < 420 else "cast", 2 if ms < 420 else mini(4, 1 + (ms - 420) / 90))
			if not struck and ms >= 760:
				struck = true
				square.greys = Game.now()
				lamp.low = false
				lamp.grey = true
				shines = 0.0
				Game.shake(3, 700)
				for i in 11:                           # and there they stand, all of them, with their backs to him
					Lamplight.Townsman.comes(self, Vector2(Stage.MIDDLE + (i - 5) * 34, 84 + (i - 5) * (i - 5) * 1.6), i, 6, i * 24)
			if ms > 900:
				freed.material.set_shader_parameter("gone", clampf((ms - 900) / 600.0, 0.0, 1.0))
			if over:
				freed.visible = false
				_enter("end_stands")
		"end_stands":
			_he(hero, "idle", 0)
			if over:
				_enter("end_swings")
		"end_swings":                                  # one swing
			_he(hero, "attack", mini(7, ms / 80))
			if not struck and ms >= 200:
				struck = true
				Game.shake(7, 420)
				Lamplight.Swing.goes(get_parent(), Vector2(120, KNEES.y - 4))
			if struck:
				for m: Lamplight.Townsman in get_tree().get_nodes_in_group("folk"):
					if Stage.LEFT + (ms - 200) / 330.0 * Stage.BROAD > m.position.x:
						m.goes()
			if over:
				square.dawns = Game.now()
				_enter("end_dawns")
		"end_dawns":
			_he(hero, "idle", 0, 2)
			if over:
				_enter("end_page")
				Lamplight.Leaf.falls(get_parent(), KNEES + Vector2(-22, 12))
		"end_page":
			_he(hero, "idle", ms / 140 % 10, 2)
			if not struck and ms >= 500:
				struck = true
				Lamplight.say(get_parent(), hero.global_position + Vector2(0, -62), "FORGIVE ME.", Lamplight.HIS, 700)
			if over:
				_enter("end_words")
				Lamplight.say(get_parent(), hero.global_position + Vector2(0, -62), "I HAD NO OTHER WAY.", Lamplight.HIS, 900)
		"end_words":
			_he(hero, "idle", ms / 140 % 10, 2)
			if over:
				dead = true
				hero.set_physics_process(true)
				died.emit()
				set_physics_process(false)
