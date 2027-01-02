class_name Region
extends Level
## A huge map (art/src/maps, sprites/overworld/<id>.json with a "piece"): 6144 x 2880 px, of which only what lies round the view is
## there: the ground in pieces, what stands on it in cells, the shadows of the hunting grounds near by. Day, afternoon and night go by,
## each with its weather. A hunting ground fills up again; its shadows leave gold, XP and things (Purse).

const Folks := preload("res://scripts/levels/overworld.gd")
const SEE_THROUGH := preload("res://shaders/seethrough.gdshader")
const CELL := Vector2i(320, 240)
const TIMES := ["day", "afternoon", "night"]
const LASTS := [240, 180, 240]                         # s: so long each of them is
const FADE := 5.0                                      # s: from one light or weather to the next
const BACK := 6000                                     # ms: until a fallen shadow of a camp comes out of a den again, and up to 2.5 s more; three times that if Lio has left it
const PRESS := 6                                       # so many of them are after him at a time while he fights there (three strike, Foe.AT_ONCE)
const STIRS := 6000                                    # ms: so long after the last blow the others are awake,
const FORGETS := 40000                                 # and so long after it the fire has lost what light it had
const WARMS := 50                                      # so many have to fall until the fire burns warm,
const WARM := 30000                                    # ms: so long,
const BREATH := 8000                                   # and so long it is quiet then
const LEARNS := 0.25                                   # there are so many of them that each counts for so much of what the book of numbers says (docs/systems/progression.md): of XP,
const EARNS := 0.4                                     # of gold,
const HURTS := 0.35                                    # and of what a blow costs him
const MENDS := 0.01                                    # so much of his health comes with a mote of light
const NEAR := 460.0                                    # px round a hunting ground: from here its shadows are there,
const FAR := 900.0                                     # and from here they are not
const LAMPS := 48                                      # as many as shaders/hour.gdshader has room for
const NIGHTLY := 1.5                                   # so much more a shadow leaves at night
const STOPS := 150                                     # ms he stands at a lantern post or on a lair before it opens

static var went := 0.0                                 # s of the days gone by, over all huge maps
static var asked := ""                                 # a weather asked for (tests, pictures)

var area_id := "wickhaven"
var d: Dictionary
var pieces := {}                                       # Vector2i -> Piece
var cells := {}                                        # Vector2i -> [indices of things, the pieces of the outlines that run there: from, to, from, to, ...]
var outlines := []                                     # [Rect2, PackedVector2Array]: all that stops one, and the holes in it
var waiting := []                                      # [Piece, layer, z, material, name]: pictures of the ground still to be laid, one a tick
var up := {}                                           # Vector2i -> [nodes]: the cells that are there
var sways := {}                                        # the kinds of things that bend (Scenery.Plant)
var grounds := []                                      # {"at", "r", "level", "kinds", "spots", "foes": [Foe or null], "back": [ms]}
var known: Array[Foe] = []                             # one of each kind that lives here, never seen: so its pictures are there before it is met
var tall := {}                                         # Sprite2D -> its box in the picture
var covering: ShaderMaterial
var sheet: Texture2D
var drops: Texture2D                                   # held here, and the small map: the HUD draws them
var small: Texture2D
var white: Texture2D
var snowed := false
var time := ""
var weather := ""
var was := {}                                          # the light as it is now: mul, add, grey, night, snow, wet, fog
var shaded := ""
var shade_k := 0.0
var mats := {}
var hour: ShaderMaterial
var fog: ShaderMaterial
var falls: Falls
var lit: CanvasLayer
var lamps := []                                        # [its pool: x, y, how far it reaches, how high the flame is; its colour, and how strong it is]
var life: Life
var tags: Tags                                         # names, levels and bars of health over their heads
var meadow: Meadow
var gates := []                                        # [Sprite2D, shape, when]
var first := true
var here := ""
var camp := {}                                         # the one of `grounds` that he stands in
var hunters := 0                                       # so many shadows are after him
var circles := []                                      # lantern posts and lairs: [where, how wide, what happens there, since when he has stood in it (-1: that is done, he has to leave it first)]
var free_at := Vector2.ZERO                            # where he last stood free


func _ready() -> void:
	d = Game.data("overworld/%s.json" % area_id)
	Game.tod = 0
	setup_world()
	sheet = Game.tex(d["props_sheet"])
	white = Game.tex(d["props_snow"])
	drops = Game.tex("overworld/drops.png")
	small = Game.tex(d["small"])
	for k in d.get("sways", []):
		sways[int(k)] = true
	covering = ShaderMaterial.new()
	covering.shader = SEE_THROUGH
	for n in ["water", "shade", "snow", "wet"]:
		mats[n] = ShaderMaterial.new()
		mats[n].shader = load("res://shaders/%s.gdshader" % {"water": "regionwater", "shade": "shade", "snow": "settles", "wet": "settles"}[n])
	mats["wet"].set_shader_parameter("puddle", true)
	mats["water"].set_shader_parameter("tones", PackedColorArray(d["water_colours"].map(func(c: String) -> Color: return Color(c))))
	_sort()
	for r in [[-20, 0, 20, d["size"][1]], [d["size"][0], 0, 20, d["size"][1]], [0, -20, d["size"][0], 20], [0, d["size"][1], d["size"][0], 20]]:
		block(r)
	for g in d["grounds"]:
		grounds.append({"name": g["name"], "at": Vector2(g["at"][0], g["at"][1]), "r": float(g["r"]), "level": int(g["level"]), "tame": g.has("tame"), "kinds": g["kinds"], "spots": g["spots"],
			"foes": g["spots"].map(func(_s): return null), "back": g["spots"].map(func(_s): return 0), "doing": g.get("doing", []),
			"dens": g["dens"].map(func(p): return Vector2(p[0], p[1])), "there": false, "stir": -FORGETS, "next": 0, "fell": 0, "free": 0, "quiet": 0})
	_doors()
	_places()
	for f in d["falls"]:
		var s := Fall.new()
		s.f = f
		s.texture = Game.tex(f["sheet"])
		s.centered = false
		s.region_enabled = true
		s.region_rect.size = Vector2(f["size"][0], f["size"][1])
		s.position = Vector2(f["pos"][0], f["base"])
		s.offset = Vector2(0, f["pos"][1] - f["base"])
		world.add_child(s)
	for l in d["lamps"]:
		lamps.append([Vector4(l[0], l[1], l[2], l[4]), Color(Color(l[3]), l[5])])
	for p in d["posts"]:
		lamps.append([Vector4(p[0] + 6, p[1] - 4, 92, 17), Color(Color8(0xFF, 0xD8, 0x8C), 0.86)])
	var at: Array = d["spawns"].get(spawn_name, d["spawns"]["start"])
	if spawn_name == "border" and not Game.arrives.is_empty():         # on the road, where he left the other region (Game.cross)
		add_hero(Game.arrives["at"], Game.arrives["dir"])
	else:
		add_hero(Vector2(at[0], at[1]) if spawn_name != "back" or Game.return_at == Vector2.ZERO else Game.return_at, 2)
	hero.round_foot()
	hero.strengthen()
	_sky()
	life = Life.new()
	life.setup(self)
	add_child(life)
	tags = Tags.new()
	tags.setup(self)
	meadow = Meadow.new()
	meadow.setup(self)
	add_child(meadow)
	if d.has("wade"):
		var w := Wades.new()
		w.setup(self)
		add_child(w)
	add_camera(Rect2(Vector2.ZERO, Vector2(d["size"][0], d["size"][1])), d["name"])
	hud.region = self
	Game.purse.gained.connect(_grown)
	_day(true)
	_stream()
	hero._animate()                                      # (the game stands still until the screen has opened: by then he looks the right way, and everybody is where he is)
	life._process(0.0)
	first = false
	_know()


