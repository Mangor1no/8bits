class_name Level
extends Node2D
## Shared level setup: a y-sorted world for props and actors, static blocks, the hero, camera and HUD.

var spawn_name := "start"
var world: Node2D
var hero: Hero
var blocks: StaticBody2D
var hud: Hud
var camera: FollowCamera


func setup_world() -> void:
	world = Node2D.new()
	world.y_sort_enabled = true
	add_child(world)
	blocks = StaticBody2D.new()
	add_child(blocks)


func block(r: Array) -> void:
	var s := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(r[2], r[3])
	s.shape = shape
	s.position = Vector2(r[0] + r[2] / 2.0, r[1] + r[3] / 2.0)
	blocks.add_child(s)


func prop(tex: Texture2D, region: Rect2, top_left: Vector2, base: float) -> Sprite2D:
	## A standing sprite whose node sits on its base line, so y-sorting puts actors in front or behind.
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	if region.size != Vector2.ZERO:
		s.region_enabled = true
		s.region_rect = region
	s.position = Vector2(top_left.x, base)
	s.offset = Vector2(0, top_left.y - base)
	world.add_child(s)
	return s


func add_hero(at: Vector2, facing: int) -> void:
	hero = Hero.new()
	hero.position = at
	world.add_child(hero)
	hero.dir = facing


func add_camera(bounds: Rect2, title := "") -> void:
	var cam := FollowCamera.new()
	cam.target = hero
	cam.bounds = bounds
	add_child(cam)
	camera = cam
	hud = Hud.new()
	hud.hero = hero
	add_child(hud)
	if title != "":
		hud.show_title(title, 750)                     # once the iris has opened
