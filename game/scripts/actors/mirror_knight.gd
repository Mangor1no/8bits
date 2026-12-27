class_name MirrorKnight
extends Boss
## The Mirror Knight, Lio's own reflection in the statue's armour (docs/script/arc-2-which-one-is-you.md, chapter 5). All that he does, he
## does with mirrors (mirrors.gd). The numbers are the preview page's, too (page/js/boss-data.js, combat-mirrors.js):
## The Mirror Pool: as the fight begins still water runs out from his feet over the whole floor. Who stands on it is seen in it.
## Twin Slash: up close. His reflection stands on Lio's other side, and both cut at once; then again, from both sides of where he is now.
## Wrong Reflection: he turns to light and sinks into the floor. The reflection at Lio's feet is his now, and a ring goes with it; it stops,
## and he breaks up through it, blade first.
## Hall of Mirrors: mirrors rise, he is in all of them, and out of one after another comes a lunge along a red line. The golden one is he
## himself: break it, and he falls out of it, and lies open.
## Mirror Ray: mirrors rise, and light goes from his shield to one after another, and from the last through where Lio stood.
## Mirror Shield: a blow from the front flies back at Lio. His back is open; from half his HP on his reflection stands behind it.
## Which One Is You?: at half his HP the smile cracks, and the floor with it. Lio's own reflection climbs out and does all that he did, a
## moment later. Its blade cuts whoever is there: Lio, or the knight.
## All that is glass breaks at one blow, and that blow is his, too.

## The states of his moves: ms in the first and the second half of the fight, the action, and which of its drawings are shown over
## that time (none: it loops, or has a way of its own).
const OWN := {
	"flood": [1100, 1100, "blink_windup", [0, 1, 1, 1, 1, 0]],
	"draw": [650, 480, "slash_windup", [0, 1, 2, 3]],
	"cut": [332, 332, "slash", [0, 1, 2, 3]],
	"through": [249, 249, "slash", [4, 5, 5]],
	"salute": [500, 340, "blink_windup", [0, 1, 2, 3]],
	"sink": [249, 249, "blink_windup", [3]],
	"under": [1350, 1050, "run", []],
	"lock": [420, 340, "slash_windup", [0, 1, 2, 3]],
	"burst": [415, 415, "blink", [1, 1, 2, 2, 3]],
	"stuck": [580, 249, "blink", [4]],
	"rise": [83, 83, "blink", [5]],
	"call": [420, 340, "reflect_windup", [0, 1, 2, 3]],
	"toll": [498, 498, "reflect", [0, 1, 2, 3, 4, 5]],
	"enter": [249, 249, "blink_windup", [1, 2, 3]],
	"inside": [0, 0, "idle", []],
	"lunge": [440, 440, "lunge", [0, 1, 2, 3, 3]],
	"halt": [332, 249, "lunge", [4, 5, 5]],
	"thrown": [1660, 1494, "death", [1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2]],
	"lift": [249, 166, "guard", [0, 1]],
	"gather": [980, 760, "guard", []],
	"ray": [415, 415, "reflect", [3, 3, 4, 4, 5]],
	"guard": [2000, 1800, "guard", []],
	"point": [660, 660, "lunge_windup", [0, 1, 2, 3, 3, 3]],
}
const HITS := 249                                      # ms into a strike: its fourth drawing
const EVERY := {"under": [7000, 5500], "hall": [11000, 9000], "ray": [11000, 9000], "guard": [9000, 9000], "echo": [16000, 16000]}
const HARM := {"slash": 1.0, "under": 1.15, "hall": 1.0, "ray": 1.0, "guard": 0.7, "echo": 0.85}
const TREAD := 36.0                                    # px/s: his walk's planted feet are drawn to hold the ground at this,
const RUN := 78.0                                      # and his run's at this: as fast as Lio
const NEAR := Vector2(46, 30)                          # px: he cuts from no further off than this, across the screen and up or down it
const SWEEP := 54.0                                    # the cut: as far as the blade is drawn to reach,
const HALF := deg_to_rad(62)                           # and so far to either side
const STEP := 14.0                                     # he comes as much nearer with each,
const BESIDE := 32.0                                   # but no nearer than this: Lio is to be seen between the two
const SPOT := 22.0                                     # the ring through which he comes up
const DEEP := 76.0                                     # as deep as he sinks: all of him
const FRONT := deg_to_rad(80)                          # what the mirror covers, to either side
const ROOM := [26.0, 46.0, 26.0, 18.0]                 # px: his feet stay so far off the arena's left, top, right and lower edge
const PLACES := [Vector2(339, 104), Vector2(-120, 172), Vector2(360, 248), Vector2(-77, 264), Vector2(120, 74), Vector2(157, 270)]      # where
													   # mirrors rise; the first four, by turns right and left, are the light's
