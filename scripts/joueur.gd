class_name Joueur
extends Node2D
## L'avion : maintenir pour monter, relâcher pour descendre.

var reglages: Reglages
var vitesse_verticale := 0.0
var vitesse_defilement := 0.0

@onready var flamme: Flamme = $Flamme
@onready var fumee: CPUParticles2D = $Fumee


func _physics_process(delta: float) -> void:
	# « just_pressed » rattrape un appui très court, tombé entre deux pas de physique.
	var monte := Input.is_action_pressed("monter") or Input.is_action_just_pressed("monter")
	var acceleration := -reglages.montee if monte else reglages.chute
	var vmax := reglages.vitesse_verticale_max
	vitesse_verticale = clampf(vitesse_verticale + acceleration * delta, -vmax, vmax)

	position.y += vitesse_verticale * delta
	if position.y <= reglages.plafond or position.y >= reglages.sol:
		position.y = clampf(position.y, reglages.plafond, reglages.sol)
		vitesse_verticale = 0.0

	var angle := deg_to_rad(reglages.inclinaison_max) * vitesse_verticale / vmax
	rotation = lerp_angle(rotation, angle, 1.0 - exp(-reglages.inclinaison_reactivite * delta))

	flamme.pousse = monte
	# La fumée reste sur place dans le décor : elle recule donc à la vitesse du défilement.
	fumee.initial_velocity_min = vitesse_defilement * 0.9
	fumee.initial_velocity_max = vitesse_defilement
