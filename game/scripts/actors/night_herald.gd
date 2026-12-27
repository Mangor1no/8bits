class_name NightHerald
extends Boss
## The Night Herald (docs/script/arc-8-unite-the-lights.md, chapter 24; docs/characters/villains-and-bosses.md, 2). The black army lies before Wickhaven, and over it hangs a herald: nobody, in somebody else's arms, with a
## horn that is taller than he is. It has a cock's head: a cock that crows in the night means that somebody dies. What the fight is made of is in rampart.gd. The numbers are the preview page's, too (page/js/boss-data.js,
## combat-herald.js):
## The one rule: the army does what the horn says, and every order begins with FALL. Fall in: ladders all along the wall; fall to: all who stand in rank swing their spears round at once; fall on him: eight at a time come
## down, one on Lio and seven round him; fall like rain. Whoever strikes him while he blows breaks it off, and all that the army has heard is "fall", and it does: those behind the wall, those on it. He reels, and two whom
## Lio has helped come: one of them holds that stretch of the wall, with a fire and a flag, and throws burning brands over it, and there is no ladder there any more, and no arrow; the other fights at Lio's side: he fells
## whoever stands in rank, pushes ladders off, goes for the Herald as long as he is open, and behind him it is quiet, for a sound breaks at him. With every word a ring of sound runs out; one has to step through it.
## Now and then he blows from beyond the wall, over his army, where no blow reaches him: over a stretch that nobody holds. The more of them are held, the fewer such places he has.
## Between his orders he does something himself: The Keeper Falls, one blast after another, each with a hole in it, now left, now right, which bowl over his own men, too; The Gate Falls, again and again, and the last time it
## stays: whoever is in under it in time has him to himself, and who isn't hears a whole order; Night Falls, in the second half: three pieces of it come down like sheets, and one cuts oneself out. And one order he doesn't
## blow: when he has come to himself again he goes for Lio, FALL BACK, takes his horn by its thin end, and swings it like a club, there and back, and in the second half once more, all round.
## When all six stretches are held he is answered. No blow ends this fight: he says it once more, that it always falls, and it doesn't, and his horn bursts. And there was nobody in the robe.

## The states of what he does: ms in the first half and in the second, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [2300, 2300, "idle", []],
	"glides": [1, 1, "glide", []],
	"breath": [405, 340, "breath", [0, 1, 2, 3, 4, 5]],
	"words": [520, 440, "word", []],                   # each of them
	"heard": [332, 290, "word", [2, 3, 2, 3]],
	"lowers": [166, 166, "breath", [3, 1]],
	"broken": [498, 498, "broken", [0, 1, 2, 3, 4, 5]],
	"reel": [1, 1, "reel", []],
	"back_windup": [660, 575, "back_windup", [0, 1, 2, 3, 3, 3]],
	"again_windup": [470, 420, "back_windup", [1, 2, 3, 3]],
	"round_windup": [740, 675, "back_windup", [0, 1, 2, 3, 3, 3, 3]],
	"back": [498, 498, "back", [0, 1, 2, 3, 4, 5]],
	"round": [830, 830, "back", []],
	"level": [640, 540, "level", [0, 1, 2, 3, 3]],
	"blasts": [470, 405, "blast", []],                 # each of them
	"spent": [760, 675, "spent", []],
	"hand_up": [800, 690, "hand_up", [0, 1, 2, 3, 3, 3, 3]],
	"hand_again": [660, 590, "hand_up", [1, 2, 3, 3, 3]],
	"hand_down": [332, 332, "hand_down", [0, 1, 2, 3]],
	"shut_in": [2200, 1940, "spent", []],
	"night_up": [840, 725, "night_up", [0, 1, 2, 3, 3, 3]],
	"night_again": [590, 590, "night_up", [1, 2, 3, 3]],
	"night_down": [415, 415, "night_down", [0, 1, 2, 3, 4]],
	"ends": [10600, 10600, "glide", []],
}
const STEP_MS := 83                                    # a drawing
const ORDERS := {"in": ["FALL", "IN"], "to": ["FALL", "TO"], "rain": ["FALL", "LIKE", "RAIN"], "him": ["FALL", "ON", "HIM"], "keeper": ["THE", "KEEPER", "FALLS"], "gate": ["THE GATE", "FALLS"], "night": ["NIGHT", "FALLS"],
	"back": ["FALL", "BACK"], "last": ["IT", "ALWAYS", "FALLS"]}
const TURNS := [["in!", "to", "gate", "him", "in", "keeper", "rain!", "to", "back", "in", "him"],
	["night", "in!", "to", "rain", "gate", "him", "keeper", "in", "to!", "back", "rain", "night", "him", "keeper"]]          # in turn, in the first half and in the second; "!": from beyond the wall