const AIMS := [600, 500]                               # in the hall: a line is on the ground for so long,
const AFTER := [430, 330]                              # and the next one comes so long after it
const GONE := 3                                        # the drawing of his end in which he goes to pieces,
const SPARKS := 6                                      # and from which the sparks go to Lio

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var plain := true                                      # his last move was only a cut
var from := Vector2.ZERO                               # a step, or a way under the floor: from here
var goal := Vector2.ZERO                               # to there
var more := 0                                          # of the same still to come
var told := 0                                          # since when the ground shows where it will hit,
var tells := 1                                         # and how long until it does
var away := false                                      # not in this world: under the floor, or in the mirrors
var pool := Mirrors.Pool.new()
var ray := Mirrors.Ray.new()
var twin: Mirrors.Double                               # his reflection, as it cuts with him, or guards his back
var twin_from := Vector2.ZERO
var twin_goal := Vector2.ZERO
var echo: Mirrors.Echo                                 # Lio's
var turns: Array = []                                  # the mirrors out of which a lunge is still to come, he himself last
var aims: Array = []                                   # and those from which one is about to: [the mirror, its lunge, since when]
var next_at := 0
var run: Mirrors.Lunge
var thrown_at := 0                                     # when his shield last threw a blow back
var sparks: Sparks
var spent := false                                     # they have set off


