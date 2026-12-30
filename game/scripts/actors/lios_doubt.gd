class_name LiosDoubt
extends Boss
## Lio's Doubt (docs/script/arc-8-unite-the-lights.md, chapter 22; docs/characters/villains-and-bosses.md, 2). "They'll leave. Everyone leaves." - "Then I'll ask them to stay." It is the birthday that Lio
## never had, as he dreams it: a table laid for five, and nobody at it but a sixteen-year-old in an apron, with a broom, his mother's scarf and a burnt cake, twice as big as Lio, because that is how big
## a doubt gets. What the fight is made of is in birthday.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-doubt.js):
## The one rule: whoever leaves makes him bigger, and whoever stays makes him smaller. They'll Leave: after some blows the friends stand there with their backs to Lio, and go, each down another street;
## whoever is reached before it is out of the picture has been asked, and stays. First one, then two, then all who are still missing. With two of them at the table he is no bigger than Lio's shoulder is
## high over his own head, with five he is a boy of sixteen, and nobody strikes him any more. No blow ends this fight: below a tenth of his HP he can't fall until all five are there.
## And what he does is all fear, so the answer is each time the one he doesn't expect. Okay, Okay, Okay: one jab, four quick ones, and then he beats the ground all round him, three times, each time further: it
## isn't okay. Second Thoughts: he always does the other half, and then the first one after all, and the other one again; and who strikes him from the first one while he hesitates makes him give it up. Burnt Cake: the
## candle is the fuse, and one can eat it. Don't Go: he comes running after whoever is far away; who stands still makes him stop, whom he can't stop he leaps after, again and again, till he falls over his scarf. Don't
## Look: he hides his face, and the windows look at Lio instead, and stare where he is going. And while somebody is leaving, all that he says to himself comes down at Lio's heels.

## The states of what he does: ms when he is big and when he is smaller, the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [900, 900, "idle", [0]],
	"alone": [2000, 2000, "idle", []],
	"turns": [2300, 2300, "idle", []],
	"answers": [1500, 1500, "idle", []],
	"jab_up": [590, 505, "okay", [0, 1, 2, 2]],
	"again_up": [370, 320, "okay", [1, 2]],
	"jabs": [332, 332, "okay", [3, 4, 5, 6]],
	"beat_up": [720, 625, "beat", [0, 1, 1, 2, 2, 2]],
	"beat_on": [332, 300, "beat", [6, 1, 2, 2]],
	"beats": [498, 498, "beat", [3, 4, 5, 6, 7, 7]],
	"second_up": [760, 640, "second", [0, 1, 2, 2, 2]],
	"or": [520, 445, "second", [3, 4, 4]],
	"other_up": [430, 365, "second", [5]],
	"sweeps": [415, 415, "second", [6, 7, 8, 9, 10]],
	"gives_up": [1300, 1200, "reel", []],
	"toss_up": [415, 360, "toss", [0, 1, 2, 2]],
	"tosses": [249, 249, "toss", [3, 4, 5]],
	"empty": [415, 332, "toss", [5, 6, 6, 7]],
	"go_up": [420, 350, "go", [0, 1, 2, 2]],
	"goes": [3500, 3500, "go", []],
	"stops": [249, 249, "go", [9, 10, 11]],
	"stays": [2400, 2300, "go", []],
	"leap_up": [570, 490, "go", [0, 1, 2, 2, 1, 2]],
	"leaps": [415, 415, "trip", [0, 1, 2, 3, 4]],
	"sprawls": [332, 249, "trip", [4]],
	"lies": [1700, 1600, "trip", []],
	"rises": [332, 332, "trip", [7, 8, 9, 10]],
	"hides": [249, 249, "hide", [0, 1, 2]],
	"hidden": [4400, 4050, "hide", []],
	"peeps": [249, 249, "hide", [5, 5, 6]],
	"leave_up": [501, 501, "leave", [0, 1, 2]],
	"leaves": [9000, 9000, "leave", []],
	"swells": [332, 332, "swell", [0, 1, 2, 3]],
	"grows": [498, 498, "grow", [0, 1, 2, 3, 4, 5]],
	"proud": [1500, 1500, "idle", []],
	"shrinks": [498, 498, "mid_shrink", [0, 1, 2, 3, 4, 5]],
	"reels": [2100, 2000, "reel", []],
	"amazed": [2000, 1900, "reel", []],
	"end_shrinks": [498, 498, "small_shrink", [0, 1, 2, 3, 4, 5]],
	"end_stands": [2100, 2100, "small_idle", []],
	"end_offers": [6500, 6500, "small_offer", []],
	"end_comes": [12000, 12000, "small_walk", []],
	"end_meets": [2600, 2600, "small_offer", []],
	"end_hugs": [5400, 5400, "small_idle", []],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"jab": 0.6, "beat": 1.0, "sweep": 0.9, "cake": 1.0, "leap": 0.9, "look": 0.65, "word": 0.7}
