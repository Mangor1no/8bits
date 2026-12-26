class_name HollowVanguard
extends Boss
## The Hollow Vanguard (docs/script/arc-9-once-and-for-all.md, chapter 25; docs/characters/villains-and-bosses.md, 2). On the road of black stone stand six shadows: the six leaders who said no at the Council, one of them a
## young elf with silver hair, who said nothing at all. What the fight is made of is in council.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-council.js):
## One after the other has the floor, as at the Council: dwarf, orc, queen, chief, king, and the elf. He walks after Lio, and strikes with his staff, and says NO to his face with the flat of his hand. The others sit beside
## the road, and hurl it: one from the left and one from the right, so that both come down at once.
## The one rule: where two NOs run into each other there is an ON in the middle. They do that over him who has stood his ground. Whoever has the floor and is in that light, or walks into it, is moved by it. And
## when somebody on the right is in the light already he hurls an ON, and it is NOON on this road, for as long as it lasts.
## Each of them has a word of his own, the one with which he said no: Tunnels: he digs himself one, and it is his; but whoever goes down it meets him in the middle. Dwarves: he runs at everything with his horns; and if it is
## the dwarf's chair he runs at, there sits a dwarf. Marsh: the sea comes over the road, and what holds it off is a clump of reeds; if they still stand in the end she sees it. Treaty: a line that nobody may cross; whoever
## stays close to it will see him cross it himself. We Need No One: NO ONE comes down the road, letter by letter, and has one letter too many.
## Who has been moved so far that he is on his knees is answered by one of ours, and sits down on his chair in his own colours, and there is light beside it.
## The last of them says nothing, and no blow reaches him; his silence was a no, too. Old Ithiel goes up to him, as long as somebody goes with him, and says yes.

const SIX := Council.SIX
const DWARF := 0
const ORC := 1
const QUEEN := 2
const CHIEF := 3
const KING := 4
const ELF := 5
const WORDS := ["TUNNELS.", "DWARVES.", "MARSH.", "TREATY.", "WE NEED NO ONE.", "..."]
const ANSWERS := [["thorga", "SHARED."], ["kara", "RIGHT HERE."], ["coralie", "IT'S BACK."], ["wren", "KEPT, THIS TIME."], ["bramble", "EVERYONE DOES."], ["ithiel", "YES."]]
const SAID := {"no": "WE SAID NO...", "look": "LOOK BEHIND YOU, KID.", "lot": "...THAT'S A LOT OF PEOPLE.", "room": "ROOM FOR TWO.", "here": "OVER HERE!", "hard": "THAT WASN'T SO HARD.", "letter": "ONE LETTER TOO MANY, KID.", "company": "IT'S SHORTER WITH COMPANY.", "bye": "...GOODBYE."}
## The states: ms for the first three of them, and for the others; the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [6050, 6050, "idle", []],
	"comes": [1, 1, "walk", []],
	"stalk": [3400, 3000, "walk", []],
	"staff_up": [660, 560, "staff_windup", [0, 1, 2, 2]],
	"staff": [415, 415, "staff", [0, 1, 2, 3, 4]],
	"no_up": [620, 520, "no_windup", [0, 1, 2, 2]],
	"no": [498, 498, "no", [0, 1, 2, 3, 3, 3]],
	"dazed": [1, 1, "dazed", []],
	"kneel": [332, 332, "kneel", [0, 1, 2, 3]],
	"kneels": [2400, 2400, "kneel", [3]],
	"rises": [760, 760, "rise", [0, 1, 2, 2, 2]],
	"gone": [520, 520, "idle", []],
	"dig": [498, 498, "dig", [0, 1, 2, 3, 4, 4]],
	"under": [2300, 2300, "idle", []],
	"knocks": [880, 800, "idle", []],
	"out": [415, 415, "out", [0, 1, 2, 3, 4]],
	"looks": [620, 540, "idle", []],
	"meets": [460, 460, "idle", []],
	"horns": [900, 800, "horns", [0, 1, 2, 2, 2, 2]],
	"charge": [1, 1, "charge", []],
	"skids": [500, 420, "horns", [2, 1, 0]],
	"goes_up": [3400, 3400, "walk", []],
	"tide": [7000, 7000, "tide", []],
	"hops": [500, 500, "leap", [0, 1, 2, 2, 3, 4]],
	"draws": [560, 560, "no", [0, 1, 2, 3, 3, 3]],
	"keeps": [6000, 6000, "idle", []],
	"howl": [760, 760, "howl", [0, 1, 2, 2, 2]],
	"crouch": [480, 440, "leap", [0]],
	"leap": [430, 400, "leap", [1, 2, 2, 3]],
	"lands": [415, 415, "leap", [4]],
	"decree": [840, 840, "decree", [0, 1, 2, 3, 3]],
	"stands": [9000, 9000, "decree", [3]],
	"still": [1, 1, "still", []],
	"stamp": [668, 668, "stamp", [0, 1, 2, 3]],
	"ends": [8700, 8700, "still", []],
}
const HP := 2600
const HARM := {"no": 0.7, "palm": 0.8, "staff": 1.0, "tunnel": 1.0, "horns": 1.25, "wave": 0.8, "fire": 0.5, "wolf": 0.7, "leap": 1.1, "wall": 0.9, "giant": 1.2}
const KNOCKS := {"no": 6, "palm": 34, "staff": 18, "tunnel": 20, "horns": 30, "wave": 22, "fire": 18, "wolf": 10, "leap": 16, "wall": 26, "giant": 6}
const TURNS := [["staff", "hurl", "own", "no", "hurl", "own"], ["hurl", "staff", "own", "no", "hurl", "own"], ["no", "hurl", "staff", "own", "hurl", "own"], ["hurl", "staff", "own", "no", "hurl", "own"],
	["no", "hurl", "staff", "own", "hurl", "own"]]     # each of them, in turn; "hurl": he only comes closer, and the others hurl it
