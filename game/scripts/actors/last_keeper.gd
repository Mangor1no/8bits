class_name LastKeeper
extends Boss
## The Hollow Keeper, for the last time (docs/script/arc-9-once-and-for-all.md, chapter 27; docs/characters/villains-and-bosses.md, 2). He sits on the black throne under a black sun, and has carried the whole Night for fifty years, ever since he died, so
## that nobody else had to. He would send everybody home. Lio has brought everyone. What the fight is made of is in throne.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-throne.js); Lio walks 76 px a second here
## and 64 there, so whatever he has to walk out of takes a little less time here.
## The one rule: Lio's six friends run behind him, one after the other, and with his blows their lights come, too.
## His six moves. Go Home: stroke after stroke, each at where Lio is by then, and off his blade fly black crescents, to the very edge. Stay Behind Me: his sword flies through the whole hall, from edge to edge, and he comes after it with his
## bare fists. At three quarters he tears out his throne and throws it, and puts out the sun; Lio's friends are somewhere in the dark. Enough Light: the lantern on its long chain, round and round him, out and in again, and down it comes.
## It's Late: all his small suns stream out of him, hang there, and are called home. At two fifths his armour bursts, and from all round the hall the Six Peoples send their light. No More Mornings: he is gone, and stroke upon stroke lies in
## the air; he sheathes his sword, and all of them burst. I'll Carry It: he brings the black sun down, and it bounds after Lio. The last blow ends it. Nobody has to answer anything.

const LIES := Throne.LIES                              # the ground lies so flat
const NAMES := {"home": "GO HOME.", "behind": "STAY BEHIND ME.", "enough": "ENOUGH LIGHT.", "late": "IT'S LATE.", "mornings": "NO MORE MORNINGS.", "carry": "I'LL CARRY IT."}
const SAID := {"back": "YOU CAME BACK.", "everyone": "I BROUGHT EVERYONE.", "enough": "ENOUGH.", "now": "NOW, LIO!", "warm": "YOUR HANDS ARE WARM.", "too": "GRANDMA SAYS THAT TOO.", "mae": "TELL MAE I'M SORRY.", "home": "I'LL TELL HER YOU CAME HOME."}
## The states: ms in each third of the fight (or in all of them); the action; and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"sits": [[2760], "idle", []],
	"comes": [[1300], "walk", []],
	"runs": [[1010, 970, 760], "run", []],
	"cut_up": [[509, 490, 440], "cut_windup", [0, 1, 1]],
	"cut": [[332], "cut", [0, 1, 2, 3]],
	"back_up": [[320, 300, 270], "back_windup", [0]],
	"back": [[332], "back", [0, 1, 2, 3]],
	"fall_up": [[480, 460, 420], "fall_windup", [0, 1, 1]],
	"fall": [[332], "fall", [0, 1, 2, 3]],
	"dawn_up": [[514, 490, 430], "dawn_windup", [0, 1, 2, 2]],
	"dawn": [[498], "dawn", [0, 1, 2, 3, 4, 5]],
	"stands": [[520, 440, 350], "idle", []],
	"throw_up": [[760], "throw_windup", [0, 1, 2, 2]],
	"throw": [[332], "throw", [0, 1, 2, 3]],
	"stalks": [[60000], "e_walk", []],
	"punch_up": [[770], "punch_windup", [0, 1, 1]],
	"punch": [[332], "punch", [0, 1, 2, 3]],
	"awaits": [[60000], "catch", [0]],
	"catches": [[334], "catch", [0, 1]],
	"climbs": [[1500], "run", []],
	"tears": [[668], "tear", [0, 1, 2, 2]],
	"heaves": [[522], "heave", [0, 1, 2, 2]],
	"hurls": [[332], "hurl", [0, 1, 2, 3]],
	"watches": [[640], "hurl", [3]],
	"draws": [[250], "catch", [0, 1, 1]],
	"centres": [[1500], "run", []],
	"whirl_up": [[522], "whirl_windup", [0, 1, 2, 2]],
	"whirls": [[60000], "whirl", []],
	"swings": [[820], "whirl", []],
	"slams": [[332], "slam", [0, 1, 2, 2]],
	"tugs": [[522], "slam", [2, 2, 2, 3]],
	"lights_up": [[540], "lights_windup", [0, 1, 2]],
	"lights": [[60000], "lights", []],
	"pulls": [[60000], "home", []],
	"bursts": [[540], "lights", []],
	"breaks": [[668], "break", [0, 1, 2, 3]],
	"bares": [[1100], "idle", []],
	"net_up": [[501], "net_windup", [0, 1, 2]],
	"gone": [[60000], "net", []],
	"sheathes": [[640], "sheath", [0, 1, 2, 2, 3]],
	"sheathed": [[590], "sheath", [3]],
	"unsheathes": [[166], "back_windup", [0]],
	"call_up": [[501], "call_windup", [0, 1, 2]],
	"calls": [[60000], "call", []],
	"brings": [[332], "bring", [0, 1, 2, 3]],
	"carried": [[360], "bring", [3]],
	"takes": [[166], "cut_windup", [0]],
	"ends": [[60000], "reel", []],
}
const HP := 2200
const LEAST := [0.75, 0.4, 0.0]                        # each third holds till he has changed
const HARM := {"cut": 0.62, "back": 0.62, "fall": 0.75, "dawn": 0.75, "crescent": 0.55, "sword": 0.62, "fist": 0.66, "throne": 1.0, "shard": 0.5, "lantern": 0.62, "slam": 0.85, "light": 0.45, "burst": 0.75, "breaks": 0.55, "gash": 0.7, "sun": 0.8, "spark": 0.45}
const KNOCKS := {"cut": 20, "back": 20, "fall": 28, "dawn": 30, "crescent": 14, "sword": 18, "fist": 20, "throne": 34, "shard": 8, "lantern": 16, "slam": 28, "light": 5, "burst": 26, "breaks": 16, "gash": 10, "sun": 30, "spark": 8}
const TURNS := [["home", "behind"], ["enough", "home", "late", "home"], ["mornings", "home", "carry", "home"]]
const CHAINS := [["cut", "back", "dawn"], ["cut", "back", "fall", "dawn"], ["cut", "back", "fall", "cut", "dawn"]]
const RESTS := [290, 185, 185]                         # ms
const ROOM := Rect2(Stage.LEFT + 22, 112, Stage.BROAD - 44, 178)              # where his feet go
const WALK := 78.0                                     # px a second: he walks,
const RUN := 204.0                                     # he runs;
const STRIDE := {"walk": 6.5, "run": 17.0}             # and so far with one drawing of it
const BLOW := 83                                       # ms: there a stroke comes down
const NEAR := 52.0                                     # px over the ground: so close he runs,
const AFAR := 74.0                                     # and from there on;
const LOSES := 128.0                                   # and further off than that he goes after Lio in the middle of it all
## His sword: px, so far it reaches; degrees to either side; px, a step he makes into it; and which ways crescents fly off it.
const BLADE := {"cut": [84.0, 80.0, 10.0, [0.0]], "back": [84.0, 80.0, 10.0, [0.0]], "dawn": [92.0, 90.0, 8.0, [-28.0, 0.0, 28.0]]}
const FALL := [92.0, 40.0]                             # px round there, and so far before him
const FIST := [78.0, 30.0]
const SLAM := 100.0                                    # px round the lantern, as it comes down
const BREAKS := [[62.0, 7, 540, 30.0], [124.0, 11, 876, 32.0], [192.0, 16, 1212, 32.0], [262.0, 20, 1548, 32.0]]              # px round him, how many pieces, ms, px round each
const LIGHT := [54.0, 11.0]                            # px: so far Lio's light reaches in the dark, and so much further with each of his friends
const AIMS := 0.28                                     # so much of the time that a stroke of his is red it still follows Lio
const APART := 250                                     # ms: so long after his fist his sword comes past Lio, or longer
const HELPS := [760, 2300]                             # ms: then the next light can come, and then one of the same friend's
const SHARE := 0.004                                   # so much of him each of them takes
const OUTSIDE := ["sits", "comes", "climbs", "tears", "heaves", "hurls", "breaks", "ends"]                                # there no blow reaches him,
const BUSY := ["sits", "comes", "climbs", "tears", "heaves", "hurls", "watches", "draws", "breaks", "bares", "gone", "ends"]             # and there nothing else begins with him
const ROUND := [Vector2(-66, 12), Vector2(-47, 39), Vector2(-9, 55), Vector2(43, 55), Vector2(81, 39), Vector2(100, 12)]                 # and then they stand round the two of them
const T := {"sun": 900, "hand": 1500, "warm": 2350, "mae": 4300, "light": 6100, "over": 8000}                            # ms, at the end

