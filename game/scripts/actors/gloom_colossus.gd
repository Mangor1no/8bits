class_name GloomColossus
extends Boss
## The Gloom Colossus (docs/script/arc-8-unite-the-lights.md, chapter 23; docs/characters/villains-and-bosses.md, 2). Noon, and the sun has gone out. "Just stand next to each other," Lio has asked six armies, "for one
## night." These stand on each other: a thousand small ones in hoods, so afraid of the dark that they have made a giant of themselves, with the black sun for a head. It never makes a sound. What the fight is made of is in
## crowd.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-colossus.js):
## The one rule: all of it stands on those at its feet. There are five round each; every so many blows one of them is a light. When a foot has nobody left it totters, and goes over away from Lio, and there they all sit
## in the wheat and hold their heads; whoever is struck now never comes back, and the wheat under each light is gold. Whoever stands in that for a while isn't afraid any more, and goes by itself, those at its feet, too:
## so it matters where it falls, and it keeps its feet out of the light as long as there is a dark place left.
## And whatever comes off it can be struck. In Its Stride: it never walks, it only strides, each step is a blow, and with each some of them lose their hold and come down round it. Its Hand: between its fingers one is safe;
## and after the one come both. A Handful: it sows them, fifteen at a throw, there and back. Like a Tower: its shadow shows where, and it falls into it; whoever rolls on rolls on to both sides; and that is the best chance
## there is. Room for One More: they close round Lio, and if he slips out they try once more; strike one, or be in it, and from in there it comes down, too. Not a Sound: it claps, and once more across.
## No blow ends this fight. When there are too few of them it stands up once more, looks at the sky, and they let go of each other, from the top down.

## The states of what it does: ms in the first half and in the second, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [3300, 3300, "idle", []],
	"strides": [664, 664, "start", []],
	"hand_up": [640, 520, "reach_windup", [0, 1, 2, 3]],
	"hand_out": [249, 249, "reach", [0, 1, 1]],
	"hand_lies": [440, 360, "reach", []],
	"hand_back": [249, 249, "back", [0, 1, 2]],
	"both_up": [680, 540, "clap_windup", [0, 1, 2]],
	"both_out": [249, 249, "clap", [0, 2, 2]],
	"both_lie": [1100, 920, "clap", [3]],
	"sow_up": [480, 390, "sow_windup", [0, 1, 2]],
	"sows": [415, 415, "sow", [0, 1, 2, 3, 4]],
	"sows_back": [415, 415, "sow_back", [0, 1, 2, 3, 4]],
	"tower_up": [1350, 1140, "tower_windup", [0, 1, 2, 2, 3, 3, 4, 4]],
	"tower_falls": [249, 249, "tower", [0, 1, 2]],
	"tips": [249, 249, "tower", [2]],
	"totters": [950, 800, "totter", []],
	"topples": [415, 415, "topple", [0, 1, 2, 3, 4]],
	"apart": [5200, 4600, "idle", []],
	"builds": [840, 840, "build", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]],
	"clap_up": [680, 590, "clap_windup", [0, 1, 2]],
	"claps": [460, 425, "clap", [0, 1]],
	"clapped": [950, 830, "clap", [2, 3, 3, 3, 3, 3]],
	"rounds": [1750, 1620, "idle", []],
	"holds": [2900, 2900, "full", []],
	"spits": [415, 415, "sow", [0, 1, 2, 3, 4]],
	"ends": [9000, 9000, "death", []],
}
const STEP_MS := 83                                    # a drawing,
const BEAT := [80, 76]                                 # and one of its strides
const HARM := {"step": 0.95, "hand": 1.1, "sow": 0.55, "tower": 1.5, "round": 1.1, "clap": 1.25, "up": 0.95}
const KNOCKS := {"step": 20, "hand": 14, "sow": 8, "tower": 30, "round": 10, "clap": 12, "up": 23}
const TURNS := [["stride", "sow", "hand", "stride", "tower", "sow", "hand"], ["round", "sow", "stride", "clap", "tower", "hand", "sow"]]       # in turn: in the first half, and in the second
const OPEN := {"totters": 1.25, "apart": 1.2, "hand_lies": 1.0, "holds": 1.0}       # so much a blow does then
const HP := 7000
const LEAST := 1                                       # no blow takes the last of them
const BASE := 5                                        # so many hold each foot,
const HOLD := 0.016                                    # and for so much of its HP one of them lets go
const ONE := 0.0014                                    # so much one is worth who is struck on its own
const PLACES := [[8, 6], [16, -6], [24, 6], [32, -6], [40, 6], [48, -6], [56, 6], [64, -6], [70, 5], [78, -8], [82, 3], [88, 9], [93, -4], [98, -12], [102, 5], [108, 12], [112, -8],
	[56, 19], [68, -19], [80, 20], [92, -20], [104, 19], [120, 2], [128, -3],
	[12, 14], [28, -15], [44, 14], [60, -14], [74, 15], [86, -15], [100, 14], [114, -16], [36, 0], [124, 9]]                              # who stands how high in it, and how far to the side: they fall where they stood
