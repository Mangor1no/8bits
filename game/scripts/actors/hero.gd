class_name Hero
extends Actor
## Lio. Runs in 8 directions; the Knight's combo (Slash, Backslash, Shield Bash) and the Guard Step,
## with numbers from art/sprites/fx/arts.json (moves.knight, flow, hit_tiers). Drawn by art/src/handdrawn/lio.

signal swung(move: Dictionary)                         # his blade comes down

const CELL := Vector2i(64, 56)
const ANCHOR := Vector2i(32, 46)
## Sheet rows per action block are down, left, right, up, down-left, down-right, up-left, up-right.
const ROW_OF_DIR8 := [2, 5, 0, 4, 1, 6, 3, 7]
## [block of eight rows, drawings, ms each, the first one's column]
const ACTIONS := {"idle": [0, 10, 140, 0], "run": [1, 8, 90, 0], "step": [0, 5, 60, 10],
	"attack": [2, 8, 80, 0], "back": [1, 8, 80, 10], "third": [2, 8, 80, 10],
	"run_attack": [3, 8, 80, 0], "run_back": [3, 8, 80, 10], "run_third": [4, 8, 80, 10],
	"hurt": [4, 5, 60, 0], "death": [5, 7, 140, 0], "cast": [6, 8, 90, 0]}
const STEPS := [40, 110, 180, 240, 300]                # ms: until then each drawing of the Step is up. He sets off, flies (two), brakes, stands up
const SPEED := 76.0                                    # px/s
const BASE_DAMAGE := 10
const HIT_FRAME := 3                                   # the drawing a swing lands on; the third blow of a combo comes one later (lands)
const IFRAMES_MS := 800
const TOSS_MS := 620                                   # thrown into the air (the Bramblebeast's tusks): so long, and so high
const TOSS_HIGH := 34.0
const ASIDE := 20                                      # px: so far he steps aside for what is in his way on a huge map (half a bush, and his foot)

var kind := "knight"                                   # his class, by the name fx/arts.json gives it
var arts: Arts                                         # his Light Arts
var moves: Dictionary
var flow: Dictionary
var tiers: Dictionary
var combo_i := -1
var combo_end := 0
var swing: Dictionary = {}
var swing_hit := false
var swing_lit := false                                 # his blade has left its light in the air
var queued := false
var step_until := 0
var step_vec := Vector2.ZERO
var step_charges := 2
var step_recharge_at := 0
var safe_until := 0
var hurt_until := 0
var mighty := 1.0                                      # his level, on a huge map: how hard he strikes,
var harder := 1.0                                      # and how hard those of the hunting ground he is in do
var netted_until := 0                                  # caught in a net: he can hardly walk (a Step frees him)
var toss_from := -TOSS_MS
var toss_way := Vector2.ZERO
var touch_move := Vector2.ZERO
var aside := Vector2.ZERO                              # what is left of the step aside that he is taking, and the way he wants to go (_glide)
var aside_for := Vector2.ZERO
var touch_attack := false
var touch_step := false
var kept: Array = []                                   # the pictures of his lights, so that none is loaded in a fight


func _ready() -> void:
	add_to_group("hero")
	var all: Dictionary = Game.data("fx/arts.json")
	moves = all["moves"][kind]
	flow = all["flow"]
	tiers = all["hit_tiers"]
	max_hp = 100
	hp = Game.hero_hp if Game.hero_most == 100 else clampi(roundi(100.0 * Game.hero_hp / Game.hero_most), 1, 100)
	Game.hero_most = 100
	Game.hero_hp = hp
	make_sprite(Game.tex("hero/full/male-wick.png"), CELL, ANCHOR, Vector2i(19, 5))
	add_box(Vector2(10, 6), LIO)
	dir = 2
	play("idle")
	for m: Dictionary in moves["combo"]:
		_keeps(m["swing"][0])
	_keeps(moves["step"]["trail"])
	arts = Arts.new()
	arts.hero = self
	add_child(arts)


func strengthen(whole := false) -> void:
	## As strong as his level makes him (Purse); a new one makes him well again.
	mighty = Game.purse.might()
	var most := Game.purse.health()
	hp = most if whole else clampi(roundi(float(hp) / max_hp * most), 1, most)
	max_hp = most
	Game.hero_most = most
	Game.hero_hp = hp