func _exit_tree() -> void:
	Game.purse.keep()
	for f in known:
		f.free()


static func needs(area: String, at: Vector2) -> Array[String]:
	## The pictures without which the region can't be shown to one who stands there: Game.cross fetches them one by one before it is opened.
	var d_: Dictionary = Game.data("overworld/%s.json" % area)
	var got: Array[String] = []
	for p: String in [d_["props_sheet"], d_["props_snow"], d_["small"], "overworld/drops.png"]:
		got.append(Game.SPRITES + p)
	var v := Game.view()
	var near := Rect2((at - v / 2.0).clamp(Vector2.ZERO, Vector2(d_["size"][0], d_["size"][1]) - v), v).grow(240)
	var size := Vector2(d_["piece"][0], d_["piece"][1])
	for layer: String in d_["layers"]:
		for k: String in d_["layers"][layer]:
			var q := k.split("-")
			if near.intersects(Rect2(Vector2(int(q[0]), int(q[1])) * size, size)):
				got.append("%soverworld/%s/%s-%s.png" % [Game.SPRITES, area, layer, k])
	var shadows: Dictionary = Game.data("enemies/shadows.json")
	for g: Dictionary in d_["grounds"]:
		for k: String in g["kinds"]:
			var p: String = Game.SPRITES + shadows[k]["sheet"] if shadows.has(k) else ""
			if p != "" and p not in got:
				got.append(p)
	for p: Dictionary in d_["people"]:
		if Game.SPRITES + p["sheet"] not in got:
			got.append(Game.SPRITES + p["sheet"])
	return got


func _hour_light() -> Color:
	## What light lies on things now, for a picture that stands beside the map (ui/road.gd).
	var m: Variant = was.get("mul")
	return Color(m.x, m.y, m.z).clamp() if m is Vector3 else m if m is Color else Color.WHITE


func _know() -> void:
	for g in grounds:
		for k in g["kinds"]:
			if known.all(func(f): return f.kind != k):
				var f := Foe.of(k)
				world.add_child(f)                      # (it loads them as it comes in)
				world.remove_child(f)
				known.append(f)


## ---- what is there

func _sort() -> void:
	## Every thing, and every piece of an outline, into the cells that it lies in.
	var K: Array = d["kinds"]
	var things: Array = d["things"]
	for i in things.size():
		var q: Array = things[i]
		var low := int(q[3])
		if q[2] + K[q[0]][3] - q[3] > 40:                  # a pier lies on the line where it begins, and reaches far down from there
			low = int(q[2] + K[q[0]][3] / 2.0)
		_cell(Vector2i(int(q[1] + K[q[0]][2] / 2.0) / CELL.x, low / CELL.y))[0].append(i)
	for r: Array in d["walls"]:
		var ring := PackedVector2Array()
		var a := Vector2(r[-2], r[-1])
		var whole := Rect2(a, Vector2.ZERO)
		for i in range(0, r.size(), 2):
			var b := Vector2(r[i], r[i + 1])
			var q := Rect2(a, Vector2.ZERO).expand(b)
			for y in range(int(q.position.y) / CELL.y, int(q.end.y) / CELL.y + 1):
				for x in range(int(q.position.x) / CELL.x, int(q.end.x) / CELL.x + 1):
					_cell(Vector2i(x, y))[1].append_array([a, b])
			ring.append(b)
			whole = whole.expand(b)
			a = b
		outlines.append([whole, ring])


func shut(p: Vector2) -> bool:
	## Is there something that nobody can stand in? Counted here, edge by edge: Geometry2D.is_point_in_polygon errs wherever its ray runs through a corner of the outline, and on
	## such a spot in the open grass Lio was put back again and again, for as long as he ran on.
	var inside := false
	for o in outlines:
		if o[0].has_point(p):
			var a: Vector2 = o[1][-1]
			for b: Vector2 in o[1]:
				if (b.y > p.y) != (a.y > p.y) and p.x < (a.x - b.x) * (p.y - b.y) / (a.y - b.y) + b.x:
					inside = not inside
				a = b
	return inside


func _cell(c: Vector2i) -> Array:
	if not cells.has(c):
		cells[c] = [[], []]
	return cells[c]


func sees() -> Rect2:
	var v := Game.view()
	return Rect2(camera.global_position - v / 2.0, v)


