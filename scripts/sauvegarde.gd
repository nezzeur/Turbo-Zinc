extends Node
## Garde les pièces et le record entre deux parties, dans user://.

const SECTION := "joueur"

var chemin := "user://sauvegarde.cfg"
var pieces := 0
var record := 0


func _ready() -> void:
	charger()


func charger() -> void:
	pieces = 0
	record = 0
	var fichier := ConfigFile.new()
	# Si le fichier est abîmé, on reprend la copie de la fois d'avant.
	for essai: String in [chemin, chemin + ".bak"]:
		if FileAccess.file_exists(essai) and fichier.load(essai) == OK and fichier.has_section(SECTION):
			pieces = maxi(0, int(fichier.get_value(SECTION, "pieces", 0)))
			record = maxi(0, int(fichier.get_value(SECTION, "record", 0)))
			return


## Écrit d'abord à côté, puis remplace : une coupure au mauvais moment ne perd rien.
func enregistrer() -> void:
	var fichier := ConfigFile.new()
	fichier.set_value(SECTION, "pieces", pieces)
	fichier.set_value(SECTION, "record", record)
	var erreur := fichier.save(chemin + ".tmp")
	if erreur == OK:
		if FileAccess.file_exists(chemin):
			DirAccess.rename_absolute(chemin, chemin + ".bak")
		erreur = DirAccess.rename_absolute(chemin + ".tmp", chemin)
	if erreur != OK:
		push_warning("Sauvegarde impossible : %s" % error_string(erreur))
