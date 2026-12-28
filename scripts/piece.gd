class_name Piece
extends Sprite2D
## Une pièce. Elle tourne sur elle-même, et l'aimant peut l'attirer.

const IMAGES: Array[Texture2D] = [
	preload("res://sprites/piece_0.png"),
	preload("res://sprites/piece_1.png"),
	preload("res://sprites/piece_2.png"),
	preload("res://sprites/piece_1.png"),
]
const IMAGES_PAR_SECONDE := 9.0
const VITESSE_AIMANT := 480.0
const RAYON := 9.0

var attiree := false

var _temps := 0.0


func placer(centre: Vector2) -> void:
	position = centre
	attiree = false
	# Décalage selon la place, pour une vague de reflets dans les groupes.
	_temps = fposmod(-centre.x / 26.0, IMAGES.size())
	reset_physics_interpolation()
	show()


func avancer(delta: float, recul: float, avion: Vector2) -> void:
	_temps += delta * IMAGES_PAR_SECONDE
	texture = IMAGES[int(_temps) % IMAGES.size()]
	if attiree:
		position = position.move_toward(avion, VITESSE_AIMANT * delta)
	else:
		position.x -= recul


func zone() -> Zone:
	return Zone.new(position, position, RAYON)