func _stream() -> void:
	## A piece and two cells a tick at most, or all at once behind the closed screen.
	var v := sees()
	var size := Vector2(d["piece"][0], d["piece"][1])
	var near := v.grow(240)
	var left := 99 if first else 1
	for y in range(maxi(0, int(near.position.y / size.y)), ceili(minf(near.end.y, d["size"][1]) / size.y)):
		for x in range(maxi(0, int(near.position.x / size.x)), ceili(minf(near.end.x, d["size"][0]) / size.x)):
			if left > 0 and not pieces.has(Vector2i(x, y)):
				var p := Piece.new()
				p.of = self
				p.key = Vector2i(x, y)
				p.position = Vector2(x, y) * size
				add_child(p)
				pieces[p.key] = p
				left -= 1
	for k: Vector2i in pieces.keys():
		if not v.grow(620).intersects(Rect2(Vector2(k) * size, size)):
			pieces[k].queue_free()
			pieces.erase(k)
	while not waiting.is_empty():
		var w: Array = waiting.pop_front()
		if is_instance_valid(w[0]) and w[0].put(w[1], w[2], w[3], w[4]) and not first:
			break
	var c := Vector2(CELL)
	near = v.grow_individual(150, 180, 150, 200)         # (what is tall stands below the picture, and still looks into it; a pier begins above it, and still reaches into it)
	left = 999 if first else 2
	for y in range(maxi(0, int(near.position.y / c.y)), int(near.end.y / c.y) + 1):
		for x in range(maxi(0, int(near.position.x / c.x)), int(near.end.x / c.x) + 1):
			var k := Vector2i(x, y)
			if left > 0 and cells.has(k) and not up.has(k):
				_raise(k)
				left -= 1
	for k: Vector2i in up.keys():
		if not v.grow_individual(420, 330, 420, 470).intersects(Rect2(Vector2(k) * c, c)):
			for n: Node in up[k]:
				tall.erase(n)
				if n is Scenery.Plant:
					meadow.reaps(n)
				n.queue_free()
			up.erase(k)
	meadow.stream(v, first)


func _raise(k: Vector2i) -> void:
	var nodes := []
	for i in cells[k][0]:
		nodes.append(_thing(d["things"][i]))
	if not cells[k][1].is_empty():
		var walls := StaticBody2D.new()
		var s := CollisionShape2D.new()
		s.shape = ConcavePolygonShape2D.new()
		s.shape.segments = PackedVector2Array(cells[k][1])
		walls.add_child(s)
		add_child(walls)
		nodes.append(walls)
	up[k] = nodes


func _thing(q: Array) -> Node2D:
	var r: Array = d["kinds"][q[0]]
	if sways.has(int(q[0])):                           # one walks through it, and it gives way
		var p := Scenery.Plant.new()
		p.tex = white if snowed else sheet
		p.src = Rect2(r[0], r[1], r[2], r[3])
		p.position = Vector2(q[1], q[3])
		p.top = float(q[2] - q[3])
		world.add_child(p)
		meadow.sows(p)
		return p
	var s := prop(white if snowed else sheet, Rect2(r[0], r[1], r[2], r[3]), Vector2(q[1], q[2]), q[3])
	if r[3] >= 40:
		tall[s] = Rect2(q[1], q[2], r[2], r[3]) if q.size() < 6 else Rect2(q[4], q[2], q[5], r[3])          # (a strip of something: all of it)
	return s


func _doors() -> void:
	for g in d["doors"]:
		var b: Array = g["block"]
		block(b)
		gates.append([_thing(g["thing"]), blocks.get_child(-1), g["when"]])


static func _entry(p: Dictionary) -> Dictionary:
	## A person on a map gives only a sheet, a place and a facing: the rest comes from the cast.
	var cast: Dictionary = Game.data("npc/cast.json")
	for c: Dictionary in cast["people"] + cast["companions"]:
		if c["sheet"] == p["sheet"]:
			var e := c.duplicate()
			e.merge(p, true)
			return e
	return p


func _places() -> void:
	var react: Dictionary = Game.data("overworld/react.json")
	for p in d["posts"]:
		var at := Vector2(p[0], p[1])
		var lan := Scenery.Lantern.new()
		lan.setup(at, react["post"])
		world.add_child(lan)
		_step_in(at + Vector2(0, 6), 11, func(): hud.open_map(true))
	for l in d["lairs"]:
		var at := Vector2(l["at"][0], l["at"][1])
		var ex: Dictionary = Game.data("extras/extras.json")["rune"]
		var r := Sprite2D.new()                         # a circle of light in the ground: here one goes down to it
		r.texture = Game.tex(ex["index"])
		r.position = at
		r.z_index = -6
		var m := ShaderMaterial.new()
		m.shader = Folks.LAVA
		m.set_shader_parameter("ramp", Game.tex(ex["ramp"]))
		m.set_shader_parameter("steps_per_s", float(ex["steps_per_s"]))
		r.material = m
		add_child(r)
		_step_in(at, 12, func(): _down(l["boss"], at))
	for e in d["exits"]:
		var r: Array = e["rect"]
		var a := Area2D.new()
		var s := CollisionShape2D.new()
		s.shape = RectangleShape2D.new()
		s.shape.size = Vector2(r[2], r[3])
		s.position = Vector2(r[0] + r[2] / 2.0, r[1] + r[3] / 2.0)
		a.add_child(s)
		a.collision_mask = Actor.LIO
		add_child(a)
		a.body_entered.connect(func(body): if body is Hero: Game.cross(area_id, e, body, _hour_light()))
	for c in d["chests"]:
		var ch := Scenery.Chest.new()
		ch.setup(Vector2(c["pos"][0], c["pos"][1]), react["chest"])
		var key := "%s %s" % [area_id, ch.rest]
		ch.loot = Game.opened.get(key, -1) != day()
		ch.emptied = not ch.loot                       # he has been here today
		ch.looted.connect(func():
			Game.opened[key] = day()
			_chest(ch.rest))
		world.add_child(ch)
		ch.set_meta("key", key)
		ch.add_to_group("chest")
		block([ch.rest.x - 9, ch.rest.y - 6, 18, 6])


func _step_in(at: Vector2, r: float, then: Callable) -> void:
	circles.append([at, r + 5.0, then, 0])


func _opens() -> void:
	## A lantern post and a lair open for one who stops there: not for whoever runs past, nor while shadows are after him. In a fight one dodges over such a place.
	for c in circles:
		if hero.dead or hero.position.distance_to(c[0]) > c[1]:
			c[3] = 0
		elif c[3] < 0:
			continue
		elif hero.velocity.length() > 20.0 or not hero.swing.is_empty() or hero.arts.doing >= 0:
			c[3] = 0
		elif c[3] == 0:
			c[3] = Game.now()
		elif Game.now() - c[3] > STOPS:
			c[3] = -1
			if hunters > 0:
				hud.tell("Not while somebody is after you", Color8(0xFF, 0xB0, 0x90), "")
			else:
				c[2].call()


func _down(boss: String, at: Vector2) -> void:
	Game.return_area = area_id
	Game.return_at = at + Vector2(0, 46)
	Game.go("arena", "start", boss)


## ---- the days

func day() -> int:
	return int(went) / (LASTS[0] + LASTS[1] + LASTS[2])


