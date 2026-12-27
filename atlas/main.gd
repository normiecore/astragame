extends Node2D
const PATHS := ["res://scenes/salt.gd", "res://scenes/kelp.gd", "res://scenes/flock.gd"]
const TITLES := ["01 / SALTWORKS", "06 / KELP LINES", "09 / SHOREBIRDS"]
const HELP := ["Tap a sluice · watch the basin fill", "Tap or drag to steer · harvest the lines", "Tap or drag · guide the flock"]
const PAPER := Color("#fff5d6")
const INK := Color("#172c67")
const ACCENT := Color("#ed583d")
var active: Node2D
var mode_index: int = 0
var tabs: Array[Button] = []
var title: Label
var subtitle: Label
var mouse_down := false

func _ready() -> void:
	build_ui()
	show_scene(0)

func label_style(label: Label, size: int) -> void:
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color", INK)

func build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var bar := PanelContainer.new()
	bar.position = Vector2(20,1309)
	bar.size = Vector2(680,111)
	var panel := StyleBoxFlat.new()
	panel.bg_color = PAPER
	panel.border_color = INK
	panel.set_border_width_all(2)
	panel.set_corner_radius_all(23)
	panel.content_margin_left = 14
	panel.content_margin_right = 14
	panel.content_margin_top = 8
	panel.content_margin_bottom = 8
	bar.add_theme_stylebox_override("panel",panel)
	layer.add_child(bar)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation",7)
	bar.add_child(col)
	var head := HBoxContainer.new()
	col.add_child(head)
	title = Label.new()
	label_style(title,17)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	subtitle = Label.new()
	label_style(subtitle,14)
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	head.add_child(subtitle)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",7)
	col.add_child(row)
	for i in range(3):
		var button := Button.new()
		button.text = ["Saltworks","Kelp lines","Shorebirds"][i]
		button.custom_minimum_size = Vector2(0,53)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.add_theme_font_size_override("font_size",18)
		button.pressed.connect(show_scene.bind(i))
		row.add_child(button)
		tabs.append(button)

func button_style(active_button: bool) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = INK if active_button else PAPER
	s.border_color = INK
	s.set_border_width_all(2)
	s.set_corner_radius_all(13)
	return s

func show_scene(index: int) -> void:
	if index < 0 or index >= PATHS.size():
		return
	mode_index = index
	if is_instance_valid(active):
		remove_child(active)
		active.queue_free()
	var scene_script: Script = load(PATHS[index])
	if scene_script == null:
		push_error("Missing scene " + PATHS[index])
		return
	active = Node2D.new()
	active.set_script(scene_script)
	add_child(active)
	title.text = TITLES[index]
	subtitle.text = HELP[index]
	for i in range(tabs.size()):
		var b := tabs[i]
		b.add_theme_stylebox_override("normal",button_style(i==index))
		b.add_theme_stylebox_override("hover",button_style(i==index))
		b.add_theme_stylebox_override("pressed",button_style(true))
		b.add_theme_color_override("font_color",PAPER if i==index else INK)
		b.add_theme_color_override("font_hover_color",PAPER if i==index else INK)
		b.add_theme_color_override("font_pressed_color",PAPER)
		b.release_focus()

func _unhandled_input(event: InputEvent) -> void:
	if not is_instance_valid(active):
		return
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		mouse_down=event.pressed
		if mouse_down and event.position.y<1309:
			active.call("handle_touch",event.position)
	elif event is InputEventMouseMotion and mouse_down and event.position.y<1309:
		active.call("handle_drag",event.position)
	elif event is InputEventScreenTouch and event.pressed and event.position.y<1309:
		active.call("handle_touch",event.position)
	elif event is InputEventScreenDrag and event.position.y<1309:
		active.call("handle_drag",event.position)
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_1,KEY_2,KEY_3]:
			show_scene(event.keycode-KEY_1)
