class_name Article
extends Resource
## Un objet de la boutique : avion, arme, tenue ou amélioration.

enum Type { AVION, ARME, TENUE, AMELIORATION }

@export var id := ""
@export var nom := ""
@export_multiline var description := ""
@export var type := Type.AVION
## Prix de chaque niveau. Vide = offert au départ.
@export var prix: Array[int] = []
## Icône. Inutile pour les avions et les tenues, qui montrent le héros.
@export var image: Texture2D

@export_group("Avion")
@export var bouclier_au_depart := false
## Distance à laquelle les pièces sont toujours attirées (px).
@export var aimant := 0.0

@export_group("Arme")
## 1 = la cadence de reglages.tres, 2 = deux fois plus vite.
@export var cadence := 1.0
@export var degats := 1
## 1 = la vitesse des balles de reglages.tres.
@export var rapidite := 1.0
@export var taille_balle := Vector2i(10, 3)
@export var couleur := Color("ff8a1e")
@export var coeur := Color("fff7c2")
@export var son := "tir"

@export_group("Amélioration")
## Secondes gagnées à chaque niveau.
@export var gain := 0.0
