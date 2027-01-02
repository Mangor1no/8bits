class_name Meadow
extends Node
## The tall grass of a huge map ("tall" in its json, art/src/maps/grass.py): one clump to a cell of 12 x 8 px, two thousand and more in a view. It sways, gusts run through it
## towards the nearest camp, it parts for whoever walks in it and rises again behind him, it ducks where a blow will fall, and Lio's blade cuts it. Whoever stands in it is not
## seen so soon. A chunk of 32 x 30 cells has one node for each of its rows, so that a row stands in its place among all other things; the shader moves it.

const CHUNK := Vector2i(32, 30)
const FEET := 48                                       # as many as shaders/tallgrass.gdshader has room for,
const BLOWS := 12
const CAMPS := 24
const TRAIL := 1200                                    # ms: until it is still again behind somebody
const GROWS := 30000                                   # ms: until it has grown again where it was cut,
const AWAY := 260.0                                    # px, when he is so far away
const GUST := {"clear": 1.0, "rain": 1.15, "storm": 1.7, "snow": 0.8, "fog": 0.4}
const TINTS := [[Color8(0x98, 0xAD, 0x54), Color8(0x67, 0x80, 0x40)], [Color8(0xB3, 0xA5, 0x52), Color8(0x84, 0x85, 0x3F)],
	[Color8(0x7D, 0x9F, 0x62), Color8(0x4C, 0x73, 0x50)], [Color8(0x8A, 0x74, 0xB8), Color8(0x5E, 0x4C, 0x8E)],
	[Color8(0xC6, 0xC0, 0x7C), Color8(0xA8, 0xA0, 0x63)]]
const GREENS := 2.2                                    # so many radii round a free camp the Night's grass is green

var region: Region
var facts: Dictionary
var cell := Vector2(12, 8)
var cols := 0
var rows := 0
var v: PackedByteArray                                 # three numbers for each cell, one plane after the other: which clump, how far to the nearest camp, which way it bends
var n := 0
var size := Vector2(24, 28)
var sheet: Texture2D
var mat: ShaderMaterial
var chunks := {}                                       # Vector2i -> {row: Strip}
var cut := {}                                          # cell -> when
var steps := []                                        # [where Lio went, when]
var free := []                                         # [camp, how far the green has got, how far it goes]
var blades: Blades
var plants := {}                                       # Vector2i (32 x 24 px) -> [Scenery.Plant]: the flowers and ferns that are there,
var bent := {}                                         # those that don't stand straight,
var bends_at := 0                                      # and when they are looked at again
var gust := 1.0
var rustled := 0


func setup(r: Region) -> void:
	region = r
	facts = r.d["tall"]
	cols = facts["cols"]
	rows = facts["rows"]
	n = cols * rows
	size = Vector2(facts["size"][0], facts["size"][1])
	v = Marshalls.base64_to_raw(facts["data"]).decompress(n * 3, FileAccess.COMPRESSION_DEFLATE)
	sheet = Game.tex(facts["sheet"])
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/tallgrass.gdshader")
	if facts.has("home"):                             # (what the Night's grass turns back into where a camp is free: on the coast that of the dunes)
		mat.set_shader_parameter("home", (int(facts["home"]) - 3) * 12.0)
	gust = GUST[r.weather] if GUST.has(r.weather) else 1.0
	blades = Blades.new()
	blades.z_index = 1
	r.world.add_child(blades)
	r.hero.swung.connect(mows)


static func _luck(c: int, r: int) -> int:
	return ((c * 73856093) ^ (r * 19349663)) & 0x7FFFFFFF


func spot(c: int, r: int) -> Vector2:
	## Where the foot of that clump is (as in page/js/grass.js).
	var k := _luck(c, r)
	return Vector2(c * 12 + 6 + (r & 1) * 6 + k % 7 - 3, r * 8 + 8 + (k >> 3) % 5 - 2)


