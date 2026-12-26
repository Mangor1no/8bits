class_name NightHerald
extends Boss
## The Night Herald (docs/script/arc-8-unite-the-lights.md, chapter 24; docs/characters/villains-and-bosses.md, 2). The black army lies before Wickhaven, and over it hangs a herald: nobody, in somebody else's arms, with a
## horn that is taller than he is. It has a cock's head: a cock that crows in the night means that somebody dies. What the fight is made of is in rampart.gd. The numbers are the preview page's, too (page/js/boss-data.js,
## combat-herald.js):
## The one rule: the army does what the horn says, and every order begins with FALL. Fall in; fall like rain; fall on him. Whoever strikes him while he blows breaks it off, and all that the army has heard is "fall", and it
## does: those behind the wall, those on it. He reels, and two whom Lio has helped climb up and hold that stretch of the wall. There is no ladder there any more, and no arrow comes down behind them. With every word a ring
## of sound runs out from him; one has to step through it.
## Now and then he blows from beyond the wall, over his army, where no blow reaches him: over a stretch that nobody holds. The more of them are held, the fewer such places he has.
## Between his orders he does something himself: The Keeper Falls, three blasts, each with a hole in it, which bowl over his own men, too; The Gate Falls: whoever is in under it in time has him to himself, and who isn't
## hears a whole order; Night Falls, in the second half: a piece of it comes down like a sheet, and one cuts oneself out. And one order he doesn't blow: when he has come to himself again he goes for Lio, FALL BACK, takes his
## horn by its thin end, and swings it round him like a club.
## When all six stretches are held he is answered. No blow ends this fight: he says it once more, that it always falls, and it doesn't, and his horn bursts. And there was nobody in the robe.

