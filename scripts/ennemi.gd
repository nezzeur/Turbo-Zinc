class_name Ennemi
extends Node2D
## Avion ennemi : il avance vers nous en faisant des vagues.

const DUREE_FLASH := 0.06

var vie := 1

var _reglages: Reglages
var _hauteur := 0.0
var _amplitude := 0.0
var _frequence := 0.0
var _phase := 0.0
var _flash := 0.0

@onready var image: Sprite2D = $Image


func placer(reglages: Reglages, centre: Vector2, amplitude: float, frequence: float, phase: float) -> void:
	_reglages = reglages
	vie = reglages.ennemi_vie
	_hauteur = centre.y
	_amplitude = amplitude
	_frequence = frequence
	_phase = phase
	_flash = 0.0
	image.modulate = Color.WHITE
	position = Vector2(centre.x, _hauteur + sin(_phase) * _amplitude)
	rotation = 0.0
	reset_physics_interpolation()
	show()


func avancer(delta: float, recul: float) -> void:
	_phase += _frequence * delta
	position.x -= recul + _reglages.ennemi_vitesse * delta
	position.y = _hauteur + sin(_phase) * _amplitude
	# Il pique du nez en descendant. Il regarde vers la gauche, donc l'angle est inversé.
	rotation = -cos(_phase) * _amplitude * 0.006
	_flash -= delta
	if _flash <= 0.0:
		image.modulate = Color.WHITE


## Renvoie vrai si l'ennemi est abattu.
func blesser(degats: int) -> bool:
	vie -= degats
	_flash = DUREE_FLASH
	image.modulate = Color(3, 3, 3)
	return vie <= 0


## Zone dangereuse pour l'avion, un peu plus petite que l'image.
func zone() -> Zone:
	return Zone.new(Vector2(-17, 3), Vector2(16, 0), 7.0).placee(transform)


## Zone que les balles touchent, plus généreuse.
func cible() -> Zone:
	return Zone.new(Vector2(-14, 0), Vector2(14, 0), 14.0).placee(transform)
