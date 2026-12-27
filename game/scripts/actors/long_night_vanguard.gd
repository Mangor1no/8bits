class_name LongNight
extends Boss
## The Long Night's Vanguard (docs/script/arc-6-no-one-offered.md, chapter 17). "Shadows flood Concord's streets." Six peoples have just refused, one after another, and Aldric goes alone.
## What he meets there is the very thing that he hasn't got: a crowd that stands shoulder to shoulder, each one's shield over the next; and over it one whom they carry. What the fight is
## made of is in ranks.gd. The numbers are the preview page's, too (page/js/boss-data.js, combat-vanguard.js):
## The one rule: nothing gets through where somebody stands beside you. Only the last in a row has nobody (he is gold). Trip that one, and they go down like dominoes, to the captain, too.
## Shoulder to Shoulder: two lines, from him to the wall, later three, go round him like the hands of a clock; and about turn.
## Close Ranks: a ring round Lio; as long as it isn't shut, the ones beside the gap have nobody. They thrust, inwards, and then outwards.
## Follow the Banner: he runs, and they run after him, two abreast, later three, each in the steps of the one before; into their own files, too, if that is where Lio leads them.
## The Gauntlet: two rows, and their spears cross behind Lio, and before him two gates of them. He who gets to the end of it stands before one whom nobody covers.
## Make Room!: for who stands too near. And more room; and more.
## How Many Waves? (from half his strength on): he goes down into the black water. Row after row comes down the street, with a gap in each, and he out of the last of them.

## The states of its moves: ms, the action, and which of its drawings are shown over that time (none: it loops).
const OWN := {
	"waits": [700, "rise", [0]],                       # an empty street, and black water in its drain
	"rises": [1000, "rise", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]],
	"walks": [5200, "walk", []],
	"points": [505, "point_windup", [0, 1, 2]],
	"halts": [332, "point", [0, 1, 2, 3]],
	"wheels": [12000, "points", []],                   # (till the line has been round)
	"gathers": [842, "charge_windup", [0, 1, 1, 2, 2]],
	"runs": [5000, "charge", []],
	"stops": [1300, "idle", []],                       # (till it has got to him)
	"lifts": [249, "raise_windup", [0, 1, 2]],
	"closes": [7600, "raise", []],
	"invites": [9000, "points", []],
	"swings": [640, "sweep_windup", [0, 1, 2]],
	"sweeps": [415, "sweep", [0, 1, 2, 3, 4]],
	"more": [180, "sweep_windup", [1, 2]],
	"sinks": [830, "rise", [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]],
	"waves": [40000, "rise", [0]],
	"comes": [830, "rise", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]],
	"leads": [20000, "walk", []],
	"topples": [664, "topple", [0, 1, 2, 3, 4, 5, 6, 7]],
	"dazed": [2000, "dazed", []],
	"again": [415, "again", [0, 1, 2, 3, 4]],
}
const STEP_MS := 83                                    # a drawing
const HARM := {"wheel": 0.9, "ring": 1.1, "run": 1.05, "train": 0.53, "lane": 0.8, "sweep": 0.93, "wave": 0.7}
const TURNS := [["wheel", "ring", "train", "lane"], ["waves", "wheel", "train", "ring", "lane"]]                       # in turn; in the second half
const SOFT := {"topples": 1.5, "dazed": 1.5, "again": 1.5}                                                             # so much a blow does then
const HURT := {"one": 0.004, "falls": 0.03}            # of his HP: each of them who goes down, and he himself
const GROUND := Ranks.GROUND
const HP := 1900
const HUB := Vector2(120, 132)                         # the drain in the middle of the street
const BOARD := Vector2(26, 14)                         # his shield: so far from its middle a sword meets it
const WALKS := 140.0                                   # px a second, over the ground,
const RUNS := 133.0                                    # and as he runs;
const TURNS_BY := 3.6                                  # so far he can turn then, a second,
const PASSES := 1260                                   # and so long he runs on, when he has run somebody down: ms
const ROOMS := [96.0, 132.0, 168.0]                    # px over the ground: so far his banner goes round, then the black water that it sends out, and later that once more
const UP := 64.0                                       # and so far as he comes up out of it
const BROAD := 32.0                                    # so far to either side of his way it is red
const CLOSE := 110.0                                   # who stands nearer than this
const PATIENT := 3900                                  # is swept off, but not more often than this
const ENDS := [122.0, 262.0]                           # px: the two ends of the Gauntlet
const OPEN := 100.0                                    # px over the ground: from here Lio can get at him there
const LINES := [2, 3]                                  # so many go round him

