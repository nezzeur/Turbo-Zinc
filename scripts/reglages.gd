class_name Reglages
extends Resource
## Toutes les valeurs à ajuster en jouant. Elles se changent dans res://reglages.tres.

@export_group("Avion")
## Accélération vers le haut quand on maintient (px/s²).
@export var montee := 875.0
## Accélération vers le bas quand on relâche (px/s²).
@export var chute := 675.0
## Vitesse verticale maximale, en montée comme en descente (px/s).
@export var vitesse_verticale_max := 215.0
## Inclinaison de l'avion à la vitesse verticale maximale (degrés).
@export var inclinaison_max := 14.0
## Rapidité avec laquelle l'avion s'incline (plus grand = plus nerveux).
@export var inclinaison_reactivite := 12.0

@export_group("Défilement")
## Vitesse du décor au départ (px/s).
@export var defilement_depart := 150.0
## Vitesse du décor la plus rapide (px/s).
@export var defilement_max := 290.0
## Vitesse gagnée chaque seconde (px/s²).
@export var defilement_acceleration := 1.5

@export_group("Limites")
## Hauteur la plus haute pour le centre de l'avion (px depuis le haut).
@export var plafond := 36.0
## Hauteur la plus basse pour le centre de l'avion (px depuis le haut).
@export var sol := 212.0
