class_name Explosion
extends Node2D
## Explosion dessinée pixel par pixel : fumée, boules de feu, étincelles.

const IMAGES_PAR_SECONDE := 24.0
const FUMEE := Color("4a3b45")
const FEU: Array[Color] = [Color("fffbe0"), Color("ffd23a"), Color("ff8a1e"), Color("e8431f")]

var _taille := 1.0
var _duree := 0.6
var _temps := 0.0
var _image := -1
# Chaque boule : position finale (x, y), rayon, retard.
var _boules: Array[Vector4] = []
var _etincelles: Array[Vector2] = []

@onready var halo: Sprite2D = $Halo


## taille 1 = un avion, 0.3 = une simple étincelle d'impact.
func placer(centre: Vector2, taille: float) -> void:
	position = centre
	_taille = taille
	_duree = 0.25 + 0.4 * taille
	_temps = 0.0
	_image = -1
	_boules.clear()
	_etincelles.clear()
	for i in ceili(8.0 * taille):
		var place := Vector2.from_angle(randf() * TAU) * randf_range(1.0, 13.0) * taille
		_boules.append(Vector4(place.x, place.y, randf_range(8.0, 14.0) * taille, randf_range(0.0, 0.2)))
	for i in ceili(12.0 * taille):
		_etincelles.append(Vector2.from_angle(randf() * TAU) * randf_range(18.0, 42.0) * sqrt(taille))
	halo.scale = Vector2.ONE * 110.0 * taille / halo.texture.get_width()
	reset_physics_interpolation()
	show()


## Renvoie faux quand l'explosion est terminée.
func avancer(delta: float, recul: float) -> bool:
	position.x -= recul
	_temps += delta
	halo.modulate.a = maxf(0.0, 1.0 - _temps / _duree * 1.6)
	var image := int(_temps * IMAGES_PAR_SECONDE)
	if image != _image:
		_image = image
		queue_redraw()
	return _temps < _duree


func _draw() -> void:
	var avance := clampf(_temps / _duree, 0.0, 1.0)
	# Couche par couche, pour que les boules se fondent en un seul nuage de feu.
	for boule in _boules:
		_fumee(boule, avance)
	for i in range(FEU.size() - 1, -1, -1):
		for boule in _boules:
			_feu(boule, avance, i)
	for etincelle in _etincelles:
		if avance < 0.85:
			var place := (etincelle * (1.0 - pow(1.0 - avance, 2.0))).round()
			var cote := 2.0 if avance < 0.5 else 1.0
			draw_rect(Rect2(place, Vector2(cote, cote)), FEU[1] if avance < 0.5 else FEU[2])


## Âge d'une boule, de 0 (naissance) à 1 (fin), ou -1 si elle n'est pas encore née.
func _age(boule: Vector4, avance: float) -> float:
	return -1.0 if avance < boule.w else (avance - boule.w) / (1.0 - boule.w)


## La fumée grossit, monte et s'efface.
func _fumee(boule: Vector4, avance: float) -> void:
	var age := _age(boule, avance)
	if age >= 0.0:
		var centre := Vector2(boule.x, boule.y) * (0.6 + 0.7 * age) + Vector2(0, -10.0 * age * _taille)
		_disque(centre, boule.z * (0.7 + 0.4 * age), Color(FUMEE, 0.6 * (1.0 - age)))


## Le cœur blanc disparaît d'abord, puis le jaune, puis l'orange.
func _feu(boule: Vector4, avance: float, couche: int) -> void:
	var age := _age(boule, avance)
	if age >= 0.0:
		var rayon := boule.z * sin(PI * minf(age * 1.1 + 0.3, 1.0))
		rayon = rayon * (0.4 + 0.2 * couche) - age * (FEU.size() - 1 - couche) * 3.0 * _taille
		_disque(Vector2(boule.x, boule.y) * (0.5 + 0.5 * age), rayon, FEU[couche])


func _disque(centre: Vector2, rayon: float, couleur: Color) -> void:
	var milieu := centre.round()
	for y in range(-floori(rayon), floori(rayon) + 1):
		var demi := roundf(sqrt(maxf(rayon * rayon - y * y, 0.0)))
		if demi > 0.0:
			draw_rect(Rect2(milieu.x - demi, milieu.y + y, demi * 2.0, 1.0), couleur)
