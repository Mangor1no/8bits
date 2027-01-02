class_name Arts
extends Node
## Lio's Light Arts (docs/systems/combat.md, class-paths.md), as they are on the preview page (page/js/combat-arts.js), with the numbers of fx/arts.json: areas, damage, cooldowns, timing.
## Every class has four of them, and the HUD has the buttons of all six (`table`). Here are the Knight's: whoever brings another class into the game adds what its four do to `does`.
## One goes off at the nearest foe in reach, or the way he aims it. Each combo that ends well fills his Vow, and with three pips the next Art is Surged.

const REACH := 7.0                                     # tiles: so far he looks for somebody, if the Art says nothing else
const LETS_GO := 200                                   # ms after he has begun it leaves his hand,
const STANDS := 60                                     # so much longer he stands there,
const DRAWING := 50                                    # and so long is each of its eight drawings up
const WAITS := 260                                     # ms: one that is asked for in the middle of a Step, or as he is struck, waits so long for its turn
const PIPS := 3                                        # of his Vow
const MOMENT := 250                                    # ms: before the fourth, the gift of his mentor, all stands still
const GOLD := Color8(0xFF, 0xD4, 0x5A)

var hero: Hero
var four: Array = []                                   # the numbers of his
var does := {"chain-of-dawn": _chain_of_dawn, "dawn-shield": _dawn_shield, "sanctuary-bell": _sanctuary_bell, "wickhaven-stand": _wickhaven_stand}
var back_at: Array[int] = [0, 0, 0, 0]                 # ms: when each can be cast again
var vow := 0
var calls := {}                                        # number of an Art -> what pressing it once more does (his shield comes home)
var aim := Vector2.DOWN                                # the way he casts,
var far := 1.0                                         # and, if he aims by hand, how far: 0 to 1
var by_hand := false
var doing := -1                                        # the one he is at,
var began := 0                                         # and since when
var leads := Vector2.ZERO                              # px/s: where his own chain pulls him
var named := ""                                        # the gift of his mentor: its name stands there for a moment
var named_until := 0
var later := []                                        # [ms, what then]
var asked := -1
var asked_at := 0
var asked_aim := Vector2.ZERO
var bells: Array[Bell] = []
var dark: Dim
var kept: Array = []                                   # the pictures of his lights, so that none is loaded in a fight


static func table() -> Dictionary:
	## Each class -> title, gauge, arts: id, name, key, cooldown_s, and its icon on the sheet, bright (at) and while it recovers (spent). Made by art/src/builders/art_icons.py out of fx/arts.json.
	return Game.data("extras/art-icons.json")["classes"]


func _ready() -> void:
	four = Game.data("fx/arts.json")["moves"][hero.kind]["arts"]
	hero.swung.connect(_strikes_a_bell)
	for a: Dictionary in four:
		if does.has(a["id"]):
			for n: String in a.get("vfx", []):
				kept.append(FX.Vfx.sheets_of(n))
			for n: String in a.get("projectiles", []):
				kept.append(Game.tex("fx/" + Game.data("fx/projectiles.json")["projectiles"][n]["sheet"]))
			if a.has("mentor"):
				kept.append(Game.tex(a["mentor"]))


## ---- what Lio and the HUD ask

func can(i: int) -> bool:
	## Is it his, and has it recovered (or can he call something home with it)?
	return i >= 0 and i < four.size() and does.has(four[i]["id"]) and not hero.dead and (calls.has(i) or Game.now() >= back_at[i])


func left(i: int) -> float:
	## Of its cooldown: 1 as it is cast, 0 when it can be cast again.
	return clampf((back_at[i] - Game.now()) / (float(four[i]["cooldown_s"]) * 1000.0), 0.0, 1.0)


func surges() -> bool:
	return vow >= PIPS


func gains(n: int) -> void:
	vow = mini(PIPS, vow + n)


func ask(i: int, way := Vector2.ZERO) -> void:
	## `way`: as he aims it, 1 long at the most; without, at the nearest.
	asked = i
	asked_at = Game.now()
	asked_aim = way


func tries() -> void:
	## His hands are free: what he has been asked for?
	if asked < 0:
		return
	var i := asked
	if Game.now() - asked_at > WAITS:
		asked = -1
	elif can(i):
		asked = -1
		_cast(i, asked_aim)
	elif i >= four.size() or back_at[i] - Game.now() > WAITS:             # (a hair too early is early enough)
		asked = -1


