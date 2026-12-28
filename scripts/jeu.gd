extends Node2D
## Fait avancer la partie : défilement, obstacles, tirs, collisions, puis écran de fin.

enum Etat { VOL, CHOC, FIN }

const HAUTEUR := 270.0

@export var reglages: Reglages

var etat := Etat.VOL
var vitesse := 0.0
var distance := 0.0

var _vitesse_choc := 0.0
var _pause := 0.0
var _temps_choc := 0.0
var _marge_haut := 0.0
var _secousse := 0.0
var _temps_secousse := 0.0

@onready var decor: Decor = $Decor
@onready var apparition: Apparition = $Apparition
@onready var joueur: Joueur = $Joueur
@onready var tirs: Tirs = $Tirs
@onready var explosions: Explosions = $Explosions
@onready var compteur: Label = $Compteur
@onready var fin: Fin = $Fin


func _ready() -> void:
	vitesse = reglages.defilement_depart
	joueur.reglages = reglages
	tirs.reglages = reglages
	apparition.commencer(reglages)
	fin.rejouer.connect(_rejouer)
	get_viewport().size_changed.connect(_centrer)
	_centrer()


func _physics_process(delta: float) -> void:
	_trembler(delta)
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
	explosions.avancer(delta, vitesse * delta)
	if tirs.avancer(delta, etat == Etat.VOL, joueur.bouche(), largeur):
		joueur.eclair.briller()
	_toucher_cibles()

	match etat:
		Etat.VOL:
			compteur.text = "%d M" % metres()
			var obstacle := apparition.obstacle_touche(joueur.zones())
			if obstacle != null:
				_choc(obstacle)
		Etat.CHOC:
			_temps_choc += delta
			if _temps_choc >= reglages.choc_duree:
				etat = Etat.FIN
				compteur.hide()
				fin.afficher(compteur.text)


func metres() -> float:
	return distance / reglages.pixels_par_metre


## Les balles blessent les ennemis. Les missiles sont blindés : les balles ricochent.
func _toucher_cibles() -> void:
	for i in range(tirs.balles.size() - 1, -1, -1):
		var balle := tirs.balles[i]
		var zone := balle.zone()
		for ennemi in apparition.ennemis:
			if zone.touche(ennemi.cible()):
				explosions.creer(balle.position, 0.3)
				tirs.retirer(i)
				if ennemi.blesser():
					_abattre(ennemi)
				break
		if i >= tirs.balles.size() or tirs.balles[i] != balle:
			continue
		for missile in apparition.missiles:
			if not missile.en_alerte and zone.touche(missile.zone()):
				explosions.creer(balle.position, 0.2)
				tirs.retirer(i)
				break


func _abattre(ennemi: Ennemi) -> void:
	explosions.creer(ennemi.position)
	apparition.retirer(ennemi)
	_pause = reglages.ennemi_pause
	_secouer(reglages.secousse_ennemi)


func _choc(obstacle: Node2D) -> void:
	etat = Etat.CHOC
	_vitesse_choc = vitesse
	_pause = reglages.choc_pause
	joueur.casser()
	explosions.creer(joueur.position + Vector2(10, 0), 1.3)
	_secouer(reglages.secousse_choc)
	if not obstacle is Arc:
		apparition.retirer(obstacle)


func _secouer(force: float) -> void:
	# Une petite secousse ne coupe pas une grosse déjà en cours.
	if force >= _secousse * _temps_secousse / reglages.secousse_duree:
		_secousse = force
		_temps_secousse = reglages.secousse_duree


func _trembler(delta: float) -> void:
	if _temps_secousse <= 0.0:
		return
	_temps_secousse = maxf(_temps_secousse - delta, 0.0)
	var force := minf(_secousse, Decor.MARGE) * _temps_secousse / reglages.secousse_duree
	position = Vector2(randf_range(-force, force), _marge_haut + randf_range(-force, force)).round()


func _rejouer() -> void:
	get_tree().reload_current_scene()


## Sur un écran plus haut que 16:9 (tablette), le jeu reste centré entre deux bandes noires.
func _centrer() -> void:
	_marge_haut = floorf((get_viewport_rect().size.y - HAUTEUR) / 2.0)
	position = Vector2(0.0, _marge_haut)
	reset_physics_interpolation()
