class_name Boss
extends Node2D
## Gros avion ennemi : il flotte à droite de l'écran et enchaîne ses attaques.

signal vaincu
signal tire
signal prepare_charge

enum Etat { ABSENT, ENTREE, REPOS, ATTAQUE, ALERTE_CHARGE, CHARGE, MORT }

const MILIEU := 124.0
const HOULE := 52.0
const RETRAIT := 84.0
const BOUCHE := Vector2(-46, 14)
const DUREE_MORT := 1.6

var etat := Etat.ABSENT
var vie := 0
var vie_max := 1

var _reglages: Reglages
var _apparition: Apparition
var _explosions: Explosions
var _attaques: Array[Univers.Attaque] = []
var _attaque := Univers.Attaque.EVENTAIL
var _salves := 0
var _temps := 0.0
var _phase := 0.0
var _flash := 0.0
var _hauteur_charge := 0.0
var _trou := MILIEU

@onready var image: Sprite2D = $Image


func preparer(reglages: Reglages, apparition: Apparition, explosions: Explosions) -> void:
	_reglages = reglages
	_apparition = apparition
	_explosions = explosions


func arriver(univers: Univers, p_vie: int, largeur: float) -> void:
	image.texture = univers.boss
	_attaques = univers.attaques
	vie = p_vie
	vie_max = p_vie
	_phase = 0.0
	_trou = MILIEU
	rotation = 0.0
	etat = Etat.ENTREE
	position = Vector2(largeur + 90.0, MILIEU)
	reset_physics_interpolation()
	show()


## actif devient faux quand l'avion est touché : le boss n'attaque plus.
func avancer(delta: float, avion: Vector2, largeur: float, actif: bool) -> void:
	if etat == Etat.ABSENT:
		return
	_flash -= delta
	image.modulate = Color(3, 3, 3) if _flash > 0.0 else Color.WHITE
	image.position = Vector2.ZERO
	_temps -= delta
	match etat:
		Etat.ENTREE:
			position.x = move_toward(position.x, largeur - RETRAIT, 130.0 * delta)
			position.y = move_toward(position.y, MILIEU, 160.0 * delta)
			if position.x <= largeur - RETRAIT and position.y == MILIEU:
				_phase = 0.0
				_se_reposer()
		Etat.REPOS:
			_flotter(delta, largeur)
			if _temps <= 0.0 and actif:
				_choisir()
		Etat.ATTAQUE:
			_flotter(delta, largeur)
			if _temps <= 0.0 and actif:
				_tirer(avion)
		Etat.ALERTE_CHARGE:
			# Il se place à notre hauteur, puis tremble sur place avant de foncer.
			if _temps > 0.45:
				_hauteur_charge = clampf(avion.y, 52.0, 196.0)
			position.y = move_toward(position.y, _hauteur_charge, 230.0 * delta)
			position.x = move_toward(position.x, largeur - RETRAIT + 26.0, 60.0 * delta)
			image.position = Vector2(randi_range(-2, 2), randi_range(-1, 1))
			if _temps <= 0.0:
				etat = Etat.CHARGE
		Etat.CHARGE:
			position.x -= _reglages.boss_charge * delta
			if position.x < -100.0:
				etat = Etat.ENTREE
				position.x = largeur + 90.0
				reset_physics_interpolation()
		Etat.MORT:
			position += Vector2(-20.0, 45.0) * delta
			rotation = lerpf(rotation, -0.35, delta)
			var avant := int((_temps + delta) / 0.12)
			if int(_temps / 0.12) != avant:
				_explosions.creer(position + Vector2(randf_range(-50, 50), randf_range(-25, 25)), randf_range(0.7, 1.2))
			if _temps <= 0.0:
				etat = Etat.ABSENT
				hide()
				vaincu.emit()


func present() -> bool:
	return etat != Etat.ABSENT and etat != Etat.MORT


## Renvoie vrai si c'est le coup de grâce.
func blesser(degats: int) -> bool:
	vie -= degats
	_flash = 0.05
	if vie > 0:
		return false
	etat = Etat.MORT
	_temps = DUREE_MORT
	return true


## Zone dangereuse pour l'avion.
func zone() -> Zone:
	return Zone.new(Vector2(-32, 2), Vector2(30, 0), 21.0).placee(transform)


## Zone que les balles touchent.
func cible() -> Zone:
	return Zone.new(Vector2(-28, 0), Vector2(30, 0), 30.0).placee(transform)


func _flotter(delta: float, largeur: float) -> void:
	_phase += delta * 1.3
	position = Vector2(move_toward(position.x, largeur - RETRAIT, 60.0 * delta), MILIEU + sin(_phase) * HOULE)


func _se_reposer() -> void:
	etat = Etat.REPOS
	# Presque vaincu, il s'énerve et se repose moins.
	_temps = _reglages.boss_repos * (0.6 if vie < vie_max * 0.4 else 1.0)


func _choisir() -> void:
	var choix := _attaques.filter(func(a: Univers.Attaque) -> bool: return a != _attaque)
	_attaque = choix[_apparition.hasard.randi_range(0, choix.size() - 1)]
	etat = Etat.ATTAQUE
	_temps = 0.0
	match _attaque:
		Univers.Attaque.EVENTAIL:
			_salves = 3
		Univers.Attaque.RIDEAU:
			_salves = 3
		Univers.Attaque.MISSILES:
			_salves = 1
		Univers.Attaque.CHARGE:
			etat = Etat.ALERTE_CHARGE
			_temps = 1.15
			prepare_charge.emit()


func _tirer(avion: Vector2) -> void:
	if _salves <= 0:
		_se_reposer()
		return
	_salves -= 1
	var bouche := position + BOUCHE
	var vitesse := _reglages.obus_vitesse
	match _attaque:
		Univers.Attaque.EVENTAIL:
			var vise := (avion - bouche).angle()
			for i in 4:
				_apparition.tirer_obus(bouche, Vector2.from_angle(vise + (i - 1.5) * 0.36) * vitesse)
			_temps = 1.0
			tire.emit()
		Univers.Attaque.RIDEAU:
			# Le trou ne saute pas trop loin d'un rideau à l'autre.
			_trou = clampf(_trou + _apparition.hasard.randf_range(-80.0, 80.0), 68.0, 180.0)
			for i in 12:
				var rang := 14.0 + i * 20.0
				if absf(rang - _trou) > _reglages.rideau_trou / 2.0:
					_apparition.tirer_obus(bouche, Vector2(-vitesse, 0.0), rang)
			_temps = 1.6
			tire.emit()
		Univers.Attaque.MISSILES:
			_apparition.lancer_salve(3)
			_temps = 3.0
