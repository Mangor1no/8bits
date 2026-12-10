class_name Hud
extends CanvasLayer
## HP bar with a damage trail (hud-ui skill) and touch controls: a joystick wherever the left half is
## touched, Attack and Step buttons bottom right. Keyboard works too (WASD/arrows, J/Space, K/Shift).

const OUTLINE := Color8(0x2B, 0x22, 0x30)
const EMPTY := Color8(58, 28, 40)
const FILL := Color8(228, 52, 60)
const TRAIL := Color8(255, 236, 186)
const ATTACK_AT := Vector2(306, 560)
const STEP_AT := Vector2(258, 604)
const CAST_BUTTON := Rect2(310, 0, 50, 22)
const BAG_BUTTON := Rect2(268, 0, 40, 22)

var hero: Hero
var view: Control
var shown := 1.0
var trail := 1.0
var trail_from := 1.0
var hit_at := -10000
var last_hp := -1
var stick_id := -1
var stick_origin := Vector2.ZERO
var stick_at := Vector2.ZERO
var title := ""
var title_at := 0
var boss: Boss
var boss_trail := 1.0
var boss_from := 1.0
var boss_hit_at := -10000
var boss_hp := -1


func _ready() -> void:
	layer = 10
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_hud)
	add_child(view)


func _process(_dt: float) -> void:
	if not is_instance_valid(hero):
		return
	var f := float(hero.hp) / hero.max_hp
	if last_hp >= 0 and hero.hp < last_hp:
		trail_from = maxf(trail, shown)
		hit_at = Game.now()
	last_hp = hero.hp
	shown = f
	# the trail holds 0.2 s, then catches up over 0.25 s
	var u := clampf((Game.now() - hit_at - 200) / 250.0, 0.0, 1.0)
	trail = maxf(lerpf(trail_from, shown, u * u * (3.0 - 2.0 * u)), shown)
	view.queue_redraw()


func _draw_hud() -> void:
	if not is_instance_valid(hero):
		return
	var at := Vector2(6, 6)
	var w := 80
	var shake := Vector2.ZERO
	var since := Game.now() - hit_at
	if since < 300:
		shake.x = round(2.0 * pow(1.0 - since / 300.0, 1.5) * cos(since / 1000.0 * TAU * 12.0))
	var r := Rect2(at + shake, Vector2(w + 2, 6))
	view.draw_rect(r, OUTLINE)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(w, 4)), EMPTY)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(w * trail), 4)), TRAIL)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(w * shown), 4)), Color.WHITE if since < 70 else FILL)
	FX.draw_text(view, str(hero.hp), at + Vector2(w + 7, -4), Color8(0xFF, 0xF6, 0xDC))
	# the area's name when he arrives: 2.2 s, then it blinks out
	var k := Game.now() - title_at
	if title != "" and k >= 0 and k < 2200 and not (k > 1900 and (k / 80) % 2 == 1):
		FX.draw_text(view, title, Vector2(180, 30), Color8(0xFF, 0xD2, 0x7A), true)
	_boss_bar()
	# step charges
	for i in 2:
		view.draw_rect(Rect2(at + Vector2(i * 5, 9), Vector2(3, 3)), Color8(120, 200, 255) if i < hero.step_charges else EMPTY)
	FX.draw_text(view, "Cast", Vector2(335, 4), Color8(0xFF, 0xD2, 0x7A), true)
	FX.draw_text(view, "Bag", Vector2(288, 4), Color8(0xFF, 0xD2, 0x7A), true)
	# touch controls
	_button(ATTACK_AT, 20, Color8(0xFF, 0xB2, 0x38))
	_button(STEP_AT, 13, Color8(0x78, 0xC8, 0xFF))
	if stick_id >= 0:
		view.draw_circle(stick_origin, 22, Color(1, 1, 1, 0.12))
		view.draw_circle(stick_at, 9, Color(1, 1, 1, 0.35))


