extends Button
## Allume ou coupe la musique ou les effets.

@export_enum("musique", "effets") var quoi := "musique"
@export var titre := "MUSIQUE"


func _ready() -> void:
	pressed.connect(_changer)
	visibility_changed.connect(_afficher)
	_afficher()


func _changer() -> void:
	Sauvegarde.set(quoi, not Sauvegarde.get(quoi))
	Sauvegarde.enregistrer()
	Sons.appliquer_options()
	Sons.jouer("clic")
	_afficher()


func _afficher() -> void:
	text = "%s : %s" % [titre, "OUI" if Sauvegarde.get(quoi) else "NON"]
