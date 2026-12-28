class_name Catalogue
extends RefCounted
## La liste de tout ce qu'on peut débloquer.

const ARTICLES: Array[Article] = [
	preload("res://articles/luge.tres"),
	preload("res://articles/baignoire.tres"),
	preload("res://articles/soucoupe.tres"),
	preload("res://articles/mitrailleuse.tres"),
	preload("res://articles/canon.tres"),
	preload("res://articles/laser.tres"),
	preload("res://articles/classique.tres"),
	preload("res://articles/nuit.tres"),
	preload("res://articles/glace.tres"),
	preload("res://articles/or.tres"),
	preload("res://articles/duree_triple.tres"),
	preload("res://articles/duree_aimant.tres"),
	preload("res://articles/duree_repit.tres"),
]


static func de_type(type: Article.Type) -> Array[Article]:
	return ARTICLES.filter(func(a: Article) -> bool: return a.type == type)


static func trouver(id: String) -> Article:
	for article in ARTICLES:
		if article.id == id:
			return article
	return null


static func image_heros(avion: Article, tenue: Article) -> Texture2D:
	return load("res://sprites/heros/%s_%s.png" % [avion.id, tenue.id])