var turn_i := 0
var late := false                                      # it is his second half
var count := 0                                         # so many have come up
var ranks: Array[Ranks.Rank] = []
var goal := Vector2.ZERO                               # where he goes, and what he does there
var then_ := ""
var heading := 0.0                                     # over the ground, as he runs
var swept_at := 0
var rang_at := 0
var tripped_at := -1
var about_at := -10000                                 # he has pointed the other way
var rooms := 0                                         # so often he has made room
var past := 0                                          # until then he runs on, to the middle of the street
var fell := {}                                         # how often he has come down, and by what
var times := 0                                         # so often the waves have come
var beat := 0                                          # (his steps, as he runs)
var met := Vector2.ZERO                                # where the last blow met him
var street := Ranks.Street.new()
var windows := Ranks.Windows.new()


func _ready() -> void:
	super()
	speed = 0.0
	high = 26.0
	lingers = 5.2                                      # (the morning comes down the street)
	rest_ms = 220
	for p in Ranks.PICTURES:
		pages.append(Game.tex(Ranks.SHEET % p))
	max_hp = HP
	hp = max_hp
	position = HUB
	marker.tone = Color8(0xE4, 0x30, 0x4C)
	shadow.visible = false                             # (he stands in black water)
	for n in [street, windows]:
		get_parent().add_child.call_deferred(n)
	for n in get_parent().get_children():              # a street has no columns
		if n is Sprite2D and n.texture in [Game.tex("arena/column-a.png"), Game.tex("arena/column-b.png")]:
			n.queue_free()
	for s: CollisionShape2D in get_parent().get_parent().blocks.get_children():
		if s.shape.size.x <= 32 and s.shape.size.y <= 32:
			s.queue_free()
	state = "waits"
	state_at = -1
	remove_from_group("foe")
	play("rise")


# ---- blows

func nearest(at: Vector2) -> Vector2:
	## A sword meets him anywhere round the shield that he stands on.
	var to := (at - global_position) / BOARD
	return at if to.length() <= 1.0 else global_position + to.normalized() * BOARD


func told_at() -> Vector2:
	return met


func here() -> bool:
	return not state in ["waits", "rises", "sinks", "waves", "comes"]


func harms(hero: Hero, move: String, at: Vector2) -> bool:
	if dead or hero.dead or Game.now() < hero.safe_until:
		return false
	var blow := HEAVY.duplicate()
	blow["knockback_px"] = {"train": 12, "lane": 10}.get(move, 20)
	if move in ["run", "ring", "sweep"]:
		blow["toss_px"] = {"ring": 20.0}.get(move, 44.0)
	if at.distance_to(hero.global_position) < 2.0:
		at -= Vector2(0, 4)
	hero.take_hit(roundi(damage * float(HARM[move])), at, blow, 0)
	return true


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or not here():
		return
	met = global_position + Vector2(0, -14)
	var t := maxi(stop_until, Game.now())
	super(roundi(dmg * float(SOFT.get(state, 1.0))), at, tier, stun_ms)
	if dead:
		return
	if state == "invites" and _open():                 # nobody covers him there
		_topples()
	elif OWN.has(state) and state_at >= 0:             # a blow stops him, too: then he goes on
		state_at += maxi(0, stop_until - t)


func _open() -> bool:
	var hero := Lesson.hero_of(self)
	var lane := get_tree().get_first_node_in_group("drill") as Ranks.Lane
	return hero != null and lane != null and lane.ready_() and Ranks.far(hero.global_position, global_position) < OPEN


func rings(at: Vector2, _from: Vector2) -> void:
	## Somebody else's shield is over that one. (One blow meets several of them; if one has nobody, that is what counts.)
	var t := Game.now()
	if t - rang_at < 90:
		return
	var before := rang_at
	rang_at = t
	await get_tree().physics_frame
	if dead or tripped_at >= t:
		return
	Ranks.spark(get_parent(), at)
	if t - before > 900:
		Ranks.say(get_parent(), at + Vector2(0, -22), "CLANG", Ranks.RINGS)


func loses_one(m: Ranks.Soldier, n: int) -> void:
	## One of them has gone down.
	Ranks.shards(get_parent(), m.position, 2, Ranks.IRON, 10.0, 6.0)
	if n % 3 == 1:
		Game.shake(1.5, 90)
	_loses("one", m.position + Vector2(0, 6), m.rank.worth)


