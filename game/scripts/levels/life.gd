class_name Life
extends Node
## What makes a town live (the "people", "beasts" and "moving" of a region's json, art/src/maps/life.py): its people on their rounds by the
## hours, who stop and speak when Lio comes near; animals; smoke, washing, the mill's wheel, the fountain. Only what is in the view is moved
## on the screen, and nobody comes or goes while one can see it.

const NEAR := 34.0                                     # px: so close somebody stops for Lio,
const SHY := 50.0                                      # and doves fly up
const PACE := {"hen": 17.0, "rooster": 17.0, "chick": 15.0, "sheep": 10.0, "duck": 9.0, "dove": 11.0}
const MIND := ["note", "heart", "dots", "laugh", "bread", "sun"]
const FLIGHT := 3600.0                                 # ms

const WORDS := 11                                      # (the HUD: 10; the map and the bag: 50)

var region: Region
var kinds: Dictionary
var sheet: Texture2D
var people: Array[Neighbour] = []
var beasts: Array[Beast] = []
var moving: Array[Piece] = []
var says: Says
var speaker: Neighbour


func setup(r: Region) -> void:
	region = r
	kinds = Game.data("overworld/life.json")
	sheet = Game.tex("overworld/life.png")
	for p in r.d["people"]:
		var n := Neighbour.new()
		n.entry = Region._entry(p)
		n.life = self
		n.begin(p)
		r.world.add_child(n)
		if not p.has("way"):
			r.block([n.position.x - 5, n.position.y - 5, 10, 5])
			n.stone = r.blocks.get_child(-1)
		people.append(n)
	for q in r.d.get("beasts", []):
		var b := Beast.new()
		b.life = self
		b.begin(q)
		r.world.add_child(b)
		beasts.append(b)
	for q in r.d.get("moving", []):
		var m := Piece.new()
		m.life = self
		m.of(q["kind"])
		m.position = Vector2(q["at"][0], q["base"])
		m.up = q["base"] - q["at"][1]
		m.phase = q["phase"]
		m.when = q.get("when", Region.TIMES)
		m.dry = q.get("dry", false)
		if q.has("cut"):
			m.cut = Vector2(q["cut"][0], q["cut"][1])
		r.world.add_child(m)
		moving.append(m)
	var over := CanvasLayer.new()                      # what somebody says is over everything: lamps, lit windows, rain and snow, and what the HUD shows; only what stops the game lies over it
	over.layer = WORDS
	over.follow_viewport_enabled = true
	r.add_child(over)
	says = Says.new()
	over.add_child(says)


func turn(at_once := false) -> void:
	## Who is about at this hour and in this weather. Whoever is in the view stays until it has moved on.
	var wet := region.weather in ["rain", "storm", "snow"]
	var v := region.sees().grow(48) if not at_once else Rect2()
	for all in [people, beasts, moving]:
		for n in all:
			var there: bool = region.time in n.when and not (n.dry and wet)
			if n.there != there and (at_once or not v.has_point(n.position)):
				n.there = there
				if n is Neighbour and n.stone:
					n.stone.set_deferred("disabled", not there)


func _process(dt: float) -> void:
	if region.camera == null or not is_instance_valid(region.hero):
		return
	if Engine.get_process_frames() % 20 == 0:
		turn()
	var v := region.sees().grow(90)
	var lio := region.hero.global_position
	var t := Game.now()
	var ms := minf(dt, 0.1) * 1000.0
	var spoke := speaker
	speaker = null
	var best := NEAR
	for p in people:
		p.visible = p.there and v.has_point(p.position)
		var far := p.position.distance_to(lio) - (9.0 if p == spoke else 0.0)      # (between two of them he hears the one out)
		if p.visible and far < best:
			best = far
			speaker = p
	for p in people:
		if p.there:
			p.step(ms, t, p == speaker, lio)
	for b in beasts:
		b.visible = b.there and v.has_point(b.home)
		if b.visible:
			b.step(t, lio)
	for m in moving:
		m.visible = m.there and v.has_point(m.position)
		if m.visible:
			m.show_at(t)
	says.of(speaker)


class Piece extends Sprite2D:
	## A picture of life.png, playing; its foot stands at its position, or `up` over it.
	var life: Life
	var kind := ""
	var up := 0.0
	var phase := 0
	var when: Array = Region.TIMES
	var dry := false
	var there := false
	var cut := Vector2.ZERO                            # only this strip of it: from where, how wide (kit.upright)
	var q: Dictionary

	func _init() -> void:
		centered = false
		region_enabled = true
		visible = false

	func of(k: String) -> void:
		if k != kind:
			kind = k
			q = life.kinds[k]
			texture = life.sheet

	func show_at(t: int) -> void:
		var w: float = q["size"][0]
		region_rect = Rect2(q["at"][0] + ((t + phase) / int(q["ms"])) % int(q["frames"]) * w, q["at"][1], w, q["size"][1])
		offset = Vector2(-(w - q["foot"][0]) if flip_h else -q["foot"][0], roundf(-q["foot"][1] - up))
		if cut.y > 0.0:
			region_rect.position.x += cut.x
			region_rect.size.x = cut.y
			offset.x += cut.x


