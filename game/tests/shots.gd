extends Node
## Renders the slice for real (scripts/godot shots, under Xvfb) and saves screenshots to .shots/ in the repo:
## the cottage on arrival (title, font, shadows), the meadow, and the arena mid-fight.

const OUT := "/work/.shots/"


func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(OUT + name + ".png")
	print("SHOT " + name)


func beside() -> void:
	## Lio beside what is broad and round: the statue, the fountain, a tent, the turtle.
	await get_tree().create_timer(1.6).timeout
	var n := 0
	for where in ["wickhaven", "mossback"]:
		Game.go("region", "start", where)
		await get_tree().create_timer(3.0).timeout
		var g: Region = get_tree().current_scene.get_child(0)
		for q in ([[Vector2(5060, 1083), Vector2.LEFT, 500.0, "snow"], [Vector2(4840, 1083), Vector2.RIGHT, 500.0, "clear"], [Vector2(4990, 1030), Vector2.DOWN, 1.0, "clear"], [Vector2(5470, 1172), Vector2.LEFT, 1.0, "clear"], [Vector2(5306, 1172), Vector2.RIGHT, 1.0, "clear"]] if where == "wickhaven" else
				[[Vector2(2690, 1782), Vector2.LEFT, 1.0, "clear"], [Vector2(2430, 1782), Vector2.RIGHT, 1.0, "clear"], [Vector2(5130, 1366), Vector2.LEFT, 1.0, "clear"], [Vector2(5150, 2440), Vector2.LEFT, 1.0, "clear"]]):
			Region.went = q[2]
			Region.asked = q[3]
			g.hero.position = q[0]
			g.hero.safe_until = Game.now() + 100000
			g.camera.jump(q[0])
			g._day(true)
			await get_tree().create_timer(0.8).timeout
			g.hero.touch_move = q[1]
			await get_tree().create_timer(0.9).timeout
			g.hero.touch_move = Vector2.ZERO
			await get_tree().create_timer(0.5).timeout
			await shot("beside-%d" % n)
			n += 1


func saltmere() -> void:
	## The coast: the white town, the Court in its lagoon, the beach, the salt pans; he wades in the lagoon.
	await get_tree().create_timer(1.6).timeout
	Game.go("region", "harbour", "saltmere")
	await get_tree().create_timer(4.0).timeout
	var g: Region = get_tree().current_scene.get_child(0)
	var n := 0
	for q in [[Vector2(5470, 1470), 1.0, "clear"], [Vector2(5020, 1310), 1.0, "clear"], [Vector2(5190, 1770), 1.0, "clear"], [Vector2(480, 2140), 1.0, "clear"], [Vector2(830, 2050), 1.0, "clear"], [Vector2(1100, 2240), 1.0, "clear"],
			[Vector2(1640, 2200), 1.0, "clear"], [Vector2(3060, 2330), 1.0, "clear"], [Vector2(3262, 1000), 1.0, "clear"], [Vector2(480, 2140), 500.0, "clear"], [Vector2(5470, 1600), 500.0, "clear"], [Vector2(5190, 1770), 300.0, "rain"],
			[Vector2(5470, 1470), 1.0, "snow"], [Vector2(830, 2050), 500.0, "snow"]]:
		Region.went = q[1]
		Region.asked = q[2]
		g.hero.position = q[0]
		g.hero.safe_until = Game.now() + 100000
		g.camera.jump(q[0])
		g._day(true)
		await get_tree().create_timer(1.4).timeout
		await shot("saltmere-%d" % n)
		n += 1


func region() -> void:
	## The huge map, at every time of the day and in every weather.
	await get_tree().create_timer(1.6).timeout
	Game.go("region", "start", "wickhaven")
	await get_tree().create_timer(3.0).timeout
	var g: Region = get_tree().current_scene.get_child(0)
	var n := 0
	for q in [[Vector2(4960, 1140), 1.0, "clear"], [Vector2(4510, 1060), 1.0, "rain"], [Vector2(5550, 1040), 1.0, "clear"], [Vector2(4400, 2316), 300.0, "clear"], [Vector2(780, 570), 300.0, "storm"],
			[Vector2(4960, 960), 500.0, "clear"], [Vector2(4510, 1060), 500.0, "snow"], [Vector2(1600, 1480), 1.0, "fog"], [Vector2(5150, 2672), 1.0, "snow"], [Vector2(4950, 1780), 300.0, "clear"],
			[Vector2(4750, 1122), 1.0, "clear"], [Vector2(5640, 550), 1.0, "clear"], [Vector2(5640, 550), 500.0, "clear"], [Vector2(4950, 1870), 500.0, "clear"]]:
		Region.went = q[1]
		Region.asked = q[2]
		g.hero.position = q[0]
		g.hero.safe_until = Game.now() + 100000
		g.camera.pos = q[0]
		g.camera.goal = q[0]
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


