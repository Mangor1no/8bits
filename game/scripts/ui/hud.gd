class_name Hud
extends CanvasLayer
## What lies over the game, drawn by art/src/builders/hud_art.py and laid down by HudArt. Upper left Lio himself: his level, his health with a damage trail (hud-ui skill), the light on the way to the next
## level, his Steps and his gold, and under it what he has just found. Upper right the small map (HudMap), which opens the big one, and two keys: his bag, and everybody in the game. Between the two a boss, and
## under that what there is to announce. In the lower corners a stick, and Attack with Step and the four Light Arts of his class (Arts) round it.
## It is made for a phone held on its side: whatever is touched is 40 px wide at the least, more than one sees of it, and nothing that has to be read lies under a thumb. Who plays with a keyboard
## (WASD/arrows, J/Space, K/Shift, 1 to 4) sees the letters of the keys, and the Arts as four small tiles, instead of the stick and its buttons.
## Every place is counted from the edges of room() and stays where it is, whatever is in it.

const EDGE := 4.0                                      # px to the edge of the picture
const STATUS := Vector2(140, 36)                       # so much room has the upper left corner at the most
const STRIP := Vector2(27, 2)                          # in it: his bars,
const STEPS := Vector2(33, 20)                         # his Steps,
const GOLD := Vector2(60, 20)                          # and his gold
const FOUND := Vector2(2, 42)                          # under it: what he has found,
const ROWS := 4                                        # so many at a time,
const ROW := 15.0                                      # px from one to the next,
const TOLD := 2600                                     # and how long it stands there (ms)
const KEY := Vector2(43, 24)                           # the two wide keys,
const KEYS := 47.0                                     # px from one to the other,
const REACH := Vector2(45, 44)                         # and what a thumb may touch of each
const ATTACK := Vector2(-52, -52)                      # from the lower right corner of the room
const STEP := Vector2(-114, -26)
const ARTS: Array[Vector2] = [Vector2(-132, -68), Vector2(-111, -109), Vector2(-71, -132), Vector2(-25, -129)]             # in an arc round Attack, 46 px from one to the next
const PIPS: Array[Vector2] = [Vector2(-80, -60), Vector2(-73, -73), Vector2(-60, -80)]                                     # and the three jewels of his gauge, set into Attack's ring
const TILES := Vector2(-133, -34)                      # who plays with keys has them here,
const TILE := 33.0                                     # px from one to the next
const TILE_PIPS := Vector2(-102, -34)                  # and the jewels between them
const ATTACK_R := 30.0
const STEP_R := 21.0
const ART_R := 20.0
const AIMS := 14.0                                     # px: if the thumb slides so far from an Art's button, he aims it by hand,
const AIM_FAR := 46.0                                  # and so far is as far as he can
const NEAR := 28.0                                     # px: a thumb is broad, and so far beside a button it still counts (and beside the picture, where the phone is held)
const REST := Vector2(58, -58)                         # where the stick waits, from the lower left corner,
const RING := 32.0                                     # how big it is,
const STICK_R := 26.0                                  # and how far it goes
const LOW := 0.25                                      # of his health: from here on his heart beats
const MENDS := 1.3                                     # so fast his bar grows when he is healed: of its length, in a second

static var fingers := true                             # is the game played with them? Until the first key is pressed, and from the next touch on

var hero: Hero
var view: Control
var art: HudArt
var shown := 1.0
var trail := 1.0
var trail_from := 1.0
var hit_at := -10000
var mend_at := -10000                                  # since when he is being healed
var last_hp := -1
var stick_id := -1
var stick_origin := Vector2.ZERO
var stick_at := Vector2.ZERO
var held := {}                                         # which finger is on "attack", on "step", or on the number of an Art
var aimed := {}                                        # and for an Art: [where the finger came down, the way it is aimed]
var title := ""
var title_at := 0
var region: Region                                     # on a huge map: the small map
var rang := -10000                                     # a coin has just come in
var told := []                                         # [text, colour, ms, its picture, its row]: what he has just found, or has to know
var boss: Boss
var boss_trail := 1.0
var boss_from := 1.0
var boss_hit_at := -10000
var boss_hp := -1


