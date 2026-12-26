class_name ShadowLio
extends Boss
## Shadow Lio (docs/script/arc-9-once-and-for-all.md, chapter 26; docs/characters/villains-and-bosses.md, 2). The Book makes Lio an offer: it ends all this, now, and the price is only he. What then runs off its pages is
## Lio as he would be if he had said yes: older, in the black of a Keeper, stronger than anybody, and alone. What the fight is made of is in bargain.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-bargain.js):
## The one rule: he has done it all by himself, so there is nobody behind him. Behind Lio there are six, and each has brought a lamp. In their light he throws six shadows. Two of the six have an arm raised; their shadow
## of him is long and dark, and its edge has the colour of their light. Whoever stands in it has him between himself and that one; and when Lio strikes from there, both do, and he was looking the wrong way.
## His five moves are what the Book says. No More Waiting: he is there at once, and cuts, and cuts back, and swings the lantern once round himself; at his feet it is safe. Your Friends Will Fall: he pours black fire over one of
## the six, and over another; that one holds, so the place is behind him. Just Like You: he does what Lio does, on the other side of the middle, and cuts what lies between them; so it is Lio who decides whom he runs into. I Can
## End This Now: nine percent, ninety-nine, and so on: the Book writes at his side, its pages turn black, and what it writes goes round him; then he throws all of it. A blow from behind, and it is nothing. The Offer: a button as wide as the floor. A name writes itself on it, and then it holds. There is
## another one, small and plain. Who signs gets a glimpse of what he would have had, and is alone for a while.
## At half his strength the Book asks the six. In the end there is no small button any more: then it takes a NO.

const MID := Bargain.MID
const LIES := Vector2(1, Bargain.FLAT)                 # the ground lies so flat
const SAID := {"nobody": "HE'S GOT NOBODY BEHIND HIM, KID.", "you": "YOU DO.", "all": "HE DOES WHAT YOU DO!", "other": "THE OTHER ONE, KID!", "hello": "HELLO,", "price": "ONLY YOU.", "no": "NO.", "fail": "THEY'LL FAIL YOU.",
	"listen": "I'M JUST NOT AGREEING.", "terms": "SORRY. TERMS CHANGED.", "alone": "YOU. ALONE.", "will": "THEY WILL FAIL YOU.", "carried": "THEY CARRIED ME DOWN A MOUNTAIN.", "book": "DID WE BEAT A BOOK?", "one": "WE SAID NO TO ONE."}
const NAMES := {"waiting": "NO MORE WAITING.", "fall": "YOUR FRIENDS WILL FALL.", "mirror": "JUST LIKE YOU.", "end": "I CAN END THIS NOW.", "offer": "ONLY YOU."}
## The states: ms in the first half and in the second; the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [5900, 5900, "form", [0, 1, 2, 3, 4, 5, 6, 7]],
	"stalk": [900, 760, "walk", []],
	"gathers": [170, 150, "cut_windup", [0]],
	"dash": [250, 250, "dash", [0, 1, 2]],
	"cut_up": [600, 520, "cut_windup", [0, 1, 2, 2]],
	"cut": [415, 415, "cut", [0, 1, 2, 3, 4]],
	"back_up": [250, 200, "back_windup", [0]],
	"back": [415, 415, "back", [0, 1, 2, 3, 4]],
	"swing_up": [300, 230, "swing", [0]],
	"swing": [498, 498, "swing", [0, 1, 2, 3, 4, 5]],
	"pour_up": [820, 730, "pour_windup", [0, 1, 2, 2]],
	"pour": [500, 500, "pour", [0, 1, 2, 3, 2, 3]],
	"glides": [420, 380, "dash", [0, 1, 1, 2]],
	"mirrors": [640, 540, "walk", []],
	"mirror_up": [700, 640, "cut_windup", [0, 1, 2, 2]],
	"mirror_cut": [415, 415, "cut", [0, 1, 2, 3, 4]],
	"raise": [668, 560, "raise", [0, 1, 2, 3]],
	"counts": [2400, 2000, "hold", []],
	"full": [900, 820, "hold", []],
	"fell": [498, 498, "fell", [0, 1, 2, 3, 4, 5]],
	"stuck": [760, 560, "fell", [5]],
	"sinks": [332, 332, "form", [5, 3, 1, 0]],
	"rises": [415, 415, "form", [0, 1, 3, 5, 7]],
	"offers": [668, 668, "offer", [0, 1, 2, 3]],
	"offered": [9000, 9000, "offered", []],
	"signed": [1300, 1300, "offered", []],
	"refused": [501, 501, "refused", [0, 1, 2]],
	"caught": [900, 900, "", []],
	"reels": [332, 332, "reel", [0, 1, 2, 3]],
	"dazed": [1500, 1350, "dazed", []],
	"asks": [5300, 5300, "offered", []],
	"last": [60000, 60000, "offered", []],
	"ends": [60000, 60000, "kneel", []],
}
const HP := 2700
const HARM := {"cut": 0.9, "back": 0.9, "swing": 0.8, "fire": 0.8, "mirror": 0.95, "fell": 1.7, "paint": 0.75, "accept": 1.6}
const KNOCKS := {"cut": 18, "back": 20, "swing": 28, "fire": 16, "mirror": 18, "fell": 32, "paint": 10, "accept": 6}
const TURNS := [["waiting", "fall", "end", "waiting", "mirror", "offer"], ["mirror", "waiting", "end", "fall", "waiting", "offer"]]
const RESTS := [560, 400]                              # ms
const ROOM := Rect2(16, 94, 208, 202)                  # where his feet go
const PACE := 72.0                                     # px a second: so far he gets with his walk, drawn 12 times a second,
const LOOP := 6.0                                      # and so far with a drawing of it
const NEAR := 50.0                                     # px, over the ground: so close he cuts
const HALT := 38.0                                     # and so close he comes with his dash
const LUNGE := 9.0                                     # px: a step he makes into it
const CUT := [62.0, 70.0]                              # px: so far his sword reaches, there and back,
const CUT_WIDE := 75.0                                 # degrees: and so far round, to either side
const RING := [27.0, 74.0]                             # px: between these two the lantern goes round
const BLOW := 83                                       # ms: and there it comes down
const POURS := [3, 4]                                  # times
const POUR_WIDE := 30.0                                # degrees, to either side
const PAST := 32.0                                     # px: so far beyond the lamp the fire goes
const BURNS := 420                                     # ms
const CUTS := 3                                        # times he cuts what lies between them
const BAND := 18.0                                     # px to either side
const BEYOND := 26.0                                   # px: so far past Lio
const GLIDES := 165.0                                  # px a second
const MEETS := 27.0                                    # px, over the ground: so close to one of the six he runs into him
const TURNS_BY := 2.5                                  # radians a second, as his sword grows
const STAGE := Vector2(120, 105)                       # at the head of the button
const WRITES := [760, 680]                             # ms: a letter is on its way,
const BETWEEN := 230                                   # and then the next
const CLOSES := [900, 820]
const HOPS := 240                                      # ms: later on the small one hops off once,
const TERMS := 2900                                    # and so much is left then at the least
const ALONE := 6000                                    # ms: whoever has signed has nobody
const OPEN := 1.35                                     # so much a blow does while he reels
const SHARE := 0.026                                   # so much of him goes when one of the six strikes him,
const REFUSED := 0.024                                 # and when Lio takes the small button
const RECOVERS := [10500, 8500]                        # ms: then that one can again,
const LULL := [3600, 2900]                             # and the next two raise their arms
const LAST := 3300                                     # ms: his last offer
const T := [600, 1900, 3800, 6300, 8000, 9100, 10800, 12300, 14200]            # ms, at the end: he cracks; they will; they did; he crumbles; it flees; a book; no to one; the dome opens; it is over

