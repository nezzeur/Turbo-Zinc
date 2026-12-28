extends Node2D
## Hélice vue de côté : un trait qui change de hauteur très vite.

const HAUTEURS: Array[int] = [13, 9, 4, 9]
const IMAGES_PAR_SECONDE := 24.0

var _temps := 0.0


func _process(delta: float) -> void:
	var avant := int(_temps)
	_temps = fmod(_temps + delta * IMAGES_PAR_SECONDE, HAUTEURS.size())
	if int(_temps) != avant:
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(-1, -13, 1, 27), Color(1, 1, 1, 0.25))
	var demi := HAUTEURS[int(_temps)]
	draw_rect(Rect2(-1, -demi, 1, demi * 2 + 1), Color("e8edf0"))
