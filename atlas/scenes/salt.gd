extends Node2D

# The picture is generated geometry and ink, not a flattened concept image.
# Each radial bed is selectable; a sluice releases an animated sheet of water.
const C := Vector2(175.0, 650.0)
const TAU_F := 6.283185307179586
const INK := Color("#17346d")
const PAPER := Color("#fff0d0")
var beds: Array = []
var fill: Array[float] = []
var opening: Array[bool] = []
var selected: int = 0
var clock: float = 0.0
var art: Texture2D

func _ready() -> void:
	art = load("res://assets/salt.png")
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/salt.json"))
	if raw is Array:
		beds = raw
	for _bed in beds:
		fill.append(0.0)
		opening.append(false)
	if not beds.is_empty():
		opening[0] = true
		fill[0] = 0.27
	queue_redraw()

func _process(dt: float) -> void:
	clock += dt
	for i in range(fill.size()):
		var goal: float = 1.0 if opening[i] else 0.0
		fill[i] = move_toward(fill[i], goal, dt * 0.17)
	queue_redraw()

func _radial(a: float, r: float) -> Vector2:
	var rad: float = r + 12.0 * sin(3.0*a+0.85) + 8.0 * sin(5.0*a+0.15)
	return C + Vector2(cos(a), sin(a)*0.965) * rad

func _arc(start: float, stop: float, rad: float, steps: int = 36) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in range(steps+1):
		pts.append(_radial(lerpf(start,stop,float(i)/float(steps)),rad))
	return pts

func _bed_polygon(start: float, stop: float, outer: float) -> PackedVector2Array:
	var poly := _arc(start,stop,outer)
	var inner := _arc(stop,start,150.0)
	poly.append_array(inner)
	return poly

func _draw() -> void:
	if art:
		draw_texture_rect(art,Rect2(0,0,720,1440),false)
	if beds.is_empty():
		return
	for i in range(beds.size()):
		var b: Dictionary = beds[i]
		var a0: float = float(b["a"])+0.025
		var a1: float = float(b["b"])-0.025
		var radius: float = lerpf(150.0,272.0,fill[i])
		if fill[i] > 0.006:
			draw_colored_polygon(_bed_polygon(a0,a1,radius),Color(0.10,0.27,0.53,0.42))
			# Moving broken ink strokes track the advancing waterline.
			for k in range(5):
				var rr: float = radius-4.0-10.0*float(k)-fmod(clock*8.0,10.0)
				if rr > 153.0:
					var first: float = a0+0.035+0.015*sin(clock+float(k))
					var last: float = a1-0.04
					if last > first:
						draw_polyline(_arc(first,last,rr,22),Color(0.98,0.94,0.77,0.61),1.35,true)
		if i == selected:
			var xy: Array = b["gate"]
			var pos := Vector2(float(xy[0]),float(xy[1]))
			var phase: float = 0.5+0.5*sin(clock*3.2)
			draw_arc(pos,24.0+phase*4.0,0.0,TAU_F,52,Color(1,0.98,0.89,0.92),2.0,true)
			draw_circle(pos+Vector2(18.0,-17.0),4.6,PAPER)
			# A small arrow just beyond the selected gate visualizes flow.
			var mid: float = (a0+a1)*0.5
			var start_pos := _radial(mid,163.0+phase*4.0)
			var end_pos := _radial(mid,193.0+phase*4.0)
			var direction := (end_pos-start_pos).normalized()
			var tip := direction.rotated(2.53)*10.0
			var tip_2 := direction.rotated(-2.53)*10.0
			if opening[i]:
				draw_line(start_pos,end_pos,PAPER,2.5,true)
				draw_polyline(PackedVector2Array([end_pos+tip,end_pos,end_pos+tip_2]),PAPER,2.5,true)
	# Tiny status badge, quiet and functional; no modal layer.
	var count: int = 0
	for active in opening:
		if active:
			count += 1
	var font: Font = ThemeDB.fallback_font
	var status: String = "SLUICES  /  %02d OPEN" % count
	draw_style_box(_paper_badge(),Rect2(22,25,210,36))
	draw_string(font,Vector2(34,49),status,HORIZONTAL_ALIGNMENT_LEFT,-1,14,INK)

func _paper_badge() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(1.0,0.92,0.76,0.94)
	style.corner_radius_bottom_left = 15
	style.corner_radius_bottom_right = 15
	style.corner_radius_top_left = 15
	style.corner_radius_top_right = 15
	return style

func handle_touch(pos: Vector2) -> void:
	if beds.is_empty():
		return
	var best: int = -1
	var dist: float = 99999.0
	for i in range(beds.size()):
		var xy: Array = beds[i]["gate"]
		var d: float = pos.distance_to(Vector2(float(xy[0]),float(xy[1])))
		if d < dist:
			best = i
			dist = d
	# Tap anywhere within a radial bed, or its adjacent gate.
	var stretch := Vector2(pos.x-C.x,(pos.y-C.y)/0.965)
	if dist > 43.0 and stretch.length() <= 285.0 and stretch.length() >= 125.0:
		var angle: float = fposmod(stretch.angle(),TAU_F)
		for i in range(beds.size()):
			var lo: float = float(beds[i]["a"])
			var hi: float = float(beds[i]["b"])
			var adjusted: float = angle + TAU_F if angle < lo and hi > TAU_F else angle
			if adjusted >= lo and adjusted <= hi:
				best = i
				dist = 0.0
				break
	if best >= 0 and dist <= 70.0:
		selected = best
		opening[best] = not opening[best]
		queue_redraw()

func handle_drag(_pos: Vector2) -> void:
	pass