const BEHIND := ["rain", "to", "him"]                  # and what he blows behind the gate
const HARM := {"ring": 0.45, "wave": 0.75, "rain": 0.67, "leap": 0.62, "spear": 0.62, "gate": 1.1, "back": 0.85, "round": 0.98, "push": 0.0}
const KNOCKS := {"ring": 26, "wave": 20, "rain": 4, "leap": 8, "spear": 11, "gate": 10, "back": 36, "round": 40, "push": 34}
const OPEN := {"broken": 1.35, "reel": 1.35, "spent": 1.25, "shut_in": 1.35}       # so much a blow does then
const HP := 1500
const LEAST := 1                                       # no blow takes the last of them
const BROKEN := 0.035                                  # so much of it each order costs him that he can't finish,
const THEIRS := 0.0035                                 # and so much a blow of one of the six
const RESTS := [355, 255]                              # ms
const AFTER := {"to": 760, "rain": 1265, "him": 840}   # ms: he lets them do it
const LOOKS_ON := {"in": 840, "to": 590, "rain": 1095, "him": 590}                 # and out there he watches them
const REELS := [2020, 1520]                            # ms: broken off in the first word, or later
const LADDERS := [6, 8]                                # at once
const CLIMB := [4, 5]                                  # up each
const MOST := [34, 48]                                 # of them on the wall
const VOLLEYS := [[5, 600, 606], [8, 490, 498]]        # so many, ms of warning, ms from one to the next
const WAVES := [[3, 800, 522], [4, 675, 438]]          # Fall On Him: how many times eight, ms of warning, ms from one to the next
const SPEARS := [[2, 605], [3, 505]]                   # Fall To: how many times, and ms of warning
const BLASTS := [5, 7]
const WIDE := 75.0                                     # degrees: a blast, to either side
const GATE_AT := 178.0                                 # where the last one comes down,
const GATES := [2, 3]                                  # the last of so many,
const TEETH := 30.0                                    # px: to either side of that
const SWINGS := 104.0                                  # px, over the ground: so far his horn reaches, the cock's beak first,
const ROUND := [96.0, 80.0]                            # degrees: and so far round, to either side, there and back;
const BY := 42.0                                       # and so near he comes for that
const PIECES := 3                                      # of the night
const COVERED := 3300                                  # ms: so long it lies there with him under it
const CUTS := 3                                        # blows, and he is out
const CREEPS := 34.0                                   # px a second, under it
const ROOM := Rect2(Stage.LEFT + 40, 138, Stage.BROAD - 80, 92)                              # where he hangs: one has to see his horn
const NEAR := Rect2(Stage.LEFT + 26, 120, Stage.BROAD - 52, 156)                             # and where he goes to strike
const BEGINS := Vector2(98, 117)                       # behind the wall, in a gap of it, and the black sun beside his head
const BEYOND := 142.0                                  # out there he calls: one sees his plumes, and all of his horn;
const OVERLOOKS := 118.0                               # and then he comes up, and looks over the parapet: one sees his mask
const OVER := 88.0                                     # px: so high he goes over the wall,
const CROSSES := [800, 700]                            # ms: and so long it takes
const BESIDE := Vector2(18, -52)                       # there the words stand that he doesn't blow over the wall: beside his chest, on bare stone
const T := [650, 3350, 4250, 6750, 8450, 10600]        # ms, at the end: he is there; he has said it; his horn has burst; he has asked; he has fallen; it is over

var wall := Rampart.Wall.new()
var bump := Rampart.picture("bump", Vector2i(30, 26), Vector2i(15, 22))
var rig := {}
var held: Array[bool] = [false, false, false, false, false, false]
var pairs: Array = []
var turn_i := 0
var behind_i := 0
var order: Rampart.Order
var word_i := -1
var again := 0                                         # which stroke, which gate, which piece of the night
var from := Vector2.ZERO
var goal := Vector2.ZERO
var then := ""
var long := 1
var to_right := true
var open_until := 0
var broken_i := 0
var gate: Rampart.Gate
var night: Rampart.Night
var inside: Hero                                       # he is under it
var covered_at := 0
var cuts := 0
var due: Array = []                                    # [when, ms of warning]: the next eight
var way := Vector2.RIGHT                               # over the ground: where he strikes, or blows
var at_ := Vector2.ZERO                                # and from where
var eighth := 0
var ending := false
var told := {}
var called_i := -1                                     # the last stretch he has called from
var beyond := false                                    # he is behind the wall
var out := false                                       # and there he goes
var crosses := false                                   # over it
var small := Actor.blob(17, 5)                         # his shadow, when he is up there
var broad: Texture2D


func _ready() -> void:
	super()
	high = 28.0
	farewell = "Six flags on one wall"
	rest_ms = RESTS[0]
	for p in Rampart.PICTURES:
		pages.append(Game.tex(Rampart.SHEET % p))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	for two: Array in Rampart.PAIRS:
		for who: String in two:
			pages.append(Game.tex(Rampart.who_is(who)["sheet"]))
	for a: String in info["rig"]:
		var row: Array[float] = []
		for n in String(info["rig"][a]).split(" "):
			row.append(float(n))
		rig[a] = row
	max_hp = HP
	hp = max_hp
	for c in get_children():                           # he hangs in the air: one gets close to him
		if c is CollisionShape2D:
			box = Vector2(20, 8)
			c.shape.size = box
	bump.visible = false
	var warm := Rampart.Sound.new()                    # both drawn once behind the closed screen: a shader first used in the fight halts it
	warm.it = self
	warm.fast = 1.0
	warm.most = 11.0
	warm.kind = true
	warm.position = Vector2(Stage.MIDDLE, 200)
	for n: Node in [wall, bump, warm, Rampart.Reds.new()]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([Stage.LEFT, 0, Stage.BROAD, Rampart.EDGE])                                  # the parapet, and the step before it
	broad = shadow.texture
	position = BEGINS
	_is_beyond(true)
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	remove_from_group("foe")


func _room() -> Rect2:
	return ROOM


func here() -> bool:
	return not dead and not ending and state_at >= 0 and state != "waits"


func is_open() -> bool:
	return here() and not beyond and not crosses and OPEN.has(state)


func half() -> int:
	return int(hp * 2 <= max_hp)


func _is_beyond(is_: bool) -> void:
	beyond = is_
	z_index = -8 if beyond else 0                      # behind the parapet, over the army
	shadow.visible = not beyond


func _long(name: String) -> int:
	return int(OWN[name][half()])


func all_held() -> bool:
	return not held.has(false)


func shut() -> bool:
	## There is a gate across the wall-walk.
	return is_instance_valid(gate) and gate.shuts()


# ---- where his beak is

func bell(act := "", f := -1) -> Vector2:
	return global_position + seen(_part(0, act, f), dir)


func _part(which: int, act := "", f := -1) -> Vector3:
	## In his own frame (forward, to his right, up): 0 the cock's beak, 1 the middle of his head.
	var row: Array = rig[act if act != "" else String(up[0]) if up else "idle"]
	var i := clampi(f if f >= 0 else int(up[2]) if up else 0, 0, row.size() / 6 - 1) * 6 + which * 3
	return Vector3(row[i], row[i + 1], row[i + 2])


