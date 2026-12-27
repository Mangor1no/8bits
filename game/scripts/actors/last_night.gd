class_name LastNight
extends Boss
## The Echo of the Last Night (docs/script/arc-6-no-one-offered.md, chapter 16). In the great council hall of drowned Concord "a huge shadow rises: the memory of the Long Night
## itself". Here all six peoples shouted, and nobody listened; and it has stayed in the hall as an echo stays. It leans on their table with both fists, and has the last word.
## So in this hall everything comes back, and it is Lio who answers. What the fight is made of is in whispers.gd. The numbers are the preview page's, too (page/js/boss-data.js,
## combat-echo.js):
## Fist on the Table: BOOM! The ring runs out, the oval wall throws it back, and all of it comes together on the Listening Stone, right across the hall. Whoever strikes it
## there answers: HEY! And that is something it has never heard: it holds its ears shut. Unanswered it bursts, and goes home the way it came.
## Off the Table: its arm, all round; and half a second later its arm's echo, from the other side.
## Boom, Boom, Boom: its fist comes down on Lio, and before that is over a smaller one where he is going, and a smaller one still, five of them.
## Everybody Shouting: the six stand at their seats, and shout, all of them at once, again and again; and what they shout comes back from the wall in two. One of them is quiet, and
## would like to say something: go and listen. Their lamp burns from then on, and they shout no more.
## Point by Point: the six medals off its chain fly along the brass in the floor, and then their echoes between it, and all come together on the Stone, too. Struck there, they fly home.
## The Last Word (from half its strength on): both fists, and every light goes out as its word runs through the hall. The answer brings the light back; but it has to have the last
## word, and answers again, and quicker. The third time it doesn't know what to say.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [1000, "rise", [0]],                      # a table in an empty hall
	"rises": [1000, "rise", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]],
	"raises": [716, "shout_windup", [0, 1, 2, 3]],
	"shouts": [498, "shout", [0, 1, 2, 3, 4, 5]],
	"leans": [6000, "idle", []],                       # (till it has come back)
	"hears": [332, "heard", [0, 1, 2, 3]],
	"deaf": [2300, "deaf", []],
	"recovers": [249, "recover", [0, 1, 2]],
	"swings": [741, "sweep_windup", [0, 1, 2]],
	"sweeps": [415, "sweep", [0, 1, 2, 3, 4]],
	"echoes": [540, "idle", []],
	"aims": [690, "reach_windup", [0, 1, 1, 2]],
	"reaches": [332, "reach", [0, 1, 2, 3]],
	"lies": [1600, "reach", [3]],                      # its hand is out there
	"beckons": [249, "call_windup", [0, 1, 2]],
	"calls": [8600, "call", []],
	"struck": [249, "struck", [0, 1, 2]],
	"dizzy": [2150, "dizzy", []],
	"counts": [900, "sweep_windup", [0, 1, 1, 2, 2]],
	"flings": [415, "sweep", [0, 1, 2, 3, 4]],
	"once_more": [300, "sweep_windup", [1, 2]],
	"rears": [1010, "both_windup", [0, 1, 2, 3, 3]],
	"both": [498, "both", [0, 1, 2, 3, 4, 5]],
	"volleys": [332, "volley", [0, 1, 2, 3]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"boom": 1.1, "shout": 0.7, "weak": 0.4, "burst": 0.9, "sweep": 1.0, "swept": 0.55, "fist0": 1.1, "fist1": 0.85, "fist2": 0.7, "fist3": 0.55, "fist4": 0.45, "balloon0": 0.5, "balloon1": 0.35, "medal": 0.6}
