class_name Arc
extends Node2D
## Arc électrique entre deux embouts. Angle 0 = vertical.

const EMBOUT := preload("res://sprites/arc_embout.png")
const DECALAGE_EMBOUT := Vector2(-8, -4)
const RAYON := 4.0
const IMAGES_PAR_SECONDE := 15.0
const COULEURS: Array[Color] = [Color("ff7a1a"), Color("ffd23a"), Color("ffffff")]
const EPAISSEURS: Array[float] = [4.0, 2.0, 1.0]
const ECARTS: Array[float] = [3.2, 4.0, 2.4]

var longueur := 80.0
## Radians par seconde, 0 pour un arc fixe.
var vitesse_rotation := 0.0

var _attente := 0.0

@onready var halo: Sprite2D = $Halo


func placer(centre: Vector2, p_longueur: float, angle := 0.0, p_vitesse_rotation := 0.0) -> void:
	position = centre
	longueur = p_longueur
	rotation = angle
	vitesse_rotation = p_vitesse_rotation
	halo.scale = Vector2(48.0, longueur + 40.0) / halo.texture.get_size()
	reset_physics_interpolation()
	show()
	queue_redraw()


func avancer(delta: float, recul: float) -> void:
	position.x -= recul
	rotation += vitesse_rotation * delta


func zone() -> Zone:
	var demi := Vector2(0.0, longueur / 2.0)
	return Zone.new(-demi, demi, RAYON).placee(transform)


## Distance entre le centre et le point le plus à droite (ou à gauche), embouts compris.
func demi_largeur() -> float:
	var portee := longueur / 2.0 + 12.0
	return portee if vitesse_rotation != 0.0 else maxf(absf(sin(rotation)) * portee, 12.0)


func _process(delta: float) -> void:
	if not visible:
		return
	_attente -= delta
	if _attente <= 0.0:
		_attente = 1.0 / IMAGES_PAR_SECONDE
		halo.modulate.a = randf_range(0.75, 1.0)
		queue_redraw()


func _draw() -> void:
	var demi := longueur / 2.0
	var morceaux := maxi(2, roundi(longueur / 5.0))
	for couche in COULEURS.size():
		var points := PackedVector2Array()
		for i in morceaux + 1:
			var ecart := 0.0 if i == 0 or i == morceaux else randf_range(-ECARTS[couche], ECARTS[couche])
			points.append(Vector2(ecart, lerpf(-demi, demi, float(i) / morceaux)))
		draw_polyline(points, COULEURS[couche], EPAISSEURS[couche])
	draw_set_transform(Vector2(0.0, demi))
	draw_texture(EMBOUT, DECALAGE_EMBOUT)
	draw_set_transform(Vector2(0.0, -demi), PI)
	draw_texture(EMBOUT, DECALAGE_EMBOUT)
