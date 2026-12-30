class_name Bag
extends CanvasLayer
## The bag (hud-ui skill): a nine-slice window (16 px border; corners fixed, edges and middle tiled, never
## scaled), a 5 x 3 grid of 34 px slots bordered in their item's rarity, with a light notch for anything above
## common. Opened from the chest it plays the loot reveal: the window rises 6 px, then each item lands 150 ms
## after the last: its border takes the rarity colour on that frame, the icon drops from 3 px with a 1 px
## overshoot, and sparkles and rings by rarity (legendary flashes white for two frames). Potions slosh
## (procedural-animation): their liquid leans and bobs on springs driven by how the window moves.

signal closed

const W := 222
const H := 172
const INK := Color8(0xFF, 0xF6, 0xDC)
const OUTLINE := Color8(0x2B, 0x22, 0x30)

var ex: Dictionary
var frame: Texture2D
var icons: Texture2D
var plate: Texture2D                                 # held here: a texture loaded inside a draw call is freed before it renders
var button: Texture2D
var items: Array = []                                # indices into ex.ui.items
var reveal_from := -1                                # items at or after this index land one by one
var opened_at := 0
var view: Control
var potions := {}                                    # slot -> Potion
var sparks := []                                     # [pos, born]
var buttons := []


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	ex = Game.data("extras/extras.json")["ui"]
	frame = Game.tex(ex["frame"])
	icons = Game.tex(ex["icons"])
	plate = Game.tex(ex["plate"])
	button = Game.tex(ex["button"])
	opened_at = Game.now()
	var bg := ColorRect.new()
	bg.color = Color8(0x12, 0x10, 0x17, 200)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_bag)
	add_child(view)
	for n in items.size():
		var it: Dictionary = ex["items"][items[n]]
		if it["potion"] != null:
			var p := Potion.new()
			p.bottle = Game.tex(ex["bottle"])
			p.mask = Game.tex(ex["bottle_mask"]).get_image()
			p.colour = Color(it["potion"])
			potions[n] = p


func origin() -> Vector2:
	return ((Game.view() - Vector2(W, H)) / 2.0).round() - Vector2(0, 4)       # (a line of text stands under it)


func land_at(n: int) -> int:
	return 380 + 150 * (n - reveal_from) if reveal_from >= 0 and n >= reveal_from else -1


func _window_y() -> float:
	var t := Game.now() - opened_at
	return origin().y + (6.0 - 6.0 * clampf(t / 220.0, 0.0, 1.0)) if reveal_from >= 0 else origin().y


func _process(dt: float) -> void:
	var wy := _window_y()
	for n in potions:
		potions[n].step(Vector2(0, wy), dt)
	var t := Game.now() - opened_at
	for n in items.size():
		var la := land_at(n)
		if la >= 0 and t >= la and t - dt * 1000.0 < la:
			_landed(n)
	view.queue_redraw()


func _landed(n: int) -> void:
	var rarity: String = ex["items"][items[n]]["rarity"]
	var count: int = {"common": 0, "uncommon": 4, "rare": 6, "epic": 8, "legendary": 14}[rarity]
	var c := _slot_pos(n) + Vector2(17, 17)
	for i in count:
		sparks.append([c + Vector2.from_angle(TAU * i / maxf(1, count)) * randf_range(10, 20), Game.now() + i * 25])
	if potions.has(n):
		potions[n].kick(2.0 * (1 if n % 2 == 0 else -1), 20.0)


func _slot_pos(n: int) -> Vector2:
	return Vector2(origin().x + 20 + 37 * (n % 5), _window_y() + 22 + 37 * (n / 5))