const TURNS := [["shout", "reach", "call", "shout", "fling"], ["night", "reach", "call", "night", "fling"]]           # in turn; in the second half
const SOFT := {"hears": 1.5, "deaf": 1.5, "recovers": 1.5, "struck": 1.5, "dizzy": 1.5, "lies": 1.25}                 # so much a blow does then
const HURT := {"heard": 0.05, "last": 0.1, "medals": 0.065, "seat": 0.04}                                              # of its HP: what an answer does to it
const GROUND := Whispers.GROUND
const TABLE := Whispers.TABLE
const STONE := Whispers.STONE
const HP := 1800
const START := Vector2(120, 240)
const BOARD := Vector2(27, 14)                         # the table: so far from its middle a sword meets it
const BANG := 92.0                                     # px over the ground: so far its fist on the table is felt,
const BOTH := 110.0                                    # and both of them;
const ARM := 132.0                                     # so far its arm goes round,
const ROUND := 1.78                                    # and so far to either side,
const BACKS := [1, 2]                                  # and so often that comes back
const SPEAKS := 184.0                                  # px a second, over the ground: its word,
const WEAKLY := 166.0                                  # what goes home unanswered,
const ANSWERS := 238.0                                 # and an answer
const QUICKER := 1.2                                   # and so much with each word that comes after
const LAST := 2                                        # so often it answers back
const HOLDS := 950                                     # ms: so long it stands on the Stone
const FISTS := [740, 573, 505, 446, 396]               # ms: so long each fist is on its way;
const SOON := 472                                      # so soon the second one sets out,
const AFTER := 320                                     # so long after that the next,
const STAYS := [674, 404]                              # and so long its other one lies there, and an echo
const HAUNTS := [1263, 1937]                           # ms: in its second half one comes by itself, as the hall waits for its word, and as they shout
const BEYOND := 960                                    # and as often as this, always, on him who stands beyond the brass
const SALVOS := [2, 3]                                 # so often the medals fly,
const SALVO := 715                                     # ms: and so long after one another
const MANY := [7, 11]                                  # so many shout at once, at least
const LISTENS := 600.0                                 # ms: as long as that Lio listens
const NEARBY := 62.0                                   # px over the ground, from where one stands to listen
const EACH := 1900                                     # ms: so often they shout
const LOUDER := 380                                    # ms: so much longer it holds its ears for each who has been heard
const CLOSE := 118.0                                   # px over the ground: who stands nearer than this
const PATIENT := 5600                                  # is swept off, but not more often than this

var turn_i := 0
var late := false                                      # it is its second half
var spoke := false                                     # it has spoken once
var last_words := 0                                    # so often it will answer back yet
var quicker := 1.0
var swept_at := 0
var met := TABLE                                       # where the last blow met it
var hand: Whispers.Fist                                # its own, out there
var fists := 0
var fist_at := 0
var out_at := 0                                        # then the next comes down on him out there
var backs := 0                                         # so often its arm will come back yet
var salvo := 0
var home := 0                                          # which of the medals hang over the Stone (bits)
var quiet: Whispers.Seat                               # who would like to say something
var seats: Array[Whispers.Seat] = []
var stone := Whispers.Stone.new()
var ways := Whispers.Ways.new()
var gloom := Whispers.Gloom.new()
var stars: Array[Drift.Stars] = [Drift.Stars.new(), Drift.Stars.new()]


