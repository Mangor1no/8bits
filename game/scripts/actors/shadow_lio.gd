class_name ShadowLio
extends Boss
## Shadow Lio (docs/script/arc-9-once-and-for-all.md, chapter 26; docs/characters/villains-and-bosses.md, 2). Ink runs off the pages of a book, and stands up as Lio: older, in the black of a Keeper, stronger than anybody, for he has
## waited for nobody; and so there is nobody behind him. What the fight is made of is in bargain.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-bargain.js); Lio walks 76 px a second here and 64 there, so
## whatever he has to walk out of takes a little less time here.
## The one rule: behind Lio there are six, each with a lamp. Whenever Lio strikes him, whoever of them stands behind him strikes, too; and whom he himself comes near does so anyway.
## His five moves. No More Waiting: he runs right through where Lio stands, and cuts, and cuts back, and swings the lantern once round himself; later on all of it twice. Your Friends Will Fall: black fire over the whole place. It eats
## light; only where he himself keeps the light out, in the long shadows of those who hold, it finds none. Just Like You: Lio's own shadow gets up and runs after him, in his own steps, while he cuts right across the place. I Can End
## This Now: four strokes, each longer and broader than the last; the Book writes at his side, and turns darker with each. I Am Enough: his six shadows get up and run through Lio, and last he himself comes down from above.
## Whenever his sword is stuck or his lantern is empty he is open: whoever of the six strikes him then makes him reel. But as he gets up it boils out of all his cracks. At half his strength all his ink bursts out of him, ring by ring.

const MID := Bargain.MID
const LIES := Bargain.LIES                             # the ground lies so flat
const SAID := {"hello": "HELLO,", "more": "NO MORE ASKING."}
const NAMES := {"waiting": "NO MORE WAITING.", "fall": "YOUR FRIENDS WILL FALL.", "mirror": "JUST LIKE YOU.", "end": "I CAN END THIS NOW.", "enough": "I AM ENOUGH."}
## The states: ms in the first half and in the second; the action, and which of its drawings are shown over that time (none: it loops, or has a way of its own).
const OWN := {
	"waits": [3300, 3300, "form", [0, 1, 2, 3, 4, 5, 6, 7]],
	"stalk": [520, 380, "walk", []],
	"gathers": [580, 520, "cut_windup", [0]],
	"dash": [300, 300, "dash", [0, 1, 2]],
	"cut_up": [670, 575, "cut_windup", [0, 1, 2, 2]],
	"cut": [415, 415, "cut", [0, 1, 2, 3, 4]],
	"back_up": [320, 260, "back_windup", [0]],
	"back": [415, 415, "back", [0, 1, 2, 3, 4]],
	"swing_up": [355, 290, "swing", [0]],
	"swing": [498, 498, "swing", [0, 1, 2, 3, 4, 5]],
	"centres": [420, 380, "dash", [0, 1, 1, 2]],
	"pour_up": [1140, 970, "pour_windup", [0, 0, 1, 2, 2]],
	"pour_next": [885, 750, "pour_windup", [1, 2, 2]],
	"pour": [500, 500, "pour", [0, 1, 2, 3, 2, 3]],
	"empty": [900, 700, "pour", [3]],
	"glides": [420, 380, "dash", [0, 1, 1, 2]],
	"mirrors": [505, 395, "walk", []],
	"mirror_up": [670, 580, "cut_windup", [0, 1, 2, 2]],
	"mirror_cut": [390, 375, "cut", [0, 1, 2, 3, 4]],
	"raise": [390, 332, "raise", [0, 1, 2, 3]],
	"closes": [300, 300, "dash", [0, 1, 1, 2]],
	"counts": [625, 525, "hold", []],
	"full": [760, 655, "hold", []],
	"fell": [460, 450, "fell", [0, 1, 2, 3, 4, 5]],
	"stuck": [900, 720, "fell", [5]],
	"tears": [660, 560, "split", [0, 0, 1, 2, 3, 3]],
	"sinks": [249, 249, "form", [5, 3, 1]],
	"gone": [60000, 60000, "form", [0]],
	"plunges": [890, 775, "drop", []],
	"crashes": [249, 249, "drop", [2, 3, 4]],
	"plunged": [950, 760, "drop", [4]],
	"rises": [415, 415, "form", [0, 1, 3, 5, 7]],
	"swells": [2050, 2050, "split", []],
	"reels": [332, 332, "reel", [0, 1, 2, 3]],
	"dazed": [1380, 1160, "dazed", []],
	"ends": [60000, 60000, "kneel", []],
}
const HP := 2200
const HARM := {"rush": 0.5, "cut": 0.55, "back": 0.55, "swing": 0.55, "burst": 0.5, "fire": 0.6, "mirror": 0.55, "thrown": 0.6, "fell": 1.0, "rain": 0.42, "double": 0.38, "twin": 0.45, "plunge": 0.8, "swell": 0.5}
const KNOCKS := {"rush": 16, "cut": 18, "back": 20, "swing": 28, "burst": 22, "fire": 16, "mirror": 18, "thrown": 18, "fell": 32, "rain": 8, "double": 10, "twin": 16, "plunge": 26, "swell": 22}
const TURNS := [["waiting", "fall", "end", "enough", "waiting", "mirror"], ["enough", "waiting", "end", "mirror", "waiting", "fall"]]
const RESTS := [320, 220]                              # ms
const ROOM := Rect2(Stage.LEFT + 20, 96, Stage.BROAD - 40, 194)                # where his feet go
const PACE := 72.0                                     # px a second: so far he gets with his walk, drawn 12 times a second,
const LOOP := 6.0                                      # and so far with a drawing of it
const NEAR := 62.0                                     # px, over the ground: so close he cuts
const BLOW := 83                                       # ms: there it comes down
const RUSH := 28.0                                     # px to either side, as he runs;
const PASSES := 66.0                                   # and so far past Lio
const LUNGE := 9.0                                     # px: a step he makes into a cut
const CUT := [108.0, 122.0]                            # px: so far his sword reaches, there and back,
const CUT_WIDE := 80.0                                 # degrees: and so far round, to either side
const RING := [30.0, 138.0]                            # px: between these two the lantern goes round
const HOLDS := [3, 4]                                  # times the fire comes
const WALKS := [92.0, 80.0]                            # px over the ground: whoever has further to go to the next shadow wouldn't be there in time
const DOUBLES := [[740], [740, 1430]]                  # ms: so far they are behind Lio
const CUTS := [4, 6]                                   # times he cuts across,
const BAND := 34.0                                     # px to either side
const GLIDES := 165.0                                  # px a second
const RAINS := [[0, 0, 0, 2], [0, 1, 1, 3]]            # after each of the four strokes so many showers of what was flung up,
const MANY := [7, 9]                                   # so many drops in each,
const DROP := 40.0                                     # px: so wide each,
const FALLS := [825, 725]                              # ms: and one sees that long where
const AROUND := [120.0, 114.0]                         # px: so far from Lio his six shadows lie down;
const TELLS := [740, 630]                              # ms: they are red so long,
const GAPS := [520, 440]                               # from one pair to the next,
const STAR := 900                                      # and before all six at once
const PLUNGE := 88.0                                   # px round him, as he comes down,
const FALLS_FOR := 200                                 # ms: so late one sees him,
const HIGH := 236.0                                    # px: from so high
const FLUNG := [118.0, 36.0, 8]                        # what flies up all round then: px, so far out, so wide each, so many
const SWELLS := [[620, 0.0, 84.0, 1], [960, 122.0, 38.0, 8], [1300, 200.0, 38.0, 13], [1640, 280.0, 38.0, 17]]                # at half his strength: ms, and then so far round him, so wide each, so many
const BURST := 84.0                                    # px round him, as he gets up again;
const BOILS := [825, 705]                              # ms: so long before that it boils in his cracks
const OPEN := 1.35                                     # so much a blow does while he reels
const SHARE := 0.005                                   # so much of him goes when one of the six strikes him,
const PART := 0.004                                    # and with each of his shadows that Lio strikes
const HELPS := [2500, 2000]                            # ms: then the next of the six can come,
const RECOVERS := [9500, 8000]                         # and the same one again
const CLOSE := 44.0                                    # px: whom he comes so near strikes by himself
const GAPES := ["stuck", "empty", "plunged"]           # there he is open
const BUSY := ["sinks", "rises", "gone", "plunges", "crashes", "swells"]       # and there nothing else begins with him
const FORMS := 1700                                    # ms, at the beginning: from there on he stands up
const T := [450, 1650, 3500, 4300, 5700]               # ms, at the end: he cracks; he crumbles; the Book flees; the dome opens; it is over