var place := Bargain.Place.new()
var shades := Bargain.Shades.new()
var book := Bargain.Book.new()
var flood := Bargain.Ink.new()                         # all of it
var ink := Bargain.Ink.new()                           # the last stroke of it
var number := Bargain.Number.new()
var lines: Bargain.Lines
var cracks := Bargain.Cracks.new()
var lamps: Array[Bargain.Lamp] = []
var mates: Array[Bargain.Mate] = []
var raised: Array[int] = []                            # who of them has an arm up
var rests := [0, 0, 0, 0, 0, 0]                        # until then this one can't
var ready_at := 0
var useless := 0                                       # since then nobody could stand in their shadows
var lio_in := -1                                       # in whose shadow of him Lio stands
var turn_i := 0
var from := Vector2.ZERO
var goal := Vector2.ZERO
var then := ""                                         # what he does once he has risen again
var way := Vector2.DOWN                                # over the ground: where he strikes
var by := 0                                            # who has come up behind him
var walked := 0.0
var times := 0
var poured := -1                                       # over whom
var count := -1
var flakes_at := 0
var round_ := 1                                        # so he goes round the ring, from one of the six to the next
var offer: Bargain.Offer
var closing: Bargain.Closing
var strokes: Array = []
var stands_since := -1                                 # on the small one
var hopped := false
var grace := 0                                         # ms
var deals := 0                                         # how often he has signed
var asked := false                                     # the six have been asked
var blows := 0
var last_row := 0
var told := {}
var ending := false
var mark_up: Array = []
var mark_word := ""


func _ready() -> void:
	super()
	high = 26.0
	farewell = "Only you? All of us."
	rest_ms = RESTS[0]
	for p in Bargain.PICTURES:
		pages.append(Game.tex(Bargain.SHEET % p))
	for p in ["lamp", "glow", "spark"]:
		pages.append(Game.tex(Council.SHEET % p))
	for w in Bargain.WHO:
		pages.append(Game.tex("companions/%s.png" % w))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	max_hp = HP
	hp = max_hp
	for c in get_children():
		if c is CollisionShape2D:
			box = Vector2(18, 8)
			c.shape.size = box
	shades.it = self
	cracks.it = self
	sprite.add_child(cracks)
	lines = Bargain.Lines.round_(self)
	var frame := Rampart.Frame.new()
	frame.low = 304.0
	for n: Node in [place, shades, book, flood, ink, number, frame]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([0, 0, 240, Bargain.TOP])
	_sets_up.call_deferred()
	position = Vector2(120, 146)
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	play("form")
	sprite.visible = false
	shadow.visible = false
	remove_from_group("foe")


func _sets_up() -> void:
	for i in 6:
		lamps.append(Bargain.Lamp.stands(get_parent(), i))
		mates.append(Bargain.Mate.stands(self, i))
		rests[i] = -1000 - randi() % 500
	flood.strokes(Vector2(120, 40), Vector2.DOWN, 40, 18)                         # (drawn once behind the closed screen: a shader first used in the fight halts it)
	var hero := Lesson.hero_of(self)
	if hero:
		hero.swung.connect(_swung)


func _room() -> Rect2:
	return ROOM


func half() -> int:
	return int(asked)


func least() -> int:
	return 1 if asked else max_hp / 2


func here() -> bool:
	return not dead and not ending and state_at >= 0 and state != "waits"


