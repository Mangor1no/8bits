class_name HudMap
## The small map in the upper right corner: the land round Lio, a pixel for sixteen, with the lantern posts, the lairs and the shadows that are about; over its corner the time of the day and the weather; on the
## parchment under it the place he is in; and in a camp, how much light its fire has caught, and then how long it still burns warm.

const PER := 16.0                                      # px of the land to one of it
const WIDE := 90.0                                     # px: the frame, and the parchment
const LABEL := Vector2(0, 43)                          # from its upper left corner: the parchment,
const EMBERS := Vector2(6, 58)                         # the fire,
const FOOT := 68.0                                     # and where the next thing may begin


static func draw(ci: CanvasItem, art: HudArt, region: Region, where: Vector2, keys: bool) -> void:
	art.put(ci, "frame", where)
	var w: Rect2 = art.inside["frame"]
	var o := where + w.position
	var pic := region.small
	var me := (region.hero.global_position / PER).round()
	var from := (me - w.size / 2.0).round().clamp(Vector2.ZERO, pic.get_size() - w.size)
	ci.draw_texture_rect_region(pic, Rect2(o, w.size), Rect2(from, w.size))
	var shown := Rect2(Vector2.ZERO, w.size)
	for g in region.grounds:
		for f in g["foes"]:
			if is_instance_valid(f) and not f.dead:
				var q: Vector2 = (f.global_position / PER).round() - from
				if shown.grow(-2).has_point(q):
					ci.draw_rect(Rect2(o + q, Vector2(3, 3)), art.ink["line"])
					ci.draw_rect(Rect2(o + q, Vector2(2, 2)), art.ink["lilac"])
	var mark := func(what: String, at: Vector2) -> void:
		var q := (at / PER).round() - from
		if shown.grow(-4).has_point(q):
			art.middle(ci, what, o + q)
	for p in region.d["posts"]:
		mark.call("mark-post", Vector2(p[0], p[1]))
	for l in region.d["lairs"]:
		mark.call("mark-lair", Vector2(l["at"][0], l["at"][1]))
	art.middle(ci, "mark-lio", o + (me - from).clamp(Vector2(4, 4), w.size - Vector2(4, 4)))
	# the place
	art.put(ci, "ribbon", where + LABEL)
	art.small(ci, region.here if region.here != "" else region.d["name"], where + LABEL + Vector2(WIDE / 2.0, 3), art.ink["line"], false, true)
	if keys:
		art.small(ci, "M", where + LABEL + Vector2(WIDE - 11.0, 3), art.ink["brown"], false)
	var sky := "sky-%s-%s" % [region.time, region.weather]
	art.put(ci, sky if art.at.has(sky) else "sky-day-clear", where - Vector2(6, 4))
	if region.camp.is_empty():
		return
	var c: Dictionary = region.camp
	var warm: bool = c["free"] > 0
	var much := clampf(float(c["free"] - Game.now()) / Region.WARM if warm else float(c["fell"]) / Region.WARMS, 0.0, 1.0)
	art.put(ci, "embers", where + EMBERS)
	art.fill(ci, "embers", where + EMBERS, "warm" if warm else "dusk", much)
	art.put(ci, "%s-%d" % ["warm" if warm else "dusk", Game.now() / 120 % 3], where + EMBERS + Vector2(-7, -3))
