class_name RoadBetween
extends CanvasLayer
## On the road between two regions ("We can have transition loading page between 2 places, but to travel between Wickhaven and Mossback we have to go on a road", the user, 2027-01-02). The way out of one is the way into the
## other (art/src/maps/world.py), and while the next land is fetched one sees Lio walk on along that road (art/src/maps/between.py). Under it the name of where he goes; of the lanterns beside it one after the other begins to burn
## until all of it is there. Nothing in the picture jumps: everything has its place from the first moment.

const LEAST := 1700                                    # ms: so long one sees him walk, however quickly all is there
const LIGHTS := 9
const ROW_OF_DIR8 := Hero.ROW_OF_DIR8

var to := ""                                           # the region he goes to,
var name_ := ""                                        # what it is called, and who lives there
var levels := ""
var way := Vector2.RIGHT                               # which way he walks
var light := Color.WHITE                               # of the hour that he left
var paths: Array[String] = []                          # what has to be fetched,
var kept: Array = []                                   # and what has been: held here until the region holds it itself
var from := 0
var ground: Sprite2D
var lio: Sprite2D
var shadow: Sprite2D
var plate: Control
var art: HudArt


func _ready() -> void:
	layer = 99
	process_mode = Node.PROCESS_MODE_ALWAYS
	from = Game.now()
	ground = Sprite2D.new()
	ground.texture = Game.tex("overworld/road-%s.png" % ("we" if way.x != 0.0 else "ns"))
	ground.centered = false
	ground.modulate = light
	add_child(ground)
	shadow = Actor.make_shadow(Vector2i(19, 5))
	shadow.z_index = 0
	add_child(shadow)
	lio = Sprite2D.new()
	lio.texture = Game.tex("hero/full/male-wick.png")
	lio.hframes = lio.texture.get_width() / Hero.CELL.x
	lio.vframes = lio.texture.get_height() / Hero.CELL.y
	lio.centered = false
	lio.offset = -Vector2(Hero.ANCHOR)
	lio.modulate = light
	add_child(lio)
	art = HudArt.new()
	plate = Control.new()
	plate.set_anchors_preset(Control.PRESET_FULL_RECT)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.draw.connect(_sign)
	add_child(plate)
	_process(0.0)


func fetch() -> void:
	## One thing of it in each frame, so that his step doesn't falter.
	if not paths.is_empty():
		var p: String = paths.pop_front()
		if ResourceLoader.exists(p):
			kept.append(load(p))


func all_there() -> bool:
	return paths.is_empty() and Game.now() - from >= LEAST


func part() -> float:
	## How much of it is there. Not before one has seen him walk: the last lantern burns when he arrives.
	var n := kept.size() + paths.size()
	return minf(float(kept.size()) / maxi(1, n), float(Game.now() - from) / LEAST)


func _process(_dt: float) -> void:
	var v := Game.view()
	var gone := (Game.now() - from) / 1000.0 * Hero.SPEED
	var size := ground.texture.get_size()
	var mid := (v / 2.0).round()
	var room := Vector2(maxf(0.0, size.x - v.x), maxf(0.0, size.y - v.y))
	var far := minf(gone, maxf(room.x, room.y))        # (the stretch is long enough for 8 s; should it ever take longer, he goes on and the land stands still)
	ground.position = Vector2(-room.x * 0.5, -room.y * 0.5).round()
	if way.x != 0.0:
		ground.position = Vector2(-far if way.x > 0 else far - room.x, (v.y - size.y) / 2.0).round()
	else:
		ground.position = Vector2((v.x - size.x) / 2.0, -far if way.y > 0 else far - room.y).round()
	lio.position = mid + Vector2(0, 6)
	shadow.position = lio.position + Vector2(0, -1)
	var dir := Actor.dir8(way)
	lio.frame = (Hero.ACTIONS["run"][0] * 8 + ROW_OF_DIR8[dir]) * lio.hframes + (Game.now() - from) / int(Hero.ACTIONS["run"][2]) % int(Hero.ACTIONS["run"][1])
	plate.queue_redraw()


func _sign() -> void:
	var v := Game.view()
	var mid := roundf(v.x / 2.0)
	var y := v.y - 52.0
	plate.draw_rect(Rect2(0, y, v.x, 52), Color8(0x2B, 0x22, 0x30, 0xE0))
	plate.draw_rect(Rect2(0, y, v.x, 1), Color8(0xC8, 0x8C, 0x46))
	plate.draw_rect(Rect2(0, y + 2, v.x, 1), Color8(0x6A, 0x3E, 0x2C))
	var wide := FX.text_width(name_)
	plate.draw_string(Game.font, Vector2(mid - roundf(wide / 2.0), y + 9 + Game.font.get_ascent(Game.FONT_SIZE)).round(), name_, HORIZONTAL_ALIGNMENT_LEFT, -1, Game.FONT_SIZE, Color8(0xFF, 0xE8, 0xB8))
	art.small(plate, levels, Vector2(mid, y + 27), Color8(0xC8, 0xB4, 0xA0), true, true)
	var lit := int(part() * LIGHTS + 0.001)
	for i in LIGHTS:
		var at := Vector2(mid + (i - LIGHTS / 2) * 16 - 2, y + 39)
		plate.draw_rect(Rect2(at, Vector2(5, 7)), Color8(0x14, 0x0E, 0x18))
		plate.draw_rect(Rect2(at + Vector2(1, 1), Vector2(3, 5)), Color8(0xFF, 0xC8, 0x64) if i < lit else Color8(0x4A, 0x3C, 0x4C))
		if i < lit:
			plate.draw_rect(Rect2(at + Vector2(1, 1), Vector2(2, 3)), Color8(0xFF, 0xF4, 0xC8))