func _boss_bar() -> void:
	## The boss's name and HP under Lio's: the same damage trail (hud-ui), red, 300 px.
	if not is_instance_valid(boss) or boss.dead:
		return
	var f: float = float(boss.hp) / boss.max_hp
	if boss_hp >= 0 and boss.hp < boss_hp:
		boss_from = maxf(boss_trail, f)
		boss_hit_at = Game.now()
	boss_hp = boss.hp
	var u := clampf((Game.now() - boss_hit_at - 200) / 250.0, 0.0, 1.0)
	boss_trail = maxf(lerpf(boss_from, f, u * u * (3.0 - 2.0 * u)), f)
	var r := Rect2(30, 66, 300, 6)
	FX.draw_text(view, boss.title, Vector2(180, 48), Color8(0xFF, 0xD2, 0x7A), true)
	view.draw_rect(r, OUTLINE)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(298, 4)), EMPTY)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(298 * boss_trail), 4)), TRAIL)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(298 * f), 4)), Color8(0xB0, 0x28, 0x1C))


func show_title(text: String, delay_ms := 0) -> void:
	title = text
	title_at = Game.now() + delay_ms


func _button(c: Vector2, r: float, col: Color) -> void:
	view.draw_circle(c, r + 1, OUTLINE)
	view.draw_circle(c, r, Color(col, 0.55))


func open_showcase() -> void:
	## Everyone in the game (ui/showcase.gd); the game waits behind it.
	if get_tree().paused:
		return
	var s := Showcase.new()
	get_tree().paused = true
	s.closed.connect(func(): get_tree().paused = false)
	get_tree().root.add_child(s)


func open_bag(reveal := false) -> void:
	## The bag (ui/bag.gd). With reveal, everything not yet in it is added and lands one by one.
	if get_tree().paused:
		return
	var b := Bag.new()
	var all: Array = Game.data("extras/extras.json")["ui"]["items"]
	if reveal:
		b.reveal_from = Game.bag.size()
		for i in all.size():
			if not i in Game.bag:
				Game.bag.append(i)
	b.items = Game.bag.duplicate()
	get_tree().paused = true
	b.closed.connect(func(): get_tree().paused = false)
	get_tree().root.add_child(b)


func open_travel(here := "") -> void:
	## The lantern posts' fast travel (ui/travel.gd); the game waits behind it.
	if get_tree().paused:
		return
	var t := Travel.new()
	t.here = here
	get_tree().paused = true
	t.closed.connect(func(): get_tree().paused = false)
	get_tree().root.add_child(t)


func _input(event: InputEvent) -> void:
	if not is_instance_valid(hero):
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_C:
		open_showcase()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_B:
		open_bag()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_T:
		var here = get_parent().get("area_id")
		open_travel(here if here != null else "")
		get_viewport().set_input_as_handled()
		return
	if event is InputEventScreenTouch:
		var p: Vector2 = event.position
		if event.pressed and BAG_BUTTON.has_point(p):
			open_bag()
			get_viewport().set_input_as_handled()
			return
		if event.pressed and CAST_BUTTON.has_point(p):
			open_showcase()
			get_viewport().set_input_as_handled()
			return
		if event.pressed:
			if p.distance_to(ATTACK_AT) < 26:
				hero.touch_attack = true
			elif p.distance_to(STEP_AT) < 20:
				hero.touch_step = true
			elif p.x < 220 and stick_id < 0:
				stick_id = event.index
				stick_origin = p
				stick_at = p
		elif event.index == stick_id:
			stick_id = -1
			hero.touch_move = Vector2.ZERO
	elif event is InputEventScreenDrag and event.index == stick_id:
		var d: Vector2 = event.position - stick_origin
		stick_at = stick_origin + d.limit_length(22)
		hero.touch_move = (d / 22.0).limit_length(1.0) if d.length() > 4 else Vector2.ZERO
