extends SceneTree
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	var game: Node = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.show_scene(0)
	await process_frame
	var salt: Node = game.active
	assert(salt.beds.size()==9)
	var xy: Array = salt.beds[1]["gate"]
	var was_open: bool = salt.opening[1]
	salt.handle_touch(Vector2(float(xy[0]),float(xy[1])))
	assert(salt.opening[1] != was_open)
	salt._process(0.6)
	assert(salt.fill[1] > 0)
	print("PASS salt: tap toggles gate and raises fill=",salt.fill[1])
	game.show_scene(1)
	await process_frame
	var kelp: Node = game.active
	var before: Vector2 = kelp.boat
	var target := Vector2(450,600)
	kelp.handle_touch(target)
	for j in range(180):
		kelp._process(1.0/60.0)
	assert(kelp.boat.distance_to(target)<4.0)
	assert(kelp.boat.distance_to(before)>20)
	assert(kelp.harvested>0)
	print("PASS kelp: boat steered; harvested ",kelp.harvested)
	game.show_scene(2)
	await process_frame
	var flock: Node = game.active
	var old_center: Vector2 = flock.center
	var old_bird: Vector2 = flock.positions[0]
	flock.handle_touch(Vector2(465,900))
	for j in range(50):
		flock._process(1.0/60.0)
	assert(flock.swarm.instance_count == 680)
	assert(flock.center.distance_to(old_center)>10)
	assert(flock.positions[0].distance_to(old_bird)>1)
	print("PASS shorebirds: 680 live instances; flock responds to touch")
	quit()
