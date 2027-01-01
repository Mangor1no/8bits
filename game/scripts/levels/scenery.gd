class_name Scenery
extends RefCounted
## Living scenery for the areas, each from a technique skill: tall grass (foliage-and-props), snowfall and
## fireflies (snow-ice-trails), stepped lights (pixel-lighting), animated props.


static func stepped_light(radius: int) -> ImageTexture:
	## A light in 6 hard bands, falloff (1 - d/r)^0.8 (pixel-lighting): no smooth gradient.
	var size := radius * 2
	var img := Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var d := Vector2(x + 0.5 - radius, y + 0.5 - radius).length()
			var t := pow(clampf(1.0 - d / radius, 0.0, 1.0), 0.8)
			var v := ceilf(t * 6.0) / 6.0
			img.set_pixel(x, y, Color(1, 1, 1, v))
	return ImageTexture.create_from_image(img)


class Tuft extends Node2D:
	## One tall-grass tuft (16 x 18 or so): leans away when Lio walks beside it on a spring (2.6 Hz, damping
	## 0.22), is pressed flat (to a third) when he walks through it and stands back up over 0.7 s, rustles
	## once when touched. Rows shift by lean * ((h-1-row)/(h-1))^1.6, rounded, so the base never moves.
	var tex: Texture2D
	var src := Rect2()
	var lean := 0.0
	var vel := 0.0
	var side := 0
	var press := 0.0
	var rustle_at := -10000
	var phase := randf() * TAU

	func _physics_process(dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		var target := 0.0
		if hero:
			var dx := global_position.x - hero.global_position.x
			var dy := global_position.y - hero.global_position.y
			if absf(dx) < 12 and dy > -4 and dy < 10:
				if side == 0:
					side = 1 if dx > 0 or (dx == 0 and phase > PI) else -1
				target = side * 7.0 * minf(1.0, (12.0 - absf(dx)) / 6.0) * minf(1.0, (10.0 - absf(dy - 3)) / 5.0)
				if dy > -1 and absf(dx) < 9:
					target = clampf(target, -2.0, 2.0)
				if absf(target) > 1.5 and Game.now() - rustle_at > 700:
					rustle_at = Game.now()
			else:
				side = 0
			if absf(dx) < 7 and dy > -10 and dy <= -1:
				press = minf(1.0, press + dt / 0.12)
			else:
				press = maxf(0.0, press - dt / 0.7)
		var w := TAU * 2.6
		vel += (w * w * (target - lean) - 2.0 * 0.22 * w * vel) * dt
		lean = clampf(lean + vel * dt, -8.0, 8.0)
		queue_redraw()

	func _draw() -> void:
		var h := int(src.size.y)
		var e := press * press * (3.0 - 2.0 * press)
		var nh := maxi(1, int(h * (1.0 - 0.67 * e) + 0.5))
		var k := float(Game.now() - rustle_at) / 1000.0
		var shake := 1.3 * sin(k * 55.0 + phase) * (1.0 - k / 0.35) if k < 0.35 else 0.0
		var L := lean + shake
		var shade := Color(0.78, 0.8, 0.86) if press > 0.6 else Color(0.88, 0.9, 0.93) if press > 0.3 else Color.WHITE
		for r in nh:
			var sr := int(r * (h - 1) / float(maxi(1, nh - 1)) + 0.5) if nh > 1 else h - 1
			var s := int(floor(L * pow((nh - 1 - r) / float(maxi(1, nh - 1)), 1.6) + 0.5)) if absf(L) >= 0.5 else 0
			draw_texture_rect_region(tex, Rect2(-src.size.x / 2 + s, -nh + r, src.size.x, 1),
				Rect2(src.position.x, src.position.y + sr, src.size.x, 1), shade)


class Plant extends Node2D:
	## A flower or a fern of a huge map. It stands still, drawn in one piece, until somebody walks in it: then it bends away from him row by row, by whole pixels, swings back past
	## where it stood and settles, as the tall grass does (Meadow.bends).
	const MOST := 6.0                                  # px: so far its tip goes to a side
	var tex: Texture2D
	var src := Rect2()
	var top := 0.0                                     # where its picture begins, from its foot
	var lean := 0
	var low := 0                                       # 2: he stands in it, 1: it is half up again

	func feels(l: float, down: int) -> void:
		var n := roundi(clampf(l, -MOST, MOST))
		if n != lean or down != low:
			lean = n
			low = down
			queue_redraw()

	func _draw() -> void:
		var h := int(src.size.y)
		var w := src.size.x
		if lean == 0 and low == 0:
			draw_texture_rect_region(tex, Rect2(0, top, w, h), src)
			return
		var high: int = h - [0, h / 9, h / 5][low]     # trodden down it is lower
		for r in high:
			var t := 1.0 - float(r) / (high - 1)       # 1 at its tip, 0 at its foot, which never moves
			draw_texture_rect_region(tex, Rect2(roundi(lean * pow(t, 1.5)), top + h - high + r, w, 1), Rect2(src.position.x, src.position.y + roundi(r * (h - 1.0) / (high - 1)), w, 1))


class AnimProp extends Sprite2D:
	## A prop that plays a strip of frames (the campfires), from its own sheet.
	var frames := 1
	var ms := 110

	func _process(_dt: float) -> void:
		var w := texture.get_width() / frames
		region_rect = Rect2(((Game.now() / ms) % frames) * w, 0, w, texture.get_height())


class Weather extends Node2D:
	## "snow": three layers of flakes (24, 34, 48 px/s), each landing on its own row and resting 0.55 s;
	## "fireflies": a few warm points drifting and blinking. Drawn over the world in screen space.
	const WIDE := 900.0                                # wider than the biggest view (Game.MOST), and as high: a smaller one shows a part
	const HIGH := 456.0
	var kind := "snow"
	var flakes := []

	func _ready() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		if kind == "snow":
			for layer in [[125, 24.0, Color8(0xCD, 0xD6, 0xE8), 1], [90, 34.0, Color8(0xF0, 0xF4, 0xFC), 1], [36, 48.0, Color.WHITE, 2]]:
				for i in layer[0]:
					flakes.append({"x": rng.randf() * WIDE, "y": rng.randf() * HIGH, "speed": layer[1] * rng.randf_range(0.85, 1.15),
						"land": rng.randf_range(60, HIGH), "sway": rng.randf_range(1.5, 4.0), "hz": rng.randf_range(0.3, 0.7),
						"c": layer[2], "s": layer[3], "rest": -1.0, "ph": rng.randf() * TAU})
		else:
			for i in 46:
				flakes.append({"x": rng.randf() * WIDE, "y": rng.randf() * HIGH, "vx": rng.randf_range(-6, 6),
					"vy": rng.randf_range(-4, 4), "ph": rng.randf() * TAU})

	func _process(dt: float) -> void:
		var t := Game.now() / 1000.0
		for f in flakes:
			if kind == "snow":
				if f["rest"] >= 0.0:
					f["rest"] += dt
					if f["rest"] > 0.55:
						f["rest"] = -1.0
						f["y"] = -4.0
						f["x"] = fposmod(f["x"] + 37.0, WIDE)
				else:
					f["y"] += f["speed"] * dt
					f["x"] = fposmod(f["x"] + 4.0 * dt, WIDE)
					if f["y"] >= f["land"]:
						f["rest"] = 0.0
			else:
				f["x"] = fposmod(f["x"] + (f["vx"] + 3.0 * sin(t + f["ph"])) * dt, WIDE)
				f["y"] = fposmod(f["y"] + (f["vy"] + 3.0 * cos(t * 0.7 + f["ph"])) * dt, HIGH)
		queue_redraw()

	func _draw() -> void:
		var t := Game.now() / 1000.0
		for f in flakes:
			if kind == "snow":
				var x: float = round(f["x"] + f["sway"] * sin(TAU * f["hz"] * t + f["ph"]))
				draw_rect(Rect2(x, round(f["y"]), f["s"], f["s"]), f["c"])
			elif sin(t * 2.0 + f["ph"]) > 0.2:
				var c := Color8(0xFF, 0xE8, 0x7A) if sin(t * 6.0 + f["ph"]) > 0.0 else Color8(0xC8, 0xF0, 0x7A)
				draw_rect(Rect2(round(f["x"]), round(f["y"]), 1, 1), c)


class LightMap extends Sprite2D:
	## Light and dark by recursive shadowcasting (pixel-lighting): each light sees cells out to its radius,
	## walls (the feet of trunks, rocks, crystals) cast shadow, and the light falls off as (1 - d/r)^0.8 in 6
	## hard bands. Drawn over the world as a multiply. Cells are 2 px so Lio's lantern can recast as he walks.
	## Fog of war: cells he has never seen stay black, explored ones dim; exploring never shrinks.
	const CELL := 2
	const OCTANTS := [[1, 0, 0, 1], [0, 1, 1, 0], [0, -1, 1, 0], [-1, 0, 0, 1], [-1, 0, 0, -1], [0, -1, -1, 0], [0, 1, -1, 0], [1, 0, 0, -1]]
	var gw := 0
	var gh := 0
	var walls := PackedByteArray()
	var stat := PackedColorArray()                   # the fixed lights, per cell
	var explored := PackedByteArray()
	var lantern := {}                                 # cell -> its colour from Lio's lantern
	var fog := false
	var ambient := Color(0.22, 0.2, 0.32)
	var lantern_colour := Color(1.0, 0.82, 0.48)
	var lantern_r := 28
	var img: Image
	var last := Vector2i(-999, -999)

	func setup(size: Vector2, wall_rects: Array, lights: Array, amb: Color, use_fog: bool) -> void:
		gw = int(ceil(size.x / CELL))
		gh = int(ceil(size.y / CELL))
		ambient = amb
		fog = use_fog
		walls.resize(gw * gh)
		explored.resize(gw * gh)
		stat.resize(gw * gh)
		stat.fill(ambient)
		for r in wall_rects:
			for y in range(int(r[1]) / CELL, int(r[1] + r[3]) / CELL + 1):
				for x in range(int(r[0]) / CELL, int(r[0] + r[2]) / CELL + 1):
					if x >= 0 and y >= 0 and x < gw and y < gh:
						walls[y * gw + x] = 1
		for l in lights:
			var col := Color(l[3])
			var seen := cast(int(l[0]) / CELL, int(l[1]) / CELL, int(l[2]) / CELL)
			for i in seen:
				var c: Color = ambient + col * seen[i]
				stat[i] = Color(maxf(stat[i].r, c.r), maxf(stat[i].g, c.g), maxf(stat[i].b, c.b))
		img = Image.create(gw, gh, false, Image.FORMAT_RGBA8)
		for y in gh:
			for x in gw:
				img.set_pixel(x, y, _colour(y * gw + x))
		texture = ImageTexture.create_from_image(img)
		centered = false
		scale = Vector2(CELL, CELL)
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
		material = m
		z_index = 60

	func _colour(i: int) -> Color:
		if fog and explored[i] == 0:
			return Color.BLACK
		var c: Color = stat[i] if not fog or lantern.has(i) or stat[i] != ambient else ambient * Color(0.62, 0.62, 0.7)
		if lantern.has(i):
			var l: Color = lantern[i]
			c = Color(maxf(c.r, l.r), maxf(c.g, l.g), maxf(c.b, l.b))
		return Color(minf(c.r, 1.0), minf(c.g, 1.0), minf(c.b, 1.0))

	func follow(at: Vector2) -> void:
		## Recast Lio's lantern when he moves to another cell; redraw only the cells that changed.
		var cell := Vector2i(int(at.x) / CELL, int(at.y) / CELL)
		if cell == last:
			return
		last = cell
		var old := lantern.keys()
		lantern.clear()
		var seen := cast(cell.x, cell.y, lantern_r)
		for i in seen:
			lantern[i] = ambient + lantern_colour * seen[i]
			explored[i] = 1
		for i in old + lantern.keys():
			img.set_pixel(i % gw, i / gw, _colour(i))
		(texture as ImageTexture).update(img)

	func cast(cx: int, cy: int, r: int) -> Dictionary:
		## Recursive shadowcasting over 8 octants with a stack; returns cell -> light (6 bands).
		var out := {}
		if cx < 0 or cy < 0 or cx >= gw or cy >= gh or r <= 0:
			return out
		out[cy * gw + cx] = 1.0
		for o in OCTANTS:
			var stack := [[1, 1.0, 0.0]]
			while not stack.is_empty():
				var s: Array = stack.pop_back()
				var row: int = s[0]
				var start: float = s[1]
				var end: float = s[2]
				if start < end:
					continue
				var new_start := 0.0
				for j in range(row, r + 1):
					var dy := -j
					var blocked := false
					for dx in range(-j, 1):
						var left := (dx - 0.5) / (dy + 0.5)
						var right := (dx + 0.5) / (dy - 0.5)
						if start < right:
							continue
						if end > left:
							break
						var x: int = cx + dx * o[0] + dy * o[1]
						var y: int = cy + dx * o[2] + dy * o[3]
						var inb := x >= 0 and y >= 0 and x < gw and y < gh
						if inb and dx * dx + dy * dy < r * r:
							var t := pow(clampf(1.0 - sqrt(float(dx * dx + dy * dy)) / r, 0.0, 1.0), 0.8)
							out[y * gw + x] = ceilf(t * 6.0) / 6.0
						var wall := not inb or walls[y * gw + x] == 1
						if blocked:
							if wall:
								new_start = right
							else:
								blocked = false
								start = new_start
						elif wall and j < r:
							blocked = true
							stack.append([j + 1, start, left])
							new_start = right
					if blocked:
						break
		return out


class Ripples extends Node2D:
	## The pond's life (pixel-water): rings where drops land (5 frames of 0.2 s, radii (1,0) to (8,4), the
	## last two only their outer halves) and glints that grow 1 -> 3 -> 5 px and break up over 0.6 s, at new
	## spots each loop, on a 5 s loop.
	var water: Image
	var light := Color.WHITE
	var pale := Color.WHITE
	var spots := []
	var events := []
	var loop := -1

	func _ready() -> void:
		for y in range(0, water.get_height(), 2):
			for x in range(0, water.get_width(), 2):
				var p := water.get_pixel(x, y)
				if p.a > 0.5 and p.r * 32.0 > 5.0 and p.g == 0.0:
					spots.append(Vector2(x, y))

	func _process(_dt: float) -> void:
		var t := Game.now() / 1000.0
		var l := int(t / 5.0)
		if l != loop and not spots.is_empty():
			loop = l
			events.clear()
			var rng := RandomNumberGenerator.new()
			rng.seed = l
			for i in 20:
				events.append(["glint", spots[rng.randi() % spots.size()], l * 5.0 + rng.randf() * 4.4])
			for i in 2:
				events.append(["ring", spots[rng.randi() % spots.size()], l * 5.0 + rng.randf() * 4.0])
		queue_redraw()

	func _draw() -> void:
		var t := Game.now() / 1000.0
		for e in events:
			var age: float = t - e[2]
			var p: Vector2 = e[1]
			if e[0] == "glint" and age >= 0.0 and age < 0.6:
				var u := age / 0.6
				var w: int = [1, 3, 5, 4, 2][mini(4, int(u / 0.2))]
				for i in w:
					if w == 4 and i == 1:
						continue
					draw_rect(Rect2(p.x - w / 2 + i, p.y, 1, 1), pale if i in [0, w - 1] and w > 1 else light)
			elif e[0] == "ring" and age >= 0.0 and age < 1.0:
				var k := mini(4, int(age / 0.2))
				var r: Vector2 = [Vector2(1, 0), Vector2(2, 1), Vector2(4, 2), Vector2(6, 3), Vector2(8, 4)][k]
				for a in 48:
					var q := (p + Vector2(cos(a * TAU / 48) * r.x, sin(a * TAU / 48) * r.y)).round()
					if k >= 3 and absf(q.y - p.y) < r.y / 2.0:
						continue
					draw_rect(Rect2(q, Vector2.ONE), light if k < 3 else pale)


class Footprints extends Node2D:
	## Boot prints in snow (snow-ice-trails): a dent on each contact frame of his run (frames 2 and 5 of 8),
	## a lip of fresh snow above, the wall in shadow on its top row, deep in the middle while it is new; deep
	## for 1 s, a dent until 1.8 s, gone at 2.8 s. Only where the snow has settled.
	const LIP := Color8(0xFA, 0xFD, 0xFF)
	const WALL := Color8(0x64, 0x7C, 0xBA)
	const INSIDE := Color8(0xBA, 0xD0, 0xF4)
	const DEEP := Color8(0x92, 0xAC, 0xE0)
	var prints := []
	var last_frame := -1
	var near := true
	var on_snow: Callable

	func _process(_dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero and hero.anim == "run":
			var f := (hero.anim_time() / 90) % 8
			if f != last_frame and (f == 1 or f == 5):         # (a foot lies flat under him)
				near = not near
				var at := (hero.global_position + Vector2(-2 if near else 2, -1)).round()
				if on_snow.call(at):
					prints.append([at, Game.now()])
			last_frame = f
		var t := Game.now()
		while not prints.is_empty() and t - prints[0][1] > 2800:
			prints.pop_front()
		queue_redraw()

	func _draw() -> void:
		var t := Game.now()
		for p in prints:
			var age: int = t - p[1]
			if age > 1800:
				continue
			var at: Vector2 = p[0]
			draw_rect(Rect2(at + Vector2(-1, -2), Vector2(3, 1)), LIP)
			draw_rect(Rect2(at + Vector2(-1, -1), Vector2(3, 1)), WALL)
			draw_rect(Rect2(at + Vector2(-1, 0), Vector2(3, 2)), INSIDE)
			if age < 1000:
				draw_rect(Rect2(at + Vector2(0, 0), Vector2(1, 2)), DEEP)


class Wind extends RefCounted:
	## The wind field (foliage-and-props): six gusts on a 20 s pattern travel across the map along
	## x + 0.25 y; a wave with a 1.54 s period and 69 px wavelength makes neighbours move together.
	## [enter s, speed px/s, centre y, half height (0 = all), length px, strength]
	const GUSTS := [[18.6, 65, 0, 0, 44, 1.25], [19.8, 65, 0, 0, 26, 0.5], [1.5, 60, 95, 45, 30, 0.6],
		[6.0, 55, 150, 60, 34, 0.75], [7.3, 55, 145, 65, 30, 0.9], [8.5, 50, 50, 55, 30, 0.55]]

	static func field(p: Vector2, t: float, spread: float) -> float:
		var along := p.x + 0.25 * p.y
		var sum := 0.0
		for g in GUSTS:
			var path: float = g[1] * 20.0
			var d := fposmod(along - g[1] * (t - g[0]) + path / 2.0, path) - path / 2.0
			var a: float = g[5] * exp(-pow(d / (g[4] * spread), 2.0))
			if g[3] > 0:
				a *= exp(-pow((fposmod(p.y, 200.0) - g[2]) / (g[3] * (1.6 if spread > 1.0 else 1.0)), 2.0))
			sum += a
		return sum

	static func pose(p: Vector2, weight: float, t: float) -> Vector2:
		## A clump's offset in whole pixels: it walks rest -> up -> up-right -> right -> back.
		var gust := field(p, t, 1.0)
		var breeze := minf(1.0, 1.6 * field(p, t, 2.2))
		var a := TAU * (t / 1.54 - (p.x + 0.25 * p.y) / 69.0)
		var dx := weight * (0.9 * breeze + 1.3 * gust) * (0.5 - 0.5 * cos(a))
		var dy := -weight * (0.75 * breeze + 0.5 * gust) * maxf(sin(a), 0.0)
		return Vector2(round(dx), round(dy))


class WindTree extends Node2D:
	## A tree split by the art build: inside layer, still trunk, leaf clumps that step through 1 px poses
	## ten times a second (never every frame: that reads as jitter).
	var clumps := []                                 # [sprite, rest position, weight, world centre]
	var next_pose := 0

	func build(p: Dictionary, atlas: Texture2D, mat: Material) -> void:
		var top := Vector2(p["pos"][0], p["pos"][1])
		var base := float(p["base"])
		position = Vector2(top.x, base)
		var w: Dictionary = p["wind"]
		for key in ["inside", "trunk"]:
			add_child(_sprite(atlas, w[key], Vector2(0, top.y - base), mat))
		for c in w["clumps"]:
			var rest := Vector2(c[4], top.y + c[5] - base)
			var s := _sprite(atlas, c, rest, mat)
			add_child(s)
			clumps.append([s, rest, float(c[6]), position + rest + Vector2(c[2], c[3]) / 2.0])

	func _sprite(atlas: Texture2D, r: Array, at: Vector2, mat: Material) -> Sprite2D:
		var s := Sprite2D.new()
		s.texture = atlas
		s.centered = false
		s.region_enabled = true
		s.region_rect = Rect2(r[0], r[1], r[2], r[3])
		s.position = at
		s.material = mat
		return s

	func _process(_dt: float) -> void:
		if Game.now() < next_pose:
			return
		next_pose = Game.now() + 100
		var t := Game.now() / 1000.0
		for c in clumps:
			c[0].position = c[1] + Wind.pose(c[3], c[2], t)


class Bush extends Sprite2D:
	## A bush that squashes when Lio walks into it and springs back when he leaves (pre-drawn frames from the
	## art build, 4 ticks each, scaled from the base), reacting only on entering and leaving.
	var frames := []
	var rest := Rect2()
	var box := Rect2()
	var inside := false
	var seq := []
	var seq_at := 0

	func _process(_dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		if hero:
			var f := hero.global_position
			var now := f.x - 9 < box.end.x and box.position.x < f.x + 9 and f.y - 26 < box.end.y and box.position.y < f.y
			if now != inside:
				inside = now
				seq = [0, 1, 2] if now else [3, 4]
				seq_at = Game.now()
		var k := (Game.now() - seq_at) / 67
		var r: Array = frames[seq[k]] if k < seq.size() else []
		var rr := Rect2(r[0], r[1], r[2], r[3]) if not r.is_empty() else rest
		region_rect = rr
		offset = Vector2(round(rest.size.x / 2.0 - rr.size.x / 2.0), -rr.size.y)


class Lantern extends Node2D:
	## A lantern post whose lantern swings on its hook (foliage-and-props): a damped spring (0.95 swings a
	## second, damping 0.16) kicked +-2.4 rad/s as Lio walks past the post; shown as six pre-drawn poses,
	## pose = clamp(round(angle / 0.11), -3, 2). The post itself never moves.
	var info: Dictionary
	var angle := 0.0
	var speed := 0.0
	var last_side := 0
	var head: Sprite2D

	func setup(at: Vector2, i: Dictionary) -> void:
		info = i
		var size: Array = info["size"]
		position = at
		var shade := Actor.make_shadow(Vector2i(13, 5))
		shade.position = Vector2(0, -1)
		add_child(shade)
		var post := Sprite2D.new()
		post.texture = Game.tex(info["sheet"])
		post.centered = false
		post.offset = Vector2(-size[0] / 2, -size[1])
		add_child(post)
		head = Sprite2D.new()
		var fm := ShaderMaterial.new()
		fm.shader = load("res://shaders/flame.gdshader")
		head.material = fm
		head.texture = Game.tex(info["swing"])
		head.centered = false
		head.region_enabled = true
		head.position = Vector2(-size[0] / 2 + info["hook"][0] - 12, -size[1] + info["hook"][1] - 3)
		add_child(head)

	func _physics_process(dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		if hero and absf(hero.global_position.y - global_position.y) < 50:
			var side := 1 if hero.global_position.x > global_position.x else -1
			if last_side != 0 and side != last_side:
				speed += 2.4 * side
			last_side = side
		var w := TAU * 0.95
		speed += (-w * w * angle - 2.0 * 0.16 * w * speed) * dt
		angle += speed * dt
		var pose := clampi(roundi(angle / 0.11), -3, 2)
		var c: int = info["cell"]
		head.region_rect = Rect2((pose + 3) * c, 0, c, c)


class Chest extends Sprite2D:
	signal looted
	## A chest that bumps once each time Lio reaches it (18 ticks): 3 ticks low, 6 up 3 px with the lid open,
	## 4 up 1 px with the lid half open, 3 landing, 2 at rest; dust on tick 10. Its box reaches 10 px left and
	## 2 px down toward him. One with something in it goes all the way open, and then it stays open, and empty ("Opened chest should be kept open"), until it is filled again (`fill`).
	const OPEN := 4                                    # its drawings: the lid all the way up, and the same with nothing in it
	const EMPTY := 5
	var box := Rect2()
	var inside := false
	var bump_at := -10000
	var rest := Vector2.ZERO
	var dusted := false
	var loot := false
	var looted_once := false
	var emptied := false
	var refills := false                               # somebody has put something in again: one sees that when one comes back
	var shade: Sprite2D

	func setup(at: Vector2, info: Dictionary) -> void:
		## Its foot at `at`: in its picture that lies 6 px under the middle.
		texture = Game.tex(info["sheet"])
		hframes = int(info["frames"])
		offset = Vector2(0, -6)
		rest = at
		position = at
		box = Rect2(at + Vector2(-22, -14), Vector2(34, 16))
		shade = Actor.make_shadow(Vector2i(22, 6))
		add_child(shade)

	func fill() -> void:
		refills = true

	func _process(_dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		if refills and (hero == null or hero.global_position.distance_to(rest) > 420.0):          # (never before his eyes)
			refills = false
			emptied = false
			looted_once = false
			loot = true
			bump_at = -10000                               # (shut again: nobody has been there since)
		if emptied:
			frame = EMPTY
			position = rest
			shade.position = Vector2(0, -2)
			return
		if hero:
			var f := hero.global_position
			var now := f.x - 9 < box.end.x and box.position.x < f.x + 9 and f.y - 26 < box.end.y and box.position.y < f.y
			if now and not inside:
				bump_at = Game.now()
				dusted = false
			inside = now
		var k := (Game.now() - bump_at) / 17
		var lift := 0
		var lid := 0
		if k < 3:
			lift = -1
		elif k < 9:
			lift = 3
			lid = 2
		elif k < 13:
			lift = 1
			lid = 1
		elif k < 16:
			lift = -1
		if k >= 10 and k < 18 and not dusted:
			dusted = true
			FX.impact(get_parent(), "step-dust", position)
		if loot and not looted_once and k >= 9 and bump_at > 0:
			lid = clampi(2 + (k - 9) / 4, 2, OPEN)       # and on it goes, up to the hinge
		if k >= 18 and loot and not looted_once and Game.now() - bump_at < 2000:
			looted_once = true                       # the first time: what's inside comes out (hud-ui reveal)
			looted.emit()
		if looted_once:
			lid = OPEN
			emptied = k >= 30
		frame = lid
		position = rest - Vector2(0, lift)
		shade.position = Vector2(0, lift - 2)            # it stays on the ground


class Critter extends Node2D:
	## A rooster pecking about (foliage-and-props): scared when Lio comes within 58 px (with y counted 1.4x),
	## it flees at 92 px/s easing out over 0.75 s, waits at least 1 s and until he is 70 px off, then walks home
	## at 30 px/s.
	var info: Dictionary
	var sprite: Sprite2D
	var home := Vector2.ZERO
	var state := "idle"
	var state_at := 0
	var flee_dir := Vector2.ZERO
	var dir := 0

	func setup(at: Vector2, i: Dictionary) -> void:
		info = i
		position = at
		home = at
		sprite = Sprite2D.new()
		sprite.texture = Game.tex(info["sheet"])
		sprite.hframes = sprite.texture.get_width() / int(info["cell"])
		sprite.vframes = sprite.texture.get_height() / int(info["cell"])
		sprite.offset = Vector2(0, -int(info["cell"]) / 2 + 4)
		add_child(Actor.make_shadow(Vector2i(9, 3)))
		add_child(sprite)

	func _physics_process(dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		var t := Game.now()
		var d := 1000.0
		if hero:
			var dv := global_position - hero.global_position
			d = sqrt(dv.x * dv.x + (1.4 * dv.y) * (1.4 * dv.y))
			if state != "flee" and d < 58:
				state = "flee"
				state_at = t
				flee_dir = dv.normalized() if dv.length() > 0.1 else Vector2.RIGHT
		var v := Vector2.ZERO
		match state:
			"flee":
				var u := float(t - state_at) / 750.0
				if u >= 1.0:
					state = "wait"
					state_at = t
				else:
					v = flee_dir * 92.0 * maxf(0.0, 1.0 - u)
			"wait":
				if t - state_at > 1000 and d > 70:
					state = "home"
			"home":
				var to := home - global_position
				if to.length() < 0.6:
					global_position = home
					state = "idle"
				else:
					v = to.normalized() * 30.0
		position += v * dt
		if v.length() > 1:
			dir = info["dirs"].find(("right" if v.x > 0 else "left") if absf(v.x) > absf(v.y) else "down" if v.y > 0 else "up")
		var row: int = (int(info["walk"]) if v.length() > 1 else int(info["idle"])) + dir
		sprite.frame = row * sprite.hframes + (t / (100 if v.length() > 1 else 160)) % sprite.hframes
		sprite.position = sprite.position.round()


class Flock extends Node2D:
	## Boids (procedural-animation): separation, alignment and cohesion among neighbours, plus a goal that
	## swings along a smooth path (so the flock never bunches at a wall) and soft walls. Birds: 14 over the
	## meadow, flapping, high above everything. Fish: 10 in the pond, kept to its water, fleeing Lio's shadow
	## when he stands at the edge. Facing flips only after 12 ticks the other way.
	var kind := "birds"
	var centre := Vector2.ZERO
	var swing := Vector2(150, 40)
	var water: Image
	var tex: Texture2D
	var agents := []                                 # [pos, vel, facing, hold, phase]
	var tick := 0

	func _ready() -> void:
		var n := 14 if kind == "birds" else 10
		var rng := RandomNumberGenerator.new()
		rng.seed = 3
		for i in n:
			agents.append([centre + Vector2(rng.randf_range(-20, 20), rng.randf_range(-12, 12)), Vector2(rng.randf_range(-10, 10), 0), 1, 0, rng.randf() * TAU])
		z_index = 40 if kind == "birds" else -8

	func _wet(p: Vector2) -> bool:
		if water == null:
			return true
		var x := int(p.x)
		var y := int(p.y)
		return x >= 0 and y >= 0 and x < water.get_width() and y < water.get_height() and water.get_pixel(x, y).a > 0.5

	func _physics_process(dt: float) -> void:
		tick += 1
		var birds := kind == "birds"
		var radius := 30.0 if birds else 34.0
		var space := 12.0
		var w_sep := 1.5 if birds else 1.8
		var w_ali := 0.9 if birds else 2.5
		var w_coh := 0.4 if birds else 0.7
		var w_goal := 2.4 if birds else 1.3
		var vmax := 70.0 if birds else 40.0
		var acc := 300.0 if birds else 160.0
		var period := 6.0 if birds else 12.0
		var t := Game.now() / 1000.0
		var u := TAU / period * fposmod(t, period)
		var goal := centre + Vector2(swing.x * cos(u), swing.y * sin(u))
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		for a in agents:
			var p: Vector2 = a[0]
			var v: Vector2 = a[1]
			var force := Vector2.ZERO
			var away := Vector2.ZERO
			var heading := Vector2.ZERO
			var middle := Vector2.ZERO
			var count := 0
			for b in agents:
				if b == a:
					continue
				var d: Vector2 = p - b[0]
				var l2 := d.length_squared()
				if l2 < radius * radius:
					count += 1
					heading += b[1]
					middle += b[0]
				if l2 < space * space and l2 > 0.01:
					away += d / l2
			var steer := func(dir: Vector2, speed: float) -> Vector2:
				return (dir.normalized() * speed - v).limit_length(acc)
			if away != Vector2.ZERO:
				force += w_sep * steer.call(away, vmax)
			if count > 0:
				force += w_ali * steer.call(heading / count, vmax)
				force += w_coh * steer.call(middle / count - p, vmax)
			var to := goal - p
			force += w_goal * (to * minf(1.0, maxf(to.length() - 18.0, 0.0) * 1.5 / maxf(1.0, to.length())) - v).limit_length(acc)
			if not birds and hero and hero.global_position.distance_to(p) < 40:
				force += 3.5 * steer.call(p - hero.global_position, vmax * 1.5)
			v = (v + force.limit_length(2 * acc) * dt).limit_length(vmax)
			if v.length() < 12.0:
				v = v.normalized() * 12.0 if v.length() > 0.01 else Vector2(12, 0)
			var np := p + v * dt
			if not birds and not _wet(np):
				v = -v * 0.5
				np = p
			a[0] = np
			a[1] = v
			var face := 1 if v.x > 0 else -1
			if face != a[2]:
				a[3] += 1
				if a[3] >= 12 and absf(v.x) > 6:
					a[2] = face
					a[3] = 0
			else:
				a[3] = 0
		queue_redraw()

	func _draw() -> void:
		var frames := 3 if kind == "birds" else 2
		var fw := tex.get_width() / frames
		for a in agents:
			var f := int((Game.now() / (90 if kind == "birds" else 160) + int(a[4] * 10))) % frames
			var p: Vector2 = (a[0] as Vector2).round()
			var src := Rect2(f * fw, 0, fw, tex.get_height())
			var dst := Rect2(p.x - fw / 2.0, p.y, fw * a[2], tex.get_height())
			if a[2] < 0:
				dst = Rect2(p.x + fw / 2.0, p.y, -fw, tex.get_height())
			draw_texture_rect_region(tex, dst, src)


class Laundry extends Node2D:
	## Verlet cloth on a line (procedural-animation): a heavy rope pinned at two poles, a quilt and a sheet hung
	## from it as 9 x 9 grids of 3 px, links fixed in place pass by pass (never summed), diagonals and
	## two-apart links minimum-only so it folds instead of acting like a board; wind gusts and Lio's push move
	## it. Stepped at 1/120 s; drawn from points snapped to whole pixels.
	const DT := 1.0 / 120.0
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var pts := []                                    # [pos, old, inv_mass]
	var links := []                                  # [i, j, length, min_only]
	var cloths := []                                 # [texture, grid of point indices 9 x 9]

	func setup(from: Vector2, to: Vector2, textures: Array) -> void:
		a = from
		b = to
		var n := 21
		for i in n:
			var u := i / float(n - 1)
			var p := from.lerp(to, u) + Vector2(0, 8.0 * u * (1.0 - u))
			pts.append([p, p, 0.0 if i == 0 or i == n - 1 else 0.06])
		var seg := from.distance_to(to) / (n - 1) * 1.01
		for i in n - 1:
			links.append([i, i + 1, seg, false])
		for c in textures.size():
			var top0 := 3 + c * 9
			var grid := []
			for y in 9:
				var row := []
				for x in 9:
					if y == 0:
						row.append(top0 + x)
					else:
						var p: Vector2 = pts[top0 + x][0] + Vector2(0, y * 3)
						pts.append([p, p, 1.0])
						row.append(pts.size() - 1)
				grid.append(row)
			for y in 9:
				for x in 9:
					if x < 8: links.append([grid[y][x], grid[y][x + 1], 3.0, false])
					if y < 8: links.append([grid[y][x], grid[y + 1][x], 3.0, false])
					if x < 8 and y < 8:
						links.append([grid[y][x], grid[y + 1][x + 1], 3.0 * sqrt(2.0) * 0.7, true])
						links.append([grid[y][x + 1], grid[y + 1][x], 3.0 * sqrt(2.0) * 0.7, true])
					if y < 7: links.append([grid[y][x], grid[y + 2][x], 3.0 * 1.35, true])
					if x < 7: links.append([grid[y][x], grid[y][x + 2], 3.0 * 1.45, true])
			cloths.append([textures[c], grid])
		for k in 300:                                # settle before play: no starting swing
			_step(Vector2.ZERO, null)
			for p in pts:
				p[1] = p[0]

	func _step(wind: Vector2, hero: Node2D) -> void:
		for p in pts:
			if p[2] == 0.0:
				continue
			var pos: Vector2 = p[0]
			var v: Vector2 = pos - p[1]
			p[1] = pos
			var acc := Vector2(3.0 * (wind.x - v.x / DT), 380.0 - 3.0 * v.y / DT)
			p[0] = pos + v + acc * DT * DT
		if hero:
			var f := hero.global_position
			for p in pts:
				if p[2] > 0.0 and absf(p[0].x - f.x) < 7 and p[0].y > f.y - 46 and p[0].y < f.y:
					p[0].x += 0.12 * p[2] * signf(p[0].x - f.x)
		for pass_ in 8:
			for l in links:
				var pa: Array = pts[l[0]]
				var pb: Array = pts[l[1]]
				var d: Vector2 = pb[0] - pa[0]
				var dist := d.length()
				var w: float = pa[2] + pb[2]
				if dist < 0.0001 or w == 0.0 or (l[3] and dist >= l[2]):
					continue
				var k: float = (dist - l[2]) / (dist * w)
				pa[0] += d * k * pa[2]
				pb[0] -= d * k * pb[2]

	func _physics_process(_dt: float) -> void:
		var hero := get_tree().get_first_node_in_group("hero") as Node2D
		var t := Game.now() / 1000.0
		var wind := Vector2(Wind.field(a, t, 1.0) * 115.0, 0)
		_step(wind, hero)
		_step(wind, hero)
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(a + Vector2(-1, -2), Vector2(2, 24)), Color8(0x5a, 0x40, 0x30))
		draw_rect(Rect2(b + Vector2(-1, -2), Vector2(2, 24)), Color8(0x5a, 0x40, 0x30))
		for i in 20:
			draw_line((pts[i][0] as Vector2).round(), (pts[i + 1][0] as Vector2).round(), Color8(0xd8, 0xc8, 0xa0), 1.0)
		for c in cloths:
			var tex: Texture2D = c[0]
			var grid: Array = c[1]
			for y in 8:
				for x in 8:
					var q := [grid[y][x], grid[y][x + 1], grid[y + 1][x + 1], grid[y + 1][x]]
					var poly := PackedVector2Array()
					for i in q:
						poly.append((pts[i][0] as Vector2).round())
					var uv := PackedVector2Array([Vector2(x, y) / 8.0, Vector2(x + 1, y) / 8.0, Vector2(x + 1, y + 1) / 8.0, Vector2(x, y + 1) / 8.0])
					draw_colored_polygon(poly, Color.WHITE, uv, tex)


class Spider extends Node2D:
	## A cave spider on IK legs (procedural-animation): 8 legs in two alternating groups; a planted foot stays
	## put until its rest point is 12 px off and the other group is down; a step takes 0.19 s with a small lift;
	## the knee comes from two-bone IK by the law of cosines with its bend side fixed per leg.
	var body: Texture2D
	var legs := []                                   # [hip, rest, foot, from, to, t (-1 planted), group, bend]
	var home := Vector2.ZERO
	var goal := Vector2.ZERO
	var next_goal := 0
	const THIGH := 7.0
	const SHIN := 10.0

	func _ready() -> void:
		home = position
		goal = position
		var hips := [Vector2(-3, -2), Vector2(-3, 0), Vector2(-3, 2), Vector2(-2, 4)]
		var rests := [Vector2(-8, -5), Vector2(-9, -1), Vector2(-9, 3), Vector2(-7, 7)]
		for side in [-1, 1]:
			for i in 4:
				var hip := Vector2(hips[i].x * -side, hips[i].y)
				var rest := Vector2(rests[i].x * -side, rests[i].y)
				legs.append([hip, rest, position + rest, Vector2.ZERO, Vector2.ZERO, -1.0, (i + (1 if side > 0 else 0)) % 2, side])
		z_index = 0

	func _physics_process(dt: float) -> void:
		var t := Game.now()
		if t >= next_goal or position.distance_to(goal) < 2:
			goal = home + Vector2(randf_range(-50, 50), randf_range(-30, 30))
			next_goal = t + randi_range(1800, 3600)
		var to := goal - position
		if to.length() > 2:
			position += to.normalized() * 22.0 * dt
		for g in [0, 1]:
			var other_down := legs.all(func(l): return l[6] == g or l[5] < 0.0)
			for l in legs:
				if l[6] != g:
					continue
				if l[5] >= 0.0:
					l[5] += dt / 0.19
					if l[5] >= 1.0:
						l[5] = -1.0
						l[2] = l[4]
					else:
						var e: float = l[5] * l[5] * (3.0 - 2.0 * l[5])
						l[2] = (l[3] as Vector2).lerp(l[4], e) - Vector2(0, 3.0 * sin(PI * l[5]))
				else:
					var ahead := to.normalized() * (22.0 * 0.19 + 0.6 * 6.0) if to.length() > 2 else Vector2.ZERO
					var target: Vector2 = position + l[1] + ahead
					var reach := THIGH + SHIN
					var stretched: bool = (l[2] as Vector2).distance_to(position + l[0]) > 0.97 * reach
					if (l[2] as Vector2).distance_to(position + l[1]) > 6.0 and (other_down or stretched):
						l[3] = l[2]
						l[4] = target
						l[5] = 0.0
		queue_redraw()

	func _draw() -> void:
		var col := Color8(0x2a, 0x1f, 0x3d)
		for l in legs:
			var hip: Vector2 = l[0]
			var foot: Vector2 = (l[2] as Vector2) - position
			var d := clampf(hip.distance_to(foot), absf(SHIN - THIGH) + 0.01, THIGH + SHIN - 0.01)
			var c := clampf((THIGH * THIGH + d * d - SHIN * SHIN) / (2.0 * THIGH * d), -1.0, 1.0)
			var knee: Vector2 = hip + Vector2.from_angle((foot - hip).angle() + l[7] * acos(c)) * THIGH - Vector2(0, 3)
			draw_line(hip.round(), knee.round(), col, 1.0)
			draw_line(knee.round(), foot.round(), col, 1.0)
		draw_texture(body, Vector2(-body.get_width() / 2, -body.get_height() / 2 - 2))


class Boat extends Sprite2D:
	## A sprite-stacked boat (procedural-animation), baked at 16 headings: it sails a loop along the coast,
	## showing the heading nearest its course, bobbing 1 px.
	var path := []
	var speed := 14.0
	var leg := 0
	var cell := 44
	var tall := 56
	var headings := 16

	func _physics_process(dt: float) -> void:
		var to: Vector2 = path[(leg + 1) % path.size()] - position
		if to.length() < 3:
			leg = (leg + 1) % path.size()
			return
		position += to.normalized() * speed * dt
		var k := posmod(roundi((to.angle() - PI / 2.0) / (TAU / headings)), headings)
		region_rect = Rect2(k * cell, 0, cell, tall)
		offset = Vector2(-cell / 2, -tall + 8 + (1 if (Game.now() / 600) % 2 == 0 else 0))
		position = position
