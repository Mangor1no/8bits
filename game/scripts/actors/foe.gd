class_name Foe
extends Actor
## A shadow from art/sprites/enemies/shadows.json: chases the hero, winds up and strikes, reels when hit,
## and dies in the style the art re-process baked for it (enemy-deaths skill): upright shades and beasts
## are knocked down and blink out, everything else dissolves from the hit point in an ember edge.

const DEFAULT := {"hp": 40, "speed": 40.0, "damage": 8, "reach": 20.0, "cooldown": 1200}
const STATS := {
	"murk-slime": {"hp": 30, "speed": 24.0}, "cinder-slime": {"hp": 30, "speed": 24.0}, "ink-slime": {"hp": 30, "speed": 24.0},
	"shadow-crow": {"hp": 24, "speed": 54.0}, "ice-bat": {"hp": 24, "speed": 54.0}, "ink-moth": {"hp": 22, "speed": 50.0},
}

const AT_ONCE := 3                                     # so many of a camp go for him; the others wait round him
const ROOM := 10.0                                     # px between two of them
const FAR_OFF := 130.0                                 # px: from there they come running,
const NEAR := 88.0                                     # and so near they wait for their turn
const LOOKS := 100                                     # ms: so often it looks for its way as long as something stands in it,
const AHEAD := 9.0                                     # and so far ahead (px)

var kind := "murk-slime"
var info: Dictionary
var stats: Dictionary
var next_attack := 0
var striking := false
var struck := false
var base_sheet: Texture2D
var death_anim := "death"
var rest_anim := "idle"
## Roaming (the overworld): 0 = always hunts the hero (the arena). Otherwise it idles and wanders near home,
## hunts once he comes within `aggro` px, and goes home past `leash` px.
var aggro := 0.0
var leash := 170.0
var home := Vector2.ZERO
var wander_to := Vector2.ZERO
var next_wander := 0
## What it does in its camp as long as nobody disturbs it ("doing" of a hunting ground, art/src/maps/camps.py): "guard" and "fire" stand and look one way ("face", degrees),
## "sleep" does, too, and notices little, "walk" goes to and fro between there and "to", and "roam" strays. A crow that sits ("sit") or sleeps does it so high "up" over the ground, and so
## far "off" to the side: in a nest, on a branch, on a sack.
var duty := {}
var heart := Vector2.INF                               # the middle of its camp: so far as `leash` from there it goes after him,
var roused := false                                    # and somebody has woken it: it needn't see him any more
var comes := false                                     # it comes out of its den just now
var round_ := 1.0                                      # which way it goes round him
var stops := WALLS | FOES                              # what stops it. In a camp only the walls: two who meet along one would stand there for good; there they step aside (`_apart`)
var girth := 8.0                                       # so much room it takes (px round it)
var off := 0.0                                         # so far it turns off now, because something stands in its way,
var next_look := 0                                     # and when it looks again whether that is still there
var between := false                                   # something stands between it and him,
var next_sees := 0                                     # and when it looks for that again
var slept := -INF                                      # when it was last asleep,
var calm := -INF                                       # and when it last had nobody to hunt
var sat := -INF                                        # when it was last on its perch, or on its way up there
var shades: Array = []                                 # the shadow of a long body: from the side, across, from ahead
var lift := Vector2(0, -8)                             # so far over the ground one is that flies
var lure: Arts.Bell                                    # Lio's bell of light has called it: it goes for that, and leaves him alone


static func of(what: String) -> Foe:
	## One of that kind: the shadow folk fight in their own way (Folk).
	var f: Foe = Folk.new() if Game.data("enemies/shadows.json")[what].has("fight") else Foe.new()
	f.kind = what
	return f


func _ready() -> void:
	add_to_group("foe")
	info = Game.data("enemies/shadows.json")[kind]
	stats = DEFAULT.duplicate()
	stats.merge(STATS.get(kind, {}), true)
	rest_anim = "idle" if info["anims"].has("idle") else "fly"
	home = position
	wander_to = position
	round_ = [-1.0, 1.0].pick_random()
	if aggro > 0.0:
		add_to_group("pack")
		stops = WALLS
	max_hp = stats["hp"]
	hp = max_hp
	var cell := int(info["cell"])
	base_sheet = Game.tex(info["sheet"])
	make_sprite(base_sheet, Vector2i(cell, cell), Vector2i(int(info["anchor"][0]), int(info["anchor"][1])), Vector2i(17, 5))
	death_anim = "knockdown" if info["anims"].has("knockdown") else "dissolve" if info["anims"].has("dissolve") else "death"
	add_box(Vector2(12, 6), FOES)
	collision_mask = stops
	dir = 2
	next_attack = Game.now() + 800
	play(rest_anim)
	if info.get("fight", {}).has("shade"):
		var l := float(info["fight"]["shade"][0])
		var w := float(info["fight"]["shade"][1])
		for a in [0.0, PI / 4.0, PI / 2.0]:
			shades.append(Actor.blob(2 * roundi(Vector2(l * cos(a), w * sin(a)).length()) + 1, 2 * roundi(0.35 * Vector2(w * cos(a), l * sin(a)).length() + 0.6) + 1))
	if rest_anim == "fly":                             # a flier hovers ~10 px up: its shadow 30% smaller, 35% lighter at 20 px
		var q := 10.0 / 20.0
		shadow.texture = Actor.blob(roundi(17 * (1.0 - 0.3 * q)), 4, 1.0 - 0.35 * q)


