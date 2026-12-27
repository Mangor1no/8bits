class_name HollowVanguard
extends Boss
## The Hollow Vanguard (docs/script/arc-9-once-and-for-all.md, chapter 25; docs/characters/villains-and-bosses.md, 2). On the road of black stone stand six shadows: the six leaders who said no at the Council, one of them a
## young elf with silver hair, who said nothing at all. What the fight is made of is in council.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-council.js); whatever Lio has to walk out of, or to,
## takes its time there, as he walks at 64 px a second and not at 76, and what comes after him is slower, by as much.
## One after the other has the floor, as at the Council: dwarf, orc, queen, chief, king, and the elf. He walks after Lio, and strikes with his staff, there and back, and then its butt comes down; or he says NO to his face with
## the flat of his hand, again and again. The others sit at the end of the land, and hurl it: one from the left and one from the right at Lio, and many more round him and all over the land. While somebody does his own word, two
## of them at a time come down at Lio's heels. And whenever one of them has gone, the rest say it all together: row after row from edge to edge, with one gap in it.
## The one rule: where two NOs run into each other there is an ON in the middle. They do that over him who has stood his ground. Whoever has the floor and is in that light, or walks into it, is moved by it. And
## when somebody on the right is in the light already he hurls an ON, and it is NOON on this land, for as long as it lasts.
## Each of them has a word of his own, the one with which he said no: Tunnels: he digs himself one, and it falls in behind him; but whoever goes down it meets him in the middle. Dwarves: he runs at everything with his horns; and
## if it is the dwarf's chair he runs at, there sits a dwarf. Marsh: the sea comes from both sides at once; where two waves meet nothing is left of them, and what holds it off is a clump of reeds; if they still stand in the end
## she sees it. Treaty: a line that nobody may cross, and again and again he draws it closer; whoever stays close to it will see him cross it himself. We Need No One: NO ONE comes down the land, letter by letter, and has one
## letter too many.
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
## The states: ms for the first three of them, and for the others; the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own; [action, drawing]: borrowed from another).
const OWN := {
	"waits": [6050, 6050, "idle", []],
	"comes": [1, 1, "walk", []],
	"stalk": [2000, 1700, "walk", []],
	"staff_up": [660, 580, "staff_windup", [0, 1, 2, 2]],
	"staff": [332, 332, "staff", [0, 1, 2, 3]],
	"back_up": [540, 480, "staff", [3]],
	"back": [332, 332, "staff", [2, 1, 0, ["staff_windup", 2]]],
	"ram_up": [610, 540, "staff_windup", [2, 1, 1, 1]],
	"ram": [415, 415, "staff", [4]],
	"no_up": [640, 560, "no_windup", [0, 1, 2, 2]],
	"no_more": [500, 440, "no_windup", [1, 2, 2]],
	"no": [332, 332, "no", [0, 1, 2, 3]],
	"dazed": [1, 1, "dazed", []],
	"kneel": [332, 332, "kneel", [0, 1, 2, 3]],
	"kneels": [2400, 2400, "kneel", [3]],
	"rises": [640, 640, "rise", [0, 1, 2, 2, 2]],
	"gone": [440, 440, "idle", []],
	"dig": [415, 415, "dig", [0, 1, 2, 3, 4]],
	"under": [2300, 2300, "idle", []],
	"knocks": [740, 660, "idle", []],
	"out": [415, 415, "out", [0, 1, 2, 3, 4]],
	"looks": [249, 210, "idle", []],
	"meets": [460, 460, "idle", []],
	"horns": [830, 740, "horns", [0, 1, 2, 2, 2, 2]],
	"again": [660, 590, "horns", [1, 2, 2, 2]],
	"charge": [1, 1, "charge", []],
	"skids": [300, 249, "horns", [2, 1, 0]],
	"goes_up": [3000, 3000, "walk", []],
	"tide": [24000, 24000, "tide", []],
	"hops": [480, 480, "leap", [0, 1, 2, 2, 3, 4]],
	"draws": [480, 480, "no", [0, 1, 2, 3, 3, 3]],
	"keeps": [7000, 7000, "idle", []],
	"howl": [700, 700, "howl", [0, 1, 2, 2, 2]],
	"crouch": [590, 540, "leap", [0]],
	"leap": [420, 390, "leap", [1, 2, 2, 3]],
	"lands": [415, 415, "leap", [4]],
	"decree": [700, 700, "decree", [0, 1, 2, 3, 3]],
	"stands": [20000, 20000, "decree", [3]],
	"still": [1, 1, "still", []],
	"stamp": [500, 500, "stamp", [0, 1, 2, 3]],
	"ends": [8700, 8700, "still", []],
}
const HP := 1800
const HARM := {"no": 0.58, "palm": 0.72, "staff": 0.85, "ram": 0.9, "tunnel": 0.94, "stone": 0.54, "horns": 1.08, "wave": 0.76, "fire": 0.5, "wolf": 0.58, "leap": 1.03, "wall": 0.85, "giant": 1.1}
const KNOCKS := {"no": 8, "palm": 34, "staff": 20, "ram": 24, "tunnel": 22, "stone": 6, "horns": 32, "wave": 22, "fire": 18, "wolf": 10, "leap": 22, "wall": 26, "giant": 6}
const TURNS := [["staff", "hurl", "own", "no", "hurl", "own"], ["hurl", "staff", "own", "no", "hurl", "own"], ["no", "hurl", "staff", "own", "hurl", "own"], ["hurl", "staff", "own", "no", "hurl", "own"],
	["no", "hurl", "staff", "own", "hurl", "own"]]     # each of them, in turn; "hurl": he only comes closer, and the others hurl it