class Beast extends Piece:
	const STILL := {"hen": 46, "rooster": 58, "chick": 38, "dove": 50, "sheep": 44}       # %: so often it only stands there and looks, instead of moving on the spot
	var name_ := ""
	var own := 1.0                                     # how quick it is: no two of them keep time ("The chickens animation are in sync")
	var home := Vector2.ZERO
	var r := 0.0
	var fled := -INF                                   # when it flew up
	var shade: Node2D

	func begin(e: Dictionary) -> void:
		name_ = e["kind"]
		home = Vector2(e["at"][0], e["at"][1])
		r = e["r"]
		position = home
		phase = absi(hash("%s %d %d" % [name_, int(home.x), int(home.y)])) % 90000
		own = 0.8 + float(phase % 101) / 101.0 * 0.44
		when = e.get("when", Region.TIMES)
		dry = e.get("dry", false)
		of(name_)
		if name_ != "duck":
			shade = Actor.make_shadow(Vector2i(17, 5) if name_ == "sheep" else Vector2i(5, 3) if name_.begins_with("butterfly") else Vector2i(9, 3))
			add_child(shade)

	func show_at(t: int) -> void:
		super(t)
		if not STILL.has(kind):
			return
		var ms := int(q["ms"])
		var n := int((t + phase) * own)
		var turn_ := n / (ms * int(q["frames"]))       # each time round it makes up its mind anew
		var i := 0 if absi(hash([turn_, phase])) % 100 < STILL[kind] else n / ms % int(q["frames"])
		region_rect.position.x = q["at"][0] + i * q["size"][0]

	func _spot(i: int) -> Vector2:
		var h := hash([i, phase])
		var a := float(h % 6283) / 1000.0
		return home + Vector2(cos(a), sin(a) * (1.0 if name_ == "duck" else 0.5)) * r * sqrt(float((h / 7000) % 1000) / 1000.0)

	func step(t: int, lio: Vector2) -> void:
		var n := t + phase
		up = 0.0
		if name_.begins_with("butterfly"):
			position = (home + Vector2(sin(n / 1700.0) * r + sin(n / 410.0) * 7.0, cos(n / 2300.0) * r * 0.6)).round()
			up = 13.0 + sin(n / 300.0) * 5.0
			show_at(t)
			return
		if name_ == "crow":                              # round and round over a camp: one sees it from afar
			of("crow-fly")
			var a := n / 2100.0
			position = (home + Vector2(cos(a) * r, sin(a) * r * 0.45)).round()
			up = 66.0 + sin(n / 1100.0) * 9.0
			flip_h = sin(a) > 0.0
			show_at(t)
			return
		if name_ == "dove":
			if t - fled > FLIGHT + 900 and position.distance_to(lio) < SHY:
				fled = t + phase % 260
			var u := (t - fled) / FLIGHT
			if u >= 0.0 and u < 1.0:
				of("dove-fly")
				position = (home + Vector2(sin(u * TAU) * 90.0, 0)).round()
				up = sin(u * PI) * 74.0
				flip_h = u > 0.25 and u < 0.75
				show_at(t)
				return
		if r > 0.0:
			var turn_ := 5200 + phase % 2600
			var i := n / turn_
			var a := _spot(i - 1)
			var b := _spot(i)
			var f := minf(1.0, float(n % turn_) / maxf(1.0, a.distance_to(b) / PACE[name_] * 1000.0))
			position = a.lerp(b, f).round()
			flip_h = b.x < a.x
			of(name_ + "-walk" if f < 1.0 and life.kinds.has(name_ + "-walk") else name_)
		show_at(t)