func _ready() -> void:
	super()
	speed = 0.0
	high = 22.0
	lingers = 5.4                                      # (its signs light up, one after another)
	rest_ms = 260
	for p in Whispers.PICTURES:
		pages.append(Game.tex(Whispers.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = TABLE
	marker.tone = Color8(0xE4, 0x30, 0x4C)
	marker.lean = GROUND.y
	shadow.texture = blob(63, 27)
	shadow.position = Vector2(0, 1)
	for i in 2:
		stars[i].near = i == 1
		stars[i].visible = false
		stars[i].high = 64.0
		add_child(stars[i])
	move_child(stars[0], sprite.get_index())
	for i in 6:
		seats.append(Whispers.Seat.stands(self, i))
	ways.tone = marker.tone
	gloom.it = self
	gloom.shine = Whispers.Shine.new()
	gloom.shine.it = self
	for n in [Whispers.Hall.new(), Whispers.Bubbles.new(), stone, ways, gloom, gloom.shine]:
		get_parent().add_child.call_deferred(n)
	var room := Whispers.ROOM
	for wall in [[TABLE.x - 22, TABLE.y - 8, 44, 15], [Stage.LEFT, 34, Stage.BROAD, room.position.y - 34.0], [Stage.LEFT, room.end.y, Stage.BROAD, 304.0 - room.end.y]]:
		get_parent().get_parent().block(wall)
	var hero := Lesson.hero_of(self)
	if hero:
		hero.position = START
	state = "waits"
	state_at = -1
	remove_from_group("foe")
	play("rise")


func _begins() -> void:
	## The screen has opened: there is a table.
	for n in get_parent().get_children():
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.visible = false
	for i in 2:
		var c := Drift.columns(get_parent())[i]
		var cap := Whispers.picture("column", Vector2i(44, 68), Vector2i(22, 56))
		cap.frame = i
		cap.position = Vector2(c.get_center().x, c.end.y + 0.1)
		get_parent().add_child(cap)
		gloom.things.append(cap)
	_enter("waits")


# ---- blows

func nearest(at: Vector2) -> Vector2:
	## A sword meets it anywhere round the table; and on its fist, where that lies.
	var best := _edge(at, global_position, BOARD)
	if is_instance_valid(hand) and hand.lies():
		var q := _edge(at, hand.position, Vector2(18, 10))
		if q.distance_to(at) < best.distance_to(at):
			best = q
	return best


static func _edge(at: Vector2, middle: Vector2, half: Vector2) -> Vector2:
	var to := (at - middle) / half
	return at if to.length() <= 1.0 else middle + to.normalized() * half


func told_at() -> Vector2:
	return met


func here() -> bool:
	return not state in ["waits", "rises"]


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"shout": 12, "weak": 6, "medal": 10, "balloon0": 8, "balloon1": 6, "balloon2": 4, "swept": 14}.get(move, 20)
	if move in ["fist0", "sweep", "burst"]:
		blow["toss_px"] = {"sweep": 44.0}.get(move, 26.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or not here():
		return
	met = global_position
	if is_instance_valid(hand) and hand.lies() and nearest(at).distance_to(hand.position) < 22.0:
		met = hand.position
	var t := maxi(stop_until, Game.now())
	super(roundi(dmg * float(SOFT.get(state, 1.0))), at, tier, stun_ms)
	if not dead and OWN.has(state) and state_at >= 0:  # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)


func _hurts(how: String, more := 0.0) -> void:
	met = global_position
	super.take_hit(maxi(1, roundi(max_hp * (float(HURT[how]) + more))), global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 90, "shake_px": 0})


func _heard() -> int:
	return seats.filter(func(s): return s.heard).size()


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][1])
	for s in stars:
		s.visible = next == "dizzy"


func _rest(ms: int) -> void:
	marker.visible = false
	super(ms)
	for s in stars:
		s.visible = false


func _busy() -> bool:
	## Something of it is still under way, and will come back.
	return get_tree().get_nodes_in_group("whisper").any(func(w): return not w.is_queued_for_deletion())


func _next(hero: Hero) -> void:
	if not late and hp * 2 <= max_hp and not _busy():
		late = true
		turn_i = 0
		rest_ms = 170
	if Whispers.far(hero.global_position, TABLE) < CLOSE and Game.now() - swept_at > PATIENT:
		attack = "sweep"
	else:
		var turns: Array = TURNS[int(late)]
		attack = turns[turn_i % turns.size()]
		if attack == "call" and _heard() > 4:          # (hardly anybody is left who would shout)
			attack = "fling"
		if attack in ["shout", "night", "fling"] and _busy():
			attack = "reach"
		else:
			turn_i += 1
	_looks(hero)
	match attack:
		"shout":
			marker.mark(TABLE, BANG)
			marker.lean = GROUND.y
			_enter("raises")
		"night":
			marker.mark(TABLE, BOTH)
			marker.lean = GROUND.y
			last_words = LAST
			_enter("rears")
		"sweep":
			swept_at = Game.now()
			backs = BACKS[int(late)]
			_enter("swings")
			_fans(hero)
		"reach":
			hand = Whispers.Fist.falls(self, 0, hero.global_position, FISTS[0], 260)
			fists = 1
			fist_at = Game.now() + SOON
			_enter("aims")
		"call":
			_enter("beckons")
		"fling":
			salvo = 0
			ways.tells(0, int(OWN["counts"][0]))
			_enter("counts")


func _looks(hero: Hero) -> void:
	_face((hero.global_position - global_position) / GROUND)


