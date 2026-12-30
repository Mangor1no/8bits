extends Level
## An overworld area baked by the art build (art/src/builders/overworld_assets.py for Mae's cottage,
## regions.py for the rest): sprites/overworld/<area>.json. The technique skills at work here: y-sorted props
## with multiply shadows and a dithered see-through hole (see-through-cover), distance-field water
## (pixel-water), colour-cycled lava (color-cycling), stepped lights in the dark (pixel-lighting), tall grass,
## snow and fireflies (foliage-and-props, snow-ice-trails), and the lantern post's fast travel.

const SEE_THROUGH := preload("res://shaders/seethrough.gdshader")
const WATER := preload("res://shaders/water.gdshader")
const LAVA := preload("res://shaders/lava.gdshader")
const SNOW_STAGE := preload("res://shaders/snowstage.gdshader")
const PROP := preload("res://shaders/prop.gdshader")

var area_id := "mae-house"
var tall := []                                        # [sprite, Rect2 (top-left, size), base, amount]
var lightmap: Scenery.LightMap
var light_shadow: Sprite2D                                     # Lio's light-driven shadow in the dark
var light_points := []
var lit_props := []                                  # [material, world centre] for the normal-mapped props
var normals: Texture2D
var light_list := []
var ground: Sprite2D
var atlas: Texture2D
var times := {}                                       # the cottage's palette rows (art daynight.py)
var tod_shown := -1
var snow := {}                                        # the Frozen Pass's settling snow
var snow_from := 0
var stage_img: Image


func _ready() -> void:
	var d: Dictionary = Game.data("overworld/%s.json" % area_id)
	Game.tod = ["day", "dusk", "blue", "night", "dawn"].find(d.get("fixed_time", "day"))
	times = d.get("times", {})
	ground = Sprite2D.new()
	ground.texture = Game.tex(d["ground"])
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	if d.has("snow_stages"):
		snow = d["snow_stages"]
		snow_from = Game.now()
		var sm := ShaderMaterial.new()
		sm.shader = SNOW_STAGE
		sm.set_shader_parameter("bare", Game.tex(snow["bare"]))
		sm.set_shader_parameter("stages", Game.tex(snow["stage"]))
		ground.material = sm
		stage_img = Game.tex(snow["stage"]).get_image()
		var fp := Scenery.Footprints.new()
		fp.z_index = -8
		fp.on_snow = func(at: Vector2) -> bool:
			var x := clampi(int(at.x), 0, stage_img.get_width() - 1)
			var y := clampi(int(at.y), 0, stage_img.get_height() - 1)
			var s := int(round(stage_img.get_pixel(x, y).r * 255.0))
			return s > 0 and s <= _snow_stage()
		add_child(fp)
	if d.has("water"):
		_water(d["water"])
	if d.has("lava"):
		_lava(d["lava"])
	setup_world()
	atlas = Game.tex(d["props_sheet"])
	if d.has("props_normal"):
		normals = Game.tex(d["props_normal"])
		for l in d.get("lights", []):
			light_list.append([Vector3(l[0], l[1], 26.0), Color(l[3]), float(l[2]) * 1.4])
	for p in d["props"]:
		_prop(p, atlas)
	for b in d["blocks"]:
		block(b)
	for person in d.get("people", []):
		_person(person)
	for e in d.get("exits", []):
		_exit(e)
	for f in d.get("foes", []):
		var foe := Foe.of(f["kind"])
		foe.position = Vector2(f["pos"][0], f["pos"][1])
		foe.aggro = 90.0
		world.add_child(foe)
	if d.has("tufts"):
		for t in d["tufts"]["at"]:
			var r: Array = d["tufts"]["sprites"][int(t[2])]
			var tuft := Scenery.Tuft.new()
			tuft.tex = atlas
			tuft.src = Rect2(r[0], r[1], r[2], r[3])
			tuft.position = Vector2(t[0], t[1])
			world.add_child(tuft)
	if d.has("post"):
		_post(Vector2(d["post"][0], d["post"][1]))
		var lan := Scenery.Lantern.new()
		lan.setup(Vector2(d["post"][0], d["post"][1]), Game.data("overworld/react.json")["post"])
		world.add_child(lan)
	_extras(d)
	var react: Dictionary = Game.data("overworld/react.json")
	for c in d.get("critters", []):
		var cr := Scenery.Critter.new()
		cr.setup(Vector2(c["pos"][0], c["pos"][1]), react[c["kind"]])
		world.add_child(cr)
	for c in d.get("chests", []):
		var ch := Scenery.Chest.new()
		var info: Dictionary = react["chest"]
		ch.texture = Game.tex(info["sheet"])
		ch.hframes = int(info["frames"])
		ch.offset = Vector2(0, -12)
		ch.rest = Vector2(c["pos"][0], c["pos"][1])
		ch.position = ch.rest
		ch.box = Rect2(ch.rest + Vector2(-12 - 10, -14), Vector2(24 + 10, 14 + 2))
		ch.loot = c.get("loot", false) and Game.bag.is_empty()
		ch.looted.connect(func(): hud.open_bag(true))
		world.add_child(ch)
		block([c["pos"][0] - 9, c["pos"][1] - 6, 18, 6])
	var at: Array = d["spawns"].get(spawn_name, d["spawns"]["start"])
	add_hero(Vector2(at[0], at[1]), 2 if spawn_name != "from_arena" else 4)
	if d.has("dark"):
		_darkness(d)
	if d.has("weather"):
		var layer := CanvasLayer.new()
		layer.layer = 5
		var w := Scenery.Weather.new()
		w.kind = d["weather"]
		layer.add_child(w)
		add_child(layer)
	add_camera(Rect2(Vector2.ZERO, Vector2(d["size"][0], d["size"][1])), d.get("name", ""))
	if d.has("post"):                                  # the lantern post draws the camera a little
		camera.pois.append(Vector2(d["post"][0], d["post"][1]))


