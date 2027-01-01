class_name Bramblebeast
extends Boss
## The Bramblebeast, a huge boar in black brambles (docs/characters/villains-and-bosses.md): whatever stands before him he runs
## down. The numbers are the preview page's (page/js/boss-data.js):
## Gore Toss: his tusks tear up all the ground before him and throw Lio into the air, who comes down hard a long way off.
## Stampede: he paws the ground and charges to the first wall, wheels round and charges again; into a column he crashes, and is dazed.
## Quill Burst: he draws himself in, then his thorns fly out all round him, and once more between the first, and brambles come up
## where those have gone.
## Bramble Wallow: he rolls over whoever stays at his side: thorns round him, then a wider band of them, safe inside.
## Squeal: he calls the thorn boars, and the whole herd runs across the field from both sides.

## The states of his own moves: ms in the first and the second half of the fight, their drawings, and which of them are shown over
## that time (none: they loop).
const OWN := {
	"paw": [900, 700, "stampede_windup", [0, 1, 2, 3]],
	"charge": [550, 550, "stampede", []],              # (as long as his way is)
	"tears": [400, 270, "gore_windup", [1, 2, 3]],
	"tosses": [498, 498, "gore", [0, 1, 2, 3, 4, 5]],
	"again": [340, 250, "quills_windup", [1, 2, 3]],
	"flings": [500, 500, "quills", [0, 1, 2, 3, 4, 5]],
	"halt": [170, 170, "stampede_windup", [3]],
	"wheel": [420, 420, "stampede_windup", [1, 2, 3]],
	"daze": [1700, 1700, "daze", []],
	"hunch": [800, 650, "quills_windup", [0, 1, 2, 3]],
	"spread": [420, 420, "wallow", [7]],
	"squeal": [900, 900, "quills", [0, 0, 1, 2, 3, 2, 3, 4, 5]],
}
const EVERY := {"stampede": [4600, 3600], "quills": [4600, 3600], "wallow": [5000, 5000], "squeal": [13000, 10000]}
const HARM := {"gore": 1.2, "stampede": 1.3, "quills": 0.7, "wallow": 0.9, "herd": 0.6}
const PRICK := 0.25                                    # and the brambles on the ground
const TREAD := 36.0                                    # px/s: his walk's planted feet are drawn to hold the ground at this
const TUSKS := Vector2(48, 19)                         # px: so far ahead of his middle, across the screen and up or down it
const TEARS := 88.0                                    # px over the ground: how far off he tears it up,
const WIDELY := 64.0                                   # and degrees to either side
const TOSSES := [1, 2]
const TOSSED := 90.0                                   # px: how far off Lio comes down
const RUNS := [3, 4]                                   # the charges in a stampede,
const RUN := 660.0                                     # each so far at most: from one side to the other,
const RUSH := 400.0                                    # px/s
const WIDE := 25.0                                     # and half as wide as the way he clears
const HALTS := 0.1                                     # the last of it, braking
const CHARGES := 56.0                                  # px: he charges who is further off than this,
const ROLLS := 54.0                                    # rolls over who is nearer than this,
const FLINGS := 176.0                                  # and flings his thorns at who is nearer than this
const RAYS := [8, 9]                                   # ways that he flings his thorns,
const SHEAF := 16.0                                    # px over the ground, to either side: three of them abreast each way
const QUILLS := 176.0                                  # px: how far they fly
const RINGS := [66.0, 112.0]                           # the wallow's ring, and the band's outer edge
const BOARS := [4, 7]                                  # his herd: so many come,
const HERD := [5, 9]                                   # until there are so many
const ROOM := [46.0, 62.0, 46.0, 12.0]                 # px: his feet stay so far off the arena's left, top, right and lower edge,
                                                       # or his long body hangs out over the dark beyond

