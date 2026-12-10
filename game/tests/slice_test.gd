extends Node
## Plays the slice headless (scripts/godot test): the cottage, the road east, the arena fight with real
## swings, the return home. Prints PASS/FAIL lines and quits with the failure count as exit code.

var fails := 0


func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1


func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func level() -> Node:
	var main := get_tree().current_scene
	return main.get_child(0) if main.get_child_count() > 0 else null


func wait_for(script_name: String, max_frames := 600) -> bool:
	for i in max_frames:
		var l := level()
		if l and l.get_script().resource_path.ends_with(script_name) and not get_tree().paused:
			return true
		await get_tree().physics_frame
	return false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# a script error stops this coroutine without quitting: fail after 90 s instead of hanging
	get_tree().create_timer(90.0, true).timeout.connect(func():
		print("FAIL the test did not finish (a script error?)\nTESTS FAILED: timeout")
		get_tree().quit(1))
	check(await wait_for("overworld.gd"), "the game opens at Mae's cottage")
	var l: Node = level()
	var hero: Hero = get_tree().get_first_node_in_group("hero")
	check(hero != null and hero.position == Vector2(241, 572), "Lio starts at the garden gate")
	check(Game.font != null and Game.font.antialiasing == TextServer.FONT_ANTIALIASING_NONE, "the UI font is loaded, unsmoothed")
	check(hero.shadow != null and hero.shadow.material.blend_mode == CanvasItemMaterial.BLEND_MODE_MUL, "Lio's shadow is a multiply")
	check(int(Game.data("overworld/mae-house.json")["size"][1]) >= 640, "the area is at least a screen tall")
	check(l.world.get_child_count() > 80, "the cottage's props are placed (%d)" % l.world.get_child_count())
	check(l.blocks.get_child_count() > 60, "the props block movement (%d shapes)" % l.blocks.get_child_count())

	# the character showcase: everyone, by group; the game waits behind it
	l.hud.open_showcase()
	await frames(2)
	var sc: Showcase = get_tree().root.get_children().filter(func(n): return n is Showcase)[0]
	var counts := Showcase.TABS.map(func(t): return sc.groups[t].size())
	check(get_tree().paused and counts == [2, 6, 46, 29, 27], "the showcase lists everyone, the game paused %s" % [counts])
	var missing := []
	for t in Showcase.TABS:
		for e in sc.groups[t]:
			for s in e["sheets"]:
				if not ResourceLoader.exists(Game.SPRITES + s[1]):
					missing.append(s[1])
	check(missing.is_empty(), "every character's sheet is in the build %s" % [missing])
	sc.do("tab:4")
	sc.open_detail(26)
	sc.do("anim")
	sc.do("turn")
	await frames(2)
	check(sc.stage_sprite != null and sc.stage_sprite.texture != null, "a boss stands on the stage (%s)" % sc.current()["name"])
	sc.do("close")
	await frames(2)
	check(not get_tree().paused, "closing the showcase resumes the game")

	# walking: holding right moves him and he faces right
	var x0 := hero.position.x
	hero.touch_move = Vector2.RIGHT
	await frames(20)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x > x0 + 15 and hero.dir == 0, "he runs right (%.0f px)" % (hero.position.x - x0))
	# a tree trunk blocks him: walk into the bottom-right apple tree's foot from the left
	hero.position = Vector2(300, 634)              # the trunk's foot is x 324-342, y 629-637
	hero.touch_move = Vector2.RIGHT
	await frames(60)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x < 324, "a trunk stops him (x %.0f)" % hero.position.x)

	# the meadow path north: he can walk up it from the cottage
	hero.position = Vector2(200, 300)
	hero.touch_move = Vector2.UP
	await frames(90)
	hero.touch_move = Vector2.ZERO
	check(hero.position.y < 220, "he walks up the meadow path (y %.0f)" % hero.position.y)

	# the road east leads to the arena
	hero.position = Vector2(420, 576)
	hero.touch_move = Vector2.RIGHT
	check(await wait_for("arena.gd"), "the road east leads to the arena")
	await frames(60)
	var foes := get_tree().get_nodes_in_group("foe")
	check(foes.size() == 3, "three shadows wait in the arena (%d)" % foes.size())
	hero = get_tree().get_first_node_in_group("hero")

	# a real swing: stand beside a foe, press attack, it loses HP
	var f: Foe = foes[0]
	f.next_attack = Game.now() + 100000
	hero.position = f.position + Vector2(0, 14)
	hero.dir = 6
	var hp0 := f.hp
	hero.touch_attack = true
	await frames(30)
	check(f.hp < hp0, "a swing lands (%d -> %d)" % [hp0, f.hp])
	check(f.stop_until > 0, "the hit froze the foe (hit stop)")

	# a foe's strike hurts him once, and the i-frames ignore a second strike at once
	var hp_before := hero.hp
	hero.take_hit(8, f.position, {"hitstop_ms": 0}, 0)
	hero.take_hit(8, f.position, {"hitstop_ms": 0}, 0)
	check(hero.hp == hp_before - 8, "i-frames ignore the second hit (%d -> %d)" % [hp_before, hero.hp])

	# finish them and the road leads home
	for foe in get_tree().get_nodes_in_group("foe"):
		foe.take_hit(999, hero.position, {"hitstop_ms": 0}, 0)
	await frames(20)
	check(get_tree().get_nodes_in_group("foe").all(func(x): return x.dead), "every shadow falls")
	check(await wait_for("overworld.gd", 900), "the cleared arena sends him home")
	hero = get_tree().get_first_node_in_group("hero")
	check(hero != null and hero.position == Vector2(410, 576), "he comes back on the east road")

	print("TESTS %s: %d failed" % ["PASSED" if fails == 0 else "FAILED", fails])
	get_tree().quit(fails)
