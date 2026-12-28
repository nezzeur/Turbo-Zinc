extends Node2D
## Fait avancer la partie : vitesse du défilement et distance parcourue.

const HAUTEUR := 270.0

@export var reglages: Reglages

var vitesse := 0.0
var distance := 0.0

@onready var decor: Decor = $Decor
@onready var joueur: Joueur = $Joueur


func _ready() -> void:
	vitesse = reglages.defilement_depart
	joueur.reglages = reglages
	get_viewport().size_changed.connect(_centrer)
	_centrer()


func _physics_process(delta: float) -> void:
	vitesse = move_toward(vitesse, reglages.defilement_max, reglages.defilement_acceleration * delta)
	distance += vitesse * delta
	decor.avancer(distance)
	joueur.vitesse_defilement = vitesse


## Sur un écran plus haut que 16:9 (tablette), le jeu reste centré entre deux bandes noires.
func _centrer() -> void:
	position.y = floorf((get_viewport_rect().size.y - HAUTEUR) / 2.0)
	reset_physics_interpolation()