const BLOWS := {"jab": 12, "beat": 28, "sweep": 26, "cake": 28, "leap": 22, "look": 4, "word": 8}         # px: so far it throws Lio
const TURNS := [["jab", "cake", "go", "second", "hide", "jab", "second"], ["hide", "go", "jab", "second", "cake"], ["second", "go", "hide", "jab", "cake"]]       # in turn: alone; with one friend; and smaller
const CLOSE := {"jab": 104.0, "second": 84.0, "cake": 260.0, "go": 640.0, "hide": 640.0}                  # px, over the ground: as near as this he comes first
const OPEN := {"reels": 1.3, "amazed": 1.5, "gives_up": 1.25, "stays": 1.5, "lies": 1.35}               # so much a blow does then
const SCENES := ["waits", "alone", "turns", "answers", "swells", "grows", "shrinks"]                       # (there he can't be hurt)
const HP := 1900
const ROUND := 0.18                                    # of his HP: after so many blows they leave
const STAYS := 0.07                                   # so much one who stays takes from him,
const LEFT := 0.06                                     # and so much it gives him when they are all gone
const LEAST := 0.1                                     # nobody strikes him lower than this
const HEALS := 7                                       # HP: a cake
const SIZE := [1.0, 0.7, 0.37]                         # as he is drawn
const RESTS := [300, 220]                              # ms
const JAB := [136.0, 116.0]                            # px, over the ground, as far as what his broom sweeps up gets
const SWEEP := [128.0, 110.0]
const BEATS := [[60.0, 84.0, 112.0], [54.0, 78.0, 104.0]]                                                  # and all round him, each time further
const POKE := PI / 6.0                                 # to either side
const MANY := 5                                        # so many pokes,
const HALVES := [3, 4]                                 # and so many halves
const STEPS := 16.0                                    # px: with each quick one he comes nearer
const WALKS := [64.0, 58.0, 24.0]                      # px a second, as his feet are drawn
const RUNS := [104.0, 88.0]
const AFAR := 265.0                                    # px: who is further away than this is leaving, surely
const AGAIN := 8000                                    # ms: but he doesn't think so all the time
const LEAPS := [100.0, 90.0]                           # so far he gets,
const FALLS := [52.0, 48.0]                            # and there he comes down,
const TIMES := [2, 3]                                  # and so often, one after another
const HOPS := 12.0
const CAKES := [5, 7]
const EYES := [6, 5, 5, 4, 4, 0]                       # so many of the windows' looks, with so many friends at the table
const WORDS := [1, 2, 2]                               # so many of his doubts come down at once, the first time somebody leaves, the second and the third,
const EACH := 840                                      # ms: so often,
const LIE := 7                                         # and more than that never lie there
const ROOM := Rect2(Stage.LEFT + 34, 118, Stage.BROAD - 68, 162)       # where he stands
const LAND := Rect2(Stage.LEFT + 20, 104, Stage.BROAD - 40, 188)       # where a cake lands

var size := 0                                          # 0 big, 1 smaller, 2 as he is
var field := Birthday.Field.new()
var table := Birthday.Table.new()
var there: Array[int] = []                             # who stands at the table
var leaves_at := 0                                     # his HP, and they leave
var rounds := 0
var moves := 0                                         # since the last time
var asked := 0                                         # who has stayed, this time
var turn_i := 0
var jab_i := 0
var beaten := 0
var swept := 0
var leapt := 0
var shown_at := 0                                      # the red of the next blow, while he still ends the last one
var stare_at := -1
var word_at := -1
var worded := 0
var twin := Boss.Marker.new()                          # where the next blow comes down while the last one still shows
var red: Boss.Marker
var side := 0                                          # which half he thinks of first: his right one, his left one
var sided := 0
var tossed := 0
var had: Array[Vector2] = []                           # where the cakes are
var ran_at := -100000
var stay: Birthday.Stay
var goal := Vector2.ZERO
var from := Vector2.ZERO
var trips := false                                     # nobody was there to leap at
var told := {}                                         # what he has said already
var ending := false
var hug: Birthday.Hug
var met := Vector2.ZERO


func _ready() -> void:
	super()
	high = 34.0
	farewell = "Happy birthday, Lio"
	rest_ms = RESTS[0]
	lingers = 5.2
	for p in Birthday.PICTURES:
		pages.append(Game.tex(Birthday.SHEET % p))
	for f: String in Birthday.FRIENDS:
		pages.append(Game.tex("companions/%s.png" % f))
	for p: Dictionary in Game.data("npc/cast.json")["people"]:
		if p["name"] == "Lio at Sixteen":
			was = p
			pages.append(Game.tex(p["sheet"]))
	max_hp = HP
	hp = max_hp
	leaves_at = roundi(max_hp * (1.0 - ROUND))
	table.field = field
	get_parent().add_child.call_deferred(field)
	get_parent().add_child.call_deferred(table)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	for h: Array in Birthday.HOUSES:
		level.block(h)
	collision_mask |= PEN
	_pen()
	red = marker
	twin.z_index = -1
	twin.radius = 0.0
	twin.landed_at = 0
	get_parent().add_child.call_deferred(twin)
	position = Vector2(120, 150)
	aim = 6                                            # his back to Lio: he looks at the table
	dir = 6
	state = "waits"
	state_at = -1
	remove_from_group("foe")


