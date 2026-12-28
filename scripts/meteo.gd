class_name MeteoVisuelle
extends Node2D
## Pluie sur la ville, sable dans le désert.

const NOMBRE := 60
const TOUR := 700.0

var type := Univers.Meteo.AUCUNE:
	set(valeur):
		type = valeur
		visible = type != Univers.Meteo.AUCUNE
var vitesse := 0.0

# Chaque trait : place (x, y), longueur, rapidité.
var _traits: Array[Vector4] = []


func _ready() -> void:
	for i in NOMBRE:
		_traits.append(Vector4(randf() * TOUR, randf() * 270.0, randf_range(3.0, 7.0), randf_range(0.8, 1.2)))


func _process(delta: float) -> void:
	if not visible:
		return
	var chute := Vector2(-60.0 - vitesse * 0.6, 330.0)
	if type == Univers.Meteo.SABLE:
		chute = Vector2(-160.0 - vitesse, 12.0)
	for i in _traits.size():
		var un := _traits[i]
		un.x = fposmod(un.x + chute.x * un.w * delta, TOUR)
		un.y = fposmod(un.y + chute.y * un.w * delta, 270.0)
		_traits[i] = un
	queue_redraw()


func _draw() -> void:
	for un in _traits:
		var place := Vector2(un.x - 10.0, un.y).floor()
		if type == Univers.Meteo.PLUIE:
			draw_line(place, place + Vector2(-un.z * 0.4, un.z), Color(0.66, 0.77, 0.94, 0.35), 1.0)
		else:
			draw_rect(Rect2(place, Vector2(un.z, 1.0)), Color(1.0, 0.88, 0.63, 0.45))