const TALL := 210.0                                    # px, over the ground: so far it falls,
const FALLS := 34.0                                    # and half as broad,
const HEAD := 74.0                                     # and so far round it the wheat lies down where the black sun comes down, and where it stands up again;
const FOOT := 46.0                                     # so far round its foot,
const PLOP := 24.0                                     # and round one of them who comes down
const STRIDES := [3, 5]
const SHAKES := [3, 5]                                 # so many lose their hold with each of them,
const ROLL_ON := [8, 12]                               # and so many roll on when all of it has come down
const RESTS := [355, 220]                              # ms
const AGAIN := 7000                                    # and so long after it has come apart it doesn't let itself fall
const LANDS := {"start": 5, "cross": 6}                # the drawing in which the foot comes down
const DEEP := 0.35                                     # so much of a way up or down the picture is seen as it is drawn: a stride that gets further than that slides
const AFAR := 170.0                                    # px, over the ground: who is further away than this has it come first
const SOWS := 15                                       # a handful,
const THROWS := [2, 3]                                 # so many of them, one after another
const BOTH := [1, 2]                                   # so often both its hands come after the one,
const CLAPS := 2                                       # and so often it claps
const ROUND := [96.0, 22.0]                            # px: their round, as it begins and when it is closed
const LATE := 410                                      # ms: so long they need to be round him
const MANY := 18                                       # in it,
const NEEDS := 11                                      # and with fewer than so many there is no round
const AFTER := 62.0                                    # px a second: so fast it goes after him
const OUT := 4                                         # blows from in there
const PALMS := 126.0                                   # px, over the ground: so far from him its palms lie before it claps,
const APART := 120.0                                   # px, over the ground: one palm from the other when both come down
const SHUT := 31.0                                     # and when it has;
const BROAD := 62.0                                    # half as broad as a hand is long,
const AHEAD := 33.0                                    # its middle is so far ahead of its palm,
const ENDS := 193.0                                    # and so far to each side goes what it strikes
const ROOM := Rect2(-38, 150, 316, 90)                 # where it stands: one has to see its head, and there is room for him before it
const LANDS_IN := Rect2(-62, 72, 364, 218)             # where the black sun comes down,
const LIES_IN := Rect2(-40, 92, 320, 178)              # and where it bounces to, if that is out of his reach
const ROLLS := 420                                     # ms
const CARRY := 74.0                                    # px a second: so fast they carry it
const BUILDS_IN := Rect2(-6, 152, 252, 72)             # to where there is room round them
const UNDER := Rect2(-66, 58, 372, 238)                # where its hands come down

var twin := Marker.new()                                # a second red area
var field := Crowd.Field.new()
var lights := Crowd.Lights.new()
var count := Crowd.Count.new()
var sun := Crowd.Sun.new()
var glow := Crowd.Glow.new()
var rig := {}
var many := 0                                          # so many small ones there have been
var worn := [0.0, 0.0]                                 # what each foot has taken since the last one let go of it
var bare := -1                                         # nobody holds this one any more
var met := Vector2.ZERO                                # where the last blow met it
var turn_i := 0
var strides_i := 0
var steps := 0
var by := 0                                            # the foot that comes
var lands := [Vector2.INF, Vector2.INF]                # where its feet are, or will be
var from := Vector2.ZERO
var way := Vector2.RIGHT                               # over the ground: where it falls
var lies := Vector2.ZERO
var harms_him := false                                 # it falls on somebody
var place := Vector2.ZERO                              # where it will stand again
var prints: Array = []
var evening: Crowd.Evening
var hands: Array = []
var slams := 0                                         # so many more of both hands,
var throws := 0                                        # handfuls,
var claps := 0                                         # claps,
var again := 0                                         # and rounds
var seeds: Array[Vector2] = []                         # where those of this handful come down
var struck_hand := 0
var sown := 0
var middle := Vector2.ZERO                             # of the round
var inside: Hero
var taken := Vector2.ZERO                              # from there
var blows := 0
var last := false                                      # there are too few of them: one more time
var ending := false
var freed_i := 0
var told := {}
var hands_i := 0
var fell_at := -100000
var tally := [0, 0, Vector2.ZERO]                      # what one blow of his has done to many of them: how much, to how many, where


func _ready() -> void:
	super()
	high = 26.0
	farewell = "A thousand lights"
	rest_ms = RESTS[0]
	for p in Crowd.PICTURES:
		pages.append(Game.tex(Crowd.SHEET % p))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	for a: String in info["rig"]:
		var row: Array[float] = []
		for n in String(info["rig"][a]).split(" "):
			row.append(float(n))
		rig[a] = row
	max_hp = HP
	hp = max_hp
	shadow.texture = blob(61, 21)
	sprite.material.set_shader_parameter("lit_wide", 17.0)
	twin.radius = 0.0                                  # (nothing is red yet)
	twin.landed_at = 0
	twin.z_index = -1
	get_parent().add_child.call_deferred(twin)
	lights.field = field
	count.it = self
	sun.it = self
	sun.visible = false
	glow.visible = false
	for n: Node in [field, lights, count, sun, glow]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	for at: Vector2 in Crowd.SHEAVES:
		var s := Crowd.picture("sheaf", Vector2i(44, 48), Vector2i(22, 43))
		s.position = at
		get_parent().add_child.call_deferred(s)
		field.sheaves.append(s)
		level.block([at.x - 12, at.y - 7, 24, 7])
	position = Vector2(120, 158)
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	remove_from_group("foe")


func _room() -> Rect2:
	return ROOM


func here() -> bool:
	return not dead and not ending and state_at >= 0 and not state in ["waits", "tips"]


func half() -> int:
	return int(hp * 2 <= max_hp)


func _long(name: String) -> int:
	return int(OWN[name][half()])


# ---- where its feet, its hands and the black sun are

func _part(which: int, act := "", f := -1) -> Vector3:
	## In its own frame (forward, to its right, up): 0 its right foot, 1 its left one, 2 its right wrist, 3 its left one, 4 the black sun.
	var row: Array = rig[act if act != "" else String(up[0]) if up else "idle"]
	var i := clampi(f if f >= 0 else int(up[2]) if up else 0, 0, row.size() / 15 - 1) * 15 + which * 3
	return Vector3(row[i], row[i + 1], row[i + 2])


static func seen(p: Vector3, d: int) -> Vector2:
	## And in the picture, from where it stands, as it faces that way (art/src/handdrawn/colossus/skeleton.py).
	var a := -d * PI / 4.0
	return Vector2(p.x * cos(a) + p.y * sin(a), -(p.z + DEEP * (p.x * sin(a) - p.y * cos(a))))


static func _down(p: Vector3) -> Vector3:
	return Vector3(p.x, p.y, 0.0)


func foot(side: int) -> Vector2:
	return lands[side] if state == "strides" else global_position + seen(_down(_part(side)), dir)


func wrist(which: int) -> Vector2:
	return global_position + seen(_part(2 + which), dir)


func head() -> Vector2:
	return global_position + seen(_part(4), dir)


func heart() -> Vector2:
	return global_position + seen(Vector3(12, 0, 92), dir)


static func ahead(d: int) -> Vector2:
	## A stride that way.
	return Vector2.from_angle(d * PI / 4.0) * Vector2(1, DEEP)