func _room() -> Rect2:
	return ROOM


func here() -> bool:
	return not dead and not ending and state_at >= 0 and not state in SCENES


func tall() -> float:
	return SIZE[size]


func _act(base: String) -> String:
	## At another size every action is another one.
	if base == "second" and side == 1:
		base = "other"
	return "mid_" + base if size == 1 and info["anims"].has("mid_" + base) else base


func _long(name: String) -> int:
	return int(OWN[name][int(size > 0)])


func _big(q: Array) -> Variant:
	## As he is now.
	return q[int(size > 0)]


func _red() -> Boss.Marker:
	## The other one: the last blow is still white.
	red = twin if red == marker else marker
	return red


# ---- blows

func nearest(at: Vector2) -> Vector2:
	var wide := 9.0 * tall()
	return Vector2(clampf(at.x, global_position.x - wide, global_position.x + wide), clampf(at.y, global_position.y - 4.0, global_position.y + 4.0))


func told_at() -> Vector2:
	return global_position + Vector2(0, -36.0 * tall())


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if not here() or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = BLOWS[move]
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here():
		return
	var room := hp - _least()
	super(clampi(roundi(dmg * float(OPEN.get(state, 1.0))), 0 if room <= 0 else 1, maxi(0, room)), at, tier, stun_ms)
	if state == "or" and ((at - global_position) / Vector2(1, Lesson.FLAT)).dot(_half(0)) > 0.0:         # somebody is there, where he first thought: he can't make up his mind, and now he doesn't have to
		_breaks_off()
		_enter("gives_up")
		_says("NEVER MIND.", 700)


func _least() -> int:
	return roundi(max_hp * LEAST)


func _loses(part: float) -> void:
	var much := mini(roundi(max_hp * part), hp - _least())
	if much > 0:
		hp -= much
		FX.number(get_parent(), global_position + Vector2(0, -84.0 * tall()), much, true)
	flash_until = Game.now() + 66
	hp_changed.emit()


func _breaks_off() -> void:
	## What he was about to do is off.
	marker.visible = false
	twin.visible = false
	stare_at = -1
	word_at = -1
	stay = null
	field.looks(false)
	sprite.position.y = 0.0
	for n in get_tree().get_nodes_in_group("birthday"):
		if n is Birthday.Look or n is Birthday.Stay:
			n.calls_off()


func _clears() -> void:
	_breaks_off()
	for g in ["birthday", "guests"]:
		for n in get_tree().get_nodes_in_group(g):
			if not n.is_queued_for_deletion():
				n.calls_off()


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


func _gait(_far: float) -> bool:
	speed = WALKS[size]
	play(_act("walk"))
	return true


func _says(what: String, holds := 1000) -> void:
	Birthday.say(get_parent(), global_position + Vector2(0, -20.0 - 82.0 * tall()), what, holds)


func _answers(what: String, holds := 900) -> void:
	var hero := Lesson.hero_of(self)
	if hero:
		Birthday.say(get_parent(), hero.global_position + Vector2(0, -58), what, holds, true)


func _first(what: String) -> bool:
	## He hasn't said this yet.
	if told.has(what):
		return false
	told[what] = true
	return true


func _next(hero: Hero) -> void:
	if hp <= leaves_at and moves >= 2:
		_they_leave(hero)
		return
	var far := Lesson.far(hero.global_position, global_position)
	var turns: Array = TURNS[0 if there.is_empty() else 1 if size == 0 else 2]
	attack = turns[turn_i % turns.size()]
	var near := float(CLOSE[attack]) * lerpf(1.0, tall(), 0.6)
	if far > AFAR and Game.now() - ran_at > AGAIN:     # he is leaving, surely
		attack = "go"
	elif state == "rest" and far > near:
		reach = Vector2(1, Lesson.FLAT) * near
		state = "move"
		state_at = Game.now()
		_gait(far)
		return
	else:
		turn_i += 1
	moves += 1
	_begins(hero)


