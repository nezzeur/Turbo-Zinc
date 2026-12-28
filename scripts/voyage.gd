class_name Voyage
extends Node
## Les étapes du voyage : la route, le boss, la victoire, puis le nuage vers l'univers suivant.

signal univers_change(univers: Univers)
signal annonce(texte: String)
signal boss_arrive
signal boss_vaincu
signal nuage

enum Etape { ROUTE, CIEL_LIBRE, BOSS, VICTOIRE, NUAGE }

const UNIVERS: Array[Univers] = [
	preload("res://univers/hangar.tres"),
	preload("res://univers/ocean.tres"),
	preload("res://univers/ville.tres"),
	preload("res://univers/espace.tres"),
	preload("res://univers/desert.tres"),
]

var etape := Etape.ROUTE
## Nombre de boss déjà vaincus dans cette partie.
var victoires := 0

var _reglages: Reglages
var _apparition: Apparition
var _butin: Butin
var _boss: Boss
var _transition: Transition
var _prochain_boss := 0.0
var _attente := 0.0


func commencer(reglages: Reglages, apparition: Apparition, butin: Butin, boss: Boss, transition: Transition) -> void:
	_reglages = reglages
	_apparition = apparition
	_butin = butin
	_boss = boss
	_transition = transition
	_prochain_boss = reglages.boss_ecart
	boss.vaincu.connect(_quand_vaincu)
	transition.couvert.connect(func() -> void: _entrer())
	_entrer()


func univers() -> Univers:
	return UNIVERS[(_reglages.univers_depart + victoires) % UNIVERS.size()]


func avancer(delta: float, metres: float, largeur: float) -> void:
	_attente -= delta
	match etape:
		Etape.ROUTE:
			if metres >= _prochain_boss:
				_apparition.en_pause = true
				etape = Etape.CIEL_LIBRE
		Etape.CIEL_LIBRE:
			if _apparition.vide():
				annonce.emit("ATTENTION !")
				boss_arrive.emit()
				_boss.arriver(univers(), _reglages.boss_vie + _reglages.boss_vie_en_plus * victoires, largeur)
				_attente = _reglages.boss_bonus / 2.0
				etape = Etape.BOSS
		Etape.BOSS:
			if _attente <= 0.0:
				_butin.offrir_bonus(largeur + 20.0, _apparition.hasard)
				_attente = _reglages.boss_bonus
		Etape.VICTOIRE:
			if _attente <= 0.0:
				victoires += 1
				_transition.lancer(largeur)
				nuage.emit()
				etape = Etape.NUAGE
		Etape.NUAGE:
			if not _transition.en_cours:
				_prochain_boss = metres + _reglages.boss_ecart
				_apparition.reprendre()
				etape = Etape.ROUTE


func _quand_vaincu() -> void:
	annonce.emit("BOSS VAINCU !")
	boss_vaincu.emit()
	_butin.pluie(_boss.position, _apparition.hasard)
	# Le temps de ramasser les pièces.
	_attente = 3.2
	etape = Etape.VICTOIRE


func _entrer() -> void:
	_apparition.image_ennemi = univers().ennemi
	univers_change.emit(univers())
	annonce.emit(univers().nom)
