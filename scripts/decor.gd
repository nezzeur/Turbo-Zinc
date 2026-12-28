class_name Decor
extends Node2D
## Décor sans fin : l'image, puis son miroir, puis l'image...

## Ce qui dépasse de l'écran, pour ne pas voir de trou quand il tremble.
const MARGE := 10.0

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
	var numero := floori((distance - MARGE) / taille.x)
	var x := numero * taille.x - distance
	while x < largeur_ecran + MARGE:
		var source := Rect2(Vector2.ZERO, taille)
		if posmod(numero, 2) == 1:
			source.size.x = -taille.x  # largeur négative = image retournée
		draw_texture_rect_region(image, Rect2(Vector2(x, 0.0), taille), source)
		# La première et la dernière ligne sont étirées dans la marge.
		source.size.y = 1.0
		draw_texture_rect_region(image, Rect2(x, -MARGE, taille.x, MARGE), source)
		source.position.y = taille.y - 1.0
		draw_texture_rect_region(image, Rect2(x, taille.y, taille.x, MARGE), source)
		numero += 1
		x += taille.x
