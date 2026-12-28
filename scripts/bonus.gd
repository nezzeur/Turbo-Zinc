class_name Bonus
extends Sprite2D
## Une bulle qui flotte et donne un pouvoir.

enum Type { TRIPLE, AIMANT, BOUCLIER }

const IMAGES: Array[Texture2D] = [
	preload("res://sprites/bonus_triple.png"),
	preload("res://sprites/bonus_aimant.png"),
	preload("res://sprites/bonus_bouclier.png"),
]
const FLOTTEMENT := 6.0
const RAYON := 12.0

var type := Type.TRIPLE

var _hauteur := 0.0
var _temps := 0.0


func placer(p_type: Type, centre: Vector2) -> void:
	type = p_type
	texture = IMAGES[type]
	position = centre
	_hauteur = centre.y
	_temps = 0.0
	reset_physics_interpolation()
	show()


func avancer(delta: float, recul: float) -> void:
	_temps += delta
	position = Vector2(position.x - recul, _hauteur + sin(_temps * 4.0) * FLOTTEMENT)


func zone() -> Zone:
	return Zone.new(position, position, RAYON)
