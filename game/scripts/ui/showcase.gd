class_name Showcase
extends CanvasLayer
## The character showcase: everyone in the game, by group, animating in place at 1x. Tap one to see it
## alone, on the left; on the right one turns it, plays each animation, cycles the hero's ranks. Opened from the HUD's
## "Cast" button or C; Esc, C or Close shuts it. The game is paused behind it.
##
## Data: hero/full sheets, npc/cast.json (companions, townsfolk, creatures), enemies/shadows.json and
## enemies/bosses.json, all written by the art build.

signal closed

const TABS := ["Heroes", "Friends", "Folk", "Shadows", "Bosses"]
const RANKS := ["wick", "spark", "flame", "blaze", "torch", "flickering", "beacon", "keeper"]
const HERO_DIRS := ["down", "left", "right", "up", "down-left", "down-right", "up-left", "up-right"]
const HERO_ANIMS := {"idle": [0, 10, 140], "run": [8, 8, 90], "step": [0, 5, 90, "", 10], "attack 1": [16, 8, 80], "attack 2": [8, 8, 80, "", 10], "attack 3": [16, 8, 80, "", 10],
	"attack 1, running": [24, 8, 80], "attack 2, running": [24, 8, 80, "", 10], "attack 3, running": [32, 8, 80, "", 10],
	"charge": [48, 8, 90], "charge, walking": [40, 8, 90, "", 10], "charge, moving": [48, 8, 90, "", 10], "hurt": [32, 5, 100], "fall": [40, 7, 140]}
const ORC_ANIMS := {"idle": [0, 4, 150], "walk": [8, 8, 100], "attack": [16, 8, 80], "hurt": [24, 6, 90], "death": [32, 8, 110]}
const EIGHT := ["right", "down-right", "down", "down-left", "left", "up-left", "up", "up-right"]
const BG := Color8(0x12, 0x10, 0x17)
const PANEL := Color8(0x1E, 0x19, 0x26)
const INK := Color8(0xFF, 0xF6, 0xDC)
const DIM := Color8(0x9A, 0x8F, 0xA8)
const GOLD := Color8(0xFF, 0xD2, 0x7A)
const TOP := 56                                           # the grid starts under the title and tabs
const PANEL_W := 200                                      # one alone: its name and what one can do with it, on the right

var groups := {}                                          # tab -> [entry]
var tab := 0
var scroll := 0.0
var detail := -1                                          # index in the current tab, or -1 for the grid
var dir_i := 0
var anim_i := 0
var sheet_i := 0
var view: Control
var clip: Control
var grid: Node2D
var stage: Node2D
var stage_sprite: Sprite2D
var laid := Vector2.ZERO                                  # the view that all this was laid out for
var press_at := Vector2.ZERO
var press_scroll := 0.0
var dragging := false
var buttons := []                                         # [Rect2, action] for the current screen


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	groups = build_groups()
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	clip = Control.new()
	clip.position = Vector2(0, TOP)
	clip.clip_contents = true
	clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(clip)
	grid = Node2D.new()
	clip.add_child(grid)
	stage = Node2D.new()
	add_child(stage)
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_ui)
	add_child(view)
	_lay()


func _lay() -> void:
	laid = Game.view()
	clip.size = laid - Vector2(0, TOP)
	var was := scroll
	_fill_grid()
	scroll = was
	_apply_scroll()
	if detail >= 0:
		for c: Node2D in stage.get_children():
			c.position = feet()


func feet() -> Vector2:
	## Where one stands who is looked at alone: in the middle of what the panel leaves free.
	return Vector2(roundf((Game.view().x - PANEL_W) / 2.0), Game.view().y - 40)


# ---------------------------------------------------------------------------- data