## The states of what he does: ms in the first half and in the second, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [3500, 3500, "idle", []],
	"glides": [1, 1, "glide", []],
	"breath": [560, 470, "breath", [0, 1, 2, 3, 4, 5]],
	"words": [820, 700, "word", []],                   # each of them
	"heard": [420, 360, "word", [2, 3, 2, 3]],
	"lowers": [166, 166, "breath", [3, 1]],
	"broken": [498, 498, "broken", [0, 1, 2, 3, 4, 5]],
	"reel": [1, 1, "reel", []],
	"back_windup": [640, 540, "back_windup", [0, 1, 2, 3, 3, 3]],
	"back": [498, 498, "back", [0, 1, 2, 3, 4, 5]],
	"level": [760, 640, "level", [0, 1, 2, 3, 3]],
	"blasts": [660, 570, "blast", []],                 # each of them
	"spent": [950, 850, "spent", []],
	"hand_up": [1150, 980, "hand_up", [0, 1, 2, 3, 3, 3, 3]],
	"hand_down": [332, 332, "hand_down", [0, 1, 2, 3]],
	"shut_in": [2500, 2200, "spent", []],
	"night_up": [1000, 860, "night_up", [0, 1, 2, 3, 3, 3]],
	"night_down": [415, 415, "night_down", [0, 1, 2, 3, 4]],
	"ends": [10600, 10600, "glide", []],
}
const STEP_MS := 83                                    # a drawing
const ORDERS := {"in": ["FALL", "IN"], "rain": ["FALL", "LIKE", "RAIN"], "him": ["FALL", "ON", "HIM"], "keeper": ["THE", "KEEPER", "FALLS"], "gate": ["THE GATE", "FALLS"], "night": ["NIGHT", "FALLS"], "back": ["FALL", "BACK"], "last": ["IT", "ALWAYS", "FALLS"]}
const CALLS := ["in", "rain", "him"]                   # those that he blows for them
const TURNS := [["in!", "him", "keeper", "in", "rain!", "him", "gate"], ["night", "rain", "keeper", "in!", "him!", "gate", "in", "keeper", "rain", "him"]]          # in turn, in the first half and in the second; "!": from beyond the wall
const BEHIND := ["rain", "in", "him"]                  # and what he blows behind the gate
const HARM := {"ring": 0.45, "wave": 0.95, "rain": 0.75, "leap": 0.7, "gate": 1.3, "back": 1.05, "push": 0.0}
const KNOCKS := {"ring": 26, "wave": 20, "rain": 4, "leap": 8, "gate": 10, "back": 36, "push": 34}
const OPEN := {"broken": 1.35, "reel": 1.35, "spent": 1.25, "shut_in": 1.35}       # so much a blow does then
const HP := 1750
const LEAST := 1                                       # no blow takes the last of them
const BROKEN := 0.035                                  # so much of it each order costs him that he can't finish
const RESTS := [820, 560]                              # ms
const REELS := [2900, 2100]                            # ms: broken off in the first word, or later
const LADDERS := [2, 3]                                # at once
const CLIMB := [2, 3]                                  # up each
const VOLLEYS := [[4, 660, 680], [5, 560, 570]]        # so many, ms of warning, ms from one to the next
const LEAPERS := [4, 6]                                # as many at the least, if there are none on the wall they come over it
const LANDS := 11.0                                    # px, over the ground: where one of them comes down
const MOST := 9                                        # of them on the wall
const SPOTS := [Vector2(56, 164), Vector2(120, 176), Vector2(184, 164), Vector2(40, 206), Vector2(92, 214), Vector2(148, 214), Vector2(200, 206), Vector2(64, 250), Vector2(120, 256), Vector2(176, 250)]          # where they stand in rank
const WIDE := 48.0                                     # degrees: a blast, to either side,
const HOLE := 13.0                                     # and half of the hole in it,
const HOLES := [19.0, -23.0, 16.0]                     # which is so far beside Lio
const GATE_AT := 178.0                                 # where its teeth come down
const TEETH := 24.0                                    # px: to either side of that
const SWINGS := 66.0                                   # px, over the ground: so far his horn reaches, the cock's beak first,
const ROUND := 104.0                                   # degrees: and so far round, to either side;
const BY := 42.0                                       # and so near he comes for that
const COVERED := 3300                                  # ms: so long it lies there with him under it
const CUTS := 3                                        # blows, and he is out
const ROOM := Rect2(44, 138, 152, 92)                  # where he hangs: one has to see his horn
const NEAR := Rect2(26, 120, 188, 156)                 # and where he goes to strike
const BEGINS := Vector2(98, 117)                       # behind the wall, in a gap of it, and the black sun beside his head
const BEYOND := 142.0                                  # out there he calls: one sees his plumes, and all of his horn;
const OVERLOOKS := 118.0                               # and then he comes up, and looks over the parapet: one sees his mask
const OVER := 88.0                                     # px: so high he goes over the wall,
const CROSSES := [1000, 860]                           # ms: and so long it takes
const LOOKS_ON := {"in": 1700, "rain": 2300, "him": 1900}           # ms: he stays there, and watches them do it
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
var leapers: Array = []                                # [who, when]
var way := Vector2.RIGHT                               # over the ground: where he blows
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
	for n: Node in [wall, bump, Rampart.Frame.new()]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([0, 0, 240, Rampart.EDGE])             # the parapet, and the step before it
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
	return global_position + Vector2(0, -46)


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


func _loses(part: float, at: Vector2) -> void:
	var much := mini(roundi(max_hp * part), hp - LEAST)
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), at.round(), much, true)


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
	leapers.clear()
	for g in ["rain", "gates", "night", "sound"]:
		for n in get_tree().get_nodes_in_group(g):
			n.calls_off()
	_uncovers()


func men(does_: Array = [Rampart.Soldier.RUNS, Rampart.Soldier.STANDS]) -> Array:
	return get_tree().get_nodes_in_group("soldiers").filter(func(s: Rampart.Soldier) -> bool: return s.does in does_ and not s.is_queued_for_deletion())