func _loses(how: String, where: Vector2, worth := 1.0) -> void:
	if dead:
		return
	var much := maxi(1, roundi(max_hp * float(HURT[how]) * worth))
	if not here():                                     # (nobody dies down there)
		much = mini(much, hp - 1)
		if much < 1:
			return
	met = where
	var lit := [flash_until, stop_until]
	super.take_hit(much, global_position + Vector2(0, 6), {"flash_frames": 3, "hitstop_ms": 0, "shake_px": 0})
	if how == "one" and not dead:
		flash_until = lit[0]
		stop_until = lit[1]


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
	super(ms)


func _drills() -> bool:
	return not get_tree().get_nodes_in_group("drill").is_empty()


func _goes(to: Vector2, then: String) -> void:
	goal = to
	then_ = then
	if Ranks.far(to, global_position) > 6.0:
		_enter("walks")
	else:
		_there(Lesson.hero_of(self))


func _next(hero: Hero) -> void:
	if not late and hp * 2 <= max_hp:
		late = true
		turn_i = 0
		rest_ms = 150
	if Ranks.far(hero.global_position, global_position) < CLOSE and Game.now() - swept_at > PATIENT:
		attack = "sweep"
	else:
		var turns: Array = TURNS[int(late)]
		attack = turns[turn_i % turns.size()]
		turn_i += 1
	_looks(hero)
	match attack:
		"sweep":
			_swings()
		"wheel":
			_goes(HUB, "points")
		"ring":
			_enter("lifts")
		"train":
			_enter("gathers")
		"lane":
			_goes(Vector2(clampf(hero.global_position.x, Stage.LEFT + 60.0, Stage.RIGHT - 60.0), ENDS[0] if hero.global_position.y > (ENDS[0] + ENDS[1]) / 2.0 else ENDS[1]), "invites")
		"waves":
			_enter("sinks")


func _swings() -> void:
	swept_at = Game.now()
	rooms = 0
	marker.mark(global_position, ROOMS[0])
	marker.lean = GROUND.y
	_enter("swings")


func _looks(hero: Hero) -> void:
	_face((hero.global_position - global_position) / GROUND)


