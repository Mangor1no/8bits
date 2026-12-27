class_name CodexGuardian
extends Boss
## The Codex Guardian (docs/script/arc-7-you-didnt-ask.md, chapter 20). "A giant made of ink and loose pages rises in front of an empty stone pedestal." The Book lay there for a thousand years, and its
## ink ran down over the stone; when it vanished the ink stayed, put on what loose pages there were, and rose. For seventy years nobody has come to read. What the fight is made of is in unwritten.gd.
## The numbers are the preview page's, too (page/js/boss-data.js, combat-codex.js):
## The one rule: it has to read whatever is written, to the last word; it can't help it. (What its own quill has written it knows already.) And its ink is wet: whoever has stepped into it writes, with
## his boots. So it comes, bends down, and goes along his steps with its finger, and for every few of them it pays with a page. When it has none left it can't stand any more. WHOEVER READS, PAYS.
## Dot, Dot, Dot: three jabs of its long finger, where he is and that way he is going; and then the flat of its other hand: STOP. Ink flies out from under it. Later all of it twice.
## Crossed Out: it hatches. Three strokes beside each other, one of them through him, and three across, with both quills three more. One stands in what they leave free.
## Between the Lines: over the whole floor, every other line; and then what is between them. Later with a quill for each half of the page.
## In the Margin: snails, as the monks drew them. They draw themselves in and roll right across the floor, at him, like wheels; and whoever strikes one sends it back, into its side. And moths, that
## have come to his light, all ten of them: moths eat books! It goes after them, spreads its hands and claps them shut over them, and over him, again and again, and each clap costs it a page.
## Paper Cut: the pages that it has paid with fly back to it, edge on, and as it wells up again ink bursts out all round. Turn the Page (from half its HP on): it does, two of them on end, and they all
## stand on it. Moths have been at that page.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [1500, "rise", [0]],                      # a puddle, and what was torn out of books
	"wells": [498, "rise", [0, 1, 2, 3, 4, 5]],
	"bids": [350, "bid_windup", [0, 1, 2, 3]],
	"nears": [760, "glide", []],                       # (till its finger is over him)
	"jabs": [9000, "jab", []],                         # (these three show what their rings say: _frame)
	"slaps": [9000, "slap", []],
	"crosses": [9000, "bid", []],                      # (till the last stroke is drawn)
	"leads": [12000, "write", []],                     # (till they have come to the end)
	"draws": [520, "write", []],
	"hunts": [760, "glide", []],                       # (till it stands beside him)
	"spreads": [9000, "clap_windup", []],
	"claps": [332, "clap", [0, 1, 2, 3]],
	"looks": [910, "clap", [3, 4, 4, 4, 4, 4, 5, 5]],  # and looks whether it has got one
	"breaks": [670, "read_windup", [0, 0, 1, 1, 1]],
	"hears": [350, "read_windup", [0, 1, 2]],
	"comes": [9000, "glide", []],                      # (till it is where the line begins)
	"reads": [9000, "read", []],                       # (till there is no more)
	"melts": [415, "melt", [0, 1, 2, 3, 4]],
	"pool": [1770, "pool", []],
	"calls": [800, "pool", []],
	"rises": [498, "rise", [0, 1, 2, 3, 4, 5]],
	"goes": [9000, "glide", []],
	"grips": [1600, "turn_windup", [0, 1, 2, 3, 2, 3, 2, 3]],
	"turns": [830, "turn", [0, 0, 1, 1, 2, 2, 2, 3, 4, 5]],
	"ebbs": [415, "melt", [0, 1, 2, 3, 4]],
	"pours": [9000, "pool", []],
	"home": [498, "rise", [0, 1, 2, 3, 4, 5]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"dot": 0.6, "slap": 1.0, "spat": 0.4, "cross": 1.0, "line": 0.8, "stop": 1.0, "burst": 0.8, "snail": 0.9, "clap": 1.0, "dart": 0.45, "page": 1.3}