func holds(busy: bool) -> bool:
	## He stands until it has left his hand; what is left of its drawings he plays only as long as he has nothing else to do.
	if leads != Vector2.ZERO:
		return true
	if doing < 0:
		return false
	var t := Game.now() - began
	if not at_it() or t >= 8 * DRAWING or t >= LETS_GO + STANDS and busy:
		doing = -1
	return doing >= 0


func at_it() -> bool:
	return doing >= 0 and hero.anim == four[doing]["action"]             # (a blow or a Step takes him out of it; what he has begun goes off all the same)


func drawing() -> int:
	return clampi((Game.now() - began) / DRAWING, 0, 7)


func _cast(i: int, way: Vector2) -> void:
	if calls.has(i):
		var then: Callable = calls[i]
		calls.erase(i)
		then.call()
		return
	var a: Dictionary = four[i]
	var surged := surges()
	if surged:
		vow = 0
	back_at[i] = Game.now() + roundi(float(a["cooldown_s"]) * 1000.0)
	hero.swing = {}
	hero.queued = false
	hero.combo_i = -1
	by_hand = way != Vector2.ZERO
	far = way.length() if by_hand else 1.0
	aim = way.normalized() if by_hand else _towards(float(a.get("range_tiles", a.get("reach_tiles", REACH))) * Game.TILE)
	hero.dir = Actor.dir8(aim)
	doing = i
	began = Game.now()
	hero.anim = ""
	hero.play(a["action"])
	if a["slot"] == "Affinity":
		_moment(a)
	elif surged:
		Halo.on(hero, 220)
	_after(began - Game.now() + int(a.get("release_ms", LETS_GO)), func() -> void:
		if not hero.dead:
			does[a["id"]].call(a, surged))


func _towards(reach: float) -> Vector2:
	var f := near(hero.global_position, reach)
	return hero._toward(f).normalized() if f else Vector2.from_angle(hero.dir * PI / 4.0)


func _moment(a: Dictionary) -> void:
	## All stands still; the ground goes dark; he is a shape of gold, and beside him is who taught him this.
	var t := Game.now()
	began = t + MOMENT
	hero.stop_until = maxi(hero.stop_until, began)
	for f: Actor in get_tree().get_nodes_in_group("foe"):
		f.stop_until = maxi(f.stop_until, began)
	named = a["name"]
	named_until = t + 1100
	_dims(MOMENT + LETS_GO + 400, 0.75)
	Halo.on(hero, MOMENT)
	var s := Spirit.new()
	s.texture = Game.tex(a["mentor"])
	s.position = hero.global_position + Vector2(-14 if aim.x >= 0.0 else 14, -6)
	s.row = {2: 0, 1: 0, 3: 0, 0: 2, 7: 2, 4: 1, 5: 1, 6: 3}[hero.dir]
	world().add_child(s)


## ---- what all of them use

func world() -> Node2D:
	return hero.get_parent()


func _after(ms: int, what: Callable) -> void:
	later.append([Game.now() + ms, what])


func _physics_process(_dt: float) -> void:
	var due := later.filter(func(x: Array) -> bool: return Game.now() >= x[0])
	later = later.filter(func(x: Array) -> bool: return Game.now() < x[0])
	for x: Array in due:
		x[1].call()
	bells = bells.filter(func(b: Variant) -> bool: return is_instance_valid(b) and not b.is_queued_for_deletion())


func near(at: Vector2, reach: float, but := []) -> Actor:
	## Whoever is nearest to this place, so many px off at the most; something that can only be struck, if there is nobody else.
	for things: bool in [false, true]:
		var best: Actor = null
		for f: Actor in get_tree().get_nodes_in_group("foe"):
			var d := f.nearest(at).distance_to(at)
			if f.thing == things and not f.dead and d <= reach and not f in but:
				best = f
				reach = d
		if best:
			return best
	return null


func round_(at: Vector2, reach: float) -> Array:
	## All of them that are so near to this place (px).
	return get_tree().get_nodes_in_group("foe").filter(func(f: Actor) -> bool: return not f.dead and f.nearest(at).distance_to(at) <= reach)


func hits(f: Actor, much: float, tier: String, from: Vector2, stun := 250, moves := true) -> void:
	## `much`: so many times what his sword does.
	if not is_instance_valid(f) or f.dead:
		return
	var t: Dictionary = hero.tiers[tier].duplicate()
	if not moves:
		t["knockback_px"] = 0
	f.take_hit(roundi(Hero.BASE_DAMAGE * hero.mighty * much), from, t, stun)
	if f is Foe:
		f.roused = true


