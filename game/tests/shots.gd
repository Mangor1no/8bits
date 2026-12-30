extends Node
## Renders the slice for real (scripts/godot shots, under Xvfb) and saves screenshots to .shots/ in the repo:
## the cottage on arrival (title, font, shadows), the meadow, and the arena mid-fight.

const OUT := "/work/.shots/"


func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT + name + ".png")
	print("SHOT " + name)


func region() -> void:
	## The huge map, at every time of the day and in every weather.
	await get_tree().create_timer(1.6).timeout
	Game.go("region", "start", "wickhaven")
	await get_tree().create_timer(3.0).timeout
	var g: Region = get_tree().current_scene.get_child(0)
	var n := 0
	for q in [[Vector2(3010, 1740), 1.0, "clear"], [Vector2(2560, 1660), 1.0, "rain"], [Vector2(3600, 1640), 1.0, "clear"], [Vector2(2260, 2640), 300.0, "clear"], [Vector2(780, 570), 300.0, "storm"],
			[Vector2(3010, 1560), 500.0, "clear"], [Vector2(2560, 1660), 500.0, "snow"], [Vector2(4464, 700), 1.0, "fog"], [Vector2(4524, 2440), 1.0, "snow"], [Vector2(3000, 2380), 300.0, "clear"],
			[Vector2(2800, 1722), 1.0, "clear"], [Vector2(3690, 1150), 1.0, "clear"], [Vector2(3690, 1150), 500.0, "clear"], [Vector2(3000, 2470), 500.0, "clear"]]:
		Region.went = q[1]
		Region.asked = q[2]
		g.hero.position = q[0]
		g.hero.safe_until = Game.now() + 100000
		g.camera.pos = q[0]
		g.camera.goal = q[0]
		g.camera.last = q[0]
		g._day(true)
		await get_tree().create_timer(1.3).timeout
		if n == 3:
			for f in g.grounds[0]["foes"]:
				if f:
					f.take_hit(999, g.hero.position, {})
			await get_tree().create_timer(0.5).timeout
		await shot("region-%d-%s" % [n, q[2]])
		n += 1
	g.hud.open_map(true)
	await get_tree().create_timer(0.3).timeout
	await shot("region-map")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(240.0, true).timeout.connect(func(): get_tree().quit(1))
	if "region" in OS.get_cmdline_user_args():
		await region()
		get_tree().quit()
		return
	await get_tree().create_timer(1.4).timeout
	await shot("1-cottage")
	var lv0: Level = get_tree().current_scene.get_child(0)
	lv0.hud.open_bag(true)
	await get_tree().create_timer(2.0).timeout
	await shot("0-bag-reveal")
	get_tree().root.get_children().filter(func(x): return x is Bag)[0].close()
	await get_tree().process_frame
	lv0.hud.open_travel("mossback")
	await get_tree().create_timer(0.3).timeout
	await shot("0-travel")
	get_tree().root.get_children().filter(func(x): return x is Travel)[0].go("")
	await get_tree().process_frame
	var l: Level = get_tree().current_scene.get_child(0)
	l.hud.open_showcase()
	await get_tree().process_frame
	var sc: Showcase = get_tree().root.get_children().filter(func(n): return n is Showcase)[0]
	sc.do("tab:2")
	await get_tree().create_timer(0.3).timeout
	await shot("5-showcase-folk")
	sc.do("tab:4")
	sc.open_detail(26)
	await get_tree().create_timer(0.3).timeout
	await shot("6-showcase-boss")
	sc.do("tab:0")
	sc.open_detail(0)
	sc.do("rank"); sc.do("rank"); sc.do("rank"); sc.do("turn")
	await get_tree().create_timer(0.3).timeout
	await shot("7-showcase-hero")
	sc.do("close")
	await get_tree().process_frame
	var hero: Hero = get_tree().get_first_node_in_group("hero")
	hero.position = Vector2(250, 236)
	await get_tree().create_timer(1.2).timeout
	await shot("2-meadow")
	hero.position = Vector2(948, 368)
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
	var n := 8
	for a in Game.data("overworld/areas.json"):
		if a["id"] == "mae-house":
			continue
		Game.go("overworld", "post", a["id"])
		await get_tree().create_timer(2.0).timeout
		var h: Hero = get_tree().get_first_node_in_group("hero")
		h.position = Vector2(h.position.x + 330, h.position.y + 20)
		await get_tree().create_timer(0.8).timeout
		await shot("%d-%s" % [n, a["id"]])
		n += 1
		var lv = get_tree().current_scene.get_child(0)
		if a["id"] == "mossback":
			h.position = Vector2(400, 214)
			await get_tree().create_timer(0.5).timeout
			await shot("%d-pond" % n)
			n += 1
		if a["id"] == "frostpeak":
			lv.snow_from = Game.now() - 20000
			h.position = Vector2(150, 330)
			h.touch_move = Vector2.RIGHT
			await get_tree().create_timer(1.0).timeout
			h.touch_move = Vector2.ZERO
			await shot("%d-snow-settled" % n)
			n += 1
	for bid in ["gloomhound", "colossus", "hollow-keeper"]:
		Game.return_area = "mae-house"
		Game.go("arena", "start", bid)
		await get_tree().create_timer(1.6).timeout
		var b: Boss = get_tree().get_first_node_in_group("boss")
		var hh: Hero = get_tree().get_first_node_in_group("hero")
		hh.safe_until = Game.now() + 100000
		hh.position = b.position + Vector2(10, 40)
		for i in 40:
			await get_tree().create_timer(0.05).timeout
			if b.state == "windup" and b.marker.progress > 0.5:
				break
		await shot("%d-boss-%s" % [n, bid])
		n += 1
	Game.go("title", "start")
	await get_tree().create_timer(2.5).timeout
	await shot("%d-title" % n)
	n += 1
	Game.toggle_crt()
	await get_tree().create_timer(0.5).timeout
	if Game.crt:
		await shot("%d-title-crt" % n)
		Game.toggle_crt()
	get_tree().quit()
