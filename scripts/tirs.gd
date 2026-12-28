class_name Tirs
extends Node2D
## Tire tout seul, fait avancer les balles et les réutilise.

const BALLE := preload("res://scenes/balle.tscn")

var reglages: Reglages
var balles: Array[Balle] = []

var _libres: Array[Balle] = []
var _attente := 0.0


## Renvoie vrai si une balle vient de partir.
func avancer(delta: float, tire: bool, bouche: Vector2, largeur: float) -> bool:
	for i in range(balles.size() - 1, -1, -1):
		balles[i].position.x += reglages.balle_vitesse * delta
		if balles[i].position.x > largeur + 12.0:
			retirer(i)
	_attente = maxf(_attente - delta, -delta)
	if not tire or _attente > 0.0:
		return false
	_attente += 1.0 / reglages.tirs_par_seconde
	var balle: Balle = _libres.pop_back()
	if balle == null:
		balle = BALLE.instantiate()
		add_child(balle)
	balle.position = bouche
	balle.reset_physics_interpolation()
	balle.show()
	balles.append(balle)
	return true


func retirer(i: int) -> void:
	balles[i].hide()
	_libres.append(balles[i])
	balles.remove_at(i)