static func hour_of(s: float) -> int:
	var t := fmod(s, LASTS[0] + LASTS[1] + LASTS[2])
	return 0 if t < LASTS[0] else 1 if t < LASTS[0] + LASTS[1] else 2


func sky_at(s: float) -> String:
	## The first day is as the map's forecast has it, and every other one as it comes.
	var i := hour_of(s)
	var n := int(s) / (LASTS[0] + LASTS[1] + LASTS[2])
	if n == 0:
		return d["sky"]["forecast"][TIMES[i]]
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([area_id, n, i])
	return ["clear", "clear", "rain", "snow", "fog", "storm"][rng.randi() % 6]


func rest() -> void:
	## By a lantern post: until the next time of the day, and well again.
	var i := hour_of(went)
	var start: int = [0, LASTS[0], LASTS[0] + LASTS[1]][i]
	went += start + LASTS[i] - fmod(went, LASTS[0] + LASTS[1] + LASTS[2]) + 0.01
	hero.hp = hero.max_hp
	Game.hero_hp = hero.hp


func _light() -> Dictionary:
	## What it should be like at this hour, in this weather.
	var a: Dictionary = d["sky"]["times"][time]
	var b: Dictionary = d["sky"]["weathers"][weather]
	var v := func(x: Array) -> Vector3: return Vector3(x[0], x[1], x[2])
	return {"mul": v.call(a["mul"]) * v.call(b["mul"]), "add": (v.call(a["add"]) + v.call(b["add"])) / 255.0, "grey": float(b["grey"]),
		"night": 1.0 if time == "night" else 0.0,
		"snow": 1.0 if weather == "snow" else 0.0, "wet": 1.0 if weather in ["rain", "storm"] else 0.0, "fog": 1.0 if weather == "fog" else 0.0}


func _sky() -> void:
	var over := func(n: int, m: ShaderMaterial) -> void:
		var l := CanvasLayer.new()
		l.layer = n
		var r := ColorRect.new()
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.material = m
		l.add_child(r)
		add_child(l)
	hour = ShaderMaterial.new()
	hour.shader = load("res://shaders/hour.gdshader")
	over.call(2, hour)
	lit = CanvasLayer.new()                            # the lit windows, over the dark
	lit.layer = 3
	lit.follow_viewport_enabled = true
	add_child(lit)
	fog = ShaderMaterial.new()
	fog.shader = load("res://shaders/fogbank.gdshader")
	fog.set_shader_parameter("banks", Game.tex("overworld/sky/fog.png"))
	over.call(4, fog)
	var l := CanvasLayer.new()
	l.layer = 5
	falls = Falls.new()
	l.add_child(falls)
	add_child(l)


func _day(at_once := false, dt := 0.0) -> void:
	var t: String = TIMES[hour_of(went)]
	var w := sky_at(went) if asked == "" else asked
	if t != time or w != weather:
		if t == "day" and time != "" and t != time:
			for ch in get_tree().get_nodes_in_group("chest"):
				if Game.opened.get(ch.get_meta("key"), -1) != day():
					ch.fill()
		time = t
		weather = w
		falls.kind = w
		falls.dim = t == "night"
		if at_once:
			life.turn(true)
		for g in gates:
			var shut: bool = time in g[2]
			g[0].visible = shut
			g[1].set_deferred("disabled", not shut)
		if not at_once:
			hud.show_title({"day": "Morning", "afternoon": "Afternoon", "night": "Night"}[time])
	var goal := _light()
	for k in goal:
		if at_once or not was.has(k):
			was[k] = goal[k]
		elif goal[k] is Vector3:
			was[k] = was[k].move_toward(goal[k], dt / FADE)
		else:
			was[k] = move_toward(was[k], goal[k], dt / FADE)
	for k in ["mul", "add", "grey", "night"]:
		hour.set_shader_parameter(k, was[k])
	mats["snow"].set_shader_parameter("amount", was["snow"])
	mats["wet"].set_shader_parameter("amount", was["wet"])
	mats["water"].set_shader_parameter("rains", was["wet"] > 0.5)
	fog.set_shader_parameter("amount", was["fog"])
	fog.set_shader_parameter("colour", Color8(0xD2, 0xDA, 0xEE).lerp(Color8(0x5E, 0x68, 0xA4), was["night"]))
	falls.much = 1.0 if at_once else move_toward(falls.much, 1.0, dt / FADE) if falls.shown == falls.kind else move_toward(falls.much, 0.0, dt / 1.5)
	if falls.much <= 0.0 or at_once:
		falls.shown = falls.kind
	# the shadows go out before they lie another way
	var way := "shade-afternoon" if time == "afternoon" else "shade-day"
	var strong := 1.0 if weather == "clear" and time != "night" else 0.75 if weather == "snow" else 0.6
	if way != shaded:
		shade_k = 0.0 if at_once else move_toward(shade_k, 0.0, dt / FADE * 2.0)
		if shade_k <= 0.0:
			shaded = way
			for p: Piece in pieces.values():
				p.shade()
	if way == shaded:
		shade_k = strong if at_once else move_toward(shade_k, strong, dt / FADE * 2.0)
	mats["shade"].set_shader_parameter("strength", shade_k)
	if snowed != (was["snow"] > 0.5):
		snowed = not snowed
		for k in up:
			for n in up[k]:
				if n is Sprite2D:
					n.texture = white if snowed else sheet
		for g in gates:
			g[0].texture = white if snowed else sheet
	for p: Piece in pieces.values():
		p.dress()


func _lamps(corner: Vector2) -> void:
	## Every pool of light in the view (the busiest one has 26); the first is Lio's own.
	var at := [Vector4(hero.global_position.x, hero.global_position.y - 6, 84, 0)]
	var col := [Vector4(1.0, 0.88, 0.64, 0.62)]
	if was["night"] > 0.0:
		var v := sees()
		for l in lamps:
			if at.size() < LAMPS and v.grow_individual(l[0].z, l[0].z, l[0].z, l[0].z + l[0].w).has_point(Vector2(l[0].x, l[0].y)):
				at.append(l[0])
				col.append(Vector4(l[1].r, l[1].g, l[1].b, l[1].a))
	hour.set_shader_parameter("lamps", at.size() if was["night"] > 0.0 else 0)
	while at.size() < LAMPS:
		at.append(Vector4.ZERO)
		col.append(Vector4.ZERO)
	hour.set_shader_parameter("lamp_at", PackedVector4Array(at))
	hour.set_shader_parameter("lamp_col", PackedVector4Array(col))
	hour.set_shader_parameter("corner", corner)
	hour.set_shader_parameter("view", Game.view())
	fog.set_shader_parameter("corner", corner)
	fog.set_shader_parameter("view", Game.view())
	falls.corner = corner
	falls.wind = falls.wind.lerp(meadow.wind(corner + Game.view() / 2.0), 0.02)


