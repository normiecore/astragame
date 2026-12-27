extends SceneTree
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var game: Node = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for i in range(3):
		game.show_style(i)
		await process_frame
		assert(is_instance_valid(game.active))
		assert(game.active.get_child_count() > 0)
		print("PASS sample ", i, ": ", game.active.get_child_count(), " mesh nodes")
	quit()
