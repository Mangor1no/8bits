class_name FX
extends RefCounted
## Small one-shot effects (damage numbers, impact sheets) and outlined text in the UI font.

const DIGITS := {
	"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
	"2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
	"4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
	"6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
	"8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
}
const OUTLINE := Color8(0x2B, 0x22, 0x30)
const DIRS := ["right", "down-right", "down", "down-left", "left", "up-left", "up", "up-right"]            # what Actor.dir is called on the sheets


static func number(parent: Node, pos: Vector2, value: int, kill: bool) -> void:
	var n := DamageNumber.new()
	n.text = str(value)
	n.colour = Color8(0xFF, 0xD2, 0x5A) if kill else Color8(0xFF, 0xF6, 0xDC)
	n.position = pos.round()
	n.z_index = 50
	parent.add_child(n)


static func impact(parent: Node, name: String, pos: Vector2, z := 40) -> Sprite2D:
	## Over everyone, or, at z 0, among them (dust at someone's feet).
	var info: Dictionary = Game.data("fx/projectiles.json")["impacts"][name]
	var s := OneShot.new()
	s.texture = Game.tex("fx/" + info["sheet"])
	s.hframes = int(info["frames"])
	s.ms = 1000.0 / float(info["fps"])
	s.position = pos.round()
	s.z_index = z
	parent.add_child(s)
	return s


static func info(name: String) -> Dictionary:
	return Game.data("fx/vfx.json")["effects"][name]


static func vfx(on: Node, name: String, at: Vector2, facing := 0, from := 0) -> Vfx:
	## One of the big effects (fx/vfx.json, drawn by art/src/pixelfx): a part of it lies behind everyone, a part before them, and
	## its light is added to what is there. On a figure it goes with that figure.
	var v := Vfx.new()
	v.info = Game.data("fx/vfx.json")["effects"][name]
	v.facing = facing
	v.from = from
	v.position = at.round()
	on.add_child(v)
	return v


const AROUND := [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1),
	Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]


static func text_width(text: String) -> int:
	if Game.font == null:
		return text.length() * 4
	return int(Game.font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE).x)


static func draw_text(ci: CanvasItem, text: String, at: Vector2, colour: Color, centred := false) -> void:
	## Text in the UI font with a 1 px plum outline (drawn 8 times offset: no soft edges); `at` is the
	## top-left, or the top-centre when centred. Without the font file, digits only, in 3 x 5 pixels.
	if centred:
		at.x -= roundi(text_width(text) / 2.0)
	if Game.font == null:
		_digits(ci, text, at, colour)
		return
	var base := (at + Vector2(0, Game.font.get_ascent(Game.FONT_SIZE))).round()
	for o in AROUND:
		ci.draw_string(Game.font, base + o, text, HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE, OUTLINE)
	ci.draw_string(Game.font, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE, colour)


static func _digits(ci: CanvasItem, text: String, at: Vector2, colour: Color) -> void:
	var x := 0
	for ch in text:
		var g: Array = DIGITS.get(ch, DIGITS["0"])
		for pass_ in 2:
			for row in 5:
				for col in 3:
					if g[row][col] == "1":
						var p := at + Vector2(x + col, row)
						if pass_ == 0:
							ci.draw_rect(Rect2(p - Vector2.ONE, Vector2(3, 3)), OUTLINE)
						else:
							ci.draw_rect(Rect2(p, Vector2.ONE), colour)
		x += 4


class DamageNumber extends Node2D:
	## Lives 770 ms, rises about 6 px with a small hop, blinks out over its last 100 ms (combat-hit-feel).
	var text := ""
	var colour := Color.WHITE
	var born := 0
	var base := Vector2.ZERO

	func _ready() -> void:
		born = Game.now()
		base = position + Vector2(randi_range(-3, 3), 0)

	func _process(_dt: float) -> void:
		var k := float(Game.now() - born) / 16.7
		if k >= 46:
			queue_free()
			return
		var h := minf(k / 10.0, 1.0)
		var rise := 6.0 * (1.0 - pow(1.0 - h, 2)) + 2.0 * sin(PI * h) + 0.08 * k
		position = (base - Vector2(0, rise)).round()
		visible = not (k >= 40 and int(k) % 2 == 1)
		queue_redraw()

	func _draw() -> void:
		FX.draw_text(self, text, Vector2(0, -12), colour, true)


class Vfx extends Node2D:
	const LIGHT := 0.55                                # how much of its light is added (as on the page: VFX_TONE)
	const SOFT := 4.0                                  # so many drawings long it fades
	var info: Dictionary
	var facing := 0                                    # which way it goes, as Actor.dir
	var from := 0                                      # its first drawing
	var born := 0
	var parts: Array[Sprite2D] = []

	static func sheets_of(name: String) -> Array:
		## Its pictures, for whoever keeps them ready.
		return Game.data("fx/vfx.json")["effects"][name]["sheets"].values().filter(func(p: Variant) -> bool: return p != null).map(func(p: String) -> Texture2D: return Game.tex("fx/" + p))

	func _ready() -> void:
		born = Game.now()
		for layer: String in ["back", "front", "light"]:
			if not info["sheets"].get(layer):
				continue
			var s := Sprite2D.new()
			var size := float(info["light_scale"]) if layer == "light" else 1.0                 # (the light's sheet is smaller: it is soft anyway)
			s.texture = Game.tex("fx/" + info["sheets"][layer])
			s.hframes = int(info["cols"])
			s.vframes = s.texture.get_height() / ceili(float(info["frame"][1]) / size)
			s.centered = false
			s.offset = -Vector2(info["anchor"][0], info["anchor"][1]) / size
			s.scale = Vector2(size, size)
			s.z_index = -1 if layer == "back" else 3
			if layer == "light":
				var m := CanvasItemMaterial.new()
				m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
				s.material = m
				s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
			parts.append(s)
			add_child(s)
		_process(0.0)

	func around(figure: Node2D) -> void:
		## A blade's arc: its far half doesn't lie on the ground but hangs right behind this figure, over whoever stands further back.
		figure.get_parent().move_child(self, figure.get_index())
		if info["sheets"].get("back"):
			parts[0].z_index = 0

	func _process(_dt: float) -> void:
		var k := from + int((Game.now() - born) * float(info["fps"]) / 1000.0)
		if k >= int(info["frames"]):
			queue_free()
			return
		var row: int = maxi(0, info["dirs"].find(DIRS[facing])) * int(info["rows_per_dir"]) if info["dirs"] else 0
		for s in parts:
			s.frame = (row + k / s.hframes) * s.hframes + k % s.hframes
			s.modulate.a = minf(1.0, (int(info["frames"]) - k) / SOFT) * (LIGHT if s.material else 1.0)


class OneShot extends Sprite2D:
	## Plays a sheet's frames once, centred, then frees itself.
	var ms := 60.0
	var born := 0

	func _ready() -> void:
		born = Game.now()

	func _process(_dt: float) -> void:
		var f := int((Game.now() - born) / ms)
		if f >= hframes:
			queue_free()
		else:
			frame = f