var hall := Throne.Hall.new()
var sky := Throne.Above.new()
var seat := Throne.Seat.new()
var stroke := Throne.Stroke.new()
var lamp := Throne.Lantern.new()
var mates: Array[Throne.Mate] = []
var line: Array[Throne.Mate] = []                      # those who run behind Lio, one after the other,
var slots: Array[Vector2] = []                         # and where each of them wants to be
var light: float = LIGHT[0]
var sword: Throne.Sword
var spiral: Throne.Spiral
var lights: Throne.Lights
var net: Throne.Net
var black: Throne.Black
var held: Throne.Thrown
var third := 0
var turn_i := 0
var chain_i := 0
var times := 0
var red := ""                                          # which stroke of his is red just now,
var before := 0                                        # and how long it was before he began it: ms
var way := Vector2.DOWN                                # over the ground: where he strikes
var from := Vector2.ZERO
var goal := Vector2.ZERO
var walked := 0.0
var swung := [0.0, 0.0, 1.0]                           # the lantern, as it has come in: radians, px, and which way round
var high_from := 0.0
var free := Vector2.INF                                # the place that his strokes left free
var help_at := 0
var told := {}
var ending := false
var round_him := {}                                    # at the end: who stands where
var mark_up: Array = []
var mark_word := ""


func _ready() -> void:
	super()
	high = 30.0
	farewell = "Night, Aldric."
	rest_ms = RESTS[0]
	for p in Throne.PICTURES:
		pages.append(Game.tex(Throne.SHEET % p))
	for w in Bargain.WHO:
		pages.append(Game.tex("companions/%s.png" % w))
	pages.append(Game.tex(Council.SHEET % "spark"))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	pages.append(Game.tex(Wattle.SHEET % "dust"))
	max_hp = HP
	hp = max_hp
	for c in get_children():
		if c is CollisionShape2D:
			box = Vector2(18, 8)
			c.shape.size = box
	marker.top = Throne.GROUND
	hall.it = self
	lamp.it = self
	for n: Node in [hall, sky, seat, stroke, lamp]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([Stage.LEFT, 0, Stage.BROAD, Throne.TOP - 2])                  # the steps to his throne
	_sets_up.call_deferred()
	position = Throne.SEAT
	aim = 2
	dir = 2
	state = "sits"
	state_at = -1
	play("idle")
	sprite.visible = false
	shadow.visible = false
	remove_from_group("foe")