func _own(t: int, hero: Hero) -> void:
	if state_at < 0:                                   # the screen has opened
		_enter("waits")
	var ms := t - state_at
	var long := float(OWN[state][0])
	var k := clampf(ms / long, 0.0, 1.0)
	var over := ms >= long
	velocity = Vector2.ZERO
	match state:
		"waits":
			if over:
				_enter("rises")
		"rises", "comes":
			if not struck and k > 0.35:
				struck = true
				Game.shake(3, 400)
				Ranks.splash(get_parent(), global_position + Vector2(0, 6), true)
			if state == "comes" and marker.landed_at < 0:
				marker.progress = k / 0.8
				if k >= 0.8:                           # and it runs out from him
					marker.land()
					Ranks.surge(get_parent(), global_position, 0)
					Game.shake(5, 260)
					if marker.holds(hero.global_position):
						harms(hero, "run", global_position)
			if over:
				if state == "rises":
					_rest(260)
				else:
					_enter("leads")
		"walks":
			if attack == "lane":
				goal.x = clampf(hero.global_position.x, Stage.LEFT + 60.0, Stage.RIGHT - 60.0)
			var to := (goal - global_position) / GROUND
			var step := minf(WALKS, to.length() * 60.0)
			velocity = Ranks.toward(to.angle()) * step
			_face(to)
			if to.length() < 3.0 or over:
				_there(hero)
		"points":
			if not struck:
				struck = true
				_lines_up(hero)
			if over:
				dir = aim
				_enter("halts")
		"halts":
			if over:
				_enter("wheels")
				for d in get_tree().get_nodes_in_group("drill"):
					d.goes()
		"wheels":
			var w := get_tree().get_first_node_in_group("drill") as Ranks.Wheel
			var says := "point" if t - about_at < STEP_MS * 4 else "points"
			if anim != says:                           # the other way!
				play(says)
			if w:
				_face(Vector2.from_angle(w.angle))
			elif ranks.is_empty() or over:
				_rest(rest_ms)
		"gathers":
			_looks(hero)
			if not struck:
				struck = true
				Ranks.Train.forms(self, (global_position - hero.global_position) / GROUND, Ranks.Train.FILES[int(late)])
			marker.mark(global_position, BROAD, hero.global_position - global_position)
			marker.lean = GROUND.y
			marker.aims = k < 0.7
			marker.progress = k
			if over:
				marker.land()
				heading = ((hero.global_position - global_position) / GROUND).angle()
				_enter("runs")
				for d in get_tree().get_nodes_in_group("drill"):
					d.runs = true
				Ranks.say(get_parent(), global_position + Vector2(0, -70), "WE.")
		"runs":
			_runs(hero, ms)
			if over:
				_halts()
		"stops":
			if ranks.is_empty() or over:
				_rest(rest_ms)
		"lifts":
			_looks(hero)
			if over:
				_enter("closes")
				Ranks.Ring.closes(self, hero.global_position, Ranks.Ring.BEATS[int(late)])
		"closes":
			_looks(hero)
			if not _drills() and (ranks.is_empty() or over):
				_rest(rest_ms)
		"invites":
			_looks(hero)
			if not struck:
				struck = true
				Ranks.Lane.opens(self, hero, int(late))
			elif not _drills() and (ranks.is_empty() or over):
				if Ranks.far(hero.global_position, global_position) < CLOSE:
					_swings()                          # (too late)
				else:
					_rest(rest_ms)
		"swings":
			if k < 0.6:
				_looks(hero)
			marker.progress = k
			if over:
				dir = aim
				_enter("sweeps")
		"sweeps", "more":
			var each := int(OWN["sweeps"][0]) + int(OWN["more"][0])
			if state == "sweeps" and not struck and ms >= STEP_MS:
				struck = true
				_sweeps(hero)
			elif rooms and marker.landed_at < 0:
				marker.progress = clampf((t - swept_at) / float(each), 0.0, 1.0)
			if over and state == "more":
				_looks(hero)
				dir = aim
				_enter("sweeps")
			elif over and marker.landed_at < 0:
				_enter("more")
			elif over:
				_rest(rest_ms)
		"sinks":
			if not struck:
				struck = true
				Ranks.splash(get_parent(), global_position + Vector2(0, 6), true)
			if over:
				sprite.visible = false
				_enter("waves")
				times += 1
				Ranks.Waves.comes(self, 3 + times, hero.global_position.x)
		"waves":
			if not _drills() and ranks.is_empty():     # all of them are down: he has to come alone
				comes_up(HUB)
		"leads":
			if Ranks.far(hero.global_position, global_position) < 32.0:
				harms(hero, "run", global_position)
			if not _drills():
				_rest(rest_ms)
		"topples":
			if not struck and ms >= STEP_MS * 4:
				struck = true
				Game.shake(5, 320)
				Ranks.splash(get_parent(), global_position + Vector2(0, 5), true)
				Ranks.surge(get_parent(), global_position, 0)
				Ranks.shards(get_parent(), global_position, 14, Ranks.BRONZE + Ranks.IRON, 14.0, 16.0)
			if over:
				_enter("dazed")
		"dazed":
			if not struck and ms >= 420:
				struck = true
				Ranks.say(get_parent(), global_position + Vector2(0, -44), "..I?", Ranks.HIS)
			if over:
				_enter("again")
		"again":
			if not struck:
				struck = true
				Ranks.splash(get_parent(), global_position + Vector2(0, 6), true)
			if over:
				_rest(140)


func _sweeps(hero: Hero) -> void:
	## Make Room! And, before one has got one's breath back, more.
	marker.land()
	swept_at = Game.now()
	Ranks.once(get_parent(), "swirl", Vector2i(200, 128), Vector2i(100, 74), global_position + Vector2(0, 1), dir, 1, 72)
	Game.shake(4 + rooms, 200)
	if rooms:
		Ranks.surge(get_parent(), global_position, 1 + rooms)
	if marker.holds(hero.global_position):
		harms(hero, "sweep", global_position)
	rooms += 1
	if rooms < (3 if late else 2):
		marker.mark(global_position, ROOMS[rooms])
		marker.lean = GROUND.y


func _there(hero: Hero) -> void:
	if then_ == "invites" and absf(hero.global_position.y - global_position.y) < 84.0:
		_swings()                                      # Lio has come along with him
	else:
		_enter(then_)


func _physics_process(dt: float) -> void:
	super(dt)
	if dead:
		return
	if here() != is_in_group("foe"):
		if here():
			add_to_group("foe")
		else:
			remove_from_group("foe")
	windows.shuts(clampi(ceili((float(hp) / max_hp - 0.5) * 12.0), 0, 6))
	var hero := Lesson.hero_of(self)
	if hero and hero.dead and not ranks.is_empty() and state == "rest":
		_disbands()


