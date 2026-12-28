extends Node2D
## Bulle du bouclier autour de l'avion, dessinée pixel par pixel.

const RAYONS := Vector2(47, 35)
const COULEUR := Color("7fe0ff")

var _temps := 0.0


func _process(delta: float) -> void:
	_temps += delta
	modulate.a = 0.8 + 0.2 * sin(_temps * 6.0)


func _draw() -> void:
	var avant := 0.0
	for y in range(-int(RAYONS.y), int(RAYONS.y) + 1):
		var demi := roundf(RAYONS.x * sqrt(maxf(0.0, 1.0 - pow(y / RAYONS.y, 2.0))))
		var apres := 0.0
		if absi(y + 1) <= RAYONS.y:
			apres = roundf(RAYONS.x * sqrt(maxf(0.0, 1.0 - pow((y + 1) / RAYONS.y, 2.0))))
		draw_rect(Rect2(-demi, y, demi * 2.0, 1.0), Color(COULEUR, 0.13))
		# Le bord couvre l'écart avec la ligne voisine, pour un contour sans trou.
		var bord := maxf(1.0, demi - minf(avant, apres)) + 1.0
		draw_rect(Rect2(-demi, y, bord, 1.0), COULEUR)
		draw_rect(Rect2(demi - bord, y, bord, 1.0), Color(COULEUR, 0.7))
		avant = demi
	# Reflet en haut à gauche.
	draw_rect(Rect2(-32, -20, 3, 2), Color.WHITE)
	draw_rect(Rect2(-28, -23, 6, 2), Color.WHITE)