func _begins(hero: Hero) -> void:
	_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
	match attack:
		"jab":
			jab_i = 0
			_jabs(hero, "jab_up")
		"second":
			side = sided % 2
			sided += 1
			swept = 0
			_enter("second_up")
			_halves(0)
		"cake":
			tossed = 0
			had.clear()
			_enter("toss_up")
			_says("HAVE SOME CAKE." if _first("cake") else ["IT'S FINE.", "IT'S SUPPOSED TO LOOK LIKE THAT."][int(size > 0)], 700)
		"go":
			ran_at = Game.now()
			leapt = 0
			_drops()
			_enter("go_up")
			_says("DON'T GO!", 600)
			stay = Birthday.Stay.under(get_parent())
		"hide":
			_drops()
			_enter("hides")
			_says("DON'T LOOK." if _first("look") else "DON'T LOOK AT ME.", 900)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		for i in 5:
			table.lit[i] = true
			Birthday.Guest.comes(self, i, Vector2(Birthday.CHAIRS[i], Birthday.SEAT), 0, Birthday.Guest.SITS)
		_enter("waits")
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	var to := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	velocity = Vector2.ZERO
	if word_at >= 0 and t >= word_at:
		_words_fall(hero)
	match state:
		"waits":
			if over:
				_enter("alone")
		"alone":                                       # one after another
			for g: Birthday.Guest in get_tree().get_nodes_in_group("guests"):
				if g.does == Birthday.Guest.SITS and ms > 120 + [2, 0, 4, 1, 3].find(g.who) * 330:
					g.way = 1 if g.who < 2 or g.who == 2 and ms % 2 == 0 else 2
					g.does_now(Birthday.Guest.SLIPS)
					table.lit[g.who] = false
			if over:
				_enter("turns")
				_says("THEY'LL LEAVE.", 400)
		"turns":
			_face(to)
			if not struck and ms >= 1200:
				struck = true
				_says("EVERYONE LEAVES.", 500)
			if over:
				_enter("answers")
				_answers("THEN I'LL ASK THEM TO STAY.", 1000)
		"answers":
			_face(to)
			if over:
				add_to_group("foe")
				_rest(300)
		"jab_up", "again_up":
			red.progress = k
			if state == "again_up" and ms < 166:
				velocity = (goal - from) / 0.166
			if over:
				_enter("jabs")
		"jabs":
			if not struck and ms >= STEP_MS:
				struck = true
				red.land()
				Birthday.thrust(get_parent(), global_position, _big(JAB), aim * 45.0, rad_to_deg(POKE))
				Game.shake(2, 90)
				if red.holds(hero.global_position):
					harms(hero, "jab", global_position)
			if ms >= STEP_MS * 3:
				jab_i += 1
				if jab_i < MANY:
					_jabs(hero, "again_up")
				else:                                  # and it isn't okay at all
					beaten = 0
					_enter("beat_up")
					_beats()
		"beat_up":
			red.progress = k
			if over:
				_enter("beats")
		"beat_on":
			red.progress = clampf(float(t - shown_at) / (STEP_MS * 2 + _long(state)), 0.0, 1.0)
			if over:
				_enter("beats")
		"beats":
			if not struck and ms >= STEP_MS:
				struck = true
				red.land()
				Birthday.all_round(get_parent(), global_position, _big(BEATS)[beaten])
				if red.holds(hero.global_position):
					harms(hero, "beat", global_position)
				beaten += 1
				if beaten < 3:
					_beats()
			if beaten < 3 and ms >= STEP_MS * 3:
				_enter("beat_on")
			elif over:
				_rest(rest_ms + 260)                   # (out of breath)
		"second_up":
			red.progress = k * 0.75
			if over:
				_enter("or")
				_says("...OR...", 200)
		"or":
			red.visible = ms / STEP_MS % 2 == 0 and k < 0.75
			if over:
				red.visible = false
				_enter("other_up")
				_halves(1)
		"other_up":
			red.progress = clampf(float(t - shown_at) / (STEP_MS * 3 + _long(state)), 0.0, 1.0) if swept else k
			if over:
				_enter("sweeps")
		"sweeps":                                      # and the other half again, for the first one was better after all
			var most: int = _big(HALVES)
			if not struck and ms >= STEP_MS:
				struck = true
				red.land()
				Game.shake(3, 160)
				Birthday.swung(get_parent(), global_position, _big(SWEEP), rad_to_deg(_half(1).angle()), -1 if side else 1)
				if red.holds(hero.global_position):
					harms(hero, "sweep", global_position)
				swept += 1
				if swept < most:
					side = 1 - side
					_halves(1)
					shown_at = t
			if swept < most:
				if struck:
					red.progress = clampf(float(t - shown_at) / (STEP_MS * 3 + _long("other_up")), 0.0, 1.0)
				if ms >= STEP_MS * 4:
					_enter("other_up")
					_says(["NO, WAIT!", "OR NOT?", "YES, NO!"][mini(2, swept - 1)], 260)
			elif over:
				_rest(rest_ms)
		"gives_up", "reels", "amazed":
			if over:
				_rest(260)
		"toss_up":
			_face(to)
			if over:
				_enter("tosses")
		"tosses":
			if not struck and ms >= STEP_MS:
				struck = true
				_tosses(hero)
			if over:
				_face(to)
				_enter("tosses" if tossed < int(_big(CAKES)) else "empty")
		"empty":
			if over:
				_rest(rest_ms)
		"go_up", "goes", "stops", "stays", "leap_up", "leaps", "sprawls", "lies", "rises":
			_runs(hero, ms, over)
		"hides":
			if over:
				_enter("hidden")
				field.looks(true)
				var n := int(EYES[there.size()])
				for i in n:
					Birthday.Look.opens(self, Birthday.Look.beside(hero, 118.0, TAU * i / n + 0.6), 160 + i * 145, t + _long("hidden") - 260)
				stare_at = t + Birthday.Look.FIRST
		"hidden":
			if over:
				_breaks_off()
				_enter("peeps")
			elif stare_at >= 0 and t >= stare_at:
				_stares(hero)
		"peeps":
			if over:
				_rest(rest_ms)
		"leave_up", "leaves", "swells", "grows", "proud", "shrinks":
			_leaves(hero, ms, over)
		_:
			_ends_so(hero, ms, over)