# ---- blows

func nearest(at: Vector2) -> Vector2:
	if state == "apart" or state == "tips":
		return global_position
	return foot(near_foot(at))


func near_foot(at: Vector2) -> int:
	return 0 if at.distance_squared_to(foot(0)) < at.distance_squared_to(foot(1)) else 1


func told_at() -> Vector2:
	return met + Vector2(0, -8)


func hurts(hero: Hero, move: String, at: Vector2) -> bool:
	if ending or dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = KNOCKS[move]
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func holding(side: int) -> Array:
	return get_tree().get_nodes_in_group("small").filter(func(s: Crowd.Small) -> bool: return s.does == Crowd.Small.HOLDS and s.side == side and not s.dead)


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here() or state == "holds":
		return
	var side := near_foot(at)
	met = global_position if state == "apart" else foot(side)
	_flashes(foot(side) + Vector2(0, -12))
	for s: Crowd.Small in holding(side):
		s.flash_until = Game.now() + 66
	if last:                                           # there is nobody more to lose: it only wants to stand
		flash_until = Game.now() + 66
		sun.struck_at = Game.now()
		return
	var was_ := hp
	var room := hp - LEAST
	var t2 := tier.duplicate()
	t2["shake_px"] = minf(3.0, float(t2.get("shake_px", 0)))
	super(clampi(roundi(dmg * float(OPEN.get(state, 1.0))), 0 if room <= 0 else 1, maxi(0, room)), at, t2, stun_ms)
	if state == "apart":
		sun.struck_at = Game.now()
	_loosens(float(was_ - hp) / max_hp, side)
	_least()


func _flashes(at: Vector2) -> void:
	sprite.material.set_shader_parameter("lit_at", (at - global_position).round())


func _loosens(much: float, side: int) -> void:
	## For so many blows one of those at its foot lets go, and is a light.
	worn[side] += much
	while worn[side] >= HOLD:
		worn[side] -= HOLD
		var those := holding(side) if state != "apart" else []
		if those.is_empty():
			lights.goes(global_position + (Vector2(randf_range(-9, 9), -8) if state == "apart" else Vector2(randf_range(-10, 10), -30.0 - randf() * 70.0)), 19.0)
			continue
		var hero := Lesson.hero_of(self)
		if hero:
			those.sort_custom(func(a: Crowd.Small, b: Crowd.Small) -> bool: return a.position.distance_to(hero.global_position) < b.position.distance_to(hero.global_position))
		those[0].lights(19.0)
		if those.size() == 1:
			bare = side


func let_go(s: Crowd.Small, struck_ := true) -> void:
	## One that was on its own is a light, and it is one fewer for good.
	if ending or dead:
		return
	freed_i += 1
	s.lights(12.0)
	_loses(ONE, s.position + Vector2(0, -8), struck_)
	if s.of_ring and state == "rounds":
		_closes_up()
	if s.held and holding(s.side).is_empty() and bare < 0:
		bare = s.side


func _loses(part: float, at: Vector2, shown := true) -> void:
	var much := mini(roundi(max_hp * part), hp - LEAST)
	if much > 0:
		hp -= much
		hp_changed.emit()
		if shown:
			tally[0] += much
			tally[1] += 1
			tally[2] += at
	_least()


func _tells() -> void:
	## One number for all that a blow has let go.
	if tally[1] > 0:
		FX.number(get_parent(), (tally[2] / float(tally[1])).round(), tally[0], true)
		tally = [0, 0, Vector2.ZERO]


func _least() -> void:
	if hp <= LEAST and not last and not ending:
		last = true


func hand_struck(h: Crowd.Hand, dmg: int, at: Vector2, tier: Dictionary) -> void:
	if not here():
		return
	var was_ := hp
	var t2 := tier.duplicate()
	t2["knockback_px"] = 0
	hp = maxi(LEAST, hp - dmg)
	hp_changed.emit()
	stop_until = maxi(stop_until, Game.now() + int(t2.get("hitstop_ms", 0)))
	Game.shake(minf(3.0, float(t2.get("shake_px", 0))), int(t2.get("shake_ms", 0)))
	FX.number(get_parent(), h.position + Vector2(0, -16), was_ - hp, false)
	worn[0] += float(was_ - hp) / max_hp
	struck_hand += 1
	if worn[0] >= HOLD:
		worn[0] -= HOLD
		lights.goes(h.nearest(at) + Vector2(0, -8), 19.0)
	_least()
	if struck_hand >= 4 and state in ["hand_lies", "both_lie", "clapped"]:        # they lose their hold
		h.falls_apart()


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])


func _rest(ms: int) -> void:
	marker.visible = false
	twin.visible = false
	sprite.visible = true
	shadow.visible = true
	sun.visible = false
	state = "rest"
	state_at = Game.now() + ms
	lands = [Vector2.INF, Vector2.INF]
	play("idle")


func _off() -> void:
	## What it was about to do is off.
	marker.visible = false
	twin.visible = false
	for g in ["print", "hand", "arm"]:
		for n in get_tree().get_nodes_in_group(g):
			if not n.is_queued_for_deletion():
				n.calls_off()
	hands.clear()
	prints.clear()


func _next(hero: Hero) -> void:
	rest_ms = RESTS[half()]
	if half() == 1 and not told.has("half"):           # in the second half the first thing is to make room for him
		told["half"] = true
		turn_i = 0
	if last:
		_ends()
		return
	var turns: Array = TURNS[half()]
	attack = turns[turn_i % turns.size()]
	if attack == "tower" and Game.now() - fell_at < AGAIN:        # (it has only just lain there)
		turn_i += 1
		attack = turns[turn_i % turns.size()]
	if attack != "stride" and attack != "sow" and Lesson.far(hero.global_position, global_position) > AFAR:
		attack = "stride"                              # it comes nearer first
	else:
		turn_i += 1
	_begins(hero)


