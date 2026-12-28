extends SceneTree
## Vérifie qu'il reste toujours un passage, en suivant toutes les positions que l'avion peut atteindre.
## godot --headless --path . --script res://tests/passage.gd -- [graine] [secondes]

const PAS := 1.0 / 60.0
const DUREE_APPUI := 4  # On change d'avis au plus 15 fois par seconde, comme un vrai joueur.
const LARGEUR := 480.0

var reglages: Reglages = load("res://reglages.tres")
var echecs := 0


func _initialize() -> void:
	_lancer.call_deferred()


func _lancer() -> void:
	var options := OS.get_cmdline_user_args()
	var graine := int(options[0]) if options.size() > 0 else 1
	var secondes := float(options[1]) if options.size() > 1 else 40.0
	for metres: float in [0.0, 500.0, 2100.0]:
		_arcs(graine, metres, secondes)
		_missiles(graine, metres)
	for univers: String in ["hangar", "ocean", "ville", "espace", "desert"]:
		_boss(graine, univers, secondes)
	print("ECHECS : %d" % echecs)
	quit(1 if echecs else 0)


func _creer(graine: int) -> Array:
	var apparition := Apparition.new()
	root.add_child(apparition)
	apparition.hasard.seed = graine
	apparition.commencer(reglages)
	var joueur: Joueur = load("res://scenes/joueur.tscn").instantiate()
	joueur.reglages = reglages
	joueur.position = Vector2(114, 135)
	root.add_child(joueur)
	return [apparition, joueur]


func _vitesse(metres: float) -> float:
	# v² = v0² + 2 a d
	var v0 := reglages.defilement_depart
	var d := metres * reglages.pixels_par_metre
	return minf(sqrt(v0 * v0 + 2.0 * reglages.defilement_acceleration * d), reglages.defilement_max)


func _arcs(graine: int, metres: float, secondes: float) -> void:
	var objets := _creer(graine)
	var apparition: Apparition = objets[0]
	var joueur: Joueur = objets[1]
	var etats: Array[Vector3] = [Vector3(135, 0, 0)]
	var minimum := 9999
	var suite := {metres = metres}
	for bloc in int(secondes / PAS / DUREE_APPUI):
		var suivi := _suivre(etats, joueur, func() -> bool:
			var vitesse := _vitesse(suite.metres)
			apparition.avancer(PAS, vitesse, suite.metres, joueur.position, LARGEUR)
			suite.metres += vitesse * PAS / reglages.pixels_par_metre
			return apparition.arcs.any(func(a: Arc) -> bool:
				return absf(a.position.x - 114.0) < a.demi_largeur() + 50.0) or apparition.ennemis.any(func(e: Ennemi) -> bool:
				return absf(e.position.x - 114.0) < 80.0),
			func() -> bool: return _touche(apparition, joueur))
		etats.assign(suivi)
		metres = suite.metres
		if bloc * DUREE_APPUI * PAS > 2.0:
			minimum = mini(minimum, etats.size())
		if etats.is_empty():
			echecs += 1
			print("BLOQUE graine %d à %d m, motif %s" % [graine, metres, apparition._dernier.get_method()])
			etats = [Vector3(135, 0, 0)]
			for arc in apparition.arcs:
				arc.position.x = -500.0
			for ennemi in apparition.ennemis:
				ennemi.position.x = -500.0
	print("arcs graine %d jusqu'à %d m : au moins %d positions possibles" % [graine, metres, minimum])
	apparition.free()
	joueur.free()


## Avance d'un appui toutes les positions possibles, et renvoie celles qui survivent.
## « avancer » fait un pas de jeu et dit s'il y a du danger près de l'avion.
func _suivre(etats: Array[Vector3], joueur: Joueur, avancer: Callable, touche: Callable) -> Array:
	var suivants: Array[Vector3] = []
	var choix: Array[bool] = []
	for etat in etats:
		suivants.append_array([etat, etat])
		choix.append_array([true, false])
	for tick in DUREE_APPUI:
		var danger: bool = avancer.call()
		var restants: Array[Vector3] = []
		var choix_restants: Array[bool] = []
		for i in suivants.size():
			joueur.position.y = suivants[i].x
			joueur.vitesse_verticale = suivants[i].y
			joueur.rotation = suivants[i].z
			joueur.deplacer(PAS, choix[i])
			if danger and touche.call():
				continue
			restants.append(Vector3(joueur.position.y, joueur.vitesse_verticale, joueur.rotation))
			choix_restants.append(choix[i])
		suivants = restants
		choix = choix_restants
	# On garde un seul état par case, sinon leur nombre exploserait.
	var cases := {}
	for etat in suivants:
		cases[Vector2i(roundi(etat.x / 6.0), roundi(etat.y / 45.0))] = etat
	return cases.values()