func open_ones() -> Array:
	return range(Rampart.MANY).filter(func(i: int) -> bool: return not held[i])


func _next(hero: Hero) -> void:
	rest_ms = RESTS[half()]
	if half() == 1 and not told.has("half"):           # the second half begins with the night
		told["half"] = true
		turn_i = 0
	var turns: Array = TURNS[half()]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	out = attack.ends_with("!") and not all_held()     # (when they are all held, there is no place for him out there)
	attack = attack.trim_suffix("!")
	_begins(hero)


func _begins(hero: Hero) -> void:
	match attack:
		"in", "rain", "him":
			_goes(_place_to_call(hero), "breath", out)
		"keeper":
			_goes(_away_from(hero, 84.0), "level")
		"gate":
			_goes(Vector2(clampf(hero.global_position.x + (46.0 if hero.global_position.x < 120.0 else -46.0), 60.0, 180.0), 140.0), "hand_up")
		"night":
			_goes(_away_from(hero, 70.0), "night_up")


func _place_to_call(hero: Hero) -> Vector2:
	## Over a stretch that nobody holds, not beside Lio, and not where he has just been.
	var those := open_ones() if not all_held() else range(Rampart.MANY)
	var best := 0
	var least := INF
	for i: int in those:
		var far := absf(Rampart.x_of(i) - hero.global_position.x)
		var bad := (60.0 if i in [0, Rampart.MANY - 1] else 0.0) if out else absf(far - 112.0)
		bad += randf() * 34.0 + (60.0 if i == called_i else 0.0)
		if bad < least:
			least = bad
			best = i
	called_i = best
	return Vector2(clampf(Rampart.x_of(best), 28.0, 212.0), BEYOND) if out else Vector2(Rampart.x_of(best), 144.0 + randf() * 12.0)


func _away_from(hero: Hero, far: float) -> Vector2:
	## He stays where he is if there is room between them.
	if not beyond and Lesson.far(global_position, hero.global_position) >= far:
		return global_position
	var best := global_position
	var least := INF
	for i in 12:
		var p := ROOM.position + Vector2(randf(), randf()) * ROOM.size
		var d := Lesson.far(p, hero.global_position)
		var bad := absf(d - far - 26.0) + p.distance_to(global_position) * 0.12 + (40.0 if p.y > hero.global_position.y else 0.0)         # (and not before him: one wouldn't see him)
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
	to_right = goal.x < 120.0
	if not crosses and from.distance_to(goal) < 7.0:
		_arrives()
		return
	long = int(280 + from.distance_to(goal) * (4.7 if half() == 0 else 4.0))
	if crosses:
		long = maxi(long, CROSSES[half()])
		remove_from_group("foe")
	_enter("glides")
	aim = Actor.dir8(goal - from)


func _lifts(k: float) -> void:
	## Over the wall: up, and as he is higher than it he is on its other side.
	var up_ := OVER * 4.0 * k * (1.0 - k)
	sprite.position.y = -roundf(up_)
	if k >= 0.5 and beyond != out:
		_is_beyond(out)
	shadow.texture = broad if up_ < 30.0 else small
	shadow.visible = not beyond and up_ < 66.0


func _arrives() -> void:
	if crosses:
		_lifts(1.0)
		crosses = false
	if not beyond and not ending:
		add_to_group("foe")
	match then:
		"rest":
			_rest(rest_ms)
		"breath":
			aim = 7 if to_right else 5                 # his back to us, and his horn over the wall
			_enter("breath")
		_:
			_enter(then)
			if then in ["hand_up", "night_up", "back_windup"]:
				_speaks()