func _drops() -> void:
	## Broom and cake: they are nothing but soot.
	var right := Lesson.toward(dir * PI / 4.0 + PI / 2.0)
	for s in [-1.0, 1.0]:
		Birthday.Once.puff(get_parent(), global_position + right * s * 15.0 * tall() + Vector2(0, (-8.0 if s > 0.0 else -34.0) * tall()))


# ---- Okay, Okay, Okay

func _jabs(hero: Hero, how: String) -> void:
	_face((hero.global_position - global_position) / Vector2(1, Lesson.FLAT))
	dir = aim if jab_i == 0 else dir
	from = global_position
	goal = global_position
	if jab_i > 0:
		dir = aim                                      # (these are too quick to turn first)
		goal = (global_position + Lesson.toward(aim * PI / 4.0) * STEPS).clamp(ROOM.position, ROOM.end)
	_enter(how)
	_red().fan(goal, _big(JAB), Lesson.toward(aim * PI / 4.0), POKE, Lesson.FLAT)
	_says(["IT'S FINE.", "OKAY.", "OKAY.", "OKAY?", "OKAY!"][jab_i], 260)


func _beats() -> void:
	## And then he comes down on the stones, boots, broom and all, and again, and again.
	_red().mark(global_position, _big(BEATS)[beaten])
	shown_at = Game.now()
	_says(["IT'S", "NOT", "OKAY!"][beaten], 420)


# ---- Second Thoughts

func _half(which: int) -> Vector2:
	## Over the ground, to the middle of it: first the one he thinks of, then the other.
	return Vector2.from_angle(aim * PI / 4.0 + (PI / 2.0 if (side == 0) == (which == 0) else -PI / 2.0))


func _halves(which: int) -> void:
	_red().fan(global_position, _big(SWEEP), _half(which) * Vector2(1, Lesson.FLAT), PI / 2.0, Lesson.FLAT)
	dir = aim


# ---- Burnt Cake

func _tosses(hero: Hero) -> void:
	## The first a step from where Lio is going: he is in its ring, and it isn't in his mouth. The others round it, each beside the rings of all the others.
	var first_ := tossed == 0
	var at := hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.34 if first_ else had[0]
	var best := at
	var most := -INF
	for i in 240:
		var p := at + Lesson.toward(randf() * TAU) * (randf_range(18.0, 24.0) if first_ else randf_range(Birthday.Cake.APART, 150.0))
		var q := p.clamp(LAND.position, LAND.end)
		var good := -p.distance_to(q) * 2.0 - maxf(0.0, 40.0 - Lesson.far(q, global_position)) * 3.0
		for h in had:
			good -= maxf(0.0, Birthday.Cake.APART - Lesson.far(q, h)) * 4.0
		good -= maxf(0.0, 17.0 - Lesson.far(q, hero.global_position)) * 6.0 if first_ else Lesson.far(q, hero.global_position) * 0.2
		if good > most:
			most = good
			best = q
	best = best.round()
	had.append(best)
	Birthday.Cake.flies(self, global_position + Lesson.toward(dir * PI / 4.0) * 14.0 + Vector2(0, -44.0 * tall()), best)
	tossed += 1


func is_eaten(cake: Birthday.Cake, hero: Hero) -> void:
	## Nobody has ever done that.
	hero.hp = mini(hero.max_hp, hero.hp + HEALS)
	Game.hero_hp = hero.hp
	var n := FX.DamageNumber.new()
	n.text = "+%d" % HEALS
	n.colour = Color8(0x9C, 0xE0, 0x7C)
	n.position = (cake.position + Vector2(0, -34)).round()
	n.z_index = 50
	get_parent().add_child(n)
	if here() and (state in ["rest", "move", "jab_up", "again_up", "second_up", "or", "other_up", "toss_up", "tosses", "empty", "amazed"]):
		_breaks_off()
		_enter("amazed")
		_says("YOU ATE IT?" if _first("ate") else "AGAIN?", 900)
	else:
		_answers("IT'S RUSTIC.", 500)


# ---- Don't Go