func _prop(p: Dictionary, atlas: Texture2D) -> void:
	var r: Array = p["rect"]
	if p.get("post", false):                           # drawn by the swinging lantern (Scenery.Lantern)
		for b in p["blocks"]:
			block(b)
		return
	var top := Vector2(p["pos"][0], p["pos"][1])
	var base := float(p["base"])
	var s: Node2D
	if p.has("wind"):
		var m := ShaderMaterial.new()
		m.shader = SEE_THROUGH
		var wt := Scenery.WindTree.new()
		wt.build(p, atlas, m)
		world.add_child(wt)
		var sh := Actor.make_shadow(Vector2i(maxi(8, int(p.get("shadow", 0))), maxi(3, int(p.get("shadow", 0)) / 4)))
		sh.position = Vector2(r[2] / 2.0, -1)
		wt.add_child(sh)
		for b in p["blocks"]:
			block(b)
		tall.append([m, Rect2(top, Vector2(r[2], r[3])), base, 0.0])
		return
	if p.has("squash"):
		var bush := Scenery.Bush.new()
		bush.texture = atlas
		bush.centered = false
		bush.region_enabled = true
		bush.rest = Rect2(r[0], r[1], r[2], r[3])
		bush.region_rect = bush.rest
		bush.frames = p["squash"]
		bush.position = Vector2(top.x, base)
		bush.offset = Vector2(0, -r[3])
		bush.box = Rect2(top + Vector2(3, 3), Vector2(r[2] - 6, r[3] - 6))
		world.add_child(bush)
		s = bush
	elif p.has("anim"):
		var a := Scenery.AnimProp.new()
		a.texture = Game.tex(p["anim"]["sheet"])
		a.frames = int(p["anim"]["frames"])
		a.ms = int(p["anim"]["ms"])
		a.centered = false
		a.region_enabled = true
		a.region_rect = Rect2(0, 0, r[2], r[3])
		a.position = Vector2(top.x, base)
		a.offset = Vector2(0, top.y - base)
		world.add_child(a)
		s = a
	else:
		s = prop(atlas, Rect2(r[0], r[1], r[2], r[3]), top, base)
	var sw := int(p.get("shadow", 0))
	if sw > 0:
		var sh := Actor.make_shadow(Vector2i(sw, maxi(3, sw / 4)))
		sh.position = Vector2(r[2] / 2.0, -1)
		s.add_child(sh)
	for b in p["blocks"]:
		block(b)
	if normals and not p.has("anim"):                 # in the dark: lit through its normal map
		var m := ShaderMaterial.new()
		m.shader = PROP
		m.set_shader_parameter("normals", normals)
		s.material = m
		var centre := top + Vector2(r[2], r[3]) / 2.0
		var near := light_list.duplicate()
		near.sort_custom(func(a, b): return Vector2(a[0].x, a[0].y).distance_to(centre) < Vector2(b[0].x, b[0].y).distance_to(centre))
		near = near.slice(0, 7)
		var pos := [Vector3.ZERO]
		var col := [Vector3.ZERO]
		var rad := [1.0]
		for l in near:
			pos.append(l[0])
			col.append(Vector3(l[1].r, l[1].g, l[1].b))
			rad.append(l[2])
		m.set_shader_parameter("light_pos", pos)
		m.set_shader_parameter("light_col", col)
		m.set_shader_parameter("light_r", rad)
		m.set_shader_parameter("light_n", pos.size())
		lit_props.append([m, centre, pos])
		if int(r[3]) >= 40:
			tall.append([m, Rect2(top, Vector2(r[2], r[3])), base, 0.0])
	elif int(r[3]) >= 40:                              # tall enough to hide Lio: the see-through hole
		var m := ShaderMaterial.new()
		m.shader = SEE_THROUGH
		s.material = m
		tall.append([m, Rect2(top, Vector2(r[2], r[3])), base, 0.0])