func hud() -> void:
	## The HUD (ui/hud.gd) where it has to be read: in the town by day, at night and in snow, in a camp whose fire burns warm, and with a boss; well and nearly beaten; with a keyboard and with thumbs;
	## and on a smaller screen.
	var to := func(kind: String, what: String) -> void:
		await get_tree().create_timer(0.5).timeout
		while Game._busy:
			await get_tree().process_frame
		Game.go(kind, "start", what)
		while Game._busy:
			await get_tree().process_frame
	await to.call("region", "wickhaven")
	var g: Region = get_tree().current_scene.get_child(0)
	var h := g.hud
	var at := func(p: Vector2, went: float, weather: String) -> void:
		Region.went = went
		Region.asked = weather
		g.hero.position = p
		g.camera.pos = p
		g.camera.goal = p
		g._day(true)
		h.title = ""
		await get_tree().create_timer(1.3).timeout
	var found := func(names: Array) -> void:
		for it: Dictionary in Game.data("extras/extras.json")["ui"]["items"]:
			if it["name"] in names:
				h.tell(it["name"], Color(Game.data("extras/extras.json")["ui"]["rarity"][it["rarity"]][1]))
	Game.purse.level = 4
	Game.purse.xp = Purse.need(4) * 6 / 10
	Game.purse.gold = 1284
	g.hero.strengthen(true)
	Hud.fingers = false
	await at.call(Vector2(4960, 1140), 1.0, "clear")
	h.show_title("Wickhaven")
	found.call(["Healing Draught", "Star Crystal"])
	await get_tree().create_timer(0.5).timeout
	await shot("hud-day")
	await at.call(Vector2(4960, 960), 500.0, "clear")
	found.call(["Amber Cap", "Ember Shard", "Frost Shard", "Night Pearl"])
	g.hero.hp = roundi(g.hero.max_hp * 0.47)
	await get_tree().create_timer(0.8).timeout
	g.hero.hp = roundi(g.hero.max_hp * 0.2)
	g.hero.step_charges = 1
	g.hero.step_recharge_at = Game.now() + 1500
	await get_tree().create_timer(0.14).timeout
	await shot("hud-night-low")
	Hud.fingers = true
	g.hero.hp = roundi(g.hero.max_hp * 0.75)
	await at.call(Vector2(5150, 2672), 1.0, "snow")
	await shot("hud-snow-thumbs")
	var camp: Dictionary = g.grounds.filter(func(x): return x["name"] == "The Drowned Graves")[0]
	g.hero.safe_until = Game.now() + 100000
	await at.call(camp["at"], 300.0, "clear")
	g._burns(camp, true)
	g.hero.hp = g.hero.max_hp
	await get_tree().create_timer(0.35).timeout
	await shot("hud-camp-warm")
	get_tree().root.size_changed.disconnect(Game._fit)
	get_tree().root.content_scale_size = Game.view_of(Vector2(2796, 1290))              # (so much does a phone of 6.7 inches show)
	h.show_title(h.title)
	await get_tree().create_timer(0.4).timeout
	await shot("hud-camp-small")
	get_tree().root.size_changed.connect(Game._fit)
	Game._fit()
	await to.call("arena", "vanguard")
	var a: Level = get_tree().current_scene.get_child(0)
	a.hero.safe_until = Game.now() + 100000
	a.hero.hp = 80
	a.hud.boss.hp = a.hud.boss.max_hp * 7 / 10
	await get_tree().create_timer(0.8).timeout
	a.hud.boss.hp = a.hud.boss.max_hp * 6 / 10
	a.hud._press(1, a.hud.attack_at())
	a.hud._press(0, a.hud.stick_rests() + Vector2(30, -20))
	a.hud.stick_at += Vector2(20, -14)
	await get_tree().create_timer(0.14).timeout
	await shot("hud-boss-thumbs")


