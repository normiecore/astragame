extends Node2D
## The field is printed artwork; all birds on it belong to the live simulation.
const COUNT := 680
const PAPER := Color("#ffe6c4")
const INDIGO := Color("#2c416c")
const BIRD_TEXTURE := preload("res://assets/flock_bird.png")
const FLAT_TEXTURE := preload("res://assets/flock.png")
var swarm: MultiMesh
var center: Vector2 = Vector2(370, 620)
var goal: Vector2 = center
var ring: Vector2 = Vector2(405, 808)
var pulse: float = 0.0
var phase: float = 0.0
var elapsed: float = 0.0
var initialized := false
var radii: PackedFloat32Array
var angles: PackedFloat32Array
var offsets: PackedVector2Array
var sizes: PackedFloat32Array
var positions: PackedVector2Array

func _ready() -> void:
	var ground := Sprite2D.new()
	ground.texture = FLAT_TEXTURE
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	var random := RandomNumberGenerator.new()
	random.seed = 9057
	radii.resize(COUNT)
	angles.resize(COUNT)
	offsets.resize(COUNT)
	sizes.resize(COUNT)
	positions.resize(COUNT)
	for i in COUNT:
		var radius := 15.0 + pow(random.randf(), 0.95) * 318.0
		var arm := float(i % 2) * PI
		radii[i] = radius
		angles[i] = arm + radius * 0.016 + random.randfn(0.0, 0.17 + radius * 0.0009)
		offsets[i] = Vector2(random.randfn(0.0, 7.0), random.randfn(0.0, 7.0))
		sizes[i] = random.randf_range(0.68, 1.13)
		positions[i] = center + Vector2(cos(angles[i]), sin(angles[i])) * radius
	swarm = MultiMesh.new()
	swarm.transform_format = MultiMesh.TRANSFORM_2D
	var stamp := QuadMesh.new()
	stamp.size = Vector2(10.5, 8.4)
	swarm.mesh = stamp
	swarm.instance_count = COUNT
	var flocks := MultiMeshInstance2D.new()
	flocks.multimesh = swarm
	flocks.texture = BIRD_TEXTURE
	add_child(flocks)
	initialized = true
	_update_birds(1.0)
	queue_redraw()

func handle_touch(pos: Vector2) -> void:
	if pos.y > 1310:
		return
	ring = pos.clamp(Vector2(68, 95), Vector2(652, 1235))
	goal = ring.clamp(Vector2(230, 370), Vector2(490, 1060))
	pulse = 1.0
	queue_redraw()

func handle_drag(pos: Vector2) -> void:
	handle_touch(pos)

func _process(delta: float) -> void:
	if not initialized:
		return
	elapsed += delta
	phase += delta * 0.115
	center = center.lerp(goal, minf(1.0, delta * 0.75))
	pulse = maxf(0.0, pulse - delta * 0.22)
	_update_birds(delta)
	queue_redraw()

func _update_birds(delta: float) -> void:
	for i in COUNT:
		var radius: float = radii[i]
		var theta: float = angles[i] + phase + 0.17 * sin(elapsed * 0.85 + radius * 0.017)
		var r: Vector2 = Vector2(cos(theta) * radius, sin(theta) * radius * 1.12)
		var flutter := Vector2(sin(elapsed * 2.7 + i * 0.87), cos(elapsed * 2.2 + i * 1.44)) * 2.0
		var desired: Vector2 = center + r + offsets[i] + flutter
		# A local influence field deforms nearby arms, then birds ease into the flow.
		var to_ring := ring - desired
		var strength := pulse * maxf(0.0, 1.0 - to_ring.length() / 230.0)
		desired += to_ring * strength * 0.32
		var previous := positions[i]
		positions[i] = previous.lerp(desired, minf(1.0, delta * 3.1))
		var heading := theta + PI * 0.38
		var velocity := positions[i] - previous
		if velocity.length_squared() > 2.0:
			heading = velocity.angle()
		var scale_x := sizes[i] * (0.77 + 0.23 * sin(elapsed * 7.0 + i))
		var stamp := Transform2D(heading, Vector2(sizes[i], scale_x), 0.0, positions[i])
		swarm.set_instance_transform_2d(i, stamp)

func _draw() -> void:
	var radius := 90.0 + pulse * 13.0
	draw_circle(ring, radius, Color(0.16, 0.24, 0.4, 0.09 + 0.09 * pulse))
	draw_arc(ring, radius, 0.0, TAU, 96, PAPER, 2.2, true)
	var tick := Vector2(0.8, -0.6) * radius
	draw_circle(ring + tick, 5.0, PAPER)
	var direction := (goal - ring).normalized()
	if direction.length_squared() < 0.01:
		direction = Vector2(-0.5,-0.8).normalized()
	for j in range(3):
		var b := ring + direction * (10.0 + j * 19.5)
		var a := b - direction * 12.0
		draw_line(a, b, PAPER, 1.9, true)
		draw_polyline(PackedVector2Array([b - direction.rotated(0.55)*8.0, b, b-direction.rotated(-0.55)*8.0]), PAPER, 1.9, true)
	# Small feather icon on influence circle, handcrafted pale ink.
	var p := ring + Vector2(radius * 0.72, radius * 0.69)
	var shape := PackedVector2Array([p + Vector2(-12,14),p + Vector2(-7,-5),p + Vector2(14,-14),p + Vector2(10,3)])
	draw_colored_polygon(shape, PAPER)
	draw_line(p + Vector2(-13,15),p + Vector2(13,-13),INDIGO,1.1,true)