func _water(w: Dictionary) -> void:
	var s := Sprite2D.new()
	s.texture = Game.tex(w["map"])
	s.centered = false
	s.z_index = -9
	var m := ShaderMaterial.new()
	m.shader = WATER
	var names := ["deep", "mid", "shallow", "shoal", "wave", "foam"]
	for i in names.size():
		m.set_shader_parameter(names[i], Color(w["colours"][i]))
	s.material = m
	add_child(s)
	var rp := Scenery.Ripples.new()
	rp.water = s.texture.get_image()
	rp.light = Color(w["colours"][5])
	rp.pale = Color(w["colours"][4])
	rp.z_index = -8
	add_child(rp)


func _lava(l: Dictionary) -> void:
	var s := Sprite2D.new()
	s.texture = Game.tex(l["index"])
	s.centered = false
	s.z_index = -9
	var m := ShaderMaterial.new()
	m.shader = LAVA
	m.set_shader_parameter("ramp", Game.tex(l["ramp"]))
	m.set_shader_parameter("steps_per_s", float(l.get("steps_per_s", 12)))
	s.material = m
	add_child(s)


func _darkness(d: Dictionary) -> void:
	## A dark area, lit by shadowcasting (Scenery.LightMap): fires, lava and glowing crystals are fixed lights,
	## Lio's lantern follows him, and the feet of tall things cast shadow. With "fog", unseen ground is black.
	var walls := []
	for p in d["props"]:
		var r: Array = p["rect"]
		if int(r[3]) >= 24 and not p.has("anim"):
			var h := minf(16.0, r[3] * 0.4)
			walls.append([p["pos"][0] + r[2] * 0.2, float(p["base"]) - h, r[2] * 0.6, h])
	for l in d.get("lights", []):
		light_points.append(Vector2(l[0], l[1]))
	lightmap = Scenery.LightMap.new()
	lightmap.setup(Vector2(d["size"][0], d["size"][1]), walls, d.get("lights", []), Color(d["dark"]).lightened(0.12), d.get("fog", false))
	add_child(lightmap)


func _person(p: Dictionary) -> void:
	var n := Townsfolk.new()
	n.entry = p
	n.position = Vector2(p["pos"][0], p["pos"][1])
	world.add_child(n)
	block([p["pos"][0] - 5, p["pos"][1] - 5, 10, 5])


func _exit(e: Dictionary) -> void:
	var a := Area2D.new()
	var s := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	var r: Array = e["rect"]
	shape.size = Vector2(r[2], r[3])
	s.shape = shape
	s.position = Vector2(r[0] + r[2] / 2.0, r[1] + r[3] / 2.0)
	a.add_child(s)
	a.collision_mask = Actor.LIO
	add_child(a)
	a.body_entered.connect(func(body):
		if body is Hero and e["to"] in ["arena", "overworld"]:
			Game.go(e["to"], e["spawn"])
		elif body is Hero:
			Game.visit(e["to"], e["spawn"]))


func _post(at: Vector2) -> void:
	## Walk up to the lantern post to travel (fast travel between the regions' posts).
	var a := Area2D.new()
	var s := CollisionShape2D.new()
	var shape := CircleShape2D.new()
	shape.radius = 11
	s.shape = shape
	s.position = at + Vector2(0, 6)
	a.add_child(s)
	a.collision_mask = Actor.LIO
	add_child(a)
	a.body_entered.connect(func(body): if body is Hero: hud.open_travel(area_id))