const RESTS := [300, 220]                              # ms
const PACE := 54.0                                     # px a second: he walks;
const STRIDE := 72.0                                   # and further off he makes haste
const LOOP := 5.4                                      # px: a drawing of it
const FANS := {"staff_up": [104.0, 80.0, 20.0, 0.34], "back_up": [104.0, 80.0, 20.0, 0.3], "no_up": [196.0, 29.0, 0.0, 0.32], "no_more": [196.0, 29.0, 0.0, 0.32]}
	# his staff, there and back, and his NO: px over the ground, degrees to either side, px that he steps into it, and for so much of its time it turns with Lio
const NEAR := [62.0, 118.0]                            # px: so close he strikes, or says it
const RAM := 74.0                                      # px: and with its butt he strikes the ground
const SHOUTS := [2, 3]                                 # so many times on end he says it;
const VOLLEYS := [2, 3]                                # and so many times the others hurl it,
const HEEL := [1100, 930]                              # ms: and every so often two of them come down at his heels
const OPEN := 1.35                                     # so much a blow does while he is moved
const ON := 0.03                                       # so much of it an ON is worth,
const NOON := 0.05
const OWN_WORD := 0.045                                # his own word, turned round,
const LAST_LETTER := 0.065                             # and the king's
const DAZE := [1950, 1750]                             # ms
const NOON_MS := 3000
const ROOM := Rect2(Stage.LEFT + 14, 114, Stage.BROAD - 28, 174)       # where they walk
const TOP := 116.0
const ROW := [260.0, -20.0, 36.0, 148.0, 92.0, 204.0]  # how they stand at first, across the road and beyond it; the elf has the gap before him
const ROW_Y := 124.0
const GAP := Vector2(178, 230)                         # from there to there nobody says no
const TIMES := 3                                       # rows of it
const DIGS := [4, 5]                                   # (the first time, and from then on)
const MOUND := 150.0                                   # px a second
const CAVES := 0.42                                    # of his knocking: then his tunnel falls in
const CHARGES := [4, 5]
const FAST := 330.0                                    # px a second
const HORNS := 34.0                                    # px to either side
const HITS := 62.0                                     # px: so far the ground breaks up where he runs against the edge of it,
const FLYING := 5                                      # and so many stones fly
const STONES := [7, 9]
const POOL := Vector2(264, 142)                        # there is light before the dwarf's chair,
const POOL_R := 43.0                                   # px
const REEDS := [Vector2(-146, 162), Vector2(-77, 238), Vector2(-6, 142), Vector2(49, 276), Vector2(156, 190), Vector2(220, 268), Vector2(288, 156), Vector2(362, 230)]
const SURGES := [3, 4]                                 # so many times it comes from both sides
const STILL_STAND := 6                                 # of them
const ENDS := [120.0, 284.0]                           # of the land, for him who draws a line across it:
const FIRE := [174.0, 230.0]                           # there, if Lio is below it, or above;
const CLOSER := 24.0                                   # px: and each time so much closer
const PACKS := [2, 3]                                  # so often he howls
const AFTER := 910                                     # ms: and some of them come late
const CLOSE := 56.0                                    # px: whoever is as close to the middle of it as this tempts him
const LEAP := 74.0                                     # px
const MANY := [2, 3]                                   # walls, one after another:
const NEXT := 212.0                                    # as soon as one is that far down;
const ALONE := 620                                     # ms: and whoever is still with him behind them gets his hand
const COMPANY := 48.0                                  # px
const YOUNG := Vector2(120, 126)                       # there he stands, who said nothing,
const BEFORE := Vector2(120, 156)                      # and here he who says it now
const STAMPS := 1820                                   # ms
const OLD := [52.0, 74.0]                              # px a second: he walks; he knows where to
const T := [250, 1150, 1750, 2700, 3900, 5700, 6500, 8700]      # ms, at the end: the last NO; YES; its letters turn round; he gets up; lanterns; goodbye; the dome opens; it is over
const STEP_MS := 83                                    # a drawing

var ground := Council.Ground.new()
var dome := Council.picture("dome", Vector2i(240, 100), Vector2i.ZERO)
var pool := Council.picture("light", Vector2i(128, 84), Vector2i(64, 42))
var seats: Array[Council.Seat] = []
var kerbs: Array[Council.Kerb] = []
var figures: Array[Council.Figure] = []
var who := DWARF
var turn_i := 0
var open_until := 0
var pair_i := 0
var volleys := 0                                       # of them are still to come
var heckles_at := 0
var said := false                                      # his own word;
var agains := 0                                        # so often he has said it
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
var cave: Council.Cave
var inside: Hero
var trail := 0.0                                       # px: so far the ground is torn up behind him
var surge: Council.Surge
var surges := 0
var border: Council.Border
var his_side := 1                                      # Lio's: below it, or above it
var near_for := 0.0
var howls := 0
var called := false                                    # he has howled since he drew it
var then_at := 0
var late: Array = []                                   # [when, way]: some of them come late
var given_up := false                                  # nobody has tempted him: he comes all the same
var walls: Array = []
var fallen := 0
var ordered := 0
var old: Council.Old
var slabs: Array = []
var stamps_at := 0
var stamped := 0
var says_nothing_at := 0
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
	marker.top = Council.END
	pool.z_index = -5
	pool.position = POOL
	pool.visible = false
	dome.z_index = -9
	dome.visible = false
	for n: Node in [ground, dome, pool, Rampart.Reds.new()]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([Stage.LEFT, 0, Stage.BROAD, Council.END])                   # the step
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