func arts() -> void:
	## The Light Arts (actors/arts.gd): their buttons while they recover, and full of light; those of all six classes on the same ground; each of the Knight's four as it strikes; and a boss's bar on top.
	while Game._busy:
		await get_tree().process_frame
	await get_tree().create_timer(0.5).timeout
	Game.go("region", "start", "wickhaven")
	while Game._busy:
		await get_tree().process_frame
	var g: Region = get_tree().current_scene.get_child(0)
	var hero := g.hero
	var his := hero.arts
	var at := func(p: Vector2, went: float) -> void:
		Region.went = went
		Region.asked = "clear"
		hero.position = p
		g.camera.pos = p
		g.camera.goal = p
		g._day(true)
		g.hud.title = ""
		await get_tree().create_timer(1.3).timeout
	Game.purse.level = 6
	Game.purse.xp = Purse.need(6) / 3
	Game.purse.gold = 2310
	hero.strengthen(true)
	Hud.fingers = true
	await at.call(Vector2(4960, 1140), 1.0)
	his.vow = 1
	for i in 4:                                            # each at another stage
		his.back_at[i] = Game.now() + roundi(float(his.four[i]["cooldown_s"]) * 1000.0 * [0.1, 0.35, 0.62, 0.9][i])
	await get_tree().process_frame
	await get_tree().process_frame
	await shot("arts-recover")
	his.back_at = [0, 0, 0, 0] as Array[int]
	his.vow = 3
	await get_tree().process_frame
	await shot("arts-surged")
	Hud.fingers = false
	his.back_at[1] = Game.now() + 3000
	his.vow = 2
	await get_tree().process_frame
	await shot("arts-keys")
	Hud.fingers = true
	his.back_at = [0, 0, 0, 0] as Array[int]
	for q in [[0, Vector2(0.9, -0.35)], [2, Vector2(-0.7, 0.1)]]:          # aimed by hand: along a line, at a spot
		g.hud.held[7] = q[0]
		g.hud.aimed[7] = [g.hud.art_at(q[0]), q[1]]
		await get_tree().process_frame
		await shot("arts-aim-%d" % (int(q[0]) + 1))
	g.hud.held.clear()
	g.hud.aimed.clear()
	for c: String in Arts.table():
		hero.kind = c
		await get_tree().process_frame
		await shot("arts-of-" + c)
	hero.kind = "knight"
	# each of the Knight's four, caught by what happens, among shadows that stand where one sees it
	Game.go("arena", "start", "")
	while Game._busy:
		await get_tree().process_frame
	await get_tree().create_timer(1.5).timeout
	var a: Level = get_tree().current_scene.get_child(0)
	hero = a.hero
	his = hero.arts
	hero.safe_until = 0
	var stands := func(spots: Array) -> void:
		for f in get_tree().get_nodes_in_group("foe"):
			f.queue_free()
		await get_tree().process_frame
		for i in spots.size():
			var f := Foe.of(["hollow-knight", "silent-ghost", "gloomling", "long-night-shade", "night-drummer"][i % 5])
			f.position = spots[i]
			a.world.add_child(f)
			f.max_hp = 4000
			f.hp = 4000
			f.next_attack = Game.now() + 1000000
			f.dir = 4
			f.aim = PI
		await get_tree().create_timer(0.75).timeout
		for f in get_tree().get_nodes_in_group("foe"):
			f.next_attack = Game.now() + 1000000
			f.stats["speed"] = 0.0
		hero.position = Vector2(60, 190)
		hero.dir = 0
		his.back_at = [0, 0, 0, 0] as Array[int]
		his.calls.clear()
	var until := func(done: Callable) -> void:
		for i in 6000:
			if done.call():
				return
			await get_tree().process_frame
	var some := func(what: Variant) -> Array: return (a.world.get_children() + a.get_children()).filter(func(n): return is_instance_of(n, what))
	for surged in [false, true]:
		var more := "-surged" if surged else ""
		await stands.call([Vector2(150, 190), Vector2(140, 140), Vector2(138, 238), Vector2(112, 102), Vector2(104, 268)])
		his.vow = 3 if surged else 1
		his.ask(0)
		await until.call(func(): return some.call(Arts.Hook).filter(func(h): return h.who != null).size() >= (4 if surged else 3))
		await shot("art-1-chain" + more)
		await stands.call([Vector2(120, 190), Vector2(165, 160), Vector2(205, 200), Vector2(160, 235)])
		his.vow = 3 if surged else 1
		his.ask(1)
		await until.call(func(): return some.call(Arts.Disc).any(func(d): return d.had.size() == 2 and d.goal != null and d.global_position.distance_to(d.goal.global_position) < 34.0))
		await shot("art-2-shield" + more)
		await until.call(func(): return some.call(Arts.Disc).is_empty())
		await stands.call([Vector2(135, 190), Vector2(160, 168), Vector2(168, 205), Vector2(112, 212)])
		his.vow = 3 if surged else 1
		his.ask(2)
		await until.call(func(): return not his.bells.is_empty() and his.bells[0].landed)
		await get_tree().create_timer(0.1 if not surged else 1.25).timeout
		await shot("art-3-bell" + more)
		await until.call(func(): return his.bells.is_empty())
		await stands.call([Vector2(104, 190), Vector2(108, 160), Vector2(108, 222), Vector2(130, 180)])
		his.vow = 3 if surged else 1
		his.ask(3)
		await get_tree().create_timer(0.16).timeout
		if not surged:
			await shot("art-4-moment")
		await until.call(func(): return not some.call(Arts.Stand).is_empty())
		await get_tree().create_timer(1.2).timeout
		await shot("art-4-stand" + more)
		await until.call(func(): return some.call(Arts.Stand).is_empty())
		await get_tree().create_timer(0.05).timeout
		await shot("art-4-burst" + more)
		await get_tree().create_timer(1.0).timeout
	Game.go("arena", "start", "vanguard")
	while Game._busy:
		await get_tree().process_frame
	await get_tree().create_timer(0.5).timeout
	var l: Level = get_tree().current_scene.get_child(0)
	l.hero.safe_until = Game.now() + 1000000
	l.hud.boss.hp = l.hud.boss.max_hp * 7 / 10
	l.hero.arts.back_at[0] = Game.now() + 3600
	l.hero.arts.vow = 2
	l.hud.show_title("Cleansed!")
	await get_tree().create_timer(0.8).timeout
	l.hud.boss.hp = l.hud.boss.max_hp * 6 / 10
	await get_tree().create_timer(0.14).timeout
	await shot("boss-on-top")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(240.0, true).timeout.connect(func(): get_tree().quit(1))
	if "arts" in OS.get_cmdline_user_args():
		await arts()
		get_tree().quit()
		return
	if "hud" in OS.get_cmdline_user_args():
		await hud()
		get_tree().quit()
		return
	if "border" in OS.get_cmdline_user_args():
		await border()
		return
	if "beside" in OS.get_cmdline_user_args():
		await beside()
		get_tree().quit()
		return
	if "saltmere" in OS.get_cmdline_user_args():
		await saltmere()
		get_tree().quit()
		return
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
		if a["id"] == "mae-house" or Game.data("overworld/%s.json" % a["id"]).has("piece"):
			continue
		Game.go("overworld", "post", a["id"])
		await get_tree().create_timer(2.0).timeout
		var h: Hero = get_tree().get_first_node_in_group("hero")
		h.position = Vector2(h.position.x + 330, h.position.y + 20)
		await get_tree().create_timer(0.8).timeout
		await shot("%d-%s" % [n, a["id"]])
		n += 1
		var lv = get_tree().current_scene.get_child(0)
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