const RESTS := [520, 380]                              # ms
const PACE := 44.0                                     # px a second: so far he gets with a loop of his walk, drawn 12 times a second;
const STRIDE := 60.0                                   # and further off he makes haste
const LOOP := 3.65                                     # px: a drawing of it
const NEAR := 50.0                                     # px, over the ground: so close he strikes
const LUNGE := 15.0                                    # px: a step he makes into it
const STAFF := 56.0                                    # px: so far his staff reaches,
const STAFF_WIDE := 66.0                               # degrees: and so far round, to either side
const PALM := 66.0                                     # px: so far his NO flies,
const PALM_WIDE := 34.0
const OPEN := 1.35                                     # so much a blow does while he is moved
const ON := 0.04                                       # so much of it an ON is worth,
const NOON := 0.055
const OWN_WORD := 0.045                                # his own word, turned round,
const LAST_LETTER := 0.065                             # and the king's
const DAZE := [2300, 2100]                             # ms
const NOON_MS := 2900
const ROOM := Rect2(52, 110, 136, 178)                 # where they walk
const ROW := [184.0, 57.0, 82.0, 107.0, 132.0, 156.0]  # how they stand at first, shoulder to shoulder; the elf has the gap before him
const ROW_Y := 118.0
const GAP := Rect2(142, 100, 26, 204)                  # nobody says no there
const BANDS := [[40.0, 91.0], [91.0, 142.0], [168.0, 200.0]]       # but here; and these are the NOs:
const FIVE := [53.0, 78.0, 104.0, 129.0, 184.0]
const TOP := Vector2(120, 114)
const DIGS := 3                                        # times
const MOUND := 104.0                                   # px a second
const COMES_UP := 24.0                                 # px
const CHARGES := 3
const FAST := 212.0                                    # px a second
const HORNS := 18.0                                    # px to either side
const POOL := Vector2(188, 128)                        # there is light before the dwarf's chair,
const POOL_R := 25.0                                   # px
const REEDS := [Vector2(72, 170), Vector2(162, 186), Vector2(96, 234), Vector2(150, 266)]
const WAVES := [900, 2650, 4400]                       # ms
const STILL_STAND := 3                                 # of them
const ENDS := [Vector2(120, 118), Vector2(120, 282)]   # of the road, for him who draws a line across it
const CLOSE := 54.0                                    # px: whoever is as close to the middle of it as this tempts him
const LEAP := 27.0                                     # px
const COMPANY := 46.0                                  # px
const YOUNG := Vector2(120, 126)                       # there he stands, who said nothing,
const BEFORE := Vector2(120, 156)                      # and here he who says it now
const STAMPS := 2650                                   # ms
const OLD := [30.0, 54.0]                              # px a second: he walks; he knows where to
const T := [250, 1150, 1750, 2700, 3900, 5700, 6500, 8700]      # ms, at the end: the last NO; YES; its letters turn round; he gets up; lanterns; goodbye; the dome opens; it is over

var ground := Council.Ground.new()
var dome := Council.picture("dome", Vector2i(240, 100), Vector2i.ZERO)
var pool := Council.picture("light", Vector2i(96, 64), Vector2i(48, 32))
var seats: Array[Council.Seat] = []
var kerbs: Array[Council.Kerb] = []
var figures: Array[Council.Figure] = []
var who := DWARF
var turn_i := 0
var open_until := 0
var pair_i := 0
var said := false                                     # his own word
var walked := 0.0
var stands_still := false
var from := Vector2.ZERO
var goal := Vector2.ZERO
var way := Vector2.DOWN                                # over the ground: where he strikes
var told := {}
var arrives: Array = []                                # [when, who]: he is light still, and on his way to his chair
var friend: Lesson.Friend
var answered := -1
var times := 0                                         # how often he has done it now
var shaft: Council.Shaft
var mound: Council.Mound
var inside: Hero
var tides: Array = []
var border: Council.Border
var his_side := 1                                      # Lio's: below it, or above it
var near_for := 0.0
var howls := 0
var wall: Council.Wall
var old: Council.Old
var slab: Council.Slab
var stamps_at := 0
var ending := false


func _ready() -> void:
	super()
	high = 24.0
	farewell = "Shorter with company"
	rest_ms = RESTS[0]
	for p in Council.PICTURES:
		pages.append(Game.tex(Council.SHEET % p))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	pages.append(Game.tex(Wattle.SHEET % "dust"))
	pages.append(Game.tex(Game.data("enemies/shadows.json")["gloom-wolf"]["sheet"]))
	for a: Array in ANSWERS:
		pages.append(Game.tex("companions/%s.png" % a[0]))
	max_hp = HP
	hp = max_hp
	for c in get_children():
		if c is CollisionShape2D:
			box = Vector2(18, 8)
			c.shape.size = box
	pool.z_index = -5
	pool.position = POOL
	pool.visible = false
	dome.z_index = -9
	dome.visible = false
	var frame := Rampart.Frame.new()
	frame.low = 304.0
	for n: Node in [ground, dome, pool, frame]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([0, 0, 240, Council.END])
	level.block([0, 0, Council.WEST, 304])             # beside the road there is nothing
	level.block([Council.EAST, 0, 240 - Council.EAST, 304])
	_sets_up.call_deferred()
	position = Vector2(ROW[DWARF], ROW_Y)
	aim = 6
	dir = 6
	state = "waits"
	state_at = -1
	play(named("idle"))
	remove_from_group("foe")


func _sets_up() -> void:
	for i in 6:
		seats.append(Council.Seat.stands(get_parent(), i))
		kerbs.append(Council.Kerb.stands(get_parent(), i))
	for i in range(1, 6):
		figures.append(Council.Figure.stands(self, i, Vector2(ROW[i], ROW_Y)))


func _room() -> Rect2:
	return ROOM


func half() -> int:
	return int(who >= CHIEF)


func here() -> bool:
	return not dead and not ending and state_at >= 0 and state != "waits" and who != ELF


func up_() -> bool:
	## He has the floor, and stands on it.
	return here() and is_in_group("foe") and not state in ["kneel", "kneels", "rises", "gone", "comes"]