var place := Bargain.Place.new()
var shades := Bargain.Shades.new()
var book := Bargain.Book.new()
var flood := Bargain.Ink.new()                         # where the next of the four strokes will run
var lines: Bargain.Lines
var cracks := Bargain.Cracks.new()
var lamps: Array[Bargain.Lamp] = []
var mates: Array[Bargain.Mate] = []
var raised: Array[int] = []                            # who of them holds
var rests := [0, 0, 0, 0, 0, 0]                        # until then this one can't come,
var help_at := 0                                       # nor any of them
var helped := false                                    # but once each time that he is open
var lio_in := -1                                       # in whose shadow of him Lio stands
var turn_i := 0
var from := Vector2.ZERO
var goal := Vector2.ZERO
var then := ""                                         # what he does once he has sunk, or risen
var way := Vector2.DOWN                                # over the ground: where he strikes,
var run := 0.0                                         # px: and so far
var walked := 0.0
var stands := true                                     # just now he doesn't walk
var times := 0
var count := 0
var flakes_at := 0
var sea: Bargain.Sea                                   # the fire that is about to come
var place_i := 0                                       # which of the six places round him Lio was in,
var round_ := 1                                        # and to which side he has gone
var trails := false
var trail: Array = []                                  # where Lio has been, and how he stood: [ms, there, drawing]
var second := false                                    # half his strength is gone
var told := {}
var ending := false
var mark_up: Array = []
var mark_word := ""


func _ready() -> void:
	super()
	high = 26.0
	farewell = "All of us."
	rest_ms = RESTS[0]
	for p in Bargain.PICTURES:
		pages.append(Game.tex(Bargain.SHEET % p))
	for p in ["lamp", "glow", "spark"]:
		pages.append(Game.tex(Council.SHEET % p))
	for p in ["splat", "drop"]:
		pages.append(Game.tex(Unwritten.SHEET % p))
	for w in Bargain.WHO:
		pages.append(Game.tex("companions/%s.png" % w))
	pages.append(Game.tex(Birthday.SHEET % "word"))
	max_hp = HP
	hp = max_hp
	for c in get_children():
		if c is CollisionShape2D:
			box = Vector2(18, 8)
			c.shape.size = box
	marker.top = Bargain.GROUND
	shades.it = self
	cracks.it = self
	sprite.add_child(cracks)
	lines = Bargain.Lines.round_(self)
	for n: Node in [place, shades, book, flood]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # there are no broken columns here
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([Stage.LEFT, 0, Stage.BROAD, Bargain.TOP])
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
	_draws_all_once()


