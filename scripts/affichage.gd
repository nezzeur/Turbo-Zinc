class_name Affichage
extends Node2D
## Distance, record, pièces et bonus en haut à gauche, annonces et vie du boss au milieu.

const OR := Color(1, 0.82, 0.23)
const DUREE_ANNONCE := 2.4

var _temps_annonce := 0.0

@onready var distance: Label = $Distance
@onready var record: Label = $Record
@onready var pieces: Label = $Pieces
@onready var jauge_triple: Jauge = $Triple
@onready var jauge_aimant: Jauge = $Aimant
@onready var annonce: Label = $Annonce
@onready var vie_boss: VieBoss = $VieBoss


func _process(delta: float) -> void:
	_temps_annonce = maxf(_temps_annonce - delta, 0.0)
	annonce.modulate.a = minf(_temps_annonce * 2.0, 1.0)
	annonce.size.x = get_viewport_rect().size.x
	vie_boss.position.x = floorf(get_viewport_rect().size.x / 2.0)


func annoncer(texte: String) -> void:
	annonce.text = texte
	_temps_annonce = DUREE_ANNONCE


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
