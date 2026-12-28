extends Node2D
## Fait avancer la partie : défilement, obstacles, boss, tirs, pièces, bonus, collisions, puis écran de fin.

enum Etat { VOL, CHOC, FIN }

const HAUTEUR := 270.0

@export var reglages: Reglages

var etat := Etat.VOL
var vitesse := 0.0
var distance := 0.0
var pieces := 0
var triple := 0.0
var aimant := 0.0

var _vitesse_choc := 0.0
var _pause := 0.0
var _temps_choc := 0.0
var _marge_haut := 0.0
var _secousse := 0.0
var _pieces_encaissees := 0
var _ancien_record := 0
var _metres_finaux := 0
var _temps_secousse := 0.0

@onready var decor: Decor = $Decor
@onready var apparition: Apparition = $Apparition
@onready var joueur: Joueur = $Joueur
@onready var tirs: Tirs = $Tirs
@onready var explosions: Explosions = $Explosions
@onready var butin: Butin = $Butin
@onready var boss: Boss = $Boss
@onready var transition: Transition = $Transition
@onready var voyage: Voyage = $Voyage
@onready var meteo: MeteoVisuelle = $Meteo
@onready var affichage: Affichage = $Affichage
@onready var fin: Fin = $Fin


func _ready() -> void:
	vitesse = reglages.defilement_depart
	joueur.reglages = reglages
	tirs.reglages = reglages
	apparition.commencer(reglages)
	apparition.butin = butin
	butin.commencer(reglages)
	butin.piece_prise.connect(_prendre_piece)
	butin.bonus_pris.connect(_prendre_bonus)
	boss.preparer(reglages, apparition, explosions)
	voyage.univers_change.connect(_changer_univers)
	voyage.annonce.connect(affichage.annoncer)
	voyage.commencer(reglages, apparition, butin, boss, transition)
	_ancien_record = Sauvegarde.record
	affichage.montrer_distance(0, _ancien_record)
	affichage.montrer_pieces(0)
	affichage.montrer_bonus(0.0, 0.0)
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
		voyage.avancer(delta, metres(), largeur)
		apparition.avancer(delta, vitesse, metres(), joueur.position, largeur)
	else:
		vitesse = move_toward(vitesse, 0.0, _vitesse_choc / reglages.choc_duree * delta)
		apparition.terminer(delta, vitesse, joueur.position, largeur)
	distance += vitesse * delta
	meteo.vitesse = vitesse
	transition.avancer(delta)
	boss.avancer(delta, joueur.position, largeur, etat == Etat.VOL)
	decor.avancer(distance)
	joueur.avancer(delta, vitesse)
	explosions.avancer(delta, vitesse * delta)
	if tirs.avancer(delta, etat == Etat.VOL, triple > 0.0, joueur.bouche(), largeur):
		joueur.eclair.briller()
	_toucher_cibles()
	var zones: Array[Zone] = []
	if etat == Etat.VOL:
		zones = joueur.zones()
	butin.avancer(delta, vitesse * delta, joueur.position, zones, aimant > 0.0 and etat == Etat.VOL)

	match etat:
		Etat.VOL:
			triple = maxf(triple - delta, 0.0)
			aimant = maxf(aimant - delta, 0.0)
			affichage.montrer_distance(int(metres()), _ancien_record)
			affichage.vie_boss.montrer(float(boss.vie) / boss.vie_max if boss.present() else 0.0)
			affichage.montrer_bonus(triple / reglages.triple_duree, aimant / reglages.aimant_duree)
			var obstacle: Node2D = null
			if joueur.repit <= 0.0:
				obstacle = _obstacle_touche(zones)
			if obstacle != null and joueur.bouclier:
				_perdre_bouclier(obstacle)
			elif obstacle != null:
				_choc(obstacle)
		Etat.CHOC:
			_temps_choc += delta
			if _temps_choc >= reglages.choc_duree:
				etat = Etat.FIN
				affichage.hide()
				fin.afficher(_metres_finaux, _ancien_record, pieces, Sauvegarde.pieces)


func metres() -> float:
	return distance / reglages.pixels_par_metre


func _prendre_piece(place: Vector2) -> void:
	pieces += 1
	affichage.montrer_pieces(pieces)
	explosions.creer(place, 0.12)


func _prendre_bonus(type: Bonus.Type, _place: Vector2) -> void:
	match type:
		Bonus.Type.TRIPLE:
			triple = reglages.triple_duree
		Bonus.Type.AIMANT:
			aimant = reglages.aimant_duree
		Bonus.Type.BOUCLIER:
			joueur.bouclier = true


## Le bouclier encaisse un choc, puis on ne craint rien le temps de se dégager.
func _perdre_bouclier(obstacle: Node2D) -> void:
	joueur.bouclier = false
	joueur.repit = reglages.bouclier_repit
	_pause = reglages.choc_pause
	_secouer(reglages.secousse_choc / 2.0)
	if obstacle is Missile or obstacle is Ennemi:
		explosions.creer(obstacle.position)
	apparition.retirer(obstacle)


## Range les gains dans la sauvegarde. On peut l'appeler plusieurs fois sans compter double.
func _encaisser() -> void:
	Sauvegarde.pieces += pieces - _pieces_encaissees
	_pieces_encaissees = pieces
	Sauvegarde.record = maxi(Sauvegarde.record, int(metres()))
	Sauvegarde.enregistrer()


## Si on quitte ou si le téléphone met le jeu de côté en pleine partie, on ne perd rien.
func _notification(quoi: int) -> void:
	if quoi in [NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_GO_BACK_REQUEST]:
		if etat == Etat.VOL and is_node_ready():
			_encaisser()


func _changer_univers(univers: Univers) -> void:
	decor.montrer(univers)
	meteo.type = univers.meteo


func _obstacle_touche(zones: Array[Zone]) -> Node2D:
	if boss.present():
		var danger := boss.zone()
		if zones.any(func(zone: Zone) -> bool: return zone.touche(danger)):
			return boss
	return apparition.obstacle_touche(zones)


## Les balles blessent les ennemis et le boss. Les missiles sont blindés : les balles ricochent.
func _toucher_cibles() -> void:
	for i in range(tirs.balles.size() - 1, -1, -1):
		var balle := tirs.balles[i]
		var zone := balle.zone()
		if boss.present() and zone.touche(boss.cible()):
			explosions.creer(balle.position, 0.3)
			tirs.retirer(i)
			if boss.blesser():
				_pause = reglages.choc_pause
				_secouer(reglages.secousse_choc)
			continue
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
	_metres_finaux = int(metres())
	_encaisser()
	joueur.casser()
	affichage.montrer_bonus(0.0, 0.0)
	explosions.creer(joueur.position + Vector2(10, 0), 1.3)
	_secouer(reglages.secousse_choc)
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