func _ready() -> void:
	layer = 10
	art = HudArt.new()
	view = Control.new()
	view.set_anchors_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.draw.connect(_draw_hud)
	add_child(view)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED:                     # a menu: no finger that goes up behind it would be noticed, and Lio would run on
		_let_go()


## ---- where everything is

func room() -> Rect2:
	## The view, less what a phone's notch and round corners take of it: as much on either side, so that the middle stays the middle.
	var all := Rect2(Vector2.ZERO, Game.view())
	if not (OS.has_feature("ios") or OS.has_feature("android")):
		return all
	var win := Vector2(DisplayServer.window_get_size())
	var less := lost(win, Rect2(DisplayServer.get_display_safe_area()), all.size.x)
	return all.grow_individual(-less, 0, -less, 0)


static func lost(win: Vector2, safe: Rect2, wide: float) -> float:
	## So much of it at either side: what the dark beside the picture leaves of that.
	var k := Game.pixel(win)
	return maxf(0.0, notch(win, safe) - (win.x - wide * k) / 2.0) / k


static func notch(win: Vector2, safe: Rect2) -> float:
	return clampf(maxf(safe.position.x, win.x - safe.end.x), 0.0, win.x / 8.0)


func status() -> Rect2:
	return Rect2(room().position + Vector2(EDGE, EDGE), STATUS)


func panel() -> Vector2:
	## The small map's upper left corner (the sky hangs over it by 4 px).
	return Vector2(room().end.x - EDGE - HudMap.WIDE, 6)


func key_at(i: int) -> Vector2:
	## The two wide keys: under the map, or in the corner where there is none.
	return Vector2(panel().x + KEYS * i, panel().y + HudMap.FOOT if is_instance_valid(region) else EDGE)


func bag_button() -> Rect2:
	return Rect2(key_at(0) - Vector2(4, 4), REACH + Vector2(4, 0))


func cast_button() -> Rect2:
	return Rect2(key_at(1) - Vector2(2, 4), Vector2(room().end.x - key_at(1).x + 2, REACH.y))


func map_button() -> Rect2:
	## The whole small map, and the edge of the screen round it.
	return Rect2(panel().x - 6, 0, HudMap.WIDE + 10, 64)


func attack_at() -> Vector2:
	return room().end + ATTACK


func step_at() -> Vector2:
	return room().end + STEP


func art_at(i: int) -> Vector2:
	## The middle of an Art's button.
	return room().end + (ARTS[i] if fingers else TILES + Vector2(15 + TILE * i, 15))


func stick_rests() -> Vector2:
	return Vector2(room().position.x, room().end.y) + REST


## ---- what there is to tell

func show_title(text: String, delay_ms := 0) -> void:
	title = text
	title_at = Game.now() + delay_ms


func tell(text: String, colour: Color, sign_ := "+ ") -> void:
	## It takes a row that is free, or else that of the oldest; none moves to make room.
	var rows := range(ROWS).map(func(_i): return -1)
	for i in told.size():
		if Game.now() - told[i][2] < TOLD:
			rows[told[i][4]] = i
	var row: int = rows.find(rows.min())
	var items: Array = Game.data("extras/extras.json")["ui"]["items"]
	var n := items.find_custom(func(it: Dictionary) -> bool: return it["name"] == text)
	var thing := "thing-%d" % n if n >= 0 and art.at.has("thing-%d" % n) else ""
	if n >= 0 and items[n]["rarity"] == "common":        # (its grey is that of the cobbles)
		colour = art.ink["cream"]
	told.append([text if thing != "" else sign_ + text, colour, Game.now(), thing, row])