func _ready() -> void:
	super()
	speed = TREAD
	collision_mask = WALLS | PEN
	_pen.call_deferred()
	reach = NEAR
	rest_ms = 700
	for k in ["flare-hit", "smash-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	for k in ["pool", "cracks", "mirror", "shards", "blow"]:
		pages.append(Game.tex(Mirrors.SHEET % k))
	get_parent().add_child.call_deferred(pool)
	get_parent().add_child.call_deferred(ray)          # (drawn once behind the closed screen, as the marker is)
	again = {"under": 0, "ray": 0, "guard": 0, "hall": 0, "echo": 0}
	state = "flood"
	state_at = -1


func _begins() -> void:
	## The screen has opened: he salutes, and the water runs out from his feet.
	var t := Game.now()
	again = {"under": t + 3500, "ray": t + 8000, "guard": t + 12000, "hall": t + 14500, "echo": t}       # it begins with what is easy to read
	pool.shows(self, sprite)
	pool.shows(get_tree().get_first_node_in_group("hero"), get_tree().get_first_node_in_group("hero").sprite)
	pool.floods(global_position)
	_enter("flood")


func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	attack = move
	plain = false
	struck = false
	marker.visible = false
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func open(spot: Vector2) -> bool:
	## There is room for his feet there.
	return _room().grow(1).has_point(spot) and not _shut(spot)


func _gait(far: float) -> bool:
	var runs: bool = far > FAR[1 if anim == "run" else 0]
	speed = RUN if runs else TREAD
	play("run" if runs else "walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the smile cracks, and the floor
		roused = true
		rest_ms = 450
		Game.shake(4, 300)
		pool.cracks_up()
		_point()
		return
	var to := hero.global_position - global_position
	var near := (to / reach).length() <= 1.0
	var may := ["under", "hall", "ray", "guard", "echo"].filter(func(k): return _can(k))
	if to.length() > 100.0:
		may.erase("guard")
	if not roused or is_instance_valid(echo):
		may.erase("echo")
	if is_instance_valid(echo):
		may.erase("hall")
	if may and (plain or not near):                    # by turns: a cut, then something else
		match may.pick_random():
			"under":
				_salute()
			"hall":
				_calls("hall")
			"ray":
				_calls("ray")
			"guard":
				_raise(hero)
			"echo":
				_point()
	else:
		super(hero)


func _windup(hero: Hero) -> void:
	_draw_blade(hero)


func _enter(next: String, act := "") -> void:
	state = next
	state_at = Game.now()
	anim = ""
	play(act if act else OWN[next][2])


func _tell(ms: int) -> void:
	told = Game.now()
	tells = ms


func _long(name: String) -> int:
	return int(OWN[name][int(roused)])


# ---- he, or a picture of him

func stands_at() -> Vector2i:
	return Vector2i(int(info["anchor"][0]), int(info["anchor"][1]))


func drawn(to: Sprite2D, act: String, view: int, f: int) -> void:
	## This drawing of his, on another sprite.
	var a: Array = info["anims"][act]
	var tex: Texture2D = Game.tex(a[3]) if a.size() > 3 else base_sheet
	if to.texture != tex:
		to.texture = tex
		to.hframes = tex.get_width() / cell
		to.vframes = tex.get_height() / cell
	to.offset = -Vector2(stands_at())
	to.frame = (int(a[0]) + view) * to.hframes + mini(f, int(a[1]) - 1)


func pictured(to: Sprite2D, act: String, view: int, ms: int) -> void:
	var a: Array = info["anims"][act]
	drawn(to, act, view, ms / int(a[2]) % int(a[1]) if act == "idle" else ms / int(a[2]))


func _double(at: Vector2, facing: int, rises := true) -> Mirrors.Double:
	var d := Mirrors.Double.new()
	d.him = self
	d.position = at.round()
	d.facing = facing
	d.rises = rises
	d.born = Game.now()
	get_parent().add_child(d)
	pool.shows(d, d.sprite)
	return d


func _whole(d) -> bool:                                # (it may be gone: no type)
	return is_instance_valid(d) and not d.dead


func through_glass(dmg: int, at: Vector2) -> void:
	## A blow on his reflection is a blow on him.
	if dead:
		return
	hp = maxi(0, hp - dmg)
	FX.number(get_parent(), at + Vector2(0, -40), dmg, hp == 0)
	hp_changed.emit()
	flash_until = Game.now() + 66
	if hp == 0:
		if away:
			global_position = at if open(at) else global_position.clamp(_room().position, _room().end)
			_goes(false)
		sink(0.0)
		stop_until = Game.now() + 150
		fall()


func _goes(off: bool) -> void:
	## Out of this world, or back into it. While he is away no blow finds him.
	away = off
	sprite.visible = not off
	shadow.visible = not off
	collision_layer = 0 if off else FOES
	pool.under = null
	sink(0.0)
	if off:
		remove_from_group("foe")
	elif not dead:
		add_to_group("foe")


# ---- Twin Slash

func _draw_blade(hero: Hero) -> void:
	attack = "slash"
	plain = true
	more = 3 if roused else 2
	_let_go()
	_aim_cut(hero)
	_enter("draw")
	_tell(_long("draw") + HITS)


func _aim_cut(hero: Hero) -> void:
	## Towards him, and a step nearer, and his reflection beyond Lio; what both blades will sweep from there is on the ground.
	struck = false
	var to := hero.global_position - global_position
	aim = dir8(to / reach)
	from = global_position
	var on := to.limit_length(clampf(to.length() - BESIDE, 0.0, STEP))
	var wall := move_and_collide(on, true)
	goal = (from + (wall.get_travel() if wall else on)).clamp(_room().position, _room().end)
	marker.fan(goal, SWEEP, Vector2.from_angle(aim * PI / 4.0), HALF)
	twin_goal = Vector2.INF if is_instance_valid(echo) else _beyond(hero, goal)
	if twin_goal == Vector2.INF:                       # no room for it there, or Lio's is out: only one at a time leaves the glass
		_drop_twin()
		return
	var faces := dir8((hero.global_position - twin_goal) / reach)
	if not _whole(twin):
		if more < (3 if roused else 2):
			return                                     # it is broken: he goes on alone
		twin = _double(twin_goal, faces)
	twin.facing = faces
	twin_from = twin.global_position
	twin.marker.fan(twin_goal, SWEEP, Vector2.from_angle(faces * PI / 4.0), HALF)


func _beyond(hero: Hero, me: Vector2) -> Vector2:
	## Across from there, seen from Lio, or as near to that as there is room for him.
	var flat := Vector2(1, Marker.FLAT_RING)
	var off := (hero.global_position - me) / flat
	off = off.normalized() * clampf(off.length(), BESIDE, 48.0)
	for turn in [0, 1, -1, 2, -2, 3, -3, 4, -4]:
		var at := (hero.global_position + off.rotated(turn * PI / 9.0) * flat).round()
		if open(at):
			return at
	return Vector2.INF


func _drop_twin() -> void:
	if _whole(twin):
		twin.breaks()
	twin = null


# ---- Wrong Reflection

func _salute() -> void:
	_took("under")
	more = 2 if roused else 1
	_enter("salute")


# ---- the mirrors: Hall of Mirrors, Mirror Ray

func _calls(what: String) -> void:
	_took(what)
	more = 2 if roused else 1
	_enter("call")


func panes() -> Array:
	return get_tree().get_nodes_in_group("panes")


func _raise_mirrors(hero: Hero) -> void:
	var at: Array = PLACES.slice(0, 4 if roused else 3)
	if attack == "hall":                               # from all sides of him, and none too near
		at = []
		var left: Array = PLACES.filter(func(p): return p.distance_to(hero.global_position) > 62.0)
		while at.size() < (4 if roused else 3) and left:
			var best: Vector2 = left[0]
			var most := -INF
			for p: Vector2 in left:
				var a := (p - hero.global_position).angle()
				var apart: float = at.reduce(func(m, q): return minf(m, absf(angle_difference(a, (q - hero.global_position).angle()))), PI)
				if apart + randf() * 0.4 > most:
					most = apart
					best = p
			at.append(best)
			left.erase(best)
	for i in at.size():
		var p := Mirrors.Pane.new()
		p.him = self
		p.position = at[i]
		p.born = Game.now() + i * 83
		get_parent().add_child(p)
		pool.shows(p, p.glass)
		pool.shows(p, p.sprite)
		pool.rings_at(at[i], 26.0)


func pane_struck(p: Mirrors.Pane, dmg: int) -> void:
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	var way := hero.global_position.direction_to(p.global_position)
	var his := state == "inside" and p.golden
	if his:
		global_position = p.global_position + Vector2(0, 8)
	p.breaks(way)
	through_glass(dmg * (3 if his else 1), p.global_position)
	if his and not dead:                               # he falls out of it, and all the others go to pieces
		_let_go()
		_goes(false)
		aim = dir8(hero.global_position - global_position)
		dir = aim
		Game.shake(4, 260)
		_enter("thrown")


func _step_in() -> void:
	## He is in all of them. In which one he is himself, its gold says.
	FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -26))
	turns = panes()
	turns.shuffle()
	_goes(true)
	for p: Mirrors.Pane in turns:
		p.holds = true
	if turns:
		turns[-1].shines()
		global_position = turns[-1].global_position + Vector2(0, 6)
	aims = []
	next_at = Game.now() + 280
	_enter("inside")


