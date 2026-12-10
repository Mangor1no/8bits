class_name FX
extends RefCounted
## Small one-shot effects: damage numbers in a 3 x 5 pixel font, impact sheets, step dust.

const DIGITS := {
	"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
	"2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
	"4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
	"6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
	"8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
}
const OUTLINE := Color8(0x2B, 0x22, 0x30)


static func number(parent: Node, pos: Vector2, value: int, kill: bool) -> void:
	var n := DamageNumber.new()
	n.text = str(value)
	n.colour = Color8(0xFF, 0xD2, 0x5A) if kill else Color8(0xFF, 0xF6, 0xDC)
	n.position = pos.round()
	n.z_index = 50
	parent.add_child(n)


static func impact(parent: Node, name: String, pos: Vector2) -> void:
	var info: Dictionary = Game.data("fx/projectiles.json")["impacts"][name]
	var s := OneShot.new()
	s.texture = Game.tex("fx/" + info["sheet"])
	s.hframes = int(info["frames"])
	s.ms = 1000.0 / float(info["fps"])
	s.position = pos.round()
	s.z_index = 40
	parent.add_child(s)


static func draw_text(ci: CanvasItem, text: String, at: Vector2, colour: Color) -> void:
	## Pixel digits with a 1 px outline; `at` is the top-left.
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
		FX.draw_text(self, text, Vector2(-text.length() * 2, -3), colour)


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