static func seen(p: Vector3, d: int) -> Vector2:
	## And in the picture, from where he hangs, as he faces that way (art/src/handdrawn/herald/skeleton.py).
	var a := -d * PI / 4.0
	return Vector2(p.x * cos(a) + p.y * sin(a), -(p.z + FLAT * (p.x * sin(a) - p.y * cos(a))))


# ---- blows

func told_at() -> Vector2:
	return global_position + Vector2(0, -78)           # (over his plumes: on his mask a number is a pair of eyes)


func strikes(move: String, is_in: Callable, at: Vector2) -> bool:
	## All who are there: Lio, and those who fight beside him.
	if ending:
		return false
	for f: Rampart.Fighter in get_tree().get_nodes_in_group("fighters"):
		if is_in.call(f.position):
			f.thrown(at)
	var hero := Lesson.hero_of(self)
	return hero != null and is_in.call(hero.global_position) and hurts(hero, move, at)


func hurts(hero: Hero, move: String, at: Vector2) -> bool:
	if hero.dead or Game.now() < hero.safe_until or dead:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = KNOCKS[move]
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	if float(HARM[move]) == 0.0 or ending:             # it only throws him back
		hero.kb_dir = (hero.global_position - at).normalized()
		hero.kb_px = KNOCKS[move]
		hero.kb_from = Game.now()
		hero.kb_done = 0.0
		return true
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	if hero == inside:                                 # (under there nothing throws him anywhere)
		hero.kb_px = 0
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here() or beyond or crosses:
		return
	var room := hp - LEAST
	super(clampi(roundi(dmg * float(OPEN.get(state, 1.0))), 0 if room <= 0 else 1, maxi(0, room)), at, tier, stun_ms)
	if state == "words":
		_breaks_off()


func struck_by(f: Rampart.Fighter) -> void:
	## One of the six has met him.
	flash_until = Game.now() + 50
	_loses(THEIRS, global_position.lerp(f.position, 0.5) + Vector2(0, -34.0 - randf() * 24.0))


func _loses(part: float, at: Vector2) -> void:
	var much := mini(roundi(max_hp * part), hp - LEAST)
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), at.round(), much, true)


# ---- what is red now, and where it isn't (for those who fight beside Lio)

func dangers() -> Array:
	## [how much of its time is over, is it red there]
	var those := []
	for r: Rampart.Rain in get_tree().get_nodes_in_group("rain"):
		for w: Array in r.warned():
			var at: Array = w[1]
			those.append([w[0], func(p: Vector2) -> bool: return at.any(func(q: Vector2) -> bool: return absf(p.x - q.x) <= 37.0 and absf(p.y - q.y) <= 19.0)])
	for o: Rampart.Reds in get_tree().get_nodes_in_group("reds"):
		if o.visible and o.landed_at < 0:
			those.append([o.fill, o.holds])
	if marker.visible and marker.landed_at < 0 and state != "level":
		those.append([marker.progress, marker.holds])
	return those


static func red_at(p: Vector2, those: Array) -> bool:
	return those.any(func(d: Array) -> bool: return d[1].call(p))


func way_out(at: Vector2, those: Array) -> Vector2:
	## The nearest place where nothing comes down.
	for r: float in [10.0, 18.0, 27.0, 38.0, 50.0, 64.0, 80.0]:
		for i in 16:
			var p := at + Vector2.from_angle(i * PI / 8.0) * r
			if not Rect2(Stage.LEFT + 11, 101, Stage.BROAD - 22, 195).has_point(p) or shut() and (absf(p.y - gate.position.y) < 12.0 or (p.y < gate.position.y) != (at.y < gate.position.y)):
				continue
			if not red_at(p, those):
				return p
	return Vector2.INF


# ---- how it goes on

func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][2])


func _rest(ms: int) -> void:
	marker.visible = false
	state = "rest"
	state_at = Game.now() + ms
	play("idle")


func _off() -> void:
	## What he was about to do is off, and what they were about to do.
	marker.visible = false
	due.clear()
	for g in ["rain", "waves", "spears", "gates", "night", "sound"]:
		for n in get_tree().get_nodes_in_group(g):
			n.calls_off()
	_uncovers()


func men(does_: Array = Rampart.Soldier.READY) -> Array:
	return get_tree().get_nodes_in_group("soldiers").filter(func(s: Rampart.Soldier) -> bool: return s.does in does_ and not s.is_queued_for_deletion())


func open_ones() -> Array:
	return range(Rampart.MANY).filter(func(i: int) -> bool: return not held[i])


func _next(hero: Hero) -> void:
	rest_ms = RESTS[half()]
	if half() == 1 and not told.has("half"):           # the second half begins with the night
		told["half"] = true
		turn_i = 0
	var turns: Array = TURNS[half()]
	var said: String = turns[turn_i % turns.size()]
	turn_i += 1
	out = said.ends_with("!") and not all_held()       # (when they are all held, there is no place for him out there)
	attack = _can(said.trim_suffix("!"))
	_begins(hero)


func _can(what: String) -> String:
	## Whom should he tell to fall to, when nobody stands there? And where should they put their ladders, when there is no room, or it is all held?
	var many := men().size()
	if what == "to" and many < 6:
		return "him" if all_held() else "in"
	if what == "in" and (all_held() or many > int(MOST[half()]) - 6):
		return "him" if many < 6 else "to"
	return what


func _begins(hero: Hero) -> void:
	marker.visible = false
	order = null
	word_i = -1
	again = 0
	match attack:
		"keeper":
			_goes(_away_from(hero, 92.0), "level")
		"gate":
			_goes(Vector2(clampf(hero.global_position.x + (46.0 if hero.global_position.x < Stage.MIDDLE else -46.0), ROOM.position.x + 20.0, ROOM.end.x - 20.0), 140.0), "hand_up")
		"night":
			_goes(_away_from(hero, 78.0), "night_up")
		"back":
			_falls_back(hero)
		_:
			_goes(_place_to_call(hero), "breath", out)


