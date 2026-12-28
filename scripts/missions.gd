extends Node
## Trois missions en cours. Une mission réussie rapporte des pièces, puis une autre la remplace.

signal reussie(texte: String, prix: int)

const NOMBRE := 3
## « partie » : il faut réussir en une seule partie. Sinon, le progrès s'ajoute d'une partie à l'autre.
const LISTE: Array[Dictionary] = [
	{texte = "VOLE %d M EN UNE PARTIE", quoi = "metres", but = 300, partie = true, prix = 40},
	{texte = "RAMASSE %d PIÈCES", quoi = "pieces", but = 60, partie = false, prix = 40},
	{texte = "PRENDS %d BONUS", quoi = "bonus", but = 3, partie = false, prix = 40},
	{texte = "ABATS %d ENNEMIS", quoi = "ennemis", but = 10, partie = false, prix = 60},
	{texte = "RAMASSE %d PIÈCES EN UNE PARTIE", quoi = "pieces", but = 80, partie = true, prix = 80},
	{texte = "VOLE %d M EN UNE PARTIE", quoi = "metres", but = 1000, partie = true, prix = 100},
	{texte = "ABATS %d ENNEMIS EN UNE PARTIE", quoi = "ennemis", but = 12, partie = true, prix = 120},
	{texte = "PRENDS %d BONUS EN UNE PARTIE", quoi = "bonus", but = 4, partie = true, prix = 100},
	{texte = "BATS %d BOSS", quoi = "boss", but = 1, partie = false, prix = 200},
	{texte = "RAMASSE %d PIÈCES", quoi = "pieces", but = 500, partie = false, prix = 150},
	{texte = "VOLE %d M EN UNE PARTIE", quoi = "metres", but = 2500, partie = true, prix = 250},
	{texte = "ABATS %d ENNEMIS", quoi = "ennemis", but = 80, partie = false, prix = 200},
	{texte = "BATS %d BOSS EN UNE PARTIE", quoi = "boss", but = 2, partie = true, prix = 400},
]

var _partie := {}


func nouvelle_partie() -> void:
	_partie = {}
	remplacer()
	for mission in Sauvegarde.missions:
		if modele(mission).partie:
			mission.progres = 0


## Remplace les missions réussies par les suivantes.
func remplacer() -> void:
	var en_cours := Sauvegarde.missions
	for i in NOMBRE:
		if i >= en_cours.size():
			en_cours.append(_suivante())
		elif en_cours[i].reussie:
			en_cours[i] = _suivante()
	en_cours.resize(NOMBRE)


func compter(quoi: String, nombre := 1) -> void:
	_partie[quoi] = _partie.get(quoi, 0) + nombre
	for mission in Sauvegarde.missions:
		var detail := modele(mission)
		if mission.reussie or detail.quoi != quoi:
			continue
		mission.progres = mini(_partie[quoi] if detail.partie else mission.progres + nombre, but(mission))
		if mission.progres >= but(mission):
			mission.reussie = true
			Sauvegarde.pieces += prix(mission)
			reussie.emit(texte(mission), prix(mission))


func modele(mission: Dictionary) -> Dictionary:
	return LISTE[mission.numero % LISTE.size()]


## Une fois la liste finie, elle recommence avec des buts et des prix plus grands.
func but(mission: Dictionary) -> int:
	return modele(mission).but * (1 + mission.numero / LISTE.size())


func prix(mission: Dictionary) -> int:
	return modele(mission).prix * (1 + mission.numero / LISTE.size())


func texte(mission: Dictionary) -> String:
	return modele(mission).texte % but(mission)


func _suivante() -> Dictionary:
	var numero: int = Sauvegarde.prochaine_mission
	Sauvegarde.prochaine_mission += 1
	return {numero = numero, progres = 0, reussie = false}
