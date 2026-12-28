class_name Jauge
extends Node2D
## Temps restant d'un bonus : l'icône et une barre qui se vide.

const LARGEUR := 34.0

@export var couleur := Color.WHITE

var _reste := 0.0


## part va de 1 (plein) à 0 (fini, la jauge disparaît).
func montrer(part: float) -> void:
	visible = part > 0.0
	var reste := ceilf(LARGEUR * part)
	if reste != _reste:
		_reste = reste
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(25, 8, LARGEUR + 2.0, 6), Color("241a30"))
	draw_rect(Rect2(26, 9, _reste, 4), couleur)
	draw_rect(Rect2(26, 9, _reste, 1), couleur.lightened(0.5))