static func build_groups() -> Dictionary:
	var g := {}
	var heroes := []
	for face in [["Lio", "male"], ["Lia", "female"]]:
		var sheets := []
		for r in RANKS:
			sheets.append([r.capitalize(), "hero/full/%s-%s.png" % [face[1], r]])
		heroes.append(_entry(face[0], "The Keeper of the Light", sheets, Vector2i(64, 56), Vector2i(32, 46), HERO_DIRS, HERO_ANIMS))
	g["Heroes"] = heroes
	var cast: Dictionary = Game.data("npc/cast.json")
	g["Friends"] = cast["companions"].map(func(c): return _from_json(c, "Companion"))
	g["Folk"] = cast["people"].map(func(c): return _from_json(c, String(c["region"]).capitalize()))
	var shadows := []
	var sj: Dictionary = Game.data("enemies/shadows.json")
	for kind in sj:
		var s: Dictionary = sj[kind]
		var c := int(s["cell"])
		shadows.append(_entry(kind.replace("-", " ").capitalize(), "Creature" if s.get("fight", {}).get("role", "") == "Meadow" else "Shadow", [["", s["sheet"]]], Vector2i(c, c),
			Vector2i(int(s["anchor"][0]), int(s["anchor"][1])), s["dirs"], s["anims"]))
	shadows.append(_entry("Practice Orc", "The temple arena", [["", "enemies/orc.png"]], Vector2i(64, 64), Vector2i(32, 43), EIGHT, ORC_ANIMS))
	shadows.append(_entry("Big Orc", "The temple arena", [["", "enemies/orc-big.png"]], Vector2i(64, 64), Vector2i(32, 43), EIGHT, ORC_ANIMS))
	g["Shadows"] = shadows
	var roots := {}
	for c in g["Folk"]:
		roots[c["name"]] = c["below"]
	var bosses := []
	var bj: Dictionary = Game.data("enemies/bosses.json")
	var keys := bj.keys()
	keys.sort_custom(func(a, b): return int(bj[a]["chapter"]) < int(bj[b]["chapter"]))
	for k in keys:
		var b: Dictionary = bj[k]
		var c := int(b["cell"])
		bosses.append(_entry(b["name"], "Chapter %d" % int(b["chapter"]), [["", b["sheet"]]], Vector2i(c, c),
			Vector2i(int(b["anchor"][0]), int(b["anchor"][1])), b["dirs"], b["anims"]))
		bosses[-1]["below"] = roots.get(b.get("was", ""), 0)          # (it stands on the same roots as who it was)
		bosses[-1]["rock"] = k == "siren"
		bosses[-1]["hole"] = k == "bog-wyrm"
	g["Bosses"] = bosses
	return g


static func _from_json(c: Dictionary, sub: String) -> Dictionary:
	var e := _entry(c["name"], sub, [["", c["sheet"]]], Vector2i(int(c["frame"][0]), int(c["frame"][1])),
		Vector2i(int(c["anchor"][0]), int(c["anchor"][1])), c["dirs"], c["anims"])
	e["below"] = int(c.get("below", 0))
	return e


static func _entry(name: String, sub: String, sheets: Array, frame: Vector2i, anchor: Vector2i, dirs: Array, anims: Dictionary) -> Dictionary:
	var front := 0
	for want in ["down", "south"]:
		if want in dirs:
			front = dirs.find(want)
			break
	return {"name": name, "sub": sub, "sheets": sheets, "frame": frame, "anchor": anchor, "dirs": dirs,
		"anims": anims, "front": front}


static func under_it(e: Dictionary) -> Sprite2D:
	## Its shadow, or the rock that the Siren sits on; the Bog Wyrm stands in a hole, and that is drawn with it.
	if e.get("hole", false):
		return Sprite2D.new()
	if e.get("rock", false):
		var rock := Sung.picture("rock", Vector2i(76, 56), Vector2i(38, 40))
		rock.frame = 7
		return rock
	return Actor.make_shadow(Vector2i(19, 5) if e["frame"].x <= 96 else Vector2i(31, 7))


static func region_of(e: Dictionary, sheet_i: int, anim: String, dir: int, t: int) -> Array:
	## [texture, region] for an entry's frame at time t (ms). An animation may name its own sheet, and the column that it begins in.
	var a: Array = e["anims"][anim]
	var path: String = a[3] if a.size() > 3 and a[3] else e["sheets"][sheet_i][1]
	var tex := Game.tex(path)
	var fr: Vector2i = e["frame"]
	var rows_per: int = 1 if e["dirs"].size() == 1 else e["dirs"].size()
	var row := int(a[0]) + (dir if rows_per > 1 else 0)
	var col := (int(a[4]) if a.size() > 4 else 0) + (t / maxi(1, int(a[2]))) % int(a[1])
	return [tex, Rect2(col * fr.x, row * fr.y, fr.x, fr.y)]


# ---------------------------------------------------------------------------- the grid

func _cols() -> int:
	return int(Game.view().x) / (180 if TABS[tab] == "Bosses" else 108)