func casts() -> bool:
	## He stands in their light.
	return state_at >= 0 and not dead and not state in ["waits", "sinks", "last", "ends"] and not (state == "rises" and Game.now() - state_at < 250)


func _long(name: String) -> int:
	return int(OWN[name][half()])


func says(what: String, at: Vector2, holds := 900, ours := false) -> void:
	Birthday.say(get_parent(), at, what, holds, ours)


func over_him() -> Vector2:
	return Vector2(global_position.x, 18.0 if global_position.y < 192.0 else global_position.y - 98.0)           # (nobody can read it on white paper)


func ours(what: String, hero: Hero, holds := 900) -> void:
	## Over Lio; or below him, if it would run across the other one's legs there.
	var at := hero.global_position + Vector2(0, -46)
	var it := global_position
	if is_instance_valid(offer):
		at.y = 18.0
	elif sprite.visible and at.y < it.y + 2.0 and at.y > it.y - 88.0 and absf(at.x - it.x) < what.length() * 3.2 + 18.0 and at.y < 220.0:
		at.y = hero.global_position.y + 10.0
	says(what, at, holds, true)


func told_at() -> Vector2:
	return global_position + Vector2(0, -44)


func mark_of(k: int) -> Vector2:
	## Where one of the six cracks is in the drawing that is up (0 to 5), or the flame of his lantern (6), or the point of his sword (7), seen from his feet; INF if one can't see it.
	if up.is_empty():
		return Vector2.INF
	if mark_up != up:
		mark_up = up.duplicate()
		var words: PackedStringArray = info["marks"][up[0]][up[1]].split(" ")
		mark_word = words[mini(int(up[2]), words.size() - 1)]
	var w := mark_word.substr(k * 4, 4)
	return Vector2.INF if w.begins_with(".") else Vector2(int(w.substr(0, 2)) - 50, -int(w.substr(2, 2)))


# ---- the six

func useful(i: int) -> bool:
	## Lio can get into that shadow.
	return Rect2(12, 92, 216, 206).has_point(global_position + Bargain.away(global_position, Bargain.LAMPS[i]) * LIES * 27.0)


func _two() -> Array:
	## Who has rested longest; and one who doesn't stand next to him, so that the way round isn't far.
	var can := range(6).filter(func(i: int) -> bool: return lamps[i].lit() and Game.now() >= int(rests[i]) and mates[i].does == "stands" and useful(i))
	can.sort_custom(func(a: int, b: int) -> bool: return int(rests[a]) < int(rests[b]))
	if can.is_empty():
		return []
	for j: int in can:
		if Bargain.apart(can[0], j) >= 2:
			return [can[0], j]
	return can.slice(0, 2)


func _raises(i: int) -> void:
	if not i in raised:
		raised.append(i)
	mates[i].raises()
	lamps[i].high = true


func _lowers(but := -1) -> void:
	for i in raised.duplicate():
		if i != but:
			raised.erase(i)
			mates[i].lowers()
			lamps[i].high = false


func shadow_of(p: Vector2) -> int:
	## In whose shadow of him that is, if that one has his arm raised.
	for i in raised:
		if lamps[i].lit() and Bargain.shades(global_position, Bargain.LAMPS[i], p):
			return i
	return -1


func _who_is_ready(hero: Hero) -> void:
	var t := Game.now()
	var was := lio_in
	lio_in = -1
	if not casts() or state in ["caught", "reels", "dazed", "asks", "refused", "signed"]:
		return
	for i in raised.duplicate():
		if not lamps[i].lit():
			raised.erase(i)
			mates[i].lowers()
			lamps[i].high = false
	if raised.is_empty():
		if t >= ready_at:
			for i: int in _two():
				_raises(i)
			useless = t
	elif raised.any(func(i: int) -> bool: return useful(i)) or state in ["pour_up", "pour"]:
		useless = t
	elif t - useless > 600:                            # he has gone where they are no use: two others
		_lowers()
	lio_in = shadow_of(hero.global_position)
	if lio_in >= 0 and lio_in != was:
		lamps[lio_in].flares()
	if not raised.is_empty() and not told.has("nobody") and state != "waits":
		told["nobody"] = t
		ours(SAID["nobody"], hero)
	if told.has("nobody") and not told.has("you") and t - int(told["nobody"]) > 3300 and not raised.is_empty():
		told["you"] = true
		ours(SAID["you"], hero)


func _caught(i: int) -> void:
	## Lio before him, and one of the six behind him. He has seen only one of the two.
	if state in ["caught", "reels", "dazed"] or not here():
		return
	if state in ["raise", "counts", "full"]:
		number.shows(4, 1000)
		for n in 5:
			Bargain.Blot.falls(get_parent(), global_position + Vector2(randf_range(-26, 26), randf_range(-14, 14)))
		Bargain.Flake.rises(get_parent(), global_position + Vector2(0, -60), 10, 10.0, 50.0)
	_off()
	_lowers(i)
	_raises(i)
	by = i
	velocity = Vector2.ZERO
	state = "caught"
	state_at = Game.now()
	mates[i].comes()