func often(list: Array) -> int:
	## The first time he says his own word; and from then on.
	return list[clampi(agains - 1, 0, list.size() - 1)]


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
	return global_position + Vector2(0, -74)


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
		if much > 5:                                   # (hardly anything was left of his sixth)
			FX.number(get_parent(), (told_at() + Vector2(0, -30)).round(), much, true)
	if hp <= least(who):
		_sinks()


func moved(part: float, ms := 0) -> void:
	## Light has got to him.
	if not up_():
		return
	if attack != "own" and state in ["staff_up", "no_up"] or state == "stalk" and attack != "hurl":            # (that blow he still owes him)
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
	## N-O-O-N. For as long as it lasts there is no darkness on this land.
	ground.noon(at, NOON_MS)
	Game.shake(6, 340)
	_calls_off(["surges", "tides", "wolves", "heckles"])
	moved(NOON if how != "" else LAST_LETTER, NOON_MS)


# ---- how it goes on

func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(named(OWN[next][2]))
	if FANS.has(next) or next in ["ram_up", "crouch"]:
		marker.visible = false                         # (he shows anew where it goes)


func _rest(ms: int) -> void:
	marker.visible = false
	state = "rest"
	state_at = Game.now() + ms
	play(named("idle"))


func all_of(kind: String) -> Array:
	return get_tree().get_nodes_in_group(kind).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())


func _calls_off(kinds: Array) -> void:
	for kind: String in kinds:
		for n: Node in all_of(kind):
			if not n.is_queued_for_deletion():         # (a surge takes its two waves with it)
				n.calls_off()


func _off() -> void:
	## Whatever is on its way comes to nothing.
	marker.visible = false
	marker.tone = Marker.RED
	volleys = 0
	late.clear()
	_calls_off(["rows", "hurls", "heckles", "surges", "tides", "wolves", "walls", "stones", "caves"])
	for s: Council.Shaft in all_of("shafts"):
		s.goes()
	for r: Council.Reed in all_of("reeds"):
		r.goes()
	if is_instance_valid(border):
		border.goes()
	if is_instance_valid(mound):
		mound.queue_free()
	mound = null
	cave = null
	surge = null
	walls.clear()
	pool.visible = false
	_comes_out()


func _next(hero: Hero) -> void:
	if who == ELF:
		return
	rest_ms = RESTS[half()]
	if attack == "own":                                # that was it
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


func _begins(hero: Hero) -> void:
	times = 0
	howls = 0
	heckles_at = Game.now() + 600
	if attack != "own":
		_enter("stalk")
		stands_still = false
		if attack == "hurl":
			volleys = int(VOLLEYS[half()]) - 1
			_hurl()
		return
	agains += 1
	match who:
		DWARF:
			says(WORDS[who], over_him(), 800)
			_enter("dig")
		ORC:
			says(WORDS[who], over_him(), 800)
			pool.visible = true
			_enter("horns")
		QUEEN, KING:
			_goes(Vector2(clampf(global_position.x, 60.0, 180.0), TOP), "goes_up")
			_hurl()
		CHIEF:
			says(WORDS[who], over_him(), 800)
			his_side = -1 if hero.global_position.y < 200.0 else 1
			_goes(Vector2(clampf(hero.global_position.x, ROOM.position.x + 20.0, ROOM.end.x - 20.0), ENDS[0 if his_side > 0 else 1]), "hops")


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
	if up_() and state != "dazed":
		for l: Council.Light in get_tree().get_nodes_in_group("lamps"):
			if l.holds(global_position):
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
			if global_position.distance_to(goal) >= 2.0 and ms <= 1900:
				_walks_to(goal, STRIDE)
			elif all_of("rows").all(func(r: Council.Rows) -> bool: return r.goes_by()):
				_rest(100)
			else:
				_face(to)
				play(named("idle"))
		"stalk":
			_stalks(to, over)
		"staff_up", "back_up", "no_up", "no_more":
			_heckles(1.3)
			_aims(to, k)
			if over:
				from = global_position
				_enter({"staff_up": "staff", "back_up": "back"}.get(state, "no"))
		"staff", "back":
			global_position = from.lerp(marker.position, clampf(ms / float(STEP_MS), 0.0, 1.0)).round()
			_strikes(ms, hero, "staff")
			if over:                                   # there, and back
				_enter("back_up" if state == "staff" else "ram_up")
		"ram_up":
			_heckles(1.3)
			if not marker.visible:
				marker.mark(global_position, RAM)
				marker.tone = Marker.RED
			marker.progress = k
			if over:
				_enter("ram")
		"ram":
			if not struck:                             # and with its butt he strikes the ground
				struck = true
				marker.land()
				Council.quake(self, marker.position)
				if marker.holds(hero.global_position):
					hurts(hero, "ram", global_position)
			if over:
				_rest(rest_ms)
		"no":
			_strikes(ms, hero, "palm")
			if over:
				times += 1
				if times < int(SHOUTS[half()]):
					_enter("no_more")
				elif attack == "own":                  # and he goes on with his walls
					_enter("stands")
				else:
					_rest(rest_ms)
		"dazed":
			if t >= open_until:
				_rest(190)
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
		"horns", "again", "charge", "skids":
			_dwarves(ms, k, over, hero)
		"goes_up":
			if global_position.distance_to(goal) >= 2.0 and not over:
				_walks_to(goal, STRIDE)
			elif all_of("hurls").is_empty():
				aim = 2
				says(WORDS[who], over_him(), 1000)
				_enter("tide" if who == QUEEN else "decree")
			else:
				aim = 2
				play(named("idle"))
		"tide":
			_marsh(ms, over, hero)
		"hops", "draws", "keeps", "howl", "crouch", "leap", "lands":
			_treaty(ms, k, over, hero)
		"decree", "stands":
			_no_one(ms, over, hero)
		"still":
			aim = 2
		"stamp":
			if over:
				_enter("still")
		"ends":
			_ends_so(ms)


