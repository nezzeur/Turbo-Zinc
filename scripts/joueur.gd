class_name Joueur
extends Node2D
## L'avion : maintenir pour monter, relâcher pour descendre.

const REBOND := 0.35
const BOUCHE := Vector2(38, -6)

var reglages: Reglages
var vitesse_verticale := 0.0
var touche := false
var bouclier := false:
	set(valeur):
		bouclier = valeur
		bulle.visible = valeur

## Temps restant sans rien craindre, après avoir perdu le bouclier.
var repit := 0.0

# Zones un peu plus petites que l'image, pour pardonner les frôlements : la luge et le pilote.
var _zones: Array[Zone] = [
	Zone.new(Vector2(-28, 8), Vector2(24, 7), 5.0),
	Zone.new(Vector2(-6, 6), Vector2(-5, -13), 7.0),
]

@onready var image: Sprite2D = $Image
@onready var flamme: Flamme = $Flamme
@onready var fumee: CPUParticles2D = $Fumee
@onready var eclair: Eclair = $Eclair
@onready var bulle: Node2D = $Bulle


func equiper(avion: Article, tenue: Article) -> void:
	image.texture = Catalogue.image_heros(avion, tenue)
	bouclier = avion.bouclier_au_depart


func avancer(delta: float, vitesse_defilement: float) -> void:
	# « just_pressed » rattrape un appui très court, tombé entre deux pas de physique.
	var monte := not touche and (Input.is_action_pressed("monter") or Input.is_action_just_pressed("monter"))
	deplacer(delta, monte)
	flamme.pousse = monte
	repit = maxf(repit - delta, 0.0)
	# L'avion clignote tant qu'il ne craint rien.
	modulate.a = 0.35 if fmod(repit, 0.16) > 0.08 else 1.0
	# La fumée reste sur place dans le décor : elle recule donc à la vitesse du défilement.
	fumee.initial_velocity_min = vitesse_defilement * 0.9
	fumee.initial_velocity_max = vitesse_defilement


func deplacer(delta: float, monte: bool) -> void:
	var acceleration := -reglages.montee if monte else reglages.chute
	var vmax := reglages.vitesse_verticale_max
	vitesse_verticale = clampf(vitesse_verticale + acceleration * delta, -vmax, vmax)

	position.y += vitesse_verticale * delta
	if position.y <= reglages.plafond or position.y >= reglages.sol:
		position.y = clampf(position.y, reglages.plafond, reglages.sol)
		# Après le choc, l'avion rebondit un peu sur le sol.
		vitesse_verticale *= -REBOND if touche else 0.0

	var angle := deg_to_rad(reglages.inclinaison_max) * vitesse_verticale / vmax
	rotation = lerp_angle(rotation, angle, 1.0 - exp(-reglages.inclinaison_reactivite * delta))


## Le bout du canon, d'où partent les balles.
func bouche() -> Vector2:
	return transform * BOUCHE


func zones() -> Array[Zone]:
	var resultat: Array[Zone] = []
	for zone in _zones:
		resultat.append(zone.placee(transform))
	return resultat


## Le moteur est cassé : plus de flamme, une fumée noire, et l'avion tombe.
func casser() -> void:
	touche = true
	flamme.hide()
	fumee.modulate = Color(0.35, 0.33, 0.38)