var roused := false                                    # the second half of the fight
var again := {}                                        # when each move can come again
var takes := 1                                         # ms: this state
var from := Vector2.ZERO                               # a charge: from here
var goal := Vector2.ZERO                               # to there
var ahead := 0.0                                       # how far ahead of him his tusks are on this way
var crashes := false                                   # where a column stands in it
var runs := 0                                          # the charges still to come
var kicked_at := 0
var rays: Array[Marker] = []                           # the lines his quills will take
var leads := 0.0                                       # and which way the first of them goes
var left := 0                                          # the tosses, or the volleys, still to come


func _ready() -> void:
	super()
	speed = TREAD
	collision_mask = WALLS | PEN                       # his boars make way for him
	_pen.call_deferred()
	_knows("thorn-boar")
	reach = Vector2(70, 40)
	pages += [Game.tex(Quill.SHEET), Game.tex(Thorns.SHEET)]
	for k in ["crash", "smash-hit", "shadow-hit", "step-dust"]:
		pages.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["impacts"][k]["sheet"]))
	for i in RAYS[1]:
		var m := Marker.new()
		m.z_index = -1
		m.visible = false
		rays.append(m)
		get_parent().add_child.call_deferred(m)
	again = {"stampede": Game.now() + 2500, "quills": Game.now() + 5000, "wallow": 0, "squeal": Game.now() + 3500}       # it begins with what is easy to read


func _can(move: String) -> bool:
	return Game.now() >= int(again[move])


func _took(move: String) -> void:
	again[move] = Game.now() + int(EVERY[move][int(roused)])


func _room() -> Rect2:
	return get_parent().get_parent().camera.bounds.grow_individual(-ROOM[0], -ROOM[1], -ROOM[2], -ROOM[3])


func _gait(_far: float) -> bool:
	play("walk")
	return true


func _next(hero: Hero) -> void:
	if not roused and hp * 2 <= max_hp:                # the brambles on his back stand up
		roused = true
		rest_ms = 560
		_squeal()
		return
	var to := hero.global_position - global_position
	var may := ["gore", "gore", "gore"] if (to / reach).length() <= 1.0 else ["", ""]        # each as often as it is likely
	var herd := pack.filter(func(w): return is_instance_valid(w) and not w.dead).size()
	if to.length() < ROLLS and _can("wallow"):
		may += ["wallow", "wallow", "wallow", "wallow"]
	if to.length() > CHARGES and _can("stampede"):
		may += ["stampede", "stampede", "stampede"]
	if to.length() < FLINGS and _can("quills"):
		may += ["quills", "quills"]
	if _can("squeal") and herd < 2:
		may += ["squeal", "squeal", "squeal"]
	var move: String = may.pick_random()
	match move:
		"":
			super(hero)
		"stampede":
			_stampede(hero)
		"quills":
			_hunch(hero)
		"squeal":
			_squeal()
		"gore":
			_gores(hero)
		_:
			_begin(move, hero)


func _windup(hero: Hero) -> void:
	_gores(hero)


func _gores(hero: Hero) -> void:
	attack = "gore"
	left = TOSSES[int(roused)]
	_tears(hero)


func _tears(hero: Hero) -> void:
	struck = false
	var to := hero.global_position - global_position
	aim = dir8(to)
	marker.fan(global_position, TEARS, to, deg_to_rad(WIDELY))
	_enter("tears")


func _begin(strike: String, hero: Hero) -> void:
	super(strike, hero)
	if strike == "wallow":
		_took("wallow")
		marker.mark(global_position, RINGS[0])


func _enter(next: String, ms := 0) -> void:
	state = next
	state_at = Game.now()
	takes = ms if ms > 0 else int(OWN[next][int(roused)])
	anim = ""
	play(OWN[next][2])


func _stampede(hero: Hero) -> void:
	attack = "stampede"
	runs = RUNS[int(roused)]
	_took("stampede")
	_line(hero)
	_enter("paw")