func _process(dt: float) -> void:
	if not is_instance_valid(hero):
		return
	var now := Game.now()
	var f := clampf(float(hero.hp) / hero.max_hp, 0.0, 1.0)
	if last_hp < 0:
		shown = f
		trail = f
		trail_from = f
	elif hero.hp < last_hp:
		trail_from = maxf(trail, shown)
		hit_at = now
	last_hp = hero.hp
	if f > shown:                                       # healed: a light piece shows at once how far it goes, 150 ms later the red grows into it
		if now - mend_at > 1000:
			mend_at = now
		if now - mend_at > 150:
			mend_at = now - 151
			shown = minf(f, shown + MENDS * dt)
	else:
		shown = f
		mend_at = -10000
	# the trail holds 0.2 s, then catches up over 0.25 s
	trail = _catches_up(trail_from, shown, hit_at)
	if is_instance_valid(boss) and not boss.dead:
		var b := clampf(float(boss.hp) / boss.max_hp, 0.0, 1.0)
		if boss_hp >= 0 and boss.hp < boss_hp:
			boss_from = maxf(boss_trail, b)
			boss_hit_at = now
		boss_hp = boss.hp
		boss_trail = _catches_up(boss_from, b, boss_hit_at)
	told = told.filter(func(x): return now - x[2] < TOLD)
	view.queue_redraw()


static func _catches_up(from: float, to: float, since: int) -> float:
	return maxf(lerpf(from, to, smoothstep(0.0, 1.0, (Game.now() - since - 200) / 250.0)), to)


## ---- the picture

func _draw_hud() -> void:
	if not is_instance_valid(hero):
		return
	_draw_lio(status().position)
	var rows := {}
	for x in told:
		rows[x[4]] = x                                  # (a later one has the row)
	for i: int in rows:
		var at := status().position + FOUND + Vector2(0, ROW * i)
		if rows[i][3] != "":
			art.put(view, rows[i][3], at)
		FX.draw_text(view, rows[i][0], at + Vector2(0 if rows[i][3] == "" else 16, -3), rows[i][1])
	if is_instance_valid(region):
		HudMap.draw(view, art, region, panel(), not fingers)
	for i in 2:
		art.put(view, "key", key_at(i))
		art.middle(view, ["bag", "cast"][i], key_at(i) + Vector2(21, 12))
		if not fingers:
			art.small(view, "BC"[i], key_at(i) + Vector2(35, 13), art.ink["light"])
	_draw_boss(roundf(room().get_center().x))
	_draw_title(roundf(room().get_center().x))
	_draw_arts()
	if fingers:
		for finger: int in aimed:
			_draw_aim(held[finger], aimed[finger][1])
		var strikes := "attack" in held.values()
		art.middle(view, "attack-down" if strikes else "attack", attack_at())
		art.icon(view, Arts.table()[hero.kind]["weapon"], attack_at() - Vector2(15, 14 if strikes else 15))
		_draw_pips()
		art.middle(view, "step-down" if "step" in held.values() else "step" if hero.step_charges > 0 else "step-spent", step_at())
		var ring := stick_rests()
		if stick_id >= 0:                               # (a thumb beside the picture moves it too: the ring stays whole)
			var all := room().grow(-RING - 1.0)
			ring = stick_origin.clamp(all.position, all.end).round()
		art.middle(view, "stick", ring)
		art.middle(view, "knob", ring + (stick_at - stick_origin if stick_id >= 0 else Vector2.ZERO).round())


