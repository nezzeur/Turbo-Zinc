class_name Univers
extends Resource
## Tout ce qui change d'un univers à l'autre : décor, ennemis, boss, météo.

enum Meteo { AUCUNE, PLUIE, SABLE }
enum Attaque { EVENTAIL, RIDEAU, MISSILES, CHARGE }

@export var nom := ""
## Du plus lointain au plus proche.
@export var plans: Array[Texture2D] = []
## Vitesse de chaque plan : 0 = immobile, 1 = comme les obstacles.
@export var vitesses: Array[float] = []
@export var ennemi: Texture2D
@export var boss: Texture2D
@export var attaques: Array[Attaque] = []
@export var meteo := Meteo.AUCUNE
@export var musique: AudioStream