## ---- the hunting grounds: each is a camp of the shadows (art/src/maps/camps.py)
## Lio comes to stay and never has to run after them: whoever falls comes out of a den again a few seconds later, and as long as he fights there, the next ones come to him.
## Every one that falls gives the fire a little of its light. When it has enough it burns warm: what they had gathered lies there, and for a while they come twice as fast to put
## it out, and leave twice as much. Then it is quiet for a breath, and the Night's fire burns again.

func _hunt() -> void:
	var t := Game.now()
	var p := hero.global_position
	var one := true                                    # one a tick
	var hard := 1
	var nearest := INF
	var sight := (60.0 if weather == "fog" else 96.0) * (0.6 if meadow.hides(p) else 1.0)          # in the tall grass they see him late,
	camp = {}
	hunters = 0
	for g in grounds:
		var far: float = p.distance_to(g["at"])
		var inside: bool = ((p - g["at"]) / Vector2(1, 0.68)).length() < g["r"] + 60.0
		if inside:
			camp = g
		if g["free"] > 0 and t >= g["free"]:
			_burns(g, false)
		if far - g["r"] < nearest:
			nearest = far - g["r"]
			hard = g["level"]
			here = g["name"] if nearest < 60.0 else ""
		if far > g["r"] + NEAR and not g["there"]:
			continue
		var warm: bool = g["free"] > 0
		var hunt := 0                                  # so many of them are after him,
		var packs := {}                                # from these dens,
		var next: Foe = null                           # and that one will be the next
		var near := INF
		g["there"] = false
		for i in g["foes"].size():
			var f: Variant = g["foes"][i]
			if f != null and not is_instance_valid(f):
				g["foes"][i] = null
				f = null
			if f == null:
				if one and far < g["r"] + NEAR and t >= maxi(g["back"][i], g["quiet"] if g["back"][i] > 0 else 0):
					var spot := Vector2(g["spots"][i][0], g["spots"][i][1])
					if g["back"][i] == 0 or inside or spot.distance_to(p) > 200.0:
						one = false
						g["foes"][i] = _wake(g, i, spot, _den(g, p) if g["back"][i] > 0 and inside else spot, g["back"][i] > 0)
						g["there"] = true
				continue
			g["there"] = true
			if f.dead:
				if not f.has_meta("paid"):
					f.set_meta("paid", true)
					g["back"][i] = t + int((BACK + randi() % 2500) * (0.45 if warm else 1.0) if inside else BACK * 3.0)
					_pay(g["level"], f.global_position, (2.0 if warm else 1.0) * _tough(f))
					g["stir"] = t
					if not warm:
						g["fell"] += 1
						if g["fell"] >= WARMS:
							_burns(g, true)
			elif far > g["r"] + FAR:
				f.queue_free()
				g["foes"][i] = null
				g["back"][i] = 0
			else:
				f.aggro = sight * (0.45 if f.asleep() else 1.0)                                    # and who sleeps only when he is close
				f.roused = f.roused and inside
				if f.hunts():
					hunt += 1
					packs[f.duty.get("den", -1)] = true
		hunters += hunt
		if hunt > 0:
			g["stir"] = t
		elif g["fell"] > 0 and t > g["stir"] + FORGETS:
			g["fell"] = 0
		if inside and t < g["stir"] + STIRS and t >= g["next"] and hunt < PRESS + (3 if warm else 0):
			for f in g["foes"]:                        # who lives in the same den as one of them comes first, then whoever is nearest
				if f != null and is_instance_valid(f) and not f.dead and not f.roused and not f.hunts():
					var d: float = p.distance_to(f.global_position) - (300.0 if packs.has(f.duty.get("den", -1)) else 0.0)
					if d < near:
						near = d
						next = f
			if next:
				next.roused = true
				g["next"] = t + 300
	hero.harder = pow(Purse.HARDER, hard - 1) * HURTS


static func _tough(f: Foe) -> float:
	## Who is hard to beat is worth more: one who carries a weapon and steps aside takes three times as long as a wolf, however little health he has.
	return clampf(f.fight["game_hp"] / 16.0, 0.8, 3.0) if f is Folk else clampf(f.stats["hp"] / 40.0, 0.6, 2.2)


func _den(g: Dictionary, p: Vector2) -> Vector2:
	## Where the next one comes out: near him, but he sees it coming.
	var all: Array = g["dens"].filter(func(x: Vector2) -> bool: return x.distance_to(p) > 100.0)
	all.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_to(p) < b.distance_to(p))
	return all[randi() % mini(3, all.size())] + Vector2(randf_range(-9, 9), randf_range(0, 7)) if not all.is_empty() else g["at"]


func _wake(g: Dictionary, i: int, spot: Vector2, at: Vector2, again: bool) -> Foe:
	var f := Foe.of(g["kinds"][i % g["kinds"].size()])
	f.position = at
	f.aggro = 96.0
	f.leash = g["r"] + 130.0
	f.heart = g["at"]
	f.comes = again and at != spot
	f.calm = Game.now()                                # (it hasn't seen him yet)
	if i < g["doing"].size():
		f.duty = g["doing"][i]
	world.add_child(f)
	f.round_foot()
	f.home = spot
	f.wander_to = spot
	if f.duty.has("up") and at == spot:                # it has been sitting there
		f.sat = Game.now()
		f.lift = f._perch()
	if f.duty.get("do", "") == "sleep":
		var z := Doze.new()
		z.life = life
		z.of("says-zzz")
		z.position = Vector2(6 + f.duty.get("off", 0), 0)
		z.up = (f.duty["up"] if f.duty.has("up") else 0.0) + f.info["tall"] + Tags.ROOM + 1.0
		z.z_index = 1
		z.late = randi() % 4200
		f.add_child(z)
	f.max_hp = roundi(f.max_hp * pow(Purse.STRONGER, g["level"] - 1))
	f.hp = f.max_hp
	if again:
		FX.impact(world, "step-dust", at, 0)
	return f