func _draws_all_once() -> void:
	## Behind the closed screen: a shader first used in the fight halts it.
	var on := get_parent()
	Bargain.Ink.runs(on, MID, Vector2.DOWN, 60.0, 30.0)
	Bargain.Swipe.cuts(on, MID, Vector2.DOWN, 60.0, 1.0, false)
	flood.mark(MID, Vector2.DOWN, 60.0, 30.0)
	flood.land()
	Bargain.Sea.rises(self, [0]).landed_at = Game.now()
	var lanes := Bargain.Lanes.new()
	lanes.lies([[MID, Vector2.RIGHT, 40.0]])
	var wet := Bargain.Wet.new()
	wet.at = [MID]
	var reds := Rampart.Reds.new()
	reds.lies([MID], 20.0)
	for n: Node in [lanes, wet, reds]:
		on.add_child(n)
		get_tree().create_timer(0.1).timeout.connect(n.queue_free)
	Bargain.Double.follows(self, 0, 0)
	trail = [[Game.now(), MID, 0]]
	for d: Bargain.Double in all_of("doubles"):
		get_tree().create_timer(0.1).timeout.connect(d.goes)


func _room() -> Rect2:
	return ROOM


func half() -> int:
	return int(second)


func least() -> int:
	return 1 if second else max_hp / 2


func here() -> bool:
	return not dead and not ending and state_at >= 0 and state != "waits"


func casts() -> bool:
	## He stands in their light.
	return state_at >= 0 and not dead and not state in ["waits", "sinks", "gone", "plunges", "ends"] and not (state == "rises" and Game.now() - state_at < 250)


func all_of(what: String) -> Array:
	return get_tree().get_nodes_in_group(what).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())


func _long(name: String) -> int:
	return int(OWN[name][half()])


func says(what: String, at: Vector2, holds := 800) -> void:
	Birthday.say(get_parent(), at, what, holds, false)


func over_him() -> Vector2:
	return Vector2(global_position.x, 18.0 if global_position.y < 200.0 else global_position.y - 98.0)           # (over the Book: nobody can read it on white paper)


func told_at() -> Vector2:
	return global_position + Vector2(0, -44)


func kept(p: Vector2) -> Vector2:
	return p.clamp(ROOM.position, ROOM.end)


func reaches(at: Vector2, way_: Vector2) -> float:
	## So far one can go that way, over the ground.
	var far := 9999.0
	for i in 2:
		if absf(way_[i]) > 0.001:
			far = minf(far, ((ROOM.end[i] if way_[i] > 0.0 else ROOM.position[i]) - at[i]) / (way_[i] * LIES[i]))
	return maxf(0.0, far)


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


func then_at(t: int) -> Array:
	## Where Lio was then, and how he stood.
	var i := trail.size() - 1
	while i > 0 and int(trail[i][0]) > t:
		i -= 1
	return trail[i]


func path(a: int, b: int) -> Array:
	## And all the way that he went between those two moments.
	var out := []
	for q: Array in trail:
		if int(q[0]) > b:
			break
		if int(q[0]) >= a and (out.is_empty() or Lesson.far(out[-1], q[1]) >= 4.0):
			out.append(q[1])
	return out


# ---- the six

func _raises(i: int) -> void:
	if not i in raised:
		raised.append(i)
	mates[i].raises()
	lamps[i].high = true


func _lowers() -> void:
	for i in raised:
		mates[i].lowers()
		lamps[i].high = false
	raised.clear()


func shadow_of(p: Vector2) -> int:
	## In whose long shadow of him that is.
	for i in raised:
		if Bargain.shades(global_position, Bargain.LAMPS[i], p):
			return i
	return -1


func _helps(hero: Hero) -> void:
	## Lio has struck him: whoever of the six stands most nearly behind him comes in one flash of his light, and strikes as well.
	var t := Game.now()
	if hero == null or not casts() or not is_in_group("foe") or state in ["reels", "dazed"] or t < help_at and not (state in GAPES and not helped):
		return
	var to := _toward(hero)
	var best := -1
	var least_ := INF
	for i in 6:
		var side := Bargain.way_to(global_position, Bargain.LAMPS[i]).dot(to)
		if mates[i].does == "stands" and t >= int(rests[i]) and side < least_:
			least_ = side
			best = i
	if best >= 0:
		_comes(best, -to)


func _comes(i: int, side: Vector2) -> void:
	help_at = Game.now() + int(HELPS[half()])
	rests[i] = Game.now() + int(RECOVERS[half()])
	helped = true
	mates[i].comes(side)
	lamps[i].flares()


func _by_himself() -> void:
	## Whom he comes near.
	if not is_in_group("foe") or Game.now() < help_at or state in ["reels", "dazed"]:
		return
	for i in 6:
		if mates[i].does == "stands" and Game.now() >= int(rests[i]) and Lesson.far(global_position, mates[i].position) < CLOSE:
			_comes(i, Bargain.way_to(global_position, mates[i].position))
			return


