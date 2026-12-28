class_name Decor
extends Node2D
## Décor sans fin : l'image, puis son miroir, puis l'image...

@export var image: Texture2D

var _avant := 0.0
var _maintenant := 0.0


func avancer(distance: float) -> void:
	_avant = _maintenant
	_maintenant = distance


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	# Position entre deux pas de physique, pour un défilement fluide sur tous les écrans.
	var distance := lerpf(_avant, _maintenant, Engine.get_physics_interpolation_fraction())
	var taille := image.get_size()
	var largeur_ecran := get_viewport_rect().size.x
	var numero := floori(distance / taille.x)
	var x := numero * taille.x - distance
	while x < largeur_ecran:
		var source := Rect2(Vector2.ZERO, taille)
		if posmod(numero, 2) == 1:
			source.size.x = -taille.x  # largeur négative = image retournée
		draw_texture_rect_region(image, Rect2(Vector2(x, 0.0), taille), source)
		numero += 1
		x += taille.x