func _runs(hero: Hero, ms: int, over: bool) -> void:
	var by := hero.global_position - global_position
	var far := Lesson.far(hero.global_position, global_position)
	match state:
		"go_up":
			_face(by)
			if over:
				_enter("goes")
		"goes":
			_face(by)
			var near := 26.0 + 6.0 * tall()
			if stay.full() and (far <= near or ms > 1400 and far <= near + 24.0):
				_enter("stops")
				stay.holds_on()
				stay = null
			elif over or not stay.full() and ms > (210 if leapt else 480) and far <= float(_big(LEAPS)) - 8.0:
				_leaps(hero, far)
			elif far > near - 4.0:
				velocity = _way(by) * float(RUNS[mini(size, 1)]) * (Vector2(1, 0.8) if absf(by.y) > absf(by.x) else Vector2.ONE)
		"stops":
			velocity = Vector2.ZERO
			if over:
				_enter("stays")
				_says("YOU STAYED?", 1000)
		"stays":
			if over:
				_drops()
				_rest(260)
		"leap_up":
			red.progress = clampf(float(ms) / _long("leap_up"), 0.0, 1.0)
			if stay and stay.full():                   # (even now)
				red.visible = false
				_enter("stops")
				stay.holds_on()
				stay = null
			elif over:
				from = global_position
				_enter("leaps")
		"leaps":
			var k := clampf(ms / (STEP_MS * 2.0), 0.0, 1.0)
			global_position = from.lerp(goal, k)
			sprite.position.y = -roundf(HOPS * 4.0 * k * (1.0 - k))
			if not struck and k >= 1.0:
				struck = true
				global_position = goal.round()
				if trips:
					Game.shake(4, 220)
					Birthday.Once.puff(get_parent(), global_position + Vector2(0, -2))
				else:
					red.land()
					Birthday.all_round(get_parent(), global_position, _big(FALLS))
					if red.holds(hero.global_position):
						harms(hero, "leap", global_position)
			if over:
				if _goes_on():
					_enter("sprawls")
				else:
					if stay:
						stay.calls_off()
						stay = null
					_enter("lies")
					_says("...OW.", 700)
		"sprawls", "lies":                             # up, and after him
			if over:
				_enter("rises")
		"rises":
			if over:
				if _goes_on():
					_enter("goes")
				else:
					_rest(200)


func _goes_on() -> bool:
	return stay != null and not trips and leapt < int(_big(TIMES))


func _leaps(hero: Hero, far: float) -> void:
	## Whom he can't stop he leaps after, and after that again; and where nobody is he falls over his own scarf.
	var most: float = _big(LEAPS)
	trips = far > most
	leapt += 1
	if trips and stay:
		stay.calls_off()
		stay = null
	var by := (hero.global_position - global_position) / Vector2(1, Lesson.FLAT)
	goal = (global_position + by.limit_length(20.0 if trips else most) * Vector2(1, Lesson.FLAT)).clamp(ROOM.position - Vector2(8, 6), ROOM.end + Vector2(8, 8)).round()
	aim = dir8(by)
	_enter("leap_up")
	if not trips:
		_red().mark(goal, _big(FALLS))
		_says(["WAIT!", "PLEASE!", "DON'T LEAVE!"][mini(2, leapt - 1)], 500)


# ---- Don't Look

func _stares(hero: Hero) -> void:
	## One after another, each where Lio is going.
	var t := Game.now()
	stare_at = t + int(_big(Birthday.Look.EACH))
	var at := hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.44
	var best: Birthday.Look
	for l in get_tree().get_nodes_in_group("birthday"):
		if l is Birthday.Look and l.does == "looks" and t + Birthday.Look.STARES < l.ends + 200 and Lesson.far(l.position, at) < (Lesson.far(best.position, at) if best else 90.0):
			best = l
	if best:
		best.stares()


# ---- They'll Leave

func _they_leave(hero: Hero) -> void:
	_clears()
	asked = 0
	moves = 0
	var missing: Array[int] = []
	for i in 5:
		if not i in there:
			missing.append(i)
	var n := mini(missing.size(), [1, 2, 3][mini(rounds, 2)])
	_enter("leave_up")
	_says(["THEY'LL LEAVE.", "EVEN HE LEFT.", "EVERYONE LEAVES."][mini(rounds, 2)], 900)
	if rounds >= 1 and field.left < 0:
		field.left = Game.now()
	rounds += 1
	var to: Array[Vector2] = []
	var ways := [1, 2, 0]                              # the streets, the one furthest from Lio first
	ways.sort_custom(func(a: int, b: int) -> bool: return hero.global_position.distance_to(_street(a, 0.5)) > hero.global_position.distance_to(_street(b, 0.5)))
	for i in n:
		var best := Vector2.ZERO
		var most := -INF
		for j in 9:
			var p := _street(ways[i], j / 8.0)
			var good := minf(Lesson.far(p, hero.global_position), 150.0) - maxf(0.0, 80.0 - Lesson.far(p, global_position)) * 2.0
			for q in to:
				good -= maxf(0.0, 120.0 - Lesson.far(p, q))
			if good > most:
				most = good
				best = p
		to.append(best)
		Birthday.Guest.comes(self, missing[i], best, ways[i], Birthday.Guest.STANDS)
		Birthday.Once.puff(get_parent(), best + Vector2(0, -8))
	var lie: Array[Vector2] = []                       # and what he says to himself lies in between, and behind them
	for i in n:
		for p: Vector2 in [hero.global_position.lerp(to[i], 0.55), to[i] + Vector2(Birthday.Guest.LEAVES[ways[i]]) * Vector2(48, 40)]:
			if lie.size() < 5 and Lesson.far(p, hero.global_position) > 52.0 and Lesson.far(p, global_position) > 60.0 and lie.all(func(q: Vector2) -> bool: return absf(q.x - p.x) > 80.0 or absf(q.y - p.y) > 50.0):
				Birthday.Blot.runs_out(get_parent(), p, (lie.size() + rounds) % 5, 260 + lie.size() * 160)
				lie.append(p)
	word_at = Game.now() + 550
	worded = 0


