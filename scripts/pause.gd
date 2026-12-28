class_name Pause
extends CanvasLayer
## Bouton pause, et le panneau qui va avec. Un petit décompte précède la reprise.

signal quitter

const DUREE_CHIFFRE := 0.45

## Faux après le choc : on ne peut plus mettre en pause.
var active := true:
	set(valeur):
		active = valeur
		bouton.visible = valeur

var _decompte := 0.0

@onready var bouton: Button = %Bouton
@onready var panneau: Control = %Panneau
@onready var chiffre: Label = %Chiffre


func _ready() -> void:
	panneau.hide()
	chiffre.hide()
	bouton.pressed.connect(ouvrir)
	%Reprendre.pressed.connect(_reprendre)
	%Menu.pressed.connect(func() -> void:
		Sons.jouer("clic")
		get_tree().paused = false
		quitter.emit())


func _process(delta: float) -> void:
	if _decompte <= 0.0:
		return
	_decompte -= delta
	chiffre.text = str(ceili(_decompte / DUREE_CHIFFRE))
	if _decompte <= 0.0:
		chiffre.hide()
		bouton.show()
		get_tree().paused = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if panneau.visible:
			_reprendre()
		else:
			ouvrir()


## Le jeu se met aussi en pause tout seul quand on change d'application.
func _notification(quoi: int) -> void:
	if quoi in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_GO_BACK_REQUEST]:
		if is_node_ready():
			ouvrir()


func ouvrir() -> void:
	if not active or panneau.visible:
		return
	Sons.jouer("clic")
	_decompte = 0.0
	chiffre.hide()
	bouton.hide()
	panneau.show()
	%Reprendre.grab_focus()
	get_tree().paused = true


func _reprendre() -> void:
	Sons.jouer("clic")
	panneau.hide()
	chiffre.text = "3"
	chiffre.show()
	_decompte = DUREE_CHIFFRE * 3.0