## Combat contre un boss qu'on n'abat jamais. Il vise une des positions possibles.
func _boss(graine: int, univers: String, secondes: float) -> void:
	var objets := _creer(graine)
	var apparition: Apparition = objets[0]
	var joueur: Joueur = objets[1]
	apparition.en_pause = true
	var boss: Boss = load("res://scenes/boss.tscn").instantiate()
	root.add_child(boss)
	boss.preparer(reglages, apparition, null)
	boss.arriver(load("res://univers/%s.tres" % univers), 100, LARGEUR)
	boss.vie = 30  # Énervé, donc au plus dur.
	var etats: Array[Vector3] = [Vector3(135, 0, 0)]
	var minimum := 9999
	var attaques := {}
	for bloc in int(secondes / PAS / DUREE_APPUI):
		var cible := Vector2(114.0, etats[etats.size() / 2].x)
		etats.assign(_suivre(etats, joueur, func() -> bool:
			boss.avancer(PAS, cible, LARGEUR, true)
			apparition.avancer(PAS, reglages.defilement_max, 0.0, cible, LARGEUR)
			return true,
			func() -> bool:
				var zones := joueur.zones()
				var danger := boss.zone()
				for zone in zones:
					if zone.touche(danger):
						return true
				return apparition.obstacle_touche(zones) != null))
		attaques[boss._attaque] = true
		if bloc * DUREE_APPUI * PAS > 2.0:
			minimum = mini(minimum, etats.size())
		if etats.is_empty():
			echecs += 1
			print("BLOQUE boss %s, graine %d, attaque %d, position %s" % [univers, graine, boss._attaque, boss.position])
			etats = [Vector3(135, 0, 0)]
			for i in range(apparition.obus.size() - 1, -1, -1):
				apparition.retirer(apparition.obus[i])
			boss.position.x = maxf(boss.position.x, 300.0)
	print("boss %s graine %d : %d attaques vues, au moins %d positions possibles" % [univers, graine, attaques.size(), minimum])
	boss.free()
	apparition.free()
	joueur.free()


## Les ennemis comptent comme des obstacles : il faut pouvoir passer même sans les abattre.
func _touche(apparition: Apparition, joueur: Joueur) -> bool:
	for zone in joueur.zones():
		for arc in apparition.arcs:
			if zone.touche(arc.zone()):
				return true
		for ennemi in apparition.ennemis:
			if zone.touche(ennemi.zone()):
				return true
	return false


## Joueur simple : il s'écarte du missile une fois l'alerte figée, sans jamais anticiper.
func _missiles(graine: int, metres: float) -> void:
	var objets := _creer(graine)
	var apparition: Apparition = objets[0]
	var joueur: Joueur = objets[1]
	var vitesse := _vitesse(metres)
	var touches := 0
	for essai in 12:
		joueur.position.y = lerpf(reglages.plafond, reglages.sol, essai / 11.0)
		joueur.vitesse_verticale = 0.0
		apparition._missiles_prevus = 2
		apparition._attente_missile = 0.0
		var sens_bas := false
		var cible: Missile = null
		for tick in 330:
			apparition._reste = 9999.0
			apparition.avancer(PAS, vitesse, metres, joueur.position, LARGEUR)
			var menace: Missile = null
			for missile in apparition.missiles:
				if missile._temps <= reglages.missile_verrouillage and missile.position.x > 60.0:
					menace = missile
					break
			if menace != null and menace != cible:
				# Déjà à l'abri : il reste de son côté. Sinon, il va du côté où il y a le plus de place.
				var ecart := joueur.position.y - menace.position.y
				sens_bas = ecart > 0.0 if absf(ecart) > 40.0 else menace.position.y < 124.0
			cible = menace
			# Sans menace, il tient à peu près sa hauteur.
			var monte := not sens_bas if menace else joueur.vitesse_verticale > 0.0
			joueur.deplacer(PAS, monte)
			if apparition.obstacle_touche(joueur.zones()) != null:
				touches += 1
				print("  touché : avion %s, missiles %s" % [joueur.position, apparition.missiles.map(func(m: Missile) -> Vector2: return m.position)])
				break
		for missile in apparition.missiles:
			missile.en_alerte = false
			missile.position.x = -500.0
		apparition.avancer(PAS, vitesse, metres, joueur.position, LARGEUR)
	if touches:
		echecs += 1
	print("missiles à %d m : %d touchés sur 12 salves" % [metres, touches])
	apparition.free()
	joueur.free()