func _draw_lio(at: Vector2) -> void:
	var p := Game.purse
	var since := Game.now() - hit_at
	var f := float(hero.hp) / hero.max_hp
	var beats := f <= LOW and hero.hp > 0 and Game.now() / 200 % 2 == 0
	var strip := at + STRIP
	if since < 300:                                     # a short shake, the bar alone
		strip.x += roundf(2.0 * pow(1.0 - since / 300.0, 1.5) * cos(since / 1000.0 * TAU * 12.0))
	art.put(view, "strip", strip)
	art.fill(view, "hp", strip, "hp-lost", trail)
	if f > shown:
		art.fill(view, "hp", strip, "hp-heal", minf(f, 1.0))
	art.fill(view, "hp", strip, "hp-hit" if since < 70 else "hp-low" if beats else "hp", shown)
	art.fill(view, "xp", strip, "xp", float(p.xp) / Purse.need(p.level))
	art.put(view, "heart-low" if beats else "heart", strip + Vector2(5, 1))
	art.put(view, "portrait", at)
	var face := Rect2(art.faces["hurt" if since < 300 else "well"], art.inside["portrait"].size)
	view.draw_texture_rect_region(hero.sprite.texture, Rect2(at + art.inside["portrait"].position, face.size), face)
	art.put(view, "level", at + Vector2(5, 23))
	art.number(view, p.level, at + Vector2(15, 25), "gold", true)
	art.number(view, hero.hp, at + Vector2(116, 4))
	for i in 2:
		art.put(view, "boot" if i < hero.step_charges else "boot-spent", at + STEPS + Vector2(12 * i, 0))
	art.put(view, "coin", at + GOLD)
	art.number(view, p.gold, at + GOLD + Vector2(12, 0), "white" if Game.now() - rang < 90 else "gold")


func _draw_boss(mid: float) -> void:
	## Its name, and close under it its health in a frame of the Night's: the same trail.
	if not is_instance_valid(boss) or boss.dead:
		return
	var at := Vector2(mid - 112, 10)
	art.put(view, "boss", at)
	art.fill(view, "boss", at, "boss-lost", boss_trail)
	art.fill(view, "boss", at, "boss-hit" if Game.now() - boss_hit_at < 70 else "boss-hp", clampf(float(boss.hp) / boss.max_hp, 0.0, 1.0))
	FX.draw_text(view, boss.title, Vector2(mid, 0), art.ink["light"], true)


func _draw_arts() -> void:
	## The four of his class: bright when he can cast them, dark as long as they recover, and a hand goes round meanwhile. Three pips, and light breaks out of them all: the next one is Surged.
	var his: Dictionary = Arts.table()[hero.kind]
	var what := "art" if fingers else "tile"
	var surges := hero.arts.surges()
	for i in 4:
		if surges and hero.arts.can(i):
			art.middle(view, "%s-surge-%d" % [what, Game.now() / 200 % 2], art_at(i))
	var size: Vector2 = art.at[what + "-spent"].size
	for i in 4:
		var a: Dictionary = his["arts"][i]
		var at := art_at(i) - (size / 2.0).floor()
		var in_ := ((size - Vector2(a["at"][2], a["at"][3])) / 2.0).floor()
		var left := hero.arts.left(i)
		if left > 0.0 and not hero.arts.calls.has(i):
			art.put(view, what + "-spent", at)
			art.icon(view, a["spent"], at + in_)
			art.wipe(view, art.sheet, art.at["%s-%s" % [what, hero.kind]], at, 1.0 - left)
			art.wipe(view, art.icons, Rect2(a["at"][0], a["at"][1], a["at"][2], a["at"][3]), at + in_, 1.0 - left)
		elif left == 0.0 and Game.now() - hero.arts.back_at[i] < 90 and hero.arts.back_at[i] > 0:
			art.put(view, what + "-flash", at)            # it is back
			art.icon(view, a["at"], at + in_)
		else:
			var down := fingers and i in held.values()
			art.put(view, "art-%s-down" % hero.kind if down else "%s-%s" % [what, hero.kind], at)
			art.icon(view, a["at"], at + in_ + Vector2(0, 1 if down else 0))
			if hero.arts.calls.has(i) and Game.now() / 240 % 3 != 2:
				art.put(view, "call", at + Vector2(size.x - 11, -3))             # (once more, and his shield comes home)
		if not fingers:
			art.small(view, a["key"], at + Vector2(24, 21), art.ink["light"])
	if not fingers:
		_draw_pips()
	if Game.now() < hero.arts.named_until:             # the gift of his mentor has a name
		var mid := roundf(room().get_center().x)
		art.put(view, "ribbon", Vector2(mid - 45, 56))
		art.small(view, hero.arts.named, Vector2(mid, 59), art.ink["line"], false, true)