func _place_to_call(hero: Hero) -> Vector2:
	## Over a stretch that nobody holds, not beside Lio, and not where he has just been.
	var best := 0
	var least := INF
	for i: int in open_ones() if not all_held() else range(Rampart.MANY):
		var bad := absf(absf(Rampart.x_of(i) - hero.global_position.x) - (60.0 if out else 104.0)) + randf() * 30.0 + (50.0 if i == called_i else 0.0)
		if bad < least:
			least = bad
			best = i
	called_i = best
	return Vector2(clampf(Rampart.x_of(best) + 20.0, Stage.LEFT + 34.0, Stage.RIGHT - 34.0), BEYOND) if out else Vector2(Rampart.x_of(best), 142.0 + randf() * 14.0)


func _away_from(hero: Hero, far: float) -> Vector2:
	## He stays where he is if there is room between them.
	var now_ := Lesson.far(global_position, hero.global_position)
	if not beyond and now_ >= far and now_ < far + 60.0:
		return global_position
	var best := global_position
	var least := INF
	for i in 40:
		var p := ROOM.position + Vector2(randf(), randf()) * ROOM.size
		var bad := absf(Lesson.far(p, hero.global_position) - far - 20.0) + p.distance_to(global_position) * 0.12 + (40.0 if p.y > hero.global_position.y else 0.0)         # (and not before him: one wouldn't see him)
		if bad < least:
			least = bad
			best = p
	return best


func _goes(to: Vector2, then_: String, out_ := false) -> void:
	from = global_position
	out = out_
	crosses = beyond != out
	var room := NEAR if then_ == "back_windup" else ROOM
	goal = to.round() if out else to.clamp(room.position, room.end).round()
	then = then_
	to_right = goal.x < Lesson.hero_of(self).global_position.x
	if not crosses and from.distance_to(goal) < 7.0:
		_arrives()
		return
	long = int(220 + from.distance_to(goal) * (2.86 if half() == 0 else 2.44))
	if crosses:
		long = maxi(long, CROSSES[half()])
		remove_from_group("foe")
	_enter("glides")
	aim = Actor.dir8(goal - from)


func _lifts(k: float) -> void:
	## Over the wall: up, and as he is higher than it he is on its other side.
	var up__ := OVER * 4.0 * k * (1.0 - k)
	sprite.position.y = -roundf(up__)
	if k >= 0.5 and beyond != out:
		_is_beyond(out)
	shadow.texture = broad if up__ < 30.0 else small
	shadow.visible = not beyond and up__ < 66.0


func _arrives() -> void:
	if crosses:
		_lifts(1.0)
		crosses = false
	if not beyond and not ending:
		add_to_group("foe")
	at_ = global_position
	match then:
		"rest":
			_rest(rest_ms)
		"breath":
			aim = 7 if to_right else 5                 # his back to us, and his horn over the wall
			_enter("breath")
		_:
			_enter(then)
			if then in ["hand_up", "night_up", "back_windup"]:
				_speaks(ORDERS[attack])


func _speaks(words: Array) -> void:
	## What he does himself he says, too.
	order = Rampart.Order.of(get_parent(), words, global_position + BESIDE * Vector2(1 if to_right else -1, 1), to_right)
	order.says()


func _done() -> void:
	## He has said it.
	if is_instance_valid(order):
		order.goes()
	order = null


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	velocity = Vector2.ZERO
	match state:
		"waits":
			_waits(ms, over)
		"glides":
			k = clampf(float(ms) / long, 0.0, 1.0)
			global_position = from.lerp(goal, k * k * (3.0 - 2.0 * k)).round()
			if crosses:
				_lifts(k)
			if long - ms < 260:                        # he comes round before he is there
				if then == "breath":
					aim = 7 if to_right else 5
				else:
					_faces(hero)
			if k >= 1.0:
				_arrives()
		"breath":
			if over:
				word_i = -1
				order = null
				_enter("words")
		"words":
			_words(ms)
		"heard":
			if over:
				_enter("lowers")
		"lowers":
			if over:
				if is_instance_valid(gate):
					gate.lifts()
				_rest(LOOKS_ON[attack] if beyond else int(AFTER.get(attack, rest_ms)))
		"broken":
			if over:
				_enter("reel")
		"reel":
			if t >= open_until:
				_falls_back(hero)
		"back_windup":
			_aims_it(hero, k, 0.34, ROUND[0])
			if over:
				_enter("back")
				if is_instance_valid(order):
					order.says()
		"again_windup":
			_follows(k)
			_aims_it(hero, k, 0.3, ROUND[1])
			if over:
				_enter("back")
		"round_windup":                                # (it begins on his left hand, as we see him, and goes over the front)
			_follows(k)
			if not marker.visible:
				eighth = 0
				marker.mark(at_, SWINGS)
			marker.progress = k
			aim = 4
			if over:
				_enter("round")
		"back":
			if not struck and ms >= STEP_MS:
				struck = true
				_swings()
			if ms >= 4 * STEP_MS if again <= half() else over:
				_done()
				again += 1
				if again > 1 + half():
					_leaves(hero)
				else:
					_next_to(hero)
					_enter("again_windup" if again == 1 else "round_windup")
		"round":
			_goes_round(ms)
			if over:
				_leaves(hero)
		"level":
			if k < 0.8 or not marker.visible:          # it goes round to him, and then it stays
				_aims(hero)
				marker.fan(global_position, 84.0, way * Vector2(1, Lesson.FLAT), deg_to_rad(WIDE))
			marker.progress = k
			if over:
				marker.land()
				word_i = -1
				order = null
				_enter("blasts")
		"blasts":
			_blasts(hero, ms)
		"spent":
			if over:
				_rest(rest_ms)
		"hand_up", "hand_again":
			_teeth(hero, k)
			if over:
				if again > 0:
					_speaks(["FALLS"])
				elif is_instance_valid(order):
					order.says()
				_enter("hand_down")
		"hand_down":
			if not struck and ms >= STEP_MS:
				struck = true
				gate = Rampart.Gate.drops(self, marker.position.y, again >= int(GATES[half()]) - 1)
			if over and is_instance_valid(gate) and gate.fell >= 0 and t - gate.fell >= 60:
				_done()
				if gate.stays:
					_gate_stands(hero)
				else:
					again += 1
					_enter("hand_again")
		"shut_in":
			_faces(hero)
			if over:
				if is_instance_valid(gate):
					gate.lifts()
				_falls_back(hero)
		"night_up", "night_again":
			if ms < (_long(state) - 505 if again == 0 else 85) or not marker.visible:         # it follows him, and then it doesn't
				marker.mark((hero.global_position + hero.velocity.limit_length(76.0) * 0.1).clamp(Vector2(Stage.LEFT + 40, 128), Vector2(Stage.RIGHT - 40, 276)), Rampart.Night.HALF.x)
				marker.lean = Rampart.Night.HALF.y / Rampart.Night.HALF.x
			marker.progress = k
			_faces(hero)
			if over:
				if again > 0:
					_speaks(["FALLS"])
				elif is_instance_valid(order):
					order.says()
				_enter("night_down")
		"night_down":
			if not struck and ms >= STEP_MS:
				struck = true
				Rampart.Night.comes(self, marker.position)
			if over:
				_done()
				again += 1
				if again < PIECES and inside == null:
					_enter("night_again")
				else:
					_rest(760 if inside else rest_ms)
		"ends":
			_ends_so(ms)


