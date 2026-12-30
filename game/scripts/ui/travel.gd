class_name Travel
extends CanvasLayer
## The lantern post's fast travel: every area with a post (overworld/areas.json) on the left, the lairs near this one on the right.
## The game waits behind it.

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
	areas = Game.data("overworld/areas.json").duplicate(true)
	for a in areas:                                     # the huge map stands where the cottage stood
		if a["id"] == "mae-house" and not Game.counted:
			a["id"] = "wickhaven"
			a["name"] = "Wickhaven"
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
	var all := Game.view()
	var mid := roundf(all.x / 2.0)
	var top := roundf((all.y - 286.0) / 2.0)             # both columns together are 496 wide, and 286 high
	FX.draw_text(view, "The lantern posts", Vector2(mid - 128, top), GOLD, true)
	var y := top + 22
	for i in areas.size():
		var a: Dictionary = areas[i]
		var r := Rect2(mid - 248, y, 240, 26)
		view.draw_rect(r, Color8(0x3A, 0x2D, 0x54) if a["id"] == here else Color8(0x1E, 0x19, 0x26))
		FX.draw_text(view, a["name"], r.position + Vector2(r.size.x / 2, 6), INK if a["id"] != here else GOLD, true)
		buttons.append([r, a["id"]])
		y += 29
	y = top
	var mine: Array = []
	for a in areas:
		if a["id"] == here:
			mine = a.get("bosses", [])
	if not mine.is_empty():
		FX.draw_text(view, "The lairs nearby", Vector2(mid + 128, y), GOLD, true)
		y += 22
		var bj: Dictionary = Game.data("enemies/bosses.json")
		for b in mine:
			var r := Rect2(mid + 8, y, 240, 26)
			view.draw_rect(r, Color8(0x2E, 0x14, 0x1C))
			FX.draw_text(view, "%d  %s" % [int(bj[b]["chapter"]), bj[b]["name"]], r.position + Vector2(r.size.x / 2, 6), Color8(0xFF, 0xB0, 0x8A), true)
			buttons.append([r, "boss:" + b])
			y += 29
	var stay := Rect2(mid + 8, top + 22 + 29 * (areas.size() - 1), 240, 26)
	FX.draw_text(view, "Stay here", stay.position + Vector2(stay.size.x / 2, 8), DIM, true)
	buttons.append([stay, ""])


func go(id: String) -> void:
	closed.emit()
	queue_free()
	if id.begins_with("boss:"):
		Game.return_area = here if here != "" else "mae-house"
		Game.return_at = Vector2.ZERO
		Game.go("arena", "start", id.substr(5))
	elif id != "" and id != here:
		Game.visit(id, "post", "dither")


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
