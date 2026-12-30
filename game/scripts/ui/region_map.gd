class_name RegionMap
extends CanvasLayer
## A huge map as a whole (its map.png, 512 px wide): the hunting grounds with their level, the lairs, the lantern posts and Lio. Opened
## at a lantern post it also takes him to another one, lets him rest until the next time of the day, and leads to the other lands.
## The game waits behind it.

signal closed

const INK := Color8(0xFF, 0xF6, 0xDC)
const GOLD := Color8(0xFF, 0xD2, 0x7A)
const DARK := Color8(0x2B, 0x22, 0x30)

var region: Region
var at_post := false
var picture: Texture2D
var view: Control
var buttons := []
var told := ""
var per := 10.0                                        # px of the land to one of the picture


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	picture = Game.tex("overworld/%s/map.png" % region.area_id)
	per = region.d["size"][0] / float(picture.get_width())
	told = "Tap a lantern post to go there" if at_post else "The numbers are the levels of the hunting grounds"
	var bg := ColorRect.new()
	bg.color = Color8(0x12, 0x10, 0x17, 235)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_map)
	add_child(view)


func _process(_dt: float) -> void:
	view.queue_redraw()


func corner() -> Vector2:
	return ((Game.view() - picture.get_size()) / 2.0).round() - Vector2(0, 2)


func _dot(at: Vector2, r: int, c: Color) -> void:
	view.draw_rect(Rect2(at - Vector2(r + 1, r + 1), Vector2(r * 2 + 3, r * 2 + 3)), DARK)
	view.draw_rect(Rect2(at - Vector2(r, r), Vector2(r * 2 + 1, r * 2 + 1)), c)


func _draw_map() -> void:
	buttons.clear()
	var o := corner()
	view.draw_texture(picture, o)
	for g in region.grounds:
		FX.draw_text(view, str(g["level"]), o + (g["at"] / per).round() + Vector2(0, -8), INK if g["level"] <= Game.purse.level + 2 else Color8(0xFF, 0x8A, 0x7A), true)
	for l in region.d["lairs"]:
		_dot(o + (Vector2(l["at"][0], l["at"][1]) / per).round(), 3, Color8(0xE8, 0x4A, 0x4A))
	for p in region.d["posts"]:
		var at := o + (Vector2(p[0], p[1]) / per).round()
		_dot(at, 3 if at_post else 2, GOLD)
		if at_post:
			buttons.append([Rect2(at - Vector2(11, 11), Vector2(22, 22)), Vector2(p[0], p[1])])
	if (Game.now() / 300) % 3 != 0:
		_dot(o + (region.hero.global_position / per).round(), 2, Color.WHITE)
	var mid := roundf(Game.view().x / 2.0)
	FX.draw_text(view, told, Vector2(mid, maxf(4.0, o.y - 18)), GOLD, true)
	var foot := minf(o.y + picture.get_height() + 7, Game.view().y - 26)
	var what := [["Close", "close"]]
	if at_post:
		what = [["Rest until %s" % ["the afternoon", "the night", "the morning"][Region.hour_of(Region.went)], "rest"], ["Other lands", "lands"], ["Close", "close"]]
	var wide: Array = what.map(func(w): return FX.text_width(w[0]) + 20)
	var x: float = mid - roundf((wide.reduce(func(a, b): return a + b) + 8 * (what.size() - 1)) / 2.0)
	for i in what.size():
		var w: Array = what[i]
		var r := Rect2(x, foot, wide[i], 20)
		view.draw_rect(r.grow(1), DARK)
		view.draw_rect(r, Color8(0x3A, 0x2D, 0x54))
		FX.draw_text(view, w[0], r.position + Vector2(roundf(wide[i] / 2.0), 3), INK, true)
		buttons.push_front([r, w[1]])
		x += wide[i] + 8


func do(what: Variant) -> void:
	closed.emit()
	queue_free()
	if what is Vector2:
		region.hero.position = what + Vector2(0, 26)
		region.camera.pos = region.hero.position
		region.camera.goal = region.camera.pos
		region.camera.last = region.camera.pos
		region.camera._apply()
		region.first = true                              # all that is there, at once
		region._stream()
		region.first = false
	elif what == "rest":
		region.rest()
	elif what == "lands":
		region.hud.open_travel(region.area_id)


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode in [KEY_ESCAPE, KEY_M, KEY_T]:
			do("close")
		elif at_post and event.physical_keycode == KEY_R:
			do("rest")
	elif event is InputEventScreenTouch and event.pressed:
		for b in buttons:
			if b[0].has_point(event.position):
				do(b[1])
				return