func _faces(hero: Hero) -> void:
	_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))


func _aims(hero: Hero) -> void:
	way = ((hero.global_position - global_position) / Vector2(1, Lesson.FLAT)).normalized()
	_faces(hero)


func _waits(ms: int, over: bool) -> void:
	for i in 3:
		if ms >= 180 + 690 * i and not told.has(i):
			told[i] = true
			_tells(["THE KEEPER FALLS.", "THE LIGHT FALLS.", "IT ALWAYS FALLS."][i], Vector2(Stage.MIDDLE, 100), 640)
			wall.host.hears(global_position.x)
	if over:
		Birthday.say(get_parent(), Vector2(Stage.MIDDLE, 266), "NOT THIS TIME.", 800, true)
		_rest(170)


func _tells(what: String, at: Vector2, holds: int, side := 0) -> void:
	## Without his horn: over that place, or to the left or to the right of it.
	var o := Rampart.Order.of(get_parent(), [what], Vector2(-1000, 0), true)
	var wide := 0
	for l: Array in o.at:
		wide = maxi(wide, int(l[1]) + Rampart.Order.LETTER)
	o.position = Vector2(clampf(at.x - wide * (0.5 if side == 0 else 1.0 if side < 0 else 0.0), Stage.LEFT + 5.0, Stage.RIGHT - 5.0 - wide), at.y).round()
	o.from = o.position + Vector2(wide / 2.0, 0)
	o.stays = holds
	o.whispers = side != 0
	o.says()


# ---- his orders

func _words(ms: int) -> void:
	var words: Array = ORDERS[attack]
	var i := ms / _long("words")
	if word_i >= 0 and all_held() and ms >= 370:       # there are six of them, and they are louder
		_breaks_off()
		_flare()
		return
	if i > word_i:
		if i >= words.size():
			_done()
			_enter("heard")
			_carried_out()
			return
		word_i = i
		_sounds()


func _sounds() -> void:
	## A word: it stands there, and it runs over the floor.
	if order == null:
		order = Rampart.Order.of(get_parent(), ORDERS[attack], bell("word", 1), to_right)
	order.says()
	wall.host.hears(global_position.x)
	if not beyond:
		Rampart.Sound.out(self, global_position, "ring")
	Rampart.Once.plays(get_parent(), "sound", Vector2i(30, 30), Vector2i(15, 15), bell("word", 0), 70, dir).z_index = 15
	Game.shake(1, 130)


func _carried_out() -> void:
	## They have heard all of it.
	match attack:
		"in":
			_fall_in()
		"to":
			Rampart.Spears.all(self, SPEARS[half()])
		"rain":
			Rampart.Rain.over(self, VOLLEYS[half()])
		"him":
			_on_him(WAVES[half()])


func _on_him(many: Array, late := 0) -> void:
	for i: int in many[0]:
		due.append([Game.now() + late + i * int(many[2]), int(many[1])])


func _fall_in() -> void:
	## Ladders all along the wall, in every gap that nobody holds (but not where he hangs himself, and first where nobody stands yet), and up they come.
	var all := get_tree().get_nodes_in_group("soldiers").filter(func(s: Rampart.Soldier) -> bool: return not s.is_queued_for_deletion() and not s.does in [Rampart.Soldier.FALLEN, Rampart.Soldier.DROPS, Rampart.Soldier.LEAPS])
	var ups := get_tree().get_nodes_in_group("ladders").filter(func(l: Rampart.Ladder) -> bool: return l.does != Rampart.Ladder.GOES)
	var gaps := []
	for i: int in open_ones():
		for x: float in Rampart.gaps_of(i):
			if beyond and absf(x - global_position.x) < 26.0 or ups.any(func(l: Rampart.Ladder) -> bool: return l.position.x == x):
				continue
			gaps.append([i, x, Rampart.file(x).filter(func(p: Vector2) -> bool: return all.all(func(s: Rampart.Soldier) -> bool: return s.spot.distance_to(p) > 8.0))])
	gaps.shuffle()
	gaps.sort_custom(func(a: Array, b: Array) -> bool: return a[2].size() > b[2].size())
	var room := int(MOST[half()]) - all.size()
	for g: Array in gaps.slice(0, LADDERS[half()]):
		var n := mini(mini(CLIMB[half()], room), g[2].size())
		if n > 0:
			Rampart.Ladder.up_at(self, g[0], g[1], g[2].slice(0, n))
			room -= n


