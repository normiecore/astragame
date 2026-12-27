extends SceneTree
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var game: Node = load("res://main.tscn").instantiate()
	root.add_child(game)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://previews"))
	await process_frame
	for i in range(3):
		game.show_scene(i)
		await process_frame
		game.active.call("handle_touch", Vector2(360,560))
		await create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		if image == null or image.is_empty():
			push_error("No real rendering device for capture")
			quit(1)
			return
		var out := "res://previews/godot-%02d.png" % (i+1)
		var err := image.save_png(out)
		if err != OK:
			push_error("Could not save "+out)
			quit(1)
			return
		print("Actual Godot capture: ",out," ",image.get_size())
	quit()
