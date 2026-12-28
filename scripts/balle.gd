class_name Balle
extends Node2D
## Une balle. Sa position est celle de sa pointe, son allure vient de l'arme.

var vitesse := Vector2.ZERO
var arme: Article:
	set(valeur):
		if arme != valeur:
			arme = valeur
			queue_redraw()


func zone() -> Zone:
	return Zone.new(Vector2(-arme.taille_balle.x, 0), Vector2.ZERO, arme.taille_balle.y / 2.0).placee(transform)


func _draw() -> void:
	var taille := Vector2(arme.taille_balle)
	var haut := floorf(taille.y / 2.0)
	draw_rect(Rect2(-taille.x, -haut, taille.x, taille.y), arme.couleur)
	if taille.y > 4.0:
		# Un gros boulet : coins arrondis et reflet.
		draw_rect(Rect2(-taille.x - 1.0, -haut + 2.0, taille.x + 2.0, taille.y - 4.0), arme.couleur)
		draw_rect(Rect2(-taille.x + 2.0, -haut + 1.0, 3.0, 2.0), arme.coeur)
	else:
		draw_rect(Rect2(1.0 - taille.x, 0, taille.x, 1), arme.coeur)