static func light(f: Actor) -> bool:
	## Can it be pulled and pushed? No boss, nothing that belongs to one, and nobody as heavy as a boar.
	return f is Foe and not (f is Folk and f.big())


static func shove(f: Actor, by: Vector2) -> bool:
	## Past the others, but not through a wall: true if one stands in the way.
	var mask := f.collision_mask
	f.collision_mask = Actor.WALLS if mask & Actor.WALLS else 0           # (who flies, flies over it)
	var met := f.move_and_collide(by)
	f.collision_mask = mask
	return met != null


func clear(from: Vector2, to: Vector2) -> Vector2:
	## As far on the way there as no wall stands in it.
	var q := PhysicsRayQueryParameters2D.create(from, to, Actor.WALLS)
	var met := hero.get_world_2d().direct_space_state.intersect_ray(q)
	return to if met.is_empty() else from + (to - from).normalized() * maxf(0.0, from.distance_to(met["position"]) - 8.0)


func _dims(ms: int, much: float) -> void:
	if not is_instance_valid(dark) or dark.is_queued_for_deletion():
		dark = Dim.new()
		world().get_parent().add_child(dark)
	dark.goes(ms, much)


## ---- I: three chains of light, each on somebody before him. They drag them to his feet, and land there as one blow; who is too heavy for that drags him

func _chain_of_dawn(a: Dictionary, surged: bool) -> void:
	var n := 5 if surged else 3
	var reach := float(a["range_tiles"]) * Game.TILE
	var hand := hero.global_position + aim * Vector2(10, 7)
	var before := round_(hero.global_position, reach).filter(func(f: Actor) -> bool: return not f.thing and absf(aim.angle_to(hero._toward(f))) <= deg_to_rad(75.0))
	before.sort_custom(func(p: Actor, q: Actor) -> bool: return hero._toward(p).length() < hero._toward(q).length())
	var ways := before.slice(0, n).map(func(f: Actor) -> Vector2: return (f.nearest(hand) - hand).normalized())
	for deg: float in [0.0, -28.0, 28.0, -56.0, 56.0]:                      # those that are left over fan out
		if ways.size() < n and not ways.any(func(w: Vector2) -> bool: return absf(w.angle_to(aim.rotated(deg_to_rad(deg)))) < deg_to_rad(12.0)):
			ways.append(aim.rotated(deg_to_rad(deg)))
	_dims(900, 0.4)
	var all := {"had": [], "pulls": false}
	for w: Vector2 in ways:
		var h := Hook.new()
		h.arts = self
		h.a = a
		h.all = all
		h.way = w
		h.reach = reach
		h.position = hand
		world().add_child(h)
	_after(470, func() -> void:
		if all["had"].is_empty() and not all["pulls"] or hero.dead:
			return
		FX.vfx(world(), "bell-ring", hero.global_position)
		Game.shake(3, 200)
		for f: Actor in round_(hero.global_position, 1.8 * Game.TILE):
			hits(f, float(a["slam_damage"]), "heavy", hero.global_position, 400, false))


func drags_him(to: Actor) -> void:
	## As near to it as he can stand, in 180 ms.
	var at := hero.global_position
	var way := to.nearest(at) - at
	leads = way.normalized() * maxf(0.0, way.length() - 18.0) / 0.18
	_after(180, func() -> void: leads = Vector2.ZERO)


