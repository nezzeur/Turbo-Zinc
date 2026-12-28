extends Control
## Écran d'accueil : jouer, boutique, missions, sons.

const HAUTEUR := 270.0
const DEFILEMENT := 60.0

var _distance := 0.0
var _temps := 0.0

@onready var monde: Node2D = $Monde
@onready var decor: Decor = $Monde/Decor
@onready var heros: Node2D = $Monde/Heros
@onready var logo: TextureRect = %Logo


func _ready() -> void:
	decor.montrer(Voyage.UNIVERS[randi() % Voyage.UNIVERS.size()])
	var image: Sprite2D = $Monde/Heros/Image
	image.texture = Catalogue.image_heros(Sauvegarde.choisi(Article.Type.AVION), Sauvegarde.choisi(Article.Type.TENUE))
	Missions.remplacer()
	%Missions.actualiser()
	%Pieces.text = str(Sauvegarde.pieces)
	%Record.text = "RECORD %d M" % Sauvegarde.record
	%Record.visible = Sauvegarde.record > 0
	%Jouer.pressed.connect(_aller.bind("res://scenes/jeu.tscn"))
	%Boutique.pressed.connect(_aller.bind("res://scenes/boutique.tscn"))
	%Jouer.grab_focus()
	Sons.couper_moteur()
	Sons.musique(Sons.musique_menu)


func _physics_process(delta: float) -> void:
	_distance += DEFILEMENT * delta
	decor.avancer(_distance)


func _process(delta: float) -> void:
	_temps += delta
	monde.position.y = floorf((size.y - HAUTEUR) / 2.0)
	heros.position = Vector2(size.x * 0.24, 176.0 + sin(_temps * 1.8) * 7.0)
	heros.rotation = cos(_temps * 1.8) * 0.05


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_GO_BACK_REQUEST:
		get_tree().quit()


func _aller(scene: String) -> void:
	Sons.jouer("clic")
	get_tree().change_scene_to_file(scene)