func _striking() -> bool:
	return OWN.has(state) and not state in ["waits", "walks", "points", "gathers", "swings", "more", "lifts", "dazed"]


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][2]
	if anim == "point" and state == "wheels":
		return clampi((Game.now() - about_at) / STEP_MS, 0, 3)
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(Game.now() - state_at) / float(OWN[state][0]) * shown.size()), 0, shown.size() - 1)]


func _room() -> Rect2:
	return Rect2(Stage.LEFT + 32, 74, Stage.BROAD - 64, 212)


# ---- Shoulder to Shoulder

func _lines_up(hero: Hero) -> void:
	## Far enough from Lio that he sees what it is.
	var way := [-1.0, 1.0][randi() % 2] as float
	var to := ((hero.global_position - global_position) / GROUND).angle()
	var n: int = LINES[int(late)]
	var from := snappedf(to - way * TAU * 0.7 / n, Ranks.Wheel.STEP_)
	var about := [randi_range(8, 10), randi_range(3, 5)]             # so many steps are left when they turn about
	_face(Vector2.from_angle(from))
	for i in n:
		Ranks.Wheel.turns(self, from + TAU / n * i, way, 223 if late else 261, about)


# ---- Follow the Banner

func _runs(hero: Hero, ms: int) -> void:
	var after := hero.global_position if Game.now() >= past else HUB + Vector2(0, 40)
	heading = rotate_toward(heading, ((after - global_position) / GROUND).angle(), TURNS_BY * get_physics_process_delta_time())
	velocity = Ranks.toward(heading) * RUNS * minf(1.0, 0.3 + ms / 300.0)
	var room := _room()
	var to := (global_position + velocity / 60.0).clamp(room.position, room.end)
	velocity = (to - global_position) * 60.0
	_face(Vector2.from_angle(heading))
	for ahead in [0.0, 24.0]:
		if Ranks.far(hero.global_position, global_position + Ranks.toward(heading) * ahead) < 30.0 and harms(hero, "run", global_position):
			past = Game.now() + PASSES
	if ms / 126 != beat:                               # (through the black water)
		beat = ms / 126
		Ranks.splash(get_parent(), global_position + Vector2.from_angle(heading + PI / 2.0) * GROUND * (24.0 if beat % 2 else -24.0))


func _halts() -> void:
	for d in get_tree().get_nodes_in_group("drill"):
		d.ends()
	for r in ranks.duplicate():
		if r.falling == 0:
			r.goes()
	_enter("stops")


func runs_into(_m: Ranks.Soldier) -> void:
	## His own file.
	if state != "runs":
		return
	Ranks.say(get_parent(), global_position + Vector2(0, -78), "CLANG", Ranks.RINGS)
	_topples()


# ---- down

func tripped(_r: Ranks.Rank) -> void:
	## Somebody has nobody any more. (If they were running after him, he looks round.)
	tripped_at = Game.now()
	if state == "runs":
		for d in get_tree().get_nodes_in_group("drill"):
			d.ends()
		_enter("stops")


func falls_with(r: Ranks.Rank) -> void:
	## The first of them has fallen against those who carry him.
	if dead:
		return
	if state == "waves":                               # (they don't carry him yet)
		for q in ranks.duplicate():
			if q != r and q.held:
				q.held = false
				q.gives_way()
			elif q != r and q.to_him:
				q.gives_way()
	elif here() and not state in ["topples", "dazed", "again"]:
		_topples()


func _topples() -> void:
	marker.visible = false
	for d in get_tree().get_nodes_in_group("drill"):
		d.ends()
	for r in ranks.duplicate():
		r.gives_way()
	fell[attack] = int(fell.get(attack, 0)) + 1
	_enter("topples")
	_loses("falls", global_position + Vector2(0, -20))


func comes_up(at: Vector2) -> void:
	position = at
	marker.mark(at, UP)
	marker.lean = GROUND.y
	aim = 2
	dir = 2
	sprite.visible = true
	_enter("comes")


func _disbands() -> void:
	for d in get_tree().get_nodes_in_group("drill"):
		d.ends()
	for r in ranks.duplicate():
		r.goes()


# ---- the end

func on_death() -> void:
	for d in get_tree().get_nodes_in_group("drill"):
		d.ends()
	for r in ranks.duplicate():                        # he goes, and they go down, one after another
		r.gives_way()
	windows.shuts(0)
	super()


func _free_it(hero: Hero) -> void:
	## The night is over. He has won; the windows stay shut.
	super(hero)
	shadow.texture = blob(19, 5)
	shadow.visible = true
	street.dawns = Game.now() + 900