func _begins(hero: Hero) -> void:
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	_face(to)
	match attack:
		"stride":
			steps = STRIDES[half()] if strides_i % 2 == 1 else 2
			strides_i += 1
			if not _stride(hero, "start"):             # it stands at the edge, and reaches out instead
				attack = "hand"
				_begins(hero)
				return
		"hand":
			slams = BOTH[half()]
			var at := _under(hero, 0.16)
			hands_i = Actor.dir8((at - global_position) / Vector2(1, Lesson.FLAT))
			aim = hands_i
			prints = [Crowd.Print.of(get_parent(), at - Lesson.toward(hands_i * PI / 4.0) * 14.0, hands_i, 0)]
			_enter("hand_up")
		"sow":
			throws = THROWS[half()]
			seeds.clear()
			_enter("sow_up")
		"tower":
			way = Vector2.from_angle(dir * PI / 4.0)
			evening = Crowd.Evening.of(get_parent(), global_position)
			evening.way = way
			_enter("tower_up")
		"clap":
			claps = CLAPS
			_claps_at(hero)
		"round":
			middle = hero.global_position
			again = 1
			_enter("rounds")
			for i in MANY:
				var s := Crowd.Small.one(self, foot(i % 2) + Vector2(randf_range(-8, 8), randf_range(0, 6)), Crowd.Small.ROUND)
				s.angle = TAU * i / MANY
				s.of_ring = true
	if not told.has(attack) and attack != "stride":
		told[attack] = true


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
		_gathers()
		Crowd.Tuft.before(hero, field)
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	velocity = Vector2.ZERO
	if bare >= 0 and state in ["hand_up", "hand_lies", "hand_back", "both_up", "both_lie", "sow_up", "sows", "sows_back", "tower_up", "clap_up", "clapped"]:
		_totters()
		return
	match state:
		"waits":
			_waits(ms, over)
		"strides":
			_strides(hero, ms)
		"hand_up", "both_up":
			for p in prints:
				if is_instance_valid(p):
					p.progress = k
			if over:
				_enter("hand_out" if state == "hand_up" else "both_out")
		"hand_out", "both_out":
			if not struck and ms >= STEP_MS:
				struck = true
				hands.clear()
				for p: Crowd.Print in prints:
					_flings(p.which, p.position, p.way, 166)
			if over:
				_hands_land(hero)
				_enter("hand_lies" if state == "hand_out" else "both_lie")
		"hand_lies", "both_lie":
			if slams > 0:
				if ms >= _long("hand_lies"):
					_both_up(hero)
			elif over or hands.all(func(h) -> bool: return not is_instance_valid(h) or h.dead):
				_hands_fall_apart()
				_enter("hand_back")
		"hand_back":
			if over:
				_rest(rest_ms)
		"sow_up":
			_face(to)
			if over:
				sown = 0
				_enter("sows")
		"sows", "sows_back":
			while sown < SOWS and ms >= STEP_MS * (1.0 + 2.6 * sown / SOWS):
				_sows(hero, sown)
				sown += 1
			if over:                                   # there and back, and there again
				seeds.clear()
				throws -= 1
				sown = 0
				if throws > 0:
					_enter("sows_back" if state == "sows" else "sows")
				else:
					_rest(rest_ms)
		"tower_up":
			_aims(to, k)
			if over:
				_enter("tower_falls")
		"tower_falls":
			if over:
				_comes_down(true)
		"tips":
			_tips(hero, ms)
		"totters":
			_face(-way)
			if over:
				_enter("topples")
		"topples":
			if over:
				_comes_down(false)
		"apart":
			_apart(ms)
		"builds":
			marker.progress = k
			if over:
				_stands_up(hero)
				_gathers()
				if last:
					_ends()
				else:
					_rest(rest_ms / 2)
		"clap_up":
			marker.progress = k
			if over:
				_enter("claps")
				_flings(0, hands_at(0), hands_i, 166)
				_flings(1, hands_at(1), hands_i, 166)
		"claps":
			for h: Crowd.Hand in hands:
				if h.does == Crowd.Hand.COMES and ms >= 166:
					h.lies()
					_thuds(h.position, 3)
					if Crowd.Hand.holds(hero.global_position, h.position, h.way, h.which):
						hurts(hero, "clap", h.position)
			if over:
				_enter("clapped")
				for h: Crowd.Hand in hands:
					h.slides(hands_at(h.which, SHUT), 166)
		"clapped":
			if not struck and ms >= 166:
				struck = true
				_claps_shut(hero)
			if claps > 0:
				if ms >= 560:
					_hands_fall_apart()
					_claps_at(hero, true)
			elif over or struck and hands.all(func(h) -> bool: return not is_instance_valid(h) or h.dead):
				_hands_fall_apart()
				_enter("hand_back")
		"rounds":
			_rounds(hero, ms, k, over)
		"holds":
			_holds(ms, over)
		"spits":
			if not struck and ms >= STEP_MS:
				struck = true
				_lets_out(true)
			if over:
				_rest(rest_ms)
		"ends":
			_ends_so(ms)


func _waits(ms: int, over: bool) -> void:
	if ms >= 500 and not told.has("bubble"):
		told["bubble"] = true
		Crowd.Bubble.over(get_parent(), head() + Vector2(14, -6), 1000)
	if ms >= 1500 and not told.has("talk"):            # (Coralie, from the gate)
		told["talk"] = true
		Birthday.say(get_parent(), Vector2(120, 288), "IT DOESN'T EVEN TALK.", 500, true)
	if over:
		add_to_group("foe")
		Birthday.say(get_parent(), Vector2(120, 288), "THAT'S WORSE.", 700, true)
		_rest(200)


func _gathers() -> void:
	## Five go to each of its feet.
	bare = -1
	worn = [0.0, 0.0]
	for side in 2:
		var there := holding(side).map(func(s: Crowd.Small) -> int: return s.slot)
		for i in BASE:
			if not i in there:
				var s := Crowd.Small.one(self, global_position + Vector2(randf_range(-14, 14), randf_range(-3, 5)), Crowd.Small.HOLDS)
				s.side = side
				s.slot = i
				s.held = true
				s.act = "run"


func home(_at: Vector2) -> Vector2:
	## Where they belong.
	return global_position + (Vector2(0, 2) if state in ["apart", "tips"] or not sprite.visible else Vector2.ZERO)