func _words_fall(hero: Hero) -> void:
	## And more of it comes down, at Lio's heels (whoever runs on is out of it), and later a second one on the way to whoever is nearest, for as long as somebody is still leaving.
	var go := get_tree().get_nodes_in_group("guests").filter(func(g: Birthday.Guest) -> bool: return g.leaves() and not g.is_queued_for_deletion())
	word_at = Game.now() + EACH if go else -1
	if go.is_empty() or hero.dead:
		return
	var near: Birthday.Guest = go.reduce(func(a: Birthday.Guest, b: Birthday.Guest) -> Birthday.Guest: return a if Lesson.far(a.position, hero.global_position) <= Lesson.far(b.position, hero.global_position) else b)
	var part_ := 138.0 / maxf(1.0, Lesson.far(near.position, hero.global_position))
	for j in int(WORDS[mini(2, rounds - 1)]):
		if j and part_ > 0.75:
			break
		var lie := get_tree().get_nodes_in_group("birthday").filter(func(b: Node) -> bool: return b is Birthday.Blot and not b.is_queued_for_deletion())
		if lie.size() >= LIE:
			lie[0].calls_off()
		var at := hero.global_position.lerp(near.position, part_) if j else hero.global_position + hero.velocity.limit_length(Hero.SPEED) * 0.11
		var best := at
		var most := -INF
		for i in 24:
			var far := randf() * (30.0 if j else 12.0)
			var p := (at + Lesson.toward(randf() * TAU) * far).clamp(Vector2(Stage.LEFT + 34, 104), Vector2(Stage.RIGHT - 34, 290))
			var good := far * -0.4
			for g: Birthday.Guest in go:
				good -= maxf(0.0, Birthday.Blot.RING + 20.0 - Lesson.far(p, g.position)) * 3.0
			for b: Birthday.Blot in lie:
				good -= maxf(0.0, 70.0 - Lesson.far(p, b.position))
			if good > most:
				most = good
				best = p
		Birthday.Blot.falls(self, best, (worded * 2 + rounds) % 5)
		worded += 1


func _street(way: int, k: float) -> Vector2:
	## Where one stands who goes that way.
	var w: float = Birthday.Guest.WAY[way]
	return Vector2(Stage.LEFT - 10.0 + w, lerpf(112.0, 262.0, k)) if way == 1 else Vector2(Stage.RIGHT + 10.0 - w, lerpf(112.0, 262.0, k)) if way == 2 else Vector2(lerpf(-90.0, 330.0, k), Stage.FOOT + 10.0 - w)


func stays(_guest: Birthday.Guest, _hero: Hero) -> void:
	## Somebody has been asked.
	asked += 1
	_loses(STAYS)
	Game.shake(2, 160)


func comes_back(who: int) -> void:
	there.append(who)
	table.lit[who] = true


func _leaves(hero: Hero, ms: int, over: bool) -> void:
	match state:
		"leave_up":
			if over:
				_enter("leaves")
		"leaves":
			var still_ := get_tree().get_nodes_in_group("guests").filter(func(g: Birthday.Guest) -> bool: return g.does != Birthday.Guest.SITS and not g.is_queued_for_deletion())
			if still_:
				return
			for n in get_tree().get_nodes_in_group("birthday"):
				if n is Birthday.Blot:
					n.calls_off()
			leaves_at = maxi(_least(), hp - roundi(max_hp * ROUND))
			turn_i = 0
			if asked == 0:
				hp = mini(max_hp, hp + roundi(max_hp * LEFT))
				hp_changed.emit()
				leaves_at = maxi(_least(), hp - roundi(max_hp * ROUND))
				Game.shake(4, 400)
				_enter("grows" if size == 1 else "swells")
				_says("SEE?", 900)
			elif there.size() >= 5:
				_ends(hero)
			elif size == 0 and there.size() >= 2:
				_enter("shrinks")
			else:
				_enter("reels")
				_says("BUT... WHY?", 900)
		"swells", "grows":
			if over:
				size = 0
				rest_ms = RESTS[0]
				_enter("proud")
		"proud":
			if not struck and ms >= 500:
				struck = true
				_answers("I DIDN'T ASK.", 800)
			if over:
				_rest(200)
		"shrinks":
			if over:
				size = 1
				rest_ms = RESTS[1]
				_enter("end_shrinks" if ending else "reels")
				if not ending:
					_says("BUT... WHY?", 900)


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	match state:
		"goes":
			return 3 + ms / STEP_MS % 6
		"stays":
			return 12 + ms / 167 % 4
		"lies":
			return 5 + ms / 333 % 2
		"hidden":
			return 3 + ms / 250 % 2
		"leaves":
			return 3 + ms / 167 % 4
		"reels", "amazed", "gives_up":
			return ms / 125 if ms < 250 else 2 + ms / 167 % 4
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["jabs", "beats", "sweeps", "leaps", "swells", "grows", "shrinks"] or ending