func _burns(g: Dictionary, warm: bool) -> void:
	## A camp's fire has caught his light: it burns warm, the grass round it is green again, and what they had gathered lies there. Then the Night takes it back. (Where no shadow lives
	## there is no such fire: there all of them are up in arms for a while, and drop what they carry.)
	g["free"] = Game.now() + WARM if warm else 0
	g["fell"] = 0
	if warm:
		hud.show_title(("%s is in uproar" if g["tame"] else "%s: the fire burns warm") % g["name"])
		meadow.frees(g)
	else:
		g["quiet"] = Game.now() + BREATH
		meadow.takes(g)
	var by := func(p: Vector2) -> bool: return ((p - g["at"]) / Vector2(1, 0.68)).length() < g["r"] * 1.15
	var heart: Vector2 = g["at"]
	for m: Life.Piece in life.moving:
		if m.kind == ("gloomfire" if warm else "campfire") and by.call(m.position):
			m.of("campfire" if warm else "gloomfire")
			heart = m.position
	for l in lamps:
		if by.call(Vector2(l[0].x, l[0].y)):
			if warm and l[1].b > l[1].r:
				l.append(l[1])
				l[1] = Color(Color8(0xFF, 0xB8, 0x68), l[1].a)
			elif not warm and l.size() > 2:
				l[1] = l.pop_back()
	if warm:
		var worth := Purse.worth(g["level"]) * (NIGHTLY if time == "night" else 1.0)
		for i in 3:
			_drop(Drop.HEAP, roundi(randf_range(4.0, 7.0) * worth), heart + Vector2(0, 8))
			_drop(Drop.MOTE, Purse.xp_of(g["level"], Game.purse.level), heart)
		if randf() < 0.4:
			_drop(Drop.POUCH, _any(), heart + Vector2(0, 8))


func find(at: Vector2) -> void:
	## Something that lay in the tall grass (Meadow).
	var nearest: Dictionary = grounds.reduce(func(a: Dictionary, b: Dictionary) -> Dictionary: return a if a["at"].distance_to(at) < b["at"].distance_to(at) else b)
	_drop(Drop.COIN, maxi(1, roundi(1.6 * Purse.worth(nearest["level"]))), at)


func _pay(level: int, at: Vector2, more := 1.0) -> void:
	more *= NIGHTLY if time == "night" else 1.0
	var xp := maxi(1, roundi(Purse.xp_of(level, Game.purse.level) * more * LEARNS))
	for i in 3:
		_drop(Drop.MOTE, xp / 3 + (1 if i < xp % 3 else 0), at)
	var gold := maxi(1, roundi(5.0 * Purse.worth(level) * more * EARNS * randf_range(0.8, 1.2)))
	var coins := clampi(gold / 3, 1, 4)
	for i in coins:
		_drop(Drop.COIN, gold / coins + (1 if i < gold % coins else 0), at)
	if randf() < 0.12:
		_drop(Drop.POUCH, _any(), at)


func _chest(at: Vector2) -> void:
	var l := 1
	var best := INF
	for g in grounds:
		if g["at"].distance_to(at) < best:
			best = g["at"].distance_to(at)
			l = g["level"]
	for i in 4:
		_drop(Drop.HEAP, roundi(randf_range(12.0, 30.0) * Purse.worth(l)), at + Vector2(0, 6))
	_drop(Drop.POUCH, _any(), at + Vector2(0, 6))


static func _any() -> int:
	## One of the things there are, the rare ones rarely.
	var items: Array = Game.data("extras/extras.json")["ui"]["items"]
	var often := {"common": 50.0, "uncommon": 14.0, "rare": 7.0, "epic": 3.0, "legendary": 1.0}
	var all := 0.0
	for i in items:
		all += often[i["rarity"]]
	var x := randf() * all
	for i in items.size():
		x -= often[items[i]["rarity"]]
		if x <= 0.0:
			return i
	return 0


func _drop(kind: int, n: int, at: Vector2) -> void:
	if n <= 0 and kind != Drop.POUCH:
		return
	var o := Drop.new()
	o.kind = kind
	o.n = n
	o.hud = hud
	o.position = at
	world.add_child(o)


func _grown(l: int) -> void:
	hero.strengthen(true)
	hud.show_title("Level %d" % l)
	FX.vfx(hero, "mob-burn", Vector2(0, -8))
	Game.purse.keep()


func _physics_process(dt: float) -> void:
	if not is_instance_valid(hero) or camera == null:
		return
	went += dt
	_stream()
	_day(false, dt)
	_hunt()
	_opens()
	if not shut(hero.position - Vector2(0, hero.box.y / 2.0)):                              # (the middle of his foot: he may well touch an edge, and run along it)
		free_at = hero.position
	elif free_at.distance_to(hero.position) < 60.0:                                         # whatever pushed him into something: out again
		hero.position = free_at
	if hero.hp < hero.max_hp and not hero.dead and Game.now() > hero.safe_until + 4000 and Engine.get_physics_frames() % 15 == 0:
		hero.hp = mini(hero.max_hp, hero.hp + maxi(1, hero.max_hp / 80))          # he gets his breath back
		Game.hero_hp = hero.hp
	if Engine.get_physics_frames() % 600 == 0:
		Game.purse.keep()


func _process(dt: float) -> void:
	if not is_instance_valid(hero) or camera == null:
		return
	_lamps((camera.global_position - Game.view() / 2.0).round())
	var feet := hero.global_position
	var hidden := false
	for s: Sprite2D in tall:
		var r: Rect2 = tall[s]
		var behind := feet.y < s.position.y - 2 and feet.y > r.position.y + 8 and feet.x > r.position.x + 3 and feet.x < r.end.x - 3
		hidden = hidden or behind
		if behind:
			s.material = covering
	var k: float = move_toward(covering.get_shader_parameter("amount") if covering.get_shader_parameter("amount") != null else 0.0, 1.0 if hidden else 0.0, dt / 0.2)
	covering.set_shader_parameter("amount", k)
	covering.set_shader_parameter("hole", feet + Vector2(0, -16))
	if k <= 0.0:
		for s: Sprite2D in tall:
			if s.material == covering:
				s.material = null