func _breaks_off() -> void:
	## All that they have heard is "fall".
	broken_i += 1
	open_until = Game.now() + int(OWN["broken"][0]) + int(REELS[0 if word_i <= 0 else 1])
	var at := bell("word", 1)
	if is_instance_valid(order):
		order.falls(global_position.y + 6.0)
	order = null
	_off()
	for l in get_tree().get_nodes_in_group("ladders"):
		l.calls_off()
	for s: Rampart.Soldier in get_tree().get_nodes_in_group("soldiers"):
		s.falls(1 + int(s.position.distance_to(global_position) * 1.7))
	wall.host.topples(global_position.x)
	for i in 3:
		Rampart.Shard.flies(get_parent(), at, global_position.y + 4.0, [5, 1, 2][i])
	Game.shake(5, 300)
	_loses(BROKEN, global_position + Vector2(0, -66))
	_enter("broken")
	var those := open_ones()
	those.sort_custom(func(a: int, b: int) -> bool: return absf(Rampart.x_of(a) - global_position.x) < absf(Rampart.x_of(b) - global_position.x))
	for i: int in those.slice(0, 2 if broken_i == 1 else 1):
		_come(i)
	if broken_i == 1:
		Birthday.say(get_parent(), Vector2(Stage.MIDDLE, 266), "I'M NOT HOLDING IT ALONE.", 1100, true)


func _come(stretch: int) -> void:
	held[stretch] = true
	pairs.append(Rampart.Pair.comes(self, stretch))


func held_now(stretch: int) -> void:
	## They are there. Behind two stretches that are held somebody great looks over the wall.
	for l: Rampart.Ladder in get_tree().get_nodes_in_group("ladders"):
		if l.stretch == stretch:
			l.goes(true)
	var up__: Array = pairs.filter(func(p: Rampart.Pair) -> bool: return p.up >= 0).map(func(p: Rampart.Pair) -> int: return p.stretch)
	for i in Rampart.GREAT.size():
		if int(Rampart.GREAT[i][3]) in up__ and int(Rampart.GREAT[i][4]) in up__:
			wall.rises(i)


func _flare() -> void:
	for p: Rampart.Pair in pairs:
		p.flares = Game.now()
	var s := Rampart.Sound.out(self, Vector2(Stage.MIDDLE, 96), "push")
	s.kind = true
	s.fast = 475.0
	s.most = 390.0
	Game.shake(3, 260)


# ---- Fall Back: his horn, there and back, and in the second half once more, all round

func _falls_back(hero: Hero) -> void:
	## He goes for Lio. (Not before him: one wouldn't see him.)
	attack = "back"
	marker.visible = false
	again = 0
	var best := global_position
	var least := INF
	for i in 12:
		var p := hero.global_position + Lesson.toward(i * TAU / 12.0) * BY
		var q := p.clamp(NEAR.position, NEAR.end)
		var bad := q.distance_to(global_position) + 3.0 * p.distance_to(q) + (50.0 if q.y > hero.global_position.y + 6.0 else 0.0)
		if bad < least:
			least = bad
			best = q
	_goes(best, "back_windup")


func _next_to(hero: Hero) -> void:
	## After him, before the next stroke.
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	from = global_position
	at_ = (global_position + to.normalized() * clampf(to.length() - BY, 0.0, 62.0) * Vector2(1, Lesson.FLAT)).clamp(NEAR.position, NEAR.end).round()
	marker.visible = false


func _follows(k: float) -> void:
	global_position = from.lerp(at_, 1.0 - pow(1.0 - clampf(k / 0.45, 0.0, 1.0), 2.0)).round()


func _aims_it(hero: Hero, k: float, until: float, half_: float) -> void:
	## A red fan that goes round with him, and then it stays.
	if k < until or not marker.visible:
		way = ((hero.global_position - at_) / Vector2(1, Lesson.FLAT)).normalized()
		_face(way)
		marker.fan(at_, SWINGS, way * Vector2(1, Lesson.FLAT), deg_to_rad(half_))
	marker.progress = k


func _swings() -> void:
	## It doesn't ask whom it meets. The flagstones fly up all along its way, from his right to his left, and the air hums after it.
	marker.land()
	Game.shake(4, 220)
	strikes("back", marker.holds, global_position)
	for s: Rampart.Soldier in men():
		if marker.holds(s.position):
			s.falls()
	var half_ := rad_to_deg(marker.wide)
	for r: float in [50.0, 88.0]:
		var n := maxi(1, roundi(half_ * r / 900.0))
		for i in range(-n, n + 1):
			Rampart.Once.plays(get_parent(), "crash", Vector2i(40, 26), Vector2i(20, 22), global_position + way.rotated(-deg_to_rad(i * half_ / (n + 0.4))) * r * Vector2(1, Lesson.FLAT), 70, 0, 8 * (i + n))
	var s := Rampart.Sound.out(self, global_position, "push")
	s.way = way
	s.wide = marker.wide
	s.past = true
	s.fast = 405.0
	s.most = SWINGS + 6.0


func _goes_round(ms: int) -> void:
	## An eighth of the circle with every drawing; and red is what it hasn't passed yet.
	while eighth < mini(8, ms / STEP_MS + 1):
		var mid := deg_to_rad(90.0 + 112.5 - 22.5 - 45.0 * eighth)
		var passes := func(p: Vector2) -> bool:
			var q := (p - at_) / Vector2(1, Lesson.FLAT)
			return q.length() <= SWINGS and absf(angle_difference(q.angle(), mid)) <= deg_to_rad(25.0)
		eighth += 1
		dir = Actor.dir8(Vector2.from_angle(mid))
		aim = dir
		Game.shake(3, 120)
		strikes("round", passes, at_)
		for s: Rampart.Soldier in men():
			if passes.call(s.position):
				s.falls()
		for q: Array in [[50.0, 0.0], [88.0, -11.0], [88.0, 12.0]]:
			Rampart.Once.plays(get_parent(), "crash", Vector2i(40, 26), Vector2i(20, 22), at_ + Vector2.from_angle(mid - deg_to_rad(q[1])) * float(q[0]) * Vector2(1, Lesson.FLAT), 70)
		var left := 360.0 - 45.0 * eighth
		if left <= 0.0:
			marker.visible = false
			continue
		marker.fan(at_, SWINGS, Vector2.from_angle(deg_to_rad(90.0 + 112.5 - 45.0 * eighth - left / 2.0)) * Vector2(1, Lesson.FLAT), deg_to_rad(left / 2.0))
		marker.progress = 1.0