func _hall(t: int, hero: Hero) -> void:
	while turns and (not is_instance_valid(turns[0]) or turns[0].broken):
		turns.pop_front()
	if turns and t >= next_at:
		var p: Mirrors.Pane = turns.pop_front()
		var m := Marker.new()
		m.z_index = -1
		get_parent().add_child(m)
		p.poses("lunge_windup")
		aims.append([p, Mirrors.Lunge.new(self, p.global_position + Vector2(0, 5), hero, m), t])
		next_at = t + int(AFTER[int(roused)])
	for a: Array in aims.duplicate():
		var line: Mirrors.Lunge = a[1]
		if not is_instance_valid(a[0]) or a[0].broken:
			line.marker.queue_free()
			aims.erase(a)
			continue
		var k := float(t - int(a[2])) / int(AIMS[int(roused)])
		line.marker.progress = minf(1.0, k)
		if k < 1.0:
			continue
		aims.erase(a)
		line.sets_off()
		var golden: bool = a[0].golden
		a[0].breaks(line.way)
		if golden:
			_goes(false)
			global_position = line.from
			aim = dir8(line.way)
			dir = aim
			run = line
			_enter("lunge")
			return
		var d := _double(line.from, dir8(line.way), false)
		d.marker.queue_free()
		d.marker = line.marker
		d.run = line
	if turns.is_empty() and aims.is_empty():           # (all of them broken before he was out)
		_goes(false)
		_rest(rest_ms)


