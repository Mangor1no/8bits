class_name Actor
extends CharacterBody2D
## Shared by the hero and foes: a sheet sprite on the feet anchor, a multiply blob shadow, HP, and the
## hit reactions from the combat-hit-feel skill (per-fighter hit stop, white flash, eased knockback).

signal died

const FLASH := preload("res://shaders/flash.gdshader")
const SHADOW_SHADE := Color8(0x90, 0x88, 0xB0)          # multiply, never black at half opacity (as the page)
const FLAT := 0.35                                     # how flat the ground lies under a long body, as its paws are drawn
enum { WALLS = 1, LIO = 2, FOES = 4, PEN = 8 }         # the physics layers: walls stop everyone, foes stop only each other, a
                                                       # pen only the beast it was made for (Hound)

var max_hp := 30
var hp := 30
var dead := false
var stop_until := 0                                    # hit stop: this fighter skips its update until then
var flash_until := 0
var stun_until := 0
var kb_dir := Vector2.ZERO
var kb_px := 0.0
var kb_from := 0
var kb_done := 0.0
var sprite: Sprite2D
var shadow: Sprite2D
var anim := ""
var anim_from := 0
var dir := 0
var box := Vector2.ZERO                                # the ground it stands on
var high := 12.0                                       # px over it: where a blow meets its body
var thing := false                                     # it can be struck, but nobody aims at it with a foe in reach
var first := false                                     # he aims at it before all others in reach


func add_box(size: Vector2, layer: int) -> void:
	box = size
	var shape := CollisionShape2D.new()
	shape.shape = RectangleShape2D.new()
	shape.shape.size = box
	shape.position = Vector2(0, -box.y / 2.0)
	add_child(shape)
	collision_layer = layer
	collision_mask = WALLS if layer == LIO else WALLS | FOES


func make_sprite(sheet: Texture2D, cell: Vector2i, anchor: Vector2i, shadow_size: Vector2i) -> void:
	sprite = Sprite2D.new()
	sprite.texture = sheet
	sprite.hframes = sheet.get_width() / cell.x
	sprite.vframes = sheet.get_height() / cell.y
	sprite.centered = false
	sprite.offset = -Vector2(anchor)
	var mat := ShaderMaterial.new()
	mat.shader = FLASH
	mat.set_shader_parameter("tod", Game.tod)
	sprite.material = mat
	if shadow_size.x > 0:
		shadow = make_shadow(shadow_size)
		add_child(shadow)
	add_child(sprite)


static func make_shadow(size: Vector2i, strength := 1.0) -> Sprite2D:
	## The ground shadow, a multiply on the feet (sprite-shadows). Sheets no longer carry one. A lifted
	## thing's shadow is smaller and lighter (strength < 1 mixes the shade toward white).
	var s := Sprite2D.new()
	s.texture = blob(size.x, size.y, strength)
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL
	s.material = m
	s.z_index = -1                                     # over the ground, under every standing thing
	return s


static func blob(w: int, h: int, strength := 1.0) -> ImageTexture:
	## A pixel ellipse in the shadow shade, white (no change under multiply) outside it.
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	var rx := w / 2.0
	var ry := h / 2.0
	for y in h:
		for x in w:
			var dx := (x + 0.5 - rx) / rx
			var dy := (y + 0.5 - ry) / ry
			if dx * dx + dy * dy <= 1.0:
				img.set_pixel(x, y, Color.WHITE.lerp(SHADOW_SHADE, strength))
	return ImageTexture.create_from_image(img)


static func footprint(along: float, across: float, angle: float) -> ImageTexture:
	## The shadow of a beast on four legs facing `angle`: an ellipse along its body, as flat as its paws are drawn.
	var w := ceili(Vector2(along * cos(angle), across * sin(angle)).length())
	var h := maxi(3, ceili(Vector2(along * sin(angle), across * cos(angle)).length() * FLAT))
	var img := Image.create(w * 2 + 1, h * 2 + 1, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 1, 1, 0))
	for y in range(-h, h + 1):
		for x in range(-w, w + 1):
			var p := Vector2(x, y / FLAT).rotated(-angle) / Vector2(along, across)
			if p.length() <= 1.0:
				img.set_pixel(x + w, y + h, SHADOW_SHADE)
	return ImageTexture.create_from_image(img)