func _cell_size() -> Vector2:
	return Vector2(int(Game.view().x) / _cols(), 196 if TABS[tab] == "Bosses" else 112)


func _fill_grid() -> void:
	for c in grid.get_children():
		c.queue_free()
	var list: Array = groups[TABS[tab]]
	var cs := _cell_size()
	for i in list.size():
		var cell := Cell.new()
		cell.entry = list[i]
		cell.size = cs
		cell.position = Vector2((i % _cols()) * cs.x, (i / _cols()) * cs.y)
		grid.add_child(cell)
	scroll = 0.0
	_apply_scroll()


func _max_scroll() -> float:
	var rows := ceili(groups[TABS[tab]].size() / float(_cols()))
	return maxf(0.0, rows * _cell_size().y - clip.size.y + 8)


func _apply_scroll() -> void:
	scroll = clampf(scroll, 0.0, _max_scroll())
	grid.position = Vector2(0, -round(scroll))


# ---------------------------------------------------------------------------- the detail stage

func open_detail(i: int) -> void:
	detail = i
	var e := current()
	dir_i = e["front"]
	anim_i = 0
	sheet_i = 0
	clip.visible = false
	for c in stage.get_children():
		c.queue_free()
	var under := under_it(e)
	under.position = feet()
	stage.add_child(under)
	stage_sprite = Sprite2D.new()
	stage_sprite.centered = false
	stage_sprite.region_enabled = true
	stage_sprite.position = feet()
	stage_sprite.offset = -Vector2(e["anchor"])
	stage.add_child(stage_sprite)


func close_detail() -> void:
	detail = -1
	clip.visible = true
	for c in stage.get_children():
		c.queue_free()
	stage_sprite = null


func current() -> Dictionary:
	return groups[TABS[tab]][detail]


func anim_names() -> Array:
	return current()["anims"].keys()


func _process(_dt: float) -> void:
	if laid != Game.view():
		_lay()
	if stage_sprite:
		var e := current()
		var r := region_of(e, sheet_i, anim_names()[anim_i], dir_i, Game.now())
		stage_sprite.texture = r[0]
		stage_sprite.region_rect = r[1]
	view.queue_redraw()


# ---------------------------------------------------------------------------- drawing and input

func _draw_ui() -> void:
	buttons.clear()
	var all := Game.view()
	view.draw_rect(Rect2(0, 0, all.x, TOP), BG)
	FX.draw_text(view, "Characters", Vector2(8, 4), GOLD)
	_button("Close", Rect2(all.x - 60, 0, 60, 24), "close", INK)
	var w := int(all.x) / TABS.size()
	for i in TABS.size():
		var r := Rect2(i * w, 28, w, 24)
		view.draw_rect(Rect2(r.position + Vector2(2, 0), r.size - Vector2(4, 2)), PANEL if i != tab else Color8(0x3A, 0x2D, 0x54))
		_button(TABS[i], r, "tab:%d" % i, GOLD if i == tab else DIM)
	if detail < 0:
		return
	var e := current()
	var stands := feet()
	view.draw_rect(Rect2(20, stands.y + 4, stands.x * 2 - 40, 1), PANEL)
	_button("<", Rect2(0, stands.y - 160, 44, 160), "prev", INK)
	_button(">", Rect2(stands.x * 2 - 44, stands.y - 160, 44, 160), "next", INK)
	var x := all.x - PANEL_W
	var mid := x + PANEL_W / 2.0 - 5
	FX.draw_text(view, e["name"], Vector2(mid, 68), GOLD, true)
	FX.draw_text(view, e["sub"], Vector2(mid, 86), DIM, true)
	FX.draw_text(view, "%d / %d" % [detail + 1, groups[TABS[tab]].size()], Vector2(mid, 104), DIM, true)
	var y := 130
	_choice("Turn: " + str(e["dirs"][dir_i]), Rect2(x, y, PANEL_W - 10, 26), "turn", INK)
	_choice("Move: " + str(anim_names()[anim_i]).replace("_", " "), Rect2(x, y + 32, PANEL_W - 10, 26), "anim", INK)
	if e["sheets"].size() > 1:
		_choice("Rank: " + str(e["sheets"][sheet_i][0]), Rect2(x, y + 64, PANEL_W - 10, 26), "rank", INK)
	_choice("Back to the list", Rect2(x, y + 108, PANEL_W - 10, 26), "back", DIM)


