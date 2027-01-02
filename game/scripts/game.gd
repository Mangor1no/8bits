extends Node
## Autoload "Game": input actions, data loading, level changes behind an iris, camera shake.

const SPRITES := "res://assets/sprites/"
const TILE := 16
const SHAPE := 16.0 / 9.0                            # of the picture, on every screen; what a window has over stays dark
const MOST := Vector2i(640, 360)                     # px: never more than this, an arena from side to side (levels/stage.gd): so he can go to the very edge of the picture. 720p (two of its pixels to one of ours), 1080p (3), 1440p (4) and 4K (6) show just that,
const LEAST := Vector2i(540, 304)                    # and others at the least this: an arena from wall to foot

var hero_hp := 100
var hero_most := 100                                  # what hero_hp is out of (on a huge map he grows with his level)
var purse: Purse
var opened := {}                                      # a huge map's chests: the day on which each was emptied
var return_at := Vector2.ZERO                         # where a lair's fight sends him back to, on a huge map
var tod := 0                                          # time of day: 0 day, 1 dusk, 2 blue hour, 3 night, 4 dawn
var bag: Array = []                                   # item indices into extras.json ui.items
var crt: CanvasLayer
var arrives := {}                                     # where he comes into the next region over its border, and which way he looks (cross)
var return_area := "mae-house"                     # where a lair fight sends him back to
## The UI font: Planes_ValMore, a pixel font drawn on a grid of 68 units in 1000, so at 15 px one font pixel
## is one game pixel. Antialiasing, hinting and sub-pixel positioning are off (pixel-perfect rule 6).
const FONT_PATH := "res://assets/fonts/planes-valmore.ttf"
const FONT_SIZE := 15
## Signs that it lacks, in its own strokes: how high the top row lies over the line that the letters stand on, and the rows.
const SIGNS := {"'": [10, "##", "##", "#."], "<": [9, "...##", "..##.", ".##..", "##...", ".##..", "..##.", "...##"],
	">": [9, "##...", ".##..", "..##.", "...##", "..##.", ".##..", "##..."]}
var font: FontFile
var _json := {}
var _cover: ColorRect
var _busy := false
var _dither: ShaderMaterial
var _iris_mat: ShaderMaterial
var camera: Camera2D
var counted := "--counted" in OS.get_cmdline_user_args()            # the clock counts ticks: with --fixed-fps 60 a test plays as fast as it can
var _shake := {"from": 0, "ms": 0, "amp": 0.0}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().root.size_changed.connect(_fit)
	_fit()
	purse = Purse.new()
	purse.recall()
	if ResourceLoader.exists(FONT_PATH):
		font = (load(FONT_PATH) as FontFile).duplicate()
		font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
		font.hinting = TextServer.HINTING_NONE
		font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
		font.generate_mipmaps = false
		font.clear_cache()
		font.fallbacks = [_signs()]
		var theme := Theme.new()
		theme.default_font = font
		theme.default_font_size = FONT_SIZE
		get_tree().root.theme = theme
	_bind("left", [KEY_A, KEY_LEFT])
	_bind("right", [KEY_D, KEY_RIGHT])
	_bind("up", [KEY_W, KEY_UP])
	_bind("down", [KEY_S, KEY_DOWN])
	_bind("attack", [KEY_J, KEY_SPACE])
	_bind("step", [KEY_K, KEY_SHIFT])
	for i in 4:
		_bind("art%d" % (i + 1), [KEY_1 + i])
	var layer := CanvasLayer.new()
	layer.layer = 100                                   # over the HUD too
	add_child(layer)
	_cover = ColorRect.new()
	_cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/iris.gdshader")
	_cover.material = mat
	_dither = ShaderMaterial.new()
	_dither.shader = load("res://shaders/dither.gdshader")
	_iris_mat = mat
	_cover.visible = false
	layer.add_child(_cover)


func _signs() -> FontFile:
	var signs := FontFile.new()
	var size := Vector2i(FONT_SIZE, 0)
	signs.fixed_size = FONT_SIZE
	signs.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	signs.set_cache_ascent(0, FONT_SIZE, font.get_ascent(FONT_SIZE))
	signs.set_cache_descent(0, FONT_SIZE, font.get_descent(FONT_SIZE))
	var sheet := Image.create_empty(32, 16, false, Image.FORMAT_LA8)
	var x := 1
	for one: String in SIGNS:
		var rows: Array = SIGNS[one].slice(1)
		var box := Vector2i(rows[0].length(), rows.size())
		for y in box.y:
			for i in box.x:
				if rows[y][i] == "#":
					sheet.set_pixel(x + i, 1 + y, Color.WHITE)
		var at := one.unicode_at(0)
		signs.set_glyph_advance(0, FONT_SIZE, at, Vector2(box.x + 1, 0))
		signs.set_glyph_offset(0, size, at, Vector2(0, -SIGNS[one][0]))
		signs.set_glyph_size(0, size, at, box)
		signs.set_glyph_uv_rect(0, size, at, Rect2(x, 1, box.x, box.y))
		signs.set_glyph_texture_idx(0, size, at, 0)
		x += box.x + 2
	signs.set_texture_image(0, size, 0, sheet)
	return signs


