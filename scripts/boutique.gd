extends Control
## La boutique : un onglet par type d'article.

const CARTE := preload("res://scenes/carte.tscn")

var _type := Article.Type.AVION

@onready var onglets: Array[Button] = [%Avions, %Armes, %Tenues, %Ameliorations]
@onready var cartes: HBoxContainer = %Cartes
@onready var pieces: Label = %Pieces


func _ready() -> void:
	for i in onglets.size():
		onglets[i].pressed.connect(_ouvrir.bind(i, true))
	%Retour.pressed.connect(_sortir)
	_ouvrir(Article.Type.AVION, false)
	Sons.musique(Sons.musique_menu)


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_GO_BACK_REQUEST:
		_sortir()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		_sortir()


func _ouvrir(type: Article.Type, clic: bool) -> void:
	_type = type
	if clic:
		Sons.jouer("clic")
	for i in onglets.size():
		onglets[i].set_pressed_no_signal(i == type)
	for enfant in cartes.get_children():
		cartes.remove_child(enfant)
		enfant.queue_free()
	for article in Catalogue.de_type(type):
		var carte: Carte = CARTE.instantiate()
		cartes.add_child(carte)
		carte.appuyee.connect(_appuyer)
	_actualiser()


func _actualiser() -> void:
	pieces.text = str(Sauvegarde.pieces)
	var articles := Catalogue.de_type(_type)
	for i in articles.size():
		(cartes.get_child(i) as Carte).montrer(articles[i])


func _appuyer(article: Article) -> void:
	if article.type != Article.Type.AMELIORATION and Sauvegarde.possede(article):
		Sauvegarde.choisir(article)
		Sons.jouer("clic")
	elif Sauvegarde.acheter(article):
		Sons.jouer("achat")
	else:
		Sons.jouer("refus")
	_actualiser()


func _sortir() -> void:
	Sons.jouer("clic")
	get_tree().change_scene_to_file("res://scenes/menu.tscn")