func _keeps(light: String) -> void:
	## Ready from the first: its last drawing, nearly nothing, is drawn once behind the closed screen (a blend first used in a fight halts it).
	kept.append(FX.Vfx.sheets_of(light))
	FX.vfx(self, light, Vector2.ZERO, 0, int(Game.data("fx/vfx.json")["effects"][light]["frames"]) - 1)


func _physics_process(_dt: float) -> void:
	update_hit_reactions()                             # before the freeze stops it: the white flash is shorter than that
	if frozen():
		return
	var t := Game.now()
	if step_charges < 2 and t >= step_recharge_at:
		step_charges += 1
		step_recharge_at = t + int(moves["step"]["recharge_ms"])
	if t < toss_from + TOSS_MS or sprite.position.y < 0.0:
		_fly(float(t - toss_from) / TOSS_MS)
		return
	if dead:
		_animate()
		if anim_time() > 7 * 140 + 600 and not is_queued_for_deletion():
			Game.hero_hp = max_hp
			if get_tree().current_scene.get_child(0) is Region:
				Game.visit(get_tree().current_scene.get_child(0).area_id, "start")
			else:
				Game.visit("mae-house", "start")
		return
	var input := Input.get_vector("left", "right", "up", "down") + touch_move
	input = input.limit_length(1.0)
	var attack := Input.is_action_just_pressed("attack") or touch_attack
	var do_step := Input.is_action_just_pressed("step") or touch_step
	touch_attack = false
	touch_step = false
	for i in 4:
		if Input.is_action_just_pressed("art%d" % (i + 1)):
			arts.ask(i)

	if do_step and step_charges > 0 and t >= hurt_until:
		_start_step(input)
	if t < step_until:
		velocity = step_vec
		_glide()
		play("step")
		_animate()
		return

	if t >= hurt_until:
		arts.tries()
	if attack:
		queued = true
	if t < hurt_until:
		velocity = Vector2.ZERO
	elif arts.holds(queued or input.length() > 0.1):
		velocity = arts.leads
	elif not swing.is_empty():
		_update_swing(input)
	elif queued:
		_start_swing(input)
	else:
		velocity = input * SPEED * _pace()
		if input.length() > 0.1:
			dir = dir8(input)
			play("run")
		elif anim != "step" or anim_time() >= STEPS[-1]:                                          # (he brakes, and stands up)
			play("idle")
	velocity += _eased_out()
	_glide()
	_animate()
	_iframe_look()


func _glide() -> void:
	## On a huge map (round_foot) nothing holds him up: along an edge he keeps his pace, and round a trunk or a corner that he runs into he steps aside.
	var way := velocity.normalized()
	var pace := velocity.length() * get_physics_process_delta_time()
	if aside != Vector2.ZERO and way.dot(aside_for) > 0.9 and _step_aside(pace):
		return
	aside = Vector2.ZERO
	var from := position
	move_and_slide()
	var left := pace - position.distance_to(from)
	if motion_mode != MOTION_MODE_FLOATING or left < 0.2 or get_slide_collision_count() == 0:
		return
	var along := way.slide(get_last_slide_collision().get_normal())
	if along.length() > 0.35:
		var hit := move_and_collide(along.normalized() * left)
		if hit == null or hit.get_travel().length() > left / 2.0:
			return                                     # (else he runs along one thing and into another: a tree at a wall)
	for off in range(4, ASIDE + 1, 4):                 # the shorter way round it
		for side: Vector2 in [way.orthogonal(), -way.orthogonal()]:
			for back: float in [0.0, 3.0, 7.0, 11.0]:  # (its edge may slant towards him, or he stands in a nook of it)
				var by := side * off - way * back
				if not test_move(transform, by) and _gets_on(transform.translated(by), way) > back + 2.0:
					aside = by
					aside_for = way
					_step_aside(left)
					return


func _gets_on(from: Transform2D, way: Vector2) -> float:
	## How far on he would come from there within 20 px, sliding along whatever he meets.
	var on := 0.0
	var go := way * 20.0
	var hit := KinematicCollision2D.new()
	for i in 3:
		if not test_move(from, go, hit):
			return on + go.dot(way)
		from = from.translated(hit.get_travel())
		on += hit.get_travel().dot(way)
		go = hit.get_remainder().slide(hit.get_normal())
		if go.dot(way) < 0.5:
			break
	return on