func struck_by(i: int) -> void:
	if not here() or state != "caught":
		return
	_lowers()
	mates[i].does = "strikes"
	rests[i] = Game.now() + int(RECOVERS[half()])
	cracks.opens(i)
	Game.shake(5, 260)
	stop_until = Game.now() + 100
	flash_until = Game.now() + 66
	FX.impact(get_parent(), "slash-hit", global_position + Vector2(0, -34))
	Council.Spark.burst(get_parent(), global_position, 44.0, i, 14, 36.0)
	Bargain.Flake.rises(get_parent(), global_position, 6)
	from = global_position
	goal = (from + Bargain.away(from, Bargain.LAMPS[i]) * LIES * 7.0).clamp(ROOM.position, ROOM.end)
	_enter("reels")
	_loses(SHARE)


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
	var hero := Lesson.hero_of(self)
	var i := shadow_of(hero.global_position) if hero else -1
	var room := hp - least()
	if room > 0:
		super(clampi(roundi(dmg * (OPEN if state in ["reels", "dazed"] else 1.0)), 1, room), at, tier, stun_ms)
	if i >= 0:
		_caught(i)


func _loses(part: float) -> void:
	var much := mini(roundi(max_hp * part), hp - least())
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), (told_at() + Vector2(0, -30)).round(), much, true)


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
	## Whatever is on its way comes to nothing.
	marker.visible = false
	marker.tone = Marker.RED
	if flood.landed_at < 0:
		flood.visible = false
	if number.until < 0:
		number.visible = false
	lines.stops()
	book.blanks()
	for g in ["strokes", "flames"]:
		for n in get_tree().get_nodes_in_group(g):
			n.queue_free()
	strokes.clear()
	closing = null
	if is_instance_valid(offer):
		offer.rolls_up()
	offer = null
	stands_since = -1
	poured = -1
	for m in mates:
		if m.does == "holds":
			m.turns("stands")
	sprite.position.y = 0.0


func _next(hero: Hero) -> void:
	rest_ms = RESTS[half()]
	if hp <= least():
		_asks_or_ends()
		return
	var turns: Array = TURNS[half()]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	times = 0
	if attack == "fall" and not lamps.any(func(l: Bargain.Lamp) -> bool: return l.lit()):
		attack = "waiting"                             # (just now there is nobody who could fall)
	if raised.is_empty() and attack != "waiting":      # the greater the move, the more it takes to have nobody
		ready_at = mini(ready_at, Game.now())
	match attack:
		"waiting":
			if not told.has("waiting%d" % half()):
				told["waiting%d" % half()] = true
				says(NAMES[attack], over_him(), 700)
			_enter("stalk")
		"fall":
			says(NAMES[attack], over_him(), 800)
			_pours(hero)
		"mirror":
			says(NAMES[attack], over_him(), 800)
			from = global_position
			goal = mirrored(hero.global_position)
			_enter("glides")
		"end":
			says(NAMES[attack], over_him() if global_position.y >= 206.0 else Vector2(120, 284), 700)       # (over him it counts)
			way = _toward(hero)
			count = -1
			_enter("raise")
		"offer":
			_sinks_to(STAGE, "offers")


func _asks_or_ends() -> void:
	_off()
	_lowers()
	remove_from_group("foe")
	if asked:
		ending = true
		_sinks_to(STAGE, "last")
	else:
		_sinks_to(MID, "asks")


func _sinks_to(to: Vector2, next: String) -> void:
	## Into his own ink, and out of it somewhere else.
	from = global_position
	goal = to
	then = next
	_enter("sinks")
	Bargain.Blot.falls(get_parent(), from, 1400)


func _makes_room() -> void:
	## The Book is white, and he is black; it hovers beside him, not behind him. And to write for him it comes to where he is.
	var at := goal if state in ["sinks", "rises"] else global_position
	if state in ["raise", "counts", "full"] or book.page == 5 or state == "fell" and not struck:                   # (and there it stays till all has run off it)
		book.goal = global_position + Vector2(side() * Bargain.Book.NEAR, 0)
		return
	if state == "waits" or state == "ends" and Game.now() - state_at > int(T[3]) + 1300 or at.y > 206.0 or absf(at.x - 120.0) > 62.0:
		book.beside = 0.0
	elif book.beside == 0.0:
		book.beside = Bargain.Book.ASIDE * (-1.0 if at.x >= 120.0 else 1.0)
	book.goal = Bargain.Book.AT + Vector2(book.beside, 0)


func side() -> float:
	## Where there is more room beside him.
	return 1.0 if global_position.x <= 120.0 else -1.0


func _toward(hero: Hero) -> Vector2:
	var to := (hero.global_position - global_position) / LIES
	return to.normalized() if to.length() > 2.0 else Vector2.DOWN


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	var hero := Lesson.hero_of(self)
	if hero == null or state_at < 0:
		return
	_makes_room()
	if hero.dead:
		if not ending and state != "waits":
			_off()
			_lowers()
		return
	if here() and hp <= least() and not state in ["caught", "reels", "sinks", "rises", "asks"]:
		_asks_or_ends()
		return
	_who_is_ready(hero)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var k := clampf(float(ms) / _long(state), 0.0, 1.0)
	var over := ms >= _long(state)
	velocity = Vector2.ZERO
	match state:
		"waits":
			_waits(ms, hero, over)
		"stalk", "gathers", "dash", "cut_up", "cut", "back_up", "back", "swing_up", "swing":
			_waits_no_more(ms, k, over, hero)
		"pour_up", "pour":
			_burns(ms, k, over, hero)
		"glides", "mirrors", "mirror_up", "mirror_cut":
			_does_as_he_does(ms, k, over, hero)
		"raise", "counts", "full", "fell", "stuck":
			_can_end_it(ms, k, over, hero)
		"sinks":
			shadow.visible = false
			if over:
				global_position = goal
				aim = 2
				dir = 2
				_enter("rises")
				Bargain.Blot.falls(get_parent(), goal, 1400)
		"rises":
			shadow.visible = ms > 200
			if over:
				_enter(then)
				if then == "offers":
					book.flips()
					offer = Bargain.Offer.lies(get_parent(), deals)
					says(SAID["price"], over_him(), 900)
					hopped = false
					grace = 0
				elif then == "last":
					_offers_again()
					says(SAID["alone"], over_him(), 1200)
		"offers":
			aim = 2
			if over:
				_enter("offered")
				offer.no = offer.spot_far_from(hero.global_position)
				if not told.has("other"):
					told["other"] = true
					ours(SAID["other"], hero)
		"offered":
			_offers(ms, hero)
		"signed":
			if over:
				_rest(rest_ms)
		"refused":
			if ms >= 250 and is_instance_valid(offer):
				Game.shake(5, 300)
				offer.bursts()
				offer = null
			if over:
				_enter("dazed")
		"caught":
			if over:                                   # (he has not come: the way was barred)
				struck_by(by)
		"reels":
			global_position = from.lerp(goal, minf(1.0, k * 1.6)).round()
			if over:
				_enter("dazed")
		"dazed":
			if over:
				ready_at = t + int(LULL[half()])
				_rest(rest_ms)
		"asks":
			_asks(ms, hero, over)
		"last":
			_last_offer(ms)
		"ends":
			_ends_so(ms, hero)