func _fans(hero: Hero) -> void:
	if hero:
		_looks(hero)
	marker.fan(TABLE, ARM, Whispers.GROUND * Vector2.from_angle(aim * PI / 4.0), ROUND, GROUND.y)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var long := float(OWN[state][0])
	if state == "deaf":
		long += LOUDER * _heard() + (1500.0 if quicker > 1.3 else 0.0)
	var k := clampf(ms / long, 0.0, 1.0)
	var over := ms >= long
	velocity = Vector2.ZERO
	match state:
		"waits":
			if over:
				_enter("rises")
		"rises":
			if not struck and k > 0.6:
				struck = true
				Game.shake(4, 500)
				for x in [-24, 0, 24]:
					Whispers.puff(get_parent(), TABLE + Vector2(x, -10), 2)
			if over:
				_rest(320)
		"raises", "rears":
			if k < 0.7:
				_looks(hero)
			marker.progress = k
			if over:
				dir = aim
				_enter("shouts" if state == "raises" else "both")
		"shouts", "both":
			if not struck and ms >= STEP_MS * 2:
				_speaks(hero, SPEAKS)
			if over:
				if state == "shouts" and spoke:
					_rest(rest_ms)
				else:                                  # it wants to hear what comes of it
					spoke = true
					_enter("leans")
		"leans":
			_looks(hero)
			if _busy():
				_haunts(HAUNTS[0], hero)
			if over or not _busy():
				_rest(rest_ms)
		"volleys":
			if not struck and ms >= STEP_MS:
				_speaks(hero, SPEAKS * quicker)
			if over:
				_enter("leans")
		"hears":
			if over:
				_enter("deaf")
		"deaf", "dizzy":
			if over:
				quicker = 1.0
				_enter("recovers")
		"recovers":
			if over:
				_rest(180)
		"swings":
			if k < 0.5:
				_fans(hero)
			marker.progress = k
			if over:
				dir = aim
				_enter("sweeps")
		"sweeps":
			if not struck and ms >= STEP_MS:
				_sweeps(hero, false)
			if over:
				_enter("echoes")
				_fans(null)
		"echoes":                                      # and that comes back, too
			marker.progress = k
			if over:
				_sweeps(hero, true)
				backs -= 1
				if backs > 0:
					_enter("echoes")
					_fans(null)
				else:
					_rest(rest_ms)
		"aims":
			_looks(hero)
			_echoes(hero)
			if over:
				dir = aim
				_enter("reaches")
		"reaches":
			_echoes(hero)
			if over:
				_enter("lies")
		"lies":
			_looks(hero)
			_echoes(hero)
			if over:
				_lets_go()
				Whispers.puff(get_parent(), global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(24, 12) + Vector2(0, -16), 1)
				_rest(rest_ms)
		"beckons":
			if over:
				_calls(hero)
		"calls":
			_looks(hero)
			_haunts(HAUNTS[1], hero)
			_goes_round(hero, t)
			if state == "calls" and over:
				_hush()
				_rest(rest_ms)
		"struck":
			if over:
				_enter("dizzy")
		"counts":
			if k < 0.6:
				_looks(hero)
			if over:
				dir = aim
				_enter("flings")
		"flings":
			if not struck and ms >= STEP_MS:
				struck = true
				ways.lands()
				Whispers.Medals.fly(self, salvo % 2)
				salvo += 1
				if salvo < SALVOS[int(late)]:          # and as they fly the floor turns red between them
					ways.tells(salvo % 2, SALVO)
			if over:
				if salvo < SALVOS[int(late)]:
					_enter("once_more")
				else:
					_rest(rest_ms)
		"once_more":
			if over:
				_enter("flings")



func _physics_process(dt: float) -> void:
	super(dt)
	if not dead and here() and not is_in_group("foe"):
		add_to_group("foe")
	_beyond()
	stone.hums = _busy() and get_tree().get_nodes_in_group("whisper").any(func(w): return w is Whispers.Knot or w is Whispers.Sound and w.goal.x > 0.0 or w is Whispers.Medals and w.speed > 0.0)


func _striking() -> bool:
	return OWN.has(state) and not state in ["waits", "rises", "raises", "leans", "deaf", "recovers", "swings", "aims", "calls", "beckons", "dizzy", "counts", "once_more", "rears"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][2]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(Game.now() - state_at) / float(OWN[state][0]) * shown.size()), 0, shown.size() - 1)]


# ---- its word, and Lio's

func _speaks(hero: Hero, fast: float) -> void:
	struck = true
	var night := state != "shouts"
	marker.land()
	if marker.visible and marker.holds(hero.global_position):
		harms(hero, "boom", global_position)
	Game.shake(7 if night else 5, 380)
	Whispers.booms(get_parent(), TABLE, 0 if state == "both" else 1)
	Whispers.shards(get_parent(), TABLE, 16, Whispers.LOUD + Whispers.SMOKE, 18.0, 44.0)
	Whispers.say(get_parent(), TABLE + Vector2(0, -66), "BOOM!")
	var s := Whispers.Sound.goes(self, TABLE, Whispers.Sound.SHOUT, fast)
	if night:
		fist_at = Game.now() + 760
		gloom.falls(s)