func _step_aside(pace: float) -> bool:
	## He takes the whole step before he goes on: pushed forward all the while, a slanting edge would lead him back.
	var go := aside.limit_length(pace)
	aside -= go
	return move_and_collide(go) == null


func _fly(k: float) -> void:
	## Up, over, and down hard.
	touch_attack = false
	touch_step = false
	velocity = toss_way
	move_and_slide()
	sprite.position.y = minf(0.0, -roundf(4.0 * TOSS_HIGH * k * (1.0 - k)))
	_animate()
	if k >= 1.0:
		hurt_until = Game.now() + 160
		Game.shake(2, 160)
		FX.impact(get_parent(), "step-dust", global_position, 0)


func _eased_out() -> Vector2:
	## A foe's body gives way: he can push into it, slower the deeper he is, and it eases him out again (px/s). A solid
	## one wedged him between itself and a wall for good.
	var push := Vector2.ZERO
	for f: Actor in get_tree().get_nodes_in_group("foe"):
		var to := global_position - f.global_position + Vector2(0, (f.box.y - box.y) / 2.0)
		var deep := (box + f.box) / 2.0 - to.abs()
		if not f.dead and deep.x > 0.0 and deep.y > 0.0:
			push += Vector2(0, deep.y if to.y >= 0.0 else -deep.y) if deep.y < deep.x else Vector2(deep.x if to.x >= 0.0 else -deep.x, 0)
	return push * 8.0


func _pace() -> float:
	return 0.4 if Game.now() < netted_until else 1.0


func _start_step(input: Vector2) -> void:
	netted_until = 0
	var s: Dictionary = moves["step"]
	var v := input if input.length() > 0.1 else Vector2.from_angle(dir * PI / 4.0)
	step_vec = v.normalized() * float(s["tiles"]) * Game.TILE / (float(s["ms"]) / 1000.0)
	step_until = Game.now() + int(s["ms"])
	safe_until = maxi(safe_until, Game.now() + int(s["untouchable_ms"]))
	step_charges -= 1
	if step_charges == 1:
		step_recharge_at = Game.now() + int(s["recharge_ms"])
	swing = {}
	queued = false
	dir = dir8(v)
	anim = ""
	play("step")
	FX.vfx(get_parent(), s["trail"], global_position, dir)


func _start_swing(input: Vector2) -> void:
	var t := Game.now()
	queued = false
	combo_i = combo_i + 1 if t - combo_end < int(moves["combo_window_ms"]) and combo_i < 2 else 0
	swing = moves["combo"][combo_i]
	swing_hit = false
	swing_lit = false
	# auto-aim: face the nearest foe within reach (flow.auto_aim_tiles.melee)
	var best := Vector2.ZERO
	var most := float(flow["auto_aim_tiles"]["melee"]) * Game.TILE
	for things in [false, true]:
		var reach := most
		for f: Actor in get_tree().get_nodes_in_group("foe"):
			var to := _toward(f)
			if f.thing == things and not f.dead and to.length() < (most if f.first else reach):
				best = to
				reach = 0.0 if f.first else to.length()
		if best:
			break
	if best:
		dir = dir8(best)
	elif input.length() > 0.1:
		dir = dir8(input)
	anim = ""
	play(_swings(input))
	anim_from -= maxi(int(swing["from_frame"]), lands(swing) - HIT_FRAME) * int(swing["ms"])


static func lands(m: Dictionary) -> int:
	## The drawing that this blow lands with.
	return HIT_FRAME + 1 if m.get("finisher", false) else HIT_FRAME


func _swings(input: Vector2) -> String:
	## His legs go on under a blow.
	return ("run_" if input.length() > 0.1 else "") + String(swing["action"])