func _speaks() -> void:
	## What he does himself he says, too.
	order = Rampart.Order.of(get_parent(), ORDERS[attack], global_position + BESIDE * Vector2(1 if to_right else -1, 1), to_right)
	order.says()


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
					_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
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
				_rest(LOOKS_ON[attack] if beyond else rest_ms)
		"broken":
			if over:
				_enter("reel")
		"reel":
			if t >= open_until:
				_falls_back(hero)
		"back_windup":
			if k < 0.55 or not marker.visible:         # it goes round with him, and then it stays
				way = ((hero.global_position - global_position) / Vector2(1, Lesson.FLAT)).normalized()
				_face(way)
				marker.fan(global_position, SWINGS, way * Vector2(1, Lesson.FLAT), deg_to_rad(ROUND))
			marker.progress = k
			if over:
				_enter("back")
				if is_instance_valid(order):
					order.says()
		"back":
			if not struck and ms >= STEP_MS:
				struck = true
				_swings(hero)
			if over:
				if is_instance_valid(order):
					order.goes()
				_leaves(hero)
		"level":
			_levels(hero, k)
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
		"hand_up":
			if not marker.visible:
				marker.mark(Vector2(0, GATE_AT), TEETH / Lesson.FLAT, Vector2(240, 0))
			marker.progress = k
			if over:
				_enter("hand_down")
				if is_instance_valid(order):
					order.says()
		"hand_down":
			if not struck and ms >= STEP_MS:
				struck = true
				gate = Rampart.Gate.drops(self, GATE_AT)
			if over and is_instance_valid(gate) and gate.down:
				_gate_stands(hero)
		"shut_in":
			_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
			if over:
				if is_instance_valid(gate):
					gate.lifts()
				_falls_back(hero)
		"night_up":
			if k < 0.74 or not marker.visible:         # it follows him, and then it doesn't
				marker.mark((hero.global_position + hero.velocity * 0.1).clamp(Vector2(40, 128), Vector2(200, 276)), Rampart.Night.HALF.x)
				marker.lean = Rampart.Night.HALF.y / Rampart.Night.HALF.x
			marker.progress = k
			if over:
				_enter("night_down")
				if is_instance_valid(order):
					order.says()
		"night_down":
			if not struck and ms >= STEP_MS:
				struck = true
				night = Rampart.Night.comes(get_parent(), marker.position)
				covered_at = -1
			if over:
				if is_instance_valid(order):
					order.goes()
				_rest(rest_ms)
		"ends":
			_ends_so(ms)


func _waits(ms: int, over: bool) -> void:
	for i in 3:
		if ms >= 250 + 1050 * i and not told.has(i):
			told[i] = true
			_tells(["THE KEEPER FALLS.", "THE LIGHT FALLS.", "IT ALWAYS FALLS."][i], Vector2(120, 100), 980)
			wall.host.hears(global_position.x)
	if over:
		Birthday.say(get_parent(), Vector2(120, 284), "NOT THIS TIME.", 800)
		_rest(260)


func _tells(what: String, at: Vector2, holds: int, side := 0) -> void:
	## Without his horn: over that place, or to the left or to the right of it.
	var o := Rampart.Order.of(get_parent(), [what], Vector2(-1000, 0), true)
	var wide := 0
	for l: Array in o.at:
		wide = maxi(wide, int(l[1]) + Rampart.Order.LETTER)
	o.position = Vector2(clampf(at.x - wide * (0.5 if side == 0 else 1.0 if side < 0 else 0.0), 5.0, 235.0 - wide), at.y).round()
	o.from = o.position + Vector2(wide / 2.0, 0)
	o.stays = holds
	o.whispers = side != 0
	o.says()


# ---- his orders

func _words(ms: int) -> void:
	var words: Array = ORDERS[attack]
	var i := ms / _long("words")
	if i > word_i:
		if i >= words.size():
			if is_instance_valid(order):
				order.goes()
			_enter("heard")
			_carried_out()
			return
		word_i = i
		_sounds()
	if word_i == 0 and all_held() and ms >= 430:
		_answered()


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
	var hero := Lesson.hero_of(self)
	match attack:
		"in":
			_fall_in()
		"rain":
			var v: Array = VOLLEYS[half()]
			Rampart.Rain.over(self, v[0], v[1], v[2])
		"him":
			_on_him(hero, LEAPERS[half()])