func _walks_to(there: Vector2, pace: float) -> void:
	velocity = global_position.direction_to(there) * minf(pace, global_position.distance_to(there) * 60.0)
	walked += pace / 60.0
	_face(velocity)
	play(named("walk"))


func _stalks(to: Vector2, over: bool) -> void:
	var far := Lesson.far(Vector2.ZERO, to)
	stands_still = far < 26.0 or (stands_still and far < 34.0)
	if stands_still:
		play(named("idle"))
	else:
		_walks_to((global_position + to).clamp(ROOM.position, ROOM.end), STRIDE if far > 76.0 else PACE)
	_face(to / Vector2(1, Lesson.FLAT))
	if attack == "hurl":                               # they are shouting: he only comes closer
		if all_of("hurls").is_empty():
			if volleys > 0:
				volleys -= 1
				_hurl()
			else:
				_rest(140)
		return
	_heckles()
	if attack == "staff" and far <= NEAR[0]:
		_enter("staff_up")
	elif attack == "no" and far <= NEAR[1] or over:
		_enter("no_up")


func _aims(to: Vector2, k: float) -> void:
	## A red fan that goes round with him, and then it stays.
	var f: Array = FANS[state]
	if k < float(f[3]) or not marker.visible:
		way = (to / Vector2(1, Lesson.FLAT)).normalized() if Lesson.far(Vector2.ZERO, to) > 2.0 else Vector2.DOWN
		_face(way)
		var at := (global_position + way * Vector2(1, Lesson.FLAT) * float(f[2])).clamp(ROOM.position, ROOM.end)
		marker.fan(at, f[0], way * Vector2(1, Lesson.FLAT), deg_to_rad(f[1]))
		marker.tone = Marker.RED
	marker.progress = k


func _strikes(ms: int, hero: Hero, move: String) -> void:
	if struck or ms < STEP_MS:
		return
	struck = true
	marker.land()
	Game.shake(4, 200)
	if marker.holds(hero.global_position):
		hurts(hero, move, global_position)
	var ahead := way.angle()
	if move == "staff":                                # wherever his staff goes by, it says NO
		var wide := deg_to_rad(float(FANS["staff_up"][1])) * 0.95
		for q: Array in [[40.0, 3], [69.0, 5], [96.0, 7]]:
			for i: int in q[1]:
				var on := (i + 0.5) / float(q[1])
				Council.Sprout.up(get_parent(), marker.position + Lesson.toward(ahead + wide * (2.0 * on - 1.0)) * float(q[0]), int(110 * (1.0 - on if state == "back" else on)))
		return
	var fan := deg_to_rad(float(FANS["no_up"][1])) * 0.84
	for q: Array in [[24.0, 1], [62.0, 2], [100.0, 3], [138.0, 4], [172.0, 5]]:           # it is said to his face
		for i: int in q[1]:
			var goes := Lesson.toward(ahead + (fan * (2.0 * i / (q[1] - 1) - 1.0) if q[1] > 1 else 0.0))
			var there: Vector2 = marker.position + goes * (float(q[0]) + 24.0)
			if Council.on_land(there, -6.0):
				var w := Council.Word.flies(get_parent(), "NO", marker.position + goes * float(q[0]), there, 160 + int(q[0] * 0.34))
				w.from_high = 32.0
				w.to_high = 10.0
				w.arc = 0.0
				w.ends = 14.0
				w.bits = 2


# ---- what the others hurl

func sitting(left: bool, lit: bool) -> Array:
	return seats.filter(func(s: Council.Seat) -> bool: return s.does != Council.Seat.EMPTY and s.lit == lit and s.who != ELF and (s.position.x < Stage.MIDDLE) == left)


func who_say_no() -> Array:
	return seats.filter(func(s: Council.Seat) -> bool: return s.does != Council.Seat.EMPTY and not s.lit and s.who != ELF)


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
	if two.is_empty():
		return
	var rest := who_say_no()
	Council.Pair.hurled(self, two, rest if not rest.is_empty() else [self])
	if pair_i == 2 and who in [DWARF, QUEEN] and get_tree().get_nodes_in_group("words").is_empty():
		says(WORDS[ELF], Council.SEATS[ELF] + Vector2(-14, -74), 700)                 # (he only sits there)