func _path(hero: Hero) -> PackedVector2Array:
	## From his shield to the mirrors, from side to side, the far one first, and from the last through where Lio is, to the floor's edge.
	var by := panes().filter(func(p): return p.up())
	by.sort_custom(func(a, b): return a.global_position.y < b.global_position.y)
	if by and by[0].global_position.distance_to(global_position) < by[-1].global_position.distance_to(global_position):
		by.reverse()
	if more == 1 and roused:                           # the second time the other way about
		by.reverse()
	var way := PackedVector2Array([global_position + Vector2(0, 2)])
	for p in by:
		way.append(p.global_position + Vector2(0, 3))
	var last := way[-1]
	var on := last.direction_to(hero.global_position) if last != hero.global_position else Vector2.DOWN
	var edge := last
	var floor_ := Stage.WIDE.grow_individual(-8, -38, -8, -6)
	while floor_.has_point(edge + on * 4.0) and edge.distance_to(last) < 720.0:
		edge += on * 4.0
	way.append(edge)
	for i in way.size() - 1:                           # a column stops it
		var n := int(way[i].distance_to(way[i + 1]) / 3.0)
		for j in range(4, n):
			var at := way[i].lerp(way[i + 1], float(j) / n)
			if _column(at):
				way.resize(i + 2)
				way[i + 1] = at
				return way
	return way


func _column(at: Vector2) -> bool:
	return get_parent().get_parent().blocks.get_children().any(func(s): return s.shape.size.x <= 32 and s.shape.size.y <= 32 \
		and Rect2(s.global_position - s.shape.size / 2.0, s.shape.size).grow(3.0).has_point(at))


# ---- Mirror Shield, Which One Is You?

func _raise(hero: Hero) -> void:
	_took("guard")
	aim = dir8(hero.global_position - global_position)
	if roused:                                         # back to back
		var at := global_position - Vector2.from_angle(aim * PI / 4.0) * Vector2(24, 17)
		_let_go()
		if open(at):
			twin = _double(at, posmod(aim + 4, 8))
	_enter("guard")


func _throws_back(hero: Hero) -> void:
	if Game.now() - thrown_at < 220:
		return
	thrown_at = Game.now()
	var b := Mirrors.Blow.new()
	b.way = global_position.direction_to(hero.global_position)
	b.position = global_position + b.way * Vector2(17, 11)
	b.harm = _harm()
	get_parent().add_child(b)