func takes_in(_s: Crowd.Small) -> void:
	pass


# ---- In Its Stride

func _stride(hero: Hero, act: String) -> bool:
	## The foot that is behind comes, and comes down as near to him as a step brings it that way, or half a turn to either side of it. -> false: there is no room for that
	var foot_ := 1 if act == "cross_l" else 0
	var kind := "start" if act == "start" else "cross"
	var go: Array = info["go"][kind]
	var at: int = LANDS[kind]
	var stands := foot(1 - foot_)
	var goal := hero.global_position + hero.velocity.limit_length(76) * 0.22
	var best := dir
	var least := INF
	var begins := Vector2.ZERO
	var land := Vector2.ZERO
	for turn: int in [0, 1, -1]:
		var d := posmod(dir + turn, 8)
		var a := stands - seen(_down(_part(1 - foot_, act, 0)), d)
		var b := a + ahead(d) * (float(go[-1]) + 10.0)
		var l := a + ahead(d) * float(go[at]) + seen(_down(_part(foot_, act, at)), d)
		if b.distance_to(b.clamp(ROOM.position, ROOM.end)) > 6.0:
			continue
		var good := Lesson.far(l, goal) + absi(turn) * 5.0 + (16.0 if field.lit(l) else 0.0)
		if b.y > hero.global_position.y - 8.0 and absf(b.x - hero.global_position.x) < 34.0:
			good += 26.0                               # (it would stand before him, and one wouldn't see him)
		if good < least:
			least = good
			best = d
			begins = a
			land = l
	if least == INF or Lesson.far(land, goal) > maxf(34.0, Lesson.far(stands, goal)):        # (or it would only go past him)
		return false
	by = foot_
	_enter("strides")
	anim = ""
	play(act)
	dir = best
	aim = best
	from = begins
	lands[1 - by] = stands
	lands[by] = land
	marker.mark(land, FOOT)
	return true


func _strides(hero: Hero, ms: int) -> void:
	var kind := "start" if anim == "start" else "stop" if anim == "stop" else "cross"
	var go: Array = info["go"][kind]
	var n := go.size()
	var beat: int = BEAT[half()]
	var i := mini(n - 1, ms / beat)
	global_position = (from + ahead(dir) * float(go[i])).round()
	if kind != "stop":
		marker.progress = clampf(ms / float(beat * int(LANDS[kind])), 0.0, 1.0)
		if not struck and i >= int(LANDS[kind]):
			struck = true
			_treads(hero)
	if ms < n * beat:
		return
	if kind == "stop":
		_rest(rest_ms)
		return
	steps -= 1
	if steps > 0 and _stride(hero, "cross_l" if anim != "cross_l" else "cross_r"):
		return
	from = global_position                             # and the other one comes after
	_enter("strides")
	anim = ""
	play("stop")
	lands[0] = from + ahead(dir) * float(info["go"]["stop"][-1]) + seen(_down(_part(0, "stop", 3)), dir)


func _treads(hero: Hero) -> void:
	marker.land()
	var at: Vector2 = lands[by]
	if marker.holds(hero.global_position):
		hurts(hero, "step", at)
	_thuds(at, 4)
	Crowd.Trodden.by(get_parent(), field, at)
	var him := _heels(hero)
	var near_ := Lesson.far(at, him)
	var n: int = SHAKES[half()]
	var a := randf() * TAU
	for i in n:                                        # and some of them lose their hold, one of them over his head
		var to := at + Lesson.toward(a + TAU * i / n) * randf_range(66.0, 112.0)
		if i == 0 and near_ >= 50.0 and near_ <= 150.0:
			to = him
		Crowd.Small.falls(self, at + Vector2(randf_range(-6, 6), 0), randf_range(44.0, 84.0), to, 540 + 50 * i, 14.0).red().dazed = 1300


func _heels(hero: Hero) -> Vector2:
	## Where he is in a moment: whoever goes on is out of it.
	return hero.global_position + hero.velocity.limit_length(76) * 0.11


func _thuds(at: Vector2, much: int, big := false) -> void:
	## The wheat lies down all round: 46 px far, or 74.
	Crowd.Once.plays(get_parent(), "thud", Vector2i(176, 124), Vector2i(88, 70), at, 70, int(big)).z_index = -1
	if much > 0:
		Game.shake(much, 180)


# ---- Its Hand, and Not a Sound

func _under(hero: Hero, soon: float) -> Vector2:
	return (hero.global_position + hero.velocity.limit_length(76) * soon).clamp(UNDER.position, UNDER.end)


func _aside(which: int) -> Vector2:
	## To that hand's own side, over the ground.
	return Lesson.toward(hands_i * PI / 4.0 + (PI / 2.0 if which == 0 else -PI / 2.0))


func _flings(which: int, to: Vector2, way_: int, long: int) -> void:
	var p := _part(2 + which, "reach" if state == "hand_out" else "clap", 1)
	var h := Crowd.Hand.comes(self, global_position + seen(_down(p), dir), p.z, to, way_, which)
	h.long = long
	hands.append(h)
	Crowd.Arm.of(self, h)
	struck_hand = 0


func _hands_land(hero: Hero) -> void:
	for h: Crowd.Hand in hands:
		h.lies()
		if Crowd.Hand.holds(hero.global_position, h.position, h.way, h.which):
			hurts(hero, "hand", h.position)
		_thuds(h.position, 5)
	for p in prints:
		if is_instance_valid(p):
			p.land()
	prints.clear()


func _both_up(hero: Hero) -> void:
	## And now both of them: one comes down on him, the other beside it, where he is going.
	var at := _under(hero, 0.17)
	_hands_fall_apart()
	slams -= 1
	hands_i = Actor.dir8((at - global_position) / Vector2(1, Lesson.FLAT))
	aim = hands_i
	prints.clear()
	var on := randi() % 2 if hero.velocity.length() < 5.0 else int(_aside(0).dot(hero.velocity) > 0.0)
	var palm := at - Lesson.toward(hands_i * PI / 4.0) * 14.0
	if not Stage.WIDE.grow(-14).has_point(palm + _aside(1 - on) * APART):        # (but not beyond the field)
		on = 1 - on
	for which in 2:
		prints.append(Crowd.Print.of(get_parent(), palm if which == on else palm + _aside(which) * APART, hands_i, which))
	_enter("both_up")