func _heckles(slower := 1.0) -> void:
	## While one of them does something, the others go on: two at a time, one at Lio's heels.
	var those := who_say_no()
	if Game.now() < heckles_at or those.is_empty() or not all_of("rows").is_empty():
		return
	heckles_at = Game.now() + int(HEEL[half()] * slower)
	var one: Council.Seat = those.pick_random()
	those.erase(one)
	Council.Heckle.says(self, one)
	if not those.is_empty():
		Council.Heckle.says(self, those.pick_random(), randf() * TAU)


# ---- how it begins

func _waits(ms: int, hero: Hero, over: bool) -> void:
	for q: Array in [[300, "look", hero.global_position + Vector2(0, -58)], [1700, "lot", hero.global_position + Vector2(0, -58)], [3150, "no", Vector2(120, 26)]]:
		if ms >= int(q[0]) and not told.has(q[1]):
			told[q[1]] = true
			says(SAID[q[1]], q[2], 700, q[1] != "no")
			if q[1] == "no":                           # one after the other they turn round, all but one
				for f in figures:
					if f.who != ELF:
						f.turns_at = Game.now() + [330, 0, 90, 250, 170, 0][f.who]
				told["turns"] = Game.now() + 420
				Council.Rows.come(self, GAP, TIMES)    # and before him there is a gap
	if told.has("turns") and Game.now() >= int(told["turns"]):
		dir = [6, 7, 0, 1, 2][mini(4, (Game.now() - int(told["turns"])) / STEP_MS)]
		aim = dir
	if over:
		for f in figures:
			if is_instance_valid(f) and f.goes_at < 0:
				f.goes_at = Game.now()
		add_to_group("foe")
		_rest(200)


func _all_say_no(hero: Hero) -> void:
	## Somebody has got up and gone to the light: and those who are left say it all together.
	var d := (36.0 + randf() * 44.0) * (1.0 if randf() < 0.5 else -1.0)
	var x := hero.global_position.x + d
	if x < Stage.LEFT + 40.0 or x > Stage.RIGHT - 40.0:
		x = hero.global_position.x - d
	x = roundf(x / 2.0) * 2.0
	says(SAID["no"], Vector2(120, 26), 600)
	Council.Rows.come(self, Vector2(x - 26.0, x + 26.0), mini(3, who_say_no().size() + 1))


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
	var side := 1.0 if global_position.x < Stage.MIDDLE else -1.0
	var there := Council.on_the_road(global_position + Vector2(27.0 * side, 9.0), 16.0)
	friend = Lesson.Friend.comes(get_parent(), ANSWERS[who][0], Vector2(there.x + 14.0 * side, 324), there, 1 if side > 0.0 else 2)
	friend.fast = 300.0


func _kneels(ms: int) -> void:
	if answered < 0:
		if ms >= 420 and (friend.position == friend.goal or ms > 1200):
			answered = Game.now()
			says(ANSWERS[who][1], over_him() + Vector2(0, 24), 1000, true)               # (where he has said his)
	elif Game.now() - answered >= 440:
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
	agains = 0
	walked = 0.0
	var s := seats[who]
	s.does = Council.Seat.EMPTY
	Council.Chip.puff(get_parent(), s.position)
	sprite.visible = true
	shadow.visible = true
	if who == ELF:
		_says_nothing()
		return
	var hero := Lesson.hero_of(self)
	global_position = Vector2(s.position.x, ROOM.position.y)
	aim = 0 if s.position.x < Stage.MIDDLE else 4
	dir = aim
	goal = Vector2(s.position.x + (Stage.MIDDLE - s.position.x) * 0.24, 138.0).round()
	add_to_group("foe")
	_enter("comes")
	if hero:
		_all_say_no(hero)


# ---- Tunnels

func _below(is_: bool) -> void:
	sprite.visible = not is_
	shadow.visible = not is_
	if is_:
		remove_from_group("foe")
	else:
		add_to_group("foe")


