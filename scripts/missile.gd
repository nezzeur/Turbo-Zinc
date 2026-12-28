class_name Missile
extends Node2D
## Missile : une alerte suit l'avion au bord de l'écran, se fige, puis le missile part tout droit.

const MARGE_ALERTE := 16.0
const LARGEUR := 31.0

var reglages: Reglages
## Vrai pendant l'alerte, tant que le missile n'est pas parti.
var en_alerte := false

var _temps := 0.0

@onready var alerte: Node2D = $Alerte
@onready var corps: Node2D = $Corps


func placer(p_reglages: Reglages, hauteur: float, largeur_ecran: float) -> void:
	reglages = p_reglages
	en_alerte = true
	_temps = reglages.missile_alerte
	position = Vector2(largeur_ecran - MARGE_ALERTE, hauteur)
	alerte.show()
	corps.hide()
	reset_physics_interpolation()
	show()


func avancer(delta: float, recul: float, hauteur_avion: float, largeur_ecran: float) -> void:
	if not en_alerte:
		position.x -= recul + reglages.missile_vitesse * delta
		return
	_temps -= delta
	var verrouille := _temps <= reglages.missile_verrouillage
	if not verrouille:
		position.y = lerpf(position.y, hauteur_avion, 1.0 - exp(-reglages.missile_suivi * delta))
	# L'alerte clignote, et de plus en plus vite une fois le missile verrouillé.
	alerte.visible = fmod(_temps, 0.1 if verrouille else 0.3) > (0.04 if verrouille else 0.08)
	if _temps <= 0.0:
		en_alerte = false
		position.x = largeur_ecran + LARGEUR
		alerte.hide()
		corps.show()
		reset_physics_interpolation()


func zone() -> Zone:
	return Zone.new(Vector2(-11, 0), Vector2(9, 0), 4.0).placee(transform)
