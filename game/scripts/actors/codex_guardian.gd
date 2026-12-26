class_name CodexGuardian
extends Boss
## The Codex Guardian (docs/script/arc-7-you-didnt-ask.md, chapter 20). "A giant made of ink and loose pages rises in front of an empty stone pedestal." The Book lay there for a thousand years, and its
## ink ran down over the stone; when it vanished the ink stayed, put on what loose pages there were, and rose. For seventy years nobody has come to read. What the fight is made of is in unwritten.gd.
## The numbers are the preview page's, too (page/js/boss-data.js, combat-codex.js):
## The one rule: it has to read whatever is written, to the last word; it can't help it. (What its own quill has written it knows already.) And its ink is wet: whoever has stepped into it writes, with
## his boots. So it comes, bends down, and goes along his steps with its finger, and for every few of them it pays with a page. When it has none left it can't stand any more. WHOEVER READS, PAYS.
## Dot, Dot, Dot: one where he is, one where he will be. Crossed Out: through him, one way and the other. Between the Lines: over the whole floor, every other line; and then what is between them.
## In the Margin: a snail, as the monks drew them; and a moth, that has come to his light. Moths eat books: it goes after it, spreads its hands, and claps them shut over it, and over him. Paper Cut: the pages that it has paid with fly back to it, edge on. Turn the Page (from half its HP on): it does, and they all stand on it. Moths
## have been at that page.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [1500, "rise", [0]],                      # a puddle, and what was torn out of books
	"wells": [498, "rise", [0, 1, 2, 3, 4, 5]],
	"bids": [600, "bid_windup", [0, 1, 2, 3]],
	"dots": [450, "bid", [0, 1, 2, 3, 4]],             # (each of them)
	"drips": [420, "bid", [4]],
	"crosses": [9000, "bid", []],                      # (till the last line is drawn)
	"leads": [9000, "write", []],                      # (till it has come to the end)
	"draws": [1020, "write", []],
	"hunts": [2400, "glide", []],                      # (till it stands beside him)
	"spreads": [640, "clap_windup", [0, 1, 2, 3]],
	"claps": [996, "clap", [0, 1, 2, 2, 3, 3, 4, 4, 4, 4, 5, 5]],                                       # and looks whether it has got it
	"breaks": [900, "read_windup", [0, 0, 1, 1, 1]],
	"hears": [501, "read_windup", [0, 1, 2]],
	"comes": [9000, "glide", []],                      # (till it is where the line begins)
	"reads": [9000, "read", []],                       # (till there is no more)
	"stops": [900, "idle", []],
	"melts": [415, "melt", [0, 1, 2, 3, 4]],
	"pool": [3000, "pool", []],
	"calls": [1000, "pool", []],
	"rises": [498, "rise", [0, 1, 2, 3, 4, 5]],
	"returns": [9000, "glide", []],
	"goes": [9000, "glide", []],
	"grips": [2100, "turn_windup", [0, 1, 2, 3, 2, 3, 2, 3, 2, 3]],
	"turns": [830, "turn", [0, 0, 1, 1, 2, 2, 2, 3, 4, 5]],
	"ebbs": [415, "melt", [0, 1, 2, 3, 4]],
	"pours": [9000, "pool", []],
	"home": [498, "rise", [0, 1, 2, 3, 4, 5]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"dot": 0.8, "cross": 1.0, "line": 0.8, "stop": 0.9, "snail": 0.7, "clap": 1.0, "dart": 0.45, "page": 1.3}