func struck_by(i: int) -> void:
	## He keeps a crack, in the colour of that light. And while he is open it is too much for him.
	if not here() or not is_in_group("foe"):
		return
	cracks.opens(i)
	Game.shake(3, 200)
	flash_until = Game.now() + 66
	FX.impact(get_parent(), "slash-hit", global_position + Vector2(0, -34))
	Council.Spark.burst(get_parent(), global_position, 44.0, i, 12, 34.0)
	Bargain.Flake.rises(get_parent(), global_position, 5)
	loses(SHARE, global_position)
	if state in GAPES:
		from = global_position
		goal = kept(from + Bargain.way_to(mates[i].position, from) * LIES * 7.0)
		Game.shake(4, 260)
		_enter("reels")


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
		super(clampi(roundi(dmg * (OPEN if state in ["reels", "dazed"] else 1.0)), 1, room), at, tier, stun_ms)
	_helps(Lesson.hero_of(self))


func loses(part: float, at: Vector2) -> void:
	var much := mini(roundi(max_hp * part), hp - least())
	if much > 0:
		hp -= much
		hp_changed.emit()
		FX.number(get_parent(), (at + Vector2(0, -74)).round(), much, true)


func _lands(hero: Hero, move: String, more: int, ms := 180) -> void:
	## What was red is struck.
	struck = true
	marker.land()
	Game.shake(more, ms)
	if marker.holds(hero.global_position):
		hurts(hero, move, global_position)


func _blots(at: Vector2, many: int, near: float, far: float, long := 1500) -> void:
	for i in many:
		var p := at + Vector2.from_angle(TAU * i / many + 0.2) * randf_range(near, far) * LIES
		if p.y > Bargain.TOP + 8.0:
			Bargain.Blot.falls(get_parent(), p, long)


# ---- how it goes on

func _enter(next: String) -> void:
	state = next
	state_at = Game.now()
	struck = false
	helped = false
	anim = ""
	play(OWN[next][2])
	sink(0.0)
	var gone := next in ["waits", "gone", "plunges"]
	sprite.visible = not gone
	shadow.visible = not gone
	_is_met(not (gone or next in ["crashes", "ends"] or next in ["sinks", "rises"] and then == "swells"))


func _is_met(yes: bool) -> void:
	## A blow can reach him.
	if yes and not is_in_group("foe"):
		add_to_group("foe")
	elif not yes and is_in_group("foe"):
		remove_from_group("foe")


func _rest(ms: int) -> void:
	marker.visible = false
	_lowers()
	trails = false
	for d: Bargain.Double in all_of("doubles"):
		d.goes()
	sink(0.0)
	sprite.visible = true
	shadow.visible = true
	_is_met(true)
	state = "rest"
	state_at = Game.now() + ms
	play("idle")


func _off() -> void:
	## Whatever is on its way comes to nothing.
	marker.visible = false
	flood.visible = false
	lines.stops()
	book.blanks()
	sea = null
	trails = false
	for g in ["seas", "flames", "rains", "volleys"]:
		for n: Node in all_of(g):
			n.queue_free()
	for o: Bargain.Twin in all_of("twins"):
		o.falls_apart(4)
	for d: Bargain.Double in all_of("doubles"):
		d.goes()
	_lowers()


func _next(hero: Hero) -> void:
	rest_ms = RESTS[half()]
	if hp <= least():
		_turns()
		return
	var turns: Array = TURNS[half()]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	times = 0
	from = global_position
	if attack != "waiting" or not told.has("waiting%d" % half()):
		says(NAMES[attack], over_him(), 500 if attack == "end" else 700)
	match attack:
		"waiting":
			told["waiting%d" % half()] = true
			_enter("stalk")
		"fall":
			goal = MID
			_enter("centres")
		"mirror":
			trail.clear()
			trails = true
			for i in DOUBLES[half()].size():
				Bargain.Double.follows(self, DOUBLES[half()][i], 120 + 690 * i)
			goal = mirrored(hero.global_position)
			_enter("glides")
		"end":
			way = _toward(hero)
			count = 0
			_enter("raise")
		"enough":
			_face(_toward(hero))
			_enter("tears")


func _turns() -> void:
	## Half his strength is gone; or all of it.
	_off()
	if second:
		ending = true
		hp = 0
		hp_changed.emit()
		for m in mates:
			m.raises()
		_enter("ends")
		return
	from = global_position
	goal = MID
	then = "swells"                                    # into his own ink, and out of it in the middle
	_enter("sinks")
	Bargain.Blot.falls(get_parent(), from, 1400)


func _makes_room() -> void:
	## The Book is white, and he is black: it hovers beside him, not behind him. And to write for him it comes to where he is, till all has run off it.
	var at := goal if state in BUSY else global_position
	if state in ["raise", "closes", "counts", "full"] or book.page == 5 or state == "fell" and not struck:
		book.goal = global_position + Vector2((1.0 if global_position.x <= MID.x else -1.0) * Bargain.Book.NEAR, 0)
		return
	if state == "waits" or state == "ends" and Game.now() - state_at > int(T[2]) - 200 or at.y > 206.0 or absf(at.x - MID.x) > 62.0:
		book.beside = 0.0
	elif book.beside == 0.0:
		book.beside = Bargain.Book.ASIDE * (-1.0 if at.x >= MID.x else 1.0)
	book.goal = Bargain.Book.AT + Vector2(book.beside, 0)


func _toward(hero: Hero) -> Vector2:
	return Bargain.way_to(global_position, hero.global_position)


