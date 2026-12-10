extends Node2D
## The main scene holds the current level; Game.go() swaps it. `-- --test` also plays the slice test.


func _ready() -> void:
	Game.go.call_deferred("overworld", "start")
	if "--test" in OS.get_cmdline_user_args():
		get_tree().root.add_child.call_deferred(load("res://tests/slice_test.gd").new())
	if "--shots" in OS.get_cmdline_user_args():
		get_tree().root.add_child.call_deferred(load("res://tests/shots.gd").new())
