extends Node2D
## Panneau d'alerte « ! » dessiné pixel par pixel.


func _draw() -> void:
	for y in 18:
		var demi := floorf(y * 0.55) + 2.0
		draw_rect(Rect2(-demi - 1.0, y - 10.0, demi * 2.0 + 2.0, 1.0), Color("2a0d18"))
	draw_rect(Rect2(-12, 7, 24, 2), Color("2a0d18"))
	for y in 16:
		var demi := floorf(y * 0.55) + 1.0
		draw_rect(Rect2(-demi, y - 8.0, demi * 2.0, 1.0), Color("ff4438") if y < 12 else Color("d42a30"))
	draw_rect(Rect2(-1, -4, 2, 6), Color("fff3a8"))
	draw_rect(Rect2(-1, 4, 2, 2), Color("fff3a8"))