func named(act: String, w := -1) -> String:
	var i := who if w < 0 else w
	return act if i == KING else "%s_%s" % [SIX[i], act]


func _long(name: String) -> int:
	return int(OWN[name][half()])


func least(w: int) -> int:
	## So much is left when he has been moved.
	return roundi(max_hp * (5.0 - w) / 6.0)


func shows(s: Sprite2D, act: String, d: int, f: int) -> void:
	## A drawing out of his own sheets, for somebody else (Council.Figure).
	var a: Array = info["anims"][act]
	var tex: Texture2D = Game.tex(a[3]) if a.size() > 3 else base_sheet
	if s.texture != tex:
		s.texture = tex
		s.hframes = tex.get_width() / cell
		s.vframes = tex.get_height() / cell
	s.frame = (int(a[0]) + d) * s.hframes + f


func says(what: String, at: Vector2, holds := 900, ours := false) -> void:
	Birthday.say(get_parent(), at, what, holds, ours)


func over_him() -> Vector2:
	return global_position + Vector2(0, -94)


func told_at() -> Vector2:
	return global_position + Vector2(0, -40)


# ---- blows

func hurts(hero: Hero, move: String, at: Vector2) -> bool:
	if hero.dead or Game.now() < hero.safe_until or dead or ending or hero == inside:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = KNOCKS[move]
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here() or not is_in_group("foe"):
		return
	var room := hp - least(who) - int(not said)
	if room <= 0:
		return
	super(clampi(roundi(dmg * (OPEN if state == "dazed" else 1.0)), 1, room), at, tier, stun_ms)
	if hp <= least(who):
		_sinks()


func _loses(part: float) -> void:
	var much := mini(roundi(max_hp * part), hp - least(who) - int(not said))
	if much > 0:
		hp -= much
		hp_changed.emit()
		if much > 9:                                 # (hardly anything was left of his sixth)
			FX.number(get_parent(), (told_at() + Vector2(0, -30)).round(), much, true)
	if hp <= least(who):
		_sinks()


func moved(part: float, ms := 0) -> void:
	## Light has got to him.
	if not up_():
		return
	if state in ["staff_up", "no_up"] or state == "stalk" and attack != "hurl":            # (that blow he still owes him)
		turn_i -= 1
	if attack == "own":
		said = true
	_off()
	open_until = Game.now() + (ms if ms > 0 else int(DAZE[half()]))
	sprite.position.y = 0.0
	Council.Spark.burst(get_parent(), global_position, 40.0, who, 12, 34.0)
	Game.shake(4, 240)
	_enter("dazed")
	_loses(part)


func at_noon(at: Vector2, how: String) -> void:
	## N-O-O-N. For as long as it lasts there is no darkness on this road.
	ground.noon(at, NOON_MS)
	Game.shake(6, 340)
	for g in ["tides", "wolves"]:
		for n in get_tree().get_nodes_in_group(g):
			n.calls_off()
	moved(NOON if how != "" else LAST_LETTER, NOON_MS)


# ---- how it goes on

func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(named(OWN[next][2]))


func _rest(ms: int) -> void:
	marker.visible = false
	state = "rest"
	state_at = Game.now() + ms
	play(named("idle"))


func _off() -> void:
	## Whatever is on its way comes to nothing.
	marker.visible = false
	marker.tone = Marker.RED
	for g in ["hurls", "tides", "wolves", "walls"]:
		for n in get_tree().get_nodes_in_group(g):
			if not n.is_queued_for_deletion():
				n.calls_off()
	for s in get_tree().get_nodes_in_group("shafts"):
		s.goes()
	for r in get_tree().get_nodes_in_group("reeds"):
		r.goes()
	if is_instance_valid(border):
		border.goes()
	if is_instance_valid(mound):
		mound.queue_free()
	mound = null
	wall = null
	tides.clear()
	pool.visible = false
	_comes_out()


func _next(hero: Hero) -> void:
	if who == ELF:
		return
	rest_ms = RESTS[half()]
	if attack == "own":                                 # that was it
		said = true
		if hp <= least(who) + 1:
			hp = least(who)
			hp_changed.emit()
			_sinks()
			return
	var turns: Array = TURNS[who]
	if hp <= least(who) + 1:                           # there is nothing left of him but that
		turn_i = turns.find("own")
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	_begins(hero)


func _begins(_hero: Hero) -> void:
	if attack != "own":
		_enter("stalk")
		stands_still = false
		if attack == "hurl":
			_hurl()
		return
	times = 0
	howls = 0
	match who:
		DWARF:
			says(WORDS[who], over_him(), 800)
			_enter("dig")
		ORC:
			says(WORDS[who], over_him(), 800)
			pool.visible = true
			_enter("horns")
		QUEEN, KING:
			_goes(TOP, "goes_up")
		CHIEF:
			says(WORDS[who], over_him(), 800)
			var end: Vector2 = ENDS[int(_hero.global_position.y < 200.0)]
			_goes(Vector2(clampf(_hero.global_position.x, 76.0, 164.0), end.y), "hops")
			his_side = 1 if end.y < 200.0 else -1


