class_name Eclair
extends Node2D
## Éclair au bout du canon, visible un court instant à chaque tir.

const DUREE := 0.05

var _temps := 0.0


func briller() -> void:
	_temps = DUREE
	rotation = randf_range(-0.5, 0.5)
	show()


func _process(delta: float) -> void:
	_temps -= delta
	if _temps <= 0.0:
		hide()


func _draw() -> void:
	for i in 6:
		var bout := Vector2.from_angle(TAU * i / 6.0) * (7.0 if i % 3 == 0 else 5.0)
		draw_line(Vector2.ZERO, bout, Color("ffcf3a"), 2.0)
	draw_rect(Rect2(-2, -2, 4, 4), Color("fffbe0"))
