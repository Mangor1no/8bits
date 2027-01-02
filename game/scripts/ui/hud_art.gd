class_name HudArt
extends RefCounted
## The pictures of the HUD (art/src/builders/hud_art.py: extras/hud.png) and the small letters (builders/tags.py: extras/letters.png). They are laid down as they were drawn, at whole pixels, never scaled,
## turned or half transparent.

var sheet: Texture2D                                   # held here, both: a texture loaded inside a draw call is gone before it is shown
var letters: Texture2D
var icons: Texture2D                                   # of the Light Arts (art/src/builders/art_icons.py: extras/art-icons.png)
var at := {}                                           # name -> where it lies on the sheet
var inside := {}                                       # a frame's name -> its window, in the frame's own pixels
var faces := {}                                        # "well", "hurt" -> where Lio's head is in his own sheet
var ink := {}                                          # name -> Color
var book: Dictionary                                   # of the small letters: where each lies, how wide it is, and the rows


func _init() -> void:
	var d: Dictionary = Game.data("extras/hud.json")
	sheet = Game.tex(d["sheet"])
	for n: String in d["at"]:
		at[n] = _box(d["at"][n])
	for n: String in d["inside"]:
		inside[n] = _box(d["inside"][n])
	for n: String in d["faces"]:
		faces[n] = Vector2(d["faces"][n][0], d["faces"][n][1])
	for n: String in d["colours"]:
		ink[n] = Color(d["colours"][n])
	book = Game.data("extras/letters.json")
	letters = Game.tex(book["sheet"])
	icons = Game.tex(Game.data("extras/art-icons.json")["sheet"])


static func _box(r: Array) -> Rect2:
	return Rect2(r[0], r[1], r[2], r[3])


func put(ci: CanvasItem, what: String, where: Vector2, wide := INF) -> void:
	## One picture, or only the first `wide` px of it.
	var r: Rect2 = at[what]
	r.size.x = minf(r.size.x, wide)
	if r.size.x > 0.0:
		ci.draw_texture_rect_region(sheet, Rect2(where.round(), r.size), r)


func middle(ci: CanvasItem, what: String, where: Vector2) -> void:
	put(ci, what, where - (at[what].size / 2.0).floor())


func fill(ci: CanvasItem, frame: String, where: Vector2, with: String, much: float) -> void:
	## The window of a frame that lies at `where`, filled from the left: never quite empty as long as there is something, nor full as long as something is missing.
	var w: Rect2 = inside[frame]
	put(ci, with, where + w.position, clampf(roundf(w.size.x * much), 1.0 if much > 0.0 else 0.0, w.size.x - (1.0 if much < 1.0 else 0.0)))


func icon(ci: CanvasItem, place: Array, where: Vector2) -> void:
	ci.draw_texture_rect_region(icons, Rect2(where.round(), Vector2(place[2], place[3])), _box(place))


func wipe(ci: CanvasItem, of: Texture2D, r: Rect2, where: Vector2, part: float) -> void:
	## So much of that picture as a hand has passed that goes round it like a clock's, from the top: in 24 steps, each pixel whole.
	var turn := floorf(clampf(part, 0.0, 1.0) * 24.0) / 24.0 * TAU
	if turn <= 0.0:
		return
	var half := r.size / 2.0
	var pts := PackedVector2Array([half, Vector2(half.x, 0)])
	for corner: float in [0.125, 0.375, 0.625, 0.875]:
		if turn > corner * TAU:
			pts.append(half + Vector2(signf(sin(corner * TAU)), -signf(cos(corner * TAU))) * half)
	var way := Vector2(sin(turn), -cos(turn))
	pts.append(half + way * half.x / maxf(absf(way.x), absf(way.y)))
	var uv := PackedVector2Array()
	for i in pts.size():
		uv.append((r.position + pts[i]) / of.get_size())
		pts[i] += where.round()
	ci.draw_colored_polygon(pts, Color.WHITE, uv, of)


func number(ci: CanvasItem, n: int, where: Vector2, of := "white", centred := false) -> void:
	## In digits 8 px high, "white" or "gold"; `where` is the upper left corner of the first one, or the middle of them all.
	var text := str(maxi(0, n))
	var x := where.x - 1.0
	if centred:
		x -= floorf((wide_of(text, of) - 1.0) / 2.0)
	for c in text:
		put(ci, "%s-%s" % [of, c], Vector2(x, where.y - 1.0))
		x += at["%s-%s" % [of, c]].size.x - 1.0          # (two lines between two digits are one)


func wide_of(text: String, of := "white") -> float:
	var w := -1.0
	for c in text:
		w += at["%s-%s" % [of, c]].size.x - 1.0
	return w


func small(ci: CanvasItem, text: String, where: Vector2, colour: Color, line := true, centred := false) -> void:
	## In the small letters, 6 px high, with the dark line round them or as ink on parchment.
	var from := where - Vector2.ONE - (Vector2(floorf(small_wide(text) / 2.0), 0) if centred else Vector2.ZERO)
	var high := float(book["high"]) + 2.0
	for row: int in ([0, 1] if line else [1]):
		var x := from.x
		for c in text:
			var a: Array = book["at"].get(c, book["at"][" "])
			ci.draw_texture_rect_region(letters, Rect2(x, from.y, a[1] + 2.0, high), Rect2(a[0], row * high, a[1] + 2.0, high), colour if row == 1 else Color.WHITE)
			x += a[1] + 1.0


func small_wide(text: String) -> float:
	var w := -1.0
	for c in text:
		w += book["at"].get(c, book["at"][" "])[1] + 1.0
	return w