func at(p: Vector2) -> int:
	## The cell there, or -1.
	var c := floori(p.x / cell.x)
	var r := floori(p.y / cell.y)
	return r * cols + c if c >= 0 and c < cols and r >= 0 and r < rows else -1


func hides(p: Vector2) -> bool:
	## Does it reach up to his belt there?
	var i := at(p + Vector2(0, 3))
	return i >= 0 and v[i] > 0 and (v[i] - 1) % 3 > 0 and not cut.has(i)


func wind(p: Vector2) -> Vector2:
	## Which way it blows there: to the nearest camp.
	var c := clampi(floori(p.x / cell.x), 5, cols - 6)
	var r := clampi(floori(p.y / cell.y), 7, rows - 8)
	var far := func(i: int, j: int) -> int: return v[n + (r + j) * cols + c + i]
	var turn := func(x: int) -> int: return ((x + 384) & 255) - 128
	var d := Vector2(turn.call(far.call(-4, 0) - far.call(4, 0)), turn.call(far.call(0, -6) - far.call(0, 6)))
	return d.normalized() if d.length() >= 1.0 else Vector2(0.8, 0)


func stream(view: Rect2, all: bool) -> void:
	## A chunk a tick at most, or all at once behind the closed screen.
	var c := Vector2(CHUNK) * cell
	var near := view.grow_individual(90, 40, 90, 60)
	var left := 99 if all else 1
	for y in range(maxi(0, floori(near.position.y / c.y)), mini(ceili(float(rows) / CHUNK.y), floori(near.end.y / c.y) + 1)):
		for x in range(maxi(0, floori(near.position.x / c.x)), mini(ceili(float(cols) / CHUNK.x), floori(near.end.x / c.x) + 1)):
			if left > 0 and not chunks.has(Vector2i(x, y)):
				_raise(Vector2i(x, y))
				left -= 1
	for k: Vector2i in chunks.keys():
		if not view.grow(330).intersects(Rect2(Vector2(k) * c, c)):
			for s: Strip in chunks[k].values():
				s.queue_free()
			chunks.erase(k)


func _raise(k: Vector2i) -> void:
	var got := {}
	for r in range(k.y * CHUNK.y, mini(rows, (k.y + 1) * CHUNK.y)):
		var a := r * cols + k.x * CHUNK.x
		var row := v.slice(a, mini((r + 1) * cols, a + CHUNK.x))
		if row.count(0) == row.size():
			continue
		var s := Strip.new()
		s.of = self
		s.r = r
		s.c0 = k.x * CHUNK.x
		s.position = Vector2(s.c0 * cell.x, r * cell.y + cell.y)
		s.material = mat
		region.world.add_child(s)
		got[r] = s
	chunks[k] = got


func _again(i: int) -> void:
	var r := i / cols
	var k := Vector2i(i % cols / CHUNK.x, r / CHUNK.y)
	if chunks.has(k) and chunks[k].has(r):
		chunks[k][r].queue_redraw()


func mows(m: Dictionary) -> void:
	## His blade comes down: what it reaches is cut, and now and then something lay in it.
	var p := region.hero.global_position
	var far := float(m["reach_tiles"]) * Game.TILE + 6.0
	var fell := 0
	for r in range(maxi(0, floori((p.y - far) / cell.y) - 1), mini(rows, ceili((p.y + far) / cell.y) + 1)):
		for c in range(maxi(0, floori((p.x - far) / cell.x) - 1), mini(cols, ceili((p.x + far) / cell.x) + 1)):
			var i := r * cols + c
			if v[i] == 0 or cut.has(i) or not Hero.sweeps(m, region.hero.dir, spot(c, r) - p):
				continue
			cut[i] = Game.now()
			_again(i)
			fell += 1
			var tint: Array = TINTS[(v[i] - 1) / 3]
			for j in 2:
				blades.fly(spot(c, r) + Vector2(randf_range(-6, 6), 0), (spot(c, r) - p).normalized(), tint[j])
			if randf() < 0.012:
				region.find(spot(c, r))


func frees(g: Dictionary) -> void:
	free.append([g, 0.0, g["r"] * GREENS])