func _nine(pos: Vector2, size: Vector2) -> void:
	## Corners fixed, edges and middle tiled (the last copy cropped), never scaled.
	var b: int = ex["border"]
	var fw := frame.get_width()
	var fh := frame.get_height()
	var mid := Vector2(fw - 2 * b, fh - 2 * b)
	var tile := func(src: Rect2, dst: Rect2) -> void:
		var y := 0.0
		while y < dst.size.y:
			var x := 0.0
			var hh := minf(src.size.y, dst.size.y - y)
			while x < dst.size.x:
				var ww := minf(src.size.x, dst.size.x - x)
				view.draw_texture_rect_region(frame, Rect2(dst.position + Vector2(x, y), Vector2(ww, hh)), Rect2(src.position, Vector2(ww, hh)))
				x += src.size.x
			y += src.size.y
	var inner := size - Vector2(2 * b, 2 * b)
	tile.call(Rect2(b, b, mid.x, mid.y), Rect2(pos + Vector2(b, b), inner))
	tile.call(Rect2(b, 0, mid.x, b), Rect2(pos + Vector2(b, 0), Vector2(inner.x, b)))
	tile.call(Rect2(b, fh - b, mid.x, b), Rect2(pos + Vector2(b, size.y - b), Vector2(inner.x, b)))
	tile.call(Rect2(0, b, b, mid.y), Rect2(pos + Vector2(0, b), Vector2(b, inner.y)))
	tile.call(Rect2(fw - b, b, b, mid.y), Rect2(pos + Vector2(size.x - b, b), Vector2(b, inner.y)))
	for c in [[Vector2.ZERO, Vector2.ZERO], [Vector2(fw - b, 0), Vector2(size.x - b, 0)], [Vector2(0, fh - b), Vector2(0, size.y - b)], [Vector2(fw - b, fh - b), size - Vector2(b, b)]]:
		view.draw_texture_rect_region(frame, Rect2(pos + c[1], Vector2(b, b)), Rect2(c[0], Vector2(b, b)))


func _draw_bag() -> void:
	buttons.clear()
	var t := Game.now() - opened_at
	var pos := Vector2(origin().x, round(_window_y()))
	_nine(pos, Vector2(W, H))
	view.draw_texture(plate, pos + Vector2((W - 64) / 2, -7))
	FX.draw_text(view, "Bag", pos + Vector2(W / 2, -6), INK, true)
	for n in 15:
		var sp := _slot_pos(n)
		var has := n < items.size()
		var la := land_at(n) if has else -1
		var shown := has and (la < 0 or t >= la)
		var rarity: String = ex["items"][items[n]]["rarity"] if shown else "common"
		var rc: Array = ex["rarity"][rarity]
		var white := shown and rarity == "legendary" and la >= 0 and t - la < 34
		view.draw_rect(Rect2(sp, Vector2(34, 34)), Color.WHITE if white else Color(rc[0]))
		view.draw_rect(Rect2(sp + Vector2.ONE, Vector2(32, 32)), Color(rc[2]))
		view.draw_rect(Rect2(sp + Vector2.ONE, Vector2(32, 1)), OUTLINE)
		view.draw_rect(Rect2(sp + Vector2.ONE, Vector2(1, 32)), OUTLINE)
		view.draw_rect(Rect2(sp + Vector2(1, 32), Vector2(32, 1)), Color(rc[1]))
		view.draw_rect(Rect2(sp + Vector2(32, 1), Vector2(1, 32)), Color(rc[1]))
		if shown and rarity != "common":
			view.draw_rect(Rect2(sp + Vector2(2, 2), Vector2(2, 2)), Color(rc[1]))
		if not shown:
			continue
		var drop := 0
		if la >= 0:
			var k := t - la
			drop = -3 if k < 40 else -1 if k < 80 else 1 if k < 120 else 0
		var at := sp + Vector2(1, 1 + drop)
		if potions.has(n):
			potions[n].draw_at(view, at + Vector2(6, 2))
		else:
			view.draw_texture_rect_region(icons, Rect2(at, Vector2(32, 32)), Rect2(32 * items[n], 0, 32, 32), Color.WHITE)
		var many := int(Game.purse.things.get(items[n], 0))
		if many > 1:
			FX.draw_text(view, str(many), sp + Vector2(31 - FX.text_width(str(many)), 19), INK)
		if white:
			view.draw_rect(Rect2(at, Vector2(32, 32)), Color.WHITE)
		if la >= 0 and t - la < 450:
			var ring: int = {"rare": 3, "epic": 5}.get(rarity, 0)
			if ring > 0:
				var r := 17.0 + (t - la) / 450.0 * 10.0
				for a in 40:
					view.draw_rect(Rect2((sp + Vector2(17, 17) + Vector2.from_angle(a * TAU / 40) * r).round(), Vector2.ONE), Color(rc[1]))
	for s in sparks:
		var age: int = Game.now() - s[1]
		if age < 0 or age > 450:
			continue
		var size := 3 - int(age / 150)                  # 7 px, then 5, then 3: a 4-point star shrinking
		var p: Vector2 = (s[0] as Vector2).round()
		view.draw_rect(Rect2(p, Vector2.ONE), INK)
		for d in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
			for i in range(1, size + 1):
				view.draw_rect(Rect2(p + d * i, Vector2.ONE), Color8(0xF2, 0xD1, 0x6B))
	var close := Rect2(pos + Vector2((W - 80) / 2, H - 28), Vector2(80, 20))
	view.draw_texture(button, close.position)
	FX.draw_text(view, "Close", close.position + Vector2(40, 3), INK, true)
	buttons.append([close, "close"])
	for n in mini(items.size(), 15):
		buttons.append([Rect2(_slot_pos(n), Vector2(34, 34)), "slot:%d" % n])
	if items.size() > 0 and t > 0:
		var last := mini(items.size(), 15) - 1
		FX.draw_text(view, ex["items"][items[last]]["name"] if reveal_from >= 0 else "%d things" % items.size(), pos + Vector2(W / 2, H + 6), INK, true)


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode in [KEY_ESCAPE, KEY_B]:
		close()
	elif event is InputEventScreenTouch and event.pressed:
		for b in buttons:
			if b[0].has_point(event.position):
				if b[1] == "close":
					close()
				else:
					var n := int(b[1].substr(5))
					if potions.has(n):
						potions[n].kick(2.4, 18.0)
				return