func _tunnels(ms: int, k: float, over: bool, hero: Hero) -> void:
	if state != "meets":
		_heckles()
	match state:
		"dig":
			if not struck and ms >= 160:
				struck = true
				if times == 0:
					shaft = Council.Shaft.opens(get_parent(), global_position)
			if over:
				_below(true)
				if times == 0:                         # that one he pulls shut behind him
					shaft.goes()
				times += 1
				mound = Council.Mound.runs(get_parent(), global_position)
				cave = Council.Cave.digs(self)
				_enter("under")
		"under":
			_light_below(ms > 170)
			if _goes_in(hero):
				return
			var to := hero.global_position - mound.position
			if to.length() > 4.0:                      # (far off he makes haste)
				mound.position += to.normalized() * minf((MOUND if to.length() < 150.0 else MOUND * 1.5) / 60.0, to.length())
			if is_instance_valid(cave):
				cave.goes(mound.position)
			if int(ms / 90.0) != int((ms - 16) / 90.0):          # the ground is broken wherever he has been
				Council.Chip.puff(get_parent(), mound.position + Vector2(0, 2))
				Council.Chip.burst(get_parent(), mound.position, 4.0, 1, 22.0)
				Council.cracks(get_parent(), mound.position)
			if ms > 320 and to.length() < 8.0 or over:
				mound.position = Council.on_the_road(mound.position, 18.0).round()
				marker.mark(mound.position, Council.QUAKE)
				marker.tone = Marker.RED
				_enter("knocks")
				if is_instance_valid(cave):
					cave.falls = Game.now() + int(_long("knocks") * CAVES)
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
				shaft = Council.Shaft.opens(get_parent(), global_position + Vector2(0, -2))
				Council.quake(self, global_position, often(STONES))
				if marker.holds(hero.global_position):
					hurts(hero, "tunnel", global_position)
			if over:
				_enter("looks")
		"looks":
			_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
			if over:
				if times >= often(DIGS):
					for s: Council.Shaft in all_of("shafts"):
						s.goes()
					_rest(rest_ms)
				else:
					_enter("dig")
		"meets":
			if ms < 300 and ms / 100 != (ms - 16) / 100:
				Council.Chip.puff(get_parent(), shaft.position + Vector2(randf_range(-20, 20), randf_range(-6, 10)))
				Game.shake(2, 100)
			if over:
				var side := 1.0 if shaft.position.x < Stage.MIDDLE else -1.0
				_below(false)
				global_position = Council.on_the_road(shaft.position + Vector2(30.0 * side, 2.0), 18.0)
				aim = 4 if side > 0.0 else 0
				dir = aim
				var his := Council.on_the_road(shaft.position + Vector2(-16.0 * side, 8.0), 14.0)
				_comes_out()
				hero.global_position = his
				hero.dir = 0 if side > 0.0 else 4
				Council.Chip.burst(get_parent(), shaft.position, 6.0, 9, 34.0)
				says(SAID["room"], hero.global_position + Vector2(0, -58), 900, true)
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
			_calls_off(["heckles", "caves"])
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
	## From there on that way (in the picture), as far as the land goes.
	var far := INF
	for q: Array in [[along.x, ROOM.position.x - at.x, ROOM.end.x - at.x], [along.y, ROOM.position.y - at.y, ROOM.end.y - at.y]]:
		if absf(q[0]) > 0.001:
			far = minf(far, maxf(0.0, (q[2] if q[0] > 0.0 else q[1]) / q[0]))
	return at + along * far


func _runs_to(at: Vector2, his: Vector2) -> Vector2:
	## Through Lio, to the edge of the land. With the edge right behind Lio he runs along it; and if that is the short way, then back across the land.
	var to := (his - at).normalized() if his.distance_to(at) > 3.0 else Vector2.DOWN
	var side := Vector2(-1.0 if to.x < 0.0 else 1.0, 0)
	var down := Vector2(0, -1.0 if to.y < 0.0 else 1.0)
	var ways: Array = [to]
	ways.append_array([down, -down, -side] if absf(to.x) > absf(to.y) else [side, -side, -down])
	for w: Vector2 in ways:
		if _through(at, w).distance_to(at) >= 70.0:
			return _through(at, w).round()
	return _through(at, to).round()