func _move_anim() -> String:
	for a in ["run", "walk", "fly"]:
		if info["anims"].has(a):
			return a
	return rest_anim


func _physics_process(_dt: float) -> void:
	update_hit_reactions()                             # before the freeze stops it: the white flash is shorter than that
	if frozen():
		return
	var t := Game.now()
	var a: Array = info["anims"][anim]
	if dead:
		var length := int(a[1]) * int(a[2])
		var gone_at := 1040 if anim == "knockdown" else length + 120
		if anim_time() > gone_at:
			died.emit()
			queue_free()
			return
		_frame(a, false)
		# knocked down: lie still, then blink out (4 ticks off, 4 on, from 0.6 s)
		sprite.visible = not (anim == "knockdown" and anim_time() > 600 and (anim_time() / 67) % 2 == 0)
		return
	var hero := get_tree().get_first_node_in_group("hero") as Hero
	if anim == "hurt" and t >= stun_until:
		play(rest_anim)
	var hunting := hero != null and not hero.dead and (aggro <= 0.0 or
		((roused or hero.global_position.distance_to(global_position) < aggro) and not led_astray()))
	if anim == "hurt":
		velocity = Vector2.ZERO
	elif hero == null or hero.dead or (not hunting and not striking):
		_roam(t)
	elif lured():
		striking = false
		_heeds()
	elif striking:
		velocity = Vector2.ZERO
		var hit_at := int(a[1]) / 2
		if not struck and anim_time() / int(a[2]) >= hit_at:
			struck = true
			var to := hero.global_position - global_position
			if to.length() <= stats["reach"] + 4 and absf(Vector2.from_angle(dir * PI / 4.0).angle_to(to)) < deg_to_rad(70):
				hero.take_hit(stats["damage"], global_position, {"flash_frames": 2, "knockback_px": 6, "hitstop_ms": 60, "shake_px": 2, "shake_ms": 120}, 0)
		if anim_time() >= int(a[1]) * int(a[2]):
			striking = false
			next_attack = t + int(stats["cooldown"])
			play(rest_anim)
	else:
		var to := hero.global_position - global_position
		var looked := dir
		dir = dir8(to)
		if aggro > 0.0 and to.length() < NEAR and off == 0.0 and not _turn_is_mine(to) and not _behind(to):           # not its turn: round him, at a distance
			var goal := hero.global_position + (-to).normalized().rotated(round_ * 0.38) * Vector2(1, 0.8) * 62.0
			velocity = (goal - global_position).limit_length(1.0) * float(stats["speed"]) * 0.8
			if t >= next_look and _wall() != Vector2.ZERO:           # (there it turns back)
				next_look = t + 600
				round_ = -round_
			dir = dir8(velocity)
			play(_move_anim())
		elif to.length() <= stats["reach"] and t >= next_attack and lift.y > -16.0:
			striking = true
			struck = false
			anim = ""
			play("attack")
			velocity = Vector2.ZERO
		elif to.length() > stats["reach"] - 4:
			velocity = _past(to.normalized() * float(stats["speed"]) * (1.7 if aggro > 0.0 and to.length() > FAR_OFF else 1.0), to)
			if off != 0.0:                             # it looks where it goes, and turns only when that is clearly another way
				dir = looked if absf(angle_difference(looked * PI / 4.0, velocity.angle())) < 0.65 else dir8(velocity)
			play(_move_anim())
		else:
			velocity = Vector2.ZERO
			play(rest_anim)
		if aggro > 0.0 and rest_anim != "fly" and not striking:
			velocity += _apart(hero)
	move_and_slide()
	_frame(info["anims"][anim], anim == rest_anim or anim == _move_anim() or anim in ["sit", "nap"])
	if rest_anim == "fly":
		_hover(_dt, hero)