func _sets_up() -> void:
	for i in 6:
		mates.append(Throne.Mate.stands(self, i))
	_draws_all_once()


func _draws_all_once() -> void:
	## Behind the closed screen: a shader first used in the fight halts it.
	var on := get_parent()
	var hero := Lesson.hero_of(self)
	stroke.lies(Throne.MID, Vector2.DOWN, 40.0, 1.0, [Vector2.DOWN], 30.0)
	stroke.land()
	var turns := Throne.Spiral.turns_round(self, hero, 1.0, 100000, false)
	var cuts := Throne.Net.lies(on, hero, 0)
	cuts.adds()
	var reds := Rampart.Reds.new()
	reds.lies([Throne.MID], 20.0)
	on.add_child(reds)
	for n: Node in [turns, cuts, reds]:
		get_tree().create_timer(0.1).timeout.connect(n.queue_free)
	get_tree().create_timer(0.1).timeout.connect(stroke.hide)


func _room() -> Rect2:
	return ROOM


func least() -> int:
	return maxi(1, roundi(max_hp * float(LEAST[third])))


func here() -> bool:
	return not dead and not ending and state_at >= 0 and state != "sits"


func all_of(what: String) -> Array:
	return get_tree().get_nodes_in_group(what).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())


func _long(name: String) -> int:
	var all: Array = OWN[name][0]
	return int(all[mini(third, all.size() - 1)])


func _bare(act: String) -> String:
	## In the end he has no armour on.
	return "b_" + act if third == 2 and info["anims"].has("b_" + act) else act


func _first(what: String) -> bool:
	var yes := not told.has(what)
	told[what] = true
	return yes


func says(what: String, holds := 760, at_him := global_position) -> void:
	## Over him; or beside him, where the sun would be behind it.
	var at := at_him + Vector2(0, -122)
	if at.y < 54.0:
		at = Vector2(at_him.x + (104.0 if at_him.x <= Throne.SKY.x else -104.0), maxf(110.0, at_him.y - 30.0))
	Birthday.say(get_parent(), at, what, holds, false, true)


func told_at() -> Vector2:
	return global_position + Vector2(0, -40)


func kept(p: Vector2) -> Vector2:
	return p.clamp(ROOM.position, ROOM.end).round()


func mark_of(k: int) -> Vector2:
	## In the drawing that is up: his left fist (0), the flame of his lantern, or the fist that holds its chain (1), his right fist (2), seen from his feet; INF if one can't see it.
	if up.is_empty() or not info["marks"].has(up[0]):
		return Vector2.INF
	if mark_up != up:
		mark_up = up.duplicate()
		var words: PackedStringArray = info["marks"][up[0]][up[1]].split(" ")
		mark_word = words[mini(int(up[2]), words.size() - 1)]
	var w := mark_word.substr(k * 4, 4)
	return Vector2.INF if w.begins_with(".") else Vector2(int(w.substr(0, 2)) - 50, -int(w.substr(2, 2)))


# ---- the six

static func _off_from(p: Vector2, there: Vector2, r: float, lean: float, n: int) -> Vector2:
	## Not nearer to that than so far.
	var by := (p - there) / Vector2(1, lean)
	if by.length() >= r:
		return p
	return there + (by.normalized() if by.length() > 1.0 else Vector2.from_angle(deg_to_rad(60.0 * n + 100.0))) * r * Vector2(1, lean)


func _lines_up(hero: Hero, dt: float) -> void:
	## As beads on a string: each so far behind the one before him. Never on top of Lio, nor of him, nor of one another; and nobody stands right before Lio, or one couldn't see him.
	line = mates.filter(func(m: Throne.Mate) -> bool: return m.does in ["runs", "gives"])
	line.sort_custom(func(a: Throne.Mate, b: Throne.Mate) -> bool: return a.joined < b.joined)
	slots.clear()
	var last := hero.global_position
	var him := hero.global_position + Vector2(0, 8)
	for n in line.size():
		if not round_him.is_empty():
			slots.append(round_him[line[n].who])
			continue
		var p := line[n].at
		var long := Throne.Mate.EACH if n > 0 else Throne.Mate.FIRST
		var by := (p - last) / Vector2(1, 0.8)
		if by.length() > long:
			p = last + by.normalized() * long * Vector2(1, 0.8)
		p = _off_from(p, him, 28.0, 1.0, n)
		if sprite.visible and not dead:
			p = _off_from(p, global_position, 26.0, 0.7, n)
		for q in slots:
			p = _off_from(p, q, 19.0, 0.7, n)
		p = _off_from(p, him, 26.0, 1.0, n)
		last = p.clamp(Vector2(Stage.LEFT + 12, Throne.TOP + 14.0), Vector2(Stage.RIGHT - 12, 294))
		slots.append(last)
	light = move_toward(light, float(LIGHT[0]) + float(LIGHT[1]) * line.size(), (90.0 if light > float(LIGHT[0]) + float(LIGHT[1]) * line.size() else 50.0) * dt)


func scatters(inside: Callable, by: Vector2) -> void:
	## Whoever of them stands in it is thrown back as well.
	for m in mates:
		if m.does in ["runs", "gives"] and inside.call(m.position):
			m.flies(by)


