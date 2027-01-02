class_name Dial
extends Control
## The sun or the moon beside the clock, with a ring that runs out as the day or the night does. A cloud drifts in front of it while it storms.

var t := 0.0:
	set(v):
		t = v
		queue_redraw()

var sky := 0.0   ## how thick the clouds are
var wet := 0.0   ## how hard it rains

func _init() -> void:
	custom_minimum_size = Vector2(44, 44)
	size_flags_vertical = SIZE_SHRINK_CENTER
	mouse_filter = MOUSE_FILTER_IGNORE

func _draw() -> void:
	var c := size / 2
	var night := Hours.is_night(t)
	var gold := Color("ffd257")
	var pale := Color("cfe0ff")
	draw_circle(c, 20, Color("1b2c57") if night else Color("3f7fb8"))
	draw_arc(c, 20, 0, TAU, 40, Look.DEEP, 5, true)
	draw_arc(c, 20, -PI / 2, -PI / 2 + TAU * (1 - Hours.part(t)), 40, pale if night else gold, 3, true)
	if night:
		draw_circle(c, 10, pale)
		draw_circle(c + Vector2(5, -3), 8.5, Color("1b2c57"))
		for s in [Vector2(8, 5), Vector2(6, -9)]:
			draw_circle(c + s, 1.3, pale)
	else:
		draw_circle(c, 6.5, gold)
		for i in 8:
			var d := Vector2.from_angle(i * PI / 4)
			draw_line(c + d * 9, c + d * 12.5, gold, 2.2, true)
	if sky > 0:
		var grey := Color("8d9aae" if night else "e3e9f0", sky)
		var at := c + Vector2(lerpf(9, 0, sky), 1)
		for b in [[-6.5, 2, 5.0], [0, -2.5, 6.5], [6.5, 1.5, 5.0]]:
			draw_circle(at + Vector2(b[0], b[1]), b[2], grey)
		draw_rect(Rect2(at + Vector2(-6.5, 1), Vector2(13, 6)), grey)
		if wet > 0:
			for i in 3:
				var y := 9 + 5 * fposmod(t * 1.6 + i * 0.37, 1.0)
				draw_line(at + Vector2(-5 + 5 * i, y), at + Vector2(-6 + 5 * i, y + 3.5), Color("8fd0ff", wet), 1.8, true)
