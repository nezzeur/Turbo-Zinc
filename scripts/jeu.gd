extends Node2D
## Fait avancer la partie : défilement, obstacles, collisions, puis écran de fin.

enum Etat { VOL, CHOC, FIN }

const HAUTEUR := 270.0

@export var reglages: Reglages

var etat := Etat.VOL
var vitesse := 0.0
var distance := 0.0

var _vitesse_choc := 0.0
var _pause := 0.0
var _temps_choc := 0.0

@onready var decor: Decor = $Decor
@onready var apparition: Apparition = $Apparition
@onready var joueur: Joueur = $Joueur
@onready var compteur: Label = $Compteur
@onready var fin: Fin = $Fin


func _ready() -> void:
	vitesse = reglages.defilement_depart
	joueur.reglages = reglages
	apparition.commencer(reglages)
	fin.rejouer.connect(_rejouer)
	get_viewport().size_changed.connect(_centrer)
	_centrer()


func _physics_process(delta: float) -> void:
	if _pause > 0.0:
		_pause -= delta
		decor.avancer(distance)
		return
	var largeur := get_viewport_rect().size.x
	if etat == Etat.VOL:
		vitesse = move_toward(vitesse, reglages.defilement_max, reglages.defilement_acceleration * delta)
		apparition.avancer(delta, vitesse, metres(), joueur.position, largeur)
	else:
		vitesse = move_toward(vitesse, 0.0, _vitesse_choc / reglages.choc_duree * delta)
		apparition.terminer(delta, vitesse, joueur.position, largeur)
	distance += vitesse * delta
	decor.avancer(distance)
	joueur.avancer(delta, vitesse)

	match etat:
		Etat.VOL:
			compteur.text = "%d M" % metres()
			if apparition.touche(joueur.zones()):
				_choc()
		Etat.CHOC:
			_temps_choc += delta
			if _temps_choc >= reglages.choc_duree:
				etat = Etat.FIN
				compteur.hide()
				fin.afficher(compteur.text)


func metres() -> float:
	return distance / reglages.pixels_par_metre


func _choc() -> void:
	etat = Etat.CHOC
	_vitesse_choc = vitesse
	_pause = reglages.choc_pause
	joueur.casser()


func _rejouer() -> void:
	get_tree().reload_current_scene()


## Sur un écran plus haut que 16:9 (tablette), le jeu reste centré entre deux bandes noires.
func _centrer() -> void:
	position.y = floorf((get_viewport_rect().size.y - HAUTEUR) / 2.0)
	reset_physics_interpolation()
