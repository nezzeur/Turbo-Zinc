class_name VieBoss
extends Node2D
## Barre de vie du boss, centrée en haut de l'écran.

const LARGEUR := 160.0

var _reste := 0.0


## part va de 1 (plein) à 0 (vaincu ou absent, la barre disparaît).
func montrer(part: float) -> void:
	visible = part > 0.0
	var reste := ceilf(LARGEUR * part)
	if reste != _reste:
		_reste = reste
		queue_redraw()


func _draw() -> void:
	var gauche := -LARGEUR / 2.0
	draw_rect(Rect2(gauche - 2.0, -2, LARGEUR + 4.0, 11), Color("241a30"))
	draw_rect(Rect2(gauche, 0, LARGEUR, 7), Color("5a2030"))
	draw_rect(Rect2(gauche, 0, _reste, 7), Color("ff4438"))
	draw_rect(Rect2(gauche, 0, _reste, 2), Color("ff9a7a"))