func _point() -> void:
	_took("echo")
	_let_go()
	_enter("point")


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	if state_at < 0:
		_begins()
	var ms := t - state_at
	var k := minf(1.0, float(ms) / maxi(1, _long(state)))
	var over := k >= 1.0
	if marker.landed_at < 0:
		marker.progress = clampf(float(t - told) / tells, 0.0, 1.0)
		if _whole(twin):
			twin.marker.progress = marker.progress
	match state:
		"flood", "stuck", "rise", "halt", "thrown":
			if over and state == "stuck":
				_enter("rise")
			elif over and state == "rise" and roused:
				_draw_blade(hero)
			elif over:
				_rest(rest_ms if state != "thrown" else 0)
		"draw":
			if over:
				more -= 1
				_enter("cut")
		"cut":
			var s := minf(1.0, ms / 166.0)
			global_position = from.lerp(goal, s)
			if not struck and ms >= HITS:
				_land(hero, _harm())
				if _whole(twin):
					twin.marker.land()
					if twin.marker.holds(hero.global_position):
						hero.take_hit(_harm(), twin.global_position, HEAVY, 0)
			if over:
				if more:
					_aim_cut(hero)
					_tell(_long("through") + HITS)
				_enter("through", anim)
		"through":
			if _whole(twin) and more:                  # round to Lio's other side, wherever that is now
				twin.global_position = twin_from.lerp(twin_goal, 1.0 - pow(1.0 - minf(1.0, ms / 200.0), 2.0)).round()
			if over and more:
				more -= 1
				_enter("cut", "slash" if anim == "back" else "back")
			elif over:
				_rest(rest_ms)
		"salute":
			aim = dir8(hero.global_position - global_position)
			if over:
				_sinks()
		"sink":
			sink(maxf(1.0, DEEP * k * k))
			if over:
				_goes(true)
				pool.under = self                      # only that is left of him: his reflection
				from = global_position
				marker.mark(hero.global_position, SPOT)
				_tell(_long("under") + _long("lock") + 60)
				_enter("under")
		"under":
			var with := minf(1.0, ms / 380.0)          # over to Lio, under the floor; there he is where Lio's reflection was
			global_position = from.lerp(hero.global_position, with * with * (3.0 - 2.0 * with))
			marker.position = hero.global_position.round()
			dir = hero.dir if with >= 1.0 else dir8(hero.global_position - from)
			aim = dir
			play("run" if with < 1.0 or hero.velocity.length() > 5.0 else "idle")
			if over:
				goal = global_position
				if not open(goal):
					goal = goal.clamp(_room().position, _room().end)
				aim = dir8(hero.velocity) if hero.velocity.length() > 5.0 else 2
				dir = aim
				_enter("lock")
		"lock":
			if over:
				global_position = goal
				_goes(false)
				Mirrors.Splinters.burst(get_parent(), marker.position, 26, 15.0, 10.0)
				pool.rings_at(marker.position, 44.0)
				Game.shake(4, 260)
				struck = false
				_enter("burst")
		"burst":                                       # up through the floor, over his own height, and down on his point
			if not struck and ms >= 60:
				_land(hero, _harm())
			var u := clampf((ms - 83) / 332.0, 0.0, 1.0)
			sink(lerpf(DEEP * 0.8, -10.0, ms / 83.0) if ms < 83 else -10.0 * (1.0 - u) - 26.0 * sin(PI * u))
			if over:
				sink(0.0)
				_dust(10.0)
				Game.shake(2, 120)
				more -= 1
				if more > 0:
					_sinks()
				else:
					_enter("stuck")
		"call":
			if over:
				_enter("toll")
		"toll":
			if not struck and ms >= HITS:
				struck = true
				Game.shake(3, 200)
				pool.rings_at(global_position, 60.0)
				_raise_mirrors(hero)
			if over:
				_enter("enter" if attack == "hall" else "lift")
		"enter":
			if over:
				_step_in()
		"inside":
			_hall(t, hero)
		"lunge":
			global_position = run.place()
			if run.meets(hero, global_position):
				run.throws(hero, _harm())
			if over:
				_dust(8.0)
				run.marker.queue_free()
				run = null
				_enter("halt")
		"lift":
			if over:
				_gathers(hero)
		"gather":
			ray.shown = minf(1.0, k / 0.4)
			ray.fill = maxf(0.0, (k - 0.3) / 0.7)
			if k < 0.45 or ray.way.size() - 2 != panes().filter(func(p): return p.up()).size() and k < 0.8:            # it follows him, then it stands
				ray.way = _path(hero)
				aim = dir8(ray.way[1] - ray.way[0])
			if over:
				ray.fires()
				Game.shake(3, 220)
				for p in panes():
					FX.impact(get_parent(), "flare-hit", p.global_position + Vector2(0, -20))
				_enter("ray")
		"ray":
			if ray.visible and not ray.struck and ray.meets(hero.global_position):
				ray.struck = true
				hero.take_hit(_harm(), hero.global_position - ray.way[-2].direction_to(ray.way[-1]).orthogonal() * 10.0, HEAVY, 0)
			if over:
				more -= 1
				if more > 0 and panes():
					_gathers(hero)
				else:
					_rest(rest_ms)
		"guard":
			if over:
				_rest(150)
		"point":
			aim = dir8(hero.global_position - global_position)
			if over:
				echo = Mirrors.Echo.new()
				echo.him = self
				echo.hero = hero
				echo.harm = _harm()
				echo.position = hero.global_position
				get_parent().add_child(echo)
				pool.shows(echo, echo.sprite)
				pool.rings_at(hero.global_position, 30.0)
				_rest(250)
	if _whole(twin):
		twin.shows(anim, _drawing(false))
	pool.hides = hero if is_instance_valid(echo) or state == "under" and Game.now() - state_at >= 380 else null


func _sinks() -> void:
	## Into the floor: his light goes down, and rings run out from it.
	FX.impact(get_parent(), "flare-hit", global_position + Vector2(0, -20))
	pool.rings_at(global_position, 34.0)
	shadow.visible = false
	marker.visible = false
	_enter("sink")


func _gathers(hero: Hero) -> void:
	ray.goes(_path(hero))
	_enter("gather")


