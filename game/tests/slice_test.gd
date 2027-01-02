extends Node
## Plays the game headless: the cottage and the road east, every place, every boss, and the fights of those that are drawn by hand.
## `-- --test` plays all of PARTS, `-- --test pip siren` only those; scripts/godot test runs them side by side. It prints PASS and FAIL
## lines, and quits with the number of failures.

const PARTS := ["road", "places", "region", "border", "mossback", "saltmere", "folk", "folk_more", "bosses", "hound", "thornmother", "sentinel", "bramblebeast", "mirror", "pip", "caravan", "siren", "wyrm", "troll", "warden", "knight", "scorpion", "golem", "drake", "echo", "vanguard", "despair", "thornwall", "codex", "gate", "doubt", "colossus", "look", "herald", "council", "bargain", "throne", "hud", "arts", "arts_fights", "arts_fights_more"]

var fails := 0
var l: Node
var hero: Hero
var blow := {"hitstop_ms": 0}
var never := 0                                         # ms: later than any of this
var full := 0                                          # a boss's HP before a blow
var whole := 0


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


func until(done: Callable, max_frames := 300) -> bool:
	for i in max_frames:
		if done.call():
			return true
		await get_tree().physics_frame
	return false


## Waits until `thing` is gone, or until done(thing). (A waiting lambda that holds the thing itself complains once the
## thing has been freed, and the whole run counts as failed: so it is asked for by its number.)
func until_gone(thing: Variant, done := Callable(), max_frames := 300) -> bool:
	if not is_instance_valid(thing):
		return true
	var id: int = thing.get_instance_id()
	for i in max_frames:
		if not is_instance_id_valid(id) or done.is_valid() and done.call(instance_from_id(id)):
			return true
		await get_tree().physics_frame
	return false


func wait_for(script_name: String, max_frames := 600) -> bool:
	for i in max_frames:
		var here := level()
		if here and here.get_script().resource_path.ends_with(script_name) and not get_tree().paused:
			return true
		await get_tree().physics_frame
	return false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# a script error stops this coroutine without quitting: fail then instead of hanging
	get_tree().create_timer(420.0, true).timeout.connect(func():
		print("FAIL the test did not finish (a script error?)\nTESTS FAILED: timeout")
		get_tree().quit(1))
	var asked := PARTS.filter(func(p): return p in OS.get_cmdline_user_args())
	check(await wait_for("overworld.gd"), "the game opens at Mae's cottage")
	await until(func(): return not Game._busy)         # (until the screen is open, it goes nowhere else)
	for part in asked if asked else PARTS:
		never = Game.now() + 1000000
		Boss.Marker.slimmest = INF
		await call(part)
		if Boss.Marker.slimmest < INF:
			check(Boss.Marker.slimmest >= (CinderGolem.GUARD_WIDE if part == "golem" else 16.0), "no strike along a line was narrower than 32 px (%.0f)" % (Boss.Marker.slimmest * 2.0))
	print("TESTS %s: %d failed" % ["PASSED" if fails == 0 else "FAILED", fails])
	get_tree().quit(fails)


func scale_of(win: Vector2, size: Vector2) -> int:
	## The scale that the engine takes for a picture of that size (Window._update_viewport_size: aspect kept, whole numbers only).
	var a := size.aspect()
	var shown := win if is_equal_approx(a, win.aspect()) else Vector2(int(win.y * a), win.y) if a < win.aspect() else Vector2(win.x, int(win.x / a))
	return maxi(1, int(minf(shown.x / size.x, shown.y / size.y)))


func road() -> void:
	l = level()
	hero = get_tree().get_first_node_in_group("hero")
	check(hero != null and hero.position == Vector2(769, 364), "Lio starts at the garden gate")
	check(Game.font != null and Game.font.antialiasing == TextServer.FONT_ANTIALIASING_NONE, "the UI font is loaded, unsmoothed")
	var names: Array = Game.data("enemies/bosses.json").values().filter(func(b): return b is Dictionary and b.has("name")).map(func(b): return b["name"]) + ["Mae's Cottage"]
	check(names.size() > 20 and names.all(func(n): return range(n.length()).all(func(i): return Game.font.has_char(n.unicode_at(i)))), "and it has a sign for every letter of every name")
	check(hero.shadow != null and hero.shadow.material.blend_mode == CanvasItemMaterial.BLEND_MODE_MUL, "Lio's shadow is a multiply")
	var small: Array = Game.data("overworld/areas.json").filter(func(a):
		var size: Array = Game.data("overworld/%s.json" % a["id"])["size"]
		return size[0] < Game.MOST.x or size[1] < Game.MOST.y).map(func(a): return a["id"])
	check(small.is_empty(), "every area is wider and higher than the biggest view %s" % [small])
	check(l.world.get_child_count() > 80, "the cottage's props are placed (%d)" % l.world.get_child_count())
	check(l.blocks.get_child_count() > 60, "the props block movement (%d shapes)" % l.blocks.get_child_count())

	# the character showcase: everyone, by group; the game waits behind it
	l.hud.open_showcase()
	await frames(2)
	var sc: Showcase = get_tree().root.get_children().filter(func(n): return n is Showcase)[0]
	var counts := Showcase.TABS.map(func(t): return sc.groups[t].size())
	check(get_tree().paused and counts == [2, 6, 155, 42, 27], "the showcase lists everyone, the game paused %s" % [counts])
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
	await get_tree().process_frame
	await get_tree().process_frame
	check(sc.stage_sprite != null and sc.stage_sprite.texture != null, "a boss stands on the stage (%s; %s, %s, %s)" % [sc.current()["name"], sc.stage_sprite, sc.stage_sprite.texture if sc.stage_sprite else null, sc.anim_names()[sc.anim_i]])
	sc.open_detail(7)
	check(sc.current()["name"] == "The Siren of Grey Water" and sc.stage.get_child(-2).texture == Game.tex("enemies/siren-rock.png"), "the Siren sits on her rock there, too")
	sc.open_detail(8)
	check(sc.current()["name"] == "Bog Wyrm" and sc.stage.get_child(-2).texture == null, "and the Bog Wyrm stands in its hole")
	sc.do("close")
	await frames(2)
	check(not get_tree().paused, "closing the showcase resumes the game")

	# each blow of his has drawings and a light of its own, and so has the Step
	var gate := hero.position
	var lit := func(on: Node) -> Array: return on.get_children().filter(func(n): return n is FX.Vfx and not n.is_queued_for_deletion()).map(func(n): return n.info["name"])
	var blows := []
	var took := []
	var hangs := []
	for i in 3:
		hero.touch_attack = true
		await until(func(): return not hero.swing.is_empty(), 10)
		var from := Game.now()
		await until(func(): return hero.swing_hit, 40)
		took.append(Game.now() - from)
		blows.append([hero.anim, lit.call(hero)[-1], hero.sprite.frame % hero.sprite.hframes])
		var arc := hero.get_child(hero.sprite.get_index() - 1) as FX.Vfx
		hangs.append(arc != null and arc.info["sheets"].has("back") and arc.parts[0].z_index == 0 and arc.parts[1].z_index > 0)
		await until(func(): return hero.swing.is_empty(), 60)
	check(blows == [["attack", "Dawn cut", 3], ["back", "Dawn cut, back", 13], ["third", "Shield burst", 14]], "his three blows are drawn and lit each in its own way %s" % [blows])
	check(took[0] <= 130 and took[1] <= 130 and took[2] <= 230, "and they land as soon as they are seen to %s ms" % [took])
	check(hangs == [true, true, true], "and the far half of each arc hangs right behind him, over whoever stands further back %s" % [hangs])
	hero.touch_move = Vector2(-1, 0)
	hero.touch_attack = true
	await until(func(): return not hero.swing.is_empty(), 10)
	await frames(4)
	var going := hero.anim
	hero.touch_move = Vector2.ZERO
	await frames(2)
	check(going == "run_attack" and hero.anim == "attack" and hero.sprite.frame / hero.sprite.hframes == 2 * 8 + Hero.ROW_OF_DIR8[4], "his legs go on under a blow, and stand when he does")
	await until(func(): return hero.swing.is_empty(), 60)
	hero.position = Vector2(250, 236)                  # in the open
	var there := hero.position
	hero.touch_step = true
	await frames(8)
	check(hero.anim == "step" and hero.sprite.frame % hero.sprite.hframes == 12 and lit.call(hero.get_parent()) == ["Guard step"], "and so is the Step (%s, %d, %s)" % [hero.anim, hero.sprite.frame % hero.sprite.hframes, lit.call(hero.get_parent())])
	await frames(8)
	check(hero.anim == "step" and hero.sprite.frame % hero.sprite.hframes == 14 and absf(there.distance_to(hero.position) - 32.0) < 4.0, "two tiles on he stands up from it (%.0f px)" % there.distance_to(hero.position))
	await frames(24)
	check(hero.anim == "idle" and lit.call(hero.get_parent()).is_empty(), "and all its light is gone")
	hero.position = gate

	# the props that react: the lantern swings as he passes, the chest bumps, a rooster flees and comes home
	var lan: Scenery.Lantern = l.world.get_children().filter(func(n): return n is Scenery.Lantern)[0]
	hero.position = lan.position + Vector2(-30, 30)     # below the post's travel trigger
	hero.touch_move = Vector2.RIGHT
	await frames(40)
	hero.touch_move = Vector2.ZERO
	await frames(10)
	check(absf(lan.angle) > 0.05 and lan.head.region_rect.position.x != 3 * 24, "the lantern swings as he passes (%.2f rad)" % lan.angle)
	var chest: Scenery.Chest = l.world.get_children().filter(func(n): return n is Scenery.Chest)[0]
	hero.position = chest.rest + Vector2(-14, 4)
	await frames(8)
	check(chest.frame == 2 and chest.position.y < chest.rest.y, "the chest bumps, its lid lifting")
	await frames(30)
	var bags: Array = get_tree().root.get_children().filter(func(n): return n is Bag)
	check(bags.size() == 1 and get_tree().paused and bags[0].reveal_from == 0 and bags[0].items.size() == 8, "the chest's loot opens the bag's reveal (%d items)" % (bags[0].items.size() if bags.size() else 0))
	if bags.size():
		var bag: Bag = bags[0]
		await frames(110)
		var leaned := bag.potions.values().any(func(p): return absf(p.lean) > 0.001 or absf(p.bob) > 0.01)
		check(bag.sparks.size() >= 20 and bag.potions.size() == 3 and leaned, "every item lands with its rarity's sparkles; the potions slosh (%d sparkles)" % bag.sparks.size())
		var liquid: int = bag.potions[0]._liquid().size()
		check(liquid == bag.potions[0].amount or absf(liquid - bag.potions[0].amount) <= 2, "a potion keeps its volume as it leans (%d of %d px)" % [liquid, bag.potions[0].amount])
		bag.close()
		await frames(2)
	check(not get_tree().paused, "closing the bag resumes the game")
	# the birds over the meadow, the laundry on its line, and the camera, which goes with him and does nothing else
	var flock: Scenery.Flock = l.get_children().filter(func(n): return n is Scenery.Flock)[0]
	var bird0: Vector2 = flock.agents[0][0]
	var laundry: Scenery.Laundry = l.world.get_children().filter(func(n): return n is Scenery.Laundry)[0]
	var hang: float = laundry.pts.slice(21).map(func(p): return p[0].y).max() - laundry.a.y
	hero.position = laundry.a + Vector2(20, 30)
	hero.touch_move = Vector2.RIGHT
	await frames(40)
	hero.touch_move = Vector2.ZERO
	var swung := laundry.pts.slice(21).any(func(p): return absf(p[0].x - p[1].x) > 0.01)
	check(flock.agents[0][0].distance_to(bird0) > 10 and flock.agents.size() == 14, "a flock of 14 birds wheels over the meadow")
	check(hang > 20 and swung, "the laundry hangs (%.0f px) and moves as he passes" % hang)
	var lamp: Array = Game.data("overworld/mae-house.json")["post"]
	hero.position = Vector2(lamp[0] + 32, lamp[1] + 16)      # beside the post, clear of its travel trigger
	await frames(60)
	var rests: Vector2 = level().camera.global_position
	await frames(60)
	check(level().camera.global_position == rests, "a lantern post doesn't draw the camera: he stands, and it stands (%s)" % (level().camera.global_position - rests))

	var rooster: Scenery.Critter = l.world.get_children().filter(func(n): return n is Scenery.Critter)[0]
	hero.position = rooster.home + Vector2(-30, 0)
	await frames(30)
	var fled := rooster.global_position.distance_to(rooster.home)
	hero.position = rooster.home + Vector2(-150, 60)
	await frames(240)
	check(fled > 15 and rooster.state in ["home", "idle"], "a rooster flees (%.0f px) and walks home" % fled)
	hero.position = Vector2(769, 364)

	# walking: holding right moves him and he faces right
	var x0 := hero.position.x
	hero.touch_move = Vector2.RIGHT
	await frames(20)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x > x0 + 15 and hero.dir == 0, "he runs right (%.0f px)" % (hero.position.x - x0))
	# a tree trunk blocks him: walk into the bottom-right apple tree's foot from the left
	hero.position = Vector2(828, 426)              # the trunk's foot is x 852-870, y 421-429
	hero.touch_move = Vector2.RIGHT
	await frames(60)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x > 832 and hero.position.x < 852, "a trunk stops him (x %.0f)" % hero.position.x)

	# the meadow path west: nothing stands on it, all the way from the cottage's road to the lantern post
	hero.position = Vector2(520, 392)
	for at: Vector2 in [Vector2(400, 352), Vector2(330, 300), Vector2(270, 246), Vector2(200, 228), Vector2(136, 250)]:
		await until(func():
			hero.touch_move = hero.position.direction_to(at)
			return hero.position.distance_to(at) < 6, 240)
	hero.touch_move = Vector2.ZERO
	check(hero.position.distance_to(Vector2(136, 250)) < 8, "he walks the meadow path to the lantern post (%s)" % [hero.position.round()])

	# the road east leads to the arena
	hero.position = Vector2(948, 368)
	hero.touch_move = Vector2.RIGHT
	check(await wait_for("arena.gd"), "the road east leads to the arena")
	await frames(60)
	var foes := get_tree().get_nodes_in_group("foe")
	check(foes.size() == 5, "five shadows wait in the arena (%d)" % foes.size())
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
	await until(func() -> bool:
		for foe in get_tree().get_nodes_in_group("foe"):                 # (the ink shade can be under the floor just now)
			foe.take_hit(999, hero.position, {"hitstop_ms": 0}, 0)
		return get_tree().get_nodes_in_group("horde").all(func(x): return x.dead), 300)
	await frames(20)
	check(get_tree().get_nodes_in_group("horde").all(func(x): return x.dead), "every shadow falls")
	check(await wait_for("overworld.gd", 900), "the cleared arena sends him home")
	hero = get_tree().get_first_node_in_group("hero")
	check(hero != null and hero.position == Vector2(938, 368), "he comes back on the east road")


func places() -> void:
	# the lantern post's travel menu, then every region's first area
	l = level()
	l.hud.open_travel("mae-house")
	await frames(2)
	var tr: Travel = get_tree().root.get_children().filter(func(n): return n is Travel)[0]
	check(tr.areas.size() == 9, "the lantern posts reach nine areas (%d)" % tr.areas.size())
	tr.go("")
	await frames(2)
	check(not get_tree().paused, "'Stay here' closes the travel menu")
	for a in Game.data("overworld/areas.json"):
		if Game.data("overworld/%s.json" % a["id"]).has("piece"):
			continue                                   # (a huge map: it has a part of its own here)
		Game.go("overworld", "post", a["id"])
		check(await wait_for("overworld.gd", 900) and level().area_id == a["id"], "travelled to %s" % a["name"])
		await frames(10)
		l = level()
		var d: Dictionary = Game.data("overworld/%s.json" % a["id"])
		var roaming := get_tree().get_nodes_in_group("foe")
		check(l.world.get_child_count() > 30 and roaming.size() == d.get("foes", []).size(),
			"%s: %d things, %d shadows roaming" % [a["name"], l.world.get_child_count(), roaming.size()])
		if d.has("water"):
			check(l.get_children().any(func(n): return n is Sprite2D and n.material is ShaderMaterial and n.material.shader.resource_path.ends_with("water.gdshader")), "%s: the water shader runs" % a["name"])
		if d.has("lava"):
			check(l.get_children().any(func(n): return n is Sprite2D and n.material is ShaderMaterial and n.material.shader.resource_path.ends_with("lava.gdshader")), "%s: the lava cycles" % a["name"])
		if d.has("dark"):
			check(l.lightmap != null and not l.lightmap.lantern.is_empty(), "%s: dark, lit by shadowcast fires and Lio's lantern (%d cells)" % [a["name"], l.lightmap.lantern.size()])
		if d.has("flock") and d["flock"]["kind"] == "fish":
			var school: Scenery.Flock = l.get_children().filter(func(n): return n is Scenery.Flock)[0]
			await frames(60)
			check(school.agents.all(func(f): return school._wet(f[0])), "%s: a school of %d fish keeps to the pond" % [a["name"], school.agents.size()])
		if d.has("spiders"):
			var spd: Scenery.Spider = l.world.get_children().filter(func(n): return n is Scenery.Spider)[0]
			var both := 0
			var stepped := 0
			for i in 120:
				await frames(1)
				var up: Array = spd.legs.filter(func(x): return x[5] >= 0.0)
				stepped += up.size()
				if up.any(func(x): return x[6] == 0) and up.any(func(x): return x[6] == 1):
					both += 1
			# (a leg stretched too far may step out of turn, 12 ticks: once in a hundred of these)
			check(stepped > 0 and both <= 12, "%s: cave spiders walk on IK legs, the groups taking turns (both up %d of 120 ticks)" % [a["name"], both])
		if d.has("rune"):
			check(l.get_children().any(func(n): return n is Sprite2D and n.texture == Game.tex("extras/rune-index.png") and n.material is ShaderMaterial), "%s: the rune circle cycles" % a["name"])
		if d.has("dark") and not d.get("lights", []).is_empty():
			var lp: Array = d["lights"][0]
			hero = get_tree().get_first_node_in_group("hero")
			hero.position = Vector2(lp[0] + 20, lp[1] + 30)
			await frames(3)
			check(l.light_shadow != null and l.light_shadow.visible and not hero.shadow.visible and l.light_shadow.transform.y != Vector2(0, 1),
				"%s: near a light his shadow is a sheared silhouette %s" % [a["name"], l.light_shadow.transform.y if l.light_shadow else Vector2.ZERO])
		if a["id"] == "concord":
			var fence: int = d["props"].filter(func(p): return p["rect"][2] == 8 and p["rect"][3] == 16).size()
			check(fence >= 20, "%s: WFC fenced the ruins' yards (%d pieces)" % [a["name"], fence])
		if d.has("props_normal"):
			var lit: Array = l.lit_props
			check(lit.size() > 30 and lit.all(func(x): return x[0].shader.resource_path.ends_with("prop.gdshader") and int(x[0].get_shader_parameter("light_n")) > 1),
				"%s: %d props lit through their normal maps by the nearest lights" % [a["name"], lit.size()])
		for ff in get_tree().get_nodes_in_group("foe"):
			if ff is Foe and ff.rest_anim == "fly" and not ff.dead:
				check(ff.sprite.position.y < -5 and ff.shadow.texture.get_width() < 17, "%s: a %s hovers over a smaller shadow" % [a["name"], ff.kind])
				break
		if d.has("fog"):
			var seen0: int = l.lightmap.explored.count(1)
			hero = get_tree().get_first_node_in_group("hero")
			hero.touch_move = Vector2.UP
			await frames(60)
			hero.touch_move = Vector2.ZERO
			check(l.lightmap.explored.count(1) > seen0 and l.lightmap.explored.count(0) > l.lightmap.explored.size() / 2,
				"%s: the fog of war lifts as he explores (%d -> %d cells)" % [a["name"], seen0, l.lightmap.explored.count(1)])
		if d.has("water") and d["water"]["kind"] == "pond":
			var wimg: Image = Game.tex(d["water"]["map"]).get_image()
			var refl := 0
			for y in range(0, wimg.get_height(), 2):
				for x in range(0, wimg.get_width(), 2):
					if wimg.get_pixel(x, y).g > 0.0:
						refl += 1
			var rp: Array = l.get_children().filter(func(n): return n is Scenery.Ripples)
			check(refl > 50 and rp.size() == 1 and rp[0].events.size() == 22, "%s: the pond reflects the bank (%d px) and ripples and glints" % [a["name"], refl * 4])
		var trees: Array = l.world.get_children().filter(func(n): return n is Scenery.WindTree)
		if d.has("tufts") or a["id"] == "concord":
			var moved := 0
			var biggest := 0.0
			for t in range(0, 200):
				for tr2 in trees.slice(0, 6):
					for c in tr2.clumps:
						var pz := Scenery.Wind.pose(c[3], c[2], t * 0.1)
						biggest = maxf(biggest, pz.length())
						if pz != Vector2.ZERO:
							moved += 1
			check(trees.size() > 5 and moved > 0 and biggest <= 3.0, "%s: %d trees sway in the wind, clumps up to %.1f px" % [a["name"], trees.size(), biggest])
		var bushes: Array = l.world.get_children().filter(func(n): return n is Scenery.Bush)
		if bushes.size() > 0:
			var bsh: Scenery.Bush = bushes[0]
			hero = get_tree().get_first_node_in_group("hero")
			hero.position = Vector2(bsh.box.get_center().x, bsh.box.end.y + 3)
			await frames(3)
			check(bsh.inside and bsh.seq == [0, 1, 2] and bsh.region_rect != bsh.rest, "%s: a bush squashes as he walks in" % a["name"])
		if d.has("snow_stages"):
			var st0: int = l._snow_stage()
			await frames(170)
			var st1: int = l._snow_stage()
			l.snow_from = Game.now() - 20000                # skip ahead: all the snow has settled
			await frames(2)
			hero = get_tree().get_first_node_in_group("hero")
			hero.position = Vector2(70, 380)
			hero.touch_move = Vector2.UP
			await frames(70)
			hero.touch_move = Vector2.ZERO
			var fp: Array = l.get_children().filter(func(n): return n is Scenery.Footprints)
			check(st0 == 0 and st1 >= 1 and l._snow_stage() == 4 and fp.size() == 1 and fp[0].prints.size() >= 2,
				"%s: snow settles in stages (%d -> %d -> 4) and his boots leave %d prints" % [a["name"], st0, st1, fp[0].prints.size() if fp.size() else 0])
		if d.has("fixed_time"):
			var lio: Hero = get_tree().get_first_node_in_group("hero")
			check(Game.tod == 3 and lio.sprite.material.get_shader_parameter("tod") == 3, "%s: night, on the ground and on Lio" % a["name"])
		if d.has("times"):
			check(d["times"]["rows"].size() == 5 and l.ground.texture == Game.tex(d["times"]["ground"][Game.tod]), "%s: the ground shows the time of day's row" % a["name"])
		if roaming.size() > 0:
			var rf: Foe = roaming[0]
			var want: String = "death" if rf is Folk else "knockdown" if rf.info["anims"].has("knockdown") else "dissolve"
			rf.take_hit(999, rf.position + Vector2(0, 10), {"hitstop_ms": 0}, 0)
			await frames(12)
			check(rf.anim == want, "%s: a %s dies by %s" % [a["name"], rf.kind, want])


func town_life(g: Region) -> void:
	## Those who live there: they walk their rounds and through nothing, stop and speak when Lio comes, and nobody is there or gone all at once in his sight.
	var life: Life = g.life
	check(life.people.size() == g.d["people"].size() and life.beasts.size() >= 60 and life.moving.size() >= 60, "%d people, %d animals and %d things that move" % [life.people.size(), life.beasts.size(), life.moving.size()])
	var about: Array = life.people.filter(func(p): return p.there)
	var walkers: Array = about.filter(func(p): return p.way.size() > 1)
	var from: Array = walkers.map(func(p): return p.place)
	var through := {}
	for i in 12:
		await frames(30)
		for p in walkers:
			if g.shut(p.place):
				through["%s %s" % [p.entry["name"], p.place.round()]] = true
	var went_ := range(walkers.size()).filter(func(i): return walkers[i].place.distance_to(from[i]) > 20.0).size()
	check(about.size() >= 20 and went_ >= 8, "%d of them are about by day, and %d of the %d who walk have gone somewhere in six seconds" % [about.size(), went_, walkers.size()])
	check(through.is_empty(), "nobody walks through anything %s" % [through.keys()])
	var one: Life.Neighbour = about.filter(func(p): return p.way.is_empty() and p.lines.size() > 1)[0]
	hero.position = one.position + Vector2(-20, 4)
	await frames(90)
	check(life.speaker == one and life.says.visible and one.visible and one.looks != "" and life.says.rows.size() > 0, "%s speaks to him: %s" % [one.entry["name"], " / ".join(life.says.rows)])
	check(life.says.rows.all(func(r): return FX.text_width(r) <= Life.Says.WIDE), "in rows that fit")
	var over: Array = get_tree().root.find_children("*", "CanvasLayer", true, false).filter(func(n): return n.visible and n.layer >= life.says.get_parent().layer and n != life.says.get_parent())
	check(over.all(func(n): return n.layer >= 50), "what somebody says lies over the lamps, the windows, the snow and the HUD (layer %d; over it %s)" % [life.says.get_parent().layer, over.map(func(n): return n.layer)])
	# the guards: one knows them by their hats, and they stand at every way into the town
	var watch: Array = life.people.filter(func(p): return p.entry["name"] in ["Rusk", "Ansel", "Britt", "Garrick", "Hild", "Edda", "Bram", "Sunna", "Wystan"])
	check(watch.filter(func(p): return "day" in p.when).size() >= 9 and watch.filter(func(p): return "night" in p.when).size() >= 9, "nine guards by day, and nine by night")
	# no two animals keep time
	var hens: Array = life.beasts.filter(func(b): return b.name_ == "hen")
	var steps := {}
	for i in 24:
		await frames(8)
		for h in hens:
			h.show_at(Game.now())
			steps[h] = steps.get(h, []) + [int(h.region_rect.position.x)]
	var pairs: Array = []                                # (now and then one stands still for a while; and whoever lives a screen apart is never seen together)
	for a in hens:
		for b in hens:
			if a.get_instance_id() < b.get_instance_id() and a.home.distance_to(b.home) < 640.0 and steps[a] == steps[b] and steps[a].any(func(x): return x != steps[a][0]):
				pairs.append([a.home, b.home])
	check(hens.size() > 3 and pairs.is_empty(), "%d hens, and no two of them keep time %s" % [hens.size(), pairs])
	var first_: int = one.line
	await frames(330)
	check(one.line != first_, "and has more to say")
	hero.position = one.position + Vector2(-90, 20)
	await frames(4)
	check(not life.says.visible or life.speaker != one, "and is quiet when he goes on")
	# hours: whoever has to go home does it out of his sight
	var day_only: Life.Neighbour = about.filter(func(p): return not "night" in p.when)[0]
	hero.position = day_only.position + Vector2(-60, 24)
	await frames(60)
	Region.went = 421.0
	await frames(90)
	check(g.time == "night" and day_only.there and day_only.visible, "at nightfall nobody vanishes before his eyes")
	hero.position = Vector2(300, 300)
	await frames(60)
	check(not day_only.there and life.people.any(func(p): return p.there), "but when he looks away they have gone home, and others are out")
	Region.went = 0.0
	await frames(60)
	var ducks: Array = life.beasts.filter(func(b): return b.name_ == "duck")
	check(ducks.size() >= 3 and ducks.all(func(b): return range(24).all(func(i): return g.shut(b._spot(i)))), "%d ducks, and none of them ever swims ashore" % ducks.size())
	var dove: Life.Beast = life.beasts.filter(func(b): return b.name_ == "dove" and b.there)[0]
	hero.position = dove.position + Vector2(-70, 6)
	await frames(80)
	hero.position = dove.position + Vector2(-20, 6)
	await frames(70)
	check(dove.up > 12.0 and dove.kind == "dove-fly", "a dove flies up when he comes near (%d px)" % dove.up)


func border() -> void:
	## From Wickhaven into Mossback Hills and back, down to the sea and from there up into the hills, on foot and on the road: there he comes in where he went out, and in between one sees him walk on (ui/road.gd).
	Game.purse = Purse.new()
	Game.hero_hp = 100
	Game.go("region", "start", "wickhaven")
	check(await wait_for("region.gd", 900), "Wickhaven opens")
	await until(func(): return not Game._busy)
	var ways := [["wickhaven", "mossback", "left"], ["mossback", "wickhaven", "right"], ["wickhaven", "saltmere", "down"], ["saltmere", "mossback", "up"]]
	for w in ways:
		var g: Region = level()
		hero = get_tree().get_first_node_in_group("hero")
		var e: Dictionary = (g.d["exits"] as Array).filter(func(x): return x["to"] == w[1])[0]
		var there: Dictionary = Game.data("overworld/%s.json" % w[1])
		var b: Dictionary = (there["exits"] as Array).filter(func(x): return x["to"] == w[0])[0]
		check(e["there"] == b["at"] and b["there"] == e["at"] and e["wide"] == b["wide"], "the road leaves %s where it comes into %s (%d, %d wide)" % [w[0], w[1], e["at"], e["wide"]])
		var across := int(w[2] in ["up", "down"])          # (0: the road runs from east to west, 1: from north to south)
		check(across == 1 or float(g.d["size"][1]) == float(there["size"][1]), "both are as high as each other")
		# a dozen px beside the middle of the road, so that one sees that he keeps his line
		var into := -1.0 if w[2] in ["left", "up"] else 1.0
		var start := Vector2.ZERO
		start[across] = float(g.d["size"][across]) / 2.0 * (1.0 + into) - into * 150.0
		start[1 - across] = float(e["at"]) + 22.0
		hero.position = start
		await frames(50)
		var line := hero.position[1 - across]
		Input.action_press(w[2])
		var gone := await until(func(): return Game._busy, 400)
		check(gone, "he walks out of %s on the road" % w[0])
		line = (hero.position[1 - across] if is_instance_valid(hero) else line) + float(e["there"]) - float(e["at"])
		var seen := [0, 0.0, 0, true]                     # [pictures of the road, how far he walked there, lanterns, does he stand still on the glass]
		var at := [null]
		var left := 1500
		while Game._busy and left > 0:
			left -= 1
			for c in Game.get_children():
				if c is RoadBetween and is_instance_valid(c) and not c.is_queued_for_deletion():
					seen[0] += 1
					seen[1] = absf(c.ground.position[across] - at[0][across]) if at[0] != null else 0.0
					if at[0] == null:
						at[0] = c.ground.position
					seen[2] = maxi(seen[2], int(c.part() * RoadBetween.LIGHTS + 0.001))
					seen[3] = seen[3] and c.lio.position == (Game.view() / 2.0).round() + Vector2(0, 6)
			await get_tree().process_frame
		Input.action_release(w[2])
		check(seen[0] > 60 and seen[1] > 90.0 and seen[3], "on the way one sees him walk on along the road (%d pictures, %d px)" % [seen[0], seen[1]])
		check(seen[2] == RoadBetween.LIGHTS, "and one lantern after the other burns (%d)" % seen[2])
		check(await wait_for("region.gd", 300) and level().area_id == w[1], "then he is in %s" % w[1])
		await frames(4)
		hero = get_tree().get_first_node_in_group("hero")
		var edge := absf(hero.position[across] - float(there["size"][across]) / 2.0 * (1.0 - into))
		check(absf(hero.position[1 - across] - line) < 4.0 and edge < 90.0, "on the same line on the other side (%d and %d, %d px from the edge)" % [line, hero.position[1 - across], edge])
		check(not hero.dead and not Game._busy, "and can go on")
		await frames(30)
		check(level().area_id == w[1] and not Game._busy, "nothing throws him back")
	# and there is road, or paving, or a stair, all the way from the one village into the other
	for id in ["wickhaven", "mossback", "saltmere"]:
		var s: Dictionary = Game.data("overworld/%s.json" % id)["spawns"]
		check(s.has("village"), "%s has its village" % id)


func mossback() -> void:
	## The second huge region: its village, its camps, its bosses' lairs.
	Region.went = 0.0
	Game.purse = Purse.new()
	Game.hero_hp = 100
	Game.go("region", "village", "mossback")
	check(await wait_for("region.gd", 900), "Mossback Hills open as a huge map")
	await until(func(): return not Game._busy)
	var g: Region = level()
	hero = get_tree().get_first_node_in_group("hero")
	var d: Dictionary = g.d
	check(d["size"][0] >= 6144 and d["size"][1] >= 2880 and g.grounds.size() == 21, "6144 x 2880 px, with %d hunting grounds" % g.grounds.size())
	check(g.grounds.filter(func(c): return c["tame"]).size() == 6, "six of them of harmless creatures")
	check((d["lairs"] as Array).map(func(q): return q["boss"]) == ["bramblebeast", "mirror-knight", "pip"], "and the lairs of its three bosses")
	check(g.grounds.all(func(c): return c["doing"].size() == c["foes"].size()), "every creature of every camp has something to do")
	# one can stand wherever one comes in, and get out from there
	for name_ in d["spawns"]:
		hero.position = Vector2(d["spawns"][name_][0], d["spawns"][name_][1])
		await frames(40)
		var from: Vector2 = hero.position
		var most := 0.0
		for a in ["left", "right", "up", "down"]:
			hero.position = from
			Input.action_press(a)
			await frames(20)
			Input.action_release(a)
			most = maxf(most, hero.position.distance_to(from))
			if Game._busy:
				break
		check(most > 15.0, "one comes in at '%s' and can go on (%d px)" % [name_, most])
	# a camp fills, and its shadows come
	var camp: Dictionary = g.grounds.filter(func(c): return c["name"] == "The Felt Yard")[0]
	hero.position = camp["at"] + Vector2(0, 30)
	hero.max_hp = 100000
	hero.hp = 100000
	await frames(240)
	var live: int = (camp["foes"] as Array).filter(func(f): return f != null and is_instance_valid(f)).size()
	check(live >= 12, "the Felt Yard is full (%d)" % live)
	check(g.hunters > 0, "and they come to him (%d)" % g.hunters)
	# by night and in the snow, all its pictures are there
	for sky in [["night", "snow"], ["afternoon", "rain"], ["day", "clear"]]:
		Region.asked = sky[1]
		Region.went = {"day": 10.0, "afternoon": 250.0, "night": 430.0}[sky[0]]
		await frames(420)
		check(g.time == sky[0], "it is %s" % sky[0])
	Region.asked = ""


func saltmere() -> void:
	## The third huge region: two towns, the sea between them and the fog; its camps, its bosses' lairs.
	Region.went = 0.0
	Game.purse = Purse.new()
	Game.hero_hp = 100
	Game.go("region", "harbour", "saltmere")
	check(await wait_for("region.gd", 900), "the Saltmere Coast opens as a huge map")
	await until(func(): return not Game._busy)
	var g: Region = level()
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 100000
	hero.hp = 100000
	var d: Dictionary = g.d
	check(d["size"][0] >= 6144 and d["size"][1] >= 2880 and g.grounds.size() == 19, "6144 x 2880 px, with %d hunting grounds" % g.grounds.size())
	check(g.grounds.filter(func(c): return c["tame"]).size() == 7, "seven of them of harmless creatures")
	check((d["lairs"] as Array).map(func(q): return q["boss"]) == ["caravan", "siren", "bog-wyrm"], "and the lairs of its three bosses")
	check(g.grounds.all(func(c): return c["doing"].size() == c["foes"].size()), "every creature of every camp has something to do")
	for name_ in d["spawns"]:
		if name_ in ["north", "mossback", "start"]:       # (on the border: `border` walks over those)
			continue
		hero.position = Vector2(d["spawns"][name_][0], d["spawns"][name_][1])
		await frames(40)
		var from: Vector2 = hero.position
		var most := 0.0
		for a in ["left", "right", "up", "down"]:
			hero.position = from
			Input.action_press(a)
			await frames(20)
			Input.action_release(a)
			most = maxf(most, hero.position.distance_to(from))
		check(most > 15.0, "one comes in at '%s' and can go on (%d px)" % [name_, most])
	# what ends at the water: [where he sets out, which way, how far he may get at the least and at the most, what of]
	for q in [[Vector2(4960, 1740), Vector2.DOWN, 20.0, 90.0, "the quay ends at its wall, and he with it"], [Vector2(4250, 2010), Vector2.DOWN, 0.0, 70.0, "the sea stops him at the beach"],
			[Vector2(4788, 1780), Vector2.DOWN, 190.0, 290.0, "he walks out on the pier, to its end"], [Vector2(5060, 1780), Vector2.DOWN, 250.0, 420.0, "and on the long one"], [Vector2(560, 2370), Vector2.RIGHT, 60.0, 400.0, "and through the lagoon, which is no deeper than an ankle"]]:
		hero.position = q[0]
		await frames(60)
		hero.touch_move = q[1]
		await frames(260)
		hero.touch_move = Vector2.ZERO
		var far: float = (hero.position - q[0]).dot(q[1])
		check(far >= q[2] and far <= q[3], "%s (%d px)" % [q[4], far])
	# a pier begins far above the picture, and is there all the same
	hero.position = Vector2(5060, 2050)
	await frames(90)
	check(g.world.get_children().any(func(n): return n is Sprite2D and n.region_enabled and n.region_rect.size.y > 300.0), "at the end of the long pier its planks are still there")
	# a camp fills, and its shadows come
	var camp: Dictionary = g.grounds.filter(func(c): return c["name"] == "The Wreck of the Patience")[0]
	hero.position = camp["at"] + Vector2(0, 30)
	await frames(240)
	var live: int = (camp["foes"] as Array).filter(func(f): return f != null and is_instance_valid(f)).size()
	check(live >= 14, "the Wreck of the Patience is full (%d)" % live)
	check(g.hunters > 0, "and they come to him (%d)" % g.hunters)
	for sky in [["night", "fog"], ["night", "snow"], ["afternoon", "rain"], ["day", "clear"]]:
		Region.asked = sky[1]
		Region.went = {"day": 10.0, "afternoon": 250.0, "night": 430.0}[sky[0]]
		await frames(420)
		check(g.time == sky[0], "it is %s" % sky[0])
	Region.asked = ""


func region() -> void:
	## The huge map: only what is near is there, the days and the weather go by, and its shadows leave something behind.
	Region.went = 0.0
	Game.purse = Purse.new()
	Game.hero_hp = 100
	Game.go("region", "start", "wickhaven")
	check(await wait_for("region.gd", 900), "Wickhaven opens as a huge map")
	await until(func(): return not Game._busy)
	var g: Region = level()
	hero = get_tree().get_first_node_in_group("hero")
	var d: Dictionary = g.d
	check(d["size"][0] >= 6144 and d["size"][1] >= 2880 and g.grounds.size() == 22, "6144 x 2880 px, with %d hunting grounds" % g.grounds.size())
	var covered := func() -> bool:
		var v := g.sees()
		return [v.position, v.end - Vector2.ONE, Vector2(v.position.x, v.end.y - 1), Vector2(v.end.x - 1, v.position.y)].all(func(p):
			var under: Vector2i = Vector2i(int(p.x) / 1024, int(p.y) / 960)
			return g.pieces.has(under) and g.pieces[under].layers.get("ground") != null)
	check(covered.call() and g.pieces.size() <= 9, "only the ground near the view is there (%d of 18 pieces)" % g.pieces.size())
	var most := 0
	for at in [Vector2(330, 330), Vector2(6030, 240), Vector2(5240, 2680), Vector2(330, 2660), Vector2(4960, 1140)]:
		hero.position = at
		await frames(90)
		most = maxi(most, g.world.get_child_count())
		check(covered.call() and g.pieces.size() <= 9 and hero.global_position.distance_to(at) < 40.0, "at %s the view is full (%d pieces, %d things)" % [at, g.pieces.size(), g.world.get_child_count()])
	check(most < 2500, "and never more than 2500 things at once (%d of %d)" % [most, d["things"].size()])
	# the camera goes with him and does nothing else ("After moving the character in game, the scene got pulled back which causing the player nausia", the user)
	var back := []
	var rests := 0
	var trembles := 0.0
	hero.safe_until = Game.now() + 1000000
	for i in 8:
		var way := Vector2.from_angle(i * PI / 4.0)
		hero.position = Vector2(4850, 1098)                       # the square before the town hall: nothing in the way for a second's walk
		g.camera.jump(hero.position)
		await frames(3)
		var was: Vector2 = g.camera.global_position
		var at_ := []
		hero.touch_move = way
		for n in 150:
			if n == 60:
				hero.touch_move = Vector2.ZERO
			await frames(1)
			var step: Vector2 = g.camera.global_position - was
			was = g.camera.global_position
			if step.x * way.x < -0.01 or step.y * way.y < -0.01:
				back.append([i, n, step])
			if step != Vector2.ZERO and n > 60:
				rests = maxi(rests, n - 60)
			if n > 35 and n < 60:
				at_.append((hero.global_position.round() - was).dot(way))
		if hero.position.distance_to(Vector2(4850, 1098)) > 70.0:  # (whom something stops, the camera catches up with)
			trembles = maxf(trembles, at_.max() - at_.min())
	check(back.is_empty(), "the camera never goes back, whichever way he walked and stopped %s" % [back.slice(0, 4)])
	check(rests <= 20, "a third of a second after him it stands, too (%d frames)" % rests)
	check(trembles <= 1.5, "and as he walks he stands still in the picture (%.1f px)" % trembles)
	# beside the statue's steps he is beside them, on either side, and they cut nothing off him ("bug, player got clipped here", the user)
	var steps: Array = d["things"].filter(func(q): return q.size() > 5 and q[5] > 100 and absf(q[4] + q[5] / 2.0 - 4974.0) < 8.0 and q[3] > 1040 and q[3] < 1130)
	check(steps.size() > 6, "the statue on its round steps stands on %d lines, each where it meets the ground" % steps.size())
	for side in [-1.0, 1.0]:
		var outer: Array = steps.reduce(func(a, b): return b if (b[1] - a[1]) * side > 0.0 else a)
		hero.position = Vector2((outer[1] + d["kinds"][outer[0]][2] + 7.0) if side > 0 else outer[1] - 7.0, outer[3] + 5.0)
		await frames(3)
		var me := Rect2(hero.global_position + Vector2(-9, -30), Vector2(18, 28))
		var lost := 0.0
		for q in steps:
			if q[3] > hero.position.y:
				var r: Array = d["kinds"][q[0]]
				lost += me.intersection(Rect2(q[1], q[2], r[2], r[3])).size.x
		check(not g.shut(hero.global_position) and lost <= 1.0, "%s of it he stands beside the steps, and they cut nothing off him (%.0f px)" % ["right" if side > 0 else "left", lost])
	# a walk of six seconds along the road: no hole in the ground on the way
	var road := [Vector2(1930, 2104), Vector2(1780, 1990), Vector2(1600, 1920), Vector2(1430, 1960), Vector2(1290, 2060)]           # (the western road winds)
	hero.position = road[0]                                   # (and somewhere on it the next piece has to come in time)
	await until(func(): return g.camera.global_position.distance_to(hero.position) < 50.0 and covered.call(), 240)                                # (nobody jumps like that but behind a closed screen: there all of it is loaded before it opens)
	var whole_ := true
	var gap := []
	for i in 480:
		if road.size() > 1 and hero.position.distance_to(road[0]) < 24.0:
			road.pop_front()
		hero.touch_move = hero.position.direction_to(road[0])
		await frames(1)
		if whole_ and not covered.call():
			gap = [i, hero.position.round(), g.pieces.keys()]
		whole_ = whole_ and covered.call()
	hero.touch_move = Vector2.ZERO
	check(whole_ and hero.position.x < 1500.0, "he walks west along the road, and the ground is always there (%d px) %s" % [1930 - hero.position.x, gap])
	# the houses, the water and the rocks stop him
	check(not g.shut(Vector2(4960, 1140)) and g.shut(Vector2(4960, 880)) and d["walls"].size() > 200 and d["walls"].size() < 700, "the way is free, and %d outlines stop him elsewhere" % d["walls"].size())
	await edges(g)
	await room_to_run(g)
	await posts(g)
	await town_life(g)
	# by day the gate is open, at night it is shut
	check(not g.gates[0][0].visible and g.gates[0][1].disabled, "by day the gate stands open")
	var shows := func(layer: String) -> int: return g.pieces.values().filter(func(p): return p.layers.get(layer) != null).size()
	for q in [["afternoon", 241.0], ["night", 421.0]]:
		Region.went = q[1]
		await frames(1)
		check(g.time == q[0], "then it is %s" % q[0])
		await frames(320)
		check(g.was["mul"].distance_to(g._light()["mul"]) < 0.01, "and the light has come round to it")
	check(g.gates[0][0].visible and not g.gates[0][1].disabled, "at night the gate is shut")
	check(g.weather == "snow" and g.snowed and shows.call("snow") > 0, "and it has snowed, on the ground and on the trees")
	hero.position = Vector2(4960, 920)
	await frames(60)
	check(shows.call("lit") > 0, "the windows of the village are lit")
	# every street lamp burns, and every pool of light that can be seen is there, even where most of them are
	var glass := 0
	var dark_ := []
	for l in g.lamps.filter(func(x): return x[0].w == 51.0):
		var p := Vector2i(int(l[0].x), int(l[0].y - l[0].w))
		var lit_: Image = Game.tex("overworld/wickhaven/lit-%d-%d.png" % [p.x / 1024, p.y / 960]).get_image()
		if lit_.get_pixel(p.x % 1024, p.y % 960).a > 0.5:
			glass += 1
		else:
			dark_.append(p)
	check(glass >= 25 and dark_.is_empty(), "the glass of all %d street lamps is alight %s" % [glass, dark_])
	var near_ := func(at: Vector2) -> int: return g.lamps.filter(func(x): return Rect2(at - Game.view() / 2.0, Game.view()).grow_individual(x[0].z, x[0].z, x[0].z, x[0].z + x[0].w).has_point(Vector2(x[0].x, x[0].y))).size()
	var busy: Vector2 = g.lamps.map(func(x): return Vector2(x[0].x, x[0].y)).reduce(func(a, b): return a if near_.call(a) >= near_.call(b) else b)
	check(near_.call(busy) < Region.LAMPS, "the busiest view has %d of them, and there is room for %d" % [near_.call(busy), Region.LAMPS])
	var river: Region.Fall = g.world.get_children().filter(func(n): return n is Region.Fall)[0]
	var pic := river.region_rect
	await frames(8)
	check(river.region_rect != pic and river.region_rect.end.x <= river.texture.get_width() and river.region_rect.end.y <= river.texture.get_height(), "the river comes down into the town, picture by picture")
	for w in ["rain", "fog", "storm", "clear"]:
		Region.asked = w
		await frames(420)
		check(g.weather == w and g.falls.shown == w and (g.was["wet"] == 1.0) == (w in ["rain", "storm"]) and (g.was["fog"] == 1.0) == (w == "fog"), "the weather turns to %s" % w)
	check(not g.snowed and shows.call("snow") == 0 and shows.call("wet") == 0, "and the snow and the puddles are gone again")
	Region.asked = ""
	Region.went = 0.0
	# the hunting ground at the gate: they are there, they fall, they leave something, and they come back
	var meadow: Dictionary = g.grounds.filter(func(x): return x["level"] == 1)[0]
	hero.position = meadow["at"]
	hero.safe_until = never
	check(await until(func(): return meadow["foes"].all(func(f): return f != null)), "the Goose Meadow has its %d geese and slimes" % meadow["foes"].size())
	check(g.grounds.filter(func(x): return x["at"].distance_to(hero.position) > 2000.0).all(func(x): return x["foes"].all(func(f): return f == null)), "and the far ones sleep")
	var f0: Foe = meadow["foes"][0]
	# a name and a level over every head, and a bar of health once it has been hit
	await frames(3)
	var over: Array = g.tags.shown.filter(func(s): return s[0] is Foe)
	check(over.size() > 3 and over.all(func(s): return not s[2] and s[1].size.y == 10.0), "%d of them have their names over them, and none a bar: nobody has been hit" % over.size())
	check(over.all(func(s): return absf(s[1].get_center().x - s[0].position.x) <= 1.0 and s[1].end.y <= s[0].position.y - s[0].info["tall"] + 1.0), "each name right over its head")
	check(range(over.size()).all(func(i): return range(i).all(func(k): return not over[i][1].intersects(over[k][1]))), "and no two of them over each other")
	var tough: Foe = meadow["foes"].filter(func(f): return f.max_hp > 3)[0]
	hero.position = tough.position + Vector2(40, 10)
	tough.hp -= 2
	await frames(3)
	var his: Array = g.tags.shown.filter(func(s): return s[0] == tough)
	check(his.size() == 1 and his[0][2] and g.tags.shown.filter(func(s): return s[2]).size() == 1, "who has been hit has a bar, he alone")
	tough.hp = tough.max_hp
	hero.position = meadow["at"]
	var all_kinds: Array = Game.data("enemies/shadows.json").values()
	check(all_kinds.all(func(e): return e["name"].length() <= 10 and e["level"] >= 1 and e["tall"] > 5), "no name is longer than ten letters: the longest is %s" % all_kinds.map(func(e): return e["name"]).reduce(func(a, b): return a if a.length() >= b.length() else b))
	f0.take_hit(9999, hero.position, blow)
	await frames(2)
	var fell := get_tree().get_nodes_in_group("drop")
	check(fell.any(func(o): return o.kind == Region.Drop.COIN) and fell.any(func(o): return o.kind == Region.Drop.MOTE), "one falls, and gold and light leap out of it (%d)" % fell.size())
	hero.position = f0.position
	check(await until(func(): return Game.purse.gold > 0 and Game.purse.xp > 0, 400), "he has them: %d gold, %d XP" % [Game.purse.gold, Game.purse.xp])
	hero.position = meadow["at"] + Vector2(meadow["r"] + 90.0, 0)
	check(meadow["back"][0] > Game.now() and meadow["back"][0] <= Game.now() + 8500 and meadow["fell"] == 1, "its place will be taken in %.1f s" % ((meadow["back"][0] - Game.now()) / 1000.0))
	Region.asked = "clear"                              # (in the fog nobody sees far)
	await friends(g, meadow)
	await camp_life(g, g.grounds.filter(func(x): return x["name"] == "The Old Sawmill")[0])
	Region.asked = ""
	await round_a_house(g)
	await perches(g)
	# a level: stronger, and well again
	Game.purse.level = 1
	Game.purse.xp = 0
	hero.strengthen()
	var before := hero.max_hp
	hero.hp = 10
	Game.purse.learn(Purse.need(1))
	check(Game.purse.level == 2 and hero.max_hp > before and hero.hp == hero.max_hp and hero.mighty > 1.1, "level 2 makes him stronger and well again (%d HP)" % hero.max_hp)
	check(Purse.need(5) == 1390 and Purse.need(10) == 4910, "XP to the next level as in docs/systems/progression.md")
	check(Purse.xp_of(1, 1) > Purse.xp_of(1, 9) and Purse.xp_of(14, 9) > Purse.xp_of(9, 9), "a shadow far below him teaches him less")
	# the far ones are stronger
	var last: Dictionary = g.grounds.filter(func(x): return x["level"] == 14)[0]
	hero.position = last["at"]
	await until(func(): return last["foes"][0] != null)
	await frames(2)
	check(last["foes"][0].max_hp > 200 and hero.harder / Region.HURTS > 2.5, "at level 14 they have %d HP and strike %.1f times as hard" % [last["foes"][0].max_hp, hero.harder / Region.HURTS])
	# a chest, once a day
	var ch: Scenery.Chest = get_tree().get_nodes_in_group("chest")[0]
	var closed: Rect2i = ch.texture.get_image().get_region(Rect2i(0, 0, 32, 32)).get_used_rect()
	check(ch.offset.y - 16 + closed.end.y == 0.0 and absf(ch.position.y + ch.shade.position.y - ch.rest.y) <= 3.0, "a chest stands on the ground, and its shadow lies under it")
	var gold: int = Game.purse.gold
	Game.opened.clear()                                  # (on his way round the houses he may have come by another one)
	hero.position = ch.rest + Vector2(0, 14)
	check(await until(func(): return Game.purse.gold > gold + 30 and not Game.purse.things.is_empty(), 500), "a chest holds gold and a thing (%d)" % (Game.purse.gold - gold))
	check(Game.opened.size() == 1, "and it is empty until tomorrow")
	hero.position = ch.rest + Vector2(-90, 30)
	await frames(80)
	check(ch.frame == Scenery.Chest.EMPTY and ch.position == ch.rest, "its lid stays open when he goes (drawing %d)" % ch.frame)
	ch.fill()
	await frames(4)
	var still: bool = ch.emptied
	hero.position = [Vector2(4400, 2316), Vector2(5240, 1180)].reduce(func(a, b): return a if a.distance_to(ch.rest) > b.distance_to(ch.rest) else b)          # (where one can stand: out of a wall he is put back)
	await frames(4)
	check(still and not ch.emptied and ch.frame == 0 and ch.loot, "and it is filled again only when he is far away %s" % [[still, ch.emptied, ch.frame, ch.loot, ch.refills, roundi(hero.position.distance_to(ch.rest))]])
	# flowers give way to him, and stand up again behind him
	var bed := Vector2(4524, 1258)
	hero.position = bed + Vector2(-120, 0)
	await frames(60)
	var blooms: Array = g.meadow.plants.values().reduce(func(a, b): return a + b, []).filter(func(p): return p.position.distance_to(bed) < 40.0)
	var at_rest: bool = blooms.all(func(p): return p.lean == 0 and p.low == 0)
	hero.position = bed
	await frames(20)
	var leant: Array = blooms.filter(func(p): return p.lean != 0)
	var away: bool = leant.all(func(p): return signi(p.lean) == signi(roundi(p.position.x + p.src.size.x / 2.0 - hero.position.x)) or p.position.x + p.src.size.x / 2.0 == hero.position.x)
	check(blooms.size() > 8 and at_rest and leant.size() > 5 and away, "%d of the %d flowers round him bend away from him" % [leant.size(), blooms.size()])
	hero.position = bed + Vector2(-160, 60)
	await frames(110)
	check(blooms.all(func(p): return p.lean == 0 and p.low == 0) and g.meadow.bent.is_empty(), "and stand up again when he has gone")
	# the map
	g.hud.open_map(true)
	await frames(3)
	var m: RegionMap = get_tree().root.get_children().filter(func(n): return n is RegionMap)[0]
	check(get_tree().paused and m.buttons.size() == d["posts"].size() + 3 and m.picture.get_size() <= Vector2(Game.LEAST), "the map shows %d lantern posts, and fits the smallest screen" % d["posts"].size())
	var post := Vector2(d["posts"][0][0], d["posts"][0][1])
	m.do(post)
	await frames(2)
	check(not get_tree().paused and hero.position.distance_to(post) < 40.0 and covered.call(), "and takes him to one of them")
	g.hud.open_map(true)
	await frames(2)
	get_tree().root.get_children().filter(func(n): return n is RegionMap)[0].do("rest")
	await frames(2)
	check(g.time == "afternoon", "there he rests until the afternoon")
	# down into a lair, and back up beside it
	var lair := Vector2(d["lairs"][0]["at"][0], d["lairs"][0]["at"][1])
	hero.position = lair + Vector2(0, 30)
	await frames(20)
	hero.position = lair
	check(await wait_for("arena.gd", 900) and get_tree().get_first_node_in_group("boss").id == "gloomhound", "a lair leads down to its boss")
	hero = get_tree().get_first_node_in_group("hero")
	check(hero.max_hp == 100 and hero.mighty == 1.0, "whom he fights as he always has")
	await until(func(): return not Game._busy)
	get_tree().get_first_node_in_group("boss").take_hit(99999, hero.position, blow)
	check(await wait_for("region.gd", 1800) and get_tree().get_first_node_in_group("hero").position.distance_to(lair) < 60.0, "and back beside it")
	await until(func(): return not Game._busy)
	Game.return_at = Vector2.ZERO


func edges(g: Region) -> void:
	## What stops him is big, and he never gets into it, wherever he runs; along a slanted edge he slides.
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var posts: Array = g.get_children().filter(func(n): return n is Area2D)               # (a lantern post would open the map)
	for a in posts:
		a.monitoring = false
	var inside := []
	for from in [Vector2(4960, 1140), Vector2(3040, 2618), Vector2(1600, 1480), Vector2(2370, 1700)]:
		hero.position = from
		for i in 200:                                                                    # (the nearest free place)
			if [Vector2.ZERO, Vector2(14, 0), Vector2(-14, 0), Vector2(0, 12), Vector2(0, -12)].any(func(o): return g.shut(hero.position + o)):
				hero.position = from + Vector2.from_angle(i * 2.4) * i
		hero.touch_move = Vector2.ZERO
		await frames(30)
		for leg in 10:
			hero.touch_move = Vector2.from_angle(dice.randi() % 8 * PI / 4.0)
			for i in 24:
				await frames(1)
				if [Vector2(0, -5.5), Vector2(-4.5, -3), Vector2(4.5, -3), Vector2(0, -0.5)].any(func(o): return g.shut(hero.global_position + o)):   # (his foot, half a px in)
					inside.append(hero.global_position.round())
	check(inside.is_empty(), "he runs to and fro in the town, two camps and a wood, and is never in anything %s" % [inside.slice(0, 4)])
	var slid := 0
	var tried := 0
	var stays := []
	for o in g.outlines:
		if tried >= 6 or o[0].size.x < 300.0:
			continue
		var ring: PackedVector2Array = o[1]
		for i in ring.size() - 1:
			var a := ring[i]
			var b := ring[i + 1]
			var up := absf((b - a).normalized().y)
			var out := (b - a).normalized().orthogonal()
			var mid := (a + b) / 2.0
			var along := (b - a).normalized() * -signf(out.y * (b - a).y)
			if a.distance_to(b) < 26.0 or up < 0.45 or up > 0.75 or [10.0, 18.0, 26.0].any(func(k): return g.shut(mid + out * k) or g.shut(mid + out * 10.0 + along * k)) or not g.shut(mid - out * 6.0):
				continue
			hero.position = mid + out * 9.0
			hero.touch_move = Vector2.ZERO
			await frames(12)                                                                 # (what stands there has to be set up first)
			hero.touch_move = Vector2(0, -signf(out.y))
			var x := hero.position.x
			await frames(24)
			tried += 1
			if absf(hero.position.x - x) > 5.0:
				slid += 1
			else:
				stays.append([hero.position.round(), (mid + out * 9.0).round(), a, b])
			break
	hero.touch_move = Vector2.ZERO
	for a in posts:
		a.monitoring = true
	check(tried >= 4 and slid == tried, "and where an edge is slanted he slides along it (%d of %d) %s" % [slid, tried, stays])


func room_to_run(g: Region) -> void:
	## Camps are open on every side, nothing loose stops him (the type of a thing decides that: art/src/maps/kit.py, HITBOX), and round a tree he runs without losing his pace.
	var out := []
	for c: Dictionary in g.grounds:
		out.append(range(24).filter(func(i): return range(1, 27).all(func(k): return not g.shut(c["at"] + Vector2.from_angle(i * TAU / 24.0) * Vector2(1.0, 0.68) * c["r"] * k * 0.05))).size() / 24.0)
	var mean: float = out.reduce(func(a, b): return a + b) / out.size()
	check(out.min() >= 0.16 and mean > 0.5, "straight out of a camp's middle he gets on %d %% of all ways, on %d %% at the least" % [mean * 100.0, out.min() * 100.0])
	var poles := []
	for m in g.life.moving:
		if m.kind.begins_with("washing") or m.kind == "bunting":
			var half := 71.0 if m.kind == "bunting" else 46.0
			poles += [m.position + Vector2(-half, -2), m.position + Vector2(half, -2)]
	check(poles.size() > 16 and poles.filter(g.shut).size() <= 2, "the poles of washing lines and flags are in nobody's way (%d)" % poles.size())
	var held := []
	var trunks := 0
	for o in g.outlines:
		var at: Vector2 = o[0].get_center()
		if trunks >= 5 or not Rect2(Vector2.ZERO, Vector2(g.d["size"][0], g.d["size"][1])).grow(-120.0).has_point(at) or o[0].size.x > 24.0 or o[0].size.y > 14.0 or o[0].size.x < 14.0 or g.grounds.any(func(c): return c["at"].distance_to(at) < c["r"] + 260.0) \
				or range(-60, 61, 6).any(func(x): return [-24, 24].any(func(y): return g.shut(at + Vector2(x, y))) or absi(x) > 14 and g.shut(at + Vector2(x, 0))):
			continue
		trunks += 1
		hero.position = at + Vector2(-50, trunks - 3)
		hero.touch_move = Vector2.ZERO
		await frames(12)
		hero.touch_move = Vector2.RIGHT
		var took := 0
		while hero.position.x < at.x + 40.0 and took < 240:
			await frames(1)
			took += 1
		if took > 100:                                                                   # (71 ticks if nothing stood there)
			held.append([at.round(), took])
	hero.touch_move = Vector2.ZERO
	check(trunks == 5 and held.is_empty(), "he runs round a tree in his way and isn't held up (%d) %s" % [trunks, held])
	# and beside whatever stops him, all over the map: he runs one of eight ways for a second, and never stands still while there is a way round it close by
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	var size := Rect2(8, 8, g.d["size"][0] - 16, g.d["size"][1] - 11)
	var foot := [Vector2(0, -5.5), Vector2(-4.5, -3), Vector2(4.5, -3), Vector2(0, -0.5), Vector2(0, -3)]
	var free := func(p: Vector2) -> bool: return size.has_point(p) and foot.all(func(o): return not g.shut(p + o))
	var stuck := []
	var runs := 0
	while runs < 70:
		var ring: PackedVector2Array = g.outlines[dice.randi() % g.outlines.size()][1]
		var k := dice.randi() % ring.size()
		var p: Vector2 = ring[k].lerp(ring[(k + 1) % ring.size()], dice.randf()) + Vector2.from_angle(dice.randf() * TAU) * Vector2(16, 12)
		var way := Vector2.from_angle(dice.randi() % 8 * PI / 4.0)
		if g.grounds.any(func(c): return c["at"].distance_to(p) < c["r"] + 240.0) or not free.call(p):
			continue
		runs += 1
		hero.position = p
		g.camera.pos = p
		hero.touch_move = Vector2.ZERO
		await frames(5)
		var from := hero.position
		hero.touch_move = way
		await frames(60)
		if (hero.position - from).dot(way) < 14.0:                                        # (free, he runs 76 px)
			var here := hero.position
			var side := way.orthogonal()
			if range(-20, 21, 2).any(func(s): return range(0, 27, 3).all(func(f): return free.call(here + side * s + way * f)) and range(0, absi(s), 3).all(func(m): return free.call(here - way * 2.0 + side * m * signi(s)))):
				stuck.append([here.round(), way.round()])
	hero.touch_move = Vector2.ZERO
	check(stuck.size() <= 1, "nothing holds him up that he can get round (%d of %d runs) %s" % [stuck.size(), runs, stuck])
	# what counts as shut is counted exactly, also in line with the corners of an outline: there the engine's own test errs, and he was put back on open grass
	var asked := 0
	var wrong := 0
	var errs := 0
	for i in range(0, g.outlines.size(), 3):
		var box: Rect2 = g.outlines[i][0]
		var pts: PackedVector2Array = g.outlines[i][1]
		var far := box.end + box.size * Vector2(1.221313, 1.512312)                      # (where Geometry2D.is_point_in_polygon sends its ray)
		for k in range(0, pts.size(), maxi(1, pts.size() / 6)):
			var p := pts[k] - pts[k].direction_to(far) * 7.0
			var inside := false                                                            # (counted straight down, `shut` counts sideways)
			var says := false
			for o in g.outlines:
				if o[0].has_point(p):
					says = says != Geometry2D.is_point_in_polygon(p, o[1])
					var a: Vector2 = o[1][-1]
					for b: Vector2 in o[1]:
						if (b.x > p.x) != (a.x > p.x) and p.y < (a.y - b.y) * (p.x - b.x) / (a.x - b.x) + b.y:
							inside = not inside
						a = b
			asked += 1
			wrong += int(inside != g.shut(p))
			errs += int(inside != says)
	check(asked > 500 and wrong == 0, "what is shut is counted right at all %d places in line with a corner (the engine's own test errs at %d)" % [asked, errs])


func posts(g: Region) -> void:
	## A lantern post opens the map for one who stops at it: not for whoever runs past, and not in a fight.
	var camp: Dictionary = g.grounds.filter(func(c): return c["name"] == "The Old Quarry")[0]
	var at: Vector2 = g.circles.map(func(c): return c[0]).reduce(func(a, b): return a if a.distance_to(camp["at"]) < b.distance_to(camp["at"]) else b)
	for f in camp["foes"]:                                                              # nobody there yet
		if f != null and is_instance_valid(f):
			f.queue_free()
	camp["foes"].fill(null)
	camp["back"].fill(Game.now() + 60000)
	hero.position = at + Vector2(-40, 0)
	hero.touch_move = Vector2.ZERO
	await frames(12)
	hero.touch_move = Vector2.RIGHT
	var opened := false
	for i in 60:
		await frames(1)
		opened = opened or get_tree().paused
	hero.touch_move = Vector2.ZERO
	check(not opened and hero.position.x > at.x + 30.0, "he runs past a lantern post, and no map stops him")
	var f := Foe.of("gloomling")
	f.position = at + Vector2(70, 0)
	g.world.add_child(f)
	f.round_foot()
	f.home = f.position
	f.heart = camp["at"]
	f.leash = 900.0
	camp["foes"][0] = f
	await until(func(): return g.hunters > 0, 200)
	hero.safe_until = Game.now() + 60000
	var told: int = g.hud.told.size()
	hero.position = at
	await frames(40)
	check(g.hunters > 0 and not get_tree().paused and g.hud.told.size() == told + 1, "nor does he get one while a shadow is after him, and he is told so (%d)" % g.hunters)
	f.queue_free()
	camp["foes"][0] = null
	hero.position = at + Vector2(40, 0)
	await frames(12)
	check(not get_tree().paused, "(there it is gone)")
	hero.position = at
	await until(func(): return get_tree().paused, 60)
	var maps: Array = get_tree().root.get_children().filter(func(n): return n is RegionMap)
	check(maps.size() == 1 and maps[0].at_post, "where he stops with nobody after him, the post opens the map")
	if maps.size() == 1:
		maps[0].do("close")
	await frames(40)
	check(not get_tree().paused, "and once it is shut it stays shut")
	camp["back"].fill(0)
	hero.safe_until = 0


func friends(g: Region, meadow: Dictionary) -> void:
	## Whoever comes out of the gate meets nothing of the Night: small creatures live round the town, the weakest nearest to it. Behind the river begin the shadows, and they grow stronger the further one goes.
	var all: Dictionary = Game.data("enemies/shadows.json")
	var gate := Vector2(g.d["spawns"]["gate"][0], g.d["spawns"]["gate"][1])
	var tame: Array = g.grounds.filter(func(x): return x["tame"])
	var wild: Array = g.grounds.filter(func(x): return not x["tame"])
	var off := func(x: Dictionary) -> float: return x["at"].distance_to(gate)
	var meek := func(k: String) -> bool: return all[k].get("fight", {}).get("role", "") == "Meadow"
	check(tame.size() == 10 and tame.all(func(x): return x["level"] < 5 and x["kinds"].all(meek)) and wild.all(func(x): return x["level"] > 4 and not x["kinds"].any(meek)), "%d places of friendly creatures, %d camps of shadows" % [tame.size(), wild.size()])
	check(tame.map(off).max() < wild.map(off).min() and g.d["lairs"].all(func(l): return Vector2(l["at"][0], l["at"][1]).distance_to(gate) > 3000.0), "every shadow lives further off than any of them (%d and %d px), and every boss" % [wild.map(off).min(), tame.map(off).max()])
	var ring := func(a: int, b: int) -> float: return g.grounds.filter(func(x): return x["level"] >= a and x["level"] <= b).map(off).reduce(func(p, q): return p + q) / g.grounds.filter(func(x): return x["level"] >= a and x["level"] <= b).size()
	check(ring.call(1, 2) < ring.call(3, 4) and ring.call(3, 4) < ring.call(5, 9) and ring.call(5, 9) < ring.call(10, 14), "the further, the stronger: levels 1 and 2 lie %d px from the gate, 3 and 4 %d, 5 to 9 %d, 10 to 14 %d" % [ring.call(1, 2), ring.call(3, 4), ring.call(5, 9), ring.call(10, 14)])
	var by := func(x: Dictionary, k: String) -> bool: return g.life.moving.any(func(m): return m.kind == k and m.position.distance_to(x["at"]) < x["r"])
	check(not by.call(meadow, "gloomfire") and g.lamps.all(func(l): return Vector2(l[0].x, l[0].y).distance_to(meadow["at"]) > meadow["r"] or l[1].r >= l[1].b), "no fire of the Night burns there")
	g._burns(meadow, true)
	await frames(2)
	check(g.hud.title == "The Goose Meadow is in uproar" and meadow["free"] > Game.now(), "and when enough of them have had enough: %s" % g.hud.title)
	g._burns(meadow, false)
	meadow["quiet"] = 0


func perches(g: Region) -> void:
	## Crows sit in nests, on branches and sacks, where everybody sees them; who comes near has them round his ears.
	var camp: Dictionary = g.grounds.filter(func(x): return x["name"] == "The South Wood")[0]
	hero.position = camp["at"] + Vector2(0, -camp["r"] * 0.68 - 150.0)
	hero.touch_move = Vector2.ZERO
	await until(func(): return camp["foes"].all(func(f): return f != null))
	await frames(10)
	var up: Array = camp["foes"].filter(func(f): return is_instance_valid(f) and f.duty.has("up"))
	check(up.size() >= 4 and up.all(func(f): return f.perched() and f.anim in ["sit", "nap"] and not f.is_in_group("foe") and not f.shadow.visible and f.sprite.position.y == -float(f.duty["up"])), "%d crows sit still on what stands there, and out of reach" % up.size())
	check(up.any(func(f): return f.asleep()) and up.any(func(f): return not f.asleep()), "some of them asleep")
	var one: Foe = up.filter(func(f): return not f.asleep())[0]
	hero.position = one.global_position + Vector2(0, 40)
	check(await until(func(): return one.hunts() and one.lift.y == -8.0 and one.is_in_group("foe") and one.shadow.visible, 240), "he comes near, and one is down and after him %s" % [[one.hunts(), one.lift, one.is_in_group("foe"), one.shadow.visible, roundi(hero.position.distance_to(one.global_position))]])
	check(one.collision_mask & Actor.WALLS == 0, "over all that stands there")


func camp_life(g: Region, camp: Dictionary) -> void:
	## The tall grass, and what the shadows of a camp do there until somebody comes; and when none of them is left it is free for a minute.
	var m := g.meadow
	hero.position = camp["at"] + Vector2(camp["r"] + 90.0, 0)
	await until(func(): return camp["foes"].all(func(f): return f != null))
	await frames(30)
	var seen := g.sees()
	var here := 0
	for i in m.n:
		if m.v[i] > 0 and seen.has_point(m.spot(i % m.cols, i / m.cols)):
			here += 1
	var strips := g.world.get_children().filter(func(x): return x is Meadow.Strip)
	check(m.v.size() == m.n * 3 and here > 150 and strips.size() > 20 and strips.size() < 600, "tall grass: %d clumps in the view, in %d rows" % [here, strips.size()])
	check(strips.all(func(s): return s.position.y == s.r * 8 + 8), "and every row stands in its place among the other things")
	# he hides in it, and his blade cuts it
	var deep := -1
	for i in m.n:
		var p := m.spot(i % m.cols, i / m.cols)
		if p.distance_to(hero.position) < 300.0 and m.hides(p) and m.hides(p + Vector2(10, 8)) and m.hides(p + Vector2(-10, -8)) and not g.shut(p) and not g.shut(p + Vector2(0, -5)):
			deep = i
			break
	check(deep >= 0, "there is grass up to his belt")
	hero.position = m.spot(deep % m.cols, deep / m.cols)
	await frames(3)
	var awake := func(f) -> bool: return is_instance_valid(f) and not f.dead and not f.asleep()
	check(m.hides(hero.global_position) and camp["foes"].filter(awake).all(func(f): return f.aggro < 96.0 * 0.6 + 0.1), "in it he isn't seen so soon (%s, %s)" % [g.weather, camp["foes"].filter(awake).map(func(f): return snappedf(f.aggro, 0.1))])
	check(m.steps[0][0].distance_to(hero.global_position) < 6.0 and m.mat.get_shader_parameter("feet") >= 1, "and it parts for him")
	m.mows({"reach_tiles": 2.0, "arc_deg": 120.0})
	var mown := m.cut.size()
	check(mown > 4 and m.blades.all.size() >= mown and m.cut.keys().all(func(i): return Hero.sweeps({"reach_tiles": 2.0, "arc_deg": 120.0}, hero.dir, m.spot(i % m.cols, i / m.cols) - hero.global_position)), "his blade cuts %d clumps, and only those that it reaches" % mown)
	for i in m.cut:
		m.cut[i] -= Meadow.GROWS
	await frames(40)
	check(m.cut.size() == mown, "where he stands it doesn't grow again")
	hero.position = camp["at"] + Vector2(-60, -620)
	hero.velocity = Vector2.ZERO
	await frames(70)
	check(m.cut.is_empty(), "but behind him it does (%d left, %d px away)" % [m.cut.size(), hero.global_position.distance_to(m.spot(deep % m.cols, deep / m.cols))])
	# where a blow will fall it ducks
	var warns := Boss.Marker.new()
	g.world.add_child(warns)
	warns.mark(hero.position, 30.0, Vector2(60, 0))
	await frames(2)
	check(m.mat.get_shader_parameter("blows") >= 1 and Meadow.under(warns)[0] == [warns.position, warns.position + Vector2(60, 0), 30.0], "where a blow is about to fall it ducks")
	warns.queue_free()
	# the wind blows towards the camp
	var from: Vector2 = camp["at"] + Vector2(0, -400)
	check(m.wind(camp["at"] + Vector2(-260, 0)).x > 0.3 and m.wind(camp["at"] + Vector2(260, 0)).x < -0.3, "the wind blows towards the camp from both sides (%s, %s)" % [m.wind(camp["at"] + Vector2(-260, 0)), m.wind(from)])
	# guards at their posts, one asleep
	check(g.grounds.all(func(x): return x["doing"].size() == x["foes"].size()), "every shadow of every camp has something to do")
	var does := func(what: String) -> Array: return camp["foes"].filter(func(f): return is_instance_valid(f) and f.duty.get("do", "") == what)
	check(not does.call("guard").is_empty() and does.call("guard").all(func(f): return f.global_position.distance_to(f.home) < 8.0), "%d guards stand at their posts" % does.call("guard").size())
	var naps: Array = does.call("sleep").filter(func(f): return f.asleep() and f.aggro < 50.0)          # (now and then a patrol bumps into one of them, and it lies down again)
	check(naps.size() > 0 and naps.size() >= does.call("sleep").size() - 1, "%d of them sleep, and notice little %s" % [does.call("sleep").size(), does.call("sleep").filter(func(f): return not f.asleep()).map(func(f): return [f.kind, f.hunts(), f.roused, roundi(f.slept), Game.now()])])
	# he fights there: they come to him, a few at a time, and whoever falls comes out of a den again
	hero.position = camp["at"] + Vector2(0, 40)
	var hunt := func() -> int: return camp["foes"].filter(func(f): return is_instance_valid(f) and f.hunts()).size()
	var most := 0
	var strike := 0
	camp["stir"] = Game.now()
	for i in 420:
		await frames(1)
		camp["stir"] = Game.now()
		most = maxi(most, hunt.call())
		strike = maxi(strike, camp["foes"].filter(func(f): return is_instance_valid(f) and f.hunts() and f.busy()).size())
	check(most >= Region.PRESS and most <= Region.PRESS + 4 and strike <= Foe.AT_ONCE + 1, "as long as he fights there, %d of them are after him, and %d strike at once" % [most, strike])
	check(g.grounds.all(func(x): return x["dens"].size() >= 4 and x["spots"].size() >= 16), "every camp has four dens and sixteen shadows or more (%d in all)" % g.grounds.reduce(func(a, x): return a + x["spots"].size(), 0))
	# thirty of them fall, and the fire burns warm
	var violet := g.lamps.filter(func(l): return Vector2(l[0].x, l[0].y).distance_to(camp["at"]) < 120.0 and l[1].b > l[1].r).size()
	var fires := func(k: String) -> int: return g.life.moving.filter(func(x): return x.kind == k and x.position.distance_to(camp["at"]) < camp["r"]).size()
	check(violet > 0 and fires.call("gloomfire") == 1 and camp["free"] == 0, "its fire burns violet")
	var fell := 0
	var again := 0
	for i in 2400:
		if camp["free"] > 0:
			break
		var up: Array = camp["foes"].filter(func(f): return is_instance_valid(f) and not f.dead)
		if up.size() > 6 and i % 10 == 0:
			up[0].take_hit(99999, hero.position, blow)
			fell += 1
		again = maxi(again, camp["foes"].filter(func(f): return is_instance_valid(f) and f.comes and not f.dead).size())
		await frames(1)
	check(camp["free"] > Game.now() and fell >= Region.WARMS - 2 and fires.call("campfire") == 1 and fires.call("gloomfire") == 0 and m.free.size() == 1, "%d have fallen: the camp's fire burns warm" % fell)
	check(again > 0, "and all the while they come out of the dens again (%d)" % again)
	check(g.lamps.filter(func(l): return Vector2(l[0].x, l[0].y).distance_to(camp["at"]) < 120.0 and l[1].b > l[1].r).is_empty(), "its light is warm, too")
	await frames(3)
	check(get_tree().get_nodes_in_group("drop").filter(func(o): return o.kind == Region.Drop.HEAP).size() >= 3, "and what they had gathered lies there")
	camp["free"] = Game.now() + 1
	await frames(20)
	check(camp["free"] == 0 and camp["quiet"] > Game.now() and fires.call("gloomfire") == 1 and m.free.is_empty() and g.lamps.all(func(l): return l.size() == 2), "then the Night takes it back, and it is quiet for a breath")
	camp["quiet"] = 0
	check(await until(func(): return camp["foes"].all(func(f): return is_instance_valid(f) and not f.dead), 1200), "and all of them are there again")


func round_a_house(g: Region) -> void:
	## With a house between them the shadows don't tread against its wall: they come round it, the beasts, the folk, and those who strike from afar.
	var door := Vector2(3500, 2388)                          # (the farm before the town)
	hero.position = door + Vector2(0, 40)
	await frames(60)
	var y := door.y
	while not g.shut(Vector2(door.x, y)):
		y -= 1.0
	var front := y
	while g.shut(Vector2(door.x, y)):
		y -= 1.0
	hero.position = Vector2(door.x, y - 14.0)
	hero.velocity = Vector2.ZERO
	var them: Array[Foe] = []
	for kind in ["murk-slime", "gloom-wolf", "gloomling", "thorn-archer"]:
		var f := Foe.of(kind)
		f.position = Vector2(door.x - 24.0 + 16.0 * them.size(), front + 14.0)
		f.aggro = 200.0
		f.leash = 900.0
		f.heart = door
		f.roused = true
		g.world.add_child(f)
		f.round_foot()
		f.home = f.position
		them.append(f)
	var came := {}
	for i in 600:
		await frames(1)
		for f in them:
			if f.global_position.y < y + 4.0 and not came.has(f.kind):
				came[f.kind] = i
		if came.size() == them.size():
			break
	check(front - y > 20.0 and came.size() == them.size(), "a house %d px deep stands between them: they come round it (%s)" % [front - y, ", ".join(came.keys().map(func(k): return "%s %.1f s" % [k, came[k] / 60.0]))])
	for f in them:
		f.queue_free()


func folk() -> void:
	await folk_of(0)


func folk_more() -> void:
	await folk_of(1)


func folk_of(half: int) -> void:
	# every second of the shadow folk, so that two halves can run side by side: each of them is smaller than Lio, comes up out of the ground, tells every blow and strikes with it; who has left the red isn't hit;
	# a blow breaks theirs, but not a third time at once; and what they wore for so long lies there when they are gone
	Game.go("arena", "start")
	await wait_for("arena.gd", 900)
	await frames(50)
	for f in get_tree().get_nodes_in_group("foe"):
		f.queue_free()
	hero = get_tree().get_first_node_in_group("hero")
	var all: Dictionary = Game.data("enemies/shadows.json")
	var kinds: Array = all.keys().filter(func(k: String) -> bool: return all[k].has("fight"))
	var crow := Foe.of("shadow-crow")
	check(kinds.size() > 0 and crow is not Folk, "%d kinds of folk and beasts fight in their own way" % kinds.size())
	crow.free()
	var lio := tall(hero.sprite, 0)
	for kind: String in kinds.filter(func(k: String) -> bool: return kinds.find(k) % 2 == half):
		var s: Folk = Foe.of(kind)
		s.position = Vector2(120, 150)
		hero.position = Vector2(120, 190)
		level().world.add_child(s)
		s.next_attack = never
		await frames(3)
		if s.fight.has("lands"):
			check(s.risen > Game.now() and s.sprite.position.y < -20.0 and s.shadow.visible, "%s: it comes down out of the air" % kind)
		else:
			check(s.risen > Game.now() and s.sprite.position.y > 8.0 and not s.shadow.visible, "%s: it comes up out of the ground" % kind)
		await until(func() -> bool: return Game.now() >= s.risen, 60)
		await frames(2)
		var high := tall(s.sprite, int(s.info["anims"]["idle"][0]) + 2)
		check(s.sprite.position.y == 0.0 and s.shadow.visible and high < lio, "%s: %d px high beside Lio's %d" % [kind, high, lio])
		await folk_room(s)
		if s.fight.has("last"):                        # (it lives only once)
			await folk_kegs(s)
			hero.hp = 100
			continue
		for m: Dictionary in s.fight["moves"]:
			await folk_move(s, m)
			for b: Dictionary in m["beats"]:
				if b["does"] == "guard":
					await folk_guards(s, m)
				elif b["does"] == "dive":
					await folk_dives(s, m)
				elif b["does"] == "rolls":
					await folk_rolls(s, m, b)
				elif b.has("fast"):
					await folk_drum(s, m, b)
				elif b["does"] == "rests":
					await folk_rests(s, m)
				elif b.has("slow"):
					await folk_nets(s, m)
				if b.has("loop") or b.has("winds"):
					await folk_loops(s, m, b)
		if not s.fight.get("big", false):
			var first: Dictionary = s.fight["moves"][-1]
			for i in 3:
				s._drops()
				s.stun_until = 0
				s._begin(hero, first)
				await frames(3)
				s.take_hit(1, hero.position, blow, 100)
			var steady: bool = first["beats"][0].has("steady")
			check(not s.move.is_empty() and steady != (s.braced > Game.now()), "%s: %s" % [kind, "curled up, no blow breaks its own" if steady else "two blows break its own, the third doesn't"])
		s._drops()
		s.take_hit(9999, hero.position, blow, 0)
		var lies: Array = s.info["anims"]["death"]
		await frames(int(int(lies[1]) * int(lies[2]) * 0.06) + 6)
		check(is_instance_valid(s) and s.anim == "death" and s.sprite.visible and s.gone, "%s: what it wore lies there" % kind)
		var mark: Node = s.mark
		await until_gone(s)
		check(not is_instance_valid(s), "%s: and then it is gone" % kind)
		await until_gone(mark)
		hero.hp = 100
	Game.hero_hp = 100


func tall(sprite: Sprite2D, row: int) -> int:
	## So many px high is the first drawing of that row.
	var sheet := sprite.texture.get_image()
	var cell := Vector2i(sheet.get_width() / sprite.hframes, sheet.get_height() / sprite.vframes)
	return sheet.get_region(Rect2i(Vector2i(0, row * cell.y), cell)).get_used_rect().size.y


func folk_begins(s: Folk, m: Dictionary) -> void:
	s._drops()
	s.position = Vector2(120, 150)
	s.velocity = Vector2.ZERO
	s.stun_until = 0
	var away := clampf(float(m["far"]) * 0.5, 20.0, 60.0)
	for b: Dictionary in m["beats"]:
		if b.get("shape", "") == "disc" and not b["at"] is String and float(b["at"]) == 0.0:       # (all round it, and no further)
			away = minf(away, float(b["r"]) * 0.4)
	hero.position = s.position + Vector2(0, away)
	hero.hp = 1000
	hero.max_hp = 1000
	hero.safe_until = 0
	s._begin(hero, m)


func folk_rolls(s: Folk, m: Dictionary, b: Dictionary) -> void:
	## At its feet one is safe from the rings, and from both of them; out in the red each of them strikes.
	for near in [true, false]:
		folk_begins(s, m)
		hero.position = s.position + Vector2(0, 8.0 if near else 40.0)
		await until(func() -> bool: return s.did, 200)
		var hits := 0
		var had := hero.hp
		while not s.move.is_empty():
			hero.position = s.position + Vector2(0, 8.0 if near else 40.0)
			hero.safe_until = 0
			if hero.hp < had:
				hits += 1
				had = hero.hp
			await frames(1)
		check(hits == (0 if near else int(b["n"])), "%s, %s: %s (%d)" % [s.kind, m["name"], "at its feet one is safe" if near else "each ring strikes once", hits])
		s.next_attack = Game.now() + 1000000


func folk_drum(s: Folk, m: Dictionary, b: Dictionary) -> void:
	## Whoever hears it is faster for a while, and then no longer.
	var other: Folk = Foe.of("long-night-shade")
	other.position = Vector2(190, 120)
	level().world.add_child(other)
	other.risen = 0
	other.next_attack = Game.now() + 1000000
	folk_begins(s, m)
	check(other._quick() == 1.0, "%s: nobody is faster yet" % s.kind)
	await until(func() -> bool: return s.did, 200)
	await frames(2)
	check(other._quick() > 1.3 and s._quick() == 1.0, "%s: who hears it is faster, and not he himself" % s.kind)
	other.fast_until = Game.now() + 40
	await frames(6)
	check(other._quick() == 1.0, "%s: and then no longer" % s.kind)
	s._drops()
	s.next_attack = Game.now() + 1000000
	other.queue_free()
	await until_gone(other)


func folk_room(s: Folk) -> void:
	## Two of them on one spot, and on Lio's: they make room, and step back to arm's length.
	s._drops()
	var other: Folk = Foe.of(s.kind)
	for f: Folk in [s, other]:
		f.position = Vector2(120 if f == s else 123, 150)
	level().world.add_child(other)
	other.risen = 0
	other._up()
	other.next_attack = never
	s.next_attack = never
	hero.position = Vector2(120, 153)
	await frames(90)
	var room := Folk.far(s.position - other.position)
	var arm := minf(Folk.far(s.position - hero.position), Folk.far(other.position - hero.position))
	check(room >= 2.0 * float(s.fight["r"]) + 8.0 and arm >= minf(12.0, s._reach() * 0.7), "%s: two of them make room (%d px), and stand off him (%d px)" % [s.kind, room, arm])
	other.queue_free()
	await frames(2)


func folk_guards(s: Folk, m: Dictionary) -> void:
	## Behind its shield next to nothing hurts it from the front, but from behind all of it does.
	folk_begins(s, m)
	await until(func() -> bool: return s.guards(), 200)
	var had := s.hp
	s.take_hit(10, hero.position, blow, 0)
	var front := had - s.hp
	s.take_hit(10, s.position * 2.0 - hero.position, blow, 0)
	check(front == 1 and had - s.hp == 11 and s.guards(), "%s: its shield holds from the front (%d), and its back is open (%d)" % [s.kind, front, had - s.hp - front])
	s.hp = had


func folk_dives(s: Folk, m: Dictionary) -> void:
	folk_begins(s, m)
	await until(func() -> bool: return s.under, 200)
	var had := s.hp
	s.take_hit(10, hero.position, blow, 0)
	check(s.under and s.hp == had and not s.is_in_group("foe"), "%s: under the floor nobody can strike it" % s.kind)
	await until(func() -> bool: return s.move.is_empty(), 400)
	check(not s.under and s.is_in_group("foe") and s.position.distance_to(hero.position) < 40.0, "%s: and it comes up beside him" % s.kind)


func folk_nets(s: Folk, m: Dictionary) -> void:
	## Caught, he can hardly walk, and is hauled in; a Step frees him.
	folk_begins(s, m)
	hero.position = s.position + Vector2(0, 100)
	await until(func() -> bool: return hero.netted_until > Game.now(), 200)
	var slow := hero._pace()
	await until(func() -> bool: return s.beat_i > 0, 200)
	var near := s.position.distance_to(hero.position)
	check(slow < 0.5 and near < 48.0, "%s: he is caught (%.1f of his pace) and hauled in, to %d px" % [s.kind, slow, near])
	hero._start_step(Vector2.RIGHT)
	check(hero._pace() == 1.0, "%s: a Step frees him" % s.kind)
	await until(func() -> bool: return s.move.is_empty() and get_tree().get_nodes_in_group("thrown").is_empty(), 200)


func folk_loops(s: Folk, m: Dictionary, b: Dictionary) -> void:
	## A row of drawings that goes round goes round: after its last one comes its first.
	folk_begins(s, m)
	hero.position = Vector2(300, 262)
	hero.safe_until = Game.now() + 20000
	var ends := b.has("loop")
	var a: Array = s.info["anims"][b["play" if ends else "wind"]]
	await until(func() -> bool: return s.move.is_empty() or is_same(s.beat, b) and s.did == ends, 600)
	var seen := []
	var from := Game.now()
	while is_same(s.beat, b) and s.did == ends:
		if Game.now() - from > int(a[1]) * int(a[2]) and not s.sprite.frame in seen:
			seen.append(s.sprite.frame)
		await frames(1)
	var long := Game.now() - from - int(a[1]) * int(a[2])
	check(long < 2 * int(a[2]) or seen.size() > 1, "%s, %s: %s goes round (%d drawings in the %d ms after its first round)" % [s.kind, m["name"], a, seen.size(), long])
	hero.safe_until = 0
	s._drops()
	for t in get_tree().get_nodes_in_group("thrown"):
		t.queue_free()


func folk_rests(s: Folk, m: Dictionary) -> void:
	## And then it has to stand still for a moment: whoever strikes it then isn't answered.
	folk_begins(s, m)
	hero.safe_until = Game.now() + 20000
	await until(func() -> bool: return s.move.is_empty() or s.beat["does"] == "rests" and s.did, 600)
	var from := Game.now()
	var where := s.position
	s.take_hit(1, hero.position, blow, 100)
	await until(func() -> bool: return s.move.is_empty(), 200)
	check(Game.now() - from > 600 and not s.mark.visible and s.position.distance_to(where) < 30.0, "%s, %s: then it rests, %d ms" % [s.kind, m["name"], Game.now() - from])
	hero.safe_until = 0


func folk_kegs(s: Folk) -> void:
	## It runs at him with its fuse burning, and goes up with whoever stands near it; struck down first, what it carried goes up all the same, a moment later.
	var kind := s.kind
	var at := s.position
	for falls in [false, true]:
		if falls:
			s = Foe.of(kind)
			s.position = at
			level().world.add_child(s)
			s.risen = 0
			s._up()
			s.next_attack = never
			await frames(2)
		var other: Folk = Foe.of("mine-shade")
		other.position = at + Vector2(30, 0)
		level().world.add_child(other)
		other.risen = 0
		other._up()
		other.next_attack = never
		var gone_ := [0]                               # (an Array: a lambda takes a number as it is)
		s.died.connect(func() -> void: gone_[0] += 1)
		var m: Dictionary = s.fight["moves"][0]
		folk_begins(s, m)
		hero.position = s.position + Vector2(0, 100)
		other.position = s.position + Vector2(30, 0)
		var had := other.hp
		if falls:
			await frames(3)
			s.take_hit(9999, hero.position, blow, 0)
			var kegs: Array = get_tree().get_nodes_in_group("thrown")
			check(s.dead and kegs.size() == 1 and kegs[0].mark.visible, "%s: struck down, and its keg lies there with the fuse burning" % kind)
			hero.position = s.position + Vector2(0, 20)
			await until(func() -> bool: return get_tree().get_nodes_in_group("thrown").is_empty(), 120)
		else:
			await until(func() -> bool: return not is_instance_valid(s) or s.beat_i == 1, 300)
			var near := Folk.far(s.position - hero.position)
			other.position = s.position + Vector2(30, 0)
			check(near < 24.0 and s.mark.visible and s.mark.radius > 40.0, "%s: it runs at him (%d px from him), and the ring is as wide as what comes" % [kind, near])
			s.take_hit(1, hero.position, blow, 0)
			check(not s.move.is_empty(), "%s: no blow stops it now, only one that fells it" % kind)
			await until_gone(s)
		await frames(4)
		check(not is_instance_valid(s) and gone_[0] == 1, "%s: nothing is left of it, and it counts once" % kind)
		check(hero.hp < 1000 and other.hp < had - 20, "%s: %s hurts him (%d) and who stands there with it (%d of %d)" % [kind, "the keg" if falls else "it", 1000 - hero.hp, had - other.hp, had])
		other.queue_free()
		await frames(2)


func folk_move(s: Folk, m: Dictionary) -> void:
	## Lio stands in its way, and it strikes him; he leaves the red, and it doesn't.
	var last: int = m["beats"].size() - 1
	while m["beats"][last]["does"] == "rests":
		last -= 1
	for leaves in [false, true]:
		folk_begins(s, m)
		if last > 0:
			await until(func() -> bool: return s.move.is_empty() or s.beat_i == last, 400)
		var shown: bool = s.mark.visible or s.row != null and s.row.marks.filter(func(o: Boss.Marker) -> bool: return o.visible).size() > 2
		check(shown and not s.move.is_empty(), "%s, %s: the floor shows where" % [s.kind, m["name"]])
		await until(func() -> bool: return s.move.is_empty() or s.hit_at - Game.now() < 120, 200)
		if leaves:
			hero.position = Vector2(300, 262)
			hero.hp = 1000
		await until(func() -> bool: return s.move.is_empty() and get_tree().get_nodes_in_group("thrown").is_empty(), 400)
		check((hero.hp == 1000) == leaves, "%s, %s: %s (%d)" % [s.kind, m["name"], "who has left the red is safe" if leaves else "who stands in the red is hit", 1000 - hero.hp])
		s.next_attack = never


func bosses() -> void:
	# every boss: into the arena from a lair, a few seconds of fight, then the phases and a win
	var bosses: Dictionary = Game.data("enemies/bosses.json")
	var struck := 0
	for bid in bosses:
		Game.return_area = "saltmere"
		Game.go("arena", "start", bid)
		await wait_for("arena.gd", 900)
		var boss: Boss = get_tree().get_first_node_in_group("boss")
		hero = get_tree().get_first_node_in_group("hero")
		hero.safe_until = Game.now() + 100000             # keep him standing through the tour
		hero.position = boss.position + Vector2(0, 30)
		await frames(110)
		var its: Dictionary = boss.get_script().get_script_constant_map()                      # (and the moves that only this one has)
		if (boss.state in ["windup", "strike", "rest", "move"] or its.get("OWN", {}).has(boss.state) or boss.state in its.get("CLEAVING", [])) and boss.marker != null:
			struck += 1
		else:
			print("  %s: state %s" % [bid, boss.state])
	check(struck == bosses.size(), "all %d bosses fight in the arena (%d did)" % [bosses.size(), struck])
	var broad := {"lunge": Mirrors.Lunge.WIDE, "light": Mirrors.Ray.WIDE, "the lesson's wave": Lesson.Flare.BROAD, "his medals": Whispers.Medals.WIDE, "the anvil's fire": CinderGolem.RAY_WIDE,
			"lava": MagmaDrake.BROAD, "a swoop": MagmaDrake.WINGED, "a hook": Wattle.Hook.LANE, "roots": Wattle.Foot.UP, "ink": Unwritten.Cross.HALF, "pages": Unwritten.Leaf.HALF,
			"the Keeper's blade": Burden.Blade.BROAD, "and its wave": Burden.Wave.BROAD, "quills": Bramblebeast.SHEAF}
	check(broad.values().min() >= 16.0, "whatever flies, runs or burns along a line is two tiles broad or more (%s)" % [broad.keys().filter(func(k): return broad[k] < 16.0)])


func hound() -> void:
	Game.return_area = "frostpeak"
	Game.go("arena", "start", "gloomhound")
	await wait_for("arena.gd", 900)
	var gh: Hound = get_tree().get_first_node_in_group("boss")
	check(gh.title == "Gloomhound Alpha" and level().hud.boss == gh and level().hud.title == "", "the boss bar names the Gloomhound Alpha, once")
	# the arena lies on its side, as the screen does: he can walk from one end to the other, and no further
	hero = get_tree().get_first_node_in_group("hero")
	var ends := []
	for way in [Vector2.LEFT, Vector2.RIGHT]:
		gh.position = Vector2(120, 60)
		gh.stop_until = Game.now() + 2000
		hero.position = Vector2(120 + way.x * 300, 240)
		hero.touch_move = way
		await frames(24)
		ends.append(roundi(hero.position.x))
	hero.touch_move = Vector2.ZERO
	check(ends[0] > Stage.LEFT and ends[0] < Stage.LEFT + 9 and ends[1] < Stage.RIGHT and ends[1] > Stage.RIGHT - 9, "the arena is as wide as the screen: from %d to %d" % ends)
	# a long beast strikes as far ahead as its jaws are drawn, and is met all along its body
	var missed := []
	for turn in 96:
		hero.position = gh.position + Vector2.from_angle(turn * PI / 16.0) * gh.reach * [0.1, 0.5, 1.0][turn / 32]
		gh._windup(hero)
		if not gh.marker.holds(hero.position):
			missed.append("%s %d" % [gh.attack, turn])
	check(missed.is_empty(), "its strikes cover whoever stands still, from every side %s" % [missed])
	var views := []
	gh.dir = 7
	gh.aim = 2
	for i in 4:
		gh.turned_at = -gh.TURN_MS
		gh._turn()
		views.append(gh.dir)
	check(views == [0, 1, 2, 2], "it turns the short way, one view at a time %s" % [views])
	# between the hound and a wall, pushing up against it, Lio can still run on: a body is never solid to him
	var ran := []
	hero.safe_until = Game.now() + 100000
	for way in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP]:
		gh.position = Vector2(120, 298)
		hero.position = Vector2(126, 303.9)
		hero.hurt_until = 0
		for i in 60:
			gh._rest(1000)
			hero.touch_move = Vector2.UP if i < 6 else way
			await frames(1)
		ran.append(roundi(hero.position.distance_to(Vector2(126, 303.9))))
	hero.touch_move = Vector2.ZERO
	check(ran.min() > 25, "the hound cannot wedge him against a wall %s" % [ran])
	# after him it gathers itself and springs into its gallop, and near him it brakes, on its forepaws
	gh.again = {"pounce": Game.now() + 100000, "hunt": Game.now() + 100000, "howl": Game.now() + 100000}
	gh.position = Vector2(120, 90)
	hero.position = Vector2(120, 230)
	gh._rest(0)
	var gone := []
	await until(func():
		if gh.state == "move" and (gone.is_empty() or gone[-1] != [gh.up[0], gh.up[2]]):
			gone.append([gh.up[0], gh.up[2]])
		return gh.state == "windup")
	var stops := gone.find(["attack", 4])
	check(gone.slice(0, 3) == [["attack_windup", 0], ["run", 3], ["run", 4]] and stops > 3 and gone[stops - 1][0] == "run"
		and gone.slice(stops, stops + 2) == [["attack", 4], ["attack", 5]], "it springs into its gallop, and brakes out of it %s" % [gone])
	# its own moves (hound.gd). The Pounce: up in an arc, down on him, and a bite at once
	hero.max_hp = 1000
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = Vector2(120, 215)
	gh.position = Vector2(120, 130)
	gh._pounce(hero)
	var highest := 0.0
	while gh.state in ["crouch", "leap"]:
		highest = maxf(highest, gh.lift)
		await frames(1)
	check(highest > 12.0 and gh.lift == 0.0 and hero.hp == 987, "the hound pounces on him (%.0f px high, %d HP)" % [highest, 1000 - hero.hp])
	check(gh.marker.visible and gh.marker.landed_at >= 0, "its marker is white as it lands")
	await frames(1)
	var ahead := gh.shadow.position
	check(await until(func(): return gh.state == "windup") and gh.attack == "attack", "and it bites at once")
	check(ahead == Vector2(0, 4) and gh.shadow.position == Vector2.ZERO, "its shadow goes with its body as it lands, and comes back %s" % ahead)
	# The Hunt: half round him, then a lunge down the line it shows: it takes whoever stands there, not who steps off it
	var hunted := []
	var sprang := []
	for steps_off in [false, true]:
		gh._rest(5000)
		hero.position = Vector2(120, 170)
		gh.position = Vector2(120, 110)
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
		gh._hunt(hero)
		await until(func(): return gh.state == "lock")
		hunted.append(roundi(rad_to_deg((gh.position - hero.position).angle())))
		hero.touch_move = Vector2.RIGHT if steps_off else Vector2.ZERO
		await until(func(): return gh.state == "lunge")
		sprang.append([gh.up[0], gh.up[2]])
		await until(func(): return gh.state == "rest")
		hero.touch_move = Vector2.ZERO
		hunted.append(1000 - hero.hp)
	check(hunted[0] > 45 and hunted[0] < 135 and hunted[1] == 12 and hunted[3] == 0, "it hunts him from behind: angle and HP, standing and stepping off %s" % [hunted])
	check(sprang == [["attack", 0], ["attack", 0]], "it springs into its lunge as into its bite %s" % [sprang])
	var walls: Node = level().blocks
	var had := walls.get_child_count()
	for wall in [[96, 234, 48, 4], [96, 254, 48, 4], [96, 238, 4, 16], [140, 238, 4, 16]]:
		level().block(wall)
	gh._rest(5000)
	hero.position = Vector2(120, 190)
	gh.position = Vector2(120, 250)
	gh._hunt(hero)
	check(await until(func(): return gh.state in ["lock", "crouch"], 20), "with no way round him it goes for him from where it is (%s)" % gh.state)
	while walls.get_child_count() > had:
		walls.get_child(-1).free()
	# all of its long body stays on the temple's floor, and Lio is safe from it nowhere: not at a wall, not in a corner
	var outside := 0.0
	var reached := []
	for at in [Vector2(-74, 41), Vector2(120, 41), Vector2(314, 170), Vector2(314, 303), Vector2(-74, 303), Vector2(-74, 110)]:
		gh.position = Vector2(120, 170)
		gh._rest(0)
		hero.hp = 1000
		hero.safe_until = 0
		hero.kb_px = 0
		for i in 400:
			hero.position = at
			await frames(1)
			var room: Rect2 = gh._room().grow(2.5)
			outside = maxf(outside, gh.position.distance_to(gh.position.clamp(room.position, room.end)))
			if hero.hp < 1000:
				reached.append(i)
				break
	check(outside == 0.0 and reached.size() == 6, "it stays inside, and gets to him at every wall, after %s frames" % [reached])
	# round a column, also one with no room between it and the wall, it takes the open way, and never treads against it
	hero.safe_until = Game.now() + 100000
	var trod := 0
	var came := 0
	for c in [Vector2(7, 105), Vector2(233, 193)]:
		for off in [Vector2(0, -34), Vector2(0, 40), Vector2(34, 0), Vector2(-34, 0)]:
			gh.position = (c + off * 1.6).clamp(gh._room().position, gh._room().end)
			hero.position = c - off
			gh._rest(0)
			for i in 300:
				var was := gh.position
				await frames(1)
				hero.position = c - off
				if gh.state != "move":
					came += 1
					break
				trod += 1 if Game.now() >= gh.still + 40 and gh.position.distance_to(was) < 0.2 else 0
	check(came == 8 and trod == 0, "it goes round a column, and doesn't tread against it (%d of 8, %d frames)" % [came, trod])
	# he is beaten: it ends its strike and stands over him
	hero.safe_until = Game.now() + 100000
	gh._begin("attack", hero)
	await until(func(): return gh.state == "strike")
	hero.set_physics_process(false)                    # (he would be taken home)
	hero.dead = true
	var ended := await until(func(): return gh.state == "rest", 120)
	await frames(60)
	check(ended and gh.state == "rest" and gh.anim == "idle" and not gh.marker.visible, "over a beaten Lio it only stands (%s)" % gh.anim)
	hero.dead = false
	hero.set_physics_process(true)
	# half beaten itself, it howls, and two gloom-wolves come
	gh.hp = gh.max_hp / 2
	gh._rest(0)
	hero.position = (gh.position + Vector2(-50 if gh.position.x > 120 else 50, 0)).round()       # beside it: one could be behind its body
	check(await until(func(): return gh.pack.size() == 2) and gh.attack == "howl" and gh.pack.all(func(w): return not w.dead and level().camera.bounds.grow(-4).has_point(w.position)),
		"at half its HP its howl calls two gloom-wolves")
	var stand: Array = gh.pack.map(func(w): return (w.position - gh.position).round())
	check(stand.all(func(p): return p.y >= 7 or absf(p.x) >= 49) and stand[0].distance_to(stand[1]) > 24, "and both are seen, not behind its body %s" % [stand])
	var sat: bool = gh.shadow.texture == gh.broad[gh.dir]
	gh.roused = false
	gh._rest(5000)
	await frames(2)
	check(sat and gh.shadow.texture == gh.footprints[gh.dir], "as it sits to howl its shadow is broader than as it stands")
	gh.position = Vector2(120, 130)
	hero.safe_until = 0
	gh.dir = 0
	whole = gh.hp
	hero.position = gh.position + Vector2(56, 0)
	hero.dir = 4
	hero._land(hero.moves["combo"][0])
	check(gh.hp < whole, "a sword at the hound's nose hits it (%d -> %d)" % [whole, gh.hp])
	gh.take_hit(1, gh.position + Vector2(0, 20), {"hitstop_ms": 200, "flash_frames": 6}, 0)
	await frames(3)
	check(gh.frozen() and gh.sprite.material.get_shader_parameter("amount") == 1.0, "a hit shows it white while it is frozen")
	# its fall is drawn: the freeze holds the first drawing, and every one of them is shown
	gh.take_hit(9999, gh.position + Vector2(0, 20), {"hitstop_ms": 0}, 0)
	check(gh.pack.all(func(w): return w.dead), "its pack falls with it")
	hero.position = gh.position + Vector2(40, -10)
	var fell := [gh.sprite.frame % gh.sprite.hframes]
	var burnt := []
	while gh.is_physics_processing():
		await frames(1)
		var seen: Array = fell if gh.anim == "death" else burnt
		var drawn: int = gh.sprite.frame % gh.sprite.hframes
		if seen.is_empty() or seen[-1] != drawn:
			seen.append(drawn)
	check(fell == range(8) and burnt == range(9), "the hound falls, then burns away, drawing by drawing %s %s" % [fell, burnt])
	check(gh.freed != null and gh.freed.entry["name"] == "Biscuit" and gh.freed.facing == "right" and not gh.sprite.visible,
		"and leaves Biscuit, turned to Lio")
	var fell_at := gh.global_position
	gh.global_position = Vector2(120, 160)
	check([Vector2(3, 24), Vector2(-6, 9), Vector2(0, 40), Vector2(40, 10), Vector2(0, -20)].map(gh.clear_of)
		== [Vector2(0, -10), Vector2(0, -18), Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], "who stands back where Lio would hide him")
	var by_wall := []
	for x in [120, Stage.RIGHT - 20]:
		gh.global_position = Vector2(x, 40)
		by_wall.append(gh.clear_of(Vector2(0, 16)))
	check(by_wall == [Vector2(22, 0), Vector2(-22, 0)], "or beside him, with a wall behind %s" % [by_wall])
	gh.global_position = fell_at
	check(level().cleared and level().hud.title == "Cleansed!", "the lair is cleansed")
	var seen_of_him := {}
	for i in 90:
		await frames(1)
		seen_of_him[gh.freed.frame] = true
	var first: int = (int(gh.freed.entry["anims"]["wag"][0]) + gh.freed.entry["dirs"].find("right")) * gh.freed.hframes
	check(range(first, first + 4).all(func(f): return f in seen_of_him) and gh.freed.frame >= first, "Biscuit shakes himself off, then wags")
	check(await wait_for("overworld.gd", 900) and level().area_id == "frostpeak", "a won lair sends him back to the Frozen Pass")


func thornmother() -> void:
	# the Thornmother, rooted: she lashes who is near, grows hedges and roots at him, weeps thorns all round her and calls the crows
	Game.go("arena", "start", "thornmother")
	await wait_for("arena.gd", 900)
	var tm: Thornmother = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	tm.rest_ms = 100000                                # (nothing by herself)
	tm._rest(100000)
	var rooted := tm.position
	var stands := func(at: Vector2) -> void:
		hero.position = rooted + at
		hero.velocity = Vector2.ZERO
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	stands.call(Vector2(40, 8))
	tm._does("lash", hero)
	var lashed := 0
	for i in 240:
		await frames(1)
		if hero.hp < 1000:
			lashed += 1
			stands.call(Vector2(40, 8) if lashed < 2 else Vector2(96, 10))
		if tm.state == "rest":
			break
	check(lashed == 3 and tm.position == rooted, "she lashes from one side, then from the other, and cracks at who has run away (%d)" % lashed)
	stands.call(Vector2(60, 90))
	tm._does("hedge", hero)
	await frames(2)
	var hedges: Array = level().world.get_children().filter(func(q): return q is Thornmother.Hedge)
	check(hedges.size() == 2 and hedges.all(func(h): return h.far > 100.0 and h.lane.radius == 20.0), "broad strips run from her to the walls (%d)" % hedges.size())
	await until(func(): return tm.struck, 120)
	hero.position = rooted + Vector2(150, -30)
	await until(func(): return tm.state == "rest", 120)
	var brambles: Array = get_tree().get_nodes_in_group("thorns").filter(func(q): return q.harm > 0)
	check(brambles.size() > 20, "and stay there as hedges (%d brambles)" % brambles.size())
	get_tree().call_group("thorns", "wither")
	stands.call(Vector2(20, 110))
	tm._does("root", hero)
	await until(func(): return tm.struck, 120)
	await frames(2)
	var roots: Array = level().world.get_children().filter(func(q): return q is Thornmother.Root)
	var burst_open := {}
	for i in 220:
		await frames(1)
		for r in roots:
			if is_instance_valid(r):
				burst_open[r] = r.at.size() - 1
		if i == 100:
			hero.position = rooted + Vector2(-120, 60)
	check(roots.size() == 2 and burst_open.values().min() == 9 and hero.hp < 1000, "two roots creep after him and burst open piece by piece %s" % [burst_open.values()])
	stands.call(Vector2(10, 8))
	tm._does("weep", hero)
	await until(func(): return tm.struck, 160)
	var at_her_feet := hero.hp
	stands.call(Vector2(90, 30))
	tm._does("weep", hero)
	await until(func(): return tm.struck, 160)
	check(at_her_feet == 1000 and hero.hp < 1000, "she weeps thorns as far as half the clearing, but nobody is hit at her feet (%d, %d)" % [at_her_feet, hero.hp])
	await until(func(): return tm.state == "calls", 60)
	await frames(2)
	check(tm.pack.size() == 7 and tm.pack.filter(func(w): return w.kind == "shadow-crow").size() == 5, "and seven come to help her (%d)" % tm.pack.size())
	tm.hp = tm.max_hp / 2
	tm._next(hero)
	check(tm.roused and tm.state == "sobs", "at half her HP the thorns grow wild")
	await until(func(): return tm.state == "calls", 160)
	await frames(2)
	check(tm.pack.size() == 13, "then it is the whole flock (%d)" % tm.pack.size())
	for w in tm.pack:
		w.hp = 0
		w.fall()
	tm._rest(100000)
	hero.position = rooted + Vector2(26, 0)
	hero.dir = 4
	whole = tm.hp
	hero._land(hero.moves["combo"][0])
	check(tm.hp < whole and tm.position == rooted, "a sword at the side of her trunk hits her, and she never moves (%d -> %d)" % [whole, tm.hp])
	tm.take_hit(9999, rooted + Vector2(0, 20), {"hitstop_ms": 0}, 0)
	hero.position = rooted + Vector2(4, 24)
	await until(func(): return tm.freed != null, 600)
	check(tm.freed != null and tm.freed.entry["name"] == "Old Mother Oak" and tm.freed.position == Vector2.ZERO and level().hud.title != "Cleansed!",
		"she burns away, and Old Mother Oak stands where she was rooted")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	await frames(30)
	check(tm.freed.frame >= 0 and tm.freed.frame < 8 and not tm.sprite.visible, "alive, her leaves moving (%d)" % tm.freed.frame)
	check(await wait_for("overworld.gd", 900), "and her grove lets him go")


func sentinel() -> void:
	# the Shade Sentinel: he cleaves who is near, rushes who is far and stamps, or crashes into a column; he walks Lio down in his
	# whirlwind, and from half his HP on every cleave ends in it
	Game.go("arena", "start", "sentinel")
	await wait_for("arena.gd", 900)
	var ss: Sentinel = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var face_off := func(his: Vector2, off: Vector2) -> void:
		ss.state = "none"
		ss._rest(100000)
		ss.again = {"whirl": Game.now() + 1000000, "rush": Game.now() + 1000000}
		ss.position = his
		ss.aim = Actor.dir8(off)
		ss.dir = ss.aim
		hero.position = his + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var chain := func() -> Array:                      # the drawings of one chain, and how many blows it had
		var shown := {}
		var blows := 0
		while ss.state in Sentinel.CLEAVING:
			blows = maxi(blows, ss.n + 1)
			shown[ss.anim] = true
			await frames(1)
		return [shown.keys(), blows]
	ss.rest_ms = 100000
	face_off.call(Vector2(60, 170), Vector2(40, 6))
	ss._next(hero)
	var first := ss.attack == "cleave" and ss.state == "cleaves"
	await until(func(): return hero.hp < 1000)
	check(first and ss.n == 1 and hero.hp == 1000 - roundi(ss.damage * float(Sentinel.HARM["cleave"])), "he cleaves who is near (%s, %d)" % [ss.attack, 1000 - hero.hp])
	var there := ss.position
	var did: Array = await chain.call()
	check(did[1] == 4 and did[0].has("back") and did[0].has("chop") and ss.position.distance_to(there) > 8.0, "and goes on: four blows, from one side and the other, a step nearer each time (%d %s %s)" % [did[1], did[0], ss.position])
	check(hero.hp <= 1000 - 2 * roundi(ss.damage * float(Sentinel.HARM["cleave"])), "who stands there is cut again and again (%d)" % (1000 - hero.hp))
	face_off.call(Vector2(20, 170), Vector2(70, 0))
	ss._cleaves(hero)
	hero.position = Vector2(230, 170)
	await until(func(): return ss.state == "stuck")
	var far_off := hero.position.distance_to(ss.position)
	await until(func(): return ss.state == "rest")
	check(far_off > 90.0 and hero.hp == 1000 - roundi(ss.damage * float(Sentinel.HARM["rift"])), "the last one splits the ground as far as he stands (%d px, %d)" % [far_off, 1000 - hero.hp])
	face_off.call(Vector2(20, 170), Vector2(70, 0))
	ss._cleaves(hero)
	await until(func(): return ss.state == "lifts" and ss.struck)
	hero.position += Vector2(0, 34)
	hero.hp = 1000
	hero.safe_until = 0
	await until(func(): return ss.state == "rest")
	check(hero.hp == 1000, "who has walked out of its lane by then is safe")
	face_off.call(Vector2(20, 230), Vector2(96, 10))
	ss.again["rush"] = 0
	ss._brace(hero)
	await until(func(): return ss.state == "windup")
	check(ss.attack == "bash" and hero.hp == 1000 - roundi(ss.damage * 1.2) and ss.position.x > 135 and not ss.crashes, "he rushes who is far, runs him down and stops past him %s" % ss.position)
	await until(func(): return ss.state == "roll")
	check(ss.marker.radius == Sentinel.WAVES[1] and ss.marker.hole == Sentinel.WAVES[0], "he stamps, and the second wave goes further")
	await until(func(): return ss.state == "rest")
	check(ss.wave == Sentinel.QUAKES[0], "and a third beyond it (%d)" % ss.wave)
	face_off.call(Vector2(235, 256), Vector2(-3, -76))
	ss._brace(hero)
	hero.position.x -= 60
	await until(func(): return ss.state == "daze" or ss.state == "windup")
	check(ss.state == "daze" and ss.crashes and hero.hp == 1000 and absf(ss.position.y - 200) < 10, "into the column he crashes, and is dazed %s" % ss.position)
	face_off.call(Vector2(80, 150), Vector2(52, 60))
	ss._coil()
	await until(func(): return ss.state == "whirl")
	var round_ := {}
	var with_him := true
	while ss.state == "whirl":
		await frames(1)
		round_[ss.dir] = true
		with_him = with_him and (ss.state != "whirl" or ss.marker.position.distance_to(ss.position) < 2.0)
	check(round_.size() == 8 and with_him and ss.position.distance_to(Vector2(80, 150)) > 40 and hero.hp < 1000, "he whirls right round and walks him down, the ring with him %s" % ss.position)
	check(ss.state == "daze", "then he stands there, dizzy")
	face_off.call(Vector2(110, 170), Vector2(40, 6))
	ss.take_hit(ss.max_hp / 2, hero.position, {"hitstop_ms": 0}, 0)
	ss._next(hero)
	var splits := ss.roused and ss.state == "coil"
	face_off.call(Vector2(60, 170), Vector2(40, 6))
	ss._cleaves(hero)
	did = await chain.call()
	check(splits and did[1] == 6 and ss.state == "coil", "from half his HP on it is six, and every chain ends in the whirlwind (%d %s)" % [did[1], ss.state])
	face_off.call(Vector2(120, 262), Vector2(0, 41))
	ss._coil()
	await until(func(): return ss.state == "daze")
	check(ss.position.y > 270 and ss.position.y <= 304 - Sentinel.ROOM[3] + 0.5, "he stays clear of the lower edge %s" % ss.position)
	ss.take_hit(9999, hero.position, {"hitstop_ms": 0}, 0)
	await until(func(): return ss.freed != null, 600)
	check(ss.freed != null and ss.freed.entry["name"] == "The Empty Armour" and ss.freed.position == Vector2.ZERO, "the shadow burns out of him: the empty armour lies where he fell")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(await wait_for("overworld.gd", 900), "and the tower is free")


func bramblebeast() -> void:
	# the Bramblebeast: he throws up who is near, charges who is far, wheels and charges again, or crashes into a column; his thorns fly
	# out and leave brambles, he rolls over who stays at his side, and from half his HP on he calls his boars
	Game.go("arena", "start", "bramblebeast")
	await wait_for("arena.gd", 900)
	var bb: Bramblebeast = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var stand_off := func(his: Vector2, off: Vector2) -> void:
		for b in get_tree().get_nodes_in_group("thorns"):
			b.free()
		bb.state = "none"
		bb._rest(100000)
		bb.again = {"stampede": Game.now() + 1000000, "quills": Game.now() + 1000000, "wallow": Game.now() + 1000000, "squeal": Game.now() + 1000000}
		bb.position = his
		bb.aim = Actor.dir8(off)
		bb.dir = bb.aim
		hero.position = his + off
		hero.toss_from = -Hero.TOSS_MS
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var hurt := func(of: String) -> int:
		return 1000 - roundi(bb.damage * float(Bramblebeast.HARM[of]))
	bb.rest_ms = 100000
	stand_off.call(Vector2(90, 170), Vector2(60, 4))
	bb._next(hero)
	await until(func(): return bb.state == "tosses" and bb.struck)
	check(bb.attack == "gore" and hero.hp == hurt.call("gore"), "he gores who is near (%s, %d)" % [bb.attack, 1000 - hero.hp])
	check(get_tree().get_nodes_in_group("thorns").size() > 15, "all the ground before him is torn up (%d)" % get_tree().get_nodes_in_group("thorns").size())
	var landed := hero.position
	var high := 0.0
	while Game.now() < hero.toss_from + Hero.TOSS_MS or hero.sprite.position.y < 0.0:
		await frames(1)
		high = minf(high, hero.sprite.position.y)
	check(high < -30.0 and hero.position.x - landed.x > 60.0 and hero.sprite.position.y == 0.0, "Lio flies up and comes down a long way off (%d px high, %d px off)" % [-high, hero.position.x - landed.x])
	stand_off.call(Vector2(64, 236), Vector2(96, 4))
	bb.again["stampede"] = 0
	bb._stampede(hero)
	await until(func(): return bb.state == "wheel")
	check(hero.hp == hurt.call("stampede") and bb.position.x > 150 and not bb.crashes, "he charges who is far, runs him down and past him %s" % bb.position)
	var there := bb.position
	await until(func(): return bb.state in ["halt", "daze"])
	check(bb.position.distance_to(there) > 24.0 and bb.runs == Bramblebeast.RUNS[0] - 1, "then he wheels round and charges again %s" % bb.position)
	stand_off.call(Vector2(233, 270), Vector2(0, -90))
	bb._stampede(hero)
	hero.position.x -= 70
	await until(func(): return bb.state in ["halt", "daze"])
	check(bb.state == "daze" and bb.crashes and hero.hp == 1000 and bb.position.y > 200.0, "into the column he crashes, and is dazed %s" % bb.position)
	stand_off.call(Vector2(120, 150), Vector2(60, 0))
	bb._hunch(hero)
	check(bb.rays.filter(func(m): return m.visible).size() == Bramblebeast.RAYS[0] and bb.rays[0].holds(hero.position) and bb.rays[0].holds(hero.position + Vector2(0, 9)), "broad strips show where his thorns will fly, one of them over Lio")
	await until(func(): return hero.hp < 1000)
	check(bb.attack == "quills" and hero.hp == hurt.call("quills"), "his thorns fly out all round him (%d)" % (1000 - hero.hp))
	await until(func(): return bb.state == "again")
	check(not bb.rays[0].holds(hero.position) and bb.rays[0].holds(bb.position + Vector2.from_angle(PI / Bramblebeast.RAYS[0]) * Vector2(1, Boss.Marker.FLAT_RING) * 90.0), "then others, between the first")
	await until(func(): return bb.state == "rest")
	await frames(30)
	var grown: Array = get_tree().get_nodes_in_group("thorns")
	hero.position = grown[0].position
	hero.safe_until = 0
	hero.hp = 1000
	await frames(3)
	check(grown.size() > 12 and hero.hp == 1000 - roundi(bb.damage * Bramblebeast.PRICK), "brambles come up where they have flown, and prick (%d, %d)" % [grown.size(), 1000 - hero.hp])
	await until(func(): return get_tree().get_nodes_in_group("thorns").is_empty(), 300)
	check(get_tree().get_nodes_in_group("thorns").is_empty(), "and wither")
	stand_off.call(Vector2(120, 170), Vector2(0, 22))
	bb._begin("wallow", hero)
	await until(func(): return bb.state == "strike" and bb.struck)
	var rolled: bool = hero.hp == hurt.call("wallow")
	await until(func(): return bb.state == "spread")
	hero.position = bb.position + Vector2(0, 22)
	hero.kb_px = 0
	hero.safe_until = 0
	hero.hp = 1000
	var inside: bool = not bb.marker.holds(bb.position + Vector2(60, 0)) and bb.marker.holds(bb.position + Vector2(100, 0))
	await until(func(): return bb.state == "rest")
	check(rolled and inside and hero.hp == 1000, "he rolls over who stays at his side, then the thorns come up further out, and it is safe inside")
	stand_off.call(Vector2(120, 150), Vector2(0, 80))
	bb.take_hit(bb.max_hp / 2, hero.position, {"hitstop_ms": 0}, 0)
	bb._next(hero)
	await until(func(): return bb.pack.size() > 0)
	check(bb.roused and bb.attack == "squeal" and bb.pack.size() == Bramblebeast.BOARS[1] and bb.pack.all(func(w): return w.kind == "thorn-boar" and level().camera.bounds.grow(-4).has_point(w.position)), "at half his HP he calls the herd (%d)" % bb.pack.size())
	hero.position = Vector2(120, bb.pack[3].position.y)
	hero.hp = 1000
	hero.safe_until = 0
	var came: float = bb.pack[2].position.x
	await until(func(): return hero.hp < 1000, 240)
	check(hero.hp == hurt.call("herd") or hero.hp == 1000 - 2 * roundi(bb.damage * float(Bramblebeast.HARM["herd"])), "who stands in a boar's way is run down (%d)" % (1000 - hero.hp))
	await until(func(): return bb.pack[2].position.x > came + 300.0, 300)
	check(bb.pack[2].position.x > came + 300.0, "they run right across, from wall to wall (%d px)" % (bb.pack[2].position.x - came))
	var boar: Foe = bb.pack[2]
	await until(func(): return boar.goes_at >= 0, 400)
	boar.take_hit(1, hero.position, {"hitstop_ms": 0}, 300)
	check(boar.goes_at < 0 and not boar.lane.visible, "a blow stops one")
	bb.take_hit(9999, hero.position, {"hitstop_ms": 0}, 0)
	await until(func(): return bb.freed != null, 600)
	check(bb.freed != null and bb.freed.entry["name"] == "Truffle" and bb.freed.facing in ["left", "right"] and bb.pack.all(func(w): return not is_instance_valid(w) or w.dead),
		"the brambles burn away, and Truffle stands there, his curly tail to be seen; the boars go with him")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(await wait_for("overworld.gd", 900), "and the hills are free")


func mirror() -> void:
	# the Mirror Knight: water runs out over the floor; his reflection cuts with him; he comes up through Lio's; he is in all the mirrors
	# and out of each comes a lunge; light goes from one to the next; his shield throws blows back; and Lio's reflection does what he did
	Game.go("arena", "start", "mirror-knight")
	await wait_for("arena.gd", 900)
	var mk: MirrorKnight = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	await until(func(): return mk.state == "flood")
	await until(func(): return mk.state == "rest", 200)
	check(mk.pool.material.get_shader_parameter("radius") > 260.0 and mk.pool.shown.size() == 2 and mk.pool.shown.all(func(one): return one[2].visible),
		"still water runs out over the floor, and he and Lio are seen in it")
	var opposite := func(his: Vector2, off: Vector2) -> void:
		mk.state = "none"
		mk._rest(100000)
		for k in mk.again:
			mk.again[k] = never
		mk.position = his
		mk.aim = Actor.dir8(off)
		mk.dir = mk.aim
		hero.position = his + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var takes := func(of: String) -> int:
		return 1000 - mk.harm_of(of)
	opposite.call(Vector2(90, 170), Vector2(44, 6))
	mk._next(hero)
	var twin := mk.twin
	check(mk.attack == "slash" and twin != null and (twin.position - hero.position).normalized().dot((hero.position - mk.goal).normalized()) > 0.9 and twin.facing == 4,
		"his reflection comes up on Lio's other side")
	await until(func(): return mk.marker.landed_at >= 0)
	check(hero.hp == takes.call("slash") and twin.marker.landed_at >= 0, "both cut at once, and hurt him once (%d)" % (1000 - hero.hp))
	await until(func(): return mk.state == "through")
	full = mk.hp
	twin.take_hit(20, hero.position, blow)
	hero.position = mk.goal + Vector2(-30, 0)
	hero.safe_until = 0
	hero.hp = 1000
	check(mk.hp == full - 20 and mk.twin.dead and not get_tree().get_nodes_in_group("foe").has(twin), "one blow breaks it, and he feels it")
	await until(func(): return mk.anim == "back" and mk.marker.landed_at >= 0)
	check(mk.anim == "back" and hero.hp == 1000, "the second cut is his alone, and behind him it is safe")
	await until(func(): return mk.state == "rest")
	check(mk.state == "rest", "then he stands open")
	opposite.call(Vector2(60, 100), Vector2(80, 80))
	mk._salute()
	await until(func(): return mk.state == "under")
	await until(func(): return mk.pool.hides == hero)
	await frames(2)
	hero.touch_move = Vector2(1, 0.4)
	await frames(20)
	hero.touch_move = Vector2.ZERO
	check(mk.away and not mk.is_in_group("foe") and mk.pool.under == mk and mk.position.distance_to(hero.position) < 4.0 and mk.marker.position.distance_to(hero.position) < 4.0,
		"he sinks into the floor, and it is he who goes with Lio's feet down there")
	await until(func(): return mk.state == "lock")
	await until(func(): return mk.struck)
	check(not mk.away and hero.hp == takes.call("under") and mk.position.distance_to(mk.marker.position) < 3.0, "he breaks up through the floor right there (%d)" % (1000 - hero.hp))
	opposite.call(Vector2(60, 100), Vector2(80, 80))
	mk._salute()
	await until(func(): return mk.state == "lock")
	hero.touch_move = Vector2(-1, 0)
	await until(func(): return mk.struck)
	hero.touch_move = Vector2.ZERO
	check(hero.hp == 1000, "who walks out of the ring as it stops is safe")
	opposite.call(Vector2(120, 110), Vector2(0, 80))
	mk._calls("hall")
	await until(func(): return mk.state == "inside")
	var panes := mk.panes()
	check(mk.away and panes.size() == 3 and panes.filter(func(q): return q.golden).size() == 1 and panes.all(func(q): return q.holds),
		"three mirrors rise, he is in all of them, and one is golden")
	await until(func(): return mk.aims.size() > 0)
	var line: Mirrors.Lunge = mk.aims[0][1]
	await until(func(): return hero.hp < 1000)
	check(hero.hp == takes.call("hall") and line.struck and get_tree().get_nodes_in_group("doubles").size() == 1, "out of one comes a lunge along its red line (%d)" % (1000 - hero.hp))
	full = mk.hp
	hero.position = Vector2(40, 230)
	var last := panes.filter(func(q): return is_instance_valid(q) and not q.golden)
	last[0].take_hit(10, hero.position, blow)
	check(mk.hp == full - 10 and mk.state == "inside", "the others can be broken before theirs comes")
	var gold: Mirrors.Pane = panes.filter(func(q): return is_instance_valid(q) and q.golden)[0]
	gold.take_hit(10, hero.position, blow)
	check(mk.state == "thrown" and not mk.away and mk.hp == full - 40 and mk.aims.is_empty(), "the golden one broken, he falls out of it")
	await frames(3)
	check(mk.panes().is_empty(), "and the rest go to pieces")
	opposite.call(Vector2(120, 110), Vector2(0, 80))
	mk._calls("hall")
	await until(func(): return mk.state == "lunge", 400)
	check(mk.state == "lunge" and not mk.away and mk.panes().is_empty(), "else he comes last, himself")
	opposite.call(Vector2(100, 90), Vector2(20, 110))
	mk._calls("ray")
	await until(func(): return mk.state == "ray", 300)
	var by := mk.ray.way
	await until(func(): return hero.hp < 1000, 20)
	check(by.size() == 5 and range(1, 4).all(func(i): return mk.panes().any(func(q): return q.position.distance_to(by[i]) < 5.0)) and hero.hp == takes.call("ray"), "light goes from his shield to all three, and through where Lio stood (%d)" % (1000 - hero.hp))
	opposite.call(Vector2(120, 170), Vector2(30, 0))
	mk._raise(hero)
	await frames(30)
	full = mk.hp
	mk.take_hit(100, hero.position, blow, 0)
	var front := full - mk.hp
	await until(func(): return hero.hp < 1000, 40)
	check(front == 10 and hero.hp == takes.call("guard"), "his mirror stops nearly all from the front, and throws it back (%d, %d)" % [front, 1000 - hero.hp])
	mk.take_hit(100, mk.position + Vector2(-40, 0), blow, 0)
	check(full - mk.hp == 110, "nothing from behind")
	opposite.call(Vector2(90, 120), Vector2(50, 70))
	mk.hp = mk.max_hp / 2
	mk._next(hero)
	check(mk.roused and mk.state == "point" and mk.pool.cracked >= 0, "at half his HP the smile cracks, and the floor")
	await until(func(): return is_instance_valid(mk.echo))
	var began := Game.now()
	var stood := hero.position
	hero.touch_move = Vector2(-1, 0.2)
	await frames(50)
	check(mk.echo.position.distance_to(stood) < 4.0 and hero.position.x < stood.x - 40.0, "Lio's own reflection climbs out where he stood")
	hero.touch_move = Vector2.ZERO
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == takes.call("echo") and Game.now() - began > Mirrors.Echo.LAG, "it goes the way he went, a moment later, and hurts him where it finds him")
	mk.state = "none"
	mk._rest(100000)
	hero.safe_until = Game.now() + 5000
	await until(func(): return Game.now() >= hero.hurt_until, 60)                                    # (it has just knocked him back)
	hero.position = Vector2(80, 200)
	hero.dir = 0
	await until(func(): return mk.echo.position.distance_to(hero.position) < 2.0, 200)
	mk.position = hero.position + Vector2(24, 0)
	var felt := [0]
	mk.hp_changed.connect(func(): felt[0] += 1)
	hero.touch_attack = true
	await until(func(): return felt[0] == 1, 60)
	hero.touch_attack = false
	hero.position = Vector2(60, 110)
	await until(func(): return felt[0] == 2, 120)
	check(felt[0] == 2, "and its blade cuts whoever is there: the knight, too")
	mk.echo.breaks()
	opposite.call(Vector2(90, 170), Vector2(44, 6))
	await frames(2)
	mk._draw_blade(hero)
	check(mk.more == 3 and mk._whole(mk.twin), "from then on it is three cuts")
	var pool := mk.pool
	mk.twin.take_hit(9999, hero.position, blow)
	await until(func(): return mk.sparks != null, 600)
	check(mk.sparks != null and mk.freed == null and not mk.shadow.visible, "he goes to pieces, nobody is left standing there, and the sparks go to Lio")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(pool.whole and get_tree().get_nodes_in_group("glass").is_empty(), "the pool is whole again, and only Lio is in it")
	check(await wait_for("overworld.gd", 900), "and it is still")


func pip() -> void:
	# Shadowed Pip: he blows out the day; in a candle's light nothing bites, once, and a blow lights it again; his games: Pat-a-cake,
	# Shadow Puppets, Under the Bed, Hide-and-Seek, Boo!, Fwooo; and from half his HP on his toy guard's shadow, as big as a house
	Game.go("arena", "start", "pip")
	await wait_for("arena.gd", 900)
	var sp: ShadowedPip = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	await until(func(): return sp.state == "blow")
	var night := sp.night
	var day := not night.at(sp.position)
	await until(func(): return sp.state == "rest", 200)
	await frames(60)
	check(day and night.at(hero.position) and night.at(Vector2(-190, 40)) and night.at(Vector2(430, 200)) and night.candles.size() == ShadowedPip.CANDLES.size() and night.candles.all(func(c): return c.lit)
		and night.light_at(night.candles[0].position + Vector2(20, 0)) == night.candles[0] and night.light_at(Vector2(120, 60)) == null, "he blows out the day, from one side of the picture to the other, and six candles are left")
	var faces := func(his: Vector2, off: Vector2) -> void:
		sp.state = "none"
		sp._rest(100000)
		for k in sp.again:
			sp.again[k] = never
		sp.basks = 0.0
		sp.spared_until = 0
		sp.position = his
		sp.aim = Actor.dir8(off)
		sp.dir = sp.aim
		hero.position = his + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var bit := func(of: String) -> int:
		return 1000 - sp.harm_of(of)
	sp.upright = true
	faces.call(Vector2(90, 70), Vector2(30, 60))
	sp._windup(hero)
	check(sp.hands.size() == 2 and sp.hands.all(func(h): return absf(h.position.x - hero.position.x) > 30.0 and h.position.y == hero.position.y), "Pat-a-cake: a big hand comes up on either side of Lio")
	await until(func(): return sp.marker.landed_at >= 0)
	check(hero.hp == bit.call("pat"), "they clap (%d)" % (1000 - hero.hp))
	await until(func(): return sp.state == "again")
	hero.safe_until = 0
	hero.hp = 1000
	hero.position = sp.goal + Vector2(34, 0)
	await until(func(): return sp.marker.landed_at >= 0)
	check(sp.upright and hero.hp == 1000, "the next two come from above and below: a step aside, and he is safe")
	hero.safe_until = Game.now() + 100000
	var claps := [2]                                   # (so many he has seen; till Pip lets his arms sink)
	var landed := [true]
	await until(func():
		if sp.marker.landed_at >= 0 and not landed[0]:
			claps[0] += 1
		landed[0] = sp.marker.landed_at >= 0
		return sp.state == "rest", 600)
	check(claps[0] == 5 and not sp.twin.visible, "five claps in a row (%d)" % claps[0])
	faces.call(Vector2(120, 100), Vector2(30, 20))
	sp._makes_room(hero, "lamp")
	check(sp.state == "flits", "his shadows need a floor to lie on: Lio stands too near, and off he leaps")
	await until(func(): return sp.state == "lamp", 200)
	check(sp.position.distance_to(hero.position) > 100.0 and sp.open(sp.position) and sp.sprite.position.y == 0.0, "to %.0f px from him" % sp.position.distance_to(hero.position))
	var candle: Bedtime.Candle = night.candles[0]
	var by_it := candle.position + Vector2(15, 3)
	faces.call(Vector2(120, 90), by_it - Vector2(120, 90))
	sp._took("puppet")
	sp.more = 1
	sp._enter("lamp")
	await until(func(): return sp.state == "gape")
	check(sp.puppet.visible and sp.puppet.what == "wolf" and night.beam > 100.0 and sp.marker.position.distance_to(hero.position) < 2.0, "Shadow Puppets: a light falls, and a wolf's shadow gapes where he stands")
	await until(func(): return sp.marker.landed_at >= 0)
	check(hero.hp == 1000 and not candle.lit and night.light_at(hero.position) == null, "it snaps, but he is in the candlelight: the candle takes it for him, and goes out")
	await until(func(): return candle.is_in_group("foe"), 200)
	faces.call(candle.position + Vector2(28, 8), by_it - candle.position - Vector2(28, 8))
	full = sp.hp
	hero.touch_attack = true
	await until(func(): return sp.hp < full, 60)
	hero.touch_attack = false
	check(sp.hp < full, "beside a dark candle he still aims at the boss")
	sp.position = Vector2(180, 80)
	candle.goes_out()
	await until(func(): return candle.is_in_group("foe"), 200)
	hero.position = by_it
	hero.touch_attack = true
	await until(func(): return candle.lit, 60)
	hero.touch_attack = false
	check(candle.lit and not candle.is_in_group("foe") and night.light_at(hero.position) == candle, "a blow lights it again")
	faces.call(candle.position + Vector2(10, 0), Vector2(30, 40))
	full = sp.hp
	sp.take_hit(20, hero.position, blow)
	check(full - sp.hp == 30, "in that light a blow hurts the dark half as much again")
	faces.call(Vector2(180, 80), Vector2(-60, 70))
	sp._took("puppet")
	sp.shows_bird = true
	sp._enter("lamp")
	await until(func(): return sp.state == "flies", 200)
	var stands := hero.hp == 1000
	await until(func(): return hero.hp < 1000, 120)
	check(stands and sp.puppet.what == "bird" and hero.hp == bit.call("puppet"), "a bird's shadow flies through the whole room, and through him (%d)" % (1000 - hero.hp))
	faces.call(Vector2(120, 80), Vector2(-20, 60))
	sp._took("under")
	sp.more = 5
	sp._enter("kneel")
	await until(func(): return sp.more < 5, 200)
	hero.touch_move = Vector2(1, 0.1)
	await frames(60)
	hero.touch_move = Vector2.ZERO
	check(hero.hp == 1000 and sp.more < 4, "Under the Bed: hands come up where he was, and don't catch who keeps moving")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == bit.call("under") and sp.state == "reach" and sp.velocity == Vector2.ZERO, "they catch who stands still, and Pip can't get away meanwhile (%d)" % (1000 - hero.hp))
	faces.call(Vector2(120, 110), Vector2(0, 90))
	sp._took("hide")
	sp.aim = 2
	sp._enter("hush")
	await until(func(): return sp.state == "shuffle", 200)
	full = sp.hp
	sp.take_hit(50, hero.position, blow)
	check(sp.hp == full and sp.heaps.size() == 3, "Hide-and-Seek: four blankets run about, and no blow finds them")
	await until(func(): return sp.state == "hidden", 200)
	var dark := sp.heaps.filter(func(q): return sp.night.light_at(q.position + Vector2(0, 14)) == null)
	var empty: Bedtime.Heap = (dark + sp.heaps)[0]     # (beside a candle, that would take it for him)
	hero.position = empty.position + Vector2(0, 14)
	empty.take_hit(10, hero.position, blow)
	await until(func(): return empty.struck, 60)
	check(hero.hp == bit.call("hide") and sp.hp == full and sp.state == "hidden", "the wrong one leaps up: BOO! (%d)" % (1000 - hero.hp))
	sp.take_hit(10, hero.position, blow)
	check(sp.state == "found" and sp.hp == full - 20, "the one with toes is he: found, he sees stars, and that blow does twice as much")
	await frames(2)
	check(get_tree().get_nodes_in_group("heaps").is_empty(), "and the empty ones are gone")
	faces.call(Vector2(120, 110), Vector2(0, 90))
	sp._took("hide")
	sp.aim = 2
	sp._enter("hush")
	hero.safe_until = Game.now() + 100000
	await until(func(): return sp.state == "hidden", 300)
	var empties := sp.heaps.duplicate()
	await until(func(): return not is_instance_valid(empties[1]) or empties[1].jumped >= 0, 300)
	check(sp.state == "hidden" and (not is_instance_valid(empties[0]) or empties[0].struck), "the empty ones can't lie still for long: one after another jumps up by itself")
	await until(func(): return sp.state == "squash", 600)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return sp.state == "roar", 100)
	check(hero.hp == bit.call("boo") and sp.position.distance_to(sp.marker.position) < 20.0, "nobody has found him: he leaps up right beside Lio (%d)" % (1000 - hero.hp))
	candle = night.candles[2]
	candle.burns()
	faces.call(candle.position + Vector2(0, -80), Vector2(0, 70))
	sp._took("blow")
	sp._breathes("blow")
	await until(func(): return sp.struck, 200)
	var stood := hero.position
	await frames(24)
	check(not candle.lit and hero.position.distance_to(stood) > 25.0 and hero.hp == 1000, "Fwooo: the candle before him goes out, and Lio is blown off, unhurt")
	for c in night.candles:
		c.burns()
	faces.call(Vector2(90, 110), Vector2(50, 70))
	sp.hp = sp.max_hp / 2
	sp._next(hero)
	await until(func(): return sp.struck, 200)
	await frames(60)
	check(sp.roused and night.candles.all(func(c): return not c.lit) and night.deep == 1.0 and sp.eyes.pairs.any(func(p): return p[2] >= 0), "at half his HP every light goes out, and there are eyes in the dark")
	faces.call(Vector2(120, 80), Vector2(20, 90))
	hero.safe_until = Game.now() + 100000
	sp.hands = []                                      # (those of the clap he was at are still going back)
	sp._windup(hero)
	check(sp.more == 6 and sp.hands.size() == 4 and sp.twin.visible and (sp.twin.line.x == 0.0) != (sp.marker.line.x == 0.0) and not sp.twin.holds(hero.position), "then it is seven claps, and two more hands clap beside him, the other way round")
	faces.call(Vector2(90, 90), Vector2(50, 90))
	sp._took("guard")
	sp.strokes = ["sweep", "thrust", "stomp"]
	sp._enter("hoist")
	var strokes := []
	for what in ["sweep", "thrust", "stomp"]:
		await until(func(): return sp.stroke == what and sp.state == "strikes" and sp.struck, 200)
		strokes.append(1000 - hero.hp)
		hero.hp = 1000
		hero.safe_until = 0
	check(strokes == [sp.harm_of("guard"), sp.harm_of("guard"), sp.harm_of("guard")], "his toy guard's shadow, as big as a house: sword, sword and boot (%s)" % [strokes])
	faces.call(Vector2(100, 150), Vector2(6, 20))
	sp._windup(hero)
	await frames(10)
	sp.take_hit(9999, hero.position, blow)
	await until(func(): return is_instance_valid(sp.freed), 600)
	check(sp.freed != null, "the blanket burns, and there is a small boy with his toy")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	await until(func(): return night.candles.all(func(c): return c.lit), 100)
	check(night.candles.all(func(c): return c.lit) and not night.at(hero.position) and get_tree().get_nodes_in_group("bedtime").is_empty(), "it is day again from where he fell, all the candles burn, and nothing of his games is left")
	check(await wait_for("overworld.gd", 900), "and they go")


func caravan() -> void:
	# The Lost Caravan: fog, and two lights in it; its hands take a light from Lio, and a blow on the wagon shakes it out again; its load,
	# which a blow bats back; All of It!, Through the Fog and Circle the Wagons, and what costs it a wheel
	Game.go("arena", "start", "caravan")
	await wait_for("arena.gd", 900)
	var lc: LostCaravan = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	await until(func(): return lc.state == "lurks" and lc.state_at >= 0)
	await frames(30)
	check(lc.fog.eyes == 2 and not lc.here() and not lc.is_in_group("foe"), "fog, and two lights in it")
	await until(func(): return lc.state == "calls", 400)
	check(lc.here() and lc.is_in_group("foe") and lc.fog.reach > 10.0 and hero.hp == 1000, "in rolls the Lost Caravan, and nothing pulls it")
	var rolls := func(its: Vector2, off: Vector2) -> void:
		lc._let_go()
		for left in get_tree().get_nodes_in_group("fogbound"):
			left.queue_free()
		lc.state = "none"
		lc._rest(100000)
		for k in lc.again:
			lc.again[k] = never
		lc.plain = true
		lc.position = its
		lc.aim = Actor.dir8(off)
		lc.dir = lc.aim
		lc.trail = PackedVector2Array()
		hero.position = its + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var cost := func(of: String) -> int:
		return 1000 - lc.harm_of(of)
	lc.loot = []
	rolls.call(Vector2(120, 110), Vector2(8, 80))
	lc._windup(hero)
	await until(func(): return lc.arms.any(func(a): return a.has > 0), 200)
	check(hero.hp == cost.call("reach") and lc.arms.size() == 2, "Mine!: two arms, one straight, one round; a hand has him (%d)" % (1000 - hero.hp))
	await until(func(): return lc.state == "rest", 300)
	check(lc.loot.size() == 1 and get_tree().get_nodes_in_group("fogbound").is_empty(), "the light that it took from him shines through its canvas")
	full = lc.hp
	hero.hp = 500
	hero.position = lc.position + Vector2(0, 34)
	lc.take_hit(20, hero.position, blow)
	check(lc.hp == full - 20 and lc.loot.is_empty(), "a blow shakes it out")
	hero.position = get_tree().get_nodes_in_group("fogbound").filter(func(n): return n is Fogbound.Light)[0].goal
	hero.safe_until = Game.now() + 5000
	await until(func(): return hero.hp > 500, 200)
	check(hero.hp == 500 + maxi(1, roundi(lc.harm_of("reach") * 0.6)), "and he picks it up (+%d)" % (hero.hp - 500))
	rolls.call(Vector2(120, 110), Vector2(8, 80))
	lc._windup(hero)
	await until(func(): return lc.arms.any(func(a): return a.has > 0), 200)
	full = lc.hp
	for a in lc.arms:
		if a.has:
			a.take_hit(15, hero.position, blow)
	check(lc.hp == full - 15 and lc.arms.all(func(a): return a.has == 0), "a blow on the arm: it lets go of it")
	await until(func(): return lc.state == "rest", 300)
	check(lc.loot.is_empty(), "and has nothing")
	rolls.call(Vector2(90, 100), Vector2(20, 110))
	lc._took("throw")
	lc._enter("rummages")
	await until(func(): return lc._cargo().size() == 3, 400)
	check(hero.hp == cost.call("throw"), "Lost Cargo: a crate, a barrel and a sack, and the first one comes down on him (%d)" % (1000 - hero.hp))
	var crashes := lc.get_parent().get_children().filter(func(n): return n is Fogbound.Crash)
	check(crashes.size() == 3 and lc._cargo().all(func(p): return p.sprite.frame_coords.x in [0, 7, 8]), "each of them goes to pieces where it hits the ground")
	await until(func(): return lc.state == "rest", 200)
	var piece: Fogbound.Piece = lc._cargo()[0]
	piece.position = Vector2(100, 170)
	rolls.call(Vector2(90, 100), Vector2(12, 92))
	piece = Fogbound.Piece.new()
	piece.him = lc
	piece.from = Vector2(100, 160)
	piece.goal = Vector2(100, 160)
	piece.takes = 1.0
	hero.position = Vector2(200, 260)
	lc.get_parent().add_child(piece)
	await until(func(): return piece.lies(), 60)
	full = lc.hp
	piece.take_hit(10, Vector2(101, 178), blow)
	await until(func(): return lc.hp < full, 90)
	check(full - lc.hp == roundi(lc.max_hp * 0.03), "a blow bats a wreck back into the wagon (%d)" % (full - lc.hp))
	var lays := func(at: Vector2) -> Fogbound.Piece:
		var q := Fogbound.Piece.new()
		q.him = lc
		q.from = at
		q.goal = at
		q.takes = 1.0
		lc.get_parent().add_child(q)
		return q
	rolls.call(Vector2(90, 100), Vector2(12, 92))
	await frames(2)
	var wreck: Fogbound.Piece = lays.call(Vector2(Stage.LEFT + 30, 230))
	await until(func(): return wreck.lies(), 60)
	wreck.take_hit(10, Vector2(Stage.LEFT + 60, 230), blow)
	await until(func(): return lc._cargo().is_empty() and get_tree().get_nodes_in_group("cargo").is_empty(), 60)
	check(not is_instance_valid(wreck), "against the wall nothing is left of one")
	rolls.call(Vector2(70, 110), Vector2(130, 150))
	await frames(2)
	for at in [Vector2(120, 120), Vector2(150, 200), Vector2(100, 230)]:
		lays.call(at)
	await until(func(): return lc._cargo().size() == 3, 60)
	lc._took("gather")
	lc._maps()
	lc._enter("digs")
	await until(func(): return lc.state == "skids", 400)
	check(lc._cargo().is_empty() and lc.fetches.size() == 3, "All of It!: it drives from piece to piece, and has them all")
	rolls.call(Vector2(70, 110), Vector2(130, 150))
	await frames(2)
	for at in [Vector2(120, 120), Vector2(150, 200)]:
		lays.call(at)
	await until(func(): return lc._cargo().size() == 2, 60)
	lc._took("gather")
	lc._maps()
	lc._enter("digs")
	await until(func(): return lc.state == "drives", 100)
	lc.fetches[-1][0].goes()
	await until(func(): return lc.state == "dazed", 300)
	check(is_instance_valid(lc.wheel) and lc.dir in [0, 1, 2], "the last one is gone: it brakes, and off comes a wheel")
	await until(func(): return not lc.arms.is_empty(), 300)
	await until(func(): return lc.state == "rest", 200)
	await frames(2)
	check(not is_instance_valid(lc.wheel), "a hand fetches the wheel")
	rolls.call(Vector2(120, 110), Vector2(10, 100))
	lc._took("fog")
	lc.more = 2
	lc._leaves()
	lc._enter("digs")
	await until(func(): return lc.state == "lurks", 300)
	check(not lc.here() and not lc.is_in_group("foe") and not lc.road.landed_at >= 0, "Through the Fog: out it goes, and nobody can strike it there")
	hero.position = Vector2(120, 250)
	hero.safe_until = 0
	hero.kb_px = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 300)
	check(hero.hp == cost.call("fog"), "its lanterns show its way, and there it comes (%d)" % (1000 - hero.hp))
	await until(func(): return lc.state == "lurks", 300)
	var column: Vector2 = lc._columns()[0].get_center()
	hero.position = Vector2(200, 260)
	lc.more = 0
	lc.position = Vector2(Stage.LEFT - LostCaravan.OUTSIDE, column.y)
	lc.road.mark(PackedVector2Array([lc.position, Vector2(154, column.y)]), LostCaravan.LANE)
	lc.state_at = Game.now() - int(lc._long("lurks") * 0.6)
	await until(func(): return lc.state == "dazed", 300)
	check(lc.state == "dazed" and is_instance_valid(lc.wheel) and lc.here(), "a column in its way costs it a wheel, too")
	full = lc.hp
	lc.take_hit(30, hero.position, blow)
	check(lc.hp == full - 30 and lc.state == "dazed", "there it stands")
	rolls.call(Vector2(120, 110), Vector2(0, 70))
	lc._took("circle")
	lc._enter("rears")
	await until(func(): return lc.state == "circles", 300)
	hero.position = lc.middle
	await frames(120)
	var train := lc.carts.filter(func(c): return is_instance_valid(c) and c.rides())
	check(train.size() == 4 and hero.hp == 1000 and lc.global_position.distance_to(hero.position) > 30.0, "Circle the Wagons: a train of carts round him, and in the middle nothing touches him")
	train[1].take_hit(5, hero.position, blow)
	check(not train[1].is_in_group("foe"), "one blow breaks a cart")
	await until(func(): return lc.state == "knots", 300)
	check(hero.hp == cost.call("reach"), "then all of them grab for the middle (%d)" % (1000 - hero.hp))
	await until(func(): return lc.state == "rest", 300)
	rolls.call(Vector2(120, 110), Vector2(0, 70))
	lc._took("circle")
	lc._enter("rears")
	await until(func(): return lc.state == "closes", 600)
	hero.position = lc.middle + Vector2(-54, 26)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return lc.state == "knots", 300)
	await frames(8)
	check(hero.hp == 1000, "who is out in time stays whole")
	await until(func(): return lc.state == "rest", 300)
	rolls.call(Vector2(120, 110), Vector2(0, 80))
	lc.hp = lc.max_hp / 2
	lc._next(hero)
	check(lc.roused and lc.state == "rears" and lc.attack == "circle", "at half its HP it wants all of it")
	await frames(90)
	check(lc.fog.reach > 19.0 and lc.fog.low > 0.9, "and the fog closes in")
	rolls.call(Vector2(100, 130), Vector2(8, 80))
	lc._windup(hero)
	check(lc.arms.size() == 3, "three arms now")
	await until(func(): return lc.state == "rest", 400)
	hero.hp = 500
	lc.loot = [7, 7, 7]
	hero.position = lc.position + Vector2(40, 40)
	lc.take_hit(99999, hero.position, blow)
	await until(func(): return hero.hp >= 521, 200)
	check(hero.hp == 521, "it falls, and all that it took flies back to him")
	await until(func(): return is_instance_valid(lc.freed), 600)
	check(lc.freed != null and lc.freed.texture.resource_path.ends_with("caravan-crew.png"), "the canvas burns, and there is the crew of the caravan")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	await until(func(): return lc.fog.gone(), 150)
	await frames(2)
	check(not lc.fog.visible and get_tree().get_nodes_in_group("fogbound").is_empty(), "the fog is gone, and nothing of it is left (%s)" % [get_tree().get_nodes_in_group("fogbound")])
	check(await wait_for("overworld.gd", 900), "and they go home")


func siren() -> void:
	# The Siren of Grey Water: the tide runs in, and up she comes on her rock. Her notes hang over rings, and a struck one goes back; her tail,
	# and the wave of it; her song draws him and three boats to the reef; the flag over her as she swims; the note that she holds; and from
	# half her HP on two drowned voices sing after her
	Game.go("arena", "start", "siren")
	await wait_for("arena.gd", 900)
	var sg: Siren = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	await until(func(): return sg.state == "laps", 300)
	await until(func(): return sg.tide.over_him(hero.position), 200)
	await frames(2)
	check(sg.fin.visible and sg.shade.seen and not sg.sprite.visible and not sg.is_in_group("foe") and hero.sprite.position.y == Sung.Tide.DEEP[0] and not hero.shadow.visible,
		"grey water runs in over the floor, and a white flag swims round in it")
	await until(func(): return sg.state == "rest", 400)
	check(sg.rock.up == 1.0 and sg.is_in_group("foe") and sg.position == Siren.SPOTS[0] and hero.hp == 1000, "up she comes, onto her black rock")
	var sits := func(off: Vector2) -> void:
		for left in get_tree().get_nodes_in_group("sung"):
			left.goes()
		sg.figure.ends()
		sg.state = "none"
		sg._rest(100000)
		for k in sg.again:
			sg.again[k] = never
		sg.plain = true
		sg.off = 0
		sg.position = Siren.SPOTS[0]
		sg.rock.up = 1.0
		sg.rock.global_position = sg.position
		sg.dir = 2
		sg.aim = 2
		hero.position = sg.position + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
	var left_him := func(of: String) -> int:
		return 1000 - sg.harm_of(of)
	var a_note := roundi(sg.max_hp * Siren.NOTE_HURTS)

	sits.call(Vector2(-6, 96))
	sg._refrain()
	await until(func(): return sg.sung_ == 4, 300)
	var notes := sg._notes()
	var rings: Array = notes.map(func(n): return n.goal)
	check(notes.size() == 12 and notes.all(func(n): return n.marker.visible and absi(n.due - n.born - sg.bar * Siren.BEAT[0]) < 40) and rings[0].distance_to(hero.position) < 1.0,
		"the Refrain: four strokes of the flag, three notes each over their rings, a bar before their water %s" % [rings])
	var apart_ := INF
	for i in rings.size():
		for j in i:
			apart_ = minf(apart_, Sung.far(rings[i], rings[j]))
	check(apart_ > 30.0 and Sung.far(rings[1], rings[2]) < 100.0 and absf((rings[1] - rings[0]).cross(rings[2] - rings[0])) < 60.0, "each stroke's three lie in a line, and no two rings on one another (%.0f px at the least)" % apart_)
	await until(func(): return hero.hp < 1000, 300)
	check(hero.hp == left_him.call("refrain"), "and in that order the water leaps, first where he stood (%d)" % (1000 - hero.hp))
	await until(func(): return sg.state == "takes", 300)
	check(sg._notes().is_empty() and sg.marker.visible and sg.marker.wide == Sung.Swell.HALF and sg.marker.holds(hero.position), "its last stroke is no note: she takes the flag in both hands, and a broad fan lies over the water")
	hero.position = sg.position + Vector2(0, 96)
	hero.hp = 1000
	hero.safe_until = 0
	hero.kb_px = 0
	await until(func(): return sg.state == "sweeps", 100)
	var waves := func() -> Array: return get_tree().get_nodes_in_group("sung").filter(func(n): return n is Sung.Swell)
	await until(func(): return waves.call().size() == 1, 20)
	var wave: Sung.Swell = waves.call()[0]
	check(wave.way == 2 and hero.hp == 1000, "round comes the flag, and a wave runs out before it, not at him yet")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("swell") and absf(wave.crest() - Sung.far(hero.position, sg.position)) < 30.0, "it takes him along as it gets there (%d)" % (1000 - hero.hp))
	await until(func(): return sg.state == "rest", 300)
	check(waves.call().size() <= 1, "and it is over")

	var strikes := func(off_: Vector2) -> int:         # her last stroke, with him there
		sits.call(Vector2(0, 96))
		sg._takes(hero)
		hero.position = sg.position + off_
		await until(func(): return sg.state == "rest", 200)
		await until(func(): return waves.call().is_empty(), 100)
		return 1000 - hero.hp
	check(await strikes.call(Vector2(30, 8)) == sg.harm_of("swell"), "who stands beside her rock gets the flag itself")
	check(await strikes.call(Vector2(94, 20)) == 0, "beside the fan he stays dry")
	sits.call(Vector2.ZERO)                            # (from her rock near the lower edge)
	sg.position = Siren.SPOTS[2]
	var pillar: Rect2 = sg._columns().filter(func(c): return c.get_center().x > 120.0 and c.get_center().y > 120.0)[0]
	hero.position = pillar.get_center() + sg.position.direction_to(pillar.get_center()) * 22.0
	sg._takes(hero)
	check(sg.marker.holds(hero.position) and sg.dry(hero.position), "and with a column between them")
	await until(func(): return sg.state == "rest", 200)
	await until(func(): return waves.call().is_empty(), 100)
	check(hero.hp == 1000, "behind it he stays dry, too")

	sits.call(Vector2(-6, 96))
	sg._refrain()
	full = sg.hp
	var struck_ := 0
	while struck_ < int(Siren.OFF_KEY[0]):
		await until(func(): return sg._notes().any(func(n): return n.is_in_group("foe")), 300)
		var note: Sung.Note = sg._notes().filter(func(n): return n.is_in_group("foe"))[0]
		if struck_ > 0:
			struck_ += 1
			note.take_hit(10, hero.position, blow)     # (it can hang so near her that a sword would meet her, too)
		else:
			hero.position = note.goal + Vector2(0, 13)
			hero.dir = 6
			hero._land(hero.moves["combo"][0])
			check(note.gold >= 0 and not note.marker.visible, "a sword meets a note: it turns gold, and nothing leaps there")
			await until(func(): return sg.hp < full, 60)
			struck_ = sg._notes().filter(func(n): return n.gold >= 0).size() + (full - sg.hp) / a_note         # (its arc may meet two)
			check((full - sg.hp) % a_note == 0 and sg.state == "sings", "back at her it hurts (%d), and she sings on" % (full - sg.hp))
	await until(func(): return sg.state == "dazed", 60)
	check(full - sg.hp == Siren.OFF_KEY[0] * a_note and sg.state == "dazed" and sg._notes().is_empty() and hero.hp == 1000, "five of them, and she is off-key: her tune breaks off")
	sg.take_hit(30, hero.position, blow)
	check(full - sg.hp == Siren.OFF_KEY[0] * a_note + 30, "there she sits")
	hero.position = sg.position + Vector2(-6, 40)
	hero.safe_until = 0
	await until(func(): return sg.state == "takes", 300)
	check(sg.state == "takes" and sg.marker.holds(hero.position) and hero.hp == 1000, "and as she comes to herself again she takes the flag in both hands,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("swell"), "and round it comes (%d)" % (1000 - hero.hp))
	await until(func(): return sg.state == "rest" and waves.call().is_empty(), 300)

	sits.call(Vector2(30, 14))
	sg.again["slap"] = 0
	sg._next(hero)
	check(sg.attack == "slap" and sg.marker.holds(hero.position), "who comes close gets her tail")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("slap"), "Tail Slap (%d)" % (1000 - hero.hp))
	sits.call(Vector2(30, 14))
	sg.again["slap"] = 0
	sg._next(hero)
	await until(func(): return sg.state == "slaps", 100)
	hero.position = sg.marker.position + Vector2(0, 32)
	var stood := hero.position
	await frames(30)
	check(hero.hp == 1000 and hero.position.distance_to(stood) > 15.0, "beside it he only gets the wave: it throws him back (%.0f px)" % hero.position.distance_to(stood))

	sits.call(Vector2(-6, 96))
	sg._refrain()
	await until(func(): return sg.sung_ == 4, 300)
	sg.again["slap"] = 0
	hero.position = sg.position + Vector2(30, 14)
	await until(func(): return sg.state == "slaps", 200)
	hero.position = sg.position + Vector2(170, 120)
	await until(func(): return sg.state != "slaps", 100)
	check(sg.state == "sings" and not sg._notes().is_empty() and sg.attack == "refrain", "in the middle of her song she uses her tail, and then takes it up again")
	await until(func(): return sg.state != "sings", 400)
	check(sg.state == "takes" and sg._notes().is_empty(), "to its last stroke")
	await until(func(): return sg.state == "rest" and waves.call().is_empty(), 300)

	sits.call(Vector2(0, 130))
	sg._took("lure")
	sg._beckons()
	await until(func(): return sg.state == "lures", 200)
	var teeth := get_tree().get_nodes_in_group("teeth")
	check(teeth.size() >= 12 and teeth.all(func(n): return Sung.far(n.position, sg.position) < Siren.REEF and n.picture.frame % 10 >= 5) and sg.marker.radius == Siren.REEF and hero.hp == 1000,
		"black rocks come up round hers (%d): so wide is the reef" % teeth.size())
	await frames(90)
	var drawn := 130.0 - (hero.position - sg.position).length()
	check(drawn > 35.0 and drawn < 70.0 and hero.hp == 1000, "her Siren Song draws him to the reef (%.0f px in a second and a half)" % drawn)
	var column: Rect2 = sg._columns().filter(func(c): return c.get_center().x > 120.0)[0]
	hero.position = column.get_center() + sg.position.direction_to(column.get_center()) * 25.0
	await frames(3)
	stood = hero.position
	await frames(40)
	check(hero.position.distance_to(stood) < 0.5 and sg.stave.to.distance_to(stood) > 20.0, "behind a column he doesn't hear it")
	await until(func(): return get_tree().get_nodes_in_group("boats").filter(func(b): return b.visible).size() == 3, 200)
	var boats := get_tree().get_nodes_in_group("boats")
	check(boats.size() == 3 and boats.all(func(b): return b.lit < 0) and is_equal_approx(sg.strong(), 1.0), "three fishing boats follow it, their lanterns dark")
	hero.position = boats[0].position + Vector2(0, 14)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(boats[0].lit >= 0 and is_equal_approx(sg.strong(), 0.7), "a blow lights one: her song is weaker,")
	var home: Vector2 = boats[0].home
	var got := boats[0].position.distance_to(home) as float
	hero.position = stood
	await until(func(): return not is_instance_valid(boats[0]), 300)
	check(not is_instance_valid(boats[0]) and got < 80.0 and sg.state == "lures", "and it sails home")
	for b in boats.slice(1):
		b.take_hit(5, hero.position, blow)
	check(sg.state == "dazed" and hero.hp == 1000, "without any boats there is no song")
	await frames(2)
	check(not is_instance_valid(sg.stave) and sg.marker.visible == false, "and nothing is left of it")
	await frames(40)
	check(get_tree().get_nodes_in_group("teeth").is_empty(), "and the reef is under the water again")

	sits.call(Vector2(0, 130))
	sg._took("lure")
	sg._beckons()
	await until(func(): return sg.state == "lures", 200)
	await until(func(): return get_tree().get_nodes_in_group("boats").any(func(b): return b.visible), 100)
	var wreck: Sung.Boat = get_tree().get_nodes_in_group("boats").filter(func(b): return b.visible)[0]
	wreck.position = sg.position + Vector2(83, 0)
	wreck.heading = PI
	await until(func():
		hero.position = sg.position + Vector2(112, 4)
		return sg.lost > 0, 100)
	check(sg.lost == 1 and sg.reef() == 94.0 and hero.hp == left_him.call("wreck") and sg.strong() > 1.1, "one that gets there goes to pieces, and they hit him, too (%d); the song is stronger, and the reef wider" % (1000 - hero.hp))
	hero.position = sg.position + Vector2(0, 66)
	hero.safe_until = 0
	hero.kb_px = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 100)
	await frames(20)
	check(hero.hp == left_him.call("reef") and Sung.far(hero.position, sg.position) > 100.0, "and so does he: on the reef he is hurt, and thrown back (%d)" % (1000 - hero.hp))

	sits.call(Vector2(10, 90))
	sg.again["dive"] = 0
	sg._next(hero)
	await until(func(): return sg.state == "swims", 100)
	check(not sg.sprite.visible and sg.rock.up == 0.0 and not sg.is_in_group("foe") and sg.fin.visible and sg.shade.seen, "Undertow: she is gone, and her rock with her; only the flag is left")
	await until(func(): return sg.state == "strikes", 200)
	check(sg.marker.holds(hero.position), "a ring under his feet")
	await until(func(): return hero.hp < 1000, 100)
	await frames(12)
	check(hero.hp == left_him.call("undertow") and hero.sprite.position.y < -8.0, "and up she comes, and throws him into the air (%d)" % (1000 - hero.hp))
	await until(func(): return sg.state == "strikes", 300)
	hero.position = sg.goal + Vector2(0, 30)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return sg.state == "bursts", 100)
	await frames(3)
	check(hero.hp == 1000 and sg.passes == 1, "who has left the ring stays dry")
	await until(func(): return sg.state in ["flies", "swims"], 100)
	check(sg.state == "flies", "twice, and then she sits again")
	await until(func(): return sg.state == "rest", 100)
	check(sg.position in Siren.SPOTS and sg.position != Siren.SPOTS[0] and sg.rock.global_position.distance_to(sg.position) < 1.0 and sg.is_in_group("foe"), "on another rock")

	sits.call(Vector2(10, 90))
	sg.again["dive"] = 0
	sg._next(hero)
	await until(func(): return sg.state == "swims", 100)
	await frames(20)
	full = sg.hp
	hero.position = sg.fin.position + Vector2(0, 13)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(sg.had and sg.state == "flies" and full - sg.hp > a_note, "a blow on the flag, and he has her (%d)" % (full - sg.hp))
	await until(func(): return sg.state == "dazed", 100)
	check(sg.state == "dazed" and sg.is_in_group("foe") and hero.hp == 1000, "she lies on a rock, out of breath")

	sits.call(Vector2(-20, 90))
	sg.again["hold"] = 0
	sg._next(hero)
	await until(func(): return sg.state == "holds", 100)
	var shapes: Array = sg.figure.beats
	stood = hero.position
	check(shapes.size() == 3 and sg.figure.loud(stood), "Hold the Note: the water takes its shape, and it is loud where he stands")
	await until(func(): return hero.hp < 1000, 150)
	check(hero.hp == left_him.call("hold"), "there it leaps (%d)" % (1000 - hero.hp))
	await until(func(): return sg.figure.i == 1, 60)
	hero.position = stood
	hero.safe_until = 0
	hero.kb_px = 0
	hero.hp = 1000
	var both := 0
	for y in range(40, 300, 7):
		for x in range(8, 236, 7):
			both += int(Sung.Figure.value(shapes[0], Vector2(x, y) - sg.position) > 0.0 and Sung.Figure.value(shapes[1], Vector2(x, y) - sg.position) > 0.0)
	await until(func(): return sg.figure.i == 2, 150)
	check(hero.hp == 1000 and both == 0, "the next time it is loud where it was still: now that place is safe")
	hero.position = sg.position + Vector2(34, 10)
	await until(func(): return sg.state == "dazed", 300)
	check(hero.hp == 1000 and sg.state == "dazed", "the last is loud everywhere but at her rock, and then she is out of breath")
	sits.call(Vector2(0, 110))
	sg.figure.sings([[70.0, 0.0, 0.0, 0.0, Sung.Figure.HOLE, 200]])
	sg._enter("holds")
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == left_him.call("hold"), "far from it he isn't spared")

	sits.call(Vector2(10, 90))
	sg.hp = sg.max_hp / 2
	sg._next(hero)
	check(sg.roused and sg.state == "calls", "at half her HP she calls,")
	await until(func(): return sg.state == "rest", 200)
	await until(func(): return sg.tide.water == Sung.Tide.DARK, 200)
	sg.state_at = never
	check(sg._voices().size() == 2 and sg._voices().all(func(v): return v.is_in_group("foe")) and Sung.Tide.DEEP[sg.tide.water] > Sung.Tide.DEEP[0], "the water is dark and high, and two of the drowned sing with her")
	var sung_before := sg.count
	sg._refrain()
	check(sg.tune.size() == 6 and sg._voices().all(func(v): return v.to_sing.size() == 3), "six strokes now, and the two of them sing after her, by turns")
	var still: Sung.Voice = sg._voices()[0]
	hero.position = still.position + Vector2(0, 13)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(sg._voices().size() == 1 and still.act == Sung.Voice.BURSTS, "one blow, and one of them is still")
	await until(func():
		hero.position = Vector2(120, 290)
		hero.hp = 1000
		return sg.state == "rest", 700)
	check(sg.count - sung_before == 21, "so there are three notes less (%d of 24)" % (sg.count - sung_before))

	sits.call(Vector2(14, 44))
	sg.passes = 0
	sg.again["dive"] = 0
	sg._next(hero)
	check(sg.passes == 3, "three times out of the deep now")
	sits.call(Vector2(14, 44))
	sg._refrain()
	await frames(50)
	sg.take_hit(99999, hero.position, blow)
	check(sg.dead and sg._notes().is_empty() and sg._voices().is_empty(), "she falls, and her song with her")
	await until(func(): return is_instance_valid(sg.freed), 600)
	check(sg.freed != null and sg.freed.entry["name"] == "Teacher Maris" and sg.rock.up == 0.0, "the shadow burns away on the water, and there is Teacher Maris")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	await until(func(): return sg.tide.water == Sung.Tide.CLEAR, 150)
	check(sg.tide.water == Sung.Tide.CLEAR and get_tree().get_nodes_in_group("sung").all(func(n): return n == sg.fin and not n.visible), "the water is clear, and nothing of her song is left")
	check(await wait_for("overworld.gd", 900), "and Saltmere has its teacher back")


func wyrm() -> void:
	# The Bog Wyrm: the floor dries and cracks, and out of it comes what the drained marsh has made of its last mud. What is dark is wet: keep off.
	# What is pale is dry: one blow, and it breaks. From above it strikes, and it shakes itself; under the floor it leaps, sews, or opens its mouth
	Game.go("arena", "start", "bog-wyrm")
	await wait_for("arena.gd", 900)
	var bw: BogWyrm = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(kind: Variant) -> Array:
		return bw.get_parent().get_children().filter(func(n): return is_instance_of(n, kind))
	await until(func(): return bw.state == "circles", 300)
	check(bw.marsh.visible and bw.marsh.shown == 4 and not bw.sprite.visible and not bw.is_in_group("foe"), "the floor dries and cracks into plates")
	await frames(60)
	check(things.call(Mire.Once).size() >= 4 and Mire.far(bw.position, hero.position) < 120.0, "and something goes round him under it")
	await until(func(): return bw.state == "roars", 400)
	check(bw.sprite.visible and bw.is_in_group("foe") and bw.position == BogWyrm.SPOT and hero.hp == 1000 and things.call(Mire.Words).size() == 1, "up it comes: GLRRRRBBBLLL")

	var stands := func(off: Vector2) -> void:
		for left in get_tree().get_nodes_in_group("mire"):
			left.goes()
		bw._unmarked()
		bw.held = null
		bw.cries = false
		bw.roused = false
		bw.left_ = 0
		bw.shaken = false
		bw.state = "none"
		bw.global_position = Vector2(120, 168)
		bw._rest(100000)
		bw.aim = Actor.dir8(off / BogWyrm.GROUND)
		bw.dir = bw.aim
		hero.visible = true
		hero.set_physics_process(true)
		hero.position = bw.position + off
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.kb_px = 0
		hero.hp = 1000
	var dives := func(move: String) -> void:
		bw.turn_i = BogWyrm.TURNS.find(move)
		bw._enter("dives")
	var left_him := func(of: String) -> int:
		return 1000 - bw.harm_of(of)
	var hits_it := func(at: Vector2, way: int) -> int:
		full = bw.hp
		hero.position = at
		hero.dir = way
		hero._land(hero.moves["combo"][0])
		return full - bw.hp
	var whole_coat := roundi(bw.max_hp * BogWyrm.WHOLE)

	stands.call(Vector2(0, 30))
	bw.left_ = 1
	bw._next(hero)
	check(bw.state == "rears" and bw.marker.visible and bw.marker.holds(hero.position), "Head First: who stands before it")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("snap"), "gets all of its head (%d)" % (1000 - hero.hp))
	await frames(16)
	check(bw.state == "snaps" and hits_it.call(bw.position + Vector2(24, 26), 4) > 0, "it is stuck to its eyes, and there a sword meets its head (%d)" % (full - bw.hp))
	stands.call(Vector2(0, 30))
	bw.left_ = 1
	bw._next(hero)
	hero.position += Vector2(50, 0)
	await until(func(): return bw.state == "snaps" and bw.struck, 100)
	await frames(6)
	check(hero.hp == 1000, "one step aside, and it bites the mud")
	var flung := things.call(Mire.Gob) as Array
	check(flung.size() >= 5 and flung.all(func(g): return not bw.marker.holds(g.goal)), "that flies out all round it (%d gobs)" % flung.size())
	stands.call(Vector2(0, 80))
	bw.left_ = 1
	bw._next(hero)
	check(bw.state == "swells", "at who is out of reach it doesn't strike,")

	await until(func(): return get_tree().get_nodes_in_group("mire").filter(func(n): return n is Mire.Gob).size() == BogWyrm.GOBS[0], 120)
	var gobs := things.call(Mire.Gob) as Array
	check(gobs.size() == 18 and gobs[0].goal.distance_to(hero.position) < 1.0 and gobs.all(func(g): return g.marker.visible and g.marker.radius == 22.0), "it shakes itself like a wet dog: eighteen gobs, and a ring for each")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("gob"), "the first is for him (%d)" % (1000 - hero.hp))
	await until(func(): return bw.state == "dries", 100)
	full = bw.hp
	bw.take_hit(10, hero.position, blow)
	check(bw.state == "breaks" and full - bw.hp == 10 + whole_coat, "all of its own coat is dry now: one blow, and it breaks (%d)" % (full - bw.hp))
	await until(func(): return bw.state == "dazed", 60)
	check(bw.is_in_group("foe") and hits_it.call(bw.position + Vector2(0, 20), 6) > 0 and bw.state == "dazed", "and there it hangs, blue under the mud")
	await until(func(): return bw.state == "dives", 200)
	check(bw.state == "dives", "then it goes under,")
	await until(func(): return bw.state == "hunts", 60)
	check(not bw.sprite.visible and not bw.is_in_group("foe"), "and nothing can reach it there")

	stands.call(Vector2(0, 30))
	bw._enter("dries")
	bw.state_at -= bw._long("dries")
	await until(func(): return bw.state == "slips", 20)
	var husks := get_tree().get_nodes_in_group("husks")
	check(husks.size() == 1 and husks[0].marker.holds(hero.position) and not bw.sprite.visible, "nobody broke it: out it slips, and its old coat stands there")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("skin"), "that comes down on him (%d)" % (1000 - hero.hp))
	await frames(12)
	check(get_tree().get_nodes_in_group("husks").is_empty(), "and is nothing but crumbs")
	stands.call(Vector2(0, 30))
	bw._enter("dries")
	bw.state_at -= bw._long("dries")
	await until(func(): return bw.state == "slips", 20)
	hits_it.call(bw.position + Vector2(0, 20), 6)
	await frames(80)
	check(get_tree().get_nodes_in_group("husks").is_empty() and hero.hp == 1000, "one blow is enough for that, too")

	stands.call(Vector2(20, 50))
	dives.call("breach")
	await until(func(): return bw.state == "locks", 200)
	check(bw.marker.holds(hero.position) and bw.landing.visible and absf(Mire.far(bw.marker.position, bw.landing.position) - 2.0 * Mire.LEAP) < 3.0, "Breach: a ring under him, and another where it goes in")
	await until(func(): return bw.state == "leaps", 100)
	check(bw.long_.visible and bw.is_in_group("foe"), "out it comes, all of it,")
	await until(func(): return hero.hp < 1000, 30)
	check(hero.hp == left_him.call("breach"), "and throws him up (%d)" % (1000 - hero.hp))
	await until(func(): return bw.state == "locks", 200)
	hero.safe_until = 0
	hero.toss_from = -10000
	hero.hp = 1000
	hero.position = bw.from + (Vector2(0, 40) if bw.from.y < 220.0 else Vector2(0, -40))
	await until(func(): return bw.state == "leaps", 100)
	await frames(18)
	var side := bw.position + Vector2(0, 14)
	check(hits_it.call(side, 6) > 0, "in the air it can be struck (%d)" % (full - bw.hp))
	hero.safe_until = Game.now() + 60000
	var leapt := [2, ""]
	await until(func():
		if bw.state != leapt[1] and bw.state == "leaps" and leapt[1] != "":
			leapt[0] += 1
		leapt[1] = bw.state
		return bw.state == "comes", 400)
	check(bw.state == "comes" and leapt[0] == 3, "three times, and then it comes up,")
	await until(func(): return bw.state == "rises", 120)
	var off := (hero.position - bw.position) / BogWyrm.GROUND
	check(bw.state == "rises" and bw.is_in_group("foe") and off.length() < BogWyrm.NEAR + 20.0, "near him (%.0f px)" % off.length())

	stands.call(Vector2(0, 30))
	dives.call("stitch")
	await until(func(): return bw.state == "threads", 60)
	var through := bw.dashes.filter(func(d): return d.holds(hero.position))
	check(bw.dashes.size() >= 3 and through.size() == 1, "Stitch: a seam of %d dashes, right through him" % bw.dashes.size())
	await until(func(): return hero.hp < 1000, 150)
	check(hero.hp == left_him.call("stitch"), "its head goes through the floor there (%d)" % (1000 - hero.hp))
	await until(func(): return bw.state == "holds", 200)
	var way := Mire.way16(bw.seams[0][1])
	var gap: Vector2 = bw.seams[0][0] + way * (Mire.STITCH + BogWyrm.GAP / 2.0)
	check(bw._loops().size() == bw.seams.size() and bw.dashes.all(func(d): return not d.holds(gap)), "there they stand, and between two of them is a gap")
	await until(func(): return bw._loops()[0].is_in_group("foe"), 60)
	check(bw._loops()[0].pale() and not bw._loops()[1].is_in_group("foe"), "the first of them dries")
	full = bw.hp
	hero.hp = 1000
	hero.position = bw._loops()[0].position + Vector2(0, 13)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(bw.state == "breaks" and bw._loops().is_empty() and full - bw.hp > whole_coat, "a blow there, and the thread is cut (%d)" % (full - bw.hp))
	await until(func(): return bw.state == "dazed", 60)
	check(bw.sprite.visible and bw.is_in_group("foe"), "all of its seam is dry mud, and it hangs there")

	stands.call(Vector2(0, 30))
	dives.call("stitch")
	await until(func(): return bw.state == "holds", 300)
	bw.state_at -= bw._long("holds")
	await until(func(): return bw.state == "pulls", 20)
	var last: Mire.Loop = bw._loops()[-1]
	hero.position = last.position
	hero.safe_until = 0
	hero.kb_px = 0
	hero.hp = 1000
	check(last.marker.visible and last.holds(hero.position), "if nobody cuts it, it pulls the thread tight:")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == left_him.call("tight"), "the last one comes down first (%d)" % (1000 - hero.hp))
	await until(func(): return bw.state == "comes", 200)
	check(bw._loops().is_empty() and bw.dashes.is_empty(), "and nothing is left of the seam")

	stands.call(Vector2(0, 60))
	dives.call("gulp")
	await until(func(): return bw.state == "whirls", 60)
	hero.safe_until = Game.now() + 60000
	await until(func(): return bw.maw.wide() > 125.0, 80)
	await until(func(): return things.call(Mire.Gob).size() >= 4, 40)
	var coughed := things.call(Mire.Gob) as Array
	check(coughed.size() == 4 and coughed[0].goal.distance_to(hero.position) < 12.0, "Gulp: half of the floor turns, and it coughs up mud, one gob for him and three round about")
	bw.sewn = 99                                       # (no more of it now)
	hero.position = bw.maw.position + Vector2(-60, 0)
	await frames(30)
	var drawn := 60.0 - (hero.position - bw.maw.position).length()
	check(drawn > 14.0 and drawn < 26.0 and hero.hp == 1000, "its mouth draws him in (%.0f px in half a second)" % drawn)
	hero.touch_move = Vector2.LEFT
	var at := hero.position.x
	await frames(40)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x < at - 6.0, "he can run from it")
	hero.safe_until = 0
	hero.position = bw.maw.position + Vector2(20, 0)
	await until(func(): return bw.state == "gulps", 60)
	check(bw.held == hero and not hero.visible and not hero.is_physics_processing(), "he is swallowed!")
	full = bw.hp
	for i in BogWyrm.BLOWS:
		await until(func(): return Game.now() >= bw.blow_at, 60)
		hero.touch_attack = true
		await until(func(): return not hero.touch_attack, 30)
	check(bw.state == "breaks" and full - bw.hp == 3 * Hero.BASE_DAMAGE and hero.visible and hero.hp == 1000, "three blows from inside, and HIC! (%d)" % (full - bw.hp))
	await until(func(): return bw.state == "dazed", 60)
	check(bw.state == "dazed" and hero.is_physics_processing(), "out he is, and it is sick")

	stands.call(Vector2(0, 60))
	dives.call("gulp")
	await until(func(): return bw.state == "whirls", 60)
	await until(func(): return bw.maw.wide() > 95.0, 80)
	hero.position = bw.maw.position + Vector2(20, 0)
	await until(func(): return bw.state == "spits" and bw.struck, 400)
	check(hero.hp == 1000 - 3 * bw.harm_of("chew") - bw.harm_of("spit") and hero.visible, "if not it chews, three times, and spits him out (%d)" % (1000 - hero.hp))
	await frames(50)
	check(Mire.far(hero.position, bw.position) > 90.0 and hero.is_physics_processing(), "over the whole marsh (%.0f px)" % Mire.far(hero.position, bw.position))

	stands.call(Vector2(0, 60))
	dives.call("gulp")
	await until(func(): return bw.state == "whirls", 60)
	bw.sewn = 99
	hero.position = Vector2(-50, 70) if bw.maw.position.x > 120.0 else Vector2(290, 70)
	await until(func():
		hero.position.y = 70.0
		return bw.state == "rises", 400)
	check(bw.state == "rises" and hero.hp == 1000, "with nothing but mud in its mouth it has to come up")

	stands.call(Vector2(0, 70))
	bw.hp = bw.max_hp / 2
	bw._next(hero)
	check(bw.roused and bw.state == "roars", "at half its HP it roars again,")
	await until(func(): return bw.state == "threads", 200)
	check(bw.seams.filter(func(s): return s[2]).size() == 2, "and now it sews two seams at once")
	await until(func(): return bw.state == "holds", 300)
	check(bw._loops().filter(func(one): return one.dries >= 0).size() == 2, "either can be cut")

	stands.call(Vector2(0, 60))
	dives.call("gulp")
	await until(func(): return bw.state == "whirls", 60)
	await until(func(): return bw.maw.wide() > 95.0, 80)
	hero.position = bw.maw.position + Vector2(20, 0)
	await until(func(): return bw.state == "chews", 100)
	bw.take_hit(99999, hero.position, blow)
	check(bw.dead and hero.visible and hero.is_physics_processing(), "it falls, and lets him go")
	await until(func(): return is_instance_valid(bw.freed), 600)
	check(bw.freed != null and bw.freed.entry["name"] == "The Marshmother", "the mud burns off her: the Marshmother")
	await until(func(): return bw.marsh.wet(), 100)
	await frames(2)
	check(bw.marsh.shown > 8 and hero.sprite.position.y == Mire.Marsh.DEEP and things.call(Mire.Lily).size() >= 9, "and the water comes back through the cracks, and lilies with it")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(things.call(Mire.Gob).is_empty() and things.call(Mire.Loop).is_empty() and things.call(Mire.Maw).is_empty(), "nothing of the mud is left")
	check(await wait_for("overworld.gd", 900), "and the marsh has its mother back")


func troll() -> void:
	# The Avalanche Troll: a heap of snow with a nightcap on, and it isn't awake properly. All that he sets rolling starts small and grows: what is smaller than
	# Lio, one blow sends back at him; what is bigger rolls him up, or runs him down. Behind a column, a heap or the Troll himself nothing comes
	Game.go("arena", "start", "avalanche-troll")
	await wait_for("arena.gd", 900)
	var at: AvalancheTroll = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(kind: Variant) -> Array:
		return at.get_parent().get_children().filter(func(n): return is_instance_of(n, kind) and not n.is_queued_for_deletion())
	var balls := func() -> Array:
		return get_tree().get_nodes_in_group("balls")
	var harm := func(of: String) -> int:
		return roundi(at.damage * float(AvalancheTroll.HARM[of]))
	await until(func(): return at.state == "peeps", 400)
	check(at.snow.visible and at.snow.stage() == 4 and at.sleeper.visible and not at.sprite.visible and not at.is_in_group("foe"), "it snows, and there lies a heap of it that wears a nightcap")
	await until(func(): return at.state == "roars", 200)
	check(at.sprite.visible and at.is_in_group("foe") and hero.hp == 1000 and things.call(Drift.Words).size() >= 1, "a mountain of snow stands up: GRRRUMBLE!")

	var stands := func(off: Vector2) -> void:
		for left in get_tree().get_nodes_in_group("drift"):
			left.goes()
		at.snow.mask.fill(Color.WHITE)
		at.state = "none"
		at.roused = false
		at.leg = 0
		at.left_ = 0
		at.global_position = Vector2(120, 130)
		at.rest_ms = 100000                            # (nothing more by himself)
		at._rest(100000)
		at.aim = Actor.dir8(off)
		at.dir = at.aim
		hero.visible = true
		hero.set_physics_process(true)
		hero.position = at.position + off
		hero.dir = Actor.dir8(-off)
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2) -> void:
		stands.call(off)
		at.turn_i = AvalancheTroll.TURNS.find(move)
		at._begin_turn(hero)
	var ball := func(r: float, where: Vector2, way: Vector2) -> Drift.Ball:
		var b := Drift.Ball.new()
		b.it = at
		b.r = r
		b.way = way
		b.position = where
		at.get_parent().add_child(b)
		return b

	does.call("shovel", Vector2(0, 28))
	check(at.marker.holds(hero.position), "Snow Shovel: who stands before him")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("scoop"), "is dug out with the snow (%d)" % (1000 - hero.hp))
	does.call("shovel", Vector2(0, 150))
	await until(func(): return balls.call().size() == 5, 100)
	var five: Array = balls.call()
	check(five.size() == 5 and five.all(func(b): return b.r < 7.0 and b.is_in_group("foe")), "five snowballs, no bigger than a fist,")
	hero.position = Vector2(20, 290)
	var foot: Vector2 = five[2].position
	await frames(80)
	var lane := range(63).filter(func(q): return at.snow.mask.get_pixel(int(foot.x) - Stage.LEFT - 4 + q % 9, int(foot.y) + 17 + q / 9).r8 == 0)                       # (here and there it has snowed again)
	check(five[2].r > Drift.SMALL and lane.size() >= 12, "take along the snow in their way (%.1f px now), and the stones are bare" % five[2].r)
	await until(func(): return balls.call().is_empty(), 400)
	check(get_tree().get_nodes_in_group("heaps").size() >= 1, "and leave a heap where they burst")

	does.call("shovel", Vector2(60, 100))
	at.roused = true
	await until(func(): return at.struck, 100)
	await until(func(): return at.marker.landed_at < 0 and at.marker.visible, 60)
	var shown := Game.now()
	check(at.state == "shovels" and at.marker.progress < 0.3, "awake properly he strikes with the back of his hand, too: that is red as soon as the first stroke is over,")
	await until(func(): return at.state == "backhands" and at.struck, 100)
	check(balls.call().size() == 9 and Game.now() - shown >= 450, "for half a second (%d ms), and brings four more" % (Game.now() - shown))

	stands.call(Vector2(0, 90))
	var small: Drift.Ball = ball.call(6.0, hero.position + Vector2(0, -16), Vector2.DOWN)
	small.goes_ = 0.0
	full = at.hp
	hero._land(hero.moves["combo"][0])
	check(small.sent and small.way.y < -0.9, "one blow, and a small one goes back,")
	await until(func(): return at.hp < full, 100)
	check(at.state == "reels" and full - at.hp == roundi(at.max_hp * AvalancheTroll.BOWLED), "bigger than it came, and bowls him over (%d)" % (full - at.hp))
	await until(func(): return at.state == "dazed", 60)
	check(at.dir == 2 and at.stars[0].visible and at.is_in_group("foe"), "there he sits, and it all goes round")
	stands.call(Vector2(0, 90))
	var big: Drift.Ball = ball.call(13.0, hero.position + Vector2(0, -20), Vector2.DOWN)
	big.goes_ = 0.0
	hero._land(hero.moves["combo"][0])
	check(not big.sent and big.r == 13.0 - Drift.Ball.TAKES, "from a big one it only takes a piece")
	stands.call(Vector2(0, 60))
	ball.call(6.0, hero.position + Vector2(0, -20), Vector2.DOWN)
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("ball") and hero.visible and balls.call().is_empty(), "a small one bursts on him (%d)" % (1000 - hero.hp))
	stands.call(Vector2(0, 60))
	big = ball.call(13.0, hero.position + Vector2(0, -20), Vector2.DOWN)
	await until(func(): return big.held != null, 60)
	check(big.held == hero and not hero.visible and not hero.is_physics_processing() and hero.hp == 1000 - harm.call("caught"), "a big one rolls him up! (%d)" % (1000 - hero.hp))
	await frames(10)
	hero.touch_attack = true
	await frames(3)
	check(hero.visible and hero.is_physics_processing() and balls.call().is_empty() and hero.hp == 1000 - harm.call("caught"), "one blow, and he is out of it")
	stands.call(Vector2(0, 60))
	big = ball.call(13.0, hero.position + Vector2(0, -20), Vector2.DOWN)
	await until(func(): return big.held != null, 60)
	await until(func(): return hero.visible, 200)
	check(hero.hp == 1000 - harm.call("caught") - harm.call("wall") and hero.position.y > 270.0, "if not, the wall does it (%d)" % (1000 - hero.hp))

	does.call("thump", Vector2(0, 24))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("thump"), "Thump: both fists (%d)" % (1000 - hero.hp))
	does.call("thump", Vector2(0, 90))
	check(at.left_ == 2, "twice, and three times when he is awake")
	at.left_ = 1
	await until(func(): return things.call(Drift.Ring).size() == 1, 100)
	hero.position = things.call(Drift.Ring)[0].position + Vector2(56, 0)
	await until(func(): return things.call(Drift.Ring).is_empty(), 200)
	check(hero.hp == 1000, "near them the snow only jumps over his boots,")
	does.call("thump", Vector2(80, 60))
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("wave"), "further off it is over his head (%d)" % (1000 - hero.hp))
	does.call("thump", Vector2(-60, 80))
	at.left_ = 1
	at.heaps(at.ahead(AvalancheTroll.FISTS) + Vector2(-48, 48), 2)
	var heap: Drift.Heap = get_tree().get_nodes_in_group("heaps")[0]
	hero.position = heap.position + Vector2(-6, 9)
	await until(func(): return things.call(Drift.Ring).size() == 1, 100)
	await until(func(): return things.call(Drift.Ring).is_empty(), 200)
	check(hero.hp == 1000 and heap.size == 1, "behind a heap there is nothing of it, but the heap wears off")
	hero.position = heap.position + Vector2(0, 16)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(not heap.is_in_group("foe"), "one blow, and it falls apart")

	does.call("tumble", Vector2(0, 80))
	await until(func(): return at.state == "locks", 60)
	check(at.marker.holds(hero.position) and at.rolled.visible and not at.sprite.visible and at.size() == 27.0, "Tumble: he curls up, and there he will roll")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("roll"), "over Lio (%d)" % (1000 - hero.hp))
	hero.position = Vector2(120, 80)
	await until(func(): return at.leg == 1 and at.state == "tumbles", 200)
	hero.position = Vector2(220, 80)
	check(at.size() == 37.0 and balls.call().size() == 2, "from the wall he comes back, and he is bigger; two small ones fell off him,")
	await until(func(): return at.leg == 2, 200)
	check(at.size() == 48.0, "and bigger still;")
	hero.position = Vector2(40, 70)
	await until(func(): return at.state == "dazed", 300)
	check(at.state == "dazed" and at.sprite.visible and at.dizzy == AvalancheTroll.DIZZY[0], "then he is out of all that snow, and it goes round")
	does.call("tumble", Vector2(152, 100))               # (a column stands between them, at (230, 200))
	for c in at.caps:
		c.visible = true
	await until(func(): return at.state == "dazed", 200)
	check(at.leg == 0 and at.dizzy == AvalancheTroll.DIZZY[1] and at.caps.filter(func(c): return c.visible).size() == 1, "with a column in his way it is over at once, and its cap falls")

	does.call("angel", Vector2(0, 80))
	await until(func(): return at.state == "looms", 100)
	check(not at.sprite.visible and not at.is_in_group("foe") and is_instance_valid(at.shade), "Snow Angel: up he goes, and only his shadow is there")
	hero.position = Vector2(150, 240)
	await until(func(): return at.state == "falls", 100)
	check(Drift.under(0, hero.position - at.shade.position), "that comes after Lio,")
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("flop") and at.angel.visible, "and down he comes (%d)" % (1000 - hero.hp))
	does.call("angel", Vector2(0, 80))
	at.left_ = 1
	await until(func(): return at.state == "falls", 200)
	check(at.marker.radius == AvalancheTroll.FLOPR and at.marker.holds(at.shade.position + Vector2(76, 0)) and at.marker.holds(at.shade.position + Vector2(0, 46)), "all of him, and the snow that he throws up, is red")
	hero.position = at.shade.position + Vector2(94, 0)
	await until(func(): return at.state == "sweeps", 200)
	check(hero.hp == 1000 and balls.call().size() >= 5, "%d small ones roll out from under him" % balls.call().size())
	for b in balls.call():
		b.bursts(false)
	hero.position = at.global_position + Vector2(0, 40)
	await until(func(): return at.state == "lies", 200)
	check(hero.hp == 1000 and at.is_in_group("foe"), "between his feet one is safe from his arms,")
	full = at.hp
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(at.hp < full, "and there he lies for a while (%d)" % (full - at.hp))
	does.call("angel", Vector2(0, 80))
	at.left_ = 1
	await until(func(): return at.state == "falls", 200)
	hero.position = at.shade.position + Vector2(94, 0)
	await until(func(): return at.state == "sweeps", 200)
	for b in balls.call():
		b.bursts(false)
	hero.position = at.global_position + Vector2(64, -26)
	await until(func(): return at.state == "lies" or hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("sweep"), "his arms go up and down (%d)" % (1000 - hero.hp))
	await until(func(): return at.state == "rest", 300)
	check(get_tree().get_nodes_in_group("prints").size() == 1, "and it leaves an angel in the snow")

	does.call("slide", Vector2(30, 100))
	check(at.cornice.visible and at.cornice.frame == 3, "all winter's snow hangs over the wall:")
	await until(func(): return at.state == "slides", 200)
	var tongues: Array = things.call(Drift.Slide)
	check(tongues.size() in [4, 5, 6] and tongues.any(func(s): return s.holds(hero.position)), "he pounds on the floor until it breaks off, in %d tongues, and one is at him" % tongues.size())
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("slide") and not at.cornice.visible, "down it comes (%d)" % (1000 - hero.hp))
	var post := Drift.columns(at.get_parent())[1]
	does.call("slide", Vector2(post.get_center().x, post.end.y + 12.0) - Vector2(120, 130))
	await until(func(): return at.state == "slides", 200)
	check(things.call(Drift.Slide).all(func(s): return not s.holds(hero.position)), "but behind a column there is a quiet place")
	await until(func(): return at.state == "naps", 400)
	check(hero.hp == 1000 and at.anim == "nap" and at.is_in_group("foe"), "and then he is tired: Forty Winks")

	stands.call(Vector2(0, 80))
	at.hp = at.max_hp / 2
	at._next(hero)
	check(at.roused and at.state == "roars" and at.flakes.many > 100, "at half his HP he is awake properly, and it snows harder")
	await until(func(): return at.state == "slides", 500)
	await until(func(): return at.waves == 2, 100)
	var between: Array = things.call(Drift.Slide).map(func(s): return s.x1)
	check(between.size() >= 5 and range(between.size()).all(func(q): return range(q).all(func(z): return absf(between[q] - between[z]) > 50.0)), "a second wave comes down between the first,")
	await until(func(): return at.waves == 3, 100)
	check(at.waves == 3 and at.state == "slides", "and now a third")

	stands.call(Vector2(0, 80))
	big = ball.call(13.0, hero.position + Vector2(0, -20), Vector2.DOWN)
	await until(func(): return big.held != null, 60)
	at.global_position = Vector2(Stage.LEFT + 46, 150)
	at.take_hit(99999, hero.position, blow)
	check(at.dead and hero.visible and hero.is_physics_processing() and balls.call().is_empty(), "he falls, and the ball lets Lio go")
	await until(func(): return is_instance_valid(at.freed), 600)
	check(at.freed != null and at.freed.entry["name"] == "Old Grumbles" and at.global_position.x >= Stage.LEFT + 83.0, "the shadow burns off: Old Grumbles, who naps here every winter")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check([Drift.Ball, Drift.Ring, Drift.Slide, Drift.Heap].all(func(k): return things.call(k).is_empty()) and at.snow.visible and at.flakes.many < 46, "nothing rolls any more, and it snows softly")
	check(await wait_for("overworld.gd", 900), "and he sleeps across the path like a giant pillow")


func warden() -> void:
	# The Ice Warden: ice waits. Whatever he strikes stays in the air where it was; when he stamps his spear on the road, and calls, it all goes on at once.
	# What hangs there one blow breaks; and if nothing is left of it, nobody answers him
	Game.go("arena", "start", "ice-warden")
	await wait_for("arena.gd", 900)
	var iw: IceWarden = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(kind: Variant) -> Array:
		return iw.get_parent().get_children().filter(func(n): return is_instance_of(n, kind) and not n.is_queued_for_deletion())
	var harm := func(of: String) -> int:
		return roundi(iw.damage * float(IceWarden.HARM[of]))
	await until(func(): return iw.state_at > 0, 100)
	check(iw.state == "stands" and iw.anim == "wake" and not iw.is_in_group("foe") and iw.gate.frame == 0 and not iw.frost.visible, "an orc guard in black ice, still standing at attention, before a frozen gate")
	await until(func(): return iw.state == "gathers", 400)
	await frames(45)
	check(iw.frost.stage() == 5 and iw.rime.all(func(c): return c.visible) and iw.is_in_group("foe") and hero.hp == 1000, "he looks up, and his spear comes down on the road: all of it freezes")

	var stands := func(off: Vector2) -> void:
		for left in get_tree().get_nodes_in_group("winters"):
			left.goes()
		iw.state = "none"
		iw.roused = false
		iw.left_ = 0
		iw.held = null
		for p in iw.plinth:
			p.visible = true
		iw.global_position = IceWarden.SPOT
		iw._rest(100000)
		iw.aim = Actor.dir8(off / IceWarden.GROUND)
		iw.dir = iw.aim
		hero.set_physics_process(true)
		hero.touch_move = Vector2.ZERO
		hero.position = iw.position + off
		hero.velocity = Vector2.ZERO
		hero.dir = Actor.dir8(-off)
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2) -> void:
		stands.call(off)
		iw.turn_i = IceWarden.TURNS[0].find(move)
		iw._begin_turn(hero)
	var hangs := func(kind: String, at: Vector2, to: Vector2) -> Winters.Hung:
		return Winters.Hung.hangs(iw, kind, at, at, to)

	does.call("thrust", Vector2(0, 44))
	check(iw.marker.holds(hero.position) and iw.marker.line.y > 40.0, "Hold the Gate: the line follows Lio,")
	for far: Vector2 in [Vector2(Stage.LEFT + 8, 200), Vector2(Stage.RIGHT - 8, 150), Vector2(Stage.LEFT + 60, 284), Vector2(150, 286)]:
		does.call("thrust", far - IceWarden.SPOT)
		check(iw.marker.holds(hero.position), "and the road freezes as far as the edge of it: %s" % far)
	does.call("thrust", Vector2(0, 44))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("thrust"), "and he thrusts at him (%d)" % (1000 - hero.hp))
	hero.position = Vector2(220, 280)
	await until(func(): return iw.state == "rest", 200)
	await frames(20)
	var two: Array = iw.hung()
	check(two.size() == IceWarden.THRUSTS[0] and two.size() >= 3 and two.all(func(h): return h.kind == "lance" and h.called < 0 and h.global_position == h.rests), "three times, and the light of each thrust stays there, in the air")
	var foot: Vector2 = two[0].global_position
	await frames(60)
	check(is_instance_valid(two[0]) and two[0].global_position == foot, "and waits,")
	hero.position = foot + Vector2(0, 18)
	hero.dir = 6
	full = iw.hp
	hero._land(hero.moves["combo"][0])
	check(iw.hung().size() < two.size() and iw.hp == full, "until one blow of Lio's: ice is all that it is (%d left)" % iw.hung().size())

	does.call("stamp", Vector2(60, 100))
	var lance: Winters.Hung = hangs.call("lance", hero.position + Vector2(-60, 0), Vector2.RIGHT)
	await until(func(): return iw.calling > 0.5, 100)
	var line: Array = lance.lane()
	check(line[0].x < hero.position.x and line[1].x > 230.0 and iw.lanes.visible, "Someone Will Come: he lifts his spear, and one sees where all of it will go")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("lance") and things.call(Winters.Hung).is_empty(), "down it comes, and it all goes on (%d)" % (1000 - hero.hp))
	does.call("stamp", Vector2(60, 100))
	hangs.call("lance", hero.position + Vector2(-60, 9), Vector2.RIGHT)
	await until(func(): return hero.hp < 1000 or things.call(Winters.Hung).is_empty(), 200)
	check(hero.hp == 1000 - harm.call("lance"), "ice comes up beside its way, too (%d)," % (1000 - hero.hp))
	does.call("stamp", Vector2(60, 100))
	hangs.call("lance", hero.position + Vector2(-60, 30), Vector2.RIGHT)
	await until(func(): return iw.state == "stamps", 200)
	await until(func(): return things.call(Winters.Once).is_empty(), 100)
	var along_y: float = things.call(Winters.Hung)[0].global_position.y if things.call(Winters.Hung) else hero.position.y + 30.0
	var spikes := {}
	await until(func():
		for o in things.call(Winters.Once).filter(func(q): return q.shown.texture == Game.tex(Winters.SHEET % "crag")):
			spikes[o.get_instance_id()] = o.position
		return things.call(Winters.Hung).is_empty(), 200)
	check(hero.hp == 1000 and iw.answered == 1, "and further off one is safe,")
	check(spikes.values().filter(func(p): return p.y < along_y - 3.0).size() >= 5 and spikes.values().filter(func(p): return p.y > along_y + 3.0).size() >= 5, "and the road freezes on both sides of its way (%d)" % spikes.size())
	check(Winters.Hung.KINDS.values().all(func(q): return q["wide"] >= 26.0), "(none of it flies along a thin row)")
	var post := Drift.columns(iw.get_parent())[1]
	does.call("stamp", Vector2(post.end.x + 14.0, post.end.y) - IceWarden.SPOT)
	hangs.call("lance", hero.position + Vector2(-100, -2), Vector2.RIGHT)
	await until(func(): return things.call(Winters.Hung).is_empty(), 200)
	check(hero.hp == 1000 and iw.answered == 1, "and behind a column, too")
	does.call("stamp", Vector2(66, 0))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("stamp"), "too near to it is no good place (%d)" % (1000 - hero.hp))
	await until(func(): return iw.state == "listens", 100)
	check(iw.answered == 0 and iw.anim == "daze" and things.call(Winters.Words).size() == 1, "and as nothing hung there, nobody answers. He stands, and listens")
	full = iw.hp
	hero.position = iw.position + Vector2(0, 30)
	hero.dir = 6
	hero._land(hero.moves["combo"][0])
	check(iw.hp < full, "then he is open to all that Lio has (%d)" % (full - iw.hp))

	does.call("sweep", Vector2(0, 36))
	check(iw.marker.holds(hero.position), "The Road Is Closed: who stands before him")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("sweep"), "is cut down (%d)," % (1000 - hero.hp))
	hero.position = Vector2(20, 290)
	await until(func(): return iw.state == "rest", 100)
	var fence: Array = iw.hung()
	check(fence.size() >= 9 and fence.all(func(h): return h.kind == "shard" and (h.rests - iw.position).normalized().dot(h.way) > 0.9), "and across the road hangs a fence of splinters, each on its way out (%d)" % fence.size())
	fence[0].take_hit(1, fence[0].global_position + Vector2(0, 20), blow)
	check(iw.hung().size() == fence.size() - 1, "strike one of them,")
	await until(func(): return iw.hung().is_empty(), 100)
	check(iw.hung().is_empty(), "and it takes the next one with it, and that the next: it is one piece of ice")
	does.call("sweep", Vector2(0, 68))
	check(iw.marker.holds(hero.position), "it goes a long way over the road (%d px)" % roundi(IceWarden.CUT))

	does.call("icicles", Vector2(30, 90))
	var winters: Array = things.call(Winters.Icicle)
	check(winters.size() == IceWarden.WINTERS[0] and winters.any(func(w): return w.spot.holds(hero.position - w.position)), "Seventy Winters: they grow out of the air, and one of them over Lio")
	await until(func(): return iw.state == "rest", 200)
	await frames(60)
	check(hero.hp == 1000 and things.call(Winters.Icicle).size() == IceWarden.WINTERS[0], "there they hang,")
	iw.turn_i = IceWarden.TURNS[0].find("stamp")
	iw._begin_turn(hero)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("icicle"), "until he calls (%d)" % (1000 - hero.hp))
	var left: int = things.call(Winters.Icicle).size()
	await until(func(): return things.call(Winters.Icicle).is_empty(), 60)
	check(left > 0 and things.call(Winters.Icicle).is_empty() and IceWarden.WINTERS[0] >= 20 and IceWarden.WINTERS[1] >= 30, "and then down they come, the nearest to him first, all of them (%d were still up)" % left)

	does.call("halt", Vector2(0, 90))
	check(things.call(Winters.Words).size() == 1, "HALT!")
	var rings := {}
	await until(func():
		for h in things.call(Winters.Halt):
			rings[h.get_instance_id()] = true
		return rings.size() > 0 and things.call(Winters.Halt).is_empty(), 400)
	check(rings.size() == IceWarden.RINGS[0] and rings.size() >= 2 and iw.held == null and hero.hp == 1000, "the frost runs out over the road, ring after ring, and by Lio, who stands still (%d)" % rings.size())
	does.call("halt", Vector2(-30, 90))
	hero.touch_move = Vector2(0.6, 0)
	await until(func(): return is_instance_valid(iw.held), 200)
	hero.touch_move = Vector2.ZERO
	check(is_instance_valid(iw.held) and not hero.is_physics_processing() and hero.visible, "whoever moves is frozen where he is")
	foot = hero.position
	await frames(6)
	for i in 3:
		hero.touch_attack = true
		await frames(3)
	check(not is_instance_valid(iw.held) and hero.is_physics_processing() and hero.position == foot and hero.hp == 1000, "three blows, and he is out of it")
	does.call("halt", Vector2(-20, 36))
	hero.touch_move = Vector2(0.6, 0)
	await until(func(): return is_instance_valid(iw.held), 200)
	hero.touch_move = Vector2.ZERO
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("caught") and not is_instance_valid(iw.held) and hero.is_physics_processing(), "if he isn't, the spear is (%d)" % (1000 - hero.hp))

	stands.call(Vector2(0, 90))
	iw.hp = iw.max_hp / 2
	iw._next(hero)
	check(iw.roused and iw.state == "bursts", "at half his HP nobody has come. So he goes himself:")
	await until(func(): return iw.state == "rest", 100)
	check(not iw.plinth[0].visible and iw.hung().size() >= 8, "the ice that held him bursts, and hangs all round him (%d)" % iw.hung().size())
	hero.position = iw.position + Vector2(20, 90)
	await until(func(): return iw.state == "sets", 100)
	check(iw.marker.holds(hero.position) and iw.goal.y > 270.0, "The Whole Way. Twice.: a line right through Lio, to the far end of the road")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("run") and iw.state == "runs" and not iw.is_in_group("foe"), "he runs him down (%d)" % (1000 - hero.hp))
	hero.position = Vector2(20, 60)
	await until(func(): return iw.state == "rest", 400)
	var him: Array = iw.hung().filter(func(h): return h.kind == "statue")
	check(iw.position == IceWarden.SPOT and him.size() >= 5 and him.any(func(h): return h.way.y > 0.8) and him.any(func(h): return h.way.y < -0.8), "and home again, and leaves himself behind, all along the way (%d)" % him.size())

	stands.call(Vector2(-90, 150))
	iw.roused = true
	lance = hangs.call("lance", Vector2(180, 150), Vector2.RIGHT)
	iw.turn_i = IceWarden.TURNS[1].find("stamp")
	iw._begin_turn(hero)
	await until(func(): return lance.stuck, 200)
	check(lance.stuck and lance.position.x > 230.0, "now what flies to the wall sticks there,")
	await until(func(): return iw.state == "relifts", 100)
	check(lance.lane()[1] == iw.global_position, "and he calls once more:")
	hero.position = lance.position.lerp(iw.position, 0.5)
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("lance"), "it comes home (%d)" % (1000 - hero.hp))

	does.call("halt", Vector2(-30, 90))
	hangs.call("lance", Vector2(160, 200), Vector2.RIGHT)
	hero.touch_move = Vector2(0.6, 0)
	await until(func(): return is_instance_valid(iw.held), 200)
	hero.touch_move = Vector2.ZERO
	iw.take_hit(99999, hero.position, blow)
	check(iw.dead and hero.is_physics_processing() and iw.hung().is_empty() and not iw.plinth[0].visible, "he falls, and all the ice with him")
	await until(func(): return is_instance_valid(iw.freed), 600)
	check(iw.freed != null and iw.freed.entry["name"] == "The Old Runner" and iw.gate.frame == 2, "the shadow burns off: the old runner, on his knees; and the gate thaws")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	await frames(30)
	check(not iw.frost.visible and iw.rime.all(func(c): return not c.visible), "and so does the road")
	check(await wait_for("overworld.gd", 900), "someone came now")


func knight() -> void:
	# The Black Knight: his duel is a lesson. What he will strike is drawn in the snow before he strikes, with the one place to stand; whoever stands there as it
	# falls has turned it. Nobody wins it
	Game.go("arena", "start", "black-knight")
	await wait_for("arena.gd", 900)
	var bk: BlackKnight = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(kind: Variant) -> Array:
		return bk.get_parent().get_children().filter(func(n): return is_instance_of(n, kind) and not n.is_queued_for_deletion())
	var harm := func(of: String) -> int:
		return roundi(bk.damage * float(BlackKnight.HARM[of]))
	await until(func(): return bk.state_at > 0, 100)
	check(bk.state == "waits" and bk.dir == 6 and not bk.is_in_group("foe") and bk.snow.visible and bk.snow.stage() == 4, "he stands before the Frost Beacon, in the snow, and looks at it, not at Lio")
	await until(func(): return bk.state == "traces", 400)
	check(things.call(Lesson.Words).size() == 1 and bk.dir == 2, "Turn back, child. He salutes, as one does before a duel,")
	await until(func(): return bk.dial.traced > 0.6, 200)
	check(bk.dial.drawing in [4, 5] and bk.dial.global_position == bk.global_position, "and draws a circle round him with the point of his sword")
	await until(func(): return bk.state == "stance", 200)
	check(bk.attack == "chain" and bk.feet.size() == 3 and bk.feet[0].live and not bk.feet[1].live and is_instance_valid(bk.page) and hero.hp == 1000, "in it lies the first lesson: three places to stand, one after another, and a page that shows it")

	var stands := func(off: Vector2) -> void:
		bk._clears()
		bk.dark.began = -1
		bk.state = "none"
		bk.roused = false
		bk.again = false
		bk.global_position = BlackKnight.SPOT + Vector2(0, 40)
		bk._rest(100000)
		bk.aim = Actor.dir8(off / Vector2(1, Lesson.FLAT))
		bk.dir = bk.aim
		hero.touch_move = Vector2.ZERO
		hero.position = bk.position + off
		hero.velocity = Vector2.ZERO
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2) -> void:
		stands.call(off)
		bk.attack = move
		bk._begin_turn(hero)
	var steps := func(i: int) -> void:                 # into the footprints
		hero.position = bk.feet[i].global_position
		hero.velocity = Vector2.ZERO

	does.call("chain", Vector2(60, 0))
	await until(func(): return bk.state == "cut_up", 100)
	check(bk.places[0] == 0 and bk.marker.holds(hero.position) and bk.marker.holds(bk.feet[0].global_position), "Chain of Dawn: the red lies over Lio, and over the place to stand, too")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("cut"), "elsewhere in it one is cut (%d)" % (1000 - hero.hp))
	var waves: Array = things.call(Lesson.Wave)
	check(waves.size() == 1 and waves[0].row == 0 and waves[0].position == bk.position, "and a wave of black fire goes out over all of it, up to the circle, that is as wide as the road (%d px)" % roundi(Lesson.WIDE * 2.0))
	does.call("chain", Vector2(150, 0))
	await until(func(): return bk.state == "cut_up", 100)
	check(bk.marker.holds(hero.position), "there is no keeping out of it")
	does.call("chain", Vector2(60, 0))
	steps.call(0)
	full = bk.hp
	await until(func(): return bk.good == 1, 200)
	check(hero.hp == 1000 and hero.touch_attack, "in the footprints one has turned it, and strikes back,")
	steps.call(1)
	await until(func(): return bk.good == 2, 200)
	check(bk.hp < full, "and his own stroke comes back to him in gold (%d)" % (full - bk.hp))
	steps.call(2)
	await until(func(): return bk.state == "reels", 200)
	check(bk.good == 3 and hero.hp == 1000 and bk.page.gold, "all three: Good. The page is understood,")
	await until(func(): return bk.state == "open", 100)
	await frames(6)
	full = bk.hp
	bk.take_hit(40, hero.position, blow)
	var opened := full - bk.hp
	stands.call(Vector2(0, 40))
	full = bk.hp
	bk.take_hit(40, hero.position, blow)
	check(opened == 50 and full - bk.hp == 28, "and he is open: a blow does him more than on his guard (%d, %d)" % [opened, full - bk.hp])

	does.call("chain", Vector2(0, 150))
	bk.tries = 0
	await until(func(): return bk.state == "again", 300)
	check(hero.hp == 1000 and bk.good == 0, "from outside the circle nothing is learnt: Again.")
	await until(func(): return bk.state == "stance", 100)
	check(bk.attack == "chain" and bk.tries == 1, "the same once more,")
	await until(func(): return bk.state == "fall", 300)
	hero.position = bk.position + Vector2(0, 40)
	hero.safe_until = Game.now() + 600
	await until(func(): return bk.state == "corrects", 100)
	await until(func(): return bk.struck, 100)
	check(things.call(Lesson.Feet).size() == 1 and hero.hp == 1000, "and then he shows him how to stand, with the flat of his sword: Left foot forward.")

	does.call("flare", Vector2(0, 60))
	await until(func(): return bk.state == "throws", 200)
	var fire: Array = get_tree().get_nodes_in_group("flares")
	fire.sort_custom(func(p, q): return p.which < q.which)
	check(fire.size() == 2 and fire[0].place == 2 and fire[0].feet.global_position.distance_to(bk.position + Vector2(0, Lesson.INNER * Lesson.FLAT)) < 1.5, "Flare Slash: a cut leaves his blade, for the line of the star that goes by before him,")
	check(fire[1].born > fire[0].born + 400 and fire[1].place != fire[0].place and Lesson.Flare.BROAD >= 32.0, "and a second one, for another,")
	hero.position = fire[0].corner(2, -1).lerp(fire[0].corner(2, 1), 0.85)
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("flare"), "it runs along that line (%d)," % (1000 - hero.hp))
	hero.set_physics_process(false)
	hero.position = Vector2(20, 280)
	await until(func(): return not is_instance_valid(fire[0]) or fire[0].place == 5, 200)
	hero.set_physics_process(true)
	check(fire[0].feet == null and fire[0].after != null and fire[0].after.global_position.x > bk.position.x, "and along the next, behind him; and where to stand for the one after that lies there already")
	does.call("flare", Vector2(0, 60))
	hero.position = bk.position + Vector2(0, Lesson.INNER * Lesson.FLAT)
	full = bk.hp
	await until(func(): return bk.good == 1, 300)
	check(hero.hp == 1000 and get_tree().get_nodes_in_group("flares").any(func(q): return q.gold), "turned there, it is gold")
	await until(func(): return bk.state == "reels", 100)
	check(bk.hp < full and get_tree().get_nodes_in_group("flares").is_empty(), "and flies home (%d)" % (full - bk.hp))

	does.call("lantern", Vector2(0, 80))
	await until(func(): return bk.state == "stalks", 200)
	await frames(20)
	check(bk.dark.there() and bk.dark.visible and bk.dark.wide() < 80.0 and bk.glow.visible, "The Black Lantern: it is dark, but for the light that Lio carries, and two eyes")
	await until(func(): return bk.state == "aims", 200)
	check(bk.marker.holds(hero.position) and bk.marker.z_index > bk.dark.z_index and bk.feet[0].z_index > bk.dark.z_index and bk.feet[0].global_position.distance_to(hero.position) < 24.0, "his line one sees even there, and where to stand, one step towards him")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("lunge") and BlackKnight.LANE >= 32.0, "he comes (%d)" % (1000 - hero.hp))
	await until(func(): return bk.state == "prowls", 100)
	await until(func(): return bk.state == "aims", 200)
	hero.hp = 1000
	hero.kb_px = 0
	steps.call(0)
	await until(func(): return bk.good == 1, 100)
	check(hero.hp == 1000 and bk.position.distance_to(hero.position) < 40.0, "turned, he stops before Lio,")
	await frames(40)
	check(not bk.dark.visible and bk.state in ["reels", "open"], "and there is light again")

	does.call("dawn", Vector2(0, 50))
	await until(func(): return bk.state == "dawn_up", 100)
	await frames(2)
	check(bk.storm.still and bk.marker.holds(hero.position), "Dawnbreaker Cut: Step in. The snow stands still in the air,")
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("dawn") and not bk.storm.still, "and a black sun comes up (%d)" % (1000 - hero.hp))
	does.call("dawn", Vector2(0, 50))
	steps.call(0)
	var stood := bk.position
	await until(func(): return bk.good == 1, 200)
	check(hero.hp == 1000, "Lio steps in, and it is his, and gold:")
	await until(func(): return bk.state == "open", 200)
	check(bk.position.distance_to(stood) > 20.0, "it throws him back (%d px)" % bk.position.distance_to(stood))

	stands.call(Vector2(0, 90))
	var far_off := 0.0
	var hidden := 0
	for y in range(60, 293, 8):
		for x in range(14, 227, 8):
			hero.position = Vector2(x, y)
			far_off = maxf(far_off, Lesson.far(bk._spot(hero), hero.position))
			for s: float in [1.0, -1.0]:
				bk.side = s
				var kneels := bk._clear(Vector2(x, y).clamp(Vector2(76 if s > 0.0 else 90, 108), Vector2(150 if s > 0.0 else 164, 236))) + Vector2(BlackKnight.BESIDE * s, 2)
				for c in Drift.columns(bk.get_parent()):
					for q: Vector2 in BlackKnight.STAND:
						var there := kneels + q * Vector2(s, 1)
						hidden += int(absf(there.x - c.get_center().x) < 17.0 and there.y < c.end.y + 1.0 and there.y > c.end.y - 32.0)
	check(far_off < 118.0, "wherever Lio keeps to, he comes near enough to go on teaching (%d px)" % far_off)
	check(hidden == 0, "and wherever it ends, none of them stands behind a column")
	stands.call(Vector2(0, 90))
	bk.hp = int(bk.max_hp * 0.6)
	bk._next(hero)
	check(bk.roused and bk.state == "salutes", "Better.")
	await until(func(): return bk.state == "throws", 700)
	check(bk.attack == "flare" and get_tree().get_nodes_in_group("flares").size() == 3, "and now there are three cuts at once")
	stands.call(Vector2(60, 0))
	bk.roused = true
	bk.attack = "chain"
	bk._begin_turn(hero)
	check(bk.places.size() == 5 and bk.feet.size() == 5, "and his chain has five strokes")
	for i in 3:
		steps.call(i)
		await until(func(): return bk.good > i, 200)
	await until(func(): return bk.state == "reels", 100)
	check(bk.good == 3 and bk.stroke == 3 and hero.hp == 1000, "but three of them are enough: Good.")
	stands.call(Vector2(0, 100))
	bk.attack = "chain"
	bk.goal = bk.global_position
	hero.position = bk.position + Vector2(150, 60)
	bk._enter("comes")
	await until(func(): return bk.state == "aims", 100)
	check(bk.attack == "lunge" and bk.marker.holds(hero.position), "if Lio keeps away, he comes to him,")
	var lunged := bk.goal
	await until(func(): return bk.state == "lunges", 100)
	await until(func(): return bk.state == "aims", 100)
	check(bk.attack == "lunge" and bk.goal != lunged and hero.hp < 1000, "and once more, from the other side")

	stands.call(Vector2(-44, 10))
	bk.take_hit(99999, hero.position, blow)
	check(bk.ending and not bk.dead and bk.hp == roundi(bk.max_hp * BlackKnight.LEFT) and not bk.is_in_group("foe") and not hero.is_physics_processing(), "30 % of his HP, and no blow takes more: he turns it away, and Lio with it")
	await until(func(): return bk.state == "end_raises", 400)
	check(hero.dir == 0 and bk.position.x > hero.position.x and hero.hp == 1000, "on one knee. He raises his sword,")
	await until(func(): return bk.state == "end_falls" and bk.struck, 200)
	check(bk.friends.size() == 1 and bk.friends[0].braced > 0 and bk.friends[0].held, "and what it meets is Thorga's shield: Not today.")
	await until(func(): return bk.state == "end_looks", 200)
	await frames(30)
	check(bk.friends.size() == 4 and bk.friends.all(func(q): return q.position == q.goal), "Wren, Coralie, Bramble. He looks at the five of them,")
	await until(func(): return bk.state == "end_waits", 300)
	check(hero.dir == 0 and things.call(Lesson.Feet).size() == 1, "and puts Lio's foot right: Left foot forward.")
	await until(func(): return bk.state == "end_gone", 400)
	check(not bk.visible and bk.prints.there.size() > 6 and bk.page.falls_to != Vector2.INF, "Then the blizzard has him, and where he stood a page comes down")
	await until(func(): return level().hud.title == "A draw", 400)
	check(level().hud.title == "A draw" and bk.dead and hero.is_physics_processing(), "nobody has won")
	check(await wait_for("overworld.gd", 900), "and home")


func scorpion() -> void:
	# The Sandshade Scorpion: sand is its element, and glass is Lio's. Where its hot sting comes down the sand melts: glowing it burns, cold it bears him. From
	# below nothing gets through it, and from above nothing can stop on it: so he stands on it as it dives, and behind it as it runs
	Game.go("arena", "start", "sandshade-scorpion")
	await wait_for("arena.gd", 900)
	var it: Sandshade = get_tree().get_first_node_in_group("boss")
	hero = get_tree().get_first_node_in_group("hero")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(kind: Variant) -> Array:
		return it.get_parent().get_children().filter(func(n): return is_instance_of(n, kind) and not n.is_queued_for_deletion())
	var harm := func(of: String) -> int:
		return roundi(it.damage * float(Sandshade.HARM[of]))
	await until(func(): return it.state_at > 0, 100)
	await frames(20)
	check(it.state == "hides" and not it.sprite.visible and it.ridge.visible and not it.is_in_group("foe") and it.sand.visible, "a red desert, and nobody there; but something runs round below the sand, and its sting sticks out")
	await until(func(): return it.state == "rest", 200)
	check(it.sprite.visible and it.is_in_group("foe") and not it.ridge.visible and it.position == Sandshade.SPOT and hero.hp == 1000, "Big bug. Bad bug.")

	var stands := func(off: Vector2, at := Sandshade.SPOT) -> void:
		for q in it.glass.pieces:
			q.buried = -1
		it.glass.pieces.clear()
		it.ray.goes()
		it.ridge.goes()
		if is_instance_valid(it.pit):
			it.pit.queue_free()
		get_tree().call_group("dunes", "goes")
		it.stop_until = 0
		it.state = "none"
		it.roused = false
		it.left_ = 0
		it.global_position = at
		it._rest(100000)
		it.aim = Actor.dir8(off / Dunes.GROUND)
		it.dir = it.aim
		hero.touch_move = Vector2.ZERO
		hero.position = it.position + off
		hero.velocity = Vector2.ZERO
		hero.dir = Actor.dir8(-off)
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.stop_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2, at := Sandshade.SPOT) -> void:
		stands.call(off, at)
		it.attack = move
		it._begin_turn(hero)
	var cold := func(at: Vector2) -> Dunes.Piece:     # a sheet that has cooled
		var p := it.glass.lies(at)
		p.born = Game.now() - 2000
		return p

	does.call("sting", Vector2(20, 50))
	check(it.marker.holds(hero.position) and it.marker.holds(it.at_ + Vector2(72, 0)) and it.marker.tone != Boss.Marker.RED, "Sting: there it will come down, on a ring of 74 px, and one sees it on this sand")
	await until(func(): return hero.hp < 1000, 100)
	var hot: Dunes.Piece = it.glass.pieces[1]
	check(hero.hp == 1000 - harm.call("sting") and hot.at.distance_to(it.at_) < 1.0 and hot.wide() > 60.0 and hot.shown() == 0 and it.position.distance_to(Sandshade.SPOT) > 8.0, "it leaps at him, over its own head (%d), and all that was red melts to a lake" % (1000 - hero.hp))
	hero.safe_until = 0
	hero.hp = 1000
	hero.kb_px = 0
	hero.toss_from = -10000
	hero.position = hot.at + Vector2(58, 0)
	await frames(3)
	check(hero.hp == 1000 - harm.call("burn"), "glowing it burns (%d)" % (1000 - hero.hp))
	it._rest(100000)
	hero.position = Vector2(30, 280)
	await until(func(): return hot.shown() == 5, 100)
	hero.safe_until = 0
	hero.hp = 1000
	hero.kb_px = 0
	hero.position = hot.at
	await frames(6)
	check(hero.hp == 1000 and it.glass.holds(hero.position) == hot, "cold it bears him")
	hot.buried = Game.now()
	await frames(60)
	check(it.glass.pieces.size() == 1 and it.glass.holds(hero.position) == it.glass.pieces[0] and it.glass.holds(hot.at + Vector2(58, 0)) == null, "and when the wind has covered it, there is a sheet in its middle still")
	does.call("sting", Vector2(-60, -30))
	await until(func(): return it.state == "again", 200)
	check(it.glass.pieces.size() == 2 and it.marker.holds(hero.position) and it.left_ == 2, "once more, and there is a second one to come, and a third")
	for quick: bool in [false, true]:
		stands.call(Vector2(210, 90))
		it.roused = quick
		it.turn_i = Sandshade.TURNS[int(quick)].find("sting")
		it.walked = false
		it.since = 0
		it._next(hero)
		check(it.state == "walks", "from far off it comes nearer first,")
		await until(func(): return it.state != "walks", 240)
		check(it.state == "lifts", "and then it stings, even if nobody strikes it (its feet go so fast that it had walked on for ever)")

	does.call("scuttle", Vector2(0, 40))
	check(it.state == "backs", "Scuttle: first it goes back, as far as it takes,")
	await until(func(): return it.state == "scrabbles", 100)
	check(Dunes.far(it.position, Sandshade.SPOT) > 30.0 and it.marker.holds(hero.position) and it.marker.line.length() > Sandshade.LEAST, "and its feet run before it does")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("run"), "it runs him over (%d)," % (1000 - hero.hp))
	var went := []
	for i in 1200:
		if went.is_empty() or went[-1] != it.state:
			went.append(it.state)
		if it.state == "rest":
			break
		hero.position = Vector2(120, 180)
		hero.kb_px = 0
		await get_tree().physics_frame
	check(Sandshade.TRACK.grow(1).has_point(it.position) and went.count("runs") + went.count("dives") >= 3 and "wheels" in went, "on sand it can stop where it likes, turns about, and comes again: three times (%s)" % [went])
	does.call("scuttle", Vector2(0, 90), Vector2(120, 110))
	await until(func(): return it.state == "scrabbles", 100)
	var lies: Dunes.Piece = cold.call(it.position.lerp(hero.position, 0.5))
	full = it.hp
	await until(func(): return it.state == "slips", 200)
	check(lies.cracked > 0, "with glass in its way there is no stopping:")
	var ways := {}
	for i in 40:
		ways[it.dir] = true
		if it.state != "slips":
			break
		await get_tree().physics_frame
	await until(func(): return it.state == "dazed", 100)
	check(ways.size() >= 4 and full - it.hp == roundi(it.max_hp * Sandshade.HURT["crash"]) and it.stars[0].visible, "round and round it goes (%d ways), and over, and lies on its back" % ways.size())
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "there is no glass on its belly (%d)" % (full - it.hp))
	await until(func(): return not lies in it.glass.pieces, 60)
	check(not lies in it.glass.pieces, "and what it has slid over breaks")
	await until(func(): return it.state == "rest", 400)
	check(Sandshade.ROOM.grow(1).has_point(it.position), "then it is on its feet again")

	does.call("dive", Vector2(50, 90))
	await until(func(): return it.state == "digs", 100)
	check(not it.sprite.visible and not it.is_in_group("foe") and it.ridge.visible, "Sand Dive: it is gone, but for a ridge of sand that comes at him")
	await until(func(): return it.state == "comes", 200)
	check(it.marker.holds(hero.position) and it.marker.radius == Sandshade.BURST and it.left_ == 2, "and stops under his feet, in a ring of %d px" % it.marker.radius)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("burst") and it.sprite.visible, "up it comes (%d)" % (1000 - hero.hp))
	does.call("dive", Vector2(50, 90))
	var under: Dunes.Piece = cold.call(hero.position)
	full = it.hp
	await until(func(): return it.state == "stuck", 300)
	check(it.state == "stuck" and hero.hp == 1000 and full - it.hp == roundi(it.max_hp * Sandshade.HURT["bonk"]) and things.call(Dunes.Words).size() == 1, "unless he stands on glass: BONK! (%d)" % (full - it.hp))
	check(it.position.distance_to(under.at) < 5.0 and it.is_in_group("foe") and hero.toss_from > 0 and it.left_ == 0, "its head is through the pane, and Lio goes up in the air, and nothing worse")
	await until(func(): return hero.sprite.position.y == 0.0 and Game.now() > hero.toss_from + Hero.TOSS_MS, 100)
	check(hero.hp == 1000 and Dunes.far(hero.position, it.position) > 20.0, "and comes down beside it")
	await until(func(): return it.state == "rest", 300)
	check(it.glass.pieces.is_empty(), "it gets out, and the pane is gone")

	does.call("lens", Vector2(40, 70))
	await until(func(): return it.state == "burns", 100)
	await frames(2)
	var focused := it.ray.spots.duplicate()
	check(it.ray.visible and it.ray.tip.y < it.position.y - 60.0 and focused.size() == 2 and focused.all(func(p): return Dunes.far(p, hero.position) > Sandshade.BURNT), "The Burning Glass: the sun, through its tail, in two spots")
	await frames(60)
	check(Dunes.far(it.ray.spots[0], hero.position) < Dunes.far(focused[0], hero.position) - 20.0 and Dunes.far(it.ray.spots[0], it.ray.spots[1]) > 60.0, "they come at him from two sides, and never lie in one place")
	check(it.glass.pieces.size() >= 4 and it.glass.pieces.all(func(p): return p.lasts == Dunes.Glass.LASTS[2]), "and each leaves a ribbon of glass (%d pieces)" % it.glass.pieces.size())
	for q in it.glass.pieces:
		q.buried = -1
	it.glass.pieces.clear()
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = it.ray.spots[1] + Vector2(20, 0)
	await frames(2)
	check(hero.hp == 1000 - harm.call("ray"), "it is hot there (%d)" % (1000 - hero.hp))
	hero.position = Vector2(30, 280)
	await until(func(): return it.state == "spent", 300)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(not it.ray.visible and full - it.hp == 50, "till its tail is empty, and it lies there (%d)" % (full - it.hp))
	does.call("lens", Vector2(40, 70))
	await until(func(): return it.state == "burns", 100)
	full = it.hp
	it.ray.spots[0] = it.position + Vector2(0, 34)
	hero.position = it.position + Vector2(0, -40)
	await frames(12)
	check(it.state == "burns", "(not in the first moment)")
	await until(func(): return it.state == "spent", 100)
	check(it.state == "spent" and full - it.hp == roundi(it.max_hp * Sandshade.HURT["ray"]), "led under its own belly, it burns that (%d)" % (full - it.hp))

	stands.call(Vector2(40, 10))
	it._opens(hero)
	hero.position = it.ahead(40.0) + Vector2(0, 12)
	check(it.marker.holds(hero.position) and it.marker.radius == 132.0, "Snip, Snap: its right one first,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("snip") and it.left_ == 2 and things.call(Dunes.Gust).size() == 1, "SNIP (%d), and the sand flies" % (1000 - hero.hp))
	hero.hp = 1000
	hero.kb_px = 0
	hero.position = it.ahead(40.0) + Vector2(0, -12)
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 100)
	check(it.left_ == 0 and hero.hp == 1000 - harm.call("snip"), "and then the left: SNAP")
	await until(func(): return it.state == "rest", 100)
	stands.call(Vector2(0, 60))
	it.hp = it.max_hp / 2
	it._next(hero)
	hero.position = it.ahead(44.0)
	check(it.roused and it.state == "spreads" and it.marker.holds(hero.position), "at half its HP: both at once,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("clap"), "CLACK (%d)" % (1000 - hero.hp))

	does.call("hourglass", Vector2(70, 30))
	it.roused = true
	await until(func(): return it.state == "draws", 200)
	it.flung = 99                                      # (none of its gobs for now)
	hero.position = Sandshade.MIDDLE + Vector2(150, 0)
	await frames(60)
	var came := 150.0 - (hero.position.x - Sandshade.MIDDLE.x)
	check(it.position == Sandshade.MIDDLE and it.shadow.visible == false and came > 24.0, "The Hourglass: it digs itself in, and all the sand runs down to it, and he with it (%d px in a second)" % came)
	hero.position = Sandshade.MIDDLE + Vector2(-128, 0)
	var raft: Dunes.Piece = cold.call(hero.position)
	await frames(60)
	var rode := hero.position.x - Sandshade.MIDDLE.x + 128.0
	check(rode > 6.0 and rode < came * 0.5 and raft.at.distance_to(hero.position) < 4.0, "on a sheet he comes slower, as on a raft (%d px)" % rode)
	hero.position = Sandshade.MIDDLE + Vector2(62, 4)
	check(it.marker.visible and it.marker.holds(hero.position), "one sees how far they reach")
	await until(func(): return hero.hp < 1000, 30)
	check(hero.hp == 1000 - harm.call("snap") and Game.now() < hero.toss_from + Hero.TOSS_MS, "in the middle are its pincers (%d)" % (1000 - hero.hp))
	it.state_at = Game.now() - it._long("draws")
	await until(func(): return it.state == "turns", 100)
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.kb_px = 0
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = raft.at
	var other: Dunes.Piece = cold.call(Vector2(40, 240))
	check(things.call(Dunes.Wave).size() == 2, "then the glass is turned, and all of that sand comes out again, in two waves:")
	await until(func(): return things.call(Dunes.Wave)[0].met, 100)
	await frames(8)
	check(hero.hp == 1000, "on a sheet the first runs through below him,")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("wave") and other.buried > 0, "but it has buried that, and there is the second (%d)" % (1000 - hero.hp))
	await until(func(): return things.call(Dunes.Wave).is_empty(), 200)
	await frames(40)
	check(it.glass.pieces.is_empty() and other.buried > 0, "and there is new sand on all of it")
	does.call("hourglass", Vector2(70, 30))
	await until(func(): return it.state == "draws", 200)
	it.state_at = Game.now() - it._long("draws")
	hero.position = Vector2(200, 200)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("wave"), "without one it is over his head (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "spent", 100)
	check(it.state == "spent", "and it is empty")
	does.call("hourglass", Vector2(0, 100))
	await until(func(): return it.state == "draws", 200)
	await until(func(): return things.call(Dunes.Gob).size() == 1, 100)
	var gob: Dunes.Gob = things.call(Dunes.Gob)[0]
	check(gob.marker.visible and gob.goal.distance_to(hero.position) < 12.0, "and while the sand runs its tail flings molten glass at him,")
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = gob.goal
	var had := [0]
	await until(func(): had[0] = maxi(had[0], 1000 - hero.hp); return gob.landed, 100)
	check(gob.landed and 1000 - hero.hp == harm.call("gob") and it.glass.pieces.any(func(p): return p.at.distance_to(gob.goal) < 1.0), "and where it comes down (%d) there is a sheet" % (1000 - hero.hp))
	var thrown := {}
	for i in 330:
		for g in things.call(Dunes.Gob):
			thrown[g] = true
		hero.position = Vector2(-60, 280)
		hero.hp = 1000
		if it.state != "draws":
			break
		await get_tree().physics_frame
	check(thrown.size() + 0 >= 5, "six of them (%d after the first)" % (thrown.size() - 1))

	# wherever Lio stands, it gets at him
	var safe := []
	for at: Vector2 in [Vector2(-74, 42), Vector2(314, 42), Vector2(-74, 302), Vector2(314, 302), Vector2(120, 42), Vector2(-74, 170), Vector2(314, 170), Vector2(6, 92), Vector2(234, 212)]:
		for move: String in ["sting", "scuttle", "dive", "lens"]:
			does.call(move, at - Sandshade.SPOT)
			if move == "sting":                        # (it walks up to him before)
				it.global_position = it._stand(at.move_toward(Sandshade.MIDDLE, 74.0))
				it._aims_at(hero)
			for i in 520:
				hero.position = at
				hero.kb_px = 0
				if hero.hp < 1000 or it.state == "rest":
					break
				await get_tree().physics_frame
			if hero.hp == 1000:
				safe.append([move, at, it.global_position])
	for at: Vector2 in [Vector2(120, 302), Vector2(-74, 42), Vector2(314, 302)]:
		does.call("hourglass", at - Sandshade.SPOT)
		await until(func(): return it.state == "draws", 200)
		hero.position = at
		await frames(70)
		var drawn := hero.position.distance_to(at)
		it.state_at = Game.now() - it._long("draws")
		for i in 130:
			hero.position = at
			hero.kb_px = 0
			if hero.hp < 1000:
				break
			await get_tree().physics_frame
		if hero.hp == 1000 or drawn < 6.0:
			safe.append(["hourglass", at, drawn])
	check(safe.is_empty(), "wherever Lio keeps to, all of it reaches him %s" % [safe])

	stands.call(Vector2(0, 30))
	it.hp = 5
	it.state = "dazed"
	it.take_hit(40, hero.position, blow)
	check(it.dead and it.flips, "it falls, off its back first")
	await until(func(): return is_instance_valid(it.freed), 600)
	check(it.freed != null and it.freed.entry["name"] == "A Small Scorpion" and it.freed.position != Vector2.ZERO, "the shadow burns off: a normal-sized scorpion, beside Lio, not behind him")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(level().hud.title == "Cleansed!" and not it.ray.visible and not it.ridge.visible, "It's my catchphrase. Let me have it.")
	await until(func(): return it.freed.frame >= 2 * it.freed.hframes, 300)
	check(level() != null and level().get_script().resource_path.ends_with("arena.gd"), "there is time to see it scuttle under a rock")
	check(await wait_for("overworld.gd", 900), "and home")


func golem() -> void:
	# its own fight: it makes, and never finishes, so Lio finishes; the great swords in the floor
	Game.return_area = "mae-house"
	Game.go("arena", "start", "cinder-golem")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: CinderGolem = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Cinder Golem" and it.max_hp == CinderGolem.HP, "the Cinder Golem has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(what: Variant) -> Array: return it.get_parent().get_children().filter(func(n): return is_instance_of(n, what) and not n.is_queued_for_deletion())
	var harm := func(move: String) -> int: return roundi(it.damage * float(CinderGolem.HARM[move]))
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "works" and it.position == CinderGolem.SPOT and it.anvil.position == CinderGolem.SPOT - CinderGolem.BEHIND and it.crucible.how == "hangs", "it stands at its anvil, below its crucible, and has not seen him")
	var klangs := 0
	for i in 200:
		var n: int = it.left_
		await get_tree().physics_frame
		klangs += int(it.state == "works" and it.left_ < n)
		if it.state == "throws":
			break
	check(klangs == 3 and it.rays[0].holds(hero.position) and it.rays.filter(func(m): return m.visible).size() == CinderGolem.AT_ONCE[0], "KLANG. KLANG. KLANG. (%d) Then it sees him, tears a handful of swords out of its belly, and throws them" % klangs)
	await until(func(): return hero.hp < 1000, 100)
	var first: Smithy.Sword = it.swords()[0]
	check(hero.hp == 1000 - harm.call("sword") and first.hot(), "one of them at him (%d), and there it sticks, and glows" % (1000 - hero.hp))
	it._rest(100000)
	await until(func(): return hero.kb_px == 0.0, 60)
	hero.position = first.position + Vector2(20, 2)
	full = it.hp
	hero.touch_attack = true
	await until(func(): return first.done >= 0, 60)
	check(first.done >= 0 and things.call(Dunes.Words).any(func(w): return w.text == "TING!"), "one blow of Lio's, TING!, and it is done")
	await until(func(): return it.hp < full, 200)
	check(full - it.hp == roundi(it.max_hp * CinderGolem.HURT["sword"]) and not is_instance_valid(first), "and flies home (%d)" % (full - it.hp))

	var stands := func(off: Vector2, at := CinderGolem.SPOT) -> void:         # as at the beginning of a move
		it._rest(100000)
		it._dark()
		it.pops_.clear()
		for g in it.greats:
			g.ends()
		for s: Smithy.Sword in it.swords():
			s.queue_free()
		for n in things.call(Smithy.Fire) + things.call(Smithy.Splinter) + things.call(Smithy.Drop):
			n.queue_free()
		it.position = at
		it.anvil._turns(Smithy.Anvil.STANDS)
		it.anvil.bar = -1
		it.anvil.position = at - CinderGolem.BEHIND
		hero.position = at + off
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2, at := CinderGolem.SPOT) -> void:
		stands.call(off, at)
		it.attack = move
		it._begin_turn(hero)

	does.call("swords", Vector2(-60, 80))
	await until(func(): return it.state == "rest" or hero.hp < 1000, 300)
	hero.position = Vector2(200, 270)
	hero.kb_px = 0
	hero.safe_until = Game.now() + 100000
	var handfuls: int = CinderGolem.THROWS[0] * CinderGolem.AT_ONCE[0]
	await until(func(): return it.state == "rest" and it.swords().size() == handfuls and it.swords().all(func(s): return s.stuck >= 0), 400)
	var made := it.swords()
	check(made.size() == handfuls and handfuls == 9, "Half-made Swords: %d of them, in %d handfuls" % [made.size(), CinderGolem.THROWS[0]])
	await until(func(): return made.all(func(s): return s.scrap()), 300)
	await frames(2)
	check(made.all(func(s): return s.scrap() and not s.is_in_group("foe")), "what nobody finishes goes black, and is scrap, in nobody's way")
	full = it.hp
	made[0].take_hit(10, hero.position, blow)
	check(made[0].done < 0, "too late")
	for i in 8:
		Smithy.Sword.thrown(it, it.position, 40.0, Vector2(-40 + 40 * i, 280)).stuck = Game.now() - 9000 + i
	it.scraps()
	await frames(2)
	check(it.swords().size() == Smithy.Sword.MOST, "there are never more than %d of them" % Smithy.Sword.MOST)

	does.call("anvil", Vector2(-50, 100))
	await until(func(): return it.state == "lifts", 60)
	check(it.anvil.how == Smithy.Anvil.HELD and not it.anvil.sprite.visible and not it.anvil.is_in_group("foe"), "The Anvil: up it goes,")
	await until(func(): return it.state == "hunts", 100)
	await frames(50)
	check(it.anvil.how == Smithy.Anvil.UP and it.anvil.position.distance_to(hero.position) < 3.0 and it.marker.holds(hero.position), "out of the picture, and its shadow is over him")
	hero.touch_move = Vector2(0.9, 0.3).normalized()
	await frames(16)
	check(it.anvil.position.distance_to(hero.position) > 3.0, "it follows, a bit slower than he runs")
	hero.touch_move = Vector2.ZERO
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("anvil") and it.marker.radius == CinderGolem.UNDER, "and down it comes: KLANG! (%d)" % (1000 - hero.hp))
	await frames(3)
	check(it.anvil.how == Smithy.Anvil.UP and it.state == "hunts" and it.falls == CinderGolem.FALLS[0] - 1, "and up it jumps again, and is after him")
	await until(func(): return it.state == "forges", 400)
	check(it.position.distance_to(it.anvil.position + CinderGolem.BEHIND) < 2.0 and it.dir == 2 and it.anvil.bar == 0, "Two at One Anvil: there it stands, and a bar lies on it")
	var a := it.anvil.position
	var cross := [a + Vector2(50, 0), a + Vector2(-50, 0), a + Vector2(0, 32), a + Vector2(0, -32)]
	var aslant := [a + Vector2(40, 20), a + Vector2(-40, 20), a + Vector2(40, -20), a + Vector2(-40, -20)]
	var red := func(p: Vector2) -> bool: return it.rays.any(func(m): return m.visible and m.holds(p))
	check(cross.all(red) and not aslant.any(red), "a cross of fire, straight,")
	it.anvil.take_hit(10, a, blow)
	check(it.anvil.bar == 0, "(before its blow the bar takes none of his)")
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.position = a + Vector2(40, 0)
	hero.kb_px = 0
	hero.hp = 1000
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("ray") and things.call(Smithy.Fire).size() == 1, "it burns whoever stands in it (%d)" % (1000 - hero.hp))
	hero.kb_px = 0
	hero.position = a + Vector2(-34, 16)
	hero.hp = 1000
	await until(func(): return it.stroke == 1 and it.state == "forges", 100)
	check(aslant.all(red) and not [cross[0], cross[1], cross[2]].any(red), "and then aslant")
	it.anvil.take_hit(10, hero.position, blow)
	check(it.anvil.bar == 1, "after each of its blows it takes one of his: TING!")
	it.anvil.take_hit(10, hero.position, blow)
	check(it.anvil.bar == 1, "one")
	hero.position = a + Vector2(0, 40)
	await until(func(): return it.anvil.takes(), 100)
	full = it.hp
	it.anvil.take_hit(10, hero.position, blow)
	check(it.state == "gapes" and it.anvil.bar == -1 and not it.rays.any(func(m): return m.visible), "TING! It is done, the first thing that ever was, here")
	await until(func(): return it.state == "dazed", 200)
	check(it.state == "dazed" and full - it.hp == roundi(it.max_hp * CinderGolem.HURT["forge"]) and it.stars[0].visible, "and drives home: there it sits (%d)" % (full - it.hp))
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "and has nothing to set against him (%d)" % (full - it.hp))
	stands.call(Vector2(-50, 60))
	it.anvil.position = Vector2(296, 262)
	it.attack = "anvil"
	it._begin_turn(hero)
	check(it.state == "calls", "is its anvil far away, it beats its chest,")
	await until(func(): return it.anvil.coming, 60)
	await until(func(): return it.state == "lifts", 400)
	check(it.state == "lifts" and it.anvil.how == Smithy.Anvil.HELD and it.position.distance_to(CinderGolem.SPOT) < CinderGolem.BESIDE + 4.0, "and it comes to it, hop by hop (%d px)" % it.position.distance_to(CinderGolem.SPOT))
	does.call("anvil", Vector2(-50, 100))
	await until(func(): return it.state == "forges", 600)
	hero.position = Vector2(200, 280) if it.anvil.position.x < 120.0 else Vector2(40, 280)
	var blows := 0
	for i in 400:
		var n: int = it.stroke
		await get_tree().physics_frame
		blows += int(it.stroke > n)
		if it.state != "forges":
			break
	check(it.state == "draws" and it.anvil.bar == -1 and blows == CinderGolem.STROKES[0], "with none of his blows (%d of its own) it throws that away, too" % blows)

	does.call("anvil", Vector2(34, 8))
	await until(func(): return it.state == "hunts", 200)
	full = it.hp
	for i in 200:
		if Game.now() - it.state_at < CinderGolem.FOLLOWED[0]:
			hero.position = it.position + Vector2(34, 8)
		else:
			hero.touch_move = Vector2(0, 1)            # (down is the short way out of its ring)
		await get_tree().physics_frame
		if it.state != "hunts":
			break
	hero.touch_move = Vector2.ZERO
	check(it.state == "bonked" and hero.hp == 1000 and full - it.hp == roundi(it.max_hp * CinderGolem.HURT["bonk"]), "with the golem below it: BONK! (%d)" % (full - it.hp))
	await until(func(): return it.state == "stub", 100)
	await until(func(): return it.anvil.how == Smithy.Anvil.STANDS, 100)
	check(it.stars[0].visible and Smithy.far(it.anvil.position, it.position) > 20.0, "its head is in its shoulders, and the anvil lies beside it")
	await until(func(): return it.state == "rest", 400)
	check(it.up[0] == "idle" or it.up[0] == "pop", "till it pops out again")

	does.call("bellows", Vector2(10, 60))
	full = it.hp
	await frames(20)
	var was := hero.position
	await frames(10)
	check(hero.position.y < was.y and it.marker.holds(hero.position) and it.draught.blows, "Bellows: it breathes in, and all is drawn to it")
	it.take_hit(10, hero.position, blow)
	check(it.state == "breathes", "(its grate is shut)")
	await until(func(): return it.gapes_open(), 100)
	full = it.hp
	it.take_hit(10, it.position + Vector2(0, -30), blow)
	check(it.state == "breathes", "(and from behind it doesn't matter)")
	full = it.hp
	it.take_hit(10, hero.position, blow)
	check(it.state == "chokes" and full - it.hp == 10 + roundi(it.max_hp * CinderGolem.HURT["choke"]), "one blow into its open grate slams it shut (%d)" % (full - it.hp))
	await until(func(): return it.state == "dazed", 100)
	check(hero.hp == 1000, "and it chokes on what was to come out")
	does.call("bellows", Vector2(10, 60))
	hero.safe_until = Game.now() + 100000              # (this one is not for him)
	var old := Smithy.Sword.thrown(it, it.position, 40.0, it.position + Vector2(-6, 50))
	old.born -= 1000
	await frames(2)
	hero.safe_until = 0
	old.stuck = Game.now() - 9000
	old.remove_from_group("foe")
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("blast") and things.call(Smithy.Blast).size() == 1, "else it does come out (%d)" % (1000 - hero.hp))
	check(old.hot() and old.is_in_group("foe"), "and what lay there black glows again")

	stands.call(Vector2(40, 6))
	it.left_ = 1
	it.attack = "klang"
	it._aims_at(hero)
	it._enter("raises")
	check(it.marker.holds(hero.position), "whoever comes too near gets the hammer")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("klang"), "KLANG! (%d)" % (1000 - hero.hp))
	stands.call(Vector2(60, 130))
	it.turn_i = CinderGolem.TURNS[0].find("klang")
	it._next(hero)
	check(it.attack == "klang" and it.state == "walks" and Smithy.far(hero.position, it.position) > CinderGolem.HAMMERS, "and when it is its hammer's turn it comes for him, wherever he is:")
	var klangs_ := 0
	var had := 0
	for i in 600:
		var before_ := it.struck
		var hp_ := hero.hp
		await frames(1)
		klangs_ += int(it.struck and not before_ and it.state == "strikes")
		had += int(hero.hp < hp_)
		if it.state == "rest":
			break
	check(klangs_ == CinderGolem.BLOWS[0] and had >= 1, "KLANG! KLANG! (%d of %d)" % [had, klangs_])

	stands.call(Vector2(-70, 100))
	it.hp = it.max_hp / 2
	it._next(hero)
	check(it.roused and it.state == "beats", "at half its HP it beats its own chest")
	for i in 3:
		Smithy.Sword.thrown(it, it.position, 40.0, Vector2(50 + 60 * i, 250)).born -= 1000
	await frames(2)
	it._rest(0)
	it.turn_i = 0
	await until(func(): return it.state == "goes", 60)
	check(it.attack == "great" and it.swords().all(func(s): return s.melts >= 0), "The Great Sword: all that lies there flies into the crucible")
	it.position = CinderGolem.HAUL
	hero.position = Vector2(60, 230)
	await until(func(): return it.state == "hauls", 100)
	check(it.dir == 6 and [-6.0, 120.0, 246.0].all(func(x): return red.call(Vector2(x, 250)) and red.call(Vector2(x - 40, 103))) and not red.call(Vector2(60, 230)), "it pulls its chain, and the three moulds in the floor show where the iron will run")
	var great: Smithy.Great = it.greats[1]
	await until(func(): return it.state == "pours" and great.rows() > 60.0, 100)
	check(great.burns(Vector2(120, 100)) and not great.burns(Vector2(120, 250)) and it.greats[0].burns(Vector2(80, 47)) and it.greats[0].rows() == 0.0, "down it runs, and by its channel to the others")
	check(it.greats.all(func(g): return absf(it.anvil.position.x - g.middle) > 40.0) and it.swords().is_empty(), "and the anvil has hopped out of its way")
	hero.position = Vector2(110, 250)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("iron"), "(%d)" % (1000 - hero.hp))
	await until(func(): return hero.kb_px == 0.0, 60)
	check(hero.position.x < 104.0, "and it drives him out to his side (%d)" % hero.position.x)
	hero.position = Vector2(92, 250)
	hero.hp = 1000
	hero.safe_until = Game.now() + 100000
	await until(func(): return it.state == "strikes", 400)
	check(it.position.x > 150.0 and it.at_ == Vector2(120, 250) and it.greats.all(func(g): return g.flaws.size() == 3), "it hammers where Lio is")
	await frames(8)
	check(things.call(Smithy.Fire).size() == 1 and things.call(Smithy.Drop).size() == CinderGolem.DROPS, "and there is fire to both sides, and drops of iron fly up")
	hero.touch_attack = true
	await until(func(): return great.done[2], 60)
	check(great.done == [false, false, true] and not great.burns(Vector2(120, 250)) and great.burns(Vector2(120, 196)), "a blow of his on a flaw, and that part of it is steel, and bears him")
	full = it.hp
	for i in 2:
		hero.position = Vector2(92, Smithy.Great.FLAWS[i])
		await frames(20)
		hero.dir = 0
		hero.touch_attack = true
		await until(func(): return great.done[i], 80)
	check(great.rose >= 0 and it.state == "gapes", "all three: it is done,")
	full = it.hp
	await until(func(): return it.state == "bonked", 200)
	check(full - it.hp == roundi(it.max_hp * CinderGolem.HURT["great"]) and it.state == "bonked", "it goes up, and comes down on the golem: KLANG! (%d)" % (full - it.hp))
	await until(func(): return not great.visible, 100)
	check(great.flaws.is_empty() and not great.burns(Vector2(120, 150)) and it.greats[0].there() and it.greats[2].there(), "and that mould is empty; two are left")
	await until(func(): return it.state in ["goes", "shakes"], 400)
	check(it.state in ["goes", "shakes"] and it.at_.x != 120.0, "and on it goes with them")

	does.call("great", Vector2(-70, 40), Vector2(150, 100))
	hero.position = Vector2(50, 180)
	hero.safe_until = Game.now() + 100000
	await until(func(): return it.greats.all(func(g): return g.there() and g.rows() > 230.0), 400)
	for g in it.greats:
		g.began = Game.now() - 8650
	it.greats[1].done[2] = true
	await until(func(): return it.state == "shakes", 400)
	check(great.heat() == 4 and it.rays.filter(func(m): return m.visible).size() == 8 and red.call(Vector2(130, 196)) and not red.call(Vector2(120, 250)) and not great.burns(Vector2(120, 196)), "gone black: it shakes its head,")
	hero.position = Vector2(130, 196)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("splinter") and not it.greats.any(func(g): return g.visible), "and smashes them, as it does with all: flaw by flaw they burst (%d)" % (1000 - hero.hp))
	hero.safe_until = Game.now() + 100000
	var flown := {}
	for i in 60:
		for n: Smithy.Splinter in things.call(Smithy.Splinter):
			flown[n.get_instance_id()] = roundi(n.fast)
		await get_tree().physics_frame
	var speeds := {}
	for v in flown.values():
		speeds[v] = true
	check(flown.size() >= 28 and speeds.size() > 12, "into splinters that fly any way they like (%d), each at its own speed (%d)" % [flown.size(), speeds.size()])
	stands.call(Vector2(60, 60))
	Smithy.Splinter.flies(it, Vector2(300, 170), 0.0, 200.0)
	var bit: Smithy.Splinter = things.call(Smithy.Splinter).back()
	await until(func(): return bit.way.x < 0.0, 60)
	check(bit.left == 0 and bit.way.x < 0.0, "once they go off a wall,")
	Smithy.Splinter.flies(it, hero.position - Vector2(50, 0), 0.0, 150.0)
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("splinter"), "and they hurt (%d)" % (1000 - hero.hp))

	# wherever Lio stands, it gets at him
	var safe := []
	for at: Vector2 in [Vector2(-74, 42), Vector2(314, 42), Vector2(-74, 302), Vector2(314, 302), Vector2(120, 42), Vector2(-74, 170), Vector2(314, 170), Vector2(6, 92), Vector2(234, 212)]:
		for move: String in ["swords", "anvil", "bellows", "klang", "great"]:
			var from := it._stand(at.move_toward(Vector2(120, 170), 74.0))
			if move == "klang":                        # (that is for whoever comes near it)
				from = it._stand(at + Vector2(38 if at.x < 120.0 else -38, 4))
				if Smithy.far(at, from) > CinderGolem.NEAR:
					continue
			it.roused = false
			if move == "klang":
				stands.call(at - from, from)
				it.left_ = 1
				it.attack = move
				it._aims_at(hero)
				it._enter("raises")
			elif move == "great":
				does.call(move, at - from, CinderGolem.HAUL)
			else:
				does.call(move, at - from, from)
			for i in 900:
				hero.position = at
				hero.kb_px = 0
				if hero.hp < 1000 or it.state == "rest" and it.state_at > Game.now() and things.call(Smithy.Splinter).is_empty():
					break
				await get_tree().physics_frame
			if hero.hp == 1000:
				safe.append([move, at, it.position])
			await until(func(): return it.state == "rest", 200)
	check(safe.is_empty(), "wherever Lio keeps to, all of it reaches him %s" % [safe])

	stands.call(Vector2(0, 30))
	hero.safe_until = Game.now() + 100000
	for i in 3:
		Smithy.Sword.thrown(it, it.position, 40.0, Vector2(50 + 60 * i, 250)).born -= 1000
	await frames(2)
	it.hp = 5
	it.take_hit(40, hero.position, blow)
	check(it.dead and not it.marker.visible, "it falls on its knees")
	await until(func(): return is_instance_valid(it.freed), 600)
	check(it.freed != null and it.freed.entry["name"] == "The Forge Warden" and not is_instance_valid(it.anvil), "the shadow burns off: the Forge Warden, by its anvil")
	check(it.swords().all(func(s): return s.done >= 0), "and all that it never finished is done")
	await until(func(): return level().hud.title == "Cleansed!", 300)
	check(level().hud.title == "Cleansed!", "It wags its chain")
	await until(func(): return it.crucible.how == "cracks", 300)
	check(it.crucible.how == "cracks" and level().get_script().resource_path.ends_with("arena.gd"), "and then the great crucible cracks")
	check(await wait_for("overworld.gd", 900), "and home")


func drake() -> void:
	# its own fight: it is too heavy to fly, and Lio takes the weight off it; the loose floor, the lava round it
	Game.return_area = "mae-house"
	Game.go("arena", "start", "magma-drake")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: MagmaDrake = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Magma Drake" and it.max_hp == MagmaDrake.HP, "the Magma Drake has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(what: Variant) -> Array: return it.get_parent().get_children().filter(func(n): return is_instance_of(n, what) and not n.is_queued_for_deletion())
	var said := func(what: String) -> bool: return things.call(Dunes.Words).any(func(w): return w.text == what)
	var harm := func(move: String) -> int: return roundi(it.damage * float(MagmaDrake.HARM[move]))
	var weight := func(how: String) -> int: return roundi(it.max_hp * float(MagmaDrake.HURT[how]))
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "sleeps" and it.position == MagmaDrake.SPOT and it.coil.visible and not it.sprite.visible, "it sleeps, coiled round the Beacon")
	full = it.hp
	it.take_hit(50, it.position, blow)
	check(it.hp == full, "(too deep for a sword)")
	var opened := await until(func(): return it.coil.frame == 4, 100)
	check(opened and await until(func(): return it.coil.frame == 5, 60), "it opens an eye, and lifts its head")
	await until(func(): return it.state == "crouches", 120)
	check(it.sprite.visible and it.stove.visible and it.attack == "whump", "gets up, and means to fly")

	var stands := func(off: Vector2, at := Vector2(120, 170)) -> void:        # as at the beginning of a move
		for n in get_tree().get_nodes_in_group("crater"):
			n.queue_free()
		it.keys.parts()
		it.stream.on = false
		it.shore.visible = false
		it._rest(100000)
		it.position = at
		it.walked = true
		hero.set_physics_process(true)
		hero.position = at + off
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, off: Vector2, at := Vector2(120, 170)) -> void:
		stands.call(off, at)
		it.attack = move
		it._begin_turn(hero)

	# Flap, Flap, WHUMP
	does.call("whump", Vector2(30, 60))
	await until(func(): return it.state == "hangs", 60)
	await frames(60)
	check(it.lift > 30.0 and it.marker.visible and it.marker.position.distance_to(hero.position) < 3.0, "Flap, Flap, WHUMP: it hangs there, %d px up, and its ring is under him" % it.lift)
	full = it.hp
	it.take_hit(50, hero.position, blow)
	check(it.hp == full, "(up there no sword reaches it)")
	check(hero.position == Vector2(150, 230) and not it.is_in_group("foe"), "(and is in nobody's way)")
	hero.touch_move = Vector2(0, -1)
	await frames(24)
	var behind := it.marker.position.distance_to(hero.position)
	hero.touch_move = Vector2.ZERO
	check(behind > 2.0, "it follows, a bit slower than he runs (%.1f px behind)" % behind)
	await until(func(): return it.state == "strains", 100)
	var gold: Vector2 = it.keys.stone()
	check(it.keys.gold >= 0 and Crater.far(gold, it.at_) >= MagmaDrake.STONE[0] and Crater.far(gold, it.at_) <= MagmaDrake.STONE[1] and it.keys.slab.size() >= 3 and it.glints.spots.size() == 1, "one stone is golden, and %d hang together with it" % it.keys.slab.size())
	check(it.shore.visible, "and the rock's rim shows where the lava will come")
	hero.position = it.at_ + Vector2(0, 2)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("whump") and said.call("WHUMP!") and it.flood.visible, "WHUMP! (%d)" % (1000 - hero.hp))
	var wells := get_tree().get_nodes_in_group("spout")
	check(wells.size() == MagmaDrake.SPOUTS[0] and wells[0].position.distance_to(hero.position) < 30.0, "the lake finds %d ways up between the stones, the first right by him" % wells.size())
	hero.hp = 1000
	hero.safe_until = 0
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.kb_px = 0
	hero.position = wells[0].position
	var reached := 0
	for i in 60:
		await get_tree().physics_frame
		reached = maxi(reached, it.flood.reach())
	check(reached == 46, "the rock dips, and the lava comes over its rim, %d px in" % reached)
	check(hero.hp == 1000 - harm.call("spout"), "and up it comes, under him (%d)" % (1000 - hero.hp))
	check(await until(func(): return it.state == "hangs", 100) and it.flaps == 1 and not it.flood.visible, "the lava runs back; and the Drake tries it once more")

	does.call("whump", Vector2(30, 60))
	await until(func(): return it.state == "strains", 200)
	hero.position = Vector2(-60, 278)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("flood"), "whoever stands on the rim then burns (%d)" % (1000 - hero.hp))

	does.call("whump", Vector2(30, 60))
	await until(func(): return it.state == "strains", 200)
	gold = it.keys.stone()
	hero.position = gold
	full = it.hp
	await until(func(): return hero.sprite.position.y < 0.0, 100)
	check(things.call(Crater.Throw).size() == 1 and it.state == "whumps", "on the golden stone he goes up,")
	var peak := 0.0
	for i in 60:
		await get_tree().physics_frame
		peak = minf(peak, hero.sprite.position.y)
		if it.hp < full:
			break
	check(peak < -90.0 and it.state == "flattened" and full - it.hp == weight.call("krak") and said.call("KRAK!"), "%d px, and comes down on its back: KRAK! (%d)" % [-peak, full - it.hp])
	check(it.stars[0].visible, "there it lies, flat")
	await until(func(): return things.call(Crater.Throw).is_empty(), 100)
	check(hero.hp == 1000 and hero.sprite.position.y == 0.0 and hero.position.distance_to(it.position) > 24.0 and hero.is_physics_processing(), "and he stands beside it, and nothing has happened to him")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "it has nothing to set against him (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 300)
	check(it.state == "rest", "till it gets up")

	var safe := []
	for at: Vector2 in [Vector2(-62, 48), Vector2(302, 48), Vector2(-62, 284), Vector2(302, 284), Vector2(-20, 230), Vector2(262, 110)]:
		does.call("whump", at - Vector2(120, 170))
		await until(func(): return it.state == "whumps", 400)
		hero.position = at
		await until(func(): return hero.hp < 1000, 30)             # (before the lake comes up under him)
		if hero.hp == 1000:
			safe.append(at)
	check(safe.is_empty(), "wherever he keeps to, the ring or the lake gets at him %s" % [safe])
	stands.call(Vector2(-280, 60), Vector2(260, 160))
	it.turn_i = 1
	it.walked = false
	it._next(hero)
	check(it.attack == "whump" and it.state == "crouches", "is he at the other end of the rock, it hops over to him:")
	await until(func(): return it.state == "whumps", 400)
	check(it.position.distance_to(hero.position) < 60.0 and it.turn_i == 1, "(%d px from him)" % it.position.distance_to(hero.position))

	# Lava Breath
	does.call("breath", Vector2(60, 20))
	await until(func(): return it.state == "breathes", 100)
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("lava") and it.stream.on, "Lava Breath (%d)" % (1000 - hero.hp))
	does.call("breath", Vector2(60, 20))
	hero.hp = 1000
	full = it.hp
	var spun := 0.0
	for i in 400:                                      # he runs round it, the one way
		var a := (hero.position - it.position).angle()
		hero.touch_move = Vector2.from_angle(a + PI / 2.0 + 0.1)
		await get_tree().physics_frame
		spun = maxf(spun, absf(it.wound))
		if it.state == "topples":
			break
	hero.touch_move = Vector2.ZERO
	check(it.state == "topples" and spun > 2.0 and hero.hp == 1000, "all that weight goes round after him, %.1f of a half turn, and it loses its balance" % (spun / PI))
	check(things.call(Crater.Puddle).size() > 5, "(%d puddles lie there)" % things.call(Crater.Puddle).size())
	await until(func(): return it.state == "turtle", 60)
	check(full - it.hp == weight.call("turtle") and it.stars[0].visible, "on its back, like a turtle (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 300)
	check(it.state == "rest", "till it rolls over")
	does.call("breath", Vector2(60, 20))
	for i in 700:                                      # to and fro he doesn't
		var a := (hero.position - it.position).angle()
		hero.touch_move = Vector2.from_angle(a + PI / 2.0 * (1 if i / 50 % 2 else -1))
		hero.safe_until = Game.now() + 1000
		await get_tree().physics_frame
		if it.state == "topples" or it.state == "coughs":
			break
	hero.touch_move = Vector2.ZERO
	check(it.state == "coughs", "to and fro it keeps it, till it has no more: COFF!")
	stands.call(Vector2(60, 0))
	var wet := things.call(Crater.Puddle).size() as int
	Crater.Puddle.lies(it, hero.position)
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("puddle") and wet == 0, "what stays of it burns (%d)" % (1000 - hero.hp))
	var last: Crater.Puddle = things.call(Crater.Puddle)[0]
	await until(func(): return not last.hot(), 200)
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = last.position
	await frames(40)
	check(hero.hp == 1000, "for a while")

	# The Tail
	does.call("club", Vector2(70, 10))
	await until(func(): return it.state == "winds", 100)
	check(absi(wrapi(it.dir * 2 - Actor.dir8((hero.position - it.position) / Crater.GROUND) * 2, -8, 8)) == 8, "The Tail: it turns its back on him,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("club") and said.call("THUMP!"), "and its club comes down on him: THUMP! (%d)" % (1000 - hero.hp))
	hero.safe_until = Game.now() + 100000
	check(await until(func(): return it.state == "winds", 100), "and once more;")
	await until(func(): return it.state == "stuck", 100)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "and is stuck (%d)" % (full - it.hp))
	var missed := []
	for i in 8:
		does.call("club", Vector2.from_angle(i * PI / 4.0 + 0.2) * Vector2(66, 40))
		await until(func(): return it.state == "clubs", 150)
		if not it.marker.holds(hero.position) and not it.lane.holds(hero.position):
			missed.append(i)
	check(missed.is_empty(), "from wherever he stands (%s)" % str(missed))

	# Out of Its Skin
	stands.call(Vector2(0, 70), Vector2(120, 150))
	it.hp = it.max_hp / 3
	it.take_hit(5000, hero.position, blow)
	check(not it.dead and it.hp == int(it.max_hp * 0.3), "in its coat it can't die")
	it.walked = false
	it._next(hero)
	check(it.state == "sheds" and not it.roused, "at half its strength it goes dark")
	await until(func(): return it.marker.visible, 40)
	check(it.marker.radius == MagmaDrake.BURST, "(%d px round it that's red)" % it.marker.radius)
	await until(func(): return it.roused, 150)
	it.every = 1000000                                 # (the lake waits)
	check(it.roused and said.call("KRAAAK!") and things.call(Crater.Lump).size() == MagmaDrake.PIECES and things.call(Crater.OldTail).size() == 1, "cracks, and bursts, and out it comes")
	hero.safe_until = Game.now() + 1000
	var rocks := func() -> Array: return get_tree().get_nodes_in_group("rubble")
	await until(func(): return rocks.call().size() == MagmaDrake.STAY, 100)
	check(rocks.call().size() == MagmaDrake.STAY, "%d pieces of its mountain stay there" % rocks.call().size())
	await until(func(): return it.state == "rest", 100)
	it._rest(100000)
	var old: Crater.OldTail = things.call(Crater.OldTail)[0]
	hero.position = old.position + Vector2(-40, 20)
	hero.hp = 1000
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("tail"), "and its old tail hasn't noticed: it hops after him (%d)" % (1000 - hero.hp))
	old.take_hit(20, hero.position, blow)
	await frames(2)
	check(things.call(Crater.OldTail).is_empty(), "one blow, and it has")

	# Swoop
	var clears := func() -> void:
		for r: Crater.Rubble in rocks.call():
			r.remove_from_group("rubble")
			r.queue_free()
		await frames(2)
	await clears.call()
	does.call("swoop", Vector2(-60, 60), Vector2(150, 130))
	await until(func(): return it.state == "hovers", 60)
	await until(func(): return it.state == "swoops", 100)
	check(it.lane.holds(hero.position) and it.lift > 10.0, "Swoop: now it does fly, right through him")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("swoop"), "(%d)" % (1000 - hero.hp))
	hero.position = Vector2(120, 250)
	hero.safe_until = Game.now() + 100000
	await until(func(): return it.state == "pants" or it.state == "dazed", 900)
	check(it.state == "pants" and it.keys.gold >= 0, "four times; then it sits there and pants, on a loose stone")
	full = it.hp
	hero.position = it.keys.stone()
	await until(func(): return it.state == "flung", 20)
	check(it.state == "flung", "and Lio steps on its other end:")
	peak = 0.0
	for i in 80:
		await get_tree().physics_frame
		peak = maxf(peak, it.lift)
		if it.state == "dazed":
			break
	check(peak > 60.0 and it.state == "dazed" and full - it.hp == weight.call("flung"), "%d px up, and down again (%d)" % [peak, full - it.hp])
	await clears.call()
	does.call("swoop", Vector2(80, 0), Vector2(70, 180))
	Crater.Rubble.stands(it, Vector2(180, 180), 1)
	hero.safe_until = Game.now() + 100000
	full = it.hp
	await until(func(): return it.state == "bonks", 300)
	check(it.state == "bonks" and said.call("BONK!") and full - it.hp == weight.call("bonk"), "with a rock behind him: BONK! (%d)" % (full - it.hp))
	check(rocks.call().is_empty(), "and that one is gone")
	does.call("swoop", Vector2(-70, 0), Vector2(130, 108))
	hero.safe_until = Game.now() + 100000
	await until(func(): return it.state == "bonks" or it.state == "skids", 600)
	check(it.state == "bonks", "a column does it, too, and stands")

	# PFFFFT
	does.call("puff", Vector2(56, 0), Vector2(110, 180))
	hero.hp = 1000
	await until(func(): return it.state == "jets", 100)
	var was := it.position
	check(it.stream.on and said.call("PFFFFT!"), "PFFFFT!")
	await until(func(): return hero.hp < 1000, 30)
	check(hero.hp == 1000 - harm.call("jet"), "a breath of fire (%d)" % (1000 - hero.hp))
	await until(func(): return it.state != "jets", 200)
	check(it.position.x < was.x - 40.0, "and away it goes, the other way, %d px" % (was.x - it.position.x))
	await until(func(): return it.state == "fills", 60)
	check(it.left_ == 2, "once more;")
	it.left_ = 1
	for p in things.call(Crater.Puddle):
		p.queue_free()
	hero.hp = 1000
	hero.kb_px = 0
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.position = Vector2(140, 215)
	hero.safe_until = 0
	await until(func(): return it.state == "jets", 60)
	check(it.lane.holds(hero.position) and not it.lane.aims and it.lift > 4.0, "and the last time it has understood, and turns its back on him")
	await until(func(): return hero.hp < 1000, 110)
	check(hero.hp == 1000 - harm.call("rump"), "right into him (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "coughs", 200)
	check(it.state == "coughs", "then it is empty: COFF!")
	await clears.call()
	does.call("puff", Vector2(56, 0), Vector2(150, 180))
	Crater.Rubble.stands(it, Vector2(70, 180), 0)
	hero.safe_until = Game.now() + 100000
	full = it.hp
	await until(func(): return it.state == "bonks" or it.state == "rest", 400)
	check(it.state == "bonks" and full - it.hp == weight.call("bonk"), "with its back to a rock: BONK! (%d)" % (full - it.hp))

	# what it threw off, and what the lake does by itself
	stands.call(Vector2(70, 40), Vector2(120, 170))
	Crater.Gob.flies(it, it.position, hero.position)
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("gob") and things.call(Crater.Puddle).size() == 1, "a gob flies off, and lies there and burns (%d)" % (1000 - hero.hp))
	it.every = MagmaDrake.WELLS
	check(await until(func(): return get_tree().get_nodes_in_group("spout").size() == MagmaDrake.SPOUTS[3], 200), "and the broken rock lets the lake through, whatever it does")

	# its end
	stands.call(Vector2(0, 50), Vector2(120, 170))
	Crater.Lump.flies(it, it.position, Vector2(60, 220), 2)
	it.hp = 1
	it.take_hit(10, hero.position, blow)
	check(it.dead and it.anim == "death" and not it.marker.visible, "and there it lies")
	await until(func(): return it.freed != null, 300)
	check(it.freed != null and it.freed.entry["name"] == "Ember", "a small red lizard was in it: Ember")
	await until(func(): return not it.is_physics_processing(), 200)
	check(not it.sprite.visible and it.stove.visible, "and the Beacon is free")


func echo() -> void:
	# its own fight: an oval hall, where all that is said comes together at one place; and there Lio answers
	Game.return_area = "mae-house"
	Game.go("arena", "start", "echo")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: LastNight = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Echo of the Last Night" and it.max_hp == LastNight.HP, "the Echo of the Last Night has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var things := func(what: Variant) -> Array: return it.get_parent().get_children().filter(func(n): return is_instance_of(n, what) and not n.is_queued_for_deletion())
	var said := func(what: String) -> bool: return things.call(Dunes.Words).any(func(w): return w.text == what)
	var harm := func(move: String) -> int: return roundi(it.damage * float(LastNight.HARM[move]))
	var weight := func(how: String, more := 0.0) -> int: return roundi(it.max_hp * (float(LastNight.HURT[how]) + more))
	var stone := LastNight.STONE + Vector2(0, 10)
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "waits" and it.position == LastNight.TABLE and it.anim == "rise" and it.sprite.frame % it.sprite.hframes == 0, "a table in an empty hall")
	full = it.hp
	it.take_hit(50, it.position, blow)
	check(it.hp == full and not it.is_in_group("foe"), "(there is nobody)")
	await until(func(): return it.state == "rises", 100)
	await until(func(): return it.state == "rest", 100)
	await frames(2)
	check(it.is_in_group("foe") and it.sprite.frame >= 0, "and out of it something gets up")
	check(hero.position == LastNight.START and Whispers.rim(hero.position) < 1.0 and Whispers.ROOM.position.x == Stage.LEFT and Whispers.ROOM.end.x == Stage.RIGHT, "the hall goes on to both sides, as far as one sees, and he stands within the brass")
	check(it.seats.size() == 6 and it.seats.all(func(s): return s.flame == Whispers.Seat.COLD and s.part == ""), "six cold lamps stand round it")

	var stands := func(at: Vector2, half := 0) -> void:                       # as at the beginning of a move
		for n in get_tree().get_nodes_in_group("whisper") + get_tree().get_nodes_in_group("balloon") + get_tree().get_nodes_in_group("fist"):
			n.queue_free()
		it._hush()
		it.gloom.ends()
		it.ways.clears()
		it.fists = 0
		it.late = half == 1
		it.spoke = true
		it.last_words = 0
		it.quicker = 1.0
		it.hp = it.max_hp / (1 + half)
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = at
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, at: Vector2, half := 0) -> void:
		stands.call(at, half)
		it.turn_i = LastNight.TURNS[half].find(move)
		it.swept_at = -100000 if move == "sweep" else Game.now()
		it._next(hero)
		check(it.attack == move, "(%s)" % move)
	var knot := func() -> bool: return not things.call(Whispers.Knot).is_empty()

	# the hall
	stands.call(stone)
	var s := Whispers.Sound.goes(it, LastNight.TABLE, Whispers.Sound.SHOUT, 165.0)
	var off := 0.0
	var out := 0.0
	for i in Whispers.Sound.RAYS:
		off = maxf(off, absf(s.walls[i] + s.turns[i].distance_to(s.goal) - Whispers.WHOLE))
		out = maxf(out, absf(Whispers.rim(Whispers.seen(s.turns[i])) - 1.0))
	check(off < 0.02 and out < 0.001, "from the table to the Stone it is equally far by any bit of the wall (%.4f px off, %.5f)" % [off, out])
	var lee := Vector2(125, 106)
	var open := Vector2(120, 160)
	var near := [INF, INF]
	s.set_physics_process(false)
	for i in 396:
		s.gone = float(i)
		near = [minf(near[0], s.near(lee)), minf(near[1], s.near(open))] if i < 225 else near
	check(near[0] > Whispers.Sound.BAND[0][0] and near[1] < 1.0, "behind a column it is quiet (%.1f px off; beside it %.1f)" % near)
	s.queue_free()
	var walked := true
	for i in 12:                                       # he can go wherever he sees the floor, and the brass doesn't hold him
		stands.call(Vector2(120 + 200.0 * signf(roundf(cos(i * TAU / 12.0))), 172))
		hero.touch_move = Vector2.from_angle(i * TAU / 12.0)
		await frames(180)
		walked = walked and Whispers.ROOM.grow(1).has_point(hero.position) and (absf(cos(i * TAU / 12.0)) < 0.8 or absf(hero.position.x - 120.0) > 306.0)
	check(walked, "he can go to both edges of the picture, and stays in the hall")

	# Fist on the Table
	does.call("shout", stone)
	it.spoke = false
	await until(func(): return it.state == "shouts", 60)
	await until(func(): return not things.call(Whispers.Sound).is_empty(), 30)
	check(said.call("BOOM!") and it.gloom.comes == 0.0, "Fist on the Table: BOOM!")
	await until(func(): return it.state == "leans", 60)
	check(it.stone.hums, "it leans there and listens; the Stone hums")
	await until(knot, 200)
	check(knot.call() and hero.hp == 1000, "all of it comes together on the Stone, and he who stands there is safe")
	var k: Whispers.Knot = things.call(Whispers.Knot)[0]
	full = it.hp
	k.take_hit(10, hero.position, blow)
	await frames(1)
	check(said.call("HEY!") and not knot.call() and it.stone.gold_until > Game.now(), "Lio answers: HEY!")
	await until(func(): return it.state == "hears", 160)
	check(it.state == "hears" and full - it.hp == weight.call("heard"), "that goes home golden, and it has never heard such a thing (%d)" % (full - it.hp))
	await until(func(): return it.state == "deaf", 60)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "it holds its ears shut, and nothing else (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 400)
	check(it.state == "rest", "for a while")

	does.call("shout", Vector2(120, 150))
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("shout"), "it goes through whoever stands in its way (%d)" % (1000 - hero.hp))
	it._rest(1000000)
	hero.position = stone
	hero.kb_px = 0
	hero.hp = 1000
	await until(knot, 200)
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("burst") and not knot.call(), "unanswered it bursts (%d)" % (1000 - hero.hp))
	hero.safe_until = 0
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.kb_px = 0
	hero.position = Vector2(120, 150)
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("weak"), "and goes home the way it came, weaker (%d)" % (1000 - hero.hp))
	full = it.hp
	await until(func(): return things.call(Whispers.Sound).is_empty(), 200)
	check(it.hp == full and it.state == "rest", "that it knows")
	does.call("shout", LastNight.STONE - Vector2(26, 4))
	hero.safe_until = Game.now() + 100000
	await until(knot, 400)
	hero.position = LastNight.STONE - Vector2(26, 4)
	hero.kb_px = 0
	it.hand = Whispers.Fist.falls(it, 2, LastNight.STONE - Vector2(50, 10), 1, 0)
	await until(func(): return it.hand.lies(), 60)
	it._enter("lies")
	hero._start_swing(Vector2.ZERO)
	var beside := it.nearest(hero.position).distance_to(hero.position)
	check(knot.call() and beside > 6.0 and beside < 20.0 and hero.dir == Actor.dir8(LastNight.STONE - hero.position),
		"with its fist beside him he still turns to what hangs over the Stone")

	# Off the Table
	does.call("sweep", LastNight.TABLE + Vector2(0, 30))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("sweep") and it.state == "sweeps", "Off the Table (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "echoes", 60)
	hero.position = LastNight.TABLE + Vector2(0, 30)
	hero.toss_from = -10000
	hero.sprite.position.y = 0.0
	hero.kb_px = 0
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("swept") and it.state == "rest", "and its echo, from the other side (%d)" % (1000 - hero.hp))
	it.swept_at = Game.now()
	it.turn_i = 1
	it._next(hero)
	check(it.attack == "reach", "(not over and over)")

	# Boom, Boom, Boom
	var fists := func(at: Vector2, half: int, n: int) -> Array:               # each as it comes down: how big, how far it is felt, where; and whether the next one showed before that
		does.call("reach", at, half)
		var seen := []
		var fell := []
		for i in 320:
			await get_tree().physics_frame
			var all: Array = things.call(Whispers.Fist)
			for f: Whispers.Fist in all:
				if f.down and not f.get_instance_id() in seen:
					seen.append(f.get_instance_id())
					fell.append([f.size, f.ring.radius, f.position, all.any(func(q): return not q.down)])
			hero.hp = 1000
			if fell.size() == n:
				break
		return fell
	var fell: Array = await fists.call(Vector2(120, 200), 0, 5)
	check(fell.map(func(f): return f[0]) == [0, 1, 2, 3, 4] and [1, 2, 3, 4].all(func(i): return fell[i][1] < fell[i - 1][1]) and fell[0][1] > 60.0, "Boom, Boom, Boom: one fist after another, five of them, each smaller")
	check([0, 1, 2, 3].all(func(i): return fell[i][3]), "and before one has come down he sees where the next one will")
	full = it.hp
	hero.position = fell[0][2] + Vector2(22, 4)
	check(it.nearest(hero.position).distance_to(hero.position) < 12.0, "the first is its own, and lies there")
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 50 and it.told_at() == fell[0][2], "(it feels that: %d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 200)
	await frames(30)
	check(things.call(Whispers.Fist).is_empty(), "then they are smoke again")
	fell = await fists.call(Vector2(120, 200), 1, 6)
	check(fell.map(func(f): return f[0]) == [0, 1, 2, 3, 4, 0], "in its second half its other fist comes after them")
	does.call("reach", Vector2(120, 200))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("fist0"), "(%d)" % (1000 - hero.hp))

	# Everybody Shouting
	does.call("call", Vector2(200, 200))
	await until(func(): return it.state == "calls", 60)
	await frames(30)
	check(it.seats.all(func(x): return x.part in ["shouts", "quiet"]) and it.quiet == it.seats[0], "Everybody Shouting: all six stand there, and the one furthest off is quiet")
	hero.position = Vector2(110, 210)
	hero.safe_until = Game.now() + 100000
	var shouts := func(size: int) -> int: return get_tree().get_nodes_in_group("balloon").filter(func(b): return b.size == size and not b.is_queued_for_deletion()).size()
	await until(func(): return shouts.call(0) == 5, 100)
	check(shouts.call(0) == 5, "all five others shout at once")
	await until(func(): return shouts.call(1) > 1, 300)
	check(shouts.call(1) > 1, "and what they shout comes back from the wall in two")
	hero.position = it.quiet.inside()
	await frames(20)
	check(it.quiet.listened > 200.0 and it.state == "calls", "he goes over, and listens")
	full = it.hp
	await until(func(): return it.state == "struck", 60)
	check(it.seats[0].heard and it.seats[0].flame == Whispers.Seat.LIT and full - it.hp == weight.call("seat"), "somebody has heard them: their lamp burns (%d)" % (full - it.hp))
	await frames(2)
	check(get_tree().get_nodes_in_group("balloon").is_empty() and it.seats[1].part == "goes", "and the shouting is over")
	await until(func(): return it.state == "dizzy", 60)
	check(it.stars[0].visible, "it doesn't know where it is")
	does.call("call", Vector2(200, 200))
	await until(func(): return it.state == "calls", 60)
	await frames(30)
	check(it.seats[0].part == "looks" and it.quiet == it.seats[1], "the next time they only look on, and somebody else is quiet")
	it.seats[0].listened = 0.0
	hero.position = Vector2(120, 200)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 400)
	check(1000 - hero.hp in [harm.call("balloon0"), harm.call("balloon1")], "(a shout hurts: %d)" % (1000 - hero.hp))
	for x in it.seats:
		x.heard = true
	it._rest(1000000)
	it.turn_i = 2
	it._next(hero)
	check(it.attack == "fling", "(once all have been heard, nobody shouts)")
	for x in it.seats:
		x.heard = false

	# Point by Point
	does.call("fling", stone)
	await frames(30)
	check(it.ways.told.size() == 1 and it.ways.told[0]["row"] == 0, "Point by Point: the brass in the floor lights up,")
	await until(func(): return not things.call(Whispers.Medals).is_empty(), 100)
	var m: Whispers.Medals = things.call(Whispers.Medals)[0]
	var apart := 0.0
	await frames(20)
	check(it.ways.told.any(func(w): return w["row"] == 1 and w["landed"] < 0), "(and then what lies between it)")
	await frames(40)
	for i in 6:
		apart = maxf(apart, Whispers.far(Whispers.way(i, m.gone), Whispers.way((i + 1) % 6, m.gone)))
	check(apart > 100.0 and hero.hp == 1000, "and the six fly along it, each to its own people")
	var between := INF
	for i in range(6, 12):
		for k_ in 6:
			between = minf(between, Whispers.far(Whispers.way(i, 200.0), Whispers.way(k_, 200.0)))
	check(things.call(Whispers.Medals).map(func(x): return x.row) == [0, 1] and between > 40.0, "and their echoes fly between them (%.0f px off)" % between)
	it._rest(1000000)
	await until(knot, 200)
	check(knot.call() and things.call(Whispers.Knot)[0].what == "medals" and hero.hp == 1000, "and they, too, meet on the Stone, and do him no harm there")
	await until(func(): return it.home == 3, 80)
	check(it.home == 3 and knot.call() and hero.hp == 1000, "where the first ones wait for the others")
	full = it.hp
	things.call(Whispers.Knot)[0].take_hit(10, hero.position, blow)
	await frames(2)
	check(things.call(Whispers.Medals).size() == 2 and things.call(Whispers.Medals).all(func(x): return x.gold and x.speed < 0.0), "HEY! they fly home, golden, all twelve")
	await until(func(): return it.state == "struck", 160)
	check(full - it.hp == weight.call("medals"), "and that it feels (%d)" % (full - it.hp))
	var hit := func() -> bool: return hero.hp < 1000
	does.call("fling", Vector2(120, 200))
	await until(func(): return not things.call(Whispers.Medals).is_empty(), 150)
	it._rest(1000000)
	hero.position = Whispers.way(4, 200.0)
	await until(hit, 150)
	check(hero.hp == 1000 - harm.call("medal"), "whoever stands on the brass is hit (%d)" % (1000 - hero.hp))

	# The Last Word
	it.seats[2].heard = true
	does.call("night", stone, 1)
	await until(func(): return it.state == "both", 100)
	await until(func(): return it.gloom.there(), 60)
	check(it.gloom.at(LastNight.TABLE + Vector2(0, 2)) and not it.gloom.at(stone), "The Last Word: it is night round the table,")
	await until(knot, 200)
	check(it.gloom.at(it.seats[1].position) and it.seats[1].flame == Whispers.Seat.OUT and it.seats[2].flame == Whispers.Seat.LIT, "and where it has got to every light goes out, but not those who have been heard")
	check(it.gloom.there(), "(it is night)")
	var said_ := 0
	full = it.hp
	var fast := [0.0, 0.0, 0.0]
	for i in 3:
		await until(knot, 300)
		things.call(Whispers.Knot)[0].take_hit(10, hero.position, blow)
		await frames(1)
		fast[i] = things.call(Whispers.Sound)[0].speed
		if i < 2:
			await until(func(): return it.state == "volleys", 160)
			said_ += int(it.state == "volleys" and it.hp == full)
	check(said_ == 2 and fast[0] < fast[1] and fast[1] < fast[2], "it has to have the last word, twice, and it all gets quicker (%d, %d, %d px/s)" % fast)
	await until(func(): return it.state == "hears", 160)
	check(it.state == "hears" and full - it.hp == weight.call("last", 0.006), "the third time it doesn't know what to say (%d)" % (full - it.hp))
	await until(func(): return not it.gloom.there(), 200)
	check(not it.gloom.there() and it.seats[1].flame == Whispers.Seat.COLD, "and it is day")
	does.call("night", Vector2(125, 106), 1)
	await until(func(): return it.state == "leans", 100)
	await until(func(): return not things.call(Whispers.Fist).is_empty(), 100)
	check(not things.call(Whispers.Fist).is_empty(), "and out of the dark fists come down on him")
	it._rest(1000000)
	hero.safe_until = Game.now() + 100000
	await until(knot, 200)
	await until(func(): return not knot.call() and things.call(Whispers.Sound).is_empty(), 400)
	check(it.gloom.there() and it.last_words == 0, "unanswered, the night stays")
	it.late = false
	it.hp = it.max_hp * 2 / 5
	it.swept_at = Game.now()
	it._next(hero)
	check(it.late and it.attack == "night", "(from half its strength on it goes like that)")

	# its end
	stands.call(LastNight.TABLE + Vector2(50, 0))
	it.hp = 1
	it.take_hit(10, hero.position, blow)
	check(it.dead and it.anim == "death" and get_tree().get_nodes_in_group("fist").is_empty() and not it.gloom.there(), "it breaks up, as an echo does")
	await until(func(): return it.freed != null, 300)
	check(it.freed != null and it.freed.entry["name"] == "The Council Stone" and it.freed.position == Vector2.ZERO, "and in the middle of the hall stands a round table: the Council Stone")
	check(it.seats.all(func(x): return x.heard and x.part == "heard"), "all six have been heard")
	await until(func(): return not things.call(Whispers.Sound).is_empty(), 200)
	check(not things.call(Whispers.Sound).is_empty() and things.call(Whispers.Sound)[0].kind == Whispers.Sound.ANSWER, "its six signs light up, and all the hall hears it")
	await until(func(): return it.stone.gold_until > Game.now() + 5000, 200)
	check(it.stone.gold_until > Game.now() + 5000, "as far as the Stone")


func vanguard() -> void:
	# its own fight: a crowd that stands shoulder to shoulder, and the one whom they carry
	Game.return_area = "mae-house"
	Game.go("arena", "start", "vanguard")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: LongNight = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "The Long Night's Vanguard" and it.max_hp == LongNight.HP, "the Vanguard has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var one_ := roundi(it.max_hp * float(LongNight.HURT["one"]))
	var each := func(worth: float) -> int: return roundi(it.max_hp * float(LongNight.HURT["one"]) * worth)          # (in a long row)
	var falls := roundi(it.max_hp * float(LongNight.HURT["falls"]))
	var harm := func(move: String) -> int: return roundi(it.damage * float(LongNight.HARM[move]))
	var drill := func() -> Node: return get_tree().get_first_node_in_group("drill")
	var there := func() -> Array: return get_tree().get_nodes_in_group("rank").filter(func(m): return not m.is_queued_for_deletion() and m.there())
	var golden := func() -> Array: return there.call().filter(func(m): return m.bare)
	var said := func(what: String) -> bool: return it.get_parent().get_children().any(func(n): return n is Dunes.Words and n.text == what)
	check(Drift.columns(it.get_parent()).all(func(c): return c.size.x > 32 or c.size.y > 32), "a street has no columns")
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "waits" and it.position == LongNight.HUB and it.windows.lit() == 6, "an empty street, and six windows with somebody behind them")
	full = it.hp
	it.take_hit(50, it.position, blow)
	check(it.hp == full and not it.is_in_group("foe"), "(there is nobody)")
	await until(func(): return it.state == "rises", 100)
	await until(func(): return it.state == "rest", 100)
	await frames(2)
	check(it.is_in_group("foe"), "out of its drain they come up, and one on their shoulders")

	var stands := func(at: Vector2, half := 0, his := LongNight.HUB) -> void:                   # as at the beginning of a move
		it._disbands()
		for n in get_tree().get_nodes_in_group("rank"):
			n.queue_free()
		it.position = his
		it.sprite.visible = true
		it.late = half == 1
		it.hp = it.max_hp / (1 + half)
		it.past = 0
		it.dir = 2
		it.aim = 2
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = at
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, at: Vector2, half := 0, his := LongNight.HUB) -> void:
		stands.call(at, half, his)
		it.turn_i = LongNight.TURNS[half].find(move)
		it.swept_at = -100000 if move == "sweep" else Game.now()
		it._next(hero)
		check(it.attack == move, "(%s)" % move)

	# Shoulder to Shoulder
	var one := func() -> Ranks.Wheel:                  # only the first of its lines, from him to the right, and it goes all the way round
		does.call("wheel", Vector2(120, 290))
		await until(func(): return drill.call() != null, 30)
		var all := get_tree().get_nodes_in_group("drill")
		check(all.size() == 2 and absf(absf(angle_difference(all[0].angle, all[1].angle)) - PI) < 0.01, "(two lines, one on either side of him)")
		all[1].rank.goes()
		all[1].ends()
		all[0].angle = 0.0
		all[0].way = 1.0
		all[0].left = 16
		all[0].about = []
		await until(func(): return it.state == "wheels" and there.call().size() == 17, 100)
		await frames(2)
		return all[0]
	var w: Ranks.Wheel = await one.call()
	check(w.rank.men.size() == w.most and there.call().size() == 17 and w.rank.men[16].position.x > Ranks.STREET.end.x - 16.0, "a line from him to the end of the street")
	check(golden.call() == [w.rank.men[16]] and w.rank.men[16].first and w.rank.men[15].thing, "only the last of them has nobody beside him")
	full = it.hp
	w.rank.men[1].take_hit(50, hero.position, blow)
	await frames(3)
	check(it.hp == full and w.rank.falling == 0 and said.call("CLANG"), "the shield of the next one covers the others: CLANG")
	var red := it.position + Ranks.toward(0.2) * 80.0
	var clear := it.position + Ranks.toward(-0.4) * 80.0
	check(w.marker.holds(red) and not w.marker.holds(clear), "what it goes over next is red")
	hero.position = red
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("wheel") and w.moving, "and there it hits (%d)" % (1000 - hero.hp))
	w = await one.call()
	hero.position = it.position + Ranks.toward(0.2) * 16.0
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("wheel"), "and at his very feet nobody is safe, either (%d)" % (1000 - hero.hp))
	w = await one.call()
	hero.position = clear
	await until(func(): return w.left < 14, 100)
	check(hero.hp == 1000 and w.angle > 0.7, "behind it one is safe")
	hero.position = Vector2(120, 290)
	await until(func(): return w.left < 5 and not w.moving, 400)
	check(there.call().size() == 9 and golden.call() == [w.rank.men[8]], "straight up there is no street for the last of them (%d)" % there.call().size())
	await until(func(): return w.left < 1 and not w.moving, 200)
	check(there.call().size() == 17 and golden.call() == [w.rank.men[16]], "where there is room again, they come up again")
	full = it.hp
	golden.call()[0].take_hit(10, hero.position, blow)
	await until(func(): return it.state == "topples", 90)
	check(it.state == "topples" and full - it.hp == 17 * each.call(0.2) + falls, "trip that one, and they go down like dominoes, to the one whom they carry (%d)" % (full - it.hp))
	await until(func(): return it.state == "dazed", 90)
	await frames(30)
	check(said.call("..I?") and it.ranks.is_empty(), "there he sits: ..I?")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "and all that hits him hurts him more (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 400)
	check(it.state == "rest", "till they lift him up again")
	does.call("wheel", Vector2(120, 290), 1)
	await until(func(): return drill.call() != null, 30)
	var three := get_tree().get_nodes_in_group("drill")
	check(three.size() == 3 and [[0, 1], [1, 2], [2, 0]].all(func(q): return absf(absf(angle_difference(three[q[0]].angle, three[q[1]].angle)) - TAU / 3.0) < 0.01) and it.windows.lit() == 0, "in the second half three lines go round, and no window is lit")
	w = three[0]
	for x: Ranks.Wheel in three:
		x.about = [12]
	var way := w.way
	await until(func(): return w.left == 12, 120)
	check(three.all(func(x): return x.way == -way and x.rests == Ranks.Wheel.ABOUT), "he points the other way, and about they turn")
	check(w.marker.holds(it.position + Ranks.toward(w.angle - way * 0.2) * 80.0) and not w.marker.holds(it.position + Ranks.toward(w.angle + way * 0.2) * 80.0), "and it is red where they came from")

	# Close Ranks
	does.call("ring", Vector2(120, 236))
	await until(func(): return it.state == "closes", 60)
	var r: Ranks.Ring = drill.call()
	await until(func(): return there.call().size() == 4, 90)
	check(r.angles.size() == Ranks.Ring.MEN and golden.call().size() == 2 and golden.call().has(r.rank.men[0]), "a ring round him; as long as it isn't shut, two of them have nobody")
	await until(func(): return r.stage == 0, 200)
	await frames(2)
	check(golden.call().is_empty() and said.call("WE."), "now it is: WE.")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("ring") and r.stage == 3, "two steps, and all their spears (%d)" % (1000 - hero.hp))
	does.call("ring", Vector2(120, 236))
	await until(func(): return drill.call() != null, 60)
	r = drill.call()
	await until(func(): return r.stage == 1, 300)
	hero.position = Vector2(120, 198)
	await until(func(): return r.stage == 3, 120)
	await frames(5)
	check(hero.hp == 1000, "he who has got out of it isn't struck")
	await until(func(): return hero.hp < 1000, 80)
	check(hero.hp == 1000 - harm.call("ring") and r.beat == 1, "but then they turn about, and thrust outwards (%d)" % (1000 - hero.hp))
	does.call("ring", Vector2(120, 236))
	await until(func(): return drill.call() != null, 60)
	r = drill.call()
	await until(func(): return r.stage == 1, 300)
	hero.position = Vector2(120, 174)
	await until(func(): return r.beat == 1, 120)
	await frames(3)
	check([[0.0, false], [40.0, false], [48.0, true], [108.0, true], [116.0, false]].all(func(q): return r.marker.holds(r.middle + Vector2(q[0], 0)) == q[1]), "in the middle of it, and far enough out, nothing is red")
	hero.position = r.middle
	await until(func(): return drill.call() == null, 120)
	check(hero.hp == 1000, "and he who goes back in as they turn stands there and looks on")
	does.call("ring", Vector2(120, 236), 1)
	await until(func(): return drill.call() != null, 60)
	r = drill.call()
	hero.hp = 100000
	await until(func(): return r.beat == 2, 500)
	check(r.beat == 2 and r.marker.holds(r.middle), "in the second half inwards once more")
	does.call("ring", Vector2(120, 236))
	await until(func(): return there.call().size() == 6, 120)
	full = it.hp
	r = drill.call()
	r.rank.men[0].take_hit(10, hero.position, blow)
	await until(func(): return it.ranks.is_empty(), 200)
	await frames(2)
	check(full - it.hp >= 6 * each.call(0.75) and full - it.hp <= 12 * each.call(0.75) and there.call().is_empty() and drill.call() == null, "trip the first of them, and there is no ring (%d, %d, %s)" % [full - it.hp, there.call().size(), drill.call()])
	check(not it.fell.has("ring"), "(they weren't carrying him)")
	does.call("ring", Vector2(Ranks.STREET.position.x, 236))
	await until(func(): return drill.call() != null, 60)
	r = drill.call()
	await until(func(): return r.stage == 0, 300)
	check(r.angles.size() < Ranks.Ring.MEN and there.call().size() == r.angles.size() and there.call().all(func(m): return Ranks.STREET.has_point(m.position)), "at a wall the wall is a part of it (%d of them)" % r.angles.size())

	# Follow the Banner
	does.call("train", Vector2(120, 236))
	await until(func(): return it.state == "runs", 100)
	var f: Ranks.Train = drill.call()
	check(f.files.size() == 2 and f.files.all(func(x): return x.men.size() == 14) and golden.call().size() == 2 and there.call().all(func(m): return Ranks.STREET.has_point(m.position)), "all of them stand behind him, two abreast")
	hero.safe_until = Game.now() + 100000
	hero.position = Vector2(200, 200)
	await frames(80)
	var gaps := range(2, 28).map(func(i): return Ranks.far(f.files[i % 2].men[i / 2].position, f.files[i % 2].men[i / 2 - 1].position))
	check(gaps.min() > 7.0 and gaps.max() < 20.0, "each goes in the steps of the one before (%.1f to %.1f px)" % [gaps.min(), gaps.max()])
	hero.safe_until = 0
	hero.position = f.files[0].men[7].position
	await until(func(): return hero.hp < 1000, 10)
	check(hero.hp == 1000 - harm.call("train"), "into them one doesn't run (%d)" % (1000 - hero.hp))
	does.call("train", Vector2(120, 200))
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("run") and it.state == "runs" and it.past > Game.now(), "and he runs whoever stands there down, and on (%d)" % (1000 - hero.hp))
	hero.set_physics_process(false)
	hero.hp = 1000
	hero.safe_until = Game.now() + 100000
	hero.position = Vector2(30, 280)
	full = it.hp
	golden.call()[0].take_hit(10, hero.position, blow)
	await frames(2)
	check(it.state == "stops", "somebody has tripped the last of them; he looks round")
	await until(func(): return it.state == "topples", 100)
	check(it.state == "topples" and full - it.hp - falls in [14 * each.call(0.4), 15 * each.call(0.4)], "too late (%d)" % (full - it.hp))
	does.call("train", Vector2(120, 236))
	await until(func(): return it.state == "runs", 100)
	hero.set_physics_process(false)
	hero.safe_until = Game.now() + 100000
	full = it.hp
	for i in 300:                                      # he stands where that one would have to turn
		hero.position = it.position + Ranks.toward(it.heading + PI / 2.0) * 30.0
		await get_tree().physics_frame
		if it.state != "runs":
			break
	check(it.state == "topples" and full - it.hp >= falls and said.call("CLANG"), "round and round, and into the end of his own file: CLANG")
	await until(func(): return it.ranks.is_empty(), 200)
	check(full - it.hp == 28 * each.call(0.4) + falls, "and all of them over him (%d)" % (full - it.hp))
	does.call("train", Vector2(120, 236), 1)
	await until(func(): return it.state == "runs", 100)
	f = drill.call()
	check(f.files.size() == 3 and there.call().size() >= 30 and it.marker.radius == 32.0, "(in the second half three abreast: %d)" % there.call().size())

	# The Gauntlet
	does.call("lane", Vector2(120, 256))
	await until(func(): return it.state == "invites", 200)
	check(absf(it.position.y - LongNight.ENDS[0]) < 4.0, "he goes to the other end of the street")
	await until(func(): return drill.call() != null and drill.call().from >= 0, 100)
	var g: Ranks.Lane = drill.call()
	check(g.gates.size() == 2 and g.gates[0]["next"] != g.gates[1]["next"], "(two gates on the way, and they shut in turn)")
	await frames(18)
	check(there.call().size() == 2 * (g.pairs + 1) and golden.call().is_empty() and g.y(g.pairs) > hero.position.y, "two rows, shut behind Lio; nobody in them stands alone (%d)" % there.call().size())
	it.take_hit(10, hero.position, blow)
	check(it.state == "invites", "(from there one doesn't get at him)")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("lane"), "their spears cross, from behind (%d)" % (1000 - hero.hp))
	does.call("lane", Vector2(120, 256))
	await until(func(): return drill.call() is Ranks.Lane and drill.call().from >= 0, 300)
	g = drill.call()
	await until(func(): return g.gates[1]["mark"] != null and g.gates[1]["mark"].progress > 0.5, 100)
	hero.position = Vector2(it.position.x, (g.y(5) + g.y(6)) / 2.0)
	check(g.gates[1]["mark"].holds(hero.position), "it is red before a gate shuts")
	await until(func(): return hero.hp < 1000, 40)
	check(hero.hp == 1000 - harm.call("lane") and g.gates[1]["since"] > 0, "who stands in it then has been too slow (%d)" % (1000 - hero.hp))
	await frames(16)
	check(g.gates[1]["mark"] == null and g.rows[0].men[5].part == "levels", "and then it is open again")
	does.call("lane", Vector2(120, 256))
	await until(func(): return drill.call() is Ranks.Lane and drill.call().ready_(), 300)
	hero.position = it.position + Vector2(0, 34)
	full = it.hp
	it.take_hit(10, hero.position, blow)
	check(it.state == "topples" and full - it.hp == 10 + falls, "he who gets through stands before one whom nobody covers")
	var men := there.call().size() as int
	await until(func(): return it.ranks.is_empty(), 200)
	check(full - it.hp == 10 + falls + men * each.call(0.8), "down they all go (%d of them)" % men)
	does.call("lane", Vector2(120, 195), 0, Vector2(120, 122))
	await until(func(): return it.state in ["swings", "invites"], 60)
	check(it.state == "swings", "(Lio is here already)")
	does.call("lane", Vector2(120, 60))
	await until(func(): return drill.call() is Ranks.Lane and drill.call().ready_(), 400)
	g = drill.call()
	check(absf(it.position.y - LongNight.ENDS[1]) < 4.0 and g.way > 0.0 and g.y(g.pairs) < 60.0, "and from the other end as well")

	# Make Room!
	does.call("sweep", Vector2(120, 172))
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("sweep") and it.state == "sweeps", "Make Room! (%d)" % (1000 - hero.hp))
	does.call("sweep", Vector2(120, 172))
	hero.position = Vector2(230, 132)
	await until(func(): return it.rooms == 1, 100)
	await frames(2)
	check(hero.hp == 1000 and it.marker.holds(hero.position), "he who has got out of it sees that that isn't enough")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("sweep") and it.rooms == 2, "more room (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 100)
	does.call("sweep", Vector2(120, 172), 1)
	hero.position = Vector2(270, 132)
	await until(func(): return hero.hp < 1000, 200)
	check(it.rooms == 3 and hero.hp == 1000 - harm.call("sweep"), "and in the second half more still")
	it._rest(1000000)
	it.swept_at = Game.now()
	it.late = false
	it.hp = it.max_hp
	it.turn_i = 1
	it._next(hero)
	check(it.attack == "ring", "(not over and over)")

	# How Many Waves?
	does.call("waves", Vector2(60, 280), 1)
	await until(func(): return it.state == "waves", 100)
	await frames(2)
	check(not it.is_in_group("foe") and not it.sprite.visible, "he goes down into the black water")
	await until(func(): return not golden.call().is_empty(), 100)
	await frames(10)
	var v: Ranks.Waves = drill.call()
	check(v.rows.size() == 2 and there.call().size() == Ranks.Waves.PLACES - Ranks.Waves.GAP and golden.call().size() == 2, "a row across the street, from wall to wall, with a gap in it")
	var gap := func() -> Array: return golden.call().map(func(m): return m.position.x)
	check(absf(gap.call()[1] - gap.call()[0]) == 48.0 and absf((gap.call()[0] + gap.call()[1]) / 2.0 - 60.0) < 110.0, "not far from Lio; and the two beside it have nobody")
	check(v.rows.all(func(q): return not q["mark"].holds(Vector2((gap.call()[0] + gap.call()[1]) / 2.0, q["y"] + 12.0))), "in it nothing is red")
	var strip: Boss.Marker = v.rows[0]["mark"]
	var x0: float = v.rows[0]["ranks"][0].men[0].position.x
	check(strip.visible and [6.0, 28.0].all(func(d): return strip.holds(Vector2(x0, v.rows[0]["y"] + d))) and not strip.holds(Vector2(x0, v.rows[0]["y"] + 44.0)), "they come two paces at a time, and so deep is the red before them,")
	hero.position = Vector2(x0, v.rows[0]["y"] + 27.0)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("wave"), "it doesn't stop for anybody (%d)" % (1000 - hero.hp))
	hero.set_physics_process(false)
	hero.safe_until = Game.now() + 100000
	hero.position = Vector2(120, 296)
	it.hp = 60
	var was := (gap.call()[0] + gap.call()[1]) / 2.0 as float
	golden.call()[0].take_hit(10, hero.position, blow)
	await frames(2)
	check(golden.call().size() == 1 and v.rows.size() == 1, "one half goes down, and the other comes on")
	golden.call()[0].take_hit(10, hero.position, blow)
	await until(func(): return v.came >= 2 and golden.call().size() == 2, 260)
	var far := absf((gap.call()[0] + gap.call()[1]) / 2.0 - was)
	await until(func(): return it.hp == 1, 90)
	check(it.hp == 1 and not it.dead, "(he doesn't die down there)")
	it.hp = it.max_hp / 2
	check(far >= 48.0 and far <= 112.0, "in the next one it is somewhere else, but not too far (%d px)" % far)
	var came := 0                                      # (when he comes they may be gone already)
	for i in 700:                                      # (all but the last of them)
		await get_tree().physics_frame
		if is_instance_valid(v):
			came = v.came
		for m in golden.call():
			if not m.rank.to_him:
				m.take_hit(10, hero.position, blow)
		if it.state == "comes":
			break
	check(it.position.x == 120.0 and it.position.y >= Ranks.Waves.RISES and it.sprite.visible, "out of the last of them he comes up")
	check(came == 4 and it.marker.holds(it.position + Vector2(50, 0)), "(there were four; and round him it is red)")
	hero.position = it.position + Vector2(40, 8)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("run"), "the water runs out from him (%d)" % (1000 - hero.hp))
	hero.position = Vector2(120, 296)
	hero.safe_until = Game.now() + 100000
	await until(func(): return it.state == "leads", 100)
	var y := it.position.y
	await frames(60)
	check(it.position.y > y + 20.0 and it.is_in_group("foe") and golden.call().size() == 2, "and comes down the street with them")
	full = it.hp
	golden.call()[0].take_hit(10, hero.position, blow)
	await until(func(): return it.state == "topples", 100)
	await until(func(): return it.ranks.is_empty(), 100)
	check(full - it.hp == 22 * each.call(0.34) + falls, "as far as somebody lets him (%d)" % (full - it.hp))
	does.call("waves", Vector2(200, 296), 1)
	hero.set_physics_process(false)
	hero.safe_until = Game.now() + 100000
	it.times = 0
	for i in 900:
		await get_tree().physics_frame
		for m in golden.call():
			m.take_hit(10, hero.position, blow)
		if it.state == "comes":
			break
	check(it.state == "comes" and it.position == LongNight.HUB and there.call().is_empty(), "when all of them are down, he has to come alone")

	# the windows, and its end
	stands.call(Vector2(150, 176))
	it.windows.shut_at.fill(-1)
	it.hp = it.max_hp * 3 / 4
	await frames(2)
	check(it.windows.lit() == 3, "one after another they shut their windows")
	it.hp = 1
	w = Ranks.Wheel.turns(it, 0.0, 1.0, 290)
	await until(func(): return there.call().size() == 10, 60)
	it.take_hit(10, hero.position, blow)
	check(it.dead and it.anim == "death" and it.windows.lit() == 0, "it is over, and nobody has come")
	await until(func(): return there.call().is_empty() and it.ranks.is_empty(), 100)
	check(there.call().is_empty() and it.ranks.is_empty(), "with him they go down, too")
	await until(func(): return it.freed != null, 300)
	check(it.freed != null and it.freed.entry["name"] == "The Banner of Concord" and it.freed.position == Vector2.ZERO, "what is left is a banner: the sun of the six peoples, whole")
	await until(func(): return it.street.dawns > 0 and Game.now() > it.street.dawns, 200)
	check(it.street.dawns > 0, "and the morning comes down the street")


func despair() -> void:
	# its own fight: one light, and whoever stands in it throws a shadow away from it, and has his back to it
	Game.return_area = "mae-house"
	Game.go("arena", "start", "despair")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: Despair = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Shadows of Despair" and it.max_hp == Despair.HP, "the Shadows of Despair have a fight of their own")
	hero.max_hp = 1000
	hero.hp = 1000
	var lamp := it.lamp
	var square := it.square
	var harm := func(move: String) -> int: return roundi(it.damage * float(Despair.HARM[move]))
	var hurts := func(how: String) -> int: return roundi(it.max_hp * float(Despair.HURT[how]))
	var folk := func() -> Array: return get_tree().get_nodes_in_group("folk").filter(func(m): return not m.is_queued_for_deletion() and not m.dead)
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var round_ := func() -> Lamplight.Round: return get_tree().get_first_node_in_group("round")
	var at := func(angle: float, far: float) -> Vector2: return lamp.position + Lamplight.toward(angle) * far                # so far from the lantern, that way
	check(Drift.columns(it.get_parent()).all(func(c): return c.size.x > 32 or c.size.y > 32), "a square has no columns")
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "waits" and lamp.position == Despair.MIDDLE and lamp.thing, "an empty square, and a lantern in the middle of it")
	full = it.hp
	it.take_hit(50, it.position, blow)
	check(it.hp == full and not it.is_in_group("foe"), "(there is nobody)")
	await until(func(): return it.state == "rest", 200)
	await frames(2)
	check(it.is_in_group("foe") and it.dir == 6 and it.position.y < lamp.position.y, "she stands behind it, and has her back to it, and to him")

	var stands := func(his: Vector2, hers := Vector2(120, 124), half := 0) -> void:                # as at the beginning of a move
		it._clears()
		for n in get_tree().get_nodes_in_group("folk") + get_tree().get_nodes_in_group("hands"):
			n.free()
		lamp.position = Despair.MIDDLE
		lamp.fast = 0.0
		it.position = hers
		it.sprite.visible = true
		it.stolen = 0.0
		it.unburnt = 0
		it.late = half == 1
		it.hp = it.max_hp if half == 0 else it.max_hp / 2
		it.hugged_at = Game.now()
		it.near_since = Game.now()
		square.wide = it.light()
		square.dark_since = -1
		square.shades.clear()
		it._rest(1000000)
		it._face(Vector2.ZERO)
		it.dir = it.aim
		hero.set_physics_process(true)
		hero.position = his
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
	var does := func(move: String, his: Vector2, half := 0, hers := Vector2(120, 124)) -> void:
		stands.call(his, hers, half)
		it.turn_i = Despair.TURNS[half].find(move)
		it._next(hero)
		check(it.attack == move, "(%s)" % move)

	# a shadow falls away from the light
	stands.call(Vector2(200, 250))
	square.wide = 210.0
	await frames(2)
	check(square.look(Vector2(120, 90)) == Lamplight.ASLEEP and square.look(Vector2(120, 210)) == Lamplight.LIT and square.look(Vector2(170, 124)) == Lamplight.LIT, "what she throws lies behind her, away from the light, and nowhere else")
	check(square.look(Vector2(120, 66)) == Lamplight.ASLEEP and square.look(Vector2(20, 290)) == Lamplight.NIGHT, "as far as it gets; and there it is night")
	var ways := {}
	for i in 8:
		lamp.position = it.position - Lamplight.toward(i * PI / 4.0) * 70.0
		it._face(Vector2.ZERO)
		ways[i] = it.aim
	check(range(8).all(func(i): return ways[i] == i), "wherever it stands, she has her back to it")
	stands.call(Vector2(200, 250))
	it.hugged_at = Game.now() + 1000000                 # (she doesn't open her arms now)
	var was_ := it.position
	lamp.position = Vector2(60, 230)
	await frames(240)
	var d := Lamplight.far(it.position, lamp.position)
	check(it.position.distance_to(was_) > 8.0 and d >= Despair.NEAREST - 2.0 and d <= Despair.FARTHEST + 2.0 and Despair.ROOM.grow(1).has_point(it.position), "and she goes after it: never near, never far (%d px)" % d)
	var spots := [Vector2(-52, 64), Vector2(292, 64), Vector2(292, 282), Vector2(-52, 282), Vector2(120, 64), Vector2(120, 282)]
	var kept := 0
	for p: Vector2 in spots:
		lamp.position = p
		await until(func(): return not it.glides, 420)
		await frames(20)
		d = Lamplight.far(it.position, p)
		kept += int(Despair.ROOM.grow(1).has_point(it.position) and d >= Despair.NEAREST - 3.0)
	check(kept == spots.size(), "in every corner, too, there is room before her (%d of %d)" % [kept, spots.size()])

	# blows
	stands.call(Vector2(120, 150))
	full = it.hp
	it.take_hit(40, Vector2(120, 150), blow)
	check(full - it.hp == roundi(40 * Despair.SMOKE), "from behind a blow goes through her as through smoke (%d)" % (full - it.hp))
	full = it.hp
	it.take_hit(40, Vector2(120, 100), blow)
	check(full - it.hp == 40, "he who sees her face can strike her (%d)" % (full - it.hp))

	# the lantern
	stands.call(Vector2(120, 186))
	hero.dir = 6
	hero.touch_attack = true
	full = it.hp
	await until(func(): return lamp.fast > 0.0, 60)
	check(lamp.fast > 0.0 and lamp.at_her and lamp.way.y < -0.99, "a blow sends his lantern sliding, away from him")
	was_ = it.position
	await until(func(): return it.state == "burns", 90)
	check(it.state == "burns" and it.position == was_ and full - it.hp == hurts.call("burns"), "she doesn't see it come: its light goes through her (%d)" % (full - it.hp))
	await until(func(): return it.state == "dazed", 60)
	full = it.hp
	it.take_hit(40, lamp.position, blow)
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 120, "then every blow hurts her more, wherever it comes from (%d)" % (full - it.hp))
	await until(func(): return lamp.fast <= 0.0, 120)
	check(lamp.position.y < it.position.y, "it has gone on, and stands on the other side of her,")
	await until(func(): return it.state == "rest", 200)
	it._rest(1000000)
	await frames(40)
	check(it.dir == 2, "so now she looks at him")
	lamp.position = it.position + Vector2(0, -20)
	lamp.slides(Vector2(0, 1))
	await frames(40)
	check(it.state == "rest" and lamp.position.y > it.position.y, "so soon after that it does nothing to her")
	stands.call(Vector2(80, 166))
	lamp.take_hit(10, hero.position, blow)
	await until(func(): return lamp.fast <= 0.0, 120)
	check(lamp.position.x > 200.0 and absf(lamp.position.y - 166.0) < 2.0 and it.state == "rest", "struck another way it slides past her (to %s)" % lamp.position.round())
	lamp.position.x = Lamplight.Lamp.ROOM.end.x - 10.0
	lamp.take_hit(10, lamp.position - Vector2(10, 0), blow)
	await until(func(): return lamp.fast <= 0.0, 120)
	check(Lamplight.Lamp.ROOM.has_point(lamp.position) and lamp.position.x < Lamplight.Lamp.ROOM.end.x - 10.0, "a wall gives it back (to %s)" % lamp.position.round())
	stands.call(Vector2(200, 250), Vector2(150, 124))
	d = (((it.position - lamp.position) / Lamplight.GROUND).normalized()).angle()
	lamp.slides(Vector2.from_angle(d + 0.35))
	await until(func(): return it.state == "burns", 90)
	check(it.state == "burns", "nearly at her is at her,")
	stands.call(Vector2(200, 250), Vector2(150, 124))
	lamp.slides(Vector2.from_angle(d + 0.55))
	await until(func(): return lamp.fast <= 0.0, 120)
	check(it.state == "rest", "and beside her is beside her")

	# the night
	stands.call(Vector2(-170, 284))
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("night") and get_tree().get_nodes_in_group("hands").size() > 2, "where no light gets, there are hands (%d)" % (1000 - hero.hp))
	check(hero.kb_dir.dot((lamp.position - Vector2(-170, 284)).normalized()) > 0.9, "and they throw him back into it")
	stands.call(Vector2(120, 262))
	await frames(100)
	check(hero.hp == 1000, "in the light there are none")
	it.hp = roundi(it.max_hp * 0.12)
	await frames(60)
	check(square.wide < Despair.LEAST + 12.0 and square.look(Vector2(120, 290)) == Lamplight.NIGHT, "the weaker she gets, the weaker it gets, too (%d px)" % square.wide)

	# The Long Shadow
	does.call("shadow", Vector2(120, 84))
	check(it.state == "stirs", "her shadow stirs")
	await frames(40)
	check(square.look(hero.position) == Lamplight.WAKES and hero.hp == 1000, "one sees it wake,")
	await until(func(): return it.state == "wakes", 30)
	await frames(2)
	check(hero.hp == 1000 - harm.call("shadow"), "and then it has hands (%d)" % (1000 - hero.hp))
	does.call("shadow", Vector2(120, 64))
	await until(func(): return it.state == "wakes", 60)
	await frames(2)
	check(hero.hp == 1000 - harm.call("shadow"), "all the way out")
	does.call("shadow", Vector2(90, 230))
	check(it.huge.holds(hero.position, lamp.position) and square.look(Vector2(120, 100)) != Lamplight.WAKES, "she comes between him and his light, wherever he is:")
	var steep := [at.call(it.huge_way + 0.45, 150.0), at.call(it.huge_way + 0.6, 150.0), at.call(it.huge_way, 20.0)].map(func(p): return it.huge.holds(p, lamp.position))
	check(steep == [true, false, false], "the nearer she is to it, the larger is what she throws")
	await until(func(): return it.state == "wakes", 60)
	d = Lamplight.far(it.position, lamp.position)
	check(absf(d - Despair.STEPS_UP) < 1.0 and it.before(hero.position), "there she stands, right at the light, and looks at him (%d px)" % d)
	does.call("shadow", Vector2(120, 84))
	await frames(4)
	hero.position = Vector2(200, 120)
	await until(func(): return it.state == "again", 120)
	check(hero.hp == 1000, "beside it he is safe,")
	check(it.huge.holds(hero.position, lamp.position), "but there it comes once more")
	hero.safe_until = never
	await until(func(): return it.state == "rest", 120)
	check(it.times == 2 and it.huge == null and not square.shades.any(func(x): return x.huge), "twice, and then it sleeps again")
	does.call("shadow", Vector2(120, 84), 1)
	hero.safe_until = never
	await until(func(): return it.state == "rest", 300)
	check(it.times == 3, "in the second half three times")
	does.call("shadow", Vector2(120, 84))
	await frames(6)
	lamp.slides(Vector2(1, 0))
	await until(func(): return it.state == "again", 120)
	check(hero.hp == 1000 and lamp.position.x > 200.0, "and where the light goes, it falls elsewhere")

	# Come Here
	stands.call(Vector2(120, 108))
	it.hugged_at = -100000
	await until(func(): return it.state == "opens", 100)
	check(it.state == "opens" and it.marker.holds(Vector2(120, 108)) and not it.marker.holds(Vector2(120, 140)) and it.marker.holds(Vector2(60, 118)), "who stands before her for long: her arms go open")
	await until(func(): return hero.hp < 1000, 80)
	check(hero.hp == 1000 - harm.call("embrace"), "and close on him (%d)" % (1000 - hero.hp))
	check(get_tree().get_nodes_in_group("hands").size() > 20, "(and with them hands all over the ground)")
	stands.call(Vector2(120, 108))
	it.hugged_at = -100000
	await until(func(): return it.state == "opens", 100)
	hero.position = Vector2(180, 130)
	await until(func(): return it.state == "empty", 100)
	full = it.hp
	it.take_hit(40, it.position + Vector2(0, -30), blow)
	check(hero.hp == 1000 and full - it.hp == 60, "if there is nobody in them she stands there, open (%d)" % (full - it.hp))
	stands.call(Vector2(120, 141))
	it.hugged_at = -100000
	await frames(120)
	check(it.state == "rest", "(behind her she has no arms)")
	stands.call(Vector2(120, 108))
	it.hugged_at = Game.now() - Despair.LONELY + 1500
	for i in 120:                                      # (she moves away from him, and he goes with her)
		hero.position = it.position + Vector2(0, -14)
		await frames(1)
		if i == 80:
			check(it.state == "rest", "she doesn't do it again so soon:")
	check(it.state in ["opens", "closes"], "it takes her a while")

	# Round and Round
	does.call("round", Vector2(120, 230))
	await until(func(): return folk.call().size() == 6 and folk.call().all(func(m): return m.there()), 90)
	var r: Lamplight.Round = round_.call()
	check(folk.call().size() == 6 and r != null and not r.ten, "six of them go round the light")
	await until(func(): return r.men[0].shade.wakes > 0.5, 90)
	hero.position = at.call(r.angle + r.at[2], 90.0)
	check(square.look(hero.position) == Lamplight.WAKES and hero.hp == 1000, "at first they only throw a shadow,")
	await until(func(): return r.men[0].shade.wakes >= 1.0, 90)
	hero.position = at.call(r.angle + r.at[2], 90.0)
	hero.safe_until = 0
	await frames(3)
	check(hero.hp == 1000 - harm.call("round"), "then it is the spoke of a wheel (%d)" % (1000 - hero.hp))
	hero.hp = 1000
	hero.kb_px = 0
	hero.safe_until = 0
	for i in 60:
		hero.position = at.call(r.angle + r.at[2] + PI / 6.0, 90.0)
		await frames(1)
	check(hero.hp == 1000, "between two of them he can walk along")
	var m0 := r.men[2]
	full = it.hp
	m0.take_hit(10, m0.position - Vector2.from_angle(m0.dir * PI / 4.0) * Lamplight.GROUND * 20.0, blow)
	check(not m0.dead and it.hp == full, "a blow from behind goes through him as through smoke;")
	m0.take_hit(10, m0.position + Vector2.from_angle(m0.dir * PI / 4.0) * Lamplight.GROUND * 20.0, blow)
	check(m0.dead and full - it.hp == hurts.call("faced") and not square.shades.has(m0.shade), "look him in the face, and he is gone, and his shadow with him (%d)" % (full - it.hp))
	hero.position = Vector2(120, 290)
	lamp.slides(Vector2(1, 0), 1.2)
	await until(func(): return folk.call().is_empty(), 90)
	check(folk.call().is_empty() and round_.call() == null, "and when the light gets out from among them they have lost it")
	await until(func(): return it.state == "rest", 90)
	check(it.state == "rest", "(it is over)")

	does.call("round", Vector2(120, 230))
	lamp.position = Vector2(-54, 62)
	await until(func(): return folk.call().size() == 6, 90)
	check(Despair.RINGS.grow(1).has_point(lamp.position) and folk.call().all(func(m): return Lamplight.STONES.has_point(m.position)), "beside a wall there is no room for them: hands push it out into the square (to %s)" % lamp.position.round())

	does.call("round", Vector2(120, 250), 1)
	hero.safe_until = never
	await until(func(): return folk.call().size() == 12 and folk.call().all(func(m): return m.there()), 90)
	r = round_.call()
	var a_in: float = ((r.men[0].position - lamp.position) / Lamplight.GROUND).angle()
	var a_out: float = ((r.men[6].position - lamp.position) / Lamplight.GROUND).angle()
	await frames(50)
	var b_in := angle_difference(a_in, ((r.men[0].position - lamp.position) / Lamplight.GROUND).angle())
	var b_out := angle_difference(a_out, ((r.men[6].position - lamp.position) / Lamplight.GROUND).angle())
	check(absf(b_in) > 0.1 and absf(b_in + b_out) < 0.02 and Lamplight.far(r.men[6].position, lamp.position) > 80.0, "in the second half six more, further out, and those go the other way")
	it._clears()
	it._rest(1000000)

	# Everyone Leaves
	does.call("leave", Vector2(120, 290))
	hero.safe_until = never
	await until(func(): return folk.call().size() == 8 and folk.call().all(func(m): return m.there()), 120)
	await frames(10)
	var eight: Array = folk.call()
	check(eight.all(func(m): return m.shade.wakes > 0.0 and m.shade.wakes < 1.0) and square.look(at.call(it.leave_way + PI / 8.0, 90.0)) == Lamplight.WAKES and square.look(at.call(it.leave_way, 90.0)) == Lamplight.LIT, "eight of them come up, and their shadows wake before them")
	var out := func(m) -> float: return Lamplight.far(m.position, lamp.position)
	var before_: Array = eight.map(out)
	await until(func(): return eight[0].shade.wakes >= 1.0, 90)
	await frames(20)
	var after: Array = eight.map(out)
	check(range(8).all(func(i): return after[i] - before_[i] > 12.0) and eight.all(func(m): return ((m.position - lamp.position) / Lamplight.GROUND).normalized().dot(Vector2.from_angle(m.dir * PI / 4.0)) > 0.8), "then they walk out of the light, and nobody looks back")
	var one: Lamplight.Townsman = eight[0]
	hero.safe_until = 0
	hero.position = at.call(it.leave_way + PI / 8.0, 120.0)
	await frames(2)
	check(hero.hp == 1000 - harm.call("leave"), "who stands in their way stands in their shadow (%d)" % (1000 - hero.hp))
	hero.hp = 1000
	hero.kb_px = 0
	hero.safe_until = 0
	hero.position = one.position + (lamp.position - one.position).normalized() * 3.0
	await frames(2)
	check(hero.hp == 1000 - harm.call("leave"), "or they walk over him (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	hero.position = Vector2(120, 290)
	await until(func(): return it.waves == 2, 90)
	await until(func(): return folk.call().filter(func(m): return m.there()).size() > 8, 60)
	var ways_: Array = folk.call().filter(func(m): return not m in eight).map(func(m): return absf(angle_difference(((m.position - lamp.position) / Lamplight.GROUND).angle(), it.leave_way)))
	check(ways_.size() == 8 and ways_.min() < 0.01, "and then eight more, where those have left room")
	lamp.position = one.position + ((one.position - lamp.position) / Lamplight.GROUND).normalized() * Lamplight.GROUND * 40.0
	var d0: float = out.call(one)
	await frames(30)
	check(out.call(one) > d0 + 10.0 and not one.dead, "the lantern beyond them turns them round")
	lamp.position = Despair.MIDDLE
	await until(func(): return it.stolen > 0.0, 500)
	var had := it.stolen
	await until(func(): return folk.call().is_empty(), 700)
	check(had >= Despair.EACH - 0.001 and it.stolen >= 0.3, "who gets out into the dark takes a little of it along (%.2f)" % it.stolen)
	await until(func(): return it.state == "rest", 200)
	it._rest(1000000)
	hero.position = Vector2(120, 200)
	await frames(600)
	check(it.stolen == 0.0, "it comes back, slowly")
	does.call("leave", Vector2(120, 290))
	hero.safe_until = never
	await until(func(): return folk.call().size() == 8 and folk.call().all(func(m): return m.there()), 120)
	one = folk.call()[0]
	for m in folk.call().slice(2):
		m.goes()
	it.stolen = 0.3
	one.take_hit(10, one.position + Vector2.from_angle(one.dir * PI / 4.0) * Lamplight.GROUND * 16.0, blow)
	check(one.dead and it.stolen == 0.3 and it.get_parent().get_children().any(func(n): return n is Lamplight.Bit and n.lamp == lamp), "he who is looked in the face gives it back:")
	await until(func(): return it.stolen < 0.3, 160)
	check(absf(it.stolen - 0.3 + Despair.EACH) < 0.001 and it.state == "calling", "it finds its way to the lantern")

	# The Red Scarf
	does.call("scarf", Vector2(60, 230))
	await until(func(): return it.state == "hangs", 60)
	check(it.hunting() and not it.is_in_group("foe") and it.scarf.visible == false or it.state == "hangs", "the light goes low, and she is gone")
	await frames(20)
	check(it.scarf.visible and it.marker.visible and it.marker.holds(hero.position), "all that one sees of her is where she will come")
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("scarf"), "and there she comes (%d)" % (1000 - hero.hp))
	does.call("scarf", Vector2(60, 230))
	await until(func(): return it.state == "flies", 100)
	var u := ((it.goal - it.from) / Lamplight.GROUND).normalized()
	hero.position += Vector2(-u.y, u.x) * Lamplight.GROUND * 40.0 * (1.0 if hero.position.x < 120.0 else -1.0)
	await until(func(): return it.state == "slips", 60)
	check(hero.hp == 1000, "out of it to the side, and she runs past him")
	hero.safe_until = never
	hero.position = Vector2(200, 270)
	await until(func(): return it.state == "hangs", 60)
	hero.safe_until = 0
	it.state_at += 3000                                # (she takes her time)
	await frames(90)
	check(hero.hp == 1000 and square.look(hero.position) == Lamplight.NIGHT, "in this dark there are no hands: there is she")
	hero.safe_until = never
	await until(func(): return it.state == "comes", 600)
	check(it.hunts == 4, "four times")
	await until(func(): return it.state == "breathes", 60)
	full = it.hp
	it.take_hit(40, it.position + Vector2.from_angle(it.dir * PI / 4.0) * Lamplight.GROUND * 20.0, blow)
	check(full - it.hp == 60, "then she is out of breath (%d)" % (full - it.hp))
	does.call("scarf", Vector2(60, 230))
	hero.safe_until = never
	await until(func(): return it.state == "hangs", 60)
	lamp.position = (it.from + hero.position) / 2.0
	hero.position = hero.position
	full = it.hp
	await until(func(): return it.state == "burns", 100)
	check(it.state == "burns" and full - it.hp == hurts.call("burns"), "if his lantern stands in her way she runs into it")
	check(it.light() > 100.0, "and it burns up again")

	# You Were Always Alone
	does.call("alone", Vector2(120, 230), 1)
	await until(func(): return it.state == "alone", 90)
	r = round_.call()
	check(r != null and r.ten and folk.call().size() == 10 and said.call("YOU WERE ALWAYS ALONE.") and lamp.shut, "ten of them shut the light in")
	check(Lamplight.far(it.position, r.hers()) < 2.0 and it.dir in [1, 2, 3], "and she and Mae stand among them, and look out at him")
	await until(func(): return r.men[0].shade.wakes >= 1.0, 120)
	hero.safe_until = never
	var lit := 0
	for i in 72:
		lit += int(square.look(at.call(TAU * i / 72.0, 80.0)) < Lamplight.AWAKE)
	check(lit >= 6 and lit <= 11 and square.look(at.call(r.angle, 80.0)) < Lamplight.AWAKE, "only over the smallest of them it gets out (%d degrees)" % (lit * 5))
	hero.position = at.call(r.angle + PI, 90.0)
	hero.safe_until = 0
	hero.hp = 1000
	await frames(3)
	check(hero.hp == 1000 - harm.call("ring"), "everywhere else there are hands (%d)" % (1000 - hero.hp))
	hero.kb_px = 0
	hero.safe_until = 0
	hero.hp = 1000
	var a0 := r.angle
	for i in 90:
		hero.position = at.call(r.angle, 72.0)
		await frames(1)
	check(hero.hp == 1000 and absf(r.angle - a0) > 0.4, "in it he is safe, if he goes along with it")
	hero.position = at.call(r.angle + 1.0, 30.0)
	hero.safe_until = never
	await frames(30)
	check(Lamplight.far(hero.position, lamp.position) > 55.0, "nobody stays inside")
	m0 = r.men[4]
	m0.take_hit(10, m0.position + Vector2.from_angle(m0.dir * PI / 4.0) * Lamplight.GROUND * 20.0, blow)
	await frames(2)
	check(square.look(at.call(r.angle + r.at[4], 80.0)) < Lamplight.AWAKE, "where one of them is gone it gets out, too")
	it.take_hit(roundi(it.max_hp * Despair.BREAKS) + 1, it.position + Vector2.from_angle(it.dir * PI / 4.0) * Lamplight.GROUND * 20.0, blow)
	await frames(2)
	check(it.state == "dazed" and folk.call().is_empty() and not lamp.shut, "strike her there, and the ring breaks")

	# the end
	stands.call(Vector2(60, 240))
	var gone := [false]
	it.died.connect(func() -> void: gone[0] = true)
	it.hp = roundi(it.max_hp * Despair.LEFT) + 5
	it.take_hit(400, it.position + Vector2(0, -20), blow)
	check(it.ending and not it.dead and it.hp == roundi(it.max_hp * Despair.LEFT) and not hero.is_physics_processing(), "this fight cannot be won")
	full = it.hp
	it.take_hit(400, it.position + Vector2(0, -20), blow)
	lamp.take_hit(10, hero.position, blow)
	check(it.hp == full and lamp.fast == 0.0, "(nothing that he does helps)")
	await until(func(): return it.state == "end_walks", 90)
	await frames(30)
	check(said.call("YOU'RE ALONE.") and folk.call().size() == 8, "everyone leaves: YOU'RE ALONE.")
	await until(func(): return it.state == "end_looks", 200)
	await frames(30)
	check(said.call("YOU WERE ALWAYS ALONE.") and it.anim == "death", "she, too, and looks round once")
	await until(func(): return it.state == "end_kneels" and said.call("I KNOW."), 500)
	check(hero.position == Despair.KNEES and hero.sprite.frame == int(Hero.ACTIONS["death"][0]) * 8 * hero.sprite.hframes + Hero.ROW_OF_DIR8[6] * hero.sprite.hframes + 2 and lamp.low and not it.sprite.visible, "he goes down on one knee beside his lantern: I KNOW.")
	await until(func(): return it.state == "end_book", 200)
	await until(func(): return said.call("DO YOU WANT TO SAVE THEM?"), 200)
	check(said.call("DO YOU WANT TO SAVE THEM?") and it.freed != null and it.freed.entry["name"] == "The Book", "in the black a book floats open")
	await until(func(): return lamp.grey, 400)
	check(it.state == "end_yes" and lamp.grey, "YES. And its light is another")
	await until(func(): return it.state == "end_dawns", 400)
	await until(func(): return it.state == "end_page", 300)
	await frames(2)
	check(folk.call().is_empty() and square.dawn > 372.0, "one swing, and they are gone, and it is morning")
	check(it.get_parent().get_children().any(func(n): return n is Lamplight.Leaf), "and a torn page comes down")
	await until(func(): return gone[0], 400)
	check(gone[0] and it.dead and hero.is_physics_processing() and not hero.dead, "it is over, and he can go")

	# he falls
	await wait_for("overworld.gd", 900)
	await until(func(): return not Game._busy, 300)
	Game.return_area = "mae-house"
	Game.go("arena", "start", "despair")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var again: Despair = get_tree().get_first_node_in_group("boss")
	await until(func(): return again.state == "rest", 500)
	hero.max_hp = 1000
	hero.hp = 1000
	again.turn_i = Despair.TURNS[0].find("round")
	again._next(hero)
	await until(func(): return folk.call().size() == 6, 120)
	hero.hp = 1
	hero.safe_until = 0
	hero.take_hit(10, again.position, blow)
	await until(func(): return again.state == "rest" and folk.call().is_empty(), 120)
	check(hero.dead and again.state == "rest" and folk.call().is_empty(), "when he has fallen nobody stays")


func thornwall() -> void:
	# its own fight: it knocks with both wings of the gate, and pulls at everything, and what it has put into the ground is rotten there; if nothing is left to pull at, it falls on its back
	Game.return_area = "mae-house"
	Game.go("arena", "start", "thornwall")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: Thornwall = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Thornwall Sentinel" and it.max_hp == Thornwall.HP, "the Thornwall Sentinel has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var wall := it.wall
	var home := Wattle.Wall.HOME
	var harm := func(move: String) -> int: return roundi(it.damage * float(Thornwall.HARM[move]))
	var hurts := func(how: String) -> int: return roundi(it.max_hp * float(Thornwall.HURT[how]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var fell := func(why: String) -> bool: return it.state in ["falls", "bare"] and it.why == why and it.bare_ms == Thornwall.LIES[why]
	var feet := func() -> Array: return get_tree().get_nodes_in_group("roots").filter(func(f): return not f.is_queued_for_deletion())
	check(Drift.columns(it.get_parent()).all(func(c): return c.size.x > 32 or c.size.y > 32), "a road has no columns")
	await until(func(): return it.state_at >= 0, 300)
	check(it.state == "waits" and wall.whole and not it.sprite.visible and not it.is_in_group("foe") and it.guard.get_parent() != null, "a wall, a guard on top of it, and nobody in it")
	await until(func(): return it.state == "tears", 200)
	await frames(2)
	check(not wall.whole and it.sprite.visible and said.call("NONE ENTER..."), "it tears itself out of it, and there is a gap")
	await until(func(): return it.state == "rest", 300)
	await frames(2)
	check(it.is_in_group("foe") and absf(it.position.y - Thornwall.LINE) < 1.0, "and stands in the way")

	var stands := func(his: Vector2, half := 0) -> void:   # as at the beginning of a move
		it._clears()
		for n in get_tree().get_nodes_in_group("roots"):
			n.remove_from_group("roots")
			n.queue_free()
		for n in it.hooks() + ([it.net] if is_instance_valid(it.net) else []):
			n.remove_from_group("hooks")
			n.queue_free()
		wall.walks = false
		wall.rots(-1)
		wall.position.y = home
		wall.from = home
		wall.to = home
		it.position = Vector2(120, Thornwall.LINE)
		it.late = half == 1
		it.hp = it.max_hp if half == 0 else it.max_hp / 2
		it.shut_at = Game.now()
		it.near_since = Game.now()
		it.jolted = -9999
		it.rest_ms = 1000000                               # (one move, and no more)
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
		it._face(his - it.position)
		it.dir = it.aim
	var does := func(move: String, his: Vector2, half := 0) -> void:
		stands.call(his, half)
		it.turn_i = Thornwall.TURNS[half].find(move)
		it._next(hero)
		check(it.attack == move, "(%s)" % move)

	# it stands in the way
	stands.call(Vector2(60, 90))
	await frames(3)
	check(hero.position.y >= home + Wattle.Wall.NEAR - 0.1, "nobody gets into the wall,")
	stands.call(Vector2(120, 90))
	it.position.x = 72
	await frames(3)
	check(hero.position.y >= home + Wattle.Wall.NEAR - 0.1, "and nobody through the gap")
	stands.call(Vector2(Stage.LEFT + 12, 290))
	await frames(400)
	check(absf(it.position.x - Thornwall.FROM) < 2.0 and it.position.y == Thornwall.LINE and it.dir == 3, "wherever he goes it goes, too, and looks at him (%s)" % it.position)
	stands.call(Vector2(300, 240))
	await frames(30)
	var x0 := it.position.x
	await frames(30)
	check(it.anim in ["side", "walk"] and absf(it.position.x - x0 - Thornwall.KEEPS * 0.5) < 2.0, "to the side, step by step (%d px)" % (it.position.x - x0))
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 40, "a blow is a blow (%d)" % (full - it.hp))

	# Knock, Knock
	does.call("root", Vector2(120, 178))
	await frames(3)
	check(it.state == "raises" and it.red.visible and it.red.holds(hero.position) and it.red.radius == Thornwall.RING and it.anim == "slam_windup" and hero.hp == 1000, "one wing of the gate goes up, and one sees where it will come down")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("root") and it.state == "knocks" and it.anim == "slam" and said.call("KNOCK,") and get_tree().get_nodes_in_group("roots").is_empty(), "down it comes (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	check(it.red.landed_at < 0 and it.red.holds(hero.position), "and at once one sees where the other one will")
	await until(func(): return it.state == "knocked" and it.struck, 60)
	check(it.anim == "knock" and feet.call().size() == 1 and said.call("KNOCK."), "that one leaves a cane there,")
	var f: Wattle.Foot = feet.call()[0]
	check(f.rooted() and f.is_in_group("foe") and Wattle.far(f.position, hero.position) < Thornwall.RING, "and it holds")
	hero.position = Vector2(60, 190)
	await until(func(): return feet.call().size() == 2, 160)
	check(it.knocked == 3, "(twice it knocks, always with both)")
	hero.position = Vector2(180, 200)
	await until(func(): return it.state == "rears", 60)
	await frames(2)
	check(it.red.radius == Thornwall.BOTH and it.red.radius > Thornwall.RING * 1.7, "and then both of them together")
	await until(func(): return it.state == "crashes" and it.struck, 90)
	check(feet.call().size() == 3 and said.call("NOBODY."), "nobody opens")
	await until(func(): return it.state == "strains", 90)
	await frames(6)
	check(it.position.y == Thornwall.LINE and it.roots().size() == 3, "it leaps back to where it stands in the way, with all three in its hands (%s)" % it.position)
	check(it.bands.visible and it.bands.ways.size() == 3 and it.roots().all(func(r): return it.bands.holds(r.position) and it.bands.holds((r.position + it.position) / 2.0)) and not it.bands.holds(Vector2(300, 280)), "and then it pulls at them, and one sees where they will come along")
	f = it.roots()[0]
	hero.position = f.position.lerp(it.position, 0.3)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 80)
	check(it.state == "pulls" and hero.hp == 1000 - harm.call("heave") and hero.kb_dir.dot((it.position - hero.position).normalized()) > 0.9, "whoever stands there goes along, to it (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 60)
	await frames(20)
	check(feet.call().is_empty(), "(and they are gone)")

	does.call("root", Vector2(120, 210))
	hero.safe_until = never
	await until(func(): return it.state == "strains", 400)
	full = it.hp
	f = it.roots()[0]
	var there := f.position
	f.take_hit(10, hero.position, blow)
	check(it.roots().size() == 2 and it.hp == full and f.way == Wattle.Foot.CUT, "one blow, and it is cut: it was rotten there")
	await frames(20)
	check(full - it.hp == hurts.call("snap") and it.state == "strains" and it.bands.ways.size() == 2, "and it flies back at the hand that pulled (%d)" % (full - it.hp))
	hero.position = there.lerp(it.position, 0.5) + Vector2(70, 0)
	hero.safe_until = 0
	await until(func(): return it.state == "rest", 120)
	check(hero.hp == 1000, "beside them he is safe")
	does.call("root", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return it.state == "strains", 500)
	check(it.roots().size() == 4 and it.knocked == 6, "(in the second half it knocks once more)")
	for r in it.roots():
		r.take_hit(10, hero.position, blow)
	await frames(2)
	check(fell.call("root"), "cut them all, and it has nothing to pull at, and falls on its back")
	await until(func(): return it.state == "bare", 60)
	await frames(6)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "there it lies, open (%d)" % (full - it.hp))
	hero.position = it.position + Vector2(20, 12)
	await until(func(): return it.red.visible and it.red.landed_at < 0, 200)
	check(it.state == "bare" and it.red.holds(hero.position), "before it is up again one sees that it will be")
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 80)
	check(hero.hp == 1000 - harm.call("root") and it.state in ["bare", "mends"], "and up it comes, and thorns all round it (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return it.state == "rest", 300)
	check(it.state == "rest" and it.anim != "bare", "till it has woven itself together again")
	does.call("root", Vector2(120, 141))
	await until(func(): return hero.hp < 1000, 160)
	check(hero.hp == 1000 - harm.call("root"), "at its very feet he isn't safe from them")

	# None Enter
	stands.call(Vector2(120, 158))
	it.shut_at = -100000
	it._rest(1000000)
	await until(func(): return it.state == "opens", 120)
	check(it.state == "opens" and it.marker.holds(hero.position) and not it.marker.holds(Vector2(120, 139)) and it.marker.holds(Vector2(120, 188)) and not it.marker.holds(Vector2(120, 196)) and said.call("NONE ENTER..."), "who stands near it for long: its wings open")
	await until(func(): return hero.hp < 1000, 80)
	check(hero.hp == 1000 - harm.call("shut") and it.state == "shuts" and hero.kb_dir.y > 0.9, "and shut, and he is outside (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 60)
	it._rest(1000000)
	hero.position = Vector2(120, 158)
	hero.kb_px = 0
	await frames(200)
	check(it.state == "rest", "it doesn't do it again so soon")
	stands.call(Vector2(120, 158), 1)
	hero.safe_until = never
	it.shut_at = -100000
	it._rest(1000000)
	await until(func(): return it.state == "opens", 120)
	hero.position = Vector2(120, 200)
	await until(func(): return it.state == "again", 120)
	await frames(2)
	check(it.state == "again" and it.marker.visible and it.marker.holds(hero.position), "in the second half it comes one step after him, and shuts once more")
	await until(func(): return it.state == "shuts", 60)
	check(it.position.y > Thornwall.LINE + 20.0 and it.position.y < Thornwall.LINE + 51.0, "(%s)" % it.position)
	await until(func(): return it.state == "rest", 60)
	stands.call(Vector2(120, 139))
	it.shut_at = -100000
	it._rest(1000000)
	await until(func(): return it.state == "holds", 200)
	check(it.state == "holds" and hero.hp == 1000 and it.z_index == 1, "right at its breast there is room for him, and he is in there with it")
	await frames(3)
	check(it.ghost.visible, "(one sees him through its wings)")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "from in there a blow hurts it more (%d)" % (full - it.hp))
	full = it.hp
	it.take_hit(40, Vector2(120, 190), blow)
	check(full - it.hp == 14, "from outside it is a shut gate (%d)" % (full - it.hp))
	await until(func(): return it.marker.visible, 100)
	check(it.marker.holds(hero.position), "then it notices him,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("squeeze") and it.state == "squeezes", "and squeezes (%d)" % (1000 - hero.hp))
	stands.call(Vector2(120, 139))
	it.shut_at = -100000
	it._rest(1000000)
	await until(func(): return it.state == "holds", 200)
	await frames(40)
	hero.position = Vector2(170, 150)
	await frames(4)
	check(it.state == "rest" and hero.hp == 1000 and it.z_index == 0, "who slips out in time is free")

	# Wait a Bit
	does.call("hook", Vector2(80, 230))
	await frames(4)
	var seen := func() -> Array: return it.lanes.filter(func(m): return m.visible and m.landed_at < 0)
	check(it.state == "aims" and seen.call().size() == 3 and it.lanes[0].holds(hero.position) and it.lanes[0].aims, "it aims at him, and to both sides of him")
	await until(func(): return it.bands.visible, 60)
	check(it.bands.ways.size() == 3 and it.bands.holds(hero.position) and seen.call().is_empty(), "(and then one sees all of it)")
	await until(func(): return it.state == "reels", 90)
	check(it.state == "reels" and hero.hp == 1000 - harm.call("hook") and it.hooks(Wattle.Hook.HAS_HIM).size() == 1 and it.hooks(Wattle.Hook.FLIES).is_empty(), "the thorns of this one point back (%d), and the others let go" % (1000 - hero.hp))
	var d0 := Wattle.far(hero.position, it.position)
	hero.hp = 1000
	hero.hurt_until = 0
	hero.safe_until = 0
	hero.touch_move = (hero.position - it.position).normalized()
	await frames(60)
	var d1 := Wattle.far(hero.position, it.position)
	check(d0 - d1 > 48.0 and d0 - d1 < 96.0 and hero.hp < 1000 and (1000 - hero.hp) % harm.call("thorn") == 0, "who pulls away is held, and they go in deeper (%d px nearer, %d)" % [d0 - d1, 1000 - hero.hp])
	does.call("hook", Vector2(80, 230))
	await until(func(): return it.state == "reels", 120)
	hero.safe_until = never
	hero.hurt_until = 0
	full = it.hp
	hero.touch_move = (it.position - hero.position).normalized()
	await until(func(): return it.state == "falls", 60)
	hero.touch_move = Vector2.ZERO
	check(fell.call("hook") and full - it.hp == hurts.call("snap"), "who goes back a little is free; and it pulls at nobody, and falls")
	does.call("hook", Vector2(80, 200))
	await until(func(): return it.state == "reels", 90)
	hero.hp = 1000
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 260)
	check(hero.hp == 1000 - harm.call("thrown") and hero.toss_from > 0 and it.state == "pulls", "whom it has pulled all the way in, it throws (%d)" % (1000 - hero.hp))
	does.call("hook", Vector2(80, 230))
	await until(func(): return it.state == "flings", 90)
	hero.position = Vector2(-60, 280)
	hero.safe_until = never
	await until(func(): return it.state == "tugs", 90)
	var h: Array = it.hooks(Wattle.Hook.STUCK)
	check(it.state == "tugs" and hero.hp == 1000 and h.size() == 3 and h.all(func(q): return q.is_in_group("foe")), "those that miss him stick in the ground")
	h[1].take_hit(10, hero.position, blow)
	await frames(2)
	check(fell.call("hook"), "and one can cut that, too")
	does.call("hook", Vector2(80, 230), 1)
	hero.safe_until = never
	await until(func(): return it.state == "tugs", 200)
	check(it.goals.size() == 5 and it.hooks(Wattle.Hook.STUCK).size() == 5 and not it.bands.visible, "(in the second half five of them)")
	hero.position = it.position.lerp(it.goals[1], 0.6)
	await until(func(): return it.bands.visible, 60)
	check(it.bands.holds(hero.position) and it.state == "tugs", "then one sees that it tears them out,")
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 80)
	check(hero.hp == 1000 - harm.call("tears") and it.hooks(Wattle.Hook.STUCK).is_empty(), "and it does, along the same ways (%d)" % (1000 - hero.hp))

	# Over and Under
	does.call("stitch", Vector2(120, 150))
	await frames(3)
	check(it.state == "lifts" and it.red.holds(hero.position), "first both hands go in, before its feet,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("plant") and it.state == "plants", "(%d)" % (1000 - hero.hp))
	does.call("stitch", Vector2(120, 200))
	await until(func(): return it.threads[0].size() == 1, 90)
	f = it.threads[0][0]
	check(f.kind == Wattle.Foot.UNDER and f.marker.holds(hero.position) and f.marker.radius == Wattle.Foot.RING, "under the ground it comes along,")
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("stitch"), "and up, and down again (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	hero.position = Vector2(200, 270)
	await until(func(): return it.state == "strains", 400)
	var seam: Array = it.threads[0]
	check(seam.size() == Thornwall.STITCHES[0] and range(9).all(func(i): return seam[i].kind == (Wattle.Foot.UNDER if i % 2 == 0 else Wattle.Foot.OVER)) and Wattle.far(seam[8].position, hero.position) < 40.0, "over and under, nine times, and always after him")
	await until(func(): return it.bands.visible and it.bands.ways.size() == 9, 30)       # (the last one has just come up)
	hero.position = (seam[2].position + seam[3].position) / 2.0
	hero.hp = 1000
	hero.safe_until = 0
	check(it.bands.holds(hero.position) and it.bands.ways.size() == 9, "then one sees the seam,")
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("seam") and it.state == "pulls", "and it is pulled tight (%d)" % (1000 - hero.hp))
	does.call("stitch", Vector2(120, 200), 1)
	hero.safe_until = never
	await until(func(): return it.state == "strains", 600)
	check(it.threads.all(func(q): return q.size() == 7) and it.threads[0][0].side != it.threads[1][0].side, "in the second half with two threads, one from each hand")
	does.call("stitch", Vector2(120, 200))
	hero.safe_until = never
	await until(func(): return it.threads[0].size() == 4 and it.threads[0][2].rooted(), 300)
	full = it.hp
	it.threads[0][2].take_hit(10, hero.position, blow)
	await frames(2)
	check(fell.call("stitch") and it.roots().is_empty(), "it is one cane: cut it anywhere, and all of it is loose")
	await frames(20)
	check(full - it.hp == hurts.call("snap"), "(and it flies back)")

	# None Leave
	does.call("net", Vector2(120, 240))
	await until(func(): return it.state == "weaves" and it.net.fill > 0.1, 160)
	var net := it.net
	check(said.call("NONE LEAVE...") and net.knots.size() == 95 and net.holds(hero.position) and net.holds(Vector2(Stage.LEFT + 10, 290)) and net.holds(Vector2(Stage.RIGHT - 10, 110)), "they go all over the ground, and nowhere one can stand")
	var knot: Wattle.Knot = net.knots.filter(func(k): return k.y0 == 252.0 and absf(k.position.x - 120.0) < 24.0)[0]
	check(knot.is_in_group("foe") and not net.knots.back().is_in_group("foe"), "(there are knots in it; and it goes on beyond the road)")
	check(net.knots.all(func(k): return k.position.x > Stage.LEFT + 12 and k.position.x < Stage.RIGHT - 12) and net.held.size() == 3 and net.held.all(func(w): return absf(net.knots[w.y].position.x - it.position.x) < 70.0), "(from one side of the ground to the other; the three nearest go to its hand)")
	hero.position = knot.position + Vector2(0, 12)
	full = it.hp
	knot.take_hit(10, hero.position, blow)
	hero.position = knot.position + Vector2(8, 4)
	check(not net.holds(hero.position) and net.holds(knot.position + Vector2(0, 20)), "where one is cut there is a hole")
	await until(func(): return it.state == "hauls", 200)
	await frames(14)
	check(hero.hp == 1000 and is_instance_valid(net) and net.gone < 0, "and there he stands when it is pulled")
	check(absf(net.off - Wattle.Net.HAUL) < 0.6 and absf(knot.position.y - knot.y0 + Wattle.Net.HAUL) < 1.1 and net.holds(hero.position) and not net.holds(hero.position - Vector2(0, Wattle.Net.HAUL)), "but it hauls it in, and the hole goes along")
	hero.position.y -= Wattle.Net.HAUL
	await until(func(): return it.state == "rest", 200)
	check(hero.hp == 1000 and not is_instance_valid(net), "and he with it; twice, and it is all in its hands")
	does.call("net", Vector2(120, 240))
	await until(func(): return hero.hp < 1000, 260)
	check(hero.hp == 1000 - harm.call("net") and it.state == "pulls" and hero.toss_from > 0, "else it takes him along (%d)" % (1000 - hero.hp))
	does.call("net", Vector2(120, 240))
	hero.safe_until = never
	await until(func(): return it.state == "weaves" and it.net.fill > 0.3, 200)
	full = it.hp
	var near: Array = it.net.knots.filter(func(k): return k.y0 == 218.0)
	near[2].take_hit(10, hero.position, blow)
	near[3].take_hit(10, hero.position, blow)
	check(it.net.holes.size() == 1, "(with one blow one of them)")
	for i in 2:
		await frames(1)
		near[3 + i].take_hit(10, hero.position, blow)
	await frames(2)
	check(it.state == "weaves" and it.hp == full and it.net.holes.size() == 3, "(three are not enough)")
	near[5].take_hit(10, hero.position, blow)
	await frames(2)
	check(fell.call("net") and full - it.hp == hurts.call("net"), "with four cut it tears, all of it (%d)" % (full - it.hp))
	does.call("net", Vector2(120, 240), 1)
	hero.safe_until = never
	var pulls := {}
	await until(func(): if it.state == "pulls": pulls[it.state_at] = true; return it.state == "rest", 700)
	check(pulls.size() == Thornwall.HAULS[1], "(in the second half it hauls three times)")

	# it can be done, with a sword, in the time that there is
	does.call("net", Vector2(120, 226))
	await until(func(): return it.state == "weaves", 120)
	hero.safe_until = never
	for i in 300:
		if not is_instance_valid(it.net) or it.net.gone >= 0:
			break
		var left: Array = it.net.knots.filter(func(k): return k.is_in_group("foe"))
		if left:
			left.sort_custom(func(p, q): return p.position.distance_squared_to(hero.position) < q.position.distance_squared_to(hero.position))
			var way: Vector2 = left[0].position - hero.position
			hero.touch_move = way.normalized() * (1.0 if way.length() > 20.0 else 0.2)
			hero.touch_attack = way.length() <= 22.0
		await frames(1)
	hero.touch_move = Vector2.ZERO
	hero.touch_attack = false
	check(fell.call("net"), "(one who is quick gets four of them)")

	# The Wall Walks
	stands.call(Vector2(100, 200), 1)
	it.late = false
	it._next(hero)
	check(it.late and it.attack == "wall" and it.state == "goes" and it.rest_ms < 300, "in the second half it goes back to where it belongs, (and rests less)")
	it.rest_ms = 1000000
	await until(func(): return it.state == "gate", 200)
	await frames(24)
	check(it.position == Vector2(120, home + 4) and it.dir == 2 and wall.rotten >= 0 and wall.sections[wall.rotten] == Wattle.Wall.ROTTEN and it.guard.does != Wattle.Guard.STANDS, "and is a gate again, and shut; and somewhere the wall is rotten")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 14, "shut as it is a blow does little (%d)" % (full - it.hp))
	await until(func(): return not get_tree().get_nodes_in_group("arrows").is_empty(), 60)
	check(get_tree().get_nodes_in_group("arrows").size() == 1 and absf(get_tree().get_first_node_in_group("arrows").to.x - Wattle.Wall.middle(wall.rotten)) < 1.0, "the guard shows him where")
	check(it.marker.visible and it.marker.holds(Vector2(200, home + 20)) and not it.marker.holds(Vector2(200, home + 40)), "one sees how far it will come,")
	await until(func(): return it.steps == 1 and not wall.sliding(), 90)
	check(absf(wall.position.y - home - Thornwall.STRIDE) < 1.0 and it.position.y == wall.position.y + 4, "and it comes, wall and all (%d px)" % (wall.position.y - home))
	it.stop_until = it.state_at + Thornwall.EACH * 2 + 100                                          # (blows hold it still, all through its next step)
	await frames(80)
	check(it.steps == 2, "what held it still doesn't stop the wall for good (%d)" % it.steps)
	hero.position = Vector2(20, wall.position.y + 16)
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("step") and hero.position.y >= wall.position.y + 5.0, "it pushes him before it (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	hero.position = Vector2(120, 285)
	await until(func(): return it.steps == 3 and not seen.call().is_empty(), 90)
	check(seen.call().size() >= 2 and seen.call().any(func(m): return m.holds(hero.position)) and seen.call().all(func(m): return m.radius * 2.0 >= 48.0 and m.position.y > wall.position.y + Thornwall.STRIDE), "under it canes are on their way, from it down to the end of the road: one at him,")
	hero.safe_until = 0
	hero.hp = 1000
	hero.hurt_until = 0
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("spear") and hero.toss_from > 0, "and up they come (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	hero.position = Vector2(120, 285)
	await until(func(): return it.steps == 4 and not seen.call().is_empty(), 90)
	check(seen.call().size() >= 2 and not seen.call().any(func(m): return m.holds(hero.position)), "the next time to both sides of him")
	await until(func(): return it.state == "presses", 500)
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = Vector2(60, 290)
	await frames(30)
	check(it.marker.holds(hero.position), "and at the end there is no room left")
	await until(func(): return it.state == "withdraws", 90)
	check(hero.hp == 1000 - harm.call("pressed"), "(%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 400)
	check(wall.position.y == home and it.position.y == Thornwall.LINE and wall.rotten == -1, "then it goes back")

	does.call("wall", Vector2(100, 200), 1)
	hero.safe_until = never
	await until(func(): return it.state == "gate", 200)
	wall.rots(5)
	var spot := wall.spot
	await frames(2)
	check(spot.is_in_group("foe") and spot.nearest(Vector2(50, 200)) == Vector2(50, wall.position.y), "where it is rotten one can strike it")
	spot.take_hit(10, Vector2(60, 120), blow)
	check(wall.sections[5] == Wattle.Wall.HOLED, "one blow, and there is a hole,")
	spot.take_hit(10, Vector2(60, 120), blow)
	hero.position = Vector2(63, wall.position.y + 8)
	await until(func(): return it.steps == 1 and not wall.sliding(), 90)
	check(it.state == "gate" and hero.position.y > wall.position.y and wall.sections[5] == Wattle.Wall.TORN, "two, and it isn't wide enough yet,")
	spot.take_hit(10, Vector2(60, 120), blow)
	check(wall.sections[5] == Wattle.Wall.OPENED and wall.opened(63) and not wall.opened(40) and not spot.is_in_group("foe"), "three, and it is open")
	await frames(2)
	check(not it.marker.holds(Vector2(63, wall.position.y + 12)) and it.marker.holds(Vector2(20, wall.position.y + 12)) and it.band.holds(Vector2(120, wall.position.y + 12)), "there it is safe,")
	hero.position = Vector2(63, wall.position.y + 10)
	full = it.hp
	await until(func(): return it.state == "falls", 90)
	check(seen.call().is_empty() and fell.call("wall") and full - it.hp == hurts.call("wall") and wall.position.y == home and hero.position.y < it.position.y + 4.0, "and it walks over him, and he is through: the wall falls behind him (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 500)
	await frames(3)
	check(it.position.y == Thornwall.LINE and not wall.whole, "and at home it has grown again")

	# as long as one can see, and still he can get there
	check(Wattle.Wall.SECTIONS.size() == 12 and wall.sections.size() == 12 and Wattle.Wall.middle(0) < Stage.LEFT + 60 and Wattle.Wall.middle(11) > Stage.RIGHT - 60, "the wall goes from one side of the ground to the other")
	for x: float in [Stage.LEFT + 10.0, 120.0, Stage.RIGHT - 10.0]:
		check(range(40).all(func(_i): return absf(Wattle.Wall.middle(Wattle.Wall.somewhere(x)) - x) <= Wattle.Wall.WALK), "(where he can get to in time, from %d)" % x)

	# the end
	stands.call(Vector2(160, 190), 1)
	hero.safe_until = 0
	it.position = Vector2(150, Thornwall.LINE)
	it.take_hit(100000, hero.position, blow)
	check(not it.dead and it.hp == 1 and it.state == "goes_home" and not it.is_in_group("foe"), "it is over, and it goes home")
	await until(func(): return it.dead, 260)
	check(it.dead and it.position == Vector2(120, home + 4) and it.dir == 2 and it.anim == "death", "to where it belongs")
	await until(func(): return it.freed != null, 260)
	check(it.freed != null and it.freed.entry["name"] == "The Gate of Sylvanreach" and it.freed.global_position == it.global_position, "what it was stands there, open")
	await frames(100)
	check(wall.flowers_at > 0 and it.ground.spreads > 0 and it.guard.does == Wattle.Guard.BOWS and said.call("COME IN."), "the wall is in flower, and the guard bows")
	await frames(70)
	var sing := 0
	for n in it.guard.get_parent().get_children():
		sing += int(n is Wattle.Bird and n.frame % 8 >= 4)
	check(sing == 3, "and those from the forest come, sit down on it, and sing (%d)" % sing)
	await wait_for("overworld.gd", 900)


func codex() -> void:
	# its own fight: whatever is written it has to read, to the last word, and it pays for that; and its ink is wet, so whoever steps into it writes
	Game.return_area = "mae-house"
	Game.go("arena", "start", "codex")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: CodexGuardian = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "The Codex Guardian" and it.max_hp == CodexGuardian.HP, "the Codex Guardian has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var harm := func(move: String) -> int: return roundi(it.damage * float(CodexGuardian.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var all := func(group: String) -> Array: return get_tree().get_nodes_in_group(group).filter(func(n): return not n.is_queued_for_deletion())
	var things := func(kind) -> Array: return all.call("unwritten").filter(func(n): return is_instance_of(n, kind))
	var ground: Unwritten.Floor = it.floor_
	check(Drift.columns(it.get_parent()).all(func(c): return c.size.x > 32 or c.size.y > 32), "a library has no broken columns")
	await until(func(): return it.state_at >= 0, 300)
	await frames(2)
	check(it.state == "waits" and not it.sprite.visible and not it.is_in_group("foe") and it.stand.get_parent() != null and ground.blots.size() == 1 and all.call("leaves").size() == CodexGuardian.PAGES[0], "a pedestal, ink on the floor before it, and loose pages; and nobody is there")
	await until(func(): return it.state == "wells", 200)
	await frames(2)
	check(it.sprite.visible and said.call("WHO... READS...?"), "it wells up out of it, and asks")
	await until(func(): return it.state == "rest", 300)
	await frames(2)
	check(it.is_in_group("foe") and it.pages_left == CodexGuardian.PAGES[0] and all.call("leaves").is_empty() and all.call("moths").size() == Unwritten.Moth.WHERE.size(), "and has put them on")

	var stands := func(his: Vector2, half := 0) -> void:   # as at the beginning of a move
		it._clears()
		if half == 1 and it.quills.size() == 1:
			it._quill(-1.0)
		elif half == 0 and it.quills.size() == 2:
			it.quills.pop_back().queue_free()
		for g in ["unwritten", "snails", "leaves"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		ground.blots.clear()
		ground.prints.clear()
		ground.lines.clear()
		ground.boots = 0
		it.position = CodexGuardian.HOME
		it.late = half == 1
		it.pages_left = it.most()
		it.hp = it.max_hp if half == 0 else it.max_hp / 2
		it.owes = 0
		it.read = 0
		it.rest_ms = 1000000                               # (one move, and no more)
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		ground.last = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
		it._face(his - it.position)
		it.dir = it.aim
	var does := func(move: String, his: Vector2, half := 0) -> void:
		stands.call(his, half)
		it.turn_i = CodexGuardian.TURNS[half].find(move)
		it._next(hero)
		check(it.attack == move, "(%s)" % move)
	var walks := func(to: Vector2, most := 200) -> void:   # on his own feet
		for i in most:
			var way: Vector2 = to - hero.position
			if way.length() < 3.0:
				break
			hero.touch_move = way.normalized()
			await frames(1)
		hero.touch_move = Vector2.ZERO
		await frames(1)
	var writes := func(from: Vector2, to: Vector2, steps: int) -> void:   # so many steps, from there to there
		for i in steps:
			var p := Unwritten.Print.new()
			p.at = from.lerp(to, i / float(steps - 1)).round()
			ground.prints.append(p)

	# the shelves and the pedestal
	stands.call(Vector2(60, 100))
	hero.touch_move = Vector2.UP
	await frames(20)
	check(hero.position.y > 88.0, "nobody gets into the shelves (%d)," % hero.position.y)
	stands.call(Vector2(120, 112))
	it.position = Vector2(60, 200)
	hero.touch_move = Vector2.UP
	await frames(20)
	check(hero.position.y > 100.0, "nor through the pedestal (%d)" % hero.position.y)
	stands.call(Vector2(120, 220))
	await frames(60)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 40 and it.shoulder().distance_to(it.quills[0].position) < 4.0, "a blow is a blow (%d), and the quill hangs at its shoulder" % (full - it.hp))

	it.position = Vector2(126, 246)
	await frames(30)
	check(it.position.y < hero.position.y - 8.0, "it doesn't stand before him, he would be hidden: it glides on (%s)" % it.position)

	# Dot, Dot, Dot
	does.call("dots", Vector2(120, 210))
	await until(func(): return it.state == "jabs", 90)
	await frames(1)
	var rings: Array = things.call(Unwritten.Ring)
	check(rings.size() == 3 and rings.all(func(r): return r.move == "dot" and r.ring == CodexGuardian.DOT) and rings[0].marker.holds(hero.position) and hero.hp == 1000, "it comes to him, and one sees where its finger will come down: three times,")
	check(absf(rings[1].position.x - rings[0].position.x) == CodexGuardian.DOTTED.x and rings[2].takes - rings[1].takes == CodexGuardian.DOTS[1], "one beside the other, and one after the other")
	var d: Unwritten.Ring = rings[0]
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("dot") and said.call("DOT.") and ground.wet_at(d.position), "there is the first, and there is ink now (%d)" % (1000 - hero.hp))
	await frames(1)
	check(it.up[0] == "jab" and it.position.distance_to(d.position - CodexGuardian.JAB[it.dir]) < 14.0, "(that is its finger: %d px beside it)" % it.position.distance_to(d.position - CodexGuardian.JAB[it.dir]))
	await until(func(): return it.state == "slaps", 90)
	await frames(1)
	var r: Unwritten.Ring = things.call(Unwritten.Ring).filter(func(q): return q.move == "slap")[0]
	check(r.ring == CodexGuardian.SLAP and r.ring > CodexGuardian.DOT * 2.0 and r.marker.holds(hero.position) and it.up[0] == "slap_windup", "and up goes its other hand, the flat of it")
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("slap") and hero.toss_from > 0 and said.call("STOP.") and things.call(Unwritten.Drop).size() == CodexGuardian.SPATS[0], "a full stop (%d), and ink flies out from under it" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return it.state == "rest", 200)
	await frames(30)
	check(ground.blots.size() == 4 + CodexGuardian.SPATS[0] and it.count == CodexGuardian.ROUNDS[0], "three dots, a full stop, and what flew out: all of it lies there")
	hero.safe_until = 0
	hero.hp = 1000
	hero.position = ground.blots[-1].at
	await frames(40)
	check(hero.hp == 1000, "what lies there does him no harm,")
	does.call("dots", Vector2(120, 130))
	await until(func(): return it.state == "jabs", 90)
	hero.touch_move = Vector2.DOWN
	await until(func(): return it.state == "slaps" and Game.now() > it.ring[2] + 20, 200)
	check(it.state == "slaps" and hero.hp == 1000, "and one can walk out of all that")
	hero.touch_move = Vector2.ZERO
	does.call("dots", Vector2(0, 210))
	hero.touch_move = Vector2.RIGHT
	await until(func(): return it.state == "jabs", 120)
	check(it.dots[2][0].x - it.dots[0][0].x == CodexGuardian.DOTTED.x * 2.0, "the next ones come where he will be (%d px ahead)" % (it.dots[2][0].x - it.dots[0][0].x))
	hero.touch_move = Vector2.ZERO

	# his boots
	stands.call(Vector2(60, 220))
	await walks.call(Vector2(140, 220))
	check(ground.prints.is_empty(), "with dry boots nobody writes")
	ground.blot(Vector2(140, 220), 1)
	await walks.call(Vector2(60, 220))
	check(ground.prints.size() in [5, 6, 7], "but whoever comes through its ink does (%d steps)" % ground.prints.size())
	await walks.call(Vector2(60, 150))
	await walks.call(Vector2(140, 150))
	check(ground.prints.size() == Unwritten.Floor.FULL and ground.boots == 0, "ten steps, till they are dry (%d)" % ground.prints.size())
	stands.call(Vector2(60, 220))
	ground.boots = 10
	hero.sprite.position.y = -8.0
	ground.set_physics_process(true)
	ground.last = Vector2(100, 220)
	hero.set_physics_process(false)
	await frames(3)
	check(ground.prints.is_empty(), "(who flies through the air doesn't)")
	hero.set_physics_process(true)
	hero.sprite.position.y = 0.0

	# it has to read it
	stands.call(Vector2(200, 270))
	writes.call(Vector2(60, 220), Vector2(105, 220), 6)
	it.owes = CodexGuardian.BUSY
	it.turn_i = 1
	it._next(hero)
	check(it.state == "bids", "six steps are not a line,")
	stands.call(Vector2(200, 270))
	writes.call(Vector2(60, 220), Vector2(141, 220), 10)
	for i in CodexGuardian.BUSY:
		it.turn_i = 1
		it._next(hero)
		check(it.state == "bids", "and it has something else to do yet,")
	it.heard = false
	it._next(hero)
	check(it.state == "hears" and said.call("WHO... WROTE... THIS?"), "but then it can't help it")
	await until(func(): return it.state == "reads", 200)
	await frames(8)
	check(it.state == "reads" and it.position.distance_to(Vector2(60, 220)) < 60.0 and it.dir == 2, "it comes, and stands behind the line (%s)" % it.position)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60, "bent down as it is a blow hurts it more (%d)" % (full - it.hp))
	full = it.hp
	var p0: int = it.pages_left
	await until(func(): return it.state == "slaps", 300)
	check(it.read == 10 and p0 - it.pages_left in [4, 5] and full - it.hp == (p0 - it.pages_left) * roundi(it.max_hp * CodexGuardian.PAYS), "it reads all ten of them, and pays a page for every second (%d pages, %d)" % [p0 - it.pages_left, full - it.hp])
	check(hero.hp == 1000 and absf(it.position.x + CodexGuardian.FINGER[2].x - 141) < 18.0 and all.call("leaves").size() == 5, "with its finger it has come along to the end (%s)" % it.position)
	await frames(1)
	r = things.call(Unwritten.Ring)[0]
	hero.position = r.position
	check(r.move == "stop" and r.ring == CodexGuardian.SLAP and r.marker.holds(hero.position), "and then it puts a full stop, with the flat of its hand:")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("stop"), "not a good place to stand (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 200)
	check(ground.unread().is_empty(), "that was all")

	# who reads, pays
	stands.call(Vector2(200, 120))
	it.pages_left = 3
	it.owes = CodexGuardian.BUSY
	writes.call(Vector2(60, 220), Vector2(141, 220), 10)
	it._next(hero)
	await until(func(): return it.state == "melts", 300)
	check(it.state == "melts" and it.pages_left == 0 and it.read == 6 and said.call("...PAID..."), "after the last page it can't stand any more")
	await until(func(): return it.state == "pool", 60)
	await frames(4)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(full - it.hp == 60 and all.call("leaves").size() == 3, "a puddle, and its pages lie round it (%d)" % (full - it.hp))
	var far_ := (it.position + Vector2(-150.0 if it.position.x > 120.0 else 150.0, 50.0)).clamp(Unwritten.FIELD.position, Unwritten.FIELD.end)
	Unwritten.Leaf.torn(it, 9, far_, 1.0, far_)
	var t0 := Game.now()
	await until(func(): return it.state == "calls", 300)
	check(Game.now() - t0 > 1500, "it lies there for a while (%d ms)," % (Game.now() - t0))
	await frames(14)
	var l: Unwritten.Leaf = all.call("leaves").filter(func(q): return q.i == 9)[0]
	hero.position = l.position.lerp(it.position, 0.15)
	check(l.does == Unwritten.Leaf.EDGE and l.marker.holds(hero.position) and l.marker.radius == Unwritten.Leaf.HALF and hero.hp == 1000, "then they stand up, on their edges; one sees which way they will fly")
	r = things.call(Unwritten.Ring)[0]
	check(r.move == "burst" and r.ring == CodexGuardian.SLAP and r.marker.holds(it.position) and not r.marker.holds(hero.position), "and where it will well up again")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("dart"), "a paper cut (%d)" % (1000 - hero.hp))
	await until(func(): return it.state == "rest", 200)
	await frames(30)
	check(it.pages_left == 4 and all.call("leaves").is_empty(), "and it has them again")
	stands.call(Vector2(150, 200))
	it.position = Vector2(130, 190)
	it._enter("pool")
	it.state_at -= 5000
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("burst") and hero.toss_from > 0, "as it wells up ink bursts out all round (%d)" % (1000 - hero.hp))

	# Crossed Out
	does.call("cross", Vector2(120, 210))
	await until(func(): return things.call(Unwritten.Cross).size() == 1, 90)
	var c: Unwritten.Cross = things.call(Unwritten.Cross)[0]
	check(c.marker.holds(hero.position) and c.marker.radius == Unwritten.Cross.HALF and c.marker.holds(hero.position + Vector2(50, 25)) and not c.marker.holds(hero.position + Vector2(50, -25)), "one sees where the first stroke will go through him")
	await until(func(): return things.call(Unwritten.Cross).size() == 3, 60)
	var cs: Array = things.call(Unwritten.Cross)
	check(range(24).any(func(n): return cs.all(func(q): return not q.marker.holds(hero.position + Vector2.from_angle(n * TAU / 24.0) * 38.0))), "three beside each other, and there is room between them")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("cross"), "(%d)" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return it.state == "rest", 300)
	check(it.count == CodexGuardian.CROSSES[0] and ground.blots.map(func(b): return b.kind) == [5, 5, 5, 6, 6, 6] and ground.blots.map(func(b): return b.back) == [false, true, false, true, false, true], "and three across: six strokes, to and fro, and all of them are ink %s" % [ground.blots.map(func(b): return b.kind)])
	check(ground.blots.all(func(b): return ground.wet_at(b.at) and ground.wet_at(b.at + Unwritten.Blot.ENDS[b.kind - 5] * 0.9)), "from one end to the other")

	# Between the Lines
	does.call("lines", Vector2(200, 160))
	await until(func(): return things.call(Unwritten.Lines).size() == 1, 90)
	var ls: Unwritten.Lines = things.call(Unwritten.Lines)[0]
	await frames(30)
	check(ls.jobs[0][5].visible and ls.jobs[0][5].holds(Vector2(60, 112)) and not ls.jobs[0][5].holds(Vector2(60, 136)), "one sees where it will write")
	hero.position = Vector2(200, 136)
	await until(func(): return ls.jobs[3][4].done >= 0, 300)
	check(hero.hp == 1000 and ls.jobs[1][4].done >= 0, "every other line; and between them he is safe,")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("line") and ls.jobs[4][4].done < 0 and it.quills[0].position.x > 180.0, "till it writes there, too (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return it.state == "rest", 400)
	check(ground.lines.size() == 8 and ground.lines.all(func(w): return w.done >= 0) and ground.lines.map(func(w): return w.back) == [false, true, false, true, false, true, false, true] and not it.quills[0].is_in_group("foe"), "eight lines, to and fro")
	await frames(2)
	check(things.call(Unwritten.Lines).is_empty(), "(and that is all)")
	does.call("lines", Vector2(120, 224))
	hero.safe_until = never
	await until(func(): return it.quills[0].does == Unwritten.Quill.WRITES and it.quills[0].position.x > 60.0, 200)
	full = it.hp
	check(it.quills[0].is_in_group("foe"), "while it writes one can strike it:")
	it.quills[0].take_hit(10, it.quills[0].position + Vector2(20, 0), blow)
	await frames(2)
	check(it.state == "breaks" and full - it.hp == roundi(it.max_hp * CodexGuardian.BREAKS) and it.quills[0].does == Unwritten.Quill.FALLS and not it.quills[0].is_in_group("foe") and things.call(Unwritten.Lines).is_empty(), "the sentence breaks off (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 120)
	await frames(50)
	check(it.quills[0].does == Unwritten.Quill.HANGS and ground.blots.size() == 1, "and the quill has left a blot, and goes back to its place")
	for half in 2:
		does.call("lines", Vector2(120, 138), half)
		hero.safe_until = never
		var first: Unwritten.Quill = it.quills[0]
		await until(func(): return first.does == Unwritten.Quill.WRITES and not first.back and first.position.x > 100.0 and first.position.x < 150.0, 300)
		hero.touch_attack = true                       # as it goes by, and not before
		await frames(3)
		hero.touch_attack = false
		await until(func(): return first.does == Unwritten.Quill.FALLS, 20)
		check(first.does == Unwritten.Quill.FALLS, "one can strike it as it goes by (%d px further on, %s)" % [first.position.x - 120, hero.dir])
		check((it.state == "leads" and it.lines.size() == 1) if half else it.state == "breaks", "and then the other one goes on" if half else "(and that is all)")
		await until(func(): return it.state == "rest", 400)

	# there is no corner where one is safe from it
	stands.call(Vector2(120, 210))
	hero.safe_until = never
	for way in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(0, 1), Vector2(-1, 0), Vector2(1, 0)]:
		hero.position = Vector2(120, 200) + way * Vector2(180, 90)
		hero.touch_move = way
		await frames(28)
		hero.touch_move = Vector2.ZERO
		await frames(2)
		var on := hero.position
		it._hatches(0, hero)
		var through: bool = things.call(Unwritten.Cross)[-1].marker.holds(on)
		var hand := on.clamp(Unwritten.FIELD.position, Unwritten.FIELD.end)
		var b := range(8).filter(func(n): return Unwritten.Lines.band(n).x <= on.y and on.y <= Unwritten.Lines.band(n).y)
		check(Unwritten.far(hand, on) < CodexGuardian.DOT - 4.0 and through and b.size() >= 1, "no corner is safe: at %s its finger (%d px beside him), a stroke through him (%s), and one of the eight %s" % [on.round(), Unwritten.far(hand, on), through, b])
	does.call("lines", Vector2(200, 302))
	await until(func(): return it.state == "rest", 500)
	check(hero.hp == 1000 - harm.call("line"), "and at the very edge the last line gets him (%d)" % (1000 - hero.hp))

	# In the Margin
	does.call("snail", Vector2(120, 220))
	await until(func(): return all.call("snails").size() == 2, 90)
	var sn: Unwritten.Snail = all.call("snails")[0]
	check(all.call("snails").all(func(q): return q.position.distance_to(hero.position) > 80.0 and not q.is_in_group("foe")) and sn.left != all.call("snails")[1].left, "out of the margins, one from either side, and not right beside him,")
	await until(func(): return sn.does == Unwritten.Snail.TUCKED, 120)
	await frames(2)
	check(sn.is_in_group("foe") and sn.marker.visible and sn.marker.radius == Unwritten.Snail.HALF and sn.marker.holds(hero.position) and hero.hp == 1000, "snails. They draw themselves in, and one sees where they will roll: through him")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("snail") and hero.toss_from > 0 and all.call("snails").any(func(q): return q.does == Unwritten.Snail.ROLLING and q.hit), "(%d)" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return sn.does == Unwritten.Snail.COMING, 200)
	check(sn.position.distance_to(sn.to) < 1.0 and Unwritten.far(sn.from, sn.to) > 200.0 and ground.blots.size() >= 6, "right across the floor, and their track is wet (%d px)" % Unwritten.far(sn.from, sn.to))
	await until(func(): return sn.does == Unwritten.Snail.BURST, 600)
	check(sn.n == Unwritten.Snail.TIMES[0] and not sn.is_in_group("foe"), "three times; then it is what it was: ink")
	await until(func(): return it.state == "rest", 400)
	var snail := func(at: Vector2) -> Unwritten.Snail:       # one that stands there already
		var q := Unwritten.Snail.from_margin(it, hero, 0, null)
		q.position = at
		q.add_to_group("foe")
		q._is(Unwritten.Snail.RISEN)
		return q
	stands.call(Vector2(120, 207))
	it.position = Vector2(210, 190)
	sn = snail.call(Vector2(150, 205))
	full = it.hp
	var p1: int = it.pages_left
	sn.take_hit(10, hero.position, blow)
	check(sn.does == Unwritten.Snail.KICKED and not sn.is_in_group("foe"), "struck, it rolls away")
	await until(func(): return sn.does == Unwritten.Snail.BURST, 60)
	check(sn.does == Unwritten.Snail.BURST and full - it.hp == roundi(it.max_hp * CodexGuardian.KNOCKED) and p1 - it.pages_left == 3, "and if that is about where the Guardian is, right into its side: three of its pages, and %d" % (full - it.hp))
	does.call("cross", Vector2(120, 210))
	await until(func(): return things.call(Unwritten.Cross).size() == 2, 90)
	it.knocked(it.position)
	await frames(2)
	check(it.state == "breaks" and things.call(Unwritten.Cross).is_empty(), "(whatever it was doing, that is over)")
	stands.call(Vector2(80, 200))
	sn = snail.call(Vector2(104, 200))
	var other: Unwritten.Snail = snail.call(Vector2(170, 200))
	it.position = Vector2(-40, 120)
	full = it.hp
	sn.take_hit(10, hero.position, blow)
	await until(func(): return sn.does == Unwritten.Snail.BURST, 60)
	check(other.does == Unwritten.Snail.BURST and it.hp == full, "or into another one: that is both of them")
	stands.call(Vector2(80, 200))
	sn = snail.call(Vector2(104, 200))
	it.position = Vector2(-40, 120)
	sn.take_hit(10, hero.position, blow)
	await until(func(): return sn.does == Unwritten.Snail.BURST, 90)
	check(sn.position.x > 300.0, "or against the shelves (%s)" % sn.position)

	stands.call(Vector2(150, 220))
	it.turn_i = CodexGuardian.TURNS[0].find("moth")
	it._next(hero)
	check(it.attack == "moth" and it.state == "hunts" and said.call("SHH..."), "moths eat books! It goes after them,")
	await until(func(): return it.state == "spreads", 300)
	await frames(2)
	r = things.call(Unwritten.Ring)[0]
	check(r.move == "clap" and r.ring == CodexGuardian.CLAP and r.marker.holds(hero.position), "and spreads its hands")
	check(it.global_position.y < hero.position.y + 8.0, "(beside him, or behind him: it doesn't hide him)")
	await until(func(): return Game.now() > it.ring[2] - 120, 60)
	check(all.call("moths").filter(func(m): return m.global_position.distance_to(hero.position) < 60.0).size() >= 8, "they are all at his light")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("clap") and it.state == "claps" and ground.blots[-1].at.distance_to(r.position) < 1.0 and it.pages_left == CodexGuardian.PAGES[0] - 1, "it claps them shut (%d), they are wet, too, and a page of its own flies off" % (1000 - hero.hp))
	check(all.call("moths").all(func(m): return m.flees_till > Game.now()), "the moths have got away")
	hero.safe_until = never
	await until(func(): return it.state == "looks", 400)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.count == CodexGuardian.CLAPS[0] and full - it.hp == 60, "three times; then it looks into its empty hands (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 120)
	for q in [Vector2(-60, 104), Vector2(302, 104), Vector2(120, 290), Vector2(-60, 290)]:                      # wherever he is
		stands.call(q)
		it.turn_i = CodexGuardian.TURNS[0].find("moth")
		it._next(hero)
		await until(func(): return it.state == "spreads", 300)
		await frames(1)
		check(it.attack == "moth" and things.call(Unwritten.Ring)[0].marker.holds(hero.position), "at %s its hands find him" % hero.position)
		hero.position += Vector2(0, -40 if q.y > 200 else 40)
		await until(func(): return it.state == "claps", 200)
		await frames(3)
		check(hero.hp == 1000, "and he can step out of them")

	# Turn the Page
	stands.call(Vector2(80, 210))
	it.hp = it.max_hp / 2
	it._next(hero)
	check(it.late and it.attack == "turn" and it.pages_left == CodexGuardian.PAGES[1] and it.quills.size() == 2, "in the second half it turns the page, and has a second quill")
	await until(func(): return it.state == "grips", 90)
	await frames(2)
	var pg := it.page
	check(pg.holes.size() == 4 and pg.holds(hero.position) and said.call("READ ON...") and it.position == CodexGuardian.HOME, "it takes hold of it; and moths have been there")
	var near := pg.holes[0]
	check(Vector2(near.x, near.y).distance_to(hero.position) < 93.0, "(one of the holes is not far from him: %d px)" % Vector2(near.x, near.y).distance_to(hero.position))
	check(pg.holes.all(func(h): return not pg.holds(Vector2(h.x + 14, h.y)) and pg.holds(Vector2(h.x + 22, h.y))), "where there is a hole there is no page")
	ground.blot(Vector2(80, 250), 1)
	writes.call(Vector2(60, 220), Vector2(105, 220), 6)
	var there := Rect2i(270, 220, 60, 60)                # (a hole may lie on any one pixel of it, not on all)
	var was_ := ground.under.get_region(there).get_data()
	await until(func(): return hero.hp < 1000, 260)
	check(hero.hp == 1000 - harm.call("page") and hero.toss_from > 0 and it.state == "turns", "it comes down on everybody (%d)" % (1000 - hero.hp))
	check(ground.under.get_region(there).get_data() != was_ and ground.blots.is_empty() and ground.prints.is_empty(), "and now they stand on it, and what was written is under it")
	await until(func(): return it.state == "grips", 90)
	await frames(2)
	near = it.page.holes[0]
	check(it.page.again == 1 and said.call("AND ON...") and it.page.which != 1 and Vector2(near.x, near.y).distance_to(hero.position) < 80.0, "and the next one, at once (a hole %d px from him)" % Vector2(near.x, near.y).distance_to(hero.position))
	does.call("turn", Vector2(80, 210), 1)
	for n in 2:
		await until(func(): return it.state == "grips" and is_instance_valid(it.page) and it.page.again == n, 200)
		await frames(2)
		near = it.page.holes[0]
		hero.touch_step = false
		await walks.call(Vector2(near.x, near.y))
		check(it.state == "grips" and not it.page.holds(hero.position), "there is time to walk there,")
	await until(func(): return it.state == "rest", 300)
	check(hero.hp == 1000 and it.z_index == 0, "and there one is safe")
	does.call("turn", Vector2(80, 210), 1)
	await until(func(): return it.state == "turns", 260)
	pg = it.page
	check(not pg.over.is_in_group("foe"), "(it is too high up,)")
	await until(func(): return pg.over.is_in_group("foe"), 90)
	hero.dir = 4                                       # (whichever way he faces: to the left it missed)
	hero.touch_attack = true
	await until_gone(pg, func(o_): return o_.holes.size() == 4, 60)
	check(is_instance_valid(pg) and pg.holes.size() == 4 and not pg.holds(hero.position), "or one cuts a hole oneself, when it is near")
	hero.touch_attack = false
	hero.touch_move = Vector2.ZERO
	var pg_ := pg.get_instance_id()
	await until(func(): return not is_instance_id_valid(pg_), 60)
	await frames(2)
	check(hero.hp == 1000, "and is through")

	# more of everything
	does.call("dots", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return it.state == "rest", 600)
	check(it.count == CodexGuardian.ROUNDS[1], "its dots twice, with a full stop each,")
	does.call("cross", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return things.call(Unwritten.Cross).size() == 3, 200)
	check(things.call(Unwritten.Cross).map(func(q): return it.quills.find(q.quill)) == [0, 1, 0], "both its quills, in turn,")
	await until(func(): return it.state == "rest", 400)
	check(it.count == CodexGuardian.CROSSES[1] and ground.blots.map(func(b): return b.kind) == [5, 5, 5, 6, 6, 6, 7, 7, 7], "nine strokes,")
	does.call("snail", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return it.state == "rest", 400)
	check(all.call("snails").size() == 3, "three snails,")
	does.call("lines", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return it.quills.all(func(q): return q.does == Unwritten.Quill.WRITES), 400)
	check(it.lines.size() == 2 and it.quills[0].position.y < 200.0 and it.quills[1].position.y > 200.0 and it.quills[1].back and not it.quills[0].back, "and it writes on both halves of the page at once,")
	it.quills[1].take_hit(10, hero.position, blow)
	await frames(2)
	check(it.state == "leads" and it.lines.size() == 1 and it.quills[1].does == Unwritten.Quill.FALLS, "one sentence breaks off, and the other one goes on,")
	it.quills[0].take_hit(10, hero.position, blow)
	await frames(2)
	check(it.state == "breaks", "till that does, too")

	# when he is down
	does.call("dots", Vector2(120, 210), 1)
	await until(func(): return things.call(Unwritten.Ring).size() == 3, 90)
	hero.set_physics_process(false)                    # (he would be taken home)
	hero.dead = true
	await frames(60)
	check(all.call("unwritten").is_empty() and it.state == "rest" and it.quills.all(func(q): return q.does == Unwritten.Quill.HANGS), "when he is down it leaves him be")
	hero.dead = false
	hero.set_physics_process(true)

	# the end
	stands.call(Vector2(160, 230), 1)
	it.position = Vector2(80, 200)
	for i in 3:
		Unwritten.Leaf.torn(it, i, Vector2(100 + 20 * i, 240), 20.0, Vector2(100 + 20 * i, 250))
	it.take_hit(100000, hero.position, blow)
	check(not it.dead and it.hp == 1 and it.state == "ebbs" and not it.is_in_group("foe"), "it is over: it runs out,")
	await until(func(): return it.dead, 260)
	check(it.dead and it.position == Vector2(120, 91) and it.dir == 2 and it.anim == "death", "and back to where it lay, and lays the book down there")
	await until(func(): return it.freed != null, 300)
	check(it.freed != null and it.freed.entry["name"] == "The Empty Pedestal" and it.freed.global_position == Unwritten.STAND and not it.stand.visible, "the pedestal is empty, and one can read what is on it")
	await frames(150)
	check(ground.washes > 0 and all.call("leaves").is_empty() and all.call("moths").all(func(m): return m.sits), "the floor is clean, its pages are back on the shelves, and the moths sit")
	await wait_for("overworld.gd", 900)


func gate() -> void:
	# his own fight: he carries the whole Night, and he can't; what breaks off it somebody has to catch and give back to him, and what nobody catches opens the dark, and that is all one
	Game.return_area = "mae-house"
	Game.go("arena", "start", "keeper-21")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var he: HollowKeeper = get_tree().get_first_node_in_group("boss")
	check(he != null and he.title == "The Hollow Keeper" and he.max_hp == HollowKeeper.HP, "the Hollow Keeper has a fight of his own")
	hero.max_hp = 1000
	hero.hp = 1000
	var here := he.get_parent()
	var harm := func(move: String) -> int: return roundi(he.damage * float(HollowKeeper.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var all := func(kind) -> Array: return get_tree().get_nodes_in_group("burden").filter(func(n): return not n.is_queued_for_deletion() and is_instance_of(n, kind))
	var pools := func() -> Array: return Burden.Pool.all(he)
	check(he.field.texture.get_size() == Vector2(800, 800) and he.field.position + he.field.offset == Stage.PICTURE, "his field lies on its side, as the screen does,")
	check(Drift.columns(here).all(func(c): return c.size.x > 32 or c.size.y > 32), "and it has no broken columns")
	await until(func(): return he.state_at >= 0, 300)
	await frames(2)
	check(he.state == "waits" and not he.sprite.visible and not he.is_in_group("foe") and he.field.frame == 0, "a gate that is full of the Night, and nobody there")
	await until(func(): return he.state == "emerges", 90)
	await frames(2)
	check(he.sprite.visible and said.call("YOU CAME ALONE."), "he comes out of it, and speaks")
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(he.hp == full, "(nobody strikes him then)")
	await until(func(): return he.state == "answers", 120)
	await frames(2)
	check(said.call("LIKE YOU DID.") and he.is_in_group("foe"), "Lio answers,")
	await until(func(): return he.state == "rest", 120)
	await frames(2)
	check(said.call("...YES. LOOK WHERE IT GOT ME.") and HollowKeeper.ROOM.grow(4).has_point(he.position), "and he does, too")
	var img: Image = he.sprite.texture.get_image()
	var kinds := {}
	for y in range(0, img.get_height(), 7):
		for x in range(0, img.get_width(), 7):
			kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 3 and kinds.has(0) and kinds.has(128) and kinds.has(255), "his picture is there, or it isn't, or one looks through it %s" % [kinds.keys()])

	var stands := func(his: Vector2, half := 0) -> void:   # as at the beginning of a move
		he._clears()
		for g in ["burden", "pools", "halves", "cracks"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		he.back.gives()
		he.position = Vector2(120, 170)
		he.bare = half == 1
		he.rest_ms = HollowKeeper.RESTS[half]
		he.hp = he.max_hp if half == 0 else roundi(he.max_hp * 0.55)
		he.turn_i = 0
		he.near_for = 0.0
		he.stepped_at = Game.now()
		he._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -10000
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
		he._face(his - he.position)
		he.dir = he.aim
	var begins := func(move: String) -> void:
		he.turn_i = HollowKeeper.TURNS[int(he.bare)].find(move)
		he._next(hero)
		check(he.attack == move and he.state != "move", "(%s)" % move)
	var does := func(move: String, his: Vector2, half := 0) -> void:
		stands.call(his, half)
		begins.call(move)
	var walks := func(to: Vector2, most := 200) -> void:   # on his own feet
		for i in most:
			var way: Vector2 = to - hero.position
			if way.length() < 3.0:
				break
			hero.touch_move = way.normalized()
			await frames(1)
		hero.touch_move = Vector2.ZERO
		await frames(1)

	# the gate, and the end of the field
	stands.call(Vector2(120, 110))
	hero.touch_move = Vector2.UP
	await frames(20)
	check(hero.position.y > 94.0, "nobody gets into the gate (%d)," % hero.position.y)
	stands.call(Vector2(30, 66))
	hero.touch_move = Vector2.UP
	await frames(20)
	check(hero.position.y > 54.0, "nor off the field (%d)" % hero.position.y)
	stands.call(Vector2(120, 198))
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(full - he.hp == 40 and he.state == "rest", "a blow is a blow (%d)" % (full - he.hp))

	# Pieces of the Night
	does.call("shrug", Vector2(120, 235))
	await until(func(): return all.call(Burden.Piece).size() == 5, 90)
	var p: Array = all.call(Burden.Piece)
	var at0: Vector2 = p[0].position
	check(p.size() == HollowKeeper.PIECES[0] and p[0].ring.holds(hero.position) and p[1].due - p[0].due == HollowKeeper.NEXT[0] and hero.hp == 1000 and p[0].ring.radius >= 46.0, "five come loose, and one sees where they will fall")
	check(p.all(func(x): return x.bits.size() == 5 and x.bits.all(func(b): return x.ring.holds(b.position))) and not p[0].feet.live, "each with splinters all over its ring")
	check(Lesson.far(at0, hero.position) > Lesson.Feet.ROOM and Lesson.far(at0, hero.position) < 26.0, "the first of them a step from Lio: he can't just stand there (%d px)" % Lesson.far(at0, hero.position))
	hero.position = at0 + Vector2(20 if at0.x < 120.0 else -20, 0)
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("piece") and pools.call().size() == 1 and pools.call()[0].position == at0, "beside the footprints it hits him (%d), and it leaves a pool," % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return all.call(Burden.Piece).is_empty(), 200)
	check(pools.call().size() == 5, "and so does every other one (%d)" % pools.call().size())
	var bad := []
	for i in 40:
		stands.call(Vector2(randf_range(Stage.LEFT + 6, Stage.RIGHT - 6), randf_range(96, 302)))
		he.position = Vector2(randf_range(HollowKeeper.ROOM.position.x, HollowKeeper.ROOM.end.x), randf_range(106, 284)).round()
		he.bare = i % 2 == 1
		he._throws_off(hero)
		p = all.call(Burden.Piece)
		if p.size() != HollowKeeper.PIECES[i % 2] or Lesson.far(p[0].position, p[-1].position) > 76.0:
			bad.append([p.size(), Lesson.far(p[0].position, p[-1].position)])
		for k in p.size():
			if not Burden.FALLS.grow(1).has_point(p[k].position) or Lesson.far(p[k].position, he.position) < 24.0:
				bad.append([p[k].position, he.position])
			for q in k:
				if Lesson.far(p[k].position, p[q].position) < 34.0:
					bad.append([p[k].position, p[q].position])
	check(bad.is_empty(), "wherever the two of them stand: on the field, not under him, not on one another, and the last one near the first %s" % [bad.slice(0, 4)])
	does.call("shrug", Vector2(120, 235))
	await until(func(): return all.call(Burden.Piece).size() == 5, 90)
	p = all.call(Burden.Piece)
	var at1: Vector2 = p[-1].position
	he._rest(1000000)
	hero.position = p[0].position
	for x in p.slice(1, 4):
		x.calls_off()
	await until(func(): return he.back.many == 1, 120)
	await frames(2)
	check(he.back.many == 1 and he.back.visible and hero.hp == 1000 and pools.call().is_empty(), "whoever stands in them has it on his own back,")
	await walks.call(at1)
	await until(func(): return he.back.many == 2, 90)
	check(he.back.many == 2 and hero.hp == 1000 and pools.call().is_empty(), "there is time to walk to the last one, and he can carry two;")
	he._breaks_off()
	he._rest(1000000)
	await frames(20)
	hero.safe_until = 0
	Burden.Piece.breaks_off(he, he.shoulders(), hero.position, 0, 1200)
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("piece") and he.back.many == 0 and pools.call().size() >= 1, "but not three: under the third one he lets go of them all (%d)" % (1000 - hero.hp))

	# and he has them back
	for n in [1, 2]:
		stands.call(Vector2(120, 198))
		for i in n:
			he.back.takes()
		full = he.hp
		he.take_hit(40, hero.position, blow)
		check(full - he.hp == 40 + roundi(he.max_hp * float(HollowKeeper.GIVES[n - 1])) and he.back.many == 0 and he.state == ["reels", "gives_way"][n - 1], "%s, and he has it back (%d)" % [["one", "two"][n - 1], full - he.hp])
		if n == 2:
			await until(func(): return he.state == "kneels", 60)
			hero.hp = 1000
			hero.position = Vector2(120, 198)
		full = he.hp
		he.take_hit(40, hero.position, blow)
		check(full - he.hp == [50, 64][n - 1], "%s it hurts him more (%d)" % [["as he staggers", "on his knee"][n - 1], full - he.hp])
		var t0 := Game.now()
		await until(func(): return he.state == "rest", 240)
		check(Game.now() - t0 > [500, 1600][n - 1], "(for %d ms)" % (Game.now() - t0))
		if n == 2:
			check(hero.hp == 1000 - harm.call("step"), "and as he gets up his foot comes down (%d)" % (1000 - hero.hp))
	does.call("cut", Vector2(120, 198))
	await frames(10)
	check(he.red.visible and all.call(Burden.Wave).size() == 1, "(he is about to strike)")
	he.back.takes()
	he.take_hit(40, hero.position, blow)
	check(he.state == "reels" and not he.red.visible and all.call(Burden.Wave).is_empty(), "what he was about to do is off")
	does.call("cut", Vector2(120, 210))
	hero.safe_until = never
	await until(func(): return he.state in ["follows", "back_waits"], 90)
	he.back.takes()
	he.take_hit(40, hero.position, blow)
	check(he.state in ["follows", "back_waits"] and he.back.many == 0, "but once he has begun one of them doesn't stop him (%s):" % he.state)
	he.back.takes()
	he.back.takes()
	he.take_hit(40, hero.position, blow)
	check(he.state == "gives_way" and not he.red.visible and all.call(Burden.Wave).all(func(w): return w.shown.visible), "two of them do")

	# the pools
	stands.call(Vector2(120, 235))
	for i in 10:
		Burden.Pool.opens(here, Vector2(-60 + 38 * i, 130 + 40 * (i % 3)))
	check(pools.call().size() == Burden.Pool.MOST and Burden.Pool.MOST == 8 and pools.call()[0].position == Vector2(16, 210), "eight pools at the most: the oldest closes (%d)" % pools.call().size())
	var last: Burden.Pool = pools.call()[-1]
	check(Burden.Pool.opens(here, last.position + Vector2(8, 4)) == last and pools.call().size() == Burden.Pool.MOST, "what falls into one is one with it")
	await until(func(): return pools.call().is_empty(), 900)
	check(pools.call().is_empty(), "and after a while they are dry")

	# The Hollow Gate
	stands.call(Vector2(110, 230))
	Burden.Pool.opens(here, Vector2(20, 230))
	Burden.Pool.opens(here, Vector2(205, 230))
	begins.call("stab")
	var b: Array = all.call(Burden.Blade)
	check(b.size() == 2 and b.all(func(x): return x.lane.holds(hero.position)) and he.red.visible and not he.red.holds(hero.position) and hero.hp == 1000, "out of both pools his sword will come, and one sees where")
	check(b[0].lane.holds(Vector2(20 + 150, 230)) and not b[0].lane.holds(Vector2(20 + 155, 230)) and not b.any(func(x): return x.lane.holds(Vector2(110, 245))) and b[0].lane.radius >= 26.0, "so far, and no further, and nowhere else")
	await until(func(): return hero.hp < 1000, 90)
	var swords := here.get_children().filter(func(n): return n is Burden.Sword and not n.is_queued_for_deletion())
	check(hero.hp == 1000 - harm.call("blade") and he.state == "stabs" and swords.size() == 2 * Burden.Blade.MANY and swords.all(func(n): return n.hframes == 16 and n.scale == Vector2.ONE), "(%d) again and again: %d swords, and each as long as his" % [1000 - hero.hp, swords.size()])
	hero.safe_until = never
	await until(func(): return he.state == "pulls", 60)
	check(pools.call().size() == 2, "(his own is none of them)")
	await until(func(): return he.state == "stab_more", 60)
	check(all.call(Burden.Blade).size() == 2, "and once more")
	await until(func(): return he.state == "rest", 120)
	check(pools.call().is_empty(), "and behind it they close")
	stands.call(Vector2(110, 230))
	Burden.Pool.opens(here, Vector2(20, 230))
	begins.call("stab")
	hero.position = Vector2(110, 246)
	await until(func(): return he.state == "pulls", 200)
	check(hero.hp == 1000, "beside it he is safe")
	stands.call(Vector2(120, 240))
	for i in 7:
		Burden.Pool.opens(here, Vector2(18 + 34 * i, 250 if i % 2 else 210))
	begins.call("stab")
	hero.safe_until = never
	var first_ones: Array = all.call(Burden.Blade).map(func(x): return x.position)
	await until(func(): return he.state == "stab_more", 120)
	check(first_ones.size() == HollowKeeper.LEAST[0] and all.call(Burden.Blade).filter(func(x): return not x.position in first_ones).size() == 3, "out of four at a time, and the next time out of the others")
	does.call("stab", Vector2(120, 250))
	check(all.call(Burden.Blade).is_empty() and he.red.visible and he.red.holds(he.position + Vector2(0, 16)), "when there is none there is only the ground before him")
	await until(func(): return he.state == "sticks", 120)
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(he.state == "sticks" and hero.hp == 1000 and full - he.hp == 60, "and in that it sticks (%d)," % (full - he.hp))
	he.back.takes()
	he.take_hit(40, hero.position, blow)
	check(he.state == "sticks", "(and he can't stagger, then)")
	var t1 := Game.now()
	await until(func(): return he.state == "rest", 200)
	check(Game.now() - t1 > 1200, "for a while (%d ms)" % (Game.now() - t1))
	does.call("stab", Vector2(120, 187))
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp == 1000 - harm.call("stab"), "whoever stands there is hurt (%d)" % (1000 - hero.hp))
	stands.call(Vector2(110, 230), 1)
	Burden.Pool.opens(here, Vector2(20, 230))
	Burden.Pool.opens(here, Vector2(205, 230))
	begins.call("stab")
	hero.safe_until = never
	var seen := {}
	for i in 300:
		for x in all.call(Burden.Blade):
			seen[x.get_instance_id()] = true
		if he.state == "rest":
			break
		await frames(1)
	check(seen.size() == 6, "in the second half he does it three times (%d rows)" % seen.size())

	# Flare Slash
	stands.call(Vector2(120, 196))
	Burden.Pool.opens(here, Vector2(0, 250))
	Burden.Pool.opens(here, Vector2(240, 250))
	begins.call("cut")
	check(he.red.holds(hero.position) and he.red.radius >= 96.0 and hero.hp == 1000, "one sees his cut")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("cut") and here.get_children().any(func(n): return n is Burden.Low), "(%d)" % (1000 - hero.hp))
	await frames(1)
	check(he.red.visible and he.red.landed_at < 0 and he.red.holds(hero.position), "and at once where the next one goes")
	hero.position = Vector2(120, 290)
	hero.velocity = Vector2.ZERO
	hero.kb_px = 0
	hero.hp = 1000
	hero.safe_until = never
	await until(func(): return all.call(Burden.Wave).any(func(n): return n.position == Vector2(0, 250)), 90)
	check(all.call(Burden.Wave).any(func(n): return n.position == Vector2(0, 250) and n.lane.holds(hero.position) and n.born - Game.now() > 300), "out of the first pool comes another; one sees which way")
	await until(func(): return he.state == "backs", 90)
	await until(func(): return all.call(Burden.Wave).any(func(n): return n.position == Vector2(240, 250)), 60)
	check(all.call(Burden.Wave).any(func(n): return n.position == Vector2(240, 250)), "he cuts back, and there is one out of the second")
	await until(func(): return he.state == "rest", 90)
	check(he.state == "rest", "(and that was all)")
	stands.call(Vector2(120, 285))
	Burden.Wave.goes(he, Vector2(20, 285), hero.position, 100)
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("wave"), "each of them hurts (%d)" % (1000 - hero.hp))
	does.call("cut", Vector2(200, 170))
	hero.safe_until = never
	await until(func(): return he.state == "follows", 90)
	hero.position = Vector2(290, 170)
	await until(func(): return he.state == "back_up", 60)
	check(he.position.x > 130.0 and he.position.x <= 121.0 + HollowKeeper.PULLED and he.position == he.next_at, "it pulls him after Lio, but only so far (%s)" % he.position)
	does.call("cut", Vector2(120, 210), 1)
	hero.safe_until = never
	await until(func(): return he.state == "chop_up", 120)
	check(he.state == "chop_up" and he.red.visible and he.red.line != Vector2.ZERO and he.red.holds(hero.position) and he.red.radius >= 28.0, "in the second half he brings it down as well: a strip of red, right across the field")
	hero.hp = 1000
	hero.velocity = Vector2.ZERO
	hero.kb_px = 0
	hero.safe_until = 0
	hero.position = he.position + he.red.line * 0.5
	for w in all.call(Burden.Wave):
		w.harmless = true
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("chop") and get_tree().get_nodes_in_group("cracks").size() >= 3, "and the ground splits (%d)" % (1000 - hero.hp))
	await until(func(): return he.state == "chopped", 60)
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(full - he.hp == 60 and he.state == "chopped", "and there his sword sticks (%d)" % (full - he.hp))

	# A Heavy Step
	stands.call(Vector2(136, 176))
	he.stepped_at = -10000
	he._rest(1500)
	await until(func(): return he.state != "rest", 120)
	check(he.state == "step_up" and he.red.holds(hero.position) and he.red.radius >= 92.0 and hero.hp == 1000, "whoever stays too near to him is there when his foot comes down")
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("step"), "(%d)" % (1000 - hero.hp))
	he.near_for = 5000.0
	he._rest(0)
	await until(func(): return he.state != "rest", 30)
	check(he.state == "shrug_up", "but not twice in a row (%s)" % he.state)
	stands.call(Vector2(120, 235))
	he.stepped_at = -10000
	he._rest(1500)
	await until(func(): return he.state != "rest", 120)
	check(he.state == "shrug_up", "nor when he keeps away (%s)" % he.state)
	does.call("step", Vector2(-20, 200))
	var goal_: Vector2 = he.goal
	check(he.marker.holds(goal_) and he.twin.holds((he.position + hero.position) / 2.0) and Lesson.far(goal_, he.position) > Lesson.far(hero.position, he.position) and he.marker.holds(hero.position), "it goes ahead of him, and he will run right through Lio, and further")
	await until(func(): return hero.hp < 1000, 120)
	check(hero.hp in [1000 - harm.call("run"), 1000 - harm.call("step")], "whoever stands there is run down (%d)" % (1000 - hero.hp))
	hero.safe_until = never
	await until(func(): return he.state == "stomps", 120)
	check(he.position == goal_ and all.call(Burden.Piece).size() == HollowKeeper.AHEAD[0], "and as he comes to a stand two pieces fall")
	await until(func(): return he.state == "rest", 60)
	does.call("step", Vector2(-20, 200))
	hero.position = Vector2(150, 285)
	await until(func(): return he.state == "stomps", 200)
	check(hero.hp == 1000, "beside his way nobody is hurt")
	for q in [Vector2(-74, 60), Vector2(314, 60), Vector2(-74, 302), Vector2(314, 302), Vector2(120, 302), Vector2(120, 100)]:
		does.call("step", q)
		check(he.marker.holds(q) or Lesson.far(he.goal, he.position) > 220.0, "wherever Lio keeps to he can come: %s" % q)
	does.call("step", Vector2(-20, 200), 1)
	hero.safe_until = never
	var often := {}
	for i in 400:
		if he.state == "runs":
			often[he.goal] = true
		if he.state == "rest":
			break
		await frames(1)
	check(often.size() == 2, "in the second half there and back (%d)" % often.size())

	# Carry This
	for at in [Vector2(-74, 60), Vector2(314, 60), Vector2(-74, 302), Vector2(314, 302), Vector2(120, 302), Vector2(120, 100), Vector2(-74, 190), Vector2(314, 190)]:
		stands.call(at, 1)
		he.position = Vector2(120 if at.x != 120.0 else 200, 200)
		begins.call("lift")
		await until(func(): return he.state == "lift_up", 240)
		var place: Vector2 = he.place.position
		check(he.ban.holds(hero.position) and not he.ban.holds(place) and Lesson.far(place, he.position) < 30.0 and Lesson.far(at, he.position) < 170.0, "he runs to him, and then: all of the field but one place beside him: %s," % place)
		await walks.call(place, 160)
		await until(func(): return he.state == "lies", 200)
		check(he.back.many == 1 and hero.hp == 1000 and pools.call().size() == 1, "and from %s he can walk there" % at)
	full = he.hp
	he.back.gives()
	he.take_hit(40, hero.position, blow)
	check(full - he.hp == 60, "and he lies under the rest of it (%d)" % (full - he.hp))
	for at in [Vector2(-74, 60), Vector2(314, 302), Vector2(120, 100)]:
		does.call("lift", at, 1)
		await until(func(): return not all.call(Burden.Rain).is_empty(), 200)
		check(all.call(Burden.Rain).all(func(x): return not x.ring.holds(he.place.position) and not x.ring.holds(hero.position)), "splinters come down, but not where one has to go;")
		await until(func(): return hero.hp < 1000 or he.state == "lies", 400)
		check(here.get_children().any(func(n): return n is Burden.Rush), "all of it runs over the field,")
		check(hero.hp == 1000 - harm.call("night") and hero.toss_from > 0, "it falls on everybody else, at %s, too (%d)" % [at, 1000 - hero.hp])
		await frames(3)
	check(pools.call().size() == 3, "and leaves three pools")
	t1 = Game.now()
	await until(func(): return he.state == "rest", 200)
	check(Game.now() - t1 < 1500, "and he is up again soon (%d ms)" % (Game.now() - t1))

	# when Lio is down
	does.call("shrug", Vector2(120, 235), 1)
	await until(func(): return not all.call(Burden.Piece).is_empty(), 90)
	check(all.call(Burden.Piece).size() == HollowKeeper.PIECES[1], "seven pieces in the second half")
	he.back.takes()
	hero.set_physics_process(false)                    # (he would be taken home)
	hero.dead = true
	await frames(4)
	check(all.call(Burden.Piece).is_empty() and he.back.many == 0, "when he is down it is over")
	hero.dead = false
	hero.set_physics_process(true)

	# there is a face
	stands.call(Vector2(120, 198))
	he.hp = roundi(he.max_hp * HollowKeeper.SPLITS) + 5
	he._throws_off(hero)
	he.take_hit(500, hero.position, blow)
	check(he.hp == roundi(he.max_hp * HollowKeeper.SPLITS) and he.state == "splits" and all.call(Burden.Piece).is_empty(), "no blow goes further than that,")
	check(all.call(Burden.Wave).size() == 1 and all.call(Burden.Wave)[0].gold and all.call(Burden.Wave)[0].harmless, "and this one was gold")
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(he.hp == full, "(nobody strikes him then)")
	await until(func(): return he.state == "looks", 160)
	await frames(2)
	check(he.bare and he.anim.begins_with("bare_") and get_tree().get_nodes_in_group("halves").size() == 2 and said.call("...GREAT-GRANDPA."), "his helm lies there in two, and there is a face")
	await until(func(): return he.state == "speaks", 120)
	await frames(2)
	check(said.call("GO HOME, KID."), "'Go home, kid.'")
	await until(func(): return he.state != "speaks", 120)
	check(he.attack == "lift", "but Lio doesn't, so he shows him what it is")

	# the end: it takes six
	stands.call(Vector2(120, 198), 1)
	he.hp = roundi(he.max_hp * HollowKeeper.LEFT) + 5
	he.back.takes()
	he.take_hit(500, hero.position, blow)
	check(he.hp == roundi(he.max_hp * HollowKeeper.LEFT) and he.ending and he.back.many == 0 and not he.is_in_group("foe") and said.call("I COULDN'T."), "nobody has beaten him: he can't any more")
	await until(func(): return he.state == "end_waits", 300)
	p = all.call(Burden.Piece)
	var least := 1000.0
	for x in p:
		for y in p:
			if x != y:
				least = minf(least, Lesson.far(x.position, y.position))
	check(p.size() == 6 and p.all(func(x): return x.due == p[0].due) and he.position == Vector2(120, 190), "it breaks into six, and they fall at once,")
	check(least > 2.0 * Lesson.Feet.ROOM + 10.0, "and nobody can stand under two of them (%d px)" % least)
	check(HollowKeeper.SIX.all(func(s): return absf(s.x) > 44.0), "none of the six is behind his back,")
	check(he._in_the_open(Vector2(112, 150)) == Vector2(76, 150) and he._in_the_open(Vector2(130, 189)) == Vector2(164, 189) and he._in_the_open(Vector2(118, 210)) == Vector2(118, 210) and he._in_the_open(Vector2(60, 150)) == Vector2(60, 150), "and whoever stands there is thrown out into the open")
	await walks.call(he.goal + HollowKeeper.SIX[3], 100)
	await until(func(): return he.state == "end_floods", 200)
	await frames(2)
	check(he.back.many == 1 and hero.hp == 1000 and not hero.dead and not hero.is_physics_processing() and is_instance_valid(he.flood) and pools.call().size() == 5, "one of them he has, and it brings him to his knee; the others run together")
	await until(func(): return he.state == "end_black", 400)
	await frames(24)
	check(not he.sprite.visible and he.field.frame == 1 and he.back.many == 0 and said.call("...LIO..."), "and then there is nothing; but somebody calls him,")
	await until(func(): return said.call("LIO!"), 200)
	check(said.call("LIO!"), "somebody who has gone after him")
	await until(func(): return he.dead, 500)
	await frames(6)
	check(he.dead and he.hp > 0 and not hero.dead and here.get_children().any(func(n): return n is Burden.Page) and level().hud.title == "It takes six", "what is left there is an empty gate, and a page")
	await wait_for("overworld.gd", 900)


func doubt() -> void:
	# his own fight: whoever leaves makes him bigger, whoever stays makes him smaller; no blow ends it, and all he does is fear, so one does what he doesn't expect
	Game.return_area = "mae-house"
	Game.go("arena", "start", "lios-doubt")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var he: LiosDoubt = get_tree().get_first_node_in_group("boss")
	check(he != null and he.title == "Lio's Doubt" and he.max_hp == LiosDoubt.HP, "Lio's Doubt has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var here := he.get_parent()
	var harm := func(move: String) -> int: return roundi(he.damage * float(LiosDoubt.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var all := func(kind) -> Array: return get_tree().get_nodes_in_group("birthday").filter(func(n): return not n.is_queued_for_deletion() and is_instance_of(n, kind))
	var guests := func() -> Array: return get_tree().get_nodes_in_group("guests").filter(func(n): return not n.is_queued_for_deletion())
	var going := func() -> Array: return guests.call().filter(func(g): return g.leaves())
	check(Drift.columns(here).all(func(c): return c.size.x > 32 or c.size.y > 32), "a village square has no broken columns")
	await until(func(): return he.state == "waits", 300)
	await frames(2)
	check(guests.call().size() == 5 and guests.call().all(func(g): return g.does == Birthday.Guest.SITS and not g.stays) and he.table.lit.all(func(x): return x) and he.dir == 6 and not he.is_in_group("foe"), "a table laid for five, and somebody at each candle; he has his back to Lio")
	await until(func(): return guests.call().size() == 2, 200)
	check(guests.call().size() == 2 and he.table.lit.count(true) < 5, "they go, one after another, and each candle goes out (%d burn)" % he.table.lit.count(true))
	await until(func(): return he.state == "turns", 200)
	await frames(2)
	check(guests.call().size() <= 1 and he.table.lit.count(true) == 0 and said.call("THEY'LL LEAVE."), "and he turns round")
	full = he.hp
	he.take_hit(40, hero.position, blow)
	check(he.hp == full, "(nobody strikes him then)")
	await until(func(): return said.call("EVERYONE LEAVES."), 200)
	await until(func(): return he.state == "answers", 200)
	await frames(2)
	check(said.call("THEN I'LL ASK THEM TO STAY."), "but Lio has an answer")
	await until(func(): return he.state == "rest", 200)
	await frames(2)
	check(he.is_in_group("foe") and he.size == 0 and he.anim == "idle" and he.table.candles.all(func(c): return c.frame == 0), "so it begins: he is big, and nobody is there")
	var kinds := {}
	for tex: Texture2D in [he.sprite.texture] + Birthday.PICTURES.map(func(p): return Game.tex(Birthday.SHEET % p)):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 5):
			for x in range(0, img.get_width(), 5):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of his pictures is half there %s" % [kinds.keys()])
	check(Birthday.THEY_SAY.all(func(s: String): return Array(s.replace(" ", "").split("")).all(func(ch): return Birthday.LETTERS.contains(ch))) and Birthday.LETTERS.length() == Birthday.LONG.size() and Game.tex(Birthday.SHEET % "word").get_width() == 12 * Birthday.LETTERS.length(), "and every letter that is needed is drawn")

	var stands := func(his: Vector2, there := [], size := 0) -> void:   # as at the beginning of a move
		he._clears()
		for g in ["birthday", "guests"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		he.there.assign(there)
		for i in 5:
			he.table.lit[i] = i in there
		he.position = Vector2(120, 170)
		he.sprite.position.y = 0.0
		he.size = size
		he.hp = he.max_hp
		he.leaves_at = -1
		he.rounds = 0
		he.moves = 0
		he.turn_i = 0
		he.ran_at = Game.now()
		he._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
		he._face(his - he.position)
		he.dir = he.aim
	var turns := func() -> Array: return LiosDoubt.TURNS[0 if he.there.is_empty() else 1 if he.size == 0 else 2]
	var begins := func(move: String) -> void:
		he.turn_i = turns.call().find(move)
		he.state = "move"
		he._next(hero)
		check(he.attack == move and he.state != "move", "(%s)" % move)
	var does := func(move: String, his: Vector2, there := [], size := 0) -> void:
		stands.call(his, there, size)
		begins.call(move)
	var walks := func(to: Vector2, most := 200) -> void:   # on his own feet
		for i in most:
			var way: Vector2 = to - hero.position
			if way.length() < 3.0:
				break
			hero.touch_move = way.normalized()
			await frames(1)
		hero.touch_move = Vector2.ZERO
		await frames(1)

	# the table and the houses
	check(he.field.ground.texture.get_size() == Vector2(800, 800) and he.field.ground.offset == Stage.PICTURE and he.field.windows.size() == Birthday.EYES.size(), "the square lies on its side, as the screen does, and has %d windows" % he.field.windows.size())
	for at: Vector2 in [Vector2(120, 100), Vector2(30, 100), Vector2(210, 100), Vector2(-50, 100), Vector2(290, 100)]:
		stands.call(at)
		hero.touch_move = Vector2.UP
		await frames(30)
		check(hero.position.y > (80.0 if absf(at.x - 120.0) < 100.0 else 68.0), "nobody gets into the houses, nor onto the table (%d)" % hero.position.y)

	# Okay, Okay, Okay
	stands.call(Vector2(120, 250))
	begins.call("jab")
	await frames(2)
	check(he.state == "jab_up" and he.red.visible and he.red.wide == LiosDoubt.POKE and said.call("IT'S FINE.") and he.red.holds(hero.position) and he.red.holds(Vector2(120, 170 + 134 * Lesson.FLAT)), "one jab, half across the square,")
	hero.position = Vector2(190, 176)
	check(not he.red.holds(hero.position), "and beside it nobody is hit,")
	await until(func(): return he.state == "jabs" and he.struck, 120)
	check(here.get_children().any(func(n): return n is Birthday.Soot and n.balls.size() > 20), "(a gust of soot goes over it)")
	await until(func(): return he.state == "again_up", 120)
	check(he.jab_i == 1 and hero.hp == 1000 and said.call("OKAY.") and he.red.holds(hero.position), "but then he pokes at where Lio is now,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("jab"), "again and again (%d)" % hero.hp)
	var stepped: float = he.position.distance_to(Vector2(120, 170))
	check(stepped > 9.0 and stepped < 17.0, "and each time a step nearer (%.1f px)" % stepped)
	hero.position = Vector2(-70, 290)
	await until(func(): return he.state == "beat_up", 300)
	check(he.jab_i == LiosDoubt.MANY and said.call("IT'S"), "%d times. And then he crouches:" % he.jab_i)
	hero.hp = 1000
	var rings: Array = []
	for i in 3:
		await until(func(): return he.beaten == i + 1, 90)
		rings.append((he.twin if he.red == he.marker else he.marker).radius if i < 2 else he.red.radius)
	check(rings == LiosDoubt.BEATS[0] and said.call("OKAY!") and hero.hp == 1000, "\"It's\" \"not\" \"okay!\": he beats the ground all round him, each time further %s" % [rings])
	await until(func(): return he.state == "rest", 200)
	check(he.state_at - Game.now() > he.rest_ms, "then he is out of breath")
	stands.call(Vector2(120, 176))
	he._enter("beat_up")
	he.beaten = 0
	he._beats()
	hero.touch_move = Vector2.DOWN
	await until(func(): return he.beaten == 3, 200)
	check(hero.hp == 1000, "whoever stands at his feet and walks off gets out of each of them")
	stands.call(Vector2(150, 176))
	he._enter("beat_up")
	he.beaten = 0
	he._beats()
	await until(func(): return he.beaten == 1, 100)
	check(hero.hp == 1000 - harm.call("beat"), "whoever stays doesn't (%d)" % hero.hp)
	stands.call(Vector2(120, 210), [0, 1], 1)
	begins.call("jab")
	check(he.anim == "mid_okay" and he.red.radius == LiosDoubt.JAB[1], "(when he is smaller his broom is shorter)")

	# Second Thoughts
	for side in 2:
		stands.call(Vector2(120, 200))
		he.sided = side
		begins.call("second")
		var first_: Vector2 = he._half(0) * Vector2(20, 12.4)
		check(he.anim == ["second", "other"][side] and he.red.holds(he.position + first_ * 5.0) and not he.red.holds(he.position - first_), "he means to sweep the one half")
		hero.position = he.position + first_
		await until(func(): return he.state == "or", 100)
		await frames(2)
		check(said.call("...OR..."), "but he has second thoughts")
		await until(func(): return he.state == "other_up", 100)
		check(he.red.holds(he.position - first_) and not he.red.holds(hero.position), "and does the other one,")
		await until(func(): return he.swept == 1, 100)
		await frames(1)
		check(hero.hp == 1000 and he.red.holds(hero.position) and not he.red.holds(he.position - first_), "so where he first pointed one is safe. But that one was better after all:")
		hero.position = he.position - first_
		await until(func(): return he.swept == 2, 100)
		check(hero.hp == 1000 and he.red.holds(hero.position), "whoever goes across behind the broom is safe again, for as long as that lasts,")
		hero.position = he.position + first_
		await until(func(): return he.state == "rest", 200)
		check(hero.hp == 1000 and he.swept == LiosDoubt.HALVES[0], "%d times" % he.swept)
		stands.call(Vector2(120, 200))
		he.sided = side
		begins.call("second")
		hero.position = he.position - he._half(0) * Vector2(20, 12.4)
		await until(func(): return hero.hp < 1000, 200)
		check(he.swept <= 1 and hero.hp == 1000 - harm.call("sweep"), "and who believes him isn't")
	does.call("second", Vector2(120, 200))
	await until(func(): return he.state == "or", 100)
	he.take_hit(20, he.position - he._half(0) * Vector2(20, 12), blow)
	check(he.state == "or", "a blow from the wrong side doesn't settle it for him,")
	he.take_hit(20, he.position + he._half(0) * Vector2(20, 12), blow)
	check(he.state == "gives_up" and not he.marker.visible and said.call("NEVER MIND."), "one from the first side does")
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(full - he.hp == roundi(20 * LiosDoubt.OPEN["gives_up"]), "and he is open")

	# Burnt Cake
	for size in 2:
		does.call("cake", Vector2(120, 240), [0, 1] if size else [], size)
		await until(func(): return he.state == "empty", 300)
		var cakes: Array = all.call(Birthday.Cake)
		check(cakes.size() == LiosDoubt.CAKES[size] and cakes[0].ring.holds(hero.position) and Lesson.far(cakes[0].position, hero.position) > Birthday.Cake.NEAR, "%d cakes, the first a step beside Lio" % cakes.size())
		var apart := 1000.0
		for i in cakes.size():
			for j in i:
				apart = minf(apart, Lesson.far(cakes[i].position, cakes[j].position))
		check(apart > Birthday.Cake.WIDE + Birthday.Cake.NEAR - 6.0, "and the others round it, so far apart that whoever eats one stands beside their rings (%d px)" % apart)
	hero.position = Vector2(-70, 290)
	for at: Vector2 in [Vector2(-75, 300), Vector2(315, 300), Vector2(-75, 90), Vector2(315, 90), Vector2(120, 300)]:
		does.call("cake", at)
		await until(func(): return all.call(Birthday.Cake).size() > 0, 100)
		check(all.call(Birthday.Cake)[0].ring.holds(at), "(nor is there a corner where it doesn't reach: %s)" % at)
	does.call("cake", Vector2(120, 240))
	await until(func(): return all.call(Birthday.Cake).size() > 0, 100)
	var cake: Birthday.Cake = all.call(Birthday.Cake)[0]
	he._rest(1000000)                                  # (one is enough for this)
	await until(func(): return cake.shown.frame >= 4, 60)
	check(cake.shown.frame < 6, "its candle is long,")
	await until(func(): return cake.shown.frame >= 12, 300)
	check(cake.ring.progress > 0.7 and hero.hp == 1000, "it burns down,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("cake") and (not is_instance_valid(cake) or cake.is_queued_for_deletion()), "and FWOOMP")
	does.call("cake", Vector2(120, 240))
	await until(func(): return he.state == "empty", 300)
	hero.hp = 500
	cake = all.call(Birthday.Cake)[0]
	await walks.call(cake.position, 100)
	await until(func(): return cake.eaten >= 0, 60)
	await frames(1)
	check(hero.hp == 500 + LiosDoubt.HEALS and he.state == "amazed" and said.call("YOU ATE IT?"), "but it is a cake: one can eat it, and nobody ever has (%d, %s)" % [hero.hp, he.state])
	hero.position = Vector2(-70, 290)
	hero.safe_until = Game.now() + 100000
	await until(func(): return all.call(Birthday.Cake).is_empty(), 300)
	check(hero.hp == 500 + LiosDoubt.HEALS and (not is_instance_valid(cake) or cake.is_queued_for_deletion()), "then it doesn't go off any more")

	# Don't Go
	does.call("go", Vector2(200, 270))
	await until(func(): return he.state == "goes", 60)
	await frames(3)
	check(said.call("DON'T GO!") and all.call(Birthday.Stay).size() == 1 and he.velocity.length() > 80.0, "he runs after Lio (%d px a second)" % he.velocity.length())
	await until(func(): return he.state == "stops", 200)
	check(he.state == "stops" and Lesson.far(he.position, hero.position) < 58.0 and hero.hp == 1000, "who stands still makes him stop")
	await until(func(): return he.state == "stays", 60)
	await frames(2)
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(said.call("YOU STAYED?") and full - he.hp == roundi(20 * LiosDoubt.OPEN["stays"]), "and he can't believe it")
	does.call("go", Vector2(200, 270))
	hero.touch_attack = true
	for i in 200:
		if i % 20 == 0:
			hero.touch_attack = true
		await frames(1)
		if he.state in ["stops", "leap_up"]:
			break
	check(he.state == "stops", "(who strikes stays, too)")
	does.call("go", Vector2(120, 210))
	await until(func(): return he.state != "go_up", 60)
	await until(func(): return he.state != "goes", 60)
	check(he.state in ["goes", "stops"], "(even right before him: %s)" % he.state)
	does.call("go", Vector2(170, 250))
	await until(func(): return he.state == "goes", 60)
	hero.touch_move = Vector2.LEFT
	await until(func(): return he.state == "leap_up", 300)
	check(he.state == "leap_up" and he.red.visible and he.red.radius == LiosDoubt.FALLS[0] and he.red.holds(hero.position) and said.call("WAIT!"), "after whoever runs he leaps,")
	await until(func(): return he.state == "leaps" and he.struck, 100)
	check(he.position == he.goal and hero.hp == 1000 and he.sprite.position.y == 0.0, "(who runs on is out of it)")
	await until(func(): return he.state == "goes", 100)
	check(he.leapt == 1 and he.state == "goes" and all.call(Birthday.Stay).size() == 1, "and he is up, and after him again,")
	await until(func(): return he.leapt == 2, 200)
	await until(func(): return he.state == "lies", 150)
	check(he.state == "lies" and he.leapt == LiosDoubt.TIMES[0] and all.call(Birthday.Stay).is_empty(), "%d times, and there he lies" % he.leapt)
	hero.touch_move = Vector2.ZERO
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(full - he.hp == roundi(20 * LiosDoubt.OPEN["lies"]), "(open)")
	does.call("go", Vector2(170, 250))
	await until(func(): return he.state == "goes", 60)
	hero.touch_move = Vector2.LEFT
	await until(func(): return he.state == "leap_up", 300)
	hero.touch_move = Vector2.ZERO
	hero.velocity = Vector2.ZERO
	hero.position = he.goal + Vector2(6, 0)
	he.stay.stood = -100000.0                          # (or he would stop, even now)
	await until(func(): return hero.hp < 1000, 100)
	check(hero.hp == 1000 - harm.call("leap"), "whoever is under him feels it (%d)" % hero.hp)
	does.call("go", Vector2(170, 250))
	await until(func(): return he.state == "goes", 60)
	hero.touch_move = Vector2.LEFT
	await until(func(): return he.state == "leap_up", 300)
	hero.touch_move = Vector2.ZERO
	he.stay.stood = Birthday.Stay.LONG
	await until(func(): return he.state == "stops", 10)
	check(he.state == "stops" and not he.red.visible, "whoever stands still has him stop, even now")
	stands.call(Vector2(-70, 290))
	he.ran_at = -100000
	he.position = Vector2(260, 130)
	he.turn_i = turns.call().find("jab")
	he.state = "rest"
	he._next(hero)
	check(he.attack == "go", "and who is far away is leaving, surely")

	# Don't Look
	does.call("hide", Vector2(120, 210), [0])
	await until(func(): return he.state == "hidden", 60)
	await frames(50)
	var looks: Array = all.call(Birthday.Look)
	check(looks.size() == LiosDoubt.EYES[1] and he.field.windows.all(func(w): return w.visible) and he.anim == "hide", "he hides his face, and the windows look at Lio, with %d eyes" % looks.size())
	await until(func(): return looks.any(func(l): return is_instance_valid(l) and l.does == "stares"), 120)
	var one: Birthday.Look = looks.filter(func(l): return l.does == "stares")[0]
	check(one.mark.visible and one.mark.lids == Birthday.Look.LIDS and one.mark.holds(one.position + Vector2(60, 0)) and one.mark.holds(one.position + Vector2(0, 34)) and not one.mark.holds(one.position + Vector2(60, 12)), "one after another they stare: the whole eye goes red, and nothing beside it")
	var over := 0.0
	for i in 60:
		await frames(1)
		for a in all.call(Birthday.Look):
			for b in all.call(Birthday.Look):
				if a != b and a.does == "looks" and b.does in ["looks", "stares"]:
					over = maxf(over, a.over(b))
	check(over < 26.0, "none lies on another one (%d px at the most)," % over)
	hero.hp = 1000
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 160)
	check(hero.hp == 1000 - harm.call("look"), "and whom one has seen it burns (%d)" % hero.hp)
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(full - he.hp == 20, "he can be struck")
	does.call("hide", Vector2(120, 230), [0])
	var way := Vector2.RIGHT
	for i in 330:                                      # (he turns off when an eye goes red under him)
		var under: Array = all.call(Birthday.Look).filter(func(l): return l.does == "stares" and l.mark.holds(hero.position + way * 14.0))
		if under:
			var off: Vector2 = hero.position - under[0].position
			way = Vector2(0, 1 if off.y >= 0.0 else -1) if hero.position.y > 110.0 and hero.position.y < 280.0 else Vector2(signf(off.x), 0)
		elif hero.position.x > 280.0:
			way = Vector2.LEFT
		elif hero.position.x < -40.0:
			way = Vector2.RIGHT
		elif way.x == 0.0:
			way = Vector2.RIGHT if hero.position.x < 120.0 else Vector2.LEFT
		hero.touch_move = way
		await frames(1)
	check(hero.hp >= 1000 - 2 * harm.call("look"), "who keeps moving, and turns off, is hardly ever seen (%d)" % hero.hp)
	hero.touch_move = Vector2.ZERO
	await until(func(): return he.state == "rest", 200)
	await frames(24)
	check(he.field.windows.all(func(w): return not w.visible) and all.call(Birthday.Look).is_empty(), "and then they are only windows")
	check(LiosDoubt.EYES[0] > LiosDoubt.EYES[1] and LiosDoubt.EYES[1] > LiosDoubt.EYES[3], "(the more friends, the fewer of them)")

	# his doubts lie in the way
	stands.call(Vector2(60, 250))
	hero.touch_move = Vector2.RIGHT
	await frames(30)
	var free := hero.position.x - 60.0
	stands.call(Vector2(60, 250))
	var blot := Birthday.Blot.runs_out(here, Vector2(86, 250), 4)
	await frames(14)
	hero.touch_move = Vector2.RIGHT
	await frames(30)
	var stuck := hero.position.x - 60.0
	check(stuck < free * 0.6 and stuck > free * 0.35, "one gets stuck in them (%d px instead of %d)" % [stuck, free])
	hero.touch_move = Vector2.ZERO
	hero.dir = 0
	hero.touch_attack = true
	await until(func(): return blot.broke >= 0, 30)
	check(blot.broke >= 0, "a blow breaks them,")
	stands.call(Vector2(60, 250))
	blot = Birthday.Blot.runs_out(here, Vector2(90, 250), 2)
	await frames(14)
	hero.dir = 0
	hero.step_charges = 2
	hero.touch_step = true
	await until(func(): return blot.broke >= 0, 30)
	check(blot.broke >= 0, "and who dashes goes right through them")
	stands.call(Vector2(200, 250))
	blot = Birthday.Blot.falls(he, Vector2(200, 250), 1)
	await frames(6)
	check(blot.mark.visible and blot.mark.radius == Birthday.Blot.RING and not blot.holds(hero.position) and hero.hp == 1000, "they come down out of the sky, and there is a red ring where they will,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("word") and Game.now() - blot.born < 60, "on whoever is under them (%d)," % hero.hp)
	await frames(16)
	check(blot.holds(Vector2(210, 250)) and not blot.drop.visible, "and there they lie")

	# They'll Leave
	stands.call(Vector2(120, 230))
	he.leaves_at = he.max_hp
	he.moves = 1
	he.turn_i = 0
	he.state = "move"
	he._next(hero)
	check(he.state != "leave_up", "(not twice in a row)")
	stands.call(Vector2(120, 230))
	he.hp = roundi(he.max_hp * 0.8)
	he.leaves_at = he.hp
	he.moves = 2
	he.state = "move"
	he._next(hero)
	await frames(2)
	var g: Array = going.call()
	check(he.state == "leave_up" and g.size() == 1 and g[0].who == 0 and Lesson.far(g[0].position, hero.position) > 60.0 and said.call("THEY'LL LEAVE."), "the first who leaves is Wren,")
	await until(func(): return g[0].does == Birthday.Guest.GOES, 90)
	var away: Vector2 = Birthday.Guest.LEAVES[g[0].way]
	var from: Vector2 = g[0].position
	await frames(60)
	check(absf((g[0].position - from).dot(away) - Birthday.Guest.FAST) < 2.0 and all.call(Birthday.Blot).size() >= 1, "her back to him, down one of the streets, and doubts in between")
	check(all.call(Birthday.Blot).any(func(b): return b.drop != null), "and more of them come down on Lio")
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(full - he.hp == 20, "(meanwhile he can be struck)")
	full = he.hp
	await until(func(): return he.state == "swells", 500)
	await frames(1)
	check(he.state == "swells" and he.hp == full + roundi(he.max_hp * LiosDoubt.LEFT) and he.there.is_empty() and said.call("SEE?"), "nobody has asked her, and that does him good (%d more HP)" % (he.hp - full))
	await until(func(): return said.call("I DIDN'T ASK."), 200)
	check(said.call("I DIDN'T ASK."), "so that is what one has to do")
	await until(func(): return he.state == "rest", 200)
	var leaves := func(round_: int, there: Array, size: int, his := Vector2(120, 230)) -> Array:
		stands.call(his, there, size)
		he.hp = roundi(he.max_hp * 0.6)
		he.leaves_at = he.hp
		he.moves = 2
		he.rounds = round_
		he.state = "move"
		he._next(hero)
		return going.call()
	g = leaves.call(0, [], 0)
	await until(func(): return he.state == "leaves", 90)
	full = he.hp
	hero.position = g[0].position + Vector2(10, 4)
	await frames(2)
	check(not g[0].leaves() and full - he.hp == roundi(he.max_hp * LiosDoubt.STAYS), "whoever is reached stays, and that hurts him (%d)" % (full - he.hp))
	hero.position = Vector2(120, 250)
	hero.safe_until = Game.now() + 100000
	await until(func(): return said.call("OBVIOUSLY."), 60)
	check(said.call("OBVIOUSLY."), "\"Obviously.\"")
	await until(func(): return he.state == "reels", 300)
	await frames(2)
	check(he.there == [0] and he.table.lit == [true, false, false, false, false] and g[0].position == Vector2(Birthday.CHAIRS[0], Birthday.SEAT) and g[0].alive.visible, "she stands at the table, and her candle burns")
	check(he.size == 0 and said.call("BUT... WHY?"), "and he doesn't understand it")
	full = he.hp
	he.take_hit(20, hero.position, blow)
	check(full - he.hp == roundi(20 * LiosDoubt.OPEN["reels"]), "(open)")
	g = leaves.call(1, [0], 0)
	check(g.size() == 2 and g[0].way != g[1].way and Lesson.far(g[0].position, g[1].position) > 60.0 and he.field.left >= 0 and said.call("EVEN HE LEFT."), "the second time two of them, down two streets; and the statue goes, too")
	for x in g:
		hero.position = x.position + Vector2(8, 3)
		await frames(3)
	hero.position = Vector2(120, 270)
	await until(func(): return he.state == "shrinks", 300)
	await until(func(): return he.state == "reels", 100)
	await until(func(): return not he.field.statue.visible, 100)
	check(he.there.size() == 3 and he.size == 1 and he.anim == "mid_reel" and not he.field.statue.visible, "with three at the table he is a good deal smaller")
	g = leaves.call(2, [0, 1, 2], 1)
	check(g.size() == 2 and g.map(func(x): return x.who) == [3, 4], "the third time all who are missing")
	await until(func(): return he.state == "grows", 600)
	await until(func(): return he.state == "proud", 100)
	check(he.size == 0 and he.anim == "idle" and he.there.size() == 3, "if they go he is big again, but who has stayed stays")
	check(leaves.call(3, [], 0).size() == 3, "(never more than three at once)")
	stands.call(Vector2(120, 230), [0, 1, 2], 1)
	he.hp = he._least() + 5
	he.take_hit(500, hero.position, blow)
	check(he.hp == he._least() and not he.dead and he.here(), "no blow ends it")

	# somebody stays
	g = leaves.call(4, [0, 1, 2, 3], 0)
	for i in 4:
		Birthday.Guest.comes(he, i, Vector2(Birthday.CHAIRS[i], Birthday.SEAT), 0, Birthday.Guest.SITS).stays = true
	hero.position = g[0].position + Vector2(10, 4)
	await frames(3)
	hero.position = Vector2(200, 250)
	await until(func(): return he.ending, 300)
	check(he.ending and he.state == "shrinks" and not he.is_in_group("foe") and he.there.size() == 5, "when all five are there he shrinks")
	await until(func(): return he.state == "end_stands", 200)
	await frames(2)
	full = he.hp
	he.take_hit(500, hero.position, blow)
	check(he.size == 2 and he.anim == "small_idle" and he.hp == full and said.call("YOU'LL LEAVE, TOO."), "to what he is, and nobody strikes him any more")
	await until(func(): return he.state == "end_offers", 200)
	from = he.position
	await until(func(): return he.state == "end_comes", 500)
	await frames(60)
	check(he.state == "end_comes" and he.position.distance_to(from) > 15.0 and he.dir in [0, 1, 2, 3, 4], "he holds out his cake; if nobody comes he does (%d px)" % he.position.distance_to(from))
	await walks.call(he.position, 200)
	await until(func(): return he.state == "end_hugs", 300)
	await frames(2)
	check(is_instance_valid(he.hug) and he.hug.position - hero.position == Birthday.Hug.APART and not he.sprite.visible and he.hp == 0 and not hero.is_physics_processing() and hero.dir == 0, "and somebody stays")
	await until(func(): return he.field.dawn >= 0, 200)
	await until(func(): return he.field.banner.frame == 1 and he.table.frame == 1 and he.field.statue.frame == Birthday.Field.GONE, 300)
	check(he.field.statue.visible and he.table.frame == 1 and he.field.bits.falls and guests.call().all(func(x): return x.cheers), "from there on it gets light")
	var short := 0                                     # from wherever he is hugged, to all four corners of the widest screen
	for mx in [-30.0, 294.0]:
		for my in [112.0, 286.0]:
			for c in [Vector2(-285, -76), Vector2(525, -76), Vector2(-285, 380), Vector2(525, 380)]:
				short += int(((c - Vector2(mx - 10.0, my - 14.0)) / Vector2(1, 0.8)).length() > Birthday.Field.WIDEST - 5.0)
	check(short == 0, "to every corner")
	await until(func(): return said.call("HAPPY BIRTHDAY, LIO!"), 200)
	check(said.call("HAPPY BIRTHDAY, LIO!"), "\"Happy birthday, Lio!\"")
	await until(func(): return he.dead, 400)
	await frames(6)
	check(he.dead and he.freed != null and he.freed.entry["name"] == "Lio at Sixteen" and not is_instance_valid(he.hug) and not hero.dead and level().hud.title == "Happy birthday, Lio", "and there he is: sixteen, and it is only a cake")
	await wait_for("overworld.gd", 900)


func colossus() -> void:
	# a fight of its own: all of it stands on those at its feet, and whatever comes off it can be struck, and is a light for good; no blow ends it: they let go of each other
	Game.return_area = "mae-house"
	Game.go("arena", "start", "colossus")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: GloomColossus = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "Gloom Colossus" and it.max_hp == GloomColossus.HP, "the Gloom Colossus has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var here := it.get_parent()
	var harm := func(move: String) -> int: return roundi(it.damage * float(GloomColossus.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var group := func(name_: String) -> Array: return get_tree().get_nodes_in_group(name_).filter(func(n): return not n.is_queued_for_deletion())
	var small := func(does_: int) -> Array: return group.call("small").filter(func(s): return s.does == does_)
	var things := func(kind) -> Array: return here.get_children().filter(func(n): return not n.is_queued_for_deletion() and is_instance_of(n, kind))
	check(level().blocks.get_children().all(func(s): return s.shape.size.x > 32 or s.shape.size.y > 32), "in a wheat field stands nothing that he could walk into")
	await until(func(): return it.state == "waits", 300)
	await frames(2)
	check(it.field.ground.region_rect.size == Vector2(800, 400) and GloomColossus.LANDS_IN.size.x > 360.0, "the Eclipse Fields lie on their side, too,")
	check(not it.is_in_group("foe") and small.call(Crowd.Small.HOLDS).size() == 10 and it.count.shown == 1000.0 and it.field.gold() == 0, "a thousand of them, five at each foot, and it is dark over all the fields")
	await until(func(): return things.call(Crowd.Bubble).size() == 1, 100)
	check(things.call(Crowd.Bubble).size() == 1, "it opens its mouth, and there is nothing in it")
	await until(func(): return said.call("IT DOESN'T EVEN TALK."), 200)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(said.call("IT DOESN'T EVEN TALK.") and it.hp == full, "(nobody strikes it then)")
	await until(func(): return it.state == "rest", 300)
	await frames(2)
	check(said.call("THAT'S WORSE.") and it.is_in_group("foe"), "so it begins")
	var kinds := {}
	for tex: Texture2D in [it.base_sheet] + it.pages.filter(func(p): return p.resource_path.contains("colossus")):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 7):
			for x in range(0, img.get_width(), 7):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of its pictures is half there %s" % [kinds.keys()])
	check("IT DOESN'T EVEN TALK. THAT'S WORSE. THAT'S NOT A WAVE. THAT'S EVERYTHING.".replace(" ", "").split("").has("Q") == false and Array("IT DOESN'T EVEN TALK. THAT'S WORSE. THAT'S NOT A WAVE. THAT'S EVERYTHING.".replace(" ", "").split("")).all(func(ch): return Birthday.LETTERS.contains(ch)), "and every letter that is needed is drawn")

	var stands := func(his: Vector2, second := false, at := Vector2(120, 180)) -> void:        # as at the beginning of a move
		it._off()
		if it.inside:
			it._lets_out(false)
		for s in group.call("small"):
			s.remove_from_group("small")
			s.queue_free()
		it.position = at
		it.hp = it.max_hp / 2 - 40 if second else it.max_hp
		it.told["half"] = true
		it.last = false
		it.turn_i = 0
		it.strides_i = 0
		it.fell_at = -100000
		it._rest(1000000)
		it._gathers()
		for s in small.call(Crowd.Small.HOLDS):
			s.position = it.foot(s.side) + Vector2.from_angle(TAU * (s.slot + 0.5) / GloomColossus.BASE) * Vector2(14, 8)
		it.field.mask.fill(Color.BLACK)
		it.field.pools.clear()
		it.lights.all.clear()
		hero.set_physics_process(true)
		hero.visible = true
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -Hero.TOSS_MS
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
		it._face((his - at) / Vector2(1, Lesson.FLAT))
		it.dir = it.aim
	var begins := func(move: String) -> void:
		it.attack = move
		it._begins(hero)
		check(it.attack == move and it.state != "rest", "(%s)" % move)
	var does := func(move: String, his: Vector2, second := false, at := Vector2(120, 180)) -> void:
		stands.call(his, second, at)
		await frames(1)
		begins.call(move)
	var dark := func(at: Vector2) -> bool:                                                    # the black sun is drawn there
		var p := (at - it.position - it.sprite.position - it.sprite.offset).round()
		var frame_ := Vector2(it.sprite.frame % it.sprite.hframes, it.sprite.frame / it.sprite.hframes) * it.cell
		return it.sprite.texture.get_image().get_pixelv(Vector2i(frame_ + p)).get_luminance() < 0.06

	# where its feet and the black sun are
	for d in 8:
		stands.call(Vector2(120, 180) + Lesson.toward(d * PI / 4.0) * 60.0)
		await frames(3)
		check(it.dir == d and dark.call(it.head()) and dark.call(it.head() + Vector2(6, 0)) and not dark.call(it.head() + Vector2(13, 0)) and it.foot(0).distance_to(it.foot(1)) > 6.0, "seen from there (%d) the black sun is where it is drawn" % d)
	stands.call(Vector2(120, 240))
	check(it.nearest(Vector2(80, 190)).x < 120.0 and it.nearest(Vector2(160, 190)).x > 120.0, "and a blow meets the foot that is nearer")

	# those at its feet
	stands.call(Vector2(90, 196))
	var side: int = it.near_foot(hero.position)
	full = it.hp
	for i in 12:
		if it.holding(side).size() < 5:
			break
		it.take_hit(20, hero.position, blow)
	check(it.holding(side).size() == 4 and it.holding(1 - side).size() == 5 and full - it.hp == ceili(it.max_hp * GloomColossus.HOLD / 20.0) * 20, "for a few blows one of them at that foot lets go (%d HP)" % (full - it.hp))
	await until(func(): return it.field.gold() > 0, 120)
	await frames(30)
	check(it.field.gold() > 300 and it.lights.all.size() == 1, "is a light, and hangs over the wheat, and under it that is gold (%d px)" % it.field.gold())
	check(it.field.lit(it.lights.all[0][1]) and not it.field.lit(Vector2(120, 20)), "(only there)")
	while it.holding(side).size() > 0 and it.hp > it.max_hp / 2:
		it.take_hit(40, hero.position, blow)
	await frames(2)
	check(it.state == "totters" and it.way.dot((hero.position - it.position).normalized()) < 0.0, "a foot that nobody holds any more: it totters, away from Lio,")
	full = it.hp
	it.take_hit(20, hero.position, blow)
	check(full - it.hp == roundi(20 * GloomColossus.OPEN["totters"]) and full - it.hp > 20, "(and a blow does more then)")
	await until(func(): return it.state == "tips", 200)
	it.lights.all.clear()
	it.field.pools.clear()
	it.field.mask.fill(Color.BLACK)
	check(not it.sprite.visible and it.sun.visible and small.call(Crowd.Small.FALLS).size() == GloomColossus.PLACES.size(), "and comes apart as it falls,")
	await until(func(): return it.state == "apart", 60)
	await frames(2)
	check(it.position.distance_to(hero.position) > 50.0 and hero.hp == 1000 and small.call(Crowd.Small.DAZED).size() + small.call(Crowd.Small.FALLS).size() > 30, "far from him; there they sit, and hold their heads (%d)" % small.call(Crowd.Small.DAZED).size())
	var rolled: Array = small.call(Crowd.Small.FALLS).filter(func(s): return is_instance_valid(s.ring))
	check(rolled.size() == GloomColossus.ROLL_ON[0] and rolled.all(func(s): return s.ring.radius == GloomColossus.PLOP and s.ring.visible), "and some roll on, to both sides (%d)" % rolled.size())
	await frames(28)
	check(it.nearest(hero.position) == it.position and it.sun.position.distance_to(it.position) < 2.0, "the black sun lies in the wheat, and can be struck,")
	full = it.hp
	it.take_hit(20, hero.position, blow)
	check(full - it.hp == roundi(20 * GloomColossus.OPEN["apart"]), "harder than anything")
	var one: Crowd.Small = small.call(Crowd.Small.DAZED)[0]
	full = it.hp
	var were: int = it.freed_i
	one.take_hit(10, hero.position, blow)
	check(one.dead and it.freed_i == were + 1 and full - it.hp == roundi(it.max_hp * GloomColossus.ONE), "whoever is struck there never comes back")
	await until(func(): return small.call(Crowd.Small.HOME).size() > 0, 200)
	check(small.call(Crowd.Small.HOME).size() > 0, "the others get up, and run to the sun")
	one = small.call(Crowd.Small.HOME)[0]
	one.position = it.position + (Vector2(120, 190) - it.position).normalized() * 80.0
	for px: float in [8.0, 16.0, 24.0, 32.0, 40.0, 48.0, 56.0]:          # (seen at a slant a light is only two thirds as deep: closer together, or it runs through the dark in between)
		it.field.warms(one.position.move_toward(it.position, px), 19.0)
	full = it.hp
	await until_gone(one, func(o_): return o_.dead, 120)
	check(it.freed_i > were + 1 and it.hp < full, "who gets into the light on his way isn't afraid any more")
	await until(func(): return it.state == "builds", 500)
	check(it.state == "builds" and it.sprite.visible and not it.sun.visible and GloomColossus.BUILDS_IN.grow(2).has_point(it.position), "and where they have carried it they stand on each other again")
	await until(func(): return it.state == "rest", 100)
	await frames(2)
	check(it.holding(0).size() == 5 and it.holding(1).size() == 5, "five at each foot")
	stands.call(Vector2(120, 270))
	await frames(3)
	it.field.warms(it.foot(0) + (it.foot(0) - it.foot(1)).normalized() * 9.0, 19.0)
	await frames(30)
	check(it.holding(0).size() == 5, "those who hold a foot in the light have no time to notice it,")
	await until(func(): return it.holding(0).size() < 5, 300)
	check(it.holding(0).size() < 5 and it.holding(1).size() == 5, "but at last they do (%d, %d)" % [it.holding(0).size(), it.holding(1).size()])

	# In Its Stride
	stands.call(Vector2(120, 262))
	begins.call("stride")
	var planted: Vector2 = it.foot(1 - it.by)
	var at_: Vector2 = it.lands[it.by]
	check(it.state == "strides" and it.marker.visible and it.marker.position == at_.round() and Lesson.far(at_, hero.position) < Lesson.far(planted, hero.position), "it strides after him, and one sees where its foot will come down,")
	var slides := 0.0
	var trod := false
	for i in 200:
		await frames(1)
		if it.struck and not trod:
			trod = true
			check(it.seen(it._down(it._part(it.by)), it.dir).distance_to(at_ - it.position) < 3.0 and small.call(Crowd.Small.DAZED).size() + small.call(Crowd.Small.FALLS).size() == GloomColossus.SHAKES[0] and hero.hp == 1000, "there it is, and some of them lose their hold")
			check(it.marker.radius == GloomColossus.FOOT and small.call(Crowd.Small.FALLS).any(func(s): return Lesson.far(s.to, hero.position) < 3.0), "one of them over his head,")
			check(group.call("trodden").any(func(p): return p.position.distance_to(at_) < 2.0), "(the wheat lies flat there)")
		if it.anim != "start":
			break
		slides = maxf(slides, (it.position + it.seen(it._down(it._part(1 - it.by)), it.dir)).distance_to(planted))
	check(trod and slides < 4.0, "and the other one stands where it stood (%.1f px)" % slides)
	await until(func(): return it.state == "rest", 200)
	check(it.position.y > 190.0 and GloomColossus.ROOM.grow(2).has_point(it.position), "so it comes nearer")
	await until(func(): return small.call(Crowd.Small.HOME).size() > 0, 200)
	check(small.call(Crowd.Small.HOME).size() > 0 and it.holding(0).size() == 5, "and he who fell off runs after it")
	stands.call(Vector2(120, 262))
	begins.call("stride")
	hero.position = it.lands[it.by]
	await until(func(): return it.struck, 60)
	check(hero.hp == 1000 - harm.call("step"), "whoever is under its foot feels it (%d)" % hero.hp)
	stands.call(Vector2(120, 250), true)
	it.strides_i = 1
	begins.call("stride")
	check(it.steps == GloomColossus.STRIDES[1], "in the second half it doesn't stop so soon")
	for his: Vector2 in [Vector2(-66, 160), Vector2(306, 160), Vector2(120, 296), Vector2(-66, 296), Vector2(306, 296)]:
		stands.call(his, true, Vector2(120, 200))
		it.strides_i = 1
		it.attack = "stride"
		it._begins(hero)
		var out := 0.0
		for i in 420:
			await frames(1)
			out = maxf(out, it.position.distance_to(it.position.clamp(GloomColossus.ROOM.position, GloomColossus.ROOM.end)))
			if it.state == "rest":
				break
		check(out <= 12.0, "it stays in its room, wherever he is (%s: %d px)" % [his, out])
	for light in [Rect2i(0, 0, 368, 352), Rect2i(368, 0, 372, 352)]:
		stands.call(Vector2(120, 236))
		it.field.mask.fill_rect(light, Color.WHITE)
		begins.call("stride")
		check(not it.field.lit(it.lands[it.by]), "and as long as there is a dark place it keeps its foot out of the light")
	var hides := []
	for x in range(60, 190, 10):
		for y in range(170, 240, 10):
			stands.call(Vector2(x, y))
			if it._stride(hero, "start"):
				var b: Vector2 = it.from + it.ahead(it.dir) * (float(it.info["go"]["start"][-1]) + 10.0)
				if b.y > y - 8.0 and absf(b.x - x) < 34.0:
					hides.append(Vector2(x, y))
	it._off()
	check(hides.size() < 25, "and it seldom comes to stand before him, where one doesn't see him (%d places of 91)" % hides.size())

	# Its Hand
	await does.call("hand", Vector2(120, 262))
	await frames(2)
	var print_: Crowd.Print = group.call("print")[0]
	check(it.state == "hand_up" and print_.holds(hero.position), "it reaches for him, and one sees its whole hand,")
	var gap := print_.position + Lesson.toward(print_.way * PI / 4.0) * 70.0
	var finger := print_.position + Lesson.toward(print_.way * PI / 4.0 + deg_to_rad(17)) * 70.0
	check(not print_.holds(gap) and print_.holds(finger) and print_.holds(print_.position + Lesson.toward(print_.way * PI / 4.0 + deg_to_rad(17)) * 98.0), "as long as three of him, and that there is room between its fingers")
	hero.position = gap
	await until(func(): return it.state == "hand_lies", 100)
	await frames(2)
	var hand: Crowd.Hand = group.call("hand")[0]
	check(hero.hp == 1000 and hand.is_in_group("foe") and Lesson.far(hand.position, hand.to) < 1.0 and things.call(Crowd.Arm).size() == 1, "there one is safe")
	full = it.hp
	hand.take_hit(20, hero.position, blow)
	check(full - it.hp == 20 and not hand.dead, "it lies there, and can be struck, too,")
	for i in 3:
		hand.take_hit(20, hero.position, blow)
	check(hand.dead and small.call(Crowd.Small.FALLS).size() >= 12, "and after a few blows it falls apart (%d of them)" % small.call(Crowd.Small.FALLS).size())
	await until(func(): return it.state == "both_up", 200)
	await frames(2)
	var both: Array = group.call("print")
	check(it.state == "both_up" and both.size() == 2 and both[0].which != both[1].which and both.any(func(p): return p.holds(hero.position)), "and now both of them, one on each side of him,")
	check(both.all(func(p): return int(p.position.x + p.position.y) % 2 == 0), "(their dots are one pattern where they lie on each other)")
	await until(func(): return it.state == "both_lie", 100)
	await frames(2)
	check(group.call("hand").size() == 2 and hero.hp == 1000 - harm.call("hand"), "and whoever stays there feels it once (%d)" % hero.hp)
	hero.position = Vector2(-60, 290)
	await until(func(): return it.state == "rest", 200)
	check(it.anim == "idle" and group.call("hand").is_empty() and small.call(Crowd.Small.DAZED).size() + small.call(Crowd.Small.FALLS).size() >= 12, "so it takes back what is left of its arms")
	await does.call("hand", Vector2(120, 262), true)
	check(it.slams == 2, "(in the second half both of them come twice)")
	await until(func(): return it.state == "hand_lies", 100)
	await frames(2)
	check(hero.hp == 1000 - harm.call("hand"), "whoever stays under the first is hurt (%d)" % hero.hp)
	it._off()
	for his: Vector2 in [Vector2(-74, 303), Vector2(314, 303), Vector2(-74, 62), Vector2(314, 62), Vector2(120, 303)]:
		for way_ in [Vector2(120, 180), Vector2(278, 240), Vector2(-38, 150)]:
			stands.call(his, false, way_)
			it.attack = "hand"
			it._begins(hero)
			if not it.prints[0].holds(his):
				check(false, "it can't reach him at %s from %s" % [his, way_])
			it._off()
			it._both_up(hero)
			if not it.prints.any(func(p): return p.holds(his)):
				check(false, "nor with both, at %s from %s" % [his, way_])
	check(true, "there is no corner where it doesn't reach")

	# A Handful
	await does.call("sow", Vector2(120, 262))
	check(it.throws == GloomColossus.THROWS[0] and GloomColossus.THROWS[1] > it.throws, "it takes a handful, and that more than once,")
	await until(func(): return it.state == "sows_back", 200)
	it._rest(1000000)
	var thrown: Array = small.call(Crowd.Small.FALLS)
	check(thrown.size() == GloomColossus.SOWS and thrown.all(func(s): return is_instance_valid(s.ring) and Crowd.LAND.grow(1).has_point(s.to)), "sows them over the field, and one sees where each will come down (%d in the air)" % thrown.size())
	var close := INF
	for s in thrown:
		for o in thrown:
			if s != o:
				close = minf(close, Lesson.far(s.to, o.to))
	check(close > 20.0, "(none of them on another: %d px)" % close)
	var near_: Crowd.Small = thrown[-1]
	hero.position = near_.to
	hero.safe_until = 0
	await until_gone(near_, func(o_): return o_.does != Crowd.Small.FALLS, 100)
	check(hero.hp == 1000 - harm.call("sow"), "there one gets it on the head (%d)" % hero.hp)
	await frames(2)
	check(small.call(Crowd.Small.DAZED).size() >= 12 and not group.call("small").any(func(s): return s.does == Crowd.Small.DAZED and is_instance_valid(s.ring) and not s.ring.is_queued_for_deletion() and s.ring.landed_at < 0), "and then they sit there")
	for at: Vector2 in [Vector2(278, 180), Vector2(-38, 240)]:                                   # at the edge there is no field to its one side
		await does.call("sow", at + Vector2(signf(at.x) * 20.0, 30), true, at)
		await until(func(): return it.state == "sows_back", 200)
		it._rest(1000000)
		thrown = small.call(Crowd.Small.FALLS)
		var at_wall: int = thrown.filter(func(s): return s.to.x <= Crowd.LAND.position.x + 1.0 or s.to.x >= Crowd.LAND.end.x - 1.0).size()
		check(thrown.size() == GloomColossus.SOWS and at_wall < 4, "nor do they come down in a row along the edge (%d)" % at_wall)

	# Like a Tower
	await does.call("tower", Vector2(200, 262))
	await frames(2)
	var evening: Crowd.Evening = things.call(Crowd.Evening)[0]
	check(it.state == "tower_up" and not it.marker.visible and evening.position == it.position, "its shadow is longer than it is tall,")
	hero.position = Vector2(60, 262)
	await until(func(): return it.marker.visible, 100)
	check(evening.way.dot(((hero.position - it.position) / Vector2(1, Lesson.FLAT)).normalized()) > 0.98 and it.marker.holds(it.position + evening.way * Vector2(1, Lesson.FLAT) * 100.0), "and goes round after him; then it stays where it is, and that is where it will fall,")
	var end_: Vector2 = it.position + it.marker.line
	var aside_ := evening.way.orthogonal() * Vector2(1, Lesson.FLAT)
	check(it.marker.head == GloomColossus.HEAD and it.marker.holds(end_ + aside_ * 70.0) and not it.marker.holds(end_ + aside_ * 78.0) and it.marker.holds(it.position + it.marker.line * 0.3 + aside_ * 32.0), "and where its head comes down more than that is struck")
	hero.position = it.position + evening.way * Vector2(1, Lesson.FLAT) * 50.0 + aside_ * 44.0
	check(not it.marker.holds(hero.position), "beside it one is safe")
	var stays: Vector2 = it.way
	var red := Game.now()
	await until(func(): return it.state == "tips", 200)
	check(it.way == stays and Game.now() - red > it._long("tower_up") * 0.4, "it doesn't come after him any more, and he has the time for that (%d ms)" % (Game.now() - red))
	await until(func(): return it.state == "apart", 200)
	await frames(2)
	check(hero.hp == 1000 and it.position.distance_to(it.from) < 2.0 or it.position == it.lies, "and there it lies")
	check(small.call(Crowd.Small.DAZED).size() + small.call(Crowd.Small.FALLS).size() > 25 and it.OPEN["apart"] > 1.0 and Lesson.far(it.position, hero.position) < 190.0, "which is the best chance there is (%d of them)" % small.call(Crowd.Small.DAZED).size())
	for ago: int in [1000, GloomColossus.AGAIN + 1]:
		stands.call(Vector2(120, 240))
		it.fell_at = Game.now() - ago
		it.turn_i = GloomColossus.TURNS[0].find("tower")
		it._next(hero)
		check((it.attack == "tower") == (ago > GloomColossus.AGAIN), "(it doesn't do that again at once: %d ms, %s)" % [ago, it.attack])
	for y: float in [216.0, 296.0]:
		stands.call(Vector2(120, y), false, Vector2(120, 160))
		it.turn_i = GloomColossus.TURNS[0].find("hand")
		it._next(hero)
		check(it.attack == ("stride" if Lesson.far(hero.position, it.position) > GloomColossus.AFAR else "hand"), "whoever is far away has it come nearer first (%d, %s)" % [y, it.attack])
	await does.call("tower", Vector2(120, 262))
	await until(func(): return it.state == "apart", 300)
	check(hero.hp == 1000 - harm.call("tower"), "whom it falls on it hurts more than anything (%d)" % hero.hp)
	for his: Vector2 in [Vector2(-74, 303), Vector2(314, 303), Vector2(314, 62), Vector2(-74, 160)]:
		await does.call("tower", his)
		hero.velocity = Vector2.ZERO
		await until(func(): return it.state == "tips", 300)
		check(GloomColossus.LANDS_IN.grow(1).has_point(it.lies), "the black sun comes down where one can see it (%s)" % it.lies)
		await until(func(): return it.state == "apart", 60)
		await frames(30)
		check(GloomColossus.LIES_IN.grow(1).has_point(it.position), "and lies where he gets at it")

	# Room for One More
	await does.call("round", Vector2(120, 262), true)
	await until(func(): return it.closing(), 60)
	await until(func(): return it.twin.visible, 30)
	check(small.call(Crowd.Small.ROUND).size() == GloomColossus.MANY and it.twin.hole > 0.0 and it.marker.visible and it.marker.radius < 30.0, "they make a round, with him in the middle, (%d, %.1f)" % [small.call(Crowd.Small.ROUND).size(), it.twin.hole])
	var wide := Lesson.far(it.ring_at(0.0), it.middle)
	await frames(50)
	check(Lesson.far(it.ring_at(0.0), it.middle) < wide - 12.0 and hero.hp == 1000, "which gets smaller (%d px, %d px)" % [wide, Lesson.far(it.ring_at(0.0), it.middle)])
	var ring: Array = small.call(Crowd.Small.ROUND)
	ring[0].take_hit(10, hero.position, blow)
	await frames(1)
	check(it.state == "rounds" and small.call(Crowd.Small.ROUND).size() == GloomColossus.MANY - 1, "if one of them is struck the others close up,")
	for s in small.call(Crowd.Small.ROUND):
		if it.state == "rounds":
			s.take_hit(10, hero.position, blow)
	await frames(2)
	check(it.state == "rest" and small.call(Crowd.Small.ROUND).is_empty() and small.call(Crowd.Small.DAZED).size() == GloomColossus.NEEDS - 1 and not it.marker.visible and not it.twin.visible, "until there are too few of them")
	await does.call("round", Vector2(120, 262), true)
	for i in 2:
		await until(func(): return it.again == 1 - i and Game.now() - it.state_at > it._long("rounds") - 60, 300)
		hero.position += Vector2(60 if i == 0 else -60, 0)
		await until(func(): return it.again == 0 if i == 0 else it.state != "rounds", 60)
		if i == 0:
			check(it.state == "rounds" and hero.visible and small.call(Crowd.Small.ROUND).size() == GloomColossus.MANY, "whoever gets out in time isn't in it; but they try once more,")
	check(it.state == "rest" and hero.visible, "and then they let him be")
	await does.call("round", Vector2(120, 262), true)
	await until(func(): return it.state == "holds", 300)
	await frames(2)
	check(it.inside == hero and not hero.visible and it.glow.visible and it.anim == "full", "but there is always room for one more: he is in it,")
	full = it.hp
	hero.hp = 1000
	await frames(20)
	for i in GloomColossus.OUT:
		hero.touch_attack = true
		await frames(3)
	check(full - it.hp == GloomColossus.OUT * roundi(it.max_hp * GloomColossus.HOLD) and it.state == "totters" and it.inside == null and hero.visible and hero.hp == 1000, "and from in there it comes down, too (%d HP)" % (full - it.hp))
	await until(func(): return it.state == "apart", 200)
	check(hero.hp == 1000 and hero.global_position.y > it.from.y, "(and he comes out before it, not behind it)")
	await does.call("round", Vector2(120, 262), true)
	await until(func(): return it.state == "holds", 300)
	await until(func(): return it.state == "spits", 300)
	await until(func(): return it.inside == null, 60)
	check(hero.visible and hero.hp == 1000 - harm.call("round") and hero.sprite.position.y <= 0.0, "if he does nothing it spits him out (%d)" % hero.hp)
	await until(func(): return it.state == "rest", 60)
	await frames(50)
	check(hero.sprite.position.y == 0.0 and hero.is_physics_processing(), "and he is on his feet again")

	# Not a Sound
	await does.call("clap", Vector2(120, 250), true)
	check(it.state == "clap_up" and it.marker.visible and it.marker.holds(hero.position) and it.marker.holds(it.middle + Vector2(180, 0)) and it.marker.holds(it.middle + Vector2(0, 34)) and not it.marker.holds(it.middle + Vector2(0, 41)) and not it.marker.holds(it.middle + Vector2(0, -41)), "from the left and from the right: one gets out towards it, or away from it")
	await until(func(): return it.state == "clapped", 200)
	check(group.call("hand").size() == 2 and hero.hp == 1000, "both its hands are there,")
	await until(func(): return it.struck, 60)
	check(hero.hp == 1000 - harm.call("clap") and things.call(Crowd.Bubble).size() == 1, "it claps, and one hears nothing (%d)" % hero.hp)
	var first_: Vector2 = it.marker.line / Vector2(1, Lesson.FLAT)
	await until(func(): return it.state == "clap_up", 200)
	await frames(2)
	check(it.claps == 0 and it.marker.holds(hero.position) and absf(first_.normalized().dot((it.marker.line / Vector2(1, Lesson.FLAT)).normalized())) < 0.8, "and once more, across the first")
	hero.position = Vector2(-60, 290)
	await until(func(): return it.state == "hand_back", 300)
	await frames(2)
	check(group.call("hand").is_empty() and small.call(Crowd.Small.DAZED).size() + small.call(Crowd.Small.FALLS).size() >= 20, "then both of them fall apart")

	# if Lio is beaten
	await does.call("hand", Vector2(120, 262))
	hero.hp = 1
	await until(func(): return hero.dead, 200)
	await frames(30)
	check(hero.dead and not it.marker.visible, "if he is beaten it stands there")
	hero.dead = false
	hero.play("idle")
	Game.hero_hp = 100

	# how it ends
	stands.call(Vector2(120, 262), true)
	it.hp = 30
	it.take_hit(200, hero.position, blow)
	check(it.hp == GloomColossus.LEAST and it.last and not it.dead, "no blow takes the last of them;")
	full = it.hp
	it.take_hit(200, hero.position, blow)
	check(it.hp == full, "(there is nobody more to lose)")
	it.state = "rest"
	it.state_at = Game.now()
	await until(func(): return it.state == "ends", 60)
	await frames(2)
	check(it.ending and it.hp == 0 and it.anim == "death" and not it.is_in_group("foe") and it.sprite.visible, "it stands up once more, and looks at the sky,")
	await until(func(): return it.field.dawn >= 0, 200)
	await frames(4)
	check(small.call(Crowd.Small.HOLDS).is_empty(), "and they let go of each other,")
	await until(func(): return not it.sprite.visible, 300)
	check(it.lights.all.size() > 50 and [Vector2(-76, 40), Vector2(316, 40), Vector2(-76, 300), Vector2(316, 300)].all(func(p): return it.field.lit(p)), "a thousand lights (%d of them here), and all the fields are gold" % it.lights.all.size())
	await until(func(): return said.call("THAT'S NOT A WAVE."), 300)
	check(it.field.army.visible and said.call("THAT'S NOT A WAVE."), "but on the horizon")
	await until(func(): return said.call("THAT'S EVERYTHING."), 300)
	check(said.call("THAT'S EVERYTHING."), "comes everything")
	check([Vector2(-279, 351), Vector2(519, 351), Vector2(519, 30), Vector2(-279, 30)].all(func(p): return it.field.lit(p)), "and it is light as far as one can see")
	await until(func(): return it.dead, 300)
	await frames(2)
	check(it.dead and level().hud.title == "A thousand lights", "nobody has been beaten")
	await wait_for("overworld.gd", 900)


func herald() -> void:
	# a fight of its own: the army does what the horn says, and every order begins with FALL; who breaks it off has them all fall, and two of ours come: one holds a stretch of the wall, the other fights beside Lio; no blow ends it: he is answered
	Game.return_area = "mae-house"
	Game.go("arena", "start", "herald")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: NightHerald = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "The Night Herald" and it.max_hp == NightHerald.HP, "the Night Herald has a fight of his own")
	hero.max_hp = 1000
	hero.hp = 1000
	var here := it.get_parent()
	var harm := func(move: String) -> int: return roundi(it.damage * float(NightHerald.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var group := func(name_: String) -> Array: return get_tree().get_nodes_in_group(name_).filter(func(n): return not n.is_queued_for_deletion())
	var men := func(does_: int) -> Array: return group.call("soldiers").filter(func(s): return s.does == does_)
	var words := func() -> String: return " ".join(group.call("orders").filter(func(o): return o.does == Rampart.Order.STANDS).map(func(o): return " ".join(o.words.slice(0, o.since.size()))))
	await until(func(): return it.state == "waits", 300)
	await frames(2)
	check(level().blocks.get_children().filter(func(s): return s.shape.size.x <= 32 and s.shape.size.y <= 32).is_empty(), "there are no broken columns on a wall")
	check(it.beyond and it.z_index < 0 and it.z_index > it.wall.z_index and it.z_index < it.wall.z_index + 4 and not it.shadow.visible and not it.is_in_group("foe"), "he hangs behind it, over his army,")
	for what: String in ["THE KEEPER FALLS.", "THE LIGHT FALLS.", "IT ALWAYS FALLS."]:
		await until(func(): return words.call() == what, 100)
		check(words.call() == what, "and says %s" % what)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full, "(nobody strikes him there)")
	await until(func(): return said.call("NOT THIS TIME."), 200)
	check(said.call("NOT THIS TIME.") and it.state == "rest", "so it begins")
	var kinds := {}
	for tex: Texture2D in [it.base_sheet] + it.pages.filter(func(p): return p.resource_path.contains("herald")):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 7):
			for x in range(0, img.get_width(), 7):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of his pictures is half there %s" % [kinds.keys()])
	var his_words := "THE KEEPER FALLS. THE LIGHT FALLS. IT ALWAYS FALLS. SIX RACES... ...TOGETHER?" + " ".join(NightHerald.ORDERS.values().map(func(o): return " ".join(o)))
	check(Array(his_words.replace(" ", "").split("")).all(func(ch): return ch in Rampart.LETTERS), "there is a letter for all that he says")
	var our_words := "NOT THIS TIME. I'M NOT HOLDING IT ALONE. GET USED TO IT." + " ".join(Rampart.THEY_SAY)
	check(Array(our_words.replace(" ", "").split("")).all(func(ch): return ch in Birthday.LETTERS), "and for all that they do")
	check(range(6).all(func(i): return Rampart.PAIRS[i].all(func(who): return not Rampart.who_is(who).is_empty() and "up" in Rampart.who_is(who)["dirs"]) and Rampart.who_is(Rampart.PAIRS[i][0])["anims"].has("attack") and Rampart.who_is(Rampart.PAIRS[i][0])["anims"].has("hurt"))
		and Rampart.GREAT.all(func(g): return not Rampart.who_is(g[0]).is_empty()), "(everybody who comes is there)")
	check(Rampart.gaps_of(0).size() + Rampart.gaps_of(5).size() == 8 and range(6).all(func(i): return Rampart.gaps_of(i).all(func(x): return Rampart.stretch_at(x) == i)) and Rampart.gaps_of(0).min() < Stage.LEFT + 32 and Rampart.gaps_of(5).max() > Stage.RIGHT - 32, "the wall has a gap for a ladder all along, from one edge of the screen to the other")

	var stands := func(his: Vector2, second := false, at := Vector2(120, 156)) -> void:       # as at the beginning of a move
		it._off()
		for g: String in ["soldiers", "ladders", "orders", "sound", "rain", "waves", "spears", "shards", "gates", "night", "brands"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		it.gate = null
		it.crosses = false
		it.out = false
		it._is_beyond(false)
		it.sprite.position.y = 0.0
		it.position = at
		it.hp = it.max_hp / 2 - 40 if second else it.max_hp
		it.told["half"] = true
		it.turn_i = 0
		it.broken_i = 5
		it._rest(1000000)
		it.add_to_group("foe")
		hero.set_physics_process(true)
		hero.visible = true
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.toss_from = -Hero.TOSS_MS
		hero.sprite.position.y = 0.0
		hero.kb_px = 0
		hero.hp = 1000
		it._face((his - at) / Vector2(1, Lesson.FLAT))
		it.dir = it.aim
	var alone := func() -> void:                                                              # nobody holds anything
		for p in group.call("pairs"):
			for f in [p.holds, p.fights]:
				if is_instance_valid(f):
					f.remove_from_group("fighters")
					f.queue_free()
			p.queue_free()
		it.pairs.clear()
		it.held.fill(false)
		it.wall.rose.fill(-1)
		for g in it.wall.great:
			g.visible = false
	var does := func(move: String, his: Vector2, second := false, out_ := false, at := Vector2(120, 156)) -> void:
		stands.call(his, second, at)
		await frames(1)
		it.attack = move
		it.out = out_
		it._begins(hero)
		check(it.state != "rest", "(%s%s)" % [move, " from beyond" if out_ else ""])
	var rank := func(p: Vector2) -> Rampart.Soldier:                                          # one of them, over the wall
		var s := Rampart.Soldier.climbs(it, p.x, p, 0)
		s.position = p
		s._does(Rampart.Soldier.STANDS)
		return s
	var inked := func(p: Vector2, r := 2) -> bool:                                            # something of him is drawn there
		var at := (p - it.position - it.sprite.position - it.sprite.offset).round()
		var frame_ := Vector2(it.sprite.frame % it.sprite.hframes, it.sprite.frame / it.sprite.hframes) * it.cell
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				if Rect2(0, 0, it.cell, it.cell).has_point(at + Vector2(x, y)) and it.sprite.texture.get_image().get_pixelv(Vector2i(frame_ + at) + Vector2i(x, y)).a > 0.5:
					return true
		return false

	# his horn
	for d in 8:
		stands.call(Vector2(120, 156) + Lesson.toward(d * PI / 4.0) * 60.0)
		await frames(3)
		var lip: Vector2 = it.bell()
		check(it.dir == d and inked.call(lip) and lip.y < it.position.y - 50.0, "seen from there (%d) the cock's beak is where it is drawn" % d)

	# Fall In, from beyond the wall
	await does.call("in", Vector2(120, 250), false, true)
	var highest := 0.0
	for i in 100:
		await frames(1)
		highest = maxf(highest, -it.sprite.position.y)
		if it.state != "glides":
			break
	check(it.beyond and highest > 80.0 and not it.is_in_group("foe") and it.position.y == NightHerald.BEYOND and it.sprite.position.y == 0.0 and it.z_index < 0, "he flies over the wall (%d px high)" % highest)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full, "where no blow reaches him,")
	await until(func(): return words.call() == "FALL", 60)
	check(words.call() == "FALL" and group.call("sound").is_empty() and it.wall.host.heard.max() > Game.now() - 60, "and blows for them: FALL,")
	await until(func(): return words.call() == "FALL IN", 90)
	check(words.call() == "FALL IN" and group.call("soldiers").is_empty(), "IN,")
	await until(func(): return it.state == "heard", 90)
	await frames(1)
	var ladders: Array = group.call("ladders")
	check(ladders.size() == NightHerald.LADDERS[0] and ladders.all(func(x): return absf(x.position.x - it.position.x) > 25.0 and ladders.all(func(y): return x == y or absf(x.position.x - y.position.x) > 39.0)), "and there are %d ladders, none of them where he hangs," % ladders.size())
	check(group.call("soldiers").size() == NightHerald.LADDERS[0] * NightHerald.CLIMB[0], "with %d of them on each (%d)" % [NightHerald.CLIMB[0], group.call("soldiers").size()])
	check(ladders.all(func(x): return x.nearest(Vector2(x.position.x + 30, 120)).y < 98.0 and x.is_in_group("foe")), "Lio can reach them over the parapet")
	await until(func(): return it.state == "rest", 90)
	it._rest(1000000)
	await until(func(): return men.call(Rampart.Soldier.RUNS).size() >= 6, 200)
	var on_it: int = ladders[0].men.filter(func(s): return is_instance_valid(s) and s.does in [Rampart.Soldier.WAITS, Rampart.Soldier.CLIMBS]).size()
	ladders[0].take_hit(10, hero.position, blow)
	await frames(2)
	var many: int = 24 - on_it
	check(on_it > 0 and group.call("soldiers").size() == many and ladders[0].does == Rampart.Ladder.GOES, "pushed off, it takes with it whoever is still on it (%d)" % on_it)
	await until(func(): return men.call(Rampart.Soldier.STANDS).size() == many, 400)
	check(men.call(Rampart.Soldier.STANDS).size() == many and men.call(Rampart.Soldier.STANDS).all(func(s): return s.position == s.spot and ladders.any(func(l): return not is_instance_valid(l) or absf(l.position.x - s.spot.x) < 8.0)), "the others stand in files,")
	hero.position = men.call(Rampart.Soldier.STANDS)[0].position + Vector2(12, 4)
	await frames(90)
	check(hero.hp == 1000 and men.call(Rampart.Soldier.STANDS).size() == many, "and do nothing without an order")
	men.call(Rampart.Soldier.STANDS)[0].take_hit(10, hero.position, blow)
	await frames(1)
	check(men.call(Rampart.Soldier.FALLEN).size() == 1, "one blow fells one,")
	await frames(70)
	check(group.call("soldiers").size() == many - 1, "and he is ink again")
	it.attack = "him"
	it.out = false
	it._begins(hero)
	await until(func(): return it.state == "breath", 100)
	check(not it.beyond and it.is_in_group("foe") and it.shadow.visible and it.z_index == 0 and NightHerald.ROOM.grow(1).has_point(it.position), "for his next one he comes over it, to them,")

	# broken off
	full = it.hp
	it.take_hit(20, hero.position, blow)
	check(it.state == "breath" and full - it.hp == 20, "(as long as he only takes breath there is nothing to break off)")
	hero.position = Vector2(-150, 290)
	await until(func(): return it.state == "words", 60)
	await frames(6)
	var x_ := it.position.x
	full = it.hp
	it.broken_i = 0
	it.take_hit(20, Vector2(120, 200), blow)
	check(it.state == "broken" and full - it.hp == 20 + roundi(it.max_hp * NightHerald.BROKEN), "struck as he blows, he breaks off, and it costs him something (%d)" % (full - it.hp))
	var lies: Rampart.Order = group.call("orders")[-1]
	check(lies.does == Rampart.Order.FALLS and lies.since.size() == 1, "all that they have heard is FALL,")
	await frames(48)
	var behind_: int = it.wall.host.falls()
	await until(func(): return men.call(Rampart.Soldier.STANDS).is_empty(), 25)                # (the sound takes a moment to the far end of the wall)
	check(behind_ >= 12 and men.call(Rampart.Soldier.STANDS).is_empty(), "and they do: those behind the wall (%d) and those on it (%s)" % [behind_, group.call("soldiers").map(func(s): return s.does)])
	check(it.held.count(true) == 2 and group.call("pairs").size() == 2 and range(6).all(func(i): return it.held[i] == (absf(Rampart.x_of(i) - x_) <= 81.0 and it.held[i])), "and the first time two and two come, to the stretches nearest to him")
	await until(func(): return it.state == "reel", 60)
	full = it.hp
	it.take_hit(20, Vector2(120, 200), blow)
	check(full - it.hp == roundi(20 * NightHerald.OPEN["reel"]) and full - it.hp > 20, "he reels, and a blow does more")
	var since: int = it.open_until
	var with_him: Rampart.Fighter = it.pairs[0].fights
	with_him.position = it.position + Vector2(34, 14)
	full = it.hp
	await until(func(): return it.hp < full, 200)
	check(it.hp < full and it.state == "reel" and with_him.prey == it, "and whoever fights at Lio's side goes for him as long as he does (%d)" % (full - it.hp))
	await until(func(): return it.pairs.all(func(p): return p.up >= 0), 300)
	var i_: int = it.pairs[0].stretch if it.pairs[0].up > it.pairs[1].up else it.pairs[1].stretch
	check(it.pairs.all(func(p): return p.up >= 0 and p.holds.position.y == Rampart.POST and absf(p.holds.position.x - Rampart.x_of(p.stretch)) < 1.0) and group.call("words").any(func(w): return w.text in Rampart.THEY_SAY), "the others are up there, one on each of the two, and say something: %s" % Rampart.THEY_SAY[i_])
	await frames(2)
	check(it.pairs.all(func(p): return p.fire.visible and p.flag.visible), "with a fire and a flag")
	hero.position = Vector2(70, 240)
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return it.state == "glides", 300)
	check(absi(Game.now() - since) < 40 and it.attack == "back", "(he reels for as long as he should)")
	alone.call()

	# Fall Back
	for how: String in ["stands", "goes behind him"]:
		stands.call(Vector2(70, 240) if how == "stands" else Vector2(200, 150), how != "stands")
		it._falls_back(hero)
		await until(func(): return it.state == "back_windup", 200)
		await frames(2)
		var wound := Game.now()
		check(words.call() == "FALL" and it.position.y <= hero.position.y + 7.0 and it.marker.visible and it.marker.holds(hero.position), "then he goes for Lio, wherever he is, and winds up with his horn: FALL,")
		var stood_at := hero.position
		hero.position = it.position * 2.0 - hero.position
		await frames(2)
		check(it.marker.holds(hero.position) and it.way.dot(hero.position - it.position) > 0.0, "(round him Lio can't get: it goes with him)")
		hero.position = stood_at
		await frames(2)
		var in_it := range(-9, 10).filter(func(a): return it.marker.holds(it.position + it.way.rotated(a * PI / 9.0) * 90.0 * Vector2(1, Lesson.FLAT)))
		check(in_it.size() == 9 and in_it.min() == -4 and in_it.max() == 4, "it will go more than half the way round him, 104 px out (%s)" % [in_it])
		var by: Rampart.Soldier = rank.call(it.position + it.way.rotated(0.6) * 88.0 * Vector2(1, Lesson.FLAT))
		if how != "stands":
			await until(func(): return Game.now() - it.state_at > it._long("back_windup") * 0.7, 100)
			hero.position = it.position - it.way * 30.0 * Vector2(1, Lesson.FLAT)
		var was_at := hero.position
		await until(func(): return it.struck, 100)
		await frames(1)
		check(words.call() == "FALL BACK" and Game.now() - wound > 500 and by.does == Rampart.Soldier.FALLEN, "BACK. It bowls over his own men, too,")
		check(hero.hp == (1000 - harm.call("back") if how == "stands" else 1000), "and Lio, who %s: %d" % [how, hero.hp])
		await frames(20)
		check((hero.position.distance_to(was_at) > 20.0) == (how == "stands"), "(it throws him back: %d px)" % hero.position.distance_to(was_at))
		hero.safe_until = never
		await until(func(): return it.state == "again_windup", 60)
		await frames(3)
		var after := it.state == "again_windup" and it.marker.visible and it.marker.landed_at < 0
		var came_at := it.at_
		await until(func(): return it.state == "back" and it.struck, 100)
		check(after and it.again == 1 and it.position == came_at and Lesson.far(it.position, hero.position) < NightHerald.SWINGS, "and back again it comes, after him")
		await until(func(): return it.state in ["rest", "round_windup"], 200)
		check((it.state == "round_windup") == (how != "stands"), "%s" % ("that is all in the first half," if how == "stands" else "and in the second once more,"))
		if how != "stands":
			await until(func(): return it.state == "round", 100)
			await until(func(): return it.eighth == 3, 60)
			await frames(1)
			var left := range(16).filter(func(a): return it.marker.holds(it.at_ + Vector2.from_angle((a + 0.5) * TAU / 16.0) * 70.0 * Vector2(1, Lesson.FLAT))).size()
			check(left == 10, "all round: red is only what it hasn't passed yet (%d of 16)" % left)
			hero.safe_until = 0
			hero.hp = 1000
			hero.position = it.at_ + Vector2(0, 60) * Vector2(1, Lesson.FLAT) if it.eighth < 3 else it.at_ + Vector2.from_angle(deg_to_rad(202.5 - 45.0 * 5.5)) * 60.0 * Vector2(1, Lesson.FLAT)
			await until(func(): return it.eighth == 8, 60)
			check(hero.hp == 1000 - harm.call("round"), "and there it hurts (%d)" % hero.hp)
			await until(func(): return it.state == "rest", 200)
		check(it.state == "rest" and NightHerald.ROOM.grow(1).has_point(it.position) and absf(it.position.x - hero.position.x) > 50.0, "then he goes away")
	await does.call("in", Vector2(120, 270))
	await until(func(): return it.state == "words", 200)
	await until(func(): return it.word_i == 1, 100)
	it._fall_in()
	await frames(4)
	check(group.call("ladders").size() == NightHerald.LADDERS[0], "(ladders)")
	it.take_hit(20, Vector2(120, 200), blow)
	check(absi(it.open_until - Game.now() - int(NightHerald.OWN["broken"][0]) - int(NightHerald.REELS[1])) < 20 and NightHerald.REELS[1] < NightHerald.REELS[0], "whoever strikes later has less time then")
	await frames(1)
	check(group.call("ladders").all(func(x): return x.does == Rampart.Ladder.GOES) and group.call("soldiers").is_empty(), "and the ladders go, too, with those who are on them")
	alone.call()

	# the ring
	for how: String in ["stands", "steps", "stands behind somebody"]:
		await does.call("rain", Vector2(120, 270))
		await until(func(): return it.state == "words", 200)
		var off := Vector2(44, 0) * (1.0 if it.position.x < 120.0 else -1.0)
		hero.position = it.position + off
		var was_ := hero.position
		if how == "stands behind somebody":
			it._come(0)
			await frames(1)
			it.pairs[0].fights.set_physics_process(false)
			it.pairs[0].fights.position = it.position + off * 0.6
		await frames(1)
		var ring: Rampart.Sound = group.call("sound")[0]
		if how == "steps":
			await until_gone(ring, func(o_): return o_.radius() > 33.0, 60)
			hero.touch_move = (it.position - hero.position).normalized()
			hero.touch_step = true
			await frames(1)
			hero.touch_step = false
			await frames(16)
		else:
			await until_gone(ring, func(o_): return o_.radius() > 74.0, 100)
		hero.touch_move = Vector2.ZERO
		if how == "stands":
			check(hero.hp == 1000 - harm.call("ring") and hero.position.distance_to(it.position) > was_.distance_to(it.position) + 10.0, "a word runs over the floor, and throws back whoever stands in its way (%d HP, %d px)" % [1000 - hero.hp, hero.position.distance_to(was_)])
			check(is_instance_valid(ring) and ring.past, "(once)")
		elif how == "steps":
			check(hero.hp == 1000 and hero.position.distance_to(it.position) < 30.0, "with a step he goes through it")
		else:
			check(hero.hp == 1000 and hero.position == was_ and is_instance_valid(ring) and ring.quiet.size() == 1, "and it breaks at whoever fights beside him: behind that one it is quiet")
	alone.call()

	# those who hold the wall
	await does.call("in", Vector2(120, 270))
	await until(func(): return it.state == "heard", 400)
	await frames(1)
	it._rest(1000000)
	var l_: Rampart.Ladder = group.call("ladders")[0]
	it._come(l_.stretch)
	await until(func(): return it.pairs[0].up >= 0, 300)
	await frames(2)
	check(not is_instance_valid(l_) or l_.does == Rampart.Ladder.GOES, "where two of ours are there is no ladder,")
	var where := {}
	for n in 12:
		for x in group.call("ladders") + group.call("soldiers"):
			x.remove_from_group("ladders")
			x.remove_from_group("soldiers")
			x.queue_free()
		it._fall_in()
		for x in group.call("ladders"):
			where[x.stretch] = true
	check(where.size() == 5 and not where.has(it.pairs[0].stretch), "and never again (%s, not %d)" % [where.keys(), it.pairs[0].stretch])
	for x in group.call("ladders") + group.call("soldiers"):
		x.remove_from_group("ladders")
		x.remove_from_group("soldiers")
		x.queue_free()
	it.wall.host.fell.fill(-100000)
	await until(func(): return not group.call("brands").is_empty(), 200)
	var brand: Rampart.Brand = group.call("brands")[0]
	await until_gone(brand, func(o_): return o_.burns >= 0, 100)
	await frames(8)
	check(is_instance_valid(brand) and brand.position.y < Rampart.SILL and it.wall.host.falls() >= 1 and it.wall.host.falls() <= 5, "from there burning brands fly over the wall, and those who stand where one comes down fall (%d)" % it.wall.host.falls())
	var f_: Rampart.Fighter = it.pairs[0].fights
	var three := [Vector2(40, 200), Vector2(74, 214), Vector2(108, 200)]
	for p: Vector2 in three:
		rank.call(p)
	f_.position = Vector2(20, 180)
	hero.position = Vector2(300, 280)
	await until(func(): return men.call(Rampart.Soldier.STANDS).is_empty(), 500)
	check(men.call(Rampart.Soldier.STANDS).is_empty() and hero.hp == 1000, "the other one fells whoever stands in rank, one after another,")
	it._fall_in()
	var there_: Array = group.call("ladders")
	f_.position = there_[0].nearest(f_.position) + Vector2(10, 12)
	await until(func(): return there_.any(func(l): return not is_instance_valid(l) or l.dead and l.does == Rampart.Ladder.GOES and Game.now() - l.since < 200), 60)
	check(there_.any(func(l): return not is_instance_valid(l) or l.does == Rampart.Ladder.GOES), "and pushes ladders off")
	stands.call(Vector2(120, 270))
	await frames(2)
	f_.position = Vector2(200, 210)
	f_._does(Rampart.Fighter.RUNS)
	it.strikes("back", func(p: Vector2) -> bool: return p.distance_to(f_.position) < 4.0, f_.position + Vector2(-20, 0))
	check(f_.does == Rampart.Fighter.THROWN and hero.hp == 1000, "what strikes him only throws him back,")
	await until(func(): return f_.does != Rampart.Fighter.THROWN, 60)
	check(f_.position.x > 222.0, "(%d px)" % (f_.position.x - 200.0))
	var red := Rampart.Reds.new()
	here.add_child(red)
	red.lies([f_.position, f_.position + Vector2(20, 8)], 26.0)
	await until(func(): return not red.holds(f_.position), 60)
	check(not red.holds(f_.position), "and he gets out of the way of what comes down")
	red.queue_free()
	alone.call()
	await frames(2)
	for n in [2, 1]:
		it._come(n)
	await until(func(): return it.pairs.all(func(p): return p.up >= 0), 300)
	await frames(2)
	check(it.wall.rose[1] >= 0 and it.wall.rose.count(-1) == 3, "behind two of them somebody great looks over the wall: %s," % Rampart.GREAT[1][0])
	await frames(60)
	check(it.wall.great[1].visible and absf(it.wall.great[1].position.y - Rampart.GREAT[1][2]) <= 2.0 and not it.wall.great[0].visible, "(and she stays)")
	it.wall.host.fell.fill(-100000)
	await until(func(): return it.wall.treads[1] - Game.now() > 2900, 300)
	await frames(6)
	check(it.wall.host.falls() >= 3, "and treads about among them (%d)" % it.wall.host.falls())

	# Fall Like Rain
	await does.call("rain", Vector2(120, 270), false, true)
	await until(func(): return it.state == "heard", 400)
	await frames(1)
	for p in it.pairs:                                                                        # (those two look on)
		p.fights.set_physics_process(false)
		p.fights.position = Vector2(60, 330)
	var rain: Rampart.Rain = group.call("rain")[0]
	var first: Array = rain.squares(0)
	var next_: Array = rain.squares(1)
	await until(func(): return it.state == "rest", 60)
	check(it.beyond and it.state_at - Game.now() > NightHerald.LOOKS_ON["rain"] - 60, "and from out there he watches them do it")
	it._rest(1000000)
	check(first.size() == 15 and next_.size() == 15 and first.all(func(p): return not next_.has(p)) and first.all(func(p): return not it.held[Rampart.stretch_at(p.x)]), "arrows, on every other square; then on the others; and none behind those who hold the wall")
	check(first.map(func(p): return p.x).min() + next_.map(func(p): return p.x).min() < -230.0 and first.map(func(p): return p.x).max() > 300.0, "(from one edge of the screen to the other)")
	var sq: Vector2 = first.filter(func(p): return p.x == Rampart.x_of(4))[0]
	hero.position = sq
	var s_: Rampart.Soldier = rank.call(first.filter(func(p): return p.x == Rampart.x_of(5))[0])
	await until(func(): return rain.hit.size() == 1, 100)
	check(hero.hp == 1000 - harm.call("rain") and s_.does == Rampart.Soldier.FALLEN, "whoever stands there feels it (%d), and so does one of theirs" % hero.hp)
	check(Game.now() - rain.born >= NightHerald.VOLLEYS[0][1], "(and has seen it for long enough)")
	hero.hp = 1000
	hero.safe_until = 0
	hero.position = sq                                                                        # (the next time that is a place where one is safe)
	hero.kb_px = 0
	await until_gone(rain, func(o_): return o_.hit.size() == 2, 100)
	check(hero.hp == 1000, "there he is safe the next time")
	check(it.beyond and it.position.y == NightHerald.OVERLOOKS, "(and by now he has come up out there, and looks over the parapet: %d)" % it.position.y)
	hero.position = Vector2(Rampart.x_of(2), 200)
	hero.safe_until = 0
	await until(func(): return group.call("rain").is_empty(), 400)
	check(hero.hp == 1000 and rain == null or not is_instance_valid(rain), "and behind his friends for as long as it lasts")
	check(hero.hp == 1000, "(%d)" % hero.hp)
	alone.call()

	# Fall To
	stands.call(Vector2(120, 210))
	check(it._can("to") == "in" and it._can("in") == "in", "when nobody stands there he tells nobody to fall to: they are to fall in first")
	await does.call("to", Vector2(120, 210), false, false, Vector2(-60, 150))
	for x: float in [60.0, 100.0, 140.0, 180.0, 220.0]:
		for p: Vector2 in Rampart.file(x):
			rank.call(p)
	check(it._can("to") == "to" and it.men().size() == 25, "(25 of them)")
	await until(func(): return not group.call("spears").is_empty(), 400)
	var sp: Rampart.Spears = group.call("spears")[0]
	await frames(1)
	var told_ := sp.men.size()
	check(told_ >= 15 and sp.red.at.size() == told_ and sp.men.all(func(s): return s.does == Rampart.Soldier.STEPS and s.from.distance_to(s.to) <= 18.5), "FALL TO: all who stand in rank take a step towards him, all at once (%d)," % told_)
	var safe := range(16 * 5).map(func(n): return hero.position + Vector2.from_angle(n * PI / 8.0) * (n / 16) * 11.0).filter(func(p): return not sp.red.holds(p))
	check(not safe.is_empty(), "one sees how far their spears will go round, and there is always a place near him where none does (%d of 80)" % safe.size())
	var gone_: Rampart.Soldier = sp.men[0]
	gone_.take_hit(10, hero.position, blow)
	check(sp.red.at.size() == told_ - 1 and sp.men.size() == told_ - 1, "whoever is felled takes his ring with him,")
	hero.position = sp.red.at[3]
	hero.safe_until = 0
	hero.kb_px = 0
	await until(func(): return sp.swings, 100)
	check(hero.hp == 1000 - harm.call("spear") and men.call(Rampart.Soldier.SWINGS).size() == told_ - 1, "then they swing them: %d" % hero.hp)
	hero.hp = 1000
	await until_gone(sp, func(o_): return not o_.swings, 60)
	check(is_instance_valid(sp) and sp.times == 0 and not sp.red.at.is_empty(), "and once more")
	await until_gone(sp, func(o_): return o_.red.landed_at < 0, 60)
	hero.position = Vector2(-180, 290)
	hero.hp = 1000
	await until(func(): return group.call("spears").is_empty(), 200)
	await frames(30)
	check(hero.hp == 1000 and men.call(Rampart.Soldier.STANDS).size() + men.call(Rampart.Soldier.RUNS).size() >= 20, "then they stand in their files again (%d)" % men.call(Rampart.Soldier.STANDS).size())
	stands.call(Vector2(120, 210))

	# Fall On Him
	await does.call("him", Vector2(120, 220))
	var near_ := [Vector2(40, 230), Vector2(200, 240), Vector2(60, 180)]
	for p: Vector2 in near_:
		rank.call(p)
	await until(func(): return not group.call("waves").is_empty(), 400)
	var wave_: Rampart.Wave = group.call("waves")[0]
	check(it.due.size() == NightHerald.WAVES[0][0] - 1 and wave_.spots.size() == 8 and wave_.spots[0].distance_to(hero.position) < 2.0 and wave_.spots.slice(1).all(func(p): return absf(Lesson.far(p, hero.position) - Rampart.Wave.ROUND) < 1.0), "ON HIM: eight of them at once, one on Lio and seven all round him,")
	check(wave_.red.holds(hero.position) and range(16).all(func(a): return not wave_.red.holds(hero.position + Lesson.toward(a * TAU / 16.0) * 33.0)), "and between him and them there is room for one")
	await until_gone(wave_, func(o_): return o_.red.landed_at >= 0, 100)
	check(hero.hp == 1000 - harm.call("leap") and group.call("soldiers").filter(func(s): return s.does == Rampart.Soldier.LEAPS and s.long == 0).is_empty(), "they all come down in the same moment (%d)" % hero.hp)
	await frames(2)
	check(men.call(Rampart.Soldier.FALLEN).size() >= 8, "on their faces (%d);" % men.call(Rampart.Soldier.FALLEN).size())
	check(near_.any(func(p): return not men.call(Rampart.Soldier.STANDS).any(func(s): return s.position == p)), "whoever stood in rank near there has leapt, and the others have come over the wall,")
	var waves_ := {wave_.lands: 8}
	hero.safe_until = never
	for n in 200:
		await frames(1)
		for w in group.call("waves"):
			waves_[w.lands] = w.spots.size()
	check(waves_.size() == NightHerald.WAVES[0][0] and waves_.values().all(func(n): return n == 8), "and again, and again (%s)" % [waves_])
	stands.call(Vector2(-186, 292))
	it._on_him([1, 800, 0])
	await until(func(): return not group.call("waves").is_empty(), 20)
	check(group.call("waves")[0].spots.size() == 8 and group.call("waves")[0].spots.all(func(p): return Rampart.ON.grow(1).has_point(p)), "in a corner of the wall as many come down, further in %s" % [group.call("waves")[0].spots])

	# The Keeper Falls
	for how: String in ["in the hole", "beside it", "steps"]:
		await does.call("keeper", Vector2(120, 262), false, false, Vector2(120, 190))
		await frames(2)
		check(it.state == "level" and it.marker.visible, "he levels his horn at him")
		var s: Rampart.Soldier = rank.call(Vector2(142, 226))
		await until(func(): return it.state == "blasts", 200)
		await frames(1)
		var wave: Rampart.Sound = group.call("sound")[0]
		var hole := wave.way.rotated(wave.gap)
		check(wave.loud and wave.half_gap > 0.0 and absf(rad_to_deg(wave.way.angle_to(Vector2(0, 1)))) < 3.0 and absf(rad_to_deg(wave.gap)) > rad_to_deg(wave.half_gap), "it has a hole, and that isn't where he stands")
		var far: float = Lesson.far(hero.position, it.position)
		if how == "in the hole":
			hero.position = it.position + hole * far * Vector2(1, Lesson.FLAT)
		if how == "steps":
			await until_gone(wave, func(o_): return o_.radius() > far - 8.0, 200)
			hero.touch_move = Vector2(0, -1)
			hero.touch_step = true
			await frames(1)
			hero.touch_step = false
		await until_gone(wave, func(o_): return o_.radius() > far + 12.0, 200)
		hero.touch_move = Vector2.ZERO
		check(hero.hp == (1000 - harm.call("wave") if how == "beside it" else 1000), "%s: %d" % [how, hero.hp])
		if how == "beside it":
			check(not is_instance_valid(s) or s.does == Rampart.Soldier.FALLEN, "it bowls over his own men, too")
	hero.position = Vector2(120, 262)
	hero.safe_until = never
	var sides := []
	var blast := {}
	for n in 300:
		await frames(1)
		for w in group.call("sound").filter(func(s): return s.move == "wave"):
			blast[w.born] = signf(w.gap)
		if it.state == "spent":
			break
	sides = blast.values()
	check(it.word_i == NightHerald.BLASTS[0] - 1 and sides.size() >= 4 and range(1, sides.size()).all(func(n): return sides[n] == -sides[n - 1]), "one after another, now left of him, now right (%s)" % [sides])
	await frames(2)
	check(words.call() == "" and it.OPEN["spent"] > 1.0, "and he has no breath left")

	# The Gate Falls
	await does.call("gate", Vector2(120, 240))
	await until(func(): return it.state == "hand_up", 100)
	await frames(1)
	check(it.marker.visible and range(Stage.LEFT + 6, Stage.RIGHT, 30).all(func(x): return it.marker.holds(Vector2(x, 240))) and not it.marker.holds(Vector2(120, 240 + NightHerald.TEETH + 2)) and words.call() == "THE GATE", "one sees where its teeth will come down: over him, and from one edge of the wall to the other,")
	await until(func(): return it.state == "hand_down", 100)
	hero.position = Vector2(120, it.marker.position.y + 2.0)
	await until(func(): return not group.call("gates").is_empty() and group.call("gates")[0].fell >= 0, 60)
	check(hero.hp == 1000 - harm.call("gate"), "under them it hurts (%d)" % hero.hp)
	await until(func(): return it.state == "hand_again", 60)
	await frames(3)
	check(it.state == "hand_again" and it.marker.position.y == NightHerald.GATE_AT and it.marker.landed_at < 0, "and again, the last time across the middle,")
	hero.position = Vector2(120, NightHerald.GATE_AT + 6)
	hero.safe_until = never
	await until(func(): return it.shut(), 200)
	check(it.shut() and hero.position.y >= NightHerald.GATE_AT + 8.0 and group.call("gates").size() == 1, "and one is on one side of it or the other")
	await until(func(): return it.state == "breath", 60)
	check(it.state == "breath" and (it.attack == NightHerald.BEHIND[(it.behind_i - 1) % 3] or it.attack == "him"), "whoever is outside hears a whole order: %s," % it.attack)
	hero.touch_move = Vector2(0, -1)
	await frames(60)
	check(hero.position.y > NightHerald.GATE_AT - 1.0, "for nobody gets through it (%d)" % hero.position.y)
	hero.touch_move = Vector2.ZERO
	await until(func(): return it.state == "rest", 500)
	await until(func(): return group.call("gates").is_empty(), 100)
	check(group.call("gates").is_empty(), "then it lifts")
	await does.call("gate", Vector2(120, 250))
	hero.safe_until = never
	await until(func(): return it.state == "hand_down" and it.again == 1, 300)
	hero.position = Vector2(120, 130)
	await until(func(): return it.state == "shut_in", 100)
	full = it.hp
	it.take_hit(20, hero.position, blow)
	check(it.state == "shut_in" and full - it.hp == roundi(20 * NightHerald.OPEN["shut_in"]) and full - it.hp > 20, "and whoever is in there with him has him to himself")
	var shut := Game.now()
	await until(func(): return it.state != "shut_in", 300)
	check(Game.now() - shut > NightHerald.OWN["shut_in"][0] - 120 and group.call("gates")[0].goes >= 0, "until he takes off, and it lifts")

	# Night Falls
	stands.call(Vector2(120, 230), true)
	it.told.erase("half")
	it.turn_i = 4
	it._next(hero)
	check(it.attack == "night" and it.state in ["night_up", "glides"], "the second half begins with the night:")
	await until(func(): return it.state == "night_up", 100)
	await frames(8)
	hero.position = Vector2(80, 240)
	await frames(3)
	check(it.marker.position.distance_to(hero.position) < 3.0, "it is over him wherever he goes,")
	await until(func(): return Game.now() - it.state_at > it._long("night_up") - 480, 100)
	var stays: Vector2 = it.marker.position
	hero.position = Vector2(220, 130)
	await until(func(): return it.state == "night_down", 100)
	check(it.marker.position == stays, "then not any more,")
	var pieces := {}
	for n in 400:
		await frames(1)
		for q in group.call("night"):
			pieces[q.position] = true
		if it.state == "night_again" and Game.now() - it.state_at > 110 and it.marker.position.distance_to(hero.position) < 40.0:
			hero.position.x = 220.0 if hero.position.x < 120.0 else 20.0                     # (he is always gone again)
			await until(func(): return it.state != "night_again", 60)
		if it.state == "rest":
			break
	check(pieces.size() == NightHerald.PIECES, "three pieces of it come down (%s)" % [pieces.keys()])
	await until(func(): return group.call("night").is_empty(), 200)
	check(it.inside == null and hero.visible and hero.hp == 1000 and group.call("night").is_empty(), "and whoever is out from under them sees them go again")
	await does.call("night", Vector2(120, 230), true)
	await until(func(): return it.state == "night_down", 200)
	var gone: Rampart.Soldier = rank.call(hero.position + Vector2(20, 6))
	await until(func(): return it.inside != null, 100)
	await frames(1)
	check(it.inside == hero and not hero.visible and it.bump.visible and it.bump.position == hero.position.round() and not is_instance_valid(gone), "it comes down on him, and on one of theirs: he is a bump under it,")
	var was := hero.position
	hero.touch_move = Vector2(1, 0)
	await frames(30)
	check(hero.position.x - was.x > 10.0 and hero.position.x - was.x < 24.0, "and goes slowly there (%d px in half a second)" % (hero.position.x - was.x))
	hero.touch_move = Vector2(0, 1)
	hero.safe_until = never
	await frames(100)
	check(it.inside == hero and it.night.holds(hero.position), "not out of it,")
	hero.touch_move = Vector2.ZERO
	var over_him: Rampart.Night = it.night
	for n in NightHerald.CUTS:
		check(it.inside == hero, "(%d)" % n)
		hero.touch_attack = true
		await frames(3)
	check(it.inside == null and hero.visible and hero.is_physics_processing() and over_him.does == Rampart.Night.OPENS, "but it is thin: three blows, and he is out")
	await does.call("night", Vector2(120, 230), true)
	await until(func(): return it.inside != null, 200)
	hero.hp = 1000
	var dark := Game.now()
	await until(func(): return it.inside == null, 400)
	check(1000 - hero.hp == harm.call("leap") and Game.now() - dark < NightHerald.COVERED + 100, "they leap at the bump, too; and it doesn't last (%d HP, %d ms)" % [1000 - hero.hp, Game.now() - dark])

	# in turn
	for half_ in 2:
		stands.call(Vector2(120, 250), half_ == 1)
		var came := []
		var outs := []
		for n in NightHerald.TURNS[half_].size():
			it._next(hero)
			came.append(it.attack)
			outs.append(it.out)
			it._rest(1000000)
		check(came == NightHerald.TURNS[half_].map(func(m): return m.trim_suffix("!").replace("to", "in")) and range(came.size()).all(func(n): return it.TURNS[half_][n].ends_with("!") or not it.TURNS[half_][n].trim_suffix("!") in ["in", "to", "rain", "him"] or outs[n] == false), "his moves in turn: %s" % [came])
	for x in [0, 1, 2, 4, 5]:
		it.held[x] = true
	it.out = true
	check(range(20).all(func(n): return Rampart.stretch_at(it._place_to_call(hero).x) == 3), "beyond the wall he hangs where nobody holds it")
	it.held.fill(false)
	var spots := {}
	for his: Vector2 in [Vector2(-180, 280), Vector2(120, 280), Vector2(420, 280), Vector2(120, 110)]:
		stands.call(his)
		it.out = false
		for n in 20:
			var p: Vector2 = it._place_to_call(hero)
			spots[absf(p.x - his.x) > 40.0 and absf(p.x - his.x) < 200.0] = true
	check(spots.keys() == [true], "on this side of it he keeps away from Lio, but not far")

	# all six
	alone.call()
	stands.call(Vector2(120, 270))
	for n in 6:
		it._come(n)
	await until(func(): return it.pairs.all(func(p): return p.up >= 0), 400)
	await frames(70)
	check(it.wall.great.all(func(g): return g.visible) and it.all_held() and group.call("fighters").size() == 6, "when all six stretches are held, and six fight beside him,")
	check(range(20).all(func(n): return not it._can("in") in ["in", "to"]), "(they can't fall in any more)")
	it.turn_i = NightHerald.TURNS[0].find("rain!")
	it._next(hero)
	check(it.attack == "rain" and not it.out, "there is no place for him out there any more,")
	await until(func(): return it.state == "words", 200)
	full = it.hp
	hero.position = Vector2(60, 190)
	hero.step_until = never
	for p in it.pairs:
		p.fights.set_physics_process(false)
	await until(func(): return it.state == "broken", 60)
	hero.step_until = 0
	hero.kb_px = 0
	hero.position = Vector2(60, 190)
	check(it.state == "broken" and it.word_i == 0 and full - it.hp == roundi(it.max_hp * NightHerald.BROKEN) and group.call("sound").any(func(s): return s.kind) and it.pairs.all(func(p): return Game.now() - p.flares < 60), "and he is answered: he breaks off by himself")
	hero.hp = 1000
	await until(func(): return group.call("sound").is_empty(), 200)
	check(hero.hp == 1000 and hero.position.distance_to(Vector2(60, 190)) < 2.0, "(what they blow does Lio nothing)")
	alone.call()

	# if Lio is beaten
	await does.call("night", Vector2(120, 230), true)
	await until(func(): return it.inside != null, 200)
	hero.hp = 1
	await until(func(): return hero.dead, 300)
	await frames(40)
	check(hero.dead and hero.visible and it.inside == null and not it.marker.visible and it.due.is_empty(), "if he is beaten one sees him, and they leave him alone")
	hero.dead = false
	hero.play("idle")
	stands.call(Vector2(120, 230))
	Rampart.Rain.over(it, NightHerald.VOLLEYS[0])
	hero.hp = 1
	hero.take_hit(5, Vector2(120, 220), NightHerald.HEAVY, 0)
	await frames(20)
	check(hero.dead and group.call("rain").is_empty(), "and it stops raining")
	hero.dead = false
	hero.play("idle")
	Game.hero_hp = 100

	# the last blow may land at any moment: whatever he is doing then is over
	var undone := []
	for m: Array in [["in", "glides"], ["in", "breath"], ["in", "words"], ["in", "heard"], ["in", "lowers"], ["rain", "heard"], ["him", "lowers"], ["to", "lowers"], ["in", "broken"], ["in", "reel"], ["in", "back_windup"], ["in", "back"], ["in", "again_windup"], ["in", "round_windup"],
			["in", "round"], ["keeper", "level"], ["keeper", "blasts"], ["keeper", "spent"], ["gate", "hand_up"], ["gate", "hand_down"], ["gate", "hand_again"], ["gate", "shut_in"], ["night", "night_up"], ["night", "night_down"], ["night", "night_again"]]:
		await does.call(m[0], Vector2(120, 262 if m[1] != "shut_in" else 130), true)
		hero.safe_until = never
		if m[0] == "night":                                                                      # (it doesn't get hold of him)
			hero.step_until = never
		if m[0] == "to":
			for p: Vector2 in Rampart.file(140):
				rank.call(p)
		if m[1] in ["broken", "reel", "back_windup", "back", "again_windup", "round_windup", "round"]:
			await until(func(): return it.state == "words", 500)
			it.take_hit(20, hero.position, blow)
		await until(func(): return it.state == m[1], 600)
		await frames(3)
		var was_in: bool = it.state == m[1]
		it.hp = 30
		it.take_hit(200, hero.position, blow)
		await frames(30)
		var still_: bool = ["rain", "waves", "spears"].any(func(g): return group.call(g).size() > 0) or group.call("gates").any(func(g): return g.goes < 0) or group.call("sound").any(func(s): return not s.kind) or group.call("orders").any(func(o): return o.does == Rampart.Order.STANDS) \
			or it.marker.visible or it.inside != null or not hero.visible or group.call("ladders").any(func(l): return l.does != Rampart.Ladder.GOES) or men.call(Rampart.Soldier.LEAPS).size() + men.call(Rampart.Soldier.STANDS).size() > 0
		if it.state != "ends" or still_ or not was_in:
			undone.append(m)
		it.ending = false                                                                       # (the next one begins at once, before he ends again)
	check(undone.is_empty(), "whatever he is at when the last blow lands is over then %s" % ["" if undone.is_empty() else undone])
	alone.call()

	# how it ends
	stands.call(Vector2(120, 262), true)
	it._come(1)
	await until(func(): return it.pairs[0].up >= 0, 300)
	await does.call("keeper", Vector2(120, 262), true)
	hero.safe_until = never
	await until(func(): return words.call() == "THE KEEPER", 400)
	var blown: Rampart.Order = it.order
	it.hp = 30
	it.take_hit(200, hero.position, blow)
	check(it.hp == NightHerald.LEAST and not it.dead and blown.does == Rampart.Order.STANDS, "no blow takes the last of him;")
	await frames(2)
	check(it.ending and it.hp == 0 and it.state == "ends" and not it.is_in_group("foe"), "he has something to say,")
	check(not is_instance_valid(blown) or blown.does == Rampart.Order.GOES, "(and what he has blown before that doesn't stay there)")
	await until(func(): return words.call() == "IT", 100)
	hero.position = Vector2(120, 196)
	hero.hp = 1000
	await until(func(): return words.call() == "IT ALWAYS", 100)
	check(it.held.count(true) > 1 and it.held.count(true) < 6 and it.anim == "last", "once more; but with every word somebody comes (%d of them are held)," % it.held.count(true))
	await until(func(): return words.call() == "IT ALWAYS FALLS", 100)
	await frames(40)
	check(it.all_held() and hero.hp == 1000 and hero.position == Vector2(120, 196), "until all six are, (and it does Lio nothing)")
	await until(func(): return it.anim == "shatter", 100)
	await frames(2)
	check(group.call("shards").size() >= 15 and group.call("orders").any(func(o): return o.does == Rampart.Order.FALLS), "and it doesn't: what falls is the word, and the horn bursts")
	await until(func(): return words.call() == "SIX RACES...", 200)
	check(it.anim == "ask", "SIX RACES...")
	await until(func(): return words.call().ends_with("...TOGETHER?"), 200)
	check(words.call().ends_with("...TOGETHER?") and it.pairs.size() == 6 and it.pairs.all(func(p): return p.up >= 0) and it.wall.great.all(func(g): return g.visible), "...TOGETHER? he asks; and there they stand")
	await until(func(): return it.anim == "death", 200)
	check(it.pairs.all(func(p): return Lesson.far(p.fights.position, Vector2(120, 160)) < 110.0), "(six of them round him)")
	await until(func(): return said.call("GET USED TO IT."), 300)
	check(said.call("GET USED TO IT.") and it._drawing(false) == 13 and it.wall.host.gone >= 0, "nobody was in that robe, and his army wavers. GET USED TO IT.")
	await until(func(): return it.dead, 300)
	await frames(2)
	check(it.dead and level().hud.title == "Six flags on one wall", "six flags on one wall")
	await wait_for("overworld.gd", 900)


func council() -> void:
	# a fight of its own: six who said no. Where two NOs run into each other there is an ON, if Lio stands his ground; each of the six has a word of his own, and it can be turned round; then he sits down in his own colours.
	# The last of them said nothing at all: he is answered by himself, seventy years older, and nobody lays a hand on him
	Game.return_area = "mae-house"
	Game.go("arena", "start", "hollow-vanguard")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: HollowVanguard = get_tree().get_first_node_in_group("boss")
	check(it != null and it.title == "The Hollow Vanguard" and it.max_hp == HollowVanguard.HP, "the Hollow Vanguard has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var harm := func(move: String) -> int: return roundi(it.damage * float(HollowVanguard.HARM[move]))
	var part := func(share: float) -> int: return roundi(it.max_hp * share)
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var group := func(name_: String) -> Array: return get_tree().get_nodes_in_group(name_).filter(func(n): return not n.is_queued_for_deletion())
	await until(func(): return it.state == "waits", 300)
	await frames(2)
	check(level().blocks.get_children().filter(func(s): return s.shape.size.x <= 32 and s.shape.size.y <= 32).is_empty(), "there are no broken columns on a road")
	check(it.ground.sheet.get_size() == Vector2(2400, 400) and it.ground.is_inside_tree(), "the land beside the road goes on to both edges of the screen,")
	var row: Array = [it] + group.call("figures")
	check(row.size() == 6 and row.all(func(f): return f.dir == 6 and f.position.y == HollowVanguard.ROW_Y) and not it.is_in_group("foe"), "six of them stand across it with their backs to us,")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full, "(nobody strikes them there)")
	for what: String in ["LOOK BEHIND YOU, KID.", "...THAT'S A LOT OF PEOPLE.", "WE SAID NO..."]:
		await until(func(): return said.call(what), 200)
		check(said.call(what), what)
	await until(func(): return not group.call("rows").is_empty(), 60)
	await frames(2)
	var rows: Council.Rows = group.call("rows")[0]
	var free_ := range(-196, 437).filter(func(x): return rows.marks.all(func(m): return m.visible and not m.holds(Vector2(x, 200))))
	check(rows.many == HollowVanguard.TIMES and free_.min() >= 178 and free_.max() <= 230 and free_.size() > 46, "one sees where they will say it, from edge to edge, and where nobody will (%d to %d)" % [free_.min(), free_.max()])
	check(not rows.marks[0].holds(Vector2(0, Council.END - 2.0)) and rows.marks[0].holds(Vector2(0, 140)), "(not on the step on which they will sit)")
	await until(func(): return it.dir == 2 and row.slice(1).all(func(f): return f.dir == 2 or f.who == HollowVanguard.ELF), 90)
	check(it.dir == 2 and row.slice(1).all(func(f): return f.dir == (6 if f.who == HollowVanguard.ELF else 2)), "they turn round, all but one,")
	hero.position = Vector2(204, 200)
	await until(func(): return rows.out.size() > 0 and is_instance_valid(rows.out[0]) and rows.out[0].position.y > 216.0, 200)
	check(Game.now() - rows.born >= Council.Rows.LANES + 400 and hero.hp == 1000 and rows.out[0].xs.size() >= 20 and rows.out[0].xs.min() < Stage.LEFT + 16 and rows.out[0].xs.max() > Stage.RIGHT - 16, "so many NOs come down the land (%d), but before him who says nothing there is a gap," % rows.out[0].xs.size())
	hero.position = Vector2(-120, 282)
	await until_gone(rows, Callable(), 200)
	check(hero.hp == 1000 - harm.call("no"), "and nowhere else (%d)" % hero.hp)
	await until(func(): return it.state == "rest", 120)
	check(it.is_in_group("foe") and it.who == HollowVanguard.DWARF, "then the dwarf has the floor,")
	it._rest(1000000)
	hero.position = Vector2(120, 290)
	hero.safe_until = never
	await until(func(): return range(1, 6).all(func(i): return it.seats[i].does == Council.Seat.SITS), 400)
	check(range(1, 6).all(func(i): return it.seats[i].does == Council.Seat.SITS and not it.seats[i].lit) and it.seats[0].does == Council.Seat.EMPTY and group.call("figures").is_empty(), "and the others sit down at the end of it, on their chairs")
	check(it.seats.filter(func(s): return s.position.x < Stage.MIDDLE).size() == 3 and it.seats.all(func(s): return s.position.y < Council.END), "(three on either side of the road, and in nobody's way)")
	hero.touch_move = Vector2.LEFT
	await until(func(): return hero.position.x < Stage.LEFT + 12.0, 400)
	var west: float = hero.position.x
	hero.touch_move = Vector2.RIGHT
	await until(func(): return hero.position.x > Stage.RIGHT - 12.0, 700)
	hero.touch_move = Vector2.ZERO
	check(west < Stage.LEFT + 12.0 and hero.position.x > Stage.RIGHT - 12.0, "Lio can go to both edges of the screen, nothing stands there (%d to %d)" % [west, hero.position.x])
	var kinds := {}
	for tex: Texture2D in [it.base_sheet] + it.pages.filter(func(p): return p.resource_path.contains("hollow-vanguard")):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 13):
			for x in range(0, img.get_width(), 13):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of their pictures is half there %s" % [kinds.keys()])
	var all_said := "".join(HollowVanguard.WORDS) + "".join(HollowVanguard.ANSWERS.map(func(a): return a[1])) + "".join(HollowVanguard.SAID.values())
	check(Array(all_said.replace(" ", "").split("")).all(func(ch): return ch in Birthday.LETTERS), "there is a letter for all that is said")
	check(range(6).all(func(i): return it.info["anims"].has(it.named("walk", i)) and it.info["anims"].has(it.named("rise", i))), "(and all six of them can walk, and get up)")

	var stands := func(his: Vector2, w := 0, at := Vector2(120, 156)) -> void:                # as at the beginning of a move
		it._off()
		for g: String in ["figures", "lamps", "chips", "old", "slabs", "shafts", "reeds", "borders", "words", "hurled", "hurls", "heckles", "rows", "volley", "surges", "tides", "wolves", "walls", "stones", "caves", "broken", "sprouts", "lanterns"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		it.arrives.clear()
		it.old = null
		it.slabs = []
		it.border = null
		it.ground.flood = 0.0
		it.ground.noon_from = -100000
		it.who = w
		it.said = false
		it.ending = false
		it.agains = 0
		it.times = 0
		it.howls = 0
		it.turn_i = 0
		it.pair_i = 0
		it.answered = -1
		it.open_until = 0
		it.attack = ""
		for i in 6:
			it.seats[i].does = Council.Seat.EMPTY if i == w else Council.Seat.SITS
			it.seats[i].lit = i < w
			it.kerbs[i].lit_at = Game.now() if i < w else -1
		it.hp = roundi(it.max_hp * (6 - w) / 6.0)
		it.position = at
		it.velocity = Vector2.ZERO
		it.sprite.visible = true
		it.sprite.position.y = 0.0
		it.shadow.visible = true
		it._rest(1000000)
		it.add_to_group("foe")
		hero.set_physics_process(true)
		hero.visible = true
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.kb_px = 0
		hero.hp = 1000
		it._face((his - at) / Vector2(1, Lesson.FLAT))
		it.dir = it.aim
	var does := func(move: String, his: Vector2, w: int, at := Vector2(120, 156), times_before := 0) -> void:             # (the others are quiet, unless it is they who hurl)
		stands.call(his, w, at)
		await frames(1)
		it.agains = times_before
		it.attack = move
		it.turn_i = HollowVanguard.TURNS[w].find(move) + 1
		it._begins(hero)
		it.heckles_at = never
		if move != "hurl":
			it._calls_off(["hurls"])
		check(it.state != "rest", "(%s: %s)" % [HollowVanguard.SIX[w], move])
	var again := func(his: Vector2) -> void:                                                   # Lio is well again, and there
		hero.position = his
		hero.safe_until = 0
		hero.kb_px = 0
		hero.hp = 1000

	# each of them has a sixth of it
	stands.call(Vector2(120, 186))
	for n in 40:
		it.take_hit(40, hero.position, blow)
	check(it.hp == it.least(0) + 1 and it.least(0) == part.call(5.0 / 6.0) and it.state == "rest", "each has a sixth of it, and as long as he hasn't said his word the last of that stays with him")
	it.turn_i = 1
	it._rest(0)
	await until(func(): return it.state != "rest", 20)
	check(it.state == "dig" and it.attack == "own", "so that comes next,")
	it._off()
	it._rest(0)
	await until(func(): return it.state != "rest", 20)
	check(it.said and it.state == "kneel" and it.hp == it.least(0), "and with that he is on his knees")

	# two words at once
	var two: Array[Council.Seat] = [it.seats[1], it.seats[3]]
	stands.call(Vector2(90, 220), 0, Vector2(190, 130))
	var p := Council.Pair.hurled(it, two)
	await until(func(): return p.words[0] != null, 60)
	await frames(1)
	check(p.red.visible and p.red.at.size() == 1 and p.red.at[0].distance_to(hero.position) < 1.0 and it.seats[1].does == Council.Seat.HURLS and it.seats[1].frame == it.seats[1].hframes + 4, "one on the left hurls a NO at him, and one sees where it comes down,")
	hero.position = Vector2(170, 240)
	await until(func(): return p.words[1] != null, 60)
	await frames(1)
	check(not p.one and not p.gold.visible and p.red.at.size() == 2 and p.red.at[1].distance_to(hero.position) < 1.0 and it.seats[3].does == Council.Seat.HURLS, "then one on the right; he has moved, so there are two marks,")
	check(Council.Seat.BACK + p.first - (Game.now() - p.born) > 660 and p.red.r >= 36.0, "(they are broad, and there is time to get out of them)")
	await until(func(): return p.landed_at >= 0, 120)
	check(hero.hp == 1000 - harm.call("no") and group.call("lamps").is_empty() and group.call("chips").size() > 8, "and both come down at once, and break (%d)" % hero.hp)
	stands.call(Vector2(90, 220), 0, Vector2(190, 130))
	p = Council.Pair.hurled(it, two)
	await until(func(): return p.words[1] != null, 120)
	await frames(1)
	check(p.one and p.red.at.is_empty() and p.gold.visible and p.gold.tone == Council.GOLD and p.gold.holds(hero.position), "but if he stands his ground there is one mark, and it is gold:")
	await until(func(): return p.landed_at >= 0, 120)
	await frames(1)
	var lamps: Array = group.call("lamps")
	check(hero.hp == 1000 and lamps.size() == 1 and lamps[0].position.distance_to(hero.position) < 2.0, "they run into each other over his head, it doesn't hurt, and in the middle of N-O-N-O there stands an ON")
	full = it.hp
	await frames(40)
	check(it.state == "rest" and it.hp == full and lamps[0].used < 0, "(he who has the floor is somewhere else)")
	it.position = hero.position + Vector2(24, 6)
	await frames(2)
	check(it.state == "dazed" and full - it.hp == part.call(HollowVanguard.ON) and lamps[0].used >= 0, "whoever has the floor and steps into its light is moved by it (%d)" % (full - it.hp))
	var since := it.state_at
	full = it.hp
	it.take_hit(20, hero.position, blow)
	check(full - it.hp == 27, "and a blow of 20 does more then (%d)" % (full - it.hp))
	await until(func(): return it.state == "rest", 200)
	check(absi(Game.now() - since - int(HollowVanguard.DAZE[0])) < 60, "for as long as it lasts")
	stands.call(Vector2(90, 220), 0, Vector2(100, 224))
	var there_ := Council.Light.comes(it.get_parent(), Vector2(120, 226))
	it.remove_from_group("foe")
	await frames(2)
	check(it.state == "rest" and there_.used < 0, "(it means nothing to somebody who isn't on the road)")
	it.add_to_group("foe")
	await frames(2)
	check(it.state == "dazed", "(but if he is)")

	# and all the others with them
	for w: int in [0, 3]:
		stands.call(Vector2(90, 214), w, Vector2(190, 130))
		two = [it.seats[1 if w == 0 else 4], it.seats[3 if w == 0 else 0]]
		p = Council.Pair.hurled(it, two, it.who_say_no())
		await until(func(): return p.words[1] != null, 120)
		await frames(1)
		var spots: Array = p.red.at.duplicate()
		var near_by := spots.filter(func(q): return Lesson.far(q, hero.position) >= 88.0 and Lesson.far(q, hero.position) <= 104.0)
		var apart := INF
		for i in spots.size():
			for k in i:
				apart = minf(apart, Lesson.far(spots[i], spots[k]))
		check(p.one and spots.size() >= 11 and near_by.size() >= 4 and spots.all(func(q): return Council.on_land(q)), "many more of them come down round him and all over the land (%d, %d of them round him)" % [spots.size(), near_by.size()])
		check(apart >= 2.0 * Council.Pair.R + 14.0, "between any two of them there is a way (%d px)" % roundi(apart - 2.0 * Council.Pair.R))
		check(p.more.all(func(o): return it.who_say_no().any(func(s): return s.mouth() == o.from)), "(those who say no have hurled them)")
		var goes_there: Vector2 = spots[0]
		hero.position = goes_there
		await until_gone(p, func(o_): return o_.landed_at >= 0, 120)               # (with one of them in the light it is noon, and gone)
		check(hero.hp == 1000 - harm.call("no"), "and wherever one of them comes down it hurts (%d)" % hero.hp)

	# noon
	two = [it.seats[0], it.seats[2]]
	stands.call(Vector2(90, 246), 1, Vector2(170, 130))
	p = Council.Pair.hurled(it, two)
	await until(func(): return p.words[1] != null, 120)
	await frames(1)
	check(p.words[0].text == "ON" and p.words[1].text == "NO" and p.words[1].to.x < p.words[0].to.x and p.one, "whoever sits in the light already hurls an ON, and the other one says no: N-O, O-N")
	full = it.hp
	Council.Heckle.says(it, it.seats[4])
	await until(func(): return it.state == "dazed", 120)
	check(it.state == "dazed" and hero.hp == 1000 and full - it.hp == part.call(HollowVanguard.NOON) and group.call("lamps").is_empty() and group.call("heckles").is_empty(), "NOON: and wherever he is, he is moved, and nobody says no any more (%d)" % (full - it.hp))
	since = it.state_at
	await frames(40)
	check(it.ground.day() == 1.0 and not it.kerbs[0].glow.visible, "there is no darkness on this land any more,")
	await until(func(): return it.state == "rest", 300)
	check(absi(Game.now() - since - HollowVanguard.NOON_MS) < 60, "for as long as it lasts")
	two = [it.seats[1]]
	stands.call(Vector2(90, 246), 4, Vector2(170, 130))
	p = Council.Pair.hurled(it, two)
	await until(func(): return p.landed_at >= 0, 120)
	await frames(1)
	check(hero.hp == 1000 and group.call("lamps").size() == 1 and group.call("lamps")[0].position.distance_to(hero.position) < 2.0, "one who has nobody to say no with him throws Lio a lamp")
	for w in 5:
		stands.call(Vector2(90, 246), w)
		var sides := {}
		var lit := {}
		for n in 24:
			it._hurl()
			var pair: Council.Pair = group.call("hurls")[-1]
			var chairs: Array = pair.chairs
			sides[chairs.map(func(s): return int(s.position.x > 120.0)).count(1)] = true
			lit[chairs.filter(func(s): return s.lit).size()] = true
			check(chairs.all(func(s): return s.who != w and s.who != HollowVanguard.ELF), "") if chairs.any(func(s): return s.who == w or s.who == HollowVanguard.ELF) else null
			check(pair.rest == (it.who_say_no() if w < 4 else [it]), "") if pair.rest != (it.who_say_no() if w < 4 else [it]) else null
			pair.calls_off()
			for s in it.seats:
				if s.does == Council.Seat.HURLS:
					s.does = Council.Seat.SITS
		check(sides.keys() == ([1] if w < 4 else sides.keys()) and lit.size() == [1, 2, 2, 1, 1][w] and lit.has([0, 1, 1, 1, 1][w]), "when the %s has the floor it is %s" % [HollowVanguard.SIX[w], ["one from the left and one from the right, both dark", "one from each side, and now and then one of them is in the light", "one from each side, and now and then one of them is in the light", "one from each side, one dark, one in the light", "one alone, in the light"][w]])
	for w: int in [0, 4]:
		await does.call("hurl", Vector2(90, 246), w, Vector2(190, 130))
		check(it.state == "stalk" and group.call("hurls").size() == 1, "while they shout he only comes closer,")
		var volleys := {}
		for n in 700:
			for h in group.call("hurls"):
				volleys[h.get_instance_id()] = true
			for h in group.call("lamps"):                                                    # (he would step into them)
				h.remove_from_group("lamps")
			hero.position.x = -100.0 + n
			hero.safe_until = never
			if it.state != "stalk":
				break
			await frames(1)
		check(it.state == "rest" and volleys.size() == int(HollowVanguard.VOLLEYS[it.half()]), "and they do it so many times on end (%d)" % volleys.size())

	# and while he does something, too
	stands.call(Vector2(60, 220), 0, Vector2(190, 130))
	it.heckles_at = 0
	it._heckles()
	var heckles: Array = group.call("heckles")
	check(heckles.size() == 2 and it.heckles_at > Game.now() + 900 and heckles[0].seat != heckles[1].seat, "while one of them does something two others go on:")
	await until(func(): return heckles.all(func(o): return is_instance_valid(o) and o.word != null), 60)
	await frames(1)
	check(heckles[0].p.distance_to(hero.position) < 2.0 and absf(Lesson.far(heckles[1].p, hero.position) - 84.0) < 3.0 and heckles.all(func(o): return o.red.visible and o.red.radius == Council.Pair.R), "one at Lio's heels and one beside him,")
	await until(func(): return not is_instance_valid(heckles[0]) or heckles[0].red.landed_at >= 0, 90)
	check(hero.hp == 1000 - harm.call("no"), "and whoever still stands there is hurt (%d)" % hero.hp)
	stands.call(Vector2(60, 220), 0, Vector2(190, 130))
	it.heckles_at = 0
	hero.touch_move = Vector2.RIGHT
	await frames(8)
	it._heckles()
	await until(func(): return group.call("heckles").size() == 2 and group.call("heckles")[0].word != null, 60)
	check(group.call("heckles")[0].p.x > hero.position.x + 3.0, "(whoever runs has it before him)")
	await frames(60)
	check(hero.hp == 1000, "(and is by, if he keeps running)")
	stands.call(Vector2(60, 220), 4, Vector2(190, 130))
	it.heckles_at = 0
	it._heckles()
	check(group.call("heckles").is_empty(), "when nobody says no any more nobody does that")
	stands.call(Vector2(60, 220), 0, Vector2(190, 130))
	Council.Rows.come(it, Vector2(100, 152), 1)
	it.heckles_at = 0
	it._heckles()
	check(group.call("heckles").is_empty(), "(nor while they say it all together)")

	# his staff, there and back, and its butt; and the flat of his hand
	for how: String in ["stands", "goes"]:
		await does.call("staff", Vector2(150, 196), 2, Vector2(110, 160))
		for stroke: Array in [["staff_up", "staff"], ["back_up", "back"]]:
			await until(func(): return it.state == stroke[0], 200)
			await frames(2)
			var f_: Array = HollowVanguard.FANS[stroke[0]]
			hero.safe_until = 0
			hero.kb_px = 0
			var hp_: int = hero.hp
			check(it.marker.visible and it.marker.holds(hero.position) and it.marker.radius == f_[0], "he lifts it against him")
			var was_ := hero.position
			hero.position = it.position * 2.0 - hero.position
			await frames(2)
			check(it.marker.holds(hero.position), "(wherever he goes)")
			hero.position = was_
			await until(func(): return Game.now() - it.state_at > it._long(stroke[0]) * 0.5, 60)
			var at_: Vector2 = it.marker.position
			var stood_: Vector2 = it.position
			var way_: Vector2 = it.marker.ahead * Vector2(1, Lesson.FLAT)
			var wide := range(-18, 19).filter(func(a): return it.marker.holds(at_ + (it.marker.ahead.rotated(deg_to_rad(a * 9.9)) * 60.0) * Vector2(1, Lesson.FLAT)))
			check(it.marker.holds(at_ + way_ * (f_[0] - 1.0)) and not it.marker.holds(at_ + way_ * (f_[0] + 2.0)) and wide.size() == 2 * int(f_[1] / 9.9) + 1, "it will go so far (%d), and so far round (%d)" % [f_[0], wide.size()])
			hero.position = at_ + way_ * 60.0 if how == "stands" else at_ - way_ * 26.0
			await until(func(): return it.struck and it.state == stroke[1], 100)
			await frames(1)
			check(hero.hp == (hp_ - harm.call("staff") if how == "stands" else hp_), "%s: whoever %s: %d" % [stroke[1], how, hero.hp])
			check(it.position.distance_to(at_) < 2.0 and it.position.distance_to(stood_) > 8.0 and group.call("sprouts").size() > 8, "(he has made a step into it, and wherever his staff goes by it says NO)")
		await until(func(): return it.state == "ram_up", 60)
		await frames(2)
		check(it.marker.visible and it.marker.position.distance_to(it.position) < 1.0 and it.marker.radius == HollowVanguard.RAM and it.marker.radius / 76.0 * Lesson.FLAT < it._long("ram_up") / 1000.0 + 0.1, "then he turns it round over the ground at his feet,")
		var hp2: int = hero.hp
		hero.safe_until = 0
		hero.kb_px = 0
		hero.position = it.position + Vector2(40 if how == "stands" else HollowVanguard.RAM + 3.0, 0)
		await until(func(): return it.state == "ram" and it.struck, 90)
		check(hero.hp == (hp2 - harm.call("ram") if how == "stands" else hp2) and group.call("broken").size() > 0, "and its butt comes down on it: whoever %s: %d" % [how, hero.hp])
		await until(func(): return it.state == "rest", 100)
		check(it.state == "rest" and it.rest_ms < 400, "(and that was it)")
	for how: String in ["stands", "goes"]:
		for w: int in [2, 3]:
			await does.call("no", Vector2(150, 196), w, Vector2(110, 160))
			for n in int(HollowVanguard.SHOUTS[it.half()]):
				var up: String = "no_up" if n == 0 else "no_more"
				await until(func(): return it.state == up, 200)
				await frames(2)
				check(it.marker.visible and it.marker.holds(hero.position) and it.marker.radius == HollowVanguard.FANS[up][0], "his hand goes up against him (%d)" % (n + 1))
				await until(func(): return Game.now() - it.state_at > it._long(up) * 0.5, 60)
				var way2: Vector2 = it.marker.ahead * Vector2(1, Lesson.FLAT)
				check(it.marker.holds(it.position + way2 * 190.0) == Council.on_land(it.position + way2 * 190.0, -1000.0) or (it.position + way2 * 190.0).y < Council.END, "(it goes a long way)")
				again.call(it.position + way2 * 50.0 if how == "stands" else it.position - way2 * 30.0)
				var flying: int = group.call("hurled").size()
				await until(func(): return it.state == "no" and it.struck, 100)
				check(hero.hp == (1000 - harm.call("palm") if how == "stands" else 1000) and (n > 0 or group.call("hurled").size() > flying + 5), "NO, to his face: whoever %s: %d" % [how, hero.hp])
				await until(func(): return it.state != "no", 60)
			check(it.state == "rest", "so many times on end (%d)" % int(HollowVanguard.SHOUTS[it.half()]))
	await does.call("staff", Vector2(130, 190), 2, Vector2(110, 160))
	await until(func(): return it.state == "staff_up", 200)
	var turn_: int = it.turn_i
	it.moved(HollowVanguard.ON)
	check(it.state == "dazed" and it.turn_i == turn_ - 1 and not it.marker.visible, "a blow that the light has taken from him he still owes")
	await does.call("hurl", Vector2(130, 190), 2, Vector2(110, 160))
	turn_ = it.turn_i
	it.moved(HollowVanguard.ON)
	check(it.turn_i == turn_, "(but not what the others hurl)")

	# Tunnels
	await does.call("own", Vector2(-60, 240), 0, Vector2(190, 140))
	check(it.state == "dig" and said.call("TUNNELS."), "TUNNELS.")
	await until(func(): return it.state == "under", 60)
	await frames(1)
	check(not it.sprite.visible and not it.shadow.visible and not it.is_in_group("foe") and is_instance_valid(it.mound) and is_instance_valid(it.cave), "he digs himself in, where nobody reaches him,")
	check(group.call("shafts").all(func(s): return s.shuts >= 0), "(and pulls it shut behind him)")
	hero.position = Vector2(-40, 260)
	await until(func(): return it.state == "knocks", 200)
	check(it.marker.visible and it.marker.position.distance_to(hero.position) < 9.0 and it.marker.radius == Council.QUAKE, "a mound runs after Lio wherever he is, and there he will come up")
	var cave: Council.Cave = it.cave
	var tunnel: Array = cave.red.at.duplicate()
	check(tunnel.size() >= 6 and tunnel.all(func(q): return Lesson.far(q, hero.position) > 40.0) and cave.red.visible and cave.falls > Game.now(), "his tunnel will fall in behind him, all of it (%d)" % tunnel.size())
	var where_: Vector2 = it.marker.position
	var knocked := Game.now()
	hero.position = tunnel[tunnel.size() / 2]
	await until_gone(cave, func(o_): return o_.red.landed_at >= 0, 60)
	check(hero.hp == 1000 - harm.call("stone"), "whoever stands on it feels it (%d)" % hero.hp)
	again.call(where_ + Vector2(Council.QUAKE + 3.0, 0))
	await until(func(): return it.state == "out", 90)
	await frames(2)
	check(it.position.distance_to(where_) < 1.0 and it.is_in_group("foe") and it.sprite.visible and hero.hp == 1000 and Game.now() - knocked > 700, "whoever isn't there any more when he comes up isn't hurt,")
	var stones: Council.Stones = group.call("stones")[0]
	check(stones.spots.size() >= 5 and stones.red.r == Council.STONE and stones.spots.all(func(q): return Council.on_land(q) and Lesson.far(q, where_) > Council.Stones.NEAR - 1.0) and group.call("broken").size() > 0, "the ground breaks up, and stones fly out of it (%d)" % stones.spots.size())
	hero.position = stones.spots[0]
	await until_gone(stones, func(o_): return o_.red.landed_at >= 0, 90)
	check(hero.hp == 1000 - harm.call("stone"), "(each of them comes down on its mark: %d)" % hero.hp)
	var holes := func() -> Array: return group.call("shafts").filter(func(s): return s.shuts < 0)
	check(holes.call().size() == 1 and not holes.call()[0].lit, "and there is a hole in the road, dark, as long as he is up here")
	again.call(holes.call()[0].position)
	await frames(1)
	check(it.inside == null, "(nobody goes down there now)")
	hero.position = Vector2(90, 270)
	await until(func(): return it.state == "knocks", 300)
	check(holes.call().size() == 1 and holes.call()[0].lit, "but while he is below there is light in it")
	again.call(it.marker.position + Vector2(4, 0))
	await until(func(): return it.state == "out", 90)
	await frames(2)
	check(hero.hp == 1000 - harm.call("tunnel") and holes.call().size() == 2, "whoever is still there feels it (%d)" % hero.hp)
	check(holes.call().all(func(s): return not s.lit), "(and now that he is up here it is dark again in both of them)")
	hero.safe_until = never
	hero.position = Vector2(180, 200)
	await until(func(): return it.state == "rest", 900)
	var came_up: int = it.times
	await frames(20)
	check(came_up == HollowVanguard.DIGS[0] and group.call("shafts").is_empty(), "so many times (%d); then the ground is whole again" % came_up)
	await does.call("own", Vector2(90, 240), 0, Vector2(150, 140), 1)
	hero.safe_until = never
	for n in 2200:
		if it.state == "rest":
			break
		hero.position = Vector2(-160.0 + 0.7 * n, 230)                                       # (never over a hole that he has left behind)
		await frames(1)
	check(it.times == HollowVanguard.DIGS[1], "and from the second time on once more (%d)" % it.times)
	await does.call("own", Vector2(90, 240), 0, Vector2(150, 140))
	await until(func(): return it.state == "looks", 400)
	again.call(Vector2(60, 130))
	hero.safe_until = never
	await until(func(): return it.state == "under", 200)
	await until(func(): return holes.call().any(func(s): return s.lit), 60)
	full = it.hp
	again.call(holes.call()[0].position + Vector2(5, 2))
	await frames(2)
	check(it.state == "meets" and it.inside == hero and not hero.visible and not hero.is_physics_processing() and not is_instance_valid(it.mound) and group.call("caves").is_empty(), "whoever steps into it goes down, and they meet in the middle:")
	await until(func(): return it.state == "dazed", 60)
	check(hero.visible and hero.is_physics_processing() and it.inside == null and said.call("ROOM FOR TWO.") and full - it.hp == part.call(HollowVanguard.OWN_WORD) and hero.hp == 1000, "ROOM FOR TWO. That moves him (%d)" % (full - it.hp))
	check(hero.safe_until > Game.now() + 500 and it.sprite.visible and it.is_in_group("foe") and HollowVanguard.ROOM.grow(10).has_point(hero.position) and it.position.distance_to(hero.position) > 14.0, "(there they are, side by side)")
	await frames(20)
	check(group.call("shafts").is_empty() and it.said, "and the ground is whole again")

	# Dwarves
	await does.call("own", Vector2(90, 240), 1, Vector2(120, 130))
	await frames(2)
	check(it.state == "horns" and it.marker.visible and it.marker.holds(hero.position) and it.marker.radius == HollowVanguard.HORNS and it.marker.head == HollowVanguard.HITS, "DWARVES. He lowers his horns at Lio,")
	hero.position = Vector2(190, 220)
	await frames(2)
	check(it.marker.holds(hero.position), "(wherever he goes)")
	await until(func(): return Game.now() - it.state_at > it._long("horns") * 0.4, 60)
	var lane: Vector2 = it.marker.line
	hero.position = Vector2(60, 240)
	await frames(2)
	check(it.marker.line == lane and not it.marker.holds(hero.position), "but then it stays where it is")
	await until(func(): return it.state == "skids", 160)
	check(hero.hp == 1000 and HollowVanguard.ROOM.grow(1).has_point(it.position) and it.position.distance_to(it.goal) < 2.0 and group.call("broken").size() > 4, "and whoever stands beside it sees him run past, right through the land, and it breaks up behind him")
	stones = group.call("stones")[0]
	check(stones.spots.size() >= 3, "where he runs against the edge of it stones fly (%d)" % stones.spots.size())
	await until(func(): return it.state == "charge", 120)
	again.call(it.from.lerp(it.goal, 0.5))
	await until(func(): return it.state == "skids", 160)
	check(hero.hp == 1000 - harm.call("horns"), "in his way it hurts, once (%d)" % hero.hp)
	hero.position = Vector2(120, 200)
	hero.safe_until = never
	await until(func(): return it.state == "rest", 700)
	check(it.times == HollowVanguard.CHARGES[0] and not it.pool.visible, "so many times he runs (%d)" % it.times)
	var short_ := []
	for at_: Vector2 in [Vector2(426, 200), Vector2(-186, 200), Vector2(120, 114), Vector2(120, 288), Vector2(426, 288), Vector2(-186, 114), Vector2(426, 114), Vector2(-186, 288), Vector2(120, 200)]:
		for a in 16:
			for far_: float in [0.0, 6.0, 30.0]:
				var his_ := (at_ + Vector2.from_angle(a * PI / 8.0) * far_).clamp(Vector2(Stage.LEFT + 5, 108), Vector2(Stage.RIGHT - 5, 299))
				var end_: Vector2 = it._runs_to(at_, his_)
				if end_.distance_to(at_) < 70.0 or not HollowVanguard.ROOM.grow(1).has_point(end_):
					short_.append([at_, his_, end_])
	check(short_.is_empty(), "(wherever Lio stands, he has a way to run, and never strikes on the spot) %s" % ["" if short_.is_empty() else short_.slice(0, 3)])
	await does.call("own", HollowVanguard.POOL + Vector2(-6, 8), 1, Vector2(180, 240))
	await frames(2)
	check(said.call("OVER HERE!"), "OVER HERE!")
	await until(func(): return it.state == "charge", 90)
	check(it.pool.visible, "there is light in front of the dwarf's chair:")
	hero.position = Vector2(60, 280)
	full = it.hp
	await until(func(): return it.state != "charge", 100)
	check(it.state == "dazed" and full - it.hp == part.call(HollowVanguard.OWN_WORD) and said.call("THAT WASN'T SO HARD.") and Lesson.far(it.position, HollowVanguard.POOL) <= HollowVanguard.POOL_R and not it.pool.visible, "whoever runs at the dwarf runs into that, and stands still (%d)" % (full - it.hp))
	await does.call("own", Vector2(80, 240), 1, HollowVanguard.POOL)
	await until(func(): return it.state == "charge", 90)
	await frames(4)
	check(it.state == "charge" and it.position.distance_to(HollowVanguard.POOL) > 6.0, "(he has to run into it)")

	# Marsh
	await does.call("own", Vector2(100, 250), 2, Vector2(186, 286))
	check(it.state == "goes_up", "she goes to the end of the road, from wherever she is:")
	await until(func(): return it.state == "tide", 230)
	check(absf(it.position.y - HollowVanguard.TOP) < 4.0 and said.call("MARSH."), "MARSH.")
	await until(func(): return is_instance_valid(it.surge), 90)
	await frames(2)
	check(it.ground.flood > 0.85 and group.call("reeds").size() == HollowVanguard.REEDS.size(), "the sea comes over the land; and there are clumps of reeds (%d)" % group.call("reeds").size())
	var surge: Council.Surge = it.surge
	var left_: Council.Tide = surge.two[0]
	var right_: Council.Tide = surge.two[1]
	await until(func(): return left_.shown and right_.shown, 200)
	check(left_.mark.position.x < Stage.LEFT + 30 and right_.mark.position.x > Stage.RIGHT - 30 and surge.gold.visible and surge.gold.tone == Council.GOLD and surge.gold.holds(Vector2(surge.meet, 200)), "one sees where they come from, both sides at once, and where they will meet,")
	check(absf(surge.meet - 100.0) >= 33.0 and absf(surge.meet - 100.0) <= 90.0, "(a few steps from Lio: %d px)" % absf(surge.meet - 100.0))
	hero.position = HollowVanguard.REEDS[0] + Vector2(24, -4)
	await until(func(): return left_.x > hero.position.x + Council.Tide.DEEP + 4.0, 300)
	check(hero.hp == 1000 and left_.runs.count(false) >= 2, "where it meets a clump it breaks, and behind that the water is still (%d)" % left_.runs.count(false))
	var clump_at: Vector2 = HollowVanguard.REEDS[0]
	await until(func(): return left_.x > clump_at.x + Council.Tide.LONG[1] + 6.0, 100)
	check(left_.runs[Council.Tide.row(clump_at.y - 4.0)] and left_.holds(Vector2(left_.x - 2.0, clump_at.y - 4.0)) and not left_.holds(Vector2(clump_at.x + Council.Tide.LONG[1] - 4.0, clump_at.y - 4.0)), "further on it closes again, and there it bites")
	again.call(Vector2(surge.meet, 206))
	await until(func(): return surge.over(), 200)
	await frames(2)
	lamps = group.call("lamps")
	check(hero.hp == 1000 and lamps.size() == 1 and absf(lamps[0].position.x - surge.meet) < 2.0 and absf(lamps[0].position.y - 206.0) < 2.0 and not is_instance_valid(left_) and not is_instance_valid(right_), "and where they run into each other nothing is left of them, and an ON stands over him who has stood his ground there")
	var that_one := surge.get_instance_id()
	await until(func(): return is_instance_valid(it.surge) and it.surge.get_instance_id() != that_one and it.surge.two[0].mark.landed_at >= 0, 200)
	surge = it.surge
	again.call(Vector2(-100, 122))                                                              # (no clump holds it off there)
	await until(func(): return surge.over(), 200)
	check(hero.hp == 1000 - harm.call("wave"), "and elsewhere it isn't (%d)" % hero.hp)
	for i in HollowVanguard.REEDS.size():
		var y_: float = HollowVanguard.REEDS[i].y
		var still_rows := range(Council.Tide.ROWS).filter(func(r): return absf(Council.END + Council.Tide.HIGH * (r + 0.5) - y_) < Council.Tide.LEE + 1.0)
		check(still_rows.size() == 2 and still_rows.has(Council.Tide.row(y_ - 4.0)), "(each of them holds off as much of it: %d)" % i)
	for meets: float in [40.0, 250.0]:                                                          # (whoever only strikes her is wet, from whichever side it comes)
		it.surges = 9
		for n: Node in group.call("surges"):
			n.calls_off()
		again.call(Vector2(140, HollowVanguard.TOP + 20.0))
		var it_comes := Council.Surge.comes(it, meets)
		it.surge = it_comes
		await until_gone(it_comes, func(o_): return o_.over(), 300)
		check(hero.hp == 1000 - harm.call("wave"), "before her feet nothing holds it off (%d: %d)" % [meets, hero.hp])
	hero.safe_until = never
	full = it.hp
	it.moved(0.0)
	await does.call("own", Vector2(100, 250), 2, Vector2(100, 130))
	hero.safe_until = never
	await until(func(): return it.state == "tide", 200)
	full = it.hp
	var surges := {}
	for n in 1200:
		if is_instance_valid(it.surge):
			surges[it.surge.get_instance_id()] = true
		if it.state != "tide":
			break
		await frames(1)
	check(it.state == "dazed" and surges.size() == HollowVanguard.SURGES[0] and full - it.hp == part.call(HollowVanguard.OWN_WORD), "so many times (%d); and if they still stand in the end she sees it (%d)" % [surges.size(), full - it.hp])
	await frames(60)
	check(it.ground.flood == 0.0 and group.call("reeds").is_empty(), "(the water goes back)")
	await does.call("own", Vector2(100, 250), 2, Vector2(120, 130))
	await until(func(): return group.call("reeds").size() == HollowVanguard.REEDS.size(), 200)
	await frames(30)
	hero.safe_until = never
	for i in HollowVanguard.REEDS.size() - HollowVanguard.STILL_STAND + 1:
		var r: Council.Reed = group.call("reeds").filter(func(n): return not n.cut)[0]
		hero.position = r.position + Vector2(-18, 0)
		hero.dir = 0
		hero.touch_attack = true
		await frames(2)
		hero.touch_attack = false
		await frames(28)
		check(r.cut, "(his own blade cuts them, too)")
	full = it.hp
	await until(func(): return it.state != "tide", 900)
	check(it.state == "rest" and it.hp == full, "and then there is nothing for her to see")

	# Treaty
	await does.call("own", Vector2(130, 240), 3, Vector2(100, 190))
	check(it.state == "hops" and said.call("TREATY."), "TREATY.")
	await until(func(): return it.state == "draws", 60)
	await frames(1)
	var line_: Council.Border = it.border
	check(it.position.distance_to(Vector2(130, HollowVanguard.ENDS[0])) < 2.0 and line_.position.y == HollowVanguard.FIRE[0] and line_.mark.holds(Vector2(-190, -20)) and line_.mark.holds(Vector2(430, 20)) and not line_.mark.holds(Vector2(120, 26)), "he leaps to the other end of the land, and there will be a line across it, from edge to edge:")
	hero.position = Vector2(130, HollowVanguard.FIRE[0] + 12.0)
	await frames(3)
	check(hero.hp == 1000, "(one sees it before it burns)")
	await until(func(): return line_.burns(), 60)
	await frames(2)
	check(hero.hp == 1000 - harm.call("fire"), "it burns (%d)" % hero.hp)
	again.call(Vector2(100, 262))
	hero.set_physics_process(false)
	await until(func(): return it.state == "howl", 200)
	await until(func(): return group.call("wolves").size() == 2, 60)
	await frames(8)
	var packs: Array = group.call("wolves")
	check(packs.size() == 2 and packs[0].way != packs[1].way and packs[0].wolves.size() == 4, "(he howls, and two packs come, from either side, four wolves each)")
	check(packs.all(func(w_): return w_.mark.visible) and packs[0].mark.holds(hero.position) and packs[0].mark.holds(Vector2(-190, 262)) and packs[0].mark.holds(Vector2(430, 262)) and absf(packs[0].y - packs[1].y) >= 2.0 * Council.Pack.HALF, "whoever keeps far away from it gets the pack, right across the land,")
	var ways_out := range(int(line_.position.y + Council.Border.HALF) + 1, 298).filter(func(y): return packs.all(func(w_): return absf(y - w_.y) > Council.Pack.HALF))
	check(ways_out.size() >= 22, "(and there is a place where none of them runs: %d px)" % ways_out.size())
	var first_: Council.Pack = packs[0]
	await until(func(): return first_.mark.landed_at >= 0, 100)
	check(Game.now() - first_.born >= Council.Pack.WARNS and hero.hp == 1000, "(and sees it come)")
	await until_gone(first_, func(o_): return o_.bitten, 200)
	check(hero.hp == 1000 - harm.call("wolf"), "and is bitten (%d)" % hero.hp)
	hero.set_physics_process(true)
	hero.safe_until = never
	hero.position = Vector2(100, 290)
	await until(func(): return it.border != line_, 300)
	await frames(1)
	var next_line: Council.Border = it.border
	check(it.state == "draws" and next_line.position.y == HollowVanguard.FIRE[0] + HollowVanguard.CLOSER and line_.went >= 0, "then he draws it anew, and closer (%d)" % next_line.position.y)
	await until(func(): return it.state == "crouch", 500)
	check(it.howls == HollowVanguard.PACKS[0] and next_line.went >= 0 and it.given_up, "so many times (%d); and if nobody has come near it he comes all the same" % it.howls)
	await until(func(): return it.state == "lands", 100)
	check(it.position.distance_to(hero.position) < 24.0 and it.hp == full - part.call(1.0 / 6.0) or it.state == "lands", "(and that means nothing)")
	for how: String in ["goes", "stands", "is over it"]:
		await does.call("own", Vector2(130, 240), 3, Vector2(100, 190))
		await until(func(): return it.state == "keeps", 120)
		line_ = it.border
		await until(func(): return line_.burns(), 60)
		hero.position = Vector2(110, line_.position.y + (40.0 if how != "is over it" else -HollowVanguard.CLOSE - 1.0))
		await until(func(): return it.state == "crouch", 100)
		await frames(3)
		check(it.state == "crouch" and it.marker.visible and it.marker.position.distance_to(hero.position) < 2.0 and it.marker.radius == HollowVanguard.LEAP, "whoever %s tempts him to leap," % ("stays close to it" if how != "is over it" else how))
		await until(func(): return it.state == "leap", 60)
		check(it.marker.holds(hero.position), "(and sees where)")
		if how != "stands":
			hero.position = Vector2(216, line_.position.y + (70.0 if how == "goes" else -50.0))
		full = it.hp
		await until(func(): return it.state != "leap", 60)
		if how == "goes":
			check(it.state == "dazed" and full - it.hp == part.call(HollowVanguard.OWN_WORD) and hero.hp == 1000 and line_.went >= 0, "and so he has crossed it himself (%d)" % (full - it.hp))
		elif how == "stands":
			check(it.state == "lands" and it.hp == full and hero.hp == 1000 - harm.call("leap"), "if he meets Lio he doesn't notice (%d)" % hero.hp)
		else:
			check(it.state == "lands" and it.hp == full and hero.hp == 1000 and group.call("stones").size() == 1, "and if Lio has crossed it, he hasn't (and stones fly)")

	# We Need No One
	await does.call("own", Vector2(100, 250), 4, Vector2(120, 140))
	await until(func(): return it.state == "decree", 200)
	check(said.call("WE NEED NO ONE."), "WE NEED NO ONE.")
	await until(func(): return it.walls.size() == 1, 100)
	await frames(2)
	var wall_: Council.Wall = it.walls[0]
	check(wall_.mark.visible and wall_.mark.holds(Vector2(-192, 136)) and wall_.mark.holds(Vector2(432, 136)) and not wall_.mark.holds(Vector2(120, 162)), "one sees where it comes down, from one edge of the screen to the other:")
	again.call(Vector2(20, 138))
	await until(func(): return wall_.stands(), 100)
	await frames(1)
	check(hero.hp == 1000 - harm.call("wall") and "".join(wall_.blocks.map(func(b): return b.ch)) == "NOONE" and wall_.blocks.all(func(b): return b.visible and b.is_in_group("foe")), "NO ONE (%d)" % hero.hp)
	check(wall_.blocks[0].position.x - Council.Wall.BROAD / 2.0 == Stage.LEFT and wall_.blocks[4].position.x + Council.Wall.BROAD / 2.0 == Stage.RIGHT, "(there is no way round it)")
	again.call(Vector2(380, wall_.y + 100))
	await frames(40)
	var y0: float = wall_.y
	await frames(30)
	check(absf(wall_.y - y0 - Council.Wall.FAST / 2.0) < 1.5, "it comes down the land (%d px in half a second)" % (wall_.y - y0))
	full = it.hp
	hero.position = wall_.blocks[4].position + Vector2(0, 24)
	hero.dir = 6
	for n in 2:
		check(wall_.blocks[4].left == 2 - n, "(%d)" % n)
		wall_.blocks[4].take_hit(10, hero.position, blow)
	await frames(1)
	check(it.state == "dazed" and full - it.hp == part.call(HollowVanguard.LAST_LETTER) and is_instance_valid(wall_) and wall_.blocks.slice(0, 4).all(func(b): return b.golden and not b.is_in_group("foe")) and hero.hp == 1000, "it has one letter too many: without that it is NOON (%d)" % (full - it.hp))
	await frames(40)
	check(it.ground.day() == 1.0, "on all of the land,")
	await frames(40)
	check(not is_instance_valid(wall_) and it.said, "and the wall is gone")
	await does.call("own", Vector2(100, 250), 4, Vector2(120, 140))
	await until(func(): return it.walls.size() == 1 and it.walls[0].stands(), 300)
	wall_ = it.walls[0]
	full = it.hp
	hero.position = wall_.blocks[1].position + Vector2(0, 24)
	for n in 5:
		wall_.blocks[1].take_hit(10, hero.position, blow)
	check(wall_.blocks[1].left == 0 and wall_.whole().size() == 4 and it.state == "stands" and it.hp == full, "without another one there is a gap,")
	again.call(Vector2(-8, 186))
	await until(func(): return wall_.y > 200.0, 300)
	check(hero.hp == 1000, "and one can go through it")
	hero.position = wall_.blocks[4].position + Vector2(0, 24)
	for n in 2:
		wall_.blocks[4].take_hit(10, hero.position, blow)
	check(it.state in ["stands", "no_up"] and it.hp == full, "(NON is no word)")
	again.call(Vector2(120, wall_.y + 26))
	await until(func(): return wall_.y > 232.0, 300)
	check(hero.hp == 1000 - harm.call("wall"), "where it still stands it pushes him before it (%d)" % hero.hp)
	hero.safe_until = never
	hero.position = Vector2(-8, 270)
	check(await until(func(): return it.walls.size() == 2, 200), "and before it is down there comes another one")
	await until(func(): return it.state == "rest", 900)
	check(it.state == "rest" and it.fallen == HollowVanguard.MANY[0] and group.call("walls").is_empty(), "so many (%d); at the end of the land they fall to pieces" % it.fallen)
	await does.call("own", Vector2(100, 250), 4, Vector2(120, 140))
	await until(func(): return it.walls.size() == 1 and it.walls[0].stands(), 300)
	await frames(50)
	check(it.state == "stands", "as long as Lio is before it the king only points;")
	again.call(Vector2(160, 118))
	check(await until(func(): return it.state == "no_up", 5), "but whoever is with him behind it")
	await until(func(): return it.state == "no" and it.struck, 100)
	await frames(1)
	check(hero.hp == 1000 - harm.call("palm"), "gets his hand (%d)" % hero.hp)
	hero.safe_until = never
	check(await until(func(): return it.state == "stands", 60) and it.walls.size() == 1 and it.fallen == 1, "(once, then he goes on with his walls)")
	hero.position = Vector2(100, 296)
	check(await until(func(): return it.walls.size() == 2 or it.fallen == 2, 200), "and there comes the next one")
	var owes: int = it.turn_i
	again.call(Vector2(120, 140))
	hero.safe_until = never
	await until(func(): return it.state == "no_up", 200)
	it.moved(HollowVanguard.ON)
	check(it.state == "dazed" and it.said and it.turn_i == owes and group.call("walls").is_empty(), "(an ON ends that as well)")

	# his turns
	for w in 5:
		stands.call(Vector2(120, 250), w)
		var came := []
		for n in HollowVanguard.TURNS[w].size():
			it._next(hero)
			came.append(it.attack)
			it._off()
			it._rest(1000000)
		check(came == HollowVanguard.TURNS[w] and came.has("staff") and came.has("no") and came.has("own") and came.has("hurl"), "the %s, in turn: %s" % [HollowVanguard.SIX[w], came])

	# on his knees
	for w in 5:
		stands.call(Vector2(90, 250), w, Vector2(130, 190))
		it.said = true
		it.hp = it.least(w) + 5
		two = [it.seats[1 if w != 1 else 4], it.seats[3 if w != 3 else 0]]
		Council.Pair.hurled(it, two, it.who_say_no())
		await frames(2)
		it.take_hit(200, hero.position, blow)
		check(it.hp == it.least(w) and it.state == "kneel" and not it.is_in_group("foe") and group.call("hurls").is_empty(), "the %s has been moved so far that he is on his knees," % HollowVanguard.SIX[w])
		await until(func(): return said.call(HollowVanguard.WORDS[w]), 60)
		check(said.call(HollowVanguard.WORDS[w]), "and says it once more: %s" % HollowVanguard.WORDS[w])
		await until(func(): return said.call(HollowVanguard.ANSWERS[w][1]), 200)
		check(said.call(HollowVanguard.ANSWERS[w][1]) and it.friend.sheet == Game.tex("companions/%s.png" % HollowVanguard.ANSWERS[w][0]) and it.friend.position.distance_to(it.position) < 60.0, "%s is there: %s" % [HollowVanguard.ANSWERS[w][0], HollowVanguard.ANSWERS[w][1]])
		await until(func(): return it.state == "rises", 100)
		check(it.anim == it.named("rise"), "he gets up in his own colours")
		hero.position = Vector2(90, 250)
		await until(func(): return it.who == w + 1, 200)
		check(it.who == w + 1 and it.seats[w + 1].does == Council.Seat.EMPTY and it.state in ["comes", "still"], "and the next one has the floor;")
		var all_: Array = group.call("rows")
		if w < 4:
			var middle_: float = (all_[0].gap.x + all_[0].gap.y) / 2.0 if all_.size() == 1 else INF
			check(all_.size() == 1 and all_[0].many == [3, 3, 2, 1][w] and said.call("WE SAID NO...") and absf(middle_ - hero.position.x) >= 35.0 and absf(middle_ - hero.position.x) <= 81.0 and all_[0].gap.y - all_[0].gap.x >= 50.0,
				"those who are left say it all together, %d times, with a gap beside him (%d px)" % [all_[0].many if all_.size() else 0, absf(middle_ - hero.position.x)])
			hero.position = Vector2(middle_, 230)
			hero.hp = 1000
			hero.safe_until = 0
		else:
			check(all_.is_empty(), "(nobody is left who says it)")
		await until(func(): return it.kerbs[w].lit_at >= 0, 120)
		check(it.seats[w].lit and it.seats[w].does == Council.Seat.SITS and it.kerbs[w].lit_at >= 0, "he sits down, and there is light beside him")
		if w < 4:
			await until(func(): return it.state == "rest", 300)
			check(it.is_in_group("foe") and HollowVanguard.ROOM.grow(1).has_point(it.position) and group.call("rows").all(func(r): return r.goes_by()) and hero.hp == 1000, "(the next one only begins when that has gone by, and in the gap nothing has happened)")

	# whatever he is at when he is moved so far, it is over then
	var undone := []
	for m: Array in [[0, "staff", "staff_up"], [0, "staff", "staff"], [0, "staff", "back_up"], [0, "staff", "back"], [0, "staff", "ram_up"], [0, "staff", "ram"], [1, "no", "no_up"], [1, "no", "no"], [1, "no", "no_more"], [2, "hurl", "stalk"], [0, "own", "dig"], [0, "own", "out"], [0, "own", "looks"],
			[1, "own", "horns"], [1, "own", "charge"], [1, "own", "skids"], [1, "own", "again"], [2, "own", "goes_up"], [2, "own", "tide"], [3, "own", "hops"], [3, "own", "draws"], [3, "own", "keeps"], [3, "own", "howl"], [3, "own", "crouch"], [3, "own", "leap"], [3, "own", "lands"], [4, "own", "decree"], [4, "own", "stands"]]:
		await does.call(m[1], Vector2(120, 200 if m[1] != "own" else 250), m[0])
		hero.safe_until = never
		it.heckles_at = Game.now() + 200
		if m[2] in ["crouch", "leap", "lands"]:
			await until(func(): return it.state == "keeps", 200)
			hero.position = Vector2(110, it.border.position.y + (40.0 if m[2] != "lands" else -HollowVanguard.CLOSE - 1.0))
		await until(func(): return it.state == m[2], 600)
		await frames(60 if m[2] in ["tide", "stands"] else 3)
		if it.state != m[2]:
			undone.append([m, "never came"])
		it.said = true
		it.hp = it.least(m[0]) + 1
		it.take_hit(200, hero.position, blow)
		await frames(34)
		var still_: bool = ["hurls", "heckles", "rows", "surges", "tides", "wolves", "walls", "stones", "caves", "reeds", "shafts"].any(func(g): return not group.call(g).is_empty()) or group.call("borders").any(func(b): return b.went < 0) or it.marker.visible or it.pool.visible or not hero.visible or not it.sprite.visible \
			or it.sprite.position.y != 0.0 or not HollowVanguard.ROOM.grow(1).has_point(it.position)
		if not it.state in ["kneel", "kneels"] or still_:
			undone.append([m, it.state, ["hurls", "heckles", "rows", "surges", "tides", "wolves", "walls", "stones", "caves", "reeds", "shafts"].filter(func(g): return not group.call(g).is_empty())])
	check(undone.is_empty(), "whatever he is at when he is moved so far, it is over then %s" % ["" if undone.is_empty() else undone])

	# if Lio is beaten
	for m: Array in [[2, "tide", "tides"], [3, "howl", "wolves"], [4, "stands", "walls"], [0, "out", "stones"]]:
		await does.call("own", Vector2(120, 262), m[0])
		hero.safe_until = never
		await until(func(): return it.state == m[1], 400)
		await until(func(): return not group.call(m[2]).is_empty(), 100)
		hero.safe_until = 0
		hero.kb_px = 0
		hero.hp = 1
		hero.take_hit(5, Vector2(120, 220), HollowVanguard.HEAVY, 0)
		await frames(20)
		check(hero.dead and group.call(m[2]).is_empty() and not it.marker.visible, "if he is beaten they leave him alone (%s)" % m[2])
		hero.dead = false
		hero.play("idle")
	Game.hero_hp = 100

	# he who said nothing
	stands.call(Vector2(60, 130), 4, Vector2(120, 190))
	it.hp = it.least(4)
	hero.safe_until = never
	it._takes_the_floor(HollowVanguard.ELF)
	await frames(1)
	check(it.who == HollowVanguard.ELF and it.position == HollowVanguard.YOUNG and it.state == "still" and not it.is_in_group("foe") and it.seats[5].does == Council.Seat.EMPTY, "the last of them is there all at once, at the end of the road,")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full and full == part.call(1.0 / 6.0), "and no blow reaches him")
	await until(func(): return said.call("IT'S SHORTER WITH COMPANY."), 300)
	check(said.call("IT'S SHORTER WITH COMPANY.") and it.old.position == it.old.goal, "somebody comes who has walked this road for seventy years: IT'S SHORTER WITH COMPANY.")
	for n in 3:
		await until(func(): return it.stamped == n + 1 and it.slabs.size() > 0 and it.slab() == null, 300)
		if n == 0:
			y0 = it.old.position.y                                                               # (there he has found a place in its O)
	await frames(2)
	check(absf(it.old.position.y - y0) < 1.0 and it.old.waits, "he doesn't go alone,")
	hero.position = it.old.position + Vector2(-14, 4)
	await until(func(): return it.stamped == 4 and it.slab() == null, 200)
	var y1: float = it.old.position.y
	hero.position = it.old.position + Vector2(-14, 4)
	await frames(30)
	check(y1 - it.old.position.y > 10.0 and not it.old.waits, "but he does with somebody beside him (%d px in half a second)" % (y1 - it.old.position.y))
	# (what is marked is what is hit: the picture and the rule)
	var giant: Image = Game.tex(Council.SHEET % "giant").get_image()
	for i in 2:
		var differ := 0
		for y in range(-25, 27):
			for x in range(-41, 42):
				var hits_: bool = Council.Slab.on_it(i, Vector2(x, y))
				var inked := func(col: int, r: int) -> bool: return range(-r, r + 1).any(func(b): return range(-r, r + 1).any(func(a): return giant.get_pixel(col * 88 + 44 + x + a, i * 66 + 28 + y + b).a > 0.5))
				if hits_ and not (inked.call(3, 1) and inked.call(5, 0)) or not hits_ and inked.call(3, 0) and not range(-1, 2).any(func(b): return range(-1, 2).any(func(a): return Council.Slab.on_it(i, Vector2(x + a, y + b)))):
					differ += 1
		check(differ < 9, "what is marked is what is hit, and there it lies (%d pixels differ)" % differ)
	for how: String in ["in the O", "under it"]:
		it.old.position.y = 288.0
		var before_: int = it.stamped
		await until(func(): return it.stamped > before_ and Game.now() - it.slabs[0].born > 300, 400)
		var slab: Council.Slab = it.slabs[0]
		check(it.slabs.size() == 2 and it.slabs[1].position.y == slab.position.y - 60.0 and slab.letters.size() == 10 and slab.letters[0][0] - Council.Slab.A < Stage.LEFT and slab.letters[-1][0] + Council.Slab.A > Stage.RIGHT, "NO, NO, NO, from one edge of the screen to the other, and another row of it above,")
		again.call(slab.position + Vector2(Council.Slab.X[1] - (8.0 if how == "in the O" else 30.0), 2.0))
		check(slab.holds(hero.position) == (how == "under it"), "Lio stands %s," % how)
		await until(func(): return slab.landed, 120)
		check(Game.now() - slab.born >= Council.Slab.WARNS and it.old.position.distance_to(slab.position + Vector2(Council.Slab.X[1], 0)) < 6.0, "(the old man stands in the O: he knows where it comes down)")
		check(hero.hp == (1000 if how == "in the O" else 1000 - harm.call("giant")), "%s: %d" % [how, hero.hp])
	hero.safe_until = never
	it.old.position.y = 288.0
	it.hp = it.least(4)
	var shares := {}
	for n in 1500:
		if it.ending:
			break
		hero.position = it.old.position + Vector2(-14, 3)
		shares[it.hp] = true
		await frames(1)
	check(it.ending and it.hp == 0 and shares.size() >= 3 and it.old.position == HollowVanguard.BEFORE, "with every third of the way there is less in his way %s, and then they stand face to face" % [shares.keys()])
	check(it.state == "ends" and not it.is_in_group("foe"), "(nobody has struck him)")
	again.call(Vector2(81, 214))
	await until(func(): return it.slabs.size() == 1 and is_instance_valid(it.slabs[0]) and it.slabs[0].stays and it.slabs[0].landed, 200)
	await frames(2)
	var last_: Council.Slab = it.slabs[0]
	check(hero.hp == 1000 and last_.holds(hero.position), "once more it comes down, and does Lio nothing;")
	await until(func(): return said.call("YES."), 200)
	check(said.call("YES."), "YES.")
	await until(func(): return last_.turns_at >= 0 and Game.now() - last_.turns_at > 1000, 200)
	check(last_.shows[0].position == Vector2(Council.Slab.X[1], 0) and last_.shows[1].position == Vector2(Council.Slab.X[0], 0) and last_.shows.all(func(l_): return l_.frame % 10 == 9) and not last_.is_queued_for_deletion(), "and its letters change places, and are of light: ON")
	await until(func(): return it.anim == "elf_rise", 200)
	check(it.anim == "elf_rise" and it.kerbs[5].lit_at >= 0, "he gets up, in his own colours,")
	await until(func(): return group.call("lanterns").size() == 6, 200)
	check(group.call("lanterns").size() == 6 and not it.sprite.visible, "and six lanterns go up")
	await until(func(): return said.call("...GOODBYE."), 200)
	check(said.call("...GOODBYE.") and it.seats.all(func(s): return s.does == Council.Seat.EMPTY), "...GOODBYE.")
	await until(func(): return it.dome.visible and it.dome.frame == 4, 200)
	check(it.dome.visible and it.dome.frame == 4, "at the end of the road the dark opens")
	await until(func(): return it.dead, 200)
	await frames(2)
	check(it.dead and level().hud.title == "Shorter with company", "shorter with company")
	await wait_for("overworld.gd", 900)


func bargain() -> void:
	# a fight of its own: he has done it all by himself, so there is nobody behind him. Behind Lio there are six, each with a lamp, and they strike when he strikes. Nothing in it asks for an answer: he hits and runs, and so does Lio
	Game.return_area = "mae-house"
	Game.go("arena", "start", "shadow-lio")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: ShadowLio = get_tree().root.find_children("*", "", true, false).filter(func(n): return n is ShadowLio)[0]
	check(it.title == "Shadow Lio" and it.max_hp == ShadowLio.HP, "Shadow Lio has a fight of its own")
	hero.max_hp = 1000
	hero.hp = 1000
	var lies := Vector2(1, Lesson.FLAT)
	var harm := func(move: String) -> int: return roundi(it.damage * float(ShadowLio.HARM[move]))
	var part := func(share: float) -> int: return roundi(it.max_hp * share)
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var group := func(name_: String) -> Array: return get_tree().get_nodes_in_group(name_).filter(func(n): return not n.is_queued_for_deletion())
	await until(func(): return it.state == "waits", 300)
	await frames(2)
	check(level().blocks.get_children().filter(func(s): return s.shape.size.x <= 32 and s.shape.size.y <= 32).is_empty() and it._shut(Vector2(120, 90)) and not it._shut(Vector2(120, 102)), "there are no broken columns here, and from the dome on nobody goes")
	check(ShadowLio.ROOM.size.x == Stage.BROAD - 40 and level().blocks.get_children().all(func(s): return s.position.y - s.shape.size.y / 2.0 >= Stage.FOOT or s.position.y + s.shape.size.y / 2.0 <= Bargain.TOP or absf(s.position.x - Stage.MIDDLE) > Stage.BROAD / 2.0), "and to both sides the ground is open, to the edge of the screen")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full and not it.is_in_group("foe") and not it.sprite.visible and it.lamps.all(func(l): return not l.lit()), "at first there is only the dark, and six of ours,")
	var order := []
	for i in 6:
		await until(func(): return it.lamps[i].lit(), 60)
		order.append(range(6).filter(func(j): return it.lamps[j].lit()).size())
	check(order == [1, 2, 3, 4, 5, 6], "one light after the other,")
	await until(func(): return it.book.visible, 60)
	check(it.book.visible and not it.sprite.visible, "then it comes down, and turns its own pages:")
	await until(func(): return said.call("HELLO,"), 90)
	check(said.call("HELLO,") and it.get_parent().get_children().any(func(n): return n is Bargain.Name), "HELLO, and his name in red.")
	await until(func(): return it.sprite.visible, 90)
	check(it.anim == "form" and it._drawing(false) == 0, "What then runs off the pages stands up")
	var began := Game.now()
	await until(func(): return it.state == "rest", 200)
	check(it.is_in_group("foe") and it.sprite.visible and it.shadow.visible and Game.now() - began < 1800 and hero.hp == 1000, "and is Lio, if he had said yes")
	it._rest(1000000)
	it.help_at = 1 << 40
	hero.safe_until = never
	var kinds := {}
	for tex: Texture2D in [it.base_sheet] + it.pages.filter(func(p): return p.resource_path.contains("shadow-lio")):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 11):
			for x in range(0, img.get_width(), 11):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of his pictures is half there %s" % [kinds.keys()])
	var all_said := "".join(ShadowLio.SAID.values()) + "".join(ShadowLio.NAMES.values())
	check(Array(all_said.replace(" ", "").split("")).all(func(ch): return ch in Birthday.LETTERS) and Game.tex(Birthday.SHEET % "word").get_width() == 12 * Birthday.LETTERS.length(), "there is a letter for all that is said")
	var marks: Dictionary = it.info["marks"]
	check(marks.keys().all(func(a): return marks[a].size() == 8 and marks[a].all(func(d): return d.split(" ").size() == int(it.info["anims"][a][1]))) and range(6).all(func(i): return marks["idle"].any(func(d): return not d.substr(i * 4, 4).begins_with("."))), "every drawing says where his cracks are")
	check(ShadowLio.OWN.values().all(func(o): return it.info["anims"].has(o[2]) and o[3].all(func(f): return f < int(it.info["anims"][o[2]][1]))), "and whatever he does is drawn")
	check(ShadowLio.NAMES.size() == 5 and ShadowLio.TURNS.all(func(t): return ShadowLio.NAMES.keys().all(func(m): return m in t)) and ["button", "tile", "number", "vision", "paint"].all(func(p): return not ResourceLoader.exists("res://assets/sprites/" + Bargain.SHEET % p)), "five moves, and all of them come in both halves; there is no button to press, and nothing to answer")

	var stands := func(his: Vector2, at := Vector2(120, 180), second := false) -> void:       # as at the beginning of a move; and none of the six comes
		it._off()
		for g: String in ["words", "inks", "rains", "volleys", "twins", "doubles", "seas", "flames"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.remove_from_group("foe")
				n.queue_free()
		for i in 6:
			it.rests[i] = 1 << 40
			it.lamps[i].bends_until = 0
			it.mates[i].position = it.mates[i].home
			it.mates[i].turns("stands")
			it.cracks.since[i] = -1
		it.second = second
		it.ending = false
		it.times = 0
		it.count = 0
		it.help_at = 0
		it.stop_until = 0
		it.hp = it.max_hp / 2 if second else it.max_hp
		it.position = at
		it.velocity = Vector2.ZERO
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.swing = {}
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.stop_until = 0
		hero.kb_px = 0
		hero.hp = 1000
		it._face((his - at) / lies)
		it.dir = it.aim
	var does := func(move: String, his: Vector2, at := Vector2(120, 180), second := false) -> void:
		stands.call(his, at, second)
		await frames(1)
		it.turn_i = ShadowLio.TURNS[int(second)].find(move)
		it._next(hero)
		check(it.attack == move and it.state != "rest", "(%s)" % move)
	var again := func(his: Vector2) -> void:                                                   # Lio is well again, and there
		hero.position = his
		hero.safe_until = 0
		hero.kb_px = 0
		hero.hurt_until = 0
		hero.hp = 1000
	var friends := func() -> void:                                                              # and now they can
		it.help_at = 0
		for i in 6:
			it.rests[i] = 0

	# behind Lio there are six
	stands.call(Vector2(120, 206))
	friends.call()
	full = it.hp
	it.take_hit(10, hero.position, blow)
	var who := range(6).filter(func(i): return it.mates[i].does != "stands")
	check(it.hp == full - 10 and who.size() == 1 and who[0] in [2, 5] and it.mates[who[0]].does == "comes", "Lio strikes him; and whoever of the six stands behind him comes running,")
	var one: int = who[0]
	await until(func(): return it.mates[one].struck, 60)
	check(it.hp == full - 10 - part.call(ShadowLio.SHARE) and it.cracks.since[one] >= 0 and absf(Lesson.far(it.mates[one].position, it.position) - Bargain.Mate.BESIDE) < 2.0 and it.mates[one].position.y < it.position.y and it.state == "rest", "and strikes, too, on the other side of him, and leaves a crack in the colour of that light")
	it.take_hit(10, hero.position, blow)
	check(range(6).filter(func(i): return it.mates[i].does != "stands") == [one], "(not all of them at once:)")
	await until(func(): return it.mates[one].does == "stands", 200)
	check(it.mates[one].position == Bargain.HOMES[one] and int(it.rests[one]) - Game.now() > 5000, "then back to the lamp, to get his breath.")
	stands.call(Vector2(300, 250), Vector2(0, 212))
	await frames(2)
	check(it.mates.all(func(m): return m.does == "stands"), "(none of them comes while he is out of breath)")
	friends.call()
	await frames(2)
	check(it.mates[0].does == "comes", "Whom he himself comes too near strikes without being asked")

	# where he is open
	for g: String in ShadowLio.GAPES:
		stands.call(Vector2(120, 206))
		friends.call()
		it.help_at = 1 << 40
		it.attack = "end"
		it._enter(g)
		await frames(1)
		it.take_hit(10, hero.position, blow)
		check(it.mates.any(func(m): return m.does == "comes"), "(%s)" % g)
		await until(func(): return it.state == "reels", 60)
		check(it.state == "reels", "where his sword is stuck, or his lantern empty, that is too much for him: he reels")
	await until(func(): return it.state == "dazed", 60)
	full = it.hp
	for i in 6:
		it.rests[i] = 1 << 40
	it.take_hit(10, hero.position, blow)
	check(it.hp == full - 14, "and as long as he does, a blow is worth more.")
	await until(func(): return it.marker.visible, 90)
	var red_at := Game.now()
	check(it.marker.visible and it.marker.radius == ShadowLio.BURST and it.marker.holds(hero.position), "But then it boils in his cracks,")
	again.call(it.position + Vector2(40, 10))
	await until(func(): return it.state == "rest", 90)
	check(Game.now() - red_at > 780 and hero.hp == 1000 - harm.call("burst"), "and out of them, all round him")
	stands.call(Vector2(120, 206))
	it._enter("dazed")
	await until(func(): return it.marker.visible, 90)
	hero.position = it.position + Vector2(ShadowLio.BURST + 6.0, 0)
	await until(func(): return it.state == "rest", 90)
	check(hero.hp == 1000, "(whoever is off by then is well)")

	# No More Waiting
	await does.call("waiting", Vector2(260, 262))
	check(it.state == "stalk", "No more waiting: he comes,")
	await until(func(): return it.state == "gathers", 60)
	await until(func(): return Game.now() - it.state_at > 0.32 * float(ShadowLio.OWN["gathers"][0]), 30)
	var run_way := it.way
	red_at = Game.now()
	var there := it.marker
	check(there.visible and there.radius == ShadowLio.RUSH and there.holds(hero.position) and there.line.length() > (hero.position - it.position).length() + 20.0, "and all the way through where Lio stands, and on, is red.")
	await until(func(): return it.state == "dash", 60)
	await until(func(): return hero.hp < 1000, 30)
	check(it.way == run_way and Game.now() - red_at > 380 and hero.hp == 1000 - harm.call("rush"), "He runs there;")
	var ran: Array = group.call("inks").filter(func(n): return n is Bargain.Ink)
	check(ran.size() == 1 and ran[0].brush and ran[0].broad == ShadowLio.RUSH and ran[0].way.dot(run_way) > 0.999, "and what he leaves behind him is ink.")
	await until(func(): return it.state == "cut", 120)
	again.call((it.goal + it.way * 80.0 * lies).round())
	await until(func(): return it.struck, 20)
	check(hero.hp == 1000 - harm.call("cut") and is_equal_approx(there.radius, ShadowLio.CUT[0]) and is_equal_approx(there.wide, deg_to_rad(ShadowLio.CUT_WIDE)), "There he cuts, as far as three steps,")
	again.call((it.position - it.way * 30.0 * lies).round())
	var first_way := it.way
	await until(func(): return it.state == "back", 60)
	check(it.way.dot(first_way) < -0.5 and there.visible and is_equal_approx(there.radius, ShadowLio.CUT[1]), "and cuts back, at where Lio is by now;")
	hero.position = (it.position - it.way * 30.0 * lies).round()
	await until(func(): return it.struck, 20)
	check(hero.hp == 1000, "whoever is behind him is not hit,")
	await until(func(): return it.state == "swing", 60)
	hero.position = it.position + Vector2(9, 6)
	await until(func(): return it.struck, 20)
	check(hero.hp == 1000 and there.hole == ShadowLio.RING[0] and there.radius == ShadowLio.RING[1], "then he swings the lantern once round himself: at his feet it goes over one's head,")
	stands.call(Vector2(120, 216))
	it._enter("swing_up")
	there.mark(it.position, ShadowLio.RING[1])
	there.hole = ShadowLio.RING[0]
	await until(func(): return it.state == "swing", 40)
	hero.position = it.position + Vector2(-120, 0)
	await until(func(): return it.struck, 20)
	check(hero.hp == 1000 - harm.call("swing"), "four steps away it doesn't")
	await until(func(): return it.state == "rest", 60)
	check(it.state == "rest", "(that is all, at first:)")
	await does.call("waiting", Vector2(150, 262), Vector2(120, 180), true)
	hero.safe_until = never
	var seen_ := []
	for n in 700:
		await frames(1)
		if seen_.is_empty() or seen_[-1] != it.state:
			seen_.append(it.state)
		if it.state == "rest":
			break
	check(seen_.count("cut") == 2 and seen_.count("back") == 2 and seen_.count("swing") == 2 and seen_.count("dash") >= 1, "later on he does all of it once more")

	# Your Friends Will Fall
	await does.call("fall", Vector2(160, 246))
	await until(func(): return it.state == "pour_up", 60)
	await frames(1)
	var fire := it.sea
	check(it.position == Bargain.MID and it.raised.size() == 3 and it.raised.all(func(i): return it.mates[i].does == "holds" and it.lamps[i].high) and fire.ways.size() == 3, "Your friends will fall: he stands in the middle, and three hold their lamps up against it.")
	var spared := 0
	var red_ := 0
	var right := true
	for y in range(95, 304, 6):
		for x in range(Stage.LEFT + 2, Stage.RIGHT, 6):
			var p := Vector2(x, y)
			spared += int(fire.spared(p))
			red_ += int(fire.holds(p))
			right = right and fire.holds(p) != it.raised.any(func(i): return Bargain.shades(it.position, Bargain.LAMPS[i], p)) and not fire.holds(Vector2(x, 90))
	check(right and spared > 200 and red_ > 2 * spared, "The whole place is red, but for the long shadows that he throws himself (%d of %d)" % [red_, red_ + spared])
	hero.position = Vector2(-150, 270) if fire.holds(Vector2(-150, 270)) else Vector2(-150, 130)
	check(fire.holds(hero.position), "(Lio is in none of them)")
	red_at = Game.now()
	await until(func(): return hero.hp < 1000, 120)
	var ran_for := Game.now() - fire.landed_at
	check(hero.hp == 1000 - harm.call("fire") and absf(ran_for - Lesson.far(it.position, hero.position) / Bargain.Sea.RUNS) < 40.0, "It is black fire, and it runs out from him over all there is,")
	var all_flames: Array = group.call("flames").reduce(func(sum, f): return sum + f.those, [])
	var bare := 0
	for y in range(108, 296, 12):
		for x in range(Stage.LEFT + 12, Stage.RIGHT - 10, 12):
			var p := Vector2(x, y)
			if fire.holds(p) and not [Vector2(12, 0), Vector2(-12, 0), Vector2(0, 8), Vector2(0, -8)].any(func(o): return fire.spared(p + o)) and Lesson.far(p, it.position) > 34.0 and not all_flames.any(func(f): return absf(f[0].x - p.x) < 22.0 and absf(f[0].y - p.y) < 17.0):
				bare += 1
	check(all_flames.size() > 250 and all_flames.all(func(f): return fire.holds(f[0])) and bare == 0, "all that was red burns, and nothing else (%d flames)" % all_flames.size())
	check(it.lamps.all(func(l): return l.bends_until > Game.now() - 400) and it.lamps.all(func(l): return l.lit()), "the six lights bend, and hold.")
	await until(func(): return it.times == 2 and it.sea != null, 90)
	check(it.raised.size() == 2 and it.sea.ways.size() == 2, "Then two of them hold,")
	hero.position = Vector2(Bargain.MID + it.sea.ways[0] * 60.0 * lies).round()
	hero.safe_until = 0
	hero.hp = 1000
	await until(func(): return it.times == 3 and it.sea != null, 150)
	check(it.raised.size() == 1 and it.sea.ways.size() == 1 and it.sea.holds(hero.position), "then one: and never the one in whose shadow Lio stands.")
	hero.position = Vector2(Bargain.MID + it.sea.ways[0] * 60.0 * lies).round()
	await until(func(): return it.state == "empty", 150)
	check(it.state == "empty" and hero.hp == 1000 and it.lio_in < 0 and it.raised.is_empty(), "Whoever is in the right one each time is well; and then his lantern is empty")
	seed(3)
	for second: bool in [false, true]:
		stands.call(Vector2(120, 250), Bargain.MID, second)
		var far_ := 0.0
		var still_ := 0
		for n in 160:
			it.times = randi() % int(ShadowLio.HOLDS[int(second)])
			it.place_i = randi() % 6
			hero.position = Vector2(randf_range(Stage.LEFT + 6, Stage.RIGHT - 6), randf_range(96, 298)) if it.times == 0 else (Bargain.MID + Bargain.way_to(Bargain.LAMPS[randi() % 6], Bargain.MID) * randf_range(8, 230) * lies)
			it._pours(hero)
			far_ = maxf(far_, it.sea.ways.map(func(w): return Bargain.to_shade(it.position, w, hero.position)).min())
			still_ += int(it.sea.spared(hero.position))
			it.sea.queue_free()
		check(far_ <= float(ShadowLio.WALKS[int(second)]) + 24.0 and still_ < 70, "wherever Lio is, there is one that he can get to in time (%.0f px; %d of 160 times it is his own)" % [far_, still_])
	it._rest(1000000)
	for second: bool in [false, true]:
		await does.call("fall", Vector2(160, 246), Vector2(120, 180), second)
		hero.safe_until = never
		await until(func(): return it.state == "empty", 600)
		check(it.times == ShadowLio.HOLDS[int(second)], "(%d times)" % it.times)

	# Just Like You
	await does.call("mirror", Vector2(170, 250))
	await until(func(): return it.state == "mirrors", 60)
	await frames(1)
	check(it.position.distance_to(Vector2(70, 130)) < 2.0 and it.marker.aims and it.marker.radius == ShadowLio.BAND, "Just like you: he stands where Lio stands, on the other side of the middle,")
	hero.touch_move = Vector2.RIGHT
	await frames(24)
	hero.touch_move = Vector2.ZERO
	check(hero.position.x > 190.0 and it.position.distance_to(Bargain.MID * 2.0 - hero.position) < 6.0, "and goes as he goes.")
	var his: Array = group.call("doubles")
	check(his.size() == 1, "And Lio's own shadow gets up where he stood,")
	await until(func(): return his[0].up(), 60)
	check(his[0].up() and his[0].is_in_group("foe") and his[0].position == it.then_at(Game.now() - his[0].late)[1] and his[0].sprite.texture == hero.sprite.texture, "and runs after him, in his own steps;")
	hero.safe_until = never
	await until(func(): return it.state == "mirror_up", 60)
	again.call(hero.position)
	hero.safe_until = never
	var from_ := it.position
	var to_ := from_ + it.way * it.run * lies
	check(not it.marker.aims and it.marker.holds(hero.position) and it.marker.holds(Bargain.MID) and (to_.x < Stage.LEFT + 24.0 or to_.x > Stage.RIGHT - 24.0 or to_.y < 98.0 or to_.y > 288.0), "what lies between them, and on to the edge of the place, he marks,")
	red_at = Game.now()
	await until(func(): return it.struck, 90)
	var cut_: Array = group.call("inks").filter(func(n): return n is Bargain.Ink)
	check(Game.now() - red_at > 640 and it.position == from_ and cut_.size() == 1 and cut_[0].broad == ShadowLio.BAND and cut_[0].holds(hero.position), "and cuts, with a stroke of ink")
	stands.call(Vector2(170, 250), Vector2(70, 130))
	it.attack = "mirror"
	it._enter("mirrors")
	await until(func(): return it.state == "mirror_up", 60)
	await until(func(): return it.struck, 90)
	check(hero.hp == 1000 - harm.call("mirror"), "whoever stays there is struck;")
	await until(func(): return it.state == "mirror_up", 90)
	var aside: Vector2 = it.way.orthogonal() * (ShadowLio.BAND + 3.0) * lies
	again.call((hero.position + (aside if Rect2(Stage.LEFT + 8, 96, Stage.BROAD - 16, 200).has_point(hero.position + aside) else -aside)).round())
	await until(func(): return it.struck, 90)
	check(hero.hp == 1000, "a step to the side and he misses")
	for second: bool in [false, true]:
		await does.call("mirror", Vector2(150, 250), Vector2(120, 180), second)
		hero.safe_until = never
		await until(func(): return group.call("doubles").all(func(d): return d.up()), 120)
		check(group.call("doubles").size() == int(second) + 1 and group.call("doubles").all(func(d): return d.up()), "(%d of them on his heels)" % (int(second) + 1))
		await until(func(): return it.state == "rest", 900)
		check(it.times == ShadowLio.CUTS[int(second)], "(%d times)" % it.times)
		await frames(20)
		check(group.call("doubles").is_empty(), "(and then it is gone)")
	check(Lesson.far(it.mirrored(Bargain.MID), Bargain.MID) > 26.0, "(in the very middle they don't stand in each other)")
	stands.call(Vector2(60, 240), Vector2(330, 130))
	it.trails = true
	Bargain.Double.follows(it, 740, 0)
	var d: Bargain.Double = group.call("doubles")[0]
	hero.touch_move = Vector2.RIGHT
	await frames(100)
	check(hero.hp == 1000 and d.up() and absf(hero.position.x - d.position.x - 0.74 * Hero.SPEED) < 5.0 and d.wet.holds(d.position - Vector2(20, 0)) and d.reds.holds(d.position + Vector2(24, 0)) and not d.reds.holds(hero.position + Vector2(8, 0)), "As long as Lio runs it doesn't reach him; what lies before it is red, and behind it the ink is wet.")
	hero.touch_move = Vector2.LEFT
	await until(func(): return hero.hp < 1000, 60)
	hero.touch_move = Vector2.ZERO
	check(hero.hp == 1000 - harm.call("double") and d.wet.holds(hero.position), "Back the way he came he runs into it")
	again.call(d.position + Vector2(70, 20))
	hero.safe_until = never
	d.take_hit(4, hero.position, blow)
	check(d.born < 0 and not d.visible and not d.is_in_group("foe") and d.reds.at.is_empty() and d.wet.at.is_empty(), "One blow, and it is a spot on the floor;")
	red_at = Game.now()
	await until(func(): return d.up(), 160)
	check(d.up() and Game.now() - red_at > 1600, "but it gets up again")

	# I Can End This Now
	await does.call("end", Vector2(120, 262), Vector2(120, 170))
	hero.safe_until = never
	var last_ := 0.0
	for n in 4:
		await until(func(): return it.state == "counts" and it.count == n, 120)
		await frames(4)
		check(it.flood.long > last_ and it.flood.long == Bargain.Ink.LONG[n] and it.flood.broad == Bargain.Ink.WIDE[n] and it.book.page == n and it.lines.level == n and it.flood.visible, "I can end this now: the Book writes, and he strikes; further each time (%d px)" % int(it.flood.long))
		last_ = it.flood.long
		if n == 1:
			check(it.book.goal == it.position + Vector2(Bargain.Book.NEAR, 0), "(it is at his side)")
		await until(func(): return it.struck and it.state == "fell", 200)
		check(it.book.page == 5 and it.lines.level < 0 and group.call("inks").any(func(i): return i is Bargain.Ink and not i.brush and i.long == Bargain.Ink.LONG[n] and i.broad == Bargain.Ink.WIDE[n]), "then the page is white, and all that was written on it runs over the floor;")
	var words_: Array = group.call("inks").reduce(func(sum, i): return sum + i.get_children().filter(func(q): return q is Bargain.End), [])
	check(words_.size() == 1, "and in the last one lie two words")
	check(range(32).all(func(a):
		var w := Vector2.from_angle(a * TAU / 32.0)
		var at := range(7).filter(func(k): return k != 3).map(func(k): return Bargain.End.place(w, k))
		return range(5).all(func(k): return at[k + 1].x > at[k].x + 14.0 or at[k + 1].y > at[k].y + 14.0) and at.all(func(p): return Bargain.Ink.half_at(((p / lies) as Vector2).dot(w), 480.0, 98.0) > absf(((p / lies) as Vector2).cross(w)))), "(which lie in the ink, and can be read, whichever way it runs)")
	await until(func(): return it.state == "stuck", 60)
	check(it.state == "stuck" and group.call("rains").size() == 2, "His sword is stuck; and what was flung up comes down again")
	await until(func(): return it.state == "rest", 120)
	var pages_ := Game.tex(Bargain.SHEET % "writes").get_image()
	var light := range(4).map(func(n): return range(24, 32).reduce(func(sum, x): return sum + pages_.get_pixel(72 + x, n * 80 + 34).get_luminance() / 8.0, 0.0))        # (before it writes)
	check(light[0] > light[1] and light[1] > light[2] and light[2] > light[3] and light[0] > 5.0 * light[3], "(the pages are darker each time: %s)" % [light.map(func(q): return snappedf(q, 0.01))])
	check(not ResourceLoader.exists("res://assets/sprites/" + Bargain.SHEET % "blade"), "(his sword stays as long as it is in his hand)")
	check(is_equal_approx(Bargain.Ink.half_at(0.0, 480.0, 98.0), 26.0) and Bargain.Ink.half_at(240.0, 480.0, 98.0) == 62.0 and Bargain.Ink.half_at(450.0, 480.0, 98.0) > 90.0 and Bargain.Ink.half_at(480.0, 480.0, 98.0) < 0.01, "(a stroke is a broad row where it leaves him, and broader and broader)")
	await until(func(): return it.book.page < 0 and it.book.at.y == Bargain.Book.AT.y, 160)
	check(it.book.page < 0 and it.book.at.y == Bargain.Book.AT.y, "(and the Book goes back to its place)")
	await does.call("end", Vector2(120, 240), Vector2(120, 170))
	await until(func(): return it.struck and it.state == "fell", 200)
	check(hero.hp == 1000 - harm.call("thrown"), "whoever stands in it is struck,")
	for n in 3:
		await until(func(): return it.state == "counts" and it.count == n + 1, 120)
	again.call(it.position + it.way * 60.0 * lies)
	await until(func(): return it.state == "full", 90)
	var held := it.flood.way
	red_at = Game.now()
	await until(func(): return it.struck, 120)
	check(it.flood.way == held and Game.now() - red_at > 800 and hero.hp == 1000 - harm.call("fell"), "by the last one harder;")
	await does.call("end", Vector2(120, 240), Vector2(120, 170))
	await until(func(): return it.state == "counts" and Game.now() - it.state_at > 330, 90)
	held = it.flood.way
	hero.position = (it.position + it.flood.way.orthogonal() * 60.0 * lies).round()
	await until(func(): return it.struck and it.state == "fell", 200)
	check(it.flood.way == held and hero.hp == 1000, "but from half its time on it no longer turns: one can go")
	await does.call("end", Vector2(330, 262), Vector2(-60, 130))
	await until(func(): return it.state == "closes", 60)
	from_ = it.position
	await until(func(): return it.state == "counts", 60)
	check(it.position.distance_to(from_) > 80.0 and Lesson.far(it.position, hero.position) > 55.0, "and whoever is too far off has him near first")

	# what comes down
	stands.call(Vector2(200, 240))
	seed(11)
	var fair := true
	var least_ := 99
	var way_out := 0.0
	for n in 60:
		hero.position = Vector2(randf_range(Stage.LEFT + 10, Stage.RIGHT - 10), randf_range(98, 296)).round()
		var at: Array = it.shower(9)
		least_ = mini(least_, at.size())
		fair = fair and at[0] == hero.position and range(at.size()).all(func(i): return range(i).all(func(j): return Lesson.far(at[i], at[j]) > 77.0))
		var best := INF
		for a in 24:
			for r in [16.0, 28.0, 41.0, 54.0, 68.0]:
				var p: Vector2 = hero.position + Vector2.from_angle(a * TAU / 24.0) * r * lies
				if Rect2(Stage.LEFT + 5, 94, Stage.BROAD - 10, 208).has_point(p) and not at.any(func(q): return Lesson.far(p, q) <= ShadowLio.DROP):
					best = minf(best, p.distance_to(hero.position))
		way_out = maxf(way_out, best)
	check(fair and least_ >= 6 and way_out < 45.0, "One drop comes down where Lio is, others all round him, and there is always a way out (%d, %.0f px)" % [least_, way_out])
	hero.position = Vector2(200, 240)
	Bargain.Rain.comes(it, func(): return [Vector2(200, 240), Vector2(60, 200), Vector2(120, 60)], 100, 700, 40.0)
	var r: Bargain.Rain = group.call("rains")[0]
	await until(func(): return not r.reds.at.is_empty(), 30)
	red_at = Game.now()
	check(r.reds.at.size() == 2 and r.reds.holds(Vector2(236, 240)) and not r.reds.holds(Vector2(243, 240)) and not r.reds.holds(Vector2(120, 92)), "(none of them beyond the floor)")
	hero.position = Vector2(236, 240)
	await until(func(): return r.done_at >= 0, 90)
	await frames(1)
	check(Game.now() - red_at > 660 and hero.hp == 1000 - harm.call("rain"), "whoever is in the red is struck")
	Bargain.Rain.comes(it, func(): return [Vector2(200, 240)], 0, 700, 40.0)
	again.call(Vector2(243, 240))
	await frames(60)
	check(hero.hp == 1000 and group.call("rains").is_empty(), "and nobody else")

	# I Am Enough
	await does.call("enough", Vector2(120, 250))
	await until(func(): return group.call("twins").size() == 6, 90)
	var six: Array = group.call("twins")
	check(six.size() == 6 and six.all(func(o): return ShadowLio.ROOM.grow(1).has_point(o.at) and Lesson.far(o.at, hero.position) > 60.0), "I am enough: his six shadows tear loose, and run to six places round Lio,")
	await until(func(): return it.state == "gone", 60)
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(not it.sprite.visible and not it.is_in_group("foe") and it.hp == full and not it.casts(), "he himself is gone;")
	await until(func(): return six.any(func(o): return is_instance_valid(o) and o.up()), 60)
	var up_: Array = six.filter(func(o): return o.up())
	check(up_.size() == 2 and up_.all(func(o): return o.is_in_group("foe")) and six.filter(func(o): return o.does == "lies").size() >= 2, "two of them get up,")
	var volley: Bargain.Volley = group.call("volleys").filter(func(v): return v.stands and v.ran_at < 0)[0]
	check(volley.lanes.ways.size() == 2 and volley.lanes.holds(hero.position) and up_.all(func(o): return o.reach >= Lesson.far(o.at, hero.position) - 1.0 or not Rect2(ShadowLio.ROOM.grow(-2)).has_point(o.at + o.way * (o.reach + 4.0) * lies)), "and their ways, right through where Lio stands, are red")
	up_[0].take_hit(10, hero.position, blow)
	check(it.hp == full - part.call(ShadowLio.PART) and up_[0].dead, "One blow and such a one falls apart; and it costs him something.")
	await frames(2)
	check(volley.lanes.ways.size() == 1, "(Then its way is no longer red)")
	hero.safe_until = 0
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("twin") and up_[1].does == "runs", "The other one runs, and strikes")
	again.call(hero.position)
	hero.safe_until = never
	await until(func(): return it.state == "plunges", 260)
	check(it.state == "plunges" and six.all(func(o): return not is_instance_valid(o) or o.dead or o.does != "lies"), "and two more, and two more;")
	await until(func(): return Game.now() - it.state_at > 0.24 * float(ShadowLio.OWN["plunges"][0]), 30)
	var under := it.marker.position
	red_at = Game.now()
	check(it.marker.radius == ShadowLio.PLUNGE and Lesson.far(under, it.kept(hero.position)) < 2.0 and not it.sprite.visible, "last he himself, from above.")
	await until(func(): return group.call("volleys").is_empty(), 40)
	again.call(Vector2(under + Vector2(ShadowLio.PLUNGE - 4.0, 0)))
	await until(func(): return it.sprite.visible, 60)
	check(it.sprite.position.y < -100.0 or it.sprite.offset.y < -100.0 or it.sprite.global_position.y < it.global_position.y - 100.0, "One sees him come,")
	await until(func(): return it.state == "crashes" and it.struck, 60)
	check(Game.now() - red_at > 560 and it.position == under and hero.hp == 1000 - harm.call("plunge"), "and where he comes down it splashes far round him")
	await until(func(): return it.state == "plunged", 60)
	check(it.state == "plunged" and it.is_in_group("foe") and group.call("rains").size() == 1, "And then he has to get his sword out of the ground")
	await does.call("enough", Vector2(120, 210), Vector2(120, 140), true)
	hero.safe_until = never
	await until(func(): return it.state == "gone" and it.times == 1, 400)
	var star: Bargain.Volley = group.call("volleys")[-1]
	await until(func(): return star.lanes.ways.size() == 6, 60)
	await until(func(): return Game.now() - star.born > 0.25 * star.takes, 40)
	var gaps := range(48).filter(func(a): return not star.lanes.holds(hero.position + Vector2.from_angle(a * TAU / 48.0) * 62.0 * lies)).size()
	check(star.lanes.ways.size() == 6 and star.takes == ShadowLio.STAR and star.lanes.holds(hero.position) and gaps >= 6, "Later on all six of them run at once; two steps off one is between them (%d of 48)" % gaps)
	await until(func(): return it.state == "crashes" and it.struck, 300)
	await frames(2)
	var flung: Array = group.call("rains").filter(func(q): return not q.falls)
	check(flung.size() == 1 and flung[0].reds.at.size() >= 5 and flung[0].reds.at.all(func(p): return absf(Lesson.far(p, it.position) - ShadowLio.FLUNG[0]) < 1.0), "and where he comes down it bursts up all round him, once more")

	# what is red and what is struck are the same
	stands.call(Vector2(120, 240))
	var lanes := Bargain.Lanes.new()
	lanes.lies([[Vector2(20, 200), Vector2(1, 0), 200.0], [Vector2(120, 110), Vector2(0, 1), 200.0]])
	check(lanes.holds(Vector2(20, 200)) and lanes.holds(Vector2(219, 200)) and not lanes.holds(Vector2(222, 200)) and lanes.holds(Vector2(60, 200 + 16)) and not lanes.holds(Vector2(60, 200 + 18)) and lanes.holds(Vector2(146, 130)) and not lanes.holds(Vector2(149, 130)), "a way is 54 px broad, and flat, as the ground is")
	lanes.free()
	check([Bargain.Ink.NARROW, ShadowLio.RUSH, ShadowLio.BAND, Bargain.Lanes.BROAD, Bargain.Double.STEPS].all(func(w): return 2.0 * w >= 32.0), "(nothing of his strikes along a thin line)")

	# if Lio is beaten
	for m: Array in [["end", "counts"], ["enough", "gone"], ["fall", "pour_up"], ["mirror", "mirror_up"]]:
		await does.call(m[0], Vector2(150, 262))
		hero.safe_until = never
		await until(func(): return it.state == m[1], 400)
		await frames(12)
		hero.safe_until = 0
		hero.hp = 1
		hero.take_hit(5, Vector2(120, 220), ShadowLio.HEAVY, 0)
		await frames(30)
		check(hero.dead and it.raised.is_empty() and not it.flood.visible and it.lines.level < 0 and not it.marker.visible and ["seas", "rains", "volleys", "twins", "doubles", "flames"].all(func(g): return group.call(g).is_empty()), "if he is beaten it is over (%s)" % m[0])
		hero.dead = false
		hero.play("idle")

	# at half his strength
	stands.call(Vector2(170, 240))
	it.hp = it.max_hp / 2 + 5
	it.take_hit(40, hero.position, blow)
	check(it.hp == it.max_hp / 2, "At half his strength it is enough for now:")
	await until(func(): return it.state == "swells", 90)
	await frames(1)
	check(it.position == Bargain.MID and said.call("NO MORE ASKING.") and it.second and it.is_in_group("foe"), "NO MORE ASKING.")
	var bursts: Array = group.call("rains")
	check(bursts.size() == 4 and bursts.all(func(b): return not b.falls and b.move == "swell"), "All his ink bursts out of him,")
	hero.position = Vector2(150, 195)
	hero.safe_until = 0
	hero.hp = 1000
	var landed := []
	var rings := []
	for n in 130:
		if rings.size() == bursts.size():
			break
		await frames(1)
		for b in bursts:
			if is_instance_valid(b) and b.done_at >= 0 and not b in landed:
				landed.append(b)
				rings.append([b.reds.at.size(), roundi(Lesson.far(b.reds.at[0], it.position)), b.done_at - b.born])
				if landed.size() == 1:
					check(hero.hp == 1000 - harm.call("swell"), "first where he stands,")
					hero.safe_until = never
	check(rings.size() == 4 and rings.all(func(q): return q[2] >= 600) and range(4).all(func(i): return absf(rings[i][1] - float(ShadowLio.SWELLS[i][1])) < 1.5) and rings[1][0] == 8 and rings[3][0] >= 5, "then ring by ring, to the edge of the place %s" % [rings])
	await until(func(): return it.state == "rest", 90)
	check(it.half() == 1 and it.turn_i == 0 and it.hp == it.max_hp / 2 and ShadowLio.TURNS[1][0] == "enough", "and it goes on: he is enough")

	# the end: nobody has to say anything
	stands.call(Vector2(150, 220), Vector2(120, 180), true)
	it.hp = 6
	it.take_hit(40, hero.position, blow)
	await frames(2)
	check(it.ending and it.hp == 0 and it.state == "ends" and not it.is_in_group("foe") and not it.dead, "The last blow ends it.")
	await until(func(): return it.cracks.since.all(func(s): return s >= 0), 120)
	check(it.cracks.since.all(func(s): return s >= 0) and it.anim == "kneel" and it.mates.all(func(m): return m.does == "raised"), "On his knees he cracks, in the light of all six,")
	await until(func(): return it.anim == "crumble", 90)
	check(it.anim == "crumble" and it.mates.all(func(m): return m.does == "stands") and group.call("words").all(func(w): return not w.theirs), "and crumbles like dried ink")
	await until(func(): return not it.book.visible, 200)
	check(not it.book.visible and it.get_parent().get_children().any(func(n): return n is Bargain.Bird), "The Book shuts, and flutters off into the dark")
	var over_ := [false]
	it.died.connect(func(): over_[0] = true)
	await until(func(): return it.place.opens >= 0, 240)
	check(it.place.opens >= 0 and not over_[0], "Then the dome opens")
	await until(func(): return over_[0], 240)
	check(over_[0] and it.dead and it.place.seen >= 10 and hero.hp == 1000, "and there he sits.")


func throne() -> void:
	# the last fight. Nothing in it asks for an answer: he strikes and runs, and so does Lio. Lio's six friends run behind him, one after the other, and with his blows their lights come, too
	Game.return_area = "mae-house"
	Game.go("arena", "start", "hollow-keeper")
	await wait_for("arena.gd", 900)
	hero = get_tree().get_first_node_in_group("hero")
	var it: LastKeeper = get_tree().root.find_children("*", "", true, false).filter(func(n): return n is LastKeeper)[0]
	check(it.title == "The Hollow Keeper" and it.max_hp == LastKeeper.HP, "the Hollow Keeper has a last fight of his own")
	hero.max_hp = 1000
	hero.hp = 1000
	var lies := Throne.LIES
	var harm := func(move: String) -> int: return roundi(it.damage * float(LastKeeper.HARM[move]))
	var said := func(what: String) -> bool: return get_tree().get_nodes_in_group("words").any(func(n): return not n.is_queued_for_deletion() and n.text == what)
	var group := func(name_: String) -> Array: return get_tree().get_nodes_in_group(name_).filter(func(n): return not n.is_queued_for_deletion())
	var since := func() -> int: return Game.now() - it.state_at
	await until(func(): return it.state_at >= 0 and it.state == "sits", 300)
	await frames(4)
	var began := Game.now()
	check(level().blocks.get_children().filter(func(s): return s.shape.size.x <= 32 and s.shape.size.y <= 32).is_empty() and it._shut(Vector2(120, 94)) and not it._shut(Vector2(120, 108)), "there are no broken columns here, and up the steps to his throne nobody goes")
	check(LastKeeper.ROOM.size.x == Stage.BROAD - 44 and level().blocks.get_children().all(func(s): return s.position.y - s.shape.size.y / 2.0 >= Stage.FOOT or s.position.y + s.shape.size.y / 2.0 <= Throne.TOP or absf(s.position.x - Stage.MIDDLE) > Stage.BROAD / 2.0), "and to both sides the ground is open, to the edge of the screen")
	full = it.hp
	it.take_hit(40, hero.position, blow)
	check(it.hp == full and not it.is_in_group("foe") and not it.sprite.visible and it.seat.how == "sits" and it.mates.size() == 6 and it.mates.all(func(m): return m.does == "waits"), "He sits on his throne, and the six are here.")
	await until(func(): return said.call("YOU CAME BACK."), 60)
	check(said.call("YOU CAME BACK."), "YOU CAME BACK.")
	await until(func(): return said.call("I BROUGHT EVERYONE."), 120)
	check(it.seat.how == "looks" and group.call("words").any(func(w): return w.text == "I BROUGHT EVERYONE." and w.theirs), "I BROUGHT EVERYONE.")
	await until(func(): return it.state == "comes", 200)
	check(it.seat.how == "empty" and it.sprite.visible and it.mates.all(func(m): return m.does == "runs"), "He gets up,")
	await until(func(): return it.state == "rest", 120)
	check(it.position == Throne.DOWN and it.is_in_group("foe") and Game.now() - began < 4600 and hero.hp == 1000, "and comes down the steps")
	it._rest(1000000)
	hero.safe_until = never

	# how he is drawn
	var kinds := {}
	for tex: Texture2D in [it.base_sheet] + it.pages.filter(func(p): return p.resource_path.contains("hollow-keeper")):
		var img: Image = tex.get_image()
		for y in range(0, img.get_height(), 23):
			for x in range(0, img.get_width(), 23):
				kinds[roundi(img.get_pixel(x, y).a * 255.0)] = true
	check(it.pages.size() > 30 and kinds.size() == 2 and kinds.has(0) and kinds.has(255), "none of his pictures is half there %s" % [kinds.keys()])
	check(Array(("".join(LastKeeper.SAID.values()) + "".join(LastKeeper.NAMES.values())).replace(" ", "").split("")).all(func(ch): return ch in Birthday.LETTERS), "there is a letter for all that is said")
	var marks: Dictionary = it.info["marks"]
	check(marks.keys().all(func(a): return marks[a].size() == 8 and marks[a].all(func(d): return d.split(" ").size() == int(it.info["anims"][a][1]))), "every drawing says where his hands are, and his lantern")
	check(LastKeeper.OWN.values().all(func(o): return [o[1], "b_" + o[1]].all(func(a): return a.begins_with("b_") and not it.info["anims"].has(a) or o[2].all(func(f): return f < int(it.info["anims"][a][1])))), "whatever he does is drawn, in his armour and without it")
	check(LastKeeper.NAMES.size() == 6 and LastKeeper.NAMES.keys().all(func(m): return LastKeeper.TURNS.any(func(t): return m in t)) and LastKeeper.TURNS.all(func(t): return "home" in t), "six moves; his sword comes in every third of the fight")

	var stands := func(his: Vector2, at := Vector2(120, 180), third := 0) -> void:              # as at the beginning of a move; and none of the six comes
		it._off()
		for g: String in ["words", "halves", "onces", "arcs"]:
			for n in get_tree().get_nodes_in_group(g):
				n.remove_from_group(g)
				n.queue_free()
		it.third = third
		it.ending = false
		it.round_him = {}
		it.times = 0
		it.chain_i = 0
		it.help_at = 0
		it.stop_until = 0
		it.hp = roundi(it.max_hp * [1.0, 0.75, 0.4][third])
		it.position = at
		it.velocity = Vector2.ZERO
		it.hall.turns([Throne.Hall.ECLIPSE, Throne.Hall.DARK, Throne.Hall.GOLD][third])
		it.sky.turns(["eclipse", "dark", "gold"][third])
		for m in it.mates:
			m.lasts = 0
			m.at = Throne.HOMES[m.who]
			m.rests = 1 << 40
			m.joined = m.who
			m.turns("waits")
		it._rest(1000000)
		hero.set_physics_process(true)
		hero.position = his
		hero.velocity = Vector2.ZERO
		hero.touch_move = Vector2.ZERO
		hero.touch_attack = false
		hero.swing = {}
		hero.step_until = 0
		hero.safe_until = 0
		hero.hurt_until = 0
		hero.stop_until = 0
		hero.kb_px = 0
		hero.hp = 1000
		it._face((his - at) / lies)
		it.dir = it.aim
	var does := func(move: String, his: Vector2, at := Vector2(120, 180), third := 0) -> void:
		stands.call(his, at, third)
		await frames(1)
		it.turn_i = LastKeeper.TURNS[third].find(move)
		it._next(hero)
		check(it.attack == move and it.state != "rest", "(%s)" % LastKeeper.NAMES[move])
	var again := func(his: Vector2) -> void:                                                   # Lio is well again, and there
		hero.position = his
		hero.safe_until = 0
		hero.kb_px = 0
		hero.hurt_until = 0
		hero.hp = 1000
	var friends := func() -> void:                                                              # and now they run behind him
		it.help_at = 0
		for m in it.mates:
			m.rests = 0
			m.turns("runs")

	# Lio's friends run behind him
	stands.call(Vector2(-100, 250), Vector2(330, 130))
	friends.call()
	hero.safe_until = never
	await frames(150)
	hero.touch_move = Vector2.RIGHT
	var near := INF
	var close := INF
	var far := 0.0
	for n in 180:
		await frames(1)
		for m in it.mates:
			near = minf(near, m.position.distance_to(hero.position))
			far = maxf(far, m.position.distance_to(hero.position))
			close = minf(close, it.mates.filter(func(o): return o != m).map(func(o): return o.position.distance_to(m.position)).min())
	check(it.line.size() == 6 and near > 17.0 and close > 11.0 and far < 175.0, "Lio's friends run behind him, one after the other; none of them on top of him, nor of another (%.0f, %.0f, %.0f px)" % [near, close, far])
	check(it.line[0].position.x < hero.position.x - 20.0 and it.line[5].position.x < it.line[0].position.x - 40.0 and it.mates.all(func(m): return m.look == 2 and m.goes), "all of them the way he runs")
	hero.touch_move = Vector2.ZERO
	await frames(90)
	var there_ := it.mates.map(func(m): return m.position)
	var moved := false
	for n in 60:
		await frames(1)
		moved = moved or range(6).any(func(i): return it.mates[i].position != there_[i] or it.mates[i].goes)
	check(not moved, "and stand as soon as he stands")
	check(is_equal_approx(it.light, LastKeeper.LIGHT[0] + 6.0 * LastKeeper.LIGHT[1]), "(and with each of them it is lighter round Lio)")

	# and with his blows theirs come, too
	stands.call(Vector2(120, 206))
	friends.call()
	await frames(60)
	full = it.hp
	it.take_hit(10, hero.position, blow)
	var one: Array = it.mates.filter(func(m): return m.does == "gives")
	check(it.hp == full - 10 and one.size() == 1 and one[0] == it.line[0], "Lio strikes him, and the first behind him raises an arm:")
	await until(func(): return it.hp < full - 10, 60)
	var share := roundi(it.max_hp * LastKeeper.SHARE)
	check(it.hp == full - 10 - share, "his light goes after Lio's blow (%d)" % share)
	it.take_hit(10, hero.position, blow)
	check(it.mates.all(func(m): return m == one[0] or m.does == "runs"), "(not all of them at once:)")
	await until(func(): return Game.now() >= it.help_at, 60)
	it.take_hit(10, hero.position, blow)
	check(it.mates.filter(func(m): return m.does == "gives").size() == 1 and it.mates.filter(func(m): return m.does == "gives")[0] == it.line[1], "then the next one's")
	stands.call(Vector2(120, 206))
	it.hp = it.least() + 3
	it.lit_by(1)
	check(it.hp == it.least(), "(his last strength only Lio takes)")

	# Go Home
	await does.call("home", Vector2(120, 216))
	await frames(1)
	check(it.state == "cut_up" and it.stroke.shown() and it.stroke.holds(hero.position) and it.stroke.lanes.size() == 1 and it.stroke.broad >= 38.0, "Go home: a red fan, and from it a broad way to the very edge,")
	var red_at := it.state_at
	await until(func(): return Game.now() - red_at > 0.3 * 592.0, 60)
	var his_way := it.way
	await until(func(): return hero.hp < 1000, 60)
	check(it.way == his_way and Game.now() - red_at > 560 and hero.hp == 1000 - harm.call("cut"), "and there his sword comes down;")
	var flew: Array = group.call("crescents")
	check(flew.size() == 1 and flew[0].way.dot(his_way) > 0.999, "and off it flies a black crescent, out over the edge.")
	stands.call(Vector2(-170, 200), Vector2(60, 200))
	it.attack = "none"
	it._enter("cut_up")
	await until(func(): return it.state == "cut" and it.struck, 90)
	check(hero.hp == 1000 and not it.stroke.in_fan(hero.position) and it.stroke.holds(hero.position), "Far away one sees it come,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("crescent"), "and whoever stands in its way is struck.")
	await does.call("home", Vector2(120, 216))
	await until(func(): return since.call() > 0.4 * 592.0, 60)
	hero.position = (it.position - it.way * 30.0 * lies).round()
	await until(func(): return it.struck and it.state == "cut", 60)
	check(hero.hp == 1000, "Close behind him there is neither blade nor crescent")
	for third in 3:
		await does.call("home", Vector2(120, 220), Vector2(120, 180), third)
		hero.safe_until = never
		var seen_ := []
		var least_ := 99999
		var from_ := {}
		for n in 700:
			await frames(1)
			if it.red != "" and not from_.has(it.red):
				from_[it.red] = Game.now()
			if it.struck and (seen_.is_empty() or seen_[-1] != [it.state, it.chain_i]) and it.state in ["cut", "back", "fall", "dawn"]:
				seen_.append([it.state, it.chain_i])
				least_ = mini(least_, Game.now() - int(from_[it.state]))
				from_.erase(it.state)
			if it.state == "rest":
				break
		check(seen_.map(func(q): return q[0]) == LastKeeper.CHAINS[third] and least_ >= 480, "(%s, and each is red for %.2f s or longer)" % [seen_.map(func(q): return q[0]), least_ / 1000.0])
	await does.call("home", Vector2(120, 236), Vector2(120, 180))
	hero.safe_until = never
	await until(func(): return it.state == "dawn_up", 260)
	await frames(2)
	check(it.stroke.lanes.size() == 3 and it.stroke.r == LastKeeper.BLADE["dawn"][0], "The last one goes all round before him, with three ways")
	await does.call("home", Vector2(400, 270), Vector2(-150, 130))
	check(it.state == "runs", "Whoever is far off, him he runs after,")
	await until(func(): return it.state == "cut_up", 120)
	await frames(2)
	check(it.state == "cut_up" and it.position.x > 40.0 and it.stroke.holds(hero.position), "and if he is still too far for his blade it is the crescent that gets there")

	# Stay Behind Me
	await does.call("behind", Vector2(120, 250), Vector2(120, 150))
	await frames(2)
	check(it.state == "throw_up" and it.stroke.shown() and it.stroke.broad == Throne.Sword.HALF and it.stroke.holds(hero.position), "Stay behind me: a way right through Lio is red,")
	await until(func(): return it.sword != null, 60)
	var sword_: Throne.Sword = it.sword
	await until(func(): return hero.hp < 1000, 60)
	check(hero.hp == 1000 - harm.call("sword") and sword_.does == "flies", "and through it flies his sword.")
	hero.safe_until = never
	await until(func(): return sword_.does == "spins", 90)
	check(absf(sword_.at.y - 298.0) < 3.0 or sword_.at.x < Stage.LEFT + 20.0 or sword_.at.x > Stage.RIGHT - 20.0, "At the edge it spins, and is red where it goes next,")
	hero.position = Vector2(-60, 200)
	await frames(6)
	check(sword_.red.shown() and sword_.red.holds(hero.position), "after Lio;")
	await until(func(): return Game.now() - sword_.since > 0.45 * sword_.waits, 90)
	hero.position = Vector2(300, 150)
	his_way = sword_.way
	await until(func(): return sword_.does == "flies", 90)
	check(sword_.way == his_way and not sword_.holds(hero.position), "but not till the last moment.")
	await does.call("behind", Vector2(120, 250), Vector2(120, 150))
	hero.safe_until = never
	await until(func(): return it.sword != null, 60)
	sword_ = it.sword
	sword_.legs = Throne.Sword.LEGS                       # (its last way, home to his hand)
	sword_.home = true
	sword_.leaves(sword_.way, 60.0)
	var hand := sword_.from + sword_.way * LastKeeper.LIES * 60.0
	var past := [hand + sword_.way * 20.0, hand - sword_.way * 20.0]
	await until_gone(sword_, func(o_): return o_.long - o_.run < 14.0, 30)
	check(is_instance_valid(sword_) and not sword_.holds(past[0]) and sword_.holds(past[1]) and not sword_.red.holds(past[0]), "(On its way home it goes as far as his hand, and strikes nobody behind him)")
	await does.call("behind", Vector2(120, 250), Vector2(120, 150))
	hero.safe_until = never
	await until(func(): return it.sword != null, 60)
	sword_ = it.sword
	var fists := []
	var passes := []
	var legs := 0
	var state_ := ""
	for n in 1500:
		await frames(1)
		hero.position = Vector2(120 + 60.0 * sin(n / 40.0), 230 + 20.0 * cos(n / 30.0)).round()
		if is_instance_valid(sword_) and not sword_.is_queued_for_deletion():
			legs = sword_.legs
			if passes.is_empty() or passes[-1] != sword_.by_at:
				passes.append(sword_.by_at)
		if it.state == "punch" and it.struck and state_ != "punch":
			fists.append(Game.now())
			state_ = "punch"
		elif it.state != "punch":
			state_ = it.state
		if it.state == "rest":
			break
	passes = passes.filter(func(p): return p > 0)
	var apart: int = fists.map(func(f): return passes.map(func(p): return absi(f - p)).min()).min()
	check(legs == Throne.Sword.LEGS and passes.size() >= Throne.Sword.LEGS, "Six times it goes from edge to edge,")
	check(fists.size() >= 3 and apart > 220, "and he comes after Lio with his bare fists: %d times, and never as his sword does (%.2f s apart)" % [fists.size(), apart / 1000.0])
	check(group.call("swords").is_empty() and it.state == "rest", "Then it is back in his hand")
	stands.call(Vector2(120, 210))
	it.attack = "behind"
	it._enter("punch_up")
	await until(func(): return it.state == "punch" and it.struck, 90)
	check(hero.hp == 1000 - harm.call("fist") and it.marker.radius == LastKeeper.FIST[0], "(his fist is cold)")

	# at three quarters: the throne
	stands.call(Vector2(210, 230))
	it.hp = it.least() + 5
	it.take_hit(40, hero.position, blow)
	check(it.hp == roundi(it.max_hp * 0.75), "At three quarters of his strength it is enough for now:")
	await frames(2)
	check(it.state == "climbs" and said.call("ENOUGH.") and not it.is_in_group("foe"), "ENOUGH.")
	await until(func(): return it.held != null, 200)
	check(it.position == Vector2(120, 108) and it.seat.how == "stump" and it.state == "heaves", "He tears his own throne out of the floor,")
	await until(func(): return it.marker.visible, 60)
	red_at = Game.now()
	friends.call()
	await until(func(): return since.call() > 0.34 * 522.0, 60)
	there_ = [it.marker.position]
	check(it.marker.radius == Throne.Thrown.R and it.marker.holds(hero.position), "where it comes down is red,")
	await until(func(): return it.third == 1, 120)
	check(Game.now() - red_at > 960 and it.marker.position == there_[0] and hero.hp == 1000 - harm.call("throne"), "and there it comes down.")
	check(it.hall.state == Throne.Hall.DARK and it.sky.how == "dark" and it.mates.all(func(m): return m.does == "flung") and group.call("thrown").is_empty(), "It is dark, and Lio's friends are thrown far apart;")
	var bits_: Array = group.call("bits")
	check(bits_.size() == 1 and bits_[0].reds.at.size() >= 10 and bits_[0].takes >= 600, "and its pieces fly on (%d)" % bits_[0].reds.at.size())
	hero.safe_until = never
	await until(func(): return it.state == "rest", 120)
	check(it.state == "rest" and it.turn_i == 0 and it.hp == it.max_hp * 3 / 4, "and he draws his sword out of the floor.")
	it._rest(1000000)
	await until(func(): return it.mates.all(func(m): return m.does == "lost"), 60)
	check(it.mates.all(func(m): return m.does == "lost" and m.position.distance_to(Throne.FAR[m.who]) < 3.0) and it.line.is_empty(), "Whoever stands alone out there waits,")
	check(it.mates[2].stays < 4000 and it.mates.all(func(m): return m.stays < 30000), "(or he finds the way himself; Coralie first)")
	for m in it.mates:
		m.stays = 1 << 40
	hero.position = Vector2(120, 230)
	await until(func(): return is_equal_approx(it.light, LastKeeper.LIGHT[0]), 200)
	check(is_equal_approx(it.light, LastKeeper.LIGHT[0]), "(round Lio it is dark)")
	await frames(20)
	hero.position = Vector2(it.mates[4].position + Vector2(20, 10))
	await frames(3)
	check(it.mates[4].does == "runs" and it.line.size() == 1, "till Lio comes by")
	await until(func(): return is_equal_approx(it.light, LastKeeper.LIGHT[0] + LastKeeper.LIGHT[1]), 60)
	check(is_equal_approx(it.light, LastKeeper.LIGHT[0] + LastKeeper.LIGHT[1]) and it.hall.lights().size() == 6, "(and with him it grows lighter)")

	# Enough Light
	await does.call("enough", Vector2(200, 230), Throne.MID, 1)
	await until(func(): return it.spiral != null, 60)
	var turns_: Throne.Spiral = it.spiral
	check(turns_.when(hero.position) >= 0.0 and not turns_.back, "Enough light: the way of his lantern, round and round him, leads right through where Lio stands,")
	await until(func(): return hero.hp < 1000, 400)
	check(hero.hp == 1000 - harm.call("lantern") and absf(turns_.ms() - turns_.when(Vector2(200, 230))) < 60.0, "and there it comes")
	hero.safe_until = never
	var beside := 0.0
	for n in 60:
		await frames(1)
		if it.state == "whirls":
			beside = maxf(beside, minf(it.lamp.position.distance_to(turns_.spot(turns_.ms())[0]), it.lamp.position.distance_to(turns_.spot(turns_.ms() - 1000.0 / 60.0)[0])))
	check(beside < 3.0, "(his lantern is where its way is: %.1f px)" % beside)
	var room_ := 0
	var on_it := 0
	for r in range(20, 300, 2):
		for a in 12:
			var p := turns_.position + Vector2.from_angle(a * TAU / 12.0) * r * lies
			if p.y > Throne.GROUND and p.y < 300 and p.x > Stage.LEFT and p.x < Stage.RIGHT:
				on_it += int(turns_.when(p) >= 0.0)
				room_ += int(turns_.when(p) < 0.0)
	check(Throne.Spiral.GROWS - 2.0 * Throne.Spiral.HALF >= 24.0 and room_ > on_it / 3, "Between two of its rounds there is room for one (%d of 100)" % (100 * room_ / (room_ + on_it)))
	await until(func(): return it.state == "swings", 400)
	again.call(Vector2(170, 240))
	await until(func(): return it.state == "slams", 90)
	check(it.marker.radius == LastKeeper.SLAM and it.marker.holds(hero.position), "Then it comes down from above,")
	await until(func(): return it.struck, 30)
	check(hero.hp == 1000 - harm.call("slam") and it.is_in_group("foe"), "a hundred px round,")
	hero.safe_until = never
	await until(func(): return it.state == "tugs", 30)
	check(it.state == "tugs", "and is stuck.")
	await until(func(): return is_instance_valid(it.spiral) and it.spiral.back and it.state == "whirl_up", 90)
	check(it.spiral.back and it.spiral.dir == -1.0 and it.spiral.spot(0.0)[2] > 290.0 and it.spiral.spot(it.spiral.ends())[2] < 20.0, "Once more, from outside in,")
	await until(func(): return it.state == "rest", 700)
	check(it.state == "rest" and it.times == 2, "and that is all")

	# It's Late
	await does.call("late", Throne.MID + Vector2(34, 6), Throne.MID, 1)
	await until(func(): return it.state == "lights_up", 200)
	await frames(2)
	red_at = Game.now()
	check(it.marker.visible and it.marker.radius == Throne.Lights.OPENS and it.marker.holds(hero.position), "It's late: first it is red all round him,")
	await until(func(): return hero.hp < 1000, 90)
	check(hero.hp == 1000 - harm.call("light") and Game.now() - red_at > 620 and it.lights != null, "and they burst out of his lantern (%.2f s);" % ((Game.now() - red_at) / 1000.0))
	hero.position = Vector2(190, 240)
	hero.safe_until = never
	var suns: Throne.Lights = it.lights
	await until(func(): return suns.beat == Throne.Lights.BEATS, 200)
	check(suns.all.size() == 72 and suns.is_in_group("foe"), "seventy-two small black suns stream out into the hall,")
	await until(func(): return suns.does == "hangs", 90)
	var most: float = suns.all.map(func(q): return q[1]).max()
	check(most > 200.0 and it.marker.visible and it.marker.radius == Throne.Lights.BURST, "far out, and hang there; and round him it is red.")
	red_at = Game.now()
	hero.position = suns.at(suns.all[40]).round()
	suns.take_hit(10, hero.position, blow)
	check(suns.all.size() < 72 and suns.all.size() >= 60, "One blow puts out some of them (%d)" % (72 - suns.all.size()))
	var on_: Array = suns.all.filter(func(q): return Rect2(Stage.LEFT + 10, 120, Stage.BROAD - 20, 170).has_point(suns.at(q)) and q[1] > 120.0)
	again.call(suns.at(on_[0]).round())
	await frames(2)
	check(hero.hp == 1000 - harm.call("light"), "Whoever is in the way of one is struck;")
	again.call(Vector2(120, 210))
	hero.safe_until = never
	await until(func(): return suns.does == "home", 60)
	await frames(6)
	check(suns.all.map(func(q): return q[1]).max() < most - 15.0 and it.state in ["lights", "pulls"], "he calls them home, and all of them fly back,")
	await until(func(): return Game.now() - suns.since > Throne.Lights.BACK - 90, 90)
	again.call(it.position + Vector2(90, 8))
	await until(func(): return it.lights == null, 60)
	check(Game.now() - red_at > 1400 and hero.hp == 1000 - harm.call("burst"), "and burst, all at once")
	await until(func(): return it.state == "rest", 90)

	# at two fifths his armour bursts
	stands.call(Vector2(160, 214), Throne.MID, 1)
	for m in it.mates:
		m.stays = 1 << 40
		m.at = Throne.FAR[m.who]
		m.turns("lost")
	it.hp = it.least() + 5
	it.take_hit(40, hero.position, blow)
	check(it.hp == roundi(it.max_hp * 0.4), "At two fifths of his strength it is enough again:")
	await frames(2)
	check(it.state == "breaks" and not it.is_in_group("foe"), "his armour bursts,")
	await until(func(): return it.struck, 60)
	var rings: Array = group.call("bits")
	check(rings.size() == 4 and rings.all(func(b): return b.takes >= 540 and b.move == "breaks") and range(3).all(func(i): return rings[i + 1].takes - rings[i].takes > 300), "and its pieces come down round him, ring by ring,")
	var landed := 0
	for n in 160:
		await frames(1)
		for b in rings:
			if is_instance_valid(b) and b.reds.landed_at >= 0 and Game.now() - b.reds.landed_at < 20:
				landed += 1
		if it.state == "rest":
			break
	check(it.third == 2 and it.anim == "b_idle" and it.hall.state == Throne.Hall.GOLD and it.sky.how == "gold" and landed >= 3, "to the edge of the hall. Then the first light;")
	check(it.mates.all(func(m): return m.does in ["runs", "thrown"]) and said.call("NOW, LIO!"), "and all six have found Lio. NOW, LIO!")
	stands.call(Vector2(120, 214), Vector2(120, 180), 2)
	it.take_hit(10, hero.position, blow)
	check(group.call("arcs").size() == 1 and it.anim == "b_idle", "From now on light flies off Lio's own sword")

	# No More Mornings
	await does.call("mornings", Vector2(260, 230), Vector2(120, 180), 2)
	hero.safe_until = never
	await until(func(): return it.net != null, 60)
	red_at = Game.now()
	var cuts_: Throne.Net = it.net
	await until(func(): return cuts_.many == 5, 60)
	check(not it.sprite.visible and not it.is_in_group("foe"), "No more mornings: he is gone,")
	await until(func(): return it.state == "sheathes", 90)
	var spot_ := cuts_.spot
	check(it.sprite.visible and it.is_in_group("foe") and cuts_.many == Throne.Net.MANY[0] and absf(Lesson.far(it.position, spot_) - 44.0) < 2.0 and LastKeeper.ROOM.has_point(it.position), "stroke upon stroke lies in the air, and there he stands, beside the one free place.")
	again.call((cuts_.cuts[0][0] as Vector2).round())
	check(cuts_.holds(hero.position) and not cuts_.holds(spot_), "(Lio stands in one of them)")
	await until(func(): return it.struck, 60)
	check(Game.now() - red_at > 1300 and hero.hp == 1000 - harm.call("gash") and it.net == null, "He sheathes his sword, and all of them burst.")
	hero.safe_until = never
	await until(func(): return it.net != null, 90)
	check(it.times == 1 and it.net.cuts.size() == Throne.Net.MANY[1] and Lesson.far(it.net.spot, spot_) > 20.0 and Lesson.far(it.net.spot, spot_) < 96.0, "And once more, and more of them; and the next free place is two steps from the last")
	await until(func(): return it.state == "rest", 200)
	seed(7)
	var walk := 0.0
	var narrow := 0
	var red_ := 0
	var all_ := 0
	stands.call(Vector2(200, 240), Vector2(120, 180), 2)
	for n in 120:
		hero.position = Vector2(randf_range(Stage.LEFT + 10, Stage.RIGHT - 10), randf_range(112, 292)).round()
		var o := Throne.Net.lies(it.get_parent(), hero, n % 2)
		o.many = o.cuts.size()
		walk = maxf(walk, Lesson.far(o.spot, hero.position))
		narrow += int(range(16).any(func(a): return o.holds(o.spot + Vector2.from_angle(a * TAU / 16.0) * (Throne.Net.FREE - 1.0) * lies)))
		for a in 16:
			for r in [40.0, 60.0, 80.0]:
				all_ += 1
				red_ += int(o.holds(o.spot + Vector2.from_angle(a * TAU / 16.0) * r * lies) or (o.spot + Vector2.from_angle(a * TAU / 16.0) * r * lies).y < Throne.GROUND)
		o.queue_free()
	check(narrow == 0 and walk < 75.0 and red_ > all_ * 8 / 10, "There always is one near Lio (%.0f px at the most), and round it all is red (%d of 100)" % [walk, 100 * red_ / all_])

	# I'll Carry It
	await does.call("carry", Vector2(260, 240), Throne.MID, 2)
	await until(func(): return it.black != null, 60)
	check(it.sky.how == "sun" and it.hall.state == Throne.Hall.MORNING, "I'll carry it: he takes the black sun out of the sky, and behind it is the morning.")
	var sun_: Throne.Black = it.black
	await until(func(): return hero.hp < 1000, 200)
	check(hero.hp == 1000 - harm.call("sun") and it.marker.radius == Throne.Black.R and group.call("bits").size() == 1 and group.call("bits")[0].black, "It bounds after Lio, and where it comes down sparks of it fly out,")
	hero.safe_until = never
	hero.position = sun_.position + Vector2(10, -30)
	await frames(2)
	check(sun_.ghost.visible and sun_.ghost.texture == hero.sprite.texture and sun_.ball.clip_children == CanvasItem.CLIP_CHILDREN_AND_DRAW, "(and one sees Lio's edge on it, where it hides him)")
	var bounds := []
	var open_ := true
	for n in 900:
		await frames(1)
		if not is_instance_valid(sun_) or sun_.is_queued_for_deletion():
			break
		if bounds.size() <= sun_.n and sun_.does == "flies" and Game.now() - sun_.since < 20:
			bounds.append([it.marker.radius, sun_.left()])
			hero.position = Vector2(randf_range(-100, 340), randf_range(150, 280)).round()
		open_ = open_ and it.is_in_group("foe")
	check(bounds.size() == 5 and bounds.all(func(b): return b[1] > 780) and bounds[-1][0] == Throne.Black.LAST and open_, "six times, and the last time wider; and as long as he carries it, he is open %s" % [bounds.map(func(b): return b[1])])
	check(it.black == null and it.hall.state == Throne.Hall.GOLD and it.state in ["brings", "carried"], "(then it is broken, and he has only the first light again)")
	await until(func(): return it.state == "takes", 60)
	await frames(2)
	check(it.state == "takes" and it.anim == "b_cut_windup", "He pulls his sword out of the floor,")
	await until(func(): return it.state == "rest", 90)
	check(it.state == "rest", "and he rests")

	# if Lio is beaten
	for m: Array in [["home", "cut_up", 0], ["behind", "stalks", 0], ["enough", "whirls", 1], ["late", "lights", 1], ["mornings", "gone", 2], ["carry", "calls", 2]]:
		await does.call(m[0], Vector2(120, 226), Vector2(120, 180), m[2])
		hero.safe_until = never
		await until(func(): return it.state == m[1], 400)
		await frames(20)
		hero.safe_until = 0
		hero.hp = 1
		hero.take_hit(5, Vector2(120, 220), LastKeeper.HEAVY, 0)
		await frames(30)
		check(hero.dead and it.state == "rest" and not it.marker.visible and not it.stroke.visible and not it.lamp.visible and ["crescents", "bits", "swords", "spirals", "lights", "nets", "blacks"].all(func(g): return group.call(g).is_empty()), "if he is beaten it is over (%s)" % m[0])
		hero.dead = false
		hero.play("idle")

	# the end: nobody has to say anything
	stands.call(Vector2(60, 240), Vector2(120, 170), 2)
	friends.call()
	await frames(60)
	it.hp = 6
	it.take_hit(40, hero.position, blow)
	await frames(2)
	check(it.ending and it.hp == 0 and it.state == "ends" and not it.is_in_group("foe") and not it.dead, "The last blow ends it.")
	var over_ := [false]
	it.died.connect(func(): over_[0] = true)
	await until(func(): return said.call("YOUR HANDS ARE WARM."), 400)
	var kneels: Array = it.get_parent().get_children().filter(func(n): return n is Throne.Kneels)
	check(kneels.size() == 1 and not it.sprite.visible and hero.position.distance_to(it.position + Vector2(35, 3)) < 2.0 and it.sky.how == "breaks" and it.hall.state == Throne.Hall.MORNING, "He is on his knees, and Lio holds his hand. YOUR HANDS ARE WARM.")
	check(it.mates.all(func(m): return m.position.distance_to(it.position + LastKeeper.ROUND[range(6).filter(func(i): return it.round_him[m.who] == it.goal + LastKeeper.ROUND[i])[0]]) < 6.0), "All six stand round them,")
	check(it.mates.all(func(m): return absf(m.position.x - it.position.x - 18.0) > 20.0 or m.position.y > it.position.y + 50.0), "and nobody before their faces")
	await until(func(): return said.call("I'LL TELL HER YOU CAME HOME."), 400)
	check(said.call("I'LL TELL HER YOU CAME HOME.") and not over_[0], "I'LL TELL HER YOU CAME HOME.")
	await until(func(): return over_[0], 400)
	check(over_[0] and it.dead and hero.hp == 1000 and it.farewell == "Night, Aldric.", "And from his feet up he turns to light.")


func look() -> void:
	# the screen lies on its side: 16:9, whatever the window, in whole pixels, as big as they allow, and nothing of the arena beyond its edge
	var wrong := []
	for w in range(320, 4000, 37):
		for h in range(200, 2200, 29):
			var win := Vector2(w, h)
			var k := Game.pixel(win)
			var v := Vector2(Game.view_of(win))
			if v.x < Game.LEAST.x - 1 or v.y < Game.LEAST.y - 1 or v.x > Game.MOST.x or v.y > Game.MOST.y or absf(v.y * Game.SHAPE - v.x) > 2.7:
				wrong.append([win, v])
			elif w >= Game.LEAST.x and h >= Game.LEAST.y and (v.x * k > w or v.y * k > h or scale_of(win, v) != k):
				wrong.append([win, v, k, scale_of(win, v)])
			elif v.y < Game.MOST.y - 1 and minf(w - v.x * k, h - v.y * k) > 3 * k:
				wrong.append([win, v, k, "it could be bigger"])
	check(wrong.is_empty() and Game.MOST.x == Stage.BROAD, "every window shows a picture of 16:9, 540 x 304 to 640 x 360 px, each as whole pixels, and none is wider than an arena %s" % [wrong.slice(0, 4)])
	var odd := [Vector2(1280, 720), Vector2(1920, 1080), Vector2(2560, 1440), Vector2(3840, 2160)].filter(func(s): return Game.view_of(s) != Vector2i(640, 360))
	check(odd.is_empty(), "640 x 360 on every screen of that shape %s" % [odd])
	# phones held on their side: nearly as high as they are
	var low := [Vector2(2556, 1179), Vector2(2340, 1080), Vector2(2400, 1080), Vector2(1334, 750), Vector2(2250, 1020)].filter(func(s): return s.y - Game.view_of(s).y * Game.pixel(s) > s.y / 10.0)
	check(low.is_empty(), "a phone shows it nearly from its top to its foot %s" % [low])
	check(Hud.lost(Vector2(2556, 1179), Rect2(177, 0, 2202, 1116), 640.0) == 0.0 and Hud.lost(Vector2(1920, 1080), Rect2(90, 0, 1740, 1080), 640.0) == 30.0, "and its notch lies in the dark beside that")

	# shadowcasting, against the skill's numbers: an empty 11 x 11 grid from the middle sees 25 / 45 / 69 cells
	# at radius 3 / 4 / 5; a wall two cells east, radius 6, gives 106
	var lm := Scenery.LightMap.new()
	lm.gw = 11
	lm.gh = 11
	lm.walls.resize(121)
	var cast_counts := [lm.cast(5, 5, 3).size(), lm.cast(5, 5, 4).size(), lm.cast(5, 5, 5).size()]
	lm.walls[5 * 11 + 7] = 1
	var walled := lm.cast(5, 5, 6)
	check(cast_counts == [25, 45, 69] and walled.size() == 106 and not walled.has(5 * 11 + 8), "shadowcasting matches %s, %d" % [cast_counts, walled.size()])
	lm.free()

	# the dithered travel, the CRT look, the title screen
	Game.go("overworld", "post", "frostpeak", "dither")
	await frames(3)
	check(Game._cover.material == Game._dither, "lantern travel covers the screen with the Bayer dither")
	await wait_for("overworld.gd", 900)
	var win := Vector2(get_tree().root.size)
	var big := Game.pixel(win) >= 2
	Game.toggle_crt()
	await frames(2)
	if big:
		check(Game.crt != null and get_tree().root.content_scale_mode == Window.CONTENT_SCALE_MODE_CANVAS_ITEMS, "V turns on the CRT look at the window's own pixels")
		Game.toggle_crt()
		await frames(2)
		check(Game.crt == null and get_tree().root.content_scale_mode == Window.CONTENT_SCALE_MODE_VIEWPORT, "and off again")
	else:
		check(Game.crt == null, "the CRT look waits for a window 2x the game or bigger (this one is %s)" % [win])
	Game.go("title", "start")
	check(await wait_for("title.gd", 900), "the title screen")
	var ttl = level()
	var r0: Rect2 = ttl.layers[1][0].region_rect
	await frames(120)
	check(ttl.layers.size() == 6 and ttl.layers[1][0].region_rect.position.x != r0.position.x and ttl.layers[0][0].region_rect.position.x < ttl.layers[5][0].region_rect.position.x,
		"its six parallax layers drift at their own speeds")


func hud() -> void:
	## The HUD (ui/hud.gd), made for thumbs: one palette and hard pixels, nothing in another's way on any screen, and nothing that moves, whatever is in it.
	l = level()
	hero = get_tree().get_first_node_in_group("hero")
	var h: Hud = l.hud
	var sheet := h.art.sheet.get_image()
	var colours := {}
	var soft := 0
	for y in sheet.get_height():
		for x in sheet.get_width():
			var c := sheet.get_pixel(x, y)
			if c.a8 > 0:
				colours[c.to_rgba32()] = true
				soft += int(c.a8 < 255)
	check(colours.size() <= 24 and soft == 0, "the HUD is drawn in one palette of %d colours, without a half transparent pixel" % colours.size())
	var lacks := range(Game.data("extras/extras.json")["ui"]["items"].size()).map(func(i): return "thing-%d" % i)
	for t in Region.TIMES:
		lacks += ["clear", "rain", "snow", "fog", "storm"].map(func(w): return "sky-%s-%s" % [t, w])
	check(lacks.all(func(n): return h.art.at.has(n)), "every thing he can find has its small picture, and so has every weather at every time of the day")
	var land: Dictionary = Game.data("overworld/wickhaven.json")
	var names: Array = land["grounds"].map(func(g): return g["name"]) + [land["name"]]
	check(names.all(func(n): return h.art.small_wide(n) <= HudMap.WIDE - 14.0), "the name of every hunting ground fits on its parchment (%d px at the most)" % names.map(h.art.small_wide).max())

	# on a huge map, where all of it is there
	Game.go("region", "start", "wickhaven")
	check(await wait_for("region.gd", 900), "on the huge map")
	await until(func(): return not Game._busy)
	l = level()
	h = l.hud
	hero = get_tree().get_first_node_in_group("hero")
	hero.safe_until = never
	get_tree().root.size_changed.disconnect(Game._fit)
	for win: Vector2 in [Vector2(1920, 1080), Vector2(2796, 1290), Vector2(1080, 608)]:              # a phone of 6.1 inches, one of 6.7, and the least the game shows
		get_tree().root.content_scale_size = Game.view_of(win)
		await frames(2)
		var mid := h.room().get_center().x
		var all := {"Lio": h.status(), "the map": Rect2(h.panel() - Vector2(6, 4), Vector2(HudMap.WIDE + 6, HudMap.FOOT + 2)), "his bag": Rect2(h.key_at(0), Hud.KEY), "everybody": Rect2(h.key_at(1), Hud.KEY),
			"the boss": Rect2(mid - 112, 0, 224, 31), "a title": Rect2(mid - 100, 32, 200, 21), "an Art's name": Rect2(mid - 45, 56, 90, 13)}
		var discs := {"Attack": [h.attack_at(), Hud.ATTACK_R], "Step": [h.step_at(), Hud.STEP_R], "the stick": [h.stick_rests(), Hud.RING]}          # (x, y, r)
		Hud.fingers = true
		for i in 4:
			discs["Art %d" % (i + 1)] = [h.art_at(i), Hud.ART_R]
		var wrong := []
		for a: String in all:
			if not h.room().encloses(all[a]):
				wrong.append("%s is not all there" % a)
			for b: String in all:
				if a < b and all[a].intersects(all[b]):
					wrong.append("%s lies over %s" % [a, b])
			for b: String in discs:
				if discs[b][0].clamp(all[a].position, all[a].end).distance_to(discs[b][0]) < discs[b][1]:
					wrong.append("%s lies over %s" % [a, b])
		var least := INF
		for a: String in discs:
			if not h.room().grow(-discs[a][1]).has_point(discs[a][0]):
				wrong.append("%s is not all there" % a)
			for b: String in discs:
				if a < b:
					if discs[a][0].distance_to(discs[b][0]) < discs[a][1] + discs[b][1] + 2.0:
						wrong.append("%s lies over %s" % [a, b])
					least = minf(least, discs[a][0].distance_to(discs[b][0]))
		check(least >= 44.0, "between the middles of two buttons lie %.0f px, as much as a thumb needs" % least)
		Hud.fingers = false
		var tiles := range(4).map(func(i): return Rect2(h.art_at(i) - Vector2(15, 15), Vector2(30, 30)))
		check(tiles.all(func(r): return h.room().encloses(r) and all.values().all(func(q): return not q.intersects(r))) and range(3).all(func(i): return not tiles[i].intersects(tiles[i + 1])), "who plays with keys has the four Arts in the corner, each in its place")
		Hud.fingers = true
		check(wrong.is_empty(), "at %d x %d nothing of it lies in another's way %s" % [Game.view().x, Game.view().y, wrong])
		var touch: Array = [h.bag_button(), h.cast_button(), h.map_button()]
		check(touch.all(func(r): return minf(r.size.x, r.size.y) >= 40.0 and h.room().encloses(r)) and not touch[0].intersects(touch[1]) and not touch[0].intersects(touch[2]) and not touch[1].intersects(touch[2])
			, "and a thumb has 40 px and more for what opens something")
	get_tree().root.size_changed.connect(Game._fit)
	Game._fit()
	await frames(2)
	check(h.status().size <= Vector2(140, 36), "Lio's own corner is %d x %d px" % [h.status().size.x, h.status().size.y])

	# what he finds: each has a row, and keeps it
	h.told.clear()
	for i in 4:
		h.tell(Game.data("extras/extras.json")["ui"]["items"][i]["name"], Color.WHITE)
	var rows: Array = h.told.map(func(x): return x[4])
	h.tell("Star Crystal", Color.WHITE)
	check(rows == [0, 1, 2, 3] and h.told[0][3] == "thing-0" and h.told[-1][4] == 0 and h.told.slice(0, 4).map(func(x): return x[4]) == rows, "four things have four rows, the fifth takes that of the oldest, and none moves %s" % [rows])
	h.tell("Not while somebody is after you", Color.WHITE, "")
	check(h.told[-1][3] == "" and h.told[-1][0] == "Not while somebody is after you", "and what he has to know stands there without a picture")

	# his bar: what he has lost stays for a moment; what mends him shows at once, and then the red grows into it
	hero.hp = hero.max_hp
	await until(func(): return h.shown == 1.0 and h.trail == 1.0, 200)
	hero.hp = hero.max_hp * 6 / 10
	await frames(4)
	var lost := [h.shown, h.trail]
	await frames(30)
	check(absf(lost[0] - 0.6) < 0.02 and lost[1] == 1.0 and absf(h.trail - h.shown) < 0.02, "the bar drops at once, and its trail follows %s" % [lost])
	hero.hp = hero.max_hp
	await frames(5)
	var mends := h.shown
	check(mends < 0.75 and await until(func(): return h.shown == 1.0, 60), "healed, it grows back (from %.2f)" % mends)

	# fingers, a mouse, keys
	var put := func(finger: int, at: Vector2, down: bool, device := 0) -> void:
		var e := InputEventScreenTouch.new()
		e.index = finger
		e.position = at
		e.pressed = down
		e.device = device
		get_tree().root.push_input(e, true)
	var drag := func(finger: int, at: Vector2) -> void:
		var e := InputEventScreenDrag.new()
		e.index = finger
		e.position = at
		get_tree().root.push_input(e, true)
	Hud.fingers = true
	var shows := []
	for k in [KEY_VOLUMEUP, KEY_D]:
		var key := InputEventKey.new()
		key.physical_keycode = k
		key.pressed = true
		get_tree().root.push_input(key, true)
		shows.append(Hud.fingers)
	check(shows == [true, false], "who plays with keys doesn't see the stick and its buttons (a phone's volume key is none),")
	put.call(0, h.attack_at(), true, InputEvent.DEVICE_ID_EMULATION)
	check(not Hud.fingers and not hero.touch_attack and h.held.is_empty(), "a click of the mouse doesn't bring them back,")
	put.call(0, h.art_at(2), true, InputEvent.DEVICE_ID_EMULATION)
	check(hero.arts.asked == 2, "but one on the tile of an Art casts it,")
	hero.arts.asked = -1
	put.call(0, h.attack_at() + Vector2(20, -24), true)
	check(Hud.fingers and hero.touch_attack and not hero.touch_step and h.held == {0: "attack"}, "a finger does, and strikes")
	put.call(0, h.attack_at(), false)
	hero.touch_attack = false
	put.call(0, Vector2(h.room().end.x + 60, h.attack_at().y), true)
	check(hero.touch_attack, "also in the dark beside the picture, where a phone is held")
	put.call(0, Vector2.ZERO, false)
	hero.touch_attack = false
	put.call(0, h.step_at() + Vector2(-16, 8), true)
	check(hero.touch_step and not hero.touch_attack, "the other button is his Step")
	hero.touch_step = false
	put.call(0, Vector2.ZERO, false)
	put.call(3, Vector2(-20, 250), true)
	drag.call(3, Vector2(-7, 250))
	var half := hero.touch_move
	drag.call(3, Vector2(-20, 90))
	check(half.is_equal_approx(Vector2(0.5, 0)) and hero.touch_move.is_equal_approx(Vector2(0, -1)) and h.stick_at.distance_to(h.stick_origin) <= Hud.STICK_R + 0.1, "the left thumb leads him, wherever it lies (%s, %s)" % [half, hero.touch_move])
	# what lies in the upper corner opens under a thumb, and Lio doesn't run on behind it
	for q in [[h.key_at(0) + Hud.KEY / 2.0, Bag, "his bag"], [h.key_at(1) + Hud.KEY / 2.0, Showcase, "everybody"], [h.panel() + Vector2(40, 30), RegionMap, "the map"]]:
		put.call(5, q[0], true)
		await frames(2)
		var menus: Array = get_tree().root.get_children().filter(func(n): return is_instance_of(n, q[1]))
		check(get_tree().paused and menus.size() == 1 and h.stick_id < 0 and hero.touch_move == Vector2.ZERO, "a tap opens %s, and he stands still" % q[2])
		get_tree().paused = false
		for m in menus:
			m.queue_free()
		put.call(5, q[0], false)
		await frames(2)
		drag.call(3, Vector2(100, 250))
		drag.call(3, Vector2(126, 250))
		check(hero.touch_move.is_equal_approx(Vector2.RIGHT), "and the thumb that still lies there leads him on")
	put.call(3, Vector2.ZERO, false)
	check(hero.touch_move == Vector2.ZERO, "until it is lifted")


func arts() -> void:
	## Lio's Light Arts (actors/arts.gd): each strikes what lies in its area and nobody else, recovers, and is Surged when his Vow is full. And every class has its four buttons.
	var book: Dictionary = Game.data("fx/arts.json")["moves"]
	var odd := []
	for c: String in book:
		var his: Array = Arts.table().get(c, {}).get("arts", [])
		if his.size() != 4 or range(4).any(func(i): return his[i]["id"] != book[c]["arts"][i]["id"] or his[i]["name"] != book[c]["arts"][i]["name"] or his[i]["cooldown_s"] != book[c]["arts"][i]["cooldown_s"] or his[i]["key"] != str(i + 1)):
			odd.append(c)
	var seen := {}
	var icons: Image = Game.tex(Game.data("extras/art-icons.json")["sheet"]).get_image()
	for c: String in Arts.table():
		for a: Dictionary in Arts.table()[c]["arts"]:
			seen[icons.get_region(Rect2i(a["at"][0], a["at"][1], a["at"][2], a["at"][3])).get_data()] = true
	check(book.size() == 6 and odd.is_empty() and seen.size() == 24, "all six classes have four Arts with names, keys, cooldowns, and %d icons, no two alike %s" % [seen.size(), odd])

	Game.go("arena", "start", "")
	check(await wait_for("arena.gd", 900), "in the arena")
	await until(func(): return not Game._busy and get_tree().get_nodes_in_group("foe").size() == 5, 400)
	hero = get_tree().get_first_node_in_group("hero")
	l = level()
	var his := hero.arts
	var clean := func() -> void:
		for f in get_tree().get_nodes_in_group("foe"):
			f.queue_free()
		await frames(2)
		his.back_at = [0, 0, 0, 0] as Array[int]
		his.calls.clear()
		his.later.clear()
		hero.position = Vector2(0, 220)
		hero.dir = 0
		hero.hp = 100
		hero.safe_until = never
	var stands := func(at: Vector2, moves := false, kind := "murk-slime") -> Foe:          # one who stands there and takes it
		var f := Foe.of(kind)
		f.position = at
		l.world.add_child(f)
		f.max_hp = 500
		f.hp = 500
		f.next_attack = never
		f.set_physics_process(moves)
		return f
	var casts := func(i: int, way := Vector2.ZERO) -> void:
		his.ask(i, way)
		await frames(2)
	var harm := func(f: Foe) -> int: return 500 - f.hp

	# I: three chains drag them to his feet
	await clean.call()
	var near_: Foe = stands.call(Vector2(60, 220))
	var side: Foe = stands.call(Vector2(75, 160))
	var beyond: Foe = stands.call(Vector2(150, 220))
	var behind: Foe = stands.call(Vector2(-75, 220))
	await casts.call(0)
	check(his.doing == 0 and hero.anim == "cast" and hero.dir == 0 and get_tree().get_nodes_in_group("foe").all(func(f): return f.hp == 500), "he raises his hand")
	check(his.left(0) > 0.95 and not his.can(0), "and the Art recovers from now on")
	await frames(90)
	check(harm.call(near_) == 14 and harm.call(side) == 14 and near_.position.distance_to(hero.position) < 30.0 and side.position.distance_to(hero.position) < 30.0, "two before him hang on the Chain of Dawn, lie at his feet, and are struck there (%d, %d)" % [harm.call(near_), harm.call(side)])
	check(harm.call(beyond) == 0 and beyond.position == Vector2(150, 220) and harm.call(behind) == 0 and behind.position == Vector2(-75, 220), "who stands too far off, or behind him, has nothing to do with it")
	await casts.call(0)
	await frames(30)
	check(his.doing < 0 and l.world.get_children().all(func(n): return not n is Arts.Hook), "a second one is not to be had yet")
	await until(func(): return his.can(0), 400)
	check(his.can(0) and absf(Game.now() - his.back_at[0]) < 40, "but after its 6 s")

	# II: his shield goes from one to the next, hangs there, and comes home when he calls it
	await clean.call()
	var row := [stands.call(Vector2(60, 220)), stands.call(Vector2(100, 212)), stands.call(Vector2(140, 222))]
	var off: Foe = stands.call(Vector2(215, 150))
	await casts.call(1)
	check(await until(func(): return his.calls.has(1), 200), "the Dawn Shield flies, and hangs in the air where it has struck last")
	check(row.map(harm) == [12, 12, 12] and harm.call(off) == 0, "it has struck three who stand near each other, and not the fourth %s" % [row.map(harm)])
	check(his.can(1), "his hand can call it")
	await casts.call(1)
	await until(func(): return l.world.get_children().all(func(n): return not n is Arts.Disc), 200)
	check(row.map(harm) == [21, 21, 21] and not his.calls.has(1) and not his.can(1), "and it comes home through them %s" % [row.map(harm)])

	# III: a bell comes down on the nearest, and they go for that
	await clean.call()
	near_ = stands.call(Vector2(80, 220), true)
	side = stands.call(Vector2(115, 220), true)
	off = stands.call(Vector2(170, 220))
	await casts.call(2)
	check(await until(func(): return not his.bells.is_empty() and his.bells[0].landed, 60) and his.bells[0].position.distance_to(near_.position) < 12.0, "the Sanctuary Bell falls on the nearest")
	check(harm.call(near_) == 28 and harm.call(side) == 12 and harm.call(off) == 0, "it crushes him, strikes who is near, and nobody further off (%d, %d, %d)" % [harm.call(near_), harm.call(side), harm.call(off)])
	var bell: Arts.Bell = his.bells[0]
	hero.position = Vector2(30, 120)
	hero.hp = 50
	var to_him := side.position.distance_to(hero.position)
	check(near_.lured() and side.lured() and not off.lured() and await until(func(): return side.position.distance_to(bell.position) < 30.0, 200), "those two go for the bell, and not for Lio (he is %d px from them)" % to_him)
	var before: int = harm.call(near_) + harm.call(side)
	check(await until(func(): return harm.call(near_) + harm.call(side) > before, 300), "whoever strikes it makes it ring, and that hurts them")
	near_.set_physics_process(false)
	side.set_physics_process(false)
	await frames(40)
	hero.position = bell.position + Vector2(-18, 0)
	hero.dir = 0
	before = harm.call(near_) + harm.call(side)
	his._strikes_a_bell(hero.moves["combo"][0])
	check(harm.call(near_) + harm.call(side) >= before + 6 and hero.hp == 50, "and so does he")
	await until_gone(bell, Callable(), 400)
	check(not near_.lured(), "after 6 s it is gone")

	# IV: a wall of shields; nothing gets through, and then it marches
	await clean.call()
	near_ = stands.call(Vector2(36, 220), true)
	near_.stats["speed"] = 60.0
	side = stands.call(Vector2(30, 130))
	behind = stands.call(Vector2(-40, 220))
	await casts.call(3)
	check(his.named == "Wickhaven Stand" and hero.frozen() and near_.frozen(), "Wren's gift: for a moment all stands still")
	check(await until(func(): return l.get_children().any(func(n): return n is Arts.Stand), 60), "then seven shields stand before him")
	await frames(100)
	check(near_.position.x >= 22.0 + 11.0 and harm.call(near_) == 0, "who comes at him gets no further than the wall (%.0f px)" % near_.position.x)
	var wall: Arts.Stand = l.get_children().filter(func(n): return n is Arts.Stand)[0]
	var shot := Folk.Flight.new()
	var archer: Dictionary = {}
	for m: Dictionary in Game.data("enemies/shadows.json")["thorn-archer"]["fight"]["moves"]:
		for b: Dictionary in m["beats"]:
			if b.has("bolt") and b.has("v") and not b.has("falls"):
				archer = b
	var who: Folk = stands.call(Vector2(160, 226), false, "thorn-archer")
	shot.of(who, archer, PackedVector2Array([Vector2(-200, 0)]), [PI])
	l.world.add_child(shot)
	await until_gone(shot, Callable(), 200)
	check(not is_instance_valid(shot) and is_instance_valid(wall), "and an arrow breaks on it")
	who.queue_free()
	await until_gone(wall, Callable(), 400)
	check(near_.position.x > 36.0 + 36.0 and harm.call(near_) == 18, "it marches three tiles and pushes him before it, and bursts (%.0f px, %d)" % [near_.position.x, harm.call(near_)])
	check(harm.call(side) == 0 and harm.call(behind) == 0, "beside it and behind him nobody is touched")

	# his Vow: whoever ends a combo well fills it, and the next Art is Surged
	await clean.call()
	his.vow = 0
	near_ = stands.call(Vector2(14, 220))
	for i in 9:
		hero.touch_attack = true
		await until(func(): return not hero.swing.is_empty(), 20)
		await until(func(): return hero.swing.is_empty(), 90)
	check(his.vow == 3 and his.surges(), "three combos that end well fill his Vow (%d)" % his.vow)
	await clean.call()
	var five := range(5).map(func(i): return stands.call(Vector2(0, 220) + Vector2.from_angle(deg_to_rad(-60 + 30 * i)) * (64.0 if i == 2 else 74.0)))
	await casts.call(0)
	check(his.vow == 0, "a Surged Art spends it")
	await frames(90)
	check(five.all(func(f): return harm.call(f) == 14), "and has five chains %s" % [five.map(harm)])

	# by hand: a thumb slides off the button
	await clean.call()
	near_ = stands.call(Vector2(40, 220))
	side = stands.call(Vector2(0, 150))
	var h: Hud = l.hud
	Hud.fingers = true
	var at := h.art_at(0)
	var finger := func(down: bool, drag := Vector2.INF) -> void:
		var e: InputEvent = InputEventScreenTouch.new() if drag == Vector2.INF else InputEventScreenDrag.new()
		e.index = 4
		e.position = at if drag == Vector2.INF else at + drag
		if e is InputEventScreenTouch:
			e.pressed = down
		get_tree().root.push_input(e, true)
	finger.call(true)
	await frames(2)
	check(his.doing < 0, "an Art waits for the thumb to let go")
	finger.call(true, Vector2(2, -60))
	finger.call(false)
	await frames(4)
	check(his.doing == 0 and hero.dir == 6, "and goes the way it has slid")
	await frames(90)
	check(harm.call(side) == 14 and harm.call(near_) < 14, "not at the nearest (%d, %d)" % [harm.call(side), harm.call(near_)])
	await clean.call()
	near_ = stands.call(Vector2(40, 220))
	finger.call(true)
	finger.call(false)
	await frames(90)
	check(harm.call(near_) == 14, "without that, it does")

	# not behind a menu, and not when he is beaten
	await clean.call()
	near_ = stands.call(Vector2(40, 220))
	h.open_bag()
	finger.call(true)
	finger.call(false)
	Input.action_press("art1")
	await frames(4)
	Input.action_release("art1")
	get_tree().root.get_children().filter(func(n): return n is Bag)[0].close()
	await frames(60)
	check(harm.call(near_) == 0 and his.can(0), "nobody casts behind a menu")
	hero.play("death")
	hero.dead = true
	await casts.call(0)
	await frames(40)
	check(harm.call(near_) == 0 and not his.can(0), "nor does he when he is beaten")
	hero.dead = false
	hero.play("idle")
	Input.action_press("art1")
	await frames(90)
	Input.action_release("art1")
	check(harm.call(near_) == 14, "the key 1 is the first of them")

	# a boss is too heavy for the chains: they drag him to it
	Game.return_area = "mae-house"
	Game.go("arena", "start", "gloomhound")
	await until(func(): return not Game._busy and get_tree().get_first_node_in_group("boss") != null, 600)
	hero = get_tree().get_first_node_in_group("hero")
	l = level()
	var big: Boss = get_tree().get_first_node_in_group("boss")
	big.set_physics_process(false)
	hero.safe_until = never
	hero.position = big.position + Vector2(0, 90)
	await frames(3)
	var had := big.hp
	var far := hero.position.distance_to(big.nearest(hero.position))
	hero.arts.ask(0)
	await frames(90)
	check(far > 60.0 and hero.position.distance_to(big.nearest(hero.position)) < 34.0 and had - big.hp == 14, "a boss is too heavy: they drag him to it (from %.0f px to %.0f), and land there (%d)" % [far, hero.position.distance_to(big.nearest(hero.position)), had - big.hp])


func arts_fights() -> void:
	await _casts_at(0, 14)


func arts_fights_more() -> void:
	await _casts_at(14, 27)


func _casts_at(from: int, to: int) -> void:
	## All four of his Arts, plain and Surged, in every fight there is, close to the boss: whatever it has of its own takes them, and the fight goes on.
	var book: Dictionary = Game.data("enemies/bosses.json")
	var lost := []
	var harm := {}
	for id: String in book.keys().filter(func(k): return book[k] is Dictionary and book[k].has("name")).slice(from, to):
		Game.return_area = "mae-house"
		Game.return_at = Vector2.ZERO
		Game.go("arena", "start", id)
		if not await until(func(): return not Game._busy and get_tree().get_first_node_in_group("boss") != null and get_tree().get_first_node_in_group("boss").id == id, 900):
			lost.append(id)
			continue
		hero = get_tree().get_first_node_in_group("hero")
		var b: Boss = get_tree().get_first_node_in_group("boss")
		await frames(200)                                  # (some of them have to come first)
		var hp := b.hp
		var each := []                                     # (each of the eight, until the next one is cast)
		for surged in [false, true]:
			for i in 4:
				if not is_instance_valid(b) or b.dead or not is_instance_valid(hero):
					break
				hero.hp = 1000
				hero.safe_until = Game.now() + 400
				hero.arts.back_at = [0, 0, 0, 0] as Array[int]
				hero.arts.calls.clear()
				hero.arts.vow = 3 if surged else 0
				if hero.is_physics_processing():
					var at := b.nearest(hero.global_position) + Vector2(0, 44)
					if at.y > Stage.FOOT - 12:
						at.y -= 88
					hero.position = at
				var had := b.hp
				hero.arts.ask(i)
				await frames(75)
				if is_instance_valid(b):
					each.append(had - b.hp)
		await frames(260)
		if is_instance_valid(b):
			harm[id] = hp - b.hp
			print("    %s (%d): %d, one by one %s" % [id, b.max_hp, hp - b.hp, each])
		if not is_instance_valid(hero) or not is_instance_valid(b):
			lost.append(id)
	var least := harm.values().filter(func(n): return n > 0).size()
	check(lost.is_empty() and harm.size() == to - from, "in %d fights he casts them, and every one goes on %s" % [to - from, lost])
	check(least >= (to - from) / 2, "and %d of the bosses feel it (the others are out of reach just then, or don't mind a blow)" % least)