func _flakes(every: int, wide := 14.0, high_ := 60.0, many := 1) -> void:
	if Game.now() >= flakes_at:
		flakes_at = Game.now() + every
		Bargain.Flake.rises(get_parent(), global_position, many, wide, high_)


func _physics_process(dt: float) -> void:
	super(dt)
	var hero := Lesson.hero_of(self)
	if dead or hero == null or state_at < 0:
		return
	_makes_room()
	if trails:
		trail.append([Game.now(), hero.global_position, hero.sprite.frame])
		while int(trail[0][0]) < Game.now() - 2300:
			trail.pop_front()
	if hero.dead:
		if not ending and state != "waits":
			_off()
		return
	if not here():
		return
	lio_in = shadow_of(hero.global_position) if casts() else -1
	if hp <= least() and not state in BUSY:
		_turns()
		return
	_by_himself()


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
		"stalk", "gathers", "dash", "cut_up", "cut", "back_up", "back", "swing_up", "swing":
			_waits_no_more(ms, k, over, hero)
		"centres", "pour_up", "pour_next", "pour", "empty":
			_burns(ms, k, over, hero)
		"glides", "mirrors", "mirror_up", "mirror_cut":
			_does_as_he_does(ms, k, over, hero)
		"raise", "closes", "counts", "full", "fell", "stuck":
			_can_end_it(ms, k, over, hero)
		"tears", "gone", "plunges", "crashes", "plunged":
			_is_enough(ms, k, over, hero)
		"sinks":
			if over and then == "gone":
				_enter("gone")
			elif over:
				global_position = goal
				aim = 2
				dir = 2
				_enter("rises")
				Bargain.Blot.falls(get_parent(), goal, 1400)
		"rises":
			if over:
				_enter("swells")
		"swells":
			_swells(over)
		"reels":
			global_position = from.lerp(goal, minf(1.0, k * 1.6)).round()
			if over:
				_enter("dazed")
		"dazed":
			_gets_up(ms, over, hero)
		"ends":
			_ends_so(ms)


func _glides(k: float) -> void:
	global_position = from.lerp(goal, k * k * (3.0 - 2.0 * k)).round()
	if goal.distance_to(from) > 3.0:
		_face((goal - from) / LIES)


func _waits(ms: int, over: bool) -> void:
	## Six lights; it comes down; hello, Lio; and its ink runs off the pages, and stands up.
	for i in 6:
		if lamps[i].lit_at < 0 and ms >= 120 + 80 * i:
			lamps[i].lights()
	if ms >= 420 and book.came < 0:
		book.comes()
	if ms >= 1000 and not told.has("hello"):
		told["hello"] = true
		says(SAID["hello"], Vector2(96, 98), 700)
		Bargain.Name.writes(get_parent(), Vector2(119, 91))
	if ms >= 1500 and not told.has("ink"):
		told["ink"] = true
		Bargain.Stream.runs(get_parent(), global_position)
	if ms >= FORMS:
		sprite.visible = true
		shadow.visible = ms > FORMS + 700
		_flakes(200, 16.0, 30.0)
	if over:
		_rest(60)


func _gets_up(ms: int, over: bool, hero: Hero) -> void:
	## And as he does it boils over, out of every crack that he has.
	var left := _long("dazed") - ms
	if left <= int(BOILS[half()]):
		if not marker.visible:
			marker.mark(global_position, BURST)
		marker.progress = 1.0 - float(left) / int(BOILS[half()])
		_flakes(90, 14.0, 50.0)
	if over:
		if marker.visible:
			_lands(hero, "burst", 5, 240)
			Unwritten.splat(get_parent(), global_position, 1)
			_blots(global_position, 5, 60.0, 72.0)
		_rest(90)


# ---- No More Waiting

func _aims_a_run(hero: Hero) -> void:
	## Right through where Lio stands, and on. With a wall behind Lio he stops before him; his sword doesn't.
	var far := maxf(1.0, Lesson.far(global_position, hero.global_position))
	way = _toward(hero)
	_face(way)
	from = global_position.round()
	run = minf(reaches(from, way), far + PASSES)
	if run < far + 36.0:
		run = maxf(0.0, far - 44.0)
	run = roundf(run)
	marker.mark(from, RUSH, way * LIES * maxf(run + 12.0, far + 30.0))


func _aims_a_cut(hero: Hero, r: float) -> void:
	way = _toward(hero)
	_face(way)
	from = global_position
	goal = kept(from + way * LIES * LUNGE).round()
	marker.fan(goal, r, way * LIES, deg_to_rad(CUT_WIDE))


