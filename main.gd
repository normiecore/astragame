extends Node3D
const SCENES = ["res://assets/01_porcelain.glb", "res://assets/02_woodblock.glb", "res://assets/03_nocturne.glb"]
const NAMES = ["PORCELAIN TIDE", "WOODBLOCK COAST", "LANTERN NOCTURNE"]
const NOTES = ["Glazed ceramics · sculpted silhouettes · soft tonal contrasts", "Graphic shapes · muted paper colours · vermilion accents", "Cool sea · warm amber windows · restrained lighting"]
const BGS = [Color("#b5c9c1"),Color("#d3c2a0"),Color("#18263d")]
var active: Node3D
var camera: Camera3D
var world_env: WorldEnvironment
var key: DirectionalLight3D
var fill: DirectionalLight3D
var title: Label
var note: Label
var index := 0
var yaw := 0.62
var height := 7.1
var dragging := false
var zoom_scale := 8.8

func _ready() -> void:
	world_env = WorldEnvironment.new()
	world_env.environment = Environment.new()
	world_env.environment.background_mode = Environment.BG_COLOR
	world_env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	add_child(world_env)
	key = DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-57,-35,0)
	key.shadow_enabled = true
	add_child(key)
	fill = DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-38,143,0)
	add_child(fill)
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.current = true
	add_child(camera)
	build_ui()
	show_style(0)

func build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var root := MarginContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("margin_left",20)
	root.add_theme_constant_override("margin_right",20)
	root.add_theme_constant_override("margin_top",20)
	root.add_theme_constant_override("margin_bottom",20)
	layer.add_child(root)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(box)
	title = Label.new()
	title.add_theme_font_size_override("font_size",30)
	title.add_theme_color_override("font_outline_color",Color("#17252b"))
	title.add_theme_constant_override("outline_size",6)
	box.add_child(title)
	note = Label.new()
	note.add_theme_font_size_override("font_size",15)
	note.add_theme_constant_override("outline_size",4)
	note.add_theme_color_override("font_outline_color",Color("#17252b"))
	box.add_child(note)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(spacer)
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation",10)
	box.add_child(buttons)
	for i in range(3):
		var button := Button.new()
		button.text = ["01  Porcelain","02  Woodblock","03  Nocturne"][i]
		button.custom_minimum_size = Vector2(145,48)
		button.pressed.connect(show_style.bind(i))
		buttons.add_child(button)
	var help := Label.new()
	help.text = "Drag to orbit · scroll to zoom · 1 / 2 / 3 to switch"
	help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	help.add_theme_constant_override("outline_size",4)
	help.add_theme_color_override("font_outline_color",Color("#17252b"))
	box.add_child(help)

func show_style(i: int) -> void:
	index = i
	if is_instance_valid(active):
		remove_child(active)
		active.queue_free()
	var res := load(SCENES[i]) as PackedScene
	if res == null:
		push_error("Missing art sample: " + SCENES[i])
		return
	active = res.instantiate() as Node3D
	add_child(active)
	title.text = NAMES[i]
	note.text = NOTES[i]
	var env := world_env.environment
	env.background_color = BGS[i]
	env.ambient_light_color = Color("#b9d9da") if i != 2 else Color("#6488a8")
	env.ambient_light_energy = 0.45 if i != 2 else 0.32
	key.light_color = Color("#ffe1bd") if i != 2 else Color("#91b6ff")
	key.light_energy = 1.3 if i != 2 else 0.65
	fill.light_color = Color("#c9e7ff") if i != 2 else Color("#ffb680")
	fill.light_energy = 0.40 if i != 2 else 0.55
	update_camera()

func update_camera() -> void:
	camera.position = Vector3(sin(yaw)*9.5,height,cos(yaw)*9.5)
	camera.look_at(Vector3(0,0.6,0),Vector3.UP)
	camera.size = zoom_scale

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom_scale = clampf(zoom_scale - 0.35,5,12)
			update_camera()
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom_scale = clampf(zoom_scale + 0.35,5,12)
			update_camera()
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.008
		update_camera()
	elif event is InputEventScreenDrag:
		yaw -= event.relative.x * 0.008
		update_camera()
	elif event is InputEventKey and event.pressed:
		if event.keycode in [KEY_1,KEY_2,KEY_3]:
			show_style(event.keycode-KEY_1)