func _waits(ms: int, hero: Hero, over: bool) -> void:
	## Six lights; it comes down; hello, Lio; only you; no.
	for i in 6:
		if lamps[i].lit_at < 0 and ms >= 250 + 150 * i:
			lamps[i].lights()
	if ms >= 1150 and book.came < 0:
		book.comes()
	if ms >= 1950 and not told.has("hello"):
		told["hello"] = true
		says(SAID["hello"], Vector2(96, 98), 700)
		Bargain.Name.writes(get_parent(), Vector2(119, 91))
	if ms >= 3150 and not told.has("price"):
		told["price"] = true
		says(SAID["price"], Vector2(120, 98), 650)
	if ms >= 4050 and not told.has("no"):
		told["no"] = true
		says(SAID["no"], hero.global_position + Vector2(0, -46), 700, true)
	if ms >= 4350 and not told.has("ink"):
		told["ink"] = true
		Bargain.Stream.runs(get_parent(), global_position)
	if ms >= 4560:
		sprite.visible = true
		shadow.visible = ms > 5200
	if ms >= 4560 and ms % 200 < 17:
		Bargain.Flake.rises(get_parent(), global_position, 1, 16.0, 30.0)
	if over:
		add_to_group("foe")
		ready_at = Game.now() + 2400
		_rest(150)


# ---- No More Waiting

func _aims_a_cut(hero: Hero, r: float, step := LUNGE) -> void:
	way = _toward(hero)
	_face(way)
	from = global_position
	goal = (from + way * LIES * step).clamp(ROOM.position, ROOM.end)
	marker.fan(goal, r, way * LIES, deg_to_rad(CUT_WIDE))
	marker.tone = Marker.RED


func _waits_no_more(ms: int, k: float, over: bool, hero: Hero) -> void:
	var far := Lesson.far(global_position, hero.global_position)
	match state:
		"stalk":
			if far > NEAR:
				velocity = global_position.direction_to(hero.global_position) * PACE
				walked += PACE / 60.0
				_face(velocity)
			if far <= NEAR:
				_enter("cut_up")
			elif over:
				_enter("gathers")
		"gathers":
			_face(hero.global_position - global_position)
			if over:
				way = _toward(hero)
				from = global_position
				goal = (hero.global_position - way * LIES * HALT).clamp(ROOM.position, ROOM.end)
				_enter("dash")
		"dash":
			global_position = from.lerp(goal, 1.0 - pow(1.0 - k, 2.2)).round()
			if ms % 66 < 17:
				Bargain.Blot.falls(get_parent(), global_position, 900)
			if over:
				_enter("cut_up")
		"cut_up":
			if k < 0.35 or not marker.visible:
				_aims_a_cut(hero, CUT[0])
			marker.progress = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("cut")
		"cut", "back":
			_cuts_at(ms, over, hero)
		"back_up":
			marker.progress = float(415 - BLOW - 66 + ms) / (415 - 66 + _long(state))
			if over:
				_enter("back")
		"swing_up":
			marker.progress = float(415 - BLOW - 66 + ms) / (415 - 66 + _long(state))
			if over:
				_enter("swing")
		"swing":
			if not struck:
				marker.progress = 1.0
			if ms >= BLOW and not struck:
				struck = true
				marker.land()
				Game.shake(3, 200)
				Bargain.Whirl.round_(get_parent(), global_position)
				if marker.holds(hero.global_position):
					hurts(hero, "swing", global_position)
			if over:
				if half() == 1 and times == 0:         # later on he is not done with that
					times = 1
					_enter("gathers")
				else:
					_rest(rest_ms)


func _cuts_at(ms: int, over: bool, hero: Hero) -> void:
	var first := state == "cut"
	if not struck:
		global_position = from.lerp(goal, clampf(float(ms) / BLOW, 0.0, 1.0)).round()
	if ms >= BLOW and not struck:
		struck = true
		global_position = goal
		marker.land()
		Game.shake(2, 140)
		for i in 3:
			Bargain.Blot.falls(get_parent(), goal + way.rotated(deg_to_rad(-55.0 + 55.0 * i)) * LIES * randf_range(34, 54))
		if marker.holds(hero.global_position):
			hurts(hero, "cut" if first else "back", global_position)
	if struck and ms >= BLOW + 66 and marker.landed_at >= 0 and not (first and times == 1):
		if first:                                      # and back again, at where Lio is now
			_aims_a_cut(hero, CUT[1])
		else:                                          # and once round himself
			marker.mark(global_position, RING[1])
			marker.hole = RING[0]
			marker.tone = Marker.RED
	if struck and marker.landed_at < 0:
		marker.progress = float(ms - BLOW - 66) / (415 - 66 + _long("back_up" if first else "swing_up"))
	if over:
		if first and times == 1:
			_rest(rest_ms)
		else:
			_enter("back_up" if first else "swing_up")