func _leaves(hero: Hero) -> void:
	## And off he goes, to the side where there is more room.
	var his := hero.global_position.x
	var far := 112.0 + 38.0 * randf()
	_goes(Vector2(his + (-far if his - ROOM.position.x > ROOM.end.x - his else far), ROOM.position.y + randf() * 60.0), "rest")


# ---- The Keeper Falls

func _blasts(hero: Hero, ms: int) -> void:
	var i := ms / _long("blasts")
	if i <= word_i:
		return
	if i >= int(BLASTS[half()]):
		_done()
		_enter("spent")
		return
	word_i = i
	if i > 0:
		_aims(hero)
	if order == null:
		order = Rampart.Order.of(get_parent(), ORDERS["keeper"], global_position + BESIDE * Vector2(1 if to_right else -1, 1), to_right)
	if i < 3:
		order.says()
	var far := Lesson.far(global_position, hero.global_position)
	var off := atan(30.0 / maxf(50.0, far))
	var clear := func(side: float) -> bool: return Rampart.ON.grow(-4.0).has_point(global_position + way.rotated(side * off) * far * Vector2(1, Lesson.FLAT))
	var side := -1.0 if (i + turn_i) % 2 else 1.0      # now left of him, now right (but not beyond the edge of the wall)
	if not clear.call(side) and clear.call(-side):
		side = -side
	var s := Rampart.Sound.out(self, global_position, "wave")
	s.way = way
	s.wide = deg_to_rad(WIDE)
	s.gap = side * off
	s.half_gap = atan(21.0 / maxf(60.0, far))
	s.fast = 178.0 if half() == 0 else 202.0
	s.most = 390.0
	s.loud = true
	Rampart.Once.plays(get_parent(), "sound", Vector2i(30, 30), Vector2i(15, 15), bell("blast", 0), 70, dir).z_index = 15
	Game.shake(3, 180)


# ---- The Gate Falls

func _teeth(hero: Hero, k: float) -> void:
	## Where it comes down: over Lio, and the last time across the middle.
	var last := again >= int(GATES[half()]) - 1
	if not marker.visible or not last and k < 0.42:
		marker.mark(Vector2(Stage.LEFT, GATE_AT if last else roundf(clampf(hero.global_position.y + hero.velocity.limit_length(76.0).y * 0.17, 128.0, 270.0))), TEETH / Lesson.FLAT, Vector2(Stage.BROAD, 0))
	marker.progress = k
	_faces(hero)


func gate_is_down(g: Rampart.Gate) -> void:
	marker.land()
	var hero := Lesson.hero_of(self)
	var y := g.position.y
	for s: Rampart.Soldier in men():
		if absf(s.position.y - y) <= TEETH:
			s.falls()
	if hero == null:
		return
	var back := hero.global_position.y <= y
	strikes("gate", func(p: Vector2) -> bool: return absf(p.y - y) <= TEETH, Vector2(hero.global_position.x, y + (2.0 if back else -2.0)))
	if g.stays and absf(hero.global_position.y - y) < 8.0:                                   # to the side on which he is
		hero.global_position.y = y + (-8.0 if back else 8.0)


func _gate_stands(hero: Hero) -> void:
	if hero.global_position.y < GATE_AT:               # he has shut himself in with him
		_enter("shut_in")
		return
	attack = BEHIND[behind_i % BEHIND.size()]          # or not: and nobody disturbs him
	behind_i += 1
	if attack == "to" and men().size() < 6:
		attack = "him"
	to_right = global_position.x < hero.global_position.x
	aim = 7 if to_right else 5
	_enter("breath")


# ---- Night Falls

func night_lies(n: Rampart.Night) -> void:
	## A piece of it has come down, and whoever stands under it is gone.
	marker.land()
	Game.shake(3, 220)
	for s: Rampart.Soldier in men():
		if n.holds(s.position):
			s.calls_off()
	for f: Rampart.Fighter in get_tree().get_nodes_in_group("fighters"):
		if n.holds(f.position):
			f.thrown(n.position, 40.0)
	var hero := Lesson.hero_of(self)
	if hero == null or hero.dead or dead or ending or inside or not n.holds(hero.global_position) or Game.now() < hero.step_until:
		return
	inside = hero
	night = n
	covered_at = Game.now()
	cuts = 0
	Birthday.takes_hold(hero)
	hero.visible = false
	hero.touch_attack = false
	bump.visible = true
	_on_him([1, 885, 0], 355)                          # (he has a moment)


func _under(dt: float) -> void:
	## Who is under it goes slowly, and cuts himself out.
	if inside == null or not is_instance_valid(night):
		return
	var go := (Input.get_vector("left", "right", "up", "down") + inside.touch_move).limit_length(1.0)
	var at := inside.global_position + go * CREEPS * dt - night.position
	var far := (at / Rampart.Night.HALF).length()
	if far > 0.84:
		at *= 0.84 / far
	inside.global_position = (night.position + at).clamp(Vector2(Stage.LEFT + 6, 98), Vector2(Stage.RIGHT - 6, 303))
	if Input.is_action_just_pressed("attack") or inside.touch_attack:
		inside.touch_attack = false
		cuts += 1
		Game.shake(2, 110)
		bump.modulate = Color(1.9, 1.9, 1.9)
		FX.impact(get_parent(), "slash-hit", inside.global_position + Vector2(0, -10))
	bump.position = inside.global_position.round()
	bump.frame = Game.now() / 140 % 4
	if Game.now() % 200 < 100:
		bump.modulate = Color.WHITE
	if cuts >= CUTS or inside.dead or Game.now() - covered_at > COVERED:
		night.opens()
		_uncovers()