func _past(way: Vector2, to: Vector2) -> Vector2:
	## The way it goes to what lies so far off: straight, or, with a house, a den or a bush in between, along that, always on round the same side, until the straight way is free.
	var wall := _wall() if off == 0.0 else Vector2.ZERO
	if off == 0.0 and wall == Vector2.ZERO:
		return way
	if Game.now() >= next_look:
		next_look = Game.now() + LOOKS
		var ahead := way.normalized() * AHEAD
		if not test_move(global_transform, ahead):
			off = 0.0
		else:
			var side := signf(off) if off != 0.0 else _shorter(to, wall)
			off = -side * 0.3                          # shut in there: then back the other way
			for i in 20:                               # (first with room before it, then through a gap. To get past the corner of a wide house that isn't deep it must nearly turn its back on him)
				var turn := side * (i % 10 + 1) * 0.3
				if not test_move(global_transform, ahead.rotated(turn) * (1.0 if i < 10 else 0.3)):
					off = turn
					break
	return way.rotated(off)


func _wall() -> Vector2:
	## Which way is out from what stands there, if it has just walked against something.
	for i in get_slide_collision_count():
		if get_slide_collision(i).get_collider() is StaticBody2D:
			return get_slide_collision(i).get_normal()
	return Vector2.ZERO


func _behind(to: Vector2) -> bool:
	## Does something that stops it stand between them? (A house may be so shallow that it is near him before it has walked against the wall.)
	if Game.now() >= next_sees:
		next_sees = Game.now() + LOOKS
		between = test_move(global_transform, to * 0.8)
	return between


func _apart(hero: Hero) -> Vector2:
	## No two of them stand on one spot, nor on him. (Those in the air are in nobody's way.)
	var away := Vector2.ZERO
	for f: Foe in get_tree().get_nodes_in_group("pack" if aggro > 0.0 else "horde"):
		var d := (global_position - f.global_position) / Vector2(1, Boss.Marker.FLAT_RING)
		if f != self and not f.dead and f.rest_anim != "fly" and d.length() < girth + f.girth + ROOM:
			away += d.normalized() if d.length() > 0.5 else Vector2.RIGHT.rotated(get_index())
	if hero and not hero.dead:
		var d := (global_position - hero.global_position) / Vector2(1, Boss.Marker.FLAT_RING)
		if d.length() < 12.0:
			away += d.normalized() if d.length() > 0.5 else Vector2.RIGHT
	return away * Vector2(1, Boss.Marker.FLAT_RING) * (45.0 if off == 0.0 else 15.0)          # (along a wall they go past each other)


func _shorter(to: Vector2, wall: Vector2) -> float:
	## Round which side it is there sooner: it feels along the wall as far as the corner, this way and that way, and looks from there.
	var least := INF
	var side := round_
	for along: Vector2 in [wall.rotated(PI / 2.0), wall.rotated(-PI / 2.0)]:
		var at := global_transform.translated(wall * 2.0)
		var far := 0.0
		var met := KinematicCollision2D.new()
		while far < 180.0:
			var end := test_move(at, along * 12.0, met)
			var step := met.get_travel().length() if end else 12.0
			at = at.translated(along * step)
			far += step
			if not test_move(at, -wall * 22.0):        # the corner
				at = at.translated(-wall * 22.0)
				var rest := global_position + to - at.origin
				far += rest.length() + (300.0 if test_move(at, rest.limit_length(40.0)) else 0.0)
				if far < least:
					least = far
					side = 1.0 if to.cross(along) >= 0.0 else -1.0
				break
			if end:                                    # no way on there
				break
	return side


func round_foot() -> void:
	super()
	if rest_anim == "fly":
		collision_mask = FOES                          # over the trees, the rocks and the water


func _perch() -> Vector2:
	return Vector2(duty.get("off", 0), -float(duty.get("up", 8)))


func perched() -> bool:
	return Game.now() - sat < 80 and lift == _perch()


func _hover(dt: float, hero: Hero) -> void:
	## Up to its perch and down again it beats its wings; there it sits still, out of a sword's reach. In the air it is over all that stands about, but for Lio right before it.
	lift = lift.move_toward(_perch() if Game.now() - sat < 80 else Vector2(0, -8), dt * 90.0)
	var on := perched()
	sprite.position = (lift - Vector2(0, 0.0 if on else 2.0 * sin(Game.now() / 300.0))).round()
	if aggro <= 0.0:
		return
	shadow.visible = not on
	var before := hero != null and hero.global_position.y > global_position.y and hero.global_position.y < global_position.y + 40.0 and absf(hero.global_position.x - global_position.x) < 26.0
	sprite.z_index = 0 if on or before else 1
	if is_in_group("foe") == (lift.y < -24.0):
		if lift.y < -24.0:
			remove_from_group("foe")
		else:
			add_to_group("foe")