func _fall_in() -> void:
	var free := SPOTS.filter(func(p: Vector2) -> bool: return get_tree().get_nodes_in_group("soldiers").all(func(s: Rampart.Soldier) -> bool: return s.does == Rampart.Soldier.FALLEN or s.spot.distance_to(p) > 8.0))
	var gaps := open_ones().filter(func(i: int) -> bool: return get_tree().get_nodes_in_group("ladders").all(func(l: Rampart.Ladder) -> bool: return l.stretch != i))
	gaps.shuffle()
	if beyond and gaps.size() > 2:                     # not where he hangs
		gaps.erase(Rampart.stretch_at(global_position.x))
	var room := MOST - men([Rampart.Soldier.WAITS, Rampart.Soldier.CLIMBS, Rampart.Soldier.JUMPS, Rampart.Soldier.RUNS, Rampart.Soldier.STANDS]).size()
	for i: int in gaps.slice(0, LADDERS[half()]):
		free.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_to(Vector2(Rampart.x_of(i), 100)) < b.distance_to(Vector2(Rampart.x_of(i), 100)))
		var n := mini(mini(CLIMB[half()], room), free.size())
		if n > 0:
			Rampart.Ladder.up_at(self, i, free.slice(0, n))
			free = free.slice(n)
			room -= n


func _on_him(hero: Hero, least: int) -> void:
	## Those who stand there, the nearest first; and if they are too few, more of them come over the wall.
	if hero == null:
		return
	var those := men()
	those.sort_custom(func(a: Node2D, b: Node2D) -> bool: return a.position.distance_to(hero.global_position) < b.position.distance_to(hero.global_position))
	var every := 330 if half() == 0 else 270
	var n := 0
	for s in those.slice(0, 7):
		leapers.append([s, Game.now() + 260 + every * n])
		n += 1
	var gaps := open_ones()
	gaps.shuffle()
	while n < least and not gaps.is_empty():
		var s := Rampart.Soldier.climbs(self, gaps[n % gaps.size()], hero.global_position, maxi(0, every * n - 140))
		s.then_leaps = true
		s.long = 620 if half() == 0 else 560
		n += 1


func _they_leap(hero: Hero) -> void:
	for q: Array in leapers.duplicate():
		if Game.now() < int(q[1]):
			continue
		leapers.erase(q)
		if is_instance_valid(q[0]) and q[0].over() and hero and not hero.dead:
			q[0].leaps(hero.global_position + hero.velocity * 0.22, clampi(int(330 + q[0].position.distance_to(hero.global_position) * 1.9), 400, 680))


func _breaks_off() -> void:
	## All that they have heard is "fall".
	broken_i += 1
	open_until = Game.now() + OWN["broken"][0] + int(REELS[0 if word_i <= 0 else 1])
	var at := bell("word", 1)
	if is_instance_valid(order):
		order.falls(global_position.y + 6.0)
	_uncovers()
	for g in ["rain", "gates", "ladders", "sound", "night"]:
		for n in get_tree().get_nodes_in_group(g):
			n.calls_off()
	leapers.clear()
	for s: Rampart.Soldier in get_tree().get_nodes_in_group("soldiers"):
		s.falls(1 + int(s.position.distance_to(global_position) * 2.2))
	wall.host.topples(global_position.x)
	for i in 3:
		Rampart.Shard.flies(get_parent(), at, global_position.y + 4.0, [5, 1, 2][i])
	Game.shake(5, 300)
	_loses(BROKEN, global_position + Vector2(0, -66))
	_enter("broken")
	if not all_held():
		var those := open_ones()
		those.sort_custom(func(a: int, b: int) -> bool: return absf(Rampart.x_of(a) - global_position.x) < absf(Rampart.x_of(b) - global_position.x))
		_come(those[0])
	if broken_i == 1:
		Birthday.say(get_parent(), Vector2(120, 284), "I'M NOT HOLDING IT ALONE.", 1100)