func _helps(hero: Hero) -> void:
	## Lio has struck him: whoever of them is behind Lio sends his light after it. And in the end Lio's own strokes throw light.
	var t := Game.now()
	if hero == null or not here() or not is_in_group("foe"):
		return
	if third == 2:
		Throne.Arc.flies(self, hero)
	if t < help_at:
		return
	for m in line:
		if m.does == "runs" and t >= m.rests:
			help_at = t + int(HELPS[0])
			m.gives()
			return


func lit_by(who: int) -> void:
	if not here() or not is_in_group("foe"):
		return
	flash_until = Game.now() + 50
	Council.Spark.burst(get_parent(), global_position, 46.0, who, 10, 32.0)
	var much := mini(roundi(max_hp * SHARE), hp - least())
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), Vector2(global_position.x + randf_range(-12, 12), maxf(26.0, global_position.y - 88.0)).round(), much, true)


# ---- blows

func hurts(hero: Hero, move: String, at: Vector2) -> bool:
	if hero.dead or Game.now() < hero.safe_until or dead or ending:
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
	var room := hp - least()
	if room > 0:
		super(clampi(dmg, 1, room), at, tier, stun_ms)
	_helps(Lesson.hero_of(self))


func lands(hero: Hero, move: String, more: int) -> void:
	## What was red is struck.
	marker.land()
	Game.shake(more, 160 + 40 * more)
	scatters(marker.holds, marker.position)
	if hero and marker.holds(hero.global_position):
		hurts(hero, move, marker.position)


# ---- how it goes on

func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(_bare(OWN[next][1]))
	sprite.visible = next != "sits"
	shadow.visible = next != "sits"
	_is_met(not next in OUTSIDE)


func _is_met(yes: bool) -> void:
	## A blow can reach him.
	if yes and not is_in_group("foe"):
		add_to_group("foe")
	elif not yes and is_in_group("foe"):
		remove_from_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	stroke.visible = false
	lamp.visible = false
	red = ""
	before = 0
	sprite.visible = true
	shadow.visible = true
	_is_met(true)
	state = "rest"
	state_at = Game.now() + ms
	play(_bare("idle"))


func _off() -> void:
	## Whatever is on its way comes to nothing.
	marker.visible = false
	stroke.visible = false
	lamp.visible = false
	red = ""
	before = 0
	sword = null
	spiral = null
	lights = null
	net = null
	black = null
	held = null
	for g in ["crescents", "bits", "swords", "spirals", "nets", "blacks", "thrown", "rays"]:
		for n: Node in all_of(g):
			n.queue_free()
	for l: Throne.Lights in all_of("lights"):
		l.puts_out(func(_q: Array) -> bool: return true)
		l.remove_from_group("foe")
		l.queue_free()


func _next(hero: Hero) -> void:
	rest_ms = RESTS[third]
	if hp <= least():
		_turns()
		return
	var turns: Array = TURNS[third]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	times = 0
	red = ""
	before = 0
	if attack != "home" or _first("home%d" % third):
		says(NAMES[attack])
	match attack:
		"home":
			chain_i = 0
			_goes_on(hero)
		"behind":
			_enter("throw_up")
		"mornings":
			free = Vector2.INF
			_enter("net_up")
		_:
			_enter("centres")


func _turns() -> void:
	## One part of his strength is gone; or all of it.
	var down := black.position - Vector2(0, black.up_) if black else Vector2.INF
	_off()
	turn_i = 0
	if third == 2:
		ending = true
		hp = 0
		hp_changed.emit()
		if down.is_finite():
			Throne.Once.plays(get_parent(), "blacksun", Throne.Black.CELL, Throne.Black.FOOT, 6, 85, down, {"row": 2, "z": 11})
		_enter("ends")
	elif third == 0:
		says(SAID["enough"], 700, Vector2(Throne.SEAT.x, 108))                  # (there he goes)
		_enter("climbs")
	else:
		_enter("breaks")


func _goes(to: Vector2, pace: float, dt: float) -> bool:
	## Over the ground. True when he is there.
	var far := Lesson.far(global_position, to)
	var px := pace * dt
	walked += minf(px, far)
	global_position = to if far <= px else global_position.lerp(to, px / far)
	return far <= px


func _looks_at(to: Vector2) -> void:
	if to.distance_to(global_position) > 1.0:
		_face(to - global_position)


func _physics_process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if dead or hero == null or state_at < 0 or mates.is_empty():
		return
	_lines_up(hero, dt)
	if hero.dead:
		if not ending and state != "sits":
			_off()
		return
	if here() and hp <= least() and not state in BUSY:
		_turns()


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("sits")
	var dt := get_physics_process_delta_time()
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	velocity = Vector2.ZERO
	match state:
		"sits":
			_sits(ms, over, hero)
		"comes":
			aim = 2
			if _goes(Throne.DOWN, WALK, dt) or over:
				_rest(60)
		"centres":
			_looks_at(Throne.MID)
			if _goes(Throne.MID, RUN, dt) or over:
				global_position = global_position.round()
				_enter({"enough": "whirl_up", "late": "lights_up", "carry": "call_up"}[attack])
		"stands":
			_looks_at(hero.global_position)
			if over:
				_rest(rest_ms)
		"runs", "cut_up", "cut", "back_up", "back", "fall_up", "fall", "dawn_up", "dawn":
			_strokes_on(ms, over, hero, dt)
		"throw_up", "throw", "stalks", "punch_up", "punch", "awaits", "catches":
			_comes_after(ms, k, over, hero, dt)
		"climbs", "tears", "heaves", "hurls", "watches", "draws":
			_throws_it(ms, k, over, hero, dt)
		"whirl_up", "whirls", "swings", "slams", "tugs":
			_has_enough(ms, k, over, hero)
		"lights_up", "lights", "pulls", "bursts":
			_is_late(ms, over, hero)
		"breaks", "bares":
			_bursts_open(ms, over, hero)
		"net_up", "gone", "sheathes", "sheathed":
			_no_mornings(ms, over, hero)
		"call_up", "calls", "brings", "carried":
			_carries(over, hero)
		"unsheathes", "takes":                         # out of its sheath, or out of the floor: he has his sword in his hand again
			if over:
				_rest(rest_ms)
		"ends":
			_ends_so(ms, hero, dt)


