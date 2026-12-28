extends Node
## Garde les pièces, le record, les achats, les missions et les options entre deux parties, dans user://.

const SECTION := "joueur"
const DEPART := {
	Article.Type.AVION: "luge",
	Article.Type.ARME: "mitrailleuse",
	Article.Type.TENUE: "classique",
}

var chemin := "user://sauvegarde.cfg"
var pieces := 0
var record := 0
## Niveau de chaque article acheté.
var possessions := {}
## Article choisi pour chaque type.
var equipement := {}
## Missions en cours : numéro dans la liste, progrès, réussie ou non.
var missions: Array[Dictionary] = []
var prochaine_mission := 0
var musique := true
var effets := true


func _ready() -> void:
	charger()


func charger() -> void:
	var fichier := ConfigFile.new()
	# Si le fichier est abîmé, on reprend la copie de la fois d'avant.
	for essai: String in [chemin, chemin + ".bak"]:
		if FileAccess.file_exists(essai) and fichier.load(essai) == OK and fichier.has_section(SECTION):
			break
		fichier = ConfigFile.new()
	pieces = maxi(0, _lire(fichier, "pieces", 0))
	record = maxi(0, _lire(fichier, "record", 0))
	musique = _lire(fichier, "musique", true)
	effets = _lire(fichier, "effets", true)
	prochaine_mission = maxi(0, _lire(fichier, "prochaine_mission", 0))
	possessions = {}
	var achats: Dictionary = _lire(fichier, "possessions", {})
	for id: Variant in achats:
		var article := Catalogue.trouver(str(id))
		if article and achats[id] is int:
			possessions[article.id] = clampi(achats[id], 0, article.prix.size())
	equipement = DEPART.duplicate()
	var choix: Dictionary = _lire(fichier, "equipement", {})
	for type: Variant in choix:
		var article := Catalogue.trouver(str(choix[type]))
		if article and equipement.has(type) and article.type == type and possede(article):
			equipement[type] = article.id
	missions.clear()
	for mission: Variant in _lire(fichier, "missions", []):
		if mission is Dictionary and mission.get("numero") is int and mission.get("progres") is int \
				and mission.get("reussie") is bool and mission.numero >= 0:
			missions.append(mission)


## Écrit d'abord à côté, puis remplace : une coupure au mauvais moment ne perd rien.
func enregistrer() -> void:
	var fichier := ConfigFile.new()
	for nom: String in ["pieces", "record", "possessions", "equipement", "prochaine_mission", "musique", "effets"]:
		fichier.set_value(SECTION, nom, get(nom))
	fichier.set_value(SECTION, "missions", Array(missions, TYPE_NIL, "", null))
	var erreur := fichier.save(chemin + ".tmp")
	if erreur == OK:
		if FileAccess.file_exists(chemin):
			DirAccess.rename_absolute(chemin, chemin + ".bak")
		erreur = DirAccess.rename_absolute(chemin + ".tmp", chemin)
	if erreur != OK:
		push_warning("Sauvegarde impossible : %s" % error_string(erreur))


func niveau(article: Article) -> int:
	return possessions.get(article.id, 0)


func possede(article: Article) -> bool:
	return article.prix.is_empty() or niveau(article) > 0


## Prix du prochain niveau, ou -1 s'il n'y a plus rien à acheter.
func prix(article: Article) -> int:
	var n := niveau(article)
	return article.prix[n] if n < article.prix.size() else -1


## Renvoie faux s'il n'y a pas assez de pièces ou plus rien à acheter.
func acheter(article: Article) -> bool:
	var cout := prix(article)
	if cout < 0 or cout > pieces:
		return false
	pieces -= cout
	possessions[article.id] = niveau(article) + 1
	choisir(article)
	return true


func choisir(article: Article) -> void:
	if equipement.has(article.type) and possede(article):
		equipement[article.type] = article.id
	enregistrer()


func choisi(type: Article.Type) -> Article:
	return Catalogue.trouver(equipement[type])


## Secondes gagnées grâce à une amélioration.
func gain(id: String) -> float:
	var article := Catalogue.trouver(id)
	return article.gain * niveau(article)


## Une valeur du mauvais type est remplacée par la valeur par défaut.
func _lire(fichier: ConfigFile, nom: String, defaut: Variant) -> Variant:
	var valeur: Variant = fichier.get_value(SECTION, nom, defaut)
	return valeur if typeof(valeur) == typeof(defaut) else defaut
