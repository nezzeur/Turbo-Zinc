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
	_achats(s)
	s.free()
	_nettoyer()
	print("ECHECS : %d" % echecs)
	quit(1 if echecs else 0)


func _achats(s: Node) -> void:
	_nettoyer()
	s.charger()
	var canon := Catalogue.trouver("canon")
	var triple := Catalogue.trouver("duree_triple")
	s.pieces = 399
	_attendre("achat trop cher refusé", not s.acheter(canon) and s.pieces == 399 and not s.possede(canon))
	s.pieces = 2000
	_attendre("achat du canon", s.acheter(canon) and s.pieces == 1600 and s.choisi(Article.Type.ARME) == canon)
	_attendre("pas deux fois", not s.acheter(canon) and s.pieces == 1600)
	for i in 3:
		s.acheter(triple)
	_attendre("amélioration au maximum", s.pieces == 400 and s.gain("duree_triple") == 6.0 and not s.acheter(triple))
	s.missions.assign([{numero = 4, progres = 7, reussie = false}])
	s.musique = false
	s.enregistrer()
	s.possessions = {}
	s.charger()
	_attendre("tout est relu", s.choisi(Article.Type.ARME) == canon and s.niveau(triple) == 3 and not s.musique \
			and s.missions.size() == 1 and s.missions[0].progres == 7)
	_ecrire('[joueur]\npieces="beaucoup"\nrecord=5\npossessions={"canon": "oui", "rien": 3, "laser": 99}\n'
			+ 'equipement={0: "canon", 1: "laser", 2: "or", 9: "luge"}\nmissions=[4, {"numero": "a"}]\n')
	s.charger()
	_attendre("valeurs bizarres ignorées", s.pieces == 0 and s.record == 5 and s.missions.is_empty() \
			and s.choisi(Article.Type.AVION).id == "luge" and s.choisi(Article.Type.ARME).id == "laser" \
			and s.choisi(Article.Type.TENUE).id == "classique" and s.niveau(Catalogue.trouver("laser")) == 1)


func _attendre(nom: String, bon: bool) -> void:
	echecs += 0 if bon else 1
	print("%s : %s" % ["ok" if bon else "RATE", nom])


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