func _sits(ms: int, over: bool, hero: Hero) -> void:
	## He has sat there for fifty years.
	if ms >= 260 and _first("back"):
		Birthday.say(get_parent(), Vector2(120, 104), SAID["back"], 760)
	if ms >= 1150 and seat.how == "sits":
		seat.turns("looks")
	if ms >= 1420 and _first("everyone"):
		Birthday.say(get_parent(), hero.global_position - Vector2(0, 54), SAID["everyone"], 900, true)
	if ms >= 2080 and seat.how == "looks":
		seat.turns("rises")
		Game.shake(1, 200)
	if over:
		seat.turns("empty")
		for m in mates:
			m.turns("runs")
		_enter("comes")


# ---- Go Home

func _goes_on(hero: Hero) -> void:
	## The next stroke; and if Lio is too far off, after him first.
	var chain: Array = CHAINS[third]
	if chain_i >= chain.size():
		_enter("stands")
	elif Lesson.far(global_position, hero.global_position) > (LOSES if chain_i > 0 else AFAR):
		before = 0
		_enter("runs")
	else:
		_enter(chain[chain_i] + "_up")


func _aims(hero: Hero, what: String, looks := true) -> void:
	## Red, from where he will stand.
	var far := Lesson.far(global_position, hero.global_position)
	if far > 2.0:
		way = Bargain.way_to(global_position, hero.global_position)
	if looks:
		_face(way * LIES)
	red = what
	from = global_position
	if what == "fall":
		goal = kept(from + way * LIES * 8.0)
		marker.mark(from + way * LIES * clampf(far, 16.0, FALL[1]), FALL[0])
		return
	var b: Array = BLADE[what]
	goal = kept(from + way * LIES * float(b[2]))
	stroke.lies(goal, way, b[0], deg_to_rad(b[1]), b[3].map(func(d: float) -> Vector2: return way.rotated(deg_to_rad(d))), Throne.Crescent.WIDE)


func _fills(k: float) -> void:
	if red == "fall":
		marker.progress = k
	else:
		stroke.fill = k


func _strikes(hero: Hero, what: String) -> void:
	red = ""
	global_position = goal
	if what == "fall":
		Throne.quake(get_parent(), marker.position)
		lands(hero, "fall", 6)
		return
	stroke.land()
	var more := 5 if what == "dawn" else 3
	Game.shake(more, 160 + 40 * more)
	scatters(stroke.in_fan, goal)
	if stroke.in_fan(hero.global_position):
		hurts(hero, what, goal)
	for w: Vector2 in stroke.lanes:
		Throne.Crescent.flies(self, goal, w)


func _strokes_on(ms: int, over: bool, hero: Hero, dt: float) -> void:
	var what := state.trim_suffix("_up")
	if state == "runs":
		var there := _goes(kept(hero.global_position - Bargain.way_to(global_position, hero.global_position) * LIES * NEAR), RUN, dt)
		_looks_at(hero.global_position)
		if over or there or Lesson.far(global_position, hero.global_position) <= NEAR + 4.0:
			global_position = global_position.round()
			_enter(CHAINS[third][chain_i] + "_up")
		return
	if state != what:
		var on := before + ms
		var all := before + _long(state) + BLOW
		if float(on) / all < AIMS or red != what:
			_aims(hero, what)
		else:
			_face(way * LIES)
		_fills(float(on) / all)
		if over:
			before = 0
			_enter(what)
		return
	if not struck:
		global_position = from.lerp(goal, minf(1.0, float(ms) / BLOW)).round()
		if ms >= BLOW:
			struck = true
			_strikes(hero, what)
	var chain: Array = CHAINS[third]
	var next: String = chain[chain_i + 1] if attack == "home" and chain_i + 1 < chain.size() else ""
	var on := ms - BLOW - 66
	if struck and on >= 0 and next != "" and (red == next or Lesson.far(global_position, hero.global_position) <= LOSES):                  # and where the next one goes is red before this one is over
		var all := _long(state) - BLOW - 66 + _long(next + "_up") + BLOW
		if float(on) / all < AIMS or red != next:
			_aims(hero, next, false)
		_fills(float(on) / all)
		before = on
	if not over:
		return
	if attack != "home":
		_enter("stands")
		return
	chain_i += 1
	if red != "":
		_enter(next + "_up")
	else:
		_goes_on(hero)


# ---- Stay Behind Me

