class_name Transition
extends Node2D
## Un grand nuage traverse l'écran. Quand il le cache en entier, on change de décor derrière.

signal couvert
signal finie

const BORD := preload("res://sprites/nuage_bord.png")
const MILIEU := preload("res://sprites/nuage_milieu.png")
const HAUT := -10.0
## Dans l'image du bord, le milieu commence ici.
const RACCORD := 120.0
const VITESSE := 900.0
const MARGE := 220.0

var en_cours := false

var _x := 0.0
var _longueur := 0.0
var _change := false


func lancer(largeur: float) -> void:
	en_cours = true
	_change = false
	_x = largeur
	_longueur = largeur + MARGE
	position.x = _x
	reset_physics_interpolation()
	show()
	queue_redraw()


func avancer(delta: float) -> void:
	if not en_cours:
		return
	_x -= VITESSE * delta
	position.x = _x
	if not _change and _x + RACCORD < -20.0:
		_change = true
		couvert.emit()
	if _x + RACCORD * 2.0 + _longueur < -20.0:
		en_cours = false
		hide()
		finie.emit()


func _draw() -> void:
	var x := 0.0
	while x < _longueur:
		var morceau := minf(MILIEU.get_width(), _longueur - x)
		draw_texture_rect_region(MILIEU, Rect2(RACCORD + x, HAUT, morceau, MILIEU.get_height()),
				Rect2(0.0, 0.0, morceau, MILIEU.get_height()))
		x += morceau
	draw_texture(BORD, Vector2(0.0, HAUT))
	# Le même bord, retourné, à l'autre bout.
	draw_set_transform(Vector2(RACCORD * 2.0 + _longueur, 0.0), 0.0, Vector2(-1.0, 1.0))
	draw_texture(BORD, Vector2(0.0, HAUT))
