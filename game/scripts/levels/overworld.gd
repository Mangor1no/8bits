extends Level
## Grandma Mae's cottage on the edge of Wickhaven (baked by art/src/builders/overworld_assets.py).
## The road east leads to the temple arena.

const AREA := "overworld/mae-house.json"


func _ready() -> void:
	var d: Dictionary = Game.data(AREA)
	var ground := Sprite2D.new()
	ground.texture = Game.tex(d["ground"])
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	setup_world()
	var atlas := Game.tex(d["props_sheet"])
	for p in d["props"]:
		var r: Array = p["rect"]
		prop(atlas, Rect2(r[0], r[1], r[2], r[3]), Vector2(p["pos"][0], p["pos"][1]), p["base"])
		for b in p["blocks"]:
			block(b)
	for b in d["blocks"]:
		block(b)
	for person in d["people"]:
		_person(person)
	for e in d["exits"]:
		_exit(e)
	var at: Array = d["spawns"].get(spawn_name, d["spawns"]["start"])
	add_hero(Vector2(at[0], at[1]), 2 if spawn_name == "start" else 4)
	add_camera(Rect2(Vector2.ZERO, Vector2(d["size"][0], d["size"][1])), "Mae's Cottage")


func _person(p: Dictionary) -> void:
	var n := Townsfolk.new()
	n.sheet = Game.tex(p["sheet"])
	n.facing = ["down", "left", "right", "up"].find(p["dir"])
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


class Townsfolk extends Sprite2D:
	## A person standing in place, playing their idle (npc sheets: blocks of 4 rows, idle 10 / walk 8 / talk 6).
	var sheet: Texture2D
	var facing := 0

	func _ready() -> void:
		texture = sheet
		hframes = sheet.get_width() / 64
		vframes = sheet.get_height() / 56
		centered = false
		offset = -Vector2(32, 46)
		add_child(Actor.make_shadow(Vector2i(19, 5)))

	func _process(_dt: float) -> void:
		frame = facing * hframes + (Game.now() / 140) % 10