func close() -> void:
	closed.emit()
	queue_free()


class Potion extends RefCounted:
	## Liquid in a bottle (procedural-animation): the surface leans with sideways acceleration (1.55 Hz,
	## damping 0.11) and bobs with vertical (3.1 Hz, 0.10); flat below half a pixel; the level is searched
	## each frame so the liquid's pixel count never changes. Body, darker right wall and bottom, light left
	## wall, the brightest colour on the surface.
	var bottle: Texture2D
	var mask: Image
	var colour := Color.RED
	var pixels := []
	var amount := 0
	var mid_x := 10.0
	var half_w := 8.0
	var lean := 0.0
	var lean_v := 0.0
	var bob := 0.0
	var bob_v := 0.0
	var last := Vector2.INF
	var last_v := Vector2.ZERO

	func _init() -> void:
		pass

	func _setup() -> void:
		var xs := []
		for y in mask.get_height():
			for x in mask.get_width():
				if mask.get_pixel(x, y).a > 0.5:
					pixels.append(Vector2(x + 0.5, y + 0.5))
					xs.append(x)
		amount = roundi(pixels.size() * 0.6)
		mid_x = (xs.min() + xs.max() + 1) / 2.0
		half_w = (xs.max() + 1 - xs.min()) / 2.0

	func kick(l: float, b: float) -> void:
		lean_v += l
		bob_v += b

	func step(pos: Vector2, dt: float) -> void:
		if pixels.is_empty():
			_setup()
		if dt <= 0.0:
			return
		var v := Vector2.ZERO if last == Vector2.INF else (pos - last) / dt
		var acc := (v - last_v) / dt
		last = pos
		last_v = v
		var kt := pow(TAU * 1.55, 2)
		var ct := 2.0 * 0.11 * sqrt(kt)
		var kb := pow(TAU * 3.1, 2)
		var cb := 2.0 * 0.10 * sqrt(kb)
		var h := dt / 4.0
		for i in 4:
			lean_v += (kt * (acc.x / 2600.0 - lean) - ct * lean_v) * h
			lean += lean_v * h
			bob_v += (-kb * bob - cb * bob_v - acc.y * 0.2) * h
			bob += bob_v * h

	func _liquid() -> Dictionary:
		var k := tan(0.85 * tanh(lean / 0.85))
		if absf(k) * half_w < 0.55:
			k = 0.0
		var b := bob if absf(bob) >= 0.5 else 0.0
		var shape := func(p: Vector2) -> float:
			return k * (p.x - mid_x) + b * cos(PI * (p.x - mid_x) / (half_w + 0.5))
		var lo := -60.0
		var hi := 90.0
		for i in 24:
			var y0 := (lo + hi) / 2.0
			var c := 0
			for p in pixels:
				if p.y > y0 + shape.call(p):
					c += 1
			if c > amount:
				lo = y0
			else:
				hi = y0
		var out := {}
		for p in pixels:
			if p.y > hi + shape.call(p):
				out[Vector2i(int(p.x), int(p.y))] = true
		return out

	func draw_at(ci: CanvasItem, at: Vector2) -> void:
		if pixels.is_empty():
			_setup()
		ci.draw_texture(bottle, at)
		var liq := _liquid()
		var dark := colour.darkened(0.35)
		var light := colour.lightened(0.3)
		var top := colour.lightened(0.55)
		for q in liq:
			var c := colour
			if not liq.has(q + Vector2i(1, 0)) or not liq.has(q + Vector2i(2, 0)) or not liq.has(q + Vector2i(0, 1)):
				c = dark
			if not liq.has(q + Vector2i(-1, 0)):
				c = light
			if not liq.has(q + Vector2i(0, -1)):
				c = top
			ci.draw_rect(Rect2(at + Vector2(q), Vector2.ONE), c)
