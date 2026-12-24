extends Node2D
## The main scene holds the current level; Game.go() swaps it. `-- --test` also plays the slice test.


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	# the title screen first; the headless test and the shots go straight to the cottage
	Game.go.call_deferred("overworld" if "--test" in args or "--shots" in args else "title", "start")
	if "--test" in OS.get_cmdline_user_args():
		var test: GDScript = load("res://tests/slice_test.gd")
		if test == null or not test.can_instantiate():  # it has an error in it: no need to wait for its watchdog
			print("TESTS FAILED: slice_test.gd does not compile")
			get_tree().quit(1)
			return
		get_tree().root.add_child.call_deferred(test.new())
	if "--shots" in OS.get_cmdline_user_args():
		get_tree().root.add_child.call_deferred(load("res://tests/shots.gd").new())