func _comes_after(ms: int, k: float, over: bool, hero: Hero, dt: float) -> void:
	var far := Lesson.far(global_position, hero.global_position)
	match state:
		"throw_up":
			if k < 0.2 or red == "":
				way = Bargain.way_to(global_position, hero.global_position)
				_face(way * LIES)
				red = "sword"
				stroke.lies(global_position + way * LIES * 14.0, way, Throne.Sword.HALF, PI, [way], Throne.Sword.HALF)
			stroke.fill = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("throw")
		"throw":
			if ms >= BLOW and not struck:
				struck = true
				stroke.visible = false
				red = ""
				sword = Throne.Sword.flies(self, way)
			if over:
				_enter("stalks")
		"stalks":
			if sword == null:
				_enter("catches")
				return
			if sword.home:
				_enter("awaits")
				return
			_looks_at(hero.global_position)
			if far > 44.0:
				_goes(kept(hero.global_position), WALK, dt)
			else:
				walked += 30.0 * dt
			if far <= 58.0 and ms > 160 and sword.back_in(hero.global_position) > _long("punch_up") + BLOW + APART:                  # first the sword goes by, then his fist comes down: never both at once
				global_position = global_position.round()
				_enter("punch_up")
		"punch_up":
			if k < AIMS or red == "":
				way = Bargain.way_to(global_position, hero.global_position)
				_face(way * LIES)
				red = "fist"
				marker.mark(global_position + way * LIES * clampf(far, 12.0, FIST[1]), FIST[0])
			marker.progress = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("punch")
		"punch":
			if ms >= BLOW and not struck:
				struck = true
				red = ""
				Throne.Once.plays(get_parent(), "frost", Vector2(188, 128), Vector2(94, 72), 7, 90, marker.position, {"z": 0})
				lands(hero, "fist", 4)
			if over:
				_enter("stalks")
		"awaits":
			if sword == null:
				_enter("catches")
			else:
				_looks_at(hero.global_position)
		"catches":                                     # and while he still draws his arm back it is red where he strikes with it
			_looks_at(hero.global_position)
			var on := ms - 120
			if on >= 0 and (red == "fall" or far <= LOSES):
				var all := _long(state) - 120 + _long("fall_up") + BLOW
				if float(on) / all < AIMS or red != "fall":
					_aims(hero, "fall")
				_fills(float(on) / all)
				before = on
			if over:
				_enter("fall_up" if red == "fall" else "stands")


# ---- at three quarters: the throne

func _throws_it(ms: int, k: float, over: bool, hero: Hero, dt: float) -> void:
	var there := Vector2(Throne.SEAT.x, 108)
	var all := _long("heaves") - 76 + BLOW + Throne.Thrown.FLIES              # ms: so long where it comes down is red
	match state:
		"climbs":
			_looks_at(there)
			if _goes(there, RUN * 1.25, dt) or over:
				global_position = there
				_enter("tears")
		"tears":
			aim = 6
			if ms > 170 and Game.now() >= int(told.get("dust", 0)):
				told["dust"] = Game.now() + 90
				Game.shake(2, 120)
				Wattle.dust(get_parent(), Vector2(randf_range(75, 165), randf_range(84, 98)))
			if over:
				seat.turns("stump")
				held = Throne.Thrown.torn(self)
				Game.shake(5, 300)
				_enter("heaves")
		"heaves":
			_looks_at(hero.global_position)
			if ms > 76 and (k < 0.32 or red == ""):
				red = "throne"
				marker.mark(kept(hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.135), Throne.Thrown.R)
			marker.progress = float(ms - 76) / all
			if over:
				_enter("hurls")
		"hurls":
			marker.progress = float(_long("heaves") - 76 + ms) / all
			if ms >= BLOW and not struck:
				struck = true
				held.leaves(marker.position)
			if over:
				_enter("watches")
		"watches":
			marker.progress = float(_long("heaves") - 76 + _long("hurls") + ms) / all
			if over and held == null:
				_enter("draws")
		"draws":                                       # his sword, out of the floor
			_looks_at(hero.global_position)
			if over:
				_rest(60)


func crashes(hero: Hero) -> void:
	## The throne has come down: the sun is out, and Lio's friends are somewhere in the dark.
	held = null
	red = ""
	third = 1
	turn_i = 0
	lands(hero, "throne", 9)
	hall.turns(Throne.Hall.DARK)
	sky.turns("dark")
	var those := mates.duplicate()
	those.shuffle()
	for i in those.size():
		those[i].flung(i)


# ---- Enough Light

