extends SceneTree
## Vérifie les missions, sans toucher à la vraie sauvegarde.
## godot --headless --path . --script res://tests/missions.gd

var echecs := 0


func _initialize() -> void:
	_lancer.call_deferred()


func _lancer() -> void:
	var s: Node = root.get_node("Sauvegarde")
	var m: Node = root.get_node("Missions")
	s.chemin = "user://test_missions.cfg"
	s.charger()
	m.nouvelle_partie()
	_attendre("trois missions", s.missions.size() == 3)
	m.compter("metres", 200)
	m.compter("pieces", 20)
	m.nouvelle_partie()
	_attendre("« en une partie » repart de zéro, le reste continue", s.missions[0].progres == 0 and s.missions[1].progres == 20)
	m.compter("metres", 350)
	_attendre("réussie et payée", s.missions[0].reussie and s.pieces == 40 and s.missions[0].progres == 300)
	m.compter("metres", 350)
	_attendre("payée une seule fois", s.pieces == 40)
	m.nouvelle_partie()
	_attendre("remplacée", s.missions[0].numero == 3 and not s.missions[0].reussie)
	var vues := {}
	for tour in 40:
		m.nouvelle_partie()
		for mission: Dictionary in s.missions:
			vues[mission.numero] = m.texte(mission)
		for quoi: String in ["metres", "pieces", "bonus", "ennemis", "boss"]:
			m.compter(quoi, 100000)
	_attendre("toute la liste, puis ça recommence en plus dur", vues.size() > m.LISTE.size() and vues[13] == "VOLE 600 M EN UNE PARTIE")
	print("ECHECS : %d" % echecs)
	quit(1 if echecs else 0)


func _attendre(nom: String, bon: bool) -> void:
	echecs += 0 if bon else 1
	print("%s : %s" % ["ok" if bon else "RATE", nom])
