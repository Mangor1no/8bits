class_name Travel
extends CanvasLayer
## The lantern post's fast travel: every area with a post (overworld/areas.json). The game waits behind it.

signal closed

const INK := Color8(0xFF, 0xF6, 0xDC)
const DIM := Color8(0x9A, 0x8F, 0xA8)
const GOLD := Color8(0xFF, 0xD2, 0x7A)

var areas: Array
var here := ""
var view: Control
var buttons := []


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	areas = Game.data("overworld/areas.json")
	var bg := ColorRect.new()
	bg.color = Color8(0x12, 0x10, 0x17, 235)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_ui)
	add_child(view)


func _process(_dt: float) -> void:
	view.queue_redraw()


func _draw_ui() -> void:
	buttons.clear()
	FX.draw_text(view, "The lantern posts", Vector2(180, 120), GOLD, true)
	FX.draw_text(view, "Where to?", Vector2(180, 140), DIM, true)
	for i in areas.size():
		var a: Dictionary = areas[i]
		var r := Rect2(60, 180 + i * 40, 240, 30)
		view.draw_rect(r, Color8(0x3A, 0x2D, 0x54) if a["id"] == here else Color8(0x1E, 0x19, 0x26))
		FX.draw_text(view, a["name"], r.position + Vector2(r.size.x / 2, 8), INK if a["id"] != here else GOLD, true)
		buttons.append([r, a["id"]])
	var stay := Rect2(60, 200 + areas.size() * 40, 240, 30)
	FX.draw_text(view, "Stay here", stay.position + Vector2(stay.size.x / 2, 8), DIM, true)
	buttons.append([stay, ""])


func go(id: String) -> void:
	closed.emit()
	queue_free()
	if id != "" and id != here:
		Game.go("overworld", "post", id)


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode in [KEY_ESCAPE, KEY_T]:
		go("")
	elif event is InputEventKey and event.pressed and not event.echo and event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9:
		var i: int = event.physical_keycode - KEY_1
		if i < areas.size():
			go(areas[i]["id"])
	elif event is InputEventScreenTouch and event.pressed:
		for b in buttons:
			if b[0].has_point(event.position):
				go(b[1])
				return