func _update_swing(input: Vector2) -> void:
	var ms: int = int(swing["ms"])
	var f := anim_time() / ms
	velocity = input * SPEED * _pace() * float(flow["move_while_attacking"])
	anim = _swings(input)
	if not swing_lit and f >= int(swing["swing"][1]):
		swing_lit = true
		FX.vfx(self, swing["swing"][0], Vector2.ZERO, dir).around(sprite)
	if not swing_hit and f >= lands(swing):
		swing_hit = true
		_land(swing)
	if f >= 8:
		swing = {}
		combo_end = Game.now()
		if combo_i >= 2:
			combo_i = -1
		play("idle")


func _toward(f: Actor, at := global_position) -> Vector2:
	## The way to a foe's body from there, and how far it is; to its middle when he stands right over it.
	var to := f.nearest(at) - at
	return to if to.length() > 6.0 else f.global_position - at


static func sweeps(m: Dictionary, facing: int, to: Vector2) -> bool:
	## This blow, struck that way, gets as far as this.
	return to.length() <= float(m["reach_tiles"]) * Game.TILE + 6 \
		and absf(Vector2.from_angle(facing * PI / 4.0).angle_to(to)) <= deg_to_rad(float(m["arc_deg"]) / 2.0)


func _land(m: Dictionary) -> void:
	swung.emit(m)
	if cuts(m, global_position, dir):
		arts.gains(int(m.get("gauge", 0)))
		stop_until = maxi(stop_until, Game.now() + int(tiers[m["tier"]]["hitstop_ms"]))


func cuts(m: Dictionary, at: Vector2, facing: int) -> bool:
	## A blow of his, struck there (by him, or by his reflection), on every foe that it reaches.
	var hit := false
	var t2: Dictionary = tiers[m["tier"]].duplicate()
	t2["knockback_px"] = float(t2["knockback_px"]) + float(m.get("knockback_tiles", 0)) * Game.TILE * 0.5
	for f in get_tree().get_nodes_in_group("foe"):
		var to := _toward(f, at)
		if f.dead or not sweeps(m, facing, to):
			continue
		f.take_hit(roundi(BASE_DAMAGE * mighty * float(m["damage"])), at, t2, int(m.get("stun_ms", 250)))
		FX.impact(get_parent(), m.get("impact_on_target", "slash-hit"), at + to + Vector2(0, -f.high))
		hit = true
	return hit


func turned(to: int) -> int:
	return sprite.frame + (ROW_OF_DIR8[to] - ROW_OF_DIR8[dir]) * sprite.hframes


func take_hit(damage: int, from: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead or Game.now() < safe_until:
		return                                         # i-frames: ignored, and the timer is not restarted
	super(roundi(damage * harder), from, tier, stun_ms)
	Game.hero_hp = hp
	safe_until = Game.now() + IFRAMES_MS
	hurt_until = Game.now() + 300
	if tier.has("toss_px"):
		toss_from = stop_until
		toss_way = kb_dir * float(tier["toss_px"]) / (TOSS_MS / 1000.0)
		safe_until = toss_from + TOSS_MS + 300
	swing = {}
	queued = false
	if not dead:
		anim = ""
		play("hurt")


func on_death() -> void:
	anim = ""
	play("death")


func _animate() -> void:
	var a: Array = ACTIONS[anim]
	var ms: int = int(swing["ms"]) if not swing.is_empty() and anim.trim_prefix("run_") == swing["action"] else a[2]
	var f := arts.drawing() if arts.at_it() else anim_time() / ms
	if anim == "idle" or anim == "run":
		f = f % int(a[1])
	else:
		if anim == "step":
			f = STEPS.filter(func(until: int) -> bool: return anim_time() >= until).size()
		f = mini(f, int(a[1]) - 1)
	if anim == "hurt" and Game.now() >= hurt_until:
		play("idle")
	set_frame(int(a[0]) * 8 + ROW_OF_DIR8[dir], int(a[3]) + f)


func _iframe_look() -> void:
	## i-frames: a red tint that keeps the outline, on 5 ticks and off 5 (combat-hit-feel, look 4).
	var t := Game.now()
	if t < safe_until and t >= flash_until and t >= step_until:
		var m: ShaderMaterial = sprite.material
		var on := ((safe_until - t) / 83) % 2 == 0
		m.set_shader_parameter("tint", Vector3(240, 46, 46) / 255.0)
		m.set_shader_parameter("keep_outline", true)
		m.set_shader_parameter("amount", 0.45 if on else 0.0)
