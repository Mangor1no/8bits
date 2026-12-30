class_name Purse
extends RefCounted
## What Lio brings home: gold, XP and level (docs/systems/progression.md, economy.md) and the things in his bag, by number. Kept in
## user://keeper.json; a test neither reads nor writes it.

signal gained(level: int)

const FILE := "user://keeper.json"
const STRONGER := 1.12                                 # a level's worth of strength, his and theirs
const HARDER := 1.09                                   # and of what a blow of theirs costs him
const TOUGHER := 1.09                                  # and of his health

var gold := 0
var xp := 0
var level := 1
var things := {}                                       # index into extras.json ui.items -> how many
var changed := false


static func need(l: int) -> int:
	## XP from this level to the next.
	return roundi(100.0 * pow(l, 1.5) * pow(1.045, l) / 10.0) * 10


static func worth(l: int) -> float:
	## g(L): what gold is worth at that level.
	return pow(1.05, l - 1)


static func xp_of(l: int, his: int) -> int:
	## For a shadow of that level; less for one far below him, down to a tenth.
	return maxi(1, roundi(8.0 * pow(l, 0.6) * worth(l) * clampf(1.0 - 0.15 * (his - l - 2), 0.1, 1.0)))


func might() -> float:
	return pow(STRONGER, level - 1)


func health() -> int:
	return roundi(100.0 * pow(TOUGHER, level - 1))


func learn(n: int) -> void:
	xp += n
	changed = true
	while xp >= need(level):
		xp -= need(level)
		level += 1
		gained.emit(level)


func earn(n: int) -> void:
	gold += n
	changed = true


func take(thing: int) -> void:
	things[thing] = int(things.get(thing, 0)) + 1
	changed = true
	if not thing in Game.bag:
		Game.bag.append(thing)


func keep() -> void:
	if not changed or Game.counted:
		return
	changed = false
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"gold": gold, "xp": xp, "level": level, "things": things}))


func recall() -> void:
	if Game.counted or not FileAccess.file_exists(FILE):
		return
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not d is Dictionary:
		return
	gold = maxi(0, int(d.get("gold", 0)))
	level = maxi(1, int(d.get("level", 1)))
	xp = clampi(int(d.get("xp", 0)), 0, need(level) - 1)
	var count: int = Game.data("extras/extras.json")["ui"]["items"].size()
	for k in d.get("things", {}):
		if int(k) >= 0 and int(k) < count:
			things[int(k)] = int(d["things"][k])
			if not int(k) in Game.bag:
				Game.bag.append(int(k))