# ---- Your Friends Will Fall

func _angle_to(p: Vector2, q: Vector2) -> float:
	## As he sees it: from one place to the other, round him.
	return ((p - global_position) / LIES).angle_to((q - global_position) / LIES)


func _pours(hero: Hero) -> void:
	## Over whom Lio is nearest to, as he sees it; and then over the next, always on round the ring: first to the side to which Lio has gone.
	var best := -1
	if poured < 0:
		for i in 6:
			if lamps[i].lit() and (best < 0 or absf(_angle_to(hero.global_position, Bargain.LAMPS[i])) < absf(_angle_to(hero.global_position, Bargain.LAMPS[best]))):
				best = i
	else:
		if times == 1:
			round_ = 1 if _angle_to(Bargain.LAMPS[poured], hero.global_position) >= 0.0 else -1
		best = Bargain.ROUND[posmod(Bargain.ROUND.find(poured) + round_, 6)]
	if best < 0 or not lamps[best].lit():              # nobody has a light
		poured = -1
		_rest(rest_ms)
		return
	poured = best
	times += 1
	way = ((Bargain.LAMPS[best] - global_position) / LIES).normalized()
	aim = Actor.dir8(way)
	_lowers(best)
	_raises(best)
	mates[best].holds()
	_enter("pour_up")
	marker.fan(global_position, maxf(84.0, Lesson.far(global_position, Bargain.LAMPS[best]) + PAST), way * LIES, deg_to_rad(POUR_WIDE))
	marker.tone = Marker.RED


func _burns(ms: int, k: float, over: bool, hero: Hero) -> void:
	aim = Actor.dir8(way)
	if state == "pour_up":
		marker.progress = float(ms) / (_long(state) + BLOW)
		if over:
			_enter("pour")
		return
	if ms >= BLOW and not struck:
		struck = true
		marker.land()
		Game.shake(3, 220)
		lamps[poured].bends(BURNS + 60)
		var r := 24.0
		var many := 0
		while r < marker.radius - 4.0:
			var n := maxi(1, ceili(2.0 * deg_to_rad(POUR_WIDE) * r / 20.0))
			for j in n:
				var a := deg_to_rad(POUR_WIDE) * (2.0 * (j + 0.5 + randf_range(-0.2, 0.2)) / n - 1.0)
				Bargain.Flame.pours(get_parent(), global_position + way.rotated(a) * r * LIES, BURNS - int(r * 0.5), int(r * 0.5), many % 3 == 2)
				many += 1
			r += 17.0
	if struck and ms < BLOW + BURNS and marker.holds(hero.global_position):
		hurts(hero, "fire", global_position)
	if over:
		mates[poured].turns("raised")
		if times < int(POURS[half()]):
			_pours(hero)
		else:
			poured = -1
			_rest(rest_ms)


# ---- Just Like You

func mirrored(p: Vector2) -> Vector2:
	## On the other side of the middle, as far from it; but never on top of him.
	var q := (p - MID) / LIES
	if q.length() < 27.0:
		q = (q.normalized() if q.length() > 1.0 else Vector2.DOWN) * 27.0
	return (MID - q * LIES).clamp(ROOM.position, ROOM.end)


func _follows(hero: Hero) -> void:
	var to := mirrored(hero.global_position)
	var before := global_position
	global_position = global_position.move_toward(to, GLIDES / 60.0)
	var far := before.distance_to(global_position)
	walked += far
	play("walk" if far > 0.35 else "idle")
	aim = posmod(hero.dir + 4, 8)


