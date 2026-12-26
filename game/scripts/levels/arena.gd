extends Level
## The temple arena (art/sprites/arena, 240 x 304, the preview page's combat stage): clear the shadows,
## then the road leads home. Entered from a lair (area_id = a boss id), it holds that boss's fight instead,
## and sends him back to the area he came from.

const W := 240
const H := 304
const PILLARS := [[40, 108], [176, 196]]               # the foot of each broken column
const WAVE := [["gloom-wolf", Vector2(70, 92)], ["hollow-knight", Vector2(124, 110)], ["gloom-wolf", Vector2(178, 128)]]

var alive := 0
var cleared := false
var area_id := ""                                    # a boss id for a lair fight


func _ready() -> void:
	Game.tod = 0
	var floor_ := Sprite2D.new()
	floor_.texture = Game.tex("arena/temple.png")
	floor_.centered = false
	floor_.z_index = -10
	add_child(floor_)
	setup_world()
	var columns := ["arena/column-a.png", "arena/column-b.png"]
	for i in PILLARS.size():
		var tex := Game.tex(columns[i])
		var foot: Array = PILLARS[i]
		prop(tex, Rect2(), Vector2(foot[0] + 12 - tex.get_width() / 2, foot[1] - tex.get_height()), foot[1])
		block([foot[0] + 6, foot[1] - 6, 12, 6])
	block([0, 0, W, 34])                               # the back wall, its foot at y = 32
	block([-8, 0, 8, H])
	block([W, 0, 8, H])
	block([0, H, W, 8])
	add_hero(Vector2(120, 262), 6)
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
		boss.position = Vector2(120, 130)
		boss.died.connect(func() -> void: _on_boss_died(boss.lingers if boss.freed else 1.4, boss.farewell))       # time to see who it was
		world.add_child(boss)
		add_camera(Rect2(0, 0, W, H))                  # (its bar names it)
		hud.boss = boss
		camera.pois.append(boss)
		return
	add_camera(Rect2(0, 0, W, H), "The Ruined Temple")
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