func _hands_fall_apart() -> void:
	for h in hands:
		if is_instance_valid(h):
			h.falls_apart()
	hands.clear()


func hands_at(which: int, off := PALMS) -> Vector2:
	## Where that palm lies before it claps: to its own side of him.
	return middle + _aside(which) * off - Lesson.toward(hands_i * PI / 4.0) * AHEAD


func _claps_at(hero: Hero, turned_ := false) -> void:
	## A strip as broad as its hands are long, from one side of him to the other. The second one goes across the first.
	var was_ := hands_i
	claps -= 1
	middle = (hero.global_position + hero.velocity.limit_length(76) * 0.12).clamp(Vector2(-50, 84), Vector2(290, 284)).round()
	hands_i = Actor.dir8((middle - global_position) / Vector2(1, Lesson.FLAT))
	aim = hands_i
	if turned_ and posmod(hands_i - was_, 4) != 2:
		hands_i = posmod(was_ + 2, 8)
	marker.mark(middle + _aside(1) * ENDS, BROAD, (_aside(0) - _aside(1)) * ENDS)
	_enter("clap_up")


func _claps_shut(hero: Hero) -> void:
	marker.land()
	if marker.holds(hero.global_position):
		hurts(hero, "clap", middle)
	for h in hands:
		if is_instance_valid(h) and not h.dead:
			h.lies()
	for q: float in [-130.0, 130.0, -68.0, 68.0]:
		_thuds(middle + _aside(0) * q, 0)
	_thuds(middle, 6, true)
	Crowd.Trodden.by(get_parent(), field, middle)
	Crowd.Bubble.over(get_parent(), middle + Vector2(0, -14), 500)      # (it doesn't make a sound)


# ---- A Handful

func _sows(hero: Hero, i: int) -> void:
	## Over the whole field, as its arm swings, and one of them where he will be. None of them on top of another, so there is room between them.
	var p := _part(2, state.replace("sows", "sow"), 1 + mini(2, i * 3 / SOWS))
	var him := hero.global_position + hero.velocity.limit_length(76) * 0.47
	var u := float(i) / (SOWS - 1)
	var turn := lerpf(-1.0, 1.0, u if state == "sows" else 1.0 - u)
	var to := him
	if i != SOWS / 2:
		var mid := ((him - global_position) / Vector2(1, Lesson.FLAT)).angle()
		var room := -1.0
		for n in 60:                                   # (and where it stands at the edge, and there is no field that way, all round him)
			var at := global_position + Lesson.toward(mid + turn * 1.36 + randf_range(-0.16, 0.16)) * (40.0 + 170.0 * sqrt(randf()))
			if n >= 16:
				at = him + Lesson.toward(randf() * TAU) * (42.0 + 150.0 * sqrt(randf()))
			if not Crowd.LAND.has_point(at):
				continue
			var has := minf(99.0, Lesson.far(him, at))
			for o in seeds:
				has = minf(has, Lesson.far(o, at))
			if has > room:
				room = has
				to = at
			if room >= 42.0:
				break
	seeds.append(to)
	Crowd.Small.falls(self, global_position + seen(_down(p), dir), p.z, to, (620 if half() == 0 else 540) + 22 * i, 24.0).red().dazed = 1200


# ---- Like a Tower

func _aims(to: Vector2, k: float) -> void:
	if k < 0.5:                                        # its shadow goes round to him
		way = Vector2.from_angle(rotate_toward(way.angle(), to.angle(), 3.4 * get_physics_process_delta_time()))
		aim = Actor.dir8(way)
	elif not marker.visible:                           # all of it, as long as it is, and where its head comes down more than that
		marker.mark(global_position, FALLS, way * Vector2(1, Lesson.FLAT) * _fits(global_position, way))
		marker.head = HEAD
	if is_instance_valid(evening):
		evening.way = way
	marker.progress = clampf((k - 0.5) / 0.5, 0.0, 1.0)


func _fits(at: Vector2, w: Vector2) -> float:
	## So far its head gets that way: it comes down where one can see it.
	var n := TALL
	while n > 40.0 and not LANDS_IN.has_point(at + w * Vector2(1, Lesson.FLAT) * n):
		n -= 3.0
	return n


func _comes_down(on_him: bool) -> void:
	## It comes apart as it falls, and each of them falls where it stood.
	harms_him = on_him
	if not on_him:
		way = -Vector2.from_angle(dir * PI / 4.0)
	from = global_position
	var far := _fits(from, way)
	lies = (from + way * Vector2(1, Lesson.FLAT) * far).round()
	_enter("tips")
	fell_at = Game.now()
	sprite.visible = false
	shadow.visible = false
	sun.visible = true
	var aside := way.orthogonal()
	for q: Array in PLACES:
		var h := float(q[0]) * far / 140.0
		var off := aside * float(q[1])
		var s := Crowd.Small.falls(self, from + off * 0.6 * Vector2(1, Lesson.FLAT), 0.0, from + (way * h + off * randf_range(0.9, 2.1)) * Vector2(1, Lesson.FLAT), _long("tips") + randi() % 60)
		s.tips = float(q[0])
		s.dazed = 1000 + randi() % 900
	for s: Crowd.Small in get_tree().get_nodes_in_group("small"):
		if s.does == Crowd.Small.HOLDS:                # and those at its feet have nothing to hold any more
			s.dazed = 900 + randi() % 700
			s._does(Crowd.Small.DAZED, "daze")
	_tips(null, 0)


