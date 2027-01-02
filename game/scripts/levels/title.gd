extends Node2D
## The title screen (camera-and-screen skill): six parallax layers baked by art builders/extras.py, each
## following the drifting view by its own share (sky 0.03 ... ground 1.0) and tiling every 960 px; the far
## layers were hazed toward the sky behind their rows when baked. They stand on the foot of the screen, however
## high it is. Any key or tap begins.

var spawn_name := ""
var layers := []                                      # [sprite, speed]
var view: Control
var started := false


func _ready() -> void:
	var ex: Dictionary = Game.data("extras/extras.json")
	for l in ex["title"]:
		var s := Sprite2D.new()
		s.texture = Game.tex(l["sheet"])
		s.centered = false
		s.region_enabled = true
		s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		add_child(s)
		layers.append([s, float(l["speed"])])
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_text)
	layer.add_child(view)
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(cam)
	cam.make_current()


func _process(_dt: float) -> void:
	var cam_x := Game.now() / 1000.0 * 14.0           # the view drifts east
	var all := Game.view()
	for l in layers:
		l[0].region_rect = Rect2(Vector2(round(cam_x * l[1]), l[0].texture.get_height() - all.y), all)
	view.queue_redraw()


func _draw_text() -> void:
	var all := Game.view()
	var mid := roundf(all.x / 2.0)
	var top := roundf(all.y * 0.2)
	FX.draw_text(view, "Keeper of the Light", Vector2(mid, top), Color8(0xFF, 0xD2, 0x7A), true)
	FX.draw_text(view, "a tale of lanterns and shadows", Vector2(mid, top + 20), Color8(0xE6, 0xDC, 0xC4), true)
	if (Game.now() / 600) % 2 == 0:
		FX.draw_text(view, "Tap to begin", Vector2(mid, all.y - 38), Color8(0xFF, 0xF6, 0xDC), true)
	FX.draw_text(view, "V: CRT look", Vector2(mid, all.y - 19), Color8(0x9A, 0x8F, 0xA8), true)


func _unhandled_input(event: InputEvent) -> void:
	if started:
		return
	if (event is InputEventKey and event.pressed and event.physical_keycode != KEY_V) or (event is InputEventScreenTouch and event.pressed):
		started = true
		Hud.fingers = event is InputEventScreenTouch     # (a click is one, too)
		Game.visit("mae-house", "start")