func round_foot() -> void:
	## On the huge maps the outlines of what stops one run at every angle. There a foot is round, and the ground knows no up and down: one slides along, and catches on no corner.
	motion_mode = MOTION_MODE_FLOATING
	wall_min_slide_angle = deg_to_rad(4.0)
	var points := PackedVector2Array()
	for i in 8:
		points.append(Vector2.from_angle((i + 0.5) * TAU / 8.0) * box / 2.0 / cos(PI / 8.0))
	for s in get_children():
		if s is CollisionShape2D:
			s.shape = ConvexPolygonShape2D.new()
			s.shape.points = points


func nearest(_from: Vector2) -> Vector2:
	## The point of its body a blow from there meets: where it stands, unless it is long (Boss).
	return global_position


func told_at() -> Vector2:
	## Over this place one reads what a blow has done to it.
	return global_position


func frozen() -> bool:
	return Game.now() < stop_until


func play(name: String) -> void:
	if anim != name:
		anim = name
		anim_from = Game.now()


func anim_time() -> int:
	return Game.now() - anim_from


func take_hit(damage: int, from: Vector2, tier: Dictionary, stun_ms := 0) -> void:
	if dead:
		return
	hp = maxi(0, hp - damage)
	var t := Game.now()
	var stop: int = tier.get("hitstop_ms", 0)
	if hp == 0:
		stop = 150                                     # a kill freezes longer
	stop_until = maxi(stop_until, t + stop)
	flash_until = t + 33 * maxi(1, tier.get("flash_frames", 1))
	kb_dir = (global_position - from).normalized()
	kb_px = tier.get("knockback_px", 0)
	kb_from = t + stop                                 # knockback starts after the freeze
	kb_done = 0.0
	stun_until = maxi(stun_until, t + stop + stun_ms)
	Game.shake(tier.get("shake_px", 0) if hp > 0 else 3.0, tier.get("shake_ms", 0) if hp > 0 else 170)
	FX.number(get_parent(), told_at() + Vector2(0, -30), damage, hp == 0)
	on_hit()
	if hp == 0:
		fall()


func fall() -> void:
	dead = true
	collision_layer = 0
	on_death()


func on_hit() -> void:
	pass


func on_death() -> void:
	pass


func update_hit_reactions() -> void:
	var t := Game.now()
	var m: ShaderMaterial = sprite.material
	m.set_shader_parameter("amount", 1.0 if t < flash_until else 0.0)
	m.set_shader_parameter("tint", Vector3.ONE)
	m.set_shader_parameter("keep_outline", false)
	if kb_px > 0 and t >= kb_from and not frozen():
		var k := clampf(float(t - kb_from) / 133.0, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - k, 3.0)               # ease-out (combat-hit-feel)
		var step := (e - kb_done) * kb_px
		kb_done = e
		move_and_collide(kb_dir * step)
		if k >= 1.0:
			kb_px = 0.0


func turned(_to: int) -> int:
	## The frame of its sheet with the drawing that is up now as it is seen when it faces that way (mirrors.gd).
	return sprite.frame


func sink(down: float) -> void:
	## Into the ground, so many px deep (0: it stands on it; less: it is in the air).
	sprite.position.y = roundf(down)
	sprite.material.set_shader_parameter("cut", 100000.0 if down <= 0.0 else 3.0 - roundf(down))


func set_frame(row: int, col: int) -> void:
	sprite.frame = clampi(row * sprite.hframes + col, 0, sprite.hframes * sprite.vframes - 1)


static func dir8(v: Vector2) -> int:
	## 0 = right, then clockwise on screen: down-right, down, down-left, left, up-left, up, up-right.
	return posmod(roundi(v.angle() / (PI / 4.0)), 8)
