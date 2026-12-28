class_name Fin
extends CanvasLayer
## Écran de fin : la distance, le record et les pièces, puis un appui n'importe où pour rejouer.

signal rejouer
signal quitter(scene: String)

## Évite de rejouer par accident si on tapotait encore au moment du choc.
const ATTENTE := 0.5

var _temps := 0.0
var _parti := false

@onready var distance: Label = %Distance
@onready var record: Label = %Record
@onready var gains: Label = %Gains
@onready var consigne: Label = %Consigne


func _ready() -> void:
	%Menu.pressed.connect(_quitter.bind("res://scenes/menu.tscn"))
	%Boutique.pressed.connect(_quitter.bind("res://scenes/boutique.tscn"))


func afficher(metres: int, ancien_record: int, pieces: int, total: int) -> void:
	distance.text = "%d M" % metres
	record.text = "NOUVEAU RECORD !" if metres > ancien_record else "RECORD %d M" % ancien_record
	gains.text = "+%d   TOTAL %d" % [pieces, total]
	%Missions.actualiser()
	_temps = 0.0
	show()


func _process(delta: float) -> void:
	if not visible:
		return
	_temps += delta
	consigne.modulate.a = 1.0 if _temps >= ATTENTE and fmod(_temps - ATTENTE, 1.0) < 0.7 else 0.0


func _quitter(scene: String) -> void:
	if _temps >= ATTENTE and not _parti:
		_parti = true
		Sons.jouer("clic")
		quitter.emit(scene)


func _unhandled_input(event: InputEvent) -> void:
	if visible and not _parti and _temps >= ATTENTE and event.is_action_pressed("monter"):
		get_viewport().set_input_as_handled()
		_parti = true
		rejouer.emit()
