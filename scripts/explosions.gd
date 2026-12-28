class_name Explosions
extends Node2D
## Crée les explosions et les réutilise.

const EXPLOSION := preload("res://scenes/explosion.tscn")

var _actives: Array[Explosion] = []
var _libres: Array[Explosion] = []


func creer(centre: Vector2, taille := 1.0) -> void:
	var explosion: Explosion = _libres.pop_back()
	if explosion == null:
		explosion = EXPLOSION.instantiate()
		add_child(explosion)
	explosion.placer(centre, taille)
	_actives.append(explosion)


func avancer(delta: float, recul: float) -> void:
	for i in range(_actives.size() - 1, -1, -1):
		if not _actives[i].avancer(delta, recul):
			_actives[i].hide()
			_libres.append(_actives[i])
			_actives.remove_at(i)
