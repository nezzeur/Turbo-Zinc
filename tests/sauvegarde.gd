extends SceneTree
## Vérifie la sauvegarde, dans un fichier à part pour ne pas toucher à la vraie.
## godot --headless --path . --script res://tests/sauvegarde.gd

const CHEMIN := "user://test_sauvegarde.cfg"

var echecs := 0


func _initialize() -> void:
	_lancer.call_deferred()


func _lancer() -> void:
	_nettoyer()
	var s: Node = load("res://scripts/sauvegarde.gd").new()
	s.chemin = CHEMIN
	s.charger()
	_verifier("aucun fichier", s, 0, 0)
	s.pieces = 86
	s.record = 1240
	s.enregistrer()
	s.pieces = 0
	s.charger()
	_verifier("relecture", s, 86, 1240)
	s.pieces = 100
	s.enregistrer()
	_ecrire("n'importe quoi [[[")
	s.charger()
	_verifier("fichier abîmé, copie reprise", s, 86, 1240)
	_ecrire("")
	s.charger()
	_verifier("fichier vide, copie reprise", s, 86, 1240)
	DirAccess.remove_absolute(CHEMIN)
	s.charger()
	_verifier("fichier disparu, copie reprise", s, 86, 1240)
	s.free()
	_nettoyer()
	print("ECHECS : %d" % echecs)
	quit(1 if echecs else 0)


func _verifier(nom: String, s: Node, pieces: int, record: int) -> void:
	var bon: bool = s.pieces == pieces and s.record == record
	echecs += 0 if bon else 1
	print("%s : %s (%d pièces, record %d)" % ["ok" if bon else "RATE", nom, s.pieces, s.record])


func _ecrire(texte: String) -> void:
	var fichier := FileAccess.open(CHEMIN, FileAccess.WRITE)
	fichier.store_string(texte)
	fichier.close()


func _nettoyer() -> void:
	for fin: String in ["", ".bak", ".tmp"]:
		if FileAccess.file_exists(CHEMIN + fin):
			DirAccess.remove_absolute(CHEMIN + fin)