func _line(hero: Hero) -> void:
	## Through Lio and on to the first wall, or to the column in his way.
	struck = false
	var way := (hero.global_position - global_position).normalized()
	var wall := move_and_collide(way * RUN, true)
	var far := wall.get_travel().length() if wall else RUN
	var post := wall.get_collider_shape() as CollisionShape2D if wall else null
	crashes = post != null and post.shape is RectangleShape2D and maxf(post.shape.size.x, post.shape.size.y) <= 32.0
	ahead = 1.0 / (way / TUSKS).length()
	if crashes:                                        # his tusks meet it before the rest of him does
		far = maxf(0.0, far + 1.0 / maxf(absf(way.x) * 2.0 / box.x, absf(way.y) * 2.0 / box.y) - ahead)
	from = global_position
	goal = from + way * far
	aim = dir8(way)
	marker.mark(from, WIDE, way * (far + ahead))


func _hunch(hero: Hero) -> void:
	attack = "quills"
	left = 2
	_took("quills")
	var to := hero.global_position - global_position
	leads = (to / Vector2(1, Marker.FLAT_RING)).angle()
	aim = dir8(to)
	_strips()
	_enter("hunch")


func _strips() -> void:
	## All round him, one of them at Lio, as far as nothing is in the way; the second time between the first.
	struck = false
	var space := get_world_2d().direct_space_state
	for i in RAYS[int(roused)]:
		var line := Vector2.from_angle(leads + TAU * i / RAYS[int(roused)]) * Vector2(1, Marker.FLAT_RING) * QUILLS
		var hit := space.intersect_ray(PhysicsRayQueryParameters2D.create(global_position, global_position + line, WALLS))
		rays[i].mark(global_position, SHEAF, hit["position"] - global_position if hit else line)


func _squeal() -> void:
	attack = "squeal"
	struck = false
	_took("squeal")
	_enter("squeal")


func _own(t: int, hero: Hero) -> void:
	velocity = Vector2.ZERO
	var k := minf(1.0, float(t - state_at) / takes)
	var over := k >= 1.0
	match state:
		"tears":
			marker.progress = clampf(float(t - state_at) / (takes + 249), 0.0, 1.0)
			if over:
				_enter("tosses")
		"tosses":
			if not struck:
				marker.progress = 1.0
				if t - state_at >= 249:
					_land(hero, damage)
			if over:
				left -= 1
				if left > 0 and not hero.dead:
					_tears(hero)
				else:
					_rest(rest_ms)
		"paw", "wheel":
			marker.progress = k
			if over:
				marker.land()
				_enter("charge", maxi(1, roundi(from.distance_to(goal) / RUSH * 1000.0)))
		"charge":
			global_position = from.lerp(goal, k * (1.0 if crashes else 1.0 - HALTS))
			_runs_into(hero)
			if t - kicked_at > 160:
				kicked_at = t
				_dust(-24.0)
			if over and crashes:
				_crash()
			elif over:
				_dust(20.0)
				_enter("halt")
		"halt":
			global_position = from.lerp(goal, 1.0 - HALTS * (1.0 - k) * (1.0 - k))
			_runs_into(hero)
			if over:
				_wheel(hero)
		"daze":
			if over:
				_rest(200)
		"hunch", "again":
			for m in rays:
				m.progress = clampf(float(t - state_at) / (takes + 249), 0.0, 1.0)
			if over:
				_enter("flings")
		"flings":
			if not struck and t - state_at >= 249:
				_land(hero, damage)
			if over:
				left -= 1
				if left > 0 and not hero.dead:
					leads += PI / RAYS[int(roused)]
					_strips()
					_enter("again")
				else:
					_rest(rest_ms)
		"spread":
			marker.progress = k
			if over:
				_land(hero, damage)
				super._rest(rest_ms)
		"squeal":
			if k > 0.35 and not struck:
				struck = true
				Game.shake(3, 400)
				_herd()
			if over:
				_rest(300)


func _wheel(hero: Hero) -> void:
	## He has stopped: round again, or at who is right before him, or it is over.
	runs -= 1
	if runs > 0:
		_line(hero)
		if from.distance_to(goal) > 24.0:
			_enter("wheel")
			return
	if ((hero.global_position - global_position) / reach).length() <= 1.0:
		_gores(hero)
	else:
		_rest(rest_ms)