func takes(g: Dictionary) -> void:
	free = free.filter(func(x: Array) -> bool: return not is_same(x[0], g))


func _physics_process(dt: float) -> void:
	if not is_instance_valid(region.hero) or region.camera == null:
		return
	var t := Game.now()
	var lio := region.hero.global_position
	if steps.is_empty() or steps[0][0].distance_to(lio) > 5.0:
		steps.push_front([lio, t])
	else:
		steps[0][1] = t
	while steps.size() > 18 or (steps.size() > 1 and t - steps.back()[1] > TRAIL):
		steps.pop_back()
	if region.hero.velocity.length() > 40.0 and t - rustled > 130 and hides(lio):
		rustled = t
		var tint: Array = TINTS[(v[at(lio + Vector2(0, 3))] - 1) / 3]
		blades.fly(lio + Vector2(randf_range(-7, 7), 0), -region.hero.velocity.normalized(), tint[randi() % 2])
	for x in free:
		x[1] = minf(x[2], x[1] + 260.0 * dt)
	gust = move_toward(gust, GUST.get(region.weather, 1.0), dt / Region.FADE)
	if Engine.get_physics_frames() % 30 == 0:
		for i: int in cut.keys():
			if t - cut[i] > GROWS and spot(i % cols, i / cols).distance_to(lio) > AWAY:
				cut.erase(i)
				_again(i)


func sows(p: Scenery.Plant) -> void:
	var k := Vector2i((p.position + Vector2(p.src.size.x / 2.0, 0)) / Vector2(32, 24))
	p.set_meta("bed", k)
	if not plants.has(k):
		plants[k] = []
	plants[k].append(p)


func reaps(p: Scenery.Plant) -> void:
	var k: Vector2i = p.get_meta("bed")
	plants[k].erase(p)
	if plants[k].is_empty():
		plants.erase(k)
	bent.erase(p)


func _bends(feet: PackedVector4Array) -> void:
	## The flowers give way as the grass does (shaders/tallgrass.gdshader): away from whoever walks in them, and behind him they swing and settle. Twelve times a second.
	var now := {}
	for f in feet:
		var c := Vector2i(Vector2(f.x, f.y) / Vector2(32, 24))
		for y in range(c.y - 1, c.y + 2):
			for x in range(c.x - 1, c.x + 2):
				for p: Scenery.Plant in plants.get(Vector2i(x, y), []):
					var dx := p.position.x + p.src.size.x / 2.0 - f.x
					var dy := p.position.y - f.y
					if absf(dx) >= 21.0 or dy <= -10.0 or dy >= 14.0:
						continue
					var q: Array = now.get(p, [0.0, 0])
					q[0] += (6.0 if dx > 0.0 else -6.0) * (1.0 - absf(dx) / 25.0) * f.z
					if absf(dx) < 9.0 and dy > -6.0 and dy < 5.0:
						q[1] = maxi(q[1], int(f.w) % 4)
					now[p] = q
	for p: Scenery.Plant in bent:
		if not now.has(p):
			p.feels(0.0, 0)
	for p: Scenery.Plant in now:
		p.feels(now[p][0], now[p][1])
	bent = now