class Hook extends Node2D:
	const FAST := 320.0                                # px/s
	const WIDE := 16.0                                 # px to either side
	const HIGH := Vector2(0, -14)                      # over the ground
	const LINKS: Array[Color] = [Color.WHITE, Color8(0xFF, 0xE0, 0x70), Color8(0xD0, 0x8C, 0x24), Color8(0xFF, 0xE0, 0x70)]
	var arts: Arts
	var a: Dictionary
	var all: Dictionary                                # of this cast: who hangs on them, and whether Lio is pulled himself
	var way := Vector2.RIGHT
	var reach := 112.0
	var out := 0.0
	var who: Actor
	var since := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var home := false
	var head: Texture2D
	var glow := Node2D.new()

	func _ready() -> void:
		z_index = 2
		head = Game.tex("fx/projectiles/dawn-hook.png")
		glow.material = CanvasItemMaterial.new()
		glow.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		glow.draw.connect(func() -> void:
			var back := arts.hero.global_position - global_position
			glow.draw_line(HIGH, back + HIGH, Color(0.34, 0.22, 0.06), 5.0))
		add_child(glow)

	func _physics_process(dt: float) -> void:
		var t := Game.now() - since
		if home:                                         # it has met nobody, or has let go
			if t >= 120:
				queue_free()
			position = from.lerp(arts.hero.global_position, minf(1.0, t / 120.0))
		elif who == null:
			var next := position + way * FAST * dt
			var met := arts.near(next, WIDE, all["had"])
			out += FAST * dt
			if met:
				_takes(met)
			elif out >= reach or arts.clear(position, next) != next:
				_goes_home()
			else:
				position = next
		elif not is_instance_valid(who) or t >= 200 or who.dead:
			_goes_home()
		else:
			if to != Vector2.INF:
				Arts.shove(who, from.lerp(to, t / 200.0) - who.global_position)
			position = who.nearest(arts.hero.global_position)
		queue_redraw()
		glow.queue_redraw()

	func _goes_home() -> void:
		home = true
		from = position
		since = Game.now()

	func _takes(f: Actor) -> void:
		who = f
		since = Game.now()
		from = f.global_position
		to = Vector2.INF
		FX.vfx(arts.world(), "dawn-hit", f.nearest(position), Actor.dir8(way))
		arts.hits(f, float(a["damage"]), a["tier"], arts.hero.global_position, 620, false)
		if Arts.light(f):
			var k: int = all["had"].size()
			to = arts.hero.global_position + arts.aim.rotated(deg_to_rad([0.0, -50.0, 50.0, -100.0, 100.0][k % 5])) * Vector2(17, 13)
		elif f is Boss and not all["pulls"] and not f.dead:
			all["pulls"] = true
			arts.drags_him(f)
		all["had"].append(f)

	func _draw() -> void:
		var back := (arts.hero.global_position - global_position).round() + HIGH
		var n := int(back.distance_to(HIGH) / 3.0)
		for i in n:                                      # link by link, and the light runs along it
			draw_rect(Rect2(HIGH.lerp(back, float(i) / n).round(), Vector2(2, 2)), LINKS[(i + Game.now() / 40) % 4])
		if not home:
			var row := posmod(roundi(way.angle() / (TAU / 16.0)), 16)
			draw_texture_rect_region(head, Rect2(HIGH + Vector2(-16, -16) - way.round(), Vector2(32, 32)), Rect2(Game.now() / 66 % 4 * 32, row * 32, 32, 32))


## ---- II: his shield flies from one to the next as a disc of sunlight, hangs where it has struck last, and comes home through all that stands there; sooner, if he calls it

func _dawn_shield(a: Dictionary, surged: bool) -> void:
	var d := Disc.new()
	d.arts = self
	d.a = a
	d.surged = surged
	d.position = hero.global_position + aim * Vector2(10, 7)
	d.way = aim
	if not by_hand:
		d.goal = near(hero.global_position, REACH * Game.TILE)
	world().add_child(d)