func _herd() -> void:
	## They come out of both sides of the field, each on a line of its own, and run right across it.
	pack = pack.filter(func(w): return is_instance_valid(w) and not w.dead)
	var n := mini(int(BOARS[int(roused)]), int(HERD[int(roused)]) - pack.size())
	for i in n:
		var b := Boar.new()
		b.he = self
		var right := i % 2 == 1
		b.position = Vector2(Stage.RIGHT - 18 if right else Stage.LEFT + 18, lerpf(56.0, 290.0, (i + 0.5) / n)).round()
		get_parent().add_child(b)
		b.runs(Vector2.LEFT if right else Vector2.RIGHT, i * 150)
		pack.append(b)


func _striking() -> bool:
	return super() or state in ["charge", "halt", "daze", "spread", "squeal", "tosses", "flings"]


func _rest(ms: int) -> void:
	for m in rays:
		if m.landed_at < 0:                            # he has not flung them
			m.visible = false
	if state == "strike" and attack == "wallow":       # and now the band further out
		marker.mark(global_position, RINGS[1])
		marker.hole = RINGS[0]
		_enter("spread")
	else:
		super(ms)


func _crash() -> void:
	Game.shake(4, 300)
	FX.impact(get_parent(), "crash", goal + (goal - from).normalized() * ahead + Vector2(0, -14))
	_dust(20.0)
	_enter("daze")


func _runs_into(hero: Hero) -> void:
	var way := (goal - from).normalized()
	var by := (global_position - hero.global_position).dot(way) + ahead        # his tusks have come to him, and he has not run by
	if struck or by < 0.0 or by > ahead * 1.6 or not marker.holds(hero.global_position):
		return
	struck = true
	var aside := 1.0 if way.cross(hero.global_position - from) >= 0.0 else -1.0
	var blow := HEAVY.duplicate()                      # he is thrown off its path
	blow["knockback_px"] = 24
	hero.take_hit(_harm(), hero.global_position - way.rotated(aside * deg_to_rad(75)) * 10.0, blow, 0)


func _harm() -> int:
	return roundi(damage * float(HARM[attack]))


func _land(hero: Hero, _dmg: int) -> void:
	match attack:
		"gore":
			struck = true
			marker.land()
			Game.shake(3, 220)
			Thorns.fills(get_parent(), marker.position, 14.0, TEARS, (marker.ahead * Vector2(1, Marker.FLAT_RING)).angle(), deg_to_rad(WIDELY))
			if marker.holds(hero.global_position):
				var blow := HEAVY.duplicate()
				blow["knockback_px"] = 0
				blow["toss_px"] = TOSSED
				hero.take_hit(_harm(), global_position, blow, 0)
		"quills":
			struck = true
			Game.shake(2, 200)
			for m in rays:
				if m.visible:
					m.land()
					var flat := Vector2(1, Marker.FLAT_RING)
					var across := (m.line / flat).normalized().orthogonal() * flat
					for i in 3:
						var q := Quill.new()
						q.position = m.position
						q.line = m.line
						q.aside = across * 11.0 * (i - 1)
						q.sown += Quill.APART * i
						q.harm = _harm()
						q.prick = roundi(damage * PRICK) if left < 2 else 0        # (what the first ones leave would shut him in)
						get_parent().add_child(q)
		_:
			super(hero, _harm())
			Game.shake(3, 250)
			Thorns.fills(get_parent(), marker.position, marker.hole, marker.radius)


func _dust(on: float) -> void:
	FX.impact(get_parent(), "step-dust", global_position + Vector2.from_angle(dir * PI / 4.0) * Vector2(1, FLAT) * on, 0)


func _drawing(loop: bool) -> int:
	if dead or not OWN.has(state):
		return super(loop)
	var shown: Array = OWN[state][3]
	if shown.is_empty():
		return super(true)
	return shown[clampi(int(float(Game.now() - state_at) / takes * shown.size()), 0, shown.size() - 1)]