func _goes(to: Vector2, how: String) -> void:
	from = global_position
	goal = to
	_enter(how)
	aim = Actor.dir8(goal - from) if from.distance_to(goal) > 4.0 else aim


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	var hero := Lesson.hero_of(self)
	var t := Game.now()
	for a: Array in arrives.duplicate():               # he sits down, and there is light beside him
		if t >= int(a[0]):
			arrives.erase(a)
			seats[a[1]].sits(true)
			kerbs[a[1]].lights()
	if hero == null or state_at < 0:
		return
	if state != "tide" and ground.flood > 0.0:         # the water goes back
		ground.flood = maxf(0.0, ground.flood - dt / 0.8)
	pool.frame = 4 + t / 260 % 2
	for l in kerbs:                                    # (at noon nobody sees a lamp)
		l.glow.visible = l.lit_at >= 0 and ground.day() < 0.4
	if hero.dead:
		if not ending and state != "waits" and who != ELF:
			_off()
		return
	if up_():
		for l: Council.Light in get_tree().get_nodes_in_group("lamps"):
			if state != "dazed" and l.holds(global_position):
				l.goes()
				moved(ON)
				break
	if who == ELF and not ending:
		_goes_with_him(hero)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	var to := hero.global_position - global_position
	velocity = Vector2.ZERO
	match state:
		"waits":
			_waits(ms, hero, over)
		"comes":
			velocity = global_position.direction_to(goal) * STRIDE
			walked += STRIDE / 60.0
			_face(velocity)
			if global_position.distance_to(goal) < 2.0 or ms > 1600:
				_rest(200)
		"stalk":
			_stalks(ms, to, over)
		"staff_up", "no_up":
			var staff := state == "staff_up"
			if k < 0.4 or not marker.visible:          # it goes round with him, and then it stays
				way = (to / Vector2(1, Lesson.FLAT)).normalized() if to.length() > 2.0 else Vector2.DOWN
				_face(way)
				var at := (global_position + way * Vector2(1, Lesson.FLAT) * (LUNGE if staff else 0.0)).clamp(ROOM.position, ROOM.end)
				marker.fan(at, STAFF if staff else PALM, way * Vector2(1, Lesson.FLAT), deg_to_rad(STAFF_WIDE if staff else PALM_WIDE))
				marker.tone = Marker.RED
			marker.progress = k
			if over:
				from = global_position
				_enter("staff" if staff else "no")
		"staff":
			global_position = from.lerp(marker.position, clampf(ms / float(STEP_MS), 0.0, 1.0)).round()
			_strikes(ms, hero, "staff")
			if over:
				_rest(rest_ms)
		"no":
			_strikes(ms, hero, "palm")
			if over:
				_rest(rest_ms)
		"dazed":
			if t >= open_until:
				_rest(260)
		"kneel":
			if over:
				_enter("kneels")
				_is_answered()
		"kneels":
			_kneels(ms)
		"rises":
			if over:
				_goes_home()
		"gone":
			if over:
				_takes_the_floor(who + 1)
		"dig", "under", "knocks", "out", "looks", "meets":
			_tunnels(ms, k, over, hero)
		"horns", "charge", "skids":
			_dwarves(ms, k, over, hero)
		"goes_up":
			velocity = global_position.direction_to(goal) * STRIDE
			walked += STRIDE / 60.0
			_face(velocity)
			if global_position.distance_to(goal) < 3.0 or over:
				velocity = Vector2.ZERO
				aim = 2
				says(WORDS[who], over_him(), 1000)
				_enter("tide" if who == QUEEN else "decree")
		"tide":
			_marsh(ms, over, hero)
		"hops", "draws", "keeps", "howl", "crouch", "leap", "lands":
			_treaty(ms, k, over, hero)
		"decree", "stands":
			_no_one(over)
		"still":
			aim = 2
		"stamp":
			if over:
				_enter("still")
		"ends":
			_ends_so(ms)


const STEP_MS := 83                                    # a drawing


func _stalks(ms: int, to: Vector2, over: bool) -> void:
	var far := Lesson.far(Vector2.ZERO, to)
	var hurled := not get_tree().get_nodes_in_group("hurls").is_empty()
	stands_still = far < 26.0 or (stands_still and far < 34.0)
	_face(to / Vector2(1, Lesson.FLAT))
	if not stands_still:
		var pace := STRIDE if far > 76.0 else PACE
		velocity = global_position.direction_to((global_position + to).clamp(ROOM.position, ROOM.end)) * pace
		walked += pace / 60.0
	play(named("idle" if stands_still else "walk"))
	if attack == "hurl":                                # they are shouting: he only comes closer
		if not hurled:
			_rest(160)
	elif far <= NEAR:
		_enter("staff_up" if attack == "staff" else "no_up")
	elif over:
		_rest(120)


func _strikes(ms: int, hero: Hero, move: String) -> void:
	if struck or ms < STEP_MS:
		return
	struck = true
	marker.land()
	Game.shake(3, 180)
	if marker.holds(hero.global_position):
		hurts(hero, move, global_position)
	if move == "palm":                                 # it is said to his face
		var at := global_position + way * Vector2(1, Lesson.FLAT) * 16.0
		var w := Council.Word.flies(get_parent(), "NO", at, at + way * Vector2(1, Lesson.FLAT) * (PALM - 22.0), 230)
		w.from_high = 44.0
		w.to_high = 16.0
		w.arc = 0.0
		w.set_meta("palm", true)
		get_tree().create_timer(0.23, false, true).timeout.connect(func() -> void:
			if is_instance_valid(w) and not w.is_queued_for_deletion():
				w.breaks(18.0))


# ---- what the others hurl

func sitting(left: bool, lit: bool) -> Array:
	return seats.filter(func(s: Council.Seat) -> bool: return s.does == Council.Seat.SITS and s.lit == lit and s.who != ELF and (s.position.x < 120.0) == left)


func _hurl() -> void:
	pair_i += 1
	var two: Array[Council.Seat] = []
	var left := sitting(true, false)
	if left.is_empty():                                # nobody says no any more, only the king himself: they throw Lio a lamp
		var those := sitting(pair_i % 2 == 0, true)
		if not those.is_empty():
			two.append(those.pick_random())
	else:
		var no := sitting(false, false)
		var on := sitting(false, true)
		var right := on if no.is_empty() or (pair_i % 2 == 0 and not on.is_empty()) else no
		if right.is_empty():
			return
		two.append(left.pick_random())
		two.append(right.pick_random())
		if pair_i % 4 > 1:
			two.reverse()
	if not two.is_empty():
		Council.Pair.hurled(self, two)
		if pair_i == 2 and who in [DWARF, QUEEN] and get_tree().get_nodes_in_group("words").is_empty():
			says(WORDS[ELF], Council.SEATS[ELF] + Vector2(-14, -74), 700)                # (he only sits there)


# ---- how it begins

