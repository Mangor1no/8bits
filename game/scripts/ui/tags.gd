class_name Tags
extends Node2D
## What is written over the heads of creatures and people in a region (art/src/builders/tags.py, after the user's reference): the level in gold, the name in white, and under it, once it has been hit,
## a slim bar of its health. One node draws them all, on a layer over the night and the weather. Where two would lie over each other one sees only that of the nearer one; who has been hit always has his.

const LAYER := 9                                       # (the HUD: 10; what somebody says: Life.WORDS)
const GAP := 2.0                                       # px over a head
const WIDE := 24.0                                     # the bar with its edge,
const SLIM := 4.0                                      # and how high it is
const ROOM := 11.0                                     # px: so much higher a slip of paper hangs over who has a name
const EDGE := Color8(0x1C, 0x16, 0x22)
const EMPTY := Color8(0x54, 0x20, 0x30)
const LOST := Color8(0xFF, 0xDC, 0xC4)                 # what it has just lost, for a moment
const FULL: Array[Color] = [Color8(0xFF, 0x6A, 0x5A), Color8(0xD0, 0x2C, 0x3C)]

static var made := {}                                  # what has been written already

var region: Region
var shown: Array = []                                  # [who, where its name stands, has it a bar?], the nearest first
var trail := {}                                        # how full the bars still look


func setup(r: Region) -> void:
	region = r
	var l := CanvasLayer.new()
	l.layer = LAYER
	l.follow_viewport_enabled = true
	r.add_child(l)
	l.add_child(self)


static func write(level: int, what: String) -> Texture2D:
	## "Lv.5 Slime" as a picture, made once.
	var key := "%d %s" % [level, what]
	if not made.has(key):
		var book: Dictionary = Game.data("extras/letters.json")
		var sheet := Game.tex(book["sheet"]).get_image()
		if sheet.is_compressed():
			sheet.decompress()
		sheet.convert(Image.FORMAT_RGBA8)
		var h := int(book["high"]) + 2
		var parts := ([["Lv.%d " % level, "gold"]] if level > 0 else []) + [[what, "white"]]
		var wide := 1
		for part: Array in parts:
			for c: String in part[0]:
				wide += int(book["at"][c][1]) + 1
		var im := Image.create_empty(wide, h, false, Image.FORMAT_RGBA8)
		for line: bool in [true, false]:                # first the dark line round all of them
			var x := 0
			for part: Array in parts:
				for c: String in part[0]:
					var a: Array = book["at"][c]
					im.blend_rect(sheet, Rect2i(int(a[0]), (0 if line else book["rows"].find(part[1])) * h, int(a[1]) + 2, h), Vector2i(x, 0))
					x += int(a[1]) + 1
		made[key] = ImageTexture.create_from_image(im)
	return made[key]


func _process(dt: float) -> void:
	for f in trail.keys():
		if not is_instance_valid(f) or f.dead:
			trail.erase(f)
		else:
			trail[f] = maxf(f.hp, trail[f] - f.max_hp * dt * 0.8)
	queue_redraw()


func _all() -> Array:
	## Whoever is in the picture: [is it unhurt?, how far from Lio, who, its level, its name, where its head ends]
	var v := region.sees().grow(14.0)
	var lio := region.hero.global_position
	var had := shown.map(func(s: Array): return s[0])
	var all := []
	for g: Dictionary in region.grounds:
		for f in g["foes"]:
			if f != null and is_instance_valid(f) and not f.dead and f.visible and v.has_point(f.global_position):
				all.append([f.hp >= f.max_hp, f.global_position.distance_to(lio), f, g["level"], f.info["name"], f.sprite.position.y - float(f.info["tall"])])
	for p in region.life.people:
		if p.visible:
			all.append([true, p.global_position.distance_to(lio), p, 0, p.entry["name"], -float(p.entry["tall"])])
	for q: Array in all:
		if q[2] in had:                                  # (who had his name there keeps it: two that go side by side would take turns)
			q[1] -= 20.0
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1] if a[0] == b[0] else not a[0])
	return all


func _draw() -> void:
	if region.camera == null or not is_instance_valid(region.hero) or region.life == null:
		return
	var now := []
	for q in _all():
		var who: Node2D = q[2]
		var picture := write(q[3], q[4])
		var size := picture.get_size()
		var hit: bool = not q[0]
		var at := Vector2(roundi(who.global_position.x - size.x / 2.0), roundi(who.global_position.y + q[5] - GAP - size.y - (SLIM - 1.0 if hit else 0.0)))
		var room := Rect2(at, size + Vector2(0, SLIM - 1.0 if hit else 0.0))
		if hit or not now.any(func(s: Array) -> bool: return s[1].intersects(room)):
			now.append([who, room, hit, picture])
	shown = now
	for i in range(now.size() - 1, -1, -1):
		var s: Array = now[i]
		draw_texture(s[3], s[1].position)
		if s[2]:
			_bar(s[0], Vector2(roundi(s[1].get_center().x - WIDE / 2.0), s[1].end.y - SLIM))


func _bar(f: Foe, at: Vector2) -> void:
	if not trail.has(f):
		trail[f] = float(f.max_hp)
	draw_rect(Rect2(at + Vector2(1, 0), Vector2(WIDE - 2, SLIM)), EDGE)           # (its corners are off)
	draw_rect(Rect2(at + Vector2(0, 1), Vector2(WIDE, SLIM - 2)), EDGE)
	var long := WIDE - 2.0
	draw_rect(Rect2(at + Vector2.ONE, Vector2(long, 2)), EMPTY)
	draw_rect(Rect2(at + Vector2.ONE, Vector2(ceilf(long * trail[f] / f.max_hp), 2)), LOST)
	var full := ceilf(long * maxf(0.0, f.hp) / f.max_hp)
	for i in 2:
		draw_rect(Rect2(at + Vector2(1, 1 + i), Vector2(full, 1)), FULL[i])
