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
var _avion: Article
var _arme: Article
var _duree_triple := 0.0
var _duree_aimant := 0.0
var _serie_pieces := 0
var _temps_piece := 0.0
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
@onready var pause: Pause = $Pause


func _ready() -> void:
	vitesse = reglages.defilement_depart
	_avion = Sauvegarde.choisi(Article.Type.AVION)
	_arme = Sauvegarde.choisi(Article.Type.ARME)
	_duree_triple = reglages.triple_duree + Sauvegarde.gain("duree_triple")
	_duree_aimant = reglages.aimant_duree + Sauvegarde.gain("duree_aimant")
	Missions.nouvelle_partie()
	Missions.reussie.connect(_reussir_mission)
	joueur.reglages = reglages
	joueur.equiper(_avion, Sauvegarde.choisi(Article.Type.TENUE))
	tirs.arme = _arme
	tirs.reglages = reglages
	apparition.commencer(reglages)
	apparition.butin = butin
	butin.commencer(reglages)
	butin.piece_prise.connect(_prendre_piece)
	butin.bonus_pris.connect(_prendre_bonus)
	boss.preparer(reglages, apparition, explosions)
	voyage.univers_change.connect(_changer_univers)
	voyage.annonce.connect(affichage.annoncer)
	_brancher_sons()
	voyage.commencer(reglages, apparition, butin, boss, transition)
	_ancien_record = Sauvegarde.record
	affichage.montrer_distance(0, _ancien_record)
	affichage.montrer_pieces(0)
	affichage.montrer_bonus(0.0, 0.0)
	fin.rejouer.connect(_rejouer)
	fin.quitter.connect(_changer_scene)
	pause.quitter.connect(func() -> void:
		_encaisser()
		_changer_scene("res://scenes/menu.tscn"))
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
		Sons.varier(_arme.son)
	_toucher_cibles()
	var zones: Array[Zone] = []
	if etat == Etat.VOL:
		zones = joueur.zones()
	var portee := 0.0
	if etat == Etat.VOL:
		portee = reglages.aimant_portee if aimant > 0.0 else _avion.aimant
	_temps_piece -= delta
	butin.avancer(delta, vitesse * delta, joueur.position, zones, portee)

	match etat:
		Etat.VOL:
			triple = maxf(triple - delta, 0.0)
			aimant = maxf(aimant - delta, 0.0)
			_compter_metres()
			Sons.moteur(joueur.flamme.pousse)
			affichage.montrer_distance(int(metres()), _ancien_record)
			affichage.vie_boss.montrer(float(boss.vie) / boss.vie_max if boss.present() else 0.0)
			affichage.montrer_bonus(triple / _duree_triple, aimant / _duree_aimant)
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
	# Le son monte quand on ramasse plusieurs pièces à la suite.
	_serie_pieces = mini(_serie_pieces + 1, 12) if _temps_piece > 0.0 else 0
	_temps_piece = 0.5
	Sons.jouer("piece", 1.0 + _serie_pieces * 0.04)
	Missions.compter("pieces")


func _prendre_bonus(type: Bonus.Type, _place: Vector2) -> void:
	Sons.jouer("bonus")
	Missions.compter("bonus")
	match type:
		Bonus.Type.TRIPLE:
			triple = _duree_triple
		Bonus.Type.AIMANT:
			aimant = _duree_aimant
		Bonus.Type.BOUCLIER:
			joueur.bouclier = true


## Le bouclier encaisse un choc, puis on ne craint rien le temps de se dégager.
func _perdre_bouclier(obstacle: Node2D) -> void:
	joueur.bouclier = false
	joueur.repit = reglages.bouclier_repit + Sauvegarde.gain("duree_repit")
	Sons.jouer("bouclier")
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


func _brancher_sons() -> void:
	apparition.missile_annonce.connect(Sons.jouer.bind("alerte"))
	boss.tire.connect(Sons.jouer.bind("obus"))
	boss.prepare_charge.connect(Sons.jouer.bind("charge"))
	voyage.nuage.connect(Sons.jouer.bind("nuage"))
	voyage.boss_arrive.connect(func() -> void:
		Sons.jouer("alerte_boss")
		Sons.musique(Sons.musique_boss))
	voyage.boss_vaincu.connect(func() -> void:
		Sons.jouer("bonus")
		if etat == Etat.VOL:
			Missions.compter("boss"))


func _reussir_mission(texte: String, prix: int) -> void:
	affichage.annoncer_mission(texte, prix)
	Sons.jouer("mission")


func _compter_metres() -> void:
	var nouveaux := int(metres()) - _metres_finaux
	if nouveaux > 0:
		_metres_finaux += nouveaux
		Missions.compter("metres", nouveaux)


func _changer_univers(univers: Univers) -> void:
	Sons.musique(univers.musique)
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
			Sons.varier("impact")
			if boss.blesser(_arme.degats):
				Sons.jouer("grosse_explosion")
				_pause = reglages.choc_pause
				_secouer(reglages.secousse_choc)
			continue
		for ennemi in apparition.ennemis:
			if zone.touche(ennemi.cible()):
				explosions.creer(balle.position, 0.3)
				tirs.retirer(i)
				Sons.varier("impact")
				if ennemi.blesser(_arme.degats):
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
	Sons.varier("explosion")
	if etat == Etat.VOL:
		Missions.compter("ennemis")
	apparition.retirer(ennemi)
	_pause = reglages.ennemi_pause
	_secouer(reglages.secousse_ennemi)


func _choc(obstacle: Node2D) -> void:
	etat = Etat.CHOC
	_vitesse_choc = vitesse
	_pause = reglages.choc_pause
	_encaisser()
	pause.active = false
	Sons.couper_moteur()
	Sons.jouer("choc")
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


func _changer_scene(scene: String) -> void:
	get_tree().change_scene_to_file(scene)


func _rejouer() -> void:
	get_tree().reload_current_scene()


## Sur un écran plus haut que 16:9 (tablette), le jeu reste centré entre deux bandes noires.
func _centrer() -> void:
	_marge_haut = floorf((get_viewport_rect().size.y - HAUTEUR) / 2.0)
	position = Vector2(0.0, _marge_haut)
	reset_physics_interpolation()