func _come(stretch: int) -> void:
	held[stretch] = true
	pairs.append(Rampart.Pair.comes(self, stretch))


func held_now(stretch: int) -> void:
	## They are there. Behind two stretches that are held somebody great looks over the wall.
	for l: Rampart.Ladder in get_tree().get_nodes_in_group("ladders"):
		if l.stretch == stretch:
			l.goes(true)
	var up_: Array = pairs.filter(func(p: Rampart.Pair) -> bool: return p.up >= 0).map(func(p: Rampart.Pair) -> int: return p.stretch)
	for i in Rampart.GREAT.size():
		if int(Rampart.GREAT[i][3]) in up_ and int(Rampart.GREAT[i][4]) in up_:
			wall.rises(i)


func _answered() -> void:
	## There are six of them, and they are louder.
	_breaks_off()
	_flare()


func _flare() -> void:
	for p: Rampart.Pair in pairs:
		p.flares = Game.now()
	var s := Rampart.Sound.out(self, Vector2(120, 96), "push")
	s.kind = true
	s.fast = 330.0
	s.most = 190.0
	Game.shake(3, 260)


func _falls_back(hero: Hero) -> void:
	## He has come to himself again, and goes for Lio. (Not before him: one wouldn't see him.)
	attack = "back"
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


func _swings(hero: Hero) -> void:
	## His horn goes round him. It doesn't ask whom it meets.
	marker.land()
	Game.shake(3, 200)
	if marker.holds(hero.global_position):
		hurts(hero, "back", global_position)
	for s: Rampart.Soldier in men():
		if marker.holds(s.position):
			s.falls()
	for i in 6:                                        # from his right to his left
		var at := global_position + way.rotated(deg_to_rad(80.0 - 32.0 * i)) * 54.0 * Vector2(1, Lesson.FLAT)
		Rampart.Once.plays(get_parent(), "crash", Vector2i(40, 26), Vector2i(20, 22), at, 70).born += 14 * i


func _leaves(hero: Hero) -> void:
	## And off he goes, to the other side.
	_goes(Vector2(ROOM.end.x if hero.global_position.x < 120.0 else ROOM.position.x, ROOM.position.y + randf() * 60.0), "rest")


# ---- The Keeper Falls

func _levels(hero: Hero, k: float) -> void:
	if k < 0.8:                                        # it goes round to him, and then it stays
		way = ((hero.global_position - global_position) / Vector2(1, Lesson.FLAT)).normalized()
		_face(way)
		marker.fan(global_position, 74.0, way * Vector2(1, Lesson.FLAT), deg_to_rad(WIDE))
	marker.progress = k


func _blasts(hero: Hero, ms: int) -> void:
	var i := ms / _long("blasts")
	if i <= word_i:
		return
	if i >= 3:
		if is_instance_valid(order):
			order.goes()
		_enter("spent")
		return
	word_i = i
	if i > 0:
		way = ((hero.global_position - global_position) / Vector2(1, Lesson.FLAT)).normalized()
		_face(way)
	if order == null:
		order = Rampart.Order.of(get_parent(), ORDERS["keeper"], global_position + BESIDE * Vector2(1 if to_right else -1, 1), to_right)
	order.says()
	var s := Rampart.Sound.out(self, global_position, "wave")
	s.way = way
	s.wide = deg_to_rad(WIDE)
	s.gap = deg_to_rad(float(HOLES[i]) * (1.0 if turn_i % 2 == 0 else -1.0))
	s.half_gap = deg_to_rad(HOLE)
	s.fast = 150.0 if half() == 0 else 168.0
	s.most = 250.0
	s.loud = true
	Rampart.Once.plays(get_parent(), "sound", Vector2i(30, 30), Vector2i(15, 15), bell("blast", 0), 70, dir).z_index = 15
	Game.shake(3, 180)


