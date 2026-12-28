class_name Apparition
extends Node2D
## Place les obstacles par motifs, les fait avancer et réutilise ceux qui sont sortis de l'écran.
## Règle d'or : il reste toujours un passage. Les missiles ne partent qu'une fois le reste passé.

signal missile_annonce

const ARC := preload("res://scenes/arc.tscn")
const MISSILE := preload("res://scenes/missile.tscn")
const ENNEMI := preload("res://scenes/ennemi.tscn")
const OBUS := preload("res://scenes/obus.tscn")
const HAUT := 14.0
const BAS := 232.0

var reglages: Reglages
## Reçoit les espaces libres à remplir de pièces et de bonus. Peut rester vide.
var butin: Butin
var hasard := RandomNumberGenerator.new()
var arcs: Array[Arc] = []
var missiles: Array[Missile] = []
var ennemis: Array[Ennemi] = []
var obus: Array[Obus] = []
## Vrai pendant un boss ou une transition : plus de nouveaux motifs.
var en_pause := false
var image_ennemi: Texture2D

var _arcs_libres: Array[Arc] = []
var _missiles_libres: Array[Missile] = []
var _ennemis_libres: Array[Ennemi] = []
var _obus_libres: Array[Obus] = []
## Pixels à parcourir avant le prochain motif.
var _reste := 0.0
var _missiles_prevus := 0
var _attente_missile := 0.0
var _dernier := Callable()


func commencer(p_reglages: Reglages) -> void:
	reglages = p_reglages
	_reste = reglages.pause_depart * reglages.defilement_depart


func avancer(delta: float, vitesse: float, metres: float, avion: Vector2, largeur: float) -> void:
	_deplacer(delta, vitesse, avion, largeur)
	if _missiles_prevus > 0:
		_lancer_missiles(delta, vitesse, avion, largeur)
	elif not en_pause and not missiles.any(func(m: Missile) -> bool: return m.en_alerte):
		_reste -= vitesse * delta
		if _reste <= 0.0:
			var longueur := _nouveau_motif(largeur + 30.0, vitesse, metres)
			var allure := inverse_lerp(reglages.defilement_depart, reglages.defilement_max, vitesse)
			var espace := vitesse * lerpf(reglages.pause_max, reglages.pause_min, clampf(allure, 0.0, 1.0))
			_reste = longueur + espace
			# Pendant une salve, une longue vague de pièces occupe le ciel vide.
			if butin and _missiles_prevus > 0:
				butin.vague(largeur + 160.0, hasard.randf_range(65.0, 180.0), 16)
			elif butin:
				butin.remplir(largeur + 30.0 + longueur + espace / 2.0, metres, hasard)


## Vrai quand il ne reste aucun obstacle, ni à l'écran ni prévu.
func vide() -> bool:
	return arcs.is_empty() and missiles.is_empty() and ennemis.is_empty() and obus.is_empty() and _missiles_prevus == 0


## Relance les motifs après une pause.
func reprendre() -> void:
	en_pause = false
	_reste = 0.0


func lancer_salve(nombre: int) -> void:
	_missiles_prevus = nombre
	_attente_missile = 0.0


func tirer_obus(centre: Vector2, vitesse: Vector2, rang := NAN) -> void:
	var un: Obus = _obus_libres.pop_back()
	if un == null:
		un = OBUS.instantiate()
		add_child(un)
	un.placer(centre, vitesse, rang)
	obus.append(un)


## Après le choc : plus rien de nouveau, mais ce qui est à l'écran continue.
func terminer(delta: float, vitesse: float, avion: Vector2, largeur: float) -> void:
	_deplacer(delta, vitesse, avion, largeur)


## L'obstacle touché par une de ces zones, ou null.
func obstacle_touche(zones: Array[Zone]) -> Node2D:
	for zone in zones:
		for arc in arcs:
			if zone.touche(arc.zone()):
				return arc
		for missile in missiles:
			if not missile.en_alerte and zone.touche(missile.zone()):
				return missile
		for ennemi in ennemis:
			if zone.touche(ennemi.zone()):
				return ennemi
		for un in obus:
			if zone.touche(un.zone()):
				return un
	return null