func _has_enough(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"whirl_up":                                    # round his head first
			if not struck:
				struck = true
				spiral = Throne.Spiral.turns_round(self, hero, -1.0 if times > 0 else 1.0, _long(state), times > 0)
			_looks_at(hero.global_position)
			if ms >= 280:
				var s := spiral.spot(0.0)
				var q := minf(1.0, (ms - 280.0) / (_long(state) - 280.0))
				var v: float = s[1] - _round() * TAU * 0.6 * (1.0 - q)
				_hangs(v, 13.0 + (float(s[2]) - 13.0) * q * q, 50.0 - 38.0 * q, rad_to_deg(v), 2.0)
			if over:
				_enter("whirls")
		"whirls":
			_looks_at(hero.global_position)
			var s := spiral.spot(spiral.ms())
			_hangs(s[1], s[2], 12.0, rad_to_deg(s[1]) + 70.0 * _round(), 4.0)
			if spiral.ms() >= spiral.ends():
				swung = [s[1], s[2], _round()]
				_enter("swings")
		"swings":                                      # it comes in again, and goes round over his head, ever faster; and there it will come down
			_looks_at(hero.global_position)
			var q := minf(1.0, ms / 286.0)
			var w: float = swung[0] + float(swung[2]) * TAU * (ms * (0.9 + 0.7 * k) / 438.0)
			_hangs(w, 44.0 + (float(swung[1]) - 44.0) * (1.0 - q) * (1.0 - q), 12.0 + 52.0 * q, rad_to_deg(w) + 70.0 * float(swung[2]), 2.0)
			if k < AIMS or red == "":
				red = "slam"
				marker.mark(hero.global_position.clamp(Vector2(Stage.LEFT + 14, Throne.TOP + 16.0), Vector2(Stage.RIGHT - 14, 292)), SLAM)
			marker.progress = float(ms) / (_long(state) + 2 * BLOW)
			if over:
				from = lamp.position
				high_from = lamp.up_
				goal = marker.position
				_looks_at(goal)
				_enter("slams")
		"slams":
			var q := minf(1.0, ms / (2.0 * BLOW))
			lamp.hangs(from.lerp(goal, q), high_from * (1.0 - q * q) + 90.0 * q * (1.0 - q), rad_to_deg((goal - from).angle()), 2.0)
			if not struck:
				marker.progress = float(_long("swings") + ms) / (_long("swings") + 2 * BLOW)
				if q >= 1.0:
					struck = true
					red = ""
					Throne.blast(get_parent(), goal)
					lands(hero, "slam", 7)
			if over:
				_enter("tugs")
		"tugs":                                        # it is stuck there: he is open
			var back := clampf((ms - _long(state) * 0.55) / 100.0, 0.0, 1.0)
			lamp.hangs(goal.lerp(global_position, back), 4.0 + 26.0 * back, 90.0, 9.0 if ms % 160 < 80 and back <= 0.0 else 5.0)
			lamp.visible = back < 1.0
			if over:
				spiral = null
				times += 1
				if times < 2:
					_enter("whirl_up")
				else:
					_rest(rest_ms)


func _round() -> float:
	## Which way it goes round him just now.
	return spiral.dir * (-1.0 if spiral.back else 1.0)


func _hangs(angle: float, far: float, up__: float, leans: float, sag: float) -> void:
	lamp.angle = angle
	lamp.hangs(global_position + Vector2.from_angle(angle) * far * LIES, up__, leans, sag)


# ---- It's Late

func _is_late(ms: int, over: bool, hero: Hero) -> void:
	var all := float(_long("lights_up") + Throne.Lights.WAKES)          # ms: so long it is red round him before they burst out
	match state:
		"lights_up":
			aim = 2
			if red == "":
				red = "light"
				marker.mark(global_position.round(), Throne.Lights.OPENS)
			marker.progress = ms / all
			if over:
				lights = Throne.Lights.streams(self)
				_enter("lights")
		"lights":
			if red == "light":
				marker.progress = (_long("lights_up") + ms) / all
				if ms >= Throne.Lights.WAKES:
					red = ""
					Throne.blast(get_parent(), marker.position, 1)
					lands(hero, "light", 4)
			if lights == null or lights.does == "home":
				_enter("pulls")
		"pulls":
			if lights == null:
				_enter("bursts")
		"bursts":
			if over:
				_rest(rest_ms)


# ---- at two fifths his armour bursts, and it grows light

func _bursts_open(ms: int, over: bool, hero: Hero) -> void:
	aim = 2
	if state == "breaks":
		if ms >= 330 and not struck:
			struck = true
			Game.shake(8, 560)
			for b: Array in BREAKS:
				Throne.Bits.fly(self, global_position, 44.0, Throne.round_(global_position, b[0], b[1]), b[2], "breaks", b[3], [0, 2, 1, 3])
		if over:
			third = 2
			_enter("bares")
		return
	for i in 6:                                        # from all round the hall the Six Peoples send Lio their light
		if ms >= 180 + 110 * i and _first("beam%d" % i):
			Council.Flight.goes(get_parent(), Vector2(Stage.RIGHT + 14 if i % 2 else Stage.LEFT - 14, 170 + 44 * (i / 2)), hero.global_position + Vector2(0, 24), i)
	for m in mates:
		if m.does == "lost":
			m.found()
	if ms >= 940 and _first("now"):
		hall.turns(Throne.Hall.GOLD)
		sky.turns("gold")
		Birthday.say(get_parent(), hero.global_position - Vector2(0, 54), SAID["now"], 900, true)
		Council.Spark.burst(get_parent(), hero.global_position, 20.0, 4, 18, 40.0)
	if over:
		_rest(60)


# ---- No More Mornings

func _no_mornings(ms: int, over: bool, hero: Hero) -> void:
	var many := int(Throne.Net.MANY[mini(times, Throne.Net.MANY.size() - 1)])
	var all := 100 + many * Throne.Net.EACH + 76       # ms: then he is there again,
	var till := int(_long("sheathes") * 0.8)           # and so much later they burst
	match state:
		"net_up":
			_looks_at(hero.global_position)
			if over:
				_enter("gone")
		"gone":
			if not struck:
				struck = true
				net = Throne.Net.lies(get_parent(), hero, times, free)
			if ms >= 166 and sprite.visible:
				sprite.visible = false
				shadow.visible = false
				_is_met(false)
				Throne.Pop.bursts(get_parent(), global_position - Vector2(0, 34))
			while net.many < many and ms >= 100 + net.many * Throne.Net.EACH:
				net.adds()
				if net.many % 3 == 1:
					Game.shake(1, 70)
			net.fill = float(ms) / (all + till)
			if ms >= all:
				_stands_beside(net.spot, hero)
				_enter("sheathes")
		"sheathes":
			if not struck:
				net.fill = float(all + ms) / (all + till)
			if ms >= till and not struck:
				struck = true
				free = net.spot
				net.bursts()
				Game.shake(8, 460)
				scatters(net.holds, free)
				if net.holds(hero.global_position):
					hurts(hero, "gash", hero.global_position - Bargain.way_to(free, hero.global_position) * LIES * 9.0)
				net = null
			if over:
				_enter("sheathed")
		"sheathed":
			if over:
				times += 1
				_enter("net_up" if times < Throne.Net.MANY.size() else "unsheathes")


func _stands_beside(spot: Vector2, hero: Hero) -> void:
	## And there he is again, beside the place that is free.
	global_position = spot
	for a in [-90, -60, -120, -30, -150, 0, 180, 45, 135, 90]:
		var p := spot + Vector2.from_angle(deg_to_rad(a)) * LIES * 44.0
		if ROOM.has_point(p):
			global_position = p.round()
			break
	_looks_at(hero.global_position)
	dir = aim
	Throne.Pop.bursts(get_parent(), global_position - Vector2(0, 34))


# ---- I'll Carry It

func _carries(over: bool, hero: Hero) -> void:
	match state:
		"call_up":
			aim = 2
			if over:
				black = Throne.Black.comes(self)
				sky.turns("sun")
				hall.turns(Throne.Hall.MORNING)
				Game.shake(4, 500)
				_enter("calls")
		"calls":
			if black == null:
				_enter("carried")
			elif black.is_last() and black.does == "flies" and black.left() <= 210:
				_enter("brings")
			else:
				_looks_at(hero.global_position)
		"brings":
			if over:
				_enter("carried")
		"carried":
			if over and black == null:
				_enter("takes")


func has_carried() -> void:
	## It has broken; and where it stood it is the first gold again.
	black = null
	sky.turns("shuts")
	hall.turns(Throne.Hall.GOLD)


# ---- the end

func _ends_so(ms: int, hero: Hero, dt: float) -> void:
	if not struck:
		struck = true
		Birthday.takes_hold(hero)
		from = global_position
		goal = from.clamp(Vector2(Stage.LEFT + 80, 122), Vector2(Stage.RIGHT - 114, 238)).round()
		for m in mates:
			if m.does == "lost":
				m.found()
		var those := mates.duplicate()                      # from the left to the right, or they would run through one another
		those.sort_custom(func(a: Throne.Mate, b: Throne.Mate) -> bool: return a.at.x < b.at.x)
		for i in those.size():
			round_him[those[i].who] = goal + ROUND[i]
	aim = 2
	if ms < 332:
		global_position = from.lerp(goal, 1.0 - pow(1.0 - minf(1.0, ms / 300.0), 2.0)).round()
	elif sprite.visible:
		sprite.visible = false
		shadow.visible = false
		Throne.Kneels.down(self)
	if ms >= T["sun"] and _first("sun"):                    # and the black sun breaks
		if sky.how != "sun":
			sky.turns("breaks")
		hall.turns(Throne.Hall.MORNING)
		Game.shake(3, 700)
	if not (ms > 500 and _leads(hero, dt)):
		if ms > T["hand"] - 60:                             # he waits for Lio
			state_at = Game.now() - (T["hand"] - 60)
		return
	Birthday.he(hero, "idle", 0, 4)
	var over_both := global_position + Vector2(17, -82)
	for s: Array in [["warm", T["warm"], 1000, false], ["too", T["warm"] + 1150, 900, true], ["mae", T["mae"], 900, false], ["home", T["mae"] + 1050, 900, true]]:
		if ms >= int(s[1]) and _first("said " + s[0]):
			Birthday.say(get_parent(), over_both, SAID[s[0]], s[2], s[3], true)
	if ms >= T["light"]:                                    # from his feet up he turns to light
		if _first("light"):
			Council.Spark.burst(get_parent(), global_position, 24.0, 4, 14, 26.0)
		if Game.now() >= int(told.get("mote", 0)) and ms < T["over"] - 500:
			told["mote"] = Game.now() + 190
			Council.Flight.goes(get_parent(), global_position + Vector2(randf_range(-8, 8), 22.0 - 40.0 * clampf((ms - T["light"]) / 1400.0, 0.0, 1.0)), hero.global_position + Vector2(0, 24), 4)
	if ms >= T["over"]:
		dead = true
		hero.set_physics_process(true)
		died.emit()


func _leads(hero: Hero, dt: float) -> bool:
	## Lio goes to him, and round him if he has to. True when he is there.
	var to := global_position + Vector2(35, 3)
	var at := hero.global_position
	if at.distance_to(to) < 1.5:
		hero.global_position = to
		return true
	if at.x < global_position.x + 16.0:
		to = global_position + Vector2(22, 17)
	hero.global_position = at.move_toward(to, Hero.SPEED * dt)
	Birthday.he(hero, "run", Game.now() / 90 % 8, dir8(to - at))
	return false


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	match state:
		"comes", "stalks":
			return int(walked / float(STRIDE["walk"])) % 8
		"runs", "climbs", "centres":
			return int(walked / float(STRIDE["run"])) % 6
		"whirls", "swings":                            # (drawing 0: the lantern goes off straight ahead of him; and on by an eighth of the way round each)
			return posmod(roundi((rad_to_deg(lamp.angle) - dir * 45.0) / 45.0), 8)
		"pulls":
			return mini(2, ms / 167)
		"gone":
			return int(ms >= 83)
		"ends":
			return mini(3, ms / 83)
	var shown: Array = OWN[state][2]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["sits", "cut", "back", "fall", "dawn", "throw", "punch", "slams"] or ending


func _end(_hero: Hero) -> void:
	pass