class Disc extends Node2D:
	const FAST := 208.0                                # px/s
	const WIDE := 16.0
	var arts: Arts
	var a: Dictionary
	var surged := false
	var way := Vector2.RIGHT
	var goal: Actor
	var out := 0.0
	var had := []
	var hangs_until := 0                               # 0: it flies,
	var home := false                                  # and then home
	var next_cut := 0
	var disc := Lasting.new()

	func _ready() -> void:
		disc.info = FX.info("dawn-disc")
		disc.position = Vector2(0, -14)
		add_child(disc)

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if home:
			var to := arts.hero.global_position - global_position
			for f: Actor in arts.round_(global_position, WIDE):
				if not f in had:
					had.append(f)
					_strikes(f, float(a["return_damage"]))
			_flies(to, FAST * 1.4 * dt)
			if to.length() < 8.0 or arts.hero.dead:
				queue_free()
		elif hangs_until > 0:
			if surged and t >= next_cut:                  # a saw
				next_cut = t + 300
				for f: Actor in arts.round_(global_position, WIDE):
					FX.impact(arts.world(), "slash-hit", f.nearest(global_position) + Vector2(0, -f.high))
					arts.hits(f, 0.4, "light", global_position)
			if t >= hangs_until:
				goes_home()
		elif is_instance_valid(goal) and not goal.dead:
			var to := goal.nearest(global_position) - global_position
			_flies(to, FAST * dt)
			if to.length() < 9.0:
				had.append(goal)
				_strikes(goal, float(a["damage"]))
				goal = arts.near(global_position, 4.0 * Game.TILE, had) if had.size() < int(a["bounces"]) else null
				if goal == null:
					_hangs()
		else:                                            # the way he threw it, until it meets somebody
			var met := arts.near(global_position, WIDE, had)
			var to := position + way * FAST * dt
			out += FAST * dt
			if met:
				goal = met
			elif out >= 5.0 * Game.TILE or arts.clear(position, to) != to:
				_hangs()
			else:
				_flies(way * 99.0, FAST * dt)

	func _strikes(f: Actor, much: float) -> void:
		FX.vfx(arts.world(), "dawn-hit", f.nearest(global_position), Actor.dir8(way))
		arts.hits(f, much, "heavy", global_position - way * 6.0)

	func _flies(to: Vector2, px: float) -> void:
		position += to.limit_length(px)
		if to.length() > 1.0:
			way = to.normalized()
			disc.facing = Actor.dir8(way)

	func _hangs() -> void:
		hangs_until = Game.now() + (4000 if surged else int(a["auto_ms"]))
		arts.calls[1] = goes_home

	func goes_home() -> void:
		home = true
		had = []
		arts.calls.erase(1)

	func _exit_tree() -> void:
		if is_instance_valid(arts):
			arts.calls.erase(1)


## ---- III: a bell of light comes down on the nearest, and rings. They go for that now, and leave him alone; whenever somebody strikes it, it rings again: they, or he

func _sanctuary_bell(a: Dictionary, surged: bool) -> void:
	var b := Bell.new()
	b.arts = self
	b.a = a
	b.surged = surged
	var f := null if by_hand else near(hero.global_position, 6.0 * Game.TILE)
	var at := f.nearest(hero.global_position) + Vector2(0, 2) if f else clear(hero.global_position, hero.global_position + aim * float(a["at_tiles"]) * Game.TILE * (2.0 * far if by_hand else 1.0))
	var all: Rect2 = world().get_parent().camera.bounds.grow_individual(-30, -40, -30, -14)
	b.position = at.clamp(all.position, all.end).round()
	bells.append(b)
	world().add_child(b)
	FX.vfx(world(), "dawn-pillar", b.position)
	_dims(1600, 0.5)


func _strikes_a_bell(m: Dictionary) -> void:
	for b in bells:
		if is_instance_valid(b) and Hero.sweeps(m, hero.dir, b.global_position - hero.global_position):
			b.struck()


class Bell extends Node2D:
	const FALLS := 250                                 # ms
	const AGAIN := 400                                 # ms: and no sooner does it ring again
	var arts: Arts
	var a: Dictionary
	var surged := false
	var born := 0
	var until := 0
	var landed := false
	var rang := -10000
	var bell := Lasting.new()
	var floor_ := Lasting.new()

	func _ready() -> void:
		born = Game.now()
		until = born + roundi(float(a["lasts_s"]) * 1000.0)
		bell.info = FX.info("dawn-bell")
		add_child(bell)

	func _process(_dt: float) -> void:
		var fall := maxf(0.0, 1.0 - float(Game.now() - born) / FALLS)
		var since := Game.now() - rang
		bell.position = Vector2(roundf(sin(since / 25.0) * 2.0 * (1.0 - since / 300.0)) if since < 300 else 0.0, -roundf(160.0 * fall * fall))
		visible = Game.now() < until - 400 or Game.now() / 66 % 2 == 0

	func _physics_process(_dt: float) -> void:
		var t := Game.now()
		if not landed and t >= born + FALLS:
			_lands()
		elif t >= until:
			queue_free()
		elif surged and landed and t >= rang + 1000:
			_rings()

	func _lands() -> void:
		landed = true
		rang = Game.now()
		floor_.info = FX.info("dawn-ground")
		floor_.flat = true
		add_child(floor_)
		FX.vfx(arts.world(), "bell-ring", position)
		FX.vfx(arts.world(), "judgement", position)
		Game.shake(4, 260)
		for f: Actor in arts.round_(position, float(a["crush_tiles"]) * Game.TILE):
			arts.hits(f, float(a["crush_damage"]), "crushing", position - Vector2(0, 20), int(a["stun_ms"]), false)
		for f: Actor in arts.round_(position, float(a["area_tiles"]) * Game.TILE):
			arts.hits(f, float(a["damage"]), a["tier"], position)
			if f is Foe:
				f.lure = self

	func _rings() -> void:
		rang = Game.now()
		FX.vfx(arts.world(), "bell-ring", position)
		for f: Actor in arts.round_(position, 2.0 * Game.TILE):
			arts.hits(f, float(a["ring_damage"]), "light", position, 120)
		if surged and not arts.hero.dead:
			arts.hero.hp = mini(arts.hero.max_hp, arts.hero.hp + roundi(arts.hero.max_hp * 0.03))
			Game.hero_hp = arts.hero.hp

	func calls() -> bool:
		## Do they still go for it?
		return landed and Game.now() < until

	func struck() -> void:
		if calls() and Game.now() - rang > AGAIN:
			_rings()


