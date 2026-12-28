class_name Fin
extends CanvasLayer
## Écran de fin : la distance, puis un appui n'importe où pour rejouer.

signal rejouer

## Évite de rejouer par accident si on tapotait encore au moment du choc.
const ATTENTE := 0.5

var _temps := 0.0

@onready var distance: Label = %Distance
@onready var consigne: Label = %Consigne


func afficher(texte: String) -> void:
	distance.text = texte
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