const TURNS := [["dots", "cross", "lines", "snail", "dots", "moth", "lines"], ["turn", "cross", "moth", "lines", "snail", "turn", "dots", "lines"]]     # in turn; in the second half
const OPEN := {"reads": 1.5, "melts": 1.5, "pool": 1.5, "calls": 1.5}                                  # so much a blow does then
const PAYS := 0.007                                    # of its HP: for a page
const BREAKS := 0.015                                  # and for a sentence that breaks off
const RUNS := ["grips", "turns", "leads", "crosses", "draws", "stops"]                                  # what goes on whether it is struck or not
const GROUND := Unwritten.GROUND
const HP := 2150
const LATE := 0.5                                      # of its HP: the second half
const PAGES := [10, 13]                                # so many it has round its shoulders,
const EACH := 2                                        # so many steps it reads for one,
const ENOUGH := 7                                      # and so many make a line that it can't leave alone
const A_WORD := 100                                    # ms: one step
const DOTS := [3, 4]
const CROSSES := [2, 3]
const APART := 350                                     # ms: from one line through him to the next
const SNAILS := [1, 2]
const CLAP := 28.0                                     # px over the ground: a ring so wide is under its hands,
const HANDS := 51.0                                    # and so far ahead of it they meet
const HOME := Vector2(120, 128)
const ROOM := Rect2(18, 108, 204, 186)                 # where it stands,
const DRIPS := Rect2(14, 100, 212, 200)                # and where a drop can fall: from there its ring reaches into every corner
const BEHIND := Vector2(120, 91)                       # the pedestal: there it ends
## Where the finger is with which it reads, in px from its feet, for each of its ways (art/src/handdrawn/codex/poses.py).
const FINGER := [Vector2(39, 1), Vector2(30, 13), Vector2(-2, 18), Vector2(-34, 12), Vector2(-43, -1), Vector2(-26, -12), Vector2(2, -18), Vector2(29, -10)]

var floor_ := Unwritten.Floor.new()
var stand := Unwritten.Stand.new()
var quill := Unwritten.Quill.new()
var behind := Unwritten.Whirl.new()                    # its pages, those on the far side of it,
var before := Unwritten.Whirl.new()                    # and on the near one
var lines: Unwritten.Lines
var page: Unwritten.Turned
var prey: Unwritten.Moth                               # the one that it is after
var side := 0                                          # which way it looks as it stands beside him
var turn_i := 0
var late := false
var count := 0
var pages_left := 0
var read := 0                                          # so many steps so far
var read_at := 0                                       # when it read the last one,
var last_word := Vector2.ZERO                          # and where that is
var owes := 0                                          # so many moves of its own since it has read
var pages_turned := 0
var heard := false
var ending := false
var met := Vector2.ZERO                                # where the last blow met it


