extends Node
## Renders the slice for real (scripts/godot shots, under Xvfb) and saves screenshots to .shots/ in the repo:
## the cottage on arrival (title, font, shadows), the meadow, and the arena mid-fight.

const OUT := "/work/.shots/"


func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT + name + ".png")
	print("SHOT " + name)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().create_timer(1.4).timeout
	await shot("1-cottage")
	var hero: Hero = get_tree().get_first_node_in_group("hero")
	hero.position = Vector2(200, 200)
	await get_tree().create_timer(1.2).timeout
	await shot("2-meadow")
	hero.position = Vector2(420, 576)
	hero.touch_move = Vector2.RIGHT
	await get_tree().create_timer(2.6).timeout
	hero = get_tree().get_first_node_in_group("hero")
	await shot("3-arena")
	var foes := get_tree().get_nodes_in_group("foe")
	if foes.size() > 0:
		hero.position = foes[0].position + Vector2(0, 14)
		hero.dir = 6
		hero.touch_attack = true
		await get_tree().create_timer(0.32).timeout
		await shot("4-hit")
	get_tree().quit()