func _choice(label: String, r: Rect2, action: String, colour: Color) -> void:
	view.draw_rect(r, PANEL)
	_button(label, r, action, colour)


func _button(label: String, r: Rect2, action: String, colour: Color) -> void:
	buttons.append([r, action])
	FX.draw_text(view, label, Vector2(r.position.x + r.size.x / 2, r.position.y + (r.size.y - 13) / 2), colour, true)


func do(action: String) -> void:
	var e: Dictionary = current() if detail >= 0 else {}
	match action:
		"close":
			close()
		"back":
			close_detail()
		"prev":
			open_detail(posmod(detail - 1, groups[TABS[tab]].size()))
		"next":
			open_detail(posmod(detail + 1, groups[TABS[tab]].size()))
		"turn":
			dir_i = (dir_i + 1) % e["dirs"].size()
		"anim":
			anim_i = (anim_i + 1) % anim_names().size()
		"rank":
			sheet_i = (sheet_i + 1) % e["sheets"].size()
		_:
			if action.begins_with("tab:"):
				close_detail()
				tab = int(action.substr(4))
				_fill_grid()


func close() -> void:
	closed.emit()
	queue_free()


func _input(event: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE, KEY_C:
				if detail >= 0 and event.physical_keycode == KEY_ESCAPE:
					close_detail()
				else:
					close()
			KEY_LEFT, KEY_A:
				if detail >= 0: do("prev")
				else: do("tab:%d" % posmod(tab - 1, TABS.size()))
			KEY_RIGHT, KEY_D:
				if detail >= 0: do("next")
				else: do("tab:%d" % posmod(tab + 1, TABS.size()))
			KEY_UP, KEY_W:
				scroll -= _cell_size().y; _apply_scroll()
			KEY_DOWN, KEY_S:
				scroll += _cell_size().y; _apply_scroll()
			KEY_J, KEY_SPACE:
				if detail >= 0: do("anim")
			KEY_K:
				if detail >= 0: do("turn")
			KEY_R:
				if detail >= 0: do("rank")
	elif event is InputEventMouseButton and event.pressed and detail < 0:
		if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			scroll += 24; _apply_scroll()
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			scroll -= 24; _apply_scroll()
	elif event is InputEventScreenTouch:
		if event.pressed:
			press_at = event.position
			press_scroll = scroll
			dragging = false
		elif not dragging:
			tap(event.position)
	elif event is InputEventScreenDrag and detail < 0 and event.position.y > TOP:
		if event.position.distance_to(press_at) > 6:
			dragging = true
		scroll = press_scroll - (event.position.y - press_at.y)
		_apply_scroll()


func tap(p: Vector2) -> void:
	for b in buttons:
		if b[0].has_point(p):
			do(b[1])
			return
	if detail < 0 and p.y > TOP:
		var cs := _cell_size()
		var q := p - Vector2(0, TOP) + Vector2(0, scroll)
		var i := int(q.y / cs.y) * _cols() + int(q.x / cs.x)
		if i >= 0 and i < groups[TABS[tab]].size():
			open_detail(i)


class Cell extends Node2D:
	## One character in the grid: its idle facing front, its ground shadow, its name.
	var entry: Dictionary
	var size := Vector2.ZERO
	var sprite: Sprite2D

	func _ready() -> void:
		var feet := Vector2(round(size.x / 2), size.y - 24 - int(entry.get("below", 0)))      # (roots reach over the name)
		var under := Showcase.under_it(entry)
		under.position = feet
		add_child(under)
		sprite = Sprite2D.new()
		sprite.centered = false
		sprite.region_enabled = true
		sprite.position = feet
		sprite.offset = -Vector2(entry["anchor"])
		add_child(sprite)

	func _process(_dt: float) -> void:
		var anim: String = "idle" if entry["anims"].has("idle") else entry["anims"].keys()[0]
		var r := Showcase.region_of(entry, 0, anim, entry["front"], Game.now())
		sprite.texture = r[0]
		sprite.region_rect = r[1]

	func _draw() -> void:
		var half := FX.text_width(entry["name"]) / 2.0          # (a long name stays inside the picture)
		FX.draw_text(self, entry["name"], Vector2(roundf(clampf(size.x / 2, 3 + half - position.x, Game.view().x - 3 - half - position.x)), size.y - 20), Showcase.INK, true)