func lured() -> bool:
	return is_instance_valid(lure) and lure.calls()


func _heeds() -> void:
	## To the bell, and there it strikes at it, every one in its own time.
	var to := lure.global_position - global_position
	dir = dir8(to)
	if to.length() > girth + 16.0:
		velocity = _past(to.normalized() * float(stats["speed"]), to)
		play(_move_anim())
		return
	velocity = Vector2.ZERO
	var t := (Game.now() + get_index() * 370) % 2200
	var blow := _blow()
	if blow != "" and t < int(info["anims"][blow][1]) * int(info["anims"][blow][2]):
		play(blow)
		if anim_time() >= int(info["anims"][blow][1]) * int(info["anims"][blow][2]) / 2:
			lure.struck()
	else:
		play(rest_anim)


func _blow() -> String:
	## What it strikes with, if it has such drawings.
	if info["anims"].has("attack"):
		return "attack"
	for a: String in info["anims"]:
		if a.ends_with("_windup"):
			return a.trim_suffix("_windup")
	return ""


func led_astray() -> bool:
	## Did he lead it too far away?
	return (home if heart == Vector2.INF else heart).distance_to(global_position) > leash


func busy() -> bool:
	return striking


func _turn_is_mine(to: Vector2) -> bool:
	var nearer := 0
	for f: Foe in get_tree().get_nodes_in_group("pack"):
		if f != self and f.hunts() and (f.busy() or f.global_position.distance_to(global_position + to) < to.length()):
			nearer += 1
	return nearer < AT_ONCE


func _roam(t: int) -> void:
	## Whatever its duty is; or idle a while, then amble to a nearby spot. Head home if he led it too far.
	calm = t
	var does: String = duty.get("do", "roam")
	if home.distance_to(global_position) > leash * 0.8 or does in ["guard", "fire", "sleep", "sit"]:
		wander_to = home
	elif does == "walk":
		if t >= next_wander and (wander_to.distance_to(global_position) <= 3.0 or is_on_wall()):
			var there := Vector2(duty["to"][0], duty["to"][1])
			wander_to = home if wander_to == there else there
			next_wander = t + 1800
	elif t >= next_wander:
		wander_to = home + Vector2(randf_range(-40, 40), randf_range(-30, 30))
		next_wander = t + randi_range(2200, 4200)
	var to := wander_to - global_position
	if to.length() > 3 and not (does == "walk" and t < next_wander - 600):
		dir = dir8(to)
		velocity = to.normalized() * float(stats["speed"]) * 0.45
		if does != "walk":                             # (who walks to and fro turns round there)
			velocity = _past(velocity, to)
		play(_move_anim())
		return
	velocity = Vector2.ZERO
	var rests := rest_anim
	if duty.has("up"):
		sat = t
		if perched():
			rests = "nap" if does == "sleep" else "sit"
	if anim != rests:
		play(rests)
		if rests != rest_anim:
			anim_from -= randi() % 1560                # each in its own time
	if duty.has("face") and does != "roam":
		var looks: int = [0, 0, -1, 0, 0, 1][t / 1700 % 6] if does == "guard" else 0             # a guard looks about him
		dir = posmod(roundi(float(duty["face"]) / 45.0) + looks, 8)
	if does == "sleep" and (perched() or not duty.has("up")):
		slept = t


func asleep() -> bool:
	return Game.now() - slept < 80


func hunts() -> bool:
	return not dead and Game.now() - calm > 80


func _frame(a: Array, loop: bool) -> void:
	## An animation may live on its own sheet (the baked deaths): a 4th entry, the sheet's path.
	var tex: Texture2D = Game.tex(a[3]) if a.size() > 3 else base_sheet
	if sprite.texture != tex:
		sprite.texture = tex
		sprite.hframes = tex.get_width() / int(info["cell"])
		sprite.vframes = tex.get_height() / int(info["cell"])
	var f := anim_time() / int(a[2])
	f = f % int(a[1]) if loop else mini(f, int(a[1]) - 1)
	set_frame(int(a[0]) + dir, f)
	if not shades.is_empty() and shadow:
		shadow.texture = shades[[0, 1, 2, 1][dir % 4]]


func on_hit() -> void:
	striking = false
	anim = ""
	play("hurt")


func on_death() -> void:
	anim = ""
	play(death_anim)
	if shadow:
		shadow.visible = false