func _process(_dt: float) -> void:
	if region.camera == null:
		return
	var t := Game.now()
	var view := region.sees().grow(30)
	var feet := PackedVector4Array()
	for s in steps:
		var a := float(t - s[1]) / 1000.0              # it springs back, past where it stood, and settles
		feet.append(Vector4(s[0].x, s[0].y, exp(-3.6 * a) * cos(16.3 * a), 2.0 if a < 0.2 else 1.0 if a < 0.45 else 0.0))
	for f in get_tree().get_nodes_in_group("foe") + get_tree().get_nodes_in_group("drop"):
		if feet.size() < FEET and view.has_point(f.global_position):
			feet.append(Vector4(f.global_position.x, f.global_position.y, 1, 6.0 if f is Foe and f.hunts() else 2.0 if f is Foe else 1.0))
	if t >= bends_at:
		bends_at = t + 83
		_bends(feet)
	var from := PackedVector4Array()
	var wide := PackedVector4Array()
	for m: Boss.Marker in get_tree().get_nodes_in_group("marker"):
		if m.is_visible_in_tree() and view.grow(120).has_point(m.global_position):
			for b: Array in under(m):
				if from.size() < BLOWS:
					from.append(Vector4(b[0].x, b[0].y, b[1].x, b[1].y))
					wide.append(Vector4(b[2], 0, 0, 0))
	var green := PackedVector4Array()
	for x in free:
		if green.size() < CAMPS:
			green.append(Vector4(x[0]["at"].x, x[0]["at"].y, x[1], 0))
	for q in [["feet", "foot", feet, FEET], ["blows", "blow_at", from, BLOWS], ["", "blow_r", wide, BLOWS], ["camps", "camp", green, CAMPS]]:
		if q[0] != "":
			mat.set_shader_parameter(q[0], q[2].size())
		q[2].resize(q[3])
		mat.set_shader_parameter(q[1], q[2])
	mat.set_shader_parameter("now", t / 1000.0)
	mat.set_shader_parameter("gust", gust)
	mat.set_shader_parameter("winter", 1.0 if region.snowed else 0.0)


static func under(m: Boss.Marker) -> Array:
	## The ground that a warning covers, as broad lines: [from, to, how far to either side].
	var p := m.global_position
	if m.bands:
		return Array(m.bands).map(func(b: Vector2) -> Array: return [p, p + b, m.radius])
	if m.line:
		return [[p, p + m.line, maxf(m.radius, m.head)]]
	if m.wide > 0.0:
		return [[p, p + m.ahead * Vector2(1, m.lean) * m.radius * 0.5, m.radius * 0.6]]
	return [[p, p, m.lids.x if m.lids else m.radius]]


class Strip extends Node2D:
	## One row of one chunk. It is drawn once, all of it standing straight, and the shader does the rest.
	var of: Meadow
	var r := 0
	var c0 := 0

	func _draw() -> void:
		var up := of.size
		for c in range(c0, mini(of.cols, c0 + CHUNK.x)):
			var i := r * of.cols + c
			if of.v[i] == 0:
				continue
			var p := of.spot(c, r)
			draw_texture_rect_region(of.sheet, Rect2(p - position - Vector2(up.x / 2.0, up.y - 1.0), up), Rect2(5.0 * up.x, ((of.v[i] - 1) * 4 + (Meadow._luck(c, r) >> 6) % 4) * up.y, up.x, up.y),
				Color(p.x, p.y, of.v[i + of.n] / 256.0, (of.v[i + 2 * of.n] - 128) / 127.0 + (10.0 if of.cut.has(i) else 0.0)), false, false)


class Blades extends Node2D:
	## Blades of grass in the air.
	const FLIES := 620.0                               # ms
	var all := []                                      # [from, way, high, when, colour]

	func fly(from: Vector2, way: Vector2, tint: Color) -> void:
		if all.size() < 90:
			all.append([from, way * randf_range(6, 26) + Vector2(randf_range(-9, 9), randf_range(-4, 4)), randf_range(10, 25), Game.now() - randi() % 60, tint])

	func _process(_dt: float) -> void:
		if not all.is_empty():
			all = all.filter(func(b: Array) -> bool: return Game.now() - b[3] < FLIES)
			queue_redraw()

	func _draw() -> void:
		for b in all:
			var u: float = (Game.now() - b[3]) / FLIES
			var p: Vector2 = b[0] + b[1] * (1.0 - (1.0 - u) * (1.0 - u)) - Vector2(0, 5.0 + 4.0 * b[2] * u * (1.0 - u))
			draw_rect(Rect2(p.round(), [Vector2(1, 3), Vector2(2, 2), Vector2(3, 1), Vector2(2, 2)][int(u * 9.0 + b[2]) % 4]), b[4])