func _uncovers() -> void:
	if inside == null:
		return
	var hero := inside
	inside = null
	night = null
	bump.visible = false
	hero.visible = true
	hero.kb_px = 0
	hero.set_physics_process(true)
	hero.safe_until = maxi(hero.safe_until, Game.now() + 450)


func _exit_tree() -> void:
	if inside and is_instance_valid(inside):
		inside.visible = true
		inside.set_physics_process(true)


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	match state:
		"words":
			return _blown(ms % _long("words"), _long("words"), word_i + 1 < ORDERS[attack].size())
		"blasts":
			return mini(3, ms % _long("blasts") / STEP_MS)
		"round":
			return 1 if ms < 8 * STEP_MS else 4 if ms < 9 * STEP_MS else 5
		"ends":
			return _drawing_at_the_end(ms)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


static func _blown(ms: int, whole: int, more: bool) -> int:
	## A word: past its mark, on it, and it trembles as long as it sounds; and a breath before the next.
	if ms < STEP_MS * 2:
		return ms / STEP_MS
	return 4 if more and ms >= (whole - STEP_MS) / STEP_MS * STEP_MS else 2 + (ms / STEP_MS) % 2


func _striking() -> bool:
	return state in ["hand_down", "back", "round", "ends"] or ending or crosses


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	var hero := Lesson.hero_of(self)
	if beyond and state == "rest" and not ending:
		position.y = move_toward(position.y, OVERLOOKS, 83.0 * dt)
	_under(dt)
	for q: Array in due.duplicate():                   # what he has told them, a wave at a time
		if Game.now() >= int(q[0]):
			due.erase(q)
			if hero and not hero.dead:
				Rampart.Wave.comes(self, q[1])
	if hero and hero.dead and not ending and (inside or not due.is_empty() or ["rain", "waves", "spears", "gates"].any(func(g: String) -> bool: return get_tree().get_first_node_in_group(g) != null)):
		_off()
	if here() and hp <= LEAST and hero and not hero.dead and inside == null:
		_ends()


# ---- the end: it doesn't fall

func _ends() -> void:
	ending = true
	_off()
	remove_from_group("foe")
	for l in get_tree().get_nodes_in_group("ladders"):
		l.goes(true)
	for s: Rampart.Soldier in get_tree().get_nodes_in_group("soldiers"):
		s.falls(1 + int(s.position.distance_to(global_position) * 1.6))
	if is_instance_valid(order) and state == "words":  # (no word is left standing there)
		order.falls(global_position.y + 6.0)
	else:
		_done()
	hp = 0
	hp_changed.emit()
	if beyond or crosses:
		crosses = false
		_is_beyond(false)
		sprite.position.y = 0.0
		shadow.texture = broad
	from = global_position
	goal = Vector2(Stage.MIDDLE, 156)
	word_i = -1
	order = null
	_enter("ends")
	aim = Actor.dir8(goal - from) if from.distance_to(goal) > 4.0 else 2


func _ends_so(ms: int) -> void:
	if ms < T[0]:
		var k := clampf(ms / float(T[0]), 0.0, 1.0)
		global_position = from.lerp(goal, k * k * (3.0 - 2.0 * k)).round()
		if ms > T[0] - 260:
			aim = 2
		return
	global_position = goal
	aim = 2
	if ms < T[1]:                                      # it always falls
		play("last")
		var i := (ms - int(T[0])) / 900
		if i > word_i and i < 3:
			word_i = i
			if order == null:
				order = Rampart.Order.of(get_parent(), ORDERS["last"], global_position + BESIDE, true)
			order.says()
			var s := Rampart.Sound.out(self, global_position, "push")
			s.past = true
			Game.shake(1, 130)
			var those := open_ones()                   # and with every word somebody comes
			for n in ceili(those.size() / float(3 - i)):
				_come(those[n])
		return
	if ms < T[2]:
		if anim != "shatter":
			play("shatter")
			_flare()
			if is_instance_valid(order):
				order.falls(goal.y + 8.0)
			for i in 15:
				Rampart.Shard.flies(get_parent(), global_position + Vector2(randf_range(-4, 14), randf_range(-100, -60)), goal.y + 4.0, i % 6, 62.0)
			wall.host.topples(goal.x)
			Game.shake(8, 520)
		return
	if ms < T[3]:
		play("ask")
		if ms >= int(T[2]) + 150 and not told.has("six"):
			told["six"] = true
			_tells("SIX RACES...", global_position + Vector2(-24, -56), 2300, -1)
		if ms >= int(T[2]) + 1250 and not told.has("together"):
			told["together"] = true
			_tells("...TOGETHER?", global_position + Vector2(24, -56), 1200, 1)
		return
	play("death")
	if ms >= int(T[3]) + 5 * STEP_MS and not told.has("heap"):
		told["heap"] = true
		Game.shake(3, 220)
	if ms >= int(T[4]) - 260 and not told.has("flick"):
		told["flick"] = true
		wall.host.wavers(goal.x)
		_flare()
		Birthday.say(get_parent(), Lesson.hero_of(self).global_position + Vector2(0, -44), "GET USED TO IT.", 1500, true)
	if ms >= T[5]:
		dead = true
		died.emit()


func _drawing_at_the_end(ms: int) -> int:
	if ms < T[0]:
		return super._drawing(true)
	if ms < T[1]:
		return _blown((ms - int(T[0])) % 900, 900, word_i < 2)
	if ms < T[2]:
		return mini(4, (ms - int(T[1])) / STEP_MS)
	if ms < T[3]:
		return super._drawing(true)
	return mini(13, (ms - int(T[3])) / STEP_MS)


func _end(_hero: Hero) -> void:
	pass