class Neighbour extends "res://scripts/levels/overworld.gd".Townsfolk:
	## Somebody who lives there: his round is [x, y, ms he stays, which way he looks] from corner to corner, and round again.
	var life: Life
	var way: Array = []
	var pace := 28.0
	var at := 0
	var stays := 0.0
	var when: Array = Region.TIMES
	var dry := false
	var there := false
	var chats := false
	var lines: Array = []
	var line := -1
	var stone: CollisionShape2D
	var place := Vector2.ZERO
	var looks := "down"
	var mind: Piece
	var spoke := 0

	func begin(p: Dictionary) -> void:
		when = p.get("when", Region.TIMES)
		dry = p.get("dry", false)
		chats = p.get("chats", false)
		lines = p.get("says", [])
		way = p.get("way", [])
		pace = p.get("speed", 28.0)
		looks = p.get("dir", "down")
		place = Vector2(p["pos"][0], p["pos"][1])
		if not way.is_empty():                           # not all of them set out from home at once
			at = hash(p["sheet"]) % way.size()
			place = Vector2(way[at][0], way[at][1])
			stays = way[at][2]
			if way[at].size() > 3:
				looks = way[at][3]
		position = place
		visible = false

	func _process(_dt: float) -> void:
		pass                                            # (Life moves them)

	func step(ms: float, t: int, met: bool, lio: Vector2) -> void:
		var does := "idle"
		var way_ := looks
		if met:
			way_ = _toward(lio - place)
			if t - spoke > 5200 or life.says.who != self:
				line = (line + 1) % maxi(1, lines.size())
				spoke = t
			if t - spoke < 1900:
				does = "talk"
		elif stays > 0.0 or way.size() < 2:
			stays -= ms
			if chats and (t + hash(place) % 7000) / 3500 % 2 == 0:
				does = "talk"
		else:
			var goal: Array = way[(at + 1) % way.size()]
			var to := Vector2(goal[0], goal[1])
			does = "walk"
			looks = _toward(to - place) if place.distance_to(to) > 0.5 else looks
			way_ = looks
			place = place.move_toward(to, pace * ms / 1000.0)
			if place == to:
				at = (at + 1) % way.size()
				stays = goal[2]
				if goal.size() > 3:
					looks = goal[3]
		position = place.round()
		if not visible:
			return
		var A: Array = entry.get("anims", {}).get(does, idle)
		var dirs: Array = entry.get("dirs", ["down", "left", "right", "up"])
		frame = (int(A[0]) + (maxi(0, dirs.find(way_)) if dirs.size() > 1 else 0)) * hframes + (t / int(A[2])) % int(A[1])
		_think(t, does == "walk" or met)

	func _think(t: int, busy: bool) -> void:
		## What he has in mind, over his head for two seconds and a half; those in company oftener.
		var every := 7000 if chats else 19000
		var n := t + hash(when.size() + entry["sheet"].hash()) % every
		var on := not busy and not lines.is_empty() and n % every < 2500
		if on and mind == null:
			mind = Piece.new()
			mind.life = life
			add_child(mind)
		if mind:
			mind.visible = on
			if on:
				mind.of("says-" + MIND[hash([n / every, entry["sheet"]]) % MIND.size()])
				mind.position = Vector2(6, 0)
				mind.up = entry["tall"] + Tags.ROOM + (2.0 if n % every < 120 else 0.0)          # (over his name)
				mind.show_at(0)

	static func _toward(v: Vector2) -> String:
		return ("left" if v.x < 0 else "right") if absf(v.x) > absf(v.y) else "up" if v.y < 0 else "down"


class Says extends Node2D:
	## Somebody's words over his head, on a slip of paper; it lies over the dark of the night.
	const INK := Color8(0x4A, 0x30, 0x40)
	const PAPER := Color8(0xFF, 0xF8, 0xE8)
	const EDGE := Color8(0x33, 0x22, 0x2E)
	const WIDE := 150                                   # px, then a new row
	var who: Neighbour
	var line := -1
	var rows: Array[String] = []

	func of(p: Neighbour) -> void:
		if p != null and (p != who or p.line != line) and not p.lines.is_empty():
			rows.clear()
			var row := ""
			for w: String in str(p.lines[p.line]).split(" "):
				if row != "" and FX.text_width(row + " " + w) > WIDE:
					rows.append(row)
					row = w
				else:
					row = w if row == "" else row + " " + w
			rows.append(row)
			line = p.line
			queue_redraw()
		who = p
		visible = p != null and not p.lines.is_empty()
		if visible:
			position = p.position + Vector2(0, -float(p.entry["tall"]) - Tags.ROOM - 4.0)

	func _draw() -> void:
		var wide := 0
		for r in rows:
			wide = maxi(wide, FX.text_width(r))
		var b := Rect2(-roundi(wide / 2.0) - 6, -rows.size() * 12 - 6, wide + 12, rows.size() * 12 + 6)
		draw_rect(b.grow_individual(0, 1, 0, 1), EDGE)
		draw_rect(b.grow_individual(1, 0, 1, 0), EDGE)
		draw_rect(b, PAPER)
		for i in 4:
			draw_rect(Rect2(-4 + i, i, 9 - i * 2, 1), EDGE)
			if i < 3:
				draw_rect(Rect2(-3 + i, i, 7 - i * 2, 1), PAPER)
		for i in rows.size():
			var at := Vector2(-roundi(FX.text_width(rows[i]) / 2.0), b.position.y + 3 + i * 12)
			if Game.font:
				draw_string(Game.font, (at + Vector2(0, Game.font.get_ascent(Game.FONT_SIZE))).round(), rows[i], HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE, INK)