## Enlève un missile, un ennemi ou un obus détruit. Un arc ou un boss reste en place.
func retirer(obstacle: Node2D) -> void:
	if obstacle is Missile:
		obstacle.hide()
		missiles.erase(obstacle)
		_missiles_libres.append(obstacle)
	elif obstacle is Ennemi:
		obstacle.hide()
		ennemis.erase(obstacle)
		_ennemis_libres.append(obstacle)
	elif obstacle is Obus:
		obstacle.hide()
		obus.erase(obstacle)
		_obus_libres.append(obstacle)


func _deplacer(delta: float, vitesse: float, avion: Vector2, largeur: float) -> void:
	for i in range(arcs.size() - 1, -1, -1):
		var arc := arcs[i]
		arc.avancer(delta, vitesse * delta)
		if arc.position.x + arc.demi_largeur() < -20.0:
			arc.hide()
			arcs.remove_at(i)
			_arcs_libres.append(arc)
	for i in range(missiles.size() - 1, -1, -1):
		var missile := missiles[i]
		missile.avancer(delta, vitesse * delta, avion.y, largeur)
		if missile.position.x < -60.0:
			retirer(missile)
	for i in range(ennemis.size() - 1, -1, -1):
		var ennemi := ennemis[i]
		ennemi.avancer(delta, vitesse * delta)
		if ennemi.position.x < -40.0:
			retirer(ennemi)
	for i in range(obus.size() - 1, -1, -1):
		obus[i].avancer(delta)
		if obus[i].sorti():
			retirer(obus[i])


func _lancer_missiles(delta: float, vitesse: float, avion: Vector2, largeur: float) -> void:
	_attente_missile -= delta
	if _attente_missile > 0.0:
		return
	# L'alerte ne démarre que si les arcs et les ennemis auront tous dépassé l'avion au départ du missile.
	for arc in arcs:
		if arc.position.x + arc.demi_largeur() - vitesse * reglages.missile_alerte > avion.x - 50.0:
			return
	for ennemi in ennemis:
		if ennemi.position.x + 27.0 - (vitesse + reglages.ennemi_vitesse) * reglages.missile_alerte > avion.x - 50.0:
			return
	var missile: Missile = _missiles_libres.pop_back()
	if missile == null:
		missile = MISSILE.instantiate()
		add_child(missile)
	missile.placer(reglages, avion.y, largeur)
	missiles.append(missile)
	missile_annonce.emit()
	_missiles_prevus -= 1
	_attente_missile = reglages.missile_ecart


## Choisit un motif, le place à partir de x et renvoie sa longueur en pixels.
func _nouveau_motif(x: float, vitesse: float, metres: float) -> float:
	var motifs: Array[Callable] = [_vertical, _horizontal, _porte, _couloir]
	if metres >= reglages.metres_diagonales:
		motifs.append_array([_diagonal, _slalom])
	if metres >= reglages.metres_ennemis:
		motifs.append_array([_escadrille, _escadrille])
	if metres >= reglages.metres_missiles:
		motifs.append_array([_salve, _salve])
	if metres >= reglages.metres_tournants:
		motifs.append_array([_tournant, _tournant])
	# Jamais deux fois de suite le même motif.
	motifs = motifs.filter(func(m: Callable) -> bool: return m != _dernier)
	_dernier = motifs[hasard.randi_range(0, motifs.size() - 1)]
	return _dernier.call(x, vitesse)


func _arc(centre: Vector2, longueur: float, angle := 0.0, vitesse_rotation := 0.0) -> void:
	var arc: Arc = _arcs_libres.pop_back()
	if arc == null:
		arc = ARC.instantiate()
		add_child(arc)
	arc.placer(centre, longueur, angle, vitesse_rotation)
	arcs.append(arc)


## Arc vertical qui va de la hauteur « haut » à la hauteur « bas ».
func _arc_vertical(x: float, haut: float, bas: float) -> void:
	_arc(Vector2(x, (haut + bas) / 2.0), bas - haut)