## ---- IV, Wren's gift: seven shields of light shoulder to shoulder across his way. Nothing gets through; then the wall marches, and bursts

func _wickhaven_stand(a: Dictionary, surged: bool) -> void:
	var s := Stand.new()
	s.arts = self
	s.a = a
	s.way = aim
	s.twice = 2 if surged else 1
	s.position = hero.global_position + aim * 22.0
	world().get_parent().add_child(s)
	_dims(int(a["hold_ms"]) + 900 * s.twice + 600, 0.5)


class Stand extends Node2D:
	const GAP := 19.0                                  # px from one shield to the next
	const MARCH := 900                                 # ms
	var arts: Arts
	var a: Dictionary
	var way := Vector2.RIGHT
	var twice := 1
	var from := 0
	var off := 0.0                                     # so far it has come
	var half := 57.0
	var crashed := []
	var smites := false
	var shields: Array[Lasting] = []

	func _ready() -> void:
		from = Game.now()
		half = (int(a["shields"]) - 1) / 2.0 * GAP
		for i in int(a["shields"]):
			var l := Lasting.new()
			l.info = FX.info("dawn-pane")
			l.late = i * 250
			l.position = place(i)
			shields.append(l)
			arts.world().add_child(l)

	func _exit_tree() -> void:
		for l in shields:
			if is_instance_valid(l):
				l.queue_free()

	func place(i: int, on := -1.0) -> Vector2:
		var stagger := 0.0 if absf(way.x) < 0.5 else (5.0 if i % 2 else -4.0)          # (a row that runs up the picture: else each would hide the one behind it)
		return (position + way * ((off if on < 0.0 else on) + stagger) + way.orthogonal() * (i * GAP - half)).round()

	func meets(at: Vector2, before: float, behind: float, beside := 8.0) -> bool:
		## Is that before the wall, no further off than this?
		var to := at - position
		var d := to.dot(way) - off
		return absf(to.dot(way.orthogonal())) <= half + beside and d >= -behind and d <= before

	func _physics_process(_dt: float) -> void:
		var t := Game.now() - from
		var march := MARCH * twice
		var long := float(a["march_tiles"]) * Game.TILE * twice
		var k := clampf(float(t - int(a["hold_ms"])) / march, 0.0, 1.0)
		off = long * k
		for i in shields.size():
			shields[i].position = place(i)
		for f: Actor in get_tree().get_nodes_in_group("foe"):
			if f.dead or not meets(f.nearest(position + way * off), 12.0, 8.0):
				continue
			if not Arts.light(f) or Arts.shove(f, way * (12.0 - (f.global_position - position).dot(way) + off)):
				if k > 0.0 and not f in crashed:          # it doesn't give way, or there is a wall behind it
					crashed.append(f)
					FX.impact(arts.world(), "crash", f.nearest(position + way * off) + Vector2(0, -f.high))
					arts.hits(f, float(a["damage"]) * 0.6, "crushing", f.global_position - way * 10.0, 500, false)
		for m in get_tree().get_nodes_in_group("thrown"):
			if m is Folk.Flight:
				for p: Dictionary in m.all:
					if not p["gone"] and meets(p["at"], 9.0, 9.0):
						p["gone"] = true
						p["node"].queue_free()
						FX.impact(arts.world(), "light-hit", p["at"] + Vector2(0, -14))
		if not smites and t >= int(a["hold_ms"]) + march - 500:             # light falls on the line as it gets there
			smites = true
			for i: int in [1, 3, 5]:
				FX.vfx(arts.world(), "dawn-smite", place(i, long))
		if k >= 1.0:
			Game.shake(4, 260)
			for f: Actor in get_tree().get_nodes_in_group("foe"):
				if not f.dead and meets(f.nearest(position + way * off), 26.0, 26.0, 12.0):
					arts.hits(f, float(a["damage"]), a["tier"], f.global_position - way * 10.0, 500)
			queue_free()


