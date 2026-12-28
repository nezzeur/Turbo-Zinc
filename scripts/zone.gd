class_name Zone
extends RefCounted
## Zone de collision en forme de saucisse : un segment avec une épaisseur.

var debut: Vector2
var fin: Vector2
var rayon: float


func _init(p_debut: Vector2, p_fin: Vector2, p_rayon: float) -> void:
	debut = p_debut
	fin = p_fin
	rayon = p_rayon


## La même zone, déplacée et tournée comme l'objet qui la porte.
func placee(transformation: Transform2D) -> Zone:
	return Zone.new(transformation * debut, transformation * fin, rayon)


func touche(autre: Zone) -> bool:
	var points := Geometry2D.get_closest_points_between_segments(debut, fin, autre.debut, autre.fin)
	return points[0].distance_to(points[1]) < rayon + autre.rayon