func _draw_pips() -> void:
	for i in 3:
		var lit := "pip-" + hero.kind if i < hero.arts.vow else "pip-spent"
		art.middle(view, "pip-full" if hero.arts.surges() and Game.now() / 160 % 3 == i else lit, room().end + (PIPS[i] if fingers else TILE_PIPS + Vector2(TILE * i, 0)))


func _draw_aim(i: int, way: Vector2) -> void:
	## Where an Art will go that he aims by hand: along a line, at a spot, or as a wall across his way.
	if way == Vector2.ZERO or hero.arts.left(i) > 0.0:
		return
	var him := hero.get_global_transform_with_canvas().origin
	var dots := []
	match Arts.table()[hero.kind]["arts"][i]["aims"]:
		"line":
			dots = range(2, 13).map(func(k): return way.normalized() * k * 9.0)
		"spot":
			dots = range(24).map(func(k): return way * 6.0 * Game.TILE + Vector2.from_angle(k * TAU / 24.0) * 3.0 * Game.TILE)
		"wall":
			dots = range(-9, 10).map(func(k): return way.normalized() * 22.0 + way.normalized().orthogonal() * k * 6.5)
	for d: Vector2 in dots:
		view.draw_rect(Rect2((him + d).round() - Vector2(3, 3), Vector2(6, 6)), art.ink["line"])
	for d: Vector2 in dots:
		view.draw_rect(Rect2((him + d).round() - Vector2(2, 2), Vector2(4, 4)), art.ink["light"])


func _draw_title(mid: float) -> void:
	## The area's name when he arrives, or what has happened: a parchment rolls out, stays for 2 s, and rolls up again. Always under the place of a boss, whether there is one or not.
	var k := Game.now() - title_at
	if title == "" or k < 0 or k >= 2200:
		return
	var tight := Game.font == null or FX.text_width(title) + 32.0 > 2.0 * minf(mid - status().end.x, panel().x - 6.0 - mid)     # (on the smallest screens a long one is written in the small letters)
	var wide := (art.small_wide(title) if tight else float(FX.text_width(title))) + 20.0
	var half := roundf(wide / 2.0 * clampf(minf(k / 160.0, (2200 - k) / 120.0), 0.0, 1.0))
	var at := Vector2(mid - half, 32)
	var x := 0.0
	while x < half * 2.0:
		art.put(view, "scroll", at + Vector2(x, 0), half * 2.0 - x)
		x += art.at["scroll"].size.x
	art.put(view, "scroll-end", at - Vector2(5, 0))
	art.put(view, "scroll-end", at + Vector2(half * 2.0 - 3.0, 0))
	if half < roundf(wide / 2.0):
		return
	if tight:
		art.small(view, title, Vector2(mid, 40), art.ink["line"], false, true)
	else:
		view.draw_string(Game.font, Vector2(mid - roundf(FX.text_width(title) / 2.0), 34.0 + Game.font.get_ascent(Game.FONT_SIZE)).round(), title, HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE, art.ink["line"])


## ---- what it opens: the game waits behind it

func _open(menu: CanvasLayer) -> void:
	get_tree().paused = true
	menu.connect("closed", func(): get_tree().paused = false)
	get_tree().root.add_child(menu)


func open_map(at_post := false) -> void:
	if get_tree().paused or not is_instance_valid(region):
		return
	var x := RegionMap.new()
	x.region = region
	x.at_post = at_post
	_open(x)


func open_showcase() -> void:
	## Everyone in the game (ui/showcase.gd).
	if not get_tree().paused:
		_open(Showcase.new())


func open_bag(reveal := false) -> void:
	## The bag (ui/bag.gd). With reveal, everything not yet in it is added and lands one by one.
	if get_tree().paused:
		return
	var b := Bag.new()
	var all: Array = Game.data("extras/extras.json")["ui"]["items"]
	if reveal:
		b.reveal_from = Game.bag.size()
		for i in all.size():
			if not i in Game.bag:
				Game.bag.append(i)
	b.items = Game.bag.duplicate()
	_open(b)


