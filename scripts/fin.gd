class_name Fin
extends CanvasLayer
## Écran de fin : la distance, le record et les pièces, puis un appui n'importe où pour rejouer.

signal rejouer

## Évite de rejouer par accident si on tapotait encore au moment du choc.
const ATTENTE := 0.5

var _temps := 0.0

@onready var distance: Label = %Distance
@onready var record: Label = %Record
@onready var gains: Label = %Gains
@onready var consigne: Label = %Consigne


func afficher(metres: int, ancien_record: int, pieces: int, total: int) -> void:
	distance.text = "%d M" % metres
	record.text = "NOUVEAU RECORD !" if metres > ancien_record else "RECORD %d M" % ancien_record
	gains.text = "+%d   TOTAL %d" % [pieces, total]
	_temps = 0.0
	show()


func _process(delta: float) -> void:
	if not visible:
		return
	_temps += delta
	consigne.modulate.a = 1.0 if _temps >= ATTENTE and fmod(_temps - ATTENTE, 1.0) < 0.7 else 0.0


func _unhandled_input(event: InputEvent) -> void:
	if visible and _temps >= ATTENTE and event.is_action_pressed("monter"):
		get_viewport().set_input_as_handled()
		rejouer.emit()