func _waits_no_more(ms: int, k: float, over: bool, hero: Hero) -> void:
	var far := Lesson.far(global_position, hero.global_position)
	match state:
		"stalk":
			stands = far <= NEAR
			play("idle" if stands else "walk")
			if not stands:
				var to := kept(hero.global_position)
				global_position = global_position.move_toward(to, PACE / 60.0)
				walked += PACE / 60.0
				_face(_toward(hero))
			if over:
				_enter("cut_up" if far <= NEAR else "gathers")
		"gathers":
			if k < 0.3 or not marker.visible:
				_aims_a_run(hero)
			marker.progress = float(ms) / (_long(state) + 60)
			if over:
				_enter("dash")
		"dash":
			var q := 1.0 - pow(1.0 - k, 2.2)
			if not struck:                             # and what he leaves behind him is ink
				struck = true
				marker.land()
				Game.shake(3, 200)
				Bargain.Ink.runs(get_parent(), from, way, run + 16.0, RUSH)
			global_position = (from + way * LIES * run * q).round()
			if ms % 66 < 17 and global_position.y > Bargain.TOP + 8.0:
				Bargain.Blot.falls(get_parent(), global_position, 900)
			var along := ((hero.global_position - from) / LIES).dot(way)
			if marker.holds(hero.global_position) and along <= lerpf(34.0, (marker.line / LIES).length(), q):
				hurts(hero, "rush", hero.global_position - way * LIES * 9.0)
			if over:
				_enter("cut_up")
		"cut_up":
			if k < 0.35 or not marker.visible:
				_aims_a_cut(hero, CUT[0])
			marker.progress = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("cut")
		"cut", "back":
			_slashes(ms, over, hero)
		"back_up", "swing_up":
			marker.progress = float(415 - BLOW - 66 + ms) / (415 - 66 + _long(state))
			if over:
				_enter(state.trim_suffix("_up"))
		"swing":
			if not struck:
				marker.progress = 1.0
			if ms >= BLOW and not struck:
				_lands(hero, "swing", 4)
				Bargain.Whirl.round_(get_parent(), global_position)
			if over:
				if second and times == 0:              # later on he is not done with that: all of it once more
					times = 1
					_enter("gathers")
				else:
					_rest(rest_ms)


func _slashes(ms: int, over: bool, hero: Hero) -> void:
	var first_ := state == "cut"
	if not struck:
		global_position = from.lerp(goal, clampf(float(ms) / BLOW, 0.0, 1.0)).round()
		marker.progress = 1.0
	if ms >= BLOW and not struck:
		var r := marker.radius
		_lands(hero, state, 3)
		Bargain.Swipe.cuts(get_parent(), goal, way, r, deg_to_rad(CUT_WIDE), not first_)
		for i in 4:
			var p := goal + way.rotated(deg_to_rad(-60.0 + 40.0 * i)) * LIES * r * randf_range(0.62, 1.02)
			if p.y > Bargain.TOP + 8.0:
				Bargain.Blot.falls(get_parent(), p, 1400)
	if struck and ms >= BLOW + 66:
		if marker.landed_at >= 0:
			if first_:                                 # and back again, at where Lio is now
				_aims_a_cut(hero, CUT[1])
			else:                                      # and once round himself; at his very feet it goes over one's head
				marker.mark(global_position, RING[1])
				marker.hole = RING[0]
		marker.progress = float(ms - BLOW - 66) / (415 - 66 + _long("back_up" if first_ else "swing_up"))
	if over:
		_enter("back_up" if first_ else "swing_up")


# ---- Your Friends Will Fall

func place_of(p: Vector2) -> int:
	## Which of the six places round him that is, on as Bargain.ROUND goes: from there one sees him before the lamp across.
	return posmod(roundi((rad_to_deg(((p - global_position) / LIES).angle()) - 180.0) / 60.0), 6)


func _who(at: int, turns: Array) -> Array:
	## Of the six: whose shadow falls to so many places on from there.
	return turns.map(func(n: int) -> int: return Bargain.ROUND[posmod(at + n + 3, 6)])


func _pours(hero: Hero) -> void:
	## Three hold, and then two, and then one: and never those in whose shadow Lio stands just now, but the ones next to it; unless he is so far off that he couldn't get there.
	var at := place_of(hero.global_position)
	if times == 1:                                     # on to the side to which he has gone; and at the very last back again
		round_ = 1 if posmod(at - place_i + 3, 6) >= 3 else -1
	_lowers()
	if times >= int(HOLDS[half()]):
		_enter("empty")
		return
	var those := _who(at, [[1, 3, 5], [round_, -2 * round_], [round_], [-round_]][times])
	if those.all(func(i: int) -> bool: return Bargain.to_shade(global_position, Bargain.way_to(Bargain.LAMPS[i], global_position), hero.global_position) > float(WALKS[half()])):
		those = _who(at, [[0, 2, 4], [0, 3], [0], [0]][times])
	place_i = at
	for i: int in those:
		_raises(i)
		mates[i].holds()
		lamps[i].flares()
	_face(_toward(hero))
	_enter("pour_next" if times > 0 else "pour_up")
	times += 1
	sea = Bargain.Sea.rises(self, those)