func _time_of_day() -> void:
	## Step through the palette rows (no blending: each row is its own set of colours).
	if not times.is_empty():
		var secs: Array = times["seconds"]
		var total := 0
		for s in secs:
			total += int(s)
		var t := (Game.now() / 1000) % total
		var i := 0
		while t >= int(secs[i]):
			t -= int(secs[i])
			i += 1
		Game.tod = i
	if Game.tod == tod_shown:
		return
	tod_shown = Game.tod
	if not times.is_empty():
		ground.texture = Game.tex(times["ground"][Game.tod])
		var sheet := Game.tex(times["props"][Game.tod])
		for c in world.get_children():
			if c is Sprite2D and c.texture == atlas:
				c.texture = sheet
			elif c is Scenery.Tuft:
				c.tex = sheet
		atlas = sheet
	for c in world.get_children():
		var s: Sprite2D = c.sprite if c is Actor else c if c is Townsfolk else null
		if s and s.material is ShaderMaterial:
			s.material.set_shader_parameter("tod", Game.tod)


func _extras(d: Dictionary) -> void:
	## The procedural-animation and color-cycling pieces an area asks for (art builders/extras.py).
	var ex: Dictionary = Game.data("extras/extras.json")
	if d.has("flock"):
		var f := Scenery.Flock.new()
		f.kind = d["flock"]["kind"]
		f.centre = Vector2(d["flock"]["centre"][0], d["flock"]["centre"][1])
		f.swing = Vector2(d["flock"]["swing"][0], d["flock"]["swing"][1])
		f.tex = Game.tex(ex["critters"]["bird" if f.kind == "birds" else "fish"])
		if f.kind == "fish" and d.has("water"):
			f.water = Game.tex(d["water"]["map"]).get_image()
		add_child(f)
	if d.has("laundry"):
		var l := Scenery.Laundry.new()
		l.setup(Vector2(d["laundry"]["from"][0], d["laundry"]["from"][1]), Vector2(d["laundry"]["to"][0], d["laundry"]["to"][1]),
			[Game.tex(ex["cloth"]["quilt"]), Game.tex(ex["cloth"]["sheet"])])
		world.add_child(l)
		block([d["laundry"]["from"][0] - 2, d["laundry"]["from"][1] + 18, 4, 4])
		block([d["laundry"]["to"][0] - 2, d["laundry"]["to"][1] + 18, 4, 4])
	for at in d.get("spiders", []):
		var sp := Scenery.Spider.new()
		sp.body = Game.tex(ex["critters"]["spider"])
		sp.position = Vector2(at[0], at[1])
		world.add_child(sp)
	if d.has("boat"):
		var bt := Scenery.Boat.new()
		bt.texture = Game.tex(ex["boat"]["sheet"])
		bt.cell = int(ex["boat"]["cell"])
		bt.tall = int(ex["boat"]["height"])
		bt.headings = int(ex["boat"]["headings"])
		bt.centered = false
		bt.region_enabled = true
		bt.region_rect = Rect2(0, 0, bt.cell, bt.tall)
		for p in d["boat"]["path"]:
			bt.path.append(Vector2(p[0], p[1]))
		bt.position = bt.path[0]
		bt.z_index = -8
		add_child(bt)
	if d.has("rune"):                                  # a rune circle, a light running round it (colour cycling)
		var r := Sprite2D.new()
		r.texture = Game.tex(ex["rune"]["index"])
		r.position = Vector2(d["rune"][0], d["rune"][1])
		r.z_index = -9
		var m := ShaderMaterial.new()
		m.shader = LAVA
		m.set_shader_parameter("ramp", Game.tex(ex["rune"]["ramp"]))
		m.set_shader_parameter("steps_per_s", float(ex["rune"]["steps_per_s"]))
		r.material = m
		add_child(r)


func _with_lantern(cols: Variant) -> Array:
	var a: Array = Array(cols)
	a[0] = Vector3(1.0, 0.82, 0.48)
	return a