const BLOWS := {"dot": [13, 0], "slap": [22, 22], "spat": [6, 0], "cross": [18, 0], "line": [20, 0], "stop": [22, 22], "burst": [21, 20], "snail": [20, 16], "clap": [24, 0], "dart": [6, 0], "page": [4, 26]}      # px: so far, and so high, each throws him
const TURNS := [["dots", "cross", "snail", "lines", "moth"], ["turn", "dots", "cross", "moth", "snail", "lines"]]     # in turn; in the second half
const OPEN := {"reads": 1.5, "melts": 1.5, "pool": 1.5, "calls": 1.5, "looks": 1.5}                    # so much a blow does then
const PAYS := 0.006                                    # of its HP: for a page,
const BREAKS := 0.015                                  # for a sentence that breaks off,
const KNOCKED := 0.025                                 # and for its own snail in its side
const RUNS := ["grips", "turns", "leads", "crosses", "draws", "jabs", "slaps", "spreads", "calls"]      # what goes on whether it is struck or not
const IDLES := ["rest", "bids", "hears", "crosses", "leads", "draws", "looks", "breaks"]               # in these it only stands there: never before him
const GROUND := Unwritten.GROUND
const HP := 1900
const LATE := 0.5                                      # of its HP: the second half
const RESTS := [320, 240]                              # ms
const FAST := {"nears": 332.0, "hunts": 356.0, "comes": 285.0, "reads": 238.0, "home": 309.0}           # px a second, over the ground
const PAGES := [14, 20]                                # so many it has round its shoulders,
const EACH := 2                                        # so many steps it reads for one,
const ENOUGH := 9                                      # and so many make a line that it can't leave alone,
const BUSY := 2                                        # after so many moves of its own
const A_WORD := 63                                     # ms: one step
const DOT := 42.0                                      # px over the ground: its finger's ring,
const DOTS := [540, 332, 249]                          # ms: the first of three, and from one to the next (later),
const DOTTED := Vector2(52, 40)                        # px on the picture, too,
const ROUNDS := [1, 2]
const SLAP := 86.0                                     # and its hand's,
const SLAPS := 640
const SPATS := [6, 8]                                  # and so much ink flies out from under it
const CROSSES := [6, 9]
const APART := [245, 215]                              # ms: from one stroke to the next,
const BESIDE := Vector2(119, 46)                       # px on the picture: to the one beside it, of the slanting ones, and of the straight ones
const SNAILS := [2, 3]
const CLAPS := [3, 5]
const CLAP := 56.0                                     # px over the ground: a ring so wide is under both its hands,
const CLAP_TAKES := [715, 470, 420]                    # ms: the first time, and then, and later on,
const CLAP_HUNTS := 280                                # and so long it goes after him before the next
const HOME := Vector2(120, 128)
const ROOM := Rect2(Stage.LEFT + 18, 108, Stage.BROAD - 36, 186)    # where it stands,
const DRIPS := Rect2(Stage.LEFT + 14, 100, Stage.BROAD - 28, 200)                # and where a drop can fall: from there its ring reaches into every corner
const BEHIND := Vector2(120, 91)                       # the pedestal: there it ends
## Where the finger is with which it reads, in px from its feet, for each of its ways (art/src/handdrawn/codex/poses.py).
const JAB := [Vector2(50, 2), Vector2(32, 16), Vector2(-5, 21), Vector2(-40, 13), Vector2(-51, -2), Vector2(-33, -16), Vector2(12, -21), Vector2(35, -13)]                  # where that finger comes down,
const PALM := [Vector2(50, -5), Vector2(39, 9), Vector2(16, 15), Vector2(-32, 12), Vector2(-51, -1), Vector2(-42, -18), Vector2(-6, -23), Vector2(31, -15)]                # the flat of its other hand,
const CLASP := [Vector2(51, 0), Vector2(36, 18), Vector2(0, 25.5), Vector2(-36, 18), Vector2(-51, 0), Vector2(-36, -18), Vector2(0, -25.5), Vector2(36, -18)]              # and where its two hands meet
const FINGER := [Vector2(39, 1), Vector2(30, 13), Vector2(-2, 18), Vector2(-34, 12), Vector2(-43, -1), Vector2(-26, -12), Vector2(2, -18), Vector2(29, -10)]

