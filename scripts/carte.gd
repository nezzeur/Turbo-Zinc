class_name Carte
extends PanelContainer
## Une carte de la boutique : image, nom, description et bouton pour acheter ou choisir.

signal appuyee(article: Article)

var article: Article

@onready var image: TextureRect = %Image
@onready var nom: Label = %Nom
@onready var description: Label = %Description
@onready var bouton: Button = %Bouton


func _ready() -> void:
	bouton.pressed.connect(func() -> void: appuyee.emit(article))


func montrer(p_article: Article) -> void:
	article = p_article
	nom.text = article.nom
	description.text = article.description
	image.texture = article.image
	# Les avions se montrent dans la tenue choisie, et les tenues sur l'avion choisi.
	if article.type == Article.Type.AVION:
		image.texture = Catalogue.image_heros(article, Sauvegarde.choisi(Article.Type.TENUE))
	elif article.type == Article.Type.TENUE:
		image.texture = Catalogue.image_heros(Sauvegarde.choisi(Article.Type.AVION), article)
	var prix: int = Sauvegarde.prix(article)
	if article.type == Article.Type.AMELIORATION:
		nom.text = "%s %d/%d" % [article.nom, Sauvegarde.niveau(article), article.prix.size()]
	bouton.icon = null
	bouton.disabled = false
	bouton.modulate = Color.WHITE
	if article.type == Article.Type.AMELIORATION and prix < 0:
		bouton.text = "AU MAX"
		bouton.disabled = true
	elif article.type != Article.Type.AMELIORATION and Sauvegarde.possede(article):
		var choisi: bool = Sauvegarde.choisi(article.type) == article
		bouton.text = "CHOISI" if choisi else "CHOISIR"
		bouton.disabled = choisi
	else:
		bouton.text = str(prix)
		bouton.icon = ListeMissions.PIECE
		if prix > Sauvegarde.pieces:
			bouton.modulate = Color(1, 1, 1, 0.55)