func _physics_process(dt: float) -> void:
	super(dt)
	if dead or ending or state_at < 0:
		return
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and (get_tree().get_nodes_in_group("birthday") or field.opened >= 0 or twin.visible):
		_clears()


# ---- the end: somebody stays

func _ends(_hero: Hero) -> void:
	_clears()
	ending = true
	remove_from_group("foe")
	hp = _least()
	hp_changed.emit()
	if size == 0:
		_enter("shrinks")
	else:
		_enter("end_shrinks")


func _ends_so(hero: Hero, ms: int, over: bool) -> void:
	match state:
		"end_shrinks":
			if over:
				size = 2
				shadow.texture = blob(17, 5)
				_enter("end_stands")
				_says("YOU'LL LEAVE, TOO.", 900)
		"end_stands":                                  # and he holds out his cake
			_shows(hero.global_position - global_position)
			if over:
				_enter("end_offers")
				stay = Birthday.Stay.under(get_parent(), self)
		"end_offers", "end_comes":
			var by := hero.global_position - global_position
			_shows(by)
			if state == "end_comes":
				velocity = by.normalized() * float(WALKS[2])
				move_and_slide()
			if Lesson.far(hero.global_position, global_position) <= 30.0 and Game.now() >= hero.step_until and hero.toss_from + Hero.TOSS_MS < Game.now():
				stay.calls_off()
				Birthday.takes_hold(hero)
				velocity = Vector2.ZERO
				global_position = global_position.clamp(Vector2(Stage.LEFT + 50, 112), Vector2(Stage.RIGHT - 26, 286)).round()
				from = hero.global_position
				met = global_position - Birthday.Hug.APART
				_enter("end_meets")
			elif over and state == "end_offers":
				_enter("end_comes")
		"end_meets":                                   # Lio goes to him, and round him
			var way := met - hero.global_position
			hero.global_position = hero.global_position.move_toward(met if hero.global_position.x < global_position.x - 12.0 or way.length() < 6.0 else Vector2(global_position.x - 14.0, global_position.y + 13.0),
				Hero.SPEED * get_physics_process_delta_time())
			Birthday.he(hero, "run", ms / 90 % 8, dir8(way) if way.length() > 4.0 else 0)
			_face(hero.global_position - global_position)
			if way.length() < 1.0 or over:
				hero.global_position = met.round()
				_hugs(hero)
		"end_hugs":
			Birthday.he(hero, "idle", 8, 0)
			if not struck and ms >= 1500:
				struck = true
				field.dawns(global_position + Vector2(-10, -14))
				for g: Birthday.Guest in get_tree().get_nodes_in_group("guests"):
					g.cheers = true
			if not told.has("birthday") and ms >= 3300:
				told["birthday"] = true
				Birthday.say(get_parent(), Vector2(120, 96), "HAPPY BIRTHDAY, LIO!", 1700, true)
			if over:
				_lets_go()


func _shows(way: Vector2) -> void:
	## As _face, but one sees who he is.
	_face(way if way.y >= -4.0 else Vector2(way.x, 0.0) if absf(way.x) > 14.0 else Vector2.DOWN)


func _hugs(_hero: Hero) -> void:
	_enter("end_hugs")
	sprite.visible = false
	shadow.visible = false
	hp = 0
	hp_changed.emit()
	hug = Birthday.Hug.new()
	hug.position = met + Birthday.Hug.APART
	hug.z_index = 1                                    # (over Lio, whoever stands lower)
	get_parent().add_child(hug)


func _lets_go() -> void:
	## And there he is: sixteen, and it is only a cake.
	hug.queue_free()
	freed = Freed.new()
	freed.entry = was
	freed.facing = "down"
	add_child(freed)
	global_position = met + Birthday.Hug.APART + Vector2(5, 0)
	shadow.visible = true
	shadow.texture = blob(19, 5)
	dead = true
	died.emit()


func _end(hero: Hero) -> void:
	## Lio stands beside him, for as long as he likes.
	if hero:
		Birthday.he(hero, "idle", Game.now() / 140 % 10, 0)
