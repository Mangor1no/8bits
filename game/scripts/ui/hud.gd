class_name Hud
extends CanvasLayer
## The screen lies on its side: Lio's HP bar with a damage trail (hud-ui skill) top left, Bag and Cast top right, the boss's bar
## at the foot between the thumbs. Touch controls: a joystick wherever the left half is touched, Attack and Step under the right
## thumb. Keyboard works too (WASD/arrows, J/Space, K/Shift). Everything is placed from the view's own size (Game.view_of).

const OUTLINE := Color8(0x2B, 0x22, 0x30)
const EMPTY := Color8(58, 28, 40)
const FILL := Color8(228, 52, 60)
const TRAIL := Color8(255, 236, 186)
const ATTACK := Vector2(-50, -52)                      # from the lower right corner of the room
const STEP := Vector2(-98, -27)
const ATTACK_R := 24.0
const STEP_R := 16.0
const STICK_R := 26.0
const BAR := 240                                       # the boss's bar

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


func room() -> Rect2:
	## The view, less what a phone's notch and round corners take of it: as much on either side, so that the middle stays the middle.
	var all := Rect2(Vector2.ZERO, Game.view())
	if not (OS.has_feature("ios") or OS.has_feature("android")):
		return all
	var win := Vector2(DisplayServer.window_get_size())
	var less := lost(win, Rect2(DisplayServer.get_display_safe_area()), all.size.x)
	return all.grow_individual(-less, 0, -less, 0)


static func lost(win: Vector2, safe: Rect2, wide: float) -> float:
	## So much of it at either side: what the dark beside the picture leaves of that.
	var k := Game.pixel(win)
	return maxf(0.0, notch(win, safe) - (win.x - wide * k) / 2.0) / k


static func notch(win: Vector2, safe: Rect2) -> float:
	return clampf(maxf(safe.position.x, win.x - safe.end.x), 0.0, win.x / 8.0)


func attack_at() -> Vector2:
	return room().end + ATTACK


func step_at() -> Vector2:
	return room().end + STEP


func cast_button() -> Rect2:
	return Rect2(room().end.x - 50, 0, 50, 22)


func bag_button() -> Rect2:
	return Rect2(room().end.x - 92, 0, 40, 22)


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
	var all := room()
	var mid := roundf(all.get_center().x)
	var at := all.position + Vector2(6, 6)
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
		FX.draw_text(view, title, Vector2(mid, 26), Color8(0xFF, 0xD2, 0x7A), true)
	_boss_bar(Vector2(mid, all.end.y))
	# step charges
	for i in 2:
		view.draw_rect(Rect2(at + Vector2(i * 5, 9), Vector2(3, 3)), Color8(120, 200, 255) if i < hero.step_charges else EMPTY)
	FX.draw_text(view, "Cast", Vector2(cast_button().get_center().x, 4), Color8(0xFF, 0xD2, 0x7A), true)
	FX.draw_text(view, "Bag", Vector2(bag_button().get_center().x, 4), Color8(0xFF, 0xD2, 0x7A), true)
	# touch controls
	_button(attack_at(), ATTACK_R, Color8(0xFF, 0xB2, 0x38))
	_button(step_at(), STEP_R, Color8(0x78, 0xC8, 0xFF))
	if stick_id >= 0:
		view.draw_circle(stick_origin, STICK_R, Color(1, 1, 1, 0.12))
		view.draw_circle(stick_at, 10, Color(1, 1, 1, 0.35))


func _boss_bar(foot: Vector2) -> void:
	## The boss's name and HP at the foot of the screen: the same damage trail (hud-ui), red.
	if not is_instance_valid(boss) or boss.dead:
		return
	var f: float = float(boss.hp) / boss.max_hp
	if boss_hp >= 0 and boss.hp < boss_hp:
		boss_from = maxf(boss_trail, f)
		boss_hit_at = Game.now()
	boss_hp = boss.hp
	var u := clampf((Game.now() - boss_hit_at - 200) / 250.0, 0.0, 1.0)
	boss_trail = maxf(lerpf(boss_from, f, u * u * (3.0 - 2.0 * u)), f)
	var r := Rect2(foot + Vector2(-BAR / 2 - 1, -10), Vector2(BAR + 2, 6))
	FX.draw_text(view, boss.title, foot + Vector2(0, -26), Color8(0xFF, 0xD2, 0x7A), true)
	view.draw_rect(r, OUTLINE)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(BAR, 4)), EMPTY)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(BAR * boss_trail), 4)), TRAIL)
	view.draw_rect(Rect2(r.position + Vector2.ONE, Vector2(roundi(BAR * f), 4)), Color8(0xB0, 0x28, 0x1C))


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
		if event.pressed and bag_button().has_point(p):
			open_bag()
			get_viewport().set_input_as_handled()
			return
		if event.pressed and cast_button().has_point(p):
			open_showcase()
			get_viewport().set_input_as_handled()
			return
		if event.pressed:
			var a := p.distance_to(attack_at()) - ATTACK_R
			var s := p.distance_to(step_at()) - STEP_R
			if minf(a, s) < 8:                            # (a thumb is broad: between the two, the nearer one)
				hero.touch_attack = a <= s or hero.touch_attack
				hero.touch_step = s < a or hero.touch_step
			elif p.x < Game.view().x * 0.5 and stick_id < 0:
				stick_id = event.index
				stick_origin = p
				stick_at = p
		elif event.index == stick_id:
			stick_id = -1
			hero.touch_move = Vector2.ZERO
	elif event is InputEventScreenDrag and event.index == stick_id:
		var d: Vector2 = event.position - stick_origin
		stick_at = stick_origin + d.limit_length(STICK_R)
		hero.touch_move = (d / STICK_R).limit_length(1.0) if d.length() > 4 else Vector2.ZERO