func _burns(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"centres":
			_glides(k)
			if over:
				_pours(hero)
		"pour_up", "pour_next":
			sea.fill = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("pour")
		"pour":
			if ms >= BLOW and not struck:
				struck = true
				sea.lands()
				sea = null
				Game.shake(5, 420)
				for i in 6:                            # with the fire over them they bend, and hold
					lamps[i].bends(int(Lesson.far(global_position, Bargain.LAMPS[i]) / Bargain.Sea.RUNS), Bargain.Sea.BURNS + 60)
			if over:
				_pours(hero)
		"empty":
			if over:
				_rest(120)


# ---- Just Like You

func mirrored(p: Vector2) -> Vector2:
	## On the other side of the middle, as far from it; but never on top of him.
	var q := (p - MID) / LIES
	if q.length() < 27.0:
		q = (q.normalized() if q.length() > 1.0 else Vector2.DOWN) * 27.0
	return kept(MID - q * LIES)


func _does_as_he_does(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"glides":
			_glides(k)
			if over:
				_enter("mirrors")
		"mirrors":
			var before := global_position
			global_position = before.move_toward(mirrored(hero.global_position), GLIDES / 60.0)
			stands = before.distance_to(global_position) < 0.35
			walked += before.distance_to(global_position)
			play("idle" if stands else "walk")
			aim = posmod(hero.dir + 4, 8)
			marker.mark(global_position, BAND, hero.global_position - global_position)
			marker.aims = true
			if over:                                   # right on to the edge of the place
				global_position = global_position.round()
				way = _toward(hero)
				run = maxf(Lesson.far(global_position, hero.global_position) + 40.0, reaches(global_position, way) + 34.0)
				_enter("mirror_up")
				marker.mark(global_position, BAND, way * LIES * run)
		"mirror_up":
			_face(way)
			marker.progress = float(ms) / (_long(state) + BLOW)
			if over:
				_enter("mirror_cut")
		"mirror_cut":
			if ms >= BLOW and not struck:
				struck = true
				times += 1
				marker.land()
				Game.shake(3, 200)
				Bargain.Ink.runs(get_parent(), global_position, way, run, BAND)
				if marker.holds(hero.global_position):
					hurts(hero, "mirror", hero.global_position - way * LIES * 10.0)
			if over:
				if times < int(CUTS[half()]):
					_enter("mirrors")
				else:
					_rest(rest_ms)


# ---- I Can End This Now

func _closes(hero: Hero) -> bool:
	## Is Lio too far off for this stroke? Then he is with him first.
	var far := Lesson.far(global_position, hero.global_position)
	if count > 2 or far <= 86.0:
		return false
	from = global_position
	goal = kept(from + _toward(hero) * LIES * minf(165.0, far - 60.0)).round()
	return true


func _can_end_it(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"raise":
			way = _toward(hero)
			_face(way)
			if over:
				_enter("closes" if _closes(hero) else "counts")
		"closes":
			_glides(k)
			if over:
				_enter("counts")
		"counts":                                      # it writes, and he strikes; it writes more, and he strikes further. While it writes he turns with Lio
			if not struck:
				struck = true
				book.writes(count, int(_long(state) * 0.8))
				lines.goes_round(count)
				Bargain.Flake.rises(get_parent(), global_position, 3 + 2 * count, 18.0, 30.0)
				Game.shake(1 + count / 2, 120)
			play("raise" if count > 0 and ms < 240 else "hold")
			var last := count == 3
			if k < (0.92 if last else 0.45) or not flood.visible:
				way = _toward(hero)
				_face(way)
				flood.mark(global_position, way, Bargain.Ink.LONG[count], Bargain.Ink.WIDE[count])
			flood.progress = 0.0 if last else float(ms) / (_long(state) + BLOW * 2)
			if over and last:
				book.writes(4)
				_enter("full")
			elif over:
				lines.pulls()
				_enter("fell")
		"full":
			flood.progress = float(ms) / (_long(state) + BLOW * 2)
			_flakes(110, 22.0, 70.0)
			if over:
				lines.pulls()
				_enter("fell")
		"fell":
			if ms >= BLOW * 2 and not struck:
				struck = true
				_throws(hero)
			if over and count < 3:
				count += 1
				_enter("closes" if _closes(hero) else "counts")
			elif over:
				_enter("stuck")
		"stuck":
			if over:
				_rest(rest_ms)


func _throws(hero: Hero) -> void:
	## All that it has written; and part of it flies up, and has to come down again.
	var last := count == 3
	flood.land()
	book.blanks()
	Game.shake(3 + count, 240 + 60 * count)
	if flood.holds(hero.global_position):
		hurts(hero, "fell" if last else "thrown", hero.global_position - way * LIES * 10.0)
	Bargain.Ink.runs(get_parent(), flood.position, way, flood.long, flood.broad, false, last)
	for i in 4 + count:
		var p := flood.position + (way * (34.0 + (flood.long - 40.0) * i / (3 + count)) + way.orthogonal() * randf_range(-26, 26)) * LIES
		if p.y > Bargain.TOP + 8.0:
			Bargain.Blot.falls(get_parent(), p, 1500)
	for i in int(RAINS[half()][count]):
		Bargain.Rain.comes(self, shower.bind(int(MANY[half()])), 220 + 440 * i, FALLS[half()], DROP)


func shower(many: int) -> Array:
	## One where Lio is on his way to, some close about him, and the others anywhere.
	var hero := Lesson.hero_of(self)
	var at := [hero.global_position + hero.velocity.limit_length(76.0) * 0.11]
	for n in 240:
		if at.size() >= many:
			break
		var p := Vector2(randf_range(Stage.LEFT + 24, Stage.RIGHT - 24), randf_range(Bargain.TOP + 24.0, 290.0))
		if n < 60 and at.size() < 4:
			p = hero.global_position + Vector2.from_angle(randf() * TAU) * randf_range(84.0, 130.0) * LIES
		if Rect2(Stage.LEFT + 10, Bargain.TOP + 20.0, Stage.BROAD - 20, 276.0 - Bargain.TOP).has_point(p) and at.all(func(q: Vector2) -> bool: return Lesson.far(p, q) > 78.0):
			at.append(p)
	return at


# ---- I Am Enough

func six_round(p: Vector2) -> Array:
	## Six places round there. Where the ground ends one of them lies on the other side, further out.
	var turn := randf() * PI / 3.0
	return range(6).map(func(i: int) -> Vector2:
		var w := Vector2.from_angle(turn + PI / 3.0 * i)
		var all := reaches(p, w)
		var far := minf(all, AROUND[half()]) if all >= 64.0 else -minf(reaches(p, -w), float(AROUND[half()]) + 34.0)
		return (p + w * far * LIES).round())


func _tears_loose(hero: Hero, at: Vector2, all_at_once: int) -> void:
	var those := six_round(hero.global_position).map(func(p: Vector2) -> Bargain.Twin: return Bargain.Twin.tears_loose(self, p, at))
	if all_at_once > 0:
		Bargain.Volley.of(self, those, Bargain.Twin.SLIDES, all_at_once, 0.2)
		return
	for i in 3:                                        # two, and two, and two
		Bargain.Volley.of(self, those.slice(2 * i, 2 * i + 2), Bargain.Twin.SLIDES + i * int(GAPS[half()]), TELLS[half()], 0.28)


func _is_enough(ms: int, k: float, over: bool, hero: Hero) -> void:
	match state:
		"tears":                                       # all that he throws, in the light of six lamps
			if ms >= _long(state) / 2 and not struck:
				struck = true
				Game.shake(4, 260)
				Bargain.Flake.rises(get_parent(), global_position, 8, 26.0, 60.0)
				_tears_loose(hero, global_position, 0)
			if over:
				goal = global_position
				then = "gone"
				_enter("sinks")
		"gone":
			if all_of("volleys").any(func(v: Bargain.Volley) -> bool: return v.ran_at < 0):
				return
			if second and times == 0:                  # and later on all six once more
				times = 1
				_tears_loose(hero, goal, STAR)
			else:
				_enter("plunges")
		"plunges":                                     # and last he himself, from above
			if k < 0.2 or not marker.visible:
				goal = kept(hero.global_position).round()
				marker.mark(goal, PLUNGE)
			marker.progress = k
			var left := _long(state) - ms
			if left > FALLS_FOR:
				return
			if not sprite.visible:
				global_position = goal
				_face(_toward(hero))
				dir = aim
				sprite.visible = true
				shadow.visible = true
			sink(-roundf(HIGH * pow(clampf(float(left) / FALLS_FOR, 0.0, 1.0), 0.85)))
			if over:
				_enter("crashes")
		"crashes":
			if not struck:
				_lands(hero, "plunge", 7, 360)
				Unwritten.splat(get_parent(), global_position, 1)
				Bargain.Flake.rises(get_parent(), global_position, 10, 30.0, 50.0)
				_blots(global_position, 7, 40.0, 84.0, 1600)
				if second:
					Bargain.Rain.comes(self, Bargain.around.bind(global_position, float(FLUNG[0]), int(FLUNG[2]), randf() * TAU), 0, 505, FLUNG[1], "swell", false)
				Bargain.Rain.comes(self, shower.bind(int(MANY[half()])), 350 if second else 135, FALLS[half()], DROP)
			if over:
				_enter("plunged")
		"plunged":
			if over:
				_rest(rest_ms)


# ---- at half his strength: no more asking

func _swells(over: bool) -> void:
	if not struck:
		struck = true
		second = true
		turn_i = 0
		then = ""
		says(SAID["more"], over_him(), 1100)
		book.flips()
		for i in SWELLS.size():                        # all his ink bursts out of him, ring by ring
			var s: Array = SWELLS[i]
			var late := maxi(0, int(s[0]) - 690)
			Bargain.Rain.comes(self, Bargain.around.bind(global_position, s[1], s[3], 0.3 * i), late, int(s[0]) - late, s[2], "swell", false)
	_flakes(80, 24.0)
	if over:
		_rest(90)


# ---- the end

func _ends_so(ms: int) -> void:
	aim = 2
	for i in 6:
		if ms >= int(T[0]) + 130 * i and not told.has("crack%d" % i):       # one light after the other, from within
			told["crack%d" % i] = true
			cracks.opens(i)
			Council.Spark.burst(get_parent(), global_position, 34.0, i, 6, 22.0)
			Game.shake(1, 100)
	if ms >= T[1]:                                     # like dried ink
		if not told.has("crumbles"):
			told["crumbles"] = true
			play("crumble")
			for i in 6:
				mates[i].lowers()
				Council.Flight.goes(get_parent(), global_position + Vector2(0, 8), Bargain.LAMPS[i] + Vector2(0, 18), i).born += 300 + 110 * i
		cracks.visible = ms < int(T[1]) + 420
		shadow.visible = ms < int(T[1]) + 900
		if ms < int(T[1]) + 1700:
			_flakes(130, 16.0, 50.0, 3)
	if ms >= T[2] and not told.has("flees"):
		told["flees"] = true
		book.visible = false
		Bargain.Bird.flees(get_parent(), book.at)
	if ms >= T[3] and place.opens < 0:                 # and there he sits
		place.opens = Game.now()
		Game.shake(3, 700)
	if ms >= T[4]:
		dead = true
		died.emit()


# ---- how he is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := maxi(0, Game.now() - state_at)
	match state:
		"waits":
			return clampi((ms - FORMS) / 167, 0, 7)
		"stalk", "mirrors":
			return super(true) if stands else int(walked / LOOP) % 8
		"counts":
			return ms / 60 if anim == "raise" else super(true)
		"plunges":
			return int(_long(state) - ms <= FALLS_FOR / 2)
		"swells":
			return 0 if ms < 500 else 1 if ms < 660 else 2 + ms / 167 % 2
		"ends":
			return super(false)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func _striking() -> bool:
	return state in ["waits", "dash", "cut", "back", "swing", "pour", "mirror_cut", "fell", "crashes"] or ending


func _end(_hero: Hero) -> void:
	pass