func _waits(ms: int, hero: Hero, over: bool) -> void:
	for q: Array in [[300, "look", hero.global_position + Vector2(0, -44)], [1700, "lot", hero.global_position + Vector2(0, -44)], [3150, "no", Vector2(120, 26)]]:
		if ms >= int(q[0]) and not told.has(q[1]):
			told[q[1]] = true
			says(SAID[q[1]], q[2], 700, q[1] != "no")
			if q[1] == "no":                           # one after the other they turn round, all but one
				for f in figures:
					if f.who != ELF:
						f.turns_at = Game.now() + [330, 0, 90, 250, 170, 0][f.who]
				told["turns"] = Game.now() + 420
	if told.has("turns") and Game.now() >= int(told["turns"]):
		dir = [6, 7, 0, 1, 2][mini(4, (Game.now() - int(told["turns"])) / STEP_MS)]
		aim = dir
	if ms >= 3150:
		_first_no(ms - 3150, hero)
	if over:
		for f in figures:
			if is_instance_valid(f) and f.goes_at < 0:
				f.goes_at = Game.now()
		add_to_group("foe")
		_rest(200)


const LANES := 1050                                    # ms: so long they are to be seen
const FALLS := 128.0                                   # px a second

func _first_no(ms: int, hero: Hero) -> void:
	## Five times, down the road. Before him who says nothing there is a gap.
	marker.visible = false
	if not told.has("lanes"):
		told["lanes"] = []
		for b: Array in BANDS:
			var m := Marker.new()
			m.z_index = -1
			get_parent().add_child(m)
			m.mark(Vector2((b[0] + b[1]) / 2.0, ROW_Y), (b[1] - b[0]) / 2.0, Vector2(0, 184))
			told["lanes"].append(m)
	for m: Marker in told["lanes"]:
		if is_instance_valid(m):
			m.progress = clampf(float(ms) / LANES, 0.0, 1.0)
	if ms < LANES:
		return
	if not told.has("fall"):
		told["fall"] = true
		Game.shake(3, 200)
		for m: Marker in told["lanes"]:
			m.land()
		for x: float in FIVE:
			var w := Council.Word.flies(get_parent(), "NO", Vector2(x, ROW_Y + 8.0), Vector2(x, 298), int(172.0 / FALLS * 1000.0))
			w.from_high = 40.0
			w.to_high = 9.0
			w.arc = 0.0
			w.add_to_group("volley")
			w.remove_from_group("hurled")
	var y := ROW_Y + 8.0 + (ms - LANES) / 1000.0 * FALLS
	if absf(hero.global_position.y - y) < 9.0 and not GAP.has_point(hero.global_position) and not told.has("struck") and hurts(hero, "no", hero.global_position + Vector2(0, -6)):
		told["struck"] = true
	for w: Council.Word in get_tree().get_nodes_in_group("volley"):
		if w.over and not w.is_queued_for_deletion():
			w.breaks()


# ---- how one of them goes, and the next one comes

func _sinks() -> void:
	## On his knees.
	if state in ["kneel", "kneels", "rises", "gone"]:
		return
	_off()
	for l in get_tree().get_nodes_in_group("lamps"):
		l.goes()
	remove_from_group("foe")
	sprite.position.y = 0.0
	sprite.visible = true
	shadow.visible = true
	global_position = global_position.clamp(ROOM.position, ROOM.end).round()
	velocity = Vector2.ZERO
	answered = -1
	_enter("kneel")


func _is_answered() -> void:
	says(WORDS[who], over_him() + Vector2(0, 24), 700)
	var side := 1.0 if global_position.x < 120.0 else -1.0
	var there := Council.on_the_road(global_position + Vector2(27.0 * side, 9.0), 12.0)
	friend = Lesson.Friend.comes(get_parent(), ANSWERS[who][0], Vector2(clampf(there.x + 14.0 * side, 60.0, 180.0), 324), there, 1 if side > 0.0 else 2)
	friend.fast = 190.0


func _kneels(ms: int) -> void:
	if answered < 0:
		if ms >= 620 and (friend.position == friend.goal or ms > 1500):
			answered = Game.now()
			says(ANSWERS[who][1], over_him() + Vector2(0, 24), 1000, true)              # (where he has said his)
	elif Game.now() - answered >= 620:
		Council.Spark.burst(get_parent(), global_position, 34.0, who, 14, 36.0)
		_enter("rises")


func _goes_home() -> void:
	## In his own colours; and then he is nothing but light.
	Council.Spark.burst(get_parent(), global_position, 40.0, who, 16, 30.0)
	Council.Flight.goes(get_parent(), global_position, Council.SEATS[who] + Vector2(0, 10), who)
	arrives.append([Game.now() + Council.Flight.LONG, who])
	sprite.visible = false
	shadow.visible = false
	if is_instance_valid(friend):                      # and off she goes, back to the others
		friend.goal = Vector2(friend.position.x, 330)
		var f := friend
		get_tree().create_timer(1.6, false).timeout.connect(func() -> void:
			if is_instance_valid(f):
				f.queue_free())
	_enter("gone")


func _takes_the_floor(next: int) -> void:
	who = next
	said = false
	attack = ""
	turn_i = 0
	pair_i = 0
	walked = 0.0
	var s := seats[who]
	s.does = Council.Seat.EMPTY
	Council.Chip.puff(get_parent(), s.position)
	sprite.visible = true
	shadow.visible = true
	if who == ELF:
		_says_nothing()
		return
	var left := s.position.x < 120.0
	global_position = Vector2(Council.WEST + 13.0 if left else Council.EAST - 13.0, s.position.y + 2.0)
	aim = 0 if left else 4
	dir = aim
	goal = Vector2(86.0 if left else 154.0, clampf(global_position.y, 124.0, 256.0))
	add_to_group("foe")
	_enter("comes")


# ---- Tunnels

func _below(is_: bool) -> void:
	sprite.visible = not is_
	shadow.visible = not is_
	if is_:
		remove_from_group("foe")
	else:
		add_to_group("foe")