func take_hit(dmg: int, at: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	var t := maxi(stop_until, Game.now())
	super(dmg, at, tier, stun_ms)
	if OWN.has(state):
		state_at += maxi(0, stop_until - t)            # a blow stops him in his charge, too: then it goes on


func on_death() -> void:
	super()
	collision_mask = WALLS                             # Truffle is smaller than he was
	for m in rays:
		m.visible = false
	get_tree().call_group("thorns", "wither")


func _free_it(hero: Hero) -> void:
	super(hero)
	if freed.facing == "down":                         # the curly tail that he had all along must be seen on him
		freed.facing = "left" if hero and hero.global_position.x < global_position.x else "right"


class Quill extends Sprite2D:
	## One of his thorns, flying out low over the ground: it strikes Lio, and brambles come up all along the way it takes.
	const SHEET := "enemies/bramblebeast-quill.png"
	const WAYS := 24                                   # drawn in so many directions
	const SPEED := 226.0                               # px/s, on the ground
	const APART := 18.0
	const BLOW := {"flash_frames": 2, "knockback_px": 8, "hitstop_ms": 60, "shake_px": 2, "shake_ms": 120}

	var line := Vector2.ZERO
	var harm := 0
	var prick := 0
	var from := Vector2.ZERO
	var aside := Vector2.ZERO                          # so far beside the middle one it flies
	var gone := 0.0
	var sown := 22.0

	func _ready() -> void:
		texture = Game.tex(SHEET)
		hframes = WAYS
		frame = posmod(roundi(line.angle() / TAU * WAYS), WAYS)
		from = position
		add_child(Actor.make_shadow(Vector2i(11, 3)))
		_physics_process(0.0)

	func _physics_process(dt: float) -> void:
		var far := (line / Vector2(1, Marker.FLAT_RING)).length()
		gone += SPEED * dt
		position = from + line * minf(1.0, gone / far) + aside * minf(1.0, gone / 26.0)
		offset.y = -lerpf(34.0, 9.0, minf(1.0, gone / 44.0))
		if gone >= sown and prick > 0:
			sown += APART * 3.0
			var b := Thorns.new()
			b.position = position.round()
			b.harm = prick
			get_parent().add_child(b)
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and gone > 8.0 and ((hero.global_position - global_position) / Vector2(1, Marker.FLAT_RING)).length() < 6.0:
			hero.take_hit(harm, position - line.normalized() * 10.0, BLOW, 0)
			queue_free()
		elif gone >= far:
			queue_free()


class Thorns extends Sprite2D:
	## A patch of brambles on the ground: up in two drawings, there for a while, gone again in two.
	const SHEET := "enemies/bramblebeast-thorns.png"
	const KINDS := 3
	const DRAWN := 83
	const FEET := Vector2(15, 19)
	const BLOW := {"flash_frames": 1, "knockback_px": 4, "hitstop_ms": 40, "shake_px": 1, "shake_ms": 80}

	var harm := 0                                      # (none: they only show where the ground was struck)
	var stays := 3000
	var born := Game.now()

	func _ready() -> void:
		add_to_group("thorns")
		texture = Game.tex(SHEET)
		hframes = 5
		vframes = KINDS
		centered = false
		offset = -FEET
		frame_coords = Vector2i(0, randi() % KINDS)

	static func fills(parent: Node, middle: Vector2, r0: float, r1: float, way := 0.0, half := PI) -> void:
		## All over a circle, a ring, or a fan before him, running outward.
		var r := r0 + 10.0
		var k := 0
		while r <= r1 - 4.0:
			var n := maxi(2, roundi(2.0 * half * r * 0.82 / 21.0))
			for i in n:
				var on := (i + (k % 2) * 0.5) / n * 2.0 - 1.0 if half >= PI else ((i + (k % 2) * 0.5) / maxf(1.0, n - 0.5) * 2.0 - 1.0) * 0.92
				var b := Thorns.new()
				b.position = (middle + Vector2.from_angle(way + half * on) * Vector2(1, Marker.FLAT_RING) * r).round()
				b.stays = 400
				b.born = Game.now() + int((r - r0) * 1.2)
				b.visible = false
				parent.add_child(b)
			r += 18.0
			k += 1

	func wither() -> void:
		stays = mini(stays, Game.now() - born)

	func _physics_process(_dt: float) -> void:
		var age := Game.now() - born
		if age < 0:
			return
		visible = true
		var left := stays - age
		if left < -DRAWN * 2:
			queue_free()
			return
		frame_coords.x = mini(2, age / DRAWN) if left > 0 else 3 if left > -DRAWN else 4
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if harm > 0 and left > 0 and age > DRAWN and hero and ((hero.global_position - global_position) / Vector2(1, Marker.FLAT_RING)).length() < 9.0:
			hero.take_hit(harm, global_position, BLOW, 0)


class Boar extends Foe:
	## One of his herd: it runs from wall to wall and through whoever stands in its way, gets its breath, and runs again. A blow
	## stops it.
	const TOLD := 640                                  # ms: its way is shown,
	const RUNS := 255.0                                # px/s
	const BROAD := 17.0                                # px over the ground, to either side
	const BREATH := [600, 1600]                        # ms
	const MOST := 4                                    # so many of them run at a time
	var he: Bramblebeast
	var lane := Marker.new()
	var from := Vector2.ZERO
	var goal := Vector2.ZERO
	var goes_at := -1                                  # (none: it gets its breath)
	var hit := false
	var dusted := 0

	func _init() -> void:
		kind = "thorn-boar"
		lane.z_index = -1
		lane.visible = false

	func _ready() -> void:
		super()
		collision_mask = WALLS                         # they run through each other
		max_hp = 24
		hp = 24
		add_to_group("herd")
		get_parent().add_child.call_deferred(lane)

	func _exit_tree() -> void:
		lane.queue_free()

	func runs(way: Vector2, late := 0) -> void:
		from = global_position
		var wall := move_and_collide(way * 460.0, true)
		goal = from + (wall.get_travel() if wall else way * 460.0)
		if from.distance_to(goal) < 40.0:
			next_attack = Game.now() + 300
			return
		goes_at = Game.now() + late + TOLD
		hit = false
		dir = dir8(way)
		anim = ""
		play(rest_anim)

	func on_hit() -> void:
		super()
		goes_at = -1
		lane.visible = false
		next_attack = Game.now() + randi_range(BREATH[0], BREATH[1])

	func on_death() -> void:
		super()
		lane.visible = false

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if dead or frozen() or anim == "hurt" or hero == null:
			super(dt)
			return
		update_hit_reactions()
		if goes_at < 0:                                # it looks at him, and when it is its turn it goes
			dir = dir8(hero.global_position - global_position)
			play(rest_anim)
			if t >= next_attack and not hero.dead and get_tree().get_nodes_in_group("herd").filter(func(b): return b.goes_at >= 0).size() < MOST:
				runs(global_position.direction_to(hero.global_position))
		elif t < goes_at:
			if t >= goes_at - TOLD and lane.landed_at < 0:
				if not lane.visible:
					lane.mark(from, BROAD, goal - from)
					anim = ""
					play("run_windup")                 # it paws the ground
				lane.progress = 1.0 - float(goes_at - t) / TOLD
		else:
			if lane.landed_at < 0:
				lane.land()
				anim = ""
				play("run")
			var k := clampf(float(t - goes_at) / 1000.0 * RUNS / from.distance_to(goal), 0.0, 1.0)
			global_position = from.lerp(goal, k)
			if t - dusted > 220:
				dusted = t
				FX.impact(get_parent(), "step-dust", global_position, 0)
			var on := (hero.global_position - global_position - from.direction_to(goal) * 6.0) / Vector2(1, Marker.FLAT_RING)
			if not hit and on.length() < BROAD:
				hit = true
				hero.take_hit(roundi(he.damage * float(HARM["herd"])) if is_instance_valid(he) else 6, global_position, {"flash_frames": 2, "knockback_px": 12, "hitstop_ms": 60, "shake_px": 2, "shake_ms": 120}, 0)
			if k >= 1.0:
				goes_at = -1
				lane.landed_at = -1
				lane.visible = false
				next_attack = t + randi_range(BREATH[0], BREATH[1])
				play(rest_anim)
		_frame(info["anims"][anim], anim != "run_windup")
