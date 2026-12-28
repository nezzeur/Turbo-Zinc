class_name Butin
extends Node2D
## Place les pièces et les bonus dans les espaces libres entre les obstacles.

signal piece_prise(place: Vector2)
signal bonus_pris(type: Bonus.Type, place: Vector2)

const PIECE := preload("res://scenes/piece.tscn")
const BONUS := preload("res://scenes/bonus.tscn")
const PAS := 14.0

var reglages: Reglages
var pieces: Array[Piece] = []
## Un seul bonus à l'écran à la fois.
var bonus: Bonus

var _libres: Array[Piece] = []
var _prochain_bonus := 0.0
var _dernier_type := -1


func commencer(p_reglages: Reglages) -> void:
	reglages = p_reglages
	_prochain_bonus = reglages.bonus_premier
	bonus = BONUS.instantiate()
	add_child(bonus)
	bonus.hide()


## portee : distance à laquelle les pièces sont attirées, 0 sans aimant.
func avancer(delta: float, recul: float, avion: Vector2, zones: Array[Zone], portee: float) -> void:
	for i in range(pieces.size() - 1, -1, -1):
		var piece := pieces[i]
		if piece.position.distance_to(avion) < portee:
			piece.attiree = true
		piece.avancer(delta, recul, avion)
		var prise := _touche(piece.zone(), zones)
		if prise or piece.position.x < -10.0:
			piece.hide()
			_libres.append(piece)
			pieces.remove_at(i)
		if prise:
			piece_prise.emit(piece.position)
	if bonus.visible:
		bonus.avancer(delta, recul)
		var pris := _touche(bonus.zone(), zones)
		if pris or bonus.position.x < -20.0:
			bonus.hide()
		if pris:
			bonus_pris.emit(bonus.type, bonus.position)


## Remplit un espace libre entre deux obstacles, dont on donne le milieu.
func remplir(milieu: float, metres: float, hasard: RandomNumberGenerator) -> void:
	if metres >= _prochain_bonus and not bonus.visible:
		_prochain_bonus = metres + reglages.bonus_ecart
		offrir_bonus(milieu, hasard)
	elif hasard.randf() < reglages.pieces_chance:
		match hasard.randi_range(0, 3):
			0: _ligne(milieu, hasard.randf_range(40.0, 205.0))
			1: _bloc(milieu, hasard.randf_range(60.0, 185.0))
			2: _pont(milieu, hasard.randf_range(80.0, 200.0))
			3: vague(milieu, hasard.randf_range(65.0, 180.0), 9)


func offrir_bonus(x: float, hasard: RandomNumberGenerator) -> void:
	if bonus.visible:
		return
	# Jamais deux fois de suite le même bonus.
	var types := Bonus.Type.values().filter(func(t: int) -> bool: return t != _dernier_type)
	_dernier_type = types[hasard.randi_range(0, types.size() - 1)]
	bonus.placer(_dernier_type, Vector2(x, hasard.randf_range(55.0, 195.0)))


## Récompense d'un boss : plein de pièces éparpillées.
func pluie(centre: Vector2, hasard: RandomNumberGenerator) -> void:
	for i in 40:
		_piece(Vector2(centre.x + hasard.randf_range(-70.0, 150.0), hasard.randf_range(40.0, 205.0)))


func vague(milieu: float, hauteur: float, nombre: int) -> void:
	for i in nombre:
		_piece(Vector2(milieu + (i - (nombre - 1) / 2.0) * PAS, hauteur + sin(i * 0.7) * 20.0))


func _ligne(milieu: float, hauteur: float) -> void:
	for i in 8:
		_piece(Vector2(milieu + (i - 3.5) * PAS, hauteur))


func _bloc(milieu: float, hauteur: float) -> void:
	for y in 3:
		for x in 6:
			_piece(Vector2(milieu + (x - 2.5) * PAS, hauteur + (y - 1) * PAS))


func _pont(milieu: float, hauteur: float) -> void:
	for i in 9:
		_piece(Vector2(milieu + (i - 4) * PAS, hauteur - sin(PI * i / 8.0) * 34.0))


func _piece(centre: Vector2) -> void:
	var piece: Piece = _libres.pop_back()
	if piece == null:
		piece = PIECE.instantiate()
		add_child(piece)
	piece.placer(centre)
	pieces.append(piece)


func _touche(zone: Zone, zones: Array[Zone]) -> bool:
	return zones.any(func(autre: Zone) -> bool: return autre.touche(zone))