func border() -> void:
	## Out of Wickhaven on the road, along it, and into Mossback Hills; then its village by day and by night.
	await get_tree().create_timer(1.8).timeout           # (the cottage comes first)
	Region.went = 0.0
	Game.go("region", "start", "wickhaven")
	await get_tree().create_timer(4.0).timeout
	var h: Hero = get_tree().get_first_node_in_group("hero")
	h.position = Vector2(170, 1934)
	await get_tree().create_timer(1.2).timeout
	await shot("border-1-wickhaven")
	h.touch_move = Vector2.LEFT
	var n := 0
	for i in 400:
		await get_tree().process_frame
		if Game._busy:
			break
	for k in 4:
		await get_tree().create_timer(0.55).timeout
		await shot("border-2-road-%d" % k)
	for i in 900:
		await get_tree().process_frame
		if not Game._busy:
			break
	await get_tree().create_timer(0.3).timeout
	await shot("border-3-mossback")
	h = get_tree().get_first_node_in_group("hero")
	for at in [["square", Vector2(5120, 2172)], ["hall", Vector2(5120, 1846)], ["market", Vector2(5010, 2320)], ["warren", Vector2(4560, 1240)], ["gate", Vector2(5760, 2070)]]:
		h.position = at[1]
		await get_tree().create_timer(1.1).timeout
		await shot("mossback-%s" % at[0])
	Region.went = 430.0
	h.position = Vector2(5120, 2172)
	await get_tree().create_timer(7.0).timeout
	await shot("mossback-square-night")