var floor_ := Unwritten.Floor.new()
var stand := Unwritten.Stand.new()
var quills: Array[Unwritten.Quill] = []                # one, and later one more
var behind := Unwritten.Whirl.new()                    # its pages, those on the far side of it,
var before := Unwritten.Whirl.new()                    # and on the near one
var lines: Array = []                                  # what they write (Unwritten.Lines)
var page: Unwritten.Turned
var swarm := Vector2.INF                               # there all its moths are now
var side := 0                                          # which way it has to look, so that its hand is over that place
var dots: Array = []                                   # where its finger comes down, and when
var ring: Array = [Vector2.ZERO, 0, 0]                 # where its hand does, since when one sees that, and when
var hatch: Array = []                                  # three strokes: through where, which kind, and on which side the next is
var order := [0, 1, 2]
var shed := 0                                          # so many pages it has lost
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
	rest_ms = RESTS[0]
	for p in Unwritten.PICTURES:
		pages.append(Game.tex(Unwritten.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = HOME
	floor_.it = self
	_quill(1.0).unseen = true
	for w: Unwritten.Whirl in [behind, before]:
		w.it = self
	before.front = true
	add_child(behind)
	move_child(behind, sprite.get_index())
	add_child(before)
	for n in [floor_, stand]:
		get_parent().add_child.call_deferred(n)
	for i in Unwritten.Moth.WHERE.size():
		var m := Unwritten.Moth.new()
		m.i = i
		m.it = self
		get_parent().add_child.call_deferred(m)
	for n in get_parent().get_children():              # a library has no broken columns
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	var level: Level = get_parent().get_parent()
	for s: CollisionShape2D in level.blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	level.block([Stage.LEFT, 34, Stage.BROAD, 56])     # the shelves,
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


func shoulder(hangs := 1.0) -> Vector2:
	## There a quill of its hangs in the air.
	var ahead := Vector2.from_angle(dir * PI / 4.0)
	return global_position + (ahead.orthogonal() * -34.0 * hangs - ahead * 5.0) * GROUND


func _quill(hangs: float) -> Unwritten.Quill:
	var q := Unwritten.Quill.new()
	q.it = self
	q.hangs = hangs
	q.position = global_position
	q.up = 0.0
	quills.append(q)
	get_parent().add_child.call_deferred(q)
	return q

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
	blow["knockback_px"] = BLOWS[move][0]
	if BLOWS[move][1]:
		blow["toss_px"] = float(BLOWS[move][1])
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

func breaks_off(quill: Unwritten.Quill) -> void:
	## Lio has struck a quill, in the middle of a sentence.
	var at := quill.position
	for l: Unwritten.Lines in lines:
		if is_instance_valid(l) and l.quill == quill:
			l.breaks()
	lines = lines.filter(func(l) -> bool: return is_instance_valid(l) and not l.over)
	floor_.blot(at, 1)
	Unwritten.flecks(get_parent(), at, 1)
	Game.shake(3, 180)
	_loses(BREAKS, at)
	if state == "leads" and lines.is_empty() and not ending:
		_enter("breaks")


func knocked(at: Vector2) -> void:
	## Its own snail, right in its side.
	Game.shake(6, 300)
	Unwritten.splat(get_parent(), at, 0)
	flash_until = Game.now() + 66
	for i in 3:
		_sheds()
	_loses(KNOCKED, at)
	if dead or ending or state in ["melts", "pool", "calls", "rises", "grips", "turns", "leads", "breaks"]:
		return
	if state == "rest":
		state_at = maxi(state_at, Game.now() + 590)
		return
	for n in get_tree().get_nodes_in_group("unwritten"):
		if not n is Unwritten.Drop:
			n.queue_free()
	for q in quills:
		q.leaves()
	if pages_left <= 0:
		_paid()
	else:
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
	swarm = Vector2.INF
	for q in quills:
		if q.todo.is_empty():
			q.leaves()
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
	lines = []
	page = null
	swarm = Vector2.INF
	for q in quills:
		q.leaves()

func _next(hero: Hero) -> void:
	if not late and hp <= max_hp * LATE:
		late = true
		turn_i = 0
		pages_left += PAGES[1] - PAGES[0]
		if rest_ms == RESTS[0]:
			rest_ms = RESTS[1]
		_quill(-1.0)                                   # (and one more quill)
	if owes >= BUSY and floor_.unread().size() >= ENOUGH:
		owes = 0                                       # something is written there!
		attack = "cut"
		Unwritten.say(get_parent(), global_position + Vector2(0, -112), "WHO...?" if heard else "WHO... WROTE... THIS?", 600)
		heard = true
		_enter("hears")
		return
	owes += 1
	count = 0
	var turns: Array = TURNS[int(late)]
	attack = turns[turn_i % turns.size()]
	turn_i += 1
	match attack:
		"turn":
			_enter("goes")
		"dots":
			_enter("nears")
		"moth":
			Unwritten.say(get_parent(), global_position + Vector2(0, -112), "SHH...", 500)
			swarm = hero.global_position + Vector2(0, -16)
			_enter("hunts")
		_:
			_enter("bids")
			for q in quills:
				q.then(q.position, q.up + 16.0, Game.now() + int(OWN["bids"][0]) - 60)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
		floor_.blot(HOME, 2, 2600)
		for i in PAGES[0]:
			var a := TAU * i / PAGES[0] + 0.3
			var at := HOME + Vector2(cos(a) * 112.0, sin(a) * 30.0 + 24.0)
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
				quills[0].unseen = false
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
		"nears":
			side = _stands(hero.global_position, JAB)
			if _hands(hero, hero.global_position, JAB, FAST["nears"]) and ms > 60 or over:
				_jabs(hero)
		"jabs":
			var d: Array = dots[2]
			for each: Array in dots:
				if t < int(each[1]) + 50:
					d = each
					break
			_hands(hero, d[0], JAB, FAST["nears"])
			if t >= int(dots[2][1]) + 60:
				_slaps(hero.global_position)
		"slaps":
			if t < int(ring[2]):
				_hands(hero, ring[0], PALM, FAST["nears"])
			elif t >= int(ring[2]) + 5 * STEP_MS:
				count += 1
				if attack == "dots" and count < int(ROUNDS[int(late)]):
					_enter("nears")
				else:
					_rest(rest_ms)
		"crosses":
			_face(to)
			var n := int(CROSSES[int(late)])
			var each := int(APART[int(late)])
			if count < n and ms >= count * each:
				_hatches(count, hero)
				count += 1
			if ms >= (n - 1) * each + Unwritten.Cross.TAKES + Unwritten.Cross.RACES + 170:
				_rest(rest_ms)
		"draws":
			_face(to)
			if over:
				_rest(rest_ms)
		"hunts":
			swarm = hero.global_position + Vector2(0, -16)
			side = _stands(hero.global_position, CLASP)
			if _hands(hero, hero.global_position, CLASP, FAST["hunts"]) and ms > 60 or ms >= (CLAP_HUNTS if count else int(long)):
				_spreads(hero)
		"spreads":
			swarm = Vector2(ring[0]) + Vector2(0, -14)
			_glides(Vector2(ring[0]) - Vector2(CLASP[side]), FAST["hunts"])
			if t >= int(ring[2]) - STEP_MS:
				_enter("claps")
		"claps":
			if over:
				count += 1
				if pages_left <= 0:
					_paid()
				elif count < int(CLAPS[int(late)]):
					_enter("hunts")
				else:
					swarm = Vector2.INF
					_enter("looks")
		"looks":
			if over:
				_rest(rest_ms)
		"leads":
			_face(to)
			lines = lines.filter(func(l) -> bool: return is_instance_valid(l) and not l.over)
			if lines.is_empty():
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
		"melts":
			if over:
				_enter("pool")
		"pool":
			if over:                                   # then they all fly back to it; and it wells up, and ink bursts out all round
				_enter("calls")
				ring = [global_position, 0, 0]
				var j := 0
				for l: Unwritten.Leaf in get_tree().get_nodes_in_group("leaves"):
					l.edge(int(OWN["calls"][0]) + 38 * j)
					j += 1
		"calls":
			if int(ring[2]) == 0 and ms >= int(long) - SLAPS:
				ring = [global_position, t, t + SLAPS]
				Unwritten.Ring.at(self, global_position, SLAP, SLAPS, "burst", _bursts)
			if over:
				_enter("rises")
		"rises":
			if over:
				_rest(rest_ms)
		"goes":
			if ms > 60 and _glides(HOME, FAST["home"]):
				_face(Vector2.DOWN)
				if dir == 2:
					count = 1
					_enter("grips")
					_turns_page(0)
			elif global_position.distance_to(HOME) > 6.0:
				_face(HOME - global_position)
		"grips":
			if not is_instance_valid(page):
				_rest(rest_ms)
			elif page.ms() >= page.grips():
				z_index = 4                            # (it throws the page: that doesn't fall on it)
				_enter("turns")
		"turns":
			if over:
				page = null
				z_index = 0
				if count < 2:                          # and one more
					count = 2
					_enter("grips")
					_turns_page(1)
				else:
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
		"cross":
			_enter("crosses")
		"lines":
			_enter("leads")
			lines = []
			for i in Unwritten.Lines.WAYS[int(late)].size():
				lines.append(Unwritten.Lines.begins(self, quills[i], i == 1, int(late)))
		"snail":
			_enter("draws")
			for i in int(SNAILS[int(late)]):
				Unwritten.Snail.from_margin(self, hero, i, quills[i] if i < quills.size() else null)


func _turns_page(again: int) -> void:
	page = Unwritten.Turned.stands_up(self, 1 + pages_turned % 2, 3 if again or pages_turned else 4, again)
	pages_turned += 1
	Unwritten.say(get_parent(), HOME + Vector2(0, -112), "AND ON..." if again else "READ ON...", 750)


# ---- its hands

func _stands(at: Vector2, hands: Array, then := Vector2.INF) -> int:
	## Which way it has to face so that its hand comes down there: from behind him, or from beside him; from the near side it would hide him. (then: and there, a little later)
	var best := INF
	var found := side
	for d in 8:
		var by: Vector2 = hands[d]
		var q := (at - by).clamp(ROOM.position, ROOM.end)
		var costs := Unwritten.far(q, global_position) + 6.0 * Unwritten.far(q, at - by) + (0.0 if d < 5 else 140.0) - (30.0 if d == side else 0.0)
		if then != Vector2.INF:
			costs += 4.0 * Unwritten.far((then - by).clamp(ROOM.position, ROOM.end), then - by)
		if costs < best:
			best = costs
			found = d
	return found


func _hands(hero: Hero, at: Vector2, hands: Array, px: float) -> bool:
	## It goes to where its hand is over that place. True: there it is.
	var goal := (at - Vector2(hands[side])).clamp(ROOM.position, ROOM.end)
	var there := _glides(goal, px)
	if Unwritten.far(goal, global_position) < 40.0:
		aim = side
	else:
		_face(hero.global_position - global_position)
	return there and dir == side


func _jabs(hero: Hero) -> void:
	## An ellipsis: one on him, and two more that way he is going.
	var room := Unwritten.FIELD
	var at := hero.global_position.clamp(room.position, room.end)
	var u := hero.velocity.normalized() if hero.velocity.length() > 10.0 else Vector2(-1.0 if hero.global_position.x < global_position.x else 1.0, 0)
	for i in 2:
		var q := at[i] + u[i] * DOTTED[i] * 2.0
		if q < room.position[i] or q > room.end[i]:
			u[i] = -u[i]
	_enter("jabs")
	dots = []
	for i in 3:
		var p := (at + u * DOTTED * i).clamp(room.position, room.end).round()
		var takes := int(DOTS[0]) + int(DOTS[1 + int(late)]) * i
		dots.append([p, Game.now() + takes])
		Unwritten.Ring.at(self, p, DOT, takes, "dot", _dots)
	side = _stands(at, JAB, dots[2][0])


func _dots(at: Vector2) -> void:
	Game.shake(2, 110)
	Unwritten.splat(get_parent(), at, 0)
	floor_.blot(at, 2)
	Unwritten.say(get_parent(), at + Vector2(0, -46), "DOT.", 200, true)


func _slaps(at: Vector2, move := "slap") -> void:
	## And the flat of its other hand. That is a full stop.
	at = at.clamp(Unwritten.FIELD.position, Unwritten.FIELD.end).round()
	side = _stands(at, PALM)
	_enter("slaps")
	ring = [at, Game.now(), Game.now() + SLAPS]
	Unwritten.Ring.at(self, at, SLAP, SLAPS, move, _stops)


func _stops(at: Vector2) -> void:
	_bursts(at)
	Unwritten.say(get_parent(), at + Vector2(0, -72), "STOP.", 350)
	var n := int(SPATS[int(late)])
	var turn := randf() * TAU
	for i in n:
		var u := Vector2.from_angle(turn + TAU / n * i + randf_range(-0.24, 0.24)) * GROUND * randf_range(72, 122)
		Unwritten.Drop.flies(self, at, (at + u).clamp(DRIPS.position, DRIPS.end), randi_range(470, 640))


func _bursts(at: Vector2) -> void:
	Game.shake(6, 300)
	Unwritten.splat(get_parent(), at, 1)
	floor_.blot(at, 4)


# ---- it crosses out

func _hatches(i: int, hero: Hero) -> void:
	## As one hatches: three beside each other, one of them through him; then three across, and then three straight ones.
	var j := i % 3
	if j == 0:
		var on := (hero.global_position + hero.velocity.limit_length(76.0) * 0.22).clamp(Vector2(Stage.LEFT + 6, 92), Vector2(Stage.RIGHT - 6, 300))
		if i == 0:                                     # (in a corner only one of them can go through him: that one first)
			order = [0, 1, 2] if Unwritten.Cross.middle(on, 0) != Vector2.INF or Unwritten.Cross.middle(on, 1) == Vector2.INF else [1, 0, 2]
		hatch = [on, order[i / 3], 1.0 if randf() < 0.5 else -1.0]
		if i < 6:
			Unwritten.say(get_parent(), hero.global_position + Vector2(0, -66), "NOR THIS..." if i else "NOT THIS...", 420)
	var kind := int(hatch[1])
	var by := float(hatch[2])
	var spot := Vector2.INF
	for k: float in [[0.0], [by, -2.0 * by], [-by, 2.0 * by]][j]:
		spot = Unwritten.Cross.middle(Vector2(hatch[0]) + (Vector2(0, BESIDE.y) if kind == 2 else Vector2(BESIDE.x, 0)) * k, kind, 3 if j else 1)
		if spot != Vector2.INF:
			break
	if spot == Vector2.INF:
		if j:
			return                                     # (there is no room for that one)
		var room: Rect2 = Unwritten.Cross.MIDDLES[kind]
		spot = Vector2(hatch[0]).clamp(room.position, room.end)
	Unwritten.Cross.through(self, spot, kind, i % 2 == 1, quills[i % quills.size()])


# ---- moths eat books

func _spreads(hero: Hero) -> void:
	## It spreads its hands, and claps them shut over the moths, and over him.
	if dir != side:
		side = dir8((hero.global_position - global_position) / GROUND)
	aim = side
	var at := global_position + Vector2(CLASP[side])
	if Unwritten.far(at, hero.global_position) < 46.0:
		at = hero.global_position
	at = at.clamp(DRIPS.position, DRIPS.end).round()
	var takes := int(CLAP_TAKES[1 + int(late) if count else 0])
	_enter("spreads")
	ring = [at, Game.now(), Game.now() + takes]
	Unwritten.Ring.at(self, at, CLAP, takes, "clap", _claps)


func _claps(at: Vector2) -> void:
	Game.shake(4, 220)
	Unwritten.Plays.at(get_parent(), "dust", Vector2i(160, 100), Vector2i(80, 62), at, 0, 6, 1)
	floor_.blot(at, 1)                                 # its hands are wet, too
	for m: Unwritten.Moth in get_tree().get_nodes_in_group("moths"):      # they have got away, all of them; and the wind of its own hands takes a page with it
		m.flees = at + Vector2(0, -26) + Vector2.from_angle(m.i * TAU / 10.0 + randf_range(-0.35, 0.35)) * Vector2(74, 40)
		m.flees_till = Game.now() + 320
	_sheds()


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
		_rest(rest_ms)
		return
	_looks_along(ps)
	if _glides(ps[0].at - FINGER[aim], FAST["comes"]) and dir == aim:
		last_word = ps[0].at
		read_at = Game.now()
		_enter("reads")


func _reads(t: int) -> void:
	var ps := floor_.unread()
	if ps.is_empty():
		if t - read_at > 150:                          # and a full stop
			_slaps(last_word, "stop")
		return
	var p := ps[0]
	if p.at.distance_to(last_word) > 32.0:             # it goes on somewhere else
		_enter("comes")
		return
	_looks_along(ps)
	_glides(p.at - FINGER[aim], FAST["reads"])
	if t - read_at < A_WORD or (global_position + FINGER[dir]).distance_to(p.at) > 14.0 and t - read_at < 420:
		return
	p.read_at = t
	read_at = t
	last_word = p.at
	read += 1
	if read % EACH:
		return
	_sheds()                                           # whoever reads, pays
	_loses(PAYS, p.at)
	if pages_left <= 0 and not ending:
		_paid()


func _sheds() -> void:
	## One of its pages less.
	if pages_left <= 0:
		return
	pages_left -= 1
	shed += 1
	var from := before.place(pages_left)
	Unwritten.Leaf.torn(self, shed, global_position + Vector2(from.x, 0), -from.y, global_position + Vector2.from_angle(shed * 2.4) * Vector2(randf_range(30, 92), randf_range(14, 44)))


func _paid() -> void:
	## That was the last one. It can't stand any more.
	Unwritten.say(get_parent(), global_position + Vector2(0, -100), "...PAID...", 800)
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
	var ms := Game.now() - state_at
	var long := float(OWN[state][0])
	if state == "grips" and is_instance_valid(page):
		ms = page.ms()
		long = page.grips()
	return shown[clampi(int(float(ms) / long * shown.size()), 0, shown.size() - 1)]


func _frame(loop: bool) -> void:
	var t := Game.now()
	if dead or not state in ["jabs", "slaps", "spreads", "crosses"]:
		super(loop)
		return
	match state:                                       # its hands come down when their rings say so
		"jabs":                                        # up, and down, and up
			var i := 0
			while i < 2 and t >= int(dots[i][1]) + 2 * STEP_MS:
				i += 1
			var q := t - int(dots[i][1])
			if q < -STEP_MS:
				_show("jab_windup", 0 if i == 0 and t - state_at < 170 else 1)
			else:
				_show("jab", clampi(floori(float(q) / STEP_MS) + 1, 0, 2))
		"slaps":
			var q := t - int(ring[2])
			if q < -STEP_MS:
				_show("slap_windup", clampi((t - int(ring[1])) / 177, 0, 2))
			else:
				_show("slap", clampi(floori(float(q) / STEP_MS) + 1, 0, 4))
		"spreads":
			_show("clap_windup", clampi(int(float(t - int(ring[1])) / float(int(ring[2]) - int(ring[1]) - STEP_MS) * 4.0), 0, 3))
		"crosses":                                     # up, and down with every stroke
			var f := -1
			for j in int(CROSSES[int(late)]):
				var ms := t - state_at - j * int(APART[int(late)]) - Unwritten.Cross.TAKES + STEP_MS
				if ms >= 0:
					f = mini(4, ms / STEP_MS)
			_show("bid_windup" if f < 0 else "bid", 3 if f < 0 else f)


func _striking() -> bool:
	return state in ["melts", "pool", "calls", "rises", "turns", "goes", "claps", "looks"] or ending


func _physics_process(dt: float) -> void:
	super(dt)
	if dead or ending:
		return
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and get_tree().get_nodes_in_group("unwritten"):
		_clears()
	elif hero and not hero.dead and not frozen():
		_shows_him(hero)


func _shows_him(hero: Hero) -> void:
	## Wherever it only stands it doesn't stand before him: it glides on, till he can be seen again.
	var at := hero.global_position
	var by := global_position - at
	if not here() or not state in IDLES or absf(by.x) > 30.0 or by.y < -8.0 or by.y > 70.0:
		return
	if at.y - 24.0 >= ROOM.position.y:
		_glides(Vector2(global_position.x, at.y - 24.0), FAST["home"])
	else:
		_glides(Vector2(at.x + (-50.0 if at.x > Stage.RIGHT - 70 or by.x < 0.0 and at.x > Stage.LEFT + 70 else 50.0), global_position.y), FAST["home"])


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
	for q in quills:
		q.unseen = true
		Unwritten.Plays.at(get_parent(), "drop", Unwritten.Drop.CELL, Unwritten.Drop.STANDS, q.position, 3, 7, 0)
	get_parent().add_child(Unwritten.Rain.new())
	for i in 16:                                       # and its pages go back to where they belong
		var l := Unwritten.Leaf.torn(self, i, global_position + Vector2(randf_range(-30, 30), 4), randf_range(40, 100), global_position)
		l.home(Vector2([-178, -107, -30, 37, 203, 267, 344, 418][i % 8] + randf_range(-5, 5), [24, 48, 70][i % 3]), i * 70)
	for l: Unwritten.Leaf in get_tree().get_nodes_in_group("leaves"):
		if l.does == Unwritten.Leaf.LYING:
			l.home(Vector2([-165, -114, -24, 46, 194, 258, 334, 405][l.i % 8], [30, 54, 74][l.i % 3]), 300 + l.i * 60)
	for m: Unwritten.Moth in get_tree().get_nodes_in_group("moths"):
		m.sits = true