func open_travel(here := "") -> void:
	## The lantern posts' fast travel (ui/travel.gd).
	if get_tree().paused:
		return
	var t := Travel.new()
	t.here = here
	_open(t)


## ---- fingers and keys

func _input(event: InputEvent) -> void:
	if not is_instance_valid(hero):
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_C:
				open_showcase()
			KEY_B:
				open_bag()
			KEY_M when is_instance_valid(region):
				open_map()
			KEY_T:
				var here = get_parent().get("area_id")
				open_travel(here if here != null else "")
			_:                                             # (one of the game's own: a phone's volume keys are keys, too)
				if ["left", "right", "up", "down", "attack", "step"].any(func(a): return event.is_action(a)):
					fingers = false
				return
		fingers = false
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch and event.pressed:
		if event.device != InputEvent.DEVICE_ID_EMULATION:        # (a click of the mouse comes as a touch, too)
			fingers = true
		_press(event.index, event.position)
	elif event is InputEventScreenTouch:
		if aimed.has(event.index):                       # an Art goes off as the thumb lets go of it
			if not event.canceled:
				hero.arts.ask(held[event.index], aimed[event.index][1])
			aimed.erase(event.index)
		held.erase(event.index)
		if event.index == stick_id:
			stick_id = -1
			hero.touch_move = Vector2.ZERO
	elif event is InputEventScreenDrag and aimed.has(event.index):
		var d: Vector2 = event.position - aimed[event.index][0]
		aimed[event.index][1] = (d / AIM_FAR).limit_length(1.0) if d.length() > AIMS else Vector2.ZERO
	elif event is InputEventScreenDrag and fingers:
		if stick_id < 0 and not held.has(event.index) and event.position.x < Game.view().x * 0.5 and not _opens(event.position):
			_take(event.index, event.position)             # a thumb that has lain there since before a menu or the last place
		if event.index == stick_id:
			var d: Vector2 = event.position - stick_origin
			stick_at = stick_origin + d.limit_length(STICK_R)
			hero.touch_move = (d / STICK_R).limit_length(1.0) if d.length() > 4 else Vector2.ZERO


func _opens(p: Vector2) -> String:
	## What a touch there opens. Beside the picture counts as its edge.
	p = p.clamp(room().position, room().end - Vector2.ONE)
	return "bag" if bag_button().has_point(p) else "cast" if cast_button().has_point(p) else "map" if is_instance_valid(region) and map_button().has_point(p) else ""


func _press(finger: int, p: Vector2) -> void:
	match _opens(p):
		"bag":
			open_bag()
		"cast":
			open_showcase()
		"map":
			open_map()
		_:
			var q := p.clamp(room().position, room().end)
			if not fingers:                                # (with a mouse, he can click on the tiles)
				for i in 4:
					if Rect2(art_at(i) - Vector2(15, 15), Vector2(30, 30)).has_point(q):
						hero.arts.ask(i)
				return
			var off := {"attack": q.distance_to(attack_at()) - ATTACK_R, "step": q.distance_to(step_at()) - STEP_R}
			for i in 4:
				off[i] = q.distance_to(art_at(i)) - ART_R
			var nearest: Variant = off.keys().reduce(func(x: Variant, y: Variant) -> Variant: return x if off[x] <= off[y] else y)
			if off[nearest] < NEAR:                        # between two of them, the nearer one
				held[finger] = nearest
				if nearest is int:
					aimed[finger] = [p, Vector2.ZERO]
				elif nearest == "attack":
					hero.touch_attack = true
				else:
					hero.touch_step = true
			elif p.x < Game.view().x * 0.5 and stick_id < 0:
				_take(finger, p)
			return
	get_viewport().set_input_as_handled()


func _take(finger: int, p: Vector2) -> void:
	stick_id = finger
	stick_origin = p
	stick_at = p


func _let_go() -> void:
	held.clear()
	aimed.clear()
	if stick_id >= 0:
		stick_id = -1
		if is_instance_valid(hero):
			hero.touch_move = Vector2.ZERO