func _ready() -> void:
	super()
	high = 34.0
	speed = 0.0
	farewell = "Whoever reads, pays"
	lingers = 3.8
	rest_ms = 850
	for p in Unwritten.PICTURES:
		pages.append(Game.tex(Unwritten.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = HOME
	floor_.it = self
	quill.it = self
	quill.position = HOME
	quill.up = 0.0
	quill.unseen = true
	for w: Unwritten.Whirl in [behind, before]:
		w.it = self
	before.front = true
	add_child(behind)
	move_child(behind, sprite.get_index())
	add_child(before)
	for n in [floor_, stand, quill]:
		get_parent().add_child.call_deferred(n)
	for i in Unwritten.Moth.WHERE.size():
		var m := Unwritten.Moth.new()
		m.i = i
		get_parent().add_child.call_deferred(m)
	for n in get_parent().get_children():              # a library has no broken columns
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([0, 34, 240, 56])                      # the shelves,
	level.block([98, 92, 44, 9])                       # and the pedestal
	aim = 2
	dir = 2
	state = "waits"
	state_at = -1
	sprite.visible = false
	shadow.visible = false
	remove_from_group("foe")


func here() -> bool:
	return not dead and not ending and not state in ["waits", "wells"]


func most() -> int:
	return PAGES[int(late)]


func shoulder() -> Vector2:
	## There its quill hangs in the air.
	var ahead := Vector2.from_angle(dir * PI / 4.0)
	return global_position + (ahead.orthogonal() * -34.0 - ahead * 5.0) * GROUND


# ---- blows

func nearest(at: Vector2) -> Vector2:
	var half := Vector2(box.x / 2.0, 6.0)
	return Vector2(clampf(at.x, global_position.x - half.x, global_position.x + half.x), clampf(at.y, global_position.y - half.y, global_position.y + half.y))


func told_at() -> Vector2:
	return met


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or ending or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"dot": 14, "cross": 18, "line": 20, "stop": 14, "snail": 18, "clap": 24, "dart": 6, "page": 0}[move]
	if move == "page":
		blow["toss_px"] = 26.0
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if not here():
		return
	met = global_position + Vector2(0, -34 if not state in ["pool", "calls"] else 0)
	var t := maxi(stop_until, Game.now())
	super(clampi(roundi(dmg * float(OPEN.get(state, 1.0))), 1, maxi(1, hp - 1)), at, tier, stun_ms)
	if OWN.has(state) and state_at >= 0 and not state in RUNS:         # a blow stops it, too: then it goes on
		state_at += maxi(0, stop_until - t)
	_is_it_over()


func _loses(much: float, where: Vector2) -> void:
	## What it pays with.
	var n := mini(maxi(1, roundi(max_hp * much)), hp - 1)
	if dead or ending or n < 1:
		return
	hp -= n
	hp_changed.emit()
	FX.number(get_parent(), where + Vector2(0, -14), n, false)
	_is_it_over()


func _is_it_over() -> void:
	var hero := Lesson.hero_of(self)
	if ending or hp > 1 or hero == null or hero.dead:
		return
	ending = true
	_clears()
	remove_from_group("foe")
	pages_left = 0
	_enter("pours" if state in ["pool", "calls"] else "ebbs")


# ---- what is said to it by what it is made of

func breaks_off(at: Vector2) -> void:
	## Lio has struck the quill, in the middle of a sentence.
	if is_instance_valid(lines):
		lines.breaks()
	lines = null
	floor_.blot(at, 1)
	Unwritten.flecks(get_parent(), at, 1)
	Game.shake(3, 180)
	_loses(BREAKS, at)
	if state == "leads":
		_enter("breaks")


func gets_one() -> void:
	pages_left = mini(most(), pages_left + 1)


# ---- how it goes on

func _enter(next: String) -> void:
	if dead:
		return
	state = next
	state_at = Game.now()
	struck = false
	anim = ""
	play(OWN[next][1])


func _rest(ms: int) -> void:
	marker.visible = false
	z_index = 0
	super(ms)


func _clears() -> void:
	## All that is on its way is gone.
	z_index = 0
	for n in get_tree().get_nodes_in_group("unwritten"):
		n.queue_free()
	for s: Unwritten.Snail in get_tree().get_nodes_in_group("snails"):
		s.bursts()
	for m: Unwritten.Moth in get_tree().get_nodes_in_group("moths"):
		m.over = Vector2.INF
	lines = null
	page = null
	quill.leaves()


func _next(hero: Hero) -> void:
	if not late and hp <= max_hp * LATE:
		late = true
		turn_i = 0
		pages_left += PAGES[1] - PAGES[0]
	if owes > 0 and floor_.unread().size() >= ENOUGH:
		owes = 0                                       # something is written there!
		Unwritten.say(get_parent(), global_position + Vector2(0, -112), "WHO...?" if heard else "WHO... WROTE... THIS?", 700)
		heard = true
		_enter("hears")
		return
	owes += 1
	count = 0
	var turns: Array = TURNS[int(late)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	if attack == "turn":
		_enter("goes")
		return
	if attack == "moth":
		_enter("hunts")
		return
	_enter("bids")
	if attack == "dots":
		quill.then(hero.global_position, Unwritten.Drop.FROM + 6.0, Game.now() + int(OWN["bids"][0]) - 40)
	else:
		quill.then(quill.position, quill.up + 16.0, Game.now() + int(OWN["bids"][0]) - 60)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
		floor_.blot(HOME, 2, 2600)
		for i in PAGES[0]:
			var a := TAU * i / PAGES[0] + 0.3
			var at := HOME + Vector2(cos(a) * 74.0, sin(a) * 26.0 + 22.0)
			var l := Unwritten.Leaf.torn(self, i, at + Vector2(8, -4), 6.0, at)
			l.tame = true
	var ms := t - state_at
	var long := float(OWN[state][0])
	var over := ms >= long
	var to := hero.global_position - global_position
	velocity = Vector2.ZERO
	match state:
		"waits":
			if ms > 300 and ms % 150 < 17:             # it drips, upwards
				Unwritten.Plays.at(get_parent(), "drop", Unwritten.Drop.CELL, Unwritten.Drop.STANDS, HOME + Vector2(randf_range(-20, 20), randf_range(-8, 4)), 8, 11, 0)
			if ms > 900 and not struck:
				struck = true
				for l: Unwritten.Leaf in get_tree().get_nodes_in_group("leaves"):
					l.edge(180 + l.i * 40)
			if over:
				sprite.visible = true
				shadow.visible = true
				quill.unseen = false
				Unwritten.Plays.at(get_parent(), "drop", Unwritten.Drop.CELL, Unwritten.Drop.STANDS, HOME + Vector2(0, 3), 3, 7, 1)
				Game.shake(4, 320)
				Unwritten.say(get_parent(), HOME + Vector2(0, -112), "WHO... READS...?", 900)
				_enter("wells")
		"wells":
			if over:
				add_to_group("foe")
				pages_left = PAGES[0]
				_rest(700)
		"bids":
			_face(to)
			if over:
				_begins(hero)
		"dots":
			_face(to)
			if over:
				count += 1
				if count < int(DOTS[int(late)]):
					_enter("dots")
					_drips(hero)
				else:
					_enter("drips")
		"drips":
			if over:
				quill.leaves()
				_rest(rest_ms)
		"draws":
			_face(to)
			_lures(hero)
			if over:
				quill.leaves()
				_enter("hunts")
		"hunts":
			_lures(hero)
			if ms > 60 and _hunts(hero) or over:
				_spreads(hero)
		"spreads":
			marker.progress = float(ms) / long
			if over:
				_enter("claps")
		"claps":
			if not struck and ms >= STEP_MS:
				_claps(hero)
			if over:
				_rest(rest_ms)
		"crosses":
			_face(to)
			var n := int(CROSSES[int(late)])
			if count < n and ms >= count * APART:
				Unwritten.Cross.through(self, hero.global_position + (hero.velocity * 0.6 if count == 2 else Vector2.ZERO), count)
				count += 1
			if ms >= (n - 1) * APART + Unwritten.Cross.TAKES + Unwritten.Cross.RACES + 260:
				quill.leaves()
				_rest(rest_ms)
		"leads":
			_face(to)
			if not is_instance_valid(lines) or lines.over:
				if is_instance_valid(lines):
					lines.queue_free()
				lines = null
				_rest(rest_ms)
		"breaks":
			if over:
				_rest(rest_ms)
		"hears":
			var ps := floor_.unread()
			if ps:
				_face(ps[0].at - global_position)
			if over:
				_enter("comes")
		"comes":
			_comes()
		"reads":
			_reads(t)
		"stops":
			if over:
				quill.leaves()
				_enter("returns")
		"melts":
			if over:
				_enter("pool")
		"pool":
			if over:
				_enter("calls")
				var j := 0
				for l: Unwritten.Leaf in get_tree().get_nodes_in_group("leaves"):
					l.edge(int(OWN["calls"][0]) + 60 * j)
					j += 1
		"calls":
			if over:
				_enter("rises")
				Game.shake(3, 200)
		"rises":
			if over:
				_rest(rest_ms)
		"returns", "goes":
			if ms > 60 and _glides(HOME, 170.0):
				if state == "returns":
					_rest(rest_ms / 2)
				else:
					_face(Vector2.DOWN)
					if dir == 2:
						_enter("grips")
						page = Unwritten.Turned.stands_up(self, 1 + pages_turned % 2, 3 if pages_turned == 0 else 2)
						pages_turned += 1
						Unwritten.say(get_parent(), HOME + Vector2(0, -112), "READ ON...", 900)
			elif global_position.distance_to(HOME) > 6.0:
				_face(HOME - global_position)
		"grips":
			if is_instance_valid(page) and page.ms() >= Unwritten.Turned.GRIPS or over:
				z_index = 4                            # (it throws the page: that doesn't fall on it)
				_enter("turns")
		"turns":
			if over:
				page = null
				_rest(rest_ms)
		"ebbs":
			if over:
				_enter("pours")
		"pours":
			_face(Vector2.DOWN)
			if _glides(BEHIND, maxf(90.0, Unwritten.far(global_position, BEHIND) / maxf(0.15, 1.1 - ms / 1000.0))) and dir == 2:
				_enter("home")
		"home":
			if over:
				crashed = true                         # (nothing hits the ground)
				stop_until = t
				hp = 0
				hp_changed.emit()
				fall()


func _begins(hero: Hero) -> void:
	match attack:
		"dots":
			_enter("dots")
			_drips(hero)
		"cross":
			_enter("crosses")
		"lines":
			_enter("leads")
			lines = Unwritten.Lines.begins(self, int(late))
		"snail":
			_enter("draws")
			for i in int(SNAILS[int(late)]):
				var x := 24.0 if (hero.global_position.x > 120.0) != (i == 1) else 216.0
				Unwritten.Snail.from_margin(self, Vector2(x, clampf(hero.global_position.y + 34.0 * i, 128, 280)), i)


func _drips(hero: Hero) -> void:
	## Where he is; and then where he will be.
	var at := hero.global_position + (hero.velocity * 0.55 if count % 2 == 1 else Vector2.ZERO)
	at = at.clamp(DRIPS.position, DRIPS.end)
	Unwritten.Drop.falls(self, at)
	quill.then(at, Unwritten.Drop.FROM, Game.now() + 540)


# ---- a moth in the margin

func _lures(hero: Hero) -> void:
	## It comes to his light, and flies round it.
	if not is_instance_valid(prey) or prey.over == Vector2.INF:
		for m: Unwritten.Moth in get_tree().get_nodes_in_group("moths"):
			if not is_instance_valid(prey) or m.global_position.distance_to(hero.global_position) < prey.global_position.distance_to(hero.global_position):
				prey = m
	prey.over = hero.global_position + Vector2(0, -16)


func _hunts(hero: Hero) -> bool:
	## It goes there, and stands beside him, or behind him: from the near side it would hide him. True: there it is.
	var best := INF
	var goal := global_position
	for d in 8:
		var at := hero.global_position - Vector2.from_angle(d * PI / 4.0) * GROUND * HANDS
		var q := at.clamp(ROOM.position, ROOM.end)
		var costs := Unwritten.far(q, global_position) + 6.0 * Unwritten.far(q, at) + (0.0 if d < 5 else 140.0) - (30.0 if d == side else 0.0)
		if costs < best:
			best = costs
			goal = q
			side = d
	var there := _glides(goal, 175.0)
	if Unwritten.far(goal, global_position) < 34.0:
		aim = side
	else:
		_face(hero.global_position - global_position)
	return there and dir == side


func _spreads(hero: Hero) -> void:
	aim = dir8((hero.global_position - global_position) / GROUND) if dir != side else side
	var at := (global_position + Vector2.from_angle(aim * PI / 4.0) * GROUND * HANDS).round()
	if Unwritten.far(at, hero.global_position) < 24.0:
		at = hero.global_position.round()
	_enter("spreads")
	marker.mark(at.clamp(DRIPS.position, DRIPS.end), CLAP)
	marker.lean = GROUND.y
	prey.over = marker.position + Vector2(0, -14)
	Unwritten.say(get_parent(), global_position + Vector2(0, -112), "SHH...", 500)


func _claps(hero: Hero) -> void:
	struck = true
	marker.land()
	Game.shake(3, 220)
	Unwritten.Plays.at(get_parent(), "dust", Vector2i(100, 64), Vector2i(50, 42), marker.position, 0, 6, 1)
	floor_.blot(marker.position, 1)                    # its hands are wet, too
	prey.over = marker.position + Vector2(0, -70)      # (it has got away)
	get_tree().create_timer(0.7).timeout.connect(func() -> void:
		if is_instance_valid(prey) and state != "hunts" and state != "draws":
			prey.over = Vector2.INF)
	if marker.holds(hero.global_position):
		harms(hero, "clap", global_position)


# ---- it reads

func _looks_along(ps: Array[Unwritten.Print]) -> void:
	## It stands beside the line, on the far side of it if it can, and looks down at it.
	var a := ps[0].at
	var u := (ps[mini(4, ps.size() - 1)].at - a) / GROUND
	if u.length() < 8.0:
		u = Vector2.RIGHT
	var n := u.orthogonal().normalized()
	if absf(n.y) > 0.35:
		n *= signf(n.y)
	elif (global_position - a).x * n.x > 0.0 and ROOM.has_point(a + n * 44.0) or not ROOM.has_point(a - n * 44.0):
		n = -n                                         # it stays on the side where it is
	_face(n * GROUND)


func _comes() -> void:
	var ps := floor_.unread()
	if ps.is_empty():
		_enter("returns")
		return
	_looks_along(ps)
	if _glides(ps[0].at - FINGER[aim], 175.0) and dir == aim:
		last_word = ps[0].at
		read_at = Game.now()
		_enter("reads")


func _reads(t: int) -> void:
	var ps := floor_.unread()
	if ps.is_empty():
		if t - read_at > 240:                          # and a full stop
			Unwritten.Drop.falls(self, last_word, 700, 16.0, 1, "stop")
			quill.then(last_word, 30.0, t + 520)
			quill.then(last_word, 34.0, t + 620)
			quill.then(last_word, 0.0, t + 700, Unwritten.Quill.RACES)
			quill.then(last_word, 20.0, t + 900)
			_enter("stops")
		return
	var p := ps[0]
	if p.at.distance_to(last_word) > 32.0:             # it goes on somewhere else
		_enter("comes")
		return
	_looks_along(ps)
	_glides(p.at - FINGER[aim], 150.0)
	if t - read_at < A_WORD or (global_position + FINGER[dir]).distance_to(p.at) > 14.0 and t - read_at < 420:
		return
	p.read_at = t
	read_at = t
	last_word = p.at
	read += 1
	if read % EACH:
		return
	pages_left -= 1                                    # whoever reads, pays
	var from := before.place(maxi(0, pages_left))
	Unwritten.Leaf.torn(self, read / EACH, global_position + Vector2(from.x, 0), -from.y, global_position + Vector2.from_angle(read * 2.4) * Vector2(randf_range(26, 58), randf_range(12, 28)))
	_loses(PAYS, p.at)
	if pages_left <= 0 and not ending:
		Unwritten.say(get_parent(), global_position + Vector2(0, -100), "...PAID...", 900)
		Game.shake(4, 260)
		_enter("melts")


func _glides(to: Vector2, px: float) -> bool:
	if not ending:
		to = to.clamp(ROOM.position, ROOM.end)
	var by := (to - global_position) / GROUND
	var step := px * get_physics_process_delta_time()
	if by.length() <= step:
		global_position = to
		return true
	global_position += by.normalized() * step * GROUND
	return false


# ---- how it is seen

func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][2]
	if shown.is_empty():
		return super(true)
	var ms := page.ms() - (0 if state == "grips" else Unwritten.Turned.GRIPS) if state in ["grips", "turns"] and is_instance_valid(page) else Game.now() - state_at
	return shown[clampi(int(float(ms) / float(OWN[state][0]) * shown.size()), 0, shown.size() - 1)]


func _frame(loop: bool) -> void:
	if state != "crosses" or dead:
		super(loop)
		return
	var f := -1                                        # up, and down with every line
	for j in int(CROSSES[int(late)]):
		var ms := Game.now() - state_at - j * APART - Unwritten.Cross.TAKES + STEP_MS
		if ms >= 0:
			f = mini(4, ms / STEP_MS)
	_show("bid_windup" if f < 0 else "bid", 3 if f < 0 else f)


func _striking() -> bool:
	return state in ["melts", "pool", "calls", "rises", "turns", "goes", "returns", "claps"] or ending


func _physics_process(dt: float) -> void:
	super(dt)
	if dead or ending:
		return
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and get_tree().get_nodes_in_group("unwritten"):
		_clears()


# ---- the end

func on_death() -> void:
	super()
	get_tree().create_timer(0.8).timeout.connect(func() -> void:
		if is_inside_tree():
			Unwritten.say(get_parent(), BEHIND + Vector2(0, -62), "WHO... READS...?", 700))


func _free_it(hero: Hero) -> void:
	## The pedestal is empty. Its ink runs down into the letters, and it washes the floor.
	super(hero)
	freed.position = Unwritten.STAND - global_position
	shadow.position = freed.position
	stand.visible = false
	floor_.washes = Game.now()
	quill.unseen = true
	Unwritten.Plays.at(get_parent(), "drop", Unwritten.Drop.CELL, Unwritten.Drop.STANDS, quill.position, 3, 7, 0)
	get_parent().add_child(Unwritten.Rain.new())
	for i in 12:                                       # and its pages go back to where they belong
		var l := Unwritten.Leaf.torn(self, i, global_position + Vector2(randf_range(-30, 30), 4), randf_range(40, 100), global_position)
		l.home(Vector2([14, 40, 68, 172, 200, 226][i % 6] + randf_range(-5, 5), [24, 48, 70][i % 3]), i * 90)
	for l: Unwritten.Leaf in get_tree().get_nodes_in_group("leaves"):
		if l.does == Unwritten.Leaf.LYING:
			l.home(Vector2([20, 52, 78, 164, 190, 220][l.i % 6], [30, 54, 74][l.i % 3]), 300 + l.i * 60)
	for m: Unwritten.Moth in get_tree().get_nodes_in_group("moths"):
		m.sits = true