static func pixel(win: Vector2) -> int:
	## So many of the window's pixels go to one of the game's, each way: the least whole number with which it shows no more than an arena is wide. Where
	## that would show too little of it, one less, and what the window has over stays dark.
	var wide := minf(win.x, win.y * SHAPE)
	var k := maxi(1, ceili(wide / MOST.x - 0.005))
	return k if k == 1 or wide / k >= LEAST.x - 0.5 else k - 1


static func view_of(win: Vector2) -> Vector2i:
	## What a window of that size shows of the game: 16:9, whatever its own shape; the rest of it stays dark. The
	## engine works its scale out anew, from the two shapes: a view with which it would come out a hair too small loses a column
	## or a row.
	var k := pixel(win)
	var high := clampi(int(minf(win.y / k, win.x / k / SHAPE) + 0.01), LEAST.y, MOST.y)
	var all := Vector2i(mini(roundi(high * SHAPE), maxi(LEAST.x, int(win.x / k))), high)
	for less: Vector2i in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
		var c := Vector2(all - less)
		var a := c.aspect()
		var shown := win if is_equal_approx(a, win.aspect()) else Vector2(win.y * a - 0.01, win.y) if a < win.aspect() else Vector2(win.x, win.x / a - 0.01)
		if int(shown.x) >= k * int(c.x) and int(shown.y) >= k * int(c.y):
			return all - less
	return all


func _fit() -> void:
	var win := Vector2(get_tree().root.size)
	if win.x > 0 and win.y > 0:
		get_tree().root.content_scale_size = view_of(win)


func view() -> Vector2:
	return get_viewport().get_visible_rect().size


func _bind(action: String, keys: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action, ev)


func now() -> int:
	return Engine.get_physics_frames() * 1000 / 60 if counted else Time.get_ticks_msec()


func data(path: String) -> Variant:
	## A JSON file under assets/sprites, cached.
	if not _json.has(path):
		var f := FileAccess.open(SPRITES + path, FileAccess.READ)
		assert(f != null, "missing " + path)
		_json[path] = JSON.parse_string(f.get_as_text())
	return _json[path]


func tex(path: String) -> Texture2D:
	return load(SPRITES + path)


func visit(area: String, spawn: String, style := "iris") -> void:
	## To an area, huge or still small; Mae's cottage lies in Wickhaven now.
	if area == "mae-house" and not counted:
		area = "wickhaven"
	go("region" if data("overworld/%s.json" % area).has("piece") else "overworld", spawn, area, style)


func go(level: String, spawn: String, area := "", style := "iris") -> void:
	## Cover (iris closing on the hero), swap the level while black, uncover. Ticks follow the
	## screen-transitions article: 33 cover, 9 black, 33 uncover, 9 wait; the game is paused throughout.
	if _busy:
		return
	_busy = true
	_cover.material = _dither if style == "dither" else _iris_mat
	var main := get_tree().current_scene
	if main.get_child_count() > 0:
		get_tree().paused = true
		await _iris(0.0, 1.0)
		await get_tree().create_timer(0.15, true).timeout
	for c in main.get_children():
		c.queue_free()
	await get_tree().process_frame
	var node: Node = load("res://scripts/levels/%s.gd" % level).new()
	node.spawn_name = spawn
	if area != "":
		node.set("area_id", area)
	main.add_child(node)
	await get_tree().process_frame
	await _iris(1.0, 0.0)
	await get_tree().create_timer(0.15, true).timeout
	_cover.visible = false
	get_tree().paused = false
	_busy = false