func harm_of(move: String) -> int:
	return roundi(damage * float(HARM[move]))


func _harm() -> int:
	return harm_of(attack)


func _dust(ahead: float) -> void:
	FX.impact(get_parent(), "step-dust", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * ahead, 0)


func _striking() -> bool:
	return state in ["flood", "cut", "through", "burst", "lunge", "halt", "toll", "ray"]


func _rest(ms: int) -> void:
	_let_go()
	if away:
		global_position = global_position.clamp(_room().position, _room().end)
		_goes(false)
	super(ms)


func _let_go() -> void:
	## All that stands there for this move goes to pieces.
	_drop_twin()
	for p in panes():
		p.breaks()
	for a: Array in aims:
		a[1].marker.queue_free()
	aims = []
	turns = []
	ray.visible = false


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var ms := Game.now() - state_at
	if state == "guard" or state == "gather":          # he raises it, then holds it, breathing
		var i := maxi(0, ms) / 167 + (2 if state == "gather" else 0)
		return i if i < 2 else 2 + (i - 2) % 4
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(ms) / _long(state) * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if away:
		return
	if state == "guard" and absf(angle_difference(dir * PI / 4.0, (at - global_position).angle())) < FRONT and not dead:
		dmg = maxi(1, dmg / 10)
		FX.impact(get_parent(), "smash-hit", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(18, 7) + Vector2(0, -26))
		_throws_back(get_tree().get_first_node_in_group("hero"))
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		var held := maxi(0, stop_until - t)            # a blow stops him, too: then he goes on
		state_at += held
		told += held


func on_death() -> void:
	super()
	sink(0.0)
	_let_go()
	pool.hides = null
	for g in get_tree().get_nodes_in_group("glass"):
		g.breaks()


func _end(hero: Hero) -> void:
	## He was only ever a reflection: he goes to pieces, nobody is left standing there, and the sparks go to Lio. The pool is still: in
	## it he sees only himself.
	if anim == "dissolve":
		var i := anim_time() / int(info["anims"]["dissolve"][2])
		shadow.visible = i < GONE
		sprite.visible = i < int(info["anims"]["dissolve"][1])
		if i >= SPARKS and not spent and hero:
			spent = true
			sparks = Sparks.new()
			sparks.to = hero
			sparks.position = global_position
			pool.heals()
			get_parent().add_child(sparks)
		if is_instance_valid(sparks) and not sparks.over():
			_frame(false)
			return
	super(hero)


class Sparks extends Node2D:
	## What is left of him: gold sparks. They go to Lio, sink into his hands, and fade.
	const N := 18
	const FLIES := 640.0
	const LAG := 26
	const TONES := [Color8(0xFF, 0xF6, 0xDC), Color8(0xFF, 0xD4, 0x5A), Color8(0xCC, 0x90, 0x4A)]

	var to: Actor
	var born := Game.now()
	var at: Array[Vector2] = []

	func _ready() -> void:
		z_index = 40
		for i in N:
			at.append(Vector2(randf_range(-30, 30), randf_range(-52, 2)))

	func over() -> bool:
		return Game.now() - born > FLIES + N * LAG + 250

	func _process(_dt: float) -> void:
		if over():
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var hands := to.global_position + Vector2(0, -11) - global_position
		var sunk := 0
		for i in N:
			var k := (Game.now() - born - i * LAG) / FLIES
			if k >= 1.0:
				sunk += 1
				continue
			for tail in [2, 1, 0]:                     # each with the end of its path behind it
				var u := clampf(k - tail * 0.045, 0.0, 1.0)
				u = u * u * (3.0 - 2.0 * u)
				var p := at[i].lerp(hands, u) + Vector2(sin(i * 2.4) * 16.0, -14.0 - i % 5 * 4.0) * sin(PI * u)
				draw_rect(Rect2(p.round(), Vector2.ONE * (1 if tail else 2)), TONES[tail])
		var r := 0 if sunk == 0 or over() else 1 + (Game.now() / 83) % 3                                       # his hands shine as they sink in
		for i in range(-r, r + 1):
			for q in [Vector2(i, 0), Vector2(0, i)]:
				draw_rect(Rect2((hands + q).round(), Vector2.ONE), TONES[0] if absi(i) < 2 else TONES[1])