# ---- The Gate Falls

func gate_is_down() -> void:
	marker.land()
	var hero := Lesson.hero_of(self)
	if is_instance_valid(order):
		order.goes()
	for s: Rampart.Soldier in men():
		if absf(s.position.y - GATE_AT) <= TEETH:
			s.falls()
	if hero == null:
		return
	if marker.holds(hero.global_position):
		hurts(hero, "gate", Vector2(hero.global_position.x, GATE_AT + (2.0 if hero.global_position.y <= GATE_AT else -2.0)))
	if absf(hero.global_position.y - GATE_AT) < 8.0:   # to the side on which he is
		hero.global_position.y = GATE_AT + (-8.0 if hero.global_position.y <= GATE_AT else 8.0)


func _gate_stands(hero: Hero) -> void:
	if hero.global_position.y < GATE_AT:               # he has shut himself in with him
		_enter("shut_in")
		return
	attack = BEHIND[behind_i % BEHIND.size()]
	behind_i += 1
	to_right = global_position.x < 120.0
	aim = 7 if to_right else 5
	_enter("breath")


# ---- Night Falls

func _under(dt: float) -> void:
	## A piece of the night has come down. Who is under it goes slowly, and cuts himself out.
	if not is_instance_valid(night):
		return
	var hero := Lesson.hero_of(self)
	if night.does == Rampart.Night.LIES and covered_at < 0:
		covered_at = Game.now()
		marker.land()
		Game.shake(3, 220)
		for s: Rampart.Soldier in men():
			if night.holds(s.position):
				s.calls_off()
		if hero and not hero.dead and night.holds(hero.global_position) and Game.now() >= hero.step_until:
			inside = hero
			cuts = 0
			Birthday.takes_hold(hero)
			hero.visible = false
			hero.touch_attack = false
			bump.visible = true
			_on_him(hero, 3)
			for q: Array in leapers:                   # (he has a moment)
				q[1] = int(q[1]) + 500
	if inside == null:
		if covered_at > 0 and Game.now() - covered_at > 900:
			night.opens()
		return
	var go := (Input.get_vector("left", "right", "up", "down") + inside.touch_move).limit_length(1.0)
	var at := inside.global_position + go * 34.0 * dt - night.position
	var far := (at / Rampart.Night.HALF).length()
	if far > 0.84:
		at *= 0.84 / far
	inside.global_position = (night.position + at).clamp(Vector2(6, 98), Vector2(234, 303))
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
	return 4 if more and ms >= whole - 100 else 2 + (ms / STEP_MS) % 2


func _striking() -> bool:
	return state in ["hand_down", "back", "ends"] or ending or crosses


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	var hero := Lesson.hero_of(self)
	if beyond and state == "rest" and not ending:
		position.y = move_toward(position.y, OVERLOOKS, 70.0 * dt)
	_under(dt)
	_they_leap(hero)
	if hero and hero.dead and not ending and (inside or not leapers.is_empty() or get_tree().get_nodes_in_group("rain") or get_tree().get_nodes_in_group("gates")):
		_off()
	if here() and hp <= LEAST and hero and not hero.dead and inside == null:
		_ends(hero)


# ---- the end: it doesn't fall

func _ends(hero: Hero) -> void:
	ending = true
	_off()
	remove_from_group("foe")
	for l in get_tree().get_nodes_in_group("ladders"):
		l.goes(true)
	for s: Rampart.Soldier in get_tree().get_nodes_in_group("soldiers"):
		s.falls(1 + int(s.position.distance_to(global_position) * 2.0))
	if is_instance_valid(order) and order.does == Rampart.Order.STANDS:           # (no word is left standing there)
		if state == "words":
			order.falls(global_position.y + 6.0)
		else:
			order.goes()
	hp = 0
	hp_changed.emit()
	from = global_position
	goal = Vector2(120, 156)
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