func _vertical(x: float, _vitesse: float) -> float:
	var longueur := hasard.randf_range(60.0, 95.0)
	var haut := hasard.randf_range(HAUT + 6.0, BAS - 6.0 - longueur)
	_arc_vertical(x, haut, haut + longueur)
	return 0.0


func _horizontal(x: float, _vitesse: float) -> float:
	var longueur := hasard.randf_range(70.0, 120.0)
	_arc(Vector2(x + longueur / 2.0, hasard.randf_range(50.0, 200.0)), longueur, PI / 2.0)
	return longueur


func _diagonal(x: float, _vitesse: float) -> float:
	var longueur := hasard.randf_range(80.0, 110.0)
	var sens := 1.0 if hasard.randf() < 0.5 else -1.0
	_arc(Vector2(x + 40.0, hasard.randf_range(70.0, 176.0)), longueur, sens * PI / 4.0)
	return 80.0


## Le centre reste loin du milieu, pour laisser une grande place d'un côté.
func _tournant(x: float, _vitesse: float) -> float:
	var hauteur := hasard.randf_range(66.0, 84.0) if hasard.randf() < 0.5 else hasard.randf_range(162.0, 180.0)
	var sens := 1.0 if hasard.randf() < 0.5 else -1.0
	_arc(Vector2(x + 50.0, hauteur), hasard.randf_range(78.0, 96.0), hasard.randf_range(0.0, PI),
			sens * deg_to_rad(reglages.arc_rotation))
	return 100.0


## Deux arcs l'un au-dessus de l'autre, avec un trou de 100 pixels.
func _porte(x: float, _vitesse: float) -> float:
	var trou := hasard.randf_range(90.0, 156.0)
	_arc_vertical(x, HAUT, trou - 50.0)
	_arc_vertical(x, trou + 50.0, BAS)
	return 0.0


## Passer dessous puis dessus, ou l'inverse.
func _slalom(x: float, vitesse: float) -> float:
	var ecart := vitesse * 1.1
	var en_haut := hasard.randf() < 0.5
	for i in 2:
		if en_haut:
			_arc_vertical(x + ecart * i, HAUT, 130.0)
		else:
			_arc_vertical(x + ecart * i, 116.0, BAS)
		en_haut = not en_haut
	return ecart


## Deux arcs horizontaux : on passe entre les deux.
func _couloir(x: float, _vitesse: float) -> float:
	var longueur := hasard.randf_range(80.0, 130.0)
	var milieu := hasard.randf_range(105.0, 140.0)
	_arc(Vector2(x + longueur / 2.0, milieu - 52.0), longueur, PI / 2.0)
	_arc(Vector2(x + longueur / 2.0, milieu + 52.0), longueur, PI / 2.0)
	return longueur


func _salve(_x: float, _vitesse: float) -> float:
	lancer_salve(hasard.randi_range(1, 2))
	return 0.0


## Un à trois ennemis à la queue leu leu, qui suivent la même vague.
func _escadrille(x: float, _vitesse: float) -> float:
	const AVANCE := 100.0  # Ils vont plus vite que les arcs : il ne faut pas qu'ils les rattrapent.
	const ECART := 68.0
	var nombre := hasard.randi_range(1, 3)
	var amplitude := hasard.randf_range(0.0, reglages.ennemi_ondulation)
	var frequence := hasard.randf_range(2.6, 3.8)
	var hauteur := hasard.randf_range(40.0 + amplitude, 210.0 - amplitude)
	var phase := hasard.randf_range(0.0, TAU)
	for i in nombre:
		var ennemi: Ennemi = _ennemis_libres.pop_back()
		if ennemi == null:
			ennemi = ENNEMI.instantiate()
			add_child(ennemi)
		if image_ennemi:
			ennemi.image.texture = image_ennemi
		ennemi.placer(reglages, Vector2(x + AVANCE + ECART * i, hauteur), amplitude, frequence, phase - 0.9 * i)
		ennemis.append(ennemi)
	return AVANCE + ECART * (nombre - 1)