func _tunnels(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"dig":
			if not struck and ms >= 190:
				struck = true
				if times == 0:
					shaft = Council.Shaft.opens(get_parent(), global_position)
			if over:
				_below(true)
				if times == 0:                         # that one he pulls shut behind him
					shaft.goes()
				times += 1
				mound = Council.Mound.runs(get_parent(), global_position)
				_enter("under")
		"under":
			_light_below(ms > 260)
			if _goes_in(hero):
				return
			var to := hero.global_position - mound.position
			if to.length() > 4.0:
				mound.position += to.normalized() * minf(MOUND / 60.0, to.length())
			if int(ms / 130.0) != int((ms - 16) / 130.0):
				Council.Chip.puff(get_parent(), mound.position + Vector2(0, 2))
			if ms > 420 and to.length() < 7.0 or over:
				mound.position = Council.on_the_road(mound.position, 14.0).round()
				marker.mark(mound.position, COMES_UP)
				marker.tone = Marker.RED
				_enter("knocks")
		"knocks":
			_light_below(true)
			if _goes_in(hero):
				return
			mound.position.x = marker.position.x + (1 if ms / 60 % 2 == 0 else -1)
			marker.progress = k
			if over:
				_light_below(false)
				global_position = marker.position
				mound.queue_free()
				mound = null
				_below(false)
				_face(hero.global_position - global_position)
				dir = aim
				_enter("out")
		"out":
			if not struck:
				struck = true
				marker.land()
				Game.shake(4, 240)
				shaft = Council.Shaft.opens(get_parent(), global_position + Vector2(0, -2))
				Council.Chip.burst(get_parent(), global_position, 8.0, 8, 34.0)
				if marker.holds(hero.global_position):
					hurts(hero, "tunnel", global_position)
			if over:
				_enter("looks")
		"looks":
			_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
			if over:
				if times >= DIGS:
					for s in get_tree().get_nodes_in_group("shafts"):
						s.goes()
					_rest(rest_ms)
				else:
					_enter("dig")
		"meets":
			if ms < 300 and ms / 100 != (ms - 16) / 100:
				Council.Chip.puff(get_parent(), shaft.position + Vector2(randf_range(-20, 20), randf_range(-6, 10)))
				Game.shake(2, 100)
			if over:
				var side := 1.0 if shaft.position.x < 120.0 else -1.0
				_below(false)
				global_position = Council.on_the_road(shaft.position + Vector2(30.0 * side, 2.0), 14.0)
				aim = 4 if side > 0.0 else 0
				dir = aim
				var his := Council.on_the_road(shaft.position + Vector2(-16.0 * side, 8.0), 9.0)
				_comes_out()
				hero.global_position = his
				hero.dir = 0 if side > 0.0 else 4
				Council.Chip.burst(get_parent(), shaft.position, 6.0, 9, 34.0)
				says(SAID["room"], hero.global_position + Vector2(0, -44), 900, true)
				moved(OWN_WORD)


func _light_below(on: bool) -> void:
	for s: Council.Shaft in get_tree().get_nodes_in_group("shafts"):
		s.lit = on and s.shuts < 0


func _goes_in(hero: Hero) -> bool:
	## There is light in it, and a ladder.
	for s: Council.Shaft in get_tree().get_nodes_in_group("shafts"):
		if s.lit and s.holds(hero.global_position) and not hero.dead:
			shaft = s
			inside = hero
			Birthday.takes_hold(hero)
			hero.visible = false
			hero.global_position = s.position
			marker.visible = false
			if is_instance_valid(mound):
				mound.queue_free()
			mound = null
			_light_below(false)
			_enter("meets")
			return true
	return false


func _comes_out() -> void:
	if inside == null:
		return
	var hero := inside
	inside = null
	if not is_instance_valid(hero):
		return
	hero.visible = true
	hero.kb_px = 0
	hero.set_physics_process(true)
	hero.safe_until = maxi(hero.safe_until, Game.now() + 700)


func _exit_tree() -> void:
	if inside and is_instance_valid(inside):
		inside.visible = true
		inside.set_physics_process(true)


# ---- Dwarves

func _through(at: Vector2, along: Vector2) -> Vector2:
	## From there on that way (in the picture), as far as the road goes.
	var far := INF
	for q: Array in [[along.x, ROOM.position.x - at.x, ROOM.end.x - at.x], [along.y, ROOM.position.y - at.y, ROOM.end.y - at.y]]:
		if absf(q[0]) > 0.001:
			far = minf(far, maxf(0.0, (q[2] if q[0] > 0.0 else q[1]) / q[0]))
	return at + along * far


func _dwarves(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"horns":
			pool.visible = times > 0 or ms / 110 % 2 == 0 or k > 0.6           # over here
			if not struck:
				struck = true
				if not told.has("here") or times == 0:
					told["here"] = true
					says(SAID["here"], Vector2(190, 48), 900, true)
			if k < 0.34 or not marker.visible:         # it follows him, and then it doesn't
				var to := hero.global_position - global_position
				if to.length() < 3.0:
					to = Vector2.DOWN
				_face(to)
				from = global_position
				goal = _through(from, to.normalized())
				if goal.distance_to(from) < 40.0:      # he stands with his back to the kerb: then back across the road
					goal = _through(from, (hero.global_position + Vector2(0, 1) - from).normalized())
				marker.mark(from, HORNS, goal - from)
				marker.tone = Marker.RED
			marker.progress = k
			if over:
				marker.land()
				times += 1
				_enter("charge")
		"charge":
			var far := from.distance_to(goal)
			var on := minf(far, FAST * ms / 1000.0)
			global_position = (from + (goal - from).normalized() * on).round() if far > 0.5 else from
			var along := ((goal - from) / Vector2(1, Lesson.FLAT)).normalized()
			var off := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
			if not struck and absf(off.dot(along) - 4.0) <= 16.0 and absf(off.cross(along)) <= HORNS and hurts(hero, "horns", global_position - along * 6.0):
				struck = true
			if seats[DWARF].lit and Lesson.far(global_position, POOL) <= POOL_R and Lesson.far(from, POOL) > POOL_R:          # (he has to run into it)
				Council.Stand.up(get_parent(), "ON", global_position, 60.0)
				says(SAID["hard"], Vector2(190, 48), 1100, true)
				moved(OWN_WORD)
				return
			if on >= far:
				Council.Chip.puff(get_parent(), global_position)
				Game.shake(3, 180)
				_enter("skids")
		"skids":
			_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
			if over:
				if times >= CHARGES:
					pool.visible = false
					_rest(rest_ms)
				else:
					_enter("horns")


# ---- Marsh

func _marsh(ms: int, over: bool, _hero: Hero) -> void:
	aim = 2
	ground.flood = clampf(ms / 700.0, 0.0, 1.0)
	if ms >= 380 and not struck:
		struck = true
		for p: Vector2 in REEDS:
			Council.Reed.grows(get_parent(), p)
	for i in WAVES.size():
		if ms >= int(WAVES[i]) and tides.size() <= i:
			tides.append(Council.Tide.comes(self, 1 if i % 2 == 0 else -1))
	if over:
		var those := standing()
		if those.size() >= STILL_STAND:                # it is still there
			for r: Council.Reed in those:
				Council.Spark.burst(get_parent(), r.position, 22.0, QUEEN, 7)
			moved(OWN_WORD)
		else:
			_off()
			_rest(rest_ms)


func standing() -> Array:
	return get_tree().get_nodes_in_group("reeds").filter(func(r: Council.Reed) -> bool: return not r.cut and r.ebbs < 0)


# ---- Treaty

func _jumps(k: float, top: float) -> void:
	global_position = from.lerp(goal, k).round()
	sprite.position.y = -roundf(top * 4.0 * k * (1.0 - k))


func _across(hero: Hero) -> bool:
	return (hero.global_position.y - border.position.y) * his_side < 0.0


func _treaty(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"hops":
			_jumps(clampf((k - 0.16) / 0.68, 0.0, 1.0), 30.0)
			if over:
				_face(hero.global_position - global_position)
				Council.Chip.puff(get_parent(), global_position)
				border = Council.Border.drawn(self, clampf(roundf((global_position.y + hero.global_position.y) / 2.0), 162.0, 240.0))
				if absf(hero.global_position.y - border.position.y) < 4.0:
					border.position.y -= 22.0 * his_side
				near_for = 0.0
				_enter("draws")
		"draws":
			_burns(hero)
			_face(hero.global_position - global_position)
			if over:
				_enter("keeps")
		"keeps":
			_keeps(ms, over, hero)
		"howl":
			_burns(hero)
			if not struck and ms >= 330:
				struck = true
				var y := clampf(hero.global_position.y, 122.0, 286.0)
				for i in 2 + half():
					Council.Wolf.runs(self, clampf(y + [0.0, -26.0, 26.0][i], 122.0, 290.0), 1 if (i + howls) % 2 == 0 else -1, 360 * i)
				howls += 1
			if over:
				near_for = 0.0
				_enter("keeps")
		"crouch":
			_burns(hero)
			if k < 0.8 or not marker.visible:
				goal = Council.on_the_road(hero.global_position, 14.0)
				marker.mark(goal, LEAP)
				marker.tone = Marker.RED
				_face(goal - global_position)
			marker.progress = k * 0.5
			if over:
				from = global_position
				_enter("leap")
		"leap":
			_burns(hero)
			marker.progress = 0.5 + k * 0.5
			_jumps(k, 40.0)
			if over:
				sprite.position.y = 0.0
				_lands(hero)
		"lands":
			if over:
				_rest(rest_ms)


func _burns(hero: Hero) -> bool:
	## Has he crossed it, or is he on it?
	if not is_instance_valid(border) or not border.burns():
		return false
	if border.holds(hero.global_position):
		hurts(hero, "fire", Vector2(hero.global_position.x, border.position.y + (4.0 if hero.global_position.y < border.position.y else -4.0)))
	return _across(hero) and not border.holds(hero.global_position)


func _keeps(ms: int, over: bool, hero: Hero) -> void:
	## On his side of it he walks to and fro, as Lio does on the other.
	var broken := _burns(hero)
	var x := clampf(hero.global_position.x, ROOM.position.x + 6.0, ROOM.end.x - 6.0) - global_position.x
	stands_still = absf(x) < 5.0 or (stands_still and absf(x) < 13.0)
	if not stands_still:
		velocity = Vector2(signf(x) * PACE, 0)
		walked += PACE / 60.0
	play(named("idle" if stands_still else "walk"))
	_face(hero.global_position - global_position if stands_still else velocity)
	var close := absf(hero.global_position.y - border.position.y) < CLOSE
	near_for = near_for + 1.0 / 60.0 if close else 0.0
	if broken or near_for > 0.45 and ms > 300:
		_enter("crouch")
	elif ms > 1250 and not close:
		if howls >= 2:
			border.goes()
			_rest(rest_ms)
		else:
			_enter("howl")
	elif over:
		border.goes()
		_rest(rest_ms)


func _lands(hero: Hero) -> void:
	var broken := not _across(hero)                    # he has come over to Lio: he has crossed it himself
	marker.land()
	Game.shake(5, 260)
	Council.Chip.burst(get_parent(), global_position, 4.0, 6, 30.0)
	Council.Chip.puff(get_parent(), global_position)
	var hit := marker.holds(hero.global_position) and hurts(hero, "leap", global_position)
	border.goes(true)
	if broken and not hit:
		moved(OWN_WORD)
	else:
		_enter("lands")


# ---- We Need No One

func _no_one(over: bool) -> void:
	aim = 2
	if state == "decree":
		if over:
			wall = Council.Wall.comes(self, 138.0)
			_enter("stands")
		return
	if not told.has("letter") and Game.now() - state_at > 1200:
		told["letter"] = true
		says(SAID["letter"], Vector2(120, 290), 1300, true)
	if not is_instance_valid(wall) or wall.over or over:
		wall = null
		_rest(rest_ms)


# ---- ...

func _says_nothing() -> void:
	## He is there all at once, at the end of the road.
	remove_from_group("foe")
	global_position = YOUNG
	aim = 2
	dir = 2
	Council.Chip.puff(get_parent(), YOUNG)
	_enter("still")
	old = Council.Old.comes(get_parent(), Vector2(150, 326), Vector2(150, 288))
	stamps_at = -1


func _goes_with_him(hero: Hero) -> void:
	## Old Ithiel goes up the road as long as somebody goes with him. He has been here every night for seventy years: he knows where it comes down, and where one can stand.
	if old == null:
		return
	if stamps_at < 0:
		if old.position != old.goal:
			return
		stamps_at = Game.now() + 1100
		says(SAID["company"], old.position + Vector2(0, -44), 1200, true)
		says_nothing_at = Game.now() + 1500
	var t := Game.now()
	var there := is_instance_valid(slab) and slab.there()
	var near := Lesson.far(old.position, hero.global_position) <= COMPANY
	if there:
		old.goal = slab.position + Vector2(Council.Slab.X[1], 0)
		old.fast = OLD[1]
	elif near:
		old.goal = Vector2(148, maxf(BEFORE.y + 22.0, old.position.y - 30.0)) if old.position.y > BEFORE.y + 24.0 else BEFORE
		old.fast = OLD[0]
	else:
		old.goal = old.position
	old.waits = not near and not there
	if t >= stamps_at and old.position.y > BEFORE.y + 26.0:
		stamps_at = t + STAMPS
		_enter("stamp")
		slab = Council.Slab.falls(self, clampf(old.position.y - (12.0 if near else 0.0), 178.0, 268.0))                # (alone he gets no further)
	if t >= says_nothing_at and says_nothing_at > 0:
		says_nothing_at = 0
		says(WORDS[ELF], over_him() + Vector2(0, 10), 900)
	var share := max_hp / 6.0                          # with every third of the way a third of what is left
	var done := floorf(clampf((288.0 - old.position.y) / (288.0 - BEFORE.y), 0.0, 1.0) * 3.0 + 0.02)
	var left := maxi(1, roundi(share * (1.0 - done / 3.0)))
	if left < hp:
		hp = left
		hp_changed.emit()
		Council.Spark.burst(get_parent(), old.position, 24.0, ELF, 9)
	if old.position == BEFORE and not there:
		_ends()


var says_nothing_at := 0


# ---- the end: yes

func _ends() -> void:
	ending = true
	_off()
	hp = 0
	hp_changed.emit()
	old.waits = false
	old.faces = 3
	_enter("ends")


func _ends_so(ms: int) -> void:
	aim = 2
	if ms >= T[0] and not told.has("last"):
		told["last"] = true
		slab = Council.Slab.falls(self, 214.0)
		slab.stays = true
		slab.born -= Council.Slab.WARNS - 620
	if ms >= T[1] and not told.has("yes"):
		told["yes"] = true
		says(ANSWERS[ELF][1], old.position + Vector2(26, -40), 1500, true)
	if ms >= T[2] and not told.has("on"):
		told["on"] = true
		slab.turns()
	if ms >= T[3] and not told.has("light"):
		told["light"] = true
		Game.shake(3, 260)
		kerbs[ELF].lights()
		for x in Council.Slab.X:
			Council.Spark.burst(get_parent(), Vector2(x, 214), 6.0, KING, 14, 44.0)
		Council.Spark.burst(get_parent(), global_position, 40.0, ELF, 14, 34.0)
	if ms >= T[4] and not told.has("lanterns"):        # six of them
		told["lanterns"] = true
		for i in 5:
			var s := seats[i]
			told[s] = Game.now() + 190 * i
			Council.Lantern.rises(get_parent(), s.position + Vector2(0, -46), i, 190 * i)
		sprite.visible = false
		shadow.visible = false
		Council.Spark.burst(get_parent(), global_position, 40.0, ELF, 16, 30.0)
		Council.Lantern.rises(get_parent(), global_position + Vector2(0, -40), ELF)
	if told.has("lanterns"):
		for i in 5:
			if seats[i].does != Council.Seat.EMPTY and Game.now() >= int(told[seats[i]]):
				seats[i].does = Council.Seat.EMPTY
				Council.Spark.burst(get_parent(), seats[i].position, 40.0, i, 9)
	if ms >= T[5] and not told.has("bye"):
		told["bye"] = true
		says(SAID["bye"], old.position + Vector2(0, -44), 1500, true)
	if ms >= T[6]:
		dome.visible = true
		dome.frame = mini(4, (ms - int(T[6])) / 230)
		if not told.has("dome"):
			told["dome"] = true
			Game.shake(4, 700)
	if ms >= T[7]:
		dead = true
		died.emit()


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if anim == named("walk"):
		return int(walked / LOOP) % 8
	match state:
		"charge":
			return ms / 62 % 6
		"tide":                                        # with every wave she lifts it, and lets it go
			var wave := (ms - int(WAVES[0]) + 1750) % 1750
			return 0 if ms < 160 else 1 if ms < 320 else 2 + ms / 170 % 2 if wave < 640 else 4 if wave < 760 else 5 if wave < 1200 else 1 + ms / 250 % 2
		"ends":
			return _drawing_at_the_end(ms)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _drawing_at_the_end(ms: int) -> int:
	## He gets up, in his own colours.
	if ms >= T[0] and ms < int(T[0]) + 668:
		play("elf_stamp")
		return mini(3, (ms - int(T[0])) / 167)
	if ms < int(T[3]) - 340:
		play("elf_still")
		return super._drawing(true)
	if ms < T[3]:
		play("elf_kneel")
		return mini(3, (ms - int(T[3]) + 340) / 85)
	play("elf_rise")
	return mini(2, (ms - int(T[3])) / 167)


func _striking() -> bool:
	return state in ["staff", "no", "out", "charge", "leap", "ends", "waits"] or ending


func _end(_hero: Hero) -> void:
	pass