func _tips(hero: Hero, ms: int) -> void:
	var k := clampf(float(ms) / _long("tips"), 0.0, 1.0)
	var a := lerpf(0.44, PI / 2.0, k * k)
	sun.position = from.lerp(lies, sin(a)).round()
	sun.up = 146.0 * cos(a)
	if k < 1.0 or hero == null:
		return
	sun.up = 0.0
	Game.shake(8, 460)
	var far := maxf(1.0, Lesson.far(from, lies))
	var n := maxi(1, roundi((far - 60.0) / 44.0))
	for i in n:
		var at := from.lerp(lies, (i + 0.4) / n * (1.0 - 40.0 / far))
		_thuds(at, 0)
		Crowd.Trodden.by(get_parent(), field, at)
	_thuds(lies, 0, true)
	Crowd.Trodden.by(get_parent(), field, lies)
	if harms_him:
		marker.land()
		if marker.holds(hero.global_position):
			hurts(hero, "tower", from)
	_rolls_on(hero)
	if is_instance_valid(evening):
		evening.calls_off()
	from = lies
	lies = lies.clamp(LIES_IN.position, LIES_IN.end)
	global_position = lies
	place = lies.clamp(BUILDS_IN.position, BUILDS_IN.end)
	bare = -1
	_enter("apart")


func _rolls_on(hero: Hero) -> void:
	## And some of them don't stop there: they roll on, to both sides.
	var those := get_tree().get_nodes_in_group("small").filter(func(s: Crowd.Small) -> bool: return not s.dead and (s.does == Crowd.Small.FALLS or s.does == Crowd.Small.DAZED) and not is_instance_valid(s.ring))
	those.shuffle()
	var him := _heels(hero)
	var all: Array[Vector2] = []
	for i in mini(ROLL_ON[half()], those.size()):
		var s: Crowd.Small = those[i]
		if s.does == Crowd.Small.FALLS:
			s.position = s.to
		var on := (s.position - from).dot(way * Vector2(1, 1.0 / Lesson.FLAT))
		var to := him
		var room := -1.0
		if i > 0 or Lesson.far(s.position, him) > 130.0:
			for n in 24:                               # (no two of them to one place)
				var at := from + (way * (on + randf_range(-14.0 - n * 3, 14.0 + n * 3)) + way.orthogonal() * (1.0 if i % 2 else -1.0) * randf_range(FALLS + 32.0, FALLS + 110.0)) * Vector2(1, Lesson.FLAT)
				at = at.clamp(Crowd.LAND.position, Crowd.LAND.end)
				var has := 99.0
				for o in all:
					has = minf(has, Lesson.far(o, at))
				if has > room:
					room = has
					to = at
				if room >= 40.0:
					break
		all.append(to)
		s.rolls(to, 520 + 38 * i, 30.0, 900 + randi() % 600)


func _stands_up(hero: Hero) -> void:
	marker.land()
	if marker.holds(hero.global_position):
		hurts(hero, "up", global_position)
	_thuds(global_position, 6, true)
	Crowd.Trodden.by(get_parent(), field, global_position)


func _apart(ms: int) -> void:
	## The black sun lies in the wheat, and whoever gets up runs to it. They carry it to where they will stand.
	var by_ := Lesson.hero_of(self)
	if by_ and ms > 700:                               # (behind him, as we see it)
		place = Vector2(lies.x, minf(lies.y, by_.global_position.y - 14.0)).clamp(BUILDS_IN.position, BUILDS_IN.end)
	if ms > 850 and global_position.distance_to(place) > 1.0:
		global_position = global_position.move_toward(place, CARRY * get_physics_process_delta_time())
	var k := clampf(float(ms) / ROLLS, 0.0, 1.0) if from != lies else 1.0
	sun.position = global_position.round() if k >= 1.0 else from.lerp(lies, k).round()
	sun.up = 20.0 * 4.0 * k * (1.0 - k)
	var out := get_tree().get_nodes_in_group("small").filter(func(s: Crowd.Small) -> bool: return s.does == Crowd.Small.DAZED or s.does == Crowd.Small.HOME or s.does == Crowd.Small.FALLS)
	if ms >= _long("apart") or ms > 1500 and out.size() <= 2 and global_position.distance_to(place) <= 1.0:
		global_position = place.round()
		sun.visible = false
		sprite.visible = true
		shadow.visible = true
		var hero := Lesson.hero_of(self)
		if hero:
			aim = Actor.dir8(hero.global_position - global_position)
			dir = aim
		marker.mark(global_position, HEAD)
		_enter("builds")


# ---- it totters

func _totters() -> void:
	## Nobody holds this foot any more. It goes over, away from Lio, where there is room for it.
	_off()
	var hero := Lesson.hero_of(self)
	var best := 0
	var least := INF
	for d in 8:
		var w := Vector2.from_angle(d * PI / 4.0)
		var n := _fits(global_position, w)
		var bad := (TALL - n) * 0.8
		if hero:
			var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
			bad += 60.0 * (1.0 + w.dot(to.normalized()))
		if bad < least:
			least = bad
			best = d
	way = Vector2.from_angle(best * PI / 4.0)
	aim = posmod(best + 4, 8)
	bare = -1
	_enter("totters")


# ---- Room for One More

func closing() -> bool:
	return state == "rounds" and Game.now() - state_at > LATE


func shuts() -> float:
	return clampf(float(Game.now() - state_at - LATE) / (_long("rounds") - LATE), 0.0, 1.0)


func ring_at(angle: float) -> Vector2:
	var k := shuts()
	return middle + Lesson.toward(angle + k * 0.9) * lerpf(ROUND[0], ROUND[1], k)


func _rounds(hero: Hero, ms: int, k: float, over: bool) -> void:
	middle = middle.move_toward(hero.global_position, AFTER * get_physics_process_delta_time())
	marker.visible = closing()                         # where they will have him,
	if marker.visible:
		marker.mark(middle, ROUND[1] + 6.0)
		marker.progress = shuts()
	twin.visible = closing() and ms / 166 % 3 != 0     # and what closes round him
	if twin.visible:
		twin.mark(middle, lerpf(ROUND[0], ROUND[1], shuts()) + 6.0)
		twin.hole = twin.radius - 1.5
	_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
	if not over:
		return
	marker.visible = false
	twin.visible = false
	if Lesson.far(hero.global_position, middle) <= ROUND[1] + 6.0 and Game.now() >= hero.step_until and Game.now() >= hero.safe_until and not hero.dead:
		_takes(hero)
	elif again > 0:                                    # they try once more
		again -= 1
		for s: Crowd.Small in get_tree().get_nodes_in_group("small"):
			if s.of_ring and s.does == Crowd.Small.DAZED and not s.dead:
				s._does(Crowd.Small.ROUND, "run")
		_enter("rounds")
	else:
		_rest(rest_ms)


