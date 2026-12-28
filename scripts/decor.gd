class_name Decor
extends Node2D
## Décor sans fin en plusieurs plans : plus un plan est proche, plus il défile vite.

## Ce qui dépasse de l'écran, pour ne pas voir de trou quand il tremble. Les images l'ont déjà en haut et en bas.
const MARGE := 10.0

var _avant := 0.0
var _maintenant := 0.0
var _vitesses: Array[float] = []

@onready var _plans: Array[Parallax2D] = [$Plan0, $Plan1, $Plan2, $Plan3]
@onready var _vignette: Sprite2D = $Vignette


func montrer(univers: Univers) -> void:
	_vitesses = univers.vitesses
	for i in _plans.size():
		var image: Sprite2D = _plans[i].get_child(0)
		image.texture = univers.plans[i]
		image.position = Vector2(-MARGE, -MARGE)
		_plans[i].repeat_size = Vector2(image.texture.get_width(), 0.0)
	_placer()


func avancer(distance: float) -> void:
	_avant = _maintenant
	_maintenant = distance


func _process(_delta: float) -> void:
	_placer()


func _placer() -> void:
	# Position entre deux pas de physique, pour un défilement fluide sur tous les écrans.
	var distance := lerpf(_avant, _maintenant, Engine.get_physics_interpolation_fraction())
	for i in _vitesses.size():
		var largeur := _plans[i].repeat_size.x
		_plans[i].scroll_offset.x = -fposmod(distance * _vitesses[i], largeur)
	var ecran := get_viewport_rect().size.x
	_vignette.position = Vector2(ecran / 2.0, 135.0)
	_vignette.scale = Vector2(ecran + MARGE * 2.0, 270.0 + MARGE * 2.0) / _vignette.texture.get_size()