func _does_as_he_does(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"glides":
			global_position = from.lerp(goal, k * k * (3.0 - 2.0 * k)).round()
			_face(goal - from)
			if over:
				_enter("mirrors")
		"mirrors":
			_follows(hero)
			marker.mark(global_position, BAND, (hero.global_position - global_position))
			marker.aims = true
			marker.tone = Marker.RED
			if not told.has("all") and times == 1:
				told["all"] = true
				ours(SAID["all"], hero)
			if over:
				global_position = global_position.round()
				way = _toward(hero)
				marker.mark(global_position, BAND, way * LIES * (Lesson.far(global_position, hero.global_position) + BEYOND))
				_enter("mirror_up")
		"mirror_up":
			aim = Actor.dir8(way)
			marker.progress = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("mirror_cut")
		"mirror_cut":
			if ms >= BLOW and not struck:
				struck = true
				times += 1
				marker.land()
				Game.shake(3, 200)
				ink.strokes(global_position, way, (marker.line / LIES).length(), BAND)
				if marker.holds(hero.global_position):
					hurts(hero, "mirror", hero.global_position - way * LIES * 10.0)
			if over:
				if times < CUTS:
					_enter("mirrors")
				else:
					_rest(rest_ms)
	if state in ["mirrors", "mirror_up"]:              # whoever only does as Lio does runs into whom Lio wants him to
		for j in 6:
			if lamps[j].lit() and mates[j].does in ["stands", "raised", "holds"]:
				var far := Lesson.far(global_position, Bargain.LAMPS[j])
				if far <= MEETS:
					_caught(j)
					return
				if far <= 66.0 and mates[j].does == "stands":
					mates[j].raises()
				elif far > 66.0 and mates[j].does == "raised" and not j in raised:
					mates[j].lowers()


# ---- I Can End This Now

func _can_end_it(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"raise":
			way = _toward(hero)
			_face(way)
			if over:
				_enter("counts")
		"counts":
			var n := mini(3, int(k * 4.0))
			if n != count:
				count = n
				number.shows(n)
				book.writes(n, _long(state) / 4)
				lines.goes_round(n)
				Bargain.Flake.rises(get_parent(), global_position, 3, 18.0, 20.0)
				Game.shake(1 + n / 2, 120)
			var turn := way.angle_to(_toward(hero))
			way = way.rotated(clampf(turn, -TURNS_BY / 60.0, TURNS_BY / 60.0))
			_face(way)
			flood.mark(global_position, way, Bargain.Ink.LONG[n], Bargain.Ink.WIDE[n])
			flood.progress = 0.0
			if over:
				book.burns()
				_enter("full")
		"full":
			flood.progress = float(ms) / (_long(state) + BLOW * 2)
			if Game.now() >= flakes_at:
				flakes_at = Game.now() + 160
				Bargain.Flake.rises(get_parent(), global_position, 1, 20.0, 60.0)
			if over:
				lines.pulls()
				_enter("fell")
		"fell":
			if not struck:
				flood.progress = 1.0
			if ms >= BLOW * 2 and not struck:
				struck = true
				number.shows(3, 260)
				book.blanks()                          # that was all of it
				var hit := flood.holds(hero.global_position)
				flood.lands()
				Game.shake(8, 420)
				for i in 7:
					var s := 34.0 + 30.0 * i
					Bargain.Blot.falls(get_parent(), global_position + (way * s + way.orthogonal() * randf_range(-26, 26)) * LIES)
				if hit:
					hurts(hero, "fell", hero.global_position - way * LIES * 10.0)
			if over:
				_enter("stuck")
		"stuck":
			if over:
				_rest(rest_ms)
	if state in ["counts", "full"]:
		var point := mark_of(7)
		number.stands_over(global_position, global_position.x + (point.x if point.is_finite() else -8.0), side())


# ---- The Offer

func _offers(ms: int, hero: Hero) -> void:
	aim = 2
	var t := Game.now()
	var writes := int(WRITES[half()])
	for s in 3:
		var starts := 150 + s * (writes + BETWEEN)
		if offer.signed.size() == s and ms >= starts:
			if strokes.is_empty():
				for w: PackedVector2Array in Bargain.Stroke.ways(s):
					strokes.append(Bargain.Stroke.ahead(get_parent(), w))
				book.flips()
			for q in strokes:
				q.progress = float(ms - starts) / writes
			if ms >= starts + writes:
				offer.signed.append(t)
				Game.shake(2, 160)
				for q in strokes:
					if q.holds(hero.global_position) and not offer.on_no(hero.global_position):
						hurts(hero, "paint", hero.global_position + Vector2(0, -6))
					q.lands()
				strokes.clear()
	var closes := 150 + 3 * (writes + BETWEEN) + grace
	if ms >= closes:
		if closing == null:
			closing = Bargain.Closing.over(offer)
		closing.progress = float(ms - closes) / int(CLOSES[half()])
	if offer.on_no(hero.global_position):
		if stands_since < 0:
			stands_since = t
	else:
		stands_since = -1
	offer.pressed = t - stands_since if stands_since >= 0 else 0
	if half() == 1 and not hopped and offer.pressed >= HOPS:
		hopped = true
		stands_since = -1
		Bargain.Bit.burst(get_parent(), offer.no, 0.0, 4, 16.0)
		offer.hops(hero.global_position)
		grace = maxi(0, ms + TERMS - closes - int(CLOSES[half()]))          # and one has the time to get there
		says(SAID["terms"], over_him(), 800)
	elif offer.pressed >= Bargain.Offer.PRESSED:
		_is_refused(hero)
		return
	if ms >= closes + int(CLOSES[half()]):
		closing.landed_at = t
		Game.shake(6, 340)
		if offer.holds(hero.global_position):
			_has_signed(hero)
		else:                                          # (he stands beside it: nothing is agreed)
			_off()
			_rest(rest_ms)


func _is_refused(hero: Hero) -> void:
	## NO.
	offer.cracked = true
	for p: Vector2 in [offer.no, Vector2(76, 196), Vector2(166, 172), Vector2(122, 250)]:
		offer.cracks(p)
	ours(SAID["no"], hero, 700)
	for n in get_tree().get_nodes_in_group("strokes"):
		n.queue_free()
	strokes.clear()
	closing = null
	stands_since = -1
	_lowers()
	_enter("refused")
	_loses(REFUSED)


func _has_signed(hero: Hero) -> void:
	hurts(hero, "accept", global_position)
	get_parent().add_child(Bargain.Vision.new())
	deals = mini(2, deals + 1)
	_off()
	_lowers()
	for i in 6:                                        # one after the other
		lamps[Bargain.ROUND[i]].out_from = Game.now() + 120 * i
		lamps[Bargain.ROUND[i]].out_until = Game.now() + ALONE + 90 * i
	ready_at = Game.now() + ALONE + 700
	_enter("signed")


# ---- at half his strength: it asks the six

func _asks(ms: int, hero: Hero, over: bool) -> void:
	aim = 2
	if not told.has("fail"):
		told["fail"] = true
		says(SAID["fail"], over_him(), 900)
		book.flips()
	for n in 6:
		var i: int = Bargain.ROUND[n]
		if ms >= 1100 + 150 * n and not told.has("bends%d" % n):           # the dark leans on the ring; it bends, and it holds
			told["bends%d" % n] = true
			lamps[i].bends(1150)
			mates[i].holds()
			Game.shake(1, 120)
		if ms >= 2550 + 190 * n and not told.has("no%d" % n):
			told["no%d" % n] = true
			Bargain.No.said(get_parent(), Bargain.HOMES[i] + Vector2(0, -50), i)
			lamps[i].flares()
			mates[i].turns("raised")
			lamps[i].high = true
			raised.append(i)
	if ms >= 3900 and not told.has("reels"):
		told["reels"] = true
		play("refused")
		Game.shake(4, 260)
		Bargain.Flake.rises(get_parent(), global_position, 9)
		says(SAID["listen"], hero.global_position + Vector2(0, -46), 900, true)
	if over:
		asked = true
		turn_i = 0
		for i in 6:
			mates[i].lowers()
			lamps[i].high = false
		raised.clear()
		add_to_group("foe")
		ready_at = Game.now() + 900
		_rest(200)


# ---- the end

func _offers_again() -> void:
	offer = Bargain.Offer.lies(get_parent(), last_row)
	closing = null
	told["again"] = Game.now()


func _last_offer(_ms: int) -> void:
	## There is no small button any more.
	aim = 2
	var ms := Game.now() - int(told["again"])
	if not is_instance_valid(offer):
		return
	if ms >= Bargain.Offer.UNROLLS + 300 and closing == null:
		closing = Bargain.Closing.over(offer)
	if closing != null:
		closing.progress = float(ms - Bargain.Offer.UNROLLS - 300) / LAST
	if ms >= Bargain.Offer.UNROLLS + 300 + LAST:       # nobody has said it: so he sees it, and it runs back, and there is less of it
		get_parent().add_child(Bargain.Vision.new())
		offer.rolls_up()
		last_row += 1
		if last_row > 2:
			_shatters()
			return
		offer = null
		_offers_again()
		told["again"] = Game.now() + Bargain.Vision.LONG
		offer.born = int(told["again"])


func _swung(_move: Dictionary) -> void:
	## A blow of his, wherever it falls: NO.
	if state != "last" or not is_instance_valid(offer) or not offer.open():
		return
	var hero := Lesson.hero_of(self)
	blows += 1
	offer.cracks((hero.global_position + Lesson.toward(hero.dir * PI / 4.0) * 18.0).round())
	Bargain.Bit.burst(get_parent(), hero.global_position + Lesson.toward(hero.dir * PI / 4.0) * 18.0, 0.0, 5, 26.0)
	Game.shake(2 + blows, 200)
	says(SAID["no"], hero.global_position + Vector2(0, -46), 500, true)
	if blows >= 3:
		_shatters()


func _shatters() -> void:
	if is_instance_valid(offer):
		offer.bursts()
	offer = null
	closing = null
	Game.shake(8, 500)
	for i in 6:
		lamps[i].flares()
		mates[i].raises()
	hp = 0
	hp_changed.emit()
	_enter("ends")


func _ends_so(ms: int, hero: Hero) -> void:
	aim = 2
	for i in 6:
		if ms >= int(T[0]) + 200 * i and not told.has("crack%d" % i):       # one light after the other, from within
			told["crack%d" % i] = true
			cracks.opens(i)
			Council.Spark.burst(get_parent(), global_position, 34.0, i, 6, 22.0)
			Game.shake(1, 100)
	if ms >= T[1] and not told.has("will"):
		told["will"] = true
		says(SAID["will"], over_him() + Vector2(0, 24), 800)
	if ms >= T[2] and not told.has("carried"):
		told["carried"] = true
		says(SAID["carried"], hero.global_position + Vector2(0, -46), 900, true)
	if ms >= T[3]:                                     # like dried ink
		if not told.has("crumbles"):
			told["crumbles"] = true
			play("crumble")
			for i in 6:
				mates[i].lowers()
				Council.Flight.goes(get_parent(), global_position + Vector2(0, 8), Bargain.LAMPS[i] + Vector2(0, 18), i).born += 300 + 110 * i
		cracks.visible = ms < int(T[3]) + 420
		if ms % 130 < 17 and ms < int(T[3]) + 1700:
			Bargain.Flake.rises(get_parent(), global_position, 3, 16.0, 50.0)
		if ms > int(T[3]) + 900:
			shadow.visible = false
	if ms >= T[4] and not told.has("flees"):
		told["flees"] = true
		book.visible = false
		Bargain.Bird.flees(get_parent(), book.at)
	if ms >= T[5] and not told.has("book"):
		told["book"] = true
		says(SAID["book"], hero.global_position + Vector2(0, -46), 700, true)
	if ms >= T[6] and not told.has("one"):
		told["one"] = true
		says(SAID["one"], hero.global_position + Vector2(0, -46), 700, true)
	if ms >= T[7] and place.opens < 0:                 # and there he sits
		place.opens = Game.now()
		Game.shake(3, 700)
	if ms >= T[8]:
		dead = true
		died.emit()


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if anim == "walk":
		return int(walked / LOOP) % 8
	match state:
		"waits":
			return clampi((ms - 4560) / 167, 0, 7)
		"caught":
			return int(up[2])
		"mirrors":
			return super(true)
		"asks":
			return super(anim == "offered")
		"ends":
			return super(false)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(maxi(0, ms)) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["cut", "back", "swing", "pour", "fell", "mirror_cut", "waits", "signed"] or ending


func _end(_hero: Hero) -> void:
	pass