func arrives(what: Node) -> void:
	## Something has got to where it was going.
	if dead:
		return
	if what is Whispers.Medals:
		var all := get_tree().get_nodes_in_group("whisper").filter(func(w): return not w.is_queued_for_deletion())
		var knots := all.filter(func(w): return w is Whispers.Knot)
		if what.speed > 0.0 and not knots.is_empty():
			home |= 1 << what.row
			knots[0].more()
		elif what.speed > 0.0:
			home = 1 << what.row
			Whispers.Knot.ties(self, "medals", HOLDS + SALVO * (SALVOS[int(late)] - 1))
		elif what.gold and not all.any(func(w): return w is Whispers.Medals and w.gold):             # there it has its six points back
			_lets_go()
			_hush()
			Whispers.shards(get_parent(), TABLE, 18, Whispers.GOLD, 30.0, 18.0)
			_enter("struck")
			_hurts("medals")
	elif what is Whispers.Sound:
		if what.kind == Whispers.Sound.SHOUT:
			Whispers.Knot.ties(self, "shout", HOLDS)
		elif what.kind == Whispers.Sound.ANSWER:
			if last_words > 0:                         # it has to have the last word
				last_words -= 1
				quicker *= QUICKER
				_lets_go()
				marker.mark(TABLE, BANG)
				marker.lean = GROUND.y
				_enter("volleys")
			else:
				_hears()


func answered(knot: Whispers.Knot) -> void:
	var hero := Lesson.hero_of(self)
	stone.gold_until = Game.now() + 1200
	Whispers.say(get_parent(), (hero.global_position if hero else STONE) + Vector2(0, -44), "HEY!", Whispers.HIS)
	Game.shake(3, 200)
	for s in seats:                                    # and all who have been heard say it with him
		if s.heard and s.part == "":
			s.does("heard")
	if knot.what == "medals":
		for m in get_tree().get_nodes_in_group("whisper"):
			if m is Whispers.Medals:
				m.turns()
		for row in 2:
			if home >> row & 1:
				Whispers.Medals.fly(self, row, true, true)
	else:
		var s := Whispers.Sound.goes(self, STONE, Whispers.Sound.ANSWER, ANSWERS * quicker)
		if gloom.there():
			gloom.lifts(s)


func unanswered(knot: Whispers.Knot) -> void:
	last_words = 0
	quicker = 1.0
	if knot.what == "medals":
		var late_ := 0.0
		for row in 2:
			if home >> row & 1:                        # (one after the other, as they came)
				get_tree().create_timer(late_).timeout.connect(func():
					if is_inside_tree() and not dead:
						Whispers.Medals.fly(self, row, true))
				late_ += SALVO / 1000.0
	else:
		Whispers.Sound.goes(self, STONE, Whispers.Sound.WEAK, WEAKLY)


func _hears() -> void:
	## Somebody has answered. It has never happened before.
	_lets_go()
	_hush()
	Whispers.shards(get_parent(), TABLE, 16, Whispers.GOLD, 30.0, 18.0)
	Whispers.say(get_parent(), TABLE + Vector2(0, -70), "HEY!", Whispers.HIS)
	Game.shake(5, 300)
	_enter("hears")
	_hurts("last" if quicker > 1.3 else "heard", 0.006 * _heard())


# ---- Off the Table

func _sweeps(hero: Hero, back: bool) -> void:
	struck = true
	marker.land()
	Whispers.once(get_parent(), "arc", Vector2i(296, 148), Vector2i(148, 82), TABLE + Vector2(0, 1), dir + (8 if back else 0), 1, 72)
	Game.shake(2 if back else 4, 200)
	if marker.holds(hero.global_position):
		harms(hero, "swept" if back else "sweep", global_position)


# ---- Boom, Boom, Boom

func _lets_go() -> void:
	## Its fists are smoke again.
	marker.visible = false
	ways.clears()
	fists = 0
	for f in get_tree().get_nodes_in_group("fist"):
		f.goes()