func cross(from: String, e: Dictionary, hero: Hero, light := Color.WHITE) -> void:
	## Over the border on the road (art/src/maps/world.py): he comes into the next region at the height at which he left this one, with the same step, and while it is fetched one sees him walk on along the road
	## (ui/road.gd). A region that is still small has no border yet: into it one goes as before.
	if _busy:
		return
	var to: String = e["to"]
	if not e.has("side"):
		visit(to, "start")
		return
	_busy = true
	get_tree().paused = true
	var way: Vector2 = {"west": Vector2.LEFT, "east": Vector2.RIGHT, "north": Vector2.UP, "south": Vector2.DOWN}[e["side"]]
	var off := (hero.position.y if way.x != 0.0 else hero.position.x) - float(e["at"])
	var facing := hero.dir
	_cover.material = _dither
	await _iris(0.0, 1.0, 16)
	var there: Dictionary = data("overworld/%s.json" % to)
	var back: Array = (there.get("exits", []) as Array).filter(func(x: Dictionary) -> bool: return x["to"] == from and x.has("side"))
	if back.is_empty() or not there.has("piece"):
		_busy = false
		visit(to, "start")
		return
	var b: Dictionary = back[0]
	var along := float(b["at"]) + clampf(off, -b["wide"] / 2.0 + 18.0, b["wide"] / 2.0 - 18.0)
	var size := Vector2(there["size"][0], there["size"][1])
	arrives = {"at": Vector2((size.x if way.x < 0 else 0.0) + way.x * 34.0, along) if way.x != 0.0 else Vector2(along, (size.y if way.y < 0 else 0.0) + way.y * 34.0), "dir": facing}
	var main := get_tree().current_scene
	for c in main.get_children():
		c.queue_free()
	await get_tree().process_frame
	var road := RoadBetween.new()
	road.to = to
	road.name_ = there["name"]
	var lv: Array = (there["grounds"] as Array).map(func(g: Dictionary) -> int: return int(g["level"]))
	road.levels = "Level %d to %d" % [lv.min(), lv.max()]
	road.way = way
	road.light = light
	road.paths = Region.needs(to, arrives["at"])
	add_child(road)
	await get_tree().process_frame
	await _iris(1.0, 0.0, 16)
	while not road.all_there():
		road.fetch()
		await get_tree().process_frame
	await _iris(0.0, 1.0, 16)
	var node := Region.new()
	node.spawn_name = "border"
	node.area_id = to
	main.add_child(node)
	await get_tree().process_frame
	road.queue_free()
	await _iris(1.0, 0.0, 16)
	_cover.visible = false
	get_tree().paused = false
	_busy = false


func _iris(from: float, to: float, steps := 33) -> void:
	## The cover: an iris closing on the hero, or (style "dither") a Bayer dither in 2 x 2 game-pixel blocks.
	_cover.visible = true
	var mat: ShaderMaterial = _cover.material
	var c := Vector2(0.5, 0.5)
	var hero := get_tree().get_first_node_in_group("hero") as Node2D
	if hero:
		c = hero.get_global_transform_with_canvas().origin / view()
	mat.set_shader_parameter("center", c)
	mat.set_shader_parameter("view", view())
	for i in range(steps + 1):
		mat.set_shader_parameter("progress", lerpf(from, to, i / float(steps)))
		if mat == _iris_mat:
			mat.set_shader_parameter("center", c)
		await get_tree().process_frame


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_V:
		toggle_crt()


func toggle_crt() -> void:
	## The CRT look (camera-and-screen): drawn at the window's real pixels, so the stretch switches to
	## canvas_items while it is on (art still integer-scaled and unsmoothed); off by default.
	var root := get_tree().root
	if crt:
		crt.queue_free()
		crt = null
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
		return
	var win := Vector2(root.size)
	if pixel(win) < 2:
		print("CRT: the window is under 2x the game; scanlines need room (camera-and-screen)")
		return
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	crt = CanvasLayer.new()
	crt.layer = 120
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/crt.gdshader")
	m.set_shader_parameter("game_size", view())
	r.material = m
	crt.add_child(r)
	add_child(crt)


func shake(amp: float, ms: int) -> void:
	if amp > 0 and ms > 0 and amp >= _shake.amp * _shake_left():
		_shake = {"from": now(), "ms": ms, "amp": amp}


func _shake_left() -> float:
	return clampf(1.0 - float(now() - int(_shake.from)) / maxf(1.0, float(_shake.ms)), 0.0, 1.0)


func shake_offset() -> Vector2:
	## Decaying shake in whole pixels; x alternates sides (combat-hit-feel). Exactly 0 when done.
	var k := _shake_left()
	if k <= 0.0:
		return Vector2.ZERO
	var a: float = _shake.amp * k * k
	var step: int = int((now() - _shake.from) / 17)
	return Vector2(round(a) * (1 if step % 2 == 0 else -1), round(a * randf_range(-0.6, 0.6)))
