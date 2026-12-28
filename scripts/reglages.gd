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

@export_group("Distance")
## Nombre de pixels qui font un mètre au compteur.
@export var pixels_par_metre := 10.0

@export_group("Obstacles")
## Temps tranquille au début de la partie (secondes).
@export var pause_depart := 2.0
## Temps entre deux obstacles quand le jeu est lent (secondes).
@export var pause_max := 1.2
## Temps entre deux obstacles quand le jeu est à fond (secondes).
@export var pause_min := 0.8
## Vitesse des arcs tournants (degrés par seconde).
@export var arc_rotation := 70.0
## Distance à partir de laquelle arrivent les arcs en diagonale (mètres).
@export var metres_diagonales := 150.0
## Distance à partir de laquelle arrivent les missiles (mètres).
@export var metres_missiles := 300.0
## Distance à partir de laquelle arrivent les arcs tournants (mètres).
@export var metres_tournants := 500.0

@export_group("Missiles")
## Durée de l'alerte au bord de l'écran (secondes).
@export var missile_alerte := 1.4
## Fin de l'alerte pendant laquelle le missile ne vise plus (secondes).
@export var missile_verrouillage := 0.45
## Rapidité avec laquelle l'alerte suit l'avion (plus grand = plus précis).
@export var missile_suivi := 4.0
## Vitesse du missile, en plus de celle du décor (px/s).
@export var missile_vitesse := 230.0
## Temps entre deux missiles d'une même salve (secondes).
@export var missile_ecart := 0.7

@export_group("Choc")
## Petite pause au moment du choc (secondes).
@export var choc_pause := 0.09
## Temps entre le choc et l'écran de fin (secondes).
@export var choc_duree := 1.3

@export_group("Tirs")
## Nombre de balles par seconde.
@export var tirs_par_seconde := 6.5
## Vitesse des balles à l'écran (px/s).
@export var balle_vitesse := 460.0

@export_group("Ennemis")
## Distance à partir de laquelle arrivent les avions ennemis (mètres).
@export var metres_ennemis := 200.0
## Nombre de balles pour abattre un ennemi.
@export var ennemi_vie := 3
## Vitesse d'un ennemi, en plus de celle du décor (px/s).
@export var ennemi_vitesse := 40.0
## Hauteur maximale de ses vagues, vers le haut comme vers le bas (px).
@export var ennemi_ondulation := 34.0

@export_group("Secousses")
## Tremblement quand un ennemi explose (px). 0 pour l'enlever.
@export var secousse_ennemi := 2.0
## Tremblement quand l'avion est touché (px). 0 pour l'enlever.
@export var secousse_choc := 6.0
## Durée d'un tremblement (secondes).
@export var secousse_duree := 0.4
## Petite pause quand un ennemi explose (secondes).
@export var ennemi_pause := 0.035

@export_group("Pièces")
## Chance d'avoir des pièces entre deux obstacles (0 à 1).
@export var pieces_chance := 0.65

@export_group("Bonus")
## Distance du premier bonus (mètres).
@export var bonus_premier := 120.0
## Distance entre deux bonus (mètres).
@export var bonus_ecart := 250.0
## Durée du tir triple (secondes).
@export var triple_duree := 8.0
## Angle entre les balles du tir triple (degrés).
@export var triple_angle := 8.0
## Durée de l'aimant (secondes).
@export var aimant_duree := 10.0
## Distance à laquelle l'aimant attire les pièces (px).
@export var aimant_portee := 120.0
## Temps pendant lequel on ne craint rien après avoir perdu le bouclier (secondes).
@export var bouclier_repit := 1.6

@export_group("Voyage")
## Univers de départ, pour tester : 0 hangar, 1 océan, 2 ville, 3 espace, 4 désert.
@export_range(0, 4) var univers_depart := 0
## Distance à parcourir dans un univers avant son boss (mètres).
@export var boss_ecart := 2000.0

@export_group("Boss")
## Nombre de balles pour abattre le premier boss.
@export var boss_vie := 60
## Balles en plus pour chaque boss suivant.
@export var boss_vie_en_plus := 15
## Repos entre deux attaques (secondes).
@export var boss_repos := 1.1
## Vitesse des tirs du boss (px/s).
@export var obus_vitesse := 150.0
## Vitesse du boss quand il fonce (px/s).
@export var boss_charge := 480.0
## Hauteur du trou dans un rideau de tirs (px).
@export var rideau_trou := 90.0
## Temps entre deux bonus pendant un combat (secondes).
@export var boss_bonus := 11.0