class Piece extends Node2D:
	## A part of the ground, 1024 x 960 px, and what lies on it: water, snow, puddles, shadows; the lit windows over the dark.
	var of: Region
	var key: Vector2i
	var layers := {}

	func _ready() -> void:
		_lay("ground", -10, null)
		_lay("water", -8, of.mats["water"])
		shade()
		dress()

	func _lay(layer: String, z: int, m: Material, as_ := "") -> void:
		## It takes its turn: many pictures in one tick would be felt.
		if "%d-%d" % [key.x, key.y] in of.d["layers"][layer]:
			var n := as_ if as_ != "" else layer
			layers[n] = null
			of.waiting.append([self, layer, z, m, n])

	func put(layer: String, z: int, m: Material, n: String) -> bool:
		if not layers.has(n) or layers[n] != null or is_queued_for_deletion():
			return false                                # (it isn't wanted any more)
		var s := Sprite2D.new()
		s.texture = Game.tex("overworld/%s/%s-%d-%d.png" % [of.area_id, layer, key.x, key.y])
		s.centered = false
		s.z_index = z
		s.material = m
		layers[n] = s
		if layer == "lit":
			s.position = position
			s.material = of.covering                # (through the hole in a wall one sees him, and not its lit windows on his face)
			of.lit.add_child(s)
		else:
			add_child(s)
		return true

	func _off(what: String) -> void:
		if layers.has(what):
			if is_instance_valid(layers[what]):
				layers[what].queue_free()
			layers.erase(what)
			of.waiting = of.waiting.filter(func(w): return not (is_same(w[0], self) and w[4] == what))

	func shade() -> void:
		_off("shade")
		if of.shaded != "":
			_lay(of.shaded, -5, of.mats["shade"], "shade")

	func dress() -> void:
		## The snow, the puddles and the lit windows are only there when they can be seen.
		for w in [["snow", -9], ["wet", -7]]:
			if of.was.get(w[0], 0.0) <= 0.0:
				_off(w[0])
			elif not layers.has(w[0]):
				_lay(w[0], w[1], of.mats[w[0]])
		if of.was.get("night", 0.0) <= 0.4:
			_off("lit")
		elif not layers.has("lit"):
			_lay("lit", 0, null)

	func _exit_tree() -> void:
		_off("lit")


class Doze extends Life.Piece:
	## Over the head of one that sleeps.
	var late := 0

	func _process(_dt: float) -> void:
		visible = (get_parent() as Foe).asleep() and (Game.now() + late) % 4200 < 2600
		if visible:
			show_at(0)


class Wades extends Node:
	## Who goes through shallow water (the lagoon, a pond) has rings round his feet. The json says where: a bit for each 8 x 8 px (art/src/maps/kit.py, bake).
	var region: Region
	var cols := 0
	var rows := 0
	var bits: PackedByteArray
	var rings: Array[Life.Piece] = []

	func setup(r: Region) -> void:
		region = r
		cols = r.d["wade"]["cols"]
		rows = r.d["wade"]["rows"]
		bits = Marshalls.base64_to_raw(r.d["wade"]["data"]).decompress((cols * rows + 7) / 8, FileAccess.COMPRESSION_DEFLATE)

	func wet(p: Vector2) -> bool:
		var c := int(p.x) / 8
		var r := int(p.y) / 8
		var i := r * cols + c
		return c >= 0 and c < cols and r >= 0 and r < rows and (bits[i >> 3] >> (7 - (i & 7))) & 1 == 1

	func _process(_dt: float) -> void:
		if region.camera == null or not is_instance_valid(region.hero):
			return
		var v := region.sees().grow(20)
		var n := 0
		var t := Game.now()
		for who: Node2D in [region.hero] + get_tree().get_nodes_in_group("foe") + region.life.people:
			if not who.is_visible_in_tree() or not v.has_point(who.position) or not wet(who.position) or who.get("sprite") and who.sprite.position.y < -4.0:          # (nor does he who is in the air)
				continue
			if n == rings.size():
				var m := Life.Piece.new()
				m.life = region.life
				m.of("wade")
				region.world.add_child(m)
				rings.append(m)
			rings[n].visible = true
			rings[n].position = who.position + Vector2(0, 0.5)
			rings[n].phase = who.get_instance_id() % 640
			rings[n].show_at(t)
			n += 1
		for i in range(n, rings.size()):
			rings[i].visible = false


class Fall extends Sprite2D:
	## Where the river comes down a cliff: a loop of pictures (art/src/maps/cascade.py).
	var f: Dictionary

	func _process(_dt: float) -> void:
		var i := Game.now() / int(f["ms"]) % int(f["frames"])
		region_rect.position = Vector2(i % int(f["cols"]), i / int(f["cols"])) * region_rect.size


class Drop extends Node2D:
	## Gold, light and things: they leap out of a fallen shadow, lie there for a moment, and fly to Lio when he is near. Light comes to
	## him from anywhere. What nobody fetches is gone after a minute.
	enum { COIN, HEAP, MOTE, POUCH }
	const PULL := 52.0
	var kind := COIN
	var n := 1
	var hud: Hud
	var born := 0
	var from := Vector2.ZERO
	var to := Vector2.ZERO
	var high := 0.0
	var fast := 0.0
	var drawn := false
	var s: Sprite2D

	func _ready() -> void:
		born = Game.now()
		from = position
		to = from + Vector2.from_angle(randf() * TAU) * randf_range(9, 24) * Vector2(1, 0.6)
		high = randf_range(14, 24)
		if kind != MOTE:
			add_child(Actor.make_shadow(Vector2i(9, 3)))
		s = Sprite2D.new()
		s.texture = Game.tex("overworld/drops.png")
		s.hframes = 12
		s.offset = Vector2(0, -6)
		s.frame = {COIN: 0, HEAP: 4, MOTE: 5, POUCH: 7}[kind]
		if kind == POUCH:
			s.frame += ["common", "uncommon", "rare", "epic", "legendary"].find(Game.data("extras/extras.json")["ui"]["items"][n]["rarity"])
		add_child(s)
		add_to_group("drop")

	func _physics_process(dt: float) -> void:
		var t := Game.now() - born
		if kind == COIN:
			s.frame = (t / 90) % 4
		elif kind == MOTE:
			s.frame = 5 + (t / 120) % 2
		if t < 420:
			var k := t / 420.0
			position = from.lerp(to, k)
			s.position.y = -roundf(4.0 * high * k * (1.0 - k)) - (6.0 if kind == MOTE else 0.0)
			return
		s.position.y = -6.0 if kind == MOTE else 0.0
		var hero := get_tree().get_first_node_in_group("hero") as Hero
		if hero == null or hero.dead:
			return
		var way := hero.global_position - global_position
		drawn = drawn or kind == MOTE or (t > 500 and way.length() < PULL) or (t > 2200 and way.length() < 420.0)         # (he needn't fetch what lies in a camp)
		if drawn:
			fast = minf(420.0, fast + 900.0 * dt)
			position += way.limit_length(fast * dt)
			if way.length() < 7.0:
				_come(hero)
		elif t > 60000 or (t > 55000 and (t / 100) % 2 == 0):
			visible = t < 60000
			if t > 60000:
				queue_free()
		else:
			visible = true

	func _come(hero: Hero) -> void:
		match kind:
			MOTE:
				Game.purse.learn(n)
				hero.hp = mini(hero.max_hp, hero.hp + maxi(1, roundi(hero.max_hp * MENDS)))                          # and it mends him a little
				Game.hero_hp = hero.hp
			POUCH:
				Game.purse.take(n)
				var it: Dictionary = Game.data("extras/extras.json")["ui"]["items"][n]
				hud.tell(it["name"], Color(Game.data("extras/extras.json")["ui"]["rarity"][it["rarity"]][1]))
			_:
				Game.purse.earn(n)
				hud.rang = Game.now()
		if kind != MOTE:
			FX.impact(hero.get_parent(), "step-dust", hero.global_position, 0)
		queue_free()


