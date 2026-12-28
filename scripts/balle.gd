class_name Balle
extends Node2D
## Une balle. Sa position est celle de sa pointe.

var vitesse := Vector2.ZERO


func zone() -> Zone:
	return Zone.new(Vector2(-10, 0), Vector2.ZERO, 1.5).placee(transform)


func _draw() -> void:
	draw_rect(Rect2(-10, -1, 10, 3), Color("ff8a1e"))
	draw_rect(Rect2(-9, 0, 10, 1), Color("fff7c2"))
