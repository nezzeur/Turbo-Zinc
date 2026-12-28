class_name Obus
extends Sprite2D
## Tir de boss. Il peut d'abord rejoindre une hauteur, pour former un rideau.

const VITESSE_RANG := 260.0

var _vitesse := Vector2.ZERO
var _rang := NAN


func placer(centre: Vector2, vitesse: Vector2, rang := NAN) -> void:
	position = centre
	_vitesse = vitesse
	_rang = rang
	reset_physics_interpolation()
	show()


func avancer(delta: float) -> void:
	position += _vitesse * delta
	if not is_nan(_rang):
		position.y = move_toward(position.y, _rang, VITESSE_RANG * delta)


func sorti() -> bool:
	return position.x < -10.0 or position.y < -20.0 or position.y > 290.0


func zone() -> Zone:
	return Zone.new(position, position, 3.5)