func _closes_up() -> void:
	## One of them is a light. The others close the gap, until there are too few of them for that.
	var left := get_tree().get_nodes_in_group("small").filter(func(s: Crowd.Small) -> bool: return s.does == Crowd.Small.ROUND and not s.dead)
	if left.size() < NEEDS:
		marker.visible = false
		twin.visible = false
		_rest(rest_ms + 300)
		return
	left.sort_custom(func(a: Crowd.Small, b: Crowd.Small) -> bool: return a.angle < b.angle)
	for i in left.size():
		left[i].angle = left[0].angle + TAU * i / left.size()


func _takes(hero: Hero) -> void:
	## There is always room for one more: he is in it.
	inside = hero
	taken = hero.global_position + Vector2(0, -14)
	blows = 0
	aim = 1 if global_position.x < 20.0 else 3 if global_position.x > 220.0 else 2        # (one sees where he comes out)
	Birthday.takes_hold(hero)
	hero.visible = false
	hero.touch_attack = false
	for s: Crowd.Small in get_tree().get_nodes_in_group("small"):
		if s.does == Crowd.Small.ROUND:
			s._does(Crowd.Small.HOME, "run")
	_enter("holds")
	glow.visible = true
	Game.shake(3, 200)


func _holds(ms: int, over: bool) -> void:
	inside.global_position = (global_position + Vector2(0, 3)).round()
	var k := minf(1.0, ms / 300.0)                     # (they hand him up)
	glow.position = (taken.lerp(heart(), k) + Vector2(0, -56.0 * k * (1.0 - k))).round()
	if ms > 300 and (Input.is_action_just_pressed("attack") or inside.touch_attack):
		inside.touch_attack = false
		blows += 1
		_flashes(heart())
		flash_until = Game.now() + 66
		Game.shake(3, 140)
		lights.goes(heart(), 19.0)
		_loses(HOLD, heart())
	if blows >= OUT:                                   # one of them in there has had enough of the dark
		_lets_out(false)
		var side := near_foot(global_position)
		bare = side
		_totters()
		state_at -= _long("totters") - 200
	elif over:
		_enter("spits")
		glow.visible = false


func _lets_out(thrown: bool) -> void:
	if inside == null:
		return
	var hero := inside
	inside = null
	glow.visible = false
	hero.visible = true
	hero.set_physics_process(true)
	var out := Lesson.toward(dir * PI / 4.0)
	hero.global_position = (global_position + out * 22.0).clamp(Vector2(-60, 66), Vector2(300, 292)).round()
	hero.safe_until = 0
	if thrown and not ending:
		var blow := HEAVY.duplicate()
		blow["toss_px"] = 46.0
		hero.take_hit(roundi(damage * float(HARM["round"])), global_position, blow, 0)
	else:
		hero.toss_from = Game.now()
		hero.toss_way = out * 24.0 / (Hero.TOSS_MS / 1000.0)
		hero.safe_until = Game.now() + Hero.TOSS_MS + 500


func _exit_tree() -> void:
	if inside and is_instance_valid(inside):
		inside.visible = true
		inside.set_physics_process(true)


# ---- how it is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state) or state == "strides":
		if state == "strides":
			return mini(int(info["anims"][anim][1]) - 1, (Game.now() - state_at) / int(BEAT[half()]))
		return super(loop)
	var ms := Game.now() - state_at
	match state:
		"hand_lies":
			return 2 + ms / 250 % 2
		"ends":
			return clampi(ms / 270, 0, 5) if ms < 1620 else clampi(6 + (ms - 1620) / 125, 6, 15)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["strides", "hand_out", "both_out", "tower_falls", "tips", "topples", "apart", "builds", "claps", "spits", "holds", "ends"] or ending


func _physics_process(dt: float) -> void:
	super(dt)
	_tells()
	if state == "rest" and bare >= 0 and here():
		_totters()
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and not ending and get_tree().get_nodes_in_group("print"):
		_off()


# ---- the end: they let go

func _ends() -> void:
	_off()
	_lets_out(false)
	ending = true
	remove_from_group("foe")
	hp = 0
	hp_changed.emit()
	var hero := Lesson.hero_of(self)
	aim = 2 if hero == null or absf(hero.global_position.x - global_position.x) < 40.0 else 1 if hero.global_position.x > global_position.x else 3
	dir = aim
	_enter("ends")


func _ends_so(ms: int) -> void:
	var i := _drawing(false)
	if i >= 3 and not told.has("light"):
		told["light"] = true
		Game.shake(2, 500)
	if i >= 5 and field.dawn < 0:
		field.dawns(global_position)
		for s: Crowd.Small in get_tree().get_nodes_in_group("small"):
			if s.does != Crowd.Small.LIGHT:
				s.lights(0.0)
	if i >= 6 and freed_i < 100000 and not told.has(i) and i < 16:
		told[i] = true
		var high_: float = [128, 112, 94, 76, 58, 42, 28, 16, 8, 3][clampi(i - 6, 0, 9)]
		for j in 7:
			var to := Vector2(randf_range(-66, 306), randf_range(46, 292))
			lights.goes(global_position + Vector2(randf_range(-17, 17), -high_ + randf_range(-6, 8)), 0.0, to.round(), j * 14)
	if i >= 15 and ms > 1620 + 125 * 10:
		sprite.visible = false
		shadow.visible = false
	if ms > 4300 and field.comes < 0:                  # and on the horizon
		field.comes = Game.now()
		Game.shake(2, 1400)
	if ms > 5200 and not told.has("wave"):
		told["wave"] = true
		Birthday.say(get_parent(), Vector2(120, 60), "THAT'S NOT A WAVE.", 700, true)
	if ms > 7100 and not told.has("all"):
		told["all"] = true
		Birthday.say(get_parent(), Vector2(120, 60), "THAT'S EVERYTHING.", 1100, true)
	if ms >= _long("ends"):
		dead = true
		died.emit()


func _end(_hero: Hero) -> void:
	pass
