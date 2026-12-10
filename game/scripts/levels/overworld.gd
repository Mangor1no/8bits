extends Level
## An overworld area baked by the art build (art/src/builders/overworld_assets.py for Mae's cottage,
## regions.py for the rest): sprites/overworld/<area>.json. The technique skills at work here: y-sorted props
## with multiply shadows and a dithered see-through hole (see-through-cover), distance-field water
## (pixel-water), colour-cycled lava (color-cycling), stepped lights in the dark (pixel-lighting), tall grass,
## snow and fireflies (foliage-and-props, snow-ice-trails), and the lantern post's fast travel.

const SEE_THROUGH := preload("res://shaders/seethrough.gdshader")
const WATER := preload("res://shaders/water.gdshader")
const LAVA := preload("res://shaders/lava.gdshader")

var area_id := "mae-house"
var tall := []                                        # [sprite, Rect2 (top-left, size), base, amount]
var lantern: PointLight2D


func _ready() -> void:
	var d: Dictionary = Game.data("overworld/%s.json" % area_id)
	var ground := Sprite2D.new()
	ground.texture = Game.tex(d["ground"])
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	if d.has("water"):
		_water(d["water"])
	if d.has("lava"):
		_lava(d["lava"])
	setup_world()
	var atlas := Game.tex(d["props_sheet"])
	for p in d["props"]:
		_prop(p, atlas)
	for b in d["blocks"]:
		block(b)
	for person in d.get("people", []):
		_person(person)
	for e in d.get("exits", []):
		_exit(e)
	for f in d.get("foes", []):
		var foe := Foe.new()
		foe.kind = f["kind"]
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


func _prop(p: Dictionary, atlas: Texture2D) -> void:
	var r: Array = p["rect"]
	var top := Vector2(p["pos"][0], p["pos"][1])
	var base := float(p["base"])
	var s: Sprite2D
	if p.has("anim"):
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
	if int(r[3]) >= 40:                                # tall enough to hide Lio: the see-through hole
		var m := ShaderMaterial.new()
		m.shader = SEE_THROUGH
		s.material = m
		tall.append([s, Rect2(top, Vector2(r[2], r[3])), base, 0.0])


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
	## A dark area: the world multiplied by a violet dusk, lit by stepped lights (fires, lava, the post) and
	## Lio's own lantern.
	var cm := CanvasModulate.new()
	cm.color = Color(d["dark"])
	add_child(cm)
	for l in d.get("lights", []):
		var light := PointLight2D.new()
		light.texture = Scenery.stepped_light(int(l[2]))
		light.color = Color(l[3])
		light.energy = 1.1
		light.position = Vector2(l[0], l[1])
		light.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		add_child(light)
	lantern = PointLight2D.new()
	lantern.texture = Scenery.stepped_light(56)
	lantern.color = Color("#ffd27a")
	lantern.energy = 0.9
	lantern.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(lantern)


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
	add_child(a)
	a.body_entered.connect(func(body): if body is Hero: Game.go(e["to"], e["spawn"]))


func _post(at: Vector2) -> void:
	## Walk up to the lantern post to travel (fast travel between the regions' posts).
	var a := Area2D.new()
	var s := CollisionShape2D.new()
	var shape := CircleShape2D.new()
	shape.radius = 11
	s.shape = shape
	s.position = at + Vector2(0, 6)
	a.add_child(s)
	add_child(a)
	a.body_entered.connect(func(body): if body is Hero: hud.open_travel(area_id))


func _process(dt: float) -> void:
	if not is_instance_valid(hero):
		return
	if lantern:
		lantern.position = hero.global_position + Vector2(0, -14)
	var feet := hero.global_position
	for t in tall:
		var r: Rect2 = t[1]
		var behind: bool = feet.y < t[2] - 2 and feet.y > r.position.y + 8 and feet.x > r.position.x + 3 and feet.x < r.end.x - 3
		t[3] = clampf(t[3] + (dt / 0.2 if behind else -dt / 0.2), 0.0, 1.0)
		var m: ShaderMaterial = t[0].material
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

	func _process(_dt: float) -> void:
		var rows_per: int = entry.get("dirs", [0, 0, 0, 0]).size()
		frame = (int(idle[0]) + (facing if rows_per > 1 else 0)) * hframes + (Game.now() / int(idle[2])) % int(idle[1])