## ---- lights

class Lasting extends FX.Vfx:
	## A light that stays there, until whoever has lit it takes it away.
	var flat := false                                  # it lies on the ground, under everybody
	var late := 0

	func _ready() -> void:
		super()
		for s in parts:
			s.z_index = -1 if flat else 0                 # (else it stands among them)

	func _process(_dt: float) -> void:
		if parts.is_empty():
			return
		var k := int((Game.now() - born + late) * float(info["fps"]) / 1000.0) % int(info["frames"])
		var row: int = maxi(0, info["dirs"].find(FX.DIRS[facing])) * int(info["rows_per_dir"]) if info["dirs"] else 0
		for s in parts:
			s.frame = (row + k / s.hframes) * s.hframes + k % s.hframes
			s.modulate.a = LIGHT if s.material else 1.0


class Dim extends Node2D:
	## The ground goes dark, so that his light can be read; nobody who stands on it does. In four steps, and back.
	const SHADE := Color8(0x4A, 0x42, 0x66)
	var from := 0
	var until := 0
	var much := 0.0

	func _init() -> void:
		z_index = -4
		material = CanvasItemMaterial.new()
		material.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL

	func goes(ms: int, much_: float) -> void:
		## (one that takes over from another goes on from there, or it would be light between the two)
		if Game.now() >= until:
			from = Game.now()
		until = maxi(until, Game.now() + ms)
		much = maxf(much, much_) if Game.now() > from else much_

	func _process(_dt: float) -> void:
		if Game.now() >= until:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := ceilf(clampf(minf((Game.now() - from) / 200.0, (until - Game.now()) / 300.0), 0.0, 1.0) * 4.0) / 4.0
		var cam := get_viewport().get_camera_2d()
		if cam and k > 0.0:
			draw_rect(Rect2(to_local(cam.get_screen_center_position()) - Vector2(400, 300), Vector2(800, 600)), Color.WHITE.lerp(SHADE, k * much))


class Halo extends Node2D:
	## A line of gold round him.
	var of: Hero
	var until := 0

	static func on(hero: Hero, ms: int) -> void:
		var h := Halo.new()
		h.of = hero
		h.until = Game.now() + ms
		hero.add_child(h)
		hero.move_child(h, hero.sprite.get_index())

	func _ready() -> void:
		for at: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			var s := Sprite2D.new()
			s.centered = false
			s.position = at
			s.material = ShaderMaterial.new()
			s.material.shader = Actor.FLASH
			s.material.set_shader_parameter("amount", 1.0)
			s.material.set_shader_parameter("tint", Vector3(GOLD.r, GOLD.g, GOLD.b))
			add_child(s)
		_process(0.0)

	func _process(_dt: float) -> void:
		for s: Sprite2D in get_children():
			for k in ["texture", "hframes", "vframes", "frame", "offset"]:
				s.set(k, of.sprite.get(k))
		if Game.now() >= until:
			queue_free()


class Spirit extends Sprite2D:
	## Who taught him this, as a shape of light: it comes pixel by pixel, stands there, and goes the same way.
	const LASTS := 2200
	var row := 0
	var born := 0

	func _ready() -> void:
		born = Game.now()
		hframes = texture.get_width() / Hero.CELL.x
		vframes = texture.get_height() / Hero.CELL.y
		centered = false
		offset = -Vector2(Hero.ANCHOR)
		material = ShaderMaterial.new()
		material.shader = Actor.FLASH
		material.set_shader_parameter("amount", 0.65)
		material.set_shader_parameter("tint", Vector3(GOLD.r, GOLD.g, GOLD.b))
		_process(0.0)

	func _process(_dt: float) -> void:
		var t := Game.now() - born
		if t >= LASTS:
			queue_free()
		frame = row * hframes + t / 140 % 10
		material.set_shader_parameter("gone", 1.0 - clampf(minf(t / 260.0, (LASTS - t) / 500.0), 0.0, 1.0))