func _dwarves(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"horns", "again":
			pool.visible = times > 0 or ms / 110 % 2 == 0 or k > 0.6           # over here
			if not struck:
				struck = true
				marker.visible = false
				if times == 0:
					says(SAID["here"], Vector2(Council.SEATS[DWARF].x, 26), 900, true)
			if k < 0.32 or not marker.visible:         # it follows him, and then it doesn't
				from = global_position
				goal = _runs_to(from, hero.global_position)
				_face(goal - from)
				marker.mark(from, HORNS, goal - from)
				marker.head = HITS
				marker.tone = Marker.RED
			marker.progress = k
			if over:
				marker.land()
				times += 1
				trail = 0.0
				_enter("charge")
		"charge":
			var far := maxf(1.0, from.distance_to(goal))
			var on := minf(far, FAST * ms / 1000.0)
			var along := ((goal - from) / Vector2(1, Lesson.FLAT)).normalized()
			global_position = from.lerp(goal, on / far).round()
			while trail + 24.0 <= on:                  # to both sides of him it is torn up
				trail += 24.0
				Council.crash(get_parent(), from.lerp(goal, trail / far) + along.orthogonal() * Vector2(1, Lesson.FLAT) * (15.0 if roundi(trail / 24.0) % 2 == 0 else -15.0))
			var off := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
			if not struck and absf(off.dot(along) - 4.0) <= 18.0 and absf(off.cross(along)) <= HORNS and hurts(hero, "horns", global_position - along * Vector2(1, Lesson.FLAT) * 6.0):
				struck = true
			if seats[DWARF].lit and Lesson.far(global_position, POOL) <= POOL_R and Lesson.far(from, POOL) > POOL_R:          # (he has to run into it)
				Council.Stand.up(get_parent(), "ON", global_position + Vector2(-44, 0), 62.0)           # (beside him: over his head stands how much it was)
				says(SAID["hard"], Vector2(Council.SEATS[DWARF].x, 26), 1100, true)
				moved(OWN_WORD)
				return
			if on >= far:                              # there he runs against the edge of it, and the ground breaks up
				Council.quake(self, global_position, FLYING)
				if not struck and Lesson.far(goal, hero.global_position) <= HITS:
					hurts(hero, "horns", global_position)
				_enter("skids")
		"skids":
			_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
			if over:
				if times >= often(CHARGES):
					pool.visible = false
					_rest(rest_ms)
				else:
					_enter("again")


# ---- Marsh

func _marsh(ms: int, over: bool, hero: Hero) -> void:
	aim = 2
	ground.flood = clampf(ms / 700.0, 0.0, 1.0)
	if not struck:
		if ms >= 380:
			struck = true
			surges = 0
			surge = null
			for p: Vector2 in REEDS:
				Council.Reed.grows(get_parent(), p)
		return
	var goes := is_instance_valid(surge) and not surge.over()
	if surges < often(SURGES):                         # and the next one sets out before these two have met
		if ms > 640 and (not goes or Game.now() >= surge.meets - 550):
			surges += 1
			var d := (34.0 + randf() * 54.0) * (1.0 if randf() < 0.5 else -1.0)                         # a few steps from him
			var x := hero.global_position.x + d
			if x < Stage.LEFT + 130.0 or x > Stage.RIGHT - 130.0:
				x = hero.global_position.x - d
			surge = Council.Surge.comes(self, clampf(x, Stage.LEFT + 130.0, Stage.RIGHT - 130.0))
		if not over:
			return
	elif goes and not over:
		return
	var those := standing()
	if those.size() >= STILL_STAND:                    # it is still there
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


func _draws_it(y: float) -> void:
	## That is as far as you go.
	if is_instance_valid(border):
		border.goes()
	border = Council.Border.drawn(self, y)
	near_for = 0.0
	called = false
	_enter("draws")


func _zone() -> Vector2:
	## So much of the land is Lio's: from there to there.
	return Vector2(border.position.y + Council.Border.HALF, 300.0) if his_side > 0 else Vector2(Council.END + 4.0, border.position.y - Council.Border.HALF)


func _packs(goes: int, hero: Hero) -> void:
	## They run at him, and beside him; and there is a place left where none of them runs.
	var zone := _zone()
	var high_ := Council.Pack.HALF
	var y := roundf(clampf(hero.global_position.y, zone.x + high_, zone.y - high_))
	Council.Pack.runs(self, y, goes)
	if zone.y - zone.x < 92.0:
		return
	var best := 0.0
	var most := -1.0
	var q := zone.x + high_
	while q <= zone.y - high_:
		if absf(q - y) >= 2.0 * high_:
			var a := minf(y, q)
			var b := maxf(y, q)
			var free_ := maxf(maxf(a - high_ - zone.x, b - a - 2.0 * high_), zone.y - b - high_)
			if free_ > most:
				most = free_
				best = q
		q += 3.0
	if most >= 20.0:
		Council.Pack.runs(self, best, -goes, 80)


func _treaty(ms: int, k: float, over: bool, hero: Hero) -> void:
	for q: Array in late.duplicate():                  # some of them come late
		if Game.now() >= int(q[0]):
			late.erase(q)
			if is_instance_valid(border) and border.burns():
				var zone := _zone()
				Council.Pack.runs(self, clampf(hero.global_position.y, zone.x + Council.Pack.HALF, zone.y - Council.Pack.HALF), q[1])
	match state:
		"hops":
			_jumps(clampf((k - 0.16) / 0.68, 0.0, 1.0), 34.0)
			if over:
				_face(hero.global_position - global_position)
				Council.Chip.puff(get_parent(), global_position)
				border = null
				given_up = false
				_draws_it(FIRE[0 if his_side > 0 else 1])
		"draws":
			_burns(hero)
			_face(hero.global_position - global_position)
			if over:
				then_at = Game.now() + 590
				_enter("keeps")
		"keeps":
			_heckles()
			_keeps(ms, hero)
		"howl":
			_burns(hero)
			if not struck and ms >= 300:
				struck = true
				howls += 1
				var goes := -1 if randf() < 0.5 else 1
				_packs(goes, hero)
				late.append([Game.now() + AFTER, goes])
			if over:
				near_for = 0.0
				called = true
				then_at = Game.now() + 1560
				_enter("keeps")
		"crouch":
			if not given_up:
				_burns(hero)
			if k < 0.4 or not marker.visible:
				goal = Council.on_the_road(hero.global_position, 18.0).round()
				marker.mark(goal, LEAP)
				marker.tone = Marker.RED
				_face(goal - global_position)
			marker.progress = k * 0.5
			if over:
				from = global_position
				_enter("leap")
		"leap":
			if not given_up:
				_burns(hero)
			marker.progress = 0.5 + k * 0.5
			_jumps(k, 46.0)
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


func _keeps(ms: int, hero: Hero) -> void:
	## On his side of it he walks to and fro, as Lio does on the other.
	var broken := _burns(hero)
	var x := clampf(hero.global_position.x, ROOM.position.x + 6.0, ROOM.end.x - 6.0) - global_position.x
	stands_still = absf(x) < 5.0 or (stands_still and absf(x) < 13.0)
	if not stands_still:
		velocity = Vector2(signf(x) * STRIDE, 0)
		walked += STRIDE / 60.0
	play(named("idle" if stands_still else "walk"))
	_face(hero.global_position - global_position if stands_still else velocity)
	var close := absf(hero.global_position.y - border.position.y) < CLOSE
	near_for = near_for + 1.0 / 60.0 if close else 0.0
	if broken or near_for > 0.45 and ms > 250:
		_enter("crouch")
	elif Game.now() >= then_at:
		if not called:
			_enter("howl")
		elif howls >= often(PACKS):                    # nobody has tempted him: then he comes all the same
			border.goes()
			given_up = true
			_enter("crouch")
		else:
			_draws_it(border.position.y + CLOSER * his_side)


func _lands(hero: Hero) -> void:
	var broken := not given_up and not _across(hero)   # he has come over to Lio: he has crossed it himself
	marker.land()
	var hit := marker.holds(hero.global_position) and hurts(hero, "leap", global_position)
	Council.quake(self, global_position, 0 if broken and not hit else often(STONES))
	if is_instance_valid(border):
		border.goes(true)
	if broken and not hit:
		moved(OWN_WORD)
	else:
		_enter("lands")


# ---- We Need No One

func _no_one(ms: int, over: bool, hero: Hero) -> void:
	aim = 2
	if state == "decree":
		if over:
			walls.clear()
			fallen = 0
			_enter("stands")
		return
	if not told.has("letter") and ms > 1200:
		told["letter"] = true
		says(SAID["letter"], Vector2(120, 262), 1300, true)
	walls = walls.filter(func(w: Variant) -> bool: return is_instance_valid(w) and not w.over)
	if ms > ALONE and not walls.is_empty() and walls.all(func(w: Council.Wall) -> bool: return w.stands() and hero.global_position.y < w.y - 6.0):
		times = int(SHOUTS[half()]) - 1                # he needs no one
		_enter("no_up")
		return
	if fallen < often(MANY):
		if walls.is_empty() or walls[-1].stands() and walls[-1].y >= NEXT:
			fallen += 1
			ordered = Game.now()
			walls.append(Council.Wall.comes(self, 142.0))
	elif walls.is_empty() or over:
		_calls_off(["walls"])
		walls.clear()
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
	stamped = 0
	slabs.clear()


func slab() -> Council.Slab:
	## The one that Ithiel has to look out for.
	for s: Variant in slabs:
		if is_instance_valid(s) and s.there():
			return s
	return null


func _goes_with_him(hero: Hero) -> void:
	## Old Ithiel goes up the road as long as somebody goes with him. He has been here every night for seventy years: he knows where it comes down, and where one can stand.
	if old == null:
		return
	if stamps_at < 0:
		if old.position != old.goal:
			return
		stamps_at = Game.now() + 1000
		says(SAID["company"], old.position + Vector2(0, -58), 1200, true)
		says_nothing_at = Game.now() + 1500
	var t := Game.now()
	var falls := slab()
	var near := Lesson.far(old.position, hero.global_position) <= COMPANY
	if falls:
		old.goal = falls.position + Vector2(Council.Slab.X[1], 0)
		old.fast = OLD[1]
	elif near:
		old.goal = Vector2(148, maxf(BEFORE.y + 22.0, old.position.y - 30.0)) if old.position.y > BEFORE.y + 24.0 else BEFORE
		old.fast = OLD[0]
	else:
		old.goal = old.position
	old.waits = not near and falls == null
	if t >= stamps_at and old.position.y > BEFORE.y + 26.0:
		stamps_at = t + STAMPS
		stamped += 1
		_enter("stamp")
		var y := roundf(clampf(old.position.y - (14.0 if near else 0.0), 178.0, 268.0))        # (alone he gets no further)
		slabs = [Council.Slab.falls(self, y)]
		if stamped > 1:
			slabs.append(Council.Slab.falls(self, y - 60.0 if y > 214.0 else y + 60.0))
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
	if old.position == BEFORE and falls == null:
		_ends()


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
		var s := Council.Slab.falls(self, 214.0, [[Council.Slab.X[0], 0], [Council.Slab.X[1], 1]])
		s.stays = true
		s.born -= Council.Slab.WARNS - 520
		slabs = [s]
	if ms >= T[1] and not told.has("yes"):
		told["yes"] = true
		says(ANSWERS[ELF][1], old.position + Vector2(26, -54), 1500, true)
	if ms >= T[2] and not told.has("on"):
		told["on"] = true
		slabs[0].turns()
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
		says(SAID["bye"], old.position + Vector2(0, -58), 1500, true)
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

func _frame(loop: bool) -> void:
	var f := _drawing(loop)                            # (it may be one of another action)
	_show(anim, f)


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if anim == named("walk"):
		return int(walked / LOOP) % 8
	match state:
		"charge":
			return ms / 76 % 6
		"tide":                                        # with every one of them she lifts it, and lets it go
			var w := Game.now() - surge.born if is_instance_valid(surge) else 1000000
			return 0 if ms < 160 else 1 if ms < 320 else 2 + ms / 170 % 2 if w < 470 else 4 if w < 600 else 5 if w < 1260 else 1 + ms / 250 % 2
		"stands":                                      # and for every wall he points anew
			return mini(3, (Game.now() - ordered) / 120)
		"ends":
			return _drawing_at_the_end(ms)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	var f: Variant = shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]
	if f is Array:
		play(named(f[0]))
		return f[1]
	return f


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
	return state in ["staff", "back", "ram", "no", "out", "charge", "leap", "ends", "waits"] or ending


func _end(_hero: Hero) -> void:
	pass
