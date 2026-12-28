class_name Affichage
extends Node2D
## Distance, record, pièces et bonus en cours, en haut à gauche.

const OR := Color(1, 0.82, 0.23)

@onready var distance: Label = $Distance
@onready var record: Label = $Record
@onready var pieces: Label = $Pieces
@onready var jauge_triple: Jauge = $Triple
@onready var jauge_aimant: Jauge = $Aimant


func montrer_distance(metres: int, ancien_record: int) -> void:
	distance.text = "%d M" % metres
	record.visible = ancien_record > 0
	if metres > ancien_record:
		record.text = "RECORD BATTU !"
		record.modulate = OR
	else:
		record.text = "RECORD %d M" % ancien_record


func montrer_pieces(nombre: int) -> void:
	pieces.text = str(nombre)


## Les jauges actives se rangent l'une sous l'autre.
func montrer_bonus(triple: float, aimant: float) -> void:
	jauge_triple.montrer(triple)
	jauge_aimant.montrer(aimant)
	jauge_aimant.position.y = jauge_triple.position.y + (24.0 if jauge_triple.visible else 0.0)