class Falls extends Node2D:
	## The weather in the air. It hangs over the land and not on the glass: it stays behind when the view moves.
	var kind := "clear"
	var shown := ""
	var much := 1.0
	var dim := false
	var corner := Vector2.ZERO
	var wind := Vector2(0.8, -0.3)                     # it takes the seeds along, to the nearest camp (Meadow)
	var gone := Vector2.ZERO
	var luck := PackedFloat32Array()

	func _ready() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = 11
		for i in 1024:
			luck.append(rng.randf())

	func _process(dt: float) -> void:
		gone += wind * 21.0 * dt
		queue_redraw()

	func _h(i: int) -> float:
		return luck[i & 1023]

	func _spot(x: float, y: float) -> Vector2:
		return Vector2(fposmod(x - corner.x, 700.0) - 20.0, fposmod(y - corner.y, 400.0) - 20.0).round()

	func _draw() -> void:
		var T := Game.now() / 1000.0
		match shown:
			"rain", "storm":
				var storm := shown == "storm"
				var slant := 0.62 if storm else 0.28
				var sorts := [[180, 420.0, 9, Color8(0x7F, 0x9C, 0xC8), Color8(0x52, 0x66, 0x92)], [130, 560.0, 15, Color8(0xA9, 0xC4, 0xEA), Color8(0x72, 0x88, 0xB8)]] if storm \
					else [[150, 320.0, 7, Color8(0x7F, 0x9C, 0xC8), Color8(0x52, 0x66, 0x92)], [90, 430.0, 13, Color8(0xA9, 0xC4, 0xEA), Color8(0x72, 0x88, 0xB8)]]
				for q in sorts:
					for i in int(q[0] * much):
						var p := _spot(_h(i * 3 + q[2]) * 700.0 - T * q[1] * slant, _h(i + q[2] * 40) * 400.0 + T * q[1])
						for k in range(0, q[2], 3):
							draw_rect(Rect2(p.x + roundf(k * slant), p.y - k, 1, 3), q[4] if dim else q[3])
				for i in int((110 if storm else 70) * much):     # where a drop lands
					var beat := T * 3.4 + _h(i) * 9.0
					var k := int(beat)
					var f := int((beat - k) * 4.0)
					var p := _spot(_h(i + k * 13) * 700.0, _h(i * 5 + k * 7) * 400.0)
					var c := Color8(0x8E, 0xA4, 0xD0) if dim else Color8(0xD4, 0xE4, 0xFA)
					if f == 0:
						draw_rect(Rect2(p, Vector2.ONE), c)
					elif f < 3:
						draw_rect(Rect2(p + Vector2(-2, -2 if f == 1 else 0), Vector2.ONE), c)
						draw_rect(Rect2(p + Vector2(2, -2 if f == 1 else 0), Vector2.ONE), c)
						draw_rect(Rect2(p + (Vector2.ZERO if f == 1 else Vector2(-1, 1)), Vector2(1 if f == 1 else 3, 1)), c)
				if storm:
					for i in 26:                             # leaves torn off
						var p := _spot(_h(i) * 700.0 - T * (190.0 + _h(i + 4) * 90.0), _h(i + 9) * 400.0 + T * 46.0 + sin(T * 4.0 + i) * 14.0)
						var flat := (int(T * 11.0) + i) % 2 == 0
						draw_rect(Rect2(p, Vector2(3, 1) if flat else Vector2(2, 2)), [Color8(0x4F, 0x8A, 0x3C), Color8(0x7A, 0xAE, 0x3E), Color8(0xC0, 0x8A, 0x3C)][i % 3])
			"snow":
				for q in [[170, 26.0, 1, Color8(0xC6, 0xD4, 0xF0)], [130, 40.0, 1, Color.WHITE], [60, 58.0, 2, Color.WHITE]]:
					for i in int(q[0] * much):
						draw_rect(Rect2(_spot(_h(i + int(q[1]) * 9) * 700.0 - T * q[1] * 0.35 + sin(T * 1.2 + i) * 7.0, _h(i * 3 + int(q[1])) * 400.0 + T * q[1]), Vector2(q[2], q[2])),
							Color8(0xAE, 0xBC, 0xE4) if dim and q[2] == 1 else q[3])
			"clear":
				if dim:                                      # fireflies
					for i in int(46 * much):
						var on := sin(T * 2.4 + i * 1.7)
						if on < -0.2:
							continue
						var p := _spot(_h(i) * 700.0 + sin(T * 0.8 + i * 2) * 16.0, _h(i + 50) * 400.0 + cos(T * 0.6 + i) * 12.0)
						if on > 0.5:
							draw_rect(Rect2(p + Vector2(-1, -2), Vector2(3, 5)), Color(0.84, 0.94, 0.47, 0.3))
						draw_rect(Rect2(p, Vector2.ONE), Color8(0xFF, 0xF2, 0xA4) if on > 0.2 else Color8(0xB8, 0xC8, 0x60))
				else:                                        # seeds in the air
					for i in int(34 * much):
						var far := gone * (0.8 + _h(i + 60) * 0.5)
						draw_rect(Rect2(_spot(_h(i) * 700.0 + far.x + sin(T + i) * 10.0, _h(i + 30) * 400.0 + far.y + sin(T * 0.7 + i * 2) * 8.0), Vector2(1 if i % 3 else 2, 1)), Color8(0xFF, 0xF6, 0xCC) if i % 3 else Color.WHITE)
