extends Level
## The temple arena (art/sprites/arena, the preview page's combat stage; its ground: stage.gd): clear the shadows,
## then the road leads home. Entered from a lair (area_id = a boss id), it holds that boss's fight instead,
## and sends him back to the area he came from.

const PILLARS := {Stage.WIDE: [[-5, 108], [221, 196]], Stage.UPRIGHT: [[40, 108], [176, 196]]}          # the foot of each broken column
const OWN_PILLARS := {"echo": [[94, 118], [122, 226]]}          # where a hall has its own
const WAVE := [["gloom-wolf", Vector2(52, 92)], ["hollow-knight", Vector2(124, 110)], ["gloom-wolf", Vector2(196, 128)]]

var alive := 0
var cleared := false
var area_id := ""                                    # a boss id for a lair fight


func _ready() -> void:
	Game.tod = 0
	var field := Stage.of(area_id)
	var floor_ := Sprite2D.new()
	floor_.texture = Game.tex("arena/temple.png")
	floor_.centered = false
	floor_.z_index = -10
	if field == Stage.WIDE:
		floor_.position = Stage.PICTURE
	else:
		floor_.region_enabled = true
		floor_.region_rect = Rect2(field.position - Stage.PICTURE, field.size)
	add_child(floor_)
	setup_world()
	var columns := ["arena/column-a.png", "arena/column-b.png"]
	for i in columns.size():
		var tex := Game.tex(columns[i])
		var foot: Array = OWN_PILLARS.get(area_id, PILLARS[field])[i]
		prop(tex, Rect2(), Vector2(foot[0] + 12 - tex.get_width() / 2, foot[1] - tex.get_height()), foot[1])
		block([foot[0] + 6, foot[1] - 6, 12, 6])
	var x0 := field.position.x
	var x1 := field.end.x
	block([x0, 0, x1 - x0, 34])                        # the back wall, its foot at y = 32
	block([x0 - 8, 0, 8, Stage.FOOT])
	block([x1, 0, 8, Stage.FOOT])
	block([x0, Stage.FOOT, x1 - x0, 8])
	add_hero(Vector2(Stage.MIDDLE, 262), 6)
	if area_id != "":
		var boss: Boss
		match area_id:                                 # those with moves of their own
			"gloomhound":
				boss = Hound.new()
			"thornmother":
				boss = Thornmother.new()
			"sentinel":
				boss = Sentinel.new()
			"bramblebeast":
				boss = Bramblebeast.new()
			"mirror-knight":
				boss = MirrorKnight.new()
			"pip":
				boss = ShadowedPip.new()
			"caravan":
				boss = LostCaravan.new()
			"siren":
				boss = Siren.new()
			"bog-wyrm":
				boss = BogWyrm.new()
			"avalanche-troll":
				boss = AvalancheTroll.new()
			"ice-warden":
				boss = IceWarden.new()
			"black-knight":
				boss = BlackKnight.new()
			"sandshade-scorpion":
				boss = Sandshade.new()
			"cinder-golem":
				boss = CinderGolem.new()
			"magma-drake":
				boss = MagmaDrake.new()
			"echo":
				boss = LastNight.new()
			"vanguard":
				boss = LongNight.new()
			"despair":
				boss = Despair.new()
			"thornwall":
				boss = Thornwall.new()
			"codex":
				boss = CodexGuardian.new()
			"keeper-21":
				boss = HollowKeeper.new()
			"lios-doubt":
				boss = LiosDoubt.new()
			"colossus":
				boss = GloomColossus.new()
			"herald":
				boss = NightHerald.new()
			"hollow-vanguard":
				boss = HollowVanguard.new()
			"shadow-lio":
				boss = ShadowLio.new()
			_:
				boss = Boss.new()
		boss.id = area_id
		boss.position = Vector2(Stage.MIDDLE, 130)
		boss.died.connect(func() -> void: _on_boss_died(boss.lingers if boss.freed else 1.4, boss.farewell))       # time to see who it was
		world.add_child(boss)
		add_camera(field)                              # (its bar names it)
		hud.boss = boss
		camera.pois.append(boss)
		return
	add_camera(field, "The Ruined Temple")
	await get_tree().create_timer(0.6).timeout
	for w in WAVE:
		var f := Foe.new()
		f.kind = w[0]
		f.position = w[1]
		f.died.connect(_on_foe_died)
		world.add_child(f)
		alive += 1


func _on_boss_died(stays: float, word: String) -> void:
	if cleared:
		return
	cleared = true
	hud.show_title(word)
	await get_tree().create_timer(stays).timeout
	Game.go("overworld", "post", Game.return_area)


func _on_foe_died() -> void:
	alive -= 1
	if alive == 0 and not cleared:
		cleared = true
		hud.show_title("Cleared!")
		await get_tree().create_timer(1.2).timeout
		Game.go("overworld", "from_arena")