func _light_skew() -> void:
	## sprite-shadows, dynamic: near a fire or crystal, Lio's shadow is his own silhouette sheared away from
	## the light's ground point (light behind him: it falls toward the camera; beside: short); one shadow only.
	var feet := hero.global_position
	var best := Vector2.INF
	for p in light_points:
		if p.distance_to(feet) < best.distance_to(feet):
			best = p
	var near := best.distance_to(feet) < 90.0
	hero.shadow.visible = not near
	if not near:
		if light_shadow:
			light_shadow.visible = false
		return
	if light_shadow == null:
		light_shadow = Sprite2D.new()
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/silhouette.gdshader")
		light_shadow.material = m
		light_shadow.z_index = -1
		light_shadow.centered = false
		world.add_child(light_shadow)
	light_shadow.visible = true
	light_shadow.texture = hero.sprite.texture
	light_shadow.hframes = hero.sprite.hframes
	light_shadow.vframes = hero.sprite.vframes
	light_shadow.frame = hero.sprite.frame
	light_shadow.offset = hero.sprite.offset
	var g := (feet + Vector2(0, -3)) - best
	g.y *= 1.5
	var dd := g.length() + 1e-6
	var side := absf(g.y) / dd
	var length := minf(0.25 + 0.02 * dd, 0.75) * (0.35 + 0.65 * side)
	var kx := g.x / dd * length
	var ky := minf(g.y / dd * length / 1.5 + 0.10 * (1.0 - side), 0.28)
	light_shadow.transform = Transform2D(Vector2(1, 0), Vector2(-kx, -ky), feet.round())


func _snow_stage() -> int:
	var t := (Game.now() - snow_from) / 1000.0
	var st := 0
	for at in snow.get("at_s", []):
		if t >= float(at):
			st += 1
	return st


func _process(dt: float) -> void:
	if not is_instance_valid(hero):
		return
	_time_of_day()
	if not snow.is_empty():
		ground.material.set_shader_parameter("stage", float(_snow_stage()))
	var feet := hero.global_position
	if lightmap:
		lightmap.follow(hero.global_position + Vector2(0, -6))
		_light_skew()
	for lp in lit_props:                               # Lio's lantern is light 0 for the props near him
		var near: bool = lp[1].distance_to(feet) < 110.0
		var pos: Array = lp[2]
		pos[0] = Vector3(feet.x, feet.y - 14.0, 26.0) if near else Vector3(-9999, -9999, 26)
		lp[0].set_shader_parameter("light_pos", pos)
		if near:
			lp[0].set_shader_parameter("light_col", _with_lantern(lp[0].get_shader_parameter("light_col")))
			var rr: Array = lp[0].get_shader_parameter("light_r")
			rr[0] = 80.0
			lp[0].set_shader_parameter("light_r", rr)
	for t in tall:
		var r: Rect2 = t[1]
		var behind: bool = feet.y < t[2] - 2 and feet.y > r.position.y + 8 and feet.x > r.position.x + 3 and feet.x < r.end.x - 3
		t[3] = clampf(t[3] + (dt / 0.2 if behind else -dt / 0.2), 0.0, 1.0)
		var m: ShaderMaterial = t[0]
		m.set_shader_parameter("amount", t[3])
		if t[3] > 0.0:
			m.set_shader_parameter("hole", feet + Vector2(0, -16))


class Townsfolk extends Sprite2D:
	## A person or creature standing in place, playing their idle (npc/cast.json: frame, anchor, anims).
	var entry: Dictionary
	var facing := 0
	var idle := [0, 10, 140]

	func _ready() -> void:
		texture = Game.tex(entry["sheet"])
		var fr: Array = entry.get("frame", [64, 56])
		var an: Array = entry.get("anchor", [32, 46])
		hframes = texture.get_width() / int(fr[0])
		vframes = texture.get_height() / int(fr[1])
		centered = false
		offset = -Vector2(an[0], an[1])
		var dirs: Array = entry.get("dirs", ["down", "left", "right", "up"])
		facing = maxi(0, dirs.find(entry.get("dir", "down")))
		if entry.has("anims"):
			idle = entry["anims"].get("idle", entry["anims"].values()[0])
		add_child(Actor.make_shadow(Vector2i(19, 5) if int(fr[0]) <= 64 else Vector2i(27, 7)))
		var m := ShaderMaterial.new()
		m.shader = Actor.FLASH
		m.set_shader_parameter("tod", Game.tod)
		material = m

	func _process(_dt: float) -> void:
		var rows_per: int = entry.get("dirs", [0, 0, 0, 0]).size()
		frame = (int(idle[0]) + (facing if rows_per > 1 else 0)) * hframes + (Game.now() / int(idle[2])) % int(idle[1])