func _echoes(hero: Hero) -> void:
	## A smaller one, where he is going, before the last one has come down. (In its second half its other fist comes after them all.)
	if fists == 0 or fists >= FISTS.size() + int(late) or Game.now() < fist_at:
		return
	var size := fists % FISTS.size()
	Whispers.Fist.falls(self, size, _ahead(hero, FISTS[size] * 0.4), FISTS[size], 0, STAYS[int(size > 0)])
	fist_at = Game.now() + AFTER
	fists += 1


func _haunts(every: int, hero: Hero) -> void:
	## And what it has said before comes down on him by itself.
	if late and Game.now() >= fist_at:
		fist_at = Game.now() + every
		Whispers.Fist.falls(self, 2, _ahead(hero, 200.0), FISTS[2] + 100, 0, 390)


func _beyond() -> void:
	## Beyond the brass nobody answers: there what it has said comes down on him, again and again.
	var hero := Lesson.hero_of(self)
	if dead or not here() or hero == null or hero.dead or Whispers.rim(hero.global_position) < 1.04:
		out_at = Game.now() + BEYOND / 2
	elif Game.now() >= out_at:
		out_at = Game.now() + BEYOND
		Whispers.Fist.falls(self, 1, _ahead(hero, 200.0), FISTS[1] + 100, 0, 300)


static func _ahead(hero: Hero, ms: float) -> Vector2:
	return hero.global_position + hero.velocity.limit_length(76.0) * ms / 1000.0


# ---- Everybody Shouting

func _calls(hero: Hero) -> void:
	_enter("calls")
	fist_at = Game.now() + 1600
	quiet = null
	for s in seats:                                    # the one who is furthest from him
		if not s.heard and (quiet == null or Whispers.far(s.position, hero.global_position) > Whispers.far(quiet.position, hero.global_position)):
			quiet = s
	var n := 0
	for s in seats:
		s.listened = 0.0
		s.does("comes")
		if not s.heard and s != quiet:
			s.shouts_at = Game.now() + 540 + n * 60
			n += 1


func _goes_round(hero: Hero, t: int) -> void:
	var many := ceili(float(MANY[int(late)]) / maxi(1, seats.filter(func(s): return not s.heard and s != quiet).size()))
	for s in seats:
		if s.part == "comes" and t - s.since >= Whispers.Seat.COMES:
			s.does("quiet" if s == quiet else "looks" if s.heard else "shouts")
		elif s.part == "shouts" and t >= s.shouts_at:
			s.shouts_at = t + EACH
			var from := Whispers.within(s.position, 0.96)
			for i in many:
				Whispers.Balloon.flies(self, from, ((hero.global_position - from) / GROUND).rotated((i - (many - 1) / 2.0) * 0.3))
	if quiet and quiet.part == "quiet":
		var by := Whispers.far(hero.global_position, quiet.inside()) < NEARBY * 0.5 and hero.sprite.position.y >= 0.0
		quiet.listened = maxf(0.0, quiet.listened + (1.0 if by else -0.6) * get_physics_process_delta_time() * 1000.0)
		if quiet.listened >= LISTENS:
			_listens(quiet)


func _listens(s: Whispers.Seat) -> void:
	## Somebody does.
	s.heard = true
	s.does("heard")
	Whispers.shards(get_parent(), s.position, 12, Whispers.GOLD, 24.0, 10.0)
	_hush(s)
	_enter("struck")
	_hurts("seat")


func _hush(but: Whispers.Seat = null) -> void:
	for b in get_tree().get_nodes_in_group("balloon"):
		b.pops()
	for s in seats:
		if s != but and s.part in ["comes", "shouts", "quiet", "looks"]:
			s.does("goes")
	quiet = null


# ---- the end

func on_death() -> void:
	_lets_go()
	_hush()
	gloom.ends()
	super()
	for s in stars:
		s.visible = false
	for i in 6:                                        # all of them have been heard
		var s: Whispers.Seat = seats[[0, 3, 1, 4, 2, 5][i]]
		get_tree().create_timer(0.5 + 0.22 * i).timeout.connect(func():
			s.heard = true
			s.does("heard"))


func _free_it(hero: Hero) -> void:
	## The last word is another one: as its six signs light up, all the hall hears it.
	super(hero)
	get_tree().create_timer(2.45).timeout.connect(func():
		if is_inside_tree():
			Whispers.Sound.goes(self, TABLE, Whispers.Sound.ANSWER, 172.0).last = true)
