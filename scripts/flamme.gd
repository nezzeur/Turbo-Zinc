class_name Flamme
extends Node2D
## Flamme du réacteur, dessinée pixel par pixel. Plus longue quand l'avion monte.

const COULEURS: Array[Color] = [Color("ff5a1f"), Color("ffb52e"), Color("fff3a8")]
const IMAGES_PAR_SECONDE := 20.0

@export var pousse := false

var _longueur := 8.0
var _attente := 0.0


func _process(delta: float) -> void:
	_attente -= delta
	if _attente > 0.0:
		return
	_attente = 1.0 / IMAGES_PAR_SECONDE
	_longueur = randf_range(16.0, 22.0) if pousse else randf_range(6.0, 10.0)
	queue_redraw()


func _draw() -> void:
	# Trois couches, de la plus grande (orange) à la plus petite (presque blanche).
	for i in COULEURS.size():
		var longueur := _longueur * (1.0 - i * 0.28)
		var demi_hauteur := 3 - i
		for y in range(-demi_hauteur, demi_hauteur + 1):
			var largeur := roundf(longueur * (1.0 - absf(y) / (demi_hauteur + 1.0)))
			draw_rect(Rect2(-largeur, y, largeur, 1.0), COULEURS[i])
