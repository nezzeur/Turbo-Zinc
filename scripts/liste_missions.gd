class_name ListeMissions
extends VBoxContainer
## Les trois missions en cours, avec leur progrès et leur récompense.

const PIECE := preload("res://sprites/piece_0.png")
const OR := Color(1, 0.82, 0.23)
const VERT := Color(0.55, 1, 0.6)


func actualiser() -> void:
	for enfant in get_children():
		remove_child(enfant)
		enfant.queue_free()
	for mission in Sauvegarde.missions:
		_ligne(mission)


func _ligne(mission: Dictionary) -> void:
	var ligne := HBoxContainer.new()
	ligne.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(ligne)
	var gauche := VBoxContainer.new()
	gauche.mouse_filter = MOUSE_FILTER_IGNORE
	gauche.size_flags_horizontal = SIZE_EXPAND_FILL
	gauche.add_theme_constant_override("separation", 1)
	ligne.add_child(gauche)
	var texte := Label.new()
	texte.text = Missions.texte(mission)
	gauche.add_child(texte)
	var barre := ProgressBar.new()
	barre.mouse_filter = MOUSE_FILTER_IGNORE
	barre.show_percentage = false
	barre.custom_minimum_size.y = 5.0
	barre.max_value = Missions.but(mission)
	barre.value = mission.progres
	gauche.add_child(barre)
	var droite := Label.new()
	droite.custom_minimum_size.x = 34.0
	droite.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	droite.size_flags_vertical = SIZE_SHRINK_CENTER
	if mission.reussie:
		texte.modulate = VERT
		droite.modulate = VERT
		droite.text = "+%d" % Missions.prix(mission)
	else:
		droite.modulate = OR
		droite.text = str(Missions.prix(mission))
	ligne.add_child(droite)
	var piece := TextureRect.new()
	piece.mouse_filter = MOUSE_FILTER_IGNORE
	piece.texture = PIECE
	piece.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	ligne.add_child(piece)
